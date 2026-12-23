#!/usr/bin/env python3
"""
Extend retro/facts/BAS.json (BASF; Xetra: BAS) with 2018-2021, from BASF's own reports and nine BASF releases.

    python3 -I retro/generators/bas/gen_bas_2018.py DIR [--check]
    python3 -I retro/generators/bas/gen_bas_2018.py --urls     # the URLs of the documents this file adds

DIR holds the PDFs of all four lists, converted by retro/tools/pdf2text.py, and the releases saved as BASF_Release_<id>.htm (this file
writes the text of its nine beside them). gen_bas_2014.py is run first, in memory (it runs the two before it), and its 2008-2017 facts must
be byte for byte the committed ones (BASE_SHA); this file only appends to them. Every figure comes from its own labelled row, every
quotation is asserted in its own document. Writes DIR/checklist_bas.json for all parts. Later ranges append to this sheet
(a gen_bas_2022.py), so keep it byte-stable.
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
BASE_SHA = "8dcf6c9c615cea615850394f2a60dba08a9dcab4876d3f817c6493abf52181de"      # sha256 of the sheet gen_bas_2014.py writes
O = lambda day: ("own", f"Published on {day}")
Q_ = lambda a, b: f"{a} and {b} sales, income, segments; the {a[3:]} outlook"
AR = lambda y, more="": (f"Q4 {y} and the full year {y}: sales, income, segments, earnings per share, special items; the ten-year summary {y - 9}-{y}, cash "
                         f"flow and taxes, the proposed dividend; the {y + 1} outlook{more}")
NEWS = "https://www.basf.com/global/en/media/news-releases/"
ADD = {     # id: (file, title, day, the words that date it in the document itself, supports)
    "BF58": ("BASF_Release_p-18-108.htm", "BASF release: Earnings increase considerably in the 2017 business year and exceed analyst estimates significantly",
             "2018-01-18", ("own", "Ludwigshafen – January 18, 2018 – BASF herewith announces preliminary, non-audited figures for the 2017 business year."),
             "preliminary sales, income from operations and net income for 2017"),
    "BF59": ("2018/BASF_Report_2017.pdf", "BASF Report 2017", "2018-02-27", O("February 27, 2018"), AR(2017, "; its words on cyclicality")),
    "BF60": ("2018/BASF_Quarterly-Statement_01_2018.pdf", "BASF Quarterly Statement 1st Quarter 2018", "2018-05-04", O("May 4, 2018"), Q_("Q1 2018", "Q1 2017")),
    "BF61": ("2018/BASF_Half-year-Financial-Report_2018.pdf", "BASF Half-Year Financial Report 2018", "2018-07-27", O("July 27, 2018"), Q_("Q2 2018", "Q2 2017")),
    "BF62": ("BASF_Release_p-18-325.htm", "BASF release: BASF and LetterOne sign agreement to merge Wintershall and DEA", "2018-09-27",
             ("own", "Ludwigshafen, Germany – September 27, 2018 – BASF and LetterOne signed a definitive transaction agreement"),
             "the oil and gas business leaves sales and EBIT; the 2018 outlook on that basis"),
    "BF63": ("2018/BASF_Quarterly-Statement_03_2018.pdf", "BASF Quarterly Statement 3rd Quarter 2018", "2018-10-26", O("October 26, 2018"),
             "Q3 2018 and Q3 2017 sales, income, segments without the oil and gas business; the full year 2017 restated on that basis; the 2018 outlook"),
    "BF64": ("BASF_Release_p-18-399.htm", "BASF release: Adjustment of outlook for the fiscal year 2018", "2018-12-07",
             ("own", "Ludwigshafen – December 7, 2018 – Based on the earnings data for November 2018"), "the lowered 2018 outlook"),
    "BF65": ("2019/BASF_Report_2018.pdf", "BASF Report 2018", "2019-02-26", O("February 26, 2019"), AR(2018)),
    "BF66": ("2019/Restated-Figures-2018-and-2017.pdf", "BASF Restated Figures 2018 and 2017", "2019-03-26", O("March 26, 2019"),
             "2018 and 2017 sales and income from operations in the segments used from January 1, 2019"),
    "BF67": ("2019/BASF_Quarterly-Statement_01_2019.pdf", "BASF Quarterly Statement 1st Quarter 2019", "2019-05-03", O("May 3, 2019"), Q_("Q1 2019", "Q1 2018")),
    "BF68": ("BASF_Release_p-19-268.htm", "BASF release: EBIT before special items in Q2 2019 considerably below expectations; outlook for full year 2019 lowered",
             "2019-07-08", ("own", "Ludwigshafen – July 8, 2019 – Significantly weaker-than-expected industrial production"),
             "preliminary Q2 2019 sales and income from operations; the lowered 2019 outlook"),
    "BF69": ("2019/BASF_Half-year-Financial-Report_2019.pdf", "BASF Half-Year Financial Report 2019", "2019-07-25", O("July 25, 2019"), Q_("Q2 2019", "Q2 2018")),
    "BF70": ("2019/BASF_Quarterly-Statement_03_2019.pdf", "BASF Quarterly Statement 3rd Quarter 2019", "2019-10-24", O("October 24, 2019"), Q_("Q3 2019", "Q3 2018")),
    "BF71": ("2020/BASF_Report_2019.pdf", "BASF Report 2019", "2020-02-28", O("February 28, 2020"),
             AR(2019, "; 2018 restated without the construction chemicals business")),
    "BF72": ("BASF_Release_p-20-188.htm", "BASF release: BASF Group withdraws outlook for 2020 business year", "2020-04-29",
             ("own", "Ludwigshafen – April 29, 2020 – The sales and earnings forecast for the 2020 business year provided by BASF on February 28, 2020, will "
                     "not be able to be met."), "the withdrawal of the 2020 outlook"),
    "BF73": ("2020/BASF_Quarterly-Statement_01_2020.pdf", "BASF Quarterly Statement 1st Quarter 2020", "2020-04-30", O("April 30, 2020"), Q_("Q1 2020", "Q1 2019")),
    "BF74": ("BASF_Release_p-20-241.htm", "BASF release: operating result in the second quarter of 2020 above market expectations; net income below market "
             "expectations due to impairment of shareholding in Wintershall Dea", "2020-07-10",
             ("own", "Ludwigshafen – July 10, 2020 –BASF has released preliminary figures on business development in the second quarter of 2020."),
             "preliminary Q2 2020 sales, income from operations and net income"),
    "BF75": ("2020/BASF_Half-year-Financial-Report_2020.pdf", "BASF Half-Year Financial Report 2020", "2020-07-29", O("July 29, 2020"), Q_("Q2 2020", "Q2 2019")),
    "BF76": ("BASF_Release_p-20-328.htm", "BASF release: preliminary figures for third quarter of 2020 and outlook for full year 2020", "2020-10-09",
             ("own", "Ludwigshafen – October 9, 2020 – BASF has released preliminary figures for the third quarter of 2020."),
             "preliminary Q3 2020 sales and income from operations; the 2020 outlook"),
    "BF77": ("2020/BASF_Quarterly-Statement_03_2020.pdf", "BASF Quarterly Statement 3rd Quarter 2020", "2020-10-28", O("October 28, 2020"), Q_("Q3 2020", "Q3 2019")),
    "BF78": ("BASF_Release_p-21-111.htm", "BASF release: preliminary figures for fourth quarter of 2020 and full year 2020", "2021-01-20",
             ("own", "Ludwigshafen – January 20, 2021 – BASF has released preliminary figures for the fourth quarter of 2020 and the full year 2020."),
             "preliminary sales and income from operations for 2020"),
    "BF79": ("2021/BASF_Report_2020.pdf", "BASF Report 2020", "2021-02-26", O("February 26, 2021"), AR(2020)),
    "BF80": ("2021/BASF_Quarterly-Statement_01_2021.pdf", "BASF Quarterly Statement 1st Quarter 2021", "2021-04-29", O("April 29, 2021"), Q_("Q1 2021", "Q1 2020")),
    "BF81": ("BASF_Release_p-21-260.htm", "BASF release: preliminary figures for the second quarter of 2021 and increased forecast for full year 2021", "2021-07-09",
             ("own", "Ludwigshafen – July 9, 2021 – BASF Group has released preliminary figures for the second quarter of 2021."),
             "preliminary Q2 2021 sales and income from operations; the raised 2021 outlook"),
    "BF82": ("2021/BASF_Half-Year-Financial-Report_2021.pdf", "BASF Half-Year Financial Report 2021", "2021-07-28", O("July 28, 2021"), Q_("Q2 2021", "Q2 2020")),
    "BF83": ("2021/BASF_Quarterly-Statement_03_2021.pdf", "BASF Quarterly Statement 3rd Quarter 2021", "2021-10-27", O("October 27, 2021"), Q_("Q3 2021", "Q3 2020")),
}
JCR = json.load(open(os.path.join(HERE, "documents.json"), encoding="utf-8"))
REP = "/basf/www/global/documents/en/investor-relations/calendar-and-publications/reports/"
is_rel = lambda sid: ADD[sid][0].startswith("BASF_Release")
url = lambda sid: (f"{NEWS}{ADD[sid][2][:4]}/{ADD[sid][2][5:7]}/{ADD[sid][0][13:-4]}" if is_rel(sid) else f"https://www.basf.com/dam/{JCR[ADD[sid][0]]}{REP}{ADD[sid][0]}")
if "--urls" in sys.argv:
    print("\n".join(url(s) for s in ADD))
    sys.exit(0)
g = {"__name__": "gen_bas_2014", "__file__": os.path.join(HERE, "gen_bas_2014.py")}
code = compile(open(g["__file__"], encoding="utf-8").read(), g["__file__"], "exec")
CHECK, argv = "--check" in sys.argv, sys.argv
sys.argv = [g["__file__"], argv[1], "--check"]                       # the generator of 2014-2017, writing nothing
with contextlib.redirect_stdout(io.StringIO()):
    exec(code, g)
sys.argv = argv
assert hashlib.sha256(g["out"].encode()).hexdigest() == BASE_SHA, "the 2008-2017 facts differ from the committed ones"
F = json.loads(g["out"])
g0 = g["g0"]                                                          # gen_bas.py's own names: the readers
quote, column_quote, text, pct, yy, next_day, CLOSES = (g0[k] for k in ("quote", "column_quote", "text", "pct", "yy", "next_day", "CLOSES"))
D, PUB, growth, T16 = g["D"], g["PUB"], g["growth"], g["T"]["BF54"]
for sid in filter(is_rel, ADD):                                       # the text of each saved release page
    t = open(os.path.join(argv[1], ADD[sid][0]), encoding="utf-8").read()
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", "", t))))
    i = t.index(ADD[sid][3][1])
    with open(os.path.join(argv[1], ADD[sid][0][:-4] + ".txt"), "w", encoding="utf-8") as fh:
        fh.write(t[t.rindex("Media ", 0, i):t.index("About BASF", i)] + "\n")
for sid, (p, title, day, ev, sup) in ADD.items():
    D[sid] = (p, title, day, ev, sup)
    quote(sid, ev[1])
    said = "as the release itself says" if is_rel(sid) else "as the report itself says"
    F["sources"][sid] = {"published": next_day(day), "release_time": f"published {day}, {said}; it counts from the next Xetra trading day",
                         "title": title, "url": url(sid), "supports": sup}
    PUB[sid] = F["sources"][sid]["published"]

# ══ the reader: these reports set two or three tables side by side, so a label may stand in mid-line ══
TOK = re.compile(r"\s+(\([\d.,]+%?\)|[–−-]?\d[\d.,]*%?|[–−-]|\.)(?=\s|$)")


def val(t):
    if t in ("–", "−", "-", "."):
        return None
    v = float(re.sub(r"[()%–−,-]", "", t))
    return -v if t[0] in "(–−-" else v


def find(sid, label, n, after=None, nth=0):
    """The first n numbers right of the nth place where label (a regex; a footnote mark and a unit may follow it) starts a column and is followed
    by at least n numbers in a row, from the first line that matches `after`."""
    lines = text(sid).splitlines()
    i0 = next(i for i, l in enumerate(lines) if re.search(after, l)) if after else 0
    hits = 0
    for l0 in lines[i0:]:
        l = re.sub(r"[\x00-\x08\x0b-\x1f\xa0]", " ", l0.replace("\u00ad", ""))      # stray control characters of the conversion
        for m in re.finditer(rf"(?:^\s*|\s{{2,}}){label}(?:[1-9a-e](?:, ?[1-9a-e])*)?(?:\s+(?:[Mm]illion €|€|in thousands|\[\d+\]))?(?=\s{{2,}})", l):
            v, pos = [], m.end()
            while (t := TOK.match(l, pos)):
                v.append(val(t.group(1)))
                pos = t.end(1)
            if len(v) >= n:
                if hits == nth:
                    quote(sid, l0.strip())
                    return v[:n]
                hits += 1
    raise AssertionError((sid, label, n, after, "row not found"))


EBIT, PRE = r"Income from operations \(EBIT\)", r"Income before (?:income taxes|taxes and minority interests)"
CONT = r"Earnings per share from continuing operations(?: \(€\))?"

# ══ the ten-year summaries of the four annual reports ══
YEAR = {"BF59": 2017, "BF65": 2018, "BF71": 2019, "BF79": 2020}


def ten(sid):
    y1 = YEAR[sid]
    ys = [str(y) for y in range(y1 - 9, y1 + 1)]
    r = {}
    for k, lab, rx in (("sales", "Sales", r"\d{2},\d{3}"), ("net", r"Net income(?! of)", r"[–−(]?\d{1,2},\d{3}"), ("eps", "Earnings per share", r"[–−(]?\d+\.\d\d"),
                       ("shares", r"(?:Number of shares )?as of December 31", r"\d{3}\.\d")):
        cand = [l for l in text(sid).splitlines() if re.match(rf"\s*{lab}(?:3|3,6)?\s", l.replace("\u00ad", "")) and len(re.findall(rf"(?<!\S){rx}(?=[1-9a-e]?\)?(?:\s|$))", l)) == 10]
        rows = [[val(x) for x in re.findall(rf"(?<!\S){rx}(?=[1-9a-e]?\)?(?:\s|$))", l)] for l in cand]
        assert rows and all(x == rows[0] for x in rows), (sid, k, rows)
        quote(sid, cand[0].strip())
        r[k] = dict(zip(ys, rows[0]))
    return r


T = {sid: ten(sid) for sid in YEAR}
prev, RESTATED = T16, set()
for sid in YEAR:                                                # every year agrees with the summary before it, but for the sales restated
    for y in set(prev["eps"]) & set(T[sid]["eps"]):
        RESTATED |= {(sid, y, k) for k in ("sales", "net", "eps", "shares") if prev[k][y] != T[sid][k][y]}
    prev = T[sid]
assert RESTATED == {("BF65", "2017", "sales"), ("BF71", "2018", "sales")}, RESTATED
for sid, c in (("BF59", 91.74), ("BF65", 60.40), ("BF71", 67.35), ("BF79", 64.72)):     # Yahoo's last close is the report's year-end price
    quote(sid, f"€{c:.2f}")
    assert abs(CLOSES[max(d for d in CLOSES if d[:4] == str(YEAR[sid]))] - c) < 0.006, (sid, c)

# ══ earnings per share from continuing operations: the rule where a report prints the line (the LOW and UNP rule) ══
line = next(l for l in text("BF63").splitlines() if re.match(r"\s*continuing operations\s+1\.71\s", l))
quote("BF63", line.strip())
quote("BF63", "Earnings per share from")
assert re.findall(r"\d\.\d\d", line) == ["1.71", "1.49", "1.30", "1.34", "5.84"]
C = {"BF65": find("BF65", CONT, 2), "BF71": find("BF71", CONT, 2), "BF79": find("BF79", CONT, 2)}
assert C == {"BF65": [4.29, 5.84], "BF71": [2.72, 4.26], "BF79": [-1.58, 2.72]}, C
DISC = find("BF71", r"Earnings per share from discontinued operations(?: \(€\))?", 2)
assert abs(C["BF71"][0] + DISC[0] - T["BF71"]["eps"]["2019"]) < 0.011

# ══ the one-off tests, each year on its own annual report ══
quote("BF71", "€5,684 million is included in income after taxes from discontinued")
NETC = {2017: T["BF59"]["net"]["2017"], 2018: find("BF71", r"Net income from continuing operations", 2)[1], 2019: find("BF71", r"Net income from continuing operations", 2)[0],
        2020: find("BF79", r"Net income and noncontrolling interests from continuing operations", 2)[0]}
SPEC = {2017: find("BF59", "Total special items in EBIT", 2)[0], 2018: find("BF65", "Total special items in EBIT", 2)[0],
        2019: find("BF71", "Total special items in EBIT", 2)[0], 2020: find("BF79", "Total special items in EBIT", 2)[0]}
quote("BF79", "Includes special items in net income from shareholdings of €855 million for 2020 and €42 million for 2019")
OUT_ = {2017: 0.0, 2018: 0.0, 2019: 0.0, 2020: -855.0}
F["one_off_tests_2017_2020"] = {}
for sid, y in YEAR.items():
    net, s = NETC[y], SPEC[y] + OUT_[y]
    F["one_off_tests_2017_2020"][str(y)] = {"special_items_ebit_m": SPEC[y], "special_items_shareholdings_m": OUT_[y], "net_income_continuing_m": net, "source": sid}
    if y < 2020:
        assert (net / (net - s) > 0.5) if s < 0 else (net / (net - s) < 2), (y, "a one-off test is met")
assert list(SPEC.values()) == [194, -320, -484, -3751] and NETC == {2017: 6078, 2018: 3916, 2019: 2500, 2020: -1454}, (SPEC, NETC)
assert T["BF71"]["net"]["2019"] > 2 * (T["BF71"]["net"]["2019"] - 5684)      # with the book gain 2019 would fail the mirror test: total EPS is no base
F["one_off_tests_2017_2020"]["2019_total"] = {"net_income_m": T["BF71"]["net"]["2019"], "book_gain_m": 5684.0, "eps": T["BF71"]["eps"]["2019"], "source": "BF71"}

# ══ the quarterly prints ══
CALL = {"BF59": ("Q4 2017", "Q1 2018 print (May 4, 2018)", "May 4, 2018"), "BF60": ("Q1 2018", "Q2 2018 print (July 27, 2018)", "July 27, 2018"),
        "BF61": ("Q2 2018", "Q3 2018 print (October 26, 2018)", "October 26, 2018"), "BF63": ("Q3 2018", "Q4 2018 print (February 26, 2019)", "February 26, 2019"),
        "BF65": ("Q4 2018", "Q1 2019 print (May 3, 2019)", "May 3, 2019"), "BF67": ("Q1 2019", "Q2 2019 print (July 25, 2019)", "July 25, 2019"),
        "BF69": ("Q2 2019", "Q3 2019 print (October 24, 2019)", "October 24, 2019"), "BF70": ("Q3 2019", "Q4 2019 print (February 28, 2020)", "February 28, 2020"),
        "BF71": ("Q4 2019", "Q1 2020 print (April 30, 2020)", "April 30, 2020"), "BF73": ("Q1 2020", "Q2 2020 print (July 29, 2020)", "July 29, 2020"),
        "BF75": ("Q2 2020", "Q3 2020 print (October 28, 2020)", "October 28, 2020"), "BF77": ("Q3 2020", "Q4 2020 print (February 26, 2021)", "February 26, 2021"),
        "BF79": ("Q4 2020", "Q1 2021 print (April 29, 2021)", "April 29, 2021"), "BF80": ("Q1 2021", "Q2 2021 print (July 28, 2021)", "July 28, 2021"),
        "BF82": ("Q2 2021", "Q3 2021 print (October 27, 2021)", "October 27, 2021"), "BF83": ("Q3 2021", "Q4 2021 print (February 25, 2022)", "February 25, 2022")}
QH = r"(?:1st quarter\s+2nd quarter\s+3rd quarter\s+4th quarter|Q1\s+Q2\s+Q3\s+Q4)\s*(?:$|[A-Z][a-z]+ [A-Z&])"      # the segments' quarterly tables


def factors(sid, q, total):
    """Volumes, prices, portfolio and currencies of the group's own table for the quarter; their sum fits the sales growth."""
    lab = f"{q}" if int(sid[2:]) >= 67 else {"1": "1st", "2": "2nd", "3": "3rd"}[q[1]] + f" quarter {q[3:]}"
    head = rf"Factors influencing BASF Group sales(?: in|,) {lab}"
    v = [find(sid, k, 1, head)[0] or 0.0 for k in ("Volumes", "Prices", "Portfolio", "Currencies")]
    assert abs(sum(v) - total) <= 1.6, (sid, v, total)
    return v


