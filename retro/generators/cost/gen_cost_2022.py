#!/usr/bin/env python3
"""Extend retro/facts/COST.json with 2022-2026 (filings public from 2022-01-01 to 2026-12-18), asserting every earlier fact unchanged.

gen_cost_2018.py is loaded as a module: it regenerates the 2008-2021 sheet from the filings, and the sheet on disk, less everything published
after 2021-12-31, must equal it. The same discipline then holds for the new filings: each figure comes from its own labelled row, every rate
is computed, every quotation is asserted word for word in its own filing and written to the verbatim checklist. The downloads (outside the
repository): those of the four earlier generators' docstrings, then

    python3 retro/tools/edgar.py fetch 909832 <dir> --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/cost/gen_cost_2022.py --filings <dir> [--out retro/facts/COST.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cost_2022.json

What the batch reads and decides is in retro/README.md, "COST 2022-2026".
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
START, CUT = "2022-01-01", "2026-12-18"

# ── the 2008-2021 sheet, regenerated, and the sheet on disk without the later facts ──
with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
    sys.argv = ["gen_cost_2018.py", "--filings", SP, "--out", os.path.join(tmp, "COST.json")]
    spec = importlib.util.spec_from_file_location("gen_cost_2018", os.path.join(HERE, "gen_cost_2018.py"))
    P2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P2)
P0, P1, G = P2.P0, P2.P1, P2.G
F = json.loads(P2.out)
disk = json.load(open(SHEET, encoding="utf-8"))
for k in P0.DATED + ("special_dividends",):
    assert [x for x in disk[k] if x.get("published", x.get("effective")) < START] == F[k], (k, "an earlier fact differs")
assert {s: v for s, v in disk["sources"].items() if v["published"] < START} == F["sources"], "an earlier source differs"
assert disk["rule_t"] == F["rule_t"], "rule T differs"
row, quote, text, q_ = G.row, G.quote, G.text, P0.q_
G.CHECK.clear()

EX, K, REL, DIV = P1.EX, P1.K, P1.REL, P1.DIV
SUP = "statement of income, fiscal {} (no five-year table); segments, balance sheet, cash flow, business and risk text"
NEW = {
    "CO99": ("0001193125-22-065629", EX, f"Costco Q2 FY2022 {REL}", "Q2 FY22 results"),
    "CO100": ("0001193125-22-104414", EX, "Costco 8-K, dividend of April 13, 2022", DIV + "$.90"),
    "CO101": ("0001193125-22-161034", EX, f"Costco Q3 FY2022 {REL}", "Q3 FY22 results"),
    "CO102": ("0001193125-22-249988", EX, f"Costco Q4 FY2022 {REL}", "Q4 FY22 and fiscal 2022 results"),
    "CO103": ("0000909832-22-000021", K, "Costco FY2022 10-K", SUP.format("2020-2022")),
    "CO104": ("0000909832-22-000029", EX, f"Costco Q1 FY2023 {REL}", "Q1 FY23 results"),
    "CO105": ("0000909832-23-000010", EX, f"Costco Q2 FY2023 {REL}", "Q2 FY23 results"),
    "CO106": ("0000909832-23-000019", EX, "Costco 8-K, dividend of April 19, 2023", DIV + "$1.02"),
    "CO107": ("0000909832-23-000025", EX, f"Costco Q3 FY2023 {REL}", "Q3 FY23 results"),
    "CO108": ("0000909832-23-000038", EX, f"Costco Q4 FY2023 {REL}", "Q4 FY23 and fiscal 2023 results"),
    "CO109": ("0000909832-23-000042", K, "Costco FY2023 10-K", SUP.format("2021-2023")),
    "CO110": ("0000909832-23-000062", EX, f"Costco Q1 FY2024 {REL}", "Q1 FY24 results; the special cash dividend of $15 per share"),
    "CO111": ("0000909832-24-000012", EX, f"Costco Q2 FY2024 {REL}", "Q2 FY24 results"),
    "CO112": ("0000909832-24-000020", EX, "Costco 8-K, dividend of April 10, 2024", DIV + "$1.16"),
    "CO113": ("0000909832-24-000026", EX, f"Costco Q3 FY2024 {REL}", "Q3 FY24 results"),
    "CO114": ("0000909832-24-000036", EX, "Costco 8-K, membership fee increase of July 10, 2024", "the membership fee increase effective September 1, 2024 (words)"),
    "CO115": ("0000909832-24-000043", EX, f"Costco Q4 FY2024 {REL}", "Q4 FY24 and fiscal 2024 results"),
    "CO116": ("0000909832-24-000049", K, "Costco FY2024 10-K", SUP.format("2022-2024")),
    "CO117": ("0000909832-24-000075", EX, f"Costco Q1 FY2025 {REL}", "Q1 FY25 results"),
    "CO118": ("0000909832-25-000012", EX, f"Costco Q2 FY2025 {REL}", "Q2 FY25 results"),
    "CO119": ("0000909832-25-000023", EX, "Costco 8-K, dividend of April 16, 2025", DIV + "$1.30"),
    "CO120": ("0000909832-25-000031", EX, f"Costco Q3 FY2025 {REL}", "Q3 FY25 results"),
    "CO121": ("0000909832-25-000093", EX, f"Costco Q4 FY2025 {REL}", "Q4 FY25 and fiscal 2025 results"),
    "CO122": ("0000909832-25-000101", K, "Costco FY2025 10-K", SUP.format("2023-2025")),
    "CO123": ("0000909832-25-000164", EX, f"Costco Q1 FY2026 {REL}", "Q1 FY26 results"),
    "CO124": ("0000909832-26-000025", EX, f"Costco Q2 FY2026 {REL}", "Q2 FY26 results"),
    "CO125": ("0000909832-26-000041", EX, "Costco 8-K, dividend of April 15, 2026", DIV + "$1.47"),
    "CO126": ("0000909832-26-000046", EX, f"Costco Q3 FY2026 {REL}", "Q3 FY26 results"),
    "CO127": ("0000909832-26-000084", EX, f"Costco Q4 FY2026 {REL}", "Q4 FY26 and fiscal 2026 results"),
    "CO128": ("0000909832-26-000093", K, "Costco FY2026 10-K", SUP.format("2024-2026")),
    "CO129": ("0000909832-26-000134", EX, "Costco 8-K, special dividend of November 10, 2026", "the special cash dividend of $30 per share"),
    "CO130": ("0000909832-26-000181", EX, f"Costco Q1 FY2027 {REL}", "Q1 FY27 results"),
}
G.SRC.update(NEW)
for s, (acc, _, title, sup) in NEW.items():
    d, words = G.when(s)
    assert START <= d <= CUT, (s, d)
    G.PUB[s] = d
    F["sources"][s] = {"published": d, "title": title, "url": f"https://www.sec.gov/Archives/edgar/data/{G.CIK}/{acc.replace('-', '')}/{acc}-index.htm",
                       "supports": sup, "filed": words}
assert [G.PUB[s] for s in NEW] == sorted(G.PUB[s] for s in NEW), "source ids run in date order"
G.FYE.update({n: G.fye(n) for n in range(2022, 2027)})

# ── history vintages (P0's functions, with this range's 10-Ks); none has a five-year table, so each reports three years (the ACN rule) ──
VK = {2022: "CO103", 2023: "CO109", 2024: "CO116", 2025: "CO122", 2026: "CO128"}
P0.VK.update(VK)
P1.VK.update(VK)
P0.TENK.update(VK)
SEL, SEG = P0.SEL, P0.SEG
BY_SEGMENT = ("CO122", "CO128")            # from FY2025 the segment table runs by segment and then by year
for fy, s in VK.items():
    assert SEL not in text(s)[0], s
    yy = list(range(fy, fy - 3, -1))
    get = lambda lab: {y: v * 1000 for y, v in zip(yy, G.stmt(s, lab))}
    G.AN[s] = {"ns": get("Net sales"), "mf": get("Membership fees"), "op": get("Operating income"), "cogs": get("Merchandise costs")}
    G.EPS[s] = dict(zip(yy, G.stmt(s, "Diluted")))
    G.SHARES[s] = dict(zip(yy, G.stmt(s, "Diluted", nth=1)))
    old = P0.TENK[fy - 1]                  # nothing restated: the two years both 10-Ks report agree
    for y in yy[1:]:
        assert G.EPS[s][y] == G.EPS[old][y] and all(G.AN[s][k][y] == G.AN[old][k][y] for k in G.AN[s]), (s, y, "a restated year")
_src_for = P0.src_for
# the last five-year table is the FY2020 10-K's; after it a year stays with the last 10-K that reported it
P0.src_for = lambda y, fy: P0.TENK[min(fy, max(y + 2, min(y + 4, 2020)))] if fy >= 2022 else _src_for(y, fy)


def tenk_row(sid, label, start=None, nth=0, n=None):
    """P0.vintage's rows, from the balance sheet, the warehouse table and the segment table as these 10-Ks print them"""
    if start == SEL:
        return {"Long-term debt, excluding current portion": lambda: row(sid, label, n=2), "End of year": lambda: row(sid, "Totals")[:1]}[label]()
    if start == SEG and sid in BY_SEGMENT:
        lines = [l.strip() for l in text(sid)[1]]
        got = [lines[i - 1] for i, l in enumerate(lines) if l.startswith("Total revenue | ")][1:]
        assert got == ["United States", "Canada", "Other International", "Total"], (sid, got)
        return [row(sid, label, nth=k + 1, n=3)[nth] for k in range(4)]          # row 0 is the statement of income's
    return row(sid, label, "OtherInternational | Total" if start == SEG else start, nth=nth, n=n)


