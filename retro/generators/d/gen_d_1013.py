#!/usr/bin/env python3
"""Extend retro/facts/D.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is unchanged.

The discipline of the 2008-2009 sheet (gen_d.py; retro/README.md, "D", "D 2010-2013"): every raw figure from its own row by label, every
growth rate, margin and margin change computed, every quoted sentence asserted present in its own filing, and a verbatim checklist
written. Run (the downloads, CIK 715957):

    python3 retro/tools/edgar.py index 715957 <dir>
    python3 retro/tools/edgar.py fetch 715957 <dir> --from 2010-01-01 --to 2013-12-31 --forms 10-K 10-K/A 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 715957 <dir> --from 2011-07-01 --to 2013-12-31 --forms 10-Q
    python3 -I retro/generators/d/gen_d_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/D.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_d_1013.json

--facts-in is the 2008-2009 sheet (default: retro/facts/D.json, which must then hold no fact published in 2010 or later; the generator
refuses a sheet that already holds one). What it appends: four history vintages (the FY2009-FY2012 10-Ks, each the ten fiscal years to
the latest one; the years a 10-K's five-year data no longer print carried from the latest earlier vintage, as published there); the
sixteen earnings releases of Q4 2009 to Q3 2013 (each a print, the Q4 ones with their full year until the 10-K; from Q3 2011 the releases
print no operating revenue, so a print's revenue is its same-day 10-Q's, and a Q4 print's the next 10-K's quarterly data from the 10-K's
own date, 'rev_later'); the two 8-Ks that revise a Q4 release's GAAP earnings before the 10-K ('revisions'); every operating EPS guide of
the range; the dates from which a release's reconciliation shows that a year's operating measure leaves a recurring item out
('basis_statements'); the dividend rates; and, for the vintages from the FY2011 10-K, the reading of the CLOUD theme on the 10-K's own
words. Extending it (2014 on): a gen_d_1417.py that reads this sheet, asserts every fact to 2013 unchanged and appends (the same pattern).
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
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/d -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/); keep it outside the repo")
_ap.add_argument("--facts-in", help="the 2008-2009 fact sheet to extend (default retro/facts/D.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/D.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_d_1013.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
START, CUT = "2010-01-01", "2013-12-31"
CIK = 715957
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")            # the trading calendar
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}
FACTS_IN = A.facts_in or os.path.join(REPO, "retro", "facts", "D.json")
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


assert max(_dates(old)) < START, "the input sheet already holds a fact published in 2010 or later"
f = copy.deepcopy(old)
SOURCES = f["sources"]
NEXT = [max(int(k[1:]) for k in SOURCES) + 1]          # D29 on
COMPANY = "Dominion Resources, Inc."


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
    m = re.search(re.escape(start) + r"(?:[^.]|\.(?=\d))*\.", t)
    assert m, (p, start)
    return quote(p, m.group(0))


def absent(p, word):
    assert word.lower() not in " ".join(lines(p)).lower(), (p, word)
    return word


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "").strip()
    if c in ("--", "—", "-", "", "- -", "---", "–"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()").strip())
    return -v if neg else v


FOOT = re.compile(r"\s*(\(\d\)|\d(, \d)*\.?)$")


def label_of(cell):
    return FOOT.sub("", cell.strip()).strip()


def row(p, labels, start=0, cols=None, stop=None, foot=False):
    """The first row from line `start` whose first cell is one of `labels` (exact; with foot=True a footnote mark after the label is
    dropped first), as numbers; the row goes on the checklist."""
    labels = [labels] if isinstance(labels, str) else labels
    for x in lines(p)[start:stop]:
        cells = [c.strip() for c in x.split("|")]
        first = label_of(cells[0]) if foot else cells[0]
        if first in labels and len(cells) > 1:
            vals = [num(c) for c in cells[1:] if c.strip() and c.strip() not in ("(3)",)]
            assert cols is None or len(vals) == cols, (p, labels, vals)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, labels, start))


def findp(p, prefix, start=0, nth=0):
    return [i for i, x in enumerate(lines(p)) if i >= start and x.startswith(prefix)][nth]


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
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", "")
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{doc}"


def source(acc, p, title, supports):
    sid = f"D{NEXT[0]}"
    NEXT[0] += 1
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}
    return sid


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
fy2 = lambda y: f"FY{y % 100:02d}"


# ── the earnings releases' reconciliation tables (Schedules 2 and 3), read from the HTML with each cell in its column ─────────────────
def html_rows(p):
    """The release's HTML table rows, each a list of cell texts with colspans expanded (so a blank quarter keeps its column)."""
    hp = p[:-len(".rows.txt")] if os.path.exists(p[:-len(".rows.txt")]) else p[:-len(".rows.txt")] + ".htm"
    t = open(hp, encoding="latin-1").read()
    out = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S | re.I):
        cells = []
        for a, c in re.findall(r"<td([^>]*)>(.*?)</td>", tr, re.S | re.I):
            m = re.search(r'colspan\s*=\s*"?(\d+)', a, re.I)
            txt = norm(html.unescape(re.sub(r"<[^>]+>", "", c)).replace("\xa0", " "))
            cells += [txt] + [""] * ((int(m.group(1)) if m else 1) - 1)
        out.append(cells)
    return out


def ytd_tables(p):
    """The after-tax reconciliation tables: {year: {"cols": [quarter labels .. 'YTD'], "rows": {label: [value or None per column]},
    "op": [...], "total": [...]}}. Each table's item rows must sum to its 'Total items excluded' row in every column (the alignment check)."""
    out = {}
    rs = html_rows(p)
    i = 0
    while i < len(rs):
        r = rs[i]
        if r and any(c.startswith("(millions, except per share amounts)") for c in r):
            hdr = {j: re.sub(r"^(YTD \d{4}).*", r"\1", c) for j, c in enumerate(r) if re.fullmatch(r"[1-4]Q\d\d|YTD \d{4}( \d)?", c)}
            if not any(c.startswith("YTD") for c in hdr.values()):
                i += 1
                continue
            year = int(next(c for c in hdr.values() if c.startswith("YTD"))[4:])
            cols = sorted(hdr)
            tab = {"cols": [hdr[j] for j in cols], "rows": {}}
            k = i + 1
            while k < len(rs):
                cells = rs[k]
                lab = next((c for c in cells if c and not re.fullmatch(r"[\$\(\)\d,.\s\-—]+", c)), "")
                lab = label_of(lab).replace("·", "").strip()
                def val(j):
                    v = cells[j].strip() if j < len(cells) else ""
                    if v in ("", "$"):
                        return None
                    v = v.replace("$", "").strip()
                    if v.endswith("(") or v == "(":
                        return None
                    if not v.endswith(")") and v.startswith("("):
                        v += ")"
                    return num(v)
                if lab.startswith("Reported net income"):
                    break
                vals = [val(j) for j in cols]
                if lab.startswith("Operating earnings"):
                    tab["op"] = vals
                elif lab.startswith("Total items excluded"):
                    tab["total"] = vals
                elif lab.startswith("Items excluded from operating earnings"):
                    pass
                elif lab and any(v is not None for v in vals):
                    tab["rows"][lab] = vals
                k += 1
            for c in range(len(cols)):          # the alignment check: the items sum to the total in each column
                tot = tab["total"][c]
                if tot is None:
                    continue
                assert abs(sum(v[c] or 0 for v in tab["rows"].values()) - tot) < 1.5, (p, year, tab["cols"][c], tab["rows"], tot)
            assert year not in out, (p, year)
            out[year] = tab
            i = k
        i += 1
    return out


