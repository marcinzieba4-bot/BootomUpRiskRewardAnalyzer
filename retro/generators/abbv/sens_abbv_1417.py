#!/usr/bin/env python3
"""How far each ABBV 2014-2017 judgement call moves the classes: rebuild the 209 built dates (2014-01-03 to 2017-12-29) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/abbv/sens_abbv_1417.py <scratch-out>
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
weekly = weekly_dates("2014-01-01", "2017-12-31", sorted(spx), facts0["prints"])
dates = [d for d in weekly if not B.gate(d, facts0, {k: c for k, c in abbv.items() if k <= d})]
assert len(dates) == 209 and dates[0] == "2014-01-03", (len(dates), dates[0])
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
json.dump(base, open(os.path.join(OUT, "main_abbv_1417.json"), "w"), indent=0)
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2))
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5))
# the adjusted EPS guides (they also remove the recurring amortization, IPR&D and collaboration payments) as each year's field
f = copy.deepcopy(facts0)
for p in f["prints"] + f["guides"]:
    g = p["guide"] if "guide" in p else p
    if g.get("eps_adjusted"):
        g["eps"] = list(g["eps_adjusted"])
        g.pop("no_field", None)
V["the adjusted EPS guides as each year's field"] = (f, engine0)
# BASE on reported net sales growth (exchange in) instead of the operational growth
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p["sales_xc_pct"] = p["sales_pct"]
V["BASE on reported growth (exchange in)"] = (f, engine0)
# FY2014 kept at GAAP $1.10 (the Shire transaction costs read as not distorting)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and a["fy"] == 2014:
        a["excluded"] = False
        a["one_off_test"]["kept"] = True
for v in f["history_vintages"]:
    if "2014" in v.get("eps_excluded", {}):
        v["eps_excluded"].pop("2014")
        v["eps_normalized"]["2014"] = 1.10
        v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
        v["one_off_tests"]["2014"]["kept"] = True
V["FY2014 kept at GAAP $1.10"] = (f, engine0)
# the Q3 2014 GAAP range ($1.15-1.17) used as published
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p["guide"].pop("no_field", None)
V["the Q3 2014 GAAP range used as published"] = (f, engine0)
# the 2014 revenue guide unused (BASE on the latest quarter's operational growth)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p["guide"].pop("rev_guide_usd_b", None)
V["the 2014 revenue guide unused"] = (f, engine0)
# no net share change in BASE (one share count only)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "diluted_shares_m" in v:
        v["diluted_shares_m"] = {k: s for k, s in v["diluted_shares_m"].items() if k == "2013"}
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["diluted_shares_m"] = 1604.0
V["no net share change in BASE"] = (f, engine0)
for name, (f, e) in V.items():
    r = classify_all(f, e, "v")
    n, nt, mv, span = diff(base, r)
    print(f"{name}: {n} classes, {nt} tiers {mv} {span or ''}")
