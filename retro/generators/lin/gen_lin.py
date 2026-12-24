#!/usr/bin/env python3
"""Generate retro/facts/LIN.json (2008-2009) from Praxair, Inc.'s own filings (edgar.py's converted documents).

LIN is the series key; in this range the company is Praxair, Inc. (NYSE: PX, CIK 884905). Every raw figure is read from its own
filing by the label of its row (after an anchor that names the table); the matched text is kept in the fact and written to the
verbatim checklist. Every rate, margin, change and rule-T value is computed, never typed; every quoted sentence is asserted present
in its own filing. Only filings accepted on or before 2009-12-31 are read. The downloads (keep them outside the repo):

    python3 retro/tools/edgar.py index 884905 <dir>
    python3 retro/tools/edgar.py fetch 884905 <dir> --from 1996-01-01 --to 2006-09-30 --forms 10-K 10-K405
    python3 retro/tools/edgar.py fetch 884905 <dir> --from 2005-10-01 --to 2010-02-28 --forms 8-K 10-Q 10-K

    python3 -I retro/generators/lin/gen_lin.py --filings <dir> [--out retro/facts/LIN.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_lin.json

(The fetch reaches 2010-02-28 only so the listing is complete; nothing accepted after 2009-12-31 is read.)
A later range extends this file with its own generator, which reads this one's LIN.json and appends to it (the MMM encoding).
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
CIK = 884905
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("LIN")
off = chart["meta"]["gmtoffset"]
CLOSE = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): c
         for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None}
TDAYS = sorted(CLOSE)
CHECK, TEXT = {}, {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = re.sub(r"\s+", " ", fh.read())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    s = re.sub(r"\s+", " ", s)
    assert s in text(p), (os.path.basename(p), s[:140])
    CHECK.setdefault(p, []).append(s)
    return s


NUM = r"\(?\d[\d,]*(?:\.\d+)?(?: ?\))?|\(?\.\d+\)?|—|--|-(?![\w-])"
SEP = r"(?:[\s|$%]|\) ?%?)*"


def num(t):
    t = t.replace(",", "").replace(" ", "")
    if t in ("—", "--", "-"):
        return 0.0
    return -float(t.strip("()")) if t.startswith("(") else float(t.rstrip(")"))


def row(p, label, n, *anchors):
    """The first `label` (a regex) followed by at least n figures, after each of `anchors` in turn; returns (figures, the text)."""
    t, i = text(p), 0
    for a in anchors:
        if isinstance(a, int):                       # a position in the text (a table found by its own test)
            i = a
            continue
        m = re.compile(a).search(t, i)
        assert m, (os.path.basename(p), "no anchor", a)
        i = m.end()
    m = re.compile(r"(?<![\w-])" + label + r"(?: ?\([a-z](?:,[a-z])*\))*" + (SEP + f"({NUM})") * n).search(t, i)
    assert m, (os.path.basename(p), label, n, anchors)
    CHECK.setdefault(p, []).append(m.group(0))
    return [num(x) for x in m.groups()[-n:]], m.group(0)


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day; a
    time of midnight ET (EDGAR gives the date only, before 2003) counts as before the open."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) == (0, 0):
        day, when = r[0], f"filed {r[0]} (EDGAR gives the filing date only; counted as before the open)"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert day <= CUT
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


half_up = lambda x, u=1: math.floor(x / u + 0.5) * u
pct2 = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── sources: the 10-Ks (the annual report is exhibit 13 to FY2007, the 10-K itself from FY2008) and the earnings releases ──
TK = {1997: ("PX1", "0000884905-98-000003", "EX-13.01__5"), 1998: ("PX2", "0000950159-99-000053", "EX-13__4"),
      1999: ("PX3", "0000950159-00-000090", "EX-13.01__3"), 2000: ("PX4", "0000950159-01-000163", "EX-13.01__0004.txt"),
      2001: ("PX5", "0000950159-02-000161", "EX-13__exhibit13.txt"), 2002: ("PX6", "0000950159-03-000198", "EX-13__exhibit13.txt"),
      2003: ("PX7", "0000950159-04-000258", "EX-13__ex13.rows.txt"), 2004: ("PX8", "0000884905-05-000075", "EX-13.1__*.rows.txt"),
      2005: ("PX9", "0000884905-06-000030", "EX-13.1__*.rows.txt"), 2006: ("PX10", "0001193125-07-042590", "EX-13.01__*.rows.txt"),
      2007: ("PX11", "0001193125-08-039697", "EX-13.01__*.rows.txt"), 2008: ("PX12", "0001193125-09-037218", "10-K__*.rows.txt")}
TK_SUPPORTS = {
    1997: "1996 and 1997 diluted EPS before special charges",
    1998: "read for the 1998 results; no figure is taken from it",
    1999: "rule T: 1999's sales growth without currency",
    2000: "rule T: 1997's sales, operating margin and return on capital changes",
    2001: "rule T: the 1998-2001 operating margin, the 1998-2000 return on capital, 1998's sales; 1997 sales and diluted shares",
    2002: "rule T: 2002's operating margin and sales without currency, 1999's sales; 1998 sales, diluted EPS and diluted shares",
    2003: "rule T: 2003's sales without currency, 2000's sales; 1999 sales, diluted EPS and diluted shares; the 2003 stock split",
    2004: "rule T: 2004's sales without currency, 2001's sales and return on capital; 2000 sales, diluted EPS and diluted shares",
    2005: "rule T: 2005's sales without currency, 2002's sales and return on capital; 2001 sales, diluted EPS and diluted shares",
    2006: "history vintage FY2006; rule T: 2003-2006 sales, operating margin and return on capital",
    2007: "history vintage FY2007", 2008: "history vintage FY2008"}
D, SID = {}, {}
for y, (sid, acc, pat) in TK.items():
    D[y] = path(acc, pat)
    SID[y] = src(sid, acc, f"Praxair, Inc. FY{y} {ROWS[acc][2]}", TK_SUPPORTS[y])
K = {y: path(TK[y][1], "10-K__*.rows.txt") for y in (2006, 2007, 2008)}     # the 10-K body (Items 1, 1A, 5)
REL = {"Q4 2005": ("PX13", "0001157523-06-000590"), "Q4 2006": ("PX14", "0001157523-07-000539"),
       "Q1 2007": ("PX15", "0001157523-07-004003"), "Q2 2007": ("PX16", "0001157523-07-007172"),
       "Q3 2007": ("PX17", "0001157523-07-010138"), "Q4 2007": ("PX18", "0001157523-08-000457"),
       "Q1 2008": ("PX19", "0001157523-08-003154"), "Q2 2008": ("PX20", "0001157523-08-005749"),
       "Q3 2008": ("PX21", "0001157523-08-008494"), "Q4 2008": ("PX22", "0001157523-09-000544"),
       "Q1 2009": ("PX23", "0001157523-09-003114"), "Q2 2009": ("PX24", "0001157523-09-005256"),
       "Q3 2009": ("PX25", "0001157523-09-007308")}
RP = {}
for q, (sid, acc) in REL.items():
    hits = glob.glob(os.path.join(SP, "eightk", acc, "EX-99*.rows.txt")) or glob.glob(os.path.join(SP, "eightk", acc, "EX-99*.txt"))
    assert len(hits) == 1, (q, hits)
    RP[q] = hits[0]
    src(sid, acc, f"Praxair {q} earnings release (8-K Item 2.02, exhibit 99)",
        "2005 diluted EPS excluding the third quarter's income tax charge" if q == "Q4 2005" else
        f"the {q} print: the statement of income, the currency effect on sales, the company's adjusted figures, the return on "
        "capital by quarter, the outlook")
OUT = path("0001193125-08-251035", "EX-99*.rows.txt")
src("PX26", "0001193125-08-251035", "Praxair 8-K of 2008-12-10 (Items 2.05 and 7.01, exhibit 99: actions in response to the slowdown)",
    "the reduced EPS guidance for the fourth quarter and full year of 2008")

# ── the annual figures: each year from the latest 10-K whose five-year summary covers it ──
TAB = {}                                            # filing year -> {measure: {year: value}}, and the row texts
EPSROW = {2001: 2.64, 2002: 3.33, 2003: 1.77, 2004: 2.10, 2005: 2.22, 2006: 3.00, 2007: 3.62, 2008: 3.80}


def five(f):
    """A 10-K's five years: sales, operating profit, diluted EPS before the cumulative effect, diluted shares (thousands)."""
    p = D[f]
    t = text(p)
    # the summary is the last occurrence of the heading that a year line follows
    starts = [m.start() for m in re.finditer(r"(?i)five-year financial summary", t)
              if re.search(rf"{f}(?: ?\([a-z]\))?[\s|]+(?:\([a-z]\)[\s|]+)?{f - 1}", t[m.start():m.start() + 420])]
    assert starts, (f, "no five-year summary")
    anchor = starts[-1]
    g = {}
    g["sales"], r1 = row(p, "Sales", 5, anchor)
    g["op"], r2 = row(p, "Operating profit", 5, anchor)
    dil = r"Diluted earnings per share:"
    lab = r"(?:Income before cumulative effect of (?:accounting changes|change in accounting principle)|Net income)"
    if f >= 2007:                                   # one line: no cumulative effect in the summary's last years is needed here
        try:
            g["eps"], r3 = row(p, lab, 5, anchor, dil)
        except AssertionError:
            g["eps"], r3 = row(p, r"Diluted earnings per share", 5, anchor)
    else:
        g["eps"], r3 = row(p, lab, 5, anchor, dil)
    g["sh"], r4 = row(p, r"Diluted shares outstanding", 5, anchor)
    TAB[f] = {k: {f - i: v[i] for i in range(5)} for k, v in g.items()}
    TAB[f]["rows"] = dict(sales=r1, op=r2, eps=r3, sh=r4)
    TAB[f]["anchor"] = anchor


