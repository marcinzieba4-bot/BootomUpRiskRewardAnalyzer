# GOLD SWITCH: the high- or low-volatility third of the 68, on gold's trend (HINDSIGHT)

The strategy turns REGIME_SELECT.md's post-hoc finding into a rule. Each month it holds one third of the 68 US
stocks:
- the most volatile third when gold is above its 100-day average;
- the calmest third when gold is below it.

Positions are equal weight, with a 10% stop on each.

**Read this first: this is hindsight.**
- **The part chosen out of sample:** gold, and holding high volatility when gold is up, were picked from 2008-2016
  alone (REGIME_SELECT.md, H3).
- **The parts set in sample:** the 100-day average, the volatility thirds and the stop were set after seeing all of
  2008-2026.
- **The true test starts now:** the rules and the pass test were written into the script's docstring on 2026-12-06,
  before its first run. Every month from now is a true test.

This is a label, not an input. Nothing here may enter a model, a fact sheet, a builder or a method rule
(retro/README.md, "The one rule"). The script reads only.

    python3 staging/retrospective/gold_switch.py                  # every table
    python3 staging/retrospective/gold_switch.py --json out.json  # also the chart data

## The rules

- **Universe:** the 68 US stocks listed at each month's first as-of date. The book is bought at the next close and
  held to the next month's purchase.
- **Signal:** the gold futures close (Yahoo GC=F) against its 100-day average, read from closes before the purchase.
  - **Above, risk-on:** hold the third of the names with the highest 252-day volatility.
  - **Below, risk-off:** hold the third with the lowest.
  - Volatility is measured on each name's total-return index. Names are equal weight within the third.
- **Stop:** sell any position that falls 10% below its purchase price. The cash earns 0% until the next month.
- **Costs:** 0.10% of turnover, plus two trades for each stop.
- **Bar to beat:**
  - EQUAL FIX10: equal weight of all listed names, with the same stop.
  - MIX FIX10: the switch's average holdings, held every month. The switch spends 139 of 226 months risk-on, so this
    is 62% in the high third and 38% in the low third, all the time. The gap to it is what the timing adds.

## 1. The backtest, all 68, 2008-01-07 to 2026-12-04

Each cell gives return / Sharpe / worst drawdown.

| Book | Result | Volatility | Beta | 2008-2016 | 2017-2026 |
|---|---|---|---|---|---|
| **GOLD SWITCH** | **+23.4% / 1.13 / −29%** | 20.5% | 0.82 | +21.1% / 0.99 / −29% | +25.4% / 1.27 / −26% |
| MIX FIX10 | +18.7% / 1.05 / −39% | 17.9% | 0.77 | +16.9% / 0.92 / −39% | +20.3% / 1.19 / −24% |
| EQUAL FIX10 | +16.6% / 1.02 / −40% | 16.4% | 0.73 | +15.4% / 0.90 / −40% | +17.8% / 1.15 / −23% |
| ALWAYS HIGH FIX10 | +22.8% / 1.02 / −44% | 22.7% | 0.91 | +19.6% / 0.87 / −44% | +25.8% / 1.18 / −26% |
| ALWAYS LOW FIX10 | +11.0% / 0.85 / −33% | 13.4% | 0.54 | +11.2% / 0.84 / −33% | +10.7% / 0.86 / −21% |
| BOTH FIX10 (gold and the dollar agree, else equal weight) | +22.6% / 1.18 / −34% | 18.7% | 0.77 | +19.7% / 1.00 / −34% | +25.3% / 1.38 / −24% |
| CORE + SWITCH FIX10 (half equal weight, half the switch) | +20.1% / 1.11 / −35% | 18.0% | 0.78 | +18.4% / 0.97 / −35% | +21.7% / 1.25 / −24% |
| WALK-FORWARD FIX10 (learns the direction from the past) | +21.7% / 1.07 / −40% | 20.2% | 0.81 | +17.7% / 0.88 / −40% | +25.4% / 1.27 / −26% |
| GOLD SWITCH, no stop | +24.8% / 1.04 / −43% | 24.1% | 1.06 | +22.5% / 0.92 / −37% | +27.0% / 1.16 / −43% |
| EQUAL | +17.3% / 0.90 / −45% | 19.9% | 0.97 | +15.7% / 0.78 / −45% | +18.8% / 1.04 / −37% |
| SPY | +11.1% / 0.63 / −51% | 19.7% | 1.00 | +7.5% / 0.45 / −51% | +14.4% / 0.83 / −34% |

