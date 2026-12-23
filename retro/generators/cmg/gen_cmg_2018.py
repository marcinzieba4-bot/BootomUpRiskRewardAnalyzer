#!/usr/bin/env python3
"""Extend retro/facts/CMG.json with 2018-2021 (filings public from 2018-01-01 to 2021-12-31), asserting every earlier fact unchanged.

gen_cmg_2014.py is loaded as a module: it regenerates the 2008-2017 sheet from the filings (through gen_cmg_2010.py and gen_cmg.py), and the
sheet on disk, less everything published after 2017-12-31, must equal it. The same discipline then holds for the new filings: each figure
comes from its own labelled row, every rate is computed, every quotation is asserted word for word in its own filing and written to the
verbatim checklist. The downloads (outside the repository): those of the three earlier generators' docstrings, then

    python3 retro/tools/edgar.py fetch 1058090 <dir> --from 2018-03-01 --to 2022-02-28 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/cmg/gen_cmg_2018.py --filings <dir> [--out retro/facts/CMG.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cmg_2018.json

The filings after 2021-12-31 are not opened. What the batch reads and decides is in retro/README.md, "CMG 2018-2021".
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
START, CUT = "2018-01-01", "2021-12-31"

# ── the 2008-2017 sheet, regenerated, and the sheet on disk without the later facts ──
with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
    sys.argv = ["gen_cmg_2014.py", "--filings", SP, "--out", os.path.join(tmp, "CMG.json")]
    spec = importlib.util.spec_from_file_location("gen_cmg_2014", os.path.join(HERE, "gen_cmg_2014.py"))
    P14 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P14)
G, F = P14.G, json.loads(P14.out)
with open(SHEET, encoding="utf-8") as fh:
    disk = json.load(fh)
for k in ("history_vintages", "prints", "guides", "capital_returns", "share_classes", "dividends", "splits", "events", "company_names", "quarter_words"):
    assert [x for x in disk[k] if x.get("published", x.get("effective")) < START] == F[k], (k, "an earlier fact differs")
assert {s: v for s, v in disk["sources"].items() if v["published"] < START} == F["sources"], "an earlier source differs"
assert disk["rule_t"] == F["rule_t"], "rule T differs"
row, line, quote, text, num, pct, r1, r2, COSTS, KEYS, rlm, opm = (G.row, G.line, G.quote, G.text, G.num, G.pct, G.r1, G.r2, G.COSTS, G.KEYS, G.rlm, G.opm)
G.CHECK.clear()

EX, K, M = P14.EX, P14.K, P14.M
REL, SEL5 = P14.REL, P14.SEL5
ADJ = "; EPS without the company's listed one-offs"
NEW = {
    "CG71": ("0001058090-18-000009", EX, f"Chipotle Q4 2017 {REL}", "Q4 2017 and full-year 2017 results; outlook for 2018"),
    "CG72": ("0001058090-18-000018", K, "Chipotle FY2017 10-K", SEL5.format(2013, 2017)),
    "CG73": ("0001058090-18-000040", EX, f"Chipotle Q1 2018 {REL}", "Q1 2018 results; outlook for 2018; an additional $100 million of share repurchases"),
    "CG74": ("0001058090-18-000045", EX, f"Chipotle Q2 2018 {REL}", "Q2 2018 results; outlook for 2018" + ADJ),
    "CG75": ("0001058090-18-000053", EX, f"Chipotle Q3 2018 {REL}", "Q3 2018 results; outlook for 2018 and 2019" + ADJ),
    "CG76": ("0001058090-19-000005", EX, f"Chipotle Q4 2018 {REL}",
             "Q4 2018 and full-year 2018 results; outlook for 2019; an additional $100 million of share repurchases" + ADJ + ", 2018 and 2017"),
    "CG77": ("0001058090-19-000007", K, "Chipotle FY2018 10-K", SEL5.format(2014, 2018)),
    "CG78": ("0001058090-19-000012", EX, f"Chipotle Q1 2019 {REL}", "Q1 2019 results; outlook for 2019" + ADJ),
    "CG79": ("0001058090-19-000027", EX, f"Chipotle Q2 2019 {REL}", "Q2 2019 results; outlook for 2019; an additional $100 million of share repurchases" + ADJ),
    "CG80": ("0001058090-19-000035", EX, f"Chipotle Q3 2019 {REL}", "Q3 2019 results; outlook for 2019 and 2020" + ADJ),
    "CG81": ("0001058090-20-000008", EX, f"Chipotle Q4 2019 {REL}",
             "Q4 2019 and full-year 2019 results; outlook for 2020; an additional $100 million of share repurchases" + ADJ),
    "CG82": ("0001058090-20-000010", K, "Chipotle FY2019 10-K", SEL5.format(2015, 2019)),
    "CG83": ("0001058090-20-000015", EX, f"Chipotle Q1 2020 {REL}", "Q1 2020 results; the outlook for 2020 withdrawn; share repurchases suspended" + ADJ),
    "CG84": ("0001058090-20-000026", EX, f"Chipotle Q2 2020 {REL}", "Q2 2020 results; no outlook for 2020" + ADJ),
    "CG85": ("0001058090-20-000035", EX, f"Chipotle Q3 2020 {REL}", "Q3 2020 results; no outlook for 2020" + ADJ),
    "CG86": ("0001058090-21-000005", EX, f"Chipotle Q4 2020 {REL}", "Q4 2020 and full-year 2020 results; outlook for 2021" + ADJ),
    "CG87": ("0001058090-21-000010", K, "Chipotle FY2020 10-K", SEL5.format(2016, 2020)),
    "CG88": ("0001058090-21-000014", EX, f"Chipotle Q1 2021 {REL}", "Q1 2021 results; outlook for 2021; an additional $100 million of share repurchases" + ADJ),
    "CG89": ("0001058090-21-000033", EX, f"Chipotle Q2 2021 {REL}", "Q2 2021 results; outlook for 2021; an additional $200 million of share repurchases" + ADJ),
    "CG90": ("0001058090-21-000044", EX, f"Chipotle Q3 2021 {REL}", "Q3 2021 results; outlook for 2021; an additional $100 million of share repurchases" + ADJ),
}
G.SRC.update(NEW)
for s, (acc, _, title, sup) in NEW.items():
    d, words = G.when(s)
    assert START <= d <= CUT, (s, d)
    G.PUB[s] = d
    F["sources"][s] = {"published": d, "title": title, "url": f"https://www.sec.gov/Archives/edgar/data/{G.CIK}/{acc.replace('-', '')}/{acc}-index.htm",
                       "supports": sup, "filed": words}

# ── annual data: the five-year selected data of each 10-K, USD thousands; no filing recasts a year another reports ──
VK = {**P14.VK, 2017: "CG72", 2018: "CG77", 2019: "CG82", 2020: "CG87"}
NEWK = {y: s for y, s in VK.items() if y >= 2017}
SEL, AN = "ITEM 6. SELECTED FINANCIAL DATA", G.AN
REV = re.compile("(Total r|R)evenue")                  # one revenue line until the delivery service line of 2020 makes it a total
for fy, s in NEWK.items():
    yy = list(range(fy, fy - 5, -1))
    lines = text(s)[1]
    i = next(i for i, l in enumerate(lines) if SEL in l)
    assert any([c.strip() for c in P14.cell(l)] == [str(y) for y in yy] for l in lines[i:i + 20]), (s, "the selected data's years")
    g = lambda lab, nth=0: dict(zip(yy, row(s, lab, SEL, nth=nth, n=5)))
    AN[s] = {"rev": g(REV), "food": g(COSTS["food"] + " costs"), "labor": g("Labor costs"), "occupancy": g("Occupancy costs"),
             "other": g(COSTS["other"]), "op": g("Income from operations"), "pretax": g("Income before income taxes"), "net": g("Net income"),
             "eps": g("Diluted"), "shares": g("Diluted", 1)}
for s in NEWK.values():
    for b in AN:
        for k in set(AN[s]) & set(AN[b]):
            for y in set(AN[s][k]) & set(AN[b][k]):
                assert AN[s][k][y] == AN[b][k][y], (s, b, k, y)
REST, COMPS = dict(P14.REST), dict(P14.COMPS)
for fy, s in NEWK.items():
    rs = row(s, "Total restaurants at end of period", n=3)
    cs = row(s, re.compile(r"Comparable restaurant sales increases?( \(decreases?\))?"), n=3)
    for y, a, b in zip((fy, fy - 1, fy - 2), rs, cs):
        assert REST.setdefault(y, a) == a and COMPS.setdefault(y, b) == b, (s, y)

# ── EPS without the company's listed one-offs, from the reconciliation of each release ──
ADJL, GAAPL = "Adjusted diluted earnings per share", "Diluted earnings per share"
adj = {s: row(s, ADJL) for s in NEW if s not in ("CG71", "CG73") and NEW[s][1] == EX}
gaap = {s: row(s, GAAPL) for s in adj}
FYADJ = {2017: ("CG76", adj["CG76"][3]), 2018: ("CG76", adj["CG76"][2]), 2019: ("CG81", adj["CG81"][2]), 2020: ("CG86", adj["CG86"][2])}
assert adj["CG81"][3] == FYADJ[2018][1] and adj["CG86"][3] == FYADJ[2019][1]                       # the next Q4 release repeats the figure
for y, (s, e) in FYADJ.items():
    assert gaap[s][3 if y == 2017 else 2] == AN[VK[y]]["eps"][y], (y, "the reconciliation starts from the reported EPS")
for s in ("CG71", "CG73"):                              # the two releases before the first reconciliation publish no such figure
    assert not re.search(r"non-GAAP|[Aa]djusted (diluted|net)", text(s)[0]), s
for s in NEWK.values():                                 # nor does any 10-K
    assert not re.search(r"[Aa]djusted (diluted|net income)", text(s)[0]), s
# FY2017 on its own filings, until the Q4 2018 release: a $0.21 benefit and a charge of $30.0 million before tax are priced, neither near the
# size of the year's net income of $176.3 million, so the AAPL FY2002 test and its mirror are not met and the reported EPS stands
quote("CG71", "Diluted earnings per share was $6.17, including a benefit of $0.21 per share resulting from changes in U.S. tax law")
quote("CG71", "Net income for the fourth quarter of 2017 included a $6.0 million benefit ($0.21 per diluted share) for changes in U.S. tax law.")
quote("CG71", "recording a liability of $30.0 million, which represents an estimate of potential claims and assessments by payment card networks")
assert AN["CG72"]["net"][2017] == 176253 and AN["CG72"]["eps"][2017] == 6.17

# ── history vintages: the ten years to the vintage's own, each from the latest 10-K that reports it ──
CASHW = {2017: "we had a cash and short-term investment balance of $509.0 million", 2018: "we had a cash and cash equivalent and short-term investment balance of $676.8 million",
         2019: "we had a cash and short-term investment balance of $880.8 million",
         2020: "we had a cash and marketable investments balance of $1.1 billion, excluding restricted cash of $27.8 million"}
CASHL = {2020: "cash and marketable investments"}
DEBT = {2017: (2630, 2854), 2018: (2390, 2630), 2020: (1845, 2131)}          # the FY2019 10-K gives the payments due alone, no liability at the year's end
CONFW = {**{y: P14.CONF for y in (2017, 2018)},
         2019: "Restaurant dining generally is dependent upon consumer discretionary spending, which may be affected by general economic conditions that are largely beyond our control.",
         2020: "Restaurant dining generally is dependent upon consumer discretionary spending, which may be affected by general economic conditions that are beyond our control."}
SEG = {2017: "aggregate our operations into one reportable segment", 2018: "aggregate into one reportable segment",
       2019: "have aggregated our operations to one reportable segment", 2020: "have aggregated our operations to one reportable segment"}
COMPW = "The fast-casual, quick-service, and casual dining segments of the restaurant industry are highly competitive with respect to, among other things, taste, price, food quality and presentation"
DINE = {**{y: "Many of our competitors offer dine-in, carry-out, online, catering, and delivery services." for y in (2017, 2018, 2019)},
        2020: "Many of our competitors also offer dine-in, carry-out, online, catering, and delivery services."}
RISK = {2017: ("food safety", "We may continue to be negatively impacted by food safety incidents"),
        2018: ("food safety", "We may continue to be negatively impacted by food safety incidents"),
        2019: ("food safety", "food safety incidents continue to occur in the food service industry because food safety risks cannot be completely eliminated in any restaurant"),
        2020: ("the pandemic", "The novel coronavirus (COVID-19) pandemic has adversely affected and could continue to adversely affect our financial results, operations and outlook for an extended period of time.")}
MENU = "operates Chipotle Mexican Grill restaurants, which feature a relevant menu of burritos, burrito bowls (a burrito without the tortilla), tacos, and salads"
WHAT = {2017: "operates Chipotle Mexican Grill restaurants, which serve a focused menu of burritos, tacos, burrito bowls (a burrito without the tortilla) and salads, made using fresh ingredients",
        2018: MENU, 2019: MENU, 2020: "owns and " + MENU}
ORDER = {**{y: "Our digital ordering system allows guests to place orders online or through our mobile app" for y in (2017, 2018, 2019)},
         2020: "Digital sales, which includes delivery and customer pick-up, accounted for 46.2% of our total sales in 2020"}
MEALS = {**{y: "Meal kit delivery companies and other eat-at-home options also present some degree of competition for our restaurants." for y in (2017, 2018)},
         2019: "Competition from delivery aggregators and other food delivery services has also increased in recent years, particularly in urbanized areas, and is expected to continue to increase.",
         2020: "Competition from food delivery services, which offer meals from a wide variety of restaurants, also has increased in recent years, particularly during COVID-19, and is expected to continue to increase."}
CLOUD = {2017: P14.CLOUD, 2018: P14.CLOUD.replace("customer or", "guest or")}
CLIMATE = {**{y: P14.CLIMATE for y in (2017, 2018, 2019)},
           2020: "including related to global climate change, could have a significant impact on the price or availability of some of our ingredients"}


def why(fy):
    s = VK[fy]
    return (f"A restaurant company (the FY{fy} 10-K: '{quote(s, WHAT[fy])}') whose regions are reported as one segment ('{quote(s, SEG[fy])}'). "
            f"'{quote(s, COMPW)}'. '{quote(s, DINE[fy])}' Its risk factors: '{quote(s, CONFW[fy])}' On {RISK[fy][0]}: '{quote(s, RISK[fy][1])}'")


def reads(fy):
    """Each theme live from 2012-10-30 to 2020-10-21, read on the vintage 10-K's own words (printed only once live)."""
    s, low = VK[fy], text(VK[fy])[0].lower()
    assert not re.search(r"online retailer|amazon|streaming|cord-cutting|fossil|\bcoal\b|electric vehicle|electric car|cryptocurrenc|bitcoin|blockchain|digital currenc|digital asset", low), s
    assert ("e-commerce" in low) == (fy == 2019)
    cloud = (f"names cloud computing as a service it uses ('{quote(s, CLOUD[fy])}'), not as a rival" if fy in CLOUD
             else f"mentions cloud computing only in an accounting policy ('{quote(s, 'the accounting for implementation costs in cloud computing arrangements')}'), not as a rival")
    out = {"CLOUD": f"the FY{fy} 10-K " + cloud,
           "ECOMMERCE": f"the FY{fy} 10-K names no online retailer as a rival; it names companies that deliver meals ('{quote(s, MEALS[fy])}'), and its online words are its own ordering ('{quote(s, ORDER[fy])}'"
                        + (f"; '{quote(s, 'technologies that facilitate e-commerce')}'" if fy == 2019 else "") + ")",
           "STREAMING": f"the FY{fy} 10-K does not contain the word streaming",
           "ENERGY_TRANSITION": f"the FY{fy} 10-K names climate change as a risk to its ingredients ('{quote(s, CLIMATE[fy])}'), and no reserves or refining"}
    if fy >= 2018:                    # the vintage in force on 2020-01-01
        out["EV"] = f"the FY{fy} 10-K names no electric vehicle"
    if fy >= 2019:                    # the vintage in force on 2020-10-21
        out["CRYPTO"] = f"the FY{fy} 10-K names no cryptocurrency or blockchain"
    return out


