#!/usr/bin/env python3
"""Extend retro/facts/MCD.json with 2010-2013 (filings public from 2010-01-01 to 2013-12-31), asserting every earlier fact unchanged.

gen_mcd.py is loaded as a module: it regenerates the 2008-2009 sheet from the filings, and the sheet on disk, less everything published after
2009-12-31, must equal it. The same discipline then holds for the new filings: each figure comes from its own labelled row, every margin and change is
computed, every quotation is asserted word for word in its own filing and written to the verbatim checklist. The downloads (outside the
repository): those of gen_mcd.py's docstring, then

    python3 retro/tools/edgar.py fetch 63908 DIR --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-K 10-Q

    python3 -I retro/generators/mcd/gen_mcd_2010.py --filings DIR [--out retro/facts/MCD.json] [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_mcd_2010.json

To rebuild from nothing, run gen_mcd.py, then this file. What the batch reads and decides is in retro/README.md, "MCD 2010-2013".
A later range: a new generator that loads this one the same way (its START, CUT, REL, TENK, DIV and QW).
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
START, CUT = "2010-01-01", "2013-12-31"

# ── the 2008-2009 sheet, regenerated, and the sheet on disk without the later facts ──
with tempfile.TemporaryDirectory() as tmp:
    sys.argv = ["gen_mcd.py", "--filings", SP, "--out", os.path.join(tmp, "MCD.json")]
    spec = importlib.util.spec_from_file_location("gen_mcd", os.path.join(HERE, "gen_mcd.py"))
    G = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(G)
F = json.loads(G.out)
disk = json.load(open(SHEET, encoding="utf-8"))
DATED = ("history_vintages", "prints", "guides", "quarter_words", "dividends", "monthly_sales_not_used")
for k in DATED:
    assert [x for x in disk[k] if x["published"] < START] == F[k], (k, "an earlier fact differs")
assert {s: v for s, v in disk["sources"].items() if v["published"] < START} == F["sources"], "an earlier source differs"
assert all(disk[k] == F[k] for k in ("ticker", "rule_t", "splits", "split_note", "events", "company_names")), "rule T, a split, an event or a name differs"
G.CUT = CUT                                           # gen_mcd.py's pub() refuses a filing dated after it
G.CHECK.clear()
row, quote, find, path, text, src, r2, bp, NAME = G.row, G.quote, G.find, G.path, G.text, G.src, G.r2, G.bp, G.NAME
K, IS, SUMM, EX, SOURCES = G.K, G.IS, G.SUMM, G.EX, G.SOURCES

# ── sources ──
TENK = [(2009, "MC32", "0001193125-10-042025"), (2010, "MC38", "0001193125-11-046701"), (2011, "MC45", "0001193125-12-077317"), (2012, "MC52", "0000063908-13-000010")]
REL = [("Q4 FY09", "MC31", "0001193125-10-010248"), ("Q1 FY10", "MC33", "0001193125-10-088322"), ("Q2 FY10", "MC34", "0001193125-10-164515"),
       ("Q3 FY10", "MC36", "0001193125-10-233166"), ("Q4 FY10", "MC37", "0001193125-11-012490"), ("Q1 FY11", "MC39", "0001193125-11-104518"),
       ("Q2 FY11", "MC41", "0001193125-11-194229"), ("Q3 FY11", "MC43", "0001193125-11-276724"), ("Q4 FY11", "MC44", "0001193125-12-021090"),
       ("Q1 FY12", "MC46", "0001193125-12-171876"), ("Q2 FY12", "MC48", "0001193125-12-309785"), ("Q3 FY12", "MC50", "0000063908-12-000041"),
       ("Q4 FY12", "MC51", "0000063908-13-000006"), ("Q1 FY13", "MC53", "0000063908-13-000017"), ("Q2 FY13", "MC54", "0000063908-13-000049"),
       ("Q3 FY13", "MC56", "0000063908-13-000073")]
for y, sid, acc in TENK:
    K[y] = (src(sid, acc, f"{NAME} FY{y} 10-K", f"history vintage FY{y} ({y - 5}-{y}); segments; the 'why'"), path(acc, "10-K__*.rows.txt"))
for q, sid, acc in REL:
    src(sid, acc, f"{NAME} {q[:2]} 20{q[-2:]} results release and supplemental information (8-K)", f"{q} revenue, margins, comparable sales, EPS; outlook")
DIVIDENDS = []
for sid, acc, q_, a_ in (("MC35", "0001193125-10-215983", 0.61, "2.44"), ("MC42", "0000063908-11-000067", 0.70, "2.80"),
                         ("MC49", "0000063908-12-000032", 0.77, "3.08"), ("MC55", "0000063908-13-000069", 0.81, "3.24")):
    note = f"${q_:.2f} a quarter"
    words = find(path(acc, "EX-99*.rows.txt"), rf"\${q_:.2f} per share [–—-] the equivalent of \${re.escape(a_)} annually")
    assert abs(q_ * 4 - float(a_)) < 0.001
    src(sid, acc, f"{NAME} dividend release (8-K)", note)
    DIVIDENDS.append({"published": SOURCES[sid]["published"], "source": sid, "quarterly": q_, "note": f"{note} ('{words}')"})

# ── the 10-Ks' tables: the 6-year summary and the statement of income ──
AFT = r"^Sales by Company-operated restaurants \| \$?\d+,\d+\.\d"
for y, *_ in TENK:
    sid, p = K[y]
    v = {"sales": row(p, "Sales by Company-operated restaurants" + r"(?=[ .|$]+\d[\d,]*\.\d)", 3), "rev": row(p, "Total revenues", 3, after=AFT),
         "cost": [sum(c) for c in zip(*(row(p, x, 3, after=AFT) for x in ("Food & paper", "Payroll & employee benefits", "Occupancy & other operating expenses")))],
         "op": row(p, "Operating income", 3, after=AFT), "shares": row(p, "Weighted-average shares outstanding[–-]diluted", 3, after=AFT)}
    IS[y] = {k: dict(zip((y, y - 1, y - 2), x)) for k, x in v.items()}
    assert all(1000 < s < 1300 for s in v["shares"]) and all(22000 < r < 28000 for r in v["rev"]), (y, v)
    for z in (y - 1, y - 2):                          # no year is restated between 10-Ks in this range (2007's restated basis is the FY2007 10-K's)
        assert all(abs(IS[y][k][z] - IS[z][k][z]) < 0.11 for k in ("rev", "op", "sales", "shares")), (y, z, "a restated year needs its encoding")
    ys = [y - i for i in range(6)]
    g = lambda label: dict(zip(ys, row(p, label, 6, after="^6-Year Summary$", notes=True)))
    SUMM[y] = {"rev": g("Total revenues"), "eps": g("Income from continuing operations[–-]diluted"), "cfo": g("Cash provided by operations"), "capex": g("Capital expenditures"),
               "debt": g("Total debt"), "equity": g("Total shareholders[’'] equity"), "restaurants": g("Total Systemwide restaurants")}
    assert all(abs(SUMM[y]["rev"][z] - IS[y]["rev"][z]) <= 0.51 for z in IS[y]["rev"]), y
    assert all(SUMM[y]["eps"][z] == SUMM[max(k for k in SUMM if k < y and z in SUMM[k]["eps"])]["eps"][z] for z in ys[1:]), (y, "a restated EPS")
    low = text(p)[0].lower()                          # no theme of taxonomy_eras.json that is live by 2013 is read into a 10-K, and none calls demand cyclical
    assert "cyclical" not in low and "cloud" not in low and "offshor" not in low, y

# ── the history vintages ──
v = row(K[2009][1], r"Continuing operations", 7, has=[4.11], notes=True)          # the FY2009 10-K's table '2007 Excluding Latam Transaction'
assert v[:5] == [4.11, 3.76, 1.93, -1.30, 3.23] and "2007ExcludingLatamTransaction" in text(K[2009][1])[0]
assert not any(re.search(r"Excluding ?Latam", text(K[y][1])[0]) for y in (2010, 2011, 2012))      # the later 10-Ks print no such table
EX07 = K[2009][0]
quote(K[2009][1], "$0.09 per share after tax gain on the sale of the Company’s minority ownership interest in Pret A Manger")
quote(K[2009][1], "$0.08 per share after tax income primarily due to the resolution of certain liabilities retained in connection with the 2007 Latam transaction")
quote(K[2009][1], "$0.05 per share after tax gain on the sale of the Company’s minority ownership interest in Redbox")
quote(K[2010][1], "$29.1 million ($24.6 million after tax or $0.02 per share) primarily related to the Company’s share of restaurant closing costs in McDonald’s Japan")
ITEMS = {2008: "with a $0.09 gain on the sale of the interest in Pret A Manger that no published figure leaves out",
         2009: "with $0.08 of income from settled liabilities of the Latam transaction and a $0.05 gain on the sale of the interest in Redbox that no published figure leaves out",
         2010: "with a $0.02 net charge, mostly restaurant closings in Japan, that no published figure leaves out"}
SEG = ("U.S.", "Europe", "APMEA", "Other Countries & Corporate")
WHYQ = {2009: ("Franchisees operated 81% of the restaurants at year-end 2009.", None), 2010: ("About 80% of the restaurants at year-end 2010 were franchised.", None),
        2011: ("Over 80% of the restaurants at year-end 2011 were franchised.", None),
        2012: ("Over 80% of the restaurants at year-end 2012 were franchised.", "Our results of operations are substantially affected by economic conditions, both globally and in local markets")}
VINT = []
for y, *_ in TENK:
    sid, p = K[y]
    ys = [y - 9 + i for i in range(10)]
    latest = lambda z: max(k for k in SUMM if k <= y and z in SUMM[k]["eps"])            # the latest 10-K whose summary has the year
    eps, eps_src, reported, shares, sh_src = {}, {}, {}, {}, {}
    for z in ys:
        s = latest(z)
        reported[z] = SUMM[s]["eps"][z]
        eps[z], eps_src[z] = (EX[z]["eps"], EX[z]["eps_source"]) if z in EX else (3.23, EX07) if z == 2007 else (reported[z], K[s][0])
        w = min(z + 2, y)
        shares[z], sh_src[z] = IS[w]["shares"][z], K[w][0]
    notes = [f"{z} ${EX[z]['eps']:.2f}, the company's figure without {'its special items' if z == 2001 else 'charges'} ({EX[z]['eps_source']}; ${reported[z]:.2f} reported)" for z in ys if z in EX]
    notes.append(f"2007 $3.23, {G.LATAM} ({EX07})")
    notes += [f"{z} ${eps[z]:.2f} as reported ({K[latest(z)][0]}), {t}" for z, t in ITEMS.items() if z in ys]
    op, rev = IS[y]["op"][y], IS[y]["rev"][y]
    pre, tax = row(p, "Income (?:from continuing operations )?before provision for income taxes", 3, after=AFT), row(p, "Provision for income taxes", 3, after=AFT)
    SG = []
    for n in SEG:
        v = row(p, re.escape(n), 7, after="^Total revenues:")
        SG.append([G.FULL.get(n, n), round(v[0] / 1000, 4), v[5]])
    tot = row(p, "Total", 7, after="^Total revenues:")
    assert abs(sum(s[1] for s in SG) * 1000 - tot[0]) <= 2 and abs(tot[0] - rev) <= 0.51, (y, SG, tot)
    comps = row(p, "Total", 3 if y < 2011 else 6, has=[{2009: 3.8, 2010: 5.0, 2011: 5.6, 2012: 3.1}[y]])[0]
    S = SUMM[y]
    interest = row(p, r"Interest expense[–-]net of capitalized interest of [$0-9., and]+(?=\|)", 3)
    share, second = WHYQ[y]
    quote(p, "highly fragmented and competitive")
    local = f"says '{quote(p, second)}'" if second else f"says '{quote(p, 'Unfavorable conditions can depress sales in a given market')}'"
    VINT.append({"published": SOURCES[sid]["published"], "published_note": f"FY{y} 10-K, {SOURCES[sid]['filed']}", "fy_label": f"FY{y % 100:02d}",
                 "sources": list(dict.fromkeys([sid] + [*eps_src.values(), *sh_src.values()])), "company": NAME, "exchange": "NYSE", "business_line": "quick-service restaurants, franchised and company-operated",
                 "eps_normalized": {str(z): v for z, v in eps.items()}, "eps_sources": {str(z): v for z, v in eps_src.items()}, "eps_reported": {str(z): v for z, v in reported.items()},
                 "revenue_usd_b": {str(z): round(SUMM[latest(z)]["rev"][z] / 1000, 6) for z in ys}, "diluted_shares_m": {str(z): v for z, v in shares.items()},
                 "shares_sources": {str(z): v for z, v in sh_src.items()},
                 "normalization": "diluted EPS from continuing operations, each year from the latest 10-K that reports it; " + "; ".join(notes),
                 "prev_fy_op_margin": r2(op / rev * 100), "prev_fy_op_margin_note": f"FY{y % 100:02d} operating income over total revenues ({sid})",
                 "prev_fy_sales_growth": r2((S["rev"][y] / S["rev"][y - 1] - 1) * 100), "prev_fy_comps": comps, "prev_fy_restaurants": f"{S['restaurants'][y]:,.0f} restaurants",
                 "tax_rate": round(tax[0] / pre[0], 4), "tax_note": f"FY{y % 100:02d} provision over income {'from continuing operations ' if y == 2009 else ''}before taxes ({sid})",
                 "net_interest_b": round(interest[0] / 1000, 4), "net_interest_note": f"FY{y % 100:02d} interest expense ({sid})",
                 "groups": SG, "groups_basis": f"FY{y % 100:02d} total revenues by segment, growth excluding currency translation",
                 "debt_b": r2(S["debt"][y] / 1000), "equity_b": r2(S["equity"][y] / 1000), "fcf_b": round((S["cfo"][y] - S["capex"][y]) / 1000, 3), "fcf_label": f"FY{y % 100:02d}",
                 "fcf_note": "cash provided by operations less capital expenditures",
                 "why": f"A global fast-food franchisor that also runs restaurants itself (the FY{y} 10-K: '{quote(p, share)}'). The same 10-K calls its market 'highly fragmented and "
                        f"competitive' and {local}. It does not say demand is cyclical, and no disruption theme is live for a restaurant company"})

# ── the quarterly prints ──
R_ = "Returned ${} billion to shareholders through share repurchases and dividends"
D_ = "Returned ${} billion to shareholders through dividends and share repurchases"
CASH = {"Q4 FY09": "Return of $5.1 billion to shareholders through shares repurchased and dividends paid", "Q1 FY10": R_.format("1.0"), "Q2 FY10": R_.format("1.6"), "Q3 FY10": R_.format("1.4"),
        "Q4 FY10": "Return of $5.1 billion to shareholders through share repurchases and dividends paid", "Q1 FY11": R_.format("2.0"), "Q2 FY11": R_.format("1.4"), "Q3 FY11": R_.format("1.5"),
        "Q4 FY11": R_.format("6.0"), "Q1 FY12": R_.format("1.5"), "Q2 FY12": R_.format("1.6"), "Q3 FY12": R_.format("1.3"), "Q4 FY12": D_.format("5.5"), "Q1 FY13": D_.format("1.1"),
        "Q2 FY13": D_.format("1.2"), "Q3 FY13": D_.format("1.3")}
FX = "'Foreign currency translation had {}'"
LAT = "primarily {}related to the resolution of certain liabilities retained in connection with the 2007 Latin America developmental license transaction"
EPSN = {"Q4 FY09": "'including an $0.08 per share benefit primarily due to the resolution of certain liabilities retained in connection with the 2007 Latin America developmental license transaction. "
                   "Currency translation also benefited earnings by $0.07 per share'",
        "Q1 FY10": "the quarter includes a '$0.03 per share after tax charge related to restaurant closings in Japan', the year-ago quarter a '$0.04 per share after tax gain on the sale of the "
                   "Company’s minority ownership interest in Redbox Automated Retail, LLC'; '2010 results include a positive $0.05 per share impact due to the effect of foreign currency translation'",
        "Q2 FY10": FX.format("no impact on 2010 diluted earnings per share for the quarter"), "Q3 FY10": FX.format("a negative impact of $0.03 on 2010 diluted earnings per share for the quarter"),
        "Q4 FY10": "'$0.01 per share after tax income in 2010 and $0.08 per share after tax income in 2009 of Impairment and other charges (credits), net'; "
                   + FX.format("a negative impact of $0.02 on 2010 diluted earnings per share for the quarter"),
        "Q1 FY11": FX.format("a positive impact of $0.03 on 2011 diluted earnings per share for the quarter") + "; the year-ago quarter carried $0.03 per share of restaurant closing costs in Japan",
        "Q2 FY11": FX.format("a positive impact of $0.10 on 2011 diluted earnings per share for the quarter"), "Q3 FY11": FX.format("a positive impact of $0.08 on 2011 diluted earnings per share for the quarter"),
        "Q4 FY11": FX.format("no impact on 2011 diluted earnings per share for the quarter"), "Q1 FY12": FX.format("a negative impact of $0.01 on diluted earnings per share for the quarter"),
        "Q2 FY12": "'including $0.07 per share of negative currency impact'", "Q3 FY12": "'including $0.08 per share of negative currency impact'",
        "Q4 FY12": "", "Q1 FY13": FX.format("a negative impact of $0.01 on diluted earnings per share for the quarter"),
        "Q2 FY13": FX.format("a negative impact of $0.02 on diluted earnings per share for both the quarter and six months ended June 30, 2013"), "Q3 FY13": ""}
# the outlook's own sentence on the year's or the quarter's results as a whole, where it has one: words, shown and never used as a guide
WHOLE = {"Q2 FY12": "the Company currently expects the full year 2012 constant currency operating income growth rate will be at or somewhat below the 6-7% long-term operating income growth target",
         "Q2 FY13": "the Company expects our results for the remainder of the year to remain challenged",
         "Q3 FY13": "for the fourth quarter, the Company expects our global comparable sales performance to be in-line with recent quarterly trends while restaurant margin percentages are expected to decline at a level relatively similar to our first quarter results"}
PRINTS, GUIDES = [], []
KNOWN = {(p["q"], p["fy"]): p for p in F["prints"]}
for q, sid, acc in REL:
    qn, fy = int(q[1]), 2000 + int(q[-2:])
    p1, p2 = path(acc, "EX-99.1__*.rows.txt"), path(acc, "EX-99.2__*.rows.txt")
    g = lambda label, **k: row(p1, label, 4, **k)
    sales, rev = g("Sales by Company-operated restaurants"), g("TOTAL REVENUES")
    exp, occ, fr = g("Company-operated restaurant expenses"), g("Franchised restaurants[—–-]occupancy expenses"), g("Revenues from franchised restaurants")
    sh, op = g("Weighted average shares outstanding-diluted"), g("OPERATING INCOME")[:2]
    e = g("EARNINGS PER SHARE-DILUTED")[:2]
    hd = row(p1, r"Earnings per share-diluted\*")                       # the key highlights' row agrees with the statement
    assert hd[:2] == e, (q, hd, e)
    cc = row(p2, "Total", 4, has=rev[:2])                               # total revenues: this quarter, a year ago, % change, % change excluding currency
    assert abs(cc[2] - (rev[0] / rev[1] - 1) * 100) < 0.51, (q, cc)
    c = row(p2, "Total comparable sales|Total", after="^COMPARABLE SALES")[2:4]
    sw = row(p2, "Total", after="^SYSTEMWIDE SALES$")[2:4]
    m = re.search(r"Global comparable sales (increased|increase of|decreased) (\d\.\d)%", text(p1)[0].split("Fourth Quarter Highlights")[-1] if qn == 4 else text(p1)[0])
    if qn != 4:                                                         # the headline's figure (a Q4 release headlines the year first)
        assert m and float(m.group(2)) * (-1 if m.group(1) == "decreased" else 1) == c[0], (q, c, m and m.group(0))
    else:
        assert re.search(rf"Global comparable sales (?:increased|increase of) {c[0]}%", text(p1)[0]), (q, c)
    seg = []
    for n in ("U.S.", "Europe", "APMEA", "Other Countries & Corporate"):
        v = row(p2, re.escape(n) + r"\*{0,2}", 4, after=r"^Total revenues$")
        seg.append([n, round(v[0] / 1000, 4), v[3]])
    assert abs(sum(s[1] for s in seg) * 1000 - rev[0]) < 0.35, (q, seg)
    raw = {"sales_m": sales[:2], "expenses_m": exp[:2], "franchised_m": fr[:2], "occupancy_m": occ[:2], "revenue_m": rev[:2], "op_income_m": op, "growth_cc": cc[3], "diluted_shares_m": sh[0]}
    assert abs(sales[0] + fr[0] - rev[0]) < 0.15 and abs(sales[1] + fr[1] - rev[1]) < 0.15, q
    prior = KNOWN[(qn, fy - 1)]                                         # the year-ago column equals that quarter's own release, line by line
    for k_ in ("sales_m", "franchised_m", "revenue_m", "op_income_m", "expenses_m", "occupancy_m"):
        assert abs(prior["raw"][k_][0] - raw[k_][1]) < 0.11, (q, k_, prior["raw"][k_], raw[k_], "a restated year-ago quarter needs its encoding")
    assert prior["eps_q"] == e[1] and prior["comps_pct"] == c[1], (q, prior["eps_q"], e, prior["comps_pct"], c)
    opn = ""
    if q in ("Q4 FY09", "Q1 FY10", "Q4 FY10", "Q1 FY11"):               # impairment and other charges (credits) inside operating income, no figure without them printed
        v = row(p1, r"Impairment and other charges \(credits\), net")
        this, ago = (0.0, v[0]) if q == "Q1 FY11" else (v[0], v[1])     # Q1 2011 has no charge: its own cell is empty
        f_ = lambda x: f"a net {'credit' if x < 0 else 'charge'} of ${abs(x):.1f}M"
        opn = f"impairment and other items are inside it as reported ({f_(this) if this else 'none in the quarter'}, {f_(ago)} a year earlier)"
    note = EPSN[q]
    for w in re.findall(r"'([^']+)'", note):
        quote(p1, w)
    if q == "Q1 FY11":
        quote(p2, "$0.03 per share related to the Company’s share of strategic restaurant closing costs in Japan")
    P = {"quarter": q, "q": qn, "fy": fy, "published": SOURCES[sid]["published"], "source": sid, "release_time": SOURCES[sid]["filed"],
         "release": f"quarter ended {['March 31', 'June 30', 'September 30', 'December 31'][qn - 1]}, {fy}",
         "raw": raw, "revenue_b": round(rev[0] / 1000, 4), "revenue_pct": round((rev[0] / rev[1] - 1) * 100, 1) + 0.0, "revenue_cc": cc[3], "comps_pct": c[0], "comps_prior": c[1],
         "systemwide_pct": sw[0], "systemwide_cc": sw[1], "restaurant_margin": r2((1 - exp[0] / sales[0]) * 100), "restaurant_margin_bp": bp(1 - exp[1] / sales[1], 1 - exp[0] / sales[0]),
         "franchised_margin": r2((1 - occ[0] / fr[0]) * 100), "op_margin": r2(op[0] / rev[0] * 100), "op_margin_bp": bp(op[1] / rev[1], op[0] / rev[0]), "op_margin_note": opn,
         "eps_q": e[0], "eps_q_prior": e[1], "eps_note": note, "diluted_shares_m": sh[0], "segments": seg,
         "cash_return_text": quote(p1, CASH[q]), "next_print": f"Q{qn % 4 + 1} {fy + (qn == 4)} results (due in {G.MON[qn]} {fy + (qn >= 3)})"}
    NOFIG = "the Company does not provide specific guidance on earnings per share"
    quote(p2, NOFIG)
    unit = find(p2, r"The Company expects net restaurant additions to add (?:nearly |approximately )?[\d.]+(?:(?: to |-)[\d.]+)? percentage points to \d{4} Systemwide sales growth \(in constant currencies\)")
    sga = find(p2, r"The Company expects full-year \d{4} selling, general (?:&|and) administrative expenses to [^.]*?in constant currencies")
    gfy = fy + (qn == 4)
    assert str(gfy) in unit and str(gfy) in sga
    words = f"'{unit}'; '{sga}'" + (f"; '{quote(p2, WHOLE[q])}'" if q in WHOLE else "")
    GUIDES.append({"fy": gfy, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{q} release", "words": words, "no_figure": NOFIG})
    if qn == 4:                                                         # the full year joins the history until the 10-K
        y = fy
        R4, S4, O4, E4 = g("TOTAL REVENUES", nth=1), g("Weighted average shares outstanding-diluted", nth=1), g("OPERATING INCOME", nth=1)[0], g("EARNINGS PER SHARE-DILUTED", nth=1)
        qs = [KNOWN[(i, y)] for i in (1, 2, 3)] + [P]                   # the year is the sum of its four quarters
        assert abs(sum(x["raw"]["revenue_m"][0] for x in qs) - R4[0]) < 0.25 and abs(sum(x["raw"]["op_income_m"][0] for x in qs) - O4) < 0.25, q
        pr, tx, i4 = g("Income before provision for income taxes", nth=1), g("Provision for income taxes", nth=1), g("Interest expense", nth=1)
        yc = row(p2, "Total comparable sales|Total", after="^COMPARABLE SALES")[4]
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
i09 = "$0.08 per share after tax income primarily due to the resolution of certain liabilities retained in connection with the 2007 Latin America developmental license transaction"
quote(path(REL[0][2], "EX-99.1__*.rows.txt"), i09)
quote(path(REL[0][2], "EX-99.1__*.rows.txt"), "$0.05 per share after tax gain related to the sale of the Company’s minority interest in Redbox Automated Retail, LLC")
quote(path(REL[4][2], "EX-99.1__*.rows.txt"), "$0.02 per share after tax charge in 2010 of Impairment and other charges (credits), net primarily related to restaurant closings in Japan")

# ── words on the current quarter's earnings per share in the monthly sales releases (text only; dropped once that quarter is reported) ──
QW = []
for sid, acc, qq, month, words in (
        ("MC57", "0001193125-10-277446", "Q4 FY10", "November 2010", "currency translation is expected to negatively impact fourth quarter earnings by $0.01 to $0.02 per share"),
        ("MC40", "0000063908-11-000047", "Q2 FY11", "May 2011", "currency translation is now expected to benefit second quarter earnings per share by $0.09 to $0.10"),
        ("MC47", "0001193125-12-266884", "Q2 FY12", "May 2012", "foreign currency translation is estimated to negatively impact second quarter earnings per share by $0.07-$0.09")):
    p = path(acc, "EX-99*.rows.txt")
    src(sid, acc, f"{NAME} {month} sales release (8-K)", f"words on {qq} earnings")
    QW.append({"quarter": qq, "q": int(qq[1]), "fy": 2000 + int(qq[-2:]), "published": SOURCES[sid]["published"], "source": sid, "doc": f"{month} sales release", "words": f"'{quote(p, words)}'"})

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
assert [m["month"] for m in MONTHLY] == ["January", "February", "April", "May", "July", "August", "October", "November"] * 4, [m["month"] for m in MONTHLY]

# ── Yahoo's highs and lows against the 10-Ks' quarterly price tables ──
WORST = 0
for y, *_ in TENK:
    for k, n in enumerate(("First", "Second", "Third", "Fourth")):
        hi, lo = row(K[y][1], n, after="^Quarter:")[:2]
        d = [x for x in G.TDAYS if f"{y}-{3 * k + 1:02d}" <= x[:7] <= f"{y}-{3 * k + 3:02d}"]
        WORST = max(WORST, abs(max(G.PX[x][0] for x in d) / hi - 1), abs(min(G.PX[x][1] for x in d) / lo - 1))
assert WORST < 0.02, WORST

NEW = {"history_vintages": VINT, "prints": PRINTS, "guides": GUIDES, "quarter_words": QW, "dividends": DIVIDENDS, "monthly_sales_not_used": MONTHLY}
SHEETN = {**F, "_doc": "MCD dated facts, 2008-2013, generated by retro/generators/mcd/gen_mcd.py and gen_mcd_2010.py from the filings in 'sources'. Every fact counts from its 'published' date. Rules: retro/README.md, 'MCD'.",
          "sources": dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:]))), **{k: F[k] + v for k, v in NEW.items()}}
for k in DATED:
    d = [x["published"] for x in SHEETN[k]]
    assert d == sorted(d) and all(START <= x["published"] <= CUT for x in NEW[k]), (k, "order or range")
out = json.dumps(SHEETN, ensure_ascii=False, indent=1) + "\n"
json.dump({k: sorted(set(v)) for k, v in G.CHECK.items()}, open(os.path.join(SP, "checklist_mcd_2010.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == out
    print("the sheet on disk is identical" if same else "the sheet on disk DIFFERS")
    sys.exit(0 if same else 1)
open(A.out, "w", encoding="utf-8").write(out)
print(f"{A.out}: {len(SOURCES)} sources, {len(SHEETN['history_vintages'])} vintages, {len(SHEETN['prints'])} prints, {len(MONTHLY)} new monthly releases; Yahoo against the new 10-Ks' quarterly highs and lows: worst {WORST * 100:.2f}%")
