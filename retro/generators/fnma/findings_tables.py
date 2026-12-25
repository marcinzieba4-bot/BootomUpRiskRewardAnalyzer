#!/usr/bin/env python3
"""HINDSIGHT. Tables for staging/retrospective/FNMA/FINDINGS.md from outcome.json (labels, never inputs).

    python3 retro/generators/fnma/findings_tables.py 2008,2009

Run it only after the models, README section and firewall result are committed. Nothing it prints may feed a fact sheet, a builder or a rule.
"""
import glob
import json
import os
import statistics as st
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
R = []
for d in sorted(glob.glob(os.path.join(REPO, "staging", "retrospective", "FNMA", "20*"))):
    if os.path.basename(d)[:4] in sys.argv[1].split(","):
        a, o = (json.load(open(os.path.join(d, f))) for f in ("analysis.json", "outcome.json"))
        R.append((a["as_of"], a["price"], a["classification"]["price_state"], a["legacy_signal_short"], o["horizons"], o))
GROUPS = [("before the FY2007 loss", "2008-01-04", "2008-02-22"), ("FY2007 loss known, to the Q1 2008 print", "2008-02-28", "2008-05-02"),
          ("Q1 and Q2 2008 prints, before conservatorship", "2008-05-07", "2008-09-05"), ("conservatorship, 2008", "2008-09-12", "2008-12-31"),
          ("conservatorship, to the Q2 2009 print", "2009-01-01", "2009-08-06"), ("conservatorship, after it", "2009-08-07", "2009-12-31"),
          ("all", "2008-01-01", "2009-12-31")]
for h in ("1y", "2y", "3y"):
    print(f"\n{h}\n| Dates | Number | Median return | Range | Cleared 15%/yr | Beat SPY |\n|---|---|---|---|---|---|")
    for n, a, b in GROUPS:
        x = [r[4][h] for r in R if a <= r[0] <= b and r[4].get(h)]
        v = [y["total_return_pct"] for y in x]
        if v:
            print(f"| {n} ({a} to {b}) | {len(v)} | {st.median(v):+.1f}% | {min(v):+.1f}% to {max(v):+.1f}% | "
                  f"{sum(y['total_return_pct'] >= y['hurdle_pct'] for y in x)} | {sum(y['excess_pct'] > 0 for y in x)} |")
