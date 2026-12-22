#!/usr/bin/env python3
"""How far each WM 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/wm/sens_wm_1821.py <scratch-out>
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
json.dump(base, open(os.path.join(OUT, "main_wm_1821.json"), "w"), indent=0)
V = {}
GAAP = {"2017": 4.41, "2018": 4.45, "2019": 3.91, "2020": 3.52}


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



# 1. FY2017-FY2020 at GAAP instead of the company's adjusted figures (the guides stay as published)
V["FY2017-FY2020 at GAAP ($4.41, $4.45, $3.91, $3.52)"] = (gaap(GAAP), engine0, B)
# 2. FY2017 at GAAP alone ($4.41 with the Tax Act's $529M benefit)
V["FY2017 at GAAP alone ($4.41)"] = (gaap({"2017": 4.41}), engine0, B)
# 3. the ERP system costs read as recurring: FY2019 and FY2020 with them left in (derived: $8M and $19M after tax over 427.5M and
#    425.1M diluted shares, $4.38 and $3.99)
f = gaap({"2019": round(4.40 - 8 / 427.5, 2), "2020": round(4.03 - 19 / 425.1, 2)})
for p in f["prints"]:
    a_ = p.get("fy_actual")
    if a_ and a_["fy"] == 2020:
        a_["eps"] = round(4.03 - 19 / 425.1, 2)
V["the ERP costs left in (FY2019 $4.38, FY2020 $3.99, derived)"] = (f, engine0, B)
# 4. FY2017 without the equity-based compensation tax benefit's adjustment (derived: $3.22 + $32M / 441.9M = $3.29)
V["FY2017's equity compensation tax benefit left in ($3.29, derived)"] = (gaap({"2017": round(3.22 + 32 / 441.9, 2)}), engine0, B)
# 5. the revenue guides not used: BASE on the latest quarter's revenues
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if "rev_growth_guide" not in g]
V["no revenue guide used (BASE on the latest quarter)"] = (f, engine0, B)
# 6. the Q2 2020 FY2020 range not used (it excludes Advanced Disposal's post-closing contributions)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (g.get("rev_growth_guide") and g["fy"] == 2020)]
V["the Q2 2020 FY2020 revenue range not used"] = (f, engine0, B)
# 7. the Q1 2018 yield: the 10-Q's figure never used (the headline throughout)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p.get("yield_later"):
        p["yield_later"]["published"] = "2099-01-01"
V["the Q1 2018 10-Q yield not used"] = (f, engine0, B)
# 8. the yield on related business revenues (the releases' headline)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    r = p["raw"]
    if "cd_yield_m" in r:
        p["yield_pct"] = r["yield_pct"] = r["cd_yield_related_pct"]
        del r["cd_yield_m"]
        r.pop("yield_base_m", None), r.pop("divested_m", None)
    p.pop("yield_later", None)
    if r.pop("yield_related_only", None):
        pass
V["the yield on related business revenues (all prints from Q4 2009)"] = (f, engine0, variant_module(
    '    if r.get("yield_related_only"):', '    if False:'))
# 9. BASE on the latest quarter's yield plus volume instead of revenues (where no revenue guide)
mod = variant_module('        fwd = [latest["sales_pct"]] * 2\n', '        fwd = [round(latest["yield_pct"] + latest["vol_pct"], 1)] * 2\n')
V["BASE on the latest quarter's yield plus volume instead of revenues"] = (facts0, engine0, mod)
# 10. no EPS guide: the last full year's EPS stands
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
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
