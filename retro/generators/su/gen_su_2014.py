#!/usr/bin/env python3
"""
Extend retro/facts/SU.json (Schneider Electric, Euronext Paris: SU) to 2014-2017 from the documents' converted text.

    python3 retro/generators/su/fetch_su.py DIR
    python3 -I retro/generators/su/gen_su_2014.py DIR [--check]

The base is the 2008-2013 sheet, which gen_su_2010.py regenerates into DIR; every fact of it stays as it is (asserted) and this file appends, with
that file's readers and rules. The company's own English releases and accounts serve for the figures and the objectives, the French documents de
référence for the vintages, prices and risk factors. Every figure is read from its own labelled row, every rate is computed, every quoted sentence is
asserted in its own document, and DIR/checklist_su_2014.json is written for verbatim.py. A document without an hour counts from the next Paris
trading day.
"""
import copy
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "SU.json")
D = sys.argv[1]
CHECK = "--check" in sys.argv
if "--out" in sys.argv:                            # gen_su_2018.py regenerates this range as its base
    OUT = sys.argv[sys.argv.index("--out") + 1]
_BASE = os.path.join(D, "SU_2008_2013.json")
_argv, sys.argv = sys.argv, [os.path.join(HERE, "gen_su_2010.py"), D, "--out", _BASE]
_spec = importlib.util.spec_from_file_location("gen_su_2010", sys.argv[0])
P = importlib.util.module_from_spec(_spec)         # its readers (quote, grab), its price days and its tables, which this file extends
_spec.loader.exec_module(P)
sys.argv = _argv
with open(_BASE, encoding="utf-8") as _fh:
    BASE = json.load(_fh)
F = copy.deepcopy(BASE)
quote, grab, pct, nxt, SRC, SID, URLS, T = P.quote, P.grab, P.pct, P.nxt, P.SRC, P.SID, P.URLS, P.T
P.CHECKLIST.clear()
P.SITE["co"] = "https://www.se.com/"
OLD_IDS = set(SRC)

# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════


def source(f, title, supports, published, filed, where="dila"):
    P.source(f, title, supports, published, filed, where)
    SID[f] = next(k for k, s in SRC.items() if s["file"] == f + ".txt")
    return f


LATER, SAME, ACC = P.LATER, P.SAME, P.ACC
INV = source("FCECO032289_20140117", T("release on the completed purchase of Invensys"), "purchase closed, new shares", "2014-01-17", SAME("2014-01-17", "14:30"))
APP = source("FCECO032428_20140205", T("release on the sale of Invensys' Appliance division"), "agreement to sell", "2014-02-05", LATER("2014-02-05"))
E13 = source("FCECO032573_20140220", T("2013 annual results release"), "2013 results, Q4 2013 revenue, dividend, 2014 objectives", "2014-02-20", LATER("2014-02-20"))
A13 = source("FCECO032577_20140220", T("consolidated accounts 2013"), "2013 income statement, cash flow, shares", "2014-02-20", ACC("2014-02-20"))
R13 = source("rd2013", T("rapport annuel 2013, document de référence"), "accounts of 2012-2013, dividend, share prices", nxt("2014-03-21"),
             "filed with the AMF 2014-03-20, announced 2014-03-21, no hour given, so used from the next trading day", "bnains")
CST = source("FCECO033053_20140403", T("release on the planned sale of Custom Sensors & Technologies"), "exclusive talks", "2014-04-03", LATER("2014-04-03"))
S114 = source("FCECO033275_20140424", T("first-quarter 2014 revenue release"), "Q1 2014 revenue, 2014 objectives", "2014-04-24", LATER("2014-04-24"))
H114 = source("FCECO034283_20140730", T("first-half 2014 results release"), "H1 2014 results, Q2 2014 revenue, 2014 objectives", "2014-07-30", LATER("2014-07-30"))
A114 = source("FCECO034281_20140730", T("half-year financial report to 30 June 2014"), "H1 2014 accounts, the company's new legal form", "2014-07-30", ACC("2014-07-30"))
CSTD = source("FCECO034768_20141001", T("release on the completed sale of Custom Sensors & Technologies"), "sale closed", "2014-10-01", LATER("2014-10-01"))
S314 = source("FCECO034986_20141029", T("third-quarter 2014 revenue release"), "Q3 2014 revenue, 2014 objectives", "2014-10-29", LATER("2014-10-29"))
E14 = source("FCBWR083373_20150219", T("2014 annual results release"), "2014 results, Q4 2014 revenue, dividend, 2015 objectives", "2015-02-19", LATER("2015-02-19"))
A14 = source("se_a2014", T("consolidated accounts 2014"), "2014 income statement, cash flow, shares", "2015-02-19", ACC("2015-02-19"), "co")
ON = source("FCBWR083375_20150219", T("release on its 2015-2020 company programme"), "share buyback planned", "2015-02-19", LATER("2015-02-19"))
R14 = source("rd2014", T("rapport annuel 2014, document de référence"), "accounts of 2013-2014, dividend, share prices", nxt("2015-03-20"),
             "filed with the AMF 2015-03-19, announced 2015-03-20, no hour given, so used from the next trading day", "bnains")
S115 = source("se_q12015", T("first-quarter 2015 revenue release"), "Q1 2015 revenue, 2015 objectives", "2015-04-21", LATER("2015-04-21"), "co")
AVE = source("FCBWR086711_20150720", T("release on a planned combination with AVEVA"), "preliminary agreement", "2015-07-20", LATER("2015-07-20"))
H115 = source("FCBWR086973_20150729", T("first-half 2015 results release"), "H1 2015 results, Q2 2015 revenue, 2015 objectives", "2015-07-29", LATER("2015-07-29"))
A115 = source("se_ah2015", T("half-year financial report to 30 June 2015"), "H1 2015 accounts", "2015-07-29", ACC("2015-07-29"), "co")
S315 = source("FCBWR088818_20151029", T("third-quarter 2015 revenue release"), "Q3 2015 revenue, 2015 objectives", "2015-10-29", LATER("2015-10-29"))
JUNO = source("FCBWR088836_20151030", T("release on the sale of Juno Lighting"), "agreement to sell, expected loss", "2015-10-30", SAME("2015-10-30", "14:30"))
JUND = source("FCBWR089732_20151211", T("release on the completed sale of Juno Lighting"), "sale closed, expected loss", "2015-12-11", SAME("2015-12-11", "15:00"))
AVX = source("FCBWR089787_20151215", T("release on the end of its talks with AVEVA"), "talks ended", "2015-12-15", LATER("2015-12-15"))
E15 = source("FCBWR090987_20160217", T("2015 annual results release"), "2015 results, adjusted EPS, Q4 2015 revenue, dividend, 2016 objectives", "2016-02-17", LATER("2016-02-17"))
A15 = source("se_a2015", T("consolidated accounts 2015"), "2015 income statement, cash flow, shares", "2016-02-17", ACC("2016-02-17"), "co")
R15 = source("rd2015", T("rapport annuel 2015, document de référence"), "accounts of 2014-2015, dividend, share prices", nxt("2016-03-17"),
             "filed with the AMF 2016-03-17, no hour given, so used from the next trading day", "bnains")
