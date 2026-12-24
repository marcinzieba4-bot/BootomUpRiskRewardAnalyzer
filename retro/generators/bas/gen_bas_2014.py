#!/usr/bin/env python3
"""
Extend retro/facts/BAS.json (BASF; Xetra: BAS) with 2014-2017, from BASF's own reports and one BASF release.

    python3 -I retro/generators/bas/gen_bas_2014.py DIR [--check]
    python3 -I retro/generators/bas/gen_bas_2014.py --urls     # the URLs of the documents this file adds

DIR holds the PDFs of all three lists, converted by retro/tools/pdf2text.py, and the release of 2016-01-27 saved as
BASF_Release_p-16-111.htm (this file writes its text beside it). gen_bas_2010.py is run first, in memory (it runs gen_bas.py), and its
2008-2013 facts must be byte for byte the committed ones (BASE_SHA); this file only appends to them. Every figure comes from its own
labelled row, every quotation is asserted in its own document. Writes DIR/checklist_bas.json for all parts.
Later ranges append to this sheet (a gen_bas_2018.py), so keep it byte-stable.
"""
import contextlib
import hashlib
import html
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_SHA = "a56350ab5ab8d2d138da98123f7aac2e27ba2d7750287f69286581d685ea2994"      # sha256 of the sheet gen_bas_2010.py writes
RELEASE_URL = "https://www.basf.com/global/en/media/news-releases/2016/01/p-16-111"
O = lambda day: ("own", f"Published on {day}")
Q_ = lambda a, b: f"{a} and {b} sales, income, segments; the {a[3:]} outlook"
ADD = {     # id: (file, title, day, the words that date it in the report itself, supports)
    "BF41": ("2014/BASF_Report_2013.pdf", "BASF Report 2013", "2014-02-25", O("February 25, 2014"),
             "Q4 2013 and the full year 2013: sales, income, segments, earnings per share, special items; the ten-year summary 2004-2013, cash "
             "flow and taxes, the proposed dividend; the 2014 outlook; its words on cyclicality"),
    "BF42": ("2014/BASF_First_Quarter_Results_2014.pdf", "BASF Interim Report 1st Quarter 2014", "2014-05-02", O("May 2, 2014"), Q_("Q1 2014", "Q1 2013")),
    "BF43": ("2014/BASF_Second_Quarter_Results_2014.pdf", "BASF Interim Report 1st Half 2014", "2014-07-24", O("July 24, 2014"), Q_("Q2 2014", "Q2 2013")),
    "BF44": ("2014/BASF_Third_Quarter_Results_2014.pdf", "BASF Interim Report 3rd Quarter 2014", "2014-10-24", O("October 24, 2014"), Q_("Q3 2014", "Q3 2013")),
    "BF45": ("2015/BASF_Report_2014.pdf", "BASF Report 2014", "2015-02-27", O("February 27, 2015"),
             "Q4 2014 and the full year 2014: sales, income, segments, earnings per share, special items; the ten-year summary 2005-2014 with "
             "2013 restated, cash flow and taxes, the proposed dividend; the 2015 outlook; its words on cyclicality"),
    "BF46": ("2015/BASF_First_Quarter_Results_2015.pdf", "BASF Interim Report 1st Quarter 2015", "2015-04-30", O("April 30, 2015"), Q_("Q1 2015", "Q1 2014 (restated)")),
    "BF47": ("2015/BASF_Second_Quarter_Results_2015.pdf", "BASF Interim Report 1st Half 2015", "2015-07-24", O("July 24, 2015"), Q_("Q2 2015", "Q2 2014 (restated)")),
    "BF48": ("2015/BASF_Third_Quarter_Results_2015.pdf", "BASF Interim Report 3rd Quarter 2015", "2015-10-27", O("October 27, 2015"), Q_("Q3 2015", "Q3 2014 (restated)")),
    "BF49": ("BASF_Release_p-16-111.htm", "BASF release: Lower price forecasts for oil and gas lead to impairments in EBIT of BASF Group in 2015", "2016-01-27",
             ("own", "Ludwigshafen, Germany – January 27, 2016 – BASF herewith announces preliminary, non-audited figures for 2015."),
             "preliminary sales and income from operations for 2015; the impairments in the Oil & Gas segment"),
    "BF50": ("2016/BASF_Report_2015.pdf", "BASF Report 2015", "2016-02-26", O("February 26, 2016"),
             "Q4 2015 and the full year 2015: sales, income, segments, earnings per share, special items; the ten-year summary 2006-2015, cash "
             "flow and taxes, the proposed dividend; the 2016 outlook; its words on cyclicality"),
    "BF51": ("2016/BASF_First_Quarter_Results_2016.pdf", "BASF Interim Report 1st Quarter 2016", "2016-04-29", O("April 29, 2016"), Q_("Q1 2016", "Q1 2015")),
    "BF52": ("2016/BASF_Second_Quarter_Results_2016.pdf", "BASF Half-Year Financial Report 2016", "2016-07-27", O("July 27, 2016"), Q_("Q2 2016", "Q2 2015")),
    "BF53": ("2016/BASF_Quarterly-Statement_03_2016.pdf", "BASF Quarterly Statement 3rd Quarter 2016", "2016-10-27", O("October 27, 2016"), Q_("Q3 2016", "Q3 2015")),
    "BF54": ("2017/BASF_Report_2016.pdf", "BASF Report 2016", "2017-02-24", O("February 24, 2017"),
             "Q4 2016 and the full year 2016: sales, income, segments, earnings per share, special items; the ten-year summary 2007-2016, cash "
             "flow and taxes, the proposed dividend; the 2017 outlook; its words on cyclicality"),
    "BF55": ("2017/BASF_Quarterly-Statement_01_2017.pdf", "BASF Quarterly Statement 1st Quarter 2017", "2017-04-27", O("April 27, 2017"), Q_("Q1 2017", "Q1 2016")),
    "BF56": ("2017/BASF_Half-year-Financial-Report_2017.pdf", "BASF Half-Year Financial Report 2017", "2017-07-27", O("July 27, 2017"), Q_("Q2 2017", "Q2 2016")),
    "BF57": ("2017/BASF_Quarterly-Statement_03_2017.pdf", "BASF Quarterly Statement 3rd Quarter 2017", "2017-10-24", O("October 24, 2017"), Q_("Q3 2017", "Q3 2016")),
}
JCR = json.load(open(os.path.join(HERE, "documents.json"), encoding="utf-8"))
REP = "/basf/www/global/documents/en/investor-relations/calendar-and-publications/reports/"
url = lambda sid: RELEASE_URL if sid == "BF49" else f"https://www.basf.com/dam/{JCR[ADD[sid][0]]}{REP}{ADD[sid][0]}"
if "--urls" in sys.argv:
    print("\n".join(url(s) for s in ADD))
    sys.exit(0)
