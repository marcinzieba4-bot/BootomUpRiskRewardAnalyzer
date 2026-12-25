#!/usr/bin/env python3
"""HINDSIGHT. Spearman ranks and floor split for FINDINGS.md, GLW 2010-2013, from outcome.json (labels, never inputs).

    python3 retro/generators/glw/findings_ranks_2010.py [YEARS, default 2010,2011,2012,2013]
"""
import glob
import json
import os
import re
import statistics
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
YEARS = (sys.argv[1] if len(sys.argv) > 1 else "2010,2011,2012,2013").split(",")
R = []
for f in sorted(glob.glob(os.path.join(REPO, "staging", "retrospective", "GLW", "20*", "outcome.json"))):
    a, o = json.load(open(f.replace("outcome.json", "analysis.json"))), json.load(open(f))
    if a["as_of"][:4] not in YEARS or not o["horizons"].get("2y"):          # a window still open has no two-year return
        continue
    m = open(f.replace("outcome.json", "model.py"), encoding="utf-8").read()
    x, h, e = a["metrics"], o["horizons"]["2y"], float(re.search(r"^EPP_TODAY_EPS\s+= ([\d.]+)", m, re.M)[1])
    if a["as_of"][:4] in YEARS:
        R.append({"d": a["as_of"], "r": h["total_return_pct"], "x": h["excess_pct"], "ok": h["total_return_pct"] >= h["hurdle_pct"], "price": a["price"], "P/E": a["price"] / e, "ratio B": x["ratio_b"], "EPP gap": x["epp_gap_pct"],
                  "adjusted gap": x["adj_gap"], "proxy": x["proxy_composite"], "BASE growth": float(re.search(r"^FWD_GUIDE\s+= \(([-\d.]+)", m, re.M)[1])})


def rank(v):
    s = sorted(v)
    return [s.index(z) + (s.count(z) - 1) / 2 for z in v]


def rho(k, rs):
    a, b = rank([z[k] for z in rs]), rank([z["r"] for z in rs])
    ma, mb = statistics.mean(a), statistics.mean(b)
    va, vb = sum((p - ma) ** 2 for p in a), sum((q - mb) ** 2 for q in b)
    return sum((p - ma) * (q - mb) for p, q in zip(a, b)) / (va * vb) ** 0.5 if va and vb else float("nan")


for n, rs in [("all", R)] + [(y, [z for z in R if z["d"][:4] == y]) for y in YEARS]:
    print(n, len(rs), {k: round(rho(k, rs), 2) for k in ("price", "P/E", "ratio B", "EPP gap", "adjusted gap", "proxy", "BASE growth")})
for n, rs in (("at or under the floor", [z for z in R if z["EPP gap"] <= 0]), ("above it", [z for z in R if z["EPP gap"] > 0])):
    if not rs:
        print(n, 0)
        continue
    print(n, len(rs), "median", statistics.median_high([z["r"] for z in rs]), "cleared", sum(z["ok"] for z in rs), "beat", sum(z["x"] > 0 for z in rs), {y: sum(z["d"][:4] == y for z in rs) for y in YEARS})
