#!/usr/bin/env python3
"""Hindsight tables for the 2014-2017 part of staging/retrospective/AXP/FINDINGS.md from the outcome.json files (labels, never inputs)."""
import glob, json, os, statistics as st
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
R = []
for f in sorted(glob.glob(os.path.join(REPO, "staging/retrospective/AXP/201[4-7]-*/outcome.json"))):
    o = json.load(open(f)); a = json.load(open(f.replace("outcome.json", "analysis.json")))
    h = o["horizons"]
    R.append(dict(d=o["as_of"], tier=a["legacy_signal_short"], cls=a["classification"]["price_state"], tr2=h["2y"]["total_return_pct"],
                  ex2=h["2y"]["excess_pct"], hur=h["2y"]["hurdle_pct"], tr3=h["3y"]["total_return_pct"], ex3=h["3y"]["excess_pct"],
                  avg=o["within_2y"]["return_to_avg_price_m12_m24_pct"], hit=o["call_check_2y"]["hit"], land=o["scenario_landing_2y"]))
assert len(R) == 209
GROUPS = [("2014 (FY12's $4.40, then FY13's $4.91)", lambda r: r["d"] < "2015-01-01"),
          ("2015 (FY14's $5.56, then the FY2015 range from 2015-10-22)", lambda r: "2015-01-01" <= r["d"] < "2016-01-01"),
          ("2016 (the FY2016 ranges from 2016-01-22)", lambda r: "2016-01-01" <= r["d"] < "2017-01-01"),
          ("2017 (the FY2017 ranges from 2017-01-20)", lambda r: r["d"] >= "2017-01-01"),
          ("class CHEAP", lambda r: r["cls"] == "CHEAP"), ("class FAIR", lambda r: r["cls"] == "FAIR"),
          ("class RICH", lambda r: r["cls"] == "RICH"),
          ("tier BUY", lambda r: r["tier"] == "BUY"), ("tier ACCUMULATE", lambda r: r["tier"] == "ACCUMULATE"),
          ("tier WATCHLIST", lambda r: r["tier"] == "WATCHLIST"), ("tier AVOID", lambda r: r["tier"] == "AVOID"),
          ("all", lambda r: True)]
print("| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |")
print("|---|---|---|---|---|---|---|---|")
for lab, fn in GROUPS:
    rs = [r for r in R if fn(r)]
    t = [r["tr2"] for r in rs]
    held = sum(bool(r["hit"]) for r in rs if r["hit"] is not None)
    print(f"| {lab} | {len(rs)} | {st.median(t):+.1f}% | {min(t):+.1f}% to {max(t):+.1f}% | {sum(r['tr2'] >= r['hur'] for r in rs)} | "
          f"{sum(r['ex2'] > 0 for r in rs)} | {st.median([r['avg'] for r in rs]):+.1f}% | {held} of {sum(r['hit'] is not None for r in rs)} |")
t3 = [r for r in R if r["tr3"] is not None]
print(f"\n3y ({len(t3)} dates): median {st.median([r['tr3'] for r in t3]):+.1f}%, beat SPY {sum(r['ex3'] > 0 for r in t3)}; "
      f"2-yr scenario landing: " + ", ".join(f"{k} {sum(r['land'] == k for r in R)}" for k in ("BEAR", "BASE", "BULL", "XBULL")))
for c in ("CHEAP", "FAIR", "RICH"):
    rs = [r for r in R if r["cls"] == c]
    print(c, "2y excess median %+.1fpp" % st.median([r["ex2"] for r in rs]), "3y median %+.1f%%" % st.median([r["tr3"] for r in rs if r["tr3"] is not None]))
