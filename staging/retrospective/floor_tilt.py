#!/usr/bin/env python3
"""
HINDSIGHT: the FLOOR TILT strategy. Equal weight with a per-stock stop (ROBUST_SEARCH.md), tilted by the EPP floor,
Ratio B and EPS readings of EPP_RB_EPS.md. Prints the tables quoted in staging/retrospective/FLOOR_TILT.md.

READ THIS FIRST: the tilts were chosen after reading EPP_RB_EPS.md's results on these same 68 stocks and years.
- Only one piece passed an out-of-sample test before it was used here: the cushion (Ratio B < 0) as a better two-year
  entry, on 57 stocks it was not found on.
- "Cheap with rising EPS lags" was a pre-declared test whose sign came out reversed.
- "At or below the floor with EPS not rising" was read from a descriptive grid.
So this backtest is IN SAMPLE and will look better than the strategy would have done live. Its honest uses:
- to show the size and shape of what the readings could add;
- to fix the rules today (2026-12-06), so that every later month is a true out-of-sample test.

THE RULES, fixed in this docstring before the first run.
- Universe: the 68 US-listed series (RETRO_UNIVERSE=wide, BMW out). Each month, at each ticker's first as-of date,
  enter at the next close (pattern_search_24.py's rows).
- Readings, all public by the as-of date (epp_rb_eps.py):
  - Ratio B;
  - the EPP gap in percent;
  - the EPS state: RISING if both the latest quarter and the last full year are above a year earlier, FALLING if
    both are below, MIXED otherwise.
- Each listed name is DIP, AVOID or NEUTRAL:
  - DIP: in the last 12 month starts (this one included), the name was either below BEAR (Ratio B < 0), or at or
    below the EPP floor (EPP gap <= 0%) with EPS FALLING or MIXED.
  - AVOID (if not DIP), now:
    - an EPP gap <= 40% with EPS RISING (K1 in EPP_RB_EPS.md: −5.4% a year); or
    - above BULL with an EPP gap > 100% and EPS FALLING (the worst cell).
  - NEUTRAL: everything else.
- Weights: NEUTRAL 1, DIP 2, AVOID 0.5, then scaled to sum to 1. Rebalanced monthly.
- Stop: FIX10 on every position (sold at 10% below the month's entry, cash at 0% until the next month; COMBO_RISK.md).
- Costs: 0.10% of each month's turnover, plus two trades of each stopped position (robust_search.daily).
- Benchmarks:
  - EQUAL (no stop);
  - EQUAL FIX10, the bar to beat: the robust result of ROBUST_SEARCH.md;
  - SPY.
- Parts, each printed in full:
  - Main: the strategy and the benchmarks on all 68, on the stock halves A and B (robust_search.py's), and on NEW44
    (the 44 tickers built after the first studies). Return, Sharpe, worst drawdown, both time halves, beta and
    turnover.
  - The pieces: DIP only (AVOID weight 1) and AVOID only (DIP weight 1), with FIX10.
  - The plateau: DIP weight 1.5, 2 or 3 × AVOID weight 0, 0.5 or 1 × DIP memory 6, 12 or 24 months.
    - All 27 on all 68, monthly, no stop: the Sharpe in 2008-2016 and in 2017-2026, against EQUAL's.
    - A result that holds only at the chosen point is a fit; one that holds across the grid is a plateau.
  - Calendar years; the worst months; the current book.
- JUDGED: the strategy WORKS in this backtest if, with FIX10, its Sharpe beats EQUAL FIX10's in both time halves on
  A, on B and on NEW44. Even then it is in sample. The live record from 2026-12 decides.

Everything printed is a label or a hypothesis: nothing here may enter a model, a fact sheet, a builder or a method rule
(retro/README.md, "The one rule"). Reads only.

    python3 staging/retrospective/floor_tilt.py                    # every table
    python3 staging/retrospective/floor_tilt.py --json out.json    # also the chart data
    python3 staging/retrospective/floor_tilt.py concentrated       # POST-HOC: the DIP names on their own

POST-HOC (added after the first run, which found the tilt only matched EQUAL FIX10; labelled where printed):
- DIP ONLY: every DIP name at equal weight (fewer than 3: EQUAL), FIX10.
- HALF DIP: 50% in the DIP names and 50% in EQUAL, FIX10.
Same universes, halves and costs as the main table.
"""
import contextlib
import datetime
import io
import json
import math
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import epp_rb_eps as E  # noqa: E402  (rows with Ratio B, EPP gap, EPS state; imports robust_search)
RS = E.RS
B, P = RS.B, RS.P
MONTHS, DAYS, NDAYS = RS.MONTHS, RS.DAYS, RS.NDAYS
ROWMAP = {(r["m"], r["t"]): r for r in E.ROWS}
IDX = {m: i for i, m in enumerate(MONTHS)}
UNIVERSES = (("All 68", RS.ALL68), ("A", RS.HALF["A"]), ("B", RS.HALF["B"]), ("NEW44", RS.NEW44))


