#!/usr/bin/env python3
"""Extend retro/facts/D.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-16), asserting that every earlier fact is unchanged.

The discipline of the 2008-2021 sheet (gen_d.py, gen_d_1013.py, gen_d_1417.py, gen_d_1821.py; retro/README.md, "D" to "D 2022-2026"): every
raw figure from its own row by label, every growth rate, margin and margin change computed, every quoted sentence asserted present in its own
filing, and a verbatim checklist written. Run (the downloads, CIK 715957):

    python3 retro/tools/edgar.py index 715957 <dir>
    python3 retro/tools/edgar.py fetch 715957 <dir> --from 2022-01-01 --to 2026-12-16 --forms 10-K 10-K/A 8-K 8-K/A
    python3 -I retro/generators/d/gen_d_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/D.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_d_2226.json

--facts-in is the 2008-2021 sheet (default: retro/facts/D.json, which must then hold no fact published in 2022 or later; the generator
refuses a sheet that already holds one). What it appends: five history vintages (the FY2021-FY2025 10-Ks, each reserving Item 6, so each
takes its statement of income's three years and the earlier years are carried from the latest earlier vintage, the ten fiscal years to the
latest one; the excluded years 'eps_excluded'); the twenty earnings releases of Q4 2021 to Q3 2026 (each a print with the release's own
statement of income, the Q4 ones with their full year until the 10-K); every operating EPS guide of the range (the releases and the 8-K of
2024-03-01); the dates from which a release's reconciliation shows that a year's operating measure leaves a recurring item out
('basis_statements'); and each vintage's reading of every live theme on its own 10-K's words ('theme_reads', GENAI and GLP1 added). From
2022 the releases' reconciliation tables are read from the text rows (the HTML layouts vary from release to release): the quarters fill from
the left, so a row with q + 1 figures is the q quarters and the year to date, and a row with five figures is all four quarter columns (the
later ones printed '-') and the year to date; every detail block is asserted to sum to its main block and reported earnings plus the
adjustments to equal operating earnings in every column. The 2023 realignment is read through the signals' successor segments.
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
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/d -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/); keep it outside the repo")
_ap.add_argument("--facts-in", help="the 2008-2021 fact sheet to extend (default retro/facts/D.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/D.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_d_2226.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
START, CUT = "2022-01-01", "2026-12-16"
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


assert max(_dates(old)) < START, "the input sheet already holds a fact published in 2022 or later"
f = copy.deepcopy(old)
SOURCES = f["sources"]
NEXT = [max(int(k[1:]) for k in SOURCES) + 1]          # D111 on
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


usd2 = lambda x: f"${x:.2f}" if x >= 0 else f"$({abs(x):.2f})"
NUMT = re.compile(r"\(?\$?\s?\(?-?[\d,]*\.?\d+\)?|\$?\s?-|—")


def nums(cells):
    """A text row's figures (a '$ -' or '-' cell is a blank or zero column, kept as 0.0)."""
    out = []
    for c in cells:
        c = c.strip()
        if not c or c in ("$",):
            continue
        assert NUMT.fullmatch(c), ("not a figure", c)
        out.append(num(c))
    return out


# ── the earnings releases' reconciliation tables (Schedules 2 and 3), read from the text rows ─────────────────────────────────────────
HDRT = re.compile(r"([1-4]Q\d\d)")


def recon(p, fy, q):
    """{year: {"cols", "pre": {label: figures}, "tax": {label: figures}, "pre_main", "tax_main", "reported", "op"}} for the release of Q`q`
    `fy`: the current year's table (q quarters filled) and the year before (all four). A row with n + 1 figures is the n quarters filled and
    the year to date; a row with five figures is the four quarter columns and the year to date (the empty later quarters printed '-', each
    asserted zero). The detail rows sum to the main block's lines in every column and reported earnings plus both lines equal operating
    earnings (the alignment checks)."""
    L = lines(p)
    out = {}
    for year, filled in ((fy, q), (fy - 1, 4)):
        s = next(i for i, x in enumerate(L) if re.match(rf"Schedule [23] - Reconciliation of {year} Reported Earnings to Operating Earnings", x))
        h = next(i for i in range(s, s + 40) if L[i].startswith("(millions, except per share amounts) |") and f"YTD {year}" in L[i])
        cols = [f"{k}Q{year % 100:02d}" for k in range(1, 5)] + [f"YTD {year}"]
        CHECK.setdefault(p, []).append(L[h])

        def vals(x, lab_cells=1):
            cells = x.split("|")[lab_cells:]
            v = nums(cells)
            if len(v) == filled + 1:
                return v[:filled] + [0.0] * (4 - filled) + [v[-1]]
            assert len(v) == 5 and all(z == 0 for z in v[filled:4]), (p, year, x)
            return v
        tab = {"cols": cols, "pre": {}, "tax": {}}
        k = h + 1
        while not L[k].startswith("(1) Adjustments to reported earnings are reflected") and not L[k].startswith("1) Adjustments to reported earnings"):
            c = L[k].split("|")
            lab = label_of(c[0])
            if lab.startswith("Reported earnings") and "per share" not in lab:
                tab["reported"] = vals(L[k])
            elif lab.startswith("Operating earnings") and "per share" not in lab:
                tab["op"] = vals(L[k])
            elif lab.startswith("Pre-tax loss (income)"):
                tab["pre_main"] = vals(L[k])
            elif lab.startswith("Income tax"):
                tab["tax_main"] = vals(L[k])
            elif lab.startswith("Reported earnings per share"):
                tab["eps_rep"] = vals(L[k])
            elif lab.startswith("Operating earnings") and "per share" in lab:
                tab["eps_op"] = vals(L[k])
            elif lab.startswith("Common shares outstanding"):
                tab["shares"] = vals(L[k])
            CHECK[p].append(L[k])
            k += 1
        k += 1
        assert all(HDRT.search(x) for x in L[k].split("|")[:4]), (p, year, L[k])
        k += 1
        assert L[k].startswith("Pre-tax loss (income)"), (p, year, L[k])
        sect = "pre"
        k += 1
        while True:
            x = L[k]
            c = x.split("|")
            first = c[0].strip()
            if first.startswith("Income tax expense (benefit)") or first.startswith("Income tax"):
                sect = "tax"
                k += 1
                continue
            if NUMT.fullmatch(first):                      # an unlabelled total row
                v = vals(x, 0)
                tab[sect + "_total"] = v
                CHECK[p].append(x)
                if sect == "tax":
                    break
                k += 1
                continue
            lab = label_of(first).replace("*", "").strip()
            v = vals(x)
            assert lab not in tab[sect], (p, year, lab)
            tab[sect][lab] = v
            CHECK[p].append(x)
            k += 1
        for j in range(5):
            for sect in ("pre", "tax"):
                s_ = sum(v[j] for v in tab[sect].values())
                assert abs(s_ - tab[sect + "_main"][j]) < 1.5 and abs(tab[sect + "_total"][j] - tab[sect + "_main"][j]) < 1.5, (p, year, sect, j)
            if j < filled or j == 4:
                assert abs(tab["reported"][j] + tab["pre_main"][j] + tab["tax_main"][j] - tab["op"][j]) < 1.5, (p, year, j)
        out[year] = tab
    return out


