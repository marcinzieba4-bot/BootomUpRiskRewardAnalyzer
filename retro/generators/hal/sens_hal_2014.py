#!/usr/bin/env python3
"""How far each HAL 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier (sens_hal.py's machinery). No outcome is read. Four processes, about a minute.

    python3 retro/generators/hal/sens_hal_2014.py SCRATCH
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_hal.py"), encoding="utf-8").read()
_src = _src[:_src.index("def restated(")].replace('"2008-01-01", "2009-12-31"', '"2014-01-06", "2017-12-31"').replace("== 105", "== 208")
exec(compile(_src, os.path.join(HERE, "sens_hal.py"), "exec"))

P = {p["quarter"]: p for p in facts0["prints"]}
QS = [f"Q{q} {y}" for y in range(2012, 2018) for q in (1, 2, 3, 4) if f"Q{q} {y}" in P]
TTM = {QS[i]: round(sum(P[x]["eps_q"] for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
GAAP = {"2012": 2.78, "2013": 2.33, "2014": 4.03}
LOSS = "a loss as reported"


def gaap(f, years):
    """The years at the reported EPS; 2015, a loss as reported, leaves the history."""
    for y in years:
        if y in GAAP:
            set_eps(f, y, GAAP[y])
    for p in f["prints"]:
        if "restates" in p and "2012" in p["restates"] and "2012" in years:
            p["restates"]["2012"]["eps_normalized"] = GAAP["2012"]
        a = p.get("fy_actual")
        if a and a["fy"] == 2015 and "2015" in years:
            a.update(eps_normalized=None, excluded_note=LOSS)
    for h in f["history_vintages"]:
        if "2015" in years and "2015" in h["eps_normalized"]:
            for k in ("eps_normalized", "eps_detail"):
                h[k] = {y: v for y, v in h[k].items() if y != "2015"}
            h["eps_excluded"] = {"2015": LOSS, **h.get("eps_excluded", {})}


def ago_reported(f):
    """The year-ago quarter as reported wherever the release prints no figure without items for it (Q2 2014 and 2017)."""
    for p in f["prints"]:
        if p["quarter"] in ("Q2 2014", "Q1 2017", "Q2 2017"):
            r = p["raw"]
            for k in ("seg_prior_adj_m", "op_prior_adj_m", "corp_items_prior_m"):
                r.pop(k, None)
            for k in ("seg", "op"):
                p[k + "_margin_bp"] = round((r[k + "_adj_m"] / r["rev_m"] - r[k + "_prior_m"] / r["rev_prior_m"]) * 1e4 + 0.0, 1)


def as_reported(f):
    for p in f["prints"]:
        r = p["raw"]
        for k in B.RAW_OPTIONAL:
            r.pop(k, None)
        for k in ("seg", "op"):
            r[k + "_adj_m"] = r[k + "_m"]
            a, b = (r[k + "_m"] / r["rev_m"] * 100, r[k + "_prior_m"] / r["rev_prior_m"] * 100)
            p.update({k + "_margin": round(a, 2), k + "_margin_bp": round((a - b) * 100 + 0.0, 1)})


sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("na_pct", "intl_pct", "sales_pct", "seg_margin_bp", "op_margin_bp")]
NOW = "    eps_now = eps_hist[last_fy]\n"
WIN = "d > minus_years(as_of, 10) and"
V = [
    ("main", facts0, engine0, [], None),
    ("a three-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 3) and")], None),
    ("a five-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 5) and")], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [(NOW, f"    eps_now = max(0.01, {TTM!r}[latest['quarter']])\n")], None),
    ("2012-2015 as reported, 2015 (a loss) excluded", facts_with(lambda f: gaap(f, ("2012", "2013", "2014", "2015"))), engine0, [], None),
    ("2012 and 2013 as reported ($2.78, $2.33)", facts_with(lambda f: gaap(f, ("2012", "2013"))), engine0, [], None),
    ("2012 kept at the reported $2.78 alone", facts_with(lambda f: gaap(f, ("2012",))), engine0, [], None),
    ("2015 excluded, a loss as reported", facts_with(lambda f: gaap(f, ("2015",))), engine0, [], None),
    ("2016's days kept in the P/E window at 2015's $1.56", facts0, engine0, [("    window = [d for d in window if fy(d) not in excluded]\n", "    eps.update({y: eps_now for y in excluded})\n")], None),
    ("margins as reported, both quarters", facts_with(as_reported), engine0, [], None),
    ("the year-ago margins as reported where the release prints no other", facts_with(ago_reported), engine0, [], None),
    ("BASE at the last full year's revenue growth", facts0, engine0, [('    fwd = [latest["sales_pct"]] * 2\n', '    fwd = [h["prev_fy_sales_growth"]] * 2\n')], None),
    ("BASE at -40.4% after the operational update of 2016-04-25", facts0, engine0, [('    fwd = [latest["sales_pct"]] * 2\n', '    fwd = [-40.4 if as_of == "2016-04-29" else latest["sales_pct"]] * 2\n')], None),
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