def vintage(fy):
    s, a, f = VK[fy], AN[VK[fy]], f"FY{fy % 100:02d}"
    yrs = range(fy - 9, fy + 1)
    src = {y: next(k for k in [VK[x] for x in sorted(VK, reverse=True) if x <= fy] if y in AN[k]["eps"]) for y in yrs}        # the latest 10-K to report it
    e_adj = {y: v for y, v in FYADJ.items() if y in yrs and G.PUB[v[0]] <= G.PUB[s]}          # the company's figure without one-offs, once published
    lines = text(s)[1]
    bs = max(i for i, l in enumerate(lines[:900]) if re.fullmatch("CONSOLIDATED BALANCE SHEETS?", l.strip()))
    labs = ("Cash and cash equivalents", "Investments") + (("Long-term investments",) if fy == 2020 else ())
    cash = [next(l for l in lines[bs:bs + 40] if l.startswith(lab + " | ")) for lab in labs]
    G.CHECK.setdefault(G.path(s), []).extend(cash)
    cash = sum(num(l.split(" | ")[1]) for l in cash)
    assert (f"${cash / 1000:.1f} million" if fy < 2020 else f"${cash / 1e6:.1f} billion") in quote(s, CASHW[fy]), (s, cash)
    if fy in DEBT:
        quote(s, "The deemed landlord financing liability was ${:,} and ${:,} as of December 31, ".format(*DEBT[fy]))
        debt = {"debt_m": round(DEBT[fy][0] / 1000, 1)}
    else:
        due = row(s, "Deemed landlord financing(1)", n=5)
        assert due[0] == sum(due[1:])
        debt = {"debt_m": round(due[0] / 1000, 1), "debt_text": f"deemed landlord financing payments due ${due[0] / 1000:.1f}M"}
    cfo = row(s, "Net cash provided by operating activities", n=3)[0]
    capex = -row(s, "Purchases of leasehold improvements, property and equipment", n=3)[0]
    inc = "CONSOLIDATED STATEMENT OF INCOME" if fy < 2019 else "CONSOLIDATED STATEMENTS OF INCOME"
    st = row(s, REV, inc, n=3)[:2]
    assert st == [a["rev"][fy], a["rev"][fy - 1]], (s, st)
    groups = [["Revenue", *st]]
    if fy == 2020:                    # two revenue lines in the statement of income
        groups = [[lab, *row(s, lab, inc, n=3)[:2]] for lab in ("Food and beverage revenue", "Delivery service revenue")]
        assert [sum(g[i] for g in groups) for i in (1, 2)] == st
    t, pt, tax = {k: a[k][fy] for k in KEYS}, a["pretax"][fy], a["pretax"][fy] - a["net"][fy]
    assert "cyclical" not in text(s)[0].lower()
    quote(s, "have not declared or paid any cash dividends on our common stock")
    older = sorted({(src[y], F["sources"][src[y]]["title"].split()[-2]) for y in yrs if src[y] != s}, key=lambda x: x[1])
    said = "; ".join(f"FY{y % 100:02d} ${e:.2f} without the one-offs the {F['sources'][x]['title'].split(' results')[0].replace('Chipotle ', '')} release lists (reported ${AN[src[y]]['eps'][y]:.2f})"
                     for y, (x, e) in e_adj.items())
    return {
        "published": G.PUB[s], "published_note": f"FY{fy} 10-K", "fy_label": f, "sources": [x[0] for x in older] + sorted({x for x, _ in e_adj.values()}) + [s],
        "listing": G.LISTING, "company": "Chipotle Mexican Grill, Inc.", "exchange": "NYSE", "business_line": "fast-casual restaurants",
        "eps_normalized": {str(y): (e_adj[y][1] if y in e_adj else AN[src[y]]["eps"][y]) for y in yrs}, "eps_gaap": {str(y): AN[src[y]]["eps"][y] for y in yrs},
        "eps_sources": {str(y): (e_adj[y][0] if y in e_adj else src[y]) for y in yrs}, "eps_first_excluded": {},
        "revenue_usd_m": {str(y): round(AN[src[y]]["rev"][y] / 1000, 3) for y in yrs},
        "diluted_shares_m": {str(y): round(AN[src[y]]["shares"][y] / 1000, 3) for y in yrs},
        "normalization": "diluted EPS as the latest 10-K to report each year has it (years before "
                         f"FY{(fy - 4) % 100:02d} from {P14.P10.names([x[1] for x in older])})" + (f"; {said}" if said else "") + f"; the ten years to {f}",
        "prev_fy_op_margin": r2(opm(t)), "prev_fy_op_margin_note": f"{f} income from operations over total revenue ({s})",
        "prev_fy_pretax_margin": r2(pt / t["rev"] * 100), "prev_fy_pretax_margin_note": f"{f} income before income taxes over total revenue ({s})",
        "prev_fy_growth": r1(pct(a["rev"][fy - 1], a["rev"][fy])), "prev_fy_comps": COMPS[fy], "prev_fy_restaurants": REST[fy],
        "tax_rate": round(tax / pt, 4), "tax_note": f"{f} provision over income before income taxes ({s})",
        "groups": [[n, round(u / 1000, 3), r1(pct(v, u))] for n, u, v in groups], "groups_basis": f"{f} revenue by line of the statement of income",
        "cash_m": round(cash / 1000, 1), **debt, "fcf_m": round((cfo - capex) / 1000, 1), "cash_label": CASHL.get(fy, "cash and short-term investments"),
        "why": why(fy), "margin_signal_name": "Operating margin change", "raw": {"year": t, "pretax": pt, "tax": tax, "cfo": cfo, "capex": capex},
        "theme_reads": reads(fy),
    }


