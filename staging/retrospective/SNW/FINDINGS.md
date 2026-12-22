# SNW 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "SNW"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/SNW.json`, `retro/build_snw.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/snw/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in;
"call held" is `call_check_2y`). The benchmark is SPY in dollars, as for BMW and IBE, so the excess returns mix the euro-dollar rate
into the comparison (an open question for the owner; nothing here adjusts for it). `SERIES.md` prints "$" before euro prices (the
shared table's fixed sign). Weekly dates overlap heavily: 105 dates are far fewer independent observations.

## What happened, in one paragraph

The share fell from €65.47 (2008-01-11) to the high €30s and low €40s in October 2008 to mid-2009, and ended 2009 at €55.06. The models
said CHEAP on all 105 dates. Over two years, dividends in, the 52 dates of 2008 returned -7.8% to +41.2% (median +15.0%) and the 53 of
2009 +2.5% to +46.5%. The call check held on 54 of 105: 41 of 52 in 2008 and 13 of 53 in 2009. Only 15 dates cleared the 15%/yr hurdle
(2 in 2008, 13 in 2009); 40 beat SPY, all in 2008, and none in 2009.

## Observations (hypotheses)

1. **The calls that held in 2008 held mostly by falling less than SPY.** 40 of the 52 dates beat SPY but only 2 cleared the hurdle. A
   "CHEAP" that beats a falling index and still earns about 7% a year is a weaker result than the hit count suggests.
2. **The 2009 calls paid only near the lows.** All 13 that held are dates between the Q4 2008 print and July 2009; from the Q2 2009 print
   on, none did (+2.5% to +25.8%). The class did not separate them, because it was CHEAP throughout.
3. **A median built on acquisition-depressed EPS keeps a stock cheap.** 2005's €1.68 puts multiples of 33-45x in every window. Before any
   outcome, taking 2005 (with 2004) out moved 24 classes to RICH or FAIR. Hypothesis: where a large acquisition's charges sit in an early
   year, the own-history multiple overstates what is normal. Test it elsewhere; the frozen rule stays.
4. **The scenarios sat too high.** At two years 60 dates landed nearest BASE and 45 nearest BEAR, none nearest BULL or XBULL, though BASE
   already assumed falling EPS (the Aventis share issue read as a negative buyback).
5. **The legacy tier's only move, to ACCUMULATE on the last 3 dates, came before weak returns** (+6.6% to +12.0%). Three adjacent
   weeks are no evidence.
6. The adjusted-EPS basis would have changed no class here, so this range says nothing about which EPS basis works better.

## Tables

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-24) | 52 | +15.0% | -7.8% to +41.2% | 2 | 40 | +6.7% | 41 |
| FY07E €2.95 (2008-01-04 to 2008-02-08) | 6 | +4.4% | -7.8% to +10.8% | 0 | 6 | -14.8% | 6 |
| FY08E €3.91 (2008-02-13 to 2008-02-29) | 3 | +13.1% | +7.0% to +18.9% | 0 | 3 | -7.2% | 3 |
| FY08E €3.89 (2008-03-07 to 2008-12-24) | 43 | +17.7% | -1.1% to +41.2% | 2 | 31 | +7.8% | 32 |
| latest print Q3 2007 (2008-01-04 to 2008-02-08) | 6 | +4.4% | -7.8% to +10.8% | 0 | 6 | -14.8% | 6 |
| latest print Q4 2007 (2008-02-13 to 2008-04-25) | 11 | +20.3% | +7.0% to +31.7% | 0 | 11 | +2.0% | 11 |
| latest print Q1 2008 (2008-05-02 to 2008-07-25) | 13 | +15.0% | +6.2% to +30.7% | 0 | 13 | +12.4% | 13 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | +7.9% | -1.1% to +41.2% | 1 | 10 | +7.8% | 10 |
| latest print Q3 2008 (2008-10-31 to 2008-12-24) | 9 | +21.1% | +10.8% to +40.7% | 1 | 0 | +14.8% | 1 |

3y (52 dates with one): 0 of 52 cleared, 38 beat SPY; range -14.3% to +50.7%

1y range -24.5 41.1 excess 2y -33.5 42.2

drawdown -43.0 -22.7

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-11) | 50 | +18.3% | +2.5% to +46.5% | 13 | 0 | +8.3% | 13 |
| class CHEAP, legacy tier ACCUMULATE (2009-12-18 to 2009-12-31) | 3 | +8.8% | +6.6% to +12.0% | 0 | 0 | -7.0% | 0 |
| FY08E €3.89 (2009-01-02 to 2009-02-06) | 6 | +16.9% | +14.0% to +23.1% | 0 | 0 | +8.3% | 0 |
| FY09E €2.94 (2009-02-12 to 2009-12-31) | 47 | +18.1% | +2.5% to +46.5% | 13 | 0 | +8.0% | 13 |
| latest print Q3 2008 (2009-01-02 to 2009-02-06) | 6 | +16.9% | +14.0% to +23.1% | 0 | 0 | +8.3% | 0 |
| latest print Q4 2008 (2009-02-12 to 2009-04-24) | 11 | +32.6% | +17.0% to +40.9% | 7 | 0 | +19.0% | 7 |
| latest print Q1 2009 (2009-04-30 to 2009-07-24) | 13 | +31.1% | +18.1% to +46.5% | 6 | 0 | +11.4% | 6 |
| latest print Q2 2009 (2009-07-30 to 2009-10-23) | 13 | +9.7% | +2.5% to +25.8% | 0 | 0 | +5.3% | 0 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +8.8% | +3.8% to +15.0% | 0 | 0 | -0.8% | 0 |

3y (53 dates with one): 20 of 53 cleared, 27 beat SPY; range +28.9% to +65.4%

