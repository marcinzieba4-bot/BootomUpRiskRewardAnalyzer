#!/usr/bin/env python3
"""
Extend retro/facts/ADS.json (adidas AG, Xetra: ADS, euros) to 2022-2026 from the documents' converted text. This one writes the sheet.

    python3 retro/generators/ads/fetch_ads.py DIR
    python3 -I retro/generators/ads/gen_ads_2022.py DIR [--check]

It runs gen_ads_2018.py (which runs the three before it) into a scratch file, appends the later sources, vintages, prints, outlooks, notes and readings, and
asserts that every earlier fact is unchanged. Every figure is read by a pattern in its own document; every quotation is asserted and listed for verbatim.py.
Every results release of the range was reached, so nothing is added to 'unreached_prints'.

An annual report whose file was made or changed after the results day counts from the file's date, so the figures of a vintage come from the results release
and the fact sheet and financial supplement of the same day; the reports' words ('report_texts', 'theme_reads') count from the file.
"""
import json
import os
import re
import runpy
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
D, CHECK = sys.argv[1], "--check" in sys.argv
_tmp = os.path.join(tempfile.mkdtemp(), "ADS2018.json")
os.environ["ADS_OUT_2018"] = _tmp
sys.argv = [os.path.join(HERE, "gen_ads_2018.py"), D]
G = runpy.run_path(sys.argv[0])
G = {**G["G"], **G}      # with the names of the generators before it
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), "retro", "facts", "ADS.json")
quote, grab, source, nxt, pct, text, SID, PUB, rel, note, g_ = (G[k] for k in ("quote", "grab", "source", "nxt", "pct", "text", "SID", "PUB", "rel", "note", "g_"))
F, BASE, DAY, MON, CHG, N = G["F"], json.load(open(_tmp, encoding="utf-8")), G["DAY"], G["MON"], G["CHG"], G["N"]

# ══════════════════════════════════════════════════════════════════
# 1. Sources, in the order of their release: each counts from the trading day after it
# ══════════════════════════════════════════════════════════════════
R = "adidas release on {} (company.adidas.com)"
_n = [101]


def sid():
    _n[0] += 1
    return f"AD{_n[0]}"


rl = lambda f, day, what, supports: rel(sid(), f, day, R.format(what), supports)


def day_doc(f, day, title, supports, how="published with the results"):
    """A document without a printed date: its file was made by the day of the results release."""
    DAY[f] = day
    return source(sid(), f, title, supports, nxt(day), f"{how} on {day}, {G['NEXT']}")


sheet = lambda y, day: (day_doc(f"fs{y}", day, f"adidas Fact Sheet Full Year {y}", f"diluted share count of {y}, share price at the year-end"),
                        day_doc(f"su{y}", day, f"adidas Financial Supplement {y}", f"{y} cash flow, income taxes, minority interests"))
report = lambda y, day, how: day_doc(f"ar{y}", day, f"adidas Annual Report {y}", f"risk report and words of the Annual Report {y}, ten-year overview", how)
half = lambda y, day: day_doc(f"hr{y}", day, f"adidas Half Year Report {y}", f"diluted share count of the first half of {y}")

BB2201 = rl("bb202201", "2022-01-10", "the start of its share buyback until 2025", "the tranche of the first quarter of 2022")
RB4 = rl("reebok4", "2022-03-01", "the completed sale of Reebok", "the closing, a further buyback")
Q421 = rl("q42021", "2022-03-09", "its 2021 results", "2021 results, 2020 without Reebok, dividend, 2022 outlook")
FS21, SU21 = sheet(2021, "2022-03-09")
AR21 = report(2021, "2022-03-18", "the hosted file was made after the results day,")
Q122 = rl("q12022", "2022-05-06", "the first quarter of 2022", "first-quarter 2022 results, 2022 outlook")
OL2207 = rl("ol202207", "2022-07-26", "its changed 2022 outlook", "the lower 2022 outlook, preliminary second-quarter figures")
H122 = rl("h12022", "2022-08-04", "the second quarter of 2022", "half-year 2022 results, 2022 outlook")
HR22 = half(2022, "2022-08-04")
CEO1 = rl("ceo2022", "2022-08-22", "a change of its chief executive", "the search for a new chief executive")
BB2210 = rl("bb202210", "2022-10-17", "the end of its second share buyback in 2022", "shares bought and to be cancelled")
OL2210 = rl("ol202210", "2022-10-20", "preliminary third-quarter 2022 results", "the lower 2022 outlook, one-off costs")
YE = rl("yeezy", "2022-10-25", "the end of its partnership with Ye", "the end of the Yeezy business")
CEO2 = rl("ceo2023", "2022-11-08", "its new chief executive", "the appointment of Bjørn Gulden")
N922 = rl("9m2022", "2022-11-09", "the third quarter of 2022", "nine-month 2022 results, the lower 2022 outlook")
OL2302 = rl("ol202302", "2023-02-09", "its 2023 outlook", "the 2023 outlook, preliminary 2022 figures")
Q422 = rl("q42022", "2023-03-08", "its 2022 results", "2022 results, one-off costs, dividend, 2023 outlook")
FS22, SU22 = sheet(2022, "2023-03-08")
AR22 = report(2022, "2023-03-08", "published with the results")
Q123 = rl("q12023", "2023-05-05", "the first quarter of 2023", "first-quarter 2023 results, 2023 outlook")
OL2307 = rl("ol202307", "2023-07-24", "preliminary second-quarter 2023 results", "the changed 2023 outlook")
H123 = rl("h12023", "2023-08-03", "the second quarter of 2023", "half-year 2023 results, 2023 outlook")
HR23 = half(2023, "2023-08-03")
OL2310 = rl("ol202310", "2023-10-17", "preliminary third-quarter 2023 results", "the changed 2023 outlook")
N923 = rl("9m2023", "2023-11-08", "the third quarter of 2023", "nine-month 2023 results, 2023 outlook")
PRE2401 = rl("pre202401", "2024-01-31", "preliminary 2023 results", "preliminary 2023 figures, 2024 outlook, the Yeezy inventory kept")
Q423 = rl("q42023", "2024-03-13", "its 2023 results", "2023 results, dividend, 2024 outlook")
FS23, SU23 = sheet(2023, "2024-03-13")
OL2404 = rl("ol202404", "2024-04-16", "preliminary first-quarter 2024 results", "the higher 2024 outlook")
Q124 = rl("q12024", "2024-04-30", "the first quarter of 2024", "first-quarter 2024 results, 2024 outlook")
AR23 = report(2023, "2024-04-30", "the hosted file was made on 2024-04-29 and uploaded")
OL2407 = rl("ol202407", "2024-07-16", "preliminary second-quarter 2024 results", "the higher 2024 outlook")
H124 = rl("h12024", "2024-07-31", "the second quarter of 2024", "half-year 2024 results, 2024 outlook")
HR24 = half(2024, "2024-07-31")
OL2410 = rl("ol202410", "2024-10-15", "preliminary third-quarter 2024 results", "the higher 2024 outlook")
N924 = rl("9m2024", "2024-10-29", "the third quarter of 2024", "nine-month 2024 results, 2024 outlook")
PRE2501 = rl("pre202501", "2025-01-21", "preliminary 2024 results", "preliminary 2024 figures")
Q424 = rl("q42024", "2025-03-05", "its 2024 results", "2024 results, dividend, 2025 outlook")
FS24, SU24 = sheet(2024, "2025-03-05")
AR24 = report(2024, "2025-03-18", "the hosted file was last changed on 2025-03-17 and uploaded")
PRE2504 = rl("pre202504", "2025-04-23", "preliminary first-quarter 2025 results", "preliminary first-quarter figures")
Q125 = rl("q12025", "2025-04-29", "the first quarter of 2025", "first-quarter 2025 results, 2025 outlook")
H125 = rl("h12025", "2025-07-30", "the second quarter of 2025", "half-year 2025 results, 2025 outlook")
HR25 = half(2025, "2025-07-30")
SUH25 = day_doc("suh12025", "2025-07-30", "adidas Financial Supplement, first half of 2025", "half-year 2025 income statement and balance sheet")
OL2510 = rl("ol202510", "2025-10-21", "preliminary third-quarter 2025 results", "the higher 2025 outlook")
N925 = rl("9m2025", "2025-10-29", "the third quarter of 2025", "nine-month 2025 results, 2025 outlook")
SUN25 = day_doc("su9m2025", "2025-10-29", "adidas Financial Supplement, first nine months of 2025", "nine-month 2025 income statement and balance sheet")
PRE2601 = rl("pre202601", "2026-01-29", "preliminary 2025 results and a share buyback", "preliminary 2025 figures, the 2026 buyback")
Q425 = rl("q42025", "2026-03-04", "its 2025 results", "2025 results, dividend, 2026 outlook, mid-term outlook")
FS25, SU25 = sheet(2025, "2026-03-04")
Q126 = rl("q12026", "2026-04-29", "the first quarter of 2026", "first-quarter 2026 results, 2026 outlook")
BB2606 = rl("bb202606", "2026-06-23", "the second tranche of its 2026 share buyback", "the tranche, shares bought")
H126 = rl("h12026", "2026-07-30", "the second quarter of 2026", "half-year 2026 results, the higher 2026 sales outlook")
HR26 = half(2026, "2026-07-30")
AR25 = report(2025, "2026-09-28", "the hosted file was last changed on 2026-09-25 and uploaded")
OL2610 = rl("ol202610", "2026-10-20", "preliminary third-quarter 2026 results", "the higher 2026 outlook")
N926 = rl("9m2026", "2026-10-29", "the third quarter of 2026", "nine-month 2026 results, 2026 outlook")
SID.update({s["file"][:-4]: k for k, s in F["sources"].items()})
F["release_dates"].update({SID[f]: x for f, x in (
    (FS21, "with the results (March 9); the PDF is stamped 2022-03-03 15:36 UTC"), (SU21, "with the results (March 9); the PDF is stamped 2022-03-08 14:34 UTC"),
    (AR21, "results on March 9; the hosted PDF was made on 2022-03-18 15:46 UTC and last changed 16:10 UTC, so its words count from the next trading day"),
    (HR22, "August 4; the PDF's last change is stamped 2022-08-03 18:37 UTC"), (FS22, "with the results (March 8); the PDF is stamped 2023-03-07 17:45 UTC"),
    (SU22, "with the results (March 8); the PDF is stamped 2023-03-03 12:08 UTC"), (AR22, "the day of the results release (March 8); the PDF's last change is stamped 2023-03-07 18:20 UTC"),
    (HR23, "August 3; the PDF is stamped 2023-08-03 05:13 UTC"), (FS23, "with the results (March 13); the PDF is stamped 2024-03-12 10:15 UTC"), (SU23, "with the results (March 13); the PDF is stamped 2024-03-12 10:53 UTC"),
    (AR23, "results on March 13; the hosted PDF was made on 2024-04-29 07:23 UTC and its address carries the upload stamp 2024-04-30 14:25 UTC, so its words count from the next trading day"),
    (HR24, "July 31; the PDF is stamped 2024-07-30 16:21 UTC"), (FS24, "with the results (March 5); the PDF is stamped 2025-03-03 10:20 UTC"), (SU24, "with the results (March 5); the PDF is stamped 2025-03-04 17:09 UTC"),
    (AR24, "results on March 5; the hosted PDF's last change is stamped 2025-03-17 08:48 UTC and its address the upload stamp 2025-03-18, so its words count from the next trading day"),
    (HR25, "July 30; the PDF is stamped 2025-07-29 16:11 UTC"), (SUH25, "July 30; the PDF is stamped 2025-07-30 05:08 UTC"), (SUN25, "October 29; the PDF is stamped 2025-10-28 13:14 UTC"),
    (FS25, "with the results (March 4); the PDF is stamped 2026-03-02 09:54 UTC"), (SU25, "with the results (March 4); the PDF is stamped 2026-03-02 09:54 UTC"),
    (HR26, "July 30; the PDF is stamped 2026-07-29 14:56 UTC"),
    (AR25, "results on March 4; the hosted PDF's last change is stamped 2026-09-25 06:54 UTC and its address the upload stamp 2026-09-28, so its words count from the next trading day"))})

