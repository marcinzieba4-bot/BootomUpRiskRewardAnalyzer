#!/usr/bin/env python3
"""How far each C 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/c/sens_c_1013.py <scratch-out>

The encodings tried are C's own (retro/README.md, "C 2010-2013"); copy the pattern, not the cases, for another ticker.
"""
import contextlib
import copy
import io
import json
import os
import runpy
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_c as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("C"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
CHECK0 = B.check_print
MINUS0 = B.minus_years


def classify_all(facts, engine, tag, check=True, window=10):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    B.check_print = CHECK0 if check else (lambda p, a: None)
    B.minus_years = (lambda d, n: MINUS0(d, window if n == 10 else n))
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, raw, spx, engine, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    B.check_print, B.minus_years = CHECK0, MINUS0
    return res


def diff(a, b):
    cls = sum(a[d][0] != b[d][0] for d in dates)
    tier = sum(a[d][1] != b[d][1] for d in dates)
    moves = {}
    for d in dates:
        if a[d][0] != b[d][0]:
            k = f"{a[d][0]}->{b[d][0]}"
            moves[k] = moves.get(k, 0) + 1
    return cls, tier, moves


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main.json"), "w"), indent=0)

variants = {}
# 1. FY2007 excluded as a distorted year (the 2008-2009 batch's largest call, which still sets the 2010 anchor): the Q4 2007 sub-prime
#    write-downs and credit costs read as listed one-offs; with FY2008 and FY2009 losses too, FY06's EPS stands until FY2010's
f = copy.deepcopy(facts0)
NOTE = "PLANTED-SENS: FY2007 read as distorted (the sub-prime write-downs and credit costs as one-offs)"
for v in f["history_vintages"]:
    if "2007" in v["eps_normalized"]:
        v["eps_normalized"].pop("2007")
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2007": NOTE}
for p in f["prints"]:
    if p["quarter"] == "Q4 2007":
        p["fy_actual"].update(eps_normalized=None, excluded_note=NOTE)
variants["FY2007 excluded (the 2008-2009 batch's call)"] = (f, engine0, True, 10)
# 2. FY2012 at a figure excluding the one-offs the Q4 2012 release lists (the minority investments' $2.9 billion after tax and the
#    $653 million of repositioning charges, less the $582 million tax benefit), derived: no filing prints it (its figures also remove
#    CVA/DVA), $7,360M + $2,971M over 3,015.5M diluted shares = $3.43, from the Q4 2012 release in every vintage that holds the year
f = copy.deepcopy(facts0)
D12 = round((7360 + 2900 + 653 - 582) / 3015.5, 2)
for v in f["history_vintages"]:
    if "2012" in v["eps_normalized"]:
        v["eps_normalized"]["2012"] = D12
for p in f["prints"]:
    if p["quarter"] == "Q4 2012":
        p["fy_actual"]["eps_normalized"] = D12
variants[f"FY2012 at a derived ${D12} without its listed one-offs"] = (f, engine0, False, 10)
# 3. the 8-K of 2012-02-09 and the FY2011 10-K's quarter unused (the Q4 2011 release's year and quarter stand to the FY2011 10-K)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q4 2011":
        p.pop("restated", None)
variants["the Q4 2011 adjustments (8-K of 2012-02-09, FY2011 10-K) unused"] = (f, engine0, True, 10)
# 4. the Q4 2011 release's FY2010 $3.55 unused (the FY2010 10-K's $0.35 x 10 = $3.50 stands to the FY2011 10-K)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q4 2011":
        p["fy_actual"].pop("restates", None)
        for rs in p.get("restated", []):
            rs["fy_actual"].pop("restates", None)
variants["the Q4 2011 release's FY2010 restatement unused"] = (f, engine0, True, 10)
# 5. the Credicard recast (8-K of 2013-08-30) not a vintage
f = copy.deepcopy(facts0)
f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != "2013-09-03"]
variants["the 8-K of 2013-08-30 (Credicard) not a vintage"] = (f, engine0, True, 10)
# 6. the $0.01 dividend from the intention of 2011-03-21 (not from the Q2 2011 10-Q)
f = copy.deepcopy(facts0)
d = [x for x in f["dividends"] if x["quarterly"] == 0.01][0]
d["published"] = "2011-03-21"
d["source"] = [k for k, x in f["sources"].items() if x["published"] == "2011-03-21"][0]       # the 8-K of 2011-03-21
variants["the $0.01 dividend from the 8-K of 2011-03-21 (an intention)"] = (f, engine0, True, 10)
# 7. no net share issuance in BASE (a flat share history; the 2009-2010 issuance and exchanges make it -20% to -30%/yr)
f = copy.deepcopy(facts0)
# (corrected by C 2014-2017) the split helper divides a count published before the 2011-05-09 reverse split by 10, so such counts are
# set to 10,000 and every count is 1,000 on the AS_OF basis; the first version set every count to 1,000, a tenfold issuance across the
# split (19 classes, 45 tiers as first reported; 43 and 62 with the correction)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 10000.0 if v["shares_published"][y] < "2011-05-09" else 1000.0 for y in v["diluted_shares_m"]}
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["diluted_shares_m"] = 10000.0 if p["published"] < "2011-05-09" else 1000.0
variants["no net buyback in BASE (flat share history)"] = (f, engine0, True, 10)
# 8. a five-year P/E window
variants["a five-year P/E window"] = (facts0, engine0, True, 5)
# 9./10. every data signal at its BEAR or XBULL value
for lab in ("BEAR", "XBULL"):
    e = engine0
    keys = ('float(LATEST["sales_pct"])', 'float(LATEST["credit_cost_bp"])', 'float(LATEST["expense_gap_pp"])',
            'float(LATEST["npa_gap_pp"])')
    for key in keys:
        assert key in e, key
    s0, s1 = e.index("SIGNALS = ["), e.index("WEIGHTS = [")
    new = e[s0:s1]
    vals = {"BEAR": ("0.0", "890.0", "45.0", "107.0", "-1250.0"), "XBULL": ("22.0", "-410.0", "-14.0", "-38.0", "900.0")}[lab]
    for key, val in zip(keys, vals[:4]):
        new = new.replace(key, val)
    m = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'
    assert m in new
    new = new.replace(m, vals[4])
    variants[f"every data signal at its {lab} value"] = (facts0, e[:s0] + new + e[s1:], True, 10)

res = {}
for name, (f, e, chk, w) in variants.items():
    r = classify_all(f, e, "v", chk, w)
    c, t, mv = diff(base, r)
    res[name] = dict(classes=c, tiers=t, moves=mv)
    print(f"{name}: {c} classes, {t} tiers {mv}")
json.dump(res, open(os.path.join(OUT, "variants.json"), "w"), indent=1)
