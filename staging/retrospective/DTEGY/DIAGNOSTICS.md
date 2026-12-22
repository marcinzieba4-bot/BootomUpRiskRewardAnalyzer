# DTEGY | Two-year tests of the weekly calls

**Hindsight only.** [Findings](FINDINGS.md) · [Sensitivity definitions](../../../retro/generators/dtegy/sensitivity.py) · [Audit](../../../retro/extended_checks.md) · [Calculation](../../../retro/tools/extended_scorecard.py)

Of 781 starts, **678** from 2008-01-04 through 2024-12-20 have two-year outcomes. The remaining 103 have no verdict. Every alternative faces the same realized prices, cash payments and SPY returns. The original forecasts and labels remain fixed.

## Which inputs ranked subsequent returns?

Each number is a Spearman rank correlation with the stock’s two-year total return. A positive sign means larger readings tended to precede higher returns. Lower entry prices and lower downside relative to upside (Ratio B) would ordinarily favor a negative sign. Proxy is the operating score. Conservative is the forecast two-year return including estimated cash. Ties share ranks, including infinite ratios. A dash means no variation.

| Starts | N | Entry price | Proxy | Ratio B | Conservative |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 678 | +0.028 | -0.031 | -0.257 | +0.260 |
| First week of each run | 29 | +0.149 | +0.057 | +0.085 | +0.137 |
| 2008–09 | 60 | -0.910 | -0.889 | -0.459 | +0.513 |
| 2010–13 | 105 | -0.912 | +0.140 | -0.649 | +0.832 |
| 2014–17 | 149 | -0.594 | -0.174 | -0.347 | +0.363 |
| 2018–21 | 209 | -0.184 | +0.330 | -0.099 | +0.152 |
| 2022–26 | 155 | -0.391 | -0.099 | -0.393 | +0.465 |

A run starts when the archived CHEAP, FAIR or RICH label changes, including the first observation. Each run contributes its first week even if a different rule would move the start. This limits repetition. Nearby runs can still share much of their return path. Price levels and business mix drift over time, so inspect the periods alongside the pooled figures.

## How many verdicts changed?

CHEAP passes by clearing the compounded 15% annual hurdle or beating SPY. RICH must miss the hurdle and lag SPY. FAIR must finish within 15 percentage points of SPY. The archive uses one-decimal returns and a two-year hurdle of 32.2%. The tests overlap, so a new state can have the same verdict. A pass measures whether the state met its return test. It does not establish that the price estimate was accurate.

### Would a constant call have done as well?

Each comparison column shows the number of passes if every entry had received that single state. These controls reveal periods when market direction alone could explain a high pass count. The three tests have different thresholds and the counts can overlap.

| Starts | N | Original | Always CHEAP | Always FAIR | Always RICH |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 678 | 385 | 303 | 277 | 374 |
| First week of each run | 29 | 7 | 7 | 5 | 22 |
| 2008–09 | 60 | 47 | 12 | 41 | 47 |
| 2010–13 | 105 | 35 | 70 | 45 | 35 |
| 2014–17 | 149 | 142 | 1 | 30 | 148 |
| 2018–21 | 209 | 87 | 95 | 90 | 114 |
| 2022–26 | 155 | 74 | 125 | 71 | 30 |

### Reading the alternative tests

Original and Test count passes. Moved counts changed states. Gained and Lost count switches between failure and success. Net equals Gained minus Lost. Rows include dates when the input was unavailable or unchanged. Each row compares a separate alternative with the original. Some combine related changes. Never add rows together.

### All completed weeks

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 678 | 385 | 476 | 180 | 126 | 35 | +91 |
| XBULL cutoffs | 678 | 385 | 362 | 109 | 25 | 48 | -23 |
| Flat shares | 678 | 385 | 383 | 3 | 0 | 2 | -2 |
| Zero forecast dividend | 678 | 385 | 385 | 0 | 0 | 0 | 0 |
| Five-year P/E | 678 | 385 | 414 | 61 | 29 | 0 | +29 |
| Current exchange rate throughout P/E history | 678 | 385 | 350 | 87 | 12 | 47 | -35 |
| Issuer-adjusted EPS throughout | 678 | 385 | 450 | 171 | 99 | 34 | +65 |
| Issuer-adjusted EPS plus point guidance | 678 | 385 | 450 | 171 | 99 | 34 | +65 |
| Cumulative revenue growth instead of latest quarter | 678 | 385 | 391 | 39 | 18 | 12 | +6 |

