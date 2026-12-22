#!/usr/bin/env python3
"""Extend retro/facts/D.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is unchanged.

The discipline of the 2008-2013 sheet (gen_d.py, gen_d_1013.py; retro/README.md, "D", "D 2010-2013", "D 2014-2017"): every raw figure from
its own row by label, every growth rate, margin and margin change computed, every quoted sentence asserted present in its own filing, and
a verbatim checklist written. Run (the downloads, CIK 715957):

    python3 retro/tools/edgar.py index 715957 <dir>
    python3 retro/tools/edgar.py fetch 715957 <dir> --from 2014-01-01 --to 2017-12-31 --forms 10-K 10-K/A 10-Q 8-K 8-K/A
    python3 -I retro/generators/d/gen_d_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/D.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_d_1417.json

--facts-in is the 2008-2013 sheet (default: retro/facts/D.json, which must then hold no fact published in 2014 or later; the generator
refuses a sheet that already holds one). What it appends: four history vintages (the FY2013-FY2016 10-Ks, each the ten fiscal years to
the latest one; the years a 10-K's five-year data no longer print carried from the latest earlier vintage, as published there); the
sixteen earnings releases of Q4 2013 to Q3 2017 (each a print, the Q4 ones with their full year until the 10-K). A print's operating
revenue: the release's own statement of income from Q2 2016 (the releases print one again); before it the 10-Q's statement of income,
from the print's own date where the 10-Q was public that day ('rev_source') and from the 10-Q's date where it came later ('rev_later'),
and a Q4 print's from the next 10-K's quarterly data from the 10-K's own date ('rev_later'). The reconciliations of operating to reported
earnings are after-tax tables to Q1 2016 and pre-tax tables with a tax line from Q2 2016 (both read from the HTML, each item in its column,
the items summed to the table's totals). Every operating EPS guide of the range; the dates from which a release's reconciliation shows that
a year's operating measure leaves a recurring item out ('basis_statements'); the dividend rates; each vintage's reading of every live theme
on its own 10-K's words ('theme_note', 'theme_reads', and from the FY2016 10-K the ENERGY_TRANSITION watch-list quotes); and the 2017
change of the company's name ('company_names'). Extending it (2018 on): a gen_d_1821.py that reads this sheet, asserts every fact to 2017
unchanged and appends (the same pattern).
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
_ap.add_argument("--facts-in", help="the 2008-2013 fact sheet to extend (default retro/facts/D.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/D.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_d_1417.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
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


assert max(_dates(old)) < START, "the input sheet already holds a fact published in 2014 or later"
f = copy.deepcopy(old)
SOURCES = f["sources"]
NEXT = [max(int(k[1:]) for k in SOURCES) + 1]          # D61 on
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
    return FOOT.sub("", cell.strip().rstrip("*")).strip()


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



# ── the reconciliations from Q2 2016: pre-tax tables with a tax line, read from the HTML ───────────────────────────────────────────────
HDR = re.compile(r"([1-4]Q\d\d|YTD \d{4})(?: \d)?")


def ytd_tables_new(p):
    """The Q2 2016-on reconciliation tables: {year: {"cols", "pre": {label: [pre-tax figure or None per column]}, "tax": {...},
    "pre_main", "tax_main", "reported", "op"}}. A figure sits in the header column nearest its cell (a '(' fragment joined to its ')'
    cell, '$' cells dropped); the detail rows sum to the main block's pre-tax and income tax lines in every column, and reported earnings
    plus both lines equal operating earnings (the alignment checks)."""
    rs = html_rows(p)
    out = {}
    i = 0
    while i < len(rs):
        r = rs[i]
        if r and any(c.startswith("(millions, except per share amounts)") for c in r) and any(HDR.fullmatch(c) and c.startswith("YTD") for c in r):
            hdr = {j: HDR.fullmatch(c).group(1) for j, c in enumerate(r) if HDR.fullmatch(c)}
            year = int(next(c for c in hdr.values() if c.startswith("YTD"))[4:])
            cols = sorted(hdr)

            def vals(cells, cols=cols):
                toks = []
                for k2, c in enumerate(cells):
                    c = c.strip().replace("$", "").strip()
                    if c and c != ")" and re.fullmatch(r"\(?[\d,.]+\)?|-|—", c):
                        toks.append((k2, c + (")" if c.startswith("(") and not c.endswith(")") else "")))
                o = [None] * len(cols)
                for t_i, t in toks:
                    j = min(range(len(cols)), key=lambda n: (abs(cols[n] - t_i), cols[n] > t_i))
                    assert o[j] is None, (p, cells, cols)
                    o[j] = num(t)
                return o
            tab = {"cols": [hdr[j] for j in cols], "pre": {}, "tax": {}}
            k = i + 1
            while k < len(rs):
                cells = rs[k]
                lab = next((c for c in cells if c and not re.fullmatch(r"[\$\(\)\d,.\s\-—]+", c)), "")
                if lab.startswith("Reported earnings") and "per share" not in lab:
                    tab["reported"] = vals(cells)
                elif lab.startswith("Operating earnings") and "per share" not in lab:
                    tab["op"] = vals(cells)
                elif lab.startswith("Pre-tax loss (income)"):
                    tab["pre_main"] = vals(cells)
                elif lab.startswith("Income tax"):
                    tab["tax_main"] = vals(cells)
                elif lab.startswith("Operating earnings per share"):
                    break
                k += 1
            while k < len(rs) and not (any(HDR.fullmatch(c) and c.startswith("YTD") for c in rs[k])
                                       and not any(c.startswith("(millions") for c in rs[k])):
                k += 1
            dh = {j: HDR.fullmatch(c).group(1) for j, c in enumerate(rs[k]) if HDR.fullmatch(c)}
            dcols = sorted(dh)
            assert [dh[j] for j in dcols] == tab["cols"], (p, year, dh, tab["cols"])
            k += 1
            sect = None
            while k < len(rs):
                cells = rs[k]
                lab = next((c for c in cells if c and not re.fullmatch(r"[\$\(\)\d,.\s\-—]+", c)), "")
                lab = label_of(lab).replace("*", "").strip()
                if cells[0].strip() in ("2)", "*") or lab.startswith(("YTD EPS", "Income taxes for individual", "Schedule", "2)",
                                                                       "Reported earnings", "(millions", "•", "·")):
                    break
                if lab.startswith("Pre-tax loss (income)"):
                    sect = "pre"
                elif lab.startswith("Income tax"):
                    sect = "tax"
                elif lab:
                    v = vals(cells, dcols)
                    if any(x is not None for x in v):
                        tab[sect][lab] = v
                k += 1
            for sect in ("pre", "tax"):
                for c in range(len(tab["cols"])):
                    tot = tab[sect + "_main"][c]
                    if tot is None:
                        assert all(v[c] is None for v in tab[sect].values()), (p, year, sect, c)
                        continue
                    assert abs(sum(v[c] or 0 for v in tab[sect].values()) - tot) < 1.5, (p, year, sect, c, tab[sect], tot)
            for c in range(len(tab["cols"])):
                if tab["op"][c] is not None:
                    assert abs(tab["reported"][c] + tab["pre_main"][c] + tab["tax_main"][c] - tab["op"][c]) < 1.5, (p, year, c)
            assert year not in out, (p, year)
            CHECK.setdefault(p, [])
            out[year] = tab
            i = k
        i += 1
    return out


def tables(p, new):
    """Either format as {year: {"cols", "rows": {label: figures}, "op", "kind"}}: the after-tax items (a charge negative) to Q1 2016, the
    pre-tax items and tax lines (a charge positive, 'loss (income)') from Q2 2016."""
    if not new:
        t = ytd_tables(p)
        return {y: {"cols": v["cols"], "rows": v["rows"], "op": v["op"], "kind": "after-tax"} for y, v in t.items()}
    t = ytd_tables_new(p)
    return {y: {"cols": v["cols"], "rows": {**v["pre"], **v["tax"]}, "op": v["op"], "kind": "pre-tax", "reported": v["reported"],
                "pre": v["pre"], "tax": v["tax"]} for y, v in t.items()}


# items of the reconciliations that are a business's own recurring results or a recurring mark: a measure that leaves them out is not the
# company's figure excluding only one-offs (the Peoples reading of 2008-2009; the NEE 2008-2009 reading of decommissioning-fund marks;
# retro/README.md, "D 2010-2013"). Unchanged in kind for 2014-2017; one new label for the trusts' gains (Q1 2017 on).
RECURRING = {
    "Net gain in nuclear decommissioning trust funds": "the net gains on the nuclear decommissioning trusts' investments, booked every year (a recurring mark)",
    "Net gain on NDT funds": "the net gains on the nuclear decommissioning trusts' investments, booked every year (a recurring mark)",
    "Kewaunee power station": "the Kewaunee nuclear merchant power station's charges together with its operating results (its 1Q12 figure is the 'Kewaunee operations' of the Q1 2012 release)",
    "Fossil fuel-fired merchant power stations": "the three fossil fuel-fired merchant power stations' impairment together with their operating results (its 3Q12 figure is the 'Brayton Point, Kincaid, Elwood operations' of the Q3 2012 release)",
}
# the one-offs, each a listed charge, gain, write-off, settlement, exit, storm, discontinued operation, acquisition cost or tax item (the
# kinds read as one-offs in 2000-2013); the ash pond closure charges (2014, 2015, 2016) recur as a type but each is a listed charge for a
# rule's or settlement's future closure costs, as the Dominion Capital charges and NUG buyouts were read in 2008
ONE_OFF = {"Discontinued operations - Brayton Point & Kincaid", "Discontinued operations - State Line & Salem Harbor",
           "Gas infrastructure & repositioning", "Impact of Virginia Power biennial review order", "Impact of Virginia Power biennial review",
           "O&M expense reduction initiative", "ARO revision", "Other items", "Other", "Severe storms",
           "Producer Services repositioning", "Goodwill write-off at unregulated electric retail", "North Anna and offshore wind facilities",
           "Charges associated with liability management exercise", "Future ash pond closure costs",
           "Future ash pond and landfill closure costs", "Future ash ponds and landfill closure costs", "Write-off of deferred fuel costs",
           "Organizational design initiative", "Questar transaction and transition costs", "Questar transition and integration costs",
           "Hurricane Matthew costs", "Regulatory asset write-off", "Divestiture tax settlement",
           "Deferred taxes refundable to utility customers",
           # the tax line of the pre-tax tables: the tax effect of the items above (not an item of its own)
           "Tax effect of above adjustments to reported earnings", "Tax impact of above adjustments to reported earnings"}


def classify(tab):
    for lab in tab["rows"]:
        assert lab in RECURRING or lab in ONE_OFF, ("an item the generator has not read", lab)


def recurring_in(tab, col):
    """The recurring items with a nonzero figure in column `col` (a quarter label or 'YTD'), as published (after-tax to Q1 2016, pre-tax
    'loss (income)' from Q2 2016)."""
    j = [k for k, c in enumerate(tab["cols"]) if c == col or (col == "YTD" and c.startswith("YTD"))]
    assert len(j) == 1, (col, tab["cols"])
    return [[lab, v[j[0]]] for lab, v in tab["rows"].items() if lab in RECURRING and v[j[0]]]


def one_offs_ytd(tab):
    assert tab["kind"] == "after-tax"
    return sum(v[-1] or 0 for lab, v in tab["rows"].items() if lab in ONE_OFF)


# ── the history vintages: the FY2013-FY2016 10-Ks ─────────────────────────────────────────────────────────────────────────────────
TENK = {2013: "0001193125-14-073496", 2014: "0001193125-15-067777", 2015: "0001193125-16-480850", 2016: "0001193125-17-060413"}
TK, TK_ID = {}, {}
for fy, acc in TENK.items():
    p = path(acc, "10-K__*.rows.txt")
    TK[fy] = p
    TK_ID[fy] = source(acc, p, f"Dominion Resources, Inc. FY{fy} Form 10-K",
                       f"FY{fy} annual report: selected financial data, consolidated statements of income and cash flows, the segment tables, "
                       "the quarterly financial data, Item 1 and Item 1A")


def selected(fy):
    """Item 6's five-year selected data: {year: {rev_m, inc_m, eps}}: operating revenue, income from continuing operations and its diluted
    EPS."""
    p = TK[fy]
    s = [i for i, x in enumerate(lines(p)) if x == "Item 6. Selected Financial Data"][-1]
    yrs_line = next(x for x in lines(p)[s:s + 6] if x.startswith("Year Ended December 31"))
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
assert {y: SEL[2013][y]["eps"] for y in SEL[2013]} == {2013: 3.09, 2012: 2.49, 2011: 2.55, 2010: 5.18, 2009: 2.19}, SEL[2013]
assert {y: SEL[2016][y]["eps"] for y in SEL[2016]} == {2016: 3.44, 2015: 3.20, 2014: 2.24, 2013: 3.09, 2012: 2.49}, SEL[2016]


def shares(fy):
    p = TK[fy]
    lab = next(x.split(" |")[0] for x in lines(p) if x.startswith("Average shares of common stock outstanding") and "iluted" in x.split(" |")[0])
    v = row(p, lab, 0, 3)
    return {fy - k: v[k] for k in range(3)}


SHR = {fy: shares(fy) for fy in TENK}


def segments(fy):
    """The MD&A table of each segment's contribution to net income: {year: {segment: $M}} for three years."""
    p = TK[fy]
    s = next(i for i, x in enumerate(lines(p)) if label_of(x.split(" |")[0]) in ("Dominion Generation", "DVP", "Dominion Energy")
             and len(x.split("|")) == 7 and re.fullmatch(r"[\d,]+", x.split("|")[1].strip()))
    hdr = next(lines(p)[k] for k in range(s - 6, s) if lines(p)[k].startswith("Year Ended"))
    CHECK.setdefault(p, []).append(hdr)
    names = {"Dominion Generation": "Generation", "Dominion Energy": "Energy", "DVP": "Delivery"}
    out = {fy - k: {} for k in range(3)}
    for k in range(s - 3, s + 4):
        c = [x.strip() for x in lines(p)[k].split("|")]
        c[0] = label_of(c[0])
        if c[0] in names and len(c) == 7:
            v = [num(x) for x in c[1:]]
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
    s = [i for i, x in enumerate(lines(p)) if x == "Consolidated Statements of Income"][0]
    pti_lab = next(x.split(" |")[0] for x in lines(p)[s:s + 30] if x.startswith(("Income from continuing operations including noncontrolling interests before income tax",
                                                                     "Income from operations including noncontrolling interests before income tax")))
    pti = row(p, pti_lab, s, 3)
    tax = row(p, "Income tax expense", s, 3)
    c0 = [i for i, x in enumerate(lines(p)) if x == "Consolidated Statements of Cash Flows"][0]
    ocf = row(p, ["Net cash provided by operating activities", "Net cash provided by (used in) operating activities"], c0, 3)
    cap = row(p, ["Plant construction and other property additions", "Plant construction and other property additions (including nuclear fuel)"], c0, 3)
    has_rep = any(x.startswith("Repurchase of common stock |") for x in lines(p)[c0:c0 + 90])
    rep = row(p, "Repurchase of common stock", c0, 3) if has_rep else [0.0]      # no repurchase line from the FY2014 10-K
    iss = row(p, "Issuance of common stock", c0, 3)
    div = row(p, "Common dividend payments", c0, 3)
    cash = row(p, ["Cash and cash equivalents at end of year", "Cash and cash equivalents at end of year(1)", "Cash and cash equivalents at end of year(2)"], c0, 3)
    return {"pretax_m": pti[0], "tax_m": tax[0], "ocf_m": ocf[0], "capex_m": -cap[0], "rep_m": -rep[0], "iss_m": iss[0], "div_m": -div[0],
            "cash_m": cash[0]}


