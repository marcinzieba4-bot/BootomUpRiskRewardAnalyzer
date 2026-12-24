#!/usr/bin/env python3
"""How far each MBG 2014-2017 judgement call moves the classes: rebuild the 206 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=k/n python3 retro/generators/mbg/sens_mbg_2014.py <scratch-out>          # every nth variant (independent parts)
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_mbg as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("MBG.DE"), load_series("^GSPC")
dates = [d for d in weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"]) if not B.refused(d, facts0)]
assert len(dates) == 206
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_mbg with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_mbg_variant")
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


base = classify_all(facts0, engine0, "main" + os.environ.get("PART", "0/1")[0])
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_mbg_2014.json"), "w"), indent=0)
V = {}


def eps(fn):
    """The fact sheet with fn(vintage) as the EPS history of each vintage."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        v["eps_normalized"] = fn(v)
    return f


def keep(y, x):
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if y in v["excluded_years"]:
            v["excluded_years"].pop(y)
            v["eps_normalized"] = dict(sorted({**v["eps_normalized"], y: x}.items()))
    return f


def drop(f, y):
    for v in f["history_vintages"]:
        if y in v["eps_normalized"]:
            v["eps_normalized"].pop(y)
            v["excluded_years"][y] = {"note": "left out", "source": "MB6"}
    return f


def start_with(y0):
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_eur_b", "shares_m", "excluded_years"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
        v["pe_window_start"] = f"{y0}-01-01"
    return f


V["2008 kept at its reported EPS from continuing operations (1.71)"] = (keep("2008", 1.71), engine0, B)
NET = {"2005": 4.09, "2006": 3.66, "2007": 3.83}
V["EPS from net profit, discontinued Chrysler included, in 2005-2007"] = (eps(lambda v: {y: NET.get(y, x) for y, x in v["eps_normalized"].items()}), engine0, B)
V["IFRS years only: history and window from 2005"] = (start_with(2005), engine0, B)
# the special items the company lists for 2013 (EUR 2,894 million net, the sale of EADS shares the largest) over 1,068.8 million shares, untaxed
V["2013 without its special items before tax (3.69)"] = (eps(lambda v: {y: 3.69 if y == "2013" else x for y, x in v["eps_normalized"].items()}), engine0, B)
V["2013 left out"] = (drop(copy.deepcopy(facts0), "2013"), engine0, B)
V["2012 as first published (5.71)"] = (eps(lambda v: {y: 5.71 if y == "2012" else x for y, x in v["eps_normalized"].items()}), engine0, B)
f = copy.deepcopy(facts0)
f["history_vintages"] = [v for v in f["history_vintages"] if v["sources"] != ["MB85"]]
f["prints"] = [p for p in f["prints"] if p["source"] != "MB85"]
for x in f["history_vintages"] + f["prints"]:
    if x.get("sources") == ["MB86"] or x.get("source") == "MB86":
        x["published"] = facts0["sources"]["MB85"]["published"]
f["sources"]["MB86"]["published"] = facts0["sources"]["MB85"]["published"]
V["the first 2015 figures (8.08) replaced by the fact sheet's from the release's day"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for a, b in (("MB74", "2015-02-17"), ("MB99", "2017-02-14")):          # the days after the hosted files were made
    f["sources"][a]["published"] = b
    for x in f["history_vintages"] + f["prints"]:
        if a in x.get("sources", []) or x.get("source") == a:
            x["published"] = b
V["the 2014 and 2016 fact sheets from the day after the hosted file's date"] = (f, engine0, B)
V["a five-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 5)'))
V["BASE on reported revenue growth"] = (facts0, engine0, variant_module('        g_now = latest["lc_pct"]\n', '        g_now = latest["revenue_pct"]\n'))
V["BASE revenue growth 5 points lower"] = (facts0, engine0, variant_module('        g_now = latest["lc_pct"]\n', '        g_now = latest["lc_pct"] - 5\n'))
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net buyback in BASE"] = (facts0, e, B)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if "preliminary" not in g and "notice" not in g]
V["the preliminary quarterly figures and ad hoc releases left out"] = (f, engine0, B)
T0 = B.ENGINE_THRESHOLDS
for lab, i in (("BEAR", 0), ("XBULL", 3)):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, k in (('_f(LATEST["cars_pct"])', "cars"), ('_f(LATEST["trucks_pct"])', "trucks"), ('float(LATEST["revenue_pct"])', "revenue"),
                   ('float(LATEST["cars_ros_bp"])', "cars_ros"),
                   ('round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["ebit_margin_bp"])', "ebit_margin")):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, f"{float(T0[k][i])}")
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
