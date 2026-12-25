# BAX 2008-2009: hindsight findings (labels, never inputs)

Everything here comes from `outcome.json`, written only after the models, the README section and the firewall result were committed and pushed. These are hypotheses about the method:
no fact sheet, builder, engine or rule may use them. Tables: `python3 retro/generators/bax/findings_tables.py 2008,2009`. All 105 dates have 1-, 2- and 3-year outcomes. Returns
include dividends. The hurdle of 15% a year is +32.2% over two years. "Call held" means that a CHEAP date cleared the hurdle or beat SPY.

**Summary.** 13 of the 96 CHEAP calls held over two years, all from 2008-01-25 to 2008-04-18, and all by beating SPY. No date of either year cleared the hurdle. No date after 2008-04-18 beat SPY.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2008-01-04 to 2008-09-12) | 7 | -33.6% | -35.3% to +4.5% | 0 | 1 | -23.9% | 0 |
| class RICH, legacy tier WATCHLIST (2008-01-11 to 2008-01-18) | 2 | +0.6% | -4.5% to +0.6% | 0 | 2 | -14.1% | 0 |
| class CHEAP, legacy tier BUY (2008-01-25 to 2008-12-26) | 37 | -3.8% | -31.7% to +6.4% | 0 | 13 | -9.7% | 13 |
| class CHEAP, legacy tier ACCUMULATE (2008-07-11 to 2008-10-03) | 6 | -29.4% | -32.3% to -24.8% | 0 | 0 | -22.2% | 0 |
| latest print Q3 FY07 (2008-01-04 to 2008-01-18) | 3 | +0.6% | -4.5% to +4.5% | 0 | 3 | -14.1% | 0 |
| latest print Q4 FY07 (2008-01-25 to 2008-04-11) | 12 | +0.2% | -3.8% to +6.4% | 0 | 12 | -8.2% | 12 |
| latest print Q1 FY08 (2008-04-18 to 2008-07-11) | 13 | -29.1% | -31.7% to -0.2% | 0 | 1 | -10.5% | 1 |
| latest print Q2 FY08 (2008-07-18 to 2008-10-10) | 13 | -32.1% | -35.3% to -8.4% | 0 | 0 | -22.6% | 0 |
| latest print Q3 FY08 (2008-10-17 to 2008-12-26) | 11 | -2.6% | -14.5% to +4.7% | 0 | 0 | -6.8% | 0 |

3y (52 dates with one): 0 of 52 cleared, 4 beat SPY; range -24.6% to +7.8%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +3.9% | -15.7% to +26.7% | 0 | 0 | -4.8% | 0 |
| latest print Q3 FY08 (2009-01-02 to 2009-01-16) | 3 | -4.3% | -4.3% to -4.0% | 0 | 0 | -9.4% | 0 |
| latest print Q4 FY08 (2009-01-23 to 2009-04-09) | 12 | +7.4% | -15.7% to +15.6% | 0 | 0 | -5.2% | 0 |
| latest print Q1 FY09 (2009-04-17 to 2009-07-10) | 13 | +20.0% | +10.4% to +26.7% | 0 | 0 | -2.3% | 0 |
| latest print Q2 FY09 (2009-07-17 to 2009-10-09) | 13 | +0.7% | -4.1% to +17.4% | 0 | 0 | -6.2% | 0 |
| latest print Q3 FY09 (2009-10-16 to 2009-12-31) | 12 | -2.8% | -12.3% to +6.5% | 0 | 0 | -1.6% | 0 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -3.8% to +31.4%

## What the labels suggest (hypotheses only)

- **The calls that held made almost nothing.** The 13 returned -3.8% to +6.4% over two years, and beat SPY by 6.0 to 15.6 points because SPY fell further.
- **One break decided 2008.** The two-year return drops from -0.2% (2008-04-18) to -17.1% (2008-04-25), when the two-year window starts to end after the price fell in late April 2010.
  The 25 dates from 2008-04-25 to 2008-10-10 returned -35.3% to -8.4%.
- **A price below the floor was not enough.** All 54 dates below the EPP floor (2008-11-21 on) missed the hurdle and trailed SPY; their median was +4.6%. The floor of 16 times earnings is a level
  of 1998-2007, and the share stood at 13-16 times for most of 2009.
