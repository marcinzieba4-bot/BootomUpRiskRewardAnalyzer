#!/usr/bin/env python3
"""
Extend retro/facts/BAS.json (BASF; Xetra: BAS) with 2022-2026, from BASF's own reports, twelve BASF releases and the figures table of one.

    python3 -I retro/generators/bas/gen_bas_2022.py DIR [--check]
    python3 -I retro/generators/bas/gen_bas_2022.py --urls     # the URLs of the documents this file adds

DIR holds the PDFs of all five lists, converted by retro/tools/pdf2text.py, and the releases saved as BASF_Release_<id>.htm (this file writes
the text of its own beside them). gen_bas_2018.py is run first, in memory (it runs the three before it), and its 2008-2021 facts must be byte
for byte the committed ones (BASE_SHA); this file only appends to them. Every figure comes from its own labelled row, every quotation is
asserted in its own document. Writes DIR/checklist_bas.json for all parts. Later ranges append to this sheet, so keep it byte-stable.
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
BASE_SHA = "a6f1999a730ec91582f5ccbaa2da7465b134a5d805d2c6312e20db0ba408e023"      # sha256 of the sheet gen_bas_2018.py writes
O = lambda day: ("own", f"Published on {day}")
Q_ = lambda a, b: f"{a} and {b} sales, income, segments; the {a[3:]} outlook"
AR = lambda y, more="": (f"Q4 {y} and the full year {y}: sales, income, segments, earnings per share, special items; the ten-year summary {y - 9}-{y}, cash "
                         f"flow and taxes, the proposed dividend; the {y + 1} outlook{more}")
NEWS = "https://www.basf.com/global/en/media/news-releases/"
QS, HY = (lambda n, y: f"BASF Quarterly Statement {'1st' if n == 1 else '3rd'} Quarter {y}"), (lambda y: f"BASF Half-Year Financial Report {y}")
LU = lambda day, rest: ("own", f"Ludwigshafen – {day} – {rest}")
ADD = {     # id: (file, title, day, the words that date it in the document itself, supports)
    "BF84": ("2022/BASF_Report_2021.pdf", "BASF Report 2021", "2022-02-25", O("February 25, 2022"), AR(2021)),
    "BF85": ("BASF_Release_p-22-201.htm", "BASF release: BASF Group releases preliminary figures for first quarter of 2022", "2022-04-11",
             LU("April 11, 2022", "BASF has released preliminary figures for the first quarter of 2022."), "preliminary Q1 2022 sales, income from operations and net income"),
    "BF86": ("2022/BASF_Quarterly-Statement_01_2022.pdf", QS(1, 2022), "2022-04-29", O("April 29, 2022"), Q_("Q1 2022", "Q1 2021")),
    "BF87": ("BASF_Release_p-22-286.htm", "BASF release: BASF Group releases preliminary figures for the second quarter of 2022", "2022-07-11",
             LU("July 11, 2022", "BASF has released preliminary figures for the second quarter of 2022."), "preliminary Q2 2022 sales, income from operations and net income"),
    "BF88": ("2022/BASF_Half-Year-Financial-Report_2022.pdf", HY(2022), "2022-07-27", O("July 27, 2022"), Q_("Q2 2022", "Q2 2021")),
    "BF89": ("BASF_Release_p-22-379.htm", "BASF release: BASF Group releases preliminary figures for the third quarter of 2022 and announces cost savings program",
             "2022-10-12", LU("October 12, 2022", "BASF has released preliminary figures for the third quarter of 2022."),
             "preliminary Q3 2022 sales, income from operations and net income; the 2022 outlook"),
    "BF90": ("2022/BASF_Quarterly-Statement_03-2022.pdf", QS(3, 2022), "2022-10-26", O("October 26, 2022"), Q_("Q3 2022", "Q3 2021")),
    "BF91": ("BASF_Release_p-23-108.htm", "BASF release: BASF Group releases preliminary figures for full year 2022", "2023-01-17",
             LU("January 17, 2023", "BASF has released preliminary figures for the full year 2022."),
             "preliminary sales, income from operations and net income for 2022, with the impairments on Wintershall Dea"),
    "BF92": ("2023/BASF_Report_2022.pdf", "BASF Report 2022", "2023-02-24", O("February 24, 2023"), AR(2022)),
    "BF93": ("BASF_Release_p-23-182.htm", "BASF release: BASF Group releases preliminary figures for first quarter of 2023", "2023-04-12",
             LU("April 12, 2023", "BASF has released preliminary figures for the first quarter of 2023."), "preliminary Q1 2023 sales, income from operations and net income"),
    "BF94": ("2023/BASF_Quarterly-Statement_01_2023.pdf", QS(1, 2023), "2023-04-27", O("April 27, 2023"), Q_("Q1 2023", "Q1 2022")),
    "BF95": ("BASF_Release_p-23-264.htm", "BASF release: BASF Group achieves Q2 2023 EBIT before special items in line with analyst consensus and adjusts outlook for 2023",
             "2023-07-12", LU("July 12, 2023", "BASF has released preliminary figures for the second quarter of 2023."),
             "preliminary Q2 2023 sales and income; the lowered 2023 outlook"),
    "BF96": ("2023/BASF_Half-Year-Financial-Report_2023.pdf", HY(2023), "2023-07-28", O("July 28, 2023"), Q_("Q2 2023", "Q2 2022")),
    "BF97": ("2023/BASF_Quarterly-Statement_03-2023.pdf", QS(3, 2023), "2023-10-31", O("October 31, 2023"), Q_("Q3 2023", "Q3 2022")),
    "BF98": ("BASF_Release_p-24-107.htm", "BASF release: BASF Group releases preliminary figures for full year 2023", "2024-01-19",
             LU("January 19, 2024", "Expected BASF Group sales for the full year 2023 of €68,902 million"), "preliminary sales, income from operations and net income for 2023"),
    "BF99": ("2024/BASF_Report_2023.pdf", "BASF Report 2023", "2024-02-23", O("February 23, 2024"), AR(2023)),
    "BF100": ("2024/BASF_Quarterly-Statement_01_2024.pdf", QS(1, 2024), "2024-04-25", O("April 25, 2024"), Q_("Q1 2024", "Q1 2023")),
    "BF101": ("2024/BASF_Half-Year-Financial-Report-2024.pdf", HY(2024), "2024-07-26", O("July 26, 2024"), Q_("Q2 2024", "Q2 2023")),
    "BF102": ("2024/BASF_Quarterly-Statement_03-2024.pdf", QS(3, 2024), "2024-10-30", O("October 30, 2024"), Q_("Q3 2024", "Q3 2023")),
    "BF103": ("BASF_Release_p-25-014.htm", "BASF release: BASF Group releases preliminary figures for full year 2024", "2025-01-24",
              LU("January 24, 2025", "The BASF Group’s sales for the full year 2024 are expected to be €65.3 billion"), "preliminary sales for 2024"),
    "BF104": ("BASF_Release_p-25-026.htm", "BASF release: BASF increases EBITDA before special items in 2024 due to strong performance of its core businesses",
              "2025-02-28", ("own", "Business & Financial News | February 28, 2025"), "the proposed dividend for 2024, the cash flows of 2024, the 2025 outlook"),
    "BF105": ("../news-releases/2025/02/P027e_Important_Figures.pdf", "BASF Group: Important Figures 2024 (the table of figures of the release of February 28, 2025)",
              "2025-02-28", ("own", "February 28, 2025"), "Q4 2024 and full-year 2024 sales, income, earnings per share, special items, sales by segment"),
    "BF106": ("2025/BASF_Report_2024.pdf", "BASF Report 2024", "2025-03-21", O("March 21, 2025"),
              "Q4 2024 and the full year 2024: income by segment, special items, cash flow and taxes; its words on risks and themes"),
    "BF107": ("2025/BASF_Quarterly-Statement_01_2025.pdf", QS(1, 2025), "2025-05-02", O("May 2, 2025"), Q_("Q1 2025", "Q1 2024")),
    "BF108": ("BASF_Release_p-25-140.htm", "BASF release: BASF Group releases preliminary figures for second quarter of 2025 and adjusts outlook for full-year 2025",
              "2025-07-11", LU("July 11, 2025", "BASF has released preliminary figures for the second quarter of 2025."), "preliminary Q2 2025 figures; the lowered 2025 outlook"),
    "BF109": ("2025/BASF_Half-Year-Financial-Report-2025.pdf", HY(2025), "2025-07-30", O("July 30, 2025"), Q_("Q2 2025", "Q2 2024")),
    "BF110": ("2025/BASF_Quarterly-Statement_03-2025.pdf", QS(3, 2025), "2025-10-29", O("October 29, 2025"),
              "Q3 2025 and Q3 2024 sales, income, segments without the coatings business; the year 2024 restated on that basis; the 2025 outlook"),
    "BF111": ("2025/BASF_Restated-Figures-for-2024-due-to-the-reorganization-of-the-Catalysts-and-Performance-Chemicals-divisions.pdf",
              "BASF Restated Figures for 2024 due to the reorganization of the Catalysts and Performance Chemicals divisions", "2025-10-29", None,
              "2024 sales of the Industrial Solutions segment in the structure used from January 1, 2025"),
    "BF112": ("BASF_Release_p-26-013.htm", "BASF release: BASF Group releases preliminary figures for full year 2025", "2026-01-22",
              LU("January 22, 2026", "The BASF Group’s sales for the full year 2025 are expected to be €59.7 billion"), "preliminary sales for 2025"),
    "BF113": ("2026/BASF_Report_2025.pdf", "BASF Report 2025", "2026-02-27", O("February 27, 2026"),
              "Q4 2025 and the full year 2025: sales, income, segments, earnings per share, special items, cash flow and taxes; the 2026 outlook"),
    "BF114": ("2026/BASF_Quarterly-Statement_01_2026.pdf", QS(1, 2026), "2026-04-30", O("April 30, 2026"), Q_("Q1 2026", "Q1 2025")),
    "BF115": ("BASF_Release_p-26-132.htm", "BASF release: BASF Group releases preliminary figures for second quarter of 2026 and increases earnings outlook for full-year 2026",
              "2026-07-15", LU("July 15, 2026", "BASF has released preliminary figures for the second quarter of 2026."), "preliminary Q2 2026 figures; the raised 2026 outlook"),
    "BF116": ("2026/BASF_Half-Year-Financial-Report-2026.pdf", HY(2026), "2026-07-29", O("July 29, 2026"), Q_("Q2 2026", "Q2 2025")),
    "BF117": ("2026/BASF_Quarterly-Statement_03-2026.pdf", QS(3, 2026), "2026-10-28", O("October 28, 2026"), Q_("Q3 2026", "Q3 2025")),
}
JCR = json.load(open(os.path.join(HERE, "documents.json"), encoding="utf-8"))
REP = "/basf/www/global/documents/en/investor-relations/calendar-and-publications/reports/"
is_rel = lambda sid: ADD[sid][0].startswith("BASF_Release")
url = lambda sid: (f"{NEWS}{ADD[sid][2][:4]}/{ADD[sid][2][5:7]}/{ADD[sid][0][13:-4]}" if is_rel(sid) else
                   f"https://www.basf.com/dam/{JCR[ADD[sid][0]]}" + (ADD[sid][0].replace("../", "/basf/www/global/documents/en/news-and-media/") if ADD[sid][0][:3] == "../"
                                                                    else REP + ADD[sid][0]))
if "--urls" in sys.argv:
    print("\n".join(url(s) for s in ADD))
    sys.exit(0)
g = {"__name__": "gen_bas_2018", "__file__": os.path.join(HERE, "gen_bas_2018.py")}
code = compile(open(g["__file__"], encoding="utf-8").read(), g["__file__"], "exec")
CHECK, argv = "--check" in sys.argv, sys.argv
sys.argv = [g["__file__"], argv[1], "--check"]                       # the generator of 2018-2021, writing nothing
with contextlib.redirect_stdout(io.StringIO()):
    exec(code, g)
sys.argv = argv
assert hashlib.sha256(g["out"].encode()).hexdigest() == BASE_SHA, "the 2008-2021 facts differ from the committed ones"
F = json.loads(g["out"])
g0 = g["g0"]                                                          # gen_bas.py's own names: the readers
quote, column_quote, text, pct, yy, next_day, CLOSES = (g0[k] for k in ("quote", "column_quote", "text", "pct", "yy", "next_day", "CLOSES"))
D, PUB, growth, find, absent, ten, T18 = (g[k] for k in ("D", "PUB", "growth", "find", "absent", "ten", "T"))
for sid in filter(is_rel, ADD):                                       # the text of each saved release page
    t = open(os.path.join(argv[1], ADD[sid][0]), encoding="utf-8").read()
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", "", t))))
    i = t.index(ADD[sid][3][1])
    with open(os.path.join(argv[1], ADD[sid][0][:-4] + ".txt"), "w", encoding="utf-8") as fh:
        fh.write(t[t.rindex("Media ", 0, i):t.index("About BASF", i)] + "\n")
for sid, (p, title, day, ev, sup) in ADD.items():
    D[sid] = (p, title, day, ev, sup)
    if ev:
        quote(sid, ev[1])
    said = "as the release itself says" if is_rel(sid) else "as the document itself says" if sid == "BF105" else "as the report itself says"
    F["sources"][sid] = {"published": next_day(day), "release_time": (f"published {day}, {said}; it counts from the next Xetra trading day" if ev else
                         f"the document prints no day; it is used only from {next_day(day)}, with the statement of {day}"),
                         "title": title, "url": url(sid), "supports": sup}
    PUB[sid] = F["sources"][sid]["published"]

# ══ the annual reports: ten-year summaries to the Report 2023; the Reports 2024 and 2025 print none, so their years are added to it ══
YEAR = {"BF84": 2021, "BF92": 2022, "BF99": 2023, "BF106": 2024, "BF113": 2025}
g["YEAR"].update(YEAR)
PRE, NET = "Income before income taxes", "Net income"
CONT = r"Earnings per share from continuing operations(?: \(€\))?"
QT = r"Million €\s+Q1\s+Q2\s+Q3\s+Q4\s+Full year"


def quarters(sid, lab, prior=0):
    """The four quarters and the year of an annual report's table 'Sales and earnings by quarter' (prior=1: the year before's)."""
    y = YEAR[sid]
    v = (find(sid, lab, 5, rf"Sales and earnings by quarter in {y - prior}") if y < 2024 else find(sid, lab, 5, QT, nth=prior))
    if lab in ("Sales", NET):
        assert abs(sum(v[:4]) - v[4]) <= 2, (sid, lab, v)
    return v


EB = lambda sid: "EBIT" if YEAR[sid] >= 2024 else r"Income from operations \(EBIT\)"


def tenyear(sid):
    """gen_bas_2018.ten, for summaries that may write a loss with a full stop (−1.060)."""
    y1, r = YEAR[sid], {}
    for k, lab, rx in (("sales", "Sales", r"\d{2},\d{3}"), ("net", r"Net income(?! of)", r"[–−-]?\d{0,2}[.,]?\d{3}"), ("eps", "Earnings per share", r"[–−-]?\d+\.\d\d"),
                       ("shares", "Number of shares at year-end", r"\d{3}\.\d")):
        cand = [l for l in text(sid).splitlines() if re.match(rf"\s*{lab}[a-e]?\s", l.replace("\u00ad", "")) and len(re.findall(rf"(?<!\S){rx}(?=[a-e]?(?:\s|$))", l)) == 10]
        assert len(cand) == 1, (sid, k, cand)
        quote(sid, cand[0].strip())
        v = [x.replace("−", "-").replace("–", "-") for x in re.findall(rf"(?<!\S){rx}(?=[a-e]?(?:\s|$))", cand[0])]
        r[k] = dict(zip(map(str, range(y1 - 9, y1 + 1)), [float(x.replace(",", "").replace(".", "") if k == "net" else x.replace(",", "")) for x in v]))
    return r


T = {sid: tenyear(sid) for sid in ("BF84", "BF92", "BF99")}
prev = T18["BF79"]
for sid in T:                                                   # no year is restated from one summary to the next
    for y in set(prev["eps"]) & set(T[sid]["eps"]):
        assert all(prev[k][y] == T[sid][k][y] for k in ("sales", "net", "eps", "shares")), (sid, y)
    prev = T[sid]
quote("BF106", "shares (892,522,164) as of December 31, 2024")
quote("BF113", "884,325,217 shares (previous year: 892,522,164) were entitled to dividends, and 8,196,947 were treasury")
SH = {"2024": 892.5, "2025": 884.3}
for sid, before in (("BF106", "BF99"), ("BF113", "BF106")):
    y = YEAR[sid]
    T[sid] = {k: {q: x for q, x in T[before][k].items() if int(q) > y - 10} for k in ("sales", "net", "eps", "shares")}
    s_, n_ = quarters(sid, "Sales"), quarters(sid, NET)
    assert quarters(sid, NET, 1)[4] == T[before]["net"][str(y - 1)]
    T[sid]["sales"][str(y)], T[sid]["net"][str(y)], T[sid]["shares"][str(y)] = s_[4], n_[4], SH[str(y)]
    T[sid]["eps"][str(y)] = quarters(sid, "Earnings per share")[4]
assert (T["BF106"]["sales"]["2024"], T["BF113"]["sales"]["2025"], T["BF106"]["eps"]["2024"], T["BF113"]["eps"]["2025"]) == (65260, 59657, 1.45, 1.82)
for sid, c in (("BF84", 61.78), ("BF92", 46.39), ("BF99", 48.78)):     # Yahoo's last close is the report's year-end price
    quote(sid, f"{c:.2f}")
    assert abs(CLOSES[max(d for d in CLOSES if d[:4] == str(YEAR[sid]))] - c) < 0.006, (sid, c)
C = {"BF84": find("BF84", CONT, 2), "BF92": find("BF92", CONT, 2), "BF113": find("BF113", CONT, 2)}
assert C == {"BF84": [6.05, -1.58], "BF92": [-0.70, 6.05], "BF113": [1.63, 1.29]}, C

# ══ the one-off tests: net special items before tax against net income from continuing operations, each year on its own annual report ══
SPEC = {sid: find(sid, "Total special items in EBIT", 2)[0] for sid in YEAR}
quote("BF99", "Includes special items in net income from shareholdings and in the financial result totaling -€245 million for")
quote("BF99", "2023 and -€6,307 million special items in net income from shareholdings for 2022.")
quote("BF106", "Includes special items in net income from shareholdings and in the financial result of €386 million in the 2024 business year")
quote("BF113", "Includes special items in net income from shareholdings and in financial result of €1,361 million in the 2025 business year")
SHAREH = {"BF84": 0.0, "BF92": -6307.0, "BF99": -245.0, "BF106": 386.0, "BF113": 1361.0}
NETC = {"BF84": find("BF84", r"Net income from continuing operations", 2)[0], "BF92": T["BF92"]["net"]["2022"], "BF99": T["BF99"]["net"]["2023"],
        "BF106": T["BF106"]["net"]["2024"], "BF113": find("BF113", r"Net income from continuing operations", 2)[0]}
F["one_off_tests_2021_2025"] = {}
for sid, y in YEAR.items():
    net, s = NETC[sid], SPEC[sid] + SHAREH[sid]
    r = None if net <= 0 else round(net / (net - s), 3)
    F["one_off_tests_2021_2025"][str(y)] = {"special_items_ebit_m": SPEC[sid], "special_items_shareholdings_and_financial_m": SHAREH[sid], "net_income_continuing_m": net,
                                            "share_of_income_without_them": r, "kept": net > 0 and 0.5 < r < 2, "source": sid if y != 2022 else "BF92, BF99"}
TEST = F["one_off_tests_2021_2025"]
assert [v["kept"] for v in TEST.values()] == [True, False, False, False, True], TEST
# 2024 is the near case: with BASF's own tax adjustment (it covers the amortization too) shared out over both, still under half; with all of it given to the one-offs, 0.506
a_tax, a_am, a_in = (find("BF106", lab, 1)[0] for lab in ("− Adjustments to income taxes", r"\+ Amortization, impairments and reversals of impairments on intangible assets",
                                                         "contained in special items"))
s = -(SPEC["BF106"] + SHAREH["BF106"])
TEST["2024"]["after_tax_pro_rata"] = round(1298 / (1298 + s - a_tax * s / (s + a_am - a_in)), 3)
TEST["2024"]["after_tax_all_to_one_offs"] = round(1298 / (1298 + s - a_tax), 3)
assert (a_tax, a_am, a_in, s) == (223, 670, 77, 1492) and TEST["2024"]["after_tax_pro_rata"] < 0.5 < TEST["2024"]["after_tax_all_to_one_offs"], TEST["2024"]
# on 2025-02-28 the table gives special items of -1,878 in EBIT and the release the gain on the sale of Wintershall Dea's assets
quote("BF104", "a disposal gain of €390 million related to the sale of Wintershall Dea assets to Harbour Energy")
assert find("BF105", "Special items", 4, "Important Figures 2024")[3] == -1878

# ══ the quarterly prints ══
CALL = {"BF84": ("Q4 2021", "Q1 2022 print (April 29, 2022)", "April 29, 2022"), "BF86": ("Q1 2022", "Q2 2022 print (July 27, 2022)", "July 27, 2022"),
        "BF88": ("Q2 2022", "Q3 2022 print (October 26, 2022)", "October 26, 2022"), "BF90": ("Q3 2022", "Q4 2022 print (February 24, 2023)", "February 24, 2023"),
        "BF92": ("Q4 2022", "Q1 2023 print (April 27, 2023)", "April 27, 2023"), "BF94": ("Q1 2023", "Q2 2023 print (July 28, 2023)", "July 28, 2023"),
        "BF96": ("Q2 2023", "Q3 2023 print (October 31, 2023)", "October 31, 2023"), "BF97": ("Q3 2023", "Q4 2023 print (February 23, 2024)", "February 23, 2024"),
        "BF99": ("Q4 2023", "Q1 2024 print (April 25, 2024)", "April 25, 2024"), "BF100": ("Q1 2024", "Q2 2024 print (July 26, 2024)", "July 26, 2024"),
        "BF101": ("Q2 2024", "Q3 2024 print (October 30, 2024)", "October 30, 2024"), "BF102": ("Q3 2024", "Q4 2024 print (February 28, 2025)", "Feb. 28, 2025"),
        "BF105": ("Q4 2024", "Q1 2025 print (May 2, 2025)", None), "BF106": ("Q4 2024", "Q1 2025 print (May 2, 2025)", "May 2, 2025"),
        "BF107": ("Q1 2025", "Q2 2025 print (July 30, 2025)", "Jul. 30, 2025"), "BF109": ("Q2 2025", "Q3 2025 print (October 29, 2025)", "Oct. 29, 2025"),
        "BF110": ("Q3 2025", "Q4 2025 print (February 27, 2026)", "Feb. 27, 2026"), "BF113": ("Q4 2025", "Q1 2026 print (April 30, 2026)", "Apr. 30, 2026"),
        "BF114": ("Q1 2026", "Q2 2026 print (July 29, 2026)", "Jul. 29, 2026"), "BF116": ("Q2 2026", "Q3 2026 print (October 28, 2026)", "Oct. 28, 2026"),
        "BF117": ("Q3 2026", "Q4 2026 print (February 26, 2027)", "Feb. 26, 2027")}
quote("BF102", "May 2, 2025")                                          # the calendar the Q4 2024 table relies on
E1 = r"[Il]ncome from operations \(EBIT\)"
SEG = lambda sid, n_: (rf"Factors influencing sales in Q1 \d{{4}} [–—] {n_}" if sid in ("BF86", "BF94") else rf"Segment data – {n_}[a-e]?(?!\w)")


def factors(sid, q, total):
    """Volumes, prices, portfolio and currencies of the group's own table for the quarter; their sum fits the sales growth."""
    head = rf"Factors influencing BASF Group sales in {q}" if q[1] == "2" else r"Factors influencing (?:BASF Group )?sales"
    v = [find(sid, k, 1, head)[0] or 0.0 for k in ("Volumes", "Prices", "Portfolio", "Currencies")]
    assert abs(sum(v) - total) <= 1.6, (sid, v, total)
    return v


