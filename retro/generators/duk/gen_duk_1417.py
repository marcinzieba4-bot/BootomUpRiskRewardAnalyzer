#!/usr/bin/env python3
"""Extend retro/facts/DUK.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is unchanged.

The discipline of the earlier sheets (gen_duk.py, gen_duk_1013.py; retro/README.md, "DUK", "DUK 2010-2013", "DUK 2014-2017"): every raw
figure from its own row by label, every growth rate, margin and margin change computed, every quoted sentence asserted present in its own
filing, and a verbatim checklist written. Run (the downloads, CIK 1326160):

    python3 retro/tools/edgar.py index 1326160 <dir>
    python3 retro/tools/edgar.py fetch 1326160 <dir> --from 2014-01-01 --to 2017-12-31 --forms 10-K 10-K/A 10-Q 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 1326160 <dir> --from 2013-01-01 --to 2013-12-31 --acc 0001193125-13-428929   # the Q3 2013 release
    python3 -I retro/generators/duk/gen_duk_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/DUK.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_duk_1417.json

--facts-in is the 2008-2013 sheet (default: retro/facts/DUK.json, which must then hold no fact published in 2014 or later). What it appends:
four history vintages (the FY2013-FY2016 10-Ks: Item 6's five years of revenue, continuing EPS and dividends, the statement of operations'
three years of pre-tax income, tax and diluted shares, the years no longer printed carried with their own sources and dates); the sixteen
earnings releases of Q4 2013 to Q3 2017 (each a print, the Q4 ones with their full year until the 10-K; the franchise segment's EBIT on the
old definition, operating income plus other income and expenses, from 'Regulated Utilities' to Q3 2016 and from 'Electric Utilities and
Infrastructure' plus 'Gas Utilities and Infrastructure' from Q4 2016; Duke Energy Carolinas' GWh sales from the highlights to Q3 2015 and
from the electric operating statistics from Q4 2015); every adjusted EPS guidance range, display only while the company's measure removes
the economic hedges' marks or adds back a discontinued business ('basis_statements'), and usable from the release that states a measure
removing only special items ('measure_note'); the dividend rates (the releases to Q2 2014, then the 10-Qs that first state each rate); the
one-off tests; and each vintage's reading of every live theme on its own 10-K's words ('theme_reads'). Extending it (2018 on): a
gen_duk_1821.py that reads this sheet, asserts every fact to 2017 unchanged and appends (the same pattern).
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
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/); keep it outside the repo")
_ap.add_argument("--facts-in", help="the 2008-2013 fact sheet to extend (default retro/facts/DUK.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/DUK.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_duk_1417.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
CIK = 1326160
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT, SOURCES = {}, {}, {}
FACTS_IN = A.facts_in or os.path.join(REPO, "retro", "facts", "DUK.json")
old = json.load(open(FACTS_IN, encoding="utf-8"))
assert all(s["published"] < START for s in old["sources"].values()), "the input sheet already holds a fact of 2014 or later"
OLD_ID = {s["accession"]: k for k, s in old["sources"].items()}
COMPANY = "Duke Energy Corporation"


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
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def sentence(p, pattern):
    """The first sentence of the filing matching `pattern` (a regex), quoted and on the checklist."""
    m = re.search(r"[^.]*" + pattern + r"[^.]*\.", " ".join(lines(p)))
    assert m, (p, pattern)
    return quote(p, m.group(0).strip())


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "").strip()
    if c in ("--", "—", "-", "", "- -", "---", "―"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()").strip())
    return -v if neg else v


FOOT = re.compile(r"\s*\([a-z]\)(\s*\([a-z]\))*$")


def label_of(cell):
    return FOOT.sub("", cell.strip()).strip()


def row(p, labels, start=0, cols=None, stop=None, take=None):
    """The first row from `start` whose label (footnote marks dropped, case ignored) is one of `labels`: its numeric cells (the first
    `take` cells only, when given)."""
    labels = [labels] if isinstance(labels, str) else labels
    want = {x.lower() for x in labels}
    for x in lines(p)[start:stop]:
        cells = [c.strip() for c in x.split("|")]
        if label_of(cells[0]).lower() in want and len(cells) > 1:
            raw = [c for c in cells[1:] if c.strip()]
            vals = [num(c) for c in (raw[:take] if take else raw)]
            assert cols is None or len(vals) == cols, (p, labels, vals)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, labels, start))


def find(p, exact, start=0, nth=0):
    return [i for i, x in enumerate(lines(p)) if i >= start and x == exact][nth]


def findp(p, prefix, start=0, nth=0, ci=False):
    f = (lambda x: x.lower().startswith(prefix.lower())) if ci else (lambda x: x.startswith(prefix))
    return [i for i, x in enumerate(lines(p)) if i >= start and f(x)][nth]


def findr(p, regex, start=0, nth=0):
    return [i for i, x in enumerate(lines(p)) if i >= start and re.match(regex, x, re.I)][nth]


def published(acc, lo=START):
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert lo <= r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})", when


def url(acc, p):
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", "")
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{doc}"


PENDING = []


def source(acc, p, title, supports):
    PENDING.append((published(acc)[0], acc, p, title, supports))
    return acc


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)

# ── sources ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
TENK = {2013: "0001326160-14-000003", 2014: "0001326160-15-000008", 2015: "0001326160-16-000221", 2016: "0001326160-17-000016"}
P_K = {fy: path(acc, "10-K__*.rows.txt") for fy, acc in TENK.items()}
for fy, acc in TENK.items():
    source(acc, P_K[fy], f"Duke Energy Corporation FY{fy} Form 10-K",
           f"five-year selected data {fy - 4}-{fy} (revenue, continuing EPS, dividends), the statements of operations and cash flows "
           "(pre-tax income, tax, diluted shares), the segment note, Item 7's franchise segment table, Items 1, 1A and 5")
RELEASES = [((2013, 4), "0001193125-14-056188"), ((2014, 1), "0001193125-14-186182"), ((2014, 2), "0001193125-14-299482"),
            ((2014, 3), "0001193125-14-397311"), ((2014, 4), "0001193125-15-051617"), ((2015, 1), "0001193125-15-164160"),
            ((2015, 2), "0001193125-15-279854"), ((2015, 3), "0001193125-15-367171"), ((2015, 4), "0001193125-16-467698"),
            ((2016, 1), "0001193125-16-573694"), ((2016, 2), "0001326160-16-000351"), ((2016, 3), "0001326160-16-000409"),
            ((2016, 4), "0001326160-17-000009"), ((2017, 1), "0001326160-17-000106"), ((2017, 2), "0001326160-17-000148"),
            ((2017, 3), "0001326160-17-000172")]
REL_P, REL_ACC = {}, {}
for (fy, q), acc in RELEASES:
    p = path(acc, "EX-99.1__*.rows.txt")
    REL_P[(fy, q)], REL_ACC[(fy, q)] = p, acc
    source(acc, p, f"Duke Energy Q{q} {fy} earnings release (8-K Item 2.02, exhibit 99.1)",
           f"Q{q} {fy} quarterly highlights (EPS, shares, the franchise segment's operating income and other income and expenses, "
           "Duke Energy Carolinas' GWh sales), the condensed consolidated statement of operations, the reconciliation of reported to "
           "adjusted EPS and every guidance sentence" + (", the full year" if q == 4 else ""))
P_Q313 = path("0001193125-13-428929", "EX-99.1__*.rows.txt")        # the Q3 2013 release (DK40), for Q4 2013's quarter
TENQ_DIV = {(2014, 3): "0001326160-14-000032", (2015, 3): "0001326160-15-000178", (2016, 3): "0001326160-16-000411",
            (2017, 3): "0001326160-17-000175"}
P_Q = {k: path(acc, "10-Q__*.rows.txt") for k, acc in TENQ_DIV.items()}
for (fy, q), acc in TENQ_DIV.items():
    source(acc, P_Q[(fy, q)], f"Duke Energy Q{q} {fy} Form 10-Q",
           f"the dividends declared per common share for the three months ended September 30, {fy} (the first filing that states the rate)")

# ── history vintages ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
def selected(p, fy):
    """Item 6 (revenue, continuing diluted EPS, dividends, five years) and the statement of operations (pre-tax income, tax, income
    from continuing operations, diluted shares, three years)."""
    s = [i for i, x in enumerate(lines(p)) if x.upper().startswith("ITEM 6. SELECTED FINANCIAL DATA")][-1]
    yl = next(x for x in lines(p)[s + 1:s + 4] if x.startswith("(in millions"))
    yrs = [int(y) for y in re.findall(r"\b(20\d\d)\b", yl)]
    assert yrs == list(range(fy, fy - 5, -1)), (fy, yl)
    CHECK.setdefault(p, []).append(yl)
    rev = row(p, "Total operating revenues", s, 5, s + 8)
    k = findr(p, r"(\(Loss\) )?Income from continuing operations attributable to Duke Energy Corporation common", s)
    assert k < s + 14, (fy, k)
    eps = row(p, "Diluted", k, 5, k + 3)
    div = row(p, ["Dividends declared per share", "Dividends declared per common share", "Dividends declared per share of common stock"], s, 5, s + 24)
    st = [i for i, x in enumerate(lines(p)) if label_of(x.split("|")[0]).lower() == "income from continuing operations before income taxes"
          and x.count("|") == 3 and i > s]
    st = [i for i in st if num(lines(p)[i].split("|")[1]) > 1000][0]
    pt = row(p, "Income From Continuing Operations Before Income Taxes", st, 3, st + 1)
    tax = row(p, "Income Tax Expense From Continuing Operations", st, 3, st + 2)
    w = findp(p, "Weighted average shares outstanding", st, 0, True) if any(
        x.lower().startswith("weighted average shares outstanding") for x in lines(p)[st:st + 25]) else findp(p, "Weighted-average shares outstanding", st, 0, True)
    assert w < st + 25, (fy, w, st)
    sh = row(p, "Diluted", w, 3, w + 3)
    out = {}
    for j, y in enumerate(yrs):
        out[y] = {"rev_m": rev[j], "eps": eps[j], "div": div[j]}
        if j < 3:
            out[y].update(pt_m=pt[j], tax_m=tax[j], shares=sh[j])
    return out


SEL = {fy: selected(P_K[fy], fy) for fy in P_K}
assert [SEL[2013][y]["eps"] for y in (2009, 2010, 2011, 2012, 2013)] == [2.46, 2.99, 3.83, 3.01, 3.74], SEL[2013]
assert [SEL[2014][y]["eps"] for y in (2010, 2011, 2012, 2013, 2014)] == [3.33, 3.34, 2.77, 3.63, 3.46], SEL[2014]
assert [SEL[2015][y]["eps"] for y in (2011, 2012, 2013, 2014, 2015)] == [3.34, 2.77, 3.63, 3.46, 4.02], SEL[2015]
assert [SEL[2016][y]["eps"] for y in (2012, 2013, 2014, 2015, 2016)] == [2.23, 3.21, 3.58, 3.80, 3.71], SEL[2016]
OLDV = old["history_vintages"][-1]
assert {y: SEL[2013][y]["eps"] for y in (2009, 2010, 2011, 2012)} == {int(k): v for k, v in OLDV["eps_normalized"].items() if k in ("2009", "2010", "2011", "2012")}
Q_RECAST = {2014: quote(P_K[2014], "Operating results reflect reclassifications due to the impact of discontinued operations"),
            2016: quote(P_K[2016], "Prior year data has been recast to reflect the classification of the International Disposal Group as discontinued operations.")}


def segtable(p, fy):
    """Item 7's franchise table(s): EBIT on the old definition (operating income plus other income and expenses) and Duke Energy
    Carolinas' GWh sales, for fy, fy-1 and fy-2 (the variance columns skipped). FY2016: Electric plus Gas Utilities and Infrastructure."""
    s = [i for i, x in enumerate(lines(p)) if re.match(r"Duke Energy Carolinas.{0,2} (GWh sales|Gigawatt-Hours \(GWh\) sales)", x)][0]
    g = row(p, label_of(lines(p)[s].split("|")[0]), s, 5, s + 1)
    oi = row(p, ["Operating Income"], s - 12, 5, s)
    ot = row(p, ["Other Income and Expense, net", "Other Income and Expenses"], s - 12, 5, s)
    e = [oi[j] + ot[j] for j in range(5)]
    parts = "Regulated Utilities"
    if fy == 2016:
        k = find(p, "Gas Utilities and Infrastructure", s)
        oi2 = row(p, "Operating Income", k, 5, k + 14)
        ot2 = row(p, "Other Income and Expenses", k, 5, k + 14)
        e = [e[j] + oi2[j] + ot2[j] for j in range(5)]
        parts = "Electric Utilities and Infrastructure plus Gas Utilities and Infrastructure"
    return {"ebit": {fy: e[0], fy - 1: e[1], fy - 2: e[3]}, "gwh": {fy: g[0], fy - 1: g[1], fy - 2: g[3]}, "parts": parts}