def sched1(p, block=0):
    """Schedule 1's three-month block (block=0) or the year-to-date / twelve-month block (block=1): each segment's operating earnings,
    operating and reported earnings ($M), operating and reported EPS, shares. From 2025 the two blocks are columns of one table (three
    figures each: the period, the year before, the change)."""
    L = lines(p)
    s = findp(p, "Schedule 1")
    e = [i for i, x in enumerate(L) if i > s and x.startswith("Earnings Per Share (EPS)")][0]
    end = [i for i, x in enumerate(L) if i > e and x.startswith("Common Shares Outstanding (average, diluted)")][0]
    if e - s > 30 or True:
        pass
    wide = "Twelve Months Ended" in L[s + 2] or "Nine Months Ended" in L[s + 2] or "Six Months Ended" in L[s + 2] or "Twelve months ended" in L[s + 2]
    if block and not wide:
        s = [i for i, x in enumerate(L) if i > end and re.match(r"\(millions, except (earnings per share|per share amounts)\) \| Twelve months ended", x)][0]
        e = [i for i, x in enumerate(L) if i > s and x.startswith("Earnings Per Share (EPS)")][0]
        end = [i for i, x in enumerate(L) if i > e and x.startswith("Common Shares Outstanding (average, diluted)")][0]
    off = 3 if (block and wide) else 0
    pick = lambda v: v[off:off + 2]
    b = [i for i in range(s, e) if L[i] == "By segment:"][0]
    seg = {}
    for k in range(b + 1, e):
        c = [x.strip() for x in L[k].split("|")]
        if c[0].startswith("Corporate and Other"):
            CHECK.setdefault(p, []).append(L[k])
            continue
        if NUMT.fullmatch(c[0]):
            break
        name = re.sub(r"\s*\d(, \d)*$", "", c[0]).strip()
        seg[name] = pick(nums(c[1:]))
        CHECK.setdefault(p, []).append(L[k])
    op = pick(row(p, ["OPERATING EARNINGS", "OPERATING EARNINGS (non-GAAP)"], s, None, e))
    gaap = pick(row(p, ["REPORTED EARNINGS", "REPORTED EARNINGS1"], s, None, e, foot=True))
    sh_line = L[end]
    CHECK[p].append(sh_line)
    sh = nums(sh_line.split("|")[1:])
    sh = sh[2:4] if (block and wide) else sh[:2]
    ope = pick(row(p, ["OPERATING EARNINGS", "OPERATING EARNINGS (non-GAAP)"], e, None, end))
    gpe = pick(row(p, ["REPORTED EARNINGS", "REPORTED EARNINGS1"], e, None, end, foot=True))
    return {"seg": seg, "op_m": op, "gaap_m": gaap, "shares": sh, "eps_op": ope, "eps_gaap": gpe}


def stmt_rev(p):
    """The release's own consolidated statement of income: operating revenue (quarter, year-ago quarter, and the year-to-date columns), and
    the diluted EPS from continuing operations."""
    s = [i for i, x in enumerate(lines(p)) if "CONSOLIDATED STATEMENTS OF INCOME" in x.upper()][0]
    v = row(p, "Operating Revenue", s, None, s + 14)
    cont = [x for x in lines(p)[s:s + 50] if x.startswith(("Reported Income (loss) per common share from continuing operations - diluted",
                                                           "Reported Income per common share from continuing operations - diluted"))]
    CHECK[p].append(cont[0])
    ce = nums(cont[0].split("|")[1:])
    return v, ce


RELEASES = [((2021, 4), "0001564590-22-004686"), ((2022, 1), "0001564590-22-018027"), ((2022, 2), "0001564590-22-028303"),
            ((2022, 3), "0001193125-22-277422"), ((2022, 4), "0001193125-23-027680"), ((2023, 1), "0000950170-23-018083"),
            ((2023, 2), "0000950170-23-038322"), ((2023, 3), "0000950170-23-058513"), ((2023, 4), "0000950170-24-018433"),
            ((2024, 1), "0000950170-24-051575"), ((2024, 2), "0000950170-24-088954"), ((2024, 3), "0000950170-24-119806"),
            ((2024, 4), "0000950170-25-018408"), ((2025, 1), "0000950170-25-061447"), ((2025, 2), "0000950170-25-101108"),
            ((2025, 3), "0001193125-25-259408"), ((2025, 4), "0001193125-26-062432"), ((2026, 1), "0001193125-26-199099"),
            ((2026, 2), "0001193125-26-326812"), ((2026, 3), "0001193125-26-439883")]
# items of the reconciliations that are a recurring mark: a measure that leaves them out is not the company's figure excluding only
# one-offs (the NEE 2008-2009 reading of decommissioning-fund marks, kept since 2010; the mark-to-market impact of economic hedging
# activities from 2020, the NEE and WMB reading; and from the Q4 2024 release the mark-to-market of pension and OPEB plans, which the
# releases list with the other two as a 'net market' item, a remeasurement of every year: decided here, D's own reading of its marks)
NDT = "the net gains or losses on the nuclear decommissioning trusts' investments, booked every year (a recurring mark)"
HEDGE = "the mark-to-market impact of economic hedging activities, a mark of every period (recurring)"
PENSION = ("the mark-to-market of the pension and OPEB plans, a remeasurement of every year that the release lists with the trusts' and "
           "the hedges' marks as a 'net market' item (recurring)")
RECURRING = {"Net gain (loss) on NDT funds": NDT, "Net loss on NDT funds": NDT, "Net (gain) loss on NDT funds": NDT, "Net loss (gain) on NDT funds": NDT,
             "Net loss on Nuclear Decommissioning Trust (NDT) funds": NDT,
             "Mark-to-market impact of economic hedging activities": HEDGE, "Mark-to-market of pension and OPEB plans": PENSION}
# the one-offs, each a listed charge, gain, write-off, settlement, exit, storm, discontinued operation, sale, acquisition or merger cost or
# tax item (the kinds read as one-offs in 2000-2021): the regulated asset retirements, the nonregulated impairments, the Kewaunee, Hope Gas
# and solar sales, the real estate dispositions, the business review and the NextEra merger costs, the storms and severe weather, the
# discontinued gas transmission and storage and gas distribution operations, the tax items of the divestitures
ONE_OFF = {"Discontinued operations - Gas Transmission & Storage segment", "Discontinued operations", "Regulated asset retirements and other charges",
           "Regulated asset retirements and other charges (benefits)", "Sales of non-wholly-owned nonregulated solar facilities",
           "Merger litigation and integration charges", "Merger and integration-related costs", "Merger related costs", "Workplace realignment",
           "Storm damage and restoration costs", "Storm damage and restoration costs (income)", "DEV severe weather impacts",
           "Kewaunee decommissioning revision", "Sale of Kewaunee", "Sale of Hope Gas, Inc.", "Net loss (gain) on real estate dispositions",
           "Nonregulated asset impairment and other charges", "Nonregulated asset impairments and other charges",
           "Nonregulated asset impairments and other charges (benefits)", "Business review costs", "Liability management and financing",
           "Charges associated with interests in merchant renewable generation facilities", "Other"}
TAX_ROWS = {"Tax effect of above adjustments to reported earnings", "Deferred taxes associated with Hope Gas, Inc. divestiture",
            "Deferred taxes associated with sale of gas distribution operations", "Other"}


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


# ── the history vintages: the FY2021-FY2025 10-Ks (Item 6 reserved: each statement of income's three years) ───────────────────────────
TENK = {2021: "0001564590-22-006589", 2022: "0000950170-23-003287", 2023: "0000950170-24-019110", 2024: "0000950170-25-028387",
        2025: "0001193125-26-063120"}
TK, TK_ID = {}, {}
for fy, acc in TENK.items():
    p = path(acc, "10-K__*.rows.txt")
    TK[fy] = p
    TK_ID[fy] = source(acc, p, f"Dominion Energy, Inc. FY{fy} Form 10-K",
                       f"FY{fy} annual report (Item 6 reserved): the consolidated statements of income and cash flows, the EPS note's share "
                       "counts, the segment tables, Item 1 and Item 1A")


def statement(fy):
    """The consolidated statement of income's three years: {year: {rev_m, inc_m, eps}}: operating revenue, net income from continuing
    operations attributable to Dominion Energy and its diluted EPS; and the year's pre-tax income and income tax expense."""
    p = TK[fy]
    s = [i for i, x in enumerate(lines(p)) if x.startswith("Year Ended December 31, |") and lines(p)[i - 1] == "Consolidated Statements of Income"
         and lines(p)[i - 2] == "Dominion Energy, Inc."][0]
    yrs = [int(y) for y in re.findall(r"\d{4}", lines(p)[s])]
    assert yrs == [fy, fy - 1, fy - 2], (fy, lines(p)[s])
    CHECK.setdefault(p, []).append(lines(p)[s])
    rev = row(p, "Operating Revenue", s, 3, s + 4)
    a = next(i for i in range(s, s + 40) if lines(p)[i].lower() == "amounts attributable to dominion energy")
    inc = row(p, "Net income from continuing operations", a, 3, a + 2)
    d = next(i for i in range(s, s + 50) if lines(p)[i] == "EPS - Diluted")
    eps = row(p, "Net income from continuing operations", d, 3, d + 2)
    pti = row(p, [x.split(" |")[0] for x in lines(p)[s:s + 30] if x.startswith("Income from continuing operations including noncontrolling interests before income tax expense")][:1], s, 3, s + 30)
    tax = row(p, ["Income tax expense", "Income tax expense (benefit)"], s + 5, 3, s + 32)
    return {yrs[j]: {"rev_m": rev[j], "inc_m": inc[j], "eps": eps[j]} for j in range(3)}, pti[0], tax[0]


SEL, PTI = {}, {}
for fy in TENK:
    SEL[fy], a_, b_ = statement(fy)
    PTI[fy] = (a_, b_)
