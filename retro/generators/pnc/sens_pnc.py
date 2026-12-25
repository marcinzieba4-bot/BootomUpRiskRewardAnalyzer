#!/usr/bin/env python3
"""How far each PNC 2008-2009 judgement call moves the classes: rebuild the dates with one encoding changed (in memory,
into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pnc/sens_pnc.py <scratch-out>

The encodings tried are PNC's own (retro/README.md, "PNC"); copy the pattern, not the cases, for another ticker.
"""
import contextlib
import copy
import io
import json
import math
import multiprocessing
import os
import runpy
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_pnc as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("PNC"), load_series("^GSPC")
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


variants = {}


def vf(edit):
    """The fact sheet with one encoding changed by `edit(facts)`."""
    f = copy.deepcopy(facts0)
    edit(f)
    return f


def eps_set(f, year, value):
    """One year's EPS in every vintage and Q4 print that holds it."""
    y = str(year)
    for v in f["history_vintages"]:
        if y in v["eps_normalized"] or y in v["eps_excluded"]:
            v["eps_normalized"][y] = value
            v["eps_excluded"].pop(y, None)
            v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["fy"] == year:
            a["eps_normalized"] = value
        if a and y in a.get("restates", {}):
            a["restates"][y] = value


def gaap(f, years=(1999, 2006, 2007, 2008)):
    for y in years:
        eps_set(f, y, {1999: 3.94, 2006: 8.73, 2007: 4.35, 2008: 2.46}[y])


def keep505(f):
    for v in f["history_vintages"]:
        if "2007" in v["eps_normalized"]:
            v["eps_normalized"]["2007"] = 5.05
    for p in f["prints"]:
        if p["quarter"] == "Q4 2008":
            p["fy_actual"]["restates"]["2007"] = 5.05


def adj_q307(f):
    """Q3 2007 on the company's adjusted income statement (its supplement of 2007-10-18: $1,803M against $1,396M)."""
    p = [p for p in f["prints"] if p["quarter"] == "Q3 2007"][0]
    p["raw"].update(revenue_m=761 + 1042, revenue_prior_m=564 + 832, provision_m=65, provision_prior_m=16, expense_m=1058, expense_prior_m=872,
                    pretax_m=680, pretax_prior_m=508)
    p.update(B.derived(p["raw"]))


def growth(f, quarters, value):
    for p in f["prints"]:
        if p["quarter"] in quarters:
            p["sales_pct"] = value


def words_engine(points):
    """BASE (and the growth factor) on a point read out of the outlook words, by date."""
    e = engine0
    key = "FWD_MID           = sum(FWD_GUIDE) / 2 / 100"
    assert e.count(key) == 1
    return e.replace(key, f"FWD_MID           = next((g for a, z, g in {points!r} if a <= AS_OF <= z), sum(FWD_GUIDE) / 2) / 100")


variants["2001 at GAAP $1.26 (not excluded)"] = (vf(lambda f: eps_set(f, 2001, 1.26)), engine0, True)
variants["2001 at the company's $4.23 (goodwill amortization out as well)"] = (vf(lambda f: eps_set(f, 2001, 4.23)), engine0, True)
variants["GAAP in every year with a company figure (1999, 2006, 2007, 2008)"] = (vf(gaap), engine0, True)
variants["1999 at GAAP $3.94"] = (vf(lambda f: gaap(f, (1999,))), engine0, True)
variants["2006 at GAAP $8.73 alone"] = (vf(lambda f: gaap(f, (2006,))), engine0, True)
variants["2008 at GAAP $2.46 alone"] = (vf(lambda f: gaap(f, (2008,))), engine0, True)
variants["2007 kept at $5.05 after the Q4 2008 release's $4.65"] = (vf(keep505), engine0, True)
variants["the Q3 2007 print on the company's adjusted income statement (two dates)"] = (vf(adj_q307), engine0, True)
variants["the 2009 prints' revenue growth at 0% (National City out of BASE)"] = (
    vf(lambda f: growth(f, ("Q1 2009", "Q2 2009", "Q3 2009"), 0.0)), engine0, False)
variants["2008's outlook as figures: low teens 12%, mid-teens 15%, 'exceed ten percent' 10%"] = (
    facts0, words_engine([("2008-05-12", "2008-08-07", 12.0), ("2008-08-08", "2008-09-09", 15.0), ("2008-09-10", "2009-02-02", 10.0)]), True)
variants["only the 'exceed ten percent' bound read as a point (+10%)"] = (facts0, words_engine([("2008-09-10", "2009-02-02", 10.0)]), True)
e = engine0
key = "BUYBACK           = "
i0 = e.index(key)
i1 = e.index("\n", i0)
variants["no net buyback in BASE"] = (facts0, e[:i0] + "BUYBACK           = 0.0" + e[i1:], True)
# rule T over the eight years without the 2001 charges and the 2006 gain
e = engine0
s0, s1 = e.index("SIGNALS = ["), e.index("WEIGHTS = [")
new = e[s0:s1]
for k, (unit, lower) in B.RULE_T_KEYS.items():
    v = sorted(x for y, x in facts0["rule_t"][k]["values"].items() if y not in ("2001", "2006"))
    med = (v[3] + v[4]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: float(math.floor(x / unit + 0.5) * unit)
    a = ", ".join(str(float(x)) for x in B.ENGINE_THRESHOLDS[k])
    assert new.count(a) == 1, (k, a)
    new = new.replace(a, ", ".join(str(x) for x in (r(worst + (worst - med)), r(worst), r(med), r(best))))
variants["rule T without 2001 and 2006"] = (facts0, e[:s0] + new + e[s1:], True)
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
    variants[f"every data signal at its {lab} value"] = (facts0, e[:s0] + new + e[s1:], True)


def run(kv):
    i, (lab, (f, e, chk)) = kv
    return lab, diff(base, classify_all(f, e, f"v{i}", chk))


if __name__ == "__main__":
    with multiprocessing.Pool(4) as pool:
        for lab, (c, t, m) in pool.imap(run, enumerate(variants.items())):
            print(f"{lab}: {c} classes {m}, {t} tiers")
