#!/usr/bin/env python3
"""HINDSIGHT. Tables for staging/retrospective/OXY/FINDINGS.md from outcome.json (labels, never inputs): 2-year returns by year, class,
legacy tier, latest print and distance to the EPP floor, plus the 3-year and drawdown lines.

    python3 retro/generators/oxy/findings_tables.py 2008,2009

Run it only after the batch's build, validation outputs, README section and firewall result are committed and pushed, and
`retro_tool.py outcome` has written the outcomes (retro/README.md, "Adding dates"). Nothing it prints may feed a fact sheet,
a builder or a rule.
"""
import glob
import json
import os
import re
import statistics
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
YEARS = sys.argv[1].split(",")
R, pending = [], []
for d in sorted(glob.glob(os.path.join(REPO, "staging", "retrospective", "OXY", "20*"))):
    day = os.path.basename(d)
    if day[:4] not in YEARS:
        continue
    a = json.load(open(os.path.join(d, "analysis.json")))
    p = os.path.join(d, "outcome.json")
    o = json.load(open(p)) if os.path.exists(p) else {"horizons": {}}
    h, h3 = o["horizons"].get("2y"), o["horizons"].get("3y")
    if not h or not o.get("within_2y") or not o.get("call_check_2y"):      # no 2-year horizon yet: left out
        pending.append(day)
        continue
    q = re.search(r"LATEST\s+= \{'quarter': '(Q\d \d{4})'", open(os.path.join(d, "model.py"), encoding="utf-8").read()).group(1)
    R.append(dict(day=day, cls=a["classification"]["price_state"], tier=a["legacy_signal_short"], q=q, gap=a["metrics"]["epp_gap_pct"],
                  r=h["total_return_pct"], x=h["excess_pct"], hu=h["hurdle_pct"], h3=h3, avg=o["within_2y"]["return_to_avg_price_m12_m24_pct"],
                  dd=o["within_2y"]["max_drawdown_pct"], hit=o["call_check_2y"]["hit"]))


def line(name, v):
    if v:
        print(f"| {name} | {len(v)} | {statistics.median(z['r'] for z in v):+.1f}% | {min(z['r'] for z in v):+.1f}% to {max(z['r'] for z in v):+.1f}% | "
              f"{sum(z['r'] >= z['hu'] for z in v)} | {sum(z['x'] > 0 for z in v)} | {statistics.median(z['avg'] for z in v):+.1f}% | {sum(z['hit'] for z in v)} |")


print("| Group | Dates | Median | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 | Call held |\n|---|---|---|---|---|---|---|---|")
line("all", R)
for y in YEARS:
    line(y, [z for z in R if z["day"][:4] == y])
for c in ("RICH", "FAIR", "CHEAP"):
    for y in YEARS:
        line(f"{c}, {y}", [z for z in R if z["cls"] == c and z["day"][:4] == y])
for t in ("AVOID", "WATCHLIST", "ACCUMULATE", "BUY"):
    line(f"tier {t}", [z for z in R if z["tier"] == t])
for q in dict.fromkeys(z["q"] for z in R):
    v = [z for z in R if z["q"] == q]
    line(f"{q} print ({v[0]['day']} to {v[-1]['day']})", v)
for n, f in (("at or below the floor", lambda g: g <= 0), ("up to 40% above", lambda g: 0 < g <= 40), ("40% to 100% above", lambda g: 40 < g <= 100),
             ("more than 100% above", lambda g: g > 100)):
    line(n, [z for z in R if f(z["gap"])])
v3 = [z for z in R if z["h3"]]
print(f"3y: {len(v3)} dates, {sum(z['h3']['total_return_pct'] >= z['h3']['hurdle_pct'] for z in v3)} cleared, {sum(z['h3']['excess_pct'] > 0 for z in v3)} beat SPY")
print("largest and smallest drawdown within two years:", min((z["dd"], z["day"]) for z in R), max((z["dd"], z["day"]) for z in R))
print("no 2-year horizon yet:", len(pending))
