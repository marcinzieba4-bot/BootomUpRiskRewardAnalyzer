#!/usr/bin/env python3
"""Extend retro/facts/CMG.json with 2022-2026 (filings public from 2022-01-01 to 2026-12-18), asserting every earlier fact unchanged.

gen_cmg_2018.py is loaded as a module: it regenerates the 2008-2021 sheet from the filings (through the three generators before it), and the
sheet on disk, less everything published after 2021-12-31, must equal it. The same discipline then holds for the new filings: each figure
comes from its own labelled row, every rate is computed, every quotation is asserted word for word in its own filing and written to the
verbatim checklist. The downloads (outside the repository): those of the four earlier generators' docstrings, then

    python3 retro/tools/edgar.py fetch 1058090 <dir> --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/cmg/gen_cmg_2022.py --filings <dir> [--out retro/facts/CMG.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cmg_2022.json

What the batch reads and decides is in retro/README.md, "CMG 2022-2026".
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
START, CUT = "2022-01-01", "2026-12-18"

# ── the 2008-2021 sheet, regenerated, and the sheet on disk without the later facts ──
with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
    sys.argv = ["gen_cmg_2018.py", "--filings", SP, "--out", os.path.join(tmp, "CMG.json")]
    spec = importlib.util.spec_from_file_location("gen_cmg_2018", os.path.join(HERE, "gen_cmg_2018.py"))
    P18 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P18)
G, P14, F = P18.G, P18.P14, json.loads(P18.out)
with open(SHEET, encoding="utf-8") as fh:
    disk = json.load(fh)
for k in ("history_vintages", "prints", "guides", "capital_returns", "share_classes", "dividends", "splits", "events", "company_names", "quarter_words"):
    assert [x for x in disk[k] if x.get("published", x.get("effective")) < START] == F[k], (k, "an earlier fact differs")
assert {s: v for s, v in disk["sources"].items() if v["published"] < START} == F["sources"], "an earlier source differs"
assert disk["rule_t"] == F["rule_t"], "rule T differs"
line, quote, text, pct, r1, r2, COSTS, KEYS, rlm, opm = (G.line, G.quote, G.text, G.pct, G.r1, G.r2, G.COSTS, G.KEYS, G.rlm, G.opm)
G.CHECK.clear()


def row(sid, label, start=None, nth=0, n=None):
    """gen_cmg.py's row, for tables that split a negative percentage into two cells: '(2.5 | %)'."""
    out = [G.num(c) for c in (x.strip() for x in line(sid, label, start, nth).split(" | ")[1:]) if c and c not in (")%", ")", "%)")]
    assert n is None or len(out) == n, (sid, label, out)
    return out


