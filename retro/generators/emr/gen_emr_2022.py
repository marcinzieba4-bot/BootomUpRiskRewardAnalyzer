#!/usr/bin/env python3
"""
Extend retro/facts/EMR.json (Emerson Electric Co., NYSE: EMR, CIK 32604) with 2022-2026, asserting every 2008-2021 fact unchanged
(retro/README.md, "EMR 2022-2026"). The readers and the older 10-Ks' tables are the code of the four earlier generators, taken from their source.

    (the 10-Ks of FY1999-FY2021 and the releases the earlier generators name into DIR, with their commands)
    python3 retro/tools/edgar.py fetch 32604 DIR --from 2022-02-01 --to 2026-12-18 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/emr/gen_emr_2022.py DIR       # -> retro/facts/EMR.json, DIR/checklist_emr_2022.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_emr_2022.json

The sheet is read as it stands and cut at 2021-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_emr_2018.py writes. To rebuild from
nothing, run the four earlier generators, then this file. Every figure is read from its own row by label. Asserted: the segments less eliminations add to
net sales; every line of each statement adds to pre-tax earnings; each year-ago quarter's sales and costs equal that quarter's own release (or the recast of
fiscal 2022 in the Q1 FY2023 release), and its pre-tax earnings and EPS too, but in the five quarters a later recast moves; the third quarter's year to date
and the fourth quarter add to the year; the pre-tax margins equal the ones the releases print; each full year agrees between the release and the 10-K.

EPS is reported diluted EPS from continuing operations from fiscal 2022: the company's adjusted figure also leaves out the amortization of intangibles,
which recurs (SYK 2014, HON 2024). The pre-tax margins are the reported ones too. 2021 stays at the company's $4.10 (the reading of 2012, 2013 and 2015:
the continuing figure holds the charges, and none without both is printed). Fiscal 2022 is on continuing operations from the release that first prints it so.
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src, _s10, _s14, _s18 = (open(os.path.join(HERE, f), encoding="utf-8").read() for f in ("gen_emr.py", "gen_emr_2010.py", "gen_emr_2014.py", "gen_emr_2018.py"))


def _run(src, a, b, name):
    exec(compile(src[src.index(a):src.index(b)], os.path.join(HERE, name), "exec"), globals())


RANGE_START, RANGE_END = "2022-01-01", "2026-12-18"
BASE_SHA = "96c0389fe508ad1aee3729cc0ca82039415f3f4b8f3316c8db29df80b53855e5"
_run(_src, "import datetime as dt", "FILE, TXT, ROWS, CHECK", "gen_emr.py")
_run(_s10, "R8 = \"results (8-K)\"", "SRC.update(NEW)", "gen_emr_2010.py")      # the 2010-2013 sources
SRC.update(NEW)
_run(_s14, "NEW = {\n    \"EM53\"", "SRC.update(NEW)\n_run(_src", "gen_emr_2014.py")      # the 2014-2017 sources
SRC.update(NEW)
_run(_s18, "NEW = {\n    \"EM81\"", "SRC.update(NEW)\n_run(_src", "gen_emr_2018.py")      # the 2018-2021 sources
SRC.update(NEW)
OLD = set(SRC)
NEW = {
    "EM107": ("0000032604-22-000003", "eightk", f"Q1 FY2022 {R8}", "the Q1 FY2022 print, the FY2022 and Q2 FY2022 guides; orders"),
    "EM108": ("0000032604-22-000025", "eightk", f"Q2 FY2022 {R8}", "the Q2 FY2022 print, the FY2022 and Q3 FY2022 guides; orders; the agreed sale of Therm-O-Disc"),
    "EM109": ("0000950103-22-008512", "eightk", "AspenTech transaction completed (8-K)", "the completed AspenTech transaction (display only)"),
    "EM110": ("0000950103-22-013742", "eightk", "InSinkErator sale agreement (8-K)", "the agreed sale of InSinkErator (display only)"),
    "EM111": ("0000032604-22-000032", "eightk", f"Q3 FY2022 {R8}", "the Q3 FY2022 print and the FY2022 guide; orders"),
    "EM112": ("0000950103-22-018712", "eightk", f"Q4 and full-year FY2022 {R8}", "the Q4 FY2022 print, FY2022 from continuing operations, the FY2023 and Q1 FY2023 guides, the $0.52 dividend; orders; the agreed sale of a majority of Climate Technologies"),
    "EM113": ("0000032604-22-000041", "tenk", "FY2022 Form 10-K", "the FY2022 history vintage: FY2020-FY2022; the business and risk sentences; the FY2023 outlook"),
    "EM114": ("0000032604-22-000045", "eightk", "Fiscal 2021 and 2022 from continuing operations and by the new segments (8-K)", "FY2021 net sales and FY2022 on continuing operations and the segments of fiscal 2023"),
    "EM115": ("0000032604-23-000007", "eightk", f"Q1 FY2023 {R8}", "the Q1 FY2023 print, the FY2023 and Q2 FY2023 guides; orders; the proposal for National Instruments"),
    "EM116": ("0000950103-23-005624", "eightk", "Q2 FY2023 guidance reaffirmed (8-K)", "the Q2 FY2023 guide reaffirmed in numbers"),
    "EM117": ("0000950103-23-005685", "eightk", "National Instruments merger agreement (8-K)", "the agreed purchase of National Instruments (display only)"),
    "EM118": ("0001193125-23-133091", "eightk", f"Q2 FY2023 {R8}", "the Q2 FY2023 print, the FY2023 and Q3 FY2023 guides; orders"),
    "EM119": ("0000950103-23-008357", "eightk", "Sale of a majority of Climate Technologies completed (8-K)", "the completed sale of a majority of Climate Technologies (display only)"),
    "EM120": ("0000032604-23-000034", "eightk", f"Q3 FY2023 {R8}", "the Q3 FY2023 print and the FY2023 guide; orders"),
    "EM121": ("0000950103-23-014830", "eightk", "National Instruments purchase completed (8-K)", "the completed purchase of National Instruments (display only)"),
    "EM122": ("0000032604-23-000039", "eightk", f"Q4 and full-year FY2023 {R8}", "the Q4 FY2023 print, the FY2023 figures, the FY2024 and Q1 FY2024 guides, the $0.525 dividend; orders"),
    "EM123": ("0000032604-23-000044", "tenk", "FY2023 Form 10-K", "the FY2023 history vintage: FY2021-FY2023; the business and risk sentences; the FY2024 outlook"),
    "EM124": ("0000032604-24-000004", "eightk", f"Q1 FY2024 {R8}", "the Q1 FY2024 print, the FY2024 and Q2 FY2024 guides; orders"),
    "EM125": ("0000032604-24-000021", "eightk", f"Q2 FY2024 {R8}", "the Q2 FY2024 print, the FY2024 and Q3 FY2024 guides; orders"),
    "EM126": ("0000950103-24-008002", "eightk", "Copeland exit agreements (8-K)", "the agreed sale of the rest of Copeland (display only)"),
    "EM127": ("0000032604-24-000035", "eightk", f"Q3 FY2024 {R8}", "the Q3 FY2024 print and the FY2024 guide; orders"),
    "EM128": ("0000950103-24-015969", "eightk", f"Q4 and full-year FY2024 {R8}", "the Q4 FY2024 print, the FY2024 figures, FY2023 EPS without the Copeland equity losses, the FY2025 and Q1 FY2025 guides, the $0.5275 dividend; orders"),
    "EM129": ("0000950103-24-015970", "eightk", "AspenTech proposal and Safety & Productivity review (8-K)", "the proposal for the rest of AspenTech and the review of a segment (display only)"),
    "EM130": ("0000032604-24-000041", "tenk", "FY2024 Form 10-K", "the FY2024 history vintage: FY2022-FY2024; the business and risk sentences; the FY2025 outlook"),
    "EM131": ("0000950103-25-000884", "eightk", "AspenTech merger agreement (8-K)", "the agreed purchase of the rest of AspenTech (display only)"),
    "EM132": ("0000032604-25-000011", "eightk", f"Q1 FY2025 {R8}", "the Q1 FY2025 print, the FY2025 and Q2 FY2025 guides; orders"),
    "EM133": ("0001140361-25-008247", "eightk", "AspenTech purchase completed (8-K)", "the completed purchase of the rest of AspenTech (display only)"),
    "EM134": ("0000032604-25-000061", "eightk", f"Q2 FY2025 {R8}", "the Q2 FY2025 print, the FY2025 and Q3 FY2025 guides; orders; Safety & Productivity retained"),
    "EM135": ("0000032604-25-000075", "eightk", f"Q3 FY2025 {R8}", "the Q3 FY2025 print, the FY2025 and Q4 FY2025 guides; orders"),
    "EM136": ("0000032604-25-000079", "eightk", f"Q4 and full-year FY2025 {R8}", "the Q4 FY2025 print, the FY2025 figures, the FY2026 and Q1 FY2026 guides, the $0.555 dividend; orders"),
    "EM137": ("0000032604-25-000087", "tenk", "FY2025 Form 10-K", "the FY2025 history vintage: FY2023-FY2025; the business and risk sentences; the FY2026 outlook"),
    "EM138": ("0000032604-25-000094", "eightk", "Fiscal 2021 to 2025 by the new segments (8-K)", "FY2025 sales by the segments of fiscal 2026"),
    "EM139": ("0000032604-26-000006", "eightk", f"Q1 FY2026 {R8}", "the Q1 FY2026 print, the FY2026 and Q2 FY2026 guides; orders"),
    "EM140": ("0000032604-26-000034", "eightk", f"Q2 FY2026 {R8}", "the Q2 FY2026 print, the FY2026 and Q3 FY2026 guides; orders"),
    "EM141": ("0000032604-26-000042", "eightk", f"Q3 FY2026 {R8}", "the Q3 FY2026 print, the FY2026 and Q4 FY2026 guides; orders"),
    "EM142": ("0000032604-26-000047", "eightk", "Pension accounting change and recast figures (8-K)", "FY2024 and FY2025 EPS under mark-to-market pension accounting"),
    "EM143": ("0000032604-26-000049", "eightk", f"Q4 and full-year FY2026 {R8}", "the Q4 FY2026 print, the FY2026 figures, the FY2027 and Q1 FY2027 guides, the $0.595 dividend; orders"),
    "EM144": ("0000032604-26-000054", "tenk", "FY2026 Form 10-K", "the FY2026 history vintage: FY2024-FY2026; the business and risk sentences; the FY2027 outlook"),
}
SRC.update(NEW)
_run(_src, "FILE, TXT, ROWS, CHECK", "# one-off test", "gen_emr.py")
_load = load
BODY = ("EM69x", "EM80x", "EM86x", "EM93x", "EM99x", "EM106x", "EM113x", "EM123x", "EM130x", "EM137x", "EM144x")      # the 10-Ks without an exhibit 13
_run(_s18, "def load(doc):", "# ── the 2008-2017 sheet ──", "gen_emr_2018.py")

# ── the 2008-2021 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
LISTS = ("history_vintages", "recasts", "prints", "guides", "notes", "dividends", "events", "company_names", "splits")
for k in LISTS:
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2021 fact differs from gen_emr_2018.py's sheet"
assert {k: v for k, v in SOURCES.items() if k in OLD} == sheet["sources"]
assert all(RANGE_START <= pub(k) <= RANGE_END for k in NEW), [k for k in NEW if not RANGE_START <= pub(k) <= RANGE_END]
sheet["sources"] = SOURCES
seen = [pub(s) for s in NEW]
assert seen == sorted(seen)

# ── the 10-Ks: 2010-2021 by the earlier generators' own code, then 2022-2026 ──
_run(_s10, "NK = {\"EM37\": 2010", "STM = {}", "gen_emr_2010.py")
_run(_s14, "NK10, NK = NK,", "CHECK.clear()", "gen_emr_2014.py")
_run(_s18, "NK = {\"EM86\": 2018", "WI, WC = ", "gen_emr_2018.py")
CHECK.clear()                                                       # the older filings are on the earlier checklists
m = lambda x, s: x / s * 100
NK = {"EM113": 2022, "EM123": 2023, "EM130": 2024, "EM137": 2025, "EM144": 2026}
S22 = ["Automation Solutions", "AspenTech", "Climate Technologies", "Tools & Home Products"]
S23 = ["Final Control", "Measurement & Analytical", "Discrete Automation", "Safety & Productivity", "Control Systems & Software", "AspenTech"]
S24 = S23[:5] + ["Test & Measurement", "AspenTech"]
S25 = S24[:6]
S26 = ["Control Systems & Software", "Test & Measurement", "Sensors", "Final Control", "Safety & Productivity"]
SEG10K = {"EM113": S22, "EM123": S23, "EM130": S24, "EM137": S25, "EM144": S26}


def deductions(doc, a, n):
    """The statement from its row of net sales (at line a): every line to pre-tax earnings, n columns; the lines must add."""
    d, lines = {}, []
    for line in ROWS[doc][a:a + 16]:
        r = [norm(c) for c in line.split(" | ")]
        v = [c for c in r[1:] if is_num(c)]
        if len(v) < n:
            continue
        v = [num(c) for c in v[:n]]
        need(doc, line)
        if re.fullmatch(r"Net [Ss]ales", r[0]):
            d["sales"] = v
        elif re.fullmatch(r"Earnings (?:from continuing operations )?before income taxes", r[0]):
            d["pt"] = v
            break
        else:
            lines.append((r[0], v))
    for i in range(n):
        assert abs(d["sales"][i] - sum(v[i] for _, v in lines) - d["pt"][i]) <= 1, (doc, a, i, "the statement's lines")
    one = lambda pat: next(v for l, v in lines if re.fullmatch(pat, l))
    d["cogs"], d["sga"] = one("Cost of sales"), one("SG&A expenses|Selling, general and administrative expenses")
    d["gain"] = next((v for l, v in lines if l == "Gain on subordinated interest"), [0.0] * n)
    return d


for sid, last in NK.items():
    ys = range(last - 2, last + 1)
    SH[sid] = dict(zip(ys, row(sec(sid, r"^Basic earnings per common share consider only"), "Diluted shares outstanding", 3)))
    s = sec(sid, r"^Consolidated Statements of Earnings$")
    s = (s[0], s[1], s[1] + 40)
    a = next(i for i in range(s[1], s[2]) if ROWS[sid][i].startswith("Net sales |"))
    d = deductions(sid, a, 3)
    d["tax"] = row(s, "Income taxes", 3)
    d["ni"] = row(s, "Net earnings common stockholders", 3) if last == 2022 else row(s, "Earnings from continuing operations", 3, r"^Earnings common stockholders:")
    e = row(s, "Diluted", 3, r"^Earnings per share:") if last == 2022 else row(s, "Earnings from continuing operations", 3, r"^Diluted earnings per share common stockholders:")
    o = sec(sid, r"^Other deductions, net are summarized below")
    d["rs"] = row((o[0], o[1], o[1] + 9), "Restructuring costs", 3)
    assert not re.search("selected financial data", TXT[load(sid)], re.I)      # the three years of its statement (the ACN rule)
    FIVE[sid] = {y: dict(sales=d["sales"][i], eps=e[i]) for i, y in enumerate(ys)}
    for i, y in enumerate(ys):
        STM.setdefault(sid, {})[y] = {k: v[i] for k, v in d.items()}
TEN_K.update(NK)
ORDER[:0] = list(NK)[::-1]
SHORD[:0] = list(NK)[::-1]
_run(_s18, "WI, WC = ", "need(\"EM85\"", "gen_emr_2018.py")        # the company's own figures of 2012 to 2021
CO.update(NEWCO)
WX = "from continuing operations, without Climate Technologies, InSinkErator and Therm-O-Disc"
need("EM112", "Earnings Per Share | $1.50 | $1.25 | $5.41 | $3.16"), need("EM112", "Net Sales | $4,473M | $3,156M | $19,629M | $13,804M")
need("EM112", "Following the announcement of its Climate Technologies divestiture, Emerson will report financial results for Climate Technologies, InSinkErator and Therm-O-Disc as discontinued operations for all periods presented, beginning in 2023.")
assert not re.search(r"continuing operations \| ", TXT["EM113"], re.I) and STM["EM113"][2022]["sales"] == 19629 and FIVE["EM113"][2022]["eps"] == 5.41      # the 10-K prints no continuing column

# one-off test (the AAPL FY2002 rule and its mirror) on every year kept: the listed items, before tax, against the year's income from continuing operations
ONE_OFF = {k: (v["source"], v["item_m"], v["income_m"], v["note"]) for k, v in sheet["history_vintages"][-1]["one_off_test"].items()}
need("EM112", "Gain on subordinated interest | — | (453)"), need("EM114", "Earnings from continuing operations | 1,414 | 1,886")
need("EM122", "Gain on subordinated interest | — | (161) | (453) | (161)")
for t in ("Restructuring and related costs | 92 | 244", "Amortization of acquisition-related inventory step-up | — | 231", "Loss on Copeland note receivable | — | 279"):
    need("EM128", t)
need("EM142", "Acquisition/divestiture fees and related costs | 22 | 168 | 44 | 45 | 277 | 220"), need("EM142", "Restructuring and related costs | 13 | 27 | 41 | 81 | 162 | 244")
need("EM143", "Restructuring and related costs | 162 | 227"), need("EM143", "Acquisition/divestiture fees and related costs | 277 | 84")
TEST = {"2022": ("EM112", 453, 1886, "the gain on a subordinated interest, before tax (more than after it)"),
        "2023": ("EM123", 161, 2152, "the gain on a subordinated interest, before tax (more than after it)"),
        "2024": ("EM130", -(244 + 231 + 279), 1618, "restructuring, the inventory step-up and the loss on the Copeland note, before tax (more than after it)"),
        "2025": ("EM137", -162, 2285, "restructuring and related costs, before tax (more than after it)"),
        "2026": ("EM144", -(227 + 84), 2691, "restructuring and acquisition costs, before tax (more than after it)")}
for y, (_, c, i, _) in [*ONE_OFF.items(), *TEST.items()]:
    assert 0.5 < i / (i - c) < 2, y
assert 0.5 < 1618 / (1618 + 244 + 231 + 279 + 220 + 48 - 79)        # 2024 with every listed charge, all before tax
assert [STM[s][y]["ni"] for s, y in (("EM123", 2022), ("EM123", 2023), ("EM130", 2024), ("EM137", 2025), ("EM144", 2026))] == [1886, 2152, 1618, 2285, 2691]

# ── prints ──
# quarter, source, segments, underlying growth and its sentence or row, the release's sentence on its markets or on what comes next
PRINTS = [
    ("Q1 FY22", "EM107", S22, 8, "First quarter Net Sales and Underlying Sales were up 8 percent.",
     "Despite ongoing supply chain constraints and challenges related to the COVID-19 pandemic, we continue to see strong demand in both of our platforms resulting in increased sales and updated earnings expectations for the year."),
    ("Q2 FY22", "EM108", S22, 10, "Second quarter Net Sales were up 8 percent and Underlying Sales were up 10 percent.",
     "Despite ongoing uncertainty, our strong performance gives us confidence to increase our 2022 full year outlook."),
    ("Q3 FY22", "EM111", S22, 7, "Third quarter net sales were up 7 percent and underlying sales were up 7 percent.",
     "The strength in demand and continued growth in backlog provides confidence to execute our plan despite COVID-19 lockdowns in China and continued global supply chain constraints, specifically with electronic components, which impacted our sales conversion this quarter."),
    ("Q4 FY22", "EM112", S22, 12, "Fourth quarter net sales were up 8 percent and underlying sales were up 12 percent.",
     "Continued strength in automation demand and our robust backlog give us confidence in our 2023 sales guidance."),
    ("Q1 FY23", "EM115", S23, 6, "Net sales were up 7 percent for the quarter and underlying sales were up 6 percent.",
     "Continued operational performance gives us confidence to reiterate our 2023 underlying sales and adjusted EPS outlook, overcoming the impact of higher than expected stock compensation expense."),
    ("Q2 FY23", "EM118", S23, 14, "Underlying Sales2 | 14%", "Underlying sales growth, operational leverage and earnings exceeded our expectations, a testament to the strength of our people, technology, and the Emerson Management System."),
    ("Q3 FY23", "EM120", S23, 14, "Underlying Sales2 | 14%",
     "Our performance over the last nine months demonstrates the strength of our technology and the strategic benefits of our exposure to attractive end-markets."),
    ("Q4 FY23", "EM122", S23, 5, "Underlying Sales2 | 5% | 10%",
     "This momentum and our continued focus on execution, leading technology and resilient end-markets provides confidence in our guidance for fiscal 2024."),
    ("Q1 FY24", "EM124", S24, 10, "Underlying Sales3 | 10%", "Our strong start to the year, continued focus on execution, and resilient process and hybrid demand provide the confidence to update our 2024 outlook."),
    ("Q2 FY24", "EM125", S24, 8, "Underlying Sales3 | 8%", "Underlying orders met our low-single-digit growth expectations for the first half of fiscal 2024, supported by process and hybrid end markets."),
    ("Q3 FY24", "EM127", S24, 3, "Underlying Sales3 | 3%", "Demand in process and hybrid markets, led by a constructive capex cycle, continues to meet expectations."),
    ("Q4 FY24", "EM128", S24, 4, "Underlying Sales3 | 4% | 6%", "Emerson's leading technology, alignment with secular trends and customer focus provide confidence for continued momentum in fiscal 2025."),
    ("Q1 FY25", "EM132", S24, 2, "Underlying Sales3 | 2%",
     "We reiterate our guide for underlying sales, earnings per share and cash flow driven by resilient demand in process and hybrid markets, expected second half discrete recovery and our proven ability to execute."),
    ("Q2 FY25", "EM134", S25, 2, "Underlying Sales3 | 2%", "Our superior first half performance and ability to navigate the tariff environment give us the confidence to update our 2025 outlook."),
    ("Q3 FY25", "EM135", S25, 3, "Underlying Sales3 | 3%",
     "We are experiencing positive momentum in key end markets, and our team's ability to execute in this dynamic environment demonstrates the resilience of our business model and our operational excellence."),
    ("Q4 FY25", "EM136", S25, 4, "Underlying Sales3 | 4% | 3%",
     "These trends have driven mid-single-digit underlying orders growth for three consecutive quarters, supporting our sales expectations for 2026 and beyond."),
    ("Q1 FY26", "EM139", S26, 2, "Underlying Sales2 | 2%",
     "We delivered a fourth consecutive quarter of strong underlying orders growth, and we are experiencing robust demand for our automation technology, led by Software & Systems, with strength in North America, India and the Middle East & Africa."),
    ("Q2 FY26", "EM140", S26, 0.5, "Underlying Sales2 | 0.5%",
     "As we look ahead, 2026 continues to develop largely as expected with a strong second half, supported by orders momentum and a robust backlog."),
    ("Q3 FY26", "EM141", S26, 6, "Underlying Sales3 | 6%",
     "Secular tailwinds continue to support sustained investment in our growth verticals and provide a solid foundation as we finish 2026 and look ahead to 2027."),
    ("Q4 FY26", "EM143", S26, 7, "Underlying Sales3 | 7% | 4%", "We have confidence in our 2027 plans given our robust backlog and favorable demand trends in our growth verticals."),
]
# the year-ago quarters whose pre-tax earnings and EPS a release prints on a new basis
COPE = "the year-ago quarter is without the equity-method losses of Copeland, now in discontinued operations (${:.2f} as first reported)"
MOVED = {"Q3 FY24": COPE, "Q4 FY24": COPE, "Q1 FY25": COPE, "Q2 FY25": COPE,
         "Q4 FY26": "the year-ago quarter is on the mark-to-market pension accounting adopted in fiscal 2026 (${:.2f} as first reported)"}
QEND = {1: "December 31", 2: "March 31", 3: "June 30", 4: "September 30"}
SPAN = {1: "three", 2: "six", 3: "nine", 4: "twelve"}


def statement(doc, year=False):
    """A release's quarter (the year-ago one second), or its year to date: the columns run from the older period to the newer one."""
    ts = [i for i, l in enumerate(ROWS[load(doc)]) if norm(l) == "CONSOLIDATED OPERATING RESULTS"]
    first = next(l for l in ROWS[doc][ts[0]:] if l.startswith("Net sales |"))
    wide = len([c for c in first.split(" | ")[1:] if "%" not in c]) == 4
    t, n, j = ts[0] if wide or not year else ts[1], 4 if wide else 2, 2 if wide and year else 0
    s = (doc, t, t + 44)
    a = next(i for i in range(s[1], s[2]) if ROWS[doc][i].startswith("Net sales |"))
    d = deductions(doc, a, n)
    d.update(tax=row(s, "Income taxes", n), sh=row(s, r"Diluted avg\. shares outstanding", n), rs=row(s, "Restructuring costs", n, r"^Other deductions, net$"))
    k = next(i for i in range(a, s[2]) if ROWS[doc][i].startswith("Diluted earnings per "))
    v = [(norm(l.split(" | ")[0]), l) for l in ROWS[doc][k:k + 5]]
    lab = next(l for want in ("Earnings from continuing operations", "Diluted earnings per share common share", "Diluted earnings per common share") for l, x in v if l == want and " | " in x)
    d["eps"] = row((doc, k, k + 5), re.escape(lab), n)
    return {q: [x[j + 1], x[j]] for q, x in d.items()}


