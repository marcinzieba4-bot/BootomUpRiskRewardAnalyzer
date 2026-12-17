# Marsh McLennan (MRSH) retrospective findings

**Hindsight only.** The models were frozen before these outcomes were computed. These weekly starting dates overlap. A long run of similar calls can reflect a single market episode. Each result describes one entry date and does not represent a portfolio return.

Of the 989 start dates, 885 have a full two-year result through 2024-12-13. The 104 later entries remain unscored at two years. The last market observation is December 16, 2026.

**Many RICH starts went on to outperform.** In 2018–2021, 182 of 209 starts were RICH. Of those, 140 beat SPY over two years and 146 cleared the hurdle. Just nine met the RICH test. The next batch looks different. Of 141 RICH starts with full two-year results, 22 beat SPY and 93 met the RICH test. The median excess return changed from +16.4 to −27.3 percentage points.

The 97% CHEAP success rate also reflects the timing of the calls. The 2010–2013 period accounts for 155 of the 241 completed CHEAP starts, and every one of those 155 beat SPY. None of the CHEAP starts from 2022 onward has a complete two-year outcome yet. The [filing notes](../../../retro/generators/mrsh/README.md) explain changes in business scope and the short initial EPS history.

## Results by starting date

The two-year return includes cash dividends without reinvestment. Excess is the difference from SPY in percentage points. The average-price return compares the starting close with the mean closing price in months 12–24, excluding dividends. Drawdown is the largest peak-to-trough loss in closing prices over two years. All four measures below are medians across completed observations.

| Start dates | All | Scored | Two-year return | Excess vs SPY | Average-price return | Drawdown | Calls met |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2008–2009 | 105 | 105 | +19.4% | +3.3 pp | +2.3% | -28.9% | 84/105 (80%) |
| 2010–2013 | 209 | 209 | +51.1% | +15.6 pp | +32.6% | -13.3% | 176/209 (84%) |
| 2014–2017 | 208 | 208 | +32.5% | +10.1 pp | +18.6% | -14.3% | 62/208 (30%) |
| 2018–2021 | 209 | 209 | +40.2% | +16.5 pp | +25.7% | -22.3% | 22/209 (11%) |
| 2022–2026 | 258 | 154 | +19.5% | -25.8 pp | +16.4% | -19.2% | 98/154 (64%) |
| All | 989 | 885 | +35.8% | +10.1 pp | +22.6% | -18.5% | 442/885 (50%) |

## Results by price state

A CHEAP call meets the house test when the stock clears the 15% annual hurdle or beats SPY. A RICH call must miss the hurdle and lag SPY. A FAIR call must finish within 15 percentage points of SPY. These tests differ in difficulty.

| Price state | All | Scored | Two-year return | Excess vs SPY | Average-price return | Drawdown | Calls met |
|---|---:|---:|---:|---:|---:|---:|---:|
| CHEAP | 291 | 241 | +51.9% | +14.2 pp | +32.0% | -18.5% | 234/241 (97%) |
| FAIR | 214 | 189 | +34.0% | +16.3 pp | +22.4% | -14.3% | 73/189 (39%) |
| RICH | 484 | 455 | +31.0% | +2.4 pp | +19.3% | -19.2% | 135/455 (30%) |

## Two-year results to inspect

- Largest excess return on [2021-01-22](2021-01-22/analysis.json) at $111.52. The RICH call missed its test. The stock returned +59.0% versus SPY’s +6.5%, a difference of +52.5 pp. The average-price return was +44.2% and the maximum drawdown was -19.2%. [Outcome](2021-01-22/outcome.json)
- Largest lag on [2023-11-03](2023-11-03/analysis.json) at $193.93. The RICH call met its test. The stock returned -5.3% versus SPY’s +60.5%, a difference of -65.8 pp. The average-price return was +11.9% and the maximum drawdown was -27.5%. [Outcome](2023-11-03/outcome.json)

## Available horizons

| Horizon | Complete | Most recent start | Median return | Median excess vs SPY | Beat SPY | Cleared hurdle |
|---|---:|---|---:|---:|---:|---:|
| 6 months | 963 | 2026-06-12 | +8.0% | +1.6 pp | 583/963 (61%) | 509/963 (53%) |
| 1 year | 937 | 2025-12-12 | +16.4% | +4.7 pp | 609/937 (65%) | 528/937 (56%) |
| 2 years | 885 | 2024-12-13 | +35.8% | +10.1 pp | 651/885 (74%) | 539/885 (61%) |
| 3 years | 833 | 2023-12-15 | +60.9% | +20.2 pp | 699/833 (84%) | 572/833 (69%) |

Results use the rounded returns and hurdle in each [weekly observation](SERIES.md). Only fully elapsed horizons enter these tables. Outcome files can contain partial paths for newer starts. Keep all outcomes and findings separate from the model inputs.