# items of the reconciliations that are a business's own recurring results or a recurring mark: a measure that leaves them out is not the
# company's figure excluding only one-offs (the Peoples reading of 2008-2009; the NEE 2008-2009 reading of decommissioning-fund marks).
# A combined row carries a plant's own operating results where its quarters equal an earlier release's operations row (asserted below).
RECURRING = {
    "Peoples operations": "the earnings of Peoples Natural Gas, a gas distribution subsidiary held for a pending sale and kept in continuing operations",
    "Net gains (losses) in nuclear decommissioning trust funds": "the net gains and losses on the nuclear decommissioning trusts' investments, booked every year (a recurring mark)",
    "Net gain in nuclear decommissioning trust funds": "the net gains on the nuclear decommissioning trusts' investments, booked every year (a recurring mark)",
    "Kewaunee operations": "the operating results of the Kewaunee nuclear merchant power station, marketed for sale and kept in continuing operations",
    "Brayton Point, Kincaid, Elwood operations": "the operating results of three fossil fuel-fired merchant power stations marketed for sale, kept in continuing operations",
    "Kewaunee": "the Kewaunee nuclear merchant power station's charges together with its operating results (its 1Q12 figure is the 'Kewaunee operations' of the Q1 2012 release)",
    "Kewaunee power station": "the Kewaunee nuclear merchant power station's charges together with its operating results (its 1Q12 figure is the 'Kewaunee operations' of the Q1 2012 release)",
    "Fossil fuel-fired merchant power stations": "the three fossil fuel-fired merchant power stations' impairment together with their operating results (its 3Q12 figure is the 'Brayton Point, Kincaid, Elwood operations' of the Q3 2012 release)",
}
ONE_OFF = {"Impairment of gas and oil properties", "Reserve for proposed rate settlement", "Proposed rate settlement",
           "Interim tax provision – planned sale of Peoples and Hope", "ARO revision", "Other items", "Other",
           "Tax benefit related to the planned sale of Peoples & Hope", "Dominion Capital asset impairment",
           "Impairment losses in nuclear decommissioning trust funds", "Adjustment to gain on sale of our U.S. E&P businesses", "Other charges",
           "Peoples discontinued operations", "Work force reduction program", "Work-force reduction program", "Workforce reduction program",
           "Health care reform legislation - Medicare Part D tax impact", "Healthcare reform legislation - Medicare Part D tax impact",
           "Items related to the sale of Appalachian E&P operations", "Impairment of merchant generation asset",
           "Impairment of merchant generation assets", "Interim tax provision", "Reserve for potential rate credits",
           "Impairment of generation assets", "Hurricane Irene costs", "Emission allowances impairments",
           "Charges related to merchant generation plant closings", "Charges related to State Line & Salem Harbor operations",
           "Impact of Virginia Power biennial review order", "Earthquake costs", "Recoverable spent nuclear fuel-related costs",
           "Severance costs - merchant generation plant closings", "Late June summer storms", "Severe storms",
           "Discontinued operations - Merchant generation plants", "Discontinued operations - State Line & Salem Harbor",
           "Discontinued operations - Brayton Point & Kincaid", "Gas infrastructure & repositioning", "O&M expense reduction initiative"}


def classify(tab):
    for lab in tab["rows"]:
        assert lab in RECURRING or lab in ONE_OFF, ("an item the generator has not read", lab)


def recurring_in(tab, col):
    """The recurring items with a nonzero figure in column `col` (a quarter label or 'YTD')."""
    j = [k for k, c in enumerate(tab["cols"]) if c == col or (col == "YTD" and c.startswith("YTD"))]
    assert len(j) == 1, (col, tab["cols"])
    return [[lab, v[j[0]]] for lab, v in tab["rows"].items() if lab in RECURRING and v[j[0]]]


def one_offs_ytd(tab):
    return sum(v[-1] or 0 for lab, v in tab["rows"].items() if lab in ONE_OFF)


# ── the history vintages: the FY2009-FY2012 10-Ks ─────────────────────────────────────────────────────────────────────────────────
TENK = {2009: "0001193125-10-042883", 2010: "0001193125-11-049905", 2011: "0001193125-12-085811", 2012: "0001193125-13-082933"}
TK, TK_ID = {}, {}
for fy, acc in TENK.items():
    p = path(acc, "10-K__*.rows.txt")
    TK[fy] = p
    TK_ID[fy] = source(acc, p, f"Dominion Resources, Inc. FY{fy} Form 10-K",
                       f"FY{fy} annual report: selected financial data, consolidated statements of income and cash flows, the segment tables, "
                       "the quarterly financial data, Item 1 and Item 1A")


def selected(fy):
    """Item 6's five-year selected data: {year: {rev_m, inc_m, eps}}: operating revenue, income from continuing operations and its diluted
    EPS (the FY2009 10-K's 'before extraordinary item and cumulative effect' line)."""
    p = TK[fy]
    s = [i for i, x in enumerate(lines(p)) if x == "Item 6. Selected Financial Data"][-1]
    yrs_line = next(x for x in lines(p)[s:s + 4] if x.startswith("Year Ended December 31"))
    yrs = [int(y) for y in re.findall(r"\b(\d{4})(?:\(\d\))?", yrs_line)][:5]
    assert yrs == list(range(fy, fy - 5, -1)), (fy, yrs_line)
    CHECK.setdefault(p, []).append(yrs_line)
    rev = row(p, "Operating revenue", s, 5, s + 20)
    inc_lab = next(x.split(" |")[0] for x in lines(p)[s:s + 20] if x.startswith("Income from continuing operations"))
    inc = row(p, label_of(inc_lab), s, 5, s + 20, foot=True)
    eps_lab = next(x.split(" |")[0] for x in lines(p)[s:s + 20]
                   if x.startswith("Income from continuing operations") and x.split(" |")[0].endswith(("diluted", "diluted ")))
    eps = row(p, eps_lab, s, 5, s + 20)
    return {y: {"rev_m": rev[k], "inc_m": inc[k], "eps": eps[k]} for k, y in enumerate(yrs)}


SEL = {fy: selected(fy) for fy in TENK}
assert {y: SEL[2012][y]["eps"] for y in SEL[2012]} == {2012: 0.57, 2011: 2.49, 2010: 5.20, 2009: 2.15, 2008: 2.75}, SEL[2012]
assert {y: SEL[2010][y]["eps"] for y in SEL[2010]} == {2010: 5.02, 2009: 2.13, 2008: 2.83, 2007: 4.06, 2006: 2.45}, SEL[2010]
assert SEL[2009][2009]["eps"] == 2.17 and SEL[2011][2011]["eps"] == 2.45


def shares(fy):
    p = TK[fy]
    lab = next(x.split(" |")[0] for x in lines(p) if x.startswith("Average shares of common stock outstanding") and "iluted" in x.split(" |")[0])
    v = row(p, lab, 0, 3)
    return {fy - k: v[k] for k in range(3)}


SHR = {fy: shares(fy) for fy in TENK}


def segments(fy):
    """The MD&A table of each segment's contribution to net income: {year: {segment: $M}} for three years."""
    p = TK[fy]
    s = next(i for i, x in enumerate(lines(p)) if x.startswith("Dominion Generation |") and len(x.split("|")) == 7)
    hdr = next(lines(p)[k] for k in range(s - 6, s) if lines(p)[k].startswith("Year Ended"))
    CHECK.setdefault(p, []).append(hdr)
    names = {"Dominion Generation": "Generation", "Dominion Energy": "Energy", "DVP": "Delivery"}
    out = {fy - k: {} for k in range(3)}
    for k in range(s - 3, s + 4):
        c = [x.strip() for x in lines(p)[k].split("|")]
        if c[0] in names:
            v = [num(x) for x in c[1:]]
            assert len(v) == 6, (fy, c)
            CHECK[p].append(lines(p)[k])
            for j in range(3):
                out[fy - j][names[c[0]]] = v[2 * j]
    assert all(len(d) == 3 for d in out.values()), (fy, out)
    return out


SEG = {fy: segments(fy) for fy in TENK}


