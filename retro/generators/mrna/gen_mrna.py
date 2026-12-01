#!/usr/bin/env python3
"""Generate retro/facts/MRNA.json (the 2008-2021 setup) from Moderna, Inc.'s own filings (edgar.py's converted rows).

Every raw figure is read from its own row by label (the row is kept and checked), every quoted sentence is asserted present in its
own filing, and a verbatim checklist is written for retro/tools/verbatim.py. Only filings accepted on or before 2021-12-31 are read
(the last one is the Q3 2021 release of 2021-11-04). The fact sheet holds what decides whether a date can be built under method r2:
the annual history of each offering document and 10-K vintage (selected financial data or the statement of operations, with the
per-share figures each prints and whether they are pro forma), each Q4 release's year until its 10-K, the interim periods of the
10-Qs (2019-2020) and of the releases (2021), the listing record, the no-dividend statement, the name and the price basis. No print,
guide or signal is transcribed: no date of 2008-2021 can be built (retro/README.md, "MRNA"). Run (the downloads, CIK 1682852):

    edgar.py index 1682852 <dir>
    edgar.py fetch 1682852 <dir> --from 2018-11-01 --to 2021-12-31 --forms S-1 S-1/A 8-A12B 424B4 10-K 10-K/A 10-Q 8-K 8-K/A
    python3 -I retro/generators/mrna/gen_mrna.py --filings <dir> [--out retro/facts/MRNA.json] [--checklist <dir>/checklist_mrna.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_mrna.json

Extending it (2022 on): append the later 10-K vintages, Q4 releases and interims (or, once a date passes the gate, the prints, guides
and signals) in a gen_mrna_2226.py that reads this sheet and asserts every earlier fact unchanged (the FANG, TRGP and PYPL pattern).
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
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/mrna -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/, other/); keep it outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/MRNA.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_mrna.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
CUT = "2021-12-31"
CIK = 1682852
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")            # the trading calendar (Yahoo serves no MRNA close before 2018-12-07)
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "tenq", "eightk", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def quote(p, s):
    """Assert a sentence is in its own filing and add it to the checklist."""
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace(",", "").replace("$", "")
    if c in ("--", "—", "-"):     # a dash: none (the tables print it for a period without the item)
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()"))
    return -v if neg else v


def start_at(p, exact, nth=0):
    """The index of the nth line equal to `exact` (a section heading, not its table-of-contents entry)."""
    return [i for i, x in enumerate(lines(p)) if x == exact][nth]


def row(p, label, start=0, cols=None):
    """The first row from line `start` whose first cell is `label`, as numbers; the row goes on the checklist."""
    for x in lines(p)[start:]:
        cells = [c.strip() for c in x.split("|")]
        if cells[0] == label:
            vals = [num(c) for c in cells[1:] if c.strip()]
            assert cols is None or len(vals) == cols, (p, label, vals)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, label))


def header(p, text, start, span=8):
    assert text in lines(p)[start:start + span], (p, text)
    CHECK.setdefault(p, []).append(text)


def published(acc):
    """The acceptance-time rule (edgar.py 'when'): accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert r[0] <= CUT
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


def url(acc, p):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{os.path.basename(p).split('__', 1)[1].replace('.rows.txt', '')}"


SOURCES = {}


def source(sid, acc, p, title, supports):
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}
    return day


ISSUER = "Moderna, Inc."
EPS_LOSS = "Net loss per share attributable to common stockholders, basic and diluted"
SH_LOSS = "Weighted average common shares used in net loss per share attributable to common stockholders, basic and diluted"

# ── the offering documents: Selected Consolidated Financial Data (columns: 2016, 2017, nine months 2017, nine months 2018) ──────────
OFFER_COLS = [("2016", "2016-01-01", "2016-12-31", 12), ("2017", "2017-01-01", "2017-12-31", 12),
              ("2017-01-01..2017-09-30", "2017-01-01", "2017-09-30", 9), ("2018-01-01..2018-09-30", "2018-01-01", "2018-09-30", 9)]
