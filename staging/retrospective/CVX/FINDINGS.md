# CVX retrospective findings (hindsight)

Patterns seen in `outcome.json` for the CVX weekly dates: 105 from 2008-01-04 to 2009-12-31, Chevron Corporation (NYSE: CVX). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time build,
validation outputs, README section and firewall result were committed and pushed (0ed19a87e5, a4d0fbfb33, 64e45bb9fc), on 2026-12-23. The one-line 2026
profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today CYCLICAL, risk 2, as in the models) was first seen
there. Every date has its 6-month, 1-, 2- and 3-year horizons (the latest ends 2012-12-31). Dividends are in the total returns. The 15%/yr
hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). Tables from
`retro/generators/cvx/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2008-01-04 to 2008-01-04) | 1 | -9.7% | -9.7% to -9.7% | 0 | 1 | -24.8% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-11 to 2008-01-25) | 3 | -2.5% | -5.1% to +1.2% | 0 | 3 | -15.6% | 3 |
| class CHEAP, legacy tier BUY (2008-02-01 to 2008-12-26) | 48 | -4.5% | -26.3% to +54.5% | 5 | 27 | -13.8% | 30 |
| FY07E $7.8 (2008-01-04 to 2008-01-25) | 4 | -2.5% | -9.7% to +1.2% | 0 | 4 | -15.6% | 4 |
| FY08E $8.77 (2008-02-01 to 2008-12-26) | 48 | -4.5% | -26.3% to +54.5% | 5 | 27 | -13.8% | 30 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | -2.5% | -9.7% to +1.2% | 0 | 4 | -15.6% | 4 |
| latest print Q4 2007 (2008-02-01 to 2008-04-25) | 13 | -6.7% | -10.5% to -3.5% | 0 | 12 | -16.5% | 12 |
| latest print Q1 2008 (2008-05-02 to 2008-07-25) | 13 | -17.8% | -26.3% to -4.5% | 0 | 4 | -24.9% | 4 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | -0.4% | -8.6% to +54.5% | 3 | 11 | -10.9% | 12 |
| latest print Q3 2008 (2008-10-31 to 2008-12-26) | 9 | +23.1% | +10.8% to +36.7% | 2 | 0 | +4.7% | 2 |

3-year, all 52 dates: 8 of 52 cleared, 48 beat SPY; range +6.7% to +84.4%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +48.0% | +25.6% to +87.6% | 51 | 39 | +29.2% | 52 |
| FY08E $8.77 (2009-01-02 to 2009-01-23) | 4 | +37.1% | +26.4% to +40.2% | 3 | 0 | +9.6% | 3 |
| FY09E $11.7 (2009-01-30 to 2009-12-31) | 49 | +48.6% | +25.6% to +87.6% | 48 | 39 | +30.4% | 49 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +37.1% | +26.4% to +40.2% | 3 | 0 | +9.6% | 3 |
| latest print Q4 2008 (2009-01-30 to 2009-04-24) | 13 | +66.4% | +37.0% to +87.6% | 13 | 3 | +24.0% | 13 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +63.4% | +45.0% to +81.7% | 13 | 13 | +32.3% | 13 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +45.1% | +35.6% to +57.9% | 13 | 13 | +35.1% | 13 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +44.8% | +25.6% to +50.8% | 9 | 10 | +28.7% | 10 |

3-year, all 53 dates: 45 of 53 cleared, 41 beat SPY; range +44.3% to +101.8%

## What stands out

- **One class, two results.** All but one of the 105 dates are CHEAP, so the class says nothing about when to buy. The 52 dates of 2008 cleared the
  hurdle 5 times in two years (median about -5%), the 53 of 2009 cleared it 51 times (median +48.0%).
- **Peak earnings.** The weakest group is the Q1 2008 print (2008-05-02 to 2008-07-25: median -17.8%, none cleared), when BASE carried +36.7%/yr of
  oil-price growth. The strongest is the Q4 2008 print (median +66.4%, all 13 cleared), when BASE was about -26%/yr. In this range BASE was
  highest just before the worst returns and negative before the best ones.
- **Beating SPY and clearing the hurdle part ways.** From 2008-10-31 to 2009-01-23 no date beat SPY, though 5 of 13 cleared the hurdle; from 2009-05-01
  every date beat SPY. On 25 dates of 2008 the stock lost money and still beat
  SPY, so the call held.
- **Three years helped 2008.** 48 of its 52 dates beat SPY over three years, but only 8 cleared the hurdle.

Hypotheses for other tickers and periods, not for this archive: for a commodity producer, a CHEAP built on the last full year's EPS near a price
peak needs a check on where that year stands in the cycle; and BASE from reported revenue growth may work as a contrary sign at extremes. The dates
overlap heavily (weekly starts, two-year horizons), so 105 dates are about one oil-price cycle, not 105 tests.

# 2010-2013 (209 dates)

Scored only after the build, checks, README section and firewall result of 2010-2013 were committed and pushed. The earlier findings above were not
opened before that. The same rules hold: labels and hypotheses, never inputs. Every date has its 3-year horizon (the latest ends 2016-12-31), so the
last dates run into the oil-price fall of 2014-2015. Tables from `retro/generators/cvx/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-01-22) | 3 | +43.8% | +41.4% to +51.3% | 3 | 3 | +28.1% | 3 |
| class RICH, legacy tier AVOID (2010-01-29 to 2010-12-31) | 25 | +40.9% | +23.9% to +59.3% | 18 | 25 | +29.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2010-04-30 to 2010-10-15) | 19 | +50.9% | +38.3% to +58.5% | 19 | 19 | +33.6% | 1 |
| class CHEAP, legacy tier WATCHLIST (2010-06-04 to 2010-07-16) | 3 | +54.1% | +44.2% to +58.1% | 3 | 3 | +43.7% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2010-06-25 to 2010-07-02) | 2 | +66.5% | +50.3% to +66.5% | 2 | 2 | +52.6% | 2 |
| FY09E $11.7 (2010-01-08 to 2010-01-22) | 3 | +43.8% | +41.4% to +51.3% | 3 | 3 | +28.1% | 3 |
| FY10E $5.24 (2010-01-29 to 2010-12-31) | 49 | +47.8% | +23.9% to +66.5% | 42 | 49 | +33.6% | 6 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +43.8% | +41.4% to +51.3% | 3 | 3 | +28.1% | 3 |
| latest print Q4 2009 (2010-01-29 to 2010-04-23) | 13 | +53.0% | +31.2% to +59.3% | 12 | 13 | +38.4% | 0 |
| latest print Q1 2010 (2010-04-30 to 2010-07-23) | 13 | +44.2% | +38.3% to +66.5% | 13 | 13 | +39.0% | 6 |
| latest print Q2 2010 (2010-07-30 to 2010-10-22) | 13 | +52.3% | +40.9% to +58.5% | 13 | 13 | +32.6% | 0 |
| latest print Q3 2010 (2010-10-29 to 2010-12-31) | 10 | +31.5% | +23.9% to +42.4% | 4 | 10 | +25.9% | 0 |

