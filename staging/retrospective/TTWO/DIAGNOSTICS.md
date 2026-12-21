# TTWO | Two-year tests of the weekly calls

**Hindsight only.** [Findings](FINDINGS.md) · [Sensitivity definitions](../../../retro/generators/ttwo/sensitivity.py) · [Audit](../../../retro/extended_checks.md) · [Calculation](../../../retro/tools/extended_scorecard.py)

Of 748 starts, **718** from 2008-12-19 through 2024-05-10 have two-year outcomes. The remaining 30 have no verdict. Every alternative faces the same realized prices, cash payments and SPY returns. The original forecasts and labels remain fixed.

## Which inputs ranked subsequent returns?

Each number is a Spearman rank correlation with the stock’s two-year total return. A positive sign means larger readings tended to precede higher returns. Lower entry prices and lower downside relative to upside (Ratio B) would ordinarily favor a negative sign. Proxy is the operating score. Conservative is the forecast two-year return including estimated cash. Ties share ranks, including infinite ratios. A dash means no variation.

| Starts | N | Entry price | Proxy | Ratio B | Conservative |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 718 | -0.460 | -0.128 | -0.542 | +0.545 |
| First week of each run | 45 | -0.063 | +0.113 | -0.102 | +0.007 |
| 2008–09 | 55 | -0.820 | +0.537 | -0.778 | +0.727 |
| 2010–13 | 152 | -0.144 | -0.295 | -0.339 | +0.546 |
| 2014–17 | 179 | -0.403 | -0.087 | -0.328 | +0.259 |
| 2018–21 | 209 | -0.879 | -0.078 | -0.669 | +0.734 |
| 2022–26 | 123 | -0.424 | -0.408 | -0.508 | +0.599 |

A run starts when the archived CHEAP, FAIR or RICH label changes, including the first observation. Each run contributes its first week even if a different rule would move the start. This limits repetition. Nearby runs can still share much of their return path. Price levels and business mix drift over time, so inspect the periods alongside the pooled figures.

## How many verdicts changed?

CHEAP passes by clearing the compounded 15% annual hurdle or beating SPY. RICH must miss the hurdle and lag SPY. FAIR must finish within 15 percentage points of SPY. The archive uses one-decimal returns and a two-year hurdle of 32.2%. The tests overlap, so a new state can have the same verdict. A pass measures whether the state met its return test. It does not establish that the price estimate was accurate.

### Would a constant call have done as well?

Each comparison column shows the number of passes if every entry had received that single state. These controls reveal periods when market direction alone could explain a high pass count. The three tests have different thresholds and the counts can overlap.

| Starts | N | Original | Always CHEAP | Always FAIR | Always RICH |
| --- | ---: | ---: | ---: | ---: | ---: |
| All weeks | 718 | 473 | 472 | 190 | 246 |
| First week of each run | 45 | 23 | 36 | 15 | 9 |
| 2008–09 | 55 | 47 | 50 | 27 | 5 |
| 2010–13 | 152 | 100 | 88 | 27 | 64 |
| 2014–17 | 179 | 122 | 165 | 15 | 14 |
| 2018–21 | 209 | 140 | 86 | 74 | 123 |
| 2022–26 | 123 | 64 | 83 | 47 | 40 |

### Reading the alternative tests

Original and Test count passes. Moved counts changed states. Gained and Lost count switches between failure and success. Net equals Gained minus Lost. Rows include dates when the input was unavailable or unchanged. Each row compares a separate alternative with the original. Some combine related changes. Never add rows together.

### All completed weeks

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 718 | 473 | 383 | 196 | 37 | 127 | -90 |
| XBULL cutoffs | 718 | 473 | 473 | 40 | 12 | 12 | 0 |
| Flat shares | 718 | 473 | 478 | 8 | 6 | 1 | +5 |
| Five-year P/E | 718 | 473 | 373 | 182 | 19 | 119 | -100 |
| Last positive actual EPS | 718 | 473 | 424 | 167 | 31 | 80 | -49 |
| Reported quarter growth | 718 | 473 | 434 | 109 | 14 | 53 | -39 |
| Quarter revenue guide (r2) | 718 | 473 | 450 | 66 | 6 | 29 | -23 |
| Implied operating margin step | 718 | 473 | 471 | 9 | 0 | 2 | -2 |
| Lowest scenario for downside | 718 | 473 | 473 | 0 | 0 | 0 | 0 |

### First weeks of original runs

| Alternative | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 45 | 23 | 12 | 23 | 2 | 13 | -11 |
| XBULL cutoffs | 45 | 23 | 28 | 11 | 6 | 1 | +5 |
| Flat shares | 45 | 23 | 26 | 4 | 3 | 0 | +3 |
| Five-year P/E | 45 | 23 | 22 | 18 | 5 | 6 | -1 |
| Last positive actual EPS | 45 | 23 | 18 | 14 | 4 | 9 | -5 |
| Reported quarter growth | 45 | 23 | 17 | 15 | 1 | 7 | -6 |
| Quarter revenue guide (r2) | 45 | 23 | 21 | 14 | 3 | 5 | -2 |
| Implied operating margin step | 45 | 23 | 23 | 1 | 0 | 0 | 0 |
| Lowest scenario for downside | 45 | 23 | 23 | 0 | 0 | 0 | 0 |

