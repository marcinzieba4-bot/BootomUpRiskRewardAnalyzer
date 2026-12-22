#!/usr/bin/env python3
"""How far each ABBV 2018-2021 judgement call moves the classes: rebuild the 209 built dates (2018-01-05 to 2021-12-31) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/abbv/sens_abbv_1821.py <scratch-out>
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
weekly = weekly_dates("2018-01-01", "2021-12-31", sorted(spx), facts0["prints"])
dates = [d for d in weekly if not B.gate(d, facts0, {k: c for k, c in abbv.items() if k <= d})]
assert len(dates) == 209 and dates[0] == "2018-01-05", (len(dates), dates[0])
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
json.dump(base, open(os.path.join(OUT, "main_abbv_1821.json"), "w"), indent=0)
NEW = lambda p: p["published"] >= "2018-01-01"
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2))
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5))
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if NEW(p) and p["guide"].get("eps_adjusted"):
        p["guide"]["eps"] = list(p["guide"]["eps_adjusted"])
V["the adjusted EPS guides as each year's field"] = (f, engine0)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if NEW(p):
        p["sales_xc_pct"] = p["sales_pct"]
V["BASE on reported growth (exchange in)"] = (f, engine0)
# the five quarters whose release states growth excluding exchange only as 'Comparable Operational' (pro forma): BASE at 0% there
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if NEW(p) and "Comparable Operational" in p["xc_note"]:
        p["sales_xc_pct"] = 0.0
V["BASE at 0% on the five comparable-operational quarters"] = (f, engine0)
# FY2018 excluded as distorted (its after-tax one-offs, $4,744M, are the range's closest to its $5,687M net earnings)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and a["fy"] == 2018:
        a["excluded"] = True
        a["one_off_test"]["kept"] = False
        a["excluded_why"] = "SENSITIVITY"
for v in f["history_vintages"]:
    if "2018" in v.get("eps_normalized", {}):
        v["eps_normalized"].pop("2018")
        v["eps_excluded"] = {**v["eps_excluded"], "2018": "SENSITIVITY"}
        v["one_off_tests"]["2018"]["kept"] = False
V["FY2018 excluded (the Stemcentrx impairment read as distorting)"] = (f, engine0)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if NEW(p):
        p["guide"].pop("rev_guide_usd_b", None)
V["the 2018 revenue guide unused"] = (f, engine0)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if NEW(p):
        p["guide"].pop("rev_guide_pct", None)
V["the 2020 standalone revenue growth guide unused"] = (f, engine0)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if NEW(p) and p["guide"].get("one_off_estimate"):
        p["guide"]["no_field"] = "SENSITIVITY"
V["the four ranges with an estimated one-off share given no field"] = (f, engine0)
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