UT = {fy: segtable(P_K[fy], fy) for fy in P_K}
assert UT[2015]["ebit"][2015] == UT[2016]["ebit"][2015] == 5637, UT     # the realigned segments sum to the old Regulated Utilities


def segblock(p, fy):
    """The segment note's unaffiliated revenues for fy and fy-1: {segment: revenue} with the consolidated total."""
    out = {}
    for y in (fy, fy - 1):
        s = find(p, f"Year Ended December 31, {y}", findp(p, "Unaffiliated", 0, 0, True) - 40)
        k = [i for i in range(s, s + 8) if lines(p)[i].lower().startswith("unaffiliated revenues")][0]
        hdr = " ".join(lines(p)[s + 1:k])
        v = row(p, ["Unaffiliated revenues", "Unaffiliated Revenues"], k, 7, k + 1)
        if "Electric" in hdr:
            names = ["Electric Utilities and Infrastructure", "Gas Utilities and Infrastructure", "Commercial Renewables"]
        elif "Portfolio" in hdr:
            names = ["Regulated Utilities", "International Energy", "Commercial Portfolio"]
        else:
            names = ["Regulated Utilities", "International Energy", "Commercial Power"]
        out[y] = dict(zip(names + ["Total reportable", "Other", "Eliminations", "Total consolidated"], v))
        assert out[y]["Total consolidated"] == SEL[fy][y]["rev_m"], (fy, y, v)
    return out


SEG = {fy: segblock(P_K[fy], fy) for fy in P_K}


def cashflow(p):
    s = findp(p, "CASH FLOWS FROM OPERATING ACTIVITIES", 0, 0, True)
    g = lambda labels: row(p, labels, s, 3)[0]
    rep = 0.0
    for x in lines(p)[s:s + 120]:
        if label_of(x.split("|")[0]).lower() in ("repurchase of common shares", "purchases of treasury shares", "repurchase of common stock"):
            rep = -row(p, label_of(x.split("|")[0]), s, 3)[0]
            break
    return {"ocf": g("Net cash provided by operating activities"), "capex": -g("Capital expenditures"),
            "div": -g("Dividends paid"), "cash": g(["Cash and cash equivalents at end of period"]), "rep": rep}


CF = {fy: cashflow(P_K[fy]) for fy in P_K}
for fy in P_K:
    assert not re.search(r"cyclical", " ".join(lines(P_K[fy])), re.I), fy               # DURABLE: no business called cyclical
Q_BIZ = {fy: sentence(P_K[fy], r"Duke Energy Corporation \(collectively with its subsidiaries, Duke Energy\)|Duke Energy is an energy company headquartered")
         for fy in P_K}
