#!/usr/bin/env python3
"""How far each AEP 2022-2026 judgement call moves the classes: rebuild the 258 dates of 2022-01-03 to 2026-12-11 with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/aep/sens_aep_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_aep as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AEP"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-11", sorted(raw), facts0["prints"])
assert len(dates) == 258
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_aep with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_aep_variant")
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
json.dump(base, open(os.path.join(OUT, "main_aep_2226.json"), "w"), indent=0)
V = {}
# the company's operating EPS for each year from 2014, as each Q4 release prints it (the release's headline row 'Operating (non-GAAP)'
# or 'Operating', the year column: the current year's column found by the GAAP row's quarter figure), read from the fact sheet's rows
OPER = {}
for p in facts0["prints"]:
    if p["q"] == 4 and p["fy"] >= 2014:
        nums = lambda r: [float(c.strip().replace(",", "").replace("(", "-").replace(")", "")) for c in r.split("|")[1:] if c.strip()]
        g, o = nums(p["rows"]["eps_gaap"]), nums(p["rows"]["eps_operating"])
        cur_first = g[0] == p["raw"]["eps_gaap_q"] and g[1] == p["raw"]["eps_gaap_q_prior"]
        assert cur_first or (g[1] == p["raw"]["eps_gaap_q"] and g[0] == p["raw"]["eps_gaap_q_prior"]), p["quarter"]
        OPER[str(p["fy"])] = o[3] if cur_first else o[4]
assert OPER == {"2014": 3.43, "2015": 3.69, "2016": 3.94, "2017": 3.68, "2018": 3.95, "2019": 4.24, "2020": 4.44, "2021": 4.74,
                "2022": 5.09, "2023": 5.25, "2024": 5.62, "2025": 5.97}, OPER
# 1. the mark-to-market line read as a one-off: operating EPS from 2014 (FY2016 not excluded) and every operating guide a field
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, e in OPER.items():
        if y in v.get("eps_gaap", {}) and v["published"] >= "2014-02-25":
            v["eps_normalized"][y] = e
    v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
    v.pop("eps_excluded", None)
for p in f["prints"]:
    if p.get("fy_actual") and str(p["fy"]) in OPER:
        p["fy_actual"]["eps_normalized"] = OPER[str(p["fy"])]
        p["fy_actual"].pop("excluded", None)
for g in f["eps_guides"]:
    g.pop("unused", None)
V["the MTM line as a one-off: operating EPS from 2014 and every operating guide a field"] = (f, engine0, B)
# 2. only the guides a field (the history GAAP): the operating ranges' midpoints as current-FY EPS
f = copy.deepcopy(facts0)
for g in f["eps_guides"]:
    if g["published"] >= "2022-01-01":
        g.pop("unused", None)
V["every 2022-2026 operating guide a field (history GAAP)"] = (f, engine0, B)
# 3. FY2016 kept at GAAP ($1.25): not excluded
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v.get("eps_excluded"):
        v["eps_normalized"]["2016"] = v["eps_gaap"]["2016"]
        v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
        v.pop("eps_excluded")
for p in f["prints"]:
    if p.get("fy_actual", {}).get("excluded"):
        p["fy_actual"].pop("excluded")
V["FY2016 kept at GAAP (not excluded)"] = (f, engine0, B)
# 4. ENERGY_TRANSITION kept on the watch list from the FY2023 10-K (the glossary's 'wholly-owned lignite mining subsidiary' as the
# reserves words, the greenhouse gas risk factor heading as the transition words)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2024-01-01":
        v["theme_reads"]["ENERGY_TRANSITION"] = "in scope: (variant) the glossary's lignite mining subsidiary"
        v["reserves_quote"] = "Dolet Hills Lignite Company, LLC, a wholly-owned lignite mining subsidiary of SWEPCo."
        v["transition_quote"] = "(variant) the greenhouse gas risk factor."
V["ENERGY_TRANSITION kept on the watch list from the FY2023 10-K"] = (f, engine0, B)
# 5b. FY2025 at the company's operating $5.97 (its FERC NOLC Order benefit and the other listed items out, the MTM line too), the rest
# GAAP: the 2026 dates' last full year
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2025" in v["eps_normalized"]:
        v["eps_normalized"]["2025"] = OPER["2025"]
V["FY2025 at the operating $5.97 (the FERC NOLC Order benefit out)"] = (f, engine0, B)
# 5. the release's revenue throughout (no statement used; to $0.1 billion to Q3 2024, in millions from Q4 2024)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p["stmt"]["published"] = "2099-01-01"
V["the release's revenue throughout (no statement)"] = (f, engine0, B)
# 7./8. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-27.0", "-5.0", "-62.0", "-1260.0", "-19.0")), ("XBULL", ("4.0", "5.0", "61.0", "600.0", "17.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["util_pct"])', '_f(LATEST["kwh_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 9. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
