#!/usr/bin/env python3
"""
Extend retro/facts/BAS.json (BASF; Xetra: BAS) with 2010-2013, from BASF's own reports.

    python3 -I retro/generators/bas/gen_bas_2010.py DIR [--check]
    python3 -I retro/generators/bas/gen_bas_2010.py --urls     # the URLs of the documents this file adds (gen_bas.py lists its own 20)

DIR holds the PDFs of both lists, converted by retro/tools/pdf2text.py. gen_bas.py is run first, in memory, and its 2008-2009 facts must be
byte for byte the committed ones (BASE_SHA); this file only appends to them. Its helpers (row, quote, column_quote) do the reading, so every
figure comes from its own labelled row and every quotation is asserted in its own report. Writes DIR/checklist_bas.json for both parts.
Later ranges append to this sheet (a gen_bas_2014.py), so keep it byte-stable.
"""
import contextlib
import copy
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_SHA = "f6dde736ed9e1a747fe8a42b5ebefb8963fc5cf4fe59adb2b9b5cb30fee8ba59"      # sha256 of the sheet gen_bas.py writes
_cal = lambda s: ("cal", s)
ADD = {     # id: (file, title, day, the words that date it: in the report itself, or in an earlier one (id, words), supports)
    "BF22": ("2010/BASF_Overview_Full_Year_2009.pdf", "BASF Overview Full Year and 4th Quarter 2009", "2010-02-25", ("BF22", "on February 25, 2010"),
             "Q4 2009 and the full year 2009: sales, income, segments, earnings per share, special items; the 2010 outlook"),
    "BF23": ("2010/BASF_Report_2009.pdf", "BASF Report 2009", "2010-03-11", ("BF22", "will be published on March 11, 2010."),
             "the ten-year summary 2000-2009, the 2009 segments, cash flow and taxes, the proposed dividend; its words on cyclicality"),
    "BF24": ("2010/BASF_First_Quarter_Results_2010.pdf", "BASF 1st Quarter Results 2010", "2010-04-29", ("BF24", "Published on April 29, 2010"),
             "Q1 2010 and Q1 2009 sales, income, segments; the 2010 outlook"),
    "BF25": ("2010/BASF_First_Half_Results_2010.pdf", "BASF Interim Report 1st Half 2010", "2010-07-29", ("BF25", "Published on July 29, 2010"),
             "Q2 2010 and Q2 2009 sales, income, segments; the 2010 outlook"),
    "BF26": ("2010/BASF_Third_Quarter_Results_2010.pdf", "BASF Interim Report 3rd Quarter 2010", "2010-10-28", ("BF26", "Published on October 28, 2010"),
             "Q3 2010 and Q3 2009 sales, income, segments; the 2010 outlook with its sales figure"),
    "BF27": ("2011/BASF_Overview_Full_Year_2010.pdf", "BASF Overview Full Year and 4th Quarter 2010", "2011-02-24", ("BF27", "on February 24, 2011"),
             "Q4 2010 and the full year 2010: sales, income, segments, earnings per share, special items; the 2011 outlook"),
    "BF28": ("2011/BASF_Report_2010.pdf", "BASF Report 2010", "2011-03-10", ("BF27", "will be published on March 10, 2011."),
             "the ten-year summary 2001-2010, the 2010 segments, cash flow and taxes, the proposed dividend; its words on cyclicality"),
    "BF29": ("2011/BASF_First_Quarter_Results_2011.pdf", "BASF Interim Report 1st Quarter 2011", "2011-05-06", ("BF29", "Published on May 6, 2011"),
             "Q1 2011 and Q1 2010 sales, income, segments; the 2011 outlook"),
    "BF30": ("2011/BASF_Second_Quarter_Results_2011.pdf", "BASF Interim Report 1st Half 2011", "2011-07-28", ("BF30", "Published on July 28, 2011"),
             "Q2 2011 and Q2 2010 sales, income, segments; the 2011 outlook"),
    "BF31": ("2011/BASF_Third_Quarter_Results_2011.pdf", "BASF Interim Report 3rd Quarter 2011", "2011-10-27", ("BF31", "Published on October 27, 2011"),
             "Q3 2011 and Q3 2010 sales, income, segments; the 2011 outlook"),
    "BF32": ("2012/BASF_Report_2011.pdf", "BASF Report 2011", "2012-02-24", ("BF31", "Feb. 24, 2012"),
             "Q4 2011 and the full year 2011: sales, income, segments, earnings per share, special items; the ten-year summary 2002-2011, cash flow "
             "and taxes, the proposed dividend; the 2012 outlook; its words on cyclicality"),
    "BF33": ("2012/BASF_First_Quarter_Results_2012.pdf", "BASF Interim Report 1st Quarter 2012", "2012-04-27", ("BF33", "Published on April 27, 2012"),
             "Q1 2012 and Q1 2011 sales, income, segments; the 2012 outlook"),
    "BF34": ("2012/BASF_Second_Quarter_Results_2012.pdf", "BASF Interim Report 1st Half 2012", "2012-07-26", ("BF34", "Published on July 26, 2012"),
             "Q2 2012 and Q2 2011 sales, income, segments; the 2012 outlook"),
    "BF35": ("2012/BASF_Third_Quarter_Results_2012.pdf", "BASF Interim Report 3rd Quarter 2012", "2012-10-25", ("BF35", "Published on October 25, 2012"),
             "Q3 2012 and Q3 2011 sales, income, segments; the 2012 outlook"),
    "BF36": ("2013/BASF_Report_2012.pdf", "BASF Report 2012", "2013-02-26", ("BF35", "Feb. 26, 2013"),
             "Q4 2012 and the full year 2012: sales, income, segments, earnings per share, special items; the ten-year summary 2003-2012, cash flow "
             "and taxes, the proposed dividend; the 2013 outlook; its words on cyclicality"),
    "BF37": ("2013/BASF_Restated_Figures_2012.pdf", "BASF Restated Figures 2012", "2013-03-22", ("BF39", "accounting standards and published on March 22, 2013."),
             "2012 restated for IFRS 10, IFRS 11, IAS 19 (revised) and the segments from January 1, 2013; the 2013 outlook against it"),
    "BF38": ("2013/BASF_First_Quarter_Results_2013.pdf", "BASF Interim Report 1st Quarter 2013", "2013-04-26", ("BF38", "Published on April 26, 2013"),
             "Q1 2013 and Q1 2012 (restated) sales, income, segments; the 2013 outlook"),
    "BF39": ("2013/BASF_Second_Quarter_Results_2013.pdf", "BASF Interim Report 1st Half 2013", "2013-07-25", ("BF39", "Published on July 25, 2013"),
             "Q2 2013 and Q2 2012 (restated) sales, income, segments; the 2013 outlook"),
    "BF40": ("2013/BASF_Third_Quarter_Results_2013.pdf", "BASF Interim Report 3rd Quarter 2013", "2013-10-25", ("BF40", "Published on October 25, 2013"),
             "Q3 2013 and Q3 2012 (restated) sales, income, segments; the 2013 outlook"),
}
# how the day is known, where the report does not print it as its own
HOW = {"BF22": "published 2010-02-25, the day of the annual press conference it was written for, as it says itself",
       "BF27": "published 2011-02-24, the day of the annual press conference it was written for, as it says itself",
       "BF23": "published 2010-03-11, the day the overview of the full year gives", "BF28": "published 2011-03-10, the day the overview of the full year gives",
       "BF32": "published 2012-02-24, the day the Q3 2011 report's calendar gives for the full-year results; BASF's release of that day offers the report",
       "BF36": "published 2013-02-26, the day the Q3 2012 report's calendar gives for the full-year results; BASF's release of that day offers the report",
       "BF37": "published 2013-03-22"}
