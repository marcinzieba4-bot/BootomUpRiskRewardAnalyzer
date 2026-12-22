#!/usr/bin/env python3
"""How far each NOV 2018-2021 judgement call moves the classes: sens_nov.py's machinery on the 209 dates of 2018-2021. No outcome is read.

    python3 retro/generators/nov/sens_nov_2018.py <scratch-out> [--part i/n]          # every n-th variant from the i-th; each part prints its own lines

The derived EPS: last year's operating profit as reported, grown as the outlook says in kroner, plus net financials, less tax, over the latest
quarter's diluted shares.
"""
import os
import sys
from collections import Counter
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sens_nov as M  # noqa: E402
from sens_nov_2014 import eps_of, high, low  # noqa: E402

B = M.B
M.dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(B.trading_days(B.SYMBOL)), M.facts0["prints"])
assert len(M.dates) == 209
OPERATING = {2016: 48432.0, 2017: 48967.0, 2018: 47248.0, 2019: 52483.0, 2020: 54126.0}
DERIVED = [(M.EPS_LINE, M.EPS_LINE + f'''    _g = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy][-1]
    _c, _r = _g["sens_components"], latest["raw"]
    _ni = ({OPERATING!r}[last_fy] * (1 + _c["op_growth_pct"] / 100) + _c["net_financials_m"]) * (1 - _c["tax_pct"] / 100)
    eps_now = round(_ni / (_r["np_m"] / _r["eps_q"]), 4)
''')]


def without_reversal_a_year_ago(f):          # Q1 2020 against a Q1 2019 without the DKK 510M (its COVID-19 stocking has no amount)
    p = next(x for x in f["prints"] if x["quarter"] == "Q1 2020")
    r = p["raw"]
    r["opx_prior_m"] -= 510
    m = lambda s: r[f"opx{s}_m"] / r[f"sales{s}_m"] * 100
    p.update(op_margin_bp=round((m("") - m("_prior")) * 100 + 0.0, 1))


def only_results(f):          # the outlook changes only with a results announcement
    f["guides"] = [g for g in f["guides"] if g["source"] not in ("NN80", "NN86")]


f0, e0, sub, fw = M.facts0, M.engine0, M.sub, M.facts_with
V = [
    ("main", f0, e0, [], None),
    ("current-year EPS derived from the outlook's operating profit, financial and tax figures", f0, e0, DERIVED, None),
    ("FY2015 EPS as reported, with the NNIT gain (13.52)", fw(eps_of(2015, 13.52)), e0, [], None),
    ("the operating margin as reported in every quarter (Q1 2019 with the DKK 510M reversal)", fw(M.reported_margin), e0, [], None),
    ("Q1 2020's operating margin against a year-ago quarter without the reversal", fw(without_reversal_a_year_ago), e0, [], None),
    ("the raised outlooks of 2020-10-08 and 2021-10-29 left for the next announcement", fw(only_results), e0, [], None),
    ("FY2010 EPS without the ZymoGenetics gain (22.75, ÷5)", fw(eps_of(2010, 4.55, 5.0)), e0, [], None),
    ("BASE on the outlook's growth in kroner", fw(M.kroner), e0, [], None),
    ("BASE on the low end of the outlook", fw(low), e0, [], None),
    ("BASE on the high end of the outlook", fw(high), e0, [], None),
    [v for v in M.V if v[0] == "no net buyback in BASE"][0],
    ("a five-year P/E window", f0, e0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")], None),
    ("every data signal at BEAR", f0, sub(e0, M.sig("-9999.0")), [], None),
    ("every data signal at XBULL", f0, sub(e0, M.sig("9999.0")), [], None),
    ("Yahoo's rows with nothing excluded", f0, e0, [], B._load_series(B.SYMBOL)),
]
if __name__ == "__main__":
    i, n = map(int, sys.argv[sys.argv.index("--part") + 1].split("/")) if "--part" in sys.argv else (0, 1)
    todo = V[:1] + V[1:][i::n]
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(M.run, todo, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in todo[1:]:
        r = R[name]
        ch = [d for d in M.dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in M.dates)} tiers")