3-year, all 52 dates: 46 of 52 cleared, 47 beat SPY; range +46.1% to +91.8%

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-04-21) | 9 | +18.9% | +13.5% to +29.9% | 0 | 3 | +3.7% | 6 |
| class FAIR, legacy tier WATCHLIST (2011-01-28 to 2011-12-30) | 20 | +23.3% | +16.9% to +31.3% | 0 | 7 | +10.7% | 11 |
| class CHEAP, legacy tier WATCHLIST (2011-04-29 to 2011-10-14) | 4 | +28.0% | +17.1% to +28.3% | 0 | 1 | +11.3% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2011-05-06 to 2011-11-25) | 18 | +32.4% | +26.4% to +47.5% | 9 | 2 | +20.3% | 11 |
| class FAIR, legacy tier ACCUMULATE (2011-11-18 to 2011-11-18) | 1 | +30.7% | +30.7% to +30.7% | 0 | 0 | +21.0% | 0 |
| FY10E $5.24 (2011-01-07 to 2011-01-21) | 3 | +28.7% | +27.6% to +29.9% | 0 | 3 | +15.9% | 0 |
| FY11E $9.48 (2011-01-28 to 2011-12-30) | 49 | +26.4% | +13.5% to +47.5% | 9 | 10 | +11.4% | 29 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +28.7% | +27.6% to +29.9% | 0 | 3 | +15.9% | 0 |
| latest print Q4 2010 (2011-01-28 to 2011-04-21) | 13 | +19.8% | +13.5% to +31.3% | 0 | 7 | +6.2% | 13 |
| latest print Q1 2011 (2011-04-29 to 2011-07-22) | 13 | +26.5% | +17.1% to +30.1% | 0 | 3 | +8.9% | 7 |
| latest print Q2 2011 (2011-07-29 to 2011-10-21) | 13 | +32.5% | +20.4% to +47.5% | 8 | 0 | +21.0% | 8 |
| latest print Q3 2011 (2011-10-28 to 2011-12-30) | 10 | +25.4% | +16.9% to +42.1% | 1 | 0 | +14.5% | 1 |

3-year, all 52 dates: 0 of 52 cleared, 0 beat SPY; range +12.4% to +49.3%

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2012-01-06 to 2012-12-21) | 17 | +13.5% | +5.6% to +22.5% | 0 | 0 | +9.0% | 0 |
| class FAIR, legacy tier ACCUMULATE (2012-01-27 to 2012-12-28) | 25 | +18.0% | +2.5% to +32.3% | 1 | 0 | +13.5% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2012-04-05 to 2012-06-22) | 8 | +29.2% | +20.7% to +39.5% | 2 | 0 | +19.3% | 2 |
| class CHEAP, legacy tier BUY (2012-05-18 to 2012-06-01) | 2 | +35.4% | +33.0% to +35.4% | 2 | 0 | +25.0% | 2 |
| FY11E $9.48 (2012-01-06 to 2012-01-20) | 3 | +19.4% | +18.5% to +21.3% | 0 | 0 | +13.0% | 0 |
| FY12E $13.4 (2012-01-27 to 2012-12-28) | 49 | +19.1% | +2.5% to +39.5% | 5 | 0 | +13.1% | 5 |
| latest print Q3 2011 (2012-01-06 to 2012-01-20) | 3 | +19.4% | +18.5% to +21.3% | 0 | 0 | +13.0% | 0 |
| latest print Q4 2011 (2012-01-27 to 2012-04-20) | 13 | +13.5% | +10.4% to +28.1% | 0 | 0 | +13.1% | 0 |
| latest print Q1 2012 (2012-04-27 to 2012-07-20) | 13 | +30.9% | +23.9% to +39.5% | 5 | 0 | +16.2% | 5 |
| latest print Q2 2012 (2012-07-27 to 2012-10-26) | 14 | +18.7% | +5.6% to +29.4% | 0 | 0 | +8.2% | 0 |
| latest print Q3 2012 (2012-11-02 to 2012-12-28) | 9 | +14.0% | +2.5% to +21.5% | 0 | 0 | +13.5% | 0 |

