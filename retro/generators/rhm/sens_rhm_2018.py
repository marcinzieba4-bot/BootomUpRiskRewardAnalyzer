#!/usr/bin/env python3
"""How far each RHM 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=0/4 python3 retro/generators/rhm/sens_rhm_2018.py <scratch-out>      # PART=k/n runs every nth variant (independent parts)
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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
SG = ("sales_b", "sales_growth", "sales_quote", "sales_word", "sales_range_b", "sales_growth_range", "sales_growth_stated", "sales_base_b")
V = {}


def facts_with(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def vint(fn, frm="2018-01-01"):
    def go(f):
        for v in f["history_vintages"]:
            if v["published"] >= frm:
                fn(v)
    return facts_with(go)


def eps(y, x):
    return lambda v: v["eps_normalized"].update({y: x}) if y in v["eps_normalized"] else None


def out20(v):
    if v["eps_normalized"].pop("2020", None):
        v["excluded_years"]["2020"] = {"source": "RM81", "kind": "distorted", "note": "a variant"}


def keep(a, b):
    """2013 and 2014 stay in the history at these figures."""
    def go(v):
        for y, x in (("2013", a), ("2014", b)):
            if y in v["excluded_years"]:
                del v["excluded_years"][y]
                v["eps_normalized"] = dict(sorted({**v["eps_normalized"], y: x}.items()))
    return go


def guides(fn):
    def go(f):
        for x in f["guides"]:
            if x["published"] >= "2018-01-01":
                fn(x)
    return facts_with(go)


def drop(*ks):
    return lambda x: [x.pop(k, None) for k in ks]


def q3_2019(growth):
    def go(x):
        if x["source"] == "RM72":
            x.pop("withdrawn"), x.pop("withdrawn_quote")
            if growth is not None:
                x.update(sales_b=round(6.148 * (1 + growth / 100), 4), sales_growth=growth, sales_quote="v", sales_word="v")
    return go


def not_withdrawn(x):
    if x["source"] == "RM75":
        x.pop("withdrawn"), x.pop("withdrawn_quote")


def on_reported(x):
    """2021's outlook without the pistons business read against 2020 as reported (margin from 7.3%; sales growth as stated)."""
    x.pop("op_margin_base", None)


def nr(f):
    for p in f["prints"]:
        if p["fy"] == 2021:
            p.update(df_pct=None, au_pct=None, bl_pct=None)


def no_release(f):
    f["prints"] = [p for p in f["prints"] if p["source"] != "RM73"]


REDERIVE = ("        assert p[k] is v is None or abs(p[k] - v) < 1e-9, (p[\"quarter\"], k, p[k], v)", "        pass")
V["2020 left out as a loss year (2019's 7.77 stands in 2021)"] = (vint(out20), engine0, B)
V["2020 at our own 4.84 (special items after 30% tax)"] = (vint(eps("2020", 4.84)), engine0, B)
V["2013 and 2014 kept as reported, 0.75 and 0.47"] = (vint(keep(0.75, 0.47)), engine0, B)
V["2013 and 2014 kept at 2.61 and 1.53 (our own sum)"] = (vint(keep(2.61, 1.53)), engine0, B)
V["the March 2020 outlook not voided in May (it stands to November)"] = (guides(not_withdrawn), engine0, B)
V["3Q/2019: 'slightly more than 1%' read as 1%"] = (guides(q3_2019(1.0)), engine0, B)
V["3Q/2019: the 4% of August stands"] = (guides(q3_2019(None)), engine0, B)
V["2021: the margin step from 2020's reported 7.3%, not the pro forma 8.4%"] = (guides(on_reported), engine0, B)
V["no guided margin step (BASE and the signal)"] = (guides(drop("op_margin", "op_margin_quote", "op_margin_base", "op_margin_range")), engine0, B)
V["group sales outlooks read as words (BASE at the latest quarter's growth)"] = (guides(drop(*SG)), engine0, B)
V["the guided step in BASE only, the margin signal at the quarter's change"] = (facts0, engine0, variant_module("round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1), True,')", 'float(LATEST["ebit_margin_bp"]), True,\')'))
V["2021: Defence, Automotive and the backlog n/r instead of the successor divisions"] = (facts_with(nr), engine0, variant_module(*REDERIVE))
V["the release of 2020-03-02 read as text only"] = (facts_with(no_release), engine0, B)
SCALE = "    _k = [r for d, y, r in (%s) if d <= as_of and y == cur_fy]\n    eps_now *= _k[-1] if _k else 1.0\n"
# operating result the outlooks imply (growth times margin) against the year before's
R18 = "('2018-03-16', 2018, 448 / 400), ('2018-08-03', 2018, 446 / 400), ('2018-11-09', 2018, 433 / 400), ('2019-03-14', 2019, 516 / 492), ('2019-08-02', 2019, 512 / 492), ('2019-11-08', 2019, 497 / 492), "
R20 = "('2020-03-19', 2020, 447 / 505), ('2020-11-09', 2020, 366 / 505), "
R21 = "('2021-03-19', 2021, 539 / 426), ('2021-05-07', 2021, 555 / 454), ('2021-10-28', 2021, 573 / 454), "
V["current-year EPS scaled with the operating result the outlooks imply, 2018 and 2019"] = (facts0, engine0, variant_module(EPS_LINE, EPS_LINE + SCALE % R18))
V["the same in 2020 (447 to May, 366 from November, against 505)"] = (facts0, engine0, variant_module(EPS_LINE, EPS_LINE + SCALE % R20))
V["the same in 2021 (539 against 426; 555 and 573 against the pro forma 454)"] = (facts0, engine0, variant_module(EPS_LINE, EPS_LINE + SCALE % R21))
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
    V[f"every data signal at its {lab} value"] = (facts0, engine0[:i0] + blk + engine0[i1:], variant_module("assert engine.count(old) == 1\n        engine = engine.replace(old, f'(\"Operating", "engine = engine.replace(old, f'(\"Operating"))
V = {k: v for k, v in V.items() if os.environ.get("ONLY", "") in k}      # ONLY=text runs the variants whose name holds it
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    show(name, base, classify_all(f, e, m))
