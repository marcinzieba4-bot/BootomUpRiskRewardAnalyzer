#!/usr/bin/env python3
"""How far each EIX 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/eix/sens_eix.py <scratch-out>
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
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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
json.dump(base, open(os.path.join(OUT, "main_eix.json"), "w"), indent=0)
V = {}
import re as _re
_num = lambda t: -float(t.strip("()").replace(",", "")) if t.startswith("(") else float(t.replace(",", ""))
# 1. GAAP basic EPS from continuing operations throughout (the company's core figures unused): the history at GAAP, the GAAP ranges
#    as the guides
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = dict(v["eps_gaap"])
f["eps_guides"] = [{k: g[k] for k in ("fy", "published", "source", "doc", "eps_guide", "quote")} for g in f["display_guides"]]
f["display_guides"] = []
V["GAAP basic EPS throughout (history and guides)"] = (f, engine0, B)
# 2. no EPS guide used: the last full year's core EPS on every date (the rollover rule)
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's core EPS"] = (f, engine0, B)
# 3. FY2001 kept at GAAP ($7.31 a basic share from continuing operations, the FY2005 10-K): history and window from 2001-01-01
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = {"2001": 7.31, **v["eps_normalized"]}
    v["eps_gaap"] = {"2001": 7.31, **v["eps_gaap"]}
    v["revenue_usd_b"] = {"2001": 10.345, **v["revenue_usd_b"]}
    v["diluted_shares_m"] = {"2001": 326.0, **v["diluted_shares_m"]}
    v["fiscal_year_ends"] = {"2001": "2001-12-31", **v["fiscal_year_ends"]}
    v["pe_window_start"] = "2001-01-01"
V["FY2001 kept at GAAP: history and window from 2001-01-01"] = (f, engine0, B)
# 4. a ten-year window: FY1998 and FY1999 kept at GAAP ($1.86, the FY2002 10-K; $1.96, the FY2003 10-K), FY2000 and FY2001 excluded
#    with their own days only (the NKE latest-year encoding applied to inner years)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = {"1998": 1.86, "1999": 1.96, **v["eps_normalized"]}
    v["eps_gaap"] = {"1998": 1.86, "1999": 1.96, **v["eps_gaap"]}
    v["revenue_usd_b"] = {"1998": 8.671, "1999": 8.932, **v["revenue_usd_b"]}
    v["diluted_shares_m"] = {"1998": 359.0, "1999": 348.0, **v["diluted_shares_m"]}
    v["fiscal_year_ends"] = {"1998": "1998-12-31", "1999": "1999-12-31", **v["fiscal_year_ends"]}
    v["eps_excluded"] = {"2000": "a loss", "2001": "the mirror test"}
    v["pe_window_start"] = "1998-01-01"
V["FY1998-FY1999 kept, FY2000-FY2001 out by their own days (a ten-year window)"] = (f, engine0, B)
# 5. the segment signals on GAAP earnings from continuing operations (the releases' GAAP tables) instead of core earnings
f = copy.deepcopy(facts0)
g = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)
for p in f["prints"]:
    for k in ("sce", "emg"):
        c = [x.strip() for x in p["rows"][f"{k}_gaap"].split("|")]
        a_, b_ = _num(c[2]), _num(c[1])
        p["raw"][f"{k}_m"], p["raw"][f"{k}_prior_m"] = b_, a_
        p[f"{k}_pct"] = g(a_, b_)
V["the segment signals on GAAP earnings from continuing operations"] = (f, engine0, B)
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1036.0", "-113.0", "-14.0", "-7320.0", "-69.0")), ("XBULL", ("216.0", "168.0", "17.0", "7110.0", "109.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["sce_pct"])', '_f(LATEST["emg_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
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
