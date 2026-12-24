#!/usr/bin/env python3
"""
Extend retro/facts/ADS.json (adidas AG, Xetra: ADS, euros) to 2010-2013 from the documents' converted text.

    python3 retro/generators/ads/fetch_ads.py DIR
    python3 -I retro/generators/ads/gen_ads_2010.py DIR [--check]

It runs gen_ads.py (2008-2009) into a scratch file, appends the later sources, vintages, prints, outlooks and notes, and asserts that every
earlier fact is unchanged. Every figure is read by a pattern in its own document; every quotation is asserted and listed for verbatim.py.
Not reached (UNREACHED): eleven interim releases (that of November 2009 in gen_ads.py) and the results days of 2010 and 2012, whose hosted annual reports were made days later. A session that has one adds it to fetch_ads.py and to P, and drops its line.
The later range is appended by gen_ads_2014.py, which runs this file first: run that one to write the sheet.
"""
import copy
import json
import os
import re
import runpy
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
D, CHECK = sys.argv[1], "--check" in sys.argv
_tmp = os.path.join(tempfile.mkdtemp(), "ADS.json")
os.environ["ADS_OUT"] = _tmp
sys.argv = [os.path.join(HERE, "gen_ads.py"), D]
G = runpy.run_path(sys.argv[0])
OUT = os.environ.get("ADS_OUT_2010") or os.path.join(G["ROOT"], "retro", "facts", "ADS.json")      # gen_ads_2014.py builds on this sheet: it runs the file with a scratch path
quote, grab, source, nxt, pct, text, SID, PUB = (G[k] for k in ("quote", "grab", "source", "nxt", "pct", "text", "SID", "PUB"))
F, BASE = G["FACTS"], json.load(open(_tmp, encoding="utf-8"))
NEXT = G["NEXT"] + " and public by that day's Xetra close"

# ══════════════════════════════════════════════════════════════════
# 1. Sources. Each counts from the trading day after its release; a hosted annual report made after the results day counts from the trading day after it was
#    made (as the Annual Report 2007 does)
# ══════════════════════════════════════════════════════════════════
made = lambda day, res: (f"results released on {res}; the report's file was made on {day}, {NEXT}")
AR09 = source("AD11", "ar2009", "adidas Group Annual Report 2009", "2009 results, ten-year overview, dividend, 2010 outlook", nxt("2010-03-22"), made("2010-03-22", "2010-03-03"))
OL10 = source("AD12", "outlook2010", "adidas ad hoc release on its 2010 outlook (euro adhoc, on presseportal.ch)", "the 2010 earnings outlook, preliminary first-quarter 2010 figures",
              nxt("2010-04-22"), f"released 2010-04-22 18:44, after the close, {NEXT}")
AR10 = source("AD13", "ar2010", "adidas Group Annual Report 2010", "2010 results, ten-year overview, dividend, 2011 outlook", nxt("2011-03-02"), f"published on 2011-03-02, {NEXT}")
AR11 = source("AD14", "ar2011", "adidas Group Annual Report 2011", "2011 results, ten-year overview, dividend, 2012 outlook", nxt("2012-03-12"), made("2012-03-12", "2012-03-07"))
CB12 = source("AD15", "bond2012", "adidas ad hoc release on a convertible bond (euro adhoc, on presseportal.ch)", "the convertible bond offering of March 2012", nxt("2012-03-14"),
              f"released 2012-03-14 07:51, before the open, {NEXT}")
AR12 = source("AD16", "ar2012", "adidas Group Annual Report 2012", "2012 results, 2011 restated, ten-year overview, dividend, 2013 outlook", nxt("2013-03-07"), f"published on 2013-03-07, {NEXT}")
H113 = source("AD17", "h12013", "adidas Group First Half Year Report 2013", "half-year 2013 results, 2013 outlook", nxt("2013-08-08"), f"published on 2013-08-08, {NEXT}")
OL13 = source("AD60", "ol201309", "adidas ad hoc release on its 2013 outlook (company.adidas.com)", "the lower 2013 outlook", nxt("2013-09-19"), f"released 2013-09-19 19:49, after the close, {NEXT}")
quote(OL13, "19.09.2013 19:49")
N913 = source("AD18", "9m2013", "adidas Group release on the first nine months of 2013 (the company's text, on EuropaWire)", "nine-month 2013 results, 2013 outlook", nxt("2013-11-07"),
              f"released by the company on 2013-11-07, {NEXT}")