3-year, all 52 dates: 0 of 52 cleared, 0 beat SPY; range -25.0% to +20.6%

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2013-01-04 to 2013-02-15) | 7 | +1.8% | -5.0% to +9.2% | 0 | 0 | +3.9% | 0 |
| class RICH, legacy tier AVOID (2013-02-22 to 2013-12-31) | 46 | -16.7% | -32.2% to +1.3% | 0 | 0 | -10.1% | 46 |
| FY12E $13.4 (2013-01-04 to 2013-01-25) | 4 | +4.1% | -1.7% to +9.2% | 0 | 0 | +7.5% | 0 |
| FY13E $13.3 (2013-02-01 to 2013-12-31) | 49 | -15.9% | -32.2% to +5.3% | 0 | 0 | -9.6% | 46 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +4.1% | -1.7% to +9.2% | 0 | 0 | +7.5% | 0 |
| latest print Q4 2012 (2013-02-01 to 2013-04-19) | 12 | -3.4% | -8.2% to +5.3% | 0 | 0 | +1.5% | 9 |
| latest print Q1 2013 (2013-04-26 to 2013-07-26) | 14 | -9.6% | -22.4% to -1.6% | 0 | 0 | -5.3% | 14 |
| latest print Q2 2013 (2013-08-02 to 2013-10-25) | 13 | -24.8% | -32.2% to -16.7% | 0 | 0 | -13.7% | 13 |
| latest print Q3 2013 (2013-11-01 to 2013-12-31) | 10 | -19.7% | -21.4% to -15.5% | 0 | 0 | -19.9% | 10 |

3-year, all 53 dates: 0 of 53 cleared, 0 beat SPY; range -19.7% to +8.6%

## What stands out in 2010-2013

- **The class sorted 2011-2013 but not 2010.** In 2010 every date beat SPY and 45 of 52 cleared the hurdle; the 25 RICH dates did so 18 times, so no
  RICH call held. In 2011-2013 the 55 RICH dates never cleared it, while CHEAP cleared it 13 times in 32.
- **An anchor on a trough year errs the other way.** The Q4 2009 print cut the anchor from $11.67 to $5.24 and turned CHEAP into RICH; the 13 dates on
  that print returned a median +53.0%. This is the mirror of 2008, when a peak-year anchor read CHEAP before the worst returns.
- **2013 was the best RICH call.** All 46 RICH dates from 2013-02-22 held: median -16.7%, none cleared, none beat SPY.
- **Time explains more than class.** The median two-year return falls every year, from +47.8% (2010) through +26.5% (2011) and +19.4% (2012) to
  -13.5% (2013). No date of 2012 or 2013 beat SPY over two years, and none of 2011-2013 over three.
- **All classes pooled:** CHEAP +32.5% median, 21 of 40 cleared, FAIR +21.1% median, 20 of 89 cleared, RICH -4.0% median, 18 of 80 cleared.

Hypotheses for other tickers and periods, not for this archive: for a commodity producer the last full year's EPS misleads at both turns (a peak
reads CHEAP, a trough reads RICH), so a class that flips on one print's change of anchor deserves less weight; and a RICH after several years
of high EPS was more useful than one just after a trough. The weekly starts overlap heavily: 209 dates are about two or three independent tests, not 209.

# 2014-2017 (209 dates)

Scored only after the build, checks, README section and firewall result of 2014-2017 were committed and pushed. The earlier findings above were not
opened before that. The same rules hold: labels and hypotheses, never inputs. Every date has its 3-year horizon (the latest ends in December 2020), so
the three-year results of 2017 run into the oil-price fall of 2020. Tables from `retro/generators/cvx/findings_tables.py 2014,2015,2016,2017`.

## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-12-26) | 52 | -12.5% | -25.1% to +22.8% | 0 | 1 | -21.9% | 51 |
| FY13E $13.3 (2014-01-03 to 2014-01-24) | 4 | -20.9% | -25.1% to -20.8% | 0 | 0 | -20.0% | 4 |
| FY14E $11.1 (2014-01-31 to 2014-12-26) | 48 | -11.6% | -19.4% to +22.8% | 0 | 1 | -22.6% | 47 |
| latest print Q3 2013 (2014-01-03 to 2014-01-24) | 4 | -20.9% | -25.1% to -20.8% | 0 | 0 | -20.0% | 4 |
| latest print Q4 2013 (2014-01-31 to 2014-04-25) | 13 | -14.1% | -19.4% to -9.2% | 0 | 0 | -19.7% | 13 |
| latest print Q1 2014 (2014-05-02 to 2014-07-25) | 13 | -12.5% | -16.4% to -9.9% | 0 | 0 | -28.9% | 13 |
| latest print Q2 2014 (2014-08-01 to 2014-10-24) | 13 | -12.6% | -15.8% to -1.2% | 0 | 0 | -24.3% | 13 |
| latest print Q3 2014 (2014-10-31 to 2014-12-26) | 9 | +9.4% | -6.3% to +22.8% | 0 | 1 | -12.3% | 8 |

