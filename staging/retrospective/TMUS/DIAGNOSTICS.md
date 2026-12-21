# TMUS | Two-year tests of the weekly calls

**Hindsight only.** [Findings](FINDINGS.md) · [Sensitivity definitions](../../../retro/generators/tmus/sensitivity.py) · [Audit](../../../retro/extended_checks.md) · [Calculation](../../../retro/tools/extended_scorecard.py)

Of 565 starts, **461** from 2016-02-18 through 2024-12-13 have two-year outcomes. The remaining 104 have no verdict. Every alternative faces the same realized prices, cash payments and SPY returns. The original forecasts and labels remain fixed.

## Which inputs ranked subsequent returns?

Each number is a Spearman rank correlation with the stock’s two-year total return. A positive sign means larger readings tended to precede higher returns. Lower entry prices and lower downside relative to upside (Ratio B) would ordinarily favor a negative sign. Proxy is the operating score. Conservative is the forecast two-year return including estimated cash. Ties share ranks, including infinite ratios. A dash means no variation.

| Starts | N | Entry price | Proxy | Ratio B | Conservative |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 461 | -0.259 | +0.080 | -0.174 | -0.184 |
| First week of each run | 17 | -0.773 | +0.728 | -0.728 | +0.287 |
| 2014–17 | 98 | -0.831 | -0.013 | +0.192 | -0.181 |
| 2018–21 | 209 | -0.800 | +0.298 | -0.807 | -0.130 |
| 2022–26 | 154 | -0.570 | +0.132 | +0.564 | -0.608 |

A run starts when the archived CHEAP, FAIR or RICH label changes, including the first observation. Each run contributes its first week even if a different rule would move the start. This limits repetition. Nearby runs can still share much of their return path. Price levels and business mix drift over time, so inspect the periods alongside the pooled figures.

## How many verdicts changed?

CHEAP passes by clearing the compounded 15% annual hurdle or beating SPY. RICH must miss the hurdle and lag SPY. FAIR must finish within 15 percentage points of SPY. The archive uses one-decimal returns and a two-year hurdle of 32.2%. The tests overlap, so a new state can have the same verdict. A pass measures whether the state met its return test. It does not establish that the price estimate was accurate.

### Would a constant call have done as well?

Each comparison column shows the number of passes if every entry had received that single state. These controls reveal periods when market direction alone could explain a high pass count. The three tests have different thresholds and the counts can overlap.

| Starts | N | Original | Always CHEAP | Always FAIR | Always RICH |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 461 | 224 | 328 | 256 | 131 |
| First week of each run | 17 | 7 | 8 | 5 | 9 |
| 2014–17 | 98 | 33 | 53 | 81 | 45 |
| 2018–21 | 209 | 163 | 173 | 107 | 35 |
| 2022–26 | 154 | 28 | 102 | 68 | 51 |

### Reading the alternative tests

Original and Test count passes. Moved counts changed states. Gained and Lost count switches between failure and success. Net equals Gained minus Lost. Rows include dates when the input was unavailable or unchanged. Each row compares a separate alternative with the original. Some combine related changes. Never add rows together.

### All completed weeks

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 461 | 224 | 234 | 134 | 49 | 39 | +10 |
| XBULL cutoffs | 461 | 224 | 221 | 25 | 6 | 9 | -3 |
| Flat shares | 461 | 224 | 225 | 13 | 5 | 4 | +1 |
| Zero forecast dividend | 461 | 224 | 225 | 3 | 1 | 0 | +1 |
| Five-year P/E | 461 | 224 | 203 | 45 | 2 | 23 | -21 |
| GAAP FY2017 | 461 | 224 | 233 | 81 | 27 | 18 | +9 |
| Include FY2022 | 461 | 224 | 221 | 7 | 0 | 3 | -3 |
| Service growth for BASE | 461 | 224 | 205 | 43 | 6 | 25 | -19 |
| Account churn proxy | 461 | 224 | 224 | 0 | 0 | 0 | 0 |
| Trailing four quarterly EPS | 461 | 224 | 245 | 101 | 52 | 31 | +21 |
| Flat sales across Sprint closing | 461 | 224 | 207 | 51 | 8 | 25 | -17 |

