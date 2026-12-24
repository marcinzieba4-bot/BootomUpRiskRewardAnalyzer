#!/usr/bin/env python3
"""HINDSIGHT tables for the 2022-2026 part of staging/retrospective/CSCO/FINDINGS.md: the point-in-time class of each date against its
outcome. Reads outcome.json (labels) after every model was built and validated; nothing here is an input to any model.

    python3 retro/generators/csco/findings_tables_2226.py
"""
import glob, json, os, statistics as st
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows = []
for d in sorted(x for x in glob.glob(os.path.join(REPO, "staging/retrospective/CSCO/20*/")) if x.rstrip("/")[-10:] >= "2022"):
    a, o = json.load(open(d + "analysis.json")), json.load(open(d + "outcome.json"))
    h = o["horizons"]
    y1, y2 = h.get("1y") or {}, h.get("2y") or {}
    rows.append(dict(date=a["as_of"], cls=a["classification"]["price_state"], tier=a["legacy_signal_short"], ex1=y1.get("excess_pct"), tr1=y1.get("total_return_pct"),
                     ex2=y2.get("excess_pct"), tr2=y2.get("total_return_pct"), hur2=y2.get("hurdle_pct"),
                     avg=o["within_2y"]["return_to_avg_price_m12_m24_pct"] if y2 else None, hit=(o.get("call_check_2y") or {}).get("hit"),
                     land=o.get("scenario_landing_2y"), gap=a["metrics"]["epp_gap_pct"], states=len(set(a["robustness_price_states"]))))
assert len(rows) == 259
med = lambda v: f"{st.median(v):+.1f}" if v else "—"


def line(name, g):
    g1, g2 = [r for r in g if r["ex1"] is not None], [r for r in g if r["ex2"] is not None]        # the closed one-year and two-year windows
    land = ", ".join(f"{k} {sum(r['land'] == k for r in g2)}" for k in sorted({r["land"] for r in g2})) or "—"
    print(f"| {name} | {len(g)} | {len(g1)} | {med([r['tr1'] for r in g1])} | {med([r['ex1'] for r in g1])} | {len(g2)} | {med([r['ex2'] for r in g2])} | "
          f"{med([r['tr2'] for r in g2])} | {sum(r['ex2'] > 0 for r in g2)} | {sum(r['tr2'] >= r['hur2'] for r in g2)} | {med([r['avg'] for r in g2])} | "
          f"{sum(bool(r['hit']) for r in g2)} | {land} |")


print("| dates | n | 1y closed | median 1y total return | median 1y excess | 2y closed | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | "
      "median to avg price m12-m24 | call_check hit | landings |")
print("|---|" + "---|" * 12)
line("all", rows)
for key in ("cls", "tier"):
    for k in sorted({r[key] for r in rows}):
        line(k, [r for r in rows if r[key] == k])
for y in ("2022", "2023", "2024", "2025", "2026"):
    line(y, [r for r in rows if r["date"].startswith(y)])
for name, lo, hi in (("FY22 guide $2.80-2.875", "2022-01-07", "2022-08-12"), ("FY23 guide $2.695-2.955", "2022-08-19", "2023-08-11"),
                     ("FY24 guide $3.255, $3.025", "2023-08-18", "2024-02-09"), ("FY24 guide $2.67, $2.485", "2024-02-16", "2024-08-09"),
                     ("FY25 guide $1.99-2.555", "2024-08-16", "2025-08-08"), ("FY26 guide $2.85-3.185", "2025-08-15", "2026-08-07"),
                     ("FY27 guide $4.03, $4.41", "2026-08-14", "2026-12-18"), ("BASE on a range below zero, FY24-FY25", "2023-11-17", "2024-11-08"),
                     ("RICH after the last FAIR of 2023", "2023-12-22", "2026-10-30")):
    line(name, [r for r in rows if lo <= r["date"] <= hi])
assert all(r["gap"] > 0 for r in rows)
for name, lo, hi in (("up to 40% above the floor", 0, 40), ("40-80% above the floor", 40, 80), ("more than 80% above the floor", 80, 999)):
    line(name, [r for r in rows if lo < r["gap"] <= hi])
for n in (1, 2, 3):
    line(f"robustness block: {n} price state{'s' if n > 1 else ''}", [r for r in rows if r["states"] == n])
line("RICH on every robustness line", [r for r in rows if r["cls"] == "RICH" and r["states"] == 1])
line("RICH on some lines only", [r for r in rows if r["cls"] == "RICH" and r["states"] > 1])
