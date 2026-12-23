#!/usr/bin/env python3
"""
Extend retro/facts/EMR.json (Emerson Electric Co., NYSE: EMR, CIK 32604) with 2018-2021, asserting every 2008-2017 fact unchanged
(retro/README.md, "EMR 2018-2021"). The readers and the older 10-Ks' tables are the code of the three earlier generators, taken from their source.

    (the 10-Ks of FY1999-FY2017, the 8-Ks of October to December 2005 and the releases named below into DIR, with the commands of the earlier generators)
    python3 retro/tools/edgar.py fetch 32604 DIR --from 2018-01-01 --to 2022-01-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/emr/gen_emr_2018.py DIR       # -> retro/facts/EMR.json, DIR/checklist_emr_2018.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_emr_2018.json

The sheet is read as it stands and cut at 2017-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_emr_2014.py writes. To rebuild from
nothing, run gen_emr.py, gen_emr_2010.py, gen_emr_2014.py, then this file. Every figure is read from its own row by label. Asserted: the segments less
eliminations add to net sales; the lines of each statement add to pre-tax earnings; each year-ago quarter equals that quarter's own release (in fiscal
2019 the pension standard moves costs between three lines of the year-ago column: their sum is asserted); the quarters add to the year; the margins equal
the ones the releases print; each full year agrees between the release and the 10-K. Only filings dated to 2021-12-31 are read.

One-offs. EPS is the company's own figure without them where a filing prints one for the period and, for a quarter, for the year-ago quarter too (the ACN
rule; restructuring from fiscal 2019, the CAT and UPS reading of a listed programme). The pre-tax margin of the periods whose EPS leaves out
restructuring is taken before the lines 'Restructuring costs' and 'Special advisory fees' of the table of other deductions (raw 'items').
From fiscal 2022 the company's adjusted EPS also leaves out the amortization of intangibles, which recurs: the reported range is the guide (SYK 2014, HON 2024).
Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src, _s10, _s14 = (open(os.path.join(HERE, f), encoding="utf-8").read() for f in ("gen_emr.py", "gen_emr_2010.py", "gen_emr_2014.py"))


def _run(src, a, b, name):
    exec(compile(src[src.index(a):src.index(b)], os.path.join(HERE, name), "exec"), globals())


RANGE_START, RANGE_END = "2018-01-01", "2021-12-31"
BASE_SHA = "4e29791ed15e00f05e31f001c98ec7a1c4cdad6adafc87794906982c9a54e9cf"
_run(_src, "import datetime as dt", "FILE, TXT, ROWS, CHECK", "gen_emr.py")
_run(_s10, "R8 = \"results (8-K)\"", "SRC.update(NEW)", "gen_emr_2010.py")      # the 2010-2013 sources
SRC.update(NEW)
_run(_s14, "NEW = {\n    \"EM53\"", "SRC.update(NEW)\n_run(_src", "gen_emr_2014.py")      # the 2014-2017 sources
SRC.update(NEW)
OLD = set(SRC)
NEW = {
    "EM81": ("0000032604-18-000008", "eightk", f"Q1 FY2018 {R8}", "the Q1 FY2018 print and the FY2018 guide"),
    "EM82": ("0000032604-18-000011", "tenq", "Q1 FY2018 Form 10-Q", "the underlying sales outlook for Q2 FY2018"),
    "EM83": ("0000032604-18-000027", "eightk", f"Q2 FY2018 {R8}", "the Q2 FY2018 print and the FY2018 guide; the agreed purchase of the Tools & Test business"),
    "EM84": ("0000032604-18-000035", "eightk", f"Q3 FY2018 {R8}", "the Q3 FY2018 print and the FY2018 guide; the purchase of the Tools & Test business closed"),
    "EM85": ("0000032604-18-000042", "eightk", f"Q4 and full-year FY2018 {R8}", "the Q4 FY2018 print, the FY2018 figures and the FY2019 guide; the agreed purchase of GE Intelligent Platforms"),
    "EM86": ("0000032604-18-000044", "tenk", "FY2018 Form 10-K", "the FY2018 history vintage: FY2014-FY2018; the business and risk sentences; the FY2019 outlook; the $0.49 dividend"),
    "EM87": ("0000032604-19-000005", "eightk", f"Q1 FY2019 {R8}", "the Q1 FY2019 print and the FY2019 guide"),
    "EM88": ("0000032604-19-000007", "tenq", "Q1 FY2019 Form 10-Q", "the completed purchase of Intelligent Platforms (display only)"),
    "EM89": ("0000032604-19-000016", "eightk", f"Q2 FY2019 {R8}", "the Q2 FY2019 print and the FY2019 guide"),
    "EM90": ("0000032604-19-000024", "eightk", f"Q3 FY2019 {R8}", "the Q3 FY2019 print and the FY2019 guide"),
    "EM91": ("0000032604-19-000040", "eightk", "Review of operations, capital allocation and portfolio (8-K)", "the FY2019 EPS guide reaffirmed in numbers"),
    "EM92": ("0000032604-19-000045", "eightk", f"Q4 and full-year FY2019 {R8}", "the Q4 FY2019 print, the FY2019 figures and the FY2020 guide"),
    "EM93": ("0000032604-19-000048", "tenk", "FY2019 Form 10-K", "the FY2019 history vintage: FY2015-FY2019; the business and risk sentences; the FY2020 outlook; the $0.50 dividend"),
    "EM94": ("0000032604-20-000004", "eightk", f"Q1 FY2020 {R8}", "the Q1 FY2020 print and the FY2020 guide"),
    "EM95": ("0000032604-20-000017", "eightk", f"Q2 FY2020 {R8}", "the Q2 FY2020 print and the FY2020 guide"),
    "EM96": ("0000032604-20-000029", "eightk", f"Q3 FY2020 {R8}", "the Q3 FY2020 print and the FY2020 guide"),
    "EM97": ("0001193125-20-232095", "eightk", "Open Systems International purchase agreement (8-K)", "the agreed purchase of Open Systems International (display only)"),
    "EM98": ("0000032604-20-000038", "eightk", f"Q4 and full-year FY2020 {R8}", "the Q4 FY2020 print, the FY2020 figures and the FY2021 guide; the purchase of Open Systems International closed"),
    "EM99": ("0000032604-20-000041", "tenk", "FY2020 Form 10-K", "the FY2020 history vintage: FY2016-FY2020; the business and risk sentences; the FY2021 outlook; the $0.505 dividend"),
    "EM100": ("0000032604-21-000002", "eightk", f"Q1 FY2021 {R8}", "the Q1 FY2021 print and the FY2021 guide"),
    "EM101": ("0000032604-21-000015", "eightk", f"Q2 FY2021 {R8}", "the Q2 FY2021 print and the FY2021 guide"),
    "EM102": ("0000032604-21-000025", "eightk", f"Q3 FY2021 {R8}", "the Q3 FY2021 print and the FY2021 guide"),
    "EM103": ("0000950103-21-015731", "eightk", "AspenTech transaction agreement (8-K)", "the agreed AspenTech transaction (display only); the FY2021 guide reaffirmed in numbers"),
    "EM104": ("0000032604-21-000033", "eightk", f"Q4 and full-year FY2021 {R8}", "the Q4 FY2021 print, the FY2021 figures, the FY2022 and Q1 FY2022 guides and the $0.515 dividend"),
    "EM105": ("0001193125-21-329862", "eightk", "Distribution from the retained network power interest (8-K)", "the FY2022 EPS range before and after a gain"),
    "EM106": ("0000032604-21-000038", "tenk", "FY2021 Form 10-K", "the FY2021 history vintage: FY2019-FY2021; the business and risk sentences; the FY2022 outlook"),
}
# the monthly order 8-Ks (item 7.01); the last one the company filed is January 2021's
ORD = """2018-02 0000032604-18-000023|2018-04 0000032604-18-000031|2018-05 0000032604-18-000033|2018-08 0000032604-18-000040|2018-11 0000032604-18-000047
2018-12 0000032604-19-000003|2019-03 0000032604-19-000014|2019-05 0000032604-19-000020|2019-06 0000032604-19-000022|2019-08 0000032604-19-000031
2019-09 0000032604-19-000043|2019-11 0000032604-19-000051|2019-12 0000032604-20-000002|2020-04 0000032604-20-000025|2020-05 0000032604-20-000027
2020-08 0000032604-20-000035|2020-11 0000032604-20-000043|2021-01 0000032604-21-000006"""
ORDERS_NEW = []
for i, x in enumerate(ORD.replace("\n", "|").split("|")):
    ym, acc = x.split()
    NEW[f"EMO{100 + i}"] = (acc, "eightk", f"{MON(ym)} orders (8-K)", "trailing three-month orders (display only)")
    ORDERS_NEW.append((f"EMO{100 + i}", ym))
SRC.update(NEW)
_run(_src, "FILE, TXT, ROWS, CHECK", "# one-off test", "gen_emr.py")
_load = load
BODY = ("EM69x", "EM80x", "EM86x", "EM93x", "EM99x", "EM106x")      # the 10-Ks without an exhibit 13


def load(doc):
    """The earlier readers, and: a release filed as exhibit 99 instead of 99.1; id + 'm' for an 8-K's main document; id + 'x' of a 10-K without an exhibit 13 is the 10-K."""
    if doc in TXT:
        return doc
    acc, folder = SRC[doc.rstrip("mx")][:2]
    pat = lambda p: [f for f in glob.glob(os.path.join(DIR, folder, acc, p)) if not f.endswith(".htm")]
    if doc.endswith("m"):
        fs = pat("8-K__*")
    elif folder == "eightk" and not pat("EX-99.1__*") and pat("EX-99__*"):
        fs = pat("EX-99__*")
    elif doc in BODY:
        fs = pat("10-K__*")
    else:
        return _load(doc)
    assert len(fs) == 1, (doc, fs)
    t = open(fs[0], encoding="utf-8", errors="replace").read()
    FILE[doc], TXT[doc], ROWS[doc] = fs[0], norm(t), t.splitlines()
    return doc


