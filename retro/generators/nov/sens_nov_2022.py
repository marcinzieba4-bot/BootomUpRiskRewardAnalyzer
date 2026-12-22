#!/usr/bin/env python3
"""How far each NOV 2022-2026 judgement call moves the classes: sens_nov.py's machinery on the 259 dates of 2022-2026. No outcome is read.

    python3 retro/generators/nov/sens_nov_2022.py <scratch-out> [--part i/n]          # every n-th variant from the i-th; each part prints its own lines

The derived EPS: last year's operating profit (2025's without the 340B reversal, the base of the adjusted 2026 outlook), grown as the outlook
says in kroner, plus net financials, less tax, over the last full year's diluted shares on the as-of basis.
"""
import os
import sys
from collections import Counter
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sens_nov as M  # noqa: E402
from sens_nov_2014 import eps_of, high, low  # noqa: E402

B = M.B
M.dates = B.weekly_dates("2022-01-01", "2026-12-18", sorted(B.trading_days(B.SYMBOL)), M.facts0["prints"])
assert len(M.dates) == 259
OPERATING = {2020: 54126.0, 2021: 58644.0, 2022: 74809.0, 2023: 102574.0, 2024: 128339.0, 2025: 127658.0 - 2649.0}
DERIVED = [(M.EPS_LINE, M.EPS_LINE + f'''    _c = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy][-1]["sens_components"]
    _ni = ({OPERATING!r}[last_fy] * (1 + _c["op_growth_pct"] / 100) + _c["net_financials_m"]) * (1 - _c["tax_pct"] / 100)
    eps_now = round(_ni / h["diluted_shares_m"][str(last_fy)], 4)
''')]
# the figures as reported behind the company's adjusted ones of 2026: (sales, gross profit, operating profit, obesity and diabetes, the other segment), quarter and year-ago
REPORTED = {"Q1 2026": ((96823, 83225, 59618, 91362, 5461), (78087, 65197, 38791, 73468, 4619)),
            "Q2 2026": ((78488, 61388, 27061, 73581, 4907), (76857, 64011, 33449, 71938, 4919)),
            "Q3 2026": ((79195, 60958, 23011, 73691, 5504), (74976, 57072, 23682, 70255, 4721))}


def rates(p):
    r = p["raw"]
    m = lambda k, s: r[f"{k}{s}_m"] / r[f"sales{s}_m"] * 100
    p.update(sales_b=round(r["sales_m"] / 1000, 4), sales_pct=B.pct(r["sales_prior_m"], r["sales_m"]), dc_pct=B.pct(r["dc_prior_m"], r["dc_m"]), bio_pct=B.pct(r["bio_prior_m"], r["bio_m"]),
             gross_margin=round(m("gp", ""), 2), op_margin=round(m("opx", ""), 2), gross_margin_bp=round((m("gp", "") - m("gp", "_prior")) * 100 + 0.0, 1),
             op_margin_bp=round((m("opx", "") - m("opx", "_prior")) * 100 + 0.0, 1))


def as_reported(f):
    for p in f["prints"]:
        if p["quarter"] in REPORTED:
            for s, v in zip(("_m", "_prior_m"), REPORTED[p["quarter"]]):
                p["raw"].update({k + s: float(x) for k, x in zip(("sales", "gp", "opx", "dc", "bio"), v)})
                assert p["raw"]["op" + s] == v[2]
            rates(p)


def raw_change(quarter, **d):
    def fn(f):
        p = next(x for x in f["prints"] if x["quarter"] == quarter)
        for k, x in d.items():
            p["raw"][k] += x
        rates(p)
    return fn


def only_results(f):          # the outlook changes only with a results announcement
    f["guides"] = [g for g in f["guides"] if g["source"] not in ("NN95", "NN99", "NN109", "NN111")]


def many(*fns):
    def fn(f):
        for x in fns:
            x(f)
    return fn


f0, e0, sub, fw = M.facts0, M.engine0, M.sub, M.facts_with
no_costs = raw_change("Q3 2026", opx_prior_m=9000.0)
V = [
    ("main", f0, e0, [], None),
    ("current-year EPS derived from the outlook's operating profit, financial and tax figures", f0, e0, DERIVED, None),
    ("a five-year P/E window", f0, e0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")], None),
    ("FY2024 and FY2025 EPS as the company adjusts them (24.77, 26.17)", fw(many(eps_of(2024, 24.77), eps_of(2025, 26.17))), e0, [], None),
    ("Q3 2026's operating margin against a year-ago quarter without the DKK 9 billion", fw(no_costs), e0, [], None),
    ("Q3 2025's operating margin as reported, with the DKK 9 billion", fw(raw_change("Q3 2025", opx_m=-9000.0)), e0, [], None),
    ("Q3 2025's gross margin without its DKK 3 billion", fw(raw_change("Q3 2025", gp_m=3000.0)), e0, [], None),
    ("Q2 2024's operating margin without the DKK 5.7 billion impairment", fw(raw_change("Q2 2024", opx_m=5700.0)), e0, [], None),
    ("the 2026 prints as reported, not adjusted", fw(as_reported), e0, [], None),
    ("the four outlooks between results left for the next announcement", fw(only_results), e0, [], None),
    ("FY2015 EPS as reported, with the NNIT gain (13.52)", fw(eps_of(2015, 13.52)), e0, [], None),
    ("BASE on the outlook's growth in kroner", fw(M.kroner), e0, [], None),
    ("BASE on the low end of the outlook", fw(low), e0, [], None),
    ("BASE on the high end of the outlook", fw(high), e0, [], None),
    [v for v in M.V if v[0] == "no net buyback in BASE"][0],
    ("every data signal at BEAR", f0, sub(e0, M.sig("-9999.0")), [], None),
    ("every data signal at XBULL", f0, sub(e0, M.sig("9999.0")), [], None),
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
              f"{sum(r[d][1] != base[d][1] for d in M.dates)} tiers; last date {r[M.dates[-1]]}")
