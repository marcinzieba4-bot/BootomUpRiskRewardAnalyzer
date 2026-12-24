#!/usr/bin/env python3
"""How far each MRVL 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. The machinery is sens_mrvl.py's and sens_mrvl_2010.py's.

    python3 retro/generators/mrvl/sens_mrvl_2018.py SCRATCH [PART PARTS]     # PART of PARTS runs every PARTS-th variant (the main case always)
"""
import os
import sys
from collections import Counter
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sens_mrvl_2010 as N  # noqa: E402

M, B, facts0, engine0, facts_with, sub, eps_years, rederive = N.M, N.B, N.facts0, N.engine0, N.facts_with, N.sub, N.eps_years, N.rederive
M.dates = dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(M.raw), facts0["prints"])
assert len(dates) == 209
NON_GAAP = {**N.NON_GAAP, 2014: 1.02, 2015: 1.15, 2016: 0.37, 2017: 0.63, 2018: 1.19, 2019: 1.19, 2020: 0.66, 2021: 0.92}      # as the Q4 releases print them
D16 = round((-811.4 + 751.4 + 63.5 + 15.4 + 11.4) / 510.945, 2)                      # derived as in sens_mrvl_2014.py
D17 = round((74.821 + 96.801 + 68.0) / 517.513, 2)                                   # its two listed items out, as recast
D18 = round((433.142 + 74.385 + 5.250) / 509.667, 2)
D19 = round((-179.094 + 750.885 - 198.095 - 183.319) / 591.232, 2)                   # the release's special items but stock compensation and amortization, before their tax
assert (D16, D17, D18, D19) == (0.06, 0.46, 1.01, 0.32)


def before_recast(f):
    """FY2014 and FY2015 as the FY2017 10-K prints them, before the FY2018 10-K takes more businesses out."""
    old = next(h for h in f["history_vintages"] if h["fy_label"] == "FY17")["eps_normalized"]
    for h in f["history_vintages"]:
        if h["published"] > "2018":
            h["eps_normalized"].update({y: old[y] for y in ("2014", "2015")})


eps_q = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
eps_q.update({"Q4 FY17": -0.13, "Q1 FY18": 0.20, "Q2 FY18": 0.26})                    # from continuing operations, as the releases of fiscal 2018 and 2019 recast them
QS = list(eps_q)
TTM = {q: round(sum(eps_q[x] for x in QS[QS.index(q) - 3:QS.index(q) + 1]), 2) for q in QS[QS.index("Q3 FY18"):]}
TTM_PAIR = [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = max({TTM!r}[latest['quarter']], 0) or eps_hist[last_fy]\n")]
drop = lambda ids: (lambda f: f.update(guides=[g for g in f["guides"] if g["source"] not in ids]))
V = [
    ("main", facts0, engine0, [], None),
    ("FY2019 at a derived $0.32 without its listed items", facts_with(lambda f: eps_years(f, {2019: D19})), engine0, [], None),
    ("FY2020 kept at its reported $2.34", facts_with(lambda f: eps_years(f, {2020: 2.34})), engine0, [], None),
    ("FY2017 at a derived $0.46 without its two listed items", facts_with(lambda f: eps_years(f, {2017: D17})), engine0, [], None),
    ("FY2016 and FY2017 both at their derived figures", facts_with(lambda f: eps_years(f, {2016: D16, 2017: D17})), engine0, [], None),
    ("FY2018 at a derived $1.01 without its settlement and restructuring", facts_with(lambda f: eps_years(f, {2018: D18})), engine0, [], None),
    ("FY2018 at net income per share, $1.02", facts_with(lambda f: eps_years(f, {2018: 1.02})), engine0, [], None),
    ("FY2014 and FY2015 as before the FY2018 10-K's recast", facts_with(before_recast), engine0, [], None),
    ("the company's non-GAAP EPS for FY2007-FY2021", facts_with(lambda f: eps_years(f, NON_GAAP)), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS while positive", facts0, engine0, TTM_PAIR, None),
    ("the history from FY2010, without FY2009", facts_with(lambda f: M.start(f, 2010)), engine0, [], None),
    ("the history from FY2013", facts_with(lambda f: M.start(f, 2013)), engine0, [], None),
    ("a three-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 3) and")], None),
    ("no numeric guide on any date", facts_with(M.no_numbers), engine0, [], None),
    ("the ranges given between releases left out", facts_with(drop({"MV113", "MV124", "MV131", "MV137"})), engine0, [], None),
    ("the ranges that first hold Cavium or Inphi left out", facts_with(drop({"MV110", "MV112", "MV113", "MV136", "MV137", "MV138", "MV140"})), engine0, [], None),
    ("no net buyback (share issues included) in BASE", facts0, sub(engine0, M.BB), [], None),
    ("BULL and XBULL growth at BASE's rate", facts0, sub(engine0, M.LOW), [], None),
    ("XBULL growth at BULL's rate", facts0, sub(engine0, N.XB), [], None),
    ("rule T from FY2001", *M.RT0[:3], None),
    ("rule T from FY2002", *M.RT1[:3], None),
    ("every data signal at BEAR", facts0, sub(engine0, M.sig(-999999.0)), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, M.sig(999999.0)), [], None),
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
