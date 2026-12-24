#!/usr/bin/env python3
"""Generate retro/facts/CSCO.json (2008-2009) from Cisco Systems, Inc.'s own filings (edgar.py's converted documents).

Every raw figure is read from its own filing: in the HTML filings (the FY2002 10-K's exhibit 13 on, and every release) from its
labelled row of a named table (the row text is kept in the fact and written to the verbatim checklist); in the plain-text filings (the
FY1998-FY2001 10-Ks) it is typed once with the snippet of the filing that holds it, and the script asserts the snippet is there
(whitespace, table rules, '|' and '$' flattened on both sides) and that the typed figures are consecutive numbers in it. Every rate,
margin, change and rule-T value is computed, never typed; every quoted sentence is asserted present in its own filing word for word
and written to the verbatim checklist (retro/tools/verbatim.py). Only filings accepted on or before 2009-12-31 are read. The downloads
(keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 858877 <dir>
    python3 retro/tools/edgar.py fetch 858877 <dir> --from 1996-01-01 --to 2010-01-31 --forms 10-K 10-K405 10-K/A 10-K405/A
    python3 retro/tools/edgar.py fetch 858877 <dir> --from 2006-07-01 --to 2010-01-31 --forms 8-K 8-K/A 10-Q

    python3 -I retro/generators/csco/gen_csco.py --filings <dir> [--out retro/facts/CSCO.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_csco.json

The sheet is built to be extended: a later range's generator reads this one's output with --facts-in, asserts every earlier fact
unchanged and appends its own (the WMB, AMGN and INTC pattern). Source ids CSC1-CSC28 are this range's.
"""
import argparse
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 858877
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("CSCO")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}


def path(acc, pat):
    hits = [h for h in glob.glob(os.path.join(SP, "*", acc, pat)) if not h.endswith(".htm")]
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def flat(s):
    s = s.replace("|", " ").replace("$", " ")
    s = re.sub(r"\.{3,}", " ", s)
    return " ".join(t for t in s.split() if not re.fullmatch(r"[-=_]{3,}", t))


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8" if p.endswith(".rows.txt") else "latin-1", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), flat(raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(")
    return -float(t.strip("()")) if neg else float(t)


def S(p, snippet, *toks):
    """The snippet is in the filing p (flattened), and the typed figures are consecutive numbers in it; returns them."""
    f = flat(snippet)
    assert f in text(p)[1], (os.path.basename(p), snippet[:140])
    words, n = f.split(), len(toks)
    assert any(words[i:i + n] == list(toks) for i in range(len(words) - n + 1)), (snippet[:100], toks)
    CHECK.setdefault(p, [])
    return [num(t) for t in toks]


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?$|^[—–-]$")
FOOT = re.compile(r"\(\d\)$")          # a footnote mark glued to a figure ('$ 7,333(2)')


def cells_of(line):
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers; returns (numbers, the row's text)."""
    lines = text(p)[2]
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        c = cells_of(lines[k])
        body = [FOOT.sub("", x).strip() for x in c[1:] if x]
        if re.fullmatch(label, c[0]) and body and all(NUMCELL.match(x) for x in body):
            vals = [num(x) for x in body]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, after))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    t = dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert day <= CUT
    return day, when


SOURCES = {}


def src(sid, acc, title, supports, date_only=False):
    day, when = pub(acc)
    if date_only:                      # before mid-2002 EDGAR records the filing date only
        day, when = ROWS[acc][0], f"filed {ROWS[acc][0]} (EDGAR gives the filing date only)"
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
pctu = lambda a, b: (b / a - 1) * 100
r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
sidn = lambda s: int(s[3:])

# ── sources ─────────────────────────────────────────────────────────────────────────────────
K = {}     # 10-K key -> (sid, the document holding the statements, the 10-K body, accession)
for key, sid, acc, pat, title, sup, d_only in [
        ("F1998", "CSC1", "0000891618-98-004310", "EX-13.01__10", "Cisco FY1998 10-K (exhibit 13.01, the annual report)",
         "rule T: FY1998 against FY1997 year-end inventories with net sales", True),
        ("F1999", "CSC2", "0000891618-99-004365", "EX-13.01__8", "Cisco FY1999 10-K405 (exhibit 13.01, the annual report)",
         "rule T: FY1998 against FY1997 (gross margin, operating income, operating expenses) and FY1999 year-end inventories", True),
        ("F2000", "CSC3", "0001095811-00-003692", "10-K__f65797e10-k.txt", "Cisco FY2000 10-K",
         "rule T: FY1999 against FY1998 (the statements) and FY2000 year-end inventories", True),
        ("F2001", "CSC4", "0001095811-01-505065", "EX-13__f75710ex13.txt", "Cisco FY2001 10-K (exhibit 13, the annual report)",
         "rule T: FY1998 net sales (selected data), FY2000 against FY1999 (the statements), FY2001 year-end inventories; the FY2001 loss",
         True),
        ("F2002", "CSC5", "0000891618-02-004345", "EX-13__*.rows.txt", "Cisco FY2002 10-K (exhibit 13, the annual report)",
         "rule T: FY1999 net sales (selected data), FY2001 against FY2000 (the statements), FY2002 year-end inventories", False),
        ("F2003", "CSC6", "0001193125-03-047374", "EX-13.1__*.rows.txt", "Cisco FY2003 10-K (exhibit 13.1, the annual report)",
         "rule T: FY2000 net sales (selected data), FY2002 against FY2001 (the statements), FY2003 year-end inventories", False),
        ("F2004", "CSC7", "0001193125-04-158427", "EX-13.1__*.rows.txt", "Cisco FY2004 10-K (exhibit 13.1, the annual report)",
         "rule T: FY2001 net sales (selected data), FY2003 against FY2002 (the statements), FY2004 year-end inventories", False),
        ("F2005", "CSC8", "0001193125-05-187168", "EX-13.1__*.rows.txt", "Cisco FY2005 10-K (exhibit 13.1, the annual report)",
         "the FY2001 loss (the latest filing that reports the year); rule T: FY2002 net sales, FY2004 against FY2003, FY2005 inventories",
         False),
        ("F2006", "CSC9", "0001193125-06-192133", "EX-13.1__*.rows.txt", "Cisco FY2006 10-K (exhibit 13.1, the annual report)",
         "the history's FY2002, and FY2004 before the cumulative effect of an accounting change; rule T: FY2003 net sales, FY2005 against "
         "FY2004, FY2006 year-end inventories", False),
        ("F2007", "CSC10", "0001193125-07-202552", "EX-13.1__*.rows.txt", "Cisco FY2007 10-K (with exhibit 13.1, the annual report)",
         "history vintage FY2007 (selected data: FY2003-FY2007); the 'why'; rule T: FY2004-FY2007 net sales, FY2006 and FY2007 against the "
         "year before", False),
        ("F2008", "CSC17", "0001193125-08-195608", "EX-13.1__*.rows.txt", "Cisco FY2008 10-K (with exhibit 13.1, the annual report)",
         "history vintage FY2008 (selected data: FY2004-FY2008); the 'why'", False),
        ("F2009", "CSC26", "0001193125-09-190326", "EX-13.1__*.rows.txt", "Cisco FY2009 10-K (with exhibit 13.1, the annual report)",
         "history vintage FY2009 (selected data: FY2005-FY2009); the 'why'", False)]:
    src(sid, acc, title, sup, d_only)
    K[key] = (sid, path(acc, pat), path(acc, "10-K__*.rows.txt") if key in ("F2007", "F2008", "F2009") else None, acc)