g = {"__name__": "gen_bas", "__file__": os.path.join(HERE, "gen_bas.py")}
code = compile(open(g["__file__"], encoding="utf-8").read(), g["__file__"], "exec")
JCR = json.load(open(os.path.join(HERE, "documents.json"), encoding="utf-8"))
if "--urls" in sys.argv:
    print("\n".join(f"https://www.basf.com/dam/{JCR[a[0]]}/basf/www/global/documents/en/investor-relations/calendar-and-publications/reports/{a[0]}"
                    for a in ADD.values()))
    sys.exit(0)
CHECK, argv = "--check" in sys.argv, sys.argv
sys.argv = [g["__file__"], argv[1], "--check"]                       # the base generator, writing nothing
with contextlib.redirect_stdout(io.StringIO()):
    exec(code, g)
sys.argv = argv
assert hashlib.sha256(g["out"].encode()).hexdigest() == BASE_SHA, "the 2008-2009 facts differ from the committed ones"
F = json.loads(g["out"])
row, quote, column_quote, text, pct, half, yy, next_day, TOK, num = (g[k] for k in (
    "row", "quote", "column_quote", "text", "pct", "half", "yy", "next_day", "TOK", "num"))
D = g["DOCS"]
for sid, (p, title, day, ev, sup) in ADD.items():
    D[sid] = (p, title, day, ev, sup)
