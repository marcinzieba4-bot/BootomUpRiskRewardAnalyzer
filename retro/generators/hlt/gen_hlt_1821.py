#!/usr/bin/env python3
"""Extend retro/facts/HLT.json (Hilton Worldwide Holdings Inc., CIK 1585689, NYSE: HLT) with 2018-2021 from the company's own filings.

The 2013-2017 sheet (gen_hlt.py) is the base: every earlier source, vintage, print, dividend, program, deal, theme reading, the split, the
distributions and the rule-T block are asserted unchanged, and this script only appends (retro/README.md, "HLT 2018-2021"). As before, each
figure is read from its own row by label, every rate, margin and one-off test is computed here, never typed, and every quoted sentence is
asserted in its own filing. Only filings accepted by 2021-12-31 are read: the sixteen earnings releases of Q4 2017 to Q3 2021 (statement,
system-wide statistics, Adjusted EBITDA margin table, reconciliation of special items, outlook), the FY2017-FY2020 10-Ks (Item 6, statements,
earnings per share and segment notes, the durability and theme words), the 8-K of 2020-03-10 withdrawing the outlook, the 8-K of 2020-04-16
suspending the dividend, and every other 8-K by item and opening text. Run:

    python3 retro/tools/edgar.py index 1585689 <dir>
    python3 retro/tools/edgar.py fetch 1585689 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 -I retro/generators/hlt/gen_hlt_1821.py --filings <dir>            # appends to retro/facts/HLT.json
    python3 -I retro/generators/hlt/gen_hlt_1821.py --filings <dir> --check    # compares with the committed sheet instead
    python3 -I retro/tools/verbatim.py <dir>/checklist_hlt_1821.json

A later range (2022-2026) appends with its own generator, asserting this sheet's facts unchanged.
"""
import argparse
import copy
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
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/); outside the repo")
_ap.add_argument("--check", action="store_true", help="compare with the committed sheet instead of writing it")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

OUT = os.path.join(REPO, "retro", "facts", "HLT.json")
START, CUT = "2018-01-01", "2021-12-31"
ET = ZoneInfo("America/New_York")
CIK = 1585689
LISTS = ("history_vintages", "restatements", "prints", "guide_words", "guides", "dividends", "buyback_programs", "events", "splits", "distributions",
         "company_names", "theme_reads", "deals")
with open(OUT, encoding="utf-8") as fh:
    COMMITTED = json.load(fh)


def base_of(f):
    """The 2013-2017 part of a sheet: every fact published before 2018."""
    b = copy.deepcopy(f)
    b["sources"] = {k: v for k, v in b["sources"].items() if v["published"] < START}
    for k in LISTS:
        b[k] = [x for x in b[k] if x["published"] < START]
    b.pop("adds_nothing_1821", None)
    return b


def to_2021(f):
    """A sheet without what gen_hlt_2226.py appends: every fact published by 2021-12-31."""
    b = copy.deepcopy(f)
    b["sources"] = {k: v for k, v in b["sources"].items() if v["published"] <= CUT}
    for k in LISTS:
        b[k] = [x for x in b[k] if x["published"] <= CUT]
    b.pop("adds_nothing_2226", None)
    b.pop("listings", None)
    return b


COMMITTED = to_2021(COMMITTED)
BASE = base_of(COMMITTED)
if not A.check:
    assert BASE == COMMITTED, "the committed sheet already holds 2018-2021: run with --check, or start from the 2013-2017 sheet"