NEW = {}
for sid, (q, nxt, cal) in CALL.items():
    n, fy = int(q[1]), int(q[3:])
    quote(sid, cal)
    og = fy < 2018 or (fy == 2018 and n < 3)      # from the Q3 2018 statement no report prints the segment
    if n == 4:      # the annual report is the Q4 report: its tables by quarter (this year's, then the year before's)
        a, b = (rf"Sales and earnings by quarter in {y}" for y in (fy, fy - 1))
        two = lambda lab: [find(sid, lab, 5, x)[3] for x in (a, b)]
        sales, ebit, pre, net, eps = two("Sales"), two(EBIT), two(PRE), two("Net income"), two("Earnings per share")
        seg = lambda n_, i: find(sid, n_, 8, QH, nth=i)[6:8]
        oge, che = seg("Oil & Gas", 2) if og else None, seg("Chemicals", 2)
        shares, basis = 918.479, "the report prints no quarterly average: shares outstanding at year-end"
        assert T[sid]["shares"][str(fy)] == 918.5
        fx = vol = pri = port = None
    else:
        sales, ebit, pre, net, eps = (find(sid, lab, 2) for lab in ("Sales", EBIT, PRE, "Net income", "(?:Earnings|Basic earnings) per share"))
        if int(sid[2:]) < 67:
            tab = lambda n_: rf"^\s*Segment data\s+{n_}(?:\s*\d(?:, ?\d)?)?\s+\(million €\)"
            oge, che = find(sid, EBIT, 2, tab("Oil & Gas")) if og else None, find(sid, EBIT, 2, tab("Chemicals"))
        else:                       # from 2019 the segment's table stands beside its table of sales factors
            oge, che = None, find(sid, EBIT, 2, rf"Factors influencing sales in {q} – Chemicals")
        shares = (find(sid, r"(?:Weighted average number of outstanding shares|outstanding shares)(?: \(in thousands\))?", 2)[0]) / 1000
        basis = "weighted average of the quarter"
        vol, pri, port, fx = factors(sid, q, pct(*sales))
    raw = {"sales_m": sales, "ebit_m": ebit, "pretax_m": pre, "net_m": net, "og_ebit_m": oge, "ch_ebit_m": che,
           "fx_points": fx, "volume_points": vol, "price_points": pri, "portfolio_points": port}
    assert abs(net[0] / shares - eps[0]) < 0.0151, (q, net, eps, shares)
    rep = pct(*sales)
    m, m0, t, t0 = ebit[0] / sales[0] * 100, ebit[1] / sales[1] * 100, pre[0] / sales[0] * 100, pre[1] / sales[1] * 100
    note = (f"volumes {vol:+g}%, prices {pri:+g}%, acquisitions and divestitures {port:+g}%, currencies {fx:+g}%" if fx is not None else
            "volumes, prices and currencies stated for the year only")
    if che[1] < 0:
        note += (f"; Chemicals EBIT €{che[0]:,.0f}M against a loss of €{-che[1]:,.0f}M a year before, its growth measured on the loss's absolute value")
    if not og:
        note += "; the report prints no Oil & Gas segment; earnings per share include discontinued operations"
    NEW[q] = {"quarter": q, "fy": fy, "q": n, "published": PUB[sid], "source": sid, "release": f"released {D[sid][2]}",
              "release_time": "released the trading day before: public by that day's Xetra close", "raw": raw, "sales_b": round(sales[0] / 1000, 3),
              "sales_pct": rep, "og_pct": growth(oge) if og else None, "ch_pct": growth(che), "ebit_margin": round(m, 2), "ebit_margin_bp": round((m - m0) * 100, 1),
              "pretax_margin": round(t, 2), "pretax_margin_bp": round((t - t0) * 100, 1), "eps_q": eps[0], "eps_q_prior": eps[1],
              "shares_m": round(shares, 3), "shares_basis": basis, "lc_pct": round(rep - fx, 1) if fx is not None else rep,
              "lc_note": (f"sales {rep:+.1f}% as reported less {fx:+g} points of currencies" if fx is not None else
                          f"sales {rep:+.1f}% as reported: the report states the currency effect for the year only"),
              "factors_note": note, "next_print": nxt}