assert {y: SEL[2021][y]["eps"] for y in SEL[2021]} == {2021: 3.19, 2020: 1.82, 2019: 0.75}, SEL[2021]
assert {y: SEL[2022][y]["eps"] for y in SEL[2022]} == {2022: 1.08, 2021: 3.19, 2020: 1.82}, SEL[2022]
assert {y: SEL[2023][y]["eps"] for y in SEL[2023]} == {2023: 2.48, 2022: 0.41, 2021: 2.44}, SEL[2023]
assert {y: SEL[2024][y]["eps"] for y in SEL[2024]} == {2024: 2.20, 2023: 2.48, 2022: 0.22}, SEL[2024]
assert {y: SEL[2025][y]["eps"] for y in SEL[2025]} == {2025: 3.47, 2024: 2.09, 2023: 2.40}, SEL[2025]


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
    hdr = next(lines(p)[k] for k in range(s, s + 4) if re.match(r"Year Ended ?December 31, \|", lines(p)[k]))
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
# the signals' segments (retro/README.md, "D 2022-2026"): Dominion Energy Virginia and Contracted Assets for Generation, Gas Distribution for
# the delivery and energy line, as in 2020-2021; from the September 2023 realignment ('Effective September 2023, Dominion Energy revised its
# primary operating segments'), with the gas distribution operations sold to Enbridge discontinued, Dominion Energy Virginia and Contracted
# Energy (the successor of Contracted Assets: Millstone and the nonregulated fleet) for Generation, and no successor for the delivery and
# energy line: n/r (scored at BASE); Dominion Energy South Carolina is in neither, as in 2019-2021
GEN_SEGS = {2021: ["Dominion Energy Virginia", "Contracted Assets"], 2022: ["Dominion Energy Virginia", "Contracted Assets"],
            2023: ["Dominion Energy Virginia", "Contracted Energy"], 2024: ["Dominion Energy Virginia", "Contracted Energy"],
            2025: ["Dominion Energy Virginia", "Contracted Energy"]}
INFRA_SEGS = {2021: ["Gas Distribution"], 2022: ["Gas Distribution"], 2023: [], 2024: [], 2025: []}
SEG_Q = {fy: sent(TK[fy], "Dominion Energy manages its daily operations through") for fy in (2021, 2022, 2024, 2025)}
SEG_Q[2023] = sent(TK[2023], "Effective September 2023, Dominion Energy revised its primary operating segments")
for fy in TENK:
    assert all(n in SEG[fy][fy] for n in GEN_SEGS[fy] + INFRA_SEGS[fy]), (fy, sorted(SEG[fy][fy]))
    assert "Gas Distribution" not in SEG[fy][fy] or fy <= 2022, fy


def stmt(fy):
    """The consolidated statements of cash flows: year-end cash, operating cash flow, plant construction, repurchases, issuance, common
    dividends ($M, the fiscal year)."""
    p = TK[fy]
    c0 = [i for i, x in enumerate(lines(p)) if x.startswith("Net cash provided by operating activities |")][0] - 40
    ocf = row(p, "Net cash provided by operating activities", c0, 3)
    cap = row(p, "Plant construction and other property additions (including nuclear fuel)", c0, 3)
    has_rep = any(x.startswith("Repurchase of common stock |") for x in lines(p)[c0:c0 + 90])
    rep = row(p, "Repurchase of common stock", c0, 3) if has_rep else [0.0]
    iss = row(p, "Issuance of common stock", c0 + 40, 3)
    div = row(p, "Common dividend payments", c0, 3)
    cash = row(p, ["Cash, restricted cash and equivalents at end of year", "Cash, restricted cash and equivalents at end of period"], c0, 3)
    return {"ocf_m": ocf[0], "capex_m": -cap[0], "rep_m": -rep[0], "iss_m": iss[0], "div_m": -div[0], "cash_m": cash[0]}


STM = {fy: stmt(fy) for fy in TENK}


def groups(fy):
    """The segment note: total revenue from external customers by segment for the year and the year before."""
    p = TK[fy]
    i0 = [k for k, x in enumerate(lines(p)) if x.startswith("Total revenue from external customers |")]
    hdr = next(lines(p)[k] for k in range(i0[0] - 14, i0[0])[::-1] if re.match(r"Year Ended December 31,( \d{4})? \|", lines(p)[k]))
    CHECK.setdefault(p, []).append(hdr)
    names = [re.sub(r"(\(\d\))+$", "", n.strip()).strip() for n in hdr.split("|")[1:]]
    names = [re.sub(r"&(?=\S)", "& ", re.sub(r"(?<=[a-z])(?=[A-Z])", " ", n)).replace("Corporateand", "Corporate and") for n in names]
    out = {}
    for j, y in ((0, fy), (1, fy - 1)):
        assert str(y) in " ".join(lines(p)[i0[j] - 16:i0[j] + 1]), (fy, y)
        v = row(p, "Total revenue from external customers", i0[j], len(names))
        out[y] = dict(zip(names, v))
    return out


GRP = {fy: groups(fy) for fy in TENK}


# ── the earnings releases of Q4 2021 to Q3 2026 ────────────────────────────────────────────────────────────────────────────────────
NEXTP = {1: "Q2 {y} print (late July or early August)", 2: "Q3 {y} print (late October or early November)",
         3: "Q4 {y} print (February)", 4: "Q1 {y1} print (late April or early May)"}


def era(fy, q):
    """The segment set a release prints: 'C' Dominion Energy Virginia, Gas Distribution, Dominion Energy South Carolina, Contracted Assets
    (as from the Q3 2020 release); 'D' from the Q3 2023 release (the September 2023 realignment: Dominion Energy Virginia, Dominion Energy
    South Carolina, Contracted Energy; the gas distribution operations discontinued)."""
    return "C" if (fy, q) < (2023, 3) else "D"