def segments(doc, names, sales):
    """The sales table whose segments and eliminations add to these net sales: this period first."""
    load(doc)
    for a in (i for i, l in enumerate(ROWS[doc]) if l.startswith(names[0] + " |")):
        rows = {}
        for line in ROWS[doc][a:a + 12]:
            r = [norm(c) for c in line.split(" | ")]
            r[0] = re.sub(r"(?<=[a-z])\d$", "", r[0])                # a footnote's number
            if r[0] in names + ["Eliminations"] and r[0] not in rows:
                v = [c for c in r[1:] if is_num(c)]
                if len(v) >= 2 and "%" not in v[0] + v[1]:
                    rows[r[0]] = ([num(v[1]), num(v[0])], line)
        if set(names) - set(rows) <= {"AspenTech"} and all(abs(sum(v[i] for v, _ in rows.values()) - sales[i]) <= 1 for i in (0, 1)):
            for _, line in rows.values():
                need(doc, line)
            return {k: rows[k][0] for k in names if k in rows}
    raise SystemExit(f"{doc}: no segment table adds to {sales}")


def g_(n, v):
    return f"{n} {pct(v[1], v[0]):+.1f}%" if v[1] else f"{n} new"


def listed(doc):
    """The company's reconciliation of the quarter's EPS: its adjusted figures and the other items of five cents a share or more."""
    s = sec(doc, r"^GAAP earnings (?:from continuing operations )?per share \| ")
    out, adj = [], None
    for line in ROWS[doc][s[1] + 1:s[1] + 14]:
        r = [norm(c) for c in line.split(" | ")]
        v = [num(c) for c in r[1:] if is_num(c)][:2]
        if len(v) < 2:
            break
        need(doc, line)
        if r[0].startswith("Adjusted earnings"):
            adj = v
            break
        if not r[0].startswith(("Amortization of intangibles", "Restructuring")) and max(map(abs, v)) >= 0.05:
            f = lambda x: "none" if x == 0 else f"{'-' if x < 0 else '+'}${abs(x):.2f}"
            out.append(f"{r[0][0].lower() + r[0][1:] if not r[0].startswith(('AspenTech', 'OSI', 'NI ', 'Russia', 'IEEPA', 'National', 'Copeland')) else r[0]} {f(v[1])} (year ago {f(v[0])})")
    assert adj, (doc, "no adjusted EPS")
    return adj, out


