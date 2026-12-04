#!/usr/bin/env python3
"""Extend retro/facts/ETR.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is unchanged.

The discipline of the 2008-2017 sheet (gen_etr.py, gen_etr_1013.py, gen_etr_1417.py; retro/README.md, "ETR", "ETR 2010-2013", "ETR 2014-2017",
"ETR 2018-2021"): every raw figure from its own row by label, every growth rate, margin and margin change computed, every quoted sentence
asserted present in its own filing, and a verbatim checklist written. Run (the downloads, CIK 65984):

    python3 retro/tools/edgar.py index 65984 <dir>
    python3 retro/tools/edgar.py fetch 65984 <dir> --from 2018-01-01 --to 2021-12-31 --forms 10-K 10-K/A 8-K 8-K/A
    for m in 2018-11 2019-11 2020-11 2021-11; do python3 retro/tools/edgar.py fetch 65984 <dir> --from $m-01 --to $m-30 --forms 10-Q; done
    python3 -I retro/generators/etr/gen_etr_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/ETR.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_etr_1821.json

--facts-in is the 2008-2017 sheet (default: retro/facts/ETR.json, which must then hold no fact published in 2018 or later; the generator
refuses a sheet that already holds one). What it appends: four history vintages (the FY2017-FY2020 10-Ks, each the ten fiscal years to the
latest one; a year a new 10-K no longer reports is carried from the FY2016 vintage, as published there); the sixteen earnings releases of
Q4 2017 to Q3 2021 (each a print, the Q4 ones with their full year until the 10-K); every EPS guide of the range with its basis (from the
Q4 2018 release every guide is the company's adjusted EPS, which leaves out the whole Entergy Wholesale Commodities business, so each is
display only: 'unused'); the $0.91, $0.93, $0.95 and $1.01 dividends; the 2017 and 2018 tax-item tests and the 2019 and 2020 one-off tests;
and, for every vintage, the reading of each live theme on the 10-K's own words. Extending it (2022 on): a gen_etr_2226.py that reads this
sheet, asserts every fact to 2021 unchanged and appends (the same pattern).
"""
import argparse
import copy
import datetime as dt
import glob
import html
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/etr -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, eightk/); keep it outside the repo")
_ap.add_argument("--facts-in", help="the 2008-2017 fact sheet to extend (default retro/facts/ETR.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/ETR.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_etr_1821.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
START, CUT = "2018-01-01", "2021-12-31"
CIK = 65984
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")            # the trading calendar
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}
FACTS_IN = A.facts_in or os.path.join(REPO, "retro", "facts", "ETR.json")
old = json.load(open(FACTS_IN, encoding="utf-8"))
OLD_TEXT = json.dumps(old, sort_keys=True)


def _dates(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "published":
                yield v
            else:
                yield from _dates(v)
    elif isinstance(o, list):
        for v in o:
            yield from _dates(v)


assert max(_dates(old)) < START, "the input sheet already holds a fact published in 2018 or later"
f = copy.deepcopy(old)
SOURCES = f["sources"]
NEXT_ID = max(int(k[2:]) for k in SOURCES) + 1          # ET101 on (ET1-ET100 in the 2008-2017 sheet)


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


def sent(p, start):
    """The sentence of the filing that begins with `start` (a decimal point does not end it), quoted."""
    t = norm(" ".join(lines(p)))
    if start.endswith("."):                  # a whole sentence given
        return quote(p, start)
    m = re.search(re.escape(start) + r"(?:[^.]|\.(?=\d))*\.", t)
    assert m, (p, start)
    return quote(p, m.group(0))


def absent(p, word):
    assert word.lower() not in " ".join(lines(p)).lower(), (p, word)
    return word


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "").strip()
    if c in ("--", "—", "-", "", "- -", "–"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()").strip())
    return -v if neg else v


def find(p, exact, start=0, nth=0):
    return [i for i, x in enumerate(lines(p)) if i >= start and x == exact][nth]


def row(p, labels, start=0, cols=None, stop=None):
    """The first row from line `start` whose first cell is one of `labels` (exact), as numbers; the row goes on the checklist."""
    labels = [labels] if isinstance(labels, str) else labels
    for x in lines(p)[start:stop]:
        cells = [c.strip() for c in x.split("|")]
        if cells[0] in labels and len(cells) > 1:
            vals = [num(c) for c in cells[1:] if c.strip() and not re.fullmatch(r"\([a-z]{1,2}\)", c.strip())]   # letter footnotes (a)-(zz) only: '(2)' is a figure
            assert cols is None or len(vals) == cols, (p, labels, vals)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, labels))


def published(acc):
    """The acceptance-time rule (edgar.py 'when'): accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert START <= r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


def url(acc, p):
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{doc}"


def source(acc, p, title, supports):
    global NEXT_ID
    sid = f"ET{NEXT_ID}"
    NEXT_ID += 1
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}
    return sid


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
pct2 = lambda a, b: round((b / a - 1) * 100, 2)
# EPS growth on a year-ago loss is measured on its absolute value (the CAT rule; the Q4 2019 print's year-ago quarter is $(0.36))
eps_growth = lambda a, b: pct(a, b) if a > 0 else round(round((b - a) / abs(a) * 100, 2), 1)
COMPANY = "Entergy Corporation"


# ── the 10-Ks: Item 6's five-year comparison, the three-year consolidated statements, the segment revenues ────────────────────────────
TENK = {2017: "0000065984-18-000072", 2018: "0000065984-19-000082", 2019: "0000065984-20-000069", 2020: "0000065984-21-000096"}
TK, TENK_ID = {}, {}
for fy, acc in TENK.items():
    p = path(acc, "10-K__etr-*.rows.txt")
    TENK_ID[fy] = source(acc, p, f"Entergy Corporation FY{fy} Form 10-K",
                         f"FY{fy} annual report (combined filing with the System's utility operating companies): Entergy Corporation's "
                         f"selected financial data, consolidated statements of income (of operations) and cash flows, segment "
                         f"information, Items 1, 1A and 5")
    TK[fy] = p


def selected(fy):
    """Entergy Corporation's five-year comparison: {year: {rev_k, eps, gwh}} (the GWh row is the second 'Total retail' row, 'Total billed
    retail' from the FY2019 10-K)."""
    p = TK[fy]
    s = next(i for i in range(len(lines(p)) - 2) if lines(p)[i] == "ENTERGY CORPORATION AND SUBSIDIARIES"
             and lines(p)[i + 1] == "SELECTED FINANCIAL DATA - FIVE-YEAR COMPARISON")
    yrs = [int(re.match(r"\d{4}", c.strip()).group()) for c in lines(p)[s + 2].split("|")]
    assert yrs == list(range(fy, fy - 5, -1)), (p, yrs)
    CHECK.setdefault(p, []).append(lines(p)[s + 2])
    rev = row(p, "Operating revenues", s, 5)
    dil = row(p, "Diluted", s, 5)
    end = next(i for i in range(s, len(lines(p))) if "PUBLIC ACCOUNTING FIRM" in lines(p)[i])
    rt = [i for i in range(s, end) if lines(p)[i].startswith(("Total retail |", "Total billed retail |"))]
    assert len(rt) == 2, (fy, rt)
    gwh = row(p, ["Total retail", "Total billed retail"], rt[1], 5)    # the first row is dollars, the second GWh
    div = row(p, "Dividends declared per share", s, 5)
    return {y: {"rev_k": rev[k], "eps": dil[k], "gwh": gwh[k], "div": div[k]} for k, y in enumerate(yrs)}


def statements(fy):
    """Entergy Corporation's consolidated statements of operations (income statements from the FY2019 10-K): {year: {rev_k, opinc_k,
    pretax_k, tax_k, shares_dil}}."""
    p = TK[fy]
    yrs = [fy, fy - 1, fy - 2]
    s = next(i for i in range(len(lines(p)) - 3) if lines(p)[i] == "ENTERGY CORPORATION AND SUBSIDIARIES"
             and lines(p)[i + 1] in ("CONSOLIDATED STATEMENTS OF INCOME", "CONSOLIDATED INCOME STATEMENTS",
                                     "CONSOLIDATED STATEMENTS OF OPERATIONS"))
    hdr = next(i for i in range(s, s + 6) if lines(p)[i].replace(" ", "") == f"{fy}|{fy - 1}|{fy - 2}")
    CHECK.setdefault(p, []).append(lines(p)[hdr])
    rev = row(p, "TOTAL", hdr, 3)
    opi = row(p, ["OPERATING INCOME", "OPERATING INCOME (LOSS)"], s, 3)
    pti = row(p, ["INCOME BEFORE INCOME TAXES", "INCOME (LOSS) BEFORE INCOME TAXES"], s, 3)
    tax = row(p, ["Income taxes", "Income taxes (benefit)"], s, 3)
    sh = row(p, "Diluted average number of common shares outstanding", s, 3)
    return {y: {"rev_k": rev[k], "opinc_k": opi[k], "pretax_k": pti[k], "tax_k": tax[k], "shares_dil": sh[k]} for k, y in enumerate(yrs)}


