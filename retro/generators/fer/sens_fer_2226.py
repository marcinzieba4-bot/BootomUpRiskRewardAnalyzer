#!/usr/bin/env python3
"""How far each FER 2022-2026 judgement call moves the classes: rebuild the 259 built dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/fer/sens_fer_2226.py SCRATCH [--part 1/4]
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
WEEKS = B.weeks(*B.GATE_RANGES[3], DAYS, F0)
DATES = [d for d in WEEKS if not B.gate(d, F0, {k: c for k, c in PX.items() if k <= d})]
assert len(DATES) == 259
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
    if "release_test" in x:
        x["release_test"] = {**x["release_test"], "kept": True}
    for v in f["history_vintages"]:
        if str(y) in v.get("eps_excluded", {}):
            del v["eps_excluded"][str(y)]
            v["eps_normalized"][str(y)] = eps
            v["one_off_tests"][str(y)] = {"kept": True}


def drop(f, y, note):
    """Year Y out of the EPS history on every date."""
    x = next((p["fy_actual"] for p in f["prints"] if p.get("fy_actual") and p["fy"] == y))
    x.update(excluded_note=note, excluded_note_release=note)
    for t in ("one_off_test", *(("release_test",) if "release_test" in x else ())):
        x[t] = {**x[t], "kept": False}
    for v in f["history_vintages"]:
        if str(y) in v["eps_normalized"]:
            del v["eps_normalized"][str(y)]
            v["eps_excluded"][str(y)] = note


def reprice(f, y, eps, since="2000-01-01"):
    """Year Y at EPS in every history vintage from SINCE on that keeps it."""
    for v in f["history_vintages"]:
        if str(y) in v["eps_normalized"] and v["published"] >= since:
            v["eps_normalized"] = {**v["eps_normalized"], str(y): eps}


def sec_2023(f):
    """2023 at EUR 0.44 from 2024-04-16, the SEC registration statement, which books the 2023 tax ruling in earlier years."""
    i, v = next((i, v) for i, v in enumerate(f["history_vintages"]) if v["kind"] == "FY2023 accounts")
    w = copy.deepcopy(v)
    w["published"] = "2024-04-16"
    f["history_vintages"].insert(i + 1, w)
    reprice(f, 2023, 0.44, "2024-04-16")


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


def restated_book(f):
    """The order book against the year-ago level that the FY2024 report itself restates without Energy (EUR 15,179M, not 15,632M)."""
    next(p for p in f["prints"] if p["quarter"] == "Q4 2024")["raw"]["order_book_prior"] = 15179.0


def gap(y):
    B.WINDOW_GAPS.add(y)
    return lambda f: drop(f, y, "out in this case")


shares = one("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")
CASES = [
    ("FY2022 at EUR 0.32 throughout, as its own accounts print it", facts(lambda f: reprice(f, 2022, 0.32)), E0, None),
    ("FY2022 at EUR 0.25 and 0.24, the group's", facts(lambda f: reprice(f, 2022, 0.25), lambda f: reprice(f, 2022, 0.24, "2024-02-28")), E0, None),
    ("FY2022 out (a bond's pre-hedge counted as a gain of its own)", facts(gap(2022)), E0, None),
    ("FY2023 out (every tax gain counted gross)", facts(gap(2023)), E0, None),
    ("FY2023 at EUR 0.44 from 2024-04-16, as the SEC filings print it", facts(sec_2023), E0, None),
    ("FY2025 out (prior-year tax and derivatives counted as gains)", facts(gap(2025)), E0, None),
    ("FY2025 at EUR 1.24, the group's", facts(lambda f: reprice(f, 2025, 1.24)), E0, None),
    ("FY2022 and FY2025 out", facts(gap(2022), gap(2025)), E0, None),
    ("FY2016 kept at EUR 0.51", facts(lambda f: keep(f, 2016, 0.51)), E0, None),
    ("FY2017 out", facts(gap(2017)), E0, None),
    ("BASE and the sales signal on the quarter's growth as reported", facts(), E0, base_as("quarter")),
    ("BASE and the sales signal on the year to date's growth as reported", facts(), E0, base_as("ytd")),
    ("the order book of 2024 against the restated level", facts(restated_book), E0, None),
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
