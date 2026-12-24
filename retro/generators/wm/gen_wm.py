#!/usr/bin/env python3
"""Generate retro/facts/WM.json (2008-2009) from Waste Management, Inc.'s own filings (edgar.py's converted documents).

Every raw figure is read from its own filing: in the HTML filings (FY2003 10-K on) from its labelled row of a named table (the row
text is kept in the fact and written to the verbatim checklist); in the plain-text filings (FY2000-FY2002 10-Ks) it is typed once with
the snippet of the filing that holds it, and the script asserts the snippet is there (whitespace, dot leaders, table rules, '|' and
'$' flattened on both sides) and that the typed figures are consecutive numbers in it. Every rate, margin, change and rule-T value is
computed, never typed, except the yield and volume percentages, which the company publishes as percentages (each asserted in its own
sentence or row). Every quoted sentence is asserted present in its own filing word for word and written to the verbatim checklist
(retro/tools/verbatim.py). Only filings accepted on or before 2009-12-31 are read. The downloads (keep them outside the repo, e.g. in
the session scratchpad):

    python3 retro/tools/edgar.py index 823768 <dir>
    python3 retro/tools/edgar.py fetch 823768 <dir> --from 2007-01-01 --to 2010-02-28 --forms 8-K 10-K 10-Q 8-K/A
    python3 retro/tools/edgar.py fetch 823768 <dir> --acc 0000950129-01-001398 0000950129-02-001250 0000950129-03-000958 \
        0000950129-04-000722 0000950129-05-001427 0000950129-06-001649 0000950129-04-000617 0000950129-05-001143 0000950134-06-002778

    python3 -I retro/generators/wm/gen_wm.py --filings <dir> [--out retro/facts/WM.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_wm.json

(The 2010 filings of the first fetch are listed only; nothing after 2009-12-31 is read.)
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
CIK = 823768
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("WM")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


TEXT = {}


def flat(s):
    s = s.replace("|", " ").replace("$", " ")
    s = re.sub(r"\.{3,}", " ", s)
    s = re.sub(r"</?(S|C|TABLE|Table|CAPTION|Caption|PAGE)>", " ", s)
    s = " ".join(t for t in s.split() if not re.fullmatch(r"[-=_]{3,}", t))
    return s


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
    t = t.replace(",", "").replace("$", "").replace("%", "").strip()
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
    CHECK.setdefault(p, [])
    return [num(t) for t in toks]


NUMCELL = re.compile(r"^\(?-?\$?[\d,]+(\.\d+)?%?\)?%?$|^[—–-]$")


def row(p, label, anchor=None, after=None, n=None):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the
    checklist."""
    lines = text(p)[2]
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cells = [c.strip() for c in lines[k].split("|")]
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, after))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    a time of exactly 00:00 ET (EDGAR gives the date only) counts as before the open."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) == (0, 0) or r[1].endswith("T05:00:00.000Z") or r[1].endswith("T04:00:00.000Z"):
        day, when = r[0], f"filed {r[0]} (EDGAR gives the filing date only; counted as before the open)"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert day <= CUT
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mbp = lambda x0, s0, x1, s1: round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)

# ── sources: the decade's 10-Ks (rule T), the history vintages, the releases ──────────────────────────────────────────────────
ACC = {"F2000": "0000950129-01-001398", "F2001": "0000950129-02-001250", "F2002": "0000950129-03-000958",
       "F2003": "0000950129-04-000722", "F2004": "0000950129-05-001427", "F2005": "0000950129-06-001649",
       "F2006": "0000950134-07-003484", "F2007": "0000950134-08-002947", "F2008": "0000950129-09-000426"}
F2000 = src("WM1", ACC["F2000"], "Waste Management FY2000 10-K", "rule T: 1997 against 1996 (Item 6: revenues, income from operations, "
            "pre-tax income)")
F2001 = src("WM2", ACC["F2001"], "Waste Management FY2001 10-K", "rule T: 1998 against 1997 (Item 6)")
F2002 = src("WM3", ACC["F2002"], "Waste Management FY2002 10-K", "rule T: 1999 against 1998 (Item 6); base business yield and volume "
            "for 2001 (MD&A)")
F2003 = src("WM4", ACC["F2003"], "Waste Management FY2003 10-K", "rule T: 2000 against 1999 (Item 6); base business yield and volume "
            "for 2002 (MD&A); FY2001 diluted shares")
F2004 = src("WM5", ACC["F2004"], "Waste Management FY2004 10-K", "rule T: 2001 against 2000 (Item 6); base business yield and volume "
            "for 2003 (MD&A); FY2000 a loss; FY2002 diluted shares")
F2005 = src("WM6", ACC["F2005"], "Waste Management FY2005 10-K", "rule T: 2002 against 2001 (Item 6); base business yield and volume "
            "for 2004 (MD&A); FY2001 EPS and revenues; FY2003 diluted shares")
F2006 = src("WM7", ACC["F2006"], "Waste Management FY2006 10-K", "history vintage FY2006; rule T: 2003-2006 (Item 6), base business "
            "yield and volume for 2005 and 2006 (MD&A); the 'why'")
F2007 = src("WM8", ACC["F2007"], "Waste Management FY2007 10-K", "history vintage FY2007; the 'why'")
F2008 = src("WM9", ACC["F2008"], "Waste Management FY2008 10-K", "history vintage FY2008; the 'why'")
D = {k: (path(a, "10-K__*.rows.txt") if k >= "F2003" else path(a, "10-K__h*[0-9k].txt")) for k, a in ACC.items()}
SID = {"F2000": F2000, "F2001": F2001, "F2002": F2002, "F2003": F2003, "F2004": F2004, "F2005": F2005, "F2006": F2006,
       "F2007": F2007, "F2008": F2008}

