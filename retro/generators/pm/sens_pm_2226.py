#!/usr/bin/env python3
"""How far each PM 2022-2026 judgement call moves the classes: rebuild the 256 built dates (2022-01-07 to 2026-11-27) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pm/sens_pm_2226.py <scratch-out>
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
dates = [d for d in weekly_dates("2022-01-01", "2026-11-27", sorted(spx), facts0["prints"])]
assert len(dates) == 256 and dates[0] == "2022-01-07", (len(dates), dates[0])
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
    vals = {"vol_pct": (1.0, 6.0), "gross_margin_bp": (-250.0, 180.0), "sales_pct": (-2.0, 14.0), "opex_gap_pp": (23.0, -3.0)}
    e = engine
    for k, (bear, xbull) in vals.items():
        old = f'_f(LATEST["{k}"])'
        assert e.count(old) == 1, k
        e = e.replace(old, repr(bear if col == 2 else xbull))
    old = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["op_margin_bp"])'
    assert e.count(old) == 1
    return e.replace(old, repr(-410.0 if col == 2 else 180.0))


def new_prints(f):
    return [p for p in f["prints"] if p["published"] >= "2022-01-01"]


base = classify_all(facts0, engine0, "main")
cnt, tiers, by_year = {}, {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("main:", cnt, tiers)
print("by year:", by_year)
json.dump(base, open(os.path.join(OUT, "main_pm_2226.json"), "w"), indent=0)
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2))
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5))
f = copy.deepcopy(facts0)
for p in new_prints(f):
    p["guide"].pop("margin_step_bp", None), p["guide"].pop("margin_quote", None)
V["no margin step (the 2022-2023 margin guides unused)"] = (f, engine0)
f = copy.deepcopy(facts0)
for p in new_prints(f):
    if p["quarter"] in ("Q1 2022", "Q2 2022", "Q3 2022"):
        for k in ("rev_growth", "rev_quote", "margin_step_bp", "margin_quote"):
            p["guide"].pop(k, None)
V["the 2022 pro forma (Russia and Ukraine excluded) guides unused"] = (f, engine0)
f = copy.deepcopy(facts0)
for g in [p["guide"] for p in new_prints(f)]:
    g.pop("rev_growth", None), g.pop("rev_quote", None)
V["the net revenue growth guides unused"] = (f, engine0)
f = copy.deepcopy(facts0)
for p in new_prints(f):
    p["sales_xc_pct"] = p["sales_pct"]
    p["raw"]["fx_m"] = 0.0
    p["guide"].pop("rev_growth", None), p["guide"].pop("rev_quote", None)
V["BASE on reported growth (currency in), no revenue guide"] = (f, engine0)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["published"] < "2022-01-01"]
V["the 8-K forecast revisions unused (the print's forecast stands)"] = (f, engine0)
f = copy.deepcopy(facts0)
for p in new_prints(f):
    r = p["raw"]
    p["vol_pct"] = round(round((r["vol_cig_htu_m"] / r["vol_cig_htu_prior_m"] - 1) * 100, 2), 1)
    r["vol_m"], r["vol_prior_m"] = r["vol_cig_htu_m"], r["vol_cig_htu_prior_m"]
V["volume on cigarettes and heated tobacco units"] = (f, engine0)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2022-01-01":
        y = max(v["diluted_shares_m"], key=int)
        v["diluted_shares_m"] = {y: v["diluted_shares_m"][y]}
V["no buyback term (one share count)"] = (f, engine0)


def set_eps(f, fy, eps):
    """A year at another EPS in every filing that holds it from 2022."""
    for p in new_prints(f):
        a = p.get("fy_actual")
        if a and a["fy"] == fy:
            a["eps_gaap"] = a["one_off_test"]["eps_gaap"] = eps
        if a and a["prior_year"]["fy"] == fy:
            a["prior_year"]["eps_gaap"] = a["prior_year"]["one_off_test"]["eps_gaap"] = eps
    for v in f["history_vintages"]:
        if v["published"] >= "2022-01-01" and str(fy) in v["eps_normalized"]:
            v["eps_normalized"][str(fy)] = eps


f = copy.deepcopy(facts0)
set_eps(f, 2024, 6.01)
V["FY2024 without the RBH impairment (a derived $4.52 + $1.49 = $6.01)"] = (f, engine0)
f = copy.deepcopy(facts0)
adj = {}
for p in new_prints(f):
    a = p.get("fy_actual")
    if a:
        adj[a["fy"]] = a["eps_adjusted"]
        adj.setdefault(a["prior_year"]["fy"], a["prior_year"]["eps_adjusted"])
for fy, e in adj.items():
    set_eps(f, fy, e)
print("adjusted EPS used:", adj)
V["FY2021-FY2025 at the company's adjusted EPS (amortization removed)"] = (f, engine0)
_my = B.minus_years
B.minus_years = lambda d, n: _my(d, 5 if n == 10 else n)
r5 = classify_all(facts0, engine0, "five")
B.minus_years = _my
n, nt, mv, span = diff(base, r5)
print(f"a five-year P/E window: {n} classes, {nt} tiers {mv} {span or ''}", flush=True)
for name, (f, e) in V.items():
    r = classify_all(f, e, "v")
    n, nt, mv, span = diff(base, r)
    print(f"{name}: {n} classes, {nt} tiers {mv} {span or ''}", flush=True)
