# T | Two-year tests of the weekly calls

**Hindsight only.** [Findings](FINDINGS.md) · [Sensitivity definitions](../../../retro/generators/t/sensitivity.py) · [Audit](../../../retro/extended_checks.md) · [Calculation](../../../retro/tools/extended_scorecard.py)

Of 989 starts, **886** from 2008-01-04 through 2024-12-20 have two-year outcomes. The remaining 103 have no verdict. Every alternative faces the same realized prices, cash payments and SPY returns. The original forecasts and labels remain fixed.

## Which inputs ranked subsequent returns?

Each number is a Spearman rank correlation with the stock’s two-year total return. A positive sign means larger readings tended to precede higher returns. Lower entry prices and lower downside relative to upside (Ratio B) would ordinarily favor a negative sign. Proxy is the operating score. Conservative is the forecast two-year return including estimated cash. Ties share ranks, including infinite ratios. A dash means no variation.

| Starts | N | Entry price | Proxy | Ratio B | Conservative |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 886 | -0.604 | +0.062 | -0.537 | +0.464 |
| First week of each run | 37 | -0.491 | -0.448 | -0.042 | -0.094 |
| 2008–09 | 105 | -0.971 | -0.779 | -0.307 | +0.315 |
| 2010–13 | 209 | -0.927 | +0.332 | -0.853 | +0.889 |
| 2014–17 | 208 | -0.866 | -0.176 | -0.552 | +0.299 |
| 2018–21 | 209 | -0.094 | +0.224 | -0.076 | +0.179 |
| 2022–26 | 155 | -0.885 | +0.299 | -0.577 | +0.562 |

A run starts when the archived CHEAP, FAIR or RICH label changes, including the first observation. Each run contributes its first week even if a different rule would move the start. This limits repetition. Nearby runs can still share much of their return path. Price levels and business mix drift over time, so inspect the periods alongside the pooled figures.

## How many verdicts changed?

CHEAP passes by clearing the compounded 15% annual hurdle or beating SPY. RICH must miss the hurdle and lag SPY. FAIR must finish within 15 percentage points of SPY. The archive uses one-decimal returns and a two-year hurdle of 32.2%. The tests overlap, so a new state can have the same verdict. A pass measures whether the state met its return test. It does not establish that the price estimate was accurate.

### Would a constant call have done as well?

Each comparison column shows the number of passes if every entry had received that single state. These controls reveal periods when market direction alone could explain a high pass count. The three tests have different thresholds and the counts can overlap.

| Starts | N | Original | Always CHEAP | Always FAIR | Always RICH |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 886 | 613 | 317 | 371 | 569 |
| First week of each run | 37 | 17 | 16 | 17 | 21 |
| 2008–09 | 105 | 56 | 50 | 78 | 55 |
| 2010–13 | 209 | 179 | 85 | 82 | 124 |
| 2014–17 | 208 | 122 | 83 | 83 | 125 |
| 2018–21 | 209 | 150 | 8 | 66 | 201 |
| 2022–26 | 155 | 106 | 91 | 62 | 64 |

### Reading the alternative tests

Original and Test count passes. Moved counts changed states. Gained and Lost count switches between failure and success. Net equals Gained minus Lost. Rows include dates when the input was unavailable or unchanged. Each row compares a separate alternative with the original. Some combine related changes. Never add rows together.

### All completed weeks

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 886 | 613 | 581 | 213 | 72 | 104 | -32 |
| XBULL cutoffs | 886 | 613 | 615 | 94 | 23 | 21 | +2 |
| Flat shares | 886 | 613 | 615 | 47 | 16 | 14 | +2 |
| Zero forecast dividend | 886 | 613 | 613 | 0 | 0 | 0 | 0 |
| Five-year P/E | 886 | 613 | 591 | 105 | 19 | 41 | -22 |
| Positive GAAP EPS | 886 | 613 | 526 | 302 | 85 | 172 | -87 |
| Issuer-adjusted EPS | 886 | 613 | 462 | 178 | 7 | 158 | -151 |
| Yahoo P/E after separation | 886 | 613 | 596 | 36 | 9 | 26 | -17 |
| Price as traded before separation | 886 | 613 | 611 | 3 | 0 | 2 | -2 |
| Quarterly growth only | 886 | 613 | 611 | 2 | 0 | 2 | -2 |
| Skip one-sided revenue floors | 886 | 613 | 613 | 0 | 0 | 0 | 0 |
| Combined growth in FY07 | 886 | 613 | 629 | 16 | 16 | 0 | +16 |