for f in range(2000, 2009):
    five(f)
for f, e in EPSROW.items():
    assert TAB[f]["eps"][f] == e, (f, TAB[f]["eps"])
latest = lambda y, last: max(f for f in TAB if f <= last and y in TAB[f]["sales"])

# ── EPS: diluted EPS before the cumulative effects of accounting changes, each year from the latest filing that reports it, at the
# company's figure excluding only one-offs where a filing prints it (the ACN rule). FY2000 ($0.73 a share of repositioning and special
# charges) and FY2001 ($0.35 of restructuring) stay as reported: no filing prints EPS without only those items (the 'adjusted net
# income' of the FY2001 10-K also leaves out goodwill amortization, a recurring cost), and a figure is not derived. FY1998's
# special charge and special tax credit are $0.11 each and offset. ──
_a, _ = row(D[1997], r"1997", 1, r"Diluted earnings per share\*")
_b, _ = row(D[1997], r"1996", 1, r"Diluted earnings per share\*")
quote(D[1997], "++Before special charges")
_c, _ = row(RP["Q4 2005"], r"earnings per share", 4, r"Adjusted diluted")
assert (_a, _b, _c) == ([2.57], [2.11], [0.61, 0.67, 2.50, 2.10])
quote(RP["Q4 2005"], "adjusted for an income tax charge taken in the third quarter was $2.50 per")
EPS_CO = {1997: (2.57, "PX1", "$2.57 before special charges (the FY1997 10-K; $2.53 with them)"),
          2005: (2.50, "PX13", "$2.50 without the third quarter's income tax charge (the Q4 2005 release; $2.22 with it)")}
