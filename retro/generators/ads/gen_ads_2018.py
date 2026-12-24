#!/usr/bin/env python3
"""
Extend retro/facts/ADS.json (adidas AG, Xetra: ADS, euros) to 2018-2021 from the documents' converted text.

    python3 retro/generators/ads/fetch_ads.py DIR
    python3 -I retro/generators/ads/gen_ads_2018.py DIR [--check]

It runs gen_ads_2014.py (which runs the two before it) into a scratch file, appends the later sources, vintages, prints, outlooks and notes, and asserts
that every earlier fact is unchanged. Every figure is read by a pattern in its own document; every quotation is asserted and listed for verbatim.py.
Every results release of the range was reached, so nothing is added to 'unreached_prints'.
"""
import json
import os
import re
import runpy
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
D, CHECK = sys.argv[1], "--check" in sys.argv
_tmp = os.path.join(tempfile.mkdtemp(), "ADS2014.json")
os.environ["ADS_OUT_2014"] = _tmp
sys.argv = [os.path.join(HERE, "gen_ads_2014.py"), D]
G = runpy.run_path(sys.argv[0])
G = {**G["G"], **G}      # with the names of the generators before it
OUT = os.environ.get("ADS_OUT_2018") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), "retro", "facts", "ADS.json")      # gen_ads_2022.py builds on this sheet
quote, grab, source, nxt, pct, text, SID, PUB, rel, rep, note, g_ = (G[k] for k in ("quote", "grab", "source", "nxt", "pct", "text", "SID", "PUB", "rel", "rep", "note", "g_"))
F, BASE, DAY, MON, CHG = G["F"], json.load(open(_tmp, encoding="utf-8")), G["DAY"], G["MON"], G["CHG"]

# ══════════════════════════════════════════════════════════════════
# 1. Sources, in the order of their release: each counts from the trading day after it
# ══════════════════════════════════════════════════════════════════
R = "adidas release on {} (company.adidas.com)"
hal = lambda sid, f, day, y: source(sid, f, f"adidas First Half Year Report {y}", f"diluted share count of the first half of {y}", nxt(day), f"published on {day}, {G['NEXT']}")
Q417 = rel("AD61", "q42017", "2018-03-14", R.format("its 2017 results"), "2017 results, dividend, 2018 outlook, targets for 2020")
AR17 = rep("AD62", "ar2017", "2018-03-14", 2017, "2017 accounts, ten-year overview, diluted share count")
Q118 = rel("AD63", "q12018", "2018-05-03", R.format("the first quarter of 2018"), "first-quarter 2018 results, 2018 outlook")
H118 = rel("AD64", "h12018", "2018-08-09", R.format("the second quarter of 2018"), "half-year 2018 results, 2018 outlook, the Reebok trademark in 2016")
HR18 = hal("AD65", "hr2018", "2018-08-09", 2018)
BOND = rel("AD66", "bond2018", "2018-09-05", R.format("its equity-neutral convertible bond"), "the bond's terms")
N918 = rel("AD67", "9m2018", "2018-11-07", R.format("the third quarter of 2018"), "nine-month 2018 results, the changed 2018 outlook")
BB1812 = rel("AD68", "bb201812", "2018-12-13", R.format("the first tranche of its share buyback"), "shares bought and price paid")
BB1901 = rel("AD69", "bb201901", "2019-01-07", R.format("the second tranche of its share buyback"), "the 2019 tranche")
Q418 = rel("AD70", "q42018", "2019-03-13", R.format("its 2018 results"), "2018 results, dividend, 2019 outlook")
AR18 = rep("AD71", "ar2018", "2019-03-13", 2018, "2018 accounts, ten-year overview, diluted share count")
Q119 = rel("AD72", "q12019", "2019-05-03", R.format("the first quarter of 2019"), "first-quarter 2019 results, 2019 outlook")
H119 = rel("AD73", "h12019", "2019-08-08", R.format("the second quarter of 2019"), "half-year 2019 results, 2019 outlook")
HR19 = hal("AD74", "hr2019", "2019-08-08", 2019)
N919 = rel("AD75", "9m2019", "2019-11-06", R.format("the third quarter of 2019"), "nine-month 2019 results, 2019 outlook")
BB1912 = rel("AD76", "bb201912", "2019-12-19", R.format("the end of the second buyback tranche"), "shares bought and price paid")
BB2001 = rel("AD77", "bb202001", "2020-01-07", R.format("the third tranche of its share buyback"), "the 2020 tranche")
Q419 = rel("AD78", "q42019", "2020-03-11", R.format("its 2019 results"), "2019 results, proposed dividend, 2020 outlook without the coronavirus")
AR19 = rep("AD79", "ar2019", "2020-03-11", 2019, "2019 accounts, ten-year overview, diluted share count")
STOP = rel("AD80", "bbstop", "2020-03-31", "adidas ad hoc release on its share buyback (company.adidas.com)", "the end of the 2020 buyback")
KFW = rel("AD81", "kfw", "2020-04-14", R.format("a syndicated loan with KfW"), "the loan, the suspension of dividends")
Q120 = rel("AD82", "q12020", "2020-04-27", R.format("the first quarter of 2020"), "first-quarter 2020 results, no outlook for 2020")
MAY20 = rel("AD83", "may2020", "2020-06-04", R.format("its business in May 2020"), "Greater China in May 2020")
H120 = rel("AD84", "h12020", "2020-08-06", R.format("the second quarter of 2020"), "half-year 2020 results, words on the third quarter")
HR20 = hal("AD85", "hr2020", "2020-08-06", 2020)
N920 = rel("AD86", "9m2020", "2020-11-10", R.format("the third quarter of 2020"), "nine-month 2020 results, words on the fourth quarter")
KFW2 = rel("AD87", "kfw2", "2020-11-10", R.format("the end of the KfW loan"), "the new syndicated loan")
RB1 = rel("AD88", "reebok1", "2020-12-14", R.format("strategic alternatives for Reebok"), "the review of Reebok")
RB2 = rel("AD89", "reebok2", "2021-02-16", R.format("the divestiture process for Reebok"), "the decision to divest Reebok")
DIV21 = rel("AD90", "div2021", "2021-02-22", R.format("resuming dividend payments"), "the dividend for 2020")
Q420 = rel("AD91", "q42020", "2021-03-10", R.format("its 2020 results"), "2020 results, dividend, 2021 outlook without Reebok")
AR20 = rep("AD92", "ar2020", "2021-03-10", 2020, "2020 accounts, ten-year overview, 2020 figures without Reebok, strategy to 2025")
Q121 = rel("AD93", "q12021", "2021-05-07", R.format("the first quarter of 2021"), "first-quarter 2021 results from continuing operations, 2021 outlook")
BB2106 = rel("AD94", "bb202106", "2021-06-29", R.format("a new share buyback"), "the buyback of the second half of 2021")
H121 = rel("AD95", "h12021", "2021-08-05", R.format("the second quarter of 2021"), "half-year 2021 results from continuing operations, 2021 outlook")
HR21 = hal("AD96", "hr2021", "2021-08-05", 2021)
RB3 = rel("AD97", "reebok3", "2021-08-12", R.format("the sale of Reebok"), "the agreement to sell Reebok")
BB2110 = rel("AD98", "bb202110", "2021-10-14", R.format("a second share buyback in 2021"), "shares bought, the additional buyback")
N921 = rel("AD99", "9m2021", "2021-11-10", R.format("the third quarter of 2021"), "nine-month 2021 results from continuing operations, 2021 outlook")
BB2112 = rel("AD100", "bb202112", "2021-12-01", R.format("the end of its second share buyback in 2021"), "shares bought and cancelled")
BB25 = rel("AD101", "bb2025", "2021-12-16", R.format("its share buyback until 2025"), "the buyback of 2022 to 2025")
for f in (AR17, AR18, AR19, AR20):
    F["sources"][{s["file"][:-4]: k for k, s in F["sources"].items()}[f]]["title"] = f"adidas Annual Report {f[2:]}"
