#!/usr/bin/env python3
"""Extend retro/facts/COST.json with 2010-2013 (filings public from 2010-01-01 to 2013-12-31), asserting every earlier fact unchanged.

gen_cost.py is loaded as a module: it regenerates the 2008-2009 sheet from the filings, and the sheet on disk, less everything published
after 2009-12-31, must equal it. The same discipline then holds for the new filings: each figure comes from its own labelled row, every rate
is computed, every quotation is asserted word for word in its own filing and written to the verbatim checklist. The downloads (outside the repository):
those of gen_cost.py's docstring, then

    python3 retro/tools/edgar.py fetch 909832 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/cost/gen_cost_2010.py --filings <dir> [--out retro/facts/COST.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cost_2010.json

What the batch reads and decides is in retro/README.md, "COST 2010-2013".
"""
import argparse
import importlib.util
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
START, CUT = "2010-01-01", "2013-12-31"

# ── the 2008-2009 sheet, regenerated, and the sheet on disk without the later facts ──
with tempfile.TemporaryDirectory() as tmp:
    sys.argv = ["gen_cost.py", "--filings", SP, "--out", os.path.join(tmp, "COST.json")]
    spec = importlib.util.spec_from_file_location("gen_cost", os.path.join(HERE, "gen_cost.py"))
    G = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(G)
F = json.loads(G.out)
disk = json.load(open(SHEET, encoding="utf-8"))
DATED = ("history_vintages", "prints", "guides", "dividends", "splits", "events")
for k in DATED:
    assert [x for x in disk[k] if x.get("published", x.get("effective")) < START] == F[k], (k, "an earlier fact differs")
assert {s: v for s, v in disk["sources"].items() if v["published"] < START} == F["sources"], "an earlier source differs"
assert disk["rule_t"] == F["rule_t"], "rule T differs"
row, quote, text, pct, r1, r2, finish = G.row, G.quote, G.text, G.pct, G.r1, G.r2, G.finish
G.CHECK.clear()

