#!/usr/bin/env python3
"""How far each GLW 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and classify
offline with retro_tool's own classifier. No outcome is read. The machinery (sub, run, facts_with, the signal replacements) is sens_glw.py's own.

    python3 retro/generators/glw/sens_glw_2010.py SCRATCH
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_glw.py"), encoding="utf-8").read()
exec(compile(_src[:_src.index("GAAP = {")], os.path.join(HERE, "sens_glw.py"), "exec"))
dates = B.weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
REPAIR = "2013-04-08"            # the restatement for pension accounting
EN = "    eps_now = eps_hist[last_fy]\n"
KEEP08 = [("    window = [d for d in window if fy(d) not in excluded]\n", "    eps = {**{y: eps_hist[max(y_ for y_ in eps_hist if y_ < y)] for y in excluded}, **eps}\n")]
NOBB = [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]
sig = lambda v: [(f'float(LATEST["{k}"]), {b}', f"{v if b == 'True' else -v}, {b}") for k, b in (("sales_pct", "True"), ("gross_margin_bp", "True"), ("opex_gap_pp", "False"))] + [
    ('None if LATEST["inventory_gap_pp"] is None else float(LATEST["inventory_gap_pp"]), False', f"{-v}, False"), ('else float(LATEST["op_margin_bp"]), True', f"else {v}, True")]
GAAP = {2006: 1.16, 2007: 1.34, 2008: None, 2009: 1.28, 2010: 2.25, 2011: 1.77, 2012: 1.15}
GAAP_R = {**GAAP, 2010: 2.26, 2011: 1.78, 2012: 1.09}
OWN = {2003: 0.10, 2004: 0.45, 2005: 0.86, 2006: 1.12, 2007: 1.41, 2008: 1.53, 2009: 1.35, 2010: 2.07, 2011: 1.76, 2012: 1.29}      # excluding special items, as the Q4 releases print them
OWN_R = {**OWN, 2010: 2.08, 2011: 1.79, 2012: 1.38}                                                                                  # the same in the 8-K of April 5, 2013


def hist(eps, eps_r, y0):
    """sens_glw.py's history(), with the restated figures from the vintage of April 2013 on."""
    old, new = history(eps, y0), history(eps_r, y0)

    def fn(f):
        late = [h for h in f["history_vintages"] if h["published"] >= REPAIR]
        f["history_vintages"] = [h for h in f["history_vintages"] if h["published"] < REPAIR]
        old(f)
        new({"history_vintages": late, "prints": []})
        f["history_vintages"] += late
    return fn


# the last four quarters' EPS by the latest print; from Q1 2013 on the restated basis (Q4 2012: the restated year less its restated quarters)
QE = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
QP = {p["quarter"]: p["eps_q_prior"] for p in facts0["prints"]}
LQ = [p["quarter"] for p in facts0["prints"] if "2009-10-01" < p["published"]]
R12 = {"Q1 FY12": QP["Q1 FY13"], "Q2 FY12": QP["Q2 FY13"], "Q3 FY12": QP["Q3 FY13"]}
R12["Q4 FY12"] = round(1.09 - sum(R12.values()), 2)
order, TTM = [p["quarter"] for p in facts0["prints"]], {}
for q in LQ:
    i = order.index(q)
    TTM[q] = round(sum({**QE, **(R12 if q.endswith("FY13") else {})}[x] for x in order[i - 3:i + 1]), 2)


def drop(key, cond):
    return facts_with(lambda f: f.update({key: [x for x in f[key] if not cond(x)]}))


def prelim(f):
    """The preliminary figures of October 22, 2013 as the Q3 2013 print from the next day (its balance sheet figures came with the release)."""
    next(p for p in f["prints"] if p["quarter"] == "Q3 FY13").update(published="2013-10-23", source="GL65")


V = [
    ("main", facts0, engine0, [], None),
    ("the company's EPS excluding special items: 2003-2012, the window from 2003", facts_with(hist(OWN, OWN_R, 2003)), engine0, [], None),
    ("the same from 2006, 2008 at $1.53", facts_with(hist({y: v for y, v in OWN.items() if y > 2005}, {y: v for y, v in OWN_R.items() if y > 2005}, 2006)), engine0, [], None),
    ("2008 at the company's $1.53", facts_with(hist({**GAAP, 2008: 1.53}, {**GAAP_R, 2008: 1.53}, 2006)), engine0, [], None),
    ("2008 kept at $3.32", facts_with(hist({**GAAP, 2008: 3.32}, {**GAAP_R, 2008: 3.32}, 2006)), engine0, [], None),
    ("2008 out, its days kept in the window at $1.34", facts0, engine0, KEEP08, None),
    ("2005 kept at $0.38, the window from 2005", facts_with(hist({**GAAP, 2004: None, 2005: 0.38}, {**GAAP_R, 2004: None, 2005: 0.38}, 2005)), engine0, [], None),
    ("the restatement of April 2013 left out", drop("history_vintages", lambda h: h["published"] == REPAIR), engine0, [], None),
    ("2012 at the company's restated $1.38 from April 2013, the rest GAAP", facts_with(hist(GAAP, {**GAAP_R, 2012: 1.38}, 2006)), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [(EN, f"    eps_now = {TTM!r}[latest['quarter']]\n")], None),
    ("BULL and XBULL growth at BASE's rate", facts0, sub(engine0, [("_CAGR_ALL if _CAGR_ALL is not None else -math.inf,", "-math.inf,"), ("max(_RUNS) if _RUNS else -math.inf,", "-math.inf,")]), [], None),
    ("growth as reported, currency left in", drop("fx_effects", lambda x: True), engine0, [], None),
    ("the same in 2013 alone", drop("fx_effects", lambda x: x["published"] > "2013"), engine0, [], None),
    ("the preliminary figures of October 2013 as the print", facts_with(prelim), engine0, [], None),
    ("no net buyback in BASE", facts0, sub(engine0, NOBB), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig(-99999.0)), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig(99999.0)), [], None),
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
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
