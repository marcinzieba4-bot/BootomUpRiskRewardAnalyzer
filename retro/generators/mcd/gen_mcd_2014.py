#!/usr/bin/env python3
"""Extend retro/facts/MCD.json with 2014-2017 (filings public from 2014-01-01 to 2017-12-31), asserting every earlier fact unchanged.

gen_mcd_2010.py is loaded as a module (and loads gen_mcd.py): together they regenerate the 2008-2013 sheet from the filings, and the sheet on disk, less
everything published after 2013-12-31, must equal it. The same discipline then holds for the new filings: each figure comes from its own labelled row,
every margin and change is computed, every quotation is asserted word for word in its own filing and written to the verbatim checklist. The downloads
(outside the repository): those of the two earlier docstrings, then

    python3 retro/tools/edgar.py fetch 63908 DIR --from 2014-01-01 --to 2018-03-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/mcd/gen_mcd_2014.py --filings DIR [--out retro/facts/MCD.json] [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_mcd_2014.json

To rebuild from nothing, run gen_mcd.py, gen_mcd_2010.py, then this file. What the batch reads and decides is in retro/README.md, "MCD 2014-2017".
A later range: a new generator that loads this one the same way (its START, CUT, REL, TENK, DIV, OUT8K and QW).
"""
import argparse
import glob
import importlib.util
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SHEET = os.path.join(REPO, "retro", "facts", "MCD.json")
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--out", default=SHEET)
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
START, CUT = "2014-01-01", "2017-12-31"

# ── the 2008-2013 sheet, regenerated, and the sheet on disk without the later facts ──
with tempfile.TemporaryDirectory() as tmp:
    sys.argv = ["gen_mcd_2010.py", "--filings", SP, "--out", os.path.join(tmp, "MCD.json")]
    spec = importlib.util.spec_from_file_location("gen_mcd_2010", os.path.join(HERE, "gen_mcd_2010.py"))
    N = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(N)
G = N.G
F = json.loads(N.out)
disk = json.load(open(SHEET, encoding="utf-8"))
DATED = N.DATED
for k in DATED:
    assert [x for x in disk[k] if x["published"] < START] == F[k], (k, "an earlier fact differs")
assert {s: v for s, v in disk["sources"].items() if v["published"] < START} == F["sources"], "an earlier source differs"
assert all(disk[k] == F[k] for k in ("ticker", "rule_t", "splits", "split_note", "events", "company_names")), "rule T, a split, an event or a name differs"
G.CUT = CUT                                           # gen_mcd.py's pub() refuses a filing dated after it
G.CHECK.clear()
row, quote, find, path, text, src, r2, bp, NAME = G.row, G.quote, G.find, G.path, G.text, G.src, G.r2, G.bp, G.NAME
K, IS, SUMM, SOURCES, ITEMS, KNOWN = N.K, N.IS, N.SUMM, N.SOURCES, dict(N.ITEMS), N.KNOWN

# ── sources ──
TENK = [(2013, "MC59", "0000063908-14-000019"), (2014, "MC67", "0000063908-15-000016"), (2015, "MC75", "0000063908-16-000103"), (2016, "MC83", "0000063908-17-000017")]
REL = [("Q4 FY13", "MC58", "0000063908-14-000008"), ("Q1 FY14", "MC60", "0000063908-14-000029"), ("Q2 FY14", "MC61", "0000063908-14-000056"),
       ("Q3 FY14", "MC64", "0000063908-14-000073"), ("Q4 FY14", "MC66", "0000063908-15-000005"), ("Q1 FY15", "MC68", "0000063908-15-000029"),
       ("Q2 FY15", "MC70", "0000063908-15-000062"), ("Q3 FY15", "MC72", "0000063908-15-000076"), ("Q4 FY15", "MC74", "0000063908-16-000096"),
       ("Q1 FY16", "MC76", "0000063908-16-000119"), ("Q2 FY16", "MC78", "0000063908-16-000135"), ("Q3 FY16", "MC80", "0000063908-16-000155"),
       ("Q4 FY16", "MC81", "0000063908-17-000004"), ("Q1 FY17", "MC84", "0000063908-17-000020"), ("Q2 FY17", "MC85", "0000063908-17-000032"),
       ("Q3 FY17", "MC87", "0000063908-17-000046")]
for y, sid, acc in TENK:
    K[y] = (src(sid, acc, f"{NAME} FY{y} 10-K", f"history vintage FY{y} ({y - 5}-{y}); segments; the 'why'"), path(acc, "10-K__*.rows.txt"))
for q, sid, acc in REL:
    src(sid, acc, f"{NAME} {q[:2]} 20{q[-2:]} results release and supplemental information (8-K)", f"{q} revenue, margins, comparable sales, EPS; outlook")
MEET = {"MC69": ("0000063908-15-000034", "turnaround plan release (8-K)", "2015 outlook"),
        "MC73": ("0000063908-15-000084", "investor meeting release (8-K)", "2015 outlook, 2016 targets, $0.89 a quarter"),
        "MC82": ("0000063908-17-000016", "growth plan release (8-K)", "2017 outlook")}
for sid, (acc, title, sup) in MEET.items():
    src(sid, acc, f"{NAME} {title}", sup)