ERA_GEN = {"C": ["Dominion Energy Virginia", "Contracted Assets"], "D": ["Dominion Energy Virginia", "Contracted Energy"]}
ERA_INFRA = {"C": ["Gas Distribution"], "D": []}
ERA_OUT = {"C": ["Dominion Energy South Carolina"], "D": ["Dominion Energy South Carolina"]}
REL_P, REL_ID, TABS, PRINTS = {}, {}, {}, []
for (fy, q), acc in RELEASES:
    p = path(acc, "EX-99*.rows.txt")
    REL_P[(fy, q)] = p
    label = f"Q{q} {fy}"
    sid = source(acc, p, f"Dominion Energy {label} earnings release (8-K, Item 2.02, exhibit 99)",
                 f"{label}: the consolidated statement of income (operating revenue, diluted EPS from continuing operations), Schedule 1's "
                 "segment and consolidated operating earnings and EPS, reported (GAAP) earnings and EPS, the diluted share count, and the "
                 "reconciliations of reported to operating earnings")
    REL_ID[(fy, q)] = sid
    s1 = sched1(p)
    tabs = recon(p, fy, q)
    for t_ in tabs.values():
        classify(t_)
    TABS[(fy, q)] = tabs
    cur_col, ago_col = f"{q}Q{fy % 100:02d}", f"{q}Q{(fy - 1) % 100:02d}"
    rec_now, rec_ago = recurring_in(tabs[fy], cur_col), recurring_in(tabs[fy - 1], ago_col)
    jq = tabs[fy]["cols"].index(cur_col)
    assert tabs[fy]["op"][jq] == s1["op_m"][0], (label, tabs[fy]["op"], s1["op_m"])
    assert rec_now or rec_ago, (label, "every print of the range carries a recurring item in one quarter or the other")
    day, filed = published(acc)
    rel_time = filed.split("(")[1].rstrip(")")
    e = era(fy, q)
    seg = s1["seg"]
    assert set(seg) == set(ERA_GEN[e]) | set(ERA_INFRA[e]) | set(ERA_OUT[e]), (label, sorted(seg))
    gen1, gen0 = sum(seg[n][0] for n in ERA_GEN[e]), sum(seg[n][1] for n in ERA_GEN[e])
    if ERA_INFRA[e]:
        infra1, infra0 = sum(seg[n][0] for n in ERA_INFRA[e]), sum(seg[n][1] for n in ERA_INFRA[e])
    else:
        infra1 = infra0 = None
    rev, cont = stmt_rev(p)
    eq, ep = cont[:2]
    epct = pct(ep, eq) if ep > 0 else round(round((eq - ep) / abs(ep) * 100, 2), 1)
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "gen_m": gen1, "gen_prior_m": gen0,
           "infra_m": infra1, "infra_prior_m": infra0, "infra_parts": [[n, seg[n][0], seg[n][1]] for n in ERA_INFRA[e]],
           "gen_parts": [[n, seg[n][0], seg[n][1]] for n in ERA_GEN[e]],
           "out_parts": [[n, seg[n][0], seg[n][1]] for n in ERA_OUT[e]],      # in neither signal (the sensitivity reads it)
           "op_m": s1["op_m"][0], "op_prior_m": s1["op_m"][1], "gaap_m": s1["gaap_m"][0], "gaap_prior_m": s1["gaap_m"][1]}
    m, m0 = s1["op_m"][0] / rev[0] * 100, s1["op_m"][1] / rev[1] * 100
    pr = {"quarter": label, "fy": fy, "q": q, "published": day, "filed": filed, "release_time": rel_time, "release": day, "source": sid,
          "raw": raw, "infra_label": " and ".join(ERA_INFRA[e]) if ERA_INFRA[e] else "the delivery and energy line (no successor segment)",
          "gen_label": " and ".join(ERA_GEN[e]),
          "gen_pct": pct(gen0, gen1), "infra_pct": pct(infra0, infra1) if infra1 is not None else None,
          "eps_q": eq, "eps_q_prior": ep, "eps_pct": epct, "eps_basis": "as-reported",
          "eps_gaap": eq, "eps_gaap_prior": ep, "eps_op": s1["eps_op"][0], "eps_op_prior": s1["eps_op"][1],
          "recurring_items": [[n, v, next((b for a, b in rec_ago if a == n), 0.0)] for n, v in rec_now]
                             + [[n, 0.0, v] for n, v in rec_ago if n not in [a for a, _ in rec_now]],
          "diluted_shares_m": s1["shares"][0], "next_print": NEXTP[q].format(y=fy, y1=fy + 1),
          "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct(rev[1], rev[0]), "margin": round(m, 2), "margin_prior": round(m0, 2),
          "margin_bp": round((m - m0) * 100, 1), "eps_scope": "continuing operations"}
    out_seg = [n for n in ERA_OUT[e] if n in seg]
    pr["signal_note"] = (f"the signals read {pr['gen_label']} (Generation) and "
                         + (f"{pr['infra_label']} (the delivery and energy line)" if ERA_INFRA[e] else
                            "no delivery and energy line (n/r, scored at BASE): the September 2023 realignment left no successor to Gas "
                            "Distribution, whose operations were sold to Enbridge and are discontinued; Contracted Energy succeeds Contracted Assets")
                         + f"; {out_seg[0]} ({usd(seg[out_seg[0]][0])} vs {usd(seg[out_seg[0]][1])}) is in neither"
                         + ("; the year-ago quarter as the release recasts it" if e == "D" else ""))
    rec_txt = "; ".join(f"{n} ({usd(a)} in the quarter, {usd(b)} a year earlier, pre-tax 'loss (income)': {RECURRING[n]})"
                        for n, a, b in pr["recurring_items"])
    pr["eps_note"] = (f"reported EPS {usd2(eq)} vs {usd2(ep)} (the release's diluted EPS from continuing operations; Schedule 1's reported "
                      f"{usd2(s1['eps_gaap'][0])} vs {usd2(s1['eps_gaap'][1])} with discontinued operations); the release's operating "
                      f"${s1['eps_op'][0]:.2f} vs ${s1['eps_op'][1]:.2f} also removes {rec_txt}, so the reported figure stands")
    PRINTS.append(pr)

PR = {(p["fy"], p["q"]): p for p in PRINTS}
assert all(p["release_time"] == "before the open" for p in PRINTS), [(p["quarter"], p["release_time"]) for p in PRINTS]
FRIDAYS = [p["quarter"] for p in PRINTS if dt.date.fromisoformat(p["published"]).weekday() == 4]


OLD_V = {v["fy_label"]: v for v in old["history_vintages"]}
# ── the Q4 prints' full years and the one-off tests ─────────────────────────────────────────────────────────────────────────────────
Q4 = (2021, 2022, 2023, 2024, 2025)
T12 = {fy: sched1(REL_P[(fy, 4)], block=1) for fy in Q4}
T12_REV = {fy: stmt_rev(REL_P[(fy, 4)]) for fy in Q4}
for fy in Q4:
    assert recurring_in(TABS[(fy, 4)][fy], "YTD"), fy            # the year's own final list carries a recurring item: GAAP stands
    assert TABS[(fy, 4)][fy]["op"][-1] == T12[fy]["op_m"][0], fy
ITEMS_Q4 = {fy: [[lab, v[-1]] for lab, v in TABS[(fy, 4)][fy]["pre"].items() if v[-1]] for fy in Q4}


def test_q4(fy):
    """The AAPL FY2002 test and its mirror on the Q4 release's listed one-offs, per share and after tax (the 2020 encoding): operating EPS
    less EPS from continuing operations is every listed item inside continuing operations after tax, the recurring marks among them; the
    one-offs are that less the recurring marks' after-tax effect, which the release prints only pre-tax, so the one-offs lie between X and
    X less the marks' pre-tax figure (any tax rate from 0 to 100%); a year is decided only where the test gives the same answer at both
    ends (asserted)."""
    t = TABS[(fy, 4)][fy]
    cont = T12_REV[fy][1][2]
    x = round(T12[fy]["eps_op"][0] - cont, 2)
    rec_m = sum(v[-1] for lab, v in t["pre"].items() if lab in RECURRING)
    rec_ps = rec_m / T12[fy]["shares"][0]
    lo, hi = sorted((x, x - rec_ps))                       # the one-offs after tax, per share (charges positive)

    def verdict(o):
        if o > cont:
            return "distorted"
        if o < 0 and -o > cont + o:
            return "distorted (mirror)"
        return "kept"
    v1, v2 = verdict(lo), verdict(hi)
    assert v1 == v2, (fy, lo, hi, cont)
    return {"cont": cont, "op_eps": T12[fy]["eps_op"][0], "x": x, "rec_m": rec_m, "rec_ps": round(rec_ps, 2), "lo": round(lo, 2),
            "hi": round(hi, 2), "verdict": v1}


TQ = {fy: test_q4(fy) for fy in Q4}
assert [TQ[fy]["verdict"] for fy in Q4] == ["kept", "distorted", "kept", "kept", "kept"], TQ
# the pension and OPEB marks read as one-offs instead (2024-2025): the same verdicts (decided either way)
for fy in (2024, 2025):
    t = TABS[(fy, 4)][fy]
    pen = sum(v[-1] for lab, v in t["pre"].items() if lab == "Mark-to-market of pension and OPEB plans") / T12[fy]["shares"][0]
    lo, hi = TQ[fy]["lo"] + pen, TQ[fy]["hi"] + pen
    assert all(-TQ[fy]["cont"] / 2 < o < TQ[fy]["cont"] for o in (lo, hi) if o is not None), (fy, lo, hi)


def tq_txt(fy):
    t = TQ[fy]
    rec = recurring_in(TABS[(fy, 4)][fy], "YTD")
    return (f"operating EPS ${t['op_eps']:.2f} less the ${t['cont']:.2f} from continuing operations is ${t['x']:.2f} a share of listed items "
            f"after tax, the recurring marks' {usd(t['rec_m'])} pre-tax 'loss (income)' ({'; '.join(f'{lab} {usd(v)}' for lab, v in rec)}; "
            f"${t['rec_ps']:.2f} a share before tax) among them, so the one-offs are ${t['lo']:.2f} to ${t['hi']:.2f} a share after tax "
            "whatever the tax on the marks")