VINT = [vintage(fy) for fy in NEWK]
F["history_vintages"] += VINT


# ── prints ──
HEAD = r"For (the full year )?{}, management (expects|is expecting the following|is anticipating the following):"
NOGUIDE = {"CG83": "Given the level of volatility and uncertainty surrounding the future impact of COVID-19 on the broader US economy and any specific impact to our company, we are withdrawing our previous fiscal 2020 guidance related to comparable restaurant sales growth, new restaurant openings, and effective full year tax rate.",
           "CG84": "we are not providing fiscal 2020 guidance related to comparable restaurant sales growth, new restaurant openings, and effective full year tax rate.",
           "CG85": "we are not providing fiscal 2020 guidance related to comparable restaurant sales growth, new restaurant openings, and effective full year tax rate."}


def outlook(sid, y):
    """Every outlook bullet under the year's header line, word for word; in the 2020 releases the sentence that withdraws or withholds the outlook."""
    lines = [l.replace("\ufeff", "").strip() for l in text(sid)[1]]
    at = [i for i, l in enumerate(lines) if re.fullmatch(HEAD.format(y), l)]
    if sid in NOGUIDE:
        assert not at and y == 2020
        return [quote(sid, NOGUIDE[sid])]
    items = []
    for l in lines[at[0] + 1:]:
        if not l and not items:
            continue
        if not re.match(r"[•·] \| ", l):
            break
        items.append(quote(sid, l[4:].strip()))
    assert (1 if (sid, y) in (("CG75", 2019), ("CG80", 2020)) else 2) <= len(items) <= 5, (sid, y, items)
    return items