STM = {fy: stmt(fy) for fy in TENK}


def groups(fy):
    """The segment note: total revenue from external customers by segment for the year and the year before."""
    p = TK[fy]
    i0 = [k for k, x in enumerate(lines(p)) if x.startswith("Total revenue from external customers |")]
    hdr = next(lines(p)[k] for k in range(i0[0] - 12, i0[0])[::-1] if lines(p)[k].startswith("Year Ended December 31, |"))
    CHECK.setdefault(p, []).append(hdr)
    names = [re.sub(r"(\(\d\))+$", "", n.strip()).strip() for n in hdr.split("|")[1:]]
    out = {}
    for j, y in ((0, fy), (1, fy - 1)):
        assert str(y) in " ".join(lines(p)[i0[j] - 14:i0[j] + 1]), (fy, y)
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


QTR = {fy: quarterly(fy) for fy in (2013, 2014, 2015)}


# ── the earnings releases of Q4 2013 to Q3 2017 ────────────────────────────────────────────────────────────────────────────────────
# (quarter, release accession, revenue source: a 10-Q accession, "10-K" for a Q4 print before Q4 2016, or "release" from Q2 2016)
RELEASES = [((2013, 4), "0000715957-14-000005", "10-K"), ((2014, 1), "0000715957-14-000012", "0001193125-14-171734"),
            ((2014, 2), "0000715957-14-000020", "0001193125-14-287078"), ((2014, 3), "0000715957-14-000029", "0001193125-14-394022"),
            ((2014, 4), "0000715957-15-000005", "10-K"), ((2015, 1), "0000715957-15-000014", "0001193125-15-170979"),
            ((2015, 2), "0000715957-15-000025", "0001193125-15-280118"), ((2015, 3), "0000715957-15-000030", "0001193125-15-363617"),
            ((2015, 4), "0000715957-16-000036", "10-K"), ((2016, 1), "0000715957-16-000040", "0001193125-16-579092"),
            ((2016, 2), "0001603286-16-000012", "release"), ((2016, 3), "0001193125-16-752307", "release"),
            ((2016, 4), "0000715957-17-000007", "release"), ((2017, 1), "0000715957-17-000016", "release"),
            ((2017, 2), "0001193125-17-245056", "release"), ((2017, 3), "0000715957-17-000030", "release")]
