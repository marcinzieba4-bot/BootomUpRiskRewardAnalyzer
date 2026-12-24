#!/usr/bin/env python3
"""Extend retro/facts/COST.json with 2018-2021 (filings public from 2018-01-01 to 2021-12-31), asserting every earlier fact unchanged.

gen_cost_2014.py is loaded as a module: it regenerates the 2008-2017 sheet from the filings, and the sheet on disk, less everything published
after 2017-12-31, must equal it. The same discipline then holds for the new filings: each figure comes from its own labelled row, every rate
is computed, every quotation is asserted word for word in its own filing and written to the verbatim checklist. The downloads (outside the
repository): those of the three earlier generators' docstrings, then

    python3 retro/tools/edgar.py fetch 909832 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/cost/gen_cost_2018.py --filings <dir> [--out retro/facts/COST.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cost_2018.json

What the batch reads and decides is in retro/README.md, "COST 2018-2021".
"""
import argparse
import contextlib
import importlib.util
import io
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SHEET = os.path.join(REPO, "retro", "facts", "COST.json")
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--out", default=SHEET)
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
START, CUT = "2018-01-01", "2021-12-31"

# ── the 2008-2017 sheet, regenerated, and the sheet on disk without the later facts ──
with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
    sys.argv = ["gen_cost_2014.py", "--filings", SP, "--out", os.path.join(tmp, "COST.json")]
    spec = importlib.util.spec_from_file_location("gen_cost_2014", os.path.join(HERE, "gen_cost_2014.py"))
    P1 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P1)
P0, G = P1.P0, P1.G
F = json.loads(P1.out)
disk = json.load(open(SHEET, encoding="utf-8"))
for k in P0.DATED + ("special_dividends",):
    assert [x for x in disk[k] if x.get("published", x.get("effective")) < START] == F[k], (k, "an earlier fact differs")
assert {s: v for s, v in disk["sources"].items() if v["published"] < START} == F["sources"], "an earlier source differs"
assert disk["rule_t"] == F["rule_t"], "rule T differs"
row, quote, text, r1, prt, q_ = G.row, G.quote, G.text, G.r1, P1.prt, P0.q_
G.CHECK.clear()