- **The model's confidence did not help the call, but it did rank returns.** The 34 dates with an adjusted gap of 1.0 or more returned a median of +9.1% and none held. The 32 CHEAP dates with a gap under 0.5 returned
  -21.5%, and they hold all 13 calls that were right, because SPY was the easier test in early 2008.
- **FAIR and RICH were no worse guides than CHEAP.** Six of the seven FAIR dates returned -35.3% to -31.6%, and the two RICH dates about zero. FAIR came within a few points of price of CHEAP all
  through July to October 2008.
- **The company met its ranges and the share still lagged.** The EPS range rose at every release of the two years, while the multiple fell from 21 to 15 times.
- **Scenario landing:** BEAR on 89 dates and BASE on 16; none reached BULL.
- One stock over two years tests when, not which. "A steady grower called CHEAP against a ten-year multiple trails a market rebound" is a hypothesis to test on other tickers, not a rule.

# BAX 2010-2013: hindsight findings (labels, never inputs)

Written the same way, after the 209 models, the README part and the firewall result were committed and pushed. Tables: `python3 retro/generators/bax/findings_tables.py 2010,2011,2012,2013`.
All 209 dates have 1-, 2- and 3-year outcomes. Horizons that end after 2015-07-01 carry the factor Yahoo books on that day (1841:1000), so the shares handed out then count at that factor.

**Summary.** 88 of the 206 CHEAP calls held over two years: 71 cleared the hurdle and 57 beat SPY. They lie between 2010-04-30 and 2012-08-31. No CHEAP date after 2012-08-31 held. Both RICH calls (2013-05-17 and 07-12)
held. The median date returned +26.3% over two years and trailed SPY by 10.1 points.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +29.0% | -12.7% to +44.0% | 19 | 31 | +13.5% | 33 |
| latest print Q3 FY09 (2010-01-08 to 2010-01-22) | 3 | -11.1% | -12.7% to -6.2% | 0 | 0 | -8.1% | 0 |
| latest print Q4 FY09 (2010-01-29 to 2010-04-16) | 12 | +5.1% | -4.2% to +6.9% | 0 | 0 | -4.5% | 0 |
| latest print Q1 FY10 (2010-04-23 to 2010-07-16) | 13 | +28.5% | +14.8% to +35.4% | 3 | 8 | +30.5% | 9 |
| latest print Q2 FY10 (2010-07-23 to 2010-10-15) | 13 | +35.6% | +30.5% to +44.0% | 9 | 12 | +21.9% | 13 |
| latest print Q3 FY10 (2010-10-22 to 2010-12-31) | 11 | +34.9% | +25.4% to +39.8% | 7 | 11 | +12.0% | 11 |

3y (52 dates with one): 22 of 52 cleared, 23 beat SPY; range +15.4% to +89.9%

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | +33.9% | +21.6% to +48.8% | 30 | 18 | +18.0% | 33 |
| latest print Q3 FY10 (2011-01-07 to 2011-01-21) | 3 | +41.2% | +40.9% to +44.4% | 3 | 3 | +18.0% | 3 |
| latest print Q4 FY10 (2011-01-28 to 2011-04-15) | 12 | +38.7% | +33.4% to +46.6% | 12 | 12 | +14.9% | 12 |
| latest print Q1 FY11 (2011-04-21 to 2011-07-15) | 13 | +26.0% | +21.6% to +29.2% | 0 | 3 | +8.6% | 3 |
| latest print Q2 FY11 (2011-07-22 to 2011-10-14) | 13 | +34.4% | +22.5% to +44.3% | 8 | 0 | +25.0% | 8 |
| latest print Q3 FY11 (2011-10-21 to 2011-12-30) | 11 | +41.5% | +25.1% to +48.8% | 7 | 0 | +37.2% | 7 |