EX, K, M, REL, ADJ = P18.EX, P18.K, P18.M, P18.REL, P18.ADJ
ST3 = "statements of income, {}-{}; restaurants, comparable sales, balance sheet, cash flow, business and risk text"
AUTH = "; an additional {} of share repurchases"
NEW = {
    "CG91": ("0001058090-22-000005", EX, f"Chipotle Q4 2021 {REL}", "Q4 2021 and full-year 2021 results; outlook for 2022" + AUTH.format("$200 million") + ADJ),
    "CG92": ("0001058090-22-000011", K, "Chipotle FY2021 10-K", ST3.format(2019, 2021)),
    "CG93": ("0001058090-22-000023", EX, f"Chipotle Q1 2022 {REL}", "Q1 2022 results; outlook for 2022" + AUTH.format("$300 million") + ADJ),
    "CG94": ("0001058090-22-000033", EX, f"Chipotle Q2 2022 {REL}", "Q2 2022 results; outlook for 2022" + AUTH.format("$300 million") + ADJ),
    "CG95": ("0001058090-22-000041", EX, f"Chipotle Q3 2022 {REL}", "Q3 2022 results; outlook for 2022 and 2023" + AUTH.format("$200 million") + ADJ),
    "CG96": ("0001058090-23-000005", EX, f"Chipotle Q4 2022 {REL}", "Q4 2022 and full-year 2022 results; outlook for 2023" + AUTH.format("$200 million") + ADJ),
    "CG97": ("0001058090-23-000010", K, "Chipotle FY2022 10-K", ST3.format(2020, 2022)),
    "CG98": ("0001058090-23-000015", EX, f"Chipotle Q1 2023 {REL}", "Q1 2023 results; outlook for 2023" + ADJ),
    "CG99": ("0001058090-23-000026", EX, f"Chipotle Q2 2023 {REL}", "Q2 2023 results; outlook for 2023" + AUTH.format("$100 million") + ADJ),
    "CG100": ("0001058090-23-000039", EX, f"Chipotle Q3 2023 {REL}", "Q3 2023 results; outlook for 2023 and 2024" + AUTH.format("$300 million") + ADJ),
    "CG101": ("0001058090-24-000006", EX, f"Chipotle Q4 2023 {REL}", "Q4 2023 and full-year 2023 results; outlook for 2024" + AUTH.format("$200 million") + ADJ),
    "CG102": ("0001562762-24-000023", K, "Chipotle FY2023 10-K", ST3.format(2021, 2023)),
    "CG103": ("0001193125-24-071595", M, "Chipotle 8-K, 50-for-one stock split approved by the Board, March 19, 2024",
              "the 50-for-one split, subject to shareholder approval; trading on the new basis expected from June 26, 2024"),
    "CG104": ("0001058090-24-000012", EX, f"Chipotle Q1 2024 {REL}", "Q1 2024 results; outlook for 2024" + ADJ),
    "CG105": ("0001058090-24-000024", M, "Chipotle 8-K, annual meeting of June 6, 2024", "shareholders approve the charter amendment for the 50-for-one split"),
    "CG106": ("0001058090-24-000030", EX, f"Chipotle Q2 2024 {REL}", "Q2 2024 results, on the new share basis; outlook for 2024" + AUTH.format("$400 million") + ADJ),
    "CG107": ("0001058090-24-000048", EX, f"Chipotle Q3 2024 {REL}", "Q3 2024 results; outlook for 2024 and 2025" + AUTH.format("$900 million") + ADJ),
    "CG108": ("0001058090-25-000008", EX, f"Chipotle Q4 2024 {REL}",
              "Q4 2024 and full-year 2024 results, with 2023 on the new share basis; outlook for 2025" + AUTH.format("$300 million") + ADJ),
    "CG109": ("0001058090-25-000014", K, "Chipotle FY2024 10-K", ST3.format(2022, 2024)),
    "CG110": ("0001058090-25-000028", EX, f"Chipotle Q1 2025 {REL}", "Q1 2025 results; outlook for 2025" + AUTH.format("$400 million") + ADJ),
    "CG111": ("0001058090-25-000055", EX, f"Chipotle Q2 2025 {REL}", "Q2 2025 results; outlook for 2025" + AUTH.format("$400 million") + ADJ),
    "CG112": ("0001058090-25-000075", M, "Chipotle 8-K, repurchase authorization of September 3, 2025", "an additional $500 million of share repurchases"),
    "CG113": ("0001058090-25-000086", EX, f"Chipotle Q3 2025 {REL}", "Q3 2025 results; outlook for 2025 and 2026" + ADJ),
    "CG114": ("0001058090-25-000101", M, "Chipotle 8-K, repurchase authorization of December 4, 2025", "an additional $1.8 billion of share repurchases"),
    "CG115": ("0001058090-26-000007", EX, f"Chipotle Q4 2025 {REL}", "Q4 2025 and full-year 2025 results; outlook for 2026" + ADJ),
    "CG116": ("0001058090-26-000009", K, "Chipotle FY2025 10-K", ST3.format(2023, 2025)),
    "CG117": ("0001058090-26-000027", EX, f"Chipotle Q1 2026 {REL}", "Q1 2026 results; outlook for 2026" + ADJ),
    "CG118": ("0001058090-26-000063", EX, f"Chipotle Q2 2026 {REL}", "Q2 2026 results; outlook for 2026" + AUTH.format("$1.3 billion") + ADJ),
    "CG119": ("0001058090-26-000069", M, "Chipotle 8-K, food safety statement of August 5, 2026", "what the 2026 outlook of July 29 leaves out"),
    "CG120": ("0001058090-26-000103", EX, f"Chipotle Q3 2026 {REL}", "Q3 2026 results; outlook for 2026 and 2027" + ADJ),
    "CG121": ("0001058090-26-000112", M, "Chipotle 8-K, repurchase authorization of December 11, 2026", "an additional $1.3 billion of share repurchases"),
}
G.SRC.update(NEW)
for s, (acc, _, title, sup) in NEW.items():
    d, words = G.when(s)
    assert START <= d <= CUT, (s, d)
    G.PUB[s] = d
    F["sources"][s] = {"published": d, "title": title, "url": f"https://www.sec.gov/Archives/edgar/data/{G.CIK}/{acc.replace('-', '')}/{acc}-index.htm",
                       "supports": sup, "filed": words}

# ── the 50-for-one split: announced 2024-03-19 after the close, approved 2024-06-06, trading on the new basis from 2024-06-26 ──
RATIO, EFF = 50, "2024-06-26"
F["splits"].append({
    "published": G.PUB["CG103"], "source": "CG103", "effective": EFF, "ratio": RATIO, "label": "50-for-one",
    "quote": quote("CG103", "Chipotle’s Common Stock is expected to begin trading on a post-split basis at the market open on Wednesday, June 26, 2024"),
    "approved": {"source": "CG105", "published": G.PUB["CG105"], "quote": quote("CG105", "Trading is expected to begin on a split-adjusted basis on June 26, 2024.")},
    "note": "per-share facts published before the effective date are divided by 50 and share counts multiplied by 50 from it (the NFLX and ISRG encoding)"})