EX, K, REL, DIV = P1.EX, P1.K, P1.REL, P1.DIV
SEL_ = P1.SEL_
NEW = {
    "CO73": ("0001193125-18-073668", EX, f"Costco Q2 FY2018 {REL}", "Q2 FY18 results"),
    "CO74": ("0001193125-18-129200", EX, "Costco 8-K, dividend of April 24, 2018", DIV + "$.57"),
    "CO75": ("0001193125-18-180670", EX, f"Costco Q3 FY2018 {REL}", "Q3 FY18 results"),
    "CO76": ("0001193125-18-293414", EX, f"Costco Q4 FY2018 {REL}", "Q4 FY18 and fiscal 2018 results"),
    "CO77": ("0000909832-18-000013", K, "Costco FY2018 10-K", SEL_.format("2014-2018")),
    "CO78": ("0001193125-18-348921", EX, f"Costco Q1 FY2019 {REL}", "Q1 FY19 results"),
    "CO79": ("0001193125-19-067406", EX, f"Costco Q2 FY2019 {REL}", "Q2 FY19 results"),
    "CO80": ("0001193125-19-125993", EX, "Costco 8-K, dividend and repurchase program of April 26, 2019", DIV + "$.65"),
    "CO81": ("0001193125-19-161475", EX, f"Costco Q3 FY2019 {REL}", "Q3 FY19 results"),
    "CO82": ("0001193125-19-261698", EX, f"Costco Q4 FY2019 {REL}", "Q4 FY19 and fiscal 2019 results"),
    "CO83": ("0000909832-19-000019", K, "Costco FY2019 10-K", SEL_.format("2015-2019")),
    "CO84": ("0001193125-19-312824", EX, f"Costco Q1 FY2020 {REL}", "Q1 FY20 results"),
    "CO85": ("0001193125-20-063247", EX, f"Costco Q2 FY2020 {REL}", "Q2 FY20 results"),
    "CO86": ("0001193125-20-109082", EX, "Costco 8-K, dividend of April 15, 2020", DIV + "$.70"),
    "CO87": ("0001193125-20-110803", "8-K__*.rows.txt", "Costco 8-K, notes and COVID-19 statement of April 17, 2020",
             "operating expenses of the outbreak estimated to 'exceed $250 million' for Q3 FY20 (words)"),
    "CO88": ("0001193125-20-154276", EX, f"Costco Q3 FY2020 {REL}", "Q3 FY20 results"),
    "CO89": ("0001193125-20-253502", EX, f"Costco Q4 FY2020 {REL}", "Q4 FY20 and fiscal 2020 results"),
    "CO90": ("0000909832-20-000017", K, "Costco FY2020 10-K", SEL_.format("2016-2020")),
    "CO91": ("0001193125-20-296223", EX, "Costco 8-K, special dividend of November 16, 2020", "the special cash dividend of $10 per share"),
    "CO92": ("0001193125-20-314970", EX, f"Costco Q1 FY2021 {REL}", "Q1 FY21 results"),
    "CO93": ("0001193125-21-069673", EX, f"Costco Q2 FY2021 {REL}", "Q2 FY21 results"),
    "CO94": ("0001193125-21-116374", EX, "Costco 8-K, dividend of April 14, 2021", DIV + "$.79"),
    "CO95": ("0001193125-21-175491", EX, f"Costco Q3 FY2021 {REL}", "Q3 FY21 results"),
    "CO96": ("0001193125-21-280728", EX, f"Costco Q4 FY2021 {REL}", "Q4 FY21 and fiscal 2021 results"),
    "CO97": ("0000909832-21-000014", K, "Costco FY2021 10-K", "statement of income, fiscal 2019-2021 (no five-year table); segments, balance sheet, cash flow, business and risk text"),
    "CO98": ("0001193125-21-352764", EX, f"Costco Q1 FY2022 {REL}", "Q1 FY22 results"),
}
G.SRC.update(NEW)
for s, (acc, _, title, sup) in NEW.items():
    d, words = G.when(s)
    assert START <= d <= CUT, (s, d)
    G.PUB[s] = d
    F["sources"][s] = {"published": d, "title": title, "url": f"https://www.sec.gov/Archives/edgar/data/{G.CIK}/{acc.replace('-', '')}/{acc}-index.htm",
                       "supports": sup, "filed": words}
assert [G.PUB[s] for s in NEW] == sorted(G.PUB[s] for s in NEW), "source ids run in date order"
G.FYE.update({n: G.fye(n) for n in range(2018, 2022)})

# ── history vintages (P0's functions, with this range's 10-Ks); the FY2021 10-K has no five-year table (the ACN rule: Item 6 reserved) ──
VK = {2018: "CO77", 2019: "CO83", 2020: "CO90", 2021: "CO97"}
P0.VK.update(VK)
P1.VK.update(VK)
P0.TENK.update(VK)
SEL, LAST = P0.SEL, "CO97"
assert SEL not in text(LAST)[0]
for fy, s in VK.items():
    n = 3 if s == LAST else 5
    yy = list(range(fy, fy - n, -1))
    st = lambda lab, nth=0: G.stmt(s, lab, nth=nth)
    get = lambda lab: {y: v * 1000 for y, v in zip(yy, st(lab) if s == LAST else row(s, lab, SEL, n=5))}
    G.AN[s] = {"ns": get("Net sales"), "mf": get("Membership fees"), "op": get("Operating income"),
               "cogs": {y: v * 1000 for y, v in zip(yy, st("Merchandise costs"))}}
    G.EPS[s] = dict(zip(yy, st("Diluted") if s == LAST else row(s, "Net income per diluted common share attributable to Costco", SEL, n=5)))
    assert st("Diluted") == [G.EPS[s][y] for y in yy[:3]], s
    assert [v * 1000 for v in st("Net sales")] == [G.AN[s]["ns"][y] for y in yy[:3]], s
    G.SHARES[s] = dict(zip(yy[:3], st("Diluted", 1)))
_src_for = P0.src_for
P0.src_for = lambda y, fy: VK[2020] if fy == 2021 and y in (2017, 2018) else _src_for(y, fy)      # reported last by the FY2020 10-K


def tenk_row(sid, label, start=None, nth=0, n=None):
    """P0.vintage's rows; in the FY2021 10-K the five-year table's debt and warehouse counts come from the balance sheet and the warehouse table"""
    if sid == LAST and start == SEL:
        return {"Long-term debt, excluding current portion": lambda: row(sid, label, n=2), "End of year": lambda: row(sid, "Totals")[:1]}[label]()
    return row(sid, label, start, nth=nth, n=n)


