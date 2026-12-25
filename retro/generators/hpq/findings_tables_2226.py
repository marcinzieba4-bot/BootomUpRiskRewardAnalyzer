#!/usr/bin/env python3
"""HINDSIGHT tables for the 2022-2026 part of staging/retrospective/HPQ/FINDINGS.md: the point-in-time class of each date against its outcome.
Reads outcome.json (labels) after every model was built and validated; nothing here is an input to any model. A window still open on the day of scoring is left out of
its column, so each column says how many dates it holds.

    python3 retro/generators/hpq/findings_tables_2226.py [--split VARIANT.json]
"""
import glob, json, os, statistics as st, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows = []
for d in sorted(glob.glob(os.path.join(REPO, "staging/retrospective/HPQ/20*/"))):
    if not "2022" <= os.path.basename(d.rstrip("/"))[:4] <= "2026":
        continue
    a, o = json.load(open(d + "analysis.json")), json.load(open(d + "outcome.json"))
    h = o["horizons"]
    g = lambda k, x: h[k][x] if k in h else None
    c2, w = o.get("call_check_2y"), o["within_2y"]
    rows.append(dict(date=a["as_of"], cls=a["classification"]["price_state"], tier=a["legacy_signal_short"], ex1=g("1y", "excess_pct"), tr1=g("1y", "total_return_pct"),
                     ex2=g("2y", "excess_pct"), tr2=g("2y", "total_return_pct"), hur2=g("2y", "hurdle_pct"), tr3=g("3y", "total_return_pct"),
                     ex3=g("3y", "excess_pct"), avg=w["return_to_avg_price_m12_m24_pct"] if "2y" in h else None, hit=c2["hit"] if c2 else None,
                     land=o.get("scenario_landing_2y") if "2y" in h else None, gap=a["metrics"]["epp_gap_pct"]))
assert len(rows) == 259
R1, R2, R3 = ([r for r in rows if r[k] is not None] for k in ("ex1", "ex2", "ex3"))
print(f"windows closed: 1y {len(R1)} (to {R1[-1]['date']}), 2y {len(R2)} (to {R2[-1]['date']}), 3y {len(R3)} (to {R3[-1]['date']})")


def med(k, rs):
    v = [r[k] for r in rs if r[k] is not None]
    return f"{st.median(v):+.1f}" if v else "-"


print("| dates | n (1y / 2y / 3y closed) | median 1y total return | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | "
      "median to avg price m12-m24 | median 3y total return | median 3y excess | call_check hit | landings |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")


def line(name, pick):
    rs = [r for r in rows if pick(r)]
    if not rs:
        return
    two = [r for r in rs if r["ex2"] is not None]
    land = {k: sum(r["land"] == k for r in two) for k in ("BEAR", "BASE", "BULL", "XBULL")}
    n = " / ".join(str(sum(r[k] is not None for r in rs)) for k in ("ex1", "ex2", "ex3"))
    print(f"| {name} | {len(rs)} ({n}) | {med('tr1', rs)} | {med('ex1', rs)} | {med('ex2', rs)} | {med('tr2', rs)} | {sum(r['ex2'] > 0 for r in two)} | "
          f"{sum(r['tr2'] >= r['hur2'] for r in two)} | {med('avg', rs)} | {med('tr3', rs)} | {med('ex3', rs)} | {sum(bool(r['hit']) for r in two)} | "
          + (", ".join(f"{k} {v}" for k, v in land.items() if v) or "-") + " |")


line("all", lambda r: True)
for c in ("CHEAP", "FAIR", "RICH"):
    line(c, lambda r: r["cls"] == c)
for t in ("BUY", "ACCUMULATE", "WATCHLIST", "AVOID"):
    line(f"tier {t}", lambda r: r["tier"] == t)
for y in ("2022", "2023", "2024", "2025", "2026"):
    line(y, lambda r: r["date"].startswith(y))
line("CHEAP in 2022", lambda r: r["cls"] == "CHEAP" and r["date"] < "2023")
line("CHEAP from 2026", lambda r: r["cls"] == "CHEAP" and r["date"] > "2025-12")
line("RICH on the fiscal 2023 guide (2022-11-25 to 2023-05-26)", lambda r: r["cls"] == "RICH" and "2022-11-25" <= r["date"] <= "2023-05-26")
line("Q2 and Q3 FY24 prints (2024-05-31 to 11-22)", lambda r: "2024-05-31" <= r["date"] <= "2024-11-22")
if "--split" in sys.argv:                      # the classes of a sensitivity variant (sens_hpq_2022.py writes them)
    f_ = sys.argv[sys.argv.index("--split") + 1]
    alt = json.load(open(f_))
    assert set(alt) == {r["date"] for r in rows}
    for c in ("CHEAP", "FAIR", "RICH"):
        line(f"{os.path.basename(f_)[8:30]}: {c}", lambda r: alt[r["date"]][0] == c)
line("price up to 25% above the floor", lambda r: r["gap"] <= 25)
line("price over 60% above the floor", lambda r: r["gap"] > 60)
rows = R2
lo, hi = min(rows, key=lambda r: r["tr2"]), max(rows, key=lambda r: r["tr2"])
print("\n2y total return, lowest and highest:", *(f"{r['date']} {r['tr2']:+.1f}%" for r in (lo, hi)))
beat, clear = [r["date"] for r in rows if r["ex2"] > 0], [r["date"] for r in rows if r["tr2"] >= r["hur2"]]
print("dates that beat SPY over two years:", len(beat), "| cleared the hurdle:", len(clear), clear[0], "to", clear[-1])