SID.update({s["file"][:-4]: k for k, s in F["sources"].items()})
assert [PUB(f) for f in (AR09, OL10, AR10, AR11, CB12, AR12, H113, N913)] == ["2010-03-23", "2010-04-23", "2011-03-03", "2012-03-13", "2012-03-15", "2013-03-08", "2013-08-09", "2013-11-08"]
for f, s in ((AR09, "First Quarter 2010 Results May 4, 2010"), (AR09, "First Half 2010 Results August 4, 2010"), (AR09, "Nine Months 2010 Results November 4, 2010"),
             (OL10, "22.04.2010 – 18:44"), (CB12, "14.03.2012 – 07:51"), (AR11, "March 7, 2012 Full Year 2011 Results"), (AR11, "May 3, 2012 First Quarter 2012 Results"),
             (AR11, "August 2, 2012 First Half 2012 Results"), (AR11, "November 8, 2012 Nine Months 2012 Results"), (AR12, "2013 March 7, 2013 Full Year 2012 Results"),
             (AR12, "May 3, 2013 First Quarter 2013 Results"), (AR12, "August 8, 2013 First Half 2013 Results"), (AR12, "November 7, 2013 Nine Months 2013 Results")):
    quote(f, s)
F["release_dates"].update({
    "AD11": "the report's own Financial Calendar 2010 (results on March 3); the hosted PDF was made on 2010-03-22 10:08 UTC",
    "AD13": "the report's own Financial Calendar 2011 (results and publication on March 2); the PDF's last change is stamped 2011-03-01",
    "AD14": "the report's own Financial Calendar 2012 (results and publication on March 7); the hosted PDF was last changed on 2012-03-12 14:19 UTC",
    "AD16": "the report's own Financial Calendar 2013 (results and publication on March 7); the PDF's last change is stamped 2013-03-06",
    "AD17": "the Annual Report 2012's Financial Calendar (August 8); the PDF was made on 2013-08-08 06:57 UTC",
    "AD18": "the Financial Calendars of the Annual Report 2012 and the half-year report 2013 (November 7); the text is read on EuropaWire, which reprinted it on 2013-11-14"})

# ══════════════════════════════════════════════════════════════════
# 2. Annual history: diluted EPS as published, 2012 without the goodwill impairment (the company's own figure)
# ══════════════════════════════════════════════════════════════════
EPS, REP, SALES, SH, AC = (dict(G[k]) for k in ("EPS", "REP", "SALES", "SH", "AC"))
ten = " ".join(["#"] * 10)
for f, y1 in ((AR09, 2009), (AR10, 2010)):
    ys = [y1 - i for i in range(10)]
    row = lambda lab: dict(zip(ys, grab(f, lab + " " + ten)))
    s, e = row(r"Net sales 2\)"), row(r"Diluted earnings 5\) \(in €\)")
    SALES[y1], REP[y1], EPS[y1] = s[y1], e[y1], e[y1]
    assert all(SALES[y] == s[y] and REP[y] == e[y] for y in ys), (f, "the overview restates an older year")
two = lambda f, lab, tail="": grab(f, lab + r" # #" + tail)
assert two(AR09, r"Diluted earnings per share \(in €\) 34") == [1.22, 3.07] and two(AR10, r"Diluted earnings per share \(in €\) 34") == [2.71, 1.22]
E11 = two(AR11, r"Diluted earnings per share \(in €\) 34")
E12, E12X = two(AR12, r"Diluted earnings per share \(in €\) 35"), two(AR12, r"Diluted earnings 2\)")
assert (E11, E12, E12X) == ([3.20, 2.71], [2.52, 2.93], [3.78, 2.93]), (E11, E12, E12X)
quote(AR12, "2) Excluding goodwill impairment of € 265 million.")
quote(AR12, "1) Restated according to IAS 8, see Note 03.")
quote(AR12, "2011 restated according to IAS 8, see Note 03, p. 203. Prior years are not restated")
# the overviews of 2011 and 2012 run over two pages: the three latest years, then the seven before
for f, ys, sales, eps in ((AR11, (2011, 2010, 2009), r"Net sales 2\) # # #", r"Diluted earnings 5\) \(in €\) # # #"), (AR12, (2012, 2011, 2010), r"Net sales 3\) # # #", r"Diluted earnings 4\) 7\) \(in €\) # # #")):
    F.setdefault("_o", {})[f] = (dict(zip(ys, grab(f, sales))), dict(zip(ys, grab(f, eps))))
o11, o12 = F.pop("_o").values()
assert o11 == ({2011: 13344, 2010: 11990, 2009: 10381}, {2011: 3.20, 2010: 2.71, 2009: 1.22}) and o12 == ({2012: 14883, 2011: 13322, 2010: 11990}, {2012: 3.78, 2011: 2.93, 2010: 2.71}), (o11, o12)
SH.update({2009: two(AR09, r"Weighted average number of shares for diluted earnings per share")[0] / 1e6, 2010: two(AR10, r"Weighted average number of shares for diluted earnings per share")[0] / 1e6,
           2011: two(AR11, r"Average number of shares")[0] / 1e6, 2012: two(AR12, r"Average number of shares")[0] / 1e6})
