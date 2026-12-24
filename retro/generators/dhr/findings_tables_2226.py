#!/usr/bin/env python3
"""HINDSIGHT. Tables for staging/retrospective/DHR/FINDINGS.md from outcome.json (labels, never inputs): 2-year returns by
class and legacy tier, by current-FY EPS and by latest print, per year, plus 3-year and drawdown lines.

    python3 retro/generators/dhr/findings_tables_2226.py 2022,2023,2024,2025,2026

Run it only after the batch's build, validation outputs, README section and firewall result are committed and pushed, and
`retro_tool.py outcome` has written the outcomes (retro/README.md, "Adding dates"). Nothing it prints may feed a fact sheet,
a builder or a rule.

(DHR 2014-2017) Yahoo's DHR series books the Fortive distribution twice, as the 1319:1000 split factor of 2016-07-05 and as a $24.56
"dividend" on the same day, so `retro_tool.py outcome` (which reads the split-adjusted closes on the AS_OF share basis and adds the
dividends) counts the Fortive shares twice for any horizon that spans 2016-07-05. The shared tool is left unchanged; this script removes
that one cash event (on the AS_OF share basis) from the 1-, 2- and 3-year total returns and their excess over SPY, and re-derives the
2-year call check by retro_tool's own rule. The m12-24 average price and the scenario landing use prices only and need no correction.

(DHR 2018-2021) No horizon of a 2018-2021 date spans 2016-07-05, so the correction is nil here (asserted by the count it prints); the
Envista split-off of 2019 was an exchange (no Yahoo factor, no cash event), and Yahoo books the 2023-10-02 Veralto distribution only as the
1128:1000 split factor, with no matching cash 'dividend' (checked in the series' events), so it is not double-counted.

(DHR 2022-2026) No horizon of a 2022-2026 date spans 2016-07-05, so the correction is nil (asserted by the count it prints); the Veralto
distribution, now the fact sheet's second distributions record, has no cash event in Yahoo's series, so only the Fortive one is removed.
"""
import glob
import json
import os
import re
import statistics
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool as T  # noqa: E402
CH = T.chart("DHR")
DIST = {x["effective"] for x in json.load(open(os.path.join(REPO, "retro", "facts", "DHR.json")))["distributions"]}
_, DIVS = T.fetch_prices("DHR")
DIST_CASH = {d: a for d, a in DIVS if d in DIST}
assert set(DIST_CASH) == {"2016-07-05"} and all(a > 5 for a in DIST_CASH.values()), DIST_CASH   # the double-booked distribution
# (DHR 2022-2026: the Veralto distribution of 2023-10-02 is booked as a split factor only)


def fixed(as_of, price, h):
    """A horizon's total return and excess without the distribution's 'dividend' (percentage points; None if no horizon)."""
    if not h:
        return None, None
    cut = sum(a * T.split_factor(CH, as_of) for d, a in DIST_CASH.items() if as_of < d <= h["date"]) / price * 100
    return round(h["total_return_pct"] - cut, 1), round(h["excess_pct"] - cut, 1)


def hit(cls, r, x, hu):
    return (r < hu and x < 0) if cls == "RICH" else ((r >= hu or x > 0) if cls == "CHEAP" else abs(x) <= 15)


rows, pending = [], []
for d in sorted(x for x in glob.glob(os.path.join(REPO, "staging", "retrospective", "DHR", "20*")) if os.path.basename(x)[:4] in sys.argv[1].split(",")):
    a = json.load(open(os.path.join(d, "analysis.json")))
    if not os.path.exists(os.path.join(d, "outcome.json")):
        pending.append(os.path.basename(d))
        continue
    o = json.load(open(os.path.join(d, "outcome.json")))
    m = open(os.path.join(d, "model.py"), encoding="utf-8").read()
    eps = eval(re.search(r'^EPS_LABEL\s+= (.+)$', m, re.M).group(1))
    g = re.search(r"(FY\d{4}E): .*?(FY\d\d)'s \$([\d.]+) \((\w+)\) stands", eps)
    if g:
        fy = f"{g.group(1)[:2]}{g.group(1)[4:]} ${g.group(3)} ({g.group(2)}'s, {g.group(4)}; no guide)"
    else:                   # (DHR 2010-2013) the fiscal-year EPS range's midpoint
        g = re.search(r"(FY\d{4}E): midpoint of the (Q\d \d{4}) release's (\w+) EPS range \$([\d.]+)-([\d.]+)", eps)
        fy = f"{g.group(1)[:2]}{g.group(1)[4:]} ${(float(g.group(4)) + float(g.group(5))) / 2:.3f} ({g.group(2)} {g.group(3)} range)"
    lq = re.search(r"LATEST\s+= \{'quarter': '(Q\d \d{4})'", m).group(1)
    h2, h3 = o["horizons"].get("2y"), o["horizons"].get("3y")
    if not h2 or o.get("within_2y") is None or o.get("call_check_2y") is None:
        pending.append(a["as_of"])
        continue
    cls = a["classification"]["price_state"]
    (r1, x1), (r2, x2), (r3, x3) = (fixed(a["as_of"], a["price"], o["horizons"].get(k)) for k in ("1y", "2y", "3y"))
    assert (r2, x2) == (h2["total_return_pct"], h2["excess_pct"]) or a["as_of"] < min(DIST_CASH) <= h2["date"], a["as_of"]
    rows.append(dict(date=a["as_of"], price=a["price"], cls=cls, tier=a["legacy_signal_short"], fy=fy,
                     lq=lq, r2=r2, x2=x2, hu2=h2["hurdle_pct"], r2_tool=h2["total_return_pct"],
                     r3=r3, x3=x3, hu3=h3["hurdle_pct"] if h3 else None,
                     avg=o["within_2y"]["return_to_avg_price_m12_m24_pct"], dd=o["within_2y"]["max_drawdown_pct"],
                     hit=hit(cls, r2, x2, h2["hurdle_pct"]), hit_tool=o["call_check_2y"]["hit"], land=o["scenario_landing_2y"],
                     r1=r1, x1=x1, drift=o.get("profile_drift")))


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
print("corrected (horizon spans the distribution):", sum(r["r2"] != r["r2_tool"] for r in rows), "2-yr returns;",
      "call checks changed:", sum(r["hit"] != r["hit_tool"] for r in rows))
cls_tab = {}
for r in rows:
    cls_tab.setdefault(r["cls"], []).append(r)
for k, rs in cls_tab.items():
    print(f"| {k} | {len(rs)} | {statistics.median_high([r['r2'] for r in rs]):+.1f}% | {sum(r['r2'] >= r['hu2'] for r in rs)} | "
          f"{sum(r['x2'] > 0 for r in rs)} | {statistics.median_high([r['avg'] for r in rs]):+.1f}% | {sum(r['hit'] for r in rs)} | "
          f"{statistics.median_high([r['r2_tool'] for r in rs]):+.1f}% |")
print("drift", {json.dumps(r["drift"], sort_keys=True)[:160] for r in rows})
for r in rows:
    print(r["date"], r["price"], r["cls"], r["fy"], r["lq"], r["r2"], r["x2"], r["hu2"], r["r3"], r["avg"], r["dd"], r["hit"], r["land"])
print("no 2-year horizon yet:", len(pending), pending[:1], pending[-1:])