g = {"__name__": "gen_bas_2010", "__file__": os.path.join(HERE, "gen_bas_2010.py")}
code = compile(open(g["__file__"], encoding="utf-8").read(), g["__file__"], "exec")
CHECK, argv = "--check" in sys.argv, sys.argv
sys.argv = [g["__file__"], argv[1], "--check"]                       # the generator of 2010-2013, writing nothing
with contextlib.redirect_stdout(io.StringIO()):
    exec(code, g)
sys.argv = argv
assert hashlib.sha256(g["out"].encode()).hexdigest() == BASE_SHA, "the 2008-2013 facts differ from the committed ones"
F = json.loads(g["out"])
g0 = g["g"]                                                           # gen_bas.py's own names: the readers
row, quote, column_quote, text, pct, yy, next_day, num, CLOSES = (g0[k] for k in (
    "row", "quote", "column_quote", "text", "pct", "yy", "next_day", "num", "CLOSES"))
D, PUB = g["D"], g["PUB"]
# the release: the text of the saved page
rel = open(os.path.join(argv[1], ADD["BF49"][0]), encoding="utf-8").read()
rel = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", "", rel))))
with open(os.path.join(argv[1], ADD["BF49"][0][:-4] + ".txt"), "w", encoding="utf-8") as fh:
    fh.write(rel[rel.index("January 27, 2016"):rel.index("About BASF")] + "\n")
