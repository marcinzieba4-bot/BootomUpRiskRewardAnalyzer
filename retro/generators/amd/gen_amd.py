#!/usr/bin/env python3
"""
Generate retro/facts/AMD.json (Advanced Micro Devices, Inc., NYSE: AMD, CIK 2488) for 2008-2009 from the filings' converted rows.

    python3 -I retro/generators/amd/gen_amd.py FILINGS_DIR [--check]

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 2488 DIR
    python3 retro/tools/edgar.py fetch 2488 DIR --from 2007-01-01 --to 2010-02-28 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 2488 DIR --from 1998-01-01 --to 2007-06-01 --forms 10-K 10-K405 10-K/A 10-Q
Every figure is read from its own row (a release's statement of operations and balance sheet, a 10-Q's balance sheet, a 10-K's
selected financial data, statements, segment table and tax note; the old plain-text 10-Ks' financial summaries and balance sheets
by their own lines), every rate is computed, every quoted sentence is asserted present in its own filing, and DIR/checklist.json is
written for retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC, converted to ET): accepted at or
after 16:00 ET, the next trading day (AMD's own price series); before 2003 EDGAR gives the filing date only. --check compares the
output with the committed fact sheet. Later ranges (2010 on) are to be appended by gen_amd_<range>.py scripts, as for AMGN and MU.
"""
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "AMD.json")
ET = ZoneInfo("America/New_York")
CIK = "2488"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("AMD")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}


def dated(acc):
    """(published, filed text) by the acceptance-time rule."""
    r = ALLROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if r[1][11:19] in ("05:00:00", "04:00:00") and acc[:10] in ("0001012870", "0000898430"):   # EDGAR gives the date only
        return day, f"filed {day} (EDGAR gives the filing date only)"
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        nxt = next(d for d in DAYS if d > day)
        return nxt, f"{t.strftime('%Y-%m-%d %H:%M')} ET, after the close"
    if hm < "09:30":
        return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, before the open"
    return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, during the session"


def path(sub, acc, pat):
    ps = sorted(glob.glob(os.path.join(D, sub, acc, pat)))
    assert len(ps) == 1, (acc, pat, ps)
    return ps[0]


_TXT = {}


def text(p):
    if p not in _TXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            _TXT[p] = fh.read()
    return _TXT[p]


norm = lambda s: re.sub(r"\s+", " ", s)


def quote(p, s):
    """Assert s (whitespace collapsed) is in file p; record it for verbatim.py."""
    assert norm(s) in norm(text(p)), (p, s[:160])
    CHECKLIST.setdefault(p, [])
    if s not in CHECKLIST[p]:
        CHECKLIST[p].append(s)
    return s


def num(tok):
    t = tok.strip().replace("$", "").replace(",", "").replace(" ", "")
    neg = t.startswith("(")
    v = float(t.strip("()"))
    return -v if neg else v


def nums(r):
    """The numbers of a converted row's cells after the label ('—' cells as None)."""
    out = []
    for c in r.split("|")[1:]:
        c = c.strip()
        if c in ("—", "-"):
            out.append(None)
        elif re.fullmatch(r"\$?\s*\(?\s*[\d,]+(\.\d+)?\s*\)?", c):
            out.append(num(c))
    return out


def lines(p, start=None, stop=None):
    """The converted rows of p, optionally from the first line containing start to the next line containing stop."""
    ls = text(p).split("\n")
    if start is not None:
        i = next(k for k, l in enumerate(ls) if start in l)
        ls = ls[i:]
        if stop is not None:
            j = next(k for k, l in enumerate(ls) if stop in l and k > 0)
            ls = ls[:j]
    return ls


def row(p, label, nth=0, start=None, stop=None, after=None):
    """The nth row of p (within a slice) whose first cell is exactly label; asserted, returned with its numbers."""
    ls = lines(p, start, stop)
    if after is not None:
        ls = ls[next(k for k, l in enumerate(ls) if after in l):]
    rs = [l for l in ls if "|" in l and l.split("|")[0].strip() == label]
    assert len(rs) > nth, (p, label, start)
    quote(p, rs[nth])
    return rs[nth], nums(rs[nth])


def txt_line(p, regex, nth=0):
    """A plain-text filing's line (old 10-Ks): the nth match of regex, asserted, with its numbers."""
    ms = list(re.finditer(regex, text(p), re.M))
    assert len(ms) > nth, (p, regex)
    line = ms[nth].group(0).rstrip()
    quote(p, line)
    return line, [num(x) for x in re.findall(r"\(?\$?\s*[\d,]{2,}(?:\.\d+)?\)?", line.split("..")[-1] if ".." in line else line)
                  if re.search(r"\d", x)]


def url_for(acc, docfile):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{docfile}"


SOURCES = {}


def source(sid, acc, sub, pat, title, supports):
    p = path(sub, acc, pat)
    doc = os.path.basename(p).split("__", 1)[1]
    if doc.endswith(".rows.txt"):
        doc = doc[:-9] + ".htm"
    if not re.search(r"\.(htm|txt)$", doc):
        doc = f"{acc}.txt"           # a plain-text 10-K document without its own name: the full submission
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return p


pct = lambda a, b: (b / a - 1) * 100
r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# RULE T: ten annual changes, 1997-2006 (the decade of the FY2006 10-K, the vintage public on 2008-01-04), each from the latest
# 10-K published by 2008-01-04 that reports the lines it needs for both years: revenue, gross margin, the opex lines and operating
# income from the five-year selected data (financial summary); year-end inventories with net sales from each year's own 10-K.
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {  # fiscal year -> (source id, accession, sub, document pattern, title, format)
    1997: ("AMD1", "0001012870-98-000595", "tenk", "10-K405__1", "AMD FY1997 10-K405", "txt"),
    1998: ("AMD2", "0001012870-99-000892", "tenk", "EX-13__7", "AMD FY1998 10-K (exhibit 13, the annual report)", "txt"),
    1999: ("AMD3", "0001012870-00-001494", "tenk", "EX-13__9", "AMD FY1999 10-K405 (exhibit 13, the annual report)", "txt"),
    2000: ("AMD4", "0001012870-01-001228", "tenk", "EX-13__0013.txt", "AMD FY2000 10-K405 (exhibit 13, the annual report)", "txt"),
    2001: ("AMD5", "0001012870-02-001071", "tenk", "EX-13__dex13.txt", "AMD FY2001 10-K (exhibit 13, the annual report)", "txt"),
    2002: ("AMD6", "0001012870-03-001181", "tenk", "10-K__d10k.rows.txt", "AMD FY2002 10-K", "rows"),
    2003: ("AMD7", "0001193125-04-037179", "tenk", "10-K__d10k.rows.txt", "AMD FY2003 10-K", "rows"),
    2004: ("AMD8", "0001193125-05-039876", "tenk", "10-K__d10k.rows.txt", "AMD FY2004 10-K", "rows"),
    2005: ("AMD9", "0001193125-06-040130", "tenk", "10-K__d10k.rows.txt", "AMD FY2005 10-K", "rows"),
    2006: ("AMD10", "0001193125-07-044191", "tenk", "10-K__d10k.rows.txt", "AMD FY2006 10-K", "rows"),
}
P10K = {}
for y, (sid, acc, sub, pat, title, fmt) in TENK.items():
    sup = ("rule T: " + ("the five-year selected data" if y >= 2000 else "the five-year financial summary") +
           f" and FY{y} year-end inventories with that filing's net sales")
    if y == 2006:
        sup = ("the FY2006 history vintage (EPS, net revenue, diluted shares, margins, segments, cash flow, Items 1A and 5); " + sup)
    P10K[y] = source(sid, acc, sub, pat, title, sup)