DIVIDENDS = []
for sid, acc, pat, q_, a_ in (("MC63", "0000063908-14-000070", "EX-99*.rows.txt", 0.85, "3.40"), ("MC73", MEET["MC73"][0], "EX-99.1__*.rows.txt", 0.89, "3.56"),
                              ("MC79", "0000063908-16-000148", "EX-99*.rows.txt", 0.94, "3.76"), ("MC86", "0000063908-17-000041", "EX-99*.rows.txt", 1.01, "4.04")):
    note = f"${q_:.2f} a quarter"
    words = find(path(acc, pat), rf"\${q_:.2f} per share {"- the equivalent of" if sid == "MC86" else "is equivalent to"} \${re.escape(a_)} annually")
    assert abs(q_ * 4 - float(a_)) < 0.001
    if sid not in SOURCES:
        src(sid, acc, f"{NAME} dividend release (8-K)", note)
    DIVIDENDS.append({"published": SOURCES[sid]["published"], "source": sid, "quarterly": q_, "note": f"{note} ('{words}')"})

# ── the 10-Ks' tables: the 6-year summary and the statement of income ──
AFT = N.AFT
for y, *_ in TENK:
    sid, p = K[y]
    v = {"sales": row(p, "Sales by Company-operated restaurants" + r"(?=[ .|$]+\d[\d,]*\.\d)", 3), "rev": row(p, "Total revenues", 3, after=AFT),
         "cost": [sum(c) for c in zip(*(row(p, x, 3, after=AFT) for x in ("Food & paper", "Payroll & employee benefits", "Occupancy & other operating expenses")))],
         "op": row(p, "Operating income", 3, after=AFT), "shares": row(p, "Weighted-average shares outstanding[–-]diluted", 3, after=AFT)}
    IS[y] = {k: dict(zip((y, y - 1, y - 2), x)) for k, x in v.items()}
    assert all(800 < s < 1100 for s in v["shares"]) and all(24000 < r < 29000 for r in v["rev"]), (y, v)
    for z in (y - 1, y - 2):                          # no year is restated between 10-Ks
        assert all(abs(IS[y][k][z] - IS[z][k][z]) < 0.11 for k in ("rev", "op", "sales", "shares")), (y, z, "a restated year needs its encoding")
    ys = [y - i for i in range(6)]
    g = lambda label, notes=True: dict(zip(ys, row(p, label, 6, after="^6-Year Summary", notes=notes)))
    SUMM[y] = {"rev": g("Total revenues"), "eps": g("Earnings-diluted"), "cfo": g("Cash provided by operations"), "capex": g("Capital expenditures"),
               "debt": g("Total debt"), "equity": g(r"Total shareholders[’'] equity(?: \(deficit\))?", notes=False),        # a deficit in parentheses is a figure, not a footnote mark
               "restaurants": g("Total Systemwide restaurants")}
    assert all(abs(SUMM[y]["rev"][z] - IS[y]["rev"][z]) <= 0.51 for z in IS[y]["rev"]), y
    assert all(SUMM[y]["eps"][z] == SUMM[max(k for k in SUMM if k < y and z in SUMM[k]["eps"])]["eps"][z] for z in ys[1:]), (y, "a restated EPS")
    low = text(p)[0].lower()                          # no theme of taxonomy_eras.json that is live by 2017 is read into a 10-K, and none calls demand cyclical
    assert not any(w in low for w in ("cyclical", "cloud", "offshor", "e-commerce", "ecommerce", "amazon", "online", "streaming")), y

# ── the history vintages ──
assert not any(re.search(r"Excluding ?Latam", text(K[y][1])[0]) for y, *_ in TENK)
EX07 = N.EX07
quote(K[2014][1], "The following items, which total $0.54 per share, negatively impacted diluted earnings per share by 10% (10% in constant currencies) for the year:")
quote(K[2014][1], "Excluding the impact of these items, earnings per share for the year would have been down 3% (1% in constant currencies) compared to the prior year.")
quote(K[2015][1], "Excluding the impact of these current and prior year items, earnings per share in constant currencies would have reflected an increase of $0.12 or 2% in 2015.")
SHOWN = "that the filings give in growth rates and sizes, not in an EPS without them"
ITEMS.update({2014: f"with $0.54 of foreign tax reserves and the supplier issue in China {SHOWN}",
              2015: f"with $0.18 of strategic charges net of a gain on the sale of property {SHOWN}",
              2016: "with $342 million of net pre-tax impairment and restructuring charges that no published EPS leaves out"})
OLD, NEWSEG = N.SEG, ("U.S.", "International Lead Markets", "High Growth Markets", "Foundational Markets & Corporate")
FULL = {**G.FULL, "International Lead Markets": "International Lead", "High Growth Markets": "High Growth", "Foundational Markets & Corporate": "Foundational/Corp."}
ECON = "Unfavorable general economic conditions could adversely affect our business and financial results"
WHYQ = {2013: ("Over 80% of the restaurants at year-end 2013 were franchised", "Our results of operations are substantially affected by economic conditions, both globally and in local markets"),
        2014: ("Over 80% of the restaurants at year-end 2014 were franchised", ECON), 2015: ("Approximately 82% of the restaurants at year-end 2015 were franchised", ECON),
        2016: ("Approximately 85% of the restaurants at year-end 2016 were franchised", ECON)}
