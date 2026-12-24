#!/usr/bin/env python3
"""
Extend retro/facts/SU.json (Schneider Electric SE, Euronext Paris: SU) to 2018-2021 from the documents' converted text.

    python3 retro/generators/su/fetch_su.py DIR
    python3 -I retro/generators/su/gen_su_2018.py DIR [--check]

The base is the 2008-2017 sheet, which gen_su_2014.py regenerates into DIR; every fact of it stays as it is (asserted) and this file appends, with
that file's readers and rules. Every figure is read from its own labelled row, every rate is computed, every quoted sentence is asserted in its own
document, and DIR/checklist_su_2018.json is written for verbatim.py. A document without an hour counts from the next Paris trading day.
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
if "--out" in sys.argv:                            # for the next range's generator
    OUT = sys.argv[sys.argv.index("--out") + 1]
_BASE = os.path.join(D, "SU_2008_2017.json")
_argv, sys.argv = sys.argv, [os.path.join(HERE, "gen_su_2014.py"), D, "--out", _BASE]
_spec = importlib.util.spec_from_file_location("gen_su_2014", sys.argv[0])
Q = importlib.util.module_from_spec(_spec)         # its source(), and through Q.P the readers and tables of gen_su_2010.py, which this file extends
_spec.loader.exec_module(Q)
sys.argv = _argv
P = Q.P
with open(_BASE, encoding="utf-8") as _fh:
    BASE = json.load(_fh)
F = copy.deepcopy(BASE)
quote, grab, pct, nxt, SRC, SID, T, source = P.quote, P.grab, P.pct, P.nxt, P.SRC, P.SID, P.T, Q.source
P.CHECKLIST.clear()
OLD_IDS = set(SRC)
P.URLS.update(P.PAGES)                            # the release of March 2020 is a page of the newsroom

# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
LATER, SAME, ACC = P.LATER, P.SAME, P.ACC
IGE = source("FCECO045711_20180125", T("release on its offer for IGE+XAO"), "control of IGE+XAO", "2018-01-25", LATER("2018-01-25"))
E17 = source("se_fy2017", T("2017 annual results release"), "2017 results, adjusted EPS, Q4 2017 revenue, dividend, 2018 objectives", "2018-02-15", LATER("2018-02-15"), "co")
A17 = source("se_a2017", T("consolidated accounts 2017"), "2017 income statement, shares", "2018-02-15", ACC("2018-02-15"), "co")
AVD = source("FCECO046056_20180301", T("release on the completed combination of its industrial software with AVEVA"), "combination closed", "2018-03-01", LATER("2018-03-01"))
R17 = source("rd2017", T("rapport annuel 2017, document de référence"), "accounts of 2016-2017, dividend, share prices", nxt("2018-03-19"),
             "filed with the AMF 2018-03-16, announced 2018-03-19, no hour given, so used from the next trading day", "bnains")
S118 = source("se_q12018", T("first-quarter 2018 revenue release"), "Q1 2018 revenue, 2018 objectives", "2018-04-19", LATER("2018-04-19"), "co")
LT = source("FCECO046835_20180501", T("release on its agreement to buy Larsen & Toubro's electrical and automation business"), "agreement to buy", "2018-05-01", LATER("2018-05-01"))
H118 = source("se_h12018", T("first-half 2018 results release"), "H1 2018 results, Q2 2018 revenue, 2018 objectives", "2018-07-26", LATER("2018-07-26"), "co")
A118 = source("se_ah2018", T("half-year financial report to 30 June 2018"), "H1 2018 accounts", "2018-07-26", ACC("2018-07-26"), "co")
S318 = source("se_q32018fr", T("third-quarter 2018 revenue presentation"), "Q3 2018 revenue, 2018 objectives", "2018-10-25",
              "presentation of 2018-10-25, no hour given, so used from the next trading day", "co")
E18 = source("FCECO049825_20190214", T("2018 annual results release"), "2018 results, adjusted EPS, Q4 2018 revenue, dividend, 2019 objectives", "2019-02-14", LATER("2019-02-14"))
A18 = source("FCECO049827_20190214", T("consolidated accounts 2018"), "2018 income statement, shares", "2019-02-14", ACC("2019-02-14"))
R18 = source("rd2018", T("rapport annuel 2018, document de référence"), "accounts of 2017-2018, dividend, share prices", nxt("2019-03-18"),
             "filed with the AMF 2019-03-15, announced 2019-03-18, no hour given, so used from the next trading day", "bnains")
PELN = source("FCECO050303_20190325", T("release on the planned sale of Pelco"), "exclusive talks, expected loss", "2019-03-25", LATER("2019-03-25"))
S119 = source("FCECO050660_20190418", T("first-quarter 2019 revenue release"), "Q1 2019 revenue, 2019 objectives", "2019-04-18", SAME("2019-04-18", "10:00"))
PEL = source("FCECO051210_20190527", T("release on the completed sale of Pelco"), "sale closed", "2019-05-27", LATER("2019-05-27"))
LTA = source("FCECO051353_20190607", T("release on the Indian competition authority's approval of the Larsen & Toubro purchase"), "approval", "2019-06-07", SAME("2019-06-07", "12:00"))
H119 = source("se_h12019", T("first-half 2019 results release"), "H1 2019 results, Q2 2019 revenue, 2019 objectives", "2019-07-25", LATER("2019-07-25"), "co")
A119 = source("se_ah2019", T("half-year financial report to 30 June 2019"), "H1 2019 accounts", "2019-07-25", ACC("2019-07-25"), "co")
S319 = source("se_q32019", T("third-quarter 2019 revenue release"), "Q3 2019 revenue, 2019 objectives", "2019-10-24", LATER("2019-10-24"), "co")
CONV = source("FCECO053236_20191205", T("release on the planned sale of Converse Energy Projects"), "agreement to sell", "2019-12-05", LATER("2019-12-05"))
RIB = source("FCECO053849_20200213", T("release on its planned offer for RIB Software"), "offer announced", "2020-02-13", LATER("2020-02-13"))
E19 = source("se_fy2019", T("2019 annual results release"), "2019 results, adjusted EPS, Q4 2019 revenue, dividend, 2020 objectives", "2020-02-20", LATER("2020-02-20"), "co")
A19 = source("se_a2019", T("consolidated accounts 2019"), "2019 income statement, shares", "2020-02-20", ACC("2020-02-20"), "co")
R19 = source("rd2019", T("document d'enregistrement universel 2019"), "accounts of 2018-2019, dividend, share prices", nxt("2020-03-17"),
             "filed with the AMF 2020-03-17, no hour given, so used from the next trading day", "bnains")
SUSP = source("se_20200323", T("release on Covid-19"), "2020 objectives suspended", "2020-03-23", LATER("2020-03-23"), "co")
S120 = source("se_q12020", T("first-quarter 2020 revenue release"), "Q1 2020 revenue, objectives still suspended", "2020-04-23", LATER("2020-04-23"), "co")
RIBD = source("FCECO055779_20200710", T("release on its completed offer for RIB Software"), "offer completed", "2020-07-10", SAME("2020-07-10", "14:00"))
H120 = source("se_h12020", T("first-half 2020 results release"), "H1 2020 results, Q2 2020 revenue, 2020 objectives", "2020-07-29", LATER("2020-07-29"), "co")
A120 = source("se_ah2020", T("half-year financial report to 30 June 2020"), "H1 2020 accounts", "2020-07-29", ACC("2020-07-29"), "co")
PRO = source("FCECO056056_20200804", T("release on the completed purchase of ProLeiT"), "purchase closed", "2020-08-04", LATER("2020-08-04"))
OSI = source("FCECO056176_20200825", T("release on AVEVA's proposed purchase of OSIsoft"), "purchase proposed", "2020-08-25", LATER("2020-08-25"))
LTD = source("FCECO056200_20200831", T("release on the completed purchase of Larsen & Toubro's electrical and automation business"), "purchase closed", "2020-08-31", LATER("2020-08-31"))
S320 = source("se_q32020", T("third-quarter 2020 revenue release"), "Q3 2020 revenue, 2020 objectives", "2020-10-22", LATER("2020-10-22"), "co")
ETAP = source("FCECO057017_20201116", T("release on ETAP and Planon"), "agreements signed", "2020-11-16", LATER("2020-11-16"))
OCE = source("FCECO057035_20201117", T("release on its convertible bonds"), "bonds placed", "2020-11-17", LATER("2020-11-17"))
E20 = source("se_fy2020", T("2020 annual results release"), "2020 results, adjusted EPS, Q4 2020 revenue, dividend, 2021 objectives", "2021-02-11", LATER("2021-02-11"), "co")
A20 = source("se_a2020", T("consolidated accounts 2020"), "2020 income statement, shares", "2021-02-11", ACC("2021-02-11"), "co")
UPL = source("FCECO057976_20210303", T("release on its investment in Uplight"), "agreement signed", "2021-03-03", LATER("2021-03-03"))
OSD = source("FCECO058199_20210319", T("release on AVEVA's completed purchase of OSIsoft"), "purchase closed", "2021-03-19", SAME("2021-03-19", "09:00"))
R20 = source("rd2020", T("document d'enregistrement universel 2020"), "accounts of 2019-2020, dividend, share prices", nxt("2021-03-23"),
             "filed with the AMF and announced 2021-03-23, no hour given, so used from the next trading day", "bnains")
S121 = source("se_q12021", T("first-quarter 2021 revenue release"), "Q1 2021 revenue, 2021 objectives", "2021-04-27", LATER("2021-04-27"), "co")
ETAD = source("FCECO059410_20210628", T("release on the completed purchase of ETAP"), "purchase closed", "2021-06-28", LATER("2021-06-28"))
H121 = source("FCECO059855_20210730", T("first-half 2021 results release"), "H1 2021 results, Q2 2021 revenue, 2021 objectives", "2021-07-30", SAME("2021-07-30", "09:00"))
A121 = source("se_ah2021", T("half-year financial report to 30 June 2021"), "H1 2021 accounts", "2021-07-30",
              "published with the release of 2021-07-30, public by that day's Paris close", "co")
S321 = source("se_q32021", T("third-quarter 2021 revenue release"), "Q3 2021 revenue, 2021 objectives", "2021-10-27", LATER("2021-10-27"), "co")
PUB = P.PUB
# each document names its own day
for f, s in ((IGE, "January 25th, 2018"), (E17, "February 15, 2018"), (AVD, "1 March 2018"), ("FCECO046267_20180319", "19 mars 2018 - Schneider Electric SE annonce que son Document de"),
             ("FCECO046267_20180319", "(AMF) le 16 mars 2018"), (R17, "l’Autorité des marchés financiers, le 16 mars"), (S118, "April 19, 2018"), (LT, "May 1, 2018"), (H118, "July 26, 2018 - Schneider Electric announced today"),
             (S318, "25 octobre 2018"), (E18, "February 14, 2019"), (R18, "le 15 mars 2019"), ("FCECO050236_20190318", "March 18, 2019 - Schneider Electric SE filed its 2018 Registration Document"),
             (PELN, "March 25, 2019"), (S119, "April 18, 2019"), (PEL, "27 May 2019"), (LTA, "7 June 2019"), (H119, "July 25, 2019 - Schneider Electric announced today"), (S319, "October 24, 2019"),
             (CONV, "December 5, 2019"), (RIB, "February 13, 2020"), (E19, "February 20, 2020"), (R19, "a été déposé le 17 mars"), (SUSP, "Rueil-Malmaison, France 23/03/2020"), (S120, "April 23, 2020"), (RIBD, "July 10, 2020"),
             (H120, "July 29, 2020"), (PRO, "August 4, 2020"), (OSI, "August 25, 2020"), (LTD, "August 31, 2020"), (S320, "October 22, 2020"), (ETAP, "November 16, 2020"), (OCE, "17 November 2020"),
             (E20, "February 11, 2021"), (UPL, "March 3, 2021"), (OSD, "March 19, 2021"), (R20, "le 23 mars 2021 auprès de l’AMF"), ("FCECO058240_20210323", "March 23, 2021 - Schneider Electric SE is pleased"),
             (S121, "April 27, 2021 - Schneider Electric announced today"), (ETAD, "June 28, 2021"), (H121, "July 30, 2021 - Schneider Electric announced today"), (S321, "October 27, 2021 - Schneider Electric announced today")):
    quote(f, s)

# ══════════════════════════════════════════════════════════════════
# 2. The annual accounts. EPS is the company's adjusted EPS, as in the reports since the one for 2015
# ══════════════════════════════════════════════════════════════════
Y, row, SHD = P.Y, P.row, P.SHD
NP = r"Profit attributable to owners of the parent \| # \| #"
OP, FIN = r"Operating income \| # \| #", r"Net financial income/\(loss\) \| # \| #"
CF, FCF = r"Operating cash flow \| # \| #", r"Free cash flow \| # \| #"
up2 = lambda f, rx, nth=0: row(f, rx, nth)[::-1]   # the releases print the year before first
for y, e, a, tx, adj in ((2017, E17, A17, r"Income tax expense \| 10 \| # \| #", r"Adjusted EPS \(€\) \| (?=3\.80)# \| #"), (2018, E18, A18, r"Income tax expense \| 8 \| # \| #", r"Adjusted EPS \(€\) \| (?=4\.26)# \| #"),
                         (2019, E19, A19, r"Income tax expense \| 8 \| # \| #", r"Adjusted EPS \(€\) \| (?=4\.64)# \| #"), (2020, E20, A20, r"Income tax expense \| 8 \| # \| #", r"Adjusted EPS \(€\) \| (?=5\.32)# \| #")):
    Y[y] = dict(sales=row(a, r"Revenue \| 3 \| # \| #"), ebita=row(a, r"EBITA ?\*\*\*? \| # \| #"), op=[], fin=row(a, FIN), tax=row(a, tx),
                basic=up2(e, adj), dil=up2(e, adj), cf=up2(e, CF), ni=up2(e, r"Net [Ii]ncome \(Group share\) \| # \| #"), fcf=up2(e, FCF))
Y[2017]["op"], Y[2018]["op"], Y[2019]["op"], Y[2020]["op"] = row(A17, OP), row(A18, r"income \| (?=3,396)# \| #"), row(A19, OP), row(A20, OP)
assert Y[2017] == dict(sales=[24743, 24459], ebita=[3350, 3126], op=[3210, 2975], fin=[-367, -462], tax=[-600, -719], basic=[4.26, 3.80], dil=[4.26, 3.80], cf=[3020, 2956],
                       ni=[2150, 1750], fcf=[2253, 2216]), Y[2017]
assert Y[2018] == dict(sales=[25720, 24743], ebita=[3573, 3350], op=[3396, 3210], fin=[-310, -367], tax=[-693, -600], basic=[4.62, 4.26], dil=[4.62, 4.26], cf=[3405, 3020],
                       ni=[2334, 2150], fcf=[2102, 2253]), Y[2018]
assert Y[2019] == dict(sales=[27158, 25720], ebita=[3572, 3573], op=[3399, 3396], fin=[-261, -310], tax=[-690, -693], basic=[5.32, 4.64], dil=[5.32, 4.64], cf=[4012, 3405],
                       ni=[2413, 2334], fcf=[3476, 2102]), Y[2019]
assert Y[2020] == dict(sales=[25159, 27158], ebita=[3295, 3572], op=[3088, 3399], fin=[-278, -261], tax=[-638, -690], basic=[4.72, 5.32], dil=[4.72, 5.32], cf=[3651, 4012],
                       ni=[2126, 2413], fcf=[3673, 3476]), Y[2020]
AWN = r"(?:Average weighted number of shares|AVERAGE WEIGHTED NUMBER OF SHARES) \| # \| # \| # \| #"
_n = {y: grab(f, AWN) for y, f in ((2017, A17), (2018, A18), (2019, A19), (2020, A20))}
SHD.update({y: x[1] / 1000 for y, x in _n.items()})
assert [SHD[y] for y in range(2017, 2021)] == [564.371, 560.587, 557.516, 557.586], SHD
REPD = {2017: 3.81, 2018: 4.16, 2019: 4.33, 2020: 3.81}      # diluted as reported
for y, f in ((2017, A17), (2018, A18), (2019, A19), (2020, A20)):
    assert abs(Y[y]["ni"][0] / SHD[y] - REPD[y]) < 0.007, y
    quote(f, f"{REPD[y]:.2f}")
# the company's adjusted net income over the basic count
for y, adjn in ((2017, grab(E17, r"Adjusted Net income \| # \| #")[1]), (2018, grab(E18, r"Adjusted Net Income \| # \| #")[1]),
                (2019, grab(E19, r"Adjusted Net Income \(Group share\) \| # \| #")[1]), (2020, grab(E20, r"Adjusted Net Income \(Group share\) \| # \| #")[1])):
    assert abs(adjn / (_n[y][0] / 1000) - Y[y]["basic"][0]) < 0.0055, (y, adjn)
for s in ("In 2019, the Group has changed its definition of Adjusted Net Income", "The Adjusted EPS for 2018 improves by €0.02"):
    quote(E19, s)
for f, s in ((E17, "Restructuring charges post-tax"), (E18, "Restructuring charges post-tax"), (E18, "Impact of Tax Reforms (12) 25")):
    quote(f, s)

REG = (("Western Europe", "Western Europe"), ("Asia-Pacific", "Asia-Pacific"), ("North America", "North America"), ("Rest of the World", "Rest of the world"))
REG2 = {"Asia-Pacific": "Asia Pacific"}
for y, f in ((2017, E17), (2018, E18), (2019, E19), (2020, E20)):
    g = []
    for r, en in REG:
        r = REG2.get(r, r) if y >= 2019 else r
        want = {("2017", "Western Europe"): 6731, ("2017", "Asia-Pacific"): 6866, ("2017", "North America"): 6794, ("2017", "Rest of the world"): 4352,
                ("2018", "Western Europe"): 6991, ("2018", "Asia-Pacific"): 7338, ("2018", "North America"): 7183, ("2018", "Rest of the world"): 4208,
                ("2019", "Western Europe"): 7132, ("2019", "Asia-Pacific"): 7808, ("2019", "North America"): 7874, ("2019", "Rest of the world"): 4344,
                ("2020", "Western Europe"): 6636, ("2020", "Asia-Pacific"): 7509, ("2020", "North America"): 7241, ("2020", "Rest of the world"): 3773}[str(y), en]
        x = grab(f, r + rf" \| (?={want:,})# \| #")
        g.append([en, round(x[0] / 1000, 4), x[1]])
    P.G[y] = g
    assert abs(sum(x[1] for x in g) * 1000 - Y[y]["sales"][0]) <= 1.5, (y, g)
P.DEBT.update({2017: grab(E17, r"net debt at December 31, 2017 amounted to €# million"), 2018: grab(E18, r"net debt at December 31, 2018 amounted to €# million"),
               2019: grab(E19, r"net debt at 31 December 2019 amounted to €# million"), 2020: grab(E20, r"net debt at 31 December 2020 amounted to €# million")})
P.DV.update({y: grab(f, r"The proposed dividend\d* ?is €# per share") for y, f in ((2017, E17), (2018, E18), (2019, E19), (2020, E20))})
assert [P.DEBT[y] for y in range(2017, 2021)] == [4296, 5136, 3792, 3561] and [P.DV[y] for y in range(2017, 2021)] == [2.20, 2.35, 2.55, 2.60], (P.DEBT, P.DV)

# ══════════════════════════════════════════════════════════════════
# 3. The history vintages
# ══════════════════════════════════════════════════════════════════
P.cyc.update({R17: ("ses activités sur des marchés mondiaux,", "concurrentiels et cycliques"), R18: ("marchés mondiaux, concurrentiels et cycliques",),
              R19: ("Le Groupe est exposé aux fluctuations des cycles de croissance économique",), R20: ("Les marchés industriels en milieu et fin de cycle devraient",
                                                                                                    "rester en difficulté à court terme, tandis que les cycles courts")})
WHY = {2019: "the company says it 'est exposé aux fluctuations des cycles de croissance économique' (translation: is exposed to the swings of the cycles of economic growth; document d'enregistrement "
             "universel 2019, risk factors)",
       2020: "the company sees its end-markets in cycles: 'Les marchés industriels en milieu et fin de cycle devraient rester en difficulté à court terme' (translation: mid- and late-cycle industrial "
             "markets should stay in difficulty in the short term; document d'enregistrement universel 2020, outlook for 2021)"}
o16r = (Y[2017]["basic"][1], 24459, SHD[2016], E17)      # without the solar activities, as the company restates the year beside 2017
o17 = (Y[2017]["basic"][0], 24743, SHD[2017], E17)
o18 = (Y[2018]["basic"][0], 25720, SHD[2018], E18)
o18n = (Y[2019]["basic"][1], 25720, SHD[2018], E19)
o19 = (Y[2019]["basic"][0], 27158, SHD[2019], E19)
o20 = (Y[2020]["basic"][0], 25159, SHD[2020], E20)
OWN = {**Q.early, 2013: Q.o13n, 2014: Q.o14n, 2015: Q.o15, 2016: o16r, 2017: o17}
_as = lambda ys: ("€3.51, €3.73, €3.80" + "".join(f", €{x:.2f}" for x in ys[:-1]) + f" and €{ys[-1]:.2f}")
_WITHOUT = ("without restructuring, integration and large acquisition costs, results of business sales, the write-down of Pelco in 2015 and the effects of tax changes")
A17N = f"; 2014 to 2017 are the company's own adjusted EPS ({_as([4.26])} a basic share, against €3.37, €2.46, €3.09 and €3.81 diluted as reported; 2016 without the solar activities): " + _WITHOUT
A18N = f"; 2014 to 2018 are the company's own adjusted EPS ({_as([4.26, 4.62])} a basic share, against €3.37, €2.46, €3.09, €3.81 and €4.16 diluted as reported; 2016 without the solar activities): " + _WITHOUT
DEFN = "; the company changed its definition with the 2019 results, which takes 2018 from €4.62 to €4.64 and leaves 2017 and before as they were"
A19N = (f"; 2014 to 2019 are the company's own adjusted EPS ({_as([4.26, 4.64, 5.32])} a basic share, against €3.37, €2.46, €3.09, €3.81, €4.16 and €4.33 diluted as reported; 2016 without the solar "
        "activities): " + _WITHOUT + DEFN)
A20N = (f"; 2014 to 2020 are the company's own adjusted EPS ({_as([4.26, 4.64, 5.32, 4.72])} a basic share, against €3.37, €2.46, €3.09, €3.81, €4.16, €4.33 and €3.81 diluted as reported; 2016 without "
        "the solar activities): " + _WITHOUT + DEFN)


def vintage(fy, f, own, extra, note):
    y0 = fy - 9
    own = {y: x for y, x in own.items() if y >= y0}
    v = P.vintage(fy, f, own, extra, (P.REST_NEW if y0 <= 2009 else "") + Q.ADJ12 + note)
    v["company"] = "Schneider Electric SE"
    gone = {"SU5", "SU6", "SU8", "SU16"} | ({"SU24"} if y0 > 2008 else set())      # they printed the years to 2008, which are out of this vintage's ten
    v["sources"] = [s for s in v["sources"] if s not in gone]
    if fy in WHY:
        v["why"], v["dividend_note"] = WHY[fy], v["dividend_note"].replace("document de référence", "document d'enregistrement universel")
    assert "2009" not in v["normalization"] or y0 <= 2009, fy
    return v


NEWV = [vintage(2017, R17, OWN, [A17], A17N), vintage(2018, R18, {**OWN, 2018: o18}, [A18], A18N), vintage(2019, R19, {**OWN, 2018: o18n, 2019: o19}, [A19], A19N),
        vintage(2020, R20, {**OWN, 2018: o18n, 2019: o19, 2020: o20}, [A20], A20N)]
assert all(len(v["eps_normalized"]) == 10 == len(v["revenue_eur_b"]) for v in NEWV)

# ══════════════════════════════════════════════════════════════════
# 4. The prints. Half-year EPS is the company's adjusted figure from the first half-year release that prints one (July 2019), as reported before
# ══════════════════════════════════════════════════════════════════
RV, EB = r"Revenue \| 3 \| # \| #", r"EBITA ?\*\* \| # \| #"
R = {**{f"FY {y}": dict(sales=Y[y]["sales"], ebita=Y[y]["ebita"], eps=Y[y]["basic"], cf=Y[y]["cf"]) for y in range(2017, 2021)}, "H1 2017": Q.R["H1 2017"],
     "H1 2018": dict(sales=grab(A118, RV), ebita=grab(A118, EB), eps=grab(A118, r"per share \| (?=1\.83)# \| #"), cf=up2(H118, CF)),
     "H1 2019": dict(sales=grab(A119, RV), ebita=grab(A119, EB), eps=up2(H119, r"Adjusted EPS \(€\) \| (?=2\.04)# \| #"), cf=up2(H119, r"Operating cash flow ?(?:\| )?(?:12)? \| # \| #")),
     "H1 2020": dict(sales=grab(A120, RV), ebita=grab(A120, EB), eps=up2(H120, r"Adjusted EPS \(€\) \| (?=2\.42)# \| #"), cf=up2(H120, CF)),
     "H1 2021": dict(sales=grab(A121, RV), ebita=grab(A121, EB), eps=up2(H121, r"Adjusted EPS \(€\) \| (?=1\.80)# \| #"), cf=up2(H121, CF))}
WANT = {"H1 2018": ([12317, 12173], [1618, 1633], [1.83, 1.72], [1515, 1367]), "H1 2019": ([13202, 12317], [1513, 1618], [2.27, 2.04], [1791, 1515]),
        "H1 2020": ([11575, 13202], [1286, 1513], [1.80, 2.42], [1459, 1791]), "H1 2021": ([13774, 11575], [2276, 1286], [2.92, 1.80], [2136, 1459])}
for k, w in WANT.items():
    assert tuple(R[k][x] for x in ("sales", "ebita", "eps", "cf")) == w, (k, R[k])
quote(H119, "Earnings per share (Basic) 1.83 1.79 -2%")
quote(H120, "The Adjusted EPS for H1 2019 improves by")
Q416 = 24459.0 - 5589 - (11742 - 5589) - 6015      # the last quarter of 2016 without the solar activities: the restated year less the three quarters 2017 printed beside their own
assert Q416 == 6702
# (quarter, document, what, results on hand, further sources, reported and organic growth as stated, sales, year-ago quarter where not the one of the print a year before, sentences, next print)
WHAT = [
    ("Q4 2017", E17, "annual results", "FY 2017", [A17], -0.5, 4.6, 6667, Q416, ("2017 Q4 revenues were €6,667 million, up +4.6% organically and down -0.5% on a reported basis",),
     "Q1 2018 print (first-quarter revenue, 19 April)", "Q1 2018 Revenues will be presented on April 19, 2018"),
    ("Q1 2018", S118, "first-quarter revenue", "FY 2017", [], -0.7, 6.2, 5800, None, ("2018 Q1 revenues were €5,800 million, up +6.2% organically, +7.7% working day adjusted and down -0.7%",),
     "Q2 2018 print (first-half results, 26 July)", "The 2018 Half-Year Results will be presented on July 26, 2018"),
    ("Q2 2018", H118, "first-half results", "H1 2018", [A118], 2.9, 7.7, 6517, None, ("2018 Q2 revenues were €6,517 million, up +7.7% organically and up +2.9% on a reported basis",),
     "Q3 2018 print (third-quarter revenue, 25 October)", "Q3 2018 Revenues will be presented on October 25, 2018"),
    ("Q3 2018", S318, "third-quarter revenue", "H1 2018", [], 8.0, 7.2, 6377, None, ("+3,2 % 6 377", "Chiffre d’affaires publié en hausse de +8,0 %", "hausse organique du Groupe de +7,2 %"),
     "Q4 2018 print (annual results, day not given)", None),
    ("Q4 2018", E18, "annual results", "FY 2018", [A18], 5.4, 5.4, 7026, None, ("2018 Q4 revenues were €7,026 million, up +5.4% both organically and on a reported basis",),
     "Q1 2019 print (first-quarter revenue, 18 April)", "Q1 2019 Revenues will be presented on April 18, 2019"),
    ("Q1 2019", S119, "first-quarter revenue", "FY 2018", [], 8.7, 5.9, 6307, None, ("2019 Q1 revenues were €6,307 million, up +5.9% organically and up +8.7% on a reported basis",),
     "Q2 2019 print (first-half results, 25 July)", "The 2019 Half-Year Results will be presented on July 25, 2019"),
    ("Q2 2019", H119, "first-half results", "H1 2019", [A119], 5.8, 5.0, 6895, None, ("2019 Q2 revenues were €6,895 million, up +5.0% organically and up +5.8% on a reported basis",),
     "Q3 2019 print (third-quarter revenue, 24 October)", "Q3 2019 Revenues will be presented on October 24, 2019"),
    ("Q3 2019", S319, "third-quarter revenue", "H1 2019", [], 4.2, 3.1, 6646, None, ("2019 Q3 revenues were €6,646 million, up +3.1% organically and up +4.2% on a reported basis",),
     "Q4 2019 print (annual results, 20 February)", "The 2019 Full Year Results will be presented on February 20, 2020"),
    ("Q4 2019", E19, "annual results", "FY 2019", [A19], 4.0, 3.0, 7310, None, ("2019 Q4 revenues were €7,310 million, up +3.0% organically and up +4.0% on a reported basis",),
     "Q1 2020 print (first-quarter revenue, 17 April)", "Q1 2020 Revenues will be presented on April 17, 2020"),
    ("Q1 2020", S120, "first-quarter revenue", "FY 2019", [], -7.6, -6.4, 5830, None, ("Total Group 5,830 -6.4% -7.6%",),
     "Q2 2020 print (first-half results, 23 July)", "The 2020 Half-Year Results will be presented on July 23, 2020"),
    ("Q2 2020", H120, "first-half results", "H1 2020", [A120], -16.7, -14.2, 5745, None, ("2020 Q2 revenues were €5,745 million, down -14.2% organically and down -16.7% on a reported basis",),
     "Q3 2020 print (third-quarter revenue, 22 October)", "Q3 2020 Revenues will be presented on October 22, 2020"),
    ("Q3 2020", S320, "third-quarter revenue", "H1 2020", [], -2.8, 1.3, 6458, None, ("2020 Q3 revenues were €6,458 million, up +1.3% organically and down -2.8% on a reported basis",),
     "Q4 2020 print (annual results, 25 February)", "The 2020 Full Year Results will be presented on February 25, 2021"),
    ("Q4 2020", E20, "annual results", "FY 2020", [A20], -2.5, 0.8, 7126, None, ("2020 Q4 revenues were €7,126 million, up +0.8% organically and down -2.5% on a reported basis",),
     "Q1 2021 print (first-quarter revenue, 27 April)", "Q1 2021 Revenues will be presented on April 27, 2021"),
    ("Q1 2021", S121, "first-quarter revenue", "FY 2020", [], 11.9, 13.5, 6526, None, ("2021 Q1 revenues were €6,526 million, up +13.5% organic and up +11.9% on a reported basis",),
     "Q2 2021 print (first-half results, 30 July)", "The 2021 Half-Year Results will be presented on July 30, 2021"),
    ("Q2 2021", H121, "first-half results", "H1 2021", [A121], 26.2, 23.9, 7248, None, ("2021 Q2 revenues were €7,248 million, up +23.9% organic and up +26.2% on a reported basis",),
     "Q3 2021 print (third-quarter revenue, 27 October)", "Q3 2021 Revenues will be presented on October 27, 2021"),
    ("Q3 2021", S321, "third-quarter revenue", "H1 2021", [], 11.8, 8.8, 7221, None, ("2021 Q3 revenues were €7,221 million, up +8.8% organic and up +11.8% on a reported basis",),
     "Q4 2021 print (annual results, 17 February)", "The 2021 Full Year Results will be presented on February 17, 2022")]
HOW = {2017: "FY17 is the company's own adjusted EPS (€4.26 a basic share, against €3.81 diluted as reported): without restructuring and integration costs, results of business sales and effects of tax changes",
       2018: "FY18 is the company's own adjusted EPS (€4.62 a basic share, against €4.16 diluted as reported): without restructuring, integration and large acquisition costs, results of business sales and "
             "effects of tax changes",
       2019: "FY19 is the company's own adjusted EPS (€5.32 a basic share, against €4.33 diluted as reported), on the definition it changed with these results (2018 would be €4.64 on it): without "
             "restructuring costs and other operating items such as the loss on Pelco",
       2020: "FY20 is the company's own adjusted EPS (€4.72 a basic share, against €3.81 diluted as reported): without restructuring costs and other operating items"}
prior, NEWP = P.prior, []
for quarter, f, what, per, also, rep, org, s, s0, says, nextp, nq in WHAT:
    for x in says + ((nq,) if nq else ()):
        quote(f, x)
    s, s0 = float(s), float(s0 if s0 is not None else prior[f"{quarter[:3]}{int(quarter[3:]) - 1}"])
    prior[quarter] = s
    assert abs(rep - (s / s0 - 1) * 100) < 0.11, (quarter, rep, s, s0)
    r, day = R[per], PUB(f)
    m = [r["ebita"][i] / r["sales"][i] * 100 for i in (0, 1)]
    p = {"quarter": quarter, "fy": int(quarter[3:]), "q": int(quarter[1]), "published": day, "source": SID[f], "also": [SID[x] for x in also],
         "release": f"{P.MON[int(day[5:7]) - 1]} {int(day[8:])}, {what}", "release_time": SRC[SID[f]]["filed"], "raw": {"rev_m": s, "rev_prior_m": s0, "results": r},
         "sales_b": round(s / 1000, 4), "sales_pct": rep, "org_pct": org,
         "fwd_note": f"organic sales {org:+.1f}% in the quarter as stated (comparable structure and exchange rates); {rep:+.1f}% as reported", "period": per,
         "results_new": "results" in what, "ebita_margin": round(m[0], 2), "ebita_margin_bp": round((m[0] - m[1]) * 100, 1), "eps": r["eps"][0], "eps_prior": r["eps"][1],
         "eps_pct": pct(*r["eps"]), "cf_m": r["cf"][0], "cf_prior_m": r["cf"][1], "cf_pct": pct(*r["cf"]), "next_print": nextp}
    if what == "annual results":
        fy = p["fy"]
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": Y[fy]["dil"][0], "revenue_eur_b": round(Y[fy]["sales"][0] / 1000, 4), "shares_m": round(SHD[fy], 3),
                          **P.actuals(fy), "normalization_note": HOW[fy]}
    NEWP.append(p)
for y in (2018, 2019, 2020):                       # the four quarters add up to the year
    assert abs(sum(prior[f"Q{q} {y}"] for q in (1, 2, 3, 4)) - Y[y]["sales"][0]) <= 1, y
quote("se_q32018call", "have amounted to €6.377 billion. It's up plus-8% versus the third quarter of 2017")      # the call of the same day, a check on the slides only

# ══════════════════════════════════════════════════════════════════
# 5. Objectives: the margin in points against the year before on adjusted EBITA, before currency effects, as before; sales as ranges for the whole group
# ══════════════════════════════════════════════════════════════════
NEWG = P.NEWG
del NEWG[:]
guide, up = P.guide, Q.up
adjm = {y: grab(f, r"Adjusted EBITA \| # \| #")[1] for y, f in ((2017, E17), (2018, E18), (2019, E19), (2020, E20))}
assert adjm == {2017: 3651, 2018: 3874, 2019: 4238, 2020: 3926}, adjm
mb = lambda y, f: (round(adjm[y] / Y[y]["sales"][0] * 100, 2), f"FY{y % 100} adjusted EBITA (before restructuring costs and other operating items) €{adjm[y]:,.0f}M / sales €{Y[y]['sales'][0]:,.0f}M, on an organic basis", SID[f])
B18, B19, B20, B21 = mb(2017, E17), mb(2018, E18), mb(2019, E19), mb(2020, E20)
B20a = (B20[0], B20[1].replace(", on an organic basis", ", before currency effects and acquisitions"), B20[2])
assert (B18[0], B19[0], B20[0], B21[0]) == (14.76, 15.06, 15.6, 15.6), (B18, B19, B20, B21)
guide(2018, E17, "annual results release 2017", "An organic top line growth between +3% to +5% […] An organic adj. EBITA margin expansion towards the upper end of the +20bps to +50bps range", org=[3.0, 5.0],
      margin=up(B18, 0.2, 0.5), base=B18)
guide(2018, S118, "first-quarter 2018 revenue release", "An organic top line growth towards the higher half of the +3% to +5% range […] An organic adj. EBITA margin expansion towards the upper end of the "
      "+20bps to +50bps range", org=[3.0, 5.0], margin=up(B18, 0.2, 0.5), base=B18)
guide(2018, H118, "first-half 2018 results release", "Organic sales growth for 2018 to reach +5% to +6% (vs +3% to +5% initially) […] +30 to +50 bps organic improvement of the adj. EBITA margin", org=[5.0, 6.0],
      margin=up(B18, 0.3, 0.5), base=B18)
guide(2018, S318, "third-quarter 2018 revenue presentation", "Une croissance organique de son chiffre d’affaires en 2018 proche de +6 % […] Une amélioration organique de la marge d’EBITA ajusté comprise entre "
      "+30 et +50 points de base", org=[6.0, 6.0], margin=up(B18, 0.3, 0.5), base=B18)
del NEWG[-1]["english"]                            # the French slides: the English release of the day is gone from the site
NEWG[-1]["translation"] = "organic sales growth close to +6% in 2018; an organic improvement of the adjusted EBITA margin of +30 to +50 basis points"
guide(2019, E18, "annual results release 2018", "Revenue growth of +3% to +5% organic […] Adjusted EBITA margin up +20 to +50 bps organic", org=[3.0, 5.0], margin=up(B19, 0.2, 0.5), base=B19)
guide(2019, S119, "first-quarter 2019 revenue release", "Revenue growth of +3% to +5% organic […] Adjusted EBITA margin up +20 to +50 bps organic", org=[3.0, 5.0], margin=up(B19, 0.2, 0.5), base=B19)
guide(2019, H119, "first-half 2019 results release", "Organic sales growth for 2019 to reach +4% to +5% (vs +3% to +5% initially) […] Adjusted EBITA margin to improve organically in the upper half of the "
      "+20 bps to +50 bps range", org=[4.0, 5.0], margin=up(B19, 0.2, 0.5), base=B19)
guide(2019, S319, "third-quarter 2019 revenue release", "Organic sales growth for 2019 to reach +4% to +5% […] Adjusted EBITA margin to improve organically in the upper half of the +20 bps to +50 bps range",
      org=[4.0, 5.0], margin=up(B19, 0.2, 0.5), base=B19)
guide(2020, E19, "annual results release 2019", "Revenue growth of +1% to +3% organic […] Adjusted EBITA margin between 16.0% and 16.3% (excluding FX and impact of acquisitions)", org=[1.0, 3.0],
      margin=[16.0, 16.3], base=B20a)
guide(2020, SUSP, "release on Covid-19", "it is too early to determine the full impacts on Group results […] the 2020 guidance issued on February 20th , 2020 is no longer relevant and therefore suspended")
guide(2020, S120, "first-quarter 2020 revenue release", "the Group has suspended its guidance for 2020 on March 23, 2020. The Group will share updated 2020 guidance as the situation evolves")
for g in NEWG[-2:]:                                # a suspension: no objective for the year before it stands (the LOW, HON and BAS 2020 rule)
    g["withdrawn"] = True
guide(2020, H120, "first-half 2020 results release", "Revenue expected to be between -7% to -10% organic […] Adjusted EBITA margin expected to be between -50bps to -90bps organic, implying Adjusted EBITA "
      "margin between 14.5% to 15.0% (including scope and FX based on current estimation)", org=[-10.0, -7.0], margin=up(B20, -0.9, -0.5), base=B20)
guide(2020, S320, "third-quarter 2020 revenue release", "Revenue expected to be between -5% to -7% organic […] Adjusted EBITA margin expected to be between -20bps to +10bps organic", org=[-7.0, -5.0],
      margin=up(B20, -0.2, 0.1), base=B20)
guide(2021, E20, "annual results release 2020", "Revenue growth of +5% to +8% organic […] Adjusted EBITA margin up +60bps to +100bps organic", org=[5.0, 8.0], margin=up(B21, 0.6, 1.0), base=B21)
guide(2021, S121, "first-quarter 2021 revenue release", "Revenue growth of +8% to +11% organic […] Adjusted EBITA margin up +90bps to +130bps organic", org=[8.0, 11.0], margin=up(B21, 0.9, 1.3), base=B21)
guide(2021, H121, "first-half 2021 results release", "Revenue growth of +11% to +13% organic (previously +8% to +11% organic) […] Adjusted EBITA margin up +120bps to +150bps organic", org=[11.0, 13.0],
      margin=up(B21, 1.2, 1.5), base=B21)
guide(2021, S321, "third-quarter 2021 revenue release", "Revenue growth of +11% to +13% organic […] Adjusted EBITA margin up +120bps to +150bps organic", org=[11.0, 13.0], margin=up(B21, 1.2, 1.5), base=B21)
NEWG = list(NEWG)

NEWD = [{"published": PUB(f), "source": SID[f], "annual": P.DV[y], "note": f"the dividend for {y} proposed to the shareholders"} for y, f in ((2017, E17), (2018, E18), (2019, E19), (2020, E20))]

# ══════════════════════════════════════════════════════════════════
# 6. Dated notes (display only) and the theme readings
# ══════════════════════════════════════════════════════════════════
del P.NEWN[:]
note = P.note
note("ige", IGE, "Schneider Electric takes control of IGE+XAO (software for electrical design) with 70.57% of its shares after a cash offer; in no figure here",
     "representing 70.57% of the share capital of the company")
note("impairment", E17, "2017 net income (€2,150M) is after €286M of restructuring costs; the EPS used here, €4.26, is the company's adjusted figure without them (€3.81 diluted as reported)",
     "Restructuring costs (309) (286)")
note("asco", E17, "ASCO Power Technologies is consolidated from November 2017: organic growth leaves it out for its first twelve months, reported growth holds it", "includes mainly the consolidation for 2 months of",
     "ASCO Power (Low Voltage), the disposal of DTN (Medium Voltage)")
note("solar", E17, "2016 is restated without the solar activities, which passed to the equity method: sales €24,459M instead of €24,693M, adjusted EPS €3.80 instead of €3.77", "Adjusted EPS (€) 3.80 4.26 +12%")
note("buyback", E17, "About €170M of shares were bought back in the fourth quarter of 2017, under the programme of about €1bn", "The Group has repurchased 2,405,091 shares for a total amount of c. €170 million in the fourth quarter")
note("aveva", AVD, "The combination of the industrial software business with AVEVA closed on 1 March 2018: Schneider Electric owns 60% of AVEVA Group and consolidates it; in no figure here",
     "announced today the completion of the combination between AVEVA and the Schneider Electric industrial software business", "Schneider Electric owns 60 percent of AVEVA Group on a fully diluted basis")
note("aveva", S118, "AVEVA (60% owned) is consolidated from March 2018: organic growth leaves it out for its first twelve months, reported growth holds it",
     "This includes mainly the consolidation for 1 month of", "AVEVA (Industrial Automation), 2 months of IGE-XAO (Low Voltage), 3 months of ASCO Power (Low Voltage)")
note("ige", S118, "IGE+XAO (software for electrical design) is consolidated from February 2018: organic growth leaves it out for its first twelve months, reported growth holds it", "2 months of IGE-XAO (Low Voltage)")
note("buyback", S118, "22 million treasury shares were cancelled in early 2018; about €270M of the programme of about €1bn is bought back", "the cancellation of 22,000,000 treasury shares",
     "At the end of Q1, the Group has bought back c. €270m of the about €1bn")
note("india", LT, "Pending: with Temasek, the purchase of Larsen & Toubro's electrical and automation business in India, to be merged with the company's own low-voltage business there (65% for Schneider "
     "Electric); in no figure here", "announces the signing of an agreement with Larsen and Toubro Ltd.", "Schneider Electric and Temasek to own combined business with 65% and 35% shareholding")
note("impairment", E18, "2018 net income (€2,334M) is after €198M of restructuring costs; the EPS used here, €4.62, is the company's adjusted figure without them (€4.16 diluted as reported)",
     "Restructuring costs (286) (198)")
note("disposal", E18, "Businesses with €1.5bn to €2.0bn of sales are under review for sale or partnership over three years, with possible losses of several hundred million euros; in no figure here",
     "The Group has identified several assets generating revenues of c.€1.5-€2.0bn as less strategic", "several hundred million euros")
note("buyback", E18, "€829M of shares were bought back in 2018; a new programme of €1.5bn to €2.0bn runs over 2019 to 2021", "The Group has repurchased 12.4 million shares for a total amount of c. €829 million in 2018",
     "new €1.5bn to €2.0bn share buyback program over the next 3 years (2019-2021)")
note("disposal", PELN, "Pending: exclusive talks to sell Pelco (video surveillance, €169M of sales in 2018) with a non-cash loss of up to €250M; in no figure here",
     "has entered exclusive negotiations with Transom Capital Group", "loss on disposal of up to €250m")
note("disposal", PEL, "The sale of Pelco closed on 24 May 2019; its loss is still to be booked; in no figure here", "it has finalized the sale of its Pelco business unit", "the transaction closed on 24th May 2019")
note("india", LTA, "Pending: the Indian competition authority has approved the purchase of Larsen & Toubro's electrical and automation business; closing is expected to take several months; in no figure here",
     "has approved the combination of Schneider Electric India’s Low voltage and Industrial Automation products business", "The closing of the transaction is expected to take several months")
note("impairment", H119, "First-half 2019 net income (€993M) is after €346M of other operating costs, the loss on Pelco among them; the half-year EPS used here, €2.27, is the company's adjusted figure "
     "(€1.79 basic as reported)", "Other operating income & expenses (64) (346)", "Adjusted EPS (€) 2.04 2.27 +11%")
note("disposal", H119, "Of the €1.5bn to €2.0bn of sales under review about €0.3bn is gone: Pelco and a U.S. panels business; their loss is in the first-half 2019 results",
     "To date, the Group has completed the exit of approximately €0.3 billion of the targeted €1.5 - €2.0 billion of")
note("aveva", H119, "AVEVA (majority-owned, consolidated since March 2018) now counts in organic growth", "including AVEVA which is fully included in organic performance for the quarter")
note("disposal", CONV, "Pending: Converse Energy Projects (€0.1bn of sales) is to be sold to Vinci Energies; with it €0.5bn of the €1.5bn to €2.0bn of sales under review is addressed; in no figure here",
     "they have signed an agreement for Vinci Energies to buy Schneider Electric’s Converse Energy Projects GmbH", "€0.5bn out of the €1.5-2.0 billion of revenues have been addressed")
note("rib", RIB, "Pending: a cash offer of €29 a share for RIB Software (construction software), about €1.4bn; in no figure here", "Cash offer of €29.00 per share", "Offer values 100% of RIB’s equity at approximately €1.4bn")
note("impairment", E19, "2019 net income (€2,413M) is after €255M of restructuring costs and €411M of other operating costs, the loss on Pelco among them; the EPS used here, €5.32, is the company's adjusted "
     "figure without them (€4.33 diluted as reported)", "Restructuring costs (198) (255)", "Other operating income & expenses (103) (411)")
note("disposal", E19, "Of the €1.5bn to €2.0bn of sales under review €0.6bn is addressed: Pelco, Converse Energy Projects and Electroshield Samara (deconsolidated in 2020) among them",
     "To-date, €0.6bn of", "Electroshield Samara will be deconsolidated in")
note("buyback", E19, "€266M of shares were bought back in 2019; the programme of €1.5bn to €2.0bn over 2019 to 2021 goes on", "a share buyback of c. €266 million in 2019")
note("buyback", S120, "The share buyback is suspended with the 2020 objectives; €316M of the programme of €1.5bn to €2.0bn is done", "Schneider Electric has suspended the buyback of its shares", "€316 million of buyback has been completed on this program")
note("rib", RIBD, "The offer for RIB Software is complete (10 July 2020); it is to be consolidated in Energy Management; in no figure here", "today announced the successful completion of the voluntary public takeover offer")
note("buyback", H120, "The share buyback is no longer suspended, but is to be handled with caution in the coming months; €316M of the programme of €1.5bn to €2.0bn is done", "the share buyback program is",
     "no longer suspended")
note("software", PRO, "The purchase of ProLeiT (process control for food and chemicals, about €50M of sales) closed on 4 August 2020; in no figure here", "it has finalized the acquisition of ProLeiT")
note("osisoft", OSI, "Pending: AVEVA (60.2% owned and consolidated) proposes to buy OSIsoft for $5bn; in no figure here", "its proposed acquisition of OSIsoft for a consideration of $5bn", "with 60.2% ownership and board representation")
note("india", LTD, "The purchase of Larsen & Toubro's electrical and automation business closed on 31 August 2020 (65% Schneider Electric, 35% Temasek); in no figure here",
     "it has successfully completed the transaction to combine Schneider Electric India’s Low voltage and Industrial Automation Products business")
note("india", S320, "Larsen & Toubro's electrical and automation business is consolidated from September 2020: organic growth leaves it out for its first twelve months, reported growth holds it", "consolidated in the Group’s accounts starting from September 1st")
note("rib", S320, "RIB Software (construction software) is consolidated from July 2020: organic growth leaves it out for its first twelve months, reported growth holds it", "along with the acquisition of RIB Software,")
note("software", S320, "ProLeiT (process control for food and chemicals) is consolidated from August 2020: organic growth leaves it out for its first twelve months, reported growth holds it",
     "ProLeit is consolidated in the Group Accounts from August")
note("software", ETAP, "Pending: agreements for a controlling stake in ETAP (design of power networks) and a minority stake in Planon (building management software); in no figure here",
     "The acquisition of a controlling stake in Operation Technology Inc.", "A strategic minority investment in Planon Beheer B.V.")
note("convertible", OCE, "Bonds of €650M due 2026, convertible into shares, were placed on 17 November 2020; in no figure here", "for a nominal amount of approximately €650 million")
note("impairment", E20, "2020 net income (€2,126M) is after €421M of restructuring costs and €210M of other operating costs; the EPS used here, €4.72, is the company's adjusted figure without them (€3.81 diluted "
     "as reported)", "Restructuring costs (255) (421)", "Other operating income & expenses (411) (210)")
note("convertible", A20, "Bonds of €650M due 2026, convertible into shares, were placed in November 2020; they add 3.7 million shares to the diluted average of 2020", "Bonds convertible into shares - 3,684")
note("buyback", E20, "About €50M of shares were bought back in 2020", "share buyback of c. €50 million in 2020")
note("osisoft", E20, "Pending: AVEVA's purchase of OSIsoft waits for the U.S. review of foreign investments; year-end net debt is €1.1bn lower because AVEVA raised that sum from its minority holders for it",
     "the balance sheet includes funds in the amount of €1.1 billion raised from the", "of the approval of the Committee on Foreign Investments in the United States (CFIUS)")
note("software", UPL, "Pending: agreements for a minority stake in Uplight (software for utilities) and, from November 2020, a controlling stake in ETAP (design of power networks); in no figure here",
     "the agreement to acquire a strategic minority stake in Uplight, Inc.")
note("osisoft", OSD, "AVEVA's purchase of OSIsoft closed on 19 March 2021; Schneider Electric then owns 58.6% of AVEVA; in no figure here", "has today successfully completed the acquisition of OSIsoft",
     "Schneider Electric’s shareholding in AVEVA is 58.6%")
note("software", ETAD, "The purchase of a controlling stake in ETAP (design of power networks) closed on 28 June 2021; in no figure here", "it has successfully completed the transaction to purchase a controlling stake")
note("buyback", H121, "The share buyback programme of €1.5bn to €2.0bn starts again and is to be completed by the end of 2022; €316M of it is done", "Existing share buyback program re-instated, to be completed by",
     "a cumulative €316 million of buyback had been completed prior to")
note("osisoft", H121, "Net debt rose to €7,873M in the first half of 2021, after €4.0bn of purchases, OSIsoft (bought by AVEVA) and ETAP among them", "net debt at June 30, 2021 amounted to €7,873 million", "net acquisitions of €4.0 billion including the")
note("software", H121, "The controlling stake in ETAP (design of power networks) was bought in June 2021 and is paid for in the half-year accounts; it is to be consolidated in Energy Management",
     "payments for OSIsoft, ETAP and some additional holdings in RIB Software", "ETAP will be consolidated within the Energy")
note("disposal", H121, "Of the €1.5bn to €2.0bn of sales under review €0.8bn is addressed, the Cable Support, motion control and IMServ businesses the latest", "the Group has now cumulatively addressed revenues of €0.8 billion")
note("buyback", S321, "€577M of the share buyback programme of €1.5bn to €2.0bn is done, €262M of it since July 2021", "5.9 million shares for €577 million", "1.8 million shares for €262 million")
NEWN = list(P.NEWN)

del Q.READS[:]
read, READS = Q.read, Q.READS
DOC = {2017: "document de référence 2017", 2018: "document de référence 2018", 2019: "document d'enregistrement universel 2019", 2020: "document d'enregistrement universel 2020"}
for y, f, cloud, csay, shop, ssay, et, tsay in (
        (2017, R17, "names the building of cloud platforms as a key growth driver for large data centres, and in its risk factors the cloud among the technologies that change its markets, not as a substitute for its "
                    "electrical equipment", ("En particulier, la construction agressive de plateformes de Cloud", "accélérateurs de mobilité, le cloud, la détection omniprésente"),
         "says that the company is present on its distributors' online sites as electronic commerce grows, and names electronic commerce among no risk factor",
         ("du commerce électronique, Schneider Electric est présent sur tous",),
         "calls its businesses a service to the energy transition, with oil and gas as one customer group", ("Nos métiers au service de la transition énergétique",)),
        (2018, R18, "says that computing moves from companies' own sites to rented space and internet giants, both of which the company equips, and names the cloud in its risk factors among the technologies that change "
                    "its markets, not as a substitute for its electrical equipment",
         ("La demande en informatique continue de se déplacer des installations sur site aux installations hors site.", "de mobilité, le cloud, la détection"),
         "says that more than 40% of sales go through distributors, whose electronic commerce grows fast, and names electronic commerce among no risk factor",
         ("Plus de 40 % du chiffre d’affaires total du", "du commerce électronique, Schneider"),
         "puts its products at the service of the energy transition, with oil and gas as one customer group", ("au service de la transition énergétique et numérique.",)),
        (2019, R19, "says that companies move computing to rented space and internet giants, both of which the company equips, and names the cloud in its risk factors as a driver of digitalization, not as a substitute "
                    "for its electrical equipment", ("l’Internet, auprès desquels elles louent des plates-formes, des infrastructures et des services.", "accélérateurs de mobilité, le cloud, la détection"),
         "names the fast growth of electronic commerce in its risk factors, because it makes prices and markets more regional and global, not because it displaces the company's products or its distributors",
         ("commerce électronique et de l’internet implique une régionalisation",),
         "calls the energy transition a trend it is well placed for, with oil and gas as one customer group", ("parfaitement positionné pour faire face à la transition énergétique et à l’industrie 4.0.",)),
        (2020, R20, "names cloud and service providers as customers whose data centres the company equips, and the cloud in its risk factors as a driver of digitalization, not as a substitute for its electrical equipment",
         ("Cloud et prestataires de services : nous fournissons des centres", "côtés du cloud, de la détection omniprésente"),
         "says that electronic commerce is 25% of the company's sales through distribution and up more than 20% in 2020; its risk factors name it because it makes prices and markets more regional and global",
         ("notre activité de commerce électronique a progressé de plus de", "commerce électronique et d’Internet implique une régionalisation"),
         "names the energy transition among the changes the company answers, with oil and gas as one customer group", ("génération vit des bouleversements majeurs : la transition énergétique",))):
    the = "the " + DOC[y] + " "
    read("CLOUD", f, the + cloud, "cloud, informatique en nuage", *csay)
    read("ECOMMERCE", f, "ECOMMERCE to physical shops and consumer distribution; " + the + shop, "e-commerce, commerce électronique, commerce en ligne, Amazon", *ssay)
    read("STREAMING", f, "STREAMING to television networks and pay-TV, which the company does not run", "streaming, télévision payante")
    low = P.text(f).lower()
    assert not any(w in low for w in ("streaming", "télévision payante")), y
    read("ENERGY_TRANSITION", f, "ENERGY_TRANSITION to oil, gas and coal reserves and refining; " + the + et, "transition énergétique, énergies renouvelables, pétrole, charbon", *tsay)
    if y >= 2018:
        read("EV", f, "EV to combustion powertrains, auto parts and fuel retail, none of which the company sells; " + the + "counts charging stations for electric vehicles among its products",
             "véhicule électrique, mobilité électrique, recharge", {2018: "d’infrastructures de recharge sécurisées pour les véhicules électriques dans les systèmes électriques domestiques.",
                                                                    2019: "infrastructures de recharge des véhicules électriques, systèmes moyenne tension",
                                                                    2020: "infrastructures de recharge des véhicules électriques, systèmes moyenne tension"}[y])
    if y >= 2019:
        read("CRYPTO", f, "CRYPTO to payment networks, banks and exchanges, none of which the company runs; " + the + ("names blockchain only in a passage on training" if y == 2019 else "does not name it"),
             "crypto, blockchain, bitcoin, monnaie virtuelle", *(("digitaux comme la blockchain ou le big data",) if y == 2019 else ()))
        assert [low.count(w) for w in ("crypto", "bitcoin", "blockchain")] == [0, 0, 1 if y == 2019 else 0], y

# ══════════════════════════════════════════════════════════════════
# 7. The closes as traded against the prices the company prints (Euronext Paris)
# ══════════════════════════════════════════════════════════════════
PB = {}
for y, f, b in ((2017, R17, "E"), (2018, R18, "•"), (2019, R19, "•"), (2020, R20, "•")):
    hi, lo, cl = (P.fr(f, rx + r" \| # \| #")[0] for rx in (b + " plus haut", b + " plus bas", r"Dernier cours de l’année \(en euros\)"))
    dd = [d for d in P.DAYS if d[:4] == str(y)]
    have = [max(P.PX[d][0] for d in dd), min(P.PX[d][1] for d in dd), P.PX[dd[-1]][2]]
    if dd[-1][5:] not in ("12-31", "12-29"):       # Yahoo lacks that year's short session of 31 December
        print(y, "last session in Yahoo", dd[-1], have, (hi, lo, cl))
        cl = None
    PB[str(y)] = {"source": SID[f], "high_low_close": [hi, lo, cl]}
    assert all(b is None or abs(a - b) < 0.0151 for a, b in zip(have, [hi, lo, cl])), (y, have, hi, lo, cl)

NEW = {k: v for k, v in SRC.items() if k not in OLD_IDS}
F["_doc"] = BASE["_doc"].replace("2008-2017, generated by retro/generators/su/gen_su.py, gen_su_2010.py and gen_su_2014.py",
                                 "2008-2021, generated by retro/generators/su/gen_su.py, gen_su_2010.py, gen_su_2014.py and gen_su_2018.py")
assert F["_doc"] != BASE["_doc"] and not set(NEW) & set(BASE["sources"])
F["sources"].update(NEW)
F["history_vintages"] += NEWV
F["prints"] += NEWP
F["guides"] += NEWG
F["dividends"] += NEWD
F["notes"] += sorted(NEWN, key=lambda n: n["published"])
F["theme_reads"] += READS
F["price_basis"]["years"].update(PB)
# every earlier fact unchanged
for k, v in BASE.items():
    if isinstance(v, list):
        assert F[k][:len(v)] == v, k
    elif k not in ("_doc", "sources", "price_basis"):
        assert F[k] == v, k
assert all(F["sources"][k] == v for k, v in BASE["sources"].items()) and all(F["price_basis"]["years"][k] == v for k, v in BASE["price_basis"]["years"].items())
for k in ("history_vintages", "prints", "guides", "dividends", "notes", "theme_reads"):
    days = [x["published"] for x in F[k]]
    assert (days == sorted(days) or k == "notes") and "2017-12-31" < min(x["published"] for x in F[k][len(BASE[k]):]) and max(days) < "2022-01-01", k

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in P.CHECKLIST.values())
if CHECK:
    same = open(OUT, encoding="utf-8").read() == out
    print("identical" if same else "DIFFERS", n, "strings")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_su_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(P.CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", n, "strings")