S116 = source("FCBWR092320_20160421", T("first-quarter 2016 revenue release"), "Q1 2016 revenue, 2016 objectives", "2016-04-21", LATER("2016-04-21"))
H116 = source("FCBWR094607_20160728", T("first-half 2016 results release"), "H1 2016 results, Q2 2016 revenue, 2016 objectives", "2016-07-28", LATER("2016-07-28"))
A116 = source("FCBWR094609_20160728", T("half-year financial report to 30 June 2016"), "H1 2016 accounts", "2016-07-28", ACC("2016-07-28"))
S316 = source("FCBWR096480_20161027", T("third-quarter 2016 revenue release"), "Q3 2016 revenue, 2016 objectives", "2016-10-27", LATER("2016-10-27"))
TAX = source("FCECO042122_20170109", T("release on its deferred tax assets"), "one-off tax charge for 2016", "2017-01-09", LATER("2017-01-09"))
E16 = source("se_fy2016", T("2016 annual results release"), "2016 results, adjusted EPS, Q4 2016 revenue, dividend, 2017 objectives", "2017-02-16", LATER("2017-02-16"), "co")
A16 = source("se_a2016", T("consolidated accounts 2016"), "2016 income statement, cash flow, shares", "2017-02-16", ACC("2017-02-16"), "co")
R16 = source("rd2016", T("rapport annuel 2016, document de référence"), "accounts of 2015-2016, dividend, share prices", nxt("2017-03-17"),
             "filed with the AMF and announced 2017-03-17, no hour given, so used from the next trading day", "bnains")
DTN = source("FCECO042851_20170403", T("release on the sale of Telvent DTN"), "agreement to sell, share buyback", "2017-04-03", LATER("2017-04-03"))
S117 = source("FCECO043041_20170420", T("first-quarter 2017 revenue release"), "Q1 2017 revenue, 2017 objectives", "2017-04-20", LATER("2017-04-20"))
DTND = source("FCECO043539_20170601", T("release on the completed sale of Telvent DTN"), "sale closed", "2017-06-01", LATER("2017-06-01"))
H117 = source("se_h12017", T("first-half 2017 results release"), "H1 2017 results, Q2 2017 revenue, 2017 objectives", "2017-07-27", LATER("2017-07-27"), "co")
A117 = source("FCECO044143_20170727", T("half-year financial report to 30 June 2017"), "H1 2017 accounts", "2017-07-27", ACC("2017-07-27"))
ASCO = source("FCECO044155_20170727", T("release on its planned purchase of ASCO Power Technologies"), "agreement to buy", "2017-07-27", LATER("2017-07-27"))
AVN = source("FCECO044431_20170905", T("release on the combination of its industrial software with AVEVA"), "agreed terms", "2017-09-05", LATER("2017-09-05"))
S317 = source("FCECO044933_20171026", T("third-quarter 2017 revenue release"), "Q3 2017 revenue, 2017 objectives", "2017-10-26", LATER("2017-10-26"))
ASCD = source("FCECO044983_20171031", T("release on the completed purchase of ASCO Power Technologies"), "purchase closed", "2017-10-31", LATER("2017-10-31"))
PUB = P.PUB
# each document names its own day (the 2013 results release misprints its year; the register's file and the accounts' approval of 19 February 2014 date it)
for f, s in ((INV, "January 17, 2014"), (APP, "February 5, 2014"), (E13, "of directors on February 19, 2014"), (R13, "des Marchés Financiers, le 20 mars 2014"), (CST, "April 3, 2014"),
             (S114, "April 24, 2014"), (H114, "July 30, 2014"), (CSTD, "October 1, 2014"), (S314, "October 29, 2014"), (E14, "February 19, 2015"), (ON, "19 February, 2015"),
             (R14, "Marchés Financiers, le 19 mars 2015"), (S115, "April 21, 2015"), (AVE, "July 20, 2015"), (H115, "July 29, 2015"), (S315, "October 29, 2015"),
             (JUNO, "October 30, 2015"), (JUND, "December 11, 2015"), (AVX, "December 15, 2015"), (E15, "February 17, 2016"), (R15, "Marchés Financiers, le 17 mars 2016"),
             (S116, "April 21, 2016"), (H116, "July 28, 2016"), (S316, "October 27, 2016"), (TAX, "January 9, 2017"), (E16, "February 16, 2017"),
             (R16, "Autorité des marchés financiers, le 17 mars"), (DTN, "April 3rd, 2017"), (S117, "April 20, 2017"), (DTND, "June 1, 2017"), (H117, "(France), July 27, - Schneider Electric announced today"), (H117, "were established by the Board of Directors on July 26, 2017"),
             (ASCO, "27 July 2017"), (AVN, "September 5, 2017"), (S317, "October 26, 2017"), (ASCD, "31 October 2017"),
             ("FCECO032882_20140321", "on March 20, 2014"), ("FCECO032882_20140321", "March 21, 2014"), ("FCBWR083959_20150320", "March 20, 2015"),
             ("FCECO042725_20170317", "March 17, 2017")):
    quote(f, s)

# ══════════════════════════════════════════════════════════════════
# 2. The annual accounts
# ══════════════════════════════════════════════════════════════════
Y, row = P.Y, P.row
ALL = r"attributable to owners of the parent \| # \| #"
OP, FIN, TX = r"Operating income \| # \| #", r"Net financial income/\(loss\) \| # \| #", r"Income tax expense \| 10 \| # \| #"
Y[2013] = dict(sales=row(A13, r"Revenue \| 3 \| # \| #"), ebita=row(A13, r"EBITA\*\*\* \| # \| #"), op=row(A13, OP), fin=row(A13, FIN), tax=row(A13, TX),
               basic=row(A13, r"\(in euros per share\) \| 21\.3 \| # \| #"), dil=row(A13, r"\(in euros per share\) \| (?=3\.40)# \| #"),
               cf=[grab(A13, r"before changes in operating assets and \| liabilities \| #"), 2802.0], ni=row(A13, ALL), fcf=row(E13, r"Free cash flow \| # \| #")[::-1])
