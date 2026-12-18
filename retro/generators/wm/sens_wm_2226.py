#!/usr/bin/env python3
"""How far each WM 2022-2026 judgement call moves the classes: rebuild the 256 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/wm/sens_wm_2226.py <scratch-out>
"""
import contextlib, copy, io, json, math, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_wm as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("WM"), load_series("^GSPC")
dates = weekly_dates("2022-01-01", "2026-11-27", sorted(raw), facts0["prints"])
assert len(dates) == 256
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_wm with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_wm_variant")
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
json.dump(base, open(os.path.join(OUT, "main_wm_2226.json"), "w"), indent=0)
V = {}
GAAP = {"2021": 4.29, "2022": 5.39, "2023": 5.66, "2024": 6.81, "2025": 6.70}


def gaap(years, exclude=()):
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        v["eps_normalized"].update({k: x for k, x in years.items() if k in v["eps_normalized"]})
        for k in exclude:
            if k in v["eps_normalized"]:
                del v["eps_normalized"][k]
                v["eps_excluded"] = {**v.get("eps_excluded", {}), k: "excluded (sensitivity only)"}
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in years:
            a["eps"] = a["eps_gaap"]
    return f


def without_guide(doc, fy):
    f = copy.deepcopy(facts0)
    n = len(f["eps_guides"])
    f["eps_guides"] = [g for g in f["eps_guides"] if not (g["fy"] == fy and g["doc"] == doc)]
    assert len(f["eps_guides"]) == n - 1
    return f


def with_guide(quarter, fy, lo, hi):
    f = copy.deepcopy(facts0)
    p = next(x for x in f["prints"] if x["quarter"] == quarter)
    f["eps_guides"].append({"fy": fy, "published": p["published"], "source": p["source"], "doc": f"{quarter} release",
                            "eps_guide": [lo, hi], "quote": "derived (sensitivity only)"})
    f["eps_guides"].sort(key=lambda g: (g["published"], g["fy"]))
    return f



# 1. FY2021-FY2025 at GAAP instead of the company's adjusted figures
V["FY2021-FY2025 at GAAP ($4.29, $5.39, $5.66, $6.81, $6.70)"] = (gaap(GAAP), engine0, B)
# 2. the Stericycle transaction and integration costs left in (derived: $132M and $106M after tax over 403.4M and 404.2M diluted
#    shares: FY2024 $6.90, FY2025 $7.24)
d24, d25 = round(7.23 - 132 / 403.4, 2), round(7.50 - 106 / 404.2, 2)
f = gaap({"2024": d24, "2025": d25})
for p in f["prints"]:
    a_ = p.get("fy_actual")
    if a_ and a_["fy"] in (2024, 2025):
        a_["eps"] = {2024: d24, 2025: d25}[a_["fy"]]
V[f"the Stericycle costs left in (FY2024 ${d24}, FY2025 ${d25}, derived)"] = (f, engine0, B)
# 3. the collective bargaining agreement costs left in (derived: $6M and $1M after tax: FY2023 $6.18, FY2024 $7.23)
c23, c24 = round(6.19 - 6 / 406.9, 2), round(7.23 - 1 / 403.4, 2)
f = gaap({"2023": c23, "2024": c24})
for p in f["prints"]:
    a_ = p.get("fy_actual")
    if a_ and a_["fy"] in (2023, 2024):
        a_["eps"] = {2023: c23, 2024: c24}[a_["fy"]]
V[f"the collective bargaining costs left in (FY2023 ${c23}, FY2024 ${c24}, derived)"] = (f, engine0, B)
# 4. the revenue guides not used: BASE on the latest quarter's revenues
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not ("rev_growth_guide" in g and g["published"] >= "2022-01-01")]
V["no 2022-2026 revenue guide used (BASE on the latest quarter)"] = (f, engine0, B)
# 5. the FY2025 revenue guides at the Q4 2024 release's organic growth (5.7%: Stericycle's 10.7% acquisition growth out)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g.get("rev_growth_guide") and g["fy"] == 2025:
        g["rev_growth_guide"] = [5.7, 5.7]
        g.pop("rev_guide_usd_b"), g.pop("rev_base_usd_b")
V["the FY2025 revenue guides at the stated organic 5.7% (Stericycle out)"] = (f, engine0, B)
# 6. a figure stated alone ('approximately 10%', 'about 6%', 'approximately $25.275 billion') read as words: the earlier range stands
f = copy.deepcopy(facts0)
n0 = len(f["guides"])
f["guides"] = [g for g in f["guides"] if not (g.get("rev_growth_guide") and g["published"] >= "2022-01-01"
                                              and g["rev_growth_guide"][0] == g["rev_growth_guide"][1])]
assert len(f["guides"]) == n0 - 3
V["the three point revenue guides read as words"] = (f, engine0, B)
# 7. a Q4 print's full year not used: the print waits for its 10-K (its release's guides and dividend keep their dates)
f = copy.deepcopy(facts0)
tk = {int(v["fy_label"][2:]) + 2000: v["published"] for v in f["history_vintages"]}
for p in f["prints"]:
    if p.get("fy_actual") and p["published"] >= "2022-01-01":
        p["published"] = max(p["published"], tk[p["fy"]])
        del p["fy_actual"]
V["the Q4 prints' full years not used (each Q4 print waits for its 10-K)"] = (f, engine0, B)
# 8. the yield on related business revenues (the releases' headline)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    r = p["raw"]
    if "cd_yield_m" in r and p["published"] >= "2022-01-01":
        p["yield_pct"] = r["yield_pct"] = r["cd_yield_related_pct"]
        del r["cd_yield_m"]
        r.pop("yield_base_m", None), r.pop("divested_m", None)
V["the yield on related business revenues (the 2022-2026 prints)"] = (f, engine0, B)
# 9. BASE on the latest quarter's yield plus volume instead of revenues (where no revenue guide)
mod = variant_module('        fwd = [latest["sales_pct"]] * 2\n', '        fwd = [round(latest["yield_pct"] + latest["vol_pct"], 1)] * 2\n')
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not ("rev_growth_guide" in g and g["published"] >= "2022-01-01")]
V["no revenue guide and BASE on the latest quarter's yield plus volume"] = (f, engine0, mod)
# 10. no EPS guide is in force on any date, so the 'no EPS guide' variant is the main build (not run)
# 11. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 13./14. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("0.2", "-2.8", "-23.0", "-2710.0", "-2650.0")), ("XBULL", ("3.6", "3.0", "9.0", "540.0", "440.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["yield_pct"])', '_f(LATEST["vol_pct"])', '_f(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["opm_bp"])',
                         '_f(LATEST["ptm_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