VINT = []
for y, *_ in TENK:
    sid, p = K[y]
    ys = [y - 9 + i for i in range(10)]
    latest = lambda z: max(k for k in SUMM if k <= y and z in SUMM[k]["eps"])            # the latest 10-K whose summary has the year
    eps, eps_src, reported, shares, sh_src = {}, {}, {}, {}, {}
    for z in ys:
        s = latest(z)
        reported[z] = SUMM[s]["eps"][z]
        eps[z], eps_src[z] = (3.23, EX07) if z == 2007 else (reported[z], K[s][0])
        w = min(z + 2, y)
        shares[z], sh_src[z] = IS[w]["shares"][z], K[w][0]
    notes = [f"2007 $3.23, {G.LATAM} ({EX07})"] if 2007 in ys else []
    notes += [f"{z} ${eps[z]:.2f} as reported ({K[latest(z)][0]}), {t}" for z, t in sorted(ITEMS.items()) if z in ys]
    op, rev = IS[y]["op"][y], IS[y]["rev"][y]
    pre, tax = row(p, "Income before provision for income taxes", 3, after=AFT), row(p, "Provision for income taxes", 3, after=AFT)
    SG = []
    for n in (OLD if y < 2015 else NEWSEG):
        v = row(p, re.escape(n), 7, after="^Total revenues:")
        SG.append([FULL.get(n, n), round(v[0] / 1000, 4), v[5]])
    tot = row(p, "Total", 7, after="^Total revenues:")
    assert abs(sum(s[1] for s in SG) * 1000 - tot[0]) <= 2 and abs(tot[0] - rev) <= 0.51, (y, SG, tot)
    comps = row(p, "Total", 6, after="^Comparable sales and guest count increases")[0]
    S = SUMM[y]
    interest = row(p, r"Interest expense[–-]net of capitalized interest of [$0-9., and]+(?=\|)", 3)
    share, second = WHYQ[y]
    quote(p, "highly fragmented global restaurant industry")
    VINT.append({"published": SOURCES[sid]["published"], "published_note": f"FY{y} 10-K, {SOURCES[sid]['filed']}", "fy_label": f"FY{y % 100:02d}",
                 "sources": list(dict.fromkeys([sid] + [*eps_src.values(), *sh_src.values()])), "company": NAME, "exchange": "NYSE", "business_line": "quick-service restaurants, franchised and company-operated",
                 "eps_normalized": {str(z): v for z, v in eps.items()}, "eps_sources": {str(z): v for z, v in eps_src.items()}, "eps_reported": {str(z): v for z, v in reported.items()},
                 "revenue_usd_b": {str(z): round(SUMM[latest(z)]["rev"][z] / 1000, 6) for z in ys}, "diluted_shares_m": {str(z): v for z, v in shares.items()},
                 "shares_sources": {str(z): v for z, v in sh_src.items()},
                 "normalization": "diluted EPS from continuing operations, each year from the latest 10-K that reports it; " + "; ".join(notes),
                 "prev_fy_op_margin": r2(op / rev * 100), "prev_fy_op_margin_note": f"FY{y % 100:02d} operating income over total revenues ({sid})",
                 "prev_fy_sales_growth": r2((S["rev"][y] / S["rev"][y - 1] - 1) * 100), "prev_fy_comps": comps, "prev_fy_restaurants": f"{S['restaurants'][y]:,.0f} restaurants",
                 "tax_rate": round(tax[0] / pre[0], 4), "tax_note": f"FY{y % 100:02d} provision over income before taxes ({sid})",
                 "net_interest_b": round(interest[0] / 1000, 4), "net_interest_note": f"FY{y % 100:02d} interest expense ({sid})",
                 "groups": SG, "groups_basis": f"FY{y % 100:02d} total revenues by segment, growth excluding currency translation",
                 "debt_b": r2(S["debt"][y] / 1000), "equity_b": r2(S["equity"][y] / 1000), "fcf_b": round((S["cfo"][y] - S["capex"][y]) / 1000, 3), "fcf_label": f"FY{y % 100:02d}",
                 "fcf_note": "cash provided by operations less capital expenditures",
                 "why": f"A global fast-food franchisor that also runs restaurants itself (the FY{y} 10-K: '{quote(p, share)}'). The same 10-K places it in 'a highly fragmented "
                        f"global restaurant industry' and says '{quote(p, second)}'. It does not say demand is cyclical, and no disruption theme is live for a restaurant company"})
    quote(p, "a highly fragmented global restaurant industry")
    if y == 2014:                                     # the 8-K of 2015-09-18 recasts the segment lines (nothing consolidated): a vintage of its own from that day
        acc = "0000063908-15-000071"
        src("MC71", acc, f"{NAME} recast segment information (8-K)", "2014 and 2013 revenues of the four new segments; the segment bridge")
        px = path(acc, "EX-99.1__*.rows.txt")
        quote(path(acc, "8-K__*.rows.txt"), "changed its reporting segments, effective July 1, 2015")
        RS = []
        for n in ("UNITED STATES", "INTERNATIONAL LEAD MARKETS", "HIGH GROWTH MARKETS", "FOUNDATIONAL MARKETS & CORPORATE"):
            v = row(px, "Total Revenues", 5, after=rf"^{n}")
            RS.append([n, v[0], v[1]])
        assert abs(sum(s[1] for s in RS) - rev) < 0.25 and abs(sum(s[2] for s in RS) - IS[y]["rev"][2013]) < 0.25, RS
        names = [FULL.get(n, n) for n in NEWSEG]
        VINT.append({**VINT[-1], "published": SOURCES["MC71"]["published"], "published_note": f"FY2014 10-K with the segments of the 8-K, {SOURCES['MC71']['filed']}",
                     "sources": VINT[-1]["sources"] + ["MC71"], "groups": [[m, round(a / 1000, 4), round((a / b - 1) * 100) + 0.0] for m, (_, a, b) in zip(names, RS)],
                     "groups_basis": "FY14 total revenues by the four segments in use from July 1, 2015, growth as reported (the 8-K gives none excluding currency)", "groups_reported": True})