# ── rule T over 1997-2006 (the decade of the vintage public on 2008-01-04): each change from the latest filing published by then
# whose Item 6 (selected financial data) tabulates both years, as tabulated (the 1998 merger of USA Waste and Waste Management
# Holdings as a pooling, the 1999-2000 charges, the 2002 reclassifications and the 2004 mandated fees in, as published); the base
# business yield and volume from each 10-K's MD&A revenue table, as published, from the first table that reports them (2001) ──
RT = {"yield": {"unit": 0.1, "lower_is_better": False, "values": {}, "raw": {}},
      "volume": {"unit": 0.1, "lower_is_better": False, "values": {}, "raw": {}},
      "revenue": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "op_margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}},
      "pretax_margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}}}


def rt_year(y, f, rev, oi, pti, rows):
    """One year's rule-T values from (prior, current) pairs in millions of dollars."""
    RT["revenue"]["raw"][str(y)] = {"source": SID[f], "revenue_m": rev, "rows": rows}
    RT["revenue"]["values"][str(y)] = pct(*rev)
    RT["op_margin"]["raw"][str(y)] = {"source": SID[f], "oi_m": oi, "revenue_m": rev, "rows": rows}
    RT["op_margin"]["values"][str(y)] = mbp(oi[0], rev[0], oi[1], rev[1])
    RT["pretax_margin"]["raw"][str(y)] = {"source": SID[f], "pti_m": pti, "revenue_m": rev, "rows": rows}
    RT["pretax_margin"]["values"][str(y)] = mbp(pti[0], rev[0], pti[1], rev[1])


def rt_yv(y, f, yld, vol, rows):
    RT["yield"]["raw"][str(y)] = {"source": SID[f], "pct": yld, "rows": rows[:1]}
    RT["yield"]["values"][str(y)] = yld
    RT["volume"]["raw"][str(y)] = {"source": SID[f], "pct": vol, "rows": rows[1:]}
    RT["volume"]["values"][str(y)] = vol


# 1997 against 1996 (FY2000 10-K, plain text; columns 2000, 1999, 1998, 1997, 1996)
_r = S(D["F2000"], "Operating revenues........................................  $12,492   $13,127   $12,626   $11,972   $10,999",
       "12,492", "13,127", "12,626", "11,972", "10,999")
_o = S(D["F2000"], "Income (loss) from operations.............................    1,038       540      (160)     (234)    1,198",
       "1,038", "540", "(160)", "(234)", "1,198")
_p = S(D["F2000"], "Income (loss) from continuing operations before income\n  taxes...................................................      "
       "321      (163)     (700)     (663)      774", "321", "(163)", "(700)", "(663)", "774")
rt_year(1997, "F2000", [_r[4], _r[3]], [_o[4], _o[3]], [_p[4], _p[3]],
        ["Operating revenues 12,492 13,127 12,626 11,972 10,999", "Income (loss) from operations 1,038 540 (160) (234) 1,198",
         "Income (loss) from continuing operations before income taxes 321 (163) (700) (663) 774"])
# 1998 against 1997 (FY2001 10-K, plain text; columns 2001 .. 1997)
_r = S(D["F2001"], "Operating revenues............................  $11,322   $12,492   $13,127   $12,626   $11,972",
       "11,322", "12,492", "13,127", "12,626", "11,972")
_o = S(D["F2001"], "Income (loss) from operations.................    1,283     1,038       540      (160)     (234)",
       "1,283", "1,038", "540", "(160)", "(234)")
_p = S(D["F2001"], "Income (loss) from continuing operations\n  before income taxes.........................      787       321      "
       "(163)     (700)     (663)", "787", "321", "(163)", "(700)", "(663)")
rt_year(1998, "F2001", [_r[4], _r[3]], [_o[4], _o[3]], [_p[4], _p[3]],
        ["Operating revenues 11,322 12,492 13,127 12,626 11,972", "Income (loss) from operations 1,283 1,038 540 (160) (234)",
         "Income (loss) from continuing operations before income taxes 787 321 (163) (700) (663)"])
# 1999 against 1998 (FY2002 10-K, plain text; columns 2002 .. 1998)
_r = S(D["F2002"], "Operating revenues.....................................  $11,142   $11,322   $12,492   $13,127   $12,626",
       "11,142", "11,322", "12,492", "13,127", "12,626")
_o = S(D["F2002"], "Income (loss) from operations..........................    1,644     1,283     1,038       540      (160)",
       "1,644", "1,283", "1,038", "540", "(160)")
_p = S(D["F2002"], "Income (loss) from operations before income taxes......    1,247       787       321      (163)     (700)",
       "1,247", "787", "321", "(163)", "(700)")
rt_year(1999, "F2002", [_r[4], _r[3]], [_o[4], _o[3]], [_p[4], _p[3]],
        ["Operating revenues 11,142 11,322 12,492 13,127 12,626", "Income (loss) from operations 1,644 1,283 1,038 540 (160)",
         "Income (loss) from operations before income taxes 1,247 787 321 (163) (700)"])
I6 = r"^Statement of Operations Data:$"


def item6(f, pti_label):
    rv, t1 = row(D[f], r"Operating revenues(\(\w\))?", I6)
    oi, t2 = row(D[f], r"Income from operations", I6)
    pt, t3 = row(D[f], pti_label, I6)
    return rv, oi, pt, [t1, t2, t3]


# 2000 against 1999 (FY2003 10-K), 2001 against 2000 (FY2004 10-K), 2002 against 2001 (FY2005 10-K), 2003-2006 (FY2006 10-K)
for y, f, lab in ((2000, "F2003", r"Income \(loss\) before income taxes and accounting changes"),
                  (2001, "F2004", r"Income before income taxes and accounting changes"),
                  (2002, "F2005", r"Income before income taxes and accounting changes")):
    rv, oi, pt, rows = item6(f, lab)          # five columns, the 10-K's year first: the two earliest are the pair
    rt_year(y, f, [rv[4], rv[3]], [oi[4], oi[3]], [pt[4], pt[3]], rows)
rv, oi, pt, rows = item6("F2006", r"Income before income taxes and accounting changes")
for i, y in enumerate((2006, 2005, 2004, 2003)):
    rt_year(y, "F2006", [rv[i + 1], rv[i]], [oi[i + 1], oi[i]], [pt[i + 1], pt[i]], rows)
# base business yield and volume (each 10-K's MD&A table of the period-to-period change in revenues; % of the prior year's revenues)
_b = S(D["F2002"], "Base business......................................   $  72       0.6%     $ 162       1.4%", "72", "0.6%", "162", "1.4%")
_v = S(D["F2002"], "Volume...............................................    (174)     (1.6)       (86)     (0.7)", "(174)", "(1.6)", "(86)",
       "(0.7)")
rt_yv(2001, "F2002", _b[3], _v[3], ["Price: Base business 72 0.6% 162 1.4%", "Volume (174) (1.6) (86) (0.7)"])
for y, f, k in ((2002, "F2003", 1), (2003, "F2004", 1), (2004, "F2005", 1), (2005, "F2006", 1), (2006, "F2006", 0)):
    b, tb = row(D[f], r"Base business", r"^(Price|Average yield):$", n=4)
    v, tv = row(D[f], r"Volume", r"^(Price|Average yield):$", n=4)
    rt_yv(y, f, b[2 * k + 1], v[2 * k + 1], [tb, tv])
assert RT["yield"]["values"] == {"2001": 1.4, "2002": 0.6, "2003": 0.6, "2004": 0.7, "2005": 2.7, "2006": 3.6}, RT["yield"]["values"]
assert RT["volume"]["values"] == {"2001": -0.7, "2002": -1.6, "2003": -0.1, "2004": 3.0, "2005": 0.0, "2006": -1.4}, RT["volume"]["values"]

# ── EPS: each year from the latest filing that reports it, at the company's figure excluding only one-offs where a filing on the same
# basis prints it ──
# 1997-2000 are losses (the FY2004 10-K, the latest filing that reports 2000: $(0.16) a diluted share); the latest loss takes the
# years before it (the MU FY2003 rule), so the history and the P/E window start with FY2001 (2001-01-01)
_e04, _ = row(D["F2004"], r"Income \(loss\) before accounting changes", I6, r"^Diluted earnings")
assert _e04[-1] == -0.16, _e04
_e00, _ = S(D["F2000"], "Continuing operations...................................  $ (0.16)  $ (0.64)  $ (1.31)  $ (1.84)  $ 0.53",
            "(0.16)", "(0.64)", "(1.31)", "(1.84)", "0.53"), None
FIRST_EXCL = {"2000": ("a loss: $(0.16) a diluted share before accounting changes (FY2004 10-K, the latest filing that reports it), and "
                       "1997-1999 losses too ($(1.84), $(1.31), $(0.64) from continuing operations, the FY2000 10-K: the 1998 merger of "
                       "USA Waste Services and Waste Management Holdings and the 1999-2000 charges); a loss has no P/E, and the latest "
                       "loss year takes the years before it (the MU FY2003 rule), so the history starts with FY2001 and the P/E window "
                       "on 2001-01-01")}


def item6_eps(f):
    v, t = row(D[f], r"Income( \(loss\))? before accounting changes", I6, r"^Diluted earnings")
    return v, t


e05, _ = item6_eps("F2005")
assert e05 == [2.09, 1.60, 1.21, 1.33, 0.80], e05
e06, _ = item6_eps("F2006")
assert e06 == [2.10, 2.09, 1.60, 1.21, 1.33], e06
e07, _ = item6_eps("F2007")
assert e07 == [2.23, 2.10, 2.09, 1.60, 1.21], e07
e08, _ = item6_eps("F2008")
assert e08 == [2.19, 2.23, 2.10, 2.09, 1.60], e08
# FY2001: the AAPL FY2002 test is not met; the only listed item is the $380M of asset impairments and unusual items (pre-tax), under
# the year's $503M net income
X01 = quote(D["F2005"], "During 2001, we recorded $380 million as asset impairments and unusual items, which was mainly comprised of a "
            "net charge of $374 million, for the settlement reached")
n01, _ = row(D["F2005"], r"Net income( \(loss\))?", I6)
assert n01[4] == 503 and 380 < n01[4], n01
# FY2005: the mirror of the test is not met; the $398M of tax audit settlements are under the year's income without them
X05 = quote(D["F2005"], "The settlement of tax audits during 2005 resulted in a reduction in income tax expense of $398 million, or $0.70 "
            "per diluted share.")
n05, _ = row(D["F2005"], r"Net income( \(loss\))?", I6)
assert n05[0] == 1182 and 398 < n05[0] - 398, n05
# the company's figures excluding only one-offs, full year: FY2006 (the Q4 2006 release of 2007-02-08, repeated by the Q4 2007
# release), FY2007 (the Q4 2007 release), FY2008 (the Q4 2008 release); 2001-2005 have no full-year figure in any filing (the releases
# give each quarter's items only, the 10-Ks the items' per-share effects), so they stay GAAP
REL = {"Q4 2006": "0000950134-07-002389", "Q2 2007": "0000950134-07-016256", "Q3 2007": "0000950134-07-022035",
       "Q4 2007": "0000950134-08-002437", "Q1 2008": "0000950134-08-007713", "Q2 2008": "0000950134-08-013515",
       "Q3 2008": "0000950134-08-018733", "Q4 2008": "0000950129-09-000403", "Q1 2009": "0000950134-09-008700",
       "Q2 2009": "0000950123-09-027340", "Q3 2009": "0000950123-09-054492"}
R = {q: path(a, "EX-99.1__*.rows.txt") for q, a in REL.items()}
src("WM10", REL["Q4 2006"], "Waste Management Q4 2006 results (8-K exhibit 99.1)", "FY2006 diluted EPS as adjusted ($1.81), the "
    "company's figure excluding the year's divestiture, impairment, unclaimed property and tax items")
_a06, _a06t = row(R["Q4 2006"], r"Net income and Diluted EPS, as adjusted", r"^Year Ended$")
assert _a06 == [991, 1.81], _a06


def adj_year(rel, label_anchor):
    v, t = row(rel, r"Net income and Diluted EPS, as adjusted( \(a\))?", label_anchor)
    return v, t


ADJ_ROWS = {}
for q, k in (("Q4 2006", "2006"),):
    ADJ_ROWS[k] = _a06t
ADJ = {"2006": 1.81}
ADJ_SRC = {"2006": "WM10"}
ADJ_TEXT = {2006: "FY2006 $1.81, GAAP $2.10, without the divestiture, asset impairment and unusual items, the unclaimed property "
                  "charge and $195M of tax audit settlements and other tax items, the Q4 2006 release",
            2007: "FY2007 $2.07, GAAP $2.23, the Q4 2007 release", 2008: "FY2008 $2.22, GAAP $2.19, the Q4 2008 release"}


def norm(last):
    """The vintage's normalization text, naming only the years it holds (a later year's figure would be a forward reference)."""
    return ("diluted EPS before accounting changes, each year from the latest filing that reports it, at the company's figure excluding "
            "only one-offs where a filing on the same basis prints the year ('Net income and Diluted EPS, as adjusted': "
            + "; ".join(ADJ_TEXT[y] for y in sorted(ADJ_TEXT) if y <= last) + "; the ACN rule); 2001-2005 GAAP, as no filing prints a "
            "full year without its items (FY2005's $2.09 keeps its $398M of tax audit settlements, '" + X05 + "', under the mirror of "
            "the AAPL FY2002 test; FY2001's $0.80 keeps its $380M of asset impairments and unusual items, under the test)")


def ann(f, label, anchor=r"^CONSOLIDATED STATEMENTS OF OPERATIONS$", n=3):
    return row(D[f], label, anchor, n=n)


def shares(f, n=3):
    return row(D[f], r"(Weighted average )?[Dd]iluted common shares outstanding", r"(?i)reconciles the number of common shares|"
               r"Effect of using weighted average", n=n)


sh03, _ = shares("F2003")          # 2003, 2002, 2001
sh04, _ = shares("F2004")
sh05, _ = shares("F2005")
sh06, _ = shares("F2006")
sh07, _ = shares("F2007")
sh08, _ = shares("F2008")
assert sh03 == [592.5, 617.5, 630.8] and sh06 == [546.1, 565.1, 581.1] and sh08 == [495.4, 521.8, 546.1], (sh03, sh06, sh08)
rv05, _ = row(D["F2005"], r"Operating revenues(\(\w\))?", I6)
rv06, _ = row(D["F2006"], r"Operating revenues(\(\w\))?", I6)
rv07, _ = row(D["F2007"], r"Operating revenues(\(\w\))?", I6)
rv08, _ = row(D["F2008"], r"Operating revenues(\(\w\))?", I6)


def why(f):
    lo = text(D[f])[0].lower()
    assert "cyclical" not in lo, (f, "a 10-K that calls the business cyclical")   # DURABLE (the MU rule)
    q = [quote(D[f], "We are the leading provider of integrated waste services in North America."),
         quote(D[f], "our services are of an essential nature, a weak economy generally results in decreases in volumes of "
                     "waste generated, which decreases our revenues.")]
    label = {"F2006": "FY2006", "F2007": "FY2007", "F2008": "FY2008"}[f]
    return " ".join(f"'{x}'" for x in q) + (f" (the {label} 10-K's own words; no WM 10-K of FY2006{'' if label == 'FY2006' else '-' + label} calls the business "
                                            "cyclical, so DURABLE, the MU rule)")


def vintage_stats(f):
    """The last year's statement figures for a vintage (millions of dollars)."""
    rv, _ = ann(f, r"Operating revenues")
    oi, _ = ann(f, r"Income from operations")
    pti, _ = ann(f, r"Income before income taxes( and cumulative effect of change in accounting principle)?")
    tax, _ = ann(f, r"Provision for( \(benefit from\))? income taxes")
    cfo, _ = row(D[f], r"Net cash provided by operating activities", r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$", n=3)
    cx, _ = row(D[f], r"Capital expenditures", r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$", n=3)
    rp, _ = row(D[f], r"Common stock repurchases", r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$", n=3)
    return {"rev": rv, "oi": oi, "pti": pti, "tax": tax, "cfo": cfo, "capex": [abs(x) for x in cx], "repurchase": [abs(x) for x in rp]}


def groups(f):
    """Gross revenues by line of business (Item 1's table; intercompany eliminations left out), the last year and the one before."""
    lines = text(D[f])[2]
    k = next(i for i, l in enumerate(lines) if l.startswith("The services we provide include collection"))
    out = []
    for l in lines[k + 3:]:
        cells = [c.strip() for c in l.split("|")]
        if cells[0] in ("Intercompany", "Total"):
            break
        v = [num(c) for c in cells[1:]]
        assert len(v) == 3, l
        CHECK.setdefault(D[f], []).append(l)
        out.append([cells[0], round(v[0] / 1000, 3), pct1(v[1], v[0])])
    return out


def div_note(f, s, q):
    return f"${q:.2f} a quarter, ${q * 4:.2f} a year: '" + quote(D[f], s) + f"' ({ {'F2006': 'FY2006', 'F2007': 'FY2007', 'F2008': 'FY2008'}[f]} 10-K)"


def vintage(f, fy, eps, eps_src, rev, rev_src, sh, sh_src, div_q, dnote):
    st = vintage_stats(f)
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    return {
        "published": SOURCES[SID[f]]["published"], "sources": sorted({SID[f]} | set(eps_src.values()) | set(rev_src.values())
                                                                  | set(sh_src.values()), key=lambda s: -int(s[2:])),
        "company": "Waste Management, Inc.", "exchange": "NYSE", "symbol": "WMI",
        "business_line": ("solid waste collection, transfer, landfill disposal and recycling, and waste-to-energy (Wheelabrator), in the "
                          "United States, Puerto Rico and Canada"),
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in eps},
        "eps_normalized": {str(y): v for y, v in sorted(eps.items())}, "eps_sources": {str(y): s for y, s in sorted(eps_src.items())},
        "eps_excluded": {}, "eps_first_excluded": FIRST_EXCL,
        "revenue_usd_b": {str(y): round(v / 1000, 6) for y, v in sorted(rev.items())},
        "revenue_sources": {str(y): s for y, s in sorted(rev_src.items())},
        "diluted_shares_m": {str(y): v for y, v in sorted(sh.items())},
        "shares_sources": {str(y): s for y, s in sorted(sh_src.items())},
        "shares_note": "weighted average diluted common shares outstanding, millions (each 10-K's earnings per share note)",
        "normalization": norm(fy), "pe_window_start": "2001-01-01",
        "prev_fy_op_margin": m(st["oi"][0], st["rev"][0]),
        "prev_fy_op_margin_note": (f"FY{fy % 100:02d} income from operations ${st['oi'][0]:,.0f}M / operating revenues "
                                   f"${st['rev'][0]:,.0f}M (FY{fy} 10-K), the operating margin"),
        "check_pretax_margin": m(st["pti"][0], st["rev"][0]),
        "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${st['pti'][0]:,.0f}M / operating revenues ${st['rev'][0]:,.0f}M (FY{fy} 10-K)",
        "tax_rate": round(st["tax"][0] / st["pti"][0], 4),
        "tax_note": f"FY{fy % 100:02d} provision for income taxes ${st['tax'][0]:,.0f}M / income before income taxes ${st['pti'][0]:,.0f}M (FY{fy} 10-K)",
        "prev_fy_sales_growth": pct1(st["rev"][1], st["rev"][0]),
        "dividend_annual": round(div_q * 4, 2), "dividend_note": dnote,
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((st["cfo"][0] - st["capex"][0]) / 1000, 3),
        "fcf_note": (f"net cash provided by operating activities ${st['cfo'][0]:,.0f}M less capital expenditures ${st['capex'][0]:,.0f}M "
                     f"(FY{fy} 10-K)"),
        "cash_return_text": f"common stock repurchases ${st['repurchase'][0]:,.0f}M in {fy} (FY{fy} 10-K's statement of cash flows)",
        "groups": groups(f),
        "groups_basis": f"FY{fy % 100:02d} gross revenues by line of business (FY{fy} 10-K, Item 1; intercompany eliminations left out)",
        "margin_signal_name": "Operating margin change",
        "kind": "DURABLE", "kind_text": "A solid waste collection and disposal company with its own landfills",
        "why": why(f),
    }


LST_Q = quote(D["F2006"], "Our stock is traded on the New York Stock Exchange under the symbol “WMI.”")
V = []
V.append(vintage("F2006", 2006,
                 {2001: e05[4], 2002: e06[4], 2003: e06[3], 2004: e06[2], 2005: e06[1], 2006: ADJ["2006"]},
                 {2001: F2005, 2002: F2006, 2003: F2006, 2004: F2006, 2005: F2006, 2006: "WM10"},
                 {2001: rv05[4], 2002: rv06[4], 2003: rv06[3], 2004: rv06[2], 2005: rv06[1], 2006: rv06[0]},
                 {2001: F2005, 2002: F2006, 2003: F2006, 2004: F2006, 2005: F2006, 2006: F2006},
                 {2001: sh03[2], 2002: sh04[2], 2003: sh05[2], 2004: sh06[2], 2005: sh06[1], 2006: sh06[0]},
                 {2001: F2003, 2002: F2004, 2003: F2005, 2004: F2006, 2005: F2006, 2006: F2006},
                 0.24, div_note("F2006", "recently announced that it expects future quarterly dividend payments, when declared by the "
                                         "Board of Directors, to be $0.24 per share.", 0.24)))
# FY2007 vintage: 2003-2007 from its Item 6, FY2007 at the company's $2.07 (the Q4 2007 release, below)
V.append(vintage("F2007", 2007,
                 {2001: e05[4], 2002: e06[4], 2003: e07[4], 2004: e07[3], 2005: e07[2], 2006: ADJ["2006"], 2007: None},
                 {2001: F2005, 2002: F2006, 2003: F2007, 2004: F2007, 2005: F2007, 2006: "WM10", 2007: "WM13"},
                 {2001: rv05[4], 2002: rv06[4], 2003: rv07[4], 2004: rv07[3], 2005: rv07[2], 2006: rv07[1], 2007: rv07[0]},
                 {2001: F2005, 2002: F2006, 2003: F2007, 2004: F2007, 2005: F2007, 2006: F2007, 2007: F2007},
                 {2001: sh03[2], 2002: sh04[2], 2003: sh05[2], 2004: sh06[2], 2005: sh07[2], 2006: sh07[1], 2007: sh07[0]},
                 {2001: F2003, 2002: F2004, 2003: F2005, 2004: F2006, 2005: F2007, 2006: F2007, 2007: F2007},
                 0.27, div_note("F2007", "In December 2007, the Board of Directors announced that it expects future quarterly dividend "
                                         "payments will be $0.27 per share.", 0.27)))
V.append(vintage("F2008", 2008,
                 {2001: e05[4], 2002: e06[4], 2003: e07[4], 2004: e08[4], 2005: e08[3], 2006: ADJ["2006"], 2007: None, 2008: None},
                 {2001: F2005, 2002: F2006, 2003: F2007, 2004: F2008, 2005: F2008, 2006: "WM10", 2007: "WM13", 2008: "WM17"},
                 {2001: rv05[4], 2002: rv06[4], 2003: rv07[4], 2004: rv08[4], 2005: rv08[3], 2006: rv08[2], 2007: rv08[1], 2008: rv08[0]},
                 {2001: F2005, 2002: F2006, 2003: F2007, 2004: F2008, 2005: F2008, 2006: F2008, 2007: F2008, 2008: F2008},
                 {2001: sh03[2], 2002: sh04[2], 2003: sh05[2], 2004: sh06[2], 2005: sh07[2], 2006: sh08[2], 2007: sh08[1], 2008: sh08[0]},
                 {2001: F2003, 2002: F2004, 2003: F2005, 2004: F2006, 2005: F2007, 2006: F2008, 2007: F2008, 2008: F2008},
                 0.29, div_note("F2008", "In December 2008, we announced that we expect future quarterly dividend payments, when declared "
                                         "by the Board of Directors, to be $0.29 per share.", 0.29)))

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the release shows it ──
PR = []
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (mid-February)",
        4: "Q1 print (late April)"}
QA = r"^(Quarters|Three Months) Ended (March 31|June 30|September 30|December 31),$"


def prt(sid, quarter, fy, q, release, yld, yq, vol, vq, yrow=None):
    """A print from its release. yld/vol: the base business yield and volume percentages as published, each asserted in its quoted
    sentence (yq, vq) or, from Q1 2009, in the revenue table's 'Collection and disposal' row, 'Total Company' column (yrow)."""
    acc = REL[quarter]
    p = R[quarter]
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": f"Waste Management {quarter} results (8-K exhibit 99.1)",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                    "supports": f"{quarter}: operating revenues, income from operations, income before income taxes, diluted EPS, diluted "
                                "shares, the base business yield and the volume change"}
    rv, t_rv = row(p, r"Operating revenues", QA, n=2)
    oi, t_oi = row(p, r"Income from operations", QA, n=2)
    pti, t_pt = row(p, r"Income before income taxes", QA, n=2)
    eps, t_e = row(p, r"Diluted earnings per common share", QA, n=2)
    sh, t_s = row(p, r"Diluted (common shares outstanding|weighted average common shares outstanding)", QA, n=2)
    cash, t_c = row(p, r"Cash and cash equivalents", r"(?i)Balance Sheets")
    yt = quote(p, yq) if yq else None
    vt = quote(p, vq)
    if yrow:
        v, yt = row(p, r"Collection and disposal", r"(?i)^Average yield:$", n=yrow[0])
        assert v[yrow[1]] == yld, (quarter, v, yld)
    assert f"{abs(vol):.1f}%" in vt and (yt is None or f"{yld:.1f}%" in yt), (quarter, yld, vol)
    mg = lambda x, r: round(x / r * 100 + 0.0, 2)
    fmt = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release, "release_time": when,
         "raw": {"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pti[0], "pti_prior_m": pti[1],
                 "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": sh[0], "yield_pct": yld, "vol_pct": vol},
         "rows": {"revenues": t_rv, "operating_income": t_oi, "pretax": t_pt, "eps": t_e, "shares": t_s, "cash": t_c,
                  "yield": yt, "volume": vt}}
    r = d["raw"]
    d.update({"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g1(r["rev_prior_m"], r["rev_m"]),
              "yield_pct": yld, "vol_pct": vol,
              "opm": mg(r["oi_m"], r["rev_m"]), "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
              "ptm": mg(r["pti_m"], r["rev_m"]),
              "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
              "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"],
              "sales_note": f"operating revenues ${r['rev_m']:,.0f}M vs ${r['rev_prior_m']:,.0f}M a year earlier",
              "yield_note": (f"internal revenue growth from yield on base business {yld:+.1f}% of revenues" if not yrow else
                             f"internal revenue growth from yield on collection and disposal {yld:+.1f}% of total company revenues (the "
                             "release's revenue table; the base business line renamed and reclassified from Q1 2009)"),
              "vol_note": f"internal revenue growth from volume {vol:+.1f}%",
              "margin_note": f"income from operations ${r['oi_m']:,.0f}M, income before income taxes ${r['pti_m']:,.0f}M",
              "eps_note": f"diluted {fmt(r['eps_q'])} vs {fmt(r['eps_q_prior'])} (GAAP)",
              "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M at the quarter's end",
              "next_print": NEXT[q], "source_title": SOURCES[sid]["title"]})
    PR.append(d)
    return d


