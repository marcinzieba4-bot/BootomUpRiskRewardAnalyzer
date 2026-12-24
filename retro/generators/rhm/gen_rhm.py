#!/usr/bin/env python3
"""
Generate retro/facts/RHM.json (Rheinmetall AG, Düsseldorf; Xetra: RHM) for 2008-2009 from Rheinmetall's own reports.

    python3 -I retro/generators/rhm/gen_rhm.py DIR [--check]

DIR holds the documents and their text (fetch_rhm.py; never committed). Every figure is read from its own labelled row, every rate is computed,
every quotation is asserted in its own document, and DIR/checklist_rhm.json is written for retro/tools/verbatim.py. Release days come from
the reports' financial diaries; none prints an hour, so each document counts from the next Xetra trading day (the BMW rule).
The reports are cumulative (three, six, nine months, the year): a quarter is the period less the one before, both as printed in the year's own
reports. --check compares the output with the committed fact sheet. Later ranges append to this sheet (a gen_rhm_2010.py): keep it byte-stable.
"""
import datetime as dt
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "RHM.json")
sys.path[:0] = [HERE, os.path.join(ROOT, "retro")]
import retro_tool  # noqa: E402
from fetch_rhm import URLS  # noqa: E402

D = sys.argv[1]
CHECK = "--check" in sys.argv
AGM = "the report prints no release day: the annual general meeting it was presented to is the latest day it can have come out"
# id: (file, title, release day, (file, words) that give the day, supports)
DOCS = {
    "RM1": ("ar2002", "Rheinmetall Annual Report 2002", "2003-05-27", ("ar2002", "to be held on Tuesday, May 27, 2003,"),
            "1998-2002 group sales and EBIT, 2001 and 2002 by sector (rule T); 2002's EPS and the gain on Heimann Systems"),
    "RM2": ("ar2003", "Rheinmetall Annual Report 2003", "2004-05-11", ("ar2004", "holders’ meeting voted on May 11, 2004"),
            "2002 and 2003 by sector (rule T); 2003's one-off items; the ordinary share's highest and lowest price of 2003"),
    "RM3": ("ar2004", "Rheinmetall Annual Report 2004", "2005-05-10", ("ar2005", "ers’ meeting of May 10, 2005"),
            "2003 and 2004 by sector (rule T); the number of shares of 2003 and 2004"),
    "RM4": ("ar2005", "Rheinmetall Annual Report 2005", "2006-05-09", ("ar2006", "The annual meeting of stockholders on May 9, 2006"),
            "2004 and 2005 by sector (rule T); the one class of shares since June 2005"),
    "RM5": ("ar2006", "Rheinmetall Annual Report 2006", "2007-03-21", ("q3-2006", "March 21, 2007        Annual accounts press conference"),
            "the five-year table 2002-2006, the 2006 sectors, cash flow, taxes and proposed dividend"),
    "RM6": ("q1-2007", "Rheinmetall report on Q1/2007", "2007-05-07", ("q1-2007", "May 7, 2007                       Teleconference on Q1"),
            "three months of 2007 and 2006, group and sectors"),
    "RM7": ("q2-2007", "Rheinmetall report on H1/2007", "2007-08-08", ("q2-2007", "August 8, 2007                    Teleconference on H1"),
            "six months of 2007 and 2006, group and sectors"),
    "RM8": ("q3-2007", "Rheinmetall report on 3Q/2007", "2007-11-12", ("q3-2007", "November 12, 2007                 Teleconference on 3Q"),
            "nine months of 2007 and 2006, group and sectors; the 2007 sales forecast"),
    "RM9": ("ar2007", "Rheinmetall Annual Report 2007", "2008-03-19", ("ar2007", "March 19, 2008"),
            "the year 2007, group and sectors; the five-year table 2003-2007; the proposed dividend; the 2008 forecast"),
    "RM10": ("q1-2008", "Rheinmetall report on Q1/2008", "2008-05-05", ("q1-2008", "May 5, 2008                       Report on Q1/2008"),
             "three months of 2008 and 2007, group and sectors; the 2008 forecast"),
    "RM11": ("q2-2008", "Rheinmetall report on H1/2008", "2008-08-12", ("q2-2008", "August 12, 2008                   Report on H1/2008"),
             "six months of 2008 and 2007, group and sectors; the 2008 forecast"),
    "RM12": ("adhoc_1047875", "Rheinmetall ad hoc release of 2008-10-23: slump in call orders from automotive customers", "2008-10-23",
             ("adhoc_1047875", "23/10/2008 | Ad-hoc news"), "the lowered 2008 forecast"),
    "RM13": ("q3-2008", "Rheinmetall report on 3Q/2008", "2008-11-05", ("q3-2008", "November 5, 2008                  Report on 3Q/2008"),
             "nine months of 2008 and 2007, group and sectors; the 2008 forecast"),
    "RM14": ("ar2008", "Rheinmetall Annual Report 2008", "2009-03-25", ("q3-2008", "March 25, 2009                    Annual report 2008"),
             "the year 2008, group and sectors; the five-year table 2004-2008; the proposed dividend; the 2009 forecast"),
    "RM15": ("q1-2009", "Rheinmetall report on Q1/2009", "2009-05-08", ("q1-2009", "May 8, 2009           Report on Q1/2009"),
             "three months of 2009 and 2008, group and sectors; the 2009 forecast"),
    "RM16": ("adhoc_1047872", "Rheinmetall ad hoc release of 2009-07-06: capital increase resolved", "2009-07-06",
             ("adhoc_1047872", "06/07/2009 | Ad-hoc news"), "the 3,599,000 new shares; the May 2009 forecast confirmed"),
    "RM17": ("adhoc_1047869", "Rheinmetall ad hoc release of 2009-07-07: capital increase placed", "2009-07-07",
             ("adhoc_1047869", "07/07/2009 | Ad-hoc news"), "the price of the new shares, €29.00, and the gross proceeds"),
    "RM18": ("q2-2009", "Rheinmetall report on H1/2009", "2009-08-13", ("q2-2009", "August 13, 2009                   Report on Q2/2009"),
             "six months of 2009 and 2008, group and sectors; the 2009 forecast"),
    "RM19": ("q3-2009", "Rheinmetall report on 3Q/2009", "2009-11-10", ("q3-2009", "November 10, 2009                 Report on Q3/2009"),
             "nine months of 2009 and 2008, group and sectors; the 2009 forecast"),
}
CHECKLIST, _TXT = {}, {}
one = lambda s: re.sub(r"\s+", " ", s)
path = lambda f: os.path.join(D, f + ".txt")


