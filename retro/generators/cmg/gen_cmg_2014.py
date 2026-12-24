#!/usr/bin/env python3
"""Extend retro/facts/CMG.json with 2014-2017 (filings public from 2014-01-01 to 2017-12-31), asserting every earlier fact unchanged.

gen_cmg_2010.py is loaded as a module: it regenerates the 2008-2013 sheet from the filings (through gen_cmg.py), and the sheet on disk, less
everything published after 2013-12-31, must equal it. The same discipline then holds for the new filings: each figure comes from its own
labelled row, every rate is computed, every quotation is asserted word for word in its own filing and written to the verbatim checklist.
The downloads (outside the repository): those of gen_cmg.py's and gen_cmg_2010.py's docstrings, then

    python3 retro/tools/edgar.py fetch 1058090 <dir> --from 2014-02-11 --to 2018-02-28 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/cmg/gen_cmg_2014.py --filings <dir> [--out retro/facts/CMG.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cmg_2014.json

The FY2017 10-K, filed after the range, is opened for one check only: its price table of 2017 against Yahoo's highs and lows. What the batch
reads and decides is in retro/README.md, "CMG 2014-2017".
"""
import argparse
import contextlib
import glob
import importlib.util
import io
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SHEET = os.path.join(REPO, "retro", "facts", "CMG.json")
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--out", default=SHEET)
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
START, CUT = "2014-01-01", "2017-12-31"

# ── the 2008-2013 sheet, regenerated, and the sheet on disk without the later facts ──
with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
    sys.argv = ["gen_cmg_2010.py", "--filings", SP, "--out", os.path.join(tmp, "CMG.json")]
    spec = importlib.util.spec_from_file_location("gen_cmg_2010", os.path.join(HERE, "gen_cmg_2010.py"))
    P10 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P10)
G, F = P10.G, json.loads(P10.out)
with open(SHEET, encoding="utf-8") as fh:
    disk = json.load(fh)
for k in ("history_vintages", "prints", "guides", "capital_returns", "share_classes", "dividends", "splits", "events", "company_names", "quarter_words"):
    assert [x for x in disk[k] if x.get("published", x.get("effective")) < START] == F[k], (k, "an earlier fact differs")
assert {s: v for s, v in disk["sources"].items() if v["published"] < START} == F["sources"], "an earlier source differs"
assert disk["rule_t"] == F["rule_t"], "rule T differs"
row, line, quote, text, num, pct, r1, r2, COSTS, KEYS, rlm, opm = (G.row, G.line, G.quote, G.text, G.num, G.pct, G.r1, G.r2, G.COSTS, G.KEYS, G.rlm, G.opm)
G.CHECK.clear()

