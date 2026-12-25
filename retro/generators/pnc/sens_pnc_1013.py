#!/usr/bin/env python3
"""How far each PNC 2010-2013 judgement call moves the classes: rebuild the dates with one encoding changed (in memory,
into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pnc/sens_pnc_1013.py <scratch-out>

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


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main.json"), "w"), indent=0)

variants = {}
RECAST = "2010-03-11"          # the FY2009 10-K: the servicing business in discontinued operations


def vf(edit):
    """The fact sheet with one encoding changed by `edit(facts)`."""
    f = copy.deepcopy(facts0)
    edit(f)
    return f


def eps_set(f, year, value, since="2010-01-01"):
    """One year's EPS in every vintage and Q4 print published from `since` on that holds it (None: the year excluded)."""
    y = str(year)
    for v in f["history_vintages"]:
        if v["published"] >= since and (y in v["eps_normalized"] or y in v["eps_excluded"]):
            v["eps_normalized"].pop(y, None)
            v["eps_excluded"].pop(y, None)
            if value is None:
                v["eps_excluded"][y] = "SENS"
            else:
                v["eps_normalized"][y] = value
            v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and p["published"] >= since:
            if a["fy"] == year:
                a["eps_normalized"] = value
            if y in a.get("restates", {}):
                a["restates"][y] = value


def recast(f, years, y2006=None):
    """The UNP trucking reading: from the FY2009 10-K the years it restates without the servicing business stand at GAAP from continuing
    operations; 2006 then meets the mirror of the AAPL FY2002 test (a $1,293M gain against $1,177M of income without it) and is excluded."""
    for y in years:
        eps_set(f, y, {2006: y2006, 2007: 3.94, 2008: 2.10, 2009: 4.26, 2010: 5.02}[y], RECAST)


def growth(f, new):
    for p in f["prints"]:
        if p["quarter"] in new:
            p["sales_pct"] = new[p["quarter"]]
            for r in p.get("restated", []):
                r["sales_pct"] = new[p["quarter"]]


def words_engine(points):
    """BASE (and the growth factor) on a point read out of the outlook words, by date."""
    e = engine0
    key = "FWD_MID           = sum(FWD_GUIDE) / 2 / 100"
    assert e.count(key) == 1
    return e.replace(key, f"FWD_MID           = next((g for a, z, g in {points!r} if a <= AS_OF <= z), sum(FWD_GUIDE) / 2) / 100")


def no_restated(f):
    for p in f["prints"]:
        if p["published"] >= "2010-01-01":
            p.pop("restated", None)


def no_january_8k(f):
    f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != "2010-01-15"]


pc = lambda a, b: round((b / a - 1) * 100, 1)
variants["GAAP from continuing operations from the FY2009 10-K on, 2006 excluded by the mirror test (the UNP trucking reading)"] = (
    vf(lambda f: recast(f, (2006, 2007, 2008, 2009, 2010))), engine0, True)
variants["the same with 2006 kept at $8.29"] = (vf(lambda f: recast(f, (2006, 2007, 2008, 2009, 2010), 8.29)), engine0, True)
variants["the trucking reading for 2006 and 2007 alone (no filing after the recast prints them)"] = (vf(lambda f: recast(f, (2006, 2007))), engine0, True)
variants["2008 at GAAP $2.10 alone"] = (vf(lambda f: recast(f, (2008,))), engine0, True)
variants["2009 at GAAP $4.26 alone"] = (vf(lambda f: recast(f, (2009,))), engine0, True)
variants["2010 at GAAP $5.02 alone"] = (vf(lambda f: recast(f, (2010,))), engine0, True)
variants["2008 kept at $3.68 after the Q4 2009 release's $3.66"] = (vf(lambda f: eps_set(f, 2008, 3.68)), engine0, True)
variants["2011 and 2012 without the items the Q4 2012 release lists ($6.46 and $6.95, a subtraction no filing prints)"] = (
    vf(lambda f: (eps_set(f, 2011, 6.46), eps_set(f, 2012, 6.95))), engine0, True)
variants["2001 kept at GAAP $1.26"] = (vf(lambda f: eps_set(f, 2001, 1.26)), engine0, True)
variants["2001 at the company's $4.23"] = (vf(lambda f: eps_set(f, 2001, 4.23)), engine0, True)
variants["the Q3 and Q4 2009 prints' revenue growth at 0% (National City out of BASE)"] = (
    vf(lambda f: growth(f, {"Q3 2009": 0.0, "Q4 2009": 0.0})), engine0, False)
variants["the Q4 2009 and Q4 2010 prints' revenue growth without the BlackRock gains"] = (
    vf(lambda f: growth(f, {"Q4 2009": pc(1676, 5082 - 1076), "Q4 2010": pc(4886 - 1076, 3903 - 160)})), engine0, False)
variants["2012-2013 revenue growth before the repurchase provisions of Q2 and Q4 2012 and Q2 2013"] = (
    vf(lambda f: growth(f, {"Q2 2012": pc(3602, 3623 + 438), "Q4 2012": pc(3549, 4069 + 254), "Q2 2013": pc(3623 + 438, 4064 + 73)})), engine0, False)
variants["the outlook words on total revenue read as figures (2010 0%, 2012 7% then 8%)"] = (
    facts0, words_engine([("2010-05-07", "2011-01-19", 0.0), ("2012-01-18", "2012-04-17", 7.0), ("2012-04-18", "2013-01-16", 8.0)]), True)
variants["the 8-K of 2010-01-15 left out"] = (vf(no_january_8k), engine0, True)
variants["nonperforming assets of Q2 2010 and Q1 2012 kept as the supplements print them"] = (vf(no_restated), engine0, True)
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
