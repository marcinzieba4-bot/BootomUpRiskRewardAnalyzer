#!/usr/bin/env python3
"""How far each WFC 2014-2017 judgement call moves the classes: rebuild the 208 dates of 2014-2017 with one encoding changed (in
memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/wfc/sens_wfc_1417.py <scratch-out>

The encodings tried are WFC's own (retro/README.md, "WFC"); copy the pattern, not the cases, for another ticker.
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
import build_wfc as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("WFC"), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-29", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()
CHECK0 = B.check_print


def classify_all(facts, engine, tag, check=True):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    B.check_print = CHECK0 if check else (lambda p, a: None)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, raw, spx, engine, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    B.check_print = CHECK0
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
# 1. FY2008 excluded as a distorted year (the 2008-2009 batch's largest call): the credit reserve build and the impairment read as
#    listed one-offs; FY2008 is no longer the latest year, so it leaves the history with the years before it (the window and the
#    history start with FY2009) -- shown as a gap only (its own days out of the window, the years before kept), the milder reading
f = copy.deepcopy(facts0)
NOTE = "PLANTED-SENS: FY2008 read as distorted (reserve build and impairment as one-offs)"
for v in f["history_vintages"]:
    if "2008" in v["eps_normalized"]:
        v["eps_normalized"].pop("2008")
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2008": NOTE}
for p in f["prints"]:
    if p["quarter"] == "Q4 2008":
        p["fy_actual"].update(eps_normalized=None, excluded_note=NOTE)
        for r in p["restated"]:
            if "fy_actual" in r:
                r["fy_actual"].update(eps_normalized=None, excluded_note=NOTE)
variants["FY2008 excluded as a gap (reserve build and impairment as one-offs)"] = (f, engine0, True)
# 2. FY2009 with the TARP preferred dividends added back ($1.75 + $0.76 = $2.51; no filing prints it, so no rule says so)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2009" in v["eps_normalized"]:
        v["eps_normalized"]["2009"] = 2.51
for p in f["prints"]:
    if p["quarter"] == "Q4 2009":
        p["fy_actual"]["eps_normalized"] = 2.51
variants["FY2009 at $2.51 (the TARP dividends' $0.76 added back)"] = (f, engine0, True)
# 3. no net share issuance or repurchase in BASE (a flat share history; shows what BASE rests on)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 1000.0 for y in v["diluted_shares_m"]}
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["diluted_shares_m"] = 1000.0
variants["no net buyback in BASE (flat share history)"] = (f, engine0, True)
# 4. the 8-K of 2016-02-03 unused: FY2015 at the Q4 2015 release's $4.15 (and the quarter as released) until the FY2015 10-K
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q4 2015":
        p["restated"] = [r for r in p["restated"] if r["published"] != "2016-02-03"]
variants["FY2015 at the release's $4.15 until the 10-K (the 8-K of 2016-02-03 unused)"] = (f, engine0, True)
# 5. the dividend rates the releases state as proposed or expected, 'subject to Board approval', read as declared ($0.35 from the
#    Q1 2014 release, $0.375 from the Q1 2015 release, $0.39 from the Q2 2017 release)
f = copy.deepcopy(facts0)
for dv in f["dividends"]:
    q = {0.35: "Q1 2014", 0.375: "Q1 2015", 0.39: "Q2 2017"}.get(dv["quarterly"])
    if q:
        rel = [p for p in f["prints"] if p["quarter"] == q][0]
        dv["published"], dv["source"] = rel["published"], rel["source"]
variants["the proposed dividend rates read as declared from their releases"] = (f, engine0, True)
# 5b. the Q3 2017 litigation accrual ($1 billion, in noninterest expense) out of that print's signals (no filing prints the quarter
#     without it, so no rule says so)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q3 2017":
        r = p["raw"]
        r["expense_m"] -= 1000
        r["pretax_m"] += 1000
        p.update(B.derived(r))
variants["the Q3 2017 litigation accrual out of its signals"] = (f, engine0, True)
# 6./7. every data signal at its BEAR or XBULL value
for lab in ("BEAR", "XBULL"):
    e = engine0
    keys = ('float(LATEST["sales_pct"])', 'float(LATEST["credit_cost_bp"])', 'float(LATEST["expense_gap_pp"])',
            'float(LATEST["npa_gap_pp"])')
    for key in keys:
        assert key in e, key
    s0, s1 = e.index("SIGNALS = ["), e.index("WEIGHTS = [")
    new = e[s0:s1]
    vals = {"BEAR": ("-7.0", "780.0", "20.0", "121.0", "-1560.0"), "XBULL": ("20.0", "-340.0", "-14.0", "-33.0", "1300.0")}[lab]
    for key, val in zip(keys, vals[:4]):
        new = new.replace(key, val)
    m = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'
    assert m in new
    new = new.replace(m, vals[4])
    variants[f"every data signal at its {lab} value"] = (facts0, e[:s0] + new + e[s1:], True)

res = {}
for name, (f, e, chk) in variants.items():
    r = classify_all(f, e, "v", chk)
    c, t, mv = diff(base, r)
    res[name] = dict(classes=c, tiers=t, moves=mv)
    print(f"{name}: {c} classes, {t} tiers {mv}", flush=True)
json.dump(res, open(os.path.join(OUT, "variants.json"), "w"), indent=1)