WAVG = {"BF86": "quarter of 2022 was 912,885,116", "BF88": "903,147,947 in the second quarter of 2022", "BF90": "897,371,740 in the third quarter of 2022",
        "BF94": "quarter of 2023 was 893,002,335", "BF96": "quarter of 2023 was 892,522,164", "BF97": "quarter of 2023 was 892,522,164",
        "BF100": "quarter of 2024 was 892,522,164", "BF114": "878,364,560 in the", "BF116": "867,183,730 in the", "BF117": "859,222,207 in the third quarter of 2026"}


def segment_quarters(sid, n_):
    """EBIT of a segment by quarter (this year's and the year before's in turn): the third of the three tables by quarter; a figure may carry a footnote mark."""
    rx = r"(?<!\S)([–−-]?\d[\d,]*)[a-e]?(?=\s|$)"
    rows = [l for l in text(sid).splitlines() if re.match(rf"\s*{n_}\s{{2,}}", l) and len(re.findall(rx, l.split("%")[0])) == 8]
    assert len(rows) == 3, (sid, n_, len(rows))
    quote(sid, rows[2].strip())
    return [float(re.sub(r"[–−-]", "-", x).replace(",", "")) for x in re.findall(rx, rows[2])]


NEW, PRINTS = {}, []
for sid, (q, nxt, cal) in CALL.items():
    n, fy = int(q[1]), int(q[3:])
    if cal:
        quote(sid, cal)
    che, extra = None, ""
    fx = vol = pri = port = None
    if sid == "BF105":           # the release's table: no income from operations by segment
        cols = lambda lab: find(sid, lab, 2, "Important Figures 2024")
        sales, ebit, pre, net, eps = (cols(k) for k in ("Sales", "EBIT", PRE, NET, "Earnings per share b"))
        shares, basis = 892.522, "weighted average of the quarter"
        quote(sid, "from January to December 2024 was 892,522,164")
        extra = "; the release prints no EBIT by segment, so Chemicals EBIT is not reported yet"
    elif n == 4:
        two = lambda lab: [quarters(sid, lab, k)[3] for k in (0, 1)]
        sales, ebit, pre, net, eps = two("Sales"), two(EB(sid)), two(PRE), two(NET), two("Earnings per share")
        if fy < 2024:
            che = segment_quarters(sid, "Chemicals")[6:8]
        else:                    # the year less the nine months: these reports print no quarterly EBIT by segment
            y2 = find(sid, E1, 2, SEG(sid, "Chemicals"))
            n4 = find("BF102", E1, 5, SEG("BF102", "Chemicals"))[3:5]
            if fy == 2024:
                m9 = n4
            else:
                m9 = [find("BF110", E1, 5, SEG("BF110", "Chemicals"))[3], n4[0]]
                assert find("BF110", E1, 5, SEG("BF110", "Chemicals"))[4] == n4[0]
            che = [y2[0] - m9[0], y2[1] - m9[1]]
            extra = f"; Chemicals EBIT of the quarter is the year's (€{y2[0]:,.0f}M, €{y2[1]:,.0f}M) less the nine months' (€{m9[0]:,.0f}M, €{m9[1]:,.0f}M)"
        shares = {2021: 918.479, 2022: 893.855, 2023: 892.522, 2024: 892.522, 2025: 884.325}[fy]
        basis = "the report prints no quarterly average: shares outstanding at year-end"
    else:
        k = (3, 5) if sid == "BF110" else (0, 2)      # the Q3 2025 statement prints the figures with, then without the coatings business
        sales, ebit, pre, net, eps = (find(sid, lab, k[1])[k[0]:] for lab in ("Sales", E1, PRE, NET, "(?:Earnings|Basic earnings) per share"))
        if sid == "BF90":        # the row's label carries its footnote mark apart, and its figures stand on the next line
            ls = text(sid).splitlines()
            i = next(i for i, l in enumerate(ls) if re.search(SEG(sid, "Chemicals"), l))
            i = next(j for j in range(i, len(ls)) if re.search(E1, ls[j]))
            row = next(l for l in ls[i + 1:] if l.strip())
            quote(sid, row.strip())
            che = [float(x) for x in row.split()[:2]]
        else:
            che = find(sid, E1, 2, SEG(sid, "Chemicals"))
        if sid in WAVG:
            quote(sid, WAVG[sid])
            shares = round(int(re.search(r"\d{3},\d{3},\d{3}", WAVG[sid]).group(0).replace(",", "")) / 1e6, 3)
        else:                    # no change in the share count since February 2023: the thousands of the table
            shares = find(sid, "Weighted average number of outstanding shares", 1)[0] / 1000
            assert shares == 892.522, (sid, shares)
        basis = "weighted average of the quarter"
        vol, pri, port, fx = factors(sid, q, pct(*sales))
    raw = {"sales_m": sales, "ebit_m": ebit, "pretax_m": pre, "net_m": net, "og_ebit_m": None, "ch_ebit_m": che,
           "fx_points": fx, "volume_points": vol, "price_points": pri, "portfolio_points": port}
    assert abs(net[0] / shares - eps[0]) < 0.0151, (q, net, eps, shares)
    rep = pct(*sales)
    m, m0, t, t0 = ebit[0] / sales[0] * 100, ebit[1] / sales[1] * 100, pre[0] / sales[0] * 100, pre[1] / sales[1] * 100
    note = (f"volumes {vol:+g}%, prices {pri:+g}%, acquisitions and divestitures {port:+g}%, currencies {fx:+g}%" if fx is not None else
            "volumes, prices and currencies stated for the year only" if sid != "BF105" else "volumes, prices and currencies not stated in the release's table")
    if che and che[1] < 0:
        note += (f"; Chemicals EBIT €{che[0]:,.0f}M against a loss of €{-che[1]:,.0f}M a year before, its growth measured on the loss's absolute value")
    note += extra + "; the report prints no Oil & Gas segment"
    if PUB[sid] >= PUB["BF110"]:
        note += "; sales and EBIT exclude the coatings business, earnings per share include it as a discontinued operation"
    p = {"quarter": q, "fy": fy, "q": n, "published": PUB[sid], "source": sid, "release": f"released {D[sid][2]}",
         "release_time": "released the trading day before: public by that day's Xetra close", "raw": raw, "sales_b": round(sales[0] / 1000, 3),
         "sales_pct": rep, "og_pct": None, "ch_pct": growth(che) if che else None, "ebit_margin": round(m, 2), "ebit_margin_bp": round((m - m0) * 100, 1),
         "pretax_margin": round(t, 2), "pretax_margin_bp": round((t - t0) * 100, 1), "eps_q": eps[0], "eps_q_prior": eps[1],
         "shares_m": round(shares, 3), "shares_basis": basis, "lc_pct": round(rep - fx, 1) if fx is not None else rep,
         "lc_note": (f"sales {rep:+.1f}% as reported less {fx:+g} points of currencies" if fx is not None else
                     f"sales {rep:+.1f}% as reported: the report states the currency effect for the year only" if sid != "BF105" else
                     f"sales {rep:+.1f}% as reported: the release's table states no currency effect"),
         "factors_note": note, "next_print": nxt}
    PRINTS.append(p)
    NEW[q] = p
