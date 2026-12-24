#!/usr/bin/env python3
"""Extend retro/facts/D.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is unchanged.

The discipline of the 2008-2017 sheet (gen_d.py, gen_d_1013.py, gen_d_1417.py; retro/README.md, "D", "D 2010-2013", "D 2014-2017", "D
2018-2021"): every raw figure from its own row by label, every growth rate, margin and margin change computed, every quoted sentence
asserted present in its own filing, and a verbatim checklist written. Run (the downloads, CIK 715957):

    python3 retro/tools/edgar.py index 715957 <dir>
    python3 retro/tools/edgar.py fetch 715957 <dir> --from 2018-01-01 --to 2021-12-31 --forms 10-K 10-K/A 10-Q 8-K 8-K/A
    python3 -I retro/generators/d/gen_d_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/D.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_d_1821.json

--facts-in is the 2008-2017 sheet (default: retro/facts/D.json, which must then hold no fact published in 2018 or later; the generator
refuses a sheet that already holds one). What it appends: four history vintages (the FY2017-FY2020 10-Ks, each the ten fiscal years to
the latest one, the years a 10-K's five-year data no longer print carried from the latest earlier vintage; FY2019 excluded as distorted
in the FY2019 vintage, FY2019 and FY2020 in the FY2020 vintage, 'eps_excluded'); the sixteen earnings releases of Q4 2017 to Q3 2021 (each
a print with the release's own statement of income, the Q4 ones with their full year until the 10-K); the 8-K/A of 2018-02-27 revising the
Q4 2017 release's reported earnings ('revisions'); every operating EPS guide of the range (the releases and the 8-K of 2020-07-06); the
dates from which a release's reconciliation shows that a year's operating measure leaves a recurring item out ('basis_statements': the
decommissioning trusts' net gains and losses, and from 2020 the mark-to-market impact of economic hedging activities); the dividend rates;
and each vintage's reading of every live theme on its own 10-K's words ('theme_reads', EV and CRYPTO added). The 2019 and 2020 segment
realignments are read through the signals' successor segments ('gen_parts', 'infra_parts', 'gen_label', 'infra_label'). Extending it
(2022 on): a gen_d_2226.py that reads this sheet, asserts every fact to 2021 unchanged and appends (the same pattern).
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
_ap.add_argument("--facts-in", help="the 2008-2017 fact sheet to extend (default retro/facts/D.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/D.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_d_1821.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
START, CUT = "2018-01-01", "2021-12-31"
CIK = 715957
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")            # the trading calendar
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}
FACTS_IN = A.facts_in or os.path.join(REPO, "retro", "facts", "D.json")
old = json.load(open(FACTS_IN, encoding="utf-8"))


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
NEXT = [max(int(k[1:]) for k in SOURCES) + 1]          # D89 on
COMPANY = "Dominion Energy, Inc."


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


def count(p, word):
    return " ".join(lines(p)).lower().count(word.lower())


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
            vals = [num(c) for c in cells[1:] if c.strip() and c.strip() not in ("(3)", "$")]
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
usd = lambda x: f"{'-' if x < 0 else ''}${abs(x):,.0f}M"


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


HDR = re.compile(r"([1-4]Q\d\d|YTD \d{4})(?: \d)?")
NUMC = re.compile(r"\(?\$?\(?[\d,.]+\)?|-|—")


def _label(cells):
    lab = next((c for c in cells if c and not re.fullmatch(r"[\$\(\)\d,.\s\-—●·•]+", c)), "")
    return label_of(lab).replace("*", "").strip()


def _vals(cells, cols, p):
    """A row's figures, each in the header column nearest its cell (a '(' fragment joined to its ')' cell, '$' cells dropped)."""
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


def recon(p):
    """The pre-tax reconciliation tables of a release (Q4 2017 on): {year: {"cols", "pre": {label: figures}, "tax": {label: figures},
    "pre_main", "tax_main", "reported", "op", "hdr_note"}}. The detail rows sum to the main block's pre-tax and income tax lines in every
    column, and reported earnings plus both lines equal operating earnings (the alignment checks). Two layouts of the range are read as
    printed: the Q1 2021 release's detail header names 'YTD 2020' over the 2021 table (a misprint: the main block over it says 'YTD 2021',
    recorded in 'hdr_note'), and the Q3 2020 release's income tax rows sit one line below their labels (the section header carries the
    first row's figures and the last label the total's; read by position, asserted against the main block)."""
    rs = html_rows(p)
    out = {}
    i = 0
    while i < len(rs):
        r = rs[i]
        if r and any(c.startswith("(millions, except per share amounts)") for c in r) and any(HDR.fullmatch(c) and c.startswith("YTD") for c in r):
            hdr = {j: HDR.fullmatch(c).group(1) for j, c in enumerate(r) if HDR.fullmatch(c)}
            year = int(next(c for c in hdr.values() if c.startswith("YTD"))[4:])
            cols = sorted(hdr)
            tab = {"cols": [hdr[j] for j in cols], "pre": {}, "tax": {}}
            k = i + 1
            while k < len(rs):
                cells, lab = rs[k], _label(rs[k])
                if lab.startswith("Reported earnings") and "per share" not in lab:
                    tab["reported"] = _vals(cells, cols, p)
                elif lab.startswith("Operating earnings") and "per share" not in lab:
                    tab["op"] = _vals(cells, cols, p)
                elif lab.startswith("Pre-tax loss (income)"):
                    tab["pre_main"] = _vals(cells, cols, p)
                elif lab.startswith("Income tax"):
                    tab["tax_main"] = _vals(cells, cols, p)
                elif not lab and "pre_main" in tab and "tax_main" not in tab and any(x is not None for x in _vals(cells, cols, p)):
                    tab["tax_main"] = _vals(cells, cols, p)      # the Q3 2019 release's 2018 table prints the income tax line unlabelled
                    tab["tax_unlabelled"] = True
                elif lab.startswith("Operating earnings per share"):
                    break
                k += 1
            while k < len(rs) and not any("reflected in the following table" in c for c in rs[k]):
                k += 1
            k += 1
            dh = {j: HDR.fullmatch(c).group(1) for j, c in enumerate(rs[k]) if HDR.fullmatch(c)}
            dcols = sorted(dh)
            got = [dh[j] for j in dcols]
            if got != tab["cols"]:
                assert got[:-1] == tab["cols"][:-1] and got[-1] == f"YTD {year - 1}" and tab["cols"][-1] == f"YTD {year}", (p, year, got)
                tab["hdr_note"] = f"the detail table's header prints '{got[-1]}' over the {year} table (its main block: 'YTD {year}')"
            k += 1
            sect, taxrows = None, []
            while k < len(rs):
                cells = rs[k]
                if not any(c.strip() for c in cells):
                    k += 1
                    continue
                lab = _label(cells)
                first = cells[0].strip()
                if first in ("2)", "*", "**", "***", "3)") or lab.startswith(("Income taxes for individual", "Schedule", "Amount excludes",
                                                                                "Includes social", "The calculation", "YTD EPS")):
                    break
                v = _vals(cells, dcols, p)
                if lab.startswith("Pre-tax loss (income)"):
                    sect = "pre"
                elif lab.startswith("Income tax"):
                    sect = "tax"
                    if any(x is not None for x in v):
                        taxrows.append(("(section header)", v))
                elif sect == "pre" and lab:
                    if any(x is not None for x in v):
                        assert lab not in tab["pre"], (p, year, lab)
                        tab["pre"][lab] = v
                elif sect == "pre":
                    tab["pre_total"] = v
                elif sect == "tax" and any(x is not None for x in v):
                    taxrows.append((lab, v))
                k += 1
            # the tax section: labelled rows then the total (an unlabelled row); in the Q3 2020 layout the header carries the first row's
            # figures, so labels and figures are paired by position
            if taxrows and taxrows[0][0] == "(section header)":
                labs = [l for l, _ in taxrows[1:]]
                vals = [v for _, v in taxrows]
                assert len(labs) == len(vals) - 1, (p, year, taxrows)
                tab["tax"] = dict(zip(labs, vals[:-1]))
                tab["tax_total"] = vals[-1]
                tab["tax_shift"] = True
            else:
                tab["tax"] = {l: v for l, v in taxrows if l}
                tot = [v for l, v in taxrows if not l]
                tab["tax_total"] = tot[-1] if tot else None
            for c in range(len(tab["cols"])):
                for sect in ("pre", "tax"):
                    assert sect + "_main" in tab, (p, year, sorted(tab))
                    main = tab[sect + "_main"][c]
                    if main is None:
                        continue
                    s = sum(v[c] or 0 for v in tab[sect].values())
                    assert abs(s - main) < 1.5, (p, year, sect, c, tab[sect], main)
                if tab["op"][c] is not None and tab["reported"][c] is not None:
                    assert abs(tab["reported"][c] + (tab["pre_main"][c] or 0) + (tab["tax_main"][c] or 0) - tab["op"][c]) < 1.5, (p, year, c)
            assert year not in out, (p, year)
            CHECK.setdefault(p, [])
            out[year] = tab
            i = k
        i += 1
    return out


