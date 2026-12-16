#!/usr/bin/env python3
"""How far each AEP 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/aep/sens_aep.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_aep as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AEP"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_aep with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_aep_variant")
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
json.dump(base, open(os.path.join(OUT, "main_aep.json"), "w"), indent=0)
V = {}
# 1. GAAP throughout: the history and the Q4 prints' years at GAAP EPS from continuing operations, and no guide (AEP gives no GAAP
#    equivalent), so the last full year's GAAP EPS stands
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = dict(v["eps_gaap"])
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["eps_normalized"] = p["fy_actual"]["eps_gaap"]
f["eps_guides"] = []
V["GAAP EPS from continuing operations throughout, no guide"] = (f, engine0, B)
# 2. no EPS guide used: the last full year's ongoing EPS on every date (the rollover rule)
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's ongoing EPS"] = (f, engine0, B)
# 3. FY2000 kept at GAAP ($0.55 from continuing operations, the FY2004 10-K): history and window from 2000-01-01
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k, x in (("eps_normalized", 0.55), ("eps_gaap", 0.55), ("revenue_usd_b", 10.854), ("diluted_shares_m", 322.0),
                 ("fiscal_year_ends", "2000-12-31")):
        v[k] = {"2000": x, **v[k]}
    v["pe_window_start"] = "2000-01-01"
V["FY2000 kept at GAAP: history and window from 2000-01-01"] = (f, engine0, B)
# 4. a ten-year window: FY1998-FY2000 kept at GAAP from continuing operations (each from the latest 10-K reporting it: $2.70 the FY2002
#    10-K, $2.69 the FY2003 10-K, $0.55 the FY2004 10-K)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, e_, r_, s_ in (("2000", 0.55, 10.854, 322.0), ("1999", 2.69, 9.695, 321.0), ("1998", 2.70, 14.080, 318.0)):
        v["eps_normalized"] = {y: e_, **v["eps_normalized"]}
        v["eps_gaap"] = {y: e_, **v["eps_gaap"]}
        v["revenue_usd_b"] = {y: r_, **v["revenue_usd_b"]}
        v["diluted_shares_m"] = {y: s_, **v["diluted_shares_m"]}
        v["fiscal_year_ends"] = {y: f"{y}-12-31", **v["fiscal_year_ends"]}
    v["pe_window_start"] = "1998-01-01"
V["FY1998-FY2000 kept at GAAP (a ten-year window)"] = (f, engine0, B)
# 5. the release's rounded revenue throughout (no 10-Q or 10-K statement used): revenue growth to $0.1 billion, the margin n/r
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p["stmt"]["published"] = "2099-01-01"
V["the release's rounded revenue throughout (no statement)"] = (f, engine0, B)
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-27.0", "-5.0", "-62.0", "-1260.0", "-19.0")), ("XBULL", ("4.0", "5.0", "61.0", "600.0", "17.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["util_pct"])', '_f(LATEST["kwh_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 8. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
