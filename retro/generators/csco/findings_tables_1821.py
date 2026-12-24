#!/usr/bin/env python3
"""HINDSIGHT tables for the 2018-2021 part of staging/retrospective/CSCO/FINDINGS.md: the point-in-time class of each date against its
outcome. Reads outcome.json (labels) after every model was built and validated; nothing here is an input to any model.

    python3 retro/generators/csco/findings_tables_1821.py
"""
import glob, json, os, statistics as st
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows = []
for d in sorted(x for x in glob.glob(os.path.join(REPO, "staging/retrospective/CSCO/20*/")) if x.rstrip("/")[-10:] >= "2018"):
    a, o = json.load(open(d + "analysis.json")), json.load(open(d + "outcome.json"))
    h = o["horizons"]
    rows.append(dict(date=a["as_of"], cls=a["classification"]["price_state"], tier=a["legacy_signal_short"], ex1=h["1y"]["excess_pct"],
                     ex2=h["2y"]["excess_pct"], tr2=h["2y"]["total_return_pct"], hur2=h["2y"]["hurdle_pct"],
                     avg=o["within_2y"]["return_to_avg_price_m12_m24_pct"], hit=o["call_check_2y"]["hit"], land=o["scenario_landing_2y"],
                     gap=a["metrics"]["epp_gap_pct"], states=len(set(a["robustness_price_states"]))))
assert len(rows) == 209
med = lambda v: round(st.median(v), 1)


def line(name, g):
    land = ", ".join(f"{k} {sum(r['land'] == k for r in g)}" for k in sorted({r["land"] for r in g}))
    print(f"| {name} | {len(g)} | {med([r['ex1'] for r in g]):+} | {med([r['ex2'] for r in g]):+} | {med([r['tr2'] for r in g]):+} | "
          f"{sum(r['ex2'] > 0 for r in g)} | {sum(r['tr2'] >= r['hur2'] for r in g)} | {med([r['avg'] for r in g]):+} | "
          f"{sum(bool(r['hit']) for r in g)} | {land} |")


print("| dates | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price "
      "m12-m24 | call_check hit | landings |")
print("|---|---|---|---|---|---|---|---|---|---|")
line("all", rows)
for key in ("cls", "tier"):
    for k in sorted({r[key] for r in rows}):
        line(k, [r for r in rows if r[key] == k])
for y in ("2018", "2019", "2020", "2021"):
    line(y, [r for r in rows if r["date"].startswith(y)])
for name, lo, hi in (("FY17 anchor $1.90, FY18 current", "2018-01-05", "2018-08-10"), ("FY17 anchor $1.90, FY18 excluded", "2018-08-17", "2019-08-09"),
                     ("FY19 anchor $2.61", "2019-08-16", "2020-08-07"), ("FY20 anchor $2.64", "2020-08-14", "2021-08-13"),
                     ("FY22 guide $2.78, $2.83", "2021-08-20", "2021-12-31"), ("BASE on a range below zero", "2019-11-15", "2021-02-05"),
                     ("RICH before the first FAIR", "2018-01-05", "2020-02-21"), ("FAIR, spring 2020", "2020-02-28", "2020-04-03"),
                     ("FAIR, autumn 2020", "2020-09-04", "2020-11-06"), ("RICH after the last FAIR", "2020-11-13", "2021-12-31")):
    line(name, [r for r in rows if lo <= r["date"] <= hi])
assert all(r["gap"] > 0 for r in rows)
for name, lo, hi in (("up to 40% above the floor", 0, 40), ("40-80% above the floor", 40, 80), ("more than 80% above the floor", 80, 999)):
    line(name, [r for r in rows if lo < r["gap"] <= hi])
for n in (1, 2, 3):
    line(f"robustness block: {n} price state{'s' if n > 1 else ''}", [r for r in rows if r["states"] == n])
line("RICH on every robustness line", [r for r in rows if r["cls"] == "RICH" and r["states"] == 1])
line("RICH on some lines only", [r for r in rows if r["cls"] == "RICH" and r["states"] > 1])
