# CSCO 2008-2021: findings (HINDSIGHT — hypotheses, never inputs)

## 2008-2009

Computed on 2026-12-24 from `outcome.json`, after all 105 models were built, validated (`retro_tool run`, controls, leak, forward-reference
and self-text scans) and firewalled at 15 cutoffs, and after the README section was committed. Nothing here may feed back into the CSCO
fact sheet, builder, engine or any other ticker (CLAUDE.md, "Tickers are separate"). Tables: `python3 retro/generators/csco/findings_tables.py`.

| cls | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | call_check hit |
|---|---|---|---|---|---|---|---|---|
| CHEAP | 105 | +5.8 | -26.5 | -5.5 | 37 | 4 | -1.7 | 39 |

| tier | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | call_check hit |
|---|---|---|---|---|---|---|---|---|
| BUY | 105 | +5.8 | -26.5 | -5.5 | 37 | 4 | -1.7 | 39 |

| dates | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | landings |
|---|---|---|---|---|---|---|---|---|
| FY07 anchor $1.17 | 31 | +4.8 | +12.8 | +0.4 | 31 | 0 | -10.9 | BEAR 31 |
| FY08 anchor $1.31, 2008 | 21 | +13.4 | -4.3 | +17.5 | 6 | 2 | +33.8 | BEAR 21 |
| FY08 anchor $1.31, 2009 | 31 | +8.4 | -62.1 | -5.5 | 0 | 2 | +19.7 | BASE 3, BEAR 28 |
| FY09 anchor $1.05 | 22 | -16.8 | -44.3 | -25.3 | 0 | 0 | -25.0 | BASE 22 |
| price under the floor | 56 | +10.8 | -28.4 | +3.5 | 11 | 4 | +17.9 | BASE 3, BEAR 53 |
| price above the floor | 49 | -1.3 | +4.7 | -13.3 | 26 | 0 | -14.8 | BASE 22, BEAR 27 |
| marginal: a five-year window would leave CHEAP | 20 | -17.2 | -43.3 | -25.3 | 0 | 0 | -25.2 | BASE 20 |
What the tables suggest (to test on other tickers and periods, never rules for this archive):
- **One call on every date, and it mostly failed at two years.** All 105 dates are CHEAP and BUY; 37 beat SPY over two years, 4 cleared
  the 15%/yr hurdle, and the median excess is -26.5pp. The series cannot rank dates by class or tier, because neither varies.
- **The one-year view flatters it.** The median one-year excess is +5.8pp. Most of the damage came in the second year, as SPY recovered from 2009 and
  Cisco did not keep up.
- **The 2008 dates to 1 August won against SPY without making money:** 31 of 31 beat it (median +12.8pp), on a median total return of +0.4%, and the
  average price of months 12-24 sat 10.9% under the entry.
- **A price under the panic floor did not mark the winners.** The 56 dates under it lagged SPY by a median 28.4pp at two years (11 beat
  it), though their median return to the average price of months 12-24 was +17.9%: a timing gain that a two-year holder gave back.
- **The dates whose class was fragile were the worst.** The dates from 2009-08-21 that a five-year P/E window or BEAR-valued signals would have
  moved out of CHEAP lost a median 25.3% over two years, and none of the 20 beat SPY. The ten-year rule kept 2001-2004's multiples of trough earnings in the
  median (22.7x), so 20-23x a falling EPS still read as cheap. This is one stock in one half-year: a reason to test window sensitivity as a
  warning flag elsewhere, not to change r2 here.
- **Two-year landings are BEAR on 80 dates and BASE on 25,** never BULL or XBULL: scenario growth measured from FY2002's $0.25 (+23% to +36%/yr
  for BULL, +67%/yr for XBULL) was far out of reach, which also kept Ratio B near zero and the tier at BUY.

The sample is one company over 24 months with overlapping two-year windows, so the 105 rows are far fewer than 105 independent observations.

## 2010-2013