def tenk_comps(s):
    """total company comparable sales of the year, in whole percent as the 10-Ks give it"""
    return row(s, "Total Company", "Increases in comparable sales:", n=3)[0] if s == LAST else row(s, "Total Company", SEL, n=5)[0]


P0.row, P0.tenk_comps = tenk_row, tenk_comps
quote(LAST, "Increases in comparable sales:")


def parts(s, t):
    """a passage of the filing, quoted in two pieces where a page number falls inside it"""
    return "' '".join(quote(s, x) for x in re.split(r" \d+ Table of Contents ", t))


def why(s, names):
    y, t = NEW[s][2].split()[-2] + " 10-K", text(s)[0]
    con = re.search(r"We operate membership warehouses (?:and e-commerce websites )?based on the concept that .*? rapid inventory turnover", t).group(0)
    ind = re.search(r"Our industry is highly competitive, based on factors such as .*? customer service", t).group(0)
    wide = re.search(r"We compete on a worldwide basis with global, .*? narrow range of merchandise", t).group(0)
    risk = re.search(r"Higher energy and gasoline costs, inflation, levels of unemployment.*?demand for our products and services", t).group(0)
    return (f"A membership warehouse operator (the {y}: '{quote(s, con)}'). '{quote(s, ind)}'; next to other warehouse clubs "
            f"'{quote(s, wide)}'. {names} Its risk factors: '{parts(s, risk)}'")


N18 = "'" + quote("CO77", "Walmart, Target, Kroger, and Amazon.com are among our significant general") + "' merchandise retail competitors."
N19 = "'" + quote("CO83", "Walmart, Target, Kroger, and Amazon.com are among our significant general merchandise retail competitors.") + "'"
N20 = "'" + quote("CO90", "Walmart, Target, Kroger, and Amazon are among our significant general merchandise retail competitors.") + "'"
N21 = "'" + quote("CO97", "Walmart, Target, Kroger, and Amazon are among our significant general merchandise retail competitors in the U.S.") + "'"
cash, t13, t15 = P1.cash, P1.t13, P1.t15
t17 = P1.t17
t18 = "FY18 includes a tax benefit of '" + quote("CO76", "$0.09 per diluted share") + "' on stock-based compensation"
t19 = "FY19 includes '" + quote("CO82", "a net benefit of $30 million or $0.07 per diluted share from primarily non-recurring items") + "'"
t20 = ("FY20 bears incremental wage and sanitation costs of COVID-19 of '" + quote("CO88", "47 cents per diluted share") + "' in the third quarter and '" +
       quote("CO89", "$0.47 per diluted share") + "' in the fourth")
t21 = ("FY21 bears COVID-19 premium wages of '" + quote("CO92", "$0.35 per diluted share") + "', '" + quote("CO93", "$0.41 per diluted share") + "' and '" +
       quote("CO95", "$0.09 per diluted share") + "' in the first three quarters, a write-off of information technology assets ('" +
       quote("CO96", "$0.14 per diluted share") + "') and a tax benefit on the special dividend ('" +
       quote("CO92", "$0.16 of which was due to the deductibility of the $10 per share special cash dividend") + "')")
NO = "no EPS published without any of them"
VINT = [
    P1.vintage(2018, f"FY09 to FY18 as reported (FY12 has 53 weeks; {t13}; {t15}; {t17}; {t18}; {NO})", why("CO77", N18),
               cash("CO77", 2018, "we repurchased 1,756,000 and 2,998,000 shares of common stock, at average prices of $183.13 and $157.87, totaling approximately $322 and $473, respectively")),
    P1.vintage(2019, f"FY10 to FY19 as reported (FY12 has 53 weeks; {t13}; {t15}; {t17}; {t18}; {t19}; {NO})", why("CO83", N19),
               cash("CO83", 2019, "we repurchased 1,097,000 and 1,756,000 shares of common stock, at average prices of $225.16 and $183.13, respectively, totaling approximately $247 and $322, respectively")),
    P1.vintage(2020, f"FY11 to FY20 as reported (FY12 has 53 weeks; {t13}; {t15}; {t17}; {t18}; {t19}; {t20}; {NO})", why("CO90", N20),
               cash("CO90", 2020, "we repurchased 643,000 and 1,097,000 shares of common stock, at average prices of $308.45 and $225.16, respectively, totaling approximately $198 and $247, respectively")),
    P1.vintage(2021, f"FY12 to FY21 as reported (FY12 has 53 weeks; {t13}; {t15}; {t17}; {t18}; {t19}; {t20}; {t21}; {NO})", why("CO97", N21),
               cash("CO97", 2021, "we repurchased 1,358,000 and 643,000 shares of common stock, at average prices of $364.39 and $308.45, respectively, totaling approximately $495 and $198, respectively")),
]
for v, extra in zip(VINT, (["CO76"], ["CO76", "CO82"], ["CO76", "CO82", "CO88", "CO89"], ["CO76", "CO82", "CO88", "CO89", "CO92", "CO93", "CO95", "CO96"])):
    v["sources"] = sorted({*v["sources"], *extra}, key=lambda x: int(x[2:]))          # the releases the normalization words quote

