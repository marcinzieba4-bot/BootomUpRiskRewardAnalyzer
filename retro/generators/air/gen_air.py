#!/usr/bin/env python3
"""
Generate retro/facts/AIR.json (EADS N.V., 2008-2009) from the documents fetch_air.py downloads.

    python3 retro/generators/air/fetch_air.py DIR
    python3 -I retro/generators/air/gen_air.py DIR            # writes the sheet and DIR/checklist_air.json
    python3 -I retro/generators/air/gen_air.py DIR --check    # compares, writes nothing

Every figure is read from its own document by a pattern around its label; every rate is computed here; every matched row and quotation
goes into the checklist for retro/tools/verbatim.py. Three order books stand in scanned releases without a text layer (SCANS): they
were read by eye, and each must equal the sum of its division column and, where a presentation prints it, the rounded total.
A later range adds its own gen_air_<year>.py that asserts these facts unchanged and appends.
"""
import datetime as dt
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RETRO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, RETRO]
import retro_tool  # noqa: E402
from fetch_air import CNMV, URLS  # noqa: E402

D = os.path.abspath(sys.argv[1])
OUT = os.path.join(RETRO, "facts", "AIR.json")
CHECK = "--check" in sys.argv
CHECKLIST, SOURCES, _TXT = {}, {}, {}
_c = retro_tool.chart("AIR.PA")
_off = _c["meta"]["gmtoffset"]
_q = _c["indicators"]["quote"][0]
DAYS = sorted({dt.datetime.fromtimestamp(t + _off, dt.timezone.utc).date().isoformat() for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None})
nxt = lambda day: next(d for d in DAYS if d > day)
norm = lambda s: re.sub(r"\s+", " ", s)


def text(f):
    if f not in _TXT:
        with open(os.path.join(D, f + ".txt"), encoding="utf-8", errors="replace") as fh:
            _TXT[f] = norm(fh.read())
    return _TXT[f]


def quote(f, s):
    """Assert s is in document f (white space collapsed) and record it for verbatim.py."""
    assert norm(s) in text(f), (f, s[:160])
    lst = CHECKLIST.setdefault(os.path.join(D, f + ".txt"), [])
    if norm(s) not in lst:
        lst.append(norm(s))
    return s


def rex(f, pattern, nth=0):
    """The groups of the nth match of a pattern in document f; the matched text goes into the checklist."""
    m = list(re.finditer(pattern, text(f)))
    assert len(m) > nth, (f, pattern, len(m))
    quote(f, m[nth][0].strip())
    return m[nth].groups()


def num(s):
    """'39.434', '-1.027', '(299)', '43,265', '- 446' -> a number: a point or comma before three digits groups thousands."""
    s = s.strip().replace("–", "-").replace(" ", "")
    neg = s.startswith(("(", "-"))
    s = s.strip("()-+")
    s = re.sub(r"[.,](?=\d{3}(?:\D|$))", "", s).replace(",", ".")
    return (-1 if neg else 1) * float(s)


N = r"(\(?-? ?\d[\d.,]*\)?)"                                       # one number
nums = lambda f, pattern, nth=0: [num(x) for x in rex(f, pattern, nth)]
pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)


# the English original of a release and the Spanish text (or the copy with a text layer) registered after it: {text read: original}
ORIGINAL = {"85543": "85518", "24614": "24610", "26276": "26273", "26936": "26926", "27661": "27656", "105350": "28323", "108236": "28688", "29346": "29340", "116360": "30043",
            "24004": "24000", "26256": "26254"}


def cnmv(sid, n, title, supports, spoken):
    o = ORIGINAL.get(n, n)
    reg, t = CNMV[o][0].split(" ")
    assert t < "17:30", (n, "registered after the Paris close")      # Madrid and Paris keep the same time
    again = f"; read in no. {n}, registered {CNMV[n][0].replace(' ', ' at ')}" if o != n else ""
    SOURCES[sid] = {"published": reg, "filed": f"registered with the CNMV (Spain) as no. {o} on {reg} at {t}, before the Paris close{again}", "title": title,
                    "url": "https://www.cnmv.es/", "supports": supports, "file": f"R{n}.txt", "document_url": URLS[f"R{n}"], "original_url": URLS[f"R{o}"], "language": spoken}
    return f"R{n}"


def company(sid, f, title, supports, published, filed):
    SOURCES[sid] = {"published": published, "filed": filed, "title": title, "url": "https://www.eads.com/", "supports": supports, "file": f + ".txt",
                    "document_url": URLS[f], "language": "English"}
    return f


# ══════════════════════════════════════════════════════════════════
# 1. Sources. 'file' and 'document_url' stay in the sheet: the site's address carries a later name, so no model prints it
# ══════════════════════════════════════════════════════════════════
same = lambda d, what: f"{what} of {d}, the day of the results release, which the company put out before the open"
later_day = lambda d: f"approved by the Dutch AFM on {d}, no hour given, so used from the next trading day"
P01 = company("EA1", "annual-report-reference-document-2001-en", "EADS Reference Document 2001", "FY2001 and FY2000 figures, share prices by month", nxt("2002-04-19"),
              "file of 2002-04-19, no hour given, so used from the next trading day")
P02 = company("EA2", "result_pre_fy_2002_en", "EADS full-year 2002 results presentation", "EPS before goodwill and exceptionals 2002 and 2001", "2003-03-10", same("2003-03-10", "presentation"))
P03 = company("EA3", "eads-financial-statements-and-corporate-governance-2003", "EADS Financial Statements and Corporate Governance 2003", "FY2003 and FY2002 figures", nxt("2004-04-01"),
              "file of 2004-04-01, no hour given, so used from the next trading day")
P04 = company("EA4", "result_pre_fy_2004_en", "EADS full-year 2004 results presentation", "EPS before goodwill and exceptionals 2003", "2005-03-09", same("2005-03-09", "presentation"))
P05 = company("EA5", "result_pre_fy_2005_en", "EADS full-year 2005 results presentation", "EPS before goodwill and exceptionals 2004, restated", "2006-03-08", same("2006-03-08", "presentation"))
P06 = company("EA6", "result_pre_fy_2006_en", "EADS full-year 2006 results presentation", "EPS before goodwill and exceptionals 2005 and 2006, the one-time effects of 2006", "2007-03-09", same("2007-03-09", "presentation"))
V06 = company("EA7", "financial-statements-and-corporate-governance-2006", "EADS Financial Statements and Corporate Governance 2006 (Registration Document, part 1)", "FY2006 income statement, share count, market cycle",
              nxt("2007-04-25"), later_day("2007-04-25"))
