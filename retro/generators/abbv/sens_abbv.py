#!/usr/bin/env python3
"""How far each ABBV 2008-2013 judgement call moves the classes: rebuild the 43 built dates (2013-03-15 to 2013-12-31) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/abbv/sens_abbv.py <scratch-out>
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
weekly = weekly_dates("2012-12-31", "2013-12-31", sorted(spx), facts0["prints"])
dates = [d for d in weekly if not B.gate(d, facts0, {k: c for k, c in abbv.items() if k <= d})]
assert len(dates) == 43 and dates[0] == "2013-03-15", (len(dates), dates[0])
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
print("by date:", " ".join(f"{d[5:]}:{base[d][0][0]}" for d in dates))
json.dump(base, open(os.path.join(OUT, "main_abbv.json"), "w"), indent=0)
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2))
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5))
# the adjusted EPS guides (they also remove the recurring intangible asset amortization and acquired IPR&D) as the year's field
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["guide"].get("eps_adjusted"):
        p["guide"]["eps"] = list(p["guide"]["eps_adjusted"])
V["the adjusted EPS guides as the FY2013 field"] = (f, engine0)
# BASE on reported net sales growth (exchange in) instead of the operational growth
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p["sales_xc_pct"] = p["sales_pct"]
V["BASE on reported growth (exchange in)"] = (f, engine0)
# the 1,577 million distributed shares read as a count for 2012 (a net buyback from the Q1 2013 print's 1,605 million is not a year)
# is inert within 2013 (no AbbVie full-year count), so it is not run; FY2011's $2.18 (the Depakote charge) excluded as distorted
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["eps_normalized"]:
        v["eps_excluded"] = {"2011": "sensitivity: FY2011 excluded (the $1.5 billion Depakote charge)"}
        v["eps_normalized"].pop("2011")
V["FY2011 excluded (the Depakote charge)"] = (f, engine0)
for name, (f, e) in V.items():
    r = classify_all(f, e, "v")
    n, nt, mv, span = diff(base, r)
    print(f"{name}: {n} classes, {nt} tiers {mv} {span or ''}")
# the gate's sensitivity: the information statements' pro forma 2011 EPS ($2.03) counted as a year
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["source"] in ("ABBV1", "ABBV2"):
        v["periods"]["2011"]["eps_diluted"] = v["periods"]["2011"]["eps_pro_forma"]
wk = B.weekly_dates("2008-01-01", B.PRE_LISTING_END, sorted(spx)) + weekly
gain = [d for d in wk if B.gate(d, facts0, {k: c for k, c in abbv.items() if k <= d})
        and not B.gate(d, f, {k: c for k, c in abbv.items() if k <= d})]
print(f"the pro forma 2011 EPS counted: {len(gain)} more dates pass the gate ({gain[0] if gain else '-'} .. {gain[-1] if gain else '-'})")