# ══════════════════════════════════════════════════════════════════
# 2. The releases' tables: a row's two years for the months of the year so far. Two releases of 2025 hold them as pictures: the supplement of the same day has them
# ══════════════════════════════════════════════════════════════════
TAB = {H125: SUH25, N925: SUN25}      # where the tables of a release are read
EPSROW = r"Diluted earnings per share from continuing operations \(in €\)"


def tab(f, label):
    """The last such row is the one for the year so far; in the annual release of 2025 and in the supplements it is the first."""
    d = TAB.get(f, f)
    p = label + r" # # " + CHG
    k = len(re.findall(p.replace("#", N), text(d))) - 1
    return grab(d, p, 0 if d != f or f in (Q425, SU21, SU22, SU23, SU24, SU25) else k)[-2:]


inv = lambda f: grab(TAB.get(f, f), r"Inventories # # \(?[\d.]+\)?")
flat = lambda f, s: (quote(f, s), 0)[1]      # 'flat' and 'on prior-year level' are the stated growth: none
CN = {
    Q421: grab(Q421, r"Currency-neutral revenues up #% driven by growth in all markets"), Q122: -grab(Q122, r"Currency-neutral revenues decrease #% despite"),
    H122: flat(H122, "In the first half of 2022, currency-neutral revenues were flat versus the prior year period"), N922: grab(N922, r"In the first nine months of 2022, revenues increased #% on a currency-neutral basis"),
    Q422: grab(Q422, r"In 2022, currency-neutral revenues grew #%"), Q123: flat(Q123, "In the first quarter of 2023, currency-neutral revenues were flat versus the prior-year level"),
    H123: flat(H123, "In the first half of 2023, currency-neutral revenues were flat versus the prior-year period"), N923: flat(N923, "In the first nine months of 2023, currency-neutral revenues were flat versus the prior-year period"),
    Q423: flat(Q423, "In 2023, currency-neutral revenues were flat compared to the prior year"), Q124: grab(Q124, r"In the first quarter of 2024, currency-neutral revenues increased #%"),
    H124: grab(H124, r"In the first half of 2024, currency-neutral revenues increased #%"), N924: grab(N924, r"In the first nine months of 2024, currency-neutral revenues increased #%"),
    Q424: grab(Q424, r"meaningfully during 2024 and currency-neutral revenues increased #%"), Q125: grab(Q125, r"In the first quarter of 2025, currency-neutral revenues increased #%"),
    H125: grab(H125, r"Including Yeezy sales in the prior year, currency-neutral revenues increased #%\. In euro terms, revenues were up 7% to € 12,105 million"),
    N925: grab(N925, r"Including Yeezy sales in the prior year, currency-neutral revenues increased #%\. In euro terms, revenues were up 6% to € 18,735 million"),
    Q425: grab(Q425, r"Total net sales 24,811 23,683 5% #%"), Q126: grab(Q126, r"In the first quarter of 2026, currency-neutral revenues increased #%"),
    H126: grab(H126, r"In the first half of 2026, currency-neutral revenues increased #%"), N926: grab(N926, r"\(2025: € 18,735 million\)\. In currency-neutral terms, revenues increased #% versus the prior year")}