Y[2014] = dict(sales=row(A14, r"Revenue \| 3 \| # \| #"), ebita=row(A14, r"EBITA\*\*\* \| # \| #"), op=row(A14, OP), fin=row(A14, FIN), tax=row(A14, TX),
               basic=row(A14, r"per share \(in euros per share\) \| 21\.3 \| # \| #"), dil=row(A14, r"per share \(in euros per share\) \| (?=3\.37)# \| #"),
               cf=row(A14, r"before changes in current assets and liabilities \| # \| #"), ni=row(A14, ALL), fcf=row(E14, r"Free cash flow \| # \| #")[::-1])
DIL15 = row(A15, r"per share \(in euros per share\) \| (?=2\.46)# \| #")
BAS15 = row(A15, r"per share \(in euros per share\) \| 21\.3 \| # \| #")
Y[2015] = dict(sales=row(A15, r"Revenue \| 3 \| # \| #"), ebita=row(A15, r"EBITA\*\* \| # \| #"), op=row(A15, OP), fin=row(A15, FIN), tax=row(A15, TX),
               basic=row(E15, r"Adjusted EPS \(€\) \| # \| #")[::-1], dil=row(E15, r"Adjusted Earnings per share \| # \| #")[::-1],
               cf=row(A15, r"before changes in current assets and \| # \| #"), ni=row(A15, ALL), fcf=row(E15, r"Free Cash Flow \| # \| #")[::-1])
DIL16 = row(A16, r"\(in euros per \| share\) \| (?=3\.09)# \| #")
BAS16 = row(A16, r"\(in euros \| per share\) \| 21\.2 \| # \| #")
Y[2016] = dict(sales=row(A16, r"Revenue \| 3 \| # \| #"), ebita=row(A16, r"EBITA\*\* \| # \| #"), op=row(A16, OP), fin=row(A16, FIN), tax=row(A16, TX),
               basic=row(E16, r"Adjusted EPS \(€\) \| # \| #")[::-1], dil=row(E16, r"Adjusted EPS \(€\) \| # \| #", 1)[::-1],
               cf=row(E16, r"Operating cash flow \| # \| #")[::-1], ni=row(A16, ALL), fcf=row(E16, r"Free Cash Flow \| # \| #")[::-1])
assert Y[2013] == dict(sales=[23551, 23946], ebita=[3309, 3341], op=[3091, 2866], fin=[-483, -446], tax=[-665, -554], basic=[3.43, 3.34], dil=[3.40, 3.31], cf=[2673, 2802],
                       ni=[1888, 1813], fcf=[2187, 2082]), Y[2013]
assert Y[2014] == dict(sales=[24939, 23392], ebita=[3155, 3254], op=[2896, 3039], fin=[-467, -484], tax=[-551, -651], basic=[3.39, 3.43], dil=[3.37, 3.40], cf=[2640, 2628],
                       ni=[1941, 1888], fcf=[1704, 2160]), Y[2014]
assert Y[2015] == dict(sales=[26640, 24939], ebita=[2801, 3155], op=[2229, 2896], fin=[-446, -467], tax=[-389, -551], basic=[3.73, 3.51], dil=[3.73, 3.51], cf=[2715, 2640],
                       ni=[1407, 1941], fcf=[2045, 1704]), Y[2015]
assert Y[2016] == dict(sales=[24693, 26640], ebita=[3104, 2801], op=[2951, 2229], fin=[-462, -446], tax=[-712, -389], basic=[3.77, 3.73], dil=[3.77, 3.73], cf=[2942, 2715],
                       ni=[1750, 1407], fcf=[2206, 2045]), Y[2016]
assert (DIL15, BAS15, DIL16, BAS16) == ([2.46, 3.37], [2.47, 3.39], [3.09, 2.46], [3.12, 2.47])
P.SHD.update({y: grab(f, r"Average weighted number of shares \| # \| # \| # \| #")[1] / 1000 for y, f in ((2013, A13), (2014, A14), (2015, A15), (2016, A16))})
SHD = P.SHD
assert [SHD[y] for y in (2013, 2014, 2015, 2016)] == [555.316, 576.946, 572.015, 566.946], SHD
for y, d in ((2013, 3.40), (2014, 3.37), (2015, 2.46), (2016, 3.09)):      # EPS, net income and shares agree
    assert abs(Y[y]["ni"][0] / SHD[y] - d) < 0.007, y
# the company's adjusted EPS: its adjusted net income over the basic count, from the 2015 results on, with 2014 beside it
ADJN = {2015: row(E15, r"Adjusted Net income \| # \| #"), 2016: row(E16, r"Adjusted Net income \| # \| #")}
assert ADJN == {2015: [2008, 2119], 2016: [2119, 2117]}
assert abs(2119 / 568.346 - 3.73) < 0.005 and abs(2008 / 572.166 - 3.51) < 0.005 and abs(2117 / 561.222 - 3.77) < 0.005
for f, s in ((E15, "Impairment of Pelco net of tax 180"), (E15, "Restructuring charges post-tax"), (E16, "Restructuring charges post-tax"), (E16, "Impairment of Pelco net of tax 180 0")):
    quote(f, s)
# 2014's own release gives a net income before Invensys costs (€2,003M) without a per-share figure: nothing is derived
grab(E14, r"Invensys acquisition & \| (?=1,898)# \| #")
quote(E13, "2012 figures restated for the application of IAS 19 Revised")
quote(A14, "The 2013 figures were restated from discontinued operations and change in consolidation method disclosed in note 1")

REG = ("Western Europe", "Asia-Pacific", "North America", "Rest of the World")
for y, f, i in ((2013, E13, 3), (2014, E14, 0), (2015, E15, 0), (2016, E16, 0)):
    n = 6 if y == 2013 else 4
    P.G[y] = [[r.replace("World", "world"), round(x[i] / 1000, 4), x[i + 1]] for r in REG for x in [grab(f, r + r" \| #" * n)]]
    assert abs(sum(x[1] for x in P.G[y]) * 1000 - Y[y]["sales"][0]) <= 1.5, (y, P.G[y])
P.DEBT.update({2013: grab(E13, r"net debt decreased to €# million"), 2014: grab(E14, r"net debt amounted to €# million"),
               2015: grab(E15, r"net debt at December 31, 2015 amounted to €# million"), 2016: grab(E16, r"net debt at December 31, 2016 amounted to €# million")})
P.DV.update({2013: grab(E13, r"approve a dividend of €#"), 2014: grab(E14, r"approve a dividend of €#"), 2015: grab(E15, r"2015 dividend of €# per share"),
             2016: grab(E16, r"The proposed dividend is €# per share")})
assert [P.DEBT[y] for y in range(2013, 2017)] == [3331, 5022, 4631, 4824] and [P.DV[y] for y in range(2013, 2017)] == [1.87, 1.92, 2.0, 2.04], (P.DEBT, P.DV)

