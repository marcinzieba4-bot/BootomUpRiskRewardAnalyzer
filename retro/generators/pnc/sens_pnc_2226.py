#!/usr/bin/env python3
"""How far each PNC 2022-2026 judgement call moves the classes: rebuild the dates with one encoding changed (in memory,
into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pnc/sens_pnc_2226.py <scratch-out>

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
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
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


GAAP = {2020: 6.36, 2021: 12.70, 2022: 13.85, 2023: 12.79}       # from continuing operations, as the 10-Ks report them


def gaap(f, years):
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


def guide_set(f, edit):
    """The guides with `edit(guide)` applied to each (None drops it)."""
    f["guides"] = [h for h in (edit(copy.deepcopy(g)) for g in f["guides"]) if h]


def yearly_only(g):
    return None if g["kind"] == "q_revenue" else g


def with_items(f):
    """The year's guide with the named items in it, from the 10-Qs of 2024-08-02, 2026-08-05 and 2026-11-03."""
    for w in f["outlook_words"]:
        g = {"2024-08-02": [-1.0, 0.0], "2026-08-05": [14.0, 14.0], "2026-11-03": [14.5, 14.5]}.get(w["published"])
        if g:
            f["guides"].append(dict(published=w["published"], source=w["source"], kind="fy_revenue", fy=int(w["period"][3:]), growth=g, quote="SENS", note="SENS"))
    f["guides"].sort(key=lambda g: g["published"])


def base_without(g):
    """The Q2 2025 guide over Q2 2024 without its $141 million of significant items ($5,270M)."""
    if g.get("period") == "Q2 2025":
        g["raw"]["base_m"] = 5270.0
        g["growth"] = [round((g["raw"]["prior_m"] * (1 + x / 100) / 5270.0 - 1) * 100 + 0.0, 1) for x in g["raw"]["seq"]]
    return g


def stable_zero(f):
    """"Stable" read as 0% on the quarter before: Q2 2024 ($5,145M over $5,293M) and Q4 2024 ($5,432M over $5,361M)."""
    byq = {p["quarter"]: p for p in f["prints"]}
    for w in f["outlook_words"]:
        if w["period"] in ("Q2 2024", "Q4 2024"):
            q = w["period"]
            cur, base = byq[{"Q2 2024": "Q1 2024", "Q4 2024": "Q3 2024"}[q]]["raw"]["revenue_m"], byq[f"{q[:2]} 2023"]["raw"]["revenue_m"]
            f["guides"].append(dict(published=w["published"], source=w["source"], base_source=w["source"], kind="q_revenue", period=q, fy=2024,
                                    growth=[round((cur / base - 1) * 100, 1)] * 2, raw=dict(prior_m=cur, seq=[0.0, 0.0], base_m=base), quote="SENS", note="SENS"))
    f["guides"].sort(key=lambda g: g["published"])


variants["GAAP in every year with a company figure of this range (2020-2023)"] = (vf(lambda f: gaap(f, GAAP)), engine0, True)
for y in (2021, 2022, 2023):
    variants[f"{y} at GAAP ${GAAP[y]:.2f} alone"] = (vf(lambda f, y=y: gaap(f, (y,))), engine0, True)
variants["2022 kept at $13.96 after the Q4 2023 release"] = (vf(lambda f: eps_set(f, 2022, 13.96)), engine0, True)
variants["2017 at $8.79 (GAAP from continuing operations)"] = (vf(lambda f: eps_set(f, 2017, 8.79)), engine0, True)


def no2020(f):
    """2020 left out like a distorted year (no rule of method r2 excludes it: a loan-loss provision is no one-off)."""
    eps_set(f, 2020, None)
    for p in f["prints"]:
        if (p.get("fy_actual") or {}).get("restates", {}).get("2020", 0) is None:
            for x in ("restates", "restates_note"):
                p["fy_actual"].pop(x)


variants["2020 left out with its days (no rule does this)"] = (vf(no2020), engine0, True)
e = engine0
key = "for y in _FY[1:] if y - 1 in EPS_NORM]\n_RY"
assert e.count(key) == 1
variants["BEAR without the step from 2014 (with BlackRock) to 2015 (without)"] = (
    facts0, e.replace(key, "for y in _FY[1:] if y - 1 in EPS_NORM and not (y == 2015 and EPS_NORM[y] < 7)]\n_RY"), True)
variants["BEAR without the step from 2019 to 2020"] = (
    facts0, e.replace(key, "for y in _FY[1:] if y - 1 in EPS_NORM and y != 2020]\n_RY"), True)
variants["no guide used: the latest quarter's growth on every date"] = (facts0, latest_from("2022-01-01"), True)
variants["only the year's guides used (no next-quarter guide)"] = (vf(lambda f: guide_set(f, yearly_only)), engine0, True)
variants["the 2023 guide dropped from the Q3 2023 release, which does not repeat it"] = (facts0, latest_from("2023-10-13", "2024-01-16"), True)
variants["the 2024 guides not used"] = (facts0, latest_from("2024-04-16", "2025-01-15"), True)
variants["'Stable' read as 0% on the quarter before (Q2 and Q4 2024)"] = (vf(stable_zero), engine0, True)
variants["the year's guides with the named items in them (10-Qs of August 2024, August and November 2026)"] = (vf(with_items), engine0, True)
variants["the Q2 2025 guide over Q2 2024 without its significant items"] = (vf(lambda f: guide_set(f, base_without)), engine0, True)
variants["FirstBank: BASE at 0% growth on the 2026 dates"] = (facts0, words_engine([("2026-01-16", "2026-12-18", 0.0)]), True)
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
