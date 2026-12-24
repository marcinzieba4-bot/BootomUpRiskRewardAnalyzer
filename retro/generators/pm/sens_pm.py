#!/usr/bin/env python3
"""How far each PM 2008-2009 judgement call moves the classes: rebuild the 92 built dates (2008-04-04 to 2009-12-31) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pm/sens_pm.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_pm as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("PM"), load_series("^GSPC")
dates = [d for d in weekly_dates("2008-03-31", "2009-12-31", sorted(spx), facts0["prints"])]
assert len(dates) == 92 and dates[0] == "2008-04-04", (len(dates), dates[0])
tax = T.load_taxonomy()


def classify_all(facts, engine, tag, ds=None):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in ds or dates:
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
    mv = {}
    ch = [d for d in a if d in b and a[d][0] != b[d][0]]
    for d in ch:
        k = f"{a[d][0]}->{b[d][0]}"
        mv[k] = mv.get(k, 0) + 1
    return len(ch), sum(a[d][1] != b[d][1] for d in a if d in b), mv, (ch[0], ch[-1]) if ch else None


def signals_at(engine, col):
    vals = {"vol_pct": (1.0, 6.0), "gross_margin_bp": (-250.0, 180.0), "sales_pct": (-2.0, 14.0), "opex_gap_pp": (23.0, -3.0),
            "op_margin_bp": (-410.0, 180.0)}
    e = engine
    for k, (bear, xbull) in vals.items():
        old = f'_f(LATEST["{k}"])'
        assert e.count(old) == 1, k
        e = e.replace(old, repr(bear if col == 2 else xbull))
    return e


base = classify_all(facts0, engine0, "main")
cnt, tiers, by_year = {}, {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("main:", cnt, tiers)
print("by year:", by_year)
json.dump(base, open(os.path.join(OUT, "main_pm.json"), "w"), indent=0)
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2))
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5))
# BASE on the reported growth (net revenues excluding excise taxes, currency in) instead of the growth excluding currency
f = copy.deepcopy(facts0)
for p in f["prints"]:
    for x in [p] + p.get("restated", []):
        x["sales_xc_pct"] = x["sales_pct"]
        x["raw"]["fx_m"] = 0.0
V["BASE on reported growth (currency in)"] = (f, engine0)
# the 2,109 million shares Altria distributed read as PMI's 2007 count (a net buyback from the Q4 2008 print)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["kind"] != "Form 10":
        v["diluted_shares_m"] = {**v["diluted_shares_m"], "2007": v["distributed_shares_m"]["2007"]}
V["the distributed 2,109M shares as the 2007 count (buyback)"] = (f, engine0)
# FY2007 at the company's pro forma adjusted EPS ($2.79 from the Q1 2008 release, $2.80 from the Q4 2008 release) instead of GAAP
f = copy.deepcopy(facts0)
f["restatements"][0]["eps_diluted"] = 2.79
for v in f["history_vintages"]:
    if v["kind"] != "Form 10":
        v["eps_normalized"]["2007"] = 2.80
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["prior_year"]["eps_gaap"] = 2.80
V["FY2007 at the pro forma adjusted $2.79/$2.80"] = (f, engine0)
# the 2008 guides on the reported basis only: the Q2 and Q3 2008 adjusted ranges give no field, so the Q1 2008 $3.18-3.24 stands
f = copy.deepcopy(facts0)
q1 = next(p for p in f["prints"] if p["quarter"] == "Q1 2008")["guide"]["eps"]
for p in f["prints"]:
    if p["guide"]["basis"] == "adjusted":
        p["guide"]["eps"] = list(q1)
V["2008 adjusted guides unused (Q1 2008's range stands)"] = (f, engine0)
for name, (f, e) in V.items():
    r = classify_all(f, e, "v")
    n, nt, mv, span = diff(base, r)
    print(f"{name}: {n} classes, {nt} tiers {mv} {span or ''}")
# the gate's sensitivity: EPS counted only from the Q1 2008 release's recalculation (the Form 10's Adjusted Diluted EPS not counted)
pm = B.trading_days("PM")
refused = [d for d in dates if B.gate(d, facts0, {k: c for k, c in pm.items() if k <= d}, from_q1=True)]
print(f"the Form 10's Adjusted Diluted EPS not counted: {len(refused)} dates refused ({refused[0]} .. {refused[-1]})")
