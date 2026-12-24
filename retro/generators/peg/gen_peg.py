#!/usr/bin/env python3
"""Generate retro/facts/PEG.json (2008-2009) from Public Service Enterprise Group's own filings (edgar.py's converted documents).

Public Service Enterprise Group Incorporated (NYSE: PEG, CIK 788784) files a combined 10-K and 10-Q with its subsidiary registrants
(PSE&G, PSEG Power LLC, PSEG Energy Holdings L.L.C.); only PSEG's consolidated figures and per-share data are read (each statement is
asserted to sit directly under the "PUBLIC SERVICE ENTERPRISE GROUP INCORPORATED" heading, the first of the combined filing's sets).
Every raw figure is read from its own filing: in the HTML filings from its labelled row (the row text is kept in the fact and written to
the verbatim checklist); in the plain-text filings (the FY1998-FY2001 10-Ks, the Q4 2003 release, and the FY2002 10-K's statement of
operations, which its conversion leaves on one line) it is typed once with the snippet of the filing that holds it, and the script
asserts the snippet is there (whitespace, table rules, '|', '$' and dot leaders flattened on both sides) and that the typed figures are
consecutive numbers in it. Every rate, margin, change and rule-T value is computed, never typed; every quoted sentence is asserted
present in its own filing word for word and written to the verbatim checklist (retro/tools/verbatim.py). Only filings accepted on or
before 2009-12-31 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 788784 <dir>
    python3 retro/tools/edgar.py fetch 788784 <dir> --from 1998-01-01 --to 2006-03-01 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 788784 <dir> --from 2006-10-01 --to 2010-02-26 --forms 8-K 10-Q 10-K 8-K/A
    python3 retro/tools/edgar.py fetch 788784 <dir> --acc 0000950117-04-000500 0000950117-05-000460 0000950117-06-000460

    python3 -I retro/generators/peg/gen_peg.py --filings <dir> [--out retro/facts/PEG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_peg.json

Later ranges append to the sheet: keep every source id and fact of this script as it is and add new ones after them (the WMB, OKE,
EIX, ETR and AEP pattern), so that each earlier model rebuilds byte for byte.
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
_ap.add_argument("--filings", required=True)
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 788784
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("PEG")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
HEAD = "PUBLIC SERVICE ENTERPRISE GROUP INCORPORATED"


def path(acc, pat):
    hits = [h for h in glob.glob(os.path.join(SP, "*", acc, pat)) if not h.endswith(".htm")]
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


TEXT = {}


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
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


def S(p, snippet, *toks):
    """The snippet is in the filing p (flattened), and the typed figures are consecutive numbers in it; returns them."""
    f = flat(snippet)
    assert f in text(p)[1], (os.path.basename(p), snippet[:140])
    words = f.split()
    n = len(toks)
    assert any(words[i:i + n] == list(toks) for i in range(len(words) - n + 1)), (snippet[:100], toks)
    CHECK.setdefault(p, []).append(snippet)
    return [num(t) for t in toks]


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?%?$|^[—–-]$")
NOTE = re.compile(r"^(\([A-Za-z]\))+$")


def cells_of(line):
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    line = re.sub(r"\$ \| ", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0, stop=None):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers (footnote markers like '(A)' dropped); returns (numbers, the
    row's text, its line index). The row goes to the checklist."""
    lines = text(p)[2]
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, stop if stop is not None else len(lines)):
        cells = cells_of(lines[k])
        rest = [c for c in cells[1:] if c and not NOTE.match(c)]
        if re.fullmatch(label, cells[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c) for c in rest]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after))


def peg_anchor(p, heading):
    """The line index of the first `heading` directly under PSEG's own heading (the combined filing's first set)."""
    lines = text(p)[2]
    for k in range(1, len(lines)):
        if re.search(heading, lines[k]) and lines[k - 1].strip() == HEAD:
            return k
    raise AssertionError((os.path.basename(p), heading))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    a time of exactly 00:00 ET (EDGAR gives the date only) counts as before the open."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert day <= CUT
    return day, when


SOURCES = {}


def src(sid, acc, title, supports, date_only=False):
    day, when = pub(acc)
    if date_only:                      # before 2003 EDGAR records the filing date only
        day, when = ROWS[acc][0], f"filed {ROWS[acc][0]} (EDGAR gives the filing date only)"
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
bp = lambda x0, r0, x1, r1: round((x1 / r1 - x0 / r0) * 10000 + 0.0, 1)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)

# ── sources: the 10-Ks ────────────────────────────────────────────────────────────────────────────────────────────────────────────
K = {"F1998": "0000950110-99-000213", "F1999": "0000950110-00-000138", "F2000": "0000950110-01-000215",
     "F2001": "0000950136-02-000584", "F2002": "0001206774-03-000082", "F2003": "0000950117-04-000775",
     "F2004": "0000950117-05-000790", "F2005": "0000950117-06-000927", "F2006": "0000930413-07-001699",
     "F2007": "0000930413-08-001260", "F2008": "0000930413-09-001045"}
SUP = {"F1998": "rule T: the 1997 operating margin change (statements of income 1996-1998)",
       "F1999": "rule T: the 1998 operating margin change (statements of income 1997-1999); 1997's diluted shares",
       "F2000": "rule T: 1997 revenue (selected data 1996-2000) and the 1999 operating margin change (statements 1998-2000); 1998's shares",
       "F2001": "rule T: 1998 revenue (selected data 1997-2001) and the 2000 operating margin change; 1997's EPS and revenue, 1999's "
                "shares (the latest filing reporting each)",
       "F2002": "rule T: 1999 revenue and the 2001 operating margin change; 1998's EPS and revenue, 2000's shares",
       "F2003": "rule T: 2000 revenue and the 2002 operating margin change; 1999's EPS and revenue, 2001's shares",
       "F2004": "rule T: 2001 revenue and the 2003 operating margin change; 2000's EPS and revenue, 2002's shares",
       "F2005": "rule T: 2002 revenue and the 2004 operating margin change; 2001's EPS and revenue, 2003's shares",
       "F2006": "history vintage FY2006; rule T: 2003-2006 revenue and the 2005-2006 operating margin changes; 2002's EPS; the 'why'",
       "F2007": "history vintage FY2007; the 'why'",
       "F2008": "history vintage FY2008; the 'why'"}
SID = {}
for i, (k, acc) in enumerate(K.items(), start=1):
    SID[k] = src(f"PG{i}", acc, f"Public Service Enterprise Group FY{k[1:]} 10-K", SUP[k], date_only=k <= "F2001")