def summary(y):
    """The five-year summary of the FY y 10-K: {year: {revenue, cost, rd, sga, op}} in $ millions, with its rows."""
    p = P10K[y]
    if TENK[y][5] == "rows":
        first = "Net Revenue" if y == 2006 else ("Net sales" if y == 2005 else "Net Sales")
        start = "Five Years Ended"
        lab = {"revenue": first, "cost": "Cost of sales", "rd": "Research and development",
               "sga": "Marketing, general and administrative", "op": "Operating income (loss)"}
        out, rows = {}, []
        for k, l in lab.items():
            r, v = row(p, l, start=start)
            rows.append(r)
            v = [x for x in v if x is not None][:5]
            scale = 1000.0 if y <= 2005 else 1.0
            for i, yy in enumerate(range(y, y - 5, -1)):
                out.setdefault(yy, {})[k] = v[i] / scale
        return out, rows
    # plain text (FY1999-FY2001 financial summaries; 1997 and 1998 not needed as summary years)
    src = text(p)
    i = src.index("FINANCIAL SUMMARY") if "FINANCIAL SUMMARY" in src else src.index("Five Years Ended")
    seg = src[i:i + 6000]
    out, rows = {}, []
    for k, rx in [("revenue", r"^Net sales[ ]{3,}.*$"), ("cost", r"^ +Cost of sales[ ]{3,}.*$"),
                  ("rd", r"^ +Research and development[ ]{3,}.*$"), ("sga", r"^ +Marketing, general and administrative[ ]{3,}.*$"),
                  ("op", r"^Operating income \(loss\)[ ]{3,}.*$")]:
        m = re.search(rx, seg, re.M)
        assert m, (p, k)
        line = m.group(0).rstrip()
        quote(p, line)
        rows.append(line)
        v = [num(x) for x in re.findall(r"\(?[\d,]{3,}\)?", line)]
        assert len(v) == 5, (p, k, v)
        for j, yy in enumerate(range(y, y - 5, -1)):
            out.setdefault(yy, {})[k] = v[j] / 1000.0
    return out, rows


SUMMARY = {y: summary(y) for y in (2000, 2001, 2002, 2003, 2004, 2005, 2006)}


def summary_source(y):
    """The latest 10-K published by 2008-01-04 whose five-year summary reports both y-1 and y: the FY min(y+3, 2006) 10-K."""
    return min(y + 3, 2006)


INV_SPEC = {  # FY y 10-K: (inventory regex or label, net sales regex or label, thousands?)
    1997: (r"^ +Total inventories\.{5,}.*$", r"^NET SALES\.{5,}.*$"),
    1998: (r"^ +Total inventories {5,}.*$", r"^Net sales {10,}\$2,542,141 +\$ 2,356,375.*$"),
    1999: (r"^ +Total inventories {5,}.*$", r"^Net sales {10,}\$2,857,604 +\$2,542,141.*$"),
    2000: (r"^ +Total inventories {5,}.*$", r"^Net sales {10,}\$4,644,187 +\$2,857,604 +\$2,542,141$"),
    2001: (r"^ +Total inventories {5,}.*$", r"^Net sales {10,}\$ 3,891,754 +\$4,644,187 +\$2,857,604$"),
}


def inventories(y):
    """FY y year-end inventories against FY y-1 with that 10-K's net sales ($ millions), and the rows."""
    p = P10K[y]
    if y <= 2001:
        irx, srx = INV_SPEC[y]
        il, iv = txt_line(p, irx)
        sl, sv = txt_line(p, srx)
        iv = [x for x in iv][-2:]
        return (iv[1] / 1000, iv[0] / 1000), (sv[1] / 1000, sv[0] / 1000), [il, sl]
    ir, iv = row(p, "Total inventories")
    if y == 2002:
        sr, sv = row(p, "Net sales")
    elif y == 2003:
        sr, sv = row(p, "Net Sales", start="Five Years Ended")
    elif y == 2004:
        sr, sv = row(p, "Total net sales")
    elif y == 2005:
        sr, sv = row(p, "Net sales", start="Five Years Ended")
    else:
        sr, sv = row(p, "Net Revenue", start="Five Years Ended")
    sc = 1000.0 if y <= 2005 else 1.0
    return (iv[1] / sc, iv[0] / sc), (sv[1] / sc, sv[0] / sc), [ir, sr]


RT_YEARS = list(range(1997, 2007))
RT = {k: {"values": {}, "raw": {}} for k in ("revenue", "gross_margin", "opex_gap", "inventory_gap", "op_margin")}
for y in RT_YEARS:
    s = summary_source(y)
    data, rws = SUMMARY[s]
    a, b = data[y - 1], data[y]
    src = TENK[s][0]
    rev = [a["revenue"], b["revenue"]]
    gm = [a["revenue"] - a["cost"], b["revenue"] - b["cost"]]
    RT["revenue"]["raw"][str(y)] = {"source": src, "revenue_m": [round(x, 3) for x in rev], "rows": [rws[0]]}
    RT["gross_margin"]["raw"][str(y)] = {"source": src, "gross_margin_m": [round(x, 3) for x in gm],
                                         "revenue_m": [round(x, 3) for x in rev], "rows": [rws[0], rws[1]]}
    RT["opex_gap"]["raw"][str(y)] = {"source": src, "rd_m": [round(a["rd"], 3), round(b["rd"], 3)],
                                     "sga_m": [round(a["sga"], 3), round(b["sga"], 3)], "revenue_m": [round(x, 3) for x in rev],
                                     "rows": [rws[0], rws[2], rws[3]]}
    RT["op_margin"]["raw"][str(y)] = {"source": src, "op_income_m": [round(a["op"], 3), round(b["op"], 3)],
                                      "revenue_m": [round(x, 3) for x in rev], "rows": [rws[0], rws[4]]}
    inv, sal, irws = inventories(y)
    RT["inventory_gap"]["raw"][str(y)] = {"source": TENK[y][0], "inventory_m": [round(x, 3) for x in inv],
                                          "revenue_m": [round(x, 3) for x in sal], "rows": irws}


def rule_t_value(k, r):
    if k == "revenue":
        return round(pct(*r["revenue_m"]) + 0.0, 2)
    if k == "gross_margin":
        (g0, g1), (a0, a1) = r["gross_margin_m"], r["revenue_m"]
        return round((g1 / a1 - g0 / a0) * 10000 + 0.0, 1)
    if k == "op_margin":
        (o0, o1), (a0, a1) = r["op_income_m"], r["revenue_m"]
        return round((o1 / a1 - o0 / a0) * 10000 + 0.0, 1)
    if k == "opex_gap":
        (d0, d1), (s0, s1), (a0, a1) = r["rd_m"], r["sga_m"], r["revenue_m"]
        return round(pct(d0 + s0, d1 + s1) - pct(a0, a1) + 0.0, 2)
    (i0, i1), (a0, a1) = r["inventory_m"], r["revenue_m"]
    return round(pct(i0, i1) - pct(a0, a1) + 0.0, 2)


import math  # noqa: E402
RULE_T_KEYS = {"revenue": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "inventory_gap": (1, True),
               "op_margin": (10, False)}
