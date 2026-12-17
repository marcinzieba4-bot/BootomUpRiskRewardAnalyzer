# Berkshire Hathaway Class B (BRK.B) retrospective findings

**Hindsight only.** The models were frozen before these outcomes were computed. These weekly starting dates overlap. A long run of similar calls can reflect a single market episode. Each result describes one entry date and does not represent a portfolio return.

Of the 989 start dates, 885 have a full two-year result through 2024-12-13. The 104 later entries remain unscored at two years. The last market observation is December 16, 2026.

**The CHEAP signal depended on the entry period.** All 53 CHEAP starts in 2018–2021 beat SPY over two years, with median excess of +22.7 percentage points. Only 45 of 141 completed CHEAP starts in the last batch beat SPY, even though 86 cleared the absolute return hurdle. The median average-price return remained positive in both groups (+42.9% and +34.4%). Splitting the house test into its two parts shows why a successful call can still lag the index.

Berkshire's GAAP EPS includes volatile investment marks. The valuation therefore responds to changes in the quoted value of its holdings as well as operating results. The [methodology](../../../retro/README.md#brkb-berkshire-hathaway-class-b) gives two examples of how an operating-earnings basis changes the floor. No CHEAP observation occurred in 2014–2017, which limits comparisons across periods.

## Results by starting date

The two-year return includes cash dividends without reinvestment. Excess is the difference from SPY in percentage points. The average-price return compares the starting close with the mean closing price in months 12–24, excluding dividends. Drawdown is the largest peak-to-trough loss in closing prices over two years. All four measures below are medians across completed observations.

| Start dates | All | Scored | Two-year return | Excess vs SPY | Average-price return | Drawdown | Calls met |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2008–2009 | 105 | 105 | +9.3% | -9.4 pp | +15.4% | -31.3% | 52/105 (50%) |
| 2010–2013 | 209 | 209 | +32.2% | -0.1 pp | +25.6% | -10.8% | 111/209 (53%) |
| 2014–2017 | 208 | 208 | +20.2% | +0.4 pp | +19.5% | -16.1% | 105/208 (50%) |
| 2018–2021 | 209 | 209 | +26.4% | -5.7 pp | +13.6% | -26.6% | 140/209 (67%) |
| 2022–2026 | 258 | 154 | +36.5% | -3.5 pp | +32.2% | -14.9% | 95/154 (62%) |
| All | 989 | 885 | +24.2% | -1.5 pp | +20.6% | -16.3% | 503/885 (57%) |

## Results by price state

A CHEAP call meets the house test when the stock clears the 15% annual hurdle or beats SPY. A RICH call must miss the hurdle and lag SPY. A FAIR call must finish within 15 percentage points of SPY. These tests differ in difficulty.

| Price state | All | Scored | Two-year return | Excess vs SPY | Average-price return | Drawdown | Calls met |
|---|---:|---:|---:|---:|---:|---:|---:|
| CHEAP | 275 | 270 | +35.7% | -0.6 pp | +32.7% | -14.9% | 183/270 (68%) |
| FAIR | 123 | 75 | +24.5% | +4.4 pp | +19.0% | -16.1% | 44/75 (59%) |
| RICH | 591 | 540 | +19.7% | -3.2 pp | +17.1% | -16.8% | 276/540 (51%) |

## Two-year results to inspect

- Largest excess return on [2020-05-15](2020-05-15/analysis.json) at $169.25. The CHEAP call met its test. The stock returned +83.4% versus SPY’s +44.3%, a difference of +39.1 pp. The average-price return was +76.9% and the maximum drawdown was -14.3%. [Outcome](2020-05-15/outcome.json)
- Largest lag on [2018-12-28](2018-12-28/analysis.json) at $202.08. The RICH call met its test. The stock returned +13.0% versus SPY’s +54.8%, a difference of -41.8 pp. The average-price return was +1.4% and the maximum drawdown was -29.6%. [Outcome](2018-12-28/outcome.json)

## Available horizons

| Horizon | Complete | Most recent start | Median return | Median excess vs SPY | Beat SPY | Cleared hurdle |
|---|---:|---|---:|---:|---:|---:|
| 6 months | 963 | 2026-06-12 | +7.0% | -0.4 pp | 455/963 (47%) | 475/963 (49%) |
| 1 year | 937 | 2025-12-12 | +12.8% | -0.8 pp | 432/937 (46%) | 429/937 (46%) |
| 2 years | 885 | 2024-12-13 | +24.2% | -1.5 pp | 392/885 (44%) | 348/885 (39%) |
| 3 years | 833 | 2023-12-15 | +43.4% | -2.5 pp | 345/833 (41%) | 279/833 (33%) |

Results use the rounded returns and hurdle in each [weekly observation](SERIES.md). Only fully elapsed horizons enter these tables. Outcome files can contain partial paths for newer starts. Keep all outcomes and findings separate from the model inputs.
