#!/usr/bin/env python3
"""
Extend retro/facts/ADS.json (adidas AG, Xetra: ADS, euros) to 2014-2017 from the documents' converted text.

    python3 retro/generators/ads/fetch_ads.py DIR
    python3 -I retro/generators/ads/gen_ads_2014.py DIR [--check]

It runs gen_ads_2010.py (which runs gen_ads.py) into a scratch file, appends the later sources, vintages, prints, outlooks and notes, and asserts that
every earlier fact is unchanged. Every figure is read by a pattern in its own document; every quotation is asserted and listed for verbatim.py.
Every results release and every release that changed an outlook was reached, so nothing is added to 'unreached_prints'.
"""
import json
import os
import re
import runpy
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
D, CHECK = sys.argv[1], "--check" in sys.argv
_tmp = os.path.join(tempfile.mkdtemp(), "ADS2010.json")
os.environ["ADS_OUT_2010"] = _tmp
sys.argv = [os.path.join(HERE, "gen_ads_2010.py"), D]
G = runpy.run_path(sys.argv[0])
G = {**G["G"], **G}      # with the names of gen_ads.py
OUT = os.environ.get("ADS_OUT_2014") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), "retro", "facts", "ADS.json")      # gen_ads_2018.py builds on this sheet
quote, grab, source, nxt, pct, text, SID, PUB = (G[k] for k in ("quote", "grab", "source", "nxt", "pct", "text", "SID", "PUB"))
F, BASE, NEXT = G["F"], json.load(open(_tmp, encoding="utf-8")), G["NEXT"]
MON = G["MON"]
LONG = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

# ══════════════════════════════════════════════════════════════════
# 1. Sources, in the order of their release: each counts from the trading day after it. Each release prints its own date, which is asserted
# ══════════════════════════════════════════════════════════════════
DAY = {}


def rel(sid, f, day, title, supports, printed=True):
    y, m, d = day.split("-")
    if printed:
        quote(f, f"{LONG[int(m) - 1]} {int(d)}, {y}")
    DAY[f] = day
    return source(sid, f, title, supports, nxt(day), f"released by the company on {day}, {NEXT}")


def rep(sid, f, day, fy, supports):
    DAY[f] = day
    return source(sid, f, f"adidas Group Annual Report {fy}", supports, nxt(day), f"published on {day}, {NEXT}")


R = "adidas Group release on {} (company.adidas.com)"
Q413 = rel("AD19", "q42013", "2014-03-05", R.format("its 2013 results"), "2013 results, dividend, 2014 outlook")
AR13 = rep("AD20", "ar2013", "2014-03-05", 2013, "2013 accounts, ten-year overview")
Q114 = rel("AD21", "q12014", "2014-05-06", R.format("the first quarter of 2014"), "first-quarter 2014 results, 2014 outlook")
OL14 = rel("AD22", "ol201407", "2014-07-31", "adidas ad hoc release on its 2014 outlook (company.adidas.com)", "the lower 2014 outlook, preliminary second-quarter figures")
H114 = rel("AD23", "h12014", "2014-08-07", R.format("the first half of 2014"), "half-year 2014 results, 2014 outlook")
SR14 = rel("AD24", "sr201410", "2014-10-01", "adidas ad hoc release on shareholder returns (company.adidas.com)", "the shareholder return programme")
N914 = rel("AD25", "9m2014", "2014-11-06", R.format("the first nine months of 2014"), "nine-month 2014 results, 2014 outlook, first words on 2015")
PRE15 = rel("AD26", "pre201501", "2015-01-23", R.format("preliminary 2014 figures"), "preliminary 2014 figures")
RO1 = rel("AD27", "rockport1", "2015-01-23", R.format("the sale of Rockport"), "the agreement to sell Rockport")
Q414 = rel("AD28", "q42014", "2015-03-05", R.format("its 2014 results"), "2014 results from continuing operations, dividend, 2015 outlook")
AR14 = rep("AD29", "ar2014", "2015-03-05", 2014, "2014 accounts, ten-year overview")
PL15 = rel("AD30", "plan2020", "2015-03-26", R.format("its plan to 2020"), "targets to 2020")
Q115 = rel("AD31", "q12015", "2015-05-05", R.format("the first quarter of 2015"), "first-quarter 2015 results, 2015 outlook")
RO2 = rel("AD32", "rockport2", "2015-08-03", R.format("the completed sale of Rockport"), "the completed sale of Rockport")
RUN = rel("AD33", "runtastic", "2015-08-05", R.format("the purchase of Runtastic"), "the purchase of Runtastic")
H115 = rel("AD34", "h12015", "2015-08-06", R.format("the first half of 2015"), "half-year 2015 results, 2015 outlook")
N915 = rel("AD35", "9m2015", "2015-11-05", R.format("the first nine months of 2015"), "nine-month 2015 results, 2015 outlook")
OL15 = rel("AD36", "ol201512", "2015-12-09", R.format("its operating margin in 2016"), "first words on 2016")
PRE16 = rel("AD37", "pre201602", "2016-02-11", R.format("preliminary 2015 figures"), "preliminary 2015 figures, words on 2016")
Q415 = rel("AD38", "q42015", "2016-03-03", R.format("its 2015 results"), "2015 results, dividend, 2016 outlook")
AR15 = rep("AD39", "ar2015", "2016-03-03", 2015, "2015 accounts, ten-year overview")
OL164 = rel("AD40", "ol201604", "2016-04-27", "adidas ad hoc release on its 2016 outlook (company.adidas.com)", "the higher 2016 outlook, preliminary first-quarter figures")
GO1 = rel("AD41", "golf1", "2016-05-04", "adidas ad hoc release on its golf business (company.adidas.com)", "the search for a buyer of TaylorMade, Adams and Ashworth")
Q116 = rel("AD42", "q12016", "2016-05-04", R.format("the first quarter of 2016"), "first-quarter 2016 results, 2016 outlook")
OL165 = rel("AD43", "ol201605", "2016-05-11", "adidas ad hoc release on its 2016 earnings outlook (company.adidas.com)", "the higher 2016 outlook after the end of a sponsorship contract")
OL167 = rel("AD44", "ol201607", "2016-07-28", "adidas ad hoc release on its 2016 outlook (company.adidas.com)", "the higher 2016 outlook, preliminary second-quarter figures")
H116 = rel("AD45", "h12016", "2016-08-04", R.format("the second quarter of 2016"), "half-year 2016 results, 2016 outlook")
N916 = rel("AD46", "9m2016", "2016-11-03", R.format("the third quarter of 2016"), "nine-month 2016 results, 2016 outlook")
TR3 = rel("AD47", "tranche3", "2016-11-07", R.format("the third tranche of its share buyback"), "the third buyback tranche")
BB17 = rel("AD48", "buyback2017", "2017-02-01", R.format("the end of the third buyback tranche"), "shares bought and price paid")
Q416 = rel("AD49", "q42016", "2017-03-08", "adidas release on its 2016 results (company.adidas.com)", "2016 results, dividend, 2017 outlook")
AR16 = rep("AD50", "ar2016", "2017-03-08", 2016, "2016 accounts, ten-year overview, 2017 outlook with and without the planned divestitures")
PL17 = rel("AD51", "plan2017", "2017-03-08", "adidas release on its targets for 2020 (company.adidas.com)", "higher targets for 2020")
Q117 = rel("AD52", "q12017", "2017-05-04", "adidas release on the first quarter of 2017 (company.adidas.com)", "first-quarter 2017 results, 2017 outlook")
GO2 = rel("AD53", "golf2", "2017-05-10", "adidas release on the sale of TaylorMade (company.adidas.com)", "the agreement to sell TaylorMade, Adams Golf and Ashworth")
OL17 = rel("AD54", "ol201707", "2017-07-27", "adidas ad hoc release on its 2017 outlook (company.adidas.com)", "the higher 2017 outlook, preliminary second-quarter figures")
CC1 = rel("AD55", "ccm1", "2017-07-27", "adidas release on the sale of CCM Hockey (company.adidas.com)", "the agreement to sell CCM Hockey")
H117 = rel("AD56", "h12017", "2017-08-03", "adidas release on the second quarter of 2017 (company.adidas.com)", "half-year 2017 results from continuing operations, 2017 outlook")
CC2 = rel("AD57", "ccm2", "2017-09-04", "adidas release on the completed sale of CCM Hockey (company.adidas.com)", "the completed sale of CCM Hockey")
GO3 = rel("AD58", "golf3", "2017-10-04", "adidas release on the completed sale of TaylorMade (company.adidas.com)", "the completed sale of TaylorMade, Adams Golf and Ashworth")
N917 = rel("AD59", "9m2017", "2017-11-09", "adidas release on the third quarter of 2017 (company.adidas.com)", "nine-month 2017 results from continuing operations, 2017 outlook")
SID.update({s["file"][:-4]: k for k, s in F["sources"].items()})
F["release_dates"].update({
    "AD20": "the report's own Financial Calendar 2014 (March 5); the PDF's last change is stamped 2014-03-05 07:16 UTC", "AD29": "the report's own Financial Calendar 2015 (March 5); the PDF's last change is stamped 2015-03-05 06:32 UTC",
    "AD39": "the report's own Financial Calendar 2016 (March 3); the PDF's last change is stamped 2016-03-03 07:25 UTC", "AD50": "the day of the results release (March 8); the PDF's last change is stamped 2017-03-07 09:06 UTC"})