def tenk_comps(s):
    """total company comparable sales of the year, in whole percent as the 10-Ks give it"""
    lines = [l.strip() for l in text(s)[1]]
    head = [next(x for x in reversed(lines[:i]) if re.match(r"(?:Net Sales|Increases|Changes) ?", x) and " | " not in x) for i, l in enumerate(lines) if l.startswith("Total Company | ")][:2]
    assert re.fullmatch(r"(?:Increases|Changes) in comparable sales(?:\(1\))?:", head[1]), (s, head)          # net sales, comparable sales, then without gasoline and currency
    return row(s, "Total Company", nth=1, n=3)[0]


P0.row, P0.tenk_comps = tenk_row, tenk_comps


def parts(s, t):
    """a passage of the filing, quoted in two pieces where a page number falls inside it"""
    return "' '".join(quote(s, x) for x in re.split(r" \d+ Table of Contents ", t))


def why(s):
    y, t = NEW[s][2].split()[-2] + " 10-K", text(s)[0]
    con = re.search(r"We operate membership warehouses and e-commerce (?:web)?sites based on the concept that .*? rapid inventory turnover", t).group(0)
    ind = re.search(r"Our industry is highly competitive, based on factors such as .*? customer service", t).group(0)
    wide = re.search(r"We compete on a worldwide basis with global, .*? narrow range of merchandise", t).group(0)
    names = "Walmart, Target, Kroger, and Amazon are among our significant general merchandise retail competitors in the U.S."
    risk = re.search(r"Higher energy and gasoline costs, inflation, levels of unemployment.*?demand for our products and services", t).group(0)
    return (f"A membership warehouse operator (the {y}: '{parts(s, con)}'). '{quote(s, ind)}'; next to other warehouse clubs "
            f"'{parts(s, wide)}'. '{quote(s, names)}' Its risk factors: '{parts(s, risk)}'")