def text(f):
    f = DOCS[f][0] if f in DOCS else f
    if f not in _TXT:
        with open(path(f), encoding="utf-8", errors="replace") as fh:
            _TXT[f] = fh.read()
    return _TXT[f]


def quote(f, s):
    """Assert s (whitespace collapsed) is in the document; record it for verbatim.py."""
    n = DOCS[f][0] if f in DOCS else f
    assert one(s) in one(text(f)), (f, s[:140])
    if s not in CHECKLIST.setdefault(path(n), []):
        CHECKLIST[path(n)].append(s)
    return s


def said(f, s):
    """A sentence over several printed lines ('|' where a line ends, '=|' at an end-of-line hyphen): each line is asserted, the sentence returned."""
    for part in s.split("|"):
        quote(f, part.replace("=", "-").strip())
    return one(s.replace("=|", "").replace("–|", "–").replace("|", " ")).strip()


NUM = r"\(?\d[\d,]*(?:\.\d+)?\)?%?|--|\d\."


def num(t):
    if t == "--":
        return None
    v = float(t.strip("()%").rstrip(".%)").replace(",", ""))
    return -v if t.startswith("(") else v


def rows(f, label, n=None):
    """(line, its numbers) of every line that starts with label (a regex) and holds n numbers (any count without n)."""
    out = []
    for l in text(f).splitlines():
        m = re.match(rf"\s*(?:{label})(?=\s)", l)
        toks = [num(re.sub(r"^€(\d+)[.,](\d\d)$", r"\1.\2", t))          # the H1/2008 report prints '€1,26'
                for t in re.findall(rf"(?<!\S)(?:{NUM}|€\d+[.,]\d\d)(?!\S)", l[m.end():])] if m else []
        if toks and n in (None, len(toks)):
            out.append((l, toks))
    return out


def row(f, label, n, skip=0):
    """The numbers of the first such line, after `skip` leading ones (note numbers); the line is recorded."""
    l, v = next(iter(rows(f, label, n + skip)), (None, None))
    assert l, (f, label, n, "row not found")
    quote(f, l.strip())
    return v[skip:]


def find(f, label, want):
    """Assert a line that starts with label and whose last numbers are `want` (a figure named here is thereby checked in its own row)."""
    l = next((l for l, v in rows(f, label) if v[-len(want):] == [float(w) for w in want]), None)
    assert l, (f, label, want, "row not found")
    quote(f, l.strip())
    return want


_c = retro_tool.chart("RHM.DE")
_q = _c["indicators"]["quote"][0]
CLOSES = {dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): c
          for t, c, v in zip(_c["timestamp"], _q["close"], _q["volume"]) if c is not None and v}     # days with volume: Xetra trading days
DAYS = sorted(CLOSES)
next_day = lambda day: next(d for d in DAYS if d > day)
SOURCES = {}
for sid, (f, title, day, ev, sup) in DOCS.items():
    quote(*ev)
    why = AGM if sid in ("RM1", "RM2", "RM3", "RM4") else f"released {day} ({'its own date' if f == ev[0] else 'as ' + ev[0].replace('q3-2006', 'the 3Q/2006 report').replace('q3-2008', 'the 3Q/2008 report') + ' says'}); no hour is stated"
    ext = next(k for k in URLS if k.startswith(f + "."))
    SOURCES[sid] = {"published": next_day(day), "release_time": f"{why}; it counts from the next Xetra trading day", "title": title,
                    "url": URLS[ext], "supports": sup, "file": f + ".txt"}
PUB = {s: v["published"] for s, v in SOURCES.items()}
yy = lambda y: f"{int(y) % 100:02d}"
pct = lambda a, b: round(((a / b - 1) if b > 0 else (a - b) / abs(b)) * 100 + 0.0, 1)