PUB = g["PUB"]
for sid, (p, title, day, ev, sup) in ADD.items():
    quote(*ev)
    F["sources"][sid] = {"published": next_day(day), "release_time": f"{HOW.get(sid, f'published {day}, as the report itself says')}; it counts from the "
                         "next Xetra trading day", "title": title, "url": g["url"](sid), "supports": sup}
    PUB[sid] = F["sources"][sid]["published"]

# ══ the ten-year summaries of the four annual reports ══
YEAR = {"BF23": 2009, "BF28": 2010, "BF32": 2011, "BF36": 2012}


def ten(sid):
    y1 = YEAR[sid]
    ys = [str(y) for y in range(y1 - 9, y1 + 1)]
    pre = r"Income before taxes and minority interests" if y1 <= 2010 else "Income before taxes"
    ordi = r"Income from ordinary activities" if y1 <= 2010 else pre
    r = {k: row(sid, lab, 10, tokens=10) for k, lab in (("sales", "Sales"), ("ebit", r"Income from operations \(EBIT\)"), ("ordinary", ordi))}
    r["net"] = row(sid, "Net income", 10, tokens=10) if y1 != 2011 else [num(x) for x in re.split(r"\s+", quote(
        sid, next(l for l in text(sid).splitlines() if re.match(r"\s*1,504\s+910\s", l)).strip()))]
    line = next(l for l in text(sid).splitlines() if re.match(r"\s*Earnings per share", l) and len(re.findall(r"\d+\.\d\d", l)) == 10)
    quote(sid, line.strip())
    r["eps"] = [float(x) for x in re.findall(r"\d+\.\d\d", line)]
    line = next(l for l in text(sid).splitlines() if len(re.findall(r"(?<!\S)(?:1,)?\d{3}\.\d(?!\S)", l)) == 10 and l.rstrip().endswith("918.5"))
    quote(sid, line.strip())
    r["shares"] = [float(x.replace(",", "")) for x in re.findall(r"(?<!\S)(?:1,)?\d{3}\.\d(?!\S)", line)]
    assert all(len(v) == 10 for v in r.values()), (sid, {k: len(v) for k, v in r.items()})
    return {k: dict(zip(ys, v)) for k, v in r.items()}


T = {sid: ten(sid) for sid in YEAR}
prev = g["T17"]
for sid, t in T.items():                                      # every year agrees with the summary before it
    for y in set(prev["eps"]) & set(t["eps"]):
        assert all(prev[k][y] == t[k][y] for k in ("sales", "net", "eps", "ebit", "ordinary", "shares")), (sid, y)
    prev = t

# ══ the one-off tests, each year on its own full-year report ══
SP = {}
v = row("BF22", "Special items", 2, tokens=2, after=r"Earnings per share adjusted for special items")
tx = row("BF22", "contained in special items", 1)
SP["2009"] = (-v[0], 0.0, -tx[0], "BF22")
v = row("BF27", "Special items", 2, tokens=2, after=r"Earnings per share adjusted for special items")
SP["2010"] = (-v[0], 0.0, None, "BF27")
fin = row("BF32", "Special items reported in financial result", 1)[0]
net11 = row("BF32", "Special items", 1, tokens=2, after=r"Earnings per share adjusted for special items")[0]
SP["2011"] = (-net11 - fin, fin, None, "BF32")
fin = row("BF36", "Special items reported in financial result", 1)[0]
net12 = row("BF36", "Special items", 1, tokens=2, after=r"Earnings per share adjusted for special items")[0]
SP["2012"] = (-net12 - fin, fin, None, "BF36")
F["one_off_tests_2010_2013"] = {}
for y, (e, f, t, sid) in SP.items():
    net = T["BF36"]["net"][y]
    s = e + f
    F["one_off_tests_2010_2013"][y] = {"special_items_ebit_m": e, "special_items_financial_m": f, "net_income_m": net, "source": sid}
    if s < 0:      # the AAPL FY2002 test: under half the year without them, even with no tax relief on the charges
        assert net / (net - s) > 0.5, (y, "the one-off test is met")
    else:          # the mirror: more than double the year without them
        assert net / (net - s) < 2, (y, "the mirror test is met")
quote("BF22", "Integration costs (Ciba and other)")