# ── the 2008-2017 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
LISTS = ("history_vintages", "recasts", "prints", "guides", "notes", "dividends", "events", "company_names", "splits")
for k in LISTS:
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2017 fact differs from gen_emr_2014.py's sheet"
assert {k: v for k, v in SOURCES.items() if k in OLD} == sheet["sources"]
assert all(RANGE_START <= pub(k) <= RANGE_END for k in NEW), [k for k in NEW if not RANGE_START <= pub(k) <= RANGE_END]
sheet["sources"] = SOURCES
seen = [pub(s) for s in NEW if not s.startswith("EMO")]
assert seen == sorted(seen)

# ── the 10-Ks: 2010-2017 by the earlier generators' own code, then 2018-2021 ──
_run(_s10, "NK = {\"EM37\": 2010", "STM = {}", "gen_emr_2010.py")
_run(_s14, "NK10, NK = NK,", "CHECK.clear()", "gen_emr_2014.py")
CHECK.clear()                                                       # the older filings are on the earlier checklists
NK = {"EM86": 2018, "EM93": 2019, "EM99": 2020, "EM106": 2021}
THREE_S = ["Automation Solutions", "Climate Technologies", "Tools & Home Products"]
for sid, last in NK.items():
    ys = range(last - 2, last + 1)
    SH[sid] = dict(zip(ys, row(sec(sid, r"^Basic earnings per common share consider only"), "Diluted shares outstanding", 3)))
    s = sec(sid, STAT, -1 if last != 2021 else 0)
    s = (s[0], s[1], s[1] + 20)
    g = lambda lab, after=None: row(s, lab, 3, after)
    d = {k: g(v) for k, v in dict(sales="Net sales", cogs="Cost of sales", sga="Selling, general and administrative expenses", oth="Other deductions, net", int=r"Interest expense, net.*",
                                  pt="Earnings (?:from continuing operations )?before income taxes", tax="Income taxes").items()}
    if last <= 2020:
        t = sec(sid, r"^ITEM 6 - SELECTED FINANCIAL DATA", 0, r"^ITEM 7 -")
        v, e = row(t, "Net sales", 5), row(t, "Diluted earnings per common share from continuing operations", 5)
        FIVE[sid] = {last - 4 + i: dict(sales=v[i], eps=e[i]) for i in range(5)}
        assert v[2:] == d["sales"]
    else:                                                           # Item 6 is no longer in the 10-K: the three years of its statement (the ACN rule)
        assert not re.search("selected financial data", TXT[load(sid)], re.I)
        e = g("Diluted", r"^Earnings per share:")
        FIVE[sid] = {y: dict(sales=d["sales"][i], eps=e[i]) for i, y in enumerate(ys)}
    o = sec(sid, r"^Other deductions, net are summarized (?:as follows|below)")
    o = (o[0], o[1], o[1] + 9)
    d["rs"] = row(o, "Restructuring costs", 3)
    d["fee"] = row(o, "Special advisory fees", 3) if last == 2020 else [0, 13, 0] if last == 2021 else [0, 0, 0]
    for i, y in enumerate(ys):
        assert abs(d["sales"][i] - d["cogs"][i] - d["sga"][i] - d["oth"][i] - d["int"][i] - d["pt"][i]) <= 1, (sid, i)
        STM.setdefault(sid, {})[y] = {k: v[i] for k, v in d.items()}