R = {}     # release key -> (sid, document, accession)
for key, sid, acc, title, sup in [
        ("Q107", "CSC11", "0001193125-06-228341", "Cisco Q1 fiscal 2007 results (8-K exhibit 99.1)",
         "the year-ago inventories of the Q1 FY08 print (October 28, 2006)"),
        ("Q207", "CSC12", "0001193125-07-021349", "Cisco Q2 fiscal 2007 results (8-K exhibit 99.1)",
         "the year-ago inventories of the Q2 FY08 print (January 27, 2007)"),
        ("Q307", "CSC13", "0001193125-07-106059", "Cisco Q3 fiscal 2007 results (8-K exhibit 99.1)",
         "the year-ago inventories of the Q3 FY08 print (April 28, 2007) and the net sales of the quarter before Q4 FY07"),
        ("Q407", "CSC14", "0001193125-07-173689", "Cisco Q4 fiscal 2007 results (8-K exhibit 99.1)", "the Q4 FY07 print and FY2007"),
        ("Q108", "CSC15", "0001193125-07-238464", "Cisco Q1 fiscal 2008 results (8-K exhibit 99.1)", "the Q1 FY08 print"),
        ("Q208", "CSC16", "0001193125-08-021681", "Cisco Q2 fiscal 2008 results (8-K exhibit 99.1)", "the Q2 FY08 print"),
        ("Q308", "CSC18", "0001193125-08-104089", "Cisco Q3 fiscal 2008 results (8-K exhibit 99.1)", "the Q3 FY08 print"),
        ("Q408", "CSC19", "0001193125-08-166496", "Cisco Q4 fiscal 2008 results (8-K exhibit 99.1)", "the Q4 FY08 print and FY2008"),
        ("Q109", "CSC20", "0001193125-08-225857", "Cisco Q1 fiscal 2009 results (8-K exhibit 99.1)", "the Q1 FY09 print"),
        ("Q209", "CSC22", "0001193125-09-018793", "Cisco Q2 fiscal 2009 results (8-K exhibit 99.1)", "the Q2 FY09 print"),
        ("Q309", "CSC24", "0001193125-09-101570", "Cisco Q3 fiscal 2009 results (8-K exhibit 99.1)", "the Q3 FY09 print"),
        ("Q409", "CSC27", "0001193125-09-165404", "Cisco Q4 fiscal 2009 results (8-K exhibit 99.1)", "the Q4 FY09 print and FY2009"),
        ("Q110", "CSC28", "0001193125-09-223763", "Cisco Q1 fiscal 2010 results (8-K exhibit 99.1)", "the Q1 FY10 print")]:
    src(sid, acc, title, sup)
    R[key] = (sid, path(acc, "EX-99.1__*.rows.txt"), acc)
W = {}     # the 10-Qs whose MD&A speaks of the next quarter's revenue (words only)
for key, sid, acc, title in [
        ("W1108", "CSC21", "0001193125-08-238118", "Cisco 10-Q for the quarter ended October 25, 2008"),
        ("W0209", "CSC23", "0001193125-09-030008", "Cisco 10-Q for the quarter ended January 24, 2009"),
        ("W0509", "CSC25", "0001193125-09-115281", "Cisco 10-Q for the quarter ended April 25, 2009")]:
    src(sid, acc, title, "the MD&A's words on the next quarter's revenue (display only)")
    W[key] = (sid, path(acc, "10-Q__*.rows.txt"), acc)

# ── the selected data and the statements of operations of each annual report ─────────────────────────────────────────────────────
STMT = r"(?i)^consolidated statements of operations"
BAL = r"(?i)^consolidated balance sheets"
SEL = {}   # 10-K key -> {fiscal year: {rev, ni, eps, shares, rows}} from its five-year table
for key, fy in [(f"F{y}", y) for y in range(2002, 2010)]:
    p = K[key][1]
    an = r"^Net sales \|"
    rev, a = row(p, r"Net sales", an, n=5)
    # the footnote marks of the FY2004 and FY2005 tables split a cell ('(1,014 | )(3)'): net income is read from the statements there
    eps, b = row(p, r"Net income( \(loss\))? per share—diluted(\(\d\))*|Net income \(loss\) per share — diluted(\(\d\))*", an, n=5)
    sh, c = row(p, r"Shares used in per-share calculation ?— ?diluted(\(\d\))*", an, n=5)
    SEL[key] = {fy - i: dict(rev_m=rev[i], eps_net=eps[i], shares_m=sh[i], rows=[a, b, c]) for i in range(5)}