cash = P1.cash
NO = "no EPS published without any of them"
t22 = ("FY22 includes a tax benefit of '" + quote("CO98", "$0.21 per diluted share, related to stock-based compensation") + "' and a write-off of information technology assets of '" +
       quote("CO98", "$0.20 per diluted share") + "' in the first quarter and a charge of '" + quote("CO101", "$0.13 per diluted share, for incremental benefits awarded under the new employee agreement") + "' in the third quarter")
t23 = ("FY23 has 53 weeks and bears charges, mainly for its charter shipping, of '" + quote("CO104", "$0.15 per diluted share") + "' in the first quarter and '" +
       quote("CO107", "$0.50 per diluted share") + "' in the third")
t24 = ("FY24 includes tax benefits of '" + quote("CO111", "$0.21 per diluted share") + "' on the special dividend and '" + quote("CO115", "$0.14 per diluted share, related to a transfer pricing settlement, and true-ups of tax reserves") + "'")
t25 = "FY25 includes a tax benefit of '" + quote("CO117", "$0.22 per diluted share, related to stock-based compensation") + "'"
t26 = ("FY26 includes a tax benefit of '" + quote("CO123", "$0.16 per diluted share, related to stock-based compensation") + "' and '" +
       quote("CO127", "a non-recurring benefit of $0.15 per diluted share from IEEPA tariff refunds received in the quarter") + "'")