def stmt(fy):
    """The consolidated statements: pre-tax income from continuing operations, income tax expense, year-end cash, operating cash flow,
    plant construction, repurchases, common dividends ($M, the fiscal year)."""
    p = TK[fy]
    s = findp(p, "Dominion Resources, Inc.") if False else [i for i, x in enumerate(lines(p)) if x == "Consolidated Statements of Income"][0]
    pti_lab = next(x.split(" |")[0] for x in lines(p)[s:s + 30] if x.startswith("Income from continuing operations including noncontrolling interests before income tax"))
    pti = row(p, pti_lab, s, 3)
    tax = row(p, "Income tax expense", s, 3)
    c0 = [i for i, x in enumerate(lines(p)) if x == "Consolidated Statements of Cash Flows"][0]
    ocf = row(p, ["Net cash provided by operating activities", "Net cash provided by (used in) operating activities"], c0, 3)
    cap = row(p, ["Plant construction and other property additions", "Plant construction and other property additions (including nuclear fuel)"], c0, 3)
    rep = row(p, "Repurchase of common stock", c0, 3)
    div = row(p, "Common dividend payments", c0, 3)
    cash = row(p, ["Cash and cash equivalents at end of year", "Cash and cash equivalents at end of year(1)", "Cash and cash equivalents at end of year(2)"], c0, 3)
    return {"pretax_m": pti[0], "tax_m": tax[0], "ocf_m": ocf[0], "capex_m": -cap[0], "rep_m": -rep[0], "div_m": -div[0], "cash_m": cash[0]}


STM = {fy: stmt(fy) for fy in TENK}


def groups(fy):
    """The segment note: total revenue from external customers by segment for the year and the year before."""
    p = TK[fy]
    i0 = [k for k, x in enumerate(lines(p)) if x.startswith("Total revenue from external customers |")]
    hdr = next(lines(p)[k] for k in range(i0[0] - 8, i0[0]) if lines(p)[k].startswith("Year Ended December 31"))
    CHECK.setdefault(p, []).append(hdr)
    names = [label_of(n) for n in hdr.split("|")[1:]]
    out = {}
    for j, y in ((0, fy), (1, fy - 1)):
        assert re.fullmatch(r"%d(\(\d\))?" % y, lines(p)[i0[j] - 1].split(" |")[0].strip()) or str(y) in " ".join(lines(p)[i0[j] - 14:i0[j]]), (fy, y)
        v = row(p, "Total revenue from external customers", i0[j], len(names))
        out[y] = dict(zip(names, v))
    return out


GRP = {fy: groups(fy) for fy in TENK}


def quarterly(fy):
    """Note 'Quarterly Financial and Common Stock Data': each quarter's operating revenue for the year and the year before."""
    p = TK[fy]
    s = next(i for i, x in enumerate(lines(p)) if re.match(r"NOTE \d+\. QUARTERLY FINANCIAL AND COMMON STOCK DATA", x))
    out = {}
    for y in (fy, fy - 1):
        k = next(i for i in range(s, s + 80) if re.fullmatch(r"%d(\(\d\))?" % y, lines(p)[i]))
        out[y] = row(p, "Operating revenue", k, 5, k + 3)
    return out


QTR = {fy: quarterly(fy) for fy in (2011, 2012)}


# ── the earnings releases of Q4 2009 to Q3 2013 ────────────────────────────────────────────────────────────────────────────────────
RELEASES = [((2009, 4), "0000715957-10-000004", None), ((2010, 1), "0000715957-10-000007", None), ((2010, 2), "0000715957-10-000017", None),
            ((2010, 3), "0000715957-10-000025", None), ((2010, 4), "0000715957-11-000004", None), ((2011, 1), "0000715957-11-000010", None),
            ((2011, 2), "0000715957-11-000020", None), ((2011, 3), "0000715957-11-000028", "0001193125-11-285781"),
            ((2011, 4), "0000715957-12-000004", "10-K"), ((2012, 1), "0000715957-12-000013", "0001193125-12-185437"),
            ((2012, 2), "0000715957-12-000019", "0001193125-12-327880"), ((2012, 3), "0000715957-12-000030", "0001193125-12-435134"),
            ((2012, 4), "0000715957-13-000004", "10-K"), ((2013, 1), "0000715957-13-000015", "0001193125-13-172823"),
            ((2013, 2), "0000715957-13-000051", "0001193125-13-321004"), ((2013, 3), "0000715957-13-000056", "0001193125-13-427104")]
NEXTP = {1: "Q2 {y} print (late July or early August)", 2: "Q3 {y} print (late October or early November)",
         3: "Q4 {y} print (late January or early February)", 4: "Q1 {y1} print (late April or early May)"}
SEGS = {"Delivery": ("Dominion Virginia Power",), "Energy": ("Dominion Energy",), "Generation": ("Dominion Generation",)}


def sched1(p, block=0):
    """Schedule 1's three-month block (block=0) or twelve-month block (block=1): revenue where printed, segment earnings, operating and
    reported earnings ($M), operating and reported EPS, shares."""
    s = findp(p, "Schedule 1")
    if block:
        s = findp(p, "(millions, except earnings per share) | Twelve months ended", s)
    nxt = [k for k in range(s + 3, len(lines(p))) if lines(p)[k].startswith(("(millions, except earnings per share) |", "Schedule 2", "1) |"))]
    end = nxt[0]
    e = findp(p, "Earnings Per Share (EPS)", s)
    assert e < end
    rv = [x for x in lines(p)[s:e] if x.startswith("Operating Revenue")]
    rev = row(p, rv[0].split(" |")[0], s, 3, e) if rv else None
    seg = {k: row(p, list(v), s, 3, e, foot=True) for k, v in SEGS.items()}
    op = row(p, "OPERATING EARNINGS", s, 3, e)
    gaap = row(p, ["GAAP EARNINGS", "REPORTED EARNINGS"], s, 3, e, foot=True)
    sh_line = next(x for x in lines(p)[s:e] if x.startswith("Common Shares Outstanding (average, diluted)"))
    CHECK.setdefault(p, []).append(sh_line)
    sh = [num(c) for c in sh_line.split("|")[1:] if c.strip()]
    ope = row(p, "OPERATING EARNINGS", e, 3, end)
    gpe = row(p, ["GAAP EARNINGS", "REPORTED EARNINGS"], e, 3, end, foot=True)
    return {"rev": rev[:2] if rev else None, "seg": {k: v[:2] for k, v in seg.items()}, "op_m": op[:2], "gaap_m": gaap[:2],
            "shares": sh[:2], "eps_op": ope[:2], "eps_gaap": gpe[:2]}


