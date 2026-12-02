#!/usr/bin/env python3
"""HINDSIGHT tables for staging/retrospective/ADBE/FINDINGS.md: each class's and period's outcomes, read from the outcome.json files
(labels, never inputs) and the analysis.json files. Prints Markdown.

    python3 retro/generators/adbe/findings_tables.py [--from 2008-01-01] [--to 2009-12-31]
"""
import argparse
import glob
import json
import os
import statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ap = argparse.ArgumentParser()
ap.add_argument("--from", dest="frm", default="2008-01-01")
ap.add_argument("--to", default="2009-12-31")
a = ap.parse_args()
rows = []
for d in sorted(glob.glob(os.path.join(ROOT, "staging", "retrospective", "ADBE", "20*"))):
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
for lab, lo, hi in (("2008 H1", "2008-01-01", "2008-06-30"), ("2008 H2", "2008-07-01", "2008-12-31"), ("2009 H1", "2009-01-01", "2009-06-30"),
                    ("2009 H2", "2009-07-01", "2009-12-31")):
    print(summary(lab, [r for r in rows if lo <= r["d"] <= hi]))
print(summary("all", rows))
print()
lands = {}
for r in rows:
    lands[(r["cls"], r["land"])] = lands.get((r["cls"], r["land"]), 0) + 1
print("2-year scenario landing by class: " + ", ".join(f"{c} {l} {n}" for (c, l), n in sorted(lands.items(), key=lambda x: (x[0][0], str(x[0][1])))))