EX, K = "EX-99.1__*.rows.txt", "10-K__*.rows.txt"
REL, DIV = "results (8-K earnings release)", "the quarterly dividend raised to "
NEW = {
    "CO23": ("0001193125-10-046335", EX, f"Costco Q2 FY2010 {REL}", "Q2 FY10 results"),
    "CO24": ("0001193125-10-090492", EX, "Costco 8-K, dividend of April 22, 2010", DIV + "$.205"),
    "CO25": ("0001193125-10-129873", EX, f"Costco Q3 FY2010 {REL}", "Q3 FY10 results"),
    "CO26": ("0001193125-10-224291", EX, f"Costco Q4 FY2010 {REL}", "Q4 FY10 and fiscal 2010 results"),
    "CO27": ("0001193125-10-230379", K, "Costco FY2010 10-K", "five-year selected data, fiscal 2006-2010; segments, balance sheet, cash flow, business and risk text"),
    "CO28": ("0001193125-10-276053", EX, f"Costco Q1 FY2011 {REL}", "Q1 FY11 results"),
    "CO29": ("0001193125-11-052810", EX, f"Costco Q2 FY2011 {REL}", "Q2 FY11 results"),
    "CO30": ("0001193125-11-110027", EX, "Costco 8-K, dividend and repurchase program of April 26, 2011", DIV + "$.24"),
    "CO31": ("0001193125-11-149656", EX, f"Costco Q3 FY2011 {REL}", "Q3 FY11 results"),
    "CO32": ("0001193125-11-264174", EX, f"Costco Q4 FY2011 {REL}", "Q4 FY11 and fiscal 2011 results; the membership fee increase of November 1, 2011"),
    "CO33": ("0001193125-11-271844", K, "Costco FY2011 10-K", "five-year selected data, fiscal 2007-2011; segments, balance sheet, cash flow, business and risk text"),
    "CO34": ("0001193125-11-334442", EX, f"Costco Q1 FY2012 {REL}", "Q1 FY12 results"),
    "CO35": ("0001193125-12-086968", EX, f"Costco Q2 FY2012 {REL}", "Q2 FY12 results"),
    "CO36": ("0001193125-12-224350", EX, "Costco 8-K, dividend of May 9, 2012", DIV + "$.275"),
    "CO37": ("0001193125-12-245906", EX, f"Costco Q3 FY2012 {REL}", "Q3 FY12 results"),
    "CO38": ("0001193125-12-419099", EX, f"Costco Q4 FY2012 {REL}", "Q4 FY12 and fiscal 2012 results"),
    "CO39": ("0001193125-12-428890", K, "Costco FY2012 10-K", "five-year selected data, fiscal 2008-2012; segments, balance sheet, cash flow, business and risk text"),
    "CO40": ("0001193125-12-484218", EX, "Costco 8-K, special dividend of November 28, 2012", "the special cash dividend of $7.00 per share"),
    "CO41": ("0001193125-12-499202", EX, f"Costco Q1 FY2013 {REL}", "Q1 FY13 results"),
    "CO42": ("0001193125-13-102101", EX, f"Costco Q2 FY2013 {REL}", "Q2 FY13 results"),
    "CO43": ("0001193125-13-191908", EX, "Costco 8-K, dividend of April 30, 2013", DIV + "$.31"),
    "CO44": ("0001193125-13-240296", EX, f"Costco Q3 FY2013 {REL}", "Q3 FY13 results"),
    "CO45": ("0001193125-13-394608", EX, f"Costco Q4 FY2013 {REL}", "Q4 FY13 and fiscal 2013 results"),
    "CO46": ("0001445305-13-002422", K, "Costco FY2013 10-K", "five-year selected data, fiscal 2009-2013; segments, balance sheet, cash flow, business and risk text"),
    "CO47": ("0001193125-13-469024", EX, f"Costco Q1 FY2014 {REL}", "Q1 FY14 results"),
}
G.SRC.update(NEW)
for s, (acc, _, title, sup) in NEW.items():
    d, words = G.when(s)
    assert START <= d <= CUT, (s, d)
    G.PUB[s] = d
    F["sources"][s] = {"published": d, "title": title, "url": f"https://www.sec.gov/Archives/edgar/data/{G.CIK}/{acc.replace('-', '')}/{acc}-index.htm",
                       "supports": sup, "filed": words}
assert [G.PUB[s] for s in NEW] == sorted(G.PUB[s] for s in NEW), "source ids run in date order"
G.FYE.update({n: G.fye(n) for n in range(2010, 2014)})

# ── history vintages ──
VK = {2010: "CO27", 2011: "CO33", 2012: "CO39", 2013: "CO46"}
SEL, SEG = "SELECTED FINANCIAL DATA", "OtherInternationalOperations | Total"
for fy, s in VK.items():
    yy = list(range(fy, fy - 5, -1))
    G.AN[s] = G.annual(s, yy, SEL, 1000)
    G.EPS[s] = dict(zip(yy, row(s, "Net income per diluted common share attributable to Costco", SEL, n=5)))
    assert G.stmt(s, "Diluted") == [G.EPS[s][y] for y in yy[:3]], s
    assert [v * 1000 for v in G.stmt(s, "Net sales")] == [G.AN[s]["ns"][y] for y in yy[:3]], s
    G.SHARES[s] = dict(zip(yy[:3], G.stmt(s, "Diluted", nth=1)))
TENK = {2007: "CO8", 2008: "CO15", 2009: "CO20", **VK}
OLD = {2001: "CO2", 2002: "CO3", 2003: "CO8", 2004: "CO15"}          # the latest 10-K that reports the year, when no later one does


def src_for(y, fy):
    """the latest 10-K, no later than fiscal fy's, whose five-year table reports year y"""
    return OLD[y] if y in OLD else TENK[min(fy, y + 4)]


def share_src(y, fy):
    """the latest 10-K, no later than fiscal fy's, whose statement of income reports year y's diluted shares"""
    return "CO2" if y <= 2004 else TENK[min(fy, y + 2)]


def tenk_comps(s):
    lines = text(s)[1]
    i = next(i for i, l in enumerate(lines) if SEL in l)
    l = next(l for l in lines[i:] if l.startswith("Total | "))
    G.CHECK.setdefault(G.path(s), []).append(l)
    return G.num(l.split(" | ")[1].rstrip("%"))


