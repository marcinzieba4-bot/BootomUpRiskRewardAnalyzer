#!/usr/bin/env python3
"""HINDSIGHT tables for staging/retrospective/INTC/FINDINGS.md: the point-in-time class of each 2018-2021 date against its outcome.
Reads outcome.json (labels) after every model was built and validated; nothing here is an input to any model.

    python3 retro/generators/intc/findings_tables_1821.py
"""
import glob, json, os, statistics as st
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows = []
for d in sorted(x for y in ("2018", "2019", "2020", "2021") for x in glob.glob(os.path.join(REPO, f"staging/retrospective/INTC/{y}-*/"))):
    a, o = json.load(open(d + "analysis.json")), json.load(open(d + "outcome.json"))
    h = o["horizons"]
    rows.append(dict(date=a["as_of"], cls=a["classification"]["price_state"], tier=a["legacy_signal_short"],
                     ex1=h["1y"]["excess_pct"], ex2=h["2y"]["excess_pct"], tr2=h["2y"]["total_return_pct"],
                     hur2=h["2y"]["hurdle_pct"], avg=o["within_2y"]["return_to_avg_price_m12_m24_pct"],
                     hit=o["call_check_2y"]["hit"], land=o["scenario_landing_2y"]))
med = lambda v: round(st.median(v), 1) if v else None
def table(key):
    print(f"| {key} | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | call_check hit |")
    print("|---|---|---|---|---|---|---|---|---|")
    for k in sorted({r[key] for r in rows}):
        g = [r for r in rows if r[key] == k]
        print(f"| {k} | {len(g)} | {med([r['ex1'] for r in g]):+} | {med([r['ex2'] for r in g]):+} | {med([r['tr2'] for r in g]):+} | "
              f"{sum(r['ex2'] > 0 for r in g)} | {sum(r['tr2'] >= r['hur2'] for r in g)} | {med([r['avg'] for r in g]):+} | "
              f"{sum(bool(r['hit']) for r in g)} |")
    print()
table("cls"); table("tier")
for per, lo, hi in [(y, f"{y}-01-01", f"{y}-12-31") for y in ("2018", "2019", "2020", "2021")]:
    g = [r for r in rows if lo <= r["date"] <= hi]
    print(f"{per}: {len(g)} dates, median 2y excess {med([r['ex2'] for r in g]):+}, median to avg price {med([r['avg'] for r in g]):+}, "
          f"landings {dict((k, sum(r['land'] == k for r in g)) for k in sorted({r['land'] for r in g}))}")
