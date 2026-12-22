#!/usr/bin/env python3
"""Extend retro/facts/DUK.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is unchanged.

The discipline of the earlier sheets (gen_duk.py, gen_duk_1013.py, gen_duk_1417.py; retro/README.md, "DUK" to "DUK 2018-2021"): every raw
figure from its own row by label, every growth rate, margin and margin change computed, every quoted sentence asserted present in its own
filing, and a verbatim checklist written. Run (the downloads, CIK 1326160):

    python3 retro/tools/edgar.py index 1326160 <dir>
    python3 retro/tools/edgar.py fetch 1326160 <dir> --from 2018-01-01 --to 2021-12-31 --forms 10-K 10-K/A 10-Q 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 1326160 <dir> --from 2017-01-01 --to 2017-12-31 --acc 0001326160-17-000172   # the Q3 2017 release
    python3 -I retro/generators/duk/gen_duk_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/DUK.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_duk_1821.json

--facts-in is the 2008-2017 sheet (default: retro/facts/DUK.json, which must then hold no fact published in 2018 or later). What it appends:
four history vintages (the FY2017-FY2019 10-Ks: Item 6's five years of revenue, continuing EPS and dividends with the statement of
operations' three years of pre-tax income, tax and diluted shares; the FY2020 10-K, whose Item 6 is 'not applicable': its statement of
operations' three years, the dividend from its EPS note; the years no longer printed carried with their own sources and dates), each year
from 2017 at the company's adjusted EPS from its Q4 release, as the measure removes only special items and every special item of 2017-2020
is a listed one-off (the ACN rule, as 2006-2007 were read in 2008); the sixteen earnings releases of Q4 2017 to Q3 2021 (each a print, the Q4
ones with their full year until the 10-K; EPS from each release's earnings variances table, adjusted from Q1 2018; the franchise segment's
EBIT on the old definition, operating income plus total other income and expenses of Electric Utilities and Infrastructure and Gas
Utilities and Infrastructure, from the quarterly highlights' segment blocks to Q1 2018 and the condensed consolidating statements of
operations from Q2 2018; Duke Energy Carolinas' GWh sales from the electric operating statistics); every adjusted EPS guidance range, each on
the special-items-only measure ('measure_note'), the 8-K of 2021-01-28's 2021 range included; the dividend rates (the Q3 10-Qs, the first
filings that state each rate); the year notes; and each vintage's reading of every live theme on its own 10-K's words ('theme_reads').
Extending it (2022 on): a gen_duk_2226.py that reads this sheet, asserts every fact to 2021 unchanged and appends (the same pattern).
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
_ap.add_argument("--facts-in", help="the 2008-2017 fact sheet to extend (default retro/facts/DUK.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/DUK.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_duk_1821.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2018-01-01", "2021-12-31"
CIK = 1326160
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT, SOURCES = {}, {}, {}
FACTS_IN = A.facts_in or os.path.join(REPO, "retro", "facts", "DUK.json")
old = json.load(open(FACTS_IN, encoding="utf-8"))
assert all(s["published"] < START for s in old["sources"].values()), "the input sheet already holds a fact of 2018 or later"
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
    t = " ".join(lines(p))
    m = re.search(pattern, t)          # the match, then its sentence (no '.' on either side up to the next period): linear time
    assert m, (p, pattern)
    a = t.rfind(".", 0, m.start()) + 1
    b = t.find(".", m.end())
    assert b > 0, (p, pattern)
    return quote(p, t[a:b + 1].strip())


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "").strip()
    if c in ("--", "—", "-", "", "- -", "---", "―", "–"):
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


def rowr(p, regex, start=0, stop=None):
    """The first row from `start` whose label matches `regex`: (label, numeric cells; '(3.5 | %)' pairs joined)."""
    for x in lines(p)[start:stop]:
        cells = [c.strip() for c in x.split("|")]
        if re.match(regex, label_of(cells[0])) and len(cells) > 1:
            CHECK.setdefault(p, []).append(x)
            vals = []
            for c in cells[1:]:
                if c in ("%)",) or not c:
                    continue
                vals.append(c)
            return label_of(cells[0]), vals
    raise AssertionError((p, regex, start))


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
# a negative year-ago figure: growth measured on its absolute value (the CAT and SPGI rule, as build_duk.py's EPS growth)
gpct = lambda a, b: pct(a, b) if a > 0 else round(round((b - a) / abs(a) * 100, 2), 1)

# ── sources ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
TENK = {2017: "0001326160-18-000034", 2018: "0001326160-19-000057", 2019: "0001326160-20-000034", 2020: "0001326160-21-000063"}
P_K = {fy: path(acc, "10-K__*.rows.txt") for fy, acc in TENK.items()}
for fy, acc in TENK.items():
    source(acc, P_K[fy], f"Duke Energy Corporation FY{fy} Form 10-K",
           (f"five-year selected data {fy - 4}-{fy} (revenue, continuing EPS, dividends), " if fy < 2020 else
            "Item 6 'not applicable', so the statement of operations' three years (revenue, continuing EPS) and the EPS note's dividends, ")
           + "the statements of operations and cash flows (pre-tax income, tax, diluted shares), the segment note, Item 7's franchise segment "
           "tables, Items 1, 1A and 5")
RELEASES = [((2017, 4), "0001326160-18-000030"), ((2018, 1), "0001326160-18-000137"), ((2018, 2), "0001326160-18-000173"),
            ((2018, 3), "0001326160-18-000196"), ((2018, 4), "0001326160-19-000010"), ((2019, 1), "0001326160-19-000150"),
            ((2019, 2), "0001326160-19-000187"), ((2019, 3), "0001326160-19-000228"), ((2019, 4), "0001326160-20-000029"),
            ((2020, 1), "0001326160-20-000148"), ((2020, 2), "0001326160-20-000198"), ((2020, 3), "0001326160-20-000220"),
            ((2020, 4), "0001326160-21-000022"), ((2021, 1), "0001326160-21-000133"), ((2021, 2), "0001326160-21-000213"),
            ((2021, 3), "0001326160-21-000228")]
REL_P, REL_ACC = {}, {}
for (fy, q), acc in RELEASES:
    p = path(acc, "EX-99.1__*.rows.txt")
    REL_P[(fy, q)], REL_ACC[(fy, q)] = p, acc
    source(acc, p, f"Duke Energy Q{q} {fy} earnings release (8-K Item 2.02, exhibit 99.1)",
           f"Q{q} {fy} reported and adjusted EPS (the earnings variances table), the reconciliation of reported to adjusted EPS and its "
           "special items, diluted shares, the franchise segments' operating income and total other income and expenses, Duke Energy "
           "Carolinas' GWh sales, the condensed consolidated (and consolidating) statements of operations and every guidance sentence"
           + (", the full year" if q == 4 else ""))
P_Q317 = path("0001326160-17-000172", "EX-99.1__*.rows.txt")        # the Q3 2017 release (DK63), for Q4 2017's quarter
TENQ_DIV = {(2018, 3): "0001326160-18-000201", (2019, 3): "0001326160-19-000229", (2020, 3): "0001326160-20-000224",
            (2021, 3): "0001326160-21-000231"}
P_Q = {k: path(acc, "10-Q__*.rows.txt") for k, acc in TENQ_DIV.items()}
for (fy, q), acc in TENQ_DIV.items():
    source(acc, P_Q[(fy, q)], f"Duke Energy Q{q} {fy} Form 10-Q",
           f"the dividends declared per common share for the three months ended September 30, {fy} (the first filing that states the rate)")
GIC_ACC = "0001104659-21-008865"
P_GIC = path(GIC_ACC, "8-K__*.rows.txt")
P_GIC2 = path(GIC_ACC, "EX-99.2__*.rows.txt")      # the press release (exhibit 99.2): the range's measure
source(GIC_ACC, P_GIC, "Duke Energy 8-K of 2021-01-28 (Items 1.01, 7.01: the GIC investment in Duke Energy Indiana, the 2021 guidance)",
       "the 2021 adjusted EPS guidance range of $5.00 to $5.30 (Item 7.01) and the agreement for GIC's 19.9% interest in Duke Energy Indiana")
ACP_ACC = "0001104659-20-080869"
P_ACP = path(ACP_ACC, "8-K__*.rows.txt")
source(ACP_ACC, P_ACP, "Duke Energy 8-K of 2020-07-06 (Items 2.06, 8.01: the Atlantic Coast Pipeline cancelled)",
       "the ACP cancellation and its charges, treated as special items, and the 2020 results 'trending to the low end' of the range")

# ── history vintages ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
def statement10k(p, fy):
    """The 10-K's consolidated statement of operations: revenue, pre-tax income, tax, continuing EPS (diluted), diluted shares for its
    three years."""
    h0 = [i for i, x in enumerate(lines(p)) if x == "CONSOLIDATED STATEMENTS OF OPERATIONS" and lines(p)[i - 1] == "DUKE ENERGY CORPORATION"][0]
    st = [i for i, x in enumerate(lines(p)) if i > h0 and label_of(x.split("|")[0]).lower() == "income from continuing operations before income taxes"][0]
    assert st < h0 + 40, (fy, h0, st)
    hdr = [x for x in lines(p)[st - 40:st] if re.match(r"^\(in millions, except per.share amounts\) \| 20\d\d \| 20\d\d \| 20\d\d$", x, re.I)][-1]
    assert [int(y) for y in re.findall(r"20\d\d", hdr)] == [fy, fy - 1, fy - 2], (fy, hdr)
    CHECK.setdefault(p, []).append(hdr)
    rv = row(p, "Total operating revenues", st - 30, 3, st)
    pt = row(p, "Income From Continuing Operations Before Income Taxes", st, 3, st + 1)
    tax = row(p, ["Income Tax Expense From Continuing Operations", "Income Tax (Benefit) Expense From Continuing Operations"], st, 3, st + 2)
    k = findr(p, r"Income from continuing operations (attributable|available) to Duke Energy Corporation common stockholders$", st)
    assert k < st + 16, (fy, k)
    eps = row(p, ["Diluted", "Basic and Diluted"], k, 3, k + 3)
    w = findp(p, "Weighted average shares outstanding", k, 0, True)
    assert w < k + 12, (fy, w)
    sh = row(p, ["Diluted", "Basic and Diluted"], w, 3, w + 3)
    return {fy - j: {"rev_m": rv[j], "pt_m": pt[j], "tax_m": tax[j], "eps": eps[j], "shares": sh[j]} for j in range(3)}


def selected(p, fy):
    """Item 6 (revenue, continuing EPS, dividends, five years) where printed, and the statement of operations' three years."""
    out = statement10k(p, fy)
    s = [i for i, x in enumerate(lines(p)) if x.upper().startswith("ITEM 6. SELECTED FINANCIAL DATA")][-1]
    if fy == 2020:
        quote(p, "This is not applicable for any of the Duke Energy Registrants.")
        n = findp(p, "Dividends declared per common share")
        d = row(p, "Dividends declared per common share", n, 3, n + 1)
        e = findr(p, r"EPS from continuing operations available to Duke Energy common stockholders$", n - 12)
        assert e < n and row(p, "Basic and Diluted", e, 3, e + 2) == [out[y]["eps"] for y in (2020, 2019, 2018)]
        for j, y in enumerate((2020, 2019, 2018)):
            out[y]["div"] = d[j]
        return out
    yl = next(x for x in lines(p)[s + 1:s + 4] if x.startswith("(in millions"))
    yrs = [int(y) for y in re.findall(r"\b(20\d\d)\b", yl)]
    assert yrs == list(range(fy, fy - 5, -1)), (fy, yl)
    CHECK.setdefault(p, []).append(yl)
    rev = row(p, "Total operating revenues", s, 5, s + 8)
    k = findr(p, r"Income from continuing operations (attributable|available) to Duke Energy Corporation common", s)
    assert k < s + 14, (fy, k)
    eps = row(p, ["Diluted", "Basic and diluted"], k, 5, k + 3)
    div = row(p, ["Dividends declared per share of common stock", "Dividends declared per share"], s, 5, s + 24)
    for j, y in enumerate(yrs):
        out.setdefault(y, {}).update(rev_m=rev[j], eps=eps[j], div=div[j])
        if j < 3:
            assert (out[y]["rev_m"], out[y]["eps"]) == (rev[j], eps[j]), (fy, y)
    return out


