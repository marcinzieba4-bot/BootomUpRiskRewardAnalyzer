#!/usr/bin/env python3
"""Extend retro/facts/COST.json with 2014-2017 (filings public from 2014-01-01 to 2017-12-31), asserting every earlier fact unchanged.

gen_cost_2010.py is loaded as a module: it regenerates the 2008-2013 sheet from the filings, and the sheet on disk, less everything published
after 2013-12-31, must equal it. The same discipline then holds for the new filings: each figure comes from its own labelled row, every rate
is computed, every quotation is asserted word for word in its own filing and written to the verbatim checklist. The downloads (outside the repository):
those of gen_cost.py's and gen_cost_2010.py's docstrings, then

    python3 retro/tools/edgar.py fetch 909832 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/cost/gen_cost_2014.py --filings <dir> [--out retro/facts/COST.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cost_2014.json

What the batch reads and decides is in retro/README.md, "COST 2014-2017".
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
START, CUT = "2014-01-01", "2017-12-31"

# ── the 2008-2013 sheet, regenerated, and the sheet on disk without the later facts ──
with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
    sys.argv = ["gen_cost_2010.py", "--filings", SP, "--out", os.path.join(tmp, "COST.json")]
    spec = importlib.util.spec_from_file_location("gen_cost_2010", os.path.join(HERE, "gen_cost_2010.py"))
    P0 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P0)
G = P0.G
F = json.loads(P0.out)
disk = json.load(open(SHEET, encoding="utf-8"))
for k in P0.DATED + ("special_dividends",):
    assert [x for x in disk[k] if x.get("published", x.get("effective")) < START] == F[k], (k, "an earlier fact differs")
assert {s: v for s, v in disk["sources"].items() if v["published"] < START} == F["sources"], "an earlier source differs"
assert disk["rule_t"] == F["rule_t"], "rule T differs"
row, quote, text, pct, r1, r2, finish = G.row, G.quote, G.text, G.pct, G.r1, G.r2, G.finish
G.CHECK.clear()

EX, K = "EX-99.1__*.rows.txt", "10-K__*.rows.txt"
REL, DIV = "results (8-K earnings release)", "the quarterly dividend raised to "
SEL_ = "five-year selected data, fiscal {}; segments, balance sheet, cash flow, business and risk text"
NEW = {
    "CO48": ("0001193125-14-099156", EX, f"Costco Q2 FY2014 {REL}", "Q2 FY14 results"),
    "CO49": ("0001193125-14-170661", EX, "Costco 8-K, dividend of April 29, 2014", DIV + "$.355"),
    "CO50": ("0001193125-14-215992", EX, f"Costco Q3 FY2014 {REL}", "Q3 FY14 results"),
    "CO51": ("0001193125-14-366091", EX, f"Costco Q4 FY2014 {REL}", "Q4 FY14 and fiscal 2014 results"),
    "CO52": ("0000909832-14-000021", K, "Costco FY2014 10-K", SEL_.format("2010-2014")),
    "CO53": ("0001193125-14-438210", EX, f"Costco Q1 FY2015 {REL}", "Q1 FY15 results"),
    "CO54": ("0001193125-15-027733", "EX-99.2__*.rows.txt", "Costco 8-K, special dividend of January 30, 2015", "the special cash dividend of $5.00 per share"),
    "CO55": ("0001193125-15-077595", EX, f"Costco Q2 FY2015 {REL}", "Q2 FY15 results"),
    "CO56": ("0001193125-15-137269", EX, "Costco 8-K, dividend and repurchase program of April 17, 2015", DIV + "$.40"),
    "CO57": ("0001193125-15-202323", EX, f"Costco Q3 FY2015 {REL}", "Q3 FY15 results"),
    "CO58": ("0001193125-15-333175", EX, f"Costco Q4 FY2015 {REL}", "Q4 FY15 and fiscal 2015 results"),
    "CO59": ("0000909832-15-000014", K, "Costco FY2015 10-K", SEL_.format("2011-2015")),
    "CO60": ("0001193125-15-398215", EX, f"Costco Q1 FY2016 {REL}", "Q1 FY16 results"),
    "CO61": ("0001193125-16-490672", EX, f"Costco Q2 FY2016 {REL}", "Q2 FY16 results"),
    "CO62": ("0001193125-16-543196", EX, "Costco 8-K, dividend of April 14, 2016", DIV + "$.45"),
    "CO63": ("0001193125-16-603698", EX, f"Costco Q3 FY2016 {REL}", "Q3 FY16 results"),
    "CO64": ("0001193125-16-725850", EX, f"Costco Q4 FY2016 {REL}", "Q4 FY16 and fiscal 2016 results"),
    "CO65": ("0000909832-16-000032", K, "Costco FY2016 10-K", SEL_.format("2012-2016")),
    "CO66": ("0001193125-16-787613", EX, f"Costco Q1 FY2017 {REL}", "Q1 FY17 results"),
    "CO67": ("0001193125-17-069544", EX, f"Costco Q2 FY2017 {REL}", "Q2 FY17 results; the membership fee increase of June 1, 2017"),
    "CO68": ("0001193125-17-139196", "8-K__*.rows.txt", "Costco 8-K, dividend and special dividend of April 25, 2017", DIV + "$.50; the special cash dividend of $7.00 per share"),
    "CO69": ("0001193125-17-184018", EX, f"Costco Q3 FY2017 {REL}", "Q3 FY17 results"),
    "CO70": ("0001193125-17-304742", EX, f"Costco Q4 FY2017 {REL}", "Q4 FY17 and fiscal 2017 results"),
    "CO71": ("0000909832-17-000014", K, "Costco FY2017 10-K", SEL_.format("2013-2017")),
    "CO72": ("0001193125-17-369704", EX, f"Costco Q1 FY2018 {REL}", "Q1 FY18 results"),
}
G.SRC.update(NEW)
for s, (acc, _, title, sup) in NEW.items():
    d, words = G.when(s)
    assert START <= d <= CUT, (s, d)
    G.PUB[s] = d
    F["sources"][s] = {"published": d, "title": title, "url": f"https://www.sec.gov/Archives/edgar/data/{G.CIK}/{acc.replace('-', '')}/{acc}-index.htm",
                       "supports": sup, "filed": words}
assert [G.PUB[s] for s in NEW] == sorted(G.PUB[s] for s in NEW), "source ids run in date order"
G.FYE.update({n: G.fye(n) for n in range(2014, 2018)})

# ── history vintages (P0's functions, with this range's 10-Ks) ──
VK = {2014: "CO52", 2015: "CO59", 2016: "CO65", 2017: "CO71"}
P0.VK.update(VK)
P0.TENK.update(VK)
SEL = P0.SEL
for fy, s in VK.items():
    yy = list(range(fy, fy - 5, -1))
    get = lambda lab: {y: v * 1000 for y, v in zip(yy, row(s, lab, SEL, n=5))}
    G.AN[s] = {"ns": get("Net sales"), "mf": get("Membership fees"), "op": get("Operating income"),        # merchandise costs left the five-year table in FY2015
               "cogs": {y: v * 1000 for y, v in zip(yy, G.stmt(s, "Merchandise costs"))}}
    G.EPS[s] = dict(zip(yy, row(s, "Net income per diluted common share attributable to Costco", SEL, n=5)))
    assert G.stmt(s, "Diluted") == [G.EPS[s][y] for y in yy[:3]], s
    assert [v * 1000 for v in G.stmt(s, "Net sales")] == [G.AN[s]["ns"][y] for y in yy[:3]], s
    G.SHARES[s] = dict(zip(yy[:3], G.stmt(s, "Diluted", nth=1)))


def tenk_comps(s):
    """total company comparable sales of the year: 'Total' to FY2014, 'Total Company' after"""
    return row(s, "Total" if s == "CO52" else "Total Company", SEL, n=5)[0]


P0.tenk_comps = tenk_comps


def vintage(fy, reported_words, why, cash):
    """P0's vintage; a year that has left the ten takes its adjusted figure, note and source with it"""
    v, s = P0.vintage(fy, reported_words, why, cash), VK[fy]
    notes = [n for y, n in ((2005, P0.n05), (2007, P0.n07)) if str(y) in v["eps_normalized"]]
    v["normalization"] = "diluted EPS, each year from the latest 10-K that reports it; " + "; ".join(notes + [reported_words])
    used = {s, *v["eps_sources"].values(), *v["shares_sources"].values(), *(P0.src_for(int(y), fy) for y in v["eps_normalized"])}
    v["sources"] = sorted(used, key=lambda x: int(x[2:]))
    return v


