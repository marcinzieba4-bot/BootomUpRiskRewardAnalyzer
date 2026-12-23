#!/usr/bin/env python3
"""How far each KHC 2017 judgement call moves the classes: rebuild the 46 built dates (2017-02-17 to 2017-12-29) with one encoding changed
(in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/khc/sens_khc.py <scratch-out>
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
import build_khc as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series  # noqa: E402

with open(B.FACTS, encoding="utf-8") as fh:
    facts0 = json.load(fh)
with open(B.ENGINE, encoding="utf-8") as fh:
    engine0 = fh.read()
raw, spx = load_series("KHC"), load_series("^GSPC")
khc = B.trading_days("KHC")
upto = lambda d: {k: c for k, c in khc.items() if k <= d}
weekly = B.earnings_weeks("2017-02-13", "2017-12-31", sorted(spx), facts0["prints"])
dates = [d for d in weekly if not B.gate(d, facts0, upto(d))]
assert len(dates) == 46 and dates[0] == "2017-02-17", (len(dates), dates[0])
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
        res[d] = (q["price_state"], g["RESULT"]["signal_short"], g["RESULT"]["adj_gap"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def diff(a, b):
    mv, ch = {}, [d for d in a if a[d][0] != b[d][0]]
    for d in ch:
        mv[f"{a[d][0]}->{b[d][0]}"] = mv.get(f"{a[d][0]}->{b[d][0]}", 0) + 1
    return len(ch), sum(a[d][1] != b[d][1] for d in a), mv, (ch[0], ch[-1]) if ch else ""


KEYS = (("volume", "volume_pct"), ("price", "price_pct"), ("organic", "organic_pct"), ("gross_margin", "gross_margin_bp"), ("op_margin", "op_margin_bp"))


def signals_at(col):
    """Every signal (the theme slot aside) at its BEAR (0) or XBULL (3) value."""
    e = engine0
    for k, key in KEYS:
        old = f'float(LATEST["{key}"])'
        assert e.count(old) == 1, key
        v = B.ENGINE_THRESHOLDS[k][col]
        e = e.replace(old, repr(float(min(v, B.ENGINE_THRESHOLDS[k][1] - 1) if col == 0 else v)))
    return e


def edit(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def eps(f, years, drop_2015=False):
    """Set the EPS history (the FY2016 10-K's vintage and the Q4 2016 release's year)."""
    v15, v16 = f["history_vintages"][1:3]
    a = f["prints"][0]["fy_actual"]
    a.update(eps=years["2016"], eps_gaap=years["2016"])
    for v in (v15, v16):
        v["eps_normalized"] = {y: e for y, e in years.items() if y != "2016" or v is v16}
        v["eps_gaap"] = {**v["eps_gaap"], **v["eps_normalized"]}
        if drop_2015:
            v["eps_excluded"] = {"2014": v["eps_excluded"]["2014"]}


def sales_kept(f):
    p = f["history_vintages"][2]["periods"]
    y = {k: round(p[k]["revenue_m"] / 1000, 4) for k in ("2014", "2015", "2016")}
    f["history_vintages"][1]["revenue_usd_b"] = {k: y[k] for k in ("2014", "2015")}
    f["history_vintages"][2]["revenue_usd_b"] = y


def base_on(key):
    def fn(f):
        for p in f["prints"]:
            p["raw"]["fx_pp"] = 0.0 if key == "reported" else round(p["raw"]["stated_pct"] - p["raw"]["organic"], 1)
            p.update(B.derived(p["raw"]))
    return fn


y15 = facts0["history_vintages"][1]["periods"]["2015"]
adj16 = facts0["prints"][0]["fy_actual"]["one_off_test"]["core_ps"]
base = classify_all(facts0, engine0, "main")
for n in (0, 1):
    c = {}
    for d in dates:
        c[base[d][n]] = c.get(base[d][n], 0) + 1
    print("main:", c)
print("main: adjusted gap", min(v[2] for v in base.values()), "to", max(v[2] for v in base.values()))
V = {"Adjusted EPS for 2016": (edit(lambda f: eps(f, {"2016": adj16})), engine0),
     "2015 at its pro forma GAAP EPS": (edit(lambda f: eps(f, {"2015": y15["eps_pro_forma"], "2016": 2.81}, True)), engine0),
     "2015 at its pro forma Adjusted EPS, 2016 at Adjusted EPS":
         (edit(lambda f: eps(f, {"2015": y15["eps_adjusted_pro_forma"], "2016": adj16}, True)), engine0),
     "BASE on net sales growth as reported": (edit(base_on("reported")), engine0),
     "BASE on organic growth": (edit(base_on("organic")), engine0),
     "net sales of 2014 and 2015 kept in the history": (edit(sales_kept), engine0),
     "every signal at its BEAR value": (facts0, signals_at(0)), "every signal at its XBULL value": (facts0, signals_at(3))}
for name, (f, e) in V.items():
    r = classify_all(f, e, "v")
    n, nt, mv, span = diff(base, r)
    print(f"{name}: {n} classes, {nt} tiers {mv} {span}", flush=True)
# the gate: which refused weeks a pro forma or a predecessor year would open
wk = B.weekly_dates("2015-07-06", B.PRE_PRINT_END, sorted(spx))
refused = [d for d in wk if B.gate(d, facts0, upto(d))]
f = edit(lambda f: f["history_vintages"][1]["periods"]["2015"].update(eps_diluted=y15["eps_pro_forma"]))
g = edit(lambda f: f["history_vintages"][0]["periods"]["2014"].update(eps_diluted=f["history_vintages"][0]["periods"]["2014"]["eps_pro_forma"]))
h = edit(lambda f: f["history_vintages"][1]["periods"]["fiscal 2013"].update(predecessor=False))
for name, x in (("the FY2015 10-K's pro forma 2015", f), ("the prospectus's pro forma 2014", g), ("the predecessor's fiscal 2013", h)):
    gain = [d for d in refused if not B.gate(d, x, upto(d))]
    print(f"{name} counted as a year: {len(gain)} of {len(refused)} refused weeks since the listing pass ({gain[0]} .. {gain[-1]})")
