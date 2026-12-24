#!/usr/bin/env python3
"""How far each MBG 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=k/n python3 retro/generators/mbg/sens_mbg_2010.py <scratch-out>          # every nth variant (independent parts)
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
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
json.dump(base, open(os.path.join(OUT, "main_mbg_2010.json"), "w"), indent=0)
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
V["2001 (0.73) left out"] = (drop(copy.deepcopy(facts0), "2001"), engine0, B)
V["2000-2002 as reported, 2001 then a loss and out"] = (
    drop(eps(lambda v: {y: {"2000": 2.46, "2002": 5.13}.get(y, x) for y, x in v["eps_normalized"].items()}), "2001"), engine0, B)
V["IFRS years only: history and window from 2005"] = (start_with(2005), engine0, B)
NET = {"2005": 4.09, "2006": 3.66, "2007": 3.83}
V["EPS from net profit, discontinued Chrysler included, in 2005-2007"] = (eps(lambda v: {y: NET.get(y, x) for y, x in v["eps_normalized"].items()}), engine0, B)
# the company's EBIT without its special items is EUR 0.5 billion lower in 2012 (the sale of EADS shares the largest); 1,066.8 million shares
V["2012 without its special items before tax (5.24)"] = (eps(lambda v: {y: 5.24 if y == "2012" else x for y, x in v["eps_normalized"].items()}), engine0, B)
V["a five-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 5)'))
V["BASE on reported revenue growth"] = (facts0, engine0, variant_module('        g_now = latest["lc_pct"]\n', '        g_now = latest["revenue_pct"]\n'))
V["BASE revenue growth 5 points lower"] = (facts0, engine0, variant_module('        g_now = latest["lc_pct"]\n', '        g_now = latest["lc_pct"] - 5\n'))
V["the EPS standing in 2010 (2007's 4.67) a quarter lower"] = (
    facts0, engine0, variant_module("    eps_now = eps_hist[last_fy]\n", "    eps_now = eps_hist[last_fy] * (0.75 if cur_fy == 2010 else 1)\n"))
V["the EPS standing in 2010 halved"] = (
    facts0, engine0, variant_module("    eps_now = eps_hist[last_fy]\n", "    eps_now = eps_hist[last_fy] * (0.5 if cur_fy == 2010 else 1)\n"))
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net buyback in BASE"] = (facts0, e, B)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if "preliminary" not in g]
V["the preliminary quarterly figures of 2010 left out"] = (f, engine0, B)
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