def why(s, wide, names):
    y = NEW[s][2].split()[-2] + " 10-K"
    con = re.search(r"We operate membership warehouses based on the concept that .*? rapid inventory turnover", text(s)[0]).group(0)
    ind = re.search(r"Our industry is highly competitive, based on factors such as .*? customer service", text(s)[0]).group(0)
    risk = re.search(r"Higher energy and gasoline costs, inflation, levels of unemployment.*?demand for our products and services", text(s)[0]).group(0)
    return (f"A membership warehouse operator (the {y}: '{quote(s, con)}'). '{quote(s, ind)}'; next to other warehouse clubs "
            f"'{quote(s, wide)}'. '{quote(s, names)}' Its risk factors: '{quote(s, risk)}'")


W14 = ("we compete on a worldwide basis with global, national and regional wholesalers and retailers, including supermarkets, supercenters, "
       "department and specialty stores, gasoline stations, and internet retailers")
W16 = ("We compete on a worldwide basis with global, national, and regional wholesalers and retailers, including supermarkets, supercenters, "
       "department and specialty stores, gasoline stations, internet retailers, and operators selling a single category or narrow range of merchandise")
W17 = ("We compete on a worldwide basis with global, national, and regional wholesalers and retailers, including supermarkets, supercenters, "
       "internet retailers, gasoline stations, hard discounters, department and specialty stores, and operators selling a single category or narrow range of merchandise")
