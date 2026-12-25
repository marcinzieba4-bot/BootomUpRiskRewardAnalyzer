#!/usr/bin/env python3
"""HINDSIGHT tables for staging/retrospective/HPQ/FINDINGS.md: the point-in-time class of each 2008-2009 date against its outcome.
Reads outcome.json (labels) after every model was built and validated; nothing here is an input to any model.

    python3 retro/generators/hpq/findings_tables.py
"""
import glob, json, os, statistics as st
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows = []
for d in sorted(glob.glob(os.path.join(REPO, "staging/retrospective/HPQ/200[89]-*/"))):
    a, o = json.load(open(d + "analysis.json")), json.load(open(d + "outcome.json"))
    h = o["horizons"]
    rows.append(dict(date=a["as_of"], cls=a["classification"]["price_state"], tier=a["legacy_signal_short"], ex1=h["1y"]["excess_pct"],
                     ex2=h["2y"]["excess_pct"], tr2=h["2y"]["total_return_pct"], hur2=h["2y"]["hurdle_pct"], tr3=h["3y"]["total_return_pct"],
                     ex3=h["3y"]["excess_pct"], avg=o["within_2y"]["return_to_avg_price_m12_m24_pct"], hit=o["call_check_2y"]["hit"],
                     land=o["scenario_landing_2y"], gap=a["metrics"]["epp_gap_pct"]))
assert len(rows) == 105
med = lambda k, rs: f"{st.median(r[k] for r in rs):+.1f}"
print("| dates | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | "
      "median 3y total return | median 3y excess | call_check hit | landings |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")


def line(name, pick):
    rs = [r for r in rows if pick(r)]
    if not rs:
        return
    land = {k: sum(r["land"] == k for r in rs) for k in ("BEAR", "BASE", "BULL", "XBULL")}
    print(f"| {name} | {len(rs)} | {med('ex1', rs)} | {med('ex2', rs)} | {med('tr2', rs)} | {sum(r['ex2'] > 0 for r in rs)} | "
          f"{sum(r['tr2'] >= r['hur2'] for r in rs)} | {med('avg', rs)} | {med('tr3', rs)} | {med('ex3', rs)} | {sum(r['hit'] for r in rs)} | "
          + ", ".join(f"{k} {v}" for k, v in land.items() if v) + " |")


line("all (CHEAP, BUY)", lambda r: True)
for name, a, b in (("Q4 FY07 print", "2008-01-01", "2008-02-20"), ("Q1 FY08", "2008-02-20", "2008-05-21"), ("Q2 FY08", "2008-05-21", "2008-08-20"),
                   ("Q3 FY08", "2008-08-20", "2008-11-25"), ("Q4 FY08", "2008-11-25", "2009-02-19"), ("Q1 FY09", "2009-02-19", "2009-05-20"),
                   ("Q2 FY09", "2009-05-20", "2009-08-19"), ("Q3 FY09", "2009-08-19", "2009-11-24"), ("Q4 FY09", "2009-11-24", "2010-01-01")):
    line(name, lambda r: a <= r["date"] < b)
line("price under the floor", lambda r: r["gap"] < 0)
line("price above the floor", lambda r: r["gap"] >= 0)
FRAGILE = {"2009-09-25", "2009-10-09", "2009-10-16", "2009-10-23", "2009-10-30", "2009-11-06", "2009-11-13", "2009-11-20", "2009-12-24", "2009-12-31"}
line("fragile: a three-year window would leave CHEAP", lambda r: r["date"] in FRAGILE)      # sens_hpq.py's list
print("\n2y total return, lowest and highest:", *(f"{r['date']} {r['tr2']:+.1f}%" for r in (min(rows, key=lambda r: r["tr2"]), max(rows, key=lambda r: r["tr2"]))))
