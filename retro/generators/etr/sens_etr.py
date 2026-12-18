#!/usr/bin/env python3
"""How far each ETR 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/etr/sens_etr.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_etr as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ETR"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_etr with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_etr_variant")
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
# 1. the operational EPS for every year it is printed (2004 $3.80 and 2006 $4.72: the recurring-results reading undone)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, op in (("2004", 3.80), ("2006", 4.72)):
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = op
V["2004 and 2006 at the company's operational EPS ($3.80, $4.72)"] = (f, engine0, B)
# 2. GAAP diluted EPS for every history year (before the cumulative effect, from continuing operations; the 10-Ks' figures)
GAAP = {"1998": 3.00, "1999": 2.25, "2000": 2.97, "2001": 3.18, "2002": 2.68, "2003": 3.48, "2004": 3.93, "2005": 4.40, "2006": 5.36,
        "2007": 5.60, "2008": 6.20}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y in v["eps_normalized"]:
        v["eps_normalized"][y] = GAAP[y]
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["eps_normalized"] = p["fy_actual"]["raw"]["eps_as_reported"]
V["GAAP EPS for every history year (the operational figures unused)"] = (f, engine0, B)
# 3. FY1997 kept at GAAP $1.03 (the FY2006 vintage's history from 1997, the window from ten years back)
f = copy.deepcopy(facts0)
v0 = f["history_vintages"][0]
v0["eps_normalized"] = {"1997": 1.03, **v0["eps_normalized"]}
v0["eps_excluded"] = {}
V["FY1997 kept at GAAP $1.03"] = (f, engine0, B)
# 4. the 2009 operational ranges ($6.70-7.30, then $6.20-6.80: the dis-synergies out) as current-FY EPS
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["fy"] == 2009:
        g["eps_lo"], g["eps_hi"] = (6.70, 7.30) if g["eps_lo"] == 6.56 else (6.20, 6.80)
V["the 2009 operational guidance ranges (dis-synergies out)"] = (f, engine0, B)
# 5. the July 2009 revised as-reported range with its $0.06 of outside-services expenses added back ($6.06-6.66)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["fy"] == 2009 and g["eps_lo"] == 6.00:
        g["eps_lo"], g["eps_hi"] = 6.06, 6.66
V["the revised 2009 range without the year-to-date outside-services expenses"] = (f, engine0, B)
# 6. no EPS guide: the last full year's EPS stands on every date (the rollover rule)
f = copy.deepcopy(facts0)
f["guides"] = []
V["no EPS guide (the last full year's EPS on every date)"] = (f, engine0, B)
# 7. the quarterly EPS signal on the operational figure for every print
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p["eps_q"], p["eps_q_prior"] = p["eps_op"], p["eps_op_prior"]
    p["eps_pct"] = round(round((p["eps_q"] / p["eps_q_prior"] - 1) * 100, 2), 1)
V["the operational quarterly EPS for the EPS signal on every print"] = (f, engine0, variant_module(NOCHECK, ""))
# 8./9. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-15.0", "-7.0", "-55.0", "-67.0", "-1270.0")), ("XBULL", ("3.0", "5.0", "33.0", "44.0", "240.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["kwh_pct"])', 'float(LATEST["seg_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    k = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["margin_bp"])'
    assert k in blk
    blk = blk.replace(k, vals[4])
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 10. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    "    window = [d for d in days if d > minus_years(as_of, 10) and (not pe_start or d >= pe_start)]",
    "    window = [d for d in days if d > minus_years(as_of, 5) and (not pe_start or d >= pe_start)]"))
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
