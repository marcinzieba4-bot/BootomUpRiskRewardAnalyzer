# EA | Two-year tests of the weekly calls

> **Note (Claude review, 2026-12-21).** This file was not regenerated after that review changed metrics on 417 EA dates or after the moves to method r3 (839 dates) and r4 (194 weeks dropped), because the recent EA price source answered 403. Its tables describe the series before all three ([summary](../../../retro/six_ticker_review.md)).

**Hindsight only.** [Findings](FINDINGS.md) · [Sensitivity definitions](../../../retro/generators/ea/sensitivity.py) · [Audit](../../../retro/extended_checks.md) · [Calculation](../../../retro/tools/extended_scorecard.py)

Of 971 starts, **866** from 2008-01-04 through 2024-08-01 have two-year outcomes. The remaining 105 have no verdict. Every alternative faces the same realized prices, cash payments and SPY returns. The original forecasts and labels remain fixed.

## Which inputs ranked subsequent returns?

Each number is a Spearman rank correlation with the stock’s two-year total return. A positive sign means larger readings tended to precede higher returns. Lower entry prices and lower downside relative to upside (Ratio B) would ordinarily favor a negative sign. Proxy is the operating score. Conservative is the forecast two-year return including estimated cash. Ties share ranks, including infinite ratios. A dash means no variation.

| Starts | N | Entry price | Proxy | Ratio B | Conservative |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 866 | -0.236 | +0.041 | -0.304 | +0.260 |
| First week of each run | 42 | +0.299 | +0.184 | -0.318 | -0.272 |
| 2008–09 | 105 | -0.807 | -0.523 | +0.455 | +0.022 |
| 2010–13 | 209 | -0.059 | +0.026 | +0.282 | -0.340 |
| 2014–17 | 208 | -0.889 | -0.211 | -0.491 | +0.345 |
| 2018–21 | 209 | -0.881 | +0.395 | -0.872 | +0.795 |
| 2022–26 | 135 | +0.147 | -0.163 | -0.628 | +0.561 |

A run starts when the archived CHEAP, FAIR or RICH label changes, including the first observation. Each run contributes its first week even if a different rule would move the start. This limits repetition. Nearby runs can still share much of their return path. Price levels and business mix drift over time, so inspect the periods alongside the pooled figures.

## How many verdicts changed?

CHEAP passes by clearing the compounded 15% annual hurdle or beating SPY. RICH must miss the hurdle and lag SPY. FAIR must finish within 15 percentage points of SPY. The archive uses one-decimal returns and a two-year hurdle of 32.2%. The tests overlap, so a new state can have the same verdict. A pass measures whether the state met its return test. It does not establish that the price estimate was accurate.

### Would a constant call have done as well?

Each comparison column shows the number of passes if every entry had received that single state. These controls reveal periods when market direction alone could explain a high pass count. The three tests have different thresholds and the counts can overlap.

| Starts | N | Original | Always CHEAP | Always FAIR | Always RICH |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 866 | 595 | 379 | 221 | 487 |
| First week of each run | 42 | 23 | 18 | 14 | 24 |
| 2008–09 | 105 | 73 | 12 | 18 | 93 |
| 2010–13 | 209 | 107 | 106 | 8 | 103 |
| 2014–17 | 208 | 165 | 145 | 26 | 63 |
| 2018–21 | 209 | 161 | 61 | 107 | 148 |
| 2022–26 | 135 | 89 | 55 | 62 | 80 |

### Reading the alternative tests

Original and Test count passes. Moved counts changed states. Gained and Lost count switches between failure and success. Net equals Gained minus Lost. Rows include dates when the input was unavailable or unchanged. Each row compares a separate alternative with the original. Some combine related changes. Never add rows together.

### All completed weeks

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 866 | 595 | 593 | 118 | 37 | 39 | -2 |
| XBULL cutoffs | 866 | 595 | 581 | 74 | 15 | 29 | -14 |
| Flat shares | 866 | 595 | 591 | 11 | 2 | 6 | -4 |
| Zero forecast dividend | 866 | 595 | 595 | 0 | 0 | 0 | 0 |
| Five-year P/E | 866 | 595 | 381 | 355 | 27 | 241 | -214 |
| All positive GAAP years | 866 | 595 | 486 | 296 | 48 | 157 | -109 |
| Last usable EPS | 866 | 595 | 538 | 185 | 51 | 108 | -57 |
| Reported revenue growth | 866 | 595 | 545 | 117 | 21 | 71 | -50 |
| No margin guide | 866 | 595 | 593 | 81 | 31 | 33 | -2 |
| Bookings growth signal | 866 | 595 | 594 | 2 | 0 | 1 | -1 |
| Lowest scenario for downside | 866 | 595 | 595 | 1 | 0 | 0 | 0 |