# ══════════════════════════════════════════════════════════════════
# 3. The history vintages
# ══════════════════════════════════════════════════════════════════
P.cyc.update({R13: ("marchés mondiaux, concurrentiels et cycliques",), R14: ("marchés mondiaux, concurrentiels et cycliques",), R15: ("marchés mondiaux, concurrentiels et cycliques",),
              R16: ("ses activités sur des marchés mondiaux,", "concurrentiels et cycliques")})
o13 = (Y[2013]["dil"][0], 23551, SHD[2013], A13)
o13n = (Y[2014]["dil"][1], 23392, SHD[2013], A14)
o14 = (Y[2014]["dil"][0], 24939, SHD[2014], A14)
o14n = (Y[2015]["basic"][1], 24939, SHD[2014], E15)
o15 = (Y[2015]["basic"][0], 26640, SHD[2015], E15)
o16 = (Y[2016]["basic"][0], 24693, SHD[2016], E16)
early = {2009: P.o09n, 2010: P.o10n, 2011: P.o11n, 2012: P.o12}
ADJ12 = P.ADJ.replace("against €3.39 and €3.34 as reported)", "against €3.39 and €3.34 as reported before the 2013 change in pension accounting)")
ADJ15 = ("; 2014 and 2015 are the company's own adjusted EPS (€3.51 and €3.73 a basic share, against €3.37 and €2.46 diluted as reported): without restructuring and Invensys integration "
         "costs, results of business sales and the write-down of Pelco")
ADJ16 = ("; 2014 to 2016 are the company's own adjusted EPS (€3.51, €3.73 and €3.77 a basic share, against €3.37, €2.46 and €3.09 diluted as reported): without restructuring and Invensys "
         "integration costs, results of business sales, the write-down of Pelco and, in 2016, a write-down of deferred tax assets")


def vintage(fy, f, own, extra, note):
    v = P.vintage(fy, f, own, extra, P.REST_NEW + ADJ12 + note)
    v["company"] = "Schneider Electric SA" if fy == 2013 else "Schneider Electric SE"
    v["sources"] = [s for s in v["sources"] if s not in ("SU5", "SU6") and not (s == "SU8" and fy - 9 > 2006)]      # they printed 2003 and 2004-2006
    return v


NEWV = [vintage(2013, R13, {**early, 2013: o13}, [E13], ""),
        vintage(2014, R14, {**early, 2013: o13n, 2014: o14}, [E14], ""),
        vintage(2015, R15, {**early, 2013: o13n, 2014: o14n, 2015: o15}, [A15], ADJ15),
        vintage(2016, R16, {**early, 2013: o13n, 2014: o14n, 2015: o15, 2016: o16}, [A16], ADJ16)]
assert all(len(v["eps_normalized"]) == 10 == len(v["revenue_eur_b"]) for v in NEWV)

# ══════════════════════════════════════════════════════════════════
# 4. The prints
# ══════════════════════════════════════════════════════════════════
HALF = r"in operating assets and liabilities \| # \| #"
E2 = r"\(in euros per share\) \| # \| #"
R = {**{f"FY {y}": dict(sales=Y[y]["sales"], ebita=Y[y]["ebita"], eps=Y[y]["basic"], cf=Y[y]["cf"]) for y in (2013, 2014, 2015, 2016)},
     "H1 2013": P.R["H1 2013"],
     "H1 2014": dict(sales=grab(A114, r"Revenue \| 3 \| # \| #"), ebita=grab(A114, r"EBITA\*\* \| # \| #"), eps=grab(A114, E2), cf=grab(A114, HALF)),
     "H1 2015": dict(sales=grab(A115, r"Revenue \| 3 \| # \| #"), ebita=[1368.0, grab(A115, r"EBITA\*\* \| 1 368 \| #")], eps=grab(A115, E2), cf=grab(A115, HALF)),
     "H1 2016": dict(sales=grab(A116, r"Revenue \| 3 \| # \| #"), ebita=[grab(A116, r"EBITA\*\* \| # \| 1, 368"), 1368.0], eps=grab(A116, E2), cf=grab(A116, HALF)),
     "H1 2017": dict(sales=grab(A117, r"Revenue \| 3 \| # \| #"), ebita=grab(A117, r"EBITA\*\*\* \| # \| #"), eps=grab(A117, r"per share \| (?=1\.72)# \| #"),
                     cf=grab(A117, r"assets and liabilities \| (?=1,367)# \| #"))}
WANT = {"H1 2014": ([11700, 11335], [1376, 1455], [1.44, 1.52], [1083, 1045]), "H1 2015": ([12848, 11700], [1368, 1376], [1.26, 1.44], [1134, 1083]),
        "H1 2016": ([11846, 12848], [1430, 1368], [1.44, 1.26], [1306, 1134]), "H1 2017": ([12173, 11742], [1633, 1448], [1.72, 1.44], [1367, 1320])}
for k, w in WANT.items():
    assert tuple(R[k][x] for x in ("sales", "ebita", "eps", "cf")) == w, (k, R[k])
