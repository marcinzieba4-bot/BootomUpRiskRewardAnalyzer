# TTWO | Two-year tests of the weekly calls

**Hindsight only.** [Findings](FINDINGS.md) · [Sensitivity definitions](../../../retro/generators/ttwo/sensitivity.py) · [Audit](../../../retro/extended_checks.md) · [Calculation](../../../retro/tools/extended_scorecard.py)

Of 989 starts, **885** from 2008-01-04 through 2024-12-13 have two-year outcomes. The remaining 104 have no verdict. Every alternative faces the same realized prices, cash payments and SPY returns. The original forecasts and labels remain fixed.

## Which inputs ranked subsequent returns?

Each number is a Spearman rank correlation with the stock’s two-year total return. A positive sign means larger readings tended to precede higher returns. Lower entry prices and lower downside relative to upside (Ratio B) would ordinarily favor a negative sign. Proxy is the operating score. Conservative is the forecast two-year return including estimated cash. Ties share ranks, including infinite ratios. A dash means no variation.

| Starts | N | Entry price | Proxy | Ratio B | Conservative |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 885 | -0.278 | -0.137 | -0.417 | +0.452 |
| First week of each run | 67 | -0.117 | -0.299 | -0.412 | +0.435 |
| 2008–09 | 105 | -0.949 | -0.575 | -0.746 | +0.763 |
| 2010–13 | 209 | -0.023 | -0.220 | -0.063 | +0.165 |
| 2014–17 | 208 | -0.258 | -0.094 | -0.452 | +0.463 |
| 2018–21 | 209 | -0.879 | +0.003 | -0.564 | +0.556 |
| 2022–26 | 154 | -0.431 | -0.422 | -0.464 | +0.663 |

A run starts when the archived CHEAP, FAIR or RICH label changes, including the first observation. Each run contributes its first week even if a different rule would move the start. This limits repetition. Nearby runs can still share much of their return path. Price levels and business mix drift over time, so inspect the periods alongside the pooled figures.

## How many verdicts changed?

CHEAP passes by clearing the compounded 15% annual hurdle or beating SPY. RICH must miss the hurdle and lag SPY. FAIR must finish within 15 percentage points of SPY. The archive uses one-decimal returns and a two-year hurdle of 32.2%. The tests overlap, so a new state can have the same verdict. A pass measures whether the state met its return test. It does not establish that the price estimate was accurate.

### Would a constant call have done as well?

Each comparison column shows the number of passes if every entry had received that single state. These controls reveal periods when market direction alone could explain a high pass count. The three tests have different thresholds and the counts can overlap.

| Starts | N | Original | Always CHEAP | Always FAIR | Always RICH |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 885 | 533 | 558 | 211 | 327 |
| First week of each run | 67 | 32 | 40 | 20 | 27 |
| 2008–09 | 105 | 63 | 50 | 27 | 55 |
| 2010–13 | 209 | 107 | 122 | 27 | 87 |
| 2014–17 | 208 | 140 | 194 | 15 | 14 |
| 2018–21 | 209 | 130 | 86 | 74 | 123 |
| 2022–26 | 154 | 93 | 106 | 68 | 48 |

### Reading the alternative tests

Original and Test count passes. Moved counts changed states. Gained and Lost count switches between failure and success. Net equals Gained minus Lost. Rows include dates when the input was unavailable or unchanged. Each row compares a separate alternative with the original. Some combine related changes. Never add rows together.

### All completed weeks

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 885 | 533 | 466 | 260 | 81 | 148 | -67 |
| XBULL cutoffs | 885 | 533 | 538 | 45 | 13 | 8 | +5 |
| Flat shares | 885 | 533 | 533 | 12 | 2 | 2 | 0 |
| Five-year P/E | 885 | 533 | 437 | 193 | 14 | 110 | -96 |
| Last positive actual EPS | 885 | 533 | 502 | 158 | 38 | 69 | -31 |
| Reported quarter growth | 885 | 533 | 532 | 157 | 54 | 55 | -1 |
| Full-year revenue growth | 885 | 533 | 592 | 123 | 76 | 17 | +59 |
| Implied operating margin step | 885 | 533 | 536 | 4 | 3 | 0 | +3 |
| Lowest scenario for downside | 885 | 533 | 533 | 0 | 0 | 0 | 0 |