CMP = P14.CMP
S_ = r"(?:[^.]|\.\d)*"                                     # to the end of a sentence, past its decimals
LEV = re.compile(r"Restaurant level operating margin was (\d+\.\d)%[^.,]{0,40}, (?:an? )?(?:\d+ basis point )?(?:increase|improvement|decrease) from (\d+\.\d)%")


def prt(sid, q, y, driver, note=""):
    cur, pri = {}, {}
    for k, lab in {"rev": REV, **COSTS, "op": P14.OPQ}.items():
        cells = line(sid, lab).split(" | ")
        cur[k], pri[k] = num(cells[1]), num(cells[3])
    e, sh = row(sid, "Diluted", n=2), row(sid, "Diluted", nth=1, n=2)
    rest, comps = row(sid, "Number of restaurants at end of period", n=5), row(sid, CMP, n=5)
    m, m0 = rlm(cur), rlm(pri)
    st = LEV.search(text(sid)[0])                       # the release's own two margins, on rounded tenths
    quote(sid, st.group(0))
    assert abs(m - float(st.group(1))) < 0.0501 and abs(m0 - float(st.group(2))) < 0.0501, (sid, m, m0, st.group(0))
    eps = list(e)
    if sid in adj:                                         # the company's own figures without its listed one-offs, both quarters
        assert gaap[sid][:2] == e, (sid, "the reconciliation starts from the reported EPS")
        eps = adj[sid][:2]
        note = (note + " " if note else "") + (f"EPS is the company's adjusted figure, without the one-offs the release lists; as reported ${e[0]:.2f} against ${e[1]:.2f}: "
                                               f"'{quote(sid, re.search(r'Diluted earnings per share was ' + S_ + r'(?=\.)', text(sid)[0]).group(0))}'")
    years = [y] if q < 3 else [y + 1] if q == 4 else [y, y + 1] if sid in ("CG75", "CG80") else [y]
    return {"quarter": f"Q{q} {y}", "q": q, "fy": y, "published": G.PUB[sid], "source": sid, "release_time": G.when(sid)[1],
            "raw": {"cur": cur, "prior": pri, "restaurants": rest[0], "restaurants0": rest[4], "eps": e},
            "revenue_m": round(cur["rev"] / 1000, 3), "revenue_pct": r1(pct(pri["rev"], cur["rev"])), "comps_pct": comps[0], "comps_prior": comps[4],
            "rl_margin": r2(m), "rl_margin_bp": r1((m - m0) * 100), "op_margin": r2(opm(cur)), "op_margin_bp": r1((opm(cur) - opm(pri)) * 100),
            "restaurants": rest[0], "restaurants_pct": r1(pct(rest[4], rest[0])),
            "avg_sales_k": row(sid, re.compile(r"Average restaurant sales(\(1\))?"), n=5)[0], "eps_q": eps[0], "eps_q_prior": eps[1], "diluted_shares_m": round(sh[0] / 1000, 3),
            "food_pct": r1(cur["food"] / cur["rev"] * 100), "food_pct_prior": r1(pri["food"] / pri["rev"] * 100),
            "labor_pct": r1(cur["labor"] / cur["rev"] * 100), "labor_pct_prior": r1(pri["labor"] / pri["rev"] * 100),
            "driver": quote(sid, driver), "outlook": {str(n): outlook(sid, n) for n in years}, "note": note,
            "next_print": f"Q{q % 4 + 1} {y + (q == 4)} results"}