def en_price(fy):
    """The merchant nuclear fleet's average revenue per MWh as the 10-K's MD&A prints it under 'Entergy Wholesale Commodities Nuclear
    Fleet', {year: $}, with the row's own label: 'Average energy and capacity revenue per MWh' in the FY2017 10-K; from the FY2018 10-K
    the table prints the energy price and the capacity price apart, so the vintage reads 'Average energy price ($/MWh)' (a vintage's
    price is display only: the frozen signal reads the releases' energy/capacity revenue per MWh)."""
    p = TK[fy]
    L = lines(p)
    i0 = [i for i, x in enumerate(L) if x == "Entergy Wholesale Commodities Nuclear Fleet"][0]
    i = next(k for k in range(i0, i0 + 12) if "revenue per MWh |" in L[k] or "price per MWh |" in L[k]
             or L[k].startswith("Average energy price ($/MWh) |"))     # from the FY2018 10-K the energy price alone (display only)
    hdr = next(L[k] for k in range(i - 1, i - 12, -1) if re.fullmatch(r"\d{4} \| \d{4}", L[k]))
    yrs = [int(c) for c in hdr.split(" | ")]
    lab = L[i].split(" |")[0]
    vals = row(p, lab, i, 2)
    CHECK.setdefault(p, []).append(hdr)
    return dict(zip(yrs, vals)), lab


def segments(fy):
    """Operating revenues by segment {year: (utility, merchant, consolidated)}: the business segment note (Utility, Entergy Wholesale
    Commodities, All Other, Eliminations, Consolidated)."""
    p = TK[fy]
    L = lines(p)
    out = {}
    for y in (fy, fy - 1):
        k = next(i for i, x in enumerate(L) if x.replace(" ", "").replace("*", "") ==
                 f"{y}|Utility|EntergyWholesaleCommodities|AllOther|Eliminations|Consolidated")
        CHECK.setdefault(p, []).append(L[k])
        u, e, a, el, c = row(p, "Operating revenues", k, 5)
        assert round(u + e + a + el, 0) == round(c, 0), (fy, y)
        out[y] = (u, e, c)
    return out, ("Utility", "Entergy Wholesale Commodities")


def cashflow(fy):
    p = TK[fy]
    s = next(i for i in range(len(lines(p)) - 2) if lines(p)[i] == "ENTERGY CORPORATION AND SUBSIDIARIES"
             and lines(p)[i + 1].upper().startswith("CONSOLIDATED STATEMENTS OF CASH FLOWS"))
    ocf = row(p, "Net cash flow provided by operating activities", s, 3)[0]
    capex = row(p, "Construction/capital expenditures", s, 3)[0]
    afudc = row(p, "Allowance for equity funds used during construction", s + 20, 3)[0]
    fuel = row(p, "Nuclear fuel purchases", s, 3)[0]
    e = next(i for i in range(s, s + 140) if lines(p)[i].startswith("Cash and cash equivalents at end of period"))
    buy = row(p, "Repurchase of common stock", s, 3)[0] if any(x.startswith("Repurchase of common stock |") for x in lines(p)[s:e]) else 0.0
    j = next(i for i in range(s, e) if lines(p)[i] == "Proceeds from the issuance of:")
    jj = [i for i in range(j, j + 10) if lines(p)[i].startswith("Common stock |")]
    issue = row(p, "Common stock", jj[0], 3)[0] if jj else 0.0     # the forward sale settlements (2018-2019) and the 2021 issues
    k = next(i for i in range(s, s + 120) if lines(p)[i] == "Dividends paid:")
    div = row(p, "Common stock", k, 3)[0]
    cash = row(p, "Cash and cash equivalents at end of period", s, 3)[0]
    return {"ocf": ocf, "capex": capex, "afudc": afudc, "fuel": fuel, "buy": buy, "issue": issue, "div": div, "cash": cash}


SEL = {fy: selected(fy) for fy in TENK}
STM = {fy: statements(fy) for fy in TENK}
PRICE = {fy: en_price(fy) for fy in TENK}
SEG = {fy: segments(fy) for fy in TENK}
CF = {fy: cashflow(fy) for fy in TENK}
if os.environ.get("ETR_DEBUG"):
    for fy in TENK:
        print("SEL", fy, SEL[fy]); print("STM", fy, STM[fy]); print("PRICE", fy, PRICE[fy]); print("SEG", fy, SEG[fy]); print("CF", fy, CF[fy])


# ── the earnings releases ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
def last(vals):
    return vals[-1]


def stmt(p, period):
    """The consolidated column (the last) of the release's 'Consolidating Income Statement' for `period`: revenue, operating income,
    pre-tax income, income taxes (thousands), diluted EPS, diluted shares, and each business's diluted EPS under the column header."""
    L = lines(p)
    i = next(k for k in range(len(L) - 1) if L[k] == "Consolidating Income Statement" and L[k + 1] == period)
    CHECK.setdefault(p, []).append(period)
    j = next(k for k in range(i + 2, len(L)) if L[k].startswith(("Consolidating Income Statement", "Consolidating Balance Sheet",
                                                                   "Entergy Corporation", "*Totals may not foot")))
    blk = L[i:j]
    hdr = next(x for x in blk if x.startswith("Utility |"))
    names = [c.strip() for c in hdr.split("|")]
    assert names[-1] == "Consolidated" and len(names) == 4, (p, period, names)
    CHECK.setdefault(p, []).append(hdr)
    rev = last(row(p, "Total", i, stop=j))
    opi = last(row(p, ["OPERATING INCOME", "OPERATING INCOME (LOSS)"], i, stop=j))
    pti = last(row(p, ["BEFORE INCOME TAXES", "INCOME BEFORE INCOME TAXES", "INCOME (LOSS) BEFORE INCOME TAXES"], i, stop=j))
    tax = last(row(p, ["Income taxes", "Income taxes (benefit)"], i, stop=j))
    dil = [x for x in blk if x.startswith("DILUTED |")]
    per = [num(c) for c in dil[0].split("|")[1:]]
    assert len(per) == 4, (p, period, dil[0])
    sh = [num(x.split("|")[1]) for x in dil if len(x.split("|")) == 2]
    assert len(sh) == 1, (p, period, dil)
    CHECK.setdefault(p, []).extend([dil[0], [x for x in dil if len(x.split("|")) == 2][0]])
    biz = dict(zip(names[:3], per[:3]))
    assert abs(sum(per[:3]) - per[3]) < 0.025, (p, period, per)
    return {"rev_k": rev, "opinc_k": opi, "pretax_k": pti, "tax_k": tax, "eps_cont": per[3], "shares": sh[0], "biz": biz}


SECTIONS = ("Utility", "Parent & Other", "EWC")
EWC_TOTAL = "EWC earnings (the whole business, excluded from adjusted earnings)"


def special_items(p):
    """Appendix A-3's per-share block: 'Special Items by Driver' to the Q4 2018 release (the reconciliation to operational earnings),
    'Adjustments by Driver' from the Q1 2019 release (the reconciliation to adjusted earnings, which leaves out the whole EWC business:
    its block prints only 'Total EWC', read as EWC_TOTAL). Returns (layout, [(section: name, [quarter, year-ago quarter, change(, year to
    date, year-ago year to date, change)])])."""
    L = lines(p)
    i = [k for k, x in enumerate(L) if re.match(r"Appendix A-3: (Special Items|Adjustments) by Driver \(shown as positive", x)][0]
    layout = "adjusted" if "Adjustments by Driver" in L[i] else "operational"
    hdr = next(k for k in range(i, i + 10) if re.match(r"20\d\d \| 20\d\d \| Change", L[k]))
    ncol = len(L[hdr].split("|"))
    CHECK.setdefault(p, []).extend([L[i], L[hdr]])
    s = next(k for k in range(i, i + 60) if L[k].startswith("(After-tax, per share in $)"))
    end = next(k for k in range(s + 1, len(L)) if L[k].startswith(("Calculations may differ", "Appendix A-4", "(b)", "(c)")))
    out, sec = [], None
    for k in range(s + 1, end):
        x = L[k]
        if "|" not in x:
            assert x in SECTIONS, (p, x)
            sec = x
            continue
        c = [y.strip() for y in x.split("|")]
        v = [num(y) for y in c[1:]]
        assert len(v) == ncol, (p, x)
        name = re.sub(r"\s*\([a-z]{1,2}\)$", "", c[0])
        if name == "Total EWC" and layout == "adjusted":
            name = EWC_TOTAL
        elif name.startswith("Total"):
            continue
        assert sec, (p, x)
        if any(v):
            out.append((f"{sec}: {name}", v))
            CHECK.setdefault(p, []).append(x)
    return layout, out


