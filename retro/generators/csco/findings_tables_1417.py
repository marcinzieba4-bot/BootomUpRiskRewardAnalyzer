#!/usr/bin/env python3
"""HINDSIGHT tables for the 2014-2017 part of staging/retrospective/CSCO/FINDINGS.md: the point-in-time class of each date against its
outcome. Reads outcome.json (labels) after every model was built and validated; nothing here is an input to any model.

    python3 retro/generators/csco/findings_tables_1417.py
"""
import glob, json, os, statistics as st
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows = []
for d in sorted(glob.glob(os.path.join(REPO, "staging/retrospective/CSCO/201[4-7]-*/"))):
    a, o = json.load(open(d + "analysis.json")), json.load(open(d + "outcome.json"))
    h = o["horizons"]
    rows.append(dict(date=a["as_of"], cls=a["classification"]["price_state"], tier=a["legacy_signal_short"], ex1=h["1y"]["excess_pct"],
                     ex2=h["2y"]["excess_pct"], tr2=h["2y"]["total_return_pct"], hur2=h["2y"]["hurdle_pct"],
                     avg=o["within_2y"]["return_to_avg_price_m12_m24_pct"], hit=o["call_check_2y"]["hit"], land=o["scenario_landing_2y"],
                     gap=a["metrics"]["epp_gap_pct"], states=len(set(a["robustness_price_states"]))))
assert len(rows) == 208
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
for y in ("2014", "2015", "2016", "2017"):
    line(y, [r for r in rows if r["date"].startswith(y)])
for name, lo, hi in (("FY13 anchor $1.86", "2014-01-10", "2014-08-08"), ("FY14 anchor $1.49", "2014-08-15", "2015-08-07"),
                     ("FY15 anchor $1.75", "2015-08-14", "2016-08-12"), ("FY16 anchor $2.11", "2016-08-19", "2017-08-11"),
                     ("FY17 anchor $1.90", "2017-08-18", "2017-12-29"), ("BASE on the latest quarter's growth", "2014-01-10", "2015-08-07"),
                     ("BASE on a release's range", "2015-08-14", "2017-12-29"), ("BASE on a range below zero", "2016-11-18", "2017-11-10")):
    line(name, [r for r in rows if lo <= r["date"] <= hi])
line("price under the floor", [r for r in rows if r["gap"] <= 0])
line("price above the floor", [r for r in rows if r["gap"] > 0])
for n in (1, 2, 3):
    line(f"robustness block: {n} price state{'s' if n > 1 else ''}", [r for r in rows if r["states"] == n])
for k in ("CHEAP", "RICH"):
    line(f"{k} on every robustness line", [r for r in rows if r["cls"] == k and r["states"] == 1])
# the 16 dates a five-year P/E window would move out of CHEAP (sens_csco_1417.py, variant 8, point-in-time)
FRAGILE = {"2014-07-03", "2014-07-11", "2014-07-18", "2014-07-25", "2014-08-01", "2014-08-08", "2015-09-04", "2015-09-11", "2015-09-18", "2015-10-02",
           "2016-01-08", "2016-01-15", "2016-01-22", "2016-01-29", "2016-02-05", "2016-02-12"}
line("fragile: a five-year window would leave CHEAP", [r for r in rows if r["date"] in FRAGILE])
line("CHEAP on a five-year window too", [r for r in rows if r["cls"] == "CHEAP" and r["date"] not in FRAGILE])