def sentence(sid, start):
    return re.search(re.escape(start) + S_ + r"\.(?=\s)", text(sid)[0]).group(0)


D = {"CG71": "Comparable restaurant sales increased as a result of", "CG73": "Comparable restaurant sales increases were attributable to",
     "CG74": "Comparable restaurant sales improved primarily as", "CG75": "Comparable restaurant sales improved primarily as", "CG76": "Comparable restaurant sales improved primarily as",
     "CG78": "Comparable restaurant sales improved primarily as", "CG79": "Comparable restaurant sales improved primarily due", "CG80": "Comparable restaurant sales improved due",
     "CG81": "Comparable restaurant sales improved primarily as", "CG83": "Comparable restaurant sales improved due",
     "CG84": "Revenue in the second quarter was", "CG85": "Revenue in the third quarter was",
     "CG86": "Comparable restaurant sales were fairly consistent", "CG88": "We believe several new menu items", "CG89": "We believe on-going strength in digital sales",
     "CG90": "We believe on-going strength in digital sales"}
ONEQ = {"CG84": "Comparable restaurant sales in July have continued to improve and are up 6.4% month to date",          # words on one quarter's comparable sales in its predecessor's release
        "CG86": "Assuming the pandemic doesn’t worsen, we expect first quarter 2021 comparable restaurant sales to be in the mid to high teens range given an easier comparison during the second half of March.",
        "CG88": "For Q2, we expect our comparable restaurant sales to be in the range of high twenties to 30% with quesadilla incidence normalizing, and lower marketing investment."}
