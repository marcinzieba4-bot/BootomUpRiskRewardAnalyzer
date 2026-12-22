#!/usr/bin/env python3
"""How far each PG 2022-2026 judgement call moves the classes: rebuild the 256 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pg/sens_pg_2226.py <scratch-out> [name filter ...]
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
dates = weekly_dates("2022-01-01", "2026-11-27", sorted(raw), facts0["prints"])
assert len(dates) == 256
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
json.dump(base, open(os.path.join(OUT, "main_pg_2226.json"), "w"), indent=0)
V = {}
NEW = lambda x: x["published"] >= "2022-01-01"
# 1. core EPS unused throughout: every year at diluted EPS (Q4 years at GAAP; FY2024-FY2026 move, FY2022-FY2023 have no reconciling items)
f = copy.deepcopy(facts0)
f["restatements"] = []
for v in f["history_vintages"]:
    v["eps_normalized"] = dict(v["eps_gaap"])
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["eps"] = p["fy_actual"]["eps_gaap"]
V["core EPS unused (diluted EPS throughout)"] = (f, engine0, B)
# 2. every EPS range on its diluted figure
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g) and g["kind"] == "eps" and "gaap_guide" in g:
        if "gaap_growth" in g:
            g["eps_guide"], g["basis"] = g["gaap_guide"], "GAAP"
            g["eps_growth"], g["growth_base"] = g["gaap_growth"], g["gaap_base"]
        else:
            g["eps_guide"], g["basis"] = g["gaap_guide"], "GAAP"
        for k in ("gaap_guide", "gaap_quote", "gaap_growth", "gaap_base"):
            g.pop(k, None)
V["every EPS range on its diluted figure"] = (f, engine0, B)
# 3. no EPS guide (2022-2026): the last full year's EPS on every date
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (NEW(g) and g["kind"] == "eps")]
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 4. the diluted-only ranges (FY2023, FY2024 to the Q2 FY24 release) unused: the last full year's EPS stands there
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (NEW(g) and g["kind"] == "eps" and g["basis"] == "GAAP")]
V["the diluted-only ranges of FY2023-FY2024 unused"] = (f, engine0, B)
# 5. the Q3 FY22 'at three percent' point unused (the 3-6% range stands)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (g["doc"] == "Q3 FY22 release" and g["kind"] == "eps" and g["eps_growth"] == [3, 3])]
V["the Q3 FY22 point unused (3-6% stands)"] = (f, engine0, B)
# 6. the dollar ranges the releases state beside the growth ranges used in their place ('equates to a range of $6.25 to $6.43'), and the Q3
#    FY25 dollar range converted from its stated growth instead (2-4% on $6.59)
STATED = {("Q4 FY23 release", 2024): [6.25, 6.43], ("Q1 FY24 release", 2024): [6.25, 6.43], ("Q2 FY24 release", 2024): [6.37, 6.43],
          ("Q4 FY24 release", 2025): [6.91, 7.05], ("Q1 FY25 release", 2025): [6.91, 7.05], ("Q2 FY25 release", 2025): [6.91, 7.05],
          ("Q4 FY25 release", 2026): [6.83, 7.09], ("Q1 FY26 release", 2026): [6.83, 7.09], ("Q2 FY26 release", 2026): [6.83, 7.09],
          ("Q3 FY26 release", 2026): [6.83, 7.09], ("Q4 FY26 release", 2027): [6.89, 7.11], ("Q1 FY27 release", 2027): [6.89, 7.11]}
f = copy.deepcopy(facts0)
for g in f["guides"]:
    k = (g["doc"], g["fy"])
    if NEW(g) and g["kind"] == "eps" and k in STATED:
        g["eps_guide"] = STATED[k]
        for x in ("eps_growth", "growth_base", "gaap_growth", "gaap_base", "growth_note", "basis_why"):
            g.pop(x, None)
        g["basis"] = "core" if "gaap_guide" in g else "GAAP"
        if g["basis"] == "GAAP":
            g["note"] = g.get("note", "stated dollar range")
    elif k == ("Q3 FY25 release", 2025) and g["kind"] == "eps":
        g["eps_guide"] = [round(6.59 * 1.02, 4), round(6.59 * 1.04, 4)]
V["the stated dollar ranges in place of the converted growth"] = (f, engine0, B)
# 7. no organic sales guide: BASE on the latest quarter's organic growth
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (NEW(g) and g["kind"] == "fy_org")]
V["no organic sales guide: BASE on the latest quarter"] = (f, engine0, B)
# 8. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 9./10. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("3.0", "3.0", "-10.0", "-600.0", "-760.0")), ("XBULL", ("8.0", "10.0", "20.0", "410.0", "420.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["org_pct"])', '_f(LATEST["vol_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["gm_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["opm_bp"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
ONLY = sys.argv[2:]          # optional: run only the variants whose names contain one of these strings
for name, (f, e, m) in V.items():
    if ONLY and not any(x in name for x in ONLY):
        continue
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
