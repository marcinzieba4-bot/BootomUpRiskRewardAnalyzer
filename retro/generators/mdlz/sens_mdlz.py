#!/usr/bin/env python3
"""How far each MDLZ 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mdlz/sens_mdlz.py <scratch-out> [k/n]
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_mdlz as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("MDLZ"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_mdlz with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_mdlz_variant")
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
json.dump(base, open(os.path.join(OUT, "main_mdlz.json"), "w"), indent=0)
V = {}
nog = lambda f, *k: [g for g in f["guides"] if g["kind"] not in k]
# 1. the company's EPS excluding items where a filing prints it (FY2004-FY2008 and the 2007 guide): each value from the release named
f = copy.deepcopy(facts0)
# FY2005-FY2008 as the Q4 FY06, Q4 FY07 and Q4 FY08 releases print them (FY08 from continuing operations); FY2004 prints none: $1.55 plus the
# $0.25 of impairment, exit and implementation costs and $0.02 of investment impairment of the Q4 FY04 release's bridge
EX = {"2004": 1.82, "2005": 1.88, "2006": 1.94, "2007": 1.82, "2008": 1.81}
for v in f["history_vintages"]:
    v["eps_normalized"].update({y: e for y, e in EX.items() if y in v["eps_normalized"]})
    if v["published"] >= "2009":
        v["eps_normalized"]["2007"] = 1.67                                            # continuing operations, the Q4 FY08 release
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["eps"] = EX[str(p["fy"])]
f["restatements"] = [dict(r, eps={"2007": 1.67} if r["published"] == "2008-12-16" else {}) for r in f["restatements"]]
for g in f["guides"]:
    if g["kind"] == "eps" and "ex_items" in g:
        g["eps_guide"] = g["ex_items"]
V["EPS excluding items for FY2004-FY2008"] = (f, engine0, B)


def points(f, eps=True, org=True):
    for g in f["guides"]:
        if g["kind"] == "eps_bound" and eps:
            g.update(kind="eps", eps_guide=[g["level"]] * 2)
        elif g["kind"] == "org_bound" and org:
            g.update(kind="fy_org", org_pct=[g["level"]] * 2)
        else:
            continue
        for k in ("why", "level", "ex_items"):
            g.pop(k, None)
    return f


# 2.-4. the one-sided bounds as points
V["every one-sided bound as a point"] = (points(copy.deepcopy(facts0)), engine0, B)
V["the EPS bounds alone as points"] = (points(copy.deepcopy(facts0), org=False), engine0, B)
V["the organic bounds alone as points"] = (points(copy.deepcopy(facts0), eps=False), engine0, B)
# 5. the 8-K of 2007-02-20's 3-4% dropped once a bound replaces it: BASE on the latest quarter's organic growth
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (g["kind"] == "fy_org" and g["published"] == "2007-02-20")]
V["no 3-4% organic range (the latest quarter's organic growth)"] = (f, engine0, B)
# 6. no EPS guide
f = copy.deepcopy(facts0)
f["guides"] = nog(f, "eps", "eps_bound")
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 7. net EPS (discontinued operations and the split-off gain in)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = dict(v["eps_gaap"])
for p in f["prints"]:
    if p["quarter"] == "Q4 FY08":
        p["fy_actual"]["eps"] = 1.92
f["restatements"] = [dict(r, eps={"2006": 1.84, "2007": 1.70, "2008": 1.90} if r["published"] == "2009-03-26" else {}) for r in f["restatements"]]
V["net EPS, discontinued operations in"] = (f, engine0, B)
# 8. the recasts between 10-Ks unused
f = copy.deepcopy(facts0)
f["restatements"], f["history_vintages"] = [], f["history_vintages"][:3]
V["the four recast 8-Ks unused"] = (f, engine0, B)


def eng(old, new):
    assert engine0.count(old) == 1, old
    return engine0.replace(old, new)


# 9. BEAR without the FY2003-FY2004 seam (Post cereals in FY2003, out of FY2004)
V["BEAR without the FY03-FY04 seam change"] = (facts0, eng("for y in _FY[1:] if y - 1 in EPS_NORM]",
                                                        "for y in _FY[1:] if y - 1 in EPS_NORM and not (y == 2004 and EPS_NORM[2004] < 1.5)]"), B)
# 10. the net buyback from FY2002, after the initial public offering
V["the buyback measured from FY2002, after the IPO"] = (facts0, eng("_SY               = sorted(SHARES_HIST)",
                                                                 "_SY               = [y for y in sorted(SHARES_HIST) if y >= 2002]"), B)
# 11. only the fiscal years with a listed share (FY2001 on)
mod = variant_module("    eps_hist = {int(k): v for k, v in h[\"eps_normalized\"].items()}\n",
                     "    eps_hist = {int(k): v for k, v in h[\"eps_normalized\"].items() if int(k) >= 2001}\n")
V["the history from FY2001, the listing year"] = (facts0, engine0, mod)
# 12. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 13./14. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("0.0", "-1.0", "-8.0", "-510.0", "-930.0")), ("XBULL", ("5.0", "3.0", "26.0", "220.0", "400.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["org_pct"])', '_f(LATEST["vol_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["gm_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["opm_bp"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
if len(sys.argv) > 2:          # a shard k/n of the variants
    k_, n_ = map(int, sys.argv[2].split("/"))
    V = dict(list(V.items())[k_::n_])
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