RECAST, allp = {}, {**{p["quarter"]: p for p in F["prints"]}, **NEW}
for q, p in NEW.items():      # a year-ago figure a later report recast: listed, never carried back
    o = allp[f"{q[:2]} {p['fy'] - 1}"]
    for k in ("sales_m", "ebit_m", "pretax_m", "net_m", "ch_ebit_m"):
        if p["raw"][k][1] != o["raw"][k][0]:
            RECAST[f"{q} {k}"] = [o["raw"][k][0], p["raw"][k][1]]
assert [q for q, p in NEW.items() if p["raw"]["ch_ebit_m"][1] < 0] == ["Q2 2020", "Q2 2021", "Q3 2021"]
for sid, y in YEAR.items():   # the year is the sum of the quarters its own report prints
    for k, lab in (("sales", "Sales"), ("net", "Net income")):
        v = find(sid, lab, 5, rf"Sales and earnings by quarter in {y}")
        assert abs(sum(v[:4]) - v[4]) <= 2 and v[4] == T[sid][k][str(y)], (sid, k, v)
F["prints"] += list(NEW.values())

# ══ the annual vintages ══
OLD = ["Chemicals", "Performance Products", "Functional Materials & Solutions", "Agricultural Solutions"]
SIX = ["Chemicals", "Materials", "Industrial Solutions", "Surface Technologies", "Nutrition & Care", "Agricultural Solutions"]
CYC = column_quote("BF59", "reduce the cyclicality of our earnings.")
DEMAND = {"BF65": "The development of our sales markets is one of the strongest sources|of opportunities and risks.",
          "BF71": "The development of our sales markets is one of the strongest|sources of opportunities and risks.",
          "BF79": "The development of our sales markets is one of the strongest|sources of opportunities and risks."}