### First weeks of original runs

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 17 | 7 | 10 | 11 | 5 | 2 | +3 |
| XBULL cutoffs | 17 | 7 | 6 | 2 | 0 | 1 | -1 |
| Flat shares | 17 | 7 | 8 | 4 | 2 | 1 | +1 |
| Zero forecast dividend | 17 | 7 | 7 | 1 | 0 | 0 | 0 |
| Five-year P/E | 17 | 7 | 5 | 4 | 0 | 2 | -2 |
| GAAP FY2017 | 17 | 7 | 12 | 7 | 5 | 0 | +5 |
| Include FY2022 | 17 | 7 | 6 | 2 | 0 | 1 | -1 |
| Service growth for BASE | 17 | 7 | 6 | 5 | 2 | 3 | -1 |
| Account churn proxy | 17 | 7 | 7 | 0 | 0 | 0 | 0 |
| Trailing four quarterly EPS | 17 | 7 | 8 | 7 | 3 | 2 | +1 |
| Flat sales across Sprint closing | 17 | 7 | 7 | 2 | 1 | 1 | 0 |

## Did the result persist across entry periods?

Each row groups by the date of the decision. Periods with no completed calls are omitted. These retrospective comparisons use overlapping entries and many alternatives. They cannot establish a superior rule for future observations.

### BEAR cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014–17 | 98 | 33 | 35 | 3 | 2 | 0 | +2 |
| 2018–21 | 209 | 163 | 148 | 93 | 17 | 32 | -15 |
| 2022–26 | 154 | 28 | 51 | 38 | 30 | 7 | +23 |

### XBULL cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014–17 | 98 | 33 | 39 | 10 | 6 | 0 | +6 |
| 2018–21 | 209 | 163 | 163 | 2 | 0 | 0 | 0 |
| 2022–26 | 154 | 28 | 19 | 13 | 0 | 9 | -9 |

### Flat shares

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014–17 | 98 | 33 | 33 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 163 | 168 | 5 | 5 | 0 | +5 |
| 2022–26 | 154 | 28 | 24 | 8 | 0 | 4 | -4 |

### Zero forecast dividend

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014–17 | 98 | 33 | 33 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 163 | 163 | 0 | 0 | 0 | 0 |
| 2022–26 | 154 | 28 | 29 | 3 | 1 | 0 | +1 |

### Five-year P/E

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014–17 | 98 | 33 | 33 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 163 | 151 | 28 | 2 | 14 | -12 |
| 2022–26 | 154 | 28 | 19 | 17 | 0 | 9 | -9 |

### GAAP FY2017

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014–17 | 98 | 33 | 33 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 163 | 163 | 61 | 18 | 18 | 0 |
| 2022–26 | 154 | 28 | 37 | 20 | 9 | 0 | +9 |

### Include FY2022

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014–17 | 98 | 33 | 33 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 163 | 163 | 0 | 0 | 0 | 0 |
| 2022–26 | 154 | 28 | 25 | 7 | 0 | 3 | -3 |

### Service growth for BASE

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014–17 | 98 | 33 | 34 | 2 | 1 | 0 | +1 |
| 2018–21 | 209 | 163 | 143 | 41 | 5 | 25 | -20 |
| 2022–26 | 154 | 28 | 28 | 0 | 0 | 0 | 0 |

### Account churn proxy

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014–17 | 98 | 33 | 33 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 163 | 163 | 0 | 0 | 0 | 0 |
| 2022–26 | 154 | 28 | 28 | 0 | 0 | 0 | 0 |

### Trailing four quarterly EPS

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014–17 | 98 | 33 | 34 | 29 | 15 | 14 | +1 |
| 2018–21 | 209 | 163 | 178 | 29 | 17 | 2 | +15 |
| 2022–26 | 154 | 28 | 33 | 43 | 20 | 15 | +5 |

### Flat sales across Sprint closing

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014–17 | 98 | 33 | 33 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 163 | 146 | 51 | 8 | 25 | -17 |
| 2022–26 | 154 | 28 | 28 | 0 | 0 | 0 | 0 |