SEL["F2001"] = {}
s01 = S(K["F2001"][1], "Net sales $22,293 $18,928 $12,173 $ 8,489 $ 6,452", "22,293", "18,928", "12,173", "8,489", "6,452")
for i in range(5):
    SEL["F2001"][2001 - i] = dict(rev_m=s01[i], rows=["Net sales $22,293 $18,928 $12,173 $ 8,489 $ 6,452"])

ST = {}    # 10-K key -> {fiscal year: {rev, gm, rd, sm, ga, oi, ...}} from its statements of operations (three years)
TXT = {    # the plain-text reports: the statement's lines, latest year first
    "F1999": (1999, dict(rev=("NET SALES $12,154 $ 8,488 $ 6,452", "12,154", "8,488", "6,452"),
                         gm=("Gross margin 7,914 5,564 4,209", "7,914", "5,564", "4,209"),
                         rd=("Research and development 1,594 1,026 702", "1,594", "1,026", "702"),
                         sm=("Sales and marketing 2,447 1,572 1,164", "2,447", "1,572", "1,164"),
                         ga=("General and administrative 418 262 206", "418", "262", "206"),
                         oi=("OPERATING INCOME 2,984 2,110 1,629", "2,984", "2,110", "1,629"))),
    "F2000": (2000, dict(rev=("NET SALES $ 18,928 $ 12,173 $ 8,489", "18,928", "12,173", "8,489"),
                         gm=("GROSS MARGIN 12,182 7,914 5,565", "12,182", "7,914", "5,565"),
                         rd=("Research and development 2,704 1,663 1,052", "2,704", "1,663", "1,052"),
                         sm=("Sales and marketing 3,946 2,465 1,579", "3,946", "2,465", "1,579"),
                         ga=("General and administrative 633 381 247", "633", "381", "247"),
                         oi=("OPERATING INCOME 3,235 2,873 2,070", "3,235", "2,873", "2,070"))),
    "F2001": (2001, dict(rev=("Total net sales 22,293 18,928 12,173", "22,293", "18,928", "12,173"),
                         gm=("GROSS MARGIN 11,072 12,182 7,914", "11,072", "12,182", "7,914"),
                         rd=("Research and development 3,922 2,704 1,663", "3,922", "2,704", "1,663"),
                         sm=("Sales and marketing 5,296 3,946 2,465", "5,296", "3,946", "2,465"),
                         ga=("General and administrative 778 633 381", "778", "633", "381"),
                         oi=("OPERATING INCOME (LOSS) (2,004) 3,235 2,873", "(2,004)", "3,235", "2,873")))}
for key, (fy, sn) in TXT.items():
    v = {k: S(K[key][1], *a) for k, a in sn.items()}
    ST[key] = {fy - i: {k: x[i] for k, x in v.items()} | {"rows": {k: a[0] for k, a in sn.items()}} for i in range(3)}
for y in range(2002, 2010):
    p = K[f"F{y}"][1]
    lab = dict(rev=r"Total net sales", gm=r"GROSS MARGIN", rd=r"Research and development", sm=r"Sales and marketing",
               ga=r"General and administrative", oi=r"OPERATING INCOME( \(LOSS\))?",
               pti=r"INCOME (\(LOSS\) )?BEFORE PROVISION FOR INCOME TAXES( AND CUMULATIVE EFFECT OF ACCOUNTING CHANGE)?",
               tax=r"Provision for income taxes", ni=r"NET INCOME( \(LOSS\))?")
    v = {k: row(p, r, STMT, n=3) for k, r in lab.items()}
    ST[f"F{y}"] = {y - i: {k: x[0][i] for k, x in v.items()} | {"rows": {k: x[1] for k, x in v.items()}} for i in range(3)}
for key in ST:                 # the statements' net sales equal the selected data's
    for y, d in ST[key].items():
        if key in SEL:
            assert d["rev"] == SEL[key][y]["rev_m"], (key, y)
INV = {"F1998": S(K["F1998"][1], "Inventories, net 361,986 254,677", "361,986", "254,677"),
       "F1999": S(K["F1999"][1], "Inventories, net 652 362", "652", "362"),
       "F2000": S(K["F2000"][1], "Inventories, net 1,232 658", "1,232", "658"),
       "F2001": S(K["F2001"][1], "Inventories, net 1,684 1,232", "1,684", "1,232")}
INVROW = {"F1998": "Inventories, net 361,986 254,677", "F1999": "Inventories, net 652 362", "F2000": "Inventories, net 1,232 658",
          "F2001": "Inventories, net 1,684 1,232"}
INV["F1998"] = [x / 1000 for x in INV["F1998"]]                 # the FY1998 report is in thousands
REV98 = [x / 1000 for x in S(K["F1998"][1], "NET SALES $8,458,777 $6,440,171 $4,096,007", "8,458,777", "6,440,171")]
for y in range(2002, 2008):
    INV[f"F{y}"], INVROW[f"F{y}"] = row(K[f"F{y}"][1], r"Inventories(, net)?", BAL, n=2)

