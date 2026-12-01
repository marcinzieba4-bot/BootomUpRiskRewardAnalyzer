#!/usr/bin/env python3
"""How far each WFC 2022-2026 judgement call moves the classes: rebuild the 256 dates of 2022-2026 with one encoding changed (in
memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/wfc/sens_wfc_2226.py <scratch-out>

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
dates = weekly_dates("2022-01-03", "2026-11-27", sorted(raw), facts0["prints"])
assert len(dates) == 256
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
# 1. FY2020 kept at GAAP ($0.41 as first reported, $0.43 as the FY2021 and FY2022 10-Ks republish it): its days back in the window
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2020" in v.get("eps_excluded", {}):
        v["eps_excluded"].pop("2020")
        v["eps_normalized"]["2020"] = 0.41 if v["fy_label"] == "FY20" else 0.43
for p in f["prints"]:
    if p["quarter"] == "Q4 2020":
        p["fy_actual"]["eps_normalized"] = 0.41
        p["fy_actual"].pop("excluded_note")
variants["FY2020 kept at GAAP ($0.41, then $0.43)"] = (f, engine0, True)
# 2. the revisions unused: FY2019 to FY2022 kept as first published (no 'restates', the FY2021 and FY2023 10-Ks' earlier years as the
#    vintage before held them)
f = copy.deepcopy(facts0)
first = {}
for v in f["history_vintages"]:
    for z, e in v["eps_normalized"].items():
        first.setdefault(z, e)
        v["eps_normalized"][z] = first[z]
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"].pop("restates", None)
variants["the 2021 and 2023 revisions of earlier years unused (EPS as first published)"] = (f, engine0, True)
# 3. no net share issuance or repurchase in BASE (a flat share history)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 1000.0 for y in v["diluted_shares_m"]}
for p in f["prints"]:
    if p.get("fy_actual") and p["fy_actual"].get("diluted_shares_m") is not None:
        p["fy_actual"]["diluted_shares_m"] = 1000.0
variants["no net buyback in BASE (flat share history)"] = (f, engine0, True)
# 4. the expected dividend rates read as declared from their Q2 releases
f = copy.deepcopy(facts0)
for dv in f["dividends"]:
    q = {0.30: "Q2 2022", 0.35: "Q2 2023", 0.40: "Q2 2024", 0.45: "Q2 2025", 0.50: "Q2 2026"}.get(dv["quarterly"])
    if q and dv["published"] >= "2022":
        rel = [p for p in f["prints"] if p["quarter"] == q][0]
        dv["published"], dv["source"] = rel["published"], rel["source"]
variants["the expected dividend rates read as declared from their releases"] = (f, engine0, True)
# 5. a five-year P/E window (the window rule's length)
e = engine0
f = copy.deepcopy(facts0)
f["_five"] = True
variants["a five-year P/E window"] = (f, engine0, True)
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
_minus = B.minus_years


def build_patched(d, facts, raw_, spx_, engine, out):
    """A five-year window (variant 5): the builder's window cut at five years instead of ten."""
    if facts.get("_five"):
        B.minus_years = lambda a, n: _minus(a, 5 if n == 10 else n)
    try:
        return _build0(d, facts, raw_, spx_, engine, out)
    finally:
        B.minus_years = _minus


B.build = build_patched

res = {}
for name, (f, e, chk) in variants.items():
    r = classify_all(f, e, "v", chk)
    c, t, mv = diff(base, r)
    res[name] = dict(classes=c, tiers=t, moves=mv)
    print(f"{name}: {c} classes, {t} tiers {mv}", flush=True)
json.dump(res, open(os.path.join(OUT, "variants.json"), "w"), indent=1)
