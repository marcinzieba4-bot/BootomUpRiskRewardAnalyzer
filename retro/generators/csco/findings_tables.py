#!/usr/bin/env python3
"""HINDSIGHT tables for staging/retrospective/CSCO/FINDINGS.md: the point-in-time class of each 2008-2009 date against its outcome.
Reads outcome.json (labels) after every model was built and validated; nothing here is an input to any model.

    python3 retro/generators/csco/findings_tables.py
"""
import glob, json, os, statistics as st
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows = []
for d in sorted(glob.glob(os.path.join(REPO, "staging/retrospective/CSCO/200[89]-*/"))):
    a, o = json.load(open(d + "analysis.json")), json.load(open(d + "outcome.json"))
    h = o["horizons"]
    rows.append(dict(date=a["as_of"], cls=a["classification"]["price_state"], tier=a["legacy_signal_short"],
                     ex1=h["1y"]["excess_pct"], ex2=h["2y"]["excess_pct"], tr2=h["2y"]["total_return_pct"],
                     hur2=h["2y"]["hurdle_pct"], avg=o["within_2y"]["return_to_avg_price_m12_m24_pct"],
                     hit=o["call_check_2y"]["hit"], land=o["scenario_landing_2y"], gap=a["metrics"]["epp_gap_pct"]))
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
PER = (("FY07 anchor $1.17", "2008-01-01", "2008-08-01"), ("FY08 anchor $1.31, 2008", "2008-08-07", "2008-12-31"),
       ("FY08 anchor $1.31, 2009", "2009-01-01", "2009-07-31"), ("FY09 anchor $1.05", "2009-08-07", "2009-12-31"),
       ("price under the floor", None, None), ("price above the floor", None, None),
       ("marginal: a five-year window would leave CHEAP", "2009-08-21", "2009-12-31"))
print("| dates | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | landings |")
print("|---|---|---|---|---|---|---|---|---|")
for per, lo, hi in PER:
    g = [r for r in rows if (lo <= r["date"] <= hi if lo else (r["gap"] <= 0) == ("under" in per))]
    land = ", ".join(f"{k} {sum(r['land'] == k for r in g)}" for k in sorted({r["land"] for r in g}))
    print(f"| {per} | {len(g)} | {med([r['ex1'] for r in g]):+} | {med([r['ex2'] for r in g]):+} | {med([r['tr2'] for r in g]):+} | "
          f"{sum(r['ex2'] > 0 for r in g)} | {sum(r['tr2'] >= r['hur2'] for r in g)} | {med([r['avg'] for r in g]):+} | {land} |")
