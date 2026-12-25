#!/usr/bin/env python3
"""How far each GLW 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (into a scratch folder) and classify
offline with retro_tool's own classifier. No outcome is read. The machinery (sub, run, facts_with, history, the signal replacements) is that of
sens_glw.py and sens_glw_2010.py.

    python3 retro/generators/glw/sens_glw_2014.py SCRATCH [FIRST LAST]        # variants FIRST to LAST only (0-based), to split the work
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_glw_2010.py"), encoding="utf-8").read()
exec(compile(_src[:_src.index("def hist(")], os.path.join(HERE, "sens_glw_2010.py"), "exec"))
dates = B.weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
# GAAP as the vintage of April 2013 and the 10-Ks after it have it (2009 is $1.28 before the FY2013 10-K, $1.27 from it)
GAAP14 = {2006: 1.16, 2007: 1.34, 2008: None, 2009: 1.27, 2010: 2.26, 2011: 1.78, 2012: 1.09, 2013: 1.34, 2014: 1.73, 2015: 1.00, 2016: None}
# the company's figure: excluding special items to 2011 (restated in April 2013), core from 2012: 2012 and 2013 at 93 yen, 2014 recast at 99 in January 2016
CORE14 = {**OWN, 2010: 2.08, 2011: 1.79, 2012: 1.06, 2013: 1.23, 2014: 1.53, 2015: 1.40, 2016: 1.55}


def hist14(eps, y0, recast=False):
    """The EPS history as given (year -> EPS, None: out) from y0 or the vintage's tenth year; sales and shares stay."""
    REV = {"2003": (3.09, 1274.0), "2004": (3.854, 1386.0), "2005": (4.579, 1535.0)}

    def fn(f):
        for h in f["history_vintages"]:
            n = max(int(y) for y in [*h["eps_normalized"], *h["eps_excluded"]])
            e = {**eps, **({2014: 1.42} if recast and h["published"] >= "2016" else {})}
            a = max(y0, n - 9)
            h["pe_window_start"] = f"{y0}-01-01"
            h["eps_normalized"] = {str(y): e[y] for y in range(a, n + 1) if e.get(y) is not None}
            h["eps_excluded"] = {y: t for y, t in h["eps_excluded"].items() if e.get(int(y)) is None}
            for k, j in (("revenue_usd_b", 0), ("diluted_shares_m", 1)):
                h[k] = {**{str(y): REV[str(y)][j] for y in range(a, 2006)}, **h[k]}
        for p in f["prints"]:
            a_ = p.get("fy_actual")
            if a_ and eps.get(a_["fy"]) is not None:
                a_["eps_normalized"] = eps[a_["fy"]]
                a_.pop("excluded_note", None)
    return fn


order = [p["quarter"] for p in facts0["prints"]]
QE = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
QE.update({q: next(p for p in facts0["prints"] if p["quarter"] == q.replace("12", "13"))["eps_q_prior"] for q in ("Q1 FY12", "Q2 FY12", "Q3 FY12", "Q4 FY12")})
TTM = {q: round(sum(QE[x] for x in order[i - 3:i + 1]), 2) for i, q in enumerate(order) if i > 2}
# core growth without what the consolidation of Samsung Corning Precision Materials added: the 10-Qs' $428M, $447M and $463M; Q4 2014: the 10-K's $1.8 billion less these
ADDED = {"Q1 FY14": 428, "Q2 FY14": 447, "Q3 FY14": 463, "Q4 FY14": 1800 - 428 - 447 - 463}


def drop(key, cond):
    return facts_with(lambda f: f.update({key: [x for x in f[key] if not cond(x)]}))


def organic(f):
    for p in f["prints"]:
        q = p["quarter"]
        if q in ADDED:
            f["fx_effects"] = [x for x in f["fx_effects"] if x["quarter"] != q]
            x = copy.deepcopy(next(x for x in facts0["fx_effects"] if x["quarter"] == q))
            now, was = (int(z.replace(",", "")) for z in re.search(r"core net sales of \$([\d,]+)M against \$([\d,]+)M", x["doc"]).groups())
            x["sales_pct_ex_fx"], x["published"], x["source"] = round(((now - ADDED[q]) / was - 1) * 100, 1), p["published"], p["source"]
            f["fx_effects"].append(x)
    f["fx_effects"].sort(key=lambda x: x["published"])


BASERATE = ("BULL and XBULL growth at BASE's rate", facts0, sub(engine0, [("_CAGR_ALL if _CAGR_ALL is not None else -math.inf,", "-math.inf,"), ("max(_RUNS) if _RUNS else -math.inf,", "-math.inf,")]), [], None)


KEEP = [("    window = [d for d in window if fy(d) not in excluded]\n", "    eps = {**{y: eps_hist[max(y_ for y_ in eps_hist if y_ < y)] if any(y_ < y for y_ in eps_hist) else eps_hist[min(eps_hist)] for y in excluded}, **eps}\n")]
V = [
    ("main", facts0, engine0, [], None),
    ("the company's EPS: special items to 2011, core from 2012; the window from 2003", facts_with(hist14(CORE14, 2003)), engine0, [], None),
    ("the same, 2014 at the recast $1.42 from February 2016", facts_with(hist14(CORE14, 2003, True)), engine0, [], None),
    ("2016 at the company's core $1.55, the rest GAAP", facts_with(hist14({**GAAP14, 2016: 1.55}, 2006)), engine0, [], None),
    ("2016 kept at $3.23", facts_with(hist14({**GAAP14, 2016: 3.23}, 2006)), engine0, [], None),
    ("2016 without the $2,676M gain ($0.89), the rest GAAP", facts_with(hist14({**GAAP14, 2016: 0.89}, 2006)), engine0, [], None),
    ("2008 kept at $3.32", facts_with(hist14({**GAAP14, 2008: 3.32}, 2006)), engine0, [], None),
    ("2008 at the company's $1.53, the rest GAAP", facts_with(hist14({**GAAP14, 2008: 1.53}, 2006)), engine0, [], None),
    ("2008 and 2016 out, their days kept in the window at the year before", facts0, engine0, KEEP, None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [(EN, f"    eps_now = {TTM!r}[latest['quarter']]\n")], None),
    BASERATE,
    ("growth as reported throughout, currency left in", drop("fx_effects", lambda x: True), engine0, [], None),
    ("fourth quarters as reported (no 10-Q states a figure)", drop("fx_effects", lambda x: x.get("stated_in")), engine0, [], None),
    ("growth without the consolidated Korean company in 2014", facts_with(organic), engine0, [], None),
    ("no net buyback in BASE", facts0, sub(engine0, NOBB), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig(-99999.0)), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig(99999.0)), [], None),
]
if __name__ == "__main__":
    lo, hi = (int(z) for z in sys.argv[2:4]) if len(sys.argv) > 3 else (1, len(V) - 1)
    W = [V[0]] + [v for v in V[lo:hi + 1] if v[0] != "main"]
    if lo <= 1:
        print("last four quarters' EPS:", {q: v for q, v in TTM.items() if q in order[-17:]})
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(run, W, chunksize=1))
    base = R["main"]
    if lo <= 1:
        print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in W[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers", flush=True)
