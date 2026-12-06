# NET LIQUIDITY SLOPE: the switch on the direction of net liquidity's 100-day average (HINDSIGHT)

NET_LIQUIDITY_SWITCH.md's strategy with the regime the owner specified. The regime is now the direction of net
liquidity's 100-day average, not the level crossing it:
- the average rising: hold the stocks our models read as most bullish;
- falling: the calmest third.

**Read this first.**
- **Fixed before the first run:** the regime rule, the robustness rows and the shown books, in the script's docstring,
  committed before the run (82bdcec0db).
- **Unchanged:** the six bull measures and the rule that chooses one (re-run on this regime), the book, the
  comparisons and the pass rule (NET_LIQUIDITY_SWITCH.md).
- **In sample:** the regime rule came after the crossing study's results were shown.
- **Labels only:** nothing here may enter a model, a fact sheet, a builder or a method rule (retro/README.md, "The
  one rule"). The scripts read only.

    python3 staging/retrospective/net_liquidity_slope.py                  # every table
    python3 staging/retrospective/net_liquidity_slope.py --json out.json  # also the chart data

## The regime

- **Net liquidity:** the Fed's total assets, less the Treasury General Account, less reverse repos with others. These
  are the H.4.1 Wednesday levels, each used only after the Friday that follows. Each trading day carries the latest
  level.
- **UP** if the 100-day average on the day before the purchase is above its value 20 trading days earlier (rising);
  else **DOWN**. Twenty trading days is about the month since the last purchase.
- **How often:** UP in 141 of 226 months (62%), in 39 spells (the crossing rule: 121 months, 60 spells).
  - 2008-2016: UP in 81 of 108 months. 2017-2026: UP in 60 of 118.
- **Against the crossing rule:** the two agree in 178 of 226 months (79%).
  - In 34 months the average was rising while the level sat below it.
  - In 14 it was falling while the level sat above it.

## 1. Choosing the measure: XUP again

Each measure's switch book, all 68, with the stop (return / Sharpe / worst drawdown):

| Measure | Full | 2008-16 | 2017-26 |
|---|---|---|---|
| FUND (the fundamental composite) | +15.7% / 1.00 / −37% | +12.1% / 0.75 / −37% | +19.1% / 1.29 / −24% |
| LABEL (the literal Bull/XBULL set) | +15.8% / 1.02 / −37% | +11.9% / 0.75 / −37% | +19.5% / 1.32 / −21% |
| ADJ | +16.2% / 1.02 / −36% | +12.5% / 0.77 / −36% | +19.7% / 1.30 / −25% |
| GAP | +17.2% / 1.03 / −36% | +13.1% / 0.78 / −36% | +21.0% / 1.30 / −25% |
| FEV (the fundamental expected return) | +18.2% / 1.07 / −40% | +14.6% / 0.83 / −40% | +21.6% / 1.33 / −23% |
| **XUP (the upside to the XBULL price; chosen)** | +18.2% / 1.03 / −38% | +16.7% / **0.90** / −38% | +19.6% / 1.19 / −26% |

As with the crossing, every measure is weak before 2017 and strong after. The rule again picks XUP, the weakest after
2016.

## 2. Does the measure pick bulls?

Average monthly return over equal weight: gross, one month, no stop, all 68 (t-stat, months):

| Pick | UP 2008-16 | UP 2017-26 | DOWN 2008-16 | DOWN 2017-26 |
|---|---|---|---|---|
| FUND | −0.21% (−1.2, 81) | +0.26% (+0.8, 60) | −0.20% (−0.7, 27) | +0.02% (+0.1, 58) |
| LABEL | −0.31% (−1.1, 81) | +0.53% (+1.8, 60) | −0.16% (−0.6, 27) | +0.06% (+0.3, 58) |
| ADJ | −0.20% (−1.0, 81) | +0.44% (+1.8, 60) | +0.02% (+0.0, 27) | +0.17% (+0.8, 58) |
| GAP | −0.09% (−0.4, 81) | +0.74% (+2.6, 60) | +0.58% (+1.6, 27) | +0.20% (+0.8, 58) |
| FEV | +0.05% (+0.2, 81) | +0.82% (+3.1, 60) | +0.45% (+1.4, 27) | +0.27% (+1.1, 58) |
| XUP | +0.35% (+1.4, 81) | +0.42% (+1.1, 60) | +0.47% (+1.3, 27) | +0.28% (+1.0, 58) |
| Calm third | −0.39% (−1.2, 81) | −0.91% (−2.6, 60) | −0.67% (−1.2, 27) | −0.24% (−0.8, 58) |

- **Rising liquidity after 2016:** the value-weighted bull measures stood out: FEV +0.82 points a month (t 3.1), GAP
  +0.74 (t 2.6).
- **Rising liquidity before 2017:** the pure fundamental readings (FUND, LABEL) lagged.
- **The calm third never beat equal weight,** in either regime or period. It lags least when liquidity falls after
  2016 (−0.24).

## 3. The backtest (XUP), all 68

| Book | Full | Volatility | Beta | 2008-16 | 2017-26 |
|---|---|---|---|---|---|
| **NL SLOPE SWITCH, 10% stop** | **+18.2% / 1.03 / −38%** | 17.7% | 0.72 | +16.7% / 0.90 / −38% | +19.6% / 1.19 / −26% |
| Its static mix (62% bulls, 38% calm), stop | +16.9% / 1.03 / −37% | 16.4% | 0.71 | +15.8% / 0.94 / −37% | +17.9% / 1.13 / −24% |
| Equal weight, stop | +16.6% / 1.02 / −40% | 16.4% | 0.73 | +15.4% / 0.90 / −40% | +17.8% / 1.15 / −23% |
| The crossing switch (NET_LIQUIDITY_SWITCH.md), stop | +16.9% / 1.01 / −41% | 16.8% | 0.68 | +14.2% / 0.83 / −41% | +19.3% / 1.21 / −27% |
| FLIP (rising calm, falling bulls), stop | +12.5% / 0.84 / −37% | 15.4% | 0.64 | +12.2% / 0.85 / −37% | +12.8% / 0.84 / −22% |
| Always bulls (XUP), stop | +20.0% / 1.03 / −40% | 19.7% | 0.81 | +18.5% / 0.93 / −40% | +21.5% / 1.12 / −27% |
| Always calm, stop | +11.1% / 0.85 / −34% | 13.5% | 0.55 | +10.8% / 0.80 / −34% | +11.3% / 0.89 / −21% |
| Gold sleeve, stop | +22.5% / 1.13 / −33% | 19.8% | 0.82 | +21.8% / 1.04 / −33% | +23.2% / 1.22 / −25% |
| THREE (THREE_SLEEVE_COMBO.md), stop | +20.7% / 1.13 / −36% | 18.0% | 0.77 | +19.2% / 1.02 / −36% | +22.0% / 1.25 / −23% |
| Half slope switch, half gold sleeve, stop | +20.6% / 1.12 / −36% | 18.2% | 0.77 | +19.5% / 1.00 / −36% | +21.6% / 1.26 / −25% |
| NL SLOPE SWITCH, no stop | +17.9% / 0.86 / −51% | 21.9% | 0.99 | +16.4% / 0.74 / −51% | +19.3% / 1.02 / −45% |
| SPY | +11.1% / 0.63 / −51% | 19.7% | 1.00 | +7.5% / 0.45 / −51% | +14.4% / 0.83 / −34% |

**By period:**

| Book | 2008-2009 | 2010-2016 | 2017-2026 | 2010-2026 |
|---|---|---|---|---|
| NL SLOPE SWITCH, stop | +23.3% / 0.88 / −38% | +14.9% / 0.96 / −21% | +19.6% / 1.19 / −26% | +17.7% / 1.09 / −26% |
| Static mix, stop | +13.2% / 0.63 / −37% | +16.6% / 1.14 / −18% | +17.9% / 1.13 / −24% | +17.4% / 1.13 / −24% |
| Equal weight, stop | +8.5% / 0.45 / −40% | +17.4% / 1.17 / −17% | +17.8% / 1.15 / −23% | +17.6% / 1.16 / −23% |
| Gold sleeve, stop | +30.0% / 0.99 / −33% | +19.6% / 1.14 / −22% | +23.2% / 1.22 / −25% | +21.7% / 1.19 / −25% |
| SPY | −9.1% / −0.10 / −51% | +12.8% / 0.86 / −19% | +14.4% / 0.83 / −34% | +13.7% / 0.84 / −34% |

- **The direction beats the crossing:** +1.3 points a year, a shallower worst drawdown (−38% against −41%), fewer
  switches and less turnover (140% a year against 157%).
- **But most of its lead is 2009:** +99.1% against equal weight's +61.9%. The average kept rising through QE1, so it
  held the bulls into the rebound.
  - 2010-2026: Sharpe 1.09 against 1.16 for equal weight with the stop.
  - 2010-2016: 0.96 against 1.17. Only 2017-2026 is ahead (1.19 against 1.15).
- **Correlation of its excess over equal weight:** +0.17 with the gold sleeve's (the crossing's: −0.19), +0.37 with
  THREE's.