P = [("Q4 2021", Q421, "full year 2021"), ("Q1 2022", Q122, "first quarter of 2022"), ("Q2 2022", H122, "first half of 2022"), ("Q3 2022", N922, "first nine months of 2022"),
     ("Q4 2022", Q422, "full year 2022"), ("Q1 2023", Q123, "first quarter of 2023"), ("Q2 2023", H123, "first half of 2023"), ("Q3 2023", N923, "first nine months of 2023"),
     ("Q4 2023", Q423, "full year 2023"), ("Q1 2024", Q124, "first quarter of 2024"), ("Q2 2024", H124, "first half of 2024"), ("Q3 2024", N924, "first nine months of 2024"),
     ("Q4 2024", Q424, "full year 2024"), ("Q1 2025", Q125, "first quarter of 2025"), ("Q2 2025", H125, "first half of 2025"), ("Q3 2025", N925, "first nine months of 2025"),
     ("Q4 2025", Q425, "full year 2025"), ("Q1 2026", Q126, "first quarter of 2026"), ("Q2 2026", H126, "first half of 2026"), ("Q3 2026", N926, "first nine months of 2026")]
assert [CN[f] for _, f, _ in P] == [16, -3, 0, 1, 1, 0, 0, 0, 0, 8, 10, 10, 12, 13, 10, 10, 10, 14, 14, 11], [CN[f] for _, f, _ in P]
# the latest diluted average share count printed: the half-year reports and, for the full year, the fact sheet of the results day (the annual report's count is the same)
six = " ".join(["#"] * 6)
FY_SH = {y: grab(f"fs{y}", r"Diluted (?=\d{3},\d{3},\d{3} )" + " ".join(["#"] * 8) + r" \(?\d+%\)? # #")[-2] for y in range(2021, 2026)}
for y, f in ((2021, AR21), (2022, AR22), (2023, AR23), (2024, AR24)):
    assert grab(f, r"Weighted average number of shares # # # # # # for diluted earnings per share")[0] == FY_SH[y], y
assert grab(AR25, r"Weighted average number of shares for diluted earnings # # # # # #")[0] == FY_SH[2025]
SHR = {Q421: FY_SH[2021], H122: grab(HR22, r"Weighted average number of shares for diluted earnings # #")[0], Q422: FY_SH[2022], H123: grab(HR23, r"Weighted average number of shares for diluted earnings # #")[0],
       Q423: FY_SH[2023], H124: grab(HR24, r"Weighted average number of shares for diluted earnings # #")[0], Q424: FY_SH[2024], H125: grab(HR25, r"Weighted average number of shares " + six + r" for diluted earnings per share")[0],
       Q425: FY_SH[2025], H126: grab(HR26, r"Weighted average number of shares " + six + r" for diluted earnings per share")[0]}
SHR = {f: x / 1e6 for f, x in SHR.items()}
for a, b in ((Q122, Q421), (N922, H122), (Q123, Q422), (N923, H123), (Q124, Q423), (N924, H124), (Q125, Q424), (N925, H125), (Q126, Q425), (N926, H126)):
    SHR[a] = SHR[b]
assert [round(SHR[f], 3) for f in (Q421, H122, Q422, H123, Q423, H124, Q424, H125, Q425, H126)] == [194.178, 186.513, 183.268, 178.550, 178.558, 178.560, 178.563, 178.552, 178.565, 176.272], SHR
RAW = {f: {"sales": tab(f, "Net sales"), "gross": tab(f, "Gross profit"), "op": tab(f, r"Operating profit(?:/\(loss\))?"), "inv": inv(f), "eps": tab(f, EPSROW)} for _, f, _ in P}
WANT = {Q421: ([21234, 18435], [10765, 9222], [1986, 746], [4009, 4397], [7.47, 2.31]), Q122: ([5302, 5268], [2648, 2730], [437, 704], [4542, 3938], [1.60, 2.60]),
        H122: ([10897, 10345], [5463, 5362], [828, 1248], [5483, 4054], [3.47, 4.52]), N922: ([17306, 16096], [8609, 8245], [1393, 1920], [6315, 3664], [3.83, 6.87]),
        Q422: ([22511, 21234], [10644, 10765], [669, 1986], [5973, 4009], [1.25, 7.47]), Q123: ([5274, 5302], [2363, 2648], [60, 437], [5675, 4542], [-0.18, 1.60]),
        H123: ([10617, 10897], [5082, 5463], [236, 828], [5540, 5483], [0.29, 3.47]), N923: ([16616, 17306], [8036, 8609], [646, 1393], [4849, 6315], [1.69, 3.83]),
        Q423: ([21427, 22511], [10184, 10644], [268, 669], [4525, 5973], [-0.67, 1.25]), Q124: ([5458, 5274], [2796, 2363], [336, 60], [4427, 5675], [0.96, -0.18]),
        H124: ([11280, 10617], [5755, 5082], [682, 236], [4544, 5540], [2.05, 0.29]), N924: ([17718, 16616], [9056, 8036], [1280, 646], [4524, 4849], [4.49, 1.69]),
        Q424: ([23683, 21427], [12026, 10184], [1337, 268], [4989, 4525], [4.24, -0.67]), Q125: ([6153, 5458], [3205, 2796], [610, 336], [5072, 4427], [2.44, 0.96]),
        H125: ([12105, 11280], [6282, 5755], [1156, 682], [5261, 4544], [4.47, 2.05]), N925: ([18735, 17718], [9717, 9056], [1892, 1280], [5471, 4524], [7.04, 4.49]),
        Q425: ([24811, 23683], [12804, 12026], [2056, 1337], [5832, 4989], [7.46, 4.24]), Q126: ([6592, 6153], [3369, 3205], [705, 610], [5788, 5072], [2.70, 2.44]),
        H126: ([13335, 12105], [6909, 6282], [1279, 1156], [5969, 5261], [4.81, 4.47]), N926: ([20587, 18735], [10850, 9717], [2287, 1892], [5739, 5471], [8.85, 7.04])}
for f, w in WANT.items():
    for k, v in zip(("sales", "gross", "op", "inv", "eps"), w):
        assert RAW[f][k] == v, (f, k, RAW[f][k], v)
for f in RAW:      # the releases name an 'order book' in words only
    assert not re.search(r"(?i)(backlog|order ?book)[^.]{0,120}\d+ ?%", text(f)), (f, "an order backlog figure: read it")
# from 2024 the quarters' results come out in April, July and October, by financial calendars printed only in annual reports: the next print is named without its month
NEXT_PRINT = lambda f, qn, y: G["NXT"][qn].format(y=y, n=y + 1) if PUB(f) < "2024-01-01" else re.sub(r", \w+\)", ")", G["NXT"][qn].format(y=y, n=y + 1))
HALF = {2022: HR22, 2023: HR23, 2024: HR24, 2025: HR25, 2026: HR26}
SHEET = {2021: FS21, 2022: FS22, 2023: FS23, 2024: FS24, 2025: FS25}
for quarter, f, span in P:
    qn, y, r, day = int(quarter[1]), int(quarter[3:]), RAW[f], DAY[f]
    also = {"also": [SID[x] for x in ([HALF[y]] if qn in (2, 3) else [SHEET[y]] if qn == 4 else []) + ([TAB[f]] if f in TAB else [])]}
    also = also if also["also"] else {}
    m = lambda x, i: r[x][i] / r["sales"][i] * 100
    F["prints"].append({
        "quarter": quarter, "fy": y, "q": qn, "published": PUB(f), "source": SID[f], "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}, {G['WHAT'][qn]}", "release_time": F["sources"][SID[f]]["filed"],
        "raw": {x: list(r[x]) for x in ("sales", "gross", "op", "inv", "eps")}, "span": span, "sales_b": r["sales"][0] / 1000, "sales_pct": pct(*r["sales"]),
        "cn_pct": CN[f], "backlog_pct": None, "gross_margin": round(m("gross", 0), 2), "gross_margin_bp": round((m("gross", 0) - m("gross", 1)) * 100, 1), "op_margin": round(m("op", 0), 2),
        "op_margin_bp": round((m("op", 0) - m("op", 1)) * 100, 1), "inventory_pct": pct(*r["inv"]), "inventory_gap": round((r["inv"][0] / r["inv"][1] - r["sales"][0] / r["sales"][1]) * 100, 1),
        "eps": r["eps"][0], "eps_prior": r["eps"][1], "eps_pct": pct(*r["eps"]) if r["eps"][1] > 0 else None, "shares_m": round(SHR[f], 3), "margin_guide": None,
        "next_print": NEXT_PRINT(f, qn, y), **also})