EX, K, Q, M = "EX-99*.rows.txt", G.K, "10-Q__*.rows.txt", "8-K__*.rows.txt"
REL = "results (8-K earnings release)"
SEL5 = "five-year selected data, {}-{}; restaurants, comparable sales, balance sheet, cash flow, business and risk text"
NEW = {
    "CG42": ("0001193125-14-028820", EX, f"Chipotle Q4 2013 {REL}", "Q4 2013 and full-year 2013 results; outlook for 2014"),
    "CG43": ("0001193125-14-035451", K, "Chipotle FY2013 10-K", SEL5.format(2009, 2013)),
    "CG44": ("0001193125-14-147184", EX, f"Chipotle Q1 2014 {REL}", "Q1 2014 results; outlook for 2014; an additional $100 million of share repurchases"),
    "CG45": ("0001193125-14-274234", EX, f"Chipotle Q2 2014 {REL}", "Q2 2014 results; outlook for 2014"),
    "CG46": ("0001193125-14-376334", EX, f"Chipotle Q3 2014 {REL}", "Q3 2014 results; outlook for 2014 and 2015"),
    "CG47": ("0001193125-15-031536", EX, f"Chipotle Q4 2014 {REL}", "Q4 2014 and full-year 2014 results; outlook for 2015; an additional $100 million of share repurchases"),
    "CG48": ("0001193125-15-033771", K, "Chipotle FY2014 10-K", SEL5.format(2010, 2014)),
    "CG49": ("0001058090-15-000010", EX, f"Chipotle Q1 2015 {REL}", "Q1 2015 results; outlook for 2015"),
    "CG50": ("0001058090-15-000028", EX, f"Chipotle Q2 2015 {REL}", "Q2 2015 results; outlook for 2015"),
    "CG51": ("0001058090-15-000028", M, "Chipotle 8-K, share repurchases, July 21, 2015", "a further $100 million of share repurchases"),
    "CG52": ("0001058090-15-000041", EX, f"Chipotle Q3 2015 {REL}", "Q3 2015 results; outlook for 2015 and 2016"),
    "CG53": ("0001058090-15-000047", M, "Chipotle 8-K, update on the E. coli incident, December 4, 2015",
             "ranges for Q4 2015; the 2016 outlook for comparable restaurant sales rescinded; a further $300 million of share repurchases"),
    "CG54": ("0001058090-16-000049", M, "Chipotle 8-K, update on Q4 2015, January 6, 2016", "preliminary figures for Q4 2015; a further $300 million of share repurchases"),
    "CG55": ("0001058090-16-000052", EX, f"Chipotle Q4 2015 {REL}", "Q4 2015 and full-year 2015 results; outlook for 2016; an additional $300 million of share repurchases"),
    "CG56": ("0001058090-16-000058", K, "Chipotle FY2015 10-K", SEL5.format(2011, 2015)),
    "CG57": ("0001058090-16-000060", M, "Chipotle 8-K, update on Q1 2016, March 15, 2016", "words on Q1 2016"),
    "CG58": ("0001058090-16-000067", EX, f"Chipotle Q1 2016 {REL}", "Q1 2016 results; outlook for 2016"),
    "CG59": ("0001058090-16-000072", M, "Chipotle 8-K, share repurchases, May 11, 2016", "a further $100 million of share repurchases"),
    "CG60": ("0001058090-16-000078", EX, f"Chipotle Q2 2016 {REL}", "Q2 2016 results; outlook for 2016"),
    "CG61": ("0001058090-16-000086", EX, f"Chipotle Q3 2016 {REL}", "Q3 2016 results; outlook for 2016; targets for 2017; an additional $100 million of share repurchases"),
    "CG62": ("0001058090-17-000002", M, "Chipotle 8-K, preliminary results for Q4 2016", "preliminary figures for Q4 2016; a further $100 million of share repurchases"),
    "CG63": ("0001058090-17-000007", EX, f"Chipotle Q4 2016 {REL}", "Q4 2016 and full-year 2016 results; targets for 2017"),
    "CG64": ("0001058090-17-000009", K, "Chipotle FY2016 10-K", SEL5.format(2012, 2016)),
    "CG65": ("0001058090-17-000019", EX, f"Chipotle Q1 2017 {REL}", "Q1 2017 results; targets for 2017"),
    "CG66": ("0001058090-17-000023", M, "Chipotle 8-K, share repurchases, May 25, 2017", "a further $100 million of share repurchases"),
    "CG67": ("0001058090-17-000025", M, "Chipotle 8-K, update on Q2 2017, June 19, 2017", "words on Q2 2017 costs and the full year"),
    "CG68": ("0001058090-17-000031", EX, f"Chipotle Q2 2017 {REL}", "Q2 2017 results; targets for 2017"),
    "CG69": ("0001058090-17-000042", EX, f"Chipotle Q3 2017 {REL}", "Q3 2017 results; outlook for 2017 and 2018"),
    "CG70": ("0001058090-17-000042", M, "Chipotle 8-K, share repurchases, October 24, 2017", "a further $100 million of share repurchases"),
}
G.SRC.update(NEW)
for s, (acc, _, title, sup) in NEW.items():
    d, words = G.when(s)
    assert START <= d <= CUT, (s, d)
    G.PUB[s] = d
    F["sources"][s] = {"published": d, "title": title, "url": f"https://www.sec.gov/Archives/edgar/data/{G.CIK}/{acc.replace('-', '')}/{acc}-index.htm",
                       "supports": sup, "filed": words}