absent = g["absent"]


def reads(sid, og_share=None):
    """The themes on the words of the annual report in force (sid)."""
    rep = D[sid][1]
    absent(sid, r"\bcloud", r"\bstreaming\b", r"cord.cutting", r"pay.?TV", r"decarboni", r"\bstranded\b", r"unburnable", r"e.commerce", r"online.retail")
    r = {"CLOUD": f"read as out of scope: its registered scope names no chemicals business, and the {rep} nowhere contains the word cloud",
         "ECOMMERCE": f"read as out of scope: BASF sells to industry, and the {rep} nowhere contains the word e-commerce",
         "STREAMING": f"read as out of scope: the {rep} names no television or streaming business"}
    never = "nowhere says that it strands oil and gas reserves, so the theme has no evidence here"
    if sid == "BF59":
        column_quote(sid, "energy-intensive")
        r["ENERGY_TRANSITION"] = (f"read as touching one segment only, Oil & Gas ({og_share:.0f}% of FY17 sales): the {rep} speaks of climate policy as a cost of "
                                  f"BASF's own energy-intensive production and {never}")
    elif sid == "BF65":
        column_quote(sid, "As an energy-intensive company, we are committed to")
        r["ENERGY_TRANSITION"] = (f"read as touching only the oil and gas business, a discontinued operation outside sales and EBIT: the {rep} speaks of climate "
                                  f"policy as a cost of BASF's own energy-intensive production and {never}")
        r["EV"] = (f"read as without evidence: the scope reaches one business, automotive catalysts, and the {rep} names electromobility as a growth field "
                   f"for battery materials ('{column_quote(sid, 'fields such as battery materials play a particularly important role')}') and nowhere as a threat to them")
    else:
        column_quote(sid, "As an energy-intensive company, we are committed to")
        r["ENERGY_TRANSITION"] = (f"read as touching only the shareholding in Wintershall Dea, outside sales: the {rep} speaks of climate policy as a cost of BASF's own "
                                  f"energy-intensive production and {never}")
        if sid == "BF71":
            column_quote(sid, "weakness was due to the shift to electromobility, the associated")
            extra = "; it names the shift to electromobility once among the causes of the weak car market of 2019, not as a loss of its own"
            w = "market for battery materials, which is growing at a double-digit rate."
        else:
            extra = "; it expects the share of hybrid and electric vehicles to rise and names no loss from it"
            column_quote(sid, "India and Japan. The percentage of hybrid and electric vehicles")
            w = "the associated rise in demand for battery materials"
        r["EV"] = (f"read as without evidence: the scope reaches one business, automotive catalysts, and the {rep} names electromobility as a growth field for "
                   f"battery materials ('{column_quote(sid, w)}'){extra}")
        absent(sid, r"crypto.?curren", r"blockchain", r"bitcoin")
        r["CRYPTO"] = f"read as out of scope: BASF runs no payment, banking or exchange business, and the {rep} names no cryptocurrency"
    return r