def dip_now(r):
    return (r["rb"] is not None and r["rb"] < 0) or (r["gap"] is not None and r["gap"] <= 0 and r["eps"] in ("FALLING", "MIXED"))


def avoid_now(r):
    return ((r["gap"] is not None and r["gap"] <= 40 and r["eps"] == "RISING")
            or (r["rb"] is not None and r["rb"] >= 1e9 and r["gap"] is not None and r["gap"] > 100 and r["eps"] == "FALLING"))


def state(m, t, mem=12):
    i = IDX[m]
    if any(dip_now(ROWMAP[(MONTHS[j], t)]) for j in range(max(0, i - mem + 1), i + 1) if (MONTHS[j], t) in ROWMAP):
        return "DIP"
    return "AVOID" if avoid_now(ROWMAP[(m, t)]) else "NEUTRAL"


def weights(m, u, dip_w=2.0, avoid_w=0.5, mem=12):
    raw = {}
    for t in RS.listed(m, u):
        s = state(m, t, mem)
        raw[t] = dip_w if s == "DIP" else avoid_w if s == "AVOID" else 1.0
    tot = sum(raw.values())
    return {t: x / tot for t, x in raw.items() if x > 0} if tot > 0 else RS.equal(m, u)


def st(r, lo=None, hi=None):
    return RS.st(r, lo, hi)


def turnover(W):
    prev, tot = {}, 0.0
    for m in MONTHS:
        tot += sum(abs(W[m].get(t, 0) - prev.get(t, 0)) for t in set(W[m]) | set(prev)) / 2
        prev = W[m]
    return tot / ((NDAYS - 1) / 252)


def years(r):
    out = {}
    for d, x in zip(DAYS[1:], r[1:]):
        out[d[:4]] = out.get(d[:4], 1.0) * (1 + x)
    return {y: v - 1 for y, v in out.items()}


def fmt(s):
    return f"{s['cagr'] * 100:+.1f}% / {s['sharpe']:.2f} / {s['mdd'] * 100:.0f}%"