REL_P, REL_ID, TABS, PRINTS = {}, {}, {}, []
TENQ_ID = {}
for (fy, q), acc, revsrc in RELEASES:
    p = path(acc, "EX-99*.rows.txt")
    REL_P[(fy, q)] = p
    label = f"Q{q} {fy}"
    sid = source(acc, p, f"Dominion {label} earnings release (8-K, Item 2.02, exhibit 99)",
                 f"{label}: Schedule 1's segment and consolidated operating earnings and EPS, reported (GAAP) earnings and EPS, the diluted "
                 f"share count{', operating revenue' if revsrc is None else ''}, and the reconciliations of operating to reported earnings")
    REL_ID[(fy, q)] = sid
    s1 = sched1(p)
    tabs = ytd_tables(p)
    assert set(tabs) == {fy, fy - 1}, (label, sorted(tabs))
    for t_ in tabs.values():
        classify(t_)
    TABS[(fy, q)] = tabs
    cur_col, ago_col = f"{q}Q{fy % 100:02d}", f"{q}Q{(fy - 1) % 100:02d}"
    rec_now, rec_ago = recurring_in(tabs[fy], cur_col), recurring_in(tabs[fy - 1], ago_col)
    # the release's own totals: the table's operating and reported figures match Schedule 1's (the table is the quarter's)
    jq = tabs[fy]["cols"].index(cur_col)
    assert tabs[fy]["op"][jq] == s1["op_m"][0], (label, tabs[fy]["op"], s1["op_m"])
    operational = not rec_now and not rec_ago
    day, filed = published(acc)
    rel_time = filed.split("(")[1].rstrip(")")
    seg = s1["seg"]
    infra1, infra0 = seg["Delivery"][0] + seg["Energy"][0], seg["Delivery"][1] + seg["Energy"][1]
    eq, ep = (s1["eps_op"] if operational else s1["eps_gaap"])
    epct = pct(ep, eq) if ep > 0 else round(round((eq - ep) / abs(ep) * 100, 2), 1)
    raw = {"rev_m": None, "rev_prior_m": None, "gen_m": seg["Generation"][0], "gen_prior_m": seg["Generation"][1],
           "infra_m": infra1, "infra_prior_m": infra0, "infra_parts": [[k, seg[k][0], seg[k][1]] for k in ("Delivery", "Energy")],
           "op_m": s1["op_m"][0], "op_prior_m": s1["op_m"][1], "gaap_m": s1["gaap_m"][0], "gaap_prior_m": s1["gaap_m"][1]}
    pr = {"quarter": label, "fy": fy, "q": q, "published": day, "filed": filed, "release_time": rel_time, "release": day, "source": sid,
          "raw": raw, "infra_label": "Dominion Virginia Power and Dominion Energy",
          "gen_pct": pct(seg["Generation"][1], seg["Generation"][0]), "infra_pct": pct(infra0, infra1),
          "eps_q": eq, "eps_q_prior": ep, "eps_pct": epct, "eps_basis": "operational" if operational else "as-reported",
          "eps_gaap": s1["eps_gaap"][0], "eps_gaap_prior": s1["eps_gaap"][1], "eps_op": s1["eps_op"][0], "eps_op_prior": s1["eps_op"][1],
          "recurring_items": [[n, v, next((b for a, b in rec_ago if a == n), 0.0)] for n, v in rec_now]
                             + [[n, 0.0, v] for n, v in rec_ago if n not in [a for a, _ in rec_now]],
          "diluted_shares_m": s1["shares"][0],
          "next_print": NEXTP[q].format(y=fy, y1=fy + 1)}
    # revenue: Schedule 1's to Q2 2011; then the same-day 10-Q's statement of income; a Q4 print's from the next 10-K's quarterly data
    if revsrc is None:
        r1, r0 = s1["rev"]
        pr["raw"].update(rev_m=r1, rev_prior_m=r0)
    elif revsrc != "10-K":
        qp = path(revsrc, "10-Q__*.rows.txt")
        qsid = source(revsrc, qp, f"Dominion Resources, Inc. Q{q} {fy} Form 10-Q", f"Q{q} {fy}: the consolidated statement of income's operating revenue")
        TENQ_ID[(fy, q)] = qsid
        s = [i for i, x in enumerate(lines(qp)) if x == "DOMINION RESOURCES, INC."][0]
        hdr = next(x for x in lines(qp)[s:s + 6] if x.startswith(f"{fy} | "))
        CHECK.setdefault(qp, []).append(hdr)
        v = row(qp, "Operating Revenue", s, None, s + 8)
        r1, r0 = v[0], v[1]
        assert SOURCES[qsid]["published"] == day, (label, "the 10-Q must be public on the print's own date", SOURCES[qsid]["published"], day)
        pr["raw"].update(rev_m=r1, rev_prior_m=r0)
        pr["rev_source"] = qsid
    else:
        r1 = r0 = None                     # set below, from the 10-K (rev_later)
    if r1 is not None:
        m, m0 = s1["op_m"][0] / r1 * 100, s1["op_m"][1] / r0 * 100
        pr.update(sales_b=round(r1 / 1000, 3), sales_pct=pct(r0, r1), margin=round(m, 2), margin_prior=round(m0, 2), margin_bp=round((m - m0) * 100, 1))
    else:
        pr.update(sales_b=None, sales_pct=None, margin=None, margin_prior=None, margin_bp=None)
    usd = lambda x: f"{'-' if x < 0 else ''}${abs(x):,.0f}M"
    rec_txt = "; ".join(f"{n} ({usd(a)} in the quarter, {usd(b)} a year earlier: {RECURRING[n]})" for n, a, b in pr["recurring_items"])
    if operational:
        pr["eps_note"] = (f"operating EPS ${s1['eps_op'][0]:.2f} vs ${s1['eps_op'][1]:.2f}, the company's figure excluding only its listed items "
                          f"(every item excluded in either quarter a one-off); reported EPS ${s1['eps_gaap'][0]:.2f} vs ${s1['eps_gaap'][1]:.2f}")
    else:
        pr["eps_note"] = (f"reported EPS ${s1['eps_gaap'][0]:.2f} vs ${s1['eps_gaap'][1]:.2f} (the release's GAAP earnings per share); the "
                          f"release's operating ${s1['eps_op'][0]:.2f} vs ${s1['eps_op'][1]:.2f} also removes {rec_txt}, so the reported figure stands")
    PRINTS.append(pr)

PR = {(p["fy"], p["q"]): p for p in PRINTS}
# every release before the open, but the Q3 2011 and Q4 2011 releases came before the open on a Friday (their weeks are dated the release
# day, 'day of the print, public before the open')
assert all(p["release_time"] == "before the open" for p in PRINTS), [p["release_time"] for p in PRINTS]
assert [p["quarter"] for p in PRINTS if p["eps_basis"] == "operational"] == [], [p["quarter"] for p in PRINTS if p["eps_basis"] == "operational"]

# the combined rows carry the plants' own operating results: their quarters equal the earlier operations rows (asserted)
_t312 = TABS[(2012, 3)][2012]["rows"]
_t412 = TABS[(2012, 4)][2012]["rows"]
assert TABS[(2012, 1)][2012]["rows"]["Kewaunee operations"][0] == 2.0 == _t412["Kewaunee power station"][0] == _t312["Kewaunee"][0]
assert _t312["Brayton Point, Kincaid, Elwood operations"][2] == -45.0 == _t412["Fossil fuel-fired merchant power stations"][2]


# ── the Q4 prints' full years: the year's EPS basis on the Q4 release's own reconciliation of the year ─────────────────────────────────
def fy_basis(fy):
    """(basis, recurring items of the year) from the Q4 release's table for the year: operating where no recurring item is nonzero."""
    rec = recurring_in(TABS[(fy, 4)][fy], "YTD")
    return ("as-reported" if rec else "operational"), rec


COMBINED = {"Kewaunee", "Kewaunee power station", "Fossil fuel-fired merchant power stations"}


def ops_identified(fy):
    """The plants' operating results inside a year's combined rows: the operations rows' year-to-date figures in the last release that
    printed them separately (2012: Kewaunee's to Q2 2012, Brayton Point's, Kincaid's and Elwood's in Q3 2012)."""
    if fy != 2012:
        return 0.0
    return TABS[(2012, 2)][2012]["rows"]["Kewaunee operations"][-1] + TABS[(2012, 3)][2012]["rows"]["Brayton Point, Kincaid, Elwood operations"][-1]


def aapl_test(fy):
    """The AAPL FY2002 test and its mirror on the Q4 release's listed one-offs (after tax: the one-off rows, and the combined rows less
    the plants' identified operating results) against its reported net income."""
    t = TABS[(fy, 4)][fy]
    net = one_offs_ytd(t) + sum(v[-1] or 0 for lab, v in t["rows"].items() if lab in COMBINED) - ops_identified(fy)
    inc = row(REL_P[(fy, 4)], "Reported net income", findp(REL_P[(fy, 4)], f"(millions, except per share amounts) | 1Q{fy % 100:02d}"))[-1]
    without = inc - net
    distorted = (net < 0 and -net > inc) or (net > 0 and net > without)
    return {"one_offs_m": net, "income_m": inc, "without_m": without, "distorted": distorted, "ops_identified_m": ops_identified(fy)}


T12 = {fy: sched1(REL_P[(fy, 4)], block=1) for fy in (2009, 2010, 2011, 2012)}
ITEMS_Q4 = {fy: [[lab, v[-1]] for lab, v in TABS[(fy, 4)][fy]["rows"].items()] for fy in (2009, 2010, 2011, 2012)}
BASIS = {fy: fy_basis(fy) for fy in (2009, 2010, 2011, 2012)}
assert {fy: b[0] for fy, b in BASIS.items()} == {2009: "as-reported", 2010: "operational", 2011: "as-reported", 2012: "as-reported"}, BASIS
TEST = {fy: aapl_test(fy) for fy in (2009, 2011, 2012)}
assert [fy for fy, t in TEST.items() if t["distorted"]] == [2012], TEST
# 2012 with the combined rows in full (the plants' operating results counted as one-offs too): distorted either way
assert -(TEST[2012]["one_offs_m"] + TEST[2012]["ops_identified_m"]) > TEST[2012]["income_m"]
# 2010, operating: the same test on its listed items would keep its GAAP figure too (the $1.4 billion gain's year; the mirror test)
_t10 = TABS[(2010, 4)][2010]
_inc10 = T12[2010]["gaap_m"][0]
assert one_offs_ytd(_t10) < _inc10 - one_offs_ytd(_t10)