NEW_FMT = {(2016, 2), (2016, 3), (2016, 4), (2017, 1), (2017, 2), (2017, 3)}
NEXTP = {1: "Q2 {y} print (late July or early August)", 2: "Q3 {y} print (late October or early November)",
         3: "Q4 {y} print (late January or early February)", 4: "Q1 {y1} print (late April or early May)"}
# Schedule 1's segment lines: the segments renamed in 2017 (the Q2 2017 release: "Dominion Energy changed the names of its principal
# operating segments to Power Delivery, Power Generation and Gas Infrastructure from Dominion Virginia Power, Dominion Generation and
# Dominion Energy, respectively"), the same segments
SEGS = {"Delivery": ("Dominion Virginia Power", "Power Delivery"), "Energy": ("Dominion Energy", "Gas Infrastructure"),
        "Generation": ("Dominion Generation", "Power Generation")}


def sched1(p, block=0):
    """Schedule 1's three-month block (block=0) or twelve-month block (block=1, the Q4 releases): segment earnings, operating and
    reported earnings ($M), operating and reported EPS, shares; the segment names as printed."""
    s = findp(p, "Schedule 1")
    if block:
        s = findp(p, "(millions, except earnings per share) | Twelve months ended", s)
    nxt = [k for k in range(s + 3, len(lines(p))) if lines(p)[k].startswith(("(millions, except earnings per share) |", "Schedule 2", "1) |"))]
    end = nxt[0]
    e = findp(p, "Earnings Per Share (EPS)", s)
    assert e < end
    seg, names = {}, {}
    for k, v in SEGS.items():
        for name in v:
            hit = [x for x in lines(p)[s:e] if label_of(x.split(" |")[0]).rstrip("*").strip() == name]
            if hit:
                seg[k] = row(p, hit[0].split(" |")[0], s, 3, e)
                names[k] = name
                break
        assert k in seg, (p, k)
    op = row(p, "OPERATING EARNINGS", s, 3, e)
    gaap = row(p, ["GAAP EARNINGS", "REPORTED EARNINGS"], s, 3, e, foot=True)
    sh_line = next(x for x in lines(p)[s:end] if x.startswith("Common Shares Outstanding (average, diluted)"))
    CHECK.setdefault(p, []).append(sh_line)
    sh = [num(c) for c in sh_line.split("|")[1:] if c.strip()]
    ope = row(p, "OPERATING EARNINGS", e, 3, end)
    gpe = row(p, ["GAAP EARNINGS", "REPORTED EARNINGS"], e, 3, end, foot=True)
    return {"seg": {k: v[:2] for k, v in seg.items()}, "names": names, "op_m": op[:2], "gaap_m": gaap[:2],
            "shares": sh[:2], "eps_op": ope[:2], "eps_gaap": gpe[:2]}


def stmt_rev(p, cols):
    """The release's own consolidated statement of income (Q2 2016 on): operating revenue, the quarter and the year-ago quarter (and, for
    a Q4 release, the twelve months: cols=4)."""
    s = [i for i, x in enumerate(lines(p)) if "CONSOLIDATED STATEMENTS OF INCOME" in x.upper()][0]
    v = row(p, "Operating Revenue", s, cols, s + 12)
    return v