for sid, (p, title, day, ev, sup) in ADD.items():
    D[sid] = (p, title, day, ev, sup)
    quote(sid, ev[1])
    said = "as the release itself says" if sid == "BF49" else "as the report itself says"
    F["sources"][sid] = {"published": next_day(day), "release_time": f"published {day}, {said}; it counts from the next Xetra trading day",
                         "title": title, "url": url(sid), "supports": sup}
    PUB[sid] = F["sources"][sid]["published"]
quote("BF49", "This results in impairments of around €600 million in the Oil & Gas segment.")

# ══ the ten-year summaries of the four annual reports ══
YEAR = {"BF41": 2013, "BF45": 2014, "BF50": 2015, "BF54": 2016}


def ten(sid):
    y1 = YEAR[sid]
    ys = [str(y) for y in range(y1 - 9, y1 + 1)]
    r = {k: row(sid, lab, 10, tokens=10) for k, lab in (("sales", "Sales"), ("ebit", r"Income from operations \(EBIT\)"), ("ordinary", "Income before taxes"),
                                                        ("net", "Net income"))}
    line = next(l for l in text(sid).splitlines() if re.match(r"\s*Earnings per share", l) and len(re.findall(r"\d+\.\d\d", l)) == 10)
    quote(sid, line.strip())
    r["eps"] = [float(x) for x in re.findall(r"\d+\.\d\d", line)]
    line = next(l for l in text(sid).splitlines() if len(re.findall(r"(?<!\S)(?:1,)?\d{3}\.\d(?!\S)", l)) == 10 and l.rstrip().endswith("918.5"))
    quote(sid, line.strip())
    r["shares"] = [float(x.replace(",", "")) for x in re.findall(r"(?<!\S)(?:1,)?\d{3}\.\d(?!\S)", line)]
    assert all(len(v) == 10 for v in r.values()), (sid, {k: len(v) for k, v in r.items()})
    return {k: dict(zip(ys, v)) for k, v in r.items()}


T = {sid: ten(sid) for sid in YEAR}
last = F["history_vintages"][-1]                                # 2012 as restated in March 2013
for y in set(last["eps_normalized"]) & set(T["BF41"]["eps"]):
    assert T["BF41"]["eps"][y] == last["eps_normalized"][y] and round(T["BF41"]["sales"][y] / 1000, 3) == last["revenue_eur_b"][y], y
prev, RESTATED = T["BF41"], set()
for sid in ("BF45", "BF50", "BF54"):                            # every year agrees with the summary before it, 2013 aside
    for y in set(prev["eps"]) & set(T[sid]["eps"]):
        if any(prev[k][y] != T[sid][k][y] for k in ("sales", "net", "eps", "ebit", "ordinary", "shares")):
            RESTATED.add((sid, y))
    prev = T[sid]
assert RESTATED == {("BF45", "2013")} and T["BF41"]["sales"]["2013"] == T["BF45"]["sales"]["2013"], RESTATED
for sid, c in (("BF41", 77.49), ("BF45", 69.88), ("BF50", 70.72), ("BF54", 88.31)):     # Yahoo's last close is the report's year-end price
    quote(sid, f"{c}")
    assert abs(CLOSES[max(d for d in CLOSES if d[:4] == str(YEAR[sid]))] - c) < 0.006, (sid, c)

# ══ the one-off tests, each year on its own annual report ══
F["one_off_tests_2013_2016"] = {}
for sid, y in YEAR.items():
    fin = row(sid, "Special items reported in financial result", 2)[0] or 0.0
    if y == 2016:
        eb = row(sid, "Total special items in EBIT", 2)[0]
    else:                                                       # the adjusted earnings per share take the special items out: the sign turns
        eb = -row(sid, "Special items", 2, tokens=2)[0] - fin
    net, s = T[sid]["net"][str(y)], eb + fin
    assert (net / (net - s) > 0.5) if s < 0 else (net / (net - s) < 2), (y, "a one-off test is met")
    F["one_off_tests_2013_2016"][str(y)] = {"special_items_ebit_m": eb, "special_items_financial_m": fin, "net_income_m": net, "source": sid}
assert [round(v["special_items_ebit_m"] + v["special_items_financial_m"]) for v in F["one_off_tests_2013_2016"].values()] == [202, 466, -468, -34]

