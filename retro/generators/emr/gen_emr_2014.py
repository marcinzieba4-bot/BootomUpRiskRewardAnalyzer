#!/usr/bin/env python3
"""
Extend retro/facts/EMR.json (Emerson Electric Co., NYSE: EMR, CIK 32604) with 2014-2017, asserting every 2008-2013 fact unchanged
(retro/README.md, "EMR 2014-2017"). The readers and the older 10-Ks' tables are the code of gen_emr.py and gen_emr_2010.py, taken from their source.

    (the downloads of gen_emr.py and gen_emr_2010.py into DIR first: the ten-year histories reach back to FY2005)
    python3 retro/tools/edgar.py fetch 32604 DIR --from 2014-02-01 --to 2018-01-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/emr/gen_emr_2014.py DIR       # -> retro/facts/EMR.json, DIR/checklist_emr_2014.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_emr_2014.json

The sheet is read as it stands and cut at 2013-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_emr_2010.py writes. To rebuild from
nothing, run gen_emr.py, gen_emr_2010.py, then this file. Every figure is read from its own row by label. Asserted: the segments less eliminations
add to net sales; the lines of each statement add to pre-tax earnings; each year-ago quarter equals that quarter's own release or, from fiscal 2017
and for the fourth quarter of 2016, the recast quarters of the 8-K of 2016-12-19; the quarters add to the year; the margins equal the ones the
releases print; each full year agrees between the release and the 10-K; the 10-Ks' price tables equal Yahoo's. Only filings dated to 2017-12-31 are read.

One-offs. EPS is the company's own figure without them where a release or a 10-K gives one on continuing operations (the ACN rule). The pre-tax margin
of those periods is taken before the items that have a line of their own in the release's statement or in its table of other deductions: a goodwill
impairment (raw 'impairment'), or the net of gains on divestitures and separation costs (raw 'items', a net charge positive).
Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_emr.py"), encoding="utf-8").read()
_s10 = open(os.path.join(HERE, "gen_emr_2010.py"), encoding="utf-8").read()


def _run(src, a, b, name):
    exec(compile(src[src.index(a):src.index(b)], os.path.join(HERE, name), "exec"), globals())


RANGE_START, RANGE_END = "2014-01-01", "2017-12-31"
BASE_SHA = "33ab53563c0e010e493a3ab1e2caad4ef971c1a1e6d9067d4c92f15059570ec3"
_run(_src, "import datetime as dt", "FILE, TXT, ROWS, CHECK", "gen_emr.py")
_run(_s10, "R8 = \"results (8-K)\"", "SRC.update(NEW)", "gen_emr_2010.py")      # the 2010-2013 sources
SRC.update(NEW)
OLD = set(SRC)
NEW = {
    "EM53": ("0000032604-14-000006", "eightk", f"Q1 FY2014 {R8}", "the Q1 FY2014 print and the FY2014 guide"),
    "EM54": ("0000032604-14-000021", "eightk", f"Q2 FY2014 {R8}", "the Q2 FY2014 print and the FY2014 guide"),
    "EM55": ("0000032604-14-000032", "eightk", f"Q3 FY2014 {R8}", "the Q3 FY2014 print and the FY2014 guide"),
    "EM56": ("0000032604-14-000042", "eightk", f"Q4 and full-year FY2014 {R8}", "the Q4 FY2014 print, the FY2014 figures and the FY2015 guide"),
    "EM57": ("0000032604-14-000048", "tenk", "FY2014 Form 10-K", "the FY2014 history vintage: FY2010-FY2014; the business and risk sentences; the FY2015 outlook; the $0.47 dividend; a possible sale of the power transmission business"),
    "EM58": ("0000032604-15-000008", "eightk", f"Q1 FY2015 {R8}", "the Q1 FY2015 print and the FY2015 guide; the power transmission sale closed"),
    "EM59": ("0000032604-15-000022", "eightk", f"Q2 FY2015 {R8}", "the Q2 FY2015 print and the FY2015 guide"),
    "EM60": ("0000032604-15-000030", "eightk", "Network Power spin-off plan (8-K)", "the plan to spin off Network Power (display only)"),
    "EM61": ("0000032604-15-000034", "eightk", f"Q3 FY2015 {R8}", "the Q3 FY2015 print and the FY2015 guide"),
    "EM62": ("0000032604-15-000047", "eightk", f"Q4 and full-year FY2015 {R8}", "the Q4 FY2015 print, the FY2015 figures and the FY2016 guide"),
    "EM63": ("0000032604-15-000051", "tenk", "FY2015 Form 10-K", "the FY2015 history vintage: FY2011-FY2015; the business and risk sentences; the FY2016 outlook; the $0.475 dividend"),
    "EM64": ("0000032604-16-000060", "eightk", f"Q1 FY2016 {R8}", "the Q1 FY2016 print and the FY2016 and Q2 FY2016 guides"),
    "EM65": ("0000032604-16-000082", "eightk", f"Q2 FY2016 {R8}", "the Q2 FY2016 print and the FY2016 and Q3 FY2016 guides"),
    "EM66": ("0000032604-16-000091", "eightk", f"Q3 FY2016 {R8}", "the Q3 FY2016 print and the FY2016 guide; the agreed sales of Network Power and of the motors, drives and power generation businesses"),
    "EM67": ("0000950138-16-001272", "eightk", "Valves & Controls purchase agreement (8-K)", "the agreed purchase of Pentair's Valves & Controls business (display only)"),
    "EM68": ("0000032604-16-000101", "eightk", f"Q4 and full-year FY2016 {R8}", "the Q4 FY2016 print, the FY2016 figures, FY2015 net sales without the discontinued businesses and the FY2017 guide"),
    "EM69": ("0000032604-16-000105", "tenk", "FY2016 Form 10-K", "the FY2016 history vintage: FY2012-FY2016; FY2015 EPS without the divestiture gains; the business and risk sentences; the FY2017 outlook; the $0.48 dividend"),
    "EM70": ("0000032604-16-000111", "eightk", "Network Power sale completed (8-K)", "the completed sale of Network Power (display only)"),
    "EM71": ("0000032604-16-000113", "eightk", "Supplemental historical segment information (8-K)", "fiscal 2016 sales by the new segments; the recast quarters of fiscal 2015 and 2016"),
    "EM72": ("0000032604-17-000004", "eightk", f"Q1 FY2017 {R8}", "the Q1 FY2017 print and the FY2017 guide"),
    "EM73": ("0000032604-17-000007", "tenq", "Q1 FY2017 Form 10-Q", "the completed sale of the motors, drives and power generation businesses (display only)"),
    "EM74": ("0000950138-17-000361", "eightk", "Valves & Controls purchase completed (8-K)", "the completed purchase of Valves & Controls (display only)"),
    "EM75": ("0000032604-17-000020", "eightk", f"Q2 FY2017 {R8}", "the Q2 FY2017 print and the FY2017 guide"),
    "EM76": ("0000032604-17-000031", "eightk", f"Q3 FY2017 {R8}", "the Q3 FY2017 print and the FY2017 guide"),
    "EM77": ("0000032604-17-000040", "eightk", "Preliminary Q4 FY2017 results (8-K)", "the FY2017 EPS before the results"),
    "EM78": ("0000032604-17-000042", "eightk", f"Q4 and full-year FY2017 {R8}", "the Q4 FY2017 print, the FY2017 figures and the FY2018 guide"),
    "EM79": ("0000950103-17-011227", "eightk", "Proposal to Rockwell Automation (8-K)", "the proposal to buy Rockwell Automation (display only)"),
    "EM80": ("0000032604-17-000046", "tenk", "FY2017 Form 10-K", "the FY2017 history vintage: FY2013-FY2017; the business and risk sentences; the FY2018 outlook; the $0.485 dividend"),
}
# the monthly order 8-Ks (item 7.01)
ORD = """2013-12 0000032604-14-000004|2014-01 0000032604-14-000014|2014-02 0000032604-14-000016|2014-03 0000032604-14-000019|2014-04 0000032604-14-000026
2014-05 0000032604-14-000028|2014-06 0000032604-14-000030|2014-07 0000032604-14-000036|2014-08 0000032604-14-000038|2014-09 0000032604-14-000040
2014-10 0000032604-14-000050|2014-11 0000032604-14-000054|2014-12 0000032604-15-000005|2015-01 0000032604-15-000016|2015-02 0000032604-15-000018
2015-03 0000032604-15-000020|2015-04 0000032604-15-000026|2015-05 0000032604-15-000028|2015-06 0000032604-15-000032|2015-07 0000032604-15-000038
2015-08 0000032604-15-000040|2015-09 0000032604-15-000045|2015-11 0000032604-15-000057|2016-01 0000032604-16-000078|2016-02 0000032604-16-000080
2016-04 0000032604-16-000087|2016-05 0000032604-16-000089|2016-08 0000032604-16-000099|2016-11 0000032604-16-000115|2016-12 0000032604-17-000002
2017-02 0000032604-17-000016|2017-03 0000032604-17-000018|2017-04 0000032604-17-000025|2017-05 0000032604-17-000027|2017-06 0000032604-17-000029
2017-08 0000032604-17-000038|2017-11 0000032604-17-000051"""
GUIDE_MONTHS = {"2015-02", "2015-03", "2015-11", "2016-02"}                         # these 8-Ks also guide a quarter's underlying sales in numbers
ORDERS_NEW, EMO = [], {}
for i, x in enumerate(ORD.replace("\n", "|").split("|")):
    ym, acc = x.split()
    sid = EMO[ym] = f"EMO{63 + i}"
    NEW[sid] = (acc, "eightk", f"{MON(ym)} orders (8-K)", "trailing three-month orders (display only)" + ("; a quarter's underlying sales guide" if ym in GUIDE_MONTHS else ""))
    ORDERS_NEW.append((sid, ym))
SRC.update(NEW)
_run(_src, "FILE, TXT, ROWS, CHECK", "# one-off test", "gen_emr.py")
_load = load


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
    elif doc.endswith("x") and doc in ("EM69x", "EM80x"):
        fs = pat("10-K__*")
    else:
        return _load(doc)
    assert len(fs) == 1, (doc, fs)
    t = open(fs[0], encoding="utf-8", errors="replace").read()
    FILE[doc], TXT[doc], ROWS[doc] = fs[0], norm(t), t.splitlines()
    return doc


# ── the 2008-2013 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
LISTS = ("history_vintages", "recasts", "prints", "guides", "notes", "dividends", "events", "company_names", "splits")
for k in LISTS:
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2013 fact differs from gen_emr_2010.py's sheet"
assert {k: v for k, v in SOURCES.items() if k in OLD} == sheet["sources"]
assert all(RANGE_START <= pub(k) <= RANGE_END for k in NEW), [k for k in NEW if not RANGE_START <= pub(k) <= RANGE_END]
sheet["sources"] = SOURCES
seen = [pub(s) for s in NEW if not s.startswith("EMO")]
assert seen == sorted(seen)

# ── the 10-Ks: Item 6, average diluted shares, statements (2010-2013 by gen_emr_2010.py's own code, then 2014-2017) ──
_run(_s10, "NK = {\"EM37\": 2010", "STM = {}", "gen_emr_2010.py")
NK10, NK = NK, {"EM57": 2014, "EM63": 2015, "EM69": 2016, "EM80": 2017}
STM = {}
for sid, last in {**NK10, **NK}.items():
    s = sec(sid, r"^(?:Item 6\.|ITEM 6 -) (?i:Selected Financial Data)", 0, r"^(?:Item 7\.|ITEM 7 -)")
    sales, eps = row(s, "Net sales", 5), row(s, "Diluted earnings per common share from continuing operations", 5)
    FIVE[sid] = {last - 4 + i: dict(sales=sales[i], eps=eps[i]) for i in range(5)}
    SH[sid] = dict(zip(range(last - 2, last + 1), row(sec(sid + "x", r"^Basic earnings per common share consider only"), "Diluted shares outstanding", 3)))
    if sid in NK10 and last < 2013:
        continue
    s = sec(sid + "x", STAT)
    s = (s[0], s[1], s[1] + 16)
    g = lambda lab: row(s, lab, 3)
    d = {k: g(v) for k, v in dict(sales="Net sales", cogs="Cost of sales", sga="Selling, general and administrative expenses", oth="Other deductions, net", int=r"Interest expense, net.*",
                                  pt="Earnings (?:from continuing operations )?before income taxes", tax="Income taxes").items()}
    d["imp"] = g("Goodwill impairment") if last <= 2015 else [0, 0, 0]
    d["gain"] = g("Gains on divestitures of businesses") if last >= 2015 else [0, 0, 0]
    for i in range(3):
        assert abs(d["sales"][i] - d["cogs"][i] - d["sga"][i] - d["imp"][i] + d["gain"][i] - d["oth"][i] - d["int"][i] - d["pt"][i]) <= 1, (sid, i)
        STM.setdefault(sid, {})[last - 2 + i] = {k: v[i] for k, v in d.items()}
TEN_K.update({**NK10, **NK})
ORDER[:0] = list(NK)[::-1] + list(NK10)[::-1]
SHORD[:0] = list(NK)[::-1] + list(NK10)[::-1]
CHECK.clear()                                                       # the older filings are on the earlier checklists
WI, WC = "without the goodwill impairment", "without the goodwill impairments and the tax on repatriated cash"
WG = "without the divestiture gains and the costs of the Network Power spin-off"
WV = "without the first-year acquisition accounting charges of Valves & Controls"
CO[2012], CO[2013] = ("EM46", 3.39, WI), ("EM51", 3.54, WC)
CO[2014], CO[2015], CO[2017] = ("EM56", 3.75, WI), ("EM62", 3.17, WG), ("EM78", 2.64, WV)
need("EM56", "Earnings per share of $3.75 excluding Chloride impairment; reported earnings per share of $3.03")
need("EM57x", "Excluding goodwill impairment and income tax charges, 2014 net earnings were $2,655 million, up 3 percent compared with $2,570 million in 2013, while diluted earnings per share were $3.75, up 6 percent versus $3.54 in 2013.")
need("EM62", "Adjusted earnings per share were $3.17, a decrease of 15 percent, excluding gains of $0.90 from the divestitures of the Power Transmission Solutions and InterMetro businesses, expense of ($0.08) for taxes and costs related to the Network Power spinoff")
need("EM69", "while diluted earnings per share from continuing operations were down 13 percent versus $2.81 in the prior year. Gains from the prior year divestitures of the power transmission solutions and commercial storage businesses were $611 million in total, or $0.90 per share")
need("EM80", "Earnings per share from continuing operations were $2.64, up 8 percent, excluding first year acquisition accounting charges of $0.10 per share related to the valves & controls business")
need("EM57", "(a) Includes goodwill impairment and income tax charges as follows: 2014, $508 million and $0.72 per share; 2013, $566 million and $0.78 per share; 2012, $528 million and $0.72 per share.")
need("EM63", "(b) Includes gains from divestitures of businesses of $611 million and $0.90 per share and costs related to the spinoff of the network power systems business of $52 million and ($0.08) per share.")
need("EM69", "(a) Includes goodwill impairment and income tax charges as follows: 2013, $566 million and $0.78 per share; 2012, $425 million and $0.58 per share.")
need("EM77", "Net earnings from continuing operations, excluding Valves & Controls first year acquisition accounting charges* | $1,708")
# one-off test (the AAPL FY2002 rule and its mirror) on every year kept or restated: items after tax against the year's income from continuing operations
ONE_OFF = {k: (v["source"], v["item_m"], v["income_m"], v["note"]) for k, v in sheet["history_vintages"][-1]["one_off_test"].items()}
ONE_OFF["2014"] = ("EM57", -508, 2147, "the goodwill impairment, after tax")
ONE_OFF["2015"] = ("EM63", 559, 2710, "the divestiture gains less the spin-off costs, after tax")
LATER = {"2012": ("EM69", -425, 1444, "the goodwill impairment within continuing operations, after tax"),
         "2013": ("EM69", -566, 1506, "the goodwill impairments and the tax on repatriated cash, within continuing operations, after tax"),
         "2015": ("EM69", 611, 2517, "the divestiture gains within continuing operations, after tax")}
ONE17 = {"2017": ("EM80", -65, 1643, "the first-year acquisition accounting charges, after tax")}
need("EM80", "first year pretax acquisition accounting charges related to inventory and backlog of $93 ($65 after")
for y, (_, c, i, _) in [*ONE_OFF.items(), *LATER.items(), *ONE17.items()]:
    assert 0.5 < i / (i - c) < 2, y

# ── prints ──
FIVE_S = ["Process Management", "Industrial Automation", "Network Power", "Climate Technologies", "Commercial & Residential Solutions"]
FOUR_S, THREE_S = [n for n in FIVE_S if n != "Network Power"], ["Automation Solutions", "Climate Technologies", "Tools & Home Products"]
# quarter, source, segments, underlying growth and its sentence, the release's sentence on its markets or on what comes next
PRINTS = [
    ("Q1 FY14", "EM53", FIVE_S, 3, "Sales of $5.6 billion increased 1 percent, with underlying sales up 3 percent", "Underlying orders growth has been between 3 and 4 percent for several months, reflecting a slowly improving but uncertain macroeconomic environment."),
    ("Q2 FY14", "EM54", FIVE_S, 2, "Underlying sales increased 2 percent", "Robust orders growth in the quarter reflects continued improvement in the global macroeconomic environment, although uncertainty persists in some markets, especially the U.S. after anemic GDP growth in the first calendar quarter."),
    ("Q3 FY14", "EM55", FIVE_S, 3, "Underlying sales grew 3 percent", "Despite areas of ongoing uncertainty around the world, economic momentum continues to improve gradually but unevenly."),
    ("Q4 FY14", "EM56", FIVE_S, 4, "Net sales in the fourth quarter were unchanged, as 4 percent underlying sales growth was offset by divestitures and currency translation.",
     "Global macroeconomic trends are mixed but gradually improving, with solid momentum in the NAFTA region and China balanced by increasing uncertainty in Europe and some emerging markets."),
    ("Q1 FY15", "EM58", FIVE_S, 6, "underlying sales growth of 6 percent was offset by 3 percent declines each from currency translation and divestitures",
     "The rapid decrease in oil prices and strengthening of the U.S. dollar have contributed to extraordinary business conditions and significant uncertainty."),
    ("Q2 FY15", "EM59", FIVE_S, 0, "Net sales of $5.4 billion decreased 7 percent, with underlying sales flat", "Visibility is limited in this environment, so our focus will be on controlling what we can: reducing costs to improve profitability, cash flow, and capital resource allocation."),
    ("Q3 FY15", "EM61", FIVE_S, -5, "Net sales of $5.5 billion decreased 13 percent, with underlying sales down 5 percent", "Little change is expected in market conditions for the remainder of the fiscal year."),
    ("Q4 FY15", "EM62", FIVE_S, -7, "Underlying sales declined 7 percent excluding unfavorable currency translation of 6 percent and a 2 percent impact from the divestiture of the Power Transmission Solutions business.",
     "The Company expects difficult market conditions to remain in effect through the first six to nine months of fiscal 2016."),
    ("Q1 FY16", "EM64", FIVE_S, -9, "Net sales of $4.7 billion decreased 16 percent, with underlying sales down 9 percent", "The Company expects difficult conditions to persist in our served markets during fiscal 2016."),
    ("Q2 FY16", "EM65", FIVE_S, -5, "Net sales of $4.9 billion decreased 9 percent, with underlying sales down 5 percent",
     "While the global macroeconomic environment for Emerson's businesses will continue to be challenging, demand levels have begun to stabilize or improve and comparisons become easier for the remainder of the fiscal year."),
    ("Q3 FY16", "EM66", FIVE_S, -5, "Quarterly net sales of $5.1 billion decreased 7 percent, with underlying sales down 5 percent",
     "Oil and gas served markets in particular have remained at significantly depressed spending levels with no expectation for recovery to occur until the second half of 2017."),
    ("Q4 FY16", "EM68", FOUR_S, -5, "Fourth quarter sales of $3.9 billion decreased 6 percent with underlying sales down 5 percent, excluding a 1 percent impact of divestitures, net of acquisitions.",
     "Low growth economic conditions coupled with political uncertainty will continue to dampen both operational and capital spending across multiple end-markets."),
    ("Q1 FY17", "EM72", THREE_S, -3, "Net sales were $3.2 billion, down 4 percent, or 3 percent on an underlying basis", "While we expect significant challenges to persist throughout 2017, we are optimistic that the improving market conditions and broad-based increase in demand within many of our global served markets will benefit Emerson in the second half of the year."),
    ("Q2 FY17", "EM75", THREE_S, 0, "Sales of $3.6 billion were flat versus the prior year on both a net and underlying basis", "Our current order trends support positive sales growth in the second half of fiscal 2017 and leading into fiscal 2018."),
    ("Q3 FY17", "EM76", THREE_S, 4, "Net sales of $4.0 billion increased 10 percent, with underlying sales up 4 percent", "As we enter the fourth quarter, we expect to see demand and economic conditions improve, enabling our business platforms to continue growing their industry leadership positions."),
    ("Q4 FY17", "EM78", THREE_S, 3, "Net sales in the fourth quarter were up 13 percent, with underlying sales up 3 percent excluding favorable currency of 1 percent and an impact from acquisitions of 9 percent.",
     "In fiscal 2018, the Company expects oil and gas prices to remain stable in a range favorable for energy related markets, while growth in air conditioning, refrigeration and global construction markets is expected to continue."),
]
# EPS of the quarter and of the year-ago one as the company states them without the items, the text that prints them, and the words for the model
SEP = "EPS as the company states it without the costs of the portfolio repositioning (${gaap} reported)"
WITHOUT = {
    "Q3 FY14": (1.03, 0.97, ["Earnings per share of $1.03, up 6 percent excluding prior year charges"],
                "the year-ago EPS as the company states it without a $503M goodwill impairment and a $33M tax charge ($0.27 reported), and its pre-tax margin before the impairment"),
    "Q4 FY14": (1.30, 1.18, ["Earnings per share of $1.30, excluding charges in both years, increased 10 percent", "Reported earnings per share of $0.58 declined 47 percent."],
                "EPS as the company states it without the $508M Chloride goodwill impairment ($0.58 reported; the year-ago $1.18 is without a $25M impairment and a $37M tax charge), and the pre-tax margins before the impairments"),
    "Q2 FY15": (0.65, 0.77, ["Adjusted* | $0.77 | $0.65 | (16)%"], "EPS as the company states it without the $932M pre-tax gain on the sale of the power transmission business ($1.42 reported), and the pre-tax margin without the gain"),
    "Q4 FY15": (0.93, 1.30, ["Adjusted* | $1.30 | $0.93 | (29 | %)"],
                "EPS as the company states it without $0.13 of divestiture gains and $0.08 of Network Power spin-off costs ($0.98 reported; the year-ago $1.30 is without a $508M goodwill impairment), and the pre-tax margins without the gains and before the impairment"),
    "Q1 FY16": (0.56, 0.75, ["Adjusted earnings per share of $0.56 excludes ($0.03) for separation costs related to the strategic portfolio repositioning"], SEP.format(gaap="$0.53"[1:]) + ", and the pre-tax margin before the $24M of them in other deductions"),
    "Q2 FY16": (0.66, 0.65, ["Adjusted* | $0.65 | $0.66 | 2%"], SEP.format(gaap="0.57") + ", and the pre-tax margin before the $31M of them in other deductions; the year-ago figures are without the $932M gain on the sale of the power transmission business ($1.42 reported)"),
    "Q3 FY16": (0.80, 0.84, ["Adjusted* | $0.84 | $0.80 | (5)%"], SEP.format(gaap="0.74") + ", and the pre-tax margin before the $28M of them in other deductions"),
    "Q4 FY17": (0.83, 0.74, ["Earnings per share from continuing operations were $0.77, up 4 percent compared with the prior year, and were $0.83, up 12 percent excluding a ($0.06) impact from Valves & Controls first year acquisition accounting charges"],
                "EPS as the company states it without the first-year acquisition accounting charges of Valves & Controls ($0.77 reported); the pre-tax margin holds them"),
}
SAID = {"Q4 FY16": "EPS from continuing operations as reported: the year-ago $0.95 holds a $107M pre-tax divestiture gain, and the release gives no continuing EPS without it",
        "Q1 FY17": "EPS holds an income tax benefit of $0.07, and the release gives no figure without it",
        "Q3 FY17": "EPS as reported: the release's $0.68 leaves the whole Valves & Controls business out, not only one-off charges"}
need("EM72", "including an income tax benefit of $0.07 per share"), need("EM76", "Earnings per share from continuing operations were flat at $0.68 excluding a ($0.05) impact from the Valves & Controls business acquired during the quarter")
QEND = {1: "December 31", 2: "March 31", 3: "June 30", 4: "September 30"}
SPAN = {1: "three", 2: "six", 3: "nine", 4: "twelve"}
m = lambda x, s: x / s * 100
D_ = r"\$?\s?[\d,]+"


def statement(doc, nth):
    """The nth table of operating results of a release: this period first, then the year-ago one."""
    s = sec(doc, rf"^Net [Ss]ales \| {D_} \| {D_} \| ", nth)
    s = (s[0], s[1], s[1] + 34)
    g = lambda lab, after=None: row(s, lab, 2, after)[::-1]
    d = dict(sales=g("Net [Ss]ales"), cogs=g("Cost of sales"), sga=g("SG&A expenses"), oth=g("Other deductions, net"), int=g("Interest expense, net"),
             pt=g(r"Earnings (?:from continuing operations )?before income taxes"), tax=g("Income taxes"), sh=g(r"Diluted avg\. shares outstanding"))
    lines = [norm(l) for l in ROWS[doc][s[1]:s[1] + 16]]
    has = lambda w: any(l.startswith(w) for l in lines)
    d["imp"] = g("Goodwill impairment") if has("Goodwill impairment") else [0.0, 0.0]
    d["gain"] = g(r"Gains? on (?:sale of business|divestitures(?: of businesses)?)") if has("Gain") else [0.0, 0.0]
    per = [norm(l) for l in ROWS[doc][s[1]:s[2]] if norm(l).startswith("Diluted earnings per ")]
    d["eps"] = g("Diluted earnings per (?:common share|share common stockholders)") if len(per[0].split(" | ")) > 2 else g("Earnings from continuing operations", r"^Diluted earnings per share")
    for i in (0, 1):
        assert abs(d["sales"][i] - d["cogs"][i] - d["sga"][i] - d["imp"][i] + d["gain"][i] - d["oth"][i] - d["int"][i] - d["pt"][i]) <= 1, (doc, nth, i)
    d["op"] = [d["sales"][i] - d["cogs"][i] - d["sga"][i] for i in (0, 1)]
    return d


def segments(doc, nth, names):
    s = sec(doc, rf"^{names[0]} \| {D_} \| {D_}$", nth)
    s = (s[0], s[1], s[1] + 9)
    return {n: row(s, re.escape(n), 2)[::-1] for n in names}, row(s, "Eliminations", 2)[::-1]


# the 8-K of 2016-12-19: the quarters of fiscal 2015 and 2016 from continuing operations, on the new segments
SUP = {}
for y, nth in ((2016, 0), (2015, 1)):
    s = sec("EM71", rf"^Fiscal Year {y}$")
    s = (s[0], s[1], s[1] + 34)
    g = lambda lab, after=None: row(s, lab, 4, after)
    v = dict(sales=g("Net sales"), cogs=g("Cost of sales"), sga=g("Selling, general and administrative expenses"), pt=g("Earnings from continuing operations before income taxes"),
             eps=g("Earnings from continuing operations", r"^Diluted earnings per share common stockholders"))
    for q in range(4):
        SUP[f"Q{q + 1} FY{y % 100}"] = {k: x[q] for k, x in v.items()}

out, by = [], {p["quarter"]: p for p in sheet["prints"]}
for qn, sid, names, und, uq, outlook in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    d = statement(sid, 0)
    sg, el = segments(sid, 0, names)
    assert all(abs(sum(v[i] for v in sg.values()) + el[i] - d["sales"][i]) <= 1 for i in (0, 1)), (sid, "segments")
    need(sid, uq), need(sid, outlook)
    od = sec(sid, r"^Other deductions, net$")
    od = (od[0], od[1], od[1] + 8)
    restructuring = "Restructuring costs" if fy >= 2017 or qn == "Q4 FY16" else "Rationalization of operations"
    rat = row(od, restructuring, 2)[::-1]
    sep = row(od, "(?:Repositioning|Separation) costs", 2)[::-1] if fy == 2016 and q < 4 else [0.0, 0.0]
    b = sec(sid, r"^CONSOLIDATED BALANCE SHEETS$")
    cash, std, ltd = (row(b, x, 2)[1] for x in ("Cash and equivalents", "(?:Short-term borrowings and current )?maturities of long-term debt", "Long-term debt"))
    cf = sec(sid, r"^CONSOLIDATED STATEMENTS? OF CASH FLOWS?$")
    cx, bb = (abs(row(cf, x, 2)[1]) for x in ("Capital expenditures", "Purchases of (?:treasury|common) stock"))
    raw = {k + s_: d[k][i] for k in ("sales", "cogs", "sga", "pt", "eps") for i, s_ in ((0, ""), (1, "_prior"))}
    raw["underlying_pct"] = und
    items = [d["imp"][i] - d["gain"][i] + sep[i] for i in (0, 1)]
    note = "; " + SAID[qn] if qn in SAID else ""
    if qn in WITHOUT:
        e, e0, quotes, w = WITHOUT[qn]
        for t in quotes:
            need(sid, t)
        assert f"${raw['eps']:.2f} reported" in w or qn == "Q3 FY14", (qn, "the reported EPS")
        raw.update(eps=e, eps_prior=e0)
        if any(items):
            key = "impairment" if not any(d["gain"]) and not any(sep) else "items"
            raw.update({key: items[0], key + "_prior": items[1]})
        note = "; " + w
    else:
        assert items == [0.0, 0.0] or qn == "Q4 FY16", (qn, "a one-off with no encoding")
        items = [0.0, 0.0]                                          # Q4 FY16: EPS and the pre-tax margin both as reported
    om, pm = [m(d["op"][i], d["sales"][i]) for i in (0, 1)], [m(d["pt"][i] + items[i], d["sales"][i]) for i in (0, 1)]
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": r4(d["sales"][0] / 1000), "sales_pct": pct(d["sales"][1], d["sales"][0]), "underlying_pct": und, "underlying_quote": uq,
         "op_margin": round(om[0], 2), "op_margin_bp": round((om[0] - om[1]) * 100 + 0.0, 1), "pt_margin": round(pm[0], 2), "pt_margin_bp": round((pm[0] - pm[1]) * 100 + 0.0, 1),
         "eps_q": raw["eps"], "eps_q_prior": raw["eps_prior"], "eps_pct": pct(raw["eps_prior"], raw["eps"]),
         "segments_note": ", ".join(f"{n} {pct(v[1], v[0]):+.1f}%" for n, v in sg.items()),
         "items_note": f"{restructuring[0].lower() + restructuring[1:]} ${rat[0]:.0f}M vs ${rat[1]:.0f}M{note}",
         "diluted_shares_m": d["sh"][0], "net_debt_m": std + ltd - cash, "net_debt_date": f"{QEND[q]}, {fy - (q == 1)}",
         "capex_note": f"${cx:,.0f}M in the {SPAN[q]} months to {QEND[q]}, {fy - (q == 1)}", "buyback_note": f"${bb:,.0f}M of shares bought in the {SPAN[q]} months to {QEND[q]}, {fy - (q == 1)}",
         "outlook": outlook, "next_print": f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d} results (the next quarterly release)"}
    if qn == "Q4 FY16" or fy == 2017:                               # without the discontinued businesses: the recast quarters
        ago = SUP[f"Q{q} FY{(fy - 1) % 100}"]
        assert all(ago[k] == raw[k + "_prior"] for k in ("sales", "cogs", "sga", "pt", "eps")), (qn, "year-ago")
        assert fy == 2017 or all(SUP[qn][k] == raw[k] for k in ("sales", "cogs", "sga", "pt", "eps")), qn
    else:
        ago = by[f"Q{q} FY{(fy - 1) % 100:02d}"]
        assert all(ago["raw"][k] == raw[k + "_prior"] for k in ("sales", "cogs", "sga", "pt", "eps")), (qn, "year-ago", ago["raw"], raw)
        assert ago["raw"].get("impairment", 0) + ago["raw"].get("items", 0) == items[1], (qn, "year-ago items")
    if q == 4:
        a = statement(sid, 1)
        ag, ae = segments(sid, 3, names)
        assert all(abs(sum(v[i] for v in ag.values()) + ae[i] - a["sales"][i]) <= 1 for i in (0, 1)), (sid, "full-year segments")
        im = a["imp"][0] - a["gain"][0]
        extra, tax, tn = {}, a["tax"][0], f"${a['tax'][0]:,.0f}M on the same earnings"
        if fy == 2015:                                              # the gains are $1,039M before tax and $611M after
            tax -= 1039 - 611
            tn = f"${tax:,.0f}M on the same earnings: ${a['tax'][0]:,.0f}M less the $428M of tax on the gains"
        if fy in CO:
            extra = {"eps_gaap": a["eps"][0], "eps_basis": CO[fy][2]}
        what = " and goodwill impairment" if im > 0 else " and without the divestiture gains" if im < 0 else ""
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": CO[fy][1] if fy in CO else a["eps"][0], **extra, "revenue_usd_b": r4(a["sales"][0] / 1000),
                          "diluted_shares_m": a["sh"][0], "sales_growth": pct(a["sales"][1], a["sales"][0]), "op_margin": round(m(a["op"][0], a["sales"][0]), 2),
                          "pretax_margin": round(m(a["pt"][0] + im, a["sales"][0]), 2),
                          "pretax_margin_note": f"earnings from continuing operations before income taxes{what}, ${a['pt'][0] + im:,.0f}M on ${a['sales'][0]:,.0f}M of net sales",
                          "tax_rate": r4(tax / (a["pt"][0] + im)), "tax_note": tn,
                          "groups": [[n, v[0], pct(v[1], v[0])] for n, v in ag.items()], "groups_basis": f"FY{fy % 100:02d} segment sales before eliminations, $M ({sid})"}
        parts = [SUP[f"Q{i} FY16"] for i in (1, 2, 3, 4)] if fy == 2016 else [by[f"Q{i} FY{fy % 100:02d}"]["raw"] for i in (1, 2, 3)] + [raw]
        assert all(abs(sum(x[k] for x in parts) - a[k][0]) <= 2 for k in ("sales", "cogs", "sga", "pt")), (qn, "the quarters add to the year")
        if fy == 2016:
            assert all(abs(sum(SUP[f"Q{i} FY15"][k] for i in (1, 2, 3, 4)) - a[k][1]) <= 2 for k in ("sales", "cogs", "sga", "pt")), "the recast quarters add to fiscal 2015"
            A15 = {k: a[k][1] for k in ("sales", "eps", "sh")}
    by[qn] = p
    out.append(p)
# the pre-tax and EBIT margins the releases print, one decimal, as reported
rep = lambda qn: (m(by[qn]["raw"]["pt"], by[qn]["raw"]["sales"]))
for qn, sid, t, v in (("Q3 FY16", "EM66", "Pretax earnings margin was flat at 14.5 percent", 14.5), ("Q4 FY16", "EM68", "pretax margin was 17.2 percent, down 390 basis points", 17.2),
                      ("Q1 FY17", "EM72", "Pretax margin of 14.4 percent exceeded the prior year by 140 basis points", 14.4), ("Q2 FY17", "EM75", "Pretax margin of 15.8 percent", 15.8),
                      ("Q3 FY17", "EM76", "Pretax margin of 15.4 percent", 15.4), ("Q4 FY17", "EM78", "Pretax margin of 15.5 percent", 15.5)):
    need(sid, t)
    assert abs(rep(qn) - v) < (0.0551 if qn != "Q4 FY16" else 0.06), (qn, rep(qn))      # 17.14% printed as 17.2
sheet["prints"] += out

# ── recasts between two 10-Ks: FY2015 net sales without the discontinued businesses (Q4 FY2016 release); FY2016 sales by the new segments (8-K of 2016-12-19) ──
need("EM68", "As a result of pending divestitures, results for our historical Network Power segment and for the Leroy-Somer and Control Techniques businesses previously included in our historical Industrial Automation segment are now being reported as discontinued operations.")
assert (A15["sales"], A15["eps"], A15["sh"]) == (FIVE["EM69"][2015]["sales"], FIVE["EM69"][2015]["eps"], SH["EM69"][2015]) and SH["EM69"][2015] == SH["EM63"][2015]
s = sec("EM71", r"^Sales \| 2014 \| 2015 \| 2016$")
NG = {n: row(s, re.escape(n), 3) for n in THREE_S}
dv, se = row(s, r"Divested businesses \(a\)", 3), row(s, "Sales eliminations", 3)
assert all(abs(sum(v[i] for v in NG.values()) + dv[i] + se[i] - STM["EM69"][2014 + i]["sales"]) <= 1 for i in range(3)), "the new segments"
sheet["recasts"] += [
    {"published": pub("EM68"), "source": "EM68", "fy": 2015, "revenue_usd_b": r4(A15["sales"] / 1000),
     "note": f"2015 net sales ${A15['sales'] / 1000:.3f}B without Network Power and the motors, drives and power generation businesses, from the Q4 FY2016 release; its 2015 EPS from continuing operations, ${A15['eps']:.2f}, holds the divestiture gains, "
             "and no figure without them is given, so the company's $3.17 stands"},
    {"published": pub("EM71"), "source": "EM71", "fy": 2016, "note": "fiscal 2016 sales by the segments of fiscal 2017, from the 8-K of 2016-12-19",
     "vintage": {"business_line": f"industrial technology ({'; '.join(THREE_S)})", "groups": [[n, v[2], pct(v[1], v[2])] for n, v in NG.items()], "groups_basis": "FY16 segment sales before eliminations, on the segments of fiscal 2017, $M (EM71)"}}]


# ── guides for the fiscal year and for the next quarter ──
def guide(sid, fy, doc, quotes, **k):
    src = sid.rstrip("x")
    return {"fy": fy, "published": pub(src), "source": src, "doc": doc, "quote": " / ".join(norm(need(sid, q)) for q in quotes), **k}


o13 = STM["EM52"][2013]
o13 = [round(m(o13["sales"] - o13["cogs"] - o13["sga"], o13["sales"]), 2), f"FY13's, ${o13['sales'] - o13['cogs'] - o13['sga']:,.0f}M on ${o13['sales']:,.0f}M; the guide is 'approximately half a percent' above it, and the release does not name the margin"]
FYE, CTO, ADJ = "full-year earnings per share", "continuing operations", "the company's figure without the repositioning costs"
GAIN = "reported EPS, a ${} gain on the power transmission sale included; no range without it is printed"
nq = lambda q, lo, hi: {"quarter": q, "pct": [lo, hi]}
MOD = "Profitability is expected to continue to improve modestly"
GUIDES = [
    guide("EM53", 2014, "Q1 FY14 release", ["Emerson's outlook for 2014 is unchanged, with underlying sales growth of 3 to 5 percent and net sales of (1) to 1 percent, reflecting completed acquisitions, divestitures, and currency translation. Margin is expected to improve approximately half a percent",
          "Excluding impairments and repatriation charges in the prior year, earnings per share are expected to increase 4 to 7 percent"], underlying=[3, 5], reported=[-1, 1], op_margin=[round(o13[0] + 0.5, 2)] * 2, op_margin_base=o13),
    guide("EM54", 2014, "Q2 FY14 release", ["the outlook for 2014 is unchanged, with underlying sales growth of 3 to 5 percent and net sales of (1) to 1 percent, reflecting completed acquisitions, divestitures, and currency translation. Margin improvement expectations remain unchanged, excluding the Artesyn equity investment loss, and the earnings per share outlook is reaffirmed at $3.68 to 3.80 on a reported basis."],
          eps_guide=[3.68, 3.80], eps_note=FYE, underlying=[3, 5], reported=[-1, 1]),
    guide("EM55", 2014, "Q3 FY14 release", ["financial performance trending to the low end of previously communicated expectations of 3 to 5 percent underlying sales growth, (1) to 1 percent net sales change, and earnings per share of $3.68 to $3.80."],
          eps_guide=[3.68, 3.80], eps_note=FYE + ", 'trending to the low end'", underlying=[3, 5], reported=[-1, 1]),
    guide("EM56", 2015, "Q4 FY14 release", ["underlying sales are expected to grow between 4 and 5 percent next year, better than in 2014, with unfavorable currency translation and the potential power transmission divestiture deducting 2 percent each, for a reported sales change of 0 to 1 percent. " + MOD + "."],
          underlying=[4, 5], reported=[0, 1], margin_words="Profitability is expected to continue to improve modestly"),
    guide("EM57x", 2015, "FY2014 10-K", ["underlying sales growth for 2015 is expected between 4 and 5 percent, slightly better than 2014", "Reported sales are expected to change 0 to 1 percent. " + MOD + "."],
          underlying=[4, 5], reported=[0, 1], margin_words="Profitability is expected to continue to improve modestly"),
    guide("EM58", 2015, "Q1 FY15 release", ["supporting an outlook for 3 to 5 percent underlying sales growth for 2015.", "for a reported sales decline of 1 to 4 percent. Profitability is expected to continue to improve modestly from favorable mix and accelerated restructuring.",
          "Reported earnings per share are expected to be $4.50 to $4.60, including a significant reduction from currency translation, an estimated divestiture gain of $0.75 per share and accelerated restructuring costs of $0.05 per share."],
          eps_guide=[4.50, 4.60], eps_note=GAIN.format("0.75"), underlying=[3, 5], reported=[-4, -1], margin_words="Profitability is expected to continue to improve modestly"),
    guide(EMO["2015-02"], 2015, "8-K of 2015-04-06", ["We now expect second quarter underlying sales to be approximately flat compared with prior year"], q_underlying=nq("Q2 FY15", 0, 0)),
    guide(EMO["2015-03"], 2015, "8-K of 2015-04-24", ["Underlying sales for the second quarter will be flat compared to prior year"], q_underlying=nq("Q2 FY15", 0, 0)),
    guide("EM59", 2015, "Q2 FY15 release", ["We now expect 2015 net sales to decline (7) to (5) percent. Underlying sales growth is expected to be 0 to 2 percent",
          "Reported earnings per share are expected to be $4.17 to $4.32, including a significant reduction from currency translation, the power transmission solutions divestiture gain of $0.77 per share, and accelerated restructuring costs of $0.09 per share."],
          eps_guide=[4.17, 4.32], eps_note=GAIN.format("0.77"), underlying=[0, 2], reported=[-7, -5], margin_words="Near-term profitability will be negatively affected by volume deleverage"),
    guide("EM61", 2015, "Q3 FY15 release", ["We now expect 2015 net sales to decline approximately 9 percent. Underlying sales are expected to be down approximately 2 percent", "reported earnings per share are expected to be $3.97 to $4.07, including the power transmission solutions divestiture gain of $0.77 per share."],
          eps_guide=[3.97, 4.07], eps_note=GAIN.format("0.77"), underlying=[-2, -2], reported=[-9, -9], margin_words="Profitability will continue to be challenged by lower underlying growth and the impact of accelerated restructuring"),
    guide("EM62", 2016, "Q4 FY15 release", ["We expect 2016 net sales to decline approximately 6 to 8 percent. Underlying sales are expected to be down approximately 2 to 5 percent", "Adjusted earnings per share are expected to be approximately $3.05 to $3.25 versus $3.17 in 2015."],
          eps_guide=[3.05, 3.25], eps_note=ADJ, underlying=[-5, -2], reported=[-8, -6], margin_words="Profitability will be negatively impacted by lower underlying growth but supported by cost savings"),
    guide("EM63x", 2016, "FY2015 10-K", ["Net sales for 2016 are expected to decline approximately 6 to 8 percent. Underlying sales are expected to be down approximately 2 to 5 percent", "Adjusted earnings per share are expected to be approximately $3.05 to $3.25 in 2016, versus $3.17 in 2015."],
          eps_guide=[3.05, 3.25], eps_note=ADJ, underlying=[-5, -2], reported=[-8, -6]),
    guide(EMO["2015-11"], 2016, "8-K of 2015-12-21", ["The Company continues to expect first quarter underlying sales to be down approximately 10 percent versus the prior year"], q_underlying=nq("Q1 FY16", -10, -10)),
    guide("EM64", 2016, "Q1 FY16 release", ["Underlying sales for 2016 are still expected to be down approximately 2 to 5 percent", "Reported sales are expected to be down approximately 6 to 9 percent. Underlying sales for the second quarter are expected to decline approximately 4 to 6 percent",
          "We affirm our guidance for adjusted earnings per share of approximately $3.05 to $3.25"], eps_guide=[3.05, 3.25], eps_note=ADJ, underlying=[-5, -2], reported=[-9, -6], q_underlying=nq("Q2 FY16", -6, -4)),
    guide(EMO["2016-02"], 2016, "8-K of 2016-03-16", ["The Company expects second quarter underlying sales to be down approximately 5 to 6 percent versus the prior year"], q_underlying=nq("Q2 FY16", -6, -5)),
    guide("EM65", 2016, "Q2 FY16 release", ["We remain committed to our guidance for 2016 underlying sales to be down 2 to 5 percent", "Reported sales are expected to be down 5 to 8 percent. Underlying sales for the third quarter are expected to be approximately flat",
          "We affirm our fiscal year guidance for adjusted earnings per share of $3.05 to $3.25"], eps_guide=[3.05, 3.25], eps_note=ADJ, underlying=[-5, -2], reported=[-8, -5], q_underlying=nq("Q3 FY16", 0, 0)),
    guide("EM66", 2016, "Q3 FY16 release", ["the Company now expects fiscal year 2016 underlying sales to be down 5 to 6 percent", "Reported sales are expected to be down 9 to 10 percent.", "Adjusted earnings per share has been revised to $2.90 to $3.00"],
          eps_guide=[2.90, 3.00], eps_note=ADJ + " and the loss on an agreed sale", underlying=[-6, -5], reported=[-10, -9]),
    guide("EM68", 2017, "Q4 FY16 release", ["Total Emerson net and underlying sales are expected to be down 1 to 3 percent. Reported earnings per share from continuing operations are expected to be $2.35 to $2.50, compared against the equivalent 2016 EPS of $2.45."],
          eps_guide=[2.35, 2.50], eps_note=CTO, underlying=[-3, -1], reported=[-3, -1]),
    guide("EM69", 2017, "FY2016 10-K", ["Consolidated net and underlying sales for 2017 are expected to decline 1 to 3 percent. Reported earnings per share from continuing operations are expected to be $2.35 to $2.50, compared with $2.45 in 2016."],
          eps_guide=[2.35, 2.50], eps_note=CTO, underlying=[-3, -1], reported=[-3, -1]),
    guide("EM72", 2017, "Q1 FY17 release", ["Full-year net sales are expected to be down 1 to 3 percent, with underlying sales flat to down 2 percent", "Earnings per share from continuing operations are now expected to be $2.47 to $2.62, including the $0.07 income tax benefit in the first quarter."],
          eps_guide=[2.47, 2.62], eps_note=CTO, underlying=[-2, 0], reported=[-3, -1]),
    guide("EM75", 2017, "Q2 FY17 release", ["Full-year net sales are now expected to be approximately flat, with underlying sales up approximately 1 percent", "Earnings per share from continuing operations guidance is being raised to $2.55 to $2.65."],
          eps_guide=[2.55, 2.65], eps_note=CTO + ", without the purchase of Valves & Controls", underlying=[1, 1], reported=[0, 0]),
    guide("EM76", 2017, "Q3 FY17 release", ["Full-year net sales are expected to be up approximately 5 percent, with underlying sales up 1 percent",
          "Adjusted earnings per share from continuing operations are expected to be $2.58 to $2.62 including an estimated ($0.05) impact from Valves & Controls operations, but excluding ($0.10) for first year acquisition accounting charges"],
          eps_guide=[2.58, 2.62], eps_note=CTO + ", the company's figure without first-year acquisition accounting charges", underlying=[1, 1], reported=[5, 5]),
    guide("EM77", 2017, "8-K of 2017-10-23", ["adjusted earnings per share from continuing operations were $2.64, above management’s previous guidance of $2.58 to $2.62"],
          eps_guide=[2.64, 2.64], eps_note=CTO + ", the preliminary figure for the year just ended without first-year acquisition accounting charges"),
    guide("EM78", 2018, "Q4 FY17 release", ["Total Emerson net sales are expected to be up 8 to 10 percent, with underlying sales up 4 to 6 percent", "Adjusted net earnings per share are expected to be $2.75 to $2.95, excluding a ($0.03) impact from Valves & Controls first year acquisition accounting charges"],
          eps_guide=[2.75, 2.95], eps_note="the company's figure without first-year acquisition accounting charges and a tax-related loss on a divestiture", underlying=[4, 6], reported=[8, 10]),
    guide("EM80", 2018, "FY2017 10-K", ["Consolidated net sales are expected to be up 8 to 10 percent, with underlying sales up 4 to 6 percent", "Earnings per share are expected to be $2.75 to $2.95, excluding a $0.03 impact from valves & controls first year acquisition accounting charges"],
          eps_guide=[2.75, 2.95], eps_note="the company's figure without first-year acquisition accounting charges and a tax-related loss on a divestiture", underlying=[4, 6], reported=[8, 10]),
]
sheet["guides"] += GUIDES

# ── the monthly orders and the deals: display only ──
NOTES = []
for sid, ym in ORDERS_NEW:
    month = MON(ym)
    s = sec(sid, r"^Total Emerson\*? \| ")
    line = need(sid, ROWS[sid][s[1]].strip())
    i = next(i for i in range(s[1], 0, -1) if ROWS[sid][i].startswith(("Process Management |", "Automation Solutions |")))
    last = [x.strip() for x in norm(ROWS[sid][i - 1]).split("|")][-1]
    assert last.startswith(month.split()[0][:3]) and last.endswith(ym[2:4]), (sid, last)
    assert re.search(r"trailing 3-month averages?, excluding acquisitions and divestitures", ROWS[sid][i - 2], re.I), (sid, ROWS[sid][i - 2])
    cells = [c.strip().replace("–", "-") for c in line.split(" | ")]
    assert len(cells) == 4, (sid, line)
    NOTES.append({"published": pub(sid), "source": sid, "topic": "orders", "month": month, "total": cells[3],
                  "text": f"Emerson's orders in the three months to {month}, currency included, against a year earlier (percent): {cells[3]}, after {cells[2]} the month before"})
deal = lambda sid, doc, text, q, **k: NOTES.append({"published": pub(sid), "source": sid, "topic": "deal", "text": text, "quote": norm(need(doc, q)), **k})
deal("EM57", "EM57x", "A possible sale of the power transmission business", "management is considering strategic alternatives for the power transmission solutions business, and in the fourth quarter of 2014 received several nonbinding indications of interest.")
deal("EM58", "EM58", "The sale of the power transmission business, completed", "the previously announced $1.4 billion divestiture of the Power Transmission Solutions business closed.", ends=True)
deal("EM60", "EM60m", "A plan to spin off Network Power", "issued a press release announcing it plans to spin off its Network Power business via a tax-free distribution to Emerson shareholders.")
deal("EM66", "EM66", "The agreed sales of Network Power and of the motors, drives and power generation businesses", "This morning we announced agreements for the sales of our Network Power, Leroy-Somer and Control Techniques businesses for a combined value of $5.2 billion")
deal("EM67", "EM67m", "The agreed purchase of Valves & Controls, with the sales of Network Power and of the motors, drives and power generation businesses pending too",
     "pursuant to which Emerson agreed, on the terms and subject to the conditions set forth in the Purchase Agreement, to acquire Pentair's Valves & Controls business (\"Valves & Controls\"). The purchase price for the transaction is $3.15 billion in cash")
deal("EM70", "EM70m", "The sale of Network Power, completed, with the purchase of Valves & Controls and the sale of the motors, drives and power generation businesses pending",
     "completed the previously announced sale of its network power systems business for $4 billion in cash, subject to post-closing adjustments")
deal("EM73", "EM73", "The sale of the motors, drives and power generation businesses, completed, with the purchase of Valves & Controls pending",
     "on January 31, 2017, the Company completed the sale of its power generation, motors and drives business for a value of $1.2 billion")
deal("EM74", "EM74m", "The purchase of Valves & Controls, completed", "completed the previously announced acquisition of the Valves and Controls business (\"Valves & Controls\") of Pentair plc", ends=True)
deal("EM79", "EM79", "A proposal to buy Rockwell Automation", "proposing to acquire all outstanding shares of Rockwell for $225 per share, consisting of $135 per share in cash and $90 per share in Emerson shares.")
deal("EM80", "EM80", "The proposal to buy Rockwell Automation", "We are currently pursuing a potential acquisition of Rockwell Automation, Inc. Rockwell has not engaged with the Company on this or previous proposals.")
NOTES.sort(key=lambda x: x["published"])
sheet["notes"] += NOTES

# ── dividends: each from the 10-K that reports the Board's vote (the releases only say an increase is expected or targeted) ──
sheet["dividends"] += [{"published": pub(s.rstrip("x")), "source": s.rstrip("x"), "quarterly": q, "quote": need(s, t), "note": f"${money(q)} a quarter, raised in November {y}"} for s, q, y, t in (
    ("EM57x", 0.47, 2014, "In November 2014, the Board of Directors voted to increase the quarterly cash dividend 9 percent, to an annualized rate of $1.88 per share."),
    ("EM63x", 0.475, 2015, "In November 2015, the Board of Directors voted to increase the quarterly cash dividend 1 percent, to an annualized rate of $1.90 per share."),
    ("EM69x", 0.48, 2016, "In November 2016, the Board of Directors voted to increase the quarterly cash dividend 1 percent, to an annualized rate of $1.92 per share."),
    ("EM80x", 0.485, 2017, "In November 2017, the Board of Directors voted to increase the quarterly cash dividend 1 percent, to an annualized rate of $1.94 per share."))]

# ── vintages ──
END = "to provide innovative solutions for customers in a wide range of industrial, commercial and consumer markets around the world."
WHY = {"EM57": "has evolved through internal growth and strategic acquisitions from a regional manufacturer of electric motors and fans into a diversified global leader in bringing technology and engineering together " + END}
WHY.update({k: "has evolved through internal growth and strategic acquisitions and divestitures from a regional manufacturer of electric motors and fans into a diversified global leader that brings technology and engineering together " + END for k in ("EM63", "EM69", "EM80")})
RISK = "In the past, our operations have been exposed to significant volatility due to changes in general economic conditions, recessions or adverse conditions in the end markets we serve."
NP = {"EM57": ("The Network Power segment designs, manufactures, installs and maintains products providing “grid-to-chip” electric power conditioning, power reliability and environmental control for telecommunications networks, data centers and other critical applications", ""),
      "EM63": ("The Network Power segment designs, manufactures, installs and maintains products providing electric power conditioning, power reliability and environmental control for telecommunications networks, data centers and other critical applications", ", in a business it plans to spin off"),
      "EM69": ("The network power systems business supplies electric power conditioning, power reliability and environmental control products for telecommunications networks, data centers and other critical applications", ", in a business it has agreed to sell"),
      "EM80": ("The network power systems business supplies electric power conditioning, power reliability and environmental control products for telecommunications networks, data centers and other critical applications", ", in a business it has sold")}
CHAN = {"EM57": "The principal worldwide distribution channel for Process Management is a direct sales force", "EM80": "The principal worldwide distribution channel for Automation Solutions is a direct sales force"}
VINT = []
for sid, y in NK.items():
    for doc in (sid, sid + "x"):
        t = TXT[load(doc)]
        for w in (r"\bcyclical", r"\bcloud", r"e-commerce", r"\bstreaming", r"climate change", r"decarboni", r"greenhouse"):
            assert not re.search(w, t, re.I), (doc, w)
    names = {2014: FIVE_S, 2015: FIVE_S, 2016: FOUR_S, 2017: THREE_S}[y]
    said = {"2005": "without the tax on repatriated earnings", "2012": WI, "2013": WC, "2014": WI, "2015": WG, "2017": WV}
    if y >= 2016:                                                   # on continuing operations 2014 holds no charge, and the FY2016 10-K gives 2015 without the gains
        CO.pop(2014, None)
        CO[2015] = ("EM69", 2.81, "without the divestiture gains")
        said["2015"] = "without the divestiture gains"
        ONE_OFF.pop("2014", None)
        ONE_OFF.update(LATER)
    if y == 2017:
        ONE_OFF.update(ONE17)
    eps, rev, sh, de, ds, srcs = history(sid)
    a, a0 = STM[sid][y], STM[sid][y - 1]
    s = sec(sid + "x", rf"^{names[0]} \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| ", 0)
    s = (s[0], s[1], s[1] + 14)
    gr = {n: row(s, r"(?:Commercial & )?Residential Solutions" if n == FIVE_S[4] else n, 3) for n in names}
    el = row(s, r"(?:Sales eliminations/Interest|interest \(b\)|Eliminations/Interest)", 3)
    dv = row(s, r"Divested businesses \(a\)", 3) if y == 2017 else [row(s, r"Corporate and other \(a\)", 1)[0], 0, 0] if y == 2016 else [0, 0, 0]
    assert all(abs(sum(v[i] for v in gr.values()) + el[i] + dv[i] - STM[sid][y - 2 + i]["sales"]) <= 1 for i in range(3)), (sid, "segments")
    im = a["imp"] - a["gain"]
    tax, tn = a["tax"], f"${a['tax']:,.0f}M on the same earnings ({sid})"
    if y == 2015:
        tax -= 1039 - 611
        tn = f"${tax:,.0f}M on the same earnings: ${a['tax']:,.0f}M less the $428M of tax on the gains ({sid})"
    own = {k: v for k, v in de.items() if v["basis"] != "GAAP"}
    old = {"2012", "2013"} if y >= 2016 else set()
    texts = [f"{k} (${money(eps[k])}, reported ${v['gaap']:.2f}) is the company's own figure {said[k]}" for k, v in own.items() if k not in old] + \
        [f"{k} (${money(eps[k])}) is the company's own figure {said[k]}, with the businesses since discontinued in it (${v['gaap']:.2f} from continuing operations with the charges; no figure without both is given)" for k, v in own.items() if k in old]
    s_ = "; figures printed before the 2-for-1 split of 2006-12-12 are halved" if any(v["divided_by"] == 2 for v in de.values()) else ""
    VINT.append({"published": pub(sid), "doc": SRC[sid][2], "sources": srcs, "fy_label": f"FY{y % 100:02d}", "company": "Emerson Electric Co.", "exchange": "NYSE", "symbol": "EMR",
                 "business_line": f"industrial technology ({'; '.join(names)})",
                 "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds,
                 "normalization": "GAAP diluted EPS from continuing operations, but " + ", and ".join(texts) + s_,
                 "pe_window_start": None, "one_off_test": {k: {"source": x[0], "item_m": x[1], "income_m": x[2], "note": x[3]} for k, x in ONE_OFF.items() if k in eps},
                 "prev_fy_sales_growth": pct(a0["sales"], a["sales"]), "prev_fy_op_margin": round(m(a["sales"] - a["cogs"] - a["sga"], a["sales"]), 2), "prev_fy_pretax_margin": round(m(a["pt"] + im, a["sales"]), 2),
                 "prev_fy_pretax_margin_note": f"earnings from continuing operations before income taxes{' and goodwill impairment' if im > 0 else ' and without the divestiture gains' if im < 0 else ''}, ${a['pt'] + im:,.0f}M on ${a['sales']:,.0f}M of net sales",
                 "tax_rate": r4(tax / (a["pt"] + im)), "tax_note": tn,
                 "groups": [[n, v[2], pct(v[1], v[2])] for n, v in gr.items()], "groups_basis": f"FY{y % 100:02d} segment sales before eliminations, $M ({sid})",
                 "why": "DURABLE: the 10-K does not call its business cyclical. The business: Emerson '" + need(sid, WHY[sid]).rstrip(".") + "'; the risk: '" + need(sid, RISK).rstrip(".") + "'"})
    need(sid, NP[sid][0]), need(sid, CHAN["EM80" if y == 2017 else "EM57"])
    VINT[-1]["theme_reads"] = {
        "CLOUD": f"does not apply: the FY{y} 10-K does not contain the word 'cloud', and Emerson's own part in data centers is electric power conditioning, power reliability and environmental control{NP[sid][1]}",
        "ECOMMERCE": f"does not apply: Emerson runs no stores, the FY{y} 10-K does not contain the word 'e-commerce', and its largest business sells through 'a direct sales force'",
        "STREAMING": f"does not apply: Emerson owns no network or pay-TV service, and the FY{y} 10-K does not contain the word 'streaming'"}
    if y >= 2015:                                                   # ENERGY_TRANSITION goes live on 2015-12-12, under the FY2015 10-K
        VINT[-1]["theme_reads"]["ENERGY_TRANSITION"] = f"does not apply: Emerson owns no reserves or refineries but sells measurement and control products to those who do, and the FY{y} 10-K does not contain the words 'climate change' or 'greenhouse'"
for p in out:                                        # the full year of a Q4 release is the 10-K's that follows
    if "fy_actual" in p:
        a = p["fy_actual"]
        v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
        for k in ("revenue_usd_b", "eps_normalized", "diluted_shares_m"):
            assert v[k][str(a["fy"])] == a[k], (p["quarter"], k, v[k][str(a["fy"])], a[k])
        assert a.get("eps_gaap", a["eps_normalized"]) == v["eps_detail"][str(a["fy"])]["gaap"]
        assert v["prev_fy_op_margin"] == a["op_margin"] and v["prev_fy_pretax_margin"] == a["pretax_margin"] and v["groups"] == a["groups"] and v["tax_rate"] == a["tax_rate"], p["quarter"]
sheet["history_vintages"] += VINT

# ── prices: the fiscal quarters' highs and lows the 10-Ks print, against Yahoo's highs and lows of the day ──
pc, off_ = 0, []
Q_ = [("10-01", "12-31", -1), ("01-01", "03-31", 0), ("04-01", "06-30", 0), ("07-01", "09-30", 0)]
for sid, y in (("EM63", 2015), ("EM80", 2017)):
    sx = sec(sid + "x", r"^Common stock prices:?")
    hi, lo = row(sx, "High", 8), row(sx, "Low", 8)
    for i, (a, b, dy) in enumerate(Q_):
        for j, yy in ((0, y - 1), (1, y)):
            ds_ = [d for d in DAYS if f"{yy + dy}-{a}" <= d <= f"{yy + dy}-{b}"]
            for v, c in ((hi[2 * i + j], [max(PX[d][k] for d in ds_) for k in (0, 2)]), (lo[2 * i + j], [min(PX[d][k] for d in ds_) for k in (1, 2)])):
                pc += 1
                if min(abs(v / w - 1) for w in c) > 0.002:
                    off_.append((yy, i + 1, v, [round(w, 2) for w in c]))
print("price checks:", pc, "off by more than 0.2% from both the intraday and the closing extreme:", off_)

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
with open(os.path.join(DIR, "checklist_emr_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {len(sheet['guides'])} guides, {len(sheet['notes'])} notes, {sum(map(len, CHECK.values()))} strings on the checklist")