# SNW 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 209 models of 2010-2013 were built, validated, firewalled, committed and pushed. The
limits at the top of this file apply: hypotheses only, never inputs; SPY is in dollars; weekly dates overlap heavily, and here they hold
about two independent episodes (a cheap spell to October 2012, an expensive one after).
Tables: `python3 retro/generators/snw/findings_tables.py 2010,2011,2012,2013`.

## What happened, in one paragraph

The share moved between €44.57 (2010-07-30) and the mid-50s until 2012, reached €85.13 on 2013-05-10 and ended 2013 at €77.12. The models said
CHEAP on 138 dates, FAIR on 2 and RICH on 69, 63 of them from 2012-10-26 on. The call check held on 160 of 209:

| Class | Dates | Median 2-yr return | Range | Cleared 15%/yr hurdle | Beat SPY | Call held | Median 3-yr return |
|---|---|---|---|---|---|---|---|
| CHEAP | 138 | +46.0% | +10.6% to +74.3% | 107 | 89 | 110 | +66.6% |
| FAIR | 2 | +9.9% | +6.5% to +9.9% | 0 | 0 | 2 | +46.1% |
| RICH | 69 | +22.8% | +8.0% to +64.6% | 7 | 21 | 48 | +7.7% |

## Observations (hypotheses)

1. **The class separated returns.** CHEAP's median was twice RICH's at two years and far above it at three, and the switch of October 2012 came
   within two weeks of the last run of dates to clear the hurdle; one later date did (2013-08-02). It is one switch in one stock, so it counts as one observation.
2. **RICH did not mean a loss.** All 69 RICH dates made money over two years. RICH read as "will not earn 15% a year" held; read as "will
   fall" it did not. At three years the 53 dates of 2013 returned -7.3% to +19.8%.
3. **The short RICH spells of 2011 were wrong.** All 6 (May and July) returned +53.7% to +64.6%, like the CHEAP weeks beside them. They came from a
   BASE growth of a single weak quarter (Q1 2011, -5.2%, against A/H1N1 vaccine sales a year earlier), and the pre-outcome sensitivities
   had them flip on small changes. Hypothesis: a class that changes for a few weeks on one input is noise.
4. **Early 2010 was a CHEAP call that failed.** None of the 14 CHEAP dates to 2010-04-23 held (+10.6% to +17.7%), and the models had no signal for it.
5. **The legacy tier lagged the class.** It said BUY on 14 RICH dates: the 6 of 2011 did well, the 8 of late 2012 returned +13.9% to +31.9%
   and none cleared the hurdle. AVOID (30 dates) returned a median +18.9%, no worse than ACCUMULATE's +18.6% in early 2013.
6. **2005 in the window mattered, and here it mostly helped.** Without it 67 of the 138 CHEAP dates would have been RICH or FAIR, and as
   110 of the 138 held, at least 39 of those 67 did. In 2008-2009 the same
   high median looked like a flaw (observation 3 above). The two ranges point opposite ways, so neither supports changing the rule.
7. **Landing.** 165 dates landed nearest BASE, 42 nearest BULL and 2 nearest BEAR. The BULL landings are all RICH dates, whose scenarios
   were built on falling EPS.

## Tables, 2010-2013

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2010-01-08 to 2010-01-15) | 2 | +9.9% | +6.5% to +9.9% | 0 | 0 | -7.8% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2010-01-22 to 2010-01-29) | 2 | +13.3% | +10.6% to +13.3% | 0 | 0 | -3.7% | 0 |
| class CHEAP, legacy tier BUY (2010-02-05 to 2010-12-30) | 48 | +43.2% | +10.8% to +61.7% | 27 | 30 | +14.0% | 30 |
| FY09E €2.94 (2010-01-08 to 2010-02-05) | 5 | +10.6% | +6.5% to +17.7% | 0 | 0 | -5.7% | 2 |
| FY10E €4.03 (2010-02-11 to 2010-12-30) | 47 | +43.2% | +10.8% to +61.7% | 27 | 30 | +14.0% | 30 |
| latest print Q3 2009 (2010-01-08 to 2010-02-05) | 5 | +10.6% | +6.5% to +17.7% | 0 | 0 | -5.7% | 2 |
| latest print Q4 2009 (2010-02-11 to 2010-04-23) | 11 | +12.9% | +10.8% to +16.5% | 0 | 0 | -4.2% | 0 |
| latest print Q1 2010 (2010-04-30 to 2010-07-23) | 13 | +25.5% | +20.3% to +46.3% | 4 | 7 | +9.1% | 7 |
| latest print Q2 2010 (2010-07-30 to 2010-10-22) | 13 | +52.7% | +43.2% to +61.7% | 13 | 13 | +18.8% | 13 |
| latest print Q3 2010 (2010-10-29 to 2010-12-30) | 10 | +54.9% | +43.6% to +57.4% | 10 | 10 | +24.4% | 10 |