### First weeks of original runs

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 42 | 23 | 25 | 19 | 6 | 4 | +2 |
| XBULL cutoffs | 42 | 23 | 23 | 9 | 4 | 4 | 0 |
| Flat shares | 42 | 23 | 20 | 3 | 0 | 3 | -3 |
| Zero forecast dividend | 42 | 23 | 23 | 0 | 0 | 0 | 0 |
| Five-year P/E | 42 | 23 | 14 | 24 | 3 | 12 | -9 |
| All positive GAAP years | 42 | 23 | 22 | 25 | 9 | 10 | -1 |
| Last usable EPS | 42 | 23 | 26 | 19 | 9 | 6 | +3 |
| Reported revenue growth | 42 | 23 | 20 | 13 | 4 | 7 | -3 |
| No margin guide | 42 | 23 | 26 | 12 | 5 | 2 | +3 |
| Bookings growth signal | 42 | 23 | 22 | 2 | 0 | 1 | -1 |
| Lowest scenario for downside | 42 | 23 | 23 | 1 | 0 | 0 | 0 |

## When BASE was below BEAR

On 52 of 971 dates the lowest dollar forecast was below the named BEAR case. The alternative uses the lowest price solely for downside in Ratio B, keeping BULL, the floor, conservative return and valuation gap fixed. On 1 dates this changes a tier or state.

| Date | Ratio B | Test ratio | Tier | Test tier | State | Test state |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [2019-02-07](2019-02-07/report.txt) | 1.31 | 1.94 | WATCHLIST | AVOID | FAIR | RICH |

## Did the result persist across entry periods?

Each row groups by the date of the decision. Periods with no completed calls are omitted. These retrospective comparisons use overlapping entries and many alternatives. They cannot establish a superior rule for future observations.

### BEAR cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 73 | 76 | 10 | 3 | 0 | +3 |
| 2010–13 | 209 | 107 | 113 | 7 | 6 | 0 | +6 |
| 2014–17 | 208 | 165 | 168 | 29 | 5 | 2 | +3 |
| 2018–21 | 209 | 161 | 156 | 9 | 0 | 5 | -5 |
| 2022–26 | 135 | 89 | 80 | 63 | 23 | 32 | -9 |

### XBULL cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 73 | 58 | 15 | 0 | 15 | -15 |
| 2010–13 | 209 | 107 | 107 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 165 | 160 | 25 | 5 | 10 | -5 |
| 2018–21 | 209 | 161 | 163 | 4 | 2 | 0 | +2 |
| 2022–26 | 135 | 89 | 93 | 30 | 8 | 4 | +4 |

### Flat shares

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 73 | 71 | 3 | 0 | 2 | -2 |
| 2010–13 | 209 | 107 | 104 | 4 | 0 | 3 | -3 |
| 2014–17 | 208 | 165 | 165 | 1 | 0 | 0 | 0 |
| 2018–21 | 209 | 161 | 161 | 0 | 0 | 0 | 0 |
| 2022–26 | 135 | 89 | 90 | 3 | 2 | 1 | +1 |

### Zero forecast dividend

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 73 | 73 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 107 | 107 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 165 | 165 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 161 | 161 | 0 | 0 | 0 | 0 |
| 2022–26 | 135 | 89 | 89 | 0 | 0 | 0 | 0 |

### Five-year P/E

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 73 | 40 | 58 | 10 | 43 | -33 |
| 2010–13 | 209 | 107 | 29 | 88 | 0 | 78 | -78 |
| 2014–17 | 208 | 165 | 77 | 114 | 4 | 92 | -88 |
| 2018–21 | 209 | 161 | 161 | 0 | 0 | 0 | 0 |
| 2022–26 | 135 | 89 | 74 | 95 | 13 | 28 | -15 |

### All positive GAAP years

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 73 | 73 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 107 | 107 | 9 | 0 | 0 | 0 |
| 2014–17 | 208 | 165 | 128 | 86 | 21 | 58 | -37 |
| 2018–21 | 209 | 161 | 105 | 114 | 19 | 75 | -56 |
| 2022–26 | 135 | 89 | 73 | 87 | 8 | 24 | -16 |

### Last usable EPS

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 73 | 76 | 3 | 3 | 0 | +3 |
| 2010–13 | 209 | 107 | 107 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 165 | 111 | 81 | 9 | 63 | -54 |
| 2018–21 | 209 | 161 | 154 | 27 | 6 | 13 | -7 |
| 2022–26 | 135 | 89 | 90 | 74 | 33 | 32 | +1 |

### Reported revenue growth

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 73 | 54 | 23 | 2 | 21 | -19 |
| 2010–13 | 209 | 107 | 89 | 43 | 10 | 28 | -18 |
| 2014–17 | 208 | 165 | 161 | 11 | 0 | 4 | -4 |
| 2018–21 | 209 | 161 | 162 | 1 | 1 | 0 | +1 |
| 2022–26 | 135 | 89 | 79 | 39 | 8 | 18 | -10 |

### No margin guide

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 73 | 73 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 107 | 107 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 165 | 163 | 12 | 0 | 2 | -2 |
| 2018–21 | 209 | 161 | 168 | 14 | 8 | 1 | +7 |
| 2022–26 | 135 | 89 | 82 | 55 | 23 | 30 | -7 |

### Bookings growth signal

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 73 | 73 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 107 | 107 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 165 | 165 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 161 | 160 | 2 | 0 | 1 | -1 |
| 2022–26 | 135 | 89 | 89 | 0 | 0 | 0 | 0 |

### Lowest scenario for downside

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 73 | 73 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 107 | 107 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 165 | 165 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 161 | 161 | 1 | 0 | 0 | 0 |
| 2022–26 | 135 | 89 | 89 | 0 | 0 | 0 | 0 |
