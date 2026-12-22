#!/usr/bin/env python3
"""How far each MRK 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mrk/sens_mrk_1013.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_mrk as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("MRK"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_mrk with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_mrk_variant")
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


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_mrk_1013.json"), "w"), indent=0)
V = {}
NEW = lambda x: x["published"] >= "2010-01-01"
VN = {v["fy_label"]: v for v in facts0["history_vintages"]}


def keep_2009(f, eps09=5.65):
    """2009 kept in the history (no exclusion): the FY2009-FY2010 vintages and the Q4 2009 print keep it"""
    for v in f["history_vintages"]:
        if v["fy_label"] in ("FY09", "FY10"):
            v["eps_normalized"]["2009"] = eps09
            v["eps_excluded"].pop("2009")
            if not v["eps_excluded"]:
                v.pop("eps_excluded")
    for p in f["prints"]:
        a = p.get("fy_actual", {})
        if a.get("fy") == 2009:
            a.pop("excluded")
            a["eps_normalized"] = eps09
    return f


def keep_2010(f, eps10=0.28):
    """2010 kept in the history: from the FY2011 vintage the history starts with 2010 (2009 still distorted before it)"""
    for v in f["history_vintages"]:
        if v["fy_label"] == "FY10":
            v["eps_normalized"]["2010"] = eps10
            v["eps_excluded"].pop("2010")
        if v["fy_label"] in ("FY11", "FY12"):
            v["eps_normalized"]["2010"] = eps10
            v["eps_first_excluded"].pop("2010")
            v["revenue_usd_b"]["2010"] = 45.987
            v["diluted_shares_m"]["2010"] = 3120.0
            v["pe_window_start"] = "2010-01-01"
    for p in f["prints"]:
        a = p.get("fy_actual", {})
        if a.get("fy") == 2010:
            a.pop("excluded")
            a["eps_normalized"] = eps10
    return f


# (1) the purchase accounting read as a listed one-off (the company's own non-GAAP difference): 2009 kept (its net $2.40 of
# benefits under the $3.25 without them), 2010 still excluded, and every GAAP range tested against its non-GAAP range (the 2008 rule)
f = keep_2009(copy.deepcopy(facts0))
for g in f["guides"]:
    if NEW(g) and g.get("eps_adj") and sum(g["eps_guide"]) / 2 < sum(g["eps_adj"]) / 4:
        g["distorted"] = "(sensitivity) under half the non-GAAP midpoint"
V["the purchase accounting read as a one-off (2009 kept; guides tested against the non-GAAP range)"] = (f, engine0, B)
V["2009 kept at GAAP $5.65 (the mirror test not applied)"] = (keep_2009(copy.deepcopy(facts0)), engine0, B)
V["2010 kept at GAAP $0.28"] = (keep_2010(copy.deepcopy(facts0)), engine0, B)
V["2009 and 2010 kept at GAAP"] = (keep_2010(keep_2009(copy.deepcopy(facts0))), engine0, B)
# (2) the non-GAAP basis throughout: 2009 $3.25, 2010 $3.42, 2011 $3.77, 2012 $3.82 (the Q4 releases) and every 2010-2013 non-GAAP
# range, the 2008-2009 years at their non-GAAP figures (2005 $2.53, 2006 $2.52, 2007 $3.20, 2008 $3.42), no year excluded
f = keep_2010(keep_2009(copy.deepcopy(facts0), 3.25), 3.42)
NG = {"2005": 2.53, "2006": 2.52, "2007": 3.20, "2008": 3.42, "2009": 3.25, "2010": 3.42, "2011": 3.77, "2012": 3.82}
for v in f["history_vintages"]:
    if NEW(v):
        for y in list(v["eps_normalized"]):
            v["eps_normalized"][y] = NG.get(y, v["eps_normalized"][y])
        v["pe_window_start"] = "2008-01-01"
        v["eps_normalized"] = {**{y: NG[y] for y in ("2008", "2009", "2010") if y in v["eps_gaap"]}, **v["eps_normalized"]}
        v["revenue_usd_b"] = {**{y: x for y, x in VN["FY12"]["revenue_usd_b"].items()}, **{"2008": 23.8503, "2009": 27.4283, "2010": 45.987},
                              **v["revenue_usd_b"]}
        v["revenue_usd_b"] = {y: x for y, x in v["revenue_usd_b"].items() if y in v["eps_normalized"]}
        v["diluted_shares_m"] = {**{"2008": 2142.5, "2009": 2273.2, "2010": 3120.0}, **v["diluted_shares_m"]}
        v["diluted_shares_m"] = {y: x for y, x in v["diluted_shares_m"].items() if y in v["eps_normalized"]}
        v.pop("eps_first_excluded", None)
        v["eps_first_excluded"] = {"2007": VN["FY09"]["eps_first_excluded"]["2007"]}
for p in f["prints"]:
    a = p.get("fy_actual", {})
    if NEW(p) and a:
        a["eps_normalized"] = NG.get(str(a["fy"]), a["eps_normalized"])
        a.pop("restates", None)
        for r in p.get("restated", []):
            r["fy_actual"]["eps_normalized"] = 3.82
for g in f["guides"]:
    if NEW(g) and g.get("eps_adj"):
        g["eps_guide"] = list(g["eps_adj"])
V["the non-GAAP basis throughout (history and guides)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g) and g.get("eps_adj"):
        g["eps_guide"] = list(g["eps_adj"])
V["the non-GAAP guides as current-year EPS (history unchanged)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g):
        for k in ("rev_guide_usd_b", "rev_growth_lc", "rev_growth_nominal", "rev_fx_points", "rev_note", "rev_quote", "rev_words"):
            g.pop(k, None)
V["no revenue outlook read (BASE the latest quarter throughout)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g) and g.get("rev_growth_lc") and "rev_growth_nominal" not in g:
        for k in ("rev_growth_lc", "rev_note", "rev_quote"):
            g.pop(k)
V["'at or near' and 'near' read as words (no field)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g) and g.get("rev_growth_nominal"):
        g["rev_growth_lc"] = list(g["rev_growth_nominal"])
V["the 2013 updates read at their reported decline (no exchange conversion)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["doc"] == "Q3 2010 release":
        g["distorted"] = "(sensitivity) the range's low end fails the test"
V["the Q3 2010 GAAP range read as failing the test (its low end)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p.pop("restated", None)
V["the 8-K of 2013-02-19 (the 2012 revision) unread"] = (f, engine0, B)
mod = variant_module('    g_now = latest["lc_pct"]\n', '    g_now = latest["sales_pct"]\n')
V["BASE on reported sales growth"] = (facts0, engine0, mod)
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10)', '    window = [d for d in days if d > minus_years(as_of, 5)')
V["a five-year P/E window"] = (facts0, engine0, mod)
for lab, vals in (("BEAR", ("-12.0", "-12.0", "-14.0", "-510.0", "-1000.0")), ("XBULL", ("8.0", "11.0", "16.0", "190.0", "760.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["us_pct"])', '_f(LATEST["intl_pct"])', 'float(LATEST["sales_pct"])',
                         'float(LATEST["gross_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