Computed on 2026-12-24 from `outcome.json`, after all 209 models were built, validated (`retro_tool run`, controls, leak, forward-reference and
self-text scans) and firewalled at 29 cutoffs, and after the README section was committed. Every two-year window has closed. Tables:
`python3 retro/generators/csco/findings_tables_1013.py`.

| dates | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | call_check hit | landings |
|---|---|---|---|---|---|---|---|---|---|
| all | 209 | -9.3 | -6.1 | +25.4 | 73 | 82 | +16.0 | 97 | BASE 133, BEAR 76 |
| CHEAP | 207 | -9.3 | -6.0 | +25.7 | 73 | 82 | +16.1 | 97 | BASE 131, BEAR 76 |
| FAIR | 2 | -28.4 | -38.4 | -21.8 | 0 | 0 | -29.5 | 0 | BASE 2 |
| ACCUMULATE | 9 | -18.4 | -17.4 | +11.0 | 0 | 0 | +3.6 | 0 | BASE 5, BEAR 4 |
| BUY | 200 | -8.9 | -4.9 | +26.5 | 73 | 82 | +16.8 | 97 | BASE 128, BEAR 72 |
| 2010 | 52 | -41.8 | -45.0 | -19.2 | 0 | 0 | -22.5 | 0 | BASE 5, BEAR 47 |
| 2011 | 52 | -1.8 | +2.6 | +29.5 | 28 | 23 | +21.5 | 31 | BASE 33, BEAR 19 |
| 2012 | 52 | +6.0 | -4.0 | +39.2 | 20 | 34 | +22.6 | 34 | BASE 49, BEAR 3 |
| 2013 | 53 | -12.5 | -1.0 | +31.4 | 25 | 25 | +18.5 | 32 | BASE 46, BEAR 7 |
| FY09 anchor $1.05 | 31 | -49.4 | -46.1 | -22.6 | 0 | 0 | -27.7 | 0 | BASE 5, BEAR 26 |
| FY10 anchor $1.33 | 52 | -6.8 | -8.2 | +10.4 | 20 | 12 | -1.9 | 20 | BASE 12, BEAR 40 |
| FY11 anchor $1.17 | 53 | -6.0 | -15.1 | +28.7 | 22 | 25 | +25.2 | 25 | BASE 52, BEAR 1 |
| FY12 anchor $1.49 | 52 | -12.8 | -2.3 | +38.2 | 18 | 39 | +20.4 | 39 | BASE 50, BEAR 2 |
| FY13 anchor $1.86 | 21 | -5.4 | +8.8 | +28.9 | 13 | 6 | +20.1 | 13 | BASE 14, BEAR 7 |
| BASE on 'relatively flat' (0%) | 11 | +1.3 | +34.5 | +64.2 | 11 | 11 | +29.3 | 11 | BASE 11 |
| price under the floor | 136 | -4.8 | -0.8 | +35.0 | 67 | 72 | +21.8 | 87 | BASE 88, BEAR 48 |
| price above the floor | 73 | -18.4 | -24.4 | +12.8 | 6 | 10 | +6.2 | 10 | BASE 45, BEAR 28 |
| fragile, 2010 (a five-year window would leave CHEAP) | 16 | -46.5 | -44.5 | -20.9 | 0 | 0 | -31.9 | 0 | BASE 3, BEAR 13 |
| fragile, 2013 | 14 | -16.4 | -11.4 | +22.5 | 0 | 1 | +9.3 | 1 | BASE 14 |

What the tables suggest (to test on other tickers and periods, never rules for this archive):
- **The class again hardly varies, so it cannot rank the dates.** CHEAP stands on 207 of 209 dates: 73 beat SPY over two years and 82 cleared the
  15%/yr hurdle. The median two-year total return is +25.4%, 6.1pp behind SPY.
- **The entry year made the difference, not the call.** 2010 lost: none of its 52 dates beat SPY, on a median of -19.2%. The 2011, 2012 and 2013
  dates returned a median of +29.5%, +39.2% and +31.4%, yet only 73 of those 157 beat a strong SPY.