REV_ID = {}
for fy, rid in ((2011, None), (2012, None)):
    pr = PR[(fy, 4)]
    q4, q4p = QTR[fy][fy][3], QTR[fy][fy - 1][3]
    m, m0 = pr["raw"]["op_m"] / q4 * 100, pr["raw"]["op_prior_m"] / q4p * 100
    pr["rev_later"] = {"published": SOURCES[TK_ID[fy]]["published"], "source": TK_ID[fy], "rev_m": q4, "rev_prior_m": q4p,
                       "sales_b": round(q4 / 1000, 3), "sales_pct": pct(q4p, q4), "margin": round(m, 2), "margin_prior": round(m0, 2),
                       "margin_bp": round((m - m0) * 100, 1),
                       "note": (f"Q4 {fy} operating revenue ${q4:,.0f}M vs ${q4p:,.0f}M from the FY{fy} 10-K's quarterly financial data "
                                f"({TK_ID[fy]}; the release prints no revenue)")}

for fy in (2009, 2010, 2011, 2012):
    pr, T = PR[(fy, 4)], T12[fy]
    basis, rec = BASIS[fy]
    eps = T["eps_op"][0] if basis == "operational" else T["eps_gaap"][0]
    infra1, infra0 = T["seg"]["Delivery"][0] + T["seg"]["Energy"][0], T["seg"]["Delivery"][1] + T["seg"]["Energy"][1]
    items = "; ".join(f"{lab} ${v:,.0f}M" for lab, v in ITEMS_Q4[fy])
    if basis == "operational":
        note = (f"{fy2(fy)} ${eps:.2f} operating from the Q4 {fy} release ({pr['source']}): every item it excludes is a one-off ({items}); "
                f"reported ${T['eps_gaap'][0]:.2f}; the 10-K replaces them")
    else:
        rtxt = "; ".join(f"{lab} (${v:,.0f}M: {RECURRING[lab]})" for lab, v in rec)
        note = (f"{fy2(fy)} ${eps:.2f} as reported from the Q4 {fy} release ({pr['source']}): the release's operating ${T['eps_op'][0]:.2f} also "
                f"removes {rtxt}, so the reported figure stands; the 10-K replaces them")
    a = {"fy": fy, "fy_label": fy2(fy), "eps_normalized": eps, "eps_basis": basis,
         "revenue_usd_b": round(T["rev"][0] / 1000, 3) if T["rev"] else None, "diluted_shares_m": T["shares"][0],
         "normalization_note": note, "restates": {},
         "sales_growth": pct(T["rev"][1], T["rev"][0]) if T["rev"] else None,
         "gen_pct": pct(T["seg"]["Generation"][1], T["seg"]["Generation"][0]), "infra_pct": pct(infra0, infra1),
         "gen_m": T["seg"]["Generation"][0], "infra_m": infra1,
         "carried_note": f"the pre-tax margin and tax rate for the EPS check stay the FY{fy - 1} 10-K's: the release prints no income statement",
         "raw": {"rev_m": T["rev"][::-1] if T["rev"] else None, "op_m": T["op_m"], "gen_m": [T["seg"]["Generation"][1], T["seg"]["Generation"][0]],
                 "infra_m": [infra0, infra1], "eps_op": T["eps_op"], "eps_gaap": T["eps_gaap"]}}
    if T["rev"]:
        m = T["op_m"][0] / T["rev"][0] * 100
        a["margin"] = round(m, 2)
        a["margin_note"] = (f"{fy2(fy)} operating earnings margin {m:.2f}%: operating earnings ${T['op_m'][0]:,.0f}M on operating revenue "
                            f"${T['rev'][0]:,.0f}M ({pr['source']})")
    else:
        a["margin"] = None
        a["margin_note"] = (f"{fy2(fy)} operating earnings margin n/r: the release prints operating earnings (${T['op_m'][0]:,.0f}M) but no revenue "
                            f"(the FY{fy - 1} 10-K's margin stays, display only)")
    if fy in TEST and TEST[fy]["distorted"]:
        t = TEST[fy]
        a["excluded"] = (f"{fy2(fy)} ${eps:.2f} excluded as distorted (the AAPL FY2002 test): the Q4 {fy} release's listed one-offs, "
                         f"${-t['one_offs_m']:,.0f}M after tax (" + "; ".join(f"{lab} ${v:,.0f}M" for lab, v in ITEMS_Q4[fy] if lab not in ("Other items",))
                         + f"), exceed its ${t['income_m']:,.0f}M reported net income; no filing prints the year's EPS excluding only them")
    elif fy in TEST:
        t = TEST[fy]
        a["test_note"] = (f"{fy2(fy)} kept: its listed one-offs, ${-t['one_offs_m']:,.0f}M after tax, are under its ${t['income_m']:,.0f}M "
                          "reported net income (the AAPL FY2002 test is not met)")
    pr["fy_actual"] = a

# a Q4 release's year-ago revenue that differs from the latest vintage's (Peoples recast): the release restates it until the 10-K
PR[(2010, 4)]["fy_actual"]["restates"] = {"revenue_usd_b": {"2009": round(T12[2010]["rev"][1] / 1000, 3)}}
assert T12[2010]["rev"][1] != SEL[2009][2009]["rev_m"] and T12[2009]["rev"][1] == 16290

# the two 8-Ks that revise a Q4 release's reported earnings before the 10-K (Virginia rate matters): the print's GAAP figures and, for a
# year on the as-reported basis, the year's EPS, from the 8-K's own date
REVISIONS = {(2009, 4): "0001193125-10-041832", (2010, 4): "0001193125-11-035560"}
for (fy, q), acc in REVISIONS.items():
    p8 = path(acc, "8-K__*.rows.txt")
    kit = path(acc, "EX-99.1__*.rows.txt") if fy == 2009 else path(acc, "EX-99.1__*.rows.txt")
    sid = source(acc, p8, f"Dominion 8-K (Item 2.02) of {FILINGS[acc][0]}: reported earnings revised for the Q4 {fy} release",
                 f"Q4 {fy} and FY{fy}: reported (GAAP) earnings and EPS revised; operating earnings unchanged")
    pr = PR[(fy, q)]
    if fy == 2009:
        wq = sent(p8, "On February 26, 2010, Dominion Resources, Inc. issued a press release announcing a reduction in reported earnings")
        # the revised 2009 figures, as the Q1 2010 release prints the year's table and the kit's quarter
        kt = [x for x in lines(kit) if "($0.01)" in x or "$(0.01)" in x or "2.17" in x]
        assert kt, "the revised kit must show the revised quarter and year"
        q_eps, y_eps, q_m, y_m = -0.01, 2.17, -9.0, 1287.0
        quote(kit, kt[0])
    else:
        wq = sent(p8, "Incorporating the impact of the reversal of the reserve for potential rate credits described above")
        q_eps, y_eps, q_m, y_m = 0.51, 4.76, 298.0, 2808.0
        assert TABS[(2011, 4)][2010]["total"][3] == -68.0       # the later release prints the revised quarter (298 = 366 - 68)
    rv = {"published": SOURCES[sid]["published"], "source": sid, "eps_gaap": q_eps, "gaap_m": q_m, "fy_eps_gaap": y_eps, "fy_gaap_m": y_m,
          "note": f"'{wq}' ({sid})"}
    if pr["eps_basis"] == "as-reported":
        rv["eps_q"] = q_eps
        e0 = pr["eps_q_prior"]
        rv["eps_pct"] = pct(e0, q_eps) if e0 > 0 else round(round((q_eps - e0) / abs(e0) * 100, 2), 1)
    if pr["fy_actual"]["eps_basis"] == "as-reported":
        rv["fy_eps"] = y_eps
    pr["revisions"] = [rv]
# the Q1 2010 release prints the revised 2009 quarter and year (as the 8-K states them)
_t9 = TABS[(2010, 1)][2009]
assert _t9["total"][3] == -383.0 and _t9["total"][4] == -655.0


