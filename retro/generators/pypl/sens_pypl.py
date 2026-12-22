#!/usr/bin/env python3
"""How far each PYPL 2016-2017 judgement call moves the classes: rebuild the 101 built dates (2016-01-29 to 2017-12-29) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pypl/sens_pypl.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_pypl as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("PYPL"), load_series("^GSPC")
dates = [d for d in weekly_dates("2016-01-01", "2017-12-29", sorted(spx), facts0["prints"]) if d >= "2016-01-29"]
assert len(dates) == 101
tax = T.load_taxonomy()


def classify_all(facts, engine, tag, builder=B.build):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            builder(d, facts, raw, spx, engine, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def diff(a, b):
    mv = {}
    ch = [d for d in dates if a[d][0] != b[d][0]]
    for d in ch:
        k = f"{a[d][0]}->{b[d][0]}"
        mv[k] = mv.get(k, 0) + 1
    return len(ch), sum(a[d][1] != b[d][1] for d in dates), mv, (ch[0], ch[-1]) if ch else None


def signals_at(engine, col):
    vals = {"tpv_pct": (22.0, 26.0), "accounts_pct": (8.0, 16.0), "sales_pct": (11.0, 28.0), "txn_margin_bp": (-230.0, -30.0),
            "op_margin_bp": (-150.0, 320.0)}
    e = engine
    for k, (bear, xbull) in vals.items():
        old = f'_f(LATEST["{k}"])'
        assert e.count(old) == 1, k
        e = e.replace(old, repr(bear if col == 2 else xbull))
    return e


def keep_2014(facts, eps14):
    """FY2014 kept in the history at a given figure (GAAP $0.34, or the EPS without the $646M item), FY2013 with it."""
    f = copy.deepcopy(facts)
    for v in f["history_vintages"]:
        if v["kind"] == "10-K":
            v["eps_excluded"] = {}
            v["eps_normalized"] = {**{k: e for k, e in v["eps_reported"].items()}, "2014": eps14}
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["prior_year"]["fy"] == 2014:
            t = a["prior_year"]["one_off_test"]
            t.update(distorted=False, kept=True, listed_charges_m=0.0)
            a["prior_year"]["eps_gaap"] = t["eps_gaap"] = eps14
            t["net_income_m"] = round(eps14 * a["prior_year"]["diluted_shares_m"], 1)
    return f


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
by_year = {}
for d in dates:
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("by year:", by_year)
json.dump(base, open(os.path.join(OUT, "main_pypl.json"), "w"), indent=0)
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2))
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5))
V["FY2014 kept at GAAP $0.34 (FY2013 $0.78 with it)"] = (keep_2014(facts0, 0.34), engine0)
# FY2014 without the $646M item: (419 + 646) / 1,224 diluted shares = $0.87 (derived, no filing prints it)
V["FY2014 at a derived $0.87 without the $646M item"] = (keep_2014(facts0, round((419 + 646) / 1224, 2)), engine0)
# the company's non-GAAP EPS guide midpoint as current-FY EPS (it also removes stock-based compensation and amortization)
NONGAAP = {"Q4 2015": [1.45, 1.50], "Q1 2016": [1.45, 1.50], "Q2 2016": [1.47, 1.50], "Q3 2016": [1.48, 1.50], "Q4 2016": [1.69, 1.74],
           "Q1 2017": [1.74, 1.79], "Q2 2017": [1.80, 1.84], "Q3 2017": [1.86, 1.88]}
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] in NONGAAP:
        assert any(f"non-GAAP earnings per diluted share in the range of ${NONGAAP[p['quarter']][0]:.2f}" in q for q in p["guide"]["quotes"])
        p["guide"]["eps_gaap"] = NONGAAP[p["quarter"]]
V["current-FY EPS on the non-GAAP guide (history GAAP)"] = (f, engine0)
# BASE on the spot-rate next-quarter guide instead of the FX-neutral one
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if "q_guide" in p["guide"]:
        p["guide"]["q_guide"]["rev_fxn"] = p["guide"]["q_guide"]["rev_spot"]
V["BASE on the spot-rate quarter guide"] = (f, engine0)
# the revenue history from 2015 only (the years as part of eBay out)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["revenue_usd_b"] = {k: x for k, x in v["revenue_usd_b"].items() if k >= "2014"}
V["revenue history from 2014 (FY2014 and later)"] = (f, engine0)
for name, (f, e) in V.items():
    n, nt, mv, span = diff(base, classify_all(f, e, "v"))
    print(f"{name}: {n} classes {mv}{f' ({span[0]} .. {span[1]})' if span else ''}, {nt} tiers", flush=True)