3y (52 dates with one): 8 of 52 cleared, 3 beat SPY; range +31.0% to +63.0%

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +30.0% | +10.9% to +56.1% | 22 | 8 | +19.9% | 22 |
| latest print Q3 FY11 (2012-01-06 to 2012-01-20) | 3 | +43.5% | +39.4% to +45.4% | 3 | 0 | +35.3% | 3 |
| latest print Q4 FY11 (2012-01-27 to 2012-04-13) | 12 | +26.6% | +17.3% to +30.3% | 0 | 0 | +19.9% | 0 |
| latest print Q1 FY12 (2012-04-20 to 2012-07-13) | 13 | +47.5% | +37.9% to +56.1% | 13 | 8 | +32.0% | 13 |
| latest print Q2 FY12 (2012-07-20 to 2012-10-12) | 13 | +32.1% | +23.8% to +42.9% | 6 | 0 | +19.7% | 6 |
| latest print Q3 FY12 (2012-10-19 to 2012-12-28) | 11 | +15.9% | +10.9% to +20.6% | 0 | 0 | +10.1% | 0 |

3y (52 dates with one): 1 of 52 cleared, 0 beat SPY; range +8.1% to +52.9%

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-12-31) | 49 | +5.8% | -2.3% to +13.3% | 0 | 0 | +2.3% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2013-01-11 to 2013-01-11) | 1 | +10.7% | +10.7% to +10.7% | 0 | 0 | +4.9% | 0 |
| class RICH, legacy tier BUY (2013-05-17 to 2013-07-12) | 2 | +1.1% | +0.6% to +1.1% | 0 | 0 | -1.3% | 2 |
| class FAIR, legacy tier BUY (2013-05-24 to 2013-05-24) | 1 | -0.1% | -0.1% to -0.1% | 0 | 0 | +0.5% | 0 |
| latest print Q3 FY12 (2013-01-04 to 2013-01-18) | 3 | +12.9% | +10.7% to +13.3% | 0 | 0 | +5.7% | 0 |
| latest print Q4 FY12 (2013-01-25 to 2013-04-12) | 12 | +6.1% | -0.1% to +10.9% | 0 | 0 | +5.1% | 0 |
| latest print Q1 FY13 (2013-04-19 to 2013-07-12) | 13 | +4.1% | -1.3% to +9.7% | 0 | 0 | +2.0% | 2 |
| latest print Q2 FY13 (2013-07-19 to 2013-10-11) | 13 | +0.8% | -2.3% to +11.6% | 0 | 0 | -0.4% | 0 |
| latest print Q3 FY13 (2013-10-18 to 2013-12-31) | 12 | +6.9% | +0.4% to +13.1% | 0 | 0 | +2.7% | 0 |

3y (53 dates with one): 0 of 53 cleared, 10 beat SPY; range +2.9% to +45.4%

## What the labels suggest for 2010-2013 (hypotheses only)

- **The fall of April 2010 made the entry.** On 2010-04-22 the EPS range was cut by $0.28 and the price fell to the 40s; the 15 dates up to 2010-04-16 held no call, and 33 of the 37 dates after it in 2010 did.
- **This time the EPP floor sorted the dates.** 110 CHEAP dates below the floor returned a median of +34.1% and 78 held; 96 at or above it returned +10.9% and 10 held. In 2008-2009 it did not: all 54 dates below it failed. The two
  ranges together do not support a rule.
- **A larger adjusted gap was not a better call.** The CHEAP dates with a gap of 1.0 or more returned +24.8% (12 of 35 held), those between 0.5 and 1.0 +35.9% (47 of 65), those under zero +8.2% (none of 36).
- **CHEAP on a ten-year median wore out.** From September 2012 the share stood at 13-16 times against a median of 16 that still held the years before 2008. Those CHEAP dates cleared nothing and beat nothing. A
  three-year window calls most of them RICH; that is a comparison made with hindsight, not a reason to change the window.
- **Against SPY it was mostly a miss.** SPY returned a median of +44% over the two years from 2012 dates, and 8 of those 52 dates beat it.
- **The guides with Gambro did not matter for the call.** BASE of +12.5% and +15.5% a year sits on 25 dates that all missed; they were CHEAP without it as well.
- **Scenario landing:** BASE on 150 dates and BEAR on 59 (36 in 2010, 23 in 2013); none reached BULL.
- One stock again: these are hypotheses to test on other tickers, not rules.

# BAX 2014-2017: hindsight findings (labels, never inputs)

