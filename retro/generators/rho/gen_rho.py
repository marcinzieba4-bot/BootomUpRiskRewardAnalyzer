#!/usr/bin/env python3
"""
Generate retro/facts/RHO.json (Roche Holding Ltd, SIX Swiss Exchange: RO, Swiss francs) for 2008-2009 from the documents' converted text.

    python3 retro/generators/rho/fetch_rho.py DIR
    python3 -I retro/generators/rho/gen_rho.py DIR [--check]

fetch_rho.py lists the exact URLs. Every raw figure is read by a pattern in its own document, every rate is computed here, every quotation is
asserted, and DIR/checklist_rho.json lists the strings for retro/tools/verbatim.py. The next range appends sources, prints and vintages.
"""
import datetime as dt
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(ROOT, "retro", "facts", "RHO.json")
sys.path[:0] = [os.path.join(ROOT, "retro"), HERE]
import retro_tool  # noqa: E402
from fetch_rho import URLS  # noqa: E402

D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST, SOURCES = {}, {}
_c = retro_tool.chart("RO.SW")
_off = _c["meta"]["gmtoffset"]
_day = lambda t: dt.datetime.fromtimestamp(t + _off, dt.timezone.utc).date().isoformat()
_q = _c["indicators"]["quote"][0]
PX = {_day(t): _q["close"][i] for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None and _q["volume"][i]}      # a row without volume is no trade
DAYS = sorted(PX)
nxt = lambda day: next(d for d in DAYS if d > day)
_TXT = {}


def text(f):
    if f not in _TXT:
        with open(os.path.join(D, f + ".txt"), encoding="utf-8", errors="replace") as fh:
            _TXT[f] = re.sub(r"\s+", " ", fh.read())
    return _TXT[f]


def quote(f, s):
    """Assert s (whitespace collapsed) is in document f; record it for verbatim.py."""
    s = re.sub(r"\s+", " ", s)
    assert s in text(f), (f, s[:200])
    lst = CHECKLIST.setdefault(os.path.join(D, f + ".txt"), [])
    if s not in lst:
        lst.append(s)
    return s


N = r"(\(?[-–+]?\d{1,3}(?:,\d{3})*(?:\.\d+)?\)?)"      # a figure: commas between thousands, a decimal point, brackets or a dash for a minus


def num(t):
    neg = t.startswith("(") or t[0] in "-–"
    return (-1 if neg else 1) * float(re.sub(r"[(),+–-]", "", t))


def grab(f, pat, nth=0, after=None):
    """The figures at the '#' marks of the nth match of a pattern (after an anchor); the matched text goes to the checklist."""
    t = text(f)
    lo = 0 if after is None else re.search(after, t).start()
    ms = list(re.finditer(pat.replace("#", N), t[lo:]))
    assert len(ms) > nth, (f, pat, len(ms))
    quote(f, ms[nth].group(0))
    v = [num(x) for x in ms[nth].groups()]
    return v[0] if len(v) == 1 else v


def source(sid, f, title, supports, published, filed):
    SOURCES[sid] = {"published": published, "filed": filed, "title": title, "url": URLS[f], "supports": supports, "file": f + ".txt"}
    return f


pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
# ══════════════════════════════════════════════════════════════════
# 1. Sources. A report before 2007 is dated by the general meeting that received it (the latest day it can have come out); 'evidence' in the
#    'dates' block says what dates each release. Roche releases before the open; each counts from the next trading day.
# ══════════════════════════════════════════════════════════════════
NEXT = "so used from the next trading day"
agm = lambda day: f"dated by the annual general meeting of {day} it was presented to, the latest day it can have been published"
AR99 = source("RH1", "ar1999", "Roche Annual Report 1999", "1997-1999 results before special items, share prices", "2000-05-09", agm("9 May 2000"))
AR00 = source("RH2", "ar2000", "Roche Annual Report 2000", "1999-2000 results on an adjusted basis, share prices before and after the Givaudan spin-off", "2001-04-03", agm("3 April 2001"))
AR02 = source("RH3", "ar2002", "Roche Annual Report 2002", "2001-2002 results on an adjusted basis", "2003-04-01", agm("1 April 2003"))
AR03 = source("RH4", "ar2003", "Roche Annual Report 2003", "2003 results, share prices", "2004-04-06", agm("6 April 2004"))
FR05 = source("RH5", "fr2005", "Roche Finance Report 2005", "2004-2005 results before exceptional items", "2006-02-27", agm("27 February 2006"))
AR06 = source("RH6", "ar2006", "Roche Annual Report 2006 (Business Report and Finance Report)", "ten-year overview, 2006 results, share prices", "2007-03-05", agm("5 March 2007"))
HY07 = source("RH7", "hy2007", "Roche Half-Year Report 2007", "H1 2007 results", "2007-07-19", f"released 2007-07-19, {NEXT}")
S307 = source("RH8", "9m2007", "Roche nine-month 2007 sales release (reprinted by World Pharma News)", "nine-month 2007 sales growth, 2007 outlook", "2007-10-19",
              f"reprint dated 2007-10-19, {NEXT}")
AR07 = source("RH9", "ar2007", "Roche Annual Report 2007 (Business Report and Finance Report)", "2007 results, ten-year overview, dividend, 2008 outlook, share prices", "2008-01-30",
              f"released 2008-01-30 with the annual results, {NEXT}")