IMPLIED = "the year-ago quarter is restated and not printed: the figure the stated growth gives"
# (quarter, document, what, results on hand, further sources, reported and organic growth as stated, year-ago quarter where not the one of the print a year before, sentences, next print)
WHAT = [
    ("Q4 2013", E13, "annual results", "FY 2013", [A13], -3.4, 0.6, 6220, None, ("Fourth quarter 2013 revenue was €6,220 million, up 0.6% like-for-like", "Group 6,220 +0.6% -3.4% 23,551 +0.4% -1.6%"),
     "Q1 2014 print (first-quarter revenue, 24 April)", "First-quarter 2014 revenue will be released on April 24, 2014"),
    ("Q1 2014", S114, "first-quarter revenue", "FY 2013", [], 7.7, 2.5, 5671, 5268, ("revenues of €5,671 million, up 7.7% year-on-year on current structure and exchange rate basis. Organic revenues were up 2.5%",
                                                                                 "Group 5,268 5,671 +2.5% +10.4% -5.2% +7.7%"),
     "Q2 2014 print (first-half results, 30 July)", "2014 half year results and second quarter revenues will be released on July 30, 2014"),
    ("Q2 2014", H114, "first-half results", "H1 2014", [A114], -0.7, -1.1, 6136, IMPLIED,
     ("Second quarter 2014 revenues were €6,136 million, down -0.7% on reported basis, up +4.8% on constant FX basis. Like-for-like revenues were down -1.1% in this quarter",),
     "Q3 2014 print (third-quarter revenue, 29 October)", "Third quarter 2014 revenues will be released on October 29, 2014"),
    ("Q3 2014", S314, "third-quarter revenue", "H1 2014", [], 7.0, 1.6, 6285, IMPLIED, ("Group 6,285 +1.6% +7.0% 17,985 +0.9% +4.5%",),
     "Q4 2014 print (annual results, 19 February)", "2014 full year results and 2015 Investor Day will be presented on February 19, 2015"),
    ("Q4 2014", E14, "annual results", "FY 2014", [A14], 12.5, 2.5, 6954, IMPLIED, ("Fourth quarter 2014 revenues were €6,954 million, up +2.5% on an organic basis and +12.5% on a reported basis",),
     "Q1 2015 print (first-quarter revenue, 21 April)", "First quarter 2015 revenues will be released on April 21, 2015"),
    ("Q1 2015", S115, "first-quarter revenue", "FY 2014", [], 7.8, -2.0, 5996, IMPLIED, ("Group 5,996 -2.0% -0.5% +7.8%",),
     "Q2 2015 print (first-half results, 29 July)", "2015 half year results will be presented on July 29, 2015"),
    ("Q2 2015", H115, "first-half results", "H1 2015", [A115], 11.7, 0.1, 6852, None, ("2015 Q2 revenues were €6,852 million, up +0.1% organically and +11.7% on a reported basis",),
     "Q3 2015 print (third-quarter revenue, 29 October)", "Third quarter 2015 revenues will be released on October 29, 2015"),
    ("Q3 2015", S315, "third-quarter revenue", "H1 2015", [], 4.9, -1.6, 6594, None, ("Group 6,594 -1.6% +4.9%",),
     "Q4 2015 print (annual results, 17 February)", "2015 annual results will be presented on 17 February, 2016"),
    ("Q4 2015", E15, "annual results", "FY 2015", [A15], 3.5, -0.6, 7198, None, ("2015 Q4 revenues were €7,198 million, down -0.6% organically and up +3.5% on a reported basis",),
     "Q1 2016 print (first-quarter revenue, 21 April)", "Q1 2016 Revenues will be presented on 21 April, 2016"),
    ("Q1 2016", S116, "first-quarter revenue", "FY 2015", [], -3.7, 0.1, 5773, None, ("Group 5,773 +0.1% -3.7%",),
     "Q2 2016 print (first-half results, 28 July)", "2016 half year results will be presented on 28 July, 2016"),
    ("Q2 2016", H116, "first-half results", "H1 2016", [A116], -9.4, -0.5, 6207, None, ("2016 Q2 revenues were €6,207 million, down -0.5% organically and down -9.4% on a reported basis",),
     "Q3 2016 print (third-quarter revenue, 27 October)", "Q3 2016 Revenues will be presented on October 27, 2016"),
    ("Q3 2016", S316, "third-quarter revenue", "H1 2016", [], -8.0, -1.7, 6064, None, ("Group 6,064 -1.7% -8.0%",),
     "Q4 2016 print (annual results, 17 February)", "2016 Annual Results will be presented on February 17, 2017"),
    ("Q4 2016", E16, "annual results", "FY 2016", [A16], -5.8, -1.7, 6783, None, ("2016 Q4 revenues were €6,783 million, down -1.7% organically and down -5.8% on a reported basis",),
     "Q1 2017 print (first-quarter revenue, 20 April)", "Q1 2017 Revenues will be presented on 20 April, 2017"),
    ("Q1 2017", S117, "first-quarter revenue", "FY 2016", [], 4.5, 3.1, 5840, 5589, ("Group 5,840 +3.1% +4.5%", "Group 5,589 5,840 +3.1% -0.6% +2.0% +4.5%"),
     "Q2 2017 print (first-half results, 27 July)", "2017 Half Year Results will be presented on July 27, 2017"),
    ("Q2 2017", H117, "first-half results", "H1 2017", [A117], 2.9, 2.2, 6333, 11742 - 5589, ("2017 Q2 revenues were €6,333 million, up +2.2% organically and +2.9% on a reported basis",),
     "Q3 2017 print (third-quarter revenue, 26 October)", "Q3 2017 Revenues & Investor Digital Day will be presented on October 26, 2017"),
    ("Q3 2017", S317, "third-quarter revenue", "H1 2017", [], -1.9, 2.7, 5904, 6015, ("Group 5,904 +2.7% -1.9%", "Group 6,015 5,904 +2.7% -1.0% -3.6% -1.9%"),
     "Q4 2017 print (annual results, 15 February)", "2017 Full Year Results will be presented on February 15, 2018")]
prior, NEWP = P.prior, []
for quarter, f, what, per, also, rep, org, s, s0, says, nextp, nq in WHAT:
    for x in says + (nq,):
        quote(f, x)
    s = float(s)
    extra = {}
    if s0 is None:
        s0 = prior[f"{quarter[:3]}{int(quarter[3:]) - 1}"]
    elif s0 is IMPLIED:
        s0, extra = float(round(s / (1 + rep / 100))), {"rev_prior_basis": IMPLIED}
    prior[quarter] = s
    s0 = float(s0)
    assert abs(rep - (s / s0 - 1) * 100) < 0.11, (quarter, rep, s, s0)
    r, day = R[per], PUB(f)
    m = [r["ebita"][i] / r["sales"][i] * 100 for i in (0, 1)]
    p = {"quarter": quarter, "fy": int(quarter[3:]), "q": int(quarter[1]), "published": day, "source": SID[f], "also": [SID[x] for x in also],
         "release": f"{P.MON[int(day[5:7]) - 1]} {int(day[8:])}, {what}", "release_time": SRC[SID[f]]["filed"], "raw": {"rev_m": s, "rev_prior_m": s0, **extra, "results": r},
         "sales_b": round(s / 1000, 4), "sales_pct": rep, "org_pct": org,
         "fwd_note": f"organic sales {org:+.1f}% in the quarter as stated (comparable structure and exchange rates); {rep:+.1f}% as reported", "period": per,
         "results_new": "results" in what, "ebita_margin": round(m[0], 2), "ebita_margin_bp": round((m[0] - m[1]) * 100, 1), "eps": r["eps"][0], "eps_prior": r["eps"][1],
         "eps_pct": pct(*r["eps"]), "cf_m": r["cf"][0], "cf_prior_m": r["cf"][1], "cf_pct": pct(*r["cf"]), "next_print": nextp}
    if what == "annual results":
        fy = p["fy"]
        how = {2013: "FY13 from the accounts published with the annual results release (€3.40 diluted)", 2014: "FY14 from the accounts published with the annual results release (€3.37 diluted)",
               2015: "FY15 is the company's own adjusted EPS (€3.73 a basic share, against €2.46 diluted as reported): without restructuring and Invensys integration costs, results of business "
                     "sales and the write-down of Pelco",
               2016: "FY16 is the company's own adjusted EPS (€3.77 a basic share, against €3.09 diluted as reported): without restructuring costs, results of business sales and a write-down of "
                     "deferred tax assets"}[fy]
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": Y[fy]["dil"][0], "revenue_eur_b": round(Y[fy]["sales"][0] / 1000, 4), "shares_m": round(SHD[fy], 3),
                          **P.actuals(fy), "normalization_note": how}
    NEWP.append(p)
