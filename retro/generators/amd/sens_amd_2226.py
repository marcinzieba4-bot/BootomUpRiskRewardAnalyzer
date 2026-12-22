#!/usr/bin/env python3
"""How far each AMD 2022-2026 judgement call moves the classes: rebuild the 256 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/amd/sens_amd_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types  # noqa: E401
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_amd as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AMD"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-11-29", sorted(raw), facts0["prints"])
assert len(dates) == 256
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_amd with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_amd_variant")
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
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main_amd_2226.json"), "w"), indent=0)
V = {}
P = {p["quarter"]: i for i, p in enumerate(facts0["prints"])}
VD = {v["fy_label"]: i for i, v in enumerate(facts0["history_vintages"])}
NONGAAP = {"2021": 2.79, "2022": 3.50, "2023": 2.65, "2024": 3.31, "2025": 4.17}
# 1. FY2021-FY2025 at the company's non-GAAP EPS (which also removes stock-based compensation and the amortization of
#    acquisition-related intangibles), in the Q4 prints and every vintage that holds them
f = copy.deepcopy(facts0)
for q, y in (("Q4 2021", "2021"), ("Q4 2022", "2022"), ("Q4 2023", "2023"), ("Q4 2024", "2024"), ("Q4 2025", "2025")):
    f["prints"][P[q]]["fy_actual"]["eps_normalized"] = NONGAAP[y]
for v in f["history_vintages"]:
    if v["published"] >= "2022-01-01":
        for y in NONGAAP:
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = NONGAAP[y]
V["FY2021-FY2025 at the non-GAAP EPS"] = (f, engine0, B)
# 2. FY2025 at total diluted EPS ($2.65, with the discontinued operations) instead of continuing operations ($2.61)
f = copy.deepcopy(facts0)
f["prints"][P["Q4 2025"]]["fy_actual"]["eps_normalized"] = 2.65
f["history_vintages"][VD["FY25"]]["eps_normalized"]["2025"] = 2.65
V["FY2025 at total diluted EPS ($2.65)"] = (f, engine0, B)
# 3. FY2025 without the release of reserves for uncertain tax positions ($0.52 a share, the release's stated effect): $2.09 derived
f = copy.deepcopy(facts0)
f["prints"][P["Q4 2025"]]["fy_actual"]["eps_normalized"] = 2.09
f["history_vintages"][VD["FY25"]]["eps_normalized"]["2025"] = 2.09
V["FY2025 at a derived $2.09 (without the tax reserve release)"] = (f, engine0, B)
# 4. FY2022 excluded as distorted (the Xilinx amortization read as a one-off with the acquisition costs)
f = copy.deepcopy(facts0)
f["prints"][P["Q4 2022"]]["fy_actual"].update(eps_normalized=None, excluded_note="SENS")
for v in f["history_vintages"]:
    if "2022" in v["eps_normalized"]:
        v["eps_normalized"].pop("2022")
        v["eps_excluded"]["2022"] = "SENS"
V["FY2022 excluded (the Xilinx amortization a one-off)"] = (f, engine0, B)
# 5. the preliminary Q3 2022 revenue not read as a guide
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["doc"] != "8-K of 2022-10-06"]
V["the preliminary Q3 2022 revenue unused"] = (f, engine0, B)
# 6. no numeric guide (the latest quarter's revenue growth on every date)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["published"] < "2022-01-01"]
V["no numeric guide in 2022-2026"] = (f, engine0, B)
# 7. the fiscal-year revenue guides as BASE where one is in numbers (2022)
mod7 = variant_module("    if qg:\n        g = qg[-1]\n        fwd = list(g[\"yoy_pct\"])",
                      "    _fyg = [x for x in facts.get('guides', []) if x['published'] <= as_of and (x.get('fy_revenue') or {}).get('fy') == cur_fy and x['fy_revenue'].get('growth_pct')]\n"
                      "    if qg:\n        g = qg[-1]\n        fwd = list(_fyg[-1]['fy_revenue']['growth_pct']) if _fyg else list(g[\"yoy_pct\"])")
V["the fiscal-year revenue guides as BASE"] = (facts0, engine0, mod7)
# 6. a five-year P/E window
mod6 = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and',
                      '    window = [d for d in days if d > minus_years(as_of, 5) and')
V["a five-year P/E window"] = (facts0, engine0, mod6)
# 7./8. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-76.0", "-2830.0", "89.0", "220.0", "-8630.0")), ("XBULL", ("63.0", "1460.0", "-57.0", "-72.0", "3880.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])',
                         'float(LATEST["inventory_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    try:
        r = classify_all(f, e, "v", m)
    except (AssertionError, SystemExit) as x:
        print(f"{name}: cannot build ({x})", flush=True)
        continue
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