H108 = source("RH10", "h12008", "Roche half-year 2008 release (reprinted by Swiss-Press)", "H1 2008 sales and operating margin, 2008 outlook", "2008-07-21", f"released 2008-07-21, {NEXT}")
S308 = source("RH11", "9m2008", "Roche nine-month 2008 sales release (reprinted by World Pharma News)", "nine-month 2008 sales growth, outlook", "2008-10-21", f"released 2008-10-21, {NEXT}")
AR08 = source("RH12", "ar2008", "Roche Annual Report 2008 (Business Report and Finance Report)", "2008 results, ten-year overview, dividend, 2009 outlook, share prices", "2009-02-04",
              f"released 2009-02-04 with the annual results, {NEXT}")
S109 = source("RH13", "q12009", "Roche first-quarter 2009 sales release (reprinted by World Pharma News)", "Q1 2009 sales growth, outlook", "2009-04-16", f"released 2009-04-16, {NEXT}")
S309 = source("RH14", "9m2009", "Roche nine-month 2009 sales release (reprinted by PharmaNews.eu)", "nine-month 2009 sales growth, Tamiflu", "2009-10-15", f"released 2009-10-15, {NEXT}")
ed = lambda sid, f, title, supports, day: source(sid, f, title, supports, nxt(day), f"filed with the SEC on {day}, {NEXT}")
VE1 = ed("RH15", "ventana1", "Roche media release on the Ventana merger agreement (SEC, Schedule TO exhibit (a)(5)(xvii))", "Ventana offer price", "2008-01-22")
VE2 = ed("RH16", "ventana2", "Roche media release on the completed Ventana offer (SEC, Schedule TO exhibit (a)(5)(xxi))", "Ventana completion", "2008-02-19")
GE1 = ed("RH17", "genentech1", "Roche media release on the Genentech tender offer (SEC, Schedule TO exhibit (a)(5)(xxxvii))", "Genentech offer", "2009-02-09")
GE2 = ed("RH18", "genentech2", "Roche investor update on its bond offerings (SEC, Schedule TO exhibit (a)(5)(xxxxiii))", "bond financing", "2009-03-02")
GE0 = ed("RH20", "genentech0", "Genentech Form 10-Q for the quarter to June 2008 (SEC)", "Roche's proposal of 21 July 2008", "2008-08-05")
GE3 = ed("RH19", "genentech3", "Roche media release on the Genentech merger agreement (SEC, Schedule TO exhibit (a)(5)(li))", "Genentech price", "2009-03-12")
SID = {s["file"][:-4]: k for k, s in SOURCES.items()}
PUB = lambda f: SOURCES[SID[f]]["published"]
for f, s in ((AR99, "At the next Annual General Meeting, scheduled for 9 May 2000"), (AR00, "At the Annual General Meeting on 3 April 2001"), (AR02, "Next Annual General Meeting: 1 April 2003"),
             (AR03, "Annual General Meeting on 6 April 2004"), (FR05, "Annual General Meeting on 27 February 2006"), (AR06, "Next Annual General Meeting: 5 March 2007"),
             (AR07, "Next Annual General Meeting: 4 March 2008"), (HY07, "approved for issue by the Board of Directors on 18 July 2007"), (S307, "19 October 2007"), (H108, "July 21, 2008 | by Roche"),
             (S308, "25 October 2008"), (S109, "22 April 2009"), (S309, "16 October 2009"), (VE1, "January 22, 2008"), (VE2, "February 19, 2008"), (GE1, "Basel, 9 February 2009"),
             (GE2, "Basel, 27 February 2009"), (GE3, "12 March 2009")):
    quote(f, s)
DATES = {"RH7": "SEC, Ventana Schedule TO of 2007-07-20: 'Roche Half-Year Results 2007, July 19, 2007'", "RH8": "the reprint's own date; news items date the release 16 October 2007",
         "RH9": "Swiss-Press reprints the German release dated 30.01.2008 08:47 (https://www.swiss-press.com/roche-erreicht-2007-erneut-operatives/226213); the report's file was closed the same day",
         "RH11": "news item of 21 October 2008 (domain-b.com, 'Roche confirms plans to acquire remaining 44 per cent in Genentech'); the reprint is dated 25 October 2008",
         "RH12": "news items of 4 February 2009 (Emirates 24/7 after Reuters); the report's file was closed that morning; its finance report is an exhibit to the Schedule TO of 9 February 2009",
         "RH13": "The Pharma Letter, 16 April 2009; the reprint is dated 22 April 2009", "RH14": "the release's own dateline as a search result shows it; the reprint is dated 16 October 2009"}