SID.update({s["file"][:-4]: k for k, s in F["sources"].items()})
F["release_dates"].update({f"AD{n}": f"the day of the results release ({d}); the PDF's last change is stamped {s} UTC" for n, d, s in (
    (62, "March 14", "2018-03-08 18:06"), (65, "August 9", "2018-08-08 12:33"), (71, "March 13", "2019-03-11 12:19"), (74, "August 8", "2019-08-07 09:20"), (79, "March 11", "2020-03-10 09:54"),
    (85, "August 6", "2020-08-04 12:42"), (92, "March 10", "2021-03-09 15:27"), (96, "August 5", "2021-08-04 17:07"))})

# ══════════════════════════════════════════════════════════════════
# 2. The releases' tables: a row's two years; 2017 without the one-time tax effect where the table prints that column too
# ══════════════════════════════════════════════════════════════════
def tab(f, label, last=True):
    """A row of the income statement: the last such row is the one for the months of the year so far."""
    C2 = CHG.replace(r"n\.a\.", r"n\.a\.|n/a")
    p = label + " # # " + C2 + {Q417: r"(?: \(?\d+\)?)? # # " + C2, Q418: " # " + C2}.get(f, "")
    if f == Q418:      # 2018, 2017 as reported, change, 2017 without the tax effect, change
        x = grab(f, p, len(re.findall(p.replace("#", G["N"]), text(f))) - 1)
        return [x[0], x[2]]
    return grab(f, p, len(re.findall(p.replace("#", G["N"]), text(f))) - 1)[-2:]


CONT = r"Diluted earnings per share from continuing operations \(in €\)"
OP = r"Operating (?:profit|\(loss\)/profit|profit/\(loss\))"
# currency-neutral growth is the stated whole percentage for the months of the year so far
CN = {f: sg * grab(f, p) for f, sg, p in (
    (Q417, 1, r"Currency-neutral sales increase #% in 2017"), (Q118, 1, r"Currency-neutral sales increase #% in Q1 2018"), (H118, 1, r"In the first half of 2018, revenues increased #% on a currency-neutral basis"),
    (N918, 1, r"In the first nine months of 2018, revenues increased #% on a currency-neutral basis"), (Q418, 1, r"Currency-neutral sales increase #% in 2018"),
    (Q119, 1, r"Currency-neutral revenues increase #% in Q1 2019"), (H119, 1, r"In the first half of 2019, revenues increased #% on a currency-neutral basis"),
    (N919, 1, r"In the first nine months of 2019, revenues increased #% on a currency-neutral basis"), (Q419, 1, r"Currency-neutral sales increase #% in 2019"),
    (Q120, -1, r"currency-neutral revenues decreased #% in the first quarter"), (H120, -1, r"first half of 2020, revenues decreased #% on a currency-neutral basis"),
    (N920, -1, r"In the first nine months of 2020, revenues decreased #% on a currency-neutral basis"), (Q420, -1, r"Full-year revenues decreased #% in currency-neutral terms"),
    (Q121, 1, r"Currency-neutral revenues increase #% with footwear"), (H121, 1, r"In the first half of 2021, revenues increased #% on a currency-neutral basis"),
    (N921, 1, r"In the first nine months of 2021, revenues increased #% on a currency-neutral basis"))}
P = [("Q4 2017", Q417, "full year 2017"), ("Q1 2018", Q118, "first quarter of 2018"), ("Q2 2018", H118, "first half of 2018"), ("Q3 2018", N918, "first nine months of 2018"),
     ("Q4 2018", Q418, "full year 2018"), ("Q1 2019", Q119, "first quarter of 2019"), ("Q2 2019", H119, "first half of 2019"), ("Q3 2019", N919, "first nine months of 2019"),
     ("Q4 2019", Q419, "full year 2019"), ("Q1 2020", Q120, "first quarter of 2020"), ("Q2 2020", H120, "first half of 2020"), ("Q3 2020", N920, "first nine months of 2020"),
     ("Q4 2020", Q420, "full year 2020"), ("Q1 2021", Q121, "first quarter of 2021"), ("Q2 2021", H121, "first half of 2021"), ("Q3 2021", N921, "first nine months of 2021")]