# ══════════════════════════════════════════════════════════════════
# 3. The history vintages. EPS: diluted, from continuing operations, without the one-offs for which the company prints a figure (goodwill, the tax effect of 2017).
#    2022 is a distorted year (method r2: listed one-off costs of €350M after tax against a net income of €254M, no EPS without them) and 2023 a loss with no
#    adjusted EPS: both leave the EPS history and the P/E window; revenue and shares stay
# ══════════════════════════════════════════════════════════════════
V_EPS, V_REP, V_SALES, SH, SEG, AC = {}, {}, {}, dict(G["SH"]), {}, {}
REL = {2021: Q421, 2022: Q422, 2023: Q423, 2024: Q424, 2025: Q425}
SUP = {2021: SU21, 2022: SU22, 2023: SU23, 2024: SU24, 2025: SU25}
AR = {2021: AR21, 2022: AR22, 2023: AR23, 2024: AR24, 2025: AR25}
new_eps = {2021: {2020: 2.31, 2021: 7.47}, 2022: {2022: 1.25}, 2023: {2023: -0.67}, 2024: {2024: 4.24}, 2025: {2025: 7.46}}
new_rep = {2021: 10.90, 2022: 3.34, 2023: -0.42, 2024: 4.28, 2025: 7.51}      # with discontinued operations
for y, f in REL.items():
    if y < 2025:
        p = r"Diluted earnings per share from continuing and discontinued operations \(in €\) # # " + CHG
        rep_eps = grab(f, p, len(re.findall(p.replace("#", N), text(f))) - 1)[0]
    else:
        rep_eps = grab(f, r"Diluted earnings per share from continuing and discontinued # # " + CHG + r" operations \(in €\)")[0]
    assert rep_eps == new_rep[y], (y, "EPS as reported", rep_eps)
    V_EPS[y] = {**(V_EPS.get(y - 1) or G["V_EPS"][2020]), **new_eps[y]}
    V_REP[y] = {**(V_REP.get(y - 1) or G["V_REP"][2020]), y: new_rep[y]}
    V_SALES[y] = {**(V_SALES.get(y - 1) or G["V_SALES"][2020]), y: RAW[f]["sales"][0], **({2020: 18435.0} if y == 2021 else {})}
    SH[y] = round(SHR[f], 6)
ten = " ".join("#" * 10)
for y in (2021, 2022, 2023, 2024):      # the reports' ten-year overviews agree with every year (the Annual Report 2025's holds no EPS row that the text shows)
    assert grab(AR[y], r"Diluted earnings " + ten)[:10] == [V_EPS[y][y - i] for i in range(10)], (y, "the overview differs from the history")
one = grab(Q422, r"Net income \(continuing operations\) of € # million includes € # million one-off costs")
assert one == [254, 350]
with1 = 1.25 / (1.25 + one[1] / FY_SH[2022] * 1e6)
assert one[1] > one[0] and with1 < 0.5 and 1.25 / (1.25 + (one[1] - 100) / FY_SH[2022] * 1e6) < 0.5      # also net of the one-time tax benefit of the second quarter ('more than € 100 million')
quote(H122, "one-time tax benefit of more than € 100 million")
for f in (Q422, AR22, Q423, AR23, Q424, AR24, Q425, AR25):      # no document prints an EPS without the one-offs of 2022 or 2023
    assert not re.search(r"(?i)(earnings per share|EPS)[^.]{0,80}(excluding|before|without|adjusted for) [^.]{0,40}(one-off|one-time|Yeezy)", text(f)), (f, "an EPS without one-offs: read it")
quote(Q423, "basic and diluted earnings per share (EPS) from continuing operations reached negative € 0.67")
EXCL = {"2022": "one-off costs of €350M after tax against a net income from continuing operations of €254M (EPS €1.25), no EPS without them", "2023": "a loss (EPS -€0.67), no EPS without the one-offs"}
for y, f in REL.items():
    s = SUP[y]
    cont = tab(f, r"Net (?:income|\(loss\)/income|income/\(loss\)) from continuing operations")
    nci = tab(s, r"Net income(?:/\(loss\))? attributable to non-controlling(?: interests)?")
    cfo = {2021: r"Net cash generated from operating activities – continuing operations # #", 2022: r"Net cash \(used in\)/generated from operating activities – continuing operations # #",
           2023: r"Net cash generated from/\(used in\) operating activities – continuing operations # #", 2024: r"Net cash generated from operating activities # #", 2025: r"Cash flows from operating activities # # Investing"}[y]
    AC[y] = {**RAW[f], "pre": tab(f, "Income before taxes"), "tax": tab(s, "Income taxes"),
             "ni": [a - b for a, b in zip(cont, nci)], "cfo": grab(s, cfo), "ppe": grab(s, r"Purchase of property, plant,? and equipment # #"), "intang": grab(s, r"Purchase of (?:trademarks and )?other intangible assets # #"),
             "debt": grab(f, r"Adjusted net borrowings ?[12] # #")}
ACW = {2021: ([1450, 450], [1852, 578], [360, 117], [2873, 1366], [-494, -368], [-173, -64], [2963, 3148]), 2022: ([228, 1450], [388, 1852], [134, 360], [-458, 2873], [-504, -494], [-191, -173], [6047, 2082]),
       2023: ([-119, 228], [65, 388], [124, 134], [2630, -394], [-363, -504], [-141, -191], [4518, 6047]), 2024: ([756, -119], [1121, 65], [297, 124], [2910, 2550], [-419, -363], [-121, -141], [3622, 4518]),
       2025: ([1332, 756], [1820, 1121], [443, 297], [751, 2910], [-363, -419], [-114, -121], [4331, 3622])}
for y, w in ACW.items():
    for k, v in zip(("ni", "pre", "tax", "cfo", "ppe", "intang", "debt"), w):
        assert AC[y][k] == v, (y, k, AC[y][k], v)
# from 2021 the releases give sales by market, the segments of the accounts; Reebok is gone and the brands are one
MK = {2021: ("EMEA", "North America", "Greater China", "Asia-Pacific", "Latin America"), 2024: ("Europe", "North America", "Greater China", "Emerging Markets", "Latin America", "Japan/South Korea")}
for y, f in REL.items():
    PC = r"\(?[\d.]+ ?%\)?"
    SEG[y] = []
    for n in MK[2021 if y < 2024 else 2024]:
        p = n + r" # # " + PC + " " + PC
        k = len(re.findall(p.replace("#", N), text(f))) - 1
        SEG[y].append((n, *grab(f, p, 0 if y == 2025 else k)))
    assert abs(sum(r[1] for r in SEG[y]) - AC[y]["sales"][0]) < 250, (y, SEG[y])      # other businesses are in no market
assert [SEG[y][0][1:] for y in SEG] == [(7760, 6308), (8550, 7760), (8235, 8550), (7551, 6302), (8136, 7551)], SEG
DPS = {2021: 3.30, 2022: 0.70, 2023: 0.70, 2024: 2.00, 2025: 2.80}
for y, f in REL.items():
    assert grab(f, r"paying a (?:stable )?dividend of € # per dividend-entitled share") == DPS[y], (y, "dividend")
