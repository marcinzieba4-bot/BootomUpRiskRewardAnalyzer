#!/usr/bin/env python3
"""How far each MRVL 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. The machinery is sens_mrvl.py's and sens_mrvl_2010.py's.

    python3 retro/generators/mrvl/sens_mrvl_2014.py SCRATCH [PART PARTS]     # PART of PARTS runs every PARTS-th variant (the main case always)
"""
import os
import sys
from collections import Counter
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sens_mrvl_2010 as N  # noqa: E402

M, B, facts0, engine0, facts_with, sub, eps_years, rederive = N.M, N.B, N.facts0, N.engine0, N.facts_with, N.sub, N.eps_years, N.rederive
M.dates = dates = B.weekly_dates("2014-01-06", "2017-12-31", sorted(M.raw), facts0["prints"])
assert len(dates) == 208
NON_GAAP = {**N.NON_GAAP, 2014: 1.02, 2015: 1.15, 2016: 0.37, 2017: 0.63}      # as the Q4 releases print them
# derived: the loss without the 10-K's litigation $751.4M, restructuring $63.5M, payment $15.4M and surety bond $11.4M; the profit without its two items
D16, D17 = round((-811.4 + 751.4 + 63.5 + 15.4 + 11.4) / 510.945, 2), round((43.994 + 105.2 + 68.0) / 517.513, 2)
assert (D16, D17) == (0.06, 0.42)
by = lambda f, q: next(p for p in f["prints"] if p["quarter"] == q)


def net_eps(f):
    """FY2013-FY2015 at net income per share in the FY2017 10-K too."""
    h = next(h for h in f["history_vintages"] if h["fy_label"] == "FY17")
    h["eps_normalized"].update({"2013": 0.54, "2014": 0.63, "2015": 0.84})


def no_cmu(f):
    """The litigation accrual of $394M out of the preliminary Q2 FY16 (cost of goods sold), and the settlement out of Q2 FY17's year-ago operating expenses."""
    p = by(f, "Q2 FY16")
    for x in ("gross_profit_k", "op_income_k"):
        p["raw"][x] += 394000
    inv = p["raw"]["inventory_k"]
    p["raw"]["inventory_k"] = 1
    rederive(p)
    p["raw"]["inventory_k"], p["inventory_gap_pp"] = inv, None
    p = by(f, "Q2 FY17")
    p["raw"]["sga_prior_k"] -= 654667
    p["raw"]["op_income_prior_k"] += 654667
    rederive(p)


def rebase(f, source, prior, only=None):
    """A guide's year-ago quarter replaced."""
    for g in f["guides"]:
        if g["source"] == source and (only is None or g["published"] == only):
            g["prior_sales_k"] = prior
            g["yoy_pct"] = [round((x / prior - 1) * 100 + 0.0, 1) for x in g["level_k"]]


eps_q = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
eps_q["Q4 FY14"] = 0.19
QS = list(eps_q)
TTM = {q: round(sum(eps_q[x] for x in QS[QS.index(q) - 3:QS.index(q) + 1]), 2) for q in QS[QS.index("Q3 FY14"):]}
TTM["Q4 FY17"], TTM["Q1 FY18"], TTM["Q2 FY18"] = round(-.03 + .11 + .15 - .15, 2), round(.11 + .15 - .15 + .19, 2), round(.15 - .15 + .19 + .26, 2)      # from continuing operations, as the FY2017 10-K recasts them
TTM_PAIR = [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = max({TTM!r}[latest['quarter']], 0) or eps_hist[last_fy]\n")]
SIG_PAIR = [('assert engine.count(INVENTORY_NOW) == 1, "the inventory signal moved"', "assert engine.count(INVENTORY_NOW) <= 1")]
drop = lambda ids: (lambda f: f.update(guides=[g for g in f["guides"] if g["source"] not in ids]))
inv_bull = [("engine = engine.replace(INVENTORY_NOW, INVENTORY_NONE)", 'engine = engine.replace(INVENTORY_NOW, "-9.0")')]
V = [
    ("main", facts0, engine0, [], None),
    ("FY2016 at a derived $0.06 without its listed items", facts_with(lambda f: eps_years(f, {2016: D16})), engine0, [], None),
    ("FY2017 at a derived $0.42 without its two listed items", facts_with(lambda f: eps_years(f, {2017: D17})), engine0, [], None),
    ("FY2017 kept at its reported $0.09", facts_with(lambda f: eps_years(f, {2017: 0.09})), engine0, [], None),
    ("FY2016 and FY2017 both at their derived figures", facts_with(lambda f: eps_years(f, {2016: D16, 2017: D17})), engine0, [], None),
    ("FY2007 at a derived $0.09", facts_with(lambda f: eps_years(f, {2007: 0.09})), engine0, [], None),
    ("the company's non-GAAP EPS for FY2007-FY2017", facts_with(lambda f: eps_years(f, NON_GAAP)), engine0, [], None),
    ("FY2013-FY2015 at net income per share, not continuing operations", facts_with(net_eps), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS while positive", facts0, engine0, TTM_PAIR, None),
    ("FY2005 out of the history and the window", facts_with(lambda f: M.start(f, 2006)), engine0, [], None),
    ("the history from FY2010, without FY2006 and FY2009", facts_with(lambda f: M.start(f, 2010)), engine0, [("    if min(reported(h)) > 2005:", "    if engine.count(HISTORY_START):")], None),
    ("a three-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 3) and")], None),
    ("no numeric guide on any date", facts_with(M.no_numbers), engine0, [], None),
    ("the estimate of 2017-11-20 left out", facts_with(drop({"MV103"})), engine0, [], None),
    ("the Q4 FY17 guide against the quarter as recast later ($602.5M)", facts_with(lambda f: rebase(f, "MV97", 602513)), engine0, [], None),
    ("the Q1 FY18 guide against the year-ago quarter's own release to the print", facts_with(lambda f: rebase(f, "MV99", 540822)), engine0, [], None),
    ("the litigation charges out of Q2 FY16 and out of Q2 FY17's year-ago quarter", facts_with(no_cmu), engine0, [], None),
    ("the two later figures of a quarter (Q4 FY14, Q3 FY16) left out", facts_with(lambda f: f.update(print_revisions=[x for x in f["print_revisions"] if x["published"] < "2014"])), engine0, [], None),
    ("the unpublished inventories of the preliminary Q2 FY16 read as BULL", facts0, engine0, inv_bull, None),
    ("no net buyback in BASE", facts0, sub(engine0, M.BB), [], None),
    ("BULL and XBULL growth at BASE's rate", facts0, sub(engine0, M.LOW), [], None),
    ("XBULL growth at BULL's rate", facts0, sub(engine0, N.XB), [], None),
    ("rule T from FY2001", *M.RT0[:3], None),
    ("rule T from FY2002", *M.RT1[:3], None),
    ("every data signal at BEAR", facts0, sub(engine0, M.sig(-999999.0)), SIG_PAIR, None),
    ("every data signal at XBULL", facts0, sub(engine0, M.sig(999999.0)), SIG_PAIR, None),
]
if __name__ == "__main__":
    part, parts = (int(x) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (0, 1)
    todo = [V[0]] + V[1:][part::parts]
    print("last four quarters' EPS:", TTM)
    with Pool(min(4 if parts == 1 else 1, os.cpu_count() or 1)) as pool:
        R = dict(pool.imap_unordered(M.run, todo, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in todo[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; {sum(r[d][1] != base[d][1] for d in dates)} tiers")