- **Activity:** risk-on in 139 of 226 months, with 51 switches, about 2.7 a year.
- **Turnover:** about 320% of the book a year (one-way), against equal weight's 4%. Its cost is in the figures.
- **The variants were shown, not chosen among.** BOTH has the best Sharpe (1.18) but trades even more (370% a year).

## 2. The pass rule (fixed before the run): failed by one cell

The switch had to beat both EQUAL FIX10's and MIX FIX10's Sharpe in both halves, on stock halves A and B and on
NEW44. It also had to have a shallower worst drawdown than EQUAL FIX10 on all 68.

| Stocks | 2008-16: switch / equal / mix | 2017-26: switch / equal / mix | Worst drawdown: switch / equal | Passes |
|---|---|---|---|---|
| All 68 | 0.99 / 0.90 / 0.92 | 1.27 / 1.15 / 1.19 | −29% / −40% | yes |
| A | 1.07 / 0.99 / **1.09** | 1.16 / 1.09 / 1.03 | −25% / −34% | **no** |
| B | 0.89 / 0.80 / 0.72 | 1.21 / 1.14 / 1.16 | −39% / −45% | yes |
| NEW44 | 0.95 / 0.88 / 0.86 | 1.21 / 1.12 / 1.15 | −33% / −40% | yes |

**It does not pass.** On stock half A in 2008-2016, the static mix's Sharpe was 0.02 higher. Every other cell wins.

Each cell below gives return / Sharpe / worst drawdown.

| Book | All 68 | A | B | NEW44 |
|---|---|---|---|---|
| GOLD SWITCH | +23.4% / 1.13 / −29% | +22.3% / 1.11 / −25% | +23.8% / 1.04 / −39% | +22.9% / 1.07 / −33% |
| MIX FIX10 | +18.7% / 1.05 / −39% | +18.4% / 1.06 / −32% | +18.1% / 0.93 / −50% | +18.3% / 1.00 / −41% |
| EQUAL FIX10 | +16.6% / 1.02 / −40% | +16.5% / 1.04 / −34% | +16.6% / 0.96 / −45% | +16.4% / 0.99 / −40% |
| BOTH FIX10 | +22.6% / 1.18 / −34% | +22.9% / 1.21 / −30% | +22.4% / 1.08 / −38% | +22.4% / 1.14 / −35% |
| CORE + SWITCH FIX10 | +20.1% / 1.11 / −35% | +19.6% / 1.12 / −28% | +20.4% / 1.03 / −42% | +19.8% / 1.07 / −36% |

## 3. By period (added after the first run): the edge is not steady

Each cell gives return / Sharpe / worst drawdown.

| Book | 2008-2009 | 2010-2016 | 2017-2026 | 2010-2026 |
|---|---|---|---|---|
| GOLD SWITCH | +33.3% / **1.04** / −29% | +17.9% / 1.04 / −24% | +25.4% / **1.27** / −26% | +22.3% / **1.18** / −26% |
| MIX FIX10 | +12.0% / 0.55 / −39% | +18.3% / 1.14 / −19% | +20.3% / 1.19 / −24% | +19.5% / 1.17 / −24% |
| EQUAL FIX10 | +8.5% / 0.45 / −40% | +17.4% / **1.17** / −17% | +17.8% / 1.15 / −23% | +17.6% / 1.16 / −23% |
| ALWAYS HIGH FIX10 | +18.8% / 0.68 / −44% | +19.9% / 1.00 / −29% | +25.8% / 1.18 / −26% | +23.3% / 1.11 / −29% |
| SPY | −9.1% / −0.10 / −51% | +12.8% / 0.86 / −19% | +14.4% / 0.83 / −34% | +13.7% / 0.84 / −34% |