NORM = ("earnings per share as BASF's ten-year summary prints them, under IFRS in every year; 2012 as restated for IFRS 10, IFRS 11 and IAS 19, the years before not; "
        f"2013 as restated for the dissolved gas trading disposal group (€{T16['eps']['2013']:.2f})")
FROM17 = "; from 2017 earnings per share from continuing operations, without the oil and gas business (2017 €5.84, €6.62 with it), the years before with it"


def vintage(sid, y, why, groups, basis, line, eps, sales, ch, og, growth_, pre, ebit, tax, rep, extra_sources=(), norm="", excluded=None, th=None, taxword="income taxes"):
    ar = next(s for s, yy_ in YEAR.items() if yy_ == y)
    t, s = T[ar], sales[str(y)]
    cfo = find(ar, "Cash (?:provided by|flows from) operating activities", 2)[0]
    pay = find(ar, "Payments made for (?:property, plant and equipment and intangible assets|intangible assets and property, plant and equipment)", 2)[0]
    cash = find(ar, r"Cash and cash equivalents at the end of the year ?", 2)[0]
    assert pay < 0 and set(eps) | set(excluded or {}) == set(sales), (sid, y)
    word = "provided by" if y == 2017 else "flows from"
    dq = {2017: "Proposed dividend of €3.10 per share", 2018: "Proposed dividend of €3.20 per share", 2019: "Proposed dividend of €3.30 per share",
          2020: "Proposed dividend of €3.30 per share"}[y]
    quote(ar, dq)
    r = th or reads(ar)
    return {"published": PUB[sid], "sources": [sid, *extra_sources], "company": "BASF SE", "exchange": "Xetra", "listed_symbol": "BAS", "fy_label": f"FY{yy(y)}",
            "business_line": line, "eps_normalized": eps, "eps_as_reported": t["eps"], "excluded_years": excluded or {},
            "revenue_eur_b": {k: round(v / 1000, 3) for k, v in sales.items()}, "revenue_label": "sales", "shares_m": t["shares"],
            "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(pre / s * 100, 2),
            "prev_fy_pretax_margin_note": f"FY{yy(y)} income before income taxes €{pre:,.0f}M / sales €{s:,.0f}M ({rep})",
            "prev_fy_ebit_margin": round(ebit / s * 100, 2), "prev_fy_sales_growth": growth_, "prev_fy_og_pct": og, "prev_fy_ch_pct": ch,
            "tax_rate": round(tax / pre, 4), "tax_note": f"FY{yy(y)} {taxword} €{abs(tax):,.0f}M / €{pre:,.0f}M ({rep})", "fcf_label": f"FY{yy(y)}",
            "fcf_b": round((cfo + pay) / 1000, 2),
            "fcf_note": f"cash {word} operating activities €{cfo:,.0f}M less payments for property, plant and equipment and intangible assets €{-pay:,.0f}M",
            "cash_b": round(cash / 1000, 2), "dividend_annual": float(dq.split("€")[1].split()[0]),
            "dividend_note": f"the FY{y} dividend proposed to the annual meeting ({D[ar][1]})",
            "cash_return_text": f"918.5 million shares outstanding at the end of {y}, as a year before", "groups": groups, "groups_basis": basis, "why": why,
            "pe_window_start": None, "normalization": NORM + norm, "theme_reads": r}