- **The two FAIR dates did badly too** (-21.8% over two years), as did their CHEAP neighbours. Two adjacent weeks are no test of the FAIR label.
- **ACCUMULATE trailed BUY:** none of its 9 dates beat SPY (median -17.4pp). They are two clusters, April 2010 and July-August 2013.
- **Fragile CHEAP calls lagged again.** None of the 30 dates that a five-year P/E window would move out of CHEAP beat SPY: 16 in early 2010 (median
  excess -44.5pp) and 14 in 2013 (-11.4pp). In 2008-2009 none of 20 such dates did. That is the most repeated pattern of this series, and a reason to test
  window sensitivity as a warning flag on other tickers. It is not evidence for changing r2 here: these are three episodes of one stock.
- **A price under the panic floor did better this time:** 67 of 136 dates under it beat SPY (median -0.8pp), against 6 of 73 above it (-24.4pp). In
  2008-2009 the sign was the other way, so it does not hold across the two ranges.
- **The best stretch was the most pessimistic BASE.** The 11 dates on the 0% 'relatively flat' guide all beat SPY (median +34.5pp). They sit at the low of summer 2011
  (11-12x earnings), so the low multiple explains them at least as well as the guide does.
- **Landings are BASE on 133 dates and BEAR on 76,** never BULL or XBULL, as in 2008-2009.

The sample is one company with overlapping two-year windows: 209 rows are a handful of independent observations.

## 2014-2017

Computed on 2026-12-24 from `outcome.json`, after all 208 models were built, validated (`retro_tool run`, controls, leak, forward-reference and
self-text scans) and firewalled at 26 cutoffs, and after the README section was committed. Every two-year window has closed. Tables:
`python3 retro/generators/csco/findings_tables_1417.py`.

