#!/usr/bin/env python3
"""
HINDSIGHT: NET LIQUIDITY SMOOTH. NET_LIQUIDITY_SLOPE.md's regime (the direction of net liquidity's 100-day average
over 20 trading days), smoothed so that it holds the multi-month swings and drops the few-week flips. Prints the
tables quoted in staging/retrospective/NET_LIQUIDITY_SMOOTH.md.

FIXED in this docstring on 2026-12-06, before the first run; every candidate is printed.

THE CANDIDATES. Each is causal: every day's state uses only levels usable that day (net_liquidity_switch.py's daily
levels). Notation: MA = the 100-day average; c20 = MA over its value 20 trading days earlier, less 1.
- RAW: UP if c20 > 0, else DOWN (NET_LIQUIDITY_SLOPE.md).
- SLOW40, SLOW60: the same over 40 or 60 trading days.
- BAND25, BAND50 (hysteresis): UP once c20 > +h, DOWN once c20 < -h, else the state holds; h is 0.25% or 0.50%.
- CONF10, CONF20 (confirmation): the state switches only after RAW has read the other way on 10 or 20 consecutive
  trading days.
- BAND25+CONF10: BAND25's switch must hold 10 consecutive trading days.
- Each starts from RAW's reading on its first day.

THE TARGET (ex post, used ONLY to score the regime's shape, never as a regime)
- The MA's swings: a zigzag on the MA with a 1% reversal. A peak is confirmed once the MA falls 1% below the highest
  value since the last trough; a trough, once it rises 1% above the lowest since the last peak.
- Days from a trough to the next peak are UP, from a peak to the next trough DOWN. Days after the last confirmed
  extreme are left out.

THE CHOICE (shape only; no stock return is looked at)
- The candidate whose daily state agrees with the target on the most days, 2008-01-01 to the last confirmed extreme.
- Ties go to fewer stretches.
- Also printed for each candidate:
  - agreement over 2017-2026;
  - the number of stretches since 2008 and since 2017;
  - the shortest whole stretch since 2017, the median whole stretch since 2008;
  - the mean lag, in trading days, from each target turn to the candidate's switch, and the turns it misses.

CHANGED AFTER THE SHAPE TABLE, before any stock return was looked at (2026-12-06):
- The agreement score above chose RAW: the few-day flips cost it little agreement, while every smoothing adds lag.
- That does not answer the owner's request, which was a smoother regime.
- So the choice is re-made on a second shape rule. Among the candidates that miss no target turn and whose shortest
  whole stretch since 2017 is at least 30 trading days (about six weeks), the one with the lowest mean lag. Ties go
  to more agreement.
- Both choices are printed. The strategy test runs on the second.

THE TEST. The chosen regime then goes through NET_LIQUIDITY_SWITCH.md's strategy test unchanged:
- the six bull measures, the one with the best 2008-2016 switch-book Sharpe chosen;
- UP the bull pick, DOWN the calmest third;
- three cohorts, FIX10, 0.10% costs;
- the pass rule against EQUAL FIX10 and the static mix, on all 68, A, B and NEW44.
Robustness: every other candidate (as the regime), one-month picks, costs 0.20%, the stop at 15%, the second-best
measure. Shown: the bulls/equal and switch + gold books on all four sets.

In sample: the owner asked for smoothing after seeing the regime stretches of 2008-2026. The candidates' parameters and
the target's 1% are this session's choices, scored on the 2008-2026 liquidity path itself: hindsight about the signal,
though not about stock returns. Every month from 2026-12-06 is a true test. Labels only: nothing here may enter a model,
a fact sheet, a builder or a method rule (retro/README.md, "The one rule"). Reads only.

    python3 staging/retrospective/net_liquidity_smooth.py                  # every table
    python3 staging/retrospective/net_liquidity_smooth.py shape            # the shape tables only (fast)
    python3 staging/retrospective/net_liquidity_smooth.py --json out.json  # also the chart data

ADDED AFTER THE FIRST RUN (labelled where printed): SPY's return by regime, descriptive only.
"""
import bisect
import contextlib
import io
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import net_liquidity_slope as SL  # noqa: E402
NLS = SL.NLS
DG, MONTHS = NLS.DG, NLS.MONTHS
SPYD, NLD = NLS.SPYD, NLS.NLD
N = len(SPYD)
FIRST = next(i for i in range(99, N) if None not in NLD[i - 99:i + 1])
MA = [None] * N
for i in range(FIRST, N):
    MA[i] = statistics.fmean(NLD[i - 99:i + 1])