assert len(BASE["sources"]) == 28 and len(BASE["prints"]) == 16 and len(BASE["history_vintages"]) == 7 and BASE["prints"][-1]["quarter"] == "Q3 2017"
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "eightk", "tenq") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def quote(p, s):
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace(" ", "")
    if c in ("--", "—", "-", "―", "–"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    return -float(c.strip("()")) if neg else float(c.strip("()"))


def cells(x):
    """The numeric cells of a row, the label and the percentages left out."""
    out = []
    for c in x.split("|")[1:]:
        c = c.strip()
        if not c or c.endswith("%"):
            continue
        try:
            out.append(num(c))
        except ValueError:
            continue
    return out


def at(p, start_re, nth=0, lo=0):
    """The index of the nth line from lo on that matches the pattern at its start."""
    hits = [i for i, x in enumerate(lines(p)) if i >= lo and re.match(start_re, x)]
    assert hits, (p, start_re, lo)
    return hits[nth]


def take(p, i, n):
    """The numeric cells of line i (at least n), the line kept in the checklist."""
    CHECK.setdefault(p, []).append(lines(p)[i])
    v = cells(lines(p)[i])
    assert len(v) >= n, (p, lines(p)[i])
    return v


def published(acc):
    """The acceptance-time rule: accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert START <= r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"

# ── the filings ──────────────────────────────────────────────────────────────
K17, K18, K19, K20 = "0001585689-18-000033", "0001585689-19-000034", "0001585689-20-000013", "0001585689-21-000016"
WITHDRAWN, SUSPEND = "0001585689-20-000056", "0001585689-20-000088"
RELS = [("Q4 2017", 2017, 4, "0001585689-18-000030"), ("Q1 2018", 2018, 1, "0001585689-18-000083"), ("Q2 2018", 2018, 2, "0001585689-18-000120"),
        ("Q3 2018", 2018, 3, "0001585689-18-000140"), ("Q4 2018", 2018, 4, "0001585689-19-000032"), ("Q1 2019", 2019, 1, "0001585689-19-000083"),
        ("Q2 2019", 2019, 2, "0001585689-19-000126"), ("Q3 2019", 2019, 3, "0001585689-19-000153"), ("Q4 2019", 2019, 4, "0001585689-20-000010"),
        ("Q1 2020", 2020, 1, "0001585689-20-000107"), ("Q2 2020", 2020, 2, "0001585689-20-000147"), ("Q3 2020", 2020, 3, "0001585689-20-000174"),
        ("Q4 2020", 2020, 4, "0001585689-21-000011"), ("Q1 2021", 2021, 1, "0001585689-21-000061"), ("Q2 2021", 2021, 2, "0001585689-21-000099"),
        ("Q3 2021", 2021, 3, "0001585689-21-000115")]
R = {q: acc for q, _, _, acc in RELS}
EXH, K = "EX-99.1__*", "10-K__*"
ORDER = [(R["Q4 2017"], EXH, None), (K17, K, "Hilton FY2017 10-K"), (R["Q1 2018"], EXH, None), (R["Q2 2018"], EXH, None), (R["Q3 2018"], EXH, None),
         (R["Q4 2018"], EXH, None), (K18, K, "Hilton FY2018 10-K"), (R["Q1 2019"], EXH, None), (R["Q2 2019"], EXH, None), (R["Q3 2019"], EXH, None),
         (R["Q4 2019"], EXH, None), (K19, K, "Hilton FY2019 10-K"),
         (WITHDRAWN, EXH, "Hilton 8-K of 2020-03-10, exhibit 99.1: the first quarter and full year 2020 outlook withdrawn"),
         (SUSPEND, "8-K__*", "Hilton 8-K of 2020-04-16: liquidity measures, dividends and share repurchases suspended"),
         (R["Q1 2020"], EXH, None), (R["Q2 2020"], EXH, None), (R["Q3 2020"], EXH, None), (R["Q4 2020"], EXH, None), (K20, K, "Hilton FY2020 10-K"),
         (R["Q1 2021"], EXH, None), (R["Q2 2021"], EXH, None), (R["Q3 2021"], EXH, None)]
NEW_SOURCES, SID, P, DAY = {}, {}, {}, {}
for n, (acc, pattern, title) in enumerate(ORDER, 29):
    p = path(acc, pattern + ".rows.txt")
    day, filed = published(acc)
    name = os.path.basename(p).split("__")[1].replace(".rows.txt", "")
    title = title or f"Hilton {next(q for q in R if R[q] == acc)} earnings release (8-K, exhibit 99.1)"
    NEW_SOURCES[f"HLT{n}"] = {"published": day, "filed": filed, "title": title,
                              "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{name}.htm"}
    SID[acc], P[acc], DAY[acc] = f"HLT{n}", p, day
assert [s["published"] for s in NEW_SOURCES.values()] == sorted(s["published"] for s in NEW_SOURCES.values())
k17, k18, k19, k20 = (P[a] for a in (K17, K18, K19, K20))

# ── the releases ─────────────────────────────────────────────────────────────
MAN = "Other revenues from managed and franchised properties"


def release(p, q, fy):
    """One quarter with the year-ago quarter the release sets beside it: the last cell of a 2017 row (the pro forma column, the comparison the
    release's words make), the second cell from 2018, when the releases give one year-ago column."""
    pf = fy == 2017
    two = lambda v: (v[0], v[-1]) if pf else (v[0], v[1])
    s = at(p, r"(CONDENSED )?CONSOLIDATED STATEMENTS OF OPERATIONS( AND)?$")
    raw, rep = {}, {}
    tot = take(p, at(p, r"Total revenues \|", 0, s), 2)
    raw["rev_m"], raw["rev_prior_m"] = two(tot)
    parts = [take(p, at(p, rx, 0, s), 2) for rx in (r"Franchise( and licensing)? fees \|", r"Base and other management fees \|", r"Incentive management fees \|", r"Other revenues \|")]
    raw["fees_m"], raw["fees_prior_m"] = (sum(two(v)[k] for v in parts) for k in (0, 1))
    raw["mf_fees_m"], raw["mf_fees_prior_m"] = (sum(two(v)[k] for v in parts[:3]) for k in (0, 1))
    t = at(p, r"System-wide \|")
    head = " ".join(lines(p)[at(p, r"COMPARABLE.*HOTEL OPERATING STATISTICS$"):t])
    assert "Three Months Ended" in head and "Year Ended" not in head and "Six Months" not in head and "Nine Months" not in head, (q, head[:200])
    v = [num(re.sub(r"\)%$", ")", c.strip()).rstrip("%")) for c in lines(p)[t].split("|")[1:] if c.strip() and c.strip() not in ("pts.", "pts")]
    CHECK.setdefault(p, []).append(lines(p)[t])
    assert len(v) == 6, (q, lines(p)[t])
    raw["occupancy"], raw["occupancy_pts"], raw["revpar"], raw["revpar_pct"] = v[0], v[1], v[4], v[5]
    m = at(p, r"Total revenues, (excluding other revenues from managed and franchised properties|as adjusted) \|")
    assert re.match(r"Adjusted EBITDA \|", lines(p)[m + 1]), (q, lines(p)[m + 1])
    raw["rev_ex_m"], raw["rev_ex_prior_m"] = two(take(p, m, 2))
    raw["aebitda_m"], raw["aebitda_prior_m"] = two(take(p, m + 1, 2))
    n0 = at(p, r"NET INCOME.*ADJUSTED FOR SPECIAL ITEMS( AND)?$", 0, s)
    e1 = at(p, r"Diluted EPS( from continuing operations)?, as reported(\(\d\))? \|", 0, n0)
    e2 = at(p, r"Diluted EPS, adjusted for special items(\(\d\))? \|", 0, n0)
    gq, aq = take(p, e1, 2), take(p, e2, 2)
    ni = take(p, at(p, r"Net income( \(loss\))?, adjusted for special items \|", 0, n0), 2)
    nr = take(p, at(p, r"(Net income|Net income \(loss\)|Income \(loss\) from continuing operations) attributable to Hilton stockholders.*as reported \|", 0, n0), 2)
    raw["eps_q"], raw["eps_q_prior"], raw["eps_adj"], raw["eps_adj_prior"] = gq[0], gq[1], aq[0], aq[1]
    if pf:
        pe = take(p, at(p, r"Diluted EPS, adjusted for special items, including pro forma adjustments\(\d\) \|", 0, e2), 1)
        rep["eps_adj_prior"], raw["eps_adj_prior"] = aq[1], pe[0]
        rep["rev_prior_m"], rep["fees_prior_m"] = tot[1], sum(x[1] for x in parts)
        rep["rev_ex_prior_m"], rep["aebitda_prior_m"] = take(p, m, 3)[1], take(p, m + 1, 3)[1]
        raw["as_reported"] = rep
    ws = [i for i, x in enumerate(lines(p)) if s < i < s + 60 and re.match(r"Weighted average shares outstanding", x)]
    raw["dil_sh_m"] = take(p, at(p, r"Diluted(\(1\))? \|", 0, ws[0]), 2)[0]
    year = {"eps_gaap": gq[2], "eps_gaap_prior": gq[3], "eps_adj": aq[2], "eps_adj_prior": aq[3], "ni": nr[2], "ni_prior": nr[3], "ni_adj": ni[2],
            "ni_adj_prior": ni[3]} if q[:2] == "Q4" else None
    return raw, year


def derived(r):
    m = lambda a, b: a / b * 100
    return {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "fees_pct": pct(r["fees_prior_m"], r["fees_m"]),
            "revpar_pct": r["revpar_pct"], "occupancy": r["occupancy"], "occupancy_bp": round(r["occupancy_pts"] * 100, 1),
            "ebitda_margin": round(m(r["aebitda_m"], r["rev_ex_m"]), 2),
            "ebitda_margin_bp": round((m(r["aebitda_m"], r["rev_ex_m"]) - m(r["aebitda_prior_m"], r["rev_ex_prior_m"])) * 100, 1)}


QN = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}


def guide_of(p, head):
    i = at(p, re.escape(head) + "$", 0, at(p, "Outlook$"))
    sec = []
    for x in lines(p)[i + 1:]:
        if re.match(r"(Full Year|First Quarter|Second Quarter|Third Quarter|Fourth Quarter) 20\d\d$|Conference Call$", x):
            break
        sec.append(x)

    def find(rx):
        x = next((x for x in sec if re.search(rx, x)), None)
        if x:
            quote(p, x)
        return re.search(rx, x) if x else None
    two = lambda m: [float(m.group(1)), float(m.group(2))]
    gaap = find(r"Diluted EPS, before special items, is projected to be between \$(\d+\.\d+) and \$(\d+\.\d+)")
    adj = find(r"Diluted EPS, adjusted for special items, is projected to be between \$(\d+\.\d+) and \$(\d+\.\d+)")
    fee = find(r"Management and franchise fee revenue is projected to increase between ([\d.]+) percent and ([\d.]+) percent compared to [^.]*")
    rv = r"System-wide (?:comparable )?RevPAR is expected to "
    rp = find(rv + r"increase between ([\d.]+) percent and ([\d.]+) percent")
    one, upto, flat = find(rv + r"increase approximately ([\d.]+) percent"), find(rv + r"be flat to ([\d.]+) percent growth"), find(rv + r"be roughly flat")
    assert gaap and adj and fee and [bool(x) for x in (rp, one, upto, flat)].count(True) == 1, (p, head, sec)
    revpar = two(rp) if rp else [float(one.group(1))] * 2 if one else [0.0, float(upto.group(1))] if upto else [0.0, 0.0]
    return {"gaap": two(gaap), "adj": two(adj), "fees": two(fee), "revpar": revpar, "fees_quote": fee.group(0)}


# from the new revenue standard the company's adjusted figure also leaves out items of every quarter, so it no longer excludes only one-offs
# (the NKE FY2007, MSFT and MAR 2018 rule): EPS is GAAP, and the guide is the release's own GAAP range, "before special items"
GAAP_FROM = DAY[R["Q1 2018"]]
prints, YEAR = [], {}
for q, fy, qn, acc in RELS:
    p = P[acc]
    raw, year = release(p, q, fy)
    gfy, gq = fy + (qn == 4), qn % 4 + 1
    shares_note = "the quarter's diluted shares, as the release prints them"
    x = {"quarter": q, "fy": fy, "q": qn, "published": DAY[acc], "source": SID[acc], "release": DAY[acc],
         "release_time": NEW_SOURCES[SID[acc]]["filed"], "raw": raw, **derived(raw), "shares_note": shares_note,
         "next_print": f"Q{gq} {gfy} results (the release date was not yet public)"}
    if fy < 2020:
        y, n = guide_of(p, f"Full Year {gfy}"), guide_of(p, f"{QN[gq]} Quarter {gfy}")
        basis = "gaap" if DAY[acc] >= GAAP_FROM else "adj"
        x["guide"] = {"fy": gfy, "eps": y[basis], "fees": y["fees"], "revpar": y["revpar"], "quarter": f"Q{gq} {gfy}", "q_eps": n[basis], "q_fees": n["fees"],
                      "q_revpar": n["revpar"], "q_fees_quote": n["fees_quote"], "eps_adj": y["adj"], "q_eps_adj": n["adj"]}
        if basis == "gaap":
            x["guide"]["eps_basis"] = "GAAP"
        else:
            assert y["adj"] == y["gaap"] and n["adj"] == n["gaap"]      # the first guide on the new standard: both figures are the same
    else:
        assert not [z for z in lines(p) if re.match(r"Outlook$|(Full Year|(First|Second|Third|Fourth) Quarter) 20\d\d$", z)], (q, "an outlook to read")
        x["guide"] = None
    if fy == 2017:
        x["comparison_note"] = BASE["prints"][-1]["comparison_note"]
        quote(p, "pro forma")
    if q == "Q4 2019":
        x["guide"]["caveat"] = quote(p, "Hilton's outlook excludes any potential impact of the coronavirus")
    prints.append(x)
    if year:
        YEAR[fy] = {**year, "source": SID[acc], "published": DAY[acc], "acc": acc}
assert all("before the open" in x["release_time"] for x in prints)

# the basis change in the filings' own words: the reconciling line of every quarter, and the redefinition of 2019
quote(P[R["Q4 2018"]], "Beginning with the first quarter of 2019, the Company will modify its non-GAAP financial measures of net income, adjusted for special items, and "
      "diluted EPS, adjusted for special items, to exclude from net income: (i) FF&E replacement reserves and (ii) the amortization of intangible assets that were "
      "recorded at their fair value in October 2007")
for q, fy, _, acc in RELS:
    i = [k for k, z in enumerate(lines(P[acc])) if re.match(r"Net other expenses( \(revenues\))? from managed and franchised properties \|", z)]
    assert bool(i) == (fy >= 2018), q
    if i:
        take(P[acc], i[0], 2)

# ── the annual data ──────────────────────────────────────────────────────────
sel = lambda p: at(p, r"Item 6\. Selected Financial Data$")
yrs = lambda y: tuple(str(k) for k in range(y, y - 5, -1))


def five(p, rx, y):
    v = take(p, at(p, rx, 0, sel(p)), 5)
    assert len(v) == 5, (p, rx)
    return dict(zip(yrs(y), v))


KS = {2017: (K17, k17), 2018: (K18, k18), 2019: (K19, k19), 2020: (K20, k20)}
REV = {y: five(p, r"Total revenues \|", y) for y, (_, p) in KS.items()}
NET = {y: five(p, r"Income \(loss\) from continuing operations, net of taxes \|", y) for y, (_, p) in KS.items()}
EPS = {y: five(p, r"Diluted \|", y) for y, (_, p) in KS.items()}
SHR = {}
for y, (_, p) in KS.items():
    v = take(p, at(p, r"Weighted average shares outstanding(\(1\))? \|", 0, at(p, r"Diluted EPS:$")), 3)
    SHR[y] = dict(zip(yrs(y)[:3], v))
for y in KS:
    assert YEAR[y]["eps_gaap"] == EPS[y][str(y)] and (y == 2017 or YEAR[y]["eps_gaap_prior"] == EPS[y][str(y - 1)]), y
B7 = BASE["history_vintages"][-1]
assert all(REV[2017][y] == round(B7["revenue_usd_b"][y] * 1000) for y in ("2013", "2014", "2015", "2016"))      # the recast of 2017-05-24 stands


def items(q, rx):
    """The year's cell of a special item in a Q4 release's reconciliation (0 if the line is absent)."""
    p = P[R[q]]
    n0 = at(p, r"NET INCOME.*ADJUSTED FOR SPECIAL ITEMS( AND)?$")
    end = at(p, r"Total special items before tax", 0, n0)
    hit = [i for i in range(n0, end) if re.match(rx, lines(p)[i])]
    return take(p, hit[0], 4)[2] if hit else 0.0


def company(y, a, gaap, ni, adj, ni_adj, words):
    return {"fy": y, "net_income_m": ni, "eps_gaap": gaap, "core_m": ni_adj, "distorted": ni < ni_adj / 2 or ni > 2 * ni_adj, "company_figure": adj, "kept": True,
            "items_m": words, "source": a["source"]}


def listed(y, q):
    """The AAPL FY2002 test and its AVGO mirror on the one-off lines of the Q4 release, summed before any tax effect."""
    a = YEAR[y]
    L = {n: items(q, rx) for n, rx in (("asset dispositions", r"Asset dispositions"), ("financing transactions", r"Financing transactions"), ("tax-related adjustments", r"Tax-related"),
                                       ("reorganization costs", r"Reorganization costs"), ("impairment losses", r"Impairment losses"), ("other adjustments", r"Other adjustments"))}
    L = {n: v for n, v in L.items() if v}
    core = a["ni"] + sum(L.values())
    c, b = sum(v for v in L.values() if v > 0), -sum(v for v in L.values() if v < 0)
    bad = (c > b and a["ni"] < core / 2) or (b > c and a["ni"] > 2 * core)
    return {"fy": y, "net_income_m": a["ni"], "listed_charges_m": c, "listed_benefits_m": b,
            "items_m": "; ".join(f"{n} {v:+.0f}" for n, v in L.items()) + " ($ million before tax, the Q4 release's one-off lines)", "eps_gaap": a["eps_gaap"],
            "core_m": round(core, 1), "distorted": bad, "company_figure": None, "kept": not bad and a["ni"] > 0, "source": a["source"]}


TEST = {**B7["one_off_tests"],
        "2016": company(2016, YEAR[2017], YEAR[2017]["eps_gaap_prior"], YEAR[2017]["ni_prior"], YEAR[2017]["eps_adj_prior"], YEAR[2017]["ni_adj_prior"],
                        "the release's table of special items, continuing operations"),
        "2017": company(2017, YEAR[2017], YEAR[2017]["eps_gaap"], YEAR[2017]["ni"], YEAR[2017]["eps_adj"], YEAR[2017]["ni_adj"], "the release's table of special items"),
        "2018": listed(2018, "Q4 2018"), "2019": listed(2019, "Q4 2019"), "2020": listed(2020, "Q4 2020")}
assert [TEST[str(y)]["kept"] for y in range(2016, 2021)] == [True] * 4 + [False] and TEST["2020"]["core_m"] < 0, TEST
one20 = TEST["2020"]["listed_charges_m"] - TEST["2020"]["listed_benefits_m"]
EXCL20 = (f"a loss, {usd(YEAR[2020]['eps_gaap'])}, and still a loss without the one-off lines the Q4 2020 release lists (${one20:.0f} million before tax against a net loss of "
          f"${-YEAR[2020]['ni']:.0f} million); the company's adjusted ${YEAR[2020]['eps_adj']:.2f} also leaves out the balance of reimbursed costs, the amortization of 2007's "
          "intangible assets and FF&E replacement reserves, which recur, so no figure excluding only one-offs is published")

# ── the segments, cash flow and words ──
FEE, OWN = r"Management and franchise(\(\d\))* \|", r"Ownership(\(\d\))* \|"


def groups_at(p, y):
    """Segment revenues, and the statement's cost reimbursements of managed and franchised hotels, with their growth."""
    j = at(p, r"Segment revenues \|")
    f = lambda i: take(p, i, 2)[:2]
    a, b, tot, man = f(j - 2), f(j - 1), f(j), f(at(p, re.escape(MAN) + r" \|", 0, at(p, r"CONSOLIDATED STATEMENTS OF OPERATIONS$")))
    assert re.match(FEE, lines(p)[j - 2]) and re.match(OWN, lines(p)[j - 1]) and a[0] + b[0] == tot[0] and a[1] + b[1] == tot[1], (y, a, b, tot)
    return [[n, v[0], pct(v[1], v[0])] for n, v in (("Management and franchise", a), ("Ownership", b), ("Hotel cost reimbursements", man))]


def cash(p):
    i = at(p, r"Capital expenditures for property and equipment \| \(")
    o = [k for k, x in enumerate(lines(p)) if k < i and re.match(r"Net cash provided by operating activities \|", x)][-1]
    return round((take(p, o, 3)[0] + take(p, i, 3)[0]) / 1000, 4)


CYC = "The hospitality industry is cyclical, and demand generally follows, on a lagged basis, key macroeconomic indicators."
FIX = {**{k: "The costs of running a hotel tend to be more fixed than variable." for k in (K17, K18, K19)},
       K20: "The costs of running a hotel, including personnel costs, rent, property taxes, insurance and utilities, tend to be more fixed than variable."}
OTA = "A significant percentage of hotel rooms for individual guests are booked through internet travel intermediaries"
SHARING = "home and apartment sharing services"
ADJ = {"2016": YEAR[2017]["eps_adj_prior"], "2017": YEAR[2017]["eps_adj"], "2018": YEAR[2018]["eps_gaap"], "2019": YEAR[2019]["eps_gaap"]}
WHEN = {"2016": YEAR[2017]["published"], "2017": YEAR[2017]["published"], "2018": YEAR[2018]["published"], "2019": YEAR[2019]["published"]}
SPIN_WORDS = ("FY12-FY15 hold Park Hotels & Resorts and Hilton Grand Vacations, as no filing to date prints an adjusted figure of theirs without the two; FY16 is $1.16 "
              "without them, first printed in the Q4 2017 release, a seam as published")
assert ADJ["2016"] == 1.16 and ADJ["2017"] == 2.0
NORM17 = ("diluted EPS adjusted for the special items each Q4 release names (the company's figure) from FY12, GAAP for FY11, for which none is published; FY17 leaves out a "
          "provisional $665 million tax benefit of the Tax Cuts and Jobs Act, a loss on debt extinguishment and spin-off costs (GAAP "
          f"{usd(YEAR[2017]['eps_gaap'])}); " + SPIN_WORDS)
quote(P[R["Q4 2017"]], "the Company recognized an aggregate provisional tax benefit of $665 million related to the Tax Cuts and Jobs Act enacted in December 2017.")
NORM18 = ("diluted EPS adjusted for special items (the company's figure) for FY12-FY17, GAAP for FY11 and from FY18: under the revenue standard of 2018 the company's "
          "adjusted figure also leaves out 'Net other expenses from managed and franchised properties', a balance of every quarter, so it no longer excludes only one-offs; "
          f"FY17 stays at the Q4 2017 release's $2.00, the last figure that does (GAAP {usd(YEAR[2018]['eps_gaap_prior'])} on the new standard, with a $600 million "
          "tax benefit); " + SPIN_WORDS)
assert items("Q4 2017", r"Tax-related") == -665 and take(P[R["Q4 2018"]], at(P[R["Q4 2018"]], r"Tax-related adjustments\(3\) \|"), 4)[3] == -600
REV_NOTE = {2017: "total revenues of continuing operations, without Park Hotels & Resorts and Hilton Grand Vacations, from 2012; 2011 holds them, a seam as published",
            2018: "total revenues of continuing operations; 2011 holds Park Hotels & Resorts and Hilton Grand Vacations, and from 2016 the figures follow the revenue standard "
                  "adopted in 2018: two seams as published"}


def vintage(y, prev):
    acc, p = KS[y]
    ys = [str(k) for k in range(max(2011, y - 9), y + 1)]
    carry = lambda key, dates, new: ({k: new.get(k, prev[key].get(k)) for k in ys},
                                     {k: (DAY[acc] if k in new else prev[dates].get(k, prev["published"])) for k in ys})
    rev = {k: (REV[y][k] / 1000 if k in REV[y] else prev["revenue_usd_b"][k]) for k in ys}
    gaap, gaap_pub = carry("eps_gaap", "gaap_published", EPS[y])
    sh, sh_pub = carry("diluted_shares_m", "shares_published", SHR[y])
    norm_ = {k: ADJ.get(k, prev["eps_normalized"].get(k)) for k in ys if k != "2020"}
    npub = {k: WHEN.get(k, prev["eps_published"].get(k)) for k in norm_}
    ex = {"2020": EXCL20} if y == 2020 else {k: v for k, v in prev["eps_excluded"].items() if int(k) > y - 10}
    assert None not in norm_.values() and None not in npub.values()
    a = YEAR[y]
    pti = take(p, at(p, r"Income( \(loss\))?( from continuing operations)? before income taxes \|", 0,
                     at(p, r"CONSOLIDATED STATEMENTS OF OPERATIONS$")), 3)
    also = sorted({s for s in [a["source"], YEAR[2017]["source"], prev["source"], *prev["also_sources"]]}, key=lambda s: int(s[3:]))
    fyl = f"FY{y % 100}"
    v = {"published": DAY[acc], "source": SID[acc], "kind": "10-K", "fy_label": fyl, "also_sources": also,
         "periods": {k: {"issuer": "Hilton Worldwide Holdings Inc.", "start": f"{k}-01-01", "end": f"{k}-12-31", "months": 12, "revenue_m": REV[y][k],
                         "net_income_m": NET[y][k], "eps_diluted": EPS[y][k], "eps_pro_forma": None} for k in sorted(EPS[y])},
         "eps_normalized": norm_, "eps_gaap": gaap, "eps_published": npub, "gaap_published": gaap_pub, "eps_excluded": ex,
         "one_off_tests": {k: TEST[k] for k in sorted({*ys, *ex})},
         "revenue_usd_b": {k: round(v, 4) for k, v in rev.items()}, "diluted_shares_m": sh, "shares_published": sh_pub,
         "revenue_note": REV_NOTE[min(y, 2018)], "shares_note": B7["shares_note"], "normalization": NORM17 if y == 2017 else NORM18, "check_year": y,
         "adj_net_margin": round((a["ni_adj"] if y == 2017 else a["ni"]) / REV[y][str(y)] * 100, 2),
         "prev_fy_pretax_margin": round(pti[0] / REV[y][str(y)] * 100, 2), "prev_fy_sales_growth": pct(REV[y][str(y - 1)], REV[y][str(y)]),
         "groups": groups_at(p, y), "groups_basis": f"{y} revenues by segment, and the cost reimbursements of managed and franchised hotels (FY{y} 10-K); fees between segments are in",
         "fcf_b": cash(p), "fcf_label": fyl, "words_from": f"FY{y} 10-K", "why_quotes": [quote(p, CYC), quote(p, FIX[acc])], "ota_quote": quote(p, OTA),
         "sharing_quote": quote(p, SHARING)}
    if y > 2017:
        v["eps_basis"] = "GAAP"
    if y == 2020:
        quote(p, "In April 2020, we pre-sold Hilton Honors points to American Express for $1.0 billion in cash")
        v["fcf_note"] = "with $1.0 billion from loyalty points sold in advance"
    return v


vint = []
for y in KS:
    vint.append(vintage(y, vint[-1] if vint else B7))
for x in prints:            # a Q4 release's own full year; the 10-K of the same day replaces it, so no weekly date falls between the two
    if x["q"] == 4:
        y = x["fy"]
        v = next(v for v in vint if v["check_year"] == y)
        assert v["published"] == x["published"]
        out = y == 2020
        x["fy_actual"] = {"fy": y, "eps": None if out else ADJ[str(y)], "eps_gaap": YEAR[y]["eps_gaap"], "revenue_m": REV[y][str(y)], "diluted_shares_m": SHR[y][str(y)],
                          "adj_net_margin": v["adj_net_margin"], "pretax_margin": v["prev_fy_pretax_margin"], "sales_growth": v["prev_fy_sales_growth"],
                          "one_off_test": TEST[str(y)], "excluded": out, "restates_eps": {"2016": ADJ["2016"]} if y == 2017 else {},
                          "note": f"FY{y % 100} " + (EXCL20 if out else f"{usd(ADJ[str(y)])}" + (" adjusted for special items" if y == 2017 else " GAAP"))}
        if out:
            x["fy_actual"]["excluded_note"] = EXCL20

# ── the withdrawal, dividends, repurchases ──
guides = [{"published": DAY[WITHDRAWN], "source": SID[WITHDRAWN], "doc": "8-K of 2020-03-10", "fy": 2020, "withdrawn": ["eps", "fees", "revpar", "q_eps", "q_fees", "q_revpar"],
           "withdrawn_quote": quote(P[WITHDRAWN], "the withdrawal of its previously announced first quarter and full year 2020 outlook")}]
dividends = [{"published": DAY[SUSPEND], "source": SID[SUSPEND], "quarterly": 0.0, "annual": 0.0, "note": "suspended",
              "quote": quote(P[SUSPEND], "temporarily suspending dividend payments and share repurchases in respect to our common stock")}]
for q in ("Q4 2017", "Q4 2018", "Q4 2019"):      # the rate of 2017-05-02 stands to the suspension
    quote(P[R[q]], "Hilton's board of directors authorized a regular quarterly cash dividend of $0.15 per share of common stock")
programs = [
    {"published": DAY[R["Q4 2017"]], "source": SID[R["Q4 2017"]], "text": "a repurchase program of up to $2 billion, $1 billion of it added in November 2017",
     "quote": quote(P[R["Q4 2017"]], "In November 2017, Hilton's board of directors authorized an additional $1 billion for this program.")},
    {"published": DAY[R["Q1 2019"]], "source": SID[R["Q1 2019"]], "text": "a repurchase program with $1.5 billion added in February 2019",
     "quote": quote(P[R["Q1 2019"]], "In February 2019, Hilton's board of directors authorized an additional $1.5 billion for share repurchases under its stock repurchase program.")},
    {"published": DAY[SUSPEND], "source": SID[SUSPEND], "text": "share repurchases temporarily suspended",
     "quote": quote(P[SUSPEND], "temporarily suspending dividend payments and share repurchases in respect to our common stock")},
    {"published": DAY[R["Q1 2020"]], "source": SID[R["Q1 2020"]], "text": "a repurchase program with $2.0 billion added in March 2020, then suspended on 2020-03-26",
     "quote": quote(P[R["Q1 2020"]], "Hilton formally suspended share repurchases of its common stock and dividend payments on March 26, 2020")}]
quote(P[R["Q1 2020"]], "In March 2020, Hilton's board of directors authorized an additional $2.0 billion for share repurchases under its stock repurchase program.")
assert not [x for x in lines(k18) if "February 2019" in x and "1.5 billion" in x], "the FY2018 10-K already states the $1.5 billion"

# ── the themes ──
NOT = {r["theme"]: r["reading"] for r in BASE["theme_reads"]}
NOT["EV"] = "out of scope: its scope names combustion-engine cars, auto parts suppliers and fuel retail, and the 10-K has no word of electric vehicles"
NOT["CRYPTO"] = "out of scope: its scope names payments networks, banks, exchanges and remittance, and the 10-K has no word of cryptocurrency or blockchain"
theme_reads = []
for y, (acc, p) in KS.items():
    text = " ".join(lines(p)).lower()
    assert not [w for w in ("streaming", "decarboni", "generative", "electric vehicle", "cryptocurr", "blockchain", "bitcoin") if w in text], y
    for th, w in NOT.items():
        theme_reads.append({"theme": th, "published": DAY[acc], "source": SID[acc], "doc": f"FY{y} 10-K", "reading": w})

adds_nothing = [
    "8-K 2018-04-09 (HNA to sell its shares; preliminary Q1 2018 ranges, among them diluted EPS of $0.51 to $0.53: no quarter's full statement, and no guide of the year)",
    "8-K 2018-04-13 (HNA's 60,000,000 shares sold and 16,500,000 bought back by Hilton at $70.9925: the share counts of later filings hold it), 2018-04-19 (loan; HNA out)",
    "8-K 2018-05-11, 2019-05-13, 2020-06-09, 2021-05-21 (votes), 2018-08-03, 2020-03-06, 2020-06-19, 2020-08-05, 2020-12-22, 2021-11-12 (officers, directors, pay), 2019-08-02 (by-laws)",
    "8-K 2019-06-07, 2019-06-14, 2019-06-24, 2020-03-11 (the revolving credit line drawn), 2020-04-21, 2020-11-17, 2020-12-03, 2021-01-21, 2021-02-04 (loans and notes)",
    "8-K 2020-04-16 beyond the suspension, and 8-K 2021-01-19 (preliminary RevPAR ranges for an offering of notes: no quarter's full statement)",
    "the 10-Qs: the releases carry every figure the models use"]

f = copy.deepcopy(BASE)
f["sources"].update(NEW_SOURCES)
for k, new in (("history_vintages", vint), ("prints", prints), ("guides", guides), ("dividends", dividends), ("buyback_programs", programs), ("theme_reads", theme_reads)):
    f[k] = f[k] + new
f["adds_nothing_1821"] = adds_nothing
assert base_of(f) == BASE, "an earlier fact changed"
for k in LISTS:
    assert [x["published"] for x in f[k]] == sorted(x["published"] for x in f[k]), k
ck = os.path.join(SP, "checklist_hlt_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: sorted(set(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
if A.check:
    assert f == COMMITTED, "the regenerated sheet differs from the committed one"
    print("the regenerated sheet equals the committed one")
else:
    with open(OUT, encoding="utf-8") as fh:
        assert json.load(fh) == COMMITTED, "the committed sheet already holds 2022-2026: run with --check"
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(f, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
print(f"{len(NEW_SOURCES)} new sources, {len(vint)} vintages, {len(prints)} prints; {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