assert [CN[f] for _, f, _ in P] == [16, 10, 10, 9, 8, 4, 4, 5, 6, -19, -26, -18, -14, 27, 40, 24], CN
# golf hardware and hockey were still in the inventories of the year before: the company states the growth of the inventories it kept
KEPT = {Q417: grab(Q417, r"Inventories from continuing operations increased #%"), Q118: -grab(Q118, r"Inventories from continuing operations decreased #%")}
assert KEPT == {Q417: 2, Q118: -6}
# the latest diluted average share count printed: annual reports and half-year reports; the releases print none
SHR = {Q417: grab(AR17, r"Weighted average number of shares for diluted earnings per and other Asian markets’\)\. The operating segments North share # #")[0],
       H118: grab(HR18, r"Weighted average number of shares for diluted earnings per segments, the operating segments Western Europe, North share # #")[0],
       Q418: grab(AR18, r"Weighted average number of shares for diluted earnings per share # #")[0], H119: grab(HR19, r"Weighted average number of shares for diluted earnings per share # #")[0],
       Q419: grab(AR19, r"Weighted average number of shares for diluted earnings per share # #")[0], H120: grab(HR20, r"Weighted average number of shares for diluted earnings per share # #")[0],
       Q420: grab(AR20, r"payments Weighted average number of shares # #")[0], H121: grab(HR21, r"Weighted average number of shares for diluted earnings # #")[0]}
SHR = {f: x / 1e6 for f, x in SHR.items()}
for a, b in ((Q118, Q417), (N918, H118), (Q119, Q418), (N919, H119), (Q120, Q419), (N920, H120), (Q121, Q420), (N921, H121)):
    SHR[a] = SHR[b]
assert [round(SHR[f], 3) for f in (Q417, H118, Q418, H119, Q419, H120, Q420, H121)] == [204.241, 203.762, 202.045, 198.525, 197.613, 195.266, 195.162, 195.072], SHR
RAW = {f: {"sales": tab(f, "Net sales"), "gross": tab(f, "Gross profit"), "op": tab(f, OP), "inv": G["inv"](f), "eps": tab(f, CONT)} for _, f, _ in P}
WANT = {Q417: ([21218, 18483], [10703, 9100], [2070, 1582], [3692, 3763], [7.00, 5.29]), Q118: ([5548, 5447], [2835, 2702], [746, 637], [3224, 3609], [2.65, 2.26]),
        H118: ([10809, 10485], [5586, 5227], [1338, 1142], [3425, 3644], [4.70, 3.96]), N918: ([16682, 16162], [8631, 8090], [2239, 1938], [3216, 3441], [7.95, 6.65]),
        Q418: ([21915, 21218], [11363, 10703], [2368, 2070], [3445, 3692], [8.45, 7.00]), Q119: ([5883, 5548], [3151, 2835], [875, 746], [3285, 3224], [3.17, 2.65]),
        H119: ([11392, 10809], [6096, 5586], [1518, 1338], [3579, 3425], [5.50, 4.70]), N919: ([17802, 16682], [9435, 8631], [2416, 2239], [3677, 3216], [8.76, 7.95]),
        Q419: ([23640, 21915], [12293, 11363], [2660, 2368], [4085, 3445], [9.70, 8.45]), Q120: ([4753, 5883], [2345, 3151], [65, 875], [4334, 3285], [0.13, 3.17]),
        H120: ([8332, 11392], [4172, 6096], [-268, 1518], [5213, 3579], [-1.33, 5.50]), N920: ([14297, 17802], [7155, 9435], [526, 2416], [4676, 3677], [1.47, 8.76]),
        Q420: ([19844, 23640], [9855, 12293], [751, 2660], [4397, 4085], [2.15, 9.70]), Q121: ([5268, 4381], [2730, 2178], [704, 48], [3938, 4334], [2.60, 0.16]),
        H121: ([10345, 7733], [5362, 3898], [1248, -215], [4054, 5213], [4.52, -0.97]), N921: ([16096, 13294], [8245, 6696], [1920, 520], [3664, 4676], [6.87, 1.61])}
for f, w in WANT.items():
    for k, v in zip(("sales", "gross", "op", "inv", "eps"), w):
        assert RAW[f][k] == v, (f, k, RAW[f][k], v)
for f in RAW:      # the releases name no order backlog
    assert not re.search(r"(?i)(backlog|order book)[^.]{0,120}\d+ ?%", text(f)), (f, "an order backlog figure: read it")
for quarter, f, span in P:
    qn, y, r, day = int(quarter[1]), int(quarter[3:]), RAW[f], DAY[f]
    also = {"also": [SID[{2018: HR18, 2019: HR19, 2020: HR20, 2021: HR21}[y]]]} if qn in (2, 3) else {}      # the half-year report prints the share count
    m = lambda x, i: r[x][i] / r["sales"][i] * 100
    inv_pct = float(KEPT[f]) if f in KEPT else pct(*r["inv"])
    F["prints"].append({
        "quarter": quarter, "fy": y, "q": qn, "published": PUB(f), "source": SID[f], "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}, {G['WHAT'][qn]}", "release_time": F["sources"][SID[f]]["filed"],
        "raw": {**{x: list(r[x]) for x in ("sales", "gross", "op", "inv", "eps")}, **({"inv_kept_pct": inv_pct} if f in KEPT else {})}, "span": span, "sales_b": r["sales"][0] / 1000, "sales_pct": pct(*r["sales"]),
        "cn_pct": CN[f], "backlog_pct": None, "gross_margin": round(m("gross", 0), 2), "gross_margin_bp": round((m("gross", 0) - m("gross", 1)) * 100, 1), "op_margin": round(m("op", 0), 2),
        "op_margin_bp": round((m("op", 0) - m("op", 1)) * 100, 1), "inventory_pct": inv_pct,
        "inventory_gap": round(inv_pct - (r["sales"][0] / r["sales"][1] - 1) * 100, 1) if f in KEPT else round((r["inv"][0] / r["inv"][1] - r["sales"][0] / r["sales"][1]) * 100, 1),
        "eps": r["eps"][0], "eps_prior": r["eps"][1], "eps_pct": pct(*r["eps"]) if r["eps"][1] > 0 else None, "shares_m": round(SHR[f], 3), "margin_guide": None, "next_print": G["NXT"][qn].format(y=y, n=y + 1), **also})