# ── annual figures, by sector: {year: (Defence sales, EBIT, backlog, Automotive sales, EBIT, group sales, EBIT, EBT)} from each report ──
FIVE = {"RM1": None, "RM5": range(2002, 2007), "RM9": range(2003, 2008), "RM14": range(2004, 2009)}
T = {}
for sid in ("RM5", "RM9", "RM14"):
    ys = [str(y) for y in FIVE[sid]]
    r = {k: row(sid, lab, 5) for k, lab in (("sales", r"Sales\s+€ million"), ("ebit", r"EBIT\s+€ million"), ("ebt", r"EBT\s+€ million"),
                                            ("net", r"Net income\s+€ million"),
                                            ("eps", r"Earnings per (?:common share|share \(EpS\))\s+€"), ("dps", r"Dividend per (?:common share 2\)|share)\s+€"))}
    T[sid] = {k: dict(zip(ys, v)) for k, v in r.items()}
line = next(l for l in text("RM1").splitlines() if re.search(r"Net sales\s+EUR million\s+4,129", l))
G = {"sales": [num(x) for x in re.findall(NUM, line[line.index("EUR million"):])]}
line2 = next(l for l in text("RM1").splitlines() if re.search(r"\sEBIT\s+EUR million\s+177", l))
G["ebit"] = [num(x) for x in re.findall(NUM, line2[line2.index("EUR million"):])]
for l, k in ((line, "Net sales"), (line2, "EBIT  ")):
    quote("RM1", l[l.index(k):].strip())
G = {k: dict(zip(("1998", "1999", "2000", "2001", "2002"), v)) for k, v in G.items()}
assert G["sales"]["2002"] == T["RM5"]["sales"]["2002"] and G["ebit"]["2002"] == T["RM5"]["ebit"]["2002"]
quote("RM1", "*German Commercial Code")

# ── rule T: the annual changes to 2006, each on one accounting basis; the margin leaves out the changes that start or end in 2002 ──
RAW = {k: {} for k in ("defence_ebit", "auto_ebit", "sales", "ebit_margin", "defence_backlog")}
A_ = {"2002": ("RM1", [91, 97], [61, 72], [305, 339, 287, 144, 3462, 3649, 59, 33, 4113, 4165], r"Order backlog at Dec\. 31"), "2003": ("RM2", [97, 103], [72, 69], [3649, 2748], r"Order backlog \(Dec\. 31\)"),
      "2004": ("RM3", [103, 139], [69, 77], [2748, 2418], r"Order backlog \(Dec\. 31\)"), "2005": ("RM4", [139, 146], [77, 97], [2418, 2565], r"Order backlog \(Dec\. 31\)"),
      "2006": ("RM5", [146, 113], [97, 111], [2565, 2819], r"Order backlog \(Dec\. 31\)")}
for y, (sid, au, de, bl, lab) in A_.items():
    # the summary of EBIT by sector ('Automotive a b', 'Defence a b') and the sector's own backlog row
    find(sid, "Automotive", au), find(sid, "Defence", de), find(sid, lab, bl)
    RAW["defence_ebit"][y] = {"v_m": de, "source": sid}
    RAW["auto_ebit"][y] = {"v_m": au, "source": sid}
    RAW["defence_backlog"][y] = {"v_m": bl if y != "2002" else bl[4:6], "source": sid}
S = {**G["sales"], **{y: v for y, v in T["RM5"]["sales"].items()}}
E = {**G["ebit"], **{y: v for y, v in T["RM5"]["ebit"].items()}}
src = lambda y: "RM1" if int(y) <= 2002 else "RM5"
for y in ("1999", "2001", "2002", "2003", "2004", "2005", "2006"):          # 2000 is the first year under IAS: no change on one basis
    y0 = str(int(y) - 1)
    RAW["sales"][y] = {"v_m": [S[y0], S[y]], "source": src(y)}
    if y not in ("2002", "2003"):
        RAW["ebit_margin"][y] = {"sales_m": [S[y0], S[y]], "ebit_m": [E[y0], E[y]], "source": src(y)}


def rt_value(k, r):
    if k != "ebit_margin":
        a, b = r["v_m"]
        return round((b / a - 1) * 100, 2)
    (s0, s1), (e0, e1) = r["sales_m"], r["ebit_m"]
    return round((e1 / s1 - e0 / s0) * 10000, 1)


