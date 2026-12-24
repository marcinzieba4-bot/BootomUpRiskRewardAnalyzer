#!/usr/bin/env python3
"""How far each ABNB judgement call moves the classes: rebuild the 201 dates with one encoding changed (in memory, into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. Four processes, under a minute.

    python3 retro/generators/abnb/sens_abnb.py <scratch-out>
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
import build_abnb as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series  # noqa: E402

OUT = sys.argv[1]
with open(B.FACTS, encoding="utf-8") as fh:
    F0 = json.load(fh)
with open(B.ENGINE, encoding="utf-8") as fh:
    E0 = fh.read()
RAW, SPX = load_series("ABNB"), load_series("^GSPC")
DATES = B.earnings_weeks("2023-02-13", B.LAST_BUILT, sorted(B.trading_days("^GSPC")), F0["prints"])
assert len(DATES) == 201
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


def set_year(y, eps):
    """One year's EPS in the history of every vintage and Q4 letter that reports it (None: out of it)."""
    def fn(f):
        for v in f["history_vintages"]:
            if y in v["eps_gaap"] and v["eps_normalized"]:
                v["eps_normalized"].pop(y, None)
                v["eps_excluded"].pop(y, None)
                if eps is None:
                    v["eps_excluded"][y] = "SENSITIVITY"
                else:
                    v["eps_normalized"][y] = v["eps_gaap"][y] = eps
                v["one_off_tests"] = {}
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and str(a["fy"]) == y:
                a.update(eps=eps, excluded=eps is None, excluded_note="SENSITIVITY", one_off_test={"kept": eps is not None})
                if eps is not None:
                    a["eps_gaap"] = eps
    return fn


def guides(fn):
    def go(f):
        for p in f["prints"]:
            g = p["guide"]
            new = fn(p, g)
            g.update(growth_ex_fx=list(new), growth=list(new))
    return go


def latest_quarter(p, g):
    return [p["revenue_pct"], p["revenue_pct"]]


def dollar(p, g):
    """The dollar range on the year-ago quarter's published revenue, to a tenth (the META rule), at spot."""
    y, q = int(g["period"][-4:]) - 1, g["period"][:2]
    base = {"Q1 2022": 1509.0, "Q2 2022": 2104.0, "Q3 2022": 2884.0, "Q4 2022": 1902.0}      # as the letters' year-ago columns print them
    base.update({x["quarter"]: x["raw"]["rev_m"] for x in F0["prints"]})
    return [round((v * 1000 / base[f"{q} {y}"] - 1) * 100, 1) for v in g["revenue_usd_b"]]


def one_share_count(f):
    for v in f["history_vintages"]:
        v["diluted_shares_m"] = {y: 650.0 for y in v["diluted_shares_m"]}
    for p in f["prints"]:
        if p.get("fy_actual"):
            p["fy_actual"]["diluted_shares_m"] = 650.0


def signals_at(col):
    e = E0
    for k, key in (("nights", "nights_pct"), ("adr", "adr_pct"), ("revenue", "revenue_pct"), ("gross_margin", "gross_margin_bp"), ("op_margin", "op_margin_bp")):
        old, v = f'float(LATEST["{key}"])', B.ENGINE_THRESHOLDS[k][col]
        assert e.count(old) == 1, key
        e = e.replace(old, repr(float(min(v, B.ENGINE_THRESHOLDS[k][1] - 1) if col == 0 else v)))
    return e


def no_pandemic():
    """Rule T without 2020 and 2021 (the pandemic's fall and rebound): five annual values."""
    e = E0
    rt = {k: dict(v, values={y: x for y, x in v["values"].items() if y not in ("2020", "2021")}) for k, v in F0["rule_t"].items()}
    import math
    for k, r in rt.items():
        v = sorted(r["values"].values())
        n, u = len(v), r["unit"]
        med = v[n // 2]
        rd = lambda x: float(math.floor(x / u + 0.5) * u)
        new = (rd(v[0] + (v[0] - med)), rd(v[0]), rd(med), rd(v[-1]))
        old = ", ".join(repr(float(x)) for x in B.ENGINE_THRESHOLDS[k])
        assert e.count(old) == 1, (k, old)
        e = e.replace(old, ", ".join(repr(x) for x in new))
    return e


CASES = {
    "base": (None, E0),
    "2023 kept at GAAP ($7.24): the net reading of the mirror test": (set_year("2023", 7.24), E0),
    "2023 at $4.38, the company's Adjusted Net Income ($2.9 billion) over the year's diluted shares (derived)": (set_year("2023", round(2900 / 662, 2)), E0),
    "BASE on the growth as stated, no currency effect taken out": (guides(lambda p, g: g["growth_stated"]), E0),
    "BASE on the dollar range over the year-ago quarter": (guides(dollar), E0),
    "BASE on the latest quarter's reported growth, no guide": (guides(latest_quarter), E0),
    "no net buyback in BASE": (one_share_count, E0),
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
