#!/usr/bin/env python3
"""HINDSIGHT tables for staging/retrospective/EBAY/FINDINGS.md: each class's and period's outcomes, read from the outcome.json files
(labels, never inputs) and the analysis.json files. Prints Markdown.

    python3 retro/generators/ebay/findings_tables.py [--from 2008-01-01] [--to 2009-12-31] [--groups]

--groups adds the thirds by adj gap, the split at the EPP floor premium's median, and rank correlations with the two-year return.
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
ap.add_argument("--groups", action="store_true")
a = ap.parse_args()
rows = []
for d in sorted(glob.glob(os.path.join(ROOT, "staging", "retrospective", "EBAY", "20*"))):
    day = os.path.basename(d)
    if not (a.frm <= day <= a.to) or not os.path.exists(os.path.join(d, "outcome.json")):
        continue
    an = json.load(open(os.path.join(d, "analysis.json"), encoding="utf-8"))
    oc = json.load(open(os.path.join(d, "outcome.json"), encoding="utf-8"))
    h = oc["horizons"]
    g = lambda k, f: h.get(k, {}).get(f)
    rows.append(dict(d=day, cls=an["classification"]["price_state"], tier=an["legacy_signal_short"], price=an["price"], m=an["metrics"],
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
if a.groups:
    R = [r for r in rows if r["r2"] is not None]


    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        out = [0.0] * len(v)
        i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
                j += 1
            for k in range(i, j + 1):
                out[o[k]] = (i + j) / 2
            i = j + 1
        return out


    def line(lab, rs, rng):
        print(f"| {lab} ({len(rs)} dates) | {rng} | {st.median(r['r2'] for r in rs):+.1f} | {st.median(r['x2'] for r in rs):+.1f} | {sum(r['x2'] > 0 for r in rs)}/{len(rs)} |")


    print()
    print("| grouping | range | 2y total % | 2y vs SPY | dates ahead of SPY at 2y |")
    print("|---|---|---|---|---|")
    for key, name in (("adj_gap", "adj gap"), ("epp_gap_pct", "premium over the EPP floor, %")):
        o = sorted(R, key=lambda r: -r["m"][key])
        n = len(o)
        for lab, rs in (("highest", o[:n // 3]), ("middle", o[n // 3:n - n // 3]), ("lowest", o[n - n // 3:])):
            line(f"{name}, {lab} third", rs, f"{rs[-1]['m'][key]:.2f} to {rs[0]['m'][key]:.2f}")
    print()
    for name, f in (("adj gap", lambda r: r["m"]["adj_gap"]), ("premium over the floor", lambda r: r["m"]["epp_gap_pct"]), ("price", lambda r: r["price"]),
                    ("ratio B", lambda r: r["m"]["ratio_b"])):
        x = rank([f(r) for r in R])
        print(name, *(f"{lab} {st.correlation(x, rank([r[k] for r in R])):+.2f}" for lab, k in (("2y", "r2"), ("2y vs SPY", "x2"))))
