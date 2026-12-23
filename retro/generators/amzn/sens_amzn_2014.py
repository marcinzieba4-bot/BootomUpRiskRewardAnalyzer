#!/usr/bin/env python3
"""How far each AMZN 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. Four processes.

    python3 retro/generators/amzn/sens_amzn_2014.py <scratch-out>
"""
import contextlib
import copy
import io
import json
import math
import multiprocessing
import os
import runpy
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_amzn as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = sys.argv[1]
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("AMZN"), B.load_series("^GSPC")
dates = B.weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()
V = {"main": (facts0, engine0)}


def variant(name, fn=None, engine=engine0):
    f = copy.deepcopy(facts0)
    if fn:
        fn(f)
    V[name] = (f, engine)


def swap(e, old, new):
    assert e.count(old) == 1, old
    return e.replace(old, new)


def keep(year, eps):      # a loss year's days kept in the window (and the year in the history) at an EPS, in every vintage that excludes it
    def fn(f):
        for v in f["history_vintages"]:
            if v["eps_excluded"].pop(year, None):
                v["eps_normalized"][year] = eps
                v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and str(a["fy"]) == year and a["eps_normalized"] is None:
                a["eps_normalized"] = eps
    return fn


def both(f):
    keep("2012", 1.37)(f)
    keep("2014", 0.59)(f)


def no04(f):
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[k].pop("2004", None)
        v["pe_window_start"] = "2005-01-01"


def at04(f):        # derived: ($588.451M - $245M) / 424.757M diluted shares
    for v in f["history_vintages"]:
        if "2004" in v["eps_normalized"]:
            v["eps_normalized"]["2004"] = round((588.451 - 245.0) / 424.757, 2)


def growth(g, lo_hi):      # a guide replaced by a growth range, no currency effect stated
    g["level_m"] = [round(g["prior_sales_m"] * (1 + y / 100), 6) for y in lo_hi]
    g["yoy_pct"] = [round((y / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for y in g["level_m"]]
    for k in ("fx_bp", "fx_quote", "yoy_lc_pct"):
        g.pop(k, None)


def guides(fn):
    def f1(f):
        for g in f["guides"]:
            if g.get("level_stated"):
                fn(f, g)
    return f1


used = lambda g: g.get("yoy_lc_pct") or g["yoy_pct"]
latest_q = lambda col: guides(lambda f, g: growth(g, [next(p for p in f["prints"] if p["source"] == g["source"])[col]] * 2))
end = lambda i: guides(lambda f, g: growth(g, [used(g)[i]] * 2))
dollars = guides(lambda f, g: growth(g, list(g["yoy_pct"])))
no_wfm = guides(lambda f, g: growth(g, [x - 10 for x in used(g)]) if "Whole Foods" in g.get("note", "") else None)


def ten_years(f):       # the Q4 2016 print's one date before its 10-K: the oldest year dropped from the ten-year history
    v = next(v for v in f["history_vintages"] if v["published"] == "2016-01-29")
    w = {**copy.deepcopy(v), "published": "2017-02-03"}
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        w[k].pop("2006")
    f["history_vintages"].insert(f["history_vintages"].index(v) + 1, w)


variant("FY2004 excluded too (the tax benefit): history and window from FY2005", no04)
variant("FY2004 at $0.81, derived without the tax benefit", at04)
variant("2012's days kept in the window at FY2011's $1.37", keep("2012", 1.37))
variant("FY2012 kept at $0.28, derived: the quarter's $0.37 of LivingSocial's impairment added back to the $0.09 loss", keep("2012", 0.28))
variant("2014's days kept in the window at FY2013's $0.59, which then stands as FY2014's EPS", keep("2014", 0.59))
variant("2012's and 2014's days both kept, at $1.37 and $0.59", both)
variant("BASE on the latest quarter's reported growth, not the guide", latest_q("sales_pct"))
variant("BASE on the latest quarter's growth excluding exchange rates", latest_q("sales_lc_pct"))
variant("BASE on the low end of each guide", end(0))
variant("BASE on the high end of each guide", end(1))
variant("BASE on the dollar guides, the stated currency effect left in", dollars)
variant("BASE without Whole Foods Market's 1,000bp in the Q4 2017 guide", no_wfm)
variant("ten fiscal years, not eleven, between the Q4 2016 release and the FY2016 10-K", ten_years)
variant("the sales signal on growth excluding exchange rates", None, swap(engine0, 'float(LATEST["sales_pct"]), True', 'float(LATEST["sales_lc_pct"]), True'))
for lab, vals in (("BEAR", ("-7.0", "-790.0", "143.0", "1252.0", "-4200.0")), ("XBULL", ("839.0", "600.0", "-328.0", "-89.0", "1890.0"))):
    x = engine0
    i0, i1 = x.index("SIGNALS = ["), x.index('THEME_SIGNAL_NAME, "/4"')
    blk = x[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])',
                         'float(LATEST["inventory_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        blk = swap(blk, key, val)
    variant(f"every data signal at its {lab} value", None, x[:i0] + blk + x[i1:])


def late_t():       # rule T on 2000-2006 only, the start-up years out
    x = engine0
    for k, (unit, lower) in B.RULE_T_KEYS.items():
        v = sorted(y for q, y in facts0["rule_t"][k]["values"].items() if int(q) >= 2000)
        med = v[len(v) // 2]
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda z: float(math.floor(z / unit + 0.5) * unit)
        new = (r(worst + (worst - med)), r(worst), r(med), r(best))
        old = tuple(float(z) for z in B.ENGINE_THRESHOLDS[k])
        x = swap(x, ", ".join(map(str, old)), ", ".join(map(str, new)))
    return x


variant("rule T on 2000-2006, the start-up years out", None, late_t())


def classify_all(name):
    f, eng = V[name]
    out = os.path.join(OUT, f"v{list(V).index(name)}")
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, f, raw, spx, eng, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with multiprocessing.Pool(4) as pool:
        res = dict(zip(V, pool.map(classify_all, V, chunksize=1)))
    base = res["main"]
    cnt = {}
    for d in dates:
        for x in base[d]:
            cnt[x] = cnt.get(x, 0) + 1
    print("main:", cnt)
    for name in list(V)[1:]:
        r, mv = res[name], {}
        ch = [d for d in dates if r[d][0] != base[d][0]]
        for d in ch:
            k = f"{base[d][0]}->{r[d][0]}"
            mv[k] = mv.get(k, 0) + 1
        print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}")