TEN_K.update(NK)
ORDER[:0] = list(NK)[::-1]
SHORD[:0] = list(NK)[::-1]
WI, WC = "without the goodwill impairment", "without the goodwill impairments and the tax on repatriated cash"
WV = "without the first-year acquisition accounting charges of Valves & Controls"
W18, W19 = "without a discrete tax benefit", "without restructuring costs and discrete tax benefits"
W20 = "without restructuring costs, special advisory fees and certain tax benefits"
W21 = "without restructuring costs, first-year acquisition accounting charges and a gain on an equity investment"
CO.clear()
CO.update({2012: ("EM46", 3.39, WI), 2013: ("EM51", 3.54, WC), 2015: ("EM69", 2.81, "without the divestiture gains"), 2017: ("EM78", 2.64, WV)})
NEWCO = {2018: ("EM85", 3.38, W18), 2019: ("EM92", 3.69, W19), 2020: ("EM98", 3.46, W20), 2021: ("EM104", 4.10, W21)}
need("EM85", "GAAP earnings per share were $0.97 in the quarter and $3.46 for the full year, and were $0.89 and $3.38, respectively, excluding an $0.08 discrete tax benefit.")
need("EM86", "Income taxes were $443 million, $660 million and $697 million for 2018, 2017 and 2016, respectively"), need("EM86", "include benefits from restructuring of subsidiaries of $53 million ($0.08 per share)")
need("EM86", "During 2018, the Company recognized a net tax benefit of $189 million ($0.30 per share) due to impacts of the Act")
need("EM92", "2019 Adjusted EPS | $3.69"), need("EM92", "2019 GAAP EPS | $3.71"), need("EM92", "Less: Discrete tax benefits | (0.14)"), need("EM92", "Add: Restructuring charges | 0.12")
need("EM93", "include benefits from restructuring subsidiaries of $74 million ($0.12 per share)"), need("EM93", "recorded a $13 million ($0.02 per share) tax benefit due to the issuance of final regulations")
need("EM98", "Adjusted earnings per share* | 3.69 | 3.46 | (6 | )%"), need("EM98", "Certain tax benefits | (0.14) | (0.20) | (2 | )%"), need("EM98", "Restructuring and related charges | 0.12 | 0.42 | 9%")
need("EM98", "totaling $304 million for the year")
need("EM104", "Adjusted earnings per share* | 3.46 | 4.10 | 19% | 0.83"), need("EM104", "Starting in fiscal 2022, Emerson will revise Adjusted EBIT and Adjusted EPS to exclude intangibles amortization expense in addition to previously excluded restructuring expense and first year purchase accounting related items.")
need("EM106", "Adjusted diluted earnings per share | 3.69 | 3.46 | 4.10")
need("EM106", "adjusted earnings per share excludes the impact of restructuring expense due to the Company's significant cost reset actions that began in the third quarter of fiscal 2019.")
# one-off test (the AAPL FY2002 rule and its mirror) on every year kept: items against the year's income from continuing operations
ONE_OFF = {k: (v["source"], v["item_m"], v["income_m"], v["note"]) for k, v in sheet["history_vintages"][-1]["one_off_test"].items()}
TEST = {"2018": ("EM86", 189 + 53, 2203, "the net benefit of the tax law of December 2017 and the tax benefit from restructuring subsidiaries"),
        "2019": ("EM93", 74 + 13, 2306, "the discrete tax benefits"),
        "2020": ("EM99", -(284 + 13), 1965, "restructuring costs and special advisory fees, before tax (more than after it)"),
        "2021": ("EM106", -150, 2303, "restructuring costs, before tax (more than after it)")}
for y, (_, c, i, _) in [*ONE_OFF.items(), *TEST.items()]:
    assert 0.5 < i / (i - c) < 2, y

# ── prints ──
# quarter, source, underlying growth and its sentence, the release's sentence on its markets or on what comes next
PRINTS = [
    ("Q1 FY18", "EM81", 7, "Net sales of $3.8 billion increased 19 percent, or 7 percent on an underlying basis",
     "Our growth in the quarter reflects broad-based momentum across our key end markets and regions, providing solid footing for our teams to deliver earnings and cash flow growth in 2018."),
    ("Q2 FY18", "EM83", 8, "Net sales of $4.2 billion increased 19 percent, or 8 percent on an underlying basis",
     "Management expects increasing capital investment in Automation Solutions' end markets, and continued steady demand in Commercial & Residential Solutions' end markets for the remainder of 2018."),
    ("Q3 FY18", "EM84", 8, "Net sales of $4.5 billion increased 10 percent, or 8 percent on an underlying basis",
     "Underlying economics in air conditioning markets remain positive, and we expect strong demand through the end of the year."),
    ("Q4 FY18", "EM85", 8, "Fourth quarter net sales up 10 percent; underlying sales up 8 percent", "Globally, we expect continued demand in both mature and emerging markets and across industries"),
    ("Q1 FY19", "EM87", 4.5, "Net sales of $4.1 billion increased 9 percent, or 4.5 percent on an underlying basis",
     "However, the decline in China is expected to moderate in the coming months as excess channel inventory is absorbed and spending recovers against easier comparisons in the second half of the fiscal year."),
    ("Q2 FY19", "EM89", 4, "Net sales of $4.6 billion increased 8 percent, or 4 percent on an underlying basis",
     "We expect growth to improve modestly through the second half of the year with underlying orders returning to the 5 to 10 percent range, supported by a strong macroeconomic backdrop for energy investment and continued improvement in the Commercial & Residential Solutions Asia, Middle East & Africa business."),
    ("Q3 FY19", "EM90", 2, "Net sales of $4.7 billion increased 5 percent, or 2 percent on an underlying basis",
     "Trends around the world indicate a somewhat slower growth environment in the near-term, with gross fixed investment growth moderating to a range of 2 to 3 percent."),
    ("Q4 FY19", "EM92", 3, "Fourth quarter net sales of $5.0 billion increased 2 percent; underlying sales up 3 percent",
     "The U.S. presidential election, continued trade tensions, and an increasing wave of corporate restructuring announcements will pressure global economies, leaving the large capital project cycle – which really hasn’t yet begun in our end markets – stalled."),
    ("Q1 FY20", "EM94", 0, "Net sales of $4.2 billion were flat; underlying sales were flat",
     "Although we’ve seen some progress with trade resolution, we still expect broad-based corporate focus on cost cutting, the U.S. presidential election, and tensions in the Middle East to pressure industrial markets in the near term."),
    ("Q2 FY20", "EM95", -7, "Net sales of $4.2 billion were down 9 percent; underlying sales were down 7 percent as demand declined significantly in March due to the rapid spread of COVID-19",
     "This updated guidance assumes, among other items, continued significant demand deterioration in the third quarter, and demand remaining negative through the first half of 2021."),
    ("Q3 FY20", "EM96", -15, "GAAP net sales of $3.9 billion were down 16 percent; underlying sales were down 15 percent as demand declined due to COVID-19",
     "This updated guidance assumes, among other items, a continued challenging but steadily improving demand environment in the fourth quarter."),
    ("Q4 FY20", "EM98", -9, "Fourth quarter GAAP net sales of $4.6 billion were down 8 percent; underlying sales were down 9 percent, in-line with management guidance.",
     "Overall, we believe that the Automation Solutions business has reached and is trending along the trough of the demand curve."),
    ("Q1 FY21", "EM100", -2, "First quarter GAAP net sales of $4.2 billion were flat from the year prior; underlying sales were down 2 percent, which was ahead of management's November guidance.",
     "We also expect that residential demand for many of our markets around the world will remain robust through the year."),
    ("Q2 FY21", "EM101", 2, "Q2 Net Sales of $4.4 billion up 6 percent from the year prior; Underlying Sales up 2 percent, both ahead of February guidance",
     "We also expect that residential demand will remain robust, but begin to taper in the second half."),
    ("Q3 FY21", "EM102", 15, "Net Sales were $4.7 billion up 20 percent from the year prior; Underlying Sales were up 15 percent",
     "We also expect the operational, supply chain, and materials inflation environment to remain challenging through the remainder of the fiscal year."),
    ("Q4 FY21", "EM104", 7, "Fourth quarter Underlying Sales were up 7 percent.",
     "For Commercial & Residential Solutions, residential demand is expected to moderate while the commercial and industrial environment is expected to further improve, driving net sales and underlying sales growth to mid-to-high single digits."),
]
# EPS of the quarter and of the year-ago one as the release states them without the items, the text that prints them, the words for the model, and whether
# restructuring is among the items (then the pre-tax margin is taken before it)
RST = "EPS as the company states it without {} (${} reported; the year-ago ${} is on the same basis), and the pre-tax margins before the {} in other deductions"
WITHOUT = {
    "Q3 FY18": (0.88, 0.63, ["Earnings per share from continuing operations, excluding | 0.63 | 0.88 | 40%"], "EPS as the company states it without a $0.24 one-time benefit of the U.S. tax law ($1.12 reported)", False),
    "Q4 FY18": (0.89, 0.77, ["Earnings per share from continuing operations, excluding | 3.38 | 0.89"],
                "EPS as the company states it without a $0.08 discrete tax benefit ($0.97 reported), against the year-ago $0.77 as reported in the same release; both quarters hold first-year acquisition charges", False),
    "Q3 FY19": (0.94, 0.88, ["Earnings per share excluding discrete tax benefits* | 0.88 | 0.94 | 7%"], "EPS as the company states it without a $0.03 discrete tax benefit ($0.97 reported; the year-ago $0.88 is without the $0.24 benefit of the U.S. tax law)", False),
    "Q4 FY19": (1.07, 0.89, ["Earnings per share excluding discrete tax benefits* | 0.89 | 1.07 | 20%"], "EPS as the company states it without $0.09 of discrete tax benefits ($1.16 reported; the year-ago $0.89 is without $0.08)", False),
    "Q1 FY20": (0.67, 0.75, ["Adjusted earnings per share* | 0.75 | 0.67"], RST.format("restructuring and related charges", "0.53", "0.75", "restructuring costs and special advisory fees"), True),
    "Q4 FY20": (1.10, 1.14, ["Adjusted earnings per share* | 1.14 | 1.10 | (4 | )%"], RST.format("restructuring and related charges and certain tax benefits", "1.20", "1.14", "restructuring costs"), True),
    "Q1 FY21": (0.83, 0.67, ["Adjusted earnings per share* | 0.67 | 0.83 | 24%"],
                RST.format("restructuring charges, first-year acquisition accounting charges and fees and an equity investment gain", "0.74", "0.67", "restructuring costs and special advisory fees"), True),
    "Q2 FY21": (0.97, 0.89, ["Adjusted earnings per share* | 0.89 | 0.97 | 9%"], RST.format("restructuring and first-year acquisition accounting charges", "0.93", "0.89", "restructuring costs"), True),
    "Q3 FY21": (1.09, 0.80, ["Adjusted earnings per share* | 0.80 | 1.09 | 36%"], RST.format("restructuring and first-year acquisition accounting charges", "1.04", "0.80", "restructuring costs"), True),
    "Q4 FY21": (1.21, 1.10, ["Adjusted earnings per share* | 1.10 | 1.21 | 10%"], RST.format("restructuring and first-year acquisition accounting charges", "1.11", "1.10", "restructuring costs"), True),
}
ASREP = "EPS as reported: the release's ${}, without restructuring, has no year-ago figure on its basis"
SAID = {"Q1 FY18": "EPS as reported, with $0.07 of tax-law benefits and $0.07 of charges in it: the release's $0.58 also leaves out the benefit of the lower tax rate, which stays",
        "Q2 FY20": ASREP.format("0.89"), "Q3 FY20": ASREP.format("0.80")}
