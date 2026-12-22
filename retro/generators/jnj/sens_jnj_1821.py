#!/usr/bin/env python3
"""How far each JNJ 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/jnj/sens_jnj_1821.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_jnj as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("JNJ"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_jnj with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_jnj_variant")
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
json.dump(base, open(os.path.join(OUT, "main_jnj_1821.json"), "w"), indent=0)
V = {}
GUARD = '    assert ge is None and gx is None, (as_of, "a GAAP EPS guide or a withdrawn range needs its JNJ reading first")\n'
# 1. the company's EPS guide excluding special items, as current-year EPS (history unchanged: GAAP)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g["eps_guide"] = list(g["eps_adj"])
V["guides excluding special items as current-year EPS"] = (f, engine0, variant_module(GUARD, ""))
# 2. FY2017 kept at GAAP $0.47 (not excluded): the batch's deciding call
def fy17(e):
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if "2017" in v.get("eps_excluded", {}):
            v.pop("eps_excluded")
            v["eps_normalized"] = dict(sorted({**v["eps_normalized"], "2017": e}.items()))
    for p in f["prints"]:
        a_ = p.get("fy_actual")
        if a_ and a_["fy"] == 2017:
            a_["eps_normalized"] = e
            a_.pop("excluded_note", None)
    return f
V["FY2017 kept at GAAP $0.47"] = (fy17(0.47), engine0, B)
# 2b. FY2017 at a derived figure excluding only the provisional tax charge ($0.47 + $13.6 billion / 2,745.3M diluted shares)
V["FY2017 at a derived $5.42 (without the tax charge)"] = (fy17(round(0.47 + 13600 / 2745.3, 2)), engine0, B)
# 3. BASE on the quarter's reported sales growth, and the guides read as dollar growth (the stated operational growth unused)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["published"] >= "2018-01-01":
        g.pop("rev_lc_pct", None)
V["sales guides as dollar growth (operational growth unused)"] = (f, engine0, B)
# 3b. no sales guide read (the latest quarter's operational growth)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["published"] >= "2018-01-01":
        for k in ("rev_guide_usd_b", "rev_lc_pct", "rev_label", "rev_quote"):
            g.pop(k, None)
V["no sales guide (the latest quarter's operational growth)"] = (f, engine0, B)
# 3c. the July and October 2021 base-business guides (the COVID-19 vaccine left out)
f = copy.deepcopy(facts0)
BASEBIZ = {"Q2 2021 release": ([91.3, 92.1], [9.0, 10.0]), "Q3 2021 release": ([91.6, 92.1], [9.4, 10.0])}
for g in f["guides"]:
    if g["doc"] in BASEBIZ:
        g["rev_guide_usd_b"], g["rev_lc_pct"] = map(list, BASEBIZ[g["doc"]])
V["the 2021 base-business guides (vaccine out)"] = (f, engine0, B)
# 3d. the Q3 2019 revision not read
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p.pop("restated", None)
V["the 8-K of 2019-10-23 revision not read"] = (f, engine0, B)
# 4. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    '    window = [d for d in days if d > minus_years(as_of, 10)',
    '    window = [d for d in days if d > minus_years(as_of, 5)'))
# 5./6. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-6.0", "-7.0", "2.0", "-170.0", "-350.0")), ("XBULL", ("20.0", "20.0", "15.0", "110.0", "310.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["us_pct"])', '_f(LATEST["intl_pct"])', 'float(LATEST["sales_pct"])',
                         'float(LATEST["gross_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