T = {2013: P2.t13, 2015: P2.t15, 2017: P2.t17, 2018: P2.t18, 2019: P2.t19, 2020: P2.t20, 2021: P2.t21, 2022: t22, 2023: t23, 2024: t24, 2025: t25, 2026: t26}
NS = {2018: ["CO76"], 2019: ["CO82"], 2020: ["CO88", "CO89"], 2021: ["CO92", "CO93", "CO95", "CO96"], 2022: ["CO98", "CO101"], 2023: ["CO104", "CO107"], 2024: ["CO111", "CO115"],
      2025: ["CO117"], 2026: ["CO123", "CO127"], 2015: ["CO59"], 2017: ["CO71"]}
BUY = {2022: "we repurchased 863,000 and 1,358,000 shares of common stock, at average prices of $511.46 and $364.39, respectively, totaling approximately $442 and $495, respectively",
       2023: "we repurchased 1,341,000 and 863,000 shares of common stock, at average prices of $504.68 and $511.46, totaling approximately $677 and $442",
       2024: "we repurchased 1,004,000 and 1,341,000 shares of common stock, at an average price per share of $695.29 and $504.68, totaling approximately $698 and $677",
       2025: "we repurchased 943,000 and 1,004,000 shares of common stock, at an average price per share of $957.66 and $695.29, totaling approximately $903 and $698",
       2026: "we repurchased 891,000 and 943,000 shares of common stock, at an average price per share of $950.90 and $957.66, totaling $847 and $903"}
VINT = []
for fy, s in VK.items():
    ten = range(fy - 9, fy + 1)
    v = P0.vintage(fy, "", why(s), cash(s, fy, BUY[fy]))          # P1's wrapper adds the notes of fiscal 2005 and 2007, both out of the ten years
    v["normalization"] = (f"diluted EPS, each year from the latest 10-K that reports it; FY{(fy - 9) % 100:02d} to FY{fy % 100:02d} as reported ("
                          + "; ".join([T[y] for y in ten if y in T] + [NO]) + ")")
    used = {s, *v["eps_sources"].values(), *v["shares_sources"].values(), *(x for y in ten for x in NS.get(y, []))}
    v["sources"] = sorted(used, key=lambda x: int(x[2:]))
    VINT.append(v)

# the live themes read on each 10-K in force. Out of scope: CLOUD, STREAMING, ENERGY_TRANSITION, CRYPTO as before, GENAI (2022-11-30: its scope, products that
# AI substitutes, names no retailer) and GLP1 (2023-08-08: no 10-K names the drugs). EV (2020-01-01, its scope names fuel retail) goes on the watch list with
# the FY2022 10-K, the first whose own words name the policies for zero-emission vehicles (the rule that a watch item needs the company's own words)
GAS = {2022: P1.GAS, 2023: P1.GAS, **{y: "We sell a substantial amount of gasoline, the demand for which could be impacted by concerns and regulation about climate change." for y in (2024, 2025, 2026)}}
CL = {2022: "our IT systems and networks, or those managed by third parties such as cloud providers",
      2026: "those managed by third parties such as cloud providers", **{y: "Our IT systems and networks, or those managed by third parties such as cloud providers" for y in (2023, 2024, 2025)}}
AI = {2022: None, 2023: None,
      **{y: "Some competitors have greater financial resources and technology capabilities, including the faster adoption of artificial intelligence, better access to merchandise, and greater market penetration than we do." for y in (2024, 2025)},
      2026: "the emergence of AI tools may change consumer shopping habits and increase the competition we face."}