quote(D[2000], "repositioning and special charges")
quote(D[2001], "Adjusted net income amounts are before the cumulative effect of accounting changes, exclude special items in (a) above "
               "and exclude goodwill amortization.")
_d, _dt = row(RP["Q4 2008"], r"Adjusted diluted EPS", 3, r"Reported diluted EPS")
assert _d == [4.20, 1.01, 0.99]
EPS_CO[2008] = (4.20, "PX22", "$4.20 excluding the fourth quarter's cost reduction program and other charges ($0.37) and the first "
                              "quarter's pension settlement charge ($0.03) (the Q4 2008 release; $3.80 with them)")
PUB = lambda sid: SOURCES[sid]["published"]


def hist(last):
    eps, es, rev, rs, sh, ss = {}, {}, {}, {}, {}, {}
    for y in range(last - 9, last + 1):
        f = latest(y, last)
        rev[y], rs[y] = TAB[f]["sales"][y], SID[f]
        sh[y], ss[y] = round(TAB[f]["sh"][y] / 1000, 3), SID[f]
        eps[y], es[y] = EPS_CO[y][:2] if y in EPS_CO else (TAB[f]["eps"][y], SID[f])
    return eps, es, rev, rs, sh, ss


# ── rule T over 1997-2006 (the decade of the vintage public on 2008-01-04): each annual change from the latest filing published by
# then that tabulates both years ──
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}}
      for k, u in (("lc", 1), ("eps", 1), ("sales", 1), ("op_margin", 10), ("roc", 10))}


def rt(k, y, sid, value, raw):
    RT[k]["values"][str(y)] = value
    RT[k]["raw"][str(y)] = {"source": sid, **raw}


for y in range(1997, 2007):
    f = max(f for f in TAB if f <= 2006 and y in TAB[f]["sales"] and y - 1 in TAB[f]["sales"])
    a, b = TAB[f]["sales"][y - 1], TAB[f]["sales"][y]
    rt("sales", y, SID[f], pct2(a, b), {"sales_m": [a, b], "rows": TAB[f]["rows"]["sales"]})
# sales growth without the currency effect: the years whose filing states it (1997, 1998, 2000 and 2001 state none for the total)
quote(D[1999], "Excluding the impact of currency, sales grew 2%")
rt("lc", 1999, SID[1999], 2.0, {"stated_pct": 2.0, "rows": "Excluding the impact of currency, sales grew 2%"})
CUR = {2002: (2002, "Sales in 2002 were reduced 3% from currency devaluations", -3.0),
       2003: (2003, "Overall, currency increased sales by 2%", 2.0),
       2004: (2005, "Currency movements, primarily in Europe, South America and Asia, favorably impacted sales growth by 3%", 3.0),
       2005: (2006, "Favorable currency movements, principally in South America, Canada and Asia, generated 4% of sales growth", 4.0)}
for y, (f, s, c) in CUR.items():
    quote(D[f], s)
    a, b = RT["sales"]["raw"][str(y)]["sales_m"]
    rt("lc", y, SID[f], round(pct2(a, b) - c, 2), {"sales_m": [a, b], "currency_pct": c, "rows": s})
FX = r"Sales for the quarter(?: and (?:year(?:-to-date)?) periods?)? (increased|decreased) \$(\d+) million(?: and (?:(increased|decreased) )?\$(\d+) million, respectively,)? due to currency effects"


def currency(q):
    """The currency effect on sales in $ millions (quarter, year to date), as the release's note to the statement states it."""
    t = text(RP[q])
    m = re.search(FX, t)
    assert m, q
    CHECK.setdefault(RP[q], []).append(m.group(0))
    s = lambda w: 1 if w == "increased" else -1
    c = s(m.group(1)) * int(m.group(2))
    y = None if m.group(4) is None else s(m.group(3) or m.group(1)) * int(m.group(4))
    return c, y, m.group(0)


_q, _y, _t = currency("Q4 2006")
a, b = RT["sales"]["raw"]["2006"]["sales_m"]
rt("lc", 2006, "PX14", round(((b - _y) / a - 1) * 100, 2), {"sales_m": [a, b], "currency_m": _y, "rows": _t})
# operating margin: the company's percentage without special items where a filing prints both years (1997-2001), operating profit on
# sales after that (2002 against the FY2002 10-K's $870 million of 2001 without the special charge)
P4, _t4 = row(D[2000], r"Operating profit as a percentage of sales", 5, TAB[2000]["anchor"])
P5, _t5 = row(D[2001], r"Operating profit as a percentage of sales", 5, TAB[2001]["anchor"])
for y, v, i, sid, t in ((1997, P4, 3, "PX4", _t4), (1998, P5, 3, "PX5", _t5), (1999, P5, 2, "PX5", _t5), (2000, P5, 1, "PX5", _t5),
                        (2001, P5, 0, "PX5", _t5)):
    rt("op_margin", y, sid, round((v[i] - v[i + 1]) * 100 + 0.0, 1), {"margin_pct": [v[i + 1], v[i]], "rows": t})
