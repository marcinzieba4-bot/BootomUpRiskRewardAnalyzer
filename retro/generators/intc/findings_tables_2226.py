#!/usr/bin/env python3
"""HINDSIGHT tables for staging/retrospective/INTC/FINDINGS.md: the point-in-time class of each 2022-2026 date against its outcome.
Reads outcome.json (labels) after every model was built and validated; nothing here is an input to any model. Horizons not yet reached
(computed 2026-12-02) are left out of each column's count.

    python3 retro/generators/intc/findings_tables_2226.py
"""
import glob, json, os, statistics as st
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows = []
for d in sorted(x for y in ("2022", "2023", "2024", "2025", "2026") for x in glob.glob(os.path.join(REPO, f"staging/retrospective/INTC/{y}-*/"))):
    a, o = json.load(open(d + "analysis.json")), json.load(open(d + "outcome.json"))
    h = o.get("horizons", {})
    g = lambda k, f: (h.get(k) or {}).get(f)
    rows.append(dict(date=a["as_of"], cls=a["classification"]["price_state"], tier=a["legacy_signal_short"],
                     ex1=g("1y", "excess_pct"), ex2=g("2y", "excess_pct"), tr1=g("1y", "total_return_pct")))
med = lambda v: (f"{round(st.median(v), 1):+}" if v else "n/a")


def table(key):
    print(f"| {key} | n | n with 1y | median 1y excess | 1y beat SPY | n with 2y | median 2y excess | 2y beat SPY |")
    print("|---|---|---|---|---|---|---|---|")
    for k in sorted({r[key] for r in rows}):
        g = [r for r in rows if r[key] == k]
        e1 = [r["ex1"] for r in g if r["ex1"] is not None]
        e2 = [r["ex2"] for r in g if r["ex2"] is not None]
        print(f"| {k} | {len(g)} | {len(e1)} | {med(e1)} | {sum(x > 0 for x in e1)} | {len(e2)} | {med(e2)} | {sum(x > 0 for x in e2)} |")
    print()


table("cls"); table("tier")
for y in ("2022", "2023", "2024", "2025", "2026"):
    g = [r for r in rows if r["date"].startswith(y)]
    e1 = [r["ex1"] for r in g if r["ex1"] is not None]
    e2 = [r["ex2"] for r in g if r["ex2"] is not None]
    print(f"{y}: {len(g)} dates, classes {dict((k, sum(r['cls'] == k for r in g)) for k in sorted({r['cls'] for r in g}))}, "
          f"median 1y excess {med(e1)} (n={len(e1)}), median 2y excess {med(e2)} (n={len(e2)})")