need("EM81", "Actual results for these two charges totaled ($0.07) in the quarter, which were offset by the net tax benefit related to adoption of the Tax Act."), need("EM81", "Earnings per share from continuing operations, excluding | 0.49 | 0.58 | 18%")
need("EM95", "Adjusted earnings per share* | $0.79 - $0.83 | 0.89"), need("EM96", "Adjusted earnings per share* | $0.56 - $0.64 | 0.80")
QEND = {1: "December 31", 2: "March 31", 3: "June 30", 4: "September 30"}
SPAN = {1: "three", 2: "six", 3: "nine", 4: "twelve"}
m = lambda x, s: x / s * 100
D_ = r"\$?\s?\(?[\d,]+\)?"


def statement(doc, nth):
    """The nth table of operating results of a release: this period first, then the year-ago one."""
    s = sec(doc, rf"^Net [Ss]ales \| {D_} \| {D_} \| ", nth)
    s = (s[0], s[1], s[1] + 36)
    g = lambda lab, after=None: row(s, lab, 2, after)[::-1]
    d = dict(sales=g("Net [Ss]ales"), cogs=g("Cost of sales"), sga=g("SG&A expenses"), oth=g("Other deductions, net"), int=g("Interest expense, net"),
             pt=g(r"Earnings (?:from continuing operations )?before income taxes"), tax=g("Income taxes"), sh=g(r"Diluted avg\. shares outstanding"), rs=g("Restructuring costs"))
    lines = [norm(l) for l in ROWS[doc][s[1]:s[2]]]
    d["fee"] = g("Special advisory fees") if any(l.startswith("Special advisory fees") for l in lines) else [0.0, 0.0]
    per = next(l for l in lines if l.startswith("Diluted earnings per "))
    d["eps"] = g("Diluted earnings per (?:share common|common) share") if len(per.split(" | ")) > 2 else g("Earnings from continuing operations", r"^Diluted earnings per share")
    for i in (0, 1):
        assert abs(d["sales"][i] - d["cogs"][i] - d["sga"][i] - d["oth"][i] - d["int"][i] - d["pt"][i]) <= 1, (doc, nth, i)
    d["op"] = [d["sales"][i] - d["cogs"][i] - d["sga"][i] for i in (0, 1)]
    return d


def segments(doc, sales):
    """The segment table whose rows add to these net sales: this period first."""
    n = 0
    while True:
        s = sec(doc, rf"^{THREE_S[0]} \| {D_} \| {D_}$", n)
        s, n = (s[0], s[1], s[1] + 6), n + 1
        if any(norm(l).startswith("Eliminations |") for l in ROWS[doc][s[1]:s[2]]):
            c = len(CHECK.get(FILE[doc], []))
            sg, el = {k: row(s, re.escape(k), 2)[::-1] for k in THREE_S}, row(s, "Eliminations", 2)[::-1]
            if all(abs(sum(v[i] for v in sg.values()) + el[i] - sales[i]) <= 1 for i in (0, 1)):
                return sg
            del CHECK[FILE[doc]][c:]


out, by = [], {p["quarter"]: p for p in sheet["prints"]}
REP = {}                                                            # each quarter as its own release reports it
_c = {k: list(v) for k, v in CHECK.items()}
for q, sid in ((1, "EM72"), (2, "EM75"), (3, "EM76"), (4, "EM78")):
    REP[f"Q{q} FY17"] = {k: v[0] for k, v in statement(sid, 0).items()}
