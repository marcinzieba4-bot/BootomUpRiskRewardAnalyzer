#!/usr/bin/env python3
"""
Extend retro/facts/SU.json (Schneider Electric SA, Euronext Paris: SU) to 2010-2013 from the documents' converted text.

    python3 retro/generators/su/fetch_su.py DIR
    python3 -I retro/generators/su/gen_su_2010.py DIR [--check]

The base is the 2008-2009 sheet, which gen_su.py regenerates into DIR; every fact of it stays as it is (asserted) and this file appends. The company's own
English releases and accounts serve for the figures and the objectives (filed with the French ones the same day), the French documents de
référence for the vintages, prices and risk factors. Every figure is read from its own labelled row, every rate is computed, every quoted
sentence is asserted in its own document, and DIR/checklist_su_2010.json is written for verbatim.py. Per-share figures stay as published:
retro/build_su.py puts them on the share basis of each date. A document without an hour counts from the next Paris trading day.
"""
import copy
import datetime as dt
import json
import math
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "SU.json")
sys.path[:0] = [os.path.join(ROOT, "retro"), HERE]
import retro_tool  # noqa: E402
from fetch_su import PAGES, URLS  # noqa: E402

D = sys.argv[1]
CHECK = "--check" in sys.argv
if "--out" in sys.argv:                            # gen_su_2014.py regenerates this range as its base
    OUT = sys.argv[sys.argv.index("--out") + 1]
CHECKLIST = {}
_BASE = os.path.join(D, "SU_2008_2009.json")
subprocess.run([sys.executable, "-I", os.path.join(HERE, "gen_su.py"), D, "--out", _BASE], check=True, stdout=subprocess.DEVNULL)
with open(_BASE, encoding="utf-8") as _fh:
    BASE = json.load(_fh)
F = copy.deepcopy(BASE)

norm = lambda s: re.sub(r"\s+", " ", s).strip()
_TXT, _FLAT = {}, {}


def text(f):
    if f not in _TXT:
        with open(os.path.join(D, f + ".txt"), encoding="utf-8", errors="replace") as fh:
            _TXT[f] = fh.read()
    return _TXT[f]


def flat(f):
    """the document on one line, with a bar between table cells (two or more blanks apart) and between lines"""
    if f not in _FLAT:
        t = "\n".join(l.strip() for l in text(f).replace("\xa0", " ").split("\n") if l.strip())
        _FLAT[f] = re.sub(r"[ \t]{2,}|\t|\s*\n\s*", " | ", t)
    return _FLAT[f]


def quote(f, s):
    """Assert s (whitespace collapsed) is in document f; record it for verbatim.py."""
    assert norm(s) in norm(text(f)), (f, s[:160])
    lst = CHECKLIST.setdefault(os.path.join(D, f + ".txt"), [])
    if norm(s) not in lst:
        lst.append(norm(s))
    return s


# English documents: a comma or a blank parts thousands and a point the decimals; French ones the other way round
NUM = {"en": r"(\(?[+\-–]?€?\d{1,3}(?:[, ]\d{3})*(?:\.\d+)?\s?%?\)?)", "fr": r"(\(?[+\-–]?\s?\d{1,3}(?: ?\d{3})*(?:,\d+)?\s?%?\)?)"}


def num(t, lang):
    t = re.sub(r"[\s%€]", "", t.replace("–", "-"))
    t = t.replace(",", "") if lang == "en" else t.replace(",", ".")
    v = float(t.strip("()-+"))
    return -v if t.startswith(("(", "-")) else v


def grab(f, pattern, nth=0, lang="en"):
    """The numbers at the # marks of the pattern's nth match; ' | ' marks a table's column or a line's end."""
    m = list(re.finditer(pattern.replace("#", NUM[lang]), flat(f)))
    assert len(m) > nth, (f, pattern, len(m))
    quote(f, m[nth].group(0).replace(" | ", " "))
    v = [num(x, lang) for x in m[nth].groups()]
    return v[0] if len(v) == 1 else v


pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
_c = retro_tool.chart("SU.PA")
_off = _c["meta"]["gmtoffset"]
_day = lambda t: dt.datetime.fromtimestamp(t + _off, dt.timezone.utc).date().isoformat()
_q = _c["indicators"]["quote"][0]
PX = {_day(t): tuple(_q[k][i] for k in ("high", "low", "close")) for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None}      # Yahoo's basis
DAYS = sorted(PX)
nxt = lambda day: next(d for d in DAYS if d > day)

# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
SITE = {"dila": "https://www.info-financiere.gouv.fr/", "bnains": "https://www.bnains.org/"}
SRC = {}


def source(f, title, supports, published, filed, where="dila"):
    sid = f"SU{31 + len(SRC)}"
    SRC[sid] = {"published": published, "filed": filed, "title": title, "url": SITE[where], "supports": supports, "file": f + ".txt", "document_url": URLS[f]}
    if where == "dila":                            # the open licence asks for the source, the full address, the file's name and its date
        SRC[sid]["attribution"] = f"Info-financiere.gouv.fr/DILA, Licence Ouverte 2.0; file {f}.pdf, deposited {f[-8:-4]}-{f[-4:-2]}-{f[-2:]}"
    return f


LATER = lambda d: f"release of {d}, no hour given, so used from the next trading day"
SAME = lambda d, h: f"deposited with the register {d}, file stamped {h} on its publisher's server, public by that day's Paris close"
ACC = lambda d: f"accounts published with the release of {d}, no hour given, so used from the next trading day"
T = lambda what: f"Schneider Electric {what}"

DEAL = source("FCECO014543_20100120", T("and Alstom release on the signed agreement for Areva T&D"), "agreement signed", "2010-01-20", LATER("2010-01-20"))
E09 = source("FCECO014886_20100218", T("2009 annual results release"), "2009 results, Q4 2009 sales, dividend, 2010 objectives", "2010-02-18", LATER("2010-02-18"))
A09 = source("FCECO014890_20100218", T("consolidated accounts 2009"), "2009 income statement, cash flow, shares", "2010-02-18", ACC("2010-02-18"))
R09 = source("FCMAN095858_20100427", T("rapport annuel 2009, document de référence"), "accounts of 2008-2009, dividend, share prices", nxt("2010-03-19"),
             "filed with the AMF 2010-03-19, no hour given, so used from the next trading day")
S110 = source("FCECO015655_20100421", T("first-quarter 2010 sales release"), "Q1 2010 sales, 2010 objectives", "2010-04-21", LATER("2010-04-21"))
SCRIP = source("FCECO016373_20100528", T("release on the dividend paid in shares"), "new shares, 1.7% of the capital", "2010-05-28", LATER("2010-05-28"))
CLOSED = source("FCECO016490_20100607", T("and Alstom release on the closing of the purchase of Areva T&D"), "purchase closed", "2010-06-07", LATER("2010-06-07"))
H110 = source("FCECO017154_20100730", T("first-half 2010 results release"), "H1 2010 results, Q2 2010 sales, 2010 objectives", "2010-07-30", SAME("2010-07-30", "07:29"))
A110 = source("FCECO017156_20100730", T("half-year financial report to 30 June 2010"), "H1 2010 accounts, 2009 restated", "2010-07-30",
              "published with the release of 2010-07-30, public by that day's Paris close")
