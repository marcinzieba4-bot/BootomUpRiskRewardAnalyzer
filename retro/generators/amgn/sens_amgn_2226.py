#!/usr/bin/env python3
"""How far each AMGN 2022-2026 judgement call moves the classes: rebuild the 256 dates of 2022-2026 (to 2026-11-27) with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/amgn/sens_amgn_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_amgn as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AMGN"), load_series("^GSPC")
dates = weekly_dates("2022-01-01", "2026-11-27", sorted(raw), facts0["prints"])
assert len(dates) == 256
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_amgn with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_amgn_variant")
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
json.dump(base, open(os.path.join(OUT, "main_amgn_2226.json"), "w"), indent=0)
V = {}
new = lambda x: x["published"] >= "2022-01-01"
# 1. the company's non-GAAP EPS guide midpoints as current-year EPS (history unchanged)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g.get("eps_adj") and new(g):
        g["eps_guide"] = list(g["eps_adj"])
V["non-GAAP EPS guides as current-year EPS"] = (f, engine0, B)
# 2. no dollar revenue range from 2022: BASE on the latest quarter's product sales growth as reported
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if new(g):
        g.pop("rev_guide_usd_b", None)
V["no dollar revenue range from 2022 (BASE on the quarter's growth)"] = (f, engine0, B)
# 3. FY2017 kept at GAAP $2.69 (not excluded as distorted by the 2017 Tax Act charge; it is in the ten years to FY2025)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q4 2017":
        p["fy_actual"]["eps_normalized"] = 2.69
        p["fy_actual"].pop("excluded_note")
for v in f["history_vintages"]:
    if "2017" in v.get("eps_excluded", {}):
        v["eps_normalized"] = dict(sorted({**v["eps_normalized"], "2017": v["eps_gaap"]["2017"]}.items()))
        v.pop("eps_excluded")
V["FY2017 kept at GAAP $2.69"] = (f, engine0, B)
# 4. FY2024 excluded as distorted (GAAP $7.56 with the Horizon amortization and its other items; kept, as no listed one-off reaches
#    half its net income): its own days out of the window and the history (as the latest year, then a gap)
f = copy.deepcopy(facts0)
note24 = "SENSITIVITY: FY2024 read as distorted"
for p in f["prints"]:
    if p["quarter"] == "Q4 2024":
        p["fy_actual"]["eps_normalized"] = None
        p["fy_actual"]["excluded_note"] = note24
for v in f["history_vintages"]:
    if "2024" in v["eps_normalized"]:
        v["eps_normalized"] = {k: x for k, x in v["eps_normalized"].items() if k != "2024"}
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2024": note24}
V["FY2024 excluded as distorted"] = (f, engine0, B)
# 5. the Q4 2022 to Q2 2023 guides without the pending Horizon acquisition read as void once it closed (2023-10-09 to the Q3 2023
#    print: no guide standing, the last full year's EPS and the latest quarter's growth)
f = copy.deepcopy(facts0)
f["guides"].append({"fy": 2023, "published": "2023-10-09", "source": "AM107", "doc": "8-K of 2023-10-06", "eps_guide": [-1.0, -1.0], "rev_withdrawn": "SENSITIVITY",
                    "note": "SENSITIVITY"})
f["guides"] = sorted(f["guides"], key=lambda g: g["published"])
V["the guides without Horizon read as void from its closing"] = (f, engine0, B)
# 6. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 9./10. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1.0", "-36.0", "-2.0", "-460.0", "-10630.0")), ("XBULL", ("44.0", "123.0", "51.0", "220.0", "5040.0"))):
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