out, by = [], {p["quarter"]: p for p in sheet["prints"]}
REP = {k: {x: v["raw"][x] for x in ("sales", "cogs", "sga", "pt")} for k, v in by.items()}
# fiscal 2022 by quarter from continuing operations, as the Q1 FY2023 release recasts it
t = next(i for i, l in enumerate(ROWS[load("EM115")]) if l.startswith("Net sales |") and len(l.split(" | ")) >= 6)
r22 = {"sales": row(("EM115", t, t + 1), "Net sales", 5)}
for k, lab in (("cogs", "Cost of sales"), ("sga", "(?:SG&A expenses|Selling, general and administrative expenses)"), ("pt", r"Earnings (?:from continuing operations )?before income taxes")):
    r22[k] = row(("EM115", t, t + 16), lab, 5)
r22["eps"] = row(("EM115", t, t + 40), "Earnings from continuing operations", 5, r"^Diluted earnings per share common stockholders")
R22 = {f"Q{i + 1} FY22": {k: v[i] for k, v in r22.items()} for i in range(4)}
assert (r22["sales"][4], r22["eps"][4]) == (13804, 3.16)
YTD = {}
for qn, sid, names, und, uq, outlook in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    d = statement(sid)
    sg = segments(sid, names, d["sales"])
    need(sid, uq), need(sid, outlook)
    REP[qn] = {k: v[0] for k, v in d.items()}
    prior = f"Q{q} FY{(fy - 1) % 100}"
    ago = R22[prior] if fy == 2023 else REP[prior]
    for k in ("sales", "cogs", "sga") + (() if qn in MOVED else ("pt",) if fy == 2022 else ("pt", "eps")):
        assert ago[k] == d[k][1], (qn, "year-ago", k, ago[k], d[k][1])
    assert qn not in MOVED or ago["pt"] != d["pt"][1], qn
    b = sec(sid, r"^CONSOLIDATED BALANCE SHEETS$")
    cash, std, ltd = (row(b, x, 2)[1] for x in ("Cash and equivalents", "(?:Short-term borrowings and current )?maturities of long-term debt", "Long-term debt"))
    cf = sec(sid, r"^CONSOLIDATED STATEMENTS? OF CASH FLOWS?$")
    cx, bb = (abs(row(cf, x, 2)[1]) for x in ("Capital expenditures", "Purchases of common stock"))
    raw = {k + s_: d[k][i] for k in ("sales", "cogs", "sga", "pt", "eps") for i, s_ in ((0, ""), (1, "_prior"))}
    raw["underlying_pct"] = und
    om, pm = [m(d["sales"][i] - d["cogs"][i] - d["sga"][i], d["sales"][i]) for i in (0, 1)], [m(d["pt"][i], d["sales"][i]) for i in (0, 1)]
    ps = row(sec(sid, r"^Pretax earnings \| "), "Percent of sales", 2)      # the pre-tax margins the release prints, one decimal
    assert abs(ps[1] - pm[0]) < 0.0551 and abs(ps[0] - pm[1]) < 0.0551, (qn, ps, pm)
    adj, items = listed(sid)
    note = f"; EPS as reported: the release's adjusted ${adj[1]:.2f} (year ago ${adj[0]:.2f}) also leaves out the amortization of intangibles, which recurs"
    note += f"; its other adjustments of five cents a share or more: {', '.join(items)}" if items else ""
    note += "; " + MOVED[qn].format(ago["eps"]) if qn in MOVED else ""
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": r4(d["sales"][0] / 1000), "sales_pct": pct(d["sales"][1], d["sales"][0]), "underlying_pct": und, "underlying_quote": uq,
         "op_margin": round(om[0], 2), "op_margin_bp": round((om[0] - om[1]) * 100 + 0.0, 1), "pt_margin": round(pm[0], 2), "pt_margin_bp": round((pm[0] - pm[1]) * 100 + 0.0, 1),
         "eps_q": raw["eps"], "eps_q_prior": raw["eps_prior"], "eps_pct": pct(raw["eps_prior"], raw["eps"]),
         "segments_note": ", ".join(g_(n, v) for n, v in sg.items()), "items_note": f"restructuring costs ${d['rs'][0]:.0f}M vs ${d['rs'][1]:.0f}M{note}",
         "diluted_shares_m": d["sh"][0], "net_debt_m": std + ltd - cash, "net_debt_date": f"{QEND[q]}, {fy - (q == 1)}",
         "capex_note": f"${cx:,.0f}M in the {SPAN[q]} months to {QEND[q]}, {fy - (q == 1)}",
         "buyback_note": f"${bb:,.0f}M of shares bought in the {SPAN[q]} months to {QEND[q]}, {fy - (q == 1)}",
         "outlook": outlook, "next_print": f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d} results (the next quarterly release)"}
    if q == 3:
        YTD[fy] = statement(sid, True)
    if q == 4:
        a = statement(sid, True)
        ag = segments(sid, names, a["sales"])
        y0 = {k: v[0] for k, v in YTD[fy].items()}
        if fy == 2026:                                              # the nine months on the new pension accounting (8-K of 2026-10-13)
            y0["pt"] = row(sec("EM142", r"^Third quarter \| Nine months ended June 30"), "Earnings before income taxes", 6)[5]
        assert all(abs(y0[k] + d[k][0] - a[k][0]) <= 2 for k in ("sales", "cogs", "sga", "pt")), (qn, "nine months and the quarter add to the year")
        e, rv = a["eps"][0], a["sales"][0]
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": e, "revenue_usd_b": r4(rv / 1000), "diluted_shares_m": a["sh"][0],
                          "sales_growth": pct(a["sales"][1], a["sales"][0]), "op_margin": round(m(a["sales"][0] - a["cogs"][0] - a["sga"][0], a["sales"][0]), 2),
                          "pretax_margin": round(m(a["pt"][0], a["sales"][0]), 2), "pretax_margin_note": f"earnings before income taxes, ${a['pt'][0]:,.0f}M on ${a['sales'][0]:,.0f}M of net sales",
                          "tax_rate": r4(a["tax"][0] / a["pt"][0]), "tax_note": f"${a['tax'][0]:,.0f}M on earnings before income taxes of ${a['pt'][0]:,.0f}M",
                          "groups": [[n, v[0], pct(v[1], v[0]) if v[1] else None] for n, v in ag.items()], "groups_basis": f"FY{fy % 100:02d} segment sales before eliminations, $M ({sid})"}
        if fy == 2022:                                              # the release's own figures for continuing operations; its statement and segments hold the whole company
            ALL = ", the businesses to be discontinued included"
            fa = p["fy_actual"]
            assert (e, rv) == (5.41, 19629)
            fa.update(eps_normalized=3.16, eps_gaap=5.41, eps_basis=WX, revenue_usd_b=13.804, pretax_margin_note=fa["pretax_margin_note"] + ALL, groups_basis=fa["groups_basis"] + ALL)
    by[qn] = p
    out.append(p)
