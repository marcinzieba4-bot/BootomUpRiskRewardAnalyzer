#!/usr/bin/env python3
"""How far each VRTX 2022-2026 judgement call moves the classes (retro/README.md, "VRTX 2022-2026"): the built dates rebuilt with one encoding
changed, in a temporary folder, and classified offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/vrtx/sens_vrtx_2226.py
"""
import collections
import contextlib
import copy
import io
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
E0 = open(B.ENGINE, encoding="utf-8").read()
RAW, SPX, PX = load_series("VRTX"), load_series("^GSPC"), B.trading_days("VRTX")
DATES = [d for d in weekly_dates("2022-01-01", "2026-12-18", sorted(SPX), F0["prints"]) if not B.gate(d, F0, PX)]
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


HIST = ("eps_normalized", "eps_excluded", "revenue_usd_b", "product_usd_b", "diluted_shares_m")


def history_from(start):
    def fn(f):
        for v in f["history_vintages"]:
            if "eps_normalized" in v:
                v["history_start"] = start
                for k in HIST:
                    v[k] = {y: x for y, x in v[k].items() if int(y) >= start}
    return fn


def year_kept(y, eps):          # an excluded year put back at a figure
    def fn(f):
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and a["fy"] == y:
                a.update(distorted=False, eps_gaap=eps)
                a.pop("loss", None)
        f["one_off_tests"] = [t for t in f["one_off_tests"] if t["fy"] != y] + [
            {"published": next(p["published"] for p in f["prints"] if p.get("fy_actual", {}).get("fy") == y), "source": "SENS", "fy": y, "income_m": 1.0,
             "eps_diluted": eps, "lines": [], "one_off_adjustment_m": 0, "income_without_m": 1.0, "distorted": False, "figure_without_published": None}]
        for v in f["history_vintages"]:
            if v.get("eps_excluded", {}).pop(str(y), None):
                v["eps_normalized"][str(y)] = eps
    return fn


NG = {2017: 1.95, 2018: 4.08, 2019: 5.33, 2020: 10.32, 2021: 13.02, 2022: 14.88, 2023: 15.23, 2024: 0.42, 2025: 18.40}


def company_eps(f):             # the company's own non-GAAP EPS in every year (it removes stock-based compensation; 2024 keeps the Alpine charge)
    for y in (2018, 2024):
        year_kept(y, NG[y])(f)
    for t in f["one_off_tests"]:
        if t["fy"] in NG:
            t["eps_diluted"] = NG[t["fy"]]
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["eps_gaap"] = NG[p["fy"]]
    for v in f["history_vintages"]:
        if "eps_normalized" in v:
            v["eps_normalized"] = {y: NG[int(y)] for y in v["eps_normalized"]}


def no_guide(f):
    for g in f["guides"]:
        g.update(field=False, why="unused in this sensitivity")


def rd_alone(f):                # R&D without acquired in-process R&D, where the release splits them
    for p in f["prints"]:
        r = p["raw"]
        if "aiprd_m" in r:
            r["rd_m"], r["rd_prior_m"] = round(r["rd_m"] - r["aiprd_m"], 3), round(r["rd_prior_m"] - r["aiprd_prior_m"], 3)
            p["rd_pct"] = round(round((r["rd_m"] / r["rd_prior_m"] - 1) * 100, 2), 1)
            p["opex_gap_pp"] = round(round(((r["rd_m"] + r["sga_m"]) / (r["rd_prior_m"] + r["sga_prior_m"]) - 1) * 100
                                           - (r["rev_m"] / r["rev_prior_m"] - 1) * 100, 2), 1)


if __name__ == "__main__":
    bb = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
    assert E0.count(bb) == 1
    A = "2022-01-01"
    loss = next(p for p in F0["prints"] if p["quarter"] == "Q4 2024")["fy_actual"]
    clean24 = round((loss["net_income_m"] + 4423.2) / 260.9, 2)      # the Alpine charge (FY2024 10-K) added back, on the company's non-GAAP shares
    J = [("main", F0, E0, A), ("every signal at its BEAR value", F0, signals_at(0), A), ("every signal at its XBULL value", F0, signals_at(3), A),
         ("no net share change in BASE", F0, E0.replace(bb, "BUYBACK           = 0.0"), A),
         ("the history from FY2019 (2017 excluded)", with_facts(history_from(2019)), E0, A),
         ("FY2018 kept at GAAP $8.09", with_facts(year_kept(2018, 8.09)), E0, A),
         (f"FY2024 kept at ${clean24:.2f}, the Alpine charge added back", with_facts(year_kept(2024, clean24)), E0, "2025-02-11"),
         ("FY2024 takes the years before it: the history from FY2025", with_facts(history_from(2025)), E0, "2026-02-13"),
         ("the company's non-GAAP EPS every year", with_facts(company_eps), E0, A),
         ("R&D without acquired in-process R&D", with_facts(rd_alone), E0, A),
         ("no guide used (BASE the latest quarter's revenue growth)", with_facts(no_guide), E0, A)]
    with Pool(4) as pool:
        R = dict(pool.map(classify, J, chunksize=1))
    m = R.pop("main")
    print("main:", dict(collections.Counter(x[0] for x in m.values())), dict(collections.Counter(x[1] for x in m.values())))
    for name, r in R.items():
        ch = [d for d in r if r[d][0] != m[d][0]]
        mv = collections.Counter(f"{m[d][0]} to {r[d][0]}" for d in ch)
        print(f"{name}: {len(ch)} of {len(r)} classes {dict(mv)}" + (f" ({ch[0]} .. {ch[-1]})" if ch else "") + f", {sum(r[d][1] != m[d][1] for d in r)} tiers")