## 4. The pass rule: failed on every set of stocks

| Stocks | 2008-16: switch / equal / mix | 2017-26: switch / equal / mix | Worst: switch / equal | Passes |
|---|---|---|---|---|
| All 68 | 0.898 / 0.904 / 0.94 | 1.19 / 1.15 / 1.13 | −38% / −40% | no |
| Half A | 1.01 / 0.99 / 1.02 | 1.01 / 1.09 / 0.95 | −35% / −34% | no |
| Half B | 0.69 / 0.80 / 0.78 | 1.16 / 1.14 / 1.12 | −46% / −45% | no |
| 44 newer | 0.8757 / 0.8758 / 0.91 | 1.18 / 1.12 / 1.09 | −35% / −40% | no |

- **Before 2017:**
  - it lost to its static mix on all four sets of stocks;
  - it lost to equal weight on three, two of them (all 68 and the 44 newer) by hairs.
- **After 2016:** it beat both on three of four; half A was the exception.

## 5. Does the regime matter? Yes, in both periods against its reverse

Sharpe with the stop, all 68:

| Book | 2008-16 | 2017-26 | Full |
|---|---|---|---|
| NL SLOPE SWITCH | **0.90** | **1.19** | +18.2% / 1.03 / −38% |
| FLIP (the reverse) | 0.85 | 0.84 | +12.5% / 0.84 / −37% |
| Always bulls | 0.93 | 1.12 | +20.0% / 1.03 / −40% |
| Always calm | 0.80 | 0.89 | +11.1% / 0.85 / −34% |
| Static mix | 0.94 | 1.13 | +16.9% / 1.03 / −37% |
| The crossing switch, for comparison | 0.83 | 1.21 | +16.9% / 1.01 / −41% |

