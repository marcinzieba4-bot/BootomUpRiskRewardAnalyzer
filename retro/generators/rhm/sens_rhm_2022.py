#!/usr/bin/env python3
"""How far each RHM 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=0/4 python3 retro/generators/rhm/sens_rhm_2022.py <scratch-out>      # PART=k/n runs every nth variant (independent parts)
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
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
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


def vint(fn, frm="2022-01-01"):
    def go(f):
        for v in f["history_vintages"]:
            if v["published"] >= frm:
                fn(v)
    return facts_with(go)


def eps(per):
    """EPS figures by vintage year: {last fiscal year: {year: figure}}; "all" for every vintage that holds the year."""
    def go(v):
        last = max(v["eps_normalized"])
        for y, x in {**per.get("all", {}), **per.get(last, {})}.items():
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = x
    return go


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
            if x["published"] >= "2022-01-01":
                fn(x)
    return facts_with(go)


def drop(*ks):
    return lambda x: [x.pop(k, None) for k in ks]


def m11(x):
    """'Over 11%' in 2022 read as 11%."""
    if x["fy"] == 2022 and x["source"] != "RM90":
        x.pop("withdrawn", None), x.pop("withdrawn_quote", None)
        x.update(op_margin=11.5 if x["source"] == "RM97" else 11.0, op_margin_quote="v")


def m105(x):
    if x["source"] == "RM91":
        x.pop("withdrawn"), x.pop("withdrawn_quote")


def without(*sids):
    def go(f):
        f["guides"] = [x for x in f["guides"] if x["source"] not in sids]
    return facts_with(go)


def organic(x):
    if x["fy"] == 2026 and x["source"] in ("RM122", "RM123", "RM124", "RM128"):
        [x.pop(k, None) for k in SG]
        b = 9.935
        x.update(sales_b=round((b * 1.28 + b * 1.31) / 2, 4), sales_quote="v", sales_word="v", sales_range_b=[round(b * 1.28, 3), round(b * 1.31, 3)])
        x["sales_growth"] = round((x["sales_b"] / b - 1) * 100, 1)
        x["sales_growth_range"] = [round((q / b - 1) * 100, 1) for q in x["sales_range_b"]]


def feb22(f):
    """The preliminary figures of 2022-02-11 read as an outlook for 2021, as those of 2023-01-06 are for 2022."""
    g0 = [x for x in f["guides"] if x["source"] == "RM87"][-1]
    g = {**g0, "published": "2022-02-11", "source": "RM88", "sales_b": 5.658, "sales_growth": 4.7, "op_margin": 10.5}
    g.pop("sales_growth_stated", None)
    f["guides"].append(g)
    f["guides"].sort(key=lambda x: x["published"])


def with_civil(f):
    """Q4 2025 against nine months that still hold the civil business."""
    p, q = (next(x for x in f["prints"] if x["source"] == s) for s in ("RM122", "RM119"))
    s, e = ([p["raw"]["period"][k][i] - q["raw"]["period"][k][i] for i in (0, 1)] for k in ("sales_m", "ebit_m"))
    m = [e[i] / s[i] * 100 for i in (0, 1)]
    p.update(sales_pct=round((s[0] / s[1] - 1) * 100, 1), ebit_margin=round(m[0], 2), ebit_margin_bp=round((m[0] - m[1]) * 100, 1))


REDERIVE = ("        assert p[k] is v is None or abs(p[k] - v) < 1e-9, (p[\"quarter\"], k, p[k], v)", "        pass")
SCALE = "    _k = [r for d, y, r in (%s) if d <= as_of and y == cur_fy]\n    eps_now *= _k[-1] if _k else 1.0\n"
# the operating result the outlooks imply (sales times margin; 'over 11%' as 11%) against the year before's
R = {2022: "('2022-03-18', 2022, 731 / 594), ('2022-07-27', 2022, 716 / 594), ('2023-01-06', 2022, 735 / 594), ", 2023: "('2023-03-17', 2023, 900 / 754), ",
     2024: "('2024-03-15', 2024, 1450 / 918), ('2024-11-08', 2024, 1500 / 918), ", 2025: "('2025-03-13', 2025, 1927 / 1478), ('2025-12-18', 2025, 1916 / 1389), ",
     2026: "('2026-03-12', 2026, 2708 / 1841), ('2026-08-07', 2026, 2651 / 1841), ('2026-11-05', 2026, 2442 / 1841), "}
V["2020 at the company's 5.88 with the pistons business, without special items"] = (vint(eps({"all": {"2020": 5.88}})), engine0, B)
V["2020 left out (a loss with the pistons business)"] = (vint(out20), engine0, B)
V["basic EPS from 2023 (13.34; 18.52, then 17.19; 22.73)"] = (vint(eps({"all": {"2023": 13.34, "2024": 18.52}, "2025": {"2024": 17.19, "2025": 22.73}})), engine0, B)
V["the company's EPS before purchase price effects (10.96, 14.65, 20.75; 2025 adjusted 25.28, 2024 19.36)"] = (
    vint(eps({"all": {"2022": 10.96, "2023": 14.65, "2024": 20.75}, "2022": {"2022": 10.64}, "2025": {"2022": 11.35, "2023": 13.48, "2024": 19.36, "2025": 25.28}})), engine0, B)
V["2024 at 17.83 with the civil business in the last vintage"] = (vint(eps({"2025": {"2024": 17.83}})), engine0, B)
V["2013 and 2014 kept as reported, 0.75 and 0.47"] = (vint(keep(0.75, 0.47)), engine0, B)
V["2022: 'over 11%' read as 11%"] = (guides(m11), engine0, B)
V["2022: the annual report's 10% to 11% stands"] = (guides(m105), engine0, B)
V["the release of 2023-01-06 read as text (15% stands)"] = (without("RM97"), engine0, B)
V["the release of 2022-02-11 read as an outlook (4.7%, 10.5%)"] = (facts_with(feb22), engine0, B)
V["2026 outlooks at the organic 28% to 31%"] = (guides(organic), engine0, B)
V["the release of 2025-12-17 read as text (25% to 30% and 15.5% stand)"] = (without("RM120"), engine0, B)
V["Q4 2025 against nine months with the civil business"] = (facts_with(with_civil), engine0, variant_module(*REDERIVE))
V["no guided margin step (BASE and the signal)"] = (guides(drop("op_margin", "op_margin_quote", "op_margin_base", "op_margin_range")), engine0, B)
V["group sales outlooks read as words (BASE at the latest quarter's growth)"] = (guides(drop(*SG)), engine0, B)
V["the guided step in BASE only, the margin signal at the quarter's change"] = (facts0, engine0, variant_module("round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1), True,')", 'float(LATEST["ebit_margin_bp"]), True,\')'))
V["current-year EPS scaled with the operating result the outlooks imply, every year"] = (facts0, engine0, variant_module(EPS_LINE, EPS_LINE + SCALE % "".join(R.values())))
for y in (2022, 2026):
    V[f"the same in {y} only"] = (facts0, engine0, variant_module(EPS_LINE, EPS_LINE + SCALE % R[y]))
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