# ── the quarterly prints ──
D_, R_ = N.D_, N.R_
CASH = {"Q4 FY13": D_.format("1.3"), "Q1 FY14": D_.format("1.2"), "Q2 FY14": D_.format("1.6"), "Q3 FY14": "Returned $4.6 billion year-to-date September to shareholders through dividends and share repurchases",
        "Q4 FY14": D_.format("1.8"), "Q1 FY15": "Return of $1.4 billion to shareholders through dividends and share repurchases", "Q2 FY15": R_.format("2.5"),
        "Q3 FY15": "the Company returned $3.1 billion to shareholders through share repurchases and dividends",
        "Q4 FY15": "The Company returned $2.3 billion to shareholders through share repurchases and dividends in the fourth quarter",
        "Q1 FY16": "Return of $4.5 billion to shareholders through share repurchases and dividends", "Q2 FY16": R_.format("4.1"), "Q3 FY16": R_.format("3.4"),
        "Q4 FY16": R_.format("2.2") + " in the fourth quarter", "Q1 FY17": R_.format("1.6"), "Q2 FY17": R_.format("1.8"), "Q3 FY17": R_.format("2.9")}
FX = "'Foreign currency translation had a {}'"
EPSN = {"Q4 FY13": FX.format("negative impact of $0.01 and $0.05 on diluted earnings per share for the quarter and year ended December 31, 2013, respectively"),
        "Q1 FY14": FX.format("negative impact of $0.03 on diluted earnings per share for the quarter"),
        "Q2 FY14": FX.format("positive impact of $0.01 on diluted earnings per share for the quarter"),
        "Q3 FY14": "'The following items, which total $0.42 per share, negatively impacted diluted earnings per share by 28% (28% in constant currencies) for the quarter': "
                   "'$0.26 per share due to an increase in tax reserves', '$0.15 per share due to the estimated impact of the previously-disclosed supplier issue in China' and "
                   "'$0.01 per share due to the estimated impact of temporary store closures in Russia and Ukraine'",
        "Q4 FY14": "'The following items, which total $0.13 and $0.54 per share for the quarter and year, respectively, negatively impacted diluted earnings per share': foreign tax reserves and the supplier issue in China; "
                   + FX.format("negative impact of $0.08 and $0.12 on diluted earnings per share for the quarter and year, respectively"),
        "Q1 FY15": "'which includes strategic charges totaling $0.17 per share and a negative foreign currency translation impact of $0.09 per share'",
        "Q2 FY15": "'results were negatively impacted by approximately $45 million of restructuring charges'; "
                   + FX.format("negative impact of $0.13 and $0.23 on diluted earnings per share for the quarter and six months, respectively"),
        "Q3 FY15": "the year-ago quarter's tax reserves and supplier issue 'had a negative impact on diluted earnings per share of $0.41 in the third quarter 2014'; "
                   + FX.format("negative impact of $0.17 and $0.39 on diluted earnings per share for the quarter and nine months, respectively"),
        "Q4 FY15": "'The gain on sale of property in the U.S. and strategic charges had a positive net impact on diluted earnings per share of $0.03 for the quarter'; "
                   + FX.format("negative impact of $0.11 and $0.50 on diluted earnings per share for the quarter and year, respectively"),
        "Q1 FY16": "the comparison is 'against the prior year's strategic charges totaling $0.17 per share'; " + FX.format("negative impact of $0.04 on diluted earnings per share for the quarter"),
        "Q2 FY16": "'which included strategic charges totaling $0.20 per share'; the year-ago quarter carried 'restructuring charges of $0.04 per share'",
        "Q3 FY16": "'which included strategic charges totaling $0.12 per share'",
        "Q4 FY16": "'the current and prior year net strategic charges/credits did not have a significant impact on diluted earnings per share growth rates'",
        "Q1 FY17": "the quarter had 'a gain from the strategic sale of a restaurant property in the U.S.'; the year-ago $1.25 replaces the $1.23 first reported, for the accounting of excess tax benefits on share-based "
                   "payments adopted in the second quarter of 2016",
        "Q2 FY17": "'the current quarter and prior year strategic charges of $0.03 and $0.20 per share, respectively' are inside both figures",
        "Q3 FY17": "'Excluding the impact of the current year gain and these unrelated strategic charges, which total $0.56 per share, diluted earnings per share was $1.76'; $2.32 reported, mostly the gain on "
                   "the sale of the businesses in China and Hong Kong; the year-ago quarter as reported, with '$0.12 per share of prior year strategic charges'"}
