#!/usr/bin/env python3
"""How far each FISV 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/fisv/sens_fisv_1013.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_fisv as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("FISV"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_fisv with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_fisv_variant")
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
json.dump(base, open(os.path.join(OUT, "main_fisv_1013.json"), "w"), indent=0)
V = {}
# 1. the adjusted EPS ranges used as guides (their midpoints), against the GAAP history
f = copy.deepcopy(facts0)
for g in f["adj_eps_guides"]:
    f["eps_guides"].append({"fy": g["fy"], "published": g["published"], "source": g["source"], "doc": g["doc"], "kind": "range",
                            "eps_guide": g["eps_adj"], "quote": g["quote"].replace("$", ""), "basis": g["adj_why"]})
f["eps_guides"].sort(key=lambda g: g["published"])
f["guide_words"] = [w for w in f["guide_words"] if w["about"] != "eps"]
V["the adjusted EPS ranges used as guides"] = (f, engine0, B)
# 2. no revenue guide: BASE the latest quarter's adjusted internal growth as stated
f = copy.deepcopy(facts0)
f["rev_guides"] = []
V["no internal growth guide (the latest quarter's internal growth)"] = (f, engine0, B)
# 3. BASE on the latest quarter's total revenue growth as reported, no guide (Open Solutions and the dispositions in)
f = copy.deepcopy(facts0)
f["rev_guides"] = []
mod = variant_module('        fwd = [latest["internal_pct"]] * 2\n', '        fwd = [latest["sales_pct"]] * 2\n')
V["BASE on reported revenue growth (no guide)"] = (f, engine0, mod)
# 4. the 2012-2013 adjusted revenue growth (acquisitions in) as the guide where stated: 4-6% for 2012, 'in excess of 10' and
# 'approximately 10' read as 10% for 2013
f = copy.deepcopy(facts0)
for g in f["rev_guides"]:
    if g["published"] >= "2010-01-01" and "adjusted revenue growth" in g["quote"].replace("adjusted internal revenue growth", ""):
        g["rev_growth"] = [4, 6] if g["fy"] == 2012 else [10, 10]
V["the adjusted revenue growth (acquisitions in) as the 2012-2013 guide"] = (f, engine0, B)
# 5. the preliminary 8-K's 2012 'at 2 percent' unused as a guide for the year just ended
f = copy.deepcopy(facts0)
f["rev_guides"] = [g for g in f["rev_guides"] if not (g["fy"] == 2012 and g["published"] == "2013-01-15")]
V["the 8-K of 2013-01-14's 2012 estimate unused"] = (f, engine0, B)
# 6. the restatements unused (each vintage as published until the next 10-K)
f = copy.deepcopy(facts0)
f["restatements"] = []
V["the restatements unused"] = (f, engine0, B)
# 7. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"] and fiscal_year(d) >= min(eps_hist)]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"] and fiscal_year(d) >= min(eps_hist)]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 8./9. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-7.0", "-38.0", "2.0", "-390.0", "-940.0")), ("XBULL", ("23.0", "51.0", "28.0", "130.0", "300.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["ps_pct"])', '_f(LATEST["eps_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["ptm_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
