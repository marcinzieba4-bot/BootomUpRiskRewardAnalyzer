#!/usr/bin/env python3
"""How far each AWK 2018-2021 judgement call moves the classes: rebuild the 209 dates of 2018-01-05 to 2021-12-31 with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/awk/sens_awk_1821.py <scratch-out>
"""
import contextlib, copy, inspect, io, json, os, runpy, shutil, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_awk as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AWK"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(spx), facts0["prints"])
assert len(dates) == 209, len(dates)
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
    vals = {"sales_pct": (-10.0, 7.0), "om_gap_pp": (2.0, -4.0), "op_margin_x_bp": (-420.0, 180.0), "int_gap_pp": (11.0, -28.0),
            "pretax_margin_x_bp": (-630.0, 610.0)}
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
json.dump(base, open(os.path.join(OUT, "main_awk_1821.json"), "w"), indent=0)
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2))
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5))
old = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(old) == 1
V["no net share change in BASE"] = (facts0, engine0.replace(old, "BUYBACK = 0.0"))

f = copy.deepcopy(facts0)                       # the rollover rule throughout 2018-2021: no EPS guide read
f["guides"] = [g for g in f["guides"] if g["published"] < "2018-01-01" or g["fy"] < 2018]
V["no EPS guide for 2018-2021 (the last full year's EPS stands)"] = (f, engine0)

f = copy.deepcopy(facts0)                       # GAAP throughout: no company figure from 2018, the GAAP ranges where a filing gives both
f["company_eps"] = [c for c in f["company_eps"] if c["published"] < "2018-01-01"]
for g in f["guides"]:
    if g.get("gaap_range") and g["published"] >= "2018-01-01":
        g["lo"], g["hi"] = g["gaap_range"]
V["GAAP EPS throughout (no company figure from 2018; the GAAP ranges where given)"] = (f, engine0)

f = copy.deepcopy(facts0)                       # FY2017 at GAAP $2.38 (the TCJA re-measurement in), the GAAP 2017 range
f["company_eps"] = [c for c in f["company_eps"] if c["fy"] != 2017]
for g in f["guides"]:
    if g.get("gaap_range") and g["fy"] == 2017 and g["published"] >= "2018-01-01":
        g["lo"], g["hi"] = g["gaap_range"]
V["FY2017 at GAAP (the TCJA re-measurement in)"] = (f, engine0)

f = copy.deepcopy(facts0)                       # FY2018 at GAAP $3.15 (the Keystone impairment and the other items in)
f["company_eps"] = [c for c in f["company_eps"] if c["fy"] != 2018]
for g in f["guides"]:
    if g.get("gaap_range") and g["fy"] == 2018:
        g["lo"], g["hi"] = g["gaap_range"]
V["FY2018 at GAAP (the Keystone impairment in)"] = (f, engine0)

f = copy.deepcopy(facts0)                       # FY2019 at GAAP $3.43 (the loss on the sale of Keystone in)
f["company_eps"] = [c for c in f["company_eps"] if c["fy"] != 2019]
for g in f["guides"]:
    if g.get("gaap_range") and g["fy"] == 2019:
        g["lo"], g["hi"] = g["gaap_range"]
V["FY2019 at GAAP (the loss on the sale of Keystone in)"] = (f, engine0)

f = copy.deepcopy(facts0)                       # the Q1 2020 adjusted range (the held-for-sale depreciation added back) as the guide
for g in f["guides"]:
    if g.get("adjusted_range"):
        g["lo"], g["hi"] = g["adjusted_range"]
V["the Q1 2020 adjusted FY2020 range ($3.79-3.89) instead of the GAAP $3.85-3.95"] = (f, engine0)


def adjust(f, quarter, d_om=0.0, d_om_prior=0.0, d_op=0.0, d_op_prior=0.0):
    """Take a listed one-off out of a print's figures (pre-tax, $ millions): d_om out of operation and maintenance, d_op out of other
    operating lines (gains and losses on dispositions); re-derive its rates."""
    p = next(x for x in f["prints"] if x["quarter"] == quarter)
    r = p["raw"]
    r["om_m"] -= d_om; r["om_prior_m"] -= d_om_prior
    r["oi_m"] += d_om + d_op; r["oi_prior_m"] += d_om_prior + d_op_prior
    r["pti_m"] += d_om + d_op; r["pti_prior_m"] += d_om_prior + d_op_prior
    g = lambda a, b: (b / a - 1) * 100
    m = lambda x, i, rv: (x + i) / rv * 100
    p["om_gap_pp"] = round(g(r["om_prior_m"], r["om_m"]) - g(r["rev_prior_m"], r["rev_m"]), 1)
    p["op_margin_x"] = round(m(r["oi_m"], r["imp_m"], r["rev_m"]), 2)
    p["op_margin_x_bp"] = round((m(r["oi_m"], r["imp_m"], r["rev_m"]) - m(r["oi_prior_m"], r["imp_prior_m"], r["rev_prior_m"])) * 100, 1)
    p["pretax_margin_x"] = round(m(r["pti_m"], r["imp_m"], r["rev_m"]), 2)
    p["pretax_margin_x_bp"] = round((m(r["pti_m"], r["imp_m"], r["rev_m"]) - m(r["pti_prior_m"], r["imp_prior_m"], r["rev_prior_m"])) * 100, 1)


f = copy.deepcopy(facts0)                       # the prints without the listed operating one-offs (pre-tax, as the releases state them)
adjust(f, "Q2 2018", d_om=-20.0)                               # the Freedom Industries insurance recovery, $20 million
adjust(f, "Q3 2018", d_op=14.0, d_om_prior=-22.0)              # the Contract Services Group gain, $14 million; the year-ago insurance benefit
adjust(f, "Q1 2019", d_om=-4.0)                                # the Freedom Industries liability reduction, $4 million
adjust(f, "Q2 2019", d_om_prior=-20.0)
adjust(f, "Q3 2019", d_op_prior=14.0)
adjust(f, "Q4 2019", d_op=-44.0)                               # the loss on the sale of Keystone, $44 million
adjust(f, "Q1 2020", d_om_prior=-4.0)
adjust(f, "Q4 2020", d_op_prior=-44.0)
V["the prints without the listed operating one-offs (insurance, CSG gain, Keystone loss)"] = (f, engine0)

for name, (ff, e) in V.items():
    n, nt, mv, span = diff(base, classify_all(ff, e, "v"))
    print(f"{name}: {n} classes {mv}{f' ({span[0]} .. {span[1]})' if span else ''}, {nt} tiers", flush=True)

# the ten-year history cut (a builder change of this batch) not applied: the history keeps every year back to 2008
c0 = B.compose
src = inspect.getsource(c0).replace(" and y > last - 10]", "]")
assert src != inspect.getsource(c0)
exec(src, B.__dict__)
n, nt, mv, span = diff(base, classify_all(facts0, engine0, "v"))
print(f"no ten-year history cut (every year back to 2008 kept): {n} classes {mv}{f' ({span[0]} .. {span[1]})' if span else ''}, {nt} tiers")
B.compose = c0