prt("WM11", "Q2 2007", 2007, 2, "Jul 31", 3.4, "Internal revenue growth from yield on base business of 3.4%.",
    -4.4, "Internal revenue growth from volume was negative 4.4%.")
prt("WM12", "Q3 2007", 2007, 3, "Oct 26", 3.3, "Internal revenue growth on base business due to yield was an increase of 3.3%.",
    -5.0, "Internal revenue growth reflected a decline of 5.0% due to lower volumes.")
prt("WM13", "Q4 2007", 2007, 4, "Feb 13", 3.3, "Internal revenue growth on base business due to yield was 3.3% in both the fourth "
    "quarter of 2007 and for the full year 2007.", -3.8, "Internal revenue growth from volume for the entire Company was a negative 3.8% "
    "in the quarter, and a negative 4.5% for the full year 2007.")
prt("WM14", "Q1 2008", 2008, 1, "Apr 29", 3.2, "Internal revenue growth from yield on base business was 3.2%.",
    -3.9, "Internal revenue growth from volume was a negative 3.9%.")
prt("WM15", "Q2 2008", 2008, 2, "Jul 29", 3.1, "Internal revenue growth from yield on base business was 3.1%.",
    -3.8, "Internal revenue growth from volumes was a negative 3.8%.")
prt("WM16", "Q3 2008", 2008, 3, "Oct 30", 2.7, "Internal revenue growth from yield on base business was 2.7%.",
    -3.2, "Internal revenue growth from volumes was a negative 3.2% due to our pricing excellence program and the economy.")