# ══ the quarterly prints ══
CALL = {"BF22": ("Q4 2009", 2009, 4, "Q1 2010 print (April 29, 2010)", ("BF22", "April 29, 2010")),
        "BF24": ("Q1 2010", 2010, 1, "Q2 2010 print (July 29, 2010)", ("BF24", "July 29, 2010")),
        "BF25": ("Q2 2010", 2010, 2, "Q3 2010 print (October 28, 2010)", ("BF25", "Oct. 28, 2010")),
        "BF26": ("Q3 2010", 2010, 3, "Q4 2010 print (February 24, 2011)", ("BF26", "Feb. 24, 2011")),
        "BF27": ("Q4 2010", 2010, 4, "Q1 2011 print (May 6, 2011)", ("BF27", "May 6, 2011")),
        "BF29": ("Q1 2011", 2011, 1, "Q2 2011 print (July 28, 2011)", ("BF29", "July 28, 2011")),
        "BF30": ("Q2 2011", 2011, 2, "Q3 2011 print (October 27, 2011)", ("BF30", "Oct. 27, 2011")),
        "BF31": ("Q3 2011", 2011, 3, "Q4 2011 print (February 24, 2012)", ("BF31", "Feb. 24, 2012")),
        "BF32": ("Q4 2011", 2011, 4, "Q1 2012 print (April 27, 2012)", ("BF32", "April 27, 2012")),
        "BF33": ("Q1 2012", 2012, 1, "Q2 2012 print (July 26, 2012)", ("BF33", "July 26, 2012")),
        "BF34": ("Q2 2012", 2012, 2, "Q3 2012 print (October 25, 2012)", ("BF34", "Oct. 25, 2012")),
        "BF35": ("Q3 2012", 2012, 3, "Q4 2012 print (February 26, 2013)", ("BF35", "Feb. 26, 2013")),
        "BF36": ("Q4 2012", 2012, 4, "Q1 2013 print (April 26, 2013)", ("BF36", "April 26, 2013")),
        "BF38": ("Q1 2013", 2013, 1, "Q2 2013 print (July 25, 2013)", ("BF38", "July 25, 2013")),
        "BF39": ("Q2 2013", 2013, 2, "Q3 2013 print (October 25, 2013)", ("BF39", "Oct. 25, 2013")),
        "BF40": ("Q3 2013", 2013, 3, "Q4 2013 print (February 25, 2014)", ("BF40", "Feb. 25, 2014"))}
U = r"(?:\s+million €)?"
E_, P_ = r"Income from operations \(EBIT\)" + U, r"Income before taxes and minority interests" + U
NEW = {}
for sid, (q, fy, n, nxt, cal) in CALL.items():
    quote(*cal)
    if sid in ("BF32", "BF36"):      # the annual report is the Q4 report: its tables by quarter (this year's, then the year before's)
        a = rf"^\s*Sales and earnings by quarter {fy} "
        b = rf"^\s*Sales and earnings by quarter {fy - 1} "
        two = lambda lab: [row(sid, lab, 4, x, tokens=5)[3] for x in (a, b)]
        sales, ebit, pre, net = two("Sales"), two(r"Income from operations \(EBIT\)"), two("Income before taxes and minority interests"), two("Net income")
        eps = [row(sid, r"Earnings per share\s+€", 4, x, tokens=5)[3] for x in (a, b)]
        seg = lambda n_, i: row(sid, n_, 8, r"^\s+1st quarter\s+2nd quarter\s+3rd quarter\s+4th quarter\s*$", tokens=8, nth=i)[6:8]
        ogs, chs, oge, che = seg("Oil & Gas", 0), seg("Chemicals", 0), seg("Oil & Gas", 2), seg("Chemicals", 2)
    else:
        sales, ebit, pre, net = (row(sid, lab, 2, tokens=3) for lab in ("Sales" + U, E_, P_, "Net income" + U))
        eps = row(sid, r"Earnings per share(?:\s+€| \(€\))", 2, tokens=3)
        o, c = row(sid, "Oil & Gas", 12, tokens=12), row(sid, "Chemicals", 12, tokens=12)
        ogs, chs, oge, che = o[:2], c[:2], o[9:11], c[9:11]
    if n == 4:
        shares, basis = T[{2009: "BF23", 2010: "BF28", 2011: "BF32", 2012: "BF36"}[fy]]["shares"][str(fy)], \
            "the report prints no quarterly average: shares outstanding at year-end"
        shares = 918.479 if shares == 918.5 else shares          # the exact count the interim reports print
        fx = vol = pri = port = None
    else:
        w = row(sid, r"Number of outstanding shares \(weighted average\)\s+(?:\(?in thousands\)?|1,000)", 2)
        shares, basis = w[0] / 1000, "weighted average of the quarter"
        f_ = r"^\s*Factors influencing sales"
        vol, pri, port, fx = (row(sid, lab, 1, f_)[0] or 0.0 for lab in ("Volumes", "Prices", r"Portfolio(?: measures)?", "Currencies"))
        assert abs(vol + pri + port + fx - pct(*sales)) <= 1.6, (q, vol, pri, port, fx, pct(*sales))
    raw = {"sales_m": sales, "ebit_m": ebit, "pretax_m": pre, "net_m": net, "og_ebit_m": oge, "ch_ebit_m": che, "og_sales_m": ogs, "ch_sales_m": chs,
           "fx_points": fx, "volume_points": vol, "price_points": pri, "portfolio_points": port}
    assert abs(net[0] / eps[0] - shares) / shares < 0.03, (q, net[0] / eps[0], shares)
    rep = pct(*sales)
    m, m0, t, t0 = ebit[0] / sales[0] * 100, ebit[1] / sales[1] * 100, pre[0] / sales[0] * 100, pre[1] / sales[1] * 100
    NEW[q] = {"quarter": q, "fy": fy, "q": n, "published": PUB[sid], "source": sid, "release": f"released {D[sid][2]}",
              "release_time": "released the trading day before: public by that day's Xetra close", "raw": raw, "sales_b": round(sales[0] / 1000, 3),
              "sales_pct": rep, "og_pct": pct(*oge), "ch_pct": pct(*che), "ebit_margin": round(m, 2), "ebit_margin_bp": round((m - m0) * 100, 1),
              "pretax_margin": round(t, 2), "pretax_margin_bp": round((t - t0) * 100, 1), "eps_q": eps[0], "eps_q_prior": eps[1],
              "shares_m": round(shares, 3), "shares_basis": basis, "lc_pct": round(rep - fx, 1) if fx is not None else rep,
              "lc_note": (f"sales {rep:+.1f}% as reported less {fx:+g} points of currencies" if fx is not None else
                          f"sales {rep:+.1f}% as reported: the report states the currency effect for the year only"),
              "factors_note": (f"volumes {vol:+g}%, prices {pri:+g}%, acquisitions and divestitures {port:+g}%, currencies {fx:+g}%"
                               if fx is not None else "volumes, prices and currencies stated for the year only"), "next_print": nxt}
