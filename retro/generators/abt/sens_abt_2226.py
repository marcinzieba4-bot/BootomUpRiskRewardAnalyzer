#!/usr/bin/env python3
"""How far each ABT 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/abt/sens_abt_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_abt as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ABT"), load_series("^GSPC")
dates = weekly_dates("2022-01-01", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_abt with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_abt_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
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
json.dump(base, open(os.path.join(OUT, "main_abt_2226.json"), "w"), indent=0)
V = {}
NEW = lambda x: x["published"] >= "2022-01-01"
V24 = next(v for v in facts0["history_vintages"] if v["fy_label"] == "FY24")
V25 = next(v for v in facts0["history_vintages"] if v["fy_label"] == "FY25")
NOCUT = ("        if y < max(reported(h)):\n            # (ABT 2018-2021)", "        if False:\n            # (ABT 2018-2021)")
# 1. 2024 kept at GAAP $7.64 (the mirror test not applied): the history from 2018 throughout
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["fy_label"] == "FY24":
        v["eps_normalized"]["2024"] = 7.64
        v.pop("eps_excluded", None)
    if v["fy_label"] == "FY25":
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            src_ = {**V24[k], **({"2024": 7.64} if k == "eps_normalized" else {})}
            v[k] = dict(sorted({**src_, **v[k]}.items()))
        v["eps_first_excluded"] = dict(V24["eps_first_excluded"]); v["pe_window_start"] = "2018-01-01"
for p in f["prints"]:
    if p.get("fy_actual", {}).get("excluded") and NEW(p):
        p["fy_actual"].pop("excluded")
V["2024 kept at GAAP $7.64"] = (f, engine0, B)
# 2. 2024 as a gap only (excluded with its own days, the history keeping 2018-2023 beside 2025)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["fy_label"] == "FY25":
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[k] = dict(sorted({**{y: x for y, x in V24[k].items() if k != "eps_normalized" or y != "2024"}, **v[k]}.items()))
        v["eps_excluded"] = dict(V24["eps_excluded"]); v["eps_first_excluded"] = dict(V24["eps_first_excluded"])
        v["pe_window_start"] = "2018-01-01"
V["2024 as a gap only"] = (f, engine0, variant_module(*NOCUT))
# 3. the adjusted basis (the company's EPS excluding specified items, each Q4 release's, and the adjusted ranges)
ADJ = {"2018": 2.88, "2019": 3.24, "2020": 3.65, "2021": 5.21, "2022": 5.34, "2023": 4.44, "2024": 4.67, "2025": 5.15}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v):
        if v["fy_label"] == "FY25":
            for k in ("revenue_usd_b", "diluted_shares_m"):
                v[k] = dict(sorted({**V24[k], **v[k]}.items()))
        v["eps_normalized"] = {y: ADJ[y] for y in v["revenue_usd_b"]}
        v.pop("eps_excluded", None)
        v["eps_first_excluded"] = dict(V24["eps_first_excluded"]); v["pe_window_start"] = "2018-01-01"
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and NEW(p):
        a["eps_normalized"] = ADJ[str(a["fy"])]
        a.pop("excluded", None)
for g in f["guides"]:
    if NEW(g) and g.get("eps_adj"):
        g["eps_guide"] = list(g["eps_adj"])
V["the adjusted basis (history and guides)"] = (f, engine0, B)
# 4. the adjusted ranges alone as current-year EPS (history GAAP)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g) and g.get("eps_adj"):
        g["eps_guide"] = list(g["eps_adj"])
V["adjusted guides as current-year EPS (history GAAP)"] = (f, engine0, B)
# 5. the 'at least' bounds read as points
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g) and g.get("eps_bound"):
        x = float(g["eps_bound"].split("at least $")[1][:4]); g["eps_guide"] = [x, x]
V["the 'at least' bounds as points"] = (f, engine0, B)
# 6. the ranges excluding COVID-19 testing sales as BASE fields (2024; Q2 2025's 7.5-8.0%)
XC = {"2024-01-24": [8.0, 10.0], "2024-04-17": [8.5, 10.0], "2024-07-18": [9.5, 10.0], "2024-10-16": [9.5, 10.0], "2025-07-17": [7.5, 8.0],
      "2025-10-15": [7.5, 8.0]}
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["published"] in XC and "Q" in g["doc"]:
        g["rev_guide"] = XC[g["published"]]; g["rev_quote"] = "control"
V["the ranges excluding COVID-19 tests as BASE"] = (f, engine0, B)
# 7. the 2026 comparable (pro forma) ranges as BASE fields
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g.get("rev_basis_end"):
        g.pop("rev_basis_end")
        g["rev_guide"] = [6.0, 6.0] if "approximately" in g["rev_text"] else [6.5, 7.5]; g["rev_quote"] = "control"
V["the 2026 comparable ranges as BASE"] = (f, engine0, B)
# 8. the 2026 comparable ranges ignored, the Q4 2025 organic range standing (no basis end)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("rev_basis_end", None)
V["the Q4 2025 organic range standing through 2026"] = (f, engine0, B)
# 9. the 2026 quarters' comparable growth as BASE's quarterly input
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["raw"].get("comparable_pct") is not None:
        p["raw"]["lc_stated_pct"] = p["lc_pct"] = p["raw"]["comparable_pct"]
V["the 2026 quarters at comparable growth"] = (f, engine0, B)
# 10. the organic sales guides unused
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g):
        g.pop("rev_guide", None)
V["the organic sales guides unused"] = (f, engine0, B)
mod = variant_module('    g_now = latest["lc_pct"]\n', '    g_now = latest["sales_pct"]\n')
V["BASE on reported sales growth (quarters)"] = (facts0, engine0, mod)
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10)', '    window = [d for d in days if d > minus_years(as_of, 5)')
V["a five-year P/E window"] = (facts0, engine0, mod)
for lab, vals in (("BEAR", ("-20.0", "-6.0", "-7.0", "-460.0", "-3260.0")), ("XBULL", ("17.0", "21.0", "18.0", "400.0", "920.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["us_pct"])', '_f(LATEST["intl_pct"])', 'float(LATEST["sales_pct"])',
                         'float(LATEST["gross_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