# items of the reconciliations that are a recurring mark: a measure that leaves them out is not the company's figure excluding only
# one-offs (the NEE 2008-2009 reading of decommissioning-fund marks, kept since 2010; the mark-to-market impact of economic hedging
# activities, listed from Q1 2020, is a mark of every period too: the NEE and WMB 'after mark-to-market' reading)
NDT = "the net gains or losses on the nuclear decommissioning trusts' investments, booked every year (a recurring mark)"
RECURRING = {"Net gain on NDT funds": NDT, "Net loss on NDT funds": NDT, "Net (gain) loss on NDT funds": NDT, "Net loss (gain) on NDT funds": NDT,
             "Mark-to-market impact of economic hedging activities": "the mark-to-market impact of economic hedging activities, a mark of every period (recurring)"}
# the one-offs, each a listed charge, gain, write-off, settlement, exit, storm, discontinued operation, acquisition cost or tax item (the
# kinds read as one-offs in 2000-2017): the SCANA merger and integration costs, the Virginia and South Carolina regulatory charges and asset
# retirements, the non-core asset sales, the impairments, the Atlantic Coast Pipeline cancellation, the discontinued gas transmission and
# storage operations, the tax remeasurements and valuation allowance
ONE_OFF = {"Impairments of equity method investments", "Merger-related transaction & transition costs", "Other", "Other items",
           "Future ash ponds and landfill closure costs", "Questar transaction and transition costs", "Organizational design initiative",
           "Hurricane Matthew costs", "Divestiture tax settlement", "Impact of Virginia rate legislation", "Storm costs",
           "Merger-related transaction and transition costs", "FERC-regulated plant disallowance", "Future ash pond and landfill closure costs",
           "VA depreciation revision", "Sale of non-core assets", "Impairment of gathering & processing assets",
           "Merger and integration-related costs", "Virginia utility asset retirements", "Regulated asset and contract retirements/terminations",
           "Revision to ash pond and landfill closure costs", "Regulated asset retirements", "Liability management",
           "Cancellation of Atlantic Coast Pipeline and Supply Header projects", "Liability management and financing",
           "Allowance for credit risk on customer accounts", "Discontinued operations - Gas Transmission & Storage segment",
           "Regulated asset retirements and other charges", "Charges associated with interests in merchant renewable generation facilities",
           "Regulated other charges", "Merger litigation and integration charges", "Workplace realignment", "Storm damage and restoration costs",
           "Kewaunee decommissioning revision"}
TAX_ROWS = {"Tax effect of above adjustments to reported earnings", "Re-measurement of Deferred Tax Balances",
            "Re-measurement of Deferred Tax balances", "Valuation Allowance", "Write-off EDIT regulatory assets (SCANA)", "Other",
            "Divestiture tax settlement"}


def classify(tab):
    for lab in tab["pre"]:
        assert lab in RECURRING or lab in ONE_OFF, ("an item the generator has not read", lab)
    for lab in tab["tax"]:
        assert lab in TAX_ROWS, ("a tax row the generator has not read", lab)


def recurring_in(tab, col):
    """The recurring items with a nonzero pre-tax figure in column `col` (a quarter label or 'YTD'), 'loss (income)'."""
    j = [k for k, c in enumerate(tab["cols"]) if c == col or (col == "YTD" and c.startswith("YTD"))]
    assert len(j) == 1, (col, tab["cols"])
    return [[lab, v[j[0]]] for lab, v in tab["pre"].items() if lab in RECURRING and v[j[0]]]


# ── the history vintages: the FY2017-FY2020 10-Ks ─────────────────────────────────────────────────────────────────────────────────
TENK = {2017: "0001193125-18-059578", 2018: "0001193125-19-057924", 2019: "0001193125-20-054469", 2020: "0001564590-21-008442"}
TK, TK_ID = {}, {}
for fy, acc in TENK.items():
    p = path(acc, "10-K__*.rows.txt")
    TK[fy] = p
    TK_ID[fy] = source(acc, p, f"Dominion Energy, Inc. FY{fy} Form 10-K",
                       f"FY{fy} annual report: selected financial data, consolidated statements of income and cash flows, the segment tables, "
                       "Item 1 and Item 1A")


def selected(fy):
    """Item 6's five-year selected data: {year: {rev_m, inc_m, eps}}: operating revenue, net income (from continuing operations where the
    10-K reports discontinued operations) attributable to Dominion Energy and its diluted EPS."""
    p = TK[fy]
    s = [i for i, x in enumerate(lines(p)) if x == "Item 6. Selected Financial Data"][-1]
    yrs_line = next(x for x in lines(p)[s:s + 8] if x.startswith("Year Ended December 31"))
    yrs = [int(y) for y in re.findall(r"\b(\d{4})(?:\(\d\))?", yrs_line)][:5]
    assert yrs == list(range(fy, fy - 5, -1)), (fy, yrs_line)
    CHECK.setdefault(p, []).append(yrs_line)
    rev = row(p, "Operating revenue", s, 5, s + 20)
    if fy == 2017:
        inc = row(p, "Income from continuing operations, net of tax", s, 5, s + 20, foot=True)
        eps = row(p, "Income from continuing operations before loss from discontinued operations per common share-diluted", s, 5, s + 20)
    elif fy in (2018, 2019):
        inc = row(p, "Net income attributable to Dominion Energy", s, 5, s + 20)
        eps = row(p, "Net income attributable to Dominion Energy per common share-diluted", s, 5, s + 20)
    else:                                         # the FY2020 10-K's labels run over two lines ('... attributable' / 'to Dominion Energy ...')
        k = [i for i in range(s, s + 20) if lines(p)[i] == "Net income from continuing operations attributable"]
        assert len(k) == 3, (fy, k)               # income, basic EPS, diluted EPS
        inc = row(p, "to Dominion Energy", k[0] + 1, 5, k[0] + 2)
        eps = row(p, "to Dominion Energy per common share-diluted", k[2] + 1, 5, k[2] + 2)
        CHECK[p] += [lines(p)[k[0]]]
    return {y: {"rev_m": rev[j], "inc_m": inc[j], "eps": eps[j]} for j, y in enumerate(yrs)}


SEL = {fy: selected(fy) for fy in TENK}
assert {y: SEL[2017][y]["eps"] for y in SEL[2017]} == {2017: 4.72, 2016: 3.44, 2015: 3.20, 2014: 2.24, 2013: 3.09}, SEL[2017]
assert {y: SEL[2019][y]["eps"] for y in SEL[2019]} == {2019: 1.62, 2018: 3.74, 2017: 4.72, 2016: 3.44, 2015: 3.20}, SEL[2019]
assert {y: SEL[2020][y]["eps"] for y in SEL[2020]} == {2020: 1.82, 2019: 0.75, 2018: 3.19, 2017: 4.26, 2016: 2.93}, SEL[2020]
FY20_DISC_Q = quote(TK[2020], next(x for x in lines(TK[2020]) if x.startswith("(1) | Operating revenue, net income and earnings per share exclude amounts presented in discontinued operations")).split("| ", 1)[1])
FOOT_Q = {fy: {} for fy in TENK}
for fy in TENK:
    for x in lines(TK[fy]):
        m = re.match(r"\((\d)\) \| (Includes .*)", x)
        if m and m.group(2) not in FOOT_Q[fy].values() and len(FOOT_Q[fy]) < 6:
            FOOT_Q[fy][int(m.group(1))] = quote(TK[fy], m.group(2))


def shares(fy):
    p = TK[fy]
    v = row(p, "Average shares of common stock outstanding – Diluted", 0, 3)
    return {fy - k: v[k] for k in range(3)}


SHR = {fy: shares(fy) for fy in TENK}


def seg_table(fy):
    """The MD&A summary of each segment's contribution to net income attributable to Dominion Energy: {year: {segment: $M}}, three years
    (each 10-K's own recast)."""
    p = TK[fy]
    s = next(i for i, x in enumerate(lines(p)) if "Presented below is a summary of contributions by Dominion Energy’s operating segments" in x)
    hdr = next(lines(p)[k] for k in range(s, s + 4) if lines(p)[k].startswith("Year Ended December 31, |"))
    CHECK.setdefault(p, []).append(hdr)
    out = {fy - j: {} for j in range(3)}
    for k in range(s + 2, s + 14):
        c = [x.strip() for x in lines(p)[k].split("|")]
        if c[0] in ("Consolidated",):
            break
        if len(c) == 7 and c[0] not in ("(millions, except EPS)",) and re.fullmatch(r"\$?\s?\(?[\d,]+\)?|—", c[1].replace("$ ", "$")):
            v = [num(x) if x not in ("—",) else 0.0 for x in c[1:]]
            CHECK[p].append(lines(p)[k])
            for j in range(3):
                out[fy - j][c[0]] = v[2 * j]
    return out