# every special item of 2016-2018 is a one-off (the 2014-2017 readings: the costs of the decisions to close or sell the merchant nuclear
# plants, impairments, a sale's gain or tax effect, earlier years' litigation awards; and the 2017 tax reform's remeasurement, a one-off
# like every ticker's); from the Q1 2019 release the adjustments leave out the whole EWC business, its own results, which recur while it
# operates (the 2004 Entergy-Koch Trading and Gulf South and the 2006 ENOI reading: retro/README.md, "ETR", "ETR 2018-2021")
RECURRING = {EWC_TOTAL: "the Entergy Wholesale Commodities business's own results (its revenues, operating costs, decommissioning and "
                        "trust earnings as well as its impairments), which the adjusted measure leaves out in full as the company exits "
                        "the business: a business's recurring results (the 2004 Entergy-Koch Trading and Gulf South and the 2006 ENOI "
                        "reading)"}
ONE_OFF_WHY = {
    "Tax reform": "the 2017 tax reform's remeasurement of deferred taxes and its later reversal (a one-off)",
    "Items associated with the strategic decision to exit the EWC business": "the impairments and costs that follow the decision to exit the "
                                                                             "merchant nuclear business (a listed decision's exit costs)",
    "Items associated with decisions to close or sell EWC nuclear plants": "the impairments and costs that follow the decisions to close or "
                                                                           "sell the merchant nuclear plants",
    "EWC Nuclear plant impairments and costs associated with decisions to close or sell plants":
        "the merchant nuclear plants' impairments and the costs of the decisions to close or sell them",
    "DOE litigation awards": "the DOE spent fuel litigation awards for earlier years' costs",
    "Gain on the sale of FitzPatrick": "the gain on the sale of FitzPatrick (a sale)",
    "Income tax benefit resulting from FitzPatrick transaction": "the income tax benefit of the FitzPatrick sale (a sale)",
    "Customer sharing associated with internal restructuring": "the customer sharing of the internal restructuring's tax benefit (a one-off)",
    "Income tax benefit from 2012 / 2013 IRS settlement": "an IRS audit settlement of earlier years (a one-off)",
    "2012 / 2013 IRS settlement": "an IRS audit settlement of earlier years (a one-off)",
    "Income tax benefit from internal restructuring": "the tax benefit of an internal restructuring (a one-off)",
    "Reversal of income tax valuation allowance": "the reversal of a tax valuation allowance (a one-off)",
    "Income tax item related to a valuation allowance for interest deductibility": "a tax valuation allowance (a one-off)",
    "Income tax valuation allowance for interest deductibility": "a tax valuation allowance (a one-off)",
    "SERI regulatory liability for potential refund for rate base reduction retroactive to 2015": "a refund provision for earlier years "
                                                                                                   "(a one-off)",
    "2014 / 2015 IRS settlement – E-LA business combination": "an IRS audit settlement of earlier years (a one-off)",
    "Gain on sale": "a gain on a sale (a one-off)"}


def recurring(name):
    bare = name.split(": ", 1)[1]
    if bare in RECURRING:
        return RECURRING[bare]
    assert bare in ONE_OFF_WHY, ("a special item or adjustment the generator has no reading for", name)
    return None


def why_of(name):
    return recurring(name) or ONE_OFF_WHY[name.split(": ", 1)[1]]


Q_END = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
NEXT = {1: "Q2 {y} print (late July or early August)", 2: "Q3 {y} print (late October or early November)", 3: "Q4 {y} print (February)",
        4: "Q1 {y1} print (late April or early May)"}
# (quarter, accession, exhibit)
RELEASES = [((2017, 4), "0000065984-18-000067", "EX-99__a0041899.rows.txt"),
            ((2018, 1), "0000065984-18-000120", "EX-99.1__a02018991.rows.txt"),
            ((2018, 2), "0000065984-18-000184", "EX-99.1__a04018991.rows.txt"),
            ((2018, 3), "0000065984-18-000226", "EX-99.1__a05118991.rows.txt"),
            ((2018, 4), "0000065984-19-000071", "EX-99.1__a00819991.rows.txt"),
            ((2019, 1), "0000065984-19-000176", "EX-99.1__a02819991.rows.txt"),
            ((2019, 2), "0000065984-19-000252", "EX-99.1__a04719991.rows.txt"),
            ((2019, 3), "0000065984-19-000312", "EX-99__a064199.rows.txt"),
            ((2019, 4), "0000065984-20-000066", "EX-99.1__a00220991.rows.txt"),
            ((2020, 1), "0000065984-20-000152", "EX-99.1__a03020991.rows.txt"),
            ((2020, 2), "0000065984-20-000217", "EX-99.1__a05020991.rows.txt"),
            ((2020, 3), "0000065984-20-000276", "EX-99__a06920991.rows.txt"),
            ((2020, 4), "0000065984-21-000089", "EX-99__a00521991.rows.txt"),
            ((2021, 1), "0000065984-21-000172", "EX-99.1__a03121991.rows.txt"),
            ((2021, 2), "0000065984-21-000234", "EX-99.1__a04721991.rows.txt"),
            ((2021, 3), "0000065984-21-000289", "EX-99.1__a06521991.rows.txt")]
REL_ID, REL_P = {}, {}
for (fy, q), acc, ex in RELEASES:
    p = path(acc, ex)
    REL_P[acc] = p
    REL_ID[acc] = source(acc, p, f"Entergy Q{q} {fy} earnings release (8-K, Items 2.02 and 7.01, exhibit 99" + ("" if ex.startswith("EX-99__")
                         else ".1") + ")",
                         f"Q{q} {fy}: the consolidating income statements, the as-reported and " + ("adjusted" if fy >= 2019 else "operational")
                         + " earnings, the " + ("adjustments" if fy >= 2019 else "special items") + " appendix, the Utility's GWh billed "
                         "and the merchant nuclear fleet's average energy/capacity revenue per MWh")


def eps_rows(p):
    """The summary table's per-share rows (quarter, year-ago quarter, change[, year to date, year-ago, change]): as-reported, and
    operational (to the Q4 2018 release) or adjusted (from the Q1 2019 release)."""
    L = lines(p)
    k = next(i for i, x in enumerate(L) if x.startswith("(After-tax, per share in $)"))
    lab = "Operational earnings (non-GAAP)" if any(x.startswith("Operational earnings (non-GAAP) |") for x in L[k:k + 6]) else \
        "Adjusted earnings (non-GAAP)"
    return row(p, "As-reported earnings", k), row(p, lab, k), lab.split()[0].lower()


def nuclear_price(p):
    """The merchant nuclear fleet's average energy/capacity revenue per MWh: the first row under 'EWC Nuclear Fleet' whose label names a
    revenue per MWh; each print reads its quarter against the year-ago column its own release prints."""
    L = lines(p)
    i0 = [k for k, x in enumerate(L) if x == "EWC Nuclear Fleet"][0]
    k = next(k for k in range(i0, i0 + 14) if re.search(r"revenue per MWh( \([a-z]{1,2}\))? \| \$", L[k]))
    x = L[k]
    CHECK.setdefault(p, []).append(x)
    v = [num(c) for c in x.split("|")[1:] if c.strip()]
    lab = re.sub(r" \([a-z]{1,2}\)$", "", x.split(" |")[0])
    return v, "Entergy Wholesale Commodities' nuclear fleet " + lab[0].lower() + lab[1:]