S310 = source("FCECO018098_20101020", T("third-quarter 2010 sales release"), "Q3 2010 sales, 2010 objectives", "2010-10-20", LATER("2010-10-20"))
E10 = source("FCECO019517_20110217", T("2010 annual results release"), "2010 results, Q4 2010 sales, dividend, 2011 objectives", "2011-02-17", LATER("2011-02-17"))
A10 = source("FCECO019519_20110217", T("consolidated accounts 2010"), "2010 income statement, cash flow, shares", "2011-02-17", ACC("2011-02-17"))
R10 = source("FCMAN145938_20110510", T("rapport annuel 2010, document de référence"), "accounts of 2009-2010, dividend, share prices", nxt("2011-03-21"),
             "filed with the AMF 2011-03-21, no hour given, so used from the next trading day")
S111 = source("FCECO020375_20110420", T("first-quarter 2011 sales release"), "Q1 2011 sales, 2011 objectives", "2011-04-20", LATER("2011-04-20"))
TELV = source("FCECO021165_20110601", T("release on its planned offer for Telvent"), "agreement to offer for Telvent", "2011-06-01", LATER("2011-06-01"))
H111 = source("FCECO021892_20110729", T("first-half 2011 results release"), "H1 2011 results, Q2 2011 sales, 2011 objectives", nxt("2011-07-29"), "release of 2011-07-29, a Friday, no hour given, so dated the next trading day")
A111 = source("FCECO021890_20110729", T("half-year financial report to 30 June 2011"), "H1 2011 accounts, share split", nxt("2011-07-29"),
              "published with the release of 2011-07-29, no hour given, so dated the next trading day")
TDONE = source("FCECO022210_20110831", T("release on its completed offer for Telvent"), "control of Telvent", "2011-08-31",
               "release dated 2011-08-30, after 17:00 New York time, so dated 2011-08-31")
S311 = source("FCECO022802_20111020", T("third-quarter 2011 sales release"), "Q3 2011 sales, 2011 objectives", "2011-10-20", LATER("2011-10-20"))
E11 = source("FCECO024088_20120222", T("2011 annual results release"), "2011 results, Q4 2011 sales, dividend, 2012 objectives", "2012-02-22", LATER("2012-02-22"))
A11 = source("FCECO024090_20120222", T("consolidated accounts 2011"), "2011 income statement, cash flow, shares", "2012-02-22", ACC("2012-02-22"))
R11 = source("FCMAN132403_20120518", T("rapport annuel 2011, document de référence"), "accounts of 2010-2011, dividend, share prices", nxt("2012-03-22"),
             "filed with the AMF 2012-03-22, no hour given, so used from the next trading day")
S112 = source("FCECO024848_20120420", T("first-quarter 2012 sales release"), "Q1 2012 sales, 2012 objectives", "2012-04-20", SAME("2012-04-20", "08:00"))
H112 = source("FCECO026852_20120801", T("first-half 2012 results release"), "H1 2012 results, Q2 2012 sales, 2012 objectives", "2012-08-01", LATER("2012-08-01"))
S312 = source("FCECO027670_20121025", T("third-quarter 2012 sales release"), "Q3 2012 sales, 2012 objectives", "2012-10-25", LATER("2012-10-25"))
E12 = source("FCECO028851_20130221", T("2012 annual results release"), "2012 results, Q4 2012 sales, dividend, 2013 objectives", "2013-02-21", LATER("2013-02-21"))
A12 = source("FCECO028849_20130221", T("consolidated accounts 2012"), "2012 income statement, cash flow, shares", "2013-02-21", ACC("2013-02-21"))
R12 = source("rd2012", T("rapport annuel 2012, document de référence"), "accounts of 2011-2012, dividend, share prices", nxt("2013-03-21"),
             "filed with the AMF 2013-03-21, no hour given, so used from the next trading day", "bnains")
S113 = source("FCECO029561_20130423", T("first-quarter 2013 revenue release"), "Q1 2013 revenue, 2013 objectives", "2013-04-23", LATER("2013-04-23"))
H113 = source("FCECO030799_20130731", T("first-half 2013 results release"), "H1 2013 results, Q2 2013 revenue, 2013 objectives", "2013-07-31", LATER("2013-07-31"))
A113 = source("FCECO030801_20130731", T("half-year financial report to 30 June 2013"), "H1 2013 cash flow and EPS", "2013-07-31", ACC("2013-07-31"))
OFFER = source("FCECO030806_20130731", T("release on its recommended offer for Invensys"), "offer for Invensys", "2013-07-31", LATER("2013-07-31"))
S313 = source("FCECO031597_20131025", T("third-quarter 2013 revenue release"), "Q3 2013 revenue, 2013 objectives", "2013-10-25", SAME("2013-10-25", "08:30"))
SID = {s["file"][:-4]: k for k, s in SRC.items()}
PUB = lambda f: SRC[SID[f]]["published"]
# each document names its own day
for f, s in ((DEAL, "January 20, 2010"), (E09, "February 18, 2010"), (R09, "Marchés Financiers, le 19 mars 2010"), (S110, "April 21, 2010"), (SCRIP, "May 28, 2010"),
             (CLOSED, "June 7, 2010"), (H110, "July 30, 2010"), (S310, "October 20, 2010"), (E10, "February 17, 2011"), (R10, "Marchés Financiers, le 21 mars 2011"),
             (S111, "April 20, 2011"), (TELV, "June 1, 2011"), (TDONE, "August 30, 2011"), (H111, "July 29, 2011"), (S311, "October 20, 2011"), (E11, "February 22, 2012"), (R11, "Marchés Financiers, le 22 mars 2012"),
             (S112, "April 20, 2012"), (H112, "August 1, 2012"), (S312, "October 25, 2012"), (E12, "February 21, 2013"), (R12, "Marchés Financiers, le 21 mars 2013"),
             (S113, "April 23, 2013"), (H113, "July 31, 2013"), (OFFER, "July 31, 2013"), (S313, "October 25, 2013")):
    quote(f, s)

# ══════════════════════════════════════════════════════════════════
# 2. The annual accounts, and 2009 as the half-year report of July 2010 restates it (acquisition costs expensed, a French tax booked as income tax)
# ══════════════════════════════════════════════════════════════════
Y = {}                                             # fiscal year -> the row's [year, year before], each from its own accounts
row = lambda f, rx, nth=0: grab(f, rx, nth)[:2]
N = r"(?:\(note [\d.]+\) \| )?"
Y[2009] = dict(sales=row(A09, r"Revenue \| \(note 3\) \| # \| #"), ebita=row(A09, r"EBITA\*\*\* \| # \| #"), op=row(A09, r"Operating profit \| # \| #"),
               fin=row(A09, r"income and expense, net \| # \| #"), tax=row(A09, r"Income tax expense \| \(note 10\) \| # \| #"),
               basic=row(A09, r"Basic earnings per share \(in euros\) \| \(note 21\.3\) \| # \| #"), dil=row(A09, r"Diluted earnings per share \(in euros\) \| # \| #"),
               cf=row(A09, r"before changes in operating assets and \| # \| #"), ni=row(E09, r"Net income \(Group share\) \| # \| #"), fcf=row(E09, r"Free cash flow \| # \| #")[::-1])