quote(AR13, "March 5, 2014 May 6, 2014 Full Year 2013 Results First Quarter 2014 Results")
quote(AR14, "MAR 05 Full Year 2014 Results")

# ══════════════════════════════════════════════════════════════════
# 2. The releases' tables: a row's two years, as published, or without goodwill impairment where the table prints those columns too
# ══════════════════════════════════════════════════════════════════
CHG = r"(?:\(?[\d.,]+\)? ?%|\(?[\d.,]+%\)|n\.a\.|-)"


def tab(f, label, table=0, excl=False):
    """A row of the income statement: 0 the first one (a first-quarter release has no other), 1 the last one, the year so far."""
    p = label + r" # # " + CHG + (r" # # " + CHG if excl else "")
    k = len(re.findall(p.replace("#", G["N"]), text(f))) - 1 if table else 0
    return grab(f, p, k)[-2:]


CONT = r"Diluted earnings per share from continuing operations \(in €\)"
DIL = r"Diluted earnings per share \(in €\)"
inv = lambda f: grab(f, r"Inventories # # \(?[\d.]+\)?")
# quarter, source, period, table, columns without goodwill impairment, EPS row, currency-neutral growth, diluted shares, what
#   currency-neutral growth is the stated whole percentage for the months of the year so far
CN = {f: grab(f, p) for f, p in (
    (Q413, r"In 2013, Group revenues grew #% on a currency-neutral basis"), (H114, r"In the first half of 2014, Group revenues increased #% on a currency-neutral basis"),
    (N914, r"In the first nine months of 2014, Group revenues increased #% on a currency-neutral basis"), (Q414, r"Currency-neutral Group sales up #%"),
    (Q115, r"In the first quarter of 2015, Group revenues increased #% on a currency-neutral basis"), (H115, r"In the first half of 2015, Group revenues increased #% on a currency-neutral basis"),
    (N915, r"In the first nine months of 2015, Group revenues increased #% on a currency-neutral basis"), (Q415, r"In 2015, Group revenues increased #% on a currency-neutral basis"),
    (Q116, r"quarter, Group revenues increased #% on a currency-neutral basis"), (H116, r"In the first half of 2016, Group revenues increased #% on a currency-neutral basis"),
    (N916, r"In the first nine months of 2016, Group revenues increased #% on a currency-neutral basis"), (Q416, r"revenues increased #% on a currency-neutral basis in 2016"),
    (Q117, r"Currency-neutral sales increase #% in Q1 2017"), (H117, r"In the first half of 2017, revenues increased #% on a currency-neutral basis"),
    (N917, r"In the first nine months of 2017, revenues increased #% on a currency-neutral basis"))}
quote(Q114, "In the first quarter of 2014, Group revenues remained stable on a currency-neutral basis")
CN[Q114] = 0.0
assert [CN[f] for f in (Q413, H114, N914, Q414, Q115, H115, N915, Q415, Q116, H116, N916, Q416, Q117, H117, N917)] == [3, 5, 6, 6, 9, 7, 9, 10, 22, 21, 20, 18, 16, 18, 16], CN
# a business classified as held for sale leaves the latest inventories but not those of the year before: the company then states the growth of the inventories it keeps
KEPT = {f: grab(f, p) for f, p in (
    (Q115, r"Inventories from continuing operations increased #%"), (H115, r"Inventories from continuing operations increased #%"), (N915, r"Inventories from continuing operations increased #%"),
    (H117, r"Inventories from continuing operations increased #%"), (N917, r"Inventories from continuing operations increased #%"))}
KEPT[Q414] = -grab(Q414, r"Inventories from continuing operations decreased #%")
assert KEPT == {Q115: 5, H115: 5, N915: 6, H117: 9, N917: 13, Q414: -1}, KEPT
# the diluted average share count, where a document prints one; the releases of 2016 and 2017 do not, so the latest printed one stands
SHR = {Q413: grab(Q413, r"used in the calculation was #\."), Q114: grab(Q114, r"used in the calculation of diluted earnings per share was # \("), H114: grab(H114, r"both basic and diluted earnings per share was # \("),
       N914: grab(N914, r"both basic and diluted earnings per share was # \("), Q414: grab(Q414, r"used in the calculation was # \("), H115: grab(H115, r"used in the calculation was # \("),
       N915: grab(N915, r"used in the calculation was # \("), Q415: grab(Q415, r"used in the calculation was # \("), Q416: grab(AR16, r"Weighted average number of shares for diluted earnings per share # #")[0]}