RULE_T = {}
for k, u in (("defence_ebit", 1), ("auto_ebit", 1), ("sales", 1), ("ebit_margin", 10), ("defence_backlog", 1)):
    vals = {y: rt_value(k, r) for y, r in RAW[k].items()}
    s = sorted(vals.values())
    assert len(s) % 2 == 1
    med, rd = s[len(s) // 2], lambda x: math.floor(x / u + 0.5) * u
    RULE_T[k] = {"unit": u, "lower_is_better": False, "raw": RAW[k], "values": vals,
                 "thresholds": {"BEAR": rd(s[0] + s[0] - med), "BASE": rd(s[0]), "BULL": rd(med), "XBULL": rd(s[-1])}}

# ── FY2002: the gain on Heimann Systems; the one-off items of the years kept ──
quote("RM2", "by the high gain of €246 million from the divestment")
quote("RM2", "of Heimann Systems. The Automotive sector ratch-")
quote("RM1", "Group earnings (after minority interests)                                                            21                     246")
EXCLUDED = {"2002": {"source": "RM2", "note": ("€6.81 as reported, on group earnings after minorities of €246 million that hold a gain of €246 million on the sale of Heimann Systems; "
                                               "the company's adjusted €1.83 is for the preference share and before goodwill amortization, so it does not exclude only one-offs")}}
quote("RM2", "from €1.83 to €2.85 . Adjusted EpS per preferred")
one_off = {}
for y, sid, a, b in (("2003", "RM2", 204, 223), ("2004", "RM4", 217, 224), ("2005", "RM4", 225, 245), ("2006", "RM5", 215, 222), ("2007", "RM9", 270, 269), ("2008", "RM14", 246, 262)):
    if y == "2003":
        quote(sid, "improved from €213 million in 2002 to €223 million")
    else:
        find(sid, r"Adjusted EBIT(?: € million)?", [b, 245] if y == "2004" else [{"2005": 224, "2006": 245, "2007": 222, "2008": 269}[y], b])
    net = {**T["RM9"]["net"], **T["RM14"]["net"]}[y]
    one_off[y] = {"ebit_m": float(a), "adjusted_ebit_m": float(b), "net_items_m": float(a - b), "net_income_m": net, "source": sid}
    assert E.get(y, {**T["RM9"]["ebit"], **T["RM14"]["ebit"]}[y]) == a and abs(a - b) < 0.5 * net       # neither the AAPL FY2002 test nor its mirror is met

# ── the reports' own cumulative figures: [this year, the year before] ──
P_ = {}
IND = r"(?:Net sales|Sales)"
ORDER = {"RM6": 0, "RM7": 0, "RM8": 0, "RM10": 0, "RM11": 1, "RM13": 1, "RM15": 1, "RM18": 1, "RM19": 1}      # 1: Defence is printed before Automotive
swap = lambda v: [v[1], v[0]]
for sid, dfirst in ORDER.items():
    tab = next(i for i, l in enumerate(text(sid).splitlines()) if "Rheinmetall indicators" in l)

    def ind(lab):
        for l in text(sid).splitlines()[tab:tab + 32]:
            m = re.match(rf"\s*(?:{lab})(?=\s)", l)
            if m:
                x = re.sub(r"[+–]\s?[\d.,]+\s*$", "", l[m.end():])
                v = [num(t) for t in re.findall(rf"(?<!\S)(?:{NUM})(?!\S)", x)]
                quote(sid, l.strip())
                assert len(v) >= 2, (sid, lab, v)
                return swap(v[-2:])
        raise AssertionError((sid, lab))
    seg = {}
    for k, lab in (("sales", "Sales"), ("ebit", "EBIT")):
        v = row(sid, lab, 8)
        a, d = (v[2:4], v[0:2]) if dfirst else (v[0:2], v[2:4])
        assert abs((v[0] + v[2] + v[4]) - v[6]) <= 1 and abs((v[1] + v[3] + v[5]) - v[7]) <= 1, (sid, v)
        seg[k] = (swap(d), swap(a), swap(v[6:8]))
    tot = {"sales_m": ind(IND), "ebit_m": ind("EBIT"), "ebt_m": ind("EBT"), "net_m": ind(r"(?:Group net income/\(loss\)|Net income/\(loss\)|Net income)"),
           "eps": ind(r"Earnings per share(?: \(EpS\) in €| \(€\))")}
    assert seg["sales"][2] == tot["sales_m"] and seg["ebit"][2] == tot["ebit_m"], (sid, seg, tot)
    # the group's rows hold a change column or a third year, or stand first; the two sectors' own rows are the last two with two figures
    bl = [v for _, v in rows(sid, r"Order backlog \([A-Z][a-z]+\.? ?\d\d\)", 2)][-2:]
    for b in bl:
        find(sid, r"Order backlog \([A-Z][a-z]+\.? ?\d\d\)", b)
    P_[sid] = {**tot, "df_sales_m": seg["sales"][0], "df_ebit_m": seg["ebit"][0], "au_sales_m": seg["sales"][1], "au_ebit_m": seg["ebit"][1],
               "backlog_m": swap(bl[0] if dfirst else bl[1])}
    assert max(bl[0 if dfirst else 1]) > 1000 > max(bl[1 if dfirst else 0]), (sid, bl)
for sid, y, dfirst in (("RM9", 2007, 0), ("RM14", 2008, 1)):
    t, y0, y1 = T[sid], str(y - 1), str(y)
    e = row(sid, "EBIT" if dfirst else "Segment EBIT", 8, skip=1)
    b = row(sid, r"Order backlog \((?:Dec\. 31|as of 12/31)\)", 8)
    a = row(sid, "EBT", 8)
    if dfirst:
        s = [row(sid, lab, 12)[-2:] for lab in ("Defence", "Automotive")]
    else:
        s = [find(sid, "Sales", [1445, 1757]), find(sid, "Sales", [2181, 2249])]
    i, j = (0, 2) if dfirst else (2, 0)
    assert [e[6], e[7]] == [t["ebit"][y0], t["ebit"][y1]] and [a[6], a[7]] == [t["ebt"][y0], t["ebt"][y1]]
    P_[sid] = {**{k + "_m": [t[k][y1], t[k][y0]] for k in ("sales", "ebit", "ebt", "net")}, "eps": [t["eps"][y1], t["eps"][y0]],
               "df_sales_m": swap(s[0]), "df_ebit_m": swap(e[i:i + 2]), "au_sales_m": swap(s[1]), "au_ebit_m": swap(e[j:j + 2]), "backlog_m": swap(b[i:i + 2])}

CALL = {"RM7": ("Q2 2007", 2007, 2, "RM6", "Q3 2007 print (November 12, 2007)", "six months"), "RM8": ("Q3 2007", 2007, 3, "RM7", "Q4 2007 print (March 2008)", "nine months"),
        "RM9": ("Q4 2007", 2007, 4, "RM8", "Q1 2008 print (May 5, 2008)", "year"), "RM10": ("Q1 2008", 2008, 1, None, "Q2 2008 print (August 12, 2008)", "three months"),
        "RM11": ("Q2 2008", 2008, 2, "RM10", "Q3 2008 print (November 5, 2008)", "six months"), "RM13": ("Q3 2008", 2008, 3, "RM11", "Q4 2008 print (March 25, 2009)", "nine months"),
        "RM14": ("Q4 2008", 2008, 4, "RM13", "Q1 2009 print (May 8, 2009)", "year"), "RM15": ("Q1 2009", 2009, 1, None, "Q2 2009 print (August 13, 2009)", "three months"),
        "RM18": ("Q2 2009", 2009, 2, "RM15", "Q3 2009 print (November 10, 2009)", "six months"), "RM19": ("Q3 2009", 2009, 3, "RM18", "Q4 2009 print (March 23, 2010)", "nine months")}
quote("RM10", "the prospects for 2008 announced on March 19, 2008")          # confirms the day of the Annual Report 2007
quote("RM10", "August 12, 2008                   Report on H1/2008")
quote("RM11", "November 5, 2008                  Report on 3Q/2008")
quote("RM9", "May 5, 2008")
quote("RM14", "May 8, 2009")
quote("RM15", "August 13, 2009       Report on Q2/2009")
quote("RM18", "November 10, 2009                 Report on Q3/2009")
quote("RM19", "March 23, 2010                    Annual report 2009")
# the quarter's own figures where the report prints them (statement of income): sales and earnings per share, the year before first
QCOL = {sid: {"sales": [v for _, v in rows(sid, IND, 2)],
              "eps": [v for _, v in rows(sid, r"Earnings per share(?: in €)? \(basic/diluted\)(?: in €)?", 2)]} for sid in ("RM7", "RM8", "RM11", "RM13", "RM18", "RM19")}
SH = {"RM7": (36 - 0.960244, "the portfolio comprised 960,244 treasury shares"), "RM8": (36 - 1.051417, "portfolio comprised 1,051,417 treasury shares"),
      "RM10": (36 - 1.476090, "the portfolio comprised 1,476,090 treasury")}
W = r"Weighted number of shares \(million\)"
PRINTS = []
FLOW = ("sales_m", "ebit_m", "ebt_m", "net_m", "df_sales_m", "df_ebit_m", "au_sales_m", "au_ebit_m")
for sid, (q, fy, n, less, nxt, period) in CALL.items():
    c, l = P_[sid], P_[less] if less else None
    raw = {k: [c[k][i] - (l[k][i] if l else 0.0) for i in (0, 1)] for k in FLOW}
    raw["backlog_m"] = c["backlog_m"]
    raw["period"] = {k: c[k] for k in FLOW}
    raw["less"] = {k: l[k] for k in FLOW} if l else None
    eps = [round(c["eps"][i] - (l["eps"][i] if l else 0.0), 2) for i in (0, 1)]
    how = "as printed"
    if sid in QCOL:                                    # the report prints the quarter's own column: sales agree to €1M, EPS is taken from it
        s_ = [r for r in QCOL[sid]["sales"] if abs(r[1] - raw["sales_m"][0]) <= 1 and abs(r[0] - raw["sales_m"][1]) <= 1]
        e_ = [r for r in QCOL[sid]["eps"] if swap(r) != c["eps"] and abs(r[1] - eps[0]) <= 0.081 and abs(r[0] - eps[1]) <= 0.021]      # 0.08: the new shares of July 2009
        assert s_ and e_, (q, raw["sales_m"], eps, QCOL[sid])
        find(sid, IND, s_[0]), find(sid, "Earnings per share", e_[0])
        eps = swap(e_[0])
    elif less:
        how = "the year less nine months"
    if sid in SH:
        shares, basis = SH[sid][0], "shares outstanding at the quarter's end (36,000,000 less treasury shares)"
        quote(sid, SH[sid][1])
    elif sid in ("RM9", "RM14"):
        shares = row(sid, r"Number of common shares million" if sid == "RM9" else r"Weighted number of shares million", 2)[1]
        basis = "weighted average of the year"
    elif sid == "RM15":
        shares, basis = row(sid, W, 2)[1], "weighted average of the quarter"
    else:
        shares, basis = row(sid, W, 4)[1], "weighted average of the quarter"
    m = [raw["ebit_m"][i] / raw["sales_m"][i] * 100 for i in (0, 1)]
    t = [raw["ebt_m"][i] / raw["sales_m"][i] * 100 for i in (0, 1)]
    g = pct(*raw["sales_m"])
    PRINTS.append({
        "quarter": q, "fy": fy, "q": n, "published": PUB[sid], "source": sid, "less_source": less, "release": f"released {DOCS[sid][2]}",
        "release_time": "released the trading day before: public by that day's Xetra close", "raw": raw,
        "sales_b": round(raw["sales_m"][0] / 1000, 3), "sales_pct": g, "df_pct": pct(*raw["df_ebit_m"]), "au_pct": pct(*raw["au_ebit_m"]),
        "bl_pct": pct(*raw["backlog_m"]), "ebit_margin": round(m[0], 2), "ebit_margin_bp": round((m[0] - m[1]) * 100, 1),
        "pretax_margin": round(t[0], 2), "pretax_margin_bp": round((t[0] - t[1]) * 100, 1), "eps_q": eps[0], "eps_q_prior": eps[1], "eps_how": how,
        "shares_m": round(shares, 3), "shares_basis": basis, "lc_pct": g,
        "lc_note": f"sales {g:+.1f}% as reported (the report states no currency effect for the group)",
        "factors_note": (f"Defence sales {pct(*raw['df_sales_m']):+.1f}%, Automotive {pct(*raw['au_sales_m']):+.1f}%"
                         + (f"; the quarter is the {period} less the {'nine' if n == 4 else 'six' if n == 3 else 'three'} months before" if less else "")),
        "next_print": nxt})

# ── the annual vintages ──
quote("RM3", "Number of common shares                                                                           18.00 million   18.00 million")
quote("RM3", "Number of preferred shares                                                                        18.00 million   17.95 million")
quote("RM5", "Number of common shares                                                          35.35 million   35.08 million")
SHARES = {"2003": 36.0, "2004": 35.95, "2005": 35.35, "2006": 35.08, "2007": row("RM9", r"Number of common shares million", 2)[1],
          "2008": row("RM14", r"Weighted number of shares million", 2)[1]}
assert row("RM9", r"Number of common shares million", 2)[0] == 35.08
DUR = "; DURABLE: the report does not call Rheinmetall's own business cyclical (CYCLICAL needs the company's own word for it), so the kind is the label only"
WHY = {
    "RM5": ("'" + said("RM5", "Defence’s divisions as such are not directly dependent on the shape of the economy.") + "' For Automotive, '"
            + said("RM5", "Growing globalization and enhanced market transparency might result in a dependence on individual|customers, unexpected changes in demand structure, fiercer competition, and rising price pressure.")
            + "' (Annual Report 2006)" + DUR),
    "RM9": ("'" + said("RM9", "Defence’s divisions as such are not directly dependent on the shape of the economy.") + "' '"
            + said("RM9", "The market conditions in the automotive industry and business development of this sector have a crucial bear=|ing on the Automotive sector’s sales and earnings.")
            + "' (Annual Report 2007)" + DUR),
    "RM14": ("'" + said("RM14", "Defence’s business areas are not directly dependent on the state of the economy.") + "' '"
             + said("RM14", "The automotive industry|climate and the way this industry develops, have a major impact on the Kolbenschmidt Pierburg Group, its|sales and profitability.")
             + "' (Annual Report 2008)" + DUR)}
for sid in ("RM9", "RM14"):
    assert not re.search(r"cyclic", text(sid), re.I), sid
assert [m.group(0) for m in re.finditer(r"cyclic\w+", text("RM5"))] == ["cyclicity", "cyclical"]          # of Defence's cash requirements within a year
quote("RM5", "the cyclical volatility of Defence’s cash requirements during the year must be covered throughout.")
CASH = {"RM5": ("Rheinmetall held 986,364 treasury shares at the end of 2006, 844,981 a year earlier", 197),
        "RM9": ("Rheinmetall held 1,051,417 treasury shares at the end of 2007 and 1,476,090 by February 22, 2008", 163),
        "RM14": ("Rheinmetall spent €39 million on its own shares in 2008 and held 1,607,928 at the end of the year", 203)}
quote("RM9", "2007, Rheinmetall AG held 1,051,417 shares of treasury stock (up from 986,364 a year ago)")
quote("RM9", "Rheinmetall AG held 1,476,090 treasury shares, equivalent to 4.1003 percent of the capital stock.")
quote("RM5", "844,981), repurchased at a total cost of €42 million")
quote("RM14", "Repurchase of treasury stock                                                                              (7)    (39)")
quote("RM14", "the portfolio of treasury stock amounted to 1,607,928 shares (up from 1,051,417)")
quote("RM5", "Deducting cash and cash equivalents of a total €197 million")
assert row("RM9", "Cash and cash equivalents", 2)[1] == 163 and row("RM14", "Cash and cash equivalents", 2)[1] == 203
DIV = {"RM5": (1.00, "to distribute a cash dividend of €1.00 per share."), "RM9": (1.30, "to distribute a cash dividend of €1.30 per share."),
       "RM14": (1.30, "to distribute a cash dividend of €1.30 per share.")}


def vintage(sid, y, srcs):
    t, y1, y0 = T[sid], str(y), str(y - 1)
    ys = [str(k) for k in range(2003, y + 1)]
    pick = lambda k: {q: next(T[s][k][q] for s in ("RM14", "RM9", "RM5") if PUB[s] <= PUB[sid] and q in T[s][k]) for q in ys}      # a year from the latest report that prints it
    ocf = row(sid, r"Net cash provided by operating activities(?: ?1\))?", 2)[1]
    add = row(sid, r"Cash outflow for additions to tangible/intangible assets and investment properties", 2)[1]
    tax = -row(sid, "Income taxes", 2)[1]
    quote(sid, DIV[sid][1])
    if sid == "RM5":
        d, a, db, ds, as_ = [111, 97], [113, 146], [2819, 2565], [1445, 1401], [2181, 2050]
        find(sid, "Sales", [2050, 2181]), find(sid, "Sales", [1401, 1445])
    else:
        d, a, db, ds, as_ = (P_[sid][k] for k in ("df_ebit_m", "au_ebit_m", "backlog_m", "df_sales_m", "au_sales_m"))
    n = f"Annual Report {y}"
    assert abs(ds[0] + as_[0] - t["sales"][y1]) <= 3
    return {"published": PUB[sid], "sources": srcs, "company": "Rheinmetall Aktiengesellschaft", "exchange": "Xetra", "listed_symbol": "RHM", "fy_label": f"FY{yy(y)}",
            "business_line": "defence technology and automotive components",
            "eps_normalized": pick("eps"), "excluded_years": {}, "history_start": "2003", "excluded_before_start": EXCLUDED,
            "revenue_eur_b": {k: round(v / 1000, 3) for k, v in pick("sales").items()}, "revenue_label": "sales", "shares_m": {k: SHARES[k] for k in ys},
            "prev_fy_pretax_margin": round(t["ebt"][y1] / t["sales"][y1] * 100, 2),
            "prev_fy_pretax_margin_note": f"FY{yy(y)} EBT €{t['ebt'][y1]:,.0f}M / sales €{t['sales'][y1]:,.0f}M ({n})",
            "prev_fy_ebit_margin": round(t["ebit"][y1] / t["sales"][y1] * 100, 2), "prev_fy_sales_growth": pct(t["sales"][y1], t["sales"][y0]),
            "prev_fy_df_pct": pct(*d), "prev_fy_au_pct": pct(*a), "prev_fy_bl_pct": pct(*db),
            "tax_rate": round(tax / t["ebt"][y1], 4), "tax_note": f"FY{yy(y)} income taxes €{tax:,.0f}M / EBT €{t['ebt'][y1]:,.0f}M ({n})",
            "fcf_label": f"FY{yy(y)}", "fcf_m": ocf + add, "fcf_note": f"net cash provided by operating activities €{ocf:,.0f}M less additions to tangible and intangible assets €{-add:,.0f}M",
            "cash_m": CASH[sid][1], "dividend_annual": DIV[sid][0], "dividend_note": f"the FY{y} dividend proposed to the annual general meeting ({n})",
            "cash_return_text": CASH[sid][0], "groups": sorted([["Automotive", as_[0] / 1000, pct(*as_)], ["Defence", ds[0] / 1000, pct(*ds)]], key=lambda x: -x[1]),
            "groups_basis": f"FY{yy(y)} sales by sector ({n})", "why": WHY[sid], "pe_window_start": "2003-01-01",
            "normalization": ("reported earnings per share of the ordinary share, undiluted equals diluted, IFRS; the history starts with 2003: 2002 is excluded and, not being "
                              "the latest year, takes the years before it: " + EXCLUDED["2002"]["note"])}


VINTAGES = [vintage("RM5", 2006, ["RM2", "RM3", "RM5"]), vintage("RM9", 2007, ["RM2", "RM3", "RM5", "RM9"]), vintage("RM14", 2008, ["RM2", "RM3", "RM5", "RM9", "RM14"])]
assert VINTAGES[0]["eps_normalized"] == {"2003": 1.72, "2004": 2.64, "2005": 3.19, "2006": 3.41}

# ── outlooks: one gives group sales (2007), the rest are words, EBIT figures or sector figures ──
g07 = said("RM8", "For all of 2007, the Rheinmetall Group predicts a sales advance of 10 percent to around €4 billion")
G_ = lambda fy, sid, doc, words, **k: {"fy": fy, "published": PUB[sid], "source": sid, "doc": doc, "words": words, **k}
AUTO = "the Automotive sector foresees for all of 2009 a sales "
GUIDES = [
    G_(2007, "RM8", "report on 3Q/2007", said("RM8", "Rheinmetall is looking to a strong improvement in the region of €250–|€260 million.") + " (EBIT)", sales_b=4.0,
       sales_growth=pct(4000.0, T["RM5"]["sales"]["2006"]), sales_quote=g07, sales_word="around"),
    G_(2008, "RM9", "Annual Report 2007", said("RM9", "Rheinmetall predicts in view of the economic and industry outlook outlined further organic|sales growth and an EBIT of between €280 million and €290 million.")),
    G_(2008, "RM10", "report on Q1/2008", said("RM10", "Rheinmetall still expects to show|organic growth within the Group and an EBIT of between €280 million and €290 million.")),
    G_(2008, "RM11", "report on H1/2008", said("RM11", "the Group’s EBIT of|between €280 million and €290 million budgeted for all of 2008 can be reconfirmed.")),
    G_(2008, "RM12", "ad hoc release of 2008-10-23", said("RM12", "Rheinmetall AG no longer expects its Automotive sector to be in line with its sales and EBIT forecasts for 2008.") + " "
       + said("RM12", "For the Rheinmetall Group’s consolidated earnings, this means an EBIT between €250 million and €260 million")),
    G_(2008, "RM13", "report on 3Q/2008", said("RM13", "together yielding a revised|consolidated EBIT of between €250 million and €260 million (instead of €280 million to €290 million).")),
    G_(2009, "RM14", "Annual Report 2008", said("RM14", "it is budgeting sales of €1.9 billion and an EBIT margin of 10 percent.") + " (Defence) "
       + said("RM14", "For Rheinmetall’s Automotive sector, it is not currently possible to reliably predict the course of fiscal 2009")),
    G_(2009, "RM15", "report on Q1/2009", said("RM15", "sales of €1.9 billion accompanied by|an EBIT margin of 10 percent.") + " (Defence) "
       + said("RM15", AUTO + "|plunge of €500 million from the 2008 level, which would produce an operating loss of €80 million")),
    G_(2009, "RM18", "report on H1/2009", said("RM18", "sales of €1.9 billion accompanied by|an EBIT margin of at least 10 percent.") + " (Defence) "
       + said("RM18", AUTO + "|decline of €500 million from the 2008 level, which would produce an operating loss of €80 million")),
    G_(2009, "RM19", "report on 3Q/2009", said("RM19", "sales of €1.9 billion accompanied by|an EBIT margin of at least 10 percent.") + " (Defence) "
       + said("RM19", AUTO + "contraction|of €500 million from the 2008 level.")),
]

# ── the capital increase of July 2009: text only (shares outstanding enter no rule input) ──
quote("RM16", "issuing 3,599,000 new ordinary bearer shares")
quote("RM16", "Rheinmetall confirms its May 2009 guidance")
quote("RM17", "have been placed with institutional investors in an accelerated bookbuilding offering for EUR 29.00 per new share.")
quote("RM17", "gross proceeds of approx. EUR 104.4 million")
EVENTS = [{"published": PUB["RM16"], "source": "RM16", "text": "resolved on July 6, 2009 to issue 3,599,000 new shares for cash"},
          {"published": PUB["RM17"], "source": "RM17", "text": "placed 3,599,000 new shares at €29.00 in July 2009, for about €104.4 million"}]

# ── prices: Yahoo's series is the ordinary share ──
PX = {}
for y in range(2003, 2009):
    cl = [c for d, c in CLOSES.items() if d[:4] == str(y)]
    PX[str(y)] = [round(max(cl), 2), round(min(cl), 2), round(cl[-1], 2)]
for sid in ("RM9", "RM14"):
    v = [row(sid, rf"Stock price, annual {k}\s+€", 5) for k in ("high", "low", "closing")]
    for i, y in enumerate(FIVE[sid]):
        assert PX[str(y)] == [x[i] for x in v], (sid, y, PX[str(y)], [x[i] for x in v])
quote("RM2", "low was €12.45 on February 13, 2003, its year high")
quote("RM2", "The common stock advanced to €23.01 at December")
quote("RM4", "price of €38.34, preferred shares climbed 9 percent to €41.65 by June 24, 2005, when this class")
assert (CLOSES["2003-02-13"], CLOSES["2003-11-11"]) == (min(c for d, c in CLOSES.items() if d[:4] == "2003"), max(c for d, c in CLOSES.items() if d[:4] == "2003"))
assert abs(CLOSES["2005-06-24"] - 41.54) < 0.005                    # the preference share's last close was 41.65: another line
PRICE = {"yahoo_symbol": "RHM.DE", "sources": ["RM2", "RM9", "RM14"], "yearly_close_high_low_last": PX,
         "note": ("each year's highest, lowest and last Xetra close of the ordinary share as the annual reports 2007 and 2008 print them; Yahoo's closes on the days with volume give "
                  "them to the cent. The preference share (last traded 2005-06-24, then converted one for one) is not Yahoo's line. Rows without volume repeat the last close "
                  "on days Xetra was closed and are dropped")}

FACTS = {"_doc_2008_2009": ("Rheinmetall (Xetra: RHM) 2008-2009, generated by retro/generators/rhm/gen_rhm.py from Rheinmetall's own reports (retro/README.md, 'RHM'). "
                            "Method r2. Do not edit by hand."),
         "ticker": "RHM", "listed_on": "https://www.rheinmetall.com/en/investor-relations/publications/ad-hoc-announcements", "sources": SOURCES,
         "history_vintages": VINTAGES, "prints": PRINTS, "guides": GUIDES, "dividends": [], "events": [], "capital_events": EVENTS, "company_names": [], "splits": [],
         "distributions": [], "one_off_tests": one_off, "rule_t": RULE_T, "price_basis": PRICE}
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    print("identical" if open(OUT, encoding="utf-8").read() == out else "DIFFERS", n, "strings")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    with open(os.path.join(D, "checklist_rhm.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
    print(OUT, len(PRINTS), "prints", len(VINTAGES), "vintages", n, "strings")
    for k, r in RULE_T.items():
        print(k, list(r["values"].values()), tuple(r["thresholds"].values()))
    for p in PRINTS:
        print(p["quarter"], p["published"], *(p[k] for k in ("sales_b", "sales_pct", "df_pct", "au_pct", "bl_pct", "ebit_margin", "ebit_margin_bp", "pretax_margin", "eps_q", "eps_q_prior", "shares_m")))