OFFERINGS = [("MR1", "0001193125-18-323562", "S-1__d577473ds1.rows.txt", "Moderna S-1 registration statement", "S-1", [-1.74, -1.92, -1.63, -1.79]),
             ("MR2", "0001193125-18-335714", "S-1_A__d611137ds1a.rows.txt", "Moderna S-1/A, Amendment No. 1 (after the 1-for-2.18 reverse split)",
              "S-1/A No. 1", [-3.79, -4.18, -3.55, -3.91]),
             ("MR4", "0001193125-18-341958", "S-1_A__d611137ds1a.rows.txt", "Moderna S-1/A, Amendment No. 2 (the last before the listing)",
              "S-1/A No. 2", [-3.79, -4.18, -3.55, -3.91]),
             ("MR5", "0001193125-18-344982", "424B4__d611137d424b4.rows.txt", "Moderna 424B4 prospectus", "424B4 prospectus",
              [-3.79, -4.18, -3.55, -3.91])]
vintages = []
for sid, acc, fname, title, label, want in OFFERINGS:
    p = path(acc, fname)
    s0 = start_at(p, "SELECTED CONSOLIDATED FINANCIAL DATA")
    header(p, "2016 | 2017 | 2017 | 2018", s0)
    rev = row(p, "Total revenue", s0, 4)
    ni = row(p, "Net loss", s0, 4)
    eps = row(p, EPS_LOSS + "(1)", s0, 4)
    sh = row(p, SH_LOSS, s0, 4)
    pf = row(p, "Pro forma net loss per share attributable to common stockholders, basic and diluted (unaudited)(1)", s0)
    assert eps == want, (sid, eps)
    assert pf == ([] if sid == "MR1" else [-0.97, -0.83]), (sid, pf)
    periods = {}
    for i, (key, start, end, months) in enumerate(OFFER_COLS):
        periods[key] = {"issuer": ISSUER, "start": start, "end": end, "months": months, "revenue_m": round(rev[i] / 1e3, 3),
                        "net_income_m": round(ni[i] / 1e3, 3), "eps_diluted": eps[i], "diluted_shares_m": round(sh[i] / 1e6, 6),
                        "eps_pro_forma": None}
    if pf:                                    # the pro forma column pair: 2017 and the nine months of 2018 (shown, never used)
        periods["2017"]["eps_pro_forma"] = pf[0]
        periods["2018-01-01..2018-09-30"]["eps_pro_forma"] = pf[1]
    day = source(sid, acc, p, title, "Selected Consolidated Financial Data: total revenue, net loss, net loss per share attributable to "
                 "common stockholders (basic and diluted) and its weighted average shares, and the pro forma net loss per share where "
                 "printed (2016, 2017, the nine months of 2017 and 2018)")
    v = {"published": day, "source": sid, "kind": "offering", "fy_label": label, "periods": periods,
         "eps_basis": ("net loss per share attributable to common stockholders, basic and diluted (the net loss after the preferred "
                       "dividends, accretion and repurchase premium, over the common shares outstanding before the preferred stock "
                       "converts); the pro forma figure, as if the preferred stock had converted, is shown and never used")}
    if sid != "MR1":                          # the S-1 of 2018-11-09 prints its per-share figures before the reverse split
        v["split_quote"] = quote(p, "a 1-for-2.18 reverse split of our common stock effected on November 27, 2018; and")
    if sid == "MR2":
        v["split_note"] = ("every per-share figure restated for the reverse split from the S-1 (MR1), whose 2016 and 2017 were $(1.74) "
                           "and $(1.92)")
    vintages.append(v)