# the live themes read on each 10-K in force: CLOUD, STREAMING and ENERGY_TRANSITION as before, EV (2020-01-01) and CRYPTO (2020-10-21), all out of scope
CL = {2018: "entrust that information to third-party business associates, including cloud service-providers that perform activities for us",
      2019: "entrust that information to third-party business associates, including cloud service-providers that perform activities for us",
      2020: "our IT systems and networks, or those managed by third parties such as cloud providers",
      2021: "our IT systems and networks, or those managed by third parties such as cloud providers"}
for (fy, s), v in zip(VK.items(), VINT):
    low, k = text(s)[0].lower(), f"FY{fy} 10-K"
    assert low.count("cloud") == 1 and not re.search(r"streaming|electric vehicle|electric car|hybrid|crypto|blockchain|digital currenc", low), s
    v["theme_reads"] = {"CLOUD": f"the {k} names the cloud once, as a service it buys ('{quote(s, CL[fy])}')", "STREAMING": f"the {k} does not contain the word streaming",
                        "ENERGY_TRANSITION": f"the {k} speaks of fuel as a retailer ('{quote(s, P1.GAS)}'), not of reserves or refining"}
    if fy >= 2019:
        v["theme_reads"]["EV"] = f"the {k} names no electric vehicles, though Costco sells gasoline"
    if fy >= 2020:
        v["theme_reads"]["CRYPTO"] = f"the {k} does not mention crypto"
F["history_vintages"] += VINT

RISK = {2018: P1.RISK, **{y: "The evolution of retailing in online and mobile channels has improved the ability of customers to comparison shop, which has enhanced competition." for y in (2019, 2020, 2021)}}
OFF = {2018: ("Net sales for e-commerce represented approximately 4% of total net sales in 2018.", "4%"),
       2019: ("Net sales for e-commerce represented approximately 4% of total net sales in 2019.", "4%"),
       2020: ("Net sales for e-commerce represented approximately 6% of total net sales in 2020.", "6%"),
       2021: ("Net sales for e-commerce represented approximately 7% of total net sales in 2021.", "7%")}
F["events"] += [{"published": G.PUB[s], "source": s, "theme": "ECOMMERCE", "kind": "ecommerce_company_acknowledged", "doc": f"FY{fy} 10-K", "risk_quote": quote(s, RISK[fy]),
                 "risk_short": f"online and mobile retailing '{quote(s, 'has enhanced competition')}'", "offering": f"it sells online itself: '{quote(s, OFF[fy][0])}'",
                 "offering_short": f"online sales about {OFF[fy][1]} of fiscal {fy} net sales"} for fy, s in VK.items()]
quote("CO77", "Sept. 2, 2018 | Sept. 3, 2017 | Aug. 28, 2016 | Aug. 30, 2015 | Aug. 31, 2014")
quote("CO77", "As of and for the year ended | (52 weeks) | (53 weeks) | (52 weeks) | (52 weeks) | (52 weeks)")
quote("CO90", "Aug. 30, 2020 | Sept. 1, 2019 | Sept. 2, 2018 | Sept. 3, 2017 | Aug. 28, 2016")
quote("CO97", "References to 2021, 2020, and 2019 relate to the 52-week fiscal years ended August 29, 2021, August 30, 2020, and September 1, 2019, respectively.")
for s in VK.values():
    quote(s, "Our fiscal year ends on the Sunday closest to August 31.")

