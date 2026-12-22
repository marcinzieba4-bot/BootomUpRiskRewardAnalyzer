# VZ | Two-year tests of the weekly calls

**Hindsight only.** [Findings](FINDINGS.md) · [Sensitivity definitions](../../../retro/generators/vz/sensitivity.py) · [Audit](../../../retro/extended_checks.md) · [Calculation](../../../retro/tools/extended_scorecard.py)

Of 989 starts, **886** from 2008-01-04 through 2024-12-20 have two-year outcomes. The remaining 103 have no verdict. Every alternative faces the same realized prices, cash payments and SPY returns. The original forecasts and labels remain fixed.

## Which inputs ranked subsequent returns?

Each number is a Spearman rank correlation with the stock’s two-year total return. A positive sign means larger readings tended to precede higher returns. Lower entry prices and lower downside relative to upside (Ratio B) would ordinarily favor a negative sign. Proxy is the operating score. Conservative is the forecast two-year return including estimated cash. Ties share ranks, including infinite ratios. A dash means no variation.

| Starts | N | Entry price | Proxy | Ratio B | Conservative |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 886 | -0.752 | -0.258 | +0.195 | +0.142 |
| First week of each run | 62 | -0.360 | -0.084 | +0.119 | +0.443 |
| 2008–09 | 105 | -0.934 | -0.742 | -0.943 | +0.936 |
| 2010–13 | 209 | -0.949 | -0.536 | -0.891 | +0.902 |
| 2014–17 | 208 | -0.508 | -0.180 | +0.169 | -0.078 |
| 2018–21 | 209 | -0.434 | -0.260 | +0.746 | -0.386 |
| 2022–26 | 155 | -0.810 | -0.607 | -0.066 | +0.306 |

A run starts when the archived CHEAP, FAIR or RICH label changes, including the first observation. Each run contributes its first week even if a different rule would move the start. This limits repetition. Nearby runs can still share much of their return path. Price levels and business mix drift over time, so inspect the periods alongside the pooled figures.

## How many verdicts changed?

CHEAP passes by clearing the compounded 15% annual hurdle or beating SPY. RICH must miss the hurdle and lag SPY. FAIR must finish within 15 percentage points of SPY. The archive uses one-decimal returns and a two-year hurdle of 32.2%. The tests overlap, so a new state can have the same verdict. A pass measures whether the state met its return test. It does not establish that the price estimate was accurate.

### Would a constant call have done as well?

Each comparison column shows the number of passes if every entry had received that single state. These controls reveal periods when market direction alone could explain a high pass count. The three tests have different thresholds and the counts can overlap.

| Starts | N | Original | Always CHEAP | Always FAIR | Always RICH |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 886 | 365 | 366 | 348 | 516 |
| First week of each run | 62 | 26 | 21 | 30 | 40 |
| 2008–09 | 105 | 86 | 88 | 56 | 17 |
| 2010–13 | 209 | 125 | 114 | 48 | 95 |
| 2014–17 | 208 | 52 | 89 | 147 | 116 |
| 2018–21 | 209 | 48 | 27 | 36 | 181 |
| 2022–26 | 155 | 54 | 48 | 61 | 107 |

### Reading the alternative tests

Original and Test count passes. Moved counts changed states. Gained and Lost count switches between failure and success. Net equals Gained minus Lost. Rows include dates when the input was unavailable or unchanged. Each row compares a separate alternative with the original. Some combine related changes. Never add rows together.

### All completed weeks

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 886 | 365 | 504 | 314 | 217 | 78 | +139 |
| XBULL cutoffs | 886 | 365 | 366 | 128 | 38 | 37 | +1 |
| Flat shares | 886 | 365 | 360 | 27 | 2 | 7 | -5 |
| Zero forecast dividend | 886 | 365 | 365 | 0 | 0 | 0 | 0 |
| Five-year P/E | 886 | 365 | 396 | 176 | 83 | 52 | +31 |
| Reported earnings | 886 | 365 | 378 | 347 | 158 | 145 | +13 |
| Amortization-excluding guidance | 886 | 365 | 365 | 34 | 17 | 17 | 0 |
| Quarter growth for sales floors | 886 | 365 | 365 | 8 | 0 | 0 | 0 |
| Remove guidance | 886 | 365 | 366 | 12 | 1 | 0 | +1 |
| Vendor P/E basis | 886 | 365 | 377 | 53 | 19 | 7 | +12 |
| Exclude amortization | 886 | 365 | 359 | 48 | 21 | 27 | -6 |

