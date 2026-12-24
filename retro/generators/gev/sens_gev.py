#!/usr/bin/env python3
"""How close each distorted year of GEV is to the mirror test, and what the gate gives under other readings (retro/README.md, "GEV").

The ratio is the reported net income over the net income without the listed items; above 2.00 the year is distorted. The rule's test takes the
items before tax, as listed. The grid adds a tax effect: the benefits other than the gain on the sale to EDF (the 10-K: "an insignificant tax
impact") and other than the 2025 valuation allowance (itself a tax item) taxed at a rate, the charges with or without tax relief. Nothing is written.

    python3 retro/generators/gev/sens_gev.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import build_gev  # noqa: E402

with open(build_gev.FACTS, encoding="utf-8") as fh:
    F = json.load(fh)
P = F["history_vintages"][-1]["periods"]
UNTAXED = {"2024": 964.0, "2025": 2907.0}     # the FY2024 10-K's gain on the sale to EDF; the FY2025 10-K's allowance release
for y in ("2024", "2025"):
    t = P[y]["one_off_test"]
    n, b, c, u = t["net_income_m"], t["benefits_m"], t["charges_m"], UNTAXED[y]
    ratio = lambda items: f"{n / (n - items):.2f}" if n > items else "a loss without them"
    print(f"FY{y}: net income ${n:,.0f}M; benefits ${b:,.0f}M (of which ${u:,.0f}M carries no tax), charges ${c:,.0f}M")
    print(f"  benefits only, before tax (r2's text): {ratio(b)}; the untaxed item alone: {ratio(u)}")
    print(f"  net of the charges, before tax: {ratio(b - c)}")
    for r in (0.21, 0.25):
        print(f"  tax at {r:.0%}: benefits only {ratio(u + (b - u) * (1 - r))}; net, charges relieved {ratio(u + (b - u - c) * (1 - r))}; "
              f"net, charges not relieved {ratio(u + (b - u) * (1 - r) - c)}")
    if y == "2024":
        print(f"  every item taxed at 21%, the sale to EDF too (against the 10-K's words): net {ratio((b - c) * 0.79)}, benefits only {ratio(b * 0.79)}")
px, spx = build_gev.trading_days("GEV"), build_gev.trading_days("^GSPC")
dates = build_gev.weekly_dates(*build_gev.RANGE, spx)
for r in [None, *build_gev.READINGS]:
    ok = [d for d in dates if not build_gev.gate(d, F, {k: c for k, c in px.items() if k <= d}, r)]
    print(f"{r or 'the rule':<10} {len(ok):>3} dates pass" + (f", {ok[0]} to {ok[-1]}" if ok else ""))
