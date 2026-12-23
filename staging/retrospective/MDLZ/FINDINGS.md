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

# MDLZ 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 208 models were built, validated, firewalled, committed and pushed (retro/README.md, "MDLZ
2014-2017"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed a fact sheet, a builder, an engine or a
rule. Tables: `python3 retro/generators/mdlz/findings_tables.py 2014,2015,2016,2017`.

## What happened, in one paragraph

The share went from $35.80 (2014-01-10) to $42.80 (2017-12-29), between $32.62 and $47.19 at the weekly closes. Two-year total returns run from -9.0% to
+44.1%, median +16.4%. 16 of 208 dates cleared the 15%/yr hurdle and 100 beat SPY, with a median 3.8 points behind it. Every date is RICH; the call held on
108.

## Observations (hypotheses)

1. **RICH was right about the hurdle and even odds against the index.** 192 of 208 dates missed the hurdle, but 100 beat SPY. A call check that asks for both
   scores that as 108 held, about a coin toss.
2. **The range has three stretches, and the class could not tell them apart.** To July 2015: 81 dates, median +22.5%, 70 beat SPY. From 2015-07-31 to
   2017-02-03: 80 dates, median +0.6%, none beat SPY, all 80 calls held. From 2017-02-09: 47 dates, median +28.0%, 30 beat SPY.
3. **Within one class, the P/E's own percentile ranked the returns.** Its rank correlation with the two-year return is -0.78 (-0.68 with the excess over SPY);
   the P/E itself manages -0.16, because its EPS anchor changed three times. The signal composite (-0.10) and the EPP gap (-0.19) ranked little.
4. **Leaving FY2015 out was worth more than any other call.** With the $4.44 kept, 53 dates from February 2016 would have read CHEAP at about 10x. Their median
   return was +1.8%, 32.5 points behind SPY, and none beat it. This is the mirror test doing its job on a gain nobody could spend twice.
5. **The market looked through the GAAP costs again.** At 25-45x GAAP EPS the share still made money on 172 dates. As in 2010-2013, the GAAP anchor was too low to
   rank anything; unlike then, the company's Adjusted EPS would also have given RICH on every date.
6. **Signals carried noise from two one-off items.** The operating margin change read +10,368bp and then -1,423bp, -10,293bp and +1,505bp. No class moved, but a
   live model should show that signal without such items.
7. Robustness could not help: all eight variants agree on every date. Profile drift: none (DURABLE, risk 2).

208 overlapping weekly dates of one stock with one class: in effect two or three independent observations.

## How to use this

- A class that never changes is a statement about the anchor, not about timing. Read the P/E percentile inside the class before acting on it.
- Test every large one-off gain with the mirror test before trusting a low P/E.
- Treat RICH as "unlikely to earn 15% a year", not as "will lag the index", for a steady consumer stock.

