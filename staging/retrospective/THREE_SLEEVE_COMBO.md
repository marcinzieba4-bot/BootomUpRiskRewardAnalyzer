# THREE-SLEEVE COMBO: gold switch, dollar momentum switch and the lowest Ratio B third, a third each (HINDSIGHT)

DOLLAR_GOLD_COMBO.md's two halves, plus RB_GOLD_COMBO.md's post-hoc low-Ratio-B sleeve as a third, equal sleeve. Same
engine: three monthly cohorts per sleeve, the 10% stop and 0.10% costs.

**Read this first.**
- **Fixed before the first run:** the rules, the comparisons, the pass rule and the question, on 2026-12-06, in the
  script's docstring. Every book is printed.
- **In sample:**
  - The dollar sleeve was found on 2008-2026 (REGIME_MOMENTUM.md).
  - The Ratio B sleeve was chosen after RB_GOLD_COMBO.md's run had shown how it did.
- **Gold:** its direction was chosen on 2008-2016 alone (REGIME_SELECT.md).
- **A true test:** every month from 2026-12-06 on.
- **Labels only:** nothing here may enter a model, a fact sheet, a builder or a method rule (retro/README.md, "The
  one rule"). The script reads only.

    python3 staging/retrospective/three_sleeve_combo.py                  # every table
    python3 staging/retrospective/three_sleeve_combo.py --json out.json  # also the chart data

## The rules

Each month, at the close after the month's first model date. The regimes are read from closes before the purchase.

| Sleeve | Signal | Holding |
|---|---|---|
| Gold (1/3) | gold futures against their 100-day average | above it: the most volatile third (252 days); below it: the calmest third |
| Dollar (1/3) | the dollar index against its 100-day average | below it: the third with the best total return from 26 to 4 weeks ago (winners); above it: the worst third (losers) |
| Ratio B (1/3) | none | always the third with the lowest Ratio B at the month's first model date (ratio_b_basket.py's rank_key) |

- **Cohorts:** each sleeve holds its last three monthly picks equally. Each pick is equal weight, a ninth of the money.
  A name picked by more than one sleeve adds up.
- **Stop:** sell any position 10% below the month's purchase price. The cash earns 0% until the next month.
- **Costs:** 0.10% of turnover, plus two trades per stop.

## 1. The backtest, all 68 stocks, 2008-01-07 to 2026-12-04

Return a year / Sharpe / worst drawdown, all after costs:

| Book | Full period | Volatility | Beta | 2008-16 | 2017-26 |
|---|---|---|---|---|---|
| **THREE, 10% stop** | **+20.7% / 1.13 / −36%** | 18.0% | 0.77 | +19.2% / 1.02 / −36% | +22.0% / 1.25 / −23% |
| THREE's static mix (the control), 10% stop | +18.4% / 1.06 / −40% | 17.4% | 0.75 | +16.3% / 0.92 / −40% | +20.3% / 1.20 / −23% |
| COMBO (two sleeves, DOLLAR_GOLD_COMBO.md), 10% stop | +21.2% / 1.13 / −35% | 18.5% | 0.80 | +20.6% / 1.05 / −35% | +21.8% / 1.23 / −23% |
| Equal weight, 10% stop | +16.6% / 1.02 / −40% | 16.4% | 0.73 | +15.4% / 0.90 / −40% | +17.8% / 1.15 / −23% |
| RB-LOW COMBO (half gold, half Ratio B), 10% stop | +21.0% / 1.13 / −36% | 18.3% | 0.78 | +19.0% / 1.01 / −36% | +22.9% / 1.25 / −24% |
| GOLD-HEAVY (50 / 25 / 25), 10% stop | +21.2% / 1.14 / −35% | 18.3% | 0.79 | +19.9% / 1.03 / −35% | +22.4% / 1.25 / −23% |
| Gold sleeve alone, 10% stop | +22.5% / 1.13 / −33% | 19.8% | 0.82 | +21.8% / 1.04 / −33% | +23.2% / 1.22 / −25% |
| Dollar sleeve alone, 10% stop | +19.5% / 1.07 / −38% | 18.3% | 0.77 | +19.1% / 1.00 / −38% | +19.9% / 1.14 / −22% |
| Ratio B sleeve alone, 10% stop | +19.2% / 1.07 / −39% | 18.0% | 0.73 | +16.0% / 0.91 / −39% | +22.2% / 1.21 / −25% |
| Half equal weight, half THREE, 10% stop | +18.7% / 1.09 / −38% | 17.1% | 0.75 | +17.3% / 0.97 / −38% | +19.9% / 1.21 / −23% |
| THREE, no stop | +21.2% / 1.00 / −45% | 21.7% | 1.03 | +19.2% / 0.87 / −45% | +23.1% / 1.13 / −38% |
| Equal weight | +17.3% / 0.90 / −45% | 19.9% | 0.97 | +15.7% / 0.78 / −45% | +18.8% / 1.04 / −37% |
| SPY | +11.1% / 0.63 / −51% | 19.7% | 1.00 | +7.5% / 0.45 / −51% | +14.4% / 0.83 / −34% |

