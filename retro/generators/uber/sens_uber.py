#!/usr/bin/env python3
"""How far each UBER judgement call moves the classes: rebuild the 46 dates with one encoding changed (in memory, into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. Four processes, under a minute.

    python3 retro/generators/uber/sens_uber.py <scratch-out>
"""
import contextlib
import copy
import io
import json
import multiprocessing as mp
import os
import runpy
import shutil
import sys
from collections import Counter

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_uber as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series  # noqa: E402

OUT = sys.argv[1]
with open(B.FACTS, encoding="utf-8") as fh:
    F0 = json.load(fh)
with open(B.ENGINE, encoding="utf-8") as fh:
    E0 = fh.read()
RAW, SPX = load_series("UBER"), load_series("^GSPC")
DATES = B.earnings_weeks("2026-02-02", B.LAST_BUILT, sorted(B.trading_days("^GSPC")), F0["prints"])
assert len(DATES) == 46
TAX = T.load_taxonomy()


def classify_all(facts, engine, tag):
    out, res = os.path.join(OUT, tag), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in DATES:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            B.build(d, facts, RAW, SPX, engine, out)
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], TAX)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"], g["RESULT"]["adj_gap"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def anchor(eps):
    """2025's EPS in the FY2025 vintage and in the Q4 2025 release."""
    def fn(f):
        v = f["history_vintages"][-1]
        v["eps_normalized"]["2025"] = v["eps_gaap"]["2025"] = eps
        a = f["prints"][0]["fy_actual"]
        a.update(eps=eps, eps_gaap=eps)
    return fn


def earlier(eps, revenue=False):
    """Earlier years put back into the history of both sources of 2025: {year: EPS}; with their revenue and share counts where asked."""
    REV = {"2023": (37.281, 2091.782), "2024": (43.978, 2150.508)}
    def fn(f):
        for v in f["history_vintages"][-2:]:
            for y, e in eps.items():
                v["eps_normalized"][y] = v["eps_gaap"][y] = e
                v["eps_excluded"].pop(y, None)
            if revenue:
                v["revenue_usd_b"].update({y: r[0] for y, r in REV.items()})
                v["diluted_shares_m"].update({y: r[1] for y, r in REV.items()})
        for v in f["history_vintages"][-2:-1]:
            v["one_off_tests"] = {}
    return fn


def both(*fns):
    return lambda f: [fn(f) for fn in fns]


def base_growth(fn):
    def go(f):
        for p in f["prints"]:
            p["raw"]["revenue_cc"] = float(fn(p))
    return go


def signals_at(col):
    e = E0
    for k, key in (("trips", "trips_pct"), ("bookings", "bookings_pct"), ("revenue", "revenue_pct"), ("gross_margin", "gross_margin_bp"), ("op_margin", "op_margin_bp")):
        old, v = f'float(LATEST["{key}"])', B.ENGINE_THRESHOLDS[k][col]
        assert e.count(old) == 1, key
        e = e.replace(old, repr(float(min(v, B.ENGINE_THRESHOLDS[k][1] - 1) if col == 0 else v)))
    return e


def no_pandemic():
    """Rule T without 2020 and 2021 (the pandemic's fall and rebound)."""
    e = E0
    rt = {k: dict(v, values={y: x for y, x in v["values"].items() if y not in ("2020", "2021")}) for k, v in F0["rule_t"].items()}
    import math
    for k, r in rt.items():
        v = sorted(r["values"].values())
        n, u = len(v), r["unit"]
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        rd = lambda x: float(math.floor(x / u + 0.5) * u)
        new = (rd(v[0] + (v[0] - med)), rd(v[0]), rd(med), rd(v[-1]))
        old = ", ".join(repr(float(x)) for x in B.ENGINE_THRESHOLDS[k])
        assert e.count(old) == 1, (k, old)
        e = e.replace(old, ", ".join(repr(x) for x in new))
    return e


CASES = {
    "base": (None, E0),
    "2025 at $2.45, the company's non-GAAP EPS (it also removes amortization)": (anchor(2.45), E0),
    "2025 at $2.36, GAAP less the $5.0 billion tax release over the year's diluted shares (derived)": (anchor(round((10016 - 5011) / 2119.689, 2)), E0),
    "2025 at $2.07, GAAP less the tax release and the $620M subsidiary stock benefit (derived)": (anchor(round((10016 - 5011 - 620) / 2119.689, 2)), E0),
    "the company's non-GAAP EPS for 2024 and 2025 ($1.82, $2.45)": (both(anchor(2.45), earlier({"2024": 1.82})), E0),
    "2023 and 2024 kept at GAAP ($0.87, $4.56), their revenue and shares with them": (earlier({"2023": 0.87, "2024": 4.56}, True), E0),
    "2024 alone kept at GAAP ($4.56)": (earlier({"2024": 4.56}), E0),
    "the revenue and share counts of 2023 and 2024 kept, their EPS out": (earlier({}, True), E0),
    "BASE on the revenue growth as reported": (base_growth(lambda p: p["revenue_pct"]), E0),
    "BASE with the stated points of the business model changes added back": (base_growth(lambda p: p["raw"]["revenue_cc"] + p["model_change_points"]), E0),
    "BASE on the midpoint of the next quarter's gross bookings outlook": (base_growth(lambda p: sum(p["guide"]["bookings_cc"]) / 2), E0),
    "rule T without 2020 and 2021": (None, no_pandemic()),
    "every signal at its BEAR value": (None, signals_at(0)),
    "every signal at its XBULL value": (None, signals_at(3)),
}


def run(name):
    fn, e = CASES[name]
    f = copy.deepcopy(F0)
    if fn:
        fn(f)
    return name, classify_all(f, e, "c%02d" % list(CASES).index(name))


if __name__ == "__main__":
    with mp.Pool(4) as pool:
        res = dict(pool.imap_unordered(run, CASES))
    base = res["base"]
    live = {d: json.load(open(os.path.join(B.OUT, d, "analysis.json"))) for d in DATES}
    assert all(base[d][1] == live[d]["legacy_signal_short"] for d in DATES), "the offline run does not reproduce the archive"
    print("base:", dict(Counter(v[0] for v in base.values())), dict(Counter(v[1] for v in base.values())))
    for name in list(CASES)[1:]:
        r = res[name]
        mv = [d for d in DATES if r[d][0] != base[d][0]]
        tr = [d for d in DATES if r[d][1] != base[d][1]]
        print(f"{name}: {len(mv)} classes {dict(Counter(base[d][0] + '>' + r[d][0] for d in mv))} {mv[0] if mv else '-'}..{mv[-1] if mv else '-'}; "
              f"{len(tr)} tiers; last date {r[DATES[-1]]}")