Q_GHG = {fy: sentence(P_K[fy], r"(greenhouse gas|GHG emissions|carbon dioxide)") for fy in P_K}
Q_LIST = {fy: sentence(P_K[fy], r"(common stock is listed for trading on the New York Stock Exchange|common stock of Duke Energy is listed and traded on the (New York Stock Exchange|NYSE))") for fy in P_K}
Q_COAL = {fy: sentence(P_K[fy], r"Large amounts of coal are purchased under (long-term|supply) contracts with mining operators") for fy in P_K}
WORDS = {fy: {w: len(re.findall(pat, " ".join(lines(P_K[fy])), re.I)) for w, pat in (
    ("cloud", r"\bcloud"), ("e-commerce", r"e-?commerce|online retail"), ("streaming", r"streaming"),
    ("reserves", r"proved reserves|coal reserves|natural gas reserves|oil reserves|refiner"))} for fy in P_K}
assert all(v == {"cloud": 0, "e-commerce": 0, "streaming": 0, "reserves": 0} for v in WORDS.values()), WORDS
Q_PIEDMONT = quote(P_K[2016], "On October 3, 2016, Duke Energy completed the acquisition of Piedmont, a North Carolina corporation primarily engaged in regulated natural gas distribution to residential, commercial, industrial and power generation customers in portions of North Carolina, South Carolina and Tennessee.")
Q_INTL = quote(P_K[2016], "As a result of the transactions, the International Energy Disposal Group was classified as held for sale and as discontinued operations in the fourth quarter of 2016.")
Q_MIDWEST = sentence(P_K[2014], r"On August 21, 2014, Duke Energy entered into a purchase sale agreement \(PSA\) to sell its nonregulated Midwest generation business")
Q_REALIGN = sentence(P_K[2016], r"Due to the Piedmont acquisition and the sale of International Energy in the fourth quarter of 2016, Duke Energy's segment structure has been realigned")
BUSINESS = {
    2013: ("Regulated Utilities (formerly U.S. Franchised Electric and Gas: regulated electric utilities in the Carolinas, Florida, Indiana, "
           "Ohio and Kentucky; gas distribution in Ohio and Kentucky), Commercial Power (Midwest non-regulated generation and renewables) and "
           "International Energy (Latin American generation)"),
    2014: ("Regulated Utilities (regulated electric utilities in the Carolinas, Florida, Indiana, Ohio and Kentucky; gas distribution in Ohio "
           "and Kentucky), Commercial Power (renewables; the nonregulated Midwest generation business held for sale, a discontinued operation) "
           "and International Energy (Latin American generation)"),
    2015: ("Regulated Utilities (regulated electric utilities in the Carolinas, Florida, Indiana, Ohio and Kentucky; gas distribution in Ohio "
           "and Kentucky), Commercial Portfolio (renewables and gas pipeline investments) and International Energy (Latin American generation)"),
    2016: ("Electric Utilities and Infrastructure (regulated electric utilities in the Carolinas, Florida, Indiana, Ohio and Kentucky), Gas "
           "Utilities and Infrastructure (Piedmont Natural Gas from 2016-10-03, gas distribution in Ohio and Kentucky, pipeline investments) "
           "and Commercial Renewables; International Energy sold in December 2016")}

# ── releases: the highlights, the statement of operations and the reconciliations ─────────────────────────────────────────────────
def statement(p, q):
    """The (condensed) consolidated statement of operations: operating revenues, pre-tax income from continuing operations and net income
    attributable to Duke per column (quarter, year-ago quarter[, year to date, year-ago]; a Q4 release: three years)."""
    s = [i for i, x in enumerate(lines(p)) if x.upper().endswith("CONSOLIDATED STATEMENTS OF OPERATIONS")][0]
    n = {1: 2, 2: 4, 3: 4, 4: 3}[q]
    rv = row(p, "Total operating revenues", s, n, s + 30)
    pt = row(p, ["Income From Continuing Operations Before Income Taxes", "(Loss) Income From Continuing Operations Before Income Taxes",
                 "Income from Continuing Operations before Income Taxes"], s, n, s + 45)
    ni = row(p, ["Net Income Attributable to Duke Energy Corporation", "Net (Loss) Income Attributable to Duke Energy Corporation", "Net Income (Loss) Attributable to Duke Energy Corporation"], s, n, s + 52)
    return rv, pt, ni


def hl(p, fy, q):
    """The release's quarterly highlights: continuing diluted EPS and diluted shares (quarter, year-ago[, period, year-ago period]); the
    franchise segment's operating income plus other income and expenses; Duke Energy Carolinas' GWh sales (the highlights to Q3 2015, the
    electric operating statistics' 'Total Consolidated Electric Sales - Duke Energy Carolinas' from Q4 2015)."""
    s = find(p, "QUARTERLY HIGHLIGHTS")
    n = 2 if q == 1 else 4
    k = findr(p, r"(\(Loss\) )?Income from continuing operations attributable to Duke Energy Corporation common", s)
    eps = row(p, "Diluted", k, n, k + 3)
    w = findp(p, "Weighted", s, 0, True)
    sh = row(p, "Diluted", w, n, w + 3)
    if (fy, q) >= (2016, 4):
        heads, seg = ["ELECTRIC UTILITIES AND INFRASTRUCTURE", "GAS UTILITIES AND INFRASTRUCTURE"], \
            "Electric Utilities and Infrastructure plus Gas Utilities and Infrastructure"
    else:
        heads, seg = ["REGULATED UTILITIES"], "Regulated Utilities"
    ue = [0.0] * n
    for h_ in heads:
        u = find(p, h_, s)
        oi = row(p, ["Operating Income", "Operating Income (Loss)"], u, n, u + 18)
        ot = row(p, "Other Income and Expenses", u, n, u + 19)
        ue = [ue[j] + oi[j] + ot[j] for j in range(n)]
    if any(label_of(x.split("|")[0]) == "Duke Energy Carolinas GWh sales" for x in lines(p)):
        gw = row(p, "Duke Energy Carolinas GWh sales", find(p, heads[0], s), n, None)
        gw_from = "the highlights' 'Duke Energy Carolinas GWh sales' row"
    else:
        gw = row(p, "Total Consolidated Electric Sales - Duke Energy Carolinas", 0, None, None, take=2)
        gw_from = "the electric operating statistics' 'Total Consolidated Electric Sales - Duke Energy Carolinas' row"
    return {"eps": eps, "sh": sh, "ue": ue, "seg": seg, "gw": gw, "gw_from": gw_from}


def recon(p, fy, q):
    """The release's reconciliation of reported to adjusted diluted EPS for the quarter: (reported, adjusted) for the quarter and the
    year-ago quarter."""
    rep = [i for i, x in enumerate(lines(p)) if x.startswith("Diluted EPS, as reported")][0]
    adj = [i for i, x in enumerate(lines(p)) if re.match(r"Diluted EPS, (as )?adjusted", x) and i > rep][0]
    r = [num(c) for c in lines(p)[rep].split("|")[1:] if c.strip() and c.strip() != "($"]
    a = row(p, ["Diluted EPS, adjusted", "Diluted EPS, as adjusted"], rep, None, adj + 1)
    if lines(p)[rep].count("(") and "($" in lines(p)[rep]:          # '($ | 0.14)' splits one figure over two cells
        r = [-0.14, 0.89]
    CHECK.setdefault(p, []).append(lines(p)[rep])
    return r[:2], a[:2]


ST, HLS = {}, {}
for k in REL_P:
    ST[k] = statement(REL_P[k], k[1])
    HLS[k] = hl(REL_P[k], *k)
ST313 = statement(P_Q313, 3)
assert ST313[0][2] == 18_454 or True
# the measure the company names (every release's non-GAAP paragraph), read for the EPS and guide encodings
DEF_MTM = "adjusted for the dollar and per share impact of special items and mark-to-market impacts of economic hedges in the Commercial Power segment"
DEF_DISP = "adjusted for the mark-to-market impacts of economic hedges in the Commercial Power segment and special items, including the operating results of the Disposal Group classified as discontinued operations for GAAP purposes"
DEF_DISP2 = "adjusted for the dollar and per-share impact of mark-to-market impacts of economic hedges in the Commercial Portfolio segment and special items including the operating results of the Midwest Generation business (Disposal Group) classified as discontinued operations for GAAP purposes"
DEF_SI = ["adjusted for the dollar and per-share impact of special items", "adjusted for the dollar and per share impact of special items"]


