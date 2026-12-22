#!/usr/bin/env python3
"""How far each JNJ 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/jnj/sens_jnj_1821.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_jnj as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("JNJ"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_jnj with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_jnj_variant")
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
json.dump(base, open(os.path.join(OUT, "main_jnj_1821.json"), "w"), indent=0)
V = {}
GUARD = '    assert ge is None and gx is None, (as_of, "a GAAP EPS guide or a withdrawn range needs its JNJ reading first")\n'
# 1. FY2017 kept at its GAAP $0.47 (not excluded as distorted by the TCJA's provisional tax charge)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2017" in v.get("eps_excluded", {}):
        v["eps_normalized"] = dict(sorted({**v["eps_normalized"], "2017": v["eps_gaap"]["2017"]}.items()))
        v["eps_excluded"] = {}
for p in f["prints"]:
    if p.get("fy_actual") and p["fy_actual"]["fy"] == 2017 and p["fy_actual"]["eps_normalized"] is None:
        p["fy_actual"]["eps_normalized"] = 0.47
V["FY2017 kept at GAAP $0.47"] = (f, engine0, B)
# 2. the company's adjusted EPS guide as current-year EPS (history unchanged: GAAP, FY2017 excluded)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g["eps_guide"] = list(g["eps_adj"])
V["adjusted EPS guides as current-year EPS"] = (f, engine0, variant_module(GUARD, ""))
# 3. the same, with every year the releases print adjusted at that figure (each from the Q4 release that first prints it; FY2017
#    at the adjusted $7.30, so no year is excluded)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g["eps_guide"] = list(g["eps_adj"])
ADJ = {"2006": (3.76, "2008-01-22"), "2007": (4.15, "2008-01-22"), "2008": (4.55, "2009-01-20"), "2009": (4.63, "2010-01-26"),
       "2010": (4.76, "2011-01-25"), "2011": (5.00, "2012-01-24"), "2012": (5.10, "2013-01-22"), "2013": (5.52, "2014-01-21"),
       "2014": (5.97, "2015-01-20"), "2015": (6.20, "2016-01-26"), "2016": (6.73, "2017-01-24"), "2017": (7.30, "2018-01-23"),
       "2018": (8.18, "2019-01-22"), "2019": (8.68, "2020-01-22"), "2020": (8.03, "2021-01-26")}
for v in f["history_vintages"]:
    for y, (e, pub) in ADJ.items():
        if (y in v["eps_normalized"] or y in v.get("eps_excluded", {})) and pub <= v["published"]:
            v["eps_normalized"][y] = e
    v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
    v["eps_excluded"] = {}
for p in f["prints"]:
    a_ = p.get("fy_actual")
    if a_ and str(a_["fy"]) in ADJ:
        a_["eps_normalized"] = ADJ[str(a_["fy"])][0]
V["adjusted EPS throughout (guides and FY2006-FY2020)"] = (f, engine0, variant_module(GUARD, ""))
# 3a. BASE on the quarter's reported sales growth instead of the operational growth (where no sales guide is read)
V["BASE on reported sales growth"] = (facts0, engine0, variant_module(
    '        g_now, g_kind, g_short = latest["lc_pct"], "operational growth", f"{q2} operational growth"\n',
    '        g_now, g_kind, g_short = latest["sales_pct"], "operational growth", f"{q2} operational growth"\n'))
# 3b. the sales guides read as dollar growth on the last full year throughout (the stated operational growth unused)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("rev_lc_pct", None)
V["sales guides as dollar growth throughout"] = (f, engine0, B)
# 3c. no sales guide read (the latest quarter's operational growth throughout)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    for k in ("rev_guide_usd_b", "rev_lc_pct", "rev_label", "rev_quote"):
        g.pop(k, None)
V["no sales guide (the latest quarter's operational growth)"] = (f, engine0, B)
# 3d. the Q2 and Q3 2021 guides' base business column (without the COVID-19 vaccine) instead of the column including it
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g.get("rev_base_business"):
        g["rev_lc_pct"] = g["rev_base_business"]["ops_pct"]
        g["rev_guide_usd_b"] = g["rev_base_business"]["rep_usd_b"]
V["Q2-Q3 2021 base business column"] = (f, engine0, B)
# 3e. the Q3 2019 restatement (the 8-K of 2019-10-23) not read
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p.pop("restated", None)
V["the Q3 2019 restatement not read"] = (f, engine0, B)
# 4. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    '    window = [d for d in days if d > minus_years(as_of, 10)',
    '    window = [d for d in days if d > minus_years(as_of, 5)'))
# 5./6. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-6.0", "-7.0", "2.0", "-170.0", "-350.0")), ("XBULL", ("20.0", "20.0", "15.0", "110.0", "310.0"))):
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