- **The direction points the right way in both periods:** following it beat its reverse before 2017 (0.90 against
  0.85) and after (1.19 against 0.84).
  - The crossing rule's reverse had won before 2017. That difference is the main result of this study.
- **Before 2017, though,** simply always holding the bulls (0.93) or the static mix (0.94) did better. The regime added
  value only after 2016.

## 6. Robustness (all 68, with the stop)

| Variant | Full | Sharpe 2008-16 ; 2017-26 | Beats equal weight + stop in both halves |
|---|---|---|---|
| As fixed (100-day average, direction over 20 days) | +18.2% / 1.03 / −38% | 0.90 ; 1.19 | no |
| Direction over 5 trading days | +18.0% / 1.03 / −38% | 0.87 ; 1.21 | no |
| Direction over 60 trading days | +17.7% / 1.01 / −40% | 0.91 ; 1.12 | no |
| The 50-day average's direction | +14.6% / 0.88 / −40% | 0.63 ; 1.15 | no |
| The 200-day average's direction | +18.5% / 1.04 / −40% | 0.91 ; 1.20 | yes |
| The 20-week average of the weekly levels, over 4 weeks | +18.0% / 1.02 / −38% | 0.89 ; 1.18 | no |
| The crossing rule | +16.9% / 1.01 / −41% | 0.83 ; 1.21 | no |
| One-month picks | +17.6% / 0.98 / −38% | 0.85 ; 1.14 | no |
| Costs 0.20% | +17.5% / 1.00 / −39% | 0.87 ; 1.15 | no |
| Stop at 15% | +17.6% / 0.94 / −46% | 0.80 ; 1.10 | no |
| The second-best measure, FEV | +18.2% / 1.07 / −40% | 0.83 ; 1.33 | no |

- The result is stable across 5-, 20- and 60-day directions and the weekly version. Only the 200-day average gets
  past equal weight in both halves.
- The 50-day average is too fast and does worse (0.63 before 2017).

## 7. Calendar years, all 68

