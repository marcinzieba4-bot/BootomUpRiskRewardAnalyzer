#!/usr/bin/env python3
"""Extend retro/facts/MCD.json with 2018-2021 (filings public from 2018-01-01 to 2021-12-31), asserting every earlier fact unchanged.

gen_mcd_2014.py is loaded as a module (and loads the two before it): together they regenerate the 2008-2017 sheet from the filings, and the sheet on
disk, less everything published after 2017-12-31, must equal it. The same discipline then holds for the new filings: each figure comes from its own
labelled row, every margin and change is computed, every quotation is asserted word for word in its own filing and written to the verbatim checklist.
The downloads (outside the repository): those of the three earlier docstrings, then

    python3 retro/tools/edgar.py fetch 63908 DIR --from 2018-01-01 --to 2022-03-15 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/mcd/gen_mcd_2018.py --filings DIR [--out retro/facts/MCD.json] [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_mcd_2018.json

To rebuild from nothing, run the three earlier generators, then this file. What the batch reads and decides is in retro/README.md, "MCD 2018-2021".
A later range: a new generator that loads this one the same way (its START, CUT, REL, TENK, DIV, EPSQ, WORDS and QW).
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
SHEET = os.path.join(REPO, "retro", "facts", "MCD.json")
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--out", default=SHEET)
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
START, CUT = "2018-01-01", "2021-12-31"

# ── the 2008-2017 sheet, regenerated, and the sheet on disk without the later facts ──
with tempfile.TemporaryDirectory() as tmp:
    sys.argv = ["gen_mcd_2014.py", "--filings", SP, "--out", os.path.join(tmp, "MCD.json")]
    spec = importlib.util.spec_from_file_location("gen_mcd_2014", os.path.join(HERE, "gen_mcd_2014.py"))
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
P0 = "0000063908-"
TENK = [(2017, "MC91", P0 + "18-000010"), (2018, "MC97", P0 + "19-000010"), (2019, "MC104", P0 + "20-000022"), (2020, "MC112", P0 + "21-000013")]
REL = [("Q4 FY17", "MC90", P0 + "18-000004"), ("Q1 FY18", "MC92", P0 + "18-000019"), ("Q2 FY18", "MC93", P0 + "18-000046"), ("Q3 FY18", "MC95", P0 + "18-000060"),
       ("Q4 FY18", "MC96", P0 + "19-000006"), ("Q1 FY19", "MC99", P0 + "19-000022"), ("Q2 FY19", "MC100", P0 + "19-000056"), ("Q3 FY19", "MC102", P0 + "19-000075"),
       ("Q4 FY19", "MC103", P0 + "20-000012"), ("Q1 FY20", "MC106", P0 + "20-000039"), ("Q2 FY20", "MC108", P0 + "20-000060"), ("Q3 FY20", "MC110", P0 + "20-000074"),
       ("Q4 FY20", "MC111", P0 + "21-000002"), ("Q1 FY21", "MC113", P0 + "21-000016"), ("Q2 FY21", "MC114", P0 + "21-000028"), ("Q3 FY21", "MC116", P0 + "21-000037")]
for y, sid, acc in TENK:
    n = 5 if y < 2019 else 4
    K[y] = (src(sid, acc, f"{NAME} FY{y} 10-K", f"history vintage FY{y} ({y - n}-{y}); segments; the 'why'"), path(acc, "10-K__*.rows.txt"))
for q, sid, acc in REL:
    src(sid, acc, f"{NAME} {q[:2]} 20{q[-2:]} results release and supplemental information (8-K)", f"{q} revenue, margins, comparable sales, EPS; outlook")
DIVIDENDS = []
for sid, acc, title, sup, q_, pat in (
        ("MC94", P0 + "18-000052", "dividend release (8-K)", "$1.16 a quarter", 1.16, r"\$1.16 per share - the equivalent of \$4.64 annually"),
        ("MC101", P0 + "19-000070", "dividend release (8-K)", "$1.25 a quarter", 1.25, r"\$1.25 per share - the equivalent of \$5.00 annually"),
        ("MC109", P0 + "20-000066", "third-quarter 2020 comparable sales and dividend release (8-K)", "$1.29 a quarter; Q3 FY20 comparable sales", 1.29, r"\$1.29 per share - the equivalent of \$5.16 annually"),
        ("MC115", P0 + "21-000034", "dividend release (8-K)", "$1.38 a quarter", 1.38, r"\$1.38 per share is equivalent to \$5.52 annually")):
    words = find(path(acc, "EX-99*.rows.txt"), pat)
    assert abs(q_ * 4 - float(re.search(r"\$(\d\.\d\d) annually", words).group(1))) < 0.001
    src(sid, acc, f"{NAME} {title}", sup)
    DIVIDENDS.append({"published": SOURCES[sid]["published"], "source": sid, "quarterly": q_, "note": f"${q_:.2f} a quarter ('{words}')"})

# ── the 10-Ks' tables: the 6- or 5-year summary and the statement of income ──
AFT = N.AFT
for y, *_ in TENK:
    sid, p = K[y]
    v = {"sales": row(p, "Sales by Company-operated restaurants" + r"(?=[ .|$]+\d[\d,]*\.\d)", 3), "rev": row(p, "Total revenues", 3, after=AFT),
         "cost": [sum(c) for c in zip(*(row(p, x, 3, after=AFT) for x in ("Food & paper", "Payroll & employee benefits", "Occupancy & other operating expenses")))],
         "op": row(p, "Operating income", 3, after=AFT), "shares": row(p, "Weighted-average shares outstanding[–-]diluted", 3, after=AFT)}
    other = row(p, "Other revenues", 3, after=AFT) if y == 2020 else [0.0] * 3
    IS[y] = {k: dict(zip((y, y - 1, y - 2), x)) for k, x in v.items()}
    assert all(740 < s < 950 for s in v["shares"]) and all(19000 < r < 26000 for r in v["rev"]), (y, v)
    for i, z in ((1, y - 1), (2, y - 2)):             # one restatement: the FY2020 10-K moves technology and licensing receipts into revenues, line 'Other revenues'
        assert all(abs(IS[y][k][z] - (other[i] if k == "rev" else 0) - IS[z][k][z]) < 0.11 for k in ("rev", "op", "sales", "shares")), (y, z, "a restated year needs its encoding")
    ys = [y - i for i in range(6 if y < 2019 else 5)]
    g = lambda label, notes=True: dict(zip(ys, row(p, label, len(ys), after="^[56]-Year Summary", notes=notes)))
    SUMM[y] = {"rev": g("Total revenues"), "eps": g("Earnings-diluted"), "cfo": g("Cash provided by operations"), "capex": g("Capital expenditures"),
               "debt": g("Total debt"), "equity": g(r"Total shareholders[’'] equity(?: \(deficit\))?", notes=False), "restaurants": g("Total Systemwide restaurants")}
    assert all(abs(SUMM[y]["rev"][z] - IS[y]["rev"][z]) <= 0.61 for z in IS[y]["rev"]), y      # the FY2020 summary rounds 2019's 21,364.4 to 21,365
    assert all(SUMM[y]["eps"][z] == SUMM[max(k for k in SUMM if k < y and z in SUMM[k]["eps"])]["eps"][z] for z in ys[1:]), (y, "a restated EPS")
    low = text(p)[0].lower()                          # no theme of taxonomy_eras.json that is live by 2021 is read into a 10-K, and none calls demand cyclical
    words = ["cyclical", "cloud", "offshor", "e-commerce", "ecommerce", "amazon", "streaming", "electric vehicle", "crypto", "bitcoin", "blockchain"] + (["online"] if y < 2020 else [])
    assert not any(w in low for w in words), (y, [w for w in words if w in low])
quote(K[2020][1], "Prior to January 1, 2020, the Company presented both expenditures and receipts related to technology fees charged to")

# ── the company's own EPS and operating margin without one-off items (the rule for a published figure): each year from the latest 10-K that prints it ──
ACQ = "the gain on the sale of the businesses in China and Hong Kong"
CO = {2017: (6.66, 38.8, f"the $0.82 net cost of the Tax Act and a $0.53 net benefit, mostly {ACQ}"),
      2018: (7.90, 43.1, "$0.36 of impairment and restructuring charges and Tax Act costs"),
      2019: (7.84, 43.4, "an $0.11 income tax benefit and $0.07 of strategic charges"),
      2020: (6.05, 36.7, "$0.26 of strategic gains, mostly from the sale of shares in McDonald's Japan")}
quote(K[2017][1], "diluted earnings per share was $6.66, an increase of 16% (16% in constant currencies)")
quote(K[2017][1], "In addition to the $0.82 per share of net tax cost associated with the Tax Act, 2017 results included a net benefit of $0.53 per share")
quote(K[2017][1], "Results in 2016 included $342 million, or $0.28 per share, of strategic charges.")
quote(K[2018][1], "diluted earnings per share was $7.90, an increase of 19% (18% in constant currencies)")
quote(K[2018][1], "2017 net income was $5.4 billion, an increase of 10% (10% in constant currencies), and diluted earnings per share was $6.66")
assert not any("5.72" in text(K[y][1])[0] for y in (2017, 2018))                             # 2016 without its charges is printed in none
assert row(K[2019][1], "Non-GAAP earnings per share-diluted")[:3] == [7.84, 7.90, 6.66]
assert row(K[2020][1], "Non-GAAP earnings per share-diluted")[:3] == [6.05, 7.84, 7.90]
PRINTED = {2017: (2017,), 2018: (2017, 2018), 2019: (2017, 2018, 2019), 2020: (2018, 2019, 2020)}      # the years whose figure each 10-K prints
CO_SRC = lambda z, y: K[max(k for k in PRINTED if k <= y and z in PRINTED[k])][0]
quote(K[2017][1], "operating margin was 38.8%, 32.8% and 28.8% for the years ended 2017, 2016 and 2015, respectively")
quote(K[2018][1], "operating margin was 43.1%, 38.8% and 32.8% for the years ended 2018, 2017 and 2016, respectively")
quote(K[2019][1], "operating margin was 43.4%, 43.1% and 38.8% for the years ended 2019, 2018 and 2017, respectively")
assert row(K[2020][1], "Non-GAAP operating margin") == [36.7, 42.8, 42.6]

# ── the history vintages ──
ITEMS[2016] = "with $0.28 of strategic charges that the filings give in size, not in an EPS without them"
IOM, IDL = "International Operated Markets", "International Developmental Licensed Markets & Corporate"
OLDSEG, NEW3 = N.NEWSEG, ("U.S.", IOM, IDL)
FULL = {**N.FULL, IOM: "Int'l Operated", IDL: "Int'l Licensed/Corp.", "Other revenues": "Other revenues"}
WHYQ = {2017: "More than 90% of the restaurants at year-end 2017 were franchised", 2018: "Approximately 93% of the restaurants at year-end 2018 were franchised",
        2019: "Approximately 93% of the restaurants at year-end 2019 were franchised", 2020: "Approximately 93% of the restaurants at year-end 2020 were franchised"}
co_note = lambda z, sid: f"{z} ${CO[z][0]:.2f}, the company's figure without {CO[z][2]} ({sid}; ${{}} reported)"
VINT = []
for y, *_ in TENK:
    sid, p = K[y]
    ys = [y - 9 + i for i in range(10)]
    latest = lambda z: max(k for k in SUMM if k <= y and z in SUMM[k]["eps"])            # the latest 10-K whose summary has the year
    eps, eps_src, reported, shares, sh_src = {}, {}, {}, {}, {}
    for z in ys:
        s = latest(z)
        reported[z] = SUMM[s]["eps"][z]
        eps[z], eps_src[z] = (CO[z][0], CO_SRC(z, y)) if z in CO else (reported[z], K[s][0])
        w = min(z + 2, y)
        shares[z], sh_src[z] = IS[w]["shares"][z], K[w][0]
    notes = [f"{z} ${eps[z]:.2f} as reported ({K[latest(z)][0]}), {t}" for z, t in sorted(ITEMS.items()) if z in ys]
    notes += [co_note(z, eps_src[z]).format(f"{reported[z]:.2f}") for z in CO if z in ys]
    op, rev = IS[y]["op"][y], IS[y]["rev"][y]
    pre, tax = row(p, "Income before provision for income taxes", 3, after=AFT), row(p, "Provision for income taxes", 3, after=AFT)
    SG = []
    aft = "^Total revenues:" if y < 2020 else "^Total Company-operated sales and Franchised revenues:"
    for n in (OLDSEG if y < 2019 else NEW3):
        v = row(p, re.escape(n), 7, after=aft)
        SG.append([FULL.get(n, n), round(v[0] / 1000, 4), v[5]])
    if y == 2020:
        v = row(p, "Total Other revenues", 7)
        SG.append(["Other revenues", round(v[0] / 1000, 4), v[5]])
    tot = row(p, "Total" if y < 2020 else "Total Revenues", 7, after=aft)
    assert abs(sum(s[1] for s in SG) * 1000 - tot[0]) <= 2 and abs(tot[0] - rev) <= 0.51, (y, SG, tot)
    comps = row(p, r"Total\*{0,2}", 3 if y == 2020 else 6, after="^Comparable sales (?:and guest count )?increases")[0]
    S = SUMM[y]
    interest = row(p, r"Interest expense[–-]net of capitalized interest of [$0-9., and]+(?=\|)", 3)
    market = f"places it in '{quote(p, 'a highly fragmented global restaurant industry')}'" if y < 2020 else f"says '{quote(p, 'We compete primarily in the IEO segment, which is highly competitive')}' (informal eating out), names '{quote(p, 'online retailers')}' last among its competitors"
    VINT.append({"published": SOURCES[sid]["published"], "published_note": f"FY{y} 10-K, {SOURCES[sid]['filed']}", "fy_label": f"FY{y % 100:02d}",
                 "sources": list(dict.fromkeys([sid] + [*eps_src.values(), *sh_src.values()])), "company": NAME, "exchange": "NYSE", "business_line": "quick-service restaurants, franchised and company-operated",
                 "eps_normalized": {str(z): v for z, v in eps.items()}, "eps_sources": {str(z): v for z, v in eps_src.items()}, "eps_reported": {str(z): v for z, v in reported.items()},
                 "revenue_usd_b": {str(z): round(SUMM[latest(z)]["rev"][z] / 1000, 6) for z in ys}, "diluted_shares_m": {str(z): v for z, v in shares.items()},
                 "shares_sources": {str(z): v for z, v in sh_src.items()},
                 "normalization": "diluted EPS from continuing operations, each year from the latest 10-K that reports it; " + "; ".join(notes),
                 "prev_fy_op_margin": CO[y][1], "prev_fy_op_margin_note": f"FY{y % 100:02d} operating margin without those items, as the company states it ({sid}); {op / rev * 100:.2f}% as reported",
                 "prev_fy_sales_growth": r2((S["rev"][y] / S["rev"][y - 1] - 1) * 100), "prev_fy_comps": comps, "prev_fy_restaurants": f"{S['restaurants'][y]:,.0f} restaurants",
                 "tax_rate": round(tax[0] / pre[0], 4), "tax_note": f"FY{y % 100:02d} provision over income before taxes ({sid})",
                 "net_interest_b": round(interest[0] / 1000, 4), "net_interest_note": f"FY{y % 100:02d} interest expense ({sid})",
                 "groups": SG, "groups_basis": f"FY{y % 100:02d} total revenues by segment, growth excluding currency translation",
                 "debt_b": r2(S["debt"][y] / 1000), "equity_b": r2(S["equity"][y] / 1000), "fcf_b": round((S["cfo"][y] - S["capex"][y]) / 1000, 3), "fcf_label": f"FY{y % 100:02d}",
                 "fcf_note": "cash provided by operations less capital expenditures",
                 "why": f"A global fast-food franchisor that also runs restaurants itself (the FY{y} 10-K: '{quote(p, WHYQ[y])}'). The same 10-K {market} and says '{quote(p, N.ECON)}'. "
                        f"It does not say demand is cyclical, and no disruption theme is live for a restaurant company"})
    if y == 2018:                                     # the 8-K of 2019-02-25 recasts the segment lines (nothing consolidated): a vintage of its own from that day
        acc = P0 + "19-000013"
        src("MC98", acc, f"{NAME} recast segment information (8-K)", "2018 revenues of the three new segments and their growth; the segment bridge")
        px, p8 = path(acc, "EX-99.1__*.rows.txt"), path(acc, "8-K__*.rows.txt")
        quote(p8, "This segment did not change as a result of the new organizational structure.")
        RS = [SG[0]]
        for n in (IOM, IDL):
            v = row(px, "Total Revenues", 6, after=rf"^{re.escape(n.upper())}")
            RS.append([FULL[n], round(v[0] / 1000, 4), v[3]])
        assert abs(sum(s[1] for s in RS) * 1000 - rev) < 1.1, RS
        VINT.append({**VINT[-1], "published": SOURCES["MC98"]["published"], "published_note": f"FY2018 10-K with the segments of the 8-K, {SOURCES['MC98']['filed']}",
                     "sources": VINT[-1]["sources"] + ["MC98"], "groups": RS,
                     "groups_basis": "FY18 total revenues by the three segments in use from January 1, 2019, growth excluding currency translation"})

# ── the quarterly prints ──
D_, R_ = N.D_, N.R_
SUSP = "The Company suspended its share repurchase program in early March; therefore, no shares have been repurchased since then"
CASH = {"Q4 FY17": ("the year: ", R_.format("7.7")), "Q1 FY18": ("", R_.format("2.5")), "Q2 FY18": ("", R_.format("2.5")), "Q3 FY18": ("", R_.format("1.7")),
        "Q4 FY18": ("the year: ", "The Company returned $8.5 billion to shareholders through share repurchases and dividends"),
        "Q1 FY19": ("", "The Company returned $1.9 billion to shareholders through share repurchases and dividends"), "Q2 FY19": ("", "The Company returned $2.0 billion to shareholders through share repurchases and dividends"),
        "Q3 FY19": ("", "The Company returned $2.4 billion to shareholders through share repurchases and dividends"),
        "Q4 FY19": ("", "The Company returned $2.3 billion to shareholders through share repurchases and dividends in the fourth quarter and $8.6 billion for the full year"),
        "Q1 FY20": ("", "Steps to preserve financial flexibility include suspending McDonald’s share repurchase program"), "Q2 FY20": ("", SUSP), "Q3 FY20": ("", SUSP),
        "Q4 FY20": ("", "In early March, the Company suspended its share repurchase program. For the year, the Company repurchased 4.3 million shares of stock for $874.1 million"),
        "Q1 FY21": ("", "In the first quarter, the Company paid a quarterly dividend of $1.29 per share, or $962.3 million"), "Q2 FY21": ("", "In the second quarter, the Company paid a quarterly dividend of $1.29 per share, or $963.3 million"),
        "Q3 FY21": ("", "The Company declared a 7% increase in its quarterly cash dividend to $1.38 per share and also announced the resumption of its share repurchase program")}
# a quarter whose EPS the release prints without its one-off items takes that figure (this quarter, a year ago where the same release prints it); a quarter given
# only in sizes or growth rates stays as reported
EPSQ = {"Q4 FY17": (1.71, 1.44, "'Excluding the impact of the Tax Act, diluted earnings per share was $1.71'; $0.87 reported; the year-ago quarter as reported"),
        "Q1 FY18": (1.79, 1.47, "'Excluding this impact, diluted earnings per share was $1.79'; $1.72 reported, with '$0.07 per share of additional income tax expense'"),
        "Q2 FY18": (1.99, 1.70, "'Excluding these charges, diluted earnings per share was $1.99'; $1.90 reported; the year-ago quarter as reported, with '$0.03 per share of prior year strategic charges'"),
        "Q3 FY18": (2.10, 2.32, "both quarters as reported; the year-ago quarter carried 'the prior year gain and restructuring and impairment charges, which totaled $0.56 per share'"),
        "Q4 FY18": (1.97, 1.71, "'Excluding these items, diluted earnings per share was $1.97'; $1.82 reported; the year-ago quarter without '$0.84 per share of prior year net tax cost under the Tax Act'"),
        "Q1 FY19": (1.72, 1.72, "both quarters as reported, with '$47 million, or $0.06 per share, of additional income tax costs' and '$52 million, or $0.07 per share, of additional income tax costs' a year earlier"),
        "Q2 FY19": (2.05, 1.99, "'diluted earnings per share was $2.05 for the quarter'; $1.97 reported, '$0.08 per share of strategic charges' in it; the year-ago quarter without '$0.09 per share' of charges, from its own release"),
        "Q3 FY19": (2.11, 2.16, "the year-ago quarter as this release's 'Non-GAAP earnings per share-diluted' row has it; $2.10 reported"),
        "Q4 FY19": (1.97, 1.97, "'Excluding this item, diluted earnings per share was $1.97'; $2.08 reported, with '$0.11 per share of income tax benefit'; the year-ago quarter on the same basis"),
        "Q1 FY20": (1.47, 1.72, ""),
        "Q2 FY20": (0.66, 2.05, "the 'Non-GAAP earnings per share-diluted' row; $0.65 and $1.97 reported"),
        "Q3 FY20": (2.22, 2.11, "'Excluding $0.13 per share of strategic gains related to the sale of McDonald’s Japan stock, diluted earnings per share was $2.22 for the quarter'; $2.35 reported"),
        "Q4 FY20": (1.70, 1.97, "'diluted earnings per share was $1.70 for the quarter'; $1.84 reported, with '$0.14 per share of current year strategic gains'; the year-ago quarter on the same basis"),
        "Q1 FY21": (1.92, 1.47, "'Excluding $0.13 per share of strategic gains, diluted earnings per share was $1.92 for the quarter'; $2.05 reported"),
        "Q2 FY21": (2.37, 0.66, "'$2.37 excluding $0.48 per share of income tax benefits as a result of a change in the U.K. statutory income tax rate and $0.10 per share of strategic gains'; $2.95 reported"),
        "Q3 FY21": (2.76, 2.22, "'diluted earnings per share for the quarter was $2.76'; $2.86 reported, with 'strategic gains of $0.10 per share in 2021 and $0.13 per share in 2020'")}
REPORTED = {(3, 2017): 2.32}                          # the 2017 quarter whose own release prints a figure without its items
# one-off items inside the operating margin, as reported: the row 'Impairment and other charges (gains), net' where an item is named; one quarter's margin is printed without them
OPN = ("Q2 FY18", "Q3 FY18", "Q4 FY18", "Q2 FY19", "Q4 FY19", "Q2 FY20", "Q3 FY20", "Q4 FY20", "Q2 FY21", "Q3 FY21")
COMPS_PRIOR = {"Q1 FY18": 3.6, "Q2 FY18": 6.3, "Q3 FY18": 5.6}                              # 2017's first three quarters without hyper-inflationary markets
p0 = path(REL[0][2], "EX-99.2__*.rows.txt")
assert row(p0, "Total", 3, after="^COMPARABLE SALES FOR Q1-Q3 2017 EXCLUDING HYPER") == list(COMPS_PRIOR.values())
quote(p0, "Beginning in the fourth quarter of 2017, the Company excluded sales from markets identified as hyper-inflationary (currently only Venezuela) from the comparable sales calculation")
UNIT = r"The Company expects net restaurant additions to add approximately [\d.]+ percentage points? to \d{4} Systemwide sales growth \(in constant currencies\)"
SGA = r"The Company expects full[- ]year \d{4} selling, general and administrative expenses to [^.]*? in constant currencies"
CAPEX = "The Company expects capital expenditures for 2020 to be approximately $1.6 billion"
MARGIN = "The Company expects operating margin percent to be in the low-to-mid 40% range"
SW = r"The Company expects 2021 Systemwide sales growth, in constant currencies, in the [a-z -]+(?=, and expects)"
WORDS = {"Q1 FY20": [("EX-99.1", "McDonald’s withdrew its 2020 Outlook and its Long-Term Outlook due to the uncertainty related to the impact of COVID-19")],
         "Q2 FY20": [("EX-99.2", CAPEX)], "Q3 FY20": [("EX-99.2", CAPEX), ("EX-99.2", "The Company expects the effective income tax rate for the full year 2020 to be about 23% and the fourth quarter 2020 to be about 25%")]}
PRINTS, GUIDES = [], []
for q, sid, acc in REL:
    qn, fy = int(q[1]), 2000 + int(q[-2:])
    p1, p2 = path(acc, "EX-99.1__*.rows.txt"), path(acc, "EX-99.2__*.rows.txt")
    g = lambda label, **k: row(p1, label, 4, **k)
    new = fy >= 2020                                                    # 'Other revenues' and 'Other restaurant expenses' are lines of their own from the first quarter of 2020
    sales, rev = g("Sales by Company-operated restaurants"), g("TOTAL REVENUES")
    exp, occ, fr = g("Company-operated restaurant expenses"), g("Franchised restaurants[—–-]occupancy expenses"), g("Revenues from franchised restaurants")
    oth = g("Other revenues") if new else [0.0, 0.0]
    sh, op = g("Weighted average shares outstanding-diluted"), row(p1, "OPERATING INCOME")[:2]
    e = row(p1, "EARNINGS PER SHARE-DILUTED(?! RECON)")[:2]
    assert row(p1, r"Earnings per share-diluted\*?")[:2] == e, (q, e)   # the key highlights' row agrees with the statement
    cc = row(p1, "Revenues", has=rev[:2])[:4]                           # total revenues: this quarter, a year ago, % change, % change excluding currency
    assert abs(cc[2] - (rev[0] / rev[1] - 1) * 100) < 0.51, (q, cc)
    if not new:
        assert row(p2, "Total", 4, has=rev[:2]) == cc, q
    c = row(p2, "Total", after="^COMPARABLE SALES|^Comparable Sales$")
    c = c[2:4] if q == "Q1 FY20" else c[3:5] if q == "Q2 FY20" else c[:2]      # these two tables open with single months
    sw = row(p2, "Total", after=r"^SYSTEMWIDE SALES\*?$")[:2]
    assert re.search(rf"lobal comparable sales [^.%]{{0,24}}{abs(c[0])}%", text(p1)[0]), (q, c)
    seg = []
    for n in (NEW3 if fy >= 2019 else OLDSEG):
        v = row(p2, re.escape(n), 4, after=r"^Total Company-operated sales and Franchised revenues" if new else r"^Total revenues$")
        seg.append([n, round(v[0] / 1000, 4), v[3]])
    if new:
        v = row(p2, "Total Other revenues", 4)
        assert v[:2] == oth[:2], q
        seg.append(["Other revenues", round(v[0] / 1000, 4), v[3]])
    assert abs(sum(s[1] for s in seg) * 1000 - rev[0]) < 0.35, (q, seg)
    raw = {"sales_m": sales[:2], "expenses_m": exp[:2], "franchised_m": fr[:2], "occupancy_m": occ[:2], "revenue_m": rev[:2], "op_income_m": op, "growth_cc": cc[3], "diluted_shares_m": sh[0]}
    if new:
        raw["other_m"] = oth[:2]
    assert all(abs(sales[i] + fr[i] + oth[i] - rev[i]) < 0.15 for i in (0, 1)), q
    prior = KNOWN[(qn, fy - 1)]                                         # the year-ago column equals that quarter's own release, line by line; in 2020 total revenues gain the new line
    for k_ in ("sales_m", "franchised_m", "revenue_m", "op_income_m", "expenses_m", "occupancy_m"):
        was = prior.get("op_income_reported_m", prior["raw"]["op_income_m"][0]) if k_ == "op_income_m" else prior["raw"][k_][0]
        assert abs(was + (oth[1] if k_ == "revenue_m" and fy == 2020 else 0) - raw[k_][1]) < 0.16, (q, k_, was, raw[k_], "a restated year-ago quarter needs its encoding")
    assert REPORTED.get((qn, fy - 1), prior["eps_q"]) == e[1] and COMPS_PRIOR.get(q, prior["comps_pct"]) == c[1], (q, prior["eps_q"], e, prior["comps_pct"], c)
    REPORTED[(qn, fy)] = e[0]
    ng = [r for r in text(p1)[1] if r.startswith("Non-GAAP earnings per share-diluted")]
    if ng:                                                              # the reconciliation the releases print from the third quarter of 2019
        assert row(p1, "Non-GAAP earnings per share-diluted")[:2] == list(EPSQ[q][:2]), q
    elif EPSQ[q][:2] != tuple(e):
        assert EPSQ[q][0] == e[0] or f"diluted earnings per share was ${EPSQ[q][0]:.2f}" in text(p1)[0], q
        assert EPSQ[q][1] in (e[1], prior["eps_q"]), q
    note = EPSQ[q][2]
    for w in re.findall(r"(?<![\w])'(.+?)'(?=[;:,. ]|$)(?!s)", note):
        quote(p1, w)
    opn, extra = "", {}
    items = row(p2, r"Impairment and other charges(?: \(gains\))?, net")[:2]
    if q in OPN:
        f_ = lambda x: f"net {'gains' if x < 0 else 'charges'} of ${abs(x):.1f}M"
        opn = f"impairment and strategic items are inside it as reported ({f_(items[0])} in this quarter, {f_(items[1])} a year earlier)"
    if q == "Q1 FY21":                                                  # the one quarter whose operating margin the release prints without the items: 41.9%
        assert row(p2, "Non-GAAP operating margin") == [41.9]
        extra = {"op_income_reported_m": op[0]}
        op = [round(op[0] + items[0], 1), op[1]]
        assert round(op[0] / rev[0] * 100, 1) == 41.9
        raw["op_income_m"] = op
        opn = f"without {quote(p2, '$135 million of strategic gains')}, as the release's 41.9% ({extra['op_income_reported_m'] / rev[0] * 100:.1f}% reported)"
    if q in COMPS_PRIOR:
        extra["comps_note"] = "without hyper-inflationary markets, as the company restated it in January 2018"
    pre_, words = CASH[q]
    P = {"quarter": q, "q": qn, "fy": fy, "published": SOURCES[sid]["published"], "source": sid, "release_time": SOURCES[sid]["filed"],
         "release": f"quarter ended {['March 31', 'June 30', 'September 30', 'December 31'][qn - 1]}, {fy}",
         "raw": raw, **extra, "revenue_b": round(rev[0] / 1000, 4), "revenue_pct": round((rev[0] / rev[1] - 1) * 100, 1) + 0.0, "revenue_cc": cc[3], "comps_pct": c[0], "comps_prior": c[1],
         "systemwide_pct": sw[0], "systemwide_cc": sw[1], "restaurant_margin": r2((1 - exp[0] / sales[0]) * 100), "restaurant_margin_bp": bp(1 - exp[1] / sales[1], 1 - exp[0] / sales[0]),
         "franchised_margin": r2((1 - occ[0] / fr[0]) * 100), "op_margin": r2(op[0] / rev[0] * 100), "op_margin_bp": bp(op[1] / rev[1], op[0] / rev[0]), "op_margin_note": opn,
         "eps_q": EPSQ[q][0], "eps_q_prior": EPSQ[q][1], "eps_note": note, "diluted_shares_m": sh[0], "segments": seg, "impairment_and_other_m": items,
         "cash_return_text": pre_ + quote(p2 if words == SUSP or fy >= 2020 and q not in ("Q1 FY20", "Q3 FY21") else p1, words),
         "next_print": f"Q{qn % 4 + 1} {fy + (qn == 4)} results (due in {G.MON[qn]} {fy + (qn >= 3)})"}
    gfy = fy + (qn == 4)
    guide = {"fy": gfy, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{q} release"}
    assert not re.search(r"specific guidance on (?:diluted )?earnings per share", text(p1)[0] + text(p2)[0]), q
    if gfy == 2021:
        ws = [find(p2, SW), quote(p2, MARGIN), find(p2, r"The Company expects full year 2021 selling, general and administrative expenses of approximately 2\.\d% of Systemwide sales")]
    elif q in WORDS:
        ws = [quote(p1 if x == "EX-99.1" else p2, w) for x, w in WORDS[q]]
    else:
        ws = [find(p2, UNIT), find(p2, SGA)]
        assert all(str(gfy) in w for w in ws), (q, ws)
    guide["words"] = "; ".join(f"'{w}'" for w in ws)
    GUIDES.append(guide)
    if qn == 4:                                                         # the full year joins the history until the 10-K
        y = fy
        R4, S4, O4, E4 = g("TOTAL REVENUES", nth=1), g("Weighted average shares outstanding-diluted", nth=1), row(p1, "OPERATING INCOME", nth=1)[0], row(p1, "EARNINGS PER SHARE-DILUTED(?! RECON)", nth=1)
        qs = [KNOWN[(i, y)] for i in (1, 2, 3)] + [P]                   # the year is the sum of its four quarters
        assert abs(sum(x["raw"]["revenue_m"][0] for x in qs) - R4[0]) < 0.25 and abs(sum(x["raw"]["op_income_m"][0] for x in qs) - O4) < 0.25, q
        pr, tx, i4 = (row(p1, x, after="^Years Ended December 31,", nth=0) for x in ("Income before provision for income taxes", "Provision for income taxes", "Interest expense"))
        yc = row(p2, "Total", after="^COMPARABLE SALES|^Comparable Sales$")[2]
        cnt = row(p2, "Systemwide restaurants", 3)
        co, com, what = CO[y]
        if ng:
            assert row(p1, "Non-GAAP earnings per share-diluted")[4] == co, q
        else:
            quote(p1, f"diluted earnings per share was ${co:.2f}")
        if y < 2020:
            find(p2, rf"operating margin was {com}% and [\d.]+% for the years? (?:ended )?{y} and {y - 1}, respectively")
        else:
            assert row(p2, "Non-GAAP operating margin") == [com, 42.8]
        fa = {"fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": co, "eps_reported": E4[0], "revenue_usd_b": round(R4[0] / 1000, 4), "diluted_shares_m": S4[0],
              "normalization_note": co_note(y, sid).format(f"{E4[0]:.2f}"), "op_margin": com,
              "op_margin_note": f"FY{y % 100:02d} operating margin without those items, as the company states it ({sid}); {O4 / R4[0] * 100:.2f}% as reported", "sales_growth": r2((R4[0] / R4[1] - 1) * 100),
              "comps_pct": yc, "restaurants": f"{cnt[0]:,.0f} restaurants", "tax_rate": round(tx[0] / pr[0], 4), "tax_note": f"FY{y % 100:02d} provision over income before taxes", "net_interest_b": round(i4[0] / 1000, 4)}
        if y == 2020:                                                   # the release restates 2019's revenue with the new line
            assert R4[1] != IS[2019]["rev"][2019] and abs(R4[1] - IS[2020]["rev"][2019]) < 0.11 and E4[1] == SUMM[2019]["eps"][2019] and S4[1] == IS[2019]["shares"][2019]
            fa["restates"] = {"2019": {"eps_normalized": CO[2019][0], "revenue_usd_b": round(R4[1] / 1000, 4), "diluted_shares_m": S4[1]}}
            fa["restates_note"] = "2019 revenue as the same release reports it, with technology and licensing receipts in revenues"
        P["fy_actual"] = fa
        h = next(x for x in VINT if x["fy_label"] == f"FY{y % 100:02d}")            # and the 10-K repeats it
        assert h["eps_normalized"][str(y)] == co and h["eps_reported"][str(y)] == E4[0] and h["diluted_shares_m"][str(y)] == S4[0] and abs(h["revenue_usd_b"][str(y)] - R4[0] / 1000) < 0.00051, q
        assert h["prev_fy_comps"] == yc and h["prev_fy_restaurants"] == fa["restaurants"] and h["prev_fy_op_margin"] == com, q
        assert abs(h["tax_rate"] - fa["tax_rate"]) < 0.0002 and abs(h["net_interest_b"] - fa["net_interest_b"]) < 0.0002, q
    PRINTS.append(P)
    KNOWN[(qn, fy)] = P

# ── the withdrawn outlook, and two updates on comparable sales before the quarter's release (text only: a preliminary quarter is no print) ──
src("MC105", P0 + "20-000035", f"{NAME} business update release (8-K)", "2020 outlook withdrawn; Q1 FY20 comparable sales")
src("MC107", P0 + "20-000054", f"{NAME} business update (8-K)", "comparable sales of April and May 2020")
p4, p6, p10 = path(P0 + "20-000035", "EX-99.1__*.rows.txt"), path(P0 + "20-000054", "8-K__*.rows.txt"), path(P0 + "20-000066", "EX-99.1__*.rows.txt")
GUIDES.append({"fy": 2020, "published": SOURCES["MC105"]["published"], "source": "MC105", "doc": "business update of April 8, 2020",
               "words": f"'{quote(p4, 'the Company is withdrawing its 2020 Outlook and its Long-Term Outlook that was issued on February 26, 2020')}'"})
GUIDES.sort(key=lambda x: (x["published"], x["fy"]))
a_, b_, c_ = row(p4, "Total", 4, has=[7.2]), row(p6, "Total", 3, has=[-39.0]), row(p10, "Total", 2, after="^Third Quarter Comparable Sales")
assert a_ == [7.2, -22.2, -3.4, 5.4] and b_ == [-39.0, -20.9, -29.8] and c_ == [-2.2, 5.9]
quote(p4, "the Company does not expect March full-month comparable sales to be indicative of the near term")
quote(p10, "McDonald's plans to release third quarter earnings for the quarter ended September 30, 2020 before the market opens on November 9, 2020")
QW = []
for sid, qq, doc, words in (
        ("MC105", "Q1 FY20", "business update of April 8, 2020", "global comparable sales +7.2% in January and February, -22.2% in March, -3.4% for the quarter; "
                                                                "'the Company does not expect March full-month comparable sales to be indicative of the near term'"),
        ("MC107", "Q2 FY20", "business update of June 16, 2020", "global comparable sales -39.0% in April, -20.9% in May"),
        ("MC109", "Q3 FY20", "release of October 8, 2020", "global comparable sales -2.2% for the quarter; 'McDonald\'s plans to release third quarter earnings for the quarter ended September 30, 2020 before the market opens on November 9, 2020'")):
    QW.append({"quarter": qq, "q": int(qq[1]), "fy": 2000 + int(qq[-2:]), "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "words": words})
# the same three figures for sens_mcd.py's test of the decision (the monthly releases ended in 2015)
url = lambda sid: SOURCES[sid]["url"]
MONTHLY = [{"month": "first quarter (update)", "published": SOURCES["MC105"]["published"], "comps_pct": a_[2], "url": url("MC105")},
           {"month": "April and May (update)", "published": SOURCES["MC107"]["published"], "comps_pct": b_[2], "url": url("MC107")},
           {"month": "third quarter (update)", "published": SOURCES["MC109"]["published"], "comps_pct": c_[0], "url": url("MC109")}]

# ── Yahoo against the FY2017 10-K's quarterly highs and lows, and against the year-end prices of the later 10-Ks, which drop that table ──
WORST = 0
for k, n in enumerate(("First", "Second", "Third", "Fourth")):
    hi, lo = row(K[2017][1], n, after="^Quarter:")[:2]
    d = [x for x in G.TDAYS if f"2017-{3 * k + 1:02d}" <= x[:7] <= f"2017-{3 * k + 3:02d}"]
    WORST = max(WORST, abs(max(G.PX[x][0] for x in d) / hi - 1), abs(min(G.PX[x][1] for x in d) / lo - 1))
for y in (2017, 2018, 2019, 2020):
    WORST = max(WORST, abs(G.PX[max(d for d in G.TDAYS if d[:4] == str(y))][2] / row(K[y][1], "Market price at year end")[0] - 1))
assert WORST < 0.02, WORST

NEW = {"history_vintages": VINT, "prints": PRINTS, "guides": GUIDES, "quarter_words": QW, "dividends": DIVIDENDS, "monthly_sales_not_used": MONTHLY}
SHEETN = {**F, "_doc": "MCD dated facts, 2008-2021, generated by retro/generators/mcd/gen_mcd.py, gen_mcd_2010.py, gen_mcd_2014.py and gen_mcd_2018.py from the filings in 'sources'. Every fact "
                       "counts from its 'published' date. Rules: retro/README.md, 'MCD'.",
          "sources": dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:]))), **{k: F[k] + v for k, v in NEW.items()}}
for k in DATED:
    d = [x["published"] for x in SHEETN[k]]
    assert d == sorted(d) and all(START <= x["published"] <= CUT for x in NEW[k]), (k, "order or range")
out = json.dumps(SHEETN, ensure_ascii=False, indent=1) + "\n"
json.dump({k: sorted(set(v)) for k, v in G.CHECK.items()}, open(os.path.join(SP, "checklist_mcd_2018.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == out
    print("the sheet on disk is identical" if same else "the sheet on disk DIFFERS")
    sys.exit(0 if same else 1)
open(A.out, "w", encoding="utf-8").write(out)
print(f"{A.out}: {len(SOURCES)} sources, {len(SHEETN['history_vintages'])} vintages, {len(SHEETN['prints'])} prints, {len(MONTHLY)} sales updates; Yahoo against the new 10-Ks' prices: worst {WORST * 100:.2f}%")