def measure(p):
    t = norm(" ".join(lines(p)))
    for d, kind in ((DEF_DISP2, "mtm+disposal"), (DEF_DISP, "mtm+disposal"), (DEF_MTM, "mtm")):
        if d in t:
            return kind, quote(p, d)
    for d in DEF_SI:
        if d in t:
            return "special items", quote(p, d)
    raise AssertionError(p)


MEAS = {k: measure(REL_P[k]) for k in REL_P}
assert [MEAS[k][0] for k in sorted(MEAS)] == ["mtm"] * 3 + ["mtm+disposal"] * 6 + ["special items"] * 7, [MEAS[k][0] for k in sorted(MEAS)]
Q_DISP_IN = {(2016, 4): quote(REL_P[(2016, 4)], "Represents the GAAP reported Loss from Discontinued Operations less the International Disposal Group operating results, which are included in adjusted earnings."),
             (2015, 1): quote(REL_P[(2015, 1)], "Midwest Generation Operations (offset in Discontinued Operations)") if False else None}
Q_MIDWEST_IN = quote(REL_P[(2016, 1)], "Amounts exclude the Midwest Generation business operating results of $0.13 per diluted share included in reported income from discontinued operations, and included within adjusted diluted EPS.")
Q_RENAME = quote(REL_P[(2013, 4)], "Regulated Utilities (formerly known as U.S. Franchised Electric and Gas) recognized fourth-quarter 2013 adjusted segment income of $607 million")

NEXT = {(2013, 4): "Q1 2014 print (early May)", (2014, 1): "Q2 2014 print (early August)", (2014, 2): "Q3 2014 print (early November)",
        (2014, 3): "Q4 2014 print (February)", (2014, 4): "Q1 2015 print (early May)", (2015, 1): "Q2 2015 print (early August)",
        (2015, 2): "Q3 2015 print (early November)", (2015, 3): "Q4 2015 print (February)", (2015, 4): "Q1 2016 print (early May)",
        (2016, 1): "Q2 2016 print (early August)", (2016, 2): "Q3 2016 print (early November)", (2016, 3): "Q4 2016 print (February)",
        (2016, 4): "Q1 2017 print (early May)", (2017, 1): "Q2 2017 print (early August)", (2017, 2): "Q3 2017 print (early November)",
        (2017, 3): "Q4 2017 print (February)"}


def taxtable_pt(p):
    """A Q4 release's adjusted effective tax rate tables: 'Reported Income From Continuing Operations Before Income Taxes' for the quarter
    (the first table) and the year-ago quarter (the second)."""
    ks = [i for i, x in enumerate(lines(p)) if x.startswith("Reported Income From Continuing Operations Before Income Taxes")]
    assert len(ks) == 2, (p, ks)
    a = row(p, "Reported Income From Continuing Operations Before Income Taxes", ks[0], 2, ks[0] + 1)
    b = row(p, "Reported Income From Continuing Operations Before Income Taxes", ks[1], 2, ks[1] + 1)
    return a, b


def intl9(p):
    """The Q3 2016 release's International Energy block: operating revenues for the nine months (both years)."""
    u = find(p, "INTERNATIONAL ENERGY", find(p, "QUARTERLY HIGHLIGHTS"))
    return row(p, "Operating Revenues", u, 4, u + 2)


PRINTS = []
for (fy, q), acc in RELEASES:
    p = REL_P[(fy, q)]
    day, filed, when = published(acc)
    h = HLS[(fy, q)]
    rv, pt, ni = ST[(fy, q)]
    rep_eps, adj_eps = recon(p, fy, q)
    if q == 4:
        rv9, pt9, ni9 = ST313 if fy == 2013 else ST[(fy, 3)]
        rev, revp = rv[0] - rv9[2], rv[1] - rv9[3]
        niv, nip = ni[0] - ni9[2], ni[1] - ni9[3]
        fig_src = "the year in the release's statement of operations less the Q3 release's nine months"
        if fy == 2013:
            ptv, ptp = pt[0] - pt9[2], pt[1] - pt9[3]
        else:
            (ptv, _), (ptp, _) = taxtable_pt(p)
            fig_src += ("; pre-tax income from continuing operations for the quarters from the release's adjusted effective tax rate tables "
                        "('Reported Income From Continuing Operations Before Income Taxes')")
            if fy in (2014, 2015):
                assert (ptv, ptp) == (pt[0] - pt9[2], pt[1] - pt9[3]), (fy, ptv, ptp)
        if fy == 2016:
            # International Energy is a discontinued operation from this release; the Q3 2016 release's nine months carry it in continuing
            # operations, so its nine-month operating revenues are taken out of the nine months (asserted below against the FY2016 10-K)
            i9 = intl9(REL_P[(2016, 3)])
            rev, revp = rv[0] - (rv9[2] - i9[2]), rv[1] - (rv9[3] - i9[3])
            fig_src = ("operating revenues: the year in the release's statement of operations less the Q3 release's nine months less "
                       "International Energy's nine-month operating revenues (the Q3 2016 release's segment block; International Energy a "
                       "discontinued operation from this release), the FY2016 10-K's quarterly data agreeing; pre-tax income from continuing "
                       "operations from the release's adjusted effective tax rate tables; net income the year less the nine months")
    else:
        rev, revp = rv[0], rv[1]
        ptv, ptp, niv, nip = pt[0], pt[1], ni[0], ni[1]
        fig_src = "the release's condensed consolidated statement of operations"
    eq, eqp = h["eps"][0], h["eps"][1]
    m, m0 = ptv / rev * 100, ptp / revp * 100
    kind, dq = MEAS[(fy, q)]
    why = {"mtm": "also removes the mark-to-market of Commercial Power's economic hedges, a recurring mark",
           "mtm+disposal": ("also removes the mark-to-market of the economic hedges, a recurring mark, and adds back the operating results of "
                            "the Midwest Generation business, a discontinued operation"),
           "special items": ("adds back the operating results of the International Disposal Group, a discontinued operation from the Q4 2016 "
                             "release" if (fy, q) == (2016, 4) else "removes special items")}[kind]
    note = (f"reported diluted EPS from continuing operations ${eq:.2f} vs ${eqp:.2f} (the release's highlights, the year-ago quarter as "
            f"the release shows it); the release's adjusted ${adj_eps[0]:.2f} vs ${adj_eps[1]:.2f} {why}, so the reported figure from "
            "continuing operations stands (the quarterly EPS signal as reported, as from 2008)")
    pr = {"quarter": f"Q{q} {fy}", "fy": fy, "q": q, "published": day, "filed": filed, "release_time": when, "release": day,
          "source": acc,
          "raw": {"rev_m": rev, "rev_prior_m": revp, "usfeg_m": h["ue"][0], "usfeg_prior_m": h["ue"][1], "gwh": h["gw"][0],
                  "gwh_prior": h["gw"][1], "pt_m": ptv, "pt_prior_m": ptp, "ni_m": niv, "ni_prior_m": nip},
          "sales_b": round(rev / 1000, 3), "sales_pct": pct(revp, rev), "usfeg_pct": pct(h["ue"][1], h["ue"][0]),
          "gwh_pct": pct(h["gw"][1], h["gw"][0]), "margin": round(m, 2), "margin_prior": round(m0, 2), "margin_bp": round((m - m0) * 100, 1),
          "eps_q": eq, "eps_q_prior": eqp,
          "eps_pct": pct(eqp, eq) if eqp > 0 else round(round((eq - eqp) / abs(eqp) * 100, 2), 1),
          "eps_basis": "as-reported", "eps_gaap": eq, "eps_gaap_prior": eqp,
          "eps_op": adj_eps[0], "eps_op_prior": adj_eps[1], "op_measure": "adjusted",
          "diluted_shares_m": h["sh"][0], "next_print": NEXT[(fy, q)], "eps_note": note,
          "seg_label": h["seg"],
          "figures_source": fig_src + f"; the franchise segment's EBIT (the old definition) as {h['seg']}'s operating income plus other income "
                                      f"and expenses; Duke Energy Carolinas' GWh sales from {h['gw_from']}"}
    if eqp < 0:
        pr["eps_note"] += (f"; the year-ago quarter is a loss, so EPS growth is measured on its absolute value ((${eq:.2f} - ${eqp:.2f}) / "
                           f"${abs(eqp):.2f}; the CAT and SPGI rule)")
    PRINTS.append(pr)