REL_OLD = {"R2003": ("PG12", "0000950117-04-000500", "EX-99__ex99.txt", "Q4 2003"),
           "R2004": ("PG13", "0000950117-05-000460", "EX-99__ex-99.rows.txt", "Q4 2004"),
           "R2005": ("PG14", "0000950117-06-000460", "EX-99__ex99.rows.txt", "Q4 2005"),
           "R2006": ("PG15", "0000930413-07-000854", "EX-99__c46482_ex99.rows.txt", "Q4 2006")}
RSUP = {"R2003": "PSE&G's and PSEG Power's income from ongoing operations 2002-2003 (rule T)",
        "R2004": "the company's EPS for 2003 (income from continuing operations, no item excluded); PSE&G's and PSEG Power's earnings "
                 "2003-2004 (rule T)",
        "R2005": "the company's operating EPS for 2004; PSE&G's and PSEG Power's operating earnings 2004-2005 (rule T)",
        "R2006": "the company's operating EPS for 2005 and 2006; PSE&G's and PSEG Power's operating earnings 2005-2006 (rule T)"}
for k, (sid, acc, f, q) in REL_OLD.items():
    SID[k] = src(sid, acc, f"PSEG {q} and full-year earnings release (8-K exhibit 99)", RSUP[k])
D = {k: path(acc, f) for k, (sid, acc, f, q) in REL_OLD.items()}
D.update({"F1998": path(K["F1998"], "10-K405__1"), "F1999": path(K["F1999"], "10-K405__1"),
          "F2000": path(K["F2000"], "10-K405__0001.txt"), "F2001": path(K["F2001"], "10-K__file001.txt"),
          "F2002": path(K["F2002"], "10-K__d1200010k.rows.txt"), "F2003": path(K["F2003"], "10-K__a37089.rows.txt"),
          "F2004": path(K["F2004"], "10-K__a39290.rows.txt"), "F2005": path(K["F2005"], "10-K__a41410.rows.txt"),
          "F2006": path(K["F2006"], "10-K__c46564_10k.rows.txt"), "F2007": path(K["F2007"], "10-K__c52299_10k.rows.txt"),
          "F2008": path(K["F2008"], "10-K__c56713_10k.rows.txt")})

# ── rule T over 1997-2006 (the decade of the FY2006 10-K, the vintage public on 2008-01-04): each change from the latest filing published
# by then that tabulates both years, as tabulated (seams in, as published: the FY1998 10-K's operating income after income taxes, the
# FY2001 10-K's gross trading revenues, the later restatements for discontinued operations and the PSE&G gross-to-net revenue adjustment) ──
RT = {"power": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "pseg": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "revenue": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "op_margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}},
      "eps": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}}}


def rt_rev(y, f, rev, rows):
    RT["revenue"]["raw"][str(y)] = {"source": SID[f], "revenue_m": rev, "rows": rows}
    RT["revenue"]["values"][str(y)] = pct(*rev)


def rt_opm(y, f, oi, rev, rows):
    RT["op_margin"]["raw"][str(y)] = {"source": SID[f], "oi_m": oi, "revenue_m": rev, "rows": rows}
    RT["op_margin"]["values"][str(y)] = bp(oi[0], rev[0], oi[1], rev[1])


# revenue: the selected data's operating revenues, five years each
_r = S(D["F2000"], "Total Operating Revenues.................... $6,848 $6,458 $6,010 $6,177 $6,106",
       "6,848", "6,458", "6,010", "6,177", "6,106")
rt_rev(1997, "F2000", [_r[4], _r[3]], ["Total Operating Revenues $6,848 $6,458 $6,010 $6,177 $6,106 (selected data: 2000 ... 1996)"])
_r = S(D["F2001"], "Total Operating Revenues.................... $9,815 $9,495 $8,327 $7,864 $6,447",
       "9,815", "9,495", "8,327", "7,864", "6,447")
R2001_SEL = _r
rt_rev(1998, "F2001", [_r[4], _r[3]], ["Total Operating Revenues $9,815 $9,495 $8,327 $7,864 $6,447 (selected data: 2001 ... 1997)"])
_sel = {}
for f, lab in (("F2002", "Total Operating Revenues"), ("F2003", "Operating Revenues"), ("F2004", "Operating Revenues"),
               ("F2005", "Operating Revenues"), ("F2006", r"Operating Revenues\(A\)")):
    k0 = next(k for k, l in enumerate(text(D[f])[2]) if re.match(r"^ITEM 6\. (\| )?SELECTED FINANCIAL DATA", l))
    v, rr, _ = row(D[f], lab, start=k0, n=5)
    _sel[f] = (v, rr)
for y, f in ((1999, "F2002"), (2000, "F2003"), (2001, "F2004"), (2002, "F2005")):
    v, rr = _sel[f]
    rt_rev(y, f, [v[4], v[3]], [rr])
v, rr = _sel["F2006"]
for i, y in enumerate((2006, 2005, 2004, 2003)):
    rt_rev(y, "F2006", [v[i + 1], v[i]], [rr])

# the operating margin: each statement of income's (operations') total operating revenues and operating income, three years each
_o = (S(D["F1998"], "Total Operating Revenues 5,931 6,100 6,041", "5,931", "6,100", "6,041"),
      S(D["F1998"], "OPERATING INCOME 1,186 1,115 1,057", "1,186", "1,115", "1,057"))
rt_opm(1997, "F1998", [_o[1][2], _o[1][1]], [_o[0][2], _o[0][1]],
       ["Total Operating Revenues 5,931 6,100 6,041", "OPERATING INCOME 1,186 1,115 1,057 (1998 1997 1996; after income taxes)"])
_o = (S(D["F1999"], "Total Operating Revenues 6,497 6,010 6,177", "6,497", "6,010", "6,177"),
      S(D["F1999"], "OPERATING INCOME 1,837 1,604 1,451", "1,837", "1,604", "1,451"))
rt_opm(1998, "F1999", [_o[1][2], _o[1][1]], [_o[0][2], _o[0][1]],
       ["Total Operating Revenues 6,497 6,010 6,177", "OPERATING INCOME 1,837 1,604 1,451 (1999 1998 1997)"])
_o = (S(D["F2000"], "Total Operating Revenues .................. 6,848 6,458 6,010", "6,848", "6,458", "6,010"),
      S(D["F2000"], "OPERATING INCOME .................................. 1,889 1,794 1,604", "1,889", "1,794", "1,604"))
rt_opm(1999, "F2000", [_o[1][2], _o[1][1]], [_o[0][2], _o[0][1]],
       ["Total Operating Revenues 6,848 6,458 6,010", "OPERATING INCOME 1,889 1,794 1,604 (2000 1999 1998)"])
