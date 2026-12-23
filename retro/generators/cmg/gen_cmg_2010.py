#!/usr/bin/env python3
"""Extend retro/facts/CMG.json with 2010-2013 (filings public from 2010-01-01 to 2013-12-31), asserting every earlier fact unchanged.

gen_cmg.py is loaded as a module: it regenerates the 2008-2009 sheet from the filings, and the sheet on disk, less everything published
after 2009-12-31, must equal it. The same discipline then holds for the new filings: each figure comes from its own labelled row, every rate
is computed, every quotation is asserted word for word in its own filing and written to the verbatim checklist. The downloads (outside the
repository): those of gen_cmg.py's docstring, then

    python3 retro/tools/edgar.py fetch 1058090 <dir> --from 2010-01-01 --to 2014-02-10 --forms 8-K 8-K/A 10-K 10-Q

    python3 -I retro/generators/cmg/gen_cmg_2010.py --filings <dir> [--out retro/facts/CMG.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cmg_2010.json

The FY2013 10-K, filed after the range, is opened for one check only: its price table of 2013 against Yahoo's highs and lows. What the batch
reads and decides is in retro/README.md, "CMG 2010-2013".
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
START, CUT = "2010-01-01", "2013-12-31"

# ── the 2008-2009 sheet, regenerated, and the sheet on disk without the later facts ──
with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
    sys.argv = ["gen_cmg.py", "--filings", SP, "--out", os.path.join(tmp, "CMG.json")]
    spec = importlib.util.spec_from_file_location("gen_cmg", os.path.join(HERE, "gen_cmg.py"))
    G = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(G)
F = json.loads(G.out)
with open(SHEET, encoding="utf-8") as fh:
    disk = json.load(fh)
for k in ("history_vintages", "prints", "guides", "capital_returns", "share_classes", "dividends", "splits", "events", "company_names"):
    assert [x for x in disk[k] if x.get("published", x.get("effective")) < START] == F[k], (k, "an earlier fact differs")
assert {s: v for s, v in disk["sources"].items() if v["published"] < START} == F["sources"], "an earlier source differs"
assert disk["rule_t"] == F["rule_t"], "rule T differs"
row, line, quote, text, num, pct, r1, r2, COSTS, KEYS, rlm, opm = (G.row, G.line, G.quote, G.text, G.num, G.pct, G.r1, G.r2, G.COSTS, G.KEYS, G.rlm, G.opm)
G.CHECK.clear()

EX, K, Q = G.R99, G.K, "10-Q__*.rows.txt"
REL = "results (8-K earnings release)"
SEL5 = "five-year selected data, {}-{}; restaurants, comparable sales, balance sheet, cash flow, business and risk text"
NEW = {
    "CG19": ("0001193125-10-028723", EX, f"Chipotle Q4 2009 {REL}", "Q4 2009 and full-year 2009 results; outlook for 2010"),
    "CG20": ("0001193125-10-035029", K, "Chipotle FY2009 10-K", SEL5.format(2005, 2009)),
    "CG21": ("0001193125-10-088901", EX, f"Chipotle Q1 2010 {REL}", "Q1 2010 results; outlook for 2010"),
    "CG22": ("0001193125-10-163828", EX, f"Chipotle Q2 2010 {REL}", "Q2 2010 results; outlook for 2010"),
    "CG23": ("0001193125-10-167036", Q, "Chipotle Q2 2010 10-Q", "the additional $100 million of share repurchases announced on July 22, 2010"),
    "CG24": ("0001193125-10-233682", EX, f"Chipotle Q3 2010 {REL}", "Q3 2010 results; outlook for 2010 and 2011"),
    "CG25": ("0001193125-11-030662", EX, f"Chipotle Q4 2010 {REL}", "Q4 2010 and full-year 2010 results; outlook for 2011"),
    "CG26": ("0001193125-11-039010", K, "Chipotle FY2010 10-K", SEL5.format(2006, 2010)),
    "CG27": ("0001193125-11-103906", EX, f"Chipotle Q1 2011 {REL}", "Q1 2011 results; outlook for 2011"),
    "CG28": ("0001193125-11-191338", EX, f"Chipotle Q2 2011 {REL}", "Q2 2011 results; outlook for 2011"),
    "CG29": ("0001193125-11-276032", EX, f"Chipotle Q3 2011 {REL}", "Q3 2011 results; outlook for 2011 and 2012"),
    "CG30": ("0001193125-12-034342", EX, f"Chipotle Q4 2011 {REL}", "Q4 2011 and full-year 2011 results; outlook for 2012; an additional $100 million of share repurchases"),
    "CG31": ("0001193125-12-052969", K, "Chipotle FY2011 10-K", SEL5.format(2007, 2011)),
    "CG32": ("0001193125-12-170678", EX, f"Chipotle Q1 2012 {REL}", "Q1 2012 results; outlook for 2012"),
    "CG33": ("0001193125-12-307477", EX, f"Chipotle Q2 2012 {REL}", "Q2 2012 results; outlook for 2012"),
    "CG34": ("0001193125-12-427225", EX, f"Chipotle Q3 2012 {REL}", "Q3 2012 results; outlook for 2012 and 2013; an additional $100 million of share repurchases"),
    "CG35": ("0001193125-12-479073", EX, "Chipotle 8-K, share repurchases, November 20, 2012", "a further $100 million of share repurchases"),
    "CG36": ("0001193125-13-017524", EX, "Chipotle 8-K, preliminary results for Q4 2012", "ranges and preliminary figures for Q4 2012"),
    "CG37": ("0001193125-13-039155", EX, f"Chipotle Q4 2012 {REL}", "Q4 2012 and full-year 2012 results; outlook for 2013; an additional $100 million of share repurchases"),
    "CG38": ("0001193125-13-046377", K, "Chipotle FY2012 10-K", SEL5.format(2008, 2012)),
    "CG39": ("0001193125-13-161142", EX, f"Chipotle Q1 2013 {REL}", "Q1 2013 results; outlook for 2013"),
    "CG40": ("0001193125-13-294493", EX, f"Chipotle Q2 2013 {REL}", "Q2 2013 results; outlook for 2013"),
    "CG41": ("0001193125-13-402765", EX, f"Chipotle Q3 2013 {REL}", "Q3 2013 results; outlook for 2013 and 2014"),
}
G.SRC.update(NEW)
for s, (acc, _, title, sup) in NEW.items():
    d, words = G.when(s)
    assert START <= d <= CUT, (s, d)
    G.PUB[s] = d
    F["sources"][s] = {"published": d, "title": title, "url": f"https://www.sec.gov/Archives/edgar/data/{G.CIK}/{acc.replace('-', '')}/{acc}-index.htm",
                       "supports": sup, "filed": words}

# ── annual data: the five-year selected data of each 10-K, USD thousands; no filing recasts a year another reports ──
VK = {2009: "CG20", 2010: "CG26", 2011: "CG31", 2012: "CG38"}
SEL = "ur selected consolidated financial data shown below"
AN = G.AN
for fy, s in VK.items():
    yy = list(range(fy, fy - 5, -1))
    assert [int(x) for x in line(s, str(fy), SEL).split(" | ")] == yy
    g = lambda lab, nth=0: dict(zip(yy, row(s, lab, SEL, nth=nth, n=5)))
    AN[s] = {"rev": g(re.compile("Total revenue|Revenue")), "food": g(COSTS["food"] + " costs"), "labor": g("Labor costs"), "occupancy": g("Occupancy costs"),
             "other": g(COSTS["other"]), "op": g("Income from operations"), "pretax": g("Income before income taxes"), "net": g("Net income"),
             "eps": g("Diluted"), "shares": g("Diluted", 1)}
for s in VK.values():
    for b in AN:
        for k in set(AN[s]) & set(AN[b]):
            for y in set(AN[s][k]) & set(AN[b][k]):
                assert AN[s][k][y] == AN[b][k][y], (s, b, k, y)
RESTY = re.compile(r"Number of (company operated )?restaurants as of the end of the (year|period)")
REST, COMPS = {y: x[0] for y, x in G.REST.items()}, {y: x[0] for y, x in G.COMPS.items()}
for fy, s in VK.items():
    for y, a, b in zip((fy, fy - 1, fy - 2), row(s, RESTY)[:3], row(s, re.compile("Comparable restaurant sales increases?"), n=3)):
        assert REST.setdefault(y, a) == a and COMPS.setdefault(y, b) == b, (s, y)

# ── history vintages: each year from the latest 10-K that reports it ──
CASH = {2009: ("Cash and cash equivalents", "Available-for-sale securities"), 2010: ("Cash and cash equivalents", "Investments"),
        2011: ("Cash and cash equivalents", "Investments"), 2012: ("Cash and cash equivalents", "Investments")}
CASHW = {2009: "we had cash and securities of $269.6 million", 2010: "We have a cash and short-term investment balance of $349.6 million",
         2011: "We have a cash and short-term investment balance of $456.2 million", 2012: "We have a cash and short-term investment balance of $472.9 million"}
RISK = {2009: "Negative consumer sentiment in the wake of the economic downturn was widely reported in 2009 and according to some forecasts will continue during 2010.",
        2010: "Negative consumer sentiment in the wake of the economic downturn has been widely reported over the past two years and according to some forecasts will continue during 2011.",
        2011: "Negative consumer sentiment in the wake of the economic downturn has been widely reported over the past three years and according to some forecasts will continue during 2012.",
        2012: "Negative consumer sentiment has been reported to be impacting the economy to various degrees since the economic crisis of 2008 and 2009, and according to some forecasts will continue to do so during 2013."}
SEGW = {2009: "all report into a single segment", 2010: "all report into a single segment", 2011: "aggregate into one reportable segment", 2012: "aggregate into one reportable segment"}


def why(fy):
    s = VK[fy]
    return (f"A restaurant company (the FY{fy} 10-K: '{quote(s, 'develops and operates fast-casual, fresh Mexican food restaurants')}') whose regions '{quote(s, SEGW[fy])}'. "
            f"'{quote(s, 'The fast-casual, quick-service and casual dining segments of the restaurant industry are highly competitive with respect to, among other things, taste, price, food quality and presentation')}'. "
            f"'{quote(s, 'We compete with national and regional fast-casual, quick-service and casual dining restaurants.')}' Its risk factors: '{quote(s, RISK[fy])}'")


names = lambda x: f"the {x[0]} 10-K" if len(x) == 1 else f"the {', '.join(x[:-1])} and {x[-1]} 10-Ks"


def vintage(fy):
    s, a, f = VK[fy], AN[VK[fy]], f"FY{fy % 100:02d}"
    yrs = range(2004, fy + 1)
    src = {y: next(k for k in [VK[x] for x in sorted(VK, reverse=True) if x <= fy] + ["CG13"] if y in AN[k]["eps"]) for y in yrs}        # the latest 10-K to report it
    lines = text(s)[1]
    bs = max(i for i, l in enumerate(lines[:700]) if l.strip() == "CONSOLIDATED BALANCE SHEET")
    get = lambda lab: next(l for l in lines[bs:bs + 40] if l.startswith(lab + " | "))
    cash = [get(lab) for lab in CASH[fy]]
    debt = [get(lab) for lab in ("Current portion of deemed landlord financing", "Deemed landlord financing")]
    G.CHECK.setdefault(G.path(s), []).extend(cash + debt)
    cash, debt = (sum(num(l.split(" | ")[1]) for l in x) for x in (cash, debt))
    assert f"{cash / 1000:.1f}" in quote(s, CASHW[fy]), (s, cash)
    cfo = row(s, "Net cash provided by operating activities", n=3)[0]
    capex = -row(s, re.compile("Purchases of leasehold improvements, property and equipment(, net)?"), n=3)[0]
    name = "Restaurant sales" if fy == 2009 else "Revenue"
    st = row(s, name, "CONSOLIDATED STATEMENT OF INCOME", n=3)[:2]          # one revenue line in the statement of income
    assert st == [a["rev"][fy], a["rev"][fy - 1]], (s, st)
    t, pt, tax = {k: a[k][fy] for k in KEYS}, a["pretax"][fy], a["pretax"][fy] - a["net"][fy]
    assert "cyclical" not in text(s)[0].lower()
    quote(s, "have not declared or paid any cash dividends on our common stock")
    older = sorted({(src[y], F["sources"][src[y]]["title"].split()[-2]) for y in yrs if src[y] != s}, key=lambda x: x[1])
    v = {
        "published": G.PUB[s], "published_note": f"FY{fy} 10-K", "fy_label": f, "sources": ["CG3"] + [x[0] for x in older] + [s],
        "listing": G.LISTING, "company": "Chipotle Mexican Grill, Inc.", "exchange": "NYSE", "business_line": "fast-casual restaurants",
        "eps_normalized": {str(y): (G.EPS05 if y == 2005 else AN[src[y]]["eps"][y]) for y in yrs}, "eps_gaap": {str(y): AN[src[y]]["eps"][y] for y in yrs},
        "eps_sources": {str(y): ("CG3" if y == 2005 else src[y]) for y in yrs}, "eps_first_excluded": {},
        "revenue_usd_m": {str(y): round(AN[src[y]]["rev"][y] / 1000, 3) for y in yrs},
        "diluted_shares_m": {str(y): round(AN[src[y]]["shares"][y] / 1000, 3) for y in yrs},
        "normalization": "diluted EPS as the latest 10-K to report each year has it (years before "
                         f"FY{(fy - 4) % 100:02d} from {names([x[1] for x in older])}), on the shares as reclassified at the 2006 listing; "
                         + G.n05 + "; the history starts with FY04, the first year after losses",
        "prev_fy_op_margin": r2(opm(t)), "prev_fy_op_margin_note": f"{f} income from operations over total revenue ({s})",
        "prev_fy_pretax_margin": r2(pt / t["rev"] * 100), "prev_fy_pretax_margin_note": f"{f} income before income taxes over total revenue ({s})",
        "prev_fy_growth": r1(pct(a["rev"][fy - 1], a["rev"][fy])), "prev_fy_comps": COMPS[fy], "prev_fy_restaurants": REST[fy],
        "tax_rate": round(tax / pt, 4), "tax_note": f"{f} provision over income before income taxes ({s})",
        "groups": [[name, round(st[0] / 1000, 3), r1(pct(st[1], st[0]))]], "groups_basis": f"{f} revenue by line of the statement of income",
        "cash_m": round(cash / 1000, 1), "debt_m": round(debt / 1000, 1), "fcf_m": round((cfo - capex) / 1000, 1),
        "why": why(fy), "margin_signal_name": "Operating margin change", "raw": {"year": t, "pretax": pt, "tax": tax, "cfo": cfo, "capex": capex},
    }
    if fy > 2009:
        v["cash_label"] = "cash and short-term investments"
    if fy >= 2011:           # CLOUD, live from 2012-10-30, read on each 10-K in force from then
        assert "cloud" not in text(s)[0].lower()
        v["theme_reads"] = {"CLOUD": f"the FY{fy} 10-K does not contain the word cloud"}
    return v


quote("CG3", G.q05)
VINT = [vintage(fy) for fy in VK]
F["history_vintages"] += VINT


# ── prints ──
def outlook(sid, header):
    """Every outlook bullet under a header line, word for word."""
    lines = text(sid)[1]
    i = next(i for i, l in enumerate(lines) if l.strip() == header)
    items = []
    for l in lines[i + 1:]:
        if not l.startswith("• | "):
            break
        items.append(quote(sid, l[4:].strip()))
    assert len(items) in (3, 4), (sid, header, items)
    return items


EXP = "For {}, management expects the following:"


def prt(sid, q, y, note="", header=EXP):
    cur, pri = {}, {}
    for k, lab in {"rev": "Revenue", **COSTS, "op": "Income from operations"}.items():
        cells = line(sid, lab).split(" | ")
        cur[k], pri[k] = num(cells[1]), num(cells[3])
    e, sh = row(sid, "Diluted", n=2), row(sid, "Diluted", nth=1, n=2)
    rest, comps = row(sid, "Number of restaurants at end of period", n=5), row(sid, "Comparable restaurant sales increases", n=5)
    m, m0 = rlm(cur), rlm(pri)
    st = quote(sid, re.search(r"Restaurant level (operating )?margins? (was|were) \d+\.\d% in the quarter, an? (in|de)crease of \d+ basis points", text(sid)[0]).group(0))
    s1, bp = float(re.search(r"(\d+\.\d)%", st).group(1)), int(re.search(r"of (\d+) basis", st).group(1)) * (-1 if "a decrease" in st else 1)
    assert abs(m - s1) < 0.0501 and abs((m - m0) * 100 - bp) < 10.01, (sid, m, m0, s1, bp)            # the release's own margin and change, on rounded tenths
    years = [y] if q < 3 else [y + 1] if q == 4 else [y, y + 1]
    drv = re.search(r"Comparable restaurant sales growth was [^.]*\.", text(sid)[0]).group(0)
    return {"quarter": f"Q{q} {y}", "q": q, "fy": y, "published": G.PUB[sid], "source": sid, "release_time": G.when(sid)[1],
            "raw": {"cur": cur, "prior": pri, "restaurants": rest[0], "restaurants0": rest[4]},
            "revenue_m": round(cur["rev"] / 1000, 3), "revenue_pct": r1(pct(pri["rev"], cur["rev"])), "comps_pct": comps[0], "comps_prior": comps[4],
            "rl_margin": r2(m), "rl_margin_bp": r1((m - m0) * 100), "op_margin": r2(opm(cur)), "op_margin_bp": r1((opm(cur) - opm(pri)) * 100),
            "restaurants": rest[0], "restaurants_pct": r1(pct(rest[4], rest[0])),
            "avg_sales_k": row(sid, "Average restaurant sales", n=5)[0], "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": round(sh[0] / 1000, 3),
            "food_pct": r1(cur["food"] / cur["rev"] * 100), "food_pct_prior": r1(pri["food"] / pri["rev"] * 100),
            "labor_pct": r1(cur["labor"] / cur["rev"] * 100), "labor_pct_prior": r1(pri["labor"] / pri["rev"] * 100),
            "driver": quote(sid, drv), "outlook": {str(n): outlook(sid, header.format(n)) for n in years}, "note": note,
            "next_print": f"Q{q % 4 + 1} {y + (q == 4)} results"}


FULL = "For the full year {}, management expects the following:"
left = lambda s, *t: "left in, no figure without it is published: " + " ".join(f"'{quote(s, x)}'" for x in t)
P = [
    prt("CG19", 4, 2009), prt("CG21", 1, 2010), prt("CG22", 2, 2010), prt("CG24", 3, 2010), prt("CG25", 4, 2010),
    prt("CG27", 1, 2011, header=FULL),
    prt("CG28", 2, 2011, left("CG28", "The loss resulted in a pre-tax charge of $2.4 million, or a diluted EPS impact of 5 cents.")),
    prt("CG29", 3, 2011), prt("CG30", 4, 2011),
    prt("CG32", 1, 2012, left("CG32", "This includes a one-time catch-up adjustment of $5.6 million related to performance shares issued in 2010."), header=FULL),
    prt("CG33", 2, 2012), prt("CG34", 3, 2012), prt("CG37", 4, 2012),
    prt("CG39", 1, 2013, left("CG39", "Income taxes in the first quarter benefited by about $3.3 million related to 2012 tax credits, which represents an earnings per share benefit of $.10 per share.")),
    prt("CG40", 2, 2013, left("CG40", "Income taxes were negatively impacted by non-recurring tax adjustments that reduced earnings by $0.03 per share.")),
    prt("CG41", 3, 2013),
]
by = {p["quarter"]: p for p in F["prints"] + P}
for p in P:                        # each year-ago column equals that quarter's own release
    o = by[f"Q{p['q']} {p['fy'] - 1}"]
    assert o["raw"]["cur"] == p["raw"]["prior"] and o["eps_q"] == p["eps_q_prior"] and o["restaurants"] == p["raw"]["restaurants0"] and o["comps_pct"] == p["comps_prior"], p["quarter"]
for y, s in VK.items():            # the four quarters sum to the 10-K's year
    for k in KEYS:
        assert sum(by[f"Q{q} {y}"]["raw"]["cur"][k] for q in (1, 2, 3, 4)) == AN[s][k][y], (y, k)

for sid, y in (("CG19", 2009), ("CG25", 2010), ("CG30", 2011), ("CG37", 2012)):        # a Q4 release's full year: the second statement, equal to the 10-K that follows
    t = {k: num(line(sid, lab, nth=1).split(" | ")[1]) for k, lab in {"rev": "Revenue", **COSTS, "op": "Income from operations"}.items()}
    pt, net = (num(line(sid, lab, nth=1).split(" | ")[1]) for lab in ("Income before income taxes", "Net income"))
    eps, sh = row(sid, "Diluted", nth=2, n=2), row(sid, "Diluted", nth=3, n=2)
    a, f = AN[VK[y]], f"FY{y % 100:02d}"
    assert all(t[k] == a[k][y] for k in KEYS) and (pt, net, eps[0], sh[0]) == (a["pretax"][y], a["net"][y], a["eps"][y], a["shares"][y])
    assert f"Comparable restaurant sales increased {COMPS[y]}%" in quote(sid, f"Comparable restaurant sales increased {COMPS[y]}%")
    p = by[f"Q4 {y}"]
    assert p["restaurants"] == REST[y]
    p["fy_actual"] = {
        "fy": y, "fy_label": f, "eps_normalized": eps[0], "revenue_usd_m": round(t["rev"] / 1000, 3), "diluted_shares_m": round(sh[0] / 1000, 3),
        "normalization_note": f"{f} ${eps[0]:.2f} as reported ({sid})", "op_margin": r2(opm(t)), "op_margin_note": f"{f} income from operations over total revenue ({sid})",
        "pretax_margin": r2(pt / t["rev"] * 100), "pretax_margin_note": f"{f} income before income taxes over total revenue ({sid})",
        "growth": r1(pct(a["rev"][y - 1], t["rev"])), "comps": COMPS[y], "restaurants": p["restaurants"], "tax_rate": round((pt - net) / pt, 4),
        "tax_note": f"{f} provision over income before income taxes"}
F["prints"] += P

# ── words on one quarter, published before its print: shown, no field (a quarter's EPS range is no fiscal-year guide) ──
F["quarter_words"] = [{"published": G.PUB["CG36"], "source": "CG36", "quarter": "Q4 2012", "words": [quote("CG36", x) for x in (
    "Diluted earnings per share expected to be in the range of $1.92 to $1.97", "Revenue expected to increase 17.2% to $699.2 million",
    "Comparable restaurant sales expected to increase 3.8%", "Restaurant level operating margin expected to be about 24.6%, a decrease of 150 basis points compared to the fourth quarter of 2011")]}]

# ── repurchase programs, each from its first filing ──
CR = [("CG23", "On July 22, 2010, the Company announced that their Board of Directors has authorized the expenditure of up to an additional $100 million to repurchase shares of common stock.", "Q2 2010 10-Q"),
      ("CG30", "Our Board of Directors has approved the expenditure of up to an additional $100 million to repurchase shares of our common stock exclusive of commissions.", "Q4 2011 release"),
      ("CG34", "Our Board of Directors has also approved the investment of up to an additional $100 million to repurchase shares of our common stock exclusive of commissions.", "Q3 2012 release"),
      ("CG35", "it has added an additional $100 million to the existing $100 million repurchase plan previously announced on October 18, 2012", "8-K, November 2012"),
      ("CG37", "Our Board of Directors has also approved the investment of up to an additional $100 million, exclusive of commissions, to repurchase shares of our common stock.", "Q4 2012 release")]
F["capital_returns"] += [{"published": G.PUB[s], "source": s, "text": f"'{quote(s, t)}' ({d}); no dividend"} for s, t, d in CR]

# ── the price tables of the 10-Ks against Yahoo's highs and lows, its later factor undone (2013's from the 10-K filed after the range: a check, no fact) ──
prices = []
k13 = glob.glob(os.path.join(SP, "tenk", "0001193125-14-035451", K))
assert len(k13) == 1
with open(k13[0], encoding="utf-8", errors="replace") as fh:
    l13 = fh.read().split("\n")
# 2011 is read from the FY2012 10-K: the FY2011 10-K prints Q3 2011's low as 286.60, which the FY2012 10-K corrects to 271.53
for y, lines in [(y, text("CG38" if y == 2011 else s)[1]) for y, s in VK.items()] + [(2013, l13)]:
    i = next(i for i, l in enumerate(lines) if l.startswith("First Quarter | ") and lines[i - 1].strip() == str(y))
    for k, (a, b) in enumerate((("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31"))):
        hi, lo = (num(c) for c in lines[i + k].split(" | ")[1:3])
        d = [G.DAYS[x] for x in G.TDAYS if f"{y}-{a}" <= x <= f"{y}-{b}"]
        prices.append((f"Q{k + 1} {y}", hi, round(max(v[0] for v in d) * G.FX, 2), lo, round(min(v[1] for v in d) * G.FX, 2)))
off = [p for p in prices if abs(p[1] - p[2]) > 0.011 or abs(p[3] - p[4]) > 0.011]
assert all(abs(h / yh - 1) < 0.0125 and abs(l / yl - 1) < 0.0125 for _, h, yh, l, yl in prices), off

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
ck = {f: sorted(set(s)) for f, s in G.CHECK.items()}
with open(os.path.join(SP, "checklist_cmg_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, ensure_ascii=False, indent=1)
if A.check:
    with open(A.out, encoding="utf-8") as fh:
        same = fh.read() == out
    print("identical to the sheet on disk" if same else "DIFFERS from the sheet on disk")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"{A.out}: {len(F['history_vintages'])} vintages, {len(F['prints'])} prints; {sum(map(len, ck.values()))} strings to check")
print("price tables:", len(prices), "quarters; not equal to the cent:", off)
for p in P:
    print(p["quarter"], p["published"], p["release_time"][9:26], p["revenue_pct"], p["comps_pct"], p["rl_margin"], p["rl_margin_bp"], p["restaurants_pct"], p["op_margin_bp"], p["eps_q"], p["eps_q_prior"], p["outlook"])
for v in VINT:
    print(v["published"], v["eps_normalized"], v["sources"], v["eps_sources"], v["cash_m"], v["debt_m"], v["fcf_m"], v["tax_rate"], v["prev_fy_op_margin"], v["groups"], v["normalization"], sep=" | ")
