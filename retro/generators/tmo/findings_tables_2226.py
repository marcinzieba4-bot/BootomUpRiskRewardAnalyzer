#!/usr/bin/env python3
"""Hindsight tables for TMO 2022-2026 (the 256 dates of retro/README.md, "TMO 2022-2026"): each date's class and tier from its
analysis.json against its outcome.json. Labels, not inputs; reads only the 2022-2026 folders. The late dates have no 1-year or 2-year
horizon yet (outcomes computed on 2026-12-01): each table counts only the dates that have the horizon it reports.

    python3 retro/generators/tmo/findings_tables_2226.py
"""
import glob
import json
import os
import statistics as st

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows, missing = [], []
for p in sorted(glob.glob(os.path.join(REPO, "staging", "retrospective", "TMO", "202[2-6]-*", "analysis.json"))):
    a = json.load(open(p, encoding="utf-8"))
    if not "2022-01-01" <= a["as_of"] <= "2026-11-27":
        continue
    op = os.path.join(os.path.dirname(p), "outcome.json")
    if not os.path.exists(op):
        missing.append(a["as_of"])
        continue
    o = json.load(open(op, encoding="utf-8"))
    h = o["horizons"]
    g = lambda k, f: h[k][f] if k in h else None
    rows.append(dict(d=a["as_of"], cls=a["classification"]["price_state"], tier=a["legacy_signal_short"],
                     r6=g("6m", "total_return_pct"), x6=g("6m", "excess_pct"),
                     r1=g("1y", "total_return_pct"), x1=g("1y", "excess_pct"), r2=g("2y", "total_return_pct"),
                     x2=g("2y", "excess_pct"), avg=o["within_2y"]["return_to_avg_price_m12_m24_pct"],
                     dd=o["within_2y"]["max_drawdown_pct"], rob=len(a["robustness_price_states"]) == 1,
                     hit=o.get("call_check_2y", {}).get("hit")))
print(f"{len(rows)} dates with an outcome; {len(missing)} without ({', '.join(missing)}): no close after AS_OF yet")
print(f"horizons reached: 6m {sum(r['r6'] is not None for r in rows)}, 1y {sum(r['r1'] is not None for r in rows)}, "
      f"2y {sum(r['r2'] is not None for r in rows)}")
m = lambda v: f"{st.mean(v):+.1f}%" if v else "-"
md = lambda v: f"{st.median(v):+.1f}%" if v else "-"


def col(r, k):
    return [x[k] for x in r if x[k] is not None]


def table(key, order, title):
    print(f"\n{title}\n")
    print("| group | dates | 6m vs SPY | 1y TR (n) | 1y vs SPY | 2y TR (n) | 2y vs SPY (median) | avg price m12-m24 | max drawdown | "
          "2y call hit |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for gname in order:
        r = [x for x in rows if key(x) == gname]
        if not r:
            continue
        hits = [x["hit"] for x in r if x["hit"] is not None]
        print(f"| {gname} | {len(r)} | {m(col(r, 'x6'))} | {m(col(r, 'r1'))} ({len(col(r, 'r1'))}) | {m(col(r, 'x1'))} | "
              f"{m(col(r, 'r2'))} ({len(col(r, 'r2'))}) | {m(col(r, 'x2'))} ({md(col(r, 'x2'))}) | {m(col(r, 'avg'))} | "
              f"{m(col(r, 'dd'))} | {sum(hits)} of {len(hits)} |")


table(lambda x: x["cls"], ["CHEAP", "FAIR", "RICH"], "By class (all dates with an outcome):")
table(lambda x: x["tier"], ["BUY", "ACCUMULATE", "WATCHLIST", "AVOID"], "By legacy tier:")
table(lambda x: f"{x['d'][:4]} {x['cls']}", [f"{y} {c}" for y in ("2022", "2023", "2024", "2025", "2026") for c in ("CHEAP", "FAIR", "RICH")],
      "By year and class:")
table(lambda x: f"{x['cls']} {'robust' if x['rob'] else 'not robust'}",
      [f"{c} {r}" for c in ("CHEAP", "FAIR", "RICH") for r in ("robust", "not robust")],
      "By class and robustness (robust: all eight variants give the same class):")
print("\nSPY-relative excess by class, share of dates beating SPY (dates with the horizon):")
for c in ("CHEAP", "FAIR", "RICH"):
    r = [x for x in rows if x["cls"] == c]
    for k, lab in (("x1", "1y"), ("x2", "2y")):
        v = col(r, k)
        print(f"- {c} {lab}: {sum(x > 0 for x in v)} of {len(v)}")