_o = (S(D["F2001"], "Total Operating Revenues 9,815 9,495 8,327", "9,815", "9,495", "8,327"),
      S(D["F2001"], "OPERATING INCOME 1,892 1,889 1,863", "1,892", "1,889", "1,863"))
rt_opm(2000, "F2001", [_o[1][2], _o[1][1]], [_o[0][2], _o[0][1]],
       ["Total Operating Revenues 9,815 9,495 8,327", "OPERATING INCOME 1,892 1,889 1,863 (2001 2000 1999)"])
_o = (S(D["F2002"], "OPERATING REVENUES $ 8,390 $ 7,055 $ 6,521", "8,390", "7,055", "6,521"),
      S(D["F2002"], "OPERATING INCOME 1,526 1,916 1,907", "1,526", "1,916", "1,907"))
rt_opm(2001, "F2002", [_o[1][2], _o[1][1]], [_o[0][2], _o[0][1]],
       ["OPERATING REVENUES $ 8,390 $ 7,055 $ 6,521", "OPERATING INCOME 1,526 1,916 1,907 (2002 2001 2000)"])
STMT = {}
for f in ("F2003", "F2004", "F2005", "F2006", "F2007", "F2008"):
    ks = peg_anchor(D[f], r"^CONSOLIDATED STATEMENTS OF OPERATIONS")
    rv, rr, _ = row(D[f], "OPERATING REVENUES", start=ks)
    oi, ro, _ = row(D[f], "OPERATING INCOME", start=ks)
    STMT[f] = (rv, rr, oi, ro, ks)
for y, f, i in ((2002, "F2003", 1), (2003, "F2004", 1), (2004, "F2005", 1), (2005, "F2006", 1), (2006, "F2006", 0)):
    rv, rr, oi, ro, _ = STMT[f]
    rt_opm(y, f, [oi[i + 1], oi[i]], [rv[i + 1], rv[i]], [rr, ro])

# PSEG Power's and PSE&G's earnings ($ millions), each change from the latest Q4 release that reports both years: income from ongoing
# operations (Q4 2003), income from continuing operations (Q4 2004: no item excluded), operating earnings (Q4 2005, Q4 2006); every
# reconciling item of those releases sits below the subsidiaries' lines
_p = S(D["R2003"], "PSEG Power 78 144 474 468", "78", "144", "474", "468")
_g = S(D["R2003"], "PSE&G $ 54 $ 72 $ 243 $ 201", "54", "72", "243", "201")
RT["power"]["raw"]["2003"] = {"source": SID["R2003"], "earnings_m": [_p[3], _p[2]], "rows": ["PSEG Power 78 144 474 468"]}
RT["pseg"]["raw"]["2003"] = {"source": SID["R2003"], "earnings_m": [_g[3], _g[2]], "rows": ["PSE&G $ 54 $ 72 $ 243 $ 201"]}
for y, f, col in ((2004, "R2004", (3, 2)), (2005, "R2005", (3, 2)), (2006, "R2006", (3, 2))):
    pv, rp, _ = row(D[f], "PSEG Power", n=4)
    gv, rg, _ = row(D[f], "PSE&G", n=4)
    RT["power"]["raw"][str(y)] = {"source": SID[f], "earnings_m": [pv[col[0]], pv[col[1]]], "rows": [rp]}
    RT["pseg"]["raw"][str(y)] = {"source": SID[f], "earnings_m": [gv[col[0]], gv[col[1]]], "rows": [rg]}
for k in ("power", "pseg"):
    for y, r_ in RT[k]["raw"].items():
        RT[k]["values"][y] = pct(*r_["earnings_m"])


def rule_t(rt):
    out = {}
    for k, r_ in rt.items():
        v = sorted(r_["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = v[0], v[-1]
        u = r_["unit"]
        rd = lambda x: int(__import__("math").floor(x / u + 0.5) * u)
        r_["thresholds"] = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rd(worst + (worst - med)), rd(worst), rd(med), rd(best))))
        out[k] = r_["thresholds"]
    return out


# ── EPS: GAAP diluted EPS from continuing operations before extraordinary items and cumulative effects for 1997-2002, each year from the
# latest 10-K that reports it; the company's EPS excluding only the items its releases list (operating earnings) from 2003, each year
# from the latest release that prints it (the ACN rule). The 2002 figure stays GAAP: the company's 2002 figure ("income from ongoing
# operations", "excluding losses from Argentine investments") also removes the Argentine businesses' own operating results (the D and
# ETR reading of a measure that leaves out a business's own results), and 2002 passes the AAPL FY2002 test ──
EPS = {}
_e01 = S(D["F2001"], "Before Extraordinary Item................ $3.67 $3.55 $3.29 $2.79 $2.41", "3.67", "3.55", "3.29", "2.79", "2.41")
EPS[1997] = (_e01[4], SID["F2001"], "Before Extraordinary Item $3.67 $3.55 $3.29 $2.79 $2.41 (FY2001 10-K selected data: 2001 ... 1997)")
_e02 = S(D["F2002"], "Effect of a Change in Accounting Principle | 1.99 | 3.73 | 3.61 | 3.35 | 2.84",
         "1.99", "3.73", "3.61", "3.35", "2.84")
EPS[1998] = (_e02[4], SID["F2002"], "Effect of a Change in Accounting Principle | 1.99 | 3.73 | 3.61 | 3.35 | 2.84 (FY2002 10-K selected "
                                    "data, EPS before discontinued operations, extraordinary item and cumulative effect: 2002 ... 1998)")
for y, f, idx in ((1999, "F2003", 4), (2000, "F2004", 4), (2001, "F2005", 4), (2002, "F2006", 4)):
    k0 = next(k for k, l in enumerate(text(D[f])[2]) if re.match(r"^ITEM 6\. (\| )?SELECTED FINANCIAL DATA", l))
    ev, re_, _ = row(D[f], r"Diluted( ?\([AB]\))?", start=k0, after=r"^Income from Continuing Operations:")
    assert len(ev) == 5, (f, ev)
    EPS[y] = (ev[idx], SID[f], re_)
q04 = row(D["R2004"], "Income from Continuing Operations", after=r"^Per Share Results", n=4)
EPS[2003] = (q04[0][3], SID["R2004"], q04[1])
q05 = row(D["R2005"], "Operating Earnings", after=r"^Per Share Results", n=4)
EPS[2004] = (q05[0][3], SID["R2005"], q05[1])
q06 = row(D["R2006"], "Operating Earnings", after=r"^Per Share Results", n=4)
EPS[2005] = (q06[0][3], SID["R2006"], q06[1])
EPS[2006] = (q06[0][2], SID["R2006"], q06[1])
assert [EPS[y][0] for y in range(1997, 2007)] == [2.41, 2.84, 3.15, 3.64, 3.68, 1.94, 3.72, 3.24, 3.77, 3.71], EPS
Q_ARG = quote(D["F2006"], "Income from Continuing Operations for 2002 include after-tax charges of $368 million, or $1.76 per share, related "
              "to losses from Energy Holdings’ Argentine investments.")