### First weeks of original runs

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 29 | 7 | 23 | 20 | 16 | 0 | +16 |
| XBULL cutoffs | 29 | 7 | 8 | 16 | 4 | 3 | +1 |
| Flat shares | 29 | 7 | 7 | 0 | 0 | 0 | 0 |
| Zero forecast dividend | 29 | 7 | 7 | 0 | 0 | 0 | 0 |
| Five-year P/E | 29 | 7 | 12 | 11 | 5 | 0 | +5 |
| Current exchange rate throughout P/E history | 29 | 7 | 4 | 14 | 1 | 4 | -3 |
| Issuer-adjusted EPS throughout | 29 | 7 | 15 | 17 | 9 | 1 | +8 |
| Issuer-adjusted EPS plus point guidance | 29 | 7 | 15 | 17 | 9 | 1 | +8 |
| Cumulative revenue growth instead of latest quarter | 29 | 7 | 9 | 7 | 2 | 0 | +2 |

## Did the result persist across entry periods?

Each row groups by the date of the decision. Periods with no completed calls are omitted. These retrospective comparisons use overlapping entries and many alternatives. They cannot establish a superior rule for future observations.

### BEAR cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 60 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 105 | 35 | 35 | 0 | 0 | 0 | 0 |
| 2014–17 | 149 | 142 | 148 | 6 | 6 | 0 | +6 |
| 2018–21 | 209 | 87 | 158 | 128 | 94 | 23 | +71 |
| 2022–26 | 155 | 74 | 88 | 46 | 26 | 12 | +14 |

### XBULL cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 60 | 47 | 47 | 1 | 0 | 0 | 0 |
| 2010–13 | 105 | 35 | 35 | 0 | 0 | 0 | 0 |
| 2014–17 | 149 | 142 | 98 | 52 | 0 | 44 | -44 |
| 2018–21 | 209 | 87 | 97 | 35 | 14 | 4 | +10 |
| 2022–26 | 155 | 74 | 85 | 21 | 11 | 0 | +11 |

### Flat shares

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 60 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 105 | 35 | 35 | 0 | 0 | 0 | 0 |
| 2014–17 | 149 | 142 | 140 | 2 | 0 | 2 | -2 |
| 2018–21 | 209 | 87 | 87 | 1 | 0 | 0 | 0 |
| 2022–26 | 155 | 74 | 74 | 0 | 0 | 0 | 0 |

### Zero forecast dividend

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 60 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 105 | 35 | 35 | 0 | 0 | 0 | 0 |
| 2014–17 | 149 | 142 | 142 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 87 | 87 | 0 | 0 | 0 | 0 |
| 2022–26 | 155 | 74 | 74 | 0 | 0 | 0 | 0 |

### Five-year P/E

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 60 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 105 | 35 | 35 | 0 | 0 | 0 | 0 |
| 2014–17 | 149 | 142 | 147 | 8 | 5 | 0 | +5 |
| 2018–21 | 209 | 87 | 93 | 23 | 6 | 0 | +6 |
| 2022–26 | 155 | 74 | 92 | 30 | 18 | 0 | +18 |

### Current exchange rate throughout P/E history

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 60 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 105 | 35 | 35 | 0 | 0 | 0 | 0 |
| 2014–17 | 149 | 142 | 97 | 47 | 0 | 45 | -45 |
| 2018–21 | 209 | 87 | 86 | 17 | 1 | 2 | -1 |
| 2022–26 | 155 | 74 | 85 | 23 | 11 | 0 | +11 |

### Issuer-adjusted EPS throughout

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 60 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 105 | 35 | 36 | 3 | 2 | 1 | +1 |
| 2014–17 | 149 | 142 | 147 | 6 | 5 | 0 | +5 |
| 2018–21 | 209 | 87 | 121 | 87 | 51 | 17 | +34 |
| 2022–26 | 155 | 74 | 99 | 75 | 41 | 16 | +25 |

### Issuer-adjusted EPS plus point guidance

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 60 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 105 | 35 | 36 | 3 | 2 | 1 | +1 |
| 2014–17 | 149 | 142 | 147 | 6 | 5 | 0 | +5 |
| 2018–21 | 209 | 87 | 121 | 87 | 51 | 17 | +34 |
| 2022–26 | 155 | 74 | 99 | 75 | 41 | 16 | +25 |

### Cumulative revenue growth instead of latest quarter

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 60 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 105 | 35 | 35 | 0 | 0 | 0 | 0 |
| 2014–17 | 149 | 142 | 133 | 16 | 3 | 12 | -9 |
| 2018–21 | 209 | 87 | 99 | 17 | 12 | 0 | +12 |
| 2022–26 | 155 | 74 | 77 | 6 | 3 | 0 | +3 |
