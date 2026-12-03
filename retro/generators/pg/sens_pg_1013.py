#!/usr/bin/env python3
"""How far each PG 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pg/sens_pg_1013.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_pg as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("PG"), load_series("^GSPC")
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_pg with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_pg_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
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


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_pg_1013.json"), "w"), indent=0)
V = {}
NEW = lambda x: x["published"] >= "2010-01-01"
# 1. the 8-K of 2012-02-15's FY2012 range excluding the Snacks gain unused (the Q2 FY12 core range stands for its week)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g.get("basis") != "ex_gain"]
V["the 8-K of 2012-02-15's ex-gain range unused"] = (f, engine0, B)
# 2. every EPS range read on its diluted (GAAP or continuing) figure where a filing gives both
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["kind"] == "eps" and "gaap_guide" in g:
        g["eps_guide"], g["basis"] = g["gaap_guide"], "GAAP"
        for k in ("gaap_guide", "gaap_quote", "eps_growth", "growth_base", "gaap_growth", "gaap_base", "growth_note"):
            g.pop(k, None)
V["every EPS range on its diluted figure"] = (f, engine0, B)
# 3. no EPS guide: the last full year's EPS on every date
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["kind"] != "eps"]
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 4. core EPS unused: every year at diluted EPS from continuing operations (no restatements, Q4 years at GAAP)
f = copy.deepcopy(facts0)
f["restatements"] = []
for v in f["history_vintages"]:
    v["eps_normalized"] = dict(v["eps_gaap"])
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["eps"] = p["fy_actual"]["eps_gaap"]
V["core EPS unused (continuing operations throughout)"] = (f, engine0, B)
# 5. the FY2014 core EPS growth range unused (FY13's $4.05 stands, the rollover rule)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if "eps_growth" not in g]
V["the FY2014 growth range unused"] = (f, engine0, B)
# 6. BASE on the fiscal-year organic range only (no next-quarter range)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["kind"] != "q_org"]
V["BASE on the fiscal-year organic range"] = (f, engine0, B)
# 7. the operating margin signal at the releases' core operating margin change where a release reconciles the quarter and its year-ago
#    quarter (Q2 FY12 -160bp, Q2 FY13 +110bp, Q3 FY13 +10bp, Q4 FY13 -130bp, Q1 FY14 -70bp: the 'Basis point change' rows)
f = copy.deepcopy(facts0)
CORE_BP = {"Q2 FY12": -160.0, "Q2 FY13": 110.0, "Q3 FY13": 10.0, "Q4 FY13": -130.0, "Q1 FY14": -70.0}
for p in f["prints"]:
    if p["quarter"] in CORE_BP:
        p["opm_bp"] = CORE_BP[p["quarter"]]
mod_core = variant_module('            "opm": mg(r["oi_m"], r["sales_m"]), "opm_bp": round((mg(r["oi_m"], r["sales_m"]) - mg(r["oi_prior_m"], r["sales_prior_m"])) * 100, 1),\n',
                          '            "opm": mg(r["oi_m"], r["sales_m"]), "opm_bp": p["opm_bp"],\n')
V["the core operating margin change where reconciled"] = (f, engine0, mod_core)
# 8. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 9./10. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("3.0", "3.0", "-10.0", "-600.0", "-760.0")), ("XBULL", ("8.0", "10.0", "20.0", "410.0", "420.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["org_pct"])', '_f(LATEST["vol_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["gm_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["opm_bp"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
