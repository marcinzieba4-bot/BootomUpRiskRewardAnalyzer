# Morgan Stanley (MS) retrospective findings

**Hindsight only.** The models were frozen before these outcomes were computed. These weekly starting dates overlap. A long run of similar calls can reflect a single market episode. Each result describes one entry date and does not represent a portfolio return.

Of the 989 start dates, 885 have a full two-year result through 2024-12-13. The 104 later entries remain unscored at two years. The last market observation is December 16, 2026.

**The earnings denominator mattered.** The 46 starts from March 1, 2013 through January 10, 2014 all used FY2012 diluted EPS of $0.02 as the valuation anchor. The model called every one RICH. Over two years, 32 beat SPY, leaving just 14 calls that met the RICH test. The median excess return was +16.1 percentage points. The median return to the average price in months 12–24 was +35.8%.

The first 11 starts of 2008 also all read RICH, when the latest quarter had negative net revenue. In that case all 11 calls met their test and median excess was −17.9 percentage points. A negative revenue base and near-zero EPS can each distort the valuation arithmetic. These results describe two concentrated episodes. See the [underlying figures](../../../retro/generators/ms/README.md) before interpreting the aggregate hit rate.

## Results by starting date

The two-year return includes cash dividends without reinvestment. Excess is the difference from SPY in percentage points. The average-price return compares the starting close with the mean closing price in months 12–24, excluding dividends. Drawdown is the largest peak-to-trough loss in closing prices over two years. All four measures below are medians across completed observations.

| Start dates | All | Scored | Two-year return | Excess vs SPY | Average-price return | Drawdown | Calls met |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2008–2009 | 105 | 105 | -28.9% | -25.4 pp | -17.2% | -62.1% | 95/105 (90%) |
| 2010–2013 | 209 | 209 | +44.5% | +9.9 pp | +30.6% | -41.6% | 70/209 (33%) |
| 2014–2017 | 208 | 208 | +14.4% | -8.3 pp | +6.4% | -37.2% | 108/208 (52%) |
| 2018–2021 | 209 | 209 | +50.3% | +29.4 pp | +21.4% | -37.2% | 140/209 (67%) |
| 2022–2026 | 258 | 154 | +57.8% | +17.6 pp | +38.3% | -29.2% | 30/154 (19%) |
| All | 989 | 885 | +29.1% | +0.5 pp | +15.3% | -37.2% | 443/885 (50%) |

## Results by price state

A CHEAP call meets the house test when the stock clears the 15% annual hurdle or beats SPY. A RICH call must miss the hurdle and lag SPY. A FAIR call must finish within 15 percentage points of SPY. These tests differ in difficulty.

| Price state | All | Scored | Two-year return | Excess vs SPY | Average-price return | Drawdown | Calls met |
|---|---:|---:|---:|---:|---:|---:|---:|
| CHEAP | 409 | 408 | +46.1% | +12.2 pp | +19.6% | -37.2% | 255/408 (62%) |
| FAIR | 143 | 137 | -4.1% | -15.8 pp | +5.7% | -37.2% | 22/137 (16%) |
| RICH | 437 | 340 | +19.8% | -3.0 pp | +11.2% | -37.2% | 166/340 (49%) |

## Two-year results to inspect

- Largest excess return on [2008-10-10](2008-10-10/analysis.json) at $9.68. The CHEAP call met its test. The stock returned +170.4% versus SPY’s +36.8%, a difference of +133.6 pp. The average-price return was +193.7% and the maximum drawdown was -58.1%. [Outcome](2008-10-10/outcome.json)
- Largest lag on [2010-07-22](2010-07-22/analysis.json) at $26.79. The FAIR call missed its test. The stock returned -50.8% versus SPY’s +29.4%, a difference of -80.2 pp. The average-price return was -38.4% and the maximum drawdown was -60.1%. [Outcome](2010-07-22/outcome.json)

## Available horizons

| Horizon | Complete | Most recent start | Median return | Median excess vs SPY | Beat SPY | Cleared hurdle |
|---|---:|---|---:|---:|---:|---:|
| 6 months | 963 | 2026-06-12 | +7.6% | +0.3 pp | 485/963 (50%) | 493/963 (51%) |
| 1 year | 937 | 2025-12-12 | +16.6% | +2.0 pp | 495/937 (53%) | 480/937 (51%) |
| 2 years | 885 | 2024-12-13 | +29.1% | +0.5 pp | 445/885 (50%) | 435/885 (49%) |
| 3 years | 833 | 2023-12-15 | +45.2% | +6.6 pp | 459/833 (55%) | 367/833 (44%) |

Results use the rounded returns and hurdle in each [weekly observation](SERIES.md). Only fully elapsed horizons enter these tables. Outcome files can contain partial paths for newer starts. Keep all outcomes and findings separate from the model inputs.