3-year, all 52 dates: 0 of 52 cleared, 0 beat SPY; range -12.2% to +29.5%

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 46 | +17.4% | +4.2% to +49.3% | 15 | 20 | +7.2% | 26 |
| class FAIR, legacy tier WATCHLIST (2015-08-21 to 2015-10-02) | 7 | +54.5% | +44.7% to +62.9% | 7 | 7 | +39.9% | 0 |
| FY14E $11.1 (2015-01-02 to 2015-01-23) | 4 | +16.0% | +12.2% to +18.9% | 0 | 2 | -4.8% | 2 |
| FY15E $10.1 (2015-01-30 to 2015-12-31) | 49 | +21.1% | +4.2% to +62.9% | 22 | 25 | +15.1% | 24 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | +16.0% | +12.2% to +18.9% | 0 | 2 | -4.8% | 2 |
| latest print Q4 2014 (2015-01-30 to 2015-04-24) | 13 | +10.1% | +4.2% to +17.6% | 0 | 0 | -1.5% | 13 |
| latest print Q1 2015 (2015-05-01 to 2015-07-24) | 13 | +14.3% | +5.0% to +23.4% | 0 | 2 | +7.2% | 11 |
| latest print Q2 2015 (2015-07-31 to 2015-10-23) | 13 | +44.7% | +31.9% to +62.9% | 12 | 13 | +33.7% | 0 |
| latest print Q3 2015 (2015-10-30 to 2015-12-31) | 10 | +42.9% | +33.6% to +49.3% | 10 | 10 | +23.9% | 0 |

3-year, all 53 dates: 11 of 53 cleared, 29 beat SPY; range +10.9% to +75.6%

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2016-01-08 to 2016-01-08) | 1 | +67.0% | +67.0% to +67.0% | 1 | 1 | +36.0% | 0 |
| class RICH, legacy tier AVOID (2016-01-15 to 2016-12-30) | 51 | +28.9% | -4.6% to +70.0% | 14 | 6 | +16.5% | 37 |
| FY15E $10.1 (2016-01-08 to 2016-01-22) | 3 | +69.0% | +67.0% to +70.0% | 3 | 3 | +34.4% | 0 |
| FY16E $2.45 (2016-01-29 to 2016-12-30) | 49 | +28.4% | -4.6% to +58.5% | 12 | 4 | +16.4% | 37 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +69.0% | +67.0% to +70.0% | 3 | 3 | +34.4% | 0 |
| latest print Q4 2015 (2016-01-29 to 2016-04-22) | 13 | +33.1% | +27.0% to +58.5% | 8 | 3 | +20.2% | 5 |
| latest print Q1 2016 (2016-04-29 to 2016-07-22) | 13 | +31.3% | +24.0% to +37.5% | 4 | 1 | +13.7% | 9 |
| latest print Q2 2016 (2016-07-29 to 2016-10-21) | 13 | +27.3% | +21.8% to +32.1% | 0 | 0 | +19.0% | 13 |
| latest print Q3 2016 (2016-10-28 to 2016-12-30) | 10 | +13.0% | -4.6% to +20.3% | 0 | 0 | +9.0% | 10 |

3-year, all 52 dates: 5 of 52 cleared, 10 beat SPY; range +12.6% to +60.0%

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +16.5% | +2.4% to +29.8% | 0 | 9 | +8.1% | 43 |
| FY16E $2.45 (2017-01-06 to 2017-01-20) | 3 | +4.3% | +2.4% to +6.5% | 0 | 0 | +2.8% | 3 |
| FY17E $2.45 (2017-01-27 to 2017-12-29) | 49 | +16.6% | +3.2% to +29.8% | 0 | 9 | +8.2% | 40 |
| latest print Q3 2016 (2017-01-06 to 2017-01-20) | 3 | +4.3% | +2.4% to +6.5% | 0 | 0 | +2.8% | 3 |
| latest print Q4 2016 (2017-01-27 to 2017-04-21) | 13 | +18.0% | +7.2% to +24.6% | 0 | 1 | +8.1% | 12 |
| latest print Q1 2017 (2017-04-28 to 2017-07-21) | 13 | +22.7% | +18.1% to +29.8% | 0 | 8 | +13.5% | 5 |
| latest print Q2 2017 (2017-07-28 to 2017-10-20) | 13 | +14.9% | +4.4% to +22.8% | 0 | 0 | +7.4% | 13 |
| latest print Q3 2017 (2017-10-27 to 2017-12-29) | 10 | +9.0% | +3.2% to +13.2% | 0 | 0 | +1.5% | 10 |

3-year, all 52 dates: 0 of 52 cleared, 0 beat SPY; range -27.6% to +14.8%

## What stands out in 2014-2017

- **RICH was right in 2014.** All 52 dates are RICH; the median two-year return is -12.6%, none cleared the hurdle, one beat SPY and 51 calls held.
- **It was wrong at the bottom.** From 2015-07-31 to 2016-04-22 (39 dates) the median return is +41.9%: 33 cleared the hurdle and 29 beat SPY. 31 of those
  dates are RICH, and only 5 of the 31 calls held. All 37 dates of the range that cleared the hurdle lie between 2015-08-07 and 2016-06-10.
- **The few FAIR dates were the best.** All 8 cleared the hurdle and beat SPY (median +56.9%). They came in the months before the print that cut the
  anchor from $10.14 to $2.45; from then on no date could leave RICH, whatever the price did.
