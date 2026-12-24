#!/usr/bin/env python3
"""Hindsight only. The numbers behind a ticker's "Across 2008-2026" section in FINDINGS.md.

    python3 retro/tools/all_years_summary.py TICKER            every number, for the reader who writes the section
    python3 retro/tools/all_years_summary.py TICKER --tables   the section's tables, ready to paste
    python3 retro/tools/all_years_summary.py TICKER --check    exit 1 unless FINDINGS.md holds exactly those tables

Reads every dated analysis.json, model.py and outcome.json of one ticker and prints markdown: how the calls held over two
years next to what the same call would have scored on every date, how each signal ranked the two-year return, and the
result by year, tier, panic floor (EPP) and level of the EPS in use. It reads outcomes, so it is never imported by a
builder and nothing it prints is an input.
"""
import argparse
import ast
import json
import re
import sys
from pathlib import Path
from statistics import median

HURDLE = 15.0
CLASSES = ("CHEAP", "FAIR", "RICH")
TIERS = ("BUY", "ACCUMULATE", "WATCHLIST", "AVOID")
# signal: (label, the sign a useful signal has against the later return)
SIGNALS = {"price": ("entry price", -1), "pe_pctl": ("P/E percentile", -1), "epp_gap": ("EPP gap", -1), "ratio_b": ("Ratio B", -1),
           "adj_gap": ("adjusted gap", 1), "composite": ("proxy composite", 1)}


def ranks(xs):
    order = sorted(range(len(xs)), key=xs.__getitem__)
    out, i = [0.0] * len(xs), 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2
        i = j + 1
    return out


def spearman(xs, ys):
    """Rank correlation with ties averaged; None when one side does not vary."""
    a, b = ranks(xs), ranks(ys)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    va, vb = sum((x - ma) ** 2 for x in a), sum((y - mb) ** 2 for y in b)
    if not va or not vb:
        return None
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (va * vb) ** 0.5


def would_hold(cls, h):
    """The rule of retro_tool.py's two-year call check, applied to any date."""
    if cls == "FAIR":
        return abs(h["excess_pct"]) <= 15
    if cls == "CHEAP":
        return h["total_return_pct"] >= h["hurdle_pct"] or h["excess_pct"] > 0
    return h["total_return_pct"] < h["hurdle_pct"] and h["excess_pct"] < 0


def load(folder):
    rows = []
    for d in sorted(p for p in Path(folder).iterdir() if re.fullmatch(r"\d{4}-\d\d-\d\d", p.name)):
        a = json.loads((d / "analysis.json").read_text())
        o = json.loads((d / "outcome.json").read_text()) if (d / "outcome.json").exists() else {"horizons": {}}
        src, m = (d / "model.py").read_text(), a["metrics"]
        eps = re.search(r"floor (?:[A-Z]{3} )?\S+? \([\d.]+x [^)]*?([\d.]+)p?\)", a["summary"])
        hist = re.search(r"^EPS_NORM\s*=\s*(\{.*?\})", src, re.M | re.S)
        pctl = re.search(r"^PE_NOW_PCTL\s*=\s*([\d.]+)", src, re.M)
        hist = ast.literal_eval(hist[1]) if hist else {}
        h2 = o["horizons"].get("2y") or {}
        rows.append({
            "date": d.name, "cls": a["classification"]["price_state"], "kind": a["classification"]["business_kind"],
            "tier": a["legacy_signal_short"], "price": a["price"], "epp_gap": m["epp_gap_pct"], "ratio_b": m["ratio_b"],
            "adj_gap": m["adj_gap"], "composite": m["proxy_composite"], "pe_pctl": float(pctl[1]) if pctl else None,
            "eps": float(eps[1]) if eps else None, "peak": max(hist.values()) if hist else None,
            "robust": len(a.get("robustness_price_states") or []) == 1,
            "h1": o["horizons"].get("1y"), "h2": h2 if h2.get("total_return_pct") is not None else None, "h3": o["horizons"].get("3y"),
            "hit": (o.get("call_check_2y") or {}).get("hit")})
    return rows


def pct(n, d):
    return f"{100 * n / d:.0f}%" if d else "n/a"


def line(rows):
    """dates | median 2y | median vs benchmark | cleared the hurdle | beat the benchmark | calls right"""
    if not rows:
        return "0 | n/a | n/a | n/a | n/a | n/a"
    r, e = [x["h2"]["total_return_pct"] for x in rows], [x["h2"]["excess_pct"] for x in rows]
    k = sum(x["h2"]["total_return_pct"] >= x["h2"]["hurdle_pct"] for x in rows)
    return (f"{len(rows)} | {median(r):+.1f}% | {median(e):+.1f} | {k} | {sum(v > 0 for v in e)} ({pct(sum(v > 0 for v in e), len(e))}) | "
            f"{sum(x['hit'] is True for x in rows)} ({pct(sum(x['hit'] is True for x in rows), len(rows))})")