| Year | Rising months | Slope switch | Static mix | Equal + stop | Gold sleeve | SPY | Switch − equal + stop |
|---|---|---|---|---|---|---|---|
| 2008 | 11 / 12 | −23.8% | −24.2% | −27.3% | −18.3% | −34.6% | +3.5 |
| 2009 | 10 / 12 | +99.1% | +68.7% | +61.9% | +106.3% | +26.4% | +37.2 |
| 2010 | 10 / 12 | +14.4% | +15.0% | +20.0% | +27.4% | +15.1% | −5.6 |
| 2011 | 12 / 12 | +1.1% | +10.1% | +8.9% | −3.1% | +1.9% | −7.8 |
| 2012 | 5 / 12 | +18.3% | +14.7% | +17.9% | +20.6% | +16.0% | +0.4 |
| 2013 | 12 / 12 | +45.9% | +38.9% | +38.9% | +27.2% | +32.3% | +6.9 |
| 2014 | 12 / 12 | +21.9% | +21.2% | +18.7% | +19.4% | +13.5% | +3.2 |
| 2015 | 6 / 12 | −3.0% | −2.5% | −1.1% | +2.1% | +1.3% | −1.9 |
| 2016 | 3 / 12 | +11.9% | +23.0% | +21.9% | +51.1% | +12.0% | −9.9 |
| 2017 | 10 / 12 | +25.8% | +24.7% | +28.3% | +23.9% | +21.7% | −2.5 |
| 2018 | 2 / 12 | +4.7% | −3.6% | −2.8% | +5.5% | −4.6% | +7.5 |
| 2019 | 2 / 12 | +32.3% | +26.8% | +31.3% | +31.0% | +31.2% | +0.9 |
| 2020 | 10 / 12 | +20.0% | +22.1% | +23.4% | +39.2% | +18.4% | −3.4 |
| 2021 | 12 / 12 | +40.8% | +37.3% | +31.6% | +26.5% | +28.7% | +9.3 |
| 2022 | 1 / 12 | +1.5% | −3.4% | −6.9% | −10.2% | −18.2% | +8.3 |
| 2023 | 6 / 12 | +11.6% | +17.3% | +18.1% | +33.4% | +26.2% | −6.5 |
| 2024 | 5 / 12 | +24.2% | +25.5% | +19.9% | +23.4% | +24.9% | +4.3 |
| 2025 | 6 / 12 | +17.4% | +11.4% | +16.3% | +26.4% | +17.7% | +1.1 |
| 2026 | 6 / 10 | +21.3% | +26.3% | +23.7% | +39.6% | +7.6% | −2.4 |

- Ahead of equal weight with the stop in 11 of 19 years.
- **Best:** 2009 (+37.2), 2021 (rising all year, +9.3), 2022 (falling 11 months, +8.3), 2018 (falling 10 months, +7.5).
- **Worst:** 2016 (−9.9), 2011 (rising all year, −7.8) and 2023 (−6.5).

## 8. Shown, declared before this run: the crossing study's post-hoc books on this regime

Sharpe with the stop, 2008-16 ; 2017-26 ; full return / Sharpe / worst:

| Stocks | Equal + stop | Slope switch | Bulls / equal (XUP) | Bulls / equal (LABEL) | Gold sleeve | Slope + gold | THREE |
|---|---|---|---|---|---|---|---|
| All 68 | 0.90 ; 1.15 ; +16.6% / 1.02 / −40% | 0.90 ; 1.19 ; +18.2% / 1.03 / −38% | 0.95 ; 1.18 ; +19.7% / 1.06 / −40% | 0.82 ; 1.30 ; +17.3% / 1.06 / −38% | 1.04 ; 1.22 ; +22.5% / 1.13 / −33% | 1.00 ; 1.26 ; +20.6% / 1.12 / −36% | 1.02 ; 1.25 ; +20.7% / 1.13 / −36% |
| Half A | 0.99 ; 1.09 ; +16.5% / 1.04 / −34% | 1.01 ; 1.01 ; +17.4% / 1.00 / −35% | 1.05 ; 0.99 ; +18.7% / 1.02 / −36% | 0.71 ; 1.09 ; +14.4% / 0.89 / −41% | 1.10 ; 1.13 ; +21.4% / 1.11 / −30% | 1.10 ; 1.14 ; +19.7% / 1.11 / −32% | 1.15 ; 1.11 ; +20.0% / 1.13 / −32% |
| Half B | 0.80 ; 1.14 ; +16.6% / 0.96 / −45% | 0.69 ; 1.16 ; +17.8% / 0.92 / −46% | 0.74 ; 1.20 ; +19.6% / 0.97 / −47% | 0.89 ; 1.39 ; +20.1% / 1.14 / −36% | 0.96 ; 1.19 ; +23.9% / 1.07 / −40% | 0.87 ; 1.24 ; +21.1% / 1.04 / −43% | 0.90 ; 1.27 ; +21.4% / 1.08 / −41% |
| 44 newer | 0.88 ; 1.12 ; +16.4% / 0.99 / −40% | 0.88 ; 1.18 ; +18.7% / 1.02 / −35% | 0.92 ; 1.12 ; +19.5% / 1.02 / −36% | 0.88 ; 1.25 ; +17.8% / 1.06 / −36% | 0.99 ; 1.18 ; +22.2% / 1.08 / −35% | 0.97 ; 1.25 ; +20.7% / 1.10 / −35% | 0.96 ; 1.22 ; +20.4% / 1.09 / −38% |