CH = lambda y: [NEW[f"Q{k} {y}"]["raw"]["ch_ebit_m"][0] for k in (1, 2, 3)]
for y_, s_ in ((2022, "BF92"), (2023, "BF99")):                         # the quarters are the annual report's
    assert CH(y_) == segment_quarters(s_, "Chemicals")[:6:2], (y_, CH(y_))
assert (sum(CH(2024)), sum(CH(2025))) == (615, 60)                      # and the nine months' sums
a, b = (next(p for p in PRINTS if p["source"] == s_) for s_ in ("BF105", "BF106"))
assert all(a["raw"][k] == b["raw"][k] for k in ("sales_m", "ebit_m", "pretax_m", "net_m")) and a["eps_q"] == b["eps_q"], "the report changes the release's Q4 2024"
RECAST, allp = {}, {**{p["quarter"]: p for p in F["prints"]}, **NEW}
for q, p in NEW.items():      # a year-ago figure a later report recast: listed, never carried back
    o = allp[f"{q[:2]} {p['fy'] - 1}"]
    for k in ("sales_m", "ebit_m", "pretax_m", "net_m", "ch_ebit_m"):
        if p["raw"][k][1] != o["raw"][k][0]:
            RECAST[f"{q} {k}"] = [o["raw"][k][0], p["raw"][k][1]]