P07 = company("EA8", "result_pre_fy_2007_en", "EADS full-year 2007 results presentation", "EPS before goodwill and exceptionals 2007", "2008-03-11", same("2008-03-11", "presentation"))
V07 = company("EA9", "financial-statements-and-corporate-governance-2007", "EADS Financial Statements and Corporate Governance 2007 (Registration Document, part 1)", "FY2007 income statement, share count, market cycle",
              nxt("2008-04-24"), later_day("2008-04-24"))
F08 = company("EA10", "Full_year_earnings_2008_en_0", "EADS unaudited condensed consolidated financial information, year 2008", "FY2008 income statement and share count", "2009-03-10", same("2009-03-10", "report"))
V08 = company("EA11", "annual-report08-registration-document-business-governance-en-08-1", "EADS Registration Document 2008", "market cycle; FY2008 figures as released", nxt("2009-04-22"), later_day("2009-04-22"))
quote(V06, "approved by, the Autoriteit Financiële Markten (the “AFM”) on 25th April 2007")
quote(V07, "(the “AFM”) on 24 April 2008")
quote(V08, "approved by, the Autoriteit Financiële Markten (the “AFM”) on 22 April 2009")

ES = "Spanish"
C207 = cnmv("ES1", "24004", "EADS first-half 2007 results release", "Q2 2007 and first-half figures, 2007 outlook", ES)
C206 = cnmv("ES14", "21167", "EADS first-half 2006 results release", "order book at 30 June 2006", ES)
C306 = cnmv("ES15", "21805", "EADS nine-month 2006 results release", "order book at 30 September 2006 (scan, read by eye)", "English")
C107 = cnmv("ES16", "23445", "EADS first-quarter 2007 results release", "order book at 31 March 2007 (scan, read by eye)", "English")
A4 = cnmv("ES2", "85543", "EADS release on the cost of the A400M delivery schedule", "estimate of the A400M charge", ES)
C307 = cnmv("ES3", "24614", "EADS nine-month 2007 results release", "Q3 2007 and nine-month figures, 2007 outlook", ES)
C407 = cnmv("ES4", "25774", "EADS full-year 2007 results release", "Q4 and FY2007 figures by division, dividend, 2008 outlook", ES)
A38 = cnmv("ES5", "26256", "EADS release on the A380 production programme", "A380 deliveries planned for 2008 and 2009", ES)
C108 = cnmv("ES6", "26276", "EADS first-quarter 2008 results release", "Q1 2008 figures, 2008 outlook", ES)
C208 = cnmv("ES7", "26936", "EADS first-half 2008 results release", "Q2 2008 and first-half figures, 2008 outlook", ES)
C308 = cnmv("ES8", "27661", "EADS nine-month 2008 results release", "Q3 2008 and nine-month figures, 2008 outlook", ES)
A4N = cnmv("ES9", "27930", "Airbus Military and EADS release on a new approach for the A400M", "proposal to the launch nations (scan, read by eye)", "English")
C408 = cnmv("ES10", "105350", "EADS full-year 2008 results release", "Q4 and FY2008 figures by division, dividend, 2009 outlook", "English")
C109 = cnmv("ES11", "108236", "EADS first-quarter 2009 results release", "Q1 2009 figures, 2009 outlook", ES)
C209 = cnmv("ES12", "29346", "EADS first-half 2009 results release", "Q2 2009 and first-half figures, 2009 outlook", ES)
C309 = cnmv("ES13", "116360", "EADS nine-month 2009 results release", "Q3 2009 and nine-month figures, 2009 outlook", ES)
SID = {s["file"][:-4]: k for k, s in SOURCES.items()}
PUB = {f: SOURCES[k]["published"] for f, k in SID.items()}

# ══════════════════════════════════════════════════════════════════
# 2. The annual history
# ══════════════════════════════════════════════════════════════════
EPS, SHARES = {}, {}
x = nums(P02, r"EPS\* \(1\) " + N + " € " + N + " €")
EPS["2002"], EPS["2001"] = x
a, b = rex(P02, r"average number of shares outstanding : (804,116,877) in 2002 and (807,295,879) in 2001")
SHARES["2002"], SHARES["2001"] = [int(v.replace(",", "")) / 1e6 for v in (a, b)]
ni_01 = nums(P02, r"Net Income\* " + N + " " + N + r" EPS\*")
x = nums(P04, r"EPS\* " + N + " € " + N + r" € \* pre goodwill and exceptionals")
EPS["2003"] = x[1]
SHARES["2003"] = int(rex(P04, r"average number of shares outstanding: (800,957,248) in 2003")[0].replace(",", "")) / 1e6
x = nums(P05, r"EPS\* \(1\) " + N + " € " + N + " €")
assert x[0] == 2.23
EPS["2004"] = x[1]
a, b = rex(P05, r"Average number of shares outstanding: (794,734,220) in FY 2005 and (801,035,035) in FY2004")
SHARES["2005"], SHARES["2004"] = [int(v.replace(",", "")) / 1e6 for v in (a, b)]
eps06, EPS["2005"] = nums(P06, r"EPS\* \(1\) " + N + " € " + N + " €")
SHARES["2006"] = int(rex(V06, r"(800,185,164) shares, reflecting the weighted average number of")[0].replace(",", "")) / 1e6
eps07, _ = nums(P07, r"EPS\*\(1\) " + N.replace(r"\)?)", r")") + r" €\) " + N + " €")
eps07 = -abs(eps07)
SHARES["2007"] = int(rex(V07, r"Weighted average number of ordinary shares (803,128,221)")[0].replace(",", "")) / 1e6
SHARES["2008"] = int(rex(F08, r"Weighted average number of ordinary shares outstanding (806,978,801)")[0].replace(",", "")) / 1e6
eps08, eps07_rep = nums(C408, r"Earnings Per Share \(EPS\)\(4\) " + N + " " + N)
quote(F08, "Basic earnings per share are calculated by dividing profit for the period attributable to equity holders of the parent (Net income (loss))")
eps00 = -num(rex(P01, r"Basic earnings per share pre-goodwill amortization and exceptionals\.* Euro 1\.16 Euro \((0\.06)\) ")[0])
assert (EPS, eps06, eps07, eps07_rep, eps08, eps00) == ({"2001": 1.0, "2002": 0.87, "2003": 0.96, "2004": 1.68, "2005": 2.23}, 0.25, -0.54, -0.56, 1.95, -0.06)
EPS = {y: EPS[y] for y in sorted(EPS)}
REPORTED = {"2001": 1.70, "2002": -0.37, "2003": 0.19, "2004": 1.50, "2005": 2.11, "2006": 0.12, "2007": -0.56, "2008": 1.95}
quote(P05, "EPS 2.11 € 1.50 €")
quote(P06, "EPS (1) 0.12 € 2.11 €")
quote(P06, "EBIT dragged down by one-time effects:")
quote(P06, "A380; A400M & A350 negative impact")
quote(P06, "of around €3.4bn;")
ni06 = nums(P06, r"Net Income\* " + N + " " + N + r" EPS\*")
assert ni06 == [199, 1769]

