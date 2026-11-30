#!/usr/bin/env python3
"""How far each WM 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/wm/sens_wm.py <scratch-out>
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
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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
json.dump(base, open(os.path.join(OUT, "main_wm.json"), "w"), indent=0)
V = {}
# 1. FY2006-FY2008 at GAAP ($2.10, $2.23, $2.19) instead of the company's 'as adjusted' figures ($1.81, $2.07, $2.22); the EPS guides
#    stay as published (they are the company's projections of adjusted EPS)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"].update({k: x for k, x in {"2006": 2.10, "2007": 2.23, "2008": 2.19}.items() if k in v["eps_normalized"]})
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["eps"] = p["fy_actual"]["eps_gaap"]
V["FY2006-FY2008 at GAAP ($2.10, $2.23, $2.19)"] = (f, engine0, B)
# 2. BASE on the latest quarter's internal revenue growth on base business (yield plus volume) instead of revenues as reported
mod = variant_module('    fwd = [latest["sales_pct"]] * 2\n', '    fwd = [round(latest["yield_pct"] + latest["vol_pct"], 1)] * 2\n')
V["BASE on the latest quarter's yield plus volume instead of revenues"] = (facts0, engine0, mod)
# 3. no guided margin step: the FY2008 'approximately 18%' read as words
f = copy.deepcopy(facts0)
f["guides"] = []
V["no guided margin step (FY2008's 'approximately 18%' as words)"] = (f, engine0, B)
# 4. the FY2007 guide of the Q3 2007 release not derived: $2.07-2.11 stands
f = copy.deepcopy(facts0)
f["eps_guides"] = [g for g in f["eps_guides"] if not (g["fy"] == 2007 and g["doc"] == "Q3 2007 release")]
V["the Q3 2007 range not derived ($2.07-2.11 stands)"] = (f, engine0, B)
# 5. no EPS guide: the last full year's EPS stands (the rollover rule without the guide midpoints)
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 6. FY2001 excluded too (its $0.80 with goodwill amortization and the $380M of charges): history and window from 2002-01-01
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        v[k].pop("2001")
    v["pe_window_start"] = "2002-01-01"
V["FY2001 excluded: history and window from 2002-01-01"] = (f, engine0, B)
# 7. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 8. the 2009 yields on related business revenues (the headline 3.1%, 3.0%, 2.9%) instead of total company revenues
f = copy.deepcopy(facts0)
for p in f["prints"]:
    h_ = {"Q1 2009": 3.1, "Q2 2009": 3.0, "Q3 2009": 2.9}.get(p["quarter"])
    if h_:
        p["yield_pct"] = p["raw"]["yield_pct"] = h_
V["the 2009 yields on related business revenues"] = (f, engine0, B)
# 9./10. every data signal at its BEAR or XBULL value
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