# ══════════════════════════════════════════════════════════════════
# 2. Annual history: diluted EPS before the one-offs, each year from the latest report that prints it on that basis
# ══════════════════════════════════════════════════════════════════
A = {y: {} for y in range(1997, 2009)}
e97 = grab(AR99, r"Net income 391 452 # d\) # # e\) Equity")      # per 1-franc security of before the 100-for-1 split
quote(AR99, "1997 net income and related key ratios are shown before special charges")
quote(AR99, "1997 net income and related key ratios are shown before special charges. Net loss after special charges amounts to CHF 235 per share and non-voting equity security.")
e00 = grab(AR00, r"non-voting equity security \(CHF\) # # # #", 0, r"Net income 8,647 5,764 \+50 5,014 4,401 \+14 Diluted")
e02 = grab(AR02, r"non-voting equity security \(CHF\) # # – # # –17")
e03 = grab(AR03, r"Diluted \(CH F\) # # – – # #")
EP = r"Earnings per share \(diluted\) \(CHF\) # # # #"
e05, e06, e07, e08, eh = grab(FR05, EP), grab(AR06, EP), grab(AR07, EP), grab(AR08, EP), grab(HY07, EP)
assert e97 == [496, 509, 583] and e00 == [1024, 668, 596, 510] and e02 == [-4.80, 4.37, 4.49, 5.38] and e03[:3] == [3.87, -1.25, 3.61], (e97, e00, e02, e03)
assert e05[:2] == [6.98, 5.07] and e06[:2] == [9.03, 7.14] and e07[:2] == [11.16, 9.03] and e08[:2] == [10.28, 11.16] and eh[:2] == [5.62, 4.56]
EPS = {1997: e97[0] / 100, 1998: e97[1] / 100, 1999: e00[3] / 100, 2000: e00[2] / 100, 2001: e02[3], 2002: e02[2], 2003: e03[0], 2004: e05[1], 2005: e06[1], 2006: e07[1], 2007: e08[1], 2008: e08[0]}
quote(AR02, "They exclude special items and include only the continuing businesses.")
quote(AR02, "Amortisation of intangible assets (1,520) (1,553) –2 (1,502) (1,533) –2")      # the adjusted basis keeps amortisation
quote(AR02, "One-time costs of major restructuring and fundamental reorganisations")
quote(AR00, "they exclude special items (impairment charge, gain from sales of Genentech and LabCorp shares, vitamin case, Genentech legal settlements and credit for changes in accounting policy)")
for f in (FR05, AR06, AR07, AR08):
    quote(f, "EPS (continuing businesses before exceptional items) and Core EPS")
quote(AR08, "core net income, which additionally excludes amortisation of intangible assets")
# the ten-year overviews, 'as reported'
ov = lambda f, a, b: grab(f, a) + grab(f, b)
sal06 = ov(AR06, r"Sales # # # EBITDA 5,076", r"2000 2001 2002 2003 2004 2005 2006 # # # # # # # 11,126")
sal07 = ov(AR07, r"Sales # # # EBITDA 6,423", r"2001 2002 2003 2004 2005 2006 2007 # # # # # # # 6,438")
sal08 = ov(AR08, r"Sales # # # EBITDA 8,874", r"2002 2003 2004 2005 2006 2007 2008 # # # # # # # 7,993")
SALES = {**dict(zip(range(1997, 2007), sal06)), **dict(zip(range(1998, 2008), sal07)), **dict(zip(range(1999, 2009), sal08))}
assert all(SALES[y] == v for s0, sal in ((1997, sal06), (1998, sal07), (1999, sal08)) for y, v in zip(range(s0, s0 + 10), sal)), "an overview restates an older year"
REP = {1997: -2.35, 1998: 5.09, 1999: 6.68, 2000: 10.24, 2001: 4.37, 2002: -4.80, 2003: 3.61}
quote(AR06, "in CHF (235) 509 668")
rep = grab(AR07, r"4\.37 \(4\.80\) 3\.61 # # # #")
REP.update(dict(zip((2004, 2005, 2006, 2007), rep)))
REP[2008] = grab(AR08, r"Basic \(CHF\) # Diluted \(CHF\) #")[1]
assert REP[2004] == 7.81 and REP[2007] == 11.16 and REP[2008] == 10.23
# average shares and non-voting equity securities, millions: diluted where a report prints the count, else those in issue
SH = {1997: 862.5627, 1998: 862.5627, 1999: 862.5627}
quote(AR06, "8,625,627 8,625,627 8,625,627")
SH[2000] = grab(AR00, r"in issue used to calculate dilutive earnings per share \(thousands\) #") / 10
s02 = grab(AR02, r"securities in issue used to calculate dilutive earnings per share \(millions\) # #")
SH[2002], SH[2001] = s02
SH[2003] = grab(AR03, r"to calculate dilutive earnings per share \(millions\) # 839")
CNT = r"securities in issue used to calculate diluted earnings per share # # # # Earnings"
c05, c06, c07, c08 = (grab(f, CNT) for f in (FR05, AR06, AR07, AR08))
SH.update({2004: c05[1], 2005: c06[1], 2006: c07[1], 2007: c08[1], 2008: c08[0]})
assert [SH[y] for y in range(2000, 2009)] == [855.2, 855, 839, 859, 860, 860, 862, 862, 861], SH
# the one-off tests of method r2 on the years kept as reported or before one-offs: listed in the README section

# ── the accounts of the latest years ──
OP = {2006: grab(AR06, r"Operating profit before exceptional items # # \+28 \+27"), 2007: grab(AR07, r"Operating profit # # \+23 \+22"),
      2008: [grab(AR08, r"Operating profit before exceptional items 2 12,974 1,187 \(265\) #"), grab(AR08, r"Operating profit 2 13,042 1,648 \(222\) #")]}
S2 = {2006: grab(AR06, r"Sales # # \+18 \+17"), 2007: grab(AR07, r"Sales # # \+10 \+10"), 2008: grab(AR08, r"Sales # # –1 \+6")}
assert OP == {2006: [11730, 9189], 2007: [14468, 11730], 2008: [13896, 14468]} and S2 == {2006: [42041, 35511], 2007: [46133, 42041], 2008: [45617, 46133]}, (OP, S2)
REC = {2006: grab(AR06, r"\(continuing businesses before exceptional items\) # 6,156"), 2007: grab(AR07, r"\(continuing businesses before exceptional items\) # 7,860"),
       2008: grab(AR08, r"\(before exceptional items\) # 9,761")}