PRINTS = []
for (fy, q), acc, ex in RELEASES:
    p = REL_P[acc]
    sid = REL_ID[acc]
    pub = SOURCES[sid]["published"]
    label = f"Q{q} {fy}"
    cur = stmt(p, f"Three Months Ended {Q_END[q]}, {fy}")
    ago = stmt(p, f"Three Months Ended {Q_END[q]}, {fy - 1}")
    ar, ng, basis = eps_rows(p)
    biz = [(n, cur["biz"][n], ago["biz"][n]) for n in cur["biz"]]
    assert set(cur["biz"]) == set(ago["biz"]), label
    gwh = row(p, ["Total Retail Sales", "Total retail sales"], 0)
    prc, plabel = nuclear_price(p)
    layout, sp = special_items(p)
    assert layout == basis, (label, layout, basis)
    rec = sorted({n for n, v in sp if recurring(n) and (v[0] or v[1])})
    one = sorted({n for n, v in sp if not recurring(n) and (v[0] or v[1])})
    operational = not rec
    assert operational == (basis == "operational"), (label, "an adjusted release whose adjustments are all one-offs: decide its reading")
    eps_q, eps_p = (ng[0], ng[1]) if operational else (cur["eps_cont"], ago["eps_cont"])
    assert ar[0] == cur["eps_cont"] and ar[1] == ago["eps_cont"], (label, ar, cur["eps_cont"], ago["eps_cont"])
    for c in (0, 1):
        assert abs(round(ar[c] - sum(v[c] for _, v in sp), 2) - ng[c]) < 0.025, (label, c, "the items do not bridge", ar, ng, sp)
    rel_time = published(acc)[1]
    m, m0 = cur["opinc_k"] / cur["rev_k"] * 100, ago["opinc_k"] / ago["rev_k"] * 100
    pr = {"quarter": label, "fy": fy, "q": q, "published": pub, "filed": rel_time,
          "release_time": "before the open" if "before the open" in rel_time else rel_time.split("(")[1].rstrip(")"),
          "release": pub, "source": sid,
          "raw": {"rev_m": round(cur["rev_k"] / 1000, 3), "rev_prior_m": round(ago["rev_k"] / 1000, 3),
                  "opinc_m": round(cur["opinc_k"] / 1000, 3), "opinc_prior_m": round(ago["opinc_k"] / 1000, 3),
                  "gwh": gwh[0], "gwh_prior": gwh[1], "price": prc[0], "price_prior": prc[1],
                  "biz": [list(b) for b in biz], "price_label": plabel},
          "sales_b": round(cur["rev_k"] / 1e6, 3), "sales_pct": pct(ago["rev_k"], cur["rev_k"]),
          "kwh_pct": pct(gwh[1], gwh[0]), "seg_pct": pct(prc[1], prc[0]),
          "margin": round(m, 2), "margin_prior": round(m0, 2), "margin_bp": round((m - m0) * 100, 1),
          "eps_q": eps_q, "eps_q_prior": eps_p, "eps_pct": eps_growth(eps_p, eps_q),
          "eps_basis": "operational" if operational else "as-reported",
          "eps_gaap": cur["eps_cont"], "eps_gaap_prior": ago["eps_cont"], "eps_op": ng[0], "eps_op_prior": ng[1],
          "eps_nongaap_label": basis,
          "special_items": [[n, v[0], v[1]] for n, v in sp if v[0] or v[1]],
          "recurring_items": rec,
          "diluted_shares_m": round(cur["shares"] / 1e6, 1),
          "next_print": NEXT[q].format(y=fy, y1=fy + 1)}
    if operational:
        pr["eps_note"] = (f"operational EPS ${ng[0]:.2f} vs ${ng[1]:.2f}, the company's figure excluding only its special items "
                          + (f"({'; '.join(f'{n}: {why_of(n)}' for n in one)}: one-offs)" if one else "(none in either quarter)")
                          + f"; diluted EPS as reported ${cur['eps_cont']:.2f} vs ${ago['eps_cont']:.2f}")
    else:
        pr["eps_note"] = (f"diluted EPS as reported ${cur['eps_cont']:.2f} vs ${ago['eps_cont']:.2f}; the release's adjusted EPS "
                          f"${ng[0]:.2f} vs ${ng[1]:.2f} also removes {', '.join(rec)} (" + "; ".join(recurring(n) for n in rec)
                          + "), so the as-reported figure stands")
    PRINTS.append(pr)
    if os.environ.get("ETR_DEBUG"):
        print(label, pub, pr["release_time"], pr["sales_pct"], pr["kwh_pct"], pr["seg_pct"], pr["margin_bp"], pr["eps_basis"], eps_q, eps_p,
              pr["special_items"], biz, plabel, prc)
        if pr["eps_q_prior"] <= 0:
            print("  EPS growth on a year-ago loss, on its absolute value:", pr["eps_pct"])
for pr in PRINTS:
    if pr["eps_q_prior"] <= 0:
        pr["eps_note"] += (f"; the year-ago quarter is a loss, so EPS growth is measured on its absolute value "
                           f"({pr['eps_pct']:+.1f}%, the CAT rule)")


# ── each year's EPS from the Q4 releases of the range: operational (Q4 2017, Q4 2018 releases) or adjusted (from the Q4 2019 release) ──
OPER, ADJ = {}, {}          # year -> [{release_fy, value, as_reported, items, recurring, why, source, published}]
for (fy, q), acc, _ in RELEASES:
    if q != 4:
        continue
    p = REL_P[acc]
    sid = REL_ID[acc]
    pub = SOURCES[sid]["published"]
    a, v, basis = eps_rows(p)
    _, sp = special_items(p)
    for yy, k in ((fy, 3), (fy - 1, 4)):
        its = [n for n, s in sp if s[k]]
        assert abs(round(a[k] - sum(s[k] for _, s in sp), 2) - v[k]) < 0.025, (yy, "the items do not bridge")
        (OPER if basis == "operational" else ADJ).setdefault(yy, []).append(
            {"release_fy": fy, "value": v[k], "as_reported": a[k], "items": its, "item_values": [s[k] for n, s in sp if s[k]],
             "recurring": sorted({n for n in its if recurring(n)}), "source": sid, "published": pub, "why": [why_of(n) for n in its]})
if os.environ.get("ETR_DEBUG"):
    for yy in sorted(OPER):
        print("OPER", yy, OPER[yy])
    for yy in sorted(ADJ):
        print("ADJ", yy, ADJ[yy])


# ── the tax items the company keeps in both bases (the 2011, 2015 and 2016 reading): the mirror of the AAPL FY2002 test on each year's
#    stated figures ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
p17 = REL_P[RELEASES[0][1]]                 # the Q4 2017 release: Appendix C-1 and the EWC discussion
TAX17_UPO = row(p17, "Other income tax items, net of customer sharing", 0, 6)[3]
TAX17_EWC_S = sent(p17, "Excluding FitzPatrick, both years included income tax items which increased EPS $2.07 in second quarter 2017")
TAX17_EWC = 2.07
p18 = REL_P[RELEASES[4][1]]                 # the Q4 2018 release: Appendix C-1 and the EWC discussion
TAX18_UPO = row(p18, "Difference between effective and statutory income tax rates (v)", 0, 6)[3]
TAX18_EWC_S = sent(p18, "Additionally, 2018 results included less favorable income tax items")
assert (TAX17_UPO, TAX18_UPO) == (-0.17, 1.27), (TAX17_UPO, TAX18_UPO)
OP17 = [o for o in OPER[2017] if o["release_fy"] == 2017][0]["value"]
OP18 = [o for o in OPER[2018] if o["release_fy"] == 2018][0]["value"]
assert (OP17, OP18) == (7.20, 7.31)
assert TAX17_EWC < (OP17 - TAX17_EWC) / 2 and TAX18_UPO < (OP18 - TAX18_UPO) / 2
TAX_TESTS = {
    "2017": {"tax_items_per_share": [TAX17_EWC, TAX17_UPO], "operational": OP17, "source": REL_ID[RELEASES[0][1]],
             "note": (f"2017 kept at the operational ${OP17:.2f}: its income tax items are not special items (in both bases, the 2011 "
                      f"reading); EWC's second-quarter tax items, '{TAX17_EWC_S}', are a benefit of ${TAX17_EWC:.2f}, under half of the "
                      f"${OP17 - TAX17_EWC:.2f} without it (${(OP17 - TAX17_EWC) / 2:.3f}), so the mirror of the AAPL FY2002 test is not "
                      f"met; Utility, Parent & Other's 'Other income tax items, net of customer sharing' were ${TAX17_UPO:.2f} for the year "
                      f"(the release's Appendix C-1), a charge, which only widens the margin ({REL_ID[RELEASES[0][1]]})")},
    "2018": {"tax_items_per_share": [TAX18_UPO], "operational": OP18, "source": REL_ID[RELEASES[4][1]],
             "note": (f"2018 kept at the operational ${OP18:.2f}: its income tax items are not special items (in both bases); Utility, "
                      f"Parent & Other's 'Difference between effective and statutory income tax rates' was ${TAX18_UPO:.2f} a share for "
                      f"the year (the Q4 2018 release's Appendix C-1), under half of the ${OP18 - TAX18_UPO:.2f} without it "
                      f"(${(OP18 - TAX18_UPO) / 2:.2f}), so the mirror of the AAPL FY2002 test is not met; EWC's tax items are stated in "
                      f"words only ('{TAX18_EWC_S}') ({REL_ID[RELEASES[4][1]]})")}}


