#!/usr/bin/env python3
"""How far each SU 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=k/n python3 retro/generators/su/sens_su_2014.py <scratch-out>       # every nth variant; the parts can run side by side
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_su as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("SU.PA"), load_series("^GSPC")
chart = T.chart("SU.PA")
T.chart = lambda *a, **k: chart                    # read once: no variant changes a price
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]


def variant_module(*pairs):
    """A copy of build_su with passages of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_su_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, tag, mod=B):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build(d, facts, raw, spx, engine, out)
            buf.seek(0), buf.truncate(0)
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return res


def diff(a, b):
    mv = {}
    ch = [d for d in dates if a[d][0] != b[d][0]]
    for d in ch:
        k = f"{a[d][0]}->{b[d][0]}"
        mv[k] = mv.get(k, 0) + 1
    return len(ch), sum(a[d][1] != b[d][1] for d in dates), mv, (ch[0], ch[-1]) if ch else ""


V = {}
F0 = lambda: copy.deepcopy(facts0)


def add(name, facts=None, engine=None, mod=B):
    V[name] = (facts or facts0, engine or engine0, mod)


def eng(old, new):
    assert engine0.count(old) == 1, old
    return engine0.replace(old, new)


def years(fn):
    """change every vintage's and every results print's EPS history with fn(year, value, published)"""
    f = F0()
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: fn(y, x, v["published"]) for y, x in v["eps_normalized"].items()}
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["eps_normalized"] = fn(str(p["fy_actual"]["fy"]), p["fy_actual"]["eps_normalized"], p["published"])
    return f


def strip(*keys, years_=None):
    f = F0()
    for g in f["guides"]:
        if years_ is None or g["fy"] in years_:
            for k in keys:
                g.pop(k, None)
    return f


REP = {"2014": 3.37, "2015": 2.46, "2016": 3.09}
add("2014 to 2016 as reported (3.37, 2.46 and 3.09 diluted)", years(lambda y, x, p: REP.get(y, x)))
add("2015 left out of the history once 2016 stands", None, None, variant_module(
    "    eps_hist = {int(k): v for k, v in h[\"eps_normalized\"].items()}", "    eps_hist = {int(k): v for k, v in h[\"eps_normalized\"].items() if k != \"2015\" or max(h[\"eps_normalized\"]) == \"2015\"}",
    "    assert all(fy(d) in eps for d in window)", "    window = [d for d in window if fy(d) in eps]\n    assert all(fy(d) in eps for d in window)"))
add("2012 and 2011 as reported (3.31 and 3.30 diluted)", years(lambda y, x, p: {"2012": 3.31, "2011": 3.30}.get(y, x) if p > "2014-01-01" else x))
f = F0()
for v in f["history_vintages"]:
    v["eps_normalized"] = {y: x if y != "2014" else 3.51 for y, x in v["eps_normalized"].items()}
for p in f["prints"]:
    if p["quarter"] == "Q4 2014":
        p["fy_actual"]["eps_normalized"] = 3.51
add("2014 at 3.51 from the start (known only in February 2016)", f)
add("2009 at zero weight in BEAR (worst year of the other years)", None, eng('min([0.0] + EPS_YOY)', 'min([0.0] + [EPS_NORM[y] / EPS_NORM[y - 1] - 1 for y in _FY[1:] if y - 1 in EPS_NORM and y != 2009])'))
add("the 2009-2011 rebound left out of XBULL", None, eng("for y in _FY[1:] if y - 2 in EPS_NORM]", "for y in _FY[1:] if y - 2 in EPS_NORM and y - 2 != 2009]"))
for n in (3, 5):
    add(f"a {n}-year P/E window", None, None, variant_module("d > minus_years(as_of, 10)", f"d > minus_years(as_of, {n})"))
add("no guided margin step in BASE (the signal keeps it)", None, eng("MARGIN_CONTRIB    = (FY_MARGIN_BASE - PREV_FY_MARGIN) / FY_MARGIN_BASE if MARGIN_GUIDED else 0.0", "MARGIN_CONTRIB    = 0.0"))
add("the margin objectives as words", strip("margin_pct"))
add("the 2015 margin range still standing after July 2015", strip("margin_replaced"))
FX = {(2014, "2014-02-20"): -0.4, (2014, "2014-04-24"): -0.4, (2014, "2014-07-30"): -0.4, (2014, "2014-10-29"): -0.4, (2016, "2016-02-17"): -0.45, (2016, "2016-04-21"): -0.45,
      (2016, "2016-07-28"): -0.55, (2016, "2016-10-27"): -0.55, (2017, "2017-10-26"): -0.25}
f = F0()
for g in f["guides"]:
    k = FX.get((g["fy"], g["published"]))
    if k:
        g["margin_pct"] = [round(x + k, 2) for x in g["margin_pct"]]
add("margin objectives after the currency effect the company states beside them", f)
f = F0()
words = {"2014-02-20": [1.0, 3.0], "2014-04-24": [1.0, 3.0], "2014-07-30": [1.0, 3.0], "2014-10-29": [1.0, 3.0], "2015-02-19": [1.0, 3.0], "2015-04-21": [1.0, 3.0], "2015-07-29": [0.0, 0.0],
         "2015-10-29": [-1.0, 0.0], "2016-02-17": [-3.0, 0.0], "2016-04-21": [-3.0, 0.0], "2016-07-28": [-1.0, -1.0], "2016-10-27": [-1.0, -1.0]}
for g in f["guides"]:
    if g["published"] in words:
        g["org_pct"] = words[g["published"]]
add("the sales objectives in words read as figures", f)
f = F0()
for g in f["guides"]:
    if g["fy"] == 2017:
        g["org_pct"] = {"2017-02-16": [1.0, 3.0], "2017-04-20": [1.0, 3.0], "2017-07-27": [3.0, 4.0], "2017-10-26": [4.0, 4.0]}[g["published"]]
add("the 2017 sales range outside Infrastructure read as the group's", f)
add("no net share change in BASE", None, eng("FWD_MID + MARGIN_CONTRIB + BUYBACK,", "FWD_MID + MARGIN_CONTRIB,"))
i0, i1 = engine0.index('    ("EPS growth (basic)"'), engine0.index('    ("Operating cash flow growth"')
add("EPS growth unscored (BASE)", None, engine0[:i0] + engine0[i0:i1].replace('float(LATEST["eps_pct"])', "None") + engine0[i1:])
for lab, vals in (("BEAR", ("-25.0", "-480.0", "-18.0", "-112.0", "-17.0")), ("XBULL", ("18.0", "140.0", "11.0", "32.0", "34.0"))):
    i0, i1 = engine0.index("SIGNALS = ["), engine0.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = engine0[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["ebita_margin_bp"])',
                         '_f(LATEST["org_pct"])', 'float(LATEST["eps_pct"])', 'float(LATEST["cf_pct"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    add(f"every data signal at its {lab} value", None, engine0[:i0] + blk + engine0[i1:])
base = classify_all(facts0, engine0, f"main{PART[0]}")
if not PART[0]:
    cnt, tiers = {}, {}
    for d in dates:
        cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
        tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
    print("main:", cnt, tiers)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    c, t, mv, span = diff(base, classify_all(f, e, f"v{PART[0]}", m))
    print(f"{name}: {c} classes, {t} tiers {mv} {span}", flush=True)
