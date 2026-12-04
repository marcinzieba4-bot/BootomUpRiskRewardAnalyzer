#!/usr/bin/env python3
"""How far each ETR 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/etr/sens_etr_1013.py <scratch-out>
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
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
NEW = lambda x: x["published"] >= "2010-01-01"          # the facts of this batch
# 1. GAAP EPS for every history year (the operational figures unused; the Q4 prints' years as reported)
GAAP = {"1998": 3.00, "1999": 2.25, "2000": 2.97, "2001": 3.18, "2002": 2.68, "2003": 3.48, "2004": 3.93, "2005": 4.40, "2006": 5.36,
        "2007": 5.60, "2008": 6.20, "2009": 6.30, "2010": 6.66, "2011": 7.55, "2012": 4.76}    # the 10-Ks' diluted EPS
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v):
        for y in v["eps_normalized"]:
            v["eps_normalized"][y] = GAAP[y]
for p in f["prints"]:
    if NEW(p) and p.get("fy_actual"):
        p["fy_actual"]["eps_normalized"] = p["fy_actual"]["raw"]["eps_as_reported"]
V["GAAP EPS for every history year (the operational figures unused)"] = (f, engine0, B)
# 2. the spin-off expenses of 2009-2010 read as one-offs (the dis-synergies inside them undone): 2009 $6.67, 2010 $7.10 operational
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v):
        for y, op in (("2009", 6.67), ("2010", 7.10)):
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = op
for p in f["prints"]:
    if NEW(p) and p.get("fy_actual") and p["fy_actual"]["fy"] in (2009, 2010):
        p["fy_actual"]["eps_normalized"] = {2009: 6.67, 2010: 7.10}[p["fy_actual"]["fy"]]
V["2009 and 2010 at the operational EPS ($6.67, $7.10: the spin-off expenses as one-offs)"] = (f, engine0, B)
# 3. the 2010 operational range ($6.40-7.20) as current-FY EPS (the dis-synergies out)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g) and g["fy"] == 2010:
        g["eps_lo"], g["eps_hi"] = 6.40, 7.20
V["the 2010 operational guidance range ($6.40-7.20)"] = (f, engine0, B)
# 4. the 2012 and 2013 as-reported ranges where a release gives one (the special items in), the operational range otherwise
ASREP = {"2012-04-26": (3.55, 4.35), "2012-07-17": (3.49, 4.29), "2012-07-31": (3.49, 4.29), "2012-10-15": (3.44, 4.24),
         "2012-11-05": (3.44, 4.24), "2013-04-18": (4.56, 5.36), "2013-04-25": (4.56, 5.36)}
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g) and g["fy"] in (2012, 2013) and g["published"] in ASREP and "as-reported" in g["display"]:
        g["eps_lo"], g["eps_hi"] = ASREP[g["published"]]
V["the 2012-2013 as-reported ranges where given (special items in)"] = (f, engine0, B)
# 5. no EPS guide: the last full year's EPS stands on every date (the rollover rule)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not NEW(g) and g["fy"] < 2010]
V["no EPS guide (the last full year's EPS on every date)"] = (f, engine0, B)
# 6. the quarterly EPS signal on the operational figure for every print
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p["eps_q"], p["eps_q_prior"] = p["eps_op"], p["eps_op_prior"]
    p["eps_pct"] = round(round((p["eps_q"] / p["eps_q_prior"] - 1) * 100, 2), 1)
V["the operational quarterly EPS for the EPS signal on every print"] = (f, engine0, variant_module(NOCHECK, ""))
# 7./8. every data signal at its BEAR or XBULL value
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
# 9. the margin signal of the quarters with a Vermont Yankee impairment in either column at BASE's middle (0bp: the impairment out)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] in ("Q1 2012", "Q1 2013", "Q3 2013"):
        p["margin_bp"] = 0.0
V["the margin change of Q1 2012, Q1 2013 and Q3 2013 at 0bp (the Vermont Yankee impairments out)"] = (f, engine0, variant_module(NOCHECK, ""))
# 10. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    "    window = [d for d in days if d > minus_years(as_of, 10) and (not pe_start or d >= pe_start)]",
    "    window = [d for d in days if d > minus_years(as_of, 5) and (not pe_start or d >= pe_start)]"))
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