# ══ the quarterly prints ══
CALL = {"BF41": ("Q4 2013", "Q1 2014 print (May 2, 2014)", "May 2, 2014"), "BF42": ("Q1 2014", "Q2 2014 print (July 24, 2014)", "July 24, 2014"),
        "BF43": ("Q2 2014", "Q3 2014 print (October 24, 2014)", "Oct. 24, 2014"), "BF44": ("Q3 2014", "Q4 2014 print (February 27, 2015)", "Feb. 27, 2015"),
        "BF45": ("Q4 2014", "Q1 2015 print (April 30, 2015)", "April 30, 2015"), "BF46": ("Q1 2015", "Q2 2015 print (July 24, 2015)", "July 24, 2015"),
        "BF47": ("Q2 2015", "Q3 2015 print (October 27, 2015)", "October 27, 2015"), "BF48": ("Q3 2015", "Q4 2015 print (February 26, 2016)", "February 26, 2016"),
        "BF50": ("Q4 2015", "Q1 2016 print (April 29, 2016)", "April 29, 2016"), "BF51": ("Q1 2016", "Q2 2016 print (July 27, 2016)", "July 27, 2016"),
        "BF52": ("Q2 2016", "Q3 2016 print (October 27, 2016)", "October 27, 2016"), "BF53": ("Q3 2016", "Q4 2016 print (February 24, 2017)", "February 24, 2017"),
        "BF54": ("Q4 2016", "Q1 2017 print (April 27, 2017)", "April 27, 2017"), "BF55": ("Q1 2017", "Q2 2017 print (July 27, 2017)", "July 27, 2017"),
        "BF56": ("Q2 2017", "Q3 2017 print (October 24, 2017)", "October 24, 2017"), "BF57": ("Q3 2017", "Q4 2017 print (February 27, 2018)", "February 27, 2018")}
U = r"(?:\s+million €)?"
E_ = r"Income from operations \(EBIT\)" + U
P_ = r"Income before taxes and minority interests" + U
growth = lambda x: pct(*x) if x[1] > 0 else round((x[0] - x[1]) / abs(x[1]) * 100, 1)      # over a year-ago loss's absolute value (the CAT rule)


def factors(sid, total):
    """Volumes, prices, portfolio and currencies: the first table of the report whose sum is the quarter's own sales growth."""
    lines = text(sid).splitlines()
    for i in [i for i, l in enumerate(lines) if re.search(r"Factors influencing (?:BASF Group )?sales" if int(sid[2:]) <= 52 else
                                                               r"Factors influencing .*BASF Group", l)]:
        v = []
        for l in lines[i:i + 14]:
            m = re.match(rf"\s*{('Volumes', 'Prices', 'Portfolio', 'Currencies')[len(v)]}\s+(\(?\d+%?\)?|–|−)(?!\S)", l)
            if m:
                quote(sid, m.group(0).strip())
                t = m.group(1).replace("%", "")
                v.append(0.0 if t in "–−" else num(t))
                if len(v) == 4:
                    break
        if len(v) == 4 and abs(sum(v) - total) <= 1.6:
            return v
    raise AssertionError((sid, total, "no table of factors fits the sales growth"))


