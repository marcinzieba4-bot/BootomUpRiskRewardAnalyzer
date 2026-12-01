#!/usr/bin/env python3
"""HINDSIGHT. Tables for staging/retrospective/AMGN/FINDINGS.md (section "2018-2021") from outcome.json (labels, never inputs):
2-year returns by class, by year and by current-FY EPS anchor.

    python3 retro/generators/amgn/findings_tables_1821.py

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
for d in sorted(glob.glob(os.path.join(REPO, "staging", "retrospective", "AMGN", "20[12][0-9]-*"))):
    if os.path.basename(d) < "2018" or os.path.basename(d) > "2021-12-31":
        continue
    a = json.load(open(os.path.join(d, "analysis.json")))
    o = json.load(open(os.path.join(d, "outcome.json")))
    m = open(os.path.join(d, "model.py"), encoding="utf-8").read()
    h2 = o["horizons"]["2y"]
    rows.append({"d": a["as_of"], "cls": a["classification"]["price_state"], "tier": a["legacy_signal_short"],
                 "ret": h2["total_return_pct"], "spy": h2["benchmark_total_return_pct"], "hurdle": h2["hurdle_pct"],
                 "held": o["call_check_2y"]["hit"], "avg": o["within_2y"]["return_to_avg_price_m12_m24_pct"],
                 "dd": o["within_2y"]["max_drawdown_pct"], "land": o["scenario_landing_2y"],
                 "fy": re.search(r"^FY_E, FY_E_S.*?'(FY\d{4}E)'", m, re.M).group(1)})


def line(name, rs):
    if not rs:
        return
    print(f"| {name} | {len(rs)} | {statistics.median(r['ret'] for r in rs):+.1f}% | {sum(r['held'] for r in rs)} | "
          f"{sum(r['ret'] >= r['hurdle'] for r in rs)} | {sum(r['ret'] > r['spy'] for r in rs)} | "
          f"{statistics.median(r['avg'] for r in rs):+.1f}% |")


print("| Class | Dates | Median 2-yr total return | Call held (2 yr) | Cleared the 15%/yr hurdle | Beat SPY | Median return to the "
      "months 12-24 average price |")
print("|---|---|---|---|---|---|---|")
for c in ("CHEAP", "FAIR", "RICH"):
    line(c, [r for r in rows if r["cls"] == c])
line("all", rows)
print()
for y in ("2018", "2019", "2020", "2021"):
    line(y, [r for r in rows if r["d"].startswith(y)])
print()
for fy in sorted({r["fy"] for r in rows}):
    line(fy, [r for r in rows if r["fy"] == fy])
print()
print("landing:", collections.Counter(r["land"] for r in rows))
print("FAIR dates:", [(r["d"], r["ret"]) for r in rows if r["cls"] == "FAIR"])
lo = min(rows, key=lambda r: r["ret"])
hi = max(rows, key=lambda r: r["ret"])
print("lowest:", lo["d"], lo["ret"], "highest:", hi["d"], hi["ret"])
print("max drawdown median:", statistics.median(r["dd"] for r in rows))