# each quarter agrees with the year before's own report, until the segments or the standards changed
RECAST = {}
allp = {**{p["quarter"]: p for p in F["prints"]}, **NEW}
for q, p in NEW.items():
    o = allp.get(f"{q[:2]} {p['fy'] - 1}")
    if o and p["fy"] < 2013:
        for k in ("sales_m", "ebit_m", "pretax_m", "net_m", "og_ebit_m", "ch_ebit_m"):
            if p["raw"][k][1] != o["raw"][k][0]:      # a year-ago figure the later report recast: listed, never carried back
                RECAST[f"{q} {k}"] = [o["raw"][k][0], p["raw"][k][1]]
quote("BF37", "18,840    20,590    17,836    19,481     17,472     19,010    17,981    19,648    72,129    78,729")
assert [NEW[f"Q{i} 2013"]["raw"]["sales_m"][1] for i in (1, 2, 3)] == [18840.0, 17836.0, 17472.0]
assert [NEW[f"Q{i} 2012"]["raw"]["sales_m"][0] for i in (1, 2, 3, 4)] == [20590.0, 19481.0, 19010.0, 19648.0]
F["prints"] += list(NEW.values())

# ══ the annual vintages ══
EXCL = g["EXCL"]
NAMES = ["Chemicals", "Plastics", "Performance Products", "Functional Solutions", "Agricultural Solutions", "Oil & Gas", "Other"]
NORM = "earnings per share as BASF's ten-year summary prints them: IFRS from 2004, German GAAP to 2003"
CYC = {"BF23": ("To become even more cyclically robust, we are|expanding our portfolio of specialty chemicals.", "BASF Report 2009"),
       "BF28": ("Long-term goal to make our business less cyclical", "BASF Report 2010"),
       "BF32": ("while reducing the cyclicality of our earnings.", "BASF Report 2011"),
       "BF36": ("while reducing the cyclicality of our earnings.", "BASF Report 2012")}
DIV = {"BF23": (1.70, "Proposed dividend of €1.70 per share"), "BF28": (2.20, "Proposed dividend of €2.20 per share"),
       "BF32": (2.50, "Proposed dividend of €2.50 per share"), "BF36": (2.60, "Proposed dividend of €2.60 per share")}
CASH = {"BF23": "BASF bought back no shares in 2009", "BF28": "BASF bought back no shares in 2010",
        "BF32": "918.5 million shares outstanding at the end of 2011, as a year before", "BF36": "918.5 million shares outstanding at the end of 2012, as a year before"}
quote("BF23", "In 2009, BASF SE did not buy back any company shares under")
quote("BF28", "In 2010, BASF SE did not buy back any company shares.")


def cloud(sid):
    assert not re.search(r"\bcloud", text(sid), re.I), (sid, "the report names the cloud: read the passage")
    return f"read as out of scope: its registered scope names no chemicals business, and the {D[sid][1]} nowhere contains the word cloud"