# ── annual data: the five-year selected data of each 10-K, USD thousands; no filing recasts a year another reports ──
VK = {**P10.VK, 2013: "CG43", 2014: "CG48", 2015: "CG56", 2016: "CG64"}
NEWK = {y: s for y, s in VK.items() if y >= 2013}
SEL, AN = P10.SEL, G.AN
cell = lambda l: [c for c in l.replace("\ufeff", "").split(" | ") if c.strip()]          # the 2017 filings carry empty marks in their header rows
for fy, s in NEWK.items():
    yy = list(range(fy, fy - 5, -1))
    lines = text(s)[1]
    i = next(i for i, l in enumerate(lines) if SEL in l)
    assert any([c.strip() for c in cell(l)] == [str(y) for y in yy] for l in lines[i:i + 20]), (s, "the selected data's years")
    g = lambda lab, nth=0: dict(zip(yy, row(s, lab, SEL, nth=nth, n=5)))
    AN[s] = {"rev": g("Revenue"), "food": g(COSTS["food"] + " costs"), "labor": g("Labor costs"), "occupancy": g("Occupancy costs"),
             "other": g(COSTS["other"]), "op": g("Income from operations"), "pretax": g("Income before income taxes"), "net": g("Net income"),
             "eps": g("Diluted"), "shares": g("Diluted", 1)}
for s in NEWK.values():
    for b in AN:
        for k in set(AN[s]) & set(AN[b]):
            for y in set(AN[s][k]) & set(AN[b][k]):
                assert AN[s][k][y] == AN[b][k][y], (s, b, k, y)
REST, COMPS = dict(P10.REST), dict(P10.COMPS)
for fy, s in NEWK.items():
    rs, cs = row(s, "Number of restaurants as of the end of the period")[:3], row(s, re.compile("Comparable restaurant sales( increases)?"), n=3)
    for y, a, b in zip((fy, fy - 1, fy - 2), rs, cs):
        assert REST.setdefault(y, a) == a and COMPS.setdefault(y, b) == b, (s, y)

# ── FY2016, a small profit, on its own 10-K: the one charge it prices, ShopHouse, is $8.0 million net of tax, so the reported EPS is over half the
#    EPS without it (the AAPL FY2002 test is not met) and the profit stands; no filing publishes a figure without it ──
quote("CG64", "the recognition of a non-cash impairment charge of $14,505 ($8,014 net of tax)")
assert AN["CG64"]["net"][2016] == 22938 and 8014 < 22938 and 22938 / (22938 + 8014) > 0.5

# ── history vintages: the ten years to the vintage's own, each from the latest 10-K that reports it ──
CASHW = {2013: "We have a cash and short-term investment balance of $578.2 million", 2014: "We have a cash and short-term investment balance of $758.1 million",
         2015: "We have a cash and short-term investment balance of $663.2 million", 2016: "we had a cash and short-term investment balance of $417.7 million"}
DEEMED = "The deemed landlord financing liability was ${:,} and ${:,} as of December 31, {}, and {}, respectively"
DEBT = {2013: (3386, 3529), 2014: (3233, 3386), 2015: (3060, 3233), 2016: (2854, 3060)}
CONF = "Our success also depends to a significant extent on consumer confidence, which is influenced by general economic conditions and discretionary income levels."
FOOD = {2015: "any future occurrence of food-borne illness associated with our restaurants would likely have an even more significant negative impact on our sales and our ability to regain customers",
        2016: "We may continue to be negatively impacted by food safety incidents associated with our restaurants beginning in the fourth quarter of 2015"}
WHAT = {**{y: "develops and operates fast-casual, fresh Mexican food restaurants" for y in (2013, 2014, 2015)},
        2016: "develops and operates restaurants that serve a focused menu of burritos, tacos, burrito bowls and salads, made using fresh, high-quality ingredients"}
ORDER = {**{y: "our restaurants accept orders by fax, online or through an iPhone or Android ordering application" for y in (2013, 2014)},
         2015: "our restaurants accept orders online or through an iPhone or Android ordering application",
         2016: "Our online ordering system allows guests to place orders online or through our mobile app."}
CLOUD = "we are relying increasingly on cloud computing and other technologies that result in third parties holding significant amounts of customer or employee information on our behalf"
CLIMATE = "including any changes associated with global climate change, could have a significant impact on the price or availability of some of our ingredients"


def why(fy):
    s = VK[fy]
    return (f"A restaurant company (the FY{fy} 10-K: '{quote(s, WHAT[fy])}') whose regions '{quote(s, 'aggregate into one reportable segment')}'. "
            f"'{quote(s, 'The fast-casual, quick-service and casual dining segments of the restaurant industry are highly competitive with respect to, among other things, taste, price, food quality and presentation')}'. "
            f"'{quote(s, 'Many of our competitors offer dine-in, carry-out and delivery services.')}' Its risk factors: '{quote(s, CONF)}'"
            + (f" On food safety: '{quote(s, FOOD[fy])}'" if fy in FOOD else ""))