sheet["prints"] += out

# ── recasts between two 10-Ks ──
s = sec("EM114", r"^2021 \| 2022$")
c14 = deductions("EM114", s[1] + 1, 2)
c14.update(tax=row(s, "Income taxes", 2), eps=row(s, "Earnings from continuing operations", 2, r"^Diluted earnings per share common stockholders"))
assert (c14["sales"], c14["eps"]) == ([12932, 13804], [2.35, 3.16])
s = sec("EM114", r"^Sales \| Earnings \(Loss\)$")
G14 = {n: row(s, re.escape(n), 2) for n in S23}
el = row(s, "Eliminations/Interest", 2)
assert all(abs(sum(v[i] for v in G14.values()) + el[i] - c14["sales"][i]) <= 1 for i in (0, 1))
s = sec("EM138", r"^Sales:$")
G25 = {n: row(s, re.escape(n), 17) for n in S26}
assert [abs(sum(v[i] for v in G25.values()) - STM["EM137"][y]["sales"]) <= 1 for i, y in ((11, 2024), (16, 2025))] == [True, True]      # no eliminations between the new segments
s = sec("EM142", r"^Fiscal 2025 \| Fiscal 2024$")
s = (s[0], s[1], s[1] + 30)


def revised(lab, after=None):
    """The 'As Revised' figures of fiscal 2025 and 2024: a row with a change has six numbers, one without it four."""
    v = next((row(s, lab, n, after) for n in (6,)), None)
    return v[2], v[5]