- **2008-2009:** it held the calm third through most of the crash and the volatile third in the 2009 rebound.
  Survivorship flatters that rebound most.
- **2010-2016:** it lost per unit of risk. Its Sharpe was 1.04, against 1.14 for its mix and 1.17 for equal weight,
  with a deeper drawdown.
- **2017-2026:** this is the half that played no part in choosing gold. It won: Sharpe 1.27, against 1.19 and 1.15,
  and +25.4% a year against +17.8%.
- **2010-2026 overall:** it earns about 4.7 points a year more than equal weight at a similar Sharpe (1.18 against
  1.16). Its worst drawdown is slightly deeper (−26% against −23%).

## 4. Robustness: the length of gold's average

All 68, with the stop. Each result cell gives return / Sharpe / worst drawdown ; Sharpe 2008-16 ; 2017-26.

| Average | Months risk-on | Switches | GOLD SWITCH | Its MIX (Sharpe 2008-16 ; 2017-26) | Beats its MIX and EQUAL FIX10 in both halves |
|---|---|---|---|---|---|
| 50 days | 124 | 87 | +19.5% / 1.01 / −35% ; 0.93 ; 1.09 | 0.92 ; 1.18 | no |
| **100 days** | 139 | 51 | +23.4% / 1.13 / −29% ; 0.99 ; 1.27 | 0.92 ; 1.19 | yes |
| 150 days | 150 | 37 | +23.9% / 1.14 / −35% ; 0.98 ; 1.30 | 0.91 ; 1.19 | yes |
| 200 days | 148 | 33 | +23.1% / 1.11 / −37% ; 0.99 ; 1.24 | 0.91 ; 1.19 | yes |

- **Longer averages hold up:** 150 and 200 days work too, with fewer switches.
- **50 days fails:** it is too jumpy, with 87 switches.
- **100 days has the shallowest drawdown** of the four, which is partly luck.

## 5. Calendar years, all 68

| Year | Months risk-on | GOLD SWITCH | MIX FIX10 | EQUAL FIX10 | SPY | Switch minus EQUAL FIX10 |
|---|---|---|---|---|---|---|
| 2008 | 5 of 12 | −17.0% | −28.3% | −27.3% | −34.6% | +10.3pp |
| 2009 | 12 of 12 | +113.3% | +74.7% | +61.9% | +26.4% | +51.4pp |
| 2010 | 11 of 12 | +25.0% | +24.0% | +20.0% | +15.1% | +5.0pp |
| 2011 | 10 of 12 | −11.0% | +1.5% | +8.9% | +1.9% | −19.9pp |
| 2012 | 6 of 12 | +22.1% | +16.8% | +17.9% | +16.0% | +4.2pp |
| 2013 | 1 of 12 | +28.8% | +42.7% | +38.9% | +32.3% | −10.2pp |
| 2014 | 6 of 12 | +20.8% | +17.7% | +18.7% | +13.5% | +2.1pp |
| 2015 | 1 of 12 | +3.3% | −1.1% | −1.1% | +1.3% | +4.4pp |
| 2016 | 9 of 12 | +44.6% | +32.5% | +21.9% | +12.0% | +22.8pp |
| 2017 | 6 of 12 | +22.4% | +23.1% | +28.3% | +21.7% | −5.9pp |
| 2018 | 5 of 12 | +3.6% | −0.5% | −2.8% | −4.6% | +6.4pp |
| 2019 | 9 of 12 | +36.5% | +32.9% | +31.3% | +31.2% | +5.2pp |
| 2020 | 11 of 12 | +36.0% | +28.6% | +23.4% | +18.4% | +12.6pp |
| 2021 | 4 of 12 | +36.4% | +39.1% | +31.6% | +28.7% | +4.9pp |
| 2022 | 6 of 12 | −13.7% | −7.5% | −6.9% | −18.2% | −6.8pp |
| 2023 | 8 of 12 | +45.2% | +23.9% | +18.1% | +26.2% | +27.0pp |
| 2024 | 12 of 12 | +23.8% | +21.6% | +19.9% | +24.9% | +4.0pp |
| 2025 | 12 of 12 | +27.2% | +17.6% | +16.3% | +17.7% | +10.9pp |
| 2026 to Dec 4 | 5 of 10 | +48.8% | +31.0% | +23.7% | +7.6% | +25.1pp |