def reads(fy):
    """Each theme live from 2012-10-30 to 2015-12-12, read on the vintage 10-K's own words (printed only once live)."""
    s, low = VK[fy], text(VK[fy])[0].lower()
    assert not re.search(r"e-commerce|ecommerce|electronic commerce|amazon|streaming|cord-cutting|fossil|coal\b", low), s
    return {"CLOUD": f"the FY{fy} 10-K names cloud computing as a service it uses ('{quote(s, CLOUD)}'), not as a rival",
            "ECOMMERCE": f"the FY{fy} 10-K names no online retailer as a rival; its online words are its own ordering ('{quote(s, ORDER[fy])}')",
            "STREAMING": f"the FY{fy} 10-K does not contain the word streaming",
            "ENERGY_TRANSITION": f"the FY{fy} 10-K names climate change as a risk to its ingredients ('{quote(s, CLIMATE)}'), and no reserves or refining"}


def vintage(fy):
    s, a, f = VK[fy], AN[VK[fy]], f"FY{fy % 100:02d}"
    yrs = range(max(2004, fy - 9), fy + 1)
    src = {y: next(k for k in [VK[x] for x in sorted(VK, reverse=True) if x <= fy] + ["CG13"] if y in AN[k]["eps"]) for y in yrs}        # the latest 10-K to report it
    lines = text(s)[1]
    bs = max(i for i, l in enumerate(lines[:900]) if l.strip() == "CONSOLIDATED BALANCE SHEET")
    cash = [next(l for l in lines[bs:bs + 40] if l.startswith(lab + " | ")) for lab in ("Cash and cash equivalents", "Investments")]
    G.CHECK.setdefault(G.path(s), []).extend(cash)
    cash = sum(num(l.split(" | ")[1]) for l in cash)
    assert f"${cash / 1000:.1f} million" in quote(s, CASHW[fy]), (s, cash)
    quote(s, DEEMED.format(*DEBT[fy], fy, fy - 1))                          # the balance sheet no longer shows it as a line of its own
    cfo = row(s, "Net cash provided by operating activities", n=3)[0]
    capex = -row(s, "Purchases of leasehold improvements, property and equipment", n=3)[0]
    st = row(s, "Revenue", "CONSOLIDATED STATEMENT OF INCOME AND COMPREHENSIVE INCOME", n=3)[:2]          # one revenue line in the statement of income
    assert st == [a["rev"][fy], a["rev"][fy - 1]], (s, st)
    t, pt, tax = {k: a[k][fy] for k in KEYS}, a["pretax"][fy], a["pretax"][fy] - a["net"][fy]
    assert "cyclical" not in text(s)[0].lower()
    quote(s, "have not declared or paid any cash dividends on our common stock")
    older = sorted({(src[y], F["sources"][src[y]]["title"].split()[-2]) for y in yrs if src[y] != s}, key=lambda x: x[1])
    has05 = 2005 in yrs
    return {
        "published": G.PUB[s], "published_note": f"FY{fy} 10-K", "fy_label": f, "sources": (["CG3"] if has05 else []) + [x[0] for x in older] + [s],
        "listing": G.LISTING, "company": "Chipotle Mexican Grill, Inc.", "exchange": "NYSE", "business_line": "fast-casual restaurants",
        "eps_normalized": {str(y): (G.EPS05 if y == 2005 else AN[src[y]]["eps"][y]) for y in yrs}, "eps_gaap": {str(y): AN[src[y]]["eps"][y] for y in yrs},
        "eps_sources": {str(y): ("CG3" if y == 2005 else src[y]) for y in yrs}, "eps_first_excluded": {},
        "revenue_usd_m": {str(y): round(AN[src[y]]["rev"][y] / 1000, 3) for y in yrs},
        "diluted_shares_m": {str(y): round(AN[src[y]]["shares"][y] / 1000, 3) for y in yrs},
        "normalization": "diluted EPS as the latest 10-K to report each year has it (years before "
                         f"FY{(fy - 4) % 100:02d} from {P10.names([x[1] for x in older])})"
                         + (", on the shares as reclassified at the 2006 listing; " + G.n05 if has05 else "")
                         + ("; the history starts with FY04, the first year after losses" if yrs[0] == 2004 else f"; the ten years to {f}"),
        "prev_fy_op_margin": r2(opm(t)), "prev_fy_op_margin_note": f"{f} income from operations over total revenue ({s})",
        "prev_fy_pretax_margin": r2(pt / t["rev"] * 100), "prev_fy_pretax_margin_note": f"{f} income before income taxes over total revenue ({s})",
        "prev_fy_growth": r1(pct(a["rev"][fy - 1], a["rev"][fy])), "prev_fy_comps": COMPS[fy], "prev_fy_restaurants": REST[fy],
        "tax_rate": round(tax / pt, 4), "tax_note": f"{f} provision over income before income taxes ({s})",
        "groups": [["Revenue", round(st[0] / 1000, 3), r1(pct(st[1], st[0]))]], "groups_basis": f"{f} revenue by line of the statement of income",
        "cash_m": round(cash / 1000, 1), "debt_m": round(DEBT[fy][0] / 1000, 1), "fcf_m": round((cfo - capex) / 1000, 1), "cash_label": "cash and short-term investments",
        "why": why(fy), "margin_signal_name": "Operating margin change", "raw": {"year": t, "pretax": pt, "tax": tax, "cfo": cfo, "capex": capex},
        "theme_reads": reads(fy),
    }