MEASURE = {
    "revenue": "revenue growth, % (five-year selected data or financial summary of the latest 10-K by 2008-01-04 reporting both years)",
    "gross_margin": "gross-margin change, bp (net sales less cost of sales, the same summary)",
    "opex_gap": "R&D plus marketing, general and administrative growth less revenue growth, pp (the same summary)",
    "inventory_gap": "year-end inventory growth less net sales growth, pp (each year's own 10-K)",
    "op_margin": "operating-margin change, bp (operating income (loss) over revenue, the same summary)",
}
for k, (unit, lower) in RULE_T_KEYS.items():
    vals = {y: rule_t_value(k, RT[k]["raw"][y]) for y in RT[k]["raw"]}
    RT[k]["values"] = vals
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rr = lambda x: math.floor(x / unit + 0.5) * unit
    RT[k].update(unit=unit, lower_is_better=lower, measure=MEASURE[k],
                 thresholds=dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rr(worst + (worst - med)), rr(worst), rr(med), rr(best)))))
    RT[k] = {kk: RT[k][kk] for kk in ("measure", "unit", "lower_is_better", "values", "thresholds", "raw")}

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# QUARTERLY PRINTS: the earnings releases (8-K exhibit 99.1), Q2 2007 to Q3 2009, and the year-ago quarters' 10-Qs
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENQ = {  # quarter end label -> (source id, accession, title)
    "Q2 2006": ("AMD11", "0001193125-06-169620", "AMD Q2 2006 10-Q", 1000.0),
    "Q3 2006": ("AMD12", "0001193125-06-230604", "AMD Q3 2006 10-Q", 1000.0),
    "Q1 2007": ("AMD13", "0001193125-07-108224", "AMD Q1 2007 10-Q", 1.0),
    "Q2 2007": ("AMD14", "0001193125-07-172819", "AMD Q2 2007 10-Q", 1.0),
    "Q3 2007": ("AMD15", "0001193125-07-238299", "AMD Q3 2007 10-Q", 1.0),
    "Q1 2008": ("AMD16", "0001193125-08-105559", "AMD Q1 2008 10-Q", 1.0),
    "Q2 2008": ("AMD17", "0001193125-08-168449", "AMD Q2 2008 10-Q", 1.0),
    "Q3 2008": ("AMD18", "0001193125-08-228082", "AMD Q3 2008 10-Q", 1.0),
}
PQ = {}
for q, (sid, acc, title, sc) in TENQ.items():
    PQ[q] = (source(sid, acc, "tenq", "10-Q*.rows.txt", title,
                    f"the {q} quarter-end inventories, the year-ago column of the next year's {q[:2]} print's inventory signal"), sc)

REL = [  # quarter, fy, q, accession, source id, period end, release day text, next print
    ("Q2 2007", 2007, 2, "0001193125-07-158181", "AMD20", "2007-06-30", "Jul 19", "Q3 2007 print (mid-October)"),
    ("Q3 2007", 2007, 3, "0001193125-07-221279", "AMD21", "2007-09-29", "Oct 18", "Q4 2007 print (mid-January)"),
    ("Q4 2007", 2007, 4, "0001193125-08-008082", "AMD22", "2007-12-29", "Jan 17", "Q1 2008 print (mid-April)"),
    ("Q1 2008", 2008, 1, "0001193125-08-083680", "AMD24", "2008-03-29", "Apr 17", "Q2 2008 print (mid-July)"),
    ("Q2 2008", 2008, 2, "0001193125-08-152848", "AMD25", "2008-06-28", "Jul 17", "Q3 2008 print (mid-October)"),
    ("Q3 2008", 2008, 3, "0001193125-08-211653", "AMD26", "2008-09-27", "Oct 16", "Q4 2008 print (mid-January)"),
    ("Q4 2008", 2008, 4, "0001193125-09-009751", "AMD28", "2008-12-27", "Jan 22", "Q1 2009 print (mid-April)"),
    ("Q1 2009", 2009, 1, "0001193125-09-083507", "AMD29", "2009-03-28", "Apr 21", "Q2 2009 print (mid-July)"),
    ("Q2 2009", 2009, 2, "0001193125-09-152273", "AMD30", "2009-06-27", "Jul 21", "Q3 2009 print (mid-October)"),
    ("Q3 2009", 2009, 3, "0001193125-09-208500", "AMD31", "2009-09-26", "Oct 15", "Q4 2009 print (mid-January)"),
]
YEAR_AGO_INV = {"Q2 2007": "Q2 2006", "Q3 2007": "Q3 2006", "Q1 2008": "Q1 2007", "Q2 2008": "Q2 2007", "Q3 2008": "Q3 2007",
                "Q1 2009": "Q1 2008", "Q2 2009": "Q2 2008", "Q3 2009": "Q3 2008"}
NOTES = {  # charges and basis changes as published (charges stay in the signals, the MU and NVDA rule)
    "Q2 2007": None,
    "Q3 2007": None,
    "Q4 2007": ("'Fourth quarter net loss included charges of $1.675 billion, or $2.89 per share, of which $1.669 billion were "
                "operating charges.' (the ATI goodwill and intangible impairment of $1,608M in the operating loss; as published, "
                "charges stay in)"),
    "Q1 2008": None,
    "Q2 2008": ("'Second quarter 2008 gross margin was 52 percent. Excluding the positive impact associated with the sale of 200mm "
                "manufacturing equipment, second quarter 2008 gross margin was 37 percent, compared to 41 percent in the first quarter "
                "of 2008 and 34 percent in the second quarter of 2007.' (as published, the gain in cost of sales); continuing operations "
                "from this release: 'AMD decided to divest its Handheld and DTV product businesses' (the year-ago quarter recast in the release)"),
    "Q3 2008": ("'AMD (NYSE:AMD) today reported third quarter 2008 revenue from continuing operations of $1.776 billion, including "
                "process technology license revenue of $191 million.' (as published)"),
    "Q4 2008": ("the Handheld business back in continuing operations, as the release shows every column; the ATI goodwill and "
                "intangible impairment of $684M and restructuring charges of $50M in the operating loss (as published)"),
    "Q1 2009": ("'For financial reporting purposes, AMD consolidates the operating results of GLOBALFOUNDRIES Inc. in its results as "
                "of March 2, 2009 and has created the Foundry segment as of the start of the fiscal year.' (as published: the Foundry "
                "segment's costs in the statement; EPS attributable to AMD common stockholders, continuing operations)"),
    "Q2 2009": ("GLOBALFOUNDRIES consolidated, as published; the year-ago quarter as the release recasts it (FSP APB 14-1 and SFAS 160 "
                "adopted retrospectively in the first quarter of 2009, the Handheld business in continuing operations)"),
    "Q3 2009": ("GLOBALFOUNDRIES consolidated, as published; the year-ago quarter as the release recasts it"),
}


def stmt_rows(p, label, nth=0, after=None):
    return row(p, label, nth, start="CONSOLIDATED STATEMENTS OF OPERATIONS", stop="CONSOLIDATED BALANCE SHEETS", after=after)


def bal_rows(p, label):
    return row(p, label, 0, start="CONSOLIDATED BALANCE SHEETS", stop="Total Liabilities and")