# ══════════════════════════════════════════════════════════════════
# 3. The history vintages: diluted EPS from continuing operations, without goodwill impairment and 2017's one-time tax effect: the company's own figures
# ══════════════════════════════════════════════════════════════════
V_EPS, V_REP, V_SALES, SH, SEG, AC, WHY = {}, {}, {}, dict(G["SH"]), {}, {}, {}
new_eps = {2017: {2016: 5.29, 2017: 7.00}, 2018: {2018: 8.45}, 2019: {2019: 9.70}, 2020: {2020: 2.15}}
new_rep = {2017: 5.38, 2018: 8.42, 2019: 10.00, 2020: 2.21}      # with discontinued operations and the one-offs
ALL = r"Diluted earnings per share from continuing and discontinued operations \(in €\) # # "
for y, f in ((2017, Q417), (2018, Q418), (2019, Q419), (2020, Q420)):
    k = len(re.findall((ALL + CHG).replace("#", G["N"]), text(f))) - 1
    assert grab(f, ALL + CHG, k)[0] == new_rep[y], (y, "EPS as reported")
    V_EPS[y] = {**(V_EPS.get(y - 1) or G["V_EPS"][2016]), **new_eps[y]}
    V_REP[y] = {**(V_REP.get(y - 1) or G["V_REP"][2016]), y: new_rep[y]}
    V_SALES[y] = {**(V_SALES.get(y - 1) or G["V_SALES"][2016]), y: RAW[f]["sales"][0], **({2016: 18483.0} if y == 2017 else {})}
    SH[y] = round(SHR[f], 6)
TEN = {}      # each report's own ten-year overview
for y, f, sl, el in ((2017, AR17, r"Net sales 2, 3 ", r"Diluted earnings 2, 3, 4, 5, 6, 7, 8 \(in €\) "), (2018, AR18, r"Net sales 2, 3 ", r"Diluted earnings 2, 3, 5, 6, 7, 8, 9 \(in €\) "),
                     (2019, AR19, r"Net sales 3, 4 ", r"Diluted earnings 3, 4, 6, 7, 8, 9, 10 \(in €\) "), (2020, AR20, r"Net sales4, 5 ", r"Diluted earnings 4, 5, 7, 8, 9, 10, 11 ")):
    TEN[y] = [grab(f, lab + " ".join("#" * 10)) for lab in (sl, el)]
    for vals, h in zip(TEN[y], (V_SALES[y], V_EPS[y])):
        assert [h[y - i] for i in range(10)] == vals, (y, vals, "the overview differs from the history")
for y, f, q in ((2017, AR17, Q417), (2018, AR18, Q418), (2019, AR19, Q419), (2020, AR20, Q420)):
    pre = tab(q, "Income before taxes")
    ni = [a - b for a, b in zip(tab(q, "Net income from continuing operations"), tab(q, "Net income attributable to non-controlling interests"))]
    AC[y] = {**RAW[q], "pre": pre, "ni": ni, "tax": tab(q, "Income taxes"),
             "cfo": grab(f, r"Net cash generated from operating activities (?=\d,)# #"),
             "ppe": grab(f, "Purchase of property, plant and equipment # #"), "intang": grab(f, "Purchase of trademarks and other intangible assets # #")}
cash = [grab(AR17, r"Net cash/\(net borrowings\) # #"), grab(AR18, r"Net cash # #"), grab(AR19, r"Net cash # #"), grab(AR20, r"Net cash # #")]
assert [c[:2] for c in cash] == [[484, -103], [959, 484], [873, 959], [826, 873]], cash
for y, c in zip((2017, 2018, 2019, 2020), cash):
    AC[y]["debt"] = [-x for x in c[:2]]
ACW = {2017: ([1427, 1080], [2023, 1536], [593, 454], [1648, 1348], [-678, -578], [-74, -64]), 2018: ([1706, 1427], [2378, 2023], [669, 593], [2646, 1648], [-611, -678], [-96, -74]),
       2019: ([1916, 1706], [2558, 2378], [640, 669], [2819, 2686], [-598, -611], [-110, -96]), 2020: ([418, 1916], [575, 2558], [146, 640], [1486, 2819], [-379, -598], [-64, -110])}
for y, w in ACW.items():
    for k, v in zip(("ni", "pre", "tax", "cfo", "ppe", "intang"), w):
        assert AC[y][k] == v, (y, k, AC[y][k], v)
for y, q in ((2017, Q417), (2018, Q418), (2019, Q419), (2020, Q420)):
    br = " brand" if y == 2017 else ""
    SEG[y] = [(n, *grab(q, n + br + " # # " + CHG + " " + CHG, 1)) for n in ("adidas", "Reebok")]      # the full year's table is the second
    assert abs(sum(r[1] for r in SEG[y]) - AC[y]["sales"][0]) < 400, (y, SEG[y])      # other businesses are in neither brand
assert [SEG[y][1][1:] for y in SEG] == [(1843, 1770), (1687, 1843), (1748, 1687), (1409, 1748)], SEG
DPS = {2017: 2.60, 2018: 3.35, 2019: 3.85, 2020: 3.00}
for y, f in ((2017, Q417), (2018, Q418), (2019, Q419), (2020, Q420)):
    assert grab(f, r"paying a dividend of € # per dividend-entitled share") == DPS[y], (y, "dividend")
for f in (AR17, AR18, AR19, AR20):
    cyc = re.findall(r"(?i).{40}\bcyclical.{20}", text(f))
    assert cyc == [] or (f == AR17 and len(cyc) == 1 and "ongoing cyclical recovery" in cyc[0]), (f, cyc, "read the wording first")
