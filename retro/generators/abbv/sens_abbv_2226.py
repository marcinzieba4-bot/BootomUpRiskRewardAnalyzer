#!/usr/bin/env python3
"""How far each ABBV 2022-2026 judgement call moves the classes: rebuild the 259 built dates (2022-01-07 to 2026-12-18) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/abbv/sens_abbv_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_abbv as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ABBV"), load_series("^GSPC")
abbv = B.trading_days("ABBV")
weekly = weekly_dates("2022-01-01", "2026-12-18", sorted(spx), facts0["prints"])
dates = [d for d in weekly if not B.gate(d, facts0, {k: c for k, c in abbv.items() if k <= d})]
assert len(dates) == 259 and dates[0] == "2022-01-07", (len(dates), dates[0])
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
    vals = {"us_pct": (7.0, 11.0), "intl_xc_pct": (6.0, 12.0), "sales_pct": (-7.0, 12.0), "gross_margin_bp": (60.0, 210.0),
            "op_margin_bp": (-1430.0, 1090.0)}
    e = engine
    for k, (bear, xbull) in vals.items():
        old = f'_f(LATEST["{k}"])'
        assert e.count(old) == 1, k
        e = e.replace(old, repr(bear if col == 2 else xbull))
    return e


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
print("by date:", " ".join(f"{d[2:]}:{base[d][0][0]}" for d in dates))
json.dump(base, open(os.path.join(OUT, "main_abbv_2226.json"), "w"), indent=0)
NEW = lambda p: p["published"] >= "2022-01-01"
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2))
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5))
# the adjusted EPS guides as each year's field (they also remove recurring amortization and contingent consideration)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if NEW(p) and p["guide"].get("eps_adjusted"):
        if not p["guide"]["quotes"]:
            p["guide"]["quotes"] = [p["guide"]["adj_quote"]]
        p["guide"]["eps"] = list(p["guide"]["eps_adjusted"])
        p["guide"].pop("adjusted_only", None)
V["the adjusted EPS guides as each year's field"] = (f, engine0)
# FY2024 kept: the one-off test on the net of its listed items ($5,408M of charges less $1,819M of tax benefits, $3,589M, under its
# $4,278M of net earnings)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and a["fy"] == 2024:
        a["excluded"] = False
        a["one_off_test"]["kept"] = True
        a.pop("excluded_why", None)
for v in f["history_vintages"]:
    if "2024" in v.get("eps_excluded", {}):
        v["eps_excluded"].pop("2024")
        v["eps_normalized"]["2024"] = v["periods"]["2024"]["eps_diluted"]
        v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
        v["one_off_tests"]["2024"]["kept"] = True
V["FY2024 kept (the one-off test on the net of its listed items)"] = (f, engine0)
# the Q4 2021 release's GAAP range for 2022 unused (FY21's GAAP EPS stands instead, on its own dates and after the adjusted-only updates)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q4 2021":
        p["guide"]["no_field"] = "SENSITIVITY"
V["the Q4 2021 GAAP range for 2022 unused"] = (f, engine0)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if NEW(p):
        p["sales_xc_pct"] = p["sales_pct"]
V["BASE on reported growth (exchange in)"] = (f, engine0)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "diluted_shares_m" in v:
        v["diluted_shares_m"] = {k: 1777.0 for k in v["diluted_shares_m"]}
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["diluted_shares_m"] = 1777.0
V["no net share change in BASE"] = (f, engine0)
for name, (f, e) in V.items():
    r = classify_all(f, e, "v")
    n, nt, mv, span = diff(base, r)
    print(f"{name}: {n} classes, {nt} tiers {mv} {span or ''}")
