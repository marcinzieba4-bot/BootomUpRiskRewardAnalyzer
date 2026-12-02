#!/usr/bin/env python3
"""How far each INTC 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/intc/sens_intc_1013.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_intc as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("INTC"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def classify_all(facts, engine, tag, mod=B):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            mod.build(d, facts, raw, spx, engine, out)
        mp = os.path.join(out, d, "model.py")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(mp, run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return res


def diff(a, b):
    mv = {}
    for d in dates:
        if a[d][0] != b[d][0]:
            k = f"{a[d][0]}->{b[d][0]}"
            mv[k] = mv.get(k, 0) + 1
    ch = [d for d in dates if a[d][0] != b[d][0]]
    return len(ch), sum(a[d][1] != b[d][1] for d in dates), mv, (ch[0], ch[-1]) if ch else None


def pr(f, q):
    return next(p for p in f["prints"] if p["quarter"] == q)


def set_oi(p, cur=None, ya=None, eps=None, eps_prior=None):
    r = p["raw"]
    if cur is not None:
        r["op_income_m"] = cur
    if ya is not None:
        r["op_income_prior_m"] = ya
    om, om0 = r["op_income_m"] / r["sales_m"] * 100, r["op_income_prior_m"] / r["sales_prior_m"] * 100
    p.update(op_margin=round(om + 0.0, 2), op_margin_bp=round((om - om0) * 100 + 0.0, 1))
    if eps is not None:
        p["eps_q"] = eps
    if eps_prior is not None:
        p["eps_q_prior"] = eps_prior


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_intc_1013.json"), "w"), indent=0)
V = {}
# 1. FY2008 and FY2009 at GAAP ($0.92 and $0.77: the Clearwire impairment, the EC fine and the AMD settlement in)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, g in (("2008", 0.92), ("2009", 0.77)):
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = g
a = pr(f, "Q4 2009")["fy_actual"]
a["eps_normalized"] = 0.77
a.pop("prior_eps")
V["FY2008 and FY2009 at GAAP ($0.92, $0.77)"] = (f, engine0, B)
# 2. FY2008 at GAAP only (the Clearwire impairment in; FY2009 at the company's $1.17)
f = copy.deepcopy(facts0)
for v in f["history_vintages"][3:]:
    if "2008" in v["eps_normalized"]:
        v["eps_normalized"]["2008"] = 0.92
pr(f, "Q4 2009")["fy_actual"].pop("prior_eps")
V["FY2008 at GAAP only ($0.92)"] = (f, engine0, B)
# 3. the one-off quarters at GAAP: Q4 2009's AMD settlement and the year-ago EC fine and AMD settlement in the Q2 and Q4 2010 prints
f = copy.deepcopy(facts0)
set_oi(pr(f, "Q4 2009"), cur=2497.0, ya=1539.0, eps=0.40, eps_prior=0.04)
set_oi(pr(f, "Q2 2010"), ya=-12.0, eps_prior=-0.07)
set_oi(pr(f, "Q4 2010"), ya=2497.0, eps_prior=0.40)
q4 = pr(f, "Q4 2010")
r = q4["restated"]
om0 = 2497.0 / q4["raw"]["sales_prior_m"] * 100
r["op_margin_bp"] = round((r["raw"]["op_income_m"] / q4["raw"]["sales_m"] * 100 - om0) * 100 + 0.0, 1)
V["the 2009-2010 one-off quarters at GAAP"] = (f, engine0, B)
# 4. Q4 2010 as released (no restatement from the FY2010 10-K)
f = copy.deepcopy(facts0)
pr(f, "Q4 2010").pop("restated")
V["Q4 2010 as released (the FY2010 10-K's chipset charge not read back)"] = (f, engine0, B)
# 5. FY2001 excluded as distorted (the 2008-2009 batch's EPS call): history and window from FY2002
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        v[k] = {y: x for y, x in v[k].items() if int(y) >= 2002}
    v["pe_window_start"] = "2001-12-30"
V["FY2001 excluded (acquisition items as one-offs): history and window from FY2002"] = (f, engine0, B)
# 6. no revenue guide used: the latest quarter's revenue growth on every date
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["published"] < "2010-01-01"]
V["no revenue guide: the latest quarter's revenue growth throughout"] = (f, engine0, B)
# 7. the 8-K updates unused (the releases' own ranges stand: 2010-08-27, 2011-01-31, 2011-12-12, 2012-09-07)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (g["published"] >= "2010-01-01" and g["doc"].startswith("8-K"))]
V["the 8-K outlook updates unused"] = (f, engine0, B)
# 8. the fiscal-year revenue guides given in numbers replace the next quarter's: FY2012 '3 percent and 5 percent' (Q2 2012 release, to
#    the 8-K of 2012-09-07, which withdraws it) and FY2013 'Approximately flat' read as 0% (Q2 2013 release, to the Q3 2013 release)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    lv = {"2012-07-18": [103.0, 105.0], "2013-07-18": [100.0, 100.0]}.get(g["published"])
    if lv:
        for k in ("level_center_m", "level_pm_m"):
            g.pop(k, None)
        g.update(level_m=lv, prior_sales_m=100.0, yoy_pct=[round(x - 100.0, 1) for x in lv])
V["the fiscal-year revenue guides in numbers as BASE (FY2012 3-5%, FY2013 flat)"] = (f, engine0, B)
# 9./10. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-55.0", "-2790.0", "35.0", "91.0", "-4610.0")), ("XBULL", ("20.0", "700.0", "-9.0", "-18.0", "860.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])',
                         'float(LATEST["inventory_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 11. a five-year P/E window
src = open(B.__file__, encoding="utf-8").read()
old = "window = [d for d in days if d > minus_years(as_of, 10) and"
assert src.count(old) == 1
m = types.ModuleType("build_intc_variant")
m.__file__ = B.__file__
exec(compile(src.replace(old, "window = [d for d in days if d > minus_years(as_of, 5) and"), B.__file__, "exec"), m.__dict__)
V["a five-year P/E window"] = (facts0, engine0, m)
for name, (f, e, mod) in V.items():
    r = classify_all(f, e, "v", mod)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