REL_P, REL_ID, TABS, PRINTS = {}, {}, {}, []
TENQ_ID = {}
for (fy, q), acc, revsrc in RELEASES:
    p = path(acc, "EX-99*.rows.txt")
    REL_P[(fy, q)] = p
    label = f"Q{q} {fy}"
    new = (fy, q) in NEW_FMT
    sid = source(acc, p, f"Dominion {label} earnings release (8-K, Item 2.02, exhibit 99)",
                 f"{label}: Schedule 1's segment and consolidated operating earnings and EPS, reported (GAAP) earnings and EPS, the diluted "
                 f"share count{', the statement of income (operating revenue)' if revsrc == 'release' else ''}, and the reconciliations of "
                 "operating to reported earnings")
    REL_ID[(fy, q)] = sid
    s1 = sched1(p)
    tabs = tables(p, new)
    assert set(tabs) == {fy, fy - 1}, (label, sorted(tabs))
    for t_ in tabs.values():
        classify(t_)
    TABS[(fy, q)] = tabs
    cur_col, ago_col = f"{q}Q{fy % 100:02d}", f"{q}Q{(fy - 1) % 100:02d}"
    rec_now, rec_ago = recurring_in(tabs[fy], cur_col), recurring_in(tabs[fy - 1], ago_col)
    jq = tabs[fy]["cols"].index(cur_col)
    assert tabs[fy]["op"][jq] == s1["op_m"][0], (label, tabs[fy]["op"], s1["op_m"])
    operational = not rec_now and not rec_ago
    day, filed = published(acc)
    rel_time = filed.split("(")[1].rstrip(")")
    seg = s1["seg"]
    infra1, infra0 = seg["Delivery"][0] + seg["Energy"][0], seg["Delivery"][1] + seg["Energy"][1]
    eq, ep = (s1["eps_op"] if operational else s1["eps_gaap"])
    epct = pct(ep, eq) if ep > 0 else round(round((eq - ep) / abs(ep) * 100, 2), 1)
    renamed = s1["names"]["Delivery"] == "Power Delivery"
    raw = {"rev_m": None, "rev_prior_m": None, "gen_m": seg["Generation"][0], "gen_prior_m": seg["Generation"][1],
           "infra_m": infra1, "infra_prior_m": infra0, "infra_parts": [[k, seg[k][0], seg[k][1]] for k in ("Delivery", "Energy")],
           "op_m": s1["op_m"][0], "op_prior_m": s1["op_m"][1], "gaap_m": s1["gaap_m"][0], "gaap_prior_m": s1["gaap_m"][1]}
    pr = {"quarter": label, "fy": fy, "q": q, "published": day, "filed": filed, "release_time": rel_time, "release": day, "source": sid,
          "raw": raw, "infra_label": "Power Delivery and Gas Infrastructure" if renamed else "Dominion Virginia Power and Dominion Energy",
          "gen_pct": pct(seg["Generation"][1], seg["Generation"][0]), "infra_pct": pct(infra0, infra1),
          "eps_q": eq, "eps_q_prior": ep, "eps_pct": epct, "eps_basis": "operational" if operational else "as-reported",
          "eps_gaap": s1["eps_gaap"][0], "eps_gaap_prior": s1["eps_gaap"][1], "eps_op": s1["eps_op"][0], "eps_op_prior": s1["eps_op"][1],
          "recurring_items": [[n, v, next((b for a, b in rec_ago if a == n), 0.0)] for n, v in rec_now]
                             + [[n, 0.0, v] for n, v in rec_ago if n not in [a for a, _ in rec_now]],
          "diluted_shares_m": s1["shares"][0],
          "next_print": NEXTP[q].format(y=fy, y1=fy + 1)}
    if renamed:
        pr["gen_label"] = "Power Generation"
        pr["segment_note"] = quote(p, "In connection with its corporate rebranding, Dominion Energy changed the names of its principal operating "
                                      "segments to Power Delivery, Power Generation and Gas Infrastructure from Dominion Virginia Power, Dominion "
                                      "Generation and Dominion Energy, respectively.")
    # revenue: the release's statement (Q2 2016 on); the 10-Q's (from the print's date if public then, else from the 10-Q's date,
    # 'rev_later'); a Q4 print's from the next 10-K's quarterly data (rev_later, set below)
    r1 = r0 = None
    if revsrc == "release":
        v = stmt_rev(p, 4 if q in (2, 3, 4) else 2)
        r1, r0 = v[0], v[1]
        pr["raw"].update(rev_m=r1, rev_prior_m=r0)
    elif revsrc != "10-K":
        qp = path(revsrc, "10-Q__*.rows.txt")
        qsid = source(revsrc, qp, f"Dominion Resources, Inc. Q{q} {fy} Form 10-Q", f"Q{q} {fy}: the consolidated statement of income's operating revenue")
        TENQ_ID[(fy, q)] = qsid
        s = [i for i, x in enumerate(lines(qp)) if x == "DOMINION RESOURCES, INC."][0]
        hdr = next(x for x in lines(qp)[s:s + 6] if x.startswith(f"{fy} | "))
        CHECK.setdefault(qp, []).append(hdr)
        v = row(qp, "Operating Revenue", s, None, s + 8)
        if SOURCES[qsid]["published"] == day:
            r1, r0 = v[0], v[1]
            pr["raw"].update(rev_m=r1, rev_prior_m=r0)
            pr["rev_source"] = qsid
        else:
            assert SOURCES[qsid]["published"] > day, (label, "a 10-Q before its release")
            m, m0 = s1["op_m"][0] / v[0] * 100, s1["op_m"][1] / v[1] * 100
            pr["rev_later"] = {"published": SOURCES[qsid]["published"], "source": qsid, "rev_m": v[0], "rev_prior_m": v[1],
                               "sales_b": round(v[0] / 1000, 3), "sales_pct": pct(v[1], v[0]), "margin": round(m, 2),
                               "margin_prior": round(m0, 2), "margin_bp": round((m - m0) * 100, 1),
                               "note": (f"Q{q} {fy} operating revenue ${v[0]:,.0f}M vs ${v[1]:,.0f}M from the Q{q} {fy} 10-Q's statement of "
                                        f"income ({qsid}, public {SOURCES[qsid]['published']}; the release prints no revenue)")}
    if r1 is not None:
        m, m0 = s1["op_m"][0] / r1 * 100, s1["op_m"][1] / r0 * 100
        pr.update(sales_b=round(r1 / 1000, 3), sales_pct=pct(r0, r1), margin=round(m, 2), margin_prior=round(m0, 2), margin_bp=round((m - m0) * 100, 1))
    else:
        pr.update(sales_b=None, sales_pct=None, margin=None, margin_prior=None, margin_bp=None)
    usd = lambda x: f"{'-' if x < 0 else ''}${abs(x):,.0f}M"
    unit = "after tax" if tabs[fy]["kind"] == "after-tax" else "pre-tax, a gain negative"
    rec_txt = "; ".join(f"{n} ({usd(a)} in the quarter, {usd(b)} a year earlier, {unit}: {RECURRING[n]})" for n, a, b in pr["recurring_items"])
    if operational:
        pr["eps_note"] = (f"operating EPS ${s1['eps_op'][0]:.2f} vs ${s1['eps_op'][1]:.2f}, the company's figure excluding only its listed items "
                          f"(every item excluded in either quarter a one-off); reported EPS ${s1['eps_gaap'][0]:.2f} vs ${s1['eps_gaap'][1]:.2f}")
    else:
        pr["eps_note"] = (f"reported EPS ${s1['eps_gaap'][0]:.2f} vs ${s1['eps_gaap'][1]:.2f} (the release's GAAP earnings per share); the "
                          f"release's operating ${s1['eps_op'][0]:.2f} vs ${s1['eps_op'][1]:.2f} also removes {rec_txt}, so the reported figure stands")
    PRINTS.append(pr)

