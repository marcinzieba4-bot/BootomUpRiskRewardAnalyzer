# DTEGY | Two-year tests of the weekly calls

**Hindsight only.** [Findings](FINDINGS.md) · [Sensitivity definitions](../../../retro/generators/dtegy/sensitivity.py) · [Audit](../../../retro/extended_checks.md) · [Calculation](../../../retro/tools/extended_scorecard.py)

Of 989 starts, **885** from 2008-01-04 through 2024-12-13 have two-year outcomes. The remaining 104 have no verdict. Every alternative faces the same realized prices, cash payments and SPY returns. The original forecasts and labels remain fixed.

## Which inputs ranked subsequent returns?

Each number is a Spearman rank correlation with the stock’s two-year total return. A positive sign means larger readings tended to precede higher returns. Lower entry prices and lower downside relative to upside (Ratio B) would ordinarily favor a negative sign. Proxy is the operating score. Conservative is the forecast two-year return including estimated cash. Ties share ranks, including infinite ratios. A dash means no variation.

| Starts | N | Entry price | Proxy | Ratio B | Conservative |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 885 | -0.054 | -0.005 | -0.201 | +0.196 |
| First week of each run | 65 | -0.333 | -0.425 | -0.320 | +0.498 |
| 2008–09 | 105 | -0.951 | -0.252 | -0.731 | +0.643 |
| 2010–13 | 209 | -0.797 | +0.011 | +0.161 | -0.002 |
| 2014–17 | 208 | -0.713 | -0.339 | +0.126 | -0.103 |
| 2018–21 | 209 | -0.184 | +0.401 | -0.099 | +0.152 |
| 2022–26 | 154 | -0.379 | -0.059 | -0.396 | +0.465 |

A run starts when the archived CHEAP, FAIR or RICH label changes, including the first observation. Each run contributes its first week even if a different rule would move the start. This limits repetition. Nearby runs can still share much of their return path. Price levels and business mix drift over time, so inspect the periods alongside the pooled figures.

## How many verdicts changed?

CHEAP passes by clearing the compounded 15% annual hurdle or beating SPY. RICH must miss the hurdle and lag SPY. FAIR must finish within 15 percentage points of SPY. The archive uses one-decimal returns and a two-year hurdle of 32.2%. The tests overlap, so a new state can have the same verdict. A pass measures whether the state met its return test. It does not establish that the price estimate was accurate.

### Would a constant call have done as well?

Each comparison column shows the number of passes if every entry had received that single state. These controls reveal periods when market direction alone could explain a high pass count. The three tests have different thresholds and the counts can overlap.

| Starts | N | Original | Always CHEAP | Always FAIR | Always RICH |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 885 | 472 | 394 | 383 | 490 |
| First week of each run | 65 | 27 | 25 | 23 | 40 |
| 2008–09 | 105 | 74 | 35 | 67 | 69 |
| 2010–13 | 209 | 91 | 109 | 67 | 100 |
| 2014–17 | 208 | 144 | 30 | 88 | 178 |
| 2018–21 | 209 | 89 | 95 | 90 | 114 |
| 2022–26 | 154 | 74 | 125 | 71 | 29 |

### Reading the alternative tests

Original and Test count passes. Moved counts changed states. Gained and Lost count switches between failure and success. Net equals Gained minus Lost. Rows include dates when the input was unavailable or unchanged. Each row compares a separate alternative with the original. Some combine related changes. Never add rows together.

### All completed weeks

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 885 | 472 | 584 | 182 | 124 | 12 | +112 |
| XBULL cutoffs | 885 | 472 | 474 | 74 | 23 | 21 | +2 |
| Five operating scores at BEAR | 885 | 472 | 592 | 263 | 175 | 55 | +120 |
| Flat shares | 885 | 472 | 471 | 5 | 0 | 1 | -1 |
| Zero forecast dividend | 885 | 472 | 472 | 0 | 0 | 0 | 0 |
| Five-year P/E | 885 | 472 | 492 | 81 | 32 | 12 | +20 |
| Current exchange rate throughout P/E history | 885 | 472 | 483 | 109 | 31 | 20 | +11 |
| Issuer-adjusted EPS throughout | 885 | 472 | 551 | 265 | 134 | 55 | +79 |
| Issuer-adjusted EPS plus point guidance | 885 | 472 | 551 | 265 | 134 | 55 | +79 |
| Cumulative revenue growth instead of latest quarter | 885 | 472 | 478 | 62 | 17 | 11 | +6 |

### First weeks of original runs

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 65 | 27 | 49 | 38 | 25 | 3 | +22 |
| XBULL cutoffs | 65 | 27 | 30 | 23 | 7 | 4 | +3 |
| Five operating scores at BEAR | 65 | 27 | 41 | 46 | 26 | 12 | +14 |
| Flat shares | 65 | 27 | 26 | 2 | 0 | 1 | -1 |
| Zero forecast dividend | 65 | 27 | 27 | 0 | 0 | 0 | 0 |
| Five-year P/E | 65 | 27 | 29 | 16 | 5 | 3 | +2 |
| Current exchange rate throughout P/E history | 65 | 27 | 31 | 32 | 9 | 5 | +4 |
| Issuer-adjusted EPS throughout | 65 | 27 | 36 | 42 | 16 | 7 | +9 |
| Issuer-adjusted EPS plus point guidance | 65 | 27 | 36 | 42 | 16 | 7 | +9 |
| Cumulative revenue growth instead of latest quarter | 65 | 27 | 28 | 19 | 4 | 3 | +1 |