prt("WM17", "Q4 2008", 2008, 4, "Feb 12", 2.1, "Internal revenue growth from yield on base business was 2.1% in the quarter and 2.8% for "
    "the full year.", -5.9, "Internal revenue growth from volume was negative 5.9% in the quarter and negative 4.2% for the full year 2008.")
prt("WM18", "Q1 2009", 2009, 1, "Apr 29", 2.6, None, -8.1, "Internal revenue growth from volume was negative 8.1%.", yrow=(9, 2))
prt("WM19", "Q2 2009", 2009, 2, "Jul 30", 2.4, None, -8.6, "Internal revenue growth from volume was negative 8.6%.", yrow=(6, 2))
prt("WM20", "Q3 2009", 2009, 3, "Oct 29", 2.3, None, -8.9, "Internal revenue growth from volume was negative 8.9%.", yrow=(6, 2))
# the 2009 headline yields are on related business revenues (3.1%, 3.0%, 2.9%), kept in the notes
for q, s in (("Q1 2009", "Internal revenue growth from yield on our collection and disposal business was 3.1% when calculated using "
                         "revenue only from these lines of business."),
             ("Q2 2009", "Internal revenue growth from yield from our collection and disposal operations was 3.0%."),
             ("Q3 2009", "Internal revenue growth from yield from our collection and disposal operations was 2.9%.")):
    p = next(x for x in PR if x["quarter"] == q)
    p["yield_note"] += f"; the release's headline, on related business revenues: '{quote(R[q], s)}'"

