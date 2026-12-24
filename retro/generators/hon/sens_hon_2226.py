#!/usr/bin/env python3
"""How far each HON 2022-2026 judgement call moves the classes: rebuild the 256 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/hon/sens_hon_2226.py <scratch-out>

The alternative figures are the filings' own, as gen_hon_2226.py reads or asserts them: GAAP diluted EPS (2021 $7.91, 2022 $7.27, 2023
$8.47, and 2023 $7.36 from continuing operations in the FY2025 10-K); the company's amended adjusted EPS, which also removes the
amortization of acquired intangibles (2024 $9.89, then $8.73 from continuing operations; 2025 $9.78) and its adjusted ranges (the
tables' 'Adjusted Earnings Per Share' rows); FY2025 Honeywell Technologies net sales of $19.945B (the Q2 2026 release's table).
"""
import contextlib, copy, io, json, os, runpy, shutil, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_hon as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw0, spx = load_series("HON"), load_series("^GSPC")
dates = weekly_dates("2022-01-01", "2026-11-27", sorted(raw0), facts0["prints"])
assert len(dates) == 256
tax = T.load_taxonomy()
NEWV = [i for i, v in enumerate(facts0["history_vintages"]) if v["published"] >= "2022-01-01"]
assert len(NEWV) == 5
NEWG = [i for i, g in enumerate(facts0["guides"]) if g["published"] >= "2022-01-01"]