_i02 = row(D["F2006"], r"Income from Continuing Operations(\(B\))?", anchor=r"^ITEM 6\. \| SELECTED FINANCIAL DATA", n=5)
assert 368 < _i02[0][4], "2002: the listed Argentine charges stay under the year's income (not distorted)"
Q_ARG03 = S(D["R2003"], "Write-down of Argentine Investments, net of tax -- 5 -- (329)", "(329)")
S(D["R2003"], "Operating Income / (Loss) from Argentina, net of tax -- -- -- (39)", "(39)")
EPS2002_NOTE = (f"2002 at GAAP $1.94: the company's ongoing figure ($3.70, the Q4 2003 release; 'excluding losses from Argentine "
                "investments', the FY2002 10-K) also removes the Argentine businesses' own operating loss ($39 million after tax) beside "
                "the $329 million write-down, so it is not a figure excluding only one-offs (the D and ETR reading); the FY2006 10-K's "
                "$368 million of listed Argentine charges stay under the year's $403 million income from continuing operations, so the "
                "AAPL FY2002 test keeps the year")
for y in range(1998, 2007):
    RT["eps"]["raw"][str(y)] = {"source": EPS[y][1], "eps": [EPS[y - 1][0], EPS[y][0]], "rows": [EPS[y - 1][2], EPS[y][2]]}
    RT["eps"]["values"][str(y)] = pct(EPS[y - 1][0], EPS[y][0])

# history revenue (selected data) and diluted shares (statements), each year from the latest 10-K that reports it
REV = {1997: (R2001_SEL[4], SID["F2001"]), 1998: (_sel["F2002"][0][4], SID["F2002"]), 1999: (_sel["F2003"][0][4], SID["F2003"]),
       2000: (_sel["F2004"][0][4], SID["F2004"]), 2001: (_sel["F2005"][0][4], SID["F2005"])}
for i, y in enumerate(range(2006, 2001, -1)):
    REV[y] = (_sel["F2006"][0][i], SID["F2006"])
SH = {}
_s = S(D["F1999"], "OUTSTANDING (000's) 219,814 230,974 231,986", "219,814", "230,974", "231,986")
SH[1997] = (_s[2] / 1000, SID["F1999"])
_s = S(D["F2000"], "OUTSTANDING (000's) ........................... 215,121 219,814 230,974", "215,121", "219,814", "230,974")
SH[1998] = (_s[2] / 1000, SID["F2000"])
_s = S(D["F2001"], "OUTSTANDING (000's) 208,226 215,121 219,814", "208,226", "215,121", "219,814")
SH[1999] = (_s[2] / 1000, SID["F2001"])
_s = S(D["F2002"], "WEIGHTED AVERAGE COMMON SHARES OUTSTANDING (000s) 208,813 208,226 215,121", "208,813", "208,226", "215,121")
SH[2000] = (_s[2] / 1000, SID["F2002"])
DIL = {}
for f in ("F2003", "F2004", "F2005", "F2006", "F2007", "F2008"):
    dv, rd_, _ = row(D[f], "DILUTED", start=STMT[f][4], after=r"^WEIGHTED AVERAGE COMMON SHARES")
    DIL[f] = (dv, rd_)
SH[2001] = (DIL["F2003"][0][2] / 1000, SID["F2003"])
SH[2002] = (DIL["F2004"][0][2] / 1000, SID["F2004"])
SH[2003] = (DIL["F2005"][0][2] / 1000, SID["F2005"])
for i, y in enumerate((2006, 2005, 2004)):
    SH[y] = (DIL["F2006"][0][i] / 1000, SID["F2006"])

# ── the history vintages ───────────────────────────────────────────────────────────────────────────────────────────────────────
WHY = {2006: ("PSEG is an energy company with a diversified business mix.",
              "As the competitive portion of PSEG’s business has grown, the resulting financial risks and rewards have become greater, "
              "causing financial requirements to change and increasing the volatility of earnings and cash flows."),
       2007: ("PSEG is an energy company with a diversified business mix.",
              "As the competitive portion of PSEG’s business has grown, the resulting financial risks and rewards have become greater, "
              "causing financial requirements to change and increasing the volatility of earnings and cash flows."),
       2008: ("We are an energy company with a diversified business mix.",
              "As a holding company, our profitability depends significantly on our subsidiaries’ operating capabilities.")}
LISTING = "Public Service EnterpriseGroup Incorporated | Common Stock withoutpar value | New York Stock Exchange"
BUSINESS = ("an energy holding company: PSE&G (New Jersey's largest regulated electric and gas utility), PSEG Power (merchant nuclear, "
            "coal, gas and oil generation in PJM, New York and New England, with energy trading) and PSEG Energy Holdings (PSEG "
            "Global's generation and distribution investments and PSEG Resources' leveraged leases)")
SPLIT_EFF = "2008-02-05"


