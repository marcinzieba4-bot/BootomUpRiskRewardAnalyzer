#!/usr/bin/env python3
"""HINDSIGHT tables for the 2014-2017 part of staging/retrospective/HPQ/FINDINGS.md: the point-in-time class of each date against its outcome.
Reads outcome.json (labels) after every model was built and validated; nothing here is an input to any model.

    python3 retro/generators/hpq/findings_tables_1417.py
"""
import glob, json, os, statistics as st
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows = []
for d in sorted(glob.glob(os.path.join(REPO, "staging/retrospective/HPQ/201[4-7]-*/"))):
    a, o = json.load(open(d + "analysis.json")), json.load(open(d + "outcome.json"))
    h = o["horizons"]
    rows.append(dict(date=a["as_of"], cls=a["classification"]["price_state"], tier=a["legacy_signal_short"], ex1=h["1y"]["excess_pct"],
                     ex2=h["2y"]["excess_pct"], tr2=h["2y"]["total_return_pct"], hur2=h["2y"]["hurdle_pct"], tr3=h["3y"]["total_return_pct"],
                     ex3=h["3y"]["excess_pct"], avg=o["within_2y"]["return_to_avg_price_m12_m24_pct"], hit=o["call_check_2y"]["hit"],
                     land=o["scenario_landing_2y"], gap=a["metrics"]["epp_gap_pct"]))
assert len(rows) == 208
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


line("all", lambda r: True)
for c in ("CHEAP", "FAIR", "RICH"):
    line(c, lambda r: r["cls"] == c)
for t in ("BUY", "ACCUMULATE", "WATCHLIST", "AVOID"):
    line(f"tier {t}", lambda r: r["tier"] == t)
for y in ("2014", "2015", "2016", "2017"):
    line(y, lambda r: r["date"].startswith(y))
SEP = "2015-11-02"
line("before the separation, CHEAP", lambda r: r["date"] < SEP and r["cls"] == "CHEAP")
line("before the separation, FAIR", lambda r: r["date"] < SEP and r["cls"] == "FAIR")
line("before the separation, RICH", lambda r: r["date"] < SEP and r["cls"] == "RICH")
line("after it, CHEAP (RICH if read as a split)", lambda r: r["date"] >= SEP and r["cls"] == "CHEAP")
line("after it, FAIR (RICH if read as a split)", lambda r: r["date"] >= SEP and r["cls"] == "FAIR")
line("after it, to the recast (2015-11-06 to 2016-04-22)", lambda r: SEP <= r["date"] < "2016-04-28")
line("after the recast", lambda r: r["date"] >= "2016-04-28")
line("price under the floor", lambda r: r["gap"] <= 0)
line("price above the floor", lambda r: r["gap"] > 0)
lo, hi = min(rows, key=lambda r: r["tr2"]), max(rows, key=lambda r: r["tr2"])
print("\n2y total return, lowest and highest:", *(f"{r['date']} {r['tr2']:+.1f}%" for r in (lo, hi)))
beat, clear = [r["date"] for r in rows if r["ex2"] > 0], [r["date"] for r in rows if r["tr2"] >= r["hur2"]]
print("dates that beat SPY over two years:", beat[0], "to", beat[-1], len(beat), "| cleared the hurdle:", clear[0], clear[-1], len(clear))
