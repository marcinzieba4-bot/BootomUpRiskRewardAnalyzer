#!/usr/bin/env python3
"""How far each FER 2014-2017 judgement call moves the classes: rebuild the 149 built dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/fer/sens_fer_1417.py SCRATCH [--part 1/4]
"""
import argparse
import contextlib
import copy
import io
import json
import os
import runpy
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import build_fer as B  # noqa: E402
import retro_tool as T  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--part", default="1/1")
a = ap.parse_args()
with open(B.FACTS, encoding="utf-8") as fh:
    F0 = json.load(fh)
with open(B.ENGINE, encoding="utf-8") as fh:
    E0 = fh.read()
DAYS, PX = B.market()
RAW, SPX = B.series(), B.load_series("^GSPC")
WEEKS = B.weeks(*B.GATE_RANGES[1], DAYS, F0)
DATES = [d for d in WEEKS if not B.gate(d, F0, {k: c for k, c in PX.items() if k <= d})]
assert len(DATES) == 149
TAX = T.load_taxonomy()


def classify(facts, engine, tag):
    out, res = os.path.join(a.out, tag), {}
    for d in DATES:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, RAW, SPX, engine, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], TAX)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"], g["RESULT"]["adj_gap"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def keep(f, y, eps):
    """Year Y stays in the EPS history at EPS, from its own publication."""
    p = next(p for p in f["prints"] if p.get("fy_actual") and p["fy"] == y)
    x = p["fy_actual"]
    x["eps"] = eps
    x["one_off_test"] = {**x["one_off_test"], "kept": True}
    x["release_test"] = {**x["release_test"], "kept": True}
    for v in f["history_vintages"]:
        if str(y) in v.get("eps_excluded", {}):
            del v["eps_excluded"][str(y)]
            v["eps_normalized"][str(y)] = eps
            v["one_off_tests"][str(y)] = {"kept": True}


def with_2013(f):
    s, sh = next(p for p in f["prints"] if p["quarter"] == "Q4 2014")["raw"]["sales_ytd"][1], 733.51
    for v in f["history_vintages"][1:]:
        v["eps_normalized"]["2013"], v["revenue_b"]["2013"], v["shares_m"]["2013"], v["one_off_tests"]["2013"] = 1.0, round(s / 1000, 4), sh, {"kept": True}


def base_as(kind):
    def f(p, d, real=B.derived):
        r = real(p, d)
        return {**r, "lfl_pct": r["sales_pct"] if kind == "quarter" else round((p["raw"]["sales_ytd"][0] / p["raw"]["sales_ytd"][1] - 1) * 100, 1)}
    return f


KEYS = (("comparable", "lfl_pct"), ("traffic", "traffic_pct"), ("order_book", "order_pct"), ("rbe_margin", "rbe_bp"), ("re_margin", "re_bp"))


def signals_at(col):
    e = E0
    for k, key in KEYS:
        old = f'_f(LATEST["{key}"])'
        assert e.count(old) == 1, key
        e = e.replace(old, repr(float(B.ENGINE_THRESHOLDS[k][3] if col == 3 else B.ENGINE_THRESHOLDS[k][1] - 1)))
    return e


def one(old, new):
    assert E0.count(old) == 1, old
    return E0.replace(old, new)


def facts(*fs):
    g = copy.deepcopy(F0)
    for f in fs:
        f(g)
    return g


k16, k15 = (lambda f: keep(f, 2016, 0.51)), (lambda f: keep(f, 2015, 0.98))
fix = lambda f: [p["accounts_later"].update(published=p["published"], source=p["source"]) for p in f["prints"] if p.get("accounts_later")]
shares = one("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")
CASES = [
    ("FY2016 kept at €0.51 (its test netted, or on the results presentation's list)", facts(k16), E0, None),
    ("FY2015 kept at €0.98", facts(k15), E0, None),
    ("FY2015 and FY2016 kept", facts(k15, k16), E0, None),
    ("FY2013 kept at €1.00 (its test netted)", facts(with_2013), E0, None),
    ("FY2013 and FY2016 kept (every test netted)", facts(with_2013, k16), E0, None),
    ("BASE and the sales signal on the quarter's growth as reported", facts(), E0, base_as("quarter")),
    ("BASE and the sales signal on the year to date's growth as reported", facts(), E0, base_as("ytd")),
    ("FY2015's like-for-like growth on 2016-02-26 to 2016-03-11 too", facts(fix), E0, None),
    ("no net share change in BASE", facts(), shares, None),
    ("every signal at its XBULL value", facts(), signals_at(3), None),
    ("every signal at BEAR", facts(), signals_at(0), None),
]
part, parts = (int(x) for x in a.part.split("/"))
base = classify(F0, E0, f"base{part}")
real = B.derived
for i, (name, f, e, der) in enumerate(CASES[part - 1::parts]):
    B.derived = der or real
    r = classify(f, e, f"s{part}_{i}")
    B.derived = real
    ch = [d for d in DATES if r[d][0] != base[d][0]]
    mv = {}
    for d in ch:
        mv[f"{base[d][0]} to {r[d][0]}"] = mv.get(f"{base[d][0]} to {r[d][0]}", 0) + 1
    print(f"{name}: classes {len(ch)} {mv or ''} {(ch[0], ch[-1]) if ch else ''}; tiers {sum(r[d][1] != base[d][1] for d in DATES)}", flush=True)