assert abs(sum(p["raw"]["rev_prior_m"] for p in NEWP if p["quarter"] in ("Q3 2014", "Q4 2014")) - 12057) <= 6       # the second half of 2013 as the Q3 2014 release restates it
grab(S314, r"Revenues \| 5,270 \| 1,931 \| 3,100 \| 1,756 \| #")

# ══════════════════════════════════════════════════════════════════
# 5. Objectives. The margin is guided on adjusted EBITA in points against the year before, before currency effects: the step is taken on that basis
# ══════════════════════════════════════════════════════════════════
NEWG = P.NEWG
del NEWG[:]
guide = P.guide
quote(E13, "The 2013 proforma adjusted EBITA margin including the last 12 months of Invensys")
B14 = (14.0, "2013 pro forma adjusted EBITA margin with twelve months of Invensys, before the currency impact of 2014", SID[E13])
B14b = (13.9, "2013 pro forma adjusted EBITA margin with twelve months of Invensys, as the first-half 2014 release restates it, before the currency impact of 2014", SID[H114])
adjm = {y: grab(f, r"Adjusted EBITA \| # \| #")[1] for y, f in ((2014, E14), (2015, E15), (2016, E16))}
assert adjm == {2014: 3463, 2015: 3641, 2016: 3480}, adjm
B15 = (round(3463 / 24939 * 100, 2), "FY14 adjusted EBITA (before restructuring costs and other operating items) €3,463M / sales €24,939M", SID[E14])
B16 = (round(3641 / 26640 * 100, 2), "FY15 adjusted EBITA (before restructuring costs and other operating items) €3,641M / sales €26,640M, before the currency impact of 2016", SID[E15])
B17 = (round(3480 / 24693 * 100, 2), "FY16 adjusted EBITA (before restructuring costs and other operating items) €3,480M / sales €24,693M, on an organic basis", SID[E16])
assert (B15[0], B16[0], B17[0]) == (13.89, 13.67, 14.09), (B15, B16, B17)
up = lambda b, lo, hi: [round(b[0] + lo, 2), round(b[0] + hi, 2)]
guide(2014, E13, "annual results release 2013", "low single-digit organic growth in revenue […] 0.4 pt to 0.8 pt improvement of the adjusted EBITA margin vs. the 2013 proforma level excluding the currency "
      "impact. The negative currency impact is currently estimated at ~0.4 pt", margin=up(B14, 0.4, 0.8), base=B14)
guide(2014, S114, "first-quarter 2014 revenue release", "low single-digit organic growth in revenue […] 0.4 pt to 0.8 pt improvement of the adjusted EBITA margin vs. the 2013 proforma level excluding the "
      "currency impact. The negative currency impact is currently estimated at ~0.4 pt", margin=up(B14, 0.4, 0.8), base=B14)
guide(2014, H114, "first-half 2014 results release", "low single-digit organic growth in revenue […] 0.4 pt to 0.8 pt improvement of the adjusted EBITA margin vs. the 2013 pro-forma level of 13.9%, "
      "excluding the currency impact. The negative currency impact is currently estimated at approximately 0.4 pt", margin=up(B14b, 0.4, 0.8), base=B14b)
guide(2014, S314, "third-quarter 2014 revenue release", "we maintain our full year 2014 targets […] 13.9%, excluding the currency impact. The negative currency impact is currently estimated at approximately 0.4 pt",
      margin=up(B14b, 0.4, 0.8), base=B14b)
guide(2015, E14, "annual results release 2014", "Low single-digit organic growth in revenues […] Adjusted EBITA margin at 14-14.5% assuming no negative FX impact on margin", margin=[14.0, 14.5], base=B15)
guide(2015, S115, "first-quarter 2015 revenue release", "Low single-digit organic growth in revenues […] Adjusted EBITA margin at 14-14.5% assuming no negative FX impact on margin", margin=[14.0, 14.5], base=B15)
guide(2015, H115, "first-half 2015 results release", "Around flat organic growth in revenues. […] A significant growth in adjusted EBITA at current FX rates, and a stable to moderate decline in adjusted "
      "EBITA margin versus 2014.")
guide(2015, S315, "third-quarter 2015 revenue release", "Slightly negative organic growth in revenues. […] A moderate decline in adjusted EBITA margin versus 2014")
for g in NEWG[-2:]:                                # words that contradict the range before them: it no longer stands
    g["margin_replaced"] = True
guide(2016, E15, "annual results release 2015", "Organic revenue growth to be flat to down low single-digit, impacted by the Group’s higher selectivity on project activities. […] +20bps to +60bps improvement on "
      "adjusted EBITA margin before FX. The negative FX impact on margin is estimated at -40bps to -50bps at current rates.", margin=up(B16, 0.2, 0.6), base=B16)
guide(2016, S116, "first-quarter 2016 revenue release", "Organic revenue growth to be flat to down low single-digit, impacted by the Group’s higher selectivity on project activities. […] +20bps to +60bps "
      "improvement on adjusted EBITA margin before FX. The negative FX impact on margin is estimated at -40bps to -50bps at current rates.", margin=up(B16, 0.2, 0.6), base=B16)
guide(2016, H116, "first-half 2016 results release", "Revenues: About flat underlying organic growth before project selectivity impact […] +60bps to +90bps improvement on adjusted EBITA margin before FX. The "
      "negative FX impact on margin is estimated at -50bps to -60bps at current rates.", margin=up(B16, 0.6, 0.9), base=B16)
guide(2016, S316, "third-quarter 2016 revenue release", "Revenues: About flat underlying organic growth before project selectivity impact […] +60bps to +90bps improvement on adjusted EBITA margin before FX. "
      "The negative FX impact on margin is estimated at -50bps to -60bps at current rates.", margin=up(B16, 0.6, 0.9), base=B16)
guide(2017, E16, "annual results release 2016", "Organic revenue growth between +1% and +3% for the Group outside Infrastructure. […] +20bps to +50bps organic improvement on adjusted EBITA margin.",
      margin=up(B17, 0.2, 0.5), base=B17)
guide(2017, S117, "first-quarter 2017 revenue release", "Organic revenue growth between +1% and +3% for the Group outside Infrastructure. […] +20bps to +50bps organic improvement on adjusted EBITA margin.",
      margin=up(B17, 0.2, 0.5), base=B17)