oneq = lambda s: f"On one quarter's comparable sales, a component, no field: '{quote(s, ONEQ[s])}'."
P = [prt(sid, q, y, sentence(sid, D[sid]), note) for sid, q, y, note in (
    ("CG71", 4, 2017, P14.left("CG71", "Diluted earnings per share was $1.55, including a benefit of $0.21 per share resulting from changes in U.S. tax law, compared to $0.55 in the fourth quarter of 2016")),
    ("CG73", 1, 2018, ""), ("CG74", 2, 2018, ""), ("CG75", 3, 2018, ""), ("CG76", 4, 2018, ""), ("CG78", 1, 2019, ""), ("CG79", 2, 2019, ""), ("CG80", 3, 2019, ""),
    ("CG81", 4, 2019, ""), ("CG83", 1, 2020, ""), ("CG84", 2, 2020, oneq("CG84")), ("CG85", 3, 2020, ""), ("CG86", 4, 2020, oneq("CG86")),
    ("CG88", 1, 2021, oneq("CG88")), ("CG89", 2, 2021, ""), ("CG90", 3, 2021, ""))]
by = {p["quarter"]: p for p in F["prints"] + P}
for p in P:                        # each year-ago column equals that quarter's own release, as reported and (once the company adjusts) as adjusted
    o = by[f"Q{p['q']} {p['fy'] - 1}"]
    assert o["raw"]["cur"] == p["raw"]["prior"] and o["raw"].get("eps", [o["eps_q"]])[0] == p["raw"]["eps"][1], p["quarter"]
    assert o["restaurants"] == p["raw"]["restaurants0"] and o["comps_pct"] == p["comps_prior"], p["quarter"]
    if p["eps_q_prior"] != o["eps_q"]:                     # one quarter alone is first adjusted a year later: Q3 2017, for the data security charge
        assert (p["quarter"], o["eps_q"], p["eps_q_prior"]) == ("Q3 2018", 0.69, 1.33), p["quarter"]
