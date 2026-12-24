#!/usr/bin/env python3
"""How far each PCG 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pcg/sens_pcg_1417.py <scratch-out>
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
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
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
json.dump(base, open(os.path.join(OUT, "main_pcg_1417.json"), "w"), indent=0)
V = {}


def from_year(f, y0):
    """The history and the P/E window start with y0 (the years before it leave every vintage)."""
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "fiscal_year_ends", "eps_sources", "eps_basis",
                  "eps_rows", "revenue_sources", "shares_sources"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
        v["pe_window_start"] = f"{y0}-01-01"


def gaap_guides(f, y0):
    """Every EPS guide for a year from y0 replaced by the GAAP range the same release prints beside it."""
    dg = {(g["fy"], g["source"]): g for g in f["display_guides"]}
    f["eps_guides"] = [dict(g, eps_guide=dg[(g["fy"], g["source"])]["eps_guide"]) if g["fy"] >= y0 and (g["fy"], g["source"]) in dg
                       else g for g in f["eps_guides"]]
    f["display_guides"] = [g for g in f["display_guides"] if g["fy"] < y0]


# 1. the natural gas matters, the Butte fire and every other item impacting comparability read as recurring: 2011-2016 at GAAP in every
#    vintage, the FY2011-FY2017 guides the GAAP ranges (the 2010-2013 variant carried on)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y in ("2011", "2012", "2013", "2014", "2015", "2016"):
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = v["eps_gaap"][y]
            v["eps_basis"][y] = "GAAP"
gaap_guides(f, 2011)
V["items impacting comparability as recurring: 2011-2016 GAAP, FY2011-FY2017 GAAP guides"] = (f, engine0, B)
# 2. the Butte fire costs alone read as recurring: FY2016 at its earnings from operations less the Q4 2016 release's $0.27 of Butte fire
#    costs net of insurance ($3.49), in the FY2016 vintage (history only; the guides kept)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2016" in v["eps_normalized"]:
        v["eps_normalized"]["2016"] = round(v["eps_normalized"]["2016"] - 0.27, 2)
V["Butte fire costs as recurring: FY2016 $3.49 (history only)"] = (f, engine0, B)
# 3. GAAP diluted EPS throughout (the 2008-2009 variant): FY2004 then fails the mirror test and takes the years before it
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = dict(v["eps_gaap"])
    v["eps_basis"] = {y: "GAAP" for y in v["eps_basis"]}
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["eps_normalized"] = p["fy_actual"]["eps_gaap"]
from_year(f, 2005)
gaap_guides(f, 2007)
V["GAAP diluted EPS throughout (history from 2005; GAAP guides)"] = (f, engine0, B)
# 4. no EPS guide used: the last full year's EPS on every date (the rollover rule)
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 5. the FY2017 guide read as withdrawn by the dividend suspension of 2017-12-20 (FY16's $3.76 from 2017-12-21)
f = copy.deepcopy(facts0)
g17 = [g for g in f["eps_guides"] if g["fy"] == 2017][-1]
f["eps_guides"].append(dict(g17, published="2017-12-21", eps_guide=[3.76, 3.76], doc="SENSITIVITY"))
V["the FY2017 guide withdrawn from 2017-12-21 (FY16's $3.76)"] = (f, engine0, B)
# 6. the dividend suspension unread ($0.53 a quarter to the last date)
f = copy.deepcopy(facts0)
f["dividends"] = [d for d in f["dividends"] if d["quarterly"] != 0.0]
V["the dividend suspension unread"] = (f, engine0, B)
# 7./8. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1123.0", "-17.0", "-16.0", "-14390.0", "-125.0")), ("XBULL", ("340.0", "12.0", "59.0", "7780.0", "60.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["util_pct"])', '_f(LATEST["elec_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 9. the Utility's earnings at their BEAR value where not reported (every date of the range), instead of BASE
e = engine0
assert e.count('_f(LATEST["util_pct"])') == 1
e = e.replace('_f(LATEST["util_pct"])', '(_f(LATEST["util_pct"]) if LATEST["util_pct"] is not None else -1123.0)')
V["the Utility's earnings at BEAR where n/r"] = (facts0, e, B)
# 10. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