def grp(rows):
    gr = [[n, round(v[0] / 1000, 3), pct(*v) if v[1] else None] for n, v in rows]
    return sorted(gr[:-1], key=lambda x: -x[1]) + gr[-1:]


six = lambda sid, names, i=0: [(n, find(sid, n, 6, nth=i)[:2]) for n in names]
R = {sid: D[sid][1] for sid in YEAR}
tax = lambda sid: find(sid, "Income taxes", 2)[0] if sid not in ("BF65", "BF71", "BF79", "BF59") else find(sid, r"Income taxes\s+\[\d+\]", 2)[0]
year = lambda sid, lab: find(sid, lab, 5, rf"Sales and earnings by quarter in {YEAR[sid]}")[4]
total = lambda rows, s: abs(sum(v[0] for _, v in rows) - s) <= 2
why = lambda sid: (f"'{CYC}' (BASF Report 2017); the {D[sid][1]} does not use the word for BASF's own business and puts demand first among its risks: "
                   f"'{column_quote(sid, DEMAND[sid])}'")
for sid in ("BF65",):
    absent(sid, "cyclical")
# the Report 2017: with the oil and gas business
s17 = six("BF59", [*OLD, "Oil & Gas", "Other"])
assert total(s17, T["BF59"]["sales"]["2017"])
e17 = dict(six("BF59", ["Chemicals", "Oil & Gas"], 0))
q17 = {n: find("BF59", n, 8, QH, nth=2) for n in ("Chemicals", "Oil & Gas")}      # EBIT by quarter, this year's and the year before's in turn
yr17 = {n: pct(sum(v[::2]), sum(v[1::2])) for n, v in q17.items()}
V1 = vintage("BF59", 2017, f"'{CYC}' (BASF Report 2017)", grp(s17), "FY17 sales by segment (BASF Report 2017)",
             "chemicals, performance products, functional materials and solutions, crop protection, oil and gas", dict(T["BF59"]["eps"]), T["BF59"]["sales"],
             yr17["Chemicals"], yr17["Oil & Gas"], pct(T["BF59"]["sales"]["2017"], T["BF59"]["sales"]["2016"]), year("BF59", PRE), year("BF59", EBIT), -tax("BF59"),
             R["BF59"], th=reads("BF59", dict(s17)["Oil & Gas"][0] / T["BF59"]["sales"]["2017"] * 100))