SEG = {fy: seg_table(fy) for fy in TENK}
# the signals' segments (retro/README.md, "D 2018-2021"): to the FY2018 10-K Power Generation and Power Delivery plus Gas Infrastructure, as
# before; from the December 2019 realignment, the successors that hold their businesses: Dominion Energy Virginia (Virginia Power's
# distribution, transmission and regulated generation fleet) and Contracted Generation (the merchant fleet; Contracted Assets from the
# September 2020 update) for Generation, Gas Transmission & Storage and Gas Distribution (Gas Distribution alone once gas transmission and
# storage are discontinued) for the delivery and energy line; Southeast Energy and Dominion Energy South Carolina (SCANA's businesses,
# acquired 2019-01-01) are in neither
GEN_SEGS = {2017: ["Power Generation"], 2018: ["Power Generation"], 2019: ["Dominion Energy Virginia", "Contracted Generation"],
            2020: ["Dominion Energy Virginia", "Contracted Assets"]}
INFRA_SEGS = {2017: ["Power Delivery", "Gas Infrastructure"], 2018: ["Power Delivery", "Gas Infrastructure"],
              2019: ["Gas Transmission & Storage", "Gas Distribution"], 2020: ["Gas Distribution"]}
SEG_Q = {2017: sent(TK[2017], "Dominion Energy manages its daily operations through three primary operating segments"),
         2018: sent(TK[2018], "Dominion Energy manages its daily operations through four primary operating segments"),
         2019: sent(TK[2019], "In December 2019, Dominion Energy strategically realigned its segments"),
         2020: sent(TK[2020], "Dominion Energy manages its daily operations through four primary operating segments")}
REALIGN_20 = sent(TK[2020], "In September 2020, Dominion Energy updated its operating segments following the July 2020 agreement")


def stmt(fy):
    """The consolidated statements: pre-tax income (continuing operations), income tax expense, year-end cash, operating cash flow, plant
    construction, repurchases, issuance, common dividends ($M, the fiscal year)."""
    p = TK[fy]
    s = [i for i, x in enumerate(lines(p)) if x.startswith("Income from operations including noncontrolling interests before income tax expense")
         or x.startswith("Income from continuing operations including noncontrolling interests before income tax expense")][0]
    pti = row(p, lines(p)[s].split(" |")[0], s, 3)
    tax = row(p, ["Income tax expense (benefit)", "Income tax expense"], s, 3, s + 3)
    c0 = [i for i, x in enumerate(lines(p)) if x.startswith("Net cash provided by operating activities |")][0] - 40
    ocf = row(p, "Net cash provided by operating activities", c0, 3)
    cap = row(p, "Plant construction and other property additions (including nuclear fuel)", c0, 3)
    has_rep = any(x.startswith("Repurchase of common stock |") for x in lines(p)[c0:c0 + 90])
    rep = row(p, "Repurchase of common stock", c0, 3) if has_rep else [0.0]
    iss = row(p, "Issuance of common stock", c0 + 40, 3)
    div = row(p, "Common dividend payments", c0, 3)
    cash = row(p, ["Cash and cash equivalents at end of year", "Cash, restricted cash and equivalents at end of year",
                   "Cash, restricted cash and equivalents at end of period"], c0, 3)
    return {"pretax_m": pti[0], "tax_m": tax[0], "ocf_m": ocf[0], "capex_m": -cap[0], "rep_m": -rep[0], "iss_m": iss[0], "div_m": -div[0],
            "cash_m": cash[0], "cash_label": "cash and cash equivalents" if fy == 2017 else "cash, restricted cash and equivalents"}


STM = {fy: stmt(fy) for fy in TENK}


def groups(fy):
    """The segment note: total revenue from external customers by segment for the year and the year before."""
    p = TK[fy]
    i0 = [k for k, x in enumerate(lines(p)) if x.startswith("Total revenue from external customers |")]
    hdr = next(lines(p)[k] for k in range(i0[0] - 12, i0[0])[::-1] if lines(p)[k].startswith("Year Ended December 31, |"))
    CHECK.setdefault(p, []).append(hdr)
    names = [re.sub(r"(\(\d\))+$", "", n.strip()).strip() for n in hdr.split("|")[1:]]
    # the 10-Ks' headers run words together ('DominionEnergyVirginia', 'GasTransmission &Storage'): spaced as the segments are named
    names = [re.sub(r"&(?=\S)", "& ", re.sub(r"(?<=[a-z])(?=[A-Z])", " ", n)) for n in names]
    out = {}
    for j, y in ((0, fy), (1, fy - 1)):
        assert str(y) in " ".join(lines(p)[i0[j] - 14:i0[j] + 1]), (fy, y)
        v = row(p, "Total revenue from external customers", i0[j], len(names))
        out[y] = dict(zip(names, v))
    return out


GRP = {fy: groups(fy) for fy in TENK}


# ── the earnings releases of Q4 2017 to Q3 2021 ────────────────────────────────────────────────────────────────────────────────────
RELEASES = [((2017, 4), "0000715957-18-000004"), ((2018, 1), "0000715957-18-000016"), ((2018, 2), "0000715957-18-000025"),
            ((2018, 3), "0000715957-18-000034"), ((2018, 4), "0000715957-19-000004"), ((2019, 1), "0000715957-19-000010"),
            ((2019, 2), "0001564590-19-027216"), ((2019, 3), "0001564590-19-039273"), ((2019, 4), "0001564590-20-004125"),
            ((2020, 1), "0001564590-20-021004"), ((2020, 2), "0001564590-20-035021"), ((2020, 3), "0001564590-20-050871"),
            ((2020, 4), "0001564590-21-005655"), ((2021, 1), "0001564590-21-022989"), ((2021, 2), "0001564590-21-041910"),
            ((2021, 3), "0001564590-21-054738")]
NEXTP = {1: "Q2 {y} print (late July or early August)", 2: "Q3 {y} print (late October or early November)",
         3: "Q4 {y} print (late January or mid-February)", 4: "Q1 {y1} print (late April or early May)"}


def era(fy, q):
    """The segment set a release prints: 'A' Power Delivery, Power Generation, Gas Infrastructure (and Southeast Energy from Q1 2019); 'B'
    from the Q4 2019 release (the December 2019 realignment); 'C' from the Q3 2020 release (the September 2020 update)."""
    return "A" if (fy, q) < (2019, 4) else "B" if (fy, q) < (2020, 3) else "C"


ERA_GEN = {"A": ["Power Generation"], "B": ["Dominion Energy Virginia", "Contracted Generation"], "C": ["Dominion Energy Virginia", "Contracted Assets"]}
ERA_INFRA = {"A": ["Power Delivery", "Gas Infrastructure"], "B": ["Gas Transmission & Storage", "Gas Distribution"], "C": ["Gas Distribution"]}
ERA_OUT = {"A": ["Southeast Energy"], "B": ["Dominion Energy South Carolina"], "C": ["Dominion Energy South Carolina"]}


def sched1(p, block=0):
    """Schedule 1's three-month block (block=0) or twelve-month block (block=1, the Q4 releases): each segment's operating earnings,
    operating and reported earnings ($M), operating and reported EPS, shares."""
    s = findp(p, "Schedule 1")
    if block:
        s = [i for i, x in enumerate(lines(p)) if i > s and re.match(r"\(millions, except (earnings per share|per share amounts)\) \| Twelve months ended", x)][0]
    e = [i for i, x in enumerate(lines(p)) if i > s and x.startswith("Earnings Per Share (EPS)")][0]
    end = [i for i, x in enumerate(lines(p)) if i > e and x.startswith("Common Shares Outstanding (average, diluted)")][0]
    b = [i for i in range(s, e) if lines(p)[i] == "By segment:"][0]
    seg = {}
    for k in range(b + 1, e):
        c = [x.strip() for x in lines(p)[k].split("|")]
        if c[0].startswith(("$", "Corporate and Other")) or re.fullmatch(r"\$?\s?\(?[\d,]+\)?", c[0]):
            if c[0].startswith("Corporate"):
                continue
            break
        name = re.sub(r"\s*\d(, \d)*$", "", c[0]).strip()
        v = [num(x) for x in c[1:] if x.strip()]
        CHECK.setdefault(p, []).append(lines(p)[k])
        seg[name] = v[:2]
    op = row(p, "OPERATING EARNINGS", s, 3, e)
    gaap = row(p, ["REPORTED EARNINGS", "REPORTED EARNINGS1"], s, 3, e, foot=True)
    sh_line = lines(p)[end]
    CHECK[p].append(sh_line)
    sh = [num(c) for c in sh_line.split("|")[1:] if c.strip()]
    ope = row(p, "OPERATING EARNINGS", e, 3, end)
    gpe = row(p, ["REPORTED EARNINGS", "REPORTED EARNINGS1"], e, 3, end, foot=True)
    return {"seg": seg, "op_m": op[:2], "gaap_m": gaap[:2], "shares": sh[:2], "eps_op": ope[:2], "eps_gaap": gpe[:2]}