_s, _st = row(D[2002], r"Total", 3, r"SEGMENT OPERATING PROFIT:")
assert _s[:2] == [923.0, 870.0]
quote(D[2002], "not included in Praxair's management reporting definition of operating profit")
for y in range(2002, 2007):
    f = 2002 if y == 2002 else 2006
    o0, o1 = (870.0, 923.0) if y == 2002 else (TAB[f]["op"][y - 1], TAB[f]["op"][y])
    s0, s1 = TAB[f]["sales"][y - 1], TAB[f]["sales"][y]
    m0, m1 = round(o0 / s0 * 100, 2), round(o1 / s1 * 100, 2)
    rt("op_margin", y, SID[f], round((m1 - m0) * 100 + 0.0, 1),
       {"margin_pct": [m0, m1], "op_m": [o0, o1], "sales_m": [s0, s1], "rows": _st if y == 2002 else TAB[f]["rows"]["op"]})
# after-tax return on capital, the company's measure, from the five-year summaries (its definition as each filing prints it)
ROC = {}
for f in (2000, 2001, 2004, 2005, 2006):
    v, t = row(D[f], r"After-tax return on capital", 5, TAB[f]["anchor"])
    ROC[f] = ({f - i: v[i] for i in range(5)}, t)
for y in range(1997, 2007):
    f = max(f for f in ROC if y in ROC[f][0] and y - 1 in ROC[f][0])
    v, t = ROC[f]
    rt("roc", y, SID[f], round((v[y] - v[y - 1]) * 100 + 0.0, 1), {"roc_pct": [v[y - 1], v[y]], "rows": t})

# ── the prints ──
SI = r"(?i)CONSOLIDATED STATEMENTS OF INCOME"
QROC = r"After-tax return on capital \(ROC\)"
PRINTS = []
for q in list(REL)[1:]:
    p, sid = RP[q], REL[q][0]
    qn, fy = int(q[1]), int(q[3:])
    n = 2 if qn == 1 else 4
    sales, t1 = row(p, r"SALES", n, SI)
    op, t2 = row(p, r"OPERATING PROFIT", n, SI)
    try:                                             # before the cumulative effect where the statement has one (2005)
        ep, t3 = row(p, r"(?:Income before cumulative effect of )?accounting change", n, SI, r"PER SHARE DATA", r"Diluted earnings per share")
        assert ep[0] < 10, (q, ep)
    except AssertionError:
        ep, t3 = row(p, r"Diluted earnings per share", n, SI, r"PER SHARE DATA")
    sh, t4 = row(p, r"Diluted shares outstanding(?: \(000's\))?", n, SI)
    fxq, fxy, t5 = currency(q)
    oi, oi0, e1, e0 = op[0], op[1], ep[0], ep[1]
    rows_, bits = [t1, t2, t3, t4, t5], []
    if q == "Q1 2008":
        (oi, x), t6 = row(p, r"Adjusted operating profit", 2, r"2008 Adjusted Operating profit, Net income and Diluted EPS")
        (e1, x2), t7 = row(p, r"Adjusted Diluted EPS", 2, r"2008 Adjusted Operating profit, Net income and Diluted EPS")
        rows_ += [t6, t7]
        bits = ["excluding the pension settlement charge of $17 million ($0.03 a share)"]
    elif q == "Q4 2008":
        (x, oi, x2), t6 = row(p, r"Adjusted operating profit", 3, r"Reported operating profit")
        e1 = _d[1]
        rows_ += [t6, _dt]
        bits = ["excluding the cost reduction program and other charges of $177 million ($0.37 a share)"]
    elif q == "Q1 2009":
        (x, oi0), t6 = row(p, r"Adjusted operating profit", 2, r"Reported operating profit")
        (x, e0), t7 = row(p, r"Adjusted diluted EPS", 2, r"Reported diluted EPS")
        rows_ += [t6, t7]
        bits = ["as reported; the year-ago quarter excluding its pension settlement charge"]
    elif q == "Q3 2009":
        (oi, x, x2), t6 = row(p, r"Adjusted operating profit", 3, r"Reported operating profit")
        rows_ += [t6, quote(p, "Excluding these items, net income was $318 million and diluted earnings per share were $1.02")]
        e1 = 1.02
        bits = ["excluding the Brazil tax amnesty program and other charges (a charge of $306 million before tax, a net benefit of "
                "$0.02 a share after it)"]
    # the return on capital of the quarter and of the year-ago quarter, from the release's quarterly summary
    m = [x for x in re.finditer(QROC + r"(?: ?\([a-z]\))?((?:[\s|%]*\d+\.\d)+)", text(p))]
    v = [float(x) for g_ in m for x in re.findall(r"\d+\.\d", g_.group(1))]
    for g_ in m:
        rows_.append(g_.group(0).strip())
        CHECK.setdefault(p, []).append(g_.group(0))
    roc, roc0 = v[0], v[4]                           # newest first, eight quarters or fewer: the fifth is a year earlier
    dates_ = [f"Q{(qn - 1 - k) % 4 + 1} {fy + (qn - 1 - k) // 4}" for k in (0, 4)]
    assert dates_[1] == f"Q{qn} {fy - 1}"
    m1, m0 = round(oi / sales[0] * 100, 2), round(oi0 / sales[1] * 100, 2)
    note = (f"operating profit ${oi:,.0f}M and diluted EPS ${e1:.2f} {bits[0]}" if bits else
            f"operating profit ${oi:,.0f}M and diluted EPS ${e1:.2f} as reported")
    if (oi, e1) != (op[0], ep[0]):
        note += f"; ${op[0]:,.0f}M and ${ep[0]:.2f} as reported"
    note += f"; currency {'added' if fxq > 0 else 'took'} ${abs(fxq)}M {'to' if fxq > 0 else 'from'} sales"
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": PUB(sid), "release_time": SOURCES[sid]["filed"],
          "release": PUB(sid),
          "raw": {"rev_m": sales[0], "rev_prior_m": sales[1], "fx_m": fxq, "oi_m": oi, "oi_prior_m": oi0, "eps_q": e1,
                  "eps_q_prior": e0, "oi_gaap_m": op[0], "eps_gaap": ep[0], "dil_sh_m": round(sh[0] / 1000, 3), "roc": roc,
                  "roc_prior": roc0},
          "sales_b": round(sales[0] / 1000, 3), "sales_pct": pct1(sales[1], sales[0]), "lc_pct": pct1(sales[1], sales[0] - fxq),
          "op_margin": m1, "op_margin_bp": round((m1 - m0) * 100, 1), "eps_q": e1, "eps_q_prior": e0, "eps_pct": pct1(e0, e1),
          "roc": roc, "roc_bp": round((roc - roc0) * 100 + 0.0, 1), "diluted_shares_m": round(sh[0] / 1000, 3), "rows": rows_,
          "next_print": f"Q{qn % 4 + 1} {fy + (qn == 4)} print", "note": note}
    if qn == 4:                                      # the full year, until the 10-K (the rollover rule)
        y2 = f"FY{fy % 100:02d}"
        pt, _ = row(p, r"INCOME BEFORE INCOME TAXES", 4, SI)
        tx, _ = row(p, r"Income taxes", 4, SI)
        co = EPS_CO.get(fy)
        opy = 2077.0 if fy == 2008 else op[2]
        if fy == 2008:
            (chk, x, x2), _ = row(p, r"Adjusted operating profit", 3, r"Reported operating profit")
            assert chk == opy
        pr["fy_actual"] = {
            "fy": fy, "fy_label": y2, "eps_normalized": co[0] if co else ep[2], "revenue_usd_b": round(sales[2] / 1000, 3),
            "diluted_shares_m": round(sh[2] / 1000, 3), "op_margin": round(opy / sales[2] * 100, 2),
            "pretax_margin": round(pt[2] / sales[2] * 100, 2), "tax_rate": round(tx[2] / pt[2], 4),
            "sales_growth": pct1(sales[3], sales[2]), "lc_growth": pct1(sales[3], sales[2] - fxy),
            "normalization_note": f"{y2} {co[2]}" if co else f"{y2} ${ep[2]:.2f} as reported (the {q} release)"}
        assert ep[2] == TAB[fy]["eps"][fy] and sales[2] == TAB[fy]["sales"][fy], (q, "the 10-K repeats the release")
    PRINTS.append(pr)