## Tables

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 51 | +22.7% | +10.0% to +35.3% | 3 | 50 | +19.6% | 1 |
| FY13E $0.86 (last full year, FY12) (2014-01-10 to 2014-02-07) | 5 | +18.2% | +17.8% to +35.3% | 1 | 5 | +22.3% | 0 |
| FY14E $1.29 (last full year, FY13) (2014-02-14 to 2014-12-26) | 46 | +22.8% | +10.0% to +32.8% | 2 | 45 | +19.6% | 1 |
| latest print Q3 FY13 (2014-01-10 to 2014-02-07) | 5 | +18.2% | +17.8% to +35.3% | 1 | 5 | +22.3% | 0 |
| latest print Q4 FY13 (2014-02-14 to 2014-05-02) | 12 | +23.1% | +15.2% to +28.4% | 0 | 12 | +21.8% | 0 |
| latest print Q1 FY14 (2014-05-08 to 2014-08-01) | 13 | +21.4% | +13.9% to +23.2% | 0 | 13 | +13.6% | 0 |
| latest print Q2 FY14 (2014-08-07 to 2014-10-31) | 13 | +27.3% | +22.5% to +32.8% | 2 | 13 | +22.4% | 0 |
| latest print Q3 FY14 (2014-11-06 to 2014-12-26) | 8 | +16.1% | +10.0% to +23.1% | 0 | 7 | +13.5% | 1 |
3y (51 dates with one): 0 of 51 cleared, 9 beat SPY; range +12.4% to +41.5%
1y range 2.1 42.5 excess 2y -0.4 22.3
drawdown -22.6 -16.8

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +7.7% | -8.9% to +32.0% | 0 | 20 | +6.1% | 33 |
| FY14E $1.29 (last full year, FY13) (2015-01-02 to 2015-02-06) | 6 | +25.1% | +23.7% to +29.9% | 0 | 6 | +16.4% | 0 |
| FY15E $1.28 (last full year, FY14) (2015-02-12 to 2015-12-31) | 47 | +7.4% | -8.9% to +32.0% | 0 | 14 | +4.6% | 33 |
| latest print Q3 FY14 (2015-01-02 to 2015-02-06) | 6 | +25.1% | +23.7% to +29.9% | 0 | 6 | +16.4% | 0 |
| latest print Q4 FY14 (2015-02-12 to 2015-04-24) | 11 | +25.3% | +18.6% to +32.0% | 0 | 11 | +19.1% | 0 |
| latest print Q1 FY15 (2015-04-30 to 2015-07-24) | 13 | +15.0% | +7.4% to +21.0% | 0 | 3 | +7.4% | 10 |
| latest print Q2 FY15 (2015-07-31 to 2015-10-23) | 13 | -1.6% | -8.6% to +3.1% | 0 | 0 | +0.4% | 13 |
| latest print Q3 FY15 (2015-10-29 to 2015-12-31) | 10 | -0.8% | -8.9% to +3.8% | 0 | 0 | -2.1% | 10 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -8.1% to +35.6%
1y range -7.8 24.6 excess 2y -36.7 15.1
drawdown -22.6 -19.0

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +2.5% | -9.0% to +23.7% | 0 | 0 | -1.4% | 52 |
| FY15E $1.28 (last full year, FY14) (2016-01-08 to 2016-01-29) | 4 | +9.2% | +6.9% to +10.1% | 0 | 0 | +5.9% | 4 |
| FY16E $1.28 (last full year, FY14) (2016-02-04 to 2016-12-30) | 48 | +2.0% | -9.0% to +23.7% | 0 | 0 | -1.7% | 48 |
| latest print Q3 FY15 (2016-01-08 to 2016-01-29) | 4 | +9.2% | +6.9% to +10.1% | 0 | 0 | +5.9% | 4 |
| latest print Q4 FY15 (2016-02-04 to 2016-04-22) | 12 | +9.1% | -1.2% to +23.7% | 0 | 0 | +6.4% | 12 |
| latest print Q1 FY16 (2016-04-28 to 2016-07-22) | 13 | -4.9% | -9.0% to +1.5% | 0 | 0 | -5.1% | 13 |
| latest print Q2 FY16 (2016-07-28 to 2016-10-21) | 13 | +3.0% | +0.4% to +5.9% | 0 | 0 | -2.9% | 13 |
| latest print Q3 FY16 (2016-10-27 to 2016-12-30) | 10 | +5.1% | -6.0% to +13.4% | 0 | 0 | -1.7% | 10 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +6.6% to +40.6%
1y range -5.8 20.0 excess 2y -45.8 -12.2
drawdown -20.4 -16.7

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +27.3% | -5.4% to +44.1% | 13 | 30 | +6.0% | 22 |
| FY16E $1.28 (last full year, FY14) (2017-01-06 to 2017-02-03) | 5 | -0.1% | -5.4% to +6.7% | 0 | 0 | -5.5% | 5 |
| FY17E $1.05 (last full year, FY16) (2017-02-09 to 2017-12-29) | 47 | +28.0% | +8.9% to +44.1% | 13 | 30 | +6.4% | 17 |
| latest print Q3 FY16 (2017-01-06 to 2017-02-03) | 5 | -0.1% | -5.4% to +6.7% | 0 | 0 | -5.5% | 5 |
| latest print Q4 FY16 (2017-02-09 to 2017-04-28) | 12 | +15.8% | +8.9% to +20.2% | 0 | 0 | -3.1% | 12 |
| latest print Q1 FY17 (2017-05-04 to 2017-07-28) | 13 | +25.9% | +11.7% to +32.9% | 1 | 8 | +0.1% | 5 |
| latest print Q2 FY17 (2017-08-03 to 2017-10-27) | 13 | +37.1% | +28.3% to +44.1% | 10 | 13 | +18.3% | 0 |
| latest print Q3 FY17 (2017-11-01 to 2017-12-29) | 9 | +29.6% | +27.0% to +33.3% | 2 | 9 | +19.1% | 0 |
3y (52 dates with one): 0 of 52 cleared, 16 beat SPY; range +13.1% to +49.9%
1y range -14.4 11.9 excess 2y -22.0 21.1
drawdown -20.4 -18.1
landing {'XBULL': 5, 'BULL': 203}

# MDLZ 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "MDLZ
2018-2021"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed a fact sheet, a builder, an engine or a
rule. Tables: `python3 retro/generators/mdlz/findings_tables.py 2018,2019,2020,2021`.