SH = {y: round(v, 6) for y, v in SH.items()}
# each vintage's own values of the years it states anew
V_EPS = {2009: {**EPS}, 2010: {**EPS}, 2011: {**EPS, 2011: E11[0]}, 2012: {**EPS, 2011: E12[1], 2012: E12X[0]}}
V_REP = {2009: {**REP}, 2010: {**REP}, 2011: {**REP, 2011: E11[0]}, 2012: {**REP, 2011: E12[1], 2012: E12[0]}}
V_SALES = {2009: {**SALES}, 2010: {**SALES}, 2011: {**SALES, 2011: 13344}, 2012: {**SALES, 2011: 13322, 2012: 14883}}


def accounts(f, sales, inv, debt, gross, tax, cfo="generated from"):
    """The income statement's, the balance sheet's and the cash flow statement's own rows; 'gross' and 'tax' are the change printed beside them."""
    return {"sales": two(f, f"Net sales {sales}"), "gross": two(f, "Gross profit", gross), "op": two(f, "Operating pro(?:ﬁ|fi)t"), "ni": two(f, "Net income attributable to shareholders"),
         "pre": two(f, "Income before taxes"), "tax": two(f, r"Income taxes \d\d", tax), "inv": two(f, f"Inventories {inv}"), "cfo": two(f, f"Net cash {cfo} operating activities"),
         "ppe": two(f, "Purchase of property, plant and equipment"), "intang": two(f, "Purchase of trademarks and other intangible assets"), "debt": debt}


AC[2009] = accounts(AR09, 35, 9, two(AR09, "Net borrowings"), r" \(10\.4%\)", r" \(56\.7%\)", cfo="from")
AC[2010] = accounts(AR10, 35, 8, two(AR10, "Net borrowings"), r" 21\.6%", r" 111\.0%")
AC[2011] = accounts(AR11, 35, 8, [-two(AR11, r"Net cash/\(net borrowings\)")[0], AC[2010]["debt"][0]], r" 10\.7%", r" 7\.9%")
AC[2012] = accounts(AR12, 36, 9, [-x for x in two(AR12, "Net cash")], r" 12\.2%", r" 25\.3%")
AC[2012].update(op=two(AR12, r"Operating profit 2\)"), ni=two(AR12, r"Net income attributable to shareholders 2\)"))      # without the goodwill impairment
GOODWILL = grab(AR12, r"Goodwill impairment losses 13 # –")
AC[2012]["pre"] = [grab(AR12, r"Income before taxes # 869 \(2\.1%\)") + GOODWILL, 869.0]
WANT = {2009: ([10381, 10799], [4712, 5256], [508, 1070], [245, 642], [358, 904], [113, 260], [1471, 1995], [1198, 497], [-195, -316], [-46, -60], [917, 2189]),
        2010: ([11990, 10381], [5730, 4712], [894, 508], [567, 245], [806, 358], [238, 113], [2119, 1471], [894, 1198], [-227, -195], [-42, -46], [221, 917]),
        2011: ([13344, 11990], [6344, 5730], [1011, 894], [671, 567], [927, 806], [257, 238], [2482, 2119], [792, 894], [-318, -227], [-58, -42], [-90, 221]),
        2012: ([14883, 13322], [7103, 6329], [1185, 953], [791, 613], [1116, 869], [327, 261], [2486, 2502], [942, 807], [-376, -318], [-58, -58], [-448, -90])}
KEYS = ("sales", "gross", "op", "ni", "pre", "tax", "inv", "cfo", "ppe", "intang", "debt")
for y, w in WANT.items():
    for k, v in zip(KEYS, w):
        assert AC[y][k] == v, (y, k, AC[y][k], v)
BRANDS = ("adidas", "Reebok", "TaylorMade-adidas Golf", "Rockport", "Reebok-CCM Hockey")
SEG = {}
for y, f, lead in ((2009, AR09, r"Sales by Brand \(€ in millions\) adidas # #"), (2010, AR10, r"Net sales by brand \(€ in millions\) adidas # #"),
                   (2011, AR11, r"Net Sales by Brand \(€ in millions\) adidas # #"), (2012, AR12, r"Net Sales by Brand \(€ in millions\) adidas # #")):
    t = text(f)
    i = re.search(lead.replace("#", r"[\d,]+"), t).start()
    rows = [grab(f, lead)]
    for b in BRANDS[1:]:
        m = re.search(re.escape(b) + r" ([\d,]+) ([\d,]+)", t[i:i + 600])
        quote(f, m.group(0))
        rows.append([float(x.replace(",", "")) for x in m.groups()])
    SEG[y] = rows
    assert abs(sum(r[0] for r in rows) - AC[y]["sales"][0]) < 25, (y, rows)      # a few centrally managed sales are in none of the brands
