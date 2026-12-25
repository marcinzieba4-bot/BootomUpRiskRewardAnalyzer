#!/usr/bin/env python3
"""How far each BAX 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/bax/sens_bax_2014.py <scratch-out> [first last]     # a slice of the variants, to run slices one after another
"""
import contextlib
import copy
import functools
import io
import json
import os
import re
import runpy
import shutil
import sys
import types
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_bax as B  # noqa: E402
import retro_tool as T  # noqa: E402

facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("BAX"), B.load_series("^GSPC")
dates = B.weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def with_source(*pairs):
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_bax_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def signals_at(vals):
    i, j = engine0.index("SIGNALS = ["), engine0.index('(THEME_SIGNAL_NAME, "/4"')
    b = engine0[i:j]
    b = b.replace('round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["gross_margin_bp"])', str(vals[3]))
    for k, v in zip(("cc_pct", "eps_pct", "sales_pct", None, "bio_cc_pct"), vals):
        if k:
            assert b.count(f'_f(LATEST["{k}"])') == 1
            b = b.replace(f'_f(LATEST["{k}"])', str(v))
    return engine0[:i] + b + engine0[j:]


new = lambda xs: [x for x in xs if x["published"] > "2013-12-31"]
by_q = lambda f: {p["quarter"]: p for p in f["prints"]}
WIN = "if d > minus_years(as_of, 10) and (not h"
SCALE = "        px = {d: (tuple(v * dist[\"yahoo_factor\"] for v in hlc) if d < dist[\"effective\"] else hlc) for d, hlc in px.items()}\n"
PE = "    pe = {d: px[d][2] / eps[fy(d)] for d in window}\n"
AFTER = "2015-07-01"
# amortization per share in the company's figure: the Q4 releases (a year), and each guide's own sentence or table
AM_Y = {2014: 0.26, 2015: 0.23, 2016: 0.21}
AM_G = {"Q4 FY13": 0.25, "Q1 FY14": 0.26, "Q2 FY14": 0.26, "Q3 FY14": 0.27, "Q4 FY15": 0.23, "Q1 FY16": 0.21, "Q2 FY16": 0.22, "Q3 FY16": 0.22,
        "Q4 FY16": 0.18, "Q1 FY17": 0.20, "Q2 FY17": 0.19, "Q3 FY17": 0.19}
AM_14R = 0.24                                                             # fiscal 2014 without the distributed business


def company_basis(f, amort_in):
    """EPS from fiscal 2014 at the company's figure (amort_in: with the amortization it prints put back): history, ranges and the signal."""
    y_, g_ = (AM_Y, AM_G) if amort_in else ({}, {})
    full = {2014: 4.90, 2015: 1.38, 2016: 1.96}
    r14 = round(1.28 - (AM_14R if amort_in else 0), 2)
    val = lambda y, without: r14 if y == 2014 and without else round(full[y] - y_.get(y, 0), 2)
    for v in new(f["history_vintages"]):
        w = "without" in v
        for y in full:
            if str(y) in v["revenue_usd_b"]:
                v["eps_normalized"][str(y)] = val(y, w)
                v.get("eps_excluded", {}).pop(str(y), None)
    for p in new(f["prints"]):
        a = p.get("fy_actual")
        if a and a["fy"] >= 2014:
            a.pop("excluded", None)
            a["eps_normalized"] = val(a["fy"], False)
            for ry, rv in a.get("restates", {}).items():
                if "eps_normalized" in rv:
                    rv["eps_normalized"] = r14
        r = p["raw"]
        if "adj_eps" in r:
            r["eps_q"], r["eps_q_prior"] = r["adj_eps"], r["adj_eps_prior"]
            p.update(eps_q=r["eps_q"], eps_q_prior=r["eps_q_prior"], eps_pct=round((r["eps_q"] / r["eps_q_prior"] - 1) * 100 + 0.0, 1))
    for g in new(f["guides"]):
        if "eps_guide_amort" in g:
            am = g_.get(g["doc"][:7], 0)
            g["eps_guide"] = [round(x - am, 2) for x in g["eps_guide_amort"]]
            g["eps_guide_note"] = "variant"


