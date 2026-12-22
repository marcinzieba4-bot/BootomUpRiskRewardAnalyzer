# DOLLAR-GOLD COMBO: half a dollar momentum switch, half the gold volatility switch (HINDSIGHT)

The strategy is REGIME_MOMENTUM.md's post-hoc D5 combo, rebuilt on GOLD_SWITCH.md's monthly engine with ROBUST_SEARCH.md's
10% stop.

**Read this first.**
- **Fixed before the first run:** the rules, the comparisons and the pass rule, on 2026-12-06, in the script's
  docstring.
- **In sample:**
  - The dollar half was found in REGIME_MOMENTUM.md's map on 2008-2026. Its honest version, chosen on 2008-2016
    alone, earned only +1.2%/yr (t 0.58) after 2016.
  - The 50/50 mix, the cohorts and the stop were set after seeing those results.
- **Gold:** its direction was chosen on 2008-2016 alone (REGIME_SELECT.md).
- **A true test:** every month from 2026-12-06 on.
- **Labels only:** nothing here may enter a model, a fact sheet, a builder or a method rule (retro/README.md, "The
  one rule"). The script reads only.

    python3 staging/retrospective/dollar_gold_combo.py                  # every table
    python3 staging/retrospective/dollar_gold_combo.py --json out.json  # also the chart data

## The rules

Each month, at the close after the month's first model date. The regimes are read from closes before the purchase.

| Half | Signal | Holding when the signal says risk-on | Holding when it says risk-off |
|---|---|---|---|
| Dollar (50%) | the dollar index against its 100-day average | below it: the third with the best total return from 26 to 4 weeks ago (winners) | above it: the worst third (losers) |
| Gold (50%) | gold futures against their 100-day average | above it: the most volatile third (252 days) | below it: the calmest third |

- **Cohorts:** each half holds its last three monthly picks equally, so a third of each half is replaced each month.
  Each pick is equal weight, a sixth of the money.
- **Stop:** sell any position 10% below the month's purchase price. The cash earns 0% until the next month.
- **Costs:** 0.10% of turnover, plus two trades per stop.

## 1. The backtest, all 68 stocks, 2008-01-07 to 2026-12-04

Return a year / Sharpe / worst drawdown:

| Book | Full period | Volatility | Beta | 2008-16 | 2017-26 |
|---|---|---|---|---|---|
| **COMBO, 10% stop** | **+21.2% / 1.13 / −35%** | 18.5% | 0.80 | +20.6% / 1.05 / −35% | +21.8% / 1.23 / −23% |
| Static mix (the control), 10% stop | +17.9% / 1.04 / −40% | 17.4% | 0.76 | +16.5% / 0.91 / −40% | +19.2% / 1.16 / −23% |
| Equal weight, 10% stop | +16.6% / 1.02 / −40% | 16.4% | 0.73 | +15.4% / 0.90 / −40% | +17.8% / 1.15 / −23% |
| Dollar half alone, 10% stop | +19.5% / 1.07 / −38% | 18.3% | 0.77 | +19.1% / 1.00 / −38% | +19.9% / 1.14 / −22% |
| Gold half alone, 10% stop | +22.5% / 1.13 / −33% | 19.8% | 0.82 | +21.8% / 1.04 / −33% | +23.2% / 1.22 / −25% |
| Half equal weight, half COMBO, 10% stop | +18.9% / 1.09 / −37% | 17.3% | 0.76 | +18.0% / 0.99 / −37% | +19.8% / 1.20 / −23% |
| COMBO, no stop | +21.8% / 1.00 / −43% | 22.1% | 1.05 | +20.6% / 0.90 / −43% | +22.9% / 1.12 / −37% |
| Equal weight | +17.3% / 0.90 / −45% | 19.9% | 0.97 | +15.7% / 0.78 / −45% | +18.8% / 1.04 / −37% |
| SPY | +11.1% / 0.63 / −51% | 19.7% | 1.00 | +7.5% / 0.45 / −51% | +14.4% / 0.83 / −34% |

**By period:**

| Book | 2008-2009 | 2010-2016 | 2017-2026 | 2010-2026 |
|---|---|---|---|---|
| COMBO, 10% stop | +26.0% / 0.93 / −35% | +19.1% / 1.18 / −18% | +21.8% / 1.23 / −23% | +20.7% / 1.21 / −23% |
| Static mix, 10% stop | +11.6% / 0.55 / −40% | +17.9% / 1.14 / −19% | +19.2% / 1.16 / −23% | +18.7% / 1.15 / −23% |
| Equal weight, 10% stop | +8.5% / 0.45 / −40% | +17.4% / 1.17 / −17% | +17.8% / 1.15 / −23% | +17.6% / 1.16 / −23% |
| SPY | −9.1% / −0.10 / −51% | +12.8% / 0.86 / −19% | +14.4% / 0.83 / −34% | +13.7% / 0.84 / −34% |

**How often it trades:**
- The dollar was below its average in 107 of 226 months (57 switches); gold was above its average in 139 (51 switches).
- One-way turnover is 178% a year. A full switch takes three months, as the cohorts roll.
- The two halves' monthly excesses correlate only +0.26.

## 2. The pass rule: passed on every set of stocks

To pass, the COMBO's Sharpe with the stop had to beat both equal weight with the stop and the static mix, in
2008-2016 and in 2017-2026, on every set of stocks. Its worst drawdown on all 68 also had to be no deeper than equal
weight's.

| Stocks | 2008-16: combo / equal / mix | 2017-26: combo / equal / mix | Worst drawdown: combo / equal | Passes |
|---|---|---|---|---|
| All 68 | 1.05 / 0.90 / 0.91 | 1.23 / 1.15 / 1.16 | −35% / −40% | yes |
| Half A | 1.12 / 0.99 / 1.06 | 1.16 / 1.09 / 1.07 | −31% / −34% | yes |
| Half B | 0.96 / 0.80 / 0.76 | 1.21 / 1.14 / 1.17 | −40% / −45% | yes |
| 44 newer | 1.01 / 0.88 / 0.86 | 1.20 / 1.12 / 1.15 | −37% / −40% | yes |

**PASSES.** The rule was fixed before the run, but the design was not out of sample (see "Read this first").

## 3. Robustness (all 68, with the stop)

| Variant | Full period | Sharpe 2008-16 ; 2017-26 | Beats equal weight + stop in both halves |
|---|---|---|---|
| As fixed | +21.2% / 1.13 / −35% | 1.05 ; 1.23 | yes |
| Both averages at 50 days | +19.4% / 1.08 / −37% | 0.99 ; 1.18 | yes |
| Both averages at 200 days | +20.5% / 1.09 / −38% | 0.96 ; 1.22 | yes |
| Momentum over 13-4 weeks | +20.9% / 1.12 / −37% | 1.03 ; 1.22 | yes |
| Momentum over 52-4 weeks | +21.3% / 1.15 / −35% | 1.09 ; 1.21 | yes |
| One-month picks, no cohorts | +23.2% / 1.19 / −34% | 0.98 ; 1.41 | yes |
| Costs 0.20% | +20.4% / 1.10 / −36% | 1.01 ; 1.19 | yes |
| Stop at 15% | +21.6% / 1.08 / −40% | 0.98 ; 1.19 | yes |

Every variant beats equal weight with the stop in both halves.

## 4. Calendar years, all 68

| Year | Months dollar down / gold up | COMBO | Static mix | Equal + stop | SPY | COMBO − equal |
|---|---|---|---|---|---|---|
| 2008 | 7 / 5 of 12 | −23.6% | −28.0% | −27.3% | −34.6% | +3.8 |
| 2009 | 9 / 12 of 12 | +107.0% | +72.6% | +61.9% | +26.4% | +45.1 |
| 2010 | 5 / 11 of 12 | +21.4% | +21.5% | +20.0% | +15.1% | +1.4 |
| 2011 | 7 / 10 of 12 | −1.0% | +5.0% | +8.9% | +1.9% | −9.9 |
| 2012 | 5 / 6 of 12 | +23.7% | +18.7% | +17.9% | +16.0% | +5.9 |
| 2013 | 7 / 1 of 12 | +33.7% | +39.3% | +38.9% | +32.3% | −5.3 |
| 2014 | 4 / 6 of 12 | +23.6% | +17.9% | +18.7% | +13.5% | +4.9 |
| 2015 | 3 / 1 of 12 | +0.1% | −1.8% | −1.1% | +1.3% | +1.2 |
| 2016 | 5 / 9 of 12 | +38.3% | +29.2% | +21.9% | +12.0% | +16.4 |
| 2017 | 7 / 6 of 12 | +29.9% | +27.2% | +28.3% | +21.7% | +1.6 |
| 2018 | 4 / 5 of 12 | +5.4% | −1.5% | −2.8% | −4.6% | +8.2 |
| 2019 | 3 / 9 of 12 | +30.0% | +30.0% | +31.3% | +31.2% | −1.3 |
| 2020 | 9 / 11 of 12 | +33.8% | +26.1% | +23.4% | +18.4% | +10.4 |
| 2021 | 4 / 4 of 12 | +26.8% | +39.0% | +31.6% | +28.7% | −4.7 |
| 2022 | 1 / 6 of 12 | −7.2% | −7.3% | −6.9% | −18.2% | −0.3 |
| 2023 | 8 / 8 of 12 | +24.9% | +21.0% | +18.1% | +26.2% | +6.8 |
| 2024 | 6 / 12 of 12 | +23.6% | +19.3% | +19.9% | +24.9% | +3.8 |
| 2025 | 8 / 12 of 12 | +23.7% | +16.7% | +16.3% | +17.7% | +7.5 |
| 2026 | 5 / 5 of 10 | +31.3% | +27.8% | +23.7% | +7.6% | +7.6 |

Ahead of equal weight with the stop in 14 of 19 years.

**The worst months:**

| Month | COMBO | Equal + stop | SPY |
|---|---|---|---|
| 2008-10 | −13.3% | −14.0% | −16.5% |
| 2022-04 | −11.4% | −7.3% | −8.8% |
| 2022-06 | −10.3% | −9.3% | −8.2% |
| 2020-03 | −9.7% | −9.7% | −12.5% |
| 2018-12 | −8.9% | −9.8% | −8.8% |
| 2022-09 | −8.9% | −9.0% | −9.2% |

## 5. Now: the purchase of 2026-12-07

**Signals:**
- **Dollar index:** 104.90 against its 100-day average of 101.28 (+3.6%): above it. The dollar half buys the 26-4
  week **losers**.
- **Gold:** 3,783 against 4,166 (−9.2%): below it. The gold half buys the **calmest** third.
- The October and November formations read the same.

**Target:** 54 names. Each monthly pick is a sixth of the money; a name picked more than once adds up. Every position
has a 10% stop.

| Weight | Names |
|---|---|
| 3.6% each | ETR, KMI, NEE, PEP, SO, WM, WMB, WMT |
| 2.2% each | AAPL, AWK, AXP, CB, CHTR, DOW, EIX, HON, JPM, LYB, MNST, NFLX, NKE, PFE, PG, SCHW, UNP, V, WFC, XOM |
| 1.4% each | AVGO, BKR, BMY, CMCSA, FANG, GOOG, IBM, LOW, MMM, SBUX, SYK, VMC |
| 0.7% each | ACN, ADBE, AMD, CAT, F, INTC, LMT, MAR, MU, NVDA, OKE, RCL, UNH, UPS |

- **This month's new picks** (a sixth of the money each):
  - **Dollar half, the losers:** ADBE, AMD, AVGO, BKR, CAT, CHTR, DOW, EIX, F, FANG, GOOG, HON, IBM, INTC, KMI, LYB,
    MU, NFLX, NKE, NVDA, OKE, UNH, WMB.
  - **Gold half, the calm third:** AAPL, AWK, AXP, BMY, CB, ETR, JPM, KMI, MAR, MNST, NEE, PEP, PFE, PG, SBUX, SCHW,
    SO, UNP, V, WFC, WM, WMB, WMT.
- **The November formation** is computed at the first trading day of November, as the engine's months end with
  October.

## Conclusion (hindsight; a hypothesis, never an input)

1. **The combo passed its pre-declared test.** It beat equal weight with the stop, and its own static mix, on Sharpe
   in both halves of time on every set of stocks, with a shallower worst drawdown.
   - +21.2% a year, Sharpe 1.13, worst −35%.
   - Against equal weight with the stop: +16.6%, 1.02, −40%. Against SPY: +11.1%, 0.63, −51%.
2. **Most of the edge is the gold half.** Alone it has the same Sharpe, 1.13. The dollar half's job is diversification:
   - the two halves' excesses correlate only +0.26;
   - the combo is less volatile than the gold half alone (18.5% against 19.8%);
   - it no longer depends on one signal.
3. **After 2009 the edge is real but modest.**
   - 2010-2026: Sharpe 1.21 against 1.16 for equal weight with the stop, +3.1 points a year, the same worst drawdown.
   - 2009 alone added 45 points.
4. **The stop does most of the risk work.** Without it the combo's worst drawdown is −43%. With it, −35%.
5. **The honest record of the dollar half is weaker than this backtest.** Chosen on 2008-2016 alone, it barely helped
   after 2016. Treat the combo as a hypothesis to run live and judge from 2026-12-06 on.

## Limits

- **Survivorship:** the 68 were chosen in 2026. That inflates the volatile third, the winners and every return against
  SPY.
- **Trading:** 178% one-way turnover a year. Costs are a flat 0.10%, with no taxes, spreads or impact (0.20% still
  works).
- **Stops:** a stop sells at the next day's close, with no gaps modelled beyond the daily close.
- **The data run to 2026-12-04:** the last cohort is held to that day.
