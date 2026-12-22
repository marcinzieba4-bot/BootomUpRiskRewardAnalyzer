#!/usr/bin/env python3
"""How far each PM 2010-2013 judgement call moves the classes: rebuild the 209 built dates (2010-01-08 to 2013-12-31) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pm/sens_pm_1013.py <scratch-out>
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
dates = [d for d in weekly_dates("2010-01-01", "2013-12-31", sorted(spx), facts0["prints"])]
assert len(dates) == 209 and dates[0] == "2010-01-08", (len(dates), dates[0])
tax = T.load_taxonomy()


def classify_all(facts, engine, tag):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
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
    mv = {}
    ch = [d for d in a if a[d][0] != b[d][0]]
    for d in ch:
        k = f"{a[d][0]}->{b[d][0]}"
        mv[k] = mv.get(k, 0) + 1
    return len(ch), sum(a[d][1] != b[d][1] for d in a), mv, (ch[0], ch[-1]) if ch else None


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
json.dump(base, open(os.path.join(OUT, "main_pm_1013.json"), "w"), indent=0)
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2))
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5))
f = copy.deepcopy(facts0)
for p in f["prints"]:
    for x in [p] + p.get("restated", []):
        x["sales_xc_pct"] = x["sales_pct"]
        x["raw"]["fx_m"] = 0.0
V["BASE on reported growth (currency in)"] = (f, engine0)
f = copy.deepcopy(facts0)
f["guides"] = []
V["the 8-K numeric guide revisions unused (the print's range stands)"] = (f, engine0)
# no net buyback term: one share count only (the latest year's), so BASE carries no buyback
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2010-01-01":
        y = max(v["diluted_shares_m"], key=int)
        v["diluted_shares_m"] = {y: v["diluted_shares_m"][y]}
V["no buyback term (one share count)"] = (f, engine0)
# the reported ranges at the company's stated items removed: Q2 2010's less its $0.07 tax reversal, Q3 2013's and the 8-K of 2013-11-20's
# plus the $0.01 tax item and the ~$0.03 restructuring charge
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q2 2010":
        p["guide"]["eps"] = [round(x - 0.07, 2) for x in p["guide"]["eps"]]
    if p["quarter"] == "Q3 2013":
        p["guide"]["eps"] = [round(x + 0.04, 2) for x in p["guide"]["eps"]]
for g in f["guides"]:
    if g["fy"] == 2013:
        g["eps"] = [round(x + 0.04, 2) for x in g["eps"]]
V["guides without their stated one-off items"] = (f, engine0)
# FY2008 kept at the earlier $3.32 (before the two-class restatement)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2010-01-01":
        v["eps_normalized"]["2008"] = 3.32
V["FY2008 at $3.32 (no two-class restatement)"] = (f, engine0)
for name, (f, e) in V.items():
    r = classify_all(f, e, "v")
    n, nt, mv, span = diff(base, r)
    print(f"{name}: {n} classes, {nt} tiers {mv} {span or ''}")