## What happened, in one paragraph

The share went from $43.23 (2018-01-05) to $66.31 (2021-12-31), between $37.57 and $66.31 at the weekly closes. Every two-year total return is positive: +1.2% to
+51.0%, median +23.0%. 38 of 209 dates cleared the 15%/yr hurdle and 108 beat SPY, with a median 2.4 points ahead of it. The calls held on 92 dates: 70 of 123
CHEAP, 17 of 65 FAIR and 5 of 21 RICH.

## Observations (hypotheses)

1. **The classes did not rank the returns.** Median two-year returns: CHEAP +24.4%, FAIR +20.3%, RICH +32.6%. RICH did best because 12 of its 21 dates follow one weak print.
2. **The year decided more than the class.** All 39 CHEAP dates of 2018 beat SPY (median +34.6%), none of the 28 in 2019 did, 11 of 40 in 2020 and all 16 in 2021. That is
   mostly SPY's own path: the share's median return by year moved between +20% and +34%, its excess from -57 to +29 points.
3. **One weak print was a poor reason to change the class, once, and a good one, once.** After Q3 FY18 (organic +1.2%, an operating margin set against a year-ago gain) the 13 RICH and
   FAIR dates returned a median +37.6%, and 11 cleared the hurdle. After Q2 FY20 (organic +0.7%, the first full pandemic quarter) the 11 RICH and FAIR dates returned +9.7% and none beat SPY.
   Two cases, opposite signs.
4. **The distance from the EPP floor and the P/E ranked best again, weakly.** Rank correlation with the two-year return: EPP gap -0.39, P/E percentile -0.30, P/E -0.20,
   signal composite -0.05, adjusted gap +0.13. The first three are negative inside each of the four years; the composite changes sign.
5. **The anchor was flattered and it did little harm.** FY18-FY20 hold gains on the coffee stakes and a Swiss tax benefit. Without them 138 classes move, mostly to RICH, and those
   dates still made money. Adjusted EPS would have given RICH on 162 dates, and only 38 dates cleared the hurdle.
6. **CHEAP meant "will make money", not "will make 15% a year".** 26 of the 123 CHEAP dates cleared the hurdle, 22 of them in 2018.
7. **A single price state in the robustness block marked slightly better calls.** Dates with one, two and three states cleared the hurdle on 14 of 39, 19 of 98 and 5 of 72, and the call held on 19,
   46 and 27 of them: 49%, 47% and 38%. Profile drift: none (DURABLE, risk 2).

209 overlapping weekly dates of one stock: in effect two or three independent observations.

## How to use this

- For a steady consumer stock, treat the class as weak evidence. Look at the EPP gap and the P/E percentile first.
- Before acting on a class change after a print, check whether it comes from a year-ago one-off (Q3 FY18) or from the quarter itself (Q2 FY20).
- Show the anchor with and without investment gains and tax benefits. A year can pass the frozen tests and still be a quarter one-offs.