def stmt_rev(p):
    """The release's own consolidated statement of income: operating revenue (quarter, year-ago quarter, and the year-to-date columns
    where printed), and the diluted EPS from continuing operations where the release prints it (Q3 2020 on)."""
    s = [i for i, x in enumerate(lines(p)) if "CONSOLIDATED STATEMENTS OF INCOME" in x.upper()][0]
    v = row(p, "Operating Revenue", s, None, s + 14)
    cont = [x for x in lines(p)[s:s + 50] if x.startswith(("Reported Income (loss) per common share from continuing operations - diluted",
                                                           "Reported Income per common share from continuing operations - diluted"))]
    ce = None
    if cont:
        CHECK[p].append(cont[0])
        ce = [num(c) for c in cont[0].split("|")[1:] if c.strip()]
    return v, ce


REL_P, REL_ID, TABS, PRINTS = {}, {}, {}, []
for (fy, q), acc in RELEASES:
    p = path(acc, "EX-99*.rows.txt")
    REL_P[(fy, q)] = p
    label = f"Q{q} {fy}"
    sid = source(acc, p, f"Dominion Energy {label} earnings release (8-K, Item 2.02, exhibit 99)",
                 f"{label}: the consolidated statement of income (operating revenue), Schedule 1's segment and consolidated operating earnings "
                 "and EPS, reported (GAAP) earnings and EPS, the diluted share count, and the reconciliations of reported to operating earnings")
    REL_ID[(fy, q)] = sid
    s1 = sched1(p)
    tabs = recon(p)
    assert set(tabs) == {fy, fy - 1}, (label, sorted(tabs))
    for t_ in tabs.values():
        classify(t_)
    TABS[(fy, q)] = tabs
    cur_col, ago_col = f"{q}Q{fy % 100:02d}", f"{q}Q{(fy - 1) % 100:02d}"
    rec_now, rec_ago = recurring_in(tabs[fy], cur_col), recurring_in(tabs[fy - 1], ago_col)
    jq = tabs[fy]["cols"].index(cur_col)
    assert tabs[fy]["op"][jq] == s1["op_m"][0], (label, tabs[fy]["op"], s1["op_m"])
    operational = not rec_now and not rec_ago
    assert not operational, (label, "every print of the range carries a recurring item in one quarter or the other")
    day, filed = published(acc)
    rel_time = filed.split("(")[1].rstrip(")")
    e = era(fy, q)
    seg = s1["seg"]
    assert set(seg) == set(ERA_GEN[e]) | set(ERA_INFRA[e]) | ({"Southeast Energy"} if (fy, q) >= (2019, 1) and e == "A" else set()) \
        | ({"Dominion Energy South Carolina"} if e != "A" else set()), (label, sorted(seg))
    gen1, gen0 = sum(seg[n][0] for n in ERA_GEN[e]), sum(seg[n][1] for n in ERA_GEN[e])
    infra1, infra0 = sum(seg[n][0] for n in ERA_INFRA[e]), sum(seg[n][1] for n in ERA_INFRA[e])
    rev, cont = stmt_rev(p)
    cont_q = cont[:2] if cont else None
    eq, ep = cont_q if cont_q else s1["eps_gaap"]
    epct = pct(ep, eq) if ep > 0 else round(round((eq - ep) / abs(ep) * 100, 2), 1)
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "gen_m": gen1, "gen_prior_m": gen0,
           "infra_m": infra1, "infra_prior_m": infra0, "infra_parts": [[n, seg[n][0], seg[n][1]] for n in ERA_INFRA[e]],
           "gen_parts": [[n, seg[n][0], seg[n][1]] for n in ERA_GEN[e]],
           "op_m": s1["op_m"][0], "op_prior_m": s1["op_m"][1], "gaap_m": s1["gaap_m"][0], "gaap_prior_m": s1["gaap_m"][1]}
    m, m0 = s1["op_m"][0] / rev[0] * 100, s1["op_m"][1] / rev[1] * 100
    pr = {"quarter": label, "fy": fy, "q": q, "published": day, "filed": filed, "release_time": rel_time, "release": day, "source": sid,
          "raw": raw, "infra_label": " and ".join(ERA_INFRA[e]), "gen_label": " and ".join(ERA_GEN[e]),
          "gen_pct": pct(gen0, gen1), "infra_pct": pct(infra0, infra1),
          "eps_q": eq, "eps_q_prior": ep, "eps_pct": epct, "eps_basis": "as-reported",
          "eps_gaap": eq, "eps_gaap_prior": ep, "eps_op": s1["eps_op"][0], "eps_op_prior": s1["eps_op"][1],
          "recurring_items": [[n, v, next((b for a, b in rec_ago if a == n), 0.0)] for n, v in rec_now]
                             + [[n, 0.0, v] for n, v in rec_ago if n not in [a for a, _ in rec_now]],
          "diluted_shares_m": s1["shares"][0], "next_print": NEXTP[q].format(y=fy, y1=fy + 1),
          "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct(rev[1], rev[0]), "margin": round(m, 2), "margin_prior": round(m0, 2),
          "margin_bp": round((m - m0) * 100, 1)}
    out_seg = [n for n in ERA_OUT[e] if n in seg]
    pr["signal_note"] = ((f"the signals read {pr['gen_label']} (Generation) and {pr['infra_label']} (the delivery and energy line)"
                           + (f"; {', '.join(out_seg)} (SCANA's businesses, acquired 2019-01-01; {usd(seg[out_seg[0]][0])} vs "
                              f"{usd(seg[out_seg[0]][1])}) is in neither" if out_seg else "")
                           + ({"B": "; the December 2019 realignment, the year-ago quarter as the release recasts it",
                               "C": "; the September 2020 update (gas transmission and storage discontinued), the year-ago quarter as the "
                                    "release recasts it"}.get(e, ""))))
    usd2 = lambda x: f"${x:.2f}" if x >= 0 else f"$({abs(x):.2f})"
    rec_txt = "; ".join(f"{n} ({usd(a)} in the quarter, {usd(b)} a year earlier, pre-tax 'loss (income)': {RECURRING[n]})"
                        for n, a, b in pr["recurring_items"])
    scope = ("the release's diluted EPS from continuing operations" if cont_q else "the release's reported (GAAP) earnings per share")
    pr["eps_note"] = (f"reported EPS {usd2(eq)} vs {usd2(ep)} ({scope}"
                      + (f"; Schedule 1's reported {usd2(s1['eps_gaap'][0])} vs {usd2(s1['eps_gaap'][1])} with discontinued operations" if cont_q else "")
                      + f"); the release's operating ${s1['eps_op'][0]:.2f} vs ${s1['eps_op'][1]:.2f} also removes {rec_txt}, so the reported figure stands")
    if cont_q:
        pr["eps_scope"] = "continuing operations"
    PRINTS.append(pr)

PR = {(p["fy"], p["q"]): p for p in PRINTS}
assert all(p["release_time"] == "before the open" for p in PRINTS), [(p["quarter"], p["release_time"]) for p in PRINTS]
assert [p["quarter"] for p in PRINTS if p.get("eps_scope")] == ["Q3 2020", "Q4 2020", "Q1 2021", "Q2 2021", "Q3 2021"]
HDR_NOTES = {PR[k]["quarter"]: t[y]["hdr_note"] for k, t in TABS.items() for y in t if t[y].get("hdr_note")}
assert list(HDR_NOTES) == ["Q1 2021"], HDR_NOTES
assert [k for k, t in TABS.items() for y in t if t[y].get("tax_shift")] == [(2020, 3)]

# ── the Q4 8-K/A of 2018-02-27: the Q4 2017 release's reported earnings revised (the 2017 tax reform remeasurement) ─────────────────
_acc = "0001193125-18-059612"
_p = path(_acc, "8-K_A__*.rows.txt")
_px = path(_acc, "EX-99*.rows.txt")
_sid = source(_acc, _p, "Dominion Energy 8-K/A of 2018-02-27 (Item 2.02): the Q4 2017 release's reported earnings revised",
              "Q4 2017 and FY2017 reported net income and EPS, revised for the 2017 tax reform remeasurement")
