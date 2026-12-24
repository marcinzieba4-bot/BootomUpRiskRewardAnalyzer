#!/usr/bin/env python3
"""How far each PANW judgement call moves the classes: rebuild the 174 dates with one encoding changed (in memory, into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. Four processes, about a minute.

    python3 retro/generators/panw/sens_panw.py <scratch-out>
"""
import contextlib
import copy
import io
import json
import math
import multiprocessing as mp
import os
import runpy
import shutil
import sys
from collections import Counter

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_panw as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series  # noqa: E402

OUT = sys.argv[1]
with open(B.FACTS, encoding="utf-8") as fh:
    F0 = json.load(fh)
with open(B.ENGINE, encoding="utf-8") as fh:
    E0 = fh.read()
RAW, SPX = load_series("PANW"), load_series("^GSPC")
DATES = B.earnings_weeks("2023-08-21", B.LAST_BUILT, sorted(B.trading_days("^GSPC")), F0["prints"])
assert len(DATES) == 174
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


def set_year(y, eps="GAAP"):
    """One year in the EPS history of every vintage and Q4 release that reports it: at GAAP on that filing's own share basis, or a list of
    (published from, value)."""
    def value(rec, pub):
        return rec if eps == "GAAP" else [v for d, v in eps if d <= pub][-1]

    def fn(f):
        for v in f["history_vintages"]:
            if y in v["eps_gaap"] and v["eps_normalized"]:
                v["eps_excluded"].pop(y, None)
                v["eps_normalized"][y] = v["eps_gaap"][y] = value(v["eps_gaap"][y], v["published"])
                v["one_off_tests"] = {}
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and str(a["fy"]) == y:
                x = value(a["eps_gaap"], p["published"])
                a.update(eps=x, eps_gaap=x, excluded=False, one_off_test={"kept": True})
    return fn


def both(*fns):
    return lambda f: [fn(f) for fn in fns]


def guides(fn):
    def go(f):
        for p in f["prints"]:
            g = p["guide"]
            new = fn(p, g)
            g["growth"] = list(new)
    return go


def latest_quarter(p, g):
    return [p["revenue_pct"], p["revenue_pct"]]


def dollar(p, g):
    """The dollar range on the year-ago quarter's published revenue, to a tenth (the META rule)."""
    q, y = g["period"].split(" FY")
    base = {(x["fy"] - 1, x["q"]): x["raw"]["rev_prior_m"] for x in F0["prints"]}
    base.update({(x["fy"], x["q"]): x["raw"]["rev_m"] for x in F0["prints"]})
    return [round((v * 1000 / base[(int(y) - 1, int(q[1]))] - 1) * 100, 1) for v in g["revenue_usd_b"]]


def one_share_count(f):
    for v in f["history_vintages"]:
        v["diluted_shares_m"] = {y: 700.0 for y in v["diluted_shares_m"]}
    for p in f["prints"]:
        if p.get("fy_actual"):
            p["fy_actual"]["diluted_shares_m"] = 700.0


def signals_at(col):
    e = E0
    for k, key in (("sub", "sub_pct"), ("deferred", "deferred_pct"), ("gross_margin", "gross_margin_bp"), ("opex_gap", "opex_gap_pp"), ("op_margin", "op_margin_bp")):
        old, v = f'float(LATEST["{key}"])', B.ENGINE_THRESHOLDS[k][col]
        assert e.count(old) == 1, key
        e = e.replace(old, repr(float(v)))
    return e


def flat_bull():
    """BULL and XBULL at BASE's rate: no EPS growth measured across the excluded year."""
    e = E0
    for old, new in (("if len(_FY) > 1 else None\n_RUNS", "if False else None\n_RUNS"), ("for y in _FY[1:] if y - 2 in EPS_NORM]   # runs", "for y in ()]   # runs")):
        assert e.count(old) == 1, old
        e = e.replace(old, new)
    return e


def no_2014():
    """Rule T without FY2014, the year of the litigation settlement: nine annual values."""
    e = E0
    for k, r in F0["rule_t"].items():
        v = sorted((x for y, x in r["values"].items() if y != "2014"), reverse=r["lower_is_better"])      # worst first
        rd = lambda x: float(math.floor(x / r["unit"] + 0.5) * r["unit"])
        new = (rd(v[0] + (v[0] - v[4])), rd(v[0]), rd(v[4]), rd(v[-1]))
        old = ", ".join(repr(float(x)) for x in B.ENGINE_THRESHOLDS[k])
        assert e.count(old) == 1, (k, old)
        e = e.replace(old, ", ".join(repr(x) for x in new))
    return e


NG = {"2023": [("2023", 4.44), ("2024-12-16", 2.22)], "2024": [("2024", 5.67), ("2024-12-16", 2.835)], "2025": [("2025", 3.34)], "2026": [("2026", 3.84)]}
CASES = {
    "base": (None, E0),
    "FY2026 kept at GAAP ($0.40): the notes' fair value changes read as recurring": (set_year("2026"), E0),
    "FY2024 kept at GAAP ($7.28, $3.64 after the split)": (set_year("2024"), E0),
    "FY2024 and FY2026 kept at GAAP": (both(set_year("2024"), set_year("2026")), E0),
    "the company's non-GAAP EPS in every year ($4.44, $5.67, $3.34, $3.84)": (both(*(set_year(y, v) for y, v in NG.items())), E0),
    "BULL and XBULL at BASE's rate (no EPS CAGR across FY2024)": (None, flat_bull()),
    "BASE on the dollar range over the year-ago quarter": (guides(dollar), E0),
    "BASE on the fiscal-year guide's growth": (guides(lambda p, g: g["year_growth"]), E0),
    "BASE on the latest quarter's growth, no guide": (guides(latest_quarter), E0),
    "no net share change in BASE": (one_share_count, E0),
    "rule T without FY2014": (None, no_2014()),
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
