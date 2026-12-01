#!/usr/bin/env python3
"""How far each SYK 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/syk/sens_syk.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_syk as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("SYK"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_syk with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_syk_variant")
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


def guide_where(f, doc, fy):
    gs = [g for g in f["guides"] if g["doc"] == doc and g["fy"] == fy]
    assert len(gs) == 1, (doc, fy)
    return gs[0]


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_syk.json"), "w"), indent=0)
V = {}
# 1. purchased in-process R&D read as recurring (the LLY reading): 2004-2006 at GAAP in every vintage that holds them
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    gaap = {"2004": 1.08, "2005": 1.57, "2006": 1.89} if v["fy_label"] == "FY06" else {"2005": 1.54, "2006": 1.87}
    for y, e in gaap.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = e
for p in f["prints"]:
    if p["quarter"] == "Q4 2006":
        p["fy_actual"]["eps_normalized"] = 1.89
V["purchased in-process R&D as recurring (2004-2006 at GAAP)"] = (f, engine0, B)
# 2. GAAP EPS in the history (every company figure replaced; 1998 and 1999 at GAAP, FY2007 and FY2008 too)
f = copy.deepcopy(facts0)
G = {"1998": 0.31, "1999": 0.10, "2004": None, "2005": None, "2006": None, "2007": 2.37, "2008": 2.78}
for v in f["history_vintages"]:
    gaap = dict(G, **({"2004": 1.08, "2005": 1.57, "2006": 1.89} if v["fy_label"] == "FY06" else {"2004": 1.07, "2005": 1.54, "2006": 1.87}))
    for y, e in gaap.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = e
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["eps_normalized"] = {2006: 1.89, 2007: 2.37, 2008: 2.78}[p["fy_actual"]["fy"]]
V["GAAP EPS in the history (company figures replaced, 1998-1999 kept in)"] = (f, engine0, B)
# 3. FY2004 at the FY2006 10-K's adjusted $1.37 in the FY2007 and FY2008 vintages (across the continuing-operations seam)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["fy_label"] in ("FY07", "FY08"):
        v["eps_normalized"]["2004"] = 1.37
V["FY2004 at the FY2006 10-K's adjusted $1.37 in later vintages"] = (f, engine0, B)
# 4. the FY2008 guides of the 8-Ks of 2008-12-19 and 2009-01-09 read at the reported $2.77-2.79
f = copy.deepcopy(facts0)
for doc in ("8-K of 2008-12-19", "8-K of 2009-01-09"):
    guide_where(f, doc, 2008)["eps_guide"] = [2.77, 2.79]
V["FY2008 8-K guides at the reported $2.77-2.79"] = (f, engine0, B)
# 5. BASE on the latest quarter's constant-currency growth (the fiscal-year guide ignored)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("rev_guide_cc", None)
V["BASE on the latest quarter's constant-currency growth"] = (f, engine0, B)
# 6. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 7. rule T without 1999 (the Howmedica year: 90% constant-currency and 91% sales growth set XBULL): thresholds recomputed
e = engine0
for old, new in (('"% YoY", 7.0, 11.0, 15.0, 90.0', '"% YoY", 7.0, 11.0, 15.0, 17.0'), ('"% YoY", 1.0, 8.0, 14.0, 91.0', '"% YoY", 2.0, 8.0, 14.0, 20.0'),
                 ('"bp YoY", -370.0, -150.0, 70.0, 450.0', '"bp YoY", -370.0, -150.0, 70.0, 250.0'),
                 ('"% YoY", 4.0, 13.0, 21.0, 36.0', '"% YoY", 4.0, 13.0, 21.0, 36.0')):
    assert old in e, old
    e = e.replace(old, new)
V["rule T without 1999 (the Howmedica year)"] = (facts0, e, B)
# 8./9. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("7.0", "4.0", "1.0", "-370.0", "3.0")), ("XBULL", ("90.0", "36.0", "91.0", "450.0", "17.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["cc_pct"])', '_f(LATEST["eps_pct"])', '_f(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["gross_margin_bp"])',
                         '_f(LATEST["ortho_cc_pct"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