GOLD-HEAVY and RB-LOW COMBO were shown, not chosen among: picking the best of them now would be a fresh look-ahead.

**By period:**

| Book | 2008-2009 | 2010-2016 | 2017-2026 | 2010-2026 |
|---|---|---|---|---|
| THREE, 10% stop | +22.7% / 0.87 / −36% | +18.2% / 1.16 / −18% | +22.0% / 1.25 / −23% | +20.4% / 1.21 / −23% |
| Static mix, 10% stop | +13.0% / 0.60 / −40% | +17.3% / 1.12 / −22% | +20.3% / 1.20 / −23% | +19.0% / 1.17 / −23% |
| COMBO, 10% stop | +26.0% / 0.93 / −35% | +19.1% / 1.18 / −18% | +21.8% / 1.23 / −23% | +20.7% / 1.21 / −23% |
| Equal weight, 10% stop | +8.5% / 0.45 / −40% | +17.4% / 1.17 / −17% | +17.8% / 1.15 / −23% | +17.6% / 1.16 / −23% |
| SPY | −9.1% / −0.10 / −51% | +12.8% / 0.86 / −19% | +14.4% / 0.83 / −34% | +13.7% / 0.84 / −34% |

**How the sleeves move together.** Monthly correlation of each sleeve's excess over equal weight with the stop:

| | Dollar | Ratio B |
|---|---|---|
| Gold | +0.26 | −0.02 |
| Dollar | | +0.09 |

**How often it trades** (one way, a year): THREE 132%, COMBO 178%, the Ratio B sleeve alone 77%, the static mix 72%,
equal weight 4%.

## 2. The pass rule: passed on every set of stocks

THREE's Sharpe with the stop had to beat equal weight's and its own static mix's, in both halves of time, on every set
of stocks. Its worst drawdown on all 68 could be no deeper than equal weight's.

| Stocks | 2008-16: three / equal / mix | 2017-26: three / equal / mix | Worst drawdown: three / equal | Passes |
|---|---|---|---|---|
| All 68 | 1.02 / 0.90 / 0.92 | 1.25 / 1.15 / 1.20 | −36% / −40% | **yes** |
| Half A | 1.15 / 0.99 / 1.09 | 1.11 / 1.09 / 1.04 | −32% / −34% | **yes** |
| Half B | 0.90 / 0.80 / 0.75 | 1.27 / 1.14 / 1.23 | −41% / −45% | **yes** |
| 44 newer | 0.96 / 0.88 / 0.85 | 1.22 / 1.12 / 1.18 | −38% / −40% | **yes** |

## 3. The question asked: does the third sleeve add anything? A tie

Sharpe with the stop, THREE / COMBO:

| Stocks | 2008-16 | 2017-26 | Full: three ; combo |
|---|---|---|---|
| All 68 | 1.02 / 1.05 | 1.25 / 1.23 | +20.7% / 1.13 / −36% ; +21.2% / 1.13 / −35% |
| Half A | 1.15 / 1.12 | 1.11 / 1.16 | +20.0% / 1.13 / −32% ; +20.9% / 1.14 / −31% |
| Half B | 0.90 / 0.96 | 1.27 / 1.21 | +21.4% / 1.08 / −41% ; +21.9% / 1.07 / −40% |
| 44 newer | 0.96 / 1.01 | 1.22 / 1.20 | +20.4% / 1.09 / −38% ; +21.0% / 1.10 / −37% |

- **THREE is ahead in 4 of 8 cells.** It is behind before 2017 on three of four sets of stocks and ahead after 2016 on
  three of four. It is ahead of COMBO in 8 of 19 calendar years.
- **It earns about half a point a year less,** almost all of it in 2009 (+94.9% against +107.0%): the low Ratio B third
  bounced less than the momentum losers. In 2010-2026 the two have the same Sharpe, 1.21.
- **What the third sleeve buys is smoothness, not return:**
  - volatility 18.0% against 18.5%, beta 0.77 against 0.80;
  - turnover 132% against 178% a year (at 0.10% that saves only 0.05 points a year, but it is a quarter fewer trades);
  - the Ratio B sleeve is uncorrelated with the other two (−0.02 and +0.09), so the book leans less on any one signal.

## 4. Robustness (all 68, with the stop)

