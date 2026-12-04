#!/usr/bin/env python3
"""How far each VMC 2022-2026 judgement call moves the classes: rebuild the 256 dates of 2022-2026 with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/vmc/sens_vmc_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_vmc as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
engine20 = open(B.ENGINE2, encoding="utf-8").read()
raw, spx = load_series("VMC"), load_series("^GSPC")
dates = weekly_dates("2022-01-01", "2026-11-27", sorted(raw), facts0["prints"])
assert len(dates) == 256
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_vmc with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_vmc_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engines, tag, mod=B):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            mod.build(d, facts, raw, spx, engines[0], out, engines[1])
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


E = (engine0, engine20)
base = classify_all(facts0, E, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_vmc_2226.json"), "w"), indent=0)
V = {}
# 1. no net earnings guide from 2022 on: the last full year's EPS stands on every date (the rollover rule)
f = copy.deepcopy(facts0)
f["ni_guides"] = [g for g in f["ni_guides"] if g["published"] < "2022-01-01"]
V["no net earnings guide in 2022-2026"] = (f, E, B)
# 2. the Q4 2025 release's stated range ($1.1 to $1.3 billion, midpoint $1,200M) instead of the reconciliation's $1,220M
f = copy.deepcopy(facts0)
g = next(g for g in f["ni_guides"] if g["published"] == "2026-02-17")
g["ni_m"] = 1200.0
g["quote"] += " (SENS: | 1200')"
V["the Q4 2025 stated range's midpoint ($1,200M)"] = (f, E, B)
# 3. FY2021-FY2025 at the Q4 releases' Adjusted Diluted EPS (5.04, 5.11, 7.00, 7.53, 8.00), from each Q4 print and in every vintage
ADJ = {"2021": 5.04, "2022": 5.11, "2023": 7.00, "2024": 7.53, "2025": 8.00}
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p.get("fy_actual") and str(p["fy"]) in ADJ:
        p["fy_actual"]["eps"] = ADJ[str(p["fy"])]
for v in f["history_vintages"]:
    for y, e in ADJ.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = e
V["FY2021-FY2025 at the adjusted EPS"] = (f, E, B)
# 5. FY2013 excluded by the mirror test (the 2014-2017 batch's deciding call), in every vintage that holds the year
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2014-01-01" and "2013" in v["eps_normalized"]:
        v["eps_excluded"] = {**v["eps_excluded"], "2013": "SENS: the mirror test on the 2013 gains on sale"}
q4 = next(p for p in f["prints"] if p["quarter"] == "Q4 2013")
q4["fy_actual"]["eps"] = -0.0001
q4["fy_actual"]["excluded"] = "SENS"
V["FY2013 excluded (the mirror test on its gains on sale)"] = (f, E, B)
# 6. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"] and fiscal_year(d) not in excl]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"] and fiscal_year(d) not in excl]\n')
V["a five-year P/E window"] = (facts0, E, mod)
# 7./8. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-23.0", "2.0", "-22.0", "-1180.0", "-1190.0")), ("XBULL", ("33.0", "15.0", "33.0", "360.0", "480.0"))):
    es = []
    for e in E:
        i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
        blk = e[i0:i1]
        for key, val in zip(('_f(LATEST["vol_pct"])', '_f(LATEST["price_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["gm_bp"])',
                             '_f(LATEST["ptm_bp"])'), vals):
            assert key in blk
            blk = blk.replace(key, val)
        es.append(e[:i0] + blk + e[i1:])
    V[f"every data signal at its {lab} value"] = (facts0, tuple(es), B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
