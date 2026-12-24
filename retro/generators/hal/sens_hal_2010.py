#!/usr/bin/env python3
"""How far each HAL 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier (sens_hal.py's machinery). No outcome is read. Four processes, about a minute.

    python3 retro/generators/hal/sens_hal_2010.py SCRATCH
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_hal.py"), encoding="utf-8").read()
_src = _src[:_src.index("def restated(")].replace('"2008-01-01", "2009-12-31"', '"2010-01-04", "2013-12-31"').replace("== 105", "== 209")
exec(compile(_src, os.path.join(HERE, "sens_hal.py"), "exec"))

P = {p["quarter"]: p for p in facts0["prints"]}
QS = [f"Q{q} {y}" for y in range(2008, 2014) for q in (1, 2, 3, 4) if f"Q{q} {y}" in P]
TTM = {QS[i]: round(sum(P[x]["eps_q"] for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
CO = {str(y): round(sum(P[f"Q{q} {y}"]["eps_q"] for q in (1, 2, 3, 4)), 2) for y in (2009, 2010, 2011, 2012)}      # the quarters' company figures added up


def as_reported(f):
    """Margins as reported, both quarters."""
    for p in f["prints"]:
        r = p["raw"]
        for k in B.RAW_OPTIONAL:
            r.pop(k, None)
        for k in ("seg", "op"):
            r[k + "_adj_m"] = r[k + "_m"]
            a, b = (r[k + "_m"] / r["rev_m"] * 100, r[k + "_prior_m"] / r["rev_prior_m"] * 100)
            p.update({k + "_margin": round(a, 2), k + "_margin_bp": round((a - b) * 100 + 0.0, 1)})


def y2002_gaap_out(f):
    """2002 and the years before it leave the history and the window where they are still in it."""
    start(f, 2003)
    for h in f["history_vintages"]:
        h["pe_window_start"] = "2003-01-01"


sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("na_pct", "intl_pct", "sales_pct", "seg_margin_bp", "op_margin_bp")]
FY_G = [('    fwd = [latest["sales_pct"]] * 2\n', '    fwd = [h["prev_fy_sales_growth"]] * 2\n')]
V = [
    ("main", facts0, engine0, [], None),
    ("a three-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 3) and")], None),
    ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = {TTM!r}[latest['quarter']]\n")], None),
    ("2002 excluded: the history and the window from 2003", facts_with(y2002_gaap_out), engine0, [], None),
    ("2012 before the Macondo charge ($2.98)", facts_with(lambda f: set_eps(f, "2012", 2.98)), engine0, [], None),
    (f"2009-2012 at the quarters' company figures added up ({CO})", facts_with(lambda f: [set_eps(f, y, v) for y, v in CO.items()]), engine0, [], None),
    ("margins as reported", facts_with(as_reported), engine0, [], None),
    ("BASE at the last full year's revenue growth", facts0, engine0, FY_G, None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), [], None),
]
if __name__ == "__main__":
    print("last four quarters' EPS:", TTM)
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(run, V, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        yr = dict(Counter(d[:4] for d in ch))
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {yr}; {sum(r[d][1] != base[d][1] for d in dates)} tiers")