PRINTS, PREL = [], {}
for (qt, fy, qn, acc, sid, end, rday, nxt) in REL:
    p = source(sid, acc, "eightk", "EX-99.1*.rows.txt", f"AMD {qt} earnings release (8-K exhibit 99.1)",
               f"the {qt} print: net revenue, gross margin, R&D, MG&A and operating income against the year-ago quarter, "
               "inventories, cash, debt, EPS and shares; its Current Outlook")
    PREL[qt] = p
    if qt == "Q2 2008":
        quote(p, "AMD decided to divest its Handheld and DTV product businesses")
    rows = {}
    rows["sales"], s = stmt_rows(p, "Net revenue")
    rows["gp"], g = stmt_rows(p, "Gross margin")
    rows["rd"], rd = stmt_rows(p, "Research and development")
    rows["sga"], sg = stmt_rows(p, "Marketing, general and administrative")
    rows["op"], op = stmt_rows(p, "Operating income (loss)")
    if qt in ("Q2 2007", "Q3 2007", "Q4 2007", "Q1 2008"):
        rows["eps"], e = stmt_rows(p, "Diluted", 0)
        rows["shares"], sh = stmt_rows(p, "Diluted", after="Shares used in per share calculation")
        eps_basis = "GAAP diluted EPS"
    elif qt == "Q2 2008":
        rows["eps"], e = stmt_rows(p, "Continuing operations")
        rows["shares"], sh = stmt_rows(p, "Diluted", after="Shares used in per share calculation")
        eps_basis = "GAAP diluted EPS from continuing operations"
    else:
        rows["eps"], e = stmt_rows(p, "Continuing operations")
        rows["shares"], sh = stmt_rows(p, "Basic and diluted", after="Shares used in per share calculation")
        eps_basis = ("GAAP diluted EPS from continuing operations" if fy == 2008 else
                     "GAAP diluted EPS attributable to AMD common stockholders, continuing operations")
    rows["cash"], cash = bal_rows(p, "Cash, cash equivalents and marketable securities")
    rows["inv"], inv = bal_rows(p, "Inventories")
    rows["cur_debt"], cd = bal_rows(p, "Current portion of long-term debt and capital lease obligations")
    rows["ltd"], ltd = bal_rows(p, "Long-term debt and capital lease obligations, less current portion")
    if qn == 4:
        inv_prior, inv_src = inv[1], {"source": sid, "row": rows["inv"]}
        inv_prior_txt = f"the release's prior year-end column"
    else:
        yq = YEAR_AGO_INV[qt]
        pq, sc = PQ[yq]
        ir, iv = row(pq, "Total inventories")
        inv_prior, inv_src = iv[0] / sc, {"source": TENQ[yq][0], "row": ir}
        inv_prior_txt = f"the {yq} 10-Q"
    raw = dict(sales_m=s[0], sales_prior_m=s[2], sales_prev_q_m=s[1], gross_profit_m=g[0], gross_profit_prior_m=g[2],
               rd_m=rd[0], rd_prior_m=rd[2], sga_m=sg[0], sga_prior_m=sg[2], op_income_m=op[0], op_income_prior_m=op[2],
               inventory_m=inv[0], inventory_prior_m=round(inv_prior, 3))
    gm, gm0 = raw["gross_profit_m"] / raw["sales_m"] * 100, raw["gross_profit_prior_m"] / raw["sales_prior_m"] * 100
    om, om0 = raw["op_income_m"] / raw["sales_m"] * 100, raw["op_income_prior_m"] / raw["sales_prior_m"] * 100
    ox, ox0 = raw["rd_m"] + raw["sga_m"], raw["rd_prior_m"] + raw["sga_prior_m"]
    pr = dict(
        quarter=qt, fy=fy, q=qn, published=SOURCES[sid]["published"], source=sid, release=rday,
        release_time=(f"after the close on {rday}: 8-K accepted {SOURCES[sid]['filed'].replace(', after the close', '')}; "
                      "public before the open of the next trading day"),
        period_end=end, raw=raw, rows=rows, inventory_prior_row=inv_src, extra_sources=[] if qn == 4 else [inv_src["source"]],
        sales_b=s[0] / 1000, sales_pct=r1(pct(s[2], s[0])), seq_pct=r1(pct(s[1], s[0])),
        gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100), op_margin=r2(om), op_margin_bp=r1((om - om0) * 100),
        opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - pct(s[2], s[0])),
        inventory_b=inv[0] / 1000, inventory_pct=r1(pct(inv_prior, inv[0])),
        inventory_gap_pp=r1(pct(inv_prior, inv[0]) - pct(s[2], s[0])),
        eps_q=e[0], eps_q_prior=e[2], diluted_shares_m=sh[0], cash_b=cash[0] / 1000, ltd_b=ltd[0] / 1000,
        debt_note=f"long-term debt and capital lease obligations ${ltd[0]:,.0f}M and their current portion ${cd[0]:,.0f}M",
        sales_note=f"net revenue ${s[0]:,.0f}M vs ${s[2]:,.0f}M a year earlier, ${s[1]:,.0f}M the quarter before",
        inventory_note=f"inventories ${inv[0]:,.0f}M ({end}) vs ${inv_prior:,.0f}M a year earlier ({inv_prior_txt})",
        eps_note=f"{eps_basis} ${e[0]:.2f} vs ${e[2]:.2f}".replace("$-", "$(-").replace("$(-", "$-"),
        shares_note=f"shares used in the per-share calculation {sh[0]:,.0f}M",
        next_print=nxt, cash_return_text=None, note=NOTES[qt],
    )
    pr["eps_note"] = f"{eps_basis} " + " vs ".join(f"${x:.2f}" if x >= 0 else f"$({-x:.2f})" for x in (e[0], e[2]))
    if qn == 4:
        pt_label = "Income (loss) before income taxes" if fy == 2007 else "Income (loss) from continuing operations before income taxes"
        rows["pt"], pt = stmt_rows(p, pt_label)
        rows["tax"], tx = stmt_rows(p, "Provision (benefit) for income taxes")
        fy_eps = e[3]
        fy_rev, fy_rev0 = s[3], s[4]
        pr["fy_actual"] = dict(
            fy=fy, fy_label=f"FY{fy % 100:02d}", eps_normalized=None,
            revenue_usd_b=round(fy_rev / 1000, 3), diluted_shares_m=sh[3],
            excluded_note=(f"a loss: {('$(%.2f)' % -fy_eps)} a diluted share{' from continuing operations' if fy == 2008 else ''} "
                           f"({qt} release), no figure excluding only one-offs (the release's non-GAAP figures also remove "
                           "recurring amortization of acquired intangibles), excluded as the latest year and then a gap"),
            normalization_note=f"FY{fy % 100:02d} from the {qt} release: a loss, excluded (no figure excluding only one-offs)",
            op_margin=r2(op[3] / fy_rev * 100),
            op_margin_note=f"FY{fy % 100:02d} operating income (loss) ${op[3]:,.0f}M / net revenue ${fy_rev:,.0f}M ({qt} release)",
            pretax_margin=r2(pt[3] / fy_rev * 100),
            pretax_margin_note=f"FY{fy % 100:02d} income (loss){' from continuing operations' if fy == 2008 else ''} before income taxes ${pt[3]:,.0f}M / net revenue ${fy_rev:,.0f}M ({qt} release)",
            gross_margin=r2(g[3] / fy_rev * 100), sales_growth=r1(pct(fy_rev0, fy_rev)),
            tax_rate=round(tx[3] / pt[3], 4),
            tax_note=f"FY{fy % 100:02d} income tax provision ${tx[3]:,.0f}M / pre-tax ${pt[3]:,.0f}M (a provision on a loss)",
        )
    PRINTS.append(pr)

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# GUIDES: the next quarter's revenue (the NVDA level rule: a dollar level, read against the year-ago quarter from its own release)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
P_Q107 = source("AMD19", "0001193125-07-085240", "eightk", "EX-99.1*.rows.txt", "AMD Q1 2007 earnings release (8-K exhibit 99.1)",
                "Q1 2007 net revenue, the year-ago quarter of the Q1 2008 revenue estimate")
q107_row, q107 = stmt_rows(P_Q107, "Net revenue")
P_UPD1 = source("AMD23", "0001193125-08-076332", "eightk", "EX-99.1*.rows.txt", "AMD 8-K of 2008-04-07: 'AMD Updates First Quarter Outlook'",
                "the Q1 2008 revenue estimate for the quarter just ended (read as its guide, the TMO rule)")
P_UPD2 = source("AMD27", "0001193125-08-247635", "eightk", "EX-99.1*.rows.txt", "AMD 8-K of 2008-12-04: 'AMD Updates Fourth Quarter Outlook'",
                "the updated Q4 2008 revenue outlook")
q407 = next(x for x in PRINTS if x["quarter"] == "Q4 2007")


def level_guide(**g):
    lv = g["level_m"]
    g["yoy_pct"] = [r1(pct(g["prior_sales_m"], x)) for x in lv]
    return g


