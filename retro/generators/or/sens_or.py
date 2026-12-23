#!/usr/bin/env python3
"""How far each OR 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/or/sens_or.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_or as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("OR.PA"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_or with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_or_variant")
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
json.dump(base, open(os.path.join(OUT, "main_or.json"), "w"), indent=0)
V = {}


def years(f, fn):
    """change every vintage's and every results print's EPS history with fn(year, value)"""
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: fn(y, x) for y, x in v["eps_normalized"].items()}
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["eps_normalized"] = fn(str(p["fy_actual"]["fy"]), p["fy_actual"]["eps_normalized"])
    return f


def start_with(f, y0):
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
        v["pe_window_start"] = f"{y0}-01-01"
    return f


REP = {k: x for v in facts0["history_vintages"] for k, x in v["eps_reported"].items()}
V["EPS as reported from 2004 (capital gains, impairment, restructuring in)"] = (years(copy.deepcopy(facts0), lambda y, x: REP.get(y, x)), engine0, B)
V["IFRS years only: history and window from 2004"] = (start_with(copy.deepcopy(facts0), 2004), engine0, B)
V["2004 in French GAAP (2.46), IFRS from 2005"] = (years(copy.deepcopy(facts0), lambda y, x: 2.46 if y == "2004" else x), engine0, B)
e = engine0.replace("for y in _FY[1:] if y - 1 in EPS_NORM]", "for y in _FY[1:] if y - 1 in EPS_NORM and y != 2004]")
assert e != engine0
V["the 2003-2004 accounting seam left out of BEAR"] = (facts0, e, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("sales_lfl_pct", None)
V["BASE on the latest quarter's like-for-like growth, sales objectives ignored"] = (f, engine0, B)
V["BASE on reported sales growth, sales objectives ignored"] = (f, engine0, variant_module('fwd = [latest["lfl_pct"]] * 2', 'fwd = [latest["sales_pct"]] * 2'))
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net share change in BASE"] = (facts0, e, B)
V["a three-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 3)'))
V["a five-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 5)'))
V["2008 EPS objective applied (+7.5% on 3.36 from 2008-10-31)"] = (facts0, engine0, variant_module(
    "    eps_now = eps_hist[last_fy] ", '    eps_now = round(eps_hist[last_fy] * 1.075, 3) if ga and "+7% à +8%" in ga.get("eps_words", "") else eps_hist[last_fy] '))
# like-for-like group growth instead of reported growth: 2004-2006 +6.2%, +4.8%, +5.8% give rule T 4 / 5 / 6 / 6
e = engine0.replace('-12.0, -2.0, 8.0, 18.0, float(LATEST["sales_pct"])', '4.0, 5.0, 6.0, 6.0, float(LATEST["lfl_pct"])')
assert e != engine0
V["group like-for-like growth scored instead of reported growth"] = (facts0, e, B)
# the half-year results of August 2008, whose release was not reached: the 2008 figures the release of 2009-08-27 prints, against H1 2007
f = copy.deepcopy(facts0)
h, h7 = f["record"]["h1_2008"], next(p for p in f["prints"] if p["period"] == "H1 2007")["raw"]["results"]
i0 = next(i for i, p in enumerate(f["prints"]) if p["quarter"] == "Q2 2008")
n = copy.deepcopy(f["prints"][i0])
res = {k: [h[k], h7[k][0]] for k in ("sales", "gm", "op", "eps")}
mm = lambda k, i: res[k][i] / res["sales"][i] * 100
new = {"period": "H1 2008", "gross_margin": round(mm("gm", 0), 2), "gross_margin_bp": round((mm("gm", 0) - mm("gm", 1)) * 100, 1), "op_margin": round(mm("op", 0), 2),
       "op_margin_bp": round((mm("op", 0) - mm("op", 1)) * 100, 1), "eps": res["eps"][0], "eps_prior": res["eps"][1], "eps_pct": round((res["eps"][0] / res["eps"][1] - 1) * 100, 1)}
n.update(published="2008-08-28", release="Aug 28, half-year results", **copy.deepcopy(new))
n["raw"]["results"] = copy.deepcopy(res)
f["prints"].insert(i0 + 1, n)
q3 = next(p for p in f["prints"] if p["quarter"] == "Q3 2008")
q3.update(copy.deepcopy(new))
q3["raw"]["results"] = copy.deepcopy(res)
V["the H1 2008 results in place from 2008-08-28 (from the later release)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
drop = {p["source"] for p in f["prints"] if facts0["sources"][p["source"]]["url"].startswith("https://www.francebourse")}
f["prints"] = [p for p in f["prints"] if p["source"] not in drop or "fy_actual" in p]
f["guides"] = [g for g in f["guides"] if g["source"] not in drop or g["doc"] == "annual results release 2007"]
V["the four reprinted sales releases left out (annual results 2007 kept)"] = (f, engine0, B)
for lab, vals in (("BEAR", ("-12.0", "-60.0", "-2.0", "-30.0", "-14.0")), ("XBULL", ("18.0", "140.0", "4.0", "100.0", "25.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])',
                         '_f(LATEST["weu_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["eps_pct"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
