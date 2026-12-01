#!/usr/bin/env python3
"""How far each MMM 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mmm/sens_mmm.py <scratch-out>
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
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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
json.dump(base, open(os.path.join(OUT, "main_mmm.json"), "w"), indent=0)
V = {}
# 1. the FY2007 reported ranges of Q2 and Q3 2007 read without the special items' stated net gain (a derived figure: $5.40-5.60 less
#    $0.65, $5.54-5.62 less $0.625, the midpoints of the gains the releases state)
f = copy.deepcopy(facts0)
guides_where(f, "Q2 2007 release", 2007)["eps_guide"] = [4.75, 4.95]
guides_where(f, "Q3 2007 release", 2007)["eps_guide"] = [4.915, 4.995]
V["FY2007 guides less the stated gains (derived $4.95 and $4.955)"] = (f, engine0, B)
# 2. the FY2008 one-sided bounds read as a point: 10 percent over FY07's $4.98
f = copy.deepcopy(facts0)
for doc in ("Q4 2007 release", "Q1 2008 release", "Q2 2008 release"):
    guides_where(f, doc, 2008)["eps_guide"] = [5.478, 5.478]
    guides_where(f, doc, 2008)["eps_guide_note"] = "the bound read as a point"
V["FY2008 bounds read as the point $5.478"] = (f, engine0, B)
# 3. BASE on the FY2009 organic volume guides (read as the year's sales guide)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if "volume_guide" in g:
        g["rev_guide_lc"], g["rev_note"] = list(g["volume_guide"]), "organic volume read as the sales guide"
V["BASE on the FY2009 organic volume guides"] = (f, engine0, B)
# 4. BASE on the latest quarter's sales growth as reported instead of local currency
mod = variant_module('        fwd = [latest["lc_pct"]] * 2\n', '        fwd = [latest["sales_pct"]] * 2\n')
V["BASE on the latest quarter's sales growth as reported"] = (facts0, engine0, mod)
# 5. GAAP EPS in the history (before the extraordinary item and cumulative effects; per share as each filing prints it)
GAAP = {"1997": 5.06, "1998": 2.97, "1999": 4.34, "2000": 4.64, "2001": 3.58, "2005": 4.03, "2006": 5.06, "2007": 5.60, "2008": 4.89}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, e in GAAP.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = 4.02 if (y == "2005" and v["published"] >= "2009-05-13") else e
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["eps_normalized"] = GAAP[str(p["fy_actual"]["fy"])]
V["GAAP EPS in the history (company figures replaced)"] = (f, engine0, B)
# 6. no operating margin guide (no guided step in 2008)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("op_margin_guide", None)
V["no operating margin guide"] = (f, engine0, B)
# 7. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 8./9. every data signal at its BEAR or XBULL value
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