def variant(name):
    f, e, m = copy.deepcopy(facts0), engine0, B
    if name == "the company's EPS without amortization from FY2014, its ranges as guides":
        company_basis(f, False)
    elif name == "FY2014 on without one-offs and with amortization (derived: the company's figure less the amortization it prints)":
        company_basis(f, True)
    elif name == "reported EPS in every year of the history":
        for v in f["history_vintages"]:
            v["eps_normalized"] = {y: (v["eps_reported"][y] if y != "2014" or v.get("published") != "2015-10-27" else x) for y, x in v["eps_normalized"].items()}
        for p in f["prints"]:
            if p["quarter"] == "Q4 FY13":
                p["fy_actual"]["eps_normalized"] = 3.66
    elif name == "the last full year's EPS on every date":
        for g in f["guides"]:
            g.pop("eps_guide", None)
            g.setdefault("eps_unused", "variant")
    elif name == "the GAAP ranges of 2016 used, gains in":
        for g in f["guides"]:
            if g["fy"] == 2016:
                g["eps_guide"] = [float(x) for x in re.findall(r"\$([\d.]+\d) to \$([\d.]+\d) per diluted share for full-year 2016", g["eps_quote"])[0]]
                g["eps_guide_note"] = "variant"
    elif name == "FY2016 kept at $9.01":
        for p in f["prints"]:
            p.get("fy_actual", {}).pop("excluded", None)
        v = f["history_vintages"][-1]
        v["eps_normalized"]["2016"] = 9.01
        del v["eps_excluded"]["2016"]
    elif name == "FY2013 kept at $0.57 once restated":
        for v in f["history_vintages"]:
            if v.get("eps_excluded", {}).pop("2013", None):
                v["eps_normalized"]["2013"] = 0.57
    elif name == "the 8-K of 2015-10-27 not used (FY2014 with the business to February 2016)":
        f["history_vintages"] = [v for v in f["history_vintages"] if v["source"] != "BX75"]
        m = with_source(('assert latest["bio_cc_pct"] is not None or h.get("without")', "assert True"))
    elif name == "the distribution read as a split (Yahoo's factor kept)":
        m = with_source((SCALE, ""))
    elif name == "the P/E window from the distribution on":
        m = with_source((WIN, f'if d > minus_years(as_of, 10) and (not dist or d >= "{AFTER}") and (not h'))
    elif name == "one footing: window days of the restated years priced without the business":
        m = with_source((PE, '    first = min((y for y in eps if y >= (2014 if h["published"] < "2016-02-26" else 2011)), default=9999) if h.get("without") else 9999\n'
                             '    pe = {d: px[d][2] / (1.841 if dist and d < dist["effective"] and fy(d) >= first else 1) / eps[fy(d)] for d in window}\n'))
    elif name == "the history and the window from FY2011 once restated (no seam)":
        for v in f["history_vintages"]:
            if v["published"] >= "2016-02-26":
                v["pe_window_start"] = "2011-01-01"
                for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                    v[k] = {y: x for y, x in v[k].items() if int(y) >= 2011}
    elif name == "Gambro out of the sales guides (November 2013 to October 2014)":
        q = by_q(f)
        less = {"Q4 FY13": 400 / 3753, "Q1 FY14": 400 / q["Q1 FY14"]["raw"]["rev_prior_m"], "Q2 FY14": 408 / q["Q2 FY14"]["raw"]["rev_prior_m"], "Q3 FY14": (391 - 100) / 3774}
        for g in f["guides"]:
            if g["q_period"] in less:
                g["q_guide_cc"] = [round(x - 100 * less[g["q_period"]], 1) for x in g["q_guide_cc"]]
    elif name == "the new dividend rate from the distribution's day":
        f["dividends"].append({"published": AFTER, "source": "BX73", "quarterly": 0.115, "quote": "variant", "note": "variant"})
        f["dividends"].sort(key=lambda d: d["published"])
    elif name == "the latest quarter's growth at constant rates instead of the guide":
        by = by_q(f)
        for g in f["guides"]:
            g["q_guide_cc"] = [by[g["doc"][:7]]["cc_pct"]] * 2
    elif name == "BASE at 0% growth on every date":
        for g in f["guides"]:
            g["q_guide_cc"] = [0, 0]
    elif name.startswith("a P/E window of"):
        m = with_source((WIN, WIN.replace("10)", name.split()[4] + ")")))
    elif name == "every data signal at BEAR":
        e = signals_at((-8.0, -30.0, -2.0, -680.0, -14.0))
    elif name == "every data signal at XBULL":
        e = signals_at((16.0, 20.0, 13.0, 410.0, 22.0))
    elif name != "main":
        raise SystemExit(name)
    out, res = os.path.join(OUT, re.sub(r"\W+", "_", name)[:60]), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()):
            m.build(d, f, raw, spx, e, out)
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


NAMES = ["the company's EPS without amortization from FY2014, its ranges as guides",
         "FY2014 on without one-offs and with amortization (derived: the company's figure less the amortization it prints)",
         "reported EPS in every year of the history", "the last full year's EPS on every date", "the GAAP ranges of 2016 used, gains in", "FY2016 kept at $9.01",
         "FY2013 kept at $0.57 once restated", "the 8-K of 2015-10-27 not used (FY2014 with the business to February 2016)",
         "the distribution read as a split (Yahoo's factor kept)", "the P/E window from the distribution on",
         "one footing: window days of the restated years priced without the business", "the history and the window from FY2011 once restated (no seam)",
         "Gambro out of the sales guides (November 2013 to October 2014)", "the new dividend rate from the distribution's day",
         "the latest quarter's growth at constant rates instead of the guide", "BASE at 0% growth on every date", "a P/E window of 5 years", "a P/E window of 3 years",
         "every data signal at BEAR", "every data signal at XBULL"]
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    T.chart = functools.lru_cache(None)(T.chart)
    names = ["main"] + (NAMES[int(sys.argv[2]):int(sys.argv[3])] if len(sys.argv) > 3 else NAMES)
    with ProcessPoolExecutor(4) as ex:
        R = dict(zip(names, ex.map(variant, names)))
    base = R.pop("main")
    count = lambda k: {s: sum(v[k] == s for v in base.values()) for s in sorted({v[k] for v in base.values()})}
    print("main:", count(0), count(1))
    for n, r in R.items():
        ch = [d for d in dates if r[d][0] != base[d][0]]
        mv = {}
        for d in ch:
            mv[f"{base[d][0]}->{r[d][0]}"] = mv.get(f"{base[d][0]}->{r[d][0]}", 0) + 1
        print(f"{n}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {mv or ''} {(ch[0], ch[-1]) if ch else ''}")