## Tables

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-01-26) | 4 | +30.2% | +28.6% to +32.6% | 1 | 4 | +19.7% | 0 |
| class CHEAP, legacy tier BUY (2018-02-02 to 2018-10-26) | 39 | +34.6% | +8.6% to +48.1% | 22 | 39 | +26.6% | 39 |
| class RICH, legacy tier BUY (2018-10-31 to 2018-12-21) | 2 | +47.3% | +31.9% to +47.3% | 1 | 1 | +34.0% | 0 |
| class RICH, legacy tier ACCUMULATE (2018-11-09 to 2018-12-14) | 6 | +36.7% | +31.3% to +38.5% | 5 | 1 | +23.8% | 1 |
| class FAIR, legacy tier BUY (2018-12-28 to 2018-12-28) | 1 | +51.0% | +51.0% to +51.0% | 1 | 0 | +36.8% | 1 |
| FY17E $1.05 (last full year, FY16) (2018-01-05 to 2018-01-26) | 4 | +30.2% | +28.6% to +32.6% | 1 | 4 | +19.7% | 0 |
| FY18E $1.91 (last full year, FY17) (2018-02-02 to 2018-10-12) | 37 | +34.2% | +8.6% to +48.1% | 20 | 37 | +26.1% | 37 |
| FY18E $1.85 (last full year, FY17) (2018-10-19 to 2018-12-28) | 11 | +37.6% | +31.3% to +51.0% | 9 | 4 | +25.1% | 4 |
| latest print Q3 FY17 (2018-01-05 to 2018-01-26) | 4 | +30.2% | +28.6% to +32.6% | 1 | 4 | +19.7% | 0 |
| latest print Q4 FY17 (2018-02-02 to 2018-04-27) | 13 | +30.5% | +8.6% to +44.1% | 5 | 13 | +25.5% | 13 |
| latest print Q1 FY18 (2018-05-03 to 2018-07-20) | 12 | +31.9% | +25.7% to +40.6% | 5 | 12 | +34.8% | 12 |
| latest print Q2 FY18 (2018-07-27 to 2018-10-26) | 14 | +39.8% | +31.8% to +48.1% | 12 | 14 | +25.9% | 14 |
| latest print Q3 FY18 (2018-10-31 to 2018-12-28) | 9 | +36.7% | +31.3% to +51.0% | 7 | 2 | +24.2% | 2 |
3y (52 dates with one): 27 of 52 cleared, 9 beat SPY; range +28.2% to +73.7%
1y range -3.3 40.6 excess 2y -10.2 28.9
drawdown -29.7 -15.4

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2019-01-04 to 2019-01-25) | 3 | +40.6% | +38.5% to +47.4% | 3 | 0 | +29.5% | 0 |
| class RICH, legacy tier ACCUMULATE (2019-01-18 to 2019-01-18) | 1 | +37.2% | +37.2% to +37.2% | 1 | 0 | +26.2% | 0 |
| class CHEAP, legacy tier BUY (2019-02-01 to 2019-12-13) | 22 | +23.1% | +18.5% to +29.5% | 0 | 0 | +13.5% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2019-05-10 to 2019-12-06) | 6 | +23.7% | +14.2% to +24.2% | 0 | 0 | +9.5% | 0 |
| class FAIR, legacy tier ACCUMULATE (2019-06-07 to 2019-12-27) | 20 | +20.1% | +8.1% to +23.0% | 0 | 0 | +7.0% | 0 |
| FY18E $1.85 (last full year, FY17) (2019-01-04 to 2019-01-25) | 4 | +40.6% | +37.2% to +47.4% | 4 | 0 | +29.5% | 0 |
| FY19E $2.28 (last full year, FY18) (2019-02-01 to 2019-12-27) | 48 | +21.5% | +8.1% to +29.5% | 0 | 0 | +9.5% | 0 |
| latest print Q3 FY18 (2019-01-04 to 2019-01-25) | 4 | +40.6% | +37.2% to +47.4% | 4 | 0 | +29.5% | 0 |
| latest print Q4 FY18 (2019-02-01 to 2019-04-26) | 13 | +23.1% | +18.5% to +26.3% | 0 | 0 | +13.5% | 0 |
| latest print Q1 FY19 (2019-05-02 to 2019-07-26) | 13 | +22.2% | +17.1% to +29.5% | 0 | 0 | +6.7% | 0 |
| latest print Q2 FY19 (2019-08-01 to 2019-10-25) | 13 | +16.8% | +8.1% to +22.4% | 0 | 0 | +8.4% | 0 |
| latest print Q3 FY19 (2019-10-31 to 2019-12-27) | 9 | +22.5% | +18.7% to +24.4% | 0 | 0 | +13.4% | 0 |
3y (52 dates with one): 6 of 52 cleared, 7 beat SPY; range +9.7% to +71.6%
1y range -9.6 35.5 excess 2y -42.6 -3.2
drawdown -29.7 -29.7

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2020-01-03 to 2020-02-14) | 3 | +26.3% | +15.1% to +28.2% | 0 | 0 | +11.6% | 0 |
| class FAIR, legacy tier ACCUMULATE (2020-01-17 to 2020-01-24) | 2 | +28.0% | +27.3% to +28.0% | 0 | 0 | +10.9% | 1 |
| class CHEAP, legacy tier BUY (2020-01-31 to 2020-12-31) | 37 | +21.3% | +16.3% to +47.8% | 4 | 11 | +17.8% | 15 |
| class FAIR, legacy tier BUY (2020-08-14 to 2020-10-23) | 7 | +9.7% | +1.2% to +19.1% | 0 | 0 | +11.0% | 7 |
| class RICH, legacy tier BUY (2020-08-21 to 2020-10-16) | 4 | +12.1% | +2.9% to +18.4% | 0 | 0 | +9.0% | 4 |
| FY19E $2.28 (last full year, FY18) (2020-01-03 to 2020-01-24) | 4 | +28.0% | +26.3% to +28.2% | 0 | 0 | +11.6% | 1 |
| FY20E $2.65 (last full year, FY19) (2020-01-31 to 2020-07-02) | 23 | +27.3% | +15.1% to +47.8% | 4 | 1 | +22.4% | 5 |
| FY20E $2.69 (last full year, FY19) (2020-07-10 to 2020-12-31) | 26 | +18.4% | +1.2% to +26.6% | 0 | 10 | +10.3% | 21 |
| latest print Q3 FY19 (2020-01-03 to 2020-01-24) | 4 | +28.0% | +26.3% to +28.2% | 0 | 0 | +11.6% | 1 |
| latest print Q4 FY19 (2020-01-31 to 2020-04-24) | 13 | +24.0% | +15.1% to +47.8% | 2 | 0 | +17.8% | 2 |
| latest print Q1 FY20 (2020-04-30 to 2020-07-24) | 13 | +27.3% | +16.8% to +38.1% | 2 | 2 | +22.5% | 4 |
| latest print Q2 FY20 (2020-07-30 to 2020-10-30) | 14 | +11.4% | +1.2% to +21.3% | 0 | 0 | +11.0% | 11 |
| latest print Q3 FY20 (2020-11-04 to 2020-12-31) | 9 | +20.0% | +16.3% to +21.6% | 0 | 9 | +9.6% | 9 |
3y (53 dates with one): 7 of 53 cleared, 17 beat SPY; range +15.5% to +65.6%
1y range -5.5 36.9 excess 2y -56.9 13.7
drawdown -29.7 -13.5

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2021-01-08 to 2021-02-26) | 4 | +22.1% | +18.8% to +28.6% | 0 | 4 | +12.6% | 4 |
| class FAIR, legacy tier ACCUMULATE (2021-01-29 to 2021-04-01) | 5 | +21.8% | +19.0% to +24.2% | 0 | 5 | +11.3% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2021-02-12 to 2021-10-01) | 4 | +24.4% | +23.3% to +28.2% | 0 | 4 | +16.4% | 4 |
| class FAIR, legacy tier WATCHLIST (2021-03-26 to 2021-12-10) | 24 | +22.8% | +14.9% to +30.7% | 0 | 24 | +6.9% | 1 |
| class FAIR, legacy tier AVOID (2021-06-04 to 2021-12-23) | 6 | +18.5% | +13.5% to +20.5% | 0 | 6 | +3.8% | 5 |
| class CHEAP, legacy tier WATCHLIST (2021-09-10 to 2021-12-03) | 8 | +20.8% | +7.3% to +23.9% | 0 | 8 | +15.0% | 8 |
| class RICH, legacy tier AVOID (2021-12-31 to 2021-12-31) | 1 | +13.9% | +13.9% to +13.9% | 0 | 1 | +5.8% | 0 |
| FY20E $2.69 (last full year, FY19) (2021-01-08 to 2021-01-22) | 3 | +21.7% | +18.8% to +22.1% | 0 | 3 | +10.7% | 3 |
| FY21E $2.47 (last full year, FY20) (2021-01-29 to 2021-12-31) | 49 | +21.4% | +7.3% to +30.7% | 0 | 49 | +9.0% | 21 |
| latest print Q3 FY20 (2021-01-08 to 2021-01-22) | 3 | +21.7% | +18.8% to +22.1% | 0 | 3 | +10.7% | 3 |
| latest print Q4 FY20 (2021-01-29 to 2021-04-23) | 13 | +23.7% | +19.0% to +28.6% | 0 | 13 | +11.3% | 6 |
| latest print Q1 FY21 (2021-04-29 to 2021-07-23) | 13 | +21.2% | +17.1% to +30.7% | 0 | 13 | +3.8% | 4 |
| latest print Q2 FY21 (2021-07-29 to 2021-10-29) | 14 | +20.8% | +7.3% to +24.4% | 0 | 14 | +13.1% | 7 |
| latest print Q3 FY21 (2021-11-04 to 2021-12-31) | 9 | +15.7% | +13.5% to +23.9% | 0 | 9 | +11.9% | 4 |
3y (52 dates with one): 0 of 52 cleared, 10 beat SPY; range -3.5% to +46.2%
1y range -4.8 28.1 excess 2y 7.7 29.4
drawdown -22.1 -19.8