TAX = {2006: grab(AR06, r"Income taxes9 # Profit from continuing"), 2007: grab(AR07, r"Income taxes6 # Net income 11,437"), 2008: grab(AR08, r"Income taxes 6 # Net income 10,844")}
PRE = {2006: grab(AR06, r"Profit before taxes # Income taxes9 \(3,436\)"), 2007: grab(AR07, r"Profit before taxes # Income taxes6 \(3,867\)"), 2008: grab(AR08, r"Profit before taxes # Income taxes 6 \(3,317\)")}
CF = {y: grab(f, r"Total cash flows from operating activities #") for y, f in ((2006, AR06), (2007, AR07), (2008, AR08))}
CX = {y: grab(f, r"Purchase of property, plant and equipment # " + N.replace("(", "(?:", 1) + r" Purchase of intangible assets #") for y, f in ((2006, AR06), (2007, AR07), (2008, AR08))}
CASH = {2006: grab(AR06, r"Net cash # 11,215 \+43"), 2007: grab(AR07, r"Net cash # 16,088 \+8"), 2008: grab(AR08, r"Net cash # 17,336 –4")}
DIVS_ = {2006: grab(AR06, r"Dividend per share3\) in CHF # 2\.50"), 2007: grab(AR07, r"Dividend per share3\) in CHF # 3\.40"), 2008: grab(AR08, r"Dividend per share 2\) in CHF # 4\.60")}
assert DIVS_ == {2006: 3.40, 2007: 4.60, 2008: 5.00} and CASH == {2006: 16088, 2007: 17336, 2008: 16682} and CF == {2006: 10329, 2007: 11728, 2008: 12177}, (DIVS_, CASH, CF)
DV = {2006: grab(AR06, r"Sales3 # # – 42,041"), 2007: grab(AR07, r"Group 2 Sales # # – 46,133"), 2008: grab(AR08, r"Sales 2 # # – 45,617")}
LG = r"Local sales growth % (?:Operating profit margin, )?% of sales Pharmaceuticals {y} # [\d.]+ {p} \+[\d.]+ [\d.]+ Diagnostics {y} # [\d.]+ {p} \+[\d.]+ [\d.]+ Group {y} #"
LC = {y: grab(f, LG.replace("{y}", str(y)).replace("{p}", str(y - 1))) for y, f in ((2005, FR05), (2006, AR06), (2007, AR07), (2008, AR08))}      # pharmaceuticals, diagnostics, group
LC[2004] = grab(FR05, r"Pharmaceuticals 2005 \+24\.8 27\.4 2004 # 25\.0 Diagnostics 2005 \+4\.2 20\.5 2004 # 21\.3 Group 2005 \+19\.3 25\.4 2004 #")
assert LC[2007] == [11.4, 5.6, 10.2] and LC[2008] == [4.7, 10.5, 5.9] and LC[2004] == [13.4, 7.7, 11.8], LC


# ── rule T: each change on one accounting basis, from the reports public on 2008-01-04 ──
def thresholds(vals, unit):
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(2 * v[0] - med), "BASE": r(v[0]), "BULL": r(med), "XBULL": r(v[-1])}


ph, dx = {}, {}
ph["1999"], dx["1999"] = grab(AR99, r"Pharmaceuticals 16,487 14,376 \+15 # Diagnostics 5,282 4,616 \+14 #")
ph["2000"], dx["2000"] = grab(AR00, r"Pharmaceuticals 17,686 16,487 \+7 # Diagnostics 6,252 5,282 \+18 #")
ph["2002"], dx["2002"] = grab(AR02, r"Pharmaceuticals 19,306 18,861 \+2 #"), grab(AR02, r"Diagnostics 7,239 6,900 \+5 #")
ph["2003"], dx["2003"] = grab(AR03, r"Pharmaceuticals 21,551 18,872 \+14 #"), grab(AR03, r"Diagnostics 7,409 7,194 \+3 #")
for y in (2004, 2005, 2006):
    ph[str(y)], dx[str(y)] = LC[y][:2]
s05 = grab(FR05, r"Sales1\) # # \+20 \+19")
op97 = grab(AR99, r"3,075 3,535 # # # 1,916")
s97 = grab(AR99, r"14,722 15,966 # # # 2,893")
op00, s00 = grab(AR00, r"Operating profit 7,131 6,421 \+11 # # \+5"), grab(AR00, r"Sales 28,672 27,567 \+4 # # \+8")
op02, s02a = grab(AR02, r"Operating profit \(adjusted basis\) # # \+12"), grab(AR02, r"Sales \(adjusted basis\) # # \+3")
op03, s03 = grab(AR03, r"before exceptional items 6,268 5,448 \+15 \+24 # #"), grab(AR03, r"Sales 31,220 29,453 \+6 \+13 # #")
op05 = grab(FR05, r"Operating profit before exceptional items1\) # # \+33")
assert op97 == [3708, 4371, 5064] and s97 == [18767, 24662, 27567] and op00 == [4301, 4094] and op02 == [4965, 4438] and op03 == [6104, 5223] and op05 == [9025, 6766] and s05 == [35511, 29522]
MG = {"1998": (s97[:2], op97[:2]), "1999": (s97[1:], op97[1:]), "2000": (s00[::-1], op00[::-1]), "2002": (s02a[::-1], op02[::-1]), "2003": (s03[::-1], op03[::-1]), "2005": (s05[::-1], op05[::-1]),
      "2006": ([35511, 42041], [9189, 11730])}
