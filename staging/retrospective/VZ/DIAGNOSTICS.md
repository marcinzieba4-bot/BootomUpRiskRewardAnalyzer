# VZ | Two-year tests of the weekly calls

**Hindsight only.** [Findings](FINDINGS.md) · [Sensitivity definitions](../../../retro/generators/vz/sensitivity.py) · [Audit](../../../retro/extended_checks.md) · [Calculation](../../../retro/tools/extended_scorecard.py)

Of 989 starts, **886** from 2008-01-04 through 2024-12-20 have two-year outcomes. The remaining 103 have no verdict. Every alternative faces the same realized prices, cash payments and SPY returns. The original forecasts and labels remain fixed.

## Which inputs ranked subsequent returns?

Each number is a Spearman rank correlation with the stock’s two-year total return. A positive sign means larger readings tended to precede higher returns. Lower entry prices and lower downside relative to upside (Ratio B) would ordinarily favor a negative sign. Proxy is the operating score. Conservative is the forecast two-year return including estimated cash. Ties share ranks, including infinite ratios. A dash means no variation.

| Starts | N | Entry price | Proxy | Ratio B | Conservative |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 886 | -0.752 | -0.258 | +0.203 | +0.079 |
| First week of each run | 56 | -0.304 | -0.025 | +0.155 | +0.248 |
| 2008–09 | 105 | -0.934 | -0.742 | -0.940 | +0.915 |
| 2010–13 | 209 | -0.949 | -0.536 | -0.884 | +0.857 |
| 2014–17 | 208 | -0.508 | -0.180 | +0.167 | -0.065 |
| 2018–21 | 209 | -0.434 | -0.260 | +0.746 | -0.547 |
| 2022–26 | 155 | -0.810 | -0.607 | -0.066 | +0.306 |

A run starts when the archived CHEAP, FAIR or RICH label changes, including the first observation. Each run contributes its first week even if a different rule would move the start. This limits repetition. Nearby runs can still share much of their return path. Price levels and business mix drift over time, so inspect the periods alongside the pooled figures.

## How many verdicts changed?

CHEAP passes by clearing the compounded 15% annual hurdle or beating SPY. RICH must miss the hurdle and lag SPY. FAIR must finish within 15 percentage points of SPY. The archive uses one-decimal returns and a two-year hurdle of 32.2%. The tests overlap, so a new state can have the same verdict. A pass measures whether the state met its return test. It does not establish that the price estimate was accurate.

### Would a constant call have done as well?

Each comparison column shows the number of passes if every entry had received that single state. These controls reveal periods when market direction alone could explain a high pass count. The three tests have different thresholds and the counts can overlap.

| Starts | N | Original | Always CHEAP | Always FAIR | Always RICH |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 886 | 366 | 366 | 348 | 516 |
| First week of each run | 56 | 22 | 18 | 26 | 37 |
| 2008–09 | 105 | 86 | 88 | 56 | 17 |
| 2010–13 | 209 | 124 | 114 | 48 | 95 |
| 2014–17 | 208 | 54 | 89 | 147 | 116 |
| 2018–21 | 209 | 48 | 27 | 36 | 181 |
| 2022–26 | 155 | 54 | 48 | 61 | 107 |

### Reading the alternative tests

Original and Test count passes. Moved counts changed states. Gained and Lost count switches between failure and success. Net equals Gained minus Lost. Rows include dates when the input was unavailable or unchanged. Each row compares a separate alternative with the original. Some combine related changes. Never add rows together.

### All completed weeks

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 886 | 366 | 503 | 311 | 215 | 78 | +137 |
| XBULL cutoffs | 886 | 366 | 365 | 131 | 39 | 40 | -1 |
| Flat shares | 886 | 366 | 361 | 29 | 2 | 7 | -5 |
| Zero forecast dividend | 886 | 366 | 366 | 0 | 0 | 0 | 0 |
| Five-year P/E | 886 | 366 | 391 | 181 | 83 | 58 | +25 |
| Reported earnings | 886 | 366 | 378 | 355 | 159 | 147 | +12 |
| Amortization-excluding guidance | 886 | 366 | 366 | 34 | 17 | 17 | 0 |
| Quarter growth for sales floors | 886 | 366 | 366 | 6 | 0 | 0 | 0 |
| Remove guidance | 886 | 366 | 367 | 10 | 1 | 0 | +1 |
| Vendor P/E basis | 886 | 366 | 377 | 39 | 16 | 5 | +11 |
| Price as traded before distributions | 886 | 366 | 365 | 16 | 2 | 3 | -1 |
| Exclude amortization | 886 | 366 | 360 | 48 | 21 | 27 | -6 |

### First weeks of original runs

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 56 | 22 | 37 | 43 | 26 | 11 | +15 |
| XBULL cutoffs | 56 | 22 | 18 | 31 | 4 | 8 | -4 |
| Flat shares | 56 | 22 | 21 | 15 | 1 | 2 | -1 |
| Zero forecast dividend | 56 | 22 | 22 | 0 | 0 | 0 | 0 |
| Five-year P/E | 56 | 22 | 17 | 37 | 11 | 16 | -5 |
| Reported earnings | 56 | 22 | 18 | 36 | 6 | 10 | -4 |
| Amortization-excluding guidance | 56 | 22 | 21 | 1 | 0 | 1 | -1 |
| Quarter growth for sales floors | 56 | 22 | 22 | 1 | 0 | 0 | 0 |
| Remove guidance | 56 | 22 | 23 | 3 | 1 | 0 | +1 |
| Vendor P/E basis | 56 | 22 | 27 | 20 | 8 | 3 | +5 |
| Price as traded before distributions | 56 | 22 | 22 | 7 | 1 | 1 | 0 |
| Exclude amortization | 56 | 22 | 21 | 1 | 0 | 1 | -1 |