n05 = f"FY05 $2.04, without its non-recurring items ('{G.q05}', CO3; $2.18 reported)"
n07 = f"FY07 $2.63, without its unusual items ('{G.q07c}', CO20; $2.37 reported)"


def vintage(fy, reported_words, why, cash):
    s, yrs, u = VK[fy], list(range(fy - 9, fy + 1)), 1000
    company = {2005: (2.04, "CO3"), 2007: (2.63, "CO20")}
    es, ss = {y: src_for(y, fy) for y in yrs}, {y: share_src(y, fy) for y in yrs}
    rep = {y: G.EPS[es[y]][y] for y in yrs}
    a = {k: G.AN[s][k] for k in ("ns", "mf", "cogs", "op")}
    base = {k: v[fy] for k, v in a.items()}
    seg, seg0 = (row(s, "Total revenue", SEG, nth=i, n=4) for i in (0, 1))
    tot = G.stmt(s, "Total revenue")
    assert (seg[3], seg0[3]) == (tot[0], tot[1]) and sum(seg[:3]) == seg[3] and sum(seg0[:3]) == seg0[3], fy
    pt, tax = G.stmt(s, "INCOME BEFORE INCOME TAXES")[0] * u, G.stmt(s, "Provision for income taxes")[0] * u
    cfo = row(s, "Net cash provided by operating activities", n=3)[0] * u
    cap = next(l for l in text(s)[1] if l.startswith("Additions to property and equipment"))
    G.CHECK.setdefault(G.path(s), []).append(cap)
    capex = -G.num(cap.split(" | ")[1]) * u
    c1, c2 = (row(s, lab, n=2)[0] * u for lab in ("Cash and cash equivalents", "Short-term investments"))
    debt = row(s, "Long-term debt, excluding current portion", SEL, n=5)[0] * u
    end = row(s, "End of Year" if fy == 2010 else "End of year", SEL, n=5)
    f2 = f"FY{fy % 100:02d}"
    v = {
        "published": G.PUB[s], "published_note": f"FY{fy} 10-K", "fiscal_year": "ends on the Sunday nearest August 31", "fy_label": f2,
        "sources": sorted({s, *es.values(), *ss.values(), "CO3", "CO20"}, key=lambda x: int(x[2:])),
        "company": "Costco Wholesale Corporation", "exchange": "Nasdaq", "business_line": "membership warehouses",
        "eps_normalized": {str(y): company[y][0] if y in company else rep[y] for y in yrs},
        "eps_sources": {str(y): company[y][1] if y in company else es[y] for y in yrs},
        "eps_gaap": {str(y): rep[y] for y in yrs},
        "revenue_usd_b": {str(y): round(G.AN[es[y]]["ns"][y] / 1e6, 6) for y in yrs},
        "diluted_shares_m": {str(y): round(G.SHARES[ss[y]][y] / 1000, 3) for y in yrs}, "shares_sources": {str(y): ss[y] for y in yrs},
        "normalization": f"diluted EPS, each year from the latest 10-K that reports it; {n05}; {n07}; {reported_words}",
        "fiscal_year_ends": {str(y): G.FYE[y] for y in (fy, fy - 1)},
        "prev_fy_op_margin": r2(base["op"] / base["ns"] * 100), "prev_fy_op_margin_note": f"{f2} operating income over net sales ({s})",
        "prev_fy_pretax_margin": r2(pt / base["ns"] * 100), "prev_fy_pretax_margin_note": f"{f2} income before income taxes over net sales ({s})",
        "prev_fy_sales_growth": r1(pct(a["ns"][fy - 1], base["ns"])), "prev_fy_comps": tenk_comps(s), "prev_fy_warehouses": end[0],
        **({} if fy == 2010 else {"warehouses_basis": "the Mexico warehouses included"}),      # unset: the builder's 'Mexico excluded'
        "tax_rate": round(tax / pt, 4), "tax_note": f"{f2} provision over income before income taxes ({s})",
        "groups": [[n, round(x * u / 1e6, 3), r1(pct(x0, x))] for n, x, x0 in zip(G.GN.values(), seg[:3], seg0[:3])],
        "groups_basis": f"{f2} total revenue by segment (net sales and membership fees)",
        "cash_b": round((c1 + c2) / 1e6, 3), "debt_b": round(debt / 1e6, 3), "fcf_b": round((cfo - capex) / 1e6, 3),
        "fcf_note": "operating cash flow less additions to property and equipment",
        "why": why, "cash_return_text": cash, "margin_signal_name": "Operating margin change",
        "raw": {"year": base, "pretax": pt, "pretax_as_used": pt, "tax": tax, "cfo": cfo, "capex": capex, "warehouses": end},
    }
    return v