REV = {}
REV["2001"], REV["2000"] = nums(P01, r"Revenues \.* " + N + " (24,208)")
REV["2003"], REV["2002"], r01 = nums(P03, r"Revenues " + N + " " + N + " (30,798)")
REV["2004"], r03 = nums(P04, r"Revenues " + N + " (30,133) ")
REV["2006"], REV["2005"], r04 = nums("annual-review-2006", r"Revenues €m " + N + " " + N + " " + N)
REV["2008"], REV["2007"], r06 = nums("annual-report08-annual-review-en", r"Revenues 1\) €m " + N + " " + N + " " + N)
assert (r01, r03, r04, r06) == (REV["2001"], REV["2003"], REV["2004"], REV["2006"])
REV = {y: REV[y] for y in sorted(REV)}

# divisions, EUR millions before consolidation: (this year, the year before)
g07_ = {"Airbus": r"Airbus (25\.216) (25\.190)", "Military Transport Aircraft": r"Aviones de Transporte Militar (1\.140) (2\.200)", "Eurocopter": r"Eurocopter (4\.172) (3\.803)",
        "EADS Astrium": r"EADS Astrium (3\.550) (3\.212)", "Defence & Security": r"Defensa y Seguridad (5\.465) (5\.864)", "Other Businesses": r"Otras Actividades\(8\) (1\.269) (1\.257)"}
G07 = {k: nums(C407, p) for k, p in g07_.items()}
G06 = {"Airbus": nums(P06, r"Revenues (25,190) (22,179)"), "Military Transport Aircraft": nums(P06, r"Revenues (2,200) (763)"), "Eurocopter": nums(P06, r"Revenues (3,803) (3,211)"),
       "EADS Astrium": None, "Defence & Security": nums(P06, r"Revenues (5,864) (5,636)"), "Other Businesses": nums(P06, r"Revenues (1,257) (1,155)")}
G06["EADS Astrium"] = [G07["EADS Astrium"][1], nums(P05, r"Revenues (2,698) 2,592")[0]]
G08 = {"Airbus": nums(C408, r"Airbus (27,453) (25,216)"), "Military Transport Aircraft": nums(C408, r"revenues in 2008 increased to € (2,759) million \(FY 2007: € (1,140) million\)"),
       "Eurocopter": nums(C408, r"Eurocopter (4,486) (4,172)"), "Astrium": nums(C408, r"Astrium (4,289) (3,550)"),
       "Defence & Security": nums(C408, r"Defence & Security\(7\) (5,668) (5,392)"), "Other Businesses": nums(C408, r"Other Businesses\(7\) \(10\) (1,528) (1,407)")}
for k, v in G06.items():
    assert v[0] == G07[k][1], k
GROUPS = {fy: [[k, v[0] / 1000, pct(*v)] for k, v in g.items()] for fy, g in ((2006, G06), (2007, G07), (2008, G08))}

# EBIT* and cash by year: (this year, the year before) in the same document
EBIT = {"2001": nums(P01, r"EBIT pre-goodwill amortization and exceptionals\.* (1,694) (1,399)"), "2002": nums(P02, r"EBIT\* (1,426) 4\.8% (1,694)"),
        "2003": nums(P03, r"EBIT pre-goodwill amortisation and exceptionals (1,543) (1,426)"), "2004": nums(P04, r"EBIT\* (2,444) 7\.7% (1,543)"),
        "2005": nums(P05, r"EBIT\* (2,852) 8\.3% (2,432)"), "2006": nums(P06, r"EBIT\* (399) 1\.0% (2,852)")}
ebit07, _ = nums(C407, r"EBIT\(1\) \(3\), en millones (52) (399)")
ebit08, _ = nums(C408, r"EBIT\(3\), in millions (2,830) (52)")
FCF = {"2002": nums(P02, r"Free Cash Flow before customer financing (578) (867)"), "2003": nums(P03, r"Free Cash Flows before customer financing (2,143) (578)"),
       "2004": nums(P04, r"Free Cash Flow before customer financing (1,802) (2,143)"), "2005": nums(P05, r"Free Cash Flow before customer financing (2,239) (1,802)"),
       "2006": nums(P06, r"Free Cash Flow before customer financing (869) (2,239)")}
fcf07 = nums(C407, r"antes de Financiación a Clientes, en (3\.426) (869)")
fcf08 = nums(C408, r"Free Cash Flow (2,886) (3,293) -12% before Customer Financing")
AR02, AR06 = "annual-report02-annual-review-en", "annual-review-2006"
b02 = nums(AR02, r"€m (168,339) (183,256) (131,874)")
bk = {"2001": [b02[1], b02[2]], "2002": [b02[0], b02[1]]}
bk["2003"] = [nums(P04, r"184,288 (179,280)")[0], b02[0]]
bk["2004"] = nums(P04, r"(184,288) (179,280)")
bk["2006"] = nums(AR06, r"Order book 5\) €m (262,810) (253,235)")
bk["2005"] = [bk["2006"][1], bk["2004"][0]]
DEL = {"2001": [num(v) for v in rex(P01, r"from (311) aircraft in 2000 to (325) aircraft in 2001")][::-1], "2002": nums(P02, r"Deliveries \(in units\) (303) (325)")}
d4 = nums(P04, r"(325) (303) (305) (320) deliveries")
DEL["2003"], DEL["2004"] = [d4[2], d4[1]], nums(P04, r"Deliveries (320) (305)")
d6 = nums(P06, r"Deliveries (434) (378)")
DEL["2005"], DEL["2006"] = [num(rex(P05, r"Airbus deliveries 370 aircraft 9 (378) a/c")[0]), d4[3]], d6

