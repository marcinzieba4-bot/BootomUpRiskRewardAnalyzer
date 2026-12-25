#!/usr/bin/env python3
"""How far each BAX 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in a scratch folder) and classify
offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/bax/sens_bax.py <scratch-out>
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
dates = B.weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def with_source(old, new):
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_bax_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
    return m


def eps_years(f, new, prints=None):
    for v in f["history_vintages"]:
        for y in v["eps_normalized"]:
            v["eps_normalized"][y] = new(int(y), v)
    for p in f["prints"]:
        if "fy_actual" in p and prints:
            p["fy_actual"]["eps_normalized"] = prints[p["fy_actual"]["fy"]]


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
PRE = 2.0                                     # fiscal 1997-1998 are stored before the 2001 split where the vintage's source is
IPRD = {2000: 0.30, 2001: 0.40, 2002: 0.25}    # the FY2002 10-K's per-share effect of in-process research and development and other special charges
IPR7 = {2007: 0.06}                            # the Q4 FY07 release's per-share effect of in-process research and development charges


def reported(y, v):
    r = v["eps_reported"][str(y)]
    return r * PRE if v["eps_published"][str(y)] < "2001-05-31" else r


def variant(name):
    f, e, m = copy.deepcopy(facts0), engine0, B
    if name == "reported EPS throughout, no year excluded":
        eps_years(f, reported, {2007: 2.61, 2008: 3.16})
    elif name == "reported EPS, distorted years excluded (the history from FY2005)":
        eps_years(f, reported, {2007: 2.61, 2008: 3.16})
        for v in f["history_vintages"]:
            v["pe_window_start"] = "2005-01-01"
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                v[k] = {y: x for y, x in v[k].items() if int(y) >= 2005}
    elif name == "in-process research and development kept in (FY2000-FY2002, FY2007)":
        eps_years(f, lambda y, v: round(v["eps_normalized"][str(y)] - {**IPRD, **IPR7}.get(y, 0), 2), {2007: 2.73, 2008: 3.38})
    elif name == "FY1998 at $2.34 (divestiture gains out too)":
        eps_years(f, lambda y, v: 2.34 if y == 1998 else v["eps_normalized"][str(y)])
    elif name == "the last full year's EPS instead of the year's range":
        m = with_source("    eps_now = round((lo + hi) / 2, 3)\n", "    eps_now = eps_hist[last_fy]\n")
    elif name == "the next-quarter guide without the divested business (7% and 5%)":
        for g in f["guides"]:
            if "q_side_quote" in g:
                g["q_guide_cc"] = {"Q4 FY07": [7, 7], "Q1 FY08": [5, 5]}[g["q_period"]]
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


NAMES = ["main", "reported EPS throughout, no year excluded", "reported EPS, distorted years excluded (the history from FY2005)",
         "in-process research and development kept in (FY2000-FY2002, FY2007)", "FY1998 at $2.34 (divestiture gains out too)",
         "the last full year's EPS instead of the year's range", "the next-quarter guide without the divested business (7% and 5%)",
         "the year's sales guide instead of the next quarter's", "the latest quarter's growth at constant rates instead of the guide",
         "BASE at 0% growth on every date", "a P/E window of 5 years", "a P/E window of 3 years", "every data signal at BEAR", "every data signal at XBULL"]
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    T.chart = functools.lru_cache(None)(T.chart)
    with ProcessPoolExecutor(4) as ex:
        R = dict(zip(NAMES, ex.map(variant, NAMES)))
    base = R.pop("main")
    count = lambda k: {s: sum(v[k] == s for v in base.values()) for s in sorted({v[k] for v in base.values()})}
    print("main:", count(0), count(1))
    for n, r in R.items():
        ch = [d for d in dates if r[d][0] != base[d][0]]
        mv = {}
        for d in ch:
            mv[f"{base[d][0]}->{r[d][0]}"] = mv.get(f"{base[d][0]}->{r[d][0]}", 0) + 1
        print(f"{n}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {mv or ''} {(ch[0], ch[-1]) if ch else ''}")