OUTLOOK = {  # the releases' Current Outlook sentences (words: display only)
    "Q2 2007": ("Q3 2007", "In the seasonally up third quarter, AMD expects revenue to increase in line with seasonality."),
    "Q3 2007": ("Q4 2007", "In the seasonally up fourth quarter, AMD expects revenue to increase in line with seasonality."),
    "Q4 2007": ("Q1 2008", "In the seasonally down first quarter, AMD expects revenue to decrease in line with seasonality."),
    "Q1 2008": ("Q2 2008", "In the seasonally down second quarter, AMD expects revenue to decrease in line with seasonality."),
    "Q2 2008": ("Q3 2008", "In the seasonally up third quarter, AMD expects revenue to increase in line with seasonality."),
    "Q4 2008": ("Q1 2009", "In light of the current macroeconomic conditions, very limited visibility and continued corrections in the supply chain, AMD expects first quarter 2009 revenue to decrease from the fourth quarter 2008."),
    "Q1 2009": ("Q2 2009", "Considering current macroeconomic conditions, limited visibility and historical seasonal patterns, AMD expects its Product Company revenue to be down for the second quarter of 2009."),
    "Q2 2009": ("Q3 2009", "Considering current macroeconomic conditions, limited visibility and historical seasonal patterns, AMD expects its Product Company revenue to be up slightly for the third quarter of 2009."),
    "Q3 2009": ("Q4 2009", "AMD expects its Product Company revenue to be up modestly for the fourth quarter of 2009."),
}
GUIDES = []
for qt, (nq, w) in OUTLOOK.items():
    pr = next(x for x in PRINTS if x["quarter"] == qt)
    GUIDES.append(dict(fy=int(nq[-4:]), published=pr["published"], source=pr["source"], doc=f"{qt} release", quarter=nq,
                       words=quote(PREL[qt], w)))
# the 8-K of 2008-04-07: an estimate for the quarter just ended, read as its guide (the TMO rule)
w1 = quote(P_UPD1, "AMD (NYSE: AMD) today announced that it expects revenue for the first quarter ended March 29, 2008 to be "
                   "approximately $1.5 billion, a 22 percent increase compared to the first quarter of 2007, and down 15 percent "
                   "compared to the fourth quarter of 2007.")
GUIDES.append(level_guide(fy=2008, published=SOURCES["AMD23"]["published"], source="AMD23", doc="8-K of 2008-04-07", quarter="Q1 2008",
                          level_stated=True, level_m=[1500.0, 1500.0], prior_label="Q1 2007", prior_sales_m=q107[0],
                          prior_source="AMD19", quote=w1,
                          display=quote(P_UPD1, "AMD had previously anticipated first quarter revenue to decline in line with seasonality."),
                          estimate_after_end=("an estimate for the quarter that ended on March 29, 2008, made before its print: read "
                                              "as that quarter's guide (the TMO rule for an estimate of a quarter just ended)")))
# the Q3 2008 release: 'roughly flat' to Q3 2008's $1.585 billion excluding license revenue (the 'flat is 0' rule)
w2 = quote(PREL["Q3 2008"], "Third quarter 2008 revenue was $1.585 billion, not including process technology license revenue. In light "
                            "of the current macroeconomic conditions, AMD expects fourth quarter 2008 revenue from continuing operations "
                            "to be roughly flat to that number.")
GUIDES.append(level_guide(fy=2008, published=SOURCES["AMD26"]["published"], source="AMD26", doc="Q3 2008 release", quarter="Q4 2008",
                          seq_pct=[0.0, 0.0], base_quarter="Q3 2008 revenue not including process technology license revenue",
                          base_sales_m=1585.0, level_m=[1585.0, 1585.0], prior_label="Q4 2007", prior_sales_m=q407["raw"]["sales_m"],
                          prior_source="AMD22", quote=w2,
                          display=("'roughly flat' read as 0% on the stated base (the SPGI and MMM 'flat is 0' rule); the year-ago "
                                   "quarter as its own release published it, with the businesses later discontinued (the NVDA level rule)")))
w3 = quote(P_UPD2, "AMD (NYSE: AMD) today announced that it expects revenue from continuing operations for the fourth quarter ended "
                   "December 27, 2008 to be approximately 25 percent lower than third quarter 2008 revenue of $1.585 billion, not "
                   "including process technology license revenue.")
GUIDES.append(level_guide(fy=2008, published=SOURCES["AMD27"]["published"], source="AMD27", doc="8-K of 2008-12-04", quarter="Q4 2008",
                          seq_pct=[-25.0, -25.0], base_quarter="Q3 2008 revenue not including process technology license revenue",
                          base_sales_m=1585.0, level_m=[1188.75, 1188.75], prior_label="Q4 2007", prior_sales_m=q407["raw"]["sales_m"],
                          prior_source="AMD22", quote=w3,
                          display=quote(P_UPD2, "The decrease is due to weaker than expected demand across all geographies and businesses, particularly in the consumer market.")))
GUIDES.sort(key=lambda g: (g["published"], g["source"]))

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# HISTORY VINTAGES: the FY2006 10-K, the FY2007 10-K, the 8-K of 2009-01-09 recasting it, the FY2008 10-K
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
P07 = source("AMD32", "0001193125-08-038588", "tenk", "10-K__d10k.rows.txt", "AMD FY2007 10-K",
             "the FY2007 history vintage (EPS, net revenue, diluted shares, margins, segments, cash flow, Items 1A and 5)")
P8K = source("AMD33", "0001193125-09-003760", "eightk", "EX-99.1*.rows.txt",
             "AMD 8-K of 2009-01-09 (exhibit 99.1): the FY2007 10-K's Items 7 and 8 recast for discontinued operations",
             "the FY2007 history vintage as recast: 2005-2007 from continuing operations (the Digital Television and Handheld businesses)")
P8K_MAIN = path("eightk", "0001193125-09-003760", "8-K__d8k.rows.txt")
P08 = source("AMD34", "0001193125-09-036235", "tenk", "10-K__d10k.rows.txt", "AMD FY2008 10-K",
             "the FY2008 history vintage (EPS, net revenue, diluted shares, margins, segments, cash flow, Items 1A and 5)")
P06 = P10K[2006]

FY03_NOTE = ("a loss: $(0.79) a diluted share (FY2006 10-K), no figure excluding only one-offs; an excluded year that is not the "
             "latest takes the years before it (the PFE 2003, CMCSA 2003 and MU FY2003 rule), so the history and the P/E window start "
             "with FY2004 (FY2003 ended on December 28, 2003: the window starts 2003-12-29); FY1998, FY1999, FY2001 and FY2002 were losses "
             "too, and FY2000's $2.95 before the extraordinary item (FY2004 10-K) is before the cut")
DIV_Q = "We have never paid any cash dividends on our common stock and have no present plans to do so."
CYC = "The semiconductor industry is highly cyclical and has experienced severe downturns that materially adversely affected, and may in the future materially adversely affect, our business."
INTEL = "Intel Corporation’s dominance of the microprocessor market and its aggressive business practices may limit our ability to compete effectively."
NYSE = "Since 1979 our common stock has been listed on the New York Stock Exchange under the symbol “AMD.”"


def why(p, first):
    return (f"'{quote(p, first)}' '{quote(p, INTEL)}' '{quote(p, CYC)}' The 10-K calls the semiconductor industry cyclical, not "
            "AMD's own business (the AVGO and MU reading: DURABLE, label only); no disruption theme in taxonomy_eras.json is live for "
            "a microprocessor and graphics maker on this date (OFFSHORE is scoped to IT services)")


def fy_ends(ys):
    out = {}
    for y in ys:
        d = dt.date(y, 12, 31)
        wd = 6 if y <= 2006 else 5        # the last Sunday in December to 2006, the last Saturday from 2007
        out[str(y)] = (d - dt.timedelta((d.weekday() - wd) % 7)).isoformat()
    return out


def eps_txt(v):
    return f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"


VINTAGES = []

# ── V1: FY2006 10-K (2007-03-01) ──
r_eps, e = row(P06, "Diluted—income (loss)", start="Five Years Ended")
r_rev, rv = row(P06, "Net Revenue", start="Five Years Ended")
r_sh, sh = row(P06, "Diluted", start="Five Years Ended", after="Shares used in per share calculation")
r_op, op = row(P06, "Operating income (loss)", start="Five Years Ended")
r_pt, pt = row(P06, "Income (loss) before income taxes", start="Five Years Ended")
r_gm, gmv = row(P06, "Gross margin", start="Five Years Ended")
r_tx, tx = row(P06, "Provision (benefit) for income taxes", 1)
r_cfo, cfo = row(P06, "Net cash provided by operating activities")
r_cap, cap = row(P06, "Purchases of property, plant and equipment")
r_cash, cash = row(P06, "Total cash and cash equivalents and marketable securities")
seg = {}
for nm in ("Computation Products", "Embedded Products", "Graphics and Chipsets", "Consumer Electronics"):
    rr, vv = row(P06, "Net revenue", start="The following table is a summary of net revenue and operating income (loss) by segment for 2006",
                 after=nm)
    seg[nm] = (rr, vv)
