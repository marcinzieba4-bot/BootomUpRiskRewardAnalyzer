#!/usr/bin/env python3
"""How far each USB 2010-2013 judgement call moves the classes: rebuild the dates with one encoding changed (in memory,
into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/usb/sens_usb_1013.py <scratch-out>

The encodings tried are USB's own (retro/README.md, "USB"); copy the pattern, not the cases, for another ticker.
"""
import contextlib
import copy
import io
import json
import multiprocessing
import os
import runpy
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_usb as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("USB"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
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


def since(day, res):
    """A variant's calls from `day` on, the main calls before it (a fact public only from that day)."""
    return {d: (res[d] if d >= day else base[d]) for d in dates}


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main.json"), "w"), indent=0)

def with_eps(new):
    """The facts with some years' EPS replaced in every vintage that holds them (None: the year excluded, its days out of the window)."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for y, e in new.items():
            if y in v["eps_normalized"]:
                if e is None:
                    v["eps_normalized"].pop(y)
                    v["eps_excluded"] = {**v["eps_excluded"], y: "SENS"}
                else:
                    v["eps_normalized"][y] = e
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in new:
            a.update(eps_normalized=new[str(a["fy"])], excluded_note="SENS")
    return f


variants = {}          # label -> (facts, engine, check the prints' own arithmetic, first day)
variants["the company's operating EPS in 1999-2002, on the basis before Piper Jaffray left (1999 $1.45, 2000 $1.62, 2001 $1.32, 2002 $1.84)"] = (
    with_eps({"1999": 1.45, "2000": 1.62, "2001": 1.32, "2002": 1.84}), engine0, True, "")
variants["FY2001 excluded as a distorted year (the test is not met)"] = (with_eps({"2001": None}), engine0, True, "")
variants["FY2009 excluded as a distorted year (the test is not met; FY08's $1.61 stands to 2011-01-14)"] = (with_eps({"2009": None}), engine0, True, "")
variants["FY2008 and FY2009 excluded as distorted years"] = (with_eps({"2008": None, "2009": None}), engine0, True, "")
variants["FY2009 at $1.30: $0.97 plus the $0.33 of 'Core Adjustments' the 2010-09-15 slides show (from that day)"] = (
    with_eps({"2009": 1.30}), engine0, True, "2010-09-15")
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["published"] >= "2010-01-01":
        p["sales_pct"] = 7.5
variants["BASE on the 2010-09-15 long-term expectation of 7-8% revenue growth (from that day; the revenue signal moves with it)"] = (
    f, engine0, False, "2010-09-15")
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["published"] >= "2010-01-01":
        p["sales_pct"] = 0.0
variants["every print's revenue growth at 0%"] = (f, engine0, False, "")
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 1000.0 for y in v["diluted_shares_m"]}
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["diluted_shares_m"] = 1000.0
variants["no share count change in BASE (flat share history)"] = (f, engine0, True, "")
f = copy.deepcopy(facts0)
f["dividends"].append(dict(published="2013-03-15", quarterly=0.23, source="USB43", note="SENS"))
variants["the $0.23 dividend from the 8-K of 2013-03-14, which expects to recommend it"] = (f, engine0, True, "")
# nonperforming assets and loans without covered assets, $ millions (the releases' own lines; Q4 2009: $5,907M less $2,003M covered, and
# the FY2009 10-K's 1,981): (nonperforming assets, a year earlier, loans, a year earlier)
EXC = {"Q4 2009": (3904, 1981, 172896, 173779), "Q1 2010": (3995, 2708, 170230, 173389), "Q2 2010": (3734, 3334, 171601, 171823),
       "Q3 2010": (3563, 3720, 175579, 173197), "Q4 2010": (3351, 3904, 179019, 172896), "Q1 2011": (3479, 3995, 180798, 170230),
       "Q2 2011": (3262, 3734, 183481, 171601), "Q3 2011": (3036, 3563, 189370, 175579), "Q4 2011": (2574, 3351, 195048, 179019),
       "Q1 2012": (2423, 3479, 197741, 180798), "Q2 2012": (2256, 3262, 202951, 183481), "Q3 2012": (2188, 3036, 205992, 189370),
       "Q4 2012": (2088, 2574, 212021, 195048), "Q1 2013": (2029, 2423, 212616, 197741), "Q2 2013": (1921, 2256, 217990, 202951),
       "Q3 2013": (1880, 2188, 221983, 205992)}
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] in EXC:
        n1, n0, l1, l0 = EXC[p["quarter"]]
        p["npa_gap_pp"] = round((n1 / n0 - l1 / l0) * 100, 1)
variants["nonperforming assets and loans without covered assets"] = (f, engine0, False, "")
for lab in ("BEAR", "XBULL"):
    e = engine0
    keys = ('float(LATEST["sales_pct"])', 'float(LATEST["credit_cost_bp"])', 'float(LATEST["expense_gap_pp"])',
            'float(LATEST["npa_gap_pp"])')
    s0, s1 = e.index("SIGNALS = ["), e.index("WEIGHTS = [")
    new = e[s0:s1]
    j = {"BEAR": 0, "XBULL": 3}[lab]
    vals = [str(float(B.ENGINE_THRESHOLDS[k][j])) for k in ("revenue", "credit_cost", "expense_gap", "npa_gap", "pretax_margin")]
    m = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'
    for key, val in zip(keys + (m,), vals):
        assert new.count(key) == 1, key
        new = new.replace(key, val)
    variants[f"every data signal at its {lab} value"] = (facts0, e[:s0] + new + e[s1:], True, "")


def run(kv):
    i, (lab, (f, e, chk, day)) = kv
    return lab, diff(base, since(day, classify_all(f, e, f"v{i}", chk)))


if __name__ == "__main__":
    with multiprocessing.Pool(4) as pool:
        for lab, (c, t, m) in pool.imap(run, enumerate(variants.items())):
            print(f"{lab}: {c} classes {m}, {t} tiers")
