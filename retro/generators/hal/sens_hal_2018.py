#!/usr/bin/env python3
"""How far each HAL 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier (sens_hal.py's machinery). No outcome is read. Four processes, about a minute.

    python3 retro/generators/hal/sens_hal_2018.py SCRATCH
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_hal.py"), encoding="utf-8").read()
_src = _src[:_src.index("def restated(")].replace('"2008-01-01", "2009-12-31"', '"2018-01-01", "2021-12-31"').replace("== 105", "== 209")
exec(compile(_src, os.path.join(HERE, "sens_hal.py"), "exec"))

P = {p["quarter"]: p for p in facts0["prints"]}
QS = [f"Q{q} {y}" for y in range(2016, 2022) for q in (1, 2, 3, 4) if f"Q{q} {y}" in P]
TTM = {QS[i]: round(sum(P[x]["eps_q"] for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
REPORTED = {y: d["gaap"] for h in facts0["history_vintages"] for y, d in h["eps_detail"].items() if int(y) >= 2012 and d["basis"] != "GAAP"}
LOSS = "a loss as reported"


def reported(f, years):
    """These years at the reported EPS; a loss leaves the history, as the frozen rule has it."""
    for y in years:
        v = REPORTED[y]
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and str(a["fy"]) == y and "eps_reported" in a:
                a.update({"eps_normalized": v} if v > 0 else {"eps_normalized": None, "excluded_note": LOSS})
        for h in f["history_vintages"]:
            if y in h["eps_normalized"] and h["eps_detail"][y]["basis"] != "GAAP":
                if v > 0:
                    h["eps_normalized"][y] = v
                    h["eps_detail"][y].update(printed=v, basis="GAAP")
                else:
                    del h["eps_normalized"][y], h["eps_detail"][y]
                    h["eps_excluded"] = dict(sorted({y: LOSS, **h.get("eps_excluded", {})}.items()))


def margins(f, own_release=False):
    """Both margins as reported; or (own_release) the year-ago operating income of Q3 and Q4 2017 as those quarters' own releases printed it."""
    for p in f["prints"]:
        r = p["raw"]
        if own_release:
            d = {"Q3 2018": 8, "Q4 2018": 4}.get(p["quarter"], 0)
            for k in ("seg_prior_m", "op_prior_m", "seg_prior_adj_m", "op_prior_adj_m"):
                if k in r:
                    r[k] -= d
        else:
            for k in B.RAW_OPTIONAL:
                r.pop(k, None)
            for k in ("seg", "op"):
                r[k + "_adj_m"] = r[k + "_m"]
        for k in ("seg", "op"):
            a, b = r[k + "_adj_m"] / r["rev_m"] * 100, r.get(k + "_prior_adj_m", r[k + "_prior_m"]) / r["rev_prior_m"] * 100
            p.update({k + "_margin": round(a, 2), k + "_margin_bp": round((a - b) * 100 + 0.0, 1)})


sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("na_pct", "intl_pct", "sales_pct", "seg_margin_bp", "op_margin_bp")]
NOW = "    eps_now = eps_hist[last_fy]\n"
WIN = "d > minus_years(as_of, 10) and"
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
ALL = tuple(sorted(REPORTED))
V = [
    ("main", facts0, engine0, [], None),
    ("a three-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 3) and")], None),
    ("a five-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 5) and")], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [(NOW, f"    eps_now = max(0.01, {TTM!r}[latest['quarter']])\n")], None),
    ("2012-2020 as reported, the losses excluded (2015, 2017, 2019, 2020)", facts_with(lambda f: reported(f, ALL)), engine0, [], None),
] + [(f"{y} excluded, a loss as reported", facts_with(lambda f, y=y: reported(f, (y,))), engine0, [], None) for y in ("2015", "2017", "2019", "2020")] + [
    ("2016's days kept in the P/E window at 2015's $1.56", facts0, engine0, [("    window = [d for d in window if fy(d) not in excluded]\n", "    eps.update({y: 1.56 for y in excluded})\n")], None),
    ("margins as reported, both quarters", facts_with(margins), engine0, [], None),
    ("the year-ago margins of Q3 and Q4 2018 from those quarters' own releases", facts_with(lambda f: margins(f, True)), engine0, [], None),
    ("BASE at the last full year's revenue growth", facts0, engine0, [(FWD, '    fwd = [h["prev_fy_sales_growth"]] * 2\n')], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("the dividend at $0.18 a quarter throughout (no cut)", facts_with(lambda f: f["dividends"].pop()), engine0, [], None),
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