# ══════════════════════════════════════════════════════════════════
# 3. Rule T: thresholds of the five signals from the annual changes of 2001-2006 (each pair: the year before, the year)
# ══════════════════════════════════════════════════════════════════
import math  # noqa: E402
Y6 = [str(y) for y in range(2001, 2007)]
prev_y = lambda y: str(int(y) - 1)
revp = lambda y: [REV[prev_y(y)], REV[y]]
RAW_T = {"sales": {y: {"m": revp(y)} for y in Y6},
         "ebit_margin": {y: {"sales_m": revp(y), "m": EBIT[y][::-1]} for y in Y6},
         "book": {y: {"m": bk[y][::-1]} for y in Y6},
         "deliveries": {y: {"m": DEL[y][::-1]} for y in Y6},
         "fcf_margin": {y: {"sales_m": revp(y), "m": FCF[y][::-1]} for y in Y6 if y in FCF}}


def rt_value(r):
    if "sales_m" in r:
        (a0, a1), (p0, p1) = r["sales_m"], r["m"]
        return round((p1 / a1 - p0 / a0) * 10000, 1)
    return round((r["m"][1] / r["m"][0] - 1) * 100, 2)


RULE_T = {}
for k, raw in RAW_T.items():
    unit = 10 if "sales_m" in raw["2002"] else 1
    vals = {y: rt_value(r) for y, r in raw.items()}
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda z: math.floor(z / unit + 0.5) * unit
    RULE_T[k] = {"unit": unit, "lower_is_better": False, "raw": raw, "values": vals,
                 "thresholds": {"BEAR": r(2 * v[0] - med), "BASE": r(v[0]), "BULL": r(med), "XBULL": r(v[-1])}}

# ══════════════════════════════════════════════════════════════════
# 4. The prints
# ══════════════════════════════════════════════════════════════════
SCANS = {"2006-09-30": {"source": SID[C306], "page": 7, "divisions": [183758, 20143, 11422, 12504, 17012, -10593, 2278], "book_m": 236524},
         "2007-03-31": {"source": SID[C107], "page": 9, "divisions": [206372, 20307, 12975, 12543, 17902, -10952, 2392], "book_m": 261539}}
for x in SCANS.values():
    assert sum(x["divisions"]) == x["book_m"], x
assert rex("result_pre_q3_2006_en", r"Total Order book (236\.5) 253\.2") == (f"{SCANS['2006-09-30']['book_m'] / 1000:.1f}",)
BOOK = {"2006-06-30": nums(C206, r"Cartera de Pedidos \(4\), en millones (234\.482)")[0], **{d: x["book_m"] for d, x in SCANS.items()},
        "2006-12-31": bk["2006"][0], "2007-06-30": nums(C207, r"en millones (308\.247) (262\.810)")[0], "2007-09-30": nums(C307, r"en millones (304\.708) 262\.810")[0],
        "2007-12-31": nums(C407, r"en millones (339\.532) 262\.810")[0], "2008-03-31": nums(C108, r"en millones (351\.462) 339\.532")[0],
        "2008-06-30": nums(C208, r"en millones (354\.178) 339\.532")[0], "2008-09-30": nums(C308, r"en millones (400\.676) 339\.532")[0],
        "2008-12-31": nums(C408, r"Order Book\(9\), in millions (400,248) 339,532")[0], "2009-03-31": nums(C109, r"en millones (412\.629) 400\.248")[0],
        "2009-06-30": nums(C209, r"en millones (390\.979) 400\.248")[0], "2009-09-30": nums(C309, r"en millones (378\.007) 400\.248")[0]}
END = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
# Airbus deliveries, cumulative from January
CUM = {(2006, 1): num(rex("result_pre_q1_2006_en", r"Deliveries (101) 87")[0]), (2006, 4): d6[0], (2007, 4): num(rex(C407, r"Airbus entregó (453) aviones \(434 en 2006\)")[0])}
CUM[2007, 2], CUM[2006, 2] = nums("result_pre_h1_2007_en", r"Deliveries (231) (219)")
CUM[2007, 3], CUM[2006, 3] = nums(C307, r"Airbus ha entregado (330) aviones \((320) aviones en los")
CUM[2008, 1], CUM[2007, 1] = nums(C108, r"entregado (123) aviones \((115) aviones en el primer trimestre de 2007\)")
CUM[2008, 2] = num(rex(C208, r"número de entregas en Airbus \((245) unidades, incluyendo cuatro A380, frente a 231 aviones")[0])
CUM[2008, 3] = num(rex(C308, r"niveles récord: (349) aviones, incluyendo siete A380 \(330 aviones")[0])
CUM[2008, 4] = num(rex(C408, r"at record levels: (483) aircraft including 12 A380s \(FY 2007: 453 aircraft\)")[0])
CUM[2009, 1] = num(rex(C109, r"Airbus \((116) aviones frente a 123 en el primer trimestre")[0])
CUM[2009, 2] = num(rex(C209, r"Excelentes entregas de Airbus con (254) aviones comerciales")[0])
CUM[2009, 3] = num(rex(C309, r"ha mantenido una cifra récord de (358) aviones")[0])
in_quarter = lambda y, q: CUM[y, q] - (CUM[y, q - 1] if q > 1 else 0)