pt26, tx26, ep26 = revised("Earnings from continuing operations before income taxes"), revised("Income taxes"), revised("Earnings from continuing operations", r"^Diluted earnings per share common stockholders")
assert ep26 == (3.99, 2.83) and pt26 == (2905, 2031)
seg = lambda names: "; ".join(names)
need("EM128", "GAAP Earnings Per Share | $1.36 | $0.97 | (29)% | $3.96 | $2.82 | (29)%")
need("EM127", "Emerson will report financial results for the Copeland equity ownership as discontinued operations for all periods presented, beginning in Q3 2024.")
need("EM142", "This accounting change is required to be applied retrospectively to all periods presented.") if "This accounting change is required" in TXT["EM142"] else need("EM142m", "This accounting change is required to be applied retrospectively to all periods presented.")
sheet["recasts"] += [
    {"published": pub("EM114"), "source": "EM114", "fy": 2021, "revenue_usd_b": 12.932,
     "note": "2021 net sales $12.932B without Climate Technologies, InSinkErator and Therm-O-Disc, from the 8-K of 2022-11-29; its 2021 EPS from continuing operations, $2.35, holds the restructuring and acquisition charges, "
             "and no figure without them is given, so the company's $4.10 stands"},
    {"published": pub("EM114"), "source": "EM114", "fy": 2022, "note": "fiscal 2022 from continuing operations by the segments of fiscal 2023, from the 8-K of 2022-11-29",
     "vintage": {"business_line": f"industrial technology and software ({seg(S23)})", "prev_fy_sales_growth": pct(*c14["sales"]),
                 "prev_fy_op_margin": round(m(c14["sales"][1] - c14["cogs"][1] - c14["sga"][1], c14["sales"][1]), 2), "prev_fy_pretax_margin": round(m(c14["pt"][1], c14["sales"][1]), 2),
                 "prev_fy_pretax_margin_note": f"earnings from continuing operations before income taxes, ${c14['pt'][1]:,.0f}M on ${c14['sales'][1]:,.0f}M of net sales",
                 "tax_rate": r4(c14["tax"][1] / c14["pt"][1]), "tax_note": f"${c14['tax'][1]:,.0f}M on earnings from continuing operations before income taxes of ${c14['pt'][1]:,.0f}M (EM114)",
                 "groups": [[n, v[1], pct(v[0], v[1])] for n, v in G14.items()], "groups_basis": "FY22 segment sales before eliminations, on the segments of fiscal 2023, $M (EM114)"}},
    {"published": pub("EM128"), "source": "EM128", "fy": 2023, "eps_normalized": 3.96,
     "note": "2023 $3.96 without the equity-method losses of Copeland, now in discontinued operations, from the Q4 FY2024 release ($3.72 before)"},
    {"published": pub("EM138"), "source": "EM138", "fy": 2025, "note": "fiscal 2025 sales by the segments of fiscal 2026, from the 8-K of 2025-11-20",
     "vintage": {"business_line": f"industrial technology and software ({seg(S26)})", "groups": [[n, v[16], pct(v[11], v[16])] for n, v in G25.items()],
                 "groups_basis": "FY25 segment sales, on the segments of fiscal 2026, $M (EM138)"}},
    {"published": pub("EM142"), "source": "EM142", "fy": 2024, "eps_normalized": ep26[1], "note": "2024 $2.83 on mark-to-market pension accounting, from the 8-K of 2026-10-13 ($2.82 before)"},
    {"published": pub("EM142"), "source": "EM142", "fy": 2025, "eps_normalized": ep26[0], "note": "2025 $3.99 on the same accounting ($4.03 before)",
     "vintage": {"prev_fy_pretax_margin": round(m(pt26[0], 18016), 2), "prev_fy_pretax_margin_note": f"earnings from continuing operations before income taxes on mark-to-market pension accounting, ${pt26[0]:,.0f}M on $18,016M of net sales",
                 "tax_rate": r4(tx26[0] / pt26[0]), "tax_note": f"${tx26[0]:,.0f}M on earnings from continuing operations before income taxes of ${pt26[0]:,.0f}M (EM142)"}}]


# ── guides for the fiscal year and for the next quarter ──
def guide(sid, fy, doc, quotes, **k):
    src = sid.rstrip("mx")
    return {"fy": fy, "published": pub(src), "source": src, "doc": doc, "quote": " / ".join(norm(need(sid, q)) for q in quotes), **k}