EG = {"1998": [4.96, 5.09], "1999": [5.09, 5.83], "2000": [5.10, 5.96], "2002": [5.38, 4.49], "2005": [5.07, 6.98], "2006": [7.14, 9.03]}
SG = {str(y): [SALES[y - 1], SALES[y]] for y in range(1998, 2007)}
SG["2005"] = [s05[1], s05[0]]                      # continuing businesses in both years; the overview's 2004 holds the consumer health business sold
RULE_T = {}
for k, unit, raw in (("sales", 1, {y: {"m": p} for y, p in SG.items()}), ("op_margin", 10, {y: {"sales_m": a, "profit_m": b} for y, (a, b) in MG.items()}),
                     ("pharma", 1, {y: {"stated": x} for y, x in ph.items()}), ("diag", 1, {y: {"stated": x} for y, x in dx.items()}), ("eps", 1, {y: {"m": p} for y, p in EG.items()})):
    vals = {}
    for y, r in raw.items():
        vals[y] = r["stated"] if "stated" in r else (round((r["m"][1] / r["m"][0] - 1) * 100, 2) if "m" in r else
                                                      round((r["profit_m"][1] / r["sales_m"][1] - r["profit_m"][0] / r["sales_m"][0]) * 10000, 1))
    RULE_T[k] = {"unit": unit, "lower_is_better": False, "values": vals, "raw": raw, "source": "RH1-RH6", "thresholds": thresholds(vals, unit)}

# ══════════════════════════════════════════════════════════════════
# 3. The results published: a half-year or a full year, each against the year before as its own document prints it
# ══════════════════════════════════════════════════════════════════
hs, ho = grab(HY07, r"Sales # # \+15 \+15"), grab(HY07, r"Operating profit # # \+29 \+27")
assert hs == [22827, 19849] and ho == [7477, 5805]
quote(H108, "Operating profit before exceptional items increased 2% for the Group, to 7.0 billion Swiss francs")
m08 = grab(H108, r"The corresponding margin declined # percentage points to #%")
assert m08 == [0.8, 32.0] and round(ho[0] / hs[0] * 100, 1) == 32.8
RES = {"H1 2007": {"sales": hs, "op": ho, "eps": eh[:2], "shares_m": grab(HY07, CNT)[0]},
       "FY 2007": {"sales": S2[2007], "op": OP[2007], "eps": e07[:2], "shares_m": c07[0]},
       "H1 2008": {"margin": [m08[1], round(m08[1] + m08[0], 1)], "eps": None, "shares_m": c07[0]},      # no table and no EPS in the reprint
       "FY 2008": {"sales": S2[2008], "op": OP[2008], "eps": e08[:2], "shares_m": c08[0]}}

# ══════════════════════════════════════════════════════════════════
# 4. The history vintages
# ══════════════════════════════════════════════════════════════════
for f in (AR06, AR07, AR08):
    assert not re.search(r"(?i)\bcyclical", text(f)), (f, "read the wording first")
WHY = {2006: "its Annual Report 2006 describes prescription medicines, cancer medicines first, and diagnostics tests and instruments, and nowhere calls the business cyclical",
       2007: "'except for CellCept, none of our major products is facing patent expiry over the next several years' (Annual Report 2007), which nowhere calls the business cyclical",
       2008: "'The past year was dominated by the global financial and economic crisis. Nevertheless, your company continued to perform strongly' (Annual Report 2008), which nowhere calls the business cyclical"}
for s in ("except for CellCept, none of our major products is", "facing patent expiry over the next several years."):
    quote(AR07, s)
for s in ("The past year was dominated by the global financial and economic crisis. Nevertheless, your com-", "pany continued to perform strongly"):
    quote(AR08, s)
NORM = ("diluted EPS before the one-offs the company lists, amortisation kept, one figure for the share and the non-voting equity security: 1997 before special charges, 1999-2002 "
        "on the company's adjusted basis (continuing businesses, special items out), 2003 continuing businesses as reported, from 2004 'continuing businesses before exceptional items'; "
        "years before the 100-for-1 split of 2001 divided by 100")


def actuals(fy):
    l, f1 = f"FY{fy % 100:02d}", lambda a: f"CHF {a:,.0f}M"
    (o, o0), (s, s0) = OP[fy], S2[fy]
    return {"prev_fy_op_margin": round(o / s * 100, 2), "prev_fy_op_margin_note": f"{l} operating profit before exceptional items {f1(o)} / sales {f1(s)}",
            "prev_fy_rec_margin": round(REC[fy] / s * 100, 2), "prev_fy_sales_growth": pct(s, s0), "prev_fy_op_growth": pct(o, o0), "prev_fy_eps_growth": pct(EPS[fy], EPS[fy - 1]),
            "tax_rate": round(-TAX[fy] / PRE[fy], 4), "tax_note": f"{l} income taxes {f1(-TAX[fy])} / profit before taxes {f1(PRE[fy])}",
            "fcf_label": l, "cf_b": round(CF[fy] / 1000, 4), "fcf_b": round((CF[fy] + sum(CX[fy])) / 1000, 4), "net_debt_b": -CASH[fy] / 1000,
            "groups": [["Pharmaceuticals", DV[fy][0] / 1000, LC[fy][0]], ["Diagnostics", DV[fy][1] / 1000, LC[fy][1]]],
            "groups_basis": f"{l} sales by division, growth in local currencies"}


VINTAGES = []
for fy, f in ((2006, AR06), (2007, AR07), (2008, AR08)):
    ys = range(fy - 9, fy + 1)
    older = [SID[x] for x, y in ((AR99, 1998), (AR00, 2000), (AR02, 2002), (AR03, 2003), (FR05, 2004), (AR06, 2005)) if y in ys and x != f]
    VINTAGES.append({
        "published": PUB(f), "sources": [SID[f]] + older, "company": "Roche Holding Ltd", "exchange": "SIX Swiss Exchange", "listed_symbol": "RO", "fy_label": f"FY{fy % 100:02d}",
        "business_line": "prescription medicines and diagnostics; majority holdings in Genentech and Chugai, consolidated",
        "eps_normalized": {str(y): round(EPS[y], 4) for y in ys}, "eps_reported": {str(y): REP[y] for y in ys}, "revenue_chf_b": {str(y): SALES[y] / 1000 for y in ys},
        "revenue_label": "Group sales as reported in each year (the report's ten-year overview)", "shares_m": {str(y): SH[y] for y in ys}, "margin_signal_name": "Operating margin change",
        **actuals(fy), "dividend_annual": DIVS_[fy], "dividend_note": f"the dividend for {fy}, as proposed", "kind": "DURABLE", "why": WHY[fy], "pe_window_start": f"{fy - 9}-01-01", "normalization": NORM})

