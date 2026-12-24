#!/usr/bin/env python3
"""How far each RHM 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=0/4 python3 retro/generators/rhm/sens_rhm_2014.py <scratch-out>      # PART=k/n runs every nth variant (independent parts)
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
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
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


def vint(fn, frm="2014-03-20"):
    def go(f):
        for v in f["history_vintages"]:
            if v["published"] >= frm:
                fn(v)
    return facts_with(go)


def keep(a, b):
    """2013 and 2014 stay in the history at these figures."""
    def go(v):
        for y, x in (("2013", a), ("2014", b)):
            if y in v["excluded_years"]:
                del v["excluded_years"][y]
                v["eps_normalized"] = dict(sorted({**v["eps_normalized"], y: x}.items()))
        if "operating_margin" in v:
            v["operating_margin"]["by_year"].setdefault("2013", 4.8)
    return go


def restart(v):
    """2013 and 2014 take the years before them once a kept year follows (r2's base wording; the NKE encoding keeps the gap)."""
    if v["published"] < "2016-01-01":
        return
    for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
        v[k] = {y: x for y, x in v[k].items() if y >= "2015"}
    v.update(excluded_years={}, pe_window_start="2015-01-01")


def previous_year(v):
    """the guided margin step runs from the year before, not from the last full year (it differs while 2014 is excluded)."""
    if v["fy_label"] == "FY14":
        v["operating_margin"]["by_year"]["2012"] = v["operating_margin"]["by_year"]["2014"]


def no_margin(f):
    for x in f["guides"]:
        x.pop("op_margin", None), x.pop("op_margin_quote", None)


def no_sales(f):
    for x in f["guides"]:
        if x["published"] >= "2014-03-20":
            for k in SG + ("sales_growth_stated",):
                x.pop(k, None)


def like_for_like(f):
    for x in f["guides"]:
        if x["fy"] == 2014 and "sales_growth" in x and x["published"] >= "2014-08-07":
            x["sales_growth"] = 5.3 if x["sales_b"] > 4.62 else 4.1
            x.pop("sales_range_b", None), x.pop("sales_growth_range", None)


V["2013 and 2014 kept as reported, 0.75 and 0.47"] = (vint(keep(0.75, 0.47)), engine0, B)
V["2013 and 2014 kept at 2.61 and 1.53 (our own sum: special items after 30% tax)"] = (vint(keep(2.61, 1.53)), engine0, B)
V["2013 and 2014 take the years before them from the Annual Report 2015 on"] = (vint(restart), engine0, B)
V["the 2015 margin step from FY14's 3.4%, the year before"] = (vint(previous_year), engine0, B)
V["no guided margin step (BASE and the signal)"] = (facts_with(no_margin), engine0, B)
V["the guided step in BASE only, the margin signal at the quarter's change"] = (facts0, engine0, variant_module("round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1), True,')", 'float(LATEST["ebit_margin_bp"]), True,\')'))
V["2012 at 5.00, before the pension standard"] = (vint(lambda v: v["eps_normalized"].update({"2012": 5.00})), engine0, B)
V["group sales outlooks read as words (BASE at the latest quarter's growth)"] = (facts_with(no_sales), engine0, B)
V["2014 sales outlook from August against 2013 without the Aluminium-Technologie unit (4.417, a later figure)"] = (
    facts_with(like_for_like), engine0, variant_module('assert abs(sg["sales_growth"] - round((sg["sales_b"] / last_rev - 1) * 100, 1)) < 1e-9, (sg["doc"], "the sales figure\'s growth")', "pass"))
SCALE = ("    _k = [r for d, y, r in (%s) if d <= as_of and y == cur_fy]\n    eps_now *= _k[-1] if _k else 1.0\n")
R14 = "('2014-03-20', 2014, 240 / 268), ('2014-08-07', 2014, 210 / 268), ('2014-11-03', 2014, 150 / 268), "
R15 = "('2015-03-20', 2015, 245 / 268), ('2015-08-07', 2015, 250 / 268), ('2015-11-06', 2015, 255 / 268), "
R16 = "('2016-03-18', 2016, 330 / 287), ('2016-11-04', 2016, 336 / 287), ('2017-03-24', 2017, 369 / 353), ('2017-08-04', 2017, 386 / 353), "
V["current-year EPS scaled with the operating result outlook in 2014 (240, 210, then 150 against 268)"] = (facts0, engine0, variant_module(EPS_LINE, EPS_LINE + SCALE % R14))
V["the same in 2014 and 2015 (2015: margin times sales, 245 to 255)"] = (facts0, engine0, variant_module(EPS_LINE, EPS_LINE + SCALE % (R14 + R15)))
V["the same in 2016 and 2017 (330, 336 against 287; 369, 386 against 353)"] = (facts0, engine0, variant_module(EPS_LINE, EPS_LINE + SCALE % R16))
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
    V[f"every data signal at its {lab} value"] = (facts0, engine0[:i0] + blk + engine0[i1:], variant_module("assert engine.count(old) == 1", "pass"))      # the margin stays at the level on guided dates too
V = {k: v for k, v in V.items() if os.environ.get("ONLY", "") in k}      # ONLY=text runs the variants whose name holds it
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    show(name, base, classify_all(f, e, m))