HEAD = "| dates | median 2y return | median vs index, points | cleared the hurdle | beat the index | calls right |\n|---|---|---|---|---|---|---|"


def tables(rows):
    """The three tables of the section: the calls, the years, the signals and groups."""
    s, out = [x for x in rows if x["h2"]], []
    p, right = out.append, lambda z: sum(x["hit"] is True for x in z)
    p("| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |\n|---|---|---|---|---|---|---|")
    for c in CLASSES + ("All",):
        z = [x for x in s if c in (x["cls"], "All")]
        if not z:
            continue
        base = "" if c == "All" else pct(sum(would_hold(c, x["h2"]) for x in s), len(s))
        p(f"| {c} | {len(z)} | {right(z)} ({pct(right(z), len(z))}) | {base} | {median(x['h2']['total_return_pct'] for x in z):+.1f}% | "
          f"{median(x['h2']['excess_pct'] for x in z):+.1f} | {pct(sum(x['h2']['excess_pct'] > 0 for x in z), len(z))} |")
    p("\n| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |\n|---|---|---|---|---|---|---|")
    for y in sorted({x["date"][:4] for x in s}):
        z = [x for x in s if x["date"][:4] == y]
        p(f"| {y} | {min(x['price'] for x in z):.2f}-{max(x['price'] for x in z):.2f} | {'/'.join(str(sum(x['cls'] == c for x in z)) for c in CLASSES)} | "
          f"{median(x['h2']['total_return_pct'] for x in z):+.1f}% | {median(x['h2']['excess_pct'] for x in z):+.1f} | "
          f"{sum(x['h2']['total_return_pct'] >= x['h2']['hurdle_pct'] for x in z)} | {right(z)} of {len(z)} |")
    p("\n| Group | dates | median 2y return | median vs SPY, points | beat SPY |\n|---|---|---|---|---|")
    top = lambda x: x["eps"] is not None and x["peak"] is not None and x["eps"] >= x["peak"] - 1e-9
    groups = [(f"tier {t}", lambda x, t=t: x["tier"] == t) for t in TIERS] + [
        ("price below the EPP floor", lambda x: x["epp_gap"] < 0), ("price above the EPP floor", lambda x: x["epp_gap"] >= 0),
        ("CHEAP on the highest EPS of the history", lambda x: x["cls"] == "CHEAP" and top(x)), ("CHEAP on a lower EPS", lambda x: x["cls"] == "CHEAP" and not top(x)),
        ("label holds in every robustness variant", lambda x: x["robust"]), ("label changes in some variant", lambda x: not x["robust"])]
    for name, f in groups:
        z = [x for x in s if f(x)]
        if z:
            p(f"| {name} | {len(z)} | {median(x['h2']['total_return_pct'] for x in z):+.1f}% | {median(x['h2']['excess_pct'] for x in z):+.1f} | {pct(sum(x['h2']['excess_pct'] > 0 for x in z), len(z))} |")
    return "\n".join(out)