Y[2009]["ni"] = Y[2009]["ni"][::-1]
Y[2010] = dict(sales=row(A10, r"Revenue \| \(note 3\) \| # \| #"), ebita=row(A10, r"EBITA\*\*\* \| # \| #"), op=row(A10, r"Operating income \| # \| #"),
               fin=row(A10, r"Net financial income/loss \| # \| #"), tax=row(A10, r"Income tax expense \| \(note 10\) \| # \| #"),
               basic=row(A10, r"Basic earnings per share \(in euros\) \| \(note 21\.3\) \| # \| #"), dil=row(A10, r"Diluted earnings per share \(in euros\) \| # \| #"),
               cf=row(A10, r"and liabilities \| # \| #"), ni=row(A10, r"Attributable to owners of the parent \| # \| #"), fcf=row(E10, r"Free cash flow \| # \| #")[::-1])
Y[2011] = dict(sales=row(A11, r"Revenue \| \(note 3\) \| # \| #"), ebita=row(A11, r"EBITA\*\* \| # \| #"), op=row(A11, r"Operating income \| # \| #"),
               fin=row(A11, r"Net financial income/loss \| # \| #"), tax=row(A11, r"Income tax expense \| \(note 10\) \| # \| #"),
               basic=row(A11, r"Basic earnings per share \(in euros\) \| \(note 21\.3\) \| # \| #"), dil=row(A11, r"Diluted earnings per share \(in euros\) \| # \| #"),
               cf=row(A11, r"before changes in operating assets \| # \| #"), ni=row(A11, r"Attributable to owners of the parent \| # \| #"), fcf=row(E11, r"Free cash flow \| # \| #")[::-1])
Y[2012] = dict(sales=row(A12, r"Revenue \| 3 \| # \| #"), ebita=row(A12, r"EBITA\*\* \| # \| #"), op=row(A12, r"Operating income \| # \| #"),
               fin=row(A12, r"Net financial income/\(loss\) \| # \| #"), tax=row(A12, r"Income tax expense \| 10 \| # \| #"),
               basic=row(E12, r"Adjusted earnings per share \| \(€\) \| # \| #")[::-1], dil=row(A12, r"Diluted earnings \(attributable to owners of the parent\) per share \(in \| euros per share\) \| # \| #"),
               cf=row(A12, r"assets and liabilities \| # \| #"), ni=row(A12, r"attributable to owners of the parent \| # \| #"), fcf=row(E12, r"Free cash flow \| # \| #")[::-1])
assert Y[2009] == dict(sales=[15793, 18311], ebita=[1823, 2773], op=[1592, 2599], fin=[-384, -333], tax=[-293, -555], basic=[3.43, 7.02], dil=[3.43, 7.0], cf=[1734, 2500],
                       ni=[852, 1682], fcf=[1971, 1735]), Y[2009]
assert Y[2010] == dict(sales=[19580, 15793], ebita=[2931, 1797], op=[2703, 1566], fin=[-347, -384], tax=[-566, -295], basic=[6.59, 3.32], dil=[6.55, 3.31], cf=[2468, 1708],
                       ni=[1720, 824], fcf=[1734, 1971]), Y[2010]
assert Y[2011] == dict(sales=[22387, 19580], ebita=[3079, 2931], op=[2853, 2703], fin=[-415, -347], tax=[-562, -566], basic=[3.39, 3.30], dil=[3.35, 3.28], cf=[2579, 2534],
                       ni=[1820, 1720], fcf=[1506, 1734]), Y[2011]
assert Y[2012] == dict(sales=[23946, 22345], ebita=[3341, 3037], op=[2866, 2811], fin=[-405, -415], tax=[-568, -547], basic=[3.73, 3.36], dil=[3.36, 3.30], cf=[2802, 2537],
                       ni=[1840, 1793], fcf=[2082, 1506]), Y[2012]
# 2009 restated: the half-year report's full-year column
Z = dict(ebita=grab(A110, r"EBITA\*\*\* \| # \| # \| #")[2], op=grab(A110, r"Operating profit \| # \| # \| #")[2], fin=grab(A110, r"income and expense, net \| # \| # \| #")[2],
         tax=grab(A110, r"Income tax expense \| \(note 9\) \| # \| # \| #")[2], dil=grab(A110, r"Diluted earnings per share \(in euros\) \| # \| # \| #")[2],
         cf=grab(A110, r"before changes in \| # \| # \| #")[2], ni=Y[2010]["ni"][1], sales=15793.0)
assert (Z["ebita"], Z["op"], Z["tax"], Z["dil"], Z["cf"]) == (1797, 1566, -295, 3.31, 1708), Z
assert Z["ni"] == 824 and grab(A110, r"Basic earnings per share \(in euros\) \| # \| # \| #")[2] == 3.32      # its net income is printed in the accounts of 2010
quote(A110, "the impact was a net tax expense of €11 million")
# diluted average shares, millions: each year from its own accounts
SHD = {2009: grab(A09, r"Average weighted number of shares \| # \| # \| # \| #")[1] / 1000, 2010: grab(A10, r"Average weighted number of shares \| # \| # \| # \| #")[1] / 1000,
       2011: grab(A11, r"Average weighted number of shares \| # \| # \| # \| #")[1] / 1000, 2012: grab(A12, r"Average weighted number of shares \| # \| # \| # \| #")[1] / 1000}
SH10_NEW = grab(A11, r"Average weighted number of shares \| # \| # \| # \| #")[3] / 1000
assert SHD == {2009: 248.819, 2010: 262.575, 2011: 542.935, 2012: 547.698} and SH10_NEW == 525.15, (SHD, SH10_NEW)
for y in (2009, 2010, 2011, 2012):                 # EPS, net income and shares agree
    assert abs(Y[y]["ni"][0] / SHD[y] - Y[y]["dil"][0]) < 0.006, y
assert abs(2 * Y[2011]["dil"][1] - Y[2010]["dil"][0]) < 0.0151      # 2010 on the share basis of 2011's accounts
# 2012: the company's own EPS without its non-recurring goodwill write-down, and 2011's beside it (the ACN rule); its document de référence repeats both
adj = grab(E12, r"Adjusted earnings per share \| \(€\) \| # \| #")
assert adj[:2] == [3.36, 3.73], adj
quote(E12, "Adjusted for the non-recurring goodwill impairment charges")
quote(R12, "BPA en hausse de 11 % à 3,73 euros sur une base ajustée")
quote(R12, "à 3,36 euros en 2011.")
# the one-off test on 2009: the listed items (restructuring, write-downs, the pension gain) are far under half of net income, and the company's adjusted net
# income (€1,060M) comes with no per-share figure, so nothing is derived and the year stays as published
adj09 = grab(E09, r"Adjusted net income \| # \| #")
assert adj09[:2] == [1806, 1060] and 852 > 0.5 * 1060, adj09

G = {2009: [[en, x[0] / 1000, x[1]] for en in ("Europe", "North America", "Asia-Pacific", "Rest of the World") for x in [grab(E09, en + r" \| # \| # \| # \| #")]],
     2010: [[en, x[0] / 1000, x[1]] for en in ("Western Europe", "North America", "Asia-Pacific", "Rest of the World") for x in [grab(E10, en + r" \| # \| # \| # \| #")]],
     2011: [[en, x[2] / 1000, x[3]] for en in ("Western Europe", "North America", "Asia-Pacific", "Rest of the World") for x in [grab(E11, en + r" \| # \| # \| # \| #")]],
     2012: [[en, x[1] / 1000, x[2]] for en in ("Western Europe", "North America", "Asia-Pacific", "Rest of the World") for x in [grab(E12, en + r" \| # \| # \| # \| #", 2)]]}