_rq = sent(_p, "Subsequently, in connection with the preparation of the audited financial statements")
_s1 = sched1(_px)
_t12 = sched1(_px, block=1)
assert (_s1["gaap_m"][0], _s1["eps_gaap"][0], _t12["gaap_m"][0], _t12["eps_gaap"][0]) == (1312.0, 2.04, 2999.0, 4.72), (_s1, _t12)
PR[(2017, 4)]["revisions"] = [{"published": SOURCES[_sid]["published"], "source": _sid, "eps_gaap": 2.04, "gaap_m": 1312.0,
                               "fy_eps_gaap": 4.72, "fy_gaap_m": 2999.0, "note": f"'{_rq}' ({_sid})", "eps_q": 2.04,
                               "eps_pct": pct(PR[(2017, 4)]["eps_q_prior"], 2.04), "fy_eps": 4.72}]
assert SOURCES[_sid]["published"] == SOURCES[TK_ID[2017]]["published"] == "2018-02-27"


# ── the Q4 prints' full years ───────────────────────────────────────────────────────────────────────────────────────────────────────
T12 = {fy: sched1(REL_P[(fy, 4)], block=1) for fy in (2017, 2018, 2019, 2020)}
T12_REV = {fy: stmt_rev(REL_P[(fy, 4)]) for fy in (2017, 2018, 2019, 2020)}
for fy in (2017, 2018, 2019, 2020):                  # the year's own final list carries a recurring item: GAAP stands
    assert recurring_in(TABS[(fy, 4)][fy], "YTD"), fy
ITEMS_Q4 = {fy: [[lab, v[-1]] for lab, v in TABS[(fy, 4)][fy]["pre"].items() if v[-1]] for fy in (2017, 2018, 2019, 2020)}


def test_q4(fy):
    """The AAPL FY2002 test and its mirror on the Q4 release's listed one-offs, after tax: operating earnings less reported earnings (from
    continuing operations where printed) is every listed item after tax, the recurring marks among them; the one-offs are that less the
    recurring items' after-tax effect, which the release prints only pre-tax, so the test is decided where it holds for any tax rate on them
    (stated)."""
    t = TABS[(fy, 4)][fy]
    op = t["op"][-1]
    rep = t["reported"][-1]
    disc = sum(v[-1] or 0 for lab, v in t["pre"].items() if lab.startswith("Discontinued operations"))
    rec = sum(v[-1] or 0 for lab, v in t["pre"].items() if lab in RECURRING)
    return {"op_m": op, "reported_m": rep, "rec_pre_m": rec, "disc_pre_m": disc}


TQ = {fy: test_q4(fy) for fy in (2017, 2018, 2019, 2020)}
# 2017: listed items net $(710)M after tax (benefits: the tax reform remeasurement), the trusts' $46M pre-tax gain among them; the one-offs'
# net benefit is at most $710M plus that gain's after-tax effect, far under the $2,289M the year would earn without them: the mirror is not met
assert TQ[2017]["op_m"] - TQ[2017]["reported_m"] == 2289 - 3136 and TQ[2017]["rec_pre_m"] == -46.0
# 2018: listed items $204M after tax, the trusts' $170M pre-tax loss among them: the one-offs are at most $204M, far under $2,447M
assert TQ[2018]["op_m"] - TQ[2018]["reported_m"] == 204 and TQ[2018]["rec_pre_m"] == 170.0
# 2019: listed items $1,999M after tax with the trusts' $553M pre-tax gain netted in (so the one-offs are larger still) exceed the $1,448M of
# reported net income: distorted whatever the tax on the gain
assert TQ[2019]["op_m"] - TQ[2019]["reported_m"] == 1999 and TQ[2019]["rec_pre_m"] == -553.0 and 1999 > TQ[2019]["reported_m"]
# 2020: the release prints reported earnings with discontinued operations ($(401)M) and EPS from continuing operations ($1.82); per share,
# operating $3.54 less continuing $1.82 is $1.72 of listed items inside continuing operations after tax, net of the trusts' $335M and the
# hedging marks' $117M of pre-tax gains ($0.54 a share before tax); the one-offs stay under the year's $1.82 only if those gains keep less
# than $0.10 a share after tax, a tax rate above 81%: distorted (the release, from its date); the FY2020 10-K's figures confirm it below
assert TQ[2020]["rec_pre_m"] == -452.0 and T12[2020]["eps_op"][0] == 3.54 and T12_REV[2020][1][2] == 1.82
FY20_REC_PS = round(452 / T12[2020]["shares"][0], 2)
assert FY20_REC_PS == 0.54 and round(3.54 - 1.82, 2) == 1.72 and (1.82 - 1.72) / FY20_REC_PS < 0.19

AFT = {}
for fy in (2017, 2018, 2019, 2020):
    pr, T = PR[(fy, 4)], T12[fy]
    rv, cont = T12_REV[fy]
    eps = cont[2] if cont else T["eps_gaap"][0]
    rec = recurring_in(TABS[(fy, 4)][fy], "YTD")
    rtxt = "; ".join(f"{lab} ({usd(v)} pre-tax 'loss (income)': {RECURRING[lab]})" for lab, v in rec)
    items = "; ".join(f"{lab} {usd(v)}" for lab, v in ITEMS_Q4[fy])
    basis = "from continuing operations" if cont else "as reported"
    note = (f"{fy2(fy)} ${eps:.2f} {basis} from the Q4 {fy} release ({pr['source']}): the release's operating ${T['eps_op'][0]:.2f} also removes "
            f"{rtxt}, so the reported figure stands (the year's items, pre-tax: {items}); the 10-K replaces them")
    infra1 = sum(x[1] for x in pr["raw"]["infra_parts"])
    T12_SEG = T["seg"]
    e = era(fy, 4)
    g1, g0 = sum(T12_SEG[n][0] for n in ERA_GEN[e]), sum(T12_SEG[n][1] for n in ERA_GEN[e])
    i1, i0 = sum(T12_SEG[n][0] for n in ERA_INFRA[e]), sum(T12_SEG[n][1] for n in ERA_INFRA[e])
    a = {"fy": fy, "fy_label": fy2(fy), "eps_normalized": eps, "eps_basis": "as-reported",
         "revenue_usd_b": round(rv[2] / 1000, 3), "diluted_shares_m": T["shares"][0],
         "normalization_note": note, "restates": {},
         "sales_growth": pct(rv[3], rv[2]), "gen_pct": pct(g0, g1), "infra_pct": pct(i0, i1), "gen_m": g1, "infra_m": i1,
         "carried_note": f"the pre-tax margin and tax rate for the EPS check stay the FY{fy - 1} 10-K's (display only)",
         "raw": {"rev_m": [rv[3], rv[2]], "op_m": T["op_m"], "gen_m": [g0, g1], "infra_m": [i0, i1], "eps_op": T["eps_op"], "eps_gaap": T["eps_gaap"]}}
    m = T["op_m"][0] / rv[2] * 100
    a["margin"] = round(m, 2)
    a["margin_note"] = (f"{fy2(fy)} operating earnings margin {m:.2f}%: operating earnings ${T['op_m'][0]:,.0f}M on operating revenue "
                        f"${rv[2]:,.0f}M ({pr['source']})")
    if fy in (2017, 2018):
        t = TQ[fy]
        adj = t["op_m"] - t["reported_m"]
        a["test_note"] = (f"{fy2(fy)} kept: the release's listed items net {usd(adj)} after tax ({'benefits' if adj < 0 else 'charges'}), "
                          f"the trusts' {usd(t['rec_pre_m'])} pre-tax 'loss (income)' among them; the one-offs alone meet neither the AAPL "
                          f"FY2002 test nor its mirror against the {usd(t['reported_m'])} reported (the {usd(t['op_m'])} without them)")
    elif fy == 2019:
        a["excluded"] = (f"FY19 ${eps:.2f} as reported (the Q4 2019 release, {pr['source']}) excluded as distorted (the AAPL FY2002 test): the "
                         f"release's listed items, {usd(TQ[2019]['op_m'] - TQ[2019]['reported_m'])} after tax with the trusts' $553M pre-tax "
                         f"gain netted in (the one-offs alone larger still: the SCANA merger and integration costs, the Virginia asset "
                         f"retirements, the SCANA tax write-off), exceed its {usd(TQ[2019]['reported_m'])} reported net income; no filing "
                         "prints the year's EPS excluding only them")
    else:
        a["excluded"] = (f"FY20 ${eps:.2f} from continuing operations (the Q4 2020 release, {pr['source']}) excluded as distorted (the AAPL "
                         f"FY2002 test): operating EPS $3.54 less the $1.82 is $1.72 a share of listed items inside continuing operations "
                         f"after tax, net of the trusts' and the hedging marks' $452M of pre-tax gains ($0.54 a share); the one-offs (the "
                         "planned early retirement of Virginia generation, the merchant solar charges, the customer credits and arrears, the "
                         "SCANA litigation and integration costs) exceed $1.82 unless those gains keep less than $0.10 a share after tax")
        a["restates"] = {"eps": {"2019": cont[3]}, "revenue_usd_b": {"2019": round(rv[3] / 1000, 3)}}
        a["normalization_note"] += (f"; the release restates FY19 from continuing operations (${cont[3]:.2f}, revenue ${rv[3]:,.0f}M: the gas "
                                    "transmission and storage operations discontinued)")
    pr["fy_actual"] = a
    AFT[fy] = a