CHECK.clear(), CHECK.update(_c)
for qn, sid, und, uq, outlook in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    d = statement(sid, 0)
    sg = segments(sid, d["sales"])
    need(sid, uq), need(sid, outlook)
    REP[qn], ago = {k: v[0] for k, v in d.items()}, REP[f"Q{q} FY{(fy - 1) % 100}"]
    for k in ("sales", "pt", "eps", "int", "tax", "rs", "fee") + (() if fy == 2019 else ("cogs", "sga", "oth")):
        assert ago[k] == d[k][1], (qn, "year-ago", k, ago[k], d[k][1])
    assert abs(sum(ago[k] - d[k][1] for k in ("cogs", "sga", "oth"))) <= 1, (qn, "the pension standard only moves costs between the lines")
    b = sec(sid, r"^CONSOLIDATED BALANCE SHEETS$")
    cash, std, ltd = (row(b, x, 2)[1] for x in ("Cash and equivalents", "(?:Short-term borrowings and current )?maturities of long-term debt", "Long-term debt"))
    cf = sec(sid, r"^CONSOLIDATED STATEMENTS? OF CASH FLOWS?$")
    cx, bb = (abs(row(cf, x, 2)[1]) for x in ("Capital expenditures", "Purchases of common stock"))
    raw = {k + s_: d[k][i] for k in ("sales", "cogs", "sga", "pt", "eps") for i, s_ in ((0, ""), (1, "_prior"))}
    raw["underlying_pct"] = und
    note, items = "; " + SAID[qn] if qn in SAID else "", [0.0, 0.0]
    if qn in WITHOUT:
        e, e0, quotes, w, rst = WITHOUT[qn]
        for t in quotes:
            need(sid, t)
        assert f"${raw['eps']:.2f} reported" in w, (qn, "the reported EPS")
        assert fy != 2021 or qn == "Q2 FY21" or qn == "Q3 FY21" or e0 == by[f"Q{q} FY20"]["raw"]["eps"], (qn, "the year-ago company figure")
        raw.update(eps=e, eps_prior=e0)
        if rst:
            items = [d["rs"][i] + d["fee"][i] for i in (0, 1)]
            raw.update(items=items[0], items_prior=items[1])
        note = "; " + w
    om, pm = [m(d["op"][i], d["sales"][i]) for i in (0, 1)], [m(d["pt"][i] + items[i], d["sales"][i]) for i in (0, 1)]
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": r4(d["sales"][0] / 1000), "sales_pct": pct(d["sales"][1], d["sales"][0]), "underlying_pct": und, "underlying_quote": uq,
         "op_margin": round(om[0], 2), "op_margin_bp": round((om[0] - om[1]) * 100 + 0.0, 1), "pt_margin": round(pm[0], 2), "pt_margin_bp": round((pm[0] - pm[1]) * 100 + 0.0, 1),
         "eps_q": raw["eps"], "eps_q_prior": raw["eps_prior"], "eps_pct": pct(raw["eps_prior"], raw["eps"]),
         "segments_note": ", ".join(f"{n} {pct(v[1], v[0]):+.1f}%" for n, v in sg.items()),
         "items_note": f"restructuring costs ${d['rs'][0]:.0f}M vs ${d['rs'][1]:.0f}M{note}",
         "diluted_shares_m": d["sh"][0], "net_debt_m": std + ltd - cash, "net_debt_date": f"{QEND[q]}, {fy - (q == 1)}",
         "capex_note": f"${cx:,.0f}M in the {SPAN[q]} months to {QEND[q]}, {fy - (q == 1)}",
         "buyback_note": f"${bb:,.0f}M of shares bought in the {SPAN[q]} months to {QEND[q]}, {fy - (q == 1)}",
         "outlook": outlook, "next_print": f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d} results (the next quarterly release)"}
    if q == 4:
        a = statement(sid, 1)
        ag, im = segments(sid, a["sales"]), a["rs"][0] + a["fee"][0] if fy >= 2019 else 0
        what = {2018: "", 2019: " and restructuring costs", 2020: ", restructuring costs and special advisory fees", 2021: " and restructuring costs"}[fy]
        _, e, basis = NEWCO[fy]
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": e, "eps_gaap": a["eps"][0], "eps_basis": basis, "revenue_usd_b": r4(a["sales"][0] / 1000),
                          "diluted_shares_m": a["sh"][0], "sales_growth": pct(a["sales"][1], a["sales"][0]), "op_margin": round(m(a["op"][0], a["sales"][0]), 2),
                          "pretax_margin": round(m(a["pt"][0] + im, a["sales"][0]), 2),
                          "pretax_margin_note": f"earnings before income taxes{what}, ${a['pt'][0] + im:,.0f}M on ${a['sales'][0]:,.0f}M of net sales",
                          "tax_rate": r4(a["tax"][0] / a["pt"][0]), "tax_note": f"${a['tax'][0]:,.0f}M on reported earnings before income taxes of ${a['pt'][0]:,.0f}M",
                          "groups": [[n, v[0], pct(v[1], v[0])] for n, v in ag.items()], "groups_basis": f"FY{fy % 100:02d} segment sales before eliminations, $M ({sid})"}
        assert all(abs(sum(REP[f"Q{i} FY{fy % 100}"][k] for i in (1, 2, 3, 4)) - a[k][0]) <= 2 for k in ("sales", "cogs", "sga", "pt", "rs", "fee")), (qn, "the quarters add to the year")
    by[qn] = p
    out.append(p)
# the pre-tax margins the releases print, one decimal, as reported
rep = lambda qn: m(REP[qn]["pt"], REP[qn]["sales"])
for qn, sid, t, v in (("Q1 FY18", "EM81", "Pretax margin (GAAP) | 14.4% | 13.2% | (120) bps", 13.2), ("Q2 FY18", "EM83", "Pretax margin (GAAP) | 15.8% | 15.5% | (30) bps", 15.5),
                      ("Q3 FY18", "EM84", "Pretax margin (GAAP) | 15.4% | 17.2% | 180 bps", 17.2), ("Q4 FY18", "EM85", "Pretax margin (GAAP) | 15.5% | 15.1% | (40) bps", 15.1),
                      ("Q1 FY19", "EM87", "Pretax margin (GAAP) | 13.2% | 14.2% | 100 bps", 14.2), ("Q2 FY19", "EM89", "Pretax margin (GAAP) | 15.5% | 14.8% | (70) bps", 14.8),
                      ("Q3 FY19", "EM90", "Pretax margin (GAAP) | 17.2% | 16.4% | (80) bps", 16.4), ("Q4 FY19", "EM92", "Pretax margin (GAAP) | 15.1% | 16.6% | 150 bps", 16.6),
                      ("Q1 FY20", "EM94", "Pretax margin (GAAP) | 14.2% | 10.2% | (400) bps", 10.2), ("Q2 FY20", "EM95", "Pretax margin (GAAP) | 14.8% | 16.6% | 180 bps", 16.6),
                      ("Q3 FY20", "EM96", "Pretax margin (GAAP) | 16.4% | 11.7% | (470) bps", 11.7), ("Q4 FY20", "EM98", "Pretax margin (GAAP) | 16.6% | 16.8% | 20 bps", 16.8),
                      ("Q1 FY21", "EM100", "Pretax margin (GAAP) | 10.2% | 13.5% | 330 bps", 13.5), ("Q2 FY21", "EM101", "Pretax margin (GAAP) | 16.6% | 16.6% | –bps | ~ 15.5%", 16.6),
                      ("Q3 FY21", "EM102", "Pretax margin (GAAP) | 11.7% | 16.7% | 500 bps | 16%", 16.7), ("Q4 FY21", "EM104", "Pretax margin (GAAP) | 16.8% | 16.7% | (10) bps", 16.7)):
    need(sid, t)
    assert abs(rep(qn) - v) < 0.0551, (qn, rep(qn))
sheet["prints"] += out


# ── guides for the fiscal year and for the next quarter ──
def guide(sid, fy, doc, quotes, **k):
    src = sid.rstrip("mx")
    return {"fy": fy, "published": pub(src), "source": src, "doc": doc, "quote": " / ".join(norm(need(sid, q)) for q in quotes), **k}


s20 = STM["EM99"][2020]
e20 = s20["pt"] + s20["int"] + 304                                  # the release's $304M of restructuring and related actions, cost of sales included
B20 = dict(op_margin_base=[round(m(e20, s20["sales"]), 2), f"FY20's: ${s20['pt']:,.0f}M of pre-tax earnings, ${s20['int']:,.0f}M of net interest and $304M of restructuring and related costs, on ${s20['sales']:,.0f}M"],
           margin_name="Adjusted EBIT margin without restructuring and first-year acquisition accounting charges")
