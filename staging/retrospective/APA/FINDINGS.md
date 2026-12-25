# APA retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 APA weekly dates from 2008-01-04 to 2009-12-31 (Apache Corporation, NYSE: APA); 2010-2013 follow at the end. They are **labels and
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