AFT = {}
for fy in Q4:
    pr, T = PR[(fy, 4)], T12[fy]
    rv, cont = T12_REV[fy]
    eps = cont[2]
    rec = recurring_in(TABS[(fy, 4)][fy], "YTD")
    rtxt = "; ".join(f"{lab} ({usd(v)} pre-tax 'loss (income)': {RECURRING[lab]})" for lab, v in rec)
    items = "; ".join(f"{lab} {usd(v)}" for lab, v in ITEMS_Q4[fy])
    note = (f"{fy2(fy)} ${eps:.2f} from continuing operations from the Q4 {fy} release ({pr['source']}): the release's operating "
            f"${T['eps_op'][0]:.2f} also removes {rtxt}, so the reported figure stands (the year's items, pre-tax: {items}); the 10-K replaces them")
    T12_SEG = T["seg"]
    e = era(fy, 4)
    g1, g0 = sum(T12_SEG[n][0] for n in ERA_GEN[e]), sum(T12_SEG[n][1] for n in ERA_GEN[e])
    if ERA_INFRA[e]:
        i1, i0 = sum(T12_SEG[n][0] for n in ERA_INFRA[e]), sum(T12_SEG[n][1] for n in ERA_INFRA[e])
    else:
        i1 = i0 = None
    a = {"fy": fy, "fy_label": fy2(fy), "eps_normalized": eps, "eps_basis": "as-reported",
         "revenue_usd_b": round(rv[2] / 1000, 3), "diluted_shares_m": T["shares"][0],
         "normalization_note": note, "restates": {},
         "sales_growth": pct(rv[3], rv[2]), "gen_pct": pct(g0, g1), "infra_pct": pct(i0, i1) if i1 is not None else None,
         "gen_m": g1, "infra_m": i1,
         "carried_note": f"the pre-tax margin and tax rate for the EPS check stay the FY{fy - 1} 10-K's (display only)",
         "raw": {"rev_m": [rv[3], rv[2]], "op_m": T["op_m"], "gen_m": [g0, g1], "infra_m": [i0, i1], "eps_op": T["eps_op"], "eps_gaap": T["eps_gaap"]}}
    m = T["op_m"][0] / rv[2] * 100
    a["margin"] = round(m, 2)
    a["margin_note"] = (f"{fy2(fy)} operating earnings margin {m:.2f}%: operating earnings ${T['op_m'][0]:,.0f}M on operating revenue "
                        f"${rv[2]:,.0f}M ({pr['source']})")
    if TQ[fy]["verdict"] == "kept":
        a["test_note"] = (f"{fy2(fy)} kept: {tq_txt(fy)}; neither the AAPL FY2002 test nor its mirror is met against the "
                          f"${TQ[fy]['cont']:.2f}")
    else:
        a["excluded"] = (f"{fy2(fy)} ${eps:.2f} from continuing operations (the Q4 {fy} release, {pr['source']}) excluded as distorted (the "
                         f"AAPL FY2002 test): {tq_txt(fy)}, more than the ${TQ[fy]['cont']:.2f} (the one-offs: the Kewaunee sale, the "
                         "nonregulated solar and other impairments, the regulated asset retirements, the storms); no filing prints the "
                         "year's EPS excluding only them")
    prev_eps = SEL[fy - 1][fy - 1]["eps"] if fy - 1 in SEL else OLD_V["FY20"]["eps_normalized"]["2020"]
    prev_rev = SEL[fy - 1][fy - 1]["rev_m"] if fy - 1 in SEL else OLD_V["FY20"]["revenue_usd_b"]["2020"] * 1000
    if cont[3] != prev_eps or abs(rv[3] - prev_rev) > 0.5:
        a["restates"] = {"eps": {str(fy - 1): cont[3]}, "revenue_usd_b": {str(fy - 1): round(rv[3] / 1000, 3)}}
        a["normalization_note"] += (f"; the release restates {fy2(fy - 1)} from continuing operations (${cont[3]:.2f}, revenue ${rv[3]:,.0f}M) "
                                    "until the 10-K")
    pr["fy_actual"] = a
    AFT[fy] = a
assert [fy for fy in Q4 if AFT[fy]["restates"]] == [2023, 2025], [AFT[fy]["restates"] for fy in Q4]


# ── the history vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────────
# the excluded years: FY2019 and FY2020 (the 2018-2021 tests) while the ten years hold them, re-stated where a 10-K republishes the same
# figures; FY2022 excluded as distorted on each filing that reports it (the Q4 2022 release's test, the WFC re-test on the restated years)
X22 = TQ[2022]
EXCL_22 = {2022: (f"FY22 ${SEL[2022][2022]['eps']:.2f} from continuing operations ({TK_ID[2022]}) excluded as distorted (the AAPL FY2002 test): "
                  f"the Q4 2022 release's operating EPS ${X22['op_eps']:.2f} less it is ${X22['x']:.2f} a share of listed items after tax with "
                  f"the recurring marks' net ${X22['rec_ps']:.2f} a share pre-tax loss among them, so the one-offs (the Kewaunee sale, the "
                  "nonregulated solar and other impairments, the regulated asset retirements, the storms) are at least "
                  f"${X22['lo']:.2f} a share, more than the year's income; no filing prints the year's EPS excluding only them"),
           2023: (f"FY22 ${SEL[2023][2022]['eps']:.2f} from continuing operations ({TK_ID[2023]}, the gas distribution operations discontinued) "
                  "still distorted on the restated year (the WFC re-test): the restated operating earnings of $2,724M (the Q3 2023 release's "
                  f"2022 table) against ${SEL[2023][2022]['inc_m']:,.0f}M of continuing net income leave $2,297M of listed items after tax, "
                  "the recurring marks a net $282M pre-tax loss among them"),
           2024: (f"FY22 ${SEL[2024][2022]['eps']:.2f} from continuing operations ({TK_ID[2024]}) still distorted on the restated year: "
                  f"${SEL[2024][2022]['inc_m']:,.0f}M of continuing net income against the restated operating earnings of $2,634M (the Q4 "
                  "2023 release's 2022 table)")}
assert TABS[(2023, 3)][2022]["op"][-1] == 2724.0 and TABS[(2023, 3)][2022]["pre"]["Net loss (gain) on NDT funds"][-1] == 559.0 \
    and TABS[(2023, 3)][2022]["pre"]["Mark-to-market impact of economic hedging activities"][-1] == -277.0
assert TABS[(2023, 4)][2022]["op"][-1] == 2634.0 and 2724 - SEL[2023][2022]["inc_m"] == 2297 and 2634 - SEL[2024][2022]["inc_m"] > 2 * SEL[2024][2022]["inc_m"]
V20 = OLD_V["FY20"]
EX_REASON = {}


def excl_for(fy, eps):
    """The excluded years of vintage fy: 2019 and 2020 from the FY2020 vintage (the FY2021 and FY2022 10-Ks reprint the same continuing
    figures, asserted), 2022 from its own filings."""
    out = {}
    for y in (2019, 2020):
        if y >= fy - 9:
            if y in SEL[fy] if fy in SEL else False:
                assert SEL[fy][y]["eps"] == V20["eps_normalized"][str(y)], (fy, y)
                out[str(y)] = V20["eps_excluded"][str(y)] + f"; the FY{fy} 10-K ({TK_ID[fy]}) reprints the year's ${SEL[fy][y]['eps']:.2f}"
            else:
                out[str(y)] = V20["eps_excluded"][str(y)]
    if fy >= 2022:
        latest = max(v for v in (2022, 2023, 2024) if v <= fy)
        out["2022"] = EXCL_22[latest]
        assert eps["2022"] == SEL[latest][2022]["eps"], (fy, eps["2022"])
    return out


TRANS_Q = {fy: sent(TK[fy], "However, such expenditures, if") for fy in TENK}
MERCH_Q = {fy: sent(TK[fy], "Variability in earnings provided by Millstone") for fy in TENK}
RES_Q = {2021: sent(TK[2021], "Wexpro’s gas development and production operations serve over half of Questar Gas’ gas supply requirements"),
         2022: sent(TK[2022], "Wexpro’s gas development and production operations serve over half of Questar Gas’ gas supply requirements")}
EXIT_Q = {2023: sent(TK[2023], "In September 2023, Dominion Energy entered into an agreement for the Questar Gas Transaction with Enbridge"),
          2024: sent(TK[2024], "In May 2024, Dominion Energy completed the Questar Gas Transaction with Enbridge"),
          2025: sent(TK[2025], "In September 2023, Dominion Energy entered into an agreement with Enbridge for the Questar Gas Transaction, which included the sale of Questar Gas, Wexpro and related affiliates")}
WEXPRO_DEF = {fy: quote(TK[fy], "Wexpro | The legal entity, Wexpro Company, one or more of its consolidated subsidiaries, or the entirety of Wexpro Company and its consolidated subsidiaries (a subsidiary of Enbridge effective May 2024)") for fy in (2024, 2025)}
QGT_DEF = quote(TK[2023], "which following a proposed reorganization will include Questar Gas, Wexpro")
for fy in (2023, 2024, 2025):
    absent(TK[fy], "Wexpro’s gas development and production operations")
DIV_Q = {fy: sent(TK[fy], f"In December {fy}, Dominion Energy’s Board of Directors established an annual dividend rate for {fy + 1}") for fy in TENK}
DIV_A = {fy: 2.67 for fy in TENK}
for fy in TENK:
    assert f"${DIV_A[fy]:.2f}" in DIV_Q[fy], (fy, DIV_Q[fy])
    for w in ("cyclical", "e-commerce", "ecommerce", "streaming", "crypto", "bitcoin", "blockchain", "digital currenc", "generative", "GLP-1",
              "weight-loss", "weight loss", "obesity", "proved reserves"):
        absent(TK[fy], w)