DPS = {2009: grab(AR09, r"Dividend # 2\) 0\.50 \(30\.0%\)"), 2010: grab(AR10, r"Dividend # 2\) 0\.35 128\.6%"), 2011: grab(AR11, r"Dividend # 1\) 0\.80 25\.0%"), 2012: grab(AR12, r"Dividend # 3\) 1\.00 35\.0%")}
assert DPS == {2009: 0.35, 2010: 0.80, 2011: 1.00, 2012: 1.35}, DPS
CN = {2009: -grab(AR09, r"Currency-neutral Group sales decreased #% as a result"), 2010: grab(AR10, r"Currency-neutral Group sales increased #% as a result"),
      2011: grab(AR11, r"In 2011, Group revenues grew #% on a currency-neutral"), 2012: grab(AR12, r"In 2012, Group revenues grew #% on a currency-neutral")}
assert CN == {2009: -6, 2010: 9, 2011: 13, 2012: 6}, CN
# the reports no longer give a figure for the order backlogs
quote(AR09, "books are less indicative of anticipated")
for f in (AR09, AR10, AR11, AR12, H113, N913):
    assert not re.search(r"(?i)backlogs?[^.]{0,120}\d+ ?%", text(f)), (f, "an order backlog figure: read it")

# ══════════════════════════════════════════════════════════════════
# 3. The history vintages
# ══════════════════════════════════════════════════════════════════
for f in (AR09, AR10, AR12):
    assert not re.search(r"(?i)\bcyclical", text(f)), (f, "read the wording first")
quote(AR11, "more cyclical companies at the beginning of 2011")      # the stock market's, not the company's own business
assert len(re.findall(r"(?i)\bcyclical", text(AR11))) == 1
for f in (AR11, AR12):
    quote(f, "Failure to anticipate and respond to changes in consumer demand")
for f in (AR09, AR10):      # the sentence stands in one column of a page of several
    quote(f, "Failure to anticipate and respond to")
    quote(f, "serious threats to our industry")
    quote(f, "changes in consumer demand for")
WHY = {y: (f"'Failure to anticipate and respond to changes in consumer demand for sporting goods products is one of the most serious threats' to the industry (Annual Report {y}), "
           "which nowhere calls the company's own business cyclical") for y in range(2009, 2013)}


def norm(fy):
    t = ["diluted EPS as published, per share after the 4-for-1 split of June 2006"]
    if fy - 9 <= 2004:
        t.append("from continuing operations for 2004 and 2005 (Salomon sold)")
    elif fy - 9 == 2005:
        t.append("from continuing operations for 2005 (Salomon sold)")
    if fy == 2012:
        t.append("2011 as restated, 2012 without EUR 265M of goodwill impairment (EUR 2.52 with it)")
    return t[0] + (": " + "; ".join(t[1:]) if t[1:] else "")


def actuals(fy):
    l, a, m = f"FY{fy % 100:02d}", AC[fy], lambda x: f"€{x:,.0f}M"
    s, s0 = a["sales"]
    e = V_EPS[fy]
    ex = " before goodwill impairment" if fy == 2012 else ""
    return {"prev_fy_op_margin": round(a["op"][0] / s * 100, 2), "prev_fy_op_margin_note": f"{l} operating profit{ex} {m(a['op'][0])} / sales {m(s)}", "prev_fy_net_margin": round(a["ni"][0] / s * 100, 2),
            "prev_fy_sales_growth": pct(s, s0), "prev_fy_op_growth": pct(*a["op"]), "prev_fy_eps_growth": pct(e[fy], e[fy - 1]), "tax_rate": round(a["tax"][0] / a["pre"][0], 4),
            "tax_note": f"{l} income taxes {m(a['tax'][0])} / income before taxes{ex} {m(a['pre'][0])}", "fcf_label": l, "cf_b": a["cfo"][0] / 1000,
            "fcf_b": round((a["cfo"][0] + a["ppe"][0] + a["intang"][0]) / 1000, 4), "net_debt_b": a["debt"][0] / 1000,
            "groups": [[n, r[0] / 1000, pct(r[0], r[1])] for n, r in zip(BRANDS, SEG[fy])], "groups_basis": f"{l} sales by brand, growth in euros"}