- **An anchor on a trough year reads RICH again,** as in 2010: the 13 dates on the Q4 2015 print (35-40x FY15's $2.45) returned a median +33.1%. In 2017 the
  same anchor did better: 43 of 52 calls held, as a median +16.4% lagged both the hurdle and SPY.
- **Pooled:** RICH +15.3% median, 29 of 201 cleared, 36 beat SPY, 157 calls held; FAIR +56.9% median, 8 of 8 cleared.

Hypotheses for other tickers and periods, not for this archive: for a commodity producer a RICH on a peak-year anchor before a price fall (2013-2014) was useful,
and a RICH on a trough-year anchor was not; a multiple that quadruples on one print with the price unchanged says the earnings moved, not the
valuation. The weekly starts overlap heavily: 209 dates are about one oil-price fall and one recovery, not 209 tests.

# 2018-2021 (209 dates)

Scored only after the build, checks, README section and firewall result of 2018-2021 were committed and pushed. The earlier findings above were not
opened before that. The same rules hold: labels and hypotheses, never inputs. Every date has its 3-year horizon (the latest ends in December 2024). Tables
from `retro/generators/cvx/findings_tables.py 2018`, and the same for 2019, 2020 and 2021.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-14) | 50 | -20.0% | -43.7% to +6.6% | 0 | 0 | -13.8% | 50 |
| class RICH, legacy tier WATCHLIST (2018-12-21 to 2018-12-28) | 2 | -7.9% | -12.7% to -7.9% | 0 | 0 | -14.5% | 2 |
| FY17E $2.45 (2018-01-05 to 2018-01-26) | 4 | -4.9% | -7.7% to +1.8% | 0 | 0 | -8.6% | 4 |
| FY18E $4.85 (2018-02-02 to 2018-12-28) | 48 | -20.1% | -43.7% to +6.6% | 0 | 0 | -14.2% | 48 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | -4.9% | -7.7% to +1.8% | 0 | 0 | -8.6% | 4 |
| latest print Q4 2017 (2018-02-02 to 2018-04-20) | 12 | -21.3% | -43.7% to +6.6% | 0 | 0 | +1.7% | 12 |
| latest print Q1 2018 (2018-04-27 to 2018-07-20) | 13 | -20.1% | -23.4% to -10.8% | 0 | 0 | -13.8% | 13 |
| latest print Q2 2018 (2018-07-27 to 2018-10-26) | 14 | -23.9% | -34.2% to -15.8% | 0 | 0 | -16.5% | 14 |
| latest print Q3 2018 (2018-11-02 to 2018-12-28) | 9 | -12.8% | -28.6% to -7.9% | 0 | 0 | -21.2% | 9 |

3-year, all 52 dates: 0 of 52 cleared, 0 beat SPY; range -20.9% to +25.4%

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | -5.1% | -18.6% to +7.4% | 0 | 0 | -23.6% | 52 |
| FY18E $4.85 (2019-01-04 to 2019-01-25) | 4 | -10.8% | -14.6% to -9.8% | 0 | 0 | -22.3% | 4 |
| FY19E $7.74 (2019-02-01 to 2019-12-27) | 48 | -4.7% | -18.6% to +7.4% | 0 | 0 | -23.7% | 48 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | -10.8% | -14.6% to -9.8% | 0 | 0 | -22.3% | 4 |
| latest print Q4 2018 (2019-02-01 to 2019-04-18) | 12 | -8.2% | -18.6% to -1.5% | 0 | 0 | -28.6% | 12 |
| latest print Q1 2019 (2019-04-26 to 2019-07-26) | 14 | -2.9% | -15.1% to +0.1% | 0 | 0 | -25.1% | 14 |
| latest print Q2 2019 (2019-08-02 to 2019-10-25) | 13 | -7.1% | -15.5% to +4.6% | 0 | 0 | -19.4% | 13 |
| latest print Q3 2019 (2019-11-01 to 2019-12-27) | 9 | +7.0% | +3.7% to +7.4% | 0 | 0 | -13.8% | 9 |

3-year, all 52 dates: 20 of 52 cleared, 27 beat SPY; range +22.7% to +70.5%

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 47 | +97.8% | +7.2% to +153.6% | 41 | 39 | +47.6% | 6 |
| class FAIR, legacy tier ACCUMULATE (2020-03-20 to 2020-03-20) | 1 | +190.2% | +190.2% to +190.2% | 1 | 1 | +90.7% | 0 |
| class FAIR, legacy tier WATCHLIST (2020-03-27 to 2020-03-27) | 1 | +161.6% | +161.6% to +161.6% | 1 | 1 | +66.5% | 0 |
| class RICH, legacy tier WATCHLIST (2020-09-25 to 2020-11-06) | 4 | +173.1% | +116.7% to +174.6% | 4 | 4 | +110.0% | 0 |
| FY19E $7.74 (2020-01-03 to 2020-01-24) | 4 | +20.6% | +7.2% to +23.1% | 0 | 0 | -8.7% | 4 |
| FY20E $6.27 (2020-01-31 to 2020-12-31) | 49 | +105.9% | +31.7% to +190.2% | 47 | 45 | +53.9% | 2 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +20.6% | +7.2% to +23.1% | 0 | 0 | -8.7% | 4 |
| latest print Q4 2019 (2020-01-31 to 2020-04-24) | 13 | +97.2% | +31.7% to +190.2% | 11 | 9 | +34.5% | 2 |
| latest print Q1 2020 (2020-05-01 to 2020-07-24) | 13 | +86.8% | +70.2% to +106.1% | 13 | 13 | +38.3% | 0 |
| latest print Q2 2020 (2020-07-31 to 2020-10-23) | 13 | +113.9% | +88.8% to +153.6% | 13 | 13 | +80.9% | 0 |
| latest print Q3 2020 (2020-10-30 to 2020-12-31) | 10 | +125.6% | +93.6% to +174.6% | 10 | 10 | +81.6% | 0 |

