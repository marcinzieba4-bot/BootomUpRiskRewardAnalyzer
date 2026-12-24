#!/usr/bin/env python3
"""How far each RHM 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=0/4 python3 retro/generators/rhm/sens_rhm_2010.py <scratch-out>      # PART=k/n runs every nth variant (independent parts)
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]
OUT = os.path.join(sys.argv[1], f"p{PART[0]}")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_rhm as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("RHM.DE"), B.load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_rhm with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_rhm_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, mod=B):
    out = os.path.join(OUT, "m")
    res = {}
    if facts is not facts0 or engine is not engine0 or mod is not B:
        mod.check_price_basis = lambda *a_: None
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build(d, facts, raw, spx, engine, out)
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out)
    return res


def show(name, a, b):
    ch = [d for d in dates if a[d][0] != b[d][0]]
    mv = {}
    for d in ch:
        k = f"{a[d][0]}->{b[d][0]}"
        mv[k] = mv.get(k, 0) + 1
    print(f"{name}: {len(ch)} classes, {sum(a[d][1] != b[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}", flush=True)


base = classify_all(facts0, engine0)
_chart = {k: T.chart(k) for k in ("RHM.DE",)}             # no variant alters a price: the base build has checked the basis, the rebuilds skip it
T.chart = B.retro_tool.chart = lambda symbol: _chart[symbol]
if PART[0] == 0:
    cnt = {}
    for d in dates:
        for x in (base[d][0], base[d][1], d[:4] + " " + base[d][0], d[:4] + " " + base[d][1]):
            cnt[x] = cnt.get(x, 0) + 1
    print("main:", cnt)
EPS_LINE = "    eps_now = eps_hist[last_fy]\n"
SG = ("sales_b", "sales_growth", "sales_quote", "sales_word", "sales_range_b", "sales_growth_range")
V = {}


def facts_with(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def vint(fn, frm="2010-03-24"):
    def go(f):
        for v in f["history_vintages"]:
            if v["published"] >= frm:
                fn(v)
    return facts_with(go)


def early2009(v):
    """2009 takes the years before it once a kept year follows (r2's base wording; the MU encoding keeps the gap)."""
    if v["published"] < "2011-01-01":
        return
    for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
        v[k] = {y: x for y, x in v[k].items() if y >= "2010"}
    v.update(excluded_years={}, pe_window_start="2010-01-01")


def keep2009(x):
    def go(v):
        v["eps_normalized"] = dict(sorted({**v["eps_normalized"], "2009": x}.items()))
        v["excluded_years"] = {}
    return go


V["2009 takes the years before it from the Annual Report 2010 on"] = (vint(early2009), engine0, B)
V["2009 kept at 1.77 a share (operating EBIT 153 less interest 61, 30% tax, 36.26m shares)"] = (vint(keep2009(1.77)), engine0, B)
V["2008 stays at 3.89"] = (vint(lambda v: v["eps_normalized"].update({"2008": 3.89})), engine0, B)
V["2012 without the gain on Rheinmetall Airborne Systems and the restructuring, EBIT 267 (4.29)"] = (
    vint(lambda v: v["eps_normalized"].update({"2012": round(5.00 - 34 * 0.795 / 38.10, 2)}), "2013-01-01"), engine0, B)


def no_sales(f):
    for x in f["guides"]:
        if x["published"] >= "2010-03-24":
            for k in SG:
                x.pop(k, None)


V["group sales outlooks read as words (BASE at the latest quarter's growth)"] = (facts_with(no_sales), engine0, B)


def eight(f):
    for x in f["guides"]:
        if x["fy"] == 2012 and x["published"] < "2012-11-01":
            x["sales_growth"] = 8.0


V["2012 sales growth at the 8% the company states"] = (
    facts_with(eight), engine0, variant_module('assert abs(sg["sales_growth"] - round((sg["sales_b"] / last_rev - 1) * 100, 1)) < 1e-9, (sg["doc"], "the sales figure\'s growth")', "pass"))
SCALE = ("    _k = [r for d, y, r in (%s) if d <= as_of and y == cur_fy]\n    eps_now *= _k[-1] if _k else 1.0\n")
R10 = "('2010-03-24', 2010, 235 / 245), ('2010-08-12', 2010, 270 / 245), ('2010-11-16', 2010, 275 / 245), "
R11 = "('2011-03-24', 2011, 345 / 297), ('2011-08-01', 2011, 360 / 297), ('2011-11-04', 2011, 350 / 297), "
R12 = "('2012-11-12', 2012, 300 / 354), "
R13 = "('2013-03-21', 2013, 180 / 301), ('2013-07-30', 2013, 110 / 301), "
V["current-year EPS scaled with the EBIT outlook, every year"] = (facts0, engine0, variant_module(EPS_LINE, EPS_LINE + SCALE % (R10 + R11 + R12 + R13)))
V["the same in 2013 only, before restructuring (250, then 190 against 267 adjusted)"] = (
    facts0, engine0, variant_module(EPS_LINE, EPS_LINE + SCALE % "('2013-03-21', 2013, 250 / 267), ('2013-07-30', 2013, 190 / 267), "))
V["the same in 2013 only, after restructuring (180, then 110 against 301)"] = (facts0, engine0, variant_module(EPS_LINE, EPS_LINE + SCALE % R13))
V["the same in 2010 only"] = (facts0, engine0, variant_module(EPS_LINE, EPS_LINE + SCALE % R10))
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net share issuance in BASE"] = (facts0, e, B)
V["a five-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 5)'))
for lab, vals in (("BEAR", ("-23.0", "-51.0", "-40.0", "-580.0", "-55.0")), ("XBULL", ("26.0", "35.0", "9.0", "200.0", "10.0"))):
    i0, i1 = engine0.index("SIGNALS = ["), engine0.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = engine0[i0:i1]
    for key, x in zip(('_f(LATEST["df_pct"])', '_f(LATEST["au_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["ebit_margin_bp"])', '_f(LATEST["bl_pct"])'), vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, x)
    V[f"every data signal at its {lab} value"] = (facts0, engine0[:i0] + blk + engine0[i1:], B)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    show(name, base, classify_all(f, e, m))