### First weeks of original runs

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 62 | 26 | 40 | 46 | 26 | 12 | +14 |
| XBULL cutoffs | 62 | 26 | 21 | 36 | 6 | 11 | -5 |
| Flat shares | 62 | 26 | 25 | 15 | 1 | 2 | -1 |
| Zero forecast dividend | 62 | 26 | 26 | 0 | 0 | 0 | 0 |
| Five-year P/E | 62 | 26 | 21 | 39 | 11 | 16 | -5 |
| Reported earnings | 62 | 26 | 19 | 40 | 6 | 13 | -7 |
| Amortization-excluding guidance | 62 | 26 | 25 | 1 | 0 | 1 | -1 |
| Quarter growth for sales floors | 62 | 26 | 26 | 3 | 0 | 0 | 0 |
| Remove guidance | 62 | 26 | 27 | 5 | 1 | 0 | +1 |
| Vendor P/E basis | 62 | 26 | 29 | 23 | 7 | 4 | +3 |
| Exclude amortization | 62 | 26 | 25 | 1 | 0 | 1 | -1 |

## Did the result persist across entry periods?

Each row groups by the date of the decision. Periods with no completed calls are omitted. These retrospective comparisons use overlapping entries and many alternatives. They cannot establish a superior rule for future observations.

### BEAR cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 62 | 47 | 10 | 34 | -24 |
| 2010–13 | 209 | 125 | 108 | 18 | 0 | 17 | -17 |
| 2014–17 | 208 | 52 | 115 | 86 | 70 | 7 | +63 |
| 2018–21 | 209 | 48 | 153 | 151 | 125 | 20 | +105 |
| 2022–26 | 155 | 54 | 66 | 12 | 12 | 0 | +12 |

### XBULL cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 92 | 27 | 6 | 0 | +6 |
| 2010–13 | 209 | 125 | 138 | 21 | 13 | 0 | +13 |
| 2014–17 | 208 | 52 | 40 | 47 | 14 | 26 | -12 |
| 2018–21 | 209 | 48 | 42 | 33 | 5 | 11 | -6 |
| 2022–26 | 155 | 54 | 54 | 0 | 0 | 0 | 0 |

### Flat shares

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 88 | 2 | 2 | 0 | +2 |
| 2010–13 | 209 | 125 | 125 | 1 | 0 | 0 | 0 |
| 2014–17 | 208 | 52 | 47 | 14 | 0 | 5 | -5 |
| 2018–21 | 209 | 48 | 46 | 10 | 0 | 2 | -2 |
| 2022–26 | 155 | 54 | 54 | 0 | 0 | 0 | 0 |

### Zero forecast dividend

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 86 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 125 | 125 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 52 | 52 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 48 | 48 | 0 | 0 | 0 | 0 |
| 2022–26 | 155 | 54 | 54 | 0 | 0 | 0 | 0 |

### Five-year P/E

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 68 | 24 | 1 | 19 | -18 |
| 2010–13 | 209 | 125 | 124 | 2 | 0 | 1 | -1 |
| 2014–17 | 208 | 52 | 34 | 32 | 0 | 18 | -18 |
| 2018–21 | 209 | 48 | 116 | 118 | 82 | 14 | +68 |
| 2022–26 | 155 | 54 | 54 | 0 | 0 | 0 | 0 |

### Reported earnings

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 89 | 42 | 9 | 6 | +3 |
| 2010–13 | 209 | 125 | 117 | 127 | 59 | 67 | -8 |
| 2014–17 | 208 | 52 | 91 | 133 | 82 | 43 | +39 |
| 2018–21 | 209 | 48 | 27 | 45 | 8 | 29 | -21 |
| 2022–26 | 155 | 54 | 54 | 0 | 0 | 0 | 0 |

### Amortization-excluding guidance

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 86 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 125 | 125 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 52 | 52 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 48 | 48 | 0 | 0 | 0 | 0 |
| 2022–26 | 155 | 54 | 54 | 34 | 17 | 17 | 0 |

### Quarter growth for sales floors

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 86 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 125 | 125 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 52 | 52 | 8 | 0 | 0 | 0 |
| 2018–21 | 209 | 48 | 48 | 0 | 0 | 0 | 0 |
| 2022–26 | 155 | 54 | 54 | 0 | 0 | 0 | 0 |

### Remove guidance

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 86 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 125 | 125 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 52 | 52 | 8 | 0 | 0 | 0 |
| 2018–21 | 209 | 48 | 49 | 4 | 1 | 0 | +1 |
| 2022–26 | 155 | 54 | 54 | 0 | 0 | 0 | 0 |

### Vendor P/E basis

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 83 | 9 | 1 | 4 | -3 |
| 2010–13 | 209 | 125 | 123 | 3 | 0 | 2 | -2 |
| 2014–17 | 208 | 52 | 68 | 34 | 17 | 1 | +16 |
| 2018–21 | 209 | 48 | 49 | 7 | 1 | 0 | +1 |
| 2022–26 | 155 | 54 | 54 | 0 | 0 | 0 | 0 |

### Exclude amortization

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 86 | 86 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 125 | 125 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 52 | 52 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 48 | 48 | 0 | 0 | 0 | 0 |
| 2022–26 | 155 | 54 | 48 | 48 | 21 | 27 | -6 |