NEW = {}
for sid, (q, nxt, cal) in CALL.items():
    n, fy = int(q[1]), int(q[3:])
    quote(sid, cal)
    if n == 4:      # the annual report is the Q4 report: its tables by quarter (this year's, then the year before's)
        a, b = (rf"^\s*Sales and earnings by quarter (?:in )?{y}\d?(?:,\d)? " for y in (fy, fy - 1))
        two = lambda lab: [row(sid, lab, 4, x, tokens=5)[3] for x in (a, b)]
        sales, ebit, pre, net = two("Sales"), two(r"Income from operations \(EBIT\)"), two("Income before taxes and minority interests"), two("Net income")
        eps = [row(sid, r"Earnings per share\s+€", 4, x, tokens=5)[3] for x in (a, b)]
        seg = lambda n_, i: row(sid, n_, 8, r"^\s+1st quarter\s+2nd quarter\s+3rd quarter\s+4th quarter\s*$", tokens=8, nth=i)[6:8]
        ogs, chs, oge, che = seg("Oil & Gas", 0), seg("Chemicals", 0), seg("Oil & Gas", 2), seg("Chemicals", 2)
        shares, basis = 918.479, "the report prints no quarterly average: shares outstanding at year-end"
        assert T[sid]["shares"][str(fy)] == 918.5
        fx = vol = pri = port = None
    else:
        sales, ebit, pre, net = (row(sid, lab, 2, tokens=3) for lab in ("Sales(?: revenue)?" + U, E_, P_, "Net income" + U))
        eps = row(sid, r"Earnings per share(?:\s+€| \(€\))", 2, tokens=3)
        if int(sid[2:]) <= 52:      # the segment table: sales, EBITDA, EBIT before special items, EBIT
            o, c = row(sid, "Oil & Gas", 12, tokens=12), row(sid, "Chemicals", 12, tokens=12)
            ogs, chs, oge, che = o[:2], c[:2], o[9:11], c[9:11]
        else:                       # from Q3 2016 one table for each segment, the quarter first
            seg = lambda n_, lab: row(sid, lab, 2, rf"^\s*Segment data\s+{n_}(?:\s*\d(?:, ?\d)?)?\s+\(million €\)", tokens=3)
            ogs, chs = seg("Oil & Gas", "Sales to third parties"), seg("Chemicals", "Sales to third parties")
            oge, che = seg("Oil & Gas", r"Income from operations \(EBIT\)"), seg("Chemicals", r"Income from operations \(EBIT\)")
        shares = row(sid, r"(?:Weighted average number of (?:outstanding shares|shares outstanding)|.*outstanding shares)\s+(?:in thousands|thousands|1,000)",
                     2)[0] / 1000
        basis = "weighted average of the quarter"
        vol, pri, port, fx = factors(sid, pct(*sales))
    raw = {"sales_m": sales, "ebit_m": ebit, "pretax_m": pre, "net_m": net, "og_ebit_m": oge, "ch_ebit_m": che, "og_sales_m": ogs, "ch_sales_m": chs,
           "fx_points": fx, "volume_points": vol, "price_points": pri, "portfolio_points": port}
    assert abs(net[0] / eps[0] - shares) / shares < 0.02, (q, net[0] / eps[0], shares)
    rep = pct(*sales)
    m, m0, t, t0 = ebit[0] / sales[0] * 100, ebit[1] / sales[1] * 100, pre[0] / sales[0] * 100, pre[1] / sales[1] * 100
    note = (f"volumes {vol:+g}%, prices {pri:+g}%, acquisitions and divestitures {port:+g}%, currencies {fx:+g}%" if fx is not None else
            "volumes, prices and currencies stated for the year only")
    if oge[1] < 0:
        note += (f"; Oil & Gas EBIT €{oge[0]:,.0f}M against a loss of €{-oge[1]:,.0f}M a year before, its growth measured on the loss's absolute value")
    NEW[q] = {"quarter": q, "fy": fy, "q": n, "published": PUB[sid], "source": sid, "release": f"released {D[sid][2]}",
              "release_time": "released the trading day before: public by that day's Xetra close", "raw": raw, "sales_b": round(sales[0] / 1000, 3),
              "sales_pct": rep, "og_pct": growth(oge), "ch_pct": growth(che), "ebit_margin": round(m, 2), "ebit_margin_bp": round((m - m0) * 100, 1),
              "pretax_margin": round(t, 2), "pretax_margin_bp": round((t - t0) * 100, 1), "eps_q": eps[0], "eps_q_prior": eps[1],
              "shares_m": round(shares, 3), "shares_basis": basis, "lc_pct": round(rep - fx, 1) if fx is not None else rep,
              "lc_note": (f"sales {rep:+.1f}% as reported less {fx:+g} points of currencies" if fx is not None else
                          f"sales {rep:+.1f}% as reported: the report states the currency effect for the year only"),
              "factors_note": note, "next_print": nxt}
RECAST, allp = {}, {**{p["quarter"]: p for p in F["prints"]}, **NEW}
for q, p in NEW.items():      # a year-ago figure a later report recast: listed, never carried back
    o = allp[f"{q[:2]} {p['fy'] - 1}"]
    for k in ("sales_m", "ebit_m", "pretax_m", "net_m", "og_ebit_m", "ch_ebit_m"):
        if p["raw"][k][1] != o["raw"][k][0]:
            RECAST[f"{q} {k}"] = [o["raw"][k][0], p["raw"][k][1]]