# ══════════════════════════════════════════════════════════════════
# 5. The prints. Growth of a full year is computed or printed to a decimal in the reports; the sales releases state whole percentages, for the
#    months of the year so far. Two are not stated and stay empty: the Group's growth in francs in the nine-month 2007 reprint, and that of
#    Pharmaceuticals with the pandemic Tamiflu sales in the nine-month 2008 one.
# ══════════════════════════════════════════════════════════════════
g = grab(S307, r"Group sales up #% in local currencies to # billion")
p7, d7 = grab(S307, r"Nine-month pharmaceutical sales up #% in local currencies and #% in Swiss francs"), grab(S307, r"Sales grow #% in local currencies and #% in Swiss francs")
hp, hd = grab(HY07, r"Sales 18,268 15,577 \+17 #"), grab(HY07, r"Sales 4,559 4,272 \+7 #")
g8 = grab(H108, r"Group sales for the period totalled # billion Swiss francs, up #% in local currencies \(#% in Swiss francs")
h8p, h8d = grab(H108, r"Divisional sales increased #% in local currencies \(-6% in Swiss francs"), grab(H108, r"sales of 4\.7 billion Swiss francs, an increase of #% in local currencies")
n8 = grab(S308, r"in the first nine months of 2008 increased by #% in local currencies \(#% in Swiss francs; 13% in US dollars\) to # billion")
n8d = grab(S308, r"Divisional sales again outpace the market, increasing #% in local currencies")
q9 = grab(S109, r"Group sales up #% in local currencies and #% in Swiss francs to # billion Swiss francs")
q9p, q9d = grab(S109, r"Sales advance #% in local currencies and Swiss francs"), grab(S109, r"Divisional sales grow #% in local currencies and 3% in Swiss francs")
n9 = grab(S309, r"Group sales grew #% in local currencies \(#% in Swiss francs; 4% in US dollars\) to # billion")
n9p, n9d = grab(S309, r"Pharmaceuticals Division’s sales increased #% in local currencies"), grab(S309, r"The Diagnostics Division also continued to outpace market growth, with sales up #% in local currencies")
# quarter label: source, span, sales in CHF bn, growth in francs, in local currencies, by division, results on hand, what
P = [("Q2 2007", HY07, "first half of 2007", hs[0] / 1000, pct(*hs), grab(HY07, r"Sales 22,827 19,849 \+15 #"), hp, hd, "H1 2007", "half-year report"),
     ("Q3 2007", S307, "first nine months of 2007", g[1], None, g[0], p7[0], d7[0], "H1 2007", "nine-month sales"),
     ("Q4 2007", AR07, "full year 2007", S2[2007][0] / 1000, pct(*S2[2007]), LC[2007][2], LC[2007][0], LC[2007][1], "FY 2007", "annual report"),
     ("Q2 2008", H108, "first half of 2008", g8[0], g8[2], g8[1], h8p, h8d, "H1 2008", "half-year release"),
     ("Q3 2008", S308, "first nine months of 2008", n8[2], n8[1], n8[0], None, n8d, "H1 2008", "nine-month sales"),
     ("Q4 2008", AR08, "full year 2008", S2[2008][0] / 1000, pct(*S2[2008]), LC[2008][2], LC[2008][0], LC[2008][1], "FY 2008", "annual report"),
     ("Q1 2009", S109, "first quarter of 2009", q9[2], q9[1], q9[0], q9p, q9d, "FY 2008", "first-quarter sales"),
     ("Q3 2009", S309, "first nine months of 2009", n9[2], n9[1], n9[0], n9p, n9d, "FY 2008", "nine-month sales")]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
NXT = {1: "Q2 {y} print (half-year results, July)", 2: "Q3 {y} print (nine-month sales, October)", 3: "Q4 {y} print (annual results, late January or early February)", 4: "Q1 {n} print (first-quarter sales, April)"}
PRINTS = []
for quarter, f, span, sb, chf, lc, pha, dia, per, what in P:
    qn, y, r, day = int(quarter[1]), int(quarter[3:]), RES[per], PUB(f)
    mg = r.get("margin") or [r["op"][i] / r["sales"][i] * 100 for i in (0, 1)]
    PRINTS.append({
        "quarter": quarter, "fy": y, "q": qn, "published": day, "source": SID[f], "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}, {what}", "release_time": SOURCES[SID[f]]["filed"],
        "raw": {"results": {k: x for k, x in r.items() if k != "shares_m"}}, "span": span, "sales_b": round(sb, 3), "sales_pct": chf, "lc_pct": lc, "pharma_pct": pha, "diag_pct": dia,
        "fwd_note": f"sales in local currencies {lc:+g}% in the {span}, as stated" + (f"; {chf:+g}% in Swiss francs" if chf is not None else "; growth in Swiss francs not stated for the Group"),
        "period": per, "results_new": what in ("half-year report", "annual report", "half-year release"), "op_margin": round(mg[0], 2), "op_margin_bp": round((mg[0] - mg[1]) * 100, 1),
        "eps": r["eps"][0] if r["eps"] else None, "eps_prior": r["eps"][1] if r["eps"] else None, "eps_pct": pct(*r["eps"]) if r["eps"] else None, "shares_m": r["shares_m"],
        "next_print": NXT[qn].format(y=y, n=y + 1)})