EVW = {2022: "More stringent fuel economy standards and public policies aimed at increasing the adoption of zero-emission and alternative fuel vehicles and other regulations related to climate change will affect our future operations and may adversely impact our profitability, and require significant capital expenditures.",
       2023: "More stringent fuel economy standards, changing public policies aimed at increasing the adoption of zero-emission and alternative fuel vehicles and other regulations related to climate change, and evolving consumer preferences will affect our future operations and will adversely impact certain elements of our profitability and require significant capital expenditures.",
       **{y: "More stringent fuel economy standards, changing public policies aimed at increasing the adoption of zero-emission and alternative fuel vehicles, and other regulations related to climate change may affect our future operations, adversely impact certain elements of our profitability, and require significant capital expenditures." for y in (2024, 2025, 2026)}}
assert "zero-emission" not in text("CO97")[0] and "zero emission" not in text("CO97")[0]
for (fy, s), v in zip(VK.items(), VINT):
    low, k = text(s)[0].lower(), f"FY{fy} 10-K"
    assert low.count("cloud") == 1 and not re.search(r"streaming|crypto|blockchain|digital currenc|glp-?1|obesity|weight.loss|semaglutide", low), s
    assert bool(AI[fy]) == bool(re.search(r"artificial intelligence|machine learning|generative", low)), s
    v["theme_reads"] = {"CLOUD": f"the {k} names the cloud once, as a service it buys ('{quote(s, CL[fy])}')", "STREAMING": f"the {k} does not contain the word streaming",
                        "ENERGY_TRANSITION": f"the {k} speaks of fuel as a retailer ('{quote(s, GAS[fy])}'), not of reserves or refining",
                        "CRYPTO": f"the {k} does not mention crypto",
                        "GENAI": (f"the {k} names artificial intelligence as a {'force in competition and shopping habits' if fy == 2026 else 'tool of competition among retailers'} ('{quote(s, AI[fy])}'), not as a substitute for the goods Costco sells"
                                  if AI[fy] else f"the {k} does not name artificial intelligence")}
    v["theme_reads"]["GLP1"] = f"the {k} names neither GLP-1 nor obesity drugs, though Costco sells food"
F["history_vintages"] += VINT

RISK = P2.RISK[2021]
OFF = {2022: ("Net sales for e-commerce represented approximately 7% of total net sales in 2022.", "7%"),
       2023: ("Net sales for e-commerce represented approximately 6% of total net sales in 2023.", "6%"),
       2024: ("Net sales for e-commerce represented approximately 7% of total net sales in 2024.", "7%"),
       2025: ("Net sales for e-commerce represented approximately 7% of total net sales in 2025.", "7%"),
       2026: ("Digitally-enabled sales, which represents sales that are initiated through a digital device, whether fulfilled through a warehouse or distribution center, as well as Costco Travel, represented 11% of total net sales in 2026.", "11%")}
for fy, s in VK.items():
    F["events"] += [
        {"published": G.PUB[s], "source": s, "theme": "ECOMMERCE", "kind": "ecommerce_company_acknowledged", "doc": f"FY{fy} 10-K", "risk_quote": quote(s, RISK),
         "risk_short": f"online and mobile retailing '{quote(s, 'has enhanced competition')}'", "offering": f"it sells online itself: '{quote(s, OFF[fy][0])}'",
         "offering_short": f"{'digitally-enabled' if fy == 2026 else 'online'} sales about {OFF[fy][1]} of fiscal {fy} net sales"},
        {"published": G.PUB[s], "source": s, "theme": "EV", "kind": "ev_company_acknowledged", "doc": f"FY{fy} 10-K", "risk_quote": quote(s, EVW[fy])}]