# ── the 10-Ks: Item 6 (FY2018, FY2019), the statement of operations (FY2020: Item 6 reserved), earlier years carried ──────────────
K18, K19, K20 = "0001682852-19-000009", "0001682852-20-000006", "0001682852-21-000006"
TENK = [("MR7", K18, "10-K__moderna10-k12312018.rows.txt", "FY18", "Moderna FY2018 10-K", "Item 6. Selected Consolidated Financial Data",
         "2018 | 2017 | 2016", (2018, 2017, 2016), EPS_LOSS + " (1)", SH_LOSS, [-4.95, -4.18, -3.79]),
        ("MR10", K19, "10-K__moderna10-k12312019.rows.txt", "FY19", "Moderna FY2019 10-K", "Item 6. Selected Consolidated Financial Data",
         "2019 | 2018 | 2017 | 2016", (2019, 2018, 2017, 2016), EPS_LOSS + " (1)", SH_LOSS, [-1.55, -4.95, -4.18, -3.79]),
        ("MR12", K20, "10-K__mrna-20201231.rows.txt", "FY20", "Moderna FY2020 10-K", "CONSOLIDATED STATEMENTS OF OPERATIONS",
         "2020 | 2019 | 2018", (2020, 2019, 2018), EPS_LOSS, SH_LOSS, [-1.96, -1.55, -4.95])]
for sid, acc, fname, fy, title, sec, hdr, years, eps_label, sh_label, want in TENK:
    p = path(acc, fname)
    s0 = start_at(p, sec)
    if sid == "MR12":                           # the statement itself, not the index of financial statements
        s0 = next(i for i, x in enumerate(lines(p)) if x == sec and i > start_at(p, "Item 6. Reserved"))
        quote(p, "Item 6. Reserved")
    header(p, hdr, s0, 12)
    n = len(years)
    rev = row(p, "Total revenue", s0, n)
    ni = row(p, "Net loss", s0, n)
    eps = row(p, eps_label, s0, n)
    sh = row(p, sh_label, s0, n)
    assert eps == want, (sid, eps)
    periods = {str(y): {"issuer": ISSUER, "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": round(rev[i] / 1e3, 3),
                        "net_income_m": round(ni[i] / 1e3, 3), "eps_diluted": eps[i], "diluted_shares_m": round(sh[i] / 1e6, 6),
                        "eps_pro_forma": None} for i, y in enumerate(years)}
    carried = {}
    if sid == "MR12":                           # Item 6 reserved: 2016-2017 carried from the latest earlier vintage that reports them
        prev = vintages[-1]
        assert prev["source"] == "MR10"
        for k in ("2016", "2017"):
            periods[k] = dict(prev["periods"][k])
            carried[k] = "MR10"
    day = source(sid, acc, p, title, ("Item 6, Selected Consolidated Financial Data" if sid != "MR12" else
                                      "the consolidated statements of operations (Item 6 is reserved)")
                 + ": total revenue, net loss, net loss per share attributable to common stockholders (basic and diluted) and its "
                 "weighted average shares; Item 5 (the listing and the dividend policy)")
    v = {"published": day, "source": sid, "kind": "10-K", "fy_label": fy, "periods": dict(sorted(periods.items())),
         "eps_basis": "net loss per share attributable to common stockholders, basic and diluted (GAAP; no filing prints a figure "
                      "excluding one-offs, and every year is a loss)"}
    if carried:
        v["carried_from"] = carried
    vintages.append(v)

# the FY2018 10-K/A: Part III only (no figure changes, so not a vintage)
pka = path("0001682852-19-000013", "10-K_A__moderna10-ka12312018.rows.txt")
source("MR8", "0001682852-19-000013", pka, "Moderna FY2018 10-K/A (Amendment No. 1)", "Part III only; no financial statement changes")
amend_quote = quote(pka, "The purpose of this Amendment is to amend Part III, Items 10 through 14 of the Original Form 10-K to include "
                         "information previously omitted")

# ── the Q4 releases: each year from the release until its 10-K (the CHTR q4_actuals encoding) ────────────────────────────────────
q4_actuals = []
p = path("0001682852-19-000004", "EX-99.1__exhibit991pressrelease0306.rows.txt")
s0 = start_at(p, "CONDENSED CONSOLIDATED STATEMENTS OF OPERATIONS")
header(p, "2018 | 2017 | 2018 | 2017", s0)
rev, ni = row(p, "Total revenue", s0, 4), row(p, "Net loss", s0, 4)
assert not any(re.search(r"per share", x, re.I) for x in lines(p)), "the Q4 2018 release prints no per-share figure"
day = source("MR6", "0001682852-19-000004", p, "Moderna Q4 2018 release (8-K of 2019-03-06, exhibit 99.1)",
             "the condensed consolidated statement of operations for the fourth quarter and the year 2018 (no per-share figure)")
