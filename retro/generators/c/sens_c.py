#!/usr/bin/env python3
"""How far each C 2008-2009 judgement call moves the classes: rebuild the dates with one encoding changed (in memory,
into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/c/sens_c.py <scratch-out>

The encodings tried are C's own (retro/README.md, "C"); copy the pattern, not the cases, for another ticker.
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
dates = weekly_dates("2008-01-01", "2008-12-31", sorted(raw), facts0["prints"]) + \
    weekly_dates("2009-01-05", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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
# 1. FY2007 excluded as a distorted year: the Q4 2007 sub-prime write-downs and credit costs ($18.1 billion before tax, which the release
#    names but gives no figure without) read as listed one-offs, so the AAPL FY2002 test is met against the year's $3.6 billion of net
#    income; as the latest year only its own days leave the window, and FY06's EPS stands from the Q4 2007 print (the NKE FY2018 rule)
f = copy.deepcopy(facts0)
NOTE = "PLANTED-SENS: FY2007 read as distorted (the sub-prime write-downs and credit costs as one-offs)"
for v in f["history_vintages"]:
    if "2007" in v["eps_normalized"]:
        v["eps_normalized"].pop("2007")
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2007": NOTE}
for p in f["prints"]:
    if p["quarter"] == "Q4 2007":
        p["fy_actual"].update(eps_normalized=None, excluded_note=NOTE)
variants["FY2007 excluded (the sub-prime write-downs and credit costs as one-offs)"] = (f, engine0, True)
# 2. the three 8-K recasts for discontinued operations not read as vintages (the FY2007 and FY2008 10-Ks stand to the next 10-K)
f = copy.deepcopy(facts0)
f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] not in ("2008-08-15", "2009-01-26", "2009-10-14")]
variants["the 8-K recasts of 2008-08-14, 2009-01-23 and 2009-10-13 not vintages"] = (f, engine0, True)
# 3. no net share issuance or repurchase in BASE (a flat share history; shows what BASE rests on)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 1000.0 for y in v["diluted_shares_m"]}
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["diluted_shares_m"] = 1000.0
variants["no net buyback in BASE (flat share history)"] = (f, engine0, True)
# 4. the Q4 2008 restatement by the FY2008 10-K's quarterly data unused (the release's quarter stands)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q4 2008":
        p.pop("restated", None)
variants["the Q4 2008 restatement (the 10-K's quarterly data) unused"] = (f, engine0, True)
# 5. the TARP dividend cap read as a $0.01 rate from the 8-K of 2008-11-26 (an agreement, not a declaration), before the suspension
f = copy.deepcopy(facts0)
f["dividends"].append(dict(published="2008-11-26", quarterly=0.01, source=f["dividends"][2]["source"], note="PLANTED-SENS: the cap as a rate"))
f["dividends"].sort(key=lambda d: d["published"])
variants["the TARP cap as a $0.01 rate from 2008-11-26"] = (f, engine0, True)
# 7./8. every data signal at its BEAR or XBULL value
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
    variants[f"every data signal at its {lab} value"] = (facts0, e[:s0] + new + e[s1:], True)

res = {}
for name, (f, e, chk) in variants.items():
    r = classify_all(f, e, "v", chk)
    c, t, mv = diff(base, r)
    res[name] = dict(classes=c, tiers=t, moves=mv)
    print(f"{name}: {c} classes, {t} tiers {mv}")
json.dump(res, open(os.path.join(OUT, "variants.json"), "w"), indent=1)