for y, g in G.items():
    assert abs(sum(x[1] for x in g) * 1000 - Y[y]["sales"][0]) <= 1.5, (y, g)
    for x in g:
        x[0] = x[0].replace("Rest of the World", "Rest of the world")
        x[1] = round(x[1], 4)
DEBT = {2009: grab(E09, r"net debt by 38% to €# million"), 2010: grab(E10, r"net debt amounted to €# million"), 2011: grab(E11, r"net debt amounted to €# million"),
        2012: grab(E12, r"net debt amounted to €# million")}
assert DEBT == {2009: 2812, 2010: 2736, 2011: 5266, 2012: 4395}, DEBT
DV = {2009: grab(E09, r"approve a dividend of €#"), 2010: grab(E10, r"approve a dividend of €#"), 2011: grab(E11, r"approve a dividend of €#"), 2012: grab(E12, r"approve a dividend of €#")}
assert DV == {2009: 2.05, 2010: 3.2, 2011: 1.7, 2012: 1.87}, DV
quote(R10, "un dividende de 3,20 euros par action")
quote(R12, "un dividende de 1,87 euro")


def actuals(fy, z=None):
    """a year's own accounts against the year before in the same accounts; z: 2009 as restated, its growth rates left as first published"""
    l, y = f"FY{fy % 100:02d}", Y[fy]
    v = {k: x[0] for k, x in y.items()} | (z or {})
    grow = pct(v["dil"], y["dil"][1]) if fy != 2012 else pct(*y["basic"])
    if z:
        grow = pct(y["dil"][0], y["dil"][1])
    return {"prev_fy_op_margin": round(v["ebita"] / v["sales"] * 100, 2), "prev_fy_op_margin_note": f"{l} EBITA €{v['ebita']:,.0f}M / sales €{v['sales']:,.0f}M", "profit_name": "EBITA",
            "prev_fy_net_margin": round(v["ni"] / v["sales"] * 100, 2), "prev_fy_sales_growth": pct(*y["sales"]), "prev_fy_op_growth": pct(*y["ebita"]), "prev_fy_eps_growth": grow,
            "tax_rate": round(-v["tax"] / (v["op"] + v["fin"]), 4),
            "tax_note": f"{l} income tax €{-v['tax']:,.0f}M / (operating result €{v['op']:,.0f}M less net financial expense €{-v['fin']:,.0f}M)",
            "fcf_label": l, "cf_b": round(v["cf"] / 1000, 4), "fcf_b": round(y["fcf"][0] / 1000, 4), "debt_text": f"net debt €{math.floor(DEBT[fy] / 10 + 0.5) / 100:.2f}B",
            "groups": G[fy], "groups_basis": f"{l} sales by region, organic growth (comparable structure and exchange rates)"}


# ══════════════════════════════════════════════════════════════════
# 3. The history vintages: each year from the latest document that prints it; 'eps_sources' and 'shares_sources' name the ones of a year whose share
#    basis is not the vintage's own
# ══════════════════════════════════════════════════════════════════
V8 = next(v for v in BASE["history_vintages"] if v["fy_label"] == "FY08")
OLD = "SU24"                                       # the document de référence 2008: the years to 2008 stand on its share basis
assert BASE["sources"][OLD]["published"] == V8["published"]
eps8, rev8, sh8 = V8["eps_normalized"], V8["revenue_eur_b"], V8["shares_m"]
cyc = {R09: ("marchés mondiaux, concurrentiels et cycliques",), R10: ("marchés mondiaux, concurrentiels et cycliques",), R11: ("marchés mondiaux, concurrentiels et cycliques",),
       R12: ("marchés mondiaux, concurrentiels et cycliques",)}


def vintage(fy, f, own, extra, note, z=None):
    """own: {year: (EPS, sales in €M, diluted shares, source)} for the years after 2008"""
    y0, day = fy - 9, PUB(f)
    keep = [str(y) for y in range(y0, 2009)]
    eps = {**{y: eps8[y] for y in keep}, **{str(y): x[0] for y, x in own.items()}}
    rev = {**{y: rev8[y] for y in keep}, **{str(y): round(x[1] / 1000, 4) for y, x in own.items()}}
    sh = {**{y: sh8[y] for y in keep}, **{str(y): round(x[2], 3) for y, x in own.items()}}
    src = {**{y: OLD for y in keep}, **{str(y): SID[x[3]] for y, x in own.items()}}
    ann = R09 if z else f                          # the risk factors of the document de référence in force
    for s in cyc[ann]:
        quote(ann, s)
    gaap = (", French GAAP to 2003 and IFRS from 2004 (goodwill was amortized under French GAAP)" if y0 <= 2003 else ", IFRS")
    return {"published": day, "sources": list(dict.fromkeys([SID[f], *([SID[ann]] if z else []), *(SID[x[3]] for x in reversed(own.values())),
                                                              *[s for s in V8["sources"] if s in ("SU24", "SU16", "SU8", "SU6", "SU5") or (s == "SU3" and y0 <= 2001) or (s == "SU2" and y0 <= 2000)],
                                                              *(SID[x] for x in extra)])),
            "company": "Schneider Electric SA", "exchange": "Euronext Paris", "listed_symbol": "SU", "fy_label": f"FY{fy % 100:02d}", "business_line": V8["business_line"],
            "eps_normalized": eps, "revenue_eur_b": rev, "revenue_label": V8["revenue_label"], "shares_m": sh, "eps_sources": src, "shares_sources": src,
            "margin_signal_name": "EBITA margin change", **actuals(fy, z), "dividend_annual": DV[fy],
            "dividend_note": f"the dividend for {fy} proposed to the shareholders (document de référence {fy})", "kind": "CYCLICAL",
            "why": ("the company says it sells in 'marchés mondiaux, concurrentiels et cycliques' (translation: worldwide, competitive and cyclical "
                    f"markets; document de référence {fy}, risk factors)"),
            "pe_window_start": f"{y0}-01-01",
            "normalization": "diluted EPS as published" + gaap
                             + ("; 2001 is the company's own figure without its write-down of the Legrand shares (€2.23 against -€5.32 as published)" if y0 <= 2001 else "") + note}


