# T | Two-year tests of the weekly calls

**Hindsight only.** [Findings](FINDINGS.md) · [Sensitivity definitions](../../../retro/generators/t/sensitivity.py) · [Audit](../../../retro/extended_checks.md) · [Calculation](../../../retro/tools/extended_scorecard.py)

Of 989 starts, **885** from 2008-01-04 through 2024-12-13 have two-year outcomes. The remaining 104 have no verdict. Every alternative faces the same realized prices, cash payments and SPY returns. The original forecasts and labels remain fixed.

## Which inputs ranked subsequent returns?

Each number is a Spearman rank correlation with the stock’s two-year total return. A positive sign means larger readings tended to precede higher returns. Lower entry prices and lower downside relative to upside (Ratio B) would ordinarily favor a negative sign. Proxy is the operating score. Conservative is the forecast two-year return including estimated cash. Ties share ranks, including infinite ratios. A dash means no variation.

| Starts | N | Entry price | Proxy | Ratio B | Conservative |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 885 | -0.605 | +0.063 | -0.532 | +0.418 |
| First week of each run | 34 | -0.309 | -0.461 | -0.243 | +0.125 |
| 2008–09 | 105 | -0.971 | -0.779 | -0.307 | +0.315 |
| 2010–13 | 209 | -0.927 | +0.332 | -0.795 | +0.856 |
| 2014–17 | 208 | -0.866 | -0.176 | -0.465 | +0.323 |
| 2018–21 | 209 | -0.094 | +0.224 | -0.076 | +0.179 |
| 2022–26 | 154 | -0.885 | +0.295 | -0.529 | +0.559 |

A run starts when the archived CHEAP, FAIR or RICH label changes, including the first observation. Each run contributes its first week even if a different rule would move the start. This limits repetition. Nearby runs can still share much of their return path. Price levels and business mix drift over time, so inspect the periods alongside the pooled figures.

## How many verdicts changed?

CHEAP passes by clearing the compounded 15% annual hurdle or beating SPY. RICH must miss the hurdle and lag SPY. FAIR must finish within 15 percentage points of SPY. The archive uses one-decimal returns and a two-year hurdle of 32.2%. The tests overlap, so a new state can have the same verdict. A pass measures whether the state met its return test. It does not establish that the price estimate was accurate.

### Would a constant call have done as well?

Each comparison column shows the number of passes if every entry had received that single state. These controls reveal periods when market direction alone could explain a high pass count. The three tests have different thresholds and the counts can overlap.

| Starts | N | Original | Always CHEAP | Always FAIR | Always RICH |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 885 | 599 | 317 | 370 | 568 |
| First week of each run | 34 | 12 | 8 | 16 | 26 |
| 2008–09 | 105 | 56 | 50 | 78 | 55 |
| 2010–13 | 209 | 173 | 85 | 82 | 124 |
| 2014–17 | 208 | 117 | 83 | 83 | 125 |
| 2018–21 | 209 | 150 | 8 | 66 | 201 |
| 2022–26 | 154 | 103 | 91 | 61 | 63 |

### Reading the alternative tests

Original and Test count passes. Moved counts changed states. Gained and Lost count switches between failure and success. Net equals Gained minus Lost. Rows include dates when the input was unavailable or unchanged. Each row compares a separate alternative with the original. Some combine related changes. Never add rows together.

### All completed weeks

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 885 | 599 | 582 | 172 | 71 | 88 | -17 |
| XBULL cutoffs | 885 | 599 | 590 | 137 | 39 | 48 | -9 |
| Flat shares | 885 | 599 | 593 | 35 | 11 | 17 | -6 |
| Zero forecast dividend | 885 | 599 | 599 | 0 | 0 | 0 | 0 |
| Five-year P/E | 885 | 599 | 585 | 65 | 12 | 26 | -14 |
| Positive GAAP EPS | 885 | 599 | 518 | 308 | 101 | 182 | -81 |
| Issuer-adjusted EPS | 885 | 599 | 450 | 180 | 8 | 157 | -149 |
| Yahoo P/E after separation | 885 | 599 | 584 | 39 | 11 | 26 | -15 |
| Quarterly growth only | 885 | 599 | 597 | 2 | 0 | 2 | -2 |
| Skip one-sided revenue floors | 885 | 599 | 599 | 0 | 0 | 0 | 0 |
| Combined growth in FY07 | 885 | 599 | 615 | 16 | 16 | 0 | +16 |
| Lowest scenario for downside | 885 | 599 | 599 | 0 | 0 | 0 | 0 |

### First weeks of original runs

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 34 | 12 | 25 | 24 | 17 | 4 | +13 |
| XBULL cutoffs | 34 | 12 | 10 | 12 | 3 | 5 | -2 |
| Flat shares | 34 | 12 | 11 | 9 | 3 | 4 | -1 |
| Zero forecast dividend | 34 | 12 | 12 | 0 | 0 | 0 | 0 |
| Five-year P/E | 34 | 12 | 10 | 14 | 3 | 5 | -2 |
| Positive GAAP EPS | 34 | 12 | 16 | 12 | 5 | 1 | +4 |
| Issuer-adjusted EPS | 34 | 12 | 13 | 9 | 2 | 1 | +1 |
| Yahoo P/E after separation | 34 | 12 | 14 | 3 | 2 | 0 | +2 |
| Quarterly growth only | 34 | 12 | 11 | 1 | 0 | 1 | -1 |
| Skip one-sided revenue floors | 34 | 12 | 12 | 0 | 0 | 0 | 0 |
| Combined growth in FY07 | 34 | 12 | 13 | 1 | 1 | 0 | +1 |
| Lowest scenario for downside | 34 | 12 | 12 | 0 | 0 | 0 | 0 |