quote("CG106", "On June 26, 2024, we executed a 50-for-1 stock split of our common stock with a record date of June 18, 2024")
assert {G.dt.datetime.fromtimestamp(v["date"] + G._off, G.dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
        for v in G.chart["events"]["splits"].values()} == {EFF: RATIO}
basis = lambda s: 1 if G.PUB[s] >= EFF else RATIO                      # old shares are worth this many new ones


def same(a, sa, b, sb):
    """A per-share figure of filing sa equals sb's, to the cent of the later one, each on its own filing's share basis."""
    return a == b if basis(sa) == basis(sb) else abs(a / basis(sa) - b / basis(sb)) < 0.00501


# ── annual data: the three years of each 10-K's statement of income (Item 6 is reserved), USD thousands ──
VK = {**P18.VK, 2021: "CG92", 2022: "CG97", 2023: "CG102", 2024: "CG109", 2025: "CG116"}
NEWK = {y: s for y, s in VK.items() if y >= 2021}
AN, REV = G.AN, re.compile("Total revenue")
INC = {y: "CONSOLIDATED STATEMENTS OF INCOME" for y in NEWK}
for fy, s in NEWK.items():
    yy = [fy, fy - 1, fy - 2]
    quote(s, "ITEM 6. RESERVED")
    lines = text(s)[1]
    i = next(i for i, l in enumerate(lines) if INC[fy] in l)
    assert any([c.strip() for c in l.split(" | ") if c.strip()] == [str(y) for y in yy] for l in lines[i:i + 5]), (s, "the statement's years")
    g = lambda lab, nth=0: dict(zip(yy, row(s, lab, INC[fy], nth=nth, n=3)))
    AN[s] = {"rev": g(REV), **{k: g(lab) for k, lab in COSTS.items()}, "op": g("Income from operations"), "pretax": g("Income before income taxes"),
             "net": g("Net income"), "eps": g("Diluted"), "shares": g("Diluted", 1)}
for s in NEWK.values():                              # no 10-K recasts a year another reports; per-share data to the later filing's rounding
    for b in AN:
        for k in set(AN[s]) & set(AN[b]):
            for y in set(AN[s][k]) & set(AN[b][k]):
                u, w = AN[s][k][y], AN[b][k][y]
                late, early = (s, b) if G.PUB[s] >= G.PUB[b] else (b, s)
                if k == "eps":
                    assert same(AN[early][k][y], early, AN[late][k][y], late), (s, b, k, y)
                elif k == "shares" and basis(s) != basis(b):
                    assert abs(u * basis(s) - w * basis(b)) <= RATIO, (s, b, k, y, u, w)
                else:
                    assert u == w, (s, b, k, y, u, w)
REST, COMPS = dict(P18.REST), dict(P18.COMPS)
for fy, s in NEWK.items():
    rs = row(s, re.compile("Total (restaurants )?at end of period"), n=2)
    cs = row(s, re.compile(r"Comparable restaurant sales increase(/\(decrease\))?"), n=2)
    for y, a, b in zip((fy, fy - 1), rs, cs):
        assert REST.setdefault(y, a) == a and COMPS.setdefault(y, b) == b, (s, y)

# ── EPS without the company's listed one-offs, from the reconciliation of each release ──
ADJL, GAAPL = P18.ADJL, P18.GAAPL
RELS = [s for s in NEW if NEW[s][1] == EX]
adj, gaap = {s: row(s, ADJL) for s in RELS}, {s: row(s, GAAPL) for s in RELS}
Q4 = {2021: "CG91", 2022: "CG96", 2023: "CG101", 2024: "CG108", 2025: "CG115"}
FYADJ = {y: [v] for y, v in P18.FYADJ.items()}                 # year -> [(release, figure)]; a new entry only where a later release prints another figure
for y, s in Q4.items():
    assert gaap[s][2] == AN[VK[y]]["eps"][y] and gaap[s][3] == AN[VK[y]]["eps"][y - 1], (y, "the reconciliation starts from the reported EPS")
    FYADJ[y] = [(s, adj[s][2])]
    s0, e0 = FYADJ[y - 1][-1]
    assert same(e0, s0, adj[s][3], s), (y - 1, "the next Q4 release repeats the figure")
    if adj[s][3] != e0:
        FYADJ[y - 1].append((s, adj[s][3]))
assert [y for y, v in FYADJ.items() if len(v) > 1] == [2023]                       # $44.86, then $0.90 on the new share basis
for s in NEWK.values():                                 # no 10-K prints an adjusted figure
    assert not re.search(r"[Aa]djusted (diluted|net income)", text(s)[0]), s

# ── history vintages: the ten years to the vintage's own, each from the latest 10-K that reports it ──
CASHW = re.compile(r"we had a cash and marketable investments balance of \$(\d\.\d) billion, (?:excluding restricted cash of \$\d+\.\d million and )?non-marketable investments of \$(\d+\.\d) million")
DEBT = {2021: (1515, 1845), 2022: (1158, 1515), 2023: (774, 1158)}               # later 10-Ks no longer name the item
CONFW = {**{y: P18.CONFW[2020] for y in (2021, 2022, 2023, 2024)}, 2025: "Restaurant dining generally is dependent upon consumer discretionary spending, which may be affected by macroeconomic conditions that are beyond our control."}
SEG = {**{y: "have aggregated our operations to one reportable segment" for y in (2021, 2022)}, **{y: "aggregate our operations to one reportable segment" for y in (2023, 2024, 2025)}}
COMPW = {**{y: "The restaurant industry is highly competitive with respect to taste preferences, price, food quality and selection, customer service" for y in (2021, 2022, 2023, 2024)},
         2025: "The restaurant industry is highly competitive on factors such as taste, price, food quality and selection, customer service"}
FOOD = "Food safety and food-borne illness concerns may have an adverse effect on our business by "
RISK = {2021: ("the pandemic", "The COVID-19 pandemic has adversely affected and could continue to adversely affect our financial results, operations and outlook for an extended period of time."),
        **{y: ("food safety", FOOD + "decreasing sales and increasing costs.") for y in (2022, 2023)},
        **{y: ("food safety", FOOD + "negatively impacting our brand, decreasing sales and increasing costs.") for y in (2024, 2025)}}
MENU = "owns and operates Chipotle Mexican Grill restaurants, which feature a relevant menu of burritos, burrito bowls (a burrito without the tortilla), quesadillas, tacos, and salads"
MEALS = {**{y: "Competition from food delivery services, which promote a wide variety of restaurant options on their sites, also has increased in recent years, particularly during the COVID-19 pandemic."
            for y in (2021, 2022)},
         2023: "meal kit delivery services, and “ghost” or “dark” kitchens, where meals are prepared at separate takeaway premises rather than a restaurant",
         2024: "with delivery aggregators and food delivery services, which provide consumers with convenient access to a broad range of competing restaurant chains and food retailers",
         2025: "Delivery aggregators and food delivery services, which provide consumers with convenient access to a broad range of competing restaurant chains and food retailers"}
ORDER = {2021: "Digital sales, which includes delivery and customer pick-up, represented 45.6% of our total revenue in 2021", 2022: "In 2022, 39.4% of our food and beverage revenue was derived from digital orders",
         2023: "In 2023, 37.4% of our food and beverage revenue was derived from digital orders",
         2024: "Digital sales represented 35.1% of food and beverage revenue in 2024", 2025: "Digital sales represented 36.7% of food and beverage revenue in 2025"}
CLOUDW = {2023: "Many of our information technology systems (whether cloud-based or hosted in proprietary servers)",
          2024: "Many of our information technology systems (whether cloud-based or hosted in proprietary servers)",
          2025: "Many of our information technology systems and the systems of our third-party business partners (whether cloud-based or hosted in proprietary servers)"}
CLIMATE = "Climate change and volatile adverse weather conditions could adversely affect our restaurant sales or results of operations."
AIW = {**{y: "The rapid evolution and increased adoption of artificial intelligence technologies may intensify our cybersecurity risks." for y in (2023, 2024)},
       2025: "We continue to invest in and utilize emerging technologies that have potential to make business tasks easier, more efficient and less labor intensive, including artificial intelligence and machine learning."}


def why(fy):
    s = VK[fy]
    return (f"A restaurant company (the FY{fy} 10-K: '{quote(s, MENU)}') whose regions are reported as one segment ('{quote(s, SEG[fy])}'). "
            f"'{quote(s, COMPW[fy])}'. Its risk factors: '{quote(s, CONFW[fy])}' On {RISK[fy][0]}: '{quote(s, RISK[fy][1])}'")


def reads(fy):
    """Each theme live from 2012-10-30 to 2023-08-08, read on the vintage 10-K's own words (printed only once live)."""
    s, low = VK[fy], text(VK[fy])[0].lower()
    assert not re.search(r"online retailer|amazon|streaming|cord-cutting|fossil|\bcoal\b|electric vehicle|electric car|cryptocurrenc|bitcoin|blockchain|digital currenc|digital asset|e-commerce", low), s
    assert not re.search(r"glp-?1|weight.loss|obesity|appetite", low), s
    assert ("cloud" in low) == (fy in CLOUDW) and bool(re.search(r"[Aa]rtificial intelligence|\bAI\b", text(s)[0])) == (fy in AIW) and "generative" not in low, s
    out = {"CLOUD": f"the FY{fy} 10-K " + (f"names the cloud only for the systems it uses ('{quote(s, CLOUDW[fy])}'), not as a rival" if fy in CLOUDW else "does not contain the word cloud"),
           "ECOMMERCE": f"the FY{fy} 10-K names no online retailer as a rival; it names companies that deliver meals ('{quote(s, MEALS[fy])}'), and its online words are its own ordering ('{quote(s, ORDER[fy])}')",
           "STREAMING": f"the FY{fy} 10-K does not contain the word streaming",
           "ENERGY_TRANSITION": f"the FY{fy} 10-K names climate change as a weather risk ('{quote(s, CLIMATE)}'), and no reserves or refining",
           "EV": f"the FY{fy} 10-K names no electric vehicle", "CRYPTO": f"the FY{fy} 10-K names no cryptocurrency or blockchain",
           "GENAI": f"the FY{fy} 10-K " + ("does not mention artificial intelligence" if fy not in AIW else
                    f"names artificial intelligence as a tool or a security risk ('{quote(s, AIW[fy])}'), not as a substitute for its meals")}
    if fy >= 2022:                    # the vintage in force on 2023-08-08
        out["GLP1"] = f"the FY{fy} 10-K names no obesity drug, weight loss or appetite"
    return out


def vintage(fy):
    s, a, f = VK[fy], AN[VK[fy]], f"FY{fy % 100:02d}"
    yrs = range(fy - 9, fy + 1)
    src = {y: next(k for k in [VK[x] for x in sorted(VK, reverse=True) if x <= fy] if y in AN[k]["eps"]) for y in yrs}        # the latest 10-K to report it
    e_adj = {y: [x for x in v if G.PUB[x[0]] <= G.PUB[s]][-1] for y, v in FYADJ.items() if y in yrs}                          # the latest release with the company's figure
    lines = text(s)[1]
    bs = max(i for i, l in enumerate(lines[:900]) if re.fullmatch("CONSOLIDATED BALANCE SHEETS?", l.strip()))
    cash = [next(l for l in lines[bs:bs + 40] if l.startswith(lab + " | ")) for lab in ("Cash and cash equivalents", "Investments", "Long-term investments")]
    G.CHECK.setdefault(G.path(s), []).extend(cash)
    st = CASHW.search(text(s)[0])                       # the company's own balance leaves the non-marketable investments out
    quote(s, st.group(0))
    cash = sum(G.num(l.split(" | ")[1]) for l in cash) - round(float(st.group(2)) * 1000)
    assert f"{cash / 1e6:.1f}" == st.group(1), (s, cash)
    if fy in DEBT:
        quote(s, "The deemed landlord financing liability was ${:,} and ${:,} as of December 31, ".format(*DEBT[fy]))
        debt = {"debt_m": round(DEBT[fy][0] / 1000, 1)}
    else:
        assert "deemed landlord" not in text(s)[0].lower()
        debt = {"debt_m": 0.0, "debt_text": f"'{quote(s, 'no outstanding borrowings under the credit facility')}'"}
    cfo = row(s, "Net cash provided by operating activities", n=3)[0]
    capex = -row(s, "Purchases of leasehold improvements, property and equipment", n=3)[0]
    groups = [[lab, *row(s, lab, INC[fy], n=3)[:2]] for lab in ("Food and beverage revenue", "Delivery service revenue")]
    assert [sum(g[i] for g in groups) for i in (1, 2)] == [a["rev"][fy], a["rev"][fy - 1]], s
    t, pt, tax = {k: a[k][fy] for k in KEYS}, a["pretax"][fy], a["pretax"][fy] - a["net"][fy]
    assert "cyclical" not in text(s)[0].lower()
    quote(s, "have not declared or paid any cash dividends on our common stock")
    older = sorted({(src[y], F["sources"][src[y]]["title"].split()[-2]) for y in yrs if src[y] != s}, key=lambda x: x[1])
    words = "; ".join(f"FY{y % 100:02d} ${e:.2f} without the one-offs the {F['sources'][x]['title'].split(' results')[0].replace('Chipotle ', '')} release lists (reported ${AN[src[y]]['eps'][y]:.2f})"
                      for y, (x, e) in e_adj.items())
    assert all(basis(x) == basis(src[y]) for y, (x, _) in e_adj.items() if y != 2022 or fy < 2024)       # FY22: reported on the new basis in the FY2024 10-K, adjusted on the old
    if fy >= 2024 and 2022 in e_adj:
        x = f"(reported ${AN[src[2022]]['eps'][2022]:.2f})"
        assert words.count(x) == 1
        words = words.replace(x, f"(reported ${AN['CG97']['eps'][2022]:.2f})")
    return {
        "published": G.PUB[s], "published_note": f"FY{fy} 10-K", "fy_label": f, "sources": [x[0] for x in older] + sorted({x for x, _ in e_adj.values()}, key=lambda x: int(x[2:])) + [s],
        "listing": G.LISTING, "company": "Chipotle Mexican Grill, Inc.", "exchange": "NYSE", "business_line": "fast-casual restaurants",
        "eps_normalized": {str(y): (e_adj[y][1] if y in e_adj else AN[src[y]]["eps"][y]) for y in yrs}, "eps_gaap": {str(y): AN[src[y]]["eps"][y] for y in yrs},
        "eps_sources": {str(y): (e_adj[y][0] if y in e_adj else src[y]) for y in yrs}, "eps_first_excluded": {},
        "revenue_usd_m": {str(y): round(AN[src[y]]["rev"][y] / 1000, 3) for y in yrs},
        "diluted_shares_m": {str(y): round(AN[src[y]]["shares"][y] / 1000, 3) for y in yrs}, "shares_sources": {str(y): src[y] for y in yrs},
        "normalization": "diluted EPS as the latest 10-K to report each year has it (years before "
                         f"FY{(fy - 2) % 100:02d} from {P14.P10.names([x[1] for x in older])}); {words}; the ten years to {f}",
        "prev_fy_op_margin": r2(opm(t)), "prev_fy_op_margin_note": f"{f} income from operations over total revenue ({s})",
        "prev_fy_pretax_margin": r2(pt / t["rev"] * 100), "prev_fy_pretax_margin_note": f"{f} income before income taxes over total revenue ({s})",
        "prev_fy_growth": r1(pct(a["rev"][fy - 1], a["rev"][fy])), "prev_fy_comps": COMPS[fy], "prev_fy_restaurants": REST[fy],
        "tax_rate": round(tax / pt, 4), "tax_note": f"{f} provision over income before income taxes ({s})",
        "groups": [[n, round(u / 1000, 3), r1(pct(v, u))] for n, u, v in groups], "groups_basis": f"{f} revenue by line of the statement of income",
        "cash_m": round(cash / 1000, 1), **debt, "fcf_m": round((cfo - capex) / 1000, 1), "cash_label": "cash and marketable investments",
        "why": why(fy), "margin_signal_name": "Operating margin change", "raw": {"year": t, "pretax": pt, "tax": tax, "cfo": cfo, "capex": capex},
        "theme_reads": reads(fy),
    }


VINT = [vintage(fy) for fy in NEWK]
F["history_vintages"] += VINT


# ── prints ──
HEAD = r"For {}, management (is anticipating|continues to anticipate) the following:"
NEXTY = {"CG95", "CG100", "CG107", "CG113", "CG120"}              # Q3 releases, which also give the next year's openings


def outlook(sid, y):
    """Every outlook bullet under the year's header line, word for word."""
    lines = [l.replace("\ufeff", "").strip() for l in text(sid)[1]]
    at = [i for i, l in enumerate(lines) if re.fullmatch(HEAD.format(y), l)]
    assert len(at) == 1, (sid, y)
    items = []
    for l in lines[at[0] + 1:]:
        if not l and not items:
            continue
        m = re.match(r"[•·]( \| )?", l)
        if not m:
            break
        items.append(quote(sid, l[m.end():].strip()))
    assert (1 if sid in NEXTY else 3) <= len(items) <= 4, (sid, y, items)
    return items


RESTL = re.compile("(Number of|Company-operated|Company-owned) restaurants at end of period|Total")
CMP = re.compile(r"Comparable restaurant sales increase(/\(decrease\))?")
ITEMS = re.compile(r"Adjusted net income is net income excluding [^.]*\.")


def prt(sid, q, y, driver, note=""):
    cur, pri = {}, {}
    for k, lab in {"rev": REV, **COSTS, "op": "Income from operations"}.items():
        cells = line(sid, lab).split(" | ")
        cur[k], pri[k] = G.num(cells[1]), G.num(cells[3])
    e, sh = row(sid, "Diluted", n=2), row(sid, "Diluted", nth=1, n=2)
    rest, comps = row(sid, RESTL, n=5), row(sid, CMP, n=5)
    m, m0 = rlm(cur), rlm(pri)
    st = line(sid, "Restaurant level operating margin").split(" | ")                   # the release's own reconciliation, in dollars and percent
    a, a0 = (cur["rev"] - sum(cur[k] for k in COSTS)), (pri["rev"] - sum(pri[k] for k in COSTS))
    assert (G.num(st[1]), G.num(st[3])) == (a, a0) and abs(m - G.num(st[2])) < 0.0501 and abs(m0 - G.num(st[4])) < 0.0501, (sid, st, a, a0)
    assert gaap[sid][:2] == e, (sid, "the reconciliation starts from the reported EPS")
    eps = adj[sid][:2]
    note = (note + " " if note else "") + (f"EPS is the company's adjusted figure, without the one-offs the release lists; as reported ${e[0]:.2f} against ${e[1]:.2f}: "
                                           f"'{quote(sid, ITEMS.search(text(sid)[0]).group(0))}'")
    years = [y] if q < 3 else [y + 1] if q == 4 else [y, y + 1]
    return {"quarter": f"Q{q} {y}", "q": q, "fy": y, "published": G.PUB[sid], "source": sid, "release_time": G.when(sid)[1],
            "raw": {"cur": cur, "prior": pri, "restaurants": rest[0], "restaurants0": rest[4], "eps": e},
            "revenue_m": round(cur["rev"] / 1000, 3), "revenue_pct": r1(pct(pri["rev"], cur["rev"])), "comps_pct": comps[0], "comps_prior": comps[4],
            "rl_margin": r2(m), "rl_margin_bp": r1((m - m0) * 100), "op_margin": r2(opm(cur)), "op_margin_bp": r1((opm(cur) - opm(pri)) * 100),
            "restaurants": rest[0], "restaurants_pct": r1(pct(rest[4], rest[0])),
            "avg_sales_k": row(sid, "Average restaurant sales", n=5)[0], "eps_q": eps[0], "eps_q_prior": eps[1], "diluted_shares_m": round(sh[0] / 1000, 3),
            "food_pct": r1(cur["food"] / cur["rev"] * 100), "food_pct_prior": r1(pri["food"] / pri["rev"] * 100),
            "labor_pct": r1(cur["labor"] / cur["rev"] * 100), "labor_pct_prior": r1(pri["labor"] / pri["rev"] * 100),
            "driver": quote(sid, driver), "outlook": {str(n): outlook(sid, n) for n in years}, "note": note,
            "next_print": f"Q{q % 4 + 1} {y + (q == 4)} results"}


sentence = P18.sentence
UP = "The increase in total revenue was driven by"
D = {"CG91": "Comparable restaurant sales were fairly consistent in each month", "CG110": "Comparable restaurant sales decreased 0.4% due", "CG111": "Comparable restaurant sales decreased 4.0% due",
     "CG115": "These increases were partially offset by a 2.5% decrease", "CG117": "The increase was driven by new restaurant openings",
     "CG118": "Comparable restaurant sales increased 2.2%, consisting", "CG120": "Comparable restaurant sales increased 2.1%, including"}
al = row("CG117", "Adjusted restaurant level operating margin")
assert al[1] == 23.7
WHEN = [("CG91", 4, 2021), ("CG93", 1, 2022), ("CG94", 2, 2022), ("CG95", 3, 2022), ("CG96", 4, 2022), ("CG98", 1, 2023), ("CG99", 2, 2023), ("CG100", 3, 2023),
        ("CG101", 4, 2023), ("CG104", 1, 2024), ("CG106", 2, 2024), ("CG107", 3, 2024), ("CG108", 4, 2024), ("CG110", 1, 2025), ("CG111", 2, 2025), ("CG113", 3, 2025),
        ("CG115", 4, 2025), ("CG117", 1, 2026), ("CG118", 2, 2026), ("CG120", 3, 2026)]
NOTE = {"CG117": f"The release also gives a restaurant level margin of {al[1]}% without costs of legal proceedings booked in labor."}
P = [prt(sid, q, y, sentence(sid, D.get(sid, UP)), NOTE.get(sid, "")) for sid, q, y in WHEN]
by = {p["quarter"]: p for p in F["prints"] + P}
for p in P:                        # each year-ago column equals that quarter's own release, as reported and as adjusted, on either share basis
    o = by[f"Q{p['q']} {p['fy'] - 1}"]
    assert o["raw"]["cur"] == p["raw"]["prior"] and o["restaurants"] == p["raw"]["restaurants0"] and o["comps_pct"] == p["comps_prior"], p["quarter"]
    assert same(o["raw"]["eps"][0], o["source"], p["raw"]["eps"][1], p["source"]) and same(o["eps_q"], o["source"], p["eps_q_prior"], p["source"]), p["quarter"]
for y, s in NEWK.items():          # the four quarters sum to the 10-K's year
    for k in KEYS:
        off = sum(by[f"Q{q} {y}"]["raw"]["cur"][k] for q in (1, 2, 3, 4)) - AN[s][k][y]
        assert abs(off) <= (2 if y >= 2024 else 0), (y, k, off)                   # from 2024 the rounded quarters miss the year by up to $2 thousand

for y, sid in Q4.items():          # a Q4 release's full year: the second statement, equal to the 10-K that follows
    t = {k: G.num(line(sid, lab, nth=1).split(" | ")[1]) for k, lab in {"rev": REV, **COSTS, "op": "Income from operations"}.items()}
    pt, net = (G.num(line(sid, lab, nth=1).split(" | ")[1]) for lab in ("Income before income taxes", "Net income"))
    eps, sh = row(sid, "Diluted", nth=2, n=2), row(sid, "Diluted", nth=3, n=2)
    a, f = AN[VK[y]], f"FY{y % 100:02d}"
    assert all(t[k] == a[k][y] for k in KEYS) and (pt, net, eps[0], sh[0]) == (a["pretax"][y], a["net"][y], a["eps"][y], a["shares"][y])
    quote(sid, f"Comparable restaurant sales {'increased' if COMPS[y] > 0 else 'decreased'} {abs(COMPS[y])}%")
    p = by[f"Q4 {y}"]
    assert p["restaurants"] == REST[y]
    e = FYADJ[y][0][1]
    p["fy_actual"] = {
        "fy": y, "fy_label": f, "eps_normalized": e, "revenue_usd_m": round(t["rev"] / 1000, 3), "diluted_shares_m": round(sh[0] / 1000, 3),
        "normalization_note": f"{f} ${e:.2f} without the one-offs the release lists, reported ${eps[0]:.2f} ({sid})",
        "op_margin": r2(opm(t)), "op_margin_note": f"{f} income from operations over total revenue ({sid})",
        "pretax_margin": r2(pt / t["rev"] * 100), "pretax_margin_note": f"{f} income before income taxes over total revenue ({sid})",
        "growth": r1(pct(a["rev"][y - 1], t["rev"])), "comps": COMPS[y], "restaurants": p["restaurants"], "tax_rate": round((pt - net) / pt, 4),
        "tax_note": f"{f} provision over income before income taxes"}
F["prints"] += P

# ── no fiscal-year EPS or revenue guide in numbers in any release or 10-Q of the range ──
for p in P:
    for ws in p["outlook"].values():
        assert not any(re.search(r"earnings per|EPS|[Rr]evenue|operating margin", w) for w in ws), p["quarter"]
NQ = 0
for r in G.ROWS.values():
    if r[2] == "10-Q" and START <= r[0] <= CUT:
        hits = glob.glob(os.path.join(SP, "tenq", r[3], "10-Q__*.rows.txt"))
        assert len(hits) == 1, r[3]
        with open(hits[0], encoding="utf-8", errors="replace") as fh:
            q = re.sub(r"\s+", " ", fh.read())
        NQ += 1
        for m in re.finditer(r"[Ww]e (currently )?(expect|anticipate|estimate)[^.]*(earnings per share|total revenue|operating margin)[^.]*\.", q):
            assert not re.search(r"\$\d|\d%", m.group(0)), (r[3], m.group(0))
assert NQ == 15

# ── words on the 2026 outlook between its release and the next print: what it leaves out, no figure ──
F["quarter_words"].append({"published": G.PUB["CG119"], "source": "CG119", "quarter": "Q3 2026", "words": [], "outlook_words": [
    quote("CG119", "On July 29, 2026, Chipotle issued its earnings release and 2026 outlook, which speaks as of that date and reflects information available to us at that time. "
                   "Due to the uncertain nature of any possible outcomes or impacts from the salmonella investigations, our guidance did not include a financial impact from these matters.")]})

# ── repurchase programs, each from its first filing ──
XM = "our Board of Directors approved the investment of up to an additional ${}{} million, exclusive of commissions, to repurchase shares of our common stock, subject to market conditions"
CR = [("CG91", XM.format("200", ".0"), "Q4 2021 release"), ("CG93", XM.format("300", ""), "Q1 2022 release"), ("CG94", XM.format("300", ""), "Q2 2022 release"),
      ("CG95", XM.format("200", ""), "Q3 2022 release"), ("CG96", XM.format("200", ""), "Q4 2022 release"), ("CG99", XM.format("100", ""), "Q2 2023 release"),
      ("CG100", XM.format("300", ""), "Q3 2023 release"), ("CG101", XM.format("200", ""), "Q4 2023 release"),
      ("CG106", "$647.7 million remained available under share repurchase authorizations from our Board of Directors, including an additional $400 million in authorized repurchases approved by the Board on June 5, 2024", "Q2 2024 release"),
      ("CG107", "$1.1 billion remained available under share repurchase authorizations from our Board of Directors, including an additional $400 million in additional authorizations approved by our Board of Directors "
                "on August 21, 2024 and $500 million in additional authorizations approved by our Board of Directors on September 19, 2024", "Q3 2024 release"),
      ("CG108", "$1.0 billion remained available under share repurchase authorizations from our Board of Directors, including an additional $300 million in additional authorizations approved by our Board of Directors on December 17, 2024", "Q4 2024 release"),
      ("CG110", "$874.7 million remained available under share repurchase authorizations from our Board of Directors, including an additional $400 million in authorizations approved by our Board of Directors on March 27, 2025", "Q1 2025 release"),
      ("CG111", "$838.8 million remained available under share repurchase authorizations from our Board of Directors, including an additional $400 million in authorizations approved by our Board of Directors on June 10, 2025", "Q2 2025 release"),
      ("CG112", "announced that its Board of Directors, on September 3, 2025, had authorized an additional $500 million for share repurchases", "8-K, September 15, 2025"),
      ("CG114", "announced that its Board of Directors, on December 4, 2025, had authorized an additional $1.8 billion for share repurchases", "8-K, December 8, 2025"),
      ("CG118", "$1.7 billion remained available under share repurchase authorizations from our Board of Directors, including an additional $1.3 billion in authorizations approved by our Board of Directors on June 11, 2026", "Q2 2026 release"),
      ("CG121", "announced that its Board of Directors, on December 11, 2026, had authorized an additional $1.3 billion for share repurchases", "8-K, December 14, 2026")]
F["capital_returns"] += [{"published": G.PUB[s], "source": s, "text": f"'{quote(s, t)}' ({d}); no dividend"} for s, t, d in CR]

# ── no 10-K of the range prints a price table; the average price of each quarter's repurchases lies between Yahoo's low and high, as traded on the release's share basis ──
for s in NEWK.values():
    assert not any(l.startswith("First Quarter | ") for l in text(s)[1]), s
AVG, NAVG = re.compile(r"at an average price per share of \$([\d,]+(?:\.\d\d)?)"), 0
for sid, q, y in WHEN:
    m = AVG.search(text(sid)[0])
    quote(sid, m.group(0))
    d = [G.DAYS[x] for x in G.TDAYS if f"{y}-{3 * q - 2:02d}-01" <= x <= f"{y}-{3 * q:02d}-31"]
    lo, hi, x = min(v[1] for v in d) * basis(sid), max(v[0] for v in d) * basis(sid), G.num(m.group(1))
    assert lo < x < hi, (sid, lo, x, hi)
    NAVG += 1

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
ck = {f: sorted(set(s)) for f, s in G.CHECK.items()}
with open(os.path.join(SP, "checklist_cmg_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, ensure_ascii=False, indent=1)
if A.check:
    with open(A.out, encoding="utf-8") as fh:
        same_ = fh.read() == out
    print("identical to the sheet on disk" if same_ else "DIFFERS from the sheet on disk")
    sys.exit(0 if same_ else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"{A.out}: {len(F['history_vintages'])} vintages, {len(F['prints'])} prints; {sum(map(len, ck.values()))} strings to check; {NQ} 10-Qs searched; {NAVG} repurchase prices inside the quarter's range")
for p in P:
    print(p["quarter"], p["published"], p["release_time"][9:26], p["revenue_pct"], p["comps_pct"], p["rl_margin"], p["rl_margin_bp"], p["restaurants_pct"], p["op_margin_bp"], p["eps_q"], p["eps_q_prior"], p["outlook"], p["driver"], sep=" | ")
for v in VINT:
    print(v["published"], v["eps_normalized"], v["sources"], v["cash_m"], v["debt_m"], v["fcf_m"], v["tax_rate"], v["prev_fy_op_margin"], v["groups"], v["prev_fy_comps"], v["normalization"], sep=" | ")
for c in F["capital_returns"][-len(CR):]:
    print(c["published"], c["text"])
