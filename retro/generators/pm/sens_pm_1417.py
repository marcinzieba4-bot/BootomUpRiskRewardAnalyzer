#!/usr/bin/env python3
"""How far each PM 2014-2017 judgement call moves the classes: rebuild the 209 built dates (2014-01-03 to 2017-12-29) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pm/sens_pm_1417.py <scratch-out>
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
dates = [d for d in weekly_dates("2014-01-01", "2017-12-31", sorted(spx), facts0["prints"])]
assert len(dates) == 209 and dates[0] == "2014-01-03", (len(dates), dates[0])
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
json.dump(base, open(os.path.join(OUT, "main_pm_1417.json"), "w"), indent=0)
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
    if v["published"] >= "2014-01-01":
        y = max(v["diluted_shares_m"], key=int)
        v["diluted_shares_m"] = {y: v["diluted_shares_m"][y]}
V["no buyback term (one share count)"] = (f, engine0)
# the volume signal on cigarettes and heated tobacco units together (the Q1-Q3 2017 prints; the cigarettes' row is the rule)
f = copy.deepcopy(facts0)
n_htu = 0
for p in f["prints"]:
    r = p["raw"]
    if "vol_cig_htu_m" in r:
        p["vol_pct"] = round(round((r["vol_cig_htu_m"] / r["vol_cig_htu_prior_m"] - 1) * 100, 2), 1)
        r["vol_m"], r["vol_prior_m"] = r["vol_cig_htu_m"], r["vol_cig_htu_prior_m"]
        n_htu += 1
assert n_htu == 3, n_htu
V["volume on cigarettes and heated tobacco units (2017)"] = (f, engine0)
# the reported ranges without the one-offs they state they include (approximately: the 2014 Australia and Netherlands restructuring
# charges, $0.03 in the Q1 2014 range, $0.25 in the Q2 2014 and 8-K of 2014-06-26 ranges, $0.27 in the Q3 2014 range; 2017's $0.04
# favorable tax item in the Q1-Q3 2017 ranges)
f = copy.deepcopy(facts0)
ADJ = {"Q1 2014": 0.03, "Q2 2014": 0.25, "Q3 2014": 0.27, "Q1 2017": -0.04, "Q2 2017": -0.04, "Q3 2017": -0.04}
for p in f["prints"]:
    if p["quarter"] in ADJ:
        p["guide"]["eps"] = [round(x + ADJ[p["quarter"]], 2) for x in p["guide"]["eps"]]
for g in f["guides"]:
    if g["published"] == "2014-06-26":
        g["eps"] = [round(x + 0.25, 2) for x in g["eps"]]
V["guides without their stated one-off items"] = (f, engine0)
# FY2013 and FY2014 at the company's adjusted EPS ($5.40 and $5.02: asset impairment and exit costs and tax items removed, which the
# company books most years), from the vintage that first holds each year
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2014-02-06":
        v["eps_normalized"]["2013"] = 5.40
    if v["published"] >= "2015-02-05":
        v["eps_normalized"]["2014"] = 5.02
V["FY2013-FY2014 at the company's adjusted EPS ($5.40, $5.02)"] = (f, engine0)
for name, (f, e) in V.items():
    r = classify_all(f, e, "v")
    n, nt, mv, span = diff(base, r)
    print(f"{name}: {n} classes, {nt} tiers {mv} {span or ''}")