quote("CG3", G.q05)
VINT = [vintage(fy) for fy in NEWK]
F["history_vintages"] += VINT


# ── prints ──
HEAD = r"For (the full year (of )?)?{}, management (expects|is targeting|targets|expects the following|is targeting the following):|For (the full year (of )?)?{}, management (expects|is targeting) the following:"


def outlook(sid, y):
    """Every outlook bullet under the year's header line, word for word."""
    lines = [l.replace("\ufeff", "").strip() for l in text(sid)[1]]
    i = next(i for i, l in enumerate(lines) if re.fullmatch(HEAD.format(y, y), l))
    items = []
    for l in lines[i + 1:]:
        if not l and not items:
            continue
        if not re.match(r"[•·] \| ", l):
            break
        items.append(quote(sid, l[4:].strip()))
    assert 2 <= len(items) <= 5, (sid, y, items)
    return items


OPQ = re.compile(r"Income (\(loss\) )?from operations")
CMP = re.compile(r"Comparable restaurant sales increases?( \(decrease\))?")
DRV = re.compile(r"Comparable restaurant sales growth was [^.]*\.|Comparable restaurant sales (?:declined|increased|improved) (?:primarily )?(?:due|as)[^.]*\.")


def prt(sid, q, y, note="", driver=None):
    cur, pri = {}, {}
    for k, lab in {"rev": "Revenue", **COSTS, "op": OPQ}.items():
        cells = line(sid, lab).split(" | ")
        cur[k], pri[k] = num(cells[1]), num(cells[3])
    e, sh = row(sid, "Diluted", n=2), row(sid, "Diluted", nth=1, n=2)
    rest, comps = row(sid, "Number of restaurants at end of period", n=5), row(sid, CMP, n=5)
    m, m0 = rlm(cur), rlm(pri)
    st = quote(sid, re.search(r"Restaurant level operating margin was \d+\.\d% in the (?:\w+ )?quarter(?: of \d{4})?, an? (?:improvement|increase|decrease) (?:of \d+ basis points|from \d+\.\d%)", text(sid)[0]).group(0))
    lev = [float(x) for x in re.findall(r"(\d+\.\d)%", st)]
    assert abs(m - lev[0]) < 0.0501, (sid, m, st)                            # the release's own margin and change, on rounded tenths
    if len(lev) == 2:
        assert abs(m0 - lev[1]) < 0.0501 and ("decrease" in st) == (m < m0), (sid, m0, st)
    else:
        assert abs((m - m0) * 100 - int(re.search(r"of (\d+) basis", st).group(1)) * (-1 if "a decrease" in st else 1)) < 10.01, (sid, m, m0, st)
    years = [y] if q < 3 else [y + 1] if q == 4 else [y, y + 1]
    return {"quarter": f"Q{q} {y}", "q": q, "fy": y, "published": G.PUB[sid], "source": sid, "release_time": G.when(sid)[1],
            "raw": {"cur": cur, "prior": pri, "restaurants": rest[0], "restaurants0": rest[4]},
            "revenue_m": round(cur["rev"] / 1000, 3), "revenue_pct": r1(pct(pri["rev"], cur["rev"])), "comps_pct": comps[0], "comps_prior": comps[4],
            "rl_margin": r2(m), "rl_margin_bp": r1((m - m0) * 100), "op_margin": r2(opm(cur)), "op_margin_bp": r1((opm(cur) - opm(pri)) * 100),
            "restaurants": rest[0], "restaurants_pct": r1(pct(rest[4], rest[0])),
            "avg_sales_k": row(sid, "Average restaurant sales", n=5)[0], "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": round(sh[0] / 1000, 3),
            "food_pct": r1(cur["food"] / cur["rev"] * 100), "food_pct_prior": r1(pri["food"] / pri["rev"] * 100),
            "labor_pct": r1(cur["labor"] / cur["rev"] * 100), "labor_pct_prior": r1(pri["labor"] / pri["rev"] * 100),
            "driver": quote(sid, driver or DRV.search(text(sid)[0]).group(0)), "outlook": {str(n): outlook(sid, n) for n in years}, "note": note,
            "next_print": f"Q{q % 4 + 1} {y + (q == 4)} results"}