## When BASE was below BEAR

On 14 of 989 dates the lowest dollar forecast was below the named BEAR case. The alternative uses the lowest price solely for downside in Ratio B, keeping BULL, the floor, conservative return and valuation gap fixed. On 2 dates this changes a tier or state.

| Date | Ratio B | Test ratio | Tier | Test tier | State | Test state |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [2011-10-28](2011-10-28/report.txt) | 0.74 | 0.83 | BUY | ACCUMULATE | RICH | RICH |
| [2012-01-06](2012-01-06/report.txt) | 0.72 | 0.81 | BUY | ACCUMULATE | RICH | RICH |

## Did the result persist across entry periods?

Each row groups by the date of the decision. Periods with no completed calls are omitted. These retrospective comparisons use overlapping entries and many alternatives. They cannot establish a superior rule for future observations.

### BEAR cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 44 | 53 | 19 | 31 | -12 |
| 2010–13 | 209 | 173 | 124 | 53 | 0 | 49 | -49 |
| 2014–17 | 208 | 117 | 125 | 9 | 8 | 0 | +8 |
| 2018–21 | 209 | 150 | 170 | 26 | 22 | 2 | +20 |
| 2022–26 | 154 | 103 | 119 | 31 | 22 | 6 | +16 |

### XBULL cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 58 | 2 | 2 | 0 | +2 |
| 2010–13 | 209 | 173 | 191 | 58 | 32 | 14 | +18 |
| 2014–17 | 208 | 117 | 93 | 58 | 4 | 28 | -24 |
| 2018–21 | 209 | 150 | 149 | 15 | 1 | 2 | -1 |
| 2022–26 | 154 | 103 | 99 | 4 | 0 | 4 | -4 |

### Flat shares

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 63 | 12 | 7 | 0 | +7 |
| 2010–13 | 209 | 173 | 175 | 2 | 2 | 0 | +2 |
| 2014–17 | 208 | 117 | 101 | 16 | 0 | 16 | -16 |
| 2018–21 | 209 | 150 | 151 | 5 | 2 | 1 | +1 |
| 2022–26 | 154 | 103 | 103 | 0 | 0 | 0 | 0 |

### Zero forecast dividend

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 56 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 173 | 173 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 117 | 117 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 150 | 150 | 0 | 0 | 0 | 0 |
| 2022–26 | 154 | 103 | 103 | 0 | 0 | 0 | 0 |

### Five-year P/E

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 54 | 11 | 1 | 3 | -2 |
| 2010–13 | 209 | 173 | 171 | 8 | 0 | 2 | -2 |
| 2014–17 | 208 | 117 | 113 | 5 | 0 | 4 | -4 |
| 2018–21 | 209 | 150 | 150 | 12 | 0 | 0 | 0 |
| 2022–26 | 154 | 103 | 97 | 29 | 11 | 17 | -6 |

### Positive GAAP EPS

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 56 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 173 | 181 | 52 | 30 | 22 | +8 |
| 2014–17 | 208 | 117 | 125 | 125 | 63 | 55 | +8 |
| 2018–21 | 209 | 150 | 53 | 123 | 6 | 103 | -97 |
| 2022–26 | 154 | 103 | 103 | 8 | 2 | 2 | 0 |

### Issuer-adjusted EPS

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 56 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 173 | 173 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 117 | 94 | 23 | 0 | 23 | -23 |
| 2018–21 | 209 | 150 | 23 | 148 | 4 | 131 | -127 |
| 2022–26 | 154 | 103 | 104 | 9 | 4 | 3 | +1 |

### Yahoo P/E after separation

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 56 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 173 | 173 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 117 | 117 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 150 | 150 | 0 | 0 | 0 | 0 |
| 2022–26 | 154 | 103 | 88 | 39 | 11 | 26 | -15 |

### Quarterly growth only

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 56 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 173 | 173 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 117 | 117 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 150 | 148 | 2 | 0 | 2 | -2 |
| 2022–26 | 154 | 103 | 103 | 0 | 0 | 0 | 0 |

### Skip one-sided revenue floors

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 56 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 173 | 173 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 117 | 117 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 150 | 150 | 0 | 0 | 0 | 0 |
| 2022–26 | 154 | 103 | 103 | 0 | 0 | 0 | 0 |

### Combined growth in FY07

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 72 | 16 | 16 | 0 | +16 |
| 2010–13 | 209 | 173 | 173 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 117 | 117 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 150 | 150 | 0 | 0 | 0 | 0 |
| 2022–26 | 154 | 103 | 103 | 0 | 0 | 0 | 0 |

### Lowest scenario for downside

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 56 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 173 | 173 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 117 | 117 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 150 | 150 | 0 | 0 | 0 | 0 |
| 2022–26 | 154 | 103 | 103 | 0 | 0 | 0 | 0 |