N14 = "Competitors such as Wal-Mart, Target, Kohl’s and Amazon.com are among our significant general merchandise retail competitors."
N15 = "Competitors such as Wal-Mart, Target, Kroger, and Amazon.com are among our significant general merchandise retail competitors."
N17 = "Wal-Mart, Target, Kroger, and Amazon.com are among our significant general merchandise retail competitors."


def cash(s, fy, t):
    return f"in fiscal {fy} and {fy - 1} '{quote(s, t)}' ($ millions, FY{fy} 10-K)"


TB = "with no EPS published without it"
t13 = "FY13 includes a tax benefit of $0.14 a share on that year's special dividend"
t15 = f"FY15 includes a tax benefit of '{quote('CO59', '$0.13 per diluted share, in connection with the special cash dividend paid to the Company' + chr(39) + 's 401(k) Plan participants')}'"
t17 = ("FY17 has 53 weeks and includes a tax benefit of '" + quote("CO71", "$0.19 per diluted share, in connection with the special cash dividend paid to the Company's 401(k) Plan participants") +
       "' and '" + quote("CO71", "other net benefits of approximately $51, or $0.07 per diluted share, for non-recurring net legal and other matters") + "'")
VINT = [
    vintage(2014, f"FY08 to FY14 as reported (FY12 has 53 weeks; {t13}, {TB})", why("CO52", W14, N14),
            cash("CO52", 2014, "we repurchased 2,915,000 and 357,000 shares of common stock, at an average price of $114.45 and $96.41, totaling approximately $334 and $34, respectively")),
    vintage(2015, f"FY08 to FY15 as reported (FY12 has 53 weeks; {t13} and {t15}, {TB})", why("CO59", W14, N15),
            cash("CO59", 2015, "we repurchased 3,456,000 and 2,915,000 shares of common stock, at an average price of $142.87 and $114.45, totaling approximately $494 and $334, respectively")),
    vintage(2016, f"FY08 to FY16 as reported (FY12 has 53 weeks; {t13} and {t15}, {TB})", why("CO65", W16, N15),
            cash("CO65", 2016, "we repurchased 3,184,000 and 3,456,000 shares of common stock, at an average price of $149.90 and $142.87, totaling approximately $477 and $494, respectively")),
    vintage(2017, f"FY08 to FY17 as reported (FY12 has 53 weeks; {t13}; {t15}; {t17}; no EPS published without any of them)", why("CO71", W17, N17),
            cash("CO71", 2017, "we repurchased 2,998,000 and 3,184,000 shares of common stock, at average prices of $157.87 and $149.90, totaling approximately $473 and $477, respectively")),
]
# the live themes read on each 10-K in force: CLOUD (2012-10-30), STREAMING (2015-08-04) and ENERGY_TRANSITION (2015-12-12) out of scope
GAS = "We also sell a substantial amount of gasoline, the demand for which could be impacted by concerns about climate change"
for (fy, s), v in zip(VK.items(), VINT):
    t, low = text(s)[0], text(s)[0].lower()
    assert low.count("cloud") == 1 and "streaming" not in low, s
    k = f"FY{fy} 10-K"
    cl = re.search(r"entrust that information to third.party business associates, including cloud service providers (?:who|that) perform activities for us", t).group(0)
    v["theme_reads"] = {"CLOUD": f"the {k} names the cloud once, as a service it buys ('{quote(s, cl)}')", "STREAMING": f"the {k} does not contain the word streaming"}
    if fy >= 2015:
        v["theme_reads"]["ENERGY_TRANSITION"] = f"the {k} speaks of fuel as a retailer ('{quote(s, GAS)}'), not of reserves or refining"