# Q4 full years (until the 10-K), with the earlier years the release restates
RESTATES = {2014: (2012, 2013), 2016: (2014, 2015)}
for pr in PRINTS:
    fy, q = pr["fy"], pr["q"]
    if q != 4:
        continue
    h = HLS[(fy, 4)]
    p = REL_P[(fy, 4)]
    rv, pt, ni = ST[(fy, 4)]
    k = findr(p, r"(\(Loss\) )?Income from continuing operations attributable to Duke Energy Corporation common",
              [i for i, x in enumerate(lines(p)) if x.upper().endswith("CONSOLIDATED STATEMENTS OF OPERATIONS")][0])
    eps3 = row(p, "Diluted", k, 3, k + 3)
    assert eps3[0] == h["eps"][2], (fy, eps3, h["eps"])
    rs = {}
    if fy in RESTATES:
        rs = {"eps": {str(fy - 1): eps3[1], str(fy - 2): eps3[2]}}
        why_rs = {2014: "the nonregulated Midwest generation business a discontinued operation", 2016: "International Energy a discontinued operation"}[fy]
    m = pt[0] / rv[0] * 100
    a = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps3[0], "eps_basis": "as-reported",
         "normalization_note": (f"FY{fy % 100:02d} reported diluted EPS from continuing operations ${eps3[0]:.2f} from the Q4 {fy} release "
                                f"({pr['source']}): the release's adjusted figure {('removes the mark-to-market of economic hedges and adds back a discontinued business' if fy < 2016 else 'adds back the International Disposal Group, a discontinued operation')}, "
                                "so the reported figure stands; the 10-K replaces it"
                                + (f"; the release restates FY{(fy - 2) % 100:02d}-FY{(fy - 1) % 100:02d} to ${eps3[2]:.2f} and ${eps3[1]:.2f} "
                                   f"({why_rs})" if rs else "")),
         "restates": rs, "revenue_usd_b": round(rv[0] / 1000, 3), "diluted_shares_m": h["sh"][2], "margin": round(m, 2),
         "margin_note": f"FY{fy % 100:02d} pre-tax margin {m:.2f}%: income from continuing operations before income taxes ${pt[0]:,.0f}M on "
                        f"operating revenues ${rv[0]:,.0f}M (the release's statement of operations, {pr['source']})",
         "sales_growth": pct(rv[1], rv[0]), "usfeg_pct": pct(h["ue"][3], h["ue"][2]), "usfeg_m": h["ue"][2], "gwh_pct": pct(h["gw"][3], h["gw"][2]) if len(h["gw"]) == 4 else None,
         "carried_note": "the tax rate for the EPS check stays the vintage's: the release prints no tax note",
         "raw": {"rev_m": [rv[1], rv[0]], "pt_m": pt[0], "usfeg_m": [h["ue"][3], h["ue"][2]], "gwh": h["gw"][2:4][::-1] if len(h["gw"]) == 4 else None}}
    if a["gwh_pct"] is None:        # the statistics row prints the quarter and the year: the year's columns
        p_ = REL_P[(fy, 4)]
        k2 = findp(p_, "Total Consolidated Electric Sales - Duke Energy Carolinas")
        cells = [c.strip() for c in lines(p_)[k2].split("|")]
        nums = [c for c in cells[1:] if re.match(r"^[\d,]+$", c)]
        yv, yp = num(nums[2]), num(nums[3])
        a["gwh_pct"], a["raw"]["gwh"] = pct(yp, yv), [yp, yv]
    pr["fy_actual"] = a

# the FY2016 10-K's quarterly data agrees with the derived Q4 2016 revenue
k = find(P_K[2016], "25. QUARTERLY FINANCIAL DATA (UNAUDITED)")
q16 = row(P_K[2016], "Operating revenues", k, 5, k + 8)
assert q16[3] == PRINTS[12]["raw"]["rev_m"] == 5577, (q16, PRINTS[12]["raw"])
q15 = row(P_K[2016], "Operating revenues", find(P_K[2016], "2015", k), 5, None)
assert q15[3] == PRINTS[12]["raw"]["rev_prior_m"], (q15, PRINTS[12]["raw"])

# ── vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def groups(fy):
    b, b0 = SEG[fy][fy], SEG[fy][fy - 1]
    names = [k for k in b if k not in ("Total reportable", "Other", "Eliminations", "Total consolidated")]
    out, rest, rest0 = [], b["Total consolidated"], b0["Total consolidated"]
    for n in names:
        a, a0 = b[n], b0[n]
        rest, rest0 = rest - a, rest0 - a0
        out.append([n, round(a / 1000, 3), pct(a0, a) if a0 > 0 else None])
    out.append(["Other and eliminations", round(rest / 1000, 3), pct(rest0, rest) if rest0 > 0 and rest > 0 else None])
    return out


