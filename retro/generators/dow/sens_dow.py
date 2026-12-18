#!/usr/bin/env python3
"""How far each DOW 2008-2021 judgement call moves the classes: rebuild the built dates (2019-07-26 to 2021-12-31) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/dow/sens_dow.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_dow as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("DOW"), load_series("^GSPC")
dow = B.trading_days("DOW")
dates = [d for d in weekly_dates(B.MODEL_FROM, "2021-12-31", sorted(spx), facts0["prints"])
         if not B.gate(d, facts0, {k: c for k, c in dow.items() if k <= d})]
assert len(dates) == 128, len(dates)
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
    ch = [d for d in dates if a[d][0] != b[d][0]]
    for d in ch:
        k = f"{a[d][0]}->{b[d][0]}"
        mv[k] = mv.get(k, 0) + 1
    return len(ch), sum(a[d][1] != b[d][1] for d in dates), mv, (ch[0], ch[-1]) if ch else None


def signals_at(engine, col):
    vals = {"sales_pct": (-42.0, 21.0), "price_pct": (-20.0, 9.0), "volume_pct": (4.0, 6.0), "gross_margin_bp": (-50.0, 30.0),
            "pretax_margin_bp": (-3860.0, 1340.0)}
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
json.dump(base, open(os.path.join(OUT, "main_dow.json"), "w"), indent=0)
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2))
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5))
old = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(old) == 1
V["no net share change in BASE"] = (facts0, engine0.replace(old, "BUYBACK = 0.0"))

# Operating EPS where the company publishes it on the reported basis (FY2020 $1.66, the Q4 2020 release; the 10-K keeps it)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p.get("fy_actual", {}).get("fy") == 2020:
        p["fy_actual"]["eps_gaap"] = 1.66
for v in f["history_vintages"]:
    if "2020" in v["eps_normalized"]:
        v["eps_normalized"]["2020"] = 1.66
V["FY2020 at the reported Operating EPS ($1.66)"] = (f, engine0)

# FY2019 kept at the Q4 2019 release's pro forma Operating EPS ($3.53), a pro forma figure (not a rule of method r2)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p.get("fy_actual", {}).get("fy") == 2019:
        t = p["fy_actual"]["one_off_test"]
        p["fy_actual"]["eps_gaap"] = 3.53
        t.update(loss=False, distorted=False, kept=True, eps_gaap=3.53, basis="Reported results", net_after_tax_m=0.0, income_m=2634.0,
                 listed_charges_after_tax_m=0.0, listed_benefits_after_tax_m=0.0)
for v in f["history_vintages"]:
    if "2019" in v["eps_excluded"]:
        del v["eps_excluded"]["2019"]
        v["eps_normalized"]["2019"] = 3.53
V["FY2019 kept at the pro forma Operating EPS ($3.53)"] = (f, engine0)

# FY2017 a gap only: 2014-2016 kept (the recast 8-K's and 10-Ks' Item 6 years)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, per in v["periods"].items():
        if int(y) < 2017 and per["eps_diluted"] > 0:
            v["eps_normalized"][y] = per["eps_diluted"]
            v["revenue_usd_b"][y] = round(per["net_sales_m"] / 1000, 3)
            if "diluted_shares_m" in per:
                v["diluted_shares_m"][y] = per["diluted_shares_m"]
    v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
    v["revenue_usd_b"] = {**{"2017": round(v["periods"]["2017"]["net_sales_m"] / 1000, 3)}, **v["revenue_usd_b"]}
    v["revenue_usd_b"] = dict(sorted(v["revenue_usd_b"].items()))
    if "diluted_shares_m" in v["periods"]["2017"]:
        v["diluted_shares_m"]["2017"] = v["periods"]["2017"]["diluted_shares_m"]
    v["diluted_shares_m"] = dict(sorted(v["diluted_shares_m"].items()))
    v["eps_excluded"] = {"2017": "a GAAP loss (sensitivity: a gap only)", **v["eps_excluded"]}
V["FY2017 a gap only (2014-2016 kept)"] = (f, engine0)

# the price and volume variances against a pro forma year-ago quarter read as stated
f = copy.deepcopy(facts0)
stated = {"Q2 2019": (-9.0, -3.0), "Q3 2019": (-12.0, -2.0), "Q4 2019": (-12.0, -2.0), "Q1 2020": (-8.0, -2.0)}
for p in f["prints"]:
    if p["quarter"] in stated:
        p["price_pct"], p["volume_pct"] = stated[p["quarter"]]
        p["variance_basis"] = "as reported (sensitivity)"
V["the pro forma variances read as stated"] = (f, engine0)
for name, (f, e) in V.items():
    n, nt, mv, span = diff(base, classify_all(f, e, "v"))
    print(f"{name}: {n} classes {mv}{f' ({span[0]} .. {span[1]})' if span else ''}, {nt} tiers", flush=True)