F["history_vintages"] += VINT

# ECOMMERCE, live from 2015-01-01 and scoped to physical retail: each 10-K's competition risk factor (the LOW and WMT encoding)
RISK = "The evolution of retailing in online and mobile channels has improved the ability of customers to comparison shop with digital devices, which has enhanced competition."
OFF = {2014: ("Net sales for our online business were approximately 3% of our consolidated net sales.", "3%"),
       2015: ("Net sales for our online business were approximately 3% of our net sales in each of the last three fiscal years.", "3%"),
       2016: ("Net sales for our online business were approximately 4% of our net sales in 2016 and 3% in 2015 and 2014, respectively.", "4%"),
       2017: ("Net sales for our online business were approximately 4% of our total net sales in 2017 and 2016, respectively, and 3% in 2015.", "4%")}
F["events"] += [{"published": G.PUB[s], "source": s, "theme": "ECOMMERCE", "kind": "ecommerce_company_acknowledged", "doc": f"FY{fy} 10-K", "risk_quote": quote(s, RISK),
                 "risk_short": f"online and mobile retailing '{quote(s, 'has enhanced competition')}'", "offering": f"it sells online itself: '{quote(s, OFF[fy][0])}'",
                 "offering_short": f"online sales about {OFF[fy][1]} of fiscal {fy} net sales"} for fy, s in VK.items()]
quote("CO52", "Aug. 31, 2014 | Sept. 1, 2013 | Sept. 2, 2012 | Aug. 28, 2011 | Aug. 29, 2010")
quote("CO52", "As of and for the year ended | (52 weeks) | (52 weeks) | (53 weeks) | (52 weeks) | (52 weeks)")
quote("CO71", "Sept. 3, 2017 | Aug. 28, 2016 | Aug. 30, 2015 | Aug. 31, 2014 | Sept. 1, 2013")
quote("CO71", "As of and for the year ended | (53 weeks) | (52 weeks) | (52 weeks) | (52 weeks) | (52 weeks)")
for s in ("CO59", "CO65", "CO71"):
    quote(s, "the fiscal year ending on the Sunday closest to August 31")

# ── prints ──
Z = P0.Z


def prt(sid, q, fy, note, ex="excluding gasoline price and foreign exchange effects, total company ", weeks=None, wh=r"currently operates? (\d+) warehouses", split=True, same_row=False):
    """split: Canada and Other International apart (from Q4 FY15), before that one International row; same_row: the figure without gasoline and
    currency stands beside the reported one (Q1 FY18), not in a second table"""
    n = 2 if q == 1 else 4
    raw = {}
    for k, lab in P0.LINES:
        v = row(sid, lab, n=n)
        raw[k], raw[k + "0"] = v[0] * 1000, v[1] * 1000
    e, sh = row(sid, "Diluted", n=n), row(sid, "Diluted", nth=1, n=n)
    raw.update(eps=e[0], eps0=e[1], shares=sh[0])
    tot = "Total Company" if split or q in (1, 4) else "Total"
    c = lambda lab, nth=0: row(sid, lab, nth=nth)
    exv = c(tot)[1] if same_row else c(tot, 1)[0]
    m = re.search(wh, text(sid)[0])
    quote(sid, m.group(0))
    p = re.search(r"The Company plans to open .*?\.(?=\s|$)", text(sid)[0])
    nx = f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d} results"
    out = finish(sid, q, fy, weeks or ("16 weeks" if q == 4 else "12 weeks"), raw, Z, Z, [c(tot)[0], c("U.S.")[0], None if split else c("International")[0]],
                 f"{ex}{exv:+g}%", int(m.group(1)), quote(sid, p.group(0)) if p else None, nx, [raw["eps"], raw["eps0"], "as reported"], note, "", (), "")
    if split:
        out.update(comps_ca=c("Canada")[0], comps_oi=c("Other International")[0])
    return out