SEL = {fy: selected(P_K[fy], fy) for fy in P_K}
assert [SEL[2017][y]["eps"] for y in (2013, 2014, 2015, 2016, 2017)] == [3.21, 3.58, 3.80, 3.71, 4.37], SEL[2017]
assert [SEL[2018][y]["eps"] for y in (2014, 2015, 2016, 2017, 2018)] == [3.58, 3.80, 3.71, 4.37, 3.73], SEL[2018]
assert [SEL[2019][y]["eps"] for y in (2015, 2016, 2017, 2018, 2019)] == [3.80, 3.71, 4.37, 3.73, 5.07], SEL[2019]
assert [SEL[2020][y]["eps"] for y in (2018, 2019, 2020)] == [3.73, 5.07, 1.71], SEL[2020]
OLDV = old["history_vintages"][-1]
assert {y: SEL[2017][y]["eps"] for y in (2013, 2014, 2015, 2016)} == {int(k): v for k, v in OLDV["eps_normalized"].items() if k in ("2013", "2014", "2015", "2016")}


def segtable(p, fy):
    """Item 7's franchise tables: EBIT on the old definition (operating income plus other income and expenses) of Electric Utilities and
    Infrastructure plus Gas Utilities and Infrastructure, and Duke Energy Carolinas' GWh sales, for fy and fy-1 (variance columns skipped)."""
    s = [i for i, x in enumerate(lines(p)) if re.match(r"Duke Energy Carolinas.{0,2} (GWh sales|Gigawatt-[Hh]ours \(GWh\) sales)", x)][0]
    g = row(p, label_of(lines(p)[s].split("|")[0]), s, None, s + 1)
    oi = row(p, ["Operating Income"], s - 14, None, s)
    ot = row(p, ["Other Income and Expenses, net", "Other Income and Expenses"], s - 14, None, s)
    k = find(p, "Gas Utilities and Infrastructure", s)
    oi2 = row(p, "Operating Income", k, None, k + 16)
    ot2 = row(p, ["Other Income and Expenses", "Other Income and Expenses, net"], k, None, k + 16)
    e = {fy: oi[0] + ot[0] + oi2[0] + ot2[0], fy - 1: oi[1] + ot[1] + oi2[1] + ot2[1]}
    return {"ebit": e, "gwh": {fy: g[0], fy - 1: g[1]},
            "parts": "Electric Utilities and Infrastructure plus Gas Utilities and Infrastructure"}


UT = {fy: segtable(P_K[fy], fy) for fy in P_K}


def segblock(p, fy):
    """The segment note's unaffiliated revenues for fy and fy-1: {segment: revenue} with the consolidated total."""
    out = {}
    for y in (fy, fy - 1):
        s = find(p, f"Year Ended December 31, {y}", findp(p, "Unaffiliated", 0, 0, True) - 40)
        k = [i for i in range(s, s + 8) if lines(p)[i].lower().startswith("unaffiliated revenues")][0]
        hdr = " ".join(lines(p)[s + 1:k])
        assert "Electric" in hdr, (fy, hdr)
        v = row(p, ["Unaffiliated revenues", "Unaffiliated Revenues"], k, 7, k + 1)
        names = ["Electric Utilities and Infrastructure", "Gas Utilities and Infrastructure", "Commercial Renewables"]
        out[y] = dict(zip(names + ["Total reportable", "Other", "Eliminations", "Total consolidated"], v))
        assert out[y]["Total consolidated"] == SEL[fy][y]["rev_m"], (fy, y, v)
    return out