for y, s in NEWK.items():          # the four quarters sum to the 10-K's year
    for k in KEYS:
        assert sum(by[f"Q{q} {y}"]["raw"]["cur"][k] for q in (1, 2, 3, 4)) == AN[s][k][y], (y, k)

for sid, y in (("CG71", 2017), ("CG76", 2018), ("CG81", 2019), ("CG86", 2020)):        # a Q4 release's full year: the second statement, equal to the 10-K that follows
    t = {k: num(line(sid, lab, nth=1).split(" | ")[1]) for k, lab in {"rev": REV, **COSTS, "op": "Income from operations"}.items()}
    pt, net = (num(line(sid, lab, nth=1).split(" | ")[1]) for lab in ("Income before income taxes", "Net income"))
    eps, sh = row(sid, "Diluted", nth=2, n=2), row(sid, "Diluted", nth=3, n=2)
    a, f = AN[VK[y]], f"FY{y % 100:02d}"
    assert all(t[k] == a[k][y] for k in KEYS) and (pt, net, eps[0], sh[0]) == (a["pretax"][y], a["net"][y], a["eps"][y], a["shares"][y])
    if y != 2018:                  # the Q4 2018 release gives the year's figure in words of its own
        quote(sid, f"Comparable restaurant sales increased {COMPS[y]}%")
    p = by[f"Q4 {y}"]
    assert p["restaurants"] == REST[y]
    e = FYADJ[y][1] if y > 2017 else eps[0]
    said = f"{f} ${e:.2f} as reported ({sid})" if y == 2017 else f"{f} ${e:.2f} without the one-offs the release lists, reported ${eps[0]:.2f} ({sid})"
    p["fy_actual"] = {
        "fy": y, "fy_label": f, "eps_normalized": e, "revenue_usd_m": round(t["rev"] / 1000, 3), "diluted_shares_m": round(sh[0] / 1000, 3),
        "normalization_note": said, "op_margin": r2(opm(t)), "op_margin_note": f"{f} income from operations over total revenue ({sid})",
        "pretax_margin": r2(pt / t["rev"] * 100), "pretax_margin_note": f"{f} income before income taxes over total revenue ({sid})",
        "growth": r1(pct(a["rev"][y - 1], t["rev"])), "comps": COMPS[y], "restaurants": p["restaurants"], "tax_rate": round((pt - net) / pt, 4),
        "tax_note": f"{f} provision over income before income taxes"}
    if y == 2018:                  # the first figure for FY2017 without its data security charge
        p["fy_actual"]["restates_eps"] = {"2017": FYADJ[2017][1]}
        p["fy_actual"]["normalization_note"] += f"; FY17 ${FYADJ[2017][1]:.2f} on the same basis, reported $6.17 ({sid})"