# ── the GAAP years (2019, 2020): the one-off tests on the items each Q4 release lists ─────────────────────────────────────────────────
def ewc_impairment_m(p):
    """Appendix A-4's EWC 'Asset write-off and impairments' line for the year (pre-tax, $ millions): the one-off inside the EWC block."""
    L = lines(p)
    i = [k for k, x in enumerate(L) if x.startswith("Appendix A-4: Adjustments by Income Statement Line Item")][0]
    k = next(k for k in range(i, i + 40) if L[k] == "EWC")
    return row(p, "Asset write-off and impairments", k, 6)[3]


ONE_OFF_TESTS = {}
for (fy, q), acc, _ in RELEASES:
    if q != 4 or fy < 2019:
        continue
    p, sid = REL_P[acc], REL_ID[acc]
    a, v, basis = eps_rows(p)
    o = [x for x in ADJ[fy] if x["release_fy"] == fy][0]
    listed = [(n, x) for n, x in zip(o["items"], o["item_values"]) if not recurring(n)]
    t = stmt(p, f"Year to Date December 31, {fy}")
    imp = ewc_impairment_m(p)
    imp_ps = round(abs(imp) / (t["shares"] / 1e6), 2)          # before tax: an upper bound on its after-tax effect
    net = round(sum(x for _, x in listed), 2)
    ben = round(sum(x for _, x in listed if x > 0), 2)
    chg = round(-sum(x for _, x in listed if x < 0) + imp_ps, 2)
    gaap = a[3]
    assert gaap == t["eps_cont"] == SEL[fy][fy]["eps"]
    without_ben = gaap - ben
    without_chg = gaap + chg
    assert ben < without_ben / 2, (fy, "the mirror test is met: decide")
    assert gaap >= without_chg / 2, (fy, "the AAPL FY2002 test is met: decide")
    ONE_OFF_TESTS[str(fy)] = {
        "gaap": gaap, "adjusted": v[3], "source": sid, "listed": [[n, x] for n, x in listed], "ewc_impairment_pretax_m": imp,
        "note": (f"{fy} at GAAP ${gaap:.2f}: the release's adjusted ${v[3]:.2f} also removes {EWC_TOTAL} "
                 f"({RECURRING[EWC_TOTAL]}); the one-off tests on the items it lists: "
                 + "; ".join(f"{n} ${x:+.2f}" for n, x in listed)
                 + f", and inside the EWC block 'Asset write-off and impairments' ${-imp:,.0f}M before tax (${imp_ps:.2f} a share, an upper "
                   f"bound on its after-tax effect); the listed benefits (${ben:.2f}) are under half of the ${without_ben:.2f} without "
                   f"them, so the mirror of the AAPL FY2002 test is not met, and the reported ${gaap:.2f} is above half of the "
                   f"${without_chg:.2f} without the listed charges (${without_chg / 2:.2f}), so the test itself is not met ({sid})")}
if os.environ.get("ETR_DEBUG"):
    print("ONE_OFF_TESTS", ONE_OFF_TESTS)


# ── the history vintages: the FY2017-FY2020 10-Ks ────────────────────────────────────────────────────────────────────────────────────
V16 = old["history_vintages"][-1]
assert V16["fy_label"] == "FY16", "the last 2008-2017 vintage must be the FY2016 10-K"


def latest(d, y, by, field=None):
    """The latest new 10-K public by `by` whose table `d` reports year y."""
    for fy in sorted(d, reverse=True):
        if SOURCES[TENK_ID[fy]]["published"] <= by and y in d[fy] and (field is None or d[fy][y][field] is not None):
            return fy
    return None


def eps_year(y, by):
    """A year's EPS on the vintage's date: the company's operational EPS from the latest Q4 release public by then that prints it, where
    every special item of the year is a one-off (2016-2018); GAAP diluted EPS from the latest 10-K reporting it where the only non-GAAP
    figure printed, adjusted EPS, also removes the EWC business's own results (2019 on), each year's listed one-offs tested
    (ONE_OFF_TESTS); a year the new filings do not print is carried from the FY2016 vintage, as published there. Returns (value, source,
    note)."""
    ops = [o for o in OPER.get(y, []) if o["published"] <= by]
    g_fy = latest(SEL, y, by)
    if ops:
        o = max(ops, key=lambda o: o["release_fy"])
        assert not o["recurring"], (y, o)
        gaap, gsrc = (SEL[g_fy][y]["eps"], TENK_ID[g_fy]) if g_fy else (o["as_reported"], o["source"])
        if str(y) in V16["eps_normalized"]:
            assert o["value"] == V16["eps_normalized"][str(y)], (y, "an operational year restated: decide its reading first")
        its = "; ".join(f"{n} ({w})" for n, w in dict.fromkeys(zip(o["items"], o["why"])))
        n_ = (f"{y} ${o['value']:.2f} operational ({o['source']}: its special items, {its}, are one-offs; GAAP ${gaap:.2f}, {gsrc})"
              + (f"; {TAX_TESTS[str(y)]['note']}" if str(y) in TAX_TESTS else ""))
        return o["value"], o["source"], n_
    if y >= 2019:
        assert g_fy, (y, by)
        gaap = SEL[g_fy][y]["eps"]
        return gaap, TENK_ID[g_fy], f"{y} ${gaap:.2f} GAAP ({TENK_ID[g_fy]}): {ONE_OFF_TESTS[str(y)]['note']}"
    src = V16["eps_sources"][str(y)]
    return V16["eps_normalized"][str(y)], src, f"{y} ${V16['eps_normalized'][str(y)]:.2f} as in the FY2016 vintage ({src})"


def why_sentence(p, starts):
    for s in starts:
        if s in norm(" ".join(lines(p))):
            return sent(p, s)
    raise AssertionError((p, starts))


TAXONOMY = json.load(open(os.path.join(REPO, "retro", "taxonomy_eras.json"), encoding="utf-8"))["themes"]
DIV_SENT = {2017: ("In fourth quarter 2017, dividends of $0.89 per share were paid.", 0.89),
            2018: ("At its January 2019 meeting, the Board declared a dividend of $0.91 per share.", 0.91),
            2019: ("At its January 2020 meeting, the Board declared a dividend of $0.93 per share.", 0.93),
            2020: ("At its January 2021 meeting, the Board declared a dividend of $0.95 per share.", 0.95)}
