#!/usr/bin/env python3
"""The sensitivities of the VRTX gate (retro/README.md, "VRTX"): nothing is written and no outcome is read.

1. 2011's one-off test on every choice of the listed lines read as one-offs (2^6): which readings keep the year (reported EPS between half
   and double a positive EPS without the lines, the AAPL FY2002 test and its AVGO FY2018 mirror).
2. The dates that pass with 2011 kept at GAAP (the owner's exception), and with a trailing-twelve-month EPS counted as a year.

    python3 retro/generators/vrtx/sens_vrtx.py
"""
import itertools
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import build_vrtx  # noqa: E402

with open(build_vrtx.FACTS, encoding="utf-8") as fh:
    facts = json.load(fh)
t = facts["one_off_tests"][0]
kept = []
total = 0
for r in range(len(t["lines"]) + 1):
    for c in itertools.combinations(t["lines"], r):
        total += 1
        one = sum(x["adjustment_m"] for x in c)
        without = t["income_m"] + one
        if not ((one > t["income_m"]) if one >= 0 else (-one > without)):
            kept.append((sorted(x["key"] for x in c), round(one, 1), round(without, 1), round(t["income_m"] / without, 2)))
print(f"2011: {total} readings of the six listed lines, {len(kept)} keep the year:")
for k in kept:
    print(f"  {', '.join(k[0]) or '(no line is a one-off)'}: net {k[1]:+.1f}M, {k[2]:.1f}M without, ratio {k[3]}")
px, spx = build_vrtx.trading_days("VRTX"), build_vrtx.trading_days("^GSPC")
dates = build_vrtx.weekly_dates("2008-01-01", "2013-12-31", spx)
for name, kw in (("the rule without the exception", {"keep": ()}), ("2011 kept at GAAP", {"keep": (2011,)}), ("a trailing-twelve-month EPS as a year", {"keep": (), "ttm_reading": True})):
    ok = [d for d in dates if not build_vrtx.gate(d, facts, px, **kw)]
    print(f"{name}: {len(ok)} of {len(dates)} dates pass" + (f" ({ok[0]}..{ok[-1]})" if ok else ""))