# quarter: revenue, EBIT*, net income, EPS (this quarter, the year-ago one, both as this release prints them)
E_ = r"[^0-9]*?"
QTR = {
    (2007, 2): (C207, r"Ingresos, en millones (9\.509) (9\.897)", r"EBIT\(2\) \(4\), en millones (278) (863)", r"en millones (81) (534)", r"\(BPA\)\(3\) \(4\) (0,10) (0,67)"),
    (2007, 3): (C307, r"Ingresos, en millones (9\.274) (8\.489)", r"EBIT\(2\) \(4\), en millones (-710) (-228)", r"en millones (-776) (-189)", r"\(4\) (-0\.97) (-0\.24)"),
    (2007, 4): (C407, r"en millones (11\.356) (11\.965)", r"en millones (395) (-1\.027)", r"en millones (259) (-768)", r"\(BPA\) (0,32) (-0,96)"),
    (2008, 1): (C108, r"en millones (9\.853) (8\.934)", r"EBIT \(1\) \(3\), en millones (769) (88)", r"en millones (285) (-10)", r"\(BPA\) (0\.35) (-0\.01)"),
    (2008, 2): (C208, r"Ingresos \(1\), en millones (9\.886) (9\.422)", r"EBIT \(1\) \(3\), en millones (389) (270)", None, r"\(BPA\) (0,15) (0,10)"),
    (2008, 3): (C308, r"Ingresos\(1\), en millones (9\.701) (9\.195)", r"EBIT\(1\) \(3\), en millones (860) (-711)", None, r"\(BPA\) \(4\) (0,84) (-0,97)"),
    (2008, 4): (C408, r"Revenues\(1\), in millions (13,825) (11,572)", r"EBIT\(1\) \(3\), in millions (812) (405)", r"Net Income\(4\), in millions (490) (259)", r"\(EPS\)\(4\) (0\.61) (0\.32)"),
    (2009, 1): (C109, r"Ingresos, en millones (8\.467) (9\.853)", r"EBIT , en millones (232) (769)", r"en millones (170) (285)", r"\(BPA\) (0,21) (0,35)"),
    (2009, 2): (C209, r"Ingresos, en millones (11\.728) (9\.886)", r"Total 11\.728 9\.886 \+19% (656) (389)", r"en millones (231) (118)", r"\(BPA\)\(3\) (0,29) (0,15)"),
    (2009, 3): (C309, r"Ingresos, en millones (9\.528) (9\.701)", r"EBIT\(1\), en millones (201) (860)", r"en millones (-87) (679)", r"\(BPA\)\(3\) (-0,11) (0,84)"),
}
# January to the quarter's end: revenue, and free cash flow before customer financing (this year, the year before)
YTD = {
    (2007, 2): (r"Ingresos, en millones (18\.493) (18\.980)", r"Libre antes de (-2) (-216) – financiación a clientes"),
    (2007, 3): (r"Ingresos, en millones (27\.767) (27\.469)", r"antes de (216) (-695) – financiación a clientes"),
    (2007, 4): (r"Ingresos\(1\), en millones (39\.123) (39\.434)", r"antes de Financiación a Clientes, en (3\.426) (869)"),
    (2008, 1): (r"en millones (9\.853) (8\.934)", r"Cash Flow Libre (1\.059) (-785) – antes de financiación a clientes"),
    (2008, 2): (r"en millones (19\.739) (18\.356)", r"antes de (962) (-29) – Financiación a Clientes"),
    (2008, 3): (r"Ingresos\(1\), en millones (29\.440) (27\.551)", r"antes de financiación a (1\.959) (168)"),
    (2008, 4): (r"Revenues, in millions (43,265) (39,123)", r"Free Cash Flow (2,886) (3,293) -12% before Customer Financing"),
    (2009, 1): (r"Ingresos, en millones (8\.467) (9\.853)", r"Financiación a Clientes , en millones (-600) (1\.022)"),
    (2009, 2): (r"Ingresos, en millones (20\.195) (19\.739)", r"antes de financiación a clientes\(4\), en (-948) (894)"),
    (2009, 3): (r"Ingresos, en millones (29\.723) (29\.440)", r"antes de financiación a (-892) (1\.859)"),
}
YEB = {(2009, 1): (232, 769), (2009, 2): tuple(int(v) for v in nums(C209, r"EBIT\(2\), en millones (888) (1\.158)")), (2009, 3): tuple(int(v) for v in nums(C309, r"EBIT \(2\), en millones (1\.089) (2\.018)"))}
assert YEB[2009, 2][0] - YEB[2009, 1][0] == 656 and YEB[2009, 3][0] - YEB[2009, 2][0] == 201
quote(C209, "EBIT(1), en millones 679 389 +69%")
PRINTS = []
span = {1: "Q1", 2: "first half", 3: "nine months", 4: "full year"}
for (y, q), (f, *pat) in QTR.items():
    rev, ebit = nums(f, pat[0]), nums(f, pat[1])
    ni = nums(f, pat[2]) if pat[2] else None
    eps = nums(f, pat[3])
    ry, fy_ = nums(f, YTD[y, q][0]), nums(f, YTD[y, q][1])
    bn, bp = BOOK[f"{y}-{END[q]}"], BOOK[f"{y - 1}-{END[q]}"]
    dn, dp = int(in_quarter(y, q)), int(in_quarter(y - 1, q))
    m, m0 = ebit[0] / rev[0] * 100, ebit[1] / rev[1] * 100
    fm, fm0 = fy_[0] / ry[0] * 100, fy_[1] / ry[1] * 100
    reg = CNMV[ORIGINAL.get(f[1:], f[1:])][0]
    nq = f"Q{q % 4 + 1} {y + (q == 4)}"
    PRINTS.append({"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": PUB[f], "source": SID[f], "release": f"{PUB[f]}, before the Paris close",
                   "release_time": f"registered in Madrid at {reg[11:]}, so public by that day's Paris close",
                   "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "ebit_m": ebit[0], "ebit_prior_m": ebit[1], "book_m": bn, "book_prior_m": bp, "deliv": dn, "deliv_prior": dp,
                           "ytd_rev_m": ry[0], "ytd_rev_prior_m": ry[1], "ytd_fcf_m": fy_[0], "ytd_fcf_prior_m": fy_[1], "net_income_m": ni[0] if ni else None, "net_income_prior_m": ni[1] if ni else None},
                   "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct(*rev), "ebit_margin": round(m, 2), "ebit_margin_bp": round((m - m0) * 100, 1),
                   "book_b": round(bn / 1000, 3), "book_pct": pct(bn, bp), "deliv_pct": pct(dn, dp), "fcf_margin": round(fm, 2), "fcf_margin_bp": round((fm - fm0) * 100, 1),
                   "ytd": span[q], "eps_q": eps[0], "eps_q_prior": eps[1], "next_print": f"{nq} print",
                   "ebit_note": "the release's quarter table prints €679M; its division table and the first half less the first quarter give €656M" if (y, q) == (2009, 2) else ""})

