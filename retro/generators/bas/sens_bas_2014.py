#!/usr/bin/env python3
"""How far each BAS 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=0/4 python3 retro/generators/bas/sens_bas_2014.py <scratch-out>     # PART=k/n: every nth variant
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
dates = weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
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


def with_eps(vals):
    """The EPS of some years replaced (as published on another basis), in every vintage and full-year actual."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for y, x in vals.items():
            if y in v["eps_normalized"] and v["published"] >= "2014-01-01":
                v["eps_normalized"][y] = x
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in vals and p["published"] >= "2014-01-01":
            a["eps_normalized"] = vals[str(a["fy"])]
    return f


L_ = '        g_now = latest["lc_pct"]\n'
f = with_eps({"2013": 5.31, "2014": 5.44, "2015": 5.00, "2016": 4.83})      # adjusted, as the annual reports print them
f["history_vintages"][-4]["eps_normalized"]["2013"] = 5.37
V["the company's adjusted EPS for 2013-2016 (5.37, then 5.31; 5.44, 5.00, 4.83)"] = (f, engine0, B)
f = with_eps({"2012": 5.64, "2013": 5.31, "2014": 5.44, "2015": 5.00, "2016": 4.83, "2011": 6.26, "2010": 5.73, "2009": 3.01})
f["history_vintages"][-4]["eps_normalized"]["2013"] = 5.37
V["the company's adjusted EPS for every year from 2009"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2009" in v["eps_normalized"]:
        del v["eps_normalized"]["2009"]
        v["excluded_years"]["2009"] = {"note": "2009 left out (sensitivity)", "source": "BF22"}
V["2009 excluded as distorted"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for v in f["history_vintages"][-3:]:
    v["eps_normalized"]["2013"] = 5.27
V["2013 as first reported (5.27)"] = (f, engine0, B)
# the outlook words read as figures on the reports' own scale: 'slight' 1-5% as 3%, 'considerable' 6% and higher as 6%
W = {"BF41": -3.0, "BF42": -3.0, "BF43": -3.0, "BF44": -3.0, "BF45": 3.0, "BF46": 3.0, "BF47": 3.0, "BF48": -3.0, "BF50": -6.0, "BF51": -6.0, "BF52": -6.0,
     "BF53": -6.0, "BF54": 6.0, "BF55": 6.0, "BF56": 6.0, "BF57": 6.0}


def words_as_figures(ids):
    f = copy.deepcopy(facts0)
    for g_ in f["guides"]:
        if g_["source"] in ids:
            v = [h for h in f["history_vintages"] if h["published"] <= g_["published"]][-1]["revenue_eur_b"]
            b = v[max(v)]
            g_["sales_b"] = b * (1 + W[g_["source"]] / 100)
            g_.update(sales_growth=round((g_["sales_b"] / b - 1) * 100, 1), sales_quote="(sensitivity)", sales_word="about")
    return f


V["the outlook words read as figures: slight 3%, considerable 6%"] = (words_as_figures(W), engine0, B)
V["only 'slight' read as a figure (2014 and 2015)"] = (words_as_figures([k for k in W if k < "BF50"]), engine0, B)
f = copy.deepcopy(facts0)
f["guides"] = [g_ for g_ in f["guides"] if g_["source"] != "BF49"]
V["the release of January 2016 left out"] = (f, engine0, B)
V["BASE on reported sales growth"] = (facts0, engine0, variant_module(L_, L_.replace("lc_pct", "sales_pct")))
V["BASE on sales growth without currencies and disposals (Q4 2015 as BASF's release gives it: -23, -19 portfolio, +3 currencies)"] = (
    facts0, engine0, variant_module(L_, '        g_now = latest["lc_pct"] - (latest["raw"]["portfolio_points"] or 0.0) + (16.0 if latest["quarter"] == "Q4 2015" else 0.0)\n'))
V["the Q4 prints less the year's currency points (-3, -1, +6, -1)"] = (facts0, engine0, variant_module(
    L_, '        g_now = latest["lc_pct"] - {"Q4 2013": -3.0, "Q4 2014": -1.0, "Q4 2015": 6.0, "Q4 2016": -1.0}.get(latest["quarter"], 0.0)\n'))
V["Oil & Gas in Q4 2016 as n/r (BASE) instead of growth over the loss's absolute value"] = (facts0, engine0.replace(
    '_f(LATEST["og_pct"])', '_f(LATEST["og_pct"] if LATEST["quarter"] != "Q4 2016" else -42.0)'), B)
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