SHR = {f: x / 1e6 for f, x in SHR.items()}
SHR.update({Q115: SHR[Q414], Q116: SHR[Q415], H116: SHR[Q415], N916: SHR[Q415], Q117: SHR[Q416], H117: SHR[Q416], N917: SHR[Q416]})
assert [round(SHR[f], 3) for f in (Q413, Q114, H114, N914, Q414, H115, N915, Q415, Q416)] == [209.216, 215.233, 209.216, 209.216, 208.776, 202.898, 201.988, 201.536, 206.147], SHR
P = [("Q4 2013", Q413, "full year 2013", 1, True, DIL), ("Q1 2014", Q114, "first quarter of 2014", 0, False, DIL), ("Q2 2014", H114, "first half of 2014", 1, False, DIL),
     ("Q3 2014", N914, "first nine months of 2014", 1, False, DIL), ("Q4 2014", Q414, "full year 2014", 1, True, CONT), ("Q1 2015", Q115, "first quarter of 2015", 0, True, CONT),
     ("Q2 2015", H115, "first half of 2015", 1, True, CONT), ("Q3 2015", N915, "first nine months of 2015", 1, True, CONT), ("Q4 2015", Q415, "full year 2015", 1, True, CONT),
     ("Q1 2016", Q116, "first quarter of 2016", 0, True, CONT), ("Q2 2016", H116, "first half of 2016", 1, True, CONT), ("Q3 2016", N916, "first nine months of 2016", 1, True, CONT),
     ("Q4 2016", Q416, "full year 2016", 1, True, CONT), ("Q1 2017", Q117, "first quarter of 2017", 0, False, CONT), ("Q2 2017", H117, "first half of 2017", 1, False, CONT),
     ("Q3 2017", N917, "first nine months of 2017", 1, False, CONT)]
RAW = {}
for q, f, span, k, ex, eps in P:
    RAW[f] = {"sales": tab(f, "Net sales", k, ex), "gross": tab(f, "Gross profit", k, ex), "op": tab(f, "Operating profit", k, ex), "inv": inv(f), "eps": tab(f, eps, k, ex)}
WANT = {Q413: ([14492, 14883], [7140, 7103], [1254, 1185], [2634, 2486], [4.01, 3.78]), Q114: ([3533, 3751], [1736, 1881], [303, 442], [2505, 2346], [0.96, 1.47]),
        H114: ([6998, 7134], [3440, 3575], [523, 693], [2896, 2611], [1.67, 2.29]), N914: ([11116, 11013], [5392, 5488], [927, 1157], [2647, 2513], [3.01, 3.81]),
        Q414: ([14534, 14203], [6924, 7001], [961, 1233], [2526, 2634], [3.05, 3.93]), Q115: ([4083, 3480], [2008, 1712], [363, 307], [2539, 2505], [1.24, 0.97]),
        H115: ([7990, 6880], [3897, 3385], [596, 524], [2927, 2896], [1.96, 1.67]), N915: ([12748, 10924], [6202, 5303], [1101, 923], [2698, 2647], [3.62, 3.00]),
        Q415: ([16915, 14534], [8168, 6924], [1094, 961], [3113, 2526], [3.54, 3.05]), Q116: ([4769, 4083], [2358, 2008], [490, 363], [2939, 2539], [1.71, 1.24]),
        H116: ([9191, 7990], [4517, 3897], [905, 596], [3514, 2927], [3.13, 1.96]), N916: ([14604, 12748], [7091, 6202], [1468, 1101], [3203, 2698], [5.01, 3.62]),
        Q416: ([19291, 16915], [9379, 8168], [1491, 1094], [3763, 3113], [4.99, 3.54]), Q117: ([5671, 4769], [2790, 2358], [632, 490], [3609, 2939], [2.23, 1.71]),
        H117: ([10485, 8761], [5227, 4364], [1142, 950], [3644, 3514], [3.96, 3.27]), N917: ([16162, 13983], [8090, 6874], [1938, 1541], [3441, 3203], [6.65, 5.25])}
for f, w in WANT.items():
    for k, v in zip(("sales", "gross", "op", "inv", "eps"), w):
        assert RAW[f][k] == v, (f, k, RAW[f][k], v)
for f in RAW:      # the releases name no order backlog; "order book" stands in words only
    assert not re.search(r"(?i)(backlog|order book)[^.]{0,120}\d+ ?%", text(f)), (f, "an order backlog figure: read it")
WHAT = {1: "first-quarter release", 2: "half-year release", 3: "nine-month release", 4: "annual results release"}
for quarter, f, span, *_ in P:
    qn, y, r, day = int(quarter[1]), int(quarter[3:]), RAW[f], DAY[f]
    m = lambda x, i: r[x][i] / r["sales"][i] * 100
    inv_pct = float(KEPT[f]) if f in KEPT else pct(*r["inv"])
    F["prints"].append({
        "quarter": quarter, "fy": y, "q": qn, "published": PUB(f), "source": SID[f], "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}, {WHAT[qn]}", "release_time": F["sources"][SID[f]]["filed"],
        "raw": {**{x: list(r[x]) for x in ("sales", "gross", "op", "inv", "eps")}, **({"inv_kept_pct": inv_pct} if f in KEPT else {})}, "span": span, "sales_b": r["sales"][0] / 1000, "sales_pct": pct(*r["sales"]),
        "cn_pct": CN[f], "backlog_pct": None, "gross_margin": round(m("gross", 0), 2), "gross_margin_bp": round((m("gross", 0) - m("gross", 1)) * 100, 1), "op_margin": round(m("op", 0), 2),
        "op_margin_bp": round((m("op", 0) - m("op", 1)) * 100, 1), "inventory_pct": inv_pct,
        "inventory_gap": round(inv_pct - (r["sales"][0] / r["sales"][1] - 1) * 100, 1) if f in KEPT else round((r["inv"][0] / r["inv"][1] - r["sales"][0] / r["sales"][1]) * 100, 1),
        "eps": r["eps"][0], "eps_prior": r["eps"][1], "eps_pct": pct(*r["eps"]), "shares_m": round(SHR[f], 3), "margin_guide": None, "next_print": G["NXT"][qn].format(y=y, n=y + 1)})

# ══════════════════════════════════════════════════════════════════
# 3. The history vintages: diluted EPS from continuing operations from 2013 (Rockport sold), without goodwill impairment: the company's own figures
# ══════════════════════════════════════════════════════════════════
two = lambda f, lab, tail="": grab(f, lab + r" # #" + tail)
E13R = grab(Q413, DIL + r" # # " + CHG + r" # # " + CHG, 1)[:2]
assert E13R == [3.76, 2.52] and [grab(f, r"Diluted earnings per share from continuing and discontinued operations \(in €\) # # " + CHG + r" # # " + CHG, 1)[0] for f in (Q414, Q415, Q416)] == [2.35, 3.15, 4.99]
e13, r13 = G["V_EPS"][2012], G["V_REP"][2012]
s13 = G["V_SALES"][2012]
V_EPS = {2013: {**e13, 2013: 4.01}, 2014: {**e13, 2013: 3.93, 2014: 3.05}}
V_EPS[2015] = {**V_EPS[2014], 2015: 3.54}
V_EPS[2016] = {**V_EPS[2015], 2016: 4.99}
V_REP = {2013: {**r13, 2013: 3.76}}
for y, x in ((2014, 2.35), (2015, 3.15), (2016, 4.99)):
    V_REP[y] = {**V_REP[y - 1], y: x}