## When BASE was below BEAR

On 40 of 748 dates the lowest dollar forecast was below the named BEAR case. The alternative uses the lowest price solely for downside in Ratio B, keeping BULL, the floor, conservative return and valuation gap fixed. On 0 dates this changes a tier or state.

## Did the result persist across entry periods?

Each row groups by the date of the decision. Periods with no completed calls are omitted. These retrospective comparisons use overlapping entries and many alternatives. They cannot establish a superior rule for future observations.

### BEAR cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 55 | 47 | 44 | 11 | 4 | 7 | -3 |
| 2010–13 | 152 | 100 | 74 | 27 | 0 | 26 | -26 |
| 2014–17 | 179 | 122 | 66 | 74 | 0 | 56 | -56 |
| 2018–21 | 209 | 140 | 137 | 79 | 33 | 36 | -3 |
| 2022–26 | 123 | 64 | 62 | 5 | 0 | 2 | -2 |

### XBULL cutoffs

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 55 | 47 | 50 | 5 | 4 | 1 | +3 |
| 2010–13 | 152 | 100 | 100 | 0 | 0 | 0 | 0 |
| 2014–17 | 179 | 122 | 129 | 9 | 7 | 0 | +7 |
| 2018–21 | 209 | 140 | 131 | 19 | 0 | 9 | -9 |
| 2022–26 | 123 | 64 | 63 | 7 | 1 | 2 | -1 |

### Flat shares

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 55 | 47 | 50 | 3 | 3 | 0 | +3 |
| 2010–13 | 152 | 100 | 100 | 0 | 0 | 0 | 0 |
| 2014–17 | 179 | 122 | 125 | 4 | 3 | 0 | +3 |
| 2018–21 | 209 | 140 | 139 | 1 | 0 | 1 | -1 |
| 2022–26 | 123 | 64 | 64 | 0 | 0 | 0 | 0 |

### Five-year P/E

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 55 | 47 | 50 | 5 | 4 | 1 | +3 |
| 2010–13 | 152 | 100 | 100 | 0 | 0 | 0 | 0 |
| 2014–17 | 179 | 122 | 27 | 113 | 0 | 95 | -95 |
| 2018–21 | 209 | 140 | 136 | 56 | 15 | 19 | -4 |
| 2022–26 | 123 | 64 | 60 | 8 | 0 | 4 | -4 |

### Last positive actual EPS

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 55 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 152 | 100 | 100 | 0 | 0 | 0 | 0 |
| 2014–17 | 179 | 122 | 130 | 37 | 18 | 10 | +8 |
| 2018–21 | 209 | 140 | 98 | 109 | 12 | 54 | -42 |
| 2022–26 | 123 | 64 | 49 | 21 | 1 | 16 | -15 |

### Reported quarter growth

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 55 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 152 | 100 | 77 | 23 | 0 | 23 | -23 |
| 2014–17 | 179 | 122 | 115 | 25 | 0 | 7 | -7 |
| 2018–21 | 209 | 140 | 117 | 37 | 0 | 23 | -23 |
| 2022–26 | 123 | 64 | 78 | 24 | 14 | 0 | +14 |

### Quarter revenue guide (r2)

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 55 | 47 | 50 | 5 | 4 | 1 | +3 |
| 2010–13 | 152 | 100 | 90 | 10 | 0 | 10 | -10 |
| 2014–17 | 179 | 122 | 114 | 26 | 0 | 8 | -8 |
| 2018–21 | 209 | 140 | 130 | 18 | 0 | 10 | -10 |
| 2022–26 | 123 | 64 | 66 | 7 | 2 | 0 | +2 |

### Implied operating margin step

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 55 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 152 | 100 | 100 | 0 | 0 | 0 | 0 |
| 2014–17 | 179 | 122 | 122 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 140 | 138 | 9 | 0 | 2 | -2 |
| 2022–26 | 123 | 64 | 64 | 0 | 0 | 0 | 0 |

### Lowest scenario for downside

| Period | N | Original | Test | Moved | Gained | Lost | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2008–09 | 55 | 47 | 47 | 0 | 0 | 0 | 0 |
| 2010–13 | 152 | 100 | 100 | 0 | 0 | 0 | 0 |
| 2014–17 | 179 | 122 | 122 | 0 | 0 | 0 | 0 |
| 2018–21 | 209 | 140 | 140 | 0 | 0 | 0 | 0 |
| 2022–26 | 123 | 64 | 64 | 0 | 0 | 0 | 0 |
