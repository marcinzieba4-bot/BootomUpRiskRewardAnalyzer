#!/usr/bin/env python3
"""How far each MRK 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mrk/sens_mrk.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_mrk as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("MRK"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_mrk with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_mrk_variant")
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
json.dump(base, open(os.path.join(OUT, "main_mrk.json"), "w"), indent=0)
V = {}


def kept_2007(f, eps07):
    """2007 kept in the history at eps07 (no exclusion): the history and the window run ten full years on every vintage"""
    v06, v07, v08 = f["history_vintages"]
    v07["eps_normalized"]["2007"] = eps07
    v07.pop("eps_excluded", None)
    for k in ("revenue_usd_b", "diluted_shares_m"):
        v08[k] = {**{y: x for y, x in v07[k].items() if int(y) >= 1999}, **v08[k]}
    v08["eps_normalized"] = {**{y: x for y, x in v07["eps_normalized"].items() if int(y) >= 1999}, "2008": v08["eps_normalized"]["2008"]}
    v08.pop("eps_first_excluded", None)
    v08["pe_window_start"] = ""
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == 2007:
            p["fy_actual"].pop("excluded")
            p["fy_actual"]["eps_normalized"] = eps07
    for g in f["guides"]:
        g.pop("distorted", None)
    return f


V["2007 kept at GAAP $1.49 (the restructuring left out of its test)"] = (kept_2007(copy.deepcopy(facts0), 1.49), engine0, B)
f = kept_2007(copy.deepcopy(facts0), 3.20)
for g in f["guides"]:
    if g["fy"] == 2007 and g["source"] == "MK9":
        g["eps_guide"] = list(g["eps_adj"])
V["2007 at the company's non-GAAP $3.20 (its non-GAAP range for the 12-11 guide)"] = (f, engine0, B)
# the non-GAAP basis throughout where a filing prints it: 2005 $2.53 and 2006 $2.52 (the 8-K of 2007-12-11 and the Q4 2006
# release), 2007 $3.20, 2008 $3.42, every guide's non-GAAP range
f = kept_2007(copy.deepcopy(facts0), 3.20)
for v in f["history_vintages"]:
    for y, e in (("2005", 2.53), ("2006", 2.52), ("2008", 3.42)):
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = e
for p in f["prints"]:
    if p.get("fy_actual", {}).get("fy") == 2008:
        p["fy_actual"]["eps_normalized"] = 3.42
for g in f["guides"]:
    if g.get("eps_adj"):
        g["eps_guide"] = list(g["eps_adj"])
V["the non-GAAP basis throughout (2005-2008 and every guide)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g.get("eps_adj"):
        g["eps_guide"] = list(g["eps_adj"])
        g.pop("distorted", None)
V["non-GAAP guides as current-year EPS (history unchanged)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if "withdrawn" not in g]
V["the two withdrawals unread (Q2 2008 release, the merger's close)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("distorted", None)
V["the 8-K of 2007-12-11's FY2007 GAAP range used"] = (f, engine0, B)
mod = variant_module('    g_now = latest["lc_pct"]\n', '    g_now = latest["sales_pct"]\n')
V["BASE on reported sales growth"] = (facts0, engine0, mod)
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10)', '    window = [d for d in days if d > minus_years(as_of, 5)')
V["a five-year P/E window"] = (facts0, engine0, mod)
for lab, vals in (("BEAR", ("-12.0", "-12.0", "-14.0", "-510.0", "-1000.0")), ("XBULL", ("8.0", "11.0", "16.0", "190.0", "760.0"))):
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
