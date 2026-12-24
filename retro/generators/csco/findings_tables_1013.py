#!/usr/bin/env python3
"""HINDSIGHT tables for the 2010-2013 part of staging/retrospective/CSCO/FINDINGS.md: the point-in-time class of each date against its
outcome. Reads outcome.json (labels) after every model was built and validated; nothing here is an input to any model.

    python3 retro/generators/csco/findings_tables_1013.py
"""
import glob, json, os, statistics as st
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows = []
for d in sorted(glob.glob(os.path.join(REPO, "staging/retrospective/CSCO/201[0-3]-*/"))):
    a, o = json.load(open(d + "analysis.json")), json.load(open(d + "outcome.json"))
    h = o["horizons"]
    rows.append(dict(date=a["as_of"], cls=a["classification"]["price_state"], tier=a["legacy_signal_short"], ex1=h["1y"]["excess_pct"],
                     ex2=h["2y"]["excess_pct"], tr2=h["2y"]["total_return_pct"], hur2=h["2y"]["hurdle_pct"],
                     avg=o["within_2y"]["return_to_avg_price_m12_m24_pct"], hit=o["call_check_2y"]["hit"], land=o["scenario_landing_2y"],
                     gap=a["metrics"]["epp_gap_pct"]))
assert len(rows) == 209
# the 30 dates a five-year P/E window would move out of CHEAP, and the 31 the signals at BEAR would (sens_csco_1013.py, point-in-time)
FRAGILE = lambda d: "2010-01-22" <= d <= "2010-05-07" or d == "2013-03-15" or "2013-05-17" <= d <= "2013-08-09"
assert sum(FRAGILE(r["date"]) for r in rows) == 30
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
for y in ("2010", "2011", "2012", "2013"):
    line(y, [r for r in rows if r["date"].startswith(y)])
for name, lo, hi in (("FY09 anchor $1.05", "2010-01-08", "2010-08-06"), ("FY10 anchor $1.33", "2010-08-13", "2011-08-05"),
                     ("FY11 anchor $1.17", "2011-08-12", "2012-08-10"), ("FY12 anchor $1.49", "2012-08-17", "2013-08-09"),
                     ("FY13 anchor $1.86", "2013-08-16", "2013-12-31"), ("BASE on 'relatively flat' (0%)", "2011-05-27", "2011-08-05")):
    line(name, [r for r in rows if lo <= r["date"] <= hi])
line("price under the floor", [r for r in rows if r["gap"] <= 0])
line("price above the floor", [r for r in rows if r["gap"] > 0])
line("fragile, 2010 (a five-year window would leave CHEAP)", [r for r in rows if FRAGILE(r["date"]) and r["date"] < "2011"])
line("fragile, 2013", [r for r in rows if FRAGILE(r["date"]) and r["date"] > "2011"])