# ── the history vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────────
OLD_V = {v["fy_label"]: v for v in old["history_vintages"]}
V16 = OLD_V["FY16"]
# the operating years kept in every later vintage while the later releases' tables for those years list only one-offs: 2010 and 2014-2016
# (2016's last table is the Q4 2017 release's, asserted)
OP_YEARS = {y: (V16["eps_normalized"][str(y)], V16["eps_sources"][str(y)], V16["eps_published"][str(y)]) for y in (2010, 2014, 2015, 2016)}
assert [OP_YEARS[y][0] for y in (2010, 2014, 2015, 2016)] == [3.34, 3.43, 3.44, 3.80]
assert not recurring_in(TABS[(2017, 4)][2016], "YTD") and TABS[(2017, 4)][2016]["op"][-1] == 2347.0

EXCL = {}       # {vintage fy: {year: reason}}
FY19_10K = (f"FY19 ${SEL[2019][2019]['eps']:.2f} ({TK_ID[2019]}) excluded as distorted (the AAPL FY2002 test): the 10-K's net income "
            f"attributable to Dominion Energy, ${SEL[2019][2019]['inc_m']:,.0f}M, against operating earnings of $3,447M (the Q4 2019 release) "
            "leaves $2,089M of listed items after tax with the trusts' gain netted in ('" + FOOT_Q[2019][1][:170] + "...'); no filing prints "
            "the year's EPS excluding only the one-offs")
FY19_RE = (f"FY19 ${SEL[2020][2019]['eps']:.2f} from continuing operations ({TK_ID[2020]}) still distorted on the restated year (the WFC "
           f"re-test): ${SEL[2020][2019]['inc_m']:,.0f}M of continuing net income against the restated operating earnings of $2,875M (the Q4 "
           "2020 release's 2019 table) leaves $2,222M of listed items after tax, the trusts' gain netted in")
FY20_10K = (f"FY20 ${SEL[2020][2020]['eps']:.2f} from continuing operations ({TK_ID[2020]}) excluded as distorted (the AAPL FY2002 test): "
            f"operating earnings of $3,006M (the Q4 2020 release) less the 10-K's ${SEL[2020][2020]['inc_m']:,.0f}M is $1,423M of listed items "
            "after tax inside continuing operations, net of the trusts' gain, which the 10-K states as '$264 million after-tax net gain', so "
            "the one-offs are at least $1,687M, more than the year's income (the hedging marks' gain would add more); the 10-K's own list of "
            "the larger charges ('" + FOOT_Q[2020][2][:160] + "...') is not complete, so it is not the test")
assert SEL[2019][2019]["inc_m"] == 1358 and 3447 - 1358 > 1358
assert SEL[2020][2019]["inc_m"] == 653 and 2875 - 653 > 653 and TABS[(2020, 4)][2019]["op"][-1] == 2875.0
assert SEL[2020][2020]["inc_m"] == 1583 and 3006 - 1583 + 264 > 1583 and "$264 million after-tax net gain" in FOOT_Q[2020][2]
EXCL[2019] = {2019: FY19_10K}
EXCL[2020] = {2019: FY19_RE, 2020: FY20_10K}


def vintage(fy):
    yrs = list(range(fy - 9, fy + 1))
    eps, src, pub, rev, rsrc, sh, ssrc, spub = {}, {}, {}, {}, {}, {}, {}, {}
    for y in yrs:
        k = str(y)
        newer = [f_ for f_ in range(fy, 2016, -1) if f_ in SEL and y in SEL[f_]]
        if y in OP_YEARS:                            # 2010 and 2014-2016: the company's operating figures, as the FY2016 vintage holds them
            eps[k], src[k], pub[k] = OP_YEARS[y]
        elif newer:                                  # GAAP (from continuing operations where reported), the latest 10-K that reports it
            eps[k], src[k] = SEL[newer[0]][y]["eps"], TK_ID[newer[0]]
            pub[k] = SOURCES[src[k]]["published"]
        else:
            eps[k], src[k], pub[k] = V16["eps_normalized"][k], V16["eps_sources"][k], V16["eps_published"][k]
        if newer:
            rev[k], rsrc[k] = round(SEL[newer[0]][y]["rev_m"] / 1000, 3), TK_ID[newer[0]]
        else:
            rev[k], rsrc[k] = V16["revenue_usd_b"][k], V16["revenue_sources"][k]
        v = next((f_ for f_ in range(fy, 2016, -1) if f_ in SHR and y in SHR[f_]), None)
        if v is not None:
            sh[k], ssrc[k] = SHR[v][y], TK_ID[v]
            spub[k] = SOURCES[TK_ID[v]]["published"]
        else:
            sh[k], ssrc[k], spub[k] = V16["diluted_shares_m"][k], V16["shares_sources"][k], V16["shares_published"][k]
    return eps, src, pub, rev, rsrc, sh, ssrc, spub


MERCH_Q = {2017: sent(TK[2017], "Variability in earnings provided by Dominion Energy’s nonrenewable merchant fleet"),
           2018: sent(TK[2018], "Variability in earnings provided by Dominion Energy’s nonrenewable merchant assets"),
           2019: sent(TK[2019], "Variability in earnings provided by Millstone"),
           2020: sent(TK[2020], "Variability in earnings provided by Millstone")}
TRANS_Q = {fy: sent(TK[fy], "However, such expenditures, if material, could make the Companies’ facilities uneconomical to operate") for fy in TENK}
GHG_Q = {fy: TRANS_Q[fy] for fy in TENK}
RES_Q = {2017: sent(TK[2017], "Wexpro develops and produces natural gas from reserves supplied to Questar Gas under a cost-of-service framework"),
         2018: sent(TK[2018], "Wexpro develops and produces natural gas from reserves supplied to Questar Gas under a cost-of-service framework"),
         2019: sent(TK[2019], "Wexpro’s gas development and production operations serve over half of Questar Gas’ gas supply requirements"),
         2020: sent(TK[2020], "Wexpro’s gas development and production operations serve over half of Questar Gas’ gas supply requirements")}
DIV_Q = {fy: sent(TK[fy], f"In December {fy}, Dominion Energy’s Board of Directors established an annual dividend rate for {fy + 1}") for fy in TENK}
DIV_A = {2017: 3.34, 2018: 3.67, 2019: 3.76, 2020: 2.52}
EV_Q = {fy: sent(TK[fy], "In September 2019, Virginia Power filed a revised plan which") for fy in (2019, 2020)}
for fy in TENK:
    assert f"${DIV_A[fy]:.2f}" in DIV_Q[fy], (fy, DIV_Q[fy])
    for w in ("cyclical", "cloud", "e-commerce", "ecommerce", "streaming", "crypto", "bitcoin", "blockchain", "digital currenc", "proved reserves"):
        absent(TK[fy], w)
for fy in (2017, 2018):
    absent(TK[fy], "electric vehicle")
assert count(TK[2019], "electric vehicle") == 1 and count(TK[2020], "electric vehicle") == 4   # all on the same pilot program
EV_Q[2020] += " ... " + sent(TK[2020], "In March 2020, the Virginia Commission issued an order approving $212 million of costs")


def theme_reads(fy):
    r = {"CLOUD": f"out of scope: the FY{fy} 10-K does not contain the word 'cloud' (asserted)",
         "ECOMMERCE": f"out of scope: the FY{fy} 10-K contains neither 'e-commerce' nor 'ecommerce' (asserted); a utility's sales are not retail",
         "STREAMING": f"out of scope: the FY{fy} 10-K does not contain the word 'streaming' (asserted)",
         "ENERGY_TRANSITION": (f"in scope and on the watch list: the FY{fy} 10-K says Dominion holds gas reserves through Wexpro ('{RES_Q[fy]}'), "
                               f"and of the greenhouse gas rules '{TRANS_Q[fy]}' (the SO and NEE rule: a holder of reserves, company-acknowledged, "
                               "no market read)")}
    if fy >= 2018:
        r["EV"] = (f"out of scope: battery-electric vehicles displace internal combustion powertrains, auto parts and fuel retail, none a "
                   f"business of Dominion's; " + (f"the FY{fy} 10-K does not contain the words 'electric vehicle' (asserted)" if fy == 2018 else
                   f"the FY{fy} 10-K's 'electric vehicle' words are a charging pilot of its own utility ('{EV_Q[fy]}'): load it serves, not a "
                   "displacement (the AEP and EIX reading)"))
    if fy >= 2019:
        r["CRYPTO"] = (f"out of scope: its scope names payments networks, banks, exchanges and remittance, no utility; the FY{fy} 10-K contains "
                       "neither 'crypto', 'bitcoin', 'blockchain' nor 'digital currency' (asserted)")
    return r