GP = "full-year GAAP earnings per share"
T18 = GP + ", with {} in it; no range without {} is printed"
A20, A21 = "the company's figure without restructuring costs and discrete tax items", "the company's figure without restructuring costs, first-year acquisition accounting charges and an equity investment gain"
nq = lambda q, lo, hi: {"quarter": q, "pct": [lo, hi]}
GUIDES = [
    guide("EM81", 2018, "Q1 FY18 release", ["Total Emerson net sales are now expected to be up 11 to 13 percent with underlying sales up 5 to 7 percent", "We are increasing our GAAP earnings per share guidance to $3.05 to $3.15 from prior guidance of $2.66 to $2.86."],
          eps_guide=[3.05, 3.15], eps_note=T18.format("$0.07 of one-time and $0.15 of lasting tax-law benefits and $0.07 of charges", "them"), underlying=[5, 7], reported=[11, 13]),
    guide("EM82", 2018, "Q1 FY18 10-Q", ["Consolidated net sales are expected to be up 11 to 13 percent, with underlying sales up 5 to 7 percent", "Earnings per share are expected to be $3.05 to $3.15",
          "For the second quarter of 2018, consolidated net sales are expected to be up approximately 18 percent, with underlying sales up approximately 7 percent"],
          eps_guide=[3.05, 3.15], eps_note=T18.format("$0.07 of one-time and $0.15 of lasting tax-law benefits and $0.07 of charges", "them"), underlying=[5, 7], reported=[11, 13], q_underlying=nq("Q2 FY18", 7, 7)),
    guide("EM83", 2018, "Q2 FY18 release", ["Total Emerson net sales growth is now expected to be approximately 13 percent", "expected to be approximately 7 percent, with Automation Solutions up 8 percent", "The GAAP earnings per share guidance range is increased to $3.10 to $3.20 from prior guidance of $3.05 to $3.15."],
          eps_guide=[3.10, 3.20], eps_note=T18.format("the first quarter's one-time tax-law benefit and charges", "them"), underlying=[7, 7], reported=[13, 13]),
    guide("EM84", 2018, "Q3 FY18 release", ["Total Emerson net sales growth is now expected to be approximately 14 percent", "total Emerson underlying sales growth is expected to be approximately 7.5 percent", "GAAP earnings per share guidance is increased to $3.30 to $3.40 from prior guidance of $3.10 to $3.20."],
          eps_guide=[3.30, 3.40], eps_note=T18.format("a further $0.24 one-time tax-law benefit", "it"), underlying=[7.5, 7.5], reported=[14, 14]),
    guide("EM85", 2019, "Q4 FY18 release", ["Net Sales Growth | 6 – 9% | GAAP EPS | $3.55 – $3.70", "Underlying Sales Growth | 4 – 7%"], eps_guide=[3.55, 3.70], eps_note=GP, underlying=[4, 7], reported=[6, 9]),
    guide("EM86", 2019, "FY2018 10-K", ["Consolidated net sales are expected to be up 6 to 9 percent, with underlying sales up 4 to 7 percent", "Reported earnings per share are expected to be $3.55 to $3.70"], eps_guide=[3.55, 3.70], eps_note=GP, underlying=[4, 7], reported=[6, 9]),
    guide("EM87", 2019, "Q1 FY19 release", ["GAAP earnings per share range is increased 5 cents to $3.60 to $3.75", "Net Sales Growth | 7 – 10%", "Underlying Sales Growth | 4 – 7%"], eps_guide=[3.60, 3.75], eps_note=GP, underlying=[4, 7], reported=[7, 10]),
    guide("EM89", 2019, "Q2 FY19 release", ["The high end of the GAAP earnings per share range is reduced 5 cents to $3.60 to $3.70", "Net Sales Growth | 7 – 8.5%", "Underlying Sales Growth | 4 – 5.5%"], eps_guide=[3.60, 3.70], eps_note=GP, underlying=[4, 5.5], reported=[7, 8.5]),
    guide("EM90", 2019, "Q3 FY19 release", ["The GAAP earnings per share range is expected to be $3.60 to $3.70", "Net Sales Growth | ~6%", "Underlying Sales Growth | ~3%"], eps_guide=[3.60, 3.70], eps_note=GP, underlying=[3, 3], reported=[6, 6]),
    guide("EM91", 2019, "8-K of 2019-10-01", ["The Company today also reaffirmed its full year 2019 GAAP earnings per share guidance of $3.60 to $3.70."], eps_guide=[3.60, 3.70], eps_note=GP),
    guide("EM92", 2020, "Q4 FY19 release", ["with Emerson net sales down 3 percent to up 1 percent and underlying sales down 2 percent to up 2 percent.", "2020 Adjusted EPS Range | $3.48 to $3.72"], eps_guide=[3.48, 3.72], eps_note=A20, underlying=[-2, 2], reported=[-3, 1]),
    guide("EM93", 2020, "FY2019 10-K", ["with consolidated net sales expected to be down 3 percent to up 1 percent and underlying sales down 2 percent to up 2 percent"], underlying=[-2, 2], reported=[-3, 1]),
    guide("EM94", 2020, "Q1 FY20 release", ["Net Sales Growth | (2%) - 2% | Adjusted EPS | $3.55 - $3.80", "Underlying Sales Growth | (2%) - 2%", "GAAP earnings per share guidance is $3.27 to $3.52."], eps_guide=[3.55, 3.80], eps_note=A20, underlying=[-2, 2], reported=[-2, 2]),
    guide("EM95", 2020, "Q2 FY20 release", ["Net Sales Growth | (11%) - (9%) | Adjusted EPS | $3.00 - $3.20", "Underlying Sales Growth | (9%) - (7%)", "GAAP earnings per share guidance is $2.62 to $2.82."], eps_guide=[3.00, 3.20], eps_note=A20, underlying=[-9, -7], reported=[-11, -9]),
    guide("EM96", 2020, "Q3 FY20 release", ["Net Sales Growth | (10%) - (9%) | Adjusted EPS | $3.20 - $3.35", "Underlying Sales Growth | (9%) - (7.5%)", "GAAP earnings per share guidance is $2.80 to $2.95."], eps_guide=[3.20, 3.35], eps_note=A20, underlying=[-9, -7.5], reported=[-10, -9]),
    guide("EM98", 2021, "Q4 FY20 release", ["Net Sales Growth | 1% - 4%", "Underlying Sales Growth | (1%) - 2%", "Adjusted EPS | $3.45 +/- $.05", "GAAP EPS | $3.11 +/- $.05"], eps_guide=[3.40, 3.50], eps_note=A21.replace(", first", " and first").replace(" and an equity investment gain", ""), underlying=[-1, 2], reported=[1, 4]),
    guide("EM99", 2021, "FY2020 10-K", ["consolidated net sales are expected to be up 1 to 4 percent, with underlying sales down 1 to up 2 percent", "are expected to be $3.40 to $3.50."], eps_guide=[3.40, 3.50], eps_note=A21.replace(", first", " and first").replace(" and an equity investment gain", ""), underlying=[-1, 2], reported=[1, 4]),
    guide("EM100", 2021, "Q1 FY21 release", ["Net Sales Growth | 4% - 8%", "Underlying Sales Growth | flat - 4%", "Adjusted earnings per share* | $3.60 - $3.80"], eps_guide=[3.60, 3.80], eps_note=A21, underlying=[0, 4], reported=[4, 8]),
    guide("EM101", 2021, "Q2 FY21 release", ["Net Sales Growth | 6% - 9%", "Underlying Sales Growth | 3% - 6%", "Adjusted earnings per share* | $3.85 - $3.95", "Adjusted EBIT | ~17.5%"], eps_guide=[3.85, 3.95], eps_note=A21, underlying=[3, 6], reported=[6, 9], op_margin=[17.5, 17.5], **B20),
    guide("EM102", 2021, "Q3 FY21 release", ["Net Sales Growth | 9% - 10%", "Underlying Sales Growth | 5% - 6%", "Adjusted earnings per share* | $4.06 - $4.08", "Adjusted EBIT | 18%"], eps_guide=[4.06, 4.08], eps_note=A21, underlying=[5, 6], reported=[9, 10], op_margin=[18, 18], **B20),
    guide("EM103", 2021, "8-K of 2021-10-12", ["Emerson reaffirmed previously announced fiscal year 2021 underlying sales guidance and adjusted EPS guidance.", "Reported (GAAP) | 9% - 10%", "Underlying (non-GAAP) | 5% - 6%", "Adjusted Earnings Per Share | $4.06 - $4.08"],
          eps_guide=[4.06, 4.08], eps_note=A21, underlying=[5, 6], reported=[9, 10]),
    guide("EM104", 2022, "Q4 FY21 release", ["Net Sales Growth | 5% to 7%", "Underlying Sales Growth | 6% to 8%", "GAAP EPS | $4.21 to $4.36", "Quarter 1, 2022 Guidance", "Underlying Sales Growth | 7% to 9%"],
          eps_guide=[4.21, 4.36], eps_note="reported EPS: the company's adjusted $4.82-4.97 also leaves out the amortization of intangibles, which recurs", underlying=[6, 8], reported=[5, 7], q_underlying=nq("Q1 FY22", 7, 9)),
    guide("EM105", 2022, "8-K of 2021-11-15", ["Emerson has increased its fiscal year 2022 and first quarter 2022 GAAP EPS guidance by $0.58 solely to reflect this distribution. Prior GAAP EPS guidance for fiscal year 2022 was $4.21 to $4.36 and is now $4.79 to $4.94."],
          eps_guide=[4.21, 4.36], eps_note="reported EPS without the $0.58 gain on a distribution, which alone lifts the reported range to $4.79-4.94"),
    guide("EM106", 2022, "FY2021 10-K", ["consolidated net sales are expected to be up 5 to 7 percent, with underlying sales up 6 to 8 percent", "Earnings per share are expected to be $4.79 to $4.94"], underlying=[6, 8], reported=[5, 7]),
]
sheet["guides"] += GUIDES