def vintage(sid):
    y = YEAR[sid]
    t, y_, y0, rep = T[sid], str(y), str(y - 1), D[sid][1]
    e, s, o_ = t["ebit"][y_], t["sales"][y_], t["ordinary"][y_]
    seg = [(n, row(sid, n + (r" ?1?" if n == "Other" else ""), 6, tokens=6)[:2]) for n in NAMES]
    og, ch = (row(sid, n, 6, tokens=6, nth=1)[:2] for n in ("Oil & Gas", "Chemicals"))
    assert abs(sum(v[0] for _, v in seg) - s) <= 2, (sid, seg, s)
    own = {k: sum(allp[f"Q{i} {y}"]["raw"][k][0] for i in (1, 2, 3, 4)) for k in ("og_ebit_m", "ch_ebit_m")}
    assert abs(og[0] - own["og_ebit_m"]) <= 1 and abs(ch[0] - own["ch_ebit_m"]) <= (10 if y == 2009 else 2), (sid, og, ch, own)
    # the four quarters, rounded; within 2009 the later reports recast Chemicals by a few million
    gr = [[n, round(v[0] / 1000, 3), pct(*v)] for n, v in seg]
    gr = sorted(gr[:-1], key=lambda x: -x[1]) + gr[-1:]
    fcf = row(sid, "Cash provided by operating activities", 1, r"^\s*Cash provided by operating activities\s+[\d,]+\s+[\d,]+\s*$", tokens=2)[0]
    pay = row(sid, "Payments related to property, plant and equipment and intangible assets", 1, tokens=2)[0]
    cash = row(sid, "Cash and cash equivalents as of end of year", 1, tokens=2)[0]
    tax = abs(row(sid, r"Income taxes(?:/effective tax rates?)", 4, tokens=4)[0])
    assert abs(tax / o_ * 100 - row(sid, r"Income taxes(?:/effective tax rates?)", 4, tokens=4)[1]) < 0.06, (sid, tax, o_)
    quote(sid, DIV[sid][1])
    w, rep_ = CYC[sid]
    kept = {k: v for k, v in t["eps"].items() if k not in EXCL}
    ex = {k: v for k, v in EXCL.items() if k in t["eps"]}
    return {"published": PUB[sid], "sources": [sid], "company": "BASF SE", "exchange": "Xetra", "listed_symbol": "BAS", "fy_label": f"FY{yy(y)}",
            "business_line": "chemicals, plastics, performance and crop protection products, oil and gas", "eps_normalized": kept,
            "eps_as_reported": t["eps"], "excluded_years": ex, "revenue_eur_b": {k: round(v / 1000, 3) for k, v in t["sales"].items()},
            "revenue_label": "sales", "shares_m": t["shares"], "margin_signal_name": "Pre-tax margin change",
            "prev_fy_pretax_margin": round(o_ / s * 100, 2),
            "prev_fy_pretax_margin_note": f"FY{yy(y)} income before taxes and minority interests €{o_:,.0f}M / sales €{s:,.0f}M ({rep})",
            "prev_fy_ebit_margin": round(e / s * 100, 2), "prev_fy_sales_growth": pct(s, t["sales"][y0]), "prev_fy_og_pct": pct(*og),
            "prev_fy_ch_pct": pct(*ch), "tax_rate": round(tax / o_, 4), "tax_note": f"FY{yy(y)} income taxes €{tax:,.0f}M / €{o_:,.0f}M ({rep})",
            "fcf_label": f"FY{yy(y)}", "fcf_b": round((fcf + pay) / 1000, 2),
            "fcf_note": f"cash provided by operating activities €{fcf:,.0f}M less payments for property, plant and equipment and intangible assets €{-pay:,.0f}M",
            "cash_b": round(cash / 1000, 2), "dividend_annual": DIV[sid][0], "dividend_note": f"the FY{y} dividend proposed to the annual meeting ({rep})",
            "cash_return_text": CASH[sid], "groups": gr, "groups_basis": f"FY{yy(y)} sales by segment ({rep})",
            "why": f"'{column_quote(sid, w)}' ({rep_})", "pe_window_start": None,
            "normalization": NORM + ("; " + EXCL["2001"]["note"] if ex else ""), **({"theme_reads": {"CLOUD": cloud(sid)}} if y >= 2011 else {})}


V = [vintage(s) for s in YEAR]
quote("BF32", "while reducing the cyclicality of our earnings.")
# 2012 as BASF restated it on 2013-03-22: the same history with that year, its segments, cash flow and taxes replaced
r2 = lambda lab: row("BF37", lab, 2, tokens=3)
sal, ebt, ptx, eps = r2(r"Sales\s+million €"), r2(r"Income from operations \(EBIT\)\s+million €"), r2(r"Income before taxes and minority interests\s+million €"), \
    r2(r"Earnings per share\s+€")
