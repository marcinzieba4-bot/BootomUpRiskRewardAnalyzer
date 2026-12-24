# CSCO 2008-2013: findings (HINDSIGHT — hypotheses, never inputs)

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