Written the same way, after the 208 models, the README part and the firewall result were committed and pushed. Tables: `python3 retro/generators/bax/findings_tables.py 2014,2015,2016,2017`.
All 208 dates have 1-, 2- and 3-year outcomes. A return across 2015-07-01 carries Yahoo's factor of 1841:1000, so the Baxalta shares count as put back into Baxter that day. "Call held" means for RICH that the date missed
the hurdle and trailed SPY.

**Summary.** 72 of the 88 CHEAP calls held over two years; 72 beat SPY and 42 cleared the hurdle. **Only 1 of the 102 RICH calls held** (2014-12-26, by 0.1 point): RICH returned a median of +55.9% over two years, more than CHEAP (+30.3%) and FAIR (+38.3%).
The median date returned +44.1% and beat SPY by 21.0 points.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2014-01-10 to 2014-10-10) | 40 | +15.0% | -2.6% to +28.6% | 0 | 24 | -1.5% | 24 |
| class FAIR, legacy tier ACCUMULATE (2014-10-17 to 2014-10-17) | 1 | +33.7% | +33.7% to +33.7% | 1 | 1 | +15.3% | 0 |
| class RICH, legacy tier ACCUMULATE (2014-10-24 to 2014-10-31) | 2 | +31.5% | +27.7% to +31.5% | 0 | 2 | +11.8% | 0 |
| class RICH, legacy tier WATCHLIST (2014-11-07 to 2014-12-26) | 8 | +19.2% | +12.1% to +27.9% | 0 | 7 | +9.6% | 1 |
| latest print Q3 FY13 (2014-01-10 to 2014-01-17) | 2 | +0.2% | -2.6% to +0.2% | 0 | 0 | -1.7% | 0 |
| latest print Q4 FY13 (2014-01-24 to 2014-04-11) | 12 | +9.5% | +2.7% to +16.8% | 0 | 3 | +0.2% | 3 |
| latest print Q1 FY14 (2014-04-17 to 2014-07-11) | 13 | +15.0% | +9.8% to +16.5% | 0 | 8 | -4.8% | 8 |
| latest print Q2 FY14 (2014-07-18 to 2014-10-10) | 13 | +23.0% | +14.6% to +28.6% | 0 | 13 | -0.4% | 13 |
| latest print Q3 FY14 (2014-10-17 to 2014-12-26) | 11 | +21.2% | +12.1% to +33.7% | 1 | 10 | +10.2% | 1 |

3y (51 dates with one): 29 of 51 cleared, 47 beat SPY; range +28.7% to +80.6%

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2015-01-02 to 2015-01-23) | 4 | +22.0% | +14.6% to +22.1% | 0 | 4 | +13.2% | 0 |
| class RICH, legacy tier AVOID (2015-01-30 to 2015-12-31) | 32 | +56.9% | +26.2% to +81.6% | 30 | 32 | +27.1% | 0 |
| class CHEAP, legacy tier BUY (2015-07-02 to 2015-10-23) | 17 | +69.4% | +45.1% to +91.4% | 17 | 17 | +35.1% | 17 |
| latest print Q3 FY14 (2015-01-02 to 2015-01-23) | 4 | +22.0% | +14.6% to +22.1% | 0 | 4 | +13.2% | 0 |
| latest print Q4 FY14 (2015-01-30 to 2015-04-17) | 12 | +41.3% | +26.2% to +46.1% | 10 | 12 | +23.9% | 0 |
| latest print Q1 FY15 (2015-04-24 to 2015-07-24) | 14 | +60.7% | +41.3% to +71.6% | 14 | 14 | +31.5% | 4 |
| latest print Q2 FY15 (2015-07-31 to 2015-10-23) | 13 | +80.4% | +45.1% to +91.4% | 13 | 13 | +46.0% | 13 |
| latest print Q3 FY15 (2015-10-28 to 2015-12-31) | 10 | +74.3% | +69.5% to +81.6% | 10 | 10 | +50.6% | 0 |