# ── rule T: ten changes, FY1998-FY2007, the decade of the vintage public on 2008-01-04 (the FY2007 10-K) ─────────────────────────
RT = {"revenue": {"measure": "net sales growth, % (selected financial data)", "unit": 1, "lower_is_better": False},
      "gross_margin": {"measure": "gross-margin change, bp (statements of operations)", "unit": 10, "lower_is_better": False},
      "opex_gap": {"measure": "growth of R&D plus sales and marketing plus G&A less net sales growth, pp (statements of operations)",
                   "unit": 1, "lower_is_better": True},
      "inventory_gap": {"measure": "year-end inventory growth less net sales growth, pp (balance sheets and statements of operations)",
                        "unit": 1, "lower_is_better": True},
      "op_margin": {"measure": "operating-margin change, bp (statements of operations)", "unit": 10, "lower_is_better": False}}
for k in RT:
    RT[k].update(values={}, raw={})
SELKEY = {y: f"F{min(y + 3, 2007)}" for y in range(1998, 2008)}   # the latest five-year table that holds the year and the one before
STKEY = {y: f"F{min(y + 1, 2007)}" for y in range(1998, 2008)}    # the latest three-year statements that hold both
for y in range(1998, 2008):
    key = SELKEY[y]
    a, b = SEL[key][y - 1]["rev_m"], SEL[key][y]["rev_m"]
    RT["revenue"]["raw"][str(y)] = {"source": K[key][0], "revenue_m": [a, b], "rows": SEL[key][y]["rows"][:1]}
    RT["revenue"]["values"][str(y)] = pct(a, b)
    key = STKEY[y]
    d0, d1 = ST[key][y - 1], ST[key][y]
    rv = [d0["rev"], d1["rev"]]
    rw = d1["rows"]
    RT["gross_margin"]["raw"][str(y)] = {"source": K[key][0], "gross_margin_m": [d0["gm"], d1["gm"]], "revenue_m": rv,
                                         "rows": [rw["rev"], rw["gm"]]}
    RT["gross_margin"]["values"][str(y)] = r1((d1["gm"] / rv[1] - d0["gm"] / rv[0]) * 10000)
    RT["op_margin"]["raw"][str(y)] = {"source": K[key][0], "op_income_m": [d0["oi"], d1["oi"]], "revenue_m": rv,
                                      "rows": [rw["rev"], rw["oi"]]}
    RT["op_margin"]["values"][str(y)] = r1((d1["oi"] / rv[1] - d0["oi"] / rv[0]) * 10000)
    rd, sg = [d0["rd"], d1["rd"]], [d0["sm"] + d0["ga"], d1["sm"] + d1["ga"]]
    RT["opex_gap"]["raw"][str(y)] = {"source": K[key][0], "rd_m": rd, "sga_m": sg, "revenue_m": rv,
                                     "rows": [rw["rev"], rw["rd"], rw["sm"], rw["ga"]]}
    RT["opex_gap"]["values"][str(y)] = r2(pctu(rd[0] + sg[0], rd[1] + sg[1]) - pctu(*rv))
    key = f"F{y}"                                                  # year-end inventories: each year's own 10-K, with its net sales
    i1, i0 = INV[key]
    rv = [REV98[1], REV98[0]] if y == 1998 else [ST[key][y - 1]["rev"], ST[key][y]["rev"]]
    RT["inventory_gap"]["raw"][str(y)] = {"source": K[key][0], "inventory_m": [i0, i1], "revenue_m": rv,
                                          "rows": [INVROW[key], "NET SALES $8,458,777 $6,440,171 $4,096,007" if y == 1998 else
                                                   ST[key][y]["rows"]["rev"]]}
    RT["inventory_gap"]["values"][str(y)] = r2(pctu(i0, i1) - pctu(*rv))
for k in RT:
    unit, lower = RT[k]["unit"], RT[k]["lower_is_better"]
    v = sorted(RT[k]["values"].values())
    med = (v[4] + v[5]) / 2
    assert len(v) == 10
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rr = lambda x: math.floor(x / unit + 0.5) * unit
    RT[k]["thresholds"] = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rr(worst + (worst - med)), rr(worst), rr(med), rr(best))))

# ── the history vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────
# FY2004's EPS before the cumulative effect of the accounting change: the FY2006 10-K's statements, the latest filing that prints it
eps04, row04 = row(K["F2006"][1], r"Income per share before cumulative effect of accounting change—diluted", STMT, n=3)
assert eps04 == [0.89, 0.87, 0.70]
LOSS01 = SEL["F2005"][2001]
assert LOSS01["eps_net"] == -0.14
# the FY2001 annual report's pro forma table: it removes the amortization too, so no figure excludes only one-offs
S(K["F2001"][1], "purchased intangible assets 1,055 291 61 23 11", "1,055", "291", "61", "23", "11")
S(K["F2001"][1], "Pro forma net income per share--diluted(2) 0.41 0.53 0.36 0.28 0.23", "0.41", "0.53", "0.36", "0.28", "0.23")
FOOT04 = quote(K["F2007"][1], "Net income for fiscal 2004 included a noncash charge for the cumulative effect of accounting change relating "
               "to share-based compensation expense of $567 million, net of tax, related to the adoption of the Financial Accounting "
               "Standards Board (FASB) Interpretation No. 46(R)")
SBC = {"F2007": "There was no employee share-based compensation expense under Statement of Financial Accounting Standards No. 123, "
                "“Accounting for Stock-Based Compensation” (“SFAS 123”), prior to fiscal 2006"}
SBC["F2008"] = SBC["F2009"] = SBC["F2007"]
SBCDOC = {"F2007": "F2007", "F2008": "F2008", "F2009": "F2008"}     # the FY2009 10-K's table no longer reaches back to FY2005's seam
LEAD = "We design, manufacture, and sell Internet Protocol (IP)-based networking and other products related to the communications and "
LEAD = {"F2007": LEAD + "information technology industry and provide services associated with these products and their use.",
        "F2008": LEAD + "information technology (IT) industry and provide services associated with these products and their use."}
LEAD["F2009"] = LEAD["F2008"]
CHAR = {"F2007": "These markets are characterized by rapid change, converging technologies, and a migration to networking solutions that "
                 "offer superior advantages."}