nq = lambda q, lo, hi: {"quarter": q, "pct": [lo, hi]}
AM = "reported EPS from continuing operations: the company's adjusted range also leaves out the amortization of intangibles, which recurs"
GN = "reported EPS, {} included; no range without {} is printed, and the company's adjusted range also leaves out the amortization of intangibles, which recurs"
G1, G2 = GN.format("a $0.60 gain on a subordinated interest", "it"), GN.format("gains of $0.60 on a subordinated interest and $0.72 on the sale of a business", "them")
NIX = "reported EPS: it leaves out the amortization and purchase accounting of the National Instruments purchase, which the company cannot yet estimate; its adjusted range leaves out all amortization of intangibles, which recurs"
E, U, N = "Earnings Per Share | ", "Underlying Sales Growth | ", "Net Sales Growth | "
GUIDES = [
    guide("EM107", 2022, "Q1 FY22 release", ["Net and Underlying Sales guidance is increased by 1 percent to 6 to 8 percent and 7 to 9 percent, respectively.", "GAAP EPS | $4.71 - $4.86", "Gain on subordinated interest | — | (0.60)", "2022 Q2 Guidance", U + "6% - 8%"],
          eps_guide=[4.71, 4.86], eps_note=G1, underlying=[7, 9], reported=[6, 8], q_underlying=nq("Q2 FY22", 6, 8)),
    guide("EM108", 2022, "Q2 FY22 release", ["Net and Underlying Sales guidance is increased by 2 percent to 8 to 10 percent and 9 to 11 percent, respectively.", "GAAP EPS | $4.77 - $4.92", "Gain on subordinated interest | — | (0.60)", "2022 Q3 Guidance", U + "9% - 11%"],
          eps_guide=[4.77, 4.92], eps_note=G1, underlying=[9, 11], reported=[8, 10], q_underlying=nq("Q3 FY22", 9, 11)),
    guide("EM111", 2022, "Q3 FY22 release", ["Net sales guidance is reduced to 7 to 8 percent and underlying sales guidance is narrowed to 9 to 10 percent.", "GAAP EPS | $5.25 - $5.35", "Gain on subordinated interest | (0.60) | —", "Gain on sale of business | (0.72)"],
          eps_guide=[5.25, 5.35], eps_note=G2, underlying=[9, 10], reported=[7, 8]),
    guide("EM112", 2023, "Q4 FY22 release", [N + "6% - 8% | 7% - 9%", U + "6% - 8% | 6.5% - 8.5%", "Earnings Per Share9 | $0.67 - $0.71 | $3.51 - $3.66"], eps_guide=[3.51, 3.66], eps_note=AM, underlying=[6.5, 8.5], reported=[7, 9], q_underlying=nq("Q1 FY23", 6, 8)),
    guide("EM113", 2023, "FY2022 10-K", ["consolidated net sales from continuing operations are expected to be up 7 to 9 percent, with underlying sales up 6.5 to 8.5 percent", "Earnings per share from continuing operations are expected to be $3.51 to $3.66"],
          eps_guide=[3.51, 3.66], eps_note=AM, underlying=[6.5, 8.5], reported=[7, 9]),
    guide("EM115", 2023, "Q1 FY23 release", [N + "10.5% - 12.5% | 8% - 10%", U + "8% - 10% | 6.5% - 8.5%", "Earnings Per Share6 | $0.75 - $0.80 | $3.55 - $3.70"], eps_guide=[3.55, 3.70], eps_note=AM, underlying=[6.5, 8.5], reported=[8, 10], q_underlying=nq("Q2 FY23", 8, 10)),
    guide("EM116", 2023, "8-K of 2023-04-12", ["2023E February Guidance Underlying Sales Change: | Q2 FY23E", "Underlying (non-GAAP) | 8% - 10%"], q_underlying=nq("Q2 FY23", 8, 10)),
    guide("EM118", 2023, "Q2 FY23 release", [N + "10.5% - 12.5% | 9% - 10.5%", U + "10% - 12% | 8.5% - 10%", E + "$0.92 - $0.96 | $3.58 - $3.68"], eps_guide=[3.58, 3.68], eps_note=AM, underlying=[8.5, 10], reported=[9, 10.5], q_underlying=nq("Q3 FY23", 10, 12)),
    guide("EM120", 2023, "Q3 FY23 release", [N + "~10.5%", U + "~10%", E + "$3.54 - $3.59"], eps_guide=[3.54, 3.59], eps_note=AM, underlying=[10, 10], reported=[10.5, 10.5]),
    guide("EM122", 2024, "Q4 FY23 release", [N + "14% - 17.5% | 13% - 15.5%", U + "6.5% - 8.5% | 4% - 6%", "Earnings Per Share5 | $0.45 - $0.50 | $3.82 - $4.02"], eps_guide=[3.82, 4.02], eps_note=NIX, underlying=[4, 6], reported=[13, 15.5], q_underlying=nq("Q1 FY24", 6.5, 8.5)),
    guide("EM123", 2024, "FY2023 10-K", ["consolidated net sales from continuing operations are expected to be up 13 to 15.5 percent, with underlying sales up 4 to 6 percent", "are expected to be $3.82 to $4.02"], eps_guide=[3.82, 4.02], eps_note=NIX, underlying=[4, 6], reported=[13, 15.5]),
    guide("EM124", 2024, "Q1 FY24 release", [N + "12.5% - 14.5% | 14.5% - 17.0%", U + "3.5% - 5.5% | 4.5% - 6.5%", E + "$0.68 - $0.72 | $2.80 - $2.95"], eps_guide=[2.80, 2.95], eps_note=AM, underlying=[4.5, 6.5], reported=[14.5, 17], q_underlying=nq("Q2 FY24", 3.5, 5.5)),
    guide("EM125", 2024, "Q2 FY24 release", [N + "11% - 12.5% | 15% - 16%", U + "3% - 4.5% | 5.5% - 6.5%", E + "$0.92 - $0.96 | $2.98 - $3.08"], eps_guide=[2.98, 3.08], eps_note=AM, underlying=[5.5, 6.5], reported=[15, 16], q_underlying=nq("Q3 FY24", 3, 4.5)),
    guide("EM127", 2024, "Q3 FY24 release", [N + "~15%", U + "~6%", E + "$2.82 - $2.87"], eps_guide=[2.82, 2.87], eps_note=AM, underlying=[6, 6], reported=[15, 15]),
    guide("EM128", 2025, "Q4 FY24 release", [N + "2.5% - 3.5% | 3.5% - 5.5%", U + "2% - 3% | 3% - 5%", E + "$0.89 - $0.94 | $4.42 - $4.62"], eps_guide=[4.42, 4.62], eps_note=AM, underlying=[3, 5], reported=[3.5, 5.5], q_underlying=nq("Q1 FY25", 2, 3)),
    guide("EM130", 2025, "FY2024 10-K", ["consolidated net sales from continuing operations are expected to be up 3.5 to 5.5 percent, with underlying sales up 3 to 5 percent", "Earnings per share are expected to be $4.42 to $4.62"], eps_guide=[4.42, 4.62], eps_note=AM, underlying=[3, 5], reported=[3.5, 5.5]),
    guide("EM132", 2025, "Q1 FY25 release", [N + "(0.5%) - 0.5% | 1.5% - 3.5%", U + "1% - 2% | 3% - 5%", E + "$1.01 - $1.05 | $4.42 - $4.62"], eps_guide=[4.42, 4.62], eps_note=AM, underlying=[3, 5], reported=[1.5, 3.5], q_underlying=nq("Q2 FY25", 1, 2)),
    guide("EM134", 2025, "Q2 FY25 release", [N + "4.5% - 5.5% | ~4%", U + "3.5% - 4.5% | ~4%", E + "$1.04 - $1.08 | $4.05 - $4.20"], eps_guide=[4.05, 4.20], eps_note=AM, underlying=[4, 4], reported=[4, 4], q_underlying=nq("Q3 FY25", 3.5, 4.5)),
    guide("EM135", 2025, "Q3 FY25 release", [N + "5.5% - 6.5% | ~3.5%", U + "5% - 6% | ~3.5%", E + "$1.13 - $1.17 | ~$4.08"], eps_guide=[4.08, 4.08], eps_note=AM, underlying=[3.5, 3.5], reported=[3.5, 3.5], q_underlying=nq("Q4 FY25", 5, 6)),
    guide("EM136", 2026, "Q4 FY25 release", [N + "~4% | ~5.5%", U + "~2% | ~4%", E + "~$0.98 | $4.73 - $4.93"], eps_guide=[4.73, 4.93], eps_note=AM, underlying=[4, 4], reported=[5.5, 5.5], q_underlying=nq("Q1 FY26", 2, 2)),
    guide("EM137", 2026, "FY2025 10-K", ["consolidated net sales from continuing operations are expected to be up approximately 5.5 percent, with underlying sales up approximately 4 percent", "Earnings per share are expected to be $4.73 to $4.93"], eps_guide=[4.73, 4.93], eps_note=AM, underlying=[4, 4], reported=[5.5, 5.5]),
    guide("EM139", 2026, "Q1 FY26 release", [N + "3% - 4% | ~5.5%", U + "1% - 2% | ~4%", E + "$1.06 - $1.11 | $4.78 - $4.93"], eps_guide=[4.78, 4.93], eps_note=AM, underlying=[4, 4], reported=[5.5, 5.5], q_underlying=nq("Q2 FY26", 1, 2)),
    guide("EM140", 2026, "Q2 FY26 release", [N + "~5.5% | ~4.5%", U + "~5% | ~3%", E + "$1.22 - $1.27 | $4.79 - $4.89"], eps_guide=[4.79, 4.89], eps_note=AM, underlying=[3, 3], reported=[4.5, 4.5], q_underlying=nq("Q3 FY26", 5, 5)),
    guide("EM141", 2026, "Q3 FY26 release", [N + "~5% | ~5%", U + "~5% | ~3.5%", E + "~$1.45 | ~$4.89"], eps_guide=[4.89, 4.89], eps_note=AM, underlying=[3.5, 3.5], reported=[5, 5], q_underlying=nq("Q4 FY26", 5, 5)),
    guide("EM143", 2027, "Q4 FY26 release", [N + "~5% | ~5%", U + "~5% | ~5%", E + "$1.19 - $1.23 | ~$5.70"], eps_guide=[5.70, 5.70], eps_note=AM, underlying=[5, 5], reported=[5, 5], q_underlying=nq("Q1 FY27", 5, 5)),
    guide("EM144", 2027, "FY2026 10-K", ["consolidated net sales from continuing operations are expected to be up approximately 5 percent, with underlying sales also up approximately 5 percent", "Earnings per share are expected to be approximately $5.70"], eps_guide=[5.70, 5.70], eps_note=AM, underlying=[5, 5], reported=[5, 5]),
]
sheet["guides"] += GUIDES

