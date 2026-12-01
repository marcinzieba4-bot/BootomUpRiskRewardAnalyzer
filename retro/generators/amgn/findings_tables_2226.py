#!/usr/bin/env python3
"""HINDSIGHT. Tables for staging/retrospective/AMGN/FINDINGS.md (section "2022-2026") from outcome.json (labels, never inputs):
returns by class, by year and by current-FY EPS anchor, at the 2-year horizon where it has elapsed and at the 1-year and 6-month
horizons for the later dates (outcomes for late-2026 dates are short or empty).

    python3 retro/generators/amgn/findings_tables_2226.py

Run it only after the batch's build, validation outputs, README section and firewall result are committed and pushed, and
`retro_tool.py outcome` has written the outcomes (retro/README.md, "Adding dates"). Nothing it prints may feed a fact sheet,
a builder or a rule.
"""
import collections
import glob
import json
import os
import re
import statistics

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows = []
for d in sorted(glob.glob(os.path.join(REPO, "staging", "retrospective", "AMGN", "202[2-6]-*"))):
    a = json.load(open(os.path.join(d, "analysis.json")))
    o = json.load(open(os.path.join(d, "outcome.json")))
    m = open(os.path.join(d, "model.py"), encoding="utf-8").read()
    hz = o.get("horizons", {})
    r = {"d": a["as_of"], "cls": a["classification"]["price_state"], "tier": a["legacy_signal_short"],
         "fy": re.search(r"^FY_E, FY_E_S.*?'(FY\d{4}E)'", m, re.M).group(1)}
    for h in ("6m", "1y", "2y"):
        x = hz.get(h)
        if x and x.get("total_return_pct") is not None:
            r[h] = (x["total_return_pct"], x["benchmark_total_return_pct"], x["hurdle_pct"])
    w = o.get("within_2y") or {}
    r["avg"] = w.get("return_to_avg_price_m12_m24_pct")
    r["held"] = (o.get("call_check_2y") or {}).get("hit")
    rows.append(r)


def line(name, rs, h):
    rs = [r for r in rs if h in r]
    if not rs:
        return
    held = [r for r in rs if r["held"] is not None] if h == "2y" else []
    print(f"| {name} | {h} | {len(rs)} | {statistics.median(r[h][0] for r in rs):+.1f}% | "
          f"{sum(r[h][0] >= r[h][2] for r in rs)} | {sum(r[h][0] > r[h][1] for r in rs)} | "
          f"{(str(sum(bool(r['held']) for r in held)) + ' of ' + str(len(held))) if held else '-'} |")


print("| Group | Horizon | Dates with the horizon | Median total return | Cleared the 15%/yr hurdle | Beat SPY | Call held (2 yr) |")
print("|---|---|---|---|---|---|---|")
for h in ("2y", "1y", "6m"):
    for c in ("CHEAP", "FAIR", "RICH"):
        line(c, [r for r in rows if r["cls"] == c], h)
    line("all", rows, h)
print()
for h in ("2y", "1y"):
    for y in ("2022", "2023", "2024", "2025", "2026"):
        line(y, [r for r in rows if r["d"].startswith(y)], h)
print()
for fy in sorted({r["fy"] for r in rows}):
    line(fy, [r for r in rows if r["fy"] == fy], "1y")
print()
print("dates without a 6m / 1y / 2y outcome:", sum("6m" not in r for r in rows), sum("1y" not in r for r in rows),
      sum("2y" not in r for r in rows))
print("CHEAP dates:", [(r["d"], r.get("2y", (None,))[0]) for r in rows if r["cls"] == "CHEAP"])
two = [r for r in rows if "2y" in r]
if two:
    lo, hi = min(two, key=lambda r: r["2y"][0]), max(two, key=lambda r: r["2y"][0])
    print("2y lowest:", lo["d"], lo["2y"][0], "highest:", hi["d"], hi["2y"][0])
print("tiers:", collections.Counter(r["tier"] for r in rows))