F["prints"] += PRINTS

# ══ the annual vintages ══
SIX = g["SIX"]
CYC = g["CYC"]
DEMAND = {"BF84": "The development of our sales markets is one of the strongest|sources of opportunities and risks.",
          "BF92": "The development of our sales markets is one of the strongest|sources of opportunities and risks.",
          "BF99": "The development of our sales markets is one of the strongest|sources of opportunities and risks.",
          "BF106": "Opportunities and risks arise from the development of our sales markets.", "BF113": "Opportunities and risks arise from the development of our sales markets."}
EVW = {"BF84": "In the medium term, the transition from combustion|engines to electromobility will lead to a steady decline in demand.",
       "BF92": "In the medium term, the transition|from combustion engines to electromobility will lead to a steady|decline in demand.",
       "BF99": "In the medium term,|the transition from combustion engines to electromobility will lead|to a steady decline in demand.",
       "BF106": "In the medium term, the|transition from combustion engines to electromobility will lead to a steady decline in demand.",
       "BF113": "The transition from|combustion engines to electromobility will lead to a continuous medium- to long-term decline in demand."}
AIW = {"BF84": "Digitalization and artificial intelligence", "BF92": "using artificial intelligence for smart data", "BF99": "We use technologies|such as artificial intelligence, big data and the Internet of Things to|develop new business models", "BF106": "increase the use of|artificial intelligence (AI)", "BF113": "increase the use of|artificial intelligence (AI)"}
E_IN = {"BF84": "As an energy-intensive company, we take responsibility", "BF92": "As an energy-intensive company, we take responsibility", "BF99": "As an energy-intensive company, we take responsibility", "BF106": "BASF is an energy-intensive company", "BF113": "BASF is an energy-intensive company"}