def chg(i, k):
    return MA[i] / MA[i - k] - 1 if i - k >= FIRST else None


def raw(k=20):
    return [None if chg(i, k) is None else ("UP" if chg(i, k) > 0 else "DOWN") for i in range(N)]


def band(h, k=20):
    out, s = [], None
    for i in range(N):
        c = chg(i, k)
        if c is None:
            out.append(None)
            continue
        if s is None:
            s = "UP" if c > 0 else "DOWN"
        elif c > h:
            s = "UP"
        elif c < -h:
            s = "DOWN"
        out.append(s)
    return out


def confirm(base, n):
    """base: a daily state list. Switch only after base has read the other way on n consecutive days."""
    out, s, run = [], None, 0
    for b in base:
        if b is None:
            out.append(s)
            continue
        if s is None:
            s = b
        if b != s:
            run += 1
            if run >= n:
                s, run = b, 0
        else:
            run = 0
        out.append(s)
    return out


CANDS = {"RAW": raw(20), "SLOW40": raw(40), "SLOW60": raw(60), "BAND25": band(0.0025), "BAND50": band(0.005),
         "CONF10": confirm(raw(20), 10), "CONF20": confirm(raw(20), 20), "BAND25+CONF10": confirm(band(0.0025), 10)}
ORDER = list(CANDS)


def zigzag(thr=0.01):
    """The target: (labels, last confirmed extreme's index, [(turn index, new direction)])."""
    lab = [None] * N
    i0 = FIRST
    d, ext, ei = None, MA[i0], i0
    lo_v, lo_i, hi_v, hi_i = MA[i0], i0, MA[i0], i0
    turns = []
    for i in range(i0 + 1, N):
        v = MA[i]
        if d is None:                                   # the first extreme: the running low or high, once left by 1%
            if v < lo_v:
                lo_v, lo_i = v, i
            if v > hi_v:
                hi_v, hi_i = v, i
            if v >= lo_v * (1 + thr):
                d, turns, ext, ei = "UP", [(lo_i, "UP")], v, i
            elif v <= hi_v * (1 - thr):
                d, turns, ext, ei = "DOWN", [(hi_i, "DOWN")], v, i
            continue
        if d == "UP":
            if v > ext:
                ext, ei = v, i
            elif v <= ext * (1 - thr):
                turns.append((ei, "DOWN"))
                d, ext, ei = "DOWN", v, i
        else:
            if v < ext:
                ext, ei = v, i
            elif v >= ext * (1 + thr):
                turns.append((ei, "UP"))
                d, ext, ei = "UP", v, i
    for (a, s), (b, _) in zip(turns, turns[1:]):
        for j in range(a + 1, b + 1):
            lab[j] = s
    return lab, turns[-1][0], turns


TARGET, TEND, TURNS = zigzag()


def spells(states, lo=0):
    out, cur = [], None
    for i in range(lo, N):
        s = states[i]
        if s is None:
            continue
        if cur is None or s != cur[0]:
            if cur:
                out.append(cur)
            cur = [s, i, i]
        cur[2] = i
    out.append(cur)
    return out


def shape(name):
    st = CANDS[name]
    i08, i17 = bisect.bisect_left(SPYD, "2008-01-01"), bisect.bisect_left(SPYD, "2017-01-01")
    agree = lambda a: statistics.fmean(1.0 if st[i] == TARGET[i] else 0.0 for i in range(a, TEND + 1) if TARGET[i])
    sp08, sp17 = spells(st, i08), spells(st, i17)
    lags, miss = [], 0
    for (e, dct), nxt in zip(TURNS, TURNS[1:] + [(N, None)]):
        if e < i08:
            continue
        j = next((j for j in range(e, nxt[0]) if st[j] == dct), None)
        if j is None:
            miss += 1
        else:
            lags.append(j - e)
    lens17 = [b - a + 1 for _, a, b in sp17[1:-1]]         # whole stretches: the first began before 2017, the last runs on
    return {"agree": agree(i08), "agree17": agree(i17), "n08": len(sp08), "n17": len(sp17),
            "short17": min(lens17), "med": statistics.median(b - a + 1 for _, a, b in sp08[1:-1]),
            "lag": statistics.fmean(lags) if lags else float("nan"), "miss": miss}


def state_fn(name):
    st = CANDS[name]
    return lambda d: st[bisect.bisect_left(SPYD, d) - 1]


