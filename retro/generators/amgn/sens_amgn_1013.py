#!/usr/bin/env python3
"""How far each AMGN 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/amgn/sens_amgn_1013.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_amgn as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AMGN"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_amgn with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_amgn_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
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


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_amgn_1013.json"), "w"), indent=0)
V = {}
new = lambda x: x["published"] >= "2010-01-01"
# 1. the company's adjusted EPS guide midpoints as current-year EPS (history unchanged)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g.get("eps_adj") and new(g):
        g["eps_guide"] = list(g["eps_adj"])
V["adjusted EPS guides as current-year EPS"] = (f, engine0, B)
# 2. no dollar revenue range from 2010: BASE on the latest quarter's growth (ex-FX where stated, else as reported)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if new(g):
        g.pop("rev_guide_usd_b", None)
V["no dollar revenue range from 2010 (BASE on the quarter's growth)"] = (f, engine0, B)
# 3. revenue words read as the end they name: 'towards the lower end' and 'slightly below $15.1 billion' $15.1B, 'at the upper
#    end' $15.5B and $18.2B
f = copy.deepcopy(facts0)
words = {"Q1 2010 release": 15.1, "Q2 2010 release": 15.1, "Q3 2010 release": 15.1, "Q2 2011 release": 15.5, "Q2 2013 release": 18.2}
for g in f["guides"]:
    if g["doc"] in words:
        g["rev_guide_usd_b"] = [words[g["doc"]]] * 2
        g["rev_label"] = "total revenue"
V["revenue words read as the end they name"] = (f, engine0, B)
# 4. the Q4 2009 release's restated FY2008 EPS not read (FY2008 $3.90 until the FY2009 10-K)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p.get("fy_actual", {}).get("restates_eps"):
        p["fy_actual"].pop("restates_eps")
V["FY2008 restatement in the Q4 2009 release unread"] = (f, engine0, B)
# 5. FSP APB 14-1 unread: 2005-2008 at their first-published EPS in every later vintage, the release's restatement unread
f = copy.deepcopy(facts0)
first_pub = {"2005": 2.93, "2006": 2.48, "2007": 2.82, "2008": 3.90}
for v in f["history_vintages"]:
    if new(v):
        v["eps_normalized"].update({y: e for y, e in first_pub.items() if y in v["eps_normalized"]})
for p in f["prints"]:
    if p.get("fy_actual", {}).get("restates_eps"):
        p["fy_actual"].pop("restates_eps")
V["2005-2008 at first-published EPS (FSP APB 14-1 unread)"] = (f, engine0, B)
# 6. FY2011 without its legal settlement charge: $4.04 + $705M / 912M diluted shares = $4.81 (derived; no filing prints it)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2011" in v["eps_normalized"]:
        v["eps_normalized"]["2011"] = 4.81
for p in f["prints"]:
    if p.get("fy_actual", {}).get("fy") == 2011:
        p["fy_actual"]["eps_normalized"] = 4.81
V["FY2011 at a derived $4.81 without the legal settlement"] = (f, engine0, B)
# 7. the year-ago regional split unread from the Q2 2012 release on: U.S. and international n/r (scored at BASE)
mod = variant_module('    return p["us_pct"], p["intl_pct"], p["geo_note"], None\n',
                     '    if p["published"] >= "2012-07-27":\n        return None, None, p["geo_note"], None\n'
                     '    return p["us_pct"], p["intl_pct"], p["geo_note"], None\n')
V["U.S. and international n/r from the Q2 2012 release (no year-ago split read)"] = (facts0, engine0, mod)
# 8. a ten-year window with 1998-2001 kept and 2002 out by its own days (the FY2003 10-K's five-year summary: 1998 $0.82, 1999 $1.02,
#    2000 $1.05, 2001 $1.03), for the 2010-2012 dates whose window the 2003 start still binds
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"].update({"1998": 0.82, "1999": 1.02, "2000": 1.05, "2001": 1.03})
    v["eps_excluded"] = {"2002": "a loss"}
    v["pe_window_start"] = None
V["2002 out by its own days, 1998-2001 kept"] = (f, engine0, B)
# 9./10. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1.0", "-36.0", "-2.0", "-460.0", "-10630.0")), ("XBULL", ("44.0", "123.0", "51.0", "220.0", "5040.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["us_pct"])', '_f(LATEST["intl_pct"])', 'float(LATEST["sales_pct"])',
                         'float(LATEST["gross_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