V_SALES = {2013: {**s13, 2013: 14492.0}, 2014: {**s13, 2013: 14203.0, 2014: 14534.0}}
V_SALES[2015] = {**V_SALES[2014], 2015: 16915.0}
V_SALES[2016] = {**V_SALES[2015], 2016: 19291.0}
SH = {**G["SH"], 2013: round(SHR[Q413], 6), 2014: round(SHR[Q414], 6), 2015: round(SHR[Q415], 6), 2016: round(SHR[Q416], 6)}
# the overviews print the three latest years first: they agree with the figures used
assert grab(AR13, r"Net sales 3\) # # #") == [14492, 14883, 13322] and grab(AR13, r"Diluted earnings 4\) 5\) 7\) \(in €\) # # #") == [4.01, 3.78, 2.93]
assert grab(AR14, r"Net sales 3\) 4\) # # #") == [14534, 14203, 14883] and grab(AR15, r"Net sales 3 # # #") == [16915, 14534, 14203] and grab(AR16, r"Net sales 2 # # #") == [19291, 16915, 14534]
AC = {}
for y, f, q, notes in ((2013, AR13, Q413, (r"Income taxes 33 # # 5\.3%", r"Net cash/\(net borrowings\) # #")), (2014, AR14, Q414, (r"Income taxes 34 # # \(20\.2%\)", r"Net cash/\(net borrowings\) # #")),
                       (2015, AR15, Q415, (r"Income taxes 34 # # 30\.1%", r"Net cash/\(net borrowings\) # #")), (2016, AR16, Q416, (r"Income taxes 35 # # 20\.6%", r"Net cash/\(net borrowings\) # #"))):
    pre = tab(q, "Income before taxes", 1, True)
    ni = tab(q, "Net income attributable to shareholders", 1, True) if y == 2013 else [a - b for a, b in zip(tab(q, "Net income from continuing operations", 1, True), tab(q, "Net income attributable to non-controlling interests", 1, True))]
    AC[y] = {**RAW[q], "pre": pre, "ni": ni, "tax": grab(f, notes[0]), "debt": [-x for x in grab(f, notes[1])], "cfo": grab(f, r"Net cash generated from operating activities " + (r"# # \(32\.7%\)" if y == 2013 else r"# #(?= [A-Z]|$)" if y > 2014 else r"2\) # # 10\.5%")),
             "ppe": two(f, "Purchase of property, plant and equipment"), "intang": two(f, "Purchase of trademarks and other intangible assets")}
ACW = {2013: ([839, 791], [1186, 1116], [344, 327], [-295, -448], [634, 942], [-427, -376], [-52, -58]), 2014: ([636, 822], [913, 1165], [271, 340], [185, -295], [701, 634], [-499, -422], [-49, -52]),
       2015: ([714, 636], [1073, 913], [353, 271], [460, 185], [1090, 701], [-464, -499], [-49, -49]), 2016: ([1017, 714], [1444, 1073], [426, 353], [103, 460], [1348, 1090], [-586, -464], [-65, -49])}
for y, w in ACW.items():
    for k, v in zip(("ni", "pre", "tax", "debt", "cfo", "ppe", "intang"), w):
        assert AC[y][k] == v, (y, k, AC[y][k], v)
BR = r" # # \(?[\d.]+\)? ?%\)? \(?[\d.]+\)? ?%"
SEG = {}
for y, q, names in ((2013, Q413, (("adidas", "adidas"), ("Reebok", "Reebok"), ("TaylorMade-adidas Golf",) * 2, ("Rockport",) * 2, ("Reebok-CCM Hockey",) * 2)),
                    (2014, Q414, (("adidas", "adidas"), ("Reebok", "Reebok"), ("TaylorMade-adidas Golf",) * 2, ("Reebok-CCM Hockey",) * 2)), (2015, Q415, (("adidas", "adidas"), ("Reebok", "Reebok"), ("TaylorMade-adidas Golf",) * 2, ("Reebok-CCM Hockey",) * 2)),
                    (2016, Q416, (("adidas", "adidas brand"), ("Reebok", "Reebok brand"), ("TaylorMade-adidas Golf",) * 2, ("CCM Hockey",) * 2))):
    SEG[y] = [(n, *grab(q, lab + BR, 1)) for n, lab in names]      # the full year's table is the second
    if y == 2014:
        assert SEG[y][0][1:] == (11774, 11060)
    assert abs(sum(r[1] for r in SEG[y]) - AC[y]["sales"][0]) < 300, (y, SEG[y])      # other centrally managed businesses are in none of the brands
DPS = {2013: grab(Q413, r"Management to propose dividend of € # per share"), 2014: grab(Q414, r"Management to propose dividend of € # per share"), 2015: grab(Q415, r"Management to propose a dividend of € # per share"),
       2016: grab(Q416, r"Management to propose a dividend of € # per share")}
assert DPS == {2013: 1.5, 2014: 1.5, 2015: 1.6, 2016: 2.0}, DPS
for f in (AR13, AR14, AR15, AR16):
    assert not re.search(r"(?i)\bcyclical", text(f)), (f, "read the wording first")
quote(AR13, "Failure to anticipate and respond to changes in consumer demand")
WHY = {2013: "'Failure to anticipate and respond to changes in consumer demand' for sporting goods is among the most serious threats to the industry (Annual Report 2013), which nowhere calls the company's own business cyclical"}
quote(AR13, "sporting goods products is one of the most serious threats to our")
for y, f in ((2014, AR14), (2015, AR15)):
    quote(f, "misjudging consumer demand at the time of production planning")
    WHY[y] = f"the company carries 'inventory risks relating to misjudging consumer demand at the time of production planning' (Annual Report {y}), which nowhere calls the business cyclical"
    quote(f, "inventory risks relating to misjudging consumer demand at the time of production planning")
quote(AR16, "consumer demand at the time of production planning")
quote(AR16, "is exposed to inventory risks relating to misjudging")
WHY[2016] = "the company carries inventory risks from misjudging 'consumer demand at the time of production planning' (Annual Report 2016), which nowhere calls the business cyclical"


