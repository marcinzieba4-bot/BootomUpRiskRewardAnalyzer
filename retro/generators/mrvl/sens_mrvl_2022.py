#!/usr/bin/env python3
"""How far each MRVL 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. The machinery is sens_mrvl.py's and sens_mrvl_2010.py's.

    python3 retro/generators/mrvl/sens_mrvl_2022.py SCRATCH [PART PARTS]     # PART of PARTS runs every PARTS-th variant (the main case always)
"""
import os
import sys
from collections import Counter
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sens_mrvl_2010 as N  # noqa: E402

M, B, facts0, engine0, facts_with, sub, eps_years, rederive = N.M, N.B, N.facts0, N.engine0, N.facts_with, N.sub, N.eps_years, N.rederive
M.dates = dates = B.weekly_dates("2022-01-03", "2026-12-18", sorted(M.raw), facts0["prints"])
assert len(dates) == 259
NON_GAAP = {**N.NON_GAAP, 2014: 1.02, 2015: 1.15, 2016: 0.37, 2017: 0.63, 2018: 1.19, 2019: 1.19, 2020: 0.66, 2021: 0.92, 2022: 1.57, 2023: 2.12, 2024: 1.51, 2025: 1.57, 2026: 2.84}      # as the Q4 releases print them
D16, D17, D18, D19 = 0.06, 0.46, 1.01, 0.32                                          # derived in sens_mrvl_2018.py
D23 = round((-163.5 + 100.0 + 21.6 + 213.6) / 851.4, 2)                              # without the settlement, restructuring and the remeasured deferred taxes
D26, D26T = round((2670.1 - 1830.4) / 869.7, 2), round((2670.1 - 1830.4 * 0.79) / 869.7, 2)      # without the gain, before tax and after 21%
assert (D23, D26, D26T) == (0.20, 0.97, 1.41)
eps_q = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
QS = list(eps_q)
TTM = {q: round(sum(eps_q[x] for x in QS[QS.index(q) - 3:QS.index(q) + 1]), 2) for q in QS[QS.index("Q3 FY22"):]}
TTX = {q: round(v - (2.20 - 0.08 if QS.index("Q3 FY26") <= QS.index(q) <= QS.index("Q2 FY27") else 0), 2) for q, v in TTM.items()}      # Q3 FY26 at $0.08: its income less the gain
assert round((1901.3 - 1830.4) / 863.7, 2) == 0.08
run = lambda t: [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = max({t!r}[latest['quarter']], 0) or eps_hist[last_fy]\n")]
drop = lambda ids: (lambda f: f.update(guides=[g for g in f["guides"] if g["source"] not in ids]))
V = [
    ("main", facts0, engine0, [], None),
    ("FY2026 kept at its reported $3.07", facts_with(lambda f: eps_years(f, {2026: 3.07})), engine0, [], None),
    ("FY2026 at a derived $0.97 without the gain, before tax", facts_with(lambda f: eps_years(f, {2026: D26})), engine0, [], None),
    ("FY2026 at a derived $1.41 without the gain after 21% tax", facts_with(lambda f: eps_years(f, {2026: D26T})), engine0, [], None),
    ("FY2023 at a derived $0.20 without its three listed items", facts_with(lambda f: eps_years(f, {2023: D23})), engine0, [], None),
    ("FY2020 kept at its reported $2.34", facts_with(lambda f: eps_years(f, {2020: 2.34})), engine0, [], None),
    ("FY2016 and FY2017 both at their derived figures", facts_with(lambda f: eps_years(f, {2016: D16, 2017: D17})), engine0, [], None),
    ("FY2019 at a derived $0.32 without its listed items", facts_with(lambda f: eps_years(f, {2019: D19})), engine0, [], None),
    ("FY2018 at net income per share, $1.02", facts_with(lambda f: eps_years(f, {2018: 1.02})), engine0, [], None),
    ("the company's non-GAAP EPS for FY2007-FY2026", facts_with(lambda f: eps_years(f, NON_GAAP)), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS while positive", facts0, engine0, run(TTM), None),
    ("the last four quarters' EPS while positive, without the gain", facts0, engine0, run(TTX), None),
    ("a three-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 3) and")], None),
    ("the current year's own days out of the window", facts0, engine0, [("    window = [d for d in window if fy(d) not in excluded]\n", "    window = [d for d in window if fy(d) not in excluded and fy(d) != cur_fy]\n")], None),
    ("no numeric guide on any date", facts_with(M.no_numbers), engine0, [], None),
    ("the ranges given between releases left out", facts_with(drop({"MV147", "MV163", "MV177"})), engine0, [], None),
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
    print("last four quarters' EPS:", TTM, "| without the gain:", TTX)
    with Pool(min(4 if parts == 1 else 1, os.cpu_count() or 1)) as pool:
        R = dict(pool.imap_unordered(M.run, todo, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in todo[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; {sum(r[d][1] != base[d][1] for d in dates)} tiers")