SEG = {fy: segblock(P_K[fy], fy) for fy in P_K}


def cashflow(p):
    h0 = [i for i, x in enumerate(lines(p)) if x == "CONSOLIDATED STATEMENTS OF CASH FLOWS" and lines(p)[i - 1] == "DUKE ENERGY CORPORATION"][0]
    s = findp(p, "CASH FLOWS FROM OPERATING ACTIVITIES", h0, 0, True)
    g = lambda labels: row(p, labels, s, 3)[0]
    rep = 0.0
    for x in lines(p)[s:s + 120]:
        if label_of(x.split("|")[0]).lower() in ("repurchase of common shares", "purchases of treasury shares", "repurchase of common stock"):
            rep = -row(p, label_of(x.split("|")[0]), s, 3)[0]
            break
    return {"ocf": g("Net cash provided by operating activities"), "capex": -g("Capital expenditures"),
            "div": -g("Dividends paid"), "rep": rep,
            "cash": g(["Cash and cash equivalents at end of period", "Cash, cash equivalents and restricted cash at end of period"])}


CF = {fy: cashflow(P_K[fy]) for fy in P_K}
for fy in P_K:
    assert not re.search(r"cyclical", " ".join(lines(P_K[fy])), re.I), fy               # DURABLE: no business called cyclical
Q_BIZ = {fy: sentence(P_K[fy], r"Duke Energy Corporation \(collectively with its subsidiaries, Duke Energy\)|Duke Energy is an energy company headquartered")
         for fy in P_K}
Q_GHG = {fy: sentence(P_K[fy], r"(greenhouse gas|GHG emissions|carbon dioxide)") for fy in P_K}
Q_LIST = {fy: sentence(P_K[fy], r"(common stock is listed for trading on the New York Stock Exchange|common stock of Duke Energy is listed and traded on the (New York Stock Exchange|NYSE)|is listed and traded on the New York Stock Exchange)") for fy in P_K}
Q_COAL = {fy: sentence(P_K[fy], r"(Large amounts of coal are purchased under (long-term|supply) contracts with mining operators|coal (is|are) purchased (primarily )?under (long-term|supply) contracts)") for fy in P_K}
WORDS = {fy: {w: len(re.findall(pat, " ".join(lines(P_K[fy])), re.I)) for w, pat in (
    ("cloud", r"\bcloud"), ("e-commerce", r"e-?commerce|online retail"), ("streaming", r"streaming"),
    ("own reserves", r"proved reserves|natural gas reserves|oil reserves|refiner"), ("coal reserves", r"coal reserves"),
    ("electric vehicle", r"electric vehicle"), ("crypto", r"crypto|bitcoin|blockchain|digital currenc"))} for fy in P_K}
assert WORDS == {2017: {"cloud": 0, "e-commerce": 0, "streaming": 0, "own reserves": 0, "coal reserves": 0, "electric vehicle": 1, "crypto": 0},
                 2018: {"cloud": 1, "e-commerce": 0, "streaming": 0, "own reserves": 0, "coal reserves": 0, "electric vehicle": 0, "crypto": 0},
                 2019: {"cloud": 1, "e-commerce": 0, "streaming": 0, "own reserves": 0, "coal reserves": 0, "electric vehicle": 1, "crypto": 0},
                 2020: {"cloud": 1, "e-commerce": 0, "streaming": 0, "own reserves": 0, "coal reserves": 1, "electric vehicle": 1, "crypto": 0}}, WORDS
Q_CLOUD = {fy: sentence(P_K[fy], r"cloud service providers") for fy in (2018, 2019, 2020)}
Q_EV = {2017: sentence(P_K[2017], r"an electric vehicle charging station pilot program"),
        2019: sentence(P_K[2019], r"electric vehicle \(EV\) infrastructure pilot"),
        2020: sentence(P_K[2020], r"[Ee]lectric [Vv]ehicle")}
Q_COALRES = sentence(P_K[2020], r"adequate domestic coal reserves")
Q_ACP = sentence(P_K[2020], r"Duke Energy and Dominion announced the cancellation of the ACP pipeline")
BUSINESS = {
    2017: ("Electric Utilities and Infrastructure (regulated electric utilities in the Carolinas, Florida, Indiana, Ohio and Kentucky), Gas "
           "Utilities and Infrastructure (Piedmont Natural Gas, gas distribution in Ohio and Kentucky, pipeline investments) and Commercial "
           "Renewables"),
    2018: ("Electric Utilities and Infrastructure (regulated electric utilities in the Carolinas, Florida, Indiana, Ohio and Kentucky), Gas "
           "Utilities and Infrastructure (Piedmont Natural Gas, gas distribution in Ohio and Kentucky, pipeline investments) and Commercial "
           "Renewables"),
    2019: ("Electric Utilities and Infrastructure (regulated electric utilities in the Carolinas, Florida, Indiana, Ohio and Kentucky), Gas "
           "Utilities and Infrastructure (Piedmont Natural Gas, gas distribution in Ohio and Kentucky, pipeline investments) and Commercial "
           "Renewables"),
    2020: ("Electric Utilities and Infrastructure (regulated electric utilities in the Carolinas, Florida, Indiana, Ohio and Kentucky), Gas "
           "Utilities and Infrastructure (Piedmont Natural Gas, gas distribution in Ohio and Kentucky; the Atlantic Coast Pipeline cancelled "
           "in July 2020) and Commercial Renewables")}

PT_LABELS = ["Income From Continuing Operations Before Income Taxes", "(Loss) Income From Continuing Operations Before Income Taxes",
             "Income (Loss) From Continuing Operations Before Income Taxes", "Income Before Income Taxes", "(Loss) Income Before Income Taxes",
             "Income (Loss) Before Income Taxes", "Loss Before Income Taxes"]
NI_LABELS = ["Net Income Attributable to Duke Energy Corporation", "Net (Loss) Income Attributable to Duke Energy Corporation",
             "Net Income (Loss) Attributable to Duke Energy Corporation",
             "Segment Income / Other Net Loss / Net Income Attributable to Duke Energy Corporation"]
# ── releases ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def statement(p, q):
    """The (condensed) consolidated statement of operations: operating revenues, pre-tax income and net income attributable to Duke per
    column (quarter, year-ago quarter[, year to date, year-ago]; a Q4 release: three years)."""
    s = [i for i, x in enumerate(lines(p)) if re.search(r"CONSOLIDATED STATEMENTS OF OPERATIONS$", x.upper()) and "CONSOLIDATING" not in x.upper()][0]
    n = {1: 2, 2: 4, 3: 4, 4: 3}[q]
    rv = row(p, "Total operating revenues", s, n, s + 30)
    pt = row(p, PT_LABELS, s, n, s + 45)
    ni = row(p, NI_LABELS, s, n, s + 52)
    return rv, pt, ni


def consolidating(p):
    """The condensed consolidating statements of operations (from Q2 2018): {period title: {column: (revenue, operating income, total other
    income and expenses, pre-tax income, net income attributable to Duke)}}, the column order asserted."""
    out = {}
    for i, x in enumerate(lines(p)):
        if x.upper() != "CONDENSED CONSOLIDATING STATEMENTS OF OPERATIONS":
            continue
        title = next(y for y in lines(p)[i + 1:i + 4] if re.match(r"(Three|Six|Nine|Twelve) Months Ended|Years? Ended", y))
        h = next(j for j in range(i + 1, i + 6) if lines(p)[j].lower().startswith("(in millions)"))
        cols = [c.strip() for c in lines(p)[h].split("|")[1:]]
        assert cols == ["Electric Utilities and Infrastructure", "Gas Utilities and Infrastructure", "Commercial Renewables", "Other",
                        "Eliminations/Adjustments", "Duke Energy"], (p, cols)
        CHECK.setdefault(p, []).append(lines(p)[h])
        end = h + 40
        rv = row(p, "Total operating revenues", h, 6, end)
        oi = row(p, ["Operating Income", "Operating Income (Loss)", "Operating (Loss) Income"], h, 6, end)
        ot = row(p, ["Total Other Income and Expenses", "Total other income and expenses"], h, 6, end)
        pt = row(p, PT_LABELS, h, 6, end)
        assert title not in out, (p, title)
        out[title] = {"rev": rv, "oi": oi, "ot": ot, "pt": pt}
    return out