P = {p["quarter"]: p for p in PRINTS}
assert [P[q]["eps_q"] for q in P] == [0.82, 0.81, 0.89, 0.94, 0.98, 0.99, 1.08, 1.11, 1.01, 0.93, 0.96, 1.02], [P[q]["eps_q"] for q in P]
assert [P[q]["roc"] for q in P] == [15.5, 14.8, 15.3, 15.5, 15.7, 14.8, 15.4, 15.5, 14.7, 13.8, 13.8, 13.6]
assert P["Q3 2007"]["raw"]["fx_m"] == 82 and P["Q4 2008"]["raw"]["fx_m"] == -172
for a_, b_ in (("Q1 2007", "Q1 2008"), ("Q2 2007", "Q2 2008"), ("Q3 2007", "Q3 2008"), ("Q4 2007", "Q4 2008"), ("Q1 2008", "Q1 2009"),
               ("Q2 2008", "Q2 2009"), ("Q3 2008", "Q3 2009")):       # each year-ago column equals the year-ago release's own
    x, z = P[a_]["raw"], P[b_]["raw"]
    assert (x["rev_m"], x["oi_m"], x["eps_q"], x["roc"]) == (z["rev_prior_m"], z["oi_prior_m"], z["eps_q_prior"], z["roc_prior"]), b_

# ── the history vintages ──
SEG = ["North America", "Europe", "South America", "Asia", "Surface Technologies"]
WHY = "Praxair is the largest industrial gases supplier in North and South America, is rapidly growing in Asia, and has strong, " \
      "well-established businesses in Europe."
CYC = {2006: "many of the Company’s customers are in businesses that are cyclical in nature, such as the chemicals, metals and refining "
             "industries.",
       2008: "many of the company’s customers are in businesses that are cyclical in nature, such as the chemicals, metals and refining "
             "industries."}
CYC[2007] = CYC[2006]
DIV = {2006: (0.30, "On January 23, 2007, Praxair’s Board of Directors declared a dividend of $0.30 per share for the first quarter of 2007"),
       2007: (0.375, "On January 22, 2008, Praxair's Board of Directors declared a dividend of $0.375 per share for the first quarter of "
                     "2008"),
       2008: (0.40, "On January 27, 2009, Praxair’s Board of Directors declared a dividend of $0.40 per share for the first quarter of "
                    "2009")}