assert [p["raw"]["og_ebit_m"][1] < 0 for p in NEW.values()].count(True) == 1 and NEW["Q4 2016"]["raw"]["og_ebit_m"] == [162.0, -437.0]
for sid, y in YEAR.items():   # the year is the sum of the quarters its own report prints
    a = rf"^\s*Sales and earnings by quarter (?:in )?{y}\d?(?:,\d)? "
    for k, lab in (("sales", "Sales"), ("ebit", r"Income from operations \(EBIT\)"), ("net", "Net income")):
        v = row(sid, lab, 5, a, tokens=5)
        assert abs(sum(v[:4]) - v[4]) <= 2 and v[4] == T[sid][k][str(y)], (sid, k, v)
F["prints"] += list(NEW.values())

# ══ the annual vintages ══
NAMES = ["Chemicals", "Performance Products", "Functional Materials & Solutions", "Agricultural Solutions", "Oil & Gas", "Other"]
CYC = {"BF41": "customers while reducing the cyclicality of our earnings.", "BF45": "while reducing the cyclicality of our earnings.",
       "BF50": "while reducing the cyclicality of our earnings.", "BF54": "and reduce the cyclicality of our earnings."}
DIV = {"BF41": 2.70, "BF45": 2.80, "BF50": 2.90, "BF54": 3.00}
ECOM = {"BF41": "Marketing is carried out partly via|e-commerce.", "BF45": "Marketing is partly|carried out via e-commerce.",
        "BF50": "Marketing is carried|out partly via e-commerce.", "BF54": "Marketing is carried|out partly via e-commerce."}
CLIMATE = {"BF45": "As a company in an energy-intensive industry, we are|committed to energy", "BF50": "For BASF as an energy-intensive company, opportunities",
           "BF54": "For BASF|an energy-intensive company, opportunities and risks arise"}


def absent(sid, *words):
    for w in words:
        assert not re.search(w, text(sid).replace("\u00ad", ""), re.I), (sid, w, "the report names it: read the passage")


def reads(sid, og_share):
    rep = D[sid][1]
    absent(sid, r"\bcloud", r"\bstreaming\b", r"cord.cutting", r"pay.?TV", r"decarboni", r"\bstranded\b", r"unburnable")
    r = {"CLOUD": f"read as out of scope: its registered scope names no chemicals business, and the {rep} nowhere contains the word cloud",
         "ECOMMERCE": f"read as out of scope: BASF sells to industry, and the {rep} names e-commerce only as a sales channel of its own "
                      f"('{column_quote(sid, ECOM[sid])}')"}
    if sid in ("BF45", "BF50", "BF54"):
        r["STREAMING"] = f"read as out of scope: the {rep} names no television or streaming business"
        column_quote(sid, CLIMATE[sid])
        r["ENERGY_TRANSITION"] = (f"read as touching one segment only, Oil & Gas ({og_share:.0f}% of FY{yy(YEAR[sid])} sales): the {rep} speaks of climate "
                                  "policy as a cost of BASF's own energy-intensive production and nowhere says that it strands oil and gas reserves, so the "
                                  "theme has no evidence here")
    return r


