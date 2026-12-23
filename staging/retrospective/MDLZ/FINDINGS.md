# MDLZ 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "MDLZ"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/MDLZ.json`, `retro/build_mdlz.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/mdlz/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`: CHEAP should clear the 15%/yr hurdle or beat SPY).

## What happened, in one paragraph

Kraft Foods (as traded) went from $31.45 (2008-01-04) to $34.97 at its 2008 high, $21.62 (2009-03-06) and $27.18 by the end of 2009. The dates of
2008 returned -5.5% to +28.4% over two years: none cleared the hurdle, 39 of 52 beat SPY. The dates of 2009 returned +17.1% to +60.4%: 40 of 53
cleared the hurdle, 27 beat SPY. The call held on 52 of 105 dates: 45 of 50 CHEAP, 4 of 20 FAIR and 3 of 35 RICH. Every scenario landing was BASE.

## Observations (hypotheses)

1. **RICH was right about the money and wrong against the index.** The 35 RICH dates made a median +0.7% over two years, and none cleared the
   hurdle, but 32 beat SPY, which fell further. The call check scores those as failures. For a defensive stock before a market fall, AVOID on an
   absolute hurdle and "will lag the index" are two different statements.
2. **CHEAP worked, and one input made it.** From 2009-02-05 all 48 dates are CHEAP: 40 cleared the hurdle and 45 calls held. The class rests on the
   company's $1.88 guide. On the last full year's EPS 42 of those dates would have been RICH, before gains of +24% to +60%. After a year weighed
   down by restructuring costs, a numeric guide from management said more than the trailing figure.
3. **The best entries came at the lowest multiples, with the signals at their worst.** The Q4 FY08 print's dates (volume/mix -5.4pp and the operating
   margin -666bp, both at BEAR) had the highest median return, +50.5%. The signal composite ranked the two-year return the wrong way round
   (correlation -0.80), while the P/E percentile and Ratio B ranked it correctly (-0.94 and -0.95, lower being better).
4. **Most of 2009's CHEAP gain was the market's.** The median excess over SPY of the 50 CHEAP dates is +0.5 points. The Q4 FY08 print's dates lagged
   SPY on 11 of 13; the dates from August 2009 beat it on all 22.
5. **One-sided guides were informative but unused.** "At least $1.56" in 2008 was met by $1.92 net (with the Post gain) and missed on continuing
   operations ($1.22). Read as points they would move 21 classes, all before the $1.88 guide.
6. **Robustness separated the calls.** Where all eight variants agreed (63 dates) 46 calls held; where any differed (42 dates) 6 did.
7. Profile drift: none; the 2026 profile is DURABLE, risk 2, as here.

These are 105 overlapping weekly dates of one stock around one market bottom: in effect two or three independent observations, not 105.

A note on the three-year returns: Yahoo books the October 2012 separation of the North American grocery business as a dividend, so the horizons that
cross it count its value as paid out.