3y (52 dates with one): 41 of 52 cleared, 52 beat SPY; range +40.2% to +98.8%.

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 46 | +63.1% | +44.0% to +74.3% | 46 | 42 | +38.2% | 46 |
| class RICH, legacy tier BUY (2011-05-06 to 2011-07-22) | 6 | +55.2% | +53.7% to +64.6% | 6 | 6 | +30.9% | 0 |
| FY10E €4.03 (2011-01-07 to 2011-02-04) | 5 | +52.6% | +48.8% to +59.0% | 5 | 5 | +24.7% | 5 |
| FY11E €4.19 (2011-02-10 to 2011-02-25) | 3 | +52.2% | +47.3% to +56.2% | 3 | 3 | +26.2% | 3 |
| FY11E €4.18 (2011-03-04 to 2011-12-30) | 44 | +63.5% | +44.0% to +74.3% | 44 | 40 | +38.5% | 38 |
| latest print Q3 2010 (2011-01-07 to 2011-02-04) | 5 | +52.6% | +48.8% to +59.0% | 5 | 5 | +24.7% | 5 |
| latest print Q4 2010 (2011-02-10 to 2011-04-21) | 11 | +63.4% | +47.3% to +72.0% | 11 | 11 | +29.2% | 11 |
| latest print Q1 2011 (2011-04-29 to 2011-07-22) | 13 | +64.6% | +53.7% to +68.3% | 13 | 13 | +30.9% | 7 |
| latest print Q2 2011 (2011-07-29 to 2011-10-28) | 14 | +63.1% | +54.6% to +74.3% | 14 | 14 | +52.6% | 14 |
| latest print Q3 2011 (2011-11-04 to 2011-12-30) | 9 | +59.6% | +44.0% to +74.1% | 9 | 5 | +48.3% | 9 |

3y (52 dates with one): 49 of 52 cleared, 38 beat SPY; range +46.6% to +103.5%.

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-10-19) | 42 | +39.5% | +23.8% to +57.0% | 34 | 17 | +32.4% | 34 |
| class RICH, legacy tier BUY (2012-10-26 to 2012-12-28) | 8 | +17.6% | +13.9% to +31.9% | 0 | 0 | +12.9% | 8 |
| class RICH, legacy tier ACCUMULATE (2012-12-14 to 2012-12-21) | 2 | +12.0% | +8.9% to +12.0% | 0 | 0 | +8.0% | 2 |
| FY11E €4.18 (2012-01-06 to 2012-02-03) | 5 | +41.4% | +39.0% to +45.7% | 5 | 2 | +38.1% | 5 |
| FY12E €4.31 (2012-02-09 to 2012-03-02) | 4 | +40.8% | +35.7% to +42.2% | 4 | 2 | +37.1% | 4 |
| FY12E €4.29 (2012-03-09 to 2012-12-28) | 43 | +36.6% | +8.9% to +57.0% | 25 | 13 | +16.8% | 35 |
| latest print Q3 2011 (2012-01-06 to 2012-02-03) | 5 | +41.4% | +39.0% to +45.7% | 5 | 2 | +38.1% | 5 |
| latest print Q4 2011 (2012-02-09 to 2012-04-20) | 11 | +39.5% | +29.4% to +44.3% | 10 | 7 | +35.6% | 10 |
| latest print Q1 2012 (2012-04-27 to 2012-07-20) | 13 | +44.7% | +30.6% to +57.0% | 12 | 8 | +32.2% | 12 |
| latest print Q2 2012 (2012-07-27 to 2012-10-19) | 13 | +33.6% | +23.8% to +41.6% | 7 | 0 | +13.8% | 7 |
| latest print Q3 2012 (2012-10-26 to 2012-12-28) | 10 | +14.6% | +8.9% to +31.9% | 0 | 0 | +12.0% | 10 |

3y (52 dates with one): 32 of 52 cleared, 29 beat SPY; range +15.8% to +93.9%.

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2013-01-04 to 2013-02-01) | 5 | +18.6% | +9.0% to +22.0% | 0 | 0 | +6.3% | 5 |
| class RICH, legacy tier WATCHLIST (2013-02-08 to 2013-12-13) | 18 | +25.7% | +14.2% to +31.2% | 0 | 10 | +15.4% | 8 |
| class RICH, legacy tier AVOID (2013-03-22 to 2013-12-31) | 30 | +18.9% | +8.0% to +35.7% | 1 | 5 | +6.2% | 25 |
| FY12E €4.29 (2013-01-04 to 2013-02-01) | 5 | +18.6% | +9.0% to +22.0% | 0 | 0 | +6.3% | 5 |
| FY13E €3.76 (2013-02-08 to 2013-03-01) | 4 | +29.1% | +27.6% to +31.2% | 0 | 0 | +9.2% | 4 |
| FY13E €3.74 (2013-03-08 to 2013-12-31) | 44 | +23.3% | +8.0% to +35.7% | 1 | 15 | +9.7% | 29 |
| latest print Q3 2012 (2013-01-04 to 2013-02-01) | 5 | +18.6% | +9.0% to +22.0% | 0 | 0 | +6.3% | 5 |
| latest print Q4 2012 (2013-02-08 to 2013-04-26) | 12 | +28.0% | +22.7% to +31.2% | 0 | 0 | +4.3% | 12 |
| latest print Q1 2013 (2013-05-03 to 2013-07-26) | 13 | +17.9% | +10.9% to +31.6% | 0 | 2 | +3.5% | 11 |
| latest print Q2 2013 (2013-08-02 to 2013-10-25) | 13 | +28.2% | +21.4% to +35.7% | 1 | 12 | +15.4% | 1 |
| latest print Q3 2013 (2013-10-31 to 2013-12-31) | 10 | +14.2% | +8.0% to +24.1% | 0 | 1 | +14.3% | 9 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -7.3% to +19.8%.

# SNW 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 209 models of 2014-2017 were built, validated, firewalled, committed and pushed. The
limits at the top of this file apply: hypotheses only, never inputs; SPY is in dollars; weekly dates overlap heavily, and with one class
throughout they hold about one independent call.
Tables: `python3 retro/generators/snw/findings_tables.py 2014,2015,2016,2017`.

## What happened, in one paragraph

