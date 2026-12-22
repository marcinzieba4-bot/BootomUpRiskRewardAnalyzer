#!/usr/bin/env python3
"""Hindsight tables for TMO 2018-2021 (the 209 dates of retro/README.md, "TMO 2018-2021"): each date's class and tier from its
analysis.json against its outcome.json. Labels, not inputs; reads only the 2018-2021 folders.

    python3 retro/generators/tmo/findings_tables_1821.py
"""
import collections
import glob
import json
import os
import statistics as st

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows = []
for p in sorted(glob.glob(os.path.join(REPO, "staging", "retrospective", "TMO", "20[12][0-9]-*", "analysis.json"))):
    a = json.load(open(p, encoding="utf-8"))
    if not "2018-01-01" <= a["as_of"] <= "2021-12-31":
        continue
    o = json.load(open(os.path.join(os.path.dirname(p), "outcome.json"), encoding="utf-8"))
    h = o["horizons"]
    rows.append(dict(d=a["as_of"], cls=a["classification"]["price_state"], tier=a["legacy_signal_short"],
                     r1=h["1y"]["total_return_pct"], x1=h["1y"]["excess_pct"], r2=h["2y"]["total_return_pct"],
                     x2=h["2y"]["excess_pct"], avg=o["within_2y"]["return_to_avg_price_m12_m24_pct"],
                     dd=o["within_2y"]["max_drawdown_pct"], rob=len(a["robustness_price_states"]) == 1))
assert len(rows) == 209, len(rows)
m = lambda v: f"{st.mean(v):+.1f}" if v else "-"
md = lambda v: f"{st.median(v):+.1f}" if v else "-"


def table(key, order, title):
    print(f"\n{title}\n")
    print("| group | dates | 1y TR | 1y vs SPY | 2y TR | 2y vs SPY (median) | avg price m12-m24 | max drawdown | 2y TR > 0 |")
    print("|---|---|---|---|---|---|---|---|---|")
    for g in order:
        r = [x for x in rows if key(x) == g]
        if not r:
            continue
        print(f"| {g} | {len(r)} | {m([x['r1'] for x in r])}% | {m([x['x1'] for x in r])}% | {m([x['r2'] for x in r])}% | "
              f"{m([x['x2'] for x in r])}% ({md([x['x2'] for x in r])}%) | {m([x['avg'] for x in r])}% | {m([x['dd'] for x in r])}% | "
              f"{sum(x['r2'] > 0 for x in r)} of {len(r)} |")


table(lambda x: x["cls"], ["CHEAP", "FAIR", "RICH"], "By class (all 209 dates):")
table(lambda x: x["tier"], ["BUY", "ACCUMULATE", "WATCHLIST", "AVOID"], "By legacy tier:")
table(lambda x: f"{x['d'][:4]} {x['cls']}", [f"{y} {c}" for y in ("2018", "2019", "2020", "2021") for c in ("CHEAP", "FAIR", "RICH")],
      "By year and class:")
table(lambda x: f"{x['cls']} {'robust' if x['rob'] else 'not robust'}",
      [f"{c} {r}" for c in ("CHEAP", "FAIR", "RICH") for r in ("robust", "not robust")],
      "By class and robustness (robust: all eight variants give the same class):")
print("\nSPY-relative 2y excess by class, share of dates beating SPY:")
for c in ("CHEAP", "FAIR", "RICH"):
    r = [x for x in rows if x["cls"] == c]
    print(f"- {c}: {sum(x['x2'] > 0 for x in r)} of {len(r)}")