3-year, all 53 dates: 53 of 53 cleared, 53 beat SPY; range +57.1% to +187.8%

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-07-23) | 29 | +64.9% | +51.7% to +123.5% | 29 | 29 | +59.8% | 0 |
| class CHEAP, legacy tier BUY (2021-07-30 to 2021-12-31) | 23 | +60.2% | +31.8% to +86.1% | 22 | 23 | +51.7% | 23 |
| FY20E $6.27 (2021-01-08 to 2021-01-22) | 3 | +105.9% | +104.7% to +109.2% | 3 | 3 | +75.6% | 0 |
| FY21E $6.27 (2021-01-29 to 2021-12-31) | 49 | +60.8% | +31.8% to +123.5% | 48 | 49 | +58.2% | 23 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | +105.9% | +104.7% to +109.2% | 3 | 3 | +75.6% | 0 |
| latest print Q4 2020 (2021-01-29 to 2021-04-23) | 13 | +73.8% | +53.2% to +123.5% | 13 | 13 | +60.3% | 0 |
| latest print Q1 2021 (2021-04-30 to 2021-07-23) | 13 | +59.1% | +51.7% to +74.4% | 13 | 13 | +57.6% | 0 |
| latest print Q2 2021 (2021-07-30 to 2021-10-22) | 13 | +72.7% | +58.1% to +86.1% | 13 | 13 | +61.8% | 13 |
| latest print Q3 2021 (2021-10-29 to 2021-12-31) | 10 | +37.1% | +31.8% to +41.8% | 9 | 10 | +42.2% | 10 |

3-year, all 52 dates: 42 of 52 cleared, 52 beat SPY; range +37.5% to +95.0%

## What stands out in 2018-2021

- **One label, two opposite outcomes.** Of the 112 dates to 2020-02-21, all RICH, 110 calls held (median two-year return -9.2%, none beat SPY). Of the 72 RICH dates from
  2020-02-28 on, none held: every one cleared the hurdle and beat SPY, with a median of +91.8%.
- **RICH before the fall was right in result, not in reasoning.** The losses of 2018 and 2019 came from the pandemic's oil-price fall, which no model names, and
  20 of the 52 dates of 2019 cleared the hurdle over three years: the verdict depends on the horizon.
- **The bottom was called FAIR at best.** 2020-03-20 and 2020-03-27 (9.5x and 11x FY19's $6.27) returned +190.2% and +161.6%. A week later the same anchor read RICH again.
- **A cycle-low revenue quarter kept the class at RICH.** BASE ran at -64.7%/yr and then -31.7%/yr in the second half of 2020, and all 23 dates on those two prints more than cleared the hurdle.
- **CHEAP in 2021 was right for the wrong reason.** All 23 calls held (median +60.2%), but the class rests on +178% and +83% revenue growth over the shut-down quarters of 2020, and the
  price landed in the BEAR band of its own scenarios each time. The 29 RICH dates just before returned about the same (+64.9%), so the switch of class added no information.
- **Pooled:** RICH +3.9% median, 74 of 184 cleared, 72 beat SPY, 110 calls held; CHEAP +60.2%, 22 of 23 cleared, 23 beat SPY; FAIR 2 dates, both cleared.

Hypotheses for other tickers and periods, not for this archive: for a commodity producer, a class built on one quarter's year-on-year revenue follows the cycle and turns late at both ends;
a BASE growth rate beyond anything in the company's own history is a sign that the comparison quarter was abnormal, not a forecast; and a fallen price on an anchor from before
the fall was the useful signal, which the scenario growth then overrode. The weekly starts overlap heavily: 209 dates are about one fall and one recovery, not 209 tests.

# 2022-2026 (259 dates, 155 with a two-year horizon)

Scored only after the build, checks, README section and firewall result of 2022-2026 were committed and pushed (cc2957682b, 98e6241653). The earlier findings above were not
opened before that. The same rules hold: labels and hypotheses, never inputs. The 104 dates from 2024-12-27 have no two-year horizon yet. Tables from
`retro/generators/cvx/findings_tables.py 2022,2023,2024`. FY2020's recast $0.09 is in the history from 2022-01-28 (retro/README.md, "CVX 2022-2026").

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-12-30) | 51 | +2.1% | -13.3% to +29.7% | 0 | 7 | -3.7% | 7 |
| class CHEAP, legacy tier ACCUMULATE (2022-11-11 to 2022-11-11) | 1 | -9.4% | -9.4% to -9.4% | 0 | 0 | -18.5% | 0 |
| FY21E $6.27 (2022-01-07 to 2022-01-21) | 3 | +23.3% | +21.3% to +29.7% | 0 | 3 | +25.0% | 3 |
| FY22E $8.13 (2022-01-28 to 2022-12-30) | 49 | +1.9% | -13.3% to +24.8% | 0 | 4 | -4.9% | 4 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | +23.3% | +21.3% to +29.7% | 0 | 3 | +25.0% | 3 |
| latest print Q4 2021 (2022-01-28 to 2022-04-22) | 13 | +4.1% | -4.1% to +24.8% | 0 | 4 | -3.4% | 4 |
| latest print Q1 2022 (2022-04-29 to 2022-07-22) | 13 | +11.4% | -4.7% to +23.6% | 0 | 0 | -0.8% | 0 |
| latest print Q2 2022 (2022-07-29 to 2022-10-21) | 13 | +1.6% | -5.8% to +11.1% | 0 | 0 | -2.8% | 0 |
| latest print Q3 2022 (2022-10-28 to 2022-12-30) | 10 | -5.9% | -13.3% to +1.0% | 0 | 0 | -15.5% | 0 |