# 2017 restated in the Q3 2018 statement: without the oil and gas business; growth rates stay as first reported (the 2012 reading)
FULL = lambda lab: find("BF63", lab, 10, r"^\s*1st quarter 2017\s+2nd quarter 2017")[8:]
r_s, r_e = FULL("Sales revenue"), FULL(r"Income from (?:­|\s)*operations \(EBIT\)")
r_t = FULL("Income taxes")
r_p = find("BF63", "minority interests", 10, r"^\s*1st quarter 2017\s+2nd quarter 2017")[8:]
assert (r_s, r_e, r_p, r_t) == ([61223, 64475], [7587, 8522], [6882, 7800], [-1290, -1448]), (r_s, r_e, r_p, r_t)
rest = r_s[0] - sum(v[0] for n, v in s17 if n in OLD)
assert rest == 2234 and find("BF65", "Other", 6)[1] == 2234      # the later report prints the same remainder (a check only)
V2 = vintage("BF63", 2017, V1["why"], grp([(n, v) for n, v in s17 if n in OLD] + [("Other", [rest, None])]),
             "FY17 sales by segment without oil and gas (BASF Report 2017; Other is the remainder to the restated total)",
             "chemicals, performance products, functional materials and solutions, agricultural solutions; oil and gas as a discontinued operation",
             {**T["BF59"]["eps"], "2017": 5.84}, {**T["BF59"]["sales"], "2017": r_s[0]}, V1["prev_fy_ch_pct"], V1["prev_fy_og_pct"], V1["prev_fy_sales_growth"],
             r_p[0], r_e[0], -r_t[0], D["BF63"][1], ("BF59",), FROM17, th={**V1["theme_reads"], "ENERGY_TRANSITION":
             V1["theme_reads"]["ENERGY_TRANSITION"].replace("read as touching one segment only, Oil & Gas (5% of FY17 sales)",
                                                            "read as touching only the oil and gas business, a discontinued operation outside sales and EBIT")})
assert "discontinued" in V2["theme_reads"]["ENERGY_TRANSITION"]
# the Report 2018
s18 = six("BF65", [*OLD, "Other"])
assert total(s18, T["BF65"]["sales"]["2018"])
c18 = find("BF65", "Chemicals", 6, r"^\s*\(EBIT\)\s+Assets")[:2]
eps18 = {**T["BF65"]["eps"], "2017": 5.84, "2018": 4.29}
A18 = dict(eps=eps18, sales=T["BF65"]["sales"], og=None, growth_=pct(T["BF65"]["sales"]["2018"], T["BF65"]["sales"]["2017"]), pre=year("BF65", PRE), ebit=year("BF65", EBIT),
           tax=-tax("BF65"), rep=R["BF65"], norm=FROM17)
V3 = vintage("BF65", 2018, why("BF65"), grp(s18), "FY18 sales by segment (BASF Report 2018)", V2["business_line"], ch=pct(*c18), extra_sources=("BF59",), **A18)
# 2018 in the segments used from 2019: the group's figures are the Report 2018's
fy_ = lambda n, i: [find("BF66", n, 10, r"^\s*Sales \(by segment and division\)", nth=i)[j] for j in (4, 9)]
n66 = [*SIX, "Other"]
s18n, c18n = [(n, fy_(n, 0)) for n in n66], find("BF66", "Chemicals", 10, r"^\s*Income from operations \(EBIT\)$")
assert total(s18n, T["BF65"]["sales"]["2018"]) and [c18n[4], c18n[9]] == [1573, 1989], (s18n, c18n)
LINE = "chemicals, materials, industrial solutions, surface technologies, nutrition and care, agricultural solutions"
V4 = vintage("BF66", 2018, why("BF65"), grp(s18n), "FY18 sales by segment in the structure of 2019 (BASF Restated Figures 2018 and 2017)",
             LINE + "; oil and gas as a discontinued operation", ch=pct(c18n[4], c18n[9]), extra_sources=("BF65", "BF59"), **A18)
# the Report 2019: 2018 restated without the construction chemicals business
s19 = six("BF71", n66)
assert total(s19, T["BF71"]["sales"]["2019"])
c19 = find("BF71", "Chemicals", 6, r"^\s*Income from operations\s+Investments including")[:2]
CC = "; 2018 as restated without the construction chemicals business (€4.26, €4.29 before)"
V5 = vintage("BF71", 2019, why("BF71"), grp(s19), "FY19 sales by segment (BASF Report 2019)", LINE,
             {**T["BF71"]["eps"], "2017": 5.84, "2018": 4.26, "2019": 2.72}, T["BF71"]["sales"], pct(*c19), None,
             pct(T["BF71"]["sales"]["2019"], T["BF71"]["sales"]["2018"]), year("BF71", PRE), year("BF71", EBIT), -tax("BF71"), R["BF71"], ("BF65", "BF59"),
             FROM17 + CC + "; 2019 without the book gain on the deconsolidation of Wintershall (€9.17 with discontinued operations)")
# the Report 2020: a loss
s20 = six("BF79", n66)
assert total(s20, T["BF79"]["sales"]["2020"])
c20 = find("BF79", "Chemicals", 6, r"^\s*\(EBIT\)\s+Assets")[:2]
assert c20 == [-192, 622]
eps20 = {**T["BF79"]["eps"], "2017": 5.84, "2018": 4.26, "2019": 2.72}
del eps20["2020"]
NOTE20 = ("2020 is left out: a loss of €1.58 a share from continuing operations after impairments and restructuring, and BASF's adjusted figure (€3.21) also removes the "
          "amortization of intangible assets, which recurs")
quote("BF79", "Adjusted earnings per share")
V6 = vintage("BF79", 2020, why("BF79"), grp(s20), "FY20 sales by segment (BASF Report 2020)", LINE, eps20, T["BF79"]["sales"], growth(c20), None,
             pct(T["BF79"]["sales"]["2020"], T["BF79"]["sales"]["2019"]), year("BF79", PRE), year("BF79", EBIT), -tax("BF79"), R["BF79"], ("BF71", "BF65", "BF59"),
             FROM17 + CC + "; " + NOTE20, {"2020": {"note": NOTE20, "source": "BF79"}}, taxword="tax income")