def blocks(p, n):
    """To Q1 2018: the quarterly highlights' segment blocks: operating income plus other income and expenses of the two franchise segments
    (n columns)."""
    s = find(p, "QUARTERLY HIGHLIGHTS")
    ue = [0.0] * n
    for h_ in ("ELECTRIC UTILITIES AND INFRASTRUCTURE", "GAS UTILITIES AND INFRASTRUCTURE"):
        u = find(p, h_, s)
        oi = row(p, ["Operating Income", "Operating Income (Loss)"], u, n, u + 18)
        ot = row(p, ["Total other income and expenses", "Other Income and Expenses"], u, n, u + 19)
        ue = [ue[j] + oi[j] + ot[j] for j in range(n)]
    return ue


def shares(p, n):
    w = [i for i, x in enumerate(lines(p)) if x.lower() == "weighted average shares outstanding"][0]
    return row(p, ["Diluted", "Basic and Diluted"], w, n, w + 3)


def gwh(p):
    """Duke Energy Carolinas' GWh sales: the electric operating statistics' total consolidated sales row (quarter, year-ago[, period,
    year-ago period])."""
    lab, cells = rowr(p, r"Total Consolidated Electric Sales . Duke Energy Carolinas$")
    vals = [num(c) for c in cells if re.match(r"^[\d,]+$", c)]
    assert len(vals) in (2, 4), (p, cells)
    return vals


def variances(p, fy, q):
    """The earnings variances table's consolidated EPS (its last column) for the quarter and the year-ago quarter: reported, and adjusted
    where printed (a year without special items prints its reported row only, its adjusted equal). Q4: the year too."""
    out = {}
    for y in (fy, fy - 1):
        for per in (("QTD",) if q > 1 else ("YTD", "QTD")) + (("YTD",) if q == 4 else ()):
            for kind in ("Reported", "Adjusted"):
                lab = f"{y} {per} {kind} Earnings Per Share"
                hit = [x for x in lines(p) if x.startswith(lab + " |") or x.startswith(lab + ", Diluted |")]
                if hit:
                    CHECK.setdefault(p, []).append(hit[0])
                    out[(y, "Q" if (per == "QTD" or q == 1) else "Y", kind)] = num(hit[0].split("|")[-1])
    for y in (fy, fy - 1):
        for per in ("Q",) + (("Y",) if q == 4 else ()):
            assert (y, per, "Reported") in out, (p, y, per, out)
            out.setdefault((y, per, "Adjusted"), out[(y, per, "Reported")])
    return out


ST, CONS, SH, GW, VAR = {}, {}, {}, {}, {}
for k in REL_P:
    p = REL_P[k]
    ST[k] = statement(p, k[1])
    CONS[k] = consolidating(p) if any(x.upper() == "CONDENSED CONSOLIDATING STATEMENTS OF OPERATIONS" for x in lines(p)) else None
    SH[k] = shares(p, 2 if k[1] == 1 else 4)
    GW[k] = gwh(p)
    VAR[k] = variances(p, *k)
assert [k for k in REL_P if CONS[k] is None] == [(2017, 4), (2018, 1)], [k for k in REL_P if CONS[k] is None]
ST317 = statement(P_Q317, 3)

MEAS_SENT = {}
for k in REL_P:
    m = re.search(r"Adjusted earnings and adjusted (diluted )?EPS represent income (\(loss\) )?from continuing operations (attributable|available) to Duke "
                  r"Energy[^.]*?adjusted for the dollar and per.share impact of special items\.", " ".join(lines(REL_P[k])))
    assert m, k
    MEAS_SENT[k] = quote(REL_P[k], m.group(0))
Q_DISC = quote(REL_P[(2017, 4)], "Adjusted earnings also include operating results of the International Disposal Group, which has been classified as discontinued operations.")
Q_BASIC = sentence(REL_P[(2019, 4)], r"Beginning in 2020, Duke Energy will use adjusted basic EPS as the financial measure to evaluate management performance")

NEXT = {(2017, 4): "Q1 2018 print (early May)", (2018, 1): "Q2 2018 print (early August)", (2018, 2): "Q3 2018 print (early November)",
        (2018, 3): "Q4 2018 print (February)", (2018, 4): "Q1 2019 print (early May)", (2019, 1): "Q2 2019 print (early August)",
        (2019, 2): "Q3 2019 print (early November)", (2019, 3): "Q4 2019 print (February)", (2019, 4): "Q1 2020 print (May)",
        (2020, 1): "Q2 2020 print (early August)", (2020, 2): "Q3 2020 print (early November)", (2020, 3): "Q4 2020 print (February)",
        (2020, 4): "Q1 2021 print (early May)", (2021, 1): "Q2 2021 print (early August)", (2021, 2): "Q3 2021 print (early November)",
        (2021, 3): "Q4 2021 print (February)"}
QT = {1: "Three Months Ended March 31, {y}", 2: "Three Months Ended June 30, {y}", 3: "Three Months Ended September 30, {y}",
      4: "Three Months Ended December 31, {y}"}
YT = ["Year Ended December 31, {y}", "Years Ended December 31, {y}", "Twelve Months Ended December 31, {y}",
      "Year Ended December {y}"]   # the Q4 2020 release prints "Year Ended December 2020"


def taxtable_pt(p):
    ks = [i for i, x in enumerate(lines(p)) if x.startswith("Reported Income From Continuing Operations Before Income Taxes")]
    assert len(ks) == 2, (p, ks)
    a = row(p, "Reported Income From Continuing Operations Before Income Taxes", ks[0], 2, ks[0] + 1)
    b = row(p, "Reported Income From Continuing Operations Before Income Taxes", ks[1], 2, ks[1] + 1)
    return a, b


def cons_get(k, title):
    return CONS[k][title]


def year_title(k, y):
    hit = [t.format(y=y) for t in YT if t.format(y=y) in CONS[k]]
    assert len(hit) == 1, (k, y, list(CONS[k]))
    return hit[0]