# ── the history vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────────
OLD_V = {v["fy_label"]: v for v in old["history_vintages"]}
V8 = OLD_V["FY08"]
OPE_NEW = {2009: None, 2010: (T12[2010]["eps_op"][0], PR[(2010, 4)]["source"])}      # 2010: operating from the Q4 2010 release
# the later Q4 releases' table for 2010 (Schedule 3 of the Q4 2011 release) still prints operating $3.34 with every item a one-off
assert not recurring_in(TABS[(2011, 4)][2010], "YTD") and TABS[(2011, 4)][2010]["op"][-1] == 1971.0
OPS_YEARS = {int(y) for y, s in V8["eps_sources"].items() if int(y) < 2008}          # 2000-2007: operating (or GAAP 1997-1999) as published


def vintage(fy):
    yrs = list(range(fy - 9, fy + 1))
    eps, src, pub, rev, rsrc, sh, ssrc, spub = {}, {}, {}, {}, {}, {}, {}, {}
    for y in yrs:
        k = str(y)
        if y in OPS_YEARS:                         # the earlier years' operating (or 1997-1999 GAAP) figures, as the FY2008 vintage holds them
            eps[k], src[k] = V8["eps_normalized"][k], V8["eps_sources"][k]
            pub[k] = V8["eps_published"][k]
        elif y == 2010 and fy >= 2010:
            eps[k], src[k] = OPE_NEW[2010]
            pub[k] = SOURCES[src[k]]["published"]
        else:                                      # GAAP from continuing operations, the latest 10-K that reports it
            v = next(f_ for f_ in range(fy, 2008, -1) if f_ in SEL and y in SEL[f_])
            eps[k], src[k] = SEL[v][y]["eps"], TK_ID[v]
            pub[k] = SOURCES[src[k]]["published"]
        # revenue: the latest 10-K's Item 6, else carried from the latest earlier vintage
        v = next((f_ for f_ in range(fy, 2008, -1) if f_ in SEL and y in SEL[f_]), None)
        if v is not None:
            rev[k], rsrc[k] = round(SEL[v][y]["rev_m"] / 1000, 3), TK_ID[v]
        else:
            rev[k], rsrc[k] = V8["revenue_usd_b"][k], V8["revenue_sources"][k]
        v = next((f_ for f_ in range(fy, 2008, -1) if f_ in SHR and y in SHR[f_]), None)
        if v is not None:
            sh[k], ssrc[k] = SHR[v][y], TK_ID[v]
            spub[k] = SOURCES[TK_ID[v]]["published"]
        else:
            sh[k], ssrc[k], spub[k] = V8["diluted_shares_m"][k], V8["shares_sources"][k], V8["shares_published"][k]
    return eps, src, pub, rev, rsrc, sh, ssrc, spub


SEG_Q = {fy: quote(TK[fy], "Dominion manages its daily operations through three primary operating segments: DVP, Dominion Generation and Dominion Energy.") for fy in TENK}
MERCH_Q = {fy: quote(TK[fy], "Variability in earnings provided by Dominion’s merchant fleet relates to changes in market-based prices received for electricity and capacity.") for fy in TENK}
GHG_Q = {2009: quote(TK[2009], "There is no current economically viable technological solution to retro-fit existing fossil-fueled technology to capture and store GHG emissions."),
         2010: quote(TK[2010], "The focus is on new generation because there is no current economically viable technological solution to retro-fit existing fossil-fueled technology to capture and store GHG emissions."),
         2011: sent(TK[2011], "This strategy incorporates Dominion’s and Virginia Power’s efforts to voluntarily reduce GHG emissions"),
         2012: sent(TK[2012], "This strategy incorporates Dominion’s and Virginia Power’s efforts to voluntarily reduce GHG emissions")}
DIV_Q = {2009: sent(TK[2009], "In January 2010, Dominion’s Board of Directors declared dividends payable March 20, 2010 of 45.75 cents per share"),
         2010: sent(TK[2010], "The Board established an annual dividend rate of $1.97 per share of common stock"),
         2011: sent(TK[2011], "In 2012, the Board affirmed the dividend policy and established an annual dividend rate of $2.11 per share"),
         2012: sent(TK[2012], "In 2012, Dominion’s Board of Directors adopted a new dividend policy that raised its target payout ratio to 65-70%")}
DIV_A = {2009: 1.83, 2010: 1.97, 2011: 2.11, 2012: 2.25}
for fy in TENK:
    absent(TK[fy], "cyclical")
    absent(TK[fy], "cloud")
BUSINESS = ("Dominion Virginia Power (electric transmission and distribution, retail energy marketing), Dominion Energy (gas transmission, "
            "storage and distribution, Cove Point LNG{e}) and Dominion Generation (the utility and merchant generation fleets)")
EP = {2009: ", Appalachian E&P", 2010: "", 2011: "", 2012: ""}


def basis_txt(eps, src, fy):
    out = []
    for y, e in eps.items():
        y = int(y)
        if y in OPS_YEARS:
            out.append(f"{y} ${e:.2f} as the FY2008 vintage holds it ({src[str(y)]})")
        elif y == 2008:
            out.append(f"2008 ${e:.2f} GAAP from continuing operations ({src[str(y)]}): the operating figure also removes Peoples' and Hope's own earnings")
        elif y == 2009:
            out.append(f"2009 ${e:.2f} GAAP from continuing operations ({src[str(y)]}): the Q4 2009 release's operating $3.27 also removes Peoples' "
                       "own earnings and the decommissioning trusts' net gains (recurring)")
        elif y == 2010:
            out.append(f"2010 ${e:.2f} operating ({src[str(y)]}: its excluded items, the Appalachian E&P sale, the work force reduction program, "
                       "Peoples' discontinued operations, merchant impairments, the health care tax charge, the rate credit reserve, the interim tax "
                       "provision and other items, are one-offs)")
        elif y == 2011:
            out.append(f"2011 ${e:.2f} GAAP from continuing operations ({src[str(y)]}): the operating $3.05 also removes Kewaunee's own operating results")
        elif y == 2012:
            out.append(f"2012 ${e:.2f} GAAP from continuing operations ({src[str(y)]}; excluded as distorted, below): the operating $3.05 also removes "
                       "the merchant plants' own operating results")
    return "; ".join(out)


VINTAGES = []
OPM = {2009: (T12[2009]["op_m"][0], PR[(2009, 4)]["source"]), 2010: (T12[2010]["op_m"][0], PR[(2010, 4)]["source"]),
       2011: (T12[2011]["op_m"][0], PR[(2011, 4)]["source"]), 2012: (T12[2012]["op_m"][0], PR[(2012, 4)]["source"])}
