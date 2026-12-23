#!/usr/bin/env python3
"""How far each MPC 2014-2017 judgement call moves the classes: rebuild the 208 dates (2014-01-10 to 2017-12-29) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mpc/sens_mpc_1417.py <scratch-out> [variant numbers, as 0,1,2]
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
dates = [d for d in B.earnings_weeks("2014-01-06", "2017-12-31", sorted(spx), facts0["prints"]) if not B.gate(d, facts0, upto(d))]
assert len(dates) == 208 and dates[0] == "2014-01-10", (len(dates), dates[0])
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


def each_year(f, fn):
    """fn(year, EPS as stored) for every EPS of the vintages and the Q4 releases, on the share basis it is stored on."""
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: fn(y, e, v["eps_gaap"][y], v["diluted_shares_m"].get(y)) for y, e in v["eps_normalized"].items()}
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a:
            a["eps"] = fn(str(a["fy"]), a["eps"], a["eps_gaap"], a["diluted_shares_m"])


def gaap(f):
    """GAAP EPS in every year; a GAAP figure restated for the split goes with its own filing's date."""
    each_year(f, lambda y, e, g, n: g)
    for v in f["history_vintages"]:
        if "eps_published" in v:
            v["eps_published"] = v["gaap_published"]
    for p in f["prints"]:
        if p.get("fy_actual"):
            p["fy_actual"]["restates_eps"] = {}


TESTS = facts0["history_vintages"][-1]["one_off_tests"]
RATE = {str(p["fy_actual"]["fy"]): p["fy_actual"]["tax_rate"] for p in facts0["prints"] if p.get("fy_actual")}


def items_out(y, e, g, n):
    """2014-2016 without the pretax items the releases name, at the year's own tax rate (an own estimate: no filing publishes it)."""
    return e if y < "2014" else e + (TESTS[y]["listed_charges_m"] - TESTS[y]["listed_benefits_m"]) * (1 - RATE[y]) / n


def drop(gone):
    """Years out of the EPS history (the vintages and the Q4 releases)."""
    def fn(f):
        for v in f["history_vintages"]:
            for k in ("eps_normalized", "one_off_tests"):
                v[k] = {y: x for y, x in v[k].items() if not gone(y)}
        for p in f["prints"]:
            if p.get("fy_actual"):
                p["fy_actual"]["restates_eps"] = {y: e for y, e in p["fy_actual"]["restates_eps"].items() if not gone(y)}
    return fn


def held(quarters, before):
    """The revenue growth of some quarters at that of the last quarter before a purchase."""
    def fn(f):
        pre = next(p for p in f["prints"] if p["quarter"] == before)["sales_pct"]
        for p in f["prints"]:
            if p["quarter"] in quarters:
                w = p["raw"]
                ns = w["ns_m"] / (1 + pre / 100)
                w["pti_prior_m"], w["ns_prior_m"] = w["pti_prior_m"] / w["ns_prior_m"] * ns, ns
                p.update(B.derived(w))
    return fn


def tenq(f):
    """Q2 2017's pre-tax income as the 10-Q of a week later prints it (a larger litigation charge)."""
    p = next(p for p in f["prints"] if p["quarter"] == "Q2 2017")
    p["raw"]["pti_m"] = TENQ
    p.update(B.derived(p["raw"]))


TENQ = float(next(x for x in facts0["adds_nothing"] if x.startswith("the Q2 2017 10-Q")).split("$")[1].split("M")[0].replace(",", ""))
base = classify_all(facts0, engine0, "main" + (sys.argv[2][0] if len(sys.argv) > 2 else ""))
for n in (0, 1):
    c = {}
    for d in dates:
        c[base[d][n]] = c.get(base[d][n], 0) + 1
    print("main:", c)
FWD, BUY = "FWD_MID           = sum(FWD_GUIDE) / 2 / 100", "if len(_SY) > 1 else 0.0"
assert engine0.count(FWD) == 1 and engine0.count(BUY) == 1
on_thru = engine0.replace(FWD, 'FWD_MID           = LATEST["thru_pct"] / 100')
V = {"GAAP EPS in every year": (edit(gaap), engine0),
     "2014-2016 without the items the releases name (own estimate)": (edit(lambda f: each_year(f, items_out)), engine0),
     "2006-2009 left out of the EPS history": (edit(drop(lambda y: y < "2010")), engine0),
     "2009, the trough, left out of the EPS history": (edit(drop(lambda y: y == "2009")), engine0),
     "the years before 2011 left out of the EPS history": (edit(drop(lambda y: y < "2011")), engine0),
     "no net buyback in BASE": (facts0, engine0.replace(BUY, "if False else 0.0")),
     "BASE on refinery throughput growth instead of revenue growth": (facts0, on_thru),
     "both 2006-2009 left out and BASE on throughput growth": (edit(drop(lambda y: y < "2010")), on_thru),
     "revenue growth held at Q3 2014's through the Hess year": (edit(held(("Q4 2014", "Q1 2015", "Q2 2015", "Q3 2015"), "Q3 2014")), engine0),
     "revenue growth held at Q3 2015's through the MarkWest year": (edit(held(("Q4 2015", "Q1 2016", "Q2 2016", "Q3 2016", "Q4 2016"), "Q3 2015")),
                                                                    engine0),
     f"Q2 2017's pre-tax income as the 10-Q prints it (${TENQ:,.0f}M)": (edit(tenq), engine0),
     "the when-issued days in the P/E window": (edit(lambda f: f["listing"].update(first_trading_day="2011-06-24")), engine0),
     "every signal at its BEAR value": (facts0, signals_at(0)), "every signal at its XBULL value": (facts0, signals_at(3))}
PICK = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(len(V))    # a share of the variants, to run side by side
V = {n: V[n] for k, n in enumerate(V) if k in PICK}
for name, (f, e) in V.items():
    n, nt, mv, span = diff(base, classify_all(f, e, f"v{PICK[0]}"))
    print(f"{name}: {n} classes, {nt} tiers {mv} {span}", flush=True)