### First weeks of original runs

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 37 | 17 | 20 | 25 | 12 | 9 | +3 |
| XBULL cutoffs | 37 | 17 | 20 | 17 | 7 | 4 | +3 |
| Flat shares | 37 | 17 | 20 | 10 | 5 | 2 | +3 |
| Zero forecast dividend | 37 | 17 | 17 | 0 | 0 | 0 | 0 |
| Five-year P/E | 37 | 17 | 13 | 16 | 3 | 7 | -4 |
| Positive GAAP EPS | 37 | 17 | 17 | 20 | 5 | 5 | 0 |
| Issuer-adjusted EPS | 37 | 17 | 17 | 8 | 2 | 2 | 0 |
| Yahoo P/E after separation | 37 | 17 | 18 | 1 | 1 | 0 | +1 |
| Price as traded before separation | 37 | 17 | 16 | 2 | 0 | 1 | -1 |
| Quarterly growth only | 37 | 17 | 16 | 1 | 0 | 1 | -1 |
| Skip one-sided revenue floors | 37 | 17 | 17 | 0 | 0 | 0 | 0 |
| Combined growth in FY07 | 37 | 17 | 18 | 1 | 1 | 0 | +1 |

## Did the result persist across entry periods?

Each row groups by the date of the decision. Periods with no completed calls are omitted. These retrospective comparisons use overlapping entries and many alternatives. They cannot establish a superior rule for future observations.

### BEAR cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 44 | 53 | 19 | 31 | -12 |
| 2010–13 | 209 | 179 | 124 | 84 | 6 | 61 | -55 |
| 2014–17 | 208 | 122 | 125 | 21 | 5 | 2 | +3 |
| 2018–21 | 209 | 150 | 170 | 26 | 22 | 2 | +20 |
| 2022–26 | 155 | 106 | 118 | 29 | 20 | 8 | +12 |

### XBULL cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 58 | 2 | 2 | 0 | +2 |
| 2010–13 | 209 | 179 | 191 | 30 | 14 | 2 | +12 |
| 2014–17 | 208 | 122 | 116 | 41 | 6 | 12 | -6 |
| 2018–21 | 209 | 150 | 149 | 15 | 1 | 2 | -1 |
| 2022–26 | 155 | 106 | 101 | 6 | 0 | 5 | -5 |

### Flat shares

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 63 | 12 | 7 | 0 | +7 |
| 2010–13 | 209 | 179 | 186 | 13 | 7 | 0 | +7 |
| 2014–17 | 208 | 122 | 111 | 14 | 0 | 11 | -11 |
| 2018–21 | 209 | 150 | 151 | 5 | 2 | 1 | +1 |
| 2022–26 | 155 | 106 | 104 | 3 | 0 | 2 | -2 |

### Zero forecast dividend

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 56 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 179 | 179 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 122 | 122 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 150 | 150 | 0 | 0 | 0 | 0 |
| 2022–26 | 155 | 106 | 106 | 0 | 0 | 0 | 0 |

### Five-year P/E

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 54 | 11 | 1 | 3 | -2 |
| 2010–13 | 209 | 179 | 178 | 34 | 8 | 9 | -1 |
| 2014–17 | 208 | 122 | 113 | 20 | 1 | 10 | -9 |
| 2018–21 | 209 | 150 | 150 | 12 | 0 | 0 | 0 |
| 2022–26 | 155 | 106 | 96 | 28 | 9 | 19 | -10 |

### Positive GAAP EPS

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 56 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 179 | 183 | 49 | 20 | 16 | +4 |
| 2014–17 | 208 | 122 | 130 | 118 | 57 | 49 | +8 |
| 2018–21 | 209 | 150 | 53 | 123 | 6 | 103 | -97 |
| 2022–26 | 155 | 106 | 104 | 12 | 2 | 4 | -2 |

### Issuer-adjusted EPS

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 56 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 179 | 179 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 122 | 99 | 23 | 0 | 23 | -23 |
| 2018–21 | 209 | 150 | 23 | 148 | 4 | 131 | -127 |
| 2022–26 | 155 | 106 | 105 | 7 | 3 | 4 | -1 |

### Yahoo P/E after separation

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 56 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 179 | 179 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 122 | 122 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 150 | 150 | 0 | 0 | 0 | 0 |
| 2022–26 | 155 | 106 | 89 | 36 | 9 | 26 | -17 |

### Price as traded before separation

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 56 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 179 | 179 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 122 | 122 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 150 | 150 | 0 | 0 | 0 | 0 |
| 2022–26 | 155 | 106 | 104 | 3 | 0 | 2 | -2 |

### Quarterly growth only

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 56 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 179 | 179 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 122 | 122 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 150 | 148 | 2 | 0 | 2 | -2 |
| 2022–26 | 155 | 106 | 106 | 0 | 0 | 0 | 0 |

### Skip one-sided revenue floors

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 56 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 179 | 179 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 122 | 122 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 150 | 150 | 0 | 0 | 0 | 0 |
| 2022–26 | 155 | 106 | 106 | 0 | 0 | 0 | 0 |

### Combined growth in FY07

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 56 | 72 | 16 | 16 | 0 | +16 |
| 2010–13 | 209 | 179 | 179 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 122 | 122 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 150 | 150 | 0 | 0 | 0 | 0 |
| 2022–26 | 155 | 106 | 106 | 0 | 0 | 0 | 0 |