# two prints whose documents were not reached: the builder refuses the dates on which one of them is the latest published
UNREACHED = [{"quarter": "Q1 2008", "published": "2008-04-17", "what": "first-quarter 2008 sales", "evidence": "news items of 17 April 2008 (Global Insight, wallstreet-online)"},
             {"quarter": "Q2 2009", "published": "2009-07-23", "what": "half-year 2009 results", "evidence": "news item of 23 July 2009 (Associated Press)"}]

# ══════════════════════════════════════════════════════════════════
# 6. Outlooks (words only, or a target for Core EPS at constant exchange rates: no field), dividends, notes
# ══════════════════════════════════════════════════════════════════
GUIDES = []


def guide(fy, f, what, words, *parts):
    for s in parts or (words,):
        quote(f, s)
    GUIDES.append({"fy": fy, "published": PUB(f), "source": SID[f], "doc": what, "words": words})


guide(2007, S307, "nine-month 2007 sales release", "Group and Pharmaceuticals Division anticipate double-digit sales increases, and both divisions expect above-market growth; "
      "target is for Core Earnings per Share to grow faster than Group sales")
guide(2008, AR07, "Annual Report 2007", "High single-digit sales increase for the Group (excluding Tamiflu pandemic sales); Core Earnings per Share target at least at record 2007 level, at constant exchange rates",
      "High single-digit sales increase for the Group2).", "Core Earnings per Share3) target at least at record 2007 level", "2) Excluding Tamiflu pandemic sales.",
      "3) Core Earnings per Share target is based on constant exchange rates.")
guide(2008, H108, "half-year 2008 release", "Roche is aiming for 2008 Core EPS at constant exchange rates to remain at least in line with the record level achieved in 2007")
guide(2008, S308, "nine-month 2008 sales release", "Roche confirms full-year outlook")
guide(2009, AR08, "Annual Report 2008", "Mid-single-digit sales growth, for both Divisions and Group; Core Earnings per Share target to remain at the high level of 2008, at constant exchange rates",
      "Mid-single-digit sales growth — for both Divisions and Group.", "Core Earnings per Share target to remain at the high level of 2008", "Core Earnings per Share target is based on constant exchange rates")
guide(2009, S109, "first-quarter 2009 sales release", "Full-year outlook to be updated to include impact of Genentech transaction and communicated with half-year results")
guide(2009, S309, "nine-month 2009 sales release", "no outlook in the reprint read; the one given with the half-year results was not reached", "Based on current estimates, Roche expects full-year sales of Tamiflu of around 2.7 billion francs in 2009")
DIVS = [{"published": PUB(f), "source": SID[f], "annual": DIVS_[y], "note": f"the dividend for {y} the board proposed"} for y, f in ((2007, AR07), (2008, AR08))]
NOTES = []


def note(kind, f, en, *parts):
    for s in parts:
        quote(f, s)
    NOTES.append({"kind": kind, "published": PUB(f), "source": SID[f], "text": en})


note("ventana", VE1, "Ventana: on 22 January 2008 Roche agreed to buy the tissue diagnostics company for $89.50 a share, about $3.4 billion",
     "$89.50 per share in cash (or an aggregate of approximately $3.4 billion on a fully diluted basis)")
note("ventana", VE2, "Ventana: the tender offer closed on 19 February 2008; its sales join Diagnostics from then on", "Roche expects to complete the acquisition of Ventana today through a short-form merger")
note("genentech", GE0, "Genentech: on 21 July 2008 Roche proposed to buy the shares it does not own at $89.00 a share in cash",
     "unsolicited proposal from Roche to acquire all of the outstanding shares of our stock not owned by Roche at a price of $89.00 in cash per share")
note("genentech", S308, "Genentech: Roche reaffirms its offer of $89.00 a share for the shares it does not own", "Roche reaffirms commitment to Genentech offer")
note("genentech", AR08, "Genentech: Roche offered $89.00 a share on 21 July 2008 for the shares it does not own, about $43.7 billion; not agreed",
     "On 21 July 2008 Roche made an offer to purchase all outstanding shares of Genentech for 89.00 US dollars", "approximately 43.7 billion US dollars")
note("genentech", GE1, "Genentech: on 9 February 2009 Roche opened a tender offer at $86.50 a share for the 44% it does not own, in place of the $89 proposal",
     "commencing a cash tender offer for all outstanding publicly-held shares of Genentech for US$86.50 per share", "Roche currently owns approximately 55.8% of the Genentech outstanding shares")
note("genentech", GE2, "Genentech: Roche sold $16.5 billion of notes and is placing €11.25 billion and £1.25 billion more to pay for part of its $86.50 tender offer: the net cash will turn into debt if it closes",
     "a large offering of notes in U.S. dollars", "Total 16.50", "finance a portion of the pending tender offer for the remaining 44% of the common stock of Genentech")
note("genentech", GE3, "Genentech: on 12 March 2009 the two agreed on $95.00 a share, about $46.8 billion, financed largely with new debt",
     "US$95.00 per share in cash, or a total payment of approximately US$46.8 billion")
note("genentech", S109, "Genentech: fully owned since March 2009, bought for about $46.8 billion; the net cash and minority interests of the FY08 accounts are from before it",
     "Roche completes transaction to take full ownership of Genentech")
