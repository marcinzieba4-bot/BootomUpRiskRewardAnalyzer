#!/usr/bin/env python3
"""How far each MBG 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=k/n python3 retro/generators/mbg/sens_mbg.py <scratch-out>          # every nth variant (independent parts)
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
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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
json.dump(base, open(os.path.join(OUT, "main_mbg.json"), "w"), indent=0)
V = {}


def eps(fn):
    """The fact sheet with fn(vintage) as the EPS history of each vintage."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        v["eps_normalized"] = fn(v)
    return f


def keep(f, y, x):
    for v in f["history_vintages"]:
        if y in v["excluded_years"]:
            v["excluded_years"].pop(y)
            v["eps_normalized"][y] = x
            v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
    return f


def start_with(f, y0):
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
        v["excluded_years"] = {y: x for y, x in v["excluded_years"].items() if int(y) >= y0}
        v["pe_window_start"] = f"{y0}-01-01"
    return f


def drop(f, y, why):
    for v in f["history_vintages"]:
        if y in v["eps_normalized"]:
            v["eps_normalized"].pop(y)
            v["excluded_years"][y] = {"note": why, "source": "MB6"}
    return f


V["2008 kept at its reported EPS from continuing operations (1.71)"] = (keep(copy.deepcopy(facts0), "2008", 1.71), engine0, B)
V["2008 kept at its EPS from net profit (1.41)"] = (keep(copy.deepcopy(facts0), "2008", 1.41), engine0, B)
# reported basic earnings per share (U.S. GAAP, before extraordinary items and accounting changes) in place of the company's figures without one-time effects
REPORTED = {"1997": 6.90, "1998": 5.16, "1999": 5.09, "2000": 2.46, "2002": 5.13}
f = eps(lambda v: {y: REPORTED.get(y, x) for y, x in v["eps_normalized"].items()})
V["1997-2002 as reported, 2001 then a loss and out"] = (drop(f, "2001", "a loss"), engine0, B)
V["2001 (0.73) left out"] = (drop(copy.deepcopy(facts0), "2001", "left out"), engine0, B)
V["IFRS years only: history and window from 2005"] = (start_with(copy.deepcopy(facts0), 2005), engine0, B)
V["U.S. GAAP for 2005 and 2006 (2.80, 3.16) until the 2007 results"] = (eps(lambda v: {
    **v["eps_normalized"], **({"2005": 2.80, "2006": 3.16} if v["fy_label"] == "FY06" else {})}), engine0, B)
NET = {"2005": 4.09, "2006": 3.66, "2007": 3.83}
V["EPS from net profit, discontinued Chrysler included, in 2005-2007"] = (eps(lambda v: {y: NET.get(y, x) for y, x in v["eps_normalized"].items()}), engine0, B)
DIL = {"1997": 4.21, "1998": 5.45, "2005": 2.15, "2006": 3.04, "2007": 4.63}
V["diluted EPS where the company prints it (1997, 1998, 2005-2007)"] = (eps(lambda v: {
    y: (DIL[y] if y in DIL and not (y in ("2005", "2006") and x in (4.09, 3.66)) else x) for y, x in v["eps_normalized"].items()}), engine0, B)
f = copy.deepcopy(facts0)
for g_ in f["guides"]:
    for k in ("revenue_b", "revenue_growth", "revenue_quote"):
        g_.pop(k, None)
V["the 2007 revenue figure read as words"] = (f, engine0, B)
V["BASE on reported revenue growth"] = (facts0, engine0, variant_module('        g_now = latest["lc_pct"]\n', '        g_now = latest["revenue_pct"]\n'))
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net buyback in BASE"] = (facts0, e, B)
V["a five-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 5)'))
V["the P/E window from the first DaimlerChrysler trading day (1998-11-17)"] = (
    (lambda f: ([v.update(pe_window_start="1998-11-17") for v in f["history_vintages"]], f)[1])(copy.deepcopy(facts0)), engine0, B)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if "preliminary" not in g]
V["the preliminary Q3 2009 figures left out"] = (f, engine0, B)
f = copy.deepcopy(facts0)
q3 = next(p for p in f["prints"] if p["quarter"] == "Q3 2009")
q3["published"] = f["sources"]["MB29"]["published"] = "2009-10-20"
f["guides"][-1]["published"] = "2009-10-20"
V["the preliminary Q3 2009 figures as the whole Q3 print"] = (f, engine0, B)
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