| dates | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | call_check hit | landings |
|---|---|---|---|---|---|---|---|---|---|
| all | 208 | +8.2 | +18.9 | +41.4 | 187 | 121 | +25.8 | 68 | BASE 80, BEAR 5, BULL 101, XBULL 22 |
| CHEAP | 41 | +10.6 | +11.6 | +27.4 | 40 | 12 | +21.6 | 40 | BASE 30, BEAR 5, BULL 6 |
| FAIR | 85 | +7.8 | +24.7 | +57.7 | 79 | 71 | +31.2 | 15 | BASE 20, BULL 55, XBULL 10 |
| RICH | 82 | +3.1 | +8.8 | +30.1 | 68 | 38 | +27.9 | 13 | BASE 30, BULL 40, XBULL 12 |
| ACCUMULATE | 17 | +9.9 | +15.8 | +38.1 | 16 | 14 | +24.3 | 10 | BASE 9, BULL 8 |
| AVOID | 82 | +3.1 | +8.8 | +30.1 | 68 | 38 | +27.9 | 13 | BASE 30, BULL 40, XBULL 12 |
| BUY | 35 | +10.4 | +11.9 | +25.3 | 34 | 7 | +20.1 | 34 | BASE 26, BEAR 5, BULL 4 |
| WATCHLIST | 74 | +7.7 | +26.9 | +58.5 | 69 | 62 | +32.3 | 11 | BASE 15, BULL 49, XBULL 10 |
| 2014 | 51 | +9.4 | +12.6 | +26.6 | 50 | 10 | +11.4 | 30 | BASE 43, BEAR 5, BULL 3 |
| 2015 | 53 | +3.2 | +2.3 | +24.0 | 33 | 13 | +11.4 | 32 | BASE 37, BULL 16 |
| 2016 | 52 | +0.1 | +24.9 | +60.4 | 52 | 52 | +32.3 | 6 | BULL 52 |
| 2017 | 52 | +23.8 | +36.9 | +58.5 | 52 | 46 | +46.9 | 0 | BULL 30, XBULL 22 |
| FY13 anchor $1.86 | 31 | +10.4 | +11.5 | +23.9 | 30 | 3 | +18.6 | 30 | BASE 26, BEAR 5 |
| FY14 anchor $1.49 | 52 | +2.4 | +5.8 | +22.4 | 38 | 8 | +9.2 | 13 | BASE 40, BULL 12 |
| FY15 anchor $1.75 | 53 | +5.9 | +20.0 | +54.5 | 47 | 44 | +27.1 | 25 | BASE 14, BULL 39 |
| FY16 anchor $2.11 | 52 | +14.9 | +36.9 | +61.5 | 52 | 52 | +42.2 | 0 | BULL 40, XBULL 12 |
| FY17 anchor $1.90 | 20 | +29.4 | +25.4 | +45.7 | 20 | 14 | +48.0 | 0 | BULL 10, XBULL 10 |
| BASE on the latest quarter's growth | 83 | +5.5 | +8.6 | +22.7 | 68 | 11 | +10.4 | 43 | BASE 66, BEAR 5, BULL 12 |
| BASE on a release's range | 125 | +11.2 | +27.7 | +57.6 | 119 | 110 | +34.4 | 25 | BASE 14, BULL 89, XBULL 22 |
| BASE on a range below zero | 52 | +22.1 | +38.2 | +62.1 | 52 | 52 | +47.4 | 0 | BULL 32, XBULL 20 |
| price under the floor | 18 | +14.7 | +13.1 | +27.3 | 17 | 3 | +22.1 | 17 | BASE 13, BEAR 5 |
| price above the floor | 190 | +6.4 | +20.4 | +46.3 | 170 | 118 | +28.5 | 51 | BASE 67, BULL 101, XBULL 22 |
| robustness block: 1 price state | 47 | +17.7 | +12.3 | +29.9 | 46 | 15 | +25.2 | 28 | BASE 24, BEAR 5, BULL 8, XBULL 10 |
| robustness block: 2 price states | 69 | +2.7 | +7.9 | +24.7 | 55 | 29 | +11.5 | 23 | BASE 34, BULL 33, XBULL 2 |
| robustness block: 3 price states | 92 | +7.4 | +23.6 | +57.5 | 86 | 77 | +30.5 | 17 | BASE 22, BULL 60, XBULL 10 |
| CHEAP on every robustness line | 29 | +10.4 | +11.6 | +23.9 | 28 | 3 | +18.8 | 28 | BASE 24, BEAR 5 |
| RICH on every robustness line | 18 | +27.9 | +23.5 | +44.2 | 18 | 12 | +46.9 | 0 | BULL 8, XBULL 10 |
| fragile: a five-year window would leave CHEAP | 16 | +7.2 | +12.1 | +35.0 | 16 | 9 | +24.0 | 16 | BASE 10, BULL 6 |
| CHEAP on a five-year window too | 25 | +11.9 | +11.6 | +23.9 | 24 | 3 | +21.4 | 24 | BASE 20, BEAR 5 |

What the tables suggest (to test on other tickers and periods, never rules for this archive):
- **For the first time the class varies, and it ranked the dates poorly.** CHEAP 41, FAIR 85, RICH 82. The CHEAP calls held (40 of 41 beat SPY over
  two years, median +11.6pp), but the FAIR dates did better (+24.7pp) and the RICH ones still beat SPY on 68 of 82 (+8.8pp).
- **RICH and AVOID were the costly error.** Those 82 dates returned a median +30.1% over two years, and 38 cleared the 15%/yr hurdle. The call check holds on 13.
  The 18 dates that read RICH on every robustness line did best of all RICH dates (+23.5pp), so agreement across the lines was no safeguard.
- **The company did better than its anchor and its guides.** Landings are BULL on 101 dates and XBULL on 22; the ranges before had none. BASE growth was +5%/yr or less
  on most dates, from guides of -5 to +3%. The 52 dates on a guide below zero all beat SPY (median +38.2pp): the trough of the guides was the best entry.
