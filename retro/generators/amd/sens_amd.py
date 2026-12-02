#!/usr/bin/env python3
"""How far each AMD 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/amd/sens_amd.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types  # noqa: E401
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_amd as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AMD"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_amd with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_amd_variant")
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
json.dump(base, open(os.path.join(OUT, "main_amd.json"), "w"), indent=0)
V = {}
# 1. FY2005 at the earlier filings' $0.40 in the FY2008 10-K vintage too (not the $0.37 it prints)
f = copy.deepcopy(facts0)
f["history_vintages"][3]["eps_normalized"]["2005"] = 0.40
V["FY2005 at $0.40 in the FY2008 10-K vintage"] = (f, engine0, B)
# 2. no numeric guide at all (the latest quarter's revenue growth throughout)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if "words" in g]
V["no numeric guide (the latest quarter's growth throughout)"] = (f, engine0, B)
# 3. the 8-K of 2008-04-07's estimate for the quarter just ended not read as a guide
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not g.get("estimate_after_end")]
V["the Q1 2008 estimate not a guide"] = (f, engine0, B)
# 4. 'roughly flat' read as words (no field) until the 8-K of 2008-12-04
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (g["published"] == "2008-10-17" and "seq_pct" in g)]
V["'roughly flat' as words (no field)"] = (f, engine0, B)
# 5. the Q4 2008 guides against Q4 2007 from continuing operations (the Q4 2008 release's recast year-ago $1,737M)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g.get("quarter") == "Q4 2008" and "level_m" in g:
        g["prior_sales_m"] = 1737.0
        g["yoy_pct"] = [round((x / 1737.0 - 1) * 100 + 0.0, 1) for x in g["level_m"]]
V["Q4 2008 guides on the recast year-ago $1,737M"] = (f, engine0, B)
# 6. FY2006 kept at the company's non-GAAP net income over its diluted shares ($401M / 492M = $0.82; it also removes recurring
#    amortization and is published as net income only): FY2006 in the history and the window, the anchor from it
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"]["2006"] = 0.82
    v["eps_excluded"].pop("2006", None)
V["FY2006 at the non-GAAP $401M / 492M = $0.82"] = (f, engine0, B)
# 7. FY2003 a gap only (its own days out), 1997-2002 kept where positive: FY2000's $2.95 before the extraordinary item joins the
#    history (the FY2004 10-K's five-year data) and the window runs from FY2000 less the loss years' days
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"]["2000"] = 2.95
    v["eps_excluded"].update({str(y): "a loss" for y in (1998, 1999, 2001, 2002, 2003)})
    v["pe_window_start"] = None
    v["eps_first_excluded"] = {}
    v["revenue_usd_b"].update({"2000": 4.644, "2001": 3.892, "2002": 2.697, "2003": 3.519})
    v["diluted_shares_m"].update({"2000": 350.0, "2001": 332.4, "2002": 342.3, "2003": 346.9})
mod7 = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]',
                      '    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])'
                      ' and fiscal_year(d) >= 2000]')
V["FY2003 a gap only, FY2000's $2.95 kept"] = (f, engine0, mod7)
# 8./9. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-76.0", "-2830.0", "89.0", "220.0", "-8630.0")), ("XBULL", ("63.0", "1460.0", "-57.0", "-72.0", "3880.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])',
                         'float(LATEST["inventory_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    try:
        r = classify_all(f, e, "v", m)
    except (AssertionError, SystemExit) as x:
        print(f"{name}: cannot build ({x})", flush=True)
        continue
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
