#!/usr/bin/env python3
"""How far each MRK 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mrk/sens_mrk_1417.py <scratch-out>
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
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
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
json.dump(base, open(os.path.join(OUT, "main_mrk_1417.json"), "w"), indent=0)
V = {}
NEW = lambda x: x["published"] >= "2014-01-01"


def exclude_2014(f):
    """2014 read as distorted by the mirror test (an item-level tax reading: the Consumer Care gain taxed at its own rate rather than
    the reconciliation's tax apportioned by amount): excluded as the latest year, then taking the years before it from the Q4 2015 print"""
    note = "(sensitivity) 2014 distorted by the mirror test on an item-level tax reading"
    for p in f["prints"]:
        if p["quarter"] == "Q4 2014":
            p["fy_actual"]["excluded"] = note
    for v in f["history_vintages"]:
        if v["fy_label"] == "FY14":
            v["eps_normalized"].pop("2014")
            v["eps_excluded"] = {"2014": note}
        elif v["fy_label"] in ("FY15", "FY16"):
            cut = lambda d: {k: x for k, x in d.items() if int(k) >= 2015}
            v.update(eps_normalized=cut(v["eps_normalized"]), revenue_usd_b=cut(v["revenue_usd_b"]),
                     diluted_shares_m=cut(v["diluted_shares_m"]), pe_window_start="2015-01-01",
                     eps_first_excluded={**v["eps_first_excluded"], "2014": note})
    return f


V["2014 excluded (the Consumer Care gain's tax read item by item)"] = (exclude_2014(copy.deepcopy(facts0)), engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g) and g.get("eps_adj"):
        g["eps_guide"] = list(g["eps_adj"])
V["the non-GAAP guides as current-year EPS (history unchanged)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g):
        for k in ("rev_guide_usd_b", "rev_quote", "rev_basis_note"):
            g.pop(k, None)
V["no revenue range read (BASE the latest quarter throughout)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
FXB = {"Q4 2014 release": 2.6, "Q1 2015 release": 2.8}      # the ranges that state their exchange effect in dollars
for g in f["guides"]:
    if NEW(g) and g["doc"] in FXB:
        g["rev_guide_usd_b"] = [round(x + FXB[g["doc"]], 1) for x in g["rev_guide_usd_b"]]
V["the 2015 ranges read excluding their stated exchange effect"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if NEW(p):
        p.pop("restated", None)
V["the 8-K of 2017-02-23 (the 2016 revision) unread"] = (f, engine0, B)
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