BUSINESS = {2017: ("Power Delivery (electric transmission and distribution), Power Generation (the utility and merchant generation fleets) "
                   "and Gas Infrastructure (gas transmission, storage and distribution, Cove Point LNG, Questar Gas, Wexpro and Questar Pipeline)"),
            2018: ("Power Delivery, Power Generation and Gas Infrastructure, and from January 2019 Southeast Energy (SCANA's South Carolina "
                   "electric and gas utility and its North Carolina gas utility)"),
            2019: ("Dominion Energy Virginia (Virginia Power's distribution, transmission and regulated generation), Gas Transmission & Storage "
                   "(with Cove Point LNG), Gas Distribution (with Wexpro), Dominion Energy South Carolina and Contracted Generation (the "
                   "merchant fleet)"),
            2020: ("Dominion Energy Virginia, Gas Distribution (with Wexpro), Dominion Energy South Carolina and Contracted Assets (the "
                   "nonregulated generation fleet and the retained Cove Point interest); the gas transmission and storage operations sold to "
                   "BHE or under contract are discontinued")}


def basis_txt(eps, src, fy):
    out = []
    for y, e in eps.items():
        y = int(y)
        if y <= 2009:
            out.append(f"{y} ${e:.2f} as the FY2016 vintage holds it ({src[str(y)]})")
        elif y in (2010, 2014, 2015, 2016):
            out.append(f"{y} ${e:.2f} operating ({src[str(y)]}: every item the year's last table excludes is a one-off)")
        elif y in (2011, 2012, 2013):
            out.append(f"{y} ${e:.2f} GAAP from continuing operations ({src[str(y)]}), as the FY2016 vintage reads it")
        else:
            out.append(f"{y} ${e:.2f} GAAP{' from continuing operations' if fy == 2020 else ''} ({src[str(y)]}): the year's reconciliation "
                       "leaves the decommissioning trusts' net gains or losses out (recurring)")
    return "; ".join(out)


VINTAGES = []
OPM = {fy: (T12[fy]["op_m"][0], PR[(fy, 4)]["source"]) for fy in TENK}
for fy in TENK:
    eps, src, pub, rev, rsrc, sh, ssrc, spub = vintage(fy)
    st, g = STM[fy], GRP[fy]
    names = list(g[fy])
    cons = [n for n in names if "Consolidated" in n or "Total" in n][0]
    segs = [n for n in names if n not in (cons, "Corporate and Other", "Adjustments & Eliminations")]
    assert set(segs) <= {"Power Delivery", "Power Generation", "Gas Infrastructure", "Dominion Energy Virginia", "Gas Transmission & Storage",
                         "Gas Distribution", "Dominion Energy South Carolina", "Contracted Generation", "Contracted Assets"}, (fy, names)
    grp = []
    for n in segs:
        g0 = g[fy - 1].get(n, 0)
        grp.append([n, round(g[fy][n] / 1000, 3), pct(g0, g[fy][n]) if g0 > 0 else None])
    rest1 = g[fy][cons] - sum(g[fy][n] for n in segs)
    rest0 = g[fy - 1][cons] - sum(g[fy - 1].get(n, 0) for n in segs)
    grp.append(["Corporate and eliminations", round(rest1 / 1000, 3), pct(rest0, rest1) if rest0 > 0 and rest1 > 0 else None])
    grp.sort(key=lambda x: -x[1])
    opm, opm_src = OPM[fy]
    r_last = rev[str(fy)] * 1000
    seg = SEG[fy]
    gen1, gen0 = sum(seg[fy][n] for n in GEN_SEGS[fy]), sum(seg[fy - 1][n] for n in GEN_SEGS[fy])
    inf1, inf0 = sum(seg[fy][n] for n in INFRA_SEGS[fy]), sum(seg[fy - 1][n] for n in INFRA_SEGS[fy])
    ex = EXCL.get(fy, {})
    norm_txt = ("EPS: the company's operating EPS where every item it excludes is a one-off, GAAP diluted EPS (from continuing operations "
                "where reported) otherwise, each year from the latest filing public by the vintage that reports it: " + basis_txt(eps, src, fy))
    if fy == 2020:
        norm_txt += f"; '{FY20_DISC_Q}' ({TK_ID[2020]}): 2016-2020 from continuing operations, 2011-2015 as first reported (a seam)"
    v = {
        "published": SOURCES[TK_ID[fy]]["published"],
        "sources": sorted(set([TK_ID[fy]] + list(src.values()) + list(rsrc.values()) + list(ssrc.values()) + [opm_src]), key=lambda s: int(s[1:])),
        "company": COMPANY, "exchange": "NYSE",
        "business_line": BUSINESS[fy],
        "fy_label": fy2(fy),
        "fiscal_year_ends": {str(y): f"{y}-12-31" for y in range(fy - 9, fy + 1)},
        "eps_normalized": eps, "eps_sources": src, "eps_published": pub,
        "normalization": norm_txt,
        "revenue_usd_b": rev, "revenue_sources": rsrc,
        "diluted_shares_m": sh, "shares_sources": ssrc, "shares_published": spub,
        "shares_note": "diluted average shares, each year from the latest statement of income that reports it (earlier years as the earlier vintages hold them)",
        "prev_fy_margin": round(opm / r_last * 100, 2),
        "prev_fy_margin_note": f"{fy2(fy)} operating earnings margin {opm / r_last * 100:.2f}%: operating earnings ${opm:,.0f}M ({opm_src}) on operating revenue ${r_last:,.0f}M ({rsrc[str(fy)]})",
        "check_pretax_margin": round(st["pretax_m"] / r_last * 100, 2),
        "check_pretax_note": f"{fy2(fy)} income from {'continuing ' if fy == 2020 else ''}operations before income taxes ${st['pretax_m']:,.0f}M on ${r_last:,.0f}M ({TK_ID[fy]}; display only)",
        "tax_rate": round(st["tax_m"] / st["pretax_m"], 3),
        "tax_note": f"{fy2(fy)} income tax expense ${st['tax_m']:,.0f}M on pre-tax ${st['pretax_m']:,.0f}M ({TK_ID[fy]}; display only)",
        "prev_fy_sales_growth": pct(rev[str(fy - 1)], rev[str(fy)]),
        "prev_fy_gen_m": gen1, "prev_fy_gen_pct": pct(gen0, gen1), "prev_fy_infra_m": inf1, "prev_fy_infra_pct": pct(inf0, inf1),
        "gen_label": " and ".join(GEN_SEGS[fy]), "infra_label": " and ".join(INFRA_SEGS[fy]),
        "dividend_annual": DIV_A[fy], "dividend_note": f"'{DIV_Q[fy]}' ({TK_ID[fy]})",
        "cash_b": round(st["cash_m"] / 1000, 3), "fcf_b": round((st["ocf_m"] - st["capex_m"]) / 1000, 3), "fcf_label": fy2(fy),
        "fcf_note": f"net cash provided by operating activities ${st['ocf_m']:,.0f}M less plant construction and other property additions ${st['capex_m']:,.0f}M ({TK_ID[fy]})",
        "cash_return_text": (f"repurchases of common stock ${st['rep_m']:,.0f}M, " if st["rep_m"] else "no repurchase of common stock, ")
                            + f"issuance of common stock ${st['iss_m']:,.0f}M and common dividends ${st['div_m']:,.0f}M in {fy} ({TK_ID[fy]} cash flows)",
        "groups": grp, "groups_basis": f"{fy2(fy)} total revenue from external customers by segment ({TK_ID[fy]}; Corporate and the adjustments and eliminations as the rest of the consolidated total)",
        "margin_signal_name": "Operating earnings margin",
        "why": (f"'{SEG_Q[fy]}' ({TK_ID[fy]}); '{MERCH_Q[fy]}' ({TK_ID[fy]}); no FY{fy} 10-K word 'cyclical' (asserted); among the "
                f"rules it faces: '{GHG_Q[fy]}' ({TK_ID[fy]})" + (f"; '{REALIGN_20}' ({TK_ID[2020]})" if fy == 2020 else "")),
        "theme_note": f"the FY{fy} 10-K does not contain the word 'cloud' (asserted)",
        "theme_reads": theme_reads(fy),
        "transition_quote": TRANS_Q[fy], "reserves_quote": RES_Q[fy],
    }
    if ex:
        v["eps_excluded"] = {str(y): r for y, r in ex.items()}
    VINTAGES.append(v)
f["history_vintages"] += VINTAGES
assert [v["eps_normalized"]["2016"] for v in VINTAGES] == [3.80] * 4
assert [v["eps_normalized"]["2017"] for v in VINTAGES] == [4.72, 4.72, 4.72, 4.26]
assert [v["eps_normalized"].get("2018") for v in VINTAGES] == [None, 3.74, 3.74, 3.19]


