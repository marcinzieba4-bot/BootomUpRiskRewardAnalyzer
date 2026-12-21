#!/usr/bin/env python3
"""How far each ABT 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/abt/sens_abt.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_abt as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ABT"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_abt with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_abt_variant")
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
json.dump(base, open(os.path.join(OUT, "main_amgn.json"), "w"), indent=0)
V = {}
# 1. 2006 kept at GAAP ($1.12; not read as distorted): the history from 2002 (2001 still excluded) through every vintage
f = copy.deepcopy(facts0)
v06 = f["history_vintages"][0]
for v in f["history_vintages"]:
    v.pop("eps_excluded", None)
    v["eps_first_excluded"] = {"2001": "distorted"}
    v["pe_window_start"] = "2002-01-01"
    for y in range(2002, 2007):
        v["eps_normalized"][str(y)] = v06["eps_gaap"][str(y)]
        v["revenue_usd_b"][str(y)] = v06["revenue_usd_b"][str(y)]
        v["diluted_shares_m"][str(y)] = v06["diluted_shares_m"][str(y)]
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        v[k] = {y: v[k][y] for y in sorted(v[k], key=int)}
V["2006 kept at GAAP $1.12 (history from 2002)"] = (f, engine0, B)
# 2. 2006 at the company's $2.53 excluding specified items (kept), the other years GAAP
f = copy.deepcopy(V["2006 kept at GAAP $1.12 (history from 2002)"][0])
for v in f["history_vintages"]:
    v["eps_normalized"]["2006"] = 2.53
V["2006 at the company's $2.53 (history from 2002)"] = (f, engine0, B)
# 3. the specified-items basis: 2006 $2.53, 2007 $2.84, 2008 $3.32 (the Q4 releases' figures), the guides' ranges excluding specified
#    items as current-year EPS (2002-2005 GAAP: no filing read prints them on that basis)
f = copy.deepcopy(V["2006 at the company's $2.53 (history from 2002)"][0])
for v in f["history_vintages"]:
    for y, e in (("2007", 2.84), ("2008", 3.32)):
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = e
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["eps_normalized"] = {2007: 2.84, 2008: 3.32}[p["fy_actual"]["fy"]]
for g in f["guides"]:
    if g.get("eps_adj"):
        g["eps_guide"] = list(g["eps_adj"])
V["the specified-items basis (history 2002-2008, adjusted guides)"] = (f, engine0, B)
# 4. the adjusted guide midpoints alone as current-year EPS (history unchanged)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g.get("eps_adj"):
        g["eps_guide"] = list(g["eps_adj"])
V["specified-items guides as current-year EPS (history unchanged)"] = (f, engine0, B)
# 5. BASE on the quarter's reported sales growth (exchange in) instead of growth ex-exchange
mod = variant_module('    g_now = latest["lc_pct"]\n', '    g_now = latest["sales_pct"]\n')
V["BASE on reported sales growth"] = (facts0, engine0, mod)
# 6. the Hospira distribution read as a split (Yahoo's adjusted closes before 2004-05-03; 3 dates reach it)
f = copy.deepcopy(facts0)
f["distributions"] = []
mod = variant_module('    unencoded = sorted(d for d in yahoo if d >= "1999-01-01" and d not in encoded)',
                     '    unencoded = sorted(d for d in yahoo if d >= "2005-01-01" and d not in encoded)',
                     '        assert not [d for d in yahoo if v["pe_window_start"] <= d <= as_of and d not in encoded], \\',
                     '        assert not [d for d in yahoo if v["pe_window_start"] <= d <= as_of and d not in encoded and d > "2005"], \\')
V["Hospira as a split (adjusted closes)"] = (f, engine0, mod)
# 7./8. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-20.0", "-6.0", "-7.0", "-460.0", "-3260.0")), ("XBULL", ("17.0", "21.0", "18.0", "400.0", "920.0"))):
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