PR = {(p["fy"], p["q"]): p for p in PRINTS}
# every release before the open but Q4 2014's, accepted 16:12 ET on Friday 2015-02-06 (after the close, so dated Monday 2015-02-09); the
# Q4 2013 and Q3 2014 releases came before the open on a Friday (their weeks are dated the release day)
assert [p["quarter"] for p in PRINTS if p["release_time"] != "before the open"] == ["Q4 2014"], [(p["quarter"], p["release_time"]) for p in PRINTS]
assert PR[(2014, 4)]["published"] == "2015-02-09" and "after the close" in PR[(2014, 4)]["filed"]
assert [p["quarter"] for p in PRINTS if p["eps_basis"] == "operational"] == ["Q1 2015", "Q2 2015", "Q3 2015", "Q4 2015", "Q1 2016", "Q4 2016"], \
    [(p["quarter"], p["eps_basis"]) for p in PRINTS]


# ── the Q4 prints' full years: the year's EPS basis on the Q4 release's own reconciliation of the year ─────────────────────────────────
def fy_basis(fy):
    """(basis, recurring items of the year) from the Q4 release's table for the year: operating where no recurring item is nonzero."""
    rec = recurring_in(TABS[(fy, 4)][fy], "YTD")
    return ("as-reported" if rec else "operational"), rec


def aapl_test(fy):
    """The AAPL FY2002 test and its mirror on the Q4 release's listed one-offs (after tax) against its reported net income."""
    t = TABS[(fy, 4)][fy]
    net = one_offs_ytd(t)
    inc = row(REL_P[(fy, 4)], "Reported net income", findp(REL_P[(fy, 4)], f"(millions, except per share amounts) | 1Q{fy % 100:02d}"))[-1]
    without = inc - net
    distorted = (net < 0 and -net > inc) or (net > 0 and net > without)
    return {"one_offs_m": net, "income_m": inc, "without_m": without, "distorted": distorted}


T12 = {fy: sched1(REL_P[(fy, 4)], block=1) for fy in (2013, 2014, 2015, 2016)}
ITEMS_Q4 = {fy: [[lab, v[-1]] for lab, v in TABS[(fy, 4)][fy]["rows"].items() if v[-1] is not None] for fy in (2013, 2014, 2015, 2016)}
BASIS = {fy: fy_basis(fy) for fy in (2013, 2014, 2015, 2016)}
assert {fy: b[0] for fy, b in BASIS.items()} == {2013: "as-reported", 2014: "operational", 2015: "operational", 2016: "operational"}, BASIS
TEST = {2013: aapl_test(2013)}
assert not TEST[2013]["distorted"], TEST
# 2016's final list carries no recurring item, though the Q2 and Q3 2016 releases listed the trusts' gains for 2016 ($13M and $29M pre-tax
# year to date) before the Q4 2016 release folded them into other items (the 2010 reading: the year's own final list decides; asserted)
assert recurring_in(TABS[(2016, 3)][2016], "YTD") == [["Net gain in nuclear decommissioning trust funds", -29.0]]
T12_REV = {2016: stmt_rev(REL_P[(2016, 4)], 4)}

REV_ID = {}
for fy in (2013, 2014, 2015):
    pr = PR[(fy, 4)]
    q4, q4p = QTR[fy][fy][3], QTR[fy][fy - 1][3]
    m, m0 = pr["raw"]["op_m"] / q4 * 100, pr["raw"]["op_prior_m"] / q4p * 100
    pr["rev_later"] = {"published": SOURCES[TK_ID[fy]]["published"], "source": TK_ID[fy], "rev_m": q4, "rev_prior_m": q4p,
                       "sales_b": round(q4 / 1000, 3), "sales_pct": pct(q4p, q4), "margin": round(m, 2), "margin_prior": round(m0, 2),
                       "margin_bp": round((m - m0) * 100, 1),
                       "note": (f"Q4 {fy} operating revenue ${q4:,.0f}M vs ${q4p:,.0f}M from the FY{fy} 10-K's quarterly financial data "
                                f"({TK_ID[fy]}; the release prints no revenue)")}

for fy in (2013, 2014, 2015, 2016):
    pr, T = PR[(fy, 4)], T12[fy]
    basis, rec = BASIS[fy]
    eps = T["eps_op"][0] if basis == "operational" else T["eps_gaap"][0]
    infra1, infra0 = T["seg"]["Delivery"][0] + T["seg"]["Energy"][0], T["seg"]["Delivery"][1] + T["seg"]["Energy"][1]
    unit = "after tax" if TABS[(fy, 4)][fy]["kind"] == "after-tax" else "pre-tax"
    items = "; ".join(f"{lab} ${v:,.0f}M" for lab, v in ITEMS_Q4[fy])
    if basis == "operational":
        note = (f"{fy2(fy)} ${eps:.2f} operating from the Q4 {fy} release ({pr['source']}): every item it excludes is a one-off ({unit}: {items}); "
                f"reported ${T['eps_gaap'][0]:.2f}; the 10-K replaces them")
    else:
        rtxt = "; ".join(f"{lab} (${v:,.0f}M: {RECURRING[lab]})" for lab, v in rec)
        note = (f"{fy2(fy)} ${eps:.2f} as reported from the Q4 {fy} release ({pr['source']}): the release's operating ${T['eps_op'][0]:.2f} also "
                f"removes {rtxt}, so the reported figure stands; the 10-K replaces them")
    rv = T12_REV.get(fy)
    a = {"fy": fy, "fy_label": fy2(fy), "eps_normalized": eps, "eps_basis": basis,
         "revenue_usd_b": round(rv[2] / 1000, 3) if rv else None, "diluted_shares_m": T["shares"][0],
         "normalization_note": note, "restates": {},
         "sales_growth": pct(rv[3], rv[2]) if rv else None,
         "gen_pct": pct(T["seg"]["Generation"][1], T["seg"]["Generation"][0]), "infra_pct": pct(infra0, infra1),
         "gen_m": T["seg"]["Generation"][0], "infra_m": infra1,
         "carried_note": f"the pre-tax margin and tax rate for the EPS check stay the FY{fy - 1} 10-K's (display only)",
         "raw": {"rev_m": [rv[3], rv[2]] if rv else None, "op_m": T["op_m"], "gen_m": [T["seg"]["Generation"][1], T["seg"]["Generation"][0]],
                 "infra_m": [infra0, infra1], "eps_op": T["eps_op"], "eps_gaap": T["eps_gaap"]}}
    if rv:
        m = T["op_m"][0] / rv[2] * 100
        a["margin"] = round(m, 2)
        a["margin_note"] = (f"{fy2(fy)} operating earnings margin {m:.2f}%: operating earnings ${T['op_m'][0]:,.0f}M on operating revenue "
                            f"${rv[2]:,.0f}M ({pr['source']})")
    else:
        a["margin"] = None
        a["margin_note"] = (f"{fy2(fy)} operating earnings margin n/r: the release prints operating earnings (${T['op_m'][0]:,.0f}M) but no revenue "
                            f"(the FY{fy - 1} 10-K's margin stays, display only)")
    if fy in TEST:
        t = TEST[fy]
        a["test_note"] = (f"{fy2(fy)} kept: its listed one-offs, ${-t['one_offs_m']:,.0f}M after tax, are under its ${t['income_m']:,.0f}M "
                          "reported net income (the AAPL FY2002 test is not met)")
    pr["fy_actual"] = a