def norm(fy):
    t = ["diluted EPS as published, per share after the 4-for-1 split of June 2006"]
    if fy - 9 <= 2005:
        t.append("from continuing operations for " + ("2004 and 2005" if fy - 9 <= 2004 else "2005") + " (Salomon sold)")
    if fy > 2013:
        t.append(f"from continuing operations for {'2013 and 2014 (Rockport to be sold)' if fy == 2014 else f'2013 to {fy} (Rockport sold)'}")
    t.append("without goodwill impairment in 2012 and 2013" if fy == 2013 else f"without goodwill impairment in 2012 to {min(fy, 2015)}")
    t.append("2011 as restated")
    return t[0] + ": " + "; ".join(t[1:])


def actuals(fy):
    l, a, m = f"FY{fy % 100:02d}", AC[fy], lambda x: f"€{x:,.0f}M"
    s, s0 = a["sales"]
    e, ex = V_EPS[fy], " before goodwill impairment" if fy < 2016 else ""
    return {"prev_fy_op_margin": round(a["op"][0] / s * 100, 2), "prev_fy_op_margin_note": f"{l} operating profit{ex} {m(a['op'][0])} / sales {m(s)}", "prev_fy_net_margin": round(a["ni"][0] / s * 100, 2),
            "prev_fy_sales_growth": pct(s, s0), "prev_fy_op_growth": pct(*a["op"]), "prev_fy_eps_growth": pct(e[fy], e[fy - 1]), "tax_rate": round(a["tax"][0] / a["pre"][0], 4),
            "tax_note": f"{l} income taxes {m(a['tax'][0])} / income before taxes{ex} {m(a['pre'][0])}", "fcf_label": l, "cf_b": a["cfo"][0] / 1000,
            "fcf_b": round((a["cfo"][0] + a["ppe"][0] + a["intang"][0]) / 1000, 4), "net_debt_b": a["debt"][0] / 1000,
            "groups": [[r[0], r[1] / 1000, pct(r[1], r[2])] for r in SEG[fy]], "groups_basis": f"{l} sales by brand, growth in euros"}


holds = [(G["AR04"], 2004), (G["AR05"], 2004), (G["AR06"], 2005), (G["AR07"], 2006), (G["AR08"], 2007), (G["AR09"], 2009), (G["AR10"], 2010), (G["AR12"], 2012), (Q414, 2013), (Q415, 2015)]
for fy, f, q in ((2013, AR13, Q413), (2014, AR14, Q414), (2015, AR15, Q415), (2016, AR16, Q416)):
    ys = range(fy - 9, fy + 1)
    F["history_vintages"].append({
        "published": PUB(f), "sources": [SID[f], SID[q]] + [SID[x] for x, y in holds if y in ys and PUB(x) < PUB(f)], "company": "adidas AG", "exchange": "Xetra", "listed_symbol": "ADS",
        "fy_label": f"FY{fy % 100:02d}", "business_line": F["history_vintages"][2]["business_line"], "eps_normalized": {str(y): V_EPS[fy][y] for y in ys}, "eps_reported": {str(y): V_REP[fy][y] for y in ys},
        "revenue_eur_b": {str(y): V_SALES[fy][y] / 1000 for y in ys},
        "revenue_label": ("net sales, " + ("from continuing operations for 2004 and 2005, " if fy == 2013 else "from continuing operations for 2005 and from 2013, " if fy == 2014 else "from continuing operations from 2013, ")
                          + "Reebok from February 2006, 2011 as restated (the report's ten-year overview)"),
        "shares_m": {str(y): SH[y] for y in ys}, "margin_signal_name": "Operating margin change", **actuals(fy), "dividend_annual": DPS[fy], "dividend_note": f"the dividend for {fy}, as proposed",
        "kind": "DURABLE", "why": WHY[fy], "pe_window_start": f"{fy - 9}-01-01", "normalization": norm(fy)})
F["dividends"] += [{"published": PUB(f), "source": SID[f], "annual": DPS[y], "note": f"the dividend for {y}, as proposed"} for y, f in ((2013, Q413), (2014, Q414), (2015, Q415), (2016, Q416))]

# ══════════════════════════════════════════════════════════════════
# 4. Outlooks. Fields: an EPS range the company prints; a net income outlook in euros, or as growth on a base it states in euros, over the latest diluted share
#    count printed by then; an operating margin named as a level or a range; sales growth in figures. 'Up to' and 'at least' are bounds: words, and the last figure stands
# ══════════════════════════════════════════════════════════════════
def g_(fy, f, doc, words, ni=None, base=None, shares=None, **k):
    if ni:
        k["ni_m"] = [round(base * (1 + x / 100), 1) for x in ni] if base else [float(x) for x in ni]
        k["ni_shares_m"] = round(shares, 3)
        k["eps"] = [round(x / k["ni_shares_m"], 2) for x in k["ni_m"]]
    F["guides"].append({"fy": fy, "published": PUB(f), "source": SID[f], "doc": doc, "words": words, **k})


for f in (Q413, Q114):
    assert grab(f, r"represents basic earnings per share of between € # and € #") == [3.97, 4.45]
quote(Q413, "between 8.5% and 9.0% (2013 excluding goodwill impairment losses: 8.7%)")
quote(Q413, "increase at a high-single-digit rate on a currency- neutral basis in 2014")
quote(Q114, "between 8.5% and 9.0% (2013 excluding goodwill impairment losses: 8.7%)")
quote(Q114, "49.5% and 49.8% (2013: 49.3%)")
w14 = "currency-neutral sales up at a high-single-digit rate, gross margin 49.5% to 49.8%, operating margin 8.5% to 9.0%, net income €830M to €930M (basic EPS €3.97 to €4.45)"
g_(2014, Q413, "annual 2013 release", w14, eps=[3.97, 4.45], op_margin=[8.5, 9.0])
g_(2014, Q114, "first-quarter 2014 release", w14, eps=[3.97, 4.45], op_margin=[8.5, 9.0])
assert grab(OL14, r"at a level of around € # million \(previously: € 830 million to € 930 million\)") == 650
quote(OL14, "expects a mid- to high-single-digit currency-neutral sales increase")
g_(2014, OL14, "ad hoc release of 31 July 2014", "currency-neutral sales up at a mid- to high-single-digit rate (before: high-single-digit), net income around €650M (before: €830M to €930M)", ni=[650, 650], shares=SHR[Q114])
assert grab(H114, r"represents basic earnings per share of around € #(?= \()") == 3.10 and grab(N914, r"represents basic earnings per share of around € #(?=\.)") == 3.10
for f in (H114, N914):
    quote(f, "between 6.5% and 7.0%")
quote(H114, "48.5% and 49.0% (previously: between 49.5% to 49.8%)")
quote(N914, "48.0% and 48.5% (previously: between 48.5% and 49.0%)")
g_(2014, H114, "half-year 2014 release", "currency-neutral sales up at a mid- to high-single-digit rate, gross margin 48.5% to 49.0%, operating margin 6.5% to 7.0%, net income around €650M (basic EPS around €3.10)", eps=[3.10, 3.10], op_margin=[6.5, 7.0])
g_(2014, N914, "nine-month 2014 release", "currency-neutral sales up at a mid- to high-single-digit rate, gross margin 48.0% to 48.5% (before: 48.5% to 49.0%), operating margin 6.5% to 7.0%, net income around €650M (basic EPS around €3.10)",
   eps=[3.10, 3.10], op_margin=[6.5, 7.0])