q_ = P0.q_
T15 = q_("CO55", "Net income was positively impacted by a $57 million ($0.13 per diluted share) tax benefit in connection with February’s special cash dividend to the extent received by the Company 401(k) plan participants. "
         "In addition, this quarter’s net income was negatively impacted by a $14 million ($0.03 per diluted share) tax charge relating to an ongoing income tax matter.")
P = [
    prt("CO48", 2, 2014, "the release is dated March 6, 2014, and its 8-K was filed on March 14; the year-ago quarter: " +
        q_("CO48", "Last year’s net income was positively impacted by a $62 million ($0.14 per diluted share) tax benefit in connection with the portion of the special cash dividend paid by the Company in December 2012 to the Company 401(k) plan participants.") + " (left in)", split=False),
    prt("CO50", 3, 2014, "", split=False),
    prt("CO51", 4, 2014, "", split=False),
    prt("CO53", 1, 2015, "", split=False),
    prt("CO55", 2, 2015, T15 + " (both left in)", split=False),
    prt("CO57", 3, 2015, "", split=False),
    prt("CO58", 4, 2015, ""),
    prt("CO60", 1, 2016, ""),
    prt("CO61", 2, 2016, "the year-ago quarter: " + q_("CO61", "Net income for the quarter last year was positively impacted by a $57 million ($0.13 per diluted share) tax benefit in connection with a special cash dividend received by the Company 401(k) plan participants, and was negatively impacted by a $14 million ($0.03 per diluted share) tax charge relating to an ongoing income tax matter.") + " (left in)"),
    prt("CO63", 3, 2016, ""),
    prt("CO64", 4, 2016, ""),
    prt("CO66", 1, 2017, q_("CO66", "This year’s first quarter benefited from a non-recurring $51 million ($.07 per diluted share after tax) legal settlement.") + " (left in)"),
    prt("CO67", 2, 2017, "announced with the release: " + q_("CO67", "effective June 1, 2017, it will increase annual membership fees by $5 for U.S. and Canada Goldstar (individual), Business, and Business add-on members (“Primary” Members)",
                                                             "The fee increases will impact around 35 million members, roughly half of them Executive Members.")),
    prt("CO69", 3, 2017, q_("CO69", "Net income was positively impacted by an $82 million ($0.19 per diluted share) tax benefit in connection with the $7.00 per share special cash dividend announced on April 25, 2017, to the extent to be received by the Company’s 401(k) plan participants.") + " (left in)"),
    prt("CO70", 4, 2017, "the quarter has 17 weeks against 16 the year before, as published; e-commerce comparable sales " + f"{row('CO70', 'E-commerce', n=3)[0]:+g}%", weeks="17 weeks (against 16)",
        wh=r"ended its 2017 fiscal year with (\d+) warehouses in operation"),
    prt("CO72", 1, 2018, f"e-commerce comparable sales {row('CO72', 'E-commerce', n=2)[0]:+g}%; " +
        q_("CO72", "Combined, these factors produced an estimated net benefit of approximately 1.5% in the U.S., and slightly less worldwide.") + " (the timing of the Thanksgiving holiday); " +
        q_("CO72", "This year’s first quarter benefited from a $41 million ($0.09 per diluted share) tax benefit related to a change in accounting rules for stock-based compensation.",
           "Last year’s first quarter benefited from a non-recurring $51 million ($0.07 per diluted share after tax) legal settlement.") + " (both left in)", same_row=True),
]
by = {p["quarter"]: p for p in F["prints"] + P}
for a, w in ((2014, ""),
             (2015, "; '" + quote("CO58", "Net income this year was positively impacted by a $57 million ($.13 per diluted share) tax benefit") + "', left in: no EPS is published without it"),
             (2016, ""),
             (2017, ", 53 weeks; '" + quote("CO70", "Net income was positively impacted by an $82 million ($0.19 per diluted share) tax benefit in connection with the third-quarter special cash dividend and other net benefits of approximately $51 million ($0.07 per diluted share after tax) for nonrecurring net legal and other matters.")
              + "', left in: no EPS is published without them")):
    p = by[f"Q4 FY{a % 100}"]
    p["fy_actual"] = P0.fy_actual(p["source"], a, w)