# ── the history vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────────
OLD_V = {v["fy_label"]: v for v in old["history_vintages"]}
V12 = OLD_V["FY12"]
OP_YEARS = {y: (eps, V12["eps_sources"][str(y)]) for y, eps in ((2010, V12["eps_normalized"]["2010"]),)}
OP_YEARS.update({fy: (PR[(fy, 4)]["fy_actual"]["eps_normalized"], PR[(fy, 4)]["source"]) for fy in (2014, 2015, 2016)})
assert OP_YEARS[2010][0] == 3.34 and [OP_YEARS[y][0] for y in (2014, 2015, 2016)] == [3.43, 3.44, 3.80]
# 2014-2016 keep the Q4 releases' operating figures in every later vintage while the later releases' tables for those years still list
# only one-offs (asserted on the releases public to the end of the range)
assert not recurring_in(TABS[(2015, 4)][2014], "YTD") and not recurring_in(TABS[(2016, 4)][2015], "YTD") and not recurring_in(TABS[(2017, 3)][2016], "YTD")
assert TABS[(2016, 4)][2015]["op"][-1] == 2040.0 and TABS[(2017, 3)][2016]["op"][-1] == 2347.0

# 2012 on the FY2013 10-K's continuing basis: the FY2012 vintage excluded it as distorted (its listed one-offs exceeding its reported net
# income), and the FY2013 10-K restates it from continuing operations (Brayton Point and Kincaid discontinued: $2.49, income $1,427M), so
# the test is re-run on that figure (the WFC 2022 re-test): the one-offs still inside continuing operations, every row of the Q4 2013
# release's 2012 table but the discontinued operations (the combined plant rows in full), are under its income, so it is kept
_t12 = TABS[(2013, 4)][2012]
FY12_RETEST = {"income_m": SEL[2013][2012]["inc_m"],
               "one_offs_m": sum(v[-1] for lab, v in _t12["rows"].items() if not lab.startswith("Discontinued operations")),
               "kewaunee_m": _t12["rows"]["Kewaunee power station"][-1]}
assert FY12_RETEST["income_m"] == 1427 and -FY12_RETEST["one_offs_m"] < FY12_RETEST["income_m"], FY12_RETEST
FY12_Q = quote(TK[2013], next(x for x in lines(TK[2013]) if x.startswith("2012 results include a $1.1 billion after-tax loss from discontinued operations")))


def vintage(fy):
    yrs = list(range(fy - 9, fy + 1))
    eps, src, pub, rev, rsrc, sh, ssrc, spub = {}, {}, {}, {}, {}, {}, {}, {}
    for y in yrs:
        k = str(y)
        newer = [f_ for f_ in range(fy, 2012, -1) if f_ in SEL and y in SEL[f_]]
        if y <= 2007:                                # 2000-2007 operating (1997-1999 GAAP) as the FY2008 vintage holds them (via FY2012)
            eps[k], src[k], pub[k] = V12["eps_normalized"][k], V12["eps_sources"][k], V12["eps_published"][k]
        elif y in OP_YEARS:                          # 2010 and 2014-2016: the company's operating figures
            eps[k], src[k] = OP_YEARS[y]
            pub[k] = SOURCES[src[k]]["published"] if src[k] in SOURCES else V12["eps_published"][k]
        elif newer:                                  # GAAP from continuing operations, the latest 10-K that reports it
            eps[k], src[k] = SEL[newer[0]][y]["eps"], TK_ID[newer[0]]
            pub[k] = SOURCES[src[k]]["published"]
        else:
            eps[k], src[k], pub[k] = V12["eps_normalized"][k], V12["eps_sources"][k], V12["eps_published"][k]
        if newer:
            rev[k], rsrc[k] = round(SEL[newer[0]][y]["rev_m"] / 1000, 3), TK_ID[newer[0]]
        else:
            rev[k], rsrc[k] = V12["revenue_usd_b"][k], V12["revenue_sources"][k]
        v = next((f_ for f_ in range(fy, 2012, -1) if f_ in SHR and y in SHR[f_]), None)
        if v is not None:
            sh[k], ssrc[k] = SHR[v][y], TK_ID[v]
            spub[k] = SOURCES[TK_ID[v]]["published"]
        else:
            sh[k], ssrc[k], spub[k] = V12["diluted_shares_m"][k], V12["shares_sources"][k], V12["shares_published"][k]
    return eps, src, pub, rev, rsrc, sh, ssrc, spub


SEG_Q = {fy: quote(TK[fy], "Dominion manages its daily operations through three primary operating segments: DVP, Dominion Generation and Dominion Energy.") for fy in TENK}
MERCH_Q = {2013: quote(TK[2013], "Dominion manages the electric price volatility of its merchant fleet by hedging a substantial portion of its expected near-term energy sales with derivative instruments.")}
MERCH_Q.update({fy: quote(TK[fy], "Variability in earnings provided by Dominion’s nonrenewable merchant fleet relates to changes in market-based prices received for electricity and capacity.") for fy in (2014, 2015, 2016)})
GHG_Q = {2013: sent(TK[2013], "Compliance with GHG emission reduction requirements may require"),
         2014: sent(TK[2014], "Compliance with GHG emission reduction requirements may require"),
         2015: sent(TK[2015], "Compliance with the Clean Power Plan may require"),
         2016: sent(TK[2016], "Compliance with the Clean Power Plan may require")}
DIV_Q = {2013: sent(TK[2013], "In 2013, Dominion’s Board of Directors affirmed the dividend policy it set in December 2012"),
         2014: sent(TK[2014], "In 2015, Dominion’s Board of Directors updated the dividend policy it set in December 2012"),
         2015: sent(TK[2015], "December 2015, Dominion’s Board of Directors affirmed the dividend policy it set in February 2015"),
         2016: sent(TK[2016], "In December 2016, Dominion’s Board of Directors established an annual dividend rate for 2017")}
DIV_A = {2013: 2.40, 2014: 2.59, 2015: 2.80, 2016: 3.02}
for fy in TENK:
    assert f"${DIV_A[fy]:.2f}" in DIV_Q[fy], (fy, DIV_Q[fy])
    for w in ("cyclical", "cloud", "e-commerce", "ecommerce", "streaming", "proved reserves", "coal reserves"):
        absent(TK[fy], w)
# the theme readings, each on the vintage's own 10-K words (retro/README.md, "D 2014-2017")
ORRI_Q = {2013: quote(TK[2013], "The agreements provide for payments to DTI, subject to customary adjustments, of approximately $200 million over a period of nine years, and an overriding royalty interest in gas produced from the acreage."),
          2014: quote(TK[2014], "The agreement provides for payments to DTI, subject to customary adjustments, of approximately $120 million over a period of four years, and an overriding royalty interest in gas produced from the acreage."),
          2015: sent(TK[2015], "Also in March 2015, Dominion Gas conveyed to a natural gas producer approximately 11,000 acres"),
          2016: sent(TK[2016], "Also in March 2015, Dominion Gas conveyed to a natural gas producer approximately 11,000 acres")}
APPAL_Q = quote(TK[2014], "In April 2010, Dominion completed the sale of substantially all of its Appalachian E&P operations, including its rights to associated Marcellus acreage, to a subsidiary of CONSOL for approximately $3.5 billion.")
WEXPRO_Q = quote(TK[2016], "Wexpro develops and produces natural gas from reserves supplied to Questar Gas under a cost-of-service framework.")
TRANS_Q = quote(TK[2016], "However, such expenditures, if material, could make Dominion’s and Virginia Power’s generation facilities uneconomical to operate, result in the impairment of assets, or otherwise adversely affect Dominion’s or Virginia Power’s results of operations, financial performance or liquidity.")
for fy in (2013, 2014, 2015):
    absent(TK[fy], "Wexpro")