q4_actuals.append({"published": day, "source": "MR6", "fy": 2018,
                   "period": {"issuer": ISSUER, "start": "2018-01-01", "end": "2018-12-31", "months": 12,
                              "revenue_m": round(rev[2] / 1e3, 3), "net_income_m": round(ni[2] / 1e3, 3), "eps_diluted": None,
                              "diluted_shares_m": None, "eps_pro_forma": None},
                   "note": "the release prints the year's net loss and no per-share figure"})
for sid, acc, fname, fy, hdr, eps_label, sh_label, want, title in (
        ("MR9", "0001193125-20-049112", "EX-99.1__d891209dex991.rows.txt", 2019, "2019 | 2018 | 2019 | 2018", EPS_LOSS, SH_LOSS,
         [-0.37, -1.14, -1.55, -4.95], "Moderna Q4 2019 release (8-K of 2020-02-26, exhibit 99.1)"),
        ("MR11", "0001193125-21-055687", "EX-99.1__d118084dex991.rows.txt", 2020, "2020 | 2019 | 2020 | 2019", "Net loss per share, basic and diluted",
         "Weighted average common shares used in net loss per share, basic and diluted", [-0.69, -0.37, -1.96, -1.55],
         "Moderna Q4 2020 release (8-K of 2021-02-25, exhibit 99.1)")):
    p = path(acc, fname)
    s0 = start_at(p, "CONDENSED CONSOLIDATED STATEMENTS OF OPERATIONS")
    header(p, hdr, s0)
    rev, ni, eps, sh = row(p, "Total revenue", s0, 4), row(p, "Net loss", s0, 4), row(p, eps_label, s0, 4), row(p, sh_label, s0, 4)
    assert eps == want, (sid, eps)
    day = source(sid, acc, p, title, "the condensed consolidated statement of operations for the fourth quarter and the year "
                 f"{fy}: total revenue, net loss, net loss per share (basic and diluted) and its weighted average shares")
    q4_actuals.append({"published": day, "source": sid, "fy": fy,
                       "period": {"issuer": ISSUER, "start": f"{fy}-01-01", "end": f"{fy}-12-31", "months": 12,
                                  "revenue_m": round(rev[2] / 1e3, 3), "net_income_m": round(ni[2] / 1e3, 3), "eps_diluted": eps[2],
                                  "diluted_shares_m": round(sh[2] / 1e6, 6), "eps_pro_forma": None},
                       "quarter_eps_diluted": eps[0], "prior_quarter_eps_diluted": eps[1]})

# ── the interim periods: each 10-Q's year to date (2019-2020) and each Q1-Q3 release's (2021); never a year ──────────────────────
interims = []
TENQ = [("MR13", "0001682852-19-000023", "10-Q__moderna10-q3312019.rows.txt", 2019, 1, EPS_LOSS, [-0.40, -1.16]),
        ("MR14", "0001682852-19-000031", "10-Q__moderna10-q6302019.rows.txt", 2019, 2, EPS_LOSS, [-0.41, -1.43, -0.81, -2.59]),
        ("MR15", "0001682852-19-000036", "10-Q__moderna10-q9302019.rows.txt", 2019, 3, EPS_LOSS, [-0.37, -1.32, -1.19, -3.91]),
        ("MR16", "0001682852-20-000010", "10-Q__moderna10-q3312020.rows.txt", 2020, 1, "Net loss per share, basic and diluted", [-0.35, -0.40]),
        ("MR17", "0001682852-20-000017", "10-Q__mrna-20200630.rows.txt", 2020, 2, "Net loss per share, basic and diluted",
         [-0.31, -0.41, -0.66, -0.81]),
        ("MR18", "0001682852-20-000023", "10-Q__mrna-20200930.rows.txt", 2020, 3, "Net loss per share, basic and diluted",
         [-0.59, -0.37, -1.26, -1.19])]
