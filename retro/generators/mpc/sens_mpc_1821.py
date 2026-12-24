#!/usr/bin/env python3
"""How far each MPC 2018-2021 judgement call moves the classes: rebuild the 209 dates (2018-01-05 to 2021-12-31) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mpc/sens_mpc_1821.py <scratch-out> [variant numbers, as 0,1,2]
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
dates = [d for d in B.earnings_weeks("2018-01-01", "2021-12-31", sorted(spx), facts0["prints"]) if not B.gate(d, facts0, upto(d))]
assert len(dates) == 209 and dates[0] == "2018-01-05", (len(dates), dates[0])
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
        if a and a["eps"] is not None:
            a["eps"] = fn(str(a["fy"]), a["eps"], a["eps_gaap"], a["diluted_shares_m"])


def gaap(f):
    """GAAP EPS in every year; a GAAP figure restated for the split goes with its own filing's date."""
    each_year(f, lambda y, e, g, n: g)
    for v in f["history_vintages"]:
        if "eps_published" in v:
            v["eps_published"] = {y: v["gaap_published"][y] for y in v["eps_normalized"]}
    for p in f["prints"]:
        if p.get("fy_actual"):
            p["fy_actual"]["restates_eps"] = {}


def at_eps(vals, since="2018-01-01"):
    """Some years' EPS at other figures, in every vintage and Q4 release published from a date on."""
    def fn(f):
        for v in f["history_vintages"]:
            if v["published"] >= since:
                v["eps_normalized"] = {y: vals.get(y, e) for y, e in v["eps_normalized"].items()}
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and a["eps"] is not None and p["published"] >= since:
                a["eps"] = vals.get(str(a["fy"]), a["eps"])
                a["restates_eps"] = {y: vals.get(y, e) for y, e in a["restates_eps"].items()}
    return fn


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


def growth(quarters, fn_):
    """The year-ago revenue of some quarters changed (the pre-tax margin of the year-ago quarter kept)."""
    def fn(f):
        for p in f["prints"]:
            if p["quarter"] in quarters:
                w = p["raw"]
                ns = fn_(f, p)
                w["pti_prior_m"], w["ns_prior_m"] = w["pti_prior_m"] / w["ns_prior_m"] * ns, ns
                p.update(B.derived(w))
    return fn


def held(before):
    return lambda f, p: p["raw"]["ns_m"] / (1 + next(x for x in facts0["prints"] if x["quarter"] == before)["sales_pct"] / 100)


def net_of_tax(f, p):
    """The year-ago quarter without the consumer excise taxes its revenues hold (the amount stands in the print's note)."""
    return p["raw"]["ns_prior_m"] - float(p["production_note"].split("hold $")[1].split(" million of them")[0].replace(",", ""))


def keep_2020(f):
    """2020 not left out, but counted at 2019's $4.94 (its days stay in the P/E window)."""
    for v in f["history_vintages"]:
        if v["eps_excluded"]:
            v["eps_excluded"], v["eps_normalized"] = {}, {**v["eps_normalized"], "2020": 4.94}
            v["one_off_tests"]["2020"]["kept"] = True
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["excluded"]:
            a.update(eps=4.94, excluded=False)
            a["one_off_test"]["kept"] = True


base = classify_all(facts0, engine0, "main" + (sys.argv[2][0:2].strip(",") if len(sys.argv) > 2 else ""))
for n in (0, 1):
    c = {}
    for d in dates:
        c[base[d][n]] = c.get(base[d][n], 0) + 1
    print("main:", c)
FWD, BUY = "FWD_MID           = sum(FWD_GUIDE) / 2 / 100", "if len(_SY) > 1 else 0.0"
assert engine0.count(FWD) == 1 and engine0.count(BUY) == 1
on_thru = engine0.replace(FWD, 'FWD_MID           = LATEST["thru_pct"] / 100')
ANDV, TAXQ = ("Q4 2018", "Q1 2019", "Q2 2019", "Q3 2019"), ("Q1 2018", "Q2 2018", "Q3 2018", "Q4 2018")
V = {"GAAP EPS in every year": (edit(gaap), engine0),
     "2017 at $3.77, without the tax benefit of $2.93 a share its release states": (edit(at_eps({"2017": 3.77})), engine0),
     "2018 at $6.78 from its own release (GAAP plus the $1.50 a share that release states)": (edit(at_eps({"2018": 6.78})), engine0),
     "2018 and 2019 at GAAP, the adjusted figures of the Q4 2019 release unused": (edit(at_eps({"2018": 5.28, "2019": 3.97})), engine0),
     "2008-2010 left out of the EPS history": (edit(drop(lambda y: y < "2011")), engine0),
     "2009, the trough, left out of the EPS history": (edit(drop(lambda y: y == "2009")), engine0),
     "2016's $2.21, the weakest later year, at 2015's $5.26": (edit(at_eps({"2016": 5.26})), engine0),
     "no net share change in BASE": (facts0, engine0.replace(BUY, "if False else 0.0")),
     "BASE on refinery throughput growth instead of revenue growth": (facts0, on_thru),
     "revenue growth held at Q3 2018's through the Andeavor year": (edit(growth(ANDV, held("Q3 2018"))), engine0),
     "2018's growth on year-ago revenues without their excise taxes": (edit(growth(TAXQ, net_of_tax)), engine0),
     "2020 counted at 2019's $4.94 instead of left out": (edit(keep_2020), engine0),
     "2016-2019 without Speedway from the FY2020 10-K on (EPS less its discontinued EPS, own estimate)": (
         edit(at_eps({"2016": 0.80, "2017": 5.24, "2018": 5.50, "2019": 3.73}, "2021-02-26")), engine0),
     "revenue growth held at Q1 2021's in Q2 and Q3 2021": (edit(growth(("Q2 2021", "Q3 2021"), held("Q1 2021"))), engine0),
     "every signal at its BEAR value": (facts0, signals_at(0)), "every signal at its XBULL value": (facts0, signals_at(3))}
PICK = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(len(V))    # a share of the variants, to run side by side
V = {n: V[n] for k, n in enumerate(V) if k in PICK}
for name, (f, e) in V.items():
    n, nt, mv, span = diff(base, classify_all(f, e, f"v{PICK[0]}"))
    print(f"{name}: {n} classes, {nt} tiers {mv} {span}", flush=True)