for f in (Q414, Q115, H115):
    assert grab(f, r"increase at a rate of #% to #%, thus outpacing") == [7, 10]
    assert grab(f, r"goodwill impairment(?: losses)?(?: of|:) € # million\)") == 642
    quote(f, "between 6.5% and 7.0%")
    quote(f, "mid-single-digit rate on a currency")
w15 = "currency-neutral sales up at a mid-single-digit rate, gross margin 47.5% to 48.5%, operating margin 6.5% to 7.0%, net income from continuing operations up 7% to 10% (2014: €642M)"
g_(2015, Q414, "annual 2014 release", w15, ni=[7, 10], base=642, shares=SHR[Q414], op_margin=[6.5, 7.0])
g_(2015, Q115, "first-quarter 2015 release", w15, ni=[7, 10], base=642, shares=SHR[Q115], op_margin=[6.5, 7.0])
g_(2015, H115, "half-year 2015 release", w15, ni=[7, 10], base=642, shares=SHR[H115], op_margin=[6.5, 7.0])
assert grab(N915, r"increase at a rate of around #% \(previously: to increase at a rate of between 7% and 10%\)") == 10
quote(N915, "goodwill impairment losses of € 642 million in 2014")
quote(N915, "between 6.5% and 7.0%")
quote(N915, "currency-neutral sales to increase at a high-single-digit rate (previously: mid-single- digit rate)")
g_(2015, N915, "nine-month 2015 release", "currency-neutral sales up at a high-single-digit rate (before: mid-single-digit), gross margin 48.0% to 48.5%, operating margin 6.5% to 7.0%, net income from continuing operations up around 10% (2014: €642M)",
   ni=[10, 10], base=642, shares=SHR[N915], op_margin=[6.5, 7.0])
assert grab(Q415, r"increase at a rate between #% and #% to around € # million compared to the 2015 level of € # million") == [10, 12, 800, 720]
assert grab(Q415, r"sales are expected to increase at a rate between #% and #% on a currency-neutral basis in 2016") == [10, 12]
quote(Q415, "remain at least stable compared to the prior year level of 6.5%")
g_(2016, Q415, "annual 2015 release", "currency-neutral sales up 10% to 12%, gross margin 47.3% to 47.8%, operating margin 'at least stable' (2015: 6.5%), net income from continuing operations up 10% to 12% to around €800M",
   ni=[800, 800], shares=SHR[Q415], sales_cn=[10.0, 12.0])
assert grab(OL164, r"grow at a rate of around #% in 2016 \(previously: increase by between 10% and 12%\)") == 15 and grab(OL164, r"increase between #% and #% in 2016") == [15, 18]
g_(2016, OL164, "ad hoc release of 27 April 2016", "currency-neutral sales up around 15% (before: 10% to 12%), net income from continuing operations up 15% to 18% (before: 10% to 12%; 2015: €720M)",
   ni=[15, 18], base=720, shares=SHR[Q415], sales_cn=[15.0, 15.0])
assert grab(Q116, r"increase at a rate between #% and #% \(previously: between 10% and 12%\) compared to the prior year level of € # million") == [15, 18, 720]
assert grab(Q116, r"to a level between #% and #% \(previously: to remain at least stable\)") == [6.6, 7.0] and grab(Q116, r"increase at a rate of around #% \(previously: between 10% and 12%\)") == 15
g_(2016, Q116, "first-quarter 2016 release", "currency-neutral sales up around 15%, gross margin 47.8% to 48.3%, operating margin 6.6% to 7.0%, net income from continuing operations up 15% to 18% (2015: €720M)",
   ni=[15, 18], base=720, shares=SHR[Q116], sales_cn=[15.0, 15.0], op_margin=[6.6, 7.0])
assert grab(OL165, r"increase by around #% in 2016 to a level of around € # million") == [25, 900] and grab(OL165, r"increase to a level of around #% in 2016") == 7.0
g_(2016, OL165, "ad hoc release of 11 May 2016", "net income from continuing operations up around 25% to around €900M (before: 15% to 18%), with the compensation for the early end of the Chelsea FC contract, operating margin around 7.0%",
   ni=[900, 900], shares=SHR[Q116], op_margin=[7.0, 7.0])
for f, ptn in ((OL167, r"to a level between € # million and € # billion in 2016"), (H116, r"to a level between € # million and € # billion \(2015"), (N916, r"to a level between € # million and € # billion compared")):
    assert grab(f, ptn) == [975, 1.0]
    quote(f, "high teens")
    quote(f, "up to 7.5%")
    g_(2016, f, {OL167: "ad hoc release of 28 July 2016", H116: "half-year 2016 release", N916: "nine-month 2016 release"}[f],
       "currency-neutral sales up at a rate in the high teens (before: around 15%), operating margin 'up to 7.5%' (before: around 7.0%), net income from continuing operations €975M to €1,000M" if f == OL167 else
       "currency-neutral sales up at a rate in the high teens, gross margin 48.0% to 48.3%, operating margin 'up to 7.5%', net income from continuing operations €975M to €1,000M", ni=[975, 1000], shares=SHR[Q116])
for f in (Q416, Q117):
    assert grab(f, r"to a level between € # billion and € # billion") == [1.2, 1.225] and grab(f, r"between 0\.6 and 0\.8 percentage points to a level between #% and #%") == [8.3, 8.5]
    assert grab(f, r"sales to increase at a rate between #% and #% on a currency-neutral") == [11, 13]
    g_(2017, f, {Q416: "annual 2016 release", Q117: "first-quarter 2017 release"}[f],
       "currency-neutral sales up 11% to 13%, gross margin 'up to 49.1%', operating margin 8.3% to 8.5%, net income from continuing operations up 18% to 20% to €1,200M to €1,225M",
       ni=[1200, 1225], shares=SHR[Q416], sales_cn=[11.0, 13.0], op_margin=[8.3, 8.5])