def reads(sid):
    """The themes on the words of the annual report in force (sid)."""
    rep = D[sid][1]
    absent(sid, r"\bstreaming\b", r"cord.cutting", r"pay.?TV", r"\bstranded\b", r"unburnable", r"e.commerce", r"online.retail", r"crypto.?curren", r"blockchain", r"bitcoin")
    if sid == "BF113":
        column_quote(sid, "cloud-based software solution")
        cloud = f"the {rep} names the cloud once, as software BASF itself uses"
    else:
        absent(sid, r"\bcloud\b")
        cloud = f"the {rep} nowhere contains the word cloud"
    column_quote(sid, E_IN[sid])
    hold = "the shareholding in Wintershall Dea" if YEAR[sid] < 2024 else "the shareholdings in Harbour Energy and the rest of Wintershall Dea"
    r = {"CLOUD": f"read as out of scope: its registered scope names no chemicals business, and {cloud}",
         "ECOMMERCE": f"read as out of scope: BASF sells to industry, and the {rep} nowhere contains the word e-commerce",
         "STREAMING": f"read as out of scope: the {rep} names no television or streaming business",
         "ENERGY_TRANSITION": (f"read as touching only {hold}, outside sales: the {rep} speaks of climate policy as a cost of BASF's own energy-intensive production and "
                               "nowhere says that it strands oil and gas reserves, so the theme has no evidence here"),
         "EV": (f"read as touching one business, automotive catalysts in the Surface Technologies segment, whose decline the {rep} itself expects "
                f"('{column_quote(sid, EVW[sid])}'), beside battery materials as a growth field"),
         "CRYPTO": f"read as out of scope: BASF runs no payment, banking or exchange business, and the {rep} names no cryptocurrency"}
    absent(sid, r"ChatGPT", r"language model")
    r["GENAI"] = (f"read as out of scope: its registered scope names no chemicals business, and the {rep} names artificial intelligence only as a tool of BASF's own "
                  f"('{column_quote(sid, AIW[sid])}')")
    if YEAR[sid] >= 2022:
        absent(sid, r"GLP.1", r"obesity", r"semaglutide")
        r["GLP1"] = f"read as out of scope: BASF makes no food, beverage or medical device brands, and the {rep} names no obesity drug"
    return r


