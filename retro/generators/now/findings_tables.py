#!/usr/bin/env python3
"""HINDSIGHT. Tables for staging/retrospective/NOW/FINDINGS.md from outcome.json (labels, never inputs): returns by class and
legacy tier, by latest print, per year, the 3-year line and the Spearman ranks of the point-in-time metrics.

    python3 retro/generators/now/findings_tables.py 2012,2013,2014,2015,2016,2017

Run it only after the batch's build, validation outputs, README section and firewall result are committed and pushed, and
`retro_tool.py outcome` has written the outcomes (retro/README.md, "Adding dates"). Nothing it prints may feed a fact sheet,
a builder or a rule.
"""
import glob
import json
import os
import re
import statistics
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows, pending = [], []
for d in sorted(x for x in glob.glob(os.path.join(REPO, "staging", "retrospective", "NOW", "20*"))
                if os.path.basename(x)[:4] in sys.argv[1].split(",")):
    a = json.load(open(os.path.join(d, "analysis.json")))
    if not os.path.exists(os.path.join(d, "outcome.json")):
        pending.append(os.path.basename(d))
        continue
    o = json.load(open(os.path.join(d, "outcome.json")))
    m = open(os.path.join(d, "model.py"), encoding="utf-8").read()
    lq = re.search(r"LATEST\s+= \{'quarter': '(Q\d \d{4})'", m).group(1)
    rows.append(dict(d=os.path.basename(d), a=a, o=o, q=lq))


def g(r, k):
    h = r["o"]["horizons"].get(k)
    return h["total_return_pct"] if h else None


def spearman(x, y):
    def rank(v):
        s = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(s):
            j = i
            while j + 1 < len(s) and v[s[j + 1]] == v[s[i]]:
                j += 1
            for k in range(i, j + 1):
                r[s[k]] = (i + j) / 2
            i = j + 1
        return r
    rx, ry = rank(x), rank(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else float("nan")


print("pending (no 2-year horizon or no outcome):", pending)
for yr in sys.argv[1].split(","):
    R = [r for r in rows if r["d"].startswith(yr)]
    if not R:
        continue
    print(f"\n## {yr} ({len(R)} dates)\n")
    print("| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |")
    print("|---|---|---|---|---|---|---|---|")
    groups = {}
    for r in R:
        groups.setdefault(f"class {r['a']['classification']['price_state']}, legacy tier {r['a']['legacy_signal_short']}", []).append(r)
    for r in R:
        groups.setdefault(f"latest print {r['q']}", []).append(r)
    for name, G in groups.items():
        v = [g(r, "2y") for r in G if g(r, "2y") is not None]
        if not v:
            continue
        G = [r for r in G if g(r, "2y") is not None]
        hurdle = sum(1 for r in G if g(r, "2y") >= r["o"]["horizons"]["2y"]["hurdle_pct"])
        beat = sum(1 for r in G if r["o"]["horizons"]["2y"]["excess_pct"] > 0)
        avg = [r["o"]["within_2y"]["return_to_avg_price_m12_m24_pct"] for r in G]
        held = sum(1 for r in G if r["o"]["call_check_2y"]["hit"])
        span = f" ({G[0]['d']} to {G[-1]['d']})" if name.startswith("latest") else ""
        print(f"| {name}{span} | {len(G)} | {statistics.median_high(v):+.1f}% | {min(v):+.1f}% to {max(v):+.1f}% | {hurdle} | {beat} | "
              f"{statistics.median_high(avg):+.1f}% | {held} |")
    v3 = [g(r, "3y") for r in R if g(r, "3y") is not None]
    if v3:
        print(f"\n3-year: {min(v3):+.1f}% to {max(v3):+.1f}% (median {statistics.median_high(v3):+.1f}%), cleared the 3-yr hurdle "
              f"{sum(1 for r in R if g(r, '3y') is not None and g(r, '3y') >= r['o']['horizons']['3y']['hurdle_pct'])}, beat SPY "
              f"{sum(1 for r in R if g(r, '3y') is not None and r['o']['horizons']['3y']['excess_pct'] > 0)}")
    dd = [r["o"]["within_2y"]["max_drawdown_pct"] for r in R if r["o"].get("within_2y")]
    land = {}
    for r in R:
        land[r["o"].get("scenario_landing_2y")] = land.get(r["o"].get("scenario_landing_2y"), 0) + 1
    print(f"max drawdown within 2y: {min(dd):+.1f}% to {max(dd):+.1f}%; 2-yr landing: {land}")
R = [r for r in rows if g(r, "2y") is not None]
y2 = [g(r, "2y") for r in R]
avg = [r["o"]["within_2y"]["return_to_avg_price_m12_m24_pct"] for r in R]
for lab, f in [("price", lambda r: r["a"]["price"]),
               ("epp_gap", lambda r: r["a"]["metrics"]["epp_gap_pct"]), ("ratio_b", lambda r: r["a"]["metrics"]["ratio_b"]),
               ("adj_gap", lambda r: r["a"]["metrics"]["adj_gap"]), ("proxy", lambda r: r["a"]["metrics"]["proxy_composite"])]:
    try:
        x = [f(r) for r in R]
        print(f"Spearman {lab}: 2y {spearman(x, y2):+.2f}, m12-24 {spearman(x, avg):+.2f}")
    except (KeyError, TypeError) as e:
        print(lab, "n/a", e)
