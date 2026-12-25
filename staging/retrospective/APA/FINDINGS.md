# APA retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 APA weekly dates from 2008-01-04 to 2009-12-31 (Apache Corporation, NYSE: APA); the later ranges and a section across all years follow at the end. They are **labels and
hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time build, validation outputs, README
section and firewall result were committed and pushed (`155199d26d`), on 2026-12-25. The tables come from `retro/generators/apa/findings_tables.py`. Weekly
dates overlap: 105 rows are about one price cycle, not 105 tests.

## Overall

- The 2-year call held on 58 of 105 dates: CHEAP on 26 of 37, RICH on 22 of 50, FAIR on 10 of 18.
- Two years later the stock stood nearest the BEAR scenario on 55 dates, BULL on 28 and BASE on 22.
- 42 dates cleared the 15%/yr hurdle over two years, all between 2008-10-10 and 2009-07-31; 51 beat SPY.
- Over three years 1 of 2008's dates and 6 of 2009's cleared it.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2008-01-04 to 2008-05-16) | 5 | -0.2% | -33.5% to +5.3% | 0 | 3 | -23.7% | 2 |
| class RICH, legacy tier BUY (2008-01-18 to 2008-01-25) | 2 | +13.7% | +13.5% to +13.7% | 0 | 2 | -9.7% | 0 |
| class CHEAP, legacy tier BUY (2008-02-08 to 2008-12-26) | 29 | -4.1% | -24.5% to +85.8% | 11 | 19 | -8.9% | 19 |
| class CHEAP, legacy tier ACCUMULATE (2008-03-14 to 2008-03-14) | 1 | -8.0% | -8.0% to -8.0% | 0 | 0 | -24.7% | 0 |
| class FAIR, legacy tier ACCUMULATE (2008-03-28 to 2008-07-03) | 11 | -31.5% | -36.9% to -16.4% | 0 | 0 | -29.4% | 5 |
| class RICH, legacy tier WATCHLIST (2008-04-18 to 2008-04-25) | 2 | -19.4% | -25.3% to -19.4% | 0 | 0 | -32.6% | 2 |
| class FAIR, legacy tier BUY (2008-07-11 to 2008-09-19) | 2 | -21.0% | -28.5% to -21.0% | 0 | 0 | -19.4% | 0 |
| FY07E $7.64 (FY06's) (2008-01-04 to 2008-02-01) | 5 | +5.3% | -0.2% to +13.7% | 0 | 5 | -14.6% | 0 |
| FY08E $8.39 (FY07's) (2008-02-08 to 2008-12-26) | 47 | -14.2% | -36.9% to +85.8% | 11 | 19 | -16.0% | 28 |
| latest print Q3 2007 (2008-01-04 to 2008-02-01) | 5 | +5.3% | -0.2% to +13.7% | 0 | 5 | -14.6% | 0 |
| latest print Q4 2007 (2008-02-08 to 2008-04-25) | 12 | -8.0% | -25.3% to -2.1% | 0 | 6 | -24.6% | 11 |
| latest print Q1 2008 (2008-05-02 to 2008-07-25) | 13 | -31.5% | -36.9% to -14.2% | 0 | 0 | -29.4% | 4 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | -13.4% | -21.0% to +53.8% | 3 | 5 | -11.1% | 5 |
| latest print Q3 2008 (2008-10-31 to 2008-12-26) | 9 | +57.8% | +24.2% to +85.8% | 8 | 8 | +33.8% | 8 |

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-02-13) | 7 | +54.7% | +49.9% to +70.3% | 7 | 4 | +33.4% | 7 |
| class RICH, legacy tier BUY (2009-02-20 to 2009-10-02) | 27 | +65.2% | -9.5% to +131.6% | 23 | 21 | +49.4% | 4 |
| class FAIR, legacy tier BUY (2009-07-31 to 2009-09-04) | 5 | +20.1% | +16.3% to +48.8% | 1 | 2 | +31.9% | 5 |
| class RICH, legacy tier ACCUMULATE (2009-09-18 to 2009-12-31) | 13 | +2.6% | -13.8% to +12.8% | 0 | 0 | +15.9% | 13 |
| class RICH, legacy tier WATCHLIST (2009-12-24 to 2009-12-24) | 1 | -11.9% | -11.9% to -11.9% | 0 | 0 | +6.4% | 1 |
| FY08E $8.39 (FY07's) (2009-01-02 to 2009-02-13) | 7 | +54.7% | +49.9% to +70.3% | 7 | 4 | +33.4% | 7 |
| FY09E $8.39 (FY07's) (2009-02-20 to 2009-12-31) | 46 | +46.7% | -13.8% to +131.6% | 24 | 23 | +31.9% | 23 |
| latest print Q3 2008 (2009-01-02 to 2009-02-13) | 7 | +54.7% | +49.9% to +70.3% | 7 | 4 | +33.4% | 7 |
| latest print Q4 2008 (2009-02-20 to 2009-04-24) | 10 | +92.7% | +78.9% to +131.6% | 10 | 10 | +60.1% | 0 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +62.3% | +41.3% to +85.6% | 13 | 11 | +40.3% | 0 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +5.5% | -13.8% to +48.8% | 1 | 2 | +27.8% | 13 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +3.4% | -11.9% to +12.8% | 0 | 0 | +17.8% | 10 |

## Reading it (hypotheses)

- **CHEAP from October 2008 was the useful call.** The 19 CHEAP dates from 2008-10-10 to 2009-02-13, at 7.5x to 9.8x FY07 earnings, returned +24% to +86% over two
  years and 18 of them cleared the hurdle.
- **CHEAP before that was not.** The other 18 CHEAP dates, February to early October 2008, returned -25% to +10% and none cleared the hurdle; those that
  "held" did so by losing less than SPY. BASE growth of about +50%/yr came from one quarter's revenue at rising oil prices.
- **RICH at the 2009 low was the costliest call.** On all 23 dates of the Q4 2008 and Q1 2009 prints (2009-02-20 to 07-24) the class read RICH, at 6.4x to 10.1x,
  because falling revenue set BASE growth at -39% to -52%/yr. They returned +41% to +132%, and none held. The tier, which follows Ratio B, said BUY on all 23.
- **RICH held again from August 2009:** all 18 RICH dates from 2009-08-21 to the end of the year, at 10.6x to 12.5x.
- **The FY2008 exclusion.** On the company's $11.22, 39 of 2009's RICH dates would have read CHEAP or FAIR: right for the first half, wrong from
  September. This is not evidence for changing the rule.
- **The question for other tickers:** whether one quarter's revenue growth, for a producer whose revenue is mostly price, turns the class at the
  wrong end of a cycle. To be tested elsewhere, never tuned here.

## 2010-2013 (209 dates)

Scored on 2026-12-25, only after the point-in-time build, validation outputs, README section and firewall result were committed and pushed (`bb6a5d5702`). Labels
and hypotheses, as above. The 209 rows are about one long decline, not 209 tests.

- **No date cleared the 15%/yr hurdle over two or three years, and none beat SPY.** Two-year total returns run from -53.5% to +24.3%, and trail SPY by 18 to 73 points.
- The two-year call held on 76 of 209 dates: RICH on 76 of 76, CHEAP on 0 of 112, FAIR on 0 of 21.
- Two years later the stock stood nearest the BEAR scenario on 148 dates, BASE on 38 and BULL on 23.

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2010-01-08 to 2010-01-15) | 2 | -7.8% | -12.7% to -7.8% | 0 | 0 | +3.8% | 2 |
| class RICH, legacy tier ACCUMULATE (2010-01-22 to 2010-02-12) | 4 | +4.0% | -3.9% to +6.8% | 0 | 0 | +10.6% | 4 |
| class FAIR, legacy tier WATCHLIST (2010-02-19 to 2010-11-26) | 12 | -10.3% | -28.2% to +8.8% | 0 | 0 | -0.3% | 0 |
| class CHEAP, legacy tier WATCHLIST (2010-03-19 to 2010-03-19) | 1 | +8.0% | +8.0% to +8.0% | 0 | 0 | +5.6% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2010-03-26 to 2010-10-15) | 3 | -13.7% | -16.8% to +4.0% | 0 | 0 | -8.6% | 0 |
| class CHEAP, legacy tier BUY (2010-04-30 to 2010-10-29) | 25 | -6.3% | -17.2% to +6.8% | 0 | 0 | +3.2% | 0 |
| class RICH, legacy tier AVOID (2010-12-03 to 2010-12-31) | 5 | -32.6% | -34.3% to -31.4% | 0 | 0 | -22.8% | 5 |
| FY09E $8.39 (FY07's) (2010-01-08 to 2010-02-12) | 6 | +0.4% | -12.7% to +6.8% | 0 | 0 | +9.0% | 6 |
| FY10E $8.39 (FY07's) (2010-02-19 to 2010-12-31) | 46 | -7.8% | -34.3% to +8.8% | 0 | 0 | +0.4% | 5 |
| latest print Q3 2009 (2010-01-08 to 2010-02-12) | 6 | +0.4% | -12.7% to +6.8% | 0 | 0 | +9.0% | 6 |
| latest print Q4 2009 (2010-02-19 to 2010-04-23) | 10 | +0.7% | -16.1% to +8.8% | 0 | 0 | +2.4% | 0 |
| latest print Q1 2010 (2010-04-30 to 2010-07-16) | 12 | -6.3% | -11.3% to +6.8% | 0 | 0 | +10.4% | 0 |
| latest print Q2 2010 (2010-07-22 to 2010-10-29) | 15 | -7.0% | -17.2% to -0.3% | 0 | 0 | -1.9% | 0 |
| latest print Q3 2010 (2010-11-05 to 2010-12-31) | 9 | -31.4% | -34.3% to -24.4% | 0 | 0 | -21.3% | 5 |

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-04-08) | 9 | -33.8% | -41.7% to -26.0% | 0 | 0 | -29.2% | 9 |
| class RICH, legacy tier WATCHLIST (2011-02-18 to 2011-04-29) | 8 | -39.6% | -44.1% to -34.9% | 0 | 0 | -29.9% | 8 |
| class FAIR, legacy tier ACCUMULATE (2011-05-06 to 2011-07-29) | 9 | -31.9% | -37.7% to -28.1% | 0 | 0 | -34.1% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2011-06-10 to 2011-06-24) | 3 | -26.2% | -28.0% to -25.0% | 0 | 0 | -30.4% | 0 |
| class RICH, legacy tier ACCUMULATE (2011-07-22 to 2011-07-22) | 1 | -33.6% | -33.6% to -33.6% | 0 | 0 | -36.7% | 1 |
| class CHEAP, legacy tier BUY (2011-08-05 to 2011-12-30) | 22 | -5.2% | -21.6% to +9.0% | 0 | 0 | -15.2% | 0 |
| FY10E $8.39 (FY07's) (2011-01-07 to 2011-02-11) | 6 | -28.9% | -35.1% to -26.0% | 0 | 0 | -26.8% | 6 |
| FY11E $8.46 (FY10's) (2011-02-18 to 2011-12-30) | 46 | -25.0% | -44.1% to +9.0% | 0 | 0 | -27.4% | 12 |
| latest print Q3 2010 (2011-01-07 to 2011-02-11) | 6 | -28.9% | -35.1% to -26.0% | 0 | 0 | -26.8% | 6 |
| latest print Q4 2010 (2011-02-18 to 2011-04-21) | 10 | -39.6% | -43.1% to -34.9% | 0 | 0 | -30.0% | 10 |
| latest print Q1 2011 (2011-04-29 to 2011-07-29) | 14 | -31.8% | -44.1% to -25.0% | 0 | 0 | -34.1% | 2 |
| latest print Q2 2011 (2011-08-05 to 2011-10-28) | 13 | -10.0% | -21.6% to +7.8% | 0 | 0 | -16.6% | 0 |
| latest print Q3 2011 (2011-11-04 to 2011-12-30) | 9 | -4.1% | -12.9% to +9.0% | 0 | 0 | -15.1% | 0 |

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | -0.6% | -25.9% to +24.3% | 0 | 0 | +1.1% | 0 |
| FY11E $8.46 (FY10's) (2012-01-06 to 2012-02-10) | 6 | -11.4% | -21.8% to -7.7% | 0 | 0 | -14.8% | 0 |
| FY12E $11.47 (FY11's) (2012-02-17 to 2012-12-28) | 46 | +0.4% | -25.9% to +24.3% | 0 | 0 | +2.4% | 0 |
| latest print Q3 2011 (2012-01-06 to 2012-02-10) | 6 | -11.4% | -21.8% to -7.7% | 0 | 0 | -14.8% | 0 |
| latest print Q4 2011 (2012-02-17 to 2012-04-27) | 11 | -19.2% | -25.9% to -5.2% | 0 | 0 | -18.1% | 0 |
| latest print Q1 2012 (2012-05-04 to 2012-07-27) | 13 | +15.5% | -0.6% to +24.3% | 0 | 0 | +2.4% | 0 |
| latest print Q2 2012 (2012-08-03 to 2012-10-26) | 13 | +11.3% | -14.4% to +20.7% | 0 | 0 | +3.5% | 0 |
| latest print Q3 2012 (2012-11-02 to 2012-12-28) | 9 | -14.6% | -24.5% to +0.4% | 0 | 0 | +13.4% | 0 |

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-02-08) | 6 | -22.0% | -24.6% to -17.2% | 0 | 0 | +2.9% | 0 |
| class RICH, legacy tier AVOID (2013-02-15 to 2013-12-31) | 47 | -38.5% | -53.5% to +4.6% | 0 | 0 | -14.3% | 47 |
| FY12E $11.47 (FY11's) (2013-01-04 to 2013-02-08) | 6 | -22.0% | -24.6% to -17.2% | 0 | 0 | +2.9% | 0 |
| FY13E $4.92 (FY12's) (2013-02-15 to 2013-12-31) | 47 | -38.5% | -53.5% to +4.6% | 0 | 0 | -14.3% | 47 |
| latest print Q3 2012 (2013-01-04 to 2013-02-08) | 6 | -22.0% | -24.6% to -17.2% | 0 | 0 | +2.9% | 0 |
| latest print Q4 2012 (2013-02-15 to 2013-05-03) | 12 | -9.8% | -20.7% to +4.6% | 0 | 0 | +9.0% | 12 |
| latest print Q1 2013 (2013-05-10 to 2013-07-26) | 12 | -28.0% | -42.7% to -19.1% | 0 | 0 | -10.3% | 12 |
| latest print Q2 2013 (2013-08-02 to 2013-11-01) | 14 | -45.4% | -53.5% to -38.1% | 0 | 0 | -27.0% | 14 |
| latest print Q3 2013 (2013-11-08 to 2013-12-31) | 9 | -45.6% | -48.3% to -43.9% | 0 | 0 | -37.0% | 9 |

### Reading it (hypotheses)

- **CHEAP was wrong on all 112 dates.** The largest block is 2012 with the first six weeks of 2013: 58 dates in a row, 41 of them (from May 2012) at 6.6x to 8.1x FY2011's $11.47. A low multiple of a record year was
  the market pricing lower earnings: FY2012's came in at $4.92.
- **RICH was right on all 76,** for two different reasons: the price ran ahead of flat earnings (January and February 2010, and December 2010 to July 2011 at $115 to $133: 29 dates), and the
  earnings fell (47 dates from February 2013).
- **FY2012 kept at GAAP decided 47 of those 76.** On FY2011's $11.47 all 47 would have read CHEAP, and none would have held. The rule kept the year at 52% against
  its line of 50%, so this is luck as much as method, and no evidence for the rule.
- **The company's adjusted $5.59 for FY2009** would have turned 29 dates between February 2010 and July 2011 to RICH, the class that held. One stock, one cycle: not a reason to change the rule.
- **The question for other tickers:** when a commodity producer's P/E falls below the 10th percentile of its own range just after a record year, is that a warning
  about earnings and not a bargain? In 2008-2009 the same reading (CHEAP at 7.5x to 9.8x from October 2008) paid. To be tested elsewhere, never tuned here.

## 2014-2017 (208 dates)

Scored on 2026-12-25, only after the point-in-time build, validation outputs, README section and firewall result were committed and pushed (`e50ff0a7d6`). Labels
and hypotheses, as above. The 208 rows are about one long decline, not 208 tests.

- **One date cleared the 15%/yr hurdle over two years** (2016-01-15, at $35.33) **and two beat SPY** (December 2014). None did either over three years. Two-year total returns run from -57.0% to +39.1%; 24 dates are positive.
- The two-year call held on 183 of 208 dates: RICH on 182 of 184, CHEAP on 1 of 9, FAIR on 0 of 15.
- Two years later the stock stood nearest the BASE scenario on 159 dates, BULL on 23, XBULL on 13 and BEAR on 13.

### 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 50 | -38.0% | -56.0% to +11.0% | 0 | 1 | -42.6% | 49 |
| class RICH, legacy tier WATCHLIST (2014-12-12 to 2014-12-12) | 1 | +21.9% | +21.9% to +21.9% | 0 | 1 | -7.2% | 0 |
| FY13E $4.92 (FY12's) (2014-01-10 to 2014-02-07) | 5 | -49.8% | -56.0% to -44.5% | 0 | 0 | -36.1% | 5 |
| FY14E $5.50 (FY13's) (2014-02-14 to 2014-07-11) | 22 | -38.9% | -53.8% to -33.8% | 0 | 0 | -44.8% | 22 |
| FY14E $5.97 (FY13's) (2014-07-18 to 2014-12-26) | 24 | -22.3% | -48.3% to +21.9% | 0 | 2 | -37.6% | 22 |
| latest print Q3 2013 (2014-01-10 to 2014-02-07) | 5 | -49.8% | -56.0% to -44.5% | 0 | 0 | -36.1% | 5 |
| latest print Q4 2013 (2014-02-14 to 2014-05-02) | 12 | -36.7% | -53.8% to -33.8% | 0 | 0 | -39.7% | 12 |
| latest print Q1 2014 (2014-05-09 to 2014-07-25) | 12 | -41.1% | -47.0% to -33.9% | 0 | 0 | -51.7% | 12 |
| latest print Q2 2014 (2014-08-01 to 2014-10-31) | 14 | -35.7% | -48.3% to -12.4% | 0 | 0 | -49.6% | 14 |
| latest print Q3 2014 (2014-11-07 to 2014-12-26) | 8 | +6.0% | -22.3% to +21.9% | 0 | 2 | -18.5% | 6 |

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-07-10) | 28 | -13.1% | -25.8% to +6.0% | 0 | 0 | -10.4% | 28 |
| class RICH, legacy tier WATCHLIST (2015-07-17 to 2015-12-31) | 17 | -1.9% | -15.3% to +13.4% | 0 | 0 | +9.5% | 17 |
| class RICH, legacy tier ACCUMULATE (2015-08-21 to 2015-10-02) | 3 | -2.4% | -4.0% to +12.0% | 0 | 0 | +26.8% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2015-09-11 to 2015-09-25) | 3 | +11.7% | +3.9% to +23.2% | 0 | 0 | +35.5% | 0 |
| class FAIR, legacy tier ACCUMULATE (2015-12-11 to 2015-12-18) | 2 | -1.7% | -1.8% to -1.7% | 0 | 0 | +14.7% | 0 |
| FY14E $5.97 (FY13's) (2015-01-02 to 2015-02-06) | 6 | +2.6% | -12.4% to +6.0% | 0 | 0 | -12.5% | 6 |
| FY15E $5.97 (FY13's) (2015-02-13 to 2015-12-31) | 47 | -9.0% | -25.8% to +23.2% | 0 | 0 | +4.0% | 42 |
| latest print Q3 2014 (2015-01-02 to 2015-02-06) | 6 | +2.6% | -12.4% to +6.0% | 0 | 0 | -12.5% | 6 |
| latest print Q4 2014 (2015-02-13 to 2015-05-01) | 12 | -13.3% | -25.8% to -11.1% | 0 | 0 | -13.9% | 12 |
| latest print Q1 2015 (2015-05-08 to 2015-07-31) | 13 | -13.3% | -20.3% to +13.4% | 0 | 0 | -3.4% | 13 |
| latest print Q2 2015 (2015-08-07 to 2015-10-30) | 13 | -2.4% | -9.2% to +23.2% | 0 | 0 | +21.6% | 10 |
| latest print Q3 2015 (2015-11-06 to 2015-12-31) | 9 | -1.8% | -15.3% to +0.1% | 0 | 0 | +7.4% | 7 |

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2016-01-08 to 2016-02-12) | 3 | +30.8% | +9.8% to +39.1% | 1 | 0 | +29.9% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2016-01-22 to 2016-02-19) | 3 | +9.9% | +7.4% to +26.1% | 0 | 0 | +19.3% | 0 |
| class RICH, legacy tier ACCUMULATE (2016-01-29 to 2016-02-26) | 2 | +14.4% | -3.8% to +14.4% | 0 | 0 | +15.0% | 2 |
| class RICH, legacy tier WATCHLIST (2016-03-04 to 2016-04-01) | 2 | -14.8% | -23.4% to -14.8% | 0 | 0 | -6.1% | 2 |
| class RICH, legacy tier AVOID (2016-03-11 to 2016-12-30) | 42 | -21.1% | -57.0% to -5.0% | 0 | 0 | -23.9% | 42 |
| FY15E $5.97 (FY13's) (2016-01-08 to 2016-02-19) | 7 | +14.4% | +7.4% to +39.1% | 1 | 0 | +22.5% | 2 |
| FY16E $5.97 (FY13's) (2016-02-26 to 2016-02-26) | 1 | -3.8% | -3.8% to -3.8% | 0 | 0 | +15.0% | 1 |
| FY16E $4.74 (FY13's) (2016-03-04 to 2016-07-29) | 22 | -19.0% | -29.2% to -10.5% | 0 | 0 | -20.8% | 22 |
| FY16E $1.00 (FY12's) (2016-08-05 to 2016-12-30) | 22 | -24.5% | -57.0% to -5.0% | 0 | 0 | -30.3% | 22 |
| latest print Q3 2015 (2016-01-08 to 2016-02-19) | 7 | +14.4% | +7.4% to +39.1% | 1 | 0 | +22.5% | 2 |
| latest print Q4 2015 (2016-02-26 to 2016-04-29) | 10 | -20.4% | -23.8% to -3.8% | 0 | 0 | -9.5% | 10 |
| latest print Q1 2016 (2016-05-06 to 2016-07-29) | 13 | -17.3% | -29.2% to -10.5% | 0 | 0 | -22.5% | 13 |
| latest print Q2 2016 (2016-08-05 to 2016-10-28) | 13 | -20.1% | -35.1% to -5.0% | 0 | 0 | -29.2% | 13 |
| latest print Q3 2016 (2016-11-04 to 2016-12-30) | 9 | -43.0% | -57.0% to -32.3% | 0 | 0 | -35.5% | 9 |

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-10-27) | 29 | -40.3% | -52.0% to -22.7% | 0 | 0 | -26.0% | 29 |
| class FAIR, legacy tier BUY (2017-05-05 to 2017-07-28) | 13 | -36.6% | -48.2% to -31.3% | 0 | 0 | -24.0% | 0 |
| class RICH, legacy tier WATCHLIST (2017-09-08 to 2017-12-29) | 10 | -39.6% | -46.0% to -33.4% | 0 | 0 | -31.6% | 10 |
| FY16E $1.00 (FY12's) (2017-01-06 to 2017-02-17) | 7 | -44.8% | -52.0% to -36.3% | 0 | 0 | -35.1% | 7 |
| FY17E $1.00 (FY12's) (2017-02-24 to 2017-12-29) | 45 | -38.2% | -48.2% to -22.7% | 0 | 0 | -25.5% | 32 |
| latest print Q3 2016 (2017-01-06 to 2017-02-17) | 7 | -44.8% | -52.0% to -36.3% | 0 | 0 | -35.1% | 7 |
| latest print Q4 2016 (2017-02-24 to 2017-04-28) | 10 | -28.6% | -33.6% to -22.7% | 0 | 0 | -23.6% | 10 |
| latest print Q1 2017 (2017-05-05 to 2017-07-28) | 13 | -36.6% | -48.2% to -31.3% | 0 | 0 | -24.0% | 0 |
| latest print Q2 2017 (2017-08-04 to 2017-10-27) | 13 | -41.8% | -46.5% to -36.2% | 0 | 0 | -24.8% | 13 |
| latest print Q3 2017 (2017-11-03 to 2017-12-29) | 9 | -40.1% | -46.0% to -33.4% | 0 | 0 | -32.0% | 9 |

### Reading it (hypotheses)

- **RICH was right on 182 of 184 dates,** the two misses in December 2014. That says less than it seems: the stock trailed SPY on all but two dates of the range, so almost any RICH call held.
- **The class was right for reasons the model did not measure well.** In 2015 and early 2016 it read RICH at 6x to 8x FY2013's earnings because BASE carried a halving of revenue forward. From August 2016 it read RICH because the only
  usable year on the new accounting method had earned $1.00.
- **FY2012 kept at its restated $1.00 decided the last 45 dates.** With the year left out, FY2011's $4.48 would have made all 45 (2017-02-24 to 2017-12-29) CHEAP, and every one lost 23% to 48% over two years. The rule for restated years
  was fixed before scoring; that it happened to give the better label is luck as much as method, and no evidence for the rule.
- **The lowest prices were the least bad entries, and the classes caught them only in part.** The 30 dates from August 2015 to February 2016 returned -15% to +39% over two years against a median near -40% in 2014 and 2017. Nine of them read CHEAP; one held.
- **A divestiture gain made the 13 FAIR dates.** Q1 2017's revenue growth of +73% held $341M of gains; BASE at +72% a year gave tier BUY at about 50x, and all 13 lost 31% to 48%. Whether gains on asset sales belong in the growth that BASE carries forward is a question for other tickers, never to be tuned here.
- **Across 2010-2017** CHEAP held on 1 of 121 dates and RICH on 258 of 260. It is one stock in one commodity cycle.

## 2018-2021 (209 dates)

Scored on 2026-12-25, only after the point-in-time build, validation outputs, README section and firewall result were committed and pushed (`fa0de78b55`). Labels
and hypotheses, as above. The 209 rows are about one collapse and one recovery, not 209 tests.

- **The range splits at February 2020.** None of the 112 dates to 2020-02-21 cleared the 15%/yr hurdle over two years or beat SPY; of the 97 dates after it, 96 cleared it and 96 beat SPY. Two-year total returns run from -83.0% to +761.5%.
- The two-year call held on 121 of 209 dates: CHEAP on 82 of 135, RICH on 39 of 53, FAIR on 0 of 21.
- Two years later the stock stood nearest the BASE scenario on 82 dates, BEAR on 64, BULL on 47 and XBULL on 16.
- Over three years 99 dates cleared the hurdle and 120 beat SPY: none of 2018's, 25 and 30 of 2019's, 49 and 53 of 2020's, 25 and 37 of 2021's.

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2018-01-05 to 2018-02-02) | 3 | -31.2% | -40.3% to -25.3% | 0 | 0 | -40.2% | 0 |
| class RICH, legacy tier AVOID (2018-01-12 to 2018-07-27) | 9 | -66.1% | -69.9% to -27.1% | 0 | 0 | -56.3% | 9 |
| class CHEAP, legacy tier ACCUMULATE (2018-02-09 to 2018-02-09) | 1 | -19.1% | -19.1% to -19.1% | 0 | 0 | -26.5% | 0 |
| class FAIR, legacy tier ACCUMULATE (2018-02-16 to 2018-02-16) | 1 | -23.0% | -23.0% to -23.0% | 0 | 0 | -28.4% | 0 |
| class FAIR, legacy tier BUY (2018-02-23 to 2018-03-23) | 5 | -67.3% | -83.0% to -15.9% | 0 | 0 | -24.7% | 0 |
| class RICH, legacy tier BUY (2018-03-29 to 2018-04-27) | 3 | -79.5% | -82.2% to -69.4% | 0 | 0 | -36.1% | 3 |
| class RICH, legacy tier ACCUMULATE (2018-04-13 to 2018-04-20) | 2 | -74.4% | -75.3% to -74.4% | 0 | 0 | -40.9% | 2 |
| class RICH, legacy tier WATCHLIST (2018-05-04 to 2018-06-15) | 6 | -64.5% | -66.7% to -53.8% | 0 | 0 | -45.4% | 6 |
| class CHEAP, legacy tier BUY (2018-08-03 to 2018-12-28) | 22 | -62.3% | -76.3% to -39.1% | 0 | 0 | -57.1% | 0 |
| FY17E $1.00 (FY12's) (2018-01-05 to 2018-02-16) | 7 | -27.1% | -40.3% to -19.1% | 0 | 0 | -40.2% | 2 |
| FY18E $1.00 (FY12's) (2018-02-23 to 2018-12-28) | 45 | -66.7% | -83.0% to -15.9% | 0 | 0 | -54.7% | 18 |
| latest print Q3 2017 (2018-01-05 to 2018-02-16) | 7 | -27.1% | -40.3% to -19.1% | 0 | 0 | -40.2% | 2 |
| latest print Q4 2017 (2018-02-23 to 2018-04-27) | 10 | -74.4% | -83.0% to -15.9% | 0 | 0 | -30.6% | 5 |
| latest print Q1 2018 (2018-05-04 to 2018-07-27) | 13 | -65.9% | -69.9% to -53.8% | 0 | 0 | -50.3% | 13 |
| latest print Q2 2018 (2018-08-03 to 2018-10-26) | 13 | -70.3% | -76.3% to -59.6% | 0 | 0 | -57.9% | 0 |
| latest print Q3 2018 (2018-11-02 to 2018-12-28) | 9 | -59.3% | -71.6% to -39.1% | 0 | 0 | -54.7% | 0 |

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-10-25) | 23 | -17.8% | -47.5% to +30.0% | 0 | 0 | -40.9% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2019-02-01 to 2019-10-18) | 7 | -24.4% | -50.3% to +22.9% | 0 | 0 | -50.9% | 0 |
| class FAIR, legacy tier BUY (2019-03-01 to 2019-04-18) | 7 | -45.0% | -49.7% to -34.3% | 0 | 0 | -61.6% | 0 |
| class FAIR, legacy tier ACCUMULATE (2019-05-03 to 2019-09-13) | 4 | -22.3% | -30.3% to -14.5% | 0 | 0 | -46.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2019-09-20 to 2019-12-06) | 3 | -7.0% | -24.2% to +31.6% | 0 | 0 | -33.0% | 3 |
| class RICH, legacy tier WATCHLIST (2019-11-01 to 2019-12-13) | 6 | +22.5% | +15.3% to +27.4% | 0 | 0 | -15.0% | 6 |
| class RICH, legacy tier AVOID (2019-12-20 to 2019-12-27) | 2 | +8.9% | +7.9% to +8.9% | 0 | 0 | -8.2% | 2 |
| FY18E $1.00 (FY12's) (2019-01-04 to 2019-02-22) | 8 | -42.8% | -50.3% to -36.6% | 0 | 0 | -56.3% | 0 |
| FY19E $1.00 (FY12's) (2019-03-01 to 2019-12-27) | 44 | -16.1% | -49.7% to +31.6% | 0 | 0 | -32.1% | 11 |
| latest print Q3 2018 (2019-01-04 to 2019-02-22) | 8 | -42.8% | -50.3% to -36.6% | 0 | 0 | -56.3% | 0 |
| latest print Q4 2018 (2019-03-01 to 2019-04-26) | 9 | -42.7% | -49.7% to -24.0% | 0 | 0 | -61.1% | 0 |
| latest print Q1 2019 (2019-05-03 to 2019-07-26) | 13 | -20.9% | -30.3% to -15.3% | 0 | 0 | -44.7% | 0 |
| latest print Q2 2019 (2019-08-02 to 2019-10-25) | 13 | -10.5% | -24.2% to +30.0% | 0 | 0 | -22.7% | 2 |
| latest print Q3 2019 (2019-11-01 to 2019-12-27) | 9 | +20.6% | +7.9% to +31.6% | 0 | 0 | -15.0% | 9 |

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-10-30) | 22 | +157.3% | -7.7% to +456.7% | 14 | 14 | +120.9% | 8 |
| class CHEAP, legacy tier BUY (2020-02-28 to 2020-12-31) | 31 | +245.9% | +44.3% to +761.5% | 31 | 30 | +150.6% | 31 |
| FY19E $1.00 (FY12's) (2020-01-03 to 2020-02-21) | 8 | +14.4% | -7.7% to +22.5% | 0 | 0 | -18.9% | 8 |
| FY20E $1.00 (FY12's) (2020-02-28 to 2020-12-31) | 45 | +239.0% | +44.3% to +761.5% | 45 | 44 | +153.0% | 31 |
| latest print Q3 2019 (2020-01-03 to 2020-02-21) | 8 | +14.4% | -7.7% to +22.5% | 0 | 0 | -18.9% | 8 |
| latest print Q4 2019 (2020-02-28 to 2020-05-01) | 10 | +418.5% | +44.3% to +761.5% | 10 | 9 | +208.8% | 10 |
| latest print Q1 2020 (2020-05-08 to 2020-07-24) | 12 | +203.3% | +132.0% to +345.4% | 12 | 12 | +131.8% | 12 |
| latest print Q2 2020 (2020-07-31 to 2020-10-30) | 14 | +224.9% | +107.8% to +456.7% | 14 | 14 | +185.4% | 0 |
| latest print Q3 2020 (2020-11-06 to 2020-12-31) | 9 | +234.3% | +164.7% to +482.6% | 9 | 9 | +171.1% | 9 |

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2021-01-08 to 2021-12-31) | 50 | +90.1% | +30.9% to +227.2% | 49 | 50 | +98.7% | 50 |
| class FAIR, legacy tier ACCUMULATE (2021-03-05 to 2021-03-05) | 1 | +81.2% | +81.2% to +81.2% | 1 | 1 | +76.8% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2021-03-12 to 2021-03-12) | 1 | +74.0% | +74.0% to +74.0% | 1 | 1 | +93.6% | 1 |
| FY20E $1.00 (FY12's) (2021-01-08 to 2021-02-19) | 7 | +165.3% | +116.9% to +227.2% | 7 | 7 | +139.6% | 7 |
| FY21E $1.00 (FY12's) (2021-02-26 to 2021-12-31) | 45 | +72.4% | +30.9% to +184.1% | 44 | 45 | +89.0% | 44 |
| latest print Q3 2020 (2021-01-08 to 2021-02-19) | 7 | +165.3% | +116.9% to +227.2% | 7 | 7 | +139.6% | 7 |
| latest print Q4 2020 (2021-02-26 to 2021-04-30) | 10 | +96.5% | +68.0% to +134.7% | 10 | 10 | +116.2% | 9 |
| latest print Q1 2021 (2021-05-07 to 2021-07-30) | 13 | +65.7% | +49.0% to +121.8% | 13 | 13 | +89.0% | 13 |
| latest print Q2 2021 (2021-08-06 to 2021-10-29) | 13 | +118.0% | +58.2% to +184.1% | 13 | 13 | +98.7% | 13 |
| latest print Q3 2021 (2021-11-05 to 2021-12-31) | 9 | +44.2% | +30.9% to +51.7% | 8 | 9 | +48.2% | 9 |

### Reading it (hypotheses)

- **CHEAP carried no timing.** It lost on all 23 of its dates in 2018 and failed on all 30 in 2019, then held on all 82 from 2020-02-28. The label was the same; the oil price cycle was not.
- **The ten dates of the crash were called CHEAP on a stale figure.** Those from 2020-02-28 to 05-01 read CHEAP on Q4 2019's revenue (-3.9%), the last quarter before the fall, and returned +44% to +762%. When the fall reached the figures (Q2 2020, -63.2%) the class turned RICH on 14 dates
  at $8 to $16, and all 14 at least doubled. BASE on the last quarter's growth was wrong at the low for the reason it was right before it.
- **Below $15 every date paid:** 36 dates, 26 CHEAP and 10 RICH, returned at least +132% over two years. The tier (BUY) and the EPP floor said so on the 26, the 10 were AVOID.
- **RICH was right on all 31 of its dates in 2018 and 2019** and on 8 of 22 in 2020.
- **FY2012's anchor, again:** with the year left out (FY2011's $4.48) 73 classes change, 69 to CHEAP: 48 of them in 2018 and 2019, where none beat SPY, and 20 in 2020, where 14 did. RICH would shrink to 2 dates and the class would say CHEAP almost everywhere. Neither anchor measured what the company earned in these years.
- **Across 2010-2021** CHEAP held on 83 of 256 dates and RICH on 297 of 313. It is one stock in one commodity cycle.

## 2022-2026 (259 dates)

Scored on 2026-12-25, only after the point-in-time build, validation outputs, README section and firewall result were committed and pushed (`7bbb29629b`). Labels
and hypotheses, as above. The 155 dates to 2024-12-20 have a 2-year horizon; the 104 after them have none yet, and 52 of those have a 1-year one. The rows are one fall and one
recovery, not 155 tests.

- **The two-year call held on 28 of 155 dates:** CHEAP on 28 of 150, FAIR on 0 of 5. No RICH date has two years yet.
- **2022 and 2023 were wrong almost without exception:** CHEAP on 99 of 104 dates, right once. None cleared the 15%/yr hurdle, and the median two-year return was -19.1% and -41.0%.
- **2024 turned:** from May the same CHEAP began to clear the hurdle, and all 21 dates from 2024-08-02 did (+37.5% to +137.4%).
- **RICH since August 2025 has been wrong so far:** the 20 dates with a 1-year return made +58.0% to +137.6% and all beat SPY. The 32 dates without a result include the last one, 2026-12-18 (RICH, ACCUMULATE, $40.28).

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-12-30) | 52 | -18.8% | -50.4% to +21.2% | 0 | 1 | -12.3% | 1 |
| FY21E $1.00 (FY12's) (2022-01-07 to 2022-02-18) | 7 | +2.6% | -7.4% to +21.2% | 0 | 1 | +14.6% | 1 |
| FY22E $2.59 (FY21's) (2022-02-23 to 2022-12-30) | 45 | -22.1% | -50.4% to +4.2% | 0 | 0 | -13.8% | 0 |
| latest print Q3 2021 (2022-01-07 to 2022-02-18) | 7 | +2.6% | -7.4% to +21.2% | 0 | 1 | +14.6% | 1 |
| latest print Q4 2021 (2022-02-23 to 2022-04-29) | 10 | -14.5% | -19.5% to +3.1% | 0 | 0 | -11.3% | 0 |
| latest print Q1 2022 (2022-05-06 to 2022-07-29) | 13 | -21.3% | -35.8% to +4.2% | 0 | 0 | -9.3% | 0 |
| latest print Q2 2022 (2022-08-05 to 2022-10-28) | 13 | -22.9% | -43.4% to -6.8% | 0 | 0 | -13.7% | 0 |
| latest print Q3 2022 (2022-11-04 to 2022-12-30) | 9 | -47.7% | -50.4% to -42.1% | 0 | 0 | -37.3% | 0 |

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-29) | 47 | -40.2% | -57.8% to -18.4% | 0 | 0 | -37.7% | 0 |
| class FAIR, legacy tier BUY (2023-08-11 to 2023-11-03) | 5 | -45.2% | -51.2% to -38.7% | 0 | 0 | -52.1% | 0 |
| FY22E $2.59 (FY21's) (2023-01-06 to 2023-02-17) | 7 | -42.0% | -44.5% to -34.0% | 0 | 0 | -36.7% | 0 |
| FY23E $11.02 (FY22's) (2023-02-24 to 2023-12-29) | 45 | -40.2% | -57.8% to -18.4% | 0 | 0 | -40.4% | 0 |
| latest print Q3 2022 (2023-01-06 to 2023-02-17) | 7 | -42.0% | -44.5% to -34.0% | 0 | 0 | -36.7% | 0 |
| latest print Q4 2022 (2023-02-24 to 2023-04-28) | 10 | -41.5% | -57.8% to -30.6% | 0 | 0 | -30.4% | 0 |
| latest print Q1 2023 (2023-05-05 to 2023-07-28) | 13 | -41.4% | -47.3% to -34.6% | 0 | 0 | -30.3% | 0 |
| latest print Q2 2023 (2023-08-04 to 2023-10-27) | 13 | -42.5% | -51.6% to -27.9% | 0 | 0 | -50.4% | 0 |
| latest print Q3 2023 (2023-11-03 to 2023-12-29) | 9 | -26.6% | -38.7% to -18.4% | 0 | 0 | -42.3% | 0 |

### 2024 (the 51 dates with a 2-year horizon)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-12-20) | 51 | +33.7% | -22.9% to +137.4% | 27 | 22 | -4.6% | 27 |
| FY23E $11.02 (FY22's) (2024-01-05 to 2024-02-16) | 7 | -9.4% | -22.9% to -1.3% | 0 | 0 | -31.9% | 0 |
| FY24E $9.25 (FY23's) (2024-02-23 to 2024-12-20) | 44 | +39.9% | +2.3% to +137.4% | 27 | 22 | -0.9% | 27 |
| latest print Q3 2023 (2024-01-05 to 2024-02-16) | 7 | -9.4% | -22.9% to -1.3% | 0 | 0 | -31.9% | 0 |
| latest print Q4 2023 (2024-02-23 to 2024-04-26) | 10 | +20.5% | +2.3% to +34.9% | 1 | 1 | -28.6% | 1 |
| latest print Q1 2024 (2024-05-03 to 2024-07-26) | 13 | +24.7% | +16.3% to +44.0% | 5 | 2 | -6.3% | 5 |
| latest print Q2 2024 (2024-08-02 to 2024-11-01) | 14 | +77.4% | +37.5% to +137.4% | 14 | 12 | +24.9% | 14 |
| latest print Q3 2024 (2024-11-08 to 2024-12-20) | 7 | +112.4% | +83.6% to +125.4% | 7 | 7 | +63.4% | 7 |

Three-year returns: none of the 103 dates of 2022 and 2023 that have one cleared the hurdle or beat SPY (-61.0% to +39.8%).

### Reading it (hypotheses)

- **A low multiple of peak earnings was a warning, not a discount.** On FY22's $11.02 and FY23's $9.25 the stock read CHEAP at 2.3x to 4.1x. Those years held $1,102M and $1,417M of net one-off benefits, and FY24 then earned $2.27. The dates on FY22's figure
  lost 1% to 58%.
- **The one-off test did not protect against it.** FY2022 passed at 1.43 and FY2023 at 1.985 of a line of 2. But on the company's own figures 88 of the 104 dates of 2022 and 2023 would still have read CHEAP, so the line is not what failed: one or two profitable years carried the whole history.
- **The same label was right from August 2024 and nothing in it had changed.** What differed was the price: $21 to $29, from 14% below the EPP floor to 46% above it, against $30 to $49 and +4% to +104% before. Within 2022-2024 the entry price ranked the results better than the class did.
- **The switch to RICH came from the base year.** In February 2025 FY24's $2.27 replaced $9.25 and the P/E went from 2.5x to 9.1x in a week in which the stock fell. The RICH dates from August then met the best year of the series.
- **For use today:** the RICH of late 2026 is taken from a history of five years, on GAAP earnings of $3.99, when the first nine months of 2026 alone earned $5.36 a share. When FY2026 is reported (February 2027) the anchor will rise at once and the class can flip as it did in February 2025, in the
  other direction. Check that before acting on the class. On the call the rules came closest to refusing (FY2023 out) the last date is FAIR.

## APA across 2008-2026 (hindsight)

Computed on 2026-12-25 by `python3 retro/tools/all_years_summary.py APA` from the archived models and outcomes; nothing was rebuilt. Labels and hypotheses, **never inputs**. A label adds information only above
"the same call on every date". The 886 scored dates overlap heavily: they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 443 | 137 (31%) | 21% | -4.8% | -36.3 | 29% |
| FAIR | 80 | 10 (12%) | 10% | -31.6% | -56.9 | 4% |
| RICH | 363 | 319 (88%) | 79% | -22.2% | -51.0 | 12% |
| All | 886 | 466 (53%) |  | -14.6% | -45.9 | 19% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 62.61-143.49 | 30/13/9 | -9.1% | -1.9 | 11 | 28 of 52 |
| 2009 | 53.46-104.89 | 7/5/41 | +48.8% | +0.8 | 31 | 30 of 53 |
| 2010 | 82.75-119.23 | 29/12/11 | -7.4% | -33.6 | 0 | 11 of 52 |
| 2011 | 80.24-133.37 | 25/9/18 | -27.7% | -57.3 | 0 | 18 of 52 |
| 2012 | 75.30-111.57 | 52/0/0 | -1.7% | -46.3 | 0 | 0 of 52 |
| 2013 | 68.84-94.42 | 6/0/47 | -31.3% | -62.9 | 0 | 47 of 53 |
| 2014 | 56.44-101.85 | 0/0/51 | -38.0% | -51.8 | 0 | 49 of 51 |
| 2015 | 38.20-70.38 | 3/2/48 | -7.8% | -31.9 | 0 | 48 of 53 |
| 2016 | 35.33-66.56 | 6/0/46 | -19.9% | -56.1 | 1 | 47 of 52 |
| 2017 | 39.30-63.12 | 0/13/39 | -39.5% | -62.1 | 0 | 39 of 52 |
| 2018 | 26.34-48.08 | 23/9/20 | -65.2% | -83.3 | 0 | 20 of 52 |
| 2019 | 19.99-36.50 | 30/11/11 | -20.6% | -72.6 | 0 | 11 of 52 |
| 2020 | 4.83-32.67 | 31/0/22 | +224.1% | +202.1 | 45 | 39 of 53 |
| 2021 | 14.28-29.90 | 51/1/0 | +85.1% | +79.5 | 51 | 51 of 52 |
| 2022 | 29.67-48.99 | 52/0/0 | -19.1% | -57.1 | 0 | 1 of 52 |
| 2023 | 31.74-45.73 | 47/5/0 | -41.0% | -87.5 | 0 | 0 of 52 |
| 2024 | 21.04-35.74 | 51/0/0 | +33.7% | -6.1 | 27 | 27 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 489 | -5.0% | -36.1 | 31% |
| tier ACCUMULATE | 83 | -14.5% | -28.0 | 6% |
| tier WATCHLIST | 71 | -15.3% | -39.2 | 1% |
| tier AVOID | 243 | -28.7% | -53.4 | 6% |
| price below the EPP floor | 57 | +177.6% | +151.6 | 60% |
| price above the EPP floor | 829 | -16.6% | -48.2 | 17% |
| CHEAP on the highest EPS of the history | 248 | -13.4% | -52.5 | 9% |
| CHEAP on a lower EPS | 195 | +44.0% | +20.6 | 53% |
| label holds in every robustness variant | 584 | -13.4% | -44.9 | 19% |
| label changes in some variant | 302 | -18.0% | -46.9 | 20% |

- **The labels beat their base rates, on a stock that seldom rewarded anyone.** CHEAP was right on 31% of its dates against 21% for calling every date CHEAP, RICH on 88% against 79%, FAIR on 12% against 10%. APA beat SPY on 19% of all dates and the median two-year return is -14.6%.
- **Two years made most of CHEAP's successes.** 2020 and 2021 hold 82 of its 137 right calls, 2008-2009 and 2024 another 53; in 2010 to 2019 and 2022-2023 it was right on 2 dates.
- **The EPP gap ranked the results best (Spearman -0.70),** then the P/E percentile (-0.57); Ratio B (-0.31) and the entry price (-0.30) follow. All four have the right sign in 15 or 16 of 17 years. The adjusted gap is weak (+0.22), and the proxy composite points the wrong way (-0.24, in 10 years of 17).
- **The EPP floor worked in one cycle only:** 33 of the 33 dates below it in 2020, 2021 and 2024 beat SPY, and 1 of the other 24.
- **CHEAP on the highest EPS of the history was a trap:** right on 26 of 248 dates (10%), against 111 of 195 (57%) on a lower figure. FY2011's $11.47 in 2012 and FY2022's $11.02 in 2023 are the clearest cases: 0 right calls in either year.
- **AVOID was the most reliable tier:** right on 94% of 243 dates. BUY was right on 30% of 489.
- **Hypotheses, to test elsewhere and never to fold into APA's method:** (1) for a producer, CHEAP on a record year should be read as a warning; (2) the distance to the EPP floor carries more than the class; (3) a history of one to three usable years should not carry a BULL case.
