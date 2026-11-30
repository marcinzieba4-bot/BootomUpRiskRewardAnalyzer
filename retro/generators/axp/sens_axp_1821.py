#!/usr/bin/env python3
"""How far each AXP 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/axp/sens_axp_1821.py <scratch-out> [<part of a variant's name>]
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
NEW = "2018-01-01"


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


def set_year(f, y, val_fn):
    """Set year y's EPS in every 2018-2021 vintage and Q4 print (its own full year or the year it restates); val_fn(published) gives
    the value from that fact's date."""
    for v in f["history_vintages"]:
        if v["published"] >= NEW and y in v["eps_normalized"]:
            v["eps_normalized"][y] = val_fn(v["published"])
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and p["published"] >= NEW:
            if str(a["fy"]) == y:
                a["eps_normalized"] = val_fn(p["published"])
            if y in a.get("restates", {}):
                a["restates"][y]["eps"] = val_fn(p["published"])
    return f


# 1. FY2017 at GAAP ($2.97 to the FY2018 10-K's restatement, $2.99 from the Q4 2018 release on) instead of $5.87 without the Tax Act
g17 = lambda d: 2.97 if d < "2019-01-18" else 2.99
V["FY2017 at GAAP ($2.97, then $2.99)"] = (set_year(copy.deepcopy(facts0), "2017", g17), engine0, B)
# 2. FY2018 at GAAP $7.91 throughout (the Q4 2019 release's $7.33 unused)
V["FY2018 at GAAP $7.91 throughout"] = (set_year(copy.deepcopy(facts0), "2018", lambda d: 7.91), engine0, B)
# 3. FY2019 at GAAP $7.99
V["FY2019 at GAAP $7.99"] = (set_year(copy.deepcopy(facts0), "2019", lambda d: 7.99), engine0, B)
# 4. all three at GAAP
f = copy.deepcopy(facts0)
for y, fn in (("2017", g17), ("2018", lambda d: 7.91), ("2019", lambda d: 7.99)):
    set_year(f, y, fn)
V["FY2017-FY2019 at GAAP"] = (f, engine0, B)
# 5. no revenue guide (BASE the latest quarter on every date)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["kind"] not in ("rev_growth", "q_rev_growth")]
V["no revenue guide (the latest quarter's growth)"] = (f, engine0, B)
# 6. no EPS guide in 2018-2021 (the last full year stands on every date)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["published"] < NEW or g["kind"] in ("rev_growth", "q_rev_growth")]
V["no EPS guide (the last full year stands)"] = (f, engine0, B)
# 7. the Investor Update of 2020-03-17 not read (no withdrawal, no Q1 2020 revenue guide): the FY2020 ranges stand to the Q4 2020 print
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["published"] != "2020-03-17"]
V["the 2020-03-17 Investor Update not read (FY2020 ranges stand)"] = (f, engine0, B)
# 8. the FY2019 GAAP ranges where a release gives both ($7.64-8.14)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g.get("basis") and g["fy"] == 2019 and g["kind"] == "eps_range":
        g["eps_lo"], g["eps_hi"] = 7.64, 8.14
V["the FY2019 GAAP ranges"] = (f, engine0, B)
# 9. the 'at the high end' words read as the range's upper half (Q1 and Q2 2018: $7.10-7.30)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["fy"] == 2018 and g["published"] in ("2018-04-19", "2018-07-19"):
        g["eps_lo"] = 7.10
V["'at the high end' as the upper half ($7.10-7.30)"] = (f, engine0, B)
# 10. the revenue recognition 8-K of 2018-03-09 read as a vintage: 2016 and 2017 revenues as its restated quarters sum ($35.437B,
#     $36.877B) from 2018-03-09 until the Q4 2018 release and the FY2018 10-K
f = copy.deepcopy(facts0)
v17 = [v for v in f["history_vintages"] if v["fy_label"] == "FY17"][0]
v606 = copy.deepcopy(v17)
v606["published"] = "2018-03-09"
v606["revenue_usd_b"].update({"2016": 35.437, "2017": 36.877})
f["history_vintages"].insert(f["history_vintages"].index(v17) + 1, v606)
V["the 2018-03-09 recast read as a vintage"] = (f, engine0, B)
# 11. the Q4 prints' full years not read before their 10-Ks (the rollover rule off)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["published"] >= NEW:
        p.pop("fy_actual", None)
V["no Q4 full year before the 10-K"] = (f, engine0, B)
# 12. the Q4 prints' republished prior years not applied
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if "fy_actual" in p and p["published"] >= NEW:
        p["fy_actual"]["restates"] = {}
V["no restatement from the Q4 releases"] = (f, engine0, B)
# 13. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 14. BASE on the latest quarter's billed business growth where no revenue guide stands
mod = variant_module('    fwd = [latest["sales_pct"]] * 2\n', '    fwd = [latest["billed_pct"]] * 2\n')
V["BASE on billed business growth (no guide)"] = (facts0, engine0, mod)
# 15. no net buyback in BASE
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 1000.0 for y in v["diluted_shares_m"]}
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["diluted_shares_m"] = 1000.0
        for rs in p["fy_actual"].get("restates", {}).values():
            rs["diluted_shares_m"] = 1000.0
V["no net buyback in BASE"] = (f, engine0, B)
# 18. FY2020 excluded as a distorted latest year (no rule reads it so: the reserve builds are a lender's recurring credit cost and no
#     filing prints the year without them; this shows what the 2021 dates rest on): FY19's $8.20 stands from the Q4 2020 print
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q4 2020":
        p.pop("fy_actual")
for v in f["history_vintages"]:
    if "2020" in v["eps_normalized"]:
        v["eps_excluded"] = {"2020": "VARIANT: excluded as distorted"}
        del v["eps_normalized"]["2020"]
V["FY2020 excluded as a distorted latest year"] = (f, engine0, B)
# 16./17. every data signal at its BEAR or XBULL value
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
    if len(sys.argv) > 2 and sys.argv[2] not in name:
        continue
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