assert (sal[1], ebt[1], ptx[1], eps[1]) == tuple(T["BF36"][k]["2012"] for k in ("sales", "ebit", "ordinary", "eps"))
R = copy.deepcopy(V[-1])
SEG13 = ["Chemicals", "Functional Materials & Solutions", "Performance Products", "Oil & Gas", "Agricultural Solutions", "Other"]
gr = [[n, round(row("BF37", n, 5, r"^Sales \(million €\)", tokens=5)[4] / 1000, 3), None] for n in SEG13]
assert abs(sum(x[1] for x in gr) - sal[0] / 1000) < 0.002
taxr = row("BF37", "Income taxes", 9, tokens=9)
tax = -taxr[8]
assert -taxr[9 - 1] == tax and -row("BF37", "Income taxes", 10, tokens=10)[9] == 3214.0
fcf = row("BF37", "Cash provided by operating activities", 2, tokens=3)[0]
pay = row("BF37", "Payments related to intangible assets and property, plant and equipment", 2, tokens=3)[0]
cash = row("BF37", "Cash and cash equivalents at the end of the year", 2, tokens=3)[0]
rep = D["BF37"][1]
R.update(published=PUB["BF37"], sources=["BF36", "BF37"],
         business_line="chemicals, performance products, functional materials and solutions, crop protection, oil and gas",
         eps_normalized={**R["eps_normalized"], "2012": eps[0]}, revenue_eur_b={**R["revenue_eur_b"], "2012": round(sal[0] / 1000, 3)},
         prev_fy_pretax_margin=round(ptx[0] / sal[0] * 100, 2),
         prev_fy_pretax_margin_note=f"FY12 income before taxes and minority interests €{ptx[0]:,.0f}M / sales €{sal[0]:,.0f}M ({rep})",
         prev_fy_ebit_margin=round(ebt[0] / sal[0] * 100, 2), tax_rate=round(tax / ptx[0], 4),
         tax_note=f"FY12 income taxes €{tax:,.0f}M / €{ptx[0]:,.0f}M ({rep})", fcf_b=round((fcf + pay) / 1000, 2),
         fcf_note=f"cash provided by operating activities €{fcf:,.0f}M less payments for intangible assets and property, plant and equipment €{-pay:,.0f}M",
         cash_b=round(cash / 1000, 2), groups=sorted(gr[:-1], key=lambda x: -x[1]) + gr[-1:],
         groups_basis=f"FY12-restated sales by segment as of January 1, 2013 ({rep})",
         normalization=NORM + f"; 2012 as restated for IFRS 10, IFRS 11 and IAS 19 (€{eps[0]:.2f}, €{eps[1]:.2f} as first reported)")
R["theme_reads"] = {"CLOUD": cloud("BF36") + f" (nor do the {rep})"}
cloud("BF37")
V.append(R)
F["history_vintages"] += V

# ══ the full-year actuals of the two Q4 reports that precede their annual report ══
for q, y, sid, v in (("Q4 2009", 2009, "BF22", V[0]), ("Q4 2010", 2010, "BF27", V[1])):
    f = [row(sid, lab, 5, tokens=5)[3] for lab in ("Sales", r"Income from operations \(EBIT\)", P_, "Net income", r"Earnings per share \(€\)")]
    t = T["BF23" if y == 2009 else "BF28"]
    assert f == [t[k][str(y)] for k in ("sales", "ebit", "ordinary", "net", "eps")], (q, f)
    og, ch = (row(sid, n, 12, tokens=12, nth=2)[9:11] for n in ("Oil & Gas", "Chemicals"))
    assert (pct(*og), pct(*ch)) == (v["prev_fy_og_pct"], v["prev_fy_ch_pct"]), (q, og, ch)
    tax = row(sid, "Income taxes", 5, tokens=6)[3]
    assert round(tax / f[2], 4) == v["tax_rate"]
    NEW[q]["fy_actual"] = {"fy": y, "fy_label": f"FY{yy(y)}", "eps_normalized": f[4], "revenue_eur_b": round(f[0] / 1000, 3),
                           "shares_m": t["shares"][str(y)], "pretax_margin": v["prev_fy_pretax_margin"], "ebit_margin": v["prev_fy_ebit_margin"],
                           "pretax_margin_note": f"FY{yy(y)} income before taxes and minority interests €{f[2]:,.0f}M / sales €{f[0]:,.0f}M ({D[sid][1]})",
                           "sales_growth": v["prev_fy_sales_growth"], "og_pct": pct(*og), "ch_pct": pct(*ch), "tax_rate": v["tax_rate"],
                           "tax_note": f"FY{yy(y)} income taxes €{tax:,.0f}M / €{f[2]:,.0f}M ({D[sid][1]})",
                           "normalization_note": f"FY{y} €{f[4]:.2f} from the overview of the full year"}

