# RB-GOLD COMBO: the dollar-gold combo with Ratio B in place of momentum (HINDSIGHT)

DOLLAR_GOLD_COMBO.md's strategy, with one change: the dollar half ranks stocks by Ratio B instead of momentum. Everything
else is the same (the gold half, three monthly cohorts per half, the 10% stop, 0.10% costs).

**Read this first.**
- **Fixed before the first run:** the swap, the comparisons and the pass rule, on 2026-12-06, in the script's docstring.
- **Post-hoc:** the last section, labelled.
- **In sample:** the dollar rule was found on 2008-2026.
- **Labels only:** nothing here may enter a model, a fact sheet, a builder or a method rule (retro/README.md, "The one
  rule"). The script reads only.

    python3 staging/retrospective/rb_gold_combo.py            # every table (fixed first)
    python3 staging/retrospective/rb_gold_combo.py posthoc    # POST-HOC, labelled

**The swap.**
- **Ratio B:** each month's reading at the month's first as-of date, ranked with ratio_b_basket.py's rank_key. Names
  past BULL rank as the highest.
- **High Ratio B** (near or past BULL) is where recent winners tend to sit. **Low** (near or below BEAR) is where
  losers sit.
- So the dollar below its average buys the highest-Ratio-B third; above it, the lowest third.

## 1. Results, all 68 (return / Sharpe / worst drawdown, with the 10% stop)

| Book | Full | 2008-16 | 2017-26 | 2010-26 |
|---|---|---|---|---|
| **RB-COMBO (the swap)** | +19.2% / 1.06 / −37% | +17.4% / 0.93 / −37% | +20.8% / 1.21 / −23% | +19.6% / 1.18 / −23% |
| RB-COMBO's static mix | +17.4% / 1.02 / −40% | +15.2% / 0.87 / −40% | +19.3% / 1.18 / −23% | +18.3% / 1.15 / −23% |
| COMBO (momentum, DOLLAR_GOLD_COMBO.md) | +21.2% / 1.13 / −35% | +20.6% / 1.05 / −35% | +21.8% / 1.23 / −23% | +20.7% / 1.21 / −23% |
| Equal weight | +16.6% / 1.02 / −40% | +15.4% / 0.90 / −40% | +17.8% / 1.15 / −23% | +17.6% / 1.16 / −23% |
| RB-FLIP COMBO (the reverse mapping) | +19.4% / 1.08 / −36% | +18.1% / 0.96 / −36% | +20.6% / 1.20 / −23% | +19.1% / 1.15 / −23% |
| **RB-LOW COMBO** (always the lowest Ratio B third, no dollar switch) | +21.0% / 1.13 / −36% | +19.0% / 1.01 / −36% | +22.9% / 1.25 / −24% | +20.8% / 1.20 / −24% |
| RB+MOM COMBO (mean of the two ranks) | +19.8% / 1.09 / −36% | +18.8% / 0.98 / −36% | +20.8% / 1.20 / −23% | +19.8% / 1.18 / −23% |
| Ratio B dollar half alone | +15.5% / 0.92 / −43% | +12.7% / 0.74 / −43% | +18.0% / 1.10 / −21% | +17.2% / 1.08 / −21% |
| Momentum dollar half alone | +19.5% / 1.07 / −38% | +19.1% / 1.00 / −38% | +19.9% / 1.14 / −22% | +19.2% / 1.14 / −22% |
| Lowest Ratio B third alone | +19.2% / 1.07 / −39% | +16.0% / 0.91 / −39% | +22.2% / 1.21 / −25% | +19.6% / 1.15 / −27% |
| Gold half alone | +22.5% / 1.13 / −33% | +21.8% / 1.04 / −33% | +23.2% / 1.22 / −25% | +21.7% / 1.19 / −25% |
| SPY | +11.1% / 0.63 / −51% | +7.5% / 0.45 / −51% | +14.4% / 0.83 / −34% | +13.7% / 0.84 / −34% |

## 2. The pass rule: RB-COMBO fails

Its Sharpe had to beat equal weight's and its own static mix's in both halves, on every set of stocks.

| Stocks | 2008-16: rb-combo / equal / mix | 2017-26 | Worst: rb-combo / equal | Passes |
|---|---|---|---|---|
| All 68 | 0.93 / 0.90 / 0.87 | 1.21 / 1.15 / 1.18 | −37% / −40% | yes |
| Half A | 1.00 / 0.99 / 1.01 | 1.06 / 1.09 / 1.08 | −33% / −34% | no |
| Half B | 0.83 / 0.80 / 0.73 | 1.23 / 1.14 / 1.16 | −42% / −45% | yes |
| 44 newer | 0.86 / 0.88 / 0.79 | 1.13 / 1.12 / 1.15 | −40% / −40% | no |

**Robustness:**
- It still beats equal weight in both halves with 50-day averages.
- It does not with 200-day averages, with one-month picks, or at 0.20% costs.

## 3. Ratio B against momentum: momentum wins

Sharpe with the stop, RB-COMBO / momentum COMBO:

| Stocks | 2008-16 | 2017-26 |
|---|---|---|
| All 68 | 0.93 / 1.05 | 1.21 / 1.23 |
| Half A | 1.00 / 1.12 | 1.06 / 1.16 |
| Half B | 0.83 / 0.96 | 1.23 / 1.21 |
| 44 newer | 0.86 / 1.01 | 1.13 / 1.20 |

- **Ratio B is ahead in 1 of 8 cells,** and ahead of the momentum combo in 6 of 19 years.
- **Why the swap is weaker: Ratio B is not momentum.**
  - Its monthly rank correlation with 26-4 week momentum is only +0.22.
  - The high Ratio B third shares 42% of its names with the winners' third; the low third shares 44% with the losers'.
    Chance alone would give 33%.
  - Ratio B also moves with the scenario band (EPS and P/E history), not only with the price.
- **The dollar switch does not work on Ratio B:**
  - the Ratio B dollar half alone has a Sharpe of 0.92, against momentum's 1.07;
  - the reverse mapping (RB-FLIP) does as well: combo 1.08 against 1.06, half alone 0.95 against 0.92. So the
    dollar adds nothing to Ratio B.

## 4. POST-HOC (labelled): Ratio B as a plain value tilt

The swap failed and trailed momentum. One book shown but not chosen, RB-LOW COMBO, matched the momentum combo's Sharpe
of 1.13. It always holds the lowest Ratio B third in place of the dollar half, with no dollar switch. Checked on every
set of stocks:

| Stocks | 2008-16 Sharpe: rb-low / equal / momentum combo | 2017-26 | Full: rb-low ; momentum combo | Beats equal in both | Beats momentum in both |
|---|---|---|---|---|---|
| All 68 | 1.01 / 0.90 / 1.05 | 1.25 / 1.15 / 1.23 | +21.0% / 1.13 / −36% ; +21.2% / 1.13 / −35% | yes | no |
| Half A | 1.15 / 0.99 / 1.12 | 1.07 / 1.09 / 1.16 | +19.8% / 1.11 / −33% ; +20.9% / 1.14 / −31% | no | no |
| Half B | 0.88 / 0.80 / 0.96 | 1.28 / 1.14 / 1.21 | +22.2% / 1.08 / −41% ; +21.9% / 1.07 / −40% | yes | no |
| 44 newer | 0.93 / 0.88 / 1.01 | 1.22 / 1.12 / 1.20 | +20.7% / 1.07 / −38% ; +21.0% / 1.10 / −37% | yes | no |

- **About as good as the momentum combo, not better.** It is stronger after 2016 on three of four sets of stocks and
  weaker before on three of four.
- **Its half is uncorrelated with the gold half:** −0.02 a month, against +0.26 for the momentum half.
- **It needs no dollar reading.** Low Ratio B is the same entry the earlier studies found (EPP_RB_EPS.md,
  FLOOR_TILT.md: near or below BEAR is the better entry).

## 5. Now (purchase 2026-12-07)

The dollar is above its average, so RB-COMBO's dollar half buys the lowest Ratio B third. That is the same as RB-LOW
today. The gold half buys the calm third.

| Weight | Names (49, 10% stop on each) |
|---|---|
| 4.3% | AWK |
| 3.6% | PG, SCHW |
| 2.9% | HON |
| 2.2% | AAPL, ACN, ADBE, AVGO, AXP, BKR, CB, CHTR, CMCSA, CRM, EIX, ETR, FANG, JPM, KMI, LOW, MNST, MSFT, MU, NEE, NFLX, NVDA, OKE, PEP, PFE, PYPL, SO, UNP, V, WFC, WM, WMB, WMT |
| 1.4% | AMD, BMY, DOW, MAR, SPGI, TRGP, XOM |
| 0.7% | MMM, SBUX, SHW, UNH, VMC |

## Conclusion (hindsight; a hypothesis, never an input)

1. **Ratio B does not replace momentum in the dollar switch.** The swap fails its pass rule and trails the momentum
   combo in 7 of 8 cells. Ratio B and momentum are different signals (rank correlation +0.22), and the dollar's
   winner/loser effect belongs to momentum.
2. **Ratio B's value is as a level, not a switch.**
   - Always holding the lowest Ratio B third, beside the gold half, did as well as the momentum combo: Sharpe 1.13,
     −36%.
   - Its returns are uncorrelated with the gold half.
   - This is post-hoc and not better than momentum. It is a different route to the same result, consistent with
     the earlier finding that low Ratio B is the better entry.
3. **Keep DOLLAR_GOLD_COMBO.md as the strategy.** Use Ratio B to choose entries within it, or as a third sleeve. A
   three-sleeve version is tested in THREE_SLEEVE_COMBO.md.