def vintage(f, fy, eps, carried):
    """One 10-K vintage: PSEG's five-year selected data, statement of operations and statement of cash flows, and Item 1's words."""
    p = D[f]
    k0 = next(k for k, l in enumerate(text(p)[2]) if re.match(r"^ITEM 6\. (\| )?SELECTED FINANCIAL DATA", l))
    rev, rrev, _ = row(p, r"Operating Revenues(\(A\))?", start=k0, n=5)
    kg = next(k for k in range(k0 + 1, len(text(p)[2])) if re.match(r"^PSE&G( \||$)", text(p)[2][k].strip()))
    grev, rgrev, _ = row(p, r"Operating Revenues(\(A\))?", start=kg, n=5)
    cont, rcont, _ = row(p, r"Diluted( ?\([AB]\))?", start=k0, after=r"^Income from Continuing Operations:")
    rv, rr, oi, ro, ks = STMT[f]
    assert rv[0] == rev[0], (fy, "the statement's revenue equals the selected data's")
    pti, rpti, _ = row(p, r"INCOME FROM CONTINUING OPERATIONS ?BEFORE ?INCOME TAXES", start=ks)
    tax, rtax, _ = row(p, "Income Tax Expense", start=ks)
    dps, rdps, _ = row(p, "DIVIDENDS PAID PER SHARE OF COMMON STOCK", start=ks)
    dil, rdil = DIL[f]
    kc = peg_anchor(p, r"^CONSOLIDATED STATEMENTS OF CASH FLOWS")
    ocf, rocf, _ = row(p, r"Net Cash Provided By Operating Activities", start=kc)
    capex, rcapex, _ = row(p, r"Additions to Property, Plant and Equipment", start=kc)
    divp, rdivp, _ = row(p, "Cash Dividends Paid on Common Stock", start=kc)
    for s_ in WHY[fy]:
        quote(p, s_)
    assert "cyclical" not in text(p)[0].lower(), (fy, "a 10-K that says cyclical")
    sid = SID[f]
    gaap, gpub, revs, shs, rsrc, ssrc, spub = (dict(carried[x]) for x in ("eps_gaap", "gaap_published", "revenue", "shares",
                                                                           "revenue_sources", "shares_sources", "shares_published"))
    for i, y in enumerate(range(fy, fy - 5, -1)):
        gaap[str(y)] = cont[i]
        gpub[str(y)] = SOURCES[SID[f]]["published"]
        revs[str(y)] = round(rev[i] / 1000, 3)
        rsrc[str(y)] = sid
    for i, y in enumerate(range(fy, fy - 3, -1)):
        shs[str(y)] = round(dil[i] / 1000, 3)
        ssrc[str(y)] = sid
        spub[str(y)] = SOURCES[sid]["published"]
    keep = sorted(str(y) for y in eps if y > fy - 10)
    eps_n = {y: eps[int(y)][0] for y in keep}
    eps_s = {y: eps[int(y)][1] for y in keep}
    eps_p = {y: SOURCES[eps[int(y)][1]]["published"] for y in keep}
    other = rev[0] - grev[0]
    v = {"published": SOURCES[sid]["published"],
         "sources": [sid] + sorted({s_ for s_ in list(eps_s.values()) + [rsrc[y] for y in keep] + [ssrc[y] for y in keep] if s_ != sid},
                                   key=lambda x: int(x[2:])),
         "company": "Public Service Enterprise Group Incorporated", "exchange": "NYSE", "symbol": "PEG", "business_line": BUSINESS,
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": eps_n, "eps_gaap": {y: gaap[y] for y in keep if y in gaap}, "eps_gaap_published": {y: gpub[y] for y in keep if y in gaap},
         "eps_sources": eps_s, "eps_published": eps_p,
         "revenue_usd_b": {y: revs[y] for y in keep}, "revenue_sources": {y: rsrc[y] for y in keep},
         "diluted_shares_m": {y: shs[y] for y in keep}, "shares_sources": {y: ssrc[y] for y in keep},
         "shares_published": {y: spub[y] for y in keep},
         "shares_note": ("weighted average diluted common shares, millions (each statement of operations' three years, from the latest "
                         "10-K that reports each; before 2001 basic and diluted are the same count)"),
         "normalization": ("GAAP diluted EPS from continuing operations before extraordinary items and cumulative effects for 1997-2002 "
                           "(each from the latest 10-K that reports it; " + EPS2002_NOTE + "); the company's operating earnings per "
                           "share from 2003 (income from continuing operations excluding only the items each Q4 release lists: asset "
                           "sales and impairments, the RGE loss, the Exelon merger costs, discontinued operations; every one a one-off), "
                           "each year from the latest release that prints it (the ACN rule)"),
         "pe_window_start": "1997-01-01",
         "prev_fy_op_margin": mg(oi[0], rv[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi[0]:,.0f}M / operating revenues ${rv[0]:,.0f}M (statement of operations)",
         "check_pretax_margin": mg(pti[0], rv[0]),
         "check_pretax_note": f"FY{fy % 100:02d} income from continuing operations before income taxes ${pti[0]:,.0f}M / revenues ${rv[0]:,.0f}M",
         "tax_rate": round(-tax[0] / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax expense ${-tax[0]:,.0f}M / pre-tax income ${pti[0]:,.0f}M",
         "prev_fy_sales_growth": round((rev[0] / rev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash provided by operating activities ${ocf[0]:,.0f}M less additions to property, plant and equipment "
                      f"${-capex[0]:,.0f}M"),
         "cash_return_text": (f"cash dividends paid on common stock ${-divp[0]:,.0f}M in {fy} (${dps[0]:.2f} a share paid)"),
         "dividend_annual": dps[0],
         "dividend_note": f"${dps[0]:.2f} a share paid in {fy} (the FY{fy % 100:02d} 10-K's statement of operations)",
         "groups": [["PSE&G (regulated electric and gas)", round(grev[0] / 1000, 3), round((grev[0] / grev[1] - 1) * 100, 1)],
                    ["PSEG Power, Energy Holdings and eliminations (net)", round(other / 1000, 3),
                     round((other / (rev[1] - grev[1]) - 1) * 100, 1)]],
         "groups_basis": f"FY{fy % 100:02d} operating revenues (the selected data: PSE&G's and the rest of PSEG's total, net of intercompany sales)",
         "margin_signal_name": "EPS growth (operating)",
         "kind": "DURABLE",
         "kind_text": "An energy holding company (a rate-regulated New Jersey utility beside merchant nuclear and fossil generation)",
         "why": (f"'{WHY[fy][0]}' '{WHY[fy][1]}' (the FY{fy} 10-K's own words; no PSEG 10-K of FY2006{'' if fy == 2006 else f'-FY{fy}'} uses the word cyclical, "
                 "so DURABLE, the MU rule)"),
         "rows": [rrev, rgrev, rcont, rr, ro, rpti, rtax, rdps, rdil, rocf, rcapex, rdivp]}
    if fy == 2006:
        v["eps_2002_note"] = EPS2002_NOTE
    return v, {"eps_gaap": gaap, "gaap_published": gpub, "revenue": revs, "shares": shs, "revenue_sources": rsrc, "shares_sources": ssrc, "shares_published": spub}


V = []
carry0 = {"eps_gaap": {str(y): EPS[y][0] for y in range(1997, 2002)},
          "gaap_published": {str(y): SOURCES[EPS[y][1]]["published"] for y in range(1997, 2002)}, "revenue": {str(y): round(REV[y][0] / 1000, 3) for y in range(1997, 2002)},
          "shares": {str(y): round(SH[y][0], 3) for y in range(1997, 2004)},
          "revenue_sources": {str(y): REV[y][1] for y in range(1997, 2002)},
          "shares_sources": {str(y): SH[y][1] for y in range(1997, 2004)},
          "shares_published": {str(y): SOURCES[SH[y][1]]["published"] for y in range(1997, 2004)}}
v06, carry = vintage("F2006", 2006, EPS, carry0)
assert v06["diluted_shares_m"]["2004"] == round(SH[2004][0], 3) and v06["revenue_usd_b"]["2002"] == round(REV[2002][0] / 1000, 3)
quote(D["F2006"], LISTING)
V.append(v06)

# ── the earnings releases (the prints): the release's own subsidiary table and consolidating statements of operations ──
PRINTS = []
REL = [("PG16", "0000930413-07-006377", "Q2 2007", 2007, 2, "Aug 1", "Q3 print (early November)", "June 30"),
       ("PG17", "0000930413-07-008340", "Q3 2007", 2007, 3, "Nov 1", "Q4 print (early February)", "September 30"),
       ("PG18", "0000930413-08-000721", "Q4 2007", 2007, 4, "Feb 1", "Q1 print (early May)", "December 31"),
       ("PG19", "0000930413-08-002869", "Q1 2008", 2008, 1, "May 6", "Q2 print (early August)", "March 31"),
       ("PG20", "0000930413-08-004613", "Q2 2008", 2008, 2, "Aug 1", "Q3 print (late October)", "June 30"),
       ("PG21", "0000930413-08-006281", "Q3 2008", 2008, 3, "Oct 31", "Q4 print (early February)", "September 30"),
       ("PG22", "0000930413-09-000640", "Q4 2008", 2008, 4, "Feb 3", "Q1 print (early May)", "December 31"),
       ("PG23", "0000930413-09-002396", "Q1 2009", 2009, 1, "May 4", "Q2 print (late July)", "March 31"),
       ("PG24", "0000930413-09-003972", "Q2 2009", 2009, 2, "Jul 31", "Q3 print (late October)", "June 30"),
       ("PG25", "0000930413-09-005414", "Q3 2009", 2009, 3, "Oct 28", "Q4 print (February)", "September 30")]
for sid, acc, qtr, fy, qn, rel, nxt, end in REL:
    src(sid, acc, f"PSEG {qtr} earnings release (8-K exhibit 99)", f"the {qtr} print and its operating EPS guidance")
TENQ = [("PG26", "0000930413-07-006384", "Q2 2007"), ("PG27", "0000930413-07-008345", "Q3 2007"),
        ("PG28", "0000930413-08-002872", "Q1 2008"), ("PG29", "0000930413-08-004616", "Q2 2008"),
        ("PG30", "0000930413-08-006282", "Q3 2008"), ("PG31", "0000930413-09-002474", "Q1 2009"),
        ("PG32", "0000930413-09-003976", "Q2 2009"), ("PG33", "0000930413-09-005485", "Q3 2009")]
for sid, acc, q in TENQ:
    src(sid, acc, f"Public Service Enterprise Group {q} 10-Q (condensed consolidated statements of operations)",
        f"the {q} quarter's dividends paid per share")
RECURRING = {}           # from the Q1 2009 release, operating earnings also exclude the NDT fund's and MTM's results (recurring marks)


def block(p, end_label, start, n=5):
    """A consolidating statement block's PSEG, PSEG Power and PSE&G columns: revenues, operating income, income from continuing
    operations (the header asserted: PSEG | OTHER | PSEG POWER | PSE&G | PSEG ENERGY HOLDINGS)."""
    lines = text(p)[2]
    k = next(i for i in range(start, len(lines)) if re.fullmatch(end_label, lines[i].strip()))
    hdr = [c.strip() for c in lines[k + 1].split("|")]
    assert hdr[0] == "PSEG" and re.match("OTHER", hdr[1]) and sorted(hdr[2:]) == ["PSE&G", "PSEG ENERGY HOLDINGS", "PSEG POWER"], hdr
    ip, ig = hdr.index("PSEG POWER") - 1, hdr.index("PSE&G") - 1      # the value columns (the label cell is not one)
    rv, rr, kr = row(p, "OPERATING REVENUES", start=k + 2, n=n)
    oi, ro, _ = row(p, r"OPERATING INCOME( \(LOSS\))?", start=kr, n=n)
    oe, roe, ke = row(p, r"OPERATING EARNINGS( \(LOSS\))?", start=kr, n=n)
    try:
        ic, ri, ki = row(p, r"INCOME( \(LOSS\))? FROM CONTINUING OPERATIONS", start=kr, n=n, stop=ke)
    except AssertionError:          # no discontinued operations in the period: net income is the income from continuing operations
        assert not any("Discontinued" in lines[i] for i in range(kr, ke)), (os.path.basename(p), end_label)
        ic, ri, ki = row(p, r"NET INCOME( \(LOSS\))?", start=kr, n=n, stop=ke)
    return {"rev": rv[0], "oi": oi[0], "cont": ic[0], "power_cont": ic[ip + 1], "pseg_cont": ic[ig + 1],
            "power_op": oe[ip + 1], "pseg_op": oe[ig + 1], "rows": [rr, ro, ri, roe], "k": ke, "header": lines[k + 1]}


for sid, acc, qtr, fy, qn, rel, nxt, end in REL:
    p = path(acc, "EX-99__*.rows.txt")
    ka = next(k for k, l in enumerate(text(p)[2]) if l.strip() == "Operating Earnings and Per Share Results by Subsidiary")
    ncol = 2 if qn == 1 else 4
    pw, rpw, _ = row(p, "PSEG Power", start=ka, n=ncol)
    gs, rgs, _ = row(p, "PSE&G", start=ka, n=ncol)
    oe, roe, _ = row(p, "Operating Earnings", start=ka, n=ncol)
    sh, rsh, ksh = row(p, r"Fully Diluted Average Shares Outstanding \(in Millions\)", start=ka, n=ncol)
    eo, reo, _ = row(p, "Operating Earnings", start=ksh, n=ncol)
    eg, reg, _ = row(p, r"Income( \(Loss\))? from Continuing Operations", start=ksh, n=ncol)
    qend = re.compile(rf"For the Quarter Ended {end}, {fy}")
    cur = block(p, qend.pattern, ka)
    pri = block(p, rf"For the Quarter Ended {end}, {fy - 1}", cur["k"])
    # the subsidiaries' operating earnings (the consolidating statements' bottom row, equal to the subsidiary table) while every
    # reconciling item is a one-off; from the Q1 2009 release, whose operating earnings also leave out the NDT fund's and MTM results
    # (recurring marks), their income from continuing operations (GAAP)
    assert (cur["power_op"], cur["pseg_op"], pri["power_op"], pri["pseg_op"]) == (pw[0], gs[0], pw[1], gs[1]), (qtr, "subsidiary table")
    excl = re.search(r"Operating Earnings exclude[^.]*\.", text(p)[0], re.I)
    rec = bool(excl and re.search(r"NDT|Nuclear Decommissioning Trust", excl.group(0)))
    if rec:
        RECURRING[sid] = quote(p, excl.group(0))
    seg = "cont" if rec else "op"
    for b in (cur, pri):
        b["power"], b["pseg"] = b["power_" + seg], b["pseg_" + seg]
    raw = {"rev_m": cur["rev"], "rev_prior_m": pri["rev"], "oi_m": cur["oi"], "oi_prior_m": pri["oi"],
           "power_m": cur["power"], "power_prior_m": pri["power"], "pseg_m": cur["pseg"], "pseg_prior_m": pri["pseg"],
           "eps_op_q": eo[0], "eps_op_q_prior": eo[1], "eps_gaap_q": eg[0], "eps_gaap_q_prior": eg[1], "dil_sh_m": sh[0]}
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    eps_q, eps_p = (eg[0], eg[1]) if rec else (eo[0], eo[1])
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": SOURCES[sid]["filed"], "raw": raw,
        "rows": {"revenue": cur["rows"][0], "revenue_prior": pri["rows"][0], "op_income": cur["rows"][1], "op_income_prior": pri["rows"][1],
                 "continuing": cur["rows"][2], "continuing_prior": pri["rows"][2], "sub_operating": cur["rows"][3],
                 "sub_operating_prior": pri["rows"][3], "eps_operating": reo, "eps_gaap": reg,
                 "shares": rsh, "power_operating": rpw, "pseg_operating": rgs},
        "sales_b": round(cur["rev"] / 1000, 3), "sales_pct": g1(pri["rev"], cur["rev"]),
        "opm": mg(cur["oi"], cur["rev"]), "opm_bp": round((mg(cur["oi"], cur["rev"]) - mg(pri["oi"], pri["rev"])) * 100, 1),
        "power_pct": g1(pri["power"], cur["power"]), "pseg_pct": g1(pri["pseg"], cur["pseg"]),
        "eps_q": eps_q, "eps_q_prior": eps_p, "eps_pct": g1(eps_p, eps_q), "diluted_shares_m": sh[0],
        "eps_basis": "reported" if rec else "operating",
        "sales_note": (f"operating revenues ${cur['rev']:,.0f}M vs ${pri['rev']:,.0f}M, operating income ${cur['oi']:,.0f}M vs "
                       f"${pri['oi']:,.0f}M (the release's consolidating statement of operations)"),
        "seg_basis": "income from continuing operations" if rec else "operating earnings",
        "seg_note": ((f"income from continuing operations (GAAP): PSEG Power ${cur['power']:,.0f}M vs ${pri['power']:,.0f}M, PSE&G "
                      f"${cur['pseg']:,.0f}M vs ${pri['pseg']:,.0f}M (their operating earnings ${cur['power_op']:,.0f}M and "
                      f"${cur['pseg_op']:,.0f}M leave out the NDT fund's and MTM results)") if rec else
                     (f"operating earnings: PSEG Power ${cur['power']:,.0f}M vs ${pri['power']:,.0f}M, PSE&G ${cur['pseg']:,.0f}M vs "
                      f"${pri['pseg']:,.0f}M")),
        "eps_note": (f"GAAP from continuing operations {usd(eg[0])} vs {usd(eg[1])} (operating {usd(eo[0])} vs {usd(eo[1])}, which from "
                     "this release also excludes the NDT fund's and MTM results, recurring marks)" if rec else
                     f"operating {usd(eo[0])} vs {usd(eo[1])} (GAAP from continuing operations {usd(eg[0])} vs {usd(eg[1])})"),
        "next_print": nxt, "source_title": SOURCES[sid]["title"]}
    if qn == 4:      # the release's full year, until the 10-K (accepted weeks later)
        cy = block(p, rf"For the (Twelve Months|Year) Ended December 31, {fy}", pri["k"])
        py = block(p, rf"For the (Twelve Months|Year) Ended December 31, {fy - 1}", cy["k"])
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eo[2], "eps_gaap": eg[2],
                           "revenue_usd_b": round(cy["rev"] / 1000, 3), "diluted_shares_m": sh[2],
                           "sales_growth": round((cy["rev"] / py["rev"] - 1) * 100, 1),
                           "rows": cy["rows"][:1] + py["rows"][:1],
                           "normalization_note": (f"FY{fy % 100:02d} operating ${eo[2]:.2f} (GAAP from continuing operations "
                                                  f"${eg[2]:.2f}), operating revenues ${cy['rev']:,.0f}M and {sh[2]:.0f} million "
                                                  f"diluted shares from the {qtr} release until the 10-K")}
    PRINTS.append(pr)

# dividends: each 10-Q's dividends paid per share for the quarter (PSEG's statement of operations)
DIV = []
for sid, acc, q in TENQ:
    p = path(acc, "10-Q__*.rows.txt")
    ks = peg_anchor(p, r"^CONDENSED CONSOLIDATED STATEMENTS OF OPERATIONS")
    dv, rd_, _ = row(p, "DIVIDENDS PAID PER SHARE OF COMMON STOCK", start=ks)
    DIV.append({"published": SOURCES[sid]["published"], "quarterly": dv[0], "source": sid, "row": rd_,
                "note": f"${dv[0]:g} a quarter, ${dv[0] * 4:g} a year: the {q} 10-Q's dividends paid per share for the quarter"})

# the FY2007 and FY2008 vintages: each Q4 release's operating figures for its year and the year before
p7 = path("0000930413-08-000721", "EX-99__*.rows.txt")
k7 = next(k for k, l in enumerate(text(p7)[2]) if l.strip() == "Operating Earnings and Per Share Results by Subsidiary")
_q7 = row(p7, "Operating Earnings", start=k7, after=r"^Per Share Results", n=4)
assert _q7[0][2:4] == [5.41, 3.45], _q7
eps07 = {**{y: EPS[y] for y in range(1997, 2006)}, 2006: (3.45, "PG18", _q7[1]), 2007: (5.41, "PG18", _q7[1])}
v07, carry = vintage("F2007", 2007, eps07, carry)
V.append(v07)
p8 = path("0000930413-09-000640", "EX-99__*.rows.txt")
k8 = next(k for k, l in enumerate(text(p8)[2]) if l.strip() == "Operating Earnings and Per Share Results by Subsidiary")
_q8 = row(p8, "Operating Earnings", start=k8, after=r"^Per Share Results", n=4)
assert _q8[0][2:4] == [2.92, 2.72], _q8
eps08 = {**{y: eps07[y] for y in range(1997, 2007)}, 2007: (2.72, "PG22", _q8[1]), 2008: (2.92, "PG22", _q8[1])}
v08, carry = vintage("F2008", 2008, eps08, carry)
V.append(v08)
for v_ in V:
    for d_ in ("eps_gaap", "eps_gaap_published", "revenue_usd_b", "diluted_shares_m", "revenue_sources", "shares_sources",
               "shares_published"):
        v_[d_] = dict(sorted(v_[d_].items()))

# ── EPS guides: the operating EPS ranges ──
src("PG34", "0000930413-07-002823", "PSEG 8-K of 2007-03-26 (Item 7.01, investor conference press release, exhibit 99.2)",
    "FY2007 operating EPS guidance $4.90-5.30 and FY2008 $5.60-6.10")
G = []
p34 = path("0000930413-07-002823", "EX-99.2__*.rows.txt")
for gfy, rng, q_ in ((2007, [4.90, 5.30], "Public Service Enterprise Group (PSEG) today (March 26) announced that it has raised its 2007 "
                      "operating earnings guidance by 6% to $4.90-$5.30 per share from $4.60-$5.00 per share."),
                     (2008, [5.60, 6.10], "PSEG also established operating earnings guidance for 2008 of $5.60-$6.10 per share.")):
    G.append({"fy": gfy, "published": SOURCES["PG34"]["published"], "source": "PG34", "doc": "8-K of 2007-03-26 (Item 7.01)",
              "eps_guide": rng, "quote": quote(p34, q_)})
RG = {"PG16": (2007, [4.90, 5.30], "Izzo said PSEG’s strong year-to-date operating performance supports 2007’s operating guidance of "
                                   "$4.90-$5.30 per share."),
      "PG17": (2007, [5.15, 5.45], "“We are raising our full year 2007 earnings guidance to $5.15-$5.45 per share from $4.90-$5.30 per "
                                   "share.”"),
      "PG18": (2008, [5.60, 6.10], "Izzo also reaffirmed operating earnings guidance for 2008 of $5.60-$6.10 per share, which represents "
                                   "an 8% improvement (at the mid-point of the range) over 2007’s operating earnings."),
      "PG19": (2008, [2.80, 3.05], "Izzo also reaffirmed operating earnings guidance for 2008 of $2.80-$3.05 per share, which represents "
                                   "an 8% improvement (at the mid-point of the range) over 2007’s operating earnings."),
      "PG20": (2008, [2.80, 3.05], "Izzo also reaffirmed operating earnings guidance for 2008 of $2.80-$3.05 per share, which represents "
                                   "an 8% improvement (at the mid-point of the range) over 2007’s operating earnings."),
      "PG21": (2008, [2.80, 3.05], "2008 Earnings Guidance Maintained at $2.80-$3.05"),
      "PG22": (2009, [3.00, 3.25], "Izzo indicated that PSEG was refining its operating earnings guidance for 2009 to $3.00-$3.25 per "
                                   "share in accordance with statement made in the Fall."),
      "PG23": (2009, [3.00, 3.25], "He went on to say “we continue to support our operating earnings guidance for 2009 of $3.00-$3.25 "
                                   "per share.”"),
      "PG24": (2009, [3.00, 3.25], "The abnormally cool weather conditions we have experienced through the end of July will challenge "
                                   "our ability to meet the upper end of our 2009 earnings guidance range of $3.00-$3.25 per share."),
      "PG25": (2009, [3.00, 3.25], "These factors, however, as we noted last quarter, continue to make it difficult to meet the upper "
                                   "end of our 2009 earnings guidance range of $3.00-$3.25 per share.")}
for sid, acc, qtr, *_ in REL:
    gfy, rng, q_ = RG[sid]
    g = {"fy": gfy, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{qtr} release", "eps_guide": rng,
         "quote": quote(path(acc, "EX-99__*.rows.txt"), q_)}
    if sid in RECURRING:
        g["basis_recurring"] = RECURRING[sid]
    G.append(g)
G.sort(key=lambda g: (g["published"], int(g["source"][2:])))
assert sorted(RECURRING) == ["PG23", "PG24", "PG25"], RECURRING
quote(p8, "Operating Earnings exclude the impact of lease-related charges and the impact of the sale and/or impairment of certain "
          "non-core domestic and international assets.")
quote(p8, "Lease Reserves | 490 | — | 0.96 | —")
NYSE_PEG = quote(p8, "Investor News | NYSE:PEG")

facts = {
    "_doc": ("Point-in-time fact sheet for PEG retrospectives (retro/build_peg.py): Public Service Enterprise Group Incorporated "
             "(NYSE: PEG). Generated by retro/generators/peg/gen_peg.py (2008-2009) from the company's filings; do not edit by hand. "
             "Every value carries its source and the source's publication date (EDGAR's acceptance time, ET)."),
    "ticker": "PEG",
    "sources": SOURCES,
    "history_vintages": V,
    "prints": PRINTS,
    "guides": [],
    "eps_guides": G,
    "eps_guide_basis": "operating EPS (the releases' 'Operating Earnings', a non-GAAP measure; no GAAP range is given)",
    "dividends": DIV,
    "events": [],
    "company_names": [],
    "listings": [{"symbol": "PEG", "exchange": "NYSE", "published": SOURCES[SID["F2006"]]["published"],
                  "effective": SOURCES[SID["F2006"]]["published"], "source": SID["F2006"],
                  "note": "'" + LISTING + "' (the FY2006 10-K's cover); the releases head 'NYSE:PEG'"}],
    "rule_t": {},
    "price_basis": ("Yahoo PEG, which records one factor, the two-for-one split of 2008-02-05: the close times the later factors is the "
                    "price as traded"),
    "splits": [],
    "distributions": [],
}
# the two-for-one split: the 8-K and release that announce it are read for the record; its effective date is Yahoo's split date
src("PG35", "0000930413-08-000721", "PSEG Q4 2007 earnings release (8-K exhibit 99)", "the 2008 two-for-one stock split (the record)")
SPLIT_Q = None
for cand in (p7, path("0000930413-08-000721", "EX-99.1__*.rows.txt")):
    m = re.search(r"Reported earnings[^.]*(two-for-one|2-for-1)[^.]*\.", text(cand)[0], re.I)
    if m:
        SPLIT_Q = quote(cand, m.group(0).strip())
        break
assert SPLIT_Q, "the release's split sentence"
facts["splits"] = [{"effective": SPLIT_EFF, "ratio": 2.0, "published": SOURCES["PG35"]["published"], "source": "PG35",
                    "note": "'" + SPLIT_Q + "' (the Q4 2007 release; the effective date is Yahoo's split date)"}]
th = rule_t(RT)
facts["rule_t"] = RT
for k, t in th.items():
    print(k, t, RT[k]["values"])
out = A.out or os.path.join(REPO, "retro", "facts", "PEG.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_peg.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(SOURCES)} sources, {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides, {len(DIV)} dividends; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
