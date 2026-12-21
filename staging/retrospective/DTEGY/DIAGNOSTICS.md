# DTEGY | Two-year tests of the weekly calls

**Hindsight only.** [Findings](FINDINGS.md) · [Sensitivity definitions](../../../retro/generators/dtegy/sensitivity.py) · [Audit](../../../retro/extended_checks.md) · [Calculation](../../../retro/tools/extended_scorecard.py)

Of 781 starts, **677** from 2008-01-04 through 2024-12-13 have two-year outcomes. The remaining 104 have no verdict. Every alternative faces the same realized prices, cash payments and SPY returns. The original forecasts and labels remain fixed.

## Which inputs ranked subsequent returns?

Each number is a Spearman rank correlation with the stock’s two-year total return. A positive sign means larger readings tended to precede higher returns. Lower entry prices and lower downside relative to upside (Ratio B) would ordinarily favor a negative sign. Proxy is the operating score. Conservative is the forecast two-year return including estimated cash. Ties share ranks, including infinite ratios. A dash means no variation.

| Starts | N | Entry price | Proxy | Ratio B | Conservative |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 677 | +0.030 | +0.044 | -0.257 | +0.259 |
| First week of each run | 35 | -0.011 | -0.204 | -0.212 | +0.436 |
| 2008–09 | 60 | -0.910 | -0.427 | -0.459 | +0.513 |
| 2010–13 | 105 | -0.912 | +0.186 | -0.649 | +0.832 |
| 2014–17 | 149 | -0.594 | -0.331 | -0.347 | +0.363 |
| 2018–21 | 209 | -0.184 | +0.401 | -0.099 | +0.152 |
| 2022–26 | 154 | -0.379 | -0.059 | -0.396 | +0.465 |

A run starts when the archived CHEAP, FAIR or RICH label changes, including the first observation. Each run contributes its first week even if a different rule would move the start. This limits repetition. Nearby runs can still share much of their return path. Price levels and business mix drift over time, so inspect the periods alongside the pooled figures.

## How many verdicts changed?

CHEAP passes by clearing the compounded 15% annual hurdle or beating SPY. RICH must miss the hurdle and lag SPY. FAIR must finish within 15 percentage points of SPY. The archive uses one-decimal returns and a two-year hurdle of 32.2%. The tests overlap, so a new state can have the same verdict. A pass measures whether the state met its return test. It does not establish that the price estimate was accurate.

### Would a constant call have done as well?

Each comparison column shows the number of passes if every entry had received that single state. These controls reveal periods when market direction alone could explain a high pass count. The three tests have different thresholds and the counts can overlap.

| Starts | N | Original | Always CHEAP | Always FAIR | Always RICH |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 677 | 359 | 303 | 277 | 373 |
| First week of each run | 35 | 9 | 11 | 7 | 24 |
| 2008–09 | 60 | 47 | 12 | 41 | 47 |
| 2010–13 | 105 | 35 | 70 | 45 | 35 |
| 2014–17 | 149 | 114 | 1 | 30 | 148 |
| 2018–21 | 209 | 89 | 95 | 90 | 114 |
| 2022–26 | 154 | 74 | 125 | 71 | 29 |

### Reading the alternative tests

Original and Test count passes. Moved counts changed states. Gained and Lost count switches between failure and success. Net equals Gained minus Lost. Rows include dates when the input was unavailable or unchanged. Each row compares a separate alternative with the original. Some combine related changes. Never add rows together.

### All completed weeks

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 677 | 359 | 452 | 146 | 103 | 10 | +93 |
| XBULL cutoffs | 677 | 359 | 362 | 58 | 22 | 19 | +3 |
| Five operating scores at BEAR | 677 | 359 | 475 | 215 | 154 | 38 | +116 |
| Flat shares | 677 | 359 | 358 | 4 | 0 | 1 | -1 |
| Zero forecast dividend | 677 | 359 | 359 | 0 | 0 | 0 | 0 |
| Five-year P/E | 677 | 359 | 380 | 78 | 32 | 11 | +21 |
| Current exchange rate throughout P/E history | 677 | 359 | 354 | 75 | 13 | 18 | -5 |
| Issuer-adjusted EPS throughout | 677 | 359 | 453 | 210 | 128 | 34 | +94 |
| Issuer-adjusted EPS plus point guidance | 677 | 359 | 453 | 210 | 128 | 34 | +94 |
| Cumulative revenue growth instead of latest quarter | 677 | 359 | 372 | 44 | 15 | 2 | +13 |