quote("CO70", "17 WeeksEnded | 16 WeeksEnded | 53 WeeksEnded | 52 WeeksEnded")
for p in P:            # each year-ago column equals the quarter's own release
    old = by[f"Q{p['q']} FY{(p['fy'] - 1) % 100:02d}"]["raw"]
    for k in ("ns", "mf", "cogs", "op", "eps"):
        assert p["raw"][k + "0"] == old[k], (p["quarter"], k, p["raw"][k + "0"], old[k])
F["prints"] += P

# ── dividends: each rate from its first filing; the two special dividends are no rate (the SPGI 2012 rule) ──
F["dividends"] += [
    {"published": G.PUB["CO49"], "source": "CO49", "quarterly": 0.355, "annual": 1.42, "quote": quote("CO49", "approved an increase from $.31 to $.355 per share, or from $1.24 to $1.42 per share on an annualized basis")},
    {"published": G.PUB["CO56"], "source": "CO56", "quarterly": 0.4, "annual": 1.6, "quote": quote("CO56", "approved a quarterly increase from $.355 to $.40 per share, or $1.60 per share on an annualized basis")},
    {"published": G.PUB["CO62"], "source": "CO62", "quarterly": 0.45, "annual": 1.8, "quote": quote("CO62", "approved a quarterly increase from $.40 to $.45 per share, or $1.80 per share on an annualized basis")},
    {"published": G.PUB["CO68"], "source": "CO68", "quarterly": 0.5, "annual": 2.0, "quote": quote("CO68", "approved an increase to 50 cents per share, or $2.00 annually")}]
F["special_dividends"] += [
    {"published": G.PUB["CO54"], "source": "CO54", "amount": 5.0, "quote": quote(
        "CO54", "declared a special cash dividend on Costco common stock of $5.00 per share, payable February 27, 2015, to shareholders of record as of the close of business on February 9, 2015")},
    {"published": G.PUB["CO68"], "source": "CO68", "amount": 7.0, "quote": quote(
        "CO68", "declared a special cash dividend on the Company’s common stock of $7.00 per share, payable May 26, 2017, to shareholders of record at the close of business on May 10, 2017")}]

# the 10-Ks' quarterly closing highs and lows against Yahoo's closes: the share basis, and closes left unadjusted for the special dividends
for s, q, a, b in (("CO52", "Fourth Quarter", "2014-05-12", "2014-08-31"), ("CO59", "Second Quarter", "2014-11-24", "2015-02-15"),
                   ("CO65", "Fourth Quarter", "2016-05-09", "2016-08-28"), ("CO71", "Third Quarter", "2017-02-13", "2017-05-07"), ("CO71", "Fourth Quarter", "2017-05-08", "2017-09-03")):
    hi, lo = row(s, q)[:2]
    c = [G.CLOSE[x] for x in G.TDAYS if a <= x <= b]
    assert abs(max(c) - hi) < 0.011 and abs(min(c) - lo) < 0.011, (s, b, max(c), hi, min(c), lo)
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
ck = {f: sorted(set(s)) for f, s in G.CHECK.items()}
with open(os.path.join(SP, "checklist_cost_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == out
    print("identical to the sheet on disk" if same else "DIFFERS from the sheet on disk")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"{A.out}: {len(F['history_vintages'])} vintages, {len(F['prints'])} prints; {sum(map(len, ck.values()))} strings to check")
for p in P:
    print(p["quarter"], p["published"], p["weeks"], p["sales_pct"], p["membership_pct"], p["gross_margin_bp"], p["op_margin_bp"], p["comps_pct"], p["comps_us"], p["comps_intl"],
          p.get("comps_ca"), p.get("comps_oi"), p["comps_ex"][-5:], p["eps_q"], p["eps_q_prior"], p["warehouses"], p["warehouse_plan"] and p["warehouse_plan"][:60])
for v in VINT:
    print(v["published"], v["eps_normalized"], v["prev_fy_comps"], v["prev_fy_warehouses"], v["cash_b"], v["debt_b"], v["fcf_b"], v["groups"], v["sources"], v["eps_sources"], v["shares_sources"])
