#!/usr/bin/env python3
"""HINDSIGHT tables for the 2010-2013 part of staging/retrospective/HPQ/FINDINGS.md: the point-in-time class of each date against its outcome.
Reads outcome.json (labels) after every model was built and validated; nothing here is an input to any model.

    python3 retro/generators/hpq/findings_tables_1013.py
"""
import glob, json, os, statistics as st
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
FRAGILE = {"2013-03-28", "2013-07-05", "2013-07-12", "2013-07-19", "2013-07-26", "2013-08-02", "2013-08-09",
           "2013-08-16", "2013-11-29", "2013-12-06", "2013-12-20", "2013-12-27", "2013-12-31"}      # sens_hpq_2010.py: a five-year P/E window
rows = []
for d in sorted(glob.glob(os.path.join(REPO, "staging/retrospective/HPQ/201[0-3]-*/"))):
    a, o = json.load(open(d + "analysis.json")), json.load(open(d + "outcome.json"))
    h = o["horizons"]
    rows.append(dict(date=a["as_of"], cls=a["classification"]["price_state"], tier=a["legacy_signal_short"], ex1=h["1y"]["excess_pct"],
                     ex2=h["2y"]["excess_pct"], tr2=h["2y"]["total_return_pct"], hur2=h["2y"]["hurdle_pct"], tr3=h["3y"]["total_return_pct"],
                     ex3=h["3y"]["excess_pct"], avg=o["within_2y"]["return_to_avg_price_m12_m24_pct"], hit=o["call_check_2y"]["hit"],
                     land=o["scenario_landing_2y"], gap=a["metrics"]["epp_gap_pct"]))
assert len(rows) == 209 and {(r["cls"], r["tier"]) for r in rows} == {("CHEAP", "BUY")}
med = lambda k, rs: f"{st.median(r[k] for r in rs):+.1f}"
print("| dates | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | "
      "median 3y total return | median 3y excess | call_check hit | landings |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")


def line(name, pick):
    rs = [r for r in rows if pick(r)]
    land = {k: sum(r["land"] == k for r in rs) for k in ("BEAR", "BASE", "BULL", "XBULL")}
    print(f"| {name} | {len(rs)} | {med('ex1', rs)} | {med('ex2', rs)} | {med('tr2', rs)} | {sum(r['ex2'] > 0 for r in rs)} | "
          f"{sum(r['tr2'] >= r['hur2'] for r in rs)} | {med('avg', rs)} | {med('tr3', rs)} | {med('ex3', rs)} | {sum(r['hit'] for r in rs)} | "
          + ", ".join(f"{k} {v}" for k, v in land.items() if v) + " |")


line("all (CHEAP, BUY)", lambda r: True)
for y in ("2010", "2011", "2012", "2013"):
    line(y, lambda r: r["date"].startswith(y))
for name, a, b in (("Q4 FY09 to Q3 FY10 prints", "2010-01-01", "2010-11-23"), ("Q4 FY10 to Q2 FY11 (guides cut)", "2010-11-23", "2011-08-19"),
                   ("Q3 FY11 to Q2 FY12", "2011-08-19", "2012-08-23"), ("Q3 FY12: the guided loss, $3.32 stands", "2012-08-23", "2012-11-20"),
                   ("Q4 FY12 to Q1 FY13: FY2012 out", "2012-11-20", "2013-05-23"), ("Q2 FY13 to Q4 FY13", "2013-05-23", "2014-01-01"),
                   ("'at least $4.27', $4.50 stands", "2011-05-17", "2011-08-19")):
    line(name, lambda r: a <= r["date"] < b)
line("price 40% or more under the floor", lambda r: r["gap"] <= -40)
line("price 15-40% under the floor", lambda r: -40 < r["gap"] <= -15)
line("price less than 15% under the floor, or above it", lambda r: r["gap"] > -15)
line("fragile: a five-year window would leave CHEAP", lambda r: r["date"] in FRAGILE)
lo, hi = min(rows, key=lambda r: r["tr2"]), max(rows, key=lambda r: r["tr2"])
print("\n2y total return, lowest and highest:", *(f"{r['date']} {r['tr2']:+.1f}%" for r in (lo, hi)))
first = [r["date"] for r in rows if r["ex2"] > 0]
print("dates that beat SPY over two years:", first[0], "to", first[-1], len(first), "| cleared the hurdle:", *[(x[0], x[-1], len(x)) for x in [[r["date"] for r in rows if r["tr2"] >= r["hur2"]]]])