PRINTS = []
for (fy, q), acc in RELEASES:
    p = REL_P[(fy, q)]
    day, filed, when = published(acc)
    rv, pt, ni = ST[(fy, q)]
    v = VAR[(fy, q)]
    if CONS[(fy, q)] is None:                     # Q4 2017 and Q1 2018: the highlights' segment blocks
        n = 4 if q == 4 else 2
        ue = blocks(p, n)
        if q == 4:
            rev, revp = rv[0] - ST317[0][2], rv[1] - ST317[0][3]
            niv, nip = ni[0] - ST317[2][2], ni[1] - ST317[2][3]
            (ptv, _), (ptp, _) = taxtable_pt(p)
            assert (ptv, ptp) == (pt[0] - ST317[1][2], pt[1] - ST317[1][3]), (fy, ptv, ptp)
            fig_src = ("operating revenues and net income: the year in the release's statement of operations less the Q3 2017 release's nine "
                       "months (DK63); pre-tax income from the release's adjusted effective tax rate tables ('Reported Income From Continuing "
                       "Operations Before Income Taxes'), equal to the subtraction; the franchise segments from the quarterly highlights' "
                       "segment blocks")
            seg = (ue[0], ue[1])
        else:
            rev, revp, ptv, ptp, niv, nip = rv[0], rv[1], pt[0], pt[1], ni[0], ni[1]
            fig_src = "the release's condensed consolidated statement of operations; the franchise segments from the quarterly highlights' segment blocks"
            seg = (ue[0], ue[1])
    else:
        c0, c1 = cons_get((fy, q), QT[q].format(y=fy)), cons_get((fy, q), QT[q].format(y=fy - 1))
        seg = (c0["oi"][0] + c0["ot"][0] + c0["oi"][1] + c0["ot"][1], c1["oi"][0] + c1["ot"][0] + c1["oi"][1] + c1["ot"][1])
        if q == 4:
            rev, revp, ptv, ptp = c0["rev"][5], c1["rev"][5], c0["pt"][5], c1["pt"][5]
            n9 = ST[(fy, 3)][2]
            niv, nip = ni[0] - n9[2], ni[1] - n9[3]
            assert (rev, revp) == (rv[0] - ST[(fy, 3)][0][2], rv[1] - ST[(fy, 3)][0][3]), (fy, rev, revp)
            fig_src = ("the release's condensed consolidating statements of operations for the two fourth quarters (the Duke Energy column, "
                       "equal to the year less the Q3 release's nine months; the franchise segments' columns); net income the year less the "
                       "nine months")
        else:
            rev, revp, ptv, ptp, niv, nip = rv[0], rv[1], pt[0], pt[1], ni[0], ni[1]
            assert (c0["rev"][5], c1["rev"][5], c0["pt"][5], c1["pt"][5]) == (rev, revp, ptv, ptp), ((fy, q), c0, c1)
            fig_src = ("the release's condensed consolidated statement of operations; the franchise segments from its condensed consolidating "
                       "statements of operations")
    g = GW[(fy, q)]
    rep, repp = v[(fy, "Q", "Reported")], v[(fy - 1, "Q", "Reported")]
    adj, adjp = v[(fy, "Q", "Adjusted")], v[(fy - 1, "Q", "Adjusted")]
    m, m0 = ptv / rev * 100, ptp / revp * 100
    if (fy, q) == (2017, 4):
        # the year-ago quarter's adjusted EPS adds back the International Disposal Group's operating results (a discontinued operation),
        # so this print stays on reported EPS from continuing operations, as the 2016-2017 prints did
        basis, opm = "as-reported", "adjusted"
        hlq = row(p, "Diluted", findr(p, r"Income from continuing operations attributable to Duke Energy Corporation common", find(p, "QUARTERLY HIGHLIGHTS")), 4)
        eq, eqp = hlq[0], hlq[1]
        note = (f"reported diluted EPS from continuing operations ${eq:.2f} vs ${eqp:.2f} (the release's highlights, the year-ago quarter as "
                f"the release shows it); the release's adjusted ${adj:.2f} vs ${adjp:.2f}: its year-ago quarter adds back the operating results "
                f"of the International Disposal Group, a discontinued operation ('{Q_DISC}'), so the reported figure from continuing operations "
                "stands for this print (the quarterly EPS signal as reported, as for 2016-2017)")
    else:
        eq, eqp, basis, opm = adj, adjp, "adjusted", "special items"
        note = (f"adjusted EPS ${adj:.2f} vs ${adjp:.2f} (the release's earnings variances table, the year-ago quarter as the release shows it; "
                f"reported ${rep:.2f} vs ${repp:.2f}): the company's measure ('{MEAS_SENT[(fy, q)]}') removes special items only, each a listed "
                "one-off, so the adjusted figure is the quarterly EPS signal (the 2007 reading of the ongoing figures)")
    pr = {"quarter": f"Q{q} {fy}", "fy": fy, "q": q, "published": day, "filed": filed, "release_time": when, "release": day,
          "source": acc,
          "raw": {"rev_m": rev, "rev_prior_m": revp, "usfeg_m": seg[0], "usfeg_prior_m": seg[1], "gwh": g[0], "gwh_prior": g[1],
                  "pt_m": ptv, "pt_prior_m": ptp, "ni_m": niv, "ni_prior_m": nip},
          "sales_b": round(rev / 1000, 3), "sales_pct": pct(revp, rev), "usfeg_pct": gpct(seg[1], seg[0]),
          "gwh_pct": pct(g[1], g[0]), "margin": round(m, 2), "margin_prior": round(m0, 2), "margin_bp": round((m - m0) * 100, 1),
          "eps_q": eq, "eps_q_prior": eqp,
          "eps_pct": pct(eqp, eq) if eqp > 0 else round(round((eq - eqp) / abs(eqp) * 100, 2), 1),
          "eps_basis": basis, "eps_gaap": eq if basis == "as-reported" else rep, "eps_gaap_prior": eqp if basis == "as-reported" else repp,
          "eps_op": adj, "eps_op_prior": adjp, "op_measure": opm,
          "diluted_shares_m": SH[(fy, q)][0], "next_print": NEXT[(fy, q)], "eps_note": note,
          "seg_label": "Electric Utilities and Infrastructure plus Gas Utilities and Infrastructure",
          "figures_source": fig_src + ("; the franchise segment's EBIT (the old definition) as Electric Utilities and Infrastructure plus Gas "
                                       "Utilities and Infrastructure's operating income plus total other income and expenses; Duke Energy "
                                       "Carolinas' GWh sales from the electric operating statistics' 'Total Consolidated Electric Sales' row; "
                                       "EPS from the earnings variances table")}
    if basis == "adjusted":
        pr["eps_gaap_note"] = f"reported (GAAP) EPS ${rep:.2f} vs ${repp:.2f}"
    if seg[1] < 0:
        pr["usfeg_note"] = (f"the year-ago franchise EBIT is negative (${seg[1]:,.0f}M), so its growth is measured on its absolute value "
                            "(the CAT and SPGI rule, as the EPS growth)")
    if eqp < 0:
        pr["eps_note"] += (f"; the year-ago quarter is a loss, so EPS growth is measured on its absolute value ((${eq:.2f} - ${eqp:.2f}) / "
                           f"${abs(eqp):.2f}; the CAT and SPGI rule)")
    PRINTS.append(pr)

# Q4 full years (until the 10-K): the company's adjusted EPS for the year (every special item a listed one-off)
for pr in PRINTS:
    fy, q = pr["fy"], pr["q"]
    if q != 4:
        continue
    p = REL_P[(fy, 4)]
    rv, pt, ni = ST[(fy, 4)]
    v = VAR[(fy, 4)]
    yadj, yrep = v[(fy, "Y", "Adjusted")], v[(fy, "Y", "Reported")]
    if CONS[(fy, 4)] is None:
        ue = blocks(p, 4)
        ye, yep = ue[2], ue[3]
    else:
        c0, c1 = CONS[(fy, 4)][year_title((fy, 4), fy)], CONS[(fy, 4)][year_title((fy, 4), fy - 1)]
        ye, yep = c0["oi"][0] + c0["ot"][0] + c0["oi"][1] + c0["ot"][1], c1["oi"][0] + c1["ot"][0] + c1["oi"][1] + c1["ot"][1]
        assert (c0["rev"][5], c1["rev"][5]) == (rv[0], rv[1]), fy
    g = GW[(fy, 4)]
    assert len(g) == 4, (fy, g)
    m = pt[0] / rv[0] * 100
    a = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": yadj, "eps_basis": "adjusted",
         "normalization_note": (f"FY{fy % 100:02d} adjusted EPS ${yadj:.2f} from the Q4 {fy} release ({pr['source']}; reported ${yrep:.2f}): "
                                "the company's measure removes special items only, each a listed one-off (the year notes), so the adjusted "
                                "figure is the year's EPS (the ACN rule, the series' reading of 2006-2007); the 10-K replaces the reported "
                                "figures, not this one"),
         "restates": {}, "revenue_usd_b": round(rv[0] / 1000, 3), "diluted_shares_m": SH[(fy, 4)][2], "margin": round(m, 2),
         "margin_note": f"FY{fy % 100:02d} pre-tax margin {m:.2f}%: income before income taxes ${pt[0]:,.0f}M on operating revenues "
                        f"${rv[0]:,.0f}M (the release's statement of operations, {pr['source']})",
         "sales_growth": pct(rv[1], rv[0]), "usfeg_pct": gpct(yep, ye), "usfeg_m": ye, "gwh_pct": pct(g[3], g[2]),
         "carried_note": "the tax rate for the EPS check stays the vintage's: the release prints no tax note",
         "raw": {"rev_m": [rv[1], rv[0]], "pt_m": pt[0], "usfeg_m": [yep, ye], "gwh": [g[3], g[2]]}}
    pr["fy_actual"] = a

