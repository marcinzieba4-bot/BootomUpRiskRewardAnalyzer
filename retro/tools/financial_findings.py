#!/usr/bin/env python3
"""HINDSIGHT only. Reproduce the tables in one staged FINDINGS.md, in order.

Run after the models have been frozen and scored. Reads literal constants from
the saved models without executing them. Never imported by builders or engines.
    python3 retro/tools/financial_findings.py MS
    python3 retro/tools/financial_findings.py BRK.B --check
    python3 retro/tools/financial_findings.py MRSH --check
"""
import argparse
import ast
import json
import re
from collections import Counter
from itertools import groupby
from pathlib import Path
from statistics import median

ARCHIVE = Path(__file__).resolve().parents[2] / "staging" / "retrospective"
PERIODS = [(2008, 2009), (2010, 2013), (2014, 2017), (2018, 2021), (2022, 2026)]
STATES = ("CHEAP", "FAIR", "RICH")
HORIZONS = ("6m", "1y", "2y", "3y")


def read_row(folder):
    a = json.loads((folder / "analysis.json").read_text(encoding="utf-8"))
    o = json.loads((folder / "outcome.json").read_text(encoding="utf-8"))
    if (a["as_of"], a["ticker"]) != (folder.name, folder.parent.name) or (
            o["as_of"], o["ticker"]) != (folder.name, folder.parent.name):
        raise ValueError(f"{folder}: mismatched records")
    model = (folder / "model.py").read_text(encoding="utf-8")
    fields = {k: ast.literal_eval(v) for k, v in re.findall(
        r"^(EPS_LABEL|EPP_TODAY_EPS|LATEST)\s*= (.+)$", model, re.MULTILINE)}
    fy = re.search(r"FY\d{4}", fields["EPS_LABEL"]).group()
    return observation(folder.name, a, o, fields["LATEST"]["quarter"],
                       f"{fy} ${fields['EPP_TODAY_EPS']:.2f}")


def observation(day, a, o, quarter, anchor):
    """Check all matured calls and construct a row for the common tables."""
    state = a["classification"]["price_state"]
    row = dict(day=day, year=int(day[:4]), state=state,
               tier=a["legacy_signal_short"], quarter=quarter,
               anchor=anchor, horizons=o["horizons"])
    if set(o["horizons"]) != set(HORIZONS[:len(o["horizons"])]):
        raise ValueError(f"{day}: missing intermediate outcome")
    if "2y" in o["horizons"]:
        h = o["horizons"]["2y"]
        p = o["within_2y"]
        m = a["metrics"]
        prices = {k: v["price"] for k, v in m["scenarios"].items()}
        land = min(prices, key=lambda k: abs(prices[k] - h["price"]))
        excess = h["excess_pct"]
        clear = h["total_return_pct"] >= h["hurdle_pct"]
        hit = {"CHEAP": clear or excess > 0, "RICH": not clear and excess < 0,
               "FAIR": abs(excess) <= 15}[state]
        check = o["call_check_2y"]
        if (hit != check["hit"] or not check["expectation"].startswith(state + ":")
                or land != o["scenario_landing_2y"]):
            raise ValueError(f"{day}: stale outcome, recheck frozen inputs")
        row.update(tr=h["total_return_pct"], excess=excess, clear=clear,
                   beat=excess > 0, hit=hit, landing=land, dd=p["max_drawdown_pct"],
                   avg=p["return_to_avg_price_m12_m24_pct"],
                   low=h["price"] < min(prices.values()), high=h["price"] > max(prices.values()),
                   above=a["price"] >= m["epp"], broke=p["low"]["price"] < m["epp"])
    return row


def markdown(header, data):
    columns = header.split(" / ")
    lines = [columns, ["---"] * len(columns), *data]
    return "\n".join("| " + " | ".join(map(str, line)) + " |" for line in lines)


def summarize(name, rows):
    scored = [r for r in rows if "tr" in r]
    if not scored:
        return [name, len(rows), 0] + ["—"] * 8
    returns = [r["tr"] for r in scored]
    spread = f"{min(returns):+.1f} to {max(returns):+.1f}" if len(returns) > 1 else "—"
    return [name, len(rows), len(scored), f"{median(returns):+.1f}", spread,
            *(f"{median(r[key] for r in scored):+.1f}" for key in ("excess", "avg", "dd")),
            *(sum(r[key] for r in scored) for key in ("clear", "beat", "hit"))]


def summary_table(label, groups):
    return markdown(label + " / All / 2y / TR % / TR range % / vs SPY pp / M12–24 % / DD % / Clear / Beat / Held",
                    [summarize(name, group) for name, group in groups])


def horizon_line(name, rows, key):
    h = [r["horizons"][key] for r in rows if key in r["horizons"]]
    return [name, rows[0]["day"], rows[-1]["day"], len(rows),
            f"{median(v['total_return_pct'] for v in h):+.1f}" if h else "—",
            f"{median(v['excess_pct'] for v in h):+.1f}" if h else "—",
            sum(v["total_return_pct"] >= v["hurdle_pct"] for v in h) if h else "—",
            sum(v["excess_pct"] > 0 for v in h) if h else "—"]