# ── the guides: operating EPS ranges, each from the filing that states it; from each year's first reconciliation that leaves a recurring
# item out ('basis_statements') a guide gives no field ───────────────────────────────────────────────────────────────────────────────
GUIDES = []


def guide(fy, sid, doc, lo, hi, p, text, basis):
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_lo": lo, "eps_hi": hi,
                   "display": "'" + quote(p, text) + "'", "basis": basis})


B_OP = "operating earnings, as published (no reconciliation of the year's operating earnings public on its date shows a recurring item left out)"
B_REC = "operating earnings (the year's reconciliation leaves a recurring item out: see the basis statement)"
BULLETS = {2018: "$43 million net loss related to our investments in nuclear decommissioning trust.",
           2019: "$253 million net gain related to our investments in nuclear decommissioning trust funds.",
           2020: "$538 million net loss related to our investments in nuclear decommissioning trust funds.",
           2021: "$412 million net benefit associated with our nuclear decommissioning trust and mark-to-market impact of economic hedging activities."}
BASIS_STATEMENTS = []
for fy in (2018, 2019, 2020, 2021):
    k, rec = next((k, rec) for k in sorted(TABS) if k[0] == fy for rec in [recurring_in(TABS[k][fy], "YTD")] if rec)
    BASIS_STATEMENTS.append({"fy": fy, "published": PR[k]["published"], "source": PR[k]["source"], "quote": quote(REL_P[k], BULLETS[fy]),
                             "what": ("the decommissioning trusts' net gains or losses (a recurring mark)" if fy < 2020 else
                                      "the decommissioning trusts' net gains or losses and the mark-to-market impact of economic hedging activities (recurring marks)"),
                             "note": (f"the {PR[k]['quarter']} release's reconciliation of {fy} operating earnings leaves out "
                                      + "; ".join(f"{n} ({usd(v)} pre-tax 'loss (income)' year to date: {RECURRING[n]})" for n, v in rec)
                                      + ": the operating range is not the company's figure excluding only one-offs and no GAAP range is "
                                        "published; the last full year's EPS stands (the rollover rule)")})
assert [(b["fy"], b["published"]) for b in BASIS_STATEMENTS] == [(2018, PR[(2018, 1)]["published"]), (2019, PR[(2019, 1)]["published"]),
                                                                  (2020, PR[(2020, 1)]["published"]), (2021, PR[(2021, 1)]["published"])], BASIS_STATEMENTS
STATED = {b["fy"]: b["published"] for b in BASIS_STATEMENTS}
G = [(2018, (2017, 4), "Company introduces 2018 operating earnings guidance of $3.80 to $4.25 per share", 3.80, 4.25),
     (2018, (2018, 1), "Company expects to produce results that are above the midpoint of the reaffirmed full-year 2018 operating earnings guidance of $3.80 to $4.25 per share", 3.80, 4.25),
     (2018, (2018, 2), "Reaffirm full-year 2018 operating earnings guidance of $3.80 to $4.25 per share", 3.80, 4.25),
     (2018, (2018, 3), "Narrows full-year 2018 operating earnings guidance to $3.95 to $4.10 per share", 3.95, 4.10),
     (2019, (2018, 4), "Company initiates 2019 operating earnings guidance of $4.05 to $4.40 per share", 4.05, 4.40),
     (2019, (2019, 1), "Company affirms 2019 operating earnings guidance of $4.05 to $4.40 per share", 4.05, 4.40),
     (2019, (2019, 2), "Company affirms 2019 operating earnings guidance of $4.05 to $4.40 per share", 4.05, 4.40),
     (2019, (2019, 3), "Year-to-date results and our fourth-quarter outlook are supportive of a narrowing of our existing 2019 operating earnings guidance range to $4.15 to $4.30 per share.", 4.15, 4.30),
     (2020, (2019, 4), "Company initiates 2020 operating earnings guidance of $4.25 to $4.60 per share", 4.25, 4.60),
     (2020, (2020, 1), "Company affirms full-year 2020 operating earnings guidance of $4.25 to $4.60 per share", 4.25, 4.60),
     (2021, (2020, 4), "Company initiates 2021 operating earnings guidance of $3.70 to $4.00 per share", 3.70, 4.00),
     (2021, (2021, 1), "The company affirms its full-year 2021 operating earnings guidance range of $3.70 to $4.00 per share.", 3.70, 4.00),
     (2021, (2021, 2), "The company affirms its full-year 2021 operating earnings guidance range of $3.70 to $4.00 per share.", 3.70, 4.00),
     (2021, (2021, 3), "The company has narrowed its full-year 2021 operating earnings guidance range to $3.80 to $3.90 per share.", 3.80, 3.90)]
for fy, k, text, lo, hi in G:
    pub = PR[k]["published"]
    guide(fy, REL_ID[k], f"Dominion Energy Q{k[1]} {k[0]} earnings release", lo, hi, REL_P[k], text,
          B_REC if fy in STATED and pub >= STATED[fy] else B_OP)
# the 8-K of 2020-07-06 (Item 7.01, the GT&S sale to BHE and the Atlantic Coast Pipeline cancellation): the 2020 range revised for the assets
# to be divested, after 2020's basis statement (display only); its 2021 words ('grow around 10 to 11 percent') give no field; the Q2 and
# Q3 2020 releases restate it in words, and the 8-K of 2020-09-30 ('the top half of its revised $3.37 to $3.60 guidance range') too
_acc = "0001193125-20-187844"
_p = path(_acc, "8-K__*.rows.txt")
_sid = source(_acc, _p, "Dominion Energy 8-K of 2020-07-06 (Items 1.01 and 7.01): the GT&S sale to BHE and the revised 2020 guidance",
              "2020 operating earnings guidance revised for the assets to be divested (display only)")
guide(2020, _sid, "Dominion Energy 8-K of 2020-07-06", 3.37, 3.63, _p,
      "on July 5, 2020, Dominion Energy announced revised 2020 operating earnings guidance of $3.37 to $3.63 per share, compared to previous guidance of $4.25 to $4.60 per share.",
      B_REC)
GUIDES[-1]["words"] = "'" + quote(_p, "Dominion Energy expects 2021 operating earnings per share to grow around 10 to 11 percent") + "' (words, no field)"
assert GUIDES[-1]["published"] == "2020-07-07"
GUIDES.sort(key=lambda g: (g["published"], g["fy"]))
f["guides"] += GUIDES
f["basis_statements"] += BASIS_STATEMENTS

# ── dividends: the 2018 rate from the Q4 2017 release; 2019-2021's rates first appear in the 10-Ks (the vintages'); the 8-K of 2020-07-06's
# expected fourth-quarter 2020 payment ('approximately 63 cents') is an intention, unused ─────────────────────────────────────────────
k = (2017, 4)
_t = quote(REL_P[k], "And finally, in December the Dominion Energy Board of Directors established a 2018 dividend of $3.34 per share, subject to quarterly determination and declaration, that represented a 10 percent year-over-year increase.")
f["dividends"].append({"published": PR[k]["published"], "source": PR[k]["source"], "quarterly": round(3.34 / 4, 4),
                       "note": f"'{_t}' ({PR[k]['source']}): $3.34 a year, $0.8350 a quarter"})
quote(path("0001193125-20-187844", "EX-99.1__*.rows.txt"), "currently expects a fourth payment in December 2020 of approximately 63 cents")

f["prints"] += PRINTS

# ── checks and write ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
for k, v in old.items():                     # every earlier fact unchanged
    if isinstance(v, list):
        assert f[k][:len(v)] == v, k
    elif k != "sources":
        assert f[k] == v, k
assert all(f["sources"][s] == old["sources"][s] for s in old["sources"])
f["_doc"] = old["_doc"] + (" The 2018-2021 facts were appended by retro/generators/d/gen_d_1821.py (every earlier fact asserted unchanged; "
                           "retro/README.md, 'D 2018-2021'): each print's revenue and margin from the release's own statement of income; from "
                           "the December 2019 realignment the signals read the successor segments ('gen_parts', 'infra_parts'); the prints' "
                           "EPS from continuing operations where the release prints it ('eps_scope'); the vintages' excluded years "
                           "('eps_excluded'); each vintage carries its 10-K's reading of every live theme ('theme_reads', EV and CRYPTO "
                           "added) and the ENERGY_TRANSITION watch-list quotes.")
f["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][1:])))
out = A.out or os.path.join(REPO, "retro", "facts", "D.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_d_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, {len(SOURCES)} sources; "
      f"checklist {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
for p in PRINTS:
    print(p["quarter"], p["published"], p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["sales_pct"], p["margin_bp"], p["gen_pct"], p["infra_pct"],
          p.get("fy_actual", {}).get("eps_normalized"), p.get("fy_actual", {}).get("excluded", "")[:20])