quote(AR17, "misjudging consumer demand at the time of")
quote(AR18, "misjudging consumer demand at the time of")
quote(AR19, "Consumer demand changes can be sudden and unexpected")
quote(AR20, "Consumer demand changes can be sudden and unexpected")
for y in (2017, 2018):
    WHY[y] = f"the company carries inventory risks from 'misjudging consumer demand' when it plans production (Annual Report {y}), which nowhere calls the business cyclical"
for y in (2019, 2020):
    WHY[y] = f"'Consumer demand changes can be sudden and unexpected' (Annual Report {y}), which nowhere calls the business cyclical"


def norm(fy):
    t = [f"from continuing operations from 2013 (Rockport{'' if fy < 2016 else ', and from 2016 golf hardware and hockey,'} sold)",
         "without goodwill impairment in 2012 to 2015 and the one-time tax effect of 2017", "2011 as restated"]
    return "diluted EPS as published, per share after the 4-for-1 split of June 2006: " + "; ".join(t)


G["actuals"].__globals__.update(AC=AC, V_EPS=V_EPS, SEG=SEG)      # the same annual ratios as before
holds = [x for x in G["holds"] if x[1] >= 2008] + [(Q417, 2016), (Q418, 2017), (Q419, 2018)]
for fy, f, q in ((2017, AR17, Q417), (2018, AR18, Q418), (2019, AR19, Q419), (2020, AR20, Q420)):
    ys = range(fy - 9, fy + 1)
    act = G["actuals"](fy)
    if fy == 2017:
        act["tax_note"] = act["tax_note"].replace("income taxes €593M", "income taxes €593M without the one-time tax effect")
    F["history_vintages"].append({
        "published": PUB(f), "sources": [SID[f], SID[q]] + [SID[x] for x, y in holds if y in ys and PUB(x) < PUB(f)], "company": "adidas AG", "exchange": "Xetra", "listed_symbol": "ADS",
        "fy_label": f"FY{fy % 100:02d}", "business_line": "sports footwear, apparel and equipment under the adidas and Reebok brands" + (" (Reebok to be divested)" if fy == 2020 else ""),
        "eps_normalized": {str(y): V_EPS[fy][y] for y in ys}, "eps_reported": {str(y): V_REP[fy][y] for y in ys}, "revenue_eur_b": {str(y): V_SALES[fy][y] / 1000 for y in ys},
        "revenue_label": "net sales, from continuing operations from 2013 (from 2016 without golf hardware and hockey), 2011 as restated (the report's ten-year overview)",
        "shares_m": {str(y): SH[y] for y in ys}, "margin_signal_name": "Operating margin change", **act, "dividend_annual": DPS[fy], "dividend_note": f"the dividend for {fy}, as proposed",
        "kind": "DURABLE", "why": WHY[fy], "pe_window_start": f"{fy - 9}-01-01", "normalization": norm(fy)})
F["dividends"] += [{"published": PUB(f), "source": SID[f], "annual": DPS[y], "note": f"the dividend for {y}, as proposed"} for y, f in ((2017, Q417), (2018, Q418), (2019, Q419))]
quote(KFW, "suspension of dividend payments")
quote(KFW, "de facto suspends dividend payments for the duration of the facility")
F["dividends"].append({"published": PUB(KFW), "source": SID[KFW], "annual": 0.0, "note": "dividend payments suspended for the duration of the KfW loan (14 April 2020)"})
quote(HR20, "waiving the payment of a dividend")
quote(DIV21, "a dividend of € 3.00 per dividend-entitled share for the financial year 2020")
F["dividends"] += [{"published": PUB(f), "source": SID[f], "annual": 3.0, "note": "the dividend for 2020, as proposed"} for f in (DIV21, Q420)]

# ══════════════════════════════════════════════════════════════════
# 4. Outlooks: the fields of 2014-2017. A year for which the company says that it can give no outlook has none: 'withdrawn' voids the fields before it.
# ══════════════════════════════════════════════════════════════════
bn = lambda f, p: [round(x * 1000, 1) for x in grab(f, p)]
NI = r"to a level between € # billion and € # billion"
for f, doc in ((Q417, "annual 2017 release"), (Q118, "first-quarter 2018 release"), (H118, "half-year 2018 release")):
    assert bn(f, NI) == [1615, 1675] and grab(f, r"increase at a rate of around #% on a currency- ?neutral basis") == 10 and grab(f, r"to a level between #% and #% \(2017") == [10.3, 10.5], f
    g_(2018, f, doc, "currency-neutral sales up around 10%, gross margin 'up to 50.7%', operating margin 10.3% to 10.5%, net income from continuing operations up 13% to 17% to €1,615M to €1,675M",
       ni=[1615, 1675], shares=SHR[f], sales_cn=[10.0, 10.0], op_margin=[10.3, 10.5])
assert grab(N918, r"to grow between #% and #%, at the lower end of the communicated range") == [8, 9] and bn(N918, r"to reach between € # billion and € # billion") == [1660, 1720]
assert grab(N918, r"to a level around #% \(previously") == 10.8
g_(2018, N918, "nine-month 2018 release", "currency-neutral sales up 8% to 9% (before: around 10%), gross margin 'up to 51.4%', operating margin around 10.8% (before: 10.3% to 10.5%), net income from continuing operations up 16% to 20% "
   "to €1,660M to €1,720M (before: €1,615M to €1,675M)", ni=[1660, 1720], shares=SHR[N918], sales_cn=[8.0, 9.0], op_margin=[10.8, 10.8])
for f, doc in ((Q418, "annual 2018 release"), (Q119, "first-quarter 2019 release"), (H119, "half-year 2019 release"), (N919, "nine-month 2019 release")):
    assert bn(f, r"level between € # billion and € # billion, reflecting") == [1880, 1950] and grab(f, r"at a rate of between #% and #% on a currency-neutral") == [5, 8] and grab(f, r"between #% and #% \(2018: 10\.8%\)") == [11.3, 11.5], f
    quote(f, "mpact from the application of the new reporting standard IFRS 16")
    quote(f, "around € 35 million on the company’s net income from continuing operations")
    g_(2019, f, doc, "currency-neutral sales up 5% to 8%, gross margin around 52.0%, operating margin 11.3% to 11.5%, net income from continuing operations up 10% to 14% to €1,880M to €1,950M, without the effect of the new lease standard "
       "(around -€35M)", ni=[1880, 1950], shares=SHR[f], sales_cn=[5.0, 8.0], op_margin=[11.3, 11.5])