left = P10.left
P = [
    prt("CG42", 4, 2013), prt("CG44", 1, 2014), prt("CG45", 2, 2014), prt("CG46", 3, 2014), prt("CG47", 4, 2014), prt("CG49", 1, 2015), prt("CG50", 2, 2015),
    prt("CG52", 3, 2015),
    prt("CG55", 4, 2015, left("CG55", "non-recurring costs related to the food-borne illness incidents"),
        "The decrease in comparable restaurant sales was due to publicity during the quarter surrounding food-borne illness incidents associated with a number of Chipotle restaurants."),
    prt("CG58", 1, 2016), prt("CG60", 2, 2016),
    prt("CG61", 3, 2016, left("CG61", "Diluted earnings per share was $0.27, a decrease from $4.59, including $0.29 related to the ShopHouse impairment charge and $0.23 due to the deferral of revenue from Chiptopia")),
    prt("CG63", 4, 2016),
    prt("CG65", 1, 2017, left("CG65", "Comparable restaurant sales increased 17.8%, which included a benefit of 0.6% due to previously deferred revenue related to Chiptopia recognized during the quarter.")),
    prt("CG68", 2, 2017),
    prt("CG69", 3, 2017, left("CG69", "Diluted earnings per share was $0.69, net of a $0.64 impact from estimated charges recorded related to the data security incident and approximately $0.13 of impacts from Hurricanes Harvey and Irma"),
        "The increase in revenue was driven by new restaurant openings and to a lesser extent from an increase in comparable restaurant sales, including a 1.1% benefit from comparing against 2016 revenue, which was lower because of the revenue deferral for outstanding rewards under our limited-time Chiptopia Summer Rewards program."),
]
by = {p["quarter"]: p for p in F["prints"] + P}
for p in P:                        # each year-ago column equals that quarter's own release
    o = by[f"Q{p['q']} {p['fy'] - 1}"]
    assert o["raw"]["cur"] == p["raw"]["prior"] and o["eps_q"] == p["eps_q_prior"] and o["restaurants"] == p["raw"]["restaurants0"] and o["comps_pct"] == p["comps_prior"], p["quarter"]
for y, s in NEWK.items():          # the four quarters sum to the 10-K's year
    for k in KEYS:
        assert sum(by[f"Q{q} {y}"]["raw"]["cur"][k] for q in (1, 2, 3, 4)) == AN[s][k][y], (y, k)

for sid, y in (("CG42", 2013), ("CG47", 2014), ("CG55", 2015), ("CG63", 2016)):        # a Q4 release's full year: the second statement, equal to the 10-K that follows
    t = {k: num(line(sid, lab, nth=1).split(" | ")[1]) for k, lab in {"rev": "Revenue", **COSTS, "op": "Income from operations"}.items()}
    pt, net = (num(line(sid, lab, nth=1).split(" | ")[1]) for lab in ("Income before income taxes", "Net income"))
    eps, sh = row(sid, "Diluted", nth=2, n=2), row(sid, "Diluted", nth=3, n=2)
    a, f = AN[VK[y]], f"FY{y % 100:02d}"
    assert all(t[k] == a[k][y] for k in KEYS) and (pt, net, eps[0], sh[0]) == (a["pretax"][y], a["net"][y], a["eps"][y], a["shares"][y])
    quote(sid, f"Comparable restaurant sales {'increased' if COMPS[y] > 0 else 'decreased'} {abs(COMPS[y])}%")
    p = by[f"Q4 {y}"]
    assert p["restaurants"] == REST[y]
    p["fy_actual"] = {
        "fy": y, "fy_label": f, "eps_normalized": eps[0], "revenue_usd_m": round(t["rev"] / 1000, 3), "diluted_shares_m": round(sh[0] / 1000, 3),
        "normalization_note": f"{f} ${eps[0]:.2f} as reported ({sid})", "op_margin": r2(opm(t)), "op_margin_note": f"{f} income from operations over total revenue ({sid})",
        "pretax_margin": r2(pt / t["rev"] * 100), "pretax_margin_note": f"{f} income before income taxes over total revenue ({sid})",
        "growth": r1(pct(a["rev"][y - 1], t["rev"])), "comps": COMPS[y], "restaurants": p["restaurants"], "tax_rate": round((pt - net) / pt, 4),
        "tax_note": f"{f} provision over income before income taxes"}
