#!/usr/bin/env python3
"""How far each PSX 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/psx/sens_psx_1417.py <scratch-out> [k/n]      # k/n: the k-th of n shares of the variants
"""
import contextlib
import copy
import io
import json
import os
import runpy
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
K, N = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "1/1").split("/"))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_psx as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series  # noqa: E402

with open(B.FACTS, encoding="utf-8") as fh:
    facts0 = json.load(fh)
with open(B.ENGINE, encoding="utf-8") as fh:
    engine0 = fh.read()
raw, spx = load_series("PSX"), load_series("^GSPC")
dates = B.earnings_weeks("2014-01-01", "2017-12-31", sorted(spx), facts0["prints"])
assert len(dates) == 209 and (dates[0], dates[-1]) == ("2014-01-03", "2017-12-29"), (len(dates), dates[0])
tax = T.load_taxonomy()


def classify_all(facts, engine, tag):
    out, res = os.path.join(OUT, tag), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, raw, spx, engine, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def diff(a, b):
    mv, ch = {}, [d for d in a if a[d][0] != b[d][0]]
    for d in ch:
        mv[f"{a[d][0]}->{b[d][0]}"] = mv.get(f"{a[d][0]}->{b[d][0]}", 0) + 1
    return len(ch), sum(a[d][1] != b[d][1] for d in a), mv, (ch[0], ch[-1]) if ch else ""


def signals_at(col):
    """Every signal (the theme slot aside) at its BEAR (0) or XBULL (3) value."""
    e = engine0
    for k, key in (("prod", "prod_pct"), ("products", "products_pct"), ("revenue", "sales_pct"), ("chem", "chem_pct"),
                   ("pretax_margin", "pretax_margin_bp")):
        old = f'float(LATEST["{key}"])'
        assert e.count(old) == 1, key
        v = B.ENGINE_THRESHOLDS[k][col]
        e = e.replace(old, repr(float(min(v, B.ENGINE_THRESHOLDS[k][1] - 1) if col == 0 else v)))
    return e


def edit(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def set_eps(f, values):
    """Replace years' EPS wherever a vintage from the FY2012 10-K on, or a Q4 release, carries them."""
    for v in f["history_vintages"][2:]:
        v["eps_normalized"].update({y: e for y, e in values.items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a:
            a["eps"] = values.get(str(a["fy"]), a["eps"])
            a["restates_eps"] = {y: values.get(y, e) for y, e in a["restates_eps"].items()}


HEADLINE = facts0["history_vintages"][-1]["eps_gaap"]
CONT = {"2011": 7.45, "2012": 6.40, "2013": 5.92, "2014": 7.10}      # Item 6 of the FY2013 to FY2016 10-Ks


def keep_2010(f):
    for v in f["history_vintages"][2:]:
        v["eps_normalized"]["2010"] = v["eps_gaap"]["2010"]
        v["eps_excluded"], v["one_off_tests"]["2010"]["kept"] = {}, True


def recent_only(f):
    for v in f["history_vintages"][2:]:
        v["eps_normalized"] = {y: e for y, e in v["eps_normalized"].items() if y >= "2011"}
        v["eps_excluded"] = {}
        v["one_off_tests"].pop("2010")


def shares(f):
    for v in f["history_vintages"][2:]:
        v["diluted_shares_m"].update({"2010": 634.645, "2011": 634.645})


def no_recast(f):
    set_eps(f, {"2012": 8.46, "2009": 0.75})


def revised_q1(f):
    p = next(p for p in f["prints"] if p["quarter"] == "Q1 2017")
    p["raw"]["products"] = 2005.0
    p.update(B.derived(p["raw"]))


FWD, BB = "FWD_MID           = sum(FWD_GUIDE) / 2 / 100", "_SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(FWD) == 1 and engine0.count(BB) == 1
prod_base = engine0.replace(FWD, 'FWD_MID           = LATEST["prod_pct"] / 100')
no_bb = engine0.replace(BB, "_SY[-1] - _SY[0]) * 0 if len(_SY) > 1 else 0.0")
V = {"GAAP EPS in every year": (edit(lambda f: set_eps(f, HEADLINE)), engine0),
     "GAAP EPS from continuing operations in every year": (edit(lambda f: set_eps(f, {**HEADLINE, **CONT})), engine0),
     "2010 kept at its GAAP EPS": (edit(keep_2010), engine0),
     "2008-2010 left out of the EPS history": (edit(recent_only), engine0),
     "2012 and 2009 as first published, without the PSPI recast": (edit(no_recast), engine0),
     "BASE on refinery production growth instead of sales growth": (facts0, prod_base),
     "no net buyback in BASE": (facts0, no_bb),
     "BASE on production growth and 2008-2010 left out": (edit(recent_only), prod_base),
     "the when-issued days in the P/E window": (edit(lambda f: f["listing"].update(first_trading_day="2012-04-12")), engine0),
     "the distributed shares read as counts (2010, 2011)": (edit(shares), engine0),
     "Q1 2017 marketing sales as the Q2 release revised them": (edit(revised_q1), engine0),
     "every signal at its BEAR value": (facts0, signals_at(0)), "every signal at its XBULL value": (facts0, signals_at(3))}
mine = list(V.items())[K - 1::N]
base = classify_all(facts0, engine0, f"main{K}")
for n in (0, 1):
    c = {}
    for d in dates:
        c[base[d][n]] = c.get(base[d][n], 0) + 1
    print("main:", c, flush=True)
for name, (f, e) in mine:
    n, nt, mv, span = diff(base, classify_all(f, e, f"v{K}"))
    print(f"{name}: {n} classes, {nt} tiers {mv} {span}", flush=True)