for sid, acc, fname, fy, q, eps_label, want in TENQ:
    p = path(acc, fname)
    s0 = start_at(p, "CONDENSED CONSOLIDATED STATEMENTS OF OPERATIONS")
    eps = row(p, eps_label, s0, len(want))
    assert eps == want, (sid, eps)
    ytd, prior = (eps[0], eps[1]) if q == 1 else (eps[2], eps[3])
    day = source(sid, acc, p, f"Moderna Q{q} {fy} 10-Q", "the condensed consolidated statement of operations: net loss per share, "
                 "basic and diluted, for the quarter and the year to date and their year-ago columns")
    interims.append({"published": day, "source": sid, "fy": fy, "q": q, "months": 3 * q, "quarter_eps_diluted": eps[0],
                     "ytd_eps_diluted": ytd, "prior_ytd_eps_diluted": prior})
for sid, acc, fname, q, want in (("MR19", "0001193125-21-152536", "EX-99.1__d343911dex991.rows.txt", 1, [2.84, -0.35]),
                                 ("MR20", "0001193125-21-236922", "EX-99.1__d209372dex991.rows.txt", 2, [6.46, -0.31, 9.30, -0.66]),
                                 ("MR21", "0001193125-21-319285", "EX-99.1__d603727dex991.rows.txt", 3, [7.70, -0.59, 17.00, -1.26])):
    p = path(acc, fname)
    s0 = start_at(p, "CONDENSED CONSOLIDATED STATEMENTS OF OPERATIONS")
    hl = "Earnings per share" if q == 1 else "Earnings (loss) per share:"
    s1 = next(i for i, x in enumerate(lines(p)) if i > s0 and x == hl)
    CHECK.setdefault(p, []).append(hl)
    eps = row(p, "Diluted", s1, len(want))
    assert eps == want, (sid, eps)
    ni = row(p, "Net income (loss)", s0, len(want))
    ytd, prior = (eps[0], eps[1]) if q == 1 else (eps[2], eps[3])
    day = source(sid, acc, p, f"Moderna Q{q} 2021 release (8-K, exhibit 99.1)", "the condensed consolidated statement of operations: "
                 "diluted earnings (loss) per share and net income (loss), for the quarter and the year to date and their year-ago columns")
    interims.append({"published": day, "source": sid, "fy": 2021, "q": q, "months": 3 * q, "quarter_eps_diluted": eps[0],
                     "ytd_eps_diluted": ytd, "prior_ytd_eps_diluted": prior,
                     "ytd_net_income_m": ni[0] if q == 1 else ni[2]})
interims.sort(key=lambda x: x["published"])

# ── the listing record, the name, the dividend policy ─────────────────────────────────────────────────────────────────────────
p1, p4, p5 = path("0001193125-18-323562", "S-1__d577473ds1.rows.txt"), path("0001193125-18-341958", "S-1_A__d611137ds1a.rows.txt"), \
    path("0001193125-18-344982", "424B4__d611137d424b4.rows.txt")
pk18 = path(K18, "10-K__moderna10-k12312018.rows.txt")
p8 = path("0001193125-18-341735", "8-A12B__d662736d8a12b.rows.txt")
day = source("MR3", "0001193125-18-341735", p8, "Moderna Form 8-A12B of 2018-12-04", "the registration of the common stock on Nasdaq")
listings = [
    {"published": SOURCES["MR4"]["published"], "source": "MR4", "kind": "offering", "issuer": ISSUER,
     "quote": quote(p4, "Prior to this offering, there has been no public market for our common stock.")},
    {"published": day, "source": "MR3", "kind": "registration", "issuer": ISSUER,
     "quote": quote(p8, "Common Stock, $0.0001 par value per share | The NASDAQ Stock Market LLC")},
    {"published": SOURCES["MR5"]["published"], "source": "MR5", "kind": "offering", "issuer": ISSUER,
     "quote": quote(p5, "Our common stock has been approved for listing on the Nasdaq Global Select Market under the symbol “MRNA.”")},
    {"published": SOURCES["MR7"]["published"], "source": "MR7", "kind": "listing", "issuer": ISSUER,
     "exchange": "Nasdaq Global Select Market", "symbol": "MRNA", "effective": "2018-12-07",
     "quote": quote(pk18, 'Our common stock began trading on the Nasdaq Global Select Market under the symbol "MRNA" on December 7, 2018. '
                          "Prior to that time, there was no public market for our common stock.")},
]
company_names = [{"published": SOURCES["MR1"]["published"], "source": "MR1", "company": ISSUER,
                  "quote": quote(p1, "In August 2018, we changed our name from Moderna Therapeutics, Inc. to Moderna, Inc.")}]