# ══ outlooks ══
G = lambda fy, sid, words, **k: {"fy": fy, "published": PUB[sid], "source": sid, "doc": D[sid][1], "words": words, **k}
# its income from operations ("more than €8 billion" before special items) is an open floor on another measure: no margin guide (README)
column_quote("BF26", "Overall, we aim for sales of around €63 bil=|lion and income from operations before special items of more|than €8 billion.")
F["guides"] += [
    G(2010, "BF22", column_quote("BF22", "we expect higher sales|in 2010 and a significant increase in income from operations.")),
    G(2010, "BF24", column_quote("BF24", "We expect sales growth that outpaces global chemical production as well as a considerable improvement in earnings")),
    G(2010, "BF25", column_quote("BF25", "Overall, we|expect higher sales and a significant increase in earnings|in 2010.")),
    G(2010, "BF26", column_quote("BF26", "We aim to reach record levels in sales and earnings|in 2010."), sales_b=63.0, sales_growth=pct(63000.0, T["BF23"]["sales"]["2009"]), sales_word="around",
      sales_quote=column_quote("BF26", "we aim for sales of around €63 bil=|lion")),
    G(2011, "BF27", column_quote("BF27", "Overall, we aim to significantly exceed the 2010 record levels in sales and income from operations.")),
    G(2011, "BF29", column_quote("BF29", "We continue to aim to significantly exceed the 2010|record levels in sales and earnings.")),
    G(2011, "BF30", column_quote("BF30", "We aim for a significant improvement in sales and earnings")),
    G(2011, "BF31", column_quote("BF31", "We aim for a significant improvement in sales and earnings")),
    G(2012, "BF32", column_quote("BF32", "We strive to exceed the 2011 record levels in sales and income from operations.")),
    G(2012, "BF33", column_quote("BF33", "Outlook confirmed: we aim to improve sales and earnings")),
    G(2012, "BF34", column_quote("BF34", "Outlook confirmed: we aim to improve sales and earnings despite growing economic risks")),
    G(2012, "BF35", column_quote("BF35", "Outlook confirmed: we aim to improve sales and earnings")),
    G(2013, "BF36", column_quote("BF36", "We want to exceed the 2012 levels in sales and income|from operations.")),
    G(2013, "BF37", column_quote("BF37", "We aim to|exceed the restated values for 2012 in sales and income from|operations.")),
    G(2013, "BF38", column_quote("BF38", "We continue to aim to|exceed the 2012 levels in sales and income from opera=|tions before special items.")),
    G(2013, "BF39", column_quote("BF39", "We continue to strive to improve sales and earnings in a volatile economic environment")),
    G(2013, "BF40", column_quote("BF40", "We continue to strive to improve sales and earnings in a volatile economic environment")),
]

DOC = ("BASF (Xetra: BAS) 2010-2013, appended by retro/generators/bas/gen_bas_2010.py from BASF's own reports (retro/README.md, 'BAS 2010-2013'). "
       "Method r2. The 2008-2009 facts are unchanged. Do not edit by hand.")
F = {"_doc_2008_2009": F.pop("_doc_2008_2009"), "_doc_2010_2013": DOC, **F}
# nothing before this range changed
B = json.loads(g["out"])
for k, v in B.items():
    if isinstance(v, list):
        assert F[k][:len(v)] == v, k
    elif k == "sources":
        assert {s: F[k][s] for s in v} == v, k
    else:
        assert F[k] == v, k
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in g["CHECKLIST"].values())
if CHECK:
    print("identical" if open(g["OUT"], encoding="utf-8").read() == out else "DIFFERS", n, "strings")
else:
    with open(g["OUT"], "w", encoding="utf-8") as fh:
        fh.write(out)
    with open(os.path.join(argv[1], "checklist_bas.json"), "w", encoding="utf-8") as fh:
        json.dump(g["CHECKLIST"], fh, ensure_ascii=False, indent=1)
    print(g["OUT"], len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", n, "strings")
    for p in NEW.values():
        print(p["quarter"], p["published"], p["sales_pct"], p["lc_pct"], p["og_pct"], p["ch_pct"], p["ebit_margin_bp"], p["pretax_margin_bp"], p["eps_q"])
    print("year-ago figures recast:", RECAST)
    print(json.dumps(F["one_off_tests_2010_2013"]))