BUY = {2006: (K[2006], "On January 20, 1997, the Company’s Board of Directors approved a share repurchase program"),
       2007: (D[2007], "On July 25, 2007, the company’s board of directors approved a $1 billion share repurchase program"),
       2008: (K[2008], "On July 23, 2008, the company’s board of directors approved a new $1 billion share repurchase program")}
VINT = []
for y in (2006, 2007, 2008):
    sid, p = SID[y], D[y]
    eps, es, rev, rs, sh, ss = hist(y)
    ocf, _ = row(p, r"(?:Net cash|Total) provided by operating activities", 3)
    cap, _ = row(p, r"Capital expenditures", 3, r"CONSOLIDATED STATEMENTS OF CASH FLOWS", r"OPERATIONS|Operations")
    pt, _ = row(p, r"(?:INCOME BEFORE TAXES|Income Before Taxes)", 3, SI)
    tx, _ = row(p, r"Income taxes", 3, SI)
    groups = []
    for s in SEG:
        v, _ = row(p, s.replace("Technologies", "[Tt]echnologies"), 3, r"SEGMENT DISCUSSION The following summary", r"(?:SALES(?: \(a\))?|Sales) (?=North America)")
        groups.append([s, round(v[0] / 1000, 3), pct1(v[1], v[0])])
    assert abs(sum(g[1] for g in groups) - rev[y] / 1000) < 0.0015, (y, groups, rev[y])
    a = P[f"Q4 {y}"]["fy_actual"]
    rate, dq = DIV[y]
    used = [k for k in sorted(eps) if k in EPS_CO]
    # the 'why' speaks for this 10-K alone: every 'cyclical' in its body and annual report is said of its customers' businesses
    said = {t_[m.start() - 60:m.end()] for t_ in {text(K[y]), text(p)} for m in re.finditer(r"(?i)cyclical", t_)}
    assert said and all("customers are in businesses that are cyclical" in x for x in said), (y, said)
    VINT.append({
        "published": PUB(sid), "sources": [sid] + sorted({s for d_ in (es, rs, ss) for s in d_.values() if s != sid},
                                                         key=lambda s: int(s[2:])),
        "company": "Praxair, Inc.", "exchange": "NYSE",
        "business_line": "Industrial gases (atmospheric and process gases) in North America, Europe, South America and Asia; surface "
                         "coatings",
        "fiscal_year_ends": {str(k): f"{k}-12-31" for k in eps},
        "eps_normalized": {str(k): v for k, v in eps.items()}, "eps_published": {str(k): PUB(es[k]) for k in eps},
        "eps_sources": {str(k): v for k, v in es.items()},
        "normalization": "diluted EPS before the cumulative effects of accounting changes, at the company's figure excluding only "
                         "one-offs where a filing prints it: " + "; ".join(f"FY{k % 100:02d} {EPS_CO[k][2]}" for k in used) +
                         "; the other years as reported (FY00 with $0.73 a share of repositioning and special charges, FY01 with $0.35 of "
                         "restructuring and other actions, before the split: no filing public by this 10-K prints EPS without only those)",
        "revenue_usd_b": {str(k): round(v / 1000, 3) for k, v in rev.items()},
        "diluted_shares_m": {str(k): v for k, v in sh.items()}, "shares_published": {str(k): PUB(ss[k]) for k in sh},
        "fy_label": f"FY{y % 100:02d}", "prev_fy_op_margin": a["op_margin"],
        "prev_fy_op_margin_note": f"FY{y % 100:02d} operating profit" + (" excluding the year's charges" if y == 2008 else "") + " on sales",
        "prev_fy_pretax_margin": round(pt[0] / rev[y] * 100, 2), "tax_rate": round(tx[0] / pt[0], 4),
        "prev_fy_sales_growth": a["sales_growth"], "prev_fy_lc_growth": a["lc_growth"],
        "dividend_annual": round(rate * 4, 2), "dividend_note": f"${rate:.3f} a quarter: '{quote(K[y], dq)}' ({sid})",
        "groups": groups, "groups_basis": f"{y} sales by segment",
        "why": f"'{quote(D[y], WHY)}' The 10-K's risk factors: '{quote(K[y], CYC[y])}' It calls its customers' businesses cyclical, "
               "not its own",
        "ocf_b": round(ocf[0] / 1000, 3), "capex_b": round(-cap[0] / 1000, 3), "fcf_b": round((ocf[0] + cap[0]) / 1000, 3),
        "fcf_label": f"FY{y % 100:02d}", "cash_return_text": quote(*BUY[y]).replace("’", "'"), "pe_window_start": None})
    assert (VINT[-1]["prev_fy_pretax_margin"], VINT[-1]["tax_rate"]) == (a["pretax_margin"], a["tax_rate"]), y
assert VINT[0]["eps_normalized"] == {"1997": 2.57, "1998": 2.60, "1999": 1.36, "2000": 1.13, "2001": 1.32, "2002": 1.66, "2003": 1.77,
                                     "2004": 2.10, "2005": 2.50, "2006": 3.00}, VINT[0]["eps_normalized"]

# rule T: EPS changes between consecutive years of the FY2006 vintage, per share after the 2003 split; 1996 before special charges
SPLIT_DAY = "2003-12-16"
_e = {1996: 2.11 / 2, **{int(k): (v / 2 if VINT[0]["eps_published"][k] < SPLIT_DAY else v) for k, v in VINT[0]["eps_normalized"].items()}}
for y in range(1997, 2007):
    rt("eps", y, VINT[0]["eps_sources"][str(y)], pct2(_e[y - 1], _e[y]),
       {"eps": [_e[y - 1], _e[y]], "rows": "the FY2006 vintage's EPS, per share after the 2003 split" +
        (" (1996 the FY1997 10-K's $2.11 before special charges)" if y == 1997 else "")})