def report(rows):
    s, out = [x for x in rows if x["h2"]], []
    p = out.append
    right = sum(x["hit"] is True for x in s)
    p(f"{len(rows)} dates, {rows[0]['date']} to {rows[-1]['date']}; {len(s)} scored over two years, {s[0]['date']} to {s[-1]['date']}")
    h3 = [x for x in rows if x["h3"] and x["h3"].get("total_return_pct") is not None]
    if h3:
        p(f"calls right {right} of {len(s)} ({pct(right, len(s))}); three years: {len(h3)} dates, median {median(x['h3']['total_return_pct'] for x in h3):+.1f}%, "
          f"{sum(x['h3']['excess_pct'] > 0 for x in h3)} beat the index")
    p(f"\n| Label {HEAD}")
    for c in CLASSES:
        p(f"| {c} | {line([x for x in s if x['cls'] == c])} |")
    p(f"| All | {line(s)} |")
    # the base rate comes from the rule above; it must give the archived verdict on the label's own dates
    assert all(would_hold(x["cls"], x["h2"]) == x["hit"] for x in s), "call rule differs from retro_tool.py"
    for c in CLASSES:
        w, n = sum(would_hold(c, x["h2"]) for x in s), sum(x["cls"] == c for x in s)
        g = sum(x["hit"] is True for x in s if x["cls"] == c)
        p(f"{c} on every scored date would be right {w} of {len(s)} ({pct(w, len(s))}); the {c} label {g} of {n} ({pct(g, n)})")
    p("\n| Signal | right sign | all dates | years right | years wrong | years flat |\n|---|---|---|---|---|---|")
    years = sorted({x["date"][:4] for x in s})
    for k, (name, sign) in SIGNALS.items():
        q = [x for x in s if x[k] is not None]
        rho = spearman([x[k] for x in q], [x["h2"]["total_return_pct"] for x in q]) if q else None
        by = {y: spearman([x[k] for x in z], [x["h2"]["total_return_pct"] for x in z])
              for y in years for z in [[x for x in q if x["date"][:4] == y]] if len(z) > 9}
        good, bad = [y for y, v in by.items() if v is not None and v * sign > 0], [y for y, v in by.items() if v is not None and v * sign < 0]
        p(f"| {name} | {'+' if sign > 0 else '-'} | {'n/a' if rho is None else f'{rho:+.2f}'} | {len(good)}: {', '.join(good)} | {len(bad)}: {', '.join(bad)} | {len(by) - len(good) - len(bad)} |")
    p("\n| Year | price range | CHEAP/FAIR/RICH " + HEAD.replace("|---|---|---|---|---|---|---|", "|---|---|---|---|---|---|---|---|---|"))
    for y in years:
        z = [x for x in s if x["date"][:4] == y]
        p(f"| {y} | {min(x['price'] for x in z):.2f}-{max(x['price'] for x in z):.2f} | {'/'.join(str(sum(x['cls'] == c for x in z)) for c in CLASSES)} | {line(z)} |")
    p(f"\n| Group {HEAD}")
    for t in TIERS:
        p(f"| tier {t} | {line([x for x in s if x['tier'] == t])} |")
    p(f"| price below the EPP floor | {line([x for x in s if x['epp_gap'] < 0])} |")
    p(f"| price above the EPP floor | {line([x for x in s if x['epp_gap'] >= 0])} |")
    top = lambda x: x["eps"] is not None and x["peak"] is not None and x["eps"] >= x["peak"] - 1e-9
    for c in CLASSES:
        q = [x for x in s if x["cls"] == c]
        p(f"| {c}, EPS in use is the highest in the history | {line([x for x in q if top(x)])} |")
        p(f"| {c}, EPS in use is lower | {line([x for x in q if not top(x)])} |")
    p(f"| label holds in every robustness variant | {line([x for x in s if x['robust']])} |")
    p(f"| label changes in some variant | {line([x for x in s if not x['robust']])} |")
    low = [x for x in s if x["epp_gap"] < 0]
    p("below the EPP floor by year (dates, beat the index): " + "; ".join(
        f"{y} {len(z)}, {sum(x['h2']['excess_pct'] > 0 for x in z)}" for y in years for z in [[x for x in low if x["date"][:4] == y]] if z))
    runs = []
    for x in rows:
        if not runs or runs[-1][0] != x["kind"]:
            runs.append([x["kind"], x["date"], x["date"]])
        runs[-1][2] = x["date"]
    p("\nbusiness kind: " + "; ".join(f"{k} {a} to {b}" for k, a, b in runs))
    miss = sum(x["eps"] is None for x in rows)
    p(f"EPS in use read on {len(rows) - miss} of {len(rows)} dates")
    late = [x for x in rows if not x["h2"] and x["h1"] and x["h1"].get("total_return_pct") is not None]
    if late:
        p(f"not yet scored, one-year view ({late[0]['date']} to {late[-1]['date']}): " + "; ".join(
            f"{c} {len(q)} dates, median {median(x['h1']['total_return_pct'] for x in q):+.1f}%, {sum(x['h1']['excess_pct'] > 0 for x in q)} beat the index"
            for c in CLASSES for q in [[x for x in late if x["cls"] == c]] if q))
    last = rows[-1]
    p(f"last date {last['date']}: {last['price']}, {last['cls']}, tier {last['tier']}")
    return "\n".join(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ticker")
    ap.add_argument("--archive", default=str(Path(__file__).resolve().parents[2] / "staging/retrospective"))
    ap.add_argument("--tables", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    folder = Path(a.archive) / a.ticker
    data = load(folder)
    if a.check:
        ok = tables(data) in (folder / "FINDINGS.md").read_text()
        print(f"{a.ticker}: tables {'match' if ok else 'DO NOT MATCH'} the archive")
        sys.exit(not ok)
    print(tables(data) if a.tables else report(data))