F["prints"] += P

# ── the one fiscal-year EPS guide in numbers: the 2017 target of the Q3 2016 release, a point. No later filing of the range repeats, changes or withdraws it ──
g17 = "$10.00 earnings per diluted share"
assert g17 in by["Q3 2016"]["outlook"]["2017"]
F["guides"] = [{"published": G.PUB["CG61"], "source": "CG61", "fy": 2017, "eps": 10.0, "quote": quote("CG61", g17)}]
later = [p for p in glob.glob(os.path.join(SP, "*", "*", "*.rows.txt")) if re.match(r"(8-K|10-Q|10-K|EX-99)", os.path.basename(p))
         and START <= G.ROWS[os.path.basename(os.path.dirname(p))][1][:10] <= CUT and G.ROWS[os.path.basename(os.path.dirname(p))][1] > G.ROWS[NEW["CG61"][0]][1]]
assert len(later) > 20
for p in later:
    with open(p, encoding="utf-8", errors="replace") as fh:
        t = re.sub(r"\s+", " ", fh.read())
    assert "$10.00" not in t and not re.search(r"(rescind|withdraw|suspend)\w* (our|its|the) [\w\s-]{0,40}(outlook|guidance|targets?)\b", t), p

# ── words on one quarter, published before its print: shown, no field; 'outlook_words' are words on a year's outlook in the same filing ──
qs = lambda s, *t: [quote(s, x) for x in t]
F["quarter_words"] += [
    {"published": G.PUB["CG53"], "source": "CG53", "quarter": "Q4 2015", "label": "expected",
     "words": qs("CG53", "Comparable restaurant sales to be in a range of -8% to -11% (negative)", "Non-recurring expenses during the fourth quarter of 2015 in the range of $6.0 to $8.0 million",
                 "Restaurant level operating margins of 22% to 24%", "Diluted earnings per share in the range of $2.45 to $2.85"),
     "outlook_words": qs("CG53", "We are also rescinding our previously-announced 2016 outlook for comparable restaurant sales increases.")},
    {"published": G.PUB["CG54"], "source": "CG54", "quarter": "Q4 2015", "label": "updated preliminary",
     "words": qs("CG54", "Comparable restaurant sales were -14.6% (negative)", "Non-recurring expenses during the fourth quarter of 2015 in the range of $14.0 to $16.0 million",
                 "Restaurant level operating margins of approximately 20% to 21%", "Diluted earnings per share in the range of $1.70 to $1.90")},
    {"published": G.PUB["CG57"], "source": "CG57", "quarter": "Q1 2016", "label": "expected",
     "words": qs("CG57", "February comparable restaurant sales declines improved to (26.1%)", "For the first quarter 2016, we anticipate restaurant-level operating margin to be in the mid-single digits",
                 "we also expect EPS will be a loss of ($1.00) per share or worse")},
    {"published": G.PUB["CG62"], "source": "CG62", "quarter": "Q4 2016",
     "words": qs("CG62", "Sales revenue of $1.035 billion", "Comparable restaurant sales decrease of 4.8%", "Restaurant level operating margin to be approximately 13% to 14%",
                 "Diluted earnings per share in the range of approximately $0.50 to $0.58")},
    {"published": G.PUB["CG67"], "source": "CG67", "quarter": "Q2 2017", "label": "expected",
     "words": qs("CG67", "we continue to expect food costs to be approximately 34.2% of sales",
                 "we expect other operating costs as a percentage of sales for the second quarter to be at or slightly higher than reported for the first quarter"),
     "outlook_words": qs("CG67", "For the full year, we continue to expect comparable restaurant sales increases in the high single digits, 195-210 new restaurant openings, and an estimated effective tax rate of approximately 39.0%.")}]

