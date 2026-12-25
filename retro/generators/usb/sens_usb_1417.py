#!/usr/bin/env python3
"""How far each USB 2014-2017 judgement call moves the classes: rebuild the dates with one encoding changed (in memory,
into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/usb/sens_usb_1417.py <scratch-out>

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
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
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
variants["FY2009 excluded as a distorted year (the test is not met)"] = (with_eps({"2009": None}), engine0, True, "")
variants["FY2008 and FY2009 excluded as distorted years"] = (with_eps({"2008": None, "2009": None}), engine0, True, "")
variants["FY2009 at $1.30: $0.97 plus the $0.33 of 'Core Adjustments' the 2010-09-15 slides show"] = (with_eps({"2009": 1.30}), engine0, True, "")


def with_sales(new):
    """The facts with some prints' revenue growth replaced ({quarter: value}, or one value for every print of the range and Q3 2013)."""
    f = copy.deepcopy(facts0)
    for p in f["prints"]:
        if p["published"] >= "2013-10-01":
            p["sales_pct"] = new.get(p["quarter"], p["sales_pct"]) if isinstance(new, dict) else new
    return f


variants["BASE on the long-term expectation of 6-8% revenue growth (the revenue signal moves with it)"] = (with_sales(7.0), engine0, False, "")
variants["every print's revenue growth at 0%"] = (with_sales(0.0), engine0, False, "")
# revenue without the Visa gain ($214M, Q2 2014) and the Nuveen gain ($124M, Q4 2014), in the quarter and in the year-ago base
variants["revenue growth without the Visa and Nuveen gains of 2014"] = (
    with_sales({"Q2 2014": round(((5133 - 214) / 4892 - 1) * 100, 1), "Q4 2014": round(((5114 - 124) / 4833 - 1) * 100, 1),
                "Q2 2015": round((4988 / (5133 - 214) - 1) * 100, 1), "Q4 2015": round((5159 / (5114 - 124) - 1) * 100, 1)}), engine0, False, "")
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 1000.0 for y in v["diluted_shares_m"]}
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["diluted_shares_m"] = 1000.0
variants["no share count change in BASE (flat share history)"] = (f, engine0, True, "")
f = copy.deepcopy(facts0)
for day, q in (("2014-03-27", 0.245), ("2015-03-12", 0.255), ("2016-06-30", 0.28), ("2017-06-29", 0.30)):
    f["dividends"].append(dict(published=day, quarterly=q, source="USB47", note="SENS"))
variants["each dividend from the 8-K that expects to recommend it"] = (f, engine0, True, "")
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