# from the ad hoc release of July 2017 the outlook is on the business without golf hardware and hockey: its sales base is stated there, and the operating margin on that basis is
# the Annual Report 2016's, from the adjusted operating profit and sales it states; the 'up to 9.2%' of August is a bound
assert grab(OL17, r"rate between #% and #% in 2017 \(previously: to increase by between 12% and 14% compared to the adjusted 2016 net sales of € # billion") == [17, 19, 18.483]
assert grab(OL17, r"in 2017 to a level between € # billion and € # billion") == [1.36, 1.39]
ADJ = [grab(AR16, r"Based on adjusted operating profit of € # million"), grab(AR16, r"Based on adjusted 2016 net sales of € # million")]
assert ADJ == [1552, 18483] and grab(AR16, r"to a level between #% and #%\. Net") == [8.6, 8.8]
new = {"sales_cn": [17.0, 19.0], "sales_base_b": 18.483, "op_margin": [8.6, 8.8], "op_margin_base": round(ADJ[0] / ADJ[1] * 100, 2), "op_margin_base_note": "2016 adjusted for the planned divestitures: operating profit €1,552M / sales €18,483M"}
quote(OL17, "the results from these businesses are reported as discontinued operations")
g_(2017, OL17, "ad hoc release of 27 July 2017", "on continuing operations without golf hardware and hockey: currency-neutral sales up 17% to 19% (before: 12% to 14%), net income up 26% to 28% to €1,360M to €1,390M; "
   "operating margin 8.6% to 8.8% on that basis in the Annual Report 2016", ni=[1360, 1390], shares=SHR[Q416], **new)
for f, doc in ((H117, "half-year 2017 release"), (N917, "nine-month 2017 release")):
    assert grab(f, r"to a level between € # billion and € # billion") == [1.36, 1.39] and grab(f, r"at a rate between #% and #% (?:\(previously: to increase at a rate between 12% and 14%\) )?on a currency- ?neutral") == [17, 19]
    quote(f, "to a level of up to 9.2%")
    g_(2017, f, doc, "on continuing operations: currency-neutral sales up 17% to 19%, gross margin 'up to 50.0%', operating margin 'up to 9.2%', net income up 26% to 28% to €1,360M to €1,390M", ni=[1360, 1390], shares=SHR[Q416],
       sales_cn=[17.0, 19.0], sales_base_b=18.483)

# ══════════════════════════════════════════════════════════════════
# 5. Notes: each lasts until the next annual report
# ══════════════════════════════════════════════════════════════════
def note(kind, f, t, *quotes):
    for s in quotes:
        quote(f, s)
    F["notes"].append({"kind": kind, "published": PUB(f), "source": SID[f], "text": t})


rb = lambda y: f"sales €{SEG[y][1][1]:,.0f}M, {pct(*SEG[y][1][1:]):+.1f}% in euros"
note("reebok", Q413, f"Reebok brand: {rb(2013)}, up 2% currency-neutral in 2013", "Reebok 1,599 1,667 (4.1) % 1.6 %")
note("goodwill", Q413, "Goodwill impairment of €52M in 2013: diluted EPS €3.76 with it, €4.01 without it (the figure used)", "Goodwill impairment in an amount of € 52 million")
note("next_year", OL14, "Route 2015 targets given up for 2015 (31 July 2014): 'no longer achievable in the timeframe'", "targets are no longer achievable in the timeframe")
note("golf", OL14, "Restructuring of TaylorMade-adidas Golf and fewer store openings in Russia/CIS announced on 31 July 2014", "restructuring programme at TaylorMade-adidas Golf", "significantly reduce its store opening plan")
note("buyback", SR14, "Shareholder return programme (1 October 2014): up to €1.5B over three years, mainly in share buybacks", "return up to € 1.5 billion in total to adidas AG shareholders over the next three years, primarily in the form of share buybacks")
note("next_year", N914, "2015 (6 November 2014): sales forecast to rise at a mid-single-digit rate, net income at a higher rate than sales", "In 2015, Group sales are forecasted to increase at a mid-single-digit rate. Net income will grow at a higher rate than Group sales")
note("prelim", PRE15, "Preliminary 2014 figures (23 January 2015): sales up 6% currency-neutral without Rockport, net income around €650M before goodwill impairment of around €80M and the effect of the Rockport sale",
     "currency-neutral Group sales increased by 6% in 2014", "around € 80 million", "excluding goodwill impairment losses and the impact of the Rockport divestiture")
note("rockport", RO1, "Agreement of 23 January 2015 to sell Rockport for $280M, to be reported in discontinued operations", "for a total consideration of $280 million", "which will be reported in discontinued operations")
note("reebok", Q414, f"Reebok brand: {rb(2014)}, up 5% currency-neutral in 2014", "Strong growth at adidas (+11%) and Reebok (+5%)")
note("goodwill", Q414, "Goodwill impairment of €78M in 2014: diluted EPS from continuing operations €2.67 with it, €3.05 without it (the figure used)", "(in €) 2.67 3.68 (27.3%) 3.05 3.93 (22.5%)")
note("rockport", Q414, "Rockport, to be sold, is in discontinued operations: a loss of €68M in 2014, outside the EPS used; 2013 is restated", "Losses from discontinued operations total € 68 million")
note("buyback", Q414, "Share buyback: 4,889,142 shares bought by 12 December 2014 at €61.36 on average", "bought back a total of 4,889,142 shares", "The average purchase price per share was € 61.36")
note("next_year", PL15, "Creating the New (26 March 2015): to 2020, currency-neutral sales up at a high-single-digit rate and net income up around 15% a year on average", "high-single-digit rate on average per year until 2020",
     "Net income to increase around 15% per year on average", "‘creating the new’")
note("rockport", RO2, "The sale of Rockport was completed on 31 July 2015", "divestiture of the Rockport business segment on July 31 2015")
note("deal", RUN, "Runtastic, a maker of fitness apps, was bought in August 2015 at an enterprise value of €220M", "enterprise value of € 220 million")
note("next_year", OL15, "2016 (9 December 2015): gross margin 50 to 100bp lower on a stronger US dollar and higher input costs, operating margin at least stable", "gross margin reduction to between 50 and 100 basis points",
     "operating margin to remain at least stable in 2016")
note("prelim", PRE16, "Preliminary 2015 figures (11 February 2016): sales up 10% currency-neutral, net income from continuing operations up 12% to €720M before goodwill impairment of €34M",
     "currency-neutral Group sales increased by 10%", "reached € 720 million, excluding goodwill impairment losses", "totalling € 34 million")
note("next_year", PRE16, "2016 (11 February 2016): currency-neutral sales and operating profit expected to grow at double-digit rates, operating margin at least stable", "Revenues and operating profit expected to grow at double-digit rates in 2016")
note("reebok", Q415, f"Reebok brand: {rb(2015)}, up 6% currency-neutral in 2015", "Strong growth at adidas (+12%) and Reebok (+6%)")
note("goodwill", Q415, "Goodwill impairment of €34M in 2015: diluted EPS from continuing operations €3.37 with it, €3.54 without it (the figure used)", "(in €) 3.37 2.67 26.2 % 3.54 3.05 16.3 %")
note("prelim", OL164, "Preliminary first quarter of 2016 (27 April 2016): sales up 22% currency-neutral, operating profit €490M (€363M a year before)", "Group revenues increased 22% on a currency-neutral basis",
     "€ 490 million in the first quarter of 2016 (2015: € 363 million excluding goodwill impairment losses)")