# a Q4 print's full year (the release's annual statements and its adjusted EPS) extends the history until the 10-K: a weekly date
# falls between each Q4 release and its 10-K (2008-02-14 and 2009-02-13)
YA = r"^Years Ended December 31,$"


def fy_actual(quarter, fy, sid):
    p = R[quarter]
    rv, t1 = row(p, r"Operating revenues", YA, n=2)
    oi, t2 = row(p, r"Income from operations", YA, n=2)
    pti, t3 = row(p, r"Income before income taxes", YA, n=2)
    tax, t4 = row(p, r"Provision for income taxes", YA, n=2)
    sh, t5 = row(p, r"Diluted common shares outstanding", YA, n=2)
    cfo, t6 = row(p, r"Net cash provided by operating activities", YA, after=r"(?i)Cash Flows", n=2)
    cx, t7 = row(p, r"Capital expenditures", YA, after=r"(?i)Cash Flows", n=2)
    rp, t8 = row(p, r"Common stock repurchases", YA, after=r"(?i)Cash Flows", n=2)
    adj, t9 = row(p, r"Net income and Diluted EPS, as adjusted( \(a\))?", r"^Year Ended( \| Year Ended)?$")
    gaap, t10 = row(p, r"Net income and Diluted EPS, as reported", r"^Year Ended( \| Year Ended)?$")
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    pp = next(x for x in PR if x["quarter"] == quarter)
    pp["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": adj[1], "eps_gaap": gaap[1], "revenue_usd_b": round(rv[0] / 1000, 6),
        "diluted_shares_m": sh[0], "margin": m(oi[0], rv[0]),
        "margin_note": f"FY{fy % 100:02d} income from operations ${oi[0]:,.0f}M / operating revenues ${rv[0]:,.0f}M (the {quarter} release)",
        "pretax_margin": m(pti[0], rv[0]),
        "pretax_note": f"FY{fy % 100:02d} income before income taxes ${pti[0]:,.0f}M / operating revenues ${rv[0]:,.0f}M (the {quarter} release)",
        "tax_rate": round(tax[0] / pti[0], 4),
        "tax_note": f"FY{fy % 100:02d} provision for income taxes ${tax[0]:,.0f}M / income before income taxes ${pti[0]:,.0f}M (the {quarter} release)",
        "sales_growth": pct1(rv[1], rv[0]), "fcf_b": round((cfo[0] - abs(cx[0])) / 1000, 3),
        "fcf_note": f"net cash provided by operating activities ${cfo[0]:,.0f}M less capital expenditures ${abs(cx[0]):,.0f}M (the {quarter} release)",
        "cash_return_text": f"common stock repurchases ${abs(rp[0]):,.0f}M in {fy} (the {quarter} release's statement of cash flows)",
        "rows": [t1, t2, t3, t4, t5, t6, t7, t8, t9, t10],
        "note": (f"the {quarter} release's full year, used until the year's 10-K is public; EPS the company's 'Net income and Diluted EPS, "
                 f"as adjusted' ${adj[1]:.2f} (GAAP ${gaap[1]:.2f})")}
    return adj[1], gaap[1]