OPN = {"Q1 FY15": ("strategic charges of $195 million in this quarter", ["strategic charges of $195 million in operating income"]),
       "Q2 FY15": ("restructuring charges of about $45 million in this quarter", ["approximately $45 million of restructuring charges"]),
       "Q4 FY15": ("a gain on the sale of property in the U.S. and strategic charges in this quarter", ["The gain on sale of property in the U.S. and strategic charges"]),
       "Q1 FY16": ("none in this quarter, strategic charges of $195 million a year earlier", ["prior year's strategic charges totaling $0.17 per share"]),
       "Q2 FY16": ("strategic charges of about $230 million in this quarter, $45 million a year earlier", ["approximately $230 million of strategic charges", "charges of $45 million in the second quarter 2015"]),
       "Q3 FY16": ("charges of $128 million in this quarter, none a year earlier", ["pre-tax restructuring and non-cash impairment charges of $128 million in the quarter"]),
       "Q4 FY16": ("$16 million of net strategic credits in this quarter; net charges of $74 million and a $135 million property gain a year earlier",
                   ["$16 million of net pre-tax strategic credits", "net pre-tax strategic charges of $74 million", "a gain of $135 million from the strategic sale of a unique restaurant property in the U.S."]),
       "Q2 FY17": ("strategic charges of $0.03 per share in this quarter, about $230 million a year earlier", ["prior year's strategic charges of approximately $230 million"]),
       "Q3 FY17": ("a gain of about $850 million on the sale of the businesses in China and Hong Kong and $111 million of impairment charges in this quarter, $128 million of charges a year earlier",
                   ["pre-tax gain of approximately $850 million", "$111 million of unrelated pre-tax non-cash impairment charges", "pre-tax strategic charges of $128 million for the quarter"])}
CHALL = "The Company expects many of the challenges faced in 2013 to persist in 2014, namely heightened competitive activity, continued consumer price sensitivity and ongoing cost pressures"
# the outlook's own sentences on the year's or the quarter's results as a whole, where it has them: words, shown and never used as a guide
WHOLE = {"Q4 FY13": [CHALL], "Q1 FY14": [CHALL], "Q2 FY14": ["For the full year, 2014 global comparable sales are expected to be relatively similar to year-to-date June performance"],
         "Q3 FY14": ["The Company currently expects pressures on operating performance to persist given difficulty predicting the pace of recovery from the supplier issue",
                     "For the fourth quarter, we estimate the impact from the supplier issue on diluted earnings per share to be between $0.07-$0.10 per share"],
         "Q4 FY14": ["The Company currently expects pressures on operating performance to persist as the Company continues to face meaningful headwinds, particularly in the first half of the year"],
         "Q2 FY15": ["Looking ahead to third quarter, we expect positive global comparable sales"]}
# three releases put the outlook off to an investor meeting; the 8-K of that day then gives it
LATER = {"Q1 FY15": "The Company's Outlook will be provided when the Company shares the initial details of its turnaround plan on May 4, 2015",
         "Q3 FY15": "The Company's Outlook will be provided in conjunction with its November 10, 2015 Investor Meeting",
         "Q4 FY16": "The Company’s Outlook will be provided in conjunction with its March 1, 2017 Investor Meeting"}