def theme_reads(fy):
    r = {"CLOUD": f"out of scope: the FY{fy} 10-K does not contain the word 'cloud' (asserted)",
         "ECOMMERCE": f"out of scope: the FY{fy} 10-K contains neither 'e-commerce' nor 'ecommerce' (asserted); a utility's sales are not retail",
         "STREAMING": f"out of scope: the FY{fy} 10-K does not contain the word 'streaming' (asserted)"}
    if fy < 2016:
        r["ENERGY_TRANSITION"] = (f"out of scope: the FY{fy} 10-K names no oil, gas or coal reserves of Dominion's own (no 'proved reserves' or "
                                  f"'coal reserves', asserted); of the Marcellus development rights it conveys under its storage fields it keeps "
                                  f"a royalty ('{ORRI_Q[fy]}'), and the coal and gas its fleet burns are bought (the ETR and KMI reading: no "
                                  "reserves or refinery of its own); the greenhouse gas words stay in the 'why'")
    else:
        r["ENERGY_TRANSITION"] = ("in scope and on the watch list: the FY2016 10-K says Dominion now holds gas reserves through Wexpro, acquired "
                                  f"with Questar ('{WEXPRO_Q}'), and of the greenhouse gas rules '{TRANS_Q}' (the SO and NEE rule: a holder of "
                                  "reserves, company-acknowledged, no market read)")
    return r


BUSINESS = ("Dominion Virginia Power (electric transmission and distribution, retail energy marketing), Dominion Energy (gas transmission, "
            "storage and distribution, Cove Point LNG{e}) and Dominion Generation (the utility and merchant generation fleets)")
EP = {2013: "", 2014: "", 2015: "", 2016: "; Questar Gas, Wexpro and Questar Pipeline from September 2016"}


def basis_txt(eps, src):
    out = []
    for y, e in eps.items():
        y = int(y)
        if y <= 2007:
            out.append(f"{y} ${e:.2f} as the FY2008 vintage holds it ({src[str(y)]})")
        elif y in (2008, 2009, 2011):
            out.append(f"{y} ${e:.2f} GAAP from continuing operations ({src[str(y)]}): the operating figure also removes a recurring item "
                       "(Peoples' own earnings, the decommissioning trusts' net gains or Kewaunee's own results)")
        elif y == 2010:
            out.append(f"2010 ${e:.2f} operating ({src[str(y)]}: every item it excludes is a one-off)")
        elif y == 2012:
            out.append(f"2012 ${e:.2f} GAAP from continuing operations ({src[str(y)]}): re-tested on the restated figure, kept (below)")
        elif y == 2013:
            out.append(f"2013 ${e:.2f} GAAP from continuing operations ({src[str(y)]}): the Q4 2013 release's operating $3.25 also removes "
                       "the decommissioning trusts' net gains (recurring)")
        else:
            out.append(f"{y} ${e:.2f} operating ({src[str(y)]}: every item the Q4 {y} release excludes is a one-off)")
    return "; ".join(out)


FY12_NOTE = (f"2012 kept: the FY2013 10-K restates it from continuing operations (${SEL[2013][2012]['eps']:.2f}, income from continuing "
             f"operations ${FY12_RETEST['income_m']:,.0f}M; '{FY12_Q[:150]}...' ({TK_ID[2013]})), and the one-offs still inside it, "
             f"${-FY12_RETEST['one_offs_m']:,.0f}M after tax on the Q4 2013 release's 2012 table without its discontinued operations (the "
             f"Kewaunee charge ${-FY12_RETEST['kewaunee_m']:,.0f}M among them), are under that income: the AAPL FY2002 test, re-run on the "
             "restated year, is not met")
VINTAGES = []
OPM = {fy: (T12[fy]["op_m"][0], PR[(fy, 4)]["source"]) for fy in TENK}
for fy in TENK:
    eps, src, pub, rev, rsrc, sh, ssrc, spub = vintage(fy)
    st, g = STM[fy], GRP[fy]
    names = list(g[fy])
    cons = [n for n in names if "Consolidated" in n or "Total" in n][0]
    seg_cols = [n for n in names if n in ("DVP", "DominionGeneration", "Dominion Generation", "DominionEnergy", "Dominion Energy")]
    assert len(seg_cols) == 3, (fy, names)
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
                          + basis_txt(eps, src) + "; " + FY12_NOTE),
        "revenue_usd_b": rev, "revenue_sources": rsrc,
        "diluted_shares_m": sh, "shares_sources": ssrc, "shares_published": spub,
        "shares_note": "diluted average shares, each year from the latest statement of income that reports it (earlier years as the earlier vintages hold them)",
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
        "cash_return_text": (f"repurchases of common stock ${st['rep_m']:,.0f}M, " if st["rep_m"] else "no repurchase of common stock, ")
                            + f"issuance of common stock ${st['iss_m']:,.0f}M and common dividends ${st['div_m']:,.0f}M in {fy} ({TK_ID[fy]} cash flows)",
        "groups": grp, "groups_basis": f"{fy2(fy)} total revenue from external customers by segment ({TK_ID[fy]}; Corporate and the adjustments and eliminations as the rest of the consolidated total)",
        "margin_signal_name": "Operating earnings margin",
        "why": (f"'{SEG_Q[fy]}' ({TK_ID[fy]}); '{MERCH_Q[fy]}' ({TK_ID[fy]}); no FY{fy} 10-K word 'cyclical' (asserted); among the "
                f"rules it faces: '{GHG_Q[fy]}' ({TK_ID[fy]})"),
        "theme_note": f"the FY{fy} 10-K does not contain the word 'cloud' (asserted)",
        "theme_reads": theme_reads(fy),
    }
    if fy == 2016:
        v["transition_quote"] = TRANS_Q
        v["reserves_quote"] = WEXPRO_Q
    VINTAGES.append(v)
f["history_vintages"] += VINTAGES
assert [v["eps_normalized"]["2012"] for v in VINTAGES] == [2.49, 2.49, 2.49, 2.49]
assert [v["eps_normalized"]["2013"] for v in VINTAGES] == [3.09, 3.09, 3.09, 3.09]
assert [v["eps_normalized"].get("2011") for v in VINTAGES] == [2.55, 2.55, 2.55, 2.55]


# ── the guides: operating EPS ranges, each from the filing that states it; from each year's first reconciliation that leaves a recurring
# item out ('basis_statements') a guide gives no field ───────────────────────────────────────────────────────────────────────────────
GUIDES = []


def guide(fy, sid, doc, lo, hi, p, text, basis):
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_lo": lo, "eps_hi": hi,
                   "display": "'" + quote(p, text) + "'", "basis": basis})


B_OP = "operating earnings, as published (no reconciliation of the year's operating earnings public on its date shows a recurring item left out)"
B_REC = "operating earnings (the year's reconciliation leaves a recurring item out: see the basis statement)"
BASIS_STATEMENTS = []
for fy in (2014, 2015, 2016, 2017):
    first = next(((k, rec) for k in sorted(TABS) if k[0] == fy for rec in [recurring_in(TABS[k][fy], "YTD")] if rec), None)
    if first is None:
        continue
    k, rec = first
    bullets = {2016: "$13 million net gain related to our investments in nuclear decommissioning trust funds.",
               2017: "$34 million net gain related to our investments in nuclear decommissioning trust funds."}
    qs = [quote(REL_P[k], bullets[fy])]
    BASIS_STATEMENTS.append({"fy": fy, "published": PR[k]["published"], "source": PR[k]["source"], "quote": " ".join(qs),
                             "what": "the decommissioning trusts' net gains (a recurring mark)",
                             "note": (f"the {PR[k]['quarter']} release's reconciliation of {fy} operating earnings leaves out "
                                      + "; ".join(f"{n} (${-v:.0f}M of pre-tax gains year to date: {RECURRING[n]})" for n, v in rec)
                                      + ": the operating range is not the company's figure excluding only one-offs and no GAAP range is "
                                        "published; the last full year's EPS stands (the rollover rule)")})
