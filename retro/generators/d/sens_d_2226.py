#!/usr/bin/env python3
"""How far each D 2022-2026 judgement call moves the classes: rebuild the 258 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/d/sens_d_2226.py <scratch-out>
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
dates = weekly_dates("2022-01-03", "2026-12-11", sorted(raw), facts0["prints"])
assert len(dates) == 258
tax = T.load_taxonomy()


def variant_module(old, new, n=1):
    """A copy of build_d with one passage of its source replaced (n occurrences; the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == n, old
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


LOOSE = variant_module('        assert engine.count(old) == 1, ("an n/r edit must match the engine once", old)\n', "", 2)
base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main.json"), "w"), indent=0)
by_year = {}
for d in dates:
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("by year:", by_year, flush=True)
V = {}
NEW = lambda x: x["published"] >= "2022-01-01"     # noqa: E731
# 1. FY2022 kept at GAAP ($1.08, then $0.41 and $0.22 restated)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v):
        v.get("eps_excluded", {}).pop("2022", None)
for p in f["prints"]:
    if (p["fy"], p["q"]) == (2022, 4):
        del p["fy_actual"]["excluded"]
V["FY2022 kept at GAAP"] = (f, engine0, B)
# 2. operating EPS throughout 2021-2025 (the marks read as one-offs, every guide used, no year excluded): each year at its Q4 release's
#    operating EPS in every vintage that holds it
f = copy.deepcopy(facts0)
OPS = {str(p["fy"]): p["fy_actual"]["raw"]["eps_op"][0] for p in f["prints"] if NEW(p) and p.get("fy_actual")}
for v in f["history_vintages"]:
    if NEW(v):
        for y, e in OPS.items():
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = e
        v.get("eps_excluded", {}).pop("2022", None)
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and NEW(p):
        a["eps_normalized"] = a["raw"]["eps_op"][0]
        a.pop("excluded", None)
        a["restates"] = {}
f["basis_statements"] = [b for b in f["basis_statements"] if b["published"] < "2022-01-01"]
V["operating EPS throughout 2021-2025 (the marks read as one-offs, every guide used)"] = (f, engine0, B)
# 3. the operating guides used all year (no basis statement from 2022)
f = copy.deepcopy(facts0)
f["basis_statements"] = [b for b in f["basis_statements"] if b["published"] < "2022-01-01"]
V["the operating guides used all year (no basis statement from 2022)"] = (f, engine0, B)
# 4. no EPS guide at all
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["published"] < "2022-01-01"]
V["no EPS guide (the last full year's EPS on every date)"] = (f, engine0, B)
# 5. Dominion Energy South Carolina read as the delivery and energy line from the Q3 2023 release (instead of n/r)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if NEW(p) and not p["raw"]["infra_parts"]:
        n, a, b = p["raw"]["out_parts"][0]
        p["raw"].update(infra_parts=[[n, a, b]], infra_m=a, infra_prior_m=b)
        p["infra_pct"] = round(round((a / b - 1) * 100, 2), 1)
        p["infra_label"] = n
V["Dominion Energy South Carolina as the delivery and energy line from Q3 2023"] = (f, engine0, B)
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
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], LOOSE)
# 8. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    "    window = [d for d in days if d > minus_years(as_of, 10) and (not pe_start or d >= pe_start) and fiscal_year(d) not in gaps]",
    "    window = [d for d in days if d > minus_years(as_of, 5) and (not pe_start or d >= pe_start) and fiscal_year(d) not in gaps]"))
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