## Tables

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-10-03) | 33 | +0.6% | -5.5% to +8.7% | 0 | 32 | -13.1% | 1 |
| class FAIR, legacy tier WATCHLIST (2008-01-31 to 2008-12-26) | 10 | +18.7% | +2.3% to +28.4% | 0 | 3 | +3.2% | 3 |
| class FAIR, legacy tier AVOID (2008-03-14 to 2008-07-11) | 4 | +8.2% | +4.6% to +10.6% | 0 | 4 | -2.1% | 1 |
| class CHEAP, legacy tier WATCHLIST (2008-10-10 to 2008-10-10) | 1 | +22.0% | +22.0% to +22.0% | 0 | 0 | +6.5% | 0 |
| class FAIR, legacy tier ACCUMULATE (2008-11-14 to 2008-12-12) | 3 | +20.0% | +19.9% to +22.7% | 0 | 0 | +8.8% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2008-11-21 to 2008-11-21) | 1 | +23.3% | +23.3% to +23.3% | 0 | 0 | +11.2% | 0 |
| FY07E $1.61 (diluted GAAP EPS guide) (2008-01-04 to 2008-01-25) | 4 | +0.6% | -5.5% to +5.7% | 0 | 4 | -13.6% | 0 |
| FY08E $1.62 (last full year, FY07) (2008-01-31 to 2008-12-12) | 46 | +3.5% | -4.9% to +26.3% | 0 | 35 | -10.9% | 5 |
| FY08E $1.48 (last full year, FY07) (2008-12-19 to 2008-12-26) | 2 | +28.4% | +27.3% to +28.4% | 0 | 0 | +12.3% | 0 |
| latest print Q3 FY07 (2008-01-04 to 2008-01-25) | 4 | +0.6% | -5.5% to +5.7% | 0 | 4 | -13.6% | 0 |
| latest print Q4 FY07 (2008-01-31 to 2008-04-25) | 13 | +3.5% | -1.5% to +6.4% | 0 | 13 | -13.1% | 1 |
| latest print Q1 FY08 (2008-05-01 to 2008-07-25) | 13 | +3.3% | -4.9% to +10.6% | 0 | 13 | -9.5% | 0 |
| latest print Q2 FY08 (2008-07-29 to 2008-10-24) | 13 | +0.7% | -3.7% to +26.3% | 0 | 9 | -12.6% | 3 |
| latest print Q3 FY08 (2008-10-30 to 2008-12-26) | 9 | +20.0% | +17.2% to +28.4% | 0 | 0 | +8.8% | 1 |
3y (52 dates with one): 1 of 52 cleared, 44 beat SPY; range +8.8% to +53.6%
1y range -26.2 6.7 excess 2y -33.6 23.1
drawdown -39.9 -29.0

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2009-01-02 to 2009-01-30) | 3 | +20.6% | +17.1% to +23.7% | 0 | 0 | +8.1% | 0 |
| class RICH, legacy tier AVOID (2009-01-16 to 2009-01-23) | 2 | +17.5% | +17.4% to +17.5% | 0 | 0 | +5.1% | 2 |
| class CHEAP, legacy tier BUY (2009-02-05 to 2009-12-11) | 34 | +45.4% | +28.9% to +60.4% | 32 | 16 | +24.7% | 32 |
| class CHEAP, legacy tier ACCUMULATE (2009-07-17 to 2009-12-31) | 14 | +36.5% | +24.2% to +46.0% | 8 | 11 | +16.0% | 13 |
| FY08E $1.48 (last full year, FY07) (2009-01-02 to 2009-01-30) | 5 | +17.5% | +17.1% to +23.7% | 0 | 0 | +7.6% | 2 |
| FY09E $1.88 (diluted GAAP EPS guide) (2009-02-05 to 2009-12-31) | 48 | +41.3% | +24.2% to +60.4% | 40 | 27 | +23.1% | 45 |
| latest print Q3 FY08 (2009-01-02 to 2009-01-30) | 5 | +17.5% | +17.1% to +23.7% | 0 | 0 | +7.6% | 2 |
| latest print Q4 FY08 (2009-02-05 to 2009-05-01) | 13 | +50.5% | +28.9% to +60.4% | 11 | 2 | +33.3% | 11 |
| latest print Q1 FY09 (2009-05-06 to 2009-07-31) | 13 | +43.3% | +29.5% to +50.0% | 12 | 3 | +21.6% | 12 |
| latest print Q2 FY09 (2009-08-06 to 2009-10-30) | 13 | +37.1% | +24.2% to +41.1% | 8 | 13 | +21.5% | 13 |
| latest print Q3 FY09 (2009-11-05 to 2009-12-31) | 9 | +43.7% | +36.5% to +46.1% | 9 | 9 | +24.3% | 9 |
3y (53 dates with one): 46 of 53 cleared, 41 beat SPY; range +44.0% to +93.1%
1y range 1.3 41.1 excess 2y -42.4 29.4
drawdown -29.0 -10.5
landing {'BASE': 105}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "DURABLE", "reviewed": "2026-09-22", "risk": 2, "why": "Mondelez: snacking leader; cocoa costs easing'}
