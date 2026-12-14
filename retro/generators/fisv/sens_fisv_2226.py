#!/usr/bin/env python3
"""How far each FISV 2022-2026 judgement call moves the classes: rebuild the 258 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/fisv/sens_fisv_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_fisv as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("FISV"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-11", sorted(raw), facts0["prints"])
assert len(dates) == 258
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_fisv with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_fisv_variant")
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
json.dump(base, open(os.path.join(OUT, "main_fisv_2226.json"), "w"), indent=0)
V = {}
NEW = lambda x: x["published"] >= "2021-12-19"
# 1. the adjusted EPS ranges used as guides (their midpoints), against the GAAP history (the 2008 decision)
f = copy.deepcopy(facts0)
for g in f["adj_eps_guides"]:
    f["eps_guides"].append({"fy": g["fy"], "published": g["published"], "source": g["source"], "doc": g["doc"], "kind": "range",
                            "eps_guide": g["eps_adj"], "quote": g["quote"].replace("$", ""), "basis": g["adj_why"]})
f["eps_guides"].sort(key=lambda g: g["published"])
f["guide_words"] = [w for w in f["guide_words"] if w["about"] != "eps"]
V["the adjusted EPS ranges used as guides"] = (f, engine0, B)
# 2. FY2021-FY2025 without their listed one-offs (GAAP plus the Q4 releases' net per-share items: derived figures no filing publishes)
EX = {"2021": 3.25, "2022": 4.31, "2023": 5.26, "2024": 6.72, "2025": 6.75}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, e in EX.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = v["eps_gaap"][y] = e
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and str(a["fy"]) in EX:
        a["eps"] = EX[str(a["fy"])]
for r in f["restatements"]:
    for y in list(r["eps"]):
        if y in EX:
            r["eps"][y] = EX[y]
V["FY2021-FY2025 without their listed one-offs (derived)"] = (f, engine0, B)
# 3. the Q3 2026 goodwill impairment left out of the print's operating and pre-tax income (the margins and EPS growth re-derived)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q3 2026":
        r = p["raw"]
        r["oi_m"] += 6452.0
        r["pti_m"] += 6452.0
        r["eps_q"] = round(r["eps_q"] + 12.04, 2)
        mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
        p.update(opm=mg(r["oi_m"], r["rev_m"]), opm_bp=round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
                 ptm=mg(r["pti_m"], r["rev_m"]), ptm_bp=round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
                 eps_q=r["eps_q"], eps_pct=round((r["eps_q"] - r["eps_q_prior"]) / abs(r["eps_q_prior"]) * 100 + 0.0, 1))
V["the Q3 2026 goodwill impairment left out of the print"] = (f, engine0, B)
# 4. no organic growth guide: BASE the latest quarter's organic growth as stated
f = copy.deepcopy(facts0)
f["rev_guides"] = [g for g in f["rev_guides"] if not NEW(g)]
V["no organic growth guide (the latest quarter's organic growth)"] = (f, engine0, B)
# 5. BASE on the latest quarter's total revenue growth as reported, no guide
f = copy.deepcopy(facts0)
f["rev_guides"] = [g for g in f["rev_guides"] if not NEW(g)]
mod = variant_module('        fwd = [latest["internal_pct"]] * 2\n', '        fwd = [latest["sales_pct"]] * 2\n')
V["BASE on reported revenue growth (no guide)"] = (f, engine0, mod)
# 6. the investor conference 8-K's preliminary 2024 guide and the 2026-06-15 reaffirmation unused
f = copy.deepcopy(facts0)
f["rev_guides"] = [g for g in f["rev_guides"] if g["published"] not in ("2023-11-15", "2026-06-15")]
V["the 2023-11-15 preliminary guide and the 2026-06-15 reaffirmation unused"] = (f, engine0, B)
# 7. OFFSHORE still acknowledged after the FY2021 10-K (the FY2020 10-K's Infosys words carried)
f = copy.deepcopy(facts0)
inf = next(v["offshore"] for v in f["history_vintages"] if v["published"] == "2021-02-26")
for v in f["history_vintages"]:
    if v["published"] > "2021-12-31":
        v["offshore"] = copy.deepcopy(inf)
V["OFFSHORE still acknowledged (the Infosys words carried)"] = (f, engine0, B)
# 8. CRYPTO not acknowledged on the FY2025 10-K (no factor pair)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v.pop("crypto", None)
V["CRYPTO not acknowledged"] = (f, engine0, B)
# 9. GENAI acknowledged from the FY2023 10-K with a net-zero factor pair (the engine's theme factors, as OFFSHORE's)
e = engine0.replace("] + [tuple(f) for f in THEME_FACTORS]",
                    "] + [tuple(f) for f in THEME_FACTORS] + ([('AI: own tools', 0.2, 0.1), ('AI: competitors', -0.2, 0.1)] "
                    "if AS_OF >= '2024-02-22' else [])")
assert e != engine0
V["GENAI acknowledged from the FY2023 10-K (a net-zero pair)"] = (facts0, e, B)
# 10. no buyback term
e = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0",
                    "BUYBACK           = 0.0")
assert e != engine0
V["no buyback term"] = (facts0, e, B)
# 11. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"] and fiscal_year(d) >= min(eps_hist)]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"] and fiscal_year(d) >= min(eps_hist)]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 12./13. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-7.0", "-38.0", "2.0", "-390.0", "-940.0")), ("XBULL", ("23.0", "51.0", "28.0", "130.0", "300.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["ps_pct"])', '_f(LATEST["eps_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["ptm_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