holds = [(G["AR04"], 2004), (G["AR05"], 2004), (G["AR06"], 2005), (G["AR07"], 2006), (G["AR08"], 2007), (AR09, 2009), (AR10, 2010)]
for fy, f in ((2009, AR09), (2010, AR10), (2011, AR11), (2012, AR12)):
    ys = range(fy - 9, fy + 1)
    v0 = F["history_vintages"][2]
    F["history_vintages"].append({
        "published": PUB(f), "sources": [SID[f]] + [SID[x] for x, y in holds if y in ys and x != f and PUB(x) < PUB(f)], "company": "adidas AG", "exchange": "Xetra", "listed_symbol": "ADS",
        "fy_label": f"FY{fy % 100:02d}", "business_line": v0["business_line"], "eps_normalized": {str(y): V_EPS[fy][y] for y in ys}, "eps_reported": {str(y): V_REP[fy][y] for y in ys},
        "revenue_eur_b": {str(y): V_SALES[fy][y] / 1000 for y in ys},
        "revenue_label": ("net sales, from continuing operations from 2004, Reebok from February 2006 (the report's ten-year overview)" if fy < 2012 else
                          "net sales, from continuing operations for 2004 and 2005, Reebok from February 2006, 2011 as restated (the report's ten-year overview)"),
        "shares_m": {str(y): SH[y] for y in ys}, "margin_signal_name": "Operating margin change", **actuals(fy), "dividend_annual": DPS[fy], "dividend_note": f"the dividend for {fy}, as proposed",
        "kind": "DURABLE", "why": WHY[fy], "pe_window_start": f"{fy - 9}-01-01", "normalization": norm(fy)})

# ══════════════════════════════════════════════════════════════════
# 4. The prints
# ══════════════════════════════════════════════════════════════════
h = {k: grab(H113, p) for k, p in (("sales", r"Net sales # # \(2\.8%\)"), ("gross", r"Gross profit # # 1\.5%"), ("op", r"Operating profit # # 4\.2%"), ("eps", r"Diluted earnings # # 5\.6%"))}
h["inv"] = grab(H113, r"Inventories # # 1\) \(4\.0%\)")
quote(H113, "Currency-neutral Group sales remained stable")
assert grab(H113, r"Total 1\) 7,134 7,341 \(3%\) #%") == 0
bn = lambda p: [round(x * 1000) for x in grab(N913, p)]
n = {"sales": bn(r"Group revenues decreased 4% to € # billion in the first nine months of 2013 from € # billion"), "gross": bn(r"remained stable at € # billion in the first nine months of 2013 \(2012: € # billion\)\. OPERATING"),
     "op": bn(r"Group operating profit remained stable at € # billion in the first nine months of 2013 \(2012: € # billion\)"), "inv": bn(r"Group inventories increased 6% to € # billion at the end of September 2013 versus € # billion"),
     "eps": grab(N913, r"earnings per share remained stable at € # \(2012: € #\)")}
quote(N913, "In the first nine months of 2013, Group revenues remained stable on a currency-neutral basis")
assert grab(N913, r"Total 1\) 11,013 11,514 \(4\) # Nine months net") == 0
SH13 = {f: grab(f, p) / 1e6 for f, p in ((H113, r"earnings per share was # \(2012 average"), (N913, r"diluted earnings per share was # \(2012 average"))}
assert h == {"sales": [7134, 7341], "gross": [3575, 3522], "op": [693, 665], "eps": [2.29, 2.17], "inv": [2611, 2721]}, h
assert n == {"sales": [11013, 11514], "gross": [5488, 5500], "op": [1157, 1159], "eps": [3.81, 3.82], "inv": [2513, 2367]}, n
assert set(SH13.values()) == {209.216186}
full = lambda y, e: {**{x: AC[y][x] for x in ("sales", "gross", "op", "inv")}, "eps": e}
P = [("Q4 2009", AR09, "2010-03-22", "full year 2009", full(2009, [1.22, 3.07]), CN[2009], SH[2009], "annual report"),
     ("Q4 2010", AR10, "2011-03-02", "full year 2010", full(2010, [2.71, 1.22]), CN[2010], SH[2010], "annual report"),
     ("Q4 2011", AR11, "2012-03-12", "full year 2011", full(2011, E11), CN[2011], SH[2011], "annual report"),
     ("Q4 2012", AR12, "2013-03-07", "full year 2012", full(2012, E12X), CN[2012], SH[2012], "annual report"),
     ("Q2 2013", H113, "2013-08-08", "first half of 2013", h, 0.0, SH13[H113], "half-year report"),
     ("Q3 2013", N913, "2013-11-07", "first nine months of 2013", n, 0.0, SH13[N913], "nine-month release")]
MON, NXT = G["MON"], G["NXT"]
for quarter, f, day, span, r, cn, sh, what in P:
    qn, y = int(quarter[1]), int(quarter[3:])
    m = lambda x, i: r[x][i] / r["sales"][i] * 100
    F["prints"].append({
        "quarter": quarter, "fy": y, "q": qn, "published": PUB(f), "source": SID[f], "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}, {what}", "release_time": F["sources"][SID[f]]["filed"],
        "raw": {x: list(r[x]) for x in ("sales", "gross", "op", "inv", "eps")}, "span": span, "sales_b": r["sales"][0] / 1000, "sales_pct": pct(*r["sales"]), "cn_pct": cn, "backlog_pct": None,
        "gross_margin": round(m("gross", 0), 2), "gross_margin_bp": round((m("gross", 0) - m("gross", 1)) * 100, 1), "op_margin": round(m("op", 0), 2), "op_margin_bp": round((m("op", 0) - m("op", 1)) * 100, 1),
        "inventory_pct": pct(*r["inv"]), "inventory_gap": round((r["inv"][0] / r["inv"][1] - r["sales"][0] / r["sales"][1]) * 100, 1), "eps": r["eps"][0], "eps_prior": r["eps"][1], "eps_pct": pct(*r["eps"]),
        "shares_m": round(sh, 3), "margin_guide": None, "next_print": NXT[qn].format(y=y, n=y + 1)})