### First weeks of original runs

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 35 | 9 | 24 | 23 | 17 | 2 | +15 |
| XBULL cutoffs | 35 | 9 | 13 | 13 | 6 | 2 | +4 |
| Five operating scores at BEAR | 35 | 9 | 25 | 24 | 18 | 2 | +16 |
| Flat shares | 35 | 9 | 8 | 2 | 0 | 1 | -1 |
| Zero forecast dividend | 35 | 9 | 9 | 0 | 0 | 0 | 0 |
| Five-year P/E | 35 | 9 | 12 | 14 | 5 | 2 | +3 |
| Current exchange rate throughout P/E history | 35 | 9 | 6 | 15 | 1 | 4 | -3 |
| Issuer-adjusted EPS throughout | 35 | 9 | 20 | 21 | 12 | 1 | +11 |
| Issuer-adjusted EPS plus point guidance | 35 | 9 | 20 | 21 | 12 | 1 | +11 |
| Cumulative revenue growth instead of latest quarter | 35 | 9 | 11 | 10 | 2 | 0 | +2 |

## Did the result persist across entry periods?

Each row groups by the date of the decision. Periods with no completed calls are omitted. These retrospective comparisons use overlapping entries and many alternatives. They cannot establish a superior rule for future observations.

### BEAR cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 60 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 105 | 35 | 35 | 0 | 0 | 0 | 0 |
| 2014–17 | 149 | 114 | 148 | 40 | 34 | 0 | +34 |
| 2018–21 | 209 | 89 | 141 | 94 | 62 | 10 | +52 |
| 2022–26 | 154 | 74 | 81 | 12 | 7 | 0 | +7 |

### XBULL cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 60 | 47 | 47 | 1 | 0 | 0 | 0 |
| 2010–13 | 105 | 35 | 35 | 0 | 0 | 0 | 0 |
| 2014–17 | 149 | 114 | 98 | 18 | 0 | 16 | -16 |
| 2018–21 | 209 | 89 | 97 | 22 | 11 | 3 | +8 |
| 2022–26 | 154 | 74 | 85 | 17 | 11 | 0 | +11 |

### Five operating scores at BEAR

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 60 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 105 | 35 | 35 | 0 | 0 | 0 | 0 |
| 2014–17 | 149 | 114 | 148 | 40 | 34 | 0 | +34 |
| 2018–21 | 209 | 89 | 158 | 131 | 95 | 26 | +69 |
| 2022–26 | 154 | 74 | 87 | 44 | 25 | 12 | +13 |

### Flat shares

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 60 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 105 | 35 | 35 | 0 | 0 | 0 | 0 |
| 2014–17 | 149 | 114 | 113 | 4 | 0 | 1 | -1 |
| 2018–21 | 209 | 89 | 89 | 0 | 0 | 0 | 0 |
| 2022–26 | 154 | 74 | 74 | 0 | 0 | 0 | 0 |

### Zero forecast dividend

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 60 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 105 | 35 | 35 | 0 | 0 | 0 | 0 |
| 2014–17 | 149 | 114 | 114 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 89 | 89 | 0 | 0 | 0 | 0 |
| 2022–26 | 154 | 74 | 74 | 0 | 0 | 0 | 0 |

### Five-year P/E

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 60 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 105 | 35 | 35 | 0 | 0 | 0 | 0 |
| 2014–17 | 149 | 114 | 125 | 23 | 13 | 2 | +11 |
| 2018–21 | 209 | 89 | 91 | 26 | 5 | 3 | +2 |
| 2022–26 | 154 | 74 | 82 | 29 | 14 | 6 | +8 |

### Current exchange rate throughout P/E history

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 60 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 105 | 35 | 35 | 0 | 0 | 0 | 0 |
| 2014–17 | 149 | 114 | 100 | 41 | 0 | 14 | -14 |
| 2018–21 | 209 | 89 | 86 | 13 | 1 | 4 | -3 |
| 2022–26 | 154 | 74 | 86 | 21 | 12 | 0 | +12 |

### Issuer-adjusted EPS throughout

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 60 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 105 | 35 | 37 | 4 | 3 | 1 | +2 |
| 2014–17 | 149 | 114 | 146 | 40 | 32 | 0 | +32 |
| 2018–21 | 209 | 89 | 124 | 87 | 52 | 17 | +35 |
| 2022–26 | 154 | 74 | 99 | 79 | 41 | 16 | +25 |

### Issuer-adjusted EPS plus point guidance

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 60 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 105 | 35 | 37 | 4 | 3 | 1 | +2 |
| 2014–17 | 149 | 114 | 146 | 40 | 32 | 0 | +32 |
| 2018–21 | 209 | 89 | 124 | 87 | 52 | 17 | +35 |
| 2022–26 | 154 | 74 | 99 | 79 | 41 | 16 | +25 |

### Cumulative revenue growth instead of latest quarter

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 60 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 105 | 35 | 35 | 0 | 0 | 0 | 0 |
| 2014–17 | 149 | 114 | 115 | 17 | 3 | 2 | +1 |
| 2018–21 | 209 | 89 | 99 | 21 | 10 | 0 | +10 |
| 2022–26 | 154 | 74 | 76 | 6 | 2 | 0 | +2 |