REST = f"; 2009 as restated for acquisition costs and a French tax booked as income tax (€{Z['dil']:.2f}, first published at €{Y[2009]['dil'][0]:.2f})"
REST_NEW = REST.replace(", first published at", " on the shares of that time, first published at")
ADJ = ("; 2012 and 2011 are the company's own EPS without its non-recurring goodwill write-downs (€3.73 and €3.36 a basic share, against €3.39 and €3.34 as reported)")
grab(A12, r"Basic earnings \(attributable to owners of the parent\) per share \(in \| euros per share\) \| 21\.3 \| # \| #")
o09 = (Y[2009]["dil"][0], 15793, SHD[2009], A09)
o09r = (Z["dil"], 15793, SHD[2009], A110)
o09n = (Y[2010]["dil"][1], 15793, SHD[2009], A10)
o10 = (Y[2010]["dil"][0], 19580, SHD[2010], A10)
o10n = (Y[2011]["dil"][1], 19580, SH10_NEW, A11)
o11 = (Y[2011]["dil"][0], 22387, SHD[2011], A11)
o11n = (adj[0], 22345, SHD[2011], A12)
o12 = (adj[1], 23946, SHD[2012], A12)
NEWV = [vintage(2009, R09, {2009: o09}, [E09], ""),
        vintage(2009, A110, {2009: o09r}, [E09], REST, Z),
        vintage(2010, R10, {2009: o09n, 2010: o10}, [E10], REST),
        vintage(2011, R11, {2009: o09n, 2010: o10n, 2011: o11}, [E11], REST_NEW),
        vintage(2012, R12, {2009: o09n, 2010: o10n, 2011: o11n, 2012: o12}, [E12], REST_NEW + ADJ)]
assert all(len(v["eps_normalized"]) == 10 == len(v["revenue_eur_b"]) for v in NEWV)

# ══════════════════════════════════════════════════════════════════
# 4. The prints: sales every quarter, results every half
# ══════════════════════════════════════════════════════════════════
R = {"FY 2009": dict(sales=Y[2009]["sales"], ebita=Y[2009]["ebita"], eps=Y[2009]["basic"], cf=Y[2009]["cf"]),
     "H1 2010": dict(sales=grab(A110, r"Revenue \| \(note 3\) \| # \| # \| #")[:2], ebita=grab(A110, r"EBITA\*\*\* \| # \| # \| #")[:2],
                     eps=grab(A110, r"Basic earnings per share \(in euros\) \| # \| # \| #")[:2], cf=grab(A110, r"before changes in \| # \| # \| #")[:2]),
     "FY 2010": dict(sales=Y[2010]["sales"], ebita=Y[2010]["ebita"], eps=Y[2010]["basic"], cf=Y[2010]["cf"]),
     "H1 2011": dict(sales=grab(A111, r"Revenue \| \(note 3\) \| # \| # \| #")[:2], ebita=grab(A111, r"EBITA\*\* \| # \| # \| #")[:2],
                     eps=grab(A111, r"Basic earnings per share \(in euros\) \| # \| # \| #")[:2], cf=grab(A111, r"before changes in operating assets \| # \| #")),
     "FY 2011": dict(sales=Y[2011]["sales"], ebita=Y[2011]["ebita"], eps=Y[2011]["basic"], cf=Y[2011]["cf"]),
     "H1 2012": dict(sales=grab(H112, r"Sales \| # \| # \| \+10%")[::-1], ebita=grab(H112, r"EBITA \| # \| # \| \+10%")[::-1], eps=grab(H112, r"Earnings per share \(€\) \| # \| # \| \+10%")[::-1],
                     cf=[grab(H112, r"operating cash flow increased 5% year-on-year to €# million"), 1140.0]),
     "FY 2012": dict(sales=Y[2012]["sales"], ebita=Y[2012]["ebita"], eps=Y[2012]["basic"], cf=Y[2012]["cf"]),
     "H1 2013": dict(sales=grab(A113, r"Revenue \| 3 \| # \| #"), ebita=grab(A113, r"EBITA\*\*\* \| # \| #"), eps=grab(A113, r"\(in euros per share\) \| # \| #"),
                     cf=grab(A113, r"in operating assets and liabilities \| # \| #"))}
AH12 = "FCECO026861_20120801"
assert grab(AH12, r"before changes in operating assets and \| # \| #") == [1199, 1140]
WANT = {"H1 2010": ([8571, 7755], [1225, 791], [2.86, 1.43], [1167, 770]), "H1 2011": ([10336, 8571], [1372, 1225], [3.0, 2.86], [1146, 1167]),
        "H1 2012": ([11408, 10336], [1505, 1372], [1.65, 1.5], [1199, 1140]), "H1 2013": ([11430, 11408], [1482, 1505], [1.52, 1.62], [1069, 1199])}
for k, w in WANT.items():
    assert tuple(R[k][x] for x in ("sales", "ebita", "eps", "cf")) == w, (k, R[k])
# (quarter, document, what, results on hand, further sources, reported and organic growth as stated, the sentences that state them)
WHAT = [
    ("Q4 2009", E09, "annual results", "FY 2009", [A09], -13.3, -10.0, 4088, ("Fourth quarter 2009 sales reached €4,088 million, down 10.0% like-for-like", "Sales were down 13.3% on a current structure and exchange rate basis"),
     "Q1 2010 print (first-quarter sales, 21 April)", "First-quarter 2010 sales will be released on April 21, 2010"),
    ("Q1 2010", S110, "first-quarter sales", "FY 2009", [], 2.3, 2.3, 3910, ("first-quarter sales of €3,910 million, up 2.3% on a current structure and exchange rate basis. Like-for-like sales were also up 2.3%",),
     "Q2 2010 print (first-half results, 30 July)", "2010 half year results and second quarter sales will be released on July 30, 2010"),
    ("Q2 2010", H110, "first-half results", "H1 2010", [A110], 18.5, 10.2, 4661, ("Second quarter 2010 sales reached €4,661 million, up 18.5% on a current structure and exchange rate basis. Like-for-like sales were up 10.2%",),
     "Q3 2010 print (third-quarter sales, 20 October)", "Third-quarter 2010 sales will be released on October 20, 2010"),
    ("Q3 2010", S310, "third-quarter sales", "H1 2010", [], 37.9, 11.9, 5446, ("sales of €5,446 million, up 37.9% on a current structure and exchange rate basis. Like-for-like sales were also up 11.9%",),
     "Q4 2010 print (annual results, 17 February)", "2010 full year results and fourth quarter sales will be released on February 17, 2011"),
    ("Q4 2010", E10, "annual results", "FY 2010", [A10], 36.1, 12.1, 5563, ("Fourth quarter 2010 sales reached €5,563 million, up 36.1% on a current structure and exchange rate basis. Like-for-like sales were up 12.1%",),
     "Q1 2011 print (first-quarter sales, 20 April)", "First-quarter 2011 sales will be released on April 20, 2011"),
    ("Q1 2011", S111, "first-quarter sales", "FY 2010", [], 26.5, 11.8, 4944, ("first-quarter sales of €4,944 million, up 26.5% on a current structure and exchange rate basis. Like-for-like sales were also up 11.8%",),
     "Q2 2011 print (first-half results, 29 July)", "2011 half year results and second quarter sales will be released on July 29, 2011"),
    ("Q2 2011", H111, "first-half results", "H1 2011", [A111], 15.7, 8.8, 5392, ("Second quarter 2011 sales reached €5,392 million, up 15.7% on a current structure and exchange rate basis. Like-for-like sales were up 8.8%",),
     "Q3 2011 print (third-quarter sales, 20 October)", "Third-quarter 2011 sales will be released on October 20, 2011"),
    ("Q3 2011", S311, "third-quarter sales", "H1 2011", [], 4.6, 7.7, 5697, ("sales of €5,697 million, up 4.6% on a current structure and exchange rate basis. Organic growth reached 7.7%",),
     "Q4 2011 print (annual results, 22 February)", "2011 full year results and fourth quarter sales will be released on February 22, 2012"),
    ("Q4 2011", E11, "annual results", "FY 2011", [A11], 14.2, 6.1, 6354, ("Total 6,354 +6.1% +14.2%",),
     "Q1 2012 print (first-quarter sales, 20 April)", "First-quarter 2012 sales will be released on April 20, 2012"),
    ("Q1 2012", S112, "first-quarter sales", "FY 2011", [], 9.4, 0.4, 5411, ("first-quarter sales of €5,411 million, up 9.4% on a current structure and exchange rate basis. Like-for-like sales were slightly up at 0.4%",),
     "Q2 2012 print (first-half results, 1 August)", "2012 half year results and second quarter sales will be released on August 1, 2012"),
    ("Q2 2012", H112, "first-half results", "H1 2012", [], 11.2, 0.1, 5997, ("Second quarter 2012 sales were €5,997 million, up 11.2% driven by acquisition integration and favorable currency impact. Like-for-like sales were up 0.1% in this quarter",),
     "Q3 2012 print (third-quarter sales, 25 October)", "Third-quarter 2012 sales will be released on October 25, 2012"),
    ("Q3 2012", S312, "third-quarter sales", "H1 2012", [], 7.1, -1.9, 6099, ("sales of €6,099 million, up 7.1% year-on-year on current structure and exchange rate basis. Organic sales were down 1.9%",),
     "Q4 2012 print (annual results, 21 February)", "2012 full year results will be released on February 21, 2013"),
    ("Q4 2012", E12, "annual results", "FY 2012", [A12], 2.0, -1.2, 6439, ("Fourth quarter 2012 sales reached €6,439 million, up 2% on a current structure and exchange rate basis and down 1.2% on comparable basis", "Group 6,439 -1.2% +2.0% 23,946 -0.7% +7.2%"),
     "Q1 2013 print (first-quarter sales, 23 April)", "First-quarter 2013 sales will be released on April 23, 2013"),
    ("Q1 2013", S113, "first-quarter revenue", "FY 2012", [], -3.7, -2.7, 5211, ("revenues of €5,211 million, down 3.7% year-on-year on current structure and exchange rate basis. Organic revenues were down 2.7%",),
     "Q2 2013 print (first-half results, 31 July)", None),
    ("Q2 2013", H113, "first-half results", "H1 2013", [A113], 3.7, 2.6, 6219, ("Second quarter 2013 revenues were €6,219 million, up 3.7% on a current structure and exchange rate basis. Like-for-like revenues were up 2.6% in this quarter",),
     "Q3 2013 print (third-quarter revenue, 25 October)", "Third quarter 2013 revenues will be released on October 25, 2013"),
    ("Q3 2013", S313, "third-quarter revenue", "H1 2013", [], -3.2, 0.7, 5901, ("revenues of €5,901 million, down 3.2% year-on-year on current structure and exchange rate basis. Organic revenues were up 0.7%",),
     "Q4 2013 print (annual results, 20 February)", "2013 full year results and fourth quarter revenues will be released on February 20, 2014")]
