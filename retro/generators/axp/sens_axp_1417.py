#!/usr/bin/env python3
"""How far each AXP 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/axp/sens_axp_1417.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_axp as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AXP"), load_series("^GSPC")
dates = weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_axp with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_axp_variant")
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
json.dump(base, open(os.path.join(OUT, "main_axp.json"), "w"), indent=0)
V = {}
# 1. FY2013, FY2015 and FY2016 at GAAP instead of the Q4 releases' figures excluding their listed one-offs (each, then all three)
GAAP = {"2013": 4.88, "2015": 5.05, "2016": 5.65}


def at_gaap(years):
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for y in years:
            if y in v["eps_normalized"] and v["published"] >= "2014-01-01":
                v["eps_normalized"][y] = GAAP[y]
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and p["published"] >= "2014-01-01":
            if str(a["fy"]) in years:
                a["eps_normalized"] = GAAP[str(a["fy"])]
            for y, rs in a.get("restates", {}).items():
                if y in years:
                    rs["eps"] = GAAP[y]
    return f


for ys in (["2013"], ["2015"], ["2016"], ["2013", "2015", "2016"]):
    V[f"FY{'/'.join(ys)} at GAAP"] = (at_gaap(ys), engine0, B)
# 2. FY2016 without the Costco portfolio gain as well (derived: $5.93 less $677M over 935M shares; no filing prints it)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2016" in v["eps_normalized"]:
        v["eps_normalized"]["2016"] = round(5.93 - 677 / 935, 2)
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and a["fy"] == 2016:
        a["eps_normalized"] = round(5.93 - 677 / 935, 2)
    if a and "2016" in a.get("restates", {}):
        a["restates"]["2016"]["eps"] = round(5.93 - 677 / 935, 2)
V["FY2016 also without the Costco gain (derived $5.21)"] = (f, engine0, B)
# 3. the FY2016 GAAP ranges where a release gives both (Q2 2016 $5.19-5.49, Q3 2016 $5.65-5.75)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g.get("basis"):
        g["eps_lo"], g["eps_hi"] = {"2016-07-21": (5.19, 5.49), "2016-10-20": (5.65, 5.75)}[g["published"]]
V["the FY2016 GAAP ranges"] = (f, engine0, B)
# 4. no EPS guide in 2014-2017 (the last full year stands on every date)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["published"] < "2014-01-01"]
V["no EPS guide (the last full year stands)"] = (f, engine0, B)
# 5. the Q4 prints' republished prior years not applied (the vintage's figures until the 10-K)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if "fy_actual" in p and p["published"] >= "2014-01-01":
        p["fy_actual"]["restates"] = {}
V["no restatement from the Q4 releases"] = (f, engine0, B)
# 6. the Q4 prints' full years not read before their 10-Ks (the rollover rule off)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["published"] >= "2014-01-01":
        p.pop("fy_actual", None)
V["no Q4 full year before the 10-K"] = (f, engine0, B)
# 7. Yahoo's prices before the Ameriprise spin-off as Yahoo adjusts them (the factor not undone)
f = copy.deepcopy(facts0)
f["distributions"] = []
V["the Ameriprise factor left in (Yahoo's adjusted prices)"] = (f, engine0, B)
# 8. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 9. BASE on the latest quarter's card billed business growth instead of revenue growth
mod = variant_module('    fwd = [latest["sales_pct"]] * 2\n', '    fwd = [latest["billed_pct"]] * 2\n')
V["BASE on the latest quarter's billed business growth"] = (facts0, engine0, mod)
# 10. no net buyback in BASE (a flat share history; no rule says so, it shows what BASE rests on)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 1000.0 for y in v["diluted_shares_m"]}
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["diluted_shares_m"] = 1000.0
        for rs in p["fy_actual"].get("restates", {}).values():
            rs["diluted_shares_m"] = 1000.0
V["no net buyback in BASE"] = (f, engine0, B)
# 11./12. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-18.0", "-12.0", "910.0", "14.0", "-1910.0")), ("XBULL", ("13.0", "18.0", "-290.0", "-10.0", "860.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["billed_pct"])', 'float(LATEST["credit_cost_bp"])',
                         'float(LATEST["expense_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
