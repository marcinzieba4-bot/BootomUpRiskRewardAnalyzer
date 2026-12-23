#!/usr/bin/env python3
"""How far each BAS 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=0/4 python3 retro/generators/bas/sens_bas_2018.py <scratch-out>     # PART=k/n: every nth variant
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_bas as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("BAS.DE"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_bas with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_bas_variant")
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


PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
base = classify_all(facts0, engine0, f"main{PART[0]}")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
V = {}


V0 = [i for i, v in enumerate(facts0["history_vintages"]) if v["published"] >= "2018-01-01"]      # the six vintages of the range


def with_eps(vals, drop=()):
    """The EPS of some years replaced (as published on another basis) in the vintages of the range; a year in `drop` leaves the history."""
    f = copy.deepcopy(facts0)
    for i in V0:
        v = f["history_vintages"][i]
        ys = set(v["revenue_eur_b"])
        for y, x in vals.items():
            if y in ys:
                v["eps_normalized"][y] = x
                v["excluded_years"].pop(y, None)
        for y in set(drop) & ys:
            v["eps_normalized"].pop(y, None)
            v["excluded_years"][y] = {"note": f"{y} left out (sensitivity)", "source": v["sources"][0]}
    return f


def with_guides(fn):
    f = copy.deepcopy(facts0)
    f["guides"] = [x for x in (fn(copy.deepcopy(g_)) for g_ in f["guides"]) if x]
    return f


def no_figure(g_):
    return {k: v for k, v in g_.items() if not k.startswith("sales_")} if g_["published"] >= "2018-01-01" else g_


L_ = '        g_now = latest["lc_pct"]\n'
T_ = {"2017": 6.62, "2018": 5.12}
V["total EPS (with discontinued operations), 2019 left out by the mirror test"] = (with_eps(T_, ("2019", "2020")), engine0, B)
V["total EPS with 2019 kept at its 9.17"] = (with_eps({**T_, "2019": 9.17}), engine0, B)
V["the company's adjusted EPS for 2017-2020 (6.44, 5.87, 4.00, 3.21)"] = (with_eps({"2017": 6.44, "2018": 5.87, "2019": 4.00, "2020": 3.21}), engine0, B)
V["only 2020 at the company's adjusted 3.21"] = (with_eps({"2020": 3.21}), engine0, B)
f = copy.deepcopy(facts0)
f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != "2018-10-29"]
V["no vintage for 2017 as restated in the Q3 2018 statement"] = (f, engine0, B)
f = copy.deepcopy(facts0)
f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != "2019-03-27"]
V["no vintage for the restated segments of March 2019"] = (f, engine0, B)
V["every sales range and figure read as words"] = (with_guides(no_figure), engine0, B)
V["the preliminary sales of January 2018 and January 2021 read as words"] = (with_guides(lambda g_: no_figure(g_) if g_.get("sales_word") == "preliminary" else g_), engine0, B)
V["the withdrawal of April 2020 ignored (the range of February stands)"] = (with_guides(lambda g_: {k: v for k, v in g_.items() if k != "withdrawn"}), engine0, B)
# the outlook words read as figures on the reports' own scale: 'slight' 1-5% as 3%
W = {"BF59": 3.0, "BF60": 3.0, "BF61": 3.0, "BF62": 3.0, "BF63": 3.0, "BF64": 3.0, "BF65": 3.0, "BF67": 3.0, "BF68": -3.0, "BF69": -3.0, "BF70": -3.0}


def as_figure(g_):
    if g_["source"] in W:
        v = [h for h in facts0["history_vintages"] if h["published"] <= g_["published"]][-1]["revenue_eur_b"]
        b = v[max(v)]
        g_["sales_b"] = b * (1 + W[g_["source"]] / 100)
        g_.update(sales_growth=round((g_["sales_b"] / b - 1) * 100, 1), sales_quote="(sensitivity)", sales_word="about")
    return g_


V["the outlook word 'slight' read as 3% (2018 and 2019)"] = (with_guides(as_figure), engine0, B)
V["BASE on reported sales growth"] = (facts0, engine0, variant_module(L_, L_.replace("lc_pct", "sales_pct")))
V["BASE on sales growth without currencies, acquisitions and divestitures"] = (
    facts0, engine0, variant_module(L_, '        g_now = latest["lc_pct"] - (latest["raw"]["portfolio_points"] or 0.0)\n'))
for lab, val in (("BEAR", "-103.0"), ("BULL", "20.0")):
    V[f"the unreported Oil & Gas signal at {lab} instead of BASE"] = (facts0, engine0.replace(
        '_f(LATEST["og_pct"])', f'(_f(LATEST["og_pct"]) if LATEST["og_pct"] is not None else {val})'), B)
V["Chemicals over a year-ago loss as n/r (Q2 2020, Q2 and Q3 2021)"] = (facts0, engine0.replace(
    '_f(LATEST["ch_pct"])', '_f(None if LATEST["quarter"] in ("Q2 2020", "Q2 2021", "Q3 2021") else LATEST["ch_pct"])'), B)
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net buyback in BASE"] = (facts0, e, B)
V["a five-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 5)'))
for lab, vals in (("BEAR", ("-103.0", "-84.0", "-26.0", "-940.0", "-1100.0")), ("XBULL", ("168.0", "216.0", "23.0", "500.0", "630.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["og_pct"])', '_f(LATEST["ch_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["ebit_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