3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +65.9% to +135.7%

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +62.5% | +35.1% to +99.9% | 52 | 51 | +49.1% | 0 |
| latest print Q3 FY15 (2016-01-08 to 2016-01-29) | 4 | +97.9% | +94.5% to +99.9% | 4 | 4 | +64.2% | 0 |
| latest print Q4 FY15 (2016-02-03 to 2016-04-22) | 12 | +72.1% | +55.5% to +82.1% | 12 | 12 | +54.9% | 0 |
| latest print Q1 FY16 (2016-04-27 to 2016-07-22) | 13 | +65.1% | +57.5% to +72.3% | 13 | 13 | +45.3% | 0 |
| latest print Q2 FY16 (2016-07-27 to 2016-10-21) | 13 | +55.7% | +46.8% to +68.3% | 13 | 13 | +44.8% | 0 |
| latest print Q3 FY16 (2016-10-26 to 2016-12-30) | 10 | +45.3% | +35.1% to +58.8% | 10 | 9 | +55.9% | 0 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +67.3% to +103.0%

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-01-27) | 4 | +52.2% | +46.7% to +55.7% | 4 | 4 | +51.0% | 0 |
| class CHEAP, legacy tier BUY (2017-02-02 to 2017-08-18) | 20 | +48.7% | +35.3% to +59.5% | 20 | 20 | +35.5% | 20 |
| class CHEAP, legacy tier ACCUMULATE (2017-05-26 to 2017-12-29) | 11 | +30.5% | +25.0% to +37.7% | 5 | 11 | +22.5% | 11 |
| class FAIR, legacy tier ACCUMULATE (2017-06-23 to 2017-12-15) | 8 | +33.8% | +21.4% to +37.5% | 4 | 6 | +18.9% | 8 |
| class FAIR, legacy tier BUY (2017-08-25 to 2017-10-20) | 9 | +40.6% | +38.3% to +44.3% | 9 | 9 | +20.4% | 1 |
| latest print Q3 FY16 (2017-01-06 to 2017-01-27) | 4 | +52.2% | +46.7% to +55.7% | 4 | 4 | +51.0% | 0 |
| latest print Q4 FY16 (2017-02-02 to 2017-04-21) | 12 | +51.6% | +43.2% to +59.5% | 12 | 12 | +37.2% | 12 |
| latest print Q1 FY17 (2017-04-27 to 2017-07-21) | 13 | +36.6% | +25.1% to +40.7% | 11 | 13 | +23.2% | 13 |
| latest print Q2 FY17 (2017-07-27 to 2017-10-20) | 13 | +42.6% | +38.3% to +46.1% | 13 | 13 | +20.7% | 5 |
| latest print Q3 FY17 (2017-10-26 to 2017-12-29) | 10 | +29.9% | +21.4% to +32.5% | 2 | 8 | +21.7% | 10 |

3y (52 dates with one): 20 of 52 cleared, 30 beat SPY; range +18.8% to +98.8%

## What the labels suggest for 2014-2017 (hypotheses only)

- **RICH failed because the anchor was a depressed year.** 66 RICH dates after the separation stood on $0.72 to $0.84 a share, one year of reported EPS full of separation and restructuring charges. All 66 cleared the hurdle; their median was +64.6%.
  EPS then rose faster than any rule of the model allowed: the 2017 range was $1.85-1.93 by October.
- **The CHEAP calls of July to October 2015 were right for the wrong reason.** The 17 dates returned +45.1% to +91.4%, but they were CHEAP because the EPS still held a business the price no longer did. The next date, with the EPS corrected, was RICH
  at nearly the same price and did as well.
- **The 31 CHEAP dates of 2017 all held, and their class was an accident of the window.** The share stood between two groups of multiples, so it sat at its own median. A window on one footing calls all of them RICH, and would have missed.
- **2014 was the ordinary case.** 24 of 40 CHEAP dates held, all by beating SPY by a little (median +2.1 points); none cleared the hurdle. The later ones, from June 2014 on, held because their two years end after the recovery of 2016.
- **The gap to the EPP floor ranked backwards.** Dates 50% or more above the floor returned a median of +64.6%, those between 0 and 50% +30.5%. The 17 dates below it (+69.4%) are the ones with the wrong EPS.
- **The adjusted gap ranked backwards too:** under -1.0 a median of +55.9%, above zero +28.6%.
- **Scenario landing:** CHEAP dates landed in BASE (74) or BEAR (14), RICH dates in BULL (69) or XBULL (33). BULL and XBULL hold multiples of 60 to 100 times the depressed EPS, which the share reached in price, not in multiple.
- A hypothesis to test on other spin-offs, not a rule: after a separation, a class built on the first reported year of the business that stays says little, and the company's own figure for that business may say more.
  On the company's figure 82 classes change, 50 of them to CHEAP; this comparison is made with hindsight and is no reason to change the EPS rule.
