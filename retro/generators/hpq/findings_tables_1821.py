#!/usr/bin/env python3
"""HINDSIGHT tables for the 2018-2021 part of staging/retrospective/HPQ/FINDINGS.md: the point-in-time class of each date against its outcome.
Reads outcome.json (labels) after every model was built and validated; nothing here is an input to any model.

    python3 retro/generators/hpq/findings_tables_1821.py [--split VARIANT.json]
"""
import glob, json, os, statistics as st, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows = []
for d in sorted(glob.glob(os.path.join(REPO, "staging/retrospective/HPQ/20*/"))):
    if not "2018" <= os.path.basename(d.rstrip("/"))[:4] <= "2021":
        continue
    a, o = json.load(open(d + "analysis.json")), json.load(open(d + "outcome.json"))
    h = o["horizons"]
    rows.append(dict(date=a["as_of"], cls=a["classification"]["price_state"], tier=a["legacy_signal_short"], ex1=h["1y"]["excess_pct"],
                     ex2=h["2y"]["excess_pct"], tr2=h["2y"]["total_return_pct"], hur2=h["2y"]["hurdle_pct"], tr3=h["3y"]["total_return_pct"],
                     ex3=h["3y"]["excess_pct"], avg=o["within_2y"]["return_to_avg_price_m12_m24_pct"], hit=o["call_check_2y"]["hit"],
                     land=o["scenario_landing_2y"], gap=a["metrics"]["epp_gap_pct"]))
assert len(rows) == 209
med = lambda k, rs: f"{st.median(r[k] for r in rs):+.1f}"
print("| dates | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | "
      "median 3y total return | median 3y excess | call_check hit | landings |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")


def line(name, pick):
    rs = [r for r in rows if pick(r)]
    if not rs:
        return
    land = {k: sum(r["land"] == k for r in rs) for k in ("BEAR", "BASE", "BULL", "XBULL")}
    print(f"| {name} | {len(rs)} | {med('ex1', rs)} | {med('ex2', rs)} | {med('tr2', rs)} | {sum(r['ex2'] > 0 for r in rs)} | "
          f"{sum(r['tr2'] >= r['hur2'] for r in rs)} | {med('avg', rs)} | {med('tr3', rs)} | {med('ex3', rs)} | {sum(r['hit'] for r in rs)} | "
          + ", ".join(f"{k} {v}" for k, v in land.items() if v) + " |")


line("all", lambda r: True)
for c in ("CHEAP", "FAIR", "RICH"):
    line(c, lambda r: r["cls"] == c)
for t in ("BUY", "ACCUMULATE", "WATCHLIST", "AVOID"):
    line(f"tier {t}", lambda r: r["tier"] == t)
for y in ("2018", "2019", "2020", "2021"):
    line(y, lambda r: r["date"].startswith(y))
line("CHEAP before 2020-08-28", lambda r: r["cls"] == "CHEAP" and r["date"] < "2020-08-28")
line("CHEAP from 2021-02-26", lambda r: r["cls"] == "CHEAP" and r["date"] >= "2021-02-26")
line("fiscal 2018's guide with its tax items (2018-02-23 to 11-23)", lambda r: "2018-02-23" <= r["date"] <= "2018-11-23")
line("the Xerox proposal in HP's filings (2019-12-13 to 2020-04-03)", lambda r: "2019-12-13" <= r["date"] <= "2020-04-03")
line("no outlook for fiscal 2020 (2020-05-29 to 08-21)", lambda r: "2020-05-29" <= r["date"] <= "2020-08-21")
if "--split" in sys.argv:                      # the classes with the distribution read as a split (sens_hpq_2018.py, variant 0)
    alt = json.load(open(sys.argv[sys.argv.index("--split") + 1]))
    assert set(alt) == {r["date"] for r in rows}
    for c in ("CHEAP", "FAIR", "RICH"):
        line(f"read as a split: {c}", lambda r: alt[r["date"]][0] == c)
line("price under the floor", lambda r: r["gap"] <= 0)
line("price above the floor", lambda r: r["gap"] > 0)
lo, hi = min(rows, key=lambda r: r["tr2"]), max(rows, key=lambda r: r["tr2"])
print("\n2y total return, lowest and highest:", *(f"{r['date']} {r['tr2']:+.1f}%" for r in (lo, hi)))
beat, clear = [r["date"] for r in rows if r["ex2"] > 0], [r["date"] for r in rows if r["tr2"] >= r["hur2"]]
print("dates that beat SPY over two years:", beat[0], "to", beat[-1], len(beat), "| cleared the hurdle:", clear[0], clear[-1], len(clear))
