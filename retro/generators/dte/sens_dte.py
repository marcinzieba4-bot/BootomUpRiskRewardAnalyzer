#!/usr/bin/env python3
"""How far each DTE 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/dte/sens_dte.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_dte as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("DTE"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_dte with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_dte_variant")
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


NOCHECK = ("    for p in public:                               # a print public on AS_OF must match its raw figures\n"
           "        check_print(p)\n")
base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main.json"), "w"), indent=0)
V = {}
# 1. the FY2007 operating ranges excluding synthetic fuel used as published (no basis statement)
f = copy.deepcopy(facts0)
f["basis_statements"] = []
V["the FY2007 ranges excluding synthetic fuel used as published"] = (f, engine0, B)
# 2. no EPS guide at all: the last full year's EPS on every date (the rollover rule)
f = copy.deepcopy(facts0)
f["guides"] = []
V["no EPS guide (the last full year's EPS on every date)"] = (f, engine0, B)
# 3. GAAP EPS from continuing operations for every history year (the operating figures of 2006-2008 unused): 2006 $2.18 and 2007 $4.62
#    (the FY2007 10-K, synthetic fuel discontinued), 2008 $3.23 (the FY2008 10-K); the Q4 prints' years at the release's GAAP figure
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y in v["eps_normalized"]:
        v["eps_normalized"][y] = v["eps_gaap"][y]
for p in f["prints"]:
    a = p.get("fy_actual")
    if a:
        a["eps_normalized"] = a["eps_gaap"]
        if "eps" in a.get("restates", {}):
            a["restates"]["eps"] = {"2006": 2.18}
V["GAAP EPS for every history year (the operating figures unused)"] = (f, engine0, B)
# 4. the synthetic fuel seam closed: in the FY2007 and FY2008 vintages the years with synthetic fuel in continuing operations (1998-2002)
#    leave the history, and the P/E window starts with 2003 (as a leading excluded year)
f = copy.deepcopy(facts0)
for v in f["history_vintages"][1:]:
    for d in ("eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m"):
        v[d] = {y: x for y, x in v[d].items() if int(y) >= 2003}
    v["eps_excluded"] = {"2002": "sensitivity: the years with synthetic fuel in continuing operations left out"}
V["the synthetic fuel seam closed (1998-2002 out of the FY2007 and FY2008 vintages)"] = (f, engine0, B)
# 4b. no restatement for synthetic fuel: in the FY2007 and FY2008 vintages, 2003-2005 keep the FY2006 10-K's continuing-operations EPS
#     with synthetic fuel ($2.83, $2.68, $3.28), as if the later 10-Ks' restatement were unused
f = copy.deepcopy(facts0)
for v in f["history_vintages"][1:]:
    for y, e in (("2003", 2.83), ("2004", 2.68), ("2005", 3.28)):
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = e
V["2003-2005 with synthetic fuel (the FY2006 10-K's figures kept in the later vintages)"] = (f, engine0, B)
# 5. the quarterly EPS signal on the operating figure for every print
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p["eps_q"], p["eps_q_prior"] = p["raw"]["eps_op"], p["raw"]["eps_op_prior"]
    p["eps_pct"] = (round(round((p["eps_q"] / p["eps_q_prior"] - 1) * 100, 2), 1) if p["eps_q_prior"] > 0 else
                    round(round((p["eps_q"] - p["eps_q_prior"]) / abs(p["eps_q_prior"]) * 100, 2), 1))
V["the operating quarterly EPS for the EPS signal on every print"] = (f, engine0, variant_module(NOCHECK, ""))
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-98.0", "-2.0", "-8.0", "-72.0", "-860.0")), ("XBULL", ("85.0", "4.0", "28.0", "76.0", "330.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["elec_pct"])', 'float(LATEST["gwh_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    k = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["margin_bp"])'
    assert k in blk
    blk = blk.replace(k, vals[4])
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 8. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    "    window = [d for d in days if d > minus_years(as_of, 10) and (not pe_start or d >= pe_start)]",
    "    window = [d for d in days if d > minus_years(as_of, 5) and (not pe_start or d >= pe_start)]"))
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