quote("CO103", "References to 2022, 2021, and 2020 relate to the 52-week fiscal years ended August 28, 2022, August 29, 2021, and August 30, 2020, respectively.")
quote("CO109", "References to 2023 relate to the 53-week fiscal year ended September 3, 2023.")
quote("CO116", "References to 2024 and 2022 relate to the 52-week fiscal years ended September 1, 2024, and August 28, 2022.")
quote("CO122", "References to 2025 and 2024 relate to the 52-week fiscal years ended August 31, 2025, and September 1, 2024.")
quote("CO128", "References to 2026, 2025, and 2024 relate to the 52-week fiscal years ended August 30, 2026, August 31, 2025, and September 1, 2024.")
for s in VK.values():
    quote(s, "Our fiscal year ends on the Sunday closest to August 31.")

# ── prints ──
GF = P2.GF
for s in ("CO99", "CO101", "CO102", "CO104", "CO105", "CO107", "CO108", "CO111", "CO113", "CO115", "CO117", "CO118", "CO120", "CO121", "CO123", "CO124", "CO126", "CO127"):
    quote(s, "Excluding the impacts from changes in gasoline prices and foreign exchange.")
quote("CO110", "Excluding impacts from changes in gasoline prices and foreign exchange.")
quote("CO130", "Comparable sales excluding the impacts from changes in gasoline prices and foreign exchange were as follows:")
P1.row = row
ec = lambda s: f"e-commerce comparable sales {row(s, 'E-commerce')[0]:+g}%"
de = lambda s: f"digitally-enabled comparable sales {row(s, 'Digitally-Enabled')[0]:+g}%"
LI, LB = " (left in)", " (both left in)"


def prt(sid, q, fy, note, **k):
    return P1.prt(sid, q, fy, note, ex=GF, same_row=k.pop("same_row", True), **k)