VINTAGES = []
for V in sorted(TENK):
    sid, p = TENK_ID[V], TK[V]
    by = SOURCES[sid]["published"]
    yrs = list(range(V - 9, V + 1))
    eps, eps_src, notes = {}, {}, []
    for y in yrs:
        v, s_, n_ = eps_year(y, by)
        eps[str(y)], eps_src[str(y)] = v, s_
        notes.append(n_)
    rev, rev_src, sh, sh_src = {}, {}, {}, {}
    for y in yrs:
        r_fy = latest(SEL, y, by)
        rev[str(y)], rev_src[str(y)] = ((round(SEL[r_fy][y]["rev_k"] / 1e6, 3), TENK_ID[r_fy]) if r_fy else
                                        (V16["revenue_usd_b"][str(y)], V16["revenue_sources"][str(y)]))
        s_fy = latest(STM, y, by)
        sh[str(y)], sh_src[str(y)] = ((round(STM[s_fy][y]["shares_dil"] / 1e6, 1), TENK_ID[s_fy]) if s_fy else
                                      (V16["diluted_shares_m"][str(y)], V16["shares_sources"][str(y)]))
    st = STM[V][V]
    cf = CF[V]
    seg, (n1, n2) = SEG[V]
    u, n, c = seg[V]
    u0, n0, c0 = seg[V - 1]
    sel_v = SEL[V]
    price, price_lab = PRICE[V]
    div_sent, div_q = DIV_SENT[V]
    full = norm(" ".join(lines(p))).lower()
    for w in ("e-commerce", "ecommerce", "streaming", "electric vehicle", "crypto", "bitcoin", "blockchain", "digital currenc",
              "coal reserves", "gas reserves", "oil reserves", "oil and gas reserves", "lignite reserves", "mineral reserves"):
        absent(p, w)
    seg_sent = why_sentence(p, ["Entergy operates primarily through two business segments:"])
    weather = why_sentence(p, ["The effects of weather and economic conditions",
                                "Weather, economic conditions, technological developments, and other factors may have a material impact"])
    price_risk = quote(p, "Entergy Wholesale Commodities nuclear power plants are exposed to price risk.")
    rggi = next(quote(p, s) for s in ("changes in Federal and state energy and environmental laws and regulations and other initiatives, "
                                      "including but not limited to, the price impacts of proposed emission controls such as the Regional "
                                      "Greenhouse Gas Initiative (RGGI);",
                                      "changes in Federal and state energy and environmental laws and regulations and other initiatives, "
                                      "such as the Regional Greenhouse Gas Initiative, including but not limited to, the price impacts of "
                                      "proposed emission controls;",
                                      "implementation of the Regional Greenhouse Gas Initiative by several states in the northeastern United "
                                      "States and similar actions in other regions of the United States;") if norm(s) in norm(" ".join(lines(p))))
    rggi_where = ("among the factors in its markets" if rggi.startswith("changes in Federal") else
                  "among the legislative and regulatory initiatives on air emissions it discusses")
    cyc = sent(p, "Some of these factors are inherently cyclical or temporary in nature")
    co2 = sent(p, "By virtue of its proportionally large investment in low-emitting")
    why = (f"{COMPANY}: '{seg_sent}'; among its risk factors, '{weather}' and '{price_risk}', and {rggi_where} "
           f"'{rggi}' (its own FY{V} 10-K, whose one use of 'cyclical' is about weather and economic conditions: '{cyc}'; read as not "
           f"calling the business cyclical, so DURABLE stands)")
    if "cloud" in full:
        cl = [sent(p, s) for s in ("The ASU requires entities to capitalize implementation costs associated with cloud computing arrangements",
                                   "Moreover, the functionality of Entergy’s technology systems depends on both its and third-party systems")
              if norm(s).lower() in full]
        cloud_read = (f"the FY{V} 10-K's cloud words are an accounting standard and Entergy's own IT suppliers ('" + "'; '".join(cl)
                      + "'): Entergy is a user of cloud services, not a business the theme displaces")
    else:
        cloud_read = f"the FY{V} 10-K does not contain the word 'cloud' (asserted)"
    veh = [sent(p, s) for s in ("In 2010, the EPA promulgated its first regulations controlling greenhouse gas emissions from certain vehicles",
                                "Since that ruling, the EPA has promulgated regulations controlling greenhouse gas emissions from certain vehicles")
           if norm(s).lower() in full]
    assert len(veh) == 1, (V, veh)
    theme_reads = {
        "CLOUD": cloud_read,
        "ECOMMERCE": f"the FY{V} 10-K contains neither 'e-commerce' nor 'ecommerce' (asserted)",
        "STREAMING": f"the FY{V} 10-K does not contain the word 'streaming' (asserted)",
        "ENERGY_TRANSITION": (f"the FY{V} 10-K names no oil, gas, coal or lignite reserves of Entergy's own and no refinery of its own "
                              f"('coal reserves', 'gas reserves', 'oil reserves' and 'lignite reserves' are absent, asserted): it burns gas "
                              f"and coal in its plants and says '{co2}' (text only), so a scope of stranded reserves and refining does not "
                              f"name it"),
        "EV": (f"the FY{V} 10-K does not contain 'electric vehicle' (asserted); its one vehicle sentence on emissions is the EPA's rules: "
               f"'{veh[0]}' (an electric utility sells the power vehicles might use and makes no engines, parts or fuel at retail, so a "
               f"scope of ICE powertrains, auto parts and fuel retail does not name it)"),
        "CRYPTO": (f"the FY{V} 10-K contains none of 'crypto', 'bitcoin', 'blockchain' or 'digital currenc' (asserted): a scope of payments "
                   f"networks, banks, exchanges and remittance does not name an electric utility")}
    assert set(theme_reads) | {"OFFSHORE"} >= {k for k, t in TAXONOMY.items() if t["live_from"] <= CUT}, "a live theme without a reading"
    fcf = (cf["ocf"] + cf["capex"] + cf["afudc"] + cf["fuel"]) / 1e6
    ret = (f"repurchases of common stock ${abs(cf['buy']) / 1000:,.0f}M" if cf["buy"] else "no repurchases of common stock") + (
        f", common stock issued ${cf['issue'] / 1000:,.0f}M" if cf["issue"] else "") + f" and common dividends ${-cf['div'] / 1000:,.0f}M in {V}"
    vin = {
        "published": by, "sources": sorted({sid, *eps_src.values(), *rev_src.values(), *sh_src.values()}, key=lambda x: int(x[2:])),
        "company": COMPANY, "exchange": "NYSE",
        "business_line": ("the Utility (regulated electric utilities in Arkansas, Louisiana, Mississippi, Texas and New Orleans) and "
                          "Entergy Wholesale Commodities (the merchant nuclear plants of the Northeast and Michigan, which the company is "
                          "exiting)"),
        "fy_label": f"FY{V % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in yrs},
        "eps_normalized": eps, "eps_sources": eps_src, "eps_excluded": {},
        "normalization": ("EPS: the company's operational EPS where every special item of the year is a one-off, GAAP diluted EPS "
                          "otherwise" + (" (where the only non-GAAP figure printed, adjusted EPS, also removes the EWC business's own "
                                         "results)" if V >= 2019 else "")
                          + ", each year from the latest filing public by the vintage that reports it; a year the vintage's filings "
                          "no longer print is carried from the FY2016 vintage: " + "; ".join(notes)),
        "revenue_usd_b": rev, "revenue_sources": rev_src, "diluted_shares_m": sh, "shares_sources": sh_src,
        "shares_note": (f"diluted average shares, each year from the latest statement of income that reports it ({yrs[0]}: "
                        f"{sh[str(yrs[0])]:.1f}M, {sh_src[str(yrs[0])]}; {V}: {sh[str(V)]:.1f}M, {sid})"),
        "pe_window_start": None,
        "prev_fy_margin": round(st["opinc_k"] / st["rev_k"] * 100, 2),
        "prev_fy_margin_note": (f"FY{V % 100:02d} operating margin {st['opinc_k'] / st['rev_k'] * 100:.2f}%: operating income "
                                f"${st['opinc_k'] / 1000:,.0f}M on operating revenues ${st['rev_k'] / 1000:,.0f}M ({sid})"),
        "check_pretax_margin": round(st["pretax_k"] / st["rev_k"] * 100, 2),
        "check_pretax_note": (f"FY{V % 100:02d} income before income taxes ${st['pretax_k'] / 1000:,.0f}M on ${st['rev_k'] / 1000:,.0f}M "
                              f"({sid}; display only)"),
        "tax_rate": round(st["tax_k"] / st["pretax_k"], 3),
        "tax_note": f"FY{V % 100:02d} income taxes ${st['tax_k'] / 1000:,.0f}M on pre-tax ${st['pretax_k'] / 1000:,.0f}M ({sid}; display only)",
        "prev_fy_sales_growth": pct(sel_v[V - 1]["rev_k"], sel_v[V]["rev_k"]),
        "prev_fy_kwh_pct": pct(sel_v[V - 1]["gwh"], sel_v[V]["gwh"]),
        "prev_fy_seg_pct": pct(price[V - 1], price[V]),
        "prev_fy_price": price[V], "prev_fy_gwh": sel_v[V]["gwh"],
        "price_label": "Entergy Wholesale Commodities' nuclear fleet " + price_lab[0].lower() + price_lab[1:],
        "dividend_annual": round(div_q * 4, 2),
        "dividend_note": f"'{quote(p, div_sent)}' ({sid}): ${div_q:.2f} a quarter",
        "cash_b": round(cf["cash"] / 1e6, 3), "fcf_b": round(fcf, 3), "fcf_label": f"FY{V % 100:02d}",
        "fcf_note": (f"net cash flow provided by operating activities ${cf['ocf'] / 1000:,.0f}M less construction/capital expenditures "
                     f"${-cf['capex'] / 1000:,.0f}M (net of the allowance for equity funds used during construction, "
                     f"${cf['afudc'] / 1000:,.0f}M) and nuclear fuel purchases ${-cf['fuel'] / 1000:,.0f}M ({sid})"),
        "cash_return_text": f"{ret} ({sid} cash flows)",
        "groups": [[n1, round(u / 1e6, 3), pct(u0, u)], [n2, round(n / 1e6, 3), pct(n0, n)],
                   ["Parent & Other", round((c - u - n) / 1e6, 3), pct(c0 - u0 - n0, c - u - n)]],
        "groups_basis": (f"FY{V % 100:02d} operating revenues by segment ({sid}, the business segment note; Parent & Other the "
                         f"consolidated total less the two segments)"),
        "margin_signal_name": "Operating margin change",
        "why": why,
        "theme_note": theme_reads["CLOUD"],
        "theme_reads": theme_reads,
        "raw": {"opinc_k": st["opinc_k"], "rev_k": st["rev_k"], "pretax_k": st["pretax_k"], "tax_k": st["tax_k"],
                "rev_prior_k": sel_v[V - 1]["rev_k"], "gwh": [sel_v[V - 1]["gwh"], sel_v[V]["gwh"]], "price": [price[V - 1], price[V]],
                "cashflow": cf, "segments": {str(k): list(v) for k, v in seg.items()}}}
    VINTAGES.append(vin)
    if os.environ.get("ETR_DEBUG"):
        print("VINTAGE", V, by, eps, rev, sh, vin["prev_fy_margin"], vin["groups"], vin["prev_fy_kwh_pct"], vin["prev_fy_seg_pct"], vin["fcf_b"])


