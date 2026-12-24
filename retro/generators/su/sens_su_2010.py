#!/usr/bin/env python3
"""How far each SU 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=k/n python3 retro/generators/su/sens_su_2010.py <scratch-out>       # every nth variant; the parts can run side by side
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
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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


add("2009 at the adjusted net income per diluted share (1,060 / 248.819 = 4.26)", years(lambda y, x, p: 4.26 if y == "2009" else x))
add("2009 as first published throughout (3.43)", years(lambda y, x, p: 3.43 if y == "2009" else x))
add("2012 and 2011 as reported (3.36 and 3.30 diluted)", years(lambda y, x, p: {"2012": 3.36, "2011": 3.30}.get(y, x) if p > "2013-01-01" else x))
f = F0()
f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != "2010-07-30"]
add("no vintage for the restated 2009 of July 2010", f)
add("2009 at zero weight in BEAR (worst year of the other years)", None, eng('min([0.0] + EPS_YOY)', 'min([0.0] + [EPS_NORM[y] / EPS_NORM[y - 1] - 1 for y in _FY[1:] if y - 1 in EPS_NORM and y != 2009])'))
add("the 2009-2010 rebound left out of XBULL", None, eng("for y in _FY[1:] if y - 2 in EPS_NORM]", "for y in _FY[1:] if y - 2 in EPS_NORM and y - 2 != 2009]"))
add("the 2003-2004 accounting seam left out of XBULL", None, eng("for y in _FY[1:] if y - 2 in EPS_NORM]", "for y in _FY[1:] if y - 2 in EPS_NORM and not (y - 2 < 2004 <= y)]"))
f = F0()
for v in f["history_vintages"]:
    for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
        v[k] = {y: x for y, x in v[k].items() if int(y) >= 2004}
    v["pe_window_start"] = "2004-01-01"
add("IFRS years only: history and window from 2004", f)
for n in (3, 5):
    add(f"a {n}-year P/E window", None, None, variant_module("d > minus_years(as_of, 10)", f"d > minus_years(as_of, {n})"))
add("no guided margin step in BASE (the signal keeps it)", None, eng("MARGIN_CONTRIB    = (FY_MARGIN_BASE - PREV_FY_MARGIN) / FY_MARGIN_BASE if MARGIN_GUIDED else 0.0", "MARGIN_CONTRIB    = 0.0"))
add("the EBITA margin objectives as words", strip("margin_pct"))
add("sales objectives ignored: the latest quarter's organic growth", strip("org_pct"))
f = F0()
words = {(2010, "2010-02-18"): [1.0, 3.0], (2010, "2010-04-21"): [1.0, 3.0], (2012, "2012-02-22"): [0.0, 1.0], (2012, "2012-04-20"): [0.0, 1.0], (2012, "2012-08-01"): [0.0, 1.0],
         (2012, "2012-10-25"): [-1.0, 0.0], (2013, "2013-02-21"): [1.0, 3.0], (2013, "2013-04-23"): [1.0, 3.0], (2013, "2013-07-31"): [1.0, 3.0], (2013, "2013-10-25"): [0.0, 1.0]}
for g in f["guides"]:
    r = words.get((g["fy"], g["published"]))
    if r:
        g["org_pct"] = r
add("the sales objectives in words read as figures (low single-digit 1-3%, flat to slightly positive 0-1%)", f)
f = F0()
for g in f["guides"]:
    if g["fy"] in (2010, 2011, 2012) and "margin_base" in g:
        g["margin_base"] = {2010: 11.54 if g["published"] < "2010-07-30" else 11.38, 2011: 14.97, 2012: 13.75}[g["fy"]]
add("each margin objective against the reported EBITA margin of the year before", f)
f = F0()
for g in f["guides"]:
    if g["fy"] == 2011 and "margin_base" in g:
        g["margin_base"] = 14.53
add("the objectives of July and October 2011 against the pro forma 14.53%", f)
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