# ── the orders of each release and the deals: display only ──
NOTES = []
ORD = [("EM107", "December 2021", "17", "December Trailing Three-Month Underlying Orders were up 17 percent"), ("EM108", "March 2022", "13", "March Trailing Three-Month Underlying Orders were up 13 percent"),
       ("EM111", "June 2022", "10", "June trailing three-month underlying orders were up 10 percent."),
       ("EM112", "September 2022", "6 to 7", "Commercial & Residential Solutions September trailing three-month underlying orders were up 7 percent"),
       ("EM115", "December 2022", "5", "Underlying orders3 were up 5 percent."), ("EM118", "March 2023", "7", "Underlying Orders1 | 7%"), ("EM120", "June 2023", "3", "Underlying Orders1 | 3%"),
       ("EM122", "September 2023", "5", "Underlying Orders1 | 5% | 5%"), ("EM124", "December 2023", "4", "Underlying Orders2 | 4%"), ("EM125", "March 2024", "-1", "Underlying Orders2 | (1)%"),
       ("EM127", "June 2024", "3", "Underlying Orders2 | 3%"), ("EM128", "September 2024", "2", "Underlying Orders2 | 2% | 2%"), ("EM132", "December 2024", "1", "Underlying Orders2 | 1%"),
       ("EM134", "March 2025", "4", "Underlying Orders2 | 4%"), ("EM135", "June 2025", "4", "Underlying Orders2 | 4%"), ("EM136", "September 2025", "6", "Underlying Orders2 | 6% | 4%"),
       ("EM139", "December 2025", "9", "Underlying Orders1 | 9%"), ("EM140", "March 2026", "5", "Underlying Orders1 | 5%"), ("EM141", "June 2026", "7", "Underlying Orders2 | 7%"),
       ("EM143", "September 2026", "14", "Underlying Orders2 | 14% | 9%")]
need("EM112", "Automation Solutions4 September trailing three-month underlying orders5 were up 6 percent")
for sid, month, total, q in ORD:
    need(sid, q)
    x = f"{int(total):+d}%" if " " not in total else "Automation Solutions +6%, Commercial & Residential Solutions +7% (no total is given)"
    NOTES.append({"published": pub(sid), "source": sid, "topic": "orders", "month": month, "total": total,
                  "text": f"Emerson's underlying orders in the three months to {month}, without currency and deals, against a year earlier: {x}"})
deal = lambda sid, doc, text, q, **k: NOTES.append({"published": pub(sid), "source": sid, "topic": "deal", "text": text, "quote": norm(need(doc, q)), **k})
deal("EM108", "EM108", "Two deals agreed and not closed: the AspenTech transaction and the sale of the Therm-O-Disc business",
     "Our guidance does not include the operational impact of the transaction with AspenTech, which is expected to close in the second calendar quarter of 2022")
deal("EM109", "EM109m", "The AspenTech transaction, completed", "On May 16, 2022, Emerson completed the previously announced transactions contemplated by the Transaction Agreement.", ends=True)
deal("EM110", "EM110", "The agreed sale of the InSinkErator business", "today announced an agreement to sell its InSinkErator® business to Whirlpool Corporation (NYSE: WHR) for $3.0 billion.")
deal("EM112", "EM112m", "The agreed sale of a majority of Climate Technologies to funds managed by Blackstone; the InSinkErator sale is expected to close the same day",
     "Emerson will receive cash proceeds of approximately $9.5 billion")
deal("EM115", "EM115", "The proposal to buy National Instruments, not agreed; the sale of a majority of Climate Technologies is still open", "our proposal to acquire National Instruments (NI) for $53 per share")
deal("EM117", "EM117m", "The agreed purchase of National Instruments; the sale of a majority of Climate Technologies is still open",
     "Emerson intends to finance the Merger with proceeds from the sale of Emerson’s Climate Technologies business")
deal("EM119", "EM119m", "The agreed purchase of National Instruments is still open; the sale of a majority of Climate Technologies is completed", "Emerson received cash proceeds of approximately $9.7 billion")
deal("EM121", "EM121m", "The purchase of National Instruments, completed", "On the Closing Date, Emerson completed the Merger.", ends=True)
deal("EM126", "EM126m", "The agreed sale of the rest of Copeland, the former Climate Technologies: the 40% interest and the notes", "Emerson will receive cash proceeds of $1.5 billion.")
deal("EM127", "EM127", "The agreed sale of the 40% interest in Copeland is still open; the sale of the notes is completed", "The sale of the 40% equity stake to private equity funds managed by Blackstone, with pretax cash proceeds of $1.5 billion, is expected to close by the end of August.")
deal("EM129", "EM129", "The proposal to buy the rest of AspenTech, not agreed, and a review of the Safety & Productivity segment",
     "Emerson also announced today that it is exploring strategic alternatives for its Safety & Productivity segment, including a cash sale, to maximize shareholder value.")
deal("EM131", "EM131", "The agreed purchase of the rest of AspenTech; the review of the Safety & Productivity segment is still open", "Under the terms of the agreement, Emerson will make a tender offer to acquire all shares of AspenTech common stock not already owned by Emerson for $265")
deal("EM133", "EM133", "The purchase of the rest of AspenTech is completed; the review of the Safety & Productivity segment is still open", "on March 12, 2025, Parent completed the acquisition of AspenTech.")
deal("EM134", "EM134", "The review of the Safety & Productivity segment, ended: the segment stays",
     "In addition, our review of strategic alternatives for our Safety & Productivity segment concluded the best value for our shareholders is to retain the business", ends=True)
NOTES.sort(key=lambda x: x["published"])
sheet["notes"] += NOTES

# ── dividends: each from the release that declares it ──
sheet["dividends"] += [{"published": pub(s), "source": s, "quarterly": q, "quote": need(s, t), "note": f"${q:.4f}".rstrip("0") + f" a quarter, raised in {mo}"} for s, q, mo, t in (
    ("EM112", 0.52, "October 2022", "declared increase of quarterly cash dividend to $0.52 per share of common stock payable December 9, 2022"),
    ("EM122", 0.525, "November 2023", "Emerson also declared a quarterly cash dividend of $0.525 per share of common stock payable December 11, 2023"),
    ("EM128", 0.5275, "November 2024", "Emerson also declared a quarterly cash dividend increase to $0.5275 per share of common stock payable December 10, 2024"),
    ("EM136", 0.555, "November 2025", "Emerson also declared a 5% quarterly cash dividend increase to $0.555 per share of common stock payable December 10, 2025"),
    ("EM143", 0.595, "November 2026", "Emerson also declared a 7% quarterly cash dividend increase to $0.595 per share of common stock payable December 10, 2026"))]

# ── vintages ──
W3 = "is a global technology and software company that provides innovative solutions for customers in a wide range of end markets around the world."
WHY = {"EM113": "is a global leader that designs and manufactures products and delivers services that bring technology and engineering together to provide innovative solutions for customers in a wide range of industrial, commercial and consumer markets around the world.",
       "EM123": W3, "EM130": W3, "EM137": W3, "EM144": "is a global automation company that provides innovative solutions for customers in a wide range of end markets around the world."}
LINE = {"EM113": "industrial technology", "EM123": "industrial technology and software", "EM130": "industrial technology and software", "EM137": "industrial technology and software", "EM144": "industrial automation"}
RISK = "In the past, our operations have been exposed to significant volatility due to changes in general economic conditions or consumer preferences, recessions or adverse conditions in the end markets we serve."
CP = "server or cloud provider breaches"
CHAN = {"EM113": "The principal worldwide distribution channel for Automation Solutions is a direct sales force"}
CHAN_ = "The principal worldwide distribution channel for a majority of the Company's product offerings is through a direct sales force"
CC = "We must anticipate and respond to market and technological changes driven by broader trends such as decarbonization and electrification efforts in response to climate change."
AUTO = {"EM113": "Markets served include energy, chemical, power & renewables, life sciences, food and beverage, automotive,", "EM123": "discrete industries (including automotive, medical, packaging and semiconductor)",
        "EM130": "discrete industries (including automotive, medical, packaging and semiconductor)", "EM137": "discrete industries (including automotive, medical, packaging and semiconductor)",
        "EM144": "discrete industries (including semiconductor, aerospace & defense, automotive, medical, and packaging)"}