The share began 2014 at €76.26, reached €99.06 on 2015-07-17 (weekly closes), fell to €67.64 on 2016-09-30 and ended 2017 at €71.85. The
models said RICH on all 209 dates. Over two years, dividends in, the dates returned -17.0% to +34.9% (median +1.8%); 82 of 209 lost money. The
call check held on 202, 2 dates cleared the 15%/yr hurdle and 6 beat SPY. Over three years the median was +14.7% (-23.3% to +39.1%), with
none clearing the hurdle or beating SPY.

## Observations (hypotheses)

1. **RICH held, and more fully than in 2012-2013.** There every RICH date still made money; here the median return is close to the dividends
   alone. It is one long call on one stock, in years when almost nothing beat SPY, so the 202 of 209 is not 202 successes.
2. **The class never moved, so it timed nothing.** Within RICH the starting price did the sorting: 13 dates below €70 returned a median
   +16.4%, 104 at €70-80 +5.4%, 73 at €80-90 -0.8% and 19 at €90 or more -4.7%. These buckets were cut afterwards and share the same few swings.
3. **All seven failures sit at local lows:** two weeks in early 2014, one after the fall of October 2014, and four in December 2017. The last
   five weeks of 2017 returned a median +29.5%. The models had come closest to their median there (54th percentile, the range's lowest).
   Hypothesis: the distance inside RICH carries more than the label. Test it on other tickers.
4. **Depressed EPS did not make RICH a false alarm.** IFRS EPS of €2.77 to €3.63 against €4.26 in 2011 lifted the multiple, a usual way for a
   P/E to mislead; here earnings did not recover enough for the price to follow. Business EPS gave the same class on every date, so this range
   cannot choose between the two.
5. **The legacy tier's only move, WATCHLIST on three dates of January 2014, came before +8.5% to +13.6%,** better than AVOID's 2014 median
   (+2.6%), but three near-adjacent weeks are no evidence.
6. **Landing.** 129 dates landed nearest BULL and 80 nearest BASE, none nearest BEAR or XBULL. The BULL prices were low because the scenarios
   apply the ten-year multiples to a low EPS base, as in 2013.

## Tables, 2014-2017

### 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-12-24) | 49 | +2.6% | -17.0% to +13.2% | 0 | 2 | +3.2% | 47 |
| class RICH, legacy tier WATCHLIST (2014-01-10 to 2014-01-31) | 3 | +12.9% | +8.5% to +13.6% | 0 | 1 | +20.8% | 2 |
| FY13E €3.74 (2014-01-03 to 2014-01-31) | 5 | +11.9% | +2.2% to +13.6% | 0 | 1 | +19.3% | 4 |
| FY14E €2.81 (2014-02-07 to 2014-02-28) | 4 | +5.3% | +1.7% to +9.4% | 0 | 1 | +19.4% | 3 |
| FY14E €2.78 (2014-03-07 to 2014-12-24) | 43 | +1.6% | -17.0% to +13.2% | 0 | 1 | +1.1% | 42 |
| latest print Q3 2013 (2014-01-03 to 2014-01-31) | 5 | +11.9% | +2.2% to +13.6% | 0 | 1 | +19.3% | 4 |
| latest print Q4 2013 (2014-02-07 to 2014-04-25) | 12 | +5.3% | -1.5% to +13.1% | 0 | 1 | +15.2% | 11 |
| latest print Q1 2014 (2014-04-30 to 2014-07-25) | 13 | -1.2% | -6.0% to +8.3% | 0 | 0 | +4.6% | 13 |
| latest print Q2 2014 (2014-08-01 to 2014-10-24) | 13 | -9.9% | -17.0% to +4.0% | 0 | 0 | -9.8% | 13 |
| latest print Q3 2014 (2014-10-29 to 2014-12-24) | 9 | +7.5% | +3.9% to +13.2% | 0 | 1 | -3.1% | 8 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +2.5% to +28.8%

1y range 1.1 36.5 excess 2y -29.6 2.6

drawdown -33.2 -25.8

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-30) | 53 | -0.8% | -10.9% to +11.2% | 0 | 0 | -12.9% | 53 |
| FY14E €2.78 (2015-01-02 to 2015-01-30) | 5 | +3.3% | -3.5% to +11.2% | 0 | 0 | -9.0% | 5 |
| FY15E €3.34 (2015-02-06 to 2015-03-06) | 5 | -1.2% | -4.2% to +0.7% | 0 | 0 | -16.1% | 5 |
| FY15E €3.3 (2015-03-13 to 2015-12-30) | 43 | -0.8% | -10.9% to +8.9% | 0 | 0 | -11.9% | 43 |
| latest print Q3 2014 (2015-01-02 to 2015-01-30) | 5 | +3.3% | -3.5% to +11.2% | 0 | 0 | -9.0% | 5 |
| latest print Q4 2014 (2015-02-06 to 2015-04-24) | 12 | -2.7% | -8.5% to +0.7% | 0 | 0 | -17.9% | 12 |
| latest print Q1 2015 (2015-04-30 to 2015-07-24) | 13 | +1.8% | -10.6% to +8.9% | 0 | 0 | -15.6% | 13 |
| latest print Q2 2015 (2015-07-31 to 2015-10-23) | 13 | -0.5% | -10.9% to +7.1% | 0 | 0 | -9.5% | 13 |
| latest print Q3 2015 (2015-10-30 to 2015-12-30) | 10 | -0.8% | -4.7% to +4.0% | 0 | 0 | +2.7% | 10 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -23.3% to +13.9%

1y range -23.2 9.4 excess 2y -37.1 -2.2

