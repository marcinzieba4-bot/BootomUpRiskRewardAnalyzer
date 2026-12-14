#!/usr/bin/env python3
"""HINDSIGHT. Tables for staging/retrospective/KKR/FINDINGS.md from outcome.json (labels, never inputs): 2-year returns by regime (the
latest print and the current-FY EPS each model rests on), by class and legacy tier, scenario landings and 3-year lines.

    python3 retro/generators/kkr/findings_kkr.py 2014,2015,2016,2017       # (KKR 2014-2017; only the years asked are read)

Run it only after the batch's build, validation outputs, README section and firewall result are committed and pushed, and
`retro_tool.py outcome` has written the outcomes (retro/README.md, "Adding dates"). Nothing it prints may feed a fact sheet, a builder
or a rule.
"""
import collections
import glob
import json
import os
import re
import statistics as st
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows = []
for d in sorted(glob.glob(os.path.join(REPO, "staging", "retrospective", "KKR", "20*"))):
    if os.path.basename(d)[:4] not in sys.argv[1].split(","):
        continue
    if not os.path.exists(os.path.join(d, "outcome.json")):     # (KKR 2022-2026) no horizon elapsed yet: no outcome
        continue
    a = json.load(open(os.path.join(d, "analysis.json")))
    o = json.load(open(os.path.join(d, "outcome.json")))
    src = open(os.path.join(d, "model.py"), encoding="utf-8").read()
    q = re.search(r"'quarter': '(Q\d \d{4})'", src).group(1)
    eps = re.search(r"EPP_TODAY_EPS\s+= ([0-9.]+)", src).group(1)
    h = o["horizons"]
    g = lambda k, f: h[k][f] if k in h else None      # (KKR 2022-2026) a horizon that has not elapsed has no value
    rows.append(dict(d=a["as_of"], cls=a["classification"]["price_state"], tier=a["legacy_signal_short"], q=q, eps=eps,
                     r1=g("1y", "total_return_pct"), x1=g("1y", "excess_pct"),
                     r2=g("2y", "total_return_pct"), x2=g("2y", "excess_pct"), r3=g("3y", "total_return_pct"), x3=g("3y", "excess_pct"),
                     avg=o["within_2y"].get("return_to_avg_price_m12_m24_pct"), dd=o["within_2y"].get("max_drawdown_pct"),
                     hit=(o.get("call_check_2y") or {}).get("hit"), land=o.get("scenario_landing_2y")))


def m(xs):
    xs = [x for x in xs if x is not None]
    return f"{st.mean(xs):+.1f} (n={len(xs)})" if xs else "n/a"


def line(label, rs):
    c = collections.Counter(r["cls"] for r in rs)
    held = [r for r in rs if r["cls"] != "FAIR" and r["hit"] is not None]
    x2 = [r for r in rs if r["x2"] is not None]
    print(f"| {label} | {', '.join(f'{k} {v}' for k, v in c.most_common())} | {len(rs)} | {m([r['r1'] for r in rs])}% | "
          f"{m([r['x1'] for r in rs])} | {m([r['r2'] for r in rs])}% | {m([r['x2'] for r in rs])} | {m([r['avg'] for r in rs])}% | "
          f"{sum(r['x2'] > 0 for r in x2)}/{len(x2)} | {sum(bool(r['hit']) for r in held)}/{len(held)} |")


print("| Dates (latest print, anchor) | Class | n | 1y total | 1y vs SPY | 2y total | 2y vs SPY | m12-24 avg | beat SPY (2y) | call held |")
print("|---|---|---|---|---|---|---|---|---|---|")
groups = collections.OrderedDict()
for r in rows:
    groups.setdefault((r["q"], r["eps"]), []).append(r)
for (q, e), rs in groups.items():
    line(f"{rs[0]['d']} .. {rs[-1]['d']} ({q}, ${e})", rs)
print()
for k in ("cls", "tier"):
    for v in sorted({r[k] for r in rows}):
        rs = [r for r in rows if r[k] == v]
        print(f"{k} {v}: n={len(rs)} 1y {m([r['r1'] for r in rs])}% vs SPY {m([r['x1'] for r in rs])}; 2y {m([r['r2'] for r in rs])}% "
              f"vs SPY {m([r['x2'] for r in rs])}; 3y {m([r['r3'] for r in rs])}% vs SPY {m([r['x3'] for r in rs])}; held "
              f"{sum(bool(r['hit']) for r in rs)}; beat SPY 2y {sum((r['x2'] or 0) > 0 for r in rs)}; "
              f"landings {dict(collections.Counter(r['land'] for r in rs))}")
for y in sorted({r["d"][:4] for r in rows}):
    rs = [r for r in rows if r["d"][:4] == y]
    print(f"{y}: n={len(rs)} 1y {m([r['r1'] for r in rs])}% vs SPY {m([r['x1'] for r in rs])}; 2y {m([r['r2'] for r in rs])}% vs SPY "
          f"{m([r['x2'] for r in rs])}; drawdown {m([r['dd'] for r in rs])}%")
print(f"all: n={len(rows)} 1y {m([r['r1'] for r in rows])}% vs SPY {m([r['x1'] for r in rows])}; 2y {m([r['r2'] for r in rows])}% vs SPY "
      f"{m([r['x2'] for r in rows])}")
