#!/usr/bin/env python3
"""How far each PG 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pg/sens_pg_1821.py <scratch-out> [name filter ...]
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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
json.dump(base, open(os.path.join(OUT, "main_pg_1821.json"), "w"), indent=0)
V = {}
NEW = lambda x: x["published"] >= "2018-01-01"
# 1. FY2019 at GAAP ($1.43, the Shave Care impairment in) wherever the history holds it (the core $4.52 unused for that year)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2019" in v["eps_normalized"]:
        v["eps_normalized"]["2019"] = v["eps_gaap"]["2019"]
for p in f["prints"]:
    if p.get("fy_actual", {}).get("fy") == 2019:
        p["fy_actual"]["eps"] = p["fy_actual"]["eps_gaap"]
V["FY2019 at GAAP $1.43 (core unused for that year)"] = (f, engine0, B)
# 2. core EPS unused throughout: every year at diluted EPS from continuing operations (no restatements, Q4 years at GAAP)
f = copy.deepcopy(facts0)
f["restatements"] = []
for v in f["history_vintages"]:
    v["eps_normalized"] = dict(v["eps_gaap"])
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["eps"] = p["fy_actual"]["eps_gaap"]
V["core EPS unused (continuing operations throughout)"] = (f, engine0, B)
# 3. every EPS range on its diluted (all-in GAAP) figure
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g) and g["kind"] == "eps" and "gaap_guide" in g:
        g["eps_guide"], g["basis"] = g["gaap_guide"], "GAAP"
        g["eps_growth"], g["growth_base"] = g["gaap_growth"], g["gaap_base"]
        for k in ("gaap_guide", "gaap_quote", "gaap_growth", "gaap_base"):
            g.pop(k, None)
V["every EPS range on its diluted figure"] = (f, engine0, B)
# 4. no EPS guide (2018-2021): the last full year's EPS on every date
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (NEW(g) and g["kind"] == "eps")]
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 5. no fiscal-year organic range: BASE on the latest quarter's organic growth
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (NEW(g) and g["kind"] == "fy_org")]
V["no organic sales guide: BASE on the latest quarter"] = (f, engine0, B)
# 6. the recast 8-K of 2018-10-22 not a vintage
f = copy.deepcopy(facts0)
f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != "2018-10-23"]
V["the recast 8-K of 2018-10-22 not a vintage"] = (f, engine0, B)
# 7. the Shave Care impairment quarter's operating margins at the releases' core figures (Q4 FY19 against Q4 FY18, Q4 FY20 against Q4 FY19)
f = copy.deepcopy(facts0)
mg_ = lambda x, s: round(x / s * 100 + 0.0, 2)
for p in f["prints"]:
    if p["quarter"] in ("Q4 FY19", "Q4 FY20"):
        r = p["raw"]
        r["oi_m"], r["oi_prior_m"] = {"Q4 FY19": (3350, 3017), "Q4 FY20": (3718, 3350)}[p["quarter"]]
        p["opm"] = mg_(r["oi_m"], r["sales_m"])
        p["opm_bp"] = round((mg_(r["oi_m"], r["sales_m"]) - mg_(r["oi_prior_m"], r["sales_prior_m"])) * 100, 1)
V["the Q4 FY19 and Q4 FY20 operating margins at core"] = (f, engine0, B)
# 8. the years with no core figure on the vintage's basis (FY2010-FY2012 at GAAP since the FY2015 10-K, FY2012 with its impairments) at the
#    FY2014 10-K's core figures (the 2014-2017 batch's seam call; here FY2012 sets BEAR to 2021-08-06)
f = copy.deepcopy(facts0)
v14 = [v for v in f["history_vintages"] if v["published"] == "2014-08-11"][0]
for v in f["history_vintages"]:
    if v["published"] > "2014-08-11":
        for y in ("2010", "2011", "2012"):
            if y in v["eps_normalized"] and v["eps_normalized"][y] == v["eps_gaap"][y]:
                v["eps_normalized"][y] = v14["eps_normalized"][y]
V["FY2010-FY2012 at the FY2014 10-K's core figures"] = (f, engine0, B)
# 9. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 10./11. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("3.0", "3.0", "-10.0", "-600.0", "-760.0")), ("XBULL", ("8.0", "10.0", "20.0", "410.0", "420.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["org_pct"])', '_f(LATEST["vol_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["gm_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["opm_bp"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
ONLY = sys.argv[2:]          # optional: run only the variants whose names contain one of these strings
for name, (f, e, m) in V.items():
    if ONLY and not any(x in name for x in ONLY):
        continue
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
