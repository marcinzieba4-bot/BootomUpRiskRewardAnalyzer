#!/usr/bin/env python3
"""How far each WMB 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/wmb/sens_wmb_1417.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_wmb as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("WMB"), load_series("^GSPC")
dates = weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209, len(dates)
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_wmb with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_wmb_variant")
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
json.dump(base, open(os.path.join(OUT, "main_wmb_1417.json"), "w"), indent=0)
V = {}
NEW = lambda x: x["published"] >= "2014-01-01"
# 1. no EPS guide used for 2014-2015: the last full year's EPS on every date (the rollover rule)
f = copy.deepcopy(facts0)
f["eps_guides"] = [g for g in f["eps_guides"] if not NEW(g)]
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 2. the Q2 2014 release's updated guidance table (no EPS row) read as a withdrawal: from its date no earlier range stands
mod = variant_module(
    '    egs = [g for g in facts["eps_guides"] if g["published"] <= as_of and g["fy"] == cur_fy and g["basis"] == h["basis"]]\n',
    '    egs = [g for g in facts["eps_guides"] if g["published"] <= as_of and g["fy"] == cur_fy and g["basis"] == h["basis"]'
    ' and not (as_of >= "2014-07-31" and g["published"] < "2014-07-31" and g["fy"] >= 2014)]\n')
V["the Q2 2014 guidance table read as a withdrawal of the EPS ranges"] = (facts0, engine0, mod)
# 3. GAAP EPS throughout the new vintages and full years (the company's adjusted figures unused); a GAAP loss excluded
f = copy.deepcopy(facts0)
for v in [v for v in f["history_vintages"] if NEW(v)]:
    v["eps_excluded"] = {y: "a GAAP loss (sensitivity)" for y, e in v["eps_gaap"].items() if e <= 0}
    v["eps_normalized"] = {y: e for y, e in v["eps_gaap"].items() if e > 0}
for p in [p for p in f["prints"] if NEW(p)]:
    a = p.get("fy_actual")
    if a and a["eps_gaap"] > 0:
        a["eps"] = a["eps_gaap"]
    elif a:
        a["eps"], a["excluded"] = None, "a GAAP loss (sensitivity)"
V["GAAP EPS throughout (GAAP losses excluded)"] = (f, engine0, B)
# 4. FY2014 kept at the Q4 2014 release's $0.80 (the Q1 2015 recast for the minimum volume commitments unused)
f = copy.deepcopy(facts0)
for v in [v for v in f["history_vintages"] if v["published"] >= "2015-05-07"]:
    v["eps_normalized"]["2014"] = 0.8
V["FY2014 at $0.80 (the Q1 2015 recast unused)"] = (f, engine0, B)
# 5. a five-year window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year window"] = (facts0, engine0, mod)
# 6./7. every data signal at its BEAR or XBULL value (the n/r segments included)
for lab, vals in (("BEAR", ("-81.0", "-134.0", "-72.0", "-4710.0", "-9060.0")), ("XBULL", ("179.0", "982.0", "385.0", "540.0", "2610.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["mid_pct"])', '_f(LATEST["ep_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["ptm_bp"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 8. the n/r segments (Midstream, E&P) at BEAR instead of BASE
e = engine0
i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
blk = e[i0:i1].replace('_f(LATEST["mid_pct"])', '(-999.0 if LATEST["mid_pct"] is None else LATEST["mid_pct"])').replace(
    '_f(LATEST["ep_pct"])', '(-999.0 if LATEST["ep_pct"] is None else LATEST["ep_pct"])')
V["the n/r segment signals at BEAR"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