for fy in (2022, 2023, 2024, 2025):
    absent(TK[fy], "cloud")
assert count(TK[2021], "cloud") == 3 and all("Cloud Switching Station" in x or "ToCloudSwitchingStation" in x
                                            for x in lines(TK[2021]) if "cloud" in x.lower())
CLOUD_21 = quote(TK[2021], "Extension to Cloud Switching Station and Easters Switching Station in the County of Mecklenburg, Virginia")
absent(TK[2021], "artificial intelligence")
absent(TK[2022], "artificial intelligence")
assert [count(TK[fy], "artificial intelligence") for fy in (2023, 2024, 2025)] == [1, 3, 3]
AI_Q = {2023: sent(TK[2023], "In addition, the techniques used in cyber attacks evolve rapidly, including from emerging technologies, such as advanced forms of automation and artificial intelligence"),
        2024: sent(TK[2024], "Increased energy demand or significant accelerated growth in demand due to new data centers, expanded use of artificial intelligence"),
        2025: sent(TK[2025], "Increased energy demand or significant accelerated growth in demand due to new data centers, expanded use of artificial intelligence")}
EV_Q = {fy: quote(TK[fy], "qualified electric vehicle chargers.") for fy in TENK}
EV_Q[2023] = sent(TK[2023], "Increased energy demand or significant accelerated growth in demand due to new data centers, widespread adoption of electric vehicles")


def theme_reads(fy):
    r = {"CLOUD": (f"out of scope: the FY{fy} 10-K's only 'cloud' is the name of a switching station ('{CLOUD_21}'), a place, not a computing "
                   "service (asserted)" if fy == 2021 else f"out of scope: the FY{fy} 10-K does not contain the word 'cloud' (asserted)"),
         "ECOMMERCE": f"out of scope: the FY{fy} 10-K contains neither 'e-commerce' nor 'ecommerce' (asserted); a utility's sales are not retail",
         "STREAMING": f"out of scope: the FY{fy} 10-K does not contain the word 'streaming' (asserted)",
         "EV": (f"out of scope: battery-electric vehicles displace internal combustion powertrains, auto parts and fuel retail, none a business "
                f"of Dominion's; the FY{fy} 10-K's 'electric vehicle' words are load it serves ('{EV_Q[fy]}'), not a displacement (the AEP and "
                "EIX reading)"),
         "CRYPTO": (f"out of scope: its scope names payments networks, banks, exchanges and remittance, no utility; the FY{fy} 10-K contains "
                    "neither 'crypto', 'bitcoin', 'blockchain' nor 'digital currency' (asserted)"),
         "GENAI": ("out of scope: its scope names software seats, IT services and BPO hours, professional information, search and education "
                   "content, no utility; " + (f"the FY{fy} 10-K contains neither 'artificial intelligence' nor 'generative' (asserted)" if fy <= 2022
                   else f"the FY{fy} 10-K's artificial intelligence words are a cyber risk and load it serves ('{AI_Q[fy]}'), no 'generative' "
                        "(asserted): demand for its own output, not a substitute for it (the AEP, EIX and CEG reading)")),
         "GLP1": (f"out of scope: its scope names snacks, beverages and medical devices, no utility; the FY{fy} 10-K contains neither 'GLP-1', "
                  "'obesity' nor 'weight loss' (asserted)")}
    if fy in RES_Q:
        r["ENERGY_TRANSITION"] = (f"in scope and on the watch list: the FY{fy} 10-K says Dominion holds gas reserves through Wexpro "
                                  f"('{RES_Q[fy]}'), and of the environmental rules '{TRANS_Q[fy]}' (the SO and NEE rule: a holder of reserves, "
                                  "company-acknowledged, no market read)")
    else:
        r["ENERGY_TRANSITION"] = (f"out of scope: the FY{fy} 10-K no longer describes Wexpro's gas production as Dominion's (asserted); "
                                  + (f"'{EXIT_Q[fy]}' and the transaction 'will include Questar Gas, Wexpro' (Wexpro and Questar Gas in "
                                     "discontinued operations)" if fy == 2023 else f"'{EXIT_Q[fy]}' ('{WEXPRO_DEF[fy]}')")
                                  + ": with no reserves or refinery of its own, Dominion is a power and gas utility the rules reach through "
                                  "its fossil units, read with its greenhouse gas words in the 'why' (the AEP and LYB business-exit reading)")
    return r


BUSINESS = {2021: ("Dominion Energy Virginia (Virginia Power's distribution, transmission and regulated generation), Gas Distribution (with "
                   "Wexpro), Dominion Energy South Carolina and Contracted Assets (the nonregulated generation fleet and the retained Cove "
                   "Point interest)"),
            2022: ("Dominion Energy Virginia, Gas Distribution (with Wexpro), Dominion Energy South Carolina and Contracted Assets"),
            2023: ("Dominion Energy Virginia, Dominion Energy South Carolina and Contracted Energy (Millstone and the nonregulated fleet); the "
                   "gas distribution operations under sale to Enbridge (East Ohio, Questar Gas with Wexpro, PSNC) are discontinued"),
            2024: ("Dominion Energy Virginia, Dominion Energy South Carolina and Contracted Energy; the gas distribution operations sold to "
                   "Enbridge in 2024 are discontinued"),
            2025: ("Dominion Energy Virginia, Dominion Energy South Carolina and Contracted Energy")}


def basis_txt(eps, src, ex):
    out = []
    for y, e in eps.items():
        y_ = int(y)
        if y in ex:
            out.append(f"{y} ${e:.2f} ({src[y]}; excluded as distorted, below)")
        elif y_ in (2014, 2015, 2016):
            out.append(f"{y} ${e:.2f} operating ({src[y]}: every item the year's last table excludes is a one-off)")
        elif y_ in (2012, 2013):
            out.append(f"{y} ${e:.2f} GAAP from continuing operations ({src[y]}), as the FY2016 vintage reads it")
        else:
            out.append(f"{y} ${e:.2f} GAAP from continuing operations ({src[y]}): the year's reconciliation leaves the decommissioning trusts' "
                       "net gains or losses out (recurring)")
    return "; ".join(out)