3-year, all 52 dates: 0 of 52 cleared, 2 beat SPY; range -12.1% to +39.1%

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-29) | 52 | +2.5% | -14.1% to +18.1% | 0 | 0 | -5.4% | 0 |
| FY22E $8.13 (2023-01-06 to 2023-01-20) | 3 | -5.4% | -9.5% to -3.8% | 0 | 0 | -13.7% | 0 |
| FY23E $18.8 (2023-01-27 to 2023-12-29) | 49 | +2.9% | -14.1% to +18.1% | 0 | 0 | -5.3% | 0 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | -5.4% | -9.5% to -3.8% | 0 | 0 | -13.7% | 0 |
| latest print Q4 2022 (2023-01-27 to 2023-04-21) | 13 | +0.5% | -14.1% to +13.9% | 0 | 0 | -6.7% | 0 |
| latest print Q1 2023 (2023-04-28 to 2023-07-21) | 13 | -1.4% | -9.3% to +7.2% | 0 | 0 | -3.5% | 0 |
| latest print Q2 2023 (2023-07-28 to 2023-10-20) | 13 | +2.4% | -0.0% to +7.7% | 0 | 0 | -8.6% | 0 |
| latest print Q3 2023 (2023-10-27 to 2023-12-29) | 10 | +13.3% | +8.0% to +18.1% | 0 | 0 | +4.5% | 0 |

3-year (50 dates with one): 7 cleared, 0 beat SPY; range -0.4% to +72.1%

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-09-27) | 11 | +45.1% | +17.8% to +62.1% | 7 | 6 | +17.9% | 7 |
| class CHEAP, legacy tier ACCUMULATE (2024-02-02 to 2024-12-20) | 40 | +31.7% | +17.7% to +63.8% | 18 | 18 | +7.7% | 19 |
| FY23E $18.8 (2024-01-05 to 2024-01-26) | 4 | +21.3% | +17.8% to +26.3% | 0 | 0 | +2.8% | 0 |
| FY24E $13.1 (2024-02-02 to 2024-12-20) | 47 | +35.7% | +17.7% to +63.8% | 25 | 24 | +8.8% | 26 |
| latest print Q3 2023 (2024-01-05 to 2024-01-26) | 4 | +21.3% | +17.8% to +26.3% | 0 | 0 | +2.8% | 0 |
| latest print Q4 2023 (2024-02-02 to 2024-04-19) | 12 | +31.1% | +23.1% to +42.4% | 4 | 5 | -0.0% | 5 |
| latest print Q1 2024 (2024-04-26 to 2024-07-26) | 14 | +24.8% | +17.7% to +32.1% | 0 | 0 | +6.8% | 0 |
| latest print Q2 2024 (2024-08-02 to 2024-10-25) | 13 | +49.1% | +38.1% to +63.8% | 13 | 11 | +19.5% | 13 |
| latest print Q3 2024 (2024-11-01 to 2024-12-20) | 8 | +44.8% | +36.9% to +62.9% | 8 | 8 | +21.1% | 8 |

3-year: none yet

## What stands out in 2022-2026

- **CHEAP on every scored date, and mostly wrong.** All 155 dates with a two-year horizon are CHEAP: median +10.2%, 25 cleared the hurdle, 31 beat SPY, 33 calls held.
- **2022 and 2023: cheap against peak earnings.** None of the 104 dates cleared 15% a year. In 2022 the class rested on revenue growth over depressed quarters; in 2023 on FY2022's $18.83, the
  highest earnings of the whole history. The price of 2023, 8x to 10x that figure, returned +2.5% in two years while SPY did far better.
- **2024 worked on falling earnings.** The same class on FY2023's $13.13 returned a median of about +32% to +45% by tier, and every one of the 21 dates on the Q2 and Q3 2024 prints cleared the hurdle.
  Their two-year horizons end in the price rise of 2026, which no model names.
- **FY2020's nine cents made the class blunt.** From 2022-01-28 the BEAR and XBULL scenarios hold no information (about $0, and up to $3.1 million a share), so the class turns on BASE, BULL and the price alone.
- **One-year view of the unscored dates, provisional:** 47 CHEAP dates from 2024-12-27 to 2025-12-19 returned a median of +32.2% in a year, 39 ahead of SPY; the five FAIR dates of late 2025 returned +51.6%.
  The 34 RICH dates are all of 2026 and have no one-year horizon.

Hypotheses for other tickers and periods, not for this archive: a commodity producer looks cheapest on its last full year's earnings just after a price peak, so a multiple far below its median on record earnings
is a warning rather than a bargain; a near-zero earnings year in the history empties the scenario tails of meaning and should be flagged wherever it occurs. The weekly starts overlap heavily: 155 dates are about
one plateau and one rise, not 155 tests.