**It was ahead of EQUAL FIX10 in 15 of 19 years.** The misses were large:
- 2011: −19.9pp, risk-on into the euro crisis;
- 2013: −10.2pp, risk-off in a strong year;
- 2017 and 2022: −5.9pp and −6.8pp.

**The worst months, and the third held mid-month:**

| Month | GOLD SWITCH | EQUAL FIX10 | SPY | Third held |
|---|---|---|---|---|
| 2020-03 | −13.4% | −9.7% | −12.5% | high |
| 2022-04 | −12.8% | −7.3% | −8.8% | high |
| 2008-10 | −11.6% | −14.0% | −16.5% | low |
| 2011-09 | −10.8% | −5.8% | −6.9% | high |
| 2018-12 | −10.7% | −9.8% | −8.8% | high |
| 2010-05 | −9.3% | −8.1% | −7.9% | high |

When it is caught risk-on in a sell-off, it falls harder than equal weight. The stop limits the damage.

## 6. Now (data to 2026-12-04; next purchase 2026-12-07)

- **Gold is 9.2% below its 100-day average:** $3,783.3 against $4,165.8. The signal is **RISK-OFF: hold the
  low-volatility third.**
- **The dollar index is above its average,** so the gold-and-dollar variant agrees.
- **Hold these 23 names,** 4.35% each, with a 10% stop: AAPL, AWK, AXP, BMY, CB, ETR, JPM, KMI, MAR, MNST, NEE, PEP,
  PFE, PG, SBUX, SCHW, SO, UNP, V, WFC, WM, WMB, WMT.
- **Not held, the high-volatility third:** ACN, ADBE, AMD, AVGO, CAT, CHTR, CRM, CTVA, DOW, EIX, F, IBM, INTC, LYB,
  META, MRNA, MU, NEM, NKE, NVDA, PYPL, RCL, UNH.
- **The last 12 formations:** risk-on from 2025-11 to 2026-04, risk-off from 2026-05 to 2026-08, risk-on in 2026-09
  and risk-off in 2026-10.

## Conclusion (hindsight; a hypothesis, never an input)

1. **Over 19 years it beat equal weight with a stop:** +23.4% a year against +16.6%, a Sharpe of 1.13 against 1.02,
   and a worst drawdown of −29% against −40%. It was ahead in 15 of 19 years.
2. **It failed its own pre-declared test by one cell,** and its edge per unit of risk is uneven:
   - large in 2008-2009;
   - negative in 2010-2016;
   - clear in 2017-2026, the half not used to choose gold.
   Most of its extra return comes from carrying more risk.
3. **The practical version is a tilt, not an all-in switch.** CORE + SWITCH, half equal weight and half the switch,
   kept most of the gain: +20.1% a year, a Sharpe of 1.11 and a worst drawdown of −35%. It halves the turnover and
   the single-third concentration.
4. **The current signal is risk-off.** Gold fell below its trend in October and is now 9% under it.

## Limits

- **Survivorship.** All 68 stocks were chosen in 2026. The high-volatility third's survivors (NVDA, AMD, AVGO and
  others) inflate both the risk-on months and the 2009 rebound.
- **The timing is about 50 calls,** and regimes persist, so the evidence is weaker than the number of months suggests.
- **Data and costs.** GC=F is a rolling futures series. Costs are a flat 0.10% with no taxes. Turnover of about 3x a
  year would cost more in a taxable account.
- **Execution is simplified.** The monthly calendar follows the model formations, and a stopped position's cash earns
  0%.
