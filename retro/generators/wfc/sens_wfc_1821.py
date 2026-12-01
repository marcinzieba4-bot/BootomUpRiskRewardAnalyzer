#!/usr/bin/env python3
"""How far each WFC 2018-2021 judgement call moves the classes: rebuild the 209 dates of 2018-2021 with one encoding changed (in
memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/wfc/sens_wfc_1821.py <scratch-out>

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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
# 1. FY2020 kept at GAAP $0.41 (the one-off test not applied: the items read as recurring, or the test read after tax against net
#    income before preferred dividends), the batch's largest call
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2020" in v.get("eps_excluded", {}):
        v["eps_excluded"].pop("2020")
        v["eps_normalized"]["2020"] = 0.41
for p in f["prints"]:
    if p["quarter"] == "Q4 2020":
        p["fy_actual"]["eps_normalized"] = 0.41
        p["fy_actual"].pop("excluded_note")
variants["FY2020 kept at GAAP $0.41"] = (f, engine0, True)
# 2. FY2008 out of the history as a gap (the 2008-2009 batch's largest call): in 2018-2021 it is in the FY2017 vintage only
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
variants["FY2008 excluded as a gap"] = (f, engine0, True)
# 3. no net share issuance or repurchase in BASE (a flat share history)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 1000.0 for y in v["diluted_shares_m"]}
for p in f["prints"]:
    if p.get("fy_actual") and p["fy_actual"].get("diluted_shares_m") is not None:
        p["fy_actual"]["diluted_shares_m"] = 1000.0
variants["no net buyback in BASE (flat share history)"] = (f, engine0, True)
# 4. Q1 2018 as released until its 10-Q (the 8-K of 2018-04-20 unused)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q1 2018":
        p["restated"] = [r for r in p["restated"] if r["published"] != "2018-04-20"]
variants["Q1 2018 as released until the 10-Q (the 8-K of 2018-04-20 unused)"] = (f, engine0, True)
# 5. the expected or intended dividend rates read as declared from their releases ($0.43 Q2 2018, $0.51 Q2 2019, $0.10 Q2 2020,
#    $0.20 Q2 2021)
f = copy.deepcopy(facts0)
for dv in f["dividends"]:
    q = {0.43: "Q2 2018", 0.51: "Q2 2019", 0.10: "Q2 2020", 0.20: "Q2 2021"}.get(dv["quarterly"])
    if q and dv["published"] >= "2018":
        rel = [p for p in f["prints"] if p["quarter"] == q][0]
        dv["published"], dv["source"] = rel["published"], rel["source"]
variants["the expected dividend rates read as declared from their releases"] = (f, engine0, True)
# 6. FY2020 revenue at the Q2 2021 supplement's revised basis ($72,340M + $121M + $1,803M = $74,264M) from 2021-07-14 (the
#    supplement prints the two lines' effects, not the total; no rule derives it)
f = copy.deepcopy(facts0)
f["_rev20"] = 74.264
variants["FY2020 revenue revised to $74.264B from 2021-07-14"] = (f, engine0, True)
# 7./8. every data signal at its BEAR or XBULL value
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

_build0 = B.build


def build_patched(d, facts, raw_, spx_, engine, out):
    """Date-dependent patches: the FY2020 revenue revision (variant 6) and the revised $0.43 (variant 1b) from 2021-07-14."""
    if d >= "2021-07-14" and (facts.get("_rev20") or facts.get("_eps20")):
        facts = copy.deepcopy(facts)
        for v in facts["history_vintages"]:
            if v["fy_label"] == "FY20":
                if facts.get("_rev20"):
                    v["revenue_usd_b"]["2020"] = facts["_rev20"]
                if facts.get("_eps20"):
                    v["eps_normalized"]["2020"] = facts["_eps20"]
    return _build0(d, facts, raw_, spx_, engine, out)


B.build = build_patched
f2 = copy.deepcopy(variants["FY2020 kept at GAAP $0.41"][0])
f2["_eps20"] = 0.43
variants["FY2020 kept at GAAP, $0.43 from 2021-07-14"] = (f2, engine0, True)

res = {}
for name, (f, e, chk) in variants.items():
    r = classify_all(f, e, "v", chk)
    c, t, mv = diff(base, r)
    res[name] = dict(classes=c, tiers=t, moves=mv)
    print(f"{name}: {c} classes, {t} tiers {mv}", flush=True)
json.dump(res, open(os.path.join(OUT, "variants.json"), "w"), indent=1)