NORM = ("earnings per share under IFRS as BASF's reports print them; from 2017 from continuing operations, without the oil and gas business (2017 €5.84, €6.62 with it); "
        "2018 as restated without the construction chemicals business (€4.26); 2019 without the book gain on the deconsolidation of Wintershall (€2.72, €9.17 with it); "
        "2021 €6.05 (€6.01 with discontinued operations)")
ADJ = "also removes the amortization of intangible assets, which recurs"
EXN = {"2020": ("2020 is left out: a loss of €1.58 a share from continuing operations after impairments and restructuring, and BASF's adjusted figure (€3.21) " + ADJ, "BF79"),
       "2022": ("2022 is left out: a loss of €0.70 a share after €6.3 billion of impairments on Wintershall Dea, and BASF's adjusted figure (€6.96) " + ADJ, "BF92"),
       "2023": ("2023 is left out: €0.25 a share, a small part of the year's figure without its special items (€1,811 million before tax against €225 million of net income), and "
                "BASF's adjusted figure (€2.78) " + ADJ, "BF99"),
       "2024": ("2024 is left out: €1.45 a share, under half the year's figure without its special items (€1,488 million before tax, net of the gain on Wintershall Dea's assets, "
                "against €1,298 million of net income), and BASF's adjusted figure (€3.51) " + ADJ, "BF105")}
EPS = {"2017": 5.84, "2018": 4.26, "2019": 2.72, "2021": 6.05}
for s_ in ("BF84", "BF92", "BF99", "BF105"):
    quote(s_, "Adjusted earnings per share")
LINE = g["LINE"]
why = lambda sid: (f"'{CYC}' (BASF Report 2017); the {D[sid][1]} does not use the word for BASF's own business and names demand first among its operational risks: "
                   f"'{column_quote(sid, DEMAND[sid])}'")
for sid in ("BF84", "BF92", "BF99", "BF106"):
    absent(sid, "cyclical")
quote("BF113", "cyclical slowdown in the economy")                   # the Report 2025's only use of the word
third = lambda sid, n_: find(sid, "Sales to third parties", 2, SEG(sid, n_))
OUT_TXT = {2021: "918.5 million shares outstanding at the end of 2021, as a year before",
           2022: "893.9 million shares outstanding at the end of 2022 after buybacks, 918.5 million a year before",
           2023: "892.5 million shares outstanding at the end of 2023 after buybacks, 893.9 million a year before",
           2024: "892.5 million shares outstanding at the end of 2024, as a year before",
           2025: "884.3 million shares outstanding at the end of 2025 after buybacks, 892.5 million a year before"}


def vintage(sid, y, ar, gr, basis, line, sales, pre, ebit, tax, ch, growth_, dq, last=None, extra=(), rep=None, norm="", cash=True):
    """ar: the annual report whose words are in force; last: the year's EPS (None: the year is left out)."""
    ys = [str(k) for k in range(y - 9, y + 1)]
    base = T["BF99"] if y >= 2023 else T[ar]
    eps = {k: EPS.get(k, base["eps"].get(k)) for k in ys}
    if last is not None:
        eps[str(y)] = last
    exc = {k: {"note": EXN[k][0], "source": EXN[k][1]} for k in ys if k in EXN}
    eps = {k: v for k, v in eps.items() if k not in exc}
    s = sales[str(y)]
    assert set(eps) | set(exc) == set(sales) == set(ys) and None not in eps.values(), (sid, y)
    quote(*dq[:2])
    rep = rep or D[sid][1]
    sh = {k: v for k, v in ({**T["BF84"]["shares"], **T["BF92"]["shares"], **T["BF99"]["shares"], **SH}).items() if k in ys}
    if cash:
        s_ar = next(s__ for s__, v in YEAR.items() if v == y)
        cfo = find(s_ar, "Cash flows from operating activities", 2)[0]
        pay = find(s_ar, "Payments made for (?:property, plant and equipment and intangible assets|intangible assets and property, plant and equipment)", 2)[0]
        csh = find(s_ar, r"Cash and cash equivalents at the end of the year ?", 2)[0]
        assert pay < 0
        fcf_b, cash_b = round((cfo + pay) / 1000, 2), round(csh / 1000, 2)
        fnote = f"cash flows from operating activities €{cfo:,.0f}M less payments for property, plant and equipment and intangible assets €{-pay:,.0f}M"
    else:
        quote("BF104", "amounted to €748 million, compared with €2.7 billion in 2023")
        fcf_b, cash_b, fnote = 0.75, None, "free cash flow €748M as the release gives it"
    exn = "; ".join(v["note"] for v in exc.values())
    v = {"published": PUB[sid], "sources": [sid, *extra], "company": "BASF SE", "exchange": "Xetra", "listed_symbol": "BAS", "fy_label": f"FY{yy(y)}",
         "business_line": line, "eps_normalized": eps,
         "eps_as_reported": {k: (T["BF113"]["eps"] if y == 2025 else T["BF106"]["eps"] if y == 2024 else base["eps"])[k] for k in ys}, "excluded_years": exc,
         "revenue_eur_b": {k: round(v_ / 1000, 3) for k, v_ in sales.items()}, "revenue_label": "sales", "shares_m": sh,
         "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(pre / s * 100, 2),
         "prev_fy_pretax_margin_note": f"FY{yy(y)} income before income taxes €{pre:,.0f}M / sales €{s:,.0f}M ({rep})",
         "prev_fy_ebit_margin": round(ebit / s * 100, 2), "prev_fy_sales_growth": growth_, "prev_fy_og_pct": None, "prev_fy_ch_pct": ch,
         "tax_rate": round(tax / pre, 4), "tax_note": f"FY{yy(y)} income taxes €{tax:,.0f}M / €{pre:,.0f}M ({rep})", "fcf_label": f"FY{yy(y)}",
         "fcf_b": fcf_b, "fcf_note": fnote, "cash_b": cash_b, "dividend_annual": dq[2],
         "dividend_note": f"the FY{y} dividend proposed to the annual meeting ({D[dq[0]][1]})", "cash_return_text": OUT_TXT[y], "groups": gr, "groups_basis": basis,
         "why": why(ar), "pe_window_start": None, "normalization": NORM + norm + (f"; {exn}" if exn else ""), "theme_reads": reads(ar),
         "ev_watch": {"doc": D[ar][1], "quote": column_quote(ar, EVW[ar])}}
    return v