# ── the year notes: each year's special items as its Q4 release's year table lists them (discontinued operations left out) ──────────
def year_items(p, fy):
    t = lines(p)
    s = [i for i, x in enumerate(t) if x in (f"Full-Year {fy}", f"• Full-Year {fy}")][0]
    out = {}
    for x in t[s + 1:s + 12]:
        c = [y.strip() for y in x.split("|")]
        if c[0].startswith("Full-Year") or c[0].startswith("Total") or len(c) < 3:
            break
        out[label_of(c[0].lstrip("• ").strip())] = num(c[-1])
        CHECK.setdefault(p, []).append(x)
    return out


ADJ_FY = {}
TESTS = {}
for fy in (2017, 2018, 2019, 2020):
    items = year_items(REL_P[(fy, 4)], fy)
    src = REL_ACC[(fy, 4)]
    one = {k: v for k, v in items.items() if not k.lower().startswith("discontinued")}
    v = VAR[(fy, 4)]
    yadj, yrep = v[(fy, "Y", "Adjusted")], v[(fy, "Y", "Reported")]
    cont = SEL[fy + 1 if fy < 2020 else 2020][fy]["eps"]
    ADJ_FY[fy] = yadj
    net = round(sum(one.values()), 2)
    TESTS[str(fy)] = {"items_per_share": one, "net_charges_per_share": net, "eps_continuing": cont, "eps_adjusted": yadj, "source": src,
                      "basis": "adjusted",
                      "note": (f"FY{fy}'s special items per share (the Q4 release's year table, discontinued operations left out) are "
                               + ", ".join(f"{k} {v:+.2f}" for k, v in one.items())
                               + f": each a listed one-off on the company's special-items-only measure, so the year is the company's "
                                 f"adjusted ${yadj:.2f} (GAAP continuing ${cont:.2f}; the ACN rule, as 2006-2007 were read in 2008)"
                               + (f"; read at GAAP instead, the items' net ${net:.2f} would exceed half the year's ${cont:.2f} (the AAPL "
                                  "FY2002 test), so the year would be excluded" if net > cont / 2 else ""))}
assert ADJ_FY == {2017: 4.57, 2018: 4.72, 2019: 5.06, 2020: 5.12}, ADJ_FY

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
Q4ACC = {fy: REL_ACC[(fy, 4)] for fy in (2017, 2018, 2019, 2020)}
for fy in (2017, 2018, 2019, 2020):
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
        if "eps" in d:
            if y >= 2017:      # the company's adjusted EPS from the year's Q4 release (every special item a listed one-off)
                eps[ys], eps_src[ys], eps_pub[ys] = ADJ_FY[y], Q4ACC[y], published(Q4ACC[y])[0]
            else:
                eps[ys], eps_src[ys], eps_pub[ys] = d["eps"], acc, pub_day
        if "rev_m" in d:
            rev[ys], rev_src[ys] = round(d["rev_m"] / 1000, 3), acc
        if "shares" in d:
            sh[ys], sh_src[ys], sh_pub[ys] = d["shares"], acc, pub_day
    keep = lambda dd: {k: v for k, v in dd.items() if int(k) > fy - 10}
    eps, eps_pub, rev, sh, sh_pub = keep(eps), keep(eps_pub), keep(rev), keep(sh), keep(sh_pub)
    eps_src = {k: eps_src[k] for k in eps}
    rev_src = {k: rev_src[k] for k in rev}
    sh_src = {k: sh_src[k] for k in sh}
    excluded = dict(prev["eps_excluded"]) if "2004" in eps else {}
    assert not excluded
    pt_last, rev_last = S_[fy]["pt_m"], S_[fy]["rev_m"]
    m = pt_last / rev_last * 100
    cf, ue = CF[fy], UT[fy]
    why = (f"'{Q_BIZ[fy]}' ({acc}); no sentence of the FY{fy} 10-K calls a business of Duke's cyclical (asserted); the greenhouse gas words: "
           f"'{Q_GHG[fy]}' ({acc})" + (f"; '{Q_ACP}' ({acc})" if fy == 2020 else ""))
    norm_note = ("EPS: diluted EPS from continuing operations " + ("attributable" if fy < 2019 else "attributable (available, after the "
                 "preferred dividends, from 2019)") + " to Duke's common stockholders, each year from "
                 "the latest filing that reports it, GAAP to 2016 and the company's ongoing figures for 2006 and 2007 as decided in 2008 (x3 from "
                 "the 2012 reverse split); from 2017 each year is the company's adjusted EPS from its Q4 release (FY17 $4.57"
                 + "".join(f", FY{y % 100} ${ADJ_FY[y]:.2f}" for y in range(2018, fy + 1))
                 + "), as the measure removes special items only and every special item of the year is a listed one-off (the ACN rule, "
                 "the 2008 reading of 2006-2007); the 10-K's GAAP continuing figures (FY17 $4.37"
                 + "".join(f", FY{y % 100} ${SEL[fy][y]['eps']:.2f}" for y in range(2018, fy + 1) if y in SEL[fy])
                 + ") shown here only")
    if fy == 2020:
        norm_note += ("; the FY2020 10-K has no selected financial data ('This is not applicable for any of the Duke Energy Registrants.'), so "
                      "2018-2020 come from its statement of operations and the years before are carried; from 2020 the company's EPS is basic "
                      "(basic and diluted equal for 2018-2020 in the statement)")
    themes = {"CLOUD": (f"the FY{fy} 10-K does not contain the word 'cloud' (asserted)" if fy == 2017 else
                        f"the FY{fy} 10-K's one cloud sentence is Duke's own information technology ('{Q_CLOUD[fy]}'): a service it buys, not "
                        "a business the theme displaces"),
              "ECOMMERCE": f"the FY{fy} 10-K does not contain 'e-commerce', 'ecommerce' or 'online retail' (asserted)",
              "STREAMING": f"the FY{fy} 10-K does not contain the word 'streaming' (asserted)",
              "ENERGY_TRANSITION": (f"Duke holds no oil, gas or coal reserves and no refinery (the FY{fy} 10-K names no proved, natural gas or "
                                    "oil reserves of its own and no refining, asserted"
                                    + (f"; its one 'coal reserves' sentence is the domestic market's: '{Q_COALRES}'" if fy == 2020 else "")
                                    + f"): its fuel is bought ('{Q_COAL[fy]}'), so the theme's stranded reserves and refining do not describe "
                                    "it (the ETR, EIX and PCG reading); its coal-fired fleet's exposure to greenhouse gas rules stays in the 'why'"),
              "EV": ((f"the FY{fy} 10-K's electric vehicle words are Duke's own utility programs ('{Q_EV[fy]}'): electric vehicles are "
                      "load an electric utility serves, not a business the theme displaces (the AEP, D and PCG reading)") if fy in Q_EV else
                     f"the FY{fy} 10-K does not contain 'electric vehicle' (asserted)"),
              "CRYPTO": f"the FY{fy} 10-K contains no crypto, bitcoin, blockchain or digital currency words (asserted), and the theme's scope names no utility"}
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
         "prev_fy_usfeg_m": ue["ebit"][fy], "prev_fy_usfeg_pct": gpct(ue["ebit"][fy - 1], ue["ebit"][fy]),
         "prev_fy_gwh_pct": pct(ue["gwh"][fy - 1], ue["gwh"][fy]),
         "seg_label": ue["parts"],
         "dividend_annual": S_[fy]["div"],
         "dividend_note": f"FY{fy % 100:02d} dividends declared per share ${S_[fy]['div']:.2f} ({'Item 6' if fy < 2020 else 'the EPS note'} of {acc})",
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