for f in AR.values():
    assert not re.search(r"(?i)\bcyclical", text(f)), (f, "read the wording first")
    quote(f, "Consumer demand changes can be sudden and unexpected")
WHYT = "'Consumer demand changes can be sudden and unexpected' (Annual Report {}), which nowhere calls the business cyclical"
F["report_texts"] = [{"published": PUB(f), "source": SID[f], "why": WHYT.format(y)} for y, f in AR.items()]      # the words of the latest annual report whose file was public


def norm(fy):
    a = fy - 9
    t = [f"from continuing operations (Rockport, golf hardware and hockey and, from 2020, Reebok sold)"]
    if a <= 2015:
        t.append(f"without goodwill impairment in {max(a, 2012)} to 2015" if a < 2015 else "without goodwill impairment in 2015")
    t.append("without the one-time tax effect of 2017")
    if fy >= 2022:
        t.append("2022 left out as a distorted year" + (" and 2023 as a loss" if fy >= 2023 else ""))
    return "diluted EPS as published, per share after the 4-for-1 split of June 2006: " + "; ".join(t)


G["actuals"].__globals__.update(AC=AC, V_EPS=V_EPS, SEG=SEG)      # the same annual ratios as before
holds = [x for x in G["holds"] if x[1] >= 2012] + [(G["AR20"], 2019), (Q421, 2020), (Q422, 2021), (Q423, 2022), (Q424, 2023)]
for fy, f in REL.items():
    ys = range(fy - 9, fy + 1)
    act = G["actuals"](fy)
    act["groups_basis"] = f"FY{fy % 100} sales by market, growth in euros"
    if fy == 2023:
        act.update(prev_fy_eps_growth=None, eps_growth_text="diluted EPS a loss of €0.67 (€1.25 a year before)")
        quote(Q423, "The company’s tax rate increased to 189.2% in 2023 (2022: 34.5%)")
        act.update(tax_rate=round(AC[2022]["tax"][0] / AC[2022]["pre"][0], 4), tax_note="FY22's rate: FY23's, €124M of income taxes on €65M before taxes, is 'extraordinarily high' in the company's words")
        quote(Q423, "Tax rate extraordinarily high")
    if fy == 2024:
        act.update(prev_fy_eps_growth=None, eps_growth_text="diluted EPS €4.24 after a loss of €0.67")
    out_y = {y: t for y, t in EXCL.items() if int(y) in ys}
    F["history_vintages"].append({
        "published": PUB(f), "sources": [SID[f], SID[SHEET[fy]], SID[SUP[fy]]] + [SID[x] for x, y in holds if y in ys and PUB(x) < PUB(f)], "company": "adidas AG", "exchange": "Xetra", "listed_symbol": "ADS",
        "fy_label": f"FY{fy % 100:02d}", "business_line": "sports footwear, apparel and equipment under the adidas brand",
        "eps_normalized": {str(y): V_EPS[fy][y] for y in ys if str(y) not in out_y}, **({"eps_excluded": out_y} if out_y else {}), "eps_reported": {str(y): V_REP[fy][y] for y in ys},
        "revenue_eur_b": {str(y): V_SALES[fy][y] / 1000 for y in ys},
        "revenue_label": "net sales, from continuing operations (without Rockport from 2013, golf hardware and hockey from 2016, Reebok from 2020), as the company last stated each year",
        "shares_m": {str(y): SH[y] for y in ys}, "margin_signal_name": "Operating margin change", **act, "debt_label": "adjusted net borrowings (with leases and pensions)", "group_kind": "market",
        "dividend_annual": DPS[fy], "dividend_note": f"the dividend for {fy}, as proposed", "kind": "DURABLE", "why": WHYT.format(2020 if fy == 2021 else fy - (fy != 2022)),
        "pe_window_start": f"{fy - 9}-01-01", "normalization": norm(fy)})
F["dividends"] += [{"published": PUB(f), "source": SID[f], "annual": DPS[y], "note": f"the dividend for {y}, as proposed"} for y, f in REL.items()]

# ══════════════════════════════════════════════════════════════════
# 4. Outlooks: fields for net income in euros, an operating margin and sales growth in figures. An operating profit in euros and sales growth in words are text
# ══════════════════════════════════════════════════════════════════
bn = lambda f, p: [round(x * 1000, 1) for x in (lambda v: v if isinstance(v, list) else [v])(grab(f, p))]
assert bn(Q421, r"Net income from continuing operations to grow to between € # billion and € # billion") == [1800, 1900] and grab(Q421, r"Operating margin to increase to a level of between #% and #%") == [10.5, 11.0]
assert grab(Q421, r"Currency-neutral sales to increase at a rate between #% and #%") == [11, 13]
g_(2022, Q421, "annual 2021 release", "currency-neutral sales up 11% to 13%, with up to €250M of sales in Russia/CIS at risk; gross margin 51.5% to 52.0%, operating margin 10.5% to 11.0%, net income from continuing operations "
   "€1,800M to €1,900M", ni=[1800, 1900], shares=SHR[Q421], sales_cn=[11.0, 13.0], op_margin=[10.5, 11.0])
quote(Q122, "currency-neutral revenues to increase by a rate of between 11% and 13%, growth is now anticipated to come in at the lower end of this range")
quote(Q122, "the lower end of the previously communicated range of between € 1.8 billion and € 1.9 billion")
assert grab(Q122, r"operating margin to come in at around the prior year’s level of #%") == 9.4
g_(2022, Q122, "first-quarter 2022 release", "currency-neutral sales up 11% to 13% and net income from continuing operations €1,800M to €1,900M, each now at 'the lower end'; gross margin around 50.7% (before: 51.5% to 52.0%), "
   "operating margin around 9.4% (before: 10.5% to 11.0%)", ni=[1800, 1900], shares=SHR[Q122], sales_cn=[11.0, 13.0], op_margin=[9.4, 9.4])
for f, doc in ((OL2207, "release of 26 July 2022"), (H122, "half-year 2022 release")):
    assert bn(f, r"level of around € # billion \(previously: at the lower end") == [1300] and grab(f, r"operating margin is now forecast(?:ed)? to be around #%") == 7.0, f
    g_(2022, f, doc, "currency-neutral sales up at a mid- to high-single-digit rate (before: the lower end of 11% to 13%), gross margin around 49.0%, operating margin around 7.0% (before: around 9.4%), net income from continuing operations "
       "around €1,300M (before: the lower end of €1,800M to €1,900M)", ni=[1300, 1300], shares=SHR[f] if f == H122 else SHR[Q122], op_margin=[7.0, 7.0])
quote(H122, "to grow at a mid- to high-single-digit rate in 2022")
assert grab(OL2210, r"reach a level of around € # million \(previously: around € 1\.3 billion\)") == 500 and grab(OL2210, r"operating margin is now forecasted to be around #% in 2022") == 4.0
quote(OL2210, "to grow at a mid-single-digit rate in 2022")
g_(2022, OL2210, "release of 20 October 2022", "currency-neutral sales up at a mid-single-digit rate (before: mid- to high-single-digit), gross margin around 47.5%, operating margin around 4.0% (before: around 7.0%), net income from continuing "
   "operations around €500M (before: around €1,300M), after around €500M of one-off costs", ni=[500, 500], shares=SHR[H122], op_margin=[4.0, 4.0])
assert grab(N922, r"operations to reach a level of around € # million") == 250 and grab(N922, r"operating margin to be around #% in 2022") == 2.5
quote(N922, "to grow at a low-single-digit rate in 2022")
g_(2022, N922, "nine-month 2022 release", "currency-neutral sales up at a low-single-digit rate, gross margin around 47.0%, operating margin around 2.5% and net income from continuing operations around €250M, now without the Yeezy business",
   ni=[250, 250], shares=SHR[N922], op_margin=[2.5, 2.5])