| Variant | Full period | Sharpe 2008-16 ; 2017-26 | Beats equal weight + stop in both halves |
|---|---|---|---|
| As fixed | +20.7% / 1.13 / −36% | 1.02 ; 1.25 | yes |
| Both averages at 50 days | +19.5% / 1.10 / −37% | 0.98 ; 1.21 | yes |
| Both averages at 200 days | +20.2% / 1.10 / −38% | 0.96 ; 1.24 | yes |
| Momentum over 13-4 weeks | +20.4% / 1.12 / −38% | 1.01 ; 1.24 | yes |
| Momentum over 52-4 weeks | +20.7% / 1.14 / −36% | 1.06 ; 1.24 | yes |
| One-month picks, no cohorts | +22.0% / 1.18 / −35% | 0.98 ; 1.37 | yes |
| Costs 0.20% | +20.0% / 1.10 / −37% | 0.99 ; 1.21 | yes |
| Stop at 15% | +21.0% / 1.08 / −41% | 0.95 ; 1.21 | yes |

- Every variant beats equal weight with the stop in both halves.
- **Against COMBO's same variants (DOLLAR_GOLD_COMBO.md, section 3):**
  - THREE is a little better with 50-day averages (1.10 against 1.08) and 200-day averages (1.10 against 1.09);
  - it is a little worse with 52-4 week momentum (1.14 against 1.15) and one-month picks (1.18 against 1.19);
  - it is the same with 13-4 week momentum, at 0.20% costs and with the 15% stop.

## 5. Calendar years, all 68

| Year | THREE | COMBO | Static mix | Equal + stop | SPY | THREE − equal + stop |
|---|---|---|---|---|---|---|
| 2008 | −22.9% | −23.6% | −25.9% | −27.3% | −34.6% | +4.4 |
| 2009 | +94.9% | +107.0% | +72.3% | +61.9% | +26.4% | +33.1 |
| 2010 | +19.4% | +21.4% | +19.5% | +20.0% | +15.1% | −0.6 |
| 2011 | +2.6% | −1.0% | +6.6% | +8.9% | +1.9% | −6.3 |
| 2012 | +20.3% | +23.7% | +17.0% | +17.9% | +16.0% | +2.4 |
| 2013 | +36.6% | +33.7% | +40.4% | +38.9% | +32.3% | −2.3 |
| 2014 | +22.4% | +23.6% | +18.5% | +18.7% | +13.5% | +3.7 |
| 2015 | −3.6% | +0.1% | −4.8% | −1.1% | +1.3% | −2.5 |
| 2016 | +35.3% | +38.3% | +29.3% | +21.9% | +12.0% | +13.5 |
| 2017 | +31.0% | +29.9% | +29.1% | +28.3% | +21.7% | +2.7 |
| 2018 | +3.6% | +5.4% | −1.0% | −2.8% | −4.6% | +6.4 |
| 2019 | +29.2% | +30.0% | +29.1% | +31.3% | +31.2% | −2.2 |
| 2020 | +30.3% | +33.8% | +25.3% | +23.4% | +18.4% | +6.9 |
| 2021 | +31.7% | +26.8% | +39.9% | +31.6% | +28.7% | +0.1 |
| 2022 | −4.9% | −7.2% | −5.0% | −6.9% | −18.2% | +2.0 |
| 2023 | +24.3% | +24.9% | +21.7% | +18.1% | +26.2% | +6.2 |
| 2024 | +25.4% | +23.6% | +22.4% | +19.9% | +24.9% | +5.5 |
| 2025 | +20.1% | +23.7% | +15.5% | +16.3% | +17.7% | +3.8 |
| 2026 | +34.2% | +31.3% | +31.8% | +23.7% | +7.6% | +10.5 |

- **Ahead of equal weight with the stop in 14 of 19 years.**
- **The worst years for the idea** were 2011 (−6.3), 2015 (−2.5), 2013 (−2.3) and 2019 (−2.2).

**The worst months:**

| Month | THREE | Equal + stop | SPY |
|---|---|---|---|
| 2008-10 | −13.9% | −14.0% | −16.5% |
| 2022-06 | −11.0% | −9.3% | −8.2% |
| 2020-03 | −10.5% | −9.7% | −12.5% |
| 2022-04 | −10.5% | −7.3% | −8.8% |
| 2018-12 | −9.5% | −9.8% | −8.8% |
| 2022-09 | −9.3% | −9.0% | −9.2% |

## 6. Now: the purchase of 2026-12-07

**Signals:**
- **Dollar index:** 104.90 against its 100-day average of 101.28 (+3.6%): above it. The dollar sleeve buys the 26-4
  week **losers**.
