#!/usr/bin/env python3
"""How far each SBUX 2010-2013 judgement call moves the classes: rebuild the 209 built dates of 2010-2013 with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/sbux/sens_sbux_1013.py <scratch-out>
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
dates = sorted(d for d in os.listdir(B.OUT) if "2010-01-01" <= d <= "2013-12-31")
assert len(dates) == 209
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
json.dump(base, open(os.path.join(OUT, "main_sbux_1013.json"), "w"), indent=0)
NEWQ = [p["quarter"] for p in facts0["prints"] if p["published"] >= "2010-01-01"]
V = {}
# 1. GAAP throughout: FY2008-FY2011 and FY2013 GAAP in the history, GAAP quarters, GAAP FY2010 guides
GAAP = {"2008": 0.43, "2009": 0.52, "2010": 1.24, "2011": 1.62, "2013": 0.01}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, gv in GAAP.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = gv
for p in f["prints"]:
    if p.get("fy_actual") and str(p["fy_actual"]["fy"]) in GAAP and p["fy_actual"]["fy"] != 2013:
        p["fy_actual"]["eps_normalized"] = GAAP[str(p["fy_actual"]["fy"])]
gaap_prints(f, [p["quarter"] for p in f["prints"]])
guide_at(f, "2010-01-21", 2010)["eps_guide"] = [1.02, 1.05]
guide_at(f, "2010-04-22", 2010)["eps_guide"] = [1.16, 1.19]
guide_at(f, "2010-07-22", 2010).pop("eps_guide")       # non-GAAP only
V["GAAP throughout (FY10 $1.24, FY11 $1.62, FY13 $0.01 from the 10-K; GAAP quarters and FY2010 guides)"] = (f, engine0, B)
# 2. only fiscal 2013 at GAAP ($0.01 in the FY2013 vintage)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2013" in v["eps_normalized"]:
        v["eps_normalized"]["2013"] = 0.01
V["FY2013 at GAAP $0.01 (the FY2013 10-K vintage)"] = (f, engine0, B)
# 3. FY2010-FY2011 at GAAP only (history and quarters)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y in ("2010", "2011"):
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = GAAP[y]
for p in f["prints"]:
    if p.get("fy_actual") and p["fy_actual"]["fy"] in (2010, 2011):
        p["fy_actual"]["eps_normalized"] = GAAP[str(p["fy_actual"]["fy"])]
gaap_prints(f, [q for q in NEWQ if q[-2:] in ("10", "11") or q == "Q4 FY12"])
V["FY2010-FY2011 at GAAP (history, quarters)"] = (f, engine0, B)
# 4. no guided margin step (the 2008-2009 reading kept)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    for k in ("op_margin_guide_pct", "op_margin_step_bp", "margin_quote"):
        g.pop(k, None)
V["no guided margin step (margin targets as words)"] = (f, engine0, B)
# 5. the Q4 FY11 year-ago quarter on the company's 52-week basis ($0.32, $346.9M on $2,630.6M)
f = copy.deepcopy(facts0)
p = next(p for p in f["prints"] if p["quarter"] == "Q4 FY11")
r = p["raw"]
r["op_income_prior_k"], r["eps_prior"], r["sales_prior_k"] = 346900.0, 0.32, 2630600.0
om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
p.update(sales_pct=round((r["sales_k"] / r["sales_prior_k"] - 1) * 100 + 0.0, 1), op_margin_prior=round(om0 + 0.0, 2),
         op_margin_bp=round((om - om0) * 100 + 0.0, 1), eps_q_prior=0.32, eps_pct=round((r["eps"] - 0.32) / 0.32 * 100 + 0.0, 1))
V["Q4 FY11 against the company's 52-week year-ago quarter"] = (f, engine0, B)
# 6. revenue words read as numbers: 'low teens' 13%, '10% or greater' 10%; the FY2011 '~10%' point unused
f = copy.deepcopy(facts0)
guide_at(f, "2012-04-27", 2012).update(rev_guide_pct=[13.0, 13.0], rev_quote="revenue growth in the low teens")
guide_at(f, "2013-10-31", 2014).update(rev_guide_pct=[10.0, 10.0], rev_quote="Revenue growth of 10% or greater")
V["'low teens' as 13% and '10% or greater' as 10%"] = (f, engine0, B)
f = copy.deepcopy(facts0)
guide_at(f, "2011-07-29", 2011).pop("rev_guide_pct")
V["the FY2011 '~10% on a 52-week basis' unused"] = (f, engine0, B)
# 7. no dividend
f = copy.deepcopy(facts0)
f["dividends"] = []
V["no dividend"] = (f, engine0, B)
# 8. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    ("    window = [d for d in days if d > minus_years(as_of, 10)]\n",
     "    window = [d for d in days if d > minus_years(as_of, 5)]\n")))
# 9./10. every data signal at its BEAR or XBULL value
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