drawdown -33.2 -19.5

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +5.8% | -9.3% to +22.0% | 0 | 0 | +4.0% | 52 |
| FY15E €3.3 (2016-01-08 to 2016-02-05) | 5 | +4.5% | +0.7% to +10.6% | 0 | 0 | +9.5% | 5 |
| FY16E €3.28 (2016-02-10 to 2016-03-04) | 4 | -0.2% | -4.3% to +0.8% | 0 | 0 | +15.0% | 4 |
| FY16E €3.25 (2016-03-11 to 2016-12-30) | 43 | +8.1% | -9.3% to +22.0% | 0 | 0 | +2.7% | 43 |
| latest print Q3 2015 (2016-01-08 to 2016-02-05) | 5 | +4.5% | +0.7% to +10.6% | 0 | 0 | +9.5% | 5 |
| latest print Q4 2015 (2016-02-10 to 2016-04-22) | 11 | -3.1% | -9.3% to +1.9% | 0 | 0 | +10.8% | 11 |
| latest print Q1 2016 (2016-04-29 to 2016-07-22) | 13 | +1.8% | -2.8% to +10.1% | 0 | 0 | +6.4% | 13 |
| latest print Q2 2016 (2016-07-29 to 2016-10-21) | 13 | +16.4% | +5.8% to +22.0% | 0 | 0 | +3.8% | 13 |
| latest print Q3 2016 (2016-10-28 to 2016-12-30) | 10 | +13.2% | +5.6% to +17.0% | 0 | 0 | -5.7% | 10 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +4.2% to +39.1%

1y range -2.7 32.5 excess 2y -52.6 -3.4

drawdown -32.0 -22.8

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +1.7% | -11.8% to +34.9% | 2 | 3 | -8.6% | 48 |
| FY16E €3.25 (2017-01-06 to 2017-02-03) | 5 | +6.1% | +2.6% to +7.6% | 0 | 0 | -5.6% | 5 |
| FY17E €3.66 (2017-02-09 to 2017-03-03) | 4 | -0.3% | -4.3% to +1.3% | 0 | 0 | -10.7% | 4 |
| FY17E €3.63 (2017-03-10 to 2017-12-29) | 43 | +0.9% | -11.8% to +34.9% | 2 | 3 | -8.9% | 39 |
| latest print Q3 2016 (2017-01-06 to 2017-02-03) | 5 | +6.1% | +2.6% to +7.6% | 0 | 0 | -5.6% | 5 |
| latest print Q4 2016 (2017-02-09 to 2017-04-21) | 11 | -0.2% | -4.6% to +3.5% | 0 | 0 | -12.0% | 11 |
| latest print Q1 2017 (2017-04-28 to 2017-07-28) | 14 | -4.7% | -11.8% to +0.6% | 0 | 0 | -12.9% | 14 |
| latest print Q2 2017 (2017-08-01 to 2017-10-27) | 13 | +5.2% | -0.9% to +8.8% | 0 | 0 | -7.8% | 13 |
| latest print Q3 2017 (2017-11-03 to 2017-12-29) | 9 | +21.1% | +10.9% to +34.9% | 2 | 3 | +3.6% | 5 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +1.1% to +33.5%

1y range -24.8 10.7 excess 2y -36.6 9.9

drawdown -32.0 -15.0

# SNW 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 209 models of 2018-2021 were built, validated, firewalled, committed and pushed. The
limits at the top of this file apply: hypotheses only, never inputs; SPY is in dollars; weekly dates overlap heavily.
Tables: `python3 retro/generators/snw/findings_tables.py 2018,2019,2020,2021`.

## What happened, in one paragraph

The share began 2018 at €74.36, fell to €63.40 on 2018-03-02 (weekly closes), reached €94.12 on 2020-06-19 and ended 2021 at €88.58. The models
said RICH on 161 dates and CHEAP on the 48 from 2021-02-05. Over two years, dividends in, the dates returned -0.9% to +53.1% (median +19.8%); 2 of
209 lost money, 29 cleared the 15%/yr hurdle and 96 beat SPY. The call check held on 158: 110 of 161 RICH and 48 of 48 CHEAP.

## Observations (hypotheses)

1. **The two classes did equally well.** RICH returned a median +19.8% and CHEAP +20.2% over two years; over three years RICH was ahead (+28.5%
   against +21.0%). The class did not sort returns here.
2. **48 of 48 for CHEAP is not evidence for the FY2020 reading.** Only 3 of the 48 cleared the hurdle. The check needs far less than the BASE
   price of about €241 on 2021-02-05, and all 48 dates landed nearest BEAR. The four RICH dates just before the switch returned +20.0% to
   +25.2%, and all 52 dates of 2021 beat SPY, so the check credits the year, not the label. The €9.77 anchor promised a price that never came near.
3. **RICH failed on the lows, again.** 39 of its 51 failures are January to October 2018: below €70 the 22 dates returned a median +43.0%
   and none held. From €70 to €80 the median was +23.1%, from €80 to €90 +11.0% and at €90 or more +6.8%. As in 2014-2017 the starting price
   sorted returns inside one class; the buckets were cut afterwards and share a few swings.
4. **FY2019's impaired EPS did not make RICH more right.** On €2.31-2.33 the share read 33-41x, yet the median was +17.8%, close to the whole
   range. FY2018's €3.44 would have given RICH too, so the class cannot choose between them.
5. **A single near one-off test can decide a year of labels.** The same share at the same price turned from RICH to CHEAP in one week because a
   sale gain stood as the last full year's EPS. Hypothesis for the live model: when the anchor year passes the one-off test only narrowly, flag the class
   as low-confidence. Test it on other tickers; it is not a rule here.