w23 = "currency-neutral sales down at a high-single-digit rate, 'underlying operating profit' around break-even; an operating loss of €700M if the Yeezy stock is written off (€500M) and one-off costs reach €200M"
for f, doc in ((Q422, "annual 2022 release"), (Q123, "first-quarter 2023 release")):
    quote(f, "to decline at a high-single-digit rate")
    quote(f, "operating loss of € 700 million in 2023")
    g_(2023, f, doc, w23)
quote(OL2307, "operating loss of € 450 million in 2023 (previously: loss of € 700 million)")
quote(H123, "an operating loss of € 450 million in 2023 (previously: loss of € 700 million)")
for f, doc in ((OL2307, "release of 24 July 2023"), (H123, "half-year 2023 release")):
    quote(f, "revenues to decline at a mid-single-digit rate in 2023")
    g_(2023, f, doc, "currency-neutral sales down at a mid-single-digit rate (before: high-single-digit), 'underlying operating profit' around break-even; an operating loss of €450M (before: €700M) with a write-off of the remaining Yeezy stock "
       "(€400M) and one-off costs of up to €200M")
quote(OL2310, "operating loss of around € 100 million in 2023 (previously: loss of € 450 million)")
quote(N923, "operating loss of around € 100 million in 2023 (previously: loss of € 450 million)")
for f, doc in ((OL2310, "release of 17 October 2023"), (N923, "nine-month 2023 release")):
    quote(f, "decline at a low-single-digit rate in 2023")
    g_(2023, f, doc, "currency-neutral sales down at a low-single-digit rate (before: mid-single-digit), 'underlying operating profit' around €100M (before: break-even); an operating loss of around €100M (before: €450M) with a write-off of the "
       "remaining Yeezy stock (€300M) and one-off costs of up to €200M")
quote(Q423, "Operating profit of around € 500 million projected")
quote(Q423, "Currency-neutral revenues to increase at a mid-single-digit rate; remaining Yeezy inventory assumed to be sold at cost")
g_(2024, Q423, "annual 2023 release", "currency-neutral sales up at a mid-single-digit rate (without Yeezy: high-single-digit), operating profit around €500M")
for f, doc, a, b, s in ((OL2404, "release of 16 April 2024", 700, 500, "mid- to high-single-digit rate (before: mid-single-digit)"), (Q124, "first-quarter 2024 release", 700, 500, "mid- to high-single-digit rate (before: mid-single-digit)"),
                        (OL2407, "release of 16 July 2024", 1000, 700, "high-single-digit rate (before: mid- to high-single-digit)"), (H124, "half-year 2024 release", 1000, 700, "high-single-digit rate (before: mid- to high-single-digit)")):
    quote(f, {700: "a level of around € 700 million (previously: to reach a level of around € 500 million)", 1000: "a level of around € 1.0 billion (previously: to reach a level of around € 700 million)"}[a])
    quote(f, "at a mid- to high-single-digit rate in 2024" if a == 700 else "at a high-single-digit rate in 2024")
    g_(2024, f, doc, f"currency-neutral sales up at a {s}, operating profit around €{a:,}M (before: around €{b}M)")
for f, doc in ((OL2410, "release of 15 October 2024"), (N924, "nine-month 2024 release")):
    assert grab(f, r"to increase at a rate of around #% in 2024") == 10
    quote(f, "around € 1.2 billion (previously: to reach a level of around € 1.0 billion)")
    g_(2024, f, doc, "currency-neutral sales up around 10% (before: high-single-digit), operating profit around €1,200M (before: around €1,000M)", sales_cn=[10.0, 10.0])
quote(Q424, "Operating profit to increase to a level of between € 1.7 billion and € 1.8 billion")
quote(Q424, "Currency-neutral revenues to increase at a high-single-digit rate")
w25 = "currency-neutral sales up at a high-single-digit rate (the adidas brand without Yeezy: double-digit), operating profit €1,700M to €1,800M"
g_(2025, Q424, "annual 2024 release", w25)
quote(Q125, "While the company confirms its outlook, the range of possible outcomes has increased")
quote(H125, "guidance for an operating profit of between € 1.7 billion and € 1.8 billion")
quote(H125, "the range of possible outcomes remains increased")
g_(2025, Q125, "first-quarter 2025 release", w25 + "; confirmed, but 'the range of possible outcomes has increased' (US tariffs)")
g_(2025, H125, "half-year 2025 release", w25 + "; confirmed, but 'the range of possible outcomes remains increased' (US tariffs)")
for f, doc in ((OL2510, "release of 21 October 2025"), (N925, "nine-month 2025 release")):
    assert grab(f, r"revenues are now expected to increase by around #% \(previously") == 9
    quote(f, "around € 2.0 billion")
    g_(2025, f, doc, "currency-neutral sales up around 9% (before: high-single-digit), operating profit around €2,000M (before: €1,700M to €1,800M)", sales_cn=[9.0, 9.0])
w26 = "currency-neutral sales up at a high-single-digit rate, operating profit around €2,300M after around €400M of US tariffs and currency effects"
quote(Q425, "Operating profit to increase to around € 2.3 billion, despite around € 400 million negative impact from US tariffs and unfavorable currency developments")
quote(Q425, "Currency-neutral revenues to increase at high-single-digit rate")
quote(Q126, "continues to expect currency-neutral sales to increase at a high-single- digit rate")
quote(Q126, "around € 2.3 billion")
g_(2026, Q425, "annual 2025 release", w26)
g_(2026, Q126, "first-quarter 2026 release", w26)
assert grab(H126, r"increase at a rate between #% and #% in 2026 \(previously") == [9, 10]
quote(H126, "Operating profit still expected to increase to around € 2.3 billion")
g_(2026, H126, "half-year 2026 release", "currency-neutral sales up 9% to 10% (before: high-single-digit), operating profit around €2,300M; possible refunds of US tariffs of $250M to $300M are not in it", sales_cn=[9.0, 10.0])
quote(H126, "Potential refunds in an amount of between US$ 250 million and US$ 300 million")
for f, doc in ((OL2610, "release of 20 October 2026"), (N926, "nine-month 2026 release")):
    assert grab(f, r"currency-neutral revenue growth of between #% and #% in the full year 2026") == [9, 10]
    quote(f, "around € 2.5 billion")
    g_(2026, f, doc, "currency-neutral sales up 9% to 10%, operating profit around €2,500M (before: around €2,300M), with around €200M of refunded US tariffs", sales_cn=[9.0, 10.0])

# ══════════════════════════════════════════════════════════════════
# 5. Notes: each lasts until the next annual results
# ══════════════════════════════════════════════════════════════════
note("buyback", BB2201, "Share buyback (10 January 2022): up to €1B in the first quarter of 2022, up to €4B until 2025", "up to € 1 billion in the first quarter of 2022", "own shares for up to € 4 billion until 2025")
note("reebok_sale", RB4, "The sale of Reebok to Authentic Brands Group was completed on 28 February 2022, for up to €2.1B", "as of February 28, 2022, it has formally completed the divestiture of Reebok", "total consideration of up to € 2.1 billion in cash")
note("buyback", RB4, "Share buyback: 4,156,558 shares bought for €1B by 22 February 2022; up to €1.5B more until the end of the third quarter of 2022 from the sale of Reebok", "4,156,558 shares for a total amount of € 1 billion",
     "up to € 1.5 billion until the end of the third quarter 2022")