guide(2017, H117, "first-half 2017 results release", "The Group targets for 2017, organic revenue growth between +3% and +4% for the Group outside Infrastructure. […] the Group now targets the upper end of its "
      "initial +20 to +50 bps target range for the organic adjusted EBITA margin improvement.")
guide(2017, S317, "third-quarter 2017 revenue release", "The Group targets for 2017, organic revenue growth around 4% outside Infrastructure […] the Group now targets +50 to +70 bps organic adjusted EBITA "
      "margin improvement", margin=up(B17, 0.5, 0.7), base=B17)
NEWG = list(NEWG)

NEWD = [{"published": PUB(f), "source": SID[f], "annual": P.DV[y], "note": f"the dividend for {y} proposed to the shareholders"} for y, f in ((2013, E13), (2014, E14), (2015, E15), (2016, E16))]

# ══════════════════════════════════════════════════════════════════
# 6. Dated notes (display only), the company's name and the theme readings
# ══════════════════════════════════════════════════════════════════
del P.NEWN[:]
note = P.note
note("invensys", INV, "The purchase of Invensys (industrial automation) closed on 17 January 2014; 17,207,427 new shares are to be issued for it; in no figure here",
     "it has completed its acquisition of Invensys plc", "is expected to issue 17,207,427 New Schneider Electric Shares")
note("disposal", APP, "Pending: Invensys' Appliance division (£331M of revenues) is to be sold for £150M; in no figure here",
     "it has signed an agreement for the sale of the Invensys Appliance division", "The consideration for the transaction is £150 million")
note("disposal", CST, "Pending: exclusive talks to sell Custom Sensors & Technologies (about $600M of revenues in 2013) at an enterprise value of $900M, keeping about 30%; in no figure here",
     "Schneider Electric has entered into exclusive negotiations", "enterprise value of $900m (approximately €650m)")
note("invensys", S114, "Invensys is consolidated from January 2014: with Electroshield-Samara it adds most of the €546M (+10.4%) that acquisitions bring to Q1 2014; organic growth leaves it out",
     "Net acquisitions contributed €546 million or +10.4%. This includes mainly Invensys")
note("disposal", H114, "Custom Sensors & Technologies, about to be sold, is reported as discontinued and Delixi is fully consolidated: the first half of 2013 is restated for both, the year 2013 not yet",
     "2013 figures restated for Delixi full consolidation, CST reclassification in discontinued operations and other minor changes")
note("disposal", CSTD, "The sale of Custom Sensors & Technologies closed on 1 October 2014; Schneider Electric keeps about 30%", "finalized the sale of Custom Sensors & Technologies")
note("buyback", ON, "A share buyback of €1.0bn to €1.5bn is planned under the programme for 2015-2020; in no figure here", "a share buyback of €1.0 to 1.5bn")
note("aveva", AVE, "Pending: a preliminary, non-binding agreement to combine industrial software businesses with AVEVA Group plc; in no figure here",
     "it has reached a preliminary, non-binding agreement with AVEVA Group PLC")
note("disposal", JUNO, "Pending: Juno Lighting is to be sold for about $385M, with a capital loss or write-down of up to $300M (about €270M); in no figure here",
     "implying a multiple of c. 12.0x", "of up to $300m (c. €270m)")
note("disposal", JUND, "The sale of Juno Lighting closed on 11 December 2015, with a capital loss of up to $300M (about €270M) still to be booked; in no figure here",
     "finalized the sale of Juno to Acuity Brands", "The transaction will generate a capital loss of up to $300m (c. €270m)")
note("aveva", AVX, "The talks with AVEVA on combining industrial software businesses ended on 15 December 2015 without an agreement", "Schneider Electric announces today that such discussions have ended")
note("impairment", E15, "2015 net income (€1,407M) is after a write-down of about €300M on Pelco, €324M of losses on business sales and €318M of restructuring costs; the EPS used here, €3.73, is the "
     "company's adjusted figure without them (€2.46 diluted as reported)", "mainly due to a c.€300m impairment related to Pelco", "- of which losses on business disposals (1) (324)")
note("buyback", E15, "€600M of shares were bought back in 2015; the target is now about €1.5bn over 2015 and 2016", "The Group now targets a cumulative ~€1.5bn share buyback between 2015 and 2016")
note("disposal", E15, "The losses on the sales of Juno Lighting and of Telvent's transportation and services businesses (€324M) are in the 2015 results; the company's adjusted EPS leaves them out",
     "mainly due to capital losses / asset impairments from the disposals of Juno, Telvent Transportation & Global Services")
note("impairment", TAX, "A lower French tax rate will cost about €120M in the 2016 accounts, a one-off write-down of deferred tax assets without cash; in no figure here",
     "an adjustment to the P&L at the end of 2016 of c. EUR -120m", "This one-off non-cash item")
note("impairment", E16, "2016 net income (€1,750M) is after €313M of restructuring costs and a €119M write-down of deferred tax assets; the EPS used here, €3.77, is the company's adjusted figure "
     "without them (€3.09 diluted as reported)", "Tax rate: deferred tax net assets depreciation 0 119", "Restructuring costs (318) (313)")
note("buyback", E16, "€853M of shares were bought back in 2016, about €1.5bn over 2015 and 2016 together", "for a total amount of €853 million",
     "for a cumulative ~€1.5bn between 2015 and 2016")
note("disposal", DTN, "Pending: Telvent DTN ($213M of revenues) is to be sold at an enterprise value of about $900M; in no figure here", "it has signed an agreement for the sale of Telvent DTN",
     "The transaction is based on an enterprise value of c.$900 million")
note("buyback", DTN, "Once Telvent DTN is sold, about €1bn of shares is to be bought back over two years; in no figure here", "in a share buyback program of around €1bn over a two-year period")
note("solar", S117, "The solar activities pass to the equity method: the first quarter of 2016 is restated without them, the year 2016 not", "This change in governance will entail a change of consolidation to the equity method")
note("disposal", DTND, "The sale of Telvent DTN closed on 1 June 2017 for about $900M", "it has finalized the sale of Telvent DTN to TBG AG")
note("buyback", DTND, "The proceeds of Telvent DTN are to go into buying back about €1bn of shares over 24 months; in no figure here", "in a share buyback program of around €1bn over the next 24 months")
note("asco", ASCO, "Pending: the purchase of ASCO Power Technologies (automatic transfer switches, $468M of revenues) for $1,250M in cash; in no figure here",
     "it has signed an agreement to acquire Asco Power Technologies", "for a consideration of $1,250m (c.€1,072m) in an all cash transaction")
