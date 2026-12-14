#!/usr/bin/env python3
"""How far each C 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/c/sens_c_1417.py <scratch-out>

The encodings tried are C's own (retro/README.md, "C 2014-2017"); copy the pattern, not the cases, for another ticker.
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
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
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
# 1. FY2007 excluded as a distorted year (the 2008-2009 batch's largest call; FY2007 stays in the ten-year history to the FY2016 10-K)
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
# 2. FY2014 at a figure excluding the one-offs the Q4 2014 release lists (the mortgage settlement's $3.7 billion after tax and the $210
#    million tax charge), derived: no filing prints it (the release's adjusted figures also remove CVA/DVA): ($6,689M + $3,700M + $210M)
#    over 3,037.0M diluted shares, from the Q4 2014 release in every vintage that holds the year
f = copy.deepcopy(facts0)
D14 = round((6689 + 3700 + 210) / 3037.0, 2)
for v in f["history_vintages"]:
    if "2014" in v["eps_normalized"]:
        v["eps_normalized"]["2014"] = D14
for p in f["prints"]:
    if p["quarter"] == "Q4 2014":
        p["fy_actual"]["eps_normalized"] = D14
variants[f"FY2014 at a derived ${D14} without its listed one-offs"] = (f, engine0, False, 10)
# 3. the Banamex adjustments (8-K of 2014-02-28, FY2013 10-K's quarter) unused
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q4 2013":
        p.pop("restated", None)
variants["the Q4 2013 adjustments (8-K of 2014-02-28, FY2013 10-K) unused"] = (f, engine0, True, 10)
# 4. the Q3 2014 adjustment (8-K of 2014-10-30) unused
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q3 2014":
        p.pop("restated", None)
variants["the Q3 2014 adjustment (8-K of 2014-10-30) unused"] = (f, engine0, True, 10)
# 5. the two 10-K re-filings (8-Ks of 2014-06-13 and 2015-05-27) not vintages
f = copy.deepcopy(facts0)
f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] not in ("2014-06-16", "2015-05-28")]
variants["the 8-Ks of 2014-06-13 and 2015-05-27 not vintages"] = (f, engine0, True, 10)
# 6. each dividend rate from its CCAR 8-K (an intention, not a declaration)
f = copy.deepcopy(facts0)
CC = {0.05: "2015-03-12", 0.16: "2016-06-30", 0.32: "2017-06-29"}
for d in f["dividends"]:
    if d["quarterly"] in CC:
        d["published"] = CC[d["quarterly"]]
        d["source"] = "SENS" + CC[d["quarterly"]]
        f["sources"][d["source"]] = dict(published=CC[d["quarterly"]], filed="SENS", title="the CCAR 8-K (sensitivity only)", url="SENS",
                                         supports="SENS")
variants["the dividends from the CCAR 8-Ks (intentions)"] = (f, engine0, True, 10)
# 7. no net share issuance or repurchase in BASE (a flat share history)
f = copy.deepcopy(facts0)
# (the split helper divides a count published before the 2011-05-09 reverse split by 10, so such counts are set to 10,000 and every
#  count is 1,000 on the AS_OF basis: a truly flat history; the 2010-2013 script set every count to 1,000, which the helper turned into
#  a tenfold issuance across the split)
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