CHAR["F2008"] = CHAR["F2007"]
CHAR["F2009"] = ("These markets are characterized by rapid change, converging technologies, and a migration to networking and "
                 "communications solutions that offer relative advantages.")
SLOW = {"F2007": "To the extent that an economic slowdown and reduction in capital spending adversely affect spending on Internet "
                 "infrastructure, we could experience material harm to our business, operating results, and financial condition."}
SLOW["F2008"] = SLOW["F2007"]
SLOW["F2009"] = ("To the extent that an economic slowdown and reduction in capital spending adversely affect spending on Internet "
                 "infrastructure, as we are currently seeing, we could experience material harm to our business, operating results, and "
                 "financial condition.")
WEEKS = {"F2007": "Fiscal 2007, 2006, and 2005 were 52-week fiscal years.", "F2008": "Fiscal 2008, 2007, and 2006 were 52-week fiscal years.",
         "F2009": "Fiscal 2009, 2008, and 2007 were 52-week fiscal years."}
ENDS = {1998: "1998-07-25", 1999: "1999-07-31", 2000: "2000-07-29", 2001: "2001-07-28", 2002: "2002-07-27", 2003: "2003-07-26",
        2004: "2004-07-31", 2005: "2005-07-30", 2006: "2006-07-29", 2007: "2007-07-28", 2008: "2008-07-26", 2009: "2009-07-25"}
ENDROW = {"F2007": "July 28, 2007 | July 29, 2006 | July 30, 2005 | July 31, 2004 | July 26, 2003",
          "F2008": "July 26, 2008 | July 28, 2007 | July 29, 2006 | July 30, 2005 | July 31, 2004",
          "F2009": "July 25, 2009 | July 26, 2008 | July 28, 2007 | July 29, 2006 | July 30, 2005"}
NODIV = "The Company has never paid cash dividends on its common stock and has no present plans to do so."


def vintage(key, fy):
    sid, p, body, _ = K[key]
    years = list(range(2002, fy + 1))
    of = {}
    for y in years:            # the latest filing by this vintage's date that reports the year
        k = next(k for k in (f"F{z}" for z in range(fy, 2005, -1)) if y in SEL[k])
        of[y] = (K[k][0], int(k[1:]), SEL[k][y])
    eps = {y: of[y][2]["eps_net"] for y in years}
    esrc = {y: of[y][0] for y in years}
    edoc = {y: of[y][1] for y in years}
    assert eps[2004] == 0.62
    eps[2004], esrc[2004], edoc[2004] = eps04[2], K["F2006"][0], 2006
    q = [quote(body, LEAD[key]), quote(body, CHAR[key]), quote(body, SLOW[key])]
    quote(p, "Cisco common stock is traded on the NASDAQ Global Select Market under the symbol CSCO.")
    quote(p, "is the 52 or 53 weeks ending on the last Saturday in July.")
    quote(p, WEEKS[key])
    quote(p, ENDROW[key])
    quote(p, NODIV)
    quote(K[SBCDOC[key]][1], SBC[key])
    # no Cisco 10-K read calls its own business cyclical: the word is in neither the 10-K's body nor its annual report (asserted)
    for d in (p, body):
        assert not re.search(r"(?i)cyclical", text(d)[0]), (key, d)
    span = "the FY2007 10-K does not call" if fy == 2007 else f"no Cisco 10-K of FY2007-FY{fy} calls"
    why = (f"'{q[0]}' '{q[1]}' '{q[2]}' (FY{fy} 10-K); DURABLE: {span} its own business cyclical (the MU and INTC rule: the word does not "
           "appear); no theme in taxonomy_eras.json is live for a networking equipment maker on these dates (OFFSHORE is scoped to IT "
           "services), so the watch list is empty and the slowdown words stay here (the PEP obesity rule)")
    d, prev = ST[key][fy], ST[key][fy - 1]
    ocf, rf = row(p, r"Net cash provided by operating activities", n=3)
    capex, rg = row(p, r"Acquisition of property and equipment", n=3)
    # the segments (display): net sales by theater, the year and the one before (the rows carry amounts, changes and percentages)
    lines, groups = text(p)[2], []
    i = next(k for k in range(len(lines)) if lines[k].startswith("United States and Canada |"))
    for name in ("United States and Canada", "European Markets", "Emerging Markets", "Asia Pacific", "Japan"):
        ln = next(x for x in lines[i:] if x.startswith(name + " |"))
        c = cells_of(ln)
        CHECK.setdefault(p, []).append(ln)
        groups.append([name, round(num(c[1]) / 1000, 4), r1((num(c[1]) / num(c[2]) - 1) * 100)])
    assert round(sum(g[1] for g in groups), 4) == round(d["rev"] / 1000, 4), (key, groups)
    groups.sort(key=lambda g: -g[1])
    rows = d["rows"]
    FY = f"FY{fy % 100:02d}"
    m = lambda x: f"${x:,.0f}M"
    return {
        "published": SOURCES[sid]["published"],
        "sources": sorted({of[y][0] for y in years} | set(esrc.values()) | {sid, "CSC4", "CSC8"}, key=sidn),
        "fy_label": FY, "kind": "DURABLE", "why": why,
        "eps_normalized": {str(y): eps[y] for y in years},
        "eps_sources": {str(y): esrc[y] for y in years},
        "eps_published": {str(y): SOURCES[esrc[y]]["published"] for y in years},
        "eps_excluded": {},
        "eps_first_excluded": {"2001": (
            "a loss: $(0.14) a diluted share (FY2005 10-K), no figure excluding only one-offs (the FY2001 annual report's pro "
            "forma $0.41 also removes the amortization of goodwill and purchased intangible assets); an excluded year that is not the latest "
            "takes the years before it (the PFE 2003 and MU FY2003 rule), so the history and the P/E window start with FY2002 (FY2001 ended "
            "on July 28, 2001: the window starts 2001-07-29)")},
        "revenue_usd_b": {str(y): round(of[y][2]["rev_m"] / 1000, 6) for y in years},
        "revenue_sources": {str(y): of[y][0] for y in years},
        "diluted_shares_m": {str(y): of[y][2]["shares_m"] for y in years},
        "shares_sources": {str(y): of[y][0] for y in years},
        "shares_published": {str(y): SOURCES[of[y][0]]["published"] for y in years},
        "eps_rows": {str(y): of[y][2]["rows"] + ([row04] if y == 2004 else []) for y in years},
        "eps_first_excluded_rows": LOSS01["rows"][1:2],
        "fiscal_year_ends": {str(y): ENDS[y] for y in range(fy - 4, fy + 1)},
        "normalization": (
            "GAAP diluted EPS before the cumulative effect of an accounting change, each year from the latest filing that reports it: " +
            ", ".join(f"FY{y % 100:02d} FY{edoc[y]} 10-K" for y in years) +
            f" (FY04 $0.70 before the cumulative effect, $0.62 after it: '{FOOT04}'); the releases' non-GAAP EPS removes share-based "
            "compensation and the amortization of purchased intangible assets, which recur (not used: the AVGO and PFE rule), and no figure "
            f"excluding only one-offs is published; a seam as published: '{SBC[key]}' (FY{SBCDOC[key][1:]} 10-K), so FY02-FY05 carry none"),
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": r2(d["oi"] / d["rev"] * 100),
        "prev_fy_op_margin_note": f"{FY} operating income {m(d['oi'])} / net sales {m(d['rev'])} (FY{fy} 10-K)",
        "prev_fy_pretax_margin": r2(d["pti"] / d["rev"] * 100),
        "prev_fy_pretax_margin_note": f"{FY} income before provision for income taxes {m(d['pti'])} / net sales {m(d['rev'])} (FY{fy} 10-K)",
        "prev_fy_gross_margin": r2(d["gm"] / d["rev"] * 100), "prev_fy_sales_growth": r1(pct(prev["rev"], d["rev"])),
        "tax_rate": round(d["tax"] / d["pti"], 4),
        "tax_note": f"{FY} provision for income taxes {m(d['tax'])} / income before it {m(d['pti'])} (FY{fy} 10-K)",
        "fcf_b": round((ocf[0] - abs(capex[0])) / 1000, 3), "fcf_label": FY,
        "fcf_note": f"net cash provided by operating activities {m(ocf[0])} less acquisition of property and equipment {m(abs(capex[0]))}",
        "dividend_annual": 0.0, "dividend_note": f"none: '{NODIV}' (FY{fy} 10-K)",
        "cash_return_text": f"no dividend ('{NODIV}', FY{fy} 10-K)",
        "business_line": "networking equipment maker: routers, switches, advanced technologies, and services",
        "groups": groups, "groups_basis": f"{FY} net sales by theater, the company's five segments (FY{fy} 10-K)",
        "company": "Cisco Systems, Inc.", "exchange": "NASDAQ Global Select Market", "pe_window_start": "2001-07-29",
        "rows": [rows[k] for k in ("rev", "gm", "oi", "pti", "tax", "ni")] + [rf, rg]}