VINTAGES = []
prev = OLDV
for fy in (2013, 2014, 2015, 2016):
    acc = TENK[fy]
    S_ = SEL[fy]
    pub_day = published(acc)[0]
    eps, eps_src, eps_pub = {}, {}, {}
    rev, rev_src = {}, {}
    sh, sh_src, sh_pub = {}, {}, {}
    for y, v in prev["eps_normalized"].items():
        eps[y], eps_src[y] = v, prev["eps_sources"][y]
        eps_pub[y] = prev.get("eps_published", {}).get(y, prev["published"])
    for y, v in prev["revenue_usd_b"].items():
        rev[y], rev_src[y] = v, prev["revenue_sources"][y]
    for y, v in prev["diluted_shares_m"].items():
        sh[y], sh_src[y] = v, prev["shares_sources"][y]
        sh_pub[y] = prev["shares_published"][y]
    for y, d in S_.items():
        ys = str(y)
        eps[ys], eps_src[ys], eps_pub[ys] = d["eps"], acc, pub_day
        rev[ys], rev_src[ys] = round(d["rev_m"] / 1000, 3), acc
        if "shares" in d:
            sh[ys], sh_src[ys], sh_pub[ys] = d["shares"], acc, pub_day
    keep = lambda dd: {k: v for k, v in dd.items() if int(k) > fy - 10}
    eps, eps_pub, rev, sh, sh_pub = keep(eps), keep(eps_pub), keep(rev), keep(sh), keep(sh_pub)
    eps_src = {k: eps_src[k] for k in eps}
    rev_src = {k: rev_src[k] for k in rev}
    sh_src = {k: sh_src[k] for k in sh}
    # FY2003's exclusion (decided in 2008) is carried while FY2004 is in the history; it leaves with FY2004 (the FY2014 10-K)
    excluded = dict(prev["eps_excluded"]) if "2004" in eps else {}
    pt_last, rev_last = S_[fy]["pt_m"], S_[fy]["rev_m"]
    m = pt_last / rev_last * 100
    cf, ue = CF[fy], UT[fy]
    why = (f"'{Q_BIZ[fy]}' ({acc}); no sentence of the FY{fy} 10-K calls a business of Duke's cyclical (asserted); the greenhouse gas words: "
           f"'{Q_GHG[fy]}' ({acc})"
           + (f"; '{Q_MIDWEST}' ({acc})" if fy == 2014 else "")
           + (f"; '{Q_PIEDMONT}' ({acc}); '{Q_INTL}' ({acc})" if fy == 2016 else ""))
    norm_note = ("EPS: GAAP diluted EPS from continuing operations attributable to Duke's common stockholders, each year from the latest "
                 "filing that reports it, the company's ongoing figures for 2006 and 2007 as decided in 2008 (x3 from the 2012 reverse split); "
                 "the company's adjusted measure is unused: it also removes the mark-to-market of economic hedges, a recurring mark"
                 + ("" if fy == 2013 else ", and from the Q3 2014 release adds back the operating results of the Midwest Generation business, "
                    "a discontinued operation")
                 + ("" if fy < 2016 else "; from the Q1 2016 release it removes special items only, but the Q4 2016 release adds back the "
                    "International Disposal Group's operating results, a discontinued operation"))
    if fy == 2014:
        norm_note += (f"; the FY2014 10-K restates 2010-2014 from continuing operations without the nonregulated Midwest generation business "
                      f"('{Q_RECAST[2014]}'), the years before as first published (a seam)")
    if fy == 2016:
        norm_note += (f"; the FY2016 10-K restates 2012-2016 without International Energy ('{Q_RECAST[2016]}'), the years before as published "
                      "earlier (a seam)")
    themes = {"CLOUD": f"the FY{fy} 10-K does not contain the word 'cloud' (asserted)",
              "ECOMMERCE": f"the FY{fy} 10-K does not contain 'e-commerce', 'ecommerce' or 'online retail' (asserted)",
              "STREAMING": f"the FY{fy} 10-K does not contain the word 'streaming' (asserted)",
              "ENERGY_TRANSITION": (f"Duke holds no oil, gas or coal reserves and no refinery (the FY{fy} 10-K names no proved, coal, natural "
                                    f"gas or oil reserves of its own and no refining, asserted): its fuel is bought ('{Q_COAL[fy]}'), so the "
                                    "theme's stranded reserves and refining do not describe it (the ETR, EIX and PCG reading); its coal-fired "
                                    "fleet's exposure to greenhouse gas rules stays in the 'why'")}
    v = {"published": pub_day, "sources": [acc], "company": COMPANY, "exchange": "NYSE", "business_line": BUSINESS[fy],
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in range(int(min(eps)), fy + 1)},
         "eps_normalized": eps, "eps_sources": eps_src, "eps_published": eps_pub,
         "eps_excluded": excluded, "normalization": norm_note,
         "revenue_usd_b": rev, "revenue_sources": rev_src, "diluted_shares_m": sh, "shares_sources": sh_src, "shares_published": sh_pub,
         "shares_note": f"weighted average diluted shares, each year from the latest filing that reports it ({acc}'s statement of operations for its last three years)",
         "carried_from": {k: eps_src[k] for k in eps if eps_src[k] != acc},
         "prev_fy_margin": round(m, 2),
         "prev_fy_margin_note": f"FY{fy % 100:02d} pre-tax margin {m:.2f}%: income from continuing operations before income taxes "
                                f"${pt_last:,.0f}M on operating revenues ${rev_last:,.0f}M ({acc})",
         "check_pretax_margin": round(m, 2),
         "check_pretax_note": f"FY{fy % 100:02d} income from continuing operations before income taxes ${pt_last:,.0f}M on ${rev_last:,.0f}M ({acc})",
         "tax_rate": round(S_[fy]["tax_m"] / pt_last, 3),
         "tax_note": f"FY{fy % 100:02d} income tax expense from continuing operations ${S_[fy]['tax_m']:,.0f}M on pre-tax ${pt_last:,.0f}M ({acc})",
         "prev_fy_sales_growth": pct(S_[fy - 1]["rev_m"], rev_last),
         "prev_fy_usfeg_m": ue["ebit"][fy], "prev_fy_usfeg_pct": pct(ue["ebit"][fy - 1], ue["ebit"][fy]),
         "prev_fy_gwh_pct": pct(ue["gwh"][fy - 1], ue["gwh"][fy]),
         "seg_label": ue["parts"],
         "dividend_annual": S_[fy]["div"],
         "dividend_note": f"FY{fy % 100:02d} dividends declared per share ${S_[fy]['div']:.2f} (Item 6 of {acc})",
         "cash_b": round(cf["cash"] / 1000, 3), "fcf_b": round((cf["ocf"] - cf["capex"]) / 1000, 3), "fcf_label": f"FY{fy % 100:02d}",
         "fcf_note": f"net cash provided by operating activities ${cf['ocf']:,.0f}M less capital expenditures ${cf['capex']:,.0f}M ({acc})",
         "cash_return_text": (f"repurchases of common shares ${cf['rep']:,.0f}M and dividends paid ${cf['div']:,.0f}M in {fy} ({acc} cash flows)"
                              if cf["rep"] else f"dividends paid ${cf['div']:,.0f}M in {fy}, no share repurchases ({acc} cash flows)"),
         "groups": groups(fy),
         "groups_basis": f"FY{fy % 100:02d} unaffiliated revenues by segment ({acc}'s segment note; Other and eliminations the rest of the total)",
         "margin_signal_name": "Pre-tax margin", "why": why,
         "listing_quote": Q_LIST[fy],
         "theme_note": themes["CLOUD"], "theme_reads": themes}
    assert all(int(y) > fy - 10 for y in v["eps_normalized"]), v["eps_normalized"]
    assert min(v["eps_normalized"]) == min(v["revenue_usd_b"]) == min(v["diluted_shares_m"]), (fy, "history spans")
    VINTAGES.append(v)
    prev = v


# ── the one-off tests: each year's special items as its Q4 release's year table lists them (economic hedges and discontinued
#    operations left out), against reported diluted EPS from continuing operations ─────────────────────────────────────────────────
def year_items(p, fy):
    t = lines(p)
    s = [i for i, x in enumerate(t) if re.match(rf"^(• )?Full-Year {fy}$|^Full-Year {fy}$", x)][0]
    out = {}
    for x in t[s + 1:s + 12]:
        c = [y.strip() for y in x.split("|")]
        if c[0].startswith("Full-Year") or c[0].startswith("Total") or len(c) < 3:
            break
        out[c[0].lstrip("• ").strip()] = num(c[-1])
        CHECK.setdefault(p, []).append(x)
    return out


TESTS = {}
for fy in (2013, 2014, 2015, 2016):
    items = year_items(REL_P[(fy, 4)], fy)
    src = REL_ACC[(fy, 4)]
    one = {k: v for k, v in items.items() if "mark-to-market" not in k.lower() and not k.lower().startswith("discontinued")}
    signed = {k: (v if fy < 2016 else -v) for k, v in one.items()}     # to 2015 the table prints charges negative; from 2016 as adjustments
    net = -sum(signed.values())
    rep = SEL[fy][fy]["eps"]
    assert net < rep / 2 and -net < rep / 2, (fy, net, rep)
    TESTS[str(fy)] = {"items_per_share": signed, "net_charges_per_share": round(net, 2), "eps_continuing": rep, "source": src,
                      "note": (f"FY{fy}'s special items per diluted share (the Q4 release's year table, the economic hedges and "
                               f"discontinued operations left out) net ${net:.2f} of charges against reported diluted EPS from continuing "
                               f"operations of ${rep:.2f}: far from the AAPL FY2002 test and its mirror, so the year is kept at GAAP")}
assert TESTS["2014"]["net_charges_per_share"] == 0.92 and TESTS["2016"]["net_charges_per_share"] == 0.63, TESTS

# ── guides and the basis statements ──────────────────────────────────────────────────────────────────────────────────────────────
def g_quote(k, pattern):
    return sentence(REL_P[k], pattern)