quote(S113, "July 31, 2013")
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
prior = {"Q4 2008": 4713.0, "Q1 2009": 3822.0, "Q2 2009": 3933.0, "Q3 2009": 3950.0}
for q, v in prior.items():
    assert next(p for p in BASE["prints"] if p["quarter"] == q)["raw"]["rev_m"] == v, q
grab(E12, r"Total \| (?=6,312)# \| #")
EPSNOTE = {"FY 2012": " (without the goodwill write-downs, the company's figure)"}
NEWP = []
RELEASED = {H111: "2011-07-29"}      # the release's own day where the print counts from the next one
for quarter, f, what, per, also, rep, org, s, says, nextp, nq in WHAT:
    for x in says + ((nq,) if nq else ()):
        quote(f, x)
    s, s0 = float(s), 6312.0 if quarter == "Q4 2012" else prior[f"{quarter[:3]}{int(quarter[3:]) - 1}"]      # 2011 restated in the accounts of 2012
    prior[quarter] = s
    assert abs(rep - (s / s0 - 1) * 100) < 0.11, (quarter, rep, s, s0)
    r, day = R[per], PUB(f)
    m = [r["ebita"][i] / r["sales"][i] * 100 for i in (0, 1)]
    p = {"quarter": quarter, "fy": int(quarter[3:]), "q": int(quarter[1]), "published": day, "source": SID[f], "also": [SID[x] for x in also],
         "release": f"{MON[int(RELEASED.get(f, day)[5:7]) - 1]} {int(RELEASED.get(f, day)[8:])}, {what}", "release_time": SRC[SID[f]]["filed"], "raw": {"rev_m": s, "rev_prior_m": s0, "results": r},
         "sales_b": round(s / 1000, 4), "sales_pct": rep, "org_pct": org,
         "fwd_note": f"organic sales {org:+.1f}% in the quarter as stated (comparable structure and exchange rates); {rep:+.1f}% as reported", "period": per,
         "results_new": "results" in what, "ebita_margin": round(m[0], 2), "ebita_margin_bp": round((m[0] - m[1]) * 100, 1), "eps": r["eps"][0], "eps_prior": r["eps"][1],
         "eps_pct": pct(*r["eps"]), "cf_m": r["cf"][0], "cf_prior_m": r["cf"][1], "cf_pct": pct(*r["cf"]), "next_print": nextp}
    if what == "annual results":
        fy = p["fy"]
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": adj[1] if fy == 2012 else Y[fy]["dil"][0], "revenue_eur_b": round(Y[fy]["sales"][0] / 1000, 4),
                          "shares_m": round(SHD[fy], 3), **actuals(fy),
                          "normalization_note": (f"FY12 is the company's own EPS without its non-recurring goodwill write-down (€3.73 a basic share, against €3.39 as reported)" if fy == 2012 else
                                                 f"FY{fy % 100:02d} from the accounts published with the annual results release (€{Y[fy]['dil'][0]:.2f} diluted)")}
    NEWP.append(p)

# ══════════════════════════════════════════════════════════════════
# 5. Objectives. Words ("low single-digit", "flat to slightly positive", "stable to slightly up") are not figures; a figure 'around' which a number stands is
# ══════════════════════════════════════════════════════════════════
NEWG = []


def guide(fy, f, what, words, org=None, margin=None, base=None, more=()):
    """base: the last full year's EBITA margin on the basis the margin objective names, with its note"""
    for s in (*words.split(" […] "), *more):       # […]: two sentences of one document, quoted together
        quote(f, s)
    g = {"fy": fy, "published": PUB(f), "source": SID[f], "doc": what, "words": norm(words), "translation": norm(words)}
    for k, v in (("org_pct", org), ("margin_pct", margin)):
        if v is not None:
            g[k] = v
    if base:
        g["margin_base"], g["margin_base_note"], g["margin_base_source"] = base
    g["english"] = True
    NEWG.append(g)


