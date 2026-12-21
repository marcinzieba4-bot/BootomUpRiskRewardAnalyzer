# TTWO | Two-year tests of the weekly calls

**Hindsight only.** [Findings](FINDINGS.md) · [Sensitivity definitions](../../../retro/generators/ttwo/sensitivity.py) · [Audit](../../../retro/extended_checks.md) · [Calculation](../../../retro/tools/extended_scorecard.py)

Of 989 starts, **886** from 2008-01-04 through 2024-12-20 have two-year outcomes. The remaining 103 have no verdict. Every alternative faces the same realized prices, cash payments and SPY returns. The original forecasts and labels remain fixed.

## Which inputs ranked subsequent returns?

Each number is a Spearman rank correlation with the stock’s two-year total return. A positive sign means larger readings tended to precede higher returns. Lower entry prices and lower downside relative to upside (Ratio B) would ordinarily favor a negative sign. Proxy is the operating score. Conservative is the forecast two-year return including estimated cash. Ties share ranks, including infinite ratios. A dash means no variation.

| Starts | N | Entry price | Proxy | Ratio B | Conservative |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 886 | -0.279 | -0.144 | -0.500 | +0.518 |
| First week of each run | 70 | +0.195 | -0.234 | -0.280 | +0.311 |
| 2008–09 | 105 | -0.949 | -0.575 | -0.879 | +0.908 |
| 2010–13 | 209 | -0.023 | -0.252 | -0.279 | +0.444 |
| 2014–17 | 208 | -0.258 | -0.032 | -0.307 | +0.127 |
| 2018–21 | 209 | -0.879 | -0.078 | -0.669 | +0.734 |
| 2022–26 | 155 | -0.439 | -0.398 | -0.428 | +0.644 |

A run starts when the archived CHEAP, FAIR or RICH label changes, including the first observation. Each run contributes its first week even if a different rule would move the start. This limits repetition. Nearby runs can still share much of their return path. Price levels and business mix drift over time, so inspect the periods alongside the pooled figures.

## How many verdicts changed?

CHEAP passes by clearing the compounded 15% annual hurdle or beating SPY. RICH must miss the hurdle and lag SPY. FAIR must finish within 15 percentage points of SPY. The archive uses one-decimal returns and a two-year hurdle of 32.2%. The tests overlap, so a new state can have the same verdict. A pass measures whether the state met its return test. It does not establish that the price estimate was accurate.

### Would a constant call have done as well?

Each comparison column shows the number of passes if every entry had received that single state. These controls reveal periods when market direction alone could explain a high pass count. The three tests have different thresholds and the counts can overlap.

| Starts | N | Original | Always CHEAP | Always FAIR | Always RICH |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 886 | 587 | 558 | 212 | 328 |
| First week of each run | 70 | 36 | 42 | 22 | 28 |
| 2008–09 | 105 | 70 | 50 | 27 | 55 |
| 2010–13 | 209 | 134 | 122 | 27 | 87 |
| 2014–17 | 208 | 151 | 194 | 15 | 14 |
| 2018–21 | 209 | 140 | 86 | 74 | 123 |
| 2022–26 | 155 | 92 | 106 | 69 | 49 |

### Reading the alternative tests

Original and Test count passes. Moved counts changed states. Gained and Lost count switches between failure and success. Net equals Gained minus Lost. Rows include dates when the input was unavailable or unchanged. Each row compares a separate alternative with the original. Some combine related changes. Never add rows together.

### All completed weeks

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 886 | 587 | 459 | 302 | 68 | 196 | -128 |
| XBULL cutoffs | 886 | 587 | 589 | 59 | 14 | 12 | +2 |
| Flat shares | 886 | 587 | 587 | 26 | 8 | 8 | 0 |
| Five-year P/E | 886 | 587 | 448 | 252 | 23 | 162 | -139 |
| Last positive actual EPS | 886 | 587 | 538 | 167 | 31 | 80 | -49 |
| Reported quarter growth | 886 | 587 | 520 | 153 | 22 | 89 | -67 |
| Quarter revenue guide (r2) | 886 | 587 | 520 | 137 | 17 | 84 | -67 |
| Implied operating margin step | 886 | 587 | 585 | 9 | 0 | 2 | -2 |
| Lowest scenario for downside | 886 | 587 | 587 | 0 | 0 | 0 | 0 |