## Tables, 2018-2021

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +29.6% | +5.8% to +53.1% | 23 | 39 | +17.7% | 13 |
| FY17E €3.63 (2018-01-05 to 2018-02-02) | 5 | +33.0% | +29.6% to +34.7% | 3 | 5 | +8.3% | 0 |
| FY18E €3.02 (2018-02-08 to 2018-03-02) | 4 | +52.9% | +44.6% to +53.1% | 4 | 4 | +24.7% | 0 |
| FY18E €2.99 (2018-03-09 to 2018-12-28) | 43 | +25.7% | +5.8% to +52.7% | 16 | 30 | +17.7% | 13 |
| latest print Q3 2017 (2018-01-05 to 2018-02-02) | 5 | +33.0% | +29.6% to +34.7% | 3 | 5 | +8.3% | 0 |
| latest print Q4 2017 (2018-02-08 to 2018-04-20) | 11 | +37.6% | +22.7% to +53.1% | 7 | 11 | +24.3% | 0 |
| latest print Q1 2018 (2018-04-27 to 2018-07-27) | 14 | +42.7% | +27.9% to +52.7% | 13 | 14 | +24.3% | 0 |
| latest print Q2 2018 (2018-08-01 to 2018-10-26) | 13 | +23.6% | +17.8% to +26.5% | 0 | 9 | +16.7% | 4 |
| latest print Q3 2018 (2018-11-01 to 2018-12-28) | 9 | +13.6% | +5.8% to +16.3% | 0 | 0 | +10.3% | 9 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +16.9% to +48.4%

1y range 3.9 27.7 excess 2y -47.3 40.9

drawdown -23.4 -9.9

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +15.6% | +2.6% to +30.6% | 0 | 0 | +9.6% | 52 |
| FY18E €2.99 (2019-01-04 to 2019-02-01) | 5 | +15.3% | +12.0% to +20.5% | 0 | 0 | +16.4% | 5 |
| FY19E €3.46 (2019-02-08 to 2019-03-08) | 5 | +12.7% | +10.2% to +15.6% | 0 | 0 | +13.6% | 5 |
| FY19E €3.44 (2019-03-15 to 2019-12-27) | 42 | +18.1% | +2.6% to +30.6% | 0 | 0 | +8.1% | 42 |
| latest print Q3 2018 (2019-01-04 to 2019-02-01) | 5 | +15.3% | +12.0% to +20.5% | 0 | 0 | +16.4% | 5 |
| latest print Q4 2018 (2019-02-08 to 2019-04-18) | 11 | +13.7% | +10.2% to +25.2% | 0 | 0 | +12.6% | 11 |
| latest print Q1 2019 (2019-04-26 to 2019-07-26) | 14 | +24.9% | +18.1% to +30.6% | 0 | 0 | +11.4% | 14 |
| latest print Q2 2019 (2019-07-30 to 2019-10-25) | 13 | +11.0% | +4.0% to +26.6% | 0 | 0 | +3.2% | 13 |
| latest print Q3 2019 (2019-11-01 to 2019-12-27) | 9 | +8.8% | +2.6% to +16.1% | 0 | 0 | +0.2% | 9 |

3y (52 dates with one): 2 of 52 cleared, 9 beat SPY; range +3.0% to +54.5%

1y range -10.3 32.8 excess 2y -49.7 -19.7

drawdown -23.4 -23.4

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 53 | +15.1% | -0.9% to +36.2% | 3 | 5 | +4.0% | 45 |
| FY19E €3.44 (2020-01-03 to 2020-01-31) | 5 | +6.5% | +2.7% to +15.7% | 0 | 0 | -6.6% | 5 |
| FY20E €2.33 (2020-02-07 to 2020-02-28) | 4 | +6.8% | +5.5% to +18.9% | 0 | 0 | -6.6% | 4 |
| FY20E €2.31 (2020-03-06 to 2020-12-31) | 44 | +17.6% | -0.9% to +36.2% | 3 | 5 | +6.5% | 36 |
| latest print Q3 2019 (2020-01-03 to 2020-01-31) | 5 | +6.5% | +2.7% to +15.7% | 0 | 0 | -6.6% | 5 |
| latest print Q4 2019 (2020-02-07 to 2020-04-17) | 11 | +23.5% | +5.5% to +36.2% | 3 | 0 | +3.4% | 8 |
| latest print Q1 2020 (2020-04-24 to 2020-07-24) | 14 | +18.5% | +7.6% to +26.0% | 0 | 0 | +1.4% | 14 |
| latest print Q2 2020 (2020-07-30 to 2020-10-23) | 13 | +2.9% | -0.9% to +19.7% | 0 | 0 | +6.6% | 13 |
| latest print Q3 2020 (2020-10-30 to 2020-12-31) | 10 | +19.8% | +4.2% to +25.1% | 0 | 5 | +16.0% | 5 |

3y (53 dates with one): 0 of 53 cleared, 3 beat SPY; range +4.2% to +41.1%

1y range -14.1 17.6 excess 2y -64.3 18.1

drawdown -26.7 -15.1

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-01-29) | 4 | +24.6% | +20.0% to +25.2% | 0 | 4 | +16.5% | 0 |
| class CHEAP, legacy tier BUY (2021-02-05 to 2021-12-31) | 48 | +20.2% | +2.8% to +35.2% | 3 | 48 | +7.6% | 48 |
| FY20E €2.31 (2021-01-08 to 2021-01-29) | 4 | +24.6% | +20.0% to +25.2% | 0 | 4 | +16.5% | 0 |
| FY21E €9.82 (2021-02-05 to 2021-02-26) | 4 | +24.8% | +15.2% to +27.9% | 0 | 4 | +18.9% | 4 |
| FY21E €9.77 (2021-03-05 to 2021-12-31) | 44 | +19.6% | +2.8% to +35.2% | 3 | 44 | +7.4% | 44 |
| latest print Q3 2020 (2021-01-08 to 2021-01-29) | 4 | +24.6% | +20.0% to +25.2% | 0 | 4 | +16.5% | 0 |
| latest print Q4 2020 (2021-02-05 to 2021-04-23) | 12 | +24.8% | +15.2% to +28.9% | 0 | 12 | +14.4% | 12 |
| latest print Q1 2021 (2021-04-29 to 2021-07-23) | 13 | +19.0% | +15.1% to +23.4% | 0 | 13 | +3.9% | 13 |
| latest print Q2 2021 (2021-07-30 to 2021-10-22) | 13 | +24.9% | +16.2% to +35.2% | 3 | 13 | +11.7% | 13 |
| latest print Q3 2021 (2021-10-29 to 2021-12-31) | 10 | +9.5% | +2.8% to +11.2% | 0 | 10 | +9.5% | 10 |