for k, r_ in RT.items():                             # XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond
    v = sorted(r_["values"].values())
    n, u = len(v), r_["unit"]
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r_["thresholds"] = {"BEAR": half_up(2 * v[0] - med, u), "BASE": half_up(v[0], u), "BULL": half_up(med, u), "XBULL": half_up(v[-1], u)}

# ── the guides (each release's outlook; the fiscal year's figures are method inputs, the next quarter's EPS is display only) ──
G = []


def guide(fy, doc, sid, p, quotes, **kw):
    G.append({"fy": fy, "published": PUB(sid), "source": sid, "doc": doc, "quote": " ".join(quote(p, s) + "." for s in quotes), **kw})


def rel(q, fy, quotes, **kw):
    guide(fy, f"{q} release", REL[q][0], RP[q], quotes, **kw)


yoy = "Praxair expects year-over-year sales growth"
rng = "The company expects diluted earnings per share to be in the range of"
AS = "as guided, with no item excluded"
rel("Q4 2006", 2007, ["For the first quarter of 2007, Praxair expects diluted earnings per share in the range of 77 cents to 80 cents",
                      f"For the full year of 2007, {yoy} in the range of 8% to 10%", f"{rng} $3.30 to $3.45"],
    rev_guide_pct=[8, 10], eps_guide=[3.30, 3.45], eps_guide_note=AS, q_eps_guide={"quarter": "Q1 2007", "range": [0.77, 0.80]})
rel("Q1 2007", 2007, ["For the second quarter of 2007, Praxair expects diluted earnings per share in the range of 83 cents to 87 cents",
                      f"For the full year of 2007, {yoy} in the range of 8% to 10%", f"{rng} $3.35 to $3.50"],
    rev_guide_pct=[8, 10], eps_guide=[3.35, 3.50], eps_guide_note=AS, q_eps_guide={"quarter": "Q2 2007", "range": [0.83, 0.87]})
rel("Q2 2007", 2007, ["For the third quarter of 2007, Praxair expects diluted earnings per share in the range of 89 cents to 91 cents",
                      f"For the full year of 2007, {yoy} in the range of 10% to 12%", f"{rng} $3.50 to $3.55"],
    rev_guide_pct=[10, 12], eps_guide=[3.50, 3.55], eps_guide_note=AS, q_eps_guide={"quarter": "Q3 2007", "range": [0.89, 0.91]})
rel("Q3 2007", 2007, ["For the fourth quarter of 2007, Praxair expects diluted earnings per share in the range of 95 cents to 97 cents",
                      f"For the full year of 2007, {yoy} of about 12%",
                      "The company expects diluted earnings per share to be in the area of $3.60"],
    rev_guide_pct=[12, 12], eps_guide=[3.60, 3.60], eps_guide_note="'in the area of $3.60', a point; no item excluded",
    q_eps_guide={"quarter": "Q4 2007", "range": [0.95, 0.97]})
rel("Q4 2007", 2008, ["For the first quarter of 2008, Praxair expects diluted earnings per share in the range of 93 cents to 96 cents",
                      f"For the full year of 2008, {yoy} in the range of 10% to 14%",
                      "The company expects diluted earnings per share to be in the range of $4.00 to $4.20",
                      "Guidance also assumes no significant changes in currency exchange rates"],
    rev_guide_pct=[10, 14], rev_note="'no significant changes in currency exchange rates' assumed", eps_guide=[4.00, 4.20],
    eps_guide_note="excluding the first quarter's pension settlement charge", q_eps_guide={"quarter": "Q1 2008", "range": [0.93, 0.96]})
rel("Q1 2008", 2008, ["For the second quarter of 2008, Praxair expects diluted earnings per share in the range of $1.02 to $1.06",
                      f"For the full year of 2008, {yoy} in the range of 13% to 16%", f"{rng} $4.10 to $4.25"],
    rev_guide_pct=[13, 16], eps_guide=[4.10, 4.25], eps_guide_note="excluding the first quarter's pension settlement charge",
    q_eps_guide={"quarter": "Q2 2008", "range": [1.02, 1.06]})
rel("Q2 2008", 2008, ["For the third quarter of 2008, Praxair expects diluted earnings per share in the range of $1.06 to $1.10",
                      f"For the full year of 2008, {yoy} in the range of 16% to 20%", f"{rng} $4.20 to $4.30"],
    rev_guide_pct=[16, 20], eps_guide=[4.20, 4.30], eps_guide_note="excluding the first quarter's pension settlement charge",
    q_eps_guide={"quarter": "Q3 2008", "range": [1.06, 1.10]})
rel("Q3 2008", 2008, ["For the fourth quarter of 2008, Praxair expects diluted earnings per share in the range of $1.03 to $1.08 excluding "
                      "the impact of potential restructuring costs",
                      "For the full year of 2008, Praxair expects sales of about $11 billion, representing year-over-year growth of about 17%",
                      f"{rng} $4.21 to $4.26, excluding the impact of potential restructuring costs"],
    rev_guide_pct=[17, 17], rev_note="'about $11 billion'", eps_guide=[4.21, 4.26],
    eps_guide_note="excluding potential restructuring costs and the first quarter's pension settlement charge",
    q_eps_guide={"quarter": "Q4 2008", "range": [1.03, 1.08]})