- One stock, one separation and one change of management: hypotheses only.

# BAX 2018-2021: hindsight findings (labels, never inputs)

Written the same way, after the 209 models, the README part and the firewall result were committed and pushed. Tables: `python3 retro/generators/bax/findings_tables.py 2018,2019,2020,2021`.
All 209 dates have 1-, 2- and 3-year outcomes. "Call held" means for CHEAP that the date cleared the hurdle or beat SPY, for FAIR that it landed within 15 points of SPY.

**Summary. The model was wrong for most of this range.** Only 26 of 209 calls held over two years: 22 of 191 CHEAP and 4 of 18 FAIR. No date after 2018-11-01 beat SPY, and none after 2018-04-27 cleared the hurdle. The median date returned -4.0% and trailed SPY by
44.2 points. From July 2019 on every one of 128 dates failed, with a median of -27.7%. The 48 dates of February to December 2021, CHEAP on almost every reading, did worst: a median of -47.0%. Over three years no date cleared the hurdle and none beat SPY.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2018-01-05 to 2018-01-26) | 4 | +28.0% | +25.9% to +30.4% | 0 | 4 | +15.6% | 4 |
| class CHEAP, legacy tier BUY (2018-02-02 to 2018-12-28) | 48 | +21.8% | +5.4% to +44.3% | 9 | 22 | +19.5% | 22 |
| latest print Q3 FY17 (2018-01-05 to 2018-01-26) | 4 | +28.0% | +25.9% to +30.4% | 0 | 4 | +15.6% | 4 |
| latest print Q4 FY17 (2018-02-02 to 2018-04-20) | 12 | +34.0% | +7.8% to +44.3% | 8 | 12 | +24.9% | 12 |
| latest print Q1 FY18 (2018-04-27 to 2018-07-20) | 13 | +21.0% | +13.6% to +34.3% | 1 | 8 | +15.6% | 8 |
| latest print Q2 FY18 (2018-07-27 to 2018-10-26) | 14 | +18.0% | +5.4% to +26.9% | 0 | 1 | +18.5% | 1 |
| latest print Q3 FY18 (2018-11-01 to 2018-12-28) | 9 | +24.3% | +13.2% to +30.3% | 0 | 1 | +29.3% | 1 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +5.6% to +37.9%

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-12-27) | 52 | +5.0% | -11.7% to +26.1% | 0 | 0 | +2.3% | 0 |
| latest print Q3 FY18 (2019-01-04 to 2019-01-25) | 4 | +23.2% | +15.9% to +26.1% | 0 | 0 | +25.8% | 0 |
| latest print Q4 FY18 (2019-02-01 to 2019-04-18) | 12 | +8.1% | +4.7% to +19.0% | 0 | 0 | +10.7% | 0 |
| latest print Q1 FY19 (2019-04-26 to 2019-07-19) | 13 | +8.7% | -1.1% to +17.1% | 0 | 0 | +5.5% | 0 |
| latest print Q2 FY19 (2019-07-26 to 2019-10-18) | 13 | -6.6% | -11.7% to -2.9% | 0 | 0 | -7.2% | 0 |
| latest print Q3 FY19 (2019-10-25 to 2019-12-27) | 10 | +2.5% | -4.8% to +7.8% | 0 | 0 | -1.9% | 0 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -35.7% to +36.7%

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2020-01-03 to 2020-12-31) | 32 | -25.7% | -35.8% to +4.3% | 0 | 0 | -9.0% | 0 |
| class FAIR, legacy tier ACCUMULATE (2020-03-18 to 2020-07-24) | 12 | -13.8% | -23.5% to -0.9% | 0 | 0 | -7.9% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2020-03-27 to 2020-08-28) | 7 | -21.0% | -31.3% to -0.6% | 0 | 0 | -6.0% | 0 |
| class FAIR, legacy tier WATCHLIST (2020-04-17 to 2020-04-24) | 2 | -15.5% | -19.1% to -15.5% | 0 | 0 | -12.4% | 0 |
| latest print Q3 FY19 (2020-01-03 to 2020-03-13) | 11 | -2.2% | -8.9% to +4.3% | 0 | 0 | -9.0% | 0 |
| latest print Q4 FY19 (2020-03-18 to 2020-04-24) | 6 | -4.0% | -19.1% to -0.6% | 0 | 0 | -3.1% | 0 |
| latest print Q1 FY20 (2020-05-01 to 2020-07-24) | 13 | -16.7% | -23.5% to -10.4% | 0 | 0 | -7.9% | 0 |
| latest print Q2 FY20 (2020-07-31 to 2020-10-23) | 13 | -27.7% | -31.3% to -23.7% | 0 | 0 | -7.7% | 0 |
| latest print Q3 FY20 (2020-10-30 to 2020-12-31) | 10 | -30.7% | -35.8% to -23.4% | 0 | 0 | -10.4% | 0 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -56.8% to -36.6%

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2021-01-08 to 2021-12-31) | 52 | -46.6% | -57.4% to -36.3% | 0 | 0 | -37.2% | 0 |
| latest print Q3 FY20 (2021-01-08 to 2021-01-29) | 4 | -38.0% | -42.0% to -37.2% | 0 | 0 | -17.6% | 0 |
| latest print Q4 FY20 (2021-02-05 to 2021-04-23) | 12 | -45.9% | -51.7% to -36.7% | 0 | 0 | -23.7% | 0 |
| latest print Q1 FY21 (2021-04-30 to 2021-07-23) | 13 | -42.4% | -47.0% to -37.3% | 0 | 0 | -37.4% | 0 |
| latest print Q2 FY21 (2021-07-30 to 2021-10-22) | 13 | -49.4% | -57.4% to -36.3% | 0 | 0 | -43.2% | 0 |
| latest print Q3 FY21 (2021-10-29 to 2021-12-31) | 10 | -52.4% | -56.4% to -49.8% | 0 | 0 | -46.2% | 0 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -62.7% to -40.6%