V = [vintage("F2007", 2007), vintage("F2008", 2008), vintage("F2009", 2009)]

# ── prints: each release's quarter against the year-ago quarter in the same release ─────────────────────────────────────────────
PR = []
money = lambda x: f"${x:,.0f}M"


def prior_inv(key):
    """A quarter-end's inventories from its own release (the first column)."""
    v, ln = row(R[key][1], r"Inventories", BAL, n=2)
    return v[0], R[key][0], ln


def qtr(key, quarter, fy, q, period_end, release, inv_key, prev_key, next_print, note=None):
    sid, p, acc = R[key]
    day, when = pub(acc)
    n = 2 if q == 1 else 4
    lab = dict(sales=r"Total net sales", gp=r"GROSS MARGIN", rd=r"Research and development", sm=r"Sales and marketing",
               ga=r"General and administrative", op=r"OPERATING INCOME", pti=r"INCOME BEFORE PROVISION FOR INCOME TAXES",
               tax=r"Provision for income taxes", ni=r"NET INCOME")
    g = {k: row(p, r, STMT, n=n) for k, r in lab.items()}
    g["eps"] = row(p, r"Diluted", STMT, r"^(Net i|I)ncome per share", n=n)
    g["shares"] = row(p, r"Diluted", STMT, r"^Shares used in per-share calculation", n=n)
    inv, inv_row = row(p, r"Inventories", BAL, n=2)
    cash, c1 = row(p, r"Cash and cash equivalents", BAL, n=2)
    ivst, c2 = row(p, r"Investments", BAL, n=2)
    ltd, c3 = row(p, r"Long-term debt", BAL, n=2)
    try:
        cur, c4 = row(p, r"Current portion of long-term debt", BAL, n=2)
    except AssertionError:
        cur, c4 = [0.0, 0.0], None
    tot, c5 = row(p, r"Total", r"CASH AND CASH EQUIVALENTS AND INVESTMENTS", n=2)
    assert tot[0] == cash[0] + ivst[0], (key, tot, cash, ivst)
    if inv_key == key:                     # a Q4: the release's prior year-end column
        ip = (inv[1], sid, inv_row)
    else:
        ip = prior_inv(inv_key)
    prev, prow = row(R[prev_key][1], r"Total net sales", STMT)
    v = {k: x[0] for k, x in g.items()}
    raw = dict(sales_m=v["sales"][0], sales_prior_m=v["sales"][1], gross_profit_m=v["gp"][0], gross_profit_prior_m=v["gp"][1],
               rd_m=v["rd"][0], rd_prior_m=v["rd"][1], sga_m=v["sm"][0] + v["ga"][0], sga_prior_m=v["sm"][1] + v["ga"][1],
               op_income_m=v["op"][0], op_income_prior_m=v["op"][1], inventory_m=inv[0], inventory_prior_m=ip[0],
               sales_prev_q_m=prev[0])
    gm, gm0 = raw["gross_profit_m"] / raw["sales_m"] * 100, raw["gross_profit_prior_m"] / raw["sales_prior_m"] * 100
    om, om0 = raw["op_income_m"] / raw["sales_m"] * 100, raw["op_income_prior_m"] / raw["sales_prior_m"] * 100
    ox, ox0 = raw["rd_m"] + raw["sga_m"], raw["rd_prior_m"] + raw["sga_prior_m"]
    sg = pctu(raw["sales_prior_m"], raw["sales_m"])
    m = re.search(r"During the \w+ quarter of fiscal \d{4}, Cisco repurchased .*? for an aggregate purchase price of "
                  r"(approximately )?\$[\d.]+ (b|m)illion\.", text(p)[0])
    buy = quote(p, m.group(0))
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release,
          "release_time": f"after the close: 8-K {when}; public before the open of the next trading day",
          "period_end": period_end, "raw": raw,
          "rows": {k: x[1] for k, x in g.items()} | dict(inv=inv_row, cash=c1, investments=c2, ltd=c3) | ({"cur": c4} if c4 else {}),
          "inventory_prior_row": {"source": ip[1], "row": ip[2]}, "sales_prev_q_row": {"source": R[prev_key][0], "row": prow},
          "extra_sources": sorted({ip[1], R[prev_key][0]} - {sid}, key=sidn),
          "sales_b": round(raw["sales_m"] / 1000, 4), "sales_pct": r1(sg), "seq_pct": r1(pctu(prev[0], raw["sales_m"])),
          "gross_margin": r2(gm), "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": r2(om), "op_margin_bp": r1((om - om0) * 100),
          "opex_pct": r1(pctu(ox0, ox)), "opex_gap_pp": r1(pctu(ox0, ox) - sg),
          "inventory_b": round(inv[0] / 1000, 4), "inventory_pct": r1(pctu(ip[0], inv[0])),
          "inventory_gap_pp": r1(pctu(ip[0], inv[0]) - sg),
          "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1], "diluted_shares_m": v["shares"][0],
          "cash_b": round(tot[0] / 1000, 3), "ltd_b": round(ltd[0] / 1000, 3),
          "debt_note": f"debt ${(ltd[0] + cur[0]) / 1000:.3f}B",
          "sales_note": f"net sales {money(raw['sales_m'])} vs {money(raw['sales_prior_m'])} a year earlier, {money(prev[0])} the quarter before",
          "inventory_note": f"inventories {money(inv[0])} ({period_end}) vs {money(ip[0])} a year earlier (" +
                            ("the release's prior year-end column)" if inv_key == key else "the year-ago quarter's release)"),
          "eps_note": f"GAAP diluted EPS ${v['eps'][0]:.2f} vs ${v['eps'][1]:.2f}",
          "shares_note": f"diluted shares {v['shares'][0]:,.0f}M", "next_print": next_print,
          "cash_return_text": f"no dividend; '{buy}' ({quarter} release)"}
    if note:
        pr["note"] = note(p)
    if q == 4:                             # the full year extends the history from the release until the 10-K
        f = f"FY{fy % 100:02d}"
        rel = f"{quarter} release"
        pr["fy_actual"] = {
            "fy": fy, "fy_label": f, "eps_normalized": v["eps"][2], "revenue_usd_b": round(v["sales"][2] / 1000, 6),
            "diluted_shares_m": v["shares"][2], "normalization_note": f"{f} from the {rel} (GAAP)",
            "op_margin": r2(v["op"][2] / v["sales"][2] * 100),
            "op_margin_note": f"{f} operating income {money(v['op'][2])} / net sales {money(v['sales'][2])} ({rel})",
            "pretax_margin": r2(v["pti"][2] / v["sales"][2] * 100),
            "pretax_margin_note": f"{f} income before provision for income taxes {money(v['pti'][2])} / net sales {money(v['sales'][2])} ({rel})",
            "gross_margin": r2(v["gp"][2] / v["sales"][2] * 100), "sales_growth": r1(pct(v["sales"][3], v["sales"][2])),
            "tax_rate": round(v["tax"][2] / v["pti"][2], 4),
            "tax_note": f"{f} provision for income taxes {money(v['tax'][2])} / income before it {money(v['pti'][2])}",
            "rows": [x[1] for x in g.values()]}
        vk = {2007: V[0], 2008: V[1], 2009: V[2]}[fy]                # the 10-K that follows agrees with the release (asserted)
        assert (vk["eps_normalized"][str(fy)], vk["diluted_shares_m"][str(fy)], vk["revenue_usd_b"][str(fy)]) == (
            v["eps"][2], v["shares"][2], round(v["sales"][2] / 1000, 6)), fy
    assert dt.date.fromisoformat(period_end).weekday() == 5, quarter
    PR.append(pr)


