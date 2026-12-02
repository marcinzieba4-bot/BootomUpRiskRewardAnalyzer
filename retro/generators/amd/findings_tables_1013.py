#!/usr/bin/env python3
"""HINDSIGHT. Tables for staging/retrospective/AMD/FINDINGS.md from outcome.json (labels, never inputs): 2-year returns by
class and legacy tier, by current-FY EPS and by latest print, per year, plus 3-year and drawdown lines.

    python3 retro/generators/amd/findings_tables_1013.py 2010,2011,2012,2013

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
for d in sorted(x for x in glob.glob(os.path.join(REPO, "staging", "retrospective", "AMD", "20*")) if os.path.basename(x)[:4] in sys.argv[1].split(",")):
    a = json.load(open(os.path.join(d, "analysis.json")))
    if not os.path.exists(os.path.join(d, "outcome.json")):
        pending.append(os.path.basename(d))
        continue
    o = json.load(open(os.path.join(d, "outcome.json")))
    m = open(os.path.join(d, "model.py"), encoding="utf-8").read()
    fye = re.search(r"^FY_E, FY_E_S, FY_H, FY_PREV = '(FY\d{4}E)'", m, re.M).group(1)
    e_now = float(re.search(r"^EPP_TODAY_EPS\s+= ([\d.]+)", m, re.M).group(1))
    fy = f"{fye[:2]}{fye[4:]} ${e_now:.3g}"
    lq = re.search(r"LATEST\s+= \{'quarter': '(Q\d \d{4})'", m).group(1)
    h2, h3 = o["horizons"].get("2y"), o["horizons"].get("3y")
    if not h2 or o.get("within_2y") is None or o.get("call_check_2y") is None:
        pending.append(a["as_of"])
        continue
    rows.append(dict(date=a["as_of"], price=a["price"], cls=a["classification"]["price_state"], tier=a["legacy_signal_short"], fy=fy,
                     lq=lq, r2=h2["total_return_pct"], x2=h2["excess_pct"], hu2=h2["hurdle_pct"],
                     r3=h3["total_return_pct"] if h3 else None, x3=h3["excess_pct"] if h3 else None, hu3=h3["hurdle_pct"] if h3 else None,
                     avg=o["within_2y"]["return_to_avg_price_m12_m24_pct"], dd=o["within_2y"]["max_drawdown_pct"],
                     hit=o["call_check_2y"]["hit"], land=o["scenario_landing_2y"], r1=o["horizons"]["1y"]["total_return_pct"],
                     x1=o["horizons"]["1y"]["excess_pct"], drift=o.get("profile_drift")))


def line(name, rs):
    med = statistics.median_high([r["r2"] for r in rs])
    return (f"| {name} ({rs[0]['date']} to {rs[-1]['date']}) | {len(rs)} | {med:+.1f}% | {min(r['r2'] for r in rs):+.1f}% to "
            f"{max(r['r2'] for r in rs):+.1f}% | {sum(r['r2'] >= r['hu2'] for r in rs)} | {sum(r['x2'] > 0 for r in rs)} | "
            f"{statistics.median_high([r['avg'] for r in rs]):+.1f}% | {sum(r['hit'] for r in rs)} |")


for yr in sys.argv[1].split(","):
    rs = [r for r in rows if r["date"].startswith(yr)]
    print(f"\n## {yr} ({len(rs)} dates)\n")
    print("| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |")
    print("|---|---|---|---|---|---|---|---|")
    for key in ("cls", "fy", "lq"):
        groups = {}
        for r in rs:
            k = f"class {r['cls']}, legacy tier {r['tier']}" if key == "cls" else (r[key] if key == "fy" else f"latest print {r[key]}")
            groups.setdefault(k, []).append(r)
        for k, gr in groups.items():
            print(line(k, gr))
    if not rs:
        continue
    r3s = [r for r in rs if r["r3"] is not None]
    print(f"3y ({len(r3s)} dates with one): {sum(r['r3'] >= r['hu3'] for r in r3s)} of {len(rs)} cleared, "
          f"{sum(r['x3'] > 0 for r in r3s)} beat SPY; range {min(r['r3'] for r in r3s):+.1f}% to {max(r['r3'] for r in r3s):+.1f}%"
          if r3s else "3y: none yet")
    print("1y range", min(r["r1"] for r in rs), max(r["r1"] for r in rs), "excess 2y", min(r["x2"] for r in rs), max(r["x2"] for r in rs))
    print("drawdown", min(r["dd"] for r in rs), max(r["dd"] for r in rs))
lands = {}
for r in rows:
    lands[r["land"]] = lands.get(r["land"], 0) + 1
print("landing", lands)
print("drift", {json.dumps(r["drift"], sort_keys=True)[:160] for r in rows})
for r in rows:
    print(r["date"], r["price"], r["cls"], r["fy"], r["lq"], r["r2"], r["x2"], r["hu2"], r["r3"], r["avg"], r["dd"], r["hit"], r["land"])
print("no 2-year horizon yet:", len(pending), pending[:1], pending[-1:])


def _rank(v):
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


def spearman(x, y):
    rx, ry = _rank(x), _rank(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    return cov / (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5


for yr in sys.argv[1].split(",") + [sys.argv[1]]:
    rs = [r for r in rows if r["date"][:4] in yr.split(",")]
    ms = {r["date"]: json.load(open(os.path.join(REPO, "staging", "retrospective", "AMD", r["date"], "analysis.json")))["metrics"] for r in rs}
    feats = {"entry price": [r["price"] for r in rs], "EPP gap": [ms[r["date"]]["epp_gap_pct"] for r in rs],
             "Ratio B": [ms[r["date"]]["ratio_b"] for r in rs], "adjusted gap": [ms[r["date"]]["adj_gap"] for r in rs],
             "proxy composite": [ms[r["date"]]["proxy_composite"] for r in rs]}
    print(yr, {k: (round(spearman(v, [r["r2"] for r in rs]), 2), round(spearman(v, [r["avg"] for r in rs]), 2)) for k, v in feats.items()})