note("results", H108, "Results: the reprint of the half-year 2008 release gives the operating margin but no EPS, so the EPS signal is not reported (BASE)", "The corresponding margin declined 0.8 percentage points to 32.0%")
note("results", AR08, "Results: the full year 2008, from the annual report", "Operating profit before exceptional items")
note("results", S309, "Results: the half-year 2009 results of 23 July 2009 and their outlook were not reached, so the results shown are those of the full year 2008", "in the first nine months of 2009")
note("tamiflu", AR07, "Tamiflu: the outlook leaves out pandemic stockpiling orders, most of them filled in 2007", "considerably lower Tamiflu pandemic sales")
note("tamiflu", H108, "Tamiflu: pandemic sales fell CHF 1.1 billion in the first half of 2008; without them Pharmaceuticals grew 9% in local currencies",
     "The sharp fall-off in pandemic sales, down 1.1 billion Swiss francs versus the first half of 2007")
note("tamiflu", S308, "Tamiflu: without pandemic sales the Group grew 10% in local currencies in the first nine months of 2008; no figure with them is given for Pharmaceuticals",
     "Group sales up 10% in local currencies to 33.2 billion Swiss francs, excluding Tamiflu pandemic sales")
note("tamiflu", AR08, "Tamiflu: without pandemic sales the Group grew 10% in local currencies in 2008", "Group sales up significantly, increasing by 10% in local currencies excluding Tamiflu pandemic sales")
note("tamiflu", S309, "Tamiflu: CHF 2.0 billion of sales in the first nine months of 2009, up 362% on the influenza pandemic; without it Pharmaceuticals grew 6%",
     "totalled 2.0 billion Swiss francs in the first nine months, an increase of 362%", "Excluding Tamiflu, the division's sales increased 6%")

# ══════════════════════════════════════════════════════════════════
# 7. The closes against the prices the company prints (daily closing prices of the bearer share), and the factor Yahoo does not list
# ══════════════════════════════════════════════════════════════════
quote(AR00, "Stock price figures prior to 8 June 2000 are adjusted for the effects")
u = grab(AR00, r"Historic stock prices \(unadjusted\) Share Year-end 15,100 # # # #")
ADJ = grab(AR00, r"Year-end 14,696 # # # #")
FACTOR, EX = 0.97275, "2000-06-08"                 # Yahoo's closes before the Givaudan spin-off, over the price as traded
last = lambda y: PX[max(d for d in DAYS if d[:4] == str(y))]
for y, a in zip((1997, 1998, 1999), u):
    raw99 = [x for i, t in enumerate(_c["timestamp"]) if (x := _q["close"][i]) is not None and _day(t)[:4] == str(y)][-1]
    assert abs(raw99 / FACTOR - a / 100) < 0.011, (y, raw99 / FACTOR, a)
YE = {str(y): a / 100 for y, a in zip((1997, 1998, 1999, 2000), u)}
hl = {"2001": [201.0, 114.0, 136.0], "2002": [195.0, 130.5, 175.0]}
quote(AR03, "201.00 195.00 185.00")
t3 = [grab(AR07, r"Stock price of shareb\) High # # # # #"), grab(AR07, r"Low # # # # # Year-end 171\.50"), grab(AR07, r"Year-end # # # # # Stock price of non-voting")]
for i, y in enumerate(range(2003, 2008)):
    hl[str(y)] = [t3[0][i], t3[1][i], t3[2][i]]
b8 = [grab(AR08, r"High 193\.00 230\.00 252\.50 266\.25 #"), grab(AR08, r"Low 137\.20 139\.00 198\.00 209\.70 #"), grab(AR08, r"Year-end 150\.00 219\.20 247\.50 213\.00 #")]
hl["2008"] = b8
for y, w in hl.items():
    dd = [PX[d] for d in DAYS if d[:4] == y]
    have = [max(dd), min(dd), dd[-1]]
    tol = {"2001": 1.01, "2008": 0.51}.get(y, 0.011)      # on the high only
    assert abs(have[0] - w[0]) < tol and all(abs(a - b) < 0.011 or (y == "2008" and abs(a - b) < 0.11) for a, b in zip(have[1:], w[1:])), (y, have, w)
PRICE = {"note": "daily closing prices of the bearer share as the annual reports print them; 2001's high is its opening price (Yahoo's own highest close is 200.00), 2008's high reads 229.50 against 230.00 and its last price 168.70 against 168.60",
         "unlisted_factor": {"before": EX, "factor": FACTOR, "why": "the Givaudan spin-off of 8 June 2000: the annual report 2000 prints the prices before it adjusted and unadjusted"},
         "year_end_close": {"source": SID[AR00], "values": YE},
         "years": {y: {"source": SID[AR08 if y == "2008" else AR07 if int(y) >= 2003 else AR02], "high_low_close": w} for y, w in hl.items()}}

FACTS = {"_doc": ("Roche Holding Ltd (SIX Swiss Exchange: RO) 2008-2009, generated by retro/generators/rho/gen_rho.py from the company's reports and reprinted releases "
                  "(retro/README.md, 'RHO'). Method r2. Do not edit by hand."),
         "ticker": "RHO", "sources": SOURCES, "history_vintages": VINTAGES, "prints": PRINTS, "unreached_prints": UNREACHED, "guides": GUIDES, "dividends": DIVS, "notes": NOTES,
         "events": [], "company_names": [], "splits": [], "distributions": [], "rule_t": RULE_T, "price_basis": PRICE, "release_dates": DATES}
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    same = open(OUT, encoding="utf-8").read() == out
    print("identical" if same else "DIFFERS", n, "strings")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_rho.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(PRINTS), "prints", len(VINTAGES), "vintages", n, "strings")