# ── repurchase programs, each from its first filing ──
XC = "Our Board of Directors has also approved the investment of up to an additional $100 million, exclusive of commissions, to repurchase shares of our common stock."
AGG = "authorized repurchases of Chipotle common stock with a total aggregate purchase price of ${} million, exclusive of commissions"
CR = [("CG44", XC, "Q1 2014 release"), ("CG47", XC, "Q4 2014 release"), ("CG51", AGG.format(100), "8-K, July 2015"), ("CG53", AGG.format(300), "8-K, December 2015"),
      ("CG54", AGG.format(300), "8-K, January 2016"),
      ("CG55", "our Board of Directors has approved the investment of up to an additional $300 million, exclusive of commissions, to repurchase shares of our common stock.", "Q4 2015 release"),
      ("CG59", AGG.format(100), "8-K, May 2016"), ("CG61", XC, "Q3 2016 release"), ("CG62", AGG.format(100), "8-K, January 2017"), ("CG66", AGG.format(100), "8-K, May 2017"),
      ("CG70", "our Board announced the authorized repurchases of our common stock with a total aggregate purchase price of $100 million, exclusive of commissions", "8-K, October 2017")]
F["capital_returns"] += [{"published": G.PUB[s], "source": s, "text": f"'{quote(s, t)}' ({d}); no dividend"} for s, t, d in CR]

# ── the price tables of the 10-Ks against Yahoo's highs and lows, its later factor undone (2017's from the 10-K filed after the range: a check, no fact) ──
prices = []
k17 = glob.glob(os.path.join(SP, "tenk", "0001058090-18-000018", K))
assert len(k17) == 1
with open(k17[0], encoding="utf-8", errors="replace") as fh:
    l17 = fh.read().split("\n")
for y, lines in [(y, text(s)[1]) for y, s in NEWK.items() if y > 2013] + [(2017, l17)]:
    i = [i for i, l in enumerate(lines) if l.startswith("First Quarter | ")][1 if y != 2017 else -1]          # the later of the two years shown
    assert str(y) in " ".join(lines[i - 3:i]), (y, lines[i - 3:i])
    for k, (a, b) in enumerate((("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31"))):
        hi, lo = (num(c) for c in lines[i + k].split(" | ")[1:3])
        d = [G.DAYS[x] for x in G.TDAYS if f"{y}-{a}" <= x <= f"{y}-{b}"]
        prices.append((f"Q{k + 1} {y}", hi, round(max(v[0] for v in d) * G.FX, 2), lo, round(min(v[1] for v in d) * G.FX, 2)))
off = [p for p in prices if abs(p[1] - p[2]) > 0.011 or abs(p[3] - p[4]) > 0.011]
assert all(abs(h / yh - 1) < 0.0125 and abs(l / yl - 1) < 0.0125 for _, h, yh, l, yl in prices), off

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
ck = {f: sorted(set(s)) for f, s in G.CHECK.items()}
with open(os.path.join(SP, "checklist_cmg_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, ensure_ascii=False, indent=1)
if A.check:
    with open(A.out, encoding="utf-8") as fh:
        same = fh.read() == out
    print("identical to the sheet on disk" if same else "DIFFERS from the sheet on disk")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"{A.out}: {len(F['history_vintages'])} vintages, {len(F['prints'])} prints; {sum(map(len, ck.values()))} strings to check")
print("price tables:", len(prices), "quarters; not equal to the cent:", off, "; filings searched for a withdrawal of the 2017 target:", len(later))
for p in P:
    print(p["quarter"], p["published"], p["release_time"][9:26], p["revenue_pct"], p["comps_pct"], p["rl_margin"], p["rl_margin_bp"], p["restaurants_pct"], p["op_margin_bp"], p["eps_q"], p["eps_q_prior"], p["outlook"], p["driver"][:90])
for v in VINT:
    print(v["published"], v["eps_normalized"], v["sources"], v["cash_m"], v["debt_m"], v["fcf_m"], v["tax_rate"], v["prev_fy_op_margin"], v["groups"], v["prev_fy_comps"], v["normalization"], sep=" | ")