note("perimeter", Q421, "Reebok is in discontinued operations: 2020 is restated without it (sales €18,435M, diluted EPS €2.31, before €2.15); the inventories of December 2020 still hold its stock", "7.47 2.31 223.3%")
note("russia", Q421, "War in Ukraine (9 March 2022): own shops and online sales in Russia suspended; up to €250M of sales in Russia/CIS at risk", "suspension of adidas’ retail and e-commerce operations in Russia")
note("tax", OL2207, "A one-time tax benefit of more than €100M is in net income of the second quarter of 2022 (26 July 2022)", "one-time tax benefit of more than € 100 million due to the reversal of a prior year provision")
note("prelim", OL2207, "Preliminary second quarter of 2022 (26 July 2022): sales up 4% currency-neutral, operating margin 7.0% (10.7% a year before), net income from continuing operations €360M (€387M)",
     "was € 360 million in Q2 (2021: € 387 million)", "operating margin reached 7.0% during the second quarter (2021: 10.7%)")
note("ceo", CEO1, "Kasper Rorsted will hand over as chief executive in the course of 2023 (22 August 2022)", "Kasper Rorsted will hand over CEO position during the course of 2023")
note("buyback", BB2210, "Share buyback: 8,978,138 shares bought for €1.5B by 10 October 2022, 13,134,696 for €2.5B in 2022; 12,100,000 treasury shares to be cancelled", "8,978,138 shares for a total consideration of € 1.5 billion",
     "13,134,696 shares for a total amount of € 2.5 billion in 2022", "will cancel a total of 12,100,000 treasury shares")
note("prelim", OL2210, "Preliminary third quarter of 2022 (20 October 2022): sales up 4% currency-neutral, operating margin 8.8% (11.7% a year before), net income from continuing operations €179M (€479M)",
     "was € 179 million in Q3 (2021: € 479 million)", "operating margin reached 8.8% during the third quarter (2021: 11.7%)")
note("oneoff", OL2210, "One-off costs of around €500M after tax are expected in 2022 (20 October 2022), most of them for winding down the business in Russia", "one-off costs of around € 500 million on the net income level in 2022",
     "initiate the wind-down of its business operations in Russia")
note("yeezy", YE, "Yeezy: the partnership with Ye is ended with immediate effect (25 October 2022), up to €250M less net income in 2022", "terminate the partnership with Ye immediately", "short-term negative impact of up to €250 million on the company’s net income in 2022")
note("ceo", CEO2, "Bjørn Gulden becomes chief executive on 1 January 2023 (8 November 2022)", "Effective January 1, 2023, Bjørn Gulden is appointed as member of the Executive Board and CEO")
note("next_year", OL2302, "2023 (9 February 2023): currency-neutral sales down at a high-single-digit rate, 'underlying operating profit' around break-even, an operating loss of €700M if the Yeezy stock is written off",
     "expects currency-neutral sales to decline at a high-single-digit rate in 2023", "an operating loss of € 700 million in 2023")
note("prelim", OL2302, "Preliminary 2022 figures (9 February 2023): sales €22,511M, operating profit €669M, net income from continuing operations €254M (€1,492M a year before)", "was € 254 million in 2022 (2021: € 1,492 million)")
note("oneoff", Q422, "2022: net income from continuing operations of €254M includes €350M of one-off costs (Russia, a legal dispute, customs risks, cash pooling, restructuring) and no EPS without them is given: €1.25 is out of the EPS history",
     "Net income (continuing operations) of € 254 million includes € 350 million one-off costs", "wind down its business in Russia, a settled legal dispute, higher provisions for customs-related risks")
note("yeezy", Q422, "Yeezy (8 March 2023): not selling the stock costs around €1.2B of sales and €500M of operating profit in 2023; writing it off, a further €500M", "around € 1.2 billion and corresponding negative operating profit impact of around € 500 million",
     "lower the company’s operating profit by an additional € 500 million this year")
note("yeezy", Q123, "Yeezy (5 May 2023): sales without it up 9% in the first quarter of 2023", "Sales growth excluding Yeezy was 9%")
note("prelim", OL2307, "Preliminary second quarter of 2023 (24 July 2023): sales level currency-neutral, operating profit €176M (€392M a year before)", "Operating profit reached € 176 million in Q2 (2022: € 392 million)")
note("yeezy", H123, "Yeezy (3 August 2023): a first sale of the stock brought around €400M of sales in the second quarter of 2023", "The initial product drop in June generated revenues of around € 400 million in Q2")
note("prelim", OL2310, "Preliminary third quarter of 2023 (17 October 2023): sales up 1% currency-neutral, operating profit €409M (€564M a year before)", "€ 409 million during the quarter (2022: € 564 million)")
note("yeezy", N923, "Yeezy (8 November 2023): two sales of the stock brought around €750M of sales and around €300M of operating profit in the first nine months of 2023", "positively impacted net sales in the amount of around € 750 million",
     "operating profit by an incremental amount of around € 300 million during the first nine months of the year")
note("prelim", PRE2401, "Preliminary 2023 figures (31 January 2024): sales level currency-neutral at €21,427M, operating profit €268M (€669M a year before)", "adidas generated an operating profit of € 268 million in 2023 (2022: € 669 million)")
note("yeezy", PRE2401, "Yeezy (31 January 2024): most of the stock is not written off and is to be sold at least at cost in 2024", "sell the remaining Yeezy product at least at cost in 2024")
note("next_year", PRE2401, "2024 (31 January 2024): currency-neutral sales up at a mid-single-digit rate", "In 2024, the company expects currency-neutral sales to grow at a mid-single-digit rate")
note("oneoff", Q423, "2023: a loss from continuing operations of €58M (diluted EPS -€0.67) at a tax rate of 189.2%, with around €200M of one-off costs; no EPS without them is given, so 2023 and 2022 are out of the EPS history",
     "Net loss from continuing operations of € 58 million", "conducted in 2023 (around € 200 million)")
note("yeezy", Q423, "Yeezy: around €750M of sales in 2023 after more than €1,200M in 2022; around €250M expected in 2024, at cost", "positively impacted net sales by around € 750 million in 2023", "would result in sales of around € 250 million in 2024")
note("prelim", OL2404, "Preliminary first quarter of 2024 (16 April 2024): sales up 8% currency-neutral, operating profit €336M (€60M a year before)", "€ 336 million in Q1 (2023: € 60 million)")
note("prelim", OL2407, "Preliminary second quarter of 2024 (16 July 2024): sales up 11% currency-neutral, operating profit €346M (€176M a year before)", "operating profit increased to € 346 million (2023: € 176 million)")
note("prelim", OL2410, "Preliminary third quarter of 2024 (15 October 2024): sales up 10% currency-neutral, operating profit €598M (€409M a year before)", "operating profit increased to € 598 million (2023: € 409 million)")
note("prelim", PRE2501, "Preliminary 2024 figures (21 January 2025): sales up 12% currency-neutral to €23,683M, operating profit €1,337M (€268M a year before)", "to € 1,337 million (2023: € 268 million)")
note("yeezy", Q424, "Yeezy: the last stock was sold in the fourth quarter of 2024; around €650M of sales and €200M of profit in 2024, none in 2025", "successfully concluded during the fourth quarter, generated revenues of around € 650 million in the year",
     "does not include any Yeezy revenues (2024: around € 650 million) or profits (2024: around € 200 million) in 2025")