assert fy_actual("Q4 2007", 2007, "WM13") == (2.07, 2.23)
assert fy_actual("Q4 2008", 2008, "WM17") == (2.22, 2.19)
ADJ["2007"], ADJ["2008"] = 2.07, 2.22
for v in V:                                   # the company's figures in every vintage that holds the year
    for y in ("2007", "2008"):
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = ADJ[y]
    assert None not in v["eps_normalized"].values()
for q, f in (("Q4 2007", "F2007"), ("Q4 2008", "F2008")):
    p = next(x for x in PR if x["quarter"] == q)
    assert p["published"] < SOURCES[SID[f]]["published"], q
# the FY2008 reconciliation lists every item; none is a recurring line (the PEP 2008 core rule): each is checked present
for lab in (r"Income tax audit settlements and other tax items", r"Income from divestitures, asset impairments and unusual items, net",
            r"Labor disruptions"):
    row(R["Q4 2008"], lab, r"^Year Ended")
quote(R["Q4 2008"], "A $16 million reduction in net income caused primarily by the accounting effect of a decline in long-term interest "
      "rates, which are used to calculate the present value of our remediation liabilities at our landfills; and")

# ── EPS guides: the company's full-year projection of adjusted earnings per diluted share (one-offs excluded as it states them), a
# range, from the releases; current-FY EPS is the latest range's midpoint (method r2's guide rule) ──
EG = []