# ── guides: every range on the special-items-only measure ────────────────────────────────────────────────────────────────────────
Q_G = {
    (2018, "a"): quote(REL_P[(2017, 4)], "The company has set its 2018 adjusted diluted EPS guidance range of $4.55 to $4.85"),
    (2018, "b"): quote(REL_P[(2018, 3)], "Based upon the results through the third quarter, the company is narrowing its 2018 adjusted diluted earnings guidance range to $4.65 to $4.85 per share."),
    (2019, "a"): quote(REL_P[(2018, 4)], "The company has set its 2019 adjusted EPS guidance range of $4.80 to $5.20"),
    (2019, "b"): quote(REL_P[(2019, 3)], "Based upon the results through the third quarter, the company is raising the midpoint of and narrowing its 2019 adjusted diluted earnings guidance range to $4.95 to $5.15 per share."),
    (2020, "a"): quote(REL_P[(2019, 4)], "Established 2020 adjusted EPS target of $5.25 and guidance range of $5.05 to $5.45"),
    (2020, "b"): quote(REL_P[(2020, 2)], "Company reaffirms 2020 adjusted EPS guidance range of $5.05 to $5.45"),
    (2020, "c"): quote(P_ACP, "the Company’s results for 2020 are trending to the low end of the EPS guidance range of $5.05 to $5.45 for 2020"),
    (2020, "d"): quote(REL_P[(2020, 3)], "Company narrows 2020 adjusted EPS guidance range to $5.05 to $5.20"),
    (2021, "a"): quote(P_GIC, "On January 28, 2021, Duke Energy also announced its 2021 adjusted earnings per share (EPS) guidance range of $5.00 to $5.30."),
    (2021, "b"): quote(REL_P[(2021, 3)], "Company narrows 2021 adjusted EPS guidance range to $5.15 to $5.30 and reaffirms long-term adjusted EPS growth rate of 5% to 7% through 2025"),
}
Q_LOWER = quote(REL_P[(2020, 2)], "deliver in the lower half of our original 2020 EPS guidance range of $5.05 to $5.45")
Q_NOT_SI = {k: quote(REL_P[k], "management is unable to project all special items for future periods") for k in ((2017, 4), (2018, 4), (2019, 4), (2020, 4))}
BASIS_SI = "adjusted diluted EPS (special items excluded)"
BASIS_SI_B = "adjusted EPS, basic from 2020 (special items excluded)"


def mnote(k, doc):
    return (f"{doc}'s measure is '{MEAS_SENT[k]}': it removes special items only, each a listed one-off in the reconciliations of the year, "
            "so the range is usable (the ACN rule; the 2017 reading carried)")


GUIDE_LIST = [
    (2018, (2017, 4), 4.55, 4.85, Q_G[(2018, "a")], BASIS_SI, mnote((2017, 4), "the Q4 2017 release") + f"; its guidance note: '{Q_NOT_SI[(2017, 4)]}'", None, None),
    (2018, (2018, 3), 4.65, 4.85, Q_G[(2018, "b")], BASIS_SI, mnote((2018, 3), "the Q3 2018 release"), None, None),
    (2019, (2018, 4), 4.80, 5.20, Q_G[(2019, "a")], BASIS_SI, mnote((2018, 4), "the Q4 2018 release") + f"; its guidance note: '{Q_NOT_SI[(2018, 4)]}'", None, None),
    (2019, (2019, 3), 4.95, 5.15, Q_G[(2019, "b")], BASIS_SI, mnote((2019, 3), "the Q3 2019 release"), None, None),
    (2020, (2019, 4), 5.05, 5.45, Q_G[(2020, "a")], BASIS_SI_B, mnote((2019, 4), "the Q4 2019 release") + f"; '{Q_BASIC}'", None,
     "the $5.25 target is the range's midpoint"),
    (2020, (2020, 2), 5.05, 5.45, Q_G[(2020, "b")], BASIS_SI_B, mnote((2020, 2), "the Q2 2020 release"), None,
     f"'{Q_LOWER}' is words: the range stands"),
    (2020, "acp", 5.05, 5.45, Q_G[(2020, "c")], BASIS_SI_B,
     "the 8-K's charges for the ACP cancellation 'will be treated as special items' (" + quote(P_ACP, "These charges will be treated as special items and excluded from Duke Energy’s adjusted earnings per share (“EPS”) results.") + "): the range is on the same special-items-only measure", None,
     "'trending to the low end' is words: the range stands"),
    (2020, (2020, 3), 5.05, 5.20, Q_G[(2020, "d")], BASIS_SI_B, mnote((2020, 3), "the Q3 2020 release"), None, None),
    (2021, "gic", 5.00, 5.30, Q_G[(2021, "a")], BASIS_SI_B,
     "the 8-K's exhibits define the range's measure: '" + quote(P_GIC2, "basic EPS available to Duke Energy Corporation common stockholders, adjusted for the per share impact of special items") + "', special items only (the ACN rule; the 2017 reading carried)", None, None),
    (2021, (2021, 3), 5.15, 5.30, Q_G[(2021, "b")], BASIS_SI_B, mnote((2021, 3), "the Q3 2021 release"), None, None),
]
GUIDES = []
for fy, k, lo, hi, q_, basis, mk, _x, words in GUIDE_LIST:
    if k == "acp":
        acc, doc = ACP_ACC, "the 8-K of 2020-07-06"
    elif k == "gic":
        acc, doc = GIC_ACC, "the 8-K of 2021-01-28"
    else:
        acc, doc = REL_ACC[k], f"the Q{k[1]} {k[0]} release"
    g = {"fy": fy, "published": published(acc)[0], "source": acc, "doc": doc, "eps_lo": lo, "eps_hi": hi, "display": f"'{q_}'",
         "basis": basis, "measure_note": mk}
    if fy >= 2020:
        g["eps_kind"] = "adjusted EPS (basic)"
    if words:
        g["words"] = words
    GUIDES.append(g)
GUIDES.sort(key=lambda g: (g["published"], FILINGS[g["source"]][1]))      # the builder reads a year's latest guide by list order

# ── dividends: the Q3 10-Qs, the first filings that state each new rate ──────────────────────────────────────────────────────────
DIVIDENDS = []
for k, acc in TENQ_DIV.items():
    p = P_Q[k]
    d = row(p, "Dividends declared per common share", 0, 4)
    DIVIDENDS.append({"published": published(acc)[0], "source": acc, "quarterly": d[0],
                      "note": (f"the Q3 {k[0]} 10-Q's dividends declared per common share for the quarter ${d[0]:.4g} (${d[1]:.4g} a year "
                               f"earlier; {acc}), the first filing that states the rate: ${d[0] * 4:.2f} a year")})
assert [d["quarterly"] for d in DIVIDENDS] == [0.9275, 0.945, 0.965, 0.985], [d["quarterly"] for d in DIVIDENDS]