def why(s, concept, wide, names, risk):
    y = NEW[s][2].split()[-2] + " 10-K"
    b = quote(s, "Our industry is highly competitive, based on factors such as price, merchandise quality and selection, warehouse location and member service")
    return (f"A membership warehouse operator (the {y}: '{quote(s, concept)}'). '{b}'; next to other membership warehouse operators "
            f"'{quote(s, wide)}'. '{quote(s, names)}' Its risk factors: '{quote(s, risk)}'")


def concept(s):
    m = re.search(r"We operate membership warehouses based on the concept that .*? rapid inventory turnover", text(s)[0])
    return m.group(0)


def risk(s):
    return re.search(r"Higher (?:interest rates, )?energy costs, inflation, levels of unemployment.*?demand for our products and services", text(s)[0]).group(0)


W10 = ("we compete with a wide range of national and regional retailers and wholesalers, including supermarkets, supercenters, general merchandise "
       "chains, specialty chains, and gasoline stations, as well as electronic commerce businesses")
W11 = ("we compete with a wide range of global, national and regional wholesalers and retailers, including supermarkets, supercenter stores, "
       "department and specialty stores, gasoline stations, and internet-based retailers")
N10 = "Competitors such as Wal-Mart, Target, Kohl’s and Amazon are among our significant general merchandise retail competitors."
N11 = "Competitors such as Wal-Mart, Target, Kohl’s and Amazon.com are among our significant general merchandise retail competitors."
B13 = ("we repurchased 357,000 and 7,272,000 shares of common stock, at an average price of $96.41 and $84.75, totaling approximately $34 and $617, respectively")
B12 = ("we repurchased 7,272,000 and 8,939,000 shares of common stock, at an average price of $84.75 and $71.74, totaling approximately $617 and $641, respectively")
VINT = [
    vintage(2010, "FY08 to FY10 as reported", why("CO27", concept("CO27"), W10, N10, risk("CO27")),
            f"'{quote('CO27', 'We repurchased 9,943,000 shares of our common stock, at an average cost of $57.14 per share, totaling approximately $568')}' million (FY2010 10-K)"),
    vintage(2011, "FY08 to FY11 as reported", why("CO33", concept("CO33"), W11, N11, risk("CO33")),
            f"'{quote('CO33', 'We repurchased 8,939,000 shares of our common stock, at an average cost of $71.74 per share, totaling approximately $641')}' million (FY2011 10-K)"),
    vintage(2012, "FY08 to FY12 as reported (FY12 has 53 weeks)", why("CO39", concept("CO39"), W11, N11, risk("CO39")),
            f"in fiscal 2012 and 2011 '{quote('CO39', B12)}' ($ millions, FY2012 10-K)"),
    vintage(2013, "FY08 to FY13 as reported (FY12 has 53 weeks; FY13 includes a tax benefit of '" +
            quote("CO46", "$0.14 per diluted share, in connection with the special cash dividend paid to the Company's 401(k) Plan participants") +
            "', with no EPS published without it)", why("CO46", concept("CO46"), W11, N11, risk("CO46")),
            f"in fiscal 2013 and 2012 '{quote('CO46', B13)}' ($ millions, FY2013 10-K)"),
]
for n, s in ((2012, "CO39"), (2013, "CO46")):          # CLOUD, live from 2012-10-30, read on each 10-K in force from then
    v = next(v for v in VINT if v["published"] == G.PUB[s])
    if n == 2012:
        assert "cloud" not in text(s)[0].lower()
        v["theme_reads"] = {"CLOUD": "the FY2012 10-K does not contain the word cloud"}
    else:
        assert text(s)[0].lower().count("cloud") == 1
        v["theme_reads"] = {"CLOUD": "the FY2013 10-K names the cloud once, as a service it buys ('" + quote(
            s, "entrust that information to third party business associates, including cloud service providers who perform these activities for us") + "')"}