assert bn(Q419, r"level between € # billion and € # billion, reflecting") == [2100, 2160] and grab(Q419, r"at a rate of between #% and #% on a currency-neutral") == [6, 8] and grab(Q419, r"to a level between #% and #%\. This") == [11.5, 11.8]
quote(Q419, "is subject to change as it does not reflect the impact of the coronavirus outbreak")
g_(2020, Q419, "annual 2019 release", "currency-neutral sales up 6% to 8%, gross margin slightly lower, operating margin 11.5% to 11.8%, net income from continuing operations up 10% to 13% to €2,100M to €2,160M; 'subject to change as it does not "
   "reflect the impact of the coronavirus outbreak'", ni=[2100, 2160], shares=SHR[Q419], sales_cn=[6.0, 8.0], op_margin=[11.5, 11.8])
# the sentence that no outlook with the coronavirus can be given stands first in the release of 14 April 2020, then in the quarter's: the outlook ends with the first
quote(KFW, "its impact on the company’s business cannot be predicted at this point in time")
quote(KFW, "came to a complete standstill")
g_(2020, KFW, "release of 14 April 2020", "none: 'still not able to provide an outlook for the full year 2020 that includes this impact' (coronavirus); wholesale and physical retail 'came to a complete standstill' in most markets", withdrawn=True)
quote(Q120, "adidas is still not able to provide an outlook for the full year 2020 that includes this impact")
quote(Q120, "more than 40% below the prior year level and the operating result to be negative")
g_(2020, Q120, "first-quarter 2020 release", "none: 'still not able to provide an outlook for the full year 2020 that includes this impact' (coronavirus); second quarter: currency-neutral sales more than 40% lower, an operating loss", withdrawn=True)
quote(H120, "still not able to provide a full-year outlook including the coronavirus impact")
quote(H120, "down at a mid- to high-single-digit rate")
quote(H120, "a profit of between € 600 million and € 700 million")
g_(2020, H120, "half-year 2020 release", "none: 'still not able to provide a full-year outlook including the coronavirus impact'; third quarter: sales down at a mid- to high-single-digit rate, operating profit €600M to €700M", withdrawn=True)
quote(N920, "implying a low- to mid-single-digit currency-neutral revenue decline")
quote(N920, "operating profit is anticipated to be between € 100 million and € 200 million")
g_(2020, N920, "nine-month 2020 release", "none for the year; fourth quarter: currency-neutral sales down at a low- to mid-single-digit rate, operating profit €100M to €200M", withdrawn=True)
# from the Annual Report 2020 the outlook is on the business without Reebok: its 2020 base is stated there (sales €18.435B, operating margin 4.0%)
assert grab(AR20, r"Net sales \(€ in billions\) #") == 18.435 and grab(AR20, r"Operating margin #% between 9% and 10%") == 4.0
quote(AR20, "2020 excluding Reebok")
quote(Q121, "between 9% and 10% (2020: 4.0%)")
quote(Q420, "the company’s outlook excludes Reebok")
base21 = {"sales_base_b": 18.435, "op_margin_base": 4.0, "op_margin_base_note": "2020 without Reebok, as the Annual Report 2020 states it"}
LV = r"to a level of between € # billion and € # billion"
assert bn(Q420, LV) == bn(Q121, LV) == [1250, 1450]
quote(Q420, "increase at a mid- to high-teens rate on a currency-neutral basis")
quote(Q420, "to a level of between 9% and 10%")
quote(Q121, "increase at a high-teens rate in 2021")
g_(2021, Q420, "annual 2020 release", "without Reebok: currency-neutral sales up at a mid- to high-teens rate, gross margin around 52%, operating margin 9% to 10%, net income from continuing operations €1,250M to €1,450M",
   ni=[1250, 1450], shares=SHR[Q420], op_margin=[9.0, 10.0], **base21)
g_(2021, Q121, "first-quarter 2021 release", "without Reebok: currency-neutral sales up at a high-teens rate (before: mid- to high-teens), gross margin around 52.0%, operating margin 9% to 10%, net income from continuing operations €1,250M to €1,450M",
   ni=[1250, 1450], shares=SHR[Q121], op_margin=[9.0, 10.0], **base21)
assert bn(H121, LV) == [1400, 1500] and grab(H121, r"to a level of between #% and #% \(previously") == [9.5, 10]
quote(H121, "increase at a rate of up to 20%")
g_(2021, H121, "half-year 2021 release", "without Reebok: currency-neutral sales 'up to 20%' higher (before: high-teens), gross margin around 52.0%, operating margin 9.5% to 10% (before: 9% to 10%), net income from continuing operations "
   "€1,400M to €1,500M (before: €1,250M to €1,450M)", ni=[1400, 1500], shares=SHR[H121], op_margin=[9.5, 10.0], **base21)
quote(N921, "growth is now anticipated to come in at the lower end of this range")
assert grab(N921, r"ranges of between #% and #% \(operating margin\)") == [9.5, 10] and bn(N921, r"and between € # billion and € # billion \(net income") == [1400, 1500]
g_(2021, N921, "nine-month 2021 release", "without Reebok: currency-neutral sales 'up to 20%' higher, operating margin 9.5% to 10% and net income from continuing operations €1,400M to €1,500M, each now at 'the lower end'; gross margin 50.5% to 51.0% "
   "(before: around 52%)", ni=[1400, 1500], shares=SHR[N921], op_margin=[9.5, 10.0], **base21)

# ══════════════════════════════════════════════════════════════════
# 5. Notes: each lasts until the next annual report
# ══════════════════════════════════════════════════════════════════
rb = lambda y: f"sales €{SEG[y][1][1]:,.0f}M, {pct(*SEG[y][1][1:]):+.1f}% in euros"
note("reebok", Q417, f"Reebok brand: {rb(2017)}, up 4% currency-neutral in 2017", "Reebok brand grew 4%")
note("tax", Q417, "One-time tax effect of €76M in 2017 (US tax reform): diluted EPS from continuing operations €6.63 with it, €7.00 without it (the figure used)",
     "negative one-time tax impact in the amount of € 76 million", "(in €) 6.63 5.29 25.2 % 7.00 5.29")