x09 = grab(E09, r"Total \| 15,793 \| (?=2,044)# \| #")
assert x09 == [2044, 12.9], x09
B10a = (round(2044 / 15793 * 100, 2), "FY09 EBITA €2,044M before restructuring costs and a one-off pension gain / sales €15,793M", SID[E09])
x09r = grab(H110, r"Total \| 15,793 \| (?=2,018)# \| #")
assert x09r == [2018, 12.8], x09r
B10b = (round(2018 / 15793 * 100, 2), "FY09 EBITA before restructuring costs and a one-off pension gain as the first-half 2010 release restates it, €2,018M / sales €15,793M", SID[H110])
quote(E10, "EBITA was €2,940 million, or 14.5% of sales")
quote(E10, "total Group sales exceeded the €20 billion for the first time (€20,228 million)")
B11a = (round(2940 / 20228 * 100, 2), "FY10 pro forma EBITA with twelve months of Areva Distribution, €2,940M / sales €20,228M", SID[E10])
assert grab(A111, r"before acquisition and integration costs \| (?=1 413)# \| # \| #") == [1413, 1243, 2962]
B11b = (round((2940 + 2962 - 2931) / 20228 * 100, 2), "FY10 pro forma EBITA €2,940M before acquisition and integration costs of €31M / sales €20,228M", SID[A111])
x11 = grab(E11, r"Adjusted EBITA \| 2,704 \| 2,910 \| 2,048 \| 3,019 \| 3,033 \| 1,434 \| #")
assert x11 == 3232
B12 = (round(3232 / 22387 * 100, 2), "FY11 adjusted EBITA (before restructuring costs and other operating items) €3,232M / sales €22,387M", SID[E11])
assert (B10a[0], B10b[0], B11a[0], B11b[0], B12[0]) == (12.94, 12.78, 14.53, 14.69, 14.44), (B10a, B10b, B11a, B11b, B12)
guide(2010, E09, "annual results release 2009", "we target a return to topline growth at low single-digit on organic basis and an improvement of profitability with an EBITA margin of around 14% before restructuring costs and impact of integration of Areva Distribution", margin=[14.0, 14.0], base=B10a)
guide(2010, S110, "first-quarter 2010 sales release", "Q1 sales performance supports our full year targets set earlier this year, with low single-digit organic sales growth, and an EBITA margin of around 14% before restructuring costs, excluding impact of integration of Areva Distribution upon closing", margin=[14.0, 14.0], base=B10a)
guide(2010, H110, "first-half 2010 results release", "now expect the second half organic sales progression to be broadly in line with the level of the first half, and target a full year EBITA margin of around 15.5% before restructuring costs and consolidation impact of Areva Distribution", margin=[15.5, 15.5], base=B10b)
guide(2010, S310, "third-quarter 2010 sales release", "we now expect second-half organic growth to be at a high single digit rate. We therefore also raise our full-year EBITA margin guidance to a range of "
      "15.5% to 16%, before restructuring costs and consolidation impact of Areva Distribution", margin=[15.5, 16.0], base=B10b)
guide(2011, E10, "annual results release 2010", "we target a solid organic sales growth of 6% to 9%, and an EBITA margin of 15.0% to 15.5% of sales, a raise from the 14.5% level in 2010 on pro-forma basis",
      org=[6.0, 9.0], margin=[15.0, 15.5], base=B11a)
guide(2011, S111, "first-quarter 2011 sales release", "The Group confirms its full year organic growth target of 6% to 9% and its full year EBITA margin target of 15.0% to 15.5% of sales",
      org=[6.0, 9.0], margin=[15.0, 15.5], base=B11a)
guide(2011, H111, "first-half 2011 results release", "Schneider Electric confirms its full year organic growth target of 6% to 9% […] Schneider Electric targets a solid EBITA progression and an EBITA margin of around 15%, before acquisition and integration costs and consolidation impact "
      "of acquisitions announced this year", org=[6.0, 9.0], margin=[15.0, 15.0], base=B11b)
guide(2011, S311, "third-quarter 2011 sales release", "Schneider Electric now expects its 2011 organic growth to fall comfortably within its target range of 6% to 9% […] Schneider Electric now targets a full-year EBITA margin of about 14% before acquisition and integration costs and consolidation impact of 2011 acquisitions",
      org=[6.0, 9.0], margin=[14.0, 14.0], base=B11b)
guide(2012, E11, "annual results release 2011", "the Group expects flat to slightly positive organic growth for sales and an adjusted EBITA margin between 14% and 15%", margin=[14.0, 15.0], base=B12)
guide(2012, S112, "first-quarter 2012 sales release", "the Group continues to expect flat to slightly positive organic growth for sales and an adjusted EBITA margin between 14% and 15%",
      margin=[14.0, 15.0], base=B12)
guide(2012, H112, "first-half 2012 results release", "the Group confirms its full year outlook of flat to slightly positive organic growth for sales and an adjusted EBITA margin between 14% and 15%",
      margin=[14.0, 15.0], base=B12)
guide(2012, S312, "third-quarter 2012 sales release", "Schneider Electric now expects its organic sales growth for the full year 2012 to be flat to slightly negative. However, the Group reaffirms its full "
      "year adjusted EBITA margin target of 14% to 15% of sales", margin=[14.0, 15.0], base=B12)
guide(2013, E12, "annual results release 2012", "the Group targets a low-single digit organic growth in sales and a stable to slightly up adjusted EBITA margin for the year 2013")
guide(2013, S113, "first-quarter 2013 revenue release", "the Group confirms its targets of a low-single digit organic growth in revenues and of a stable to slightly up adjusted EBITA margin for the year 2013")
guide(2013, H113, "first-half 2013 results release", "the company maintains its targets of a low-single digit organic growth in revenues and of a stable to slightly up adjusted EBITA margin for the year 2013")
guide(2013, S313, "third-quarter 2013 revenue release", "the Group now targets for 2013 stable to limited organic revenue growth and a stable to slightly up adjusted EBITA margin on constant FX and scope basis")

NEWD = [{"published": PUB(f), "source": SID[f], "annual": DV[y], "note": f"the dividend for {y} proposed to the shareholders"} for y, f in ((2009, E09), (2010, E10), (2011, E11), (2012, E12))]

# ══════════════════════════════════════════════════════════════════
# 6. Dated notes (display only), the 2-for-1 split and the CLOUD readings
# ══════════════════════════════════════════════════════════════════
NEWN = []


def note(kind, f, en, *says):
    for s in says:
        quote(f, s)
    NEWN.append({"kind": kind, "published": PUB(f), "source": SID[f], "text": en})


note("areva", DEAL, "Pending: with Alstom, the agreement to buy Areva T&D was signed on 20 January 2010; Schneider Electric is to take the distribution business. Subject to approvals, closing "
     "expected in spring 2010; in no figure here", "signed today the agreement with Areva for the acquisition of Areva T&D", "is expected to occur in Spring 2010")
note("impairment", E09, "2009 net income is after €313M of restructuring costs and €120M of write-downs of intangibles, and includes a one-off pension gain of €92M before tax; the company's adjusted net "
     "income of €1,060M comes without a per-share figure, so all of them stay in EPS", "The net income includes impairment of goodwill and intangibles for €120 million")
note("scrip", SCRIP, "Dividend for 2009 paid in cash or in shares: the new shares are 1.7% of the capital, from 1 June 2010; EPS and prices as published and as traded",
     "the issuance of 4,345,794 new shares (1.7% of its share capital)", "on Euronext Paris on June 1, 2010")
note("areva", CLOSED, "The purchase of Areva T&D closed on 7 June 2010: its distribution business passes to Schneider Electric; organic growth leaves it out",
     "proceed today with the closing of the transaction with Areva for the acquisition of Areva T&D")