grp = lambda rows: (lambda gr: sorted(gr[:-1], key=lambda x: -x[1]) + gr[-1:])([[n_, round(v[0] / 1000, 3), pct(*v) if v[1] else None] for n_, v in rows])
total = lambda rows, s: abs(sum(v[0] for _, v in rows) - s) <= 3
V = []
for sid, y, dq in (("BF84", 2021, ("BF84", "Proposed dividend of €3.40 per share", 3.40)), ("BF92", 2022, ("BF92", "Proposed dividend of €3.40 per share", 3.40)),
                   ("BF99", 2023, ("BF99", "Proposed dividend of €3.40 per share", 3.40)), ("BF105", 2024, ("BF104", "Proposed dividend for 2024: €2.25 per share", 2.25)),
                   ("BF106", 2024, ("BF106", "dividend of €2.25 per share", 2.25))):
    ar = "BF99" if sid == "BF105" else sid
    if sid == "BF105":
        rows = [(n_, find(sid, n_, 2, r"^\s*Full year \(Million €\)")) for n_ in (*SIX, "Other")]
        s, s0 = find(sid, "Sales", 5, "Important Figures 2024")[3:5]
        ebit, pre, aft = (find(sid, k, 4, "Important Figures 2024") for k in ("EBIT", PRE, "Income after taxes"))
        ebit, pre, tax, ch = ebit[3], pre[3], pre[3] - aft[3], None
        sales = dict(T["BF106"]["sales"])
    else:
        n_oth = [(n_, third(sid, n_)) for n_ in (*SIX,)]
        s, s0 = T[sid]["sales"][str(y)], T[sid]["sales"][str(y - 1)]
        rows = n_oth + [("Other", [round(s - sum(v[0] for _, v in n_oth)), round(s0 - sum(v[1] for _, v in n_oth))])]
        ebit, pre = quarters(sid, EB(sid))[4], quarters(sid, PRE)[4]
        tax = pre - quarters(sid, "Income after taxes" + (" from continuing operations" if y < 2023 else ""))[4]
        assert tax == {2021: 1430, 2022: 1581, 2023: 1041, 2024: 616}[y], (sid, tax)      # the statements of income print the same
        ch = growth(find(sid, E1, 2, r"Segment data – Chemicals"))
        sales = dict(T[sid]["sales"])
    assert total(rows, s) and sales[str(y)] == s, (sid, rows, s)
    ex = {"BF84": ("BF71", "BF65", "BF59"), "BF92": ("BF84", "BF71", "BF65", "BF59"), "BF99": ("BF84", "BF71", "BF65", "BF59"),
          "BF105": ("BF104", "BF99", "BF84", "BF71", "BF65", "BF59"), "BF106": ("BF99", "BF84", "BF71", "BF65", "BF59")}[sid]
    V.append(vintage(sid, y, ar, grp(rows), f"FY{yy(y)} sales by segment ({D[sid][1] if sid != 'BF105' else 'BASF Important Figures 2024'})", LINE, sales, pre, ebit, tax, ch,
                     pct(s, s0), dq, last=6.05 if y == 2021 else None, extra=ex, cash=sid != "BF105"))
# 2024 restated in the Q3 2025 statement: without the coatings business; growth rates stay as first reported (the 2012 and 2017 reading)
FULL = lambda lab: find("BF110", lab, 10, r"^\s*Restated figures for 2024")[8]
r_s, r_e, r_p = FULL("Sales"), FULL(r"Income from operations \(EBIT\)"), FULL(PRE)
r_c = find("BF110", "continuing operations", 10, r"^\s*Restated figures for 2024")[8]
r_st = find("BF110", "Sales to third parties", 10, r"^\s*Restated figures for 2024")[8]
r_is = find("BF111", "Sales to third parties", 10, r"Segment data – Industrial Solutions")[8]
assert (r_s, r_e, r_p, r_c, r_st, r_is) == (61444, 1810, 1861, 1288, 8055, 9223), (r_s, r_e, r_p, r_c, r_st, r_is)
rows = [(n_, [{"Surface Technologies": r_st, "Industrial Solutions": r_is}.get(n_, third("BF106", n_)[0]), None]) for n_ in SIX]
rows.append(("Other", [r_s - sum(v[0] for _, v in rows), None]))
assert rows[-1][1][0] == 3291, rows
v4 = V[-1]
V.append(vintage("BF110", 2024, "BF106", grp(rows), "FY24 sales by segment without coatings (BASF's restated figures for 2024; Other is the remainder)",
                 LINE + "; most of coatings as a discontinued operation", {**T["BF106"]["sales"], "2024": r_s}, r_p, r_e, r_p - r_c, v4["prev_fy_ch_pct"], v4["prev_fy_sales_growth"],
                 ("BF106", "dividend of €2.25 per share", 2.25), extra=("BF111", "BF106", "BF99", "BF84", "BF71", "BF65", "BF59"),
                 norm="; 2024 sales and income restated without the coatings business"))
# the Report 2025
sid, y = "BF113", 2025
n_oth = [(n_, third(sid, n_)) for n_ in SIX]
s, s0 = T[sid]["sales"]["2025"], quarters(sid, "Sales", 1)[4]
assert s0 == r_s
rows = n_oth + [("Other", [round(s - sum(v[0] for _, v in n_oth)), round(s0 - sum(v[1] for _, v in n_oth))])]
pre, cont = quarters(sid, PRE)[4], quarters(sid, "Income after taxes from continuing operations")[4]
V.append(vintage(sid, y, sid, grp(rows), "FY25 sales by segment (BASF Report 2025)", LINE + "; most of coatings as a discontinued operation",
                 {**{k: v for k, v in T["BF106"]["sales"].items() if k != "2015"}, "2024": r_s, "2025": s}, pre, quarters(sid, "EBIT")[4], pre - cont,
                 growth(find(sid, E1, 2, r"Segment data – Chemicals")), pct(s, s0), (sid, "The proposed dividend1 for the 2025 business year is consequently €2.25 per share", 2.25), last=1.63,
                 extra=("BF110", "BF99", "BF84", "BF71", "BF65", "BF59"),
                 norm="; 2025 €1.63 without the coatings business (€1.82 with it), 2024 sales restated on the same basis"))
F["history_vintages"] += V