# ── the monthly orders and the deals: display only ──
NOTES = []
cell = lambda c: re.sub(r"\((\d+)\)", r"-\1", c.strip().replace("–", "-"))
for sid, ym in ORDERS_NEW:
    month, doc = MON(ym), sid + "m"
    s = sec(doc, r"^Total Emerson\*? \| ")
    line = need(doc, ROWS[doc][s[1]].strip())
    i = next(i for i in range(s[1], 0, -1) if ROWS[doc][i].startswith("Automation Solutions |"))
    last = [x.strip() for x in norm(ROWS[doc][i - 1]).split("|")][-1]
    assert last.startswith(month.split()[0][:3]) and last.endswith(ym[2:4]), (sid, last)
    assert re.search(r"trailing (?:3|three)-month averages?,.*excluding (?:other )?acquisitions and divestitures", ROWS[doc][i - 2], re.I), (sid, ROWS[doc][i - 2])
    cells = [cell(c) for c in line.split(" | ")]
    assert len(cells) == 4, (sid, line)
    NOTES.append({"published": pub(sid), "source": sid, "topic": "orders", "month": month, "total": cells[3],
                  "text": f"Emerson's orders in the three months to {month}, currency included, against a year earlier (percent): {cells[3]}, after {cells[2]} the month before"})
deal = lambda sid, doc, text, q, **k: NOTES.append({"published": pub(sid), "source": sid, "topic": "deal", "text": text, "quote": norm(need(doc, q)), **k})
deal("EM83", "EM83", "The agreed purchase of the Tools & Test business", "the recently announced $810 million Tools & Test acquisition, expected to close in the fiscal fourth quarter.")
deal("EM84", "EM84", "The purchases of the Tools & Test business and of Aventics, completed", "Closed Tools & Test and Aventics acquisitions early in the fourth quarter", ends=True)
deal("EM85", "EM85", "The agreed purchase of GE Intelligent Platforms", "does not include the impact of the GE Intelligent Platforms acquisition, which is expected to close in the first half of 2019.")
deal("EM88", "EM88", "The purchase of Intelligent Platforms, completed", "On January 31, 2019, the Company completed the acquisition of Intelligent Platforms, a division of General Electric, for approximately $160 net of cash acquired.", ends=True)
deal("EM97", "EM97", "The agreed purchase of Open Systems International", "today announced it has agreed to acquire Open Systems International, Inc. (OSI Inc.) for $1.6 billion in an all cash transaction.")
deal("EM98", "EM98", "The purchase of Open Systems International, completed", "Note 1: OSI Inc. closed on Oct. 1, 2020.", ends=True)
deal("EM103", "EM103", "The agreed AspenTech transaction: Emerson puts in businesses of its own and $6.0 billion for 55% of a new listed company", "As a result of the Transactions, Emerson and Emerson Sub will collectively own 55% of the outstanding shares of Newco Stock (calculated on a fully diluted basis) as of the Closing")
need("EM103", "Emerson will contribute $6,014,000,000 in cash")
NOTES.sort(key=lambda x: x["published"])
sheet["notes"] += NOTES

# ── dividends: from the 10-K that reports the Board's vote; for 2021 from the release that declares it ──
VOTE = "the Board of Directors voted to increase the quarterly cash dividend {} percent, to an annualized rate of ${} per share."
sheet["dividends"] += [{"published": pub(s), "source": s, "quarterly": q, "quote": need(s, t), "note": f"${money(q)} a quarter, raised in November {y}"} for s, q, y, t in (
    ("EM86", 0.49, 2018, "In November 2018, " + VOTE.format(1, "1.96")), ("EM93", 0.50, 2019, "In November 2019, " + VOTE.format(2, "2.00")), ("EM99", 0.505, 2020, "In November 2020, " + VOTE.format(1, "2.02")),
    ("EM104", 0.515, 2021, "Declared increase of quarterly cash dividend to $0.515 per share of common stock payable December 10, 2021"))]

# ── vintages ──
END = "to provide innovative solutions for customers in a wide range of industrial, commercial and consumer markets around the world."
W1 = "has evolved through internal growth and strategic acquisitions and divestitures from a regional manufacturer of electric motors and fans into a global leader that brings technology and engineering together " + END
W2 = "is a global leader that designs and manufactures products and delivers services that bring technology and engineering together " + END
WHY = {"EM86": W1, "EM93": W1, "EM99": W2, "EM106": W2}
R1 = "In the past, our operations have been exposed to significant volatility due to changes in general economic conditions, recessions or adverse conditions in the end markets we serve."
R2 = "In the past, our operations have been exposed to significant volatility due to changes in general economic conditions or consumer preferences, recessions or adverse conditions in the end markets we serve."
RISK = {"EM86": R1, "EM93": R1, "EM99": R2, "EM106": R2}
CP = "server or cloud provider breaches"
ZEDI = "Zedi, which offers a cloud-based supervisory control and data acquisition platform that helps oil and gas producers optimize and manage their operations"
CC = {"EM99": "increased public awareness and concern regarding global climate change may result in more international, federal, and/or state or other stakeholder requirements or expectations",
      "EM106": "We must anticipate and respond to market and technological changes driven by broader trends such as decarbonization and electrification efforts in response to climate change."}