guide(2008, "8-K of 2008-12-10", "PX26", OUT,
      ["Fourth-quarter diluted earnings per share are expected to be in the range of $0.95 to $1.00 excluding the charge",
       "full-year 2008 diluted earnings per share are expected to be in the range of $4.13 to $4.18"],
      eps_guide=[4.13, 4.18], eps_guide_note="excluding the fourth quarter's charge and the first quarter's pension settlement charge",
      q_eps_guide={"quarter": "Q4 2008", "range": [0.95, 1.00]})
rel("Q4 2008", 2009, ["For the first quarter of 2009, Praxair expects diluted earnings per share in the range of 90 cents to 95 cents",
                      "This guidance assumes a sequential slowdown in volumes and a negative currency impact of about 8% versus the first "
                      "quarter of 2008",
                      "For the full year of 2009, Praxair expects sales in the range of $9.5 billion to $10 billion",
                      f"{rng} $3.80 to $4.20"],
    rev_guide_usd_b=[9.5, 10.0], eps_guide=[3.80, 4.20], eps_guide_note=AS, q_eps_guide={"quarter": "Q1 2009", "range": [0.90, 0.95]})
rel("Q1 2009", 2009, ["For the second quarter of 2009, Praxair expects diluted earnings per share in the range of 95 cents to $1.00",
                      "Praxair expects sales for the full year of 2009 to be in the area of $9 billion",
                      "This guidance assumes a negative currency impact of about 9% and a negative impact of about 3% from lower cost "
                      "pass-through", f"{rng} $3.85 to $4.15"],
    rev_guide_usd_b=[9.0, 9.0], rev_note="'a negative currency impact of about 9% and a negative impact of about 3% from lower cost "
    "pass-through' assumed", eps_guide=[3.85, 4.15], eps_guide_note=AS, q_eps_guide={"quarter": "Q2 2009", "range": [0.95, 1.00]})
rel("Q2 2009", 2009, ["For the third quarter of 2009, Praxair expects diluted earnings per share in the range of 95 cents to $1.00",
                      "For the full year of 2009, Praxair expects sales to be in the area of $9 billion", f"{rng} $3.85 to $4.05"],
    rev_guide_usd_b=[9.0, 9.0], eps_guide=[3.85, 4.05], eps_guide_note=AS, q_eps_guide={"quarter": "Q3 2009", "range": [0.95, 1.00]})
rel("Q3 2009", 2009, ["For the fourth quarter of 2009, Praxair expects diluted earnings per share in the range of $1.05 to $1.10",
                      "For the full year of 2009, Praxair expects sales to be about $9 billion",
                      "The company expects adjusted diluted earnings per share to be in the range of $3.96 to $4.01"],
    rev_guide_usd_b=[9.0, 9.0], eps_guide=[3.96, 4.01], eps_guide_note="excluding the Brazil tax amnesty program and other charges",
    q_eps_guide={"quarter": "Q4 2009", "range": [1.05, 1.10]})

# ── the split, the listing, and the price series against the company's own price tables ──
SPLITS = [{"effective": SPLIT_DAY, "ratio": 2, "source": "PX10",
           "quote": quote(K[2006], "On October 28, 2003, Praxair’s Board of Directors declared a two-for-one split of the Company’s common "
                                   "stock.")}]
LISTINGS = [{"exchange": "NYSE", "symbol": "PX", "source": "PX14", "published": PUB("PX14"),
             "quote": quote(RP["Q4 2006"], "Praxair, Inc. (NYSE: PX)")}]
QEND = {"First": "03-31", "Second": "06-30", "Third": "09-30", "Fourth": "12-31"}
checked = 0
for y, p, a in ((2006, D[2006], r"MARKET PRICE \| TRADING HIGH"), (2007, D[2007], r"MARKET PRICE \| TRADINGHIGH"),
                (2008, K[2008], r"Market Price \| TradingHigh")):
    for yy in ((2006, 2005, 2004) if y < 2008 else (2008, 2007)):
        yy += (y == 2007)
        for k, end in QEND.items():
            v, _ = row(p, f"{k} Quarter", 4, a, rf"(?<!\d){yy}(?!\d)")
            day = max(d for d in TDAYS if d <= f"{yy}-{end}")
            assert abs(CLOSE[day] - v[2]) < 0.006, (yy, k, CLOSE[day], v[2])
            checked += 1

facts = {
    "_doc": "Praxair, Inc. (NYSE: PX, CIK 884905; the series key is LIN): dated facts for the 2008-2009 retrospective, generated by "
            "retro/generators/lin/gen_lin.py from the company's own filings; every value carries its source and the source's "
            "publication date (EDGAR acceptance time, retro/README.md 'LIN'). Read by retro/build_lin.py.",
    "ticker": "LIN", "sources": SOURCES, "splits": SPLITS, "listings": LISTINGS, "company_names": [], "history_vintages": VINT,
    "prints": PRINTS, "guides": G, "dividends": [], "events": [], "rule_t": RT}
assert all(s["published"] <= CUT for s in SOURCES.values())
out = A.out or os.path.join(REPO, "retro", "facts", "LIN.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_lin.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(SOURCES)} sources, {len(VINT)} vintages, {len(PRINTS)} prints, {len(G)} guides; {checked} quarter-end closes equal "
      f"the company's; checklist {sum(len(set(v)) for v in CHECK.values())} strings -> {ck}")
for k, r_ in RT.items():
    print(f"  rule T {k}: {r_['values']} -> {r_['thresholds']}")
