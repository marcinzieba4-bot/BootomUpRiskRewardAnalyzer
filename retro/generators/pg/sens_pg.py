#!/usr/bin/env python3
"""How far each PG 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pg/sens_pg.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_pg as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("PG"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_pg with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_pg_variant")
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
json.dump(base, open(os.path.join(OUT, "main_pg.json"), "w"), indent=0)
V = {}
# 1. the GAAP-only FY2009 ranges (the Folgers gain in) unused: the last range excluding the announced one-offs stands
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (g["kind"] == "eps" and g["fy"] == 2009 and g["basis"] == "GAAP")]
V["the GAAP-only FY2009 ranges unused (adjusted $3.80-3.87 stands)"] = (f, engine0, B)
# 2. every EPS range read on its diluted (GAAP) figure where a filing gives both
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["kind"] == "eps" and "gaap_guide" in g:
        g["eps_guide"], g["basis"] = g["gaap_guide"], "GAAP"
        g.pop("gaap_guide"); g.pop("gaap_quote", None)
V["every EPS range on its diluted figure"] = (f, engine0, B)
# 3. no EPS guide: the last full year's EPS on every date
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["kind"] != "eps"]
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 4. core EPS unused: FY2008-FY2009 at diluted EPS from continuing operations (no restatements)
f = copy.deepcopy(facts0)
f["restatements"] = []
v9 = f["history_vintages"][-1]
v9["eps_normalized"].update({"2008": v9["eps_gaap"]["2008"], "2009": v9["eps_gaap"]["2009"]})
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["eps"] = p["fy_actual"]["eps_gaap"]
V["core EPS unused (continuing operations throughout)"] = (f, engine0, B)
# 5. BASE on the fiscal-year organic range only (no next-quarter range)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["kind"] != "q_org"]
V["BASE on the fiscal-year organic range"] = (f, engine0, B)
# 6. no margin step
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["kind"] != "margin"]
V["no operating margin step"] = (f, engine0, B)
# 7. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 8./9. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("3.0", "3.0", "-10.0", "-600.0", "-760.0")), ("XBULL", ("8.0", "10.0", "20.0", "410.0", "420.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["org_pct"])', '_f(LATEST["vol_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["gm_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["opm_bp"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
