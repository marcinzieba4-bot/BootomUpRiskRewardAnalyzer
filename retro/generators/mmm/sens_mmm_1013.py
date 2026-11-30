#!/usr/bin/env python3
"""How far each MMM 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mmm/sens_mmm_1013.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_mmm as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("MMM"), load_series("^GSPC")
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_mmm with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_mmm_variant")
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


def guides_where(f, doc, fy):
    gs = [g for g in f["guides"] if g["doc"] == doc and g["fy"] == fy]
    assert len(gs) == 1, (doc, fy)
    return gs[0]


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_mmm_1013.json"), "w"), indent=0)
V = {}
NEW = lambda x: x["published"] >= "2009-12-08"
# 1. BASE on the latest quarter's local-currency sales growth instead of the fiscal-year sales ranges in dollars (FY2010-FY2012)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("rev_guide_usd_b", None)
V["no sales guide in dollars (BASE on the latest quarter's local-currency sales)"] = (f, engine0, B)
# 2. the one-sided margin bounds of FY2010 read as points (22 and 22.5 percent)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if "op_margin_bound" in g:
        x = 22.0 if "22 percent" in g["op_margin_bound"] else 22.5
        g["op_margin_guide"], g["op_margin_note"] = [x, x], g["op_margin_bound"]
V["the FY2010 margin bounds read as points"] = (f, engine0, B)
# 3. no operating margin guide of 2010-2013 (no guided step)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g):
        g.pop("op_margin_guide", None)
V["no operating margin guide (2010-2013)"] = (f, engine0, B)
# 4. GAAP EPS in the history and the FY2010 guides at GAAP (the Medicare Part D charge in; company figures of 2000-2010 replaced)
GAAP = {"2000": 4.64, "2001": 3.58, "2005": 4.02, "2006": 5.06, "2007": 5.60, "2008": 4.89, "2009": 4.52, "2010": 5.63}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v):
        for y, e in GAAP.items():
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = e
for p in f["prints"]:
    if NEW(p) and "fy_actual" in p and str(p["fy_actual"]["fy"]) in GAAP:
        p["fy_actual"]["eps_normalized"] = GAAP[str(p["fy_actual"]["fy"])]
for g in f["guides"]:
    if g["fy"] == 2010 and g.get("eps_guide") == [5.70, 5.74]:
        g["eps_guide"] = [5.59, 5.63]
    elif g["fy"] == 2010 and g.get("eps_guide") in ([5.40, 5.60], [5.65, 5.80]):
        g["eps_guide"] = [round(x - 0.12, 2) for x in g["eps_guide"]]
V["GAAP EPS in the history and GAAP FY2010 guides"] = (f, engine0, B)
# 5. the FY2011 guides without the pension and postretirement expense increase (the company's figures, which remove a recurring cost)
EXP = {(5.90, 6.10): [6.17, 6.37], (5.95, 6.20): [6.17, 6.42], (6.05, 6.25): [6.27, 6.47], (6.10, 6.25): [6.32, 6.47],
       (5.85, 5.95): [6.07, 6.17]}
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["fy"] == 2011 and "eps_guide" in g:
        g["eps_guide"] = EXP[tuple(g["eps_guide"])]
V["FY2011 guides without the pension expense increase"] = (f, engine0, B)
# 6. the local-currency sales signal on organic local-currency sales (acquisitions out)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if NEW(p):
        org = [r for r in p["rows"] if r.startswith("Organic local-currency sales |")]
        x = float(org[0].split("|")[-1].strip().strip("%").replace("(", "-").replace(")", ""))
        p["lc_pct"] = p["raw"]["lc_pct"] = x
V["local-currency sales on the organic figure"] = (f, engine0, B)
# 7. BASE on the latest quarter's sales growth as reported instead of local currency (where no guide is used)
mod = variant_module('        fwd = [latest["lc_pct"]] * 2\n', '        fwd = [latest["sales_pct"]] * 2\n')
V["BASE on the latest quarter's sales growth as reported"] = (facts0, engine0, mod)
# 8. the dividend 8-K of 2013-12-17 ignored (the FY2012 10-K's rate stands)
f = copy.deepcopy(facts0)
f["dividends"] = []
V["no dividend from the 8-K of 2013-12-17"] = (f, engine0, B)
# 9. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 10./11. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-7.0", "-24.0", "-14.0", "-300.0", "-3.0")), ("XBULL", ("11.0", "24.0", "12.0", "260.0", "1.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["lc_pct"])', '_f(LATEST["eps_pct"])', '_f(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["op_margin_bp"])',
                         '_f(LATEST["price_pct"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