def classify_all(facts, engine, tag, raw_for=lambda d: raw0):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, raw_for(d), spx, engine, out)
        mp = os.path.join(out, d, "model.py")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(mp, run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def diff(a, b):
    mv = {}
    for d in dates:
        if a[d][0] != b[d][0]:
            k = f"{a[d][0]}->{b[d][0]}"
            mv[k] = mv.get(k, 0) + 1
    ch = [d for d in dates if a[d][0] != b[d][0]]
    return len(ch), sum(a[d][1] != b[d][1] for d in dates), mv, (ch[0], ch[-1]) if ch else None


def sig_engine(repl):
    """the engine with signal values replaced in the SIGNALS block (key -> replacement expression)"""
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in repl.items():
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    return e[:i0] + blk + e[i1:]


def set_year(f, y, val, also_q4=True):
    for i in NEWV:
        v = f["history_vintages"][i]
        if str(y) in v["eps_normalized"]:
            v["eps_normalized"][str(y)] = val(v) if callable(val) else val
    if also_q4:
        for p in f["prints"]:
            if p.get("fy_actual", {}).get("fy") == y and p["published"] >= "2022-01-01":
                p["fy_actual"]["eps_normalized"] = val(None) if callable(val) else val


ADJ = {"Q2 2024 release": [10.05, 10.25], "Q3 2024 release": [10.15, 10.25], "Q4 2024 release": [10.10, 10.50],
       "Q1 2025 release": [10.20, 10.50], "Q2 2025 release": [10.45, 10.65], "Q3 2025 release": [10.60, 10.70],
       "Q4 2025 release": [10.35, 10.65], "Q1 2026 release": [10.35, 10.65], "Q2 2026 release": [8.05, 8.35],
       "Q3 2026 release": [8.40, 8.45], "8-K of 2024-06-03": [10.15, 10.45]}
for g in facts0["guides"]:              # the adjusted ranges above are the tables' own rows, quoted in each GAAP guide's note
    if g["doc"] in ADJ and g["doc"] != "8-K of 2024-06-03":
        assert f"${ADJ[g['doc']][0]:.2f} - ${ADJ[g['doc']][1]:.2f}" in g["eps_guide_note"], g["doc"]
V = {}
# 1. the company's amended adjusted EPS from FY2024 (the amortization of acquired intangibles read as a one-off) and its adjusted ranges
f = copy.deepcopy(facts0)
set_year(f, 2024, lambda v: 9.89 if v is None or v["published"] < "2026-02-17" else 8.73)
set_year(f, 2025, 9.78)
for p in f["prints"]:
    if p["quarter"] == "Q4 2025":
        p["fy_actual"]["restates"]["2024"]["eps"] = 8.73
for g in f["guides"]:
    if g["doc"] in ADJ:
        g["eps_guide"] = ADJ[g["doc"]]
V["the company's amended adjusted EPS and ranges from FY2024 (amortization read as a one-off)"] = (f, engine0)
# 2. GAAP throughout 2021-2023 (the MTM adjustment and the listed items as recurring); the adjusted guides to Q1 2024 display only
f = copy.deepcopy(facts0)
set_year(f, 2021, 7.91)
set_year(f, 2022, 7.27)
set_year(f, 2023, lambda v: 7.36 if v is not None and v["published"] >= "2026-02-17" else 8.47)
for g in f["guides"]:
    if g["published"] >= "2022-01-01" and g["published"] < "2024-07-25":
        g["eps_guide"] = None
V["GAAP for FY2021-FY2023 too (the MTM adjustment and listed items as recurring), the adjusted guides to Q1 2024 unused"] = (f, engine0)
# 3. the Q2 and Q3 2026 guides at the adjusted ranges (the Quantinuum gain out), the rest unchanged
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["doc"] in ("Q2 2026 release", "Q3 2026 release"):
        g["eps_guide"] = ADJ[g["doc"]]
V["the Q2-Q3 2026 EPS guides at the adjusted ranges ($8.05-8.35, $8.40-8.45), not the GAAP ones with the Quantinuum gain"] = (f, engine0)
# 4. the Q2 and Q3 2026 guides unused (FY25's EPS stands)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["doc"] in ("Q2 2026 release", "Q3 2026 release"):
        g["eps_guide"] = None
V["the Q2-Q3 2026 EPS guides unused (FY25's EPS stands)"] = (f, engine0)
# 5. the Q2-Q3 2026 sales guides read on Honeywell Technologies' FY2025 $19.945B (the Q2 2026 release), not FY25's $37.442B
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["doc"] in ("Q2 2026 release", "Q3 2026 release"):
        g["rev_guide_usd_b"] = [round(x * 37.442 / 19.945, 4) for x in g["rev_guide_usd_b"]]
V["the Q2-Q3 2026 sales guides on Honeywell Technologies' FY2025 $19.945B (Aerospace out of the base)"] = (f, engine0)
# 6. no EPS guide used
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g["eps_guide"] = None
V["no EPS guide used: the last full year's EPS"] = (f, engine0)
# 7. BASE on the latest quarter's sales growth
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g["rev_guide_usd_b"] = None
V["BASE on the latest quarter's sales growth, not the fiscal-year sales guide"] = (f, engine0)
# 8. no guided margin step; the step as the level against the vintage's margin (not the table's stated expansion)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("seg_margin_guide", None)
    g.pop("seg_margin_step_bp", None)
V["no guided margin step"] = (f, engine0)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("seg_margin_step_bp", None)
V["the guided step as the guide's level against the vintage's segment margin, not the table's stated expansion"] = (f, engine0)
# 9. the Automation and Control signal n/r from Q1 2024 (no successor read)
e = sig_engine({'_f(LATEST["acs_pct"])': '(None if int(LATEST["quarter"][-4:]) >= 2024 else _f(LATEST["acs_pct"]))'})
V["the Automation and Control signal n/r from Q1 2024 (no successor read)"] = (facts0, e)
# 10./11. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-17.0", "-13.0", "-16.0", "-650.0", "-2280.0")), ("XBULL", ("18.0", "21.0", "13.0", "150.0", "1130.0"))):
    keys = ('_f(LATEST["aero_pct"])', '_f(LATEST["acs_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["segm_bp"])',
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["ptm_bp"])')
    V[f"every data signal at its {lab} value"] = (facts0, sig_engine(dict(zip(keys, vals))))
B_minus = B.minus_years

base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
by_year = {}
for d in dates:
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("by year:", by_year, flush=True)
json.dump(base, open(os.path.join(OUT, "main_hon_2226.json"), "w"), indent=0)
for name, (f, e) in V.items():
    r = classify_all(f, e, "v")
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
# the two spin-offs priced on Yahoo's adjusted series (the distributions read as splits: the drops taken out of the window's earlier
# days, the realized volatility and the 52-week range), for the dates from each spin-off
FAC = {"2025-10-30": 1.061, "2026-06-29": 1.907}


def raw_split(d):
    r = dict(raw0)
    for eff, k in FAC.items():
        if d >= eff:
            r = {x: (tuple(v / k for v in hlc) if x < eff else hlc) for x, hlc in r.items()}
    return r


r = classify_all(facts0, engine0, "v", raw_for=raw_split)
c, t, mv, span = diff(base, r)
print(f"the Solstice and Aerospace spin-offs priced as splits (Yahoo's adjusted series): {c} classes, {t} tiers {mv} {span or ''}", flush=True)
# a five-year P/E window (the builder's ten-year cap at five), the facts unchanged
B.minus_years = lambda d, n: B_minus(d, 5 if n == 10 else n)
r = classify_all(facts0, engine0, "v")
B.minus_years = B_minus
c, t, mv, span = diff(base, r)
print(f"a five-year P/E window: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