- **The GAAP anchor made many of the RICH calls.** 39 of the 82 sit on FY14's $1.49, which holds FY14's charges. Those 52 dates did have the weakest excess
  (+5.8pp), so the label was not useless there; it was wrong on FY16's and FY17's anchors, where all 72 dates beat SPY.
- **The fragile-CHEAP pattern of the earlier ranges did not repeat.** All 16 dates that a five-year window would move out of CHEAP beat SPY (median +12.1pp),
  as did 24 of the other 25 (+11.6pp). Together with none of 20 in 2008-2009 and none of 30 in 2010-2013, it reads as a feature of those years,
  not as a warning flag.
- **A price under the panic floor** worked again (17 of 18 beat SPY, median +13.1pp), but the 190 dates above it did better (+20.4pp).

The sample is one company in one long rise, with overlapping two-year windows: 208 rows are a handful of independent observations.

## 2018-2021

Computed on 2026-12-24 from `outcome.json`, after all 209 models were built, validated (`retro_tool run`, controls, leak, forward-reference and
self-text scans) and firewalled at 24 cutoffs, and after the README section was committed. Every two-year window has closed. Tables:
`python3 retro/generators/csco/findings_tables_1821.py`.

| dates | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | call_check hit | landings |
|---|---|---|---|---|---|---|---|---|---|
| all | 209 | -8.4 | -12.8 | +5.6 | 41 | 16 | +3.1 | 160 | BASE 58, BULL 125, XBULL 26 |
| FAIR | 16 | +12.2 | -1.8 | +24.4 | 7 | 7 | +34.5 | 12 | BASE 7, BULL 9 |
| RICH | 193 | -10.0 | -13.7 | +3.1 | 34 | 9 | -0.4 | 148 | BASE 51, BULL 116, XBULL 26 |
| ACCUMULATE | 2 | -6.7 | -10.5 | +50.4 | 1 | 2 | +48.1 | 1 | BULL 2 |
| AVOID | 193 | -10.0 | -13.7 | +3.1 | 34 | 9 | -0.4 | 148 | BASE 51, BULL 116, XBULL 26 |
| WATCHLIST | 14 | +12.2 | -1.8 | +20.0 | 6 | 5 | +34.0 | 11 | BASE 7, BULL 7 |
| 2018 | 52 | +14.9 | -10.4 | +2.6 | 5 | 0 | +7.8 | 46 | BASE 2, BULL 45, XBULL 5 |
| 2019 | 52 | -22.7 | -42.8 | +7.2 | 0 | 6 | -10.1 | 46 | BULL 31, XBULL 21 |
| 2020 | 53 | -15.2 | -13.6 | +18.6 | 15 | 10 | +21.9 | 38 | BASE 16, BULL 37 |
| 2021 | 52 | -4.2 | -1.7 | +0.6 | 21 | 0 | -11.4 | 30 | BASE 40, BULL 12 |
| FY17 anchor $1.90, FY18 current | 32 | +19.3 | -3.3 | +11.8 | 5 | 0 | +10.4 | 26 | BASE 2, BULL 25, XBULL 5 |
| FY17 anchor $1.90, FY18 excluded | 52 | -18.7 | -43.9 | -1.1 | 0 | 0 | -10.1 | 52 | BULL 31, XBULL 21 |
| FY19 anchor $2.61 | 52 | -20.4 | -26.1 | +25.8 | 1 | 15 | +15.4 | 40 | BASE 6, BULL 46 |
| FY20 anchor $2.64 | 53 | +3.7 | -1.3 | +8.6 | 25 | 1 | +3.5 | 33 | BASE 31, BULL 22 |
| FY22 guide $2.78, $2.83 | 20 | -4.7 | +0.1 | -1.1 | 10 | 0 | -12.5 | 9 | BASE 19, BULL 1 |
| BASE on a range below zero | 65 | -15.2 | -12.5 | +18.7 | 19 | 15 | +18.4 | 41 | BASE 17, BULL 48 |
| RICH before the first FAIR | 112 | -16.5 | -29.4 | +8.6 | 5 | 8 | +1.2 | 98 | BASE 2, BULL 84, XBULL 26 |
| FAIR, spring 2020 | 6 | -17.1 | -20.5 | +49.5 | 1 | 6 | +42.8 | 3 | BULL 6 |
| FAIR, autumn 2020 | 10 | +14.3 | +0.7 | +16.4 | 6 | 1 | +30.9 | 9 | BASE 7, BULL 3 |
| RICH after the last FAIR | 60 | -3.2 | -0.1 | +1.6 | 29 | 0 | -10.6 | 30 | BASE 43, BULL 17 |
| up to 40% above the floor | 45 | -16.2 | -12.8 | +26.6 | 11 | 14 | +25.2 | 30 | BASE 8, BULL 37 |
| 40-80% above the floor | 110 | -3.7 | -3.5 | +4.9 | 30 | 2 | +3.9 | 76 | BASE 47, BULL 58, XBULL 5 |
| more than 80% above the floor | 54 | -17.6 | -43.3 | -1.7 | 0 | 0 | -11.4 | 54 | BASE 3, BULL 30, XBULL 21 |
| robustness block: 1 price state | 182 | -10.2 | -13.8 | +2.7 | 31 | 8 | -1.8 | 141 | BASE 50, BULL 106, XBULL 26 |
| robustness block: 2 price states | 18 | +6.2 | -3.6 | +21.9 | 6 | 3 | +29.0 | 13 | BASE 5, BULL 13 |
| robustness block: 3 price states | 9 | -10.7 | -2.1 | +47.0 | 4 | 5 | +37.8 | 6 | BASE 3, BULL 6 |
| RICH on every robustness line | 182 | -10.2 | -13.8 | +2.7 | 31 | 8 | -1.8 | 141 | BASE 50, BULL 106, XBULL 26 |
| RICH on some lines only | 11 | +0.0 | -13.6 | +22.3 | 3 | 1 | +25.5 | 7 | BASE 1, BULL 10 |