# CVX across 2008-2026 (HINDSIGHT)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py CVX` from the archived models and outcomes; nothing was rebuilt. Labels and
hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 887 scored dates overlap heavily:
they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 322 | 165 (51%) | 39% | +23.9% | -8.2 | 42% |
| FAIR | 100 | 14 (14%) | 34% | +21.8% | -21.4 | 37% |
| RICH | 465 | 319 (69%) | 61% | +10.3% | -11.6 | 29% |
| All | 887 | 498 (56%) |  | +18.0% | -11.6 | 35% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 57.83-100.73 | 51/1/0 | -4.8% | +2.1 | 5 | 34 of 52 |
| 2009 | 58.27-78.17 | 53/0/0 | +48.0% | +15.2 | 51 | 52 of 53 |
| 2010 | 67.31-91.25 | 8/19/25 | +47.8% | +20.2 | 45 | 9 of 52 |
| 2011 | 90.01-109.66 | 22/21/9 | +26.5% | -7.0 | 9 | 29 of 52 |
| 2012 | 96.41-117.80 | 10/42/0 | +19.2% | -25.2 | 5 | 5 of 52 |
| 2013 | 110.50-127.56 | 0/7/46 | -13.5% | -41.7 | 0 | 46 of 53 |
| 2014 | 102.38-133.57 | 0/0/52 | -12.6% | -24.7 | 0 | 51 of 52 |
| 2015 | 75.76-112.78 | 0/7/46 | +18.2% | +0.4 | 22 | 26 of 53 |
| 2016 | 82.13-118.42 | 0/1/51 | +29.1% | -7.4 | 15 | 37 of 52 |
| 2017 | 103.11-125.19 | 0/0/52 | +16.4% | -7.0 | 0 | 43 of 52 |
| 2018 | 104.21-133.60 | 0/0/52 | -19.9% | -38.5 | 0 | 52 of 52 |
| 2019 | 110.82-126.42 | 0/0/52 | -5.4% | -53.6 | 0 | 52 of 52 |
| 2020 | 59.39-121.01 | 0/2/51 | +101.5% | +62.0 | 47 | 6 of 53 |
| 2021 | 85.20-118.34 | 23/0/29 | +62.7% | +60.0 | 51 | 23 of 52 |
| 2022 | 125.03-186.46 | 52/0/0 | +2.1% | -31.9 | 0 | 7 of 52 |
| 2023 | 142.95-180.90 | 52/0/0 | +2.5% | -44.8 | 0 | 0 of 52 |
| 2024 | 138.56-165.89 | 51/0/0 | +32.1% | -5.5 | 25 | 26 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 243 | +13.8% | -9.7 | 43% |
| tier ACCUMULATE | 100 | +29.0% | -13.6 | 27% |
| tier WATCHLIST | 85 | +25.4% | +0.1 | 51% |
| tier AVOID | 459 | +10.1% | -11.8 | 29% |
| price below the EPP floor | 111 | +35.6% | -19.2 | 42% |
| price above the EPP floor | 776 | +17.7% | -11.5 | 34% |
| CHEAP on the highest EPS of the history | 170 | +14.2% | -7.5 | 42% |
| CHEAP on a lower EPS | 152 | +28.4% | -8.8 | 41% |
| label holds in every robustness variant | 537 | +12.0% | -10.5 | 31% |
| label changes in some variant | 350 | +25.5% | -13.6 | 39% |

- **CHEAP and RICH beat their base rates, FAIR did not.** CHEAP was right on 51% of its dates against 39% for calling every date CHEAP, RICH on 69%
  against 61%, FAIR on 14% against 34%.
- **CHEAP is two histories.** Before 2022 it held on 132 of 167 dates; in 2022-2024, when every scored date was CHEAP, on 33 of 155.
- **RICH held through the falls of 2014 and 2018 and failed at the 2020 low:** the calls of 2020 held on 6 of 53 dates, with a median two-year return
  of +101.5%.
- **The entry price ranked the returns best (Spearman -0.61), then the P/E percentile (-0.32), the EPP gap (-0.16) and Ratio B (-0.14).** The adjusted
  gap (-0.04) says nothing. The proxy composite (-0.31) has the wrong sign and is wrong inside eleven of seventeen years. Read the year counts with
  care: the end prices of one year's dates overlap, so a lower entry price raises the return by arithmetic. The figure across all dates is the harder
  test.
- **The EPP floor worked once.** In 2008-2010 44 of the 55 dates below it beat SPY; in 2023 and 2024 it was 3 of 56.
- **The tiers do not rank:** WATCHLIST beat SPY most often (51%), then BUY (43%), AVOID (29%) and ACCUMULATE (27%).
- **FY2020's nine cents distorts the models from 2022-01-28.** They count 2020 at the recast $0.09, which empties the BEAR and XBULL scenarios of
  meaning and raises the P/E window. Leaving 2020 out moves 50 of the 259 classes of 2022-2026, all toward RICH. The robustness line in the table
  includes those dates and should not be used.
- **The kind** is CYCLICAL throughout.
- **Not scored yet:** 47 CHEAP dates from late December 2024 returned a median of +32.2% in one year and 39 beat SPY.
- **Hypotheses, to test elsewhere and never to fold into CVX's method:** (1) for an oil major the price paid mattered more than the multiple; (2) a
  near-zero year in the history should be read as missing information, not as a data point.