note("perimeter", Q417, "Golf hardware and hockey, sold in 2017, are in discontinued operations: a loss of €254M in 2017, outside the EPS used; 2016 is restated", "amounted to € 254 million (2016: € 62 million)")
note("buyback", Q417, "Share buyback: up to €3.0B until 11 May 2021, up to €1.0B of it in 2018", "multi-year share buyback program of up to € 3.0 billion in total until May 11, 2021", "up to € 1.0 billion in 2018")
note("next_year", Q417, "Targets for 2020 raised (14 March 2018): net income up 22% to 24% a year on average from 2015, operating margin 'up to 11.5%'", "(previously: 20% to 22%) between 2015 and 2020", "operating margin of up to 11.5% by 2020")
note("trademark", H118, "Reebok trademark: an impairment in the mid-triple-digit millions of euros is recognized for 2016 after the enforcement panel's review; it changes no figure of 2018", "in an amount in the mid-triple- digit million euro range",
     "retrospectively recognized an impairment of intangible assets related to the Reebok trademark in 2016")
note("bond", BOND, "Equity-neutral convertible bond of €500M (5 September 2018), settled in cash: no new shares", "placed a € 500 million equity-neutral convertible bond", "will not result in the issuance of any new shares")
note("buyback", BB1812, "Share buyback, 2018 tranche: 5.1 million shares bought for €1.0B at €196.45 on average", "bought back 5.1 million shares", "The average purchase price per share was € 196.45")
note("buyback", BB1901, "Share buyback, 2019 tranche (7 January 2019): around €800M", "around € 800 million in 2019")
note("reebok", Q418, f"Reebok brand: {rb(2018)}, down 3% currency-neutral in 2018", "Reebok brand sales were down 3% versus the prior year")
note("supply", Q418, "Supply shortages in mid-priced apparel are expected to cost 1 to 2 points of growth in 2019; first half up 3% to 4%", "anticipated to be between 1 and 2 percentage points", "growth of between 3% and 4% in the first half of 2019")
quote(AR18, "the amount of € 1,470 million was adjusted according to IAS 8")
note("trademark", AR18, "The impairment of the Reebok trademark for 2016 is in the opening balance sheet of 2017; the ten-year overview keeps 2016's EPS from continuing operations at €5.29", "to € 898 million at December 31, 2016")
note("buyback", BB1912, "Share buyback, 2019 tranche: 3.2 million shares bought for €815M at €252.80 on average", "bought back 3.2 million shares", "The average purchase price per share was € 252.80")
note("buyback", BB2001, "Share buyback, 2020 tranche (7 January 2020): up to €1.0B", "€ 1.0 billion in 2020")
note("reebok", Q419, f"Reebok brand: {rb(2019)}, up 2% currency-neutral in 2019", "with currency-neutral revenues up 2% versus the prior year")
note("leases", Q419, "New lease standard in 2019: €54M less net income; without it net income from continuing operations is €1,972M (EPS used as published, €9.70)", "in the amount of € 54 million in 2019", "grew 15% to € 1.972 billion in 2019")
note("corona", Q419, "Coronavirus (11 March 2020): Greater China sales €0.8B to €1.0B lower in the first quarter, operating profit there €0.4B to €0.5B lower", "between € 0.8 billion and € 1.0 billion below the prior year level",
     "decline between € 0.4 billion and € 0.5 billion in the first quarter")
note("buyback", STOP, "Share buyback stopped for the rest of 2020 (31 March 2020)", "formally stop the repurchasing of adidas shares for the remainder of the year")
note("loan", KFW, "Syndicated loan of €3.0B with the state bank KfW approved (14 April 2020); dividends and buybacks stop while it runs; no outlook for 2020 that includes the coronavirus", "amounting to € 3.0 billion at customary market conditions",
     "adidas is still not able to provide an outlook for the full year 2020 that includes this impact")
note("corona", Q120, "Coronavirus (27 April 2020): more than 70% of the stores are closed", "more than 70% of the company’s store fleet is still closed")
note("corona", MAY20, "Coronavirus (4 June 2020): sales in Greater China grew again in May; two thirds of the stores are at least partly open", "turned positive for the month of May", "two-thirds of the global store fleet are at least partially open")
note("corona", H120, "Coronavirus: charges of around €500M in the first half of 2020 (order cancellations, allowances, stores and the Reebok trademark); no figure without them is given", "with a combined negative impact of around € 500 million")
note("loan", KFW2, "The KfW loan is replaced by a €1.5B loan of partner banks (10 November 2020)", "secured a new € 1.5 billion syndicated loan with several of its partner banks")
note("reebok_sale", RB1, "Reebok: strategic alternatives under review, a sale or keeping it (14 December 2020)", "both a potential sale of Reebok as well as Reebok remaining a part of the company")
note("reebok_sale", RB2, "Reebok is to be divested and reported in discontinued operations from the first quarter of 2021 (16 February 2021)", "begin a formal process aimed at divesting Reebok", "discontinued operations from the first quarter 2021 onwards")
note("reebok", Q420, f"Reebok brand: {rb(2020)}, down 16% currency-neutral in 2020", "Reebok 1,409 1,748 (19.4%) (16.1%)")
note("corona", Q420, "Coronavirus: charges of around €500M in 2020 (order cancellations, allowances, stores and the Reebok trademark) are in the EPS of €2.15; no figure without them is given", "with a combined negative impact of around € 500 million during the year")
note("next_year", AR20, "Own the Game (10 March 2021): the strategy to 2025", "‘Own the Game’ is our strategy that guides us through to 2025")
note("reebok_sale", Q420, "Reebok is to be divested: without it 2020 sales are €18,435M, the operating margin 4.0% and net income from continuing operations €461M; its stranded costs of around €250M are inside the 2021 outlook",
     "In 2021, these costs are expected to amount to around € 250 million on the operating profit level")
