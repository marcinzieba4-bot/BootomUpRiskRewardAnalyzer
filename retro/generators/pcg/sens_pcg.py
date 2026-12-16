#!/usr/bin/env python3
"""How far each PCG 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pcg/sens_pcg.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_pcg as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("PCG"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_pcg with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_pcg_variant")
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
json.dump(base, open(os.path.join(OUT, "main_pcg.json"), "w"), indent=0)
V = {}


def from_year(f, y0):
    """The history and the P/E window start with y0 (the years before it leave every vintage)."""
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "fiscal_year_ends", "eps_sources", "eps_basis",
                  "eps_rows", "revenue_sources", "shares_sources"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
        v["pe_window_start"] = f"{y0}-01-01"


# 1. GAAP diluted EPS from continuing operations throughout: FY2004 ($8.97, the settlement regulatory asset gain) then fails the mirror of
#    the AAPL FY2002 test and, not being the latest year, takes the years before it (history and window from 2005); the GAAP ranges where
#    the releases print one beside the EFO range (equal to it where the estimated items are nil)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = dict(v["eps_gaap"])
from_year(f, 2005)
dg = {(g["fy"], g["source"]): g for g in f["display_guides"]}
f["eps_guides"] = [dict(g, eps_guide=dg[(g["fy"], g["source"])]["eps_guide"]) if (g["fy"], g["source"]) in dg else g for g in f["eps_guides"]]
f["display_guides"] = []
V["GAAP diluted EPS throughout (FY2004 excluded by the mirror test: history from 2005; GAAP guides)"] = (f, engine0, B)
# 2. FY2004 excluded (its earnings from operations unused, GAAP failing the mirror test): history and window from 2005
f = copy.deepcopy(facts0)
from_year(f, 2005)
V["FY2004 excluded: history and window from 2005"] = (f, engine0, B)
# 3. the company's earnings from operations for 2002 and 2003 too ($2.22 and $1.48, which leave out headroom); 2001 GAAP
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"].update({"2002": 2.22, "2003": 1.48})
V["2002-2003 at the company's earnings from operations (headroom out)"] = (f, engine0, B)
# 4. the Chapter 11 years out: history and window from 2004
f = copy.deepcopy(facts0)
from_year(f, 2004)
V["2001-2003 out: history and window from 2004"] = (f, engine0, B)
# 5. no EPS guide used: the last full year's EPS on every date (the rollover rule)
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1123.0", "-17.0", "-16.0", "-14390.0", "-125.0")), ("XBULL", ("340.0", "12.0", "59.0", "7780.0", "60.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["util_pct"])', '_f(LATEST["elec_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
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
