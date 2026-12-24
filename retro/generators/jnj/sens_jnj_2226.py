#!/usr/bin/env python3
"""How far each JNJ 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/jnj/sens_jnj_2226.py <scratch-out>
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
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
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
json.dump(base, open(os.path.join(OUT, "main_jnj_2226.json"), "w"), indent=0)
V = {}
GUARD = '    assert ge is None and gx is None, (as_of, "a GAAP EPS guide or a withdrawn range needs its JNJ reading first")\n'
NEW = lambda g: g["published"] >= "2022-01-01"
# 1. the company's EPS guide excluding special items, as current-year EPS (history unchanged: GAAP): the 2008 deciding call
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g["eps_guide"] = list(g["eps_adj"])
V["guides excluding special items as current-year EPS"] = (f, engine0, variant_module(GUARD, ""))
# 2. the 8-K of 2023-08-30's recast not read (the IBM Kyndryl reading): no history restatement, the Q2 2023 print as first published
f = copy.deepcopy(facts0)
f.pop("history_restatements")
for p in f["prints"]:
    if p["quarter"] == "Q2 2023":
        p.pop("restated")
V["the 8-K of 2023-08-30 recast not read"] = (f, engine0, B)
# 3. total net earnings per share (Consumer Health and the 2023 exchange-offer gain in) instead of continuing operations
TOTAL = {"2021": 7.81, "2022": 6.73, "2023": 13.72}
f = copy.deepcopy(facts0)
f.pop("history_restatements")
for v in f["history_vintages"]:
    if v["published"] >= "2024-01-01":
        for k in TOTAL:
            if k in v["eps_normalized"]:
                v["eps_normalized"][k] = TOTAL[k]
for p in f["prints"]:
    a_ = p.get("fy_actual")
    if p["quarter"] == "Q4 2023":
        a_["eps_normalized"] = TOTAL["2023"]
        a_["restates_eps"] = {"2022": TOTAL["2022"]}
V["total EPS (Kenvue's results and exchange gain in)"] = (f, engine0, B)
# 4. the January 2022 guide without the COVID-19 vaccine (ex. COVID Vx: 6.5-7.5%, $95.9-96.9B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["doc"] == "Q4 2021 release":
        g["rev_lc_pct"], g["rev_guide_usd_b"] = [6.5, 7.5], [95.9, 96.9]
V["the January 2022 guide without the vaccine"] = (f, engine0, B)
# 5. no sales guide read (the latest quarter's operational growth)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g):
        for k in ("rev_guide_usd_b", "rev_lc_pct", "rev_label", "rev_quote"):
            g.pop(k, None)
V["no sales guide (the latest quarter's operational growth)"] = (f, engine0, B)
# 6. FY2023 excluded as distorted (its listed charges, 77% of continuing net earnings, counted as if over them)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2023" in v["eps_normalized"]:
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2023": "a test: FY2023 excluded"}
        v["eps_normalized"].pop("2023")
for p in f["prints"]:
    a_ = p.get("fy_actual")
    if a_ and a_["fy"] == 2023:
        a_["eps_normalized"] = None
        a_["excluded_note"] = "a test: FY2023 excluded"
V["FY2023 excluded (a test)"] = (f, engine0, B)
# 7. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    '    window = [d for d in days if d > minus_years(as_of, 10)',
    '    window = [d for d in days if d > minus_years(as_of, 5)'))
# 8./9. every data signal at its BEAR or XBULL value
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