for fy in TENK:
    eps, src, pub, rev, rsrc, sh, ssrc, spub = vintage(fy)
    st, g = STM[fy], GRP[fy]
    names = list(g[fy])
    cons = [n for n in names if "Consolidated" in n or "Total" in n][0]
    seg_cols = [n for n in names if n in ("DVP", "DominionGeneration", "Dominion Generation", "DominionEnergy", "Dominion Energy")]
    grp = []
    for n in seg_cols:
        nice = {"DVP": "Dominion Virginia Power", "DominionGeneration": "Dominion Generation", "DominionEnergy": "Dominion Energy"}.get(n, n)
        grp.append([nice, round(g[fy][n] / 1000, 3), pct(g[fy - 1][n], g[fy][n])])
    rest1 = g[fy][cons] - sum(g[fy][n] for n in seg_cols)
    rest0 = g[fy - 1][cons] - sum(g[fy - 1][n] for n in seg_cols)
    grp.append(["Corporate and eliminations", round(rest1 / 1000, 3), pct(rest0, rest1) if rest0 > 0 and rest1 > 0 else None])
    grp.sort(key=lambda x: -x[1])
    opm, opm_src = OPM[fy]
    r_last = rev[str(fy)] * 1000
    v = {
        "published": SOURCES[TK_ID[fy]]["published"],
        "sources": sorted(set([TK_ID[fy]] + list(src.values()) + list(rsrc.values()) + list(ssrc.values()) + [opm_src]), key=lambda s: int(s[1:])),
        "company": COMPANY, "exchange": "NYSE",
        "business_line": BUSINESS.format(e=EP[fy]),
        "fy_label": fy2(fy),
        "fiscal_year_ends": {str(y): f"{y}-12-31" for y in range(fy - 9, fy + 1)},
        "eps_normalized": eps, "eps_sources": src, "eps_published": pub,
        "normalization": ("EPS: the company's operating EPS where every item it excludes is a one-off, GAAP diluted EPS (from continuing "
                          "operations where reported) otherwise, each year from the latest filing public by the vintage that reports it: "
                          + basis_txt(eps, src, fy)),
        "revenue_usd_b": rev, "revenue_sources": rsrc,
        "diluted_shares_m": sh, "shares_sources": ssrc, "shares_published": spub,
        "shares_note": "diluted average shares, each year from the latest statement of income that reports it (earlier years as the FY2008 vintage holds them)",
        "prev_fy_margin": round(opm / r_last * 100, 2),
        "prev_fy_margin_note": f"{fy2(fy)} operating earnings margin {opm / r_last * 100:.2f}%: operating earnings ${opm:,.0f}M ({opm_src}) on operating revenue ${r_last:,.0f}M ({rsrc[str(fy)]})",
        "check_pretax_margin": round(st["pretax_m"] / r_last * 100, 2),
        "check_pretax_note": f"{fy2(fy)} income from continuing operations before income taxes ${st['pretax_m']:,.0f}M on ${r_last:,.0f}M ({TK_ID[fy]}; display only)",
        "tax_rate": round(st["tax_m"] / st["pretax_m"], 3),
        "tax_note": f"{fy2(fy)} income tax expense ${st['tax_m']:,.0f}M on pre-tax ${st['pretax_m']:,.0f}M ({TK_ID[fy]}; display only)",
        "prev_fy_sales_growth": pct(rev[str(fy - 1)], rev[str(fy)]),
        "prev_fy_gen_m": SEG[fy][fy]["Generation"], "prev_fy_gen_pct": pct(SEG[fy][fy - 1]["Generation"], SEG[fy][fy]["Generation"]),
        "prev_fy_infra_m": SEG[fy][fy]["Delivery"] + SEG[fy][fy]["Energy"],
        "prev_fy_infra_pct": pct(SEG[fy][fy - 1]["Delivery"] + SEG[fy][fy - 1]["Energy"], SEG[fy][fy]["Delivery"] + SEG[fy][fy]["Energy"]),
        "dividend_annual": DIV_A[fy], "dividend_note": f"'{DIV_Q[fy]}' ({TK_ID[fy]})",
        "cash_b": round(st["cash_m"] / 1000, 3), "fcf_b": round((st["ocf_m"] - st["capex_m"]) / 1000, 3), "fcf_label": fy2(fy),
        "fcf_note": f"net cash provided by operating activities ${st['ocf_m']:,.0f}M less plant construction and other property additions ${st['capex_m']:,.0f}M ({TK_ID[fy]})",
        "cash_return_text": f"repurchases of common stock ${st['rep_m']:,.0f}M and common dividends ${st['div_m']:,.0f}M in {fy} ({TK_ID[fy]} cash flows)",
        "groups": grp, "groups_basis": f"{fy2(fy)} total revenue from external customers by segment ({TK_ID[fy]}; Corporate and the adjustments and eliminations as the rest of the consolidated total)",
        "margin_signal_name": "Operating earnings margin",
        "why": (f"'{SEG_Q[fy]}' ({TK_ID[fy]}); '{MERCH_Q[fy]}' ({TK_ID[fy]}); no FY{fy} 10-K word 'cyclical' (asserted); among the "
                f"rules it faces: '{GHG_Q[fy]}' ({TK_ID[fy]})"),
    }
    if fy >= 2011:
        v["theme_note"] = f"the FY{fy} 10-K does not contain the word 'cloud' (asserted)"
    if fy == 2012:
        t = TEST[2012]
        v["eps_excluded"] = {"2012": (f"FY12 ${eps['2012']:.2f} from continuing operations ({TK_ID[2012]}) excluded as distorted (the AAPL FY2002 "
                                      f"test): the Q4 2012 release's listed one-offs, ${-t['one_offs_m']:,.0f}M after tax (the fossil fuel-fired merchant "
                                      "power stations' impairment, the Kewaunee shutdown, severe storms, the State Line and Salem Harbor discontinued "
                                      f"operations), exceed its ${t['income_m']:,.0f}M reported net income; no filing prints the year's EPS excluding only them")}
    VINTAGES.append(v)
f["history_vintages"] += VINTAGES
assert [v["eps_normalized"]["2009"] for v in VINTAGES] == [2.17, 2.13, 2.13, 2.15]
assert [v["eps_normalized"].get("2010") for v in VINTAGES] == [None, 3.34, 3.34, 3.34]
assert [v["eps_normalized"].get("2011") for v in VINTAGES[2:]] == [2.45, 2.49]


# ── the guides: operating EPS ranges (the operating measure from each year's first reconciliation that leaves a recurring item out:
# 'basis_statements'), each from the filing that states it ─────────────────────────────────────────────────────────────────────────
GUIDES = []


def guide(fy, sid, doc, lo, hi, p, text, basis):
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_lo": lo, "eps_hi": hi,
                   "display": "'" + quote(p, text) + "'", "basis": basis})


B_OP = "operating earnings, as published (no reconciliation of the year's operating earnings public on its date shows a recurring item left out)"
B_REC = "operating earnings (the year's reconciliation leaves a recurring item out: see the basis statement)"
G = [(2010, (2009, 4), "Company affirms 2010 operating earnings guidance of $3.20 to $3.40 per share", 3.20, 3.40, B_OP),
     (2010, (2010, 1), "Company affirms 2010 operating earnings guidance of $3.20 to $3.40 per share", 3.20, 3.40, B_OP),
     (2010, (2010, 2), "Company increases 2010 operating earnings guidance range to $3.25 to $3.40 per share", 3.25, 3.40, B_OP),
     (2010, (2010, 3), "Company increases 2010 operating earnings guidance range to $3.30 to $3.40 per share", 3.30, 3.40, B_OP),
     (2011, (2010, 3), "The operating earnings forecast for 2011 remains unchanged at $3.00 to $3.30 per share.", 3.00, 3.30,
      "operating earnings (an outlook for the year after the current one)"),
     (2011, (2010, 4), "Company affirms 2011 operating earnings guidance of $3.00 to $3.30 per share", 3.00, 3.30, B_OP),
     (2011, (2011, 1), "Company affirms 2011 operating earnings guidance of $3.00 to $3.30 per share", 3.00, 3.30, B_REC),
     (2011, (2011, 2), "Company affirms 2011 operating earnings guidance of $3.00 to $3.30 per share", 3.00, 3.30, B_REC),
     (2011, (2011, 3), "Company narrows 2011 operating earnings guidance to $3.05 to $3.20 per share", 3.05, 3.20, B_REC),
     (2012, (2011, 4), "Company introduces 2012 operating earnings guidance of $3.10 to $3.35 per share", 3.10, 3.35, B_OP),
     (2012, (2012, 1), "Company affirms 2012 operating earnings guidance of $3.10 to $3.35 per share", 3.10, 3.35, B_REC),
     (2012, (2012, 2), "Company affirms 2012 operating earnings guidance of $3.10 to $3.35 per share", 3.10, 3.35, B_REC),
     (2013, (2012, 4), "Company affirms 2013 operating earnings guidance of $3.20 to $3.50 per share", 3.20, 3.50, B_OP),
     (2013, (2013, 1), "Company affirms 2013 operating earnings guidance of $3.20 to $3.50 per share", 3.20, 3.50, B_REC),
     (2013, (2013, 2), "Company affirms 2013 operating earnings guidance of $3.20 to $3.50 per share", 3.20, 3.50, B_REC),
     (2013, (2013, 3), "Company affirms 2013 operating earnings guidance of $3.20 to $3.50 per share", 3.20, 3.50, B_REC)]
for fy, k, text, lo, hi, basis in G:
    guide(fy, REL_ID[k], f"Dominion Q{k[1]} {k[0]} earnings release", lo, hi, REL_P[k], text, basis)
