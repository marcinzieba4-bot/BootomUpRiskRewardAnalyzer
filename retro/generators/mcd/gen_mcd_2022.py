#!/usr/bin/env python3
"""Extend retro/facts/MCD.json with 2022-2026 (filings public from 2022-01-01 to 2026-12-18), asserting every earlier fact unchanged.

gen_mcd_2018.py is loaded as a module (and loads the three before it): together they regenerate the 2008-2021 sheet from the filings, and the sheet on
disk, less everything published after 2021-12-31, must equal it. The same discipline then holds for the new filings: each figure comes from its own
labelled row, every margin and change is computed, every quotation is asserted word for word in its own filing and written to the verbatim checklist.
The downloads (outside the repository): those of the four earlier docstrings, then

    python3 retro/tools/edgar.py fetch 63908 DIR --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/mcd/gen_mcd_2022.py --filings DIR [--out retro/facts/MCD.json] [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_mcd_2022.json

To rebuild from nothing, run the four earlier generators, then this file. What the batch reads and decides is in retro/README.md, "MCD 2022-2026".
Later dates: a new generator that loads this one the same way (its START, CUT, REL, TENK, CO, DIVQ and THEME).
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
START, CUT = "2022-01-01", "2026-12-18"

# ── the 2008-2021 sheet, regenerated, and the sheet on disk without the later facts ──
with tempfile.TemporaryDirectory() as tmp:
    sys.argv = ["gen_mcd_2018.py", "--filings", SP, "--out", os.path.join(tmp, "MCD.json")]
    spec = importlib.util.spec_from_file_location("gen_mcd_2018", os.path.join(HERE, "gen_mcd_2018.py"))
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
TENK = [(2021, "MC118", P0 + "22-000011"), (2022, "MC124", P0 + "23-000012"), (2023, "MC129", P0 + "24-000072"), (2024, "MC134", P0 + "25-000012"), (2025, "MC139", P0 + "26-000035")]
REL = [("Q4 FY21", "MC117", P0 + "22-000002"), ("Q1 FY22", "MC119", P0 + "22-000013"), ("Q2 FY22", "MC121", P0 + "22-000034"), ("Q3 FY22", "MC122", P0 + "22-000052"),
       ("Q4 FY22", "MC123", P0 + "23-000005"), ("Q1 FY23", "MC125", P0 + "23-000030"), ("Q2 FY23", "MC126", P0 + "23-000073"), ("Q3 FY23", "MC127", P0 + "23-000098"),
       ("Q4 FY23", "MC128", P0 + "24-000029"), ("Q1 FY24", "MC130", P0 + "24-000089"), ("Q2 FY24", "MC131", P0 + "24-000119"), ("Q3 FY24", "MC132", P0 + "24-000152"),
       ("Q4 FY24", "MC133", P0 + "25-000006"), ("Q1 FY25", "MC135", P0 + "25-000021"), ("Q2 FY25", "MC136", P0 + "25-000036"), ("Q3 FY25", "MC137", P0 + "25-000057"),
       ("Q4 FY25", "MC138", P0 + "26-000032"), ("Q1 FY26", "MC140", P0 + "26-000048"), ("Q2 FY26", "MC141", P0 + "26-000067"), ("Q3 FY26", "MC142", P0 + "26-000080")]
for y, sid, acc in TENK:
    K[y] = (src(sid, acc, f"{NAME} FY{y} 10-K", f"history vintage FY{y} ({y - (4 if y == 2021 else 2)}-{y}); segments; the 'why'"), path(acc, "10-K__*.rows.txt"))
for q, sid, acc in REL:
    src(sid, acc, f"{NAME} {q[:2]} 20{q[-2:]} results release and supplemental information (8-K)", f"{q} revenue, margins, comparable sales, EPS; outlook")

# ── no filing of the range that is not cited below carries a dividend rate, a weight-loss drug or a quarterly figure the sheet would need sooner ──
OWN = sorted(glob.glob(os.path.join(SP, "*", P0 + "2[2-6]-*", "*.rows.txt")) + glob.glob(os.path.join(SP, "eightk", "000[01]*-2[2-6]-*", "*.rows.txt")))
FILED_ON = lambda p: G.pub(os.path.basename(os.path.dirname(p)))[0]
RATE = {1.52: "MC122", 1.67: "MC127", 1.77: "MC132", 1.86: "MC138", 1.93: "MC142"}
for rate, sid in RATE.items():
    hits = [p for p in OWN if re.search(rf"dividend to \${rate:.2f} per share", text(p)[0])]
    assert min(map(FILED_ON, hits)) == SOURCES[sid]["published"], (rate, "an earlier filing states the rate")
DRUG = [p for p in OWN if re.search(r"(?i)weight[- ]loss|GLP-?1|semaglutide|obesity drug|anti-obesity", text(p)[0])]
assert min(map(FILED_ON, DRUG)) == SOURCES["MC138"]["published"], "an earlier filing names a weight-loss drug"
DIVIDENDS = []
for (rate, sid), pct in zip(RATE.items(), (10, 10, 6, 5, 4)):
    words = quote(path(next(a for _, s, a in REL if s == sid), "EX-99.1__*.rows.txt"), f"The Company declared a {pct}% increase in its quarterly cash dividend to ${rate:.2f} per share")
    DIVIDENDS.append({"published": SOURCES[sid]["published"], "source": sid, "quarterly": rate, "note": f"${rate:.2f} a quarter ('{words}')"})

# ── the 10-Ks' tables: the statement of income and, in the FY2021 10-K for the last time, the 5-year summary ──
CO_ = r"Company-(?:owned and )?operated"
SALES = rf"Sales by {CO_} restaurants"
AFT = rf"^{SALES} \| \$?[\d,.]+ \| \$?[\d,.]{{5,}} \| \$?[\d,.]{{5,}}$"             # the statement: three plain figures (the MD&A's rows carry growth rates)
RND = lambda y: 0.11 if y < 2024 else 0.61                                           # whole millions from the first quarter of 2024
for y, *_ in TENK:
    sid, p = K[y]
    head = AFT if y > 2021 else rf"^{SALES} \| \$?\d+,\d+\.\d"
    s_ = row(p, SALES + ("" if y > 2021 else r"(?=[ .|$]+\d[\d,]*\.\d)"), 3)
    a3 = lambda x: row(p, x, 3, after=head)
    v = {"sales": s_, "rev": a3("Total revenues"), "other": a3("Other revenues"), "op": a3("Operating income"), "shares": a3("Weighted-average shares outstanding[–-]diluted"),
         "eps": a3("Earnings per (?:common )?share[—–-]diluted")}
    IS[y] = {k: dict(zip((y, y - 1, y - 2), x)) for k, x in v.items()}
    assert all(700 < s < 800 for s in v["shares"]) and all(19000 < r < 28000 for r in v["rev"]), (y, v)
    for z in (y - 1, y - 2):                          # no restatement in the range: a year two 10-Ks print agrees in both
        assert all(abs(IS[y][k][z] - IS[y - 1][k][z]) <= RND(y) for k in ("rev", "op", "sales", "shares")), (y, z, "a restated year needs its encoding")
    cfo, capex, eq = row(p, "Cash provided by operations", 3), row(p, "Capital expenditures", 3), row(p, r"Total shareholders[’'] equity(?: \(deficit\))?", 2)
    debt, rest = row(p, "Total debt obligations", 2), row(p, r"Total", 3, after="^Systemwide restaurants at year end")
    if y == 2021:
        ys = [y - i for i in range(5)]
        g = lambda label, notes=True: dict(zip(ys, row(p, label, 5, after="^FIVE-YEAR SUMMARY", notes=notes)))
        SUMM[y] = {"rev": g("Total revenues"), "eps": g("Earnings-diluted")}
        assert abs(g("Total debt")[y] - debt[0]) < 0.6 and abs(g("Cash provided by operations")[y] - cfo[0]) < 0.6
        assert all(abs(SUMM[y]["rev"][z] - IS[y]["rev"][z]) <= 0.61 for z in IS[y]["rev"]) and all(SUMM[y]["eps"][z] == IS[y]["eps"][z] for z in IS[y]["eps"])
    else:                                             # Item 6 is gone: three years from the statement; older years keep the latest 10-K that reported them
        assert not any(re.search(r"(?i)^(?:\d+|five|six)-year summary", x) for x in text(p)[1]), y
        SUMM[y] = {"rev": IS[y]["rev"], "eps": IS[y]["eps"]}
    SUMM[y].update(cfo={y: cfo[0]}, capex={y: abs(capex[0])}, debt={y: debt[0]}, equity={y: eq[0]}, restaurants={y: rest[0]})
    assert all(SUMM[y]["eps"][z] == SUMM[max(k for k in SUMM if k < y and z in SUMM[k]["eps"])]["eps"][z] for z in list(SUMM[y]["eps"])[1:]), (y, "a restated EPS")
    low = text(p)[0].lower()                          # the live themes and 'cyclical', read on each 10-K's own words
    words = ["cyclical", "offshor", "e-commerce", "ecommerce", "amazon", "streaming", "electric vehicle", "crypto", "bitcoin", "blockchain", "chatgpt"]
    words += [] if y >= 2024 else ["cloud"]
    words += [] if y >= 2023 else ["artificial intelligence", "generative"]
    words += [] if y >= 2025 else ["weight-loss", "weight loss", "glp-1", "obesity"]
    assert not any(w in low for w in words), (y, [w for w in words if w in low])
for y in (2024, 2025):                                # the one 'cloud' is the software its own restaurants run on
    assert text(K[y][1])[0].lower().count("cloud") == 2
    quote(K[y][1], "utilize the latest cloud-based technology to make it easier for")

# ── the company's own EPS and operating margin without one-off items: each year from the latest 10-K that prints it ──
CO = {**N.CO,
      2021: (9.28, 43.4, "$0.48 of income tax benefits from a change in the U.K. tax rate and $0.28 of net strategic gains, mostly from the sale of shares in McDonald's Japan"),
      2022: (10.10, 44.8, "$1.04 of net charges, mostly the sale of the business in Russia less the gain on Dynamic Yield, and $0.73 for the settlement of a tax audit in France"),
      2023: (11.94, 47.1, "$0.38 of charges, for restructuring (Accelerating the Organization) and a software write-off"),
      2024: (11.72, 46.3, "$0.33 of net charges, mostly for restructuring (Accelerating the Organization)"),
      2025: (12.20, 46.9, "$0.25 of net charges, mostly for restructuring (Accelerating the Organization)")}
PRINTED = {**N.PRINTED, 2021: (2019, 2020, 2021)}
assert row(K[2021][1], "Non-GAAP earnings per share-diluted")[:3] == [9.28, 6.05, 7.84] and row(K[2021][1], "Non-GAAP operating margin") == [43.4, 36.7, 42.8]
for y in (2022, 2023, 2024, 2025):
    PRINTED[y] = (y - 1, y)
    assert row(K[y][1], "Non-GAAP earnings per share-diluted")[:2] == [CO[y][0], CO[y - 1][0]], y
    assert row(K[y][1], "Non-GAAP operating margin")[:2] == [CO[y][1], CO[y - 1][1]], y
CO_SRC = lambda z, y: K[max(k for k in PRINTED if k <= y and z in PRINTED[k])][0]

# ── the history vintages ──
IOM, IDL, NEW3, FULL, ECON = N.IOM, N.IDL, N.NEW3, N.FULL, N.N.ECON
co_note = lambda z, sid: f"{z} ${CO[z][0]:.2f}, the company's figure without {CO[z][2]} ({sid}; ${{}} reported)"
AI = {2023: "the artificial intelligence tools we are incorporating into certain aspects of our restaurant operations may not generate the intended efficiencies",
      2024: "the artificial intelligence tools we are incorporating into certain aspects of our business may not generate the intended efficiencies",
      2025: "rapid technological developments, including artificial intelligence (AI)-driven tools, may increase our exposure to existing intellectual property risks"}
VINT = []
for y, *_ in TENK:
    sid, p = K[y]
    ys = [y - 9 + i for i in range(10)]
    latest = lambda z: max(k for k in SUMM if k <= y and z in SUMM[k]["eps"])            # the latest 10-K that reports the year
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
    head = AFT if y > 2021 else rf"^{SALES} \| \$?\d+,\d+\.\d"
    pre, tax = row(p, "Income before provision for income taxes", 3, after=head), row(p, "Provision for income taxes", 3, after=head)
    SG = []
    aft = rf"^Total (?:Company-operated sales and Franchised revenues|Franchised revenues and {CO_} sales):"
    for n in NEW3:
        v = row(p, re.escape(n), 7, after=aft)
        SG.append([FULL.get(n, n), round(v[0] / 1000, 4), v[5]])
    v = row(p, "Total Other revenues", 7)
    SG.append(["Other revenues", round(v[0] / 1000, 4), v[5]])
    tot = row(p, "Total Revenues", 7, after=aft)
    assert abs(sum(s[1] for s in SG) * 1000 - tot[0]) <= 2 and abs(tot[0] - rev) <= 0.51, (y, SG, tot)
    comps = row(p, r"Total(?: Company)?\*{0,2}", 3, after=r"^Comparable sales increases")[0]
    S = SUMM[y]
    interest = row(p, r"Interest expense[–-]net of capitalized interest of [$0-9., and]+(?=\|)", 3)
    fr = quote(p, f"{'Approximately 93' if y == 2021 else 'Approximately 95'}% of the restaurants at year-end {y} were franchised")
    quote(p, "The Company expects operating margin percent to be in the low-to-mid 40% range" if y == 2021 else
          f"The Company expects {y + 1} operating margin percent to be about 45%" if y == 2022 else f"The Company expects {y + 1} operating margin percent to be in the mid-to-high 40% range")
    # GENAI (live 2022-11-30): artificial intelligence is first named in the FY2023 10-K, as a tool of its own and a risk to security or intellectual property, never as a substitute
    ai = f" It names artificial intelligence as a tool and a risk to its systems or property, not as a substitute for its food ('{quote(p, AI[y])}')." if y in AI else ""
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
                 "why": f"A global fast-food franchisor that also runs restaurants itself (the FY{y} 10-K: '{fr}'). The same 10-K "
                        f"says '{quote(p, 'We compete primarily in the IEO segment, which is highly competitive')}' (informal eating out), names '{quote(p, 'online retailers')}' last among its competitors "
                        f"and says '{quote(p, ECON)}'.{ai} It does not say demand is cyclical, and no disruption theme is live for a restaurant company"})

# ── the quarterly prints ──
REPORTED = N.REPORTED
PRINTS, GUIDES = [], []
line = lambda p, *need: next(x.strip().lstrip("•").strip().rstrip(".") for x in text(p)[1] if all(re.search(n, x) for n in need))
net_ = lambda x: "no items" if not x else f"net {'gains' if x < 0 else 'charges'} of ${abs(x):g}M"
for q, sid, acc in REL:
    qn, fy = int(q[1]), 2000 + int(q[-2:])
    whole = fy >= 2024                                                  # figures in whole millions from the first quarter of 2024
    tol, tol3 = (0.61, 2.1) if whole else (0.16, 0.35)
    p1, p2 = path(acc, "EX-99.1__*.rows.txt"), path(acc, "EX-99.2__*.rows.txt")
    g = lambda label, **k: row(p1, label, 4, **k)
    sales, rev = g(SALES), g("TOTAL REVENUES")
    exp, occ, fr = g(rf"{CO_} restaurant expenses"), g("Franchised restaurants[—–-]occupancy expenses"), g("Revenues from franchised restaurants")
    oth = g("Other revenues")
    sh, op = g("Weighted average shares outstanding-diluted"), row(p1, "OPERATING INCOME")[:2]
    e = row(p1, "EARNINGS PER SHARE-DILUTED(?! RECON)")[:2]
    assert row(p1, r"Earnings per share-diluted\*?")[:2] == e, (q, e)   # the key highlights' row agrees with the statement
    cc = row(p1, "Revenues", has=rev[:2])[:4]                           # total revenues: this quarter, a year ago, % change, % change excluding currency
    assert abs(cc[2] - (rev[0] / rev[1] - 1) * 100) < 0.51, (q, cc)
    c = row(p2, "Total(?: Company)?", after=r"^COMPARABLE SALES|^Comparable Sales\*?$")[:2]
    sw = row(p2, "Total(?: Company)?", after=r"^SYSTEMWIDE SALES\*?$")[:2]
    assert re.search(rf"lobal comparable sales [^.%]{{0,60}}{abs(c[0])}%", text(p1)[0]), (q, c)
    seg = []
    for n in NEW3:
        v = row(p2, re.escape(n), 4, after=rf"^Total (?:{CO_} sales and Franchised revenues|Franchised revenues and {CO_} sales)$")
        seg.append([n, round(v[0] / 1000, 4), v[3]])
    v = row(p2, "Total Other revenues", 4)
    assert v[:2] == oth[:2], q
    seg.append(["Other revenues", round(v[0] / 1000, 4), v[3]])
    assert abs(sum(s[1] for s in seg) * 1000 - rev[0]) < tol3, (q, seg)
    raw = {"sales_m": sales[:2], "expenses_m": exp[:2], "franchised_m": fr[:2], "occupancy_m": occ[:2], "revenue_m": rev[:2], "op_income_m": op, "growth_cc": cc[3], "diluted_shares_m": sh[0],
           "other_m": oth[:2]}
    assert all(abs(sales[i] + fr[i] + oth[i] - rev[i]) < (1.1 if whole else 0.15) for i in (0, 1)), q
    prior = KNOWN[(qn, fy - 1)]                                         # the year-ago column equals that quarter's own release, line by line
    for k_ in ("sales_m", "franchised_m", "revenue_m", "op_income_m", "expenses_m", "occupancy_m"):
        was = prior.get("op_income_reported_m", prior["raw"]["op_income_m"][0]) if k_ == "op_income_m" else prior["raw"][k_][0]
        assert abs(was - raw[k_][1]) < tol, (q, k_, was, raw[k_], "a restated year-ago quarter needs its encoding")
    assert REPORTED[(qn, fy - 1)] == e[1] and prior["comps_pct"] == c[1], (q, REPORTED[(qn, fy - 1)], e, prior["comps_pct"], c)
    REPORTED[(qn, fy)] = e[0]
    # EPS without the items: the reconciliation row of every release
    ng = row(p1, "Non-GAAP earnings per share-diluted")[:2] if q == "Q4 FY21" else row(p1, r"Non-GAAP(?= \|)", 8)[4:6]
    assert ng[1] == prior["eps_q"], (q, ng, prior["eps_q"])
    items = row(p2, r"Impairment and other (?:strategic )?charges \(gains\), net")[:2]
    if ng[0] == e[0]:
        note = f"${e[0]:.2f} is the release's figure both ways; the year-ago quarter without its items, ${e[1]:.2f} reported"
    else:
        s_ = [m for m in re.findall(r"Excluding (?:(?!\. [A-Z•]|•).)*?diluted earnings per share(?: for the quarter)? was \$\d+\.\d\d", text(p1)[0]) if m.endswith(f"${ng[0]:.2f}")]
        note = f"'{quote(p1, s_[0])}'" if s_ else f"the release's 'Non-GAAP' row, ${ng[0]:.2f}"
        note += f"; ${e[0]:.2f} reported; " + (f"the year-ago quarter without its items, ${e[1]:.2f} reported" if ng[1] != e[1] else "the year-ago quarter as reported")
    # the operating margin without the items, from the figure the releases print for the quarter: a margin in Q1 2022, an operating income from Q2 2022
    extra = {"op_income_reported_m": op[0]}
    if q == "Q4 FY21":                                                  # growth rates only, no figure: as reported, the items named
        extra, opn = {}, f"impairment and strategic items are inside it as reported ({net_(items[0])} in this quarter, {net_(items[1])} a year earlier)"
    else:
        if q == "Q1 FY22":
            ngo = [round(o + i, 1) for o, i in zip(op, items)]
            assert row(p2, "Non-GAAP operating margin") == [43.1, 41.9] == [round(o / r * 100, 1) for o, r in zip(ngo, rev)]
        else:
            ngo = row(p2, "Non-GAAP operating income", 4)[:2] if qn == 1 else row(p2, "Non-GAAP operating income")[:2]
            assert all(abs(o + i - n) < (1.6 if whole else 0.25) for o, i, n in zip(op, items, ngo)), (q, op, items, ngo)
            if qn == 1:
                assert row(p2, "Non-GAAP operating margin") == [round(o / r * 100, 1) for o, r in zip(ngo, rev)], q
        raw["op_income_m"] = ngo
        opn = f"without the items the release lists ({net_(items[0])} in this quarter, {net_(items[1])} a year earlier), from its non-GAAP {'operating margin' if q == 'Q1 FY22' else 'operating income'}; {op[0] / rev[0] * 100:.2f}% reported"
        op = ngo
    if q in ("Q2 FY22", "Q3 FY22", "Q4 FY22"):
        find(p2, r"restaurants in Russia were treated as permanently closed starting April 1, 2022 and therefore excluded from the calculations?")
        extra["comps_note"] = "the latest quarter leaves out Russia, whose restaurants the release counts as permanently closed from April 1, 2022"
    CAP = r"(?:(?:During the quarter, |During the year, |Additionally, |Additionally, during the quarter, )the Company repurchased [\d.]+ million shares of stock for \$[\d.,]+ [mb]illion)"
    P = {"quarter": q, "q": qn, "fy": fy, "published": SOURCES[sid]["published"], "source": sid, "release_time": SOURCES[sid]["filed"],
         "release": f"quarter ended {['March 31', 'June 30', 'September 30', 'December 31'][qn - 1]}, {fy}",
         "raw": raw, **extra, "revenue_b": round(rev[0] / 1000, 4), "revenue_pct": round((rev[0] / rev[1] - 1) * 100, 1) + 0.0, "revenue_cc": cc[3], "comps_pct": c[0], "comps_prior": c[1],
         "systemwide_pct": sw[0], "systemwide_cc": sw[1], "restaurant_margin": r2((1 - exp[0] / sales[0]) * 100), "restaurant_margin_bp": bp(1 - exp[1] / sales[1], 1 - exp[0] / sales[0]),
         "franchised_margin": r2((1 - occ[0] / fr[0]) * 100), "op_margin": r2(op[0] / rev[0] * 100), "op_margin_bp": bp(op[1] / rev[1], op[0] / rev[0]), "op_margin_note": opn,
         "eps_q": ng[0], "eps_q_prior": ng[1], "eps_note": note, "diluted_shares_m": sh[0], "segments": seg, "impairment_and_other_m": items,
         "cash_return_text": find(p2, CAP), "next_print": f"Q{qn % 4 + 1} {fy + (qn == 4)} results (usually in {G.MON[qn]} {fy + (qn >= 3)})"}
    # the outlook: what new restaurants add, overhead and the operating margin; no EPS, revenue or Systemwide sales figure
    gfy = fy + (qn == 4)
    assert not re.search(r"specific guidance on (?:diluted )?earnings per share", text(p1)[0] + text(p2)[0]), q
    out_ = [x for x in text(p2)[1] if re.match(r"•[^|]*(?:he Company expects)", x)]
    assert not any(re.search(r"(?i)earnings per share|total revenues|comparable sales (?:growth )?(?:to|of)", x) for x in out_), (q, "an outlook on a new measure needs its encoding")
    ws = [quote(p2, line(p2, r"expects net restaurant unit expansion will contribute", str(gfy))), quote(p2, line(p2, rf"expects full year {gfy} [Ss]elling, general")),
          quote(p2, line(p2, r"The Company expects (?:\d{4} )?operating margin (?:percent )?to be"))]
    guide = {"fy": gfy, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{q} release", "words": "; ".join(f"'{w}'" for w in ws)}
    if gfy == 2023:                                                     # 'about 45%': a level in numbers, the guided margin step; from Q2 the figure without the restructuring charges
        m = re.search(r"adjusted operating margin is expected to be about (\d\d)%$", ws[2]) or re.search(r"operating margin percent to be about (\d\d)%$", ws[2])
        guide.update(op_margin_guide_pct=[float(m.group(1))] * 2, margin_quote=m.group(0), margin_note="without the restructuring charges" if "adjusted" in m.group(0) else "no charge named")
    else:
        assert not re.search(r"about \d\d(?:\.\d)?%|\d\d(?:\.\d)?% to \d\d", ws[2]), (q, ws[2], "a margin figure needs its encoding")
    GUIDES.append(guide)
    if qn == 4:                                                         # the full year joins the history until the 10-K
        y = fy
        R4, S4, O4, E4 = g("TOTAL REVENUES", nth=1), g("Weighted average shares outstanding-diluted", nth=1), row(p1, "OPERATING INCOME", nth=1)[0], row(p1, "EARNINGS PER SHARE-DILUTED(?! RECON)", nth=1)
        qs = [KNOWN[(i, y)] for i in (1, 2, 3)] + [P]                   # the year is the sum of its four quarters
        assert abs(sum(x["raw"]["revenue_m"][0] for x in qs) - R4[0]) < tol3 and abs(sum(x.get("op_income_reported_m", x["raw"]["op_income_m"][0]) for x in qs) - O4) < tol3, q
        pr, tx, i4 = (row(p1, x, nth=1) for x in ("Income before provision for income taxes", "Provision for income taxes", "Interest expense"))
        yc = row(p2, "Total(?: Company)?", after=r"^COMPARABLE SALES|^Comparable Sales\*?$")[2]
        cnt = row(p2, "Systemwide restaurants", 3)
        co, com, what = CO[y]
        full = row(p1, "Non-GAAP earnings per share-diluted")[4:6] if q == "Q4 FY21" else row(p1, r"Non-GAAP(?= \|)", 8, nth=1)[4:6]
        assert full == [co, CO[y - 1][0]] and row(p2, "Non-GAAP operating margin") == [com, CO[y - 1][1]], (q, full)
        P["fy_actual"] = {"fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": co, "eps_reported": E4[0], "revenue_usd_b": round(R4[0] / 1000, 4), "diluted_shares_m": S4[0],
                          "normalization_note": co_note(y, sid).format(f"{E4[0]:.2f}"), "op_margin": com,
                          "op_margin_note": f"FY{y % 100:02d} operating margin without those items, as the company states it ({sid}); {O4 / R4[0] * 100:.2f}% as reported", "sales_growth": r2((R4[0] / R4[1] - 1) * 100),
                          "comps_pct": yc, "restaurants": f"{cnt[0]:,.0f} restaurants", "tax_rate": round(tx[0] / pr[0], 4), "tax_note": f"FY{y % 100:02d} provision over income before taxes", "net_interest_b": round(i4[0] / 1000, 4)}
        fa = P["fy_actual"]
        h = next(x for x in VINT if x["fy_label"] == f"FY{y % 100:02d}")            # and the 10-K repeats it
        assert h["eps_normalized"][str(y)] == co and h["eps_reported"][str(y)] == E4[0] and h["diluted_shares_m"][str(y)] == S4[0] and abs(h["revenue_usd_b"][str(y)] - R4[0] / 1000) < 0.00051, q
        assert h["prev_fy_comps"] == yc and h["prev_fy_op_margin"] == com, (q, h["prev_fy_comps"], yc)
        # the Q4 2021 release counts five restaurants more than the 10-K
        assert h["prev_fy_restaurants"] == fa["restaurants"] or (y, fa["restaurants"], h["prev_fy_restaurants"]) == (2021, "40,036 restaurants", "40,031 restaurants"), q
        assert abs(h["tax_rate"] - fa["tax_rate"]) < 0.0003 and abs(h["net_interest_b"] - fa["net_interest_b"]) < 0.0011, q
    PRINTS.append(P)
    KNOWN[(qn, fy)] = P

# ── the exit from Russia: the 8-K of May 16, 2022 updates the 2022 outlook and sizes the charge of the quarter under way ──
src("MC120", P0 + "22-000020", f"{NAME} release on the exit from Russia (8-K)", "2022 outlook updated; the charge expected in Q2 FY22")
pr_ = path(P0 + "22-000020", "EX-99.1__*.rows.txt")
GUIDES.append({"fy": 2022, "published": SOURCES["MC120"]["published"], "source": "MC120", "doc": "release of May 16, 2022",
               "words": "; ".join(f"'{quote(pr_, w)}'" for w in (
                   "The Company reaffirms its prior 2022 Outlook with the following updates",
                   "The Company expects operating margin to be in the 40% range as a result of the charge for Russia. Excluding impairment and other strategic charges, the Company expects adjusted operating margin to be in the mid-40% range",
                   "the Company expects to record a charge, which is primarily non-cash, of approximately $1.2-1.4 billion to write off its net investment in the market and recognize significant foreign currency translation losses previously recorded in shareholders’ equity"))})
GUIDES.sort(key=lambda x: (x["published"], x["fy"]))

# ── GLP1 (live 2023-08-08): on the watch list from the first filing that names a weight-loss drug, the Q4 2025 release; the FY2025 10-K repeats the sentence ──
HEAD = "If we do not anticipate and address industry trends and evolving consumer preferences and effectively execute our pricing, promotional and marketing plans, our business could suffer"
THEME = []
for sid, p, doc in (("MC138", path(P0 + "26-000032", "EX-99.2__*.rows.txt"), "Q4 FY25 release"), ("MC139", K[2025][1], "FY2025 10-K")):
    quote(p, HEAD)
    THEME.append({"published": SOURCES[sid]["published"], "source": sid, "kind": "glp1_company_acknowledged", "theme": "GLP1", "doc": doc, "heading": HEAD,
                  "risk_quote": quote(p, "health, environmental and other scientific studies and practices (such as changes to dietary guidelines or use of weight-loss medications), continuously evolve and may have "
                                         "contradictory implications, drive popular opinion, litigation and regulation, and alter consumer behavior")})

# ── Yahoo against the last market price a 10-K's summary prints ──
WORST = abs(G.PX[max(d for d in G.TDAYS if d[:4] == "2021")][2] / row(K[2021][1], "Market price at year end")[0] - 1)
assert WORST < 0.0001, WORST

NEW = {"history_vintages": VINT, "prints": PRINTS, "guides": GUIDES, "quarter_words": [], "dividends": DIVIDENDS, "monthly_sales_not_used": []}
SHEETN = {**F, "_doc": "MCD dated facts, 2008-2026, generated by retro/generators/mcd/gen_mcd.py, gen_mcd_2010.py, gen_mcd_2014.py, gen_mcd_2018.py and gen_mcd_2022.py from the filings in "
                       "'sources'. Every fact counts from its 'published' date. Rules: retro/README.md, 'MCD'.",
          "sources": dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:]))), **{k: F[k] + v for k, v in NEW.items()}, "theme_events": THEME}
for k in DATED:
    d = [x["published"] for x in SHEETN[k]]
    assert d == sorted(d) and all(START <= x["published"] <= CUT for x in NEW[k]), (k, "order or range")
out = json.dumps(SHEETN, ensure_ascii=False, indent=1) + "\n"
json.dump({k: sorted(set(v)) for k, v in G.CHECK.items()}, open(os.path.join(SP, "checklist_mcd_2022.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == out
    print("the sheet on disk is identical" if same else "the sheet on disk DIFFERS")
    sys.exit(0 if same else 1)
open(A.out, "w", encoding="utf-8").write(out)
print(f"{A.out}: {len(SOURCES)} sources, {len(SHEETN['history_vintages'])} vintages, {len(SHEETN['prints'])} prints; Yahoo against the FY2021 10-K's year-end price: {WORST * 100:.3f}%")