V1 = dict(
    published=SOURCES["AMD10"]["published"], sources=["AMD10"], fy_label="FY06", kind="DURABLE",
    why=why(P06, "We are a global semiconductor company with facilities around the world. We provide processing solutions for the computing, graphics and consumer electronics markets."),
    eps_normalized={"2004": e[2], "2005": e[1]}, eps_sources={"2004": "AMD10", "2005": "AMD10"},
    eps_excluded={"2006": (f"a loss: {eps_txt(e[0])} a diluted share (FY2006 10-K), with the $416M write-off of ATI in-process research "
                           "and development; no figure excluding only one-offs (the company's non-GAAP figure also removes the "
                           "recurring amortization of acquired intangibles and stock-based compensation: the AVGO, PFE and V rule), "
                           "excluded as the latest year")},
    eps_first_excluded={"2003": FY03_NOTE},
    revenue_usd_b={"2004": rv[2] / 1000, "2005": rv[1] / 1000, "2006": rv[0] / 1000},
    revenue_sources={y: "AMD10" for y in ("2004", "2005", "2006")},
    diluted_shares_m={"2004": sh[2], "2005": sh[1], "2006": sh[0]}, shares_sources={y: "AMD10" for y in ("2004", "2005", "2006")},
    fiscal_year_ends=fy_ends([2004, 2005, 2006]),
    normalization=("GAAP diluted EPS, each year from the latest filing that reports it: FY04 and FY05 FY2006 10-K; AMD published no EPS "
                   "excluding only one-offs for FY2004 or FY2005, whose listed items are small fractions of their income (FY2004: the "
                   "$32M charge on the exchange of its 4.50% notes and the $14M Fab 30 term loan prepayment charge against $91M of net "
                   "income; FY2005: the $110M loss on the dilution of its Spansion interest at Spansion's IPO against $165M)"),
    margin_signal_name="Operating margin change",
    prev_fy_op_margin=r2(op[0] / rv[0] * 100), prev_fy_op_margin_note=f"FY06 operating income (loss) ${op[0]:,.0f}M / net revenue ${rv[0]:,.0f}M (FY2006 10-K)",
    prev_fy_pretax_margin=r2(pt[0] / rv[0] * 100), prev_fy_pretax_margin_note=f"FY06 income (loss) before income taxes ${pt[0]:,.0f}M / net revenue ${rv[0]:,.0f}M (FY2006 10-K)",
    prev_fy_gross_margin=r2(gmv[0] / rv[0] * 100), prev_fy_sales_growth=r1(pct(rv[1], rv[0])),
    tax_rate=round(tx[0] / pt[0], 4), tax_note=f"FY06 income tax provision ${tx[0]:,.0f}M / pre-tax ${pt[0]:,.0f}M (FY2006 10-K; a provision on a loss)",
    fcf_b=(cfo[0] + cap[0]) / 1000, fcf_label="FY06",
    fcf_note=f"net cash provided by operating activities ${cfo[0]:,.0f}M less purchases of property, plant and equipment ${-cap[0]:,.0f}M",
    cash_b=cash[0] / 1000, dividend_annual=0.0,
    dividend_note=f"none: '{quote(P06, DIV_Q)}' (FY2006 10-K)",
    cash_return_text=f"no dividend ('{DIV_Q}', FY2006 10-K) and no repurchase program",
    business_line="x86 microprocessors (Computation Products, Embedded Products), and from the October 2006 ATI acquisition graphics and chipsets and consumer electronics products",
    groups=[["Computation Products", seg["Computation Products"][1][0] / 1000, r1(pct(seg["Computation Products"][1][1], seg["Computation Products"][1][0]))],
            ["Embedded Products", seg["Embedded Products"][1][0] / 1000, r1(pct(seg["Embedded Products"][1][1], seg["Embedded Products"][1][0]))],
            ["Graphics and Chipsets", seg["Graphics and Chipsets"][1][0] / 1000, None],
            ["Consumer Electronics", seg["Consumer Electronics"][1][0] / 1000, None]],
    groups_basis="FY06 segment net revenue (FY2006 10-K; the ATI segments from October 25, 2006)",
    company="Advanced Micro Devices, Inc.", exchange="NYSE", exchange_quote=quote(P06, NYSE), pe_window_start="2003-12-29",
    rows=dict(eps=r_eps, sales=r_rev, shares=r_sh, oi=r_op, pt=r_pt, gm=r_gm, tax=r_tx, cfo=r_cfo, capex=r_cap, cash=r_cash,
              segments=[seg[k][0] for k in seg]),
)
VINTAGES.append(V1)

# ── V2: FY2007 10-K (2008-02-26) ──
r_eps, e = row(P07, "Diluted—income (loss)", start="Five Years Ended")
r_rev, rv = row(P07, "Net revenue", start="Five Years Ended")
r_sh, sh = row(P07, "Diluted", start="Five Years Ended", after="Shares used in per share calculation")
r_op, op = row(P07, "Operating income (loss)", start="Five Years Ended")
r_gm, gmv = row(P07, "Gross margin", start="Five Years Ended")
r_pt, pt = row(P07, "Income (loss) before income taxes")
r_tx, tx = row(P07, "Provision (benefit) for income taxes", start="Consolidated Statements of Operations")
r_cfo, cfo = row(P07, "Net cash provided by (used in) operating activities")
r_cap, cap = row(P07, "Purchases of property, plant and equipment")
r_cash, cash = row(P07, "Total cash and cash equivalents and marketable securities")
seg = {}
for nm in ("Computing Solutions", "Graphics", "Consumer Electronics"):
    seg[nm] = row(P07, "Net revenue", start="The following is a summary of our net revenue and operating income (loss) by segment for 2007", after=nm)
