#!/usr/bin/env python3
"""How far each PSX 2012-2013 judgement call moves the classes: rebuild the 75 built dates (2012-08-02 to 2013-12-31) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/psx/sens_psx.py <scratch-out>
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
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_psx as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series  # noqa: E402

with open(B.FACTS, encoding="utf-8") as fh:
    facts0 = json.load(fh)
with open(B.ENGINE, encoding="utf-8") as fh:
    engine0 = fh.read()
raw, spx = load_series("PSX"), load_series("^GSPC")
psx = B.trading_days("PSX")
upto = lambda d: {k: c for k, c in psx.items() if k <= d}
weekly = B.earnings_weeks("2012-07-30", "2013-12-31", sorted(spx), facts0["prints"])
dates = [d for d in weekly if not B.gate(d, facts0, upto(d))]
assert len(dates) == 75 and dates[0] == "2012-08-02", (len(dates), dates[0])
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


def gaap(f):
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: v["eps_gaap"][y] for y in v["eps_normalized"]}
    for p in f["prints"]:
        if p.get("fy_actual"):
            p["fy_actual"].update(eps=p["fy_actual"]["eps_gaap"], restates_eps={})


def keep_2010(f):
    v = f["history_vintages"][-1]
    v["eps_normalized"]["2010"] = v["eps_gaap"]["2010"]
    v["eps_excluded"], v["one_off_tests"]["2010"]["kept"] = {}, True


def recent_only(f):
    v = f["history_vintages"][-1]
    v["eps_normalized"] = {y: e for y, e in v["eps_normalized"].items() if y >= "2011"}
    v["eps_excluded"] = {}
    v["one_off_tests"].pop("2010")


def shares(f):
    f["history_vintages"][1]["diluted_shares_m"] = {"2011": 634.645}
    f["history_vintages"][2]["diluted_shares_m"] = {"2010": 634.645, "2011": 634.645, "2012": 636.764}


base = classify_all(facts0, engine0, "main")
for n in (0, 1):
    c = {}
    for d in dates:
        c[base[d][n]] = c.get(base[d][n], 0) + 1
    print("main:", c)
FWD = "FWD_MID           = sum(FWD_GUIDE) / 2 / 100"
assert engine0.count(FWD) == 1
V = {"GAAP EPS in every year": (edit(gaap), engine0),
     "2010 kept at its GAAP EPS": (edit(keep_2010), engine0),
     "the 10-K's 2008-2010 left out of the EPS history": (edit(recent_only), engine0),
     "GAAP EPS and 2010 kept": (edit(lambda f: (gaap(f), keep_2010(f))), engine0),
     "BASE on refinery production growth instead of sales growth": (facts0, engine0.replace(FWD, 'FWD_MID           = LATEST["prod_pct"] / 100')),
     "the when-issued days in the P/E window": (edit(lambda f: f["listing"].update(first_trading_day="2012-04-12")), engine0),
     "the distributed shares read as a count": (edit(shares), engine0),
     "every signal at its BEAR value": (facts0, signals_at(0)), "every signal at its XBULL value": (facts0, signals_at(3))}
for name, (f, e) in V.items():
    n, nt, mv, span = diff(base, classify_all(f, e, "v"))
    print(f"{name}: {n} classes, {nt} tiers {mv} {span}", flush=True)
# the gate: the Form 10's pro forma 2011 EPS counted as a year; or no year before the Q4 2012 release's full year with post-spin months
f = edit(lambda f: f["history_vintages"][0]["periods"]["2011"].update(eps_diluted=f["history_vintages"][0]["periods"]["2011"]["eps_pro_forma"]))
wk = B.weekly_dates("2012-01-01", B.PRE_PRINT_END, sorted(spx))
gain = [d for d in wk if B.gate(d, facts0, upto(d)) and not B.gate(d, f, upto(d))]
print(f"the pro forma 2011 EPS counted: {len(gain)} more dates pass the gate ({gain[0]} .. {gain[-1]})")
late = [d for d in dates if d < "2013-01-30"]
print(f"2011 not counted as the company's own year: {len(late)} built dates would be refused ({late[0]} .. {late[-1]})")