F["prints"] += P

# ── no fiscal-year EPS or revenue guide in numbers in any release of the range ──
for p in P:
    for ws in p["outlook"].values():
        assert not any(re.search(r"earnings per|EPS|[Rr]evenue|operating margin", w) for w in ws), p["quarter"]

# ── repurchase programs, each from its first filing; the suspension of 2020 and the restart of 2021 ──
XC = P14.XC
XM = XC.replace("common stock.", "common stock, subject to market conditions")
DUR = "During the quarter, our Board of Directors approved the investment of up to an additional $100 million, exclusive of commissions, to repurchase shares of our common stock"
CR = [("CG73", XC, "Q1 2018 release"), ("CG76", XM, "Q4 2018 release"), ("CG79", DUR, "Q2 2019 release"), ("CG81", DUR, "Q4 2019 release"),
      ("CG83", "we proactively implemented a number of actions to reduce cash outlays and expenses, including the suspension of our stock buyback program", "Q1 2020 release"),
      ("CG88", "We restarted the buyback program in late February", "Q1 2021 release"),
      ("CG89", DUR.replace("$100", "$200"), "Q2 2021 release"), ("CG90", DUR, "Q3 2021 release")]
F["capital_returns"] += [{"published": G.PUB[s], "source": s, "text": f"'{quote(s, t)}'" + (f"; '{quote(s, DUR)}'" if s == "CG88" else "") + f" ({d}); no dividend"} for s, t, d in CR]

# ── the price table of the FY2017 10-K, now public, against Yahoo's highs and lows, its later factor undone; later 10-Ks print none ──
prices, lines = [], text("CG72")[1]
i = [i for i, l in enumerate(lines) if l.startswith("First Quarter | ")]
assert len(i) == 2 and all(not any(l.startswith("First Quarter | ") for l in text(s)[1]) for s in ("CG77", "CG82", "CG87"))
for y, i in zip((2016, 2017), i):
    for k, (a, b) in enumerate((("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31"))):
        hi, lo = (num(c) for c in lines[i + k].split(" | ")[1:3])
        d = [G.DAYS[x] for x in G.TDAYS if f"{y}-{a}" <= x <= f"{y}-{b}"]
        prices.append((f"Q{k + 1} {y}", hi, round(max(v[0] for v in d) * G.FX, 2), lo, round(min(v[1] for v in d) * G.FX, 2)))
off = [p for p in prices if abs(p[1] - p[2]) > 0.011 or abs(p[3] - p[4]) > 0.011]
assert not off, off

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
ck = {f: sorted(set(s)) for f, s in G.CHECK.items()}
with open(os.path.join(SP, "checklist_cmg_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, ensure_ascii=False, indent=1)
if A.check:
    with open(A.out, encoding="utf-8") as fh:
        same = fh.read() == out
    print("identical to the sheet on disk" if same else "DIFFERS from the sheet on disk")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"{A.out}: {len(F['history_vintages'])} vintages, {len(F['prints'])} prints; {sum(map(len, ck.values()))} strings to check")
for p in P:
    print(p["quarter"], p["published"], p["release_time"][9:26], p["revenue_pct"], p["comps_pct"], p["rl_margin"], p["rl_margin_bp"], p["restaurants_pct"], p["op_margin_bp"], p["eps_q"], p["eps_q_prior"], p["outlook"], p["driver"], sep=" | ")
for v in VINT:
    print(v["published"], v["eps_normalized"], v["sources"], v["cash_m"], v["debt_m"], v["fcf_m"], v["tax_rate"], v["prev_fy_op_margin"], v["groups"], v["prev_fy_comps"], v["normalization"], sep=" | ")
for c in F["capital_returns"][-len(CR):]:
    print(c["published"], c["text"])
