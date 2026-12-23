#!/usr/bin/env python3
"""How far each MPC 2011-2013 judgement call moves the classes: rebuild the 120 built dates (2011-09-23 to 2013-12-31) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mpc/sens_mpc.py <scratch-out> [variant numbers, as 0,1,2]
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
import build_mpc as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series  # noqa: E402

with open(B.FACTS, encoding="utf-8") as fh:
    facts0 = json.load(fh)
with open(B.ENGINE, encoding="utf-8") as fh:
    engine0 = fh.read()
raw, spx = load_series("MPC"), load_series("^GSPC")
mpc = B.trading_days("MPC")
upto = lambda d: {k: c for k, c in mpc.items() if k <= d}
weekly = B.earnings_weeks("2011-08-01", "2013-12-31", sorted(spx), facts0["prints"])
dates = [d for d in weekly if not B.gate(d, facts0, upto(d))]
assert len(dates) == 120 and dates[0] == "2011-09-23", (len(dates), dates[0])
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
    for k, key in (("throughput", "thru_pct"), ("gallons", "gallons_pct"), ("revenue", "sales_pct"), ("pipeline", "pipe_pct"),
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


def keep_from(first):
    """The EPS history from one year on (the vintages and the Q4 releases)."""
    def fn(f):
        for v in f["history_vintages"]:
            v["eps_normalized"] = {y: e for y, e in v["eps_normalized"].items() if y >= first}
            v["one_off_tests"] = {y: t for y, t in v["one_off_tests"].items() if y >= first}
        for p in f["prints"]:
            if p.get("fy_actual"):
                p["fy_actual"]["restates_eps"] = {y: e for y, e in p["fy_actual"]["restates_eps"].items() if y >= first}
    return fn


def no_2009(f):
    """2009, the trough, out of the EPS history (it lies before the listing: no day of the P/E window)."""
    for v in f["history_vintages"]:
        v["eps_normalized"].pop("2009", None)
        v["one_off_tests"].pop("2009", None)


def one_count(f):
    """No net buyback: 2011's share count, half of it assumed, not read as a count."""
    for x in f["history_vintages"] + [p["fy_actual"] for p in f["prints"] if p.get("fy_actual")]:
        if isinstance(x["diluted_shares_m"], dict):
            x["diluted_shares_m"].pop("2011", None)
        elif x["fy"] == 2011:
            x["diluted_shares_m"] = 342.0          # the same count as 2012: a zero net change


def sales_only(f):
    """BASE and the revenue signal of 2013's quarters at the last quarter before the Galveston Bay purchase (Q4 2012, +6.5%)."""
    pre = next(p for p in f["prints"] if p["quarter"] == "Q4 2012")["sales_pct"]
    for p in f["prints"]:
        if p["fy"] == 2013:
            p["raw"]["ns_prior_m"], p["raw"]["pti_prior_m"] = (p["raw"]["ns_m"] / (1 + pre / 100),
                                                               p["raw"]["pti_prior_m"] / p["raw"]["ns_prior_m"] * p["raw"]["ns_m"] / (1 + pre / 100))
            p.update(B.derived(p["raw"]))


base = classify_all(facts0, engine0, "main" + (sys.argv[2][0] if len(sys.argv) > 2 else ""))
for n in (0, 1):
    c = {}
    for d in dates:
        c[base[d][n]] = c.get(base[d][n], 0) + 1
    print("main:", c)
FWD = "FWD_MID           = sum(FWD_GUIDE) / 2 / 100"
assert engine0.count(FWD) == 1
V = {"GAAP EPS in every year": (edit(gaap), engine0),
     "the years before the spin-off year left out from 2012-02-01 (2011 on; the first history keeps 2010)": (edit(
         lambda f: (keep_from("2010")(f), [v["eps_normalized"].pop("2010") for v in f["history_vintages"][2:]])), engine0),
     "2006-2009 left out of the EPS history": (edit(keep_from("2010")), engine0),
     "2009, the trough, left out of the EPS history": (edit(no_2009), engine0),
     "no net buyback in BASE": (edit(one_count), engine0),
     "BASE on refinery throughput growth instead of revenue growth": (facts0, engine0.replace(FWD, 'FWD_MID           = LATEST["thru_pct"] / 100')),
     "2013's revenue growth held at the quarter before the Galveston Bay purchase": (edit(sales_only), engine0),
     "the when-issued days in the P/E window": (edit(lambda f: f["listing"].update(first_trading_day="2011-06-24")), engine0),
     "every signal at its BEAR value": (facts0, signals_at(0)), "every signal at its XBULL value": (facts0, signals_at(3))}
PICK = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(len(V))    # a share of the variants, to run side by side
V = {n: V[n] for k, n in enumerate(V) if k in PICK}
for name, (f, e) in V.items():
    n, nt, mv, span = diff(base, classify_all(f, e, f"v{PICK[0]}"))
    print(f"{name}: {n} classes, {nt} tiers {mv} {span}", flush=True)
# the gate: the Form 10's pro forma 2010 EPS counted as a year; or the S-4's years not counted as the company's own
f = edit(lambda f: f["history_vintages"][0]["periods"]["2010"].update(eps_diluted=f["history_vintages"][0]["periods"]["2010"]["eps_pro_forma"]))
wk = B.weekly_dates("2011-06-27", B.PRE_PRINT_END, sorted(spx)) + weekly
gain = [d for d in wk if B.gate(d, facts0, upto(d)) and not B.gate(d, f, upto(d))]
print(f"the pro forma 2010 EPS counted: {len(gain)} more dates pass the gate ({gain[0]} .. {gain[-1]})")
late = [d for d in dates if d < "2012-02-01"]
print(f"the S-4's combined years not counted as the company's own: {len(late)} built dates would be refused ({late[0]} .. {late[-1]})")