def vintage(sid):
    y = YEAR[sid]
    t, y_, y0, rep = T[sid], str(y), str(y - 1), D[sid][1]
    e, s, o_ = t["ebit"][y_], t["sales"][y_], t["ordinary"][y_]
    seg = [(n, row(sid, n + (r" ?\d?" if n == "Other" else ""), 6, tokens=6)[:2]) for n in NAMES]
    og, ch = (row(sid, n, 6, tokens=6, nth=1)[:2] for n in ("Oil & Gas", "Chemicals"))
    assert abs(sum(v[0] for _, v in seg) - s) <= 2 and abs(sum(v[1] for _, v in seg) - t["sales"][y0]) <= 2, (sid, seg, s)
    q4 = [row(sid, n, 8, r"^\s+1st quarter\s+2nd quarter\s+3rd quarter\s+4th quarter\s*$", tokens=8, nth=2) for n in ("Oil & Gas", "Chemicals")]
    assert abs(sum(q4[0][::2]) - og[0]) <= 2 and abs(sum(q4[1][::2]) - ch[0]) <= 2, (sid, og, ch, q4)
    gr = [[n, round(v[0] / 1000, 3), pct(*v)] for n, v in seg]
    gr = sorted(gr[:-1], key=lambda x: -x[1]) + gr[-1:]
    fcf = row(sid, "Cash provided by operating activities", 2, r"^\s*Cash provided by operating activities\s+[\d,]+\s+[\d,]+\s*$", tokens=2)[0]
    pay = row(sid, r"Payments (?:related to|made for|for) property, plant and equipment and intangible assets", 2)[0]
    cash = row(sid, "Cash and cash equivalents (?:as of|at the) end of (?:the )?year", 2)[0]
    tax = -row(sid, r"Income taxes\s+\[11\]", 2)[0]
    assert pay < 0 < tax
    dq = "propose a dividend of €2 .70 per share at the Annual" if y == 2013 else f"Proposed dividend of €{DIV[sid]:.2f} per share"
    quote(sid, dq)
    if y == 2013:
        quote(sid, "Proposed dividend of €2.70 per share; increase of 3.8%")
    norm = "earnings per share as BASF's ten-year summary prints them, under IFRS in every year; 2012 as restated for IFRS 10, IFRS 11 and IAS 19, the years before not"
    if y >= 2014:
        norm += (f"; 2013 as restated for the dissolved gas trading disposal group (€{t['eps']['2013']:.2f}, €{T['BF41']['eps']['2013']:.2f} as first reported)")
    return {"published": PUB[sid], "sources": [sid], "company": "BASF SE", "exchange": "Xetra", "listed_symbol": "BAS", "fy_label": f"FY{yy(y)}",
            "business_line": "chemicals, performance products, functional materials and solutions, crop protection, oil and gas",
            "eps_normalized": dict(t["eps"]), "eps_as_reported": t["eps"], "excluded_years": {},
            "revenue_eur_b": {k: round(v / 1000, 3) for k, v in t["sales"].items()},
            "revenue_label": "sales", "shares_m": t["shares"], "margin_signal_name": "Pre-tax margin change",
            "prev_fy_pretax_margin": round(o_ / s * 100, 2),
            "prev_fy_pretax_margin_note": f"FY{yy(y)} income before taxes and minority interests €{o_:,.0f}M / sales €{s:,.0f}M ({rep})",
            "prev_fy_ebit_margin": round(e / s * 100, 2), "prev_fy_sales_growth": pct(s, t["sales"][y0]), "prev_fy_og_pct": pct(*og),
            "prev_fy_ch_pct": pct(*ch), "tax_rate": round(tax / o_, 4), "tax_note": f"FY{yy(y)} income taxes €{tax:,.0f}M / €{o_:,.0f}M ({rep})",
            "fcf_label": f"FY{yy(y)}", "fcf_b": round((fcf + pay) / 1000, 2),
            "fcf_note": f"cash provided by operating activities €{fcf:,.0f}M less payments for property, plant and equipment and intangible assets €{-pay:,.0f}M",
            "cash_b": round(cash / 1000, 2), "dividend_annual": DIV[sid], "dividend_note": f"the FY{y} dividend proposed to the annual meeting ({rep})",
            "cash_return_text": f"918.5 million shares outstanding at the end of {y}, as a year before", "groups": gr,
            "groups_basis": f"FY{yy(y)} sales by segment ({rep})", "why": f"'{column_quote(sid, CYC[sid])}' ({rep})", "pe_window_start": None,
            "normalization": norm, "theme_reads": reads(sid, dict((n, v[0]) for n, v in seg)["Oil & Gas"] / s * 100)}


V = [vintage(s) for s in YEAR]
F["history_vintages"] += V
# the vintage in force on 2015-01-02 is the Report 2013's, the one of 2015-12-18 the Report 2014's
# the restated cash flow statement of 2014 (2015-04-30) leaves cash provided by operating activities as the Report 2014 prints it: no vintage

# ══ outlooks ══
G = lambda fy, sid, words, **k: {"fy": fy, "published": PUB[sid], "source": sid, "doc": D[sid][1] if sid != "BF49" else "BASF release of January 27, 2016",
                                 "words": column_quote(sid, words), **k}
