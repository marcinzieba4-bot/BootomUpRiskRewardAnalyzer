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

# MDLZ 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 208 models were built, validated, firewalled, committed and pushed (retro/README.md, "MDLZ
2010-2013"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed a fact sheet, a builder, an engine or a
rule. Tables: `python3 retro/generators/mdlz/findings_tables.py 2010,2011,2012,2013`.

## What happened, in one paragraph

The share went from $28.93 (2010-01-08) to $42.52 before the grocery spin-off, $28.01 after it and $35.30 at the end of 2013. Every date made money over
two years: +19.8% to +57.0%, spin-off value and dividends counted. 161 of 208 dates cleared the 15%/yr hurdle and 118 beat SPY. The call held on 94: all
57 CHEAP dates and 37 of the 151 RICH dates.

## Observations (hypotheses)

1. **CHEAP was right every time, on one idea.** The 57 dates to 2011-02-04 pay 14-16x a GAAP EPS free of large deal costs. The median return is +38.6%, 13.4
   points over SPY. They overlap, so this is one good call, not 57.
2. **RICH was mostly wrong, and the anchor explains it.** The 151 RICH dates made a median +36.6%, hardly less than CHEAP, and 107 cleared the hurdle.
   GAAP EPS carried Cadbury integration costs in 2010 and 2011 and spin-off costs in 2012, and the next year's EPS was set equal to it. Read on the
   company's Operating EPS guides, 95 of them would have been CHEAP or FAIR. The company's own guide was the better anchor here, as in 2009.
3. **An EPS that drops on deal costs is not a price signal.** On 2011-02-11 the call went from CHEAP to RICH with the price unchanged, because $1.44 replaced
   $2.03. The next 12 dates returned +35% to +49%. A test for the live model: flag a class change that comes only from the EPS anchor.
4. **RICH against the index was half right.** 61 of the 151 RICH dates beat SPY. From August 2011 to April 2013 only 4 did, in a strong market; from May 2013 all
   but one did.
5. **After the spin-off the multiple said nothing.** At 26-41x GAAP EPS ratio B was infinite on all 65 dates, yet 48 cleared the hurdle. A ratio that cannot
   vary cannot rank.
6. **Nothing ranked the returns well.** Rank correlations with the two-year return: P/E -0.14, P/E percentile -0.17, signal composite -0.04.
7. **The spin-off encoding did not matter for the class** (0-2 classes), unlike MO. The GAAP anchor had already decided it.
8. Robustness: where all eight variants agreed (170 dates) 81 calls held; elsewhere (38) 13.
9. Profile drift: none (DURABLE, risk 2).

**Read these fields with care on dates whose horizon crosses 2012-10-02.** `outcome.json` counts the spin-off as $14.173 paid out, so total returns and the
call check are right. The price-only fields are not: the drawdown of -40.9%, the month 12-24 average price and the scenario landing show the lower price of
the smaller share. Yahoo also lists $0.26 for the March 2013 dividend, where the 10-Q states $0.13, so returns that include it are about 0.4 points high.

208 overlapping weekly dates of one stock: in effect three or four independent observations.

## Tables

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2010-01-08 to 2010-12-31) | 31 | +38.0% | +30.1% to +47.5% | 28 | 31 | +19.1% | 31 |
| class CHEAP, legacy tier BUY (2010-02-17 to 2010-08-27) | 21 | +40.9% | +37.3% to +48.1% | 21 | 21 | +24.6% | 21 |
| FY09E $1.88 (diluted GAAP EPS guide) (2010-01-08 to 2010-02-12) | 6 | +44.9% | +35.5% to +47.5% | 6 | 6 | +21.2% | 6 |
| FY10E $2.03 (last full year, FY09) (2010-02-17 to 2010-12-31) | 46 | +38.6% | +30.1% to +48.1% | 43 | 46 | +21.7% | 46 |
| latest print Q3 FY09 (2010-01-08 to 2010-02-12) | 6 | +44.9% | +35.5% to +47.5% | 6 | 6 | +21.2% | 6 |
| latest print Q4 FY09 (2010-02-17 to 2010-04-30) | 11 | +37.3% | +30.1% to +42.5% | 9 | 11 | +19.1% | 11 |
| latest print Q1 FY10 (2010-05-07 to 2010-07-30) | 13 | +40.2% | +37.6% to +48.1% | 13 | 13 | +24.9% | 13 |
| latest print Q2 FY10 (2010-08-06 to 2010-10-29) | 13 | +41.4% | +33.5% to +48.1% | 13 | 13 | +22.3% | 13 |
| latest print Q3 FY10 (2010-11-05 to 2010-12-31) | 9 | +38.0% | +32.0% to +39.1% | 8 | 9 | +20.6% | 9 |
3y (52 dates with one): 51 of 52 cleared, 43 beat SPY; range +50.8% to +70.4%
1y range 5.8 31.7 excess 2y 0.5 22.1
drawdown -40.9 -8.7

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2011-01-07 to 2011-02-04) | 5 | +41.7% | +37.8% to +44.6% | 5 | 5 | +13.4% | 5 |
| class RICH, legacy tier AVOID (2011-02-11 to 2011-12-30) | 47 | +38.0% | +25.7% to +48.6% | 43 | 23 | -11.9% | 2 |
| FY10E $2.03 (last full year, FY09) (2011-01-07 to 2011-02-04) | 5 | +41.7% | +37.8% to +44.6% | 5 | 5 | +13.4% | 5 |
| FY11E $1.44 (last full year, FY10) (2011-02-11 to 2011-12-30) | 47 | +38.0% | +25.7% to +48.6% | 43 | 23 | -11.9% | 2 |
| latest print Q3 FY10 (2011-01-07 to 2011-02-04) | 5 | +41.7% | +37.8% to +44.6% | 5 | 5 | +13.4% | 5 |
| latest print Q4 FY10 (2011-02-11 to 2011-04-29) | 12 | +43.8% | +35.0% to +48.6% | 12 | 12 | +7.3% | 0 |
| latest print Q1 FY11 (2011-05-06 to 2011-07-29) | 13 | +35.0% | +25.7% to +39.2% | 9 | 11 | -8.1% | 2 |
| latest print Q2 FY11 (2011-08-05 to 2011-10-28) | 13 | +38.0% | +32.5% to +42.6% | 13 | 0 | -13.6% | 0 |
| latest print Q3 FY11 (2011-11-04 to 2011-12-30) | 9 | +36.6% | +34.3% to +44.5% | 9 | 0 | -16.9% | 0 |
3y (52 dates with one): 38 of 52 cleared, 25 beat SPY; range +40.1% to +67.2%
1y range 8.2 29.8 excess 2y -16.1 27.1
drawdown -40.9 -40.9