# MDLZ 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 259 models were built, validated, firewalled, committed and pushed (retro/README.md, "MDLZ
2022-2026"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed a fact sheet, a builder, an engine or a
rule. Tables: `python3 retro/generators/mdlz/findings_tables.py 2022,2023,2024,2025,2026`. 155 dates (to 2024-12-20) have a two-year return.

## What happened, in one paragraph

The share went from $67.55 (2022-01-07) to $63.11 (2026-12-18), with weekly closes between $53.65 and $77.88. Two-year total returns run from -21.4% to +40.4%, median -2.4%. Two of the 155 scored
dates cleared the 15%/yr hurdle and 7 beat SPY; the median is 44 points behind it. The calls held on 64 dates: 7 of 91 CHEAP, none of 5 FAIR and 57 of 59 RICH.

## Observations (hypotheses)

1. **CHEAP failed here.** 84 of 91 CHEAP dates neither cleared the hurdle nor beat SPY. Their median return was +8.5%, 37.5 points behind the index. All seven that held are in 2022.
2. **RICH held, for a period in which almost any sceptical call would have.** 57 of 59 RICH dates held, but 148 of all 155 dates trailed SPY. RICH on every date would have been right on 146 (94%).
3. **CHEAP on a record GAAP year was the trap.** FY21's $3.04, FY23's $3.62 and FY24's $3.42 held gains on stakes, securities and hedges, and the next year's or the year after's EPS was lower ($1.96 after $3.04, $1.89
   after $3.42). The company had already said why: the outlook of 2025-02-05 expected Adjusted EPS to fall about 10% on cocoa costs, and the model showed those words without using them.
