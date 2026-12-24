#!/usr/bin/env python3
"""How far each CVX 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/cvx/sens_cvx_2010.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_cvx as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("CVX"), load_series("^GSPC")
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_cvx with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_cvx_variant")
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
json.dump(base, open(os.path.join(OUT, "main_cvx.json"), "w"), indent=0)
V = {}
def vint(fn):
    """the fact sheet with fn applied to every vintage's EPS (as published, before the 2004 split for 1997-2002)"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        fn(v)
    return f


def put(**kv):
    kv = {y[1:]: e for y, e in kv.items()}
    return lambda v: v["eps_normalized"].update({y: e for y, e in kv.items() if y in v["eps_normalized"]})


def from2003(v):
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        v[k] = {y: x for y, x in v[k].items() if y >= "2003"}
    v["pe_window_start"] = "2003-01-01"


def without(y):
    """year y excluded as distorted: out of the history (the NKE FY2018 rule), its own days out of the P/E window"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if y in v["eps_normalized"]:
            del v["eps_normalized"][y]
            v["eps_excluded"] = {y: "variant"}
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == int(y):
            p["fy_actual"].update(eps_normalized=None, excluded_note="variant")
    return f


def annual(y, eps):
    """another EPS for year y, in the Q4 release's full-year actuals and in every vintage"""
    f = vint(lambda v: v["eps_normalized"].update({y: eps}) if y in v["eps_normalized"] else None)
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == int(y):
            p["fy_actual"]["eps_normalized"] = eps
    return f


# 1. GAAP in 2000-2002, as the 10-Ks on the pre-split basis print it
V["GAAP diluted EPS in 2000-2002 ($7.21, $3.70, $1.07 before the split)"] = (vint(put(y2000=7.21, y2001=3.70, y2002=1.07)), engine0, None)
# 2. 2002 read as distorted instead (its special items exceed its GAAP net income): history and window from 2003 in the vintages that hold it
V["2002 excluded as distorted: history and window from 2003"] = (vint(lambda v: from2003(v) if "2002" in v["eps_normalized"] else None), engine0, None)
# 3. 2004 without its special-item gains, derived: $6.28 - $0.54
V["2004 derived without its special-item gains ($5.74)"] = (vint(put(y2004=5.74)), engine0, None)
# 4. 2012 without the two upstream gains its releases name, derived: ($26,179M - $1,400M - $600M) / 1,964.755M shares
V["2012 derived without its $1.4B and $0.6B upstream gains"] = (annual("2012", round((26179 - 2000) / 1964.755, 2)), engine0, None)
# 5. the 2009 trough out of the history and the window
V["2009 excluded: out of the history, its days out of the window"] = (without("2009"), engine0, None)
# 6. BASE on the latest quarter's production growth instead of revenue growth (the XOM test)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's oil-equivalent production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["production_pct"]] * 2\n'))
# 7. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# 8. the EPS anchor: the four quarters reported by AS_OF instead of the last full year (no such rule in r2; shown for scale)
V["trailing four quarters' EPS as the current year's"] = (facts0, engine0, ("    eps_now = eps_hist[last_fy]\n",
    "    q4_ = [p['eps_q'] for p in facts['prints'] if p['published'] <= as_of][-4:]\n    eps_now = round(sum(q4_), 2)\n"))
# 9./10. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-8.0", "-16.0", "-74.0", "-15.0", "-1270.0")), ("XBULL", ("6.0", "7.0", "39.0", "6.0", "630.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    keys = ['float(LATEST["production_pct"])', 'float(LATEST["product_sales_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["refinery_pct"])',
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])']
    for key, val in zip(keys, vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], None)


def one(i):
    name = list(V)[i]
    f, e, sub = V[name]
    c, t, mv, span = diff(base, classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B))
    return f"{name}: {c} classes, {t} tiers {mv} {span or ''}"


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for line in pool.imap(one, range(len(V))):
            print(line)