F["guides"] += [
    G(2014, "BF41", "Sales likely to be slightly below 2013 levels, due to divestiture of gas trading and storage business|planned for middle of 2014"),
    G(2014, "BF42", "Sales expected to be slightly below 2013 levels, due to planned mid-year divestiture of gas trading and storage business"),
    G(2014, "BF43", "Sales expected to be slightly below 2013 levels on account of planned divestiture of gas trading and storage business in|"
                    "autumn 2014 as well as effects of currency exchange rates"),
    G(2014, "BF44", "Sales expected to be slightly below 2013 levels due to divestiture of gas trading and storage business planned for 2014,|"
                    "as well as to currency effects"),
    G(2015, "BF45", "BASF Group sales are expected to increase slightly in 2015,"),
    G(2015, "BF46", "Slight sales increase expected, EBIT before special|items likely to match level of 2014"),
    G(2015, "BF47", "Slight sales increase expected, EBIT before special items|likely to match level of 2014"),
    G(2015, "BF48", "Slight decrease now expected in sales and EBIT before|special items in 2015"),
    G(2015, "BF49", "The reason for the impairments in the Oil & Gas segment is the strong decline in oil and gas prices in the past months.",
      sales_b=70.4, sales_growth=pct(70400.0, T["BF45"]["sales"]["2014"]), sales_word="preliminary",
      sales_quote=column_quote("BF49", "Sales decline by 5% to €70.4 billion")),
    G(2016, "BF50", "BASF Group sales will decrease considerably in 2016."),
    G(2016, "BF51", "Outlook 2016: considerable sales decline expected; EBIT before|special items forecast to be slightly below prior-year level"),
    G(2016, "BF52", "Outlook 2016 for BASF Group confirmed"),
    G(2016, "BF53", "Sales will decrease considerably in 2016."),
    G(2017, "BF54", "We expect BASF Group sales to grow considerably in the|2017 business year."),
    G(2017, "BF55", "Considerable (i.e., at least 6%) sales increase"),      # a floor, not a figure (the 2010 reading of 'more than')
    G(2017, "BF56", "Outlook for 2017 raised: EBIT before special items expected to|considerably exceed previous year"),
    G(2017, "BF57", "Outlook for 2017: BASF continues to expect considerable|growth in sales, EBIT before special items and EBIT"),
]
quote("BF41", "For sales, “slight” represents a change of 1-5%, while “considerable” applies for changes of 6% and higher.")

DOC = ("BASF (Xetra: BAS) 2014-2017, appended by retro/generators/bas/gen_bas_2014.py from BASF's own reports and its release of 2016-01-27 "
       "(retro/README.md, 'BAS 2014-2017'). Method r2. The 2008-2013 facts are unchanged. Do not edit by hand.")
F = {"_doc_2008_2009": F.pop("_doc_2008_2009"), "_doc_2010_2013": F.pop("_doc_2010_2013"), "_doc_2014_2017": DOC, **F}
B = json.loads(g["out"])      # nothing before this range changed
for k, v in B.items():
    if isinstance(v, list):
        assert F[k][:len(v)] == v, k
    elif k == "sources":
        assert {s: F[k][s] for s in v} == v, k
    else:
        assert F[k] == v, k
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in g0["CHECKLIST"].values())
if CHECK:
    print("identical" if open(g0["OUT"], encoding="utf-8").read() == out else "DIFFERS", n, "strings")
else:
    with open(g0["OUT"], "w", encoding="utf-8") as fh:
        fh.write(out)
    with open(os.path.join(argv[1], "checklist_bas.json"), "w", encoding="utf-8") as fh:
        json.dump(g0["CHECKLIST"], fh, ensure_ascii=False, indent=1)
    print(g0["OUT"], len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", n, "strings")
    for p in NEW.values():
        print(p["quarter"], p["published"], p["sales_pct"], p["lc_pct"], p["og_pct"], p["ch_pct"], p["ebit_margin_bp"], p["pretax_margin_bp"], p["eps_q"], p["factors_note"][:75])
    print("year-ago figures recast:", RECAST)
    print(json.dumps(F["one_off_tests_2013_2016"]))
    for v in V:
        print(v["fy_label"], v["published"], v["fcf_b"], v["cash_b"], v["tax_rate"], v["prev_fy_og_pct"], v["prev_fy_ch_pct"], v["groups"], v["why"])