4. **The anchor stood still while the company guided down.** From 2025-02-06 to 2026-01-30 it stayed at $3.42, through two cuts to the Adjusted EPS outlook; the year came in at $1.89. Those dates
   have no two-year return yet. Over one year the 38 CHEAP dates of 2025 returned a median +3.3% and 8 beat SPY.
5. **Entry price ranked best, then Ratio B and the EPP gap.** Rank correlation with the two-year return: price -0.81, Ratio B -0.59, EPP gap -0.49, adjusted gap +0.45, signal composite -0.06. In 2023 none of the last four
   had the right sign, in a year spent almost entirely on one anchor.
6. **The signals say little when hedges move the margins.** Mark-to-market results swung the operating margin from 29.4% to 7.3% in a year. The composite ranked 2023 and 2024 the wrong way (-0.53, -0.47).
7. **Agreement in the robustness block helped a little.** The call held on 40 of 76 dates with one price state, 20 of 69 with two and 4 of 10 with three. Profile drift: none (DURABLE, risk 2).

155 overlapping weekly dates of one stock: in effect one or two independent observations, in a period when SPY ran far ahead of staples.

## How to use this

- Before acting on CHEAP, ask whether the EPS in use is a record and what the company guides next. If it guides down, recompute the P/E on that guide.
- Show GAAP and Adjusted EPS side by side. In this range the two disagree on 110 of 259 classes.
- On 2026-12-18 the model says RICH and AVOID at 33x a year depressed by a $0.83 hedge loss. On the first nine months of FY26 ($2.66 reported, $2.18 adjusted) the share is less dear than 33x, though not evidently cheap.

