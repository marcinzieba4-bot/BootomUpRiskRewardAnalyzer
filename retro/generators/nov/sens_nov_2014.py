#!/usr/bin/env python3
"""How far each NOV 2014-2017 judgement call moves the classes: sens_nov.py's machinery on the 209 dates of 2014-2017. No outcome is read.

    python3 retro/generators/nov/sens_nov_2014.py <scratch-out> [--part i/n]          # every n-th variant from the i-th; each part prints its own lines

The derived EPS: last year's operating profit (2015 on the outlook's own base, without the NNIT gain and the DKK 449M out-licensing income),
grown as the outlook says in kroner, plus net financials, less tax, over the latest quarter's diluted shares. The 2015 outlook includes the
tax-free NNIT gain from 2015-04-30, so DKK 2,376M is taken off the result there.
"""
import os
import sys
from collections import Counter
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sens_nov as M  # noqa: E402

B = M.B
M.dates = B.weekly_dates("2014-01-01", "2017-12-31", sorted(B.trading_days(B.SYMBOL)), M.facts0["prints"])
assert len(M.dates) == 209
OPERATING = {2012: 29474.0, 2013: 31493.0, 2014: 34492.0, 2015: 49444.0 - 2376 - 449, 2016: 48432.0}
DERIVED = [(M.EPS_LINE, M.EPS_LINE + f'''    _g = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy][-1]
    _c, _r = _g["sens_components"], latest["raw"]
    _sh = _r["np_m"] / (3.79 if latest["quarter"] == "Q1 2015" else _r["eps_q"] / ratio(latest["published"]))
    _ni = ({OPERATING!r}[last_fy] * (1 + _c["op_growth_pct"] / 100) + _c["net_financials_m"]) * (1 - _c["tax_pct"] / 100)
    eps_now = round((_ni - (2376 if cur_fy == 2015 and _g["published"] >= "2015-04-30" else 0)) / _sh, 4)
''')]


def eps_of(year, value, pre=1.0):
    """One year's EPS replaced everywhere; 'value' on the DKK 0.20 basis, times 'pre' where the fact was published before the 2014 split."""
    def fn(f):
        for v in f["history_vintages"]:
            if str(year) in v["eps_normalized"]:
                v["eps_normalized"][str(year)] = round(value * (pre if v["eps_published"][str(year)] < "2014-01-02" else 1.0), 4)
        for p in f["prints"]:
            if p.get("fy_actual", {}).get("fy") == year:
                p["fy_actual"]["eps_normalized"] = round(value * (pre if p["published"] < "2014-01-02" else 1.0), 4)
    return fn


def without_exit_cost(f):
    for p in f["prints"]:
        if p["quarter"] == "Q3 2014":
            r = p["raw"]
            r["opx_m"] += 600
            m = lambda s: r[f"opx{s}_m"] / r[f"sales{s}_m"] * 100
            p.update(op_margin=round(m(""), 2), op_margin_bp=round((m("") - m("_prior")) * 100 + 0.0, 1))


low = lambda f: [g.update(sales_lc=[g["sales_lc"][0]] * 2) for g in f["guides"]]
high = lambda f: [g.update(sales_lc=[g["sales_lc"][1]] * 2) for g in f["guides"]]
f0, e0, sub, fw = M.facts0, M.engine0, M.sub, M.facts_with
BUY = [v for v in M.V if v[0] == "no net buyback in BASE"][0]
V = [
    ("main", f0, e0, [], None),
    ("current-year EPS derived from the outlook's operating profit, financial and tax figures", f0, e0, DERIVED, None),
    ("FY2015 EPS as reported, with the NNIT gain (13.52)", fw(eps_of(2015, 13.52)), e0, [], None),
    ("the operating margin as reported in every quarter", fw(M.reported_margin), e0, [], None),
    ("Q3 2014's operating margin without the DKK 600M exit cost", fw(without_exit_cost), e0, [], None),
    ("FY2010 EPS without the ZymoGenetics gain (22.75, ÷5)", fw(eps_of(2010, 4.55, 5.0)), e0, [], None),
    ("FY2007 EPS at the stated +25% net profit without Dako and AERx (12.67, ÷5)", fw(eps_of(2007, 2.534, 5.0)), e0, [], None),
    ("BASE on the outlook's growth in kroner", fw(M.kroner), e0, [], None),
    ("BASE on the low end of the outlook", fw(low), e0, [], None),
    ("BASE on the high end of the outlook", fw(high), e0, [], None),
    BUY,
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