V2 = dict(V1)
V2.update(
    published=SOURCES["AMD32"]["published"], sources=["AMD32"], fy_label="FY07",
    why=why(P07, "We are a global semiconductor company with facilities around the world. Within the global semiconductor industry, we offer primarily:"),
    eps_normalized={"2004": e[3], "2005": e[2]}, eps_sources={"2004": "AMD32", "2005": "AMD32"},
    eps_excluded={"2006": f"a loss: {eps_txt(e[1])} a diluted share (FY2007 10-K), excluded as the latest year in the FY2006 vintage and then a gap",
                  "2007": (f"a loss: {eps_txt(e[0])} a diluted share (FY2007 10-K), with $1,608M of ATI goodwill and intangible impairment; "
                           "no figure excluding only one-offs (the non-GAAP figure also removes the recurring amortization of acquired "
                           "intangibles), excluded as the latest year")},
    revenue_usd_b={"2004": rv[3] / 1000, "2005": rv[2] / 1000, "2006": rv[1] / 1000, "2007": rv[0] / 1000},
    revenue_sources={y: "AMD32" for y in ("2004", "2005", "2006", "2007")},
    diluted_shares_m={"2004": sh[3], "2005": sh[2], "2006": sh[1], "2007": sh[0]},
    shares_sources={y: "AMD32" for y in ("2004", "2005", "2006", "2007")},
    fiscal_year_ends=fy_ends([2005, 2006, 2007]),
    normalization=("GAAP diluted EPS, each year from the latest filing that reports it: FY04 and FY05 FY2007 10-K; AMD published no EPS "
                   "excluding only one-offs for FY2004 or FY2005, whose listed items are small fractions of their income (FY2004: the "
                   "$32M note exchange and $14M term loan prepayment charges against $91M of net income; FY2005: the $110M Spansion "
                   "dilution loss against $165M)"),
    prev_fy_op_margin=r2(op[0] / rv[0] * 100), prev_fy_op_margin_note=f"FY07 operating income (loss) ${op[0]:,.0f}M / net revenue ${rv[0]:,.0f}M (FY2007 10-K)",
    prev_fy_pretax_margin=r2(pt[0] / rv[0] * 100), prev_fy_pretax_margin_note=f"FY07 income (loss) before income taxes ${pt[0]:,.0f}M / net revenue ${rv[0]:,.0f}M (FY2007 10-K, the income tax note)",
    prev_fy_gross_margin=r2(gmv[0] / rv[0] * 100), prev_fy_sales_growth=r1(pct(rv[1], rv[0])),
    tax_rate=round(tx[0] / pt[0], 4), tax_note=f"FY07 income tax provision ${tx[0]:,.0f}M / pre-tax ${pt[0]:,.0f}M (FY2007 10-K; a provision on a loss)",
    fcf_b=(cfo[0] + cap[0]) / 1000, fcf_label="FY07",
    fcf_note=f"net cash provided by (used in) operating activities ${cfo[0]:,.0f}M less purchases of property, plant and equipment ${-cap[0]:,.0f}M",
    cash_b=cash[0] / 1000,
    dividend_note=f"none: '{quote(P07, DIV_Q)}' (FY2007 10-K)",
    cash_return_text=f"no dividend ('{DIV_Q}', FY2007 10-K) and no repurchase program",
    business_line="x86 microprocessors and chipsets (Computing Solutions), graphics (Graphics) and consumer electronics products",
    groups=[["Computing Solutions", seg["Computing Solutions"][1][0] / 1000, r1(pct(seg["Computing Solutions"][1][1], seg["Computing Solutions"][1][0]))],
            ["Graphics", seg["Graphics"][1][0] / 1000, r1(pct(seg["Graphics"][1][1], seg["Graphics"][1][0]))],
            ["Consumer Electronics", seg["Consumer Electronics"][1][0] / 1000, r1(pct(seg["Consumer Electronics"][1][1], seg["Consumer Electronics"][1][0]))]],
    groups_basis="FY07 segment net revenue (FY2007 10-K)", exchange_quote=quote(P07, NYSE),
    rows=dict(eps=r_eps, sales=r_rev, shares=r_sh, oi=r_op, pt=r_pt, gm=r_gm, tax=r_tx, cfo=r_cfo, capex=r_cap, cash=r_cash,
              segments=[seg[k][0] for k in seg]),
)
VINTAGES.append(V2)

# ── V3: the 8-K of 2009-01-09 recasting the FY2007 10-K's Items 7 and 8 (the MSFT recast rule: a vintage of its own) ──
r_eps, e = row(P8K, "Diluted", start="Consolidated Statements of Operations", after="Income (loss) from continuing operations per common share:")
r_rev, rv = row(P8K, "Total net revenue", start="Consolidated Statements of Operations")
r_sh, sh = row(P8K, "Diluted", start="Consolidated Statements of Operations", after="Shares used in per share calculation:")
r_op, op = row(P8K, "Operating income (loss)", start="Consolidated Statements of Operations")
r_gm, gmv = row(P8K, "Gross margin", start="Consolidated Statements of Operations")
r_pt, pt = row(P8K, "Income (loss) from continuing operations, before income taxes", start="Consolidated Statements of Operations")
r_tx, tx = row(P8K, "Provision (benefit) for income taxes", start="Consolidated Statements of Operations")
r_cfo, cfo = row(P8K, "Net cash provided by (used in) operating activities")
r_cap, cap = row(P8K, "Purchases of property, plant and equipment")
r_cash, cash = row(P8K, "Total cash and cash equivalents and marketable securities")
seg = {}
for nm in ("Computing Solutions", "Graphics"):
    seg[nm] = row(P8K, "Net revenue", start="The following is a summary of our net revenue and operating income (loss), by segment, from continuing operations, for 2007", after=nm)
purpose = quote(P8K_MAIN, "The Company is filing this Current Report on Form 8-K to update Items 7 (“Management’s Discussion and Analysis of "
                          "Financial Condition and Results of Operations”) and 8 (“Financial Statements and Supplementary Data”) of the "
                          "Company’s Annual Report on Form 10-K for the fiscal year ended December 29, 2007 to reflect the reclassification "
                          "of the assets and liabilities related to its Digital Television and Handheld businesses as discontinued "
                          "operations for the fiscal years ended December 29, 2007 and December 31, 2006 in accordance with the provisions "
                          "of Financial Accounting Standards Board Statement No. 144, Accounting for the Impairment or Disposal of "
                          "Long-lived Assets.")
V3 = dict(V2)
V3.update(
    published=SOURCES["AMD33"]["published"], sources=["AMD32", "AMD33"], fy_label="FY07",
    eps_normalized={"2004": V2["eps_normalized"]["2004"], "2005": e[2]}, eps_sources={"2004": "AMD32", "2005": "AMD33"},
    eps_excluded={"2006": f"a loss: {eps_txt(e[1])} a diluted share from continuing operations (8-K of 2009-01-09), a gap",
                  "2007": f"a loss: {eps_txt(e[0])} a diluted share from continuing operations (8-K of 2009-01-09), a gap"},
    revenue_usd_b={"2004": V2["revenue_usd_b"]["2004"], "2005": rv[2] / 1000, "2006": rv[1] / 1000, "2007": rv[0] / 1000},
    revenue_sources={"2004": "AMD32", "2005": "AMD33", "2006": "AMD33", "2007": "AMD33"},
    diluted_shares_m={"2004": V2["diluted_shares_m"]["2004"], "2005": sh[2], "2006": sh[1], "2007": sh[0]},
    shares_sources={"2004": "AMD32", "2005": "AMD33", "2006": "AMD33", "2007": "AMD33"},
    normalization=("GAAP diluted EPS from continuing operations, each year from the latest filing that reports it: FY04 FY2007 10-K, "
                   "FY05 the 8-K of 2009-01-09, which recasts 2005-2007 for the Digital Television and Handheld businesses "
                   f"('{purpose}'); listed items of FY2004 and FY2005 small fractions of their income, as before"),
    prev_fy_op_margin=r2(op[0] / rv[0] * 100), prev_fy_op_margin_note=f"FY07 operating income (loss) ${op[0]:,.0f}M / net revenue ${rv[0]:,.0f}M (8-K of 2009-01-09, continuing operations)",
    prev_fy_pretax_margin=r2(pt[0] / rv[0] * 100), prev_fy_pretax_margin_note=f"FY07 income (loss) from continuing operations before income taxes ${pt[0]:,.0f}M / net revenue ${rv[0]:,.0f}M (8-K of 2009-01-09)",
    prev_fy_gross_margin=r2(gmv[0] / rv[0] * 100), prev_fy_sales_growth=r1(pct(rv[1], rv[0])),
    tax_rate=round(tx[0] / pt[0], 4), tax_note=f"FY07 income tax provision ${tx[0]:,.0f}M / pre-tax ${pt[0]:,.0f}M (8-K of 2009-01-09; a provision on a loss)",
    fcf_b=(cfo[0] + cap[0]) / 1000,
    fcf_note=f"net cash provided by (used in) operating activities ${cfo[0]:,.0f}M less purchases of property, plant and equipment ${-cap[0]:,.0f}M (8-K of 2009-01-09)",
    cash_b=cash[0] / 1000,
    business_line="x86 microprocessors and chipsets (Computing Solutions) and graphics (Graphics); the Digital Television and Handheld businesses in discontinued operations",
    groups=[["Computing Solutions", seg["Computing Solutions"][1][0] / 1000, r1(pct(seg["Computing Solutions"][1][1], seg["Computing Solutions"][1][0]))],
            ["Graphics", seg["Graphics"][1][0] / 1000, r1(pct(seg["Graphics"][1][1], seg["Graphics"][1][0]))]],
    groups_basis="FY07 segment net revenue from continuing operations (8-K of 2009-01-09)",
    rows=dict(eps=r_eps, sales=r_rev, shares=r_sh, oi=r_op, pt=r_pt, gm=r_gm, tax=r_tx, cfo=r_cfo, capex=r_cap, cash=r_cash,
              segments=[seg[k][0] for k in seg], purpose=purpose),
)
VINTAGES.append(V3)

