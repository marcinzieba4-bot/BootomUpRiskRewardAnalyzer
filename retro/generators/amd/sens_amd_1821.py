#!/usr/bin/env python3
"""How far each AMD 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/amd/sens_amd_1821.py <scratch-out>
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
json.dump(base, open(os.path.join(OUT, "main_amd_1821.json"), "w"), indent=0)
V = {}
P = {p["quarter"]: i for i, p in enumerate(facts0["prints"])}
VD = {v["fy_label"]: i for i, v in enumerate(facts0["history_vintages"])}
# 1. FY2020 excluded by the mirror test on its tax benefit alone (the debt loss read as recurring: $1,287M of benefits against
#    $1,203M), from the Q4 2020 print and in the FY2020 10-K vintage
f = copy.deepcopy(facts0)
fa = f["prints"][P["Q4 2020"]]["fy_actual"]
fa.update(eps_normalized=None, excluded_note="PLANTED-SENS: FY2020 excluded")
v = f["history_vintages"][VD["FY20"]]
v["eps_excluded"]["2020"] = "SENS"
v["eps_normalized"].pop("2020")
V["FY2020 excluded on its tax benefit alone"] = (f, engine0, B)
# 2. FY2020 at GAAP less the release's stated $1.07 of the valuation allowance release ($0.99, a derived figure)
f = copy.deepcopy(facts0)
f["prints"][P["Q4 2020"]]["fy_actual"]["eps_normalized"] = 0.99
f["history_vintages"][VD["FY20"]]["eps_normalized"]["2020"] = 0.99
V["FY2020 at a derived $0.99"] = (f, engine0, B)
# 3. FY2017 excluded as distorted (the THATIC licensing gain, $52M, read as a listed one-off: the mirror test met), so FY11's $0.67
#    anchors 2018
f = copy.deepcopy(facts0)
f["prints"][P["Q4 2017"]]["fy_actual"].update(eps_normalized=None, excluded_note="SENS")
v = f["history_vintages"][VD["FY17"]]
v["eps_normalized"].pop("2017")
v["eps_excluded"]["2017"] = "SENS"
V["FY2017 excluded (the licensing gain a one-off)"] = (f, engine0, B)
# 4. FY2017 restated only from the FY2018 10-K (the Q4 2018 release's prior-year column not read as a restatement)
f = copy.deepcopy(facts0)
f["prints"][P["Q4 2018"]]["fy_actual"].pop("restates")
V["FY2017 restated only from the FY2018 10-K"] = (f, engine0, B)
# 5. the 2018 guides against the year-ago quarters on ASC 606 (the year-ago columns of the 2018 releases), not as first published
f = copy.deepcopy(facts0)
ya606 = {"Q1 2017": f["prints"][P["Q1 2018"]]["raw"]["sales_prior_m"], "Q2 2017": f["prints"][P["Q2 2018"]]["raw"]["sales_prior_m"],
         "Q3 2017": f["prints"][P["Q3 2018"]]["raw"]["sales_prior_m"], "Q4 2017": f["prints"][P["Q4 2018"]]["raw"]["sales_prior_m"]}
for g in f["guides"]:
    if g["published"] >= "2018-01-01" and g["prior_label"] in ya606:
        g["prior_sales_m"] = ya606[g["prior_label"]]
        g["yoy_pct"] = [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in g["level_m"]]
V["the 2018 guides on the ASC 606 year-ago quarters"] = (f, engine0, B)
# 6. no numeric guide (the latest quarter's revenue growth on every date)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["published"] < "2018-01-01"]
V["no numeric guide in 2018-2021"] = (f, engine0, B)
# 7. the fiscal-year revenue growth guides as BASE where one is in numbers (in place of the next quarter's)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if (g.get("fy_revenue") or {}).get("growth_pct"):
        pass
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
