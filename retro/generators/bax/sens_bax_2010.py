#!/usr/bin/env python3
"""How far each BAX 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/bax/sens_bax_2010.py <scratch-out> [first last]     # a slice of the variants, to run slices side by side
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
dates = B.weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def with_source(old, new):
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_bax_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
    return m


def eps_years(f, new):
    """Every year of every vintage, and each Q4 release's own year, at new(year, figure without special items)."""
    for v in f["history_vintages"]:
        if v["published"] >= "2009":
            v["eps_normalized"] = {y: new(int(y), e) for y, e in v["eps_normalized"].items()}
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["eps_normalized"] = new(p["fy_actual"]["fy"], p["fy_actual"]["eps_normalized"])


def signals_at(vals):
    i, j = engine0.index("SIGNALS = ["), engine0.index('(THEME_SIGNAL_NAME, "/4"')
    b = engine0[i:j]
    b = b.replace('round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["gross_margin_bp"])', str(vals[3]))
    for k, v in zip(("cc_pct", "eps_pct", "sales_pct", None, "bio_cc_pct"), vals):
        if k:
            assert b.count(f'_f(LATEST["{k}"])') == 1
            b = b.replace(f'_f(LATEST["{k}"])', str(v))
    return engine0[:i] + b + engine0[j:]


WIN = 'window = [d for d in days if d > minus_years(as_of, 10)'
REPORTED = {int(y): e for v in facts0["history_vintages"] for y, e in v["eps_reported"].items() if v["published"] >= "2009"}
IPRD = {2000: 0.30, 2001: 0.40, 2002: 0.25, 2007: 0.06, 2010: 0.04}   # sens_bax.py's figures, and the Q4 FY10 release's for 2010
OPT = {2009: 0.09, 2010: 0.28, 2011: 0.22, 2012: 0.18}                # the Q4 releases' per-share effect of business (or cost) optimization


def variant(name):
    f, e, m = copy.deepcopy(facts0), engine0, B
    if name == "reported EPS throughout, no year excluded":
        eps_years(f, lambda y, x: REPORTED[y])
    elif name == "reported EPS, 2004 excluded as distorted (the history from FY2005)":
        eps_years(f, lambda y, x: REPORTED[y])
        for v in f["history_vintages"]:
            v["pe_window_start"] = "2005-01-01"
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                v[k] = {y: x for y, x in v[k].items() if int(y) >= 2005}
    elif name == "in-process research and development kept in":
        eps_years(f, lambda y, x: round(x - IPRD.get(y, 0), 2))
    elif name == "business optimization kept in (FY2009-FY2012)":
        eps_years(f, lambda y, x: round(x - OPT.get(y, 0), 2))
    elif name == "the last full year's EPS instead of the year's range":
        m = with_source("    eps_now = round((lo + hi) / 2, 3)\n", "    eps_now = eps_hist[last_fy]\n")
    elif name == "the next-quarter guides of 2013 without Gambro (6%; 14-15% less its $400 million)":
        q4 = next(p for p in f["prints"] if p["quarter"] == "Q4 FY12")["raw"]["rev_m"]
        for g in f["guides"]:
            if g["q_period"] == "Q3 FY13":
                g["q_guide_cc"] = [6, 6]
            elif g["q_period"] == "Q4 FY13":
                g["q_guide_cc"] = [round(x - 400 / q4 * 100, 1) for x in g["q_guide_cc"]]
    elif name == "the year's sales guide instead of the next quarter's":
        for g in f["guides"]:
            g["q_guide_cc"] = g["rev_guide_cc"]
    elif name == "the latest quarter's growth at constant rates instead of the guide":
        by = {p["quarter"]: p for p in f["prints"]}
        for g in f["guides"]:
            g["q_guide_cc"] = [by[g["doc"][:7]]["cc_pct"]] * 2
    elif name == "BASE at 0% growth on every date":
        for g in f["guides"]:
            g["q_guide_cc"] = [0, 0]
    elif name == "Q1 and Q3 of 2010 as released, not as their 10-Qs report them":
        for p in f["prints"]:
            p.pop("restated", None)
    elif name == "the recall charge out of net sales and cost (Q1 FY10 as released, Q1 FY11 against it)":
        p0, p1 = (next(p for p in f["prints"] if p["quarter"] == q) for q in ("Q1 FY10", "Q1 FY11"))
        p0.pop("restated")
        r = p1["raw"]
        r.update(rev_prior_m=3140.0, cost_prior_m=1509.0, cc_pct=5.0)      # the release's own adjusted column and row
        mg = lambda c, n: round((n - c) / n * 100, 2)
        p1.update(sales_pct=round((r["rev_m"] / 3140 - 1) * 100, 1), cc_pct=5.0, gross_margin_bp=round((mg(r["cost_m"], r["rev_m"]) - mg(1509, 3140)) * 100, 1))
    elif name.startswith("a P/E window of"):
        m = with_source(WIN, WIN.replace("10)", name.split()[4] + ")"))
    elif name == "every data signal at BEAR":
        e = signals_at((-8.0, -30.0, -2.0, -680.0, -14.0))
    elif name == "every data signal at XBULL":
        e = signals_at((16.0, 20.0, 13.0, 410.0, 22.0))
    elif name != "main":
        raise SystemExit(name)
    out, res = os.path.join(OUT, re.sub(r"\W+", "_", name)), {}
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


NAMES = ["reported EPS throughout, no year excluded", "reported EPS, 2004 excluded as distorted (the history from FY2005)",
         "in-process research and development kept in", "business optimization kept in (FY2009-FY2012)",
         "the last full year's EPS instead of the year's range", "the next-quarter guides of 2013 without Gambro (6%; 14-15% less its $400 million)",
         "the year's sales guide instead of the next quarter's", "the latest quarter's growth at constant rates instead of the guide",
         "BASE at 0% growth on every date", "Q1 and Q3 of 2010 as released, not as their 10-Qs report them",
         "the recall charge out of net sales and cost (Q1 FY10 as released, Q1 FY11 against it)", "a P/E window of 5 years", "a P/E window of 3 years",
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