## Did the result persist across entry periods?

Each row groups by the date of the decision. Periods with no completed calls are omitted. These retrospective comparisons use overlapping entries and many alternatives. They cannot establish a superior rule for future observations.

### BEAR cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 60 | 49 | 10 | 36 | -26 |
| 2010–13 | 209 | 124 | 108 | 16 | 0 | 16 | -16 |
| 2014–17 | 208 | 54 | 115 | 83 | 67 | 6 | +61 |
| 2018–21 | 209 | 48 | 154 | 151 | 126 | 20 | +106 |
| 2022–26 | 155 | 54 | 66 | 12 | 12 | 0 | +12 |

### XBULL cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 92 | 27 | 6 | 0 | +6 |
| 2010–13 | 209 | 124 | 137 | 16 | 13 | 0 | +13 |
| 2014–17 | 208 | 54 | 40 | 53 | 15 | 29 | -14 |
| 2018–21 | 209 | 48 | 42 | 35 | 5 | 11 | -6 |
| 2022–26 | 155 | 54 | 54 | 0 | 0 | 0 | 0 |

### Flat shares

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 87 | 2 | 1 | 0 | +1 |
| 2010–13 | 209 | 124 | 124 | 1 | 0 | 0 | 0 |
| 2014–17 | 208 | 54 | 50 | 14 | 1 | 5 | -4 |
| 2018–21 | 209 | 48 | 46 | 12 | 0 | 2 | -2 |
| 2022–26 | 155 | 54 | 54 | 0 | 0 | 0 | 0 |

### Zero forecast dividend

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 86 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 124 | 124 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 54 | 54 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 48 | 48 | 0 | 0 | 0 | 0 |
| 2022–26 | 155 | 54 | 54 | 0 | 0 | 0 | 0 |

### Five-year P/E

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 65 | 26 | 1 | 22 | -21 |
| 2010–13 | 209 | 124 | 122 | 2 | 0 | 2 | -2 |
| 2014–17 | 208 | 54 | 34 | 35 | 0 | 20 | -20 |
| 2018–21 | 209 | 48 | 116 | 118 | 82 | 14 | +68 |
| 2022–26 | 155 | 54 | 54 | 0 | 0 | 0 | 0 |

### Reported earnings

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 89 | 44 | 9 | 6 | +3 |
| 2010–13 | 209 | 124 | 117 | 125 | 59 | 66 | -7 |
| 2014–17 | 208 | 54 | 91 | 139 | 83 | 46 | +37 |
| 2018–21 | 209 | 48 | 27 | 47 | 8 | 29 | -21 |
| 2022–26 | 155 | 54 | 54 | 0 | 0 | 0 | 0 |

### Amortization-excluding guidance

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 86 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 124 | 124 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 54 | 54 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 48 | 48 | 0 | 0 | 0 | 0 |
| 2022–26 | 155 | 54 | 54 | 34 | 17 | 17 | 0 |

### Quarter growth for sales floors

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 86 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 124 | 124 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 54 | 54 | 6 | 0 | 0 | 0 |
| 2018–21 | 209 | 48 | 48 | 0 | 0 | 0 | 0 |
| 2022–26 | 155 | 54 | 54 | 0 | 0 | 0 | 0 |

### Remove guidance

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 86 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 124 | 124 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 54 | 54 | 6 | 0 | 0 | 0 |
| 2018–21 | 209 | 48 | 49 | 4 | 1 | 0 | +1 |
| 2022–26 | 155 | 54 | 54 | 0 | 0 | 0 | 0 |

### Vendor P/E basis

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 83 | 7 | 1 | 4 | -3 |
| 2010–13 | 209 | 124 | 123 | 1 | 0 | 1 | -1 |
| 2014–17 | 208 | 54 | 68 | 26 | 14 | 0 | +14 |
| 2018–21 | 209 | 48 | 49 | 5 | 1 | 0 | +1 |
| 2022–26 | 155 | 54 | 54 | 0 | 0 | 0 | 0 |

### Price as traded before distributions

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 86 | 2 | 0 | 0 | 0 |
| 2010–13 | 209 | 124 | 125 | 2 | 1 | 0 | +1 |
| 2014–17 | 208 | 54 | 52 | 10 | 1 | 3 | -2 |
| 2018–21 | 209 | 48 | 48 | 2 | 0 | 0 | 0 |
| 2022–26 | 155 | 54 | 54 | 0 | 0 | 0 | 0 |

### Exclude amortization

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 86 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 124 | 124 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 54 | 54 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 48 | 48 | 0 | 0 | 0 | 0 |
| 2022–26 | 155 | 54 | 48 | 48 | 21 | 27 | -6 |
