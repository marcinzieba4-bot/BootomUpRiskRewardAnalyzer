#!/usr/bin/env python3
"""Generate retro/facts/GEV.json from GE Vernova Inc.'s own filings (edgar.py's converted rows).

The sheet holds what decides whether a date can be built under method r2, and nothing else (retro/README.md, "GEV"). Every figure is read
from its own row by label, every quoted sentence is asserted present in its own filing, and a verbatim checklist is written for
retro/tools/verbatim.py. The two years with a positive EPS carry their one-off test, computed here from the rows of the reconciliation that
the same filing prints.

Downloads (keep <dir> outside the repository):
    python3 retro/tools/edgar.py index 1996810 <dir>
    python3 retro/tools/edgar.py fetch 1996810 <dir> --from 2024-01-01 --to 2026-12-18 \\
            --forms 10-12B 10-12B/A S-1 S-1/A 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/gev/gen_gev.py --filings <dir> [--out FILE]
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="the folder edgar.py wrote; keep it outside the repository")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/GEV.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repository's own tool: trading days from the price cache)

ET = ZoneInfo("America/New_York")
CUT = "2026-12-18"
CIK = 1996810
ISSUER = "GE Vernova Inc."
with open(os.path.join(SP, "allrows.json"), encoding="utf-8") as _fh:
    FILINGS = {r[3]: r for r in json.load(_fh)}
_c = retro_tool.chart("^GSPC")
TDAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT, SOURCES = {}, {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s.replace("\u200b", " ").replace("\xa0", " ")).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "tenq", "eightk", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = fh.read().split("\n")
    return TEXT[p]


def quote(p, s):
    """Assert a sentence is in its own filing and add it to the checklist."""
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "")
    if c in ("—", "-", "--"):
        return 0.0
    v = float(c.strip("()"))
    return -v if c.startswith("(") else v


NUMERIC = re.compile(r"^\$?\(?\$?[\d,]*\.?\d+\)?%?$|^[—-]$")


def row(p, label, after, cols=None, pick=None):
    """The first row after line `after` whose first cell is `label` (footnote letters dropped), as numbers; it goes on the checklist."""
    for x in lines(p)[after:]:
        cs = [c.strip() for c in x.split("|")]
        if re.sub(r"(\([a-z]\))+$", "", norm(cs[0])).strip() == label:
            v = [num(c) for c in cs[1:] if NUMERIC.match(c)]
            assert cols is None or len(v) == cols, (p, label, x)
            CHECK.setdefault(p, []).append(x)
            return v if pick is None else v[pick]
    raise AssertionError((p, label))


def at(p, text, nth=0):
    """The index of the nth line that contains `text`; the line goes on the checklist."""
    hits = [i for i, x in enumerate(lines(p)) if text in norm(x)]
    CHECK.setdefault(p, []).append(lines(p)[hits[nth]])
    return hits[nth]


def source(sid, acc, p, title, supports):
    """Register a source; its date is EDGAR's acceptance time in ET (at or after 16:00: the next trading day)."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert day <= CUT
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", "")
    SOURCES[sid] = {"published": day, "filed": f"{t:%Y-%m-%d %H:%M} ET ({when})", "accession": acc, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{doc}", "supports": supports}
    return day


def year(y, revenue, net, eps, shares=None, **more):
    return {"issuer": ISSUER, "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": revenue, "net_income_m": net,
            "net_income_basis": "attributable to GE Vernova", "eps_diluted": eps, "diluted_shares_m": shares, **more}


def one_off_test(net, benefits, charges, left_out, tax_note):
    """The mirror of the AAPL FY2002 test on the listed items, before tax. r2's text sets the benefits against the income without them;
    the other reading in use nets the listed charges first. Both are kept, and the verdict must be the same."""
    b, c = sum(benefits.values()), sum(charges.values())
    without, net_without = net - b, net - (b - c)
    gross, netted = b > without, (b - c) > net_without
    assert gross == netted, ("the two readings of the mirror test disagree: decide first", net, b, c)
    return {"net_income_m": net, "listed_benefits": benefits, "listed_charges": charges, "benefits_m": b, "charges_m": c,
            "income_without_benefits_m": without, "income_without_items_m": net_without, "distorted_benefits_only": gross,
            "distorted_net": netted, "distorted": gross, "kept": not gross, "recurring_left_out": left_out, "tax_note": tax_note}


# ── the information statements: Summary Historical and Unaudited Pro Forma Condensed Combined Financial Information ───────────────
vintages = []
INFO = [("GV1", "0001193125-24-037526", "EX-99.1__d542465dex991.rows.txt", "Form 10 registration statement (10-12B), exhibit 99.1",
         "Form 10 (preliminary information statement)"),
        ("GV2", "0001193125-24-059354", "EX-99.1__d542465dex991.rows.txt", "Form 10, Amendment No. 1 (10-12B/A), exhibit 99.1",
         "Form 10/A (information statement)"),
        ("GV3", "0001193125-24-063739", "EX-99.1__d808872dex991.rows.txt", "8-K of 2024-03-08, exhibit 99.1 (the information statement)",
         "information statement (8-K)")]
for sid, acc, f, title, label in INFO:
    p = path(acc, f)
    h = at(p, "2023 | 2023 | 2022 | 2021")
    rev = row(p, "Total revenues", h, 4)
    net = row(p, "Net income (loss) attributable to GE Vernova", h, 4)
    adj = row(p, "Adjusted net income*", h, 3)
    pf0 = at(p, "Earnings (loss) per share of common stock")
    if sid == "GV1":            # the first Form 10 leaves the per-share cells blank
        assert norm(lines(p)[pf0 + 2]) == "Diluted | (k)", lines(p)[pf0 + 2]
        pf = None
    else:
        assert norm(lines(p)[pf0 + 2]) == "Diluted | (k) | (1.98)", lines(p)[pf0 + 2]
        CHECK[p].append(lines(p)[pf0 + 2])
        pf = -1.98
    assert (rev, net, adj) == ([33239, 33239, 29654, 33006], [-540, -438, -2736, -633], [-569, -1698, -422]), (sid, rev, net, adj)
    periods = {str(y): year(y, rev[i], net[i], None, adjusted_net_income_m=adj[i - 1], eps_pro_forma=pf if y == 2023 else None)
               for i, y in ((3, 2021), (2, 2022), (1, 2023))}
    day = source(sid, acc, p, f"GE Vernova Inc. {title}", "revenues, net loss and adjusted net loss of 2021-2023 (combined statements, no "
                 "historical per-share figure) and the pro forma 2023 loss per share")
    vintages.append({"published": day, "source": sid, "kind": "information statement", "fy_label": label, "periods": periods,
                     "eps_basis": "combined statements before the spin-off: no historical per-share figure; the pro forma figure is never used",
                     "adjusted_note": "the company's adjusted net income is a loss in each of the three years"})

# ── the listing record ────────────────────────────────────────────────────────────────────────────────────────────────────────
p3 = path("0001193125-24-063739", INFO[2][2])
p4 = path("0001193125-24-084048", "EX-99.1__d807682dex991.rows.txt")
p6 = path("0001193125-24-131304", "S-1_A__d783090ds1a.rows.txt")
day4 = source("GV4", "0001193125-24-084048", p4, "GE Vernova Inc. 8-K of 2024-04-02, exhibit 99.1 (press release)",
              "the completion of the spin-off and the first day of trading as an independent company")
listings = [
    {"published": SOURCES["GV3"]["published"], "source": "GV3", "kind": "when-issued", "issuer": ISSUER,
     "quote": quote(p3, "We anticipate that trading in our common stock will begin on a “when-issued” basis as early as three days prior to the "
                        "Distribution Date and will continue up to and including the Distribution Date.")},
    {"published": day4, "source": "GV4", "kind": "distribution", "issuer": ISSUER, "exchange": "New York Stock Exchange", "symbol": "GEV",
     "effective": "2024-04-02",
     "quote": quote(p4, "its spin-off from GE (NYSE: GE) is complete and it will begin trading as an independent company on the New York Stock "
                        "Exchange (NYSE) under the ticker symbol “GEV,” effective at the market opening today.")},
    {"published": day4, "source": "GV4", "kind": "ratio", "issuer": ISSUER,
     "quote": quote(p4, "Each holder of record of GE common stock received one share of GE Vernova Inc. common stock for every four shares of GE "
                        "common stock held on March 19, 2024.")}]
day6 = source("GV6", "0001193125-24-131304", p6, "GE Vernova Inc. S-1/A of 2024-05-06", "the first day of regular-way trading")
listings.append({"published": day6, "source": "GV6", "kind": "regular way", "issuer": ISSUER, "exchange": "New York Stock Exchange",
                 "symbol": "GEV", "effective": "2024-04-02",
                 "quote": quote(p6, "On April 2, 2024, our common stock began regular-way trading on the New York Stock Exchange under the ticker "
                                    "symbol “GEV.”")})

# ── the releases: diluted EPS of each quarter and of the year to date (interims are never years) ─────────────────────────────────
REL = [("GV5", "0001996810-24-000004", 2024, 1), ("GV7", "0001996810-24-000065", 2024, 2), ("GV9", "0001996810-24-000080", 2024, 3),
       ("GV10", "0001996810-25-000004", 2024, 4), ("GV12", "0001996810-25-000072", 2025, 1), ("GV13", "0001996810-25-000132", 2025, 2),
       ("GV14", "0001996810-25-000159", 2025, 3), ("GV15", "0001996810-26-000012", 2025, 4), ("GV17", "0001996810-26-000063", 2026, 1),
       ("GV18", "0001996810-26-000147", 2026, 2), ("GV19", "0001996810-26-000162", 2026, 3)]
ENDS = {1: ("Three", "March 31"), 2: ("Six", "June 30"), 3: ("Nine", "September 30"), 4: ("Twelve", "December 31")}
prints = []
for sid, acc, fy, q in REL:
    p = path(acc, "EX-99*.rows.txt")
    if (fy, q) == (2024, 1):            # the first release prints the row under its GAAP label only
        e = row(p, "Earnings (loss) per share (GAAP)", 0)[:2]
        adj_eps = row(p, "Adjusted earnings (loss) per share (Non-GAAP)", 0)[:2]
        CHECK[p].append("ADJUSTED EARNINGS (LOSS) PER SHARE (NON-GAAP) | 2024 | 2023 | V%")
        ytd = e
    else:
        if q > 1:
            at(p, f"Three months ended {ENDS[q][1]} | {ENDS[q][0]} months ended {ENDS[q][1]}")
        r = row(p, "Diluted EPS", 0)
        # a "V%" cell follows a pair where the release prints one: the quarter pair first, the year-to-date pair after it
        cs = [c.strip() for c in next(x for x in lines(p) if norm(x).startswith("Diluted EPS")).split("|")][1:]
        e = [num(cs[0]), num(cs[1])]
        ytd = e if q == 1 else [num(cs[3]), num(cs[4])]
        assert not any("adjusted earnings (loss) per share" in x.lower() or "adjusted eps" in x.lower() for x in lines(p)), sid
        adj_eps = None
    day = source(sid, acc, p, f"GE Vernova Inc. Q{q} {fy} release (8-K, exhibit 99)", "diluted earnings per share for the quarter"
                 + ("" if q == 1 else " and the year to date") + " with the year-ago figures"
                 + ("; the year's reconciliation of net income to adjusted EBITDA" if q == 4 else ""))
    x = {"published": day, "source": sid, "quarter": f"Q{q} {fy}", "fy": fy, "q": q, "months": 3 * q, "eps_q": e[0], "eps_q_prior": e[1],
         "ytd_eps_diluted": ytd[0], "prior_ytd_eps_diluted": ytd[1]}
    if adj_eps:
        x["adjusted_eps_q"], x["adjusted_eps_q_prior"] = adj_eps
        x["note"] = "the company's adjusted earnings per share, a quarter's figure, also leaves out the non-operating benefit income"
    prints.append(x)
want = {"Q1 2024": (-0.47, -0.47), "Q2 2024": (4.65, 4.22), "Q3 2024": (-0.35, 3.85), "Q4 2024": (1.73, 5.58), "Q1 2025": (0.91, 0.91),
        "Q2 2025": (1.86, 2.77), "Q3 2025": (1.64, 4.41), "Q4 2025": (13.39, 17.69), "Q1 2026": (17.44, 17.44), "Q2 2026": (2.47, 19.96),
        "Q3 2026": (4.81, 24.81)}
assert {x["quarter"]: (x["eps_q"], x["ytd_eps_diluted"]) for x in prints} == want, prints

# ── the two profitable years and their one-off tests ─────────────────────────────────────────────────────────────────────────────
pq = path("0001996810-24-000067", "10-Q__gev-20240630.rows.txt")
source("GV8", "0001996810-24-000067", pq, "GE Vernova Inc. Q2 2024 10-Q", "the tax on the gain from the sale to EDF")
tax_q = quote(pq, "a pre-tax gain with an insignificant tax impact from the sale of a portion of Steam Power nuclear activities to EDF")
RECUR = ["Non-operating benefit income", "Depreciation and amortization", "Interest and other financial charges – net",
         "Provision (benefit) for income taxes"]


def items_2024(p, h, i):
    g = -row(p, LABEL[p], h)[i]
    arb = -row(p, "Add: Arbitration refund", h)[i]
    sep = -row(p, "Add: Separation costs (benefits)", h)[i]
    chg = row(p, "Add: Restructuring and other charges", h)[i]
    assert (g, arb, sep, chg) == (1024, 254, 9, 426), (p, g, arb, sep, chg)
    return ({"gains on purchases and sales of business interests": g, "arbitration refund": arb, "separation costs (benefits), a net benefit": sep},
            {"restructuring and other charges": chg})


NOTE24 = (f"before tax, as the reconciliation lists them; the Q2 2024 10-Q calls the largest item '{tax_q}'")
p10 = path("0001996810-25-000004", "EX-99*.rows.txt")
p11 = path("0001996810-25-000011", "10-K__gev-20241231.rows.txt")
p15 = path("0001996810-26-000012", "EX-99*.rows.txt")
p16 = path("0001996810-26-000015", "10-K__gev-20251231.rows.txt")
GAINS_OLD, GAINS_NEW = "Add: Purchases and sales of business interests", "Add: (Gains) losses on purchases and sales of business interests"
LABEL = {p: (GAINS_OLD if any(norm(x).startswith(GAINS_OLD) for x in lines(p)) else GAINS_NEW) for p in (p10, p11, p15, p16)}

# FY2024 on its release (the year is the third column: quarter, year-ago quarter, year, year before)
h = at(p10, "ADJUSTED EBITDA AND ADJUSTED EBITDA MARGIN (NON-GAAP) | 2024 | 2023")
b, c = items_2024(p10, h, 2)
s = at(p10, "CONSOLIDATED AND COMBINED STATEMENT OF INCOME (LOSS)")
rev, net = row(p10, "Total revenues", s)[3], None
r = [x.strip() for x in next(x for x in lines(p10)[s:] if x.startswith("Net income (loss) attributable to GE Vernova")).split("|")]
CHECK[p10].append(" | ".join(r))
net = num(r[4])
sh = [x.strip() for x in lines(p10)[at(p10, "Weighted-average number of common shares outstanding:") + 2].split("|")]
assert (sh[0], sh[1], sh[4], rev, net) == ("Diluted", "280", "278", 34935, 1552), (sh, rev, net)
prints[3]["fy_actual"] = {"fy": 2024, "period": year(2024, rev, net, 5.58, 278, one_off_test=one_off_test(net, b, c, RECUR, NOTE24))}

# FY2024 on the FY2024 10-K
day11 = source("GV11", "0001996810-25-000011", p11, "GE Vernova Inc. FY2024 10-K", "revenues, net income, diluted earnings per share and shares of "
               "2022-2024, the reconciliation of net income to adjusted EBITDA, the tax note")


def statement(p, years, want_eps, want_net):
    i = at(p, "Earnings (loss) per share attributable to GE Vernova")
    e = row(p, "Diluted", i, 3)
    s_ = row(p, "Diluted", at(p, "Weighted-average number of common shares outstanding:"), 3)
    k = next(j for j in range(i, 0, -1) if norm(lines(p)[j]).startswith("Total revenues"))
    rv, n = row(p, "Total revenues", k, 3), row(p, "Net income (loss) attributable to GE Vernova", k, 3)
    assert (e, n) == (want_eps, want_net), (p, e, n)
    return {str(y): (rv[j], n[j], e[j], s_[j]) for j, y in enumerate(years)}


st = statement(p11, (2024, 2023, 2022), [5.58, -1.60, -10.00], [1552, -438, -2736])
h = at(p11, "ADJUSTED EBITDA AND ADJUSTED EBITDA MARGIN")
b, c = items_2024(p11, h, 0)
tax_k = quote(p11, "Business disposition resulted from a pre-tax gain with an insignificant tax impact from the sale of a portion of Steam Power "
                   "nuclear activities to EDF.")
gain_k = quote(p11, "2024 includes a pre-tax gain of $964 million related to the sale of a portion of Steam Power nuclear activities to EDF")
quote(p11, "Item 6. [Reserved]")
NOTE24K = f"before tax, as the reconciliation lists them; the tax note: '{tax_k}'; the note on other income: '{gain_k}'"
periods = {y: year(int(y), *st[y][:3], st[y][3]) for y in sorted(st)}
periods["2024"]["one_off_test"] = one_off_test(st["2024"][1], b, c, RECUR, NOTE24K)
vintages.append({"published": day11, "source": "GV11", "kind": "10-K", "fy_label": "FY24", "periods": periods,
                 "eps_basis": "GAAP diluted earnings per share; to 2024-04-01 on the 274 million shares issued in the spin-off, as the 10-K states"})
quote(p11, "The computation of basic and diluted earnings (loss) per common share for all periods through April 1, 2024 was calculated using 274 "
           "million common shares")

# FY2025 on its release and on the FY2025 10-K
va_r = quote(p15, "Net income of $4.9B; net income margin of 12.8%; inclusive of a $2.9B tax benefit due to a U.S. valuation allowance release")
h = at(p15, "ADJUSTED EBITDA AND ADJUSTED EBITDA MARGIN (NON-GAAP) | Three months")


def items_2025(p, h, i, allowance):
    g, sep, chg = -row(p, LABEL[p], h)[i], row(p, "Add: Separation costs (benefits)", h)[i], row(p, "Add: Restructuring and other charges", h)[i]
    assert (g, sep, chg) == (281, 180, 277), (p, g, sep, chg)
    return ({"release of the U.S. valuation allowance (an income tax benefit)": allowance, "gains on purchases and sales of business interests": g},
            {"restructuring and other charges": chg, "separation costs": sep})


b, c = items_2025(p15, h, 2, 2900.0)
r = [x.strip() for x in next(x for x in lines(p15) if x.startswith("Net income (loss) attributable to GE Vernova")).split("|")]
CHECK[p15].append(" | ".join(r))
net = num(r[4])
rev = num([x.strip() for x in lines(p15)[at(p15, "Total revenues | $10,956 | $10,559")].split("|")][4])
assert (rev, net) == (38068, 4884), (rev, net)
sh = [x.strip() for x in next(x for x in lines(p15) if x.startswith("Diluted | 274")).split("|")]
CHECK[p15].append(" | ".join(sh))
assert sh[4] == "276", sh
prints[7]["fy_actual"] = {"fy": 2025, "period": year(2025, rev, net, 17.69, 276, one_off_test=one_off_test(
    net, b, c, RECUR, f"the allowance as the release states it: '{va_r}'; the other items before tax"))}
day16 = source("GV16", "0001996810-26-000015", p16, "GE Vernova Inc. FY2025 10-K", "revenues, net income, diluted earnings per share and shares of "
               "2023-2025, the reconciliation of net income to adjusted EBITDA, the tax note")
st = statement(p16, (2025, 2024, 2023), [17.69, 5.58, -1.60], [4884, 1552, -438])
va_k = quote(p16, "As a result, we recorded a $2,907 million income tax benefit in the fourth quarter of 2025.")
h = at(p16, "ADJUSTED EBITDA AND ADJUSTED EBITDA MARGIN")
periods = {y: year(int(y), *st[y][:3], st[y][3]) for y in sorted(st)}
b, c = items_2025(p16, h, 0, 2907.0)
periods["2025"]["one_off_test"] = one_off_test(st["2025"][1], b, c, RECUR, f"the tax note: '{va_k}'; the other items before tax")
b, c = items_2024(p16, h, 1)
periods["2024"]["one_off_test"] = one_off_test(st["2024"][1], b, c, RECUR, "before tax, as the FY2025 10-K's reconciliation lists them for 2024")
quote(p16, "Item 6. [Reserved]")
vintages.append({"published": day16, "source": "GV16", "kind": "10-K", "fy_label": "FY25", "periods": periods,
                 "eps_basis": "GAAP diluted earnings per share; to 2024-04-01 on the 274 million shares issued in the spin-off, as the 10-K states"})
for p in (p11, p16):
    assert not any("adjusted earnings (loss) per share" in x.lower() or "adjusted net income" in x.lower() for x in lines(p)), p

SOURCES = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))
assert [v["published"] for v in SOURCES.values()] == sorted(v["published"] for v in SOURCES.values()), "source ids follow the dates"
facts = {
    "_doc": ("Point-in-time fact sheet for GEV (GE Vernova Inc., CIK 1996810), generated by retro/generators/gev/gen_gev.py from the filings. Each "
             "value is tied to a source and is visible only from its 'published' date (EDGAR's acceptance time in ET; at or after 16:00, the next "
             "trading day). It holds only what decides whether a date can be built under method r2. No date can (retro/README.md, \"GEV\"), so no "
             "guide, dividend, signal or theme reading is transcribed, and the builder stops at any date that passes the gate."),
    "ticker": "GEV", "company": ISSUER,
    "price_basis": ("Yahoo's GEV series starts on 2024-03-27 with when-issued trading; regular-way trading on the New York Stock Exchange began on "
                    "2024-04-02. It records dividends only (no split), so its close is the price as traded. General Electric's price is never used."),
    "series_start": "2024-03-27", "listing_date": "2024-04-02", "sources": SOURCES, "history_vintages": vintages, "prints": prints,
    "listings": listings,
    "company_names": [{"published": SOURCES["GV1"]["published"], "source": "GV1", "company": ISSUER,
                       "quote": quote(path(INFO[0][1], INFO[0][2]), "GE Vernova Inc.")}],
    "splits": [],
}
out = A.out or os.path.join(REPO, "retro", "facts", "GEV.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = os.path.join(SP, "checklist_gev.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(SOURCES)} sources, {len(vintages)} vintages, {len(prints)} prints; {cl}: {sum(map(len, CHECK.values()))} strings")