def main(json_path=None):
    print("HINDSIGHT, IN SAMPLE: the tilts were read from these stocks and years (see the docstring).")
    print(f"Days {DAYS[0]} to {DAYS[-1]}; formations {MONTHS[0]} to {MONTHS[-1]}; after costs.\n")
    S = {}
    for un, u in UNIVERSES:
        Weq = {m: RS.equal(m, u) for m in MONTHS}
        Wst = {m: weights(m, u) for m in MONTHS}
        S[(un, "EQUAL")] = RS.daily(Weq, "NONE")
        S[(un, "EQUAL FIX10")] = RS.daily(Weq, "FIX10")
        S[(un, "FLOOR TILT (no stop)")] = RS.daily(Wst, "NONE")
        S[(un, "FLOOR TILT")] = RS.daily(Wst, "FIX10")
        S[(un, "DIP only, FIX10")] = RS.daily({m: weights(m, u, 2.0, 1.0) for m in MONTHS}, "FIX10")
        S[(un, "AVOID only, FIX10")] = RS.daily({m: weights(m, u, 1.0, 0.5) for m in MONTHS}, "FIX10")
        if un == "All 68":
            TURN = {"EQUAL": turnover(Weq), "FLOOR TILT": turnover(Wst)}
    names = ("EQUAL", "EQUAL FIX10", "FLOOR TILT (no stop)", "FLOOR TILT", "DIP only, FIX10", "AVOID only, FIX10")

    print("### 1. The strategy and its benchmarks (return / Sharpe / worst drawdown)\n")
    print("| Book | " + " | ".join(un for un, _ in UNIVERSES) + " |")
    print("|---|" + "---|" * len(UNIVERSES))
    for n in names:
        print(f"| {n} | " + " | ".join(fmt(st(S[(un, n)])) for un, _ in UNIVERSES) + " |")
    print(f"| SPY | {fmt(st(P.SPY))} | | | |")

    print("\n### 2. Time halves (Sharpe 2008-2016 ; 2017-2026; return in brackets)\n")
    print("| Book | " + " | ".join(un for un, _ in UNIVERSES) + " |")
    print("|---|" + "---|" * len(UNIVERSES))
    for n in names:
        cells = []
        for un, _ in UNIVERSES:
            a, b = st(S[(un, n)], hi="2016"), st(S[(un, n)], lo="2017")
            cells.append(f"{a['sharpe']:.2f} ({a['cagr'] * 100:+.1f}%) ; {b['sharpe']:.2f} ({b['cagr'] * 100:+.1f}%)")
        print(f"| {n} | " + " | ".join(cells) + " |")
    a = st(P.SPY, hi="2016")
    b = st(P.SPY, lo="2017")
    print(f"| SPY | {a['sharpe']:.2f} ({a['cagr'] * 100:+.1f}%) ; {b['sharpe']:.2f} ({b['cagr'] * 100:+.1f}%) | | | |")

    print("\n### 3. JUDGED: FLOOR TILT against EQUAL FIX10, Sharpe in each time half\n")
    ok = True
    print("| Universe | 2008-2016 | 2017-2026 | Beats in both |\n|---|---|---|---|")
    for un in ("A", "B", "NEW44"):
        row, both = [], True
        for lo, hi in ((None, "2016"), ("2017", None)):
            x, y = st(S[(un, "FLOOR TILT")], lo, hi)["sharpe"], st(S[(un, "EQUAL FIX10")], lo, hi)["sharpe"]
            both &= x > y
            row.append(f"{x:.2f} vs {y:.2f}")
        ok &= both
        print(f"| {un} | {row[0]} | {row[1]} | {'yes' if both else 'no'} |")
    print(f"\nWORKS in this (in-sample) backtest: {'**yes**' if ok else 'no'}")
    s0, s1 = st(S[("All 68", "FLOOR TILT")]), st(S[("All 68", "EQUAL FIX10")])
    print(f"\nAll 68: beta {s0['beta']:.2f} (EQUAL FIX10 {s1['beta']:.2f}); volatility {s0['vol'] * 100:.1f}% ({s1['vol'] * 100:.1f}%); "
          f"one-way turnover {TURN['FLOOR TILT'] * 100:.0f}% a year (EQUAL {TURN['EQUAL'] * 100:.0f}%), before stop trades")

    print("\n### 4. The plateau: all 68, monthly, no stop. Sharpe 2008-16 ; 2017-26 (EQUAL "
          + "{:.2f} ; {:.2f})\n".format(*[RS.excess_stats(*RS.monthly(RS.ALL68, lambda m, u: RS.equal(m, u)), h)["sh_e"] for h in (RS.HALF_A, RS.HALF_B)]))
    grid = {}
    print("| DIP weight, memory \\ AVOID weight | 0 | 0.5 | 1 |\n|---|---|---|---|")
    for dw in (1.5, 2.0, 3.0):
        for mem in (6, 12, 24):
            cells = []
            for aw in (0.0, 0.5, 1.0):
                rb, re_ = RS.monthly(RS.ALL68, lambda m, u, dw=dw, aw=aw, mem=mem: weights(m, u, dw, aw, mem))
                h1, h2 = RS.excess_stats(rb, re_, RS.HALF_A), RS.excess_stats(rb, re_, RS.HALF_B)
                grid[(dw, mem, aw)] = (h1["sh_b"], h2["sh_b"], h1["ex"], h2["ex"])
                mark = "**" if (dw, mem, aw) == (2.0, 12, 0.5) else ""
                cells.append(f"{mark}{h1['sh_b']:.2f} ; {h2['sh_b']:.2f}{mark}")
            print(f"| {dw:g}, {mem}m | " + " | ".join(cells) + " |")
    e1 = RS.excess_stats(*RS.monthly(RS.ALL68, lambda m, u: RS.equal(m, u)), RS.HALF_A)["sh_e"]
    e2 = RS.excess_stats(*RS.monthly(RS.ALL68, lambda m, u: RS.equal(m, u)), RS.HALF_B)["sh_e"]
    above = sum(a > e1 and b > e2 for a, b, _, _ in grid.values())
    print(f"\n{above} of {len(grid)} settings beat EQUAL's Sharpe in both halves ({e1:.2f} ; {e2:.2f}). "
          f"Excess return a year over EQUAL across the grid: 2008-16 {min(v[2] for v in grid.values()) * 100:+.1f}% to "
          f"{max(v[2] for v in grid.values()) * 100:+.1f}%, 2017-26 {min(v[3] for v in grid.values()) * 100:+.1f}% to "
          f"{max(v[3] for v in grid.values()) * 100:+.1f}%.")

    print("\n### 5. Calendar years, all 68\n")
    keys = ("EQUAL", "EQUAL FIX10", "FLOOR TILT")
    Y = [years(S[("All 68", k)]) for k in keys] + [years(P.SPY)]
    print("| Year | " + " | ".join(keys) + " | SPY | FLOOR TILT minus EQUAL FIX10 |\n|---|---|---|---|---|---|")
    for y in sorted(Y[0]):
        print(f"| {y} | " + " | ".join(f"{v[y] * 100:+.1f}%" for v in Y) + f" | {(Y[2][y] - Y[1][y]) * 100:+.1f}pp |")
    wins = sum(Y[2][y] > Y[1][y] for y in Y[0])
    print(f"\nFLOOR TILT beat EQUAL FIX10 in {wins} of {len(Y[0])} calendar years.")

    print("\n### 6. The worst months, all 68 (FLOOR TILT ; EQUAL FIX10 ; SPY)\n")
    mt, me, ms = _monthly(S[("All 68", "FLOOR TILT")]), _monthly(S[("All 68", "EQUAL FIX10")]), _monthly(P.SPY)
    for k in sorted(mt, key=lambda k: mt[k])[:6]:
        print(f"- {k}: {mt[k] * 100:+.1f}% ; {me[k] * 100:+.1f}% ; {ms[k] * 100:+.1f}%")

    m = MONTHS[-1]
    w = weights(m, RS.ALL68)
    print(f"\n### 7. The current book ({m}, bought {B.ENTRY[m]}; equal weight would be {100 / len(w):.2f}% each)\n")
    for s_name in ("DIP", "AVOID"):
        ts = sorted((t for t in w if state(m, t) == s_name), key=lambda t: -w[t])
        print(f"- {s_name} ({len(ts)}): " + ", ".join(f"{t} {w[t] * 100:.2f}%" for t in ts))
    n_neutral = sum(state(m, t) == "NEUTRAL" for t in w)
    print(f"- NEUTRAL ({n_neutral}): {min(w[t] for t in w if state(m, t) == 'NEUTRAL') * 100:.2f}% each")

    if json_path:
        week = [datetime.date.fromisoformat(x).isocalendar()[:2] for x in DAYS]
        keep = [j for j in range(NDAYS) if j == 0 or j == NDAYS - 1 or week[j] != week[j + 1]]
        curves = {}
        for k, r in (("EQUAL", S[("All 68", "EQUAL")]), ("EQUAL FIX10", S[("All 68", "EQUAL FIX10")]),
                     ("FLOOR TILT", S[("All 68", "FLOOR TILT")]), ("SPY", P.SPY)):
            v, pk, eq, dd = 1.0, 1.0, [], []
            for j, x in enumerate(r):
                v *= 1 + (x if j else 0.0)
                pk = max(pk, v)
                eq.append(v)
                dd.append(v / pk - 1)
            curves[k] = {"eq": [round(eq[j], 5) for j in keep], "dd": [round(dd[j], 5) for j in keep]}
        stats = {f"{un}|{n}": {"full": st(S[(un, n)]), "a": st(S[(un, n)], hi="2016"), "b": st(S[(un, n)], lo="2017")}
                 for un, _ in UNIVERSES for n in names}
        stats["All 68|SPY"] = {"full": st(P.SPY), "a": st(P.SPY, hi="2016"), "b": st(P.SPY, lo="2017")}
        out = {"dates": [DAYS[j] for j in keep], "curves": curves, "stats": stats,
               "years": {k: years(S[("All 68", k)]) for k in keys} | {"SPY": years(P.SPY)},
               "grid": [[dw, mem, aw, *v] for (dw, mem, aw), v in grid.items()], "grid_eq": [e1, e2],
               "now": {"month": m, "bought": B.ENTRY[m], "weights": w, "state": {t: state(m, t) for t in w}},
               "turnover": TURN, "works": ok}
        with open(json_path, "w") as fh:
            json.dump(out, fh)