What the tables suggest (to test on other tickers and periods, never rules for this archive):
- **RICH was right this time.** The 193 RICH dates trailed SPY by a median 13.7pp over two years, 34 of them beat it and 9 cleared the 15%/yr hurdle; the call check
  holds on 148. In 2014-2017 the same label was the costly error (68 of 82 beat SPY). The two ranges together say more about the market's rerating of
  Cisco than about the label: it was RICH before the rise ended and stayed RICH after it.
- **RICH meant weak, not falling.** The median two-year total return on RICH dates was +3.1%, and no landing was BEAR: 116 were BULL and 26 XBULL. The landings look good because
  the scenarios start from low anchors (FY17's $1.90 on 84 dates), so a BULL landing could still lose to the market.
- **The distance above the floor ranked the dates.** Up to 40% above it: median +26.6% total over two years; 40-80%: +4.9%; more than 80%: -1.7%, and none of those 54 beat SPY.
  In excess of SPY the order is less clean (-12.8pp, -3.5pp, -43.3pp).
- **The excluded year made the strongest RICH stretch, and it was the best avoided one.** The 52 dates on FY17's $1.90 with FY18 left out trailed SPY by a median 43.9pp, none
  beat it. Those prices were also 16-22x FY19's $2.61, above the 15.4-15.7x median, so this is not a test of the exclusion rule.
- **FAIR did better than RICH, on few dates.** 16 dates, median -1.8pp against SPY and +24.4% total. The six of spring 2020 returned a median +49.5% and all cleared the hurdle, though
  only one beat SPY; the ten of autumn 2020 beat it on six.
- **The trough of the guides was no signal of its own here.** The 65 dates on a guide below zero trailed SPY by a median 12.5pp, where the 52 of 2016-2017 all beat it.
- **Agreement across the robustness lines added nothing:** RICH on every line -13.8pp, on some lines only -13.6pp.

The sample is one company in one stretch that holds the 2020 crash and rebound, with overlapping two-year windows: 209 rows are a handful of independent observations.