note("golf", GO1, "Golf (4 May 2016): the company seeks a buyer for TaylorMade, Adams and Ashworth and keeps adidas Golf footwear and apparel", "actively seek a buyer for the remainder of its golf business")
note("chelsea", OL165, "Chelsea FC contract ended early (11 May 2016): a one-time gain in the mid-double-digit millions of euros in 2016 net income, inside the outlook", "mid-double- digit million euro range", "one-time positive P&L impact")
note("prelim", OL167, "Preliminary second quarter of 2016 (28 July 2016): sales up 21% currency-neutral, operating profit €414M (€234M a year before)", "Group revenues increased 21% on a currency-neutral basis",
     "€ 414 million in the second quarter of 2016 (2015: € 234 million)")
note("buyback", TR3, "Share buyback, third tranche (7 November 2016): up to €300M to the end of January 2017", "up to € 300 million")
note("buyback", BB17, "Share buyback, third tranche: 2,128,200 shares bought by 31 January 2017 at €140.96 on average", "amounts to 2,128,200 shares", "The average purchase price per share was € 140.96")
note("reebok", Q416, f"Reebok brand: {rb(2016)}, up 6% currency-neutral in 2016", "At the Reebok brand, currency-neutral sales were up 6%")
note("golf", AR16, "Planned divestiture of TaylorMade, Adams Golf, Ashworth and CCM Hockey (Annual Report 2016): without them 2016 sales are €18,483M and operating profit €1,552M", "In case of the planned divestiture of the TaylorMade business")
note("next_year", PL17, "Targets for 2020 raised (8 March 2017): from 2015 to 2020, currency-neutral sales up 10% to 12% and net income up 20% to 22% a year on average",
     "increase at a rate between 10% and 12% on average per year between 2015 and 2020", "grow between 20% and 22% on average per year")
note("golf", GO2, "Agreement of 10 May 2017 to sell TaylorMade, Adams Golf and Ashworth to KPS Capital Partners for $425M, to be reported in discontinued operations", "total consideration of US$ 425 million", "reported in discontinued operations")
note("prelim", OL17, "Preliminary second quarter of 2017 (27 July 2017): sales from continuing operations up 19% currency-neutral, operating profit €505M (€429M a year before)", "increased 18% to € 505 million in the second quarter of 2017 (2016: € 429 million)")
note("hockey", CC1, "Agreement of 27 July 2017 to sell CCM Hockey for $110M", "total consideration of US$ 110 million")
note("perimeter", H117, "Golf hardware and hockey are in discontinued operations from the half-year 2017 release on: a loss of €195M in the first half, outside the EPS used; the first half of 2016 is restated, its inventories are not",
     "restatement of the 2016 balance sheet items is not permitted under IFRS", "discontinued operations of € 195 million, net of tax")
note("hockey", CC2, "The sale of CCM Hockey was completed on 1 September 2017", "as of September 1 it has formally completed")
note("golf", GO3, "The sale of TaylorMade, Adams Golf and Ashworth was completed on 2 October 2017", "effective October 2nd it has formally completed")
# the themes that go live from 2015-01-01 to 2015-12-12, and CLOUD, read on each annual report in force
READ = {
    AR13: {"CLOUD": "the Annual Report 2013 never names it", "ECOMMERCE": "the Annual Report 2013 calls e-commerce the company's own business, 'live in most European markets', and names no online rival among its risks"},
    AR14: {"CLOUD": "the Annual Report 2014 never names it", "ECOMMERCE": "the Annual Report 2014 counts e-commerce among 'all our sales channels' and names no online rival among its risks", "STREAMING": "the Annual Report 2014 never names it",
           "ENERGY_TRANSITION": "the Annual Report 2014 names no such risk"},
    AR15: {"CLOUD": "the Annual Report 2015 names 'cloud infrastructure' only as a technology that companies use", "ECOMMERCE": "the Annual Report 2015 sells through 'our eCommerce platform' and names no online rival among its risks",
           "STREAMING": "the Annual Report 2015 never names it", "ENERGY_TRANSITION": "the Annual Report 2015 names no such risk"},
    AR16: {"CLOUD": "the Annual Report 2016 never names it", "ECOMMERCE": "the Annual Report 2016 reports its own e-commerce sales up 59% and names no online rival among its risks", "STREAMING": "the Annual Report 2016 never names it",
           "ENERGY_TRANSITION": "the Annual Report 2016 names no such risk"}}
for f in (AR13, AR14, AR16):
    assert not re.search(r"(?<![A-Za-z])[Cc]loud(?!foam)", text(f)), f
quote(AR15, "cloud infrastructure")
quote(AR13, "live in most European markets")
quote(AR14, "all our sales channels")
quote(AR15, "our eCommerce platform")
quote(AR16, "eCommerce revenues")
quote(AR16, "grew 59% on a currency-neutral basis")
for f in (AR14, AR15, AR16):
    assert not re.search(r"(?i)\bstreaming\b|energy transition|stranded", text(f)), f
for f, r in READ.items():
    F["theme_reads"] += [{"theme": k, "published": PUB(f), "source": SID[f], "applies": False, "text": t} for k, t in r.items()]

# ══════════════════════════════════════════════════════════════════
# 6. The price series against the reports
# ══════════════════════════════════════════════════════════════════
for f, y1 in ((AR13, 2013), (AR14, 2014), (AR15, 2015), (AR16, 2016)):
    F["price_basis"]["year_end"][SID[f]] = {str(y1 - i): x for i, x in enumerate(grab(f, r"Share price at year-end \(in €\) # # #"))}
assert [F["price_basis"]["year_end"][SID[f]][str(y)] for f, y in ((AR13, 2013), (AR14, 2014), (AR15, 2015), (AR16, 2016))] == [92.64, 57.62, 89.91, 150.15]
F["price_basis"]["note"] += ". Those of 2013-2016 agree too"
F["_doc"] = F["_doc"].replace("2008-2013, generated by retro/generators/ads/gen_ads.py and gen_ads_2010.py", "2008-2017, generated by retro/generators/ads/gen_ads.py, gen_ads_2010.py and gen_ads_2014.py")

# ── every earlier fact unchanged ──
for k, v in BASE.items():
    if isinstance(v, list):
        assert F[k][:len(v)] == v, (k, "an earlier fact changed")
        assert all(x.get("published", "9") > "2014-01-01" for x in F[k][len(v):]), k
    elif k in ("sources", "release_dates"):
        assert all(F[k][i] == x for i, x in v.items()), k
    elif k == "price_basis":
        assert all(F[k]["year_end"][i] == x for i, x in v["year_end"].items()) and F[k]["tolerance"] == v["tolerance"], k
    elif k != "_doc":
        assert json.loads(json.dumps(F[k])) == v, (k, "an earlier fact changed")
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
C = G["C"]
count = sum(len(v) for v in C.values())
if CHECK:
    same = open(OUT, encoding="utf-8").read() == out
    print("identical" if same else "DIFFERS", count, "strings")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_ads.json"), "w", encoding="utf-8") as fh:
    json.dump(C, fh, ensure_ascii=False, indent=1)
print(OUT, len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", count, "strings")