VINTAGES = []
prev = V20
for fy in TENK:
    yrs = [str(y) for y in range(fy - 9, fy + 1)]
    eps, src, pub, rev, rsrc, sh, ssrc, spub, carried = {}, {}, {}, {}, {}, {}, {}, {}, {}
    for k in yrs:
        y = int(k)
        if y in SEL[fy]:
            eps[k], src[k], pub[k] = SEL[fy][y]["eps"], TK_ID[fy], SOURCES[TK_ID[fy]]["published"]
            rev[k], rsrc[k] = round(SEL[fy][y]["rev_m"] / 1000, 3), TK_ID[fy]
            sh[k], ssrc[k], spub[k] = SHR[fy][y], TK_ID[fy], SOURCES[TK_ID[fy]]["published"]
        else:
            eps[k], src[k], pub[k] = prev["eps_normalized"][k], prev["eps_sources"][k], prev["eps_published"][k]
            rev[k], rsrc[k] = prev["revenue_usd_b"][k], prev["revenue_sources"][k]
            sh[k], ssrc[k], spub[k] = prev["diluted_shares_m"][k], prev["shares_sources"][k], prev["shares_published"][k]
            carried[k] = prev["fy_label"]
    st, g = STM[fy], GRP[fy]
    names = list(g[fy])
    cons = [n for n in names if "Consolidated" in n or "Total" in n][0]
    segs = [n for n in names if n not in (cons, "Corporate and Other", "Adjustments & Eliminations")]
    assert set(segs) <= {"Dominion Energy Virginia", "Gas Distribution", "Dominion Energy South Carolina", "Contracted Assets", "Contracted Energy"}, (fy, names)
    grp = []
    for n in segs:
        g0 = g[fy - 1].get(n, 0)
        grp.append([n, round(g[fy][n] / 1000, 3), pct(g0, g[fy][n]) if g0 > 0 else None])
    rest1 = g[fy][cons] - sum(g[fy][n] for n in segs)
    rest0 = g[fy - 1][cons] - sum(g[fy - 1].get(n, 0) for n in segs)
    grp.append(["Corporate and eliminations", round(rest1 / 1000, 3), pct(rest0, rest1) if rest0 > 0 and rest1 > 0 else None])
    grp.sort(key=lambda x: -x[1])
    opm, opm_src = T12[fy]["op_m"][0], PR[(fy, 4)]["source"]
    r_last = rev[str(fy)] * 1000
    seg = SEG[fy]
    gen1, gen0 = sum(seg[fy][n] for n in GEN_SEGS[fy]), sum(seg[fy - 1][n] for n in GEN_SEGS[fy])
    if INFRA_SEGS[fy]:
        inf1, inf0 = sum(seg[fy][n] for n in INFRA_SEGS[fy]), sum(seg[fy - 1][n] for n in INFRA_SEGS[fy])
    else:
        inf1 = inf0 = None
    ex = excl_for(fy, eps)
    pti, tax = PTI[fy]
    norm_txt = ("EPS: the company's operating EPS where every item it excludes is a one-off, GAAP diluted EPS from continuing operations "
                "otherwise, each year from the latest filing public by the vintage that reports it (Item 6 reserved: the statement of income's "
                f"three years, the earlier ones carried from the latest earlier vintage): " + basis_txt(eps, src, ex))
    if fy >= 2023:
        norm_txt += ("; the FY2023 10-K restates 2021-2023 without the gas distribution operations sold to Enbridge (discontinued), 2020 and "
                     "earlier carried as the earlier vintages hold them (a seam in EPS and revenue)")
    v = {
        "published": SOURCES[TK_ID[fy]]["published"],
        "sources": sorted(set([TK_ID[fy]] + list(src.values()) + list(rsrc.values()) + list(ssrc.values()) + [opm_src]), key=lambda s: int(s[1:])),
        "company": COMPANY, "exchange": "NYSE",
        "business_line": BUSINESS[fy],
        "fy_label": fy2(fy),
        "fiscal_year_ends": {k: f"{k}-12-31" for k in yrs},
        "eps_normalized": eps, "eps_sources": src, "eps_published": pub,
        "normalization": norm_txt,
        "revenue_usd_b": rev, "revenue_sources": rsrc,
        "diluted_shares_m": sh, "shares_sources": ssrc, "shares_published": spub,
        "shares_note": "diluted average shares, each year from the latest EPS note that reports it (earlier years as the earlier vintages hold them)",
        "carried_from": carried,
        "prev_fy_margin": round(opm / r_last * 100, 2),
        "prev_fy_margin_note": f"{fy2(fy)} operating earnings margin {opm / r_last * 100:.2f}%: operating earnings ${opm:,.0f}M ({opm_src}) on operating revenue ${r_last:,.0f}M ({rsrc[str(fy)]})",
        "check_pretax_margin": round(pti / r_last * 100, 2),
        "check_pretax_note": f"{fy2(fy)} income from continuing operations before income taxes ${pti:,.0f}M on ${r_last:,.0f}M ({TK_ID[fy]}; display only)",
        "tax_rate": round(tax / pti, 3),
        "tax_note": f"{fy2(fy)} income tax expense ${tax:,.0f}M on pre-tax ${pti:,.0f}M ({TK_ID[fy]}; display only)",
        "prev_fy_sales_growth": pct(rev[str(fy - 1)], rev[str(fy)]),
        "prev_fy_gen_m": gen1, "prev_fy_gen_pct": pct(gen0, gen1), "prev_fy_infra_m": inf1, "prev_fy_infra_pct": pct(inf0, inf1) if inf1 is not None else None,
        "gen_label": " and ".join(GEN_SEGS[fy]), "infra_label": " and ".join(INFRA_SEGS[fy]) if INFRA_SEGS[fy] else "",
        "dividend_annual": DIV_A[fy], "dividend_note": f"'{DIV_Q[fy]}' ({TK_ID[fy]})",
        "cash_b": round(st["cash_m"] / 1000, 3), "fcf_b": round((st["ocf_m"] - st["capex_m"]) / 1000, 3), "fcf_label": fy2(fy),
        "fcf_note": f"net cash provided by operating activities ${st['ocf_m']:,.0f}M less plant construction and other property additions ${st['capex_m']:,.0f}M ({TK_ID[fy]})",
        "cash_return_text": (f"repurchases of common stock ${st['rep_m']:,.0f}M, " if st["rep_m"] else "no repurchase of common stock, ")
                            + f"issuance of common stock ${st['iss_m']:,.0f}M and common dividends ${st['div_m']:,.0f}M in {fy} ({TK_ID[fy]} cash flows)",
        "groups": grp, "groups_basis": f"{fy2(fy)} total revenue from external customers by segment ({TK_ID[fy]}; Corporate and the adjustments and eliminations as the rest of the consolidated total)",
        "margin_signal_name": "Operating earnings margin",
        "why": (f"'{SEG_Q[fy]}' ({TK_ID[fy]}); '{MERCH_Q[fy]}' ({TK_ID[fy]}); no FY{fy} 10-K word 'cyclical' (asserted); among the "
                f"rules it faces: '{TRANS_Q[fy]}' ({TK_ID[fy]})"),
        "theme_note": theme_reads(fy)["CLOUD"],
        "theme_reads": theme_reads(fy),
        "transition_quote": TRANS_Q[fy],
    }
    if fy in RES_Q:
        v["reserves_quote"] = RES_Q[fy]
    if ex:
        v["eps_excluded"] = ex
    VINTAGES.append(v)
    prev = v
f["history_vintages"] += VINTAGES
assert [v["eps_normalized"]["2016"] for v in VINTAGES] == [3.80] * 5
assert [v["eps_normalized"]["2021"] for v in VINTAGES] == [3.19, 3.19, 2.44, 2.44, 2.44]
assert [sorted(v.get("eps_excluded", {})) for v in VINTAGES] == [["2019", "2020"]] + [["2019", "2020", "2022"]] * 4


# ── the guides: operating EPS ranges, each from the filing that states it; from each year's first reconciliation that leaves a recurring
# item out ('basis_statements') a guide gives no field ───────────────────────────────────────────────────────────────────────────────
GUIDES = []


def guide(fy, sid, doc, lo, hi, p, text, basis, words=None):
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_lo": lo, "eps_hi": hi,
         "display": "'" + quote(p, text) + "'", "basis": basis}
    if words:
        g["words"] = words
    GUIDES.append(g)


B_OP = "operating earnings, as published (no reconciliation of the year's operating earnings public on its date shows a recurring item left out)"
B_REC = "operating earnings (the year's reconciliation leaves a recurring item out: see the basis statement)"
BULLETS = {2022: "$121 million net market loss primarily associated with $125 million from the nuclear decommissioning trusts.",
           2023: "$354 million net market benefit primarily associated with $123 million from nuclear decommissioning trusts (NDT) and $231 million in economic hedging activities.",
           2024: "$158 million net market benefit primarily associated with $266 million from nuclear decommissioning trusts (NDT) offset by $108 million in economic hedging activities.",
           2025: "$110 million net market loss primarily associated with $132 million from nuclear decommissioning trusts (NDT) offset by $22 million in economic hedging activities.",
           2026: "$194 million net market loss primarily associated with $154 million from nuclear decommissioning trusts (NDT) and $40 million in economic hedging activities."}
BASIS_STATEMENTS = []
for fy in (2022, 2023, 2024, 2025, 2026):
    k, rec = next((k, rec) for k in sorted(TABS) if k[0] == fy for rec in [recurring_in(TABS[k][fy], "YTD")] if rec)
    assert k == (fy, 1), (fy, k)
    BASIS_STATEMENTS.append({"fy": fy, "published": PR[k]["published"], "source": PR[k]["source"], "quote": quote(REL_P[k], BULLETS[fy]),
                             "what": ("the decommissioning trusts' net gains or losses and the mark-to-market impact of economic hedging "
                                      "activities (recurring marks)"),
                             "note": (f"the {PR[k]['quarter']} release's reconciliation of {fy} operating earnings leaves out "
                                      + "; ".join(f"{n} ({usd(v)} pre-tax 'loss (income)' year to date: {RECURRING[n]})" for n, v in rec)
                                      + ": the operating range is not the company's figure excluding only one-offs and no GAAP range is "
                                        "published; the last full year's EPS stands (the rollover rule)")})