# ── prints: the company figure without gasoline and currency stands beside the reported one, except in the Q4 FY18 release (a second table) ──
AC = "excluding the impacts from changes in gasoline prices, foreign exchange, and an accounting change concerning revenue recognition (ASC 606), total company "
GF = "excluding the impacts from changes in gasoline prices and foreign exchange, total company "
W606 = "Excluding the impacts from changes in gasoline prices, foreign exchange, and a previously disclosed accounting change concerning revenue recognition (ASC 606)."
for s in ("CO78", "CO79", "CO81", "CO82"):
    quote(s, W606)
for s in ("CO84", "CO85", "CO88", "CO89", "CO92", "CO93", "CO95", "CO96", "CO98"):
    quote(s, "Excluding the impacts from changes in gasoline prices and foreign exchange.")
P1.row = lambda sid, label, *a, **k: row(sid, "Net Sales" if (sid, label) == ("CO81", "Net sales") else label, *a, **k)      # that release's own capital
ec = lambda s: f"e-commerce comparable sales {row(s, 'E-commerce')[0]:+g}%"
LI, LB = " (left in)", " (both left in)"
P = [
    prt("CO73", 2, 2018, ec("CO73") + "; " + q_("CO73", "This negatively impacted this year’s second quarter sales by approximately 1.4% in the U.S., and slightly less worldwide",
        "Earnings per share increased $0.17 due to a net income tax benefit of $74 million, as a result of the new tax laws.") + " (the timing of the Thanksgiving holiday; the tax benefit left in)", same_row=True),
    prt("CO75", 3, 2018, ec("CO75") + "; the year-ago quarter: " + q_("CO75", "Net income last year was positively impacted by an $82 million ($0.19 per diluted share) tax benefit in connection with the $7.00 per share special cash dividend declared in the third quarter of last year.") + LI, same_row=True),
    prt("CO76", 4, 2018, "the quarter has 16 weeks against 17 the year before, as published; " + ec("CO76") + "; " +
        q_("CO76", "it expects to report a material weakness in internal control", "there have been no misstatements identified in the financial statements as a result of these deficiencies"),
        weeks="16 weeks (against 17)", wh=r"ended its 2018 fiscal year with (\d+) warehouses in operation"),
    prt("CO78", 1, 2019, ec("CO78") + "; " + q_("CO78", "This year’s first quarter benefited from a $59 million ($0.13 per diluted share) tax benefit related to stock-based compensation and a $27 million ($0.06 per diluted share) tax benefit related to implementation of the 2017 Tax Act.",
        "In addition, the quarter includes a charge of $43 million ($31 million after-tax, $0.07 per diluted share) for an adjustment to our estimate of breakage on rewards earned prior to Fiscal Year 2019 for the Citi/Visa co-branded credit card program.") + " (all left in)", ex=AC, same_row=True),
    prt("CO79", 2, 2019, ec("CO79"), ex=AC, same_row=True),
    prt("CO81", 3, 2019, ec("CO81") + "; " + q_("CO81", "This year’s third quarter benefitted from a non-recurring tax item of $73 million, or 16 cents per diluted share.") + LI, ex=AC, same_row=True),
    prt("CO82", 4, 2019, ec("CO82") + "; " + q_("CO82", "This year’s fourth quarter was negatively impacted by a $123 million pre-tax reserve to SG&A ($96 million after-tax), or 22 cents per diluted share, related to a product tax assessment.") + LI, ex=AC, same_row=True),
    prt("CO84", 1, 2020, ec("CO84") + "; " + q_("CO84", "Total and comparable sales were negatively impacted by approximately one-half percent due to Thanksgiving occurring a week later this year.",
        "This year’s first quarter reflects a $77 million ($0.17 per diluted share) tax benefit related to stock-based compensation, compared to a $59 million ($0.13 per diluted share) similar benefit last year.") + LB, ex=GF, same_row=True),
    prt("CO85", 2, 2020, ec("CO85") + "; on Thanksgiving a week later: " + q_("CO85", "total and comparable sales were positively impacted by approximately one-half percent"), ex=GF, same_row=True),
    prt("CO88", 3, 2020, ec("CO88") + "; " + q_("CO88", "negatively impacted by $283 million pretax, or 47 cents per diluted share, from incremental wage and sanitation costs related to COVID-19",
        "Last year’s reported third quarter net income was $906 million, or $2.05 per diluted share, which included the benefit of a non-recurring tax item of $73 million, or 16 cents per share.") + LB, ex=GF, same_row=True),
    prt("CO89", 4, 2020, ec("CO89") + "; " + q_("CO89", "This year’s fourth quarter was negatively impacted by incremental expense related to COVID-19 premium wages and sanitation costs of $281 million pretax ($0.47 per diluted share) and a $36 million pretax charge ($0.06 per diluted share) related to the prepayment of $1.5 billion of debt.",
        "These items were partially offset by an $84 million pretax benefit ($0.15 per diluted share) for the partial reversal of a reserve of $123 million pretax ($0.22 cents per diluted share), related to a product tax assessment taken in the fourth quarter of last year.") + " (all left in)", ex=GF, same_row=True),
    prt("CO92", 1, 2021, ec("CO92") + "; " + q_("CO92", "This year’s first quarter included tax benefits of $145 million or $0.33 per diluted share, $0.16 of which was due to the deductibility of the $10 per share special cash dividend, to the extent received by the Company’s 401(k) plan participants; and $0.17 cents related to stock-based compensation.",
        "This year’s results reflect an expense for COVID-19 premium wages of $212 million pre-tax or $0.35 per diluted share.") + LB, ex=GF, same_row=True),
    prt("CO93", 2, 2021, ec("CO93") + "; net income " + q_("CO93", "includes $246 million pretax, or $0.41 per diluted share, in costs incurred primarily from COVID-19 premium wages") + LI, ex=GF, same_row=True),
    prt("CO95", 3, 2021, ec("CO95") + "; net income " + q_("CO95", "included $57 million pretax, or $0.09 per diluted share, in COVID-19 related costs, primarily from $2 per hour premium pay",
        "Last year’s third quarter net income was $838 million, or $1.89 per diluted share, inclusive of $283 million pretax, or $0.47 per diluted share of COVID related costs.") + LB, ex=GF, same_row=True),
    prt("CO96", 4, 2021, ec("CO96") + "; " + q_("CO96", "This year’s fourth quarter was negatively impacted by a write-off of certain information technology assets of $84 million pre-tax ($0.14 per diluted share).") + LI, ex=GF, same_row=True),
    prt("CO98", 1, 2022, ec("CO98") + "; " + q_("CO98", "This year included a tax benefit of $91 million, $0.21 per diluted share, related to stock-based compensation, and a write-off of certain information technology assets of $118 million pre-tax, $0.20 per diluted share.",
        "Last year included tax benefits of $145 million, $0.33 per diluted share, and incremental expenses for COVID-19 premium wages of $212 million pre-tax, $0.35 per diluted share.") + " (all left in)", ex=GF, same_row=True),
]
by = {p["quarter"]: p for p in F["prints"] + P}
LF = ", left in: no EPS is published without "
for a, w in ((2018, "; '" + quote("CO76", "Net income this year was positively impacted by a $41 million ($0.09 per diluted share) tax benefit in the first quarter, related to a change in accounting rules for stock-based compensation.") + "'" + LF + "it"),
             (2019, "; '" + quote("CO82", "this year’s net income was impacted by a net benefit of $30 million or $0.07 per diluted share from primarily non-recurring items") + "'" + LF + "it"),
             (2020, "; the COVID-19 costs of the third and fourth quarters" + LF + "them"),
             (2021, "; the COVID-19 premium wages, the asset write-off and the tax benefits" + LF + "them")):
    p = by[f"Q4 FY{a % 100}"]
    p["fy_actual"] = P0.fy_actual(p["source"], a, w)
    if a > 2018:                  # four columns from Q4 FY19: quarter, quarter adjusted, year, year adjusted
        p["fy_actual"]["comps"] = row(p["source"], "Total Company", n=4)[2]