# ── a Q4 print's full year (until its 10-K) ───────────────────────────────────────────────────────────────────────────────────────────
for pr in PRINTS:
    if pr["q"] != 4:
        continue
    acc = next(a for (fy, q), a, _ in RELEASES if (fy, q) == (pr["fy"], 4))
    p = REL_P[acc]
    y = pr["fy"]
    t, t0 = stmt(p, f"Year to Date December 31, {y}"), stmt(p, f"Year to Date December 31, {y - 1}")
    gwh = row(p, ["Total Retail Sales", "Total retail sales"], 0)
    prc, plab = nuclear_price(p)
    if y in OPER:
        o = [x for x in OPER[y] if x["release_fy"] == y][0]
        assert t["eps_cont"] == o["as_reported"] and not o["recurring"], y
        its = "; ".join(f"{n} ({w})" for n, w in dict.fromkeys(zip(o["items"], o["why"]))) or "none"
        e, enote = o["value"], (f"FY{y % 100:02d} ${o['value']:.2f} operational from the Q4 {y} release ({pr['source']}): its special "
                                f"items ({its}) are one-offs; as reported ${t['eps_cont']:.2f}; the 10-K replaces it")
        if str(y) in TAX_TESTS:
            enote += "; " + TAX_TESTS[str(y)]["note"]
    else:
        e, enote = t["eps_cont"], (f"FY{y % 100:02d} ${t['eps_cont']:.2f} GAAP from the Q4 {y} release ({pr['source']}); the 10-K "
                                   f"replaces it: {ONE_OFF_TESTS[str(y)]['note']}")
    pr["fy_actual"] = {
        "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": e, "revenue_usd_b": round(t["rev_k"] / 1e6, 3),
        "diluted_shares_m": round(t["shares"] / 1e6, 1), "normalization_note": enote,
        "margin": round(t["opinc_k"] / t["rev_k"] * 100, 2),
        "margin_note": (f"FY{y % 100:02d} operating margin {t['opinc_k'] / t['rev_k'] * 100:.2f}%: operating income "
                        f"${t['opinc_k'] / 1000:,.0f}M on ${t['rev_k'] / 1000:,.0f}M ({pr['source']})"),
        "check_pretax_margin": round(t["pretax_k"] / t["rev_k"] * 100, 2),
        "check_pretax_note": (f"FY{y % 100:02d} income before income taxes ${t['pretax_k'] / 1000:,.0f}M on ${t['rev_k'] / 1000:,.0f}M "
                              f"({pr['source']}; display only)"),
        "tax_rate": round(t["tax_k"] / t["pretax_k"], 3),
        "tax_note": f"FY{y % 100:02d} income taxes ${t['tax_k'] / 1000:,.0f}M on pre-tax ${t['pretax_k'] / 1000:,.0f}M (display only)",
        "sales_growth": pct(t0["rev_k"], t["rev_k"]), "kwh_pct": pct(gwh[5], gwh[4]), "seg_pct": pct(prc[4], prc[3]),
        "price": prc[3], "gwh": gwh[4], "price_label": plab,
        "raw": {"rev_k": t["rev_k"], "rev_prior_k": t0["rev_k"], "opinc_k": t["opinc_k"], "pretax_k": t["pretax_k"], "tax_k": t["tax_k"],
                "gwh": [gwh[5], gwh[4]], "price": [prc[4], prc[3]], "eps_as_reported": t["eps_cont"]}}
    if os.environ.get("ETR_DEBUG"):
        print("FY_ACTUAL", y, pr["fy_actual"]["eps_normalized"], pr["fy_actual"]["revenue_usd_b"], pr["fy_actual"]["margin"],
              pr["fy_actual"]["kwh_pct"], pr["fy_actual"]["seg_pct"], pr["fy_actual"]["tax_rate"])
for pr in PRINTS:                         # a Q4 print's full year equals its 10-K's (asserted), where the 10-K is in the range
    if pr.get("fy_actual") and pr["fy"] in SEL:
        y, a = pr["fy"], pr["fy_actual"]
        assert round(SEL[y][y]["rev_k"] / 1e6, 3) == a["revenue_usd_b"] and SEL[y][y]["eps"] == a["raw"]["eps_as_reported"], (y, "10-K")


# ── guides: every EPS range of the range, its basis decided ─────────────────────────────────────────────────────────────────────────
# (accession, exhibit, title) of the guide filings that are not earnings releases: the hurricane 8-Ks (Item 7.01) that affirm the year's
# adjusted range
EXTRA = {"0000065984-20-000259": ("EX-99.1__a06220991.rows.txt", "Entergy Hurricane Laura update (8-K, Items 7.01 and 8.01, exhibit 99.1)"),
         "0000065984-21-000267": ("EX-99.1__a05821release.rows.txt", "Entergy Hurricane Ida update (8-K, Items 7.01 and 8.01, exhibit 99.1)")}
EXTRA_ID, EXTRA_P = {}, {}
for acc, (ex, title) in EXTRA.items():
    EXTRA_P[acc] = path(acc, ex)
    EXTRA_ID[acc] = source(acc, EXTRA_P[acc], title, "the affirmation of the year's adjusted EPS guidance range")

B18 = ("the consolidated operational range excludes only the special items, all one-offs (the costs of the decisions to close or sell the "
       "merchant nuclear plants, estimated in the release): used; the Utility, Parent & Other adjusted EPS range is a component (it leaves "
       "out the EWC business and normalizes income taxes and weather): display only (the MSFT segment rule)")
B18r = ("the updated consolidated operational range includes higher-than-planned income tax items, which the company does not list as "
        "special items (in both bases, the 2011 reading; the year's test is the fact sheet's 'tax_tests'), and excludes only the special "
        "items, all one-offs: used as published; the Utility, Parent & Other adjusted EPS range is a component: display only")
UNUSED = ("the company's adjusted EPS leaves out the whole Entergy Wholesale Commodities business, its own results (revenues, operating "
          "costs, decommissioning and trust earnings) as well as its impairments, a business's recurring results (the 2004 Entergy-Koch "
          "Trading and Gulf South and the 2006 ENOI reading), so the range gives no field and the last full year's EPS stands (the "
          "rollover rule); no GAAP or operational range is published (the release's estimate of EWC's contribution to as-reported EPS is "
          "words beside a non-GAAP range, so nothing is derived)")
GUIDES = []