def _monthly(r):
    out = {}
    for d, x in zip(DAYS[1:], r[1:]):
        out[d[:7]] = out.get(d[:7], 1.0) * (1 + x)
    return {k: v - 1 for k, v in out.items()}


def concentrated():
    print("POST-HOC (added after the first run): the DIP names on their own. Return / Sharpe / worst drawdown ; "
          "Sharpe 2008-16 ; 2017-26\n")

    def dip_book(m, u, share):
        dips = [t for t in RS.listed(m, u) if state(m, t) == "DIP"]
        eq = RS.equal(m, u)
        if len(dips) < 3:
            return eq
        w = {t: (1 - share) * x for t, x in eq.items()}
        for t in dips:
            w[t] = w.get(t, 0) + share / len(dips)
        return w
    print("| Book | " + " | ".join(un for un, _ in UNIVERSES) + " |")
    print("|---|" + "---|" * len(UNIVERSES))
    rows = {}
    for name, share, stop in (("EQUAL FIX10", 0.0, "FIX10"), ("HALF DIP, FIX10", 0.5, "FIX10"), ("DIP ONLY, FIX10", 1.0, "FIX10"),
                              ("DIP ONLY, no stop", 1.0, "NONE")):
        cells = []
        for un, u in UNIVERSES:
            r = RS.daily({m: dip_book(m, u, share) for m in MONTHS}, stop)
            rows[(name, un)] = r
            cells.append(f"{fmt(st(r))} ; {st(r, hi='2016')['sharpe']:.2f} ; {st(r, lo='2017')['sharpe']:.2f}")
        print(f"| {name} | " + " | ".join(cells) + " |")
    n = statistics.fmean(sum(state(m, t) == "DIP" for t in B.FIRST[m]) for m in MONTHS)
    b = st(rows[("DIP ONLY, FIX10", "All 68")])["beta"]
    print(f"\nDIP names a month, all 68: {n:.1f}. DIP ONLY FIX10 beta {b:.2f}.")
    print("\nCalendar years, all 68 (DIP ONLY FIX10 ; EQUAL FIX10):")
    y1, y2 = years(rows[("DIP ONLY, FIX10", "All 68")]), years(rows[("EQUAL FIX10", "All 68")])
    print(", ".join(f"{y} {y1[y] * 100:+.0f}% ; {y2[y] * 100:+.0f}%" for y in sorted(y1)))


if __name__ == "__main__":
    args = sys.argv[1:]
    if "concentrated" in args:
        concentrated()
        sys.exit()
    main(args[args.index("--json") + 1] if "--json" in args else None)