quote("CO76", "16 WeeksEnded | 17 WeeksEnded | 52 WeeksEnded | 53 WeeksEnded")
quote("CO76", "$43.4 billion, an increase of 5.0 percent from $41.4 billion in the 17-week fourth quarter last year")
for p in P:            # each year-ago column equals the quarter's own release
    old = by[f"Q{p['q']} FY{(p['fy'] - 1) % 100:02d}"]["raw"]
    for k in ("ns", "mf", "cogs", "op", "eps"):
        assert p["raw"][k + "0"] == old[k], (p["quarter"], k, p["raw"][k + "0"], old[k])
for a in range(2018, 2022):          # the four quarters add up to the year (rounded to $ millions)
    for k in ("ns", "mf", "op"):
        assert abs(sum(by[f"Q{q} FY{a % 100}"]["raw"][k] for q in (1, 2, 3, 4)) - G.AN[VK[a]][k][a]) <= 2000, (a, k)
F["prints"] += P

# ── the one forecast of the range: a one-sided bound on one quarter's costs, so words and no field (the rule of the 8-K of 2008-07-23) ──
F["guides"] += [{"fy": 2020, "published": G.PUB["CO87"], "source": "CO87", "doc": "8-K of 2020-04-17", "quarter": "Q3 FY20", "words_label": "cost words",
                 "eps_words": quote("CO87", "The outbreak and any preventative or protective actions that governments or we may take in respect of this coronavirus are likely to result in a period of business disruption, "
                                            "reduced member traffic and reduced sales in certain merchandise categories, and increased operating expenses, which we currently estimate will exceed $250 million "
                                            "for the fiscal quarter ending May 10, 2020."),
                 "note": "a one-sided bound on one quarter's costs, so no field"}]