CHAN = "The principal worldwide distribution channel for Automation Solutions is a direct sales force"
VINT = []
for sid, y in NK.items():
    t = TXT[load(sid)]
    for w in (r"\bcyclical", r"e-commerce", r"\bstreaming", r"electric vehicle", r"\bcrypto", r"bitcoin", r"blockchain"):
        assert not re.search(w, t, re.I), (sid, w)
    assert len(re.findall(r"\bcloud", t, re.I)) == (1 if y == 2018 else 2), sid
    if y <= 2019:
        assert not re.search(r"climate change|greenhouse|decarboni", t, re.I), sid
    CO[y] = NEWCO[y]
    ONE_OFF[str(y)] = TEST[str(y)]
    said = {str(k): v[2] for k, v in CO.items()}
    eps, rev, sh, de, ds, srcs = history(sid)
    a, a0 = STM[sid][y], STM[sid][y - 1]
    s = sec(sid, rf"^{THREE_S[0]} \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| ", 0)
    s = (s[0], s[1], s[1] + 11)
    gr, el = {n: row(s, n, 3) for n in THREE_S}, row(s, "Eliminations/Interest", 3)
    assert all(abs(sum(v[i] for v in gr.values()) + el[i] - STM[sid][y - 2 + i]["sales"]) <= 1 for i in range(3)), (sid, "segments")
    im = a["rs"] + a["fee"] if y >= 2019 else 0
    what = {2018: "", 2019: " and restructuring costs", 2020: ", restructuring costs and special advisory fees", 2021: " and restructuring costs"}[y]
    own = {k: v for k, v in de.items() if v["basis"] != "GAAP"}
    old = {"2012", "2013"}
    law = " (the $0.30 net benefit of the tax law of December 2017 stays in: no figure without it is given)"
    texts = [f"{k} (${money(eps[k])}, reported ${v['gaap']:.2f}) is the company's own figure {said[k]}{law if k == '2018' else ''}" for k, v in own.items() if k not in old] + \
        [f"{k} (${money(eps[k])}) is the company's own figure {said[k]}, with the businesses since discontinued in it (${v['gaap']:.2f} from continuing operations with the charges; no figure without both is given)" for k, v in own.items() if k in old]
    assert all(v["divided_by"] == 1 for v in de.values())
    VINT.append({"published": pub(sid), "doc": SRC[sid][2], "sources": srcs, "fy_label": f"FY{y % 100:02d}", "company": "Emerson Electric Co.", "exchange": "NYSE", "symbol": "EMR",
                 "business_line": f"industrial technology ({'; '.join(THREE_S)})",
                 "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds,
                 "normalization": "GAAP diluted EPS from continuing operations, but " + ", and ".join(texts),
                 "pe_window_start": None, "one_off_test": {k: {"source": x[0], "item_m": x[1], "income_m": x[2], "note": x[3]} for k, x in ONE_OFF.items() if k in eps},
                 "prev_fy_sales_growth": pct(a0["sales"], a["sales"]), "prev_fy_op_margin": round(m(a["sales"] - a["cogs"] - a["sga"], a["sales"]), 2), "prev_fy_pretax_margin": round(m(a["pt"] + im, a["sales"]), 2),
                 "prev_fy_pretax_margin_note": f"earnings before income taxes{what}, ${a['pt'] + im:,.0f}M on ${a['sales']:,.0f}M of net sales",
                 "tax_rate": r4(a["tax"] / a["pt"]), "tax_note": f"${a['tax']:,.0f}M on reported earnings before income taxes of ${a['pt']:,.0f}M ({sid})",
                 "groups": [[n, v[2], pct(v[1], v[2])] for n, v in gr.items()], "groups_basis": f"FY{y % 100:02d} segment sales before eliminations, $M ({sid})",
                 "why": "DURABLE: the 10-K does not call its business cyclical. The business: Emerson '" + need(sid, WHY[sid]).rstrip(".") + "'; the risk: '" + need(sid, RISK[sid]).rstrip(".") + "'"})
    need(sid, CHAN), need(sid, CP)
    if y >= 2019:
        need(sid, ZEDI)
    reads = VINT[-1]["theme_reads"] = {
        "CLOUD": f"does not apply: the FY{y} 10-K names the cloud only in '{CP}', a computer risk," + (" and in a purchased software product that is 'cloud-based'," if y >= 2019 else "") + " and Emerson sells control software and equipment, not storage, servers or data-center outsourcing",
        "ECOMMERCE": f"does not apply: Emerson runs no stores, the FY{y} 10-K does not contain the word 'e-commerce', and its largest business sells through 'a direct sales force'",
        "STREAMING": f"does not apply: Emerson owns no network or pay-TV service, and the FY{y} 10-K does not contain the word 'streaming'",
        "ENERGY_TRANSITION": "does not apply: Emerson owns no reserves or refineries but sells measurement and control products to those who do, and the FY" + (
            f"{y} 10-K does not contain the words 'climate change' or 'greenhouse'" if y <= 2019 else
            f"{y} 10-K names climate change as a source of reporting requirements and environmental rules" if y == 2020 else
            f"{y} 10-K names 'decarbonization and electrification efforts in response to climate change' as trends its products must follow, not as a loss of reserves")}
    if sid in CC:
        need(sid, CC[sid])
    if y >= 2019:                                                   # EV goes live on 2020-01-01 and CRYPTO on 2020-10-21, both under the FY2019 10-K
        reads["EV"] = f"does not apply: Emerson makes no powertrains, auto parts or fuel, sells to 'automotive' makers only as one of many customers of its factory automation, and the FY{y} 10-K does not contain the words 'electric vehicle'"
        reads["CRYPTO"] = f"does not apply: Emerson is no payments network, bank or exchange, and the FY{y} 10-K does not contain the words 'crypto', 'bitcoin' or 'blockchain'"
        need(sid, "including automotive, medical devices, business and consumer electronics, and textile manufacturing.")
for p in out:                                        # the full year of a Q4 release is the 10-K's that follows
    if "fy_actual" in p:
        a = p["fy_actual"]
        v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
        for k in ("revenue_usd_b", "eps_normalized", "diluted_shares_m"):
            assert v[k][str(a["fy"])] == a[k], (p["quarter"], k, v[k][str(a["fy"])], a[k])
        assert a["eps_gaap"] == v["eps_detail"][str(a["fy"])]["gaap"]
        assert v["prev_fy_op_margin"] == a["op_margin"] and v["prev_fy_pretax_margin"] == a["pretax_margin"] and v["groups"] == a["groups"] and v["tax_rate"] == a["tax_rate"], p["quarter"]
sheet["history_vintages"] += VINT
# no filing of 2018-2021 read names Rockwell: the note on the proposal of November 2017 stands as the FY2017 10-K describes it until the next deal note
assert not [k for k in NEW if re.search("rockwell", TXT.get(k, "") + TXT.get(k + "m", ""), re.I)]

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
with open(os.path.join(DIR, "checklist_emr_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {len(sheet['guides'])} guides, {len(sheet['notes'])} notes, {sum(map(len, CHECK.values()))} strings on the checklist")