note("oneoff", Q424, "One-off costs of around €200M are in the overheads of 2024; no EPS without them is given", "one-off costs of around € 200 million, of which the majority were recorded in the fourth quarter")
note("prelim", PRE2504, "Preliminary first quarter of 2025 (23 April 2025): sales up 13% currency-neutral, operating profit €610M (€336M a year before)", "improved strongly to € 610 million in Q1 (2024: € 336 million)")
note("tariff", Q125, "US tariffs (29 April 2025): higher tariffs will raise costs; the outlook is confirmed and not raised because of them", "The uncertainty regarding the US tariffs has currently put a stop to this", "these higher tariffs will eventually cause higher costs")
note("prelim", OL2510, "Preliminary third quarter of 2025 (21 October 2025): sales up 8% currency-neutral, operating profit €736M (€598M a year before)", "improved strongly to € 736 million (2024: € 598 million)")
note("prelim", PRE2601, "Preliminary 2025 figures (29 January 2026): sales up 10% currency-neutral to €24,811M, operating profit €2,056M (€1,337M a year before)", "€ 700 million to € 2,056 million (2024: € 1,337 million)")
note("buyback", PRE2601, "Share buyback (29 January 2026): up to €1B in 2026, from early February", "buy back shares worth up to € 1 billion in 2026")
note("buyback", Q425, "Share buyback: up to €1B in 2026; the board may add up to €1B in each of 2027 and 2028", "plans to buy back shares worth up to € 1 billion this year", "worth up to € 1 billion in both 2027 and 2028")
note("next_year", Q425, "Mid-term outlook (4 March 2026): currency-neutral sales up at a high-single-digit rate every year to 2028, operating profit up at a mid-teens rate a year on average", "at high-single-digit rate every year 2026-2028",
     "Operating profit to increase at mid-teens CAGR over three-year period 2026-2028")
note("buyback", BB2606, "Share buyback: 3.3 million shares bought for €500M by March 2026; a second tranche of up to €500M from 23 June 2026", "3.3 million shares, corresponding to 1.8% of the company’s share capital, for a total consideration of € 500 million",
     "worth up to € 500 million by the end of September 2026 at the latest")
note("prelim", OL2610, "Preliminary third quarter of 2026 (20 October 2026): sales up 7% currency-neutral, operating profit €1,008M, up 37%", "operating profit increased 37% to € 1,008 million")
note("tariff", OL2610, "US tariffs (20 October 2026): a refund of around €200M is in the gross profit of the third quarter of 2026", "a corresponding refund of around € 200 million, which contributed to the gross margin improvement")
note("buyback", N926, "Share buyback: €1B carried out in the first nine months of 2026; 6.0 million shares cancelled, 172.4 million outstanding", "the company cancelled 6.0 million repurchased shares", "reducing the number of shares outstanding to 172.4 million")

# ══════════════════════════════════════════════════════════════════
# 6. The live themes, read on each annual report in force (each counts from its file's date). ECOMMERCE stays on the watch list on the reports' own words
# ══════════════════════════════════════════════════════════════════
SUB = {2021: "rapid", 2022: "continuous", 2023: "continuous", 2024: "continuous", 2025: "continuous"}
OWN = {2021: ("Our own e-commerce grew 4% in 2021 to € 3.942 billion", "the company sells online itself: its own e-commerce grew 4% to €3.9B in 2021"),
       2022: ("Our own e-commerce grew by 10% in 2022 to € 4,617 million", "the company sells online itself: its own e-commerce grew 10% to €4.6B in 2022"),
       2023: ("consisting of own retail and e-commerce sales, was 41% in 2023", "the company sells online itself: its own shops and e-commerce were 41% of sales in 2023"),
       2024: ("while e-commerce revenues increased 6%", "the company sells online itself: its own e-commerce grew 6% in 2024"),
       2025: ("E-commerce sales increased 16%", "the company sells online itself: its own e-commerce grew 16% currency-neutral without Yeezy in 2025")}
never = lambda y: f"the Annual Report {y} never names it"
READ = {      # what each report says of the other live themes; the counts of the words are asserted, so a new mention must be read first
    "CLOUD": (r"(?<![A-Za-z])[Cc]loud(?!foam)", {2021: 1, 2022: 0, 2023: 1, 2024: 2, 2025: 3}, "the Annual Report {} names it only as software and computing that the company uses"),
    "STREAMING": (r"(?i)\bstreaming\b", {2021: 0, 2022: 0, 2023: 0, 2024: 0, 2025: 0}, None),
    "ENERGY_TRANSITION": (r"(?i)energy transition|stranded assets", {2021: 0, 2022: 0, 2023: 0, 2024: 1, 2025: 2}, "the Annual Report {} names it only for its suppliers' use of renewable energy"),
    "EV": (r"(?i)electric (?:vehicle|car)|e-mobility", {2021: 0, 2022: 0, 2023: 1, 2024: 2, 2025: 0}, "the Annual Report {} names electric cars only as leased company cars"),
    "CRYPTO": (r"(?i)bitcoin|crypto(?!graph)", {2021: 0, 2022: 0, 2023: 0, 2024: 0, 2025: 0}, None),
    "GENAI": (r"artificial intelligence|generative AI|\bAI\b", {2021: 0, 2022: 0, 2023: 6, 2024: 3, 2025: 7}, "the Annual Report {} names artificial intelligence only as a tool of the company and a field its boards discuss or know"),
    "GLP1": (r"(?i)semaglutide|GLP-?1|obesity|weight.loss drug", {2021: 0, 2022: 0, 2023: 0, 2024: 0, 2025: 0}, None)}
for y, f in AR.items():
    quote(f, f"changing retail industry, which is experiencing {SUB[y]} substitution of physical retail stores by digital commerce platforms")
    quote(f, OWN[y][0])
    F["theme_reads"].append({
        "theme": "ECOMMERCE", "published": PUB(f), "source": SID[f], "applies": False, "text": f"the Annual Report {y} names the substitution of physical retail by digital commerce as a risk: on the watch list",
        "watch": {"doc": f"Annual Report {y}", "risk": f"the retail industry 'is experiencing {SUB[y]} substitution of physical retail stores by digital commerce platforms'", "offering": OWN[y][1]}})
    for k, (pat, cnt, words) in READ.items():
        n = len(re.findall(pat, text(f)))
        assert n == cnt[y], (y, k, n, "read the wording first")
        if k == "GLP1" and y == 2021:
            continue      # the theme goes live after the next report
        F["theme_reads"].append({"theme": k, "published": PUB(f), "source": SID[f], "applies": False, "text": words.format(y) if n else never(y)})

# ══════════════════════════════════════════════════════════════════
# 7. The price series against the reports
# ══════════════════════════════════════════════════════════════════
for y, f in AR.items():
    F["price_basis"]["year_end"][SID[f]] = {str(y - i): x for i, x in enumerate(grab(f, r"Share price at year-end \(in €\) # # #"))}
assert [F["price_basis"]["year_end"][SID[AR[y]]][str(y)] for y in AR] == [253.20, 127.46, 184.16, 236.80, 169.05]
F["price_basis"]["note"] += ". Those of 2021-2025 agree too"
old = "2008-2021, generated by retro/generators/ads/gen_ads.py, gen_ads_2010.py, gen_ads_2014.py and gen_ads_2018.py"
assert old in F["_doc"]
F["_doc"] = F["_doc"].replace(old, "2008-2026, generated by retro/generators/ads/gen_ads.py, gen_ads_2010.py, gen_ads_2014.py, gen_ads_2018.py and gen_ads_2022.py")

# ── every earlier fact unchanged ──
for k, v in BASE.items():
    if isinstance(v, list):
        assert F[k][:len(v)] == v, (k, "an earlier fact changed")
        assert all(x.get("published", "9") > "2022-01-01" for x in F[k][len(v):]), k
        assert [x["published"] for x in F[k][len(v):] if "published" in x] == sorted(x["published"] for x in F[k][len(v):] if "published" in x), (k, "not in date order")
    elif k in ("sources", "release_dates"):
        assert all(F[k][i] == x for i, x in v.items()), k
    elif k == "price_basis":
        assert all(F[k]["year_end"][i] == x for i, x in v["year_end"].items()) and F[k]["tolerance"] == v["tolerance"], k
    elif k != "_doc":
        assert json.loads(json.dumps(F[k])) == v, (k, "an earlier fact changed")
assert set(F) - set(BASE) == {"report_texts"}
new = [s["published"] for i, s in F["sources"].items() if i not in BASE["sources"]]
assert new == sorted(new), "the sources are not in date order"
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