## What the labels suggest for 2018-2021 (hypotheses only)

- **The CHEAP class came from the window, not from the share.** A median of 47-50 times earnings was made of 2011-2015 days priced with a business that was gone, over years restated without it. At 26-33 times reported EPS the share looked 35-45% under "its own" multiple.
  With those days priced without the business, 118 of the 143 CHEAP dates before February 2021 lose the class. That reading was written down as a sensitivity before the outcomes; it is no reason to change the rule after them.
- **In 2021 no tested call would have helped much.** From February 2021 only a three-year window moves a class. The multiple was low against the window's history, and the share still lost about half in two years. Why it fell lies in filings after this range, which
  were not read. The models quote the purchase of Hillrom and score nothing for it.
- **The gap to the EPP floor ranked backwards at the deep end.** The 59 dates more than 25% below the floor returned a median of -45.4%; the 61 dates 15-25% below it +8.7%; the 23 dates at or above it -13.8%.
- **The adjusted gap ranked the right way, weakly:** above +1.0 a median of +9.3%, from +0.5 to +1.0 -3.1%, below +0.5 -13.8%. Most of that is the calendar, since 2018 had large gaps.
- **The first group of 2018 is the exception that worked.** From 2018-02-02 to 04-20 all 12 CHEAP dates beat SPY, with a median of +34.0%. By late 2018 the share was still up over two years, but SPY was up more.
- **The accounting investigation was no turning point.** The 21 dates from October 2019 to March 2020 returned a median of +0.1%, between the dates before (from July 2019, -6.6%) and after them. The restated EPS moved no class.
- **Scenario landing:** CHEAP dates landed in BASE (108) or BEAR (83), FAIR dates all in BASE. None reached BULL, whose multiple of 70 times or more was as much an artefact of the window as the median.
- **Across the two ranges after the separation the errors have opposite signs.** RICH on a depressed anchor missed a rise in 2016; CHEAP on an inflated median missed a fall from 2019. Both come from one seam in the accounts. A hypothesis to test on other spin-offs, not a rule:
  until the window holds only days priced on the basis of the EPS, the class says more about the seam than about the share.
- One stock, one restatement, one pandemic and one large purchase: hypotheses only. Overlapping weekly dates are far fewer than 209 independent cases.