def test_line(name, rows):
    scored = [r for r in rows if "tr" in r]
    clear = [r for r in scored if r["clear"]]
    beat = [r for r in scored if r["beat"]]
    both = sum(r["beat"] for r in clear)
    return [name, len(scored), both, len(clear) - both, len(beat) - both,
            len(scored) - len(clear) - len(beat) + both,
            sum(r["tr"] < 0 for r in scored), sum(r["avg"] < 0 for r in scored)]


def scenario_line(name, rows):
    scored = [r for r in rows if "tr" in r]
    lands = Counter(r["landing"] for r in scored)
    above = [r for r in scored if r["above"]]
    return [name, len(scored), *(lands[k] for k in ("BEAR", "BASE", "BULL", "XBULL")),
            sum(r["low"] for r in scored), sum(r["high"] for r in scored),
            len(scored) - len(above), f"{sum(r['broke'] for r in above)}/{len(above)}"]


def tier_groups(rows):
    groups = {}
    for r in rows:
        key = f"{r['year']} · {r['state']} · {r['tier']}"
        groups.setdefault(key, []).append(r)
    yield from groups.items()


def quarter_groups(rows):
    for (quarter, anchor), group in groupby(rows, key=lambda r: (r["quarter"], r["anchor"])):
        seq = list(group)
        day = seq[0]["day"]
        label = f"[{day}]({day}/analysis.json) · {quarter} · {anchor}"
        yield label, seq


def tables(rows):
    periods = [(f"{lo}–{hi}", [r for r in rows if lo <= r["year"] <= hi]) for lo, hi in PERIODS]
    states = [(s, [r for r in rows if r["state"] == s]) for s in STATES]
    total = ("All", rows)
    yield summary_table("Start", [*periods, total, *states])
    yield markdown("State / 2y / Both / Hurdle only / SPY only / Neither / TR < 0 / M12–24 < 0",
                   [test_line(name, group) for name, group in [*states, total]])
    yield markdown("Start / 2y / BEAR / BASE / BULL / XBULL / Below all / Above all / Below EPP at entry / Fell through",
                   [scenario_line(name, group) for name, group in [*periods, total]])
    for name, group in periods:
        breakdown = [(name, group)]
        for state in STATES:
            subset = [r for r in group if r["state"] == state]
            if subset:
                breakdown.append((state, subset))
        breakdown.extend(tier_groups(group))
        yield summary_table("State and legacy tier", breakdown)
        yield summary_table("First start · quarter · EPS", quarter_groups(group))

    header = " / First start / Last start / N / TR % / vs SPY pp / Clear / Beat"
    yield markdown("Horizon" + header, [
        horizon_line(k, [r for r in rows if k in r["horizons"]], k) for k in HORIZONS])
    pending = []
    for key in ("1y", "6m", None):
        for state, group in states:
            subset = [r for r in group if max(r["horizons"], key=HORIZONS.index, default=None) == key]
            if subset:
                pending.append(horizon_line(f"{key or 'None'} · {state}", subset, key))
    yield markdown("Longest horizon · state" + header, pending)

    # Each chain is internally disjoint. The chains overlap one another.
    chains = []
    for year in (rows[0]["year"], rows[0]["year"] + 1):
        eligible = [r for r in rows if r["year"] >= year and "tr" in r]
        chain = []
        for r in eligible:
            if not chain or r["day"] > chain[-1]["horizons"]["2y"]["date"]:
                chain.append(r)
        chains.append((str(year), chain))
    yield markdown("First year / Entry dates / N / TR % / vs SPY pp / M12–24 % / Held",
                   [[yr, ", ".join(r["day"] for r in seq), len(seq),
                     *(f"{median(r[k] for r in seq):+.1f}" for k in ("tr", "excess", "avg")),
                     sum(r["hit"] for r in seq)] for yr, seq in chains])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ticker", choices=["MS", "MRSH", "BRK.B"])
    parser.add_argument("--check", action="store_true", help="compare every table with the staged Markdown")
    args = parser.parse_args()
    base = ARCHIVE / args.ticker
    rows = [read_row(d) for d in sorted(base.glob("20??-??-??"))]
    blocks = list(tables(rows))
    if args.check:
        saved = (base / "FINDINGS.md").read_text(encoding="utf-8")
        if [line for line in saved.splitlines() if line.startswith("|")] != "\n".join(blocks).splitlines():
            raise SystemExit(f"{args.ticker} FINDINGS.md differs from the computed tables")
        print(f"{args.ticker}: {len(rows)} starts, {len(blocks)} tables match")
    else:
        print("\n\n".join(blocks))


if __name__ == "__main__":
    main()