RECL = "Certain reclassifications have been made to prior period amounts to conform to the current period’s presentation"
recl = lambda p: ("the year-ago lines are the release's own, reclassified between cost of sales and operating expenses: '" + quote(p, RECL) + "'")
qtr("Q407", "Q4 FY07", 2007, 4, "2007-07-28", "Aug 7", "Q407", "Q307", "Q1 FY08 print (November)")
qtr("Q108", "Q1 FY08", 2008, 1, "2007-10-27", "Nov 7", "Q107", "Q407", "Q2 FY08 print (February)")
qtr("Q208", "Q2 FY08", 2008, 2, "2008-01-26", "Feb 6", "Q207", "Q108", "Q3 FY08 print (May)")
qtr("Q308", "Q3 FY08", 2008, 3, "2008-04-26", "May 6", "Q307", "Q208", "Q4 FY08 print (August)",
    lambda p: "the charge stays in, as published: '" + quote(p, "GAAP net income and GAAP earnings per share for the third quarter of fiscal 2008 "
              "included an acquisition-related charge of $246 million or $0.04 per share.") + "' (no figure excluding only it is published)")
qtr("Q408", "Q4 FY08", 2008, 4, "2008-07-26", "Aug 5", "Q408", "Q308", "Q1 FY09 print (November)")
qtr("Q109", "Q1 FY09", 2009, 1, "2008-10-25", "Nov 5", "Q108", "Q408", "Q2 FY09 print (February)",
    lambda p: recl(p) + "; '" + quote(p, "As previously disclosed, a tax benefit of $162 million or approximately $0.03 per share relating to a "
              "settlement of certain U.S. income tax matters was included in both the GAAP and non-GAAP results for the first quarter of the "
              "prior fiscal year.") + "'")