F["history_vintages"] += VINT
for s in ("CO27", "CO39", "CO46"):
    quote(s, "Our fiscal year ends on the Sunday closest to August 31.")
quote("CO39", "53 weeks endedSeptember 2,2012 | 52 weeks endedAugust 28,2011 | 52 weeks endedAugust 29,2010")
quote("CO27", "52 weeks endedAugust 29,2010")
quote("CO46", "September 1, 2013 | September 2, 2012 | August 28, 2011")
quote("CO27", "Excludes warehouses operated in Mexico through a 50% owned joint venture.")

# ── prints ──
Z = {"ns": 0, "mf": 0, "cogs": 0, "op": 0}
LINES = (("ns", "Net sales"), ("mf", "Membership fees"), ("cogs", "Merchandise costs"), ("op", "Operating income"))
NO_IT = "excluding gasoline price and foreign exchange effects, total company "


def prt(sid, q, fy, note, ex=NO_IT, weeks=None, wh=None):
    n = 2 if q == 1 else 4
    raw = {}
    for k, lab in LINES:
        v = row(sid, lab, n=n)
        raw[k], raw[k + "0"] = v[0] * 1000, v[1] * 1000
    e, sh = row(sid, "Diluted", n=n), row(sid, "Diluted", nth=1, n=n)
    raw.update(eps=e[0], eps0=e[1], shares=sh[0])
    tot = "Total Company" if q in (1, 4) else "Total"
    k = 1 if q == 1 else 2
    comps = [row(sid, lab, n=k)[0] for lab in (tot, "U.S.", "International")]
    exv = row(sid, tot, nth=1, n=k)[0]
    m = re.search(r"Costco currently operates (\d+) warehouses", text(sid)[0]) if wh is None else re.search(wh, text(sid)[0])
    quote(sid, m.group(0))
    p = re.search(r"The Company plans to open .*?\.(?=\s|$)", text(sid)[0])
    nx = f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d} results"
    return finish(sid, q, fy, weeks or ("16 weeks" if q == 4 else "12 weeks"), raw, Z, Z, comps, f"{ex}{exv:+d}%", int(m.group(1)),
                  quote(sid, p.group(0)) if p else None, nx, [raw["eps"], raw["eps0"], "as reported"], note, "", (), "")


def fy_actual(sid, fy, words):
    c = lambda lab, nth=0: row(sid, lab, nth=nth, n=4)[2]
    y = {k: c(lab) * 1000 for k, lab in LINES}
    pt, tax = c("INCOME BEFORE INCOME TAXES"), c("Provision for income taxes")
    s, f2 = VK[fy], f"FY{fy % 100:02d}"
    assert all(y[k] == G.AN[s][k][fy] for k in y) and c("Diluted") == G.EPS[s][fy], "the release's year equals the 10-K's"
    return {"fy": fy, "fy_label": f2, "eps_normalized": c("Diluted"), "revenue_usd_b": round(y["ns"] / 1e6, 6),
            "diluted_shares_m": round(c("Diluted", 1) / 1000, 3), "normalization_note": f"{f2} ${c('Diluted'):.2f} as reported ({sid}{words})",
            "op_margin": r2(y["op"] / y["ns"] * 100), "op_margin_note": f"{f2} operating income over net sales ({sid})",
            "pretax_margin": r2(pt * 1000 / y["ns"] * 100), "pretax_margin_note": f"{f2} income before income taxes over net sales ({sid})",
            "sales_growth": r1(pct(row(sid, "Net sales", n=4)[3] * 1000, y["ns"])), "comps": row(sid, "Total Company", n=2)[1], "warehouses": None,
            "tax_rate": round(tax / pt, 4), "tax_note": f"{f2} provision over income before income taxes"}


