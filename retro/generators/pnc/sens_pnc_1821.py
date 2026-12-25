#!/usr/bin/env python3
"""How far each PNC 2018-2021 judgement call moves the classes: rebuild the dates with one encoding changed (in memory,
into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pnc/sens_pnc_1821.py <scratch-out>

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


def vf(edit):
    """The fact sheet with one encoding changed by `edit(facts)`."""
    f = copy.deepcopy(facts0)
    edit(f)
    return f


def eps_set(f, year, value, since="2017-01-01"):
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


GAAP = {2006: None, 2007: 3.94, 2008: 2.10, 2009: 4.26, 2010: 5.00}       # from continuing operations, as the latest 10-K reports each year (2006 excluded)
R19 = "2020-08-04"


def recast(f, years):
    """The UNP trucking reading: the years the FY2009 10-K restates without the servicing business stand at GAAP from continuing operations (2006,
    excluded by the mirror test, is older than any history of this range)."""
    for y in years:
        eps_set(f, y, GAAP[y])


def growth(f, new):
    for p in f["prints"]:
        if p["quarter"] in new:
            p["sales_pct"] = new[p["quarter"]]


def words_engine(points):
    """BASE (and the growth factor) on a point read out of the outlook words, by date."""
    e = engine0
    key = "FWD_MID           = sum(FWD_GUIDE) / 2 / 100"
    assert e.count(key) == 1
    return e.replace(key, f"FWD_MID           = next((g for a, z, g in {points!r} if a <= AS_OF <= z), sum(FWD_GUIDE) / 2) / 100")


def latest_from(start, end="2099-01-01"):
    """BASE on the latest quarter's growth instead of the guide in force, on dates from `start` to `end`."""
    e = engine0
    key = "FWD_MID           = sum(FWD_GUIDE) / 2 / 100"
    assert e.count(key) == 1
    return e.replace(key, f'FWD_MID           = (LATEST["sales_pct"] if "{start}" <= AS_OF <= "{end}" else sum(FWD_GUIDE) / 2) / 100')


def recast_on(f, day):
    """The recast vintage public on another day (None: never, so BlackRock leaves the history with the FY2020 10-K)."""
    i = next(i for i, v in enumerate(f["history_vintages"]) if v["published"] == R19)
    if day is None:
        f["history_vintages"].pop(i)
        return
    f["sources"][f["history_vintages"][i]["sources"][0]]["published"] = day
    f["history_vintages"][i]["published"] = day


variants["the UNP trucking reading for 2006-2010 (GAAP from continuing operations)"] = (vf(lambda f: recast(f, GAAP)), engine0, True)
variants["the trucking reading for 2006 and 2007 alone"] = (vf(lambda f: recast(f, (2006, 2007))), engine0, True)
for y in (2008, 2009, 2010):
    variants[f"{y} at GAAP ${GAAP[y]:.2f} alone"] = (vf(lambda f, y=y: recast(f, (y,))), engine0, True)
variants["2017 at $8.79 (GAAP from continuing operations) from the recast of 2020-08-04, the trucking reading for BlackRock"] = (
    vf(lambda f: eps_set(f, 2017, 8.79, R19)), engine0, True)
variants["the trucking reading for 2006-2010 and for 2017"] = (vf(lambda f: (recast(f, GAAP), eps_set(f, 2017, 8.79, R19))), engine0, True)
variants["2017 at GAAP ($10.36, then $8.79 from the recast)"] = (vf(lambda f: (eps_set(f, 2017, 10.36), eps_set(f, 2017, 8.79, R19))), engine0, True)


def no2020(f):
    """2020 left out like a distorted year, so 2019's EPS stays the anchor in 2021 (no rule of method r2 excludes it: a loan-loss provision is no one-off)."""
    eps_set(f, 2020, None)
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == 2020:
            p["fy_actual"]["excluded_note"] = "SENS"


variants["2020 left out, so $9.57 stays the anchor in 2021 (no rule does this)"] = (vf(no2020), engine0, True)
variants["the recast in force from the Q2 2020 release (2020-07-15)"] = (vf(lambda f: recast_on(f, "2020-07-15")), engine0, True)
variants["the recast's figures in force from the pro forma 8-K of 2020-05-21"] = (vf(lambda f: recast_on(f, "2020-05-21")), engine0, True)
variants["no recast vintage (BlackRock in the history to the FY2020 10-K)"] = (vf(lambda f: recast_on(f, None)), engine0, True)
e = engine0
key = "for y in _FY[1:] if y - 1 in EPS_NORM]\n_RY"
assert e.count(key) == 1
variants["BEAR without the step from 2014 (with BlackRock) to 2015 (without)"] = (
    facts0, e.replace(key, "for y in _FY[1:] if y - 1 in EPS_NORM and not (y == 2015 and EPS_NORM[y] < 7)]\n_RY"), True)
variants["no revenue guide used: the latest quarter's growth on every date"] = (facts0, latest_from("2018-01-01"), True)
variants["the 2020 guides not used"] = (facts0, latest_from("2020-04-15", "2021-01-14"), True)
variants["the 2020 guide dropped from the Q3 2020 release, which does not repeat it"] = (facts0, latest_from("2020-10-14", "2021-01-14"), True)
variants["the 2021 guide (with BBVA USA) not used"] = (facts0, latest_from("2021-07-14"), True)
variants["the outlook words on total revenue read as figures (2018 5% then 6%, 2019 3%, 2020 1%, 2021 0%)"] = (
    facts0, words_engine([("2018-01-12", "2018-07-12", 5.0), ("2018-07-13", "2019-01-15", 6.0), ("2019-01-16", "2020-01-14", 3.0),
                          ("2020-01-15", "2020-04-14", 1.0), ("2021-01-15", "2021-07-13", 0.0)]), True)
# the Q4 2017 slides' adjusted revenue ($4,232M: tax legislation on leases and the significant items out) against $3,874M
variants["Q4 2017 revenue growth on the company's adjusted revenue (+9.2%)"] = (vf(lambda f: growth(f, {"Q4 2017": 9.2})), engine0, False)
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
