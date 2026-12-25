#!/usr/bin/env python3
"""How far each PNC 2014-2017 judgement call moves the classes: rebuild the dates with one encoding changed (in memory,
into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pnc/sens_pnc_1417.py <scratch-out>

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


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main.json"), "w"), indent=0)

variants = {}


def vf(edit):
    """The fact sheet with one encoding changed by `edit(facts)`."""
    f = copy.deepcopy(facts0)
    edit(f)
    return f


def eps_set(f, year, value, since="2013-01-01"):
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


GAAP = {2006: None, 2007: 3.94, 2008: 2.10, 2009: 4.26, 2010: 5.00}       # from continuing operations, as the latest 10-K reports each year


def recast(f, years, y2006=None):
    """The UNP trucking reading: the years the FY2009 10-K restates without the servicing business stand at GAAP from continuing operations; 2006
    then meets the mirror of the AAPL FY2002 test (a $1,293M gain against $1,177M of income without it) and is excluded."""
    for y in years:
        eps_set(f, y, y2006 if y == 2006 else GAAP[y])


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


pc = lambda a, b: round((b / a - 1) * 100, 1)
ALL = (2006, 2007, 2008, 2009, 2010)
variants["the UNP trucking reading for 2006-2010 (GAAP from continuing operations, 2006 excluded by the mirror test)"] = (vf(lambda f: recast(f, ALL)), engine0, True)
variants["the same with 2006 kept at $8.29"] = (vf(lambda f: recast(f, ALL, 8.29)), engine0, True)
variants["the trucking reading for 2006 and 2007 alone"] = (vf(lambda f: recast(f, (2006, 2007))), engine0, True)
for y in (2008, 2009, 2010):
    variants[f"{y} at GAAP ${GAAP[y]:.2f} alone"] = (vf(lambda f, y=y: recast(f, (y,))), engine0, True)
variants["2011 and 2012 without the items the Q4 2012 release lists ($6.46 and $6.95, a subtraction no filing prints)"] = (
    vf(lambda f: (eps_set(f, 2011, 6.46), eps_set(f, 2012, 6.95))), engine0, True)


def y2013(f, since, value):
    """2013's EPS in the FY2013 10-K vintage and on the Q4 prints replaced by a dated step: $7.36 from the Q1 2014 release, or $7.39 kept."""
    if value == 7.39:
        eps_set(f, 2013, 7.39)
        return
    v = copy.deepcopy(next(x for x in f["history_vintages"] if x["fy_label"] == "FY13"))
    v["published"], v["eps_normalized"]["2013"] = since, value
    i = [x["fy_label"] for x in f["history_vintages"]].index("FY13")
    f["history_vintages"].insert(i + 1, v)


variants["2013 at $7.36 from the Q1 2014 release (whose four quarters of 2013 add up to it) instead of the Q4 2014 release"] = (
    vf(lambda f: y2013(f, "2014-04-16", 7.36)), engine0, True)
variants["2013 kept at $7.39 to the end"] = (vf(lambda f: y2013(f, None, 7.39)), engine0, True)
V0 = {"Q1 2014": (62, 0), "Q2 2014": (54, 83), "Q3 2014": (57, 85), "Q4 2014": (36, 0), "Q1 2015": (0, 62), "Q2 2015": (79, 54), "Q3 2015": (43, 57),
      "Q4 2015": (47, 36), "Q1 2016": (32, 0), "Q2 2016": (31, 79), "Q3 2016": (0, 43), "Q4 2016": (0, 47), "Q1 2017": (0, 32), "Q2 2017": (0, 31)}
EX = {"Q4 2013": (124, -254), "Q4 2014": (94, 124), "Q4 2015": (0, 94), "Q2 2015": (30, 0), "Q2 2016": (0, 30)}       # repurchase reserves, building, trust


def clean_growth(f):
    """Revenue growth without the gains on Visa shares, the repurchase reserve moves, the building and the trust settlement the releases name."""
    for p in f["prints"]:
        q = p["quarter"]
        if q in V0 or q in EX:
            a, b = (sum(t.get(q, (0, 0))[i] for t in (V0, EX)) for i in (0, 1))
            p["sales_pct"] = pc(p["raw"]["revenue_prior_m"] - b, p["raw"]["revenue_m"] - a)


variants["revenue growth without the Visa gains and the other named items of noninterest income"] = (vf(clean_growth), engine0, False)
variants["the outlook words on total revenue read as figures (2014 -4%, 2015 -1%, 2016 2% then 0%, 2017 5% then 6%)"] = (
    facts0, words_engine([("2014-03-03", "2015-01-15", -4.0), ("2015-03-02", "2016-01-14", -1.0), ("2016-02-29", "2016-08-02", 2.0),
                          ("2016-08-03", "2017-01-12", 0.0), ("2017-01-13", "2017-04-12", 5.0), ("2017-04-13", "2017-12-31", 6.0)]), True)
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