# ── V4: FY2008 10-K (after the close of 2009-02-24, dated 2009-02-25) ──
r_eps, e = row(P08, "Continuing operations", 1, start="Five Years Ended")
r_rev, rv = row(P08, "Net revenue", start="Five Years Ended")
r_sh, sh = row(P08, "Diluted", start="Five Years Ended", after="Shares used in per share calculation")
r_op, op = row(P08, "Operating income (loss)", start="Five Years Ended")
r_gm, gmv = row(P08, "Gross margin", start="Five Years Ended")
r_pt, pt = row(P08, "Income (loss) before income taxes")
r_tx, tx = row(P08, "Provision (benefit) for income taxes", start="Consolidated Statements of Operations")
r_cfo, cfo = row(P08, "Net cash provided by (used in) operating activities")
r_cap, cap = row(P08, "Purchases of property, plant and equipment")
r_cash, cash = row(P08, "Total cash and cash equivalents and marketable securities")
seg = {}
for nm in ("Computing Solutions", "Graphics", "All Other"):
    seg[nm] = row(P08, "Net revenue", start="The following is a summary of our net revenue and operating income (loss), by segment, from continuing operations, for 2008", after=nm)
V4 = dict(V3)
V4.update(
    published=SOURCES["AMD34"]["published"], sources=["AMD34"], fy_label="FY08",
    why=why(P08, "We are a global semiconductor company with facilities around the world. Within the global semiconductor industry, we offer primarily:"),
    eps_normalized={"2004": e[4], "2005": e[3]}, eps_sources={"2004": "AMD34", "2005": "AMD34"},
    eps_excluded={"2006": f"a loss: {eps_txt(e[2])} a diluted share from continuing operations (FY2008 10-K), a gap",
                  "2007": f"a loss: {eps_txt(e[1])} a diluted share from continuing operations (FY2008 10-K), a gap",
                  "2008": (f"a loss: {eps_txt(e[0])} a diluted share from continuing operations (FY2008 10-K), with $1,089M of ATI goodwill "
                           "and intangible impairment; no figure excluding only one-offs, excluded as the latest year")},
    revenue_usd_b={"2004": rv[4] / 1000, "2005": rv[3] / 1000, "2006": rv[2] / 1000, "2007": rv[1] / 1000, "2008": rv[0] / 1000},
    revenue_sources={y: "AMD34" for y in ("2004", "2005", "2006", "2007", "2008")},
    diluted_shares_m={"2004": sh[4], "2005": sh[3], "2006": sh[2], "2007": sh[1], "2008": sh[0]},
    shares_sources={y: "AMD34" for y in ("2004", "2005", "2006", "2007", "2008")},
    fiscal_year_ends=fy_ends([2006, 2007, 2008]),
    normalization=("GAAP diluted EPS from continuing operations, each year from the latest filing that reports it: FY04 and FY05 FY2008 "
                   "10-K, whose five-year data print FY2005's diluted EPS as $0.37 (the FY2006 10-K, the FY2007 10-K and the 8-K of "
                   "2009-01-09 printed $0.40; the FY2008 10-K gives no reason; used as published); the Handheld business back in continuing "
                   "operations; listed items of FY2004 and FY2005 small fractions of their income, as before"),
    prev_fy_op_margin=r2(op[0] / rv[0] * 100), prev_fy_op_margin_note=f"FY08 operating income (loss) ${op[0]:,.0f}M / net revenue ${rv[0]:,.0f}M (FY2008 10-K)",
    prev_fy_pretax_margin=r2(pt[0] / rv[0] * 100), prev_fy_pretax_margin_note=f"FY08 income (loss) from continuing operations before income taxes ${pt[0]:,.0f}M / net revenue ${rv[0]:,.0f}M (FY2008 10-K, the income tax note)",
    prev_fy_gross_margin=r2(gmv[0] / rv[0] * 100), prev_fy_sales_growth=r1(pct(rv[1], rv[0])),
    tax_rate=round(tx[0] / pt[0], 4), tax_note=f"FY08 income tax provision ${tx[0]:,.0f}M / pre-tax ${pt[0]:,.0f}M (FY2008 10-K; a provision on a loss)",
    fcf_b=(cfo[0] + cap[0]) / 1000, fcf_label="FY08",
    fcf_note=f"net cash provided by (used in) operating activities ${cfo[0]:,.0f}M less purchases of property, plant and equipment ${-cap[0]:,.0f}M",
    cash_b=cash[0] / 1000,
    dividend_note=f"none: '{quote(P08, DIV_Q)}' (FY2008 10-K)",
    cash_return_text=f"no dividend ('{DIV_Q}', FY2008 10-K) and no repurchase program",
    business_line="x86 microprocessors and chipsets (Computing Solutions) and graphics (Graphics); manufacturing to be contributed to The Foundry Company",
    groups=[[nm, seg[nm][1][0] / 1000, r1(pct(seg[nm][1][1], seg[nm][1][0]))] for nm in seg],
    groups_basis="FY08 segment net revenue from continuing operations (FY2008 10-K)", exchange_quote=quote(P08, NYSE),
    rows=dict(eps=r_eps, sales=r_rev, shares=r_sh, oi=r_op, pt=r_pt, gm=r_gm, tax=r_tx, cfo=r_cfo, capex=r_cap, cash=r_cash,
              segments=[seg[k][0] for k in seg]),
)
VINTAGES.append(V4)
for v in VINTAGES:
    for k in ("revenue_usd_b",):
        v[k] = {y: round(x, 3) for y, x in v[k].items()}
    v["fcf_b"] = round(v["fcf_b"], 3)
    v["cash_b"] = round(v["cash_b"], 3)
    v["groups"] = [[n, round(b, 3), g] for n, b, g in v["groups"]]
for pr in PRINTS:
    for k in ("sales_b", "inventory_b", "cash_b", "ltd_b"):
        pr[k] = round(pr[k], 3)

FACTS = {
    "_doc": ("AMD (Advanced Micro Devices, Inc., NYSE: AMD, CIK 2488) dated fact sheet for retro method r2, generated by "
             "retro/generators/amd/gen_amd.py from the filings' converted rows (retro/README.md, 'AMD'). Every value cites a source with "
             "its publication date (EDGAR acceptance time; after 16:00 ET the next trading day). Facts only; no outcome."),
    "ticker": "AMD",
    "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][3:]))),
    "history_vintages": VINTAGES,
    "prints": PRINTS,
    "guides": GUIDES,
    "dividends": [],
    "events": [],
    "company_names": [],
    "splits": [],
    "listings": [],
    "rule_t": RT,
    "fiscal_calendar": ("'We use a 52- to 53-week fiscal year ending on the last Sunday in December. ... Commencing in 2007, we will use a "
                        "52- to 53-week fiscal year ending on the last Saturday in December.' (FY2006 10-K)"),
    "price_basis": ("Yahoo's AMD series is adjusted only for the two-for-one split of 2000-08-22, before the P/E window's start "
                    "(2003-12-29), so its close is the price as traded on every date the models read; no dividend"),
}
quote(P06, "We use a 52- to 53-week fiscal year ending on the last Sunday in December.")
quote(P06, "Commencing in 2007, we will use a 52- to 53-week fiscal year ending on the last Saturday in December.")

out = json.dumps(FACTS, indent=1, ensure_ascii=False) + "\n"
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        assert fh.read() == out, "the generated fact sheet differs from the committed one"
    print("AMD.json: identical")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {OUT}: {len(SOURCES)} sources, {len(VINTAGES)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides")
with open(os.path.join(D, "checklist.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in CHECKLIST.values())} strings in {len(CHECKLIST)} files")
for k in RT:
    print(k, RT[k]["thresholds"], list(RT[k]["values"].values()))