3y (52 dates with one): 0 of 52 cleared, 6 beat SPY; range +13.3% to +42.7%

1y range -5.8 28.1 excess 2y 4.6 33.8

drawdown -26.7 -26.7

# SNW 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 259 models of 2022-2026 were built, reviewed, validated, firewalled, committed and pushed. The
limits at the top of this file apply: hypotheses only, never inputs; SPY is in dollars; weekly dates overlap heavily.
Tables: `python3 retro/generators/snw/findings_tables.py 2022,2023,2024,2025,2026`. Only the 155 dates to 2024-12-20 have a two-year outcome
and 207 (to 2025-12-19) a one-year one; the other 104 have no call check yet, and 2026 has nothing to score beyond six months.

## What happened, in one paragraph

The share began 2022 at €88.60, touched €78.40 on 2022-09-30 (weekly closes), peaked at €109.62 on 2025-03-07, fell to €70.81 on 2026-10-02 and was
back at €96.92 on 2026-12-18. The models said CHEAP on 91 dates, FAIR on 105 and RICH on 63. Over two years, dividends in, the 155 scored dates
returned -22.5% to +40.6% (median +0.2%); 81 made money, 7 cleared the 15%/yr hurdle and 4 beat SPY. The call check held on 45 of 155:

| Class | Dates scored | Median 2-yr return | Range | Cleared 15%/yr hurdle | Beat SPY | Call held | Median 1-yr return (dates) |
|---|---|---|---|---|---|---|---|
| CHEAP | 84 | +9.7% | -15.3% to +40.6% | 7 | 4 | 10 | +4.4% (86) |
| FAIR | 42 | +0.7% | -17.9% to +16.8% | 0 | 0 | 6 | -2.2% (71) |
| RICH | 29 | -10.0% | -22.5% to -2.1% | 0 | 0 | 29 | -8.0% (50) |

## Observations (hypotheses)

1. **The classes ranked returns in the right order, but CHEAP was still wrong.** CHEAP beat FAIR and FAIR beat RICH at one and two years. Yet 74 of the 84
   CHEAP calls failed: the share was cheap against its own history and neither earned 15% a year nor kept up with SPY.
2. **RICH was the useful label.** All 29 scored RICH dates lost money over two years, dividends in. They are two spells (three weeks of April 2022, and April to
   October 2024), so they count as two observations at most, and in 2012-2013 and 2018 the same label came before gains.
3. **CHEAP on a rising EPS anchor aged badly.** In the long CHEAP run the 37 dates to 2023-04-21 returned a median +23.1% and the 40 from 2023-04-28 -2.6%, none
   of which held. The later dates stood on FY2022's €6.66, which includes the reversal of an impairment, and earnings then fell to €4.31.
4. **BUY did worse than ACCUMULATE.** BUY's 52 dates returned a median -0.1% and ACCUMULATE's 29 +25.0%. BUY appeared mostly after the €6.66 anchor came in, so the
   stronger tier followed the accounting, not the price. With 2021 this is the second time an EPS lifted by one-off items made the strongest call.
   Hypothesis for the live model: treat a CHEAP that begins with a one-off-lifted anchor as low-confidence. Test it on other tickers.
5. **The starting price sorted returns again.** Below €85 the 12 scored dates returned +17.6% to +40.6%; from €95 the 60 dates had a median of -5.7%. The
   buckets were cut afterwards and share the same few swings, as in 2014-2021.
6. **Landing.** 134 dates landed nearest BASE and 21 nearest BEAR, all 21 of them CHEAP; none reached BULL or XBULL, whose growth still rests on FY2020's gain.
7. **2025-2026 is open.** At one year the 21 scored RICH dates of 2025 returned a median -12.7% and the 28 FAIR dates -6.1%. The low of autumn 2026 was called FAIR, then
   CHEAP on 4 dates (2026-09-25 to 2026-10-16), before the rise to December; three months of price are not a result.