### First weeks of original runs

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 67 | 32 | 34 | 33 | 14 | 12 | +2 |
| XBULL cutoffs | 67 | 32 | 37 | 12 | 5 | 0 | +5 |
| Flat shares | 67 | 32 | 32 | 5 | 1 | 1 | 0 |
| Five-year P/E | 67 | 32 | 25 | 26 | 3 | 10 | -7 |
| Last positive actual EPS | 67 | 32 | 28 | 12 | 3 | 7 | -4 |
| Reported quarter growth | 67 | 32 | 31 | 26 | 7 | 8 | -1 |
| Full-year revenue growth | 67 | 32 | 37 | 18 | 9 | 4 | +5 |
| Implied operating margin step | 67 | 32 | 32 | 1 | 0 | 0 | 0 |
| Lowest scenario for downside | 67 | 32 | 32 | 0 | 0 | 0 | 0 |

## When BASE was below BEAR

On 78 of 989 dates the lowest dollar forecast was below the named BEAR case. The alternative uses the lowest price solely for downside in Ratio B, keeping BULL, the floor, conservative return and valuation gap fixed. On 0 dates this changes a tier or state.

## Did the result persist across entry periods?

Each row groups by the date of the decision. Periods with no completed calls are omitted. These retrospective comparisons use overlapping entries and many alternatives. They cannot establish a superior rule for future observations.

### BEAR cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 63 | 68 | 51 | 28 | 23 | +5 |
| 2010–13 | 209 | 107 | 90 | 51 | 17 | 34 | -17 |
| 2014–17 | 208 | 140 | 98 | 44 | 0 | 42 | -42 |
| 2018–21 | 209 | 130 | 140 | 76 | 34 | 24 | +10 |
| 2022–26 | 154 | 93 | 70 | 38 | 2 | 25 | -23 |

### XBULL cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 63 | 63 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 107 | 113 | 18 | 6 | 0 | +6 |
| 2014–17 | 208 | 140 | 143 | 5 | 3 | 0 | +3 |
| 2018–21 | 209 | 130 | 124 | 7 | 0 | 6 | -6 |
| 2022–26 | 154 | 93 | 95 | 15 | 4 | 2 | +2 |

### Flat shares

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 63 | 62 | 4 | 0 | 1 | -1 |
| 2010–13 | 209 | 107 | 108 | 1 | 1 | 0 | +1 |
| 2014–17 | 208 | 140 | 140 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 130 | 129 | 1 | 0 | 1 | -1 |
| 2022–26 | 154 | 93 | 94 | 6 | 1 | 0 | +1 |

### Five-year P/E

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 63 | 62 | 27 | 0 | 1 | -1 |
| 2010–13 | 209 | 107 | 107 | 11 | 3 | 3 | 0 |
| 2014–17 | 208 | 140 | 68 | 75 | 1 | 73 | -72 |
| 2018–21 | 209 | 130 | 125 | 43 | 9 | 14 | -5 |
| 2022–26 | 154 | 93 | 75 | 37 | 1 | 19 | -18 |

### Last positive actual EPS

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 63 | 63 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 107 | 107 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 140 | 155 | 50 | 25 | 10 | +15 |
| 2018–21 | 209 | 130 | 97 | 89 | 12 | 45 | -33 |
| 2022–26 | 154 | 93 | 80 | 19 | 1 | 14 | -13 |

### Reported quarter growth

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 63 | 69 | 25 | 13 | 7 | +6 |
| 2010–13 | 209 | 107 | 88 | 47 | 11 | 30 | -19 |
| 2014–17 | 208 | 140 | 153 | 18 | 14 | 1 | +13 |
| 2018–21 | 209 | 130 | 117 | 43 | 4 | 17 | -13 |
| 2022–26 | 154 | 93 | 105 | 24 | 12 | 0 | +12 |

### Full-year revenue growth

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 63 | 70 | 42 | 22 | 15 | +7 |
| 2010–13 | 209 | 107 | 134 | 27 | 27 | 0 | +27 |
| 2014–17 | 208 | 140 | 157 | 29 | 17 | 0 | +17 |
| 2018–21 | 209 | 130 | 140 | 18 | 10 | 0 | +10 |
| 2022–26 | 154 | 93 | 91 | 7 | 0 | 2 | -2 |

### Implied operating margin step

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 63 | 63 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 107 | 107 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 140 | 140 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 130 | 133 | 4 | 3 | 0 | +3 |
| 2022–26 | 154 | 93 | 93 | 0 | 0 | 0 | 0 |

### Lowest scenario for downside

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 105 | 63 | 63 | 0 | 0 | 0 | 0 |
| 2010–13 | 209 | 107 | 107 | 0 | 0 | 0 | 0 |
| 2014–17 | 208 | 140 | 140 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 130 | 130 | 0 | 0 | 0 | 0 |
| 2022–26 | 154 | 93 | 93 | 0 | 0 | 0 | 0 |