# ── the 8-Ks and the 10-K/A read that add no fact ────────────────────────────────────────────────────────────────────────────────
NO_CHANGE = [
    ("0001104659-18-010550", "an equity distribution agreement (Item 1.01): financing, no figure"),
    ("0001326160-18-000036", "the FY2017 10-K/A, 'solely to revise two typographical errors' in the auditor's report dates: no figure, no vintage"),
    ("0001104659-18-011899", "the NCUC order on Duke Energy Progress's rate case (Item 8.01): regulatory text, the releases state the effects"),
    ("0001104659-18-014299", "Duke Energy Carolinas' partial rate case settlement (Item 8.01): regulatory text"),
    ("0001104659-18-016290", "forward sale agreements for common stock (Items 1.01, 8.01): financing, the shares in the counts as issued"),
    ("0001326160-18-000094", "the Fourth Quarter 2017 Statistical Supplement (Item 2.02): supplemental detail, no print"),
    ("0001326160-18-000154", "a grid rider stipulation in Duke Energy Carolinas' rate case (Item 8.01): regulatory text"),
    ("0001104659-18-041915", "the NCUC order on Duke Energy Carolinas' partial settlement (Item 8.01): regulatory text"),
    ("0001326160-18-000160", "Duke Energy Indiana's tax act testimony (Item 8.01): regulatory text"),
    ("0001104659-18-044970", "Duke Energy Carolinas' updated revenue requirement (Item 8.01): regulatory text"),
    ("0001104659-18-057146", "a securities issuance (Item 8.01): financing"),
    ("0001104659-19-013779", "a securities issuance (Item 8.01): financing"),
    ("0001104659-19-016553", "a credit agreement amendment (Item 1.01): financing"),
    ("0001104659-19-018587", "the Series A preferred stock designated and issued (Items 3.03, 5.03, 8.01): preferred dividends reach EPS as published"),
    ("0001326160-19-000105", "the coal ash closure determination of the North Carolina Department of Environmental Quality (Item 8.01): regulatory text"),
    ("0001104659-19-029970", "a term credit agreement (Item 1.01): financing"),
    ("0001104659-19-034442", "a securities issuance (Item 8.01): financing"),
    ("0001104659-19-038988", "Duke Energy Indiana's rate case filing (Item 8.01): regulatory text"),
    ("0001410578-19-001201", "the Series B preferred stock designated and issued (Items 3.03, 5.03, 8.01): preferred dividends reach EPS as published"),
    ("0001410578-19-001467", "Duke Energy Carolinas' rate case filing (Item 8.01): regulatory text"),
    ("0001326160-19-000220", "Duke Energy Progress's rate case filing (Item 8.01): regulatory text"),
    ("0001104659-19-061716", "an equity distribution agreement (Item 1.01): financing"),
    ("0001104659-19-066252", "a forward sale agreement for common stock (Items 1.01, 8.01): financing"),
    ("0001104659-20-000105", "the North Carolina coal ash settlement agreement (Item 1.01): regulatory text, the releases state the effects"),
    ("0001104659-20-034153", "a COVID-19 motion in Duke Energy Carolinas' rate case (Item 8.01): regulatory text"),
    ("0001104659-20-034834", "a credit agreement amendment (Item 1.01): financing"),
    ("0001104659-20-035742", "a 364-day term loan (Items 1.01, 8.01): financing"),
    ("0001326160-20-000105", "Duke Energy Carolinas' partial rate case settlement (Item 8.01): regulatory text"),
    ("0001104659-20-039243", "the COVID-19 operations update (Item 7.01): no number, only the date of the first-quarter results announcement"),
    ("0001104659-20-058885", "the SEC order's filing relief for the Q1 2020 10-Q (Items 7.01, 8.01): no number"),
    ("0001104659-20-062141", "a securities issuance (Item 8.01): financing"),
    ("0001104659-20-069021", "Duke Energy Progress's partial rate case settlement (Item 8.01): regulatory text"),
    ("0001326160-20-000184", "Duke Energy Indiana's rate case order (Item 8.01): regulatory text"),
    ("0001104659-20-088752", "the second partial rate case settlements in North Carolina (Item 8.01): regulatory text"),
    ("0001104659-20-103257", "the September 2020 investor presentation (Item 7.01): the 2020 range already in force, track-record slides, no new number"),
    ("0001104659-20-104300", "a securities issuance (Item 8.01): financing"),
    ("0001326160-20-000229", "the North Carolina Supreme Court's coal ash opinion (Item 7.01): regulatory text"),
    ("0001104659-21-004438", "Duke Energy Florida's rate settlement (Item 8.01): regulatory text"),
    ("0001326160-21-000004", "the North Carolina coal ash settlement (Items 1.01, 2.06): the charges are special items in the releases"),
    ("0001104659-21-045429", "the NCUC order approving Duke Energy Carolinas' settlements (Item 7.01): regulatory text"),
    ("0001104659-21-051629", "the NCUC order approving Duke Energy Progress's settlements (Item 7.01): regulatory text"),
    ("0001104659-21-069434", "the response to an investor's announcement (Item 7.01): no number"),
    ("0001104659-21-079172", "a securities issuance (Item 8.01): financing"),
    ("0001104659-21-080192", "the June 2021 investor presentation (Item 7.01): the 2021 range already in force, no new number"),
    ("0001326160-21-000206", "the response to an investor's announcement (Item 7.01): no number"),
    ("0001104659-21-109171", "FERC's approval of the GIC investment (Item 7.01): regulatory text"),
    ("0001104659-21-113669", "the GIC investment's first closing (Items 1.01, 2.01, 7.01): GIC's interest in Duke Energy Indiana a noncontrolling interest, in the figures as published"),
    ("0001104659-21-120046", "a securities issuance (Item 8.01): financing"),
    ("0001104659-21-125748", "North Carolina's energy legislation signed (Item 7.01): regulatory text"),
    ("0001104659-21-131412", "the South Carolina coal ash appeal decisions (Items 2.06, 7.01): the charges are special items in the releases"),
    ("0001104659-21-138544", "a cooperation agreement with an investor (Items 1.01, 5.02, 8.01): no number")]
for a, _t in NO_CHANGE:
    assert a in FILINGS and START <= FILINGS[a][0] <= CUT, a
Q_10KA = quote(path("0001326160-18-000036", "10-K_A__*.rows.txt"), "solely to revise two typographical errors")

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


PRINTS, VINTAGES, GUIDES, DIVIDENDS, TESTS = map(remap, (PRINTS, VINTAGES, GUIDES, DIVIDENDS, TESTS))

f = json.loads(json.dumps(old))
f["sources"] = {**old["sources"], **SOURCES}
f["history_vintages"] += VINTAGES
f["prints"] += PRINTS
f["guides"] += GUIDES
f["dividends"] += DIVIDENDS
f["one_off_tests"].update(TESTS)
f["no_change_8k"] = old["no_change_8k"] + [{"published": published(a)[0], "accession": a, "note": t} for a, t in NO_CHANGE]
for k, v in old.items():                     # every earlier fact unchanged
    if isinstance(v, list):
        assert f[k][:len(v)] == v, k
    elif isinstance(v, dict) and k not in ("sources", "one_off_tests"):
        assert f[k] == v, k
assert all(f["sources"][s] == old["sources"][s] for s in old["sources"])
assert all(f["one_off_tests"][s] == old["one_off_tests"][s] for s in old["one_off_tests"])
f["_doc"] = old["_doc"] + (" The 2018-2021 facts were appended by retro/generators/duk/gen_duk_1821.py (every earlier fact asserted unchanged; "
                           "retro/README.md, 'DUK 2018-2021'): from 2017 a year's EPS is the company's adjusted figure from its Q4 release "
                           "(eps_sources the release), a print with op_measure 'special items' carries adjusted EPS, a guide's 'eps_kind' names "
                           "its EPS (basic from 2020), a print's 'usfeg_note' marks a negative year-ago franchise EBIT.")
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][2:])))
out = A.out or os.path.join(REPO, "retro", "facts", "DUK.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_duk_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, {len(SOURCES)} sources; "
      f"checklist {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
for p in PRINTS:
    print(p["quarter"], p["published"], p["release_time"], p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["sales_pct"], p["usfeg_pct"],
          p["raw"]["usfeg_m"], p["raw"]["usfeg_prior_m"], p["gwh_pct"], p["margin_bp"], p["diluted_shares_m"],
          p.get("fy_actual", {}).get("eps_normalized"))
for v in VINTAGES:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_usfeg_pct"], v["prev_fy_gwh_pct"], v["prev_fy_margin"], v["dividend_annual"])
for k, t in TESTS.items():
    print(k, t["net_charges_per_share"], t["eps_continuing"], t["eps_adjusted"], t["items_per_share"])
for g in GUIDES:
    print(g["fy"], g["published"], g["doc"], g["eps_lo"], g["eps_hi"])