## Tables

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-01-21) | 3 | +11.9% | +11.1% to +12.8% | 0 | 2 | +3.4% | 1 |
| class CHEAP, legacy tier BUY (2022-01-28 to 2022-12-30) | 49 | +13.7% | -6.7% to +40.4% | 2 | 5 | +12.0% | 7 |
| FY21E $2.47 (last full year, FY20) (2022-01-07 to 2022-01-21) | 3 | +11.9% | +11.1% to +12.8% | 0 | 2 | +3.4% | 1 |
| FY22E $3.04 (last full year, FY21) (2022-01-28 to 2022-12-30) | 49 | +13.7% | -6.7% to +40.4% | 2 | 5 | +12.0% | 7 |
| latest print Q3 FY21 (2022-01-07 to 2022-01-21) | 3 | +11.9% | +11.1% to +12.8% | 0 | 2 | +3.4% | 1 |
| latest print Q4 FY21 (2022-01-28 to 2022-04-22) | 13 | +15.4% | +9.6% to +27.7% | 0 | 5 | +12.0% | 5 |
| latest print Q1 FY22 (2022-04-28 to 2022-07-22) | 13 | +12.6% | +8.1% to +20.0% | 0 | 0 | +12.8% | 0 |
| latest print Q2 FY22 (2022-07-28 to 2022-10-28) | 14 | +28.6% | +8.5% to +40.4% | 2 | 0 | +14.9% | 2 |
| latest print Q3 FY22 (2022-11-03 to 2022-12-30) | 9 | +0.4% | -6.7% to +15.9% | 0 | 0 | +5.5% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -11.5% to +23.5%
1y range -4.2 29.5 excess 2y -65.6 9.6
drawdown -24.4 -22.1

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-01-27) | 4 | -4.6% | -11.2% to -4.3% | 0 | 0 | +5.7% | 0 |
| class RICH, legacy tier AVOID (2023-02-02 to 2023-12-29) | 48 | -4.8% | -19.5% to +10.3% | 0 | 0 | -7.9% | 48 |
| FY22E $3.04 (last full year, FY21) (2023-01-06 to 2023-01-27) | 4 | -4.6% | -11.2% to -4.3% | 0 | 0 | +5.7% | 0 |
| FY23E $1.96 (last full year, FY22) (2023-02-02 to 2023-12-29) | 48 | -4.8% | -19.5% to +10.3% | 0 | 0 | -7.9% | 48 |
| latest print Q3 FY22 (2023-01-06 to 2023-01-27) | 4 | -4.6% | -11.2% to -4.3% | 0 | 0 | +5.7% | 0 |
| latest print Q4 FY22 (2023-02-02 to 2023-04-21) | 12 | +1.5% | -7.9% to +10.3% | 0 | 0 | +1.0% | 12 |
| latest print Q1 FY23 (2023-04-28 to 2023-07-21) | 13 | -3.9% | -11.0% to +0.6% | 0 | 0 | -10.3% | 13 |
| latest print Q2 FY23 (2023-07-28 to 2023-10-27) | 14 | -5.2% | -11.9% to +5.4% | 0 | 0 | -6.6% | 14 |
| latest print Q3 FY23 (2023-11-03 to 2023-12-29) | 9 | -16.4% | -19.5% to -12.4% | 0 | 0 | -11.1% | 9 |
3y (50 dates with one): 0 of 52 cleared, 0 beat SPY; range -16.6% to +9.2%
1y range -15.0 18.6 excess 2y -72.9 -28.1
drawdown -30.0 -25.7

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-01-26) | 4 | -17.1% | -21.4% to -16.3% | 0 | 0 | -14.4% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2024-02-01 to 2024-11-29) | 10 | -3.8% | -18.7% to +10.8% | 0 | 0 | -14.6% | 0 |
| class CHEAP, legacy tier BUY (2024-02-16 to 2024-12-20) | 28 | -4.6% | -17.2% to +12.9% | 0 | 0 | -10.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2024-09-06 to 2024-09-27) | 4 | -12.9% | -13.6% to -11.9% | 0 | 0 | -20.0% | 4 |
| class FAIR, legacy tier ACCUMULATE (2024-10-04 to 2024-10-31) | 5 | -5.2% | -13.1% to +0.6% | 0 | 0 | -16.2% | 0 |
| FY23E $1.96 (last full year, FY22) (2024-01-05 to 2024-01-26) | 4 | -17.1% | -21.4% to -16.3% | 0 | 0 | -14.4% | 4 |
| FY24E $3.62 (last full year, FY23) (2024-02-01 to 2024-12-20) | 47 | -5.2% | -18.7% to +12.9% | 0 | 0 | -13.1% | 4 |
| latest print Q3 FY23 (2024-01-05 to 2024-01-26) | 4 | -17.1% | -21.4% to -16.3% | 0 | 0 | -14.4% | 4 |
| latest print Q4 FY23 (2024-02-01 to 2024-04-26) | 13 | -12.0% | -18.7% to -5.8% | 0 | 0 | -13.3% | 0 |
| latest print Q1 FY24 (2024-05-02 to 2024-07-26) | 13 | -3.9% | -9.8% to +1.4% | 0 | 0 | -10.5% | 0 |
| latest print Q2 FY24 (2024-08-01 to 2024-10-25) | 13 | -7.8% | -13.6% to -2.2% | 0 | 0 | -17.1% | 4 |
| latest print Q3 FY24 (2024-10-31 to 2024-12-20) | 8 | +10.6% | +0.6% to +12.9% | 0 | 0 | -6.9% | 0 |
3y: none yet
1y range -21.9 9.1 excess 2y -71.4 -8.5
drawdown -33.0 -27.2

2025 and 2026 have no two-year return yet (104 dates from 2024-12-27).

# MDLZ, all years (HINDSIGHT)

## Across 2008-2026

989 dates from 2008-01-04 to 2026-12-18; 885 have a two-year return (to 2024-12-20) and 832 a three-year one (median +33.2%, 285 beat SPY). Numbers and tables:
`python3 retro/tools/all_years_summary.py MDLZ` (`--check` proves the tables below still match the archive). Hypotheses only.

- **The labels added almost nothing.** The call held on 410 of 885 dates (46%). CHEAP was right on 56% of its dates, against 55% for CHEAP on every date; RICH on 44%, against 45%; FAIR on 23%, against 46%.
  CHEAP's median return (+27.3%) is higher than RICH's (+22.2%), but both trail SPY by 4 to 6 points.