# ── the years: what a Q4 print adds to the history until the next registration document ──
tax05 = nums(V06, r"Income taxes 81 (\(825\))")[0]
pbt05 = nums(V06, r"Profit before finance costs and income taxes 5?,? ?278 (2,712)")[0] + sum(nums(V06, r"Interest result \(121\) (\(155\))") + nums(V06, r"Other financial result \(123\) (\(22\))"))
tax08 = nums(F08, r"Income taxes (-703)")[0]
pbt08 = nums(F08, r"and income taxes (2,772)")[0] + nums(F08, r"Finance costs (-472)")[0]
TAX05 = (round(-tax05 / pbt05, 4), f"FY05 income tax €{-tax05:,.0f}M / profit before tax €{pbt05:,.0f}M, the last year with neither a loss nor a tax credit")
TAX08 = (round(-tax08 / pbt08, 4), f"FY08 income tax €{-tax08:,.0f}M / profit before tax €{pbt08:,.0f}M")
cash06 = nums(AR06, r"Net cash position €m (4,229) (5,489)")[0]
cash07 = nums(C407, r"Tesorería Neta\(1\), en millones (7\.024) 4\.229")[0]
cash08 = nums(C408, r"Net Cash position, in millions (9,193) 7,024")[0]
quote(AR06, "In 2006, this change contributes € 45 million to EBIT")
NIM05 = round(ni06[1] / REV["2005"] * 100, 2)
ni08 = nums(C408, r"Net Income/Loss\(4\), in millions (1,572)")[0]
YEAR = {2006: dict(ebit=EBIT["2006"], sales=(REV["2006"], REV["2005"]), tax=TAX05, cash=cash06, fcf=FCF["2006"][0], nim=NIM05, nim_note="FY05 net income before goodwill and exceptionals €1,769M / revenues"),
        2007: dict(ebit=[ebit07, 399], sales=(REV["2007"], REV["2006"]), tax=TAX05, cash=cash07, fcf=fcf07[0], nim=NIM05, nim_note="FY05 net income before goodwill and exceptionals €1,769M / revenues"),
        2008: dict(ebit=[ebit08, 52], sales=(REV["2008"], REV["2007"]), tax=TAX08, cash=cash08, fcf=fcf08[0], nim=round(ni08 / REV["2008"] * 100, 2), nim_note="FY08 net income €1,572M / revenues")}


def year_facts(fy):
    y, l = YEAR[fy], f"FY{fy % 100:02d}"
    e, s = y["ebit"], y["sales"]
    return {"prev_fy_ebit_margin": round(e[0] / s[0] * 100, 2), "prev_fy_ebit_margin_note": f"{l} EBIT* €{e[0]:,.0f}M / revenues €{s[0]:,.0f}M", "prev_fy_sales_growth": pct(*s),
            "prev_fy_ebit_m": e[0], "prev_fy_ebit_prior_m": e[1], "check_net_margin": y["nim"], "check_net_margin_note": y["nim_note"], "tax_rate": y["tax"][0], "tax_note": y["tax"][1],
            "cash_label": l, "net_cash_b": y["cash"] / 1000, "fcf_b": y["fcf"] / 1000, "groups": GROUPS[fy], "groups_basis": f"{l} revenues by division before consolidation"}


EXCLUDED = {"2000": "a loss on the company's own figure before goodwill and exceptionals, €-0.06 a share pro forma",
            "2006": "the company lists one-time effects on the A380, A400M and A350 of around €3.4 billion in EBIT* against €199 million of net income before goodwill and exceptionals (€0.25 a share), and publishes no figure without them",
            "2007": "a loss even on the company's own figure before goodwill and exceptionals, €-0.54 a share (€-0.56 as reported)"}
BASIS = ("the company's EPS* before goodwill and exceptionals (amortisation and impairment of goodwill, fair-value adjustments from the EADS, Airbus and MBDA combinations, the dilution gain of 2001), "
         "each year from the latest presentation that prints it, on the average share count")
WHY = {2006: (V06, "Historically, the commercial passenger aircraft market has shown cyclical trends", "Financial Statements 2006"),
       2007: (V07, "Historically, the market for commercial passenger aircraft has shown cyclical trends", "Financial Statements 2007"),
       2008: (V08, "Historically, the market for commercial aircraft has shown cyclical trends", "Registration Document 2008")}
DIV_NOTE = {2006: (0.12, "the dividend for 2006, paid in 2007"), 2007: (0.12, "the dividend for 2007, proposed 2008-03-11"), 2008: (0.20, "the dividend for 2008, proposed 2009-03-10")}
quote(C407, "Dividendo por acción 0,12(5) 0,12")
quote(C408, "Dividend per share 0.20(5) 0.12")
raw_doc = lambda f: f + ".raw"
VINTAGES = []
for fy, f in ((2006, V06), (2007, V07), (2008, V08)):
    ys = [str(y) for y in range(2000, fy + 1)]
    q_ = quote(raw_doc(f), WHY[fy][1])
    e = {**EPS, **({"2008": eps08} if fy == 2008 else {})}
    srcs = [SID[f]] + [SID[x] for x in (P01, P02, P04, P05, P06)] + ([SID[P07]] if fy >= 2007 else []) + ([SID[F08], SID[C408]] if fy == 2008 else [])
    basis = BASIS + "".join(f"; FY{y[2:]} is excluded: {EXCLUDED[y]}" for y in ys if y in EXCLUDED) + ("; FY08 as reported, no figure before exceptionals reached" if fy == 2008 else "")
    VINTAGES.append({"published": PUB[f], "sources": srcs, "company": "European Aeronautic Defence and Space Company EADS N.V.", "exchange": "Euronext Paris", "listed_symbol": "EAD",
                     "fy_label": f"FY{fy % 100:02d}", "business_line": "Airbus aircraft, military transport, helicopters, space, defence electronics and missiles",
                     "eps_normalized": e, "eps_excluded": {y: EXCLUDED[y] for y in ys if y in EXCLUDED}, "eps_reported": {y: REPORTED[y] for y in ys if y in REPORTED},
                     "revenue_eur_b": {y: REV[y] / 1000 for y in ys}, "revenue_label": "revenues (2000 pro forma)", "shares_m": {y: round(SHARES[y], 3) for y in ys if y in SHARES},
                     "pe_window_start": "2001-09-03", "normalization": basis, "kind": "CYCLICAL",
                     "why": f"its own {WHY[fy][2]} says: '{q_}'", "dividend_annual": DIV_NOTE[fy][0], "dividend_note": DIV_NOTE[fy][1], **year_facts(fy)})
for p in PRINTS:
    if p["quarter"] == "Q4 2007":
        p["fy_actual"] = {"fy": 2007, "fy_label": "FY07", "eps_normalized": None, "excluded_note": EXCLUDED["2007"], "eps_source": SID[P07], "revenue_eur_b": REV["2007"] / 1000,
                          "shares_m": round(int(rex(P07, r"Average number of shares outstanding: (803,128,221) in FY 2007")[0].replace(",", "")) / 1e6, 3),
                          "normalization_note": f"FY07 is excluded: {EXCLUDED['2007']}", **year_facts(2007)}
    if p["quarter"] == "Q4 2008":
        p["fy_actual"] = {"fy": 2008, "fy_label": "FY08", "eps_normalized": eps08, "eps_source": SID[F08], "revenue_eur_b": REV["2008"] / 1000, "shares_m": round(SHARES["2008"], 3),
                          "normalization_note": "FY08 as reported, no figure before exceptionals reached", **year_facts(2008)}