P = [
    prt("CO99", 2, 2022, ec("CO99") + "; the year-ago quarter: net income " + q_("CO99", "included $246 million pretax, $0.41 per diluted share, in costs incurred primarily from COVID-19 premium wages") + LI),
    prt("CO101", 3, 2022, ec("CO101") + "; net income " + q_("CO101", "included a one-time $77 million pretax charge, $0.13 per diluted share, for incremental benefits awarded under the new employee agreement effective March 14",
        "Last year’s third quarter net income was $1,220 million, $2.75 per diluted share, which included $57 million pretax, $0.09 per diluted share, in COVID-19 related costs, primarily from $2 per hour premium pay.") + LB),
    prt("CO102", 4, 2022, ec("CO102") + "; " + q_("CO102", "Last year’s fourth quarter was negatively impacted by a write-off of information technology assets of $84 million pre-tax ($0.14 per diluted share).") + LI),
    prt("CO104", 1, 2023, ec("CO104") + "; " + q_("CO104", "This year's results included a charge of $93 million pre-tax, $0.15 per diluted share, primarily related to downsizing our charter shipping activities, and a tax benefit of $53 million, $0.12 per diluted share, related to stock-based compensation.",
        "Last year's results included a write-off of certain information technology assets of $118 million pre-tax, $0.20 per diluted share, and a tax benefit of $91 million, $0.21 per diluted share, related to stock-based compensation.") + " (all left in)"),
    prt("CO105", 2, 2023, ec("CO105")),
    prt("CO107", 3, 2023, ec("CO107") + "; net income " + q_("CO107", "includes a non-recurring charge to merchandise costs of $298 million pretax, $0.50 per diluted share, primarily for the discontinuation of our charter shipping activities",
        "Last year's third quarter net income was $1.35 billion, $3.04 per diluted share, which included a non-recurring $77 million pretax charge, $0.13 per diluted share, for incremental employee benefits.") + LB),
    prt("CO108", 4, 2023, "the quarter has 17 weeks against 16 the year before, as published; " + ec("CO108"), weeks="17 weeks (against 16)"),
    prt("CO110", 1, 2024, ec("CO110") + "; " + q_("CO110", "Net sales were benefited by approximately one-half to one percent in the U.S. and worldwide from the shift of the fiscal calendar, as a result of the fifty-third week in fiscal year 2023.",
        "This year's results included a tax benefit of $44 million, $0.10 per diluted share, related to stock-based compensation.",
        "Last year's results included a charge of $93 million pre-tax, $0.15 per diluted share, primarily related to downsizing our charter shipping activities, and a tax benefit of $53 million, $0.12 per diluted share, related to stock-based compensation.") + " (all left in)"),
    prt("CO111", 2, 2024, ec("CO111") + "; " + q_("CO111", "Net sales for the Company were negatively impacted by approximately one and one-half percent for the quarter",
        "This year's second quarter net income was positively impacted by a $94 million ($0.21 per diluted share) tax benefit due to the deductibility of the $15 per share special dividend to the extent received by 401(k) plan participants.") + " (the shift of the fiscal calendar; both left in)"),
    prt("CO113", 3, 2024, ec("CO113") + "; " + q_("CO113", "Net sales were positively impacted by approximately 0.5 to 1.0 percent for the quarter from the shift of the fiscal calendar, as a result of the fifty-third week last year.",
        "Last year's third quarter net income was $1.30 billion, $2.93 per diluted share, which included a non-recurring charge to merchandise costs of $298 million pretax") + LB),
    prt("CO115", 4, 2024, "the quarter has 16 weeks against 17 the year before, as published; " + ec("CO115") + "; " +
        q_("CO115", "This year's results included a net non-recurring tax benefit of $63 million, $0.14 per diluted share, related to a transfer pricing settlement, and true-ups of tax reserves.") + LI, weeks="16 weeks (against 17)"),
    prt("CO117", 1, 2025, ec("CO117") + "; " + q_("CO117", "This year's results included a tax benefit of $100 million, $0.22 per diluted share, related to stock-based compensation.",
        "Last year's results included a tax benefit of $44 million, $0.10 per diluted share, also related to stock-based compensation.") + LB),
    prt("CO118", 2, 2025, ec("CO118") + "; " + q_("CO118", "Last year's second quarter net income was positively impacted by a $94 million ($0.21 per diluted share) tax benefit due to the deductibility of the $15 per share special dividend to the extent received by 401(k) plan participants.") + LI),
    prt("CO120", 3, 2025, ec("CO120")),
    prt("CO121", 4, 2025, ec("CO121") + "; " + q_("CO121", "Last year's results included a net non-recurring tax benefit of $63 million, $0.14 per diluted share, related to a transfer pricing settlement, and true-ups of tax reserves.") + LI),
    prt("CO123", 1, 2026, de("CO123") + "; " + q_("CO123", "This year’s results included a tax benefit of $72 million, $0.16 per diluted share, related to stock-based compensation, which last year was $100 million, $0.22 per diluted share.") + LB),
    prt("CO124", 2, 2026, de("CO124")),
    prt("CO126", 3, 2026, de("CO126")),
    prt("CO127", 4, 2026, de("CO127") + "; " + q_("CO127", "This year's fourth quarter was positively impacted by a non-recurring benefit of $0.15 per diluted share from IEEPA tariff refunds received in the quarter, less partial reinvestment of those refunds in increased member values.") + LI),
    prt("CO130", 1, 2027, f"digitally-enabled sales {row('CO130', 'Reported')[0]:+g}%; " + q_("CO130", "This year’s results include tax benefits of $56 million, $0.13 per diluted share, relating to stock-based compensation, and $153 million, $0.34 per diluted share, due to the deductibility of the $30 per share special dividend, to the extent received by our 401(k) plan participants.",
        "Additionally, we had a benefit of $0.26 per diluted share from IEEPA tariff refunds received in the quarter, less partial investment of those refunds in increased member values.",
        "Last year’s results included a tax benefit of $72 million, $0.16 per diluted share, also related to stock-based compensation.") + " (all left in)", same_row=False),
]
by = {p["quarter"]: p for p in F["prints"] + P}
LF = ", left in: no EPS is published without "
for a, w in ((2022, "; the first quarter's tax benefit and asset write-off and the third quarter's employee-benefit charge" + LF + "them"),
             (2023, ", 53 weeks; the charter shipping charges of the first and third quarters" + LF + "them"),
             (2024, "; the tax benefits of the second and fourth quarters" + LF + "them"),
             (2025, "; the first quarter's tax benefit on stock-based compensation" + LF + "it"),
             (2026, "; '" + quote("CO127", "a non-recurring benefit of $0.15 per diluted share from IEEPA tariff refunds received in the quarter") + "'" + LF + "it")):
    p = by[f"Q4 FY{a % 100}"]
    p["fy_actual"] = P0.fy_actual(p["source"], a, w)
    p["fy_actual"]["comps"] = row(p["source"], "Total Company", n=4)[2]       # quarter, quarter adjusted, year, year adjusted