quote(AR20, "429 (32) 461")
note("perimeter", Q121, "Reebok is in discontinued operations from the first quarter of 2021; 2020 is restated in the income statement, not in the inventories, whose fall is 'supported by the deconsolidation of Reebok'",
     "supported by the deconsolidation of Reebok", "all figures related to the 2020 financial year refer to the company’s continuing operations")
note("buyback", BB2106, "Share buyback in the second half of 2021: up to €550M (29 June 2021)", "buy back shares worth up to € 550 million until the end of the year")
note("reebok_sale", RB3, "Agreement of 12 August 2021 to sell Reebok to Authentic Brands Group for up to €2.1B, to close in the first quarter of 2022", "for a total consideration of up to € 2.1 billion", "expected to occur in the first quarter of 2022")
note("buyback", BB2110, "Share buyback: 1,851,522 shares bought for €550M by 30 September 2021; €450M more until the end of the year", "1,851,522 shares for a total amount of € 550 million", "buy back shares worth € 450 million")
note("buyback", BB2112, "Share buyback in 2021: 3,471,205 shares bought for €1B; 8,316,186 treasury shares cancelled", "3,471,205 shares for a total amount of € 1 billion in 2021", "a total of 8,316,186 treasury shares have been cancelled")
note("buyback", BB25, "Share buyback of up to €4B from January 2022 to 2025 (16 December 2021), after 3,471,205 shares for €1B in 2021", "in an amount of up to € 4 billion until 2025")

# ══════════════════════════════════════════════════════════════════
# 6. The live themes, read on each annual report in force. ECOMMERCE: the Annual Report 2017 is the first whose risks name the substitution of physical
#    retail by digital commerce, so the theme is on the watch list from it on (the NKE and LOW rule: company-acknowledged, no market read)
# ══════════════════════════════════════════════════════════════════
SUB = {AR17: ("substitution of physical retail stores by digital commerce", "increasing"), AR18: ("substitution of physical retail stores by digital commerce", "increasing"),
       AR19: ("experiencing increasing substitution of physical retail", "increasing"), AR20: ("experiencing rapid substitution of physical retail stores by digital commerce platforms", "rapid")}
quote(AR17, "changing retail industry, which is experiencing increasing")
quote(AR18, "changing retail industry, which is experiencing increasing")
quote(AR19, "stores by digital commerce platforms")
OWN = {AR17: ("our single biggest store available to", "the company sells online itself: its own e-commerce channel is 'our single biggest store'"),
       AR18: ("with a 36% increase", "the company sells online itself: its own e-commerce grew 36% in 2018"),
       AR19: ("our single biggest store available to", "the company sells online itself: its own e-commerce channel is 'our single biggest store'"),
       AR20: ("e-commerce business was up 53% on a currency-neutral basis for the full year", "the company sells online itself: its own e-commerce grew 53% currency-neutral in 2020")}
for f in SUB:
    y = f[2:]
    quote(f, SUB[f][0])
    quote(f, OWN[f][0])
    how = SUB[f][1]
    F["theme_reads"].append({
        "theme": "ECOMMERCE", "published": PUB(f), "source": SID[f], "applies": False, "text": f"the Annual Report {y} names the substitution of physical retail by digital commerce as a risk: on the watch list",
        "watch": {"doc": f"Annual Report {y}", "risk": f"the retail industry 'is experiencing {how} substitution of physical retail stores by digital commerce platforms'", "offering": OWN[f][1]}})
    cloud = len(re.findall(r"(?<![A-Za-z])[Cc]loud(?!foam)", text(f)))
    assert cloud == {AR17: 3, AR18: 2, AR19: 1, AR20: 0}[f], (f, cloud, "read the cloud wording")
    assert not re.search(r"(?i)\bstreaming\b|energy transition|stranded assets|electric (?:vehicle|car)|e-mobility|bitcoin|crypto(?!graph)", text(f)), f
    F["theme_reads"] += [{"theme": k, "published": PUB(f), "source": SID[f], "applies": False, "text": t} for k, t in (
        ("CLOUD", f"the Annual Report {y} never names it" if not cloud else f"the Annual Report {y} names it only as software that the company uses"), ("STREAMING", f"the Annual Report {y} never names it"),
        ("ENERGY_TRANSITION", f"the Annual Report {y} names no such risk"), *((("EV", f"the Annual Report {y} never names it"),) if f != AR17 else ()),
        *((("CRYPTO", f"the Annual Report {y} never names it"),) if f in (AR19, AR20) else ()))]

# ══════════════════════════════════════════════════════════════════
# 7. The price series against the reports
# ══════════════════════════════════════════════════════════════════
for f, y1 in ((AR17, 2017), (AR18, 2018), (AR19, 2019), (AR20, 2020)):
    F["price_basis"]["year_end"][SID[f]] = {str(y1 - i): x for i, x in enumerate(grab(f, r"Share price at year-end \(in €\) # # #"))}
assert [F["price_basis"]["year_end"][SID[f]][f[2:]] for f in (AR17, AR18, AR19, AR20)] == [167.15, 182.40, 289.80, 297.90]
F["price_basis"]["note"] += ". Those of 2017-2020 agree too"
F["_doc"] = F["_doc"].replace("2008-2017, generated by retro/generators/ads/gen_ads.py, gen_ads_2010.py and gen_ads_2014.py", "2008-2021, generated by retro/generators/ads/gen_ads.py, gen_ads_2010.py, gen_ads_2014.py and gen_ads_2018.py")
assert "gen_ads_2018.py" in F["_doc"]

# ── every earlier fact unchanged ──
for k, v in BASE.items():
    if isinstance(v, list):
        assert F[k][:len(v)] == v, (k, "an earlier fact changed")
        assert all(x.get("published", "9") > "2018-01-01" for x in F[k][len(v):]), k
        assert [x["published"] for x in F[k][len(v):] if "published" in x] == sorted(x["published"] for x in F[k][len(v):] if "published" in x), (k, "not in date order")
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