# ══════════════════════════════════════════════════════════════════
# 5. Outlook, dividends, dated notes
# ══════════════════════════════════════════════════════════════════
G = lambda fy, f, doc, words, translation: {"fy": fy, "published": PUB[f], "source": SID[f], "doc": doc, "words": quote(f, words), "translation": translation}
GUIDES = [
    G(2007, C207, "first-half 2007 release", "Se prevé que los ingresos de 2007 se reducirán en un porcentaje de una sola cifra baja sobre la base de un tipo de cambio 1 EUR = 1,35 USD. Se prevé que el EBIT* de 2007 permanecerá prácticamente estable al nivel del ejercicio anterior.",
      "2007 revenues are expected to fall by a low single-digit percentage at 1 EUR = 1.35 USD; 2007 EBIT* is expected to stay practically stable at the previous year's level"),
    G(2007, C307, "nine-month 2007 release", "Se prevé que los ingresos de EADS en 2007 experimentarán una reducción muy leve en comparación con 2006, sobre la base de entre 440 y 450 entregas en el ejercicio",
      "2007 revenues are expected to fall very slightly from 2006 on 440 to 450 deliveries; EBIT* is expected to reach break-even"),
    G(2008, C407, "full-year 2007 release", "Se prevé que los ingresos de EADS sobrepasen los 40.000 millones de euros en 2008 en comparación con 2007, con unas entregas de alrededor de 470 aviones en el año. EADS prevé que su EBIT* de 2008 ascenderá a 1.800 millones de euros",
      "2008 revenues are expected above €40 billion on around 470 deliveries; 2008 EBIT* is expected at €1.8 billion"),
    G(2008, C108, "first-quarter 2008 release", "Está previsto que los ingresos de EADS sobrepasen los 40.000 millones de euros en 2008, con unas entregas de alrededor de 470 aviones durante el año. EADS prevé que su EBIT* de 2008 ascenderá a 1.800 millones de euros.",
      "2008 revenues are expected above €40 billion on around 470 deliveries; 2008 EBIT* is expected at €1.8 billion"),
    G(2008, C208, "first-half 2008 release", "Está previsto que los ingresos de EADS superen los 40.000 millones de euros en 2008, con la entrega de unos 470 aviones en dicho ejercicio. EADS espera que su EBIT* de 2008 alcance los 1.800 millones de euros.",
      "2008 revenues are expected above €40 billion on some 470 deliveries; 2008 EBIT* is expected to reach €1.8 billion"),
    G(2008, C308, "nine-month 2008 release", "Las previsiones de crecimiento de los ingresos de EADS a más de 40.000 millones de euros en 2008 permanecen invariables, con más de 470 entregas de aviones en el ejercicio.",
      "the forecast of 2008 revenues above €40 billion is unchanged, on more than 470 deliveries; EBIT* should exceed the €1.8 billion forecast, before any further A400M effect"),
    G(2009, C408, "full-year 2008 release", "Based on a stable delivery assumption and a US dollar rate of € 1 = US$ 1.39, EADS revenues should roughly be in line with the 2008 level. Under these assumptions, EBIT* before one-offs should be down in 2009 but significantly positive", ""),
    G(2009, C109, "first-quarter 2009 release", "los ingresos de EADS deberían ser aproximadamente iguales a los de 2008. Según estas hipótesis, el EBIT* antes de partidas no recurrentes debería descender en 2009, aunque situado en una notable cifra positiva",
      "2009 revenues should be roughly equal to 2008's; EBIT* before one-offs should fall in 2009 but stay clearly positive"),
    G(2009, C209, "first-half 2009 release", "los ingresos de EADS básicamente deberían igualar el nivel de 2008. Con estas hipótesis, el EBIT* antes de extraordinarios en el segundo semestre de 2009 debería ser positivo, aunque inferior que en el primer semestre del ejercicio.",
      "2009 revenues should basically equal the 2008 level; second-half EBIT* before one-offs should be positive but below the first half's"),
    G(2009, C309, "nine-month 2009 release", "los ingresos de EADS en 2009 deberían mantenerse básicamente en el mismo nivel que en 2008.",
      "2009 revenues should stay basically at the 2008 level; EBIT* before one-offs should be around €2 billion, and no forecast of EBIT* itself is possible"),
]
quote(C307, "se prevé que el EBIT* de EADS alcance el punto de inflexión en el ejercicio 2007")
quote(C308, "EADS debería superar sus previsiones de de 1.800 millones de euros")
quote(C309, "El EBIT* del ejercicio 2009 antes de partidas no recurrentes debería ascender a unos 2.000 millones de euros.")
quote(C309, "EADS no puede dar una estimación del EBIT* para el ejercicio completo")
DIVS = [{"published": PUB[C407], "source": SID[C407], "annual": 0.12, "note": "the dividend for 2007, proposed 2008-03-11"},
        {"published": PUB[C408], "source": SID[C408], "annual": 0.20, "note": "the dividend for 2008, proposed 2009-03-10"}]
