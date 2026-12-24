#!/usr/bin/env python3
"""How far each AMZN 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. Four processes.

    python3 retro/generators/amzn/sens_amzn_2022.py <scratch-out>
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
dates = B.weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()
V = {"main": (facts0, engine0)}
_chart, _basis, _seen = T.chart("AMZN"), B.on_basis, {}
B.retro_tool.chart = lambda symbol: _chart          # one read of the price data for all builds of a process


def once(facts, as_of):          # with every split in force, the whole sheet on that basis, computed once per variant (build selects by date)
    if any(s["effective"] > as_of for s in facts["splits"]):
        return _basis(facts, as_of)
    if id(facts) not in _seen:
        _seen[id(facts)] = _basis(facts, "9999-12-31")
    return _seen[id(facts)]


B.on_basis = once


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
                v["eps_sources"][year] = next(x["eps_sources"][SRC[year]] for x in f["history_vintages"] if SRC[year] in x["eps_sources"])
                v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and str(a["fy"]) == year and a["eps_normalized"] is None:
                a["eps_normalized"] = eps
    return fn


# a filing on the share basis of the EPS given: FY2012-FY2014 before the split, FY2022 after it
SRC = {"2012": "2013", "2014": "2013", "2022": "2021"}


def last_src(f):          # FY2021's figure on the new basis comes from the FY2022 10-K
    return next(v["eps_sources"]["2021"] for v in f["history_vintages"] if v["fy_label"] == "FY22")


def keep22(eps):          # FY2022 kept at an EPS on the new share basis
    def fn(f):
        for v in f["history_vintages"]:
            if v["eps_excluded"].pop("2022", None):
                v["eps_normalized"]["2022"], v["eps_sources"]["2022"] = eps, last_src(f)
                v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and a["fy"] == 2022:
                a["eps_normalized"] = eps
    return fn


def drop(y):              # one more year out of the EPS history and the window; the last full year before it stands
    def fn(f):
        for v in f["history_vintages"]:
            if v["eps_normalized"].pop(y, None) is not None:
                v["eps_excluded"][y] = "SENSITIVITY"
        for p in f["prints"]:
            if p.get("fy_actual") and str(p["fy_actual"]["fy"]) == y:
                p["fy_actual"].update(eps_normalized=None, excluded_note="SENSITIVITY")
    return fn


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

def set_eps(y, eps):       # one year's EPS replaced (on the share basis of each filing that gives it)
    def fn(f):
        for v in f["history_vintages"]:
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = eps / (20 if v["eps_normalized"][y] < 5 and y == "2021" else 1)
        for p in f["prints"]:
            if p.get("fy_actual") and str(p["fy_actual"]["fy"]) == y:
                p["fy_actual"]["eps_normalized"] = eps
    return fn


def thin(f):
    drop("2013")(f)
    drop("2015")(f)
    drop("2016")(f)
    drop("2017")(f)


variant("FY2022 kept at $1.10, derived without the $15,926M of pre-tax valuation losses at FY2021's 12.6% rate", keep22(round((-2722 + 15926 * (1 - .126)) / 10189, 2)))
variant("FY2022's days kept in the window at FY2021's $3.24", keep22(3.24))
variant("2014's days kept in the window at FY2013's $0.59", keep("2014", 0.59))
variant("FY2021 at $39.83 ($1.99), derived without the $14,707M of pre-tax gains at the year's 12.6% rate", set_eps("2021", round((33364 - 14707 * (1 - .126)) / 515, 2)))
variant("FY2021 excluded, FY2020's EPS standing", drop("2021"))
variant("FY2025 at $6.04, derived without the $15,301M of pre-tax gains at the year's 19.6% rate", set_eps("2025", round((77670 - 15301 * (1 - .196)) / 10827, 2)))
variant("FY2025 at $6.42, the gains and the $5,200M of settlement and severance charges both out, at 19.6%", set_eps("2025", round((77670 - (15301 - 5200) * (1 - .196)) / 10827, 2)))
variant("the thin-earnings years FY2013 and FY2015-FY2017 out of the history and the window as well (no rule asks for it)", thin)
variant("FY2017 at $4.55, derived without the $789M tax benefit", set_eps("2017", round((3033 - 789) / 493, 2)))
variant("BASE on the latest quarter's reported growth, not the guide", latest_q("sales_pct"))
variant("BASE on the latest quarter's growth excluding exchange rates", latest_q("sales_lc_pct"))
variant("BASE on the low end of each guide", end(0))
variant("BASE on the high end of each guide", end(1))
variant("BASE on the dollar guides, the stated currency effect left in", dollars)
def prime(f):              # the Q3 2026 guide without Prime Day in either year ("nearly 400 basis points higher")
    for g in f["guides"]:
        if g.get("quarter") == "Q3 2026":
            growth(g, [x + 4.0 for x in g["yoy_lc_pct"]])


variant("the Q3 2026 guide 4 points higher, without the Prime Day shift the release states", prime)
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
    json.dump(res, open(os.path.join(OUT, "classes.json"), "w"))
    for name in list(V)[1:]:
        r, mv = res[name], {}
        ch = [d for d in dates if r[d][0] != base[d][0]]
        for d in ch:
            k = f"{base[d][0]}->{r[d][0]}"
            mv[k] = mv.get(k, 0) + 1
        print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}")
