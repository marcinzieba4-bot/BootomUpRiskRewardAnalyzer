#!/usr/bin/env python3
"""How far each BNY 2008-2009 judgement call moves the classes: rebuild the dates with one encoding changed (in memory,
into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/bny/sens_bny.py <scratch-out>

The encodings tried are BNY's own (retro/README.md, "BNY"); copy the pattern, not the cases, for another ticker.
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
import build_bny as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("BNY"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2008-12-31", sorted(raw), facts0["prints"]) + \
    weekly_dates("2009-01-05", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()
CHECK0 = B.check_print


def classify_all(facts, engine, tag, check=True):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    B.check_print = CHECK0 if check else (lambda p: None)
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


R = facts0["exchange_ratio"]["ratio"]
old = lambda e: round(e / R, 4)


def edit(q, **kw):
    f = copy.deepcopy(facts0)
    for p in f["prints"]:
        if p["quarter"] in q:
            p.update(kw)
    return f


variants = {}
variants["FY2008 at the release's $2.38 after the 10-K too"] = (with_eps({"2008": 2.38}), engine0, True)
variants["FY2008 at the 10-K's $1.47 from the release on"] = (with_eps({"2008": 1.47}), engine0, True)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q4 2008":
        p["fy_actual"]["eps_normalized"] = 1.22
variants["FY2008 at GAAP $1.22 in the release weeks, $1.47 from the 10-K"] = (f, engine0, True)
variants["GAAP in every year (2003, 2006, 2007, 2008)"] = (with_eps({"2003": 1.36, "2006": 2.04, "2007": 2.38, "2008": 1.22}), engine0, True)
variants["FY2008 excluded as a distorted year (the test is not met; FY07's $2.64 stands)"] = (with_eps({"2008": None}), engine0, True)
variants["2001 at the company's normalized $2.01"] = (with_eps({"2001": old(2.01)}), engine0, True)
variants["1999 and 2001 at the company's normalized $1.66 and $2.01"] = (with_eps({"1999": old(1.66), "2001": old(2.01)}), engine0, True)
variants["2002 at $1.24, on 2001's basis (the retail business in)"] = (with_eps({"2002": old(1.24)}), engine0, True)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 1000.0 for y in v["diluted_shares_m"]}
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["diluted_shares_m"] = 1000.0
variants["no share-count term in BASE (the merger's shares not read as dilution)"] = (f, engine0, True)
MERGER = ("Q3 2007", "Q4 2007", "Q1 2008", "Q2 2008")
variants["the merger out of BASE and the revenue signal (Q3 2007-Q2 2008 revenue growth at 0%)"] = (edit(MERGER, sales_pct=0.0), engine0, False)
variants["the same at 12%, the Q4 2007 release's pro forma growth"] = (edit(MERGER, sales_pct=12.0), engine0, False)
variants["the same at 12%, with custody and servicing fees at BASE"] = (edit(MERGER, sales_pct=12.0, custody_pct=0.0, fee_pct=6.0), engine0, False)
variants["Q3 2009 revenue growth floored at -100%"] = (edit(("Q3 2009",), sales_pct=-100.0), engine0, False)
g = round((3333 / 3881 - 1) * 100, 1)                 # the release's revenue without securities losses and lease charges
variants[f"Q3 2009 on the release's revenue without securities losses ({g}%)"] = (
    edit(("Q3 2009",), sales_pct=g, expense_gap_pp=round((2318 / 3319 - 1) * 100 - g, 1)), engine0, False)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"].pop("restates_revenue", None)
variants["the year before's revenue as its 10-K prints it until the next 10-K"] = (f, engine0, True)
f = copy.deepcopy(facts0)                              # each release from the first trading day after the date it carries
ISSUED = {"Q4 2007": "2008-01-17", "Q1 2008": "2008-04-17", "Q2 2008": "2008-07-17", "Q3 2008": "2008-10-16", "Q4 2008": "2009-01-20",
          "Q1 2009": "2009-04-21", "Q2 2009": "2009-07-22", "Q3 2009": "2009-10-20"}
for p in f["prints"]:
    if p["quarter"] in ISSUED:
        p["published"] = f["sources"][p["source"]]["published"] = ISSUED[p["quarter"]]
        p["release_time"] = "before the open"
variants["each release from the day it was issued, not its 8-K's acceptance"] = (f, engine0, True)
for lab in ("BEAR", "XBULL"):
    e = engine0
    s0, s1 = e.index("SIGNALS = ["), e.index("WEIGHTS = [")
    new = e[s0:s1]
    j = {"BEAR": 0, "XBULL": 3}[lab]
    vals = [str(float(B.ENGINE_THRESHOLDS[k][j])) for k in ("revenue", "custody", "expense_gap", "fee", "pretax_margin")]
    keys = [f'_val("{k}")' for k in ("sales_pct", "custody_pct", "expense_gap_pp", "fee_pct")] + [
        'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _val("pretax_margin_bp")']
    for key, val in zip(keys, vals):
        assert new.count(key) == 1, key
        new = new.replace(key, val)
    variants[f"every data signal at its {lab} value"] = (facts0, e[:s0] + new + e[s1:], True)


def run(kv):
    i, (lab, (f, e, chk)) = kv
    return lab, diff(base, classify_all(f, e, f"v{i}", chk))


if __name__ == "__main__":
    with multiprocessing.Pool(4) as pool:
        for lab, (c, t, m) in pool.imap(run, enumerate(variants.items())):
            print(f"{lab}: {c} classes {m}, {t} tiers")