- **Gold:** 3,783 against 4,166 (−9.2%): below it. The gold sleeve buys the **calmest** third.
- **Ratio B:** the lowest third at the latest model date before the purchase.
- The October and November formations read the same.
- **Decision days:** each formation is read at the day before the purchase that follows the month's first model dates
  (the engine's rule, as RB_GOLD_COMBO.md does). DOLLAR_GOLD_COMBO.md read November at its first trading day instead,
  so its November dollar and gold thirds differ in a few names.

**Target:** 60 names. Each monthly pick is a ninth of the money. Every position has a 10% stop.

| Weight | Names |
|---|---|
| 3.4% | HON |
| 2.9% each | AWK, CHTR, EIX, NFLX |
| 2.4% each | ADBE, AVGO, BKR, CMCSA, DOW, ETR, KMI, LOW, NEE, PEP, PG, SCHW, SO, WMT |
| 1.9% each | ACN, FANG, MU, NVDA, OKE, WM, WMB |
| 1.4% each | AAPL, AMD, AXP, CB, CRM, JPM, LYB, MNST, MSFT, NKE, PFE, PYPL, UNP, V, VMC, WFC, XOM |
| 1.0% each | BMY, CAT, GOOG, IBM, INTC, MAR, SBUX, SPGI, TRGP, UNH |
| 0.5% each | F, LMT, MMM, RCL, SHW, SYK, UPS |

**This month's new picks** (a ninth of the money each):
- **Dollar sleeve, the losers:** ADBE, AMD, AVGO, BKR, CAT, CHTR, DOW, EIX, F, FANG, GOOG, HON, IBM, INTC, KMI, LYB, MU,
  NFLX, NKE, NVDA, OKE, UNH, WMB.
- **Gold sleeve, the calm third:** AAPL, AWK, AXP, BMY, CB, ETR, JPM, KMI, MAR, MNST, NEE, PEP, PFE, PG, SBUX, SCHW, SO,
  UNP, V, WFC, WM, WMB, WMT.
- **Ratio B sleeve, the lowest third:** ACN, ADBE, AMD, AVGO, AWK, BKR, CHTR, CMCSA, CRM, EIX, FANG, HON, LOW, MSFT, MU,
  NFLX, NVDA, OKE, PYPL, SCHW, SPGI, TRGP, UNH.

**Overlaps today.**
- With the dollar above its average, December's dollar losers and the Ratio B sleeve's cheap third share 13 of 23
  names: ADBE, AMD, AVGO, BKR, CHTR, EIX, FANG, HON, MU, NFLX, NVDA, OKE, UNH. October's and November's share 9 and 10.
  The gold sleeve's calm third shares only 2-4 names with either.
- So today THREE leans further toward recent losers than COMBO does. When the dollar falls, the dollar sleeve flips to
  winners and the two sleeves will overlap less.

## Conclusion (hindsight; a hypothesis, never an input)

1. **The three-sleeve combo passed its pre-declared test.** It beat equal weight with the stop, and its own static mix,
   on Sharpe in both halves on every set of stocks, with a shallower worst drawdown. It did so in every robustness
   variant.
   - +20.7% a year, Sharpe 1.13, worst −36%.
   - Equal weight with the stop: +16.6%, 1.02, −40%. SPY: +11.1%, 0.63, −51%.
2. **The third sleeve adds no return.** Against the two-sleeve COMBO it is a tie on Sharpe: 4 of 8 cells, and 1.13
   against 1.13 in full. It gives up 0.5 points a year, almost all in the 2009 rebound.
3. **It adds smoothness and independence:**
   - lower volatility and beta;
   - a quarter less turnover;
   - a sleeve uncorrelated with the other two, needing no dollar reading.
   - It was a little stronger after 2016 on three of four sets of stocks.
4. **Choose between the two by what you value, not by the backtest.**
   - COMBO is simpler and was a hair better before 2017.
   - THREE is calmer and less dependent on the in-sample dollar rule. That rule was the weakest-justified part of
     COMBO: chosen on 2008-2016 alone, it barely helped after 2016 (DOLLAR_GOLD_COMBO.md).
5. **Both remain hypotheses.** The dollar and Ratio B sleeves were chosen with the whole record in view. Judge them live
   from 2026-12-06.

## Limits

- **Survivorship:** the 68 were chosen in 2026. That inflates the volatile third, the winners and every return against
  SPY.
- **Trading:** 132% one-way turnover a year. Costs are a flat 0.10%, with no taxes, spreads or impact (0.20% still
  works).
- **Stops:** a stop sells at the next day's close, with no gaps modelled beyond the daily close.
- **Ratio B:** its readings are the retrospective archive's point-in-time models, built in 2026 under frozen rules.
  Their judgement calls (each ticker's README section) could still carry hindsight.
- **The data run to 2026-12-04:** the last cohort is held to that day.