V = [V1, V2, V3, V4, V5, V6]
F["history_vintages"] += V

# ══ outlooks ══
BASE_S = {2017: T16["sales"]["2016"], 2020: T["BF71"]["sales"]["2019"], 2021: T["BF79"]["sales"]["2020"]}


def G(fy, sid, words, fig=None, fig_quote=None, word=None, withdrawn=False):
    r = {"fy": fy, "published": PUB[sid], "source": sid, "doc": (f"BASF release of {MONTH[D[sid][2][5:7]]} {int(D[sid][2][8:])}, {D[sid][2][:4]}" if is_rel(sid) else D[sid][1]),
         "words": column_quote(sid, words)}
    if withdrawn:
        r["withdrawn"] = True
    if fig:
        lo, hi = fig if isinstance(fig, tuple) else (fig, fig)
        b = BASE_S[fy] / 1000
        r.update(sales_b=round((lo + hi) / 2, 3), sales_growth=round(((lo + hi) / 2 / b - 1) * 100, 1), sales_word=word, sales_quote=column_quote(sid, fig_quote))
        if lo != hi:
            r["sales_range_b"], r["sales_range_growth"] = [lo, hi], [round((x / b - 1) * 100, 1) for x in (lo, hi)]
    return r


MONTH = {"01": "January", "04": "April", "07": "July", "09": "September", "10": "October", "12": "December"}
F["guides"] += [
    G(2017, "BF58", "The earnings figures exceed analyst estimates significantly.", 64.5, "Sales rose by 12% to €64.5 billion", "preliminary"),
    G(2018, "BF59", "We anticipate slightly higher BASF Group sales in 2018,"),
    G(2018, "BF60", "Slight sales growth"),
    G(2018, "BF61", "Slight sales growth"),
    G(2018, "BF62", "The company continues to expect a slight increase in sales compared to the adjusted 2017 figure"),
    G(2018, "BF63", "Slight sales growth (slight growth)"),
    G(2018, "BF64", "for sales, a slight increase of up to 5%"),      # a ceiling on the scale of the words, not a figure (the mirror of 'at least 6%')
    G(2019, "BF65", "We anticipate slightly higher sales for the BASF Group in 2019."),
    G(2019, "BF67", "Slight sales growth"),
    G(2019, "BF68", "For sales, BASF now expects a slight decline compared with the full year 2018"),
    G(2019, "BF69", "Slight decline in sales (slight growth)"),
    G(2019, "BF70", "Slight decline in sales"),
    G(2020, "BF71", "For 2020, we expect global economic uncertainty to be very|high", (60.0, 63.0), "Sales growth to between €60 billion and €63 billion", "between"),
    G(2020, "BF72", "The company is therefore withdrawing its outlook.", withdrawn=True),
    G(2020, "BF73", "how the situation develops is, however,|extremely uncertain at this point in time."),
    G(2020, "BF74", "The decline in EBIT before special items is the result of significantly lower earnings in the Materials, Surface Technologies, Chemicals and "
                    "Industrial Solutions segments compared with the prior-year quarter."),
    G(2020, "BF75", "Given the continued high level of uncertainty|surrounding economic developments"),
    G(2020, "BF76", "mainly due to weaker demand as a consequence of the coronavirus pandemic", (57.0, 58.0), "the BASF Group expects sales of €57 billion to €58 billion",
      "between"),
    G(2020, "BF77", "For the full year 2020, the BASF Group expects a slight decline", (57.0, 58.0), "Sales of €57 billion to €58 billion", "between"),
    G(2020, "BF78", "The BASF Group’s operating business performed better than expected in the fourth quarter of 2020.", 59.149, "Sales expected to be €59,149 million",
      "preliminary"),
    G(2021, "BF79", "We expect the global economy to recover in 2021 after the|sharp downturn resulting from the coronavirus pandemic.", (61.0, 64.0),
      "Sales growth to between €61 billion and €64 billion", "between"),
    G(2021, "BF80", "signaling a stronger recovery in macroeconomic activity than we|previously assumed.", (68.0, 71.0), "Sales growth to between €68 billion and €71 billion",
      "between"),
    G(2021, "BF81", "BASF is increasing its outlook 2021 for sales and EBIT before special items.", (74.0, 77.0), "BASF Group now expects sales of €74 billion to €77 billion",
      "between"),
    G(2021, "BF82", "The recovery of the global economy continued in the first half of|2021,", (74.0, 77.0), "Sales growth to between €74 billion and €77 billion", "between"),
    G(2021, "BF83", "The global economy continued to recover in the third quarter of|2021", (76.0, 78.0), "Sales growth to between €76 billion and €78 billion", "between"),
]
quote("BF62", "Sales and earnings of Oil & Gas are no longer included in sales and EBIT of BASF Group – retroactively as of January 1, 2018")

DOC = ("BASF (Xetra: BAS) 2018-2021, appended by retro/generators/bas/gen_bas_2018.py from BASF's own reports and nine of its releases "
       "(retro/README.md, 'BAS 2018-2021'). Method r2. The 2008-2017 facts are unchanged. Do not edit by hand.")
docs = [k for k in F if k.startswith("_doc")]
F = {**{k: F[k] for k in docs}, "_doc_2018_2021": DOC, **{k: v for k, v in F.items() if k not in docs}}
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
    print(json.dumps(F["one_off_tests_2017_2020"]))
    for v in V:
        print(v["fy_label"], v["published"], v["fcf_b"], v["cash_b"], v["tax_rate"], v["prev_fy_pretax_margin"], v["prev_fy_og_pct"], v["prev_fy_ch_pct"], v["groups"])
    for x in F["guides"][len(B["guides"]):]:
        print(x["fy"], x["published"], x["doc"], x.get("sales_range_growth"), x.get("sales_growth"))
