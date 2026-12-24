#!/usr/bin/env python3
"""Hindsight tables for the 2022-2026 part of staging/retrospective/AXP/FINDINGS.md from the outcome.json files (labels, never inputs).
Horizons end at the outcome run's date, so only the earlier dates have each one; every count says how many dates had it."""
import glob, json, os, statistics as st
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
R = []
for f in sorted(glob.glob(os.path.join(REPO, "staging/retrospective/AXP/202[2-6]-*/outcome.json"))):
    o = json.load(open(f)); a = json.load(open(f.replace("outcome.json", "analysis.json")))
    h = o["horizons"]
    g = lambda k, x: (h.get(k) or {}).get(x)
    R.append(dict(d=o["as_of"], tier=a["legacy_signal_short"], cls=a["classification"]["price_state"],
                  **{f"tr{k}": g(k, "total_return_pct") for k in ("6m", "1y", "2y", "3y")},
                  **{f"ex{k}": g(k, "excess_pct") for k in ("6m", "1y", "2y", "3y")}, hur=g("2y", "hurdle_pct"),
                  hit=(o.get("call_check_2y") or {}).get("hit"), land=o.get("scenario_landing_2y")))
assert len(R) == 256
print("horizons:", {k: sum(r[f"tr{k}"] is not None for r in R) for k in ("6m", "1y", "2y", "3y")},
      "last 2y date", max((r["d"] for r in R if r["tr2y"] is not None), default=None))


def cell(rs, k):
    rs = [r for r in rs if r[f"tr{k}"] is not None]
    if not rs:
        return "-"
    return (f"{st.median([r[f'tr{k}'] for r in rs]):+.1f}% / {st.median([r[f'ex{k}'] for r in rs]):+.1f}pp, "
            f"{sum(r[f'ex{k}'] > 0 for r in rs)} of {len(rs)}")


GROUPS = [("class CHEAP", lambda r: r["cls"] == "CHEAP"), ("class FAIR", lambda r: r["cls"] == "FAIR"),
          ("class RICH", lambda r: r["cls"] == "RICH"),
          ("2022", lambda r: r["d"] < "2023"), ("2023", lambda r: "2023" <= r["d"] < "2024"), ("2024", lambda r: "2024" <= r["d"] < "2025"),
          ("2025", lambda r: "2025" <= r["d"] < "2026"), ("2026", lambda r: r["d"] >= "2026"),
          ("2022-2023 CHEAP", lambda r: r["d"] < "2024" and r["cls"] == "CHEAP"),
          ("2022-2023 FAIR", lambda r: r["d"] < "2024" and r["cls"] == "FAIR"),
          ("2022-2023 RICH", lambda r: r["d"] < "2024" and r["cls"] == "RICH"),
          ("tier ACCUMULATE", lambda r: r["tier"] == "ACCUMULATE"), ("tier WATCHLIST", lambda r: r["tier"] == "WATCHLIST"),
          ("tier AVOID", lambda r: r["tier"] == "AVOID"), ("all", lambda r: True)]
print("| Group | Dates | 6m total / excess (median), beat | 1y total / excess (median), beat | 2y total / excess (median), beat | "
      "3y total / excess (median), beat | 2y call hit |")
print("|---|---|---|---|---|---|---|")
for lab, fn in GROUPS:
    rs = [r for r in R if fn(r)]
    if not rs:
        continue
    hits = [r for r in rs if r["hit"] is not None]
    print(f"| {lab} | {len(rs)} | {cell(rs, '6m')} | {cell(rs, '1y')} | {cell(rs, '2y')} | {cell(rs, '3y')} | "
          f"{sum(bool(r['hit']) for r in hits)} of {len(hits)} |")
w2 = [r for r in R if r["tr2y"] is not None]
print("2-yr scenario landing:", ", ".join(f"{k} {sum(r['land'] == k for r in w2)}" for k in ("BEAR", "BASE", "BULL", "XBULL")),
      f"(of {len(w2)}); cleared the 2-yr hurdle: {sum(r['tr2y'] >= r['hur'] for r in w2)}")
