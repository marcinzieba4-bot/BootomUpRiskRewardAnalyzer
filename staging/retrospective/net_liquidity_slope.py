#!/usr/bin/env python3
"""
HINDSIGHT: NET LIQUIDITY SLOPE SWITCH, NET_LIQUIDITY_SWITCH.md's strategy with the regime the owner specified: the
DIRECTION of net liquidity's 100-day average, not the level crossing it. Prints the tables quoted in
staging/retrospective/NET_LIQUIDITY_SLOPE.md.

FIXED in this docstring on 2026-12-06, before the first run; every book and every measure is printed.

THE REGIME
- Net liquidity and its daily levels: as net_liquidity_switch.py. Each H.4.1 Wednesday level is used strictly after
  the Friday after it, and each trading day carries the latest usable level.
- The 100-day average on a trading day: the mean of the last 100 trading days' levels.
- UP if the average on the last trading day before the decision day is above its value 20 trading days earlier
  (rising), else DOWN (falling or flat).
- Twenty trading days is about the month between two decisions. So the regime reads how the average moved since the
  last purchase.

UNCHANGED from net_liquidity_switch.py:
- the six bull measures and the rule that chooses one (the best switch-book Sharpe in 2008-2016, re-run on this
  regime);
- the book (UP the bull pick, DOWN the calmest third, three cohorts, FIX10, 0.10%);
- the comparisons, the pass rule, the two questions and the Now section.

ROBUSTNESS (replacing the crossing study's regime rows):
- the direction over 5 and over 60 trading days;
- the 50-day and the 200-day average's direction over 20 days;
- the 20-week average of the weekly levels, its direction over 4 weeks;
- the crossing rule of NET_LIQUIDITY_SWITCH.md, for comparison;
- one-month picks, costs 0.20%, the stop at 15% and the second-best measure, as before.

ALSO PRINTED
- How often the direction and the crossing agree.
- Shown, declared here before the run: NET_LIQUIDITY_SWITCH.md's post-hoc books on this regime, on all 68, A, B and
  NEW44. They are BULL/EQUAL (UP the bull pick, DOWN equal weight; the chosen measure and LABEL) and NL + GOLD (half
  the switch, half the gold sleeve), beside equal weight, the gold sleeve and THREE.

In sample: the idea and the regime rule came from the owner after NET_LIQUIDITY_SWITCH.md's results (which used the
crossing) were shown. Every month from 2026-12-06 is a true test. Labels only: nothing here may enter a model, a fact
sheet, a builder or a method rule (retro/README.md, "The one rule"). Reads only.

    python3 staging/retrospective/net_liquidity_slope.py                  # every table
    python3 staging/retrospective/net_liquidity_slope.py --json out.json  # also the chart data
"""
import bisect
import contextlib
import io
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import net_liquidity_switch as NLS  # noqa: E402
DG, MONTHS = NLS.DG, NLS.MONTHS


def slope_state(d, n=100, k=20):
    """UP if the n-day average on the last trading day before d is above its value k trading days earlier."""
    i = bisect.bisect_left(NLS.SPYD, d) - 1
    if i < n + k - 1:
        return None
    w = NLS.NLD[i - n - k + 1:i + 1]
    if None in w:
        return None
    return "UP" if statistics.fmean(w[k:]) > statistics.fmean(w[:n]) else "DOWN"


def slope_weekly(d, n=20, k=4):
    """The same on the weekly levels: the n-week average against its value k weeks earlier."""
    i = bisect.bisect_left(NLS.NL_USE, d) - 1
    if i < n + k - 1:
        return None
    return "UP" if statistics.fmean(NLS.NL[i - n + 1:i + 1]) > statistics.fmean(NLS.NL[i - n - k + 1:i - k + 1]) else "DOWN"


def robust_states():
    return [("Direction over 5 trading days", lambda d: slope_state(d, 100, 5)),
            ("Direction over 60 trading days", lambda d: slope_state(d, 100, 60)),
            ("The 50-day average's direction", lambda d: slope_state(d, 50, 20)),
            ("The 200-day average's direction", lambda d: slope_state(d, 200, 20)),
            ("The 20-week average of the weekly levels, over 4 weeks", slope_weekly),
            ("The crossing rule (NET_LIQUIDITY_SWITCH.md)", NLS.nl_state)]


NLS.STATE_FN = slope_state
NLS.ROBUST_STATES = robust_states
NLS.STATE = {m: slope_state(DG.DEC[m]) for m in MONTHS}


def main(json_path=None):
    cross = {m: NLS.nl_state(DG.DEC[m]) for m in MONTHS}
    same = sum(1 for m in MONTHS if NLS.STATE[m] == cross[m])
    print("THE REGIME: the direction of net liquidity's 100-day average over 20 trading days (rising UP, falling DOWN).")
    print(f"It agrees with NET_LIQUIDITY_SWITCH.md's crossing rule in {same} of {len(MONTHS)} months "
          f"({same / len(MONTHS) * 100:.0f}%).")
    for a in ("UP", "DOWN"):
        print("  " + "; ".join(f"direction {a}, crossing {b}: {sum(1 for m in MONTHS if NLS.STATE[m] == a and cross[m] == b)}"
                               for b in ("UP", "DOWN")))
    print()
    NLS.main(json_path)
    print()
    NLS.posthoc(title="## 9. Shown (declared before this run; NET_LIQUIDITY_SWITCH.md's post-hoc books on this regime)")


if __name__ == "__main__":
    args = sys.argv[1:]
    main(args[args.index("--json") + 1] if "--json" in args else None)