cal = lambda y, f: f"Financial Calendar {y} of the Annual Report {y - 1} ({SID[f]})"
quote(AR10, "First Quarter 2011 Results")
for q, day, what, ev in (
        ("Q4 2009", "2010-03-03", "annual 2009 results", cal(2010, AR09)), ("Q1 2010", "2010-05-04", "first-quarter 2010 results", cal(2010, AR09)), ("Q2 2010", "2010-08-04", "half-year 2010 results", cal(2010, AR09)),
        ("Q3 2010", "2010-11-04", "nine-month 2010 results", cal(2010, AR09)), ("Q1 2011", "2011-05-05", "first-quarter 2011 results", cal(2011, AR10)), ("Q2 2011", "2011-08-04", "half-year 2011 results", cal(2011, AR10)),
        ("Q3 2011", "2011-11-03", "nine-month 2011 results", cal(2011, AR10)), ("Q4 2011", "2012-03-07", "annual 2011 results", cal(2012, AR11)), ("Q1 2012", "2012-05-03", "first-quarter 2012 results", cal(2012, AR11)),
        ("Q2 2012", "2012-08-02", "half-year 2012 results", cal(2012, AR11)), ("Q3 2012", "2012-11-08", "nine-month 2012 results", cal(2012, AR11)), ("Q1 2013", "2013-05-03", "first-quarter 2013 results", cal(2013, AR12))):
    F["unreached_prints"].append({"quarter": q, "published": nxt(day), "released": day, "what": what, "evidence": ev})
quote(N913, "Following its announcement in September")

# ══════════════════════════════════════════════════════════════════
# 5. Outlooks: an EPS range in euros is a field from the Annual Report 2009 on, an operating margin named as a level or a range is one too; sales are words
# ══════════════════════════════════════════════════════════════════
g_ = lambda fy, f, doc, words, **k: F["guides"].append({"fy": fy, "published": PUB(f), "source": SID[f], "doc": doc, "words": words, **k})
eps09 = grab(AR09, r"and to € 245 million; between € # and € #")
eps10 = grab(OL10, r"level between EUR # and EUR # \(previously: between EUR 1\.90 and EUR 2\.15\)")
eps11 = grab(AR10, r"to a level Net income attributable to shareholders increases 131% to Diluted earnings per share to increase to a level between € 1\.90 and € 2\.15 € 567 million; diluted earnings per share increases 122% to between € # and € #")
eps12 = grab(AR11, r"€ 3\.20 € 671 million € # – € #")
eps13 = grab(AR12, r"€ 791 million € # – € #")
eps13h = grab(H113, r"level between € # and € # compared to the 2012 basic and diluted earnings per share of € 3\.78 excluding")
eps13n = grab(N913, r"level between € # and € # compared to the 2012 basic and diluted earnings per share of € 3\.78 excluding goodwill")
assert (eps09, eps10, eps11, eps12, eps13, eps13h, eps13n) == ([1.90, 2.15], [2.05, 2.30], [2.98, 3.12], [3.52, 3.68], [4.25, 4.40], [4.25, 4.40], [3.92, 4.06])
om = {f: grab(f, p) for f, p in ((AR09, r"Increase operating margin to a level around #%"), (AR10, r"Increase operating margin to between #% and #%"), (AR11, r"forecasted to increase to a level approaching #%"),
                                 (AR12, r"forecasted to increase to a level approaching #%"), (H113, r"operating margin target of approaching #%"),
                                 (N913, r"operating margin for the adidas Group to increase to a level of around #% \(2012 excluding goodwill impairment losses: 8\.0%\)"))}