# ── dividends: each rate from its first filing; the special dividend is no rate (the SPGI 2012 rule) ──
F["dividends"] += [
    {"published": G.PUB["CO74"], "source": "CO74", "quarterly": 0.57, "annual": 2.28, "quote": quote("CO74", "approved a quarterly increase from 50 to 57 cents per share, or $2.28 on an annualized basis")},
    {"published": G.PUB["CO80"], "source": "CO80", "quarterly": 0.65, "annual": 2.6, "quote": quote("CO80", "including a quarterly increase from 57 to 65 cents per share, or $2.60 per share on an annualized basis")},
    {"published": G.PUB["CO86"], "source": "CO86", "quarterly": 0.7, "annual": 2.8, "quote": quote("CO86", "approved a quarterly increase from 65 to 70 cents per share, or $2.80 on an annualized basis")},
    {"published": G.PUB["CO94"], "source": "CO94", "quarterly": 0.79, "annual": 3.16, "quote": quote("CO94", "approved a quarterly increase from 70 to 79 cents per share, or $3.16 on an annualized basis")}]
F["special_dividends"] += [
    {"published": G.PUB["CO91"], "source": "CO91", "amount": 10.0, "quote": quote(
        "CO91", "declared a special cash dividend on Costco common stock of $10 per share, payable December 11, 2020, to shareholders of record as of the close of business on December 2, 2020")}]

# the FY2018 10-K's quarterly closing highs and lows against Yahoo's closes (the later 10-Ks print none)
for q, a, b in (("Fourth Quarter", "2018-05-14", "2018-09-02"), ("Second Quarter", "2017-11-27", "2018-02-18")):
    hi, lo = row("CO77", q)[:2]
    c = [G.CLOSE[x] for x in G.TDAYS if a <= x <= b]
    assert abs(max(c) - hi) < 0.011 and abs(min(c) - lo) < 0.011, (b, max(c), hi, min(c), lo)
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
ck = {f: sorted(set(s)) for f, s in G.CHECK.items()}
with open(os.path.join(SP, "checklist_cost_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == out
    print("identical to the sheet on disk" if same else "DIFFERS from the sheet on disk")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"{A.out}: {len(F['history_vintages'])} vintages, {len(F['prints'])} prints; {sum(map(len, ck.values()))} strings to check")
for p in P:
    print(p["quarter"], p["published"], p["weeks"], p["sales_pct"], p["membership_pct"], p["gross_margin_bp"], p["op_margin_bp"], p["comps_pct"], p["comps_us"],
          p.get("comps_ca"), p.get("comps_oi"), p["comps_ex"][-6:], p["eps_q"], p["eps_q_prior"], p["warehouses"])
for v in VINT:
    print(v["published"], v["eps_normalized"], v["prev_fy_comps"], v["prev_fy_warehouses"], v["cash_b"], v["debt_b"], v["fcf_b"], v["groups"], v["sources"], v["eps_sources"], v["shares_sources"])
for p in P:
    if p.get("fy_actual"):
        print(p["fy_actual"])