q_ = lambda s, *t: " ".join(f"'{quote(s, x)}'" for x in t)
P = [
    prt("CO23", 2, 2010, q_("CO23", "The Company recorded a $22 million pre-tax charge ($0.03 per diluted share) related to a change in employee benefits in the second quarter of fiscal 2010") + " (left in)"),
    prt("CO25", 3, 2010, q_("CO25", "Third quarter results this year were positively affected by a partial reversal in the amount of $14 million (pre-tax) of a charge related to a Canadian tax liability, previously taken in the second quarter of fiscal 2007.",
                            "Third quarter results last year were negatively impacted by a pretax charge of $34 million (pre-tax and mostly non-cash) related to a litigation settlement concerning our membership renewal policy.") + " (both left in)"),
    prt("CO26", 4, 2010, ""),
    prt("CO28", 1, 2011, "net sales include the Mexico joint venture, consolidated from this quarter and not in the year-ago quarter: " +
        q_("CO28", "without those sales the increase would have been eight percent")),
    prt("CO29", 2, 2011, "net sales include the Mexico joint venture, not in the year-ago quarter: " +
        q_("CO29", "Mexico sales accounted for approximately three percentage points of the increase for both the quarter and the year-to-date sales.")),
    prt("CO31", 3, 2011, "net sales include the Mexico joint venture, not in the year-ago quarter: " +
        q_("CO31", "Mexico sales accounted for approximately three percentage points of the increase for the quarter and the year-to-date sales.") + "; " +
        q_("CO31", "The quarter this year included a $49 million pre-tax LIFO charge ($.07 per diluted share).") + " (left in)"),
    prt("CO32", 4, 2011, "net sales include the Mexico joint venture, not in the year-ago quarter: " +
        q_("CO32", "otherwise the increase would have been 14 percent") + "; " +
        q_("CO32", "The fourth quarter this year included a $32 million pretax LIFO charge ($.04 per diluted share)") + " (left in); announced with the release: " +
        q_("CO32", "effective November 1, 2011, it will increase annual membership fees by $5 for U.S. Goldstar (individual), Business, Business add-on and Canada Business members")),
    prt("CO34", 1, 2012, q_("CO34", "First quarter results were negatively impacted by a $24 million charge relating to the settlement of an income tax audit of the Company’s 50% owned Mexico joint venture.",
                            "The impact on net income attributable to Costco was $12 million, or $.03 per diluted share.",
                            "Also negatively impacting this year’s results was a $17 million charge, or $.04 per diluted share, for contributions to the Yes on 1183 Coalition") + " (both left in)"),
    prt("CO35", 2, 2012, ""),
    prt("CO37", 3, 2012, q_("CO37", "The quarter this year included a $6.5 million pre-tax LIFO charge ($.01 per diluted share) compared to a $49 million pre-tax LIFO charge ($.07 per diluted share) last year.") + " (left in)"),
    prt("CO38", 4, 2012, "the quarter has 17 weeks against 16 the year before, as published; " +
        q_("CO38", "The fourth quarter this year included an $11.5 million pretax LIFO charge ($.02 per diluted share) compared to a $32 million pretax LIFO charge ($.04 per diluted share) in the fourth quarter of fiscal 2011.") + " (left in)",
        weeks="17 weeks (against 16)", wh=r"on September 2 with (\d+) warehouses in operation"),
    prt("CO41", 1, 2013, q_("CO41", "Last year’s net income was negatively impacted by a $12 million charge (or $.03 per diluted share) related to settlement of an income tax audit of the Company’s Mexico operation, and a $17 million charge (or $.04 per diluted share) related to contributions to an initiative reforming alcoholic beverage laws in Washington State.") + " (left in)"),
    prt("CO42", 2, 2013, q_("CO42", "Net income was positively impacted by a $62 million ($0.14 per diluted share) tax benefit in connection with the portion of the special cash dividend paid by the Company in December 2012 to the Company 401(k) plan participants.") + " (left in)"),
    prt("CO44", 3, 2013, ""),
    prt("CO45", 4, 2013, "the quarter has 16 weeks against 17 the year before, as published", ex="excluding foreign exchange effects, total company ", weeks="16 weeks (against 17)"),
    prt("CO47", 1, 2014, ""),
]
by = {p["quarter"]: p for p in F["prints"] + P}
for a, w in ((2010, ""), (2011, "; '" + quote("CO32", "for all of fiscal 2011 the LIFO charge was $87 million pretax ($.12 per diluted share)") + "', the company's own inventory method, left in"),
             (2012, ", 53 weeks"),
             (2013, "; '" + quote("CO45", "Net income for fiscal 2013 was positively impacted by a second quarter $62 million ($.14 per diluted share) tax benefit") + "', left in: no EPS is published without it")):
    p = by[f"Q4 FY{a % 100}"]
    p["fy_actual"] = fy_actual(p["source"], a, w)