def eguide(fy, quarter, doc, s, lo, hi, note=None, derived=None):
    sid = next(x["source"] for x in PR if x["quarter"] == quarter)
    qt = quote(R[quarter], s)
    if derived is None:
        assert f"${lo:.2f} to ${hi:.2f}" in qt, (doc, lo, hi)
    else:                                      # a range the release states as the earlier range less a stated amount
        assert f"${derived[0]:.2f} to ${derived[1]:.2f}" in qt and f"${derived[2]:.2f}" in qt, (doc, derived)
        assert (round(derived[0] - derived[2], 2), round(derived[1] - derived[2], 2)) == (lo, hi)
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": [lo, hi], "quote": qt}
    if note:
        g["eps_guide_note"] = note
    EG.append(g)


eguide(2007, "Q2 2007", "Q2 2007 release", "As a result, we now project our full-year 2007 earnings to be within the range of $2.07 to "
       "$2.11 per diluted share, without considering the financial impact associated with the recently ended labor disruption in the "
       "Oakland, California area and certain other items.", 2.07, 2.11)
eguide(2007, "Q3 2007", "Q3 2007 release", "In looking at our full year 2007 earnings projections, the previously projected range of "
       "$2.07 to $2.11 per diluted share included a Section 45K tax credit benefit of $0.04 per diluted share in the second half of the "
       "year.", 2.03, 2.07, note="the release reduces the earlier $2.07-2.11 by the $0.04 it no longer expects ('After reducing the range "
       "by this $0.04 per diluted share non-operational tax item, we are confident we can meet the revised 2007 full-year earnings "
       "projection.'), so the revised range is $2.03-2.07, derived from the release's own figures", derived=(2.07, 2.11, 0.04))
quote(R["Q3 2007"], "After reducing the range by this $0.04 per diluted share non-operational tax item, we are confident we can meet the "
      "revised 2007 full-year earnings projection.")
eguide(2008, "Q4 2007", "Q4 2007 release", "We forecast that our full year 2008 earnings will increase to a range of $2.19 to $2.23 per "
       "diluted share.", 2.19, 2.23)
