#!/usr/bin/env python3
"""How far each PSX 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/psx/sens_psx_1821.py <scratch-out> [k/n]      # k/n: the k-th of n shares of the variants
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
dates = B.earnings_weeks("2018-01-01", "2021-12-31", sorted(spx), facts0["prints"])
assert len(dates) == 209 and (dates[0], dates[-1]) == ("2018-01-05", "2021-12-31"), (len(dates), dates[0])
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
        v = repr(float(min(v, B.ENGINE_THRESHOLDS[k][1] - 1) if col == 0 else v))
        e = e.replace(old, f"({old}, {v})[1]" if k == "chem" else v)      # the builder itself replaces the CPChem expression when not reported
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
            a["eps"] = a["eps"] if a["excluded"] else values.get(str(a["fy"]), a["eps"])
            a["restates_eps"] = {y: values.get(y, e) for y, e in a["restates_eps"].items()}


HEADLINE = {**facts0["history_vintages"][-2]["eps_gaap"], "2009": facts0["history_vintages"][-3]["eps_normalized"]["2009"]}


def no_2017(f):
    """2017 left out like a year distorted by benefits with no published figure (its own days leave the P/E window)."""
    note = "sensitivity"
    for v in f["history_vintages"]:
        if v["eps_normalized"].pop("2017", None):
            v["eps_excluded"]["2017"], v["one_off_tests"]["2017"]["kept"] = note, False
    a = next(p for p in f["prints"] if p["quarter"] == "Q4 2017")["fy_actual"]
    a.update(eps=None, excluded=True, excluded_note=note)
    a["one_off_test"]["kept"] = False


def recent_only(f):
    for v in f["history_vintages"][2:]:
        v["eps_normalized"] = {y: e for y, e in v["eps_normalized"].items() if y >= "2011"}
        v["eps_excluded"].pop("2010", None)
        v["one_off_tests"].pop("2010", None)


def comparable(f):
    """2018's quarters against 2017's without the excise taxes the releases' footnotes state."""
    for p in f["prints"]:
        if p.get("excise_prior_m"):
            p["raw"]["ns_prior_m"] -= p["excise_prior_m"]
            p.update(B.derived(p["raw"]))


def first_q4(value):
    """Every fourth quarter whose CPChem volumes no filing prints set to a growth rate in percent."""
    def fn(f):
        for p in f["prints"]:
            if p["raw"]["chem"] is None:
                p["raw"].update(chem=100.0 + value, chem_prior=100.0)
                p.update(B.derived(p["raw"]))
    return fn


FWD, BB = "FWD_MID           = sum(FWD_GUIDE) / 2 / 100", "_SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(FWD) == 1 and engine0.count(BB) == 1
prod_base = engine0.replace(FWD, 'FWD_MID           = LATEST["prod_pct"] / 100')
no_bb = engine0.replace(BB, "_SY[-1] - _SY[0]) * 0 if len(_SY) > 1 else 0.0")
V = {"GAAP EPS in every year (2017 $9.85, the tax benefit in)": (edit(lambda f: set_eps(f, HEADLINE)), engine0),
     "2017 excluded instead of its adjusted figure": (edit(no_2017), engine0),
     "2008-2010 left out of the EPS history": (edit(recent_only), engine0),
     "BASE on refinery production growth instead of sales growth": (facts0, prod_base),
     "2018's sales growth and margin change without 2017's excise taxes": (edit(comparable), engine0),
     "no net buyback in BASE": (facts0, no_bb),
     "unreported CPChem volumes at the BEAR value": (edit(first_q4(-5)), engine0),
     "unreported CPChem volumes at the XBULL value": (edit(first_q4(20)), engine0),
     "the when-issued days in the P/E window": (edit(lambda f: f["listing"].update(first_trading_day="2012-04-12")), engine0),
     "BASE on production growth and 2008-2010 left out": (edit(recent_only), prod_base),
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
