#!/usr/bin/env python3
"""How far each D 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/d/sens_d.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_d as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("D"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_d with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_d_variant")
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
# 1. the operating EPS guides used as published (no basis statement: Peoples' and Hope's exclusion read as harmless)
f = copy.deepcopy(facts0)
f["basis_statements"] = []
V["the operating guides used as published (the Peoples and Hope reading undone)"] = (f, engine0, B)
# 2. no EPS guide at all: the last full year's EPS on every date (the rollover rule)
f = copy.deepcopy(facts0)
f["guides"] = []
V["no EPS guide (the last full year's EPS on every date)"] = (f, engine0, B)
# 3. GAAP EPS for every history year: the 10-Ks' diluted EPS from continuing operations before cumulative effects (2000-2005 from the
#    FY2004-FY2006 10-Ks on the pre-split basis, 2006-2007 from the FY2007 10-K after the split, 2008 from the FY2008 10-K); the Q4 prints'
#    years at the release's reported EPS
GAAP_PRE = {"2000": 1.76, "2001": 2.15, "2002": 4.83, "2003": 2.95, "2004": 3.85, "2005": 3.04, "2006": 4.45}
GAAP_POST = {"2006": 2.17, "2007": 4.13, "2008": 3.16}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y in v["eps_normalized"]:
        post = v["eps_published"][y] >= "2007-11-20"
        if post and y in GAAP_POST:
            v["eps_normalized"][y] = GAAP_POST[y]
        elif not post and y in GAAP_PRE:
            v["eps_normalized"][y] = GAAP_PRE[y]
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["eps_normalized"] = p["fy_actual"]["raw"]["eps_gaap"][0]
        p["fy_actual"]["restates"].pop("eps", None)
V["GAAP EPS for every history year (the operating figures unused)"] = (f, engine0, B)
# 4. 1999 at the net income per share the FY2002 and FY2003 10-Ks print ($1.48, after the extraordinary item)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "1999" in v["eps_normalized"]:
        v["eps_normalized"]["1999"] = 1.48
V["1999 at $1.48 (net income per share, the extraordinary item in)"] = (f, engine0, B)
# 5. the quarterly EPS signal on the operating figure for every print
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p["eps_q"], p["eps_q_prior"] = p["eps_op"], p["eps_op_prior"]
    p["eps_pct"] = round(round((p["eps_q"] / p["eps_q_prior"] - 1) * 100, 2), 1)
V["the operating quarterly EPS for the EPS signal on every print"] = (f, engine0, variant_module(NOCHECK, ""))
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-46.0", "-52.0", "-47.0", "-25.0", "-540.0")), ("XBULL", ("29.0", "19.0", "68.0", "27.0", "340.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["gen_pct"])', 'float(LATEST["infra_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["eps_pct"])'), vals):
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