### First weeks of original runs

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 70 | 36 | 29 | 43 | 12 | 19 | -7 |
| XBULL cutoffs | 70 | 36 | 41 | 16 | 6 | 1 | +5 |
| Flat shares | 70 | 36 | 35 | 12 | 3 | 4 | -1 |
| Five-year P/E | 70 | 36 | 28 | 36 | 6 | 14 | -8 |
| Last positive actual EPS | 70 | 36 | 32 | 15 | 5 | 9 | -4 |
| Reported quarter growth | 70 | 36 | 28 | 20 | 2 | 10 | -8 |
| Quarter revenue guide (r2) | 70 | 36 | 33 | 22 | 6 | 9 | -3 |
| Implied operating margin step | 70 | 36 | 36 | 1 | 0 | 0 | 0 |
| Lowest scenario for downside | 70 | 36 | 36 | 0 | 0 | 0 | 0 |

## When BASE was below BEAR

On 40 of 989 dates the lowest dollar forecast was below the named BEAR case. The alternative uses the lowest price solely for downside in Ratio B, keeping BULL, the floor, conservative return and valuation gap fixed. On 0 dates this changes a tier or state.

## Did the result persist across entry periods?

Each row groups by the date of the decision. Periods with no completed calls are omitted. These retrospective comparisons use overlapping entries and many alternatives. They cannot establish a superior rule for future observations.

### BEAR cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 70 | 81 | 28 | 18 | 7 | +11 |
| 2010–13 | 209 | 134 | 103 | 62 | 15 | 46 | -31 |
| 2014–17 | 208 | 151 | 67 | 102 | 0 | 84 | -84 |
| 2018–21 | 209 | 140 | 137 | 79 | 33 | 36 | -3 |
| 2022–26 | 155 | 92 | 71 | 31 | 2 | 23 | -21 |

### XBULL cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 70 | 73 | 7 | 4 | 1 | +3 |
| 2010–13 | 209 | 134 | 134 | 11 | 0 | 0 | 0 |
| 2014–17 | 208 | 151 | 158 | 9 | 7 | 0 | +7 |
| 2018–21 | 209 | 140 | 131 | 19 | 0 | 9 | -9 |
| 2022–26 | 155 | 92 | 93 | 13 | 3 | 2 | +1 |

### Flat shares

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 70 | 68 | 8 | 3 | 5 | -2 |
| 2010–13 | 209 | 134 | 134 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 151 | 154 | 4 | 3 | 0 | +3 |
| 2018–21 | 209 | 140 | 139 | 1 | 0 | 1 | -1 |
| 2022–26 | 155 | 92 | 92 | 13 | 2 | 2 | 0 |

### Five-year P/E

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 70 | 65 | 24 | 4 | 9 | -5 |
| 2010–13 | 209 | 134 | 126 | 18 | 3 | 11 | -8 |
| 2014–17 | 208 | 151 | 45 | 124 | 0 | 106 | -106 |
| 2018–21 | 209 | 140 | 136 | 56 | 15 | 19 | -4 |
| 2022–26 | 155 | 92 | 76 | 30 | 1 | 17 | -16 |

### Last positive actual EPS

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 70 | 70 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 134 | 134 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 151 | 159 | 37 | 18 | 10 | +8 |
| 2018–21 | 209 | 140 | 98 | 109 | 12 | 54 | -42 |
| 2022–26 | 155 | 92 | 77 | 21 | 1 | 16 | -15 |

### Reported quarter growth

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 70 | 69 | 17 | 8 | 9 | -1 |
| 2010–13 | 209 | 134 | 88 | 46 | 0 | 46 | -46 |
| 2014–17 | 208 | 151 | 140 | 29 | 0 | 11 | -11 |
| 2018–21 | 209 | 140 | 117 | 37 | 0 | 23 | -23 |
| 2022–26 | 155 | 92 | 106 | 24 | 14 | 0 | +14 |

### Quarter revenue guide (r2)

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 70 | 63 | 42 | 15 | 22 | -7 |
| 2010–13 | 209 | 134 | 107 | 27 | 0 | 27 | -27 |
| 2014–17 | 208 | 151 | 126 | 43 | 0 | 25 | -25 |
| 2018–21 | 209 | 140 | 130 | 18 | 0 | 10 | -10 |
| 2022–26 | 155 | 92 | 94 | 7 | 2 | 0 | +2 |

### Implied operating margin step

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 70 | 70 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 134 | 134 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 151 | 151 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 140 | 138 | 9 | 0 | 2 | -2 |
| 2022–26 | 155 | 92 | 92 | 0 | 0 | 0 | 0 |

### Lowest scenario for downside

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 70 | 70 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 134 | 134 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 151 | 151 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 140 | 140 | 0 | 0 | 0 | 0 |
| 2022–26 | 155 | 92 | 92 | 0 | 0 | 0 | 0 |
