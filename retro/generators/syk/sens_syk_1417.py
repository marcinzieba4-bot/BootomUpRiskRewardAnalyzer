#!/usr/bin/env python3
"""How far each SYK 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/syk/sens_syk_1417.py <scratch-out>
"""
import contextlib, copy, glob, io, json, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_syk as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("SYK"), load_series("^GSPC")
dates = weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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


def guides_of(f, src, fy):
    gs = [g for g in f["guides"] if g["source"] == src and g["fy"] == fy]
    assert len(gs) == 1, (src, fy)
    return gs[0]


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_syk_1417.json"), "w"), indent=0)
V = {}
NEW_V = [i for i, v in enumerate(facts0["history_vintages"]) if v["published"] >= "2014-01-01"]
# 1. FY2014 kept at GAAP $1.34 (not excluded as distorted)
f = copy.deepcopy(facts0)
for i in NEW_V:
    v = f["history_vintages"][i]
    if v.pop("eps_excluded", None) is not None:
        v["eps_normalized"]["2014"] = 1.34
for p in f["prints"]:
    if p.get("fy_actual", {}).pop("eps_excluded", None) is not None:
        assert p["fy_actual"]["eps_normalized"] == 1.34
V["FY2014 kept at GAAP $1.34"] = (f, engine0, B)
# 2. the company's adjusted EPS (which also excludes amortization) read as excluding only one-offs: the history at the 10-Ks'
#    adjusted figures (2013 $4.49 from the FY2014 10-K on, 2014 $4.73, 2015 $5.12, 2016 $5.80; FY2014 kept) and every adjusted range
#    as the EPS guide
ADJ = {"2013": 4.49, "2014": 4.73, "2015": 5.12, "2016": 5.80}
f = copy.deepcopy(facts0)
for i in NEW_V:
    v = f["history_vintages"][i]
    v.pop("eps_excluded", None)
    for y, e in ADJ.items():
        if int(y) <= int(v["fy_label"][2:]) + 2000 and (y != "2013" or v["fy_label"] != "FY13"):
            v["eps_normalized"][y] = e
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and a["fy"] >= 2014:
        a.pop("eps_excluded", None)
        a["eps_normalized"] = ADJ[str(a["fy"])]
for g in f["guides"]:
    if "eps_guide_amort" in g:
        g["eps_guide"], g["eps_guide_note"] = g["eps_guide_amort"], "adjusted, amortization excluded (variant)"
V["the adjusted EPS (amortization excluded) as the history and the guides"] = (f, engine0, B)
# 3. the 8-K of 2015-01-13's reported FY2014 range as a guide ($1.28-1.37)
f = copy.deepcopy(facts0)
g = guides_of(f, "SK73", 2014)
g["eps_guide"], g["eps_guide_note"] = [1.28, 1.37], "reported (variant)"
V["the 8-K of 2015-01-13's reported FY2014 range as a guide"] = (f, engine0, B)
# 4. the GAAP ranges of the expected reconciliations left out (the last full year's EPS stands)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["published"] >= "2014-01-01":
        for k in ("eps_guide", "eps_guide_note", "eps_quote"):
            g.pop(k, None)
V["the GAAP guide ranges left out"] = (f, engine0, B)
# 5. GAAP EPS throughout (2005-2013 too; FY2014 still excluded)
GA = {"2005": 1.54, "2006": 1.87, "2007": 2.37, "2008": 2.78, "2009": 2.77, "2010": 3.19, "2011": 3.45, "2012": 3.39, "2013": 2.63}
f = copy.deepcopy(facts0)
for i in NEW_V:
    v = f["history_vintages"][i]
    for y, e in GA.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = e
for p in f["prints"]:
    if p.get("fy_actual", {}).get("fy") == 2013:
        p["fy_actual"]["eps_normalized"] = 2.63
V["GAAP EPS throughout (2005-2013 too)"] = (f, engine0, B)
# 6. BASE on the latest quarter's constant-currency growth (the fiscal-year guide ignored)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["published"] >= "2014-01-01":
        g.pop("rev_guide_cc", None)
V["BASE on the latest quarter's constant-currency growth"] = (f, engine0, B)
# 7. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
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