assert om == {AR09: 6.5, AR10: [7.5, 8.0], AR11: 8.0, AR12: 9.0, H113: 9.0, N913: 8.5}, om
lv = lambda f: om[f] if isinstance(om[f], list) else [om[f], om[f]]
g_(2010, AR09, "Annual Report 2009", "currency-neutral sales up at a low- to mid-single-digit rate, gross margin between 46% and 47%, operating margin around 6.5%, diluted EPS €1.90 to €2.15", eps=eps09, op_margin=lv(AR09))
g_(2010, OL10, "ad hoc release of 22 April 2010", "earnings per share between €2.05 and €2.30 (before: €1.90 to €2.15)", eps=eps10)
g_(2011, AR10, "Annual Report 2010", "currency-neutral sales up at a mid- to high-single-digit rate, gross margin 47.5% to 48.0%, operating margin 7.5% to 8.0%, diluted EPS €2.98 to €3.12", eps=eps11, op_margin=lv(AR10))
g_(2012, AR11, "Annual Report 2011", "currency-neutral sales up at a mid- to high-single-digit rate, gross margin around 47.5%, operating margin 'approaching 8.0%', EPS up 10% to 15% to €3.52 to €3.68", eps=eps12, op_margin=lv(AR11))
g_(2013, AR12, "Annual Report 2012", "currency-neutral sales up at a mid-single-digit rate, gross margin 48.0% to 48.5%, operating margin 'approaching 9.0%', EPS up 12% to 16% to €4.25 to €4.40", eps=eps13, op_margin=lv(AR12))
g_(2013, H113, "half-year report 2013", "currency-neutral sales up at a low- to mid-single-digit rate, gross margin 48.5% to 49.0% (before: 48.0% to 48.5%), operating margin 'approaching 9.0%', EPS €4.25 to €4.40", eps=eps13h, op_margin=lv(H113))
# a net income outlook in euros over the latest diluted share count printed (the KMI rule): the nine-month release prints the same €3.92 to €4.06 seven weeks later
ni13 = grab(OL13, r"to a level of EUR # million to EUR # million \(previously: EUR 890 million to EUR 920 million\)")
assert ni13 == [820, 850] and grab(OL13, r"an operating margin of around #% \(previously: approaching 9\.0%\)") == 8.5
quote(OL13, "For immediate release September 19, 2013")
quote(OL13, "low-single-digit currency-neutral sales increase (previously: low- to mid-single digit increase)")
sh13 = round(SH13[H113], 3)
g_(2013, OL13, "ad hoc release of 19 September 2013", "currency-neutral sales up at a low-single-digit rate (before: low- to mid-single-digit), operating margin around 8.5% (before: approaching 9.0%), net income €820M to €850M (before: €890M to €920M)",
   eps=[round(x / sh13, 2) for x in ni13], ni_m=ni13, ni_shares_m=sh13, op_margin=[8.5, 8.5], cited_until=PUB(N913))      # found after the models from November 2013 on were built: they use nothing of it and do not list it
assert F["guides"][-1]["eps"] == eps13n
g_(2013, N913, "nine-month 2013 release", "currency-neutral sales up at a low-single-digit rate, gross margin 48.5% to 49.0%, operating margin around 8.5%, EPS €3.92 to €4.06", eps=eps13n, op_margin=lv(N913))
for f, s in ((AR09, "Increase gross margin to a level between 46% and 47%"), (AR09, "at a low- to mid-single-digit rate"), (AR10, "Gross margin level between 47.5% and 48.0%"), (AR10, "sales to increase at a mid- to high-single-digit rate"),
             (AR11, "around 47.5%"), (AR11, "increase at a rate of 10% to 15%"), (AR11, "mid- to high-single-digit rate"), (AR12, "48.0% – 48.5%"), (AR12, "at a rate of 12% to 16% to a level between"), (AR12, "increase at a mid-single-digit rate"),
             (H113, "(previously: between 48.0% and 48.5%)"), (H113, "We forecast adidas Group sales to increase at a low- to mid-single-digit rate on a currency-neutral basis"),
             (N913, "grow at a low-single-digit rate on a currency-neutral basis"), (N913, "level between 48.5% and 49.0%")):
    quote(f, s)
F["dividends"] += [{"published": PUB(f), "source": SID[f], "annual": DPS[y], "note": f"the dividend for {y}, as proposed"} for y, f in ((2009, AR09), (2010, AR10), (2011, AR11), (2012, AR12))]
note = lambda kind, f, t: F["notes"].append({"kind": kind, "published": PUB(f), "source": SID[f], "text": t})
rb = lambda y: f"sales €{SEG[y][1][0]:,.0f}M, {pct(*SEG[y][1]):+.1f}% in euros"
note("reebok", AR09, f"Reebok brand: {rb(2009)}, down 8% currency-neutral in 2009")
note("bond", AR09, "Convertible bond of €400M converted in full into shares in 2009: 209.2M shares outstanding at the year-end (193.5M a year before)")
note("prelim", OL10, "Preliminary first quarter of 2010 (22 April 2010): sales up 4% currency-neutral to almost €2.7B, operating profit €260M (€58M a year before), diluted EPS €0.80 (€0.04); "
     "a lawsuit settlement and a trademark sale each added a low-double-digit million amount")
