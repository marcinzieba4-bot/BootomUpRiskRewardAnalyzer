#!/usr/bin/env python3
"""
Extend retro/facts/SU.json (Schneider Electric SE, Euronext Paris: SU) to 2022-2026 from the documents' converted text.

    python3 retro/generators/su/fetch_su.py DIR
    python3 -I retro/generators/su/gen_su_2022.py DIR [--check]

The base is the 2008-2021 sheet, which gen_su_2018.py regenerates into DIR; every fact of it stays as it is (asserted) and this file appends, with
that file's readers and rules. Every figure is read from its own labelled row, every rate is computed, every quoted sentence is asserted in its own
document, and DIR/checklist_su_2022.json is written for verbatim.py. A document without an hour counts from the next Paris trading day.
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
if "--out" in sys.argv:
    OUT = sys.argv[sys.argv.index("--out") + 1]
_BASE = os.path.join(D, "SU_2008_2021.json")
_argv, sys.argv = sys.argv, [os.path.join(HERE, "gen_su_2018.py"), D, "--out", _BASE]
_spec = importlib.util.spec_from_file_location("gen_su_2018", sys.argv[0])
G = importlib.util.module_from_spec(_spec)         # its tables, and through G.Q and G.P the readers of gen_su_2014.py and gen_su_2010.py
_spec.loader.exec_module(G)
sys.argv = _argv
P, Q = G.P, G.Q
with open(_BASE, encoding="utf-8") as _fh:
    BASE = json.load(_fh)
F = copy.deepcopy(BASE)
quote, grab, pct, nxt, SRC, SID, T, source = P.quote, P.grab, P.pct, P.nxt, P.SRC, P.SID, P.T, Q.source
P.CHECKLIST.clear()
OLD_IDS = set(SRC)

# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
LATER, SAME, ACC = P.LATER, P.SAME, P.ACC
rel = lambda f, what, supports, day, where="co": source(f, T(what), supports, day, LATER(day), where)
acc = lambda f, what, supports, day: source(f, T(what), supports, day, ACC(day), "co")
E21 = rel("se_fy2021", "2021 annual results release", "2021 results, adjusted EPS, Q4 2021 revenue, dividend, 2022 objectives", "2022-02-17")
A21 = acc("se_a2021", "consolidated accounts 2021", "2021 income statement, shares", "2022-02-17")
R21 = source("rd2021", T("document d'enregistrement universel 2021"), "accounts of 2020-2021, dividend, share prices", nxt("2022-03-29"),
             "available from 2022-03-29, no hour given, so used from the next trading day", "bnains")
S122 = rel("se_q12022", "first-quarter 2022 revenue release", "Q1 2022 revenue, 2022 objectives, planned exit from Russia", "2022-04-27")
RUS = rel("co_russia", "release on the agreement to sell Schneider Electric Russia", "agreement signed, expected write-off", "2022-07-04")
OBJ = rel("co_objections", "release on the French competition authority's statement of objections", "statement of objections", "2022-07-05")
H122 = rel("se_h12022", "first-half 2022 results release", "H1 2022 results, Q2 2022 revenue, 2022 objectives", "2022-07-28")
A122 = acc("se_ah2022", "half-year financial report to 30 June 2022", "H1 2022 accounts", "2022-07-28")
AV1 = rel("FCECO068292_20220824", "release on a possible offer for AVEVA", "possible offer", "2022-08-24", "dila")
AV2 = rel("FCECO068554_20220921", "release on its firm offer for the rest of AVEVA", "offer price", "2022-09-21", "dila")
INVE = rel("co_invest", "release on the French investigations of its sales through distributors", "guarantees required", "2022-10-20")
S322 = rel("se_q32022", "third-quarter 2022 revenue release", "Q3 2022 revenue, 2022 objectives, exit from Russia closed", "2022-10-27")
AV3 = rel("FCECO069226_20221111", "release on its increased and final offer for AVEVA", "offer price", "2022-11-11", "dila")
AV4 = rel("FCECO069322_20221125", "release on the vote of AVEVA's shareholders", "offer approved", "2022-11-25", "dila")
AV5 = rel("FCECO069839_20230118", "release on its completed purchase of AVEVA", "purchase closed", "2023-01-18", "dila")
E22 = rel("se_fy2022", "2022 annual results release", "2022 results, adjusted EPS, Q4 2022 revenue, dividend, 2023 objectives", "2023-02-16")
A22 = acc("se_a2022", "consolidated accounts 2022", "2022 income statement, shares", "2023-02-16")
R22 = source("rd2022", T("document d'enregistrement universel 2022"), "accounts of 2021-2022, dividend, share prices", nxt("2023-03-28"),
             "available from 2023-03-28, no hour given, so used from the next trading day", "bnains")
S123 = rel("se_q12023", "first-quarter 2023 revenue release", "Q1 2023 revenue, 2023 objectives", "2023-04-27")
H123 = rel("se_h12023", "first-half 2023 results release", "H1 2023 results, Q2 2023 revenue, 2023 objectives", "2023-07-27")
A123 = acc("se_ah2023", "half-year financial report to 30 June 2023", "H1 2023 accounts", "2023-07-27")
GUT = rel("co_gutor", "release on the completed sale of Gutor", "sale closed", "2023-08-02")
S323 = rel("se_q32023", "third-quarter 2023 revenue release", "Q3 2023 revenue, 2023 objectives", "2023-10-26")
TEL = rel("co_telemec", "release on the completed sale of Telemecanique Sensors", "sale closed", "2023-10-31")
ECO = rel("co_ecoact", "release on the completed purchase of EcoAct", "purchase closed", "2023-11-02")
CMD23 = rel("co_cmd23", "release on its capital markets day of November 2023", "targets for 2024-2027", "2023-11-09")
OC23 = rel("co_oce23b", "release on its convertible bonds due 2030", "bonds placed", "2023-11-20")
E23 = rel("se_fy2023", "2023 annual results release", "2023 results, adjusted EPS, Q4 2023 revenue, dividend, 2024 objectives", "2024-02-15")
A23 = acc("se_a2023", "consolidated accounts 2023", "2023 income statement, shares", "2024-02-15")
R23 = source("rd2023", T("document d'enregistrement universel 2023"), "accounts of 2022-2023, dividend, share prices", nxt("2024-03-28"),
             "available from 2024-03-28, the announcement stamped 20:05 on the register's publisher's server, so used from the next trading day", "bnains")
BEN1 = source("co_bentley1", T("release on talks with Bentley Systems"), "talks confirmed", "2024-04-19", SAME("2024-04-19", "11:00"), "co")      # the register's own copy: FCECO074474_20240419.pdf
S124 = rel("se_q12024", "first-quarter 2024 revenue release", "Q1 2024 revenue, 2024 objectives", "2024-04-25")
BEN2 = rel("co_bentley2", "release on the end of its talks with Bentley Systems", "talks ended", "2024-05-22")
OC24 = rel("co_oce24b", "release on its convertible bonds due 2031", "bonds placed", "2024-06-25")
H124 = rel("se_h12024", "first-half 2024 results release", "H1 2024 results, Q2 2024 revenue, 2024 objectives", "2024-07-31")
A124 = acc("se_ah2024", "half-year financial report to 30 June 2024", "H1 2024 accounts", "2024-07-31")
MOT1 = rel("co_motiv1", "release on its agreement to buy Motivair", "agreement signed", "2024-10-17")
S324 = rel("se_q32024", "third-quarter 2024 revenue release", "Q3 2024 revenue, 2024 objectives, French penalty", "2024-10-30")
CEO = rel("co_ceo", "release on its new chief executive", "appointment", "2024-11-04")
E24 = rel("se_fy2024", "2024 annual results release", "2024 results, adjusted EPS, Q4 2024 revenue, dividend, 2025 objectives", "2025-02-20")
A24 = acc("se_a2024", "consolidated accounts 2024", "2024 income statement, shares", "2025-02-20")
MOT2 = rel("co_motiv2", "release on the completed purchase of Motivair", "purchase closed", "2025-02-28")
R24 = source("rd2024", T("document d'enregistrement universel 2024"), "accounts of 2023-2024, dividend, share prices", nxt("2025-03-26"),
             "available from 2025-03-26, no hour given, so used from the next trading day", "bnains")
S125 = rel("se_q12025", "first-quarter 2025 revenue release", "Q1 2025 revenue, 2025 objectives", "2025-04-28")
IND1 = rel("co_seipl1", "release on its agreement to buy the rest of its Indian company", "agreement signed", "2025-07-30")
H125 = rel("se_h12025", "first-half 2025 results release", "H1 2025 results, Q2 2025 revenue, 2025 objectives", "2025-07-31")
A125 = acc("se_ah2025", "half-year financial report to 30 June 2025", "H1 2025 accounts", "2025-07-31")
OC25 = rel("co_oce25b", "release on its convertible bonds due 2033", "bonds placed", "2025-09-16")
S325 = rel("se_q32025", "third-quarter 2025 revenue release", "Q3 2025 revenue, 2025 objectives", "2025-10-30")
CMD25 = rel("FCECO080462_20251211", "release on its capital markets day of December 2025", "targets for 2026-2030, share buyback", "2025-12-11", "dila")
IND2 = rel("co_seipl2", "release on the completed purchase of the rest of its Indian company", "purchase closed", "2025-12-18")
E25 = rel("se_fy2025", "2025 annual results release", "2025 results, adjusted EPS, Q4 2025 revenue, dividend, 2026 objectives", "2026-02-26")
A25 = acc("se_a2025", "consolidated accounts 2025", "2025 income statement, shares", "2026-02-26")
REC = source("se_hist2025", T("historical revenues of 2023-2025 in the regions used from 2026"), "2025 revenue by region", "2026-02-26",
             "published on the results page, file made final on the day of the 2025 annual results, so used from the next trading day", "co")
R25 = source("rd2025", T("document d'enregistrement universel 2025"), "accounts of 2024-2025, dividend, share prices", nxt("2026-03-27"),
             "available from 2026-03-27, the announcement stamped 20:05 on the register's publisher's server, so used from the next trading day", "bnains")
S126 = source("se_q12026", T("first-quarter 2026 revenue release"), "Q1 2026 revenue, 2026 objectives", "2026-04-30", SAME("2026-04-30", "09:00"), "co")      # a Thursday, the last session of its week; the register's own copy: FCECO081812_20260430.pdf
OC26 = rel("co_oce26", "release on its convertible bonds due 2034", "bonds placed", "2026-06-04")
COG = rel("co_cognite", "release on its agreement to buy Cognite", "agreement signed", "2026-06-30")
H126 = rel("se_h12026", "first-half 2026 results release", "H1 2026 results, Q2 2026 revenue, 2026 objectives", "2026-07-30")
A126 = acc("se_ah2026", "half-year financial report to 30 June 2026", "H1 2026 accounts", "2026-07-30")
SHE = rel("co_shelly", "release on its planned offer for Shelly Group", "offer announced", "2026-09-24")
PTC = rel("co_ptc", "release on its agreement to buy PTC", "agreement signed, financing", "2026-10-05")
S326 = source("FCECO083462_20261016", T("third-quarter 2026 revenue release"), "Q3 2026 revenue, 2026 objectives", "2026-10-16", SAME("2026-10-16", "09:00"))
CAP = rel("FCECO083485_20261020", "release on its capital increase of October 2026", "new shares, price", "2026-10-20", "dila")
BEUR = rel("co_bondeur", "release on its euro bonds for the purchase of PTC", "bonds placed", "2026-10-28")
BUSD = rel("co_bondusd", "release on its dollar bonds for the purchase of PTC", "bonds priced", "2026-11-18")
SHE2 = rel("co_shelly2", "release on the opening of its offer for Shelly Group", "offer open", "2026-12-08")
PUB = P.PUB
# each document names its own day
for f, s in ((E21, "February 17, 2022 - Schneider Electric announced today"), (S122, "April 27, 2022 - Schneider Electric announced today"), (RUS, "(July 4th, 2022)"), (OBJ, "July 5, 2022"),
             (H122, "July 28, 2022 - Schneider Electric announced today"), (AV1, "24 August 2022"), (AV2, "September 21, 2022"), (INVE, "October 20th, 2022"),
             (S322, "October 27, 2022 - Schneider Electric announced today"), (AV3, "November 11, 2022"), (AV4, "November 25, 2022"), (AV5, "January 18, 2023"), (E22, "February 16, 2023"),
             (S123, "April 27, 2023"), (H123, "July 27, 2023"), (GUT, "(August 2, 2023)"), (S323, "October 26, 2023"), (TEL, "October 31, 2023"), (ECO, "November 2, 2023"),
             (CMD23, "November 9, 2023"), (E23, "February 15, 2024"), (BEN1, "April 19, 2024"), (S124, "April 25, 2024"), (BEN2, "May 22, 2024"), (H124, "July 31, 2024"),
             (MOT1, "October 17, 2024"), (S324, "October 30, 2024"), (CEO, "November 4th, 2024"), (E24, "February 20, 2025"), (MOT2, "February 28, 2025"), (S125, "April 28, 2025"),
             (IND1, "July 30, 2025"), (H125, "July 31, 2025"), (S325, "October 30, 2025"), (CMD25, "December 11, 2025"), (IND2, "December 18 , 2025"), (E25, "February 26, 2026"),
             (S126, "April 30, 2026"), (OC26, "4 June 2026"), (COG, "June 30th, 2026"), (H126, "July 30, 2026"), (SHE, "September 24, 2026"), (S326, "October 16th, 2026"), (CAP, "20 October 2026"),
             (BEUR, "October 28th 2026"), (BUSD, "November 18th 2026"), (SHE2, "8 December 2026")):
    quote(f, s)

# ══════════════════════════════════════════════════════════════════
# 2. The annual accounts. EPS is the company's adjusted EPS, as since the report for 2015
# ══════════════════════════════════════════════════════════════════
Y, row, SHD, up2 = P.Y, P.row, P.SHD, G.up2
YEARS = {2021: (E21, A21), 2022: (E22, A22), 2023: (E23, A23), 2024: (E24, A24), 2025: (E25, A25)}
AEPS = {2021: r"Adjusted EPS \(€\) \| (?=4\.72)# \| #", 2022: r"Adjusted EPS \(€\) \| (?=6\.13)# \| #", 2023: r"Adjusted EPS \(€\) \| (?=7\.11)# \| #",
        2024: r"Adjusted EPS \(€\) \| (?=7\.26)# \| #", 2025: r"\(€\) \| (?=8\.32)# \| #"}
WANTY = {2021: dict(sales=[28905, 25159], ebita=[4741, 3295], op=[4331, 3088], fin=[-176, -278], tax=[-966, -638], basic=[6.13, 4.72], cf=[4469, 3651], ni=[3204, 2126], fcf=[2799, 3673]),
         2022: dict(sales=[34176, 28905], ebita=[5357, 4741], op=[4933, 4331], fin=[-215, -176], tax=[-1211, -966], basic=[7.11, 6.13], cf=[5393, 4469], ni=[3477, 3204], fcf=[3330, 2799]),
         2023: dict(sales=[35902, 34176], ebita=[6363, 5357], op=[5933, 4933], fin=[-530, -215], tax=[-1285, -1211], basic=[7.26, 7.11], cf=[5529, 5393], ni=[4003, 3477], fcf=[4594, 3330]),
         2024: dict(sales=[38153, 35902], ebita=[6855, 6363], op=[6449, 5933], fin=[-409, -530], tax=[-1398, -1285], basic=[8.32, 7.26], cf=[6308, 5529], ni=[4269, 4003], fcf=[4216, 4594]),
         2025: dict(sales=[40152, 38153], ebita=[7156, 6855], op=[6699, 6449], fin=[-519, -409], tax=[-1455, -1398], basic=[8.59, 8.32], cf=[6748, 6308], ni=[4163, 4269], fcf=[4635, 4216])}
for y, (e, a) in YEARS.items():
    eps = up2(e, AEPS[y])
    Y[y] = dict(sales=row(a, r"Revenue \| 3(?:, 4)? \| # \| #"), ebita=row(a, r"EBITA \*\* \| # \| #"), op=row(a, r"Operating income \| # \| #"), fin=row(a, G.FIN),
                tax=row(a, r"Income tax expense \| \d \| # \| #"), basic=eps, dil=eps, cf=up2(e, G.CF), ni=up2(e, r"Net Income \(Group share\) \| # \| #"), fcf=up2(e, r"Free [Cc]ash [Ff]low \| # \| #"))
    assert Y[y] == {**WANTY[y], "dil": WANTY[y]["basic"]}, (y, Y[y])
    if y > 2021:                                   # no year is restated: each release and account repeats the one before
        assert all(Y[y][k][1] == Y[y - 1][k][0] for k in ("sales", "ebita", "op", "fin", "tax", "basic", "cf", "ni", "fcf")), y
AW = r"(?:AVERAGE WEIGHTED NUMBER|WEIGHTED AVERAGE NUMBER) OF SHARES \| # \| # \| # \| #"
_n = {y: grab(a, AW) for y, (e, a) in YEARS.items()}
SHD.update({y: x[1] / 1000 for y, x in _n.items()})
assert [SHD[y] for y in YEARS] == [564.682, 565.161, 566.588, 569.085, 570.516], SHD
REPD = {2021: 5.67, 2022: 6.15, 2023: 7.07, 2024: 7.53, 2025: 7.33}      # diluted as reported
ADJN = {2021: 3409, 2022: 3968, 2023: 4066, 2024: 4664, 2025: 4829}
for y, (e, a) in YEARS.items():
    assert abs(Y[y]["ni"][0] / SHD[y] - REPD[y]) < 0.035, (y, Y[y]["ni"][0] / SHD[y])      # diluted earnings add back the interest on the convertible bonds
    quote(a, f"{REPD[y]:.2f}")
    assert grab(e, rf"Adjusted Net Income \(Group share\) \| # \| (?={ADJN[y]:,})#")[1] == ADJN[y] and abs(ADJN[y] / (_n[y][0] / 1000) - Y[y]["basic"][0]) < 0.0055, y
    # the one-off test: net income as reported is far over half of the company's adjusted net income, and neither is a loss
    assert Y[y]["ni"][0] > 0.8 * ADJN[y], y

REGW = {2021: (E21, [("Western Europe", "Western Europe", 7382), ("Asia Pacific", "Asia-Pacific", 8995), ("North America", "North America", 8267), ("Rest of the World", "Rest of the world", 4261)]),
        2022: (E22, [("Western Europe", "Western Europe", 8304), ("Asia Pacific", "Asia-Pacific", 10341), ("North America", "North America", 10986), ("Rest of the World", "Rest of the world", 4545)]),
        2023: (E23, [("Western Europe", "Western Europe", 8912), ("Asia Pacific", "Asia-Pacific", 10247), ("North America", "North America", 12211), ("Rest of the World", "Rest of the world", 4532)]),
        2024: (E24, [("Western Europe", "Western Europe", 8993), ("Asia Pacific", "Asia-Pacific", 10347), ("North America", "North America", 13850), ("Rest of the World", "Rest of the world", 4963)])}
for y, (f, rr) in REGW.items():
    g = []
    for r, en, want in rr:
        if y == 2021:                              # revenue, organic growth, reported growth
            x = grab(f, r + rf" \| (?={want:,})# \| # \| #")[:2]
        else:                                      # the quarter's three columns, then the year's revenue, reported and organic growth
            z = grab(f, r + rf"\d? \| # \| # \| # \| (?={want:,})# \| # \| #")
            x = [z[3], z[5]]
        g.append([en, round(x[0] / 1000, 4), x[1]])
    P.G[y] = g
# 2025 in the four regions the company reports from 2026 (its own recast of the day): the bridge stands on lines that go on (display only)
quote(REC, "from January 1, 2026 Schneider Electric will report revenues under four redefined regions")
P.G[2025] = []
for r, en in (("North America", "North America"), ("Europe", "Europe"), ("China & East Asia", "China and East Asia"), ("South Asia & International", "South Asia and International")):
    rx = r"Total Group - " + r + r" \| " + " \\| ".join(["#"] * 15)
    P.G[2025].append([en, round(grab(REC, rx)[14] / 1000, 4), grab(REC, rx, 1)[14]])
for y in YEARS:
    assert abs(sum(x[1] for x in P.G[y]) * 1000 - Y[y]["sales"][0]) <= 1.5, (y, P.G[y])
P.DEBT.update({y: grab(YEARS[y][0], rf"net debt at December 31, {y} amounted to €# million") for y in YEARS})
P.DV.update({y: grab(YEARS[y][0], r"[Tt]he proposed dividend\d* is €# per share") for y in (2021, 2022, 2023, 2024)})
P.DV[2025] = grab(E25, r"dividend10 of €# per share")
assert [P.DEBT[y] for y in YEARS] == [7127, 11225, 9367, 8147, 13721] and [P.DV[y] for y in YEARS] == [2.90, 3.15, 3.50, 3.90, 4.20], (P.DEBT, P.DV)

# ══════════════════════════════════════════════════════════════════
# 3. The history vintages
# ══════════════════════════════════════════════════════════════════
DOC = {y: f"document d'enregistrement universel {y}" for y in YEARS}
RD = {2021: R21, 2022: R22, 2023: R23, 2024: R24, 2025: R25}
P.cyc.update({f: ("cycles économiques)",) for f in RD.values()})
OWN = {2012: G.OWN[2012], 2013: G.OWN[2013], 2014: G.OWN[2014], 2015: G.OWN[2015], 2016: G.OWN[2016], 2017: G.OWN[2017], 2018: G.o18n, 2019: G.o19, 2020: G.o20,
       **{y: (Y[y]["basic"][0], Y[y]["sales"][0], SHD[y], YEARS[y][0]) for y in YEARS}}
REPDIL = {2014: 3.37, 2015: 2.46, 2016: 3.09, 2017: 3.81, 2018: 4.16, 2019: 4.33, 2020: 3.81, **REPD}
eur = lambda v: ", ".join(f"€{x:.2f}" for x in v[:-1]) + f" and €{v[-1]:.2f}"
N12 = "; 2012 is the company's own EPS without its non-recurring goodwill write-down (€3.73 a basic share, against €3.39 as reported before the 2013 change in pension accounting)"


def vintage(fy, f, extra):
    y0 = fy - 9
    own = {y: x for y, x in OWN.items() if y0 <= y <= fy}
    adj = [y for y in own if y >= 2014]
    v = P.vintage(fy, f, own, extra, (N12 if y0 <= 2012 else "") + f"; {adj[0]} to {fy} are the company's own adjusted EPS ({eur([own[y][0] for y in adj])} a basic share, against "
                  f"{eur([REPDIL[y] for y in adj])} diluted as reported; 2016 without the solar activities): without restructuring, integration and large acquisition costs, results of business sales"
                  + (", the write-down of Pelco in 2015" if y0 <= 2015 else "") + " and the effects of tax changes, and from 2018 without any other operating item (the company's definition since its 2019 results)")
    v["company"] = "Schneider Electric SE"
    v["sources"] = [s for s in v["sources"] if s not in ("SU5", "SU6", "SU8", "SU16", "SU24")] + ([SID[REC]] if fy == 2025 else [])
    v["why"] = ("the company counts 'cycles économiques' (translation: economic cycles) among the long-term disturbances its risk map names "
                f"({DOC[fy]}, risk factors)")
    v["dividend_note"] = v["dividend_note"].replace("document de référence", "document d'enregistrement universel")
    if fy == 2025:
        v["groups_basis"] = "FY25 sales in the four regions the company reports from 2026, organic growth (comparable structure and exchange rates)"
    return v


NEWV = [vintage(y, RD[y], [YEARS[y][1]]) for y in YEARS]
assert all(len(v["eps_normalized"]) == 10 == len(v["revenue_eur_b"]) for v in NEWV)

# ══════════════════════════════════════════════════════════════════
# 4. The prints. Half-year EPS is the company's adjusted figure
# ══════════════════════════════════════════════════════════════════
half = lambda a, h, e0: dict(sales=grab(a, G.RV), ebita=grab(a, r"EBITA \*\* \| # \| #"), eps=up2(h, rf"Adjusted EPS \(€\) \| (?={e0})# \| #"), cf=up2(h, G.CF))
R = {**{f"FY {y}": dict(sales=Y[y]["sales"], ebita=Y[y]["ebita"], eps=Y[y]["basic"], cf=Y[y]["cf"]) for y in YEARS},
     "H1 2022": half(A122, H122, r"2\.92"), "H1 2023": half(A123, H123, r"3\.24"), "H1 2024": half(A124, H124, r"3\.64"), "H1 2025": half(A125, H125, r"4\.01"),
     "H1 2026": half(A126, H126, r"3\.97")}
WANT = {"H1 2022": ([16077, 13774], [2393, 2276], [3.24, 2.92], [2578, 2136]), "H1 2023": ([17633, 16077], [3148, 2393], [3.64, 3.24], [2681, 2578]),
        "H1 2024": ([18173, 17633], [3199, 3148], [4.01, 3.64], [3095, 2681]), "H1 2025": ([19336, 18173], [3456, 3199], [3.97, 4.01], [2944, 3095]),
        "H1 2026": ([21226, 19336], [3819, 3456], [4.79, 3.97], [3755, 2944])}
for k, w in WANT.items():
    assert tuple(R[k][x] for x in ("sales", "ebita", "eps", "cf")) == w, (k, R[k])
qs = lambda y, q, m, o, r, on="on a reported basis": f"{y} Q{q} revenues were €{m:,} million, up +{o}% organic and up +{r}% {on}"
# (quarter, document, what, results on hand, further sources, reported and organic growth as stated, sales, sentences, next print, the sentence naming its day)
WHAT = [
    ("Q4 2021", E21, "annual results", "FY 2021", [A21], 11.0, 6.9, 7910, qs(2021, 4, 7910, 6.9, "11.0"), "Q1 2022 print (first-quarter revenue, 27 April)", "Q1 2022 Revenues will be presented on April 27, 2022"),
    ("Q1 2022", S122, "first-quarter revenue", "FY 2021", [], 15.9, 9.8, 7566, qs(2022, 1, 7566, 9.8, 15.9), "Q2 2022 print (first-half results, 28 July)", "The 2022 Half-Year Results will be presented on July 28, 2022"),
    ("Q2 2022", H122, "first-half results", "H1 2022", [A122], 17.4, 10.3, 8511, qs(2022, 2, 8511, 10.3, 17.4), "Q3 2022 print (third-quarter revenue, 27 October)", "Q3 2022 Revenues will be presented on October 27, 2022"),
    ("Q3 2022", S322, "third-quarter revenue", "H1 2022", [], 21.6, 12.1, 8779, "2022 Q3 revenues were €8,779 million, up +12.1% organic", "Q4 2022 print (annual results, 16 February)", "The 2022 Full Year Results will be presented on February 16, 2023"),
    ("Q4 2022", E22, "annual results", "FY 2022", [A22], 17.8, 16.0, 9320, qs(2022, 4, 9320, "16.0", 17.8), "Q1 2023 print (first-quarter revenue, 27 April)", "Q1 2023 Revenues will be presented on April 27, 2023"),
    ("Q1 2023", S123, "first-quarter revenue", "FY 2022", [], 12.3, 15.8, 8493, qs(2023, 1, 8493, 15.8, 12.3), "Q2 2023 print (first-half results, 27 July)", "The 2023 Half-Year Results will be presented on July 27, 2023"),
    ("Q2 2023", H123, "first-half results", "H1 2023", [A123], 7.4, 14.8, 9140, qs(2023, 2, 9140, 14.8, 7.4), "Q3 2023 print (third-quarter revenue, 26 October)", "Q3 2023 Revenues will be presented on October 26, 2023"),
    ("Q3 2023", S323, "third-quarter revenue", "H1 2023", [], 0.1, 11.5, 8789, None, "Q4 2023 print (annual results, 15 February)", "The 2023 Full Year Results will be presented on February 15, 2024"),
    ("Q4 2023", E23, "annual results", "FY 2023", [A23], 1.7, 9.1, 9480, qs(2023, 4, 9480, 9.1, 1.7), "Q1 2024 print (first-quarter revenue, 25 April)", "Q1 2024 Revenues will be presented on April 25, 2024"),
    ("Q1 2024", S124, "first-quarter revenue", "FY 2023", [], 1.3, 5.3, 8606, qs(2024, 1, 8606, 5.3, 1.3), "Q2 2024 print (first-half results, 31 July)", "The 2024 Half-Year Results will be presented on July 31, 2024"),
    ("Q2 2024", H124, "first-half results", "H1 2024", [A124], 4.7, 7.1, 9567, qs(2024, 2, 9567, 7.1, 4.7), "Q3 2024 print (third-quarter revenue, 30 October)", "Q3 2024 Revenues will be presented on October 30, 2024"),
    ("Q3 2024", S324, "third-quarter revenue", "H1 2024", [], 5.9, 8.0, 9311, qs(2024, 3, 9311, "8.0", 5.9), "Q4 2024 print (annual results, 20 February)", "The 2024 Full Year Results will be presented on February 20, 2025"),
    ("Q4 2024", E24, "annual results", "FY 2024", [A24], 12.5, 12.5, 10669, qs(2024, 4, 10669, 12.5, 12.5), "Q1 2025 print (first-quarter revenue, 29 April)", "Q1 2025 Revenues will be presented on April 29, 2025"),
    ("Q1 2025", S125, "first-quarter revenue", "FY 2024", [], 8.4, 7.4, 9325, qs(2025, 1, 9325, 7.4, 8.4), "Q2 2025 print (first-half results, 31 July)", "The 2025 Half-Year Results will be presented on July 31, 2025"),
    ("Q2 2025", H125, "first-half results", "H1 2025", [A125], 4.6, 8.3, 10011, qs(2025, 2, 10011, 8.3, 4.6), "Q3 2025 print (third-quarter revenue, 30 October)", "Q3 2025 Revenues will be presented on October 30, 2025"),
    ("Q3 2025", S325, "third-quarter revenue", "H1 2025", [], 4.4, 9.0, 9721, qs(2025, 3, 9721, "9.0", 4.4), "Q4 2025 print (annual results, 26 February)", "The 2025 Full Year Results will be presented on February 26, 2026"),
    ("Q4 2025", E25, "annual results", "FY 2025", [A25, REC], 4.0, 10.7, 11095, qs(2025, 4, 11095, 10.7, "4.0"), "Q1 2026 print (first-quarter revenue, 30 April)", "Q1 2026 Revenues will be presented on April 30, 2026"),
    ("Q1 2026", S126, "first-quarter revenue", "FY 2025", [], 4.7, 11.2, 9767, qs(2026, 1, 9767, 11.2, 4.7), "Q2 2026 print (first-half results, 30 July)", "The 2026 Half-Year Results will be presented on July 30, 2026"),
    ("Q2 2026", H126, "first-half results", "H1 2026", [A126], 14.5, 16.5, 11459, qs(2026, 2, 11459, 16.5, 14.5), "Q3 2026 print (third-quarter revenue, 29 October)", "Q3 2026 Revenues will be presented on October 29, 2026"),
    ("Q3 2026", S326, "third-quarter revenue", "H1 2026", [], 17.9, 16.9, 11460, qs(2026, 3, 11460, 16.9, 17.9), "Q4 2026 print (annual results, 18 February)", "The 2026 Full Year Results will be presented on February 18, 2027")]
HOW = {y: f"FY{y % 100} is the company's own adjusted EPS (€{Y[y]['basic'][0]:.2f} a basic share, against €{REPD[y]:.2f} diluted as reported): without restructuring costs and other operating items"
       + (" such as the losses on the exit from Russia" if y == 2022 else " and without the write-down of its investment in Uplight" if y in (2024, 2025) else "") for y in YEARS}
prior, NEWP = P.prior, []
for quarter, f, what, per, also, rep_, org, s, says, nextp, nq in WHAT:
    for x in (says, nq):
        if x:
            quote(f, x)
    if quarter == "Q3 2023":                       # the sentence's font is broken in the file: the figures come from the table of regions
        x = grab(f, r"Total Group \| (?=8,789)# \| # \| #")
        assert x == [8789, rep_, org], x
    if quarter == "Q3 2022":
        quote(f, "+21.6%")
    s, s0 = float(s), float(prior[f"{quarter[:3]}{int(quarter[3:]) - 1}"])
    prior[quarter] = s
    assert abs(rep_ - (s / s0 - 1) * 100) < 0.11, (quarter, rep_, s, s0)
    r, day = R[per], PUB(f)
    m = [r["ebita"][i] / r["sales"][i] * 100 for i in (0, 1)]
    p = {"quarter": quarter, "fy": int(quarter[3:]), "q": int(quarter[1]), "published": day, "source": SID[f], "also": [SID[x] for x in also],
         "release": f"{P.MON[int(day[5:7]) - 1]} {int(day[8:])}, {what}", "release_time": SRC[SID[f]]["filed"], "raw": {"rev_m": s, "rev_prior_m": s0, "results": r},
         "sales_b": round(s / 1000, 4), "sales_pct": rep_, "org_pct": org,
         "fwd_note": f"organic sales {org:+.1f}% in the quarter as stated (comparable structure and exchange rates); {rep_:+.1f}% as reported", "period": per,
         "results_new": "results" in what, "ebita_margin": round(m[0], 2), "ebita_margin_bp": round((m[0] - m[1]) * 100, 1), "eps": r["eps"][0], "eps_prior": r["eps"][1],
         "eps_pct": pct(*r["eps"]), "cf_m": r["cf"][0], "cf_prior_m": r["cf"][1], "cf_pct": pct(*r["cf"]), "next_print": nextp}
    if what == "annual results":
        fy = p["fy"]
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": Y[fy]["dil"][0], "revenue_eur_b": round(Y[fy]["sales"][0] / 1000, 4), "shares_m": round(SHD[fy], 3),
                          **P.actuals(fy), "normalization_note": HOW[fy]}
        if fy == 2025:
            p["fy_actual"]["groups_basis"] = NEWV[-1]["groups_basis"]
    NEWP.append(p)
for y in YEARS:                                    # the four quarters add up to the year
    assert abs(sum(prior[f"Q{q} {y}"] for q in (1, 2, 3, 4)) - Y[y]["sales"][0]) <= 1.5, y
_h = [grab(REC, r"Total Group \| " + " \\| ".join(["#"] * 15))[i] for i in (5, 6, 7, 8, 10, 11, 12, 13)]      # the recast leaves every group total as it was
assert _h == [prior[f"Q{q} {y}"] for y in (2024, 2025) for q in (1, 2, 3, 4)], _h

# ══════════════════════════════════════════════════════════════════
# 5. Objectives: organic sales as a range, the adjusted EBITA margin in points against the year before on an organic basis, as before
# ══════════════════════════════════════════════════════════════════
NEWG = P.NEWG
del NEWG[:]
guide, up = P.guide, Q.up
adjm = {y: grab(YEARS[y][0], r"Adjusted EBITA \| # \| #")[1] for y in YEARS}
assert adjm == {2021: 4987, 2022: 6017, 2023: 6412, 2024: 7083, 2025: 7520}, adjm
G.adjm.update(adjm)
B = {y + 1: G.mb(y, YEARS[y][0]) for y in YEARS}
assert [B[y][0] for y in range(2022, 2027)] == [17.25, 17.61, 17.86, 18.56, 18.73], B
SIGN = lambda lo, hi: f"Revenue growth of +{lo}% to +{hi}% organic"
BPS = lambda lo, hi: f"Adjusted EBITA margin up +{lo}bps to +{hi}bps organic"
for f, y, what, (a, b), (c, d) in (
        (E21, 2022, "annual results release 2021", (7, 9), (30, 60)), (S122, 2022, "first-quarter 2022 revenue release", (7, 9), (30, 60)), (H122, 2022, "first-half 2022 results release", (9, 11), (30, 60)),
        (S322, 2022, "third-quarter 2022 revenue release", (9, 11), (30, 60)), (E22, 2023, "annual results release 2022", (9, 11), (50, 80)), (S123, 2023, "first-quarter 2023 revenue release", (10, 13), (100, 130)),
        (H123, 2023, "first-half 2023 results release", (11, 13), (120, 150)), (S323, 2023, "third-quarter 2023 revenue release", (11, 13), (120, 150)), (E23, 2024, "annual results release 2023", (6, 8), (40, 60)),
        (S124, 2024, "first-quarter 2024 revenue release", (6, 8), (40, 60)), (H124, 2024, "first-half 2024 results release", (6, 8), (60, 80)), (S324, 2024, "third-quarter 2024 revenue release", (6, 8), (60, 80)),
        (E24, 2025, "annual results release 2024", (7, 10), (50, 80)), (S125, 2025, "first-quarter 2025 revenue release", (7, 10), (50, 80)), (H125, 2025, "first-half 2025 results release", (7, 10), (50, 80)),
        (S325, 2025, "third-quarter 2025 revenue release", (7, 10), (50, 80)), (E25, 2026, "annual results release 2025", (7, 10), (50, 80)), (S126, 2026, "first-quarter 2026 revenue release", (7, 10), (50, 80)),
        (H126, 2026, "first-half 2026 results release", (10, 13), (70, 100)), (S326, 2026, "third-quarter 2026 revenue release", (12, 14), (100, 120))):
    guide(y, f, what, SIGN(a, b) + " […] " + BPS(c, d), org=[float(a), float(b)], margin=up(B[y], c / 100, d / 100), base=B[y])
NEWG = list(NEWG)
NEWD = [{"published": PUB(YEARS[y][0]), "source": SID[YEARS[y][0]], "annual": P.DV[y], "note": f"the dividend for {y} proposed to the shareholders"} for y in YEARS]

# ══════════════════════════════════════════════════════════════════
# 6. Dated notes (display only) and the theme readings
# ══════════════════════════════════════════════════════════════════
del P.NEWN[:]
note = P.note
ni = lambda y: f"{y} net income (€{Y[y]['ni'][0]:,.0f}M)"
used = lambda y: f"the EPS used here, €{Y[y]['basic'][0]:.2f}, is the company's adjusted figure without them (€{REPD[y]:.2f} diluted as reported)"
note("impairment", E21, f"{ni(2021)} is after €225M of restructuring costs and €21M of other operating costs; {used(2021)}", "Restructuring costs (421) (225)", "Other operating income & expenses (210) (21)")
note("ige", E21, "The rest of IGE+XAO (software for electrical design, 83.93% held) is to be merged into Schneider Electric, five of its shares for three; subject to both shareholders' meetings in May 2022",
     "the Group now holds 83.93% of the", "the merger parity of 5 Schneider Electric shares for 3")
note("rib", E21, "Schneider Electric owns 100% of RIB Software (construction software) since December 2021; it is consolidated since July 2020", "and the Group now owns 100% of the shares")
note("osisoft", E21, "OSIsoft (bought by AVEVA) is consolidated from March 2021: organic growth leaves it out for its first twelve months, reported growth holds it",
     "the 2021 acquisition of ETAP, and the acquisition of OSIsoft by AVEVA")
note("software", E21, "ETAP (design of power networks) is consolidated from July 2021: organic growth leaves it out for its first twelve months, reported growth holds it; two small U.S. firms, Qmerit and "
     "EnergySage, were bought in December 2021", "controlling stakes in the following U.S. based companies:")
note("india", E21, "Larsen & Toubro's electrical and automation business, consolidated from September 2020, now counts in organic growth", "Larsen & Toubro E&A")
note("disposal", E21, "Of the €1.5bn to €2.0bn of sales under review €0.8bn is addressed; the programme is to end by the end of 2022", "addressed revenues of €0.8 billion thus far")
note("buyback", E21, "€577M of the share buyback programme of €1.5bn to €2.0bn is done; the rest is to follow in 2022 once the shareholders raise the cap on the price", "5.9 million shares for €577 million",
     "The Group remains committed to the completion of the existing €1.5 billion to €2.0 billion program by the end")
note("russia", S122, "Pending: the Russian business (about 2% of sales) is to be sold to its local managers; the company expects to write off up to €300M of net book value and to book a currency reversal of about "
     "€120M; in no figure here", "it has signed a Letter of", "approximately 2% of its sales from Russia", "to write-off up to €300 million of net book value")
note("russia", RUS, "Pending: the sale of the Russian business (about 2% of sales) to its local managers was signed on 3 July 2022; the company expects to write off up to €300M of net book value; in no figure here",
     "has signed on July 3rd, 2022 a binding agreement", "to write-off up to €300 million of net book value")
note("antitrust", OBJ, "The French competition authority objects to the company's pricing with its distributors in France (statement of objections of 4 July 2022); the company disagrees; no amount named",
     "On July 4, 2022, Schneider Electric received a statement of objections")
note("ige", A122, "IGE+XAO (software for electrical design) has been merged into Schneider Electric, five of its shares for three; the shareholders approved it in May 2022",
     "approved the merger of IGE+XAO into Schneider Electric, on the basis of an exchange ratio of 5", "The merger leading to the dissolution without liquidation of IGE+XAO was effective on")
note("russia", H122, "The Russian business is still to be sold; €220M of its net book value is written off in first-half 2022, outside the company's adjusted EPS used here", "initial -€220 million write-off of net book value on Russia operations")
note("disposal", H122, "Of the €1.5bn to €2.0bn of sales under review €1.1bn is addressed; the sale of Eurotherm (temperature controls) is signed", "the Group has cumulatively addressed revenues of €1.1 billion",
     "the Group signed an agreement for the disposal of its Eurotherm business unit")
note("buyback", H122, "€797M of the share buyback programme of €1.5bn to €2.0bn is done, €219M of it in 2022", "7.6 million shares for €797 million", "1.7 million shares for €219 million")
note("aveva", AV1, "The company considers an offer for the shares of AVEVA (majority-owned and consolidated) that it does not own; no terms yet", "it is considering a possible offer for the entire issued")
note("aveva", AV2, "Pending: a firm cash offer of 3,100 pence a share for the part of AVEVA (majority-owned and consolidated) that the company does not own; in no figure here", "Offer price of 3,100 pence per share in cash")
note("antitrust", INVE, "A French investigating judge has charged the company over its sales through distributors and asks for guarantees of €100M (€80M of it in cash in January 2023); the company disagrees",
     "decided to indict Schneider Electric", "bank guarantee of €20 million and a cash guarantee of €80 million")
note("russia", S322, "The sale of the Russian business closed on 27 September 2022; it leaves the accounts from the fourth quarter and organic growth leaves it out for a year", "Starting Q4 2022 Schneider Electric",
     "on September 27 all closing conditions were met")
note("disposal", S322, "The review of €1.5bn to €2.0bn of sales has reached its range (€1.5bn addressed); the sale of Telemecanique Sensors for €723M is agreed", "program, by the end of 2022. The disposal program has now reached the targeted range",
     "The all-cash transaction values Telemecanique Sensors at €723 million")
note("aveva", AV3, "Pending: the cash offer for the rest of AVEVA (majority-owned and consolidated) is raised to 3,225 pence a share, final; in no figure here", "final cash offer of 3,225 pence per AVEVA share")
note("aveva", AV4, "Pending: AVEVA's shareholders approved the cash offer of 3,225 pence a share on 25 November 2022; closing expected in the first quarter of 2023; in no figure here",
     "voted to approve the previously announced increased and", "currently expected to close in Q1 2023")
note("aveva", AV5, "The purchase of the rest of AVEVA closed on 18 January 2023: Schneider Electric owns 100%; sales and EBITA held all of AVEVA before", "the transaction has now been completed")
note("impairment", E22, f"{ni(2022)} is after €227M of restructuring costs and €433M of other operating costs, €287M of it on the exit from Russia; {used(2022)}", "Restructuring costs (225) (227)",
     "Other operating income & expenses (21) (433)", "consisting of -€287 million losses", "in relation to the exit from Russia (mostly write-off of net book value)")
note("aveva", E22, "Year-end 2022 net debt of €11,225M holds a commitment of about €4.6bn for the rest of AVEVA, bought in January 2023; without such commitments it is €6,477M",
     "a technical adjustment of €4.6 billion to reflect the commitment to", "would result in a net debt of €6,477 million")
note("disposal", E22, "The review of less strategic businesses is complete (€1.7bn of sales); the sales of Telemecanique Sensors and Gutor are still to close", "addressing revenues of €1.7 billion by the end of the")
note("buyback", E22, "€797M of the share buyback programme of €1.5bn to €2.0bn is done; it paused in the second half of 2022 because of the offer for AVEVA", "7.6 million shares for €797 million")
note("buyback", H123, "The share buyback started again in June 2023; €905M of the programme of €1.5bn to €2.0bn is done", "has bought back 8.3 million shares for €905 million")
note("disposal", GUT, "The sale of Gutor (industrial power supplies) closed on 1 August 2023; the sale of Telemecanique Sensors for €723M is still to close", "The transaction closed on August 1, 2023")
note("buyback", S323, "The share buyback programme of €1.5bn to €2.0bn has reached its range (12.1 million shares since 2019)", "Schneider Electric has now achieved the targeted range for the buyback")
note("disposal", TEL, "The sale of Telemecanique Sensors for €723M closed on 31 October 2023; organic growth leaves it out", "Telemecanique Sensors at €723 million", "It closed on October 31, 2023")
note("ecoact", ECO, "The purchase of EcoAct (climate consulting) closed in early November 2023; it goes to Energy Management; no price given", "it has finalized the acquisition of EcoAct SAS")
note("convertible", OC23, "Bonds of €650M due 2030, convertible into shares, were placed on 20 November 2023, beside those due 2026", "due 2030 for a nominal amount of €650 million")
note("impairment", E23, f"{ni(2023)} is after €147M of restructuring costs and includes €98M of other operating income, gains on business sales above all; {used(2023)}", "Restructuring costs (227) (147)",
     "Other operating income & expenses (433) 98", "+€98m in 2023, consisting mainly of +€265m gains on")
note("aveva", E23, "Net debt fell to €9,367M in 2023, with the rest of AVEVA paid for", "2023 amounted to €9,367 million (down from €11,225")
note("software", E23, "The other 20% of ETAP (design of power networks, consolidated) was bought on 23 January 2024", "On January 23, 2024, the Group purchased the remaining 20% minority interests of ETAP in")
note("buyback", E23, "€0.7bn of shares were bought back in 2023; the programme of 2019 has reached its range", "to fulfill the 2022 dividend and payment of -€0.7")
note("bentley", BEN1, "The company confirms early talks with Bentley Systems (engineering software) about a possible transaction; nothing agreed", "it has been holding discussions with Bentley Systems")
note("bentley", BEN2, "The talks with Bentley Systems (engineering software) have ended without a transaction", "Those discussions are now mutually terminated")
note("convertible", OC24, "Bonds of €750M due 2031, convertible into shares, were placed on 25 June 2024, and most of those due 2026 are bought back", "due 2031 for a nominal amount of €750 million")
note("planon", H124, "Pending: an agreement of 30 July 2024 to raise the stake in Planon (building management software) from 25% to 80%; in no figure here", "signed an agreement to increase its ownership of Planon to a",
     "controlling stake of 80%")
note("motivair", MOT1, "Pending: an agreement to buy 75% of Motivair (liquid cooling for data centres); in no figure here", "to acquire a controlling interest in Motivair Corporation")
note("motivair", S324, "Pending: an agreement to buy 75% of Motivair (liquid cooling for data centres) for $850M, the rest expected in 2028; in no figure here", "will acquire an initial 75% controlling interest in",
     "an all-cash consideration of $850 million")
note("planon", S324, "The stake in Planon (building management software) rose from 25% to 80% on 28 October 2024; it is to be consolidated in Energy Management", "was completed on October 28, 2024")
note("antitrust", S324, "The French competition authority has fined the company €207M over its sales through distributors in France (29 October 2024); the company disagrees and may appeal",
     "Schneider Electric for a €207 million penalty")
note("leadership", CEO, "The board has made Olivier Blum chief executive, as announced on 4 November 2024", "to appoint Olivier Blum as Chief Executive Officer")
note("impairment", E24, f"{ni(2024)} is after €141M of restructuring costs, €87M of other operating costs, a provision for the French fine among them, and a €220M write-down of the investment in Uplight; {used(2024)}",
     "Restructuring costs (147) (141)", "Other operating income & expenses 98 (87)", "provision in respect of the French Competition Authority", "of -€220m against the carrying value of its investment in")
note("planon", E24, "Planon (building management software, 80% owned) is consolidated from November 2024: organic growth leaves it out for its first twelve months, reported growth holds it", "carrying value of the initial investment in Planon.")
note("buyback", E24, "€0.3bn of shares were bought back in 2024", "payment of -€0.3 billion in relation to share buyback")
note("motivair", MOT2, "The purchase of 75% of Motivair (liquid cooling for data centres) has closed (announced on 28 February 2025); in no figure here", "has acquired an initial 75% controlling interest in")
note("motivair", S125, "Motivair (liquid cooling for data centres, 75% owned) is consolidated from March 2025: organic growth leaves it out for its first twelve months, reported growth holds it",
     "acquire a controlling interest in Motivair Corporation")
note("starcharge", S125, "A European joint venture with StarCharge (charging of electric vehicles) closed on 1 April 2025, majority-owned and consolidated in Energy Management", "market was completed on April 1, 2025")
note("india", IND1, "Pending: an agreement to buy the other 35% of Schneider Electric India (consolidated) from Temasek for €5.5bn in cash; in no figure here", "will acquire the remaining 35% of SEIPL for an",
     "all-cash consideration of €5.5 billion")
note("antitrust", H125, "The French fine of €207M over sales through distributors was paid in the first half of 2025", "in H1 the Group paid a fine of -€207 million")
note("convertible", OC25, "Bonds of €750M due 2033, convertible into shares, were placed on 16 September 2025, beside those due 2030 and 2031", "due 2033 for a nominal amount of €750 million")
note("buyback", CMD25, "A new share buyback programme of €2.5bn to €3.5bn is announced, beside sales of businesses with €1.0bn to €1.5bn of sales", "Share buyback program of €2.5bn - €3.5bn", "disposal program of €1.0bn to €1.5bn in revenues announced")
note("india", IND2, "The purchase of the other 35% of Schneider Electric India (consolidated) from Temasek for €5.5bn has closed (announced on 18 December 2025); in no figure here",
     "acquire the remaining 35% of Schneider Electric India Private Limited")
note("impairment", E25, f"{ni(2025)} is after €287M of restructuring costs, €77M of other operating costs and €388M of write-downs, mostly of the investment in Uplight; {used(2025)}",
     "Other operating income & expenses (87) (77)", "Impairment of investment in associates was -€388m in FY25", "Restructuring costs were -€287m in FY25")
note("india", E25, "Net debt rose to €13,721M in 2025, after €5.5bn for the other 35% of Schneider Electric India; its profit now belongs wholly to the shareholders", "€13,721 million (up from €8,147 million",
     "which -€5.5 billion relating to the purchase of the remaining minority interests in SEIPL")
note("buyback", S126, "The share buyback programme of €2.5bn to €3.5bn by the end of 2030 started on 9 March 2026; €110M is done", "€2.5 billion to €3.5 billion cumulatively by the end of 2030", "0.4 million shares for €110 million")
note("convertible", OC26, "Bonds of €850M due 2034, convertible into shares, were placed on 4 June 2026, with an offer to buy back those due 2030", "due 2034 for a nominal amount of €850 million")
note("cognite", COG, "Pending: an agreement to buy Cognite (industrial data and AI software) for $3.1bn in cash; in no figure here", "all-cash transaction valued at $3.1 billion")
note("buyback", H126, "€310M of the €600M of shares to be bought back by November 2026 is done", "amount of €600 million, to be completed by November 2026", "shares for €310 million")
note("shelly", SHE, "Pending: a cash offer of €70 a share for Shelly Group (smart-building devices), about €1.2bn; in no figure here", "The all-cash offer will be made at €70 per share", "valued at €1.2 bn")
note("ptc", PTC, "Pending: an agreement of 5 October 2026 to buy PTC (engineering software) for about €22bn in cash, to be paid with €5bn to €6bn of new shares and €16bn to €17bn of debt; in no figure here",
     "The total cash consideration of approximately €22 billion", "an equity issuance of approximately €5 to 6 billion", "approximately €16 to 17 billion")
note("buyback", S326, "€497M of the €600M of shares to be bought back by November 2026 is done; the programme of €2.5bn to €3.5bn by 2030 is to pause in 2027 and 2028", "million shares for €497 million",
     "The Group expects a pause in 2027 and 2028 with")
note("ptc", CAP, "Pending: the purchase of PTC (engineering software, about €22bn in cash, expected by the third quarter of 2027). 25 million new shares, about 4.3% of the capital, were placed at €240 on 20 October 2026 "
     "to pay part of it; in no figure here", "has successfully placed 25,000,000 new ordinary shares", "Completion of the Acquisition is expected by Q3 2027")
note("ptc", BEUR, "Pending: the purchase of PTC (engineering software, about €22bn in cash). 25 million new shares (€6.0bn, about 4.3% of the capital) and €6.0bn of bonds are placed to pay part of it; in no figure here",
     "launched on October 26, 2026, a €6.0 billion", "€6.0 billion capital increase through an Accelerated Bookbuild Offering")
note("ptc", BUSD, "Pending: the purchase of PTC (engineering software, about €22bn in cash). 25 million new shares (€6.0bn, about 4.3% of the capital), €6.0bn of euro bonds and $10bn of dollar bonds are placed to pay for it; "
     "in no figure here", "priced on November 17, 2026 a US$ 10 billion")
note("shelly", SHE2, "Pending: the cash offer of €70 a share for Shelly Group (smart-building devices), about €1.2bn, is open from 8 December 2026 until 8 February 2027; in no figure here",
     "The acceptance period opens today and ends on 8 February 2027")
NEWN = list(P.NEWN)

del Q.READS[:]
read, READS = Q.read, Q.READS
THEMES = ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")
SAYS = {
    2021: dict(cloud=("names cloud and service providers as customers whose data centres the company equips, and the cloud in its risk factors as a driver of digitalization, not as a substitute for its electrical equipment",
                      ("Cloud et prestataires de services : nous fournissons des", "de mobilité, aux côtés du cloud, de la détection omniprésente,")),
               shop=("names electronic commerce as something its supply chain prepares for, and in no risk factor", ("Préparation pour le commerce électronique : une chaîne",)),
               et=("says that the energy transition needs power networks, with oil and gas as one customer group", ("La transition énergétique ne peut avoir lieu sans réseaux électriques",)),
               ev=("names the charging of electric vehicles among the uses of its power networks", ("recharge des véhicules électriques, d’énergies renouvelables, de",)),
               ai=("does not name generative AI; artificial intelligence is a tool in its own offers", ("à l’apprentissage automatique et à l’intelligence artificielle",))),
    2022: dict(cloud=("names cloud and service providers as customers whose data centres the company equips, and the cloud in its risk factors as a driver of digitalization, not as a substitute for its electrical equipment",
                      ("Cloud et prestataires de services : Les centres de", "principaux accélérateurs de mobilité, aux côtés du cloud, de la")),
               shop=("names electronic commerce only in a director's career", ("plateforme de commerce électronique, en qualité de Directrice",)),
               et=("calls faster energy transition its purpose, with oil and gas as one customer group", ("Accélérer la transition énergétique n’a jamais eu autant de sens.",)),
               ev=("names the charging of electric vehicles among the uses of its power networks", ("recharge des véhicules électriques, d’énergies renouvelables, de",)),
               ai=("names generative AI only as the business of a proposed director's firm, in no risk factor", ("fondateur et Directeur général de Typeface AI, une société d’IA générative",))),
    2023: dict(cloud=("names cloud and service providers as customers whose data centres the company equips", ("Cloud et prestataires de services : Les centres de",)),
               shop=("names electronic commerce in its training on competition law, and in no risk factor as a threat", ("distribution, au commerce électronique et aux fusions et acquisitions.",)),
               et=("speaks of speeding up the energy transition, with oil and gas as one customer group", ("tous contribuant ainsi à l’accélération de la transition énergétique",)),
               ev=("names the charging of electric vehicles among the needs its projects serve", ("infrastructures de recharge de véhicules électriques.",)),
               ai=None),
    2024: dict(cloud=("names cloud and service providers as customers whose data centres the company equips", ("Cloud et prestataires de services : Les data centers",)),
               shop=("names electronic commerce among data uses and in its training on competition law, and in no risk factor as a threat", ("distribution, au commerce électronique, et aux fusions et",)),
               et=("says that it plays a key part in the energy transition, with oil and gas as one customer group", ("crucial dans la transition énergétique mondiale en fournissant",)),
               ev=("names a planned joint venture with StarCharge, a maker of charging stations", ("StarCharge) ;",)),
               ai=None),
    2025: dict(cloud=("names cloud and service providers as customers whose data centres the company equips", ("Cloud et prestataires de services. Les centres de données continueront d’être",)),
               shop=("names electronic commerce as one sales channel for homes and in its training on competition law, and in no risk factor as a threat", ("(B2C, bricolage, e-commerce)", "distribution, au commerce électronique, et aux fusions et")),
               et=("says that it leads the energy transition, with oil and gas as one customer group", ("révolutionnaires, nous menons la transition énergétique",)),
               ev=("counts charging of electric vehicles among its offers for homes", ("recharge des véhicules électriques, le stockage et les panneaux",)),
               ai=None)}
AIRISK = ("names 'Évolutions technologiques (IA générative)' (translation: technological change, generative AI) as a risk factor: a lack of AI in the company's offers could put it at a disadvantage in its market. It "
          "does not say that AI replaces its products, which are electrical equipment for the greater part")
for y, f in RD.items():
    low, s = P.text(f).lower(), SAYS[y]
    the = "the " + DOC[y] + " "
    read("CLOUD", f, the + s["cloud"][0], "cloud, informatique en nuage", *s["cloud"][1])
    read("ECOMMERCE", f, "ECOMMERCE to physical shops and consumer distribution; " + the + s["shop"][0], "e-commerce, commerce électronique, commerce en ligne, Amazon", *s["shop"][1])
    count = lambda *ws: sum(low.count(w) for w in ws)
    st = count("streaming", "télévision payante")
    assert st == {2021: 0, 2022: 0, 2023: 0, 2024: 2, 2025: 1}[y], (y, st)
    read("STREAMING", f, "STREAMING to television networks and pay-TV, which the company does not run" + ("; " + the + "names video streaming only as a use that fills data centres" if st else ""),
         "streaming, télévision payante", *({2024: ("streaming vidéo, aux jeux vidéo et au minage de crypto-monnaies.",), 2025: ("du streaming et du jeu vidéo, à l’essor de la blockchain et",)}.get(y, ())))
    read("ENERGY_TRANSITION", f, "ENERGY_TRANSITION to oil, gas and coal reserves and refining; " + the + s["et"][0], "transition énergétique, énergies renouvelables, pétrole, charbon", *s["et"][1])
    read("EV", f, "EV to combustion powertrains, auto parts and fuel retail, none of which the company sells; " + the + s["ev"][0], "véhicule électrique, mobilité électrique, recharge", *s["ev"][1])
    cr = count("crypto", "bitcoin", "blockchain")
    assert (cr == 0) == (y <= 2023), (y, cr)
    read("CRYPTO", f, "CRYPTO to payment networks, banks and exchanges, none of which the company runs; " + the + ("does not name it" if not cr else "names cryptocurrencies and blockchain only as uses that fill data centres"
                                                                                                                 if y == 2024 else "names blockchain only as a use that fills data centres and as a tool"),
         "crypto, blockchain, bitcoin, monnaie virtuelle", *({2024: ("streaming vidéo, aux jeux vidéo et au minage de crypto-monnaies.",), 2025: ("automatismes et la blockchain pour",)}.get(y, ())))
    if y <= 2022:
        assert count("ia générative", "chatgpt", "genia") == (0 if y == 2021 else 1), y
        read("GENAI", f, "GENAI to software seats, IT services and other work sold by the hour; " + the + s["ai"][0], "IA générative, intelligence artificielle générative, ChatGPT, LLM", *s["ai"][1])
    else:
        read("GENAI", f, "GENAI to software seats, IT services and other work sold by the hour; " + the + AIRISK, "IA générative, intelligence artificielle générative, ChatGPT, LLM",
             "2.1 Évolutions technologiques (IA générative)", "entravant sa capacité à rester compétitif." if y != 2024 else "rester compétitif.")
    assert not any(w in low for w in ("glp-1", "obésité", "amaigrissant", "sémaglutide")), y
    read("GLP1", f, "GLP1 to food, drinks and medical devices, none of which the company sells; " + the + "does not name such drugs", "GLP-1, obésité, amaigrissant, sémaglutide")

# ══════════════════════════════════════════════════════════════════
# 7. The closes as traded against the prices the company prints (Euronext Paris)
# ══════════════════════════════════════════════════════════════════
PB = {}
for y, f in RD.items():
    hi, lo, cl = (P.fr(f, rx + r" \| # \| #")[0] for rx in ("• plus haut", "• plus bas", r"Dernier cours de l’année \(en euros\)"))
    dd = [d for d in P.DAYS if d[:4] == str(y)]
    have = [max(P.PX[d][0] for d in dd), min(P.PX[d][1] for d in dd), P.PX[dd[-1]][2]]
    PB[str(y)] = {"source": SID[f], "high_low_close": [hi, lo, cl]}
    assert all(abs(a - b) < 0.0151 for a, b in zip(have, [hi, lo, cl])), (y, have, hi, lo, cl)
# 2026: the close the company prints for the day before its capital increase
quote(CAP, "to the last closing price of the Company shares (€252.60) prior to the announcement")
assert abs(P.PX["2026-10-19"][2] - 252.60) < 0.0151, P.PX["2026-10-19"]

NEW = {k: v for k, v in SRC.items() if k not in OLD_IDS}
F["_doc"] = BASE["_doc"].replace("2008-2021, generated by retro/generators/su/gen_su.py, gen_su_2010.py, gen_su_2014.py and gen_su_2018.py",
                                 "2008-2026, generated by retro/generators/su/gen_su.py, gen_su_2010.py, gen_su_2014.py, gen_su_2018.py and gen_su_2022.py")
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
    assert (days == sorted(days) or k == "notes") and "2021-12-31" < min(x["published"] for x in F[k][len(BASE[k]):]) and max(days) < "2026-12-19", k

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in P.CHECKLIST.values())
if CHECK:
    same = open(OUT, encoding="utf-8").read() == out
    print("identical" if same else "DIFFERS", n, "strings")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_su_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(P.CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", n, "strings")