quote(A4, "EADS cree que tendrá que gastar entre 1.200 millones de euros y 1.400 millones de euros")
quote(C307, "los gastos del programa A400M a escala de todo el Grupo, de 1.370 millones de euros")
quote(A38, "el plan actual de Airbus es hacer 12 entregas (en lugar de 13) en 2008 y 21 (en lugar de 25) en 2009")
quote(C408, "In 2008, EADS’ EBIT* was impacted by € -704 million related to the A400M programme.")
quote(C408, "OCCAR has the contractual right to claim termination of the entire A400M Launch Contract as of 1 April 2009")
quote(C309, "la provisión para el A400M, para la que ya se han dotado 2.400 millones de euros")
quote(C309, "-224 millones de euros en los nueve primeros meses")
note = lambda kind, f, t: {"kind": kind, "published": PUB[f], "source": SID[f], "text": t}
NOTES = [
    note("a400m", A4, "A400M: the company expects a charge of €1.2 to 1.4 billion for the delay of the military transport (release of 2007-11-05)."),
    note("a400m", C307, "A400M: €1,370 million charged to EBIT* in Q3 2007 for the delay of the military transport (nine-month 2007 release)."),
    note("a380", A38, "A380: 12 deliveries planned in 2008 (13 before) and 21 in 2009 (25 before); the cost isn't yet known (release of 2008-05-13)."),
    note("a400m", C308, "A400M: €341 million charged to EBIT* in Q3 2008; no reliable schedule for the engines and systems, so further delays (nine-month 2008 release)."),
    note("a400m", A4N, "A400M: a new approach is proposed to the launch nations, with the first delivery around three years after the first flight; the cost can't yet be determined (release of 2009-01-09, registered 2009-01-12)."),
    note("a400m", C408, "A400M: €704 million charged to EBIT* in 2008; the launch customer may claim termination of the whole contract from 1 April 2009 (full-year 2008 release)."),
    note("a400m", C109, "A400M: €120 million charged to EBIT* in Q1 2009; the seven launch nations agreed on a three-month moratorium to the end of June 2009 (first-quarter 2009 release)."),
    note("a400m", C209, "A400M: €191 million charged to EBIT* in the first half of 2009; the launch nations keep to the programme while negotiations run to the end of the year (first-half 2009 release)."),
    note("a380", C408, "A380: 12 delivered in 2008, as planned; higher costs are charged to the programme (full-year 2008 release)."),
    note("a380", C209, "A380: 14 deliveries expected in 2009; the costs are still higher than planned (first-half 2009 release)."),
    note("a400m", C309, "A400M: €224 million charged to EBIT* in the first nine months of 2009, €2.4 billion provided so far; South Africa withdraws its order for eight (nine-month 2009 release)."),
]
quote(C308, "actualizará el cargo del A400M, para el que se registraron 341 millones de euros en el tercer trimestre de 2008")
quote(C109, "las siete naciones de lanzamiento han acordado un período de moratoria de tres meses hasta el final de junio de 2009")
quote(C109, "La repercusión de -120 millones de euros en el EBIT* del primer trimestre")
quote(C209, "-191 millones de euros en los seis primeros meses")
quote(C209, "para permitir que continúen las negociaciones hasta final de año")
quote(C408, "For the A380 programme, Airbus achieved its goal of delivering 12 aircraft in 2008")
quote(C408, "The underlying business strength is partially offset by A380 charges, reflecting an unexpected increase of cost")
quote(C209, "Airbus espera entregar 14 A380 en 2009. Los costes del A380 son aún más altos de lo previsto")
quote(C309, "EADS lamenta la decisión del Gobierno de Sudáfrica de retirarse del programa A400M y cancelar su pedido de ocho aviones.")

# ══════════════════════════════════════════════════════════════════
# 6. The price basis: prices the company's own reports print
# ══════════════════════════════════════════════════════════════════
MONTHS = {"2001-09": (19.94, 9.14), "2001-10": (13.65, 9.90), "2001-11": (14.57, 12.00), "2001-12": (15.24, 13.05), "2002-01": (14.90, 12.52), "2002-02": (14.80, 12.71), "2002-03": (17.45, 14.53)}
for (hi, lo) in MONTHS.values():
    assert re.search(rf"{hi:.2f} {lo:.2f}", text(P01)), (hi, lo)
    quote(P01, f"{hi:.2f} {lo:.2f}")
AR07, AR08, AR04, AR09 = "annual-review-2007", "annual-report08-annual-review-en", "eads-annual-report-2004", "eads-annual-review-2009-bringing-our-world-together"
quote(AR04, "Closing at €21.39 on 31st December")
quote(AR04 + ".raw", "2004 low of €16.55")
quote(AR06 + ".raw", "High in 2006 on Paris Stock Market: € 35.42 on 27th March")
quote(AR06 + ".raw", "Low in 2006 on Paris Stock Market: € 16.75 on 14th June")
quote(AR07, "the share price closed at € 21.83")
quote(AR07 + ".raw", "Low in 2007 on Paris Stock Market: € 19.35 on 17th August")
quote(AR08, "On 31 December, EADS’ share price closed at € 12.03")
quote(AR08, "High in 2008 on Paris Stock Market: € 21.35 on 2 January")
quote(AR08, "Low in 2008 on Paris Stock Market: € 9.55 on 16 October")
quote(AR09, "On 31 December, the EADS share price closed at € 14.09.")
PRICE = {"months_high_low": {"source": SID[P01], "published": PUB[P01], "values": {k: list(v) for k, v in MONTHS.items()}},
         "points": [{"day": "2004-12-31", "field": "close", "value": 21.39, "published": "2005-04-26"}, {"day": "2004", "field": "lowest close", "value": 16.55, "published": "2005-04-26"},
                    {"day": "2006-03-27", "field": "high", "value": 35.42, "published": PUB[V06]}, {"day": "2006-06-14", "field": "low", "value": 16.75, "published": PUB[V06]},
                    {"day": "2007-12-31", "field": "close", "value": 21.83, "published": "2008-05-07"}, {"day": "2007-08-17", "field": "low", "value": 19.35, "published": "2008-05-07"},
                    {"day": "2008-12-31", "field": "close", "value": 12.03, "published": "2009-05-11"}, {"day": "2008-01-02", "field": "close", "value": 21.35, "published": "2009-05-11"},
                    {"day": "2008-10-16", "field": "close", "value": 9.55, "published": "2009-05-11"}, {"day": "2009-12-31", "field": "close", "value": 14.09, "published": "2010-05-07"}],
         "note": "Yahoo's series starts on 2001-09-03, after the listing of 2000-07-10; it lists no factor, and its closes are the prices the company's reports print"}

used = {s for v in VINTAGES for s in v["sources"]} | {x["source"] for x in PRINTS + GUIDES + DIVS + NOTES}
FACTS = {"_doc": ("European Aeronautic Defence and Space Company EADS N.V. (Euronext Paris: EAD) 2008-2009, generated by retro/generators/air/gen_air.py from the CNMV register and the "
                  "company's own documents (retro/README.md, 'AIR'). Method r2. Do not edit by hand."),
         "ticker": "AIR", "sources": SOURCES, "history_vintages": VINTAGES, "prints": PRINTS, "guides": GUIDES, "dividends": DIVS, "notes": NOTES, "events": [], "company_names": [],
         "splits": [], "distributions": [], "rule_t": RULE_T, "price_basis": PRICE,
         "record": {"order_books_m": BOOK, "scans": SCANS, "deliveries_cumulative": {f"{y}-Q{q}": v for (y, q), v in sorted(CUM.items())}}}
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    same_ = open(OUT, encoding="utf-8").read() == out
    print("identical" if same_ else "DIFFERS", n, "strings")
    sys.exit(0 if same_ else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_air.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(PRINTS), "prints", len(VINTAGES), "vintages", n, "strings;", "thresholds", {k: list(v["thresholds"].values()) for k, v in RULE_T.items()})