note("reebok", AR10, f"Reebok brand: {rb(2010)}, up 12% currency-neutral in 2010")
note("next_year", AR10, "Route 2015 (Annual Report 2010): compound annual earnings growth of 15% to 2015 and an operating margin of 11% by 2015 at the latest")
note("shares", AR10, "Registered shares replaced the bearer shares in October 2010 (ISIN DE000A1EWWW0, before DE0005003404), one for one")
note("reebok", AR11, f"Reebok brand: {rb(2011)}, up 6% currency-neutral in 2011")
note("next_year", AR11, "Route 2015 targets stand (Annual Report 2011): 45% to 50% more currency-neutral sales from 2010 to 2015")
note("bond", CB12, "Convertible bond offering of up to €500M, due June 2019 (14 March 2012), convertible into about 6.3M shares")
note("reebok", AR12, f"Reebok brand: {rb(2012)} in 2012")
note("goodwill", AR12, "Goodwill impairment of €265M in 2012: diluted EPS €2.52 with it, €3.78 without it (the figure used)")
note("india", AR12, "Irregularities at Reebok India Company: 2011 restated, net income €58M lower and EPS €2.93 (€3.20 as first published)")
note("next_year", AR12, "Route 2015 targets stand (Annual Report 2012): compound annual earnings growth of 15% and an operating margin of 11.0%")
for f, s in ((AR09, "Total Reebok brand sales decline 8%"), (AR09, "subsequently converted in full by bondholders into adidas AG"), (AR09, "209,216 193,516"), (OL10, "increased 4% both on a currency-neutral basis and in euro terms to almost EUR 2.7 billion"),
             (OL10, "increased to EUR 260 million in the first quarter of 2010 (2009: EUR 58 million)"), (OL10, "amounted to EUR 0.80 in the quarter (2009: EUR 0.04)"),
             (OL10, "contributed a low-double-digit million euro amount each to this development"), (AR10, "Reebok brand sales increase 12%"), (AR10, "11.10. adidas AG converts its no-par-value bearer shares to"),
             (AR10, "ISIN DE000A1EWWW0 on the stock exchange (previously: DE0005003404)"), (AR10, "we intend to achieve a compound annual growth rate of 15% over the five years"), (AR10, "operating margin of 11% sustainably by"),
             (AR11, "Group sales are targeted to grow 45% to 50% on a currency-neutral"), (CB12, "convertible bond of up to EUR 500 million maturing on June 14, 2019"), (CB12, "approximately 6.3 million new or existing adidas AG shares"),
             (AR12, "attributable to shareholders of € 58 million for 2011"), (AR12, "irregularities at Reebok India Company"), (AR12, "growth rate of 15% and to reach an operating margin of 11% sustainably"),
             (AR12, "8% 3) 11.0% 11.0%")):
    quote(f, s)
assert SEG[2009][1] == [1603, 1717] and SEG[2012][1] == [1667, 1940]
# CLOUD goes live on 2012-10-30: read on the Annual Report 2012, the report in force on every date built after it
for f in (AR12, H113, N913):
    assert not re.search(r"(?i)\bcloud", text(f)), (f, "names the cloud: read the wording first")
F["theme_reads"].append({"theme": "CLOUD", "published": PUB(AR12), "source": SID[AR12], "applies": False, "text": "the Annual Report 2012 never names it"})

# ══════════════════════════════════════════════════════════════════
# 6. The price series against the reports, through the change to registered shares
# ══════════════════════════════════════════════════════════════════
for f, y1, p in ((AR09, 2009, r"Share price at year-end \(in €\) " + ten), (AR10, 2010, r"Share price at year-end \(in €\) " + ten), (AR11, 2011, r"Share price at year-end \(in €\) # # #"), (AR12, 2012, r"Share price at year-end \(in €\) # # #")):
    F["price_basis"]["year_end"][SID[f]] = {str(y1 - i): x for i, x in enumerate(grab(f, p))}
assert [F["price_basis"]["year_end"][SID[f]][str(y)] for f, y in ((AR09, 2009), (AR10, 2010), (AR11, 2011), (AR12, 2012))] == [37.77, 48.89, 50.26, 67.33]
F["price_basis"]["note"] += (". The year-end prices of 2009-2012 in the later reports are Yahoo's to the cent, so the series runs through the change from bearer to registered shares of October 2010")
F["_doc"] = F["_doc"].replace("2008-2009, generated by retro/generators/ads/gen_ads.py", "2008-2013, generated by retro/generators/ads/gen_ads.py and gen_ads_2010.py")

# ── every earlier fact unchanged ──
for k, v in BASE.items():
    if isinstance(v, list):
        assert F[k][:len(v)] == v, (k, "an earlier fact changed")
        assert all(x.get("published", "9") > "2010-01-01" for x in F[k][len(v):]), k
    elif k in ("sources", "release_dates"):
        assert all(F[k][i] == x for i, x in v.items()), k
    elif k == "price_basis":
        assert all(F[k]["year_end"][i] == x for i, x in v["year_end"].items()) and F[k]["tolerance"] == v["tolerance"], k
    elif k != "_doc":
        assert json.loads(json.dumps(F[k])) == v, (k, "an earlier fact changed")
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
C = G["CHECKLIST"]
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