note("aveva", AVN, "Pending: agreed terms to combine the industrial software business with AVEVA Group plc; in no figure here", "have reached agreement on the terms and conditions of a combination")
note("asco", ASCD, "The purchase of ASCO Power Technologies closed on 31 October 2017; in no figure here", "it has finalized the acquisition of Asco Power Technologies")
NEWN = list(P.NEWN)

quote(A114, "This transformation was effective from June 18, 2014. The company name is")
quote(A114, "Schneider Electric SE from now on.")
NAME = {"published": PUB(A114), "source": SID[A114], "name": "Schneider Electric SE", "note": "a European company since 18 June 2014 (half-year financial report to 30 June 2014, the first document read that says so)"}

READS = []


def read(theme, f, text, searched, *says):
    for s in says:
        quote(f, s)
    READS.append({"theme": theme, "published": PUB(f), "source": SID[f], "applies": False, "text": text, "searched": searched})


SHOP = ("ECOMMERCE to physical shops and consumer distribution; the document de référence {y} says that the company's e-Shop tool feeds product data to its distributors' own online shops{more}, and names "
        "electronic commerce among no risk factor")
for y, f, cloud, csay, more, msay in (
        (2013, R13, "the document de référence 2013 names the cloud as a growth driver of its data-centre power business that calls for new offers ('La migration vers le Cloud'; translation: the migration to the "
                    "Cloud), not among its risk factors", ("La migration vers le Cloud, la collocation et la croissance des",), "", ()),
        (2014, R14, "the document de référence 2014 names the cloud as a growth driver of large data centres that calls for new offers ('La migration vers le Cloud'; translation: the migration to the Cloud), not among "
                    "its risk factors", ("La migration vers le Cloud et la croissance des centres de données",), " and that a board committee looked at the impact of e-commerce",
         ("sur les services au client et à l'impact du e-commerce",)),
        (2015, R15, "the document de référence 2015 says that companies run their computing on their own sites, at hosts and in the cloud, and that large data centres are being built, not among its risk factors",
         ("hébergement et sur le cloud.",), " and that electronic commerce weighs on commercial building in China", ("nouveaux modes de consommation (le commerce électronique a",)),
        (2016, R16, "the document de référence 2016 names the building of cloud platforms as a key growth driver for large data centres, and in its risk factors the cloud among the technologies that change its "
                    "markets and open them to new competitors, not as a substitute for its electrical equipment", ("En particulier, la construction agressive de plateformes de Cloud", "accélérateurs de mobilité, le cloud,"),
         " and that electronic commerce weighs on commercial building in China", ("rapide du commerce électronique.",))):
    read("CLOUD", f, cloud, "cloud, informatique en nuage", *csay)
    read("ECOMMERCE", f, SHOP.format(y=y, more=more), "e-commerce, commerce électronique, commerce en ligne, Amazon", "L’outil e-Shop permet ainsi d’adosser au site de", *msay)
for y, f, en, says in (
        (2014, R14, "the document de référence 2014 counts renewable energy and networks among the markets the company equips", ("de recharge des véhicules électriques et énergies renouvelables.",)),
        (2015, R15, "the document de référence 2015 counts renewable energy among the markets the company equips, with oil and gas as one customer group", ("services d’efﬁcacité énergétique et d’énergies renouvelables.",)),
        (2016, R16, "the document de référence 2016 calls the energy transition a source of investment the company expects to gain from, with oil and gas as one customer group",
         ("que sont la transition énergétique et l’industrie du futur",))):
    read("STREAMING", f, "STREAMING to television networks and pay-TV, which the company does not run", "streaming, télévision payante")
    assert not any(w in P.text(f).lower() for w in ("streaming", "télévision payante")), y
    read("ENERGY_TRANSITION", f, "ENERGY_TRANSITION to oil, gas and coal reserves and refining; " + en, "transition énergétique, énergies renouvelables, pétrole, charbon", *says)
READS.sort(key=lambda t: t["published"])

# ══════════════════════════════════════════════════════════════════
# 7. The closes as traded against the prices the company prints (Euronext Paris)
# ══════════════════════════════════════════════════════════════════
PB = {}
for y, f, b in ((2013, R13, "z"), (2014, R14, "l"), (2015, R15, "•"), (2016, R16, "E")):
    hi, lo, cl = (P.fr(f, rx + r" \| # \| #")[0] for rx in (b + " plus haut", b + " plus bas", r"Dernier cours de l’année \(en euros\)"))
    dd = [d for d in P.DAYS if d[:4] == str(y)]
    have = [max(P.PX[d][0] for d in dd), min(P.PX[d][1] for d in dd), P.PX[dd[-1]][2]]
    if dd[-1][5:] != "12-31":                      # Yahoo lacks that year's short session of 31 December
        cl = None
    PB[str(y)] = {"source": SID[f], "high_low_close": [hi, lo, cl]}
    assert all(b is None or abs(a - b) < 0.0151 for a, b in zip(have, [hi, lo, cl])), (y, have, hi, lo, cl)

NEW = {k: v for k, v in SRC.items() if k not in OLD_IDS}
F["_doc"] = BASE["_doc"].replace("2008-2013, generated by retro/generators/su/gen_su.py and gen_su_2010.py", "2008-2017, generated by retro/generators/su/gen_su.py, gen_su_2010.py and gen_su_2014.py")
assert F["_doc"] != BASE["_doc"] and not set(NEW) & set(BASE["sources"])
F["sources"].update(NEW)
F["history_vintages"] += NEWV
F["prints"] += NEWP
F["guides"] += NEWG
F["dividends"] += NEWD
F["notes"] += sorted(NEWN, key=lambda n: n["published"])
F["company_names"] = [NAME]
F["theme_reads"] += READS
F["price_basis"]["years"].update(PB)
# every earlier fact unchanged
assert BASE["company_names"] == []
for k, v in BASE.items():
    if isinstance(v, list):
        assert F[k][:len(v)] == v, k
    elif k not in ("_doc", "sources", "price_basis"):
        assert F[k] == v, k
assert all(F["sources"][k] == v for k, v in BASE["sources"].items()) and all(F["price_basis"]["years"][k] == v for k, v in BASE["price_basis"]["years"].items())
for k in ("history_vintages", "prints", "guides", "dividends", "notes", "theme_reads", "company_names"):
    days = [x["published"] for x in F[k]]
    assert (days == sorted(days) or k == "notes") and "2013-12-31" < min(x["published"] for x in F[k][len(BASE[k]):]) and max(days) < "2018-01-01", k

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in P.CHECKLIST.values())
if CHECK:
    same = open(OUT, encoding="utf-8").read() == out
    print("identical" if same else "DIFFERS", n, "strings")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_su_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(P.CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", n, "strings")
