#!/usr/bin/env python3
"""HINDSIGHT tables for staging/retrospective/UBER/FINDINGS.md: each class's and period's outcomes, read from the outcome.json files
(labels, never inputs) and the analysis.json files. Prints Markdown.

    python3 retro/generators/uber/findings_tables.py [--from 2026-02-01] [--to 2026-12-31]
"""
import argparse
import glob
import json
import os
import statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ap = argparse.ArgumentParser()
ap.add_argument("--from", dest="frm", default="2026-02-01")
ap.add_argument("--to", default="2026-12-31")
a = ap.parse_args()
rows = []
for d in sorted(glob.glob(os.path.join(ROOT, "staging", "retrospective", "UBER", "20*"))):
    day = os.path.basename(d)
    if not (a.frm <= day <= a.to) or not os.path.exists(os.path.join(d, "outcome.json")):
        continue
    an = json.load(open(os.path.join(d, "analysis.json"), encoding="utf-8"))
    oc = json.load(open(os.path.join(d, "outcome.json"), encoding="utf-8"))
    h = oc["horizons"]
    g = lambda k, f: h.get(k, {}).get(f)
    rows.append(dict(d=day, cls=an["classification"]["price_state"], tier=an["legacy_signal_short"], price=an["price"],
                     r1=g("1y", "total_return_pct"), x1=g("1y", "excess_pct"), r2=g("2y", "total_return_pct"), x2=g("2y", "excess_pct"),
                     r3=g("3y", "total_return_pct"), x3=g("3y", "excess_pct"),
                     avg=oc["within_2y"].get("return_to_avg_price_m12_m24_pct"), dd=oc["within_2y"].get("max_drawdown_pct"),
                     land=oc.get("scenario_landing_2y"), hit=oc.get("call_check_2y", {}).get("hit")))


def fmt(v):
    return "n/a" if v is None else f"{v:+.1f}"


def summary(label, rs):
    m = lambda k: (st.median([r[k] for r in rs if r[k] is not None]) if any(r[k] is not None for r in rs) else None)
    hits = [r["hit"] for r in rs if r["hit"] is not None]
    return (f"| {label} | {len(rs)} | {fmt(m('r1'))} | {fmt(m('x1'))} | {fmt(m('r2'))} | {fmt(m('x2'))} | {fmt(m('r3'))} | "
            f"{fmt(m('x3'))} | {fmt(m('avg'))} | {fmt(m('dd'))} | {sum(hits)}/{len(hits)} |")


print("| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for cls in sorted({r["cls"] for r in rows}):
    print(summary(f"{cls}", [r for r in rows if r["cls"] == cls]))
for lab, lo, hi in [(f"{y} H{h}", f"{y}-{'01' if h == 1 else '07'}-01", f"{y}-{'06-30' if h == 1 else '12-31'}")
                    for y in range(int(a.frm[:4]), int(a.to[:4]) + 1) for h in (1, 2)]:
    print(summary(lab, [r for r in rows if lo <= r["d"] <= hi]))
print(summary("all", rows))
print()
lands = {}
for r in rows:
    lands[(r["cls"], r["land"])] = lands.get((r["cls"], r["land"]), 0) + 1
print("2-year scenario landing by class: " + ", ".join(f"{c} {l} {n}" for (c, l), n in sorted(lands.items(), key=lambda x: (x[0][0], str(x[0][1])))))

# UBER only: no window of a year or more has closed, so the six-month results and the way to the last completed close are printed too
import sys  # noqa: E402

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402

px, spy = retro_tool.fetch_prices("UBER")[0], retro_tool.fetch_prices("SPY")[0]
last = max(set(px) & set(spy))
six, now = [], []
for r in rows:
    with open(os.path.join(ROOT, "staging", "retrospective", "UBER", r["d"], "outcome.json"), encoding="utf-8") as fh:
        h6 = json.load(fh)["horizons"].get("6m")
    if h6:
        six.append((r["d"], h6["total_return_pct"], h6["excess_pct"]))
    now.append((r["d"], (px[last] / px[r["d"]] - 1) * 100, ((px[last] / px[r["d"]]) - (spy[last] / spy[r["d"]])) * 100))
for lab, v in (("six months", six), (f"to {last} (price only, both legs)", now)):
    print(f"{lab}: {len(v)} dates, {v[0][0]} to {v[-1][0]}; median {st.median(x[1] for x in v):+.1f}%, vs SPY {st.median(x[2] for x in v):+.1f} points; "
          f"{sum(x[1] > 0 for x in v)} above zero, {sum(x[2] > 0 for x in v)} ahead of SPY; range {min(x[1] for x in v):+.1f}% to {max(x[1] for x in v):+.1f}%")
low = min((c, d) for d, c in px.items() if d >= rows[0]["d"])
print(f"lowest close since the first date: ${low[0]:.2f} on {low[1]}; last close ${px[last]:.2f}")