def print_shape():
    turns08 = [t for t in TURNS if SPYD[t[0]] >= "2008-01-01"]
    print(f"THE TARGET: the 100-day average's 1% zigzag has {len(turns08)} turns from 2008 to its last confirmed extreme "
          f"({SPYD[TEND]}), {sum(1 for t in turns08 if SPYD[t[0]] >= '2017')} of them since 2017:")
    print("  " + "; ".join(f"{SPYD[e]} {d}" for e, d in turns08 if SPYD[e] >= "2017"))
    print("\n## 1. The candidates' shape (no stock return used)\n")
    print("| Candidate | Agreement 2008- | Agreement 2017- | Stretches 2008- | Stretches 2017- | Shortest since 2017 (days) | Median stretch (days) | Mean lag (days) | Turns missed |\n|---|---|---|---|---|---|---|---|---|")
    SH = {n: shape(n) for n in ORDER}
    for n in ORDER:
        s = SH[n]
        print(f"| {n} | {s['agree'] * 100:.1f}% | {s['agree17'] * 100:.1f}% | {s['n08']} | {s['n17']} | {s['short17']} | "
              f"{s['med']:.0f} | {s['lag']:.1f} | {s['miss']} |")
    ch1 = sorted(ORDER, key=lambda n: (-round(SH[n]["agree"], 6), SH[n]["n08"]))[0]
    print(f"\nChosen on the pre-declared agreement score: {ch1}.")
    ok = [n for n in ORDER if SH[n]["miss"] == 0 and SH[n]["short17"] >= 30]
    ch = sorted(ok, key=lambda n: (SH[n]["lag"], -SH[n]["agree"]))[0]
    print(f"Chosen on the second shape rule (changed after the shape table, before any return; no turn missed, no whole "
          f"stretch under 30 trading days since 2017, the lowest lag among {', '.join(ok)}): **{ch}**.")
    print(f"\n## 2. {ch}'s stretches since 2017 (newest first)\n")
    print("| Regime | From | To | Trading days | 100-day average ($T) | Raw stretches inside |\n|---|---|---|---|---|---|")
    raw_sp = spells(CANDS["RAW"])
    for s, a, b in reversed(spells(CANDS[ch], bisect.bisect_left(SPYD, "2017-01-01"))):
        inside = sum(1 for _, x, y in raw_sp if y >= a and x <= b)
        print(f"| {s} | {SPYD[a]} | {SPYD[b] if b < N - 1 else 'now'} | {b - a + 1} | {MA[a] / 1e6:.3f} -> {MA[b] / 1e6:.3f} | {inside} |")
    return ch, SH


def spy_by_regime(names=("RAW", "BAND25")):
    """ADDED AFTER THE FIRST RUN (descriptive, labelled): SPY's daily return by the state known at the previous close."""
    import math
    days, v = NLS.B.IDX["SPY"]
    pos = {d: i for i, d in enumerate(SPYD)}
    print("\n## 3. ADDED AFTER THE FIRST RUN (descriptive): SPY by regime, a year (days; volatility)\n")
    print("| Regime rule | Period | UP | DOWN |\n|---|---|---|---|")
    for name in names:
        st = CANDS[name]
        for lo, hi in (("2008-01-01", "2016-12-31"), ("2017-01-01", "2026-12-31")):
            acc = {"UP": [], "DOWN": []}
            for k in range(1, len(days)):
                if lo <= days[k] <= hi and days[k] in pos and st[pos[days[k]] - 1]:
                    acc[st[pos[days[k]] - 1]].append(math.log(v[k] / v[k - 1]))
            cell = lambda r: (f"{(math.exp(statistics.fmean(r) * 252) - 1) * 100:+.1f}% ({len(r)}; "
                              f"{statistics.stdev(r) * math.sqrt(252) * 100:.1f}%)")
            print(f"| {name} | {lo[:4]}-{hi[:4]} | {cell(acc['UP'])} | {cell(acc['DOWN'])} |")


def main(json_path=None, shape_only=False):
    ch, SH = print_shape()
    spy_by_regime()
    if shape_only:
        return ch
    NLS.STATE_FN = state_fn(ch)
    NLS.STATE = {m: NLS.STATE_FN(DG.DEC[m]) for m in MONTHS}
    NLS.ROBUST_STATES = lambda: [(f"Regime {n}", state_fn(n)) for n in ORDER if n != ch]
    print(f"\n# THE STRATEGY TEST on {ch}\n")
    NLS.main(json_path)
    print()
    NLS.posthoc(title=f"## 9. Shown (declared before this run; the bulls/equal and switch + gold books on {ch})")
    return ch


if __name__ == "__main__":
    args = sys.argv[1:]
    main(args[args.index("--json") + 1] if "--json" in args else None, "shape" in args)
