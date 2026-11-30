#!/usr/bin/env python3
"""How far each NFLX 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/nflx/sens_nflx.py <scratch-out>

The FY2003-FY2005 figures the variants restore are the vintages' own 10-K rows (the FY2006 10-K's 'Diluted | (0.74) | 0.10 | 0.33 |
0.64 | 0.71' and its revenues and diluted shares; each later 10-K prints the same values for the years it holds).
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_nflx as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("NFLX"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()
EARLY = {"eps_normalized": {"2003": 0.10, "2004": 0.33, "2005": 0.64},
         "revenue_usd_b": {"2003": 0.27041, "2004": 0.500611, "2005": 0.682213},
         "diluted_shares_m": {"2003": 62.884, "2004": 64.713, "2005": 65.518}}


def variant_module(old, new):
    """A copy of build_nflx with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_nflx_variant")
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
json.dump(base, open(os.path.join(OUT, "main_nflx.json"), "w"), indent=0)
V = {}
# 1. FY2005 kept at GAAP $0.64 (no mirror-test exclusion): the latest loss year (2002) takes the years before it, so the history and
#    the window start with FY2003 (2003-01-01)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k, add in EARLY.items():
        v[k] = {**add, **v[k]}
    v["pe_window_start"] = "2003-01-01"
V["FY2005 kept at GAAP $0.64: history and window from FY2003"] = (f, engine0, B)
# 2. FY2005 excluded as a gap only (FY2003-FY2004 kept, FY2005's days out of the window: the r2 note for a distorted latest year
#    applied to a year that is not the latest)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k, add in EARLY.items():
        v[k] = {**({y: x for y, x in add.items() if y != "2005"} if k == "eps_normalized" else add), **v[k]}
    v["eps_excluded"] = {"2005": "excluded (the mirror test), a gap"}
    v["pe_window_start"] = "2003-01-01"
V["FY2005 a gap only: FY2003-FY2004 kept"] = (f, engine0, B)
# 3. no EPS guide: the last full year's EPS stands (the rollover rule without the guide midpoints)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("eps_guide", None)
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 4. BASE on the latest quarter's revenue growth instead of the next-quarter guide
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not g.get("quarter")]
V["BASE on the latest quarter's revenue growth (no next-quarter guide)"] = (f, engine0, B)
# 5. the Q4 2007 range stands to the Q1 2008 release in any case; as a check, the unfiled FY2008 update ($1.18-1.30) read from
#    2008-02-01 (the week after the Q4 2007 print; the date is not in any filing, so this is a bound on the call, not a reading)
f = copy.deepcopy(facts0)
g0 = next(g for g in f["guides"] if g["doc"] == "Q4 2007 release" and g.get("eps_guide"))
f["guides"].append({**g0, "published": "2008-02-01", "eps_guide": [1.18, 1.30]})
f["guides"].sort(key=lambda g: g["published"])
V["the unfiled FY2008 update ($1.18-1.30) from 2008-02-01"] = (f, engine0, B)
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("29.0", "20.0", "-860.0", "26.0", "-3310.0")), ("XBULL", ("173.0", "-150.0", "2030.0", "-55.0", "43910.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["subs_pct"])', 'float(LATEST["churn_bp"])', 'float(LATEST["gross_margin_bp"])',
                         'float(LATEST["sac_pct"])', 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'),
                        vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
