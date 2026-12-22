#!/usr/bin/env python3
"""How far each VRTX 2014-2021 judgement call moves the classes (retro/README.md, "VRTX 2014-2021"): the built dates rebuilt with one encoding
changed, in a temporary folder, and classified offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/vrtx/sens_vrtx_1421.py
"""
import collections
import contextlib
import copy
import io
import itertools
import json
import os
import runpy
import shutil
import sys
import tempfile
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import build_vrtx as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

F0 = json.load(open(B.FACTS, encoding="utf-8"))
for _k, _v in F0.items():        # the facts of 2022 on have sens_vrtx_2226.py
    if isinstance(_v, list) and _v and isinstance(_v[0], dict) and "published" in _v[0]:
        F0[_k] = [x for x in _v if x["published"] <= "2021-12-31"]
E0 = open(B.ENGINE, encoding="utf-8").read()
RAW, SPX, PX = load_series("VRTX"), load_series("^GSPC"), B.trading_days("VRTX")
DATES = [d for d in weekly_dates("2018-01-01", "2021-12-31", sorted(SPX), F0["prints"]) if not B.gate(d, F0, PX)]
TAX = T.load_taxonomy()


def classify(job):
    name, facts, engine, start = job
    out, res = tempfile.mkdtemp(), {}
    for d in DATES:
        if d < start:
            continue
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, RAW, SPX, engine, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], TAX)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out)
    return name, res


def signals_at(col):
    e = E0
    for k, key in (("sales_pct", "revenue"), ("product_pct", "product"), ("rd_pct", "rd"), ("opex_gap_pp", "opex_gap"), ("pretax_margin_bp", "pretax_margin")):
        old = f'_f(LATEST["{k}"])'
        assert e.count(old) == 1, k
        e = e.replace(old, repr(float(B.ENGINE_THRESHOLDS[key][col])))
    return e


def with_facts(fn):
    f = copy.deepcopy(F0)
    fn(f)
    return f


def only_2019_on(f):          # FY2017 excluded (or FY2018 taking the years before it): the history from FY2019
    for v in f["history_vintages"]:
        if "eps_normalized" in v:
            v["history_start"] = 2019
            for k in ("eps_normalized", "eps_excluded", "revenue_usd_b", "product_usd_b", "diluted_shares_m"):
                v[k] = {y: x for y, x in v[k].items() if int(y) >= 2019}


def keep_2018(f):
    for t in f["one_off_tests"]:
        if t["fy"] == 2018:
            for x in t["lines"]:
                x["adjustment_m"] = 0
            t.update(one_off_adjustment_m=0, income_without_m=t["income_m"], distorted=False)
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == 2018:
            p["fy_actual"]["distorted"] = False
    for v in f["history_vintages"]:
        if v.get("eps_excluded", {}).pop("2018", None):
            v["eps_normalized"]["2018"] = 8.09


def company_eps(f):           # the company's non-GAAP EPS in every year, FY2018 included (it also removes stock-based compensation)
    keep_2018(f)
    ng = {str(t["fy"]): t["company_non_gaap_eps"] for t in f["one_off_tests"] if t["fy"] >= 2017}
    for t in f["one_off_tests"]:
        if t["fy"] >= 2017:
            t["eps_diluted"] = ng[str(t["fy"])]
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["eps_gaap"] = ng[str(p["fy"])]
    for v in f["history_vintages"]:
        if "eps_normalized" in v:
            v["eps_normalized"] = {y: ng[y] for y in v["eps_normalized"]}


def no_guide(f):
    for g in f["guides"]:
        g.update(field=False, why="unused in this sensitivity")


if __name__ == "__main__":
    t = next(t for t in F0["one_off_tests"] if t["fy"] == 2017)
    keep = []
    for r in range(len(t["lines"]) + 1):
        for c in itertools.combinations(t["lines"], r):
            s = sum(x["adjustment_m"] for x in c)
            keep.append((not ((s > t["income_m"]) if s >= 0 else (-s > t["income_m"] + s)), sorted(x["key"] for x in c)))
    print(f"2017's test: {sum(k for k, _ in keep)} of {len(keep)} readings of its five lines keep the year; excluding: "
          + "; ".join("+".join(c) for k, c in keep if not k))
    days = B.weekly_dates("2014-01-01", "2018-01-26", SPX)
    for ys in ((2011,), (2012,), (2011, 2012)):
        ok = [d for d in days if not B.gate(d, F0, PX, keep=ys)]
        print(f"{' and '.join(map(str, ys))} kept as reported: {len(ok)} of {len(days)} refused dates would pass" + (f" ({ok[0]}..{ok[-1]})" if ok else ""))
    ok = [d for d in days if not B.gate(d, F0, PX, ttm_reading=True)]
    print(f"a trailing-twelve-month EPS as a year: {len(ok)} of {len(days)} would pass" + (f" ({ok[0]}..{ok[-1]})" if ok else ""))
    bb = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
    assert E0.count(bb) == 1
    A = "2018-01-01"
    J = [("main", F0, E0, A), ("every signal at its BEAR value", F0, signals_at(0), A), ("every signal at its XBULL value", F0, signals_at(3), A),
         ("no net share change in BASE", F0, E0.replace(bb, "BUYBACK           = 0.0"), A),
         ("FY2017 excluded: the history from FY2019, built from 2020-01-31", with_facts(only_2019_on), E0, "2020-01-31"),
         ("FY2018 kept at GAAP $8.09", with_facts(keep_2018), E0, A), ("the company's non-GAAP EPS every year", with_facts(company_eps), E0, A),
         ("no guide used (BASE the latest quarter's revenue growth)", with_facts(no_guide), E0, A)]
    with Pool(4) as pool:
        R = dict(pool.map(classify, J, chunksize=1))
    m = R.pop("main")
    print("main:", dict(collections.Counter(x[0] for x in m.values())), dict(collections.Counter(x[1] for x in m.values())))
    for name, r in R.items():
        ch = [d for d in r if r[d][0] != m[d][0]]
        mv = collections.Counter(f"{m[d][0]} to {r[d][0]}" for d in ch)
        print(f"{name}: {len(ch)} of {len(r)} classes {dict(mv)}" + (f" ({ch[0]} .. {ch[-1]})" if ch else "") + f", {sum(r[d][1] != m[d][1] for d in r)} tiers")