AI22 = "Heritage AspenTech combines decades of modeling and operations expertise with big data, artificial intelligence, and advanced analytics."
AI24 = "Our businesses are affected by varying degrees of technological change, such as, among others, artificial intelligences and machine learning, and corresponding shifts in customer demand"
AI26 = "Our businesses are affected by varying degrees of technological change, such as, among others, artificial intelligence and machine learning, and corresponding shifts in customer demand"
AIC = "our competitors or other third parties may incorporate artificial intelligence into their products, services or operations more quickly or successfully than us"
CORE = "Emerson sells measuring instruments, valves, tools, control systems and the engineering software that runs with them, not services, content or information that such tools write"
VINT = []
for sid, y in NK.items():
    t = TXT[load(sid)]
    for w in (r"\bcyclical", r"e-commerce", r"\bstreaming", r"electric vehicle", r"\bcrypto", r"bitcoin", r"blockchain", r"generative", r"\bGLP", r"obesity", r"weight.loss"):
        assert not re.search(w, t, re.I), (sid, w)
    ONE_OFF[str(y)] = TEST[str(y)]
    if y == 2022:
        CO[2022] = ("EM112", 3.16, WX)
    else:
        CO.pop(2022, None)
    said = {str(k): v[2] for k, v in CO.items()}
    eps, rev, sh, de, ds, srcs = history(sid)
    if y == 2022:
        rev["2022"] = 13.804                                       # with the EPS: the release's continuing operations; the 10-K prints the whole company
        assert STM[sid][2022]["sales"] == 19629
    a, a0 = STM[sid][y], STM[sid][y - 1]
    names = SEG10K[sid]
    gr = {}
    if y == 2022:                                                   # the segment note, three years
        s = sec(sid, rf"^{names[0]} \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| ")
        gr = {n: row(s, re.escape(n), 3)[1:] for n in names}
    else:                                                           # the discussion's tables: the year and the one before (a segment that is its own group: the row 'Sales')
        rel = next(p for p in out if p["quarter"] == f"Q4 FY{y % 100}")["fy_actual"]["groups"]
        for n in names:
            want = next((g for g in rel if g[0] == n), None)
            if want:
                line = next(l for l in ROWS[sid] if l.startswith((n + " |", "Sales |") if n == "Safety & Productivity" else n + " |") and (v := [num(c) for c in map(norm, l.split(" | ")[1:]) if is_num(c)][:2]) and len(v) == 2 and v[1] == want[1])
                need(sid, line)
                gr[n] = [num(c) for c in map(norm, line.split(" | ")[1:]) if is_num(c)][:2]
    own = {k: v for k, v in de.items() if v["basis"] != "GAAP"}
    old = {"2012", "2013"} | ({"2021"} if y >= 2023 else set())
    law = " (the $0.30 net benefit of the tax law of December 2017 stays in: no figure without it is given)"
    texts = [f"{k} (${money(eps[k])}, reported ${v['gaap']:.2f}) is the company's own figure {said[k]}{law if k == '2018' else ''}" for k, v in own.items() if k not in old] + \
        [f"{k} (${money(eps[k])}) is the company's own figure {said[k]}, with the businesses since discontinued in it (${v['gaap']:.2f} from continuing operations with the charges; no figure without both is given)" for k, v in own.items() if k in old]
    assert all(v["divided_by"] == 1 for v in de.values())
    whole = ", the businesses to be discontinued included" if y == 2022 else ""
    cont = "" if y in (2022, 2026) else "from continuing operations "
    VINT.append({"published": pub(sid), "doc": SRC[sid][2], "sources": srcs, "fy_label": f"FY{y % 100:02d}", "company": "Emerson Electric Co.", "exchange": "NYSE", "symbol": "EMR",
                 "business_line": f"{LINE[sid]} ({seg(gr)})",
                 "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds,
                 "normalization": "GAAP diluted EPS from continuing operations" + (", but " + ", and ".join(texts) if texts else ""),
                 "pe_window_start": None, "one_off_test": {k: {"source": x[0], "item_m": x[1], "income_m": x[2], "note": x[3]} for k, x in ONE_OFF.items() if k in eps},
                 "prev_fy_sales_growth": pct(a0["sales"], a["sales"]), "prev_fy_op_margin": round(m(a["sales"] - a["cogs"] - a["sga"], a["sales"]), 2), "prev_fy_pretax_margin": round(m(a["pt"], a["sales"]), 2),
                 "prev_fy_pretax_margin_note": f"earnings {cont}before income taxes, ${a['pt']:,.0f}M on ${a['sales']:,.0f}M of net sales{whole}",
                 "tax_rate": r4(a["tax"] / a["pt"]), "tax_note": f"${a['tax']:,.0f}M on earnings {cont}before income taxes of ${a['pt']:,.0f}M ({sid})",
                 "groups": [[n, v[1], pct(v[0], v[1]) if v[0] else None] for n, v in gr.items()], "groups_basis": f"FY{y % 100:02d} segment sales before eliminations, $M ({sid}){whole}",
                 "why": "DURABLE: the 10-K does not call its business cyclical. The business: Emerson '" + need(sid, WHY[sid]).rstrip(".") + "'; the risk: '" + need(sid, RISK).rstrip(".") + "'"})
    ch = need(sid, CHAN.get(sid, CHAN_))
    need(sid, CP), need(sid, CC), need(sid, AUTO[sid])
    assert len(re.findall(r"\bcloud", t, re.I)) == {2022: 1, 2023: 1, 2024: 2, 2025: 2, 2026: 4}[y], sid
    AUD, EDGE = "our primary data centers, cloud environments and our enterprise IT organization", "edge-to-cloud analytics"
    if y >= 2024:
        need(sid, AUD)
    if y == 2026:
        need(sid, EDGE)
    ai = len(re.findall(r"artificial intelligence", t, re.I))
    if y == 2022:
        need(sid, AI22)
        gen = f"the FY{y} 10-K names artificial intelligence only as a part of AspenTech's own software"
    elif y == 2023:
        assert ai == 0
        gen = f"the FY{y} 10-K does not contain the words 'artificial intelligence'"
    elif y == 2024:
        need(sid, AI24)
        gen = f"the FY{y} 10-K names artificial intelligence as one of the technological changes its products must follow, and as a legal and security risk, not as a replacement for them"
    else:
        need(sid, AI24 if y == 2025 else AI26), need(sid, AIC)
        gen = f"the FY{y} 10-K says that '{AIC}': a race between makers of the same products, not a replacement for them"
    VINT[-1]["theme_reads"] = {
        "CLOUD": f"does not apply: the FY{y} 10-K names the cloud only in '{CP}', a computer risk," + (" in the audits of its own computers," if y >= 2024 else "") + (f" and in its software's '{EDGE}'," if y == 2026 else "") + " and Emerson sells control software and equipment, not storage, servers or data-center outsourcing",
        "ECOMMERCE": f"does not apply: Emerson runs no stores, the FY{y} 10-K does not contain the word 'e-commerce', and most of its products are sold through 'a direct sales force'",
        "STREAMING": f"does not apply: Emerson owns no network or pay-TV service, and the FY{y} 10-K does not contain the word 'streaming'",
        "ENERGY_TRANSITION": f"does not apply: Emerson owns no reserves or refineries but sells measurement and control products to those who do, and the FY{y} 10-K names 'decarbonization and electrification efforts in response to climate change' as trends its products must follow, not as a loss of reserves",
        "EV": f"does not apply: Emerson makes no powertrains, auto parts or fuel, sells to 'automotive' makers only as one of many customers of its factory automation, and the FY{y} 10-K does not contain the words 'electric vehicle'",
        "CRYPTO": f"does not apply: Emerson is no payments network, bank or exchange, and the FY{y} 10-K does not contain the words 'crypto', 'bitcoin' or 'blockchain'",
        "GENAI": f"does not apply: {CORE}, and {gen}",
        "GLP1": f"does not apply: Emerson makes no food, drinks or medical devices, and the FY{y} 10-K does not contain the words 'GLP-1' or 'obesity'"}
for p in out:                                        # the full year of a Q4 release is the 10-K's that follows
    if "fy_actual" in p:
        a = p["fy_actual"]
        v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
        for k in ("revenue_usd_b", "eps_normalized", "diluted_shares_m"):
            assert v[k][str(a["fy"])] == a[k], (p["quarter"], k, v[k][str(a["fy"])], a[k])
        assert v["prev_fy_op_margin"] == a["op_margin"] and v["prev_fy_pretax_margin"] == a["pretax_margin"] and v["groups"] == a["groups"] and v["tax_rate"] == a["tax_rate"], (p["quarter"], v["groups"], a["groups"])
assert sheet["recasts"][-2]["eps_normalized"] == VINT[-1]["eps_normalized"]["2024"] and sheet["recasts"][-1]["eps_normalized"] == VINT[-1]["eps_normalized"]["2025"]
assert VINT[2]["eps_normalized"]["2023"] == 3.96 and VINT[1]["revenue_usd_b"]["2021"] == 12.932
sheet["history_vintages"] += VINT

for k in LISTS:
    ds_ = [x["published"] for x in sheet[k] if not early(x["published"])]
    assert ds_ == sorted(ds_) and all(d <= RANGE_END for d in ds_), (k, ds_)
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_emr_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {len(sheet['guides'])} guides, {len(sheet['notes'])} notes, {sum(map(len, CHECK.values()))} strings on the checklist")
