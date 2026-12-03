#!/usr/bin/env python3
"""How far each SBUX 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/sbux/sens_sbux.py <scratch-out>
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
dates = weekly_dates("2008-01-01", "2008-12-31", sorted(raw), facts0["prints"]) + \
    weekly_dates("2009-01-05", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main_sbux.json"), "w"), indent=0)
V = {}
# 1. GAAP throughout: FY2008 $0.43 and FY2009 $0.52 in the history, the quarters' GAAP EPS and margins, the GAAP guides
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, g in (("2008", 0.43), ("2009", 0.52)):
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = g
for p in f["prints"]:
    r = p["raw"]
    r["op_income_k"], r["op_income_prior_k"], r["eps"], r["eps_prior"] = (r["op_income_gaap_k"], r["op_income_gaap_prior_k"], r["eps_gaap"],
                                                                         r["eps_gaap_prior"])
    om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
    p.update(op_margin=round(om + 0.0, 2), op_margin_prior=round(om0 + 0.0, 2), op_margin_bp=round((om - om0) * 100 + 0.0, 1),
             eps_q=r["eps"], eps_q_prior=r["eps_prior"], eps_pct=round((r["eps"] - r["eps_prior"]) / abs(r["eps_prior"]) * 100 + 0.0, 1))
    if p.get("fy_actual") and p["fy_actual"]["fy"] in (2008, 2009):
        p["fy_actual"]["eps_normalized"] = {2008: 0.43, 2009: 0.52}[p["fy_actual"]["fy"]]
guide_at(f, "2008-07-31", 2009).pop("eps_guide")                       # non-GAAP only: no GAAP figure
guide_at(f, "2008-11-11", 2009)["eps_guide"] = [0.59, 0.78]             # the scenarios' GAAP EPS
guide_at(f, "2009-07-22", 2009)["eps_guide"] = [0.44, 0.45]
g = guide_at(f, "2009-11-06", 2010)                                     # non-GAAP growth: no GAAP figure
for k in ("eps_guide", "eps_growth", "eps_growth_base"):
    g.pop(k)
V["GAAP throughout (FY08 $0.43, FY09 $0.52, GAAP quarters and guides)"] = (f, engine0, B)
# 2. the Q1 FY08 'low double digit EPS expansion' read as withdrawing the $1.02-1.05 range
f = copy.deepcopy(facts0)
guide_at(f, "2008-01-31", 2008)["withdrawn"] = ["eps_guide"]
guide_at(f, "2008-01-31", 2008)["withdrawn_quote"] = "low double digit EPS expansion"
V["Q1 FY08 words read as a withdrawal (FY07's $0.87 from 2008-01-31)"] = (f, engine0, B)
# 3. the Q4 FY08 conditional scenarios read as no guide (the Q3 FY08 $0.90-1.00 stands), or as their numeric points only ($0.80-0.90)
f = copy.deepcopy(facts0)
guide_at(f, "2008-11-11", 2009).pop("eps_guide")
V["Q4 FY08 scenarios no field ($0.90-1.00 stands)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
guide_at(f, "2008-11-11", 2009)["eps_guide"] = [0.80, 0.90]
V["Q4 FY08 scenarios' numeric points only ($0.80-0.90)"] = (f, engine0, B)
# 4. the preliminary 8-K's Q2 FY08 estimate unused; the FY2008 10-K's 'relatively flat' revenues unused
f = copy.deepcopy(facts0)
guide_at(f, "2008-04-25", 2008).pop("q_rev_growth")
V["the 8-K of 2008-04-24's Q2 estimate unused"] = (f, engine0, B)
f = copy.deepcopy(facts0)
guide_at(f, "2008-11-25", 2009).pop("rev_guide_pct")
V["the FY2008 10-K's 'relatively flat' revenues unused"] = (f, engine0, B)
# 5. comparable store sales n/r read as BEAR (the Q2-Q4 FY08 words)
e = engine0.replace('None if LATEST["comps_pct"] is None else float(LATEST["comps_pct"])',
                    '4.0 if LATEST["comps_pct"] is None else float(LATEST["comps_pct"])')
assert e != engine0
V["comparable store sales n/r at BEAR"] = (facts0, e, B)
# 6. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    ("    window = [d for d in days if d > minus_years(as_of, 10)]\n",
     "    window = [d for d in days if d > minus_years(as_of, 5)]\n")))
# 7./8. every data signal at its BEAR or XBULL value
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