STATED = {b["fy"]: b["published"] for b in BASIS_STATEMENTS}
G = [(2022, (2021, 4), "Company initiates 2022 operating earnings guidance of $3.95 to $4.25 per share", 3.95, 4.25),
     (2022, (2022, 1), "The company affirms its full-year 2022 operating earnings guidance range of $3.95 to $4.25 per share.", 3.95, 4.25),
     (2022, (2022, 2), "The company affirms its full-year 2022 operating earnings guidance range of $3.95 to $4.25 per share.", 3.95, 4.25),
     (2022, (2022, 3), "The company has narrowed its full-year 2022 operating earnings guidance range to $4.03 to $4.18 per share, keeping the same midpoint of its original guidance.", 4.03, 4.18),
     (2024, (2024, 1), "The company affirms its full-year 2024 operating earnings guidance range of $2.62 to $2.87 per share.", 2.62, 2.87),
     (2025, (2024, 1), "The company also affirms its full-year 2025 operating earnings guidance range of $3.25 to $3.54 per share.", 3.25, 3.54),
     (2024, (2024, 2), "The company reaffirms its full-year 2024 operating earnings guidance range of $2.62 to $2.87 per share.", 2.62, 2.87),
     (2025, (2024, 2), "The company also reaffirms its full-year 2025 operating earnings guidance range of $3.25 to $3.54 per share", 3.25, 3.54),
     (2024, (2024, 3), "The company narrowed its full-year 2024 operating earnings guidance range to $2.68 to $2.83 per share, preserving the original midpoint of $2.75 per share.", 2.68, 2.83),
     (2025, (2024, 3), "The company also reaffirmed its full-year 2025 operating earnings guidance range of $3.25 to $3.54 per share", 3.25, 3.54),
     (2025, (2024, 4), "The company narrowed its existing 2025 operating earnings guidance range to $3.28 to $3.52 per share, inclusive of estimated RNG 45Z income, preserving the original midpoint of $3.40 per share.", 3.28, 3.52),
     (2025, (2025, 1), "The company affirms its full-year 2025 operating earnings guidance range of $3.28 to $3.52 per share", 3.28, 3.52),
     (2025, (2025, 2), "The company affirms its full-year 2025 operating earnings guidance range of $3.28 to $3.52 per share", 3.28, 3.52),
     (2025, (2025, 3), "The company narrowed its existing 2025 operating earnings guidance range to $3.33 to $3.48 per share, inclusive of estimated RNG 45Z income, preserving the original midpoint of $3.40 per share.", 3.33, 3.48),
     (2026, (2025, 4), "The company announced its 2026 operating earnings guidance range of $3.45 to $3.69 per share with a midpoint of $3.57 per share which includes $0.07 per share of RNG 45Z income.", 3.45, 3.69),
     (2026, (2026, 1), "The company affirms its full-year 2026 operating earnings guidance range of $3.45 to $3.69 per share, midpoint of $3.57 per share", 3.45, 3.69),
     (2026, (2026, 2), "The company reaffirms its full-year 2026 operating earnings guidance range of $3.45 to $3.69 per share, midpoint of $3.57 per share", 3.45, 3.69),
     (2026, (2026, 3), "The company expects to be in the top half of the 2026 operating earnings guidance range of $3.45 to $3.69 per share", 3.45, 3.69)]
for fy, k, text, lo, hi in G:
    pub = PR[k]["published"]
    guide(fy, REL_ID[k], f"Dominion Energy Q{k[1]} {k[0]} earnings release", lo, hi, REL_P[k], text,
          B_REC if fy in STATED and pub >= STATED[fy] else B_OP,
          ("'expects to be in the top half' (words: the range stands)" if k == (2026, 3) else None))
# the investor meeting of 2024-03-01 (8-K, Item 7.01, exhibit 99.1, the presentation): the first 2024 and 2025 ranges (the 2025 one with the
# estimated RNG 45Z income, as published; the range without it shown in the words)
_acc = "0000950170-24-023537"
_p = path(_acc, "EX-99.1__*.rows.txt")
_sid = source(_acc, _p, "Dominion Energy 8-K of 2024-03-01 (Item 7.01): the investor meeting presentation",
              "2024 and 2025 operating earnings guidance ranges")
_t = "Operating EPS guidance range $2.62—$2.87 (midpoint: $2.75) $3.25—$3.54 (midpoint: $3.40)"
_w = "'Operating EPS guidance range (excluding RNG 45Z²) $2.62—$2.87 (midpoint: $2.75) $3.17—$3.42 (midpoint: $3.30)' (the range without the estimated RNG 45Z income, display only)"
quote(_p, _w[1:_w.index("' (")])
guide(2024, _sid, "Dominion Energy 8-K of 2024-03-01 (investor meeting)", 2.62, 2.87, _p, _t, B_OP)
guide(2025, _sid, "Dominion Energy 8-K of 2024-03-01 (investor meeting)", 3.25, 3.54, _p, _t, B_OP, _w)
assert SOURCES[_sid]["published"] == "2024-03-01"
GUIDES.sort(key=lambda g: (g["published"], g["fy"]))
f["guides"] += GUIDES
f["basis_statements"] += BASIS_STATEMENTS
# no 2023 range: 'Given the pending business review, the company has not provided full-year 2023 earnings guidance.' (the 8-K of
# 2023-09-05, Item 7.01; text only, recorded in the README)
NO23 = quote(path("0001193125-23-228542", "EX-99.1__*.rows.txt"), "Given the pending business review, the company has not provided f")

# ── the pending NextEra Energy merger (8-K of 2026-05-18, Items 1.01 and 7.01): text until it closes; not closed by the last date ───────
_acc = "0001193125-26-227930"
_p = path(_acc, "8-K__*.rows.txt")
_sid = source(_acc, _p, "Dominion Energy 8-K of 2026-05-18 (Items 1.01 and 7.01): the merger agreement with NextEra Energy",
              "the pending merger with NextEra Energy (text only)")
_mq = sent(_p, "On May 15, 2026, Dominion Energy, Inc. (Dominion Energy) entered into an Agreement and Plan of Merger")
f["pending_deals"] = [{"published": SOURCES[_sid]["published"], "source": _sid,
                       "note": f"'{_mq[:220]}...' ({_sid}): pending on AS_OF, so text only (no figure is pro forma)"}]
_acc = "0001193125-26-381919"
_p = path(_acc, "8-K__*.rows.txt")
_sid2 = source(_acc, _p, "Dominion Energy 8-K of 2026-09-03 (Item 5.07): the special meeting on the NextEra Energy merger",
               "the shareholders' approval of the merger proposal (text only)")
f["pending_deals"].append({"published": SOURCES[_sid2]["published"], "source": _sid2,
                           "note": f"'{sent(_p, 'Given that the Merger Proposal was approved')}' ({_sid2}): still pending on AS_OF (text only)"})
_acc = "0001193125-26-469339"
_p = path(_acc, "8-K__*.rows.txt")
_sid3 = source(_acc, _p, "Dominion Energy 8-K of 2026-11-20 (Item 8.01): the HSR waiting period expired",
               "the merger's HSR waiting period expired; closing still subject to conditions (text only)")
f["pending_deals"].append({"published": SOURCES[_sid3]["published"], "source": _sid3,
                           "note": f"'{sent(_p, 'On November 18, 2026, the waiting period under the U.S. Hart-Scott-Rodino')}' ({_sid3}): still pending on AS_OF (text only)"})

f["prints"] += PRINTS

# ── checks and write ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
for k, v in old.items():                     # every earlier fact unchanged
    if isinstance(v, list):
        assert f[k][:len(v)] == v, k
    elif k != "sources":
        assert f[k] == v, k
assert all(f["sources"][s] == old["sources"][s] for s in old["sources"])
f["_doc"] = old["_doc"] + (" The 2022-2026 facts were appended by retro/generators/d/gen_d_2226.py (every earlier fact asserted unchanged; "
                           "retro/README.md, 'D 2022-2026'): the FY2021-FY2025 10-Ks reserve Item 6, so each vintage takes its statement "
                           "of income's three years and carries the earlier ones ('carried_from'); from the September 2023 realignment the "
                           "delivery and energy signal has no successor segment (n/r: 'infra_pct' None); GENAI and GLP1 join the themes "
                           "read on each vintage's 10-K ('theme_reads'); the pending NextEra Energy merger is text only ('pending_deals').")
f["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][1:])))
out = A.out or os.path.join(REPO, "retro", "facts", "D.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_d_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, {len(SOURCES)} sources; "
      f"checklist {ck}: {sum(len(set(v)) for v in CHECK.values())} strings; Friday prints {FRIDAYS}")
for p in PRINTS:
    print(p["quarter"], p["published"], p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["sales_pct"], p["margin_bp"], p["gen_pct"], p["infra_pct"],
          p.get("fy_actual", {}).get("eps_normalized"), p.get("fy_actual", {}).get("excluded", "")[:20])