def guide(fy, acc, starts, lo, hi, basis, words=None, unused=None, ewc=None):
    p = REL_P.get(acc) or EXTRA_P[acc]
    sid = REL_ID.get(acc) or EXTRA_ID[acc]
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": SOURCES[sid]["title"].split(" (")[0],
         "eps_lo": lo, "eps_hi": hi, "display": " ".join(f"'{sent(p, s)}'" for s in starts), "basis": basis}
    for v in (lo, hi):
        assert f"${v:.2f}" in g["display"], (acc, v)
    if words:
        g["words"] = f"'{sent(p, words)}' (words: the last numeric range stands)"
    if unused:
        g["unused"] = unused + (f"; '{sent(p, ewc)}'" if ewc else "")
    GUIDES.append(g)


R = {f"{fy}Q{q}": a for (fy, q), a, _ in RELEASES}
guide(2018, R["2017Q4"], ["Entergy initiated its 2018 operational earnings guidance range of $6.25 to $6.85"], 6.25, 6.85, B18)
guide(2018, R["2018Q1"], ["Entergy affirmed its 2018 consolidated operational earnings guidance range of $6.25 to $6.85"], 6.25, 6.85, B18)
guide(2018, R["2018Q2"], ["Entergy affirmed its 2018 consolidated operational earnings guidance range of $6.25 to $6.85"], 6.25, 6.85, B18)
guide(2018, R["2018Q3"], ["Entergy updated its 2018 consolidated operational earnings guidance range to $6.75 to $7.25",
                          "The updated guidance considers the effects of weather through September 30, 2018"], 6.75, 7.25, B18r)
EW = "We currently estimate that the contribution of EWC to Entergy’s as-reported EPS will be approximately"
BA = "adjusted EPS: display only"
guide(2019, R["2018Q4"], ["Entergy initiated its 2019 adjusted earnings guidance range of $5.10 to $5.50"], 5.10, 5.50, BA, unused=UNUSED, ewc=EW)
guide(2019, R["2019Q1"], ["Entergy affirmed its 2019 adjusted earnings guidance range of $5.10 to $5.50"], 5.10, 5.50, BA, unused=UNUSED, ewc=EW)
guide(2019, R["2019Q2"], ["Entergy narrowed its 2019 adjusted EPS guidance range to $5.15 to $5.45"], 5.15, 5.45, BA, unused=UNUSED, ewc=EW)
guide(2019, R["2019Q3"], ["Entergy updated its 2019 adjusted EPS guidance range to $5.25 to $5.45"], 5.25, 5.45, BA, unused=UNUSED, ewc=EW)
guide(2020, R["2019Q4"], ["Entergy initiated its 2020 adjusted EPS guidance range of $5.45 to $5.75."], 5.45, 5.75, BA, unused=UNUSED, ewc=EW)
guide(2020, R["2020Q1"], ["Entergy affirmed its 2020 adjusted EPS guidance range of $5.45 to $5.75."], 5.45, 5.75, BA, unused=UNUSED, ewc=EW)
guide(2020, R["2020Q2"], ["Entergy affirmed its 2020 adjusted EPS guidance range of $5.45 to $5.75."], 5.45, 5.75, BA, unused=UNUSED, ewc=EW)
guide(2020, "0000065984-20-000259", ["Entergy affirms its 2020 adjusted earnings guidance range of $5.45 to $5.75 per share."], 5.45, 5.75, BA,
      unused=UNUSED)
guide(2020, R["2020Q3"], ["Entergy narrowed its 2020 adjusted EPS guidance to a range of $5.60 to $5.70"], 5.60, 5.70, BA, unused=UNUSED, ewc=EW)
guide(2021, R["2020Q4"], ["Entergy initiated its 2021 adjusted EPS guidance range of $5.80 to $6.10."], 5.80, 6.10, BA, unused=UNUSED, ewc=EW)
guide(2021, R["2021Q1"], ["Entergy affirmed its 2021 adjusted EPS guidance range of $5.80 to $6.10."], 5.80, 6.10, BA, unused=UNUSED, ewc=EW)
guide(2021, R["2021Q2"], ["Entergy affirmed its 2021 adjusted EPS guidance range of $5.80 to $6.10"], 5.80, 6.10, BA, unused=UNUSED, ewc=EW)
guide(2021, "0000065984-21-000267", ["The company affirms its 2021 adjusted earnings per share guidance range of $5.80 to $6.10"], 5.80, 6.10, BA,
      unused=UNUSED)
guide(2021, R["2021Q3"], ["Entergy narrowed its 2021 adjusted EPS guidance to a range of $5.90 to $6.10."], 5.90, 6.10, BA, unused=UNUSED, ewc=EW)
GUIDES.sort(key=lambda g: (g["published"], g["fy"]))

# ── the dividend: the first filing read that states each new regular quarterly rate (the third-quarter 10-Qs; the Q3 2021 release states
#    the 2021 rate the morning before its 10-Q) ──────────────────────────────────────────────────────────────────────────────────────────
DIVIDENDS = []
for acc, rate, day in (("0000065984-18-000229", 0.91, "October 26, 2018"), ("0000065984-19-000316", 0.93, "October 25, 2019"),
                       ("0000065984-20-000283", 0.95, "October 30, 2020")):
    pq = path(acc, "10-Q__etr-*.rows.txt")
    did = source(acc, pq, f"Entergy Corporation Form 10-Q for the third quarter of {day[-4:]}", f"the regular quarterly dividend of ${rate:.2f}")
    DIVIDENDS.append({"published": SOURCES[did]["published"], "source": did, "quarterly": rate,
                      "note": "'" + sent(pq, f"On {day}, Entergy Corporation’s Board of Directors declared a common stock dividend of ${rate:.2f}")
                              + f"' ({did})"})
p21 = REL_P[R["2021Q3"]]
DIVIDENDS.append({"published": SOURCES[REL_ID[R["2021Q3"]]]["published"], "source": REL_ID[R["2021Q3"]], "quarterly": 1.01,
                  "note": "'" + sent(p21, "Entergy’s Board of Directors declared a quarterly dividend of $1.01 per share") + f"' ({REL_ID[R['2021Q3']]})"})
q21 = "0000065984-21-000291"                   # the Q3 2021 10-Q, later the same week: the same rate (asserted, not a source)
assert "declared a common stock dividend of $1.01 per share" in norm(" ".join(lines(path(q21, "10-Q__etr-*.rows.txt"))))
assert SOURCES[REL_ID[R["2021Q3"]]]["published"] < published(q21)[0]

# ── the listing: NYSE: ETR on every date (each 10-K's Item 5) ─────────────────────────────────────────────────────────────────────────
for fy in TENK:
    sent(TK[fy], "The shares of Entergy Corporation")
    assert "under the ticker symbol ETR" in norm(" ".join(lines(TK[fy]))), fy

# ── write: the 2008-2017 facts unchanged, the 2018-2021 facts appended ─────────────────────────────────────────────────────────────────
f["history_vintages"] = old["history_vintages"] + VINTAGES
f["prints"] = old["prints"] + PRINTS
f["guides"] = old["guides"] + GUIDES
f["dividends"] = old["dividends"] + DIVIDENDS
f["tax_tests"] = {**old["tax_tests"], **TAX_TESTS}
f["one_off_tests"] = ONE_OFF_TESTS
f["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))
f["_doc"] = old["_doc"] + (" Extended to 2021 by retro/generators/etr/gen_etr_1821.py (retro/README.md, 'ETR 2018-2021'): 2017 and 2018 at the "
                           "operational EPS (every special item a one-off, the 2017 tax reform's remeasurement among them; the tax items in "
                           "both bases tested, 'tax_tests'); from the Q1 2019 release the company's only non-GAAP measure, adjusted EPS, "
                           "leaves out the whole EWC business, so 2019 and 2020 are GAAP (each tested, 'one_off_tests'), the prints' EPS is "
                           "as reported and every adjusted guide is display only ('unused'); a year-ago loss measures EPS growth on its "
                           "absolute value.")
for k in old:                           # every earlier fact is unchanged
    if k in ("history_vintages", "prints", "guides", "dividends"):
        assert f[k][:len(old[k])] == old[k], k
    elif k == "sources":
        assert all(f[k][s] == v for s, v in old[k].items()), k
    elif k == "tax_tests":
        assert all(f[k][s] == v for s, v in old[k].items()), k
    elif k != "_doc":
        assert f[k] == old[k], k
assert json.dumps(old, sort_keys=True) == OLD_TEXT
out = A.out or os.path.join(REPO, "retro", "facts", "ETR.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_etr_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(DIVIDENDS)} dividends, "
      f"{len(SOURCES)} sources; checklist {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
