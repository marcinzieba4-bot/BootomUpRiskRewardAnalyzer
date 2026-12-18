#!/usr/bin/env python3
"""How far each EIX 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/eix/sens_eix_1417.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_eix as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("EIX"), load_series("^GSPC")
dates = weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_eix with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_eix_variant")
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
json.dump(base, open(os.path.join(OUT, "main_eix_1417.json"), "w"), indent=0)
V = {}
_num = lambda t: -float(t.strip("$ ()").replace(",", "")) if "(" in t else float(t.strip("$ ").replace(",", ""))
new = lambda x: x["published"] >= "2014-01-01"
# 1. GAAP basic EPS from continuing operations throughout (history and guides; the core figures unused): a loss year (FY2011's $(0.10)
#    in the FY2011 vintage) is excluded with its own days, the method r2 loss rule
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = {y: e for y, e in v["eps_gaap"].items() if e > 0}
    lo = {y: "a loss" for y, e in v["eps_gaap"].items() if e <= 0}
    if lo:
        v["eps_excluded"] = lo
f["eps_guides"] = [{k: g[k] for k in ("fy", "published", "source", "doc", "eps_guide", "quote")} for g in f["display_guides"]]
f["display_guides"] = []
V["GAAP basic EPS from continuing operations throughout (history and guides)"] = (f, engine0, B)
# 2. no EPS guide used: the last full year's core EPS on every date (the rollover rule)
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's core EPS"] = (f, engine0, B)
# 3. the EME seam closed the other way: in every vintage from FY2012 on, FY2008-FY2010 at the FY2012 10-K's GAAP basic EPS from
#    continuing operations without EME (carried), as no filing prints those years' core EPS without it
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["fy_label"] >= "FY12":
        v["eps_normalized"].update({y: v["eps_gaap"][y] for y in ("2008", "2009", "2010") if y in v["eps_normalized"]})
V["FY2008-FY2010 without EME (the FY2012 10-K's continuing GAAP EPS) in the FY2012-FY2016 vintages"] = (f, engine0, B)
# 4. the Q2 2014 words ('above the high end of the guidance range') read as the range's high end, $3.80, until the Q3 2014 raise
f = copy.deepcopy(facts0)
g = next(g for g in f["eps_guides"] if g["doc"] == "Q2 2014 release")
g["eps_guide"] = [3.80, 3.80]
V["the Q2 2014 words read as the high end ($3.80)"] = (f, engine0, B)
# 4b. the 8-K of 2015-11-09 unused (its core range equals the Q3 2015 release's; only the shown basic range moves)
f = copy.deepcopy(facts0)
f["eps_guides"] = [g for g in f["eps_guides"] if g["doc"] != "8-K of 2015-11-09"]
f["display_guides"] = [g for g in f["display_guides"] if g["doc"] != "8-K of 2015-11-09"]
V["the 8-K of 2015-11-09 unused"] = (f, engine0, B)
# 5. the segment signals on GAAP earnings from continuing operations (the releases' GAAP tables) instead of core earnings
f = copy.deepcopy(facts0)
g = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)
for p in f["prints"]:
    for k in ("sce", "emg"):
        if p["rows"].get(f"{k}_gaap") is None:
            continue
        c = [x.strip() for x in p["rows"][f"{k}_gaap"].split("|")]
        a_, b_ = _num(c[2]), _num(c[1])
        p["raw"][f"{k}_m"], p["raw"][f"{k}_prior_m"] = b_, a_
        p[f"{k}_pct"] = g(a_, b_)
V["the segment signals on GAAP earnings from continuing operations"] = (f, engine0, B)
# 6. EMG at its BEAR value on the prints that no longer report it (the deconsolidated arm read as lost, not as BASE)
e = engine0
assert e.count('_f(LATEST["emg_pct"])') == 1
e = e.replace('_f(LATEST["emg_pct"])', '(_f(LATEST["emg_pct"]) if LATEST["emg_pct"] is not None else -113.0)')
V["EMG at its BEAR value where n/r (from the Q4 2012 print)"] = (facts0, e, B)
# 7./8. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1036.0", "-113.0", "-14.0", "-7320.0", "-69.0")), ("XBULL", ("216.0", "168.0", "17.0", "7110.0", "109.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["sce_pct"])', '_f(LATEST["emg_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 9. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
