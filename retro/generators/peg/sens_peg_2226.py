#!/usr/bin/env python3
"""How far each PEG 2022-2026 judgement call moves the classes: rebuild the 258 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/peg/sens_peg_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_peg as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("PEG"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-11", sorted(raw), facts0["prints"])
assert len(dates) == 258
tax = T.load_taxonomy()


def variant_module(old, new, more=()):
    """A copy of build_peg with one line of its source replaced (and any `more` (old, new) pairs; the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for o, n in more:
        assert src.count(o) == 1, o
        src = src.replace(o, n)
    assert src.count(old) == 1, old
    m = types.ModuleType("build_peg_variant")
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
json.dump(base, open(os.path.join(OUT, "main_peg_2226.json"), "w"), indent=0)
V = {}
# the company's operating EPS (without the NDT fund's and MTM results), each from the latest Q4 release that prints it: 2009-2020 as the
# 2018-2021 batch typed them, 2021-2025 from the Q4 2021-Q4 2025 releases' reconciliations (the fact sheet's fy_actual notes): a
# sensitivity only
OPS = {"2009": 3.09, "2010": 3.12, "2011": 2.74, "2012": 2.44, "2013": 2.58, "2014": 2.76, "2015": 2.91, "2016": 2.90,
       "2017": 2.93, "2018": 3.12, "2019": 3.28, "2020": 3.43, "2021": 3.65, "2022": 3.47, "2023": 3.48, "2024": 3.68, "2025": 4.05}
import re as _re
for p in facts0["prints"]:
    a = p.get("fy_actual")
    if a and a["fy"] >= 2021:
        assert float(_re.search(r"operating \$([\d.]+)", a["normalization_note"]).group(1)) == OPS[str(a["fy"])]


def unexclude(f, e21):
    """FY2021 at EPS e21 instead of a gap (each vintage and the Q4 2021 print's year)."""
    for v in f["history_vintages"]:
        if "2021" in v.get("eps_excluded", {}):
            v["eps_excluded"].pop("2021")
            if not v["eps_excluded"]:
                v.pop("eps_excluded")
            v["eps_normalized"]["2021"] = e21
            v["eps_published"]["2021"] = v["eps_gaap_published"]["2021"]
            v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == 2021:
            p["fy_actual"].pop("excluded")
            p["fy_actual"]["eps_normalized"] = e21


# 1. operating EPS throughout: the 2009-2025 history at the company's operating EPS (FY2021 $3.65 kept) and every operating guide a field
f = copy.deepcopy(facts0)
unexclude(f, 3.65)
for v in f["history_vintages"]:
    for y, e in OPS.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = e
for p in f["prints"]:
    if p.get("fy_actual", {}).get("fy", 0) >= 2009 and str(p["fy_actual"]["fy"]) in OPS:
        p["fy_actual"]["eps_normalized"] = OPS[str(p["fy_actual"]["fy"])]
for g in f["eps_guides"]:
    g.pop("basis_recurring", None)
V["operating EPS throughout (2009-2025 history, FY2021 kept, every guide)"] = (f, engine0, B)
# 2. the operating guides used as fields on their basis (the recurring-basis rule not applied), the history GAAP
f = copy.deepcopy(facts0)
for g in f["eps_guides"]:
    g.pop("basis_recurring", None)
V["the operating guides used as fields"] = (f, engine0, B)
# 3. FY2021 kept at the company's operating $3.65 (the Fossil impairment read as the year's one-off) instead of a gap
f = copy.deepcopy(facts0)
unexclude(f, 3.65)
V["FY2021 at the company's operating $3.65 instead of a gap"] = (f, engine0, B)
# 4. FY2022-FY2025 at the company's operating EPS (the NDT and MTM marks read as one-offs from 2022), FY2021 still a gap
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y in ("2022", "2023", "2024", "2025"):
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = OPS[y]
for p in f["prints"]:
    if p.get("fy_actual", {}).get("fy") in (2022, 2023, 2024, 2025):
        p["fy_actual"]["eps_normalized"] = OPS[str(p["fy_actual"]["fy"])]
V["FY2022-FY2025 at the company's operating EPS"] = (f, engine0, B)
# 5. the PSEG Power signal n/r from Q1 2022 (CFIO and PSEG Power & Other not read as its successor)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if "reads the" in p["seg_basis"]:
        p["power_pct"] = None
mod5 = variant_module('            "power_pct": g1(r["power_prior_m"], r["power_m"]), "pseg_pct": g1(r["pseg_prior_m"], r["pseg_m"]),',
                      '            "power_pct": None if "reads the" in p["seg_basis"] else g1(r["power_prior_m"], r["power_m"]), "pseg_pct": g1(r["pseg_prior_m"], r["pseg_m"]),',
                      [("PSEG Power earnings {latest['power_pct']:+.1f}%", "PSEG Power earnings {latest['power_pct']}%")])
V["the PSEG Power signal n/r from Q1 2022"] = (f, engine0, mod5)
# 6. the prints' EPS signal on operating EPS
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["eps_basis"] == "reported":
        r = p["raw"]
        p.update(eps_basis="operating", eps_q=r["eps_op_q"], eps_q_prior=r["eps_op_q_prior"], eps_pct=B.g1(r["eps_op_q_prior"], r["eps_op_q"]))
V["the prints' EPS signal on operating EPS"] = (f, engine0, B)
# 8./9. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-78.0", "-60.0", "-10.0", "-1740.0", "-105.0")), ("XBULL", ("22.0", "41.0", "35.0", "320.0", "92.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["power_pct"])', '_f(LATEST["pseg_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 10. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
