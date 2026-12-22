#!/usr/bin/env python3
"""How far each PM 2018-2021 judgement call moves the classes: rebuild the 209 built dates (2018-01-05 to 2021-12-31) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pm/sens_pm_1821.py <scratch-out>
"""
import contextlib, copy, io, json, os, re, runpy, shutil, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_pm as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("PM"), load_series("^GSPC")
dates = [d for d in weekly_dates("2018-01-01", "2021-12-31", sorted(spx), facts0["prints"])]
assert len(dates) == 209 and dates[0] == "2018-01-05", (len(dates), dates[0])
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


def new_prints(f):
    return [p for p in f["prints"] if p["published"] >= "2018-01-01"]


base = classify_all(facts0, engine0, "main")
cnt, tiers, by_year = {}, {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("main:", cnt, tiers)
print("by year:", by_year)
json.dump(base, open(os.path.join(OUT, "main_pm_1821.json"), "w"), indent=0)
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2))
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5))
f = copy.deepcopy(facts0)
for p in new_prints(f):
    p["sales_xc_pct"] = p["sales_pct"]
    p["raw"]["fx_m"] = 0.0
V["BASE on reported growth (currency in)"] = (f, engine0)
# the net revenue growth guides unused: BASE the latest quarter's growth excluding currency (the 2008-2017 fallback)
f = copy.deepcopy(facts0)
for g in [p["guide"] for p in new_prints(f)] + f["guides"]:
    g.pop("rev_growth", None), g.pop("rev_quote", None)
V["the net revenue growth guides unused"] = (f, engine0)
# the one-sided bounds read as points ('at least $X' as $X)
f = copy.deepcopy(facts0)
nb = 0
for g in [p["guide"] for p in new_prints(f)] + f["guides"]:
    if g.get("eps_bound"):
        v = float(re.search(r"at least \$([\d.]+)", g["eps_bound"]).group(1))
        g["eps"] = [v, v]
        g.pop("eps_bound")
        nb += 1
assert nb == 8, nb
V["the 'at least' bounds read as points"] = (f, engine0)
# the Q1 2020 withdrawal unread: the Q4 2019 forecast (its bound and its 5% net revenue guide) stands
f = copy.deepcopy(facts0)
q4 = next(p for p in f["prints"] if p["quarter"] == "Q4 2019")
q1 = next(p for p in f["prints"] if p["quarter"] == "Q1 2020")
q1["guide"] = copy.deepcopy(q4["guide"])
V["the Q1 2020 withdrawal unread"] = (f, engine0)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["published"] < "2018-01-01"]
V["the 8-K forecast revisions unused (the print's forecast stands)"] = (f, engine0)
f = copy.deepcopy(facts0)
for p in new_prints(f):
    r = p["raw"]
    p["vol_pct"] = round(round((r["vol_cig_htu_m"] / r["vol_cig_htu_prior_m"] - 1) * 100, 2), 1)
    r["vol_m"], r["vol_prior_m"] = r["vol_cig_htu_m"], r["vol_cig_htu_prior_m"]
V["volume on cigarettes and heated tobacco units"] = (f, engine0)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2018-01-01":
        y = max(v["diluted_shares_m"], key=int)
        v["diluted_shares_m"] = {y: v["diluted_shares_m"][y]}
V["no buyback term (one share count)"] = (f, engine0)


def adjusted(f, fy, eps):
    """A year at the company's adjusted diluted EPS from its Q4 release, in every later vintage."""
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["fy"] == fy:
            a["eps_gaap"] = a["one_off_test"]["eps_gaap"] = eps
        if a and a["prior_year"]["fy"] == fy:
            a["prior_year"]["eps_gaap"] = a["prior_year"]["one_off_test"]["eps_gaap"] = eps
    for v in f["history_vintages"]:
        if str(fy) in v["eps_normalized"]:
            v["eps_normalized"][str(fy)] = eps


f = copy.deepcopy(facts0)
adjusted(f, 2017, 4.72)
V["FY2017 at the company's adjusted $4.72 (without the tax items)"] = (f, engine0)
f = copy.deepcopy(facts0)
adjusted(f, 2019, 5.19)
V["FY2019 at the company's adjusted $5.19"] = (f, engine0)
f = copy.deepcopy(facts0)
adjusted(f, 2017, 4.72)
adjusted(f, 2019, 5.19)
V["FY2017 and FY2019 at the adjusted EPS"] = (f, engine0)
for name, (f, e) in V.items():
    r = classify_all(f, e, "v")
    n, nt, mv, span = diff(base, r)
    print(f"{name}: {n} classes, {nt} tiers {mv} {span or ''}", flush=True)