# ══ outlooks ══
BASE_S = {2022: T["BF84"]["sales"]["2021"], 2023: T["BF92"]["sales"]["2022"], 2024: T["BF99"]["sales"]["2023"], 2025: r_s, 2026: T["BF113"]["sales"]["2025"]}
g["BASE_S"].update(BASE_S)
g["MONTH"].update({"02": "February"})
g["is_rel"] = lambda s_: D[s_][0].startswith("BASF_Release")
G = g["G"]
F["guides"] += [
    G(2022, "BF84", "We expect global economic growth to be somewhat more moderate in 2022 following the very strong recovery in 2021.", (74.0, 77.0), "Forecast sales of between €74 billion and €77 billion", "between"),
    G(2022, "BF85", "The BASF Group’s operating business performed better than in the first quarter of 2021."),
    G(2022, "BF86", "We are maintaining the sales and earnings forecast for the|BASF Group made in the BASF Report 2021", (74.0, 77.0), "Sales of between €74 billion and €77 billion", "between"),
    G(2022, "BF87", "The forecast published by the BASF Group for the 2022 business year remains unchanged for the time being."),
    G(2022, "BF88", "Based on the very positive business development in the first half of|2022 and the above assumptions, the forecast for the BASF Group|for the 2022 business year was adjusted", (86.0, 89.0), "Sales growth to between €86 billion and €89 billion", "between"),
    G(2022, "BF89", "The outlook published by the BASF Group for the 2022 business year in July remains unchanged."),
    G(2022, "BF90", "Despite the significant weakening of the economic environment in|the third quarter of 2022, the BASF Group’s forecast for the 2022|business year published in the Half-Year Financial Report 2022|remains unchanged", (86.0, 89.0),
      "Sales of between €86 billion and €89 billion", "between"),
    G(2022, "BF91", "The increase in sales was mainly driven by higher prices and positive currency effects.", 87.327, "Expected sales of €87,327 million", "preliminary"),
    G(2023, "BF92", "demand, which is why we only expect moderate growth for the global economy in 2023.", (84.0, 87.0), "Sales of between €84 billion and €87 billion", "between"),
    G(2023, "BF93", "This was mainly driven by considerably lower volumes."),
    G(2023, "BF94", "The development of the global economy is still subject to great|uncertainty.", (84.0, 87.0), "Sales of between €84 billion and €87 billion", "between"),
    G(2023, "BF95", "With this, BASF also expects a weaker sales and earnings development than previously forecast and adjusts its outlook for the full-year 2023.", (73.0, 76.0),
      "The company now anticipates sales of between €73 billion and €76 billion in 2023", "between"),
    G(2023, "BF96", "Based on the adjusted expectations for further development in the|second half of the year, the forecast for the BASF Group for the|2023 business year was adjusted", (73.0, 76.0), "Sales of between €73 billion and €76 billion", "between"),
    G(2023, "BF97", "There was still very little momentum in the global economy in the|third quarter of 2023.", (73.0, 76.0), "Sales of between €73 billion and €76 billion", "between"),
    G(2023, "BF98", "The decrease compared with the prior year is due to sales-related lower margins, which could not be offset by the achieved fixed cost reduction.", 68.902,
      "Expected BASF Group sales for the full year 2023 of €68,902 million", "preliminary"),
    G(2024, "BF99", "We expect the weakness in global economic momentum from 2023|to continue in the first half of 2024."),
    G(2024, "BF100", "The development of the global economy is still subject to great|uncertainty."),
    G(2024, "BF101", "The BASF Group’s forecast for the 2024 business year published|in the BASF Report 2023 also remains unchanged"),
    G(2024, "BF102", "The BASF Group’s forecast for the 2024 business year published in the BASF Report 2023 also remains|unchanged"),
    G(2024, "BF103", "While volumes slightly increased, sales prices declined but showed a steady price recovery throughout 2024 compared with the respective quarter of the previous year.",
      65.3, "sales for the full year 2024 are expected to be €65.3 billion", "preliminary"),
    G(2025, "BF104", "All segments, with the exception of Chemicals, are likely to contribute to the increase in earnings."),
    G(2025, "BF106", "Our forecast for the BASF Group and segments for 2025 is based on the assumption that a moderate|recovery in demand for goods will support the growth in gross "
                     "domestic product and industrial|production."),
    G(2025, "BF107", "A reliable quantification of the impact on the global economy is not possible at this time."),
    G(2025, "BF108", "BASF expects earnings development to be weaker than previously forecast and adjusts its outlook for the full-year 2025."),
    G(2025, "BF109", "Due to ongoing macroeconomic and geopolitical uncertainties, BASF has adjusted its assumptions for|the full year 2025."),
    G(2025, "BF110", "Given the major uncertainties relating to future economic development, BASF maintains its previous|assumptions regarding the global economic environment in 2025 unchanged"),
    G(2025, "BF112", "While volumes increased slightly in 2025, negative currency effects and slightly lower prices burdened sales development.", 59.7,
      "sales for the full year 2025 are expected to be €59.7 billion", "preliminary"),
    G(2026, "BF113", "Against this background, we expect more subdued development of the global economy as well as|industrial and chemical production in 2026."),
    G(2026, "BF114", "Given the high level of uncertainty about how the conflict in the Middle East will play out, BASF is not|changing its assumptions at this time regarding the global "
                     "economic environment in 2026"),
    G(2026, "BF115", "In light of the better-than-expected business development, BASF is increasing its full-year 2026 outlook for EBITDA before special items."),
    G(2026, "BF116", "The development of the global economy and regional chemical markets in the second half of 2026|remains highly uncertain."),
    G(2026, "BF117", "Given the continuing uncertainty surrounding further geopolitical and global economic developments, we|maintain the macroeconomic assumptions published in the Half-Year Financial Report 2026"),
]

DOC = ("BASF (Xetra: BAS) 2022-2026, appended by retro/generators/bas/gen_bas_2022.py from BASF's own reports and twelve of its releases "
       "(retro/README.md, 'BAS 2022-2026'). Method r2. The 2008-2021 facts are unchanged. Do not edit by hand.")
docs = [k for k in F if k.startswith("_doc")]
F = {**{k: F[k] for k in docs}, "_doc_2022_2026": DOC, **{k: v for k, v in F.items() if k not in docs}}
B = json.loads(g["out"])      # nothing before this range changed
for k, v in B.items():
    if isinstance(v, list):
        assert F[k][:len(v)] == v, k
    elif k == "sources":
        assert {s_: F[k][s_] for s_ in v} == v, k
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
    for p in PRINTS:
        print(p["quarter"], p["published"], p["sales_pct"], p["lc_pct"], p["raw"]["ch_ebit_m"], p["ch_pct"], p["ebit_margin_bp"], p["pretax_margin_bp"], p["eps_q"], p["shares_m"], p["factors_note"][:75])
    print("year-ago figures recast:", RECAST)
    print(json.dumps(TEST))
    for v in V:
        print(v["fy_label"], v["published"], v["fcf_b"], v["cash_b"], v["tax_rate"], v["prev_fy_pretax_margin"], v["prev_fy_sales_growth"], v["prev_fy_ch_pct"], v["dividend_annual"], v["eps_normalized"], v["groups"])
    for x in F["guides"][len(B["guides"]):]:
        print(x["fy"], x["published"], x["doc"], x.get("sales_range_growth"), x.get("sales_growth"))