quote("CO108", "17 Weeks Ended | 16 Weeks Ended | 53 Weeks Ended | 52 Weeks Ended")
quote("CO115", "16 Weeks Ended | 17 Weeks Ended | 52 Weeks Ended | 53 Weeks Ended")
for p in P:            # each year-ago column equals the quarter's own release
    old = by[f"Q{p['q']} FY{(p['fy'] - 1) % 100:02d}"]["raw"]
    for k in ("ns", "mf", "cogs", "op", "eps"):
        assert p["raw"][k + "0"] == old[k], (p["quarter"], k, p["raw"][k + "0"], old[k])
for a in range(2022, 2027):          # the four quarters add up to the year (rounded to $ millions)
    for k in ("ns", "mf", "op"):
        assert abs(sum(by[f"Q{q} FY{a % 100}"]["raw"][k] for q in (1, 2, 3, 4)) - G.AN[VK[a]][k][a]) <= 2000, (a, k)
F["prints"] += P

# ── the membership fee increase of 2024 came on an 8-K of its own: words and no field, until the print of the quarter in which it took effect ──
F["guides"] += [{"fy": 2024, "published": G.PUB["CO114"], "source": "CO114", "doc": "8-K of 2024-07-10", "quarter": "Q4 FY24", "words_label": "membership fee words",
                 "eps_words": quote("CO114", "effective September 1, 2024, it will increase annual membership fees by $5 for U.S. and Canada Gold Star (individual), Business, and Business add-on members") + "' '" +
                              quote("CO114", "The fee increases will impact around 52 million memberships, a little over half of which are Executive."),
                 "note": "a price change with no sales or EPS figure, so no field"}]

# ── dividends: each rate from its first filing; the special dividends are no rate (the SPGI 2012 rule) ──
for s, a, b, q in (("CO100", 0.9, 3.6, "approved a quarterly increase from 79 to 90 cents per share, $3.60 on an annualized basis"),
                   ("CO106", 1.02, 4.08, "approved a quarterly increase from 90 cents to $1.02 per share, $4.08 on an annualized basis"),
                   ("CO112", 1.16, 4.64, "approved a quarterly increase from $1.02 to $1.16 per share, $4.64 on an annualized basis"),
                   ("CO119", 1.3, 5.2, "approved a quarterly increase from $1.16 to $1.30 per share, $5.20 on an annualized basis"),
                   ("CO125", 1.47, 5.88, "approved a quarterly increase from $1.30 to $1.47 per share, $5.88 on an annualized basis")):
    F["dividends"].append({"published": G.PUB[s], "source": s, "quarterly": a, "annual": b, "quote": quote(s, q)})
F["special_dividends"] += [
    {"published": G.PUB["CO110"], "source": "CO110", "amount": 15.0, "quote": quote(
        "CO110", "declared a special cash dividend on Costco common stock of $15 per share, payable January 12, 2024, to shareholders of record as of the close of business on December 28, 2023")},
    {"published": G.PUB["CO129"], "source": "CO129", "amount": 30.0, "quote": quote(
        "CO129", "declared a special cash dividend of $30 per share on Costco common stock. It is payable December 4, 2026, to shareholders of record as of the close of business on November 24, 2026.")}]

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
ck = {f: sorted(set(s)) for f, s in G.CHECK.items()}
with open(os.path.join(SP, "checklist_cost_2022.json"), "w", encoding="utf-8") as fh:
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
    print(v["published"], v["eps_normalized"], v["prev_fy_comps"], v["prev_fy_warehouses"], v["cash_b"], v["debt_b"], v["fcf_b"], v["tax_rate"], v["groups"], v["sources"], v["eps_sources"], v["shares_sources"])
for p in P:
    if p.get("fy_actual"):
        print(p["fy_actual"])