assert [(b["fy"], b["published"]) for b in BASIS_STATEMENTS] == [(2016, PR[(2016, 2)]["published"]), (2017, PR[(2017, 1)]["published"])], BASIS_STATEMENTS
STATED = {b["fy"]: b["published"] for b in BASIS_STATEMENTS}
G = [(2014, (2013, 4), "Company introduces 2014 operating earnings guidance of $3.35 to $3.65 per share", 3.35, 3.65),
     (2014, (2014, 1), "Company affirms 2014 operating earnings guidance of $3.35 to $3.65 per share", 3.35, 3.65),
     (2014, (2014, 2), "Company affirms 2014 operating earnings guidance of $3.35 to $3.65 per share", 3.35, 3.65),
     (2014, (2014, 3), "Company affirms 2014 operating earnings guidance of $3.35 to $3.65 per share", 3.35, 3.65),
     (2015, (2015, 1), "Company affirms 2015 operating earnings guidance of $3.50 to $3.85 per share", 3.50, 3.85),
     (2015, (2015, 2), "Company affirms 2015 operating earnings guidance of $3.50 to $3.85 per share", 3.50, 3.85),
     (2015, (2015, 3), "Company affirms 2015 operating earnings guidance of $3.50 to $3.85 per share", 3.50, 3.85),
     (2016, (2015, 4), "Company introduces 2016 operating earnings guidance of $3.60 to $4.00 per share", 3.60, 4.00),
     (2016, (2016, 2), "The company is maintaining its previously issued 2016 operating earnings guidance of $3.60-$4.00 per share.", 3.60, 4.00),
     (2016, (2016, 3), "The company is maintaining its previously issued 2016 operating earnings guidance of $3.60-$4.00 per share.", 3.60, 4.00),
     (2017, (2016, 4), "Company introduces 2017 operating earnings guidance of $3.40 to $3.90 per share", 3.40, 3.90),
     (2017, (2017, 1), "Company affirms full-year 2017 operating earnings guidance of $3.40 to $3.90 per share", 3.40, 3.90),
     (2017, (2017, 2), "Company affirms full-year 2017 operating earnings guidance of $3.40 to $3.90 per share", 3.40, 3.90),
     (2017, (2017, 3), "Company affirms full-year 2017 operating earnings guidance of $3.40 to $3.90 per share", 3.40, 3.90)]
for fy, k, text, lo, hi in G:
    pub = PR[k]["published"]
    guide(fy, REL_ID[k], f"Dominion Q{k[1]} {k[0]} earnings release", lo, hi, REL_P[k], text,
          B_REC if fy in STATED and pub >= STATED[fy] else B_OP)
# the Q4 2014 release (2015-02-06) gives no 2015 range: it guides the first quarter and points to an analyst meeting whose 2015 guidance was
# not filed, so 2015 has no field until the Q1 2015 release (the rollover rule; text in the README)
quote(REL_P[(2014, 4)], "Company introduces first-quarter operating earnings guidance of $0.85 to $1.00 per share")
GUIDES.sort(key=lambda g: (g["published"], g["fy"]))
f["guides"] += GUIDES
f["basis_statements"] += BASIS_STATEMENTS

# ── dividends: the annual rate a Q4 release states, a quarter of it (2015's and 2017's rates first appear in the 10-Ks, the vintages') ─
DQ = {(2013, 4): ("The board also set a 2014 dividend rate of $2.40 per share of common stock, up from $2.25 per share in 2013, or a 6.7 percent increase.", 2.40),
      (2015, 4): ("In December, our Board of Directors established a 2016 dividend rate of $2.80 per share of common stock, up from $2.59 per share in 2015, or an 8.1 percent increase, subject to quarterly declaration and determination.", 2.80)}
for k, (text, a) in DQ.items():
    f["dividends"].append({"published": PR[k]["published"], "source": PR[k]["source"], "quarterly": round(a / 4, 4),
                           "note": f"'{quote(REL_P[k], text)}' ({PR[k]['source']}): ${a:.2f} a year, ${a / 4:.4f} a quarter"})
quote(REL_P[(2016, 4)], "In December, our Board established a 2017 dividend rate that would result in an increase of 8 percent from 2016.")

# ── the change of name: Dominion Energy, Inc. from the annual meeting 8-K of 2017-05-10 (accepted after the close) ─────────────────────
_acc = "0000715957-17-000019"
_p = path(_acc, "8-K__*.rows.txt")
_sid = source(_acc, _p, "Dominion 8-K of 2017-05-10 (Items 5.03 and 5.07): the change of the company's name",
              "the company's name: Dominion Energy, Inc.")
_q = sent(_p, "Effective with shareholder approval and the filing of Articles of Amendment to the Articles of Incorporation")
f["company_names"].append({"published": SOURCES[_sid]["published"], "name": "Dominion Energy, Inc.", "source": _sid, "note": f"'{_q}' ({_sid})"})
assert SOURCES[_sid]["published"] == "2017-05-11"

f["prints"] += PRINTS

# ── the 8-Ks read that add nothing a model reads (text in the README): the Questar merger agreement and slides (2016-02-01), its
# completion (2016-09-16) ──
quote(path("0001193125-16-446233", "EX-99.3__*.rows.txt"), "Excerpt from Combination with Questar and 2015 Earnings & 2016 Guidance February 1, 2016 Exhibit 99.3")

# ── checks and write ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
for k, v in old.items():                     # every earlier fact unchanged
    if isinstance(v, list):
        assert f[k][:len(v)] == v, k
    elif k != "sources":
        assert f[k] == v, k
assert all(f["sources"][s] == old["sources"][s] for s in old["sources"])
f["_doc"] = old["_doc"] + (" The 2014-2017 facts were appended by retro/generators/d/gen_d_1417.py (every earlier fact asserted unchanged; "
                           "retro/README.md, 'D 2014-2017'): a print's operating revenue is the 10-Q's to Q1 2016 ('rev_source' where public "
                           "on the print's date, else 'rev_later' from the 10-Q's date; a Q4 print's from the next 10-K) and the release's own "
                           "statement of income from Q2 2016; each vintage carries its 10-K's reading of every live theme ('theme_reads', and "
                           "from the FY2016 10-K 'reserves_quote' and 'transition_quote'); Dominion Energy, Inc. from 2017-05-11 ('company_names').")
f["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][1:])))
out = A.out or os.path.join(REPO, "retro", "facts", "D.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_d_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, {len(SOURCES)} sources; "
      f"checklist {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
for p in PRINTS:
    print(p["quarter"], p["published"], p["eps_basis"], p["eps_q"], p["eps_q_prior"], p["sales_pct"], p["margin_bp"], p["gen_pct"], p["infra_pct"],
          p.get("rev_later", {}).get("published"), p.get("fy_actual", {}).get("eps_normalized"))
