#!/usr/bin/env python3
"""How far each WM 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/wm/sens_wm_1013.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_wm as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("WM"), load_series("^GSPC")
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_wm with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_wm_variant")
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
json.dump(base, open(os.path.join(OUT, "main_wm_1013.json"), "w"), indent=0)
V = {}
GAAP = {"2009": 2.01, "2010": 1.98, "2011": 2.04, "2012": 1.76}


def gaap(years):
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        v["eps_normalized"].update({k: x for k, x in years.items() if k in v["eps_normalized"]})
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in years:
            a["eps"] = a["eps_gaap"]
    return f


# 1. FY2009-FY2012 at GAAP instead of the company's 'as adjusted' figures (the guides stay as published)
V["FY2009-FY2012 at GAAP ($2.01, $1.98, $2.04, $1.76)"] = (gaap(GAAP), engine0, B)
# 2. FY2006-FY2012 all at GAAP (the 2008-2009 call too)
V["FY2006-FY2012 all at GAAP"] = (gaap({**GAAP, "2006": 2.10, "2007": 2.23, "2008": 2.19}), engine0, B)
# 3. FY2011 at GAAP only (the Oakleaf results line read as recurring)
V["FY2011 at GAAP $2.04 (the Oakleaf line read as recurring)"] = (gaap({"2011": 2.04}), engine0, B)
# 4. the Q3 2010 quarter guide read as a FY2010 range: nine months as adjusted ($0.41 + $0.54 + $0.55) + $0.54-0.56 = $2.04-2.06
f = copy.deepcopy(facts0)
q3 = next(p for p in f["prints"] if p["quarter"] == "Q3 2010")
f["eps_guides"].append({"fy": 2010, "published": q3["published"], "source": q3["source"], "doc": "Q3 2010 release",
                        "eps_guide": [2.04, 2.06], "quote": "derived (sensitivity only)"})
f["eps_guides"].sort(key=lambda g: (g["published"], g["fy"]))
V["the Q3 2010 quarter guide as a FY2010 range ($2.04-2.06)"] = (f, engine0, B)
# 5. the Q3 2012 adjusted range not used: $2.15-2.20 stands
f = copy.deepcopy(facts0)
f["eps_guides"] = [g for g in f["eps_guides"] if not (g["fy"] == 2012 and g["doc"] == "Q3 2012 release")]
V["the Q3 2012 range not used ($2.15-2.20 stands)"] = (f, engine0, B)
# 6. the yield on related business revenues (the releases' headline) from the Q4 2009 print
f = copy.deepcopy(facts0)
for p in f["prints"]:
    r = p["raw"]
    if "cd_yield_related_pct" in r:
        p["yield_pct"] = r["yield_pct"] = r["cd_yield_related_pct"]
        del r["cd_yield_m"]
V["the yield on related business revenues from Q4 2009"] = (f, engine0, B)
# 7. BASE on the latest quarter's yield plus volume instead of revenues
mod = variant_module('    fwd = [latest["sales_pct"]] * 2\n', '    fwd = [round(latest["yield_pct"] + latest["vol_pct"], 1)] * 2\n')
V["BASE on the latest quarter's yield plus volume instead of revenues"] = (facts0, engine0, mod)
# 8. no EPS guide: the last full year's EPS stands
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 9. FY2001 excluded too: history and window from 2002-01-01
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        v[k].pop("2001", None)
    v["pe_window_start"] = "2002-01-01"
V["FY2001 excluded: history and window from 2002-01-01"] = (f, engine0, B)
# 10. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 11./12. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("0.2", "-2.8", "-23.0", "-2710.0", "-2650.0")), ("XBULL", ("3.6", "3.0", "9.0", "540.0", "440.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["yield_pct"])', '_f(LATEST["vol_pct"])', '_f(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["opm_bp"])',
                         '_f(LATEST["ptm_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