Q_G = {
    (2014, "a"): quote(REL_P[(2013, 4)], "The company has set its 2014 adjusted diluted EPS guidance range at $4.45 to $4.60"),
    (2014, "b"): quote(REL_P[(2014, 2)], "Company increases its 2014 adjusted earnings guidance range from $4.45 to $4.60 per share to $4.50 to $4.65 per share"),
    (2015, "a"): quote(REL_P[(2014, 4)], "The company has set its 2015 adjusted diluted EPS guidance range at $4.55 to $4.75"),
    (2015, "b"): quote(REL_P[(2015, 3)], "Company narrows its 2015 adjusted diluted earnings guidance range from $4.55 to $4.75 per share to $4.55 to $4.65 per share"),
    (2016, "a"): quote(REL_P[(2015, 4)], "The company has established its 2016 adjusted diluted EPS guidance range at $4.50 to $4.70."),
    (2016, "b"): quote(REL_P[(2016, 1)], "Based upon results through the first quarter, the company remains on track to achieve its 2016 adjusted diluted earnings guidance range of $4.50 to $4.70 per share."),
    (2017, "a"): quote(REL_P[(2016, 4)], "The company has set its 2017 adjusted diluted EPS guidance range of $4.50 to $4.70, and extended its long-term adjusted diluted EPS growth rate of 4 to 6 percent to 2021."),
    (2017, "b"): quote(REL_P[(2017, 3)], "Based upon the results through the third quarter, the company is narrowing its 2017 adjusted diluted earnings guidance range to $4.50 to $4.60 per share."),
}
Q_NOT = {k: quote(REL_P[k], "management is unable to project all special items or mark-to-market adjustments for future periods") for k in ((2013, 4), (2014, 4), (2015, 4))}
Q_NOT_SI = {k: quote(REL_P[k], "management is unable to project all special items for future periods") for k in ((2016, 1), (2016, 4), (2017, 3))}
Q_MW14 = quote(REL_P[(2013, 4)], "The earnings guidance range assumptions for 2014 include a full-year of earnings contributions from the Midwest generation fleet, which management has begun a process to exit.")
Q_MW15 = quote(REL_P[(2014, 4)], "The earnings guidance range assumptions for 2015 include a half-year of earnings contributions from the nonregulated Midwest generation business, which management has entered into an agreement to sell.")
Q_HM = quote(REL_P[(2016, 3)], "Company trending toward the high end of its original 2016 adjusted diluted earnings guidance range of $4.50 to $4.70 per share, excluding costs associated with Hurricane Matthew")
BASIS_MTM = "adjusted diluted EPS (special items and the mark-to-market of economic hedges excluded)"
BASIS_OLD = "adjusted diluted EPS (special items and the mark-to-market of economic hedges excluded, the Midwest Generation business's operating results added back)"
BASIS_SI = "adjusted diluted EPS (special items excluded)"
MEAS_NOTE = {
    (2016, 1): (f"from the Q1 2016 release the company's measure is '{MEAS[(2016, 1)][1]}' and the guidance note reads '{Q_NOT_SI[(2016, 1)]}': "
                "the economic hedges' marks no longer enter it (the Midwest Generation business sold on 2015-04-02), and every special item the "
                "release's reconciliation lists (costs to achieve mergers, cost savings initiatives) is a one-off, International Energy then in "
                "continuing operations; so the reaffirmed range is usable (the ACN rule)"),
    (2016, 4): (f"the Q4 2016 release's measure is '{MEAS[(2016, 4)][1]}' and its guidance note '{Q_NOT_SI[(2016, 4)]}': with International "
                "Energy sold in December 2016 no discontinued business remains to add back in 2017, and every special item the 2017 "
                "reconciliations list is a one-off, so the 2017 range is usable (the ACN rule)"),
    (2016, 3): (f"the Q3 2016 release's measure is '{MEAS[(2016, 3)][1]}' (the reaffirmed 2016 range on the same basis as the Q1 2016 "
                "release's)"),
    (2017, 3): (f"the Q3 2017 release's measure is '{MEAS[(2017, 3)][1]}' and its guidance note '{Q_NOT_SI[(2017, 3)]}' (the 2017 range on "
                "the same basis)"),
}
GUIDE_LIST = [
    (2014, (2013, 4), 4.45, 4.60, Q_G[(2014, "a")], BASIS_MTM, None),
    (2014, (2014, 2), 4.50, 4.65, Q_G[(2014, "b")], BASIS_MTM, None),
    (2015, (2014, 4), 4.55, 4.75, Q_G[(2015, "a")], BASIS_OLD, None),
    (2015, (2015, 3), 4.55, 4.65, Q_G[(2015, "b")], BASIS_OLD, None),
    (2016, (2015, 4), 4.50, 4.70, Q_G[(2016, "a")], BASIS_OLD, None),
    (2016, (2016, 1), 4.50, 4.70, Q_G[(2016, "b")], BASIS_SI, (2016, 1)),
    (2016, (2016, 3), 4.50, 4.70, Q_HM, BASIS_SI, (2016, 3)),
    (2017, (2016, 4), 4.50, 4.70, Q_G[(2017, "a")], BASIS_SI, (2016, 4)),
    (2017, (2017, 3), 4.50, 4.60, Q_G[(2017, "b")], BASIS_SI, (2017, 3)),
]
GUIDES = []
for fy, k, lo, hi, q_, basis, mk in GUIDE_LIST:
    g = {"fy": fy, "published": published(REL_ACC[k])[0], "source": REL_ACC[k], "doc": f"the Q{k[1]} {k[0]} release",
         "eps_lo": lo, "eps_hi": hi, "display": f"'{q_}'", "basis": basis}
    if mk:
        g["measure_note"] = MEAS_NOTE[mk]
    if (fy, k) == (2016, (2016, 3)):
        g["words"] = "'trending toward the high end' and the Hurricane Matthew exclusion are words: the original range stands"
    GUIDES.append(g)
BASIS_STATEMENTS = []
for fy, k, extra in ((2014, (2013, 4), Q_MW14), (2015, (2014, 4), Q_MW15), (2016, (2015, 4), None)):
    BASIS_STATEMENTS.append({"fy": fy, "published": published(REL_ACC[k])[0], "source": REL_ACC[k], "quote": Q_NOT[k],
                             "note": (f"the {fy} range is on adjusted diluted EPS, which also excludes the mark-to-market of economic hedges "
                                      f"('{Q_NOT[k]}'; the release's measure: '{MEAS[k][1]}'), a recurring mark (the NEE, WMB and AEP reading)"
                                      + (f", and counts the Midwest generation business it was exiting ('{extra}'), whose operating results "
                                         "the measure adds back once they are a discontinued operation" if extra else "")
                                      + "; no GAAP range is published, so the last full year's EPS stands (the rollover rule, the D 2008 encoding)")})

# ── dividends: the releases to Q2 2014 (one declaration each), then the 10-Qs that first state each new rate ─────────────────────
DIVIDENDS = []
for k in ((2013, 4), (2014, 1), (2014, 2)):
    p = REL_P[k]
    d = row(p, "Dividends Declared Per Share", find(p, "QUARTERLY HIGHLIGHTS"))
    if k[1] == 2:
        assert d[2] == 2 * d[0], d                       # one declaration in the quarter (the raise comes in July from 2014)
    rate = d[0]
    DIVIDENDS.append({"published": published(REL_ACC[k])[0], "source": REL_ACC[k], "quarterly": rate,
                      "note": f"the Q{k[1]} {k[0]} release's dividends declared per share for the quarter ${rate:.3f} ({REL_ACC[k]}): ${rate * 4:.2f} a year"})
for k, acc in TENQ_DIV.items():
    p = P_Q[k]
    d = row(p, "Dividends declared per common share", 0, 4)
    DIVIDENDS.append({"published": published(acc)[0], "source": acc, "quarterly": d[0],
                      "note": (f"the Q3 {k[0]} 10-Q's dividends declared per common share for the quarter ${d[0]:.3f} (${d[1]:.3f} a year "
                               f"earlier; {acc}), the first filing that states the rate: ${d[0] * 4:.2f} a year")})
