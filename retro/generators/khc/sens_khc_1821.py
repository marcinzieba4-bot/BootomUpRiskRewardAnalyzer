#!/usr/bin/env python3
"""How far each KHC 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read. Four processes, under a minute.

    python3 retro/generators/khc/sens_khc_1821.py <scratch-out>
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

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_khc as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series  # noqa: E402

OUT = sys.argv[1]
B.WINDOW_GAPS = {2015, 2017, 2018, 2019, 2020}   # the encodings below exclude other years too
with open(B.FACTS, encoding="utf-8") as fh:
    F0 = json.load(fh)
with open(B.ENGINE, encoding="utf-8") as fh:
    E0 = fh.read()
RAW, SPX = load_series("KHC"), load_series("^GSPC")
DATES = B.earnings_weeks("2018-01-01", "2021-12-31", sorted(B.trading_days("^GSPC")), F0["prints"])
assert len(DATES) == 209
TAX = T.load_taxonomy()
# the company's Adjusted EPS as the Q4 releases print it (display figures of the fact sheet), and the year's test
ADJ = {str(p["fy_actual"]["fy"]): p["fy_actual"]["one_off_test"].get("eps_company", p["fy_actual"]["one_off_test"]["core_ps"])
       for p in F0["prints"] if p.get("fy_actual")}


def classify_all(facts, engine, tag):
    out, res = os.path.join(OUT, tag), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in DATES:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            B.build(d, facts, RAW, SPX, engine, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], TAX)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"], g["RESULT"]["adj_gap"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def edit(fn):
    f = copy.deepcopy(F0)
    fn(f)
    return f


def set_year(y, eps):
    """One year's EPS in the history of every vintage and Q4 release that reports it (None: out of it)."""
    def fn(f):
        for v in f["history_vintages"]:
            if y in v["eps_gaap"] and y in {**v["eps_normalized"], **v["eps_excluded"]}:
                for k in ("eps_normalized", "eps_excluded"):
                    v[k].pop(y, None)
                if eps is None:
                    v["eps_excluded"][y] = "SENSITIVITY"
                    if v["check_year"] == int(y):
                        v["check_year"] = int(max(v["eps_normalized"]))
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


def many(*fns):
    return lambda f: [fn(f) for fn in fns]


def base_on(key):
    def fn(f):
        for p in f["prints"]:
            p["raw"]["fx_pp"] = 0.0 if key == "reported" else round(p["raw"]["stated_pct"] - p["raw"]["organic"], 1)
            p.update(B.derived(p["raw"]))
    return fn


def drop(field, years):
    def fn(f):
        for v in f["history_vintages"]:
            v[field] = {y: x for y, x in v.get(field, {}).items() if y not in years}
        key = {"diluted_shares_m": "diluted_shares_m", "revenue_usd_b": "revenue_m"}[field]
        for p in f["prints"]:       # a dropped Q4 year repeats the year before it, so no rule sees a change (it stands until the 10-K only)
            a = p.get("fy_actual")
            if a and str(a["fy"]) in years:
                a[key] = next(q["fy_actual"][key] for q in f["prints"] if q.get("fy_actual", {}).get("fy") == a["fy"] - 1)
    return fn


def signals_at(col):
    e = E0
    for k, key in (("volume", "volume_pct"), ("price", "price_pct"), ("organic", "organic_pct"), ("gross_margin", "gross_margin_bp"),
                   ("op_margin", "op_margin_bp")):
        old, v = f'float(LATEST["{key}"])', B.ENGINE_THRESHOLDS[k][col]
        assert e.count(old) == 1, key
        e = e.replace(old, repr(float(min(v, B.ENGINE_THRESHOLDS[k][1] - 1) if col == 0 else v)))
    return e


def no_op_margin():
    old = 'float(LATEST["op_margin_bp"])'
    assert E0.count(old) == 1
    return E0.replace(old, "0.0")


def cut_early(f):
    f["dividends"][-1].update(published="2019-02-22", source="KHC19")


V = {"main": (None, E0),
     "the company's Adjusted EPS every year": (many(*(set_year(y, ADJ[y]) for y in ("2016", "2017", "2018", "2019", "2020"))), E0),
     "2017 and 2018 at Adjusted EPS, the rest as built": (many(set_year("2017", ADJ["2017"]), set_year("2018", ADJ["2018"])), E0),
     "2017 alone at Adjusted EPS": (set_year("2017", ADJ["2017"]), E0),
     "2018 alone at Adjusted EPS": (set_year("2018", ADJ["2018"]), E0),
     "2017 kept at GAAP": (set_year("2017", 8.95), E0),
     "2019 at Adjusted EPS": (set_year("2019", ADJ["2019"]), E0),
     "2019 excluded as distorted": (set_year("2019", None), E0),
     "2020 excluded": (set_year("2020", None), E0),
     "2020 kept at GAAP": (set_year("2020", 0.29), E0),
     "BASE on net sales growth as reported": (base_on("reported"), E0),
     "BASE on organic growth": (base_on("organic"), E0),
     "the loss year's share count left out": (drop("diluted_shares_m", ("2018",)), E0),
     "net sales of the excluded years left out": (drop("revenue_usd_b", ("2017", "2018")), E0),
     "the dividend cut from the Q4 2018 release": (cut_early, E0),
     "the operating margin signal at its BASE value": (None, no_op_margin()),
     "every signal at its BEAR value": (None, signals_at(0)), "every signal at its XBULL value": (None, signals_at(3))}


def run(name):
    fn, e = V[name]
    return name, classify_all(edit(fn) if fn else F0, e, "v" + str(list(V).index(name)))


if __name__ == "__main__":
    with mp.get_context("fork").Pool(4) as pool:
        res = dict(pool.imap_unordered(run, V))
    base = res["main"]
    for n in (0, 1):
        print("main:", {x: sum(v[n] == x for v in base.values()) for x in sorted({v[n] for v in base.values()})})
    print("main: adjusted gap", min(v[2] for v in base.values()), "to", max(v[2] for v in base.values()))
    for name in list(V)[1:]:
        ch, mv = [d for d in DATES if res[name][d][0] != base[d][0]], {}
        for d in ch:
            k = f"{base[d][0]}->{res[name][d][0]}"
            mv[k] = mv.get(k, 0) + 1
        print(f"{name}: {len(ch)} classes, {sum(base[d][1] != res[name][d][1] for d in DATES)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}")