eguide(2008, "Q1 2008", "Q1 2008 release", "Our success during the first quarter gives us confidence that we can achieve our previously "
       "projected full-year earnings of $2.19 to $2.23 per diluted share and free cash flow of $1.4 billion.", 2.19, 2.23)
eguide(2008, "Q2 2008", "Q2 2008 release", "Consequently, we are confident that we will meet the upper end of the range of our "
       "previously announced full-year earnings guidance of $2.19 to $2.23 per diluted share.", 2.19, 2.23,
       note="'the upper end' is words: the range stands")
eguide(2009, "Q2 2009", "Q2 2009 release", "Given this outlook, we expect fully diluted earnings per share on an adjusted basis for the "
       "full year to be in the range of $1.95 to $1.99.", 1.95, 1.99)
eguide(2009, "Q3 2009", "Q3 2009 release", "Given these factors, we are comfortable we can achieve our previously issued full year 2009 "
       "earnings guidance of $1.95 to $1.99 per diluted share on an as adjusted basis.", 1.95, 1.99)
EG.sort(key=lambda g: (g["published"], g["fy"]))
# FY2009 has no numeric EPS guide before the Q2 2009 release: the Q4 2008 release gives none, and the Q1 2009 release's words add none
NO_GUIDE_09 = [quote(R["Q1 2009"], "We remain confident that we will meet the 2009 goals that we announced earlier in the year.")]
assert "per diluted share for the full year 2009" not in text(R["Q4 2008"])[0]

# ── the guided margin step (method r2): the FY2008 outlook's income from operations as a percent of revenue, a level ──
GD = []
_mq = quote(R["Q4 2007"], "Income from operations as a percent of revenue is projected to increase by more than 100 basis points to "
            "approximately 18%.")
GD.append({"fy": 2008, "published": SOURCES["WM13"]["published"], "source": "WM13", "doc": "Q4 2007 release", "op_margin_guide": 18.0,
           "quote": _mq, "note": "'approximately 18%' is the guided level (the V 'About 60%' encoding); 'more than 100 basis points' is a "
                                 "bound (no field); the step is taken from FY07's operating margin as reported"})
# the FY2007 outlook's margin words (the Q4 2006 release) are a bound, no field
quote(R["Q4 2006"], "Income from operations as a percent of revenue projected to increase over 100 basis points")

# ── dividends: the quarterly rate each filing first states (the 10-K vintages, and the Q4 2007 release's 2008 dividend) ──
DV = [{"published": SOURCES["WM13"]["published"], "quarterly": 0.27, "source": "WM13",
       "note": "$0.27 a quarter, $1.08 a year: '" + quote(R["Q4 2007"], "Expected annual payment of $1.08 per share in cash dividends over "
                                                                        "the course of the year") + "' (the Q4 2007 release)"}]

# ── the listing (display): NYSE: WMI to the Q3 2009 release, which first names NYSE: WM ──
LST = [{"symbol": "WMI", "exchange": "NYSE", "published": SOURCES[F2006]["published"], "effective": "1998-07-16", "source": F2006,
        "note": LST_Q + " (FY2006 10-K)"},
       {"symbol": "WM", "exchange": "NYSE", "published": SOURCES["WM20"]["published"], "effective": SOURCES["WM20"]["published"],
        "source": "WM20", "note": quote(R["Q3 2009"], "Waste Management, Inc. (NYSE: WM)") + " (the Q3 2009 release, the first filing "
                                  "read that names the new symbol; no filing read states the day it changed)"}]
assert "NYSE: WMI" in text(R["Q2 2009"])[0] and "NYSE: WMI" not in text(R["Q3 2009"])[0]

# ── preliminary results and other 8-Ks: no print, no field ──
PRELIM = {"2008-07-14": quote(path("0001144204-08-039711", "EX-99.1__*.rows.txt"), "These expected second quarter operating results are "
                              "preliminary and subject to management and the Company's auditors completing their quarterly closing "
                              "review procedures."),
          "2008-10-14": quote(path("0000950129-08-005181", "EX-99.1__*.rows.txt"), "The expected third quarter operating results in this "
                              "release are preliminary and subject to management and the Company’s auditors completing their quarterly "
                              "closing review procedures.")}


def rule_t_thresholds(k):
    unit, lower = RT[k]["unit"], RT[k]["lower_is_better"]
    v = sorted(RT[k]["values"].values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: round(math.floor(round(x / unit, 9) + 0.5) * unit, 6)
    return dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (r(worst + (worst - med)), r(worst), r(med), r(best))))


for k in RT:
    RT[k]["thresholds"] = rule_t_thresholds(k)
facts = {
    "_doc": "Point-in-time fact sheet for WM retrospectives (retro/build_wm.py): Waste Management, Inc. (NYSE: WMI, then WM). Generated "
            "by retro/generators/wm/gen_wm.py from the filings; every value carries a source and its publication date (the acceptance-time "
            "rule). Read retro/README.md, 'WM', before editing.",
    "ticker": "WM", "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))), "history_vintages": V, "prints": PR,
    "guides": GD, "eps_guides": EG, "dividends": DV, "events": [], "company_names": [], "listings": LST, "rule_t": RT,
    "preliminary_8ks": PRELIM, "no_guide_fy2009": NO_GUIDE_09,
    "price_basis": ("Yahoo WM: no split or other factor in the series, so Yahoo's close is the close as traded; WM is the series key and "
                    "Yahoo's symbol, the models print the NYSE symbol of each date (WMI, then WM)"),
}
assert all(s["published"] <= CUT for s in SOURCES.values())
out = A.out or os.path.join(REPO, "retro", "facts", "WM.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_wm.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(V)} vintages, {len(PR)} prints, {len(EG)} EPS guides, {len(GD)} margin guides, {len(DV)} dividends, "
      f"{len(SOURCES)} sources; {sum(len(v) for v in CHECK.values())} quotes in {ck}")
for k in RT:
    print(k, RT[k]["values"], RT[k]["thresholds"])
for p in PR:
    print(p["quarter"], p["published"], p["sales_pct"], p["yield_pct"], p["vol_pct"], p["opm_bp"], p["ptm_bp"], p["eps_q"], p["eps_q_prior"])
for v in V:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"], v["groups"])