- **One label worked: a price below the panic floor (EPP).** 113 dates, median +39.2%, 98 cleared the hurdle, 85 beat SPY and the call held on 106. But 105 of them fall in 2009-2011, one episode, and only one of the
  other eight beat SPY (in 2018).
- **CHEAP depended on which EPS it used.** On an EPS below the record of the history it held on 64 of 69 dates (93%); on a record EPS on 115 of 252 (46%). The first group is mostly 2009 (48 dates) and 2021 (13), so it is
  largely the same episode again, but every CHEAP call that failed after 2009 was made on a record EPS.
- **What ranked the returns:** inside every one of the 17 scored years a lower entry price came before a higher return (which is close to arithmetic); the P/E percentile had the right sign in 16, the EPP gap in 15, Ratio B in 13 and
  the adjusted gap in 12. The composite of the five business signals had it in 6: no use here, and possibly the wrong way round.
- **The tiers did not sort.** BUY +24.4%, ACCUMULATE +26.8%, WATCHLIST +21.0%, AVOID +21.3%.
- **The anchor rule is the main lesson.** GAAP EPS of the last full year made the share look dear for seven years (2011-2017) in which it returned a median of +2% to +38% over two years, then cheap in six of the eight years 2018-2025. Spin-off
  and restructuring costs, investment gains, tax benefits and hedge results each moved it more than the business did.

How to use it: read this stock's class as weak evidence. The useful questions were whether the price is below the panic floor, and whether the EPS under a CHEAP call is a record that the company itself expects to fall.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 321 | 179 (56%) | 55% | +27.3% | -4.3 | 48% |
| FAIR | 90 | 21 (23%) | 46% | +19.3% | -6.3 | 47% |
| RICH | 474 | 210 (44%) | 45% | +22.2% | -5.8 | 43% |
| All | 885 | 410 (46%) |  | +22.7% | -5.5 | 45% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 26.56-34.97 | 2/17/33 | +3.4% | +12.2 | 0 | 5 of 52 |
| 2009 | 21.62-28.81 | 48/3/2 | +39.8% | +0.3 | 40 | 47 of 53 |
| 2010 | 27.66-32.27 | 52/0/0 | +38.6% | +13.1 | 49 | 52 of 52 |
| 2011 | 30.53-37.74 | 5/0/47 | +38.3% | +1.8 | 48 | 7 of 52 |
| 2012 | 25.26-41.87 | 0/0/51 | +33.8% | -11.0 | 26 | 25 of 51 |
| 2013 | 26.72-35.30 | 0/0/53 | +37.5% | +10.2 | 38 | 10 of 53 |
| 2014 | 32.62-39.20 | 0/0/51 | +22.7% | +9.6 | 3 | 1 of 51 |
| 2015 | 34.51-46.53 | 0/0/53 | +7.7% | -12.1 | 0 | 33 of 53 |
| 2016 | 38.02-46.10 | 0/0/52 | +2.4% | -33.6 | 0 | 52 of 52 |
| 2017 | 40.05-47.19 | 0/0/52 | +27.2% | +2.9 | 13 | 22 of 52 |
| 2018 | 37.57-45.50 | 39/1/12 | +34.4% | +14.9 | 30 | 41 of 52 |
| 2019 | 40.84-56.63 | 28/20/4 | +22.1% | -27.9 | 4 | 0 of 52 |
| 2020 | 43.32-59.68 | 40/9/4 | +20.3% | -8.8 | 4 | 27 of 53 |
| 2021 | 53.16-66.31 | 16/35/1 | +21.5% | +17.9 | 0 | 24 of 52 |
| 2022 | 54.83-68.36 | 49/0/3 | +13.4% | -21.2 | 2 | 8 of 52 |
| 2023 | 61.53-77.88 | 4/0/48 | -5.0% | -55.6 | 0 | 48 of 52 |
| 2024 | 59.39-76.54 | 38/5/8 | -7.6% | -46.3 | 0 | 8 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 255 | +24.4% | -8.5 | 38% |
| tier ACCUMULATE | 120 | +26.8% | -4.9 | 48% |
| tier WATCHLIST | 46 | +21.0% | +17.9 | 76% |
| tier AVOID | 464 | +21.3% | -4.7 | 45% |
| price below the EPP floor | 113 | +39.2% | +12.2 | 75% |
| price above the EPP floor | 772 | +20.3% | -8.0 | 41% |
| CHEAP on the highest EPS of the history | 252 | +23.5% | -8.9 | 43% |
| CHEAP on a lower EPS | 69 | +38.7% | +10.4 | 67% |
| label holds in every robustness variant | 556 | +27.0% | -1.1 | 48% |
| label changes in some variant | 329 | +19.4% | -9.3 | 40% |