for p in P:            # each year-ago column equals the quarter's own release (the releases round to $1 million from Q1 FY10 and
                       # move a line so that columns add up: Q2 FY09's operating income is $399.2 million in its own release, $398 million from the FY2009 10-K on)
    old = by[f"Q{p['q']} FY{(p['fy'] - 1) % 100:02d}"]["raw"]
    for k in ("ns", "mf", "cogs", "op", "eps"):
        assert abs(p["raw"][k + "0"] - old[k]) < (1300 if k != "eps" else 0.001), (p["quarter"], k, p["raw"][k + "0"], old[k])
F["prints"] += P

# ── dividends: each rate from its first filing; the special dividend is no rate (the SPGI 2012 rule) ──
F["dividends"] += [
    {"published": G.PUB["CO24"], "source": "CO24", "quarterly": 0.205, "annual": 0.82, "quote": quote("CO24", "approved a quarterly increase from $.18 to $.205 per share, or $.82 per share on an annualized basis")},
    {"published": G.PUB["CO30"], "source": "CO30", "quarterly": 0.24, "annual": 0.96, "quote": quote("CO30", re.search(r"approved a quarterly increase from \$\.205 to \$\.24 per share[^.]*\$\.96 per share on an annualized basis", text("CO30")[0]).group(0))},
    {"published": G.PUB["CO36"], "source": "CO36", "quarterly": 0.275, "annual": 1.1, "quote": quote("CO36", "approved an increase from $.24 to $.275 per share, or from $.96 to $1.10 per share on an annualized basis")},
    {"published": G.PUB["CO43"], "source": "CO43", "quarterly": 0.31, "annual": 1.24, "quote": quote("CO43", "approved an increase from $.275 to $.31 per share, or from $1.10 to $1.24 per share on an annualized basis")}]
F["special_dividends"] = [{"published": G.PUB["CO40"], "source": "CO40", "amount": 7.0, "quote": quote(
    "CO40", "declared a special cash dividend on Costco common stock of $7.00 per share, payable December 18, 2012, to shareholders of record as of the close of business on December 10, 2012")}]

# the 10-Ks' quarterly closing highs and lows against Yahoo's closes: the share basis, and closes left unadjusted for the special dividend (ex 2012-12-06)
for s, start, a, b in (("CO27", None, "2010-05-10", "2010-08-29"), ("CO46", None, "2012-11-26", "2013-02-17"), ("CO46", None, "2013-05-13", "2013-09-01")):
    hi, lo = row(s, "Second Quarter" if b == "2013-02-17" else "Fourth Quarter", start)[:2]
    c = [G.CLOSE[x] for x in G.TDAYS if a <= x <= b]
    assert abs(max(c) - hi) < 0.011 and abs(min(c) - lo) < 0.011, (s, b, max(c), hi, min(c), lo)
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
ck = {f: sorted(set(s)) for f, s in G.CHECK.items()}
with open(os.path.join(SP, "checklist_cost_2010.json"), "w", encoding="utf-8") as fh:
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
          p["comps_ex"][-4:], p["eps_q"], p["eps_q_prior"], p["warehouses"], p["warehouse_plan"] and p["warehouse_plan"][:60])
for v in VINT:
    print(v["published"], v["eps_normalized"], v["prev_fy_comps"], v["prev_fy_warehouses"], v["cash_b"], v["debt_b"], v["fcf_b"], v["groups"], v["sources"], v["eps_sources"], v["shares_sources"])