NOFIG = "the Company does not provide specific guidance on earnings per share"
UNIT = r"The Company expects net restaurant additions to add approximately [\d.]+ percentage points? to \d{4} Systemwide sales growth \(in constant currencies\)"
SGA = r"The Company expects full-year \d{4} selling, general and administrative expenses? to [^.]*?in constant currencies"
RESTATED = {("Q1 FY17", "eps_q"): 1.25}               # Q1 2016 on the accounting adopted in the second quarter of 2016 (the FY2016 10-K's quarterly table)
quote(K[2016][1], "the quarter ended March 31, 2016 presented here has been recasted to include the impact of adoption of the recognition of excess tax benefits as a reduction to the provision for income taxes")
PRINTS, GUIDES = [], []
for q, sid, acc in REL:
    qn, fy = int(q[1]), 2000 + int(q[-2:])
    p1, p2 = path(acc, "EX-99.1__*.rows.txt"), path(acc, "EX-99.2__*.rows.txt")
    g = lambda label, **k: row(p1, label, 4, **k)
    sales, rev = g("Sales by Company-operated restaurants"), g("TOTAL REVENUES")
    exp, occ, fr = g("Company-operated restaurant expenses"), g("Franchised restaurants[—–-]occupancy expenses"), g("Revenues from franchised restaurants")
    sh, op = g("Weighted average shares outstanding-diluted"), g("OPERATING INCOME")[:2]
    e = g("EARNINGS PER SHARE-DILUTED")[:2]
    hd = row(p1, r"Earnings per share-diluted(?:\*| \(1\)(?:, \(2\))?)?", notes=True)                       # the key highlights' row agrees with the statement
    assert hd[:2] == e, (q, hd, e)
    cc = row(p2, "Total", 4, has=rev[:2])                               # total revenues: this quarter, a year ago, % change, % change excluding currency
    assert abs(cc[2] - (rev[0] / rev[1] - 1) * 100) < 0.51, (q, cc)
    c = row(p2, "Total", after="^COMPARABLE SALES")
    # to the second quarter of 2015 the table opens with the last month (two figures); from 2017 it starts with the quarter
    monthly = fy < 2015 or (fy == 2015 and qn < 3)
    c = c[2:4] if monthly else c[:2]
    sw = row(p2, "Total", after="^SYSTEMWIDE SALES$")
    sw = sw[2:4] if monthly else sw[:2]
    head = text(p1)[0]
    m = re.findall(r"[Gg]lobal comparable sales (increased|increase of|growth of|decreased|decrease of|decline of|were relatively flat|of|up|down)\s?(\d\.\d)?%?", head)
    assert any(float(n) == abs(c[0]) if n else abs(c[0]) < 0.15 for _, n in m), (q, c, m)
    seg, sold = [], monthly or q == "Q2 FY15"
    for n in (OLD if sold else NEWSEG):
        v = row(p2, re.escape(n) + r"\*{0,2}", 4, after=r"^Total revenues$")
        seg.append([n, round(v[0] / 1000, 4), v[3]])
    assert abs(sum(s[1] for s in seg) * 1000 - rev[0]) < 0.35, (q, seg)
    raw = {"sales_m": sales[:2], "expenses_m": exp[:2], "franchised_m": fr[:2], "occupancy_m": occ[:2], "revenue_m": rev[:2], "op_income_m": op, "growth_cc": cc[3], "diluted_shares_m": sh[0]}
    assert abs(sales[0] + fr[0] - rev[0]) < 0.15 and abs(sales[1] + fr[1] - rev[1]) < 0.15, q
    prior = KNOWN[(qn, fy - 1)]                                         # the year-ago column equals that quarter's own release, line by line
    for k_ in ("sales_m", "franchised_m", "revenue_m", "op_income_m", "expenses_m", "occupancy_m"):
        assert abs(prior["raw"][k_][0] - raw[k_][1]) < 0.11, (q, k_, prior["raw"][k_], raw[k_], "a restated year-ago quarter needs its encoding")
    assert RESTATED.get((q, "eps_q"), prior["eps_q"]) == e[1] and prior["comps_pct"] == c[1], (q, prior["eps_q"], e, prior["comps_pct"], c)
    note = EPSN[q]
    for w in re.findall(r"(?<![\w])'(.+?)'(?=[;:,. ]|$)(?!s)", note):
        quote(p1, w)
    opn = ""
    if q in OPN:                                                        # one-off items inside operating income; the releases print growth rates and sizes, no operating income without them
        t, ws = OPN[q]
        for w in ws:
            quote(p1, w)
        opn = f"one-off items are inside it as reported ({t})"
    if q == "Q3 FY17":                                                  # the one quarter with a published EPS without its one-off items
        e = [1.76, e[1]]
    P = {"quarter": q, "q": qn, "fy": fy, "published": SOURCES[sid]["published"], "source": sid, "release_time": SOURCES[sid]["filed"],
         "release": f"quarter ended {['March 31', 'June 30', 'September 30', 'December 31'][qn - 1]}, {fy}",
         "raw": raw, "revenue_b": round(rev[0] / 1000, 4), "revenue_pct": round((rev[0] / rev[1] - 1) * 100, 1) + 0.0, "revenue_cc": cc[3], "comps_pct": c[0], "comps_prior": c[1],
         "systemwide_pct": sw[0], "systemwide_cc": sw[1], "restaurant_margin": r2((1 - exp[0] / sales[0]) * 100), "restaurant_margin_bp": bp(1 - exp[1] / sales[1], 1 - exp[0] / sales[0]),
         "franchised_margin": r2((1 - occ[0] / fr[0]) * 100), "op_margin": r2(op[0] / rev[0] * 100), "op_margin_bp": bp(op[1] / rev[1], op[0] / rev[0]), "op_margin_note": opn,
         "eps_q": e[0], "eps_q_prior": e[1], "eps_note": note, "diluted_shares_m": sh[0], "segments": seg,
         "cash_return_text": quote(p1, CASH[q]), "next_print": f"Q{qn % 4 + 1} {fy + (qn == 4)} results (due in {G.MON[qn]} {fy + (qn >= 3)})"}
    gfy = fy + (qn == 4)
    guide = {"fy": gfy, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{q} release"}
    if q in LATER:
        assert not re.search(UNIT, text(p2)[0])
        guide["words"] = f"'{quote(p2, LATER[q])}'"
    else:
        unit, sga = find(p2, UNIT), find(p2, SGA if q != "Q3 FY16" else SGA.replace("[^.]*?", "be relatively flat "))
        assert str(gfy) in unit and str(gfy) in sga
        guide["words"] = f"'{unit}'; '{sga}'" + "".join(f"; '{quote(p2, w)}'" for w in WHOLE.get(q, []))
        if fy < 2017:                                                   # the 2017 releases no longer print the sentence
            guide["no_figure"] = quote(p2, NOFIG)
        else:
            assert "specific guidance on earnings per share" not in text(p2)[0] + text(p1)[0]
    GUIDES.append(guide)
    if qn == 4:                                                         # the full year joins the history until the 10-K
        y = fy
        R4, S4, O4, E4 = g("TOTAL REVENUES", nth=1), g("Weighted average shares outstanding-diluted", nth=1), g("OPERATING INCOME", nth=1)[0], g("EARNINGS PER SHARE-DILUTED", nth=1)
        qs = [KNOWN[(i, y)] for i in (1, 2, 3)] + [P]                   # the year is the sum of its four quarters
        assert abs(sum(x["raw"]["revenue_m"][0] for x in qs) - R4[0]) < 0.25 and abs(sum(x["raw"]["op_income_m"][0] for x in qs) - O4) < 0.25, q
        pr, tx, i4 = g("Income before provision for income taxes", nth=1), g("Provision for income taxes", nth=1), g("Interest expense", nth=1)
        yc = row(p2, "Total", after="^COMPARABLE SALES")[4 if monthly else 2]
        cnt = row(p2, "Systemwide restaurants", 3)
        P["fy_actual"] = {"fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": E4[0], "eps_reported": E4[0], "revenue_usd_b": round(R4[0] / 1000, 4), "diluted_shares_m": S4[0],
                          "normalization_note": f"{y} ${E4[0]:.2f} as reported ({sid})" + (f", {ITEMS[y]}" if y in ITEMS else ""), "op_margin": r2(O4 / R4[0] * 100),
                          "op_margin_note": f"FY{y % 100:02d} operating income over total revenues ({sid})", "sales_growth": r2((R4[0] / R4[1] - 1) * 100), "comps_pct": yc,
                          "restaurants": f"{cnt[0]:,.0f} restaurants", "tax_rate": round(tx[0] / pr[0], 4), "tax_note": f"FY{y % 100:02d} provision over income before taxes",
                          "net_interest_b": round(i4[0] / 1000, 4)}
        h = next(x for x in VINT if x["fy_label"] == f"FY{y % 100:02d}")            # and the 10-K repeats it
        assert h["eps_normalized"][str(y)] == E4[0] and h["diluted_shares_m"][str(y)] == S4[0] and abs(h["revenue_usd_b"][str(y)] - R4[0] / 1000) < 0.00051, q
        assert h["prev_fy_comps"] == yc and h["prev_fy_restaurants"] == P["fy_actual"]["restaurants"] and h["prev_fy_op_margin"] == P["fy_actual"]["op_margin"], q
    PRINTS.append(P)
    KNOWN[(qn, fy)] = P
quote(path(REL[4][2], "EX-99.1__*.rows.txt"), "For the year, excluding the impact of these items, diluted earnings per share would have been down 3% (1% in constant currencies) compared to the prior year.")
quote(path(REL[8][2], "EX-99.1__*.rows.txt"), "a negative net impact on diluted earnings per share of $0.18 for the year")
quote(path(REL[12][2], "EX-99.1__*.rows.txt"), "while the year included net pre-tax impairment and restructuring charges of $342 million")

# ── the outlooks of the three investor meetings ──
p15, pn, p17 = (path(MEET[s][0], "EX-99.2__*.rows.txt") for s in ("MC69", "MC73", "MC82"))
T16 = "In constant currencies, the Company is targeting Systemwide sales growth of 3%-5% and operating income growth of 5%-7%, excluding potential charges in 2016"
for fy, sid, doc, p, words in (
        (2015, "MC69", "8-K of May 4, 2015", p15, [find(p15, UNIT), "Our current performance reflects the ongoing pressures of the business, which we expect to persist through at least the first half of 2015"]),
        (2015, "MC73", "8-K of November 10, 2015", pn, [find(pn, UNIT), "expect comparable sales to be positive in all segments in the fourth quarter 2015", T16]),
        (2016, "MC73", "8-K of November 10, 2015", pn, [T16]),
        (2017, "MC82", "8-K of March 1, 2017", p17, [find(p17, UNIT), find(p17, SGA.replace("[^.]*?in", "[^.]*?, in"))])):
    d = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "words": "; ".join(f"'{quote(p, w)}'" for w in words), "no_figure": quote(p, NOFIG)}
    if fy == 2016:                                                      # 2016 targets for figures no input uses; shown beside each later 2016 outlook
        d["standing"] = f"'{T16}'; '{quote(pn, 'The Company does not intend to provide updates on these targets throughout the year.')}'"
    GUIDES.append(d)
