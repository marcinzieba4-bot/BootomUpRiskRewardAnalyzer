#!/usr/bin/env python3
"""How far each NOV 2010-2013 judgement call moves the classes: sens_nov.py's machinery on the 209 dates of 2010-2013. No outcome is read.

    python3 retro/generators/nov/sens_nov_2010.py <scratch-out>

FY2010's EPS without the ZymoGenetics gain: the company states no such EPS. Its adjusted payout ratio does imply a net profit: DKK 5,700M of
dividend at 42.8% is DKK 13,318M, over 585.477M diluted shares.
"""
import os
import sys
from collections import Counter
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sens_nov as M  # noqa: E402

B = M.B
M.dates = B.weekly_dates("2010-01-01", "2013-12-31", sorted(B.trading_days(B.SYMBOL)), M.facts0["prints"])
assert len(M.dates) == 209
OPERATING = {2008: 12373.0, 2009: 14933.0, 2010: 18891.0, 2011: 22374.0, 2012: 29474.0}      # as reported (the annual reports' summaries)
DERIVED = [(M.EPS_LINE, M.EPS_LINE + f'''    _c = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy][-1]["sens_components"]
    eps_now = round(({OPERATING!r}[last_fy] * (1 + _c["op_growth_pct"] / 100) + _c["net_financials_m"]) * (1 - _c["tax_pct"] / 100)
                    / (latest["raw"]["np_m"] / latest["raw"]["eps_q"]), 4)
''')]


def eps_2010(f):
    e = round(5700 / 0.428 / 585.477, 2)
    for v in f["history_vintages"]:
        if "2010" in v["eps_normalized"]:
            v["eps_normalized"]["2010"] = e
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == 2010:
            p["fy_actual"]["eps_normalized"] = e


low = lambda f: [g.update(sales_lc=[g["sales_lc"][0]] * 2) for g in f["guides"]]
high = lambda f: [g.update(sales_lc=[g["sales_lc"][1]] * 2) for g in f["guides"]]
f0, e0, sub, fw = M.facts0, M.engine0, M.sub, M.facts_with
BUY = [v for v in M.V if v[0] == "no net buyback in BASE"][0]
V = [
    ("main", f0, e0, [], None),
    ("current-year EPS derived from the outlook's operating profit, financial and tax figures", f0, e0, DERIVED, None),
    ("FY2010 EPS without the ZymoGenetics gain (22.75)", fw(eps_2010), e0, [], None),
    ("FY2007 EPS at the stated +25% net profit without Dako and AERx (12.67)", fw(M.eps_2007), e0, [], None),
    ("BASE on the outlook's growth in kroner", fw(M.kroner), e0, [], None),
    ("BASE on the low end of the outlook", fw(low), e0, [], None),
    ("BASE on the high end of the outlook", fw(high), e0, [], None),
    BUY,
    ("a five-year P/E window", f0, e0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")], None),
    ("every data signal at BEAR", f0, sub(e0, M.sig("-9999.0")), [], None),
    ("every data signal at XBULL", f0, sub(e0, M.sig("9999.0")), [], None),
    ("Yahoo's rows from 2001-04-05 with nothing excluded", f0, e0, [], B._load_series(B.SYMBOL)),
]
if __name__ == "__main__":
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(M.run, V, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in M.dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in M.dates)} tiers")
