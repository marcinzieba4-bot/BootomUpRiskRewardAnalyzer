#!/usr/bin/env python3
"""Hindsight tables for staging/retrospective/AXP/FINDINGS.md from the outcome.json files (labels, never inputs)."""
import glob, json, os, statistics as st
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
R = []
for f in sorted(glob.glob(os.path.join(REPO, "staging/retrospective/AXP/20*/outcome.json"))):
    o = json.load(open(f)); a = json.load(open(f.replace("outcome.json", "analysis.json")))
    h = o["horizons"]
    R.append(dict(d=o["as_of"], tier=a["legacy_signal_short"], cls=a["classification"]["price_state"], tr2=h["2y"]["total_return_pct"],
                  ex2=h["2y"]["excess_pct"], hur=h["2y"]["hurdle_pct"], tr3=h["3y"]["total_return_pct"], ex3=h["3y"]["excess_pct"],
                  avg=o["within_2y"]["return_to_avg_price_m12_m24_pct"], hit=o["call_check_2y"]["hit"], land=o["scenario_landing_2y"]))
GROUPS = [("2008-01-04 to 2008-01-25 (FY06's $3.01, then the FY2007 range)", lambda r: r["d"] < "2008-01-29"),
          ("2008-01-30 to 2008-07-18 (FY08E $3.56, the 4-6% guide)", lambda r: "2008-01-29" <= r["d"] < "2008-07-22"),
          ("2008-07-23 to 2009-01-23 (the guide withdrawn, FY07's $3.39)", lambda r: "2008-07-22" <= r["d"] < "2009-01-27"),
          ("2009-01-28 to 2009-12-31 (FY08's $2.42, then $2.48)", lambda r: r["d"] >= "2009-01-27"),
          ("tier BUY", lambda r: r["tier"] == "BUY"), ("tier ACCUMULATE", lambda r: r["tier"] == "ACCUMULATE"),
          ("tier WATCHLIST", lambda r: r["tier"] == "WATCHLIST"), ("all (class CHEAP)", lambda r: True)]
print("| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |")
print("|---|---|---|---|---|---|---|---|")
for lab, fn in GROUPS:
    rs = [r for r in R if fn(r)]
    t = [r["tr2"] for r in rs]
    print(f"| {lab} | {len(rs)} | {st.median(t):+.1f}% | {min(t):+.1f}% to {max(t):+.1f}% | {sum(r['tr2'] >= r['hur'] for r in rs)} | "
          f"{sum(r['ex2'] > 0 for r in rs)} | {st.median([r['avg'] for r in rs]):+.1f}% | {sum(bool(r['hit']) for r in rs)} |")
t3 = [r for r in R if r["tr3"] is not None]
print(f"\n3y ({len(t3)} dates): median {st.median([r['tr3'] for r in t3]):+.1f}%, beat SPY {sum(r['ex3'] > 0 for r in t3)}; "
      f"2-yr scenario landing: " + ", ".join(f"{k} {sum(r['land'] == k for r in R)}" for k in ("BEAR", "BASE", "BULL", "XBULL")))