note("areva", S310, "Areva's distribution business is consolidated from June 2010 (€629M of Q3 2010 sales, four months): organic growth leaves it out, reported growth holds it",
     "Areva Distribution 629 - 629 -", "Integrated for the June to September period (4 months)")
note("areva", E10, "Areva's distribution business is consolidated from June 2010 (€1,230M of 2010 sales): organic growth leaves it out, reported growth holds it",
     "It generated sales of €1,230 million")
note("telvent", TELV, "Pending: a cash offer for Telvent GIT (software for power grids, oil and gas, water and transport) at $40 a share, agreed with its board; in no figure here",
     "the signing of a definitive agreement with Telvent GIT, SA", "Schneider Electric will make a cash tender offer for all of Telvent’s shares at a price of $40 per share")
note("telvent", TDONE, "The offer for Telvent is complete: about 97% of its shares were tendered by 30 August 2011, which gives Schneider Electric control; organic growth leaves it out",
     "This represents approximately 97% of Telvent’s issued shares, giving Schneider Electric control of Telvent")
note("telvent", E11, "Acquisitions added €436M to Q4 2011 sales, Telvent €260M of it: organic growth leaves them out, reported growth holds them",
     "Scope impact contributed €436 million to Q4 sales or +7.8% of growth. This includes mainly Telvent (€260 million reported under Infrastructure business)")
note("impairment", S312, "The company says it may have to book a one-time non-cash charge of €100M to €200M on its Buildings business at year-end; in no figure here",
     "the Group may have to book a one-time non-cash charge on the assets of Buildings", "€100 million and €200 million")
note("impairment", E12, "2012 net income is after a €250M write-down of the Buildings goodwill (€183M after tax); the EPS used here, €3.73, is the company's own figure without it (€3.39 as reported)",
     "a non-recurring non-cash charge of €250 million related to the impairment of goodwill in the Buildings business. This charge resulted in a net impact after tax of €183 million")
note("invensys", OFFER, "Pending: a recommended offer for Invensys plc (industrial automation) in cash and new shares, about £3.4bn; in no figure here",
     "it has reached an agreement on the terms of a recommended offer by Schneider Electric to acquire the entire issued and to be issued share capital of Invensys plc", "£3.4bn")
note("invensys", S313, "Pending: Invensys' shareholders approved the offer on 10 October 2013; regulatory approvals are open, so its effect starts in 2013 or in 2014; in no figure here",
     "more than 99% of shareholders who voted approved the offer", "remains subject to regulatory approvals mentioned in the Scheme document")

quote(A111, "the share par value split will take effect on 2 September 2011")
SPLIT = {"published": PUB(A111), "source": SID[A111], "effective": "2011-09-02", "ratio": 2, "label": "two-for-one",
         "note": "'Effective on 2 September 2011, instead of every EUR 8 nominal value share held on that date, shareholders will receive two shares of EUR 4 nominal value' (half-year "
                 "financial report to 30 June 2011); per-share figures published before that day are divided by 2, share counts multiplied by 2"}
quote(A111, "instead of every EUR 8 nominal value share held on that date, shareholders will receive two shares of EUR 4 nominal value")
assert [_day(v["date"]) for v in _c["events"]["splits"].values() if _day(v["date"]) > "2007-12-31"] == ["2011-09-02"]

READS = []
for f, y, applies_text, says in (
        (R11, 2011, "the document de référence 2011 names the cloud as a growth driver of its data-centre power business ('la migration vers le Cloud'; translation: the migration to the Cloud), not among its risk "
                    "factors", "sont restés inchangés avec la migration vers le Cloud et des Data"),
        (R12, 2012, "the document de référence 2012 names the cloud as a growth driver of its data-centre power business, while companies' own server rooms grow more slowly ('la migration vers le Cloud'; translation: "
                    "the migration to the Cloud), not among its risk factors", "avec la migration vers le Cloud et vers des centres de données")):
    quote(f, says)
    READS.append({"theme": "CLOUD", "published": PUB(f), "source": SID[f], "applies": False, "text": applies_text, "searched": "cloud, informatique en nuage"})

# ══════════════════════════════════════════════════════════════════
# 7. The closes as traded against the prices the company prints (Euronext Paris)
# ══════════════════════════════════════════════════════════════════
fr = lambda f, rx: grab(f, rx, 0, "fr")
PB = {}
for y, f, hi, lo in ((2009, R09, r"- plus haut \| # \| #", r"- plus bas \| # \| #"), (2010, R10, r"• plus haut \| # \| #", r"• plus bas \| # \| #"),
                     (2011, R11, r"• plus haut \(1\) \| # \| #", r"• plus bas \(1\) \| # \| #"), (2012, R12, r"• plus haut \| # \| #", r"• plus bas \| # \| #")):
    cl = r"Dernier cours de l’année \(en euros\)" + (r" \(1\)" if y == 2011 else "") + r" \| # \| #"
    PB[str(y)] = {"source": SID[f], "high_low_close": [fr(f, hi)[0], fr(f, lo)[0], fr(f, cl)[0]]}
for y, x in PB.items():
    k = 2 if y in ("2009", "2010") else 1
    dd = [d for d in DAYS if d[:4] == y]
    have = [max(PX[d][0] for d in dd) * k, min(PX[d][1] for d in dd) * k, PX[dd[-1]][2] * k]
    if y in ("2010", "2012"):                      # Yahoo lacks these years' short sessions of 24 and 31 December, the last one the report's last price: high and low are compared
        assert dd[-1] == {"2010": "2010-12-30", "2012": "2012-12-28"}[y] and x["high_low_close"][2] == {"2010": 112.0, "2012": 54.83}[y]
        x["high_low_close"][2] = None
    assert all(b is None or abs(a - b) < 0.0151 for a, b in zip(have, x["high_low_close"])), (y, have, x)

F["_doc"] = BASE["_doc"].replace("2008-2009, generated by retro/generators/su/gen_su.py", "2008-2013, generated by retro/generators/su/gen_su.py and gen_su_2010.py")
assert F["_doc"] != BASE["_doc"] and not set(SRC) & set(BASE["sources"])
F["sources"].update(SRC)
F["history_vintages"] += NEWV
F["prints"] += NEWP
F["guides"] += NEWG
F["dividends"] += NEWD
F["notes"] += sorted(NEWN, key=lambda n: n["published"])
F["splits"] = [SPLIT]
F["theme_reads"] = READS
F["price_basis"]["years"].update(PB)
# every earlier fact unchanged
for k, v in BASE.items():
    if isinstance(v, list) and k != "splits":
        assert F[k][:len(v)] == v, k
    elif k not in ("_doc", "sources", "price_basis", "splits"):
        assert F[k] == v, k
assert BASE["splits"] == [] and all(F["sources"][k] == v for k, v in BASE["sources"].items()) and all(F["price_basis"]["years"][k] == v for k, v in BASE["price_basis"]["years"].items())
for k in ("history_vintages", "prints", "guides", "dividends", "notes"):
    days = [x["published"] for x in F[k]]
    assert (days == sorted(days) or k == "notes") and min(x["published"] for x in F[k][len(BASE[k]):]) > "2009-12-31", k

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    same = open(OUT, encoding="utf-8").read() == out
    print("identical" if same else "DIFFERS", n, "strings")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_su_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", n, "strings")