GUIDES.sort(key=lambda x: (x["published"], x["fy"]))

# ── words on the current quarter's earnings per share or the year's sales outside the earnings releases (text only; dropped once that quarter is reported) ──
QW = []
for sid, acc, qq, pat, title, sup, doc, words in (
        ("MC88", "0000063908-14-000059", "Q3 FY14", "10-Q__*.rows.txt", "Q2 2014 10-Q", "the full-year comparable sales outlook at risk", "Q2 FY14 10-Q",
         [find(path("0000063908-14-000059", "10-Q__*.rows.txt"), r"As a result of the China suppl[^.]*at risk")]),
        ("MC62", "0000063908-14-000067", "Q3 FY14", "EX-99*.rows.txt", "August 2014 sales release (8-K)", "words on Q3 FY14 earnings", "August 2014 sales release",
         ["we currently estimate that this issue will negatively impact third quarter results by about $0.15 - $0.20 per share in comparison to prior year results"]),
        ("MC65", "0000063908-14-000081", "Q4 FY14", "EX-99*.rows.txt", "November 2014 sales release (8-K)", "words on Q4 FY14 earnings", "November 2014 sales release",
         ["$0.07 to $0.10 per share due to the ongoing impact of the supplier issue in China", "$0.07 to $0.09 per share due to strengthening of the U.S. dollar against nearly all foreign currencies"]),
        ("MC77", "0000063908-16-000129", "Q2 FY16", "EX-99*.rows.txt", "second-quarter 2016 strategic charges release (8-K)", "words on Q2 FY16 earnings", "8-K on second-quarter charges",
         ["the Company expects to incur approximately $235 million in pretax charges, or about $0.20 per share on an after-tax basis"]),
        ("MC89", "0000063908-16-000150", "Q3 FY16", "EX-99*.rows.txt", "third-quarter 2016 strategic charges release (8-K)", "words on Q3 FY16 earnings", "8-K on third-quarter charges",
         ["the Company expects to incur approximately $130 million in pretax charges, or about $0.12 per share on an after-tax basis"])):
    p = path(acc, pat)
    src(sid, acc, f"{NAME} {title}", sup)
    QW.append({"quarter": qq, "q": int(qq[1]), "fy": 2000 + int(qq[-2:]), "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "words": "; ".join(f"'{quote(p, w)}'" for w in words)})
QW.sort(key=lambda x: x["published"])

# ── the monthly global comparable sales (not used by the builder: sens_mcd.py's test of the decision) ──
MONTHLY = []
for acc, r in sorted(G.FILED.items(), key=lambda x: x[1][1]):
    hits = sorted(glob.glob(os.path.join(SP, "eightk", acc, "EX-99*.rows.txt")))
    if not (r[2] == "8-K" and START <= r[0] <= CUT) or not hits or acc in [x[2] for x in REL]:
        continue
    lines = text(hits[0])[1]
    i = next((i for i, x in enumerate(lines) if re.match(r"(?:Percent Increase.*)?Month ended \w+ \d+,", x)), None)
    if i is None:
        continue
    x = next(x for x in lines[i + 1:i + 9] if re.match(r"McDonald[’']s (?:Restaurants|Corporation)\*?\s*\|", x))
    MONTHLY.append({"month": re.search(r"Month ended (\w+)", lines[i]).group(1), "published": G.pub(acc)[0], "comps_pct": G.nums(x.split("|", 1)[1])[0],
                    "url": f"https://www.sec.gov/Archives/edgar/data/{G.CIK}/{acc.replace('-', '')}/{acc}.txt"})
Y8 = ["January", "February", "April", "May", "July", "August", "October", "November"]
assert [m["month"] for m in MONTHLY] == Y8 + Y8[:4], [m["month"] for m in MONTHLY]
quote(path("0000063908-15-000052", "EX-99*.rows.txt"), "Moving forward, the Company will disclose sales performance for its new segments in conjunction with quarterly earnings.")      # the last monthly release

# ── Yahoo's highs and lows against the 10-Ks' quarterly price tables ──
WORST = 0
for y, *_ in TENK:
    for k, n in enumerate(("First", "Second", "Third", "Fourth")):
        hi, lo = row(K[y][1], n, after="^Quarter:")[:2]
        d = [x for x in G.TDAYS if f"{y}-{3 * k + 1:02d}" <= x[:7] <= f"{y}-{3 * k + 3:02d}"]
        WORST = max(WORST, abs(max(G.PX[x][0] for x in d) / hi - 1), abs(min(G.PX[x][1] for x in d) / lo - 1))
assert WORST < 0.02, WORST

NEW = {"history_vintages": VINT, "prints": PRINTS, "guides": GUIDES, "quarter_words": QW, "dividends": DIVIDENDS, "monthly_sales_not_used": MONTHLY}
SHEETN = {**F, "_doc": "MCD dated facts, 2008-2017, generated by retro/generators/mcd/gen_mcd.py, gen_mcd_2010.py and gen_mcd_2014.py from the filings in 'sources'. Every fact counts from its "
                       "'published' date. Rules: retro/README.md, 'MCD'.",
          "sources": dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:]))), **{k: F[k] + v for k, v in NEW.items()}}
for k in DATED:
    d = [x["published"] for x in SHEETN[k]]
    assert d == sorted(d) and all(START <= x["published"] <= CUT for x in NEW[k]), (k, "order or range")
out = json.dumps(SHEETN, ensure_ascii=False, indent=1) + "\n"
json.dump({k: sorted(set(v)) for k, v in G.CHECK.items()}, open(os.path.join(SP, "checklist_mcd_2014.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == out
    print("the sheet on disk is identical" if same else "the sheet on disk DIFFERS")
    sys.exit(0 if same else 1)
open(A.out, "w", encoding="utf-8").write(out)
print(f"{A.out}: {len(SOURCES)} sources, {len(SHEETN['history_vintages'])} vintages, {len(SHEETN['prints'])} prints, {len(MONTHLY)} new monthly releases; Yahoo against the new 10-Ks' quarterly highs and lows: worst {WORST * 100:.2f}%")