history_quote = quote(p5, "We were incorporated under the laws of the State of Delaware on July 22, 2016. We are the successor in interest "
                          "to Moderna LLC, a limited liability company formed under the laws of the State of Delaware in 2013. Moderna LLC "
                          "was the successor in interest to Moderna Therapeutics, Inc., a Delaware corporation incorporated in 2009 as "
                          "Newco LS18, Inc. by Flagship Pioneering.")
no_dividend = [{"published": SOURCES["MR5"]["published"], "source": "MR5",
                "quote": quote(p5, "We do not currently intend to declare or pay cash dividends on our capital stock.")}]
for sid, acc, fname in (("MR7", K18, "10-K__moderna10-k12312018.rows.txt"), ("MR10", K19, "10-K__moderna10-k12312019.rows.txt")):
    no_dividend.append({"published": SOURCES[sid]["published"], "source": sid,
                        "quote": quote(path(acc, fname), "We have never declared or paid cash dividends on our common stock")})

facts = {
    "_doc": ("Point-in-time fact sheet for MRNA (Moderna, Inc., CIK 1682852; EDGAR's former name Moderna Therapeutics, Inc.), generated "
             "by retro/generators/mrna/gen_mrna.py from the filings; every value is tied to a source and becomes visible only on or after "
             "its 'published' date (EDGAR's acceptance time in ET: accepted at or after 16:00, the next trading day). It holds what decides "
             "whether a date can be built under method r2, and nothing else: each offering document's and 10-K's annual history, each Q4 "
             "release's year until its 10-K, the interim periods, the listing record, the name, the no-dividend statements and the price "
             "basis. No share of Moderna traded before 2018-12-07, and every full year any filing to 2021-12-31 reports (2016 to 2020) is a "
             "loss per share, so no date of 2008-2021 has a full year of positive EPS to anchor a P/E and none is built (retro/README.md, "
             "\"MRNA\"). No print, guide, signal or theme event is transcribed, and the builder refuses any date that passes the gate "
             "until they are."),
    "ticker": "MRNA",
    "company": ISSUER,
    "price_basis": ("Yahoo's MRNA series is Moderna, Inc.'s common stock (Nasdaq Global Select Market: MRNA) from its first point, "
                    "2018-12-07 (firstTradeDate), the first trading day the FY2018 10-K states; Yahoo's series records no split and no "
                    "dividend. No share of the issuer or its predecessors (Moderna LLC, Moderna Therapeutics, Inc.) traded before it."),
    "series_start": "2018-12-07",
    "sources": SOURCES,
    "history_vintages": sorted(vintages, key=lambda v: v["published"]),
    "q4_actuals": q4_actuals,
    "interims": interims,
    "listings": sorted(listings, key=lambda x: x["published"]),
    "company_names": company_names,
    "corporate_history": [{"published": SOURCES["MR5"]["published"], "source": "MR5", "quote": history_quote}],
    "no_dividend": no_dividend,
    "amendments": [{"published": SOURCES["MR8"]["published"], "source": "MR8", "quote": amend_quote,
                    "note": "Part III only: not a vintage (no figure the gate reads changes)"}],
    "prints": [], "guides": [], "dividends": [], "events": [], "splits": [],
}
out = A.out or os.path.join(REPO, "retro", "facts", "MRNA.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_mrna.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(SOURCES)} sources, {len(vintages)} vintages, {len(q4_actuals)} Q4 releases, {len(interims)} interims, "
      f"{len(listings)} listing facts; checklist {cl}: {sum(len(v) for v in CHECK.values())} strings")