## 2012 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-01-06 to 2012-12-28) | 51 | +33.8% | +20.6% to +57.0% | 26 | 4 | -14.7% | 25 |
| FY11E $1.44 (last full year, FY10) (2012-01-06 to 2012-02-17) | 7 | +31.4% | +23.3% to +35.1% | 2 | 0 | -18.6% | 5 |
| FY12E $1.99 (last full year, FY11) (2012-02-22 to 2012-09-28) | 32 | +32.0% | +20.6% to +41.9% | 14 | 0 | -15.0% | 18 |
| FY12E $0.97 (last full year, FY11) (2012-10-12 to 2012-12-28) | 12 | +49.8% | +25.3% to +57.0% | 10 | 4 | +37.6% | 2 |
| latest print Q3 FY11 (2012-01-06 to 2012-02-17) | 7 | +31.4% | +23.3% to +35.1% | 2 | 0 | -18.6% | 5 |
| latest print Q4 FY11 (2012-02-22 to 2012-04-27) | 10 | +31.8% | +29.5% to +34.2% | 2 | 0 | -16.0% | 8 |
| latest print Q1 FY12 (2012-05-04 to 2012-07-27) | 13 | +37.2% | +30.4% to +41.9% | 12 | 0 | -13.7% | 1 |
| latest print Q2 FY12 (2012-08-03 to 2012-11-02) | 13 | +26.7% | +20.6% to +38.9% | 2 | 0 | -14.6% | 11 |
| latest print Q3 FY12 (2012-11-09 to 2012-12-28) | 8 | +54.1% | +47.7% to +57.0% | 8 | 4 | +38.8% | 0 |
3y (51 dates with one): 15 of 51 cleared, 15 beat SPY; range +33.2% to +85.2%
1y range 10.0 40.9 excess 2y -22.9 5.8
drawdown -40.9 -13.1

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 53 | +37.5% | +19.8% to +53.9% | 38 | 34 | +21.6% | 10 |
| FY12E $0.97 (last full year, FY11) (2013-01-04 to 2013-02-08) | 6 | +37.5% | +29.3% to +42.3% | 5 | 0 | +30.2% | 1 |
| FY13E $0.86 (last full year, FY12) (2013-02-15 to 2013-12-31) | 47 | +37.8% | +19.8% to +53.9% | 33 | 34 | +21.3% | 9 |
| latest print Q3 FY12 (2013-01-04 to 2013-02-08) | 6 | +37.5% | +29.3% to +42.3% | 5 | 0 | +30.2% | 1 |
| latest print Q4 FY12 (2013-02-15 to 2013-05-03) | 12 | +25.9% | +19.8% to +42.8% | 3 | 0 | +22.3% | 9 |
| latest print Q1 FY13 (2013-05-09 to 2013-08-02) | 13 | +40.2% | +32.0% to +48.4% | 12 | 12 | +22.3% | 0 |
| latest print Q2 FY13 (2013-08-09 to 2013-11-01) | 13 | +42.5% | +36.3% to +53.9% | 13 | 13 | +21.6% | 0 |
| latest print Q3 FY13 (2013-11-08 to 2013-12-31) | 9 | +32.4% | +28.3% to +41.0% | 5 | 9 | +17.7% | 0 |
3y (53 dates with one): 14 of 53 cleared, 49 beat SPY; range +21.2% to +70.8%
1y range 2.3 33.9 excess 2y -18.9 26.9
drawdown -16.8 -16.8
landing {'BASE': 115, 'BEAR': 18, 'BULL': 10, 'XBULL': 65}