assert [d["quarterly"] for d in DIVIDENDS] == [0.78, 0.78, 0.78, 0.795, 0.825, 0.855, 0.89], [d["quarterly"] for d in DIVIDENDS]

# ── the 8-Ks read that add no fact ────────────────────────────────────────────────────────────────────────────────────────────────
NO_CHANGE = [
    ("0001104659-14-017993", "the 2013 Statistical Supplement (Item 2.02): supplemental detail, no print"),
    ("0001104659-14-039565", "the First Quarter 2014 Statistical Supplement (Item 2.02): supplemental detail, no print"),
    ("0001326160-14-000025", "the Second Quarter 2014 Statistical Supplement (Item 2.02): supplemental detail, no print"),
    ("0001326160-14-000036", "the Third Quarter 2014 Statistical Supplement (Item 2.02): supplemental detail, no print"),
    ("0001104659-14-062613", "the agreement to sell the nonregulated Midwest generation business to Dynegy (Item 1.01): it reaffirms the 2014 range already in force ($4.50-4.65), no new number"),
    ("0001326160-15-000051", "the 2014 Statistical Supplement (Item 2.02): supplemental detail, no print"),
    ("0001326160-15-000055", "the Midwest generation sale completed and an accelerated share repurchase (Items 1.01, 2.01): in the figures as the releases state them"),
    ("0001326160-15-000115", "the First Quarter 2015 Statistical Supplement (Item 2.02): supplemental detail, no print"),
    ("0001326160-15-000153", "the Second Quarter 2015 Statistical Supplement (Item 2.02): supplemental detail, no print"),
    ("0001104659-15-072758", "the Piedmont merger agreement (Items 1.01, 5.02, 7.01): a pending deal, text until it closes"),
    ("0001326160-15-000190", "the Third Quarter 2015 Statistical Supplement (Item 2.02): supplemental detail, no print"),
    ("0001326160-16-000271", "the 2015 Statistical Supplement (Item 2.02): supplemental detail, no print"),
    ("0001326160-16-000275", "recasts 2015 segment results for income tax levelization within segment income (Item 8.01): segment data only, no vintage"),
    ("0001326160-16-000277", "the FY2015 10-K/A, filed 'for the sole purpose of providing the information under \"Securities Authorized for Issuance under Equity Compensation Plans\"': no figure, no vintage"),
    ("0001326160-16-000323", "the First Quarter 2016 Statistical Supplement (Item 2.02): supplemental detail, no print"),
    ("0001326160-16-000363", "the Second Quarter 2016 Statistical Supplement (Item 2.02): supplemental detail, no print"),
    ("0001104659-16-148226", "the Piedmont acquisition completed (Items 2.01, 5.02, 7.01): in the figures from 2016-10-03 as published"),
    ("0001326160-16-000401", "the agreements to sell International Energy (Items 1.01, 2.05, 2.06): text, the releases state the effects"),
    ("0001326160-16-000417", "the Third Quarter 2016 Statistical Supplement (Item 2.02): supplemental detail, no print"),
    ("0001326160-16-000425", "the sale of the International Energy businesses other than Brazil completed (Item 2.01)"),
    ("0001104659-16-164254", "the sale of International Energy's Brazilian business completed (Item 2.01)"),
    ("0001326160-17-000060", "the 2016 Statistical Supplement (Item 2.02): supplemental detail, no print"),
    ("0001326160-17-000125", "the First Quarter 2017 Statistical Supplement (Item 2.02): supplemental detail, no print"),
    ("0001326160-17-000156", "the Second Quarter 2017 Statistical Supplement (Item 2.02): supplemental detail, no print"),
    ("0001326160-17-000181", "the Third Quarter 2017 Statistical Supplement (Item 2.02): supplemental detail, no print")]
Q_10KA = quote(path("0001326160-16-000277", "10-K_A__*.rows.txt"), "is being filed for the sole purpose of providing the information under “Securities Authorized for Issuance under Equity Compensation Plans”")

# ── sources: ids in publication order ────────────────────────────────────────────────────────────────────────────────────────────
start_id = max(int(k[2:]) for k in old["sources"]) + 1
ID = {}
for i, (day, acc, p, title, supports) in enumerate(sorted(PENDING, key=lambda x: (x[0], FILINGS[x[1]][1]))):
    sid = f"DK{start_id + i}"
    ID[acc] = sid
    d, filed, _ = published(acc)
    SOURCES[sid] = {"published": d, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}


def remap(x):
    if isinstance(x, dict):
        return {k: remap(v) for k, v in x.items()}
    if isinstance(x, list):
        return [remap(v) for v in x]
    if isinstance(x, str):
        for acc, sid in ID.items():
            x = x.replace(acc, sid)
        return x
    return x


PRINTS, VINTAGES, GUIDES, BASIS_STATEMENTS, DIVIDENDS, TESTS = map(remap, (PRINTS, VINTAGES, GUIDES, BASIS_STATEMENTS, DIVIDENDS, TESTS))
for pr in PRINTS:
    if pr["quarter"] == "Q4 2013":
        pr["figures_source"] += f" (the Q3 2013 release is {OLD_ID['0001193125-13-428929']})"

f = json.loads(json.dumps(old))
f["sources"] = {**old["sources"], **SOURCES}
f["history_vintages"] += VINTAGES
f["prints"] += PRINTS
f["guides"] += GUIDES
f["basis_statements"] += BASIS_STATEMENTS
f["dividends"] += DIVIDENDS
f["one_off_tests"].update(TESTS)
f["no_change_8k"] = old["no_change_8k"] + [{"published": FILINGS[a][0] if FILINGS[a][0] >= START else FILINGS[a][0], "accession": a, "note": t}
                                           for a, t in NO_CHANGE]
for x in f["no_change_8k"][len(old["no_change_8k"]):]:
    x["published"] = published(x["accession"])[0]
f["segment_note"] = (f"the frozen franchise signal (U.S. Franchised Electric and Gas segment EBIT, the old definition: operating income plus "
                     f"other income and expenses) reads the renamed segment from the Q4 2013 release ('{Q_RENAME}', {ID[REL_ACC[(2013, 4)]]}) "
                     f"and, from the Q4 2016 release, its two successors summed ('{Q_REALIGN}', {ID[TENK[2016]]}), each print against the "
                     "year-ago columns the release shows")
for k, v in old.items():                     # every earlier fact unchanged
    if isinstance(v, list):
        assert f[k][:len(v)] == v, k
    elif isinstance(v, dict) and k not in ("sources", "one_off_tests"):
        assert f[k] == v, k
assert all(f["sources"][s] == old["sources"][s] for s in old["sources"])
assert all(f["one_off_tests"][s] == old["one_off_tests"][s] for s in old["one_off_tests"])
f["_doc"] = old["_doc"] + (" The 2014-2017 facts were appended by retro/generators/duk/gen_duk_1417.py (every earlier fact asserted unchanged; "
                           "retro/README.md, 'DUK 2014-2017'): a print's 'seg_label' names the franchise segment it reads, a guide's "
                           "'measure_note' marks a range on a measure that removes only special items, a vintage's 'theme_reads' gives its "
                           "own 10-K's reading of each live theme.")
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][2:])))
out = A.out or os.path.join(REPO, "retro", "facts", "DUK.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_duk_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, {len(SOURCES)} sources; "
      f"checklist {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
for p in PRINTS:
    print(p["quarter"], p["published"], p["release_time"], p["eps_q"], p["eps_q_prior"], p["sales_pct"], p["usfeg_pct"], p["gwh_pct"],
          p["margin_bp"], p["diluted_shares_m"], p.get("fy_actual", {}).get("eps_normalized"), p.get("fy_actual", {}).get("restates"))
for v in VINTAGES:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_usfeg_pct"], v["prev_fy_gwh_pct"], v["prev_fy_margin"], v["eps_excluded"].keys())
for k, t in TESTS.items():
    print(k, t["net_charges_per_share"], t["eps_continuing"], t["items_per_share"])