## Did the result persist across entry periods?

Each row groups by the date of the decision. Periods with no completed calls are omitted. These retrospective comparisons use overlapping entries and many alternatives. They cannot establish a superior rule for future observations.

### BEAR cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 74 | 84 | 26 | 12 | 2 | +10 |
| 2010–13 | 209 | 91 | 100 | 10 | 9 | 0 | +9 |
| 2014–17 | 208 | 144 | 178 | 40 | 34 | 0 | +34 |
| 2018–21 | 209 | 89 | 141 | 94 | 62 | 10 | +52 |
| 2022–26 | 154 | 74 | 81 | 12 | 7 | 0 | +7 |

### XBULL cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 74 | 75 | 14 | 1 | 0 | +1 |
| 2010–13 | 209 | 91 | 89 | 3 | 0 | 2 | -2 |
| 2014–17 | 208 | 144 | 128 | 18 | 0 | 16 | -16 |
| 2018–21 | 209 | 89 | 97 | 22 | 11 | 3 | +8 |
| 2022–26 | 154 | 74 | 85 | 17 | 11 | 0 | +11 |

### Five operating scores at BEAR

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 74 | 69 | 38 | 12 | 17 | -5 |
| 2010–13 | 209 | 91 | 100 | 10 | 9 | 0 | +9 |
| 2014–17 | 208 | 144 | 178 | 40 | 34 | 0 | +34 |
| 2018–21 | 209 | 89 | 158 | 131 | 95 | 26 | +69 |
| 2022–26 | 154 | 74 | 87 | 44 | 25 | 12 | +13 |

### Flat shares

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 74 | 74 | 1 | 0 | 0 | 0 |
| 2010–13 | 209 | 91 | 91 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 144 | 143 | 4 | 0 | 1 | -1 |
| 2018–21 | 209 | 89 | 89 | 0 | 0 | 0 | 0 |
| 2022–26 | 154 | 74 | 74 | 0 | 0 | 0 | 0 |

### Zero forecast dividend

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 74 | 74 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 91 | 91 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 144 | 144 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 89 | 89 | 0 | 0 | 0 | 0 |
| 2022–26 | 154 | 74 | 74 | 0 | 0 | 0 | 0 |

### Five-year P/E

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 74 | 74 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 91 | 90 | 3 | 0 | 1 | -1 |
| 2014–17 | 208 | 144 | 155 | 23 | 13 | 2 | +11 |
| 2018–21 | 209 | 89 | 91 | 26 | 5 | 3 | +2 |
| 2022–26 | 154 | 74 | 82 | 29 | 14 | 6 | +8 |

### Current exchange rate throughout P/E history

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 74 | 85 | 27 | 12 | 1 | +11 |
| 2010–13 | 209 | 91 | 96 | 7 | 6 | 1 | +5 |
| 2014–17 | 208 | 144 | 130 | 41 | 0 | 14 | -14 |
| 2018–21 | 209 | 89 | 86 | 13 | 1 | 4 | -3 |
| 2022–26 | 154 | 74 | 86 | 21 | 12 | 0 | +12 |

### Issuer-adjusted EPS throughout

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 74 | 70 | 36 | 6 | 10 | -4 |
| 2010–13 | 209 | 91 | 82 | 23 | 3 | 12 | -9 |
| 2014–17 | 208 | 144 | 176 | 40 | 32 | 0 | +32 |
| 2018–21 | 209 | 89 | 124 | 87 | 52 | 17 | +35 |
| 2022–26 | 154 | 74 | 99 | 79 | 41 | 16 | +25 |

### Issuer-adjusted EPS plus point guidance

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 74 | 70 | 36 | 6 | 10 | -4 |
| 2010–13 | 209 | 91 | 82 | 23 | 3 | 12 | -9 |
| 2014–17 | 208 | 144 | 176 | 40 | 32 | 0 | +32 |
| 2018–21 | 209 | 89 | 124 | 87 | 52 | 17 | +35 |
| 2022–26 | 154 | 74 | 99 | 79 | 41 | 16 | +25 |

### Cumulative revenue growth instead of latest quarter

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 74 | 73 | 10 | 2 | 3 | -1 |
| 2010–13 | 209 | 91 | 85 | 8 | 0 | 6 | -6 |
| 2014–17 | 208 | 144 | 145 | 17 | 3 | 2 | +1 |
| 2018–21 | 209 | 89 | 99 | 21 | 10 | 0 | +10 |
| 2022–26 | 154 | 74 | 76 | 6 | 2 | 0 | +2 |