# the 8-Ks that state a guide: the revision 8-Ks of 2010-02-26 and 2011-02-14, the investor meetings 8-K of 2012-03-07, the 8-K of
# 2012-04-03 (the first-quarter call date, weather and the year) and the 8-K of 2013-09-23 (Item 7.01)
_k10 = path(REVISIONS[(2009, 4)], "EX-99.1__*.rows.txt")
_s10 = [s for s, v in SOURCES.items() if v["accession"] == REVISIONS[(2009, 4)]][0]
guide(2010, _s10, "Dominion 8-K of 2010-02-26", 3.20, 3.40, _k10, "Company affirms 2010 operating earnings guidance of $3.20 to $3.40 per share", B_OP)
_k11 = path(REVISIONS[(2010, 4)], "8-K__*.rows.txt")
_s11 = [s for s, v in SOURCES.items() if v["accession"] == REVISIONS[(2010, 4)]][0]
_pk11 = path(REVISIONS[(2010, 4)], "EX-99.1__*.rows.txt")
guide(2011, _s11, "Dominion 8-K of 2011-02-14", 3.00, 3.30, _pk11, "Dominion is affirming its 2011 operating earnings guidance in the range of $3.00 to $3.30 per share", B_OP)
for acc, doc, text, fy, lo, hi in (("0000715957-12-000007", "Dominion 8-K of 2012-03-07 (Item 7.01)",
                                    "the Company will affirm its prior operating earnings guidance range of $3.10 to $3.35 per share for 2012", 2012, 3.10, 3.35),
                                   ("0000715957-12-000010", "Dominion 8-K of 2012-04-03 (Item 2.02)",
                                    "Management still expects full-year 2012 operating earnings to be between $3.10 and $3.35 per share.", 2012, 3.10, 3.35),
                                   ("0000715957-13-000053", "Dominion 8-K of 2013-09-23 (Item 7.01)",
                                    "The company also affirms its operating earnings guidance for the full year 2013 of $3.20 to $3.50 per share.", 2013, 3.20, 3.50)):
    pp = path(acc, "8-K__*.rows.txt") if acc != "0000715957-12-000010" else path(acc, "EX-99*.rows.txt")
    sid = source(acc, pp, f"Dominion 8-K {doc[-11:]} of {FILINGS[acc][0]}", f"affirms the {fy} operating earnings guidance")
    pub = SOURCES[sid]["published"]
    guide(fy, sid, doc, lo, hi, pp, text, B_OP if pub < {2012: PR[(2012, 1)]["published"], 2013: PR[(2013, 1)]["published"]}[fy] else B_REC)
GUIDES.sort(key=lambda g: (g["published"], g["fy"]))
f["guides"] += GUIDES

# the basis statements: the first release whose reconciliation of a year's operating earnings shows a recurring item with a nonzero
# year-to-date figure (from it, the year's operating guidance is not the company's figure excluding only one-offs and no GAAP range is
# published, so the last full year's EPS stands: the rollover rule, the 2008-2009 'basis_statements')
BASIS_STATEMENTS = []
for fy in (2010, 2011, 2012, 2013):
    first = next(((k, rec) for k in sorted(TABS) if k[0] == fy for rec in [recurring_in(TABS[k][fy], "YTD")] if rec), None)
    if first is None:
        continue
    k, rec = first
    bullets = {"Kewaunee operations": {2011: "$19 million net loss from operations at our Kewaunee nuclear merchant power station.",
                                       2012: "$2 million net benefit from operations at our Kewaunee nuclear merchant power station, which is being marketed for sale."},
               "Net gain in nuclear decommissioning trust funds": {2012: "$5 million net gain related to our investments in nuclear decommissioning trust funds.",
                                                                    2013: "$20 million net gain related to our investments in nuclear decommissioning trust funds."}}
    qs = [quote(REL_P[k], bullets[n][fy]) for n, _ in rec]
    what = " and ".join({"Kewaunee operations": "Kewaunee's own operating results",
                         "Net gain in nuclear decommissioning trust funds": "the decommissioning trusts' net gains (a recurring mark)"}[n] for n, _ in rec)
    BASIS_STATEMENTS.append({"fy": fy, "published": PR[k]["published"], "source": PR[k]["source"], "quote": " ".join(qs), "what": what,
                             "note": (f"the {PR[k]['quarter']} release's reconciliation of {fy} operating earnings leaves out "
                                      + "; ".join(f"{n} (${v:.0f}M year to date: {RECURRING[n]})" for n, v in rec)
                                      + ": the operating range is not the company's figure excluding only one-offs and no GAAP range is "
                                        "published; the last full year's EPS stands (the rollover rule)")})
assert [(b["fy"], b["published"]) for b in BASIS_STATEMENTS] == [(2011, PR[(2011, 1)]["published"]), (2012, PR[(2012, 1)]["published"]),
                                                                  (2013, PR[(2013, 1)]["published"])], BASIS_STATEMENTS
# 2010: the Q2 2010 release lists the trusts' net gains for 2010 at $0 year to date ($12M and $(12)M), and later releases fold them into
# other items, so no statement concerns 2010 (asserted)
assert TABS[(2010, 2)][2010]["rows"]["Net gains (losses) in nuclear decommissioning trust funds"] == [12.0, -12.0, None, None, 0.0]
f["basis_statements"] += BASIS_STATEMENTS

# ── dividends: the annual rate each Q4 release states, a quarter of it ────────────────────────────────────────────────────────────────
DQ = {(2009, 4): ("The board also set a 2010 dividend rate of $1.83 per share of common stock, up from $1.75 per share in 2009, a 4.6 percent increase.", 1.83),
      (2010, 4): ("The Board established an annual dividend rate for 2011 of $1.97 per share of common stock, up from $1.83 per share in 2010, a 7.7 percent increase.", 1.97),
      (2011, 4): ("established an annual dividend rate for 2012 of $2.11 per share of common stock, up from $1.97 per share in 2011, a 7 percent increase.", 2.11),
      (2012, 4): ("The board also set a 2013 dividend rate of $2.25 per share of common stock, up from $2.11 per share in 2012, or a 6.6 percent increase.", 2.25)}
for k, (text, a) in DQ.items():
    f["dividends"].append({"published": PR[k]["published"], "source": PR[k]["source"], "quarterly": round(a / 4, 4),
                           "note": f"'{quote(REL_P[k], text)}' ({PR[k]['source']}): ${a:.2f} a year, ${a / 4:.4f} a quarter"})

f["prints"] += PRINTS

# ── the 8-Ks read that add nothing (text in the README): Kewaunee (2012-10-22), the marketing of three merchant plants (2012-09-06) ──
quote(path("0000715957-12-000026", "8-K__*.rows.txt"), "As a result of this decision, Dominion will recognize estimated after-tax charges of $281 million, which will be reported in third quarter 2012 earnings.")
quote(path("0000715957-12-000021", "8-K__*.rows.txt"), "announced its decision to market the following merchant generation facilities for sale:")

# ── checks and write ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
for k, v in old.items():                     # every earlier fact unchanged
    if isinstance(v, list):
        assert f[k][:len(v)] == v, k
    elif k != "sources":
        assert f[k] == v, k
assert all(f["sources"][s] == old["sources"][s] for s in old["sources"])
f["_doc"] = old["_doc"] + (" The 2010-2013 facts were appended by retro/generators/d/gen_d_1013.py (every earlier fact asserted unchanged; "
                           "retro/README.md, 'D 2010-2013'): from Q3 2011 a print's operating revenue is its same-day 10-Q's, a Q4 print's the "
                           "next 10-K's quarterly data from that 10-K's date ('rev_later'); two 8-Ks revise a Q4 release's reported earnings "
                           "('revisions'); a year excluded as distorted is in 'eps_excluded' and a Q4 print's 'excluded'.")
f["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][1:])))
out = A.out or os.path.join(REPO, "retro", "facts", "D.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_d_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, {len(SOURCES)} sources; "
      f"checklist {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
for p in PRINTS:
    print(p["quarter"], p["published"], p["eps_basis"], p["eps_q"], p["eps_q_prior"], p["sales_pct"], p["margin_bp"], p["gen_pct"], p["infra_pct"],
          p.get("fy_actual", {}).get("eps_normalized"), p.get("fy_actual", {}).get("excluded", "")[:30])