## Tables, 2022-2024 (2025 and 2026 have no two-year outcome yet)

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-01-28) | 4 | +13.8% | +5.6% to +13.9% | 0 | 2 | +5.1% | 2 |
| class FAIR, legacy tier WATCHLIST (2022-02-04 to 2022-08-05) | 22 | +0.9% | -5.7% to +6.1% | 0 | 0 | -5.4% | 3 |
| class CHEAP, legacy tier WATCHLIST (2022-03-04 to 2022-06-17) | 2 | +7.3% | +0.9% to +7.3% | 0 | 0 | +8.5% | 0 |
| class RICH, legacy tier AVOID (2022-04-08 to 2022-04-22) | 3 | -9.0% | -9.6% to -5.7% | 0 | 0 | -8.3% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2022-08-12 to 2022-12-30) | 21 | +25.4% | +8.9% to +40.6% | 7 | 1 | +12.3% | 7 |
| FY21E €9.77 (2022-01-07 to 2022-01-28) | 4 | +13.8% | +5.6% to +13.9% | 0 | 2 | +5.1% | 2 |
| FY22E €4.97 (2022-02-04 to 2022-02-18) | 3 | +0.9% | +0.1% to +5.2% | 0 | 0 | +2.5% | 1 |
| FY22E €4.95 (2022-02-25 to 2022-12-30) | 45 | +6.1% | -9.6% to +40.6% | 7 | 1 | +2.2% | 12 |
| latest print Q3 2021 (2022-01-07 to 2022-01-28) | 4 | +13.8% | +5.6% to +13.9% | 0 | 2 | +5.1% | 2 |
| latest print Q4 2021 (2022-02-04 to 2022-04-22) | 12 | +2.3% | -9.6% to +7.3% | 0 | 0 | +1.8% | 6 |
| latest print Q1 2022 (2022-04-29 to 2022-07-22) | 13 | -0.4% | -5.7% to +3.6% | 0 | 0 | -7.1% | 0 |
| latest print Q2 2022 (2022-07-29 to 2022-10-21) | 13 | +33.5% | +4.2% to +40.6% | 7 | 1 | +12.9% | 7 |
| latest print Q3 2022 (2022-10-28 to 2022-12-30) | 10 | +14.8% | +8.9% to +25.4% | 0 | 0 | +6.4% | 0 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -6.2% to +37.3%

1y range -2.9 34.1 excess 2y -51.8 10.7

drawdown -26.7 -22.2

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2023-01-06 to 2023-10-13) | 8 | +21.3% | -11.2% to +31.3% | 0 | 0 | +4.4% | 0 |
| class CHEAP, legacy tier BUY (2023-02-24 to 2023-12-29) | 44 | -0.1% | -15.3% to +30.4% | 0 | 0 | -0.9% | 0 |
| FY22E €4.95 (2023-01-06 to 2023-01-27) | 4 | +17.0% | +11.9% to +21.3% | 0 | 0 | +2.9% | 0 |
| FY23E €5.37 (2023-02-03 to 2023-02-17) | 3 | +25.3% | +25.0% to +31.3% | 0 | 0 | +6.1% | 0 |
| FY23E €6.66 (2023-02-24 to 2023-12-29) | 45 | -0.3% | -15.3% to +30.4% | 0 | 0 | -1.6% | 0 |
| latest print Q3 2022 (2023-01-06 to 2023-01-27) | 4 | +17.0% | +11.9% to +21.3% | 0 | 0 | +2.9% | 0 |
| latest print Q4 2022 (2023-02-03 to 2023-04-21) | 12 | +25.0% | -4.7% to +31.3% | 0 | 0 | +6.0% | 0 |
| latest print Q1 2023 (2023-04-28 to 2023-07-21) | 13 | -1.5% | -8.8% to +4.7% | 0 | 0 | -1.8% | 0 |
| latest print Q2 2023 (2023-07-28 to 2023-10-20) | 13 | -8.3% | -15.3% to -1.9% | 0 | 0 | -6.2% | 0 |
| latest print Q3 2023 (2023-10-27 to 2023-12-29) | 10 | +9.9% | -0.1% to +17.6% | 0 | 0 | +5.8% | 0 |

3y (51 dates with one): 0 of 52 cleared, 0 beat SPY; range -20.2% to +30.8%

1y range -12.1 27.5 excess 2y -73.9 -17.0

drawdown -29.3 -21.7

### 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-01-26) | 4 | -4.9% | -7.8% to -4.9% | 0 | 0 | -3.7% | 0 |
| class FAIR, legacy tier WATCHLIST (2024-02-02 to 2024-12-20) | 20 | +0.6% | -17.9% to +16.8% | 0 | 0 | -3.6% | 3 |
| class RICH, legacy tier AVOID (2024-04-26 to 2024-10-18) | 25 | -13.2% | -22.5% to -3.8% | 0 | 0 | -16.2% | 25 |
| class RICH, legacy tier WATCHLIST (2024-06-14 to 2024-06-14) | 1 | -2.1% | -2.1% to -2.1% | 0 | 0 | -5.6% | 1 |
| class CHEAP, legacy tier WATCHLIST (2024-12-13 to 2024-12-13) | 1 | +19.3% | +19.3% to +19.3% | 0 | 1 | -11.6% | 1 |
| FY23E €6.66 (2024-01-05 to 2024-01-26) | 4 | -4.9% | -7.8% to -4.9% | 0 | 0 | -3.7% | 0 |
| FY24E €4.31 (2024-02-02 to 2024-02-16) | 3 | +0.6% | -1.6% to +1.7% | 0 | 0 | +1.4% | 0 |
| FY24E €4.3 (2024-02-23 to 2024-12-20) | 44 | -6.2% | -22.5% to +19.3% | 0 | 1 | -12.5% | 30 |
| latest print Q3 2023 (2024-01-05 to 2024-01-26) | 4 | -4.9% | -7.8% to -4.9% | 0 | 0 | -3.7% | 0 |
| latest print Q4 2023 (2024-02-02 to 2024-04-19) | 12 | +0.6% | -4.7% to +3.3% | 0 | 0 | -2.8% | 0 |
| latest print Q1 2024 (2024-04-26 to 2024-07-19) | 13 | -7.2% | -10.7% to -2.1% | 0 | 0 | -8.7% | 13 |
| latest print Q2 2024 (2024-07-26 to 2024-10-18) | 13 | -19.4% | -22.5% to -13.2% | 0 | 0 | -21.1% | 13 |
| latest print Q3 2024 (2024-10-25 to 2024-12-20) | 9 | +4.7% | -17.9% to +19.3% | 0 | 1 | -15.0% | 4 |
3y: none yet

1y range -20.2 29.3 excess 2y -64.6 0.1

drawdown -36.2 -29.3

