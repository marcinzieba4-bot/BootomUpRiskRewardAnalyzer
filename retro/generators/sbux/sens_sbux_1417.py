#!/usr/bin/env python3
"""How far each SBUX 2014-2017 judgement call moves the classes: rebuild the 210 built dates of 2014-2017 with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/sbux/sens_sbux_1417.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_sbux as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("SBUX"), load_series("^GSPC")
dates = sorted(d for d in os.listdir(B.OUT) if "2014-01-01" <= d <= "2017-12-31")
assert len(dates) == 210
tax = T.load_taxonomy()
SRC = open(B.__file__, encoding="utf-8").read()


def variant_module(*pairs):
    """A copy of build_sbux with passages of its source replaced (the module on disk is untouched)."""
    src = SRC
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_sbux_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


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


def guide_at(f, pub, fy):
    return next(g for g in f["guides"] if g["published"] == pub and g["fy"] == fy)


def gaap_prints(f, quarters):
    for p in f["prints"]:
        if p["quarter"] in quarters:
            r = p["raw"]
            r["op_income_k"], r["op_income_prior_k"], r["eps"], r["eps_prior"] = (r["op_income_gaap_k"], r["op_income_gaap_prior_k"],
                                                                                 r["eps_gaap"], r["eps_gaap_prior"])
            om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
            p.update(op_margin=round(om + 0.0, 2), op_margin_prior=round(om0 + 0.0, 2), op_margin_bp=round((om - om0) * 100 + 0.0, 1),
                     eps_q=r["eps"], eps_q_prior=r["eps_prior"],
                     eps_pct=round((r["eps"] - r["eps_prior"]) / abs(r["eps_prior"]) * 100 + 0.0, 1))


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main_sbux_1417.json"), "w"), indent=0)
V = {}
# 1. the company's non-GAAP EPS from fiscal 2015 (history, Q4 years and the fiscal-year EPS guides), though it also removes the
#    recurring Japan amortization
NG_HIST = {"2015": 1.58, "2016": 1.91, "2017": 2.06}
NG_GUIDE = {("2014-10-31", 2015): [3.08, 3.13], ("2015-01-23", 2015): [3.09, 3.13], ("2015-03-20", 2015): [1.55, 1.57],
            ("2015-04-24", 2015): [1.55, 1.57], ("2015-07-24", 2015): [1.57, 1.58], ("2015-10-30", 2016): [1.87, 1.89],
            ("2016-01-22", 2016): [1.87, 1.89], ("2016-04-22", 2016): [1.88, 1.89], ("2016-07-22", 2016): [1.88, 1.89],
            ("2016-11-04", 2017): [2.12, 2.14], ("2017-01-27", 2017): [2.12, 2.14]}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, gv in NG_HIST.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = gv
for p in f["prints"]:
    if p.get("fy_actual") and str(p["fy_actual"]["fy"]) in NG_HIST:
        p["fy_actual"]["eps_normalized"] = NG_HIST[str(p["fy_actual"]["fy"])]
for (pub, fy), rng in NG_GUIDE.items():
    guide_at(f, pub, fy)["eps_guide"] = rng
V["non-GAAP EPS from FY2015 (FY15 $1.58, FY16 $1.91, FY17 $2.06; the non-GAAP guides)"] = (f, engine0, B)
# 2. fiscal 2014 at GAAP ($2.71 in the history and the Q4 year; the Q3 FY14 GAAP range; the Q4 FY14 print GAAP)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2014" in v["eps_normalized"]:
        v["eps_normalized"]["2014"] = 2.71       # on the basis of its release (before the split), as the main build
for p in f["prints"]:
    if p.get("fy_actual") and p["fy_actual"]["fy"] == 2014:
        p["fy_actual"]["eps_normalized"] = 2.71
guide_at(f, "2014-07-25", 2014)["eps_guide"] = [2.70, 2.72]
gaap_prints(f, ["Q4 FY14"])
V["FY2014 at GAAP ($2.71; the Q3 FY14 GAAP range; Q4 FY14 GAAP)"] = (f, engine0, B)
# 3. the fiscal 2016 '~10% on a 52-week basis' read with the 53rd week's ~2% (12%)
f = copy.deepcopy(facts0)
guide_at(f, "2016-07-22", 2016)["rev_guide_pct"] = [12.0, 12.0]
V["FY2016 revenue guide with the 53rd week (12%)"] = (f, engine0, B)
# 4. the Q2 FY17 release's 'will no longer contain forward looking targets' read as a withdrawal of the FY2017 fields
f = copy.deepcopy(facts0)
guide_at(f, "2017-04-28", 2017).update(withdrawn=["eps_guide", "rev_guide_pct"], withdrawn_quote="PLANTED-SENS")
V["the Q2 FY17 'no longer contain forward looking targets' as a withdrawal"] = (f, engine0, B)
# 5. the bounds as points: '10% or greater' (FY2014) and '10%+' (FY2016) as 10%
f = copy.deepcopy(facts0)
for pub, fy in (("2014-01-24", 2014), ("2014-04-25", 2014), ("2015-10-30", 2016), ("2016-01-22", 2016), ("2016-04-22", 2016)):
    guide_at(f, pub, fy).update(rev_guide_pct=[10.0, 10.0], rev_quote="SENS")
V["'10% or greater' and '10%+' as 10%"] = (f, engine0, B)
# 6. the fiscal 2015 GAAP margin 'flat to FY14' unused (no guided step)
f = copy.deepcopy(facts0)
for pub in ("2015-04-24", "2015-07-24"):
    g = guide_at(f, pub, 2015)
    for k in ("op_margin_step_bp", "margin_quote"):
        g.pop(k)
V["no guided step for FY2015 ('flat' unused)"] = (f, engine0, B)
# 7. the Q4 FY14 revenue range with the then pending Japan acquisition unused
f = copy.deepcopy(facts0)
guide_at(f, "2014-10-31", 2015).pop("rev_guide_pct")
V["the Q4 FY14 FY2015 revenue range (with the pending Japan deal) unused"] = (f, engine0, B)
# 8. no dividend
f = copy.deepcopy(facts0)
f["dividends"] = [d for d in f["dividends"] if d["published"] < "2010-01-01"]
V["no dividend"] = (f, engine0, B)
# 9. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    ("    window = [d for d in days if d > minus_years(as_of, 10)]\n",
     "    window = [d for d in days if d > minus_years(as_of, 5)]\n")))
# 10./11. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("17.0", "4.0", "13.0", "-46.0", "-250.0")), ("XBULL", ("34.0", "10.0", "40.0", "88.0", "110.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'None if LATEST["comps_pct"] is None else float(LATEST["comps_pct"])',
                         'float(LATEST["stores_pct"])', 'float(LATEST["eps_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
