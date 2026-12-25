#!/usr/bin/env python3
"""How far each MDT 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in a scratch folder) and classify
offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mdt/sens_mdt.py <scratch-out>
"""
import contextlib
import copy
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
import build_mdt as B  # noqa: E402
import retro_tool as T  # noqa: E402

facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("MDT"), B.load_series("^GSPC")
dates = B.weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def with_source(old, new):
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_mdt_variant")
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


def thresholds(**kw):
    e = engine0
    for old, new in kw.values():
        assert e.count(old) == 1, old
        e = e.replace(old, new)
    return e


def signals_at(vals):
    i, j = engine0.index("SIGNALS = ["), engine0.index('(THEME_SIGNAL_NAME, "/4"')
    b = engine0[i:j]
    b = b.replace('round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["gross_margin_bp"])', str(vals[3]))
    for k, v in zip(("cc_pct", "eps_pct", "sales_pct", None, "crdm_pct"), vals):
        if k:
            assert b.count(f'_f(LATEST["{k}"])') == 1
            b = b.replace(f'_f(LATEST["{k}"])', str(v))
    return engine0[:i] + b + engine0[j:]


WIN = 'window = [d for d in days if d > minus_years(as_of, 10)'


def variant(name):
    f, e, m = copy.deepcopy(facts0), engine0, B
    if name == "GAAP EPS throughout, no EPS guide":
        eps_years(f, lambda y, v: v["eps_reported"][str(y)], {2008: 1.95, 2009: 2.04})
        for g in f["guides"]:
            g.pop("eps_guide")
    elif name == "in-process research and development kept in (1999-2009)":
        ipr = {1999: .13, 2002: .24, 2003: .09, 2004: .03, 2006: .24, 2008: .34, 2009: .55}
        eps_years(f, lambda y, v: round(v["eps_normalized"][str(y)] - ipr.get(y, 0), 2), {2008: 2.26, 2009: 2.37})
    elif name == "FY2006 at $2.10 (option expense added)":
        eps_years(f, lambda y, v: 2.10 if y == 2006 else v["eps_normalized"][str(y)])
    elif name == "the FY2010 EPS range not used ($2.92 stands)":
        for g in f["guides"]:
            g.pop("eps_guide")
    elif name == "the 5-8% outlook not used (the latest quarter stands)":
        for g in f["guides"]:
            g.pop("rev_guide_cc")
    elif name == "BASE at 0% growth on every date":
        m = with_source('fwd = [latest["cc_pct"]] * 2', "fwd = [0.0, 0.0]")
    elif name.startswith("a P/E window of"):
        m = with_source(WIN, WIN.replace("10)", name.split()[4] + ")"))
    elif name == "rule T's EPS growth of FY2007 on one stock-compensation basis (14.8%)":
        e = thresholds(eps=('"% YoY", 2.0, 9.0, 16.0, 23.0', '"% YoY", 12.0, 14.0, 16.0, 23.0'))
    elif name == "every data signal at BEAR":
        e = signals_at((-1.0, 2.0, 3.0, -150.0, -8.0))
    elif name == "every data signal at XBULL":
        e = signals_at((24.0, 23.0, 24.0, 110.0, 23.0))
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


NAMES = ["main", "GAAP EPS throughout, no EPS guide", "in-process research and development kept in (1999-2009)",
         "FY2006 at $2.10 (option expense added)", "the FY2010 EPS range not used ($2.92 stands)", "the 5-8% outlook not used (the latest quarter stands)",
         "BASE at 0% growth on every date", "a P/E window of 5 years", "a P/E window of 3 years",
         "rule T's EPS growth of FY2007 on one stock-compensation basis (14.8%)", "every data signal at BEAR", "every data signal at XBULL"]
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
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