- **Half slope switch, half gold sleeve:**
  - after 2016 it beat the gold sleeve alone on all four sets of stocks (1.14-1.26 against 1.13-1.22), as with the
    crossing;
  - before 2017 it tied or trailed it on all four;
  - over the full period it about ties the gold sleeve and THREE.
- **Bulls when rising, equal weight when falling** (XUP) beat equal weight in both halves clearly only on all 68 (the 44
  newer tie after 2016). Not robust.

## 9. Now (purchase 2026-12-07)

- **Net liquidity's 100-day average** is $5.823 trillion against $5.833 trillion twenty trading days earlier
  (−0.18%): **falling, so DOWN.** The level, $5.808 trillion, is below it too.
- **The book's three cohorts:**
  - **October:** rising, so bulls.
  - **November and December:** falling, so the calm third.
- **Target:** 43 names, 10% stop on each.

| Weight | Names |
|---|---|
| 4.3% | MAR, NEE, PFE |
| 2.9% | AAPL, AWK, AXP, CB, ETR, HON, JPM, KMI, MNST, PEP, PG, SBUX, SCHW, SO, UNP, V, WFC, WM, WMB, WMT |
| 1.4% | ADBE, AMD, AVGO, BKR, BMY, CHTR, CMCSA, CRM, DOW, EIX, F, LLY, LYB, MU, NFLX, NKE, NVDA, OKE, PYPL, XOM |

**This month's new pick (the calm third):** AAPL, AWK, AXP, BMY, CB, ETR, JPM, KMI, MAR, MNST, NEE, PEP, PFE, PG,
SBUX, SCHW, SO, UNP, V, WFC, WM, WMB, WMT.

**When the average turns up**, the bull pick would be: ADBE, AMD, AVGO, BKR, CHTR, CMCSA, CRM, DOW, EIX, F, GOOG,
LLY, LYB, MAR, MU, NEE, NFLX, NKE, NVDA, OKE, PFE, PYPL, SBUX.

## Conclusion (hindsight; a hypothesis, never an input)

1. **The direction is a better regime than the crossing,** and it points the right way in both periods.
   - Following it beat its reverse before 2017 (0.90 against 0.85) and after (1.19 against 0.84).
   - Full period: +18.2% a year, Sharpe 1.03, worst −38%; the crossing gave +16.9%, 1.01, −41%. It also switches less
     often.
2. **It still fails the pre-declared test.**
   - Before 2017 it did no better than equal weight with the stop (0.898 against 0.904) and worse than its static
     mix.
   - Most of its full-period lead is 2009; from 2010 its Sharpe is 1.09 against equal weight's 1.16.
3. **The calm half is still the weak part.** The calmest third lagged equal weight in every regime and period.
4. **The bull half pays after 2016 when liquidity rises,** most with the value-weighted measures (FEV +0.82 points a
   month, t 3.1). XUP, the measure the rule chose on 2008-2016, is the weakest of them after 2016.
5. **Best use, as before: a sleeve beside the gold switch.** Half and half beat the gold sleeve after 2016 on every set
   of stocks and about ties it over the full period. This direction rule diversifies less than the crossing did
   (correlation +0.17 against −0.19).

## Limits

- **Survivorship:** the 68 were chosen in 2026.
- **Era:** the signal's value is concentrated in 2009 and 2017-2026, and the H.4.1 components depend on Fed and
  Treasury policy.
- **Trading:** 140% turnover a year, flat 0.10% costs, the stop at the next day's close.
- **Measures:** the scenario prices and composites come from the retrospective archive's point-in-time models, whose
  judgement calls could carry hindsight.
- **The data run to 2026-12-04;** H.4.1 to 2026-12-02.