qtr("Q209", "Q2 FY09", 2009, 2, "2009-01-24", "Feb 4", "Q208", "Q109", "Q3 FY09 print (May)", recl)
qtr("Q309", "Q3 FY09", 2009, 3, "2009-04-25", "May 6", "Q308", "Q209", "Q4 FY09 print (August)", recl)
qtr("Q409", "Q4 FY09", 2009, 4, "2009-07-25", "Aug 5", "Q409", "Q309", "Q1 FY10 print (November)",
    lambda p: recl(p) + "; the charges stay in, as published: '" + quote(p, "GAAP net income and GAAP earnings per share for the fourth quarter "
              "of fiscal 2009 and for fiscal year 2009 include a tax charge of $174 million or $0.03 per share and a charge for enhanced early "
              "retirement benefits of $138 million or $0.02 per share.") + "' (no figure excluding only them is published)")
qtr("Q110", "Q1 FY10", 2010, 1, "2009-10-24", "Nov 4", "Q109", "Q409", "Q2 FY10 print (February)")

# ── guides: words only (no release, 10-Q, 10-K or other 8-K of the range guides revenue, EPS or a margin in numbers; the releases leave
# the outlook to the conference call: 'Cisco will discuss second quarter results and business outlook on a conference call') ────────
G = []
for key, quarter, w, doc in [
        ("W1108", "Q2 FY09", "Based on the decline in our business that we began to experience in October 2008, we anticipate that our revenue "
         "will decline on a year-over-year basis in the second quarter of fiscal 2009.", "10-Q of 2008-11-18"),
        ("W0209", "Q3 FY09", "we anticipate that our revenue will continue to decline on a year-over-year basis in the third quarter of "
         "fiscal 2009.", "10-Q of 2009-02-17"),
        ("W0509", "Q4 FY09", "we anticipate that our total revenue will continue to decline on a year-over-year basis in the fourth quarter of "
         "fiscal 2009.", "10-Q of 2009-05-20")]:
    sid, p, acc = W[key]
    assert pub(acc)[0] == doc[-10:], (key, pub(acc))
    G.append({"fy": 2009, "published": pub(acc)[0], "source": sid, "doc": doc, "quarter": quarter, "words": quote(p, w)})
CALL = {}
for key, (sid, p, acc) in R.items():        # every release of the range leaves the outlook to the call and prints no figure for it
    m = re.search(r"Cisco will discuss (first|second|third|fourth)[- ]quarter( and fiscal year)?( \d{4})?( fiscal year)? results and business outlook on a conference call|"
                  r"Cisco will discuss [^.]*business outlook[^.]*conference call", text(p)[0])
    assert m, key
    CALL[key] = quote(p, m.group(0))
    assert not re.search(r"(?i)\bguidance\b.{0,80}\d+%", text(p)[0]), key

facts = {
    "_doc": ("Dated fact sheet for the CSCO retrospectives (retro/README.md, 'CSCO'), generated by retro/generators/csco/gen_csco.py from "
             "Cisco's own filings. Every value carries a source id and its publication date; the builder reads nothing published after AS_OF."),
    "ticker": "CSCO", "sources": dict(sorted(SOURCES.items(), key=lambda kv: sidn(kv[0]))), "history_vintages": V, "prints": PR,
    "guides": G, "dividends": [], "events": [], "company_names": [], "listings": [], "splits": [], "rule_t": RT,
    "fiscal_calendar": "the 52 or 53 weeks ending on the last Saturday in July (each 10-K's Note 1); the company's fiscal-year label",
    "price_basis": ("Yahoo CSCO closes, as traded from 2000-03-23, the day of its last split factor in the range; before it the series is on the "
                    "basis after the 3-for-2 split of 1998-09-16 and the 2-for-1 splits of 1999-06-22 and 2000-03-23. Every per-share figure "
                    "in this sheet is from a filing after them (the FY2005 10-K on)")}
out = A.out or os.path.join(REPO, "retro", "facts", "CSCO.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
chk = A.checklist or os.path.join(SP, "checklist_csco.json")
with open(chk, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(SOURCES)} sources, {len(V)} vintages, {len(PR)} prints, {len(G)} guides (words)")
for k in RT:
    print(k, list(RT[k]["values"].values()), RT[k]["thresholds"])
for v in V:
    print(v["published"], v["eps_normalized"], v["diluted_shares_m"], v["sources"], v["groups"])
for p in PR:
    print(p["quarter"], p["published"], *(p[k] for k in ("sales_pct", "seq_pct", "gross_margin", "gross_margin_bp", "op_margin", "op_margin_bp",
          "opex_gap_pp", "inventory_pct", "inventory_gap_pp", "eps_q", "eps_q_prior", "cash_b", "debt_note")))
