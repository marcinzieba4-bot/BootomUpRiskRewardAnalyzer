# AIG 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed (retro/README.md, "AIG").
These are hypotheses for the live model, to be tested on other tickers and periods. None may feed `retro/facts/AIG.json`, `retro/build_aig.py`, the
engine or any rule of any ticker. Tables: `python3 retro/generators/aig/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`;
"call held" is `call_check_2y`: CHEAP should clear the 15%/yr hurdle or beat SPY).

## What happened

- **The series failed as a stock-picking signal in 2008.** CHEAP held on 28 of 87 dates. The first 8 dates (CHEAP and BUY at $46-58) lost 96-97% over two
  years, and the 13 CHEAP dates from 2008-07-03 to 2008-09-26 lost 42-93%.
- **RICH was right on all 16 dates** (2008-02-29 to 2008-06-20), each a loss of 93-96%. The two FAIR dates lost as much. The legacy tier said BUY,
  ACCUMULATE or WATCHLIST on all of those dates, never AVOID.
- **CHEAP paid after the collapse.** The call held on 20 dates from 2008-11-21 to 2009-04-24, among them +462% from $0.42 (2009-02-27). The
  nine from 2008-10-03 to 2008-12-05 that fell short, and 2009-04-17, returned -50% to +30%.
- **From August 2009 it stopped paying again.** The 22 dates from the Q2 2009 print returned -36% to +31%, and the call held on 2.
- The price landed in the BEAR case on 90 dates and in BASE on 15.

## Observations (hypotheses)

1. **A P/E on last year's profit cannot see a solvency problem.** From July 2008 the models read 0.2-11x a 2007 profit as deep value while three quarters
   of losses had already passed that profit. A gate for "the trailing four quarters are a loss larger than the anchor year's profit" is worth testing on C, BAC and MS. It would also
   have removed the winning dates of early 2009.
2. **Keeping the swap marks in FY2007 made the only useful sell call.** With FY2007 excluded, or at the company's adjusted figure, all 18 dates of spring 2008
   turn CHEAP, and all 18 lost over 92%. Marks that management called unlikely to become real losses were the warning.
3. **The signals warned while the class did not.** On the 45 dates from the Q4 2007 print to the end of 2008 the proxy composite sat at 1.35-1.55, with the combined
   ratio, investment income, book value and margin mostly at BEAR. The class still turned CHEAP on price alone. A cap on CHEAP when most data signals are at BEAR is a hypothesis, and one
   that would have missed the lowest prices of 2009, where the composite was lowest too (1.30).
4. **Total revenue growth breaks down for a financial company in crisis.** BASE went from -98% to -229% to +2,801% a year. No class rested on it here, because the price was so far below
   the anchor. Near the median it would have decided the class.
5. **Dilution is invisible to the rules.** The share counts leave out the government's 77.9% stake. The released book value of $19.60 a share at the end of 2008 was
   $3.65 pro forma for it.
6. **Few independent observations.** The 105 weeks hold about six episodes. The early 2009 gains rest on one rebound from a price under $1.

The two-year returns of dates before 2011-01-20 count $8.70 a share that Yahoo books as a dividend on that day.

## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-31) | 35 | -90.0% | -96.7% to +83.2% | 5 | 3 | -91.1% | 5 |
| class RICH, legacy tier WATCHLIST (2008-02-29 to 2008-05-02) | 9 | -95.2% | -96.0% to -94.4% | 0 | 0 | -96.7% | 9 |
| class FAIR, legacy tier ACCUMULATE (2008-03-14 to 2008-03-14) | 1 | -94.8% | -94.8% to -94.8% | 0 | 0 | -96.3% | 0 |
| class RICH, legacy tier ACCUMULATE (2008-05-09 to 2008-05-23) | 3 | -94.0% | -94.2% to -93.9% | 0 | 0 | -95.9% | 3 |
| class RICH, legacy tier BUY (2008-05-30 to 2008-06-20) | 4 | -93.9% | -94.2% to -93.4% | 0 | 0 | -95.3% | 4 |
| class FAIR, legacy tier BUY (2008-06-27 to 2008-06-27) | 1 | -92.5% | -92.5% to -92.5% | 0 | 0 | -94.2% | 0 |
| FY07E $5.35 (last full year, FY06) (2008-01-04 to 2008-02-22) | 8 | -96.2% | -96.7% to -95.7% | 0 | 0 | -97.3% | 0 |
| FY08E $2.39 (last full year, FY07) (2008-02-29 to 2008-12-31) | 45 | -91.8% | -96.0% to +83.2% | 5 | 3 | -93.0% | 21 |
| latest print Q3 2007 (2008-01-04 to 2008-02-22) | 8 | -96.2% | -96.7% to -95.7% | 0 | 0 | -97.3% | 0 |
| latest print Q4 2007 (2008-02-29 to 2008-05-02) | 10 | -95.1% | -96.0% to -94.4% | 0 | 0 | -96.6% | 9 |
| latest print Q1 2008 (2008-05-09 to 2008-08-01) | 13 | -93.4% | -94.2% to -91.3% | 0 | 0 | -95.0% | 7 |
| latest print Q2 2008 (2008-08-08 to 2008-11-07) | 14 | -49.7% | -91.8% to +22.2% | 0 | 0 | -54.6% | 0 |
| latest print Q3 2008 (2008-11-11 to 2008-12-31) | 8 | +36.0% | -6.0% to +83.2% | 5 | 3 | +9.7% | 5 |

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-12-31) | 52 | +19.9% | -36.4% to +462.4% | 21 | 21 | +21.6% | 23 |
| FY08E $2.39 (last full year, FY07) (2009-01-09 to 2009-02-27) | 8 | +134.1% | +88.7% to +462.4% | 8 | 8 | +88.9% | 8 |
| FY09E $2.39 (last full year, FY07) (2009-03-03 to 2009-06-26) | 17 | +30.1% | -2.0% to +437.3% | 8 | 6 | +32.8% | 8 |
| FY09E $47.8 (last full year, FY07) (2009-07-02 to 2009-12-31) | 27 | -6.1% | -36.4% to +229.1% | 5 | 7 | +1.6% | 7 |
| latest print Q3 2008 (2009-01-09 to 2009-02-27) | 8 | +134.1% | +88.7% to +462.4% | 8 | 8 | +88.9% | 8 |
| latest print Q4 2008 (2009-03-03 to 2009-05-01) | 9 | +86.2% | +30.1% to +437.3% | 8 | 6 | +74.3% | 8 |
| latest print Q1 2009 (2009-05-08 to 2009-07-31) | 13 | +19.9% | -2.0% to +229.1% | 5 | 5 | +27.3% | 5 |
| latest print Q2 2009 (2009-08-07 to 2009-10-30) | 13 | -15.9% | -36.4% to +30.6% | 0 | 2 | -8.7% | 2 |
| latest print Q3 2009 (2009-11-06 to 2009-12-31) | 9 | +5.8% | -13.6% to +15.7% | 0 | 0 | +1.6% | 0 |

Three years on, 0 of the 53 dates of 2008 and 18 of the 52 dates of 2009 cleared the hurdle.

# AIG 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models of this range were built, validated, firewalled, committed and pushed (retro/README.md, "AIG 2010-2013").
These are hypotheses, never inputs. Tables: `python3 retro/generators/aig/findings_tables.py 2010,2011,2012,2013`.

## What happened

- **CHEAP held on 103 of 163 dates, by year 8 of 52, 37 of 52, 52 of 52 and 6 of 7.** The model said the same thing every week. What changed was the price it was said at.
- **2010 to April 2011 was the trap.** At $22-61 only 10 of the 69 dates to 2011-04-29 held, with two-year returns of -27% to +60%. The stock fell to $20 by November 2011.
- **May 2011 to December 2012 paid.** All 87 dates from the Q1 2011 print to 2012-12-28, at $20-36, held, with two-year returns of +43% to +149%.
- **RICH was wrong on 38 of 46 dates.** From 2013-02-22 to the end of 2013 every date returned +17% to +50% over two years, and 37 beat SPY. The 8 that held are those where the stock did not beat both marks.
- The price landed in BEAR on all 163 CHEAP dates, and in BULL on 40 of the 46 RICH ones: the scenario prices were unusable on both sides.

## Observations (hypotheses)

1. **The CHEAP calls were right for a reason the model did not have.** The anchor was a 2007 profit on 130 million shares, spread over 1.8 billion after January 2011. On AIG's own normalized $2.62, 41 dates of 2012 turn RICH, and all of
   them returned +42% or more. Neither anchor described the company. An anchor more than two years old, or on a share count that has since multiplied, may deserve its own state instead of CHEAP.
2. **The class changed with the anchor, not with the price.** Between 2013-02-15 ($38.35, CHEAP) and 2013-02-22 ($38.45, RICH) a new 10-K replaced $22.75 by $4.44. The two-year returns on both sides of it were alike (+27% to +57% before, +41% to +50% in the ten weeks after).
3. **Book value would have been the useful yardstick.** At the end of 2011 the stock was at 0.4 times book value ($23.20 against the $55.33 reported in February 2012), and the discount narrowed for years. The set reads the growth of book value, not the price paid for it. Price to book is worth testing on C, BAC and MS.
4. **A one-off dilution should not run as a trend.** BASE takes the growth of the share count from 2003 to 2012 as a yearly rate, -25% a year for EPS, while the company was buying shares back. With a flat share count 36 of the 46 RICH dates turn CHEAP, and every one of them made money.
5. **BEAR never healed.** 2006 to 2007 stays the worst year (-56% to -72%) on every date, because the four years after it are out. The CHEAP calls were never tempered and the 2013 ones never relieved.
6. **The signals said little.** The proxy composite was 1.30-3.10 and highest in mid-2012, but no setting of the five signals moves a class.
7. **Few independent observations.** The 209 weeks hold about four episodes: the 2010 rally, the 2011 fall, the 2012 recovery and 2013.

**The $8.70 of 2011-01-20.** Yahoo books the warrants as a dividend, and every two-year return that crosses the day counts it. That lifts the return by 14 to 48 points. Without it 10 CHEAP dates that held would not:
2009-08-07, 2009-08-14 and the eight from 2010-01-15 to 2010-03-05. The warrants had a market value, so counting them is fair, but the amount is Yahoo's, not a filing's.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +8.0% | -24.9% to +60.1% | 5 | 8 | -25.8% | 8 |
| FY09E $47.8 (last full year, FY07) (2010-01-08 to 2010-02-19) | 7 | +31.8% | +9.9% to +60.1% | 3 | 6 | +3.6% | 6 |
| FY10E $43.17 (last full year, FY07) (2010-02-26 to 2010-07-30) | 23 | +6.7% | -8.1% to +49.8% | 2 | 2 | -25.4% | 2 |
| FY10E $32.33 (last full year, FY07) (2010-08-06 to 2010-11-05) | 14 | +14.0% | -9.0% to +23.3% | 0 | 0 | -25.8% | 0 |
| FY10E $26.18 (last full year, FY07) (2010-11-12 to 2010-12-31) | 8 | -4.4% | -24.9% to +1.0% | 0 | 0 | -30.3% | 0 |
| latest print Q3 2009 (2010-01-08 to 2010-02-19) | 7 | +31.8% | +9.9% to +60.1% | 3 | 6 | +3.6% | 6 |
| latest print Q4 2009 (2010-02-26 to 2010-04-30) | 10 | +9.8% | -8.1% to +49.8% | 2 | 2 | -22.2% | 2 |
| latest print Q1 2010 (2010-05-07 to 2010-07-30) | 13 | +6.4% | +0.7% to +22.5% | 0 | 0 | -26.1% | 0 |
| latest print Q2 2010 (2010-08-06 to 2010-10-29) | 13 | +14.0% | -0.3% to +23.3% | 0 | 0 | -25.8% | 0 |
| latest print Q3 2010 (2010-11-05 to 2010-12-31) | 9 | -9.0% | -24.9% to +1.0% | 0 | 0 | -34.8% | 0 |

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | +61.4% | -27.1% to +148.6% | 36 | 37 | +29.7% | 37 |
| FY10E $26.18 (last full year, FY07) (2011-01-07 to 2011-02-18) | 7 | -7.6% | -27.1% to -4.5% | 0 | 0 | -21.7% | 0 |
| FY11E $26.18 (last full year, FY07) (2011-02-25 to 2011-12-30) | 45 | +65.4% | -3.8% to +148.6% | 36 | 37 | +32.6% | 37 |
| latest print Q3 2010 (2011-01-07 to 2011-02-18) | 7 | -7.6% | -27.1% to -4.5% | 0 | 0 | -21.7% | 0 |
| latest print Q4 2010 (2011-02-25 to 2011-04-29) | 10 | +10.4% | -3.8% to +32.6% | 1 | 2 | -3.1% | 2 |
| latest print Q1 2011 (2011-05-06 to 2011-07-29) | 13 | +54.7% | +45.7% to +65.4% | 13 | 13 | +24.7% | 13 |
| latest print Q2 2011 (2011-08-05 to 2011-10-28) | 13 | +109.0% | +93.5% to +132.9% | 13 | 13 | +69.9% | 13 |
| latest print Q3 2011 (2011-11-04 to 2011-12-30) | 9 | +114.9% | +105.2% to +148.6% | 9 | 9 | +87.0% | 9 |

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +68.0% | +42.5% to +115.5% | 52 | 52 | +57.9% | 52 |
| FY11E $26.18 (last full year, FY07) (2012-01-06 to 2012-02-17) | 7 | +88.1% | +73.3% to +115.5% | 7 | 7 | +76.9% | 7 |
| FY12E $26.18 (last full year, FY07) (2012-02-24 to 2012-04-27) | 10 | +67.7% | +50.7% to +82.6% | 10 | 10 | +56.3% | 10 |
| FY12E $22.75 (last full year, FY07) (2012-05-04 to 2012-12-28) | 35 | +66.0% | +42.5% to +99.9% | 35 | 35 | +56.0% | 35 |
| latest print Q3 2011 (2012-01-06 to 2012-02-17) | 7 | +88.1% | +73.3% to +115.5% | 7 | 7 | +76.9% | 7 |
| latest print Q4 2011 (2012-02-24 to 2012-04-27) | 10 | +67.7% | +50.7% to +82.6% | 10 | 10 | +56.3% | 10 |
| latest print Q1 2012 (2012-05-04 to 2012-07-27) | 13 | +77.7% | +60.4% to +99.9% | 13 | 13 | +60.1% | 13 |
| latest print Q2 2012 (2012-08-03 to 2012-10-26) | 13 | +61.8% | +42.5% to +68.0% | 13 | 13 | +49.4% | 13 |
| latest print Q3 2012 (2012-11-02 to 2012-12-28) | 9 | +65.7% | +61.3% to +71.3% | 9 | 9 | +57.9% | 9 |

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-02-15) | 7 | +42.5% | +27.6% to +56.5% | 6 | 4 | +44.1% | 6 |
| class RICH, legacy tier AVOID (2013-02-22 to 2013-12-31) | 46 | +34.1% | +16.9% to +50.2% | 26 | 37 | +19.8% | 8 |
| FY12E $22.75 (last full year, FY07) (2013-01-04 to 2013-02-15) | 7 | +42.5% | +27.6% to +56.5% | 6 | 4 | +44.1% | 6 |
| FY13E $4.44 (last full year, FY12) (2013-02-22 to 2013-12-31) | 46 | +34.1% | +16.9% to +50.2% | 26 | 37 | +19.8% | 8 |
| latest print Q3 2012 (2013-01-04 to 2013-02-15) | 7 | +42.5% | +27.6% to +56.5% | 6 | 4 | +44.1% | 6 |
| latest print Q4 2012 (2013-02-22 to 2013-04-26) | 10 | +44.9% | +41.3% to +50.2% | 10 | 10 | +38.3% | 0 |
| latest print Q1 2013 (2013-05-03 to 2013-08-02) | 14 | +36.9% | +30.9% to +43.7% | 12 | 11 | +21.8% | 2 |
| latest print Q2 2013 (2013-08-07 to 2013-10-25) | 12 | +20.4% | +16.9% to +38.4% | 3 | 6 | +15.7% | 6 |
| latest print Q3 2013 (2013-11-01 to 2013-12-31) | 10 | +27.7% | +19.4% to +33.0% | 1 | 10 | +17.5% | 0 |

Three years on, 19 of the 52 dates of 2010, 37 of 52 of 2011, 52 of 52 of 2012 and 4 of 53 of 2013 cleared the hurdle.

# AIG 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 208 models of this range were built, validated, firewalled, committed and pushed (retro/README.md, "AIG 2014-2017").
These are hypotheses, never inputs. Tables: `python3 retro/generators/aig/findings_tables.py 2014,2015,2016,2017`.

## What happened

- **RICH held on 170 of 180 dates.** None cleared the 15% a year hurdle over two years, 10 beat SPY, and the median return was +2% against a median 30 points behind SPY.
- **From 2015-02-24 it held on 148 of 149.** Returns ran from -40% to +23%. The worst, -20% or lower, start between late October 2016 and early May 2017.
- **CHEAP held on 17 of 28 dates.** Two cleared the hurdle and 17 beat SPY. By print: 0 of 11 on the Q4 2013 report (February to May 2014), the one of October 2014, and all 16 on the Q3 2014 report (November 2014 to February 2015).
- **On the same anchor, CHEAP did better than RICH:** from 2014-02-21 to 2015-02-20, on FY13's $6.08, the median was +19% against +9%.
- The price landed in BULL on 168 dates and in BASE on 40.

## Observations (hypotheses)

1. **The RICH calls were right for reasons the model only half had.** They rested on a multiple of 30-41x a year with a reserve charge in it and on a share count read as a yearly dilution. What came next was a second reserve charge, the catastrophes of 2017
   and a price that fell in 2018. The signals pointed the same way: premium and book value growth scored BEAR on all 104 dates of 2016 and 2017, investment income on 65.
2. **Excluding the reserve charge would have changed nothing.** With FY2015 out and FY14's $5.24 standing, no class moves. In 2008 the same choice about FY2007 decided 18 dates. An item a company leaves inside its own operating figure is worth keeping in both cases.
3. **The dilution trend that failed in 2013 worked here.** With a flat share count 43 RICH dates to July 2015 turn CHEAP or FAIR, and none of them cleared the hurdle. That is luck, not merit: the company was buying back a quarter of its shares meanwhile.
4. **Price to book warned less than it promised.** The stock traded at 0.63-0.84 times its last reported book value on every date of the range and still lagged. The 2010-2013 hypothesis, that a discount to book pays, does not carry over while the return on equity is only -1% to 9%.
5. **One quarter's revenue growth decided 2014.** The class went CHEAP, RICH and CHEAP again as the latest quarter's revenues rose or fell, partly from the aircraft lessor's sale. The CHEAP dates on the +1.0% quarter all failed, those on the +4.5% quarter all held.
6. **Few independent observations.** The 208 weeks hold about four episodes: 2014, the plateau of 2015, the 2016 rise and the long fall that began in 2017.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-10-31) | 31 | +9.7% | -7.5% to +22.5% | 0 | 9 | +6.6% | 22 |
| class CHEAP, legacy tier WATCHLIST (2014-02-21 to 2014-12-12) | 12 | +11.2% | +5.3% to +25.3% | 0 | 5 | +17.7% | 5 |
| class CHEAP, legacy tier AVOID (2014-03-07 to 2014-12-26) | 8 | +19.3% | +5.1% to +24.8% | 0 | 4 | +13.8% | 4 |
| FY13E $4.44 (last full year, FY12) (2014-01-10 to 2014-02-14) | 6 | +12.8% | +10.9% to +20.5% | 0 | 6 | +20.9% | 0 |
| FY14E $6.08 (last full year, FY13) (2014-02-21 to 2014-12-26) | 45 | +10.3% | -7.5% to +25.3% | 0 | 12 | +6.2% | 31 |
| latest print Q3 2013 (2014-01-10 to 2014-02-14) | 6 | +12.8% | +10.9% to +20.5% | 0 | 6 | +20.9% | 0 |
| latest print Q4 2013 (2014-02-21 to 2014-05-02) | 11 | +10.6% | +5.1% to +11.9% | 0 | 0 | +17.7% | 0 |
| latest print Q1 2014 (2014-05-07 to 2014-08-01) | 13 | +4.1% | -7.5% to +10.6% | 0 | 0 | +6.2% | 13 |
| latest print Q2 2014 (2014-08-06 to 2014-10-31) | 13 | +12.8% | +8.1% to +24.8% | 0 | 4 | +5.3% | 10 |
| latest print Q3 2014 (2014-11-05 to 2014-12-26) | 8 | +21.4% | +10.2% to +25.3% | 0 | 8 | +4.3% | 8 |

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier AVOID (2015-01-02 to 2015-02-20) | 2 | +20.1% | +17.0% to +20.1% | 0 | 2 | +6.2% | 2 |
| class CHEAP, legacy tier WATCHLIST (2015-01-09 to 2015-02-13) | 6 | +31.2% | +26.4% to +37.1% | 2 | 6 | +12.2% | 6 |
| class RICH, legacy tier AVOID (2015-02-24 to 2015-12-31) | 45 | +7.4% | -3.9% to +19.4% | 0 | 1 | +3.8% | 44 |
| FY14E $6.08 (last full year, FY13) (2015-01-02 to 2015-02-20) | 8 | +28.6% | +17.0% to +37.1% | 2 | 8 | +11.7% | 8 |
| FY15E $5.24 (last full year, FY14) (2015-02-24 to 2015-12-31) | 45 | +7.4% | -3.9% to +19.4% | 0 | 1 | +3.8% | 44 |
| latest print Q3 2014 (2015-01-02 to 2015-02-20) | 8 | +28.6% | +17.0% to +37.1% | 2 | 8 | +11.7% | 8 |
| latest print Q4 2014 (2015-02-24 to 2015-05-01) | 10 | +17.0% | +8.3% to +19.4% | 0 | 1 | +6.4% | 9 |
| latest print Q1 2015 (2015-05-06 to 2015-07-31) | 13 | +6.3% | +3.9% to +12.3% | 0 | 0 | -1.1% | 13 |
| latest print Q2 2015 (2015-08-05 to 2015-10-30) | 13 | +8.0% | +1.7% to +12.6% | 0 | 0 | +4.9% | 13 |
| latest print Q3 2015 (2015-11-04 to 2015-12-31) | 9 | +0.3% | -3.9% to +8.8% | 0 | 0 | +1.5% | 9 |

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +1.3% | -39.8% to +22.7% | 0 | 0 | +7.5% | 52 |
| FY15E $5.24 (last full year, FY14) (2016-01-08 to 2016-02-19) | 7 | +17.3% | +9.3% to +20.4% | 0 | 0 | +11.1% | 7 |
| FY16E $1.65 (last full year, FY15) (2016-02-23 to 2016-12-30) | 45 | -2.5% | -39.8% to +22.7% | 0 | 0 | +3.1% | 45 |
| latest print Q3 2015 (2016-01-08 to 2016-02-19) | 7 | +17.3% | +9.3% to +20.4% | 0 | 0 | +11.1% | 7 |
| latest print Q4 2015 (2016-02-23 to 2016-04-29) | 10 | +5.6% | +2.2% to +22.7% | 0 | 0 | +14.9% | 10 |
| latest print Q1 2016 (2016-05-04 to 2016-07-29) | 13 | +4.3% | -4.2% to +12.4% | 0 | 0 | +8.6% | 13 |
| latest print Q2 2016 (2016-08-04 to 2016-10-28) | 13 | -6.3% | -29.0% to -2.4% | 0 | 0 | -2.6% | 13 |
| latest print Q3 2016 (2016-11-04 to 2016-12-30) | 9 | -28.8% | -39.8% to -20.1% | 0 | 0 | -15.4% | 9 |

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | -10.8% | -36.0% to -0.2% | 0 | 0 | -21.8% | 52 |
| FY16E $1.65 (last full year, FY15) (2017-01-06 to 2017-02-17) | 7 | -29.9% | -36.0% to -28.2% | 0 | 0 | -21.7% | 7 |
| FY17E $1.65 (last full year, FY15) (2017-02-24 to 2017-12-29) | 45 | -10.0% | -29.0% to -0.2% | 0 | 0 | -21.9% | 45 |
| latest print Q3 2016 (2017-01-06 to 2017-02-17) | 7 | -29.9% | -36.0% to -28.2% | 0 | 0 | -21.7% | 7 |
| latest print Q4 2016 (2017-02-24 to 2017-04-28) | 10 | -25.3% | -29.0% to -17.8% | 0 | 0 | -21.3% | 10 |
| latest print Q1 2017 (2017-05-05 to 2017-07-28) | 13 | -10.8% | -20.8% to -8.2% | 0 | 0 | -25.1% | 13 |
| latest print Q2 2017 (2017-08-04 to 2017-11-03) | 14 | -8.5% | -14.2% to -0.2% | 0 | 0 | -21.9% | 14 |
| latest print Q3 2017 (2017-11-07 to 2017-12-29) | 8 | -7.8% | -10.0% to -5.4% | 0 | 0 | -16.7% | 8 |

Three years on, no date of 2014 to 2017 cleared the hurdle, and 6 (all in 2014) beat SPY.

# AIG 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models of this range were built, validated, firewalled, committed and pushed (retro/README.md, "AIG 2018-2021").
These are hypotheses, never inputs. Tables: `python3 retro/generators/aig/findings_tables.py 2018,2019,2020,2021`.

## What happened

- **The range splits on 2020-02-25, the day the anchor changes.** Before it RICH held on 111 of 112 dates: one cleared the 15% a year hurdle over two years, none beat SPY, and the median return was -3%.
- **After it RICH held on none of 48 dates.** All beat SPY, 31 cleared the hurdle, and the median return was +61%.
- **CHEAP held on 31 of 31 dates.** All beat SPY and the 22 of 2020 cleared the hurdle, with +59% to +231%. The 9 of November and December 2021 returned +13% to +29% and did not clear it.
- **FAIR held on 10 of 18.** All 18 beat SPY and 3 cleared the hurdle.
- **The legacy tier did better than the class from August 2020.** BUY cleared the hurdle on 27 of 27 dates, 11 of them classed RICH. AVOID cleared it on 4 of 138.
- The price landed in BULL on 134 dates and in BASE on 75.

## Observations (hypotheses)

1. **RICH was right to February 2020 on an anchor that said little.** A multiple of 23-39x rested on one year with a reserve charge in it. With FY2015 out and FY14's $5.24 standing, 97 dates of the range leave RICH. The stock lost to SPY on every one of the 112 dates,
   but every two-year window from March 2018 on holds the fall of March 2020, which no input foresaw.
2. **One accounting quarter cost the best-paid RICH calls.** On the second quarter of 2020 revenues fell 25%, mostly from $2.3 billion of realized losses and derivative marks, and BASE went to -44% a year. The 13 dates resting on it are RICH at 7-9x and returned +72% to
   +108%. Reading premium growth instead turns 13 RICH dates CHEAP.
3. **Total revenues are a poor growth rate for an insurer with large marks.** They moved between -25% and +26% in these 16 quarters while premiums moved between -12% and +12%. The live model could test premiums, or premiums with investment income, on other insurers.
4. **Price to book paid this time.** In March 2020 the stock fell to 0.26 times its last reported book value, and the dates of that spring returned most. In 2014-2017 a discount to book did not pay. The difference may be the depth of the discount, not its presence.
5. **Leaving distorted years out made the class stricter, not looser.** Letting any of FY2016, FY2017 or FY2018 in would have turned 48 RICH dates CHEAP after February 2020, and all 48 beat SPY. That is luck: a year with cents of EPS lifts the P/E band
   to several hundred times.
6. **Few independent observations.** The 209 weeks hold about three episodes: the fall of 2018, the drop and recovery of 2020, and the plateau of 2021.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | -36.3% | -59.1% to +11.7% | 0 | 0 | -16.7% | 52 |
| FY17E $1.65 (last full year, FY15) (2018-01-05 to 2018-02-16) | 7 | -11.1% | -17.1% to -7.0% | 0 | 0 | -16.9% | 7 |
| FY18E $1.65 (last full year, FY15) (2018-02-21 to 2018-12-28) | 45 | -37.9% | -59.1% to +11.7% | 0 | 0 | -16.2% | 45 |
| latest print Q3 2017 (2018-01-05 to 2018-02-16) | 7 | -11.1% | -17.1% to -7.0% | 0 | 0 | -16.9% | 7 |
| latest print Q4 2017 (2018-02-21 to 2018-04-27) | 10 | -48.4% | -59.1% to -15.0% | 0 | 0 | -7.3% | 10 |
| latest print Q1 2018 (2018-05-04 to 2018-07-27) | 13 | -38.5% | -49.6% to -23.8% | 0 | 0 | -16.2% | 13 |
| latest print Q2 2018 (2018-08-03 to 2018-10-26) | 13 | -39.7% | -46.0% to -17.4% | 0 | 0 | -23.4% | 13 |
| latest print Q3 2018 (2018-11-02 to 2018-12-28) | 9 | -2.4% | -19.1% to +11.7% | 0 | 0 | -16.2% | 9 |

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +7.6% | -15.1% to +18.0% | 0 | 0 | -23.3% | 52 |
| FY18E $1.65 (last full year, FY15) (2019-01-04 to 2019-02-08) | 6 | -0.6% | -8.8% to +5.7% | 0 | 0 | -22.9% | 6 |
| FY19E $1.65 (last full year, FY15) (2019-02-15 to 2019-12-27) | 46 | +8.1% | -15.1% to +18.0% | 0 | 0 | -23.4% | 46 |
| latest print Q3 2018 (2019-01-04 to 2019-02-08) | 6 | -0.6% | -8.8% to +5.7% | 0 | 0 | -22.9% | 6 |
| latest print Q4 2018 (2019-02-15 to 2019-05-03) | 12 | +9.6% | +3.9% to +18.0% | 0 | 0 | -23.5% | 12 |
| latest print Q1 2019 (2019-05-08 to 2019-08-02) | 13 | -5.2% | -15.1% to +8.5% | 0 | 0 | -27.7% | 13 |
| latest print Q2 2019 (2019-08-09 to 2019-10-25) | 12 | +7.3% | -3.3% to +17.8% | 0 | 0 | -19.9% | 12 |
| latest print Q3 2019 (2019-11-01 to 2019-12-27) | 9 | +10.5% | +7.6% to +16.7% | 0 | 0 | -7.2% | 9 |

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-02-21) | 8 | +21.9% | +16.7% to +32.3% | 1 | 0 | +0.8% | 7 |
| class FAIR, legacy tier WATCHLIST (2020-02-25 to 2020-02-25) | 1 | +45.3% | +45.3% to +45.3% | 1 | 1 | +17.6% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2020-03-06 to 2020-11-06) | 6 | +69.0% | +58.7% to +82.4% | 6 | 6 | +76.9% | 6 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-07-24) | 16 | +147.6% | +72.1% to +230.7% | 16 | 16 | +111.8% | 16 |
| class FAIR, legacy tier ACCUMULATE (2020-06-05 to 2020-06-05) | 1 | +64.6% | +64.6% to +64.6% | 1 | 1 | +55.1% | 0 |
| class RICH, legacy tier BUY (2020-08-05 to 2020-10-16) | 11 | +89.2% | +74.5% to +107.5% | 11 | 11 | +94.5% | 0 |
| class RICH, legacy tier ACCUMULATE (2020-10-23 to 2020-10-30) | 2 | +88.5% | +72.4% to +88.5% | 2 | 2 | +79.0% | 0 |
| class RICH, legacy tier WATCHLIST (2020-11-13 to 2020-12-31) | 8 | +68.7% | +60.3% to +75.9% | 8 | 8 | +51.0% | 0 |
| FY19E $1.65 (last full year, FY15) (2020-01-03 to 2020-02-21) | 8 | +21.9% | +16.7% to +32.3% | 1 | 0 | +0.8% | 7 |
| FY20E $3.69 (last full year, FY19) (2020-02-25 to 2020-12-31) | 45 | +82.4% | +45.3% to +230.7% | 45 | 45 | +88.4% | 23 |
| latest print Q3 2019 (2020-01-03 to 2020-02-21) | 8 | +21.9% | +16.7% to +32.3% | 1 | 0 | +0.8% | 7 |
| latest print Q4 2019 (2020-02-25 to 2020-05-01) | 10 | +162.8% | +45.3% to +230.7% | 10 | 10 | +125.1% | 10 |
| latest print Q1 2020 (2020-05-06 to 2020-07-31) | 13 | +79.5% | +63.9% to +177.9% | 13 | 13 | +87.4% | 12 |
| latest print Q2 2020 (2020-08-05 to 2020-10-30) | 13 | +88.5% | +72.4% to +107.5% | 13 | 13 | +91.6% | 0 |
| latest print Q3 2020 (2020-11-06 to 2020-12-31) | 9 | +68.7% | +60.3% to +82.4% | 9 | 9 | +51.0% | 1 |

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2021-01-08 to 2021-02-23) | 8 | +62.0% | +41.7% to +76.0% | 8 | 8 | +38.9% | 0 |
| class RICH, legacy tier AVOID (2021-03-05 to 2021-10-22) | 19 | +14.3% | +3.6% to +33.6% | 2 | 19 | +15.9% | 0 |
| class FAIR, legacy tier AVOID (2021-06-18 to 2021-10-29) | 7 | +27.9% | +5.2% to +32.2% | 1 | 7 | +18.5% | 3 |
| class FAIR, legacy tier WATCHLIST (2021-08-06 to 2021-10-01) | 9 | +14.4% | +9.9% to +24.2% | 0 | 9 | +4.4% | 6 |
| class CHEAP, legacy tier WATCHLIST (2021-11-05 to 2021-12-31) | 4 | +23.1% | +12.6% to +23.9% | 0 | 4 | +3.6% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2021-11-19 to 2021-12-17) | 5 | +25.3% | +21.1% to +28.7% | 0 | 5 | +7.9% | 5 |
| FY20E $3.69 (last full year, FY19) (2021-01-08 to 2021-02-19) | 7 | +62.0% | +47.1% to +76.0% | 7 | 7 | +38.9% | 0 |
| FY21E $3.69 (last full year, FY19) (2021-02-23 to 2021-12-31) | 45 | +14.8% | +3.6% to +41.7% | 4 | 45 | +7.9% | 18 |
| latest print Q3 2020 (2021-01-08 to 2021-02-19) | 7 | +62.0% | +47.1% to +76.0% | 7 | 7 | +38.9% | 0 |
| latest print Q4 2020 (2021-02-23 to 2021-04-30) | 10 | +14.8% | +6.3% to +41.7% | 2 | 10 | +21.8% | 0 |
| latest print Q1 2021 (2021-05-07 to 2021-07-30) | 13 | +18.0% | +6.1% to +32.5% | 2 | 13 | +13.4% | 0 |
| latest print Q2 2021 (2021-08-06 to 2021-10-29) | 13 | +13.0% | +3.6% to +24.2% | 0 | 13 | +3.7% | 9 |
| latest print Q3 2021 (2021-11-05 to 2021-12-31) | 9 | +23.1% | +12.6% to +28.7% | 0 | 9 | +4.4% | 9 |

Three years on, 11 of the 112 dates to 2020-02-21 cleared the hurdle and 9 beat SPY; of the 97 dates after it 72 cleared it and all beat SPY.

# AIG 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 259 models of this range were built, validated, firewalled, committed and pushed (retro/README.md, "AIG 2022-2026").
These are hypotheses, never inputs. Tables: `python3 retro/generators/aig/findings_tables.py 2022,2023,2024,2025,2026`. Two years have passed for the 155 dates to 2024-12-20, one year for 52 more to 2025-12-19. The last 52 dates have neither.

## What happened

- **CHEAP held on 73 of its 104 dates from 2022-02-18 to 2024-02-09,** at 4-6x FY21's and FY22's EPS. The median return was +37%, but only 45 dates beat SPY, and the median was 3.5 points behind it.
- **It wore out before the anchor changed.** The last date that beat SPY is 2023-07-14. None of the 30 after it, CHEAP and BUY at $58-70, did, and the six of 2024 cleared nothing.
- **RICH held on 44 of 44 dates from 2024-02-15 to 2024-12-20.** None cleared the hurdle or beat SPY, with -2% to +17% and a median 30 points behind.
- **The RICH dates of 2025 look the same after one year:** a median of -1.4%, 2 of 52 over 15% and 4 ahead of SPY.
- **FAIR held on 4 of 5 scored dates,** the four of January and February 2022.
- The price landed in BASE on 79 dates, in BEAR on 44 and in BULL on 32.

## Observations (hypotheses)

1. **The switch from CHEAP to RICH came at a good moment for a poor reason.** On 2024-02-15 the anchor went from $13.01 to $4.98 because fair value marks turned from a gain into a loss. The price had moved 2%. The label was right on both sides,
   but the input that moved it was accounting noise, so this is no evidence that the rule times anything.
2. **The most doubtful readings of the range would have done worse so far.** The company's adjusted figures, or the pro forma 2021, turn many RICH dates of 2024 and 2025 to CHEAP. Every scored RICH date of 2024 trailed SPY. That is one
   outcome of one stock and no reason to prefer the frozen reading.
3. **A 4-6x multiple on a year full of marks paid in return, not against the index.** CHEAP on peak EPS (FY21 and FY22 were the highest in the history) returned a median of +37% and trailed SPY slightly. A "peak earnings" flag on CHEAP is worth testing on other insurers.
4. **Taking a business out of continuing operations breaks the engine's ranges for years.** BEAR of -70% a year and a P/E band from 4x rest on FY21 with the life insurer inside. The live model could measure growth and multiples only between years on one scope.
   Leaving the yearly change across the break out moves 6 classes; leaving out the years moves 47.
5. **Buybacks did not show in the label.** Diluted shares fell from 865 million in 2021 to 527 million in Q3 2026. BASE reads only the trend over the whole history, and a flat share count moves 7 classes.
6. **Few independent observations.** The 155 scored weeks hold about two episodes: the re-rating to early 2024 and the flat stretch since.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2022-01-07 to 2022-02-11) | 4 | +18.2% | +13.4% to +18.6% | 0 | 4 | -2.6% | 4 |
| class CHEAP, legacy tier WATCHLIST (2022-01-21 to 2022-01-28) | 2 | +26.8% | +24.8% to +26.8% | 0 | 2 | +4.0% | 2 |
| class CHEAP, legacy tier BUY (2022-02-18 to 2022-12-30) | 46 | +37.4% | +17.2% to +60.6% | 30 | 26 | +22.9% | 37 |
| FY21E $3.69 (last full year, FY19) (2022-01-07 to 2022-02-11) | 6 | +18.6% | +13.4% to +26.8% | 0 | 6 | -1.9% | 6 |
| FY22E $10.82 (last full year, FY21) (2022-02-18 to 2022-12-30) | 46 | +37.4% | +17.2% to +60.6% | 30 | 26 | +22.9% | 37 |
| latest print Q3 2021 (2022-01-07 to 2022-02-11) | 6 | +18.6% | +13.4% to +26.8% | 0 | 6 | -1.9% | 6 |
| latest print Q4 2021 (2022-02-18 to 2022-04-29) | 11 | +27.6% | +17.2% to +36.1% | 2 | 9 | +0.0% | 9 |
| latest print Q1 2022 (2022-05-06 to 2022-08-05) | 14 | +48.6% | +32.9% to +60.6% | 14 | 13 | +30.4% | 14 |
| latest print Q2 2022 (2022-08-10 to 2022-10-28) | 12 | +51.0% | +36.3% to +60.3% | 12 | 4 | +34.6% | 12 |
| latest print Q3 2022 (2022-11-04 to 2022-12-30) | 9 | +25.7% | +19.4% to +36.8% | 2 | 0 | +18.6% | 2 |

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-29) | 52 | +39.2% | +14.6% to +84.3% | 36 | 19 | +30.3% | 36 |
| FY22E $10.82 (last full year, FY21) (2023-01-06 to 2023-02-10) | 6 | +24.9% | +14.6% to +29.5% | 0 | 0 | +19.5% | 0 |
| FY23E $13.01 (last full year, FY22) (2023-02-17 to 2023-12-29) | 46 | +42.1% | +20.1% to +84.3% | 36 | 19 | +33.2% | 36 |
| latest print Q3 2022 (2023-01-06 to 2023-02-10) | 6 | +24.9% | +14.6% to +29.5% | 0 | 0 | +19.5% | 0 |
| latest print Q4 2022 (2023-02-17 to 2023-05-05) | 12 | +60.2% | +27.1% to +84.3% | 11 | 9 | +48.0% | 11 |
| latest print Q1 2023 (2023-05-09 to 2023-07-28) | 12 | +55.1% | +36.9% to +62.3% | 12 | 10 | +35.5% | 12 |
| latest print Q2 2023 (2023-08-03 to 2023-10-27) | 13 | +37.3% | +29.5% to +48.5% | 10 | 0 | +30.3% | 10 |
| latest print Q3 2023 (2023-11-03 to 2023-12-29) | 9 | +25.6% | +20.1% to +35.1% | 3 | 0 | +21.2% | 3 |

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-02-09) | 6 | +13.2% | +10.8% to +27.1% | 0 | 0 | +16.4% | 0 |
| class RICH, legacy tier AVOID (2024-02-15 to 2024-12-20) | 44 | +7.4% | -2.3% to +16.8% | 0 | 0 | +4.7% | 44 |
| class FAIR, legacy tier AVOID (2024-06-14 to 2024-06-14) | 1 | +7.2% | +7.2% to +7.2% | 0 | 0 | +7.0% | 0 |
| FY23E $13.01 (last full year, FY22) (2024-01-05 to 2024-02-09) | 6 | +13.2% | +10.8% to +27.1% | 0 | 0 | +16.4% | 0 |
| FY24E $4.98 (last full year, FY23) (2024-02-15 to 2024-06-21) | 19 | +4.5% | -2.3% to +16.8% | 0 | 0 | +5.0% | 18 |
| FY24E $3.74 (last full year, FY23) (2024-06-28 to 2024-12-20) | 26 | +7.8% | +3.3% to +14.2% | 0 | 0 | +3.3% | 26 |
| latest print Q3 2023 (2024-01-05 to 2024-02-09) | 6 | +13.2% | +10.8% to +27.1% | 0 | 0 | +16.4% | 0 |
| latest print Q4 2023 (2024-02-15 to 2024-04-26) | 11 | +8.9% | -2.3% to +16.8% | 0 | 0 | +7.4% | 11 |
| latest print Q1 2024 (2024-05-03 to 2024-07-26) | 13 | +4.7% | -1.5% to +12.9% | 0 | 0 | +1.4% | 12 |
| latest print Q2 2024 (2024-08-02 to 2024-11-01) | 14 | +7.8% | +3.3% to +14.2% | 0 | 0 | +5.2% | 14 |
| latest print Q3 2024 (2024-11-08 to 2024-12-20) | 7 | +9.5% | +7.2% to +14.1% | 0 | 0 | +2.4% | 7 |

## 1-year returns where no 2-year horizon has elapsed (52 dates, 2024-12-27 to 2025-12-19)

| Group | Dates | Median 1-yr total return | Range | Cleared 15% hurdle | Beat SPY |
|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-12-27 to 2025-12-19) | 52 | -1.3% | -11.5% to +20.9% | 2 | 4 |
| FY24E $3.74 (last full year, FY23) (2024-12-27 to 2025-02-07) | 7 | +5.1% | -0.5% to +20.9% | 2 | 2 |
| FY25E $4.07 (last full year, FY24) (2025-02-14 to 2025-12-19) | 45 | -2.2% | -11.5% to +10.9% | 0 | 2 |
| latest print Q3 2024 (2024-12-27 to 2025-02-07) | 7 | +5.1% | -0.5% to +20.9% | 2 | 2 |
| latest print Q4 2024 (2025-02-14 to 2025-04-25) | 11 | -2.2% | -10.6% to +7.6% | 0 | 0 |
| latest print Q1 2025 (2025-05-02 to 2025-08-01) | 14 | -3.7% | -11.5% to +4.5% | 0 | 0 |
| latest print Q2 2025 (2025-08-08 to 2025-10-31) | 13 | -1.9% | -6.5% to +6.8% | 0 | 0 |
| latest print Q3 2025 (2025-11-06 to 2025-12-19) | 7 | +6.6% | -11.2% to +10.9% | 0 | 2 |

# AIG across 2008-2026 (HINDSIGHT)

**Hindsight only: labels, never inputs.** 990 weekly dates, 2008-01-04 to 2026-12-18, none refused; 886 have a full two years behind them (to 2024-12-20). Tables by `python3 retro/tools/all_years_summary.py AIG --tables`, checked with `--check`.
"Right" is `call_check_2y`: CHEAP clears 15% a year or beats SPY, RICH does neither, FAIR lands between. "The same call on every date" is what that label would have scored if given on all 886 dates.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 415 | 254 (61%) | 42% | +34.1% | +4.1 | 53% |
| FAIR | 25 | 14 (56%) | 29% | +15.6% | +11.8 | 88% |
| RICH | 446 | 349 (78%) | 58% | +6.2% | -30.1 | 21% |
| All | 886 | 617 (70%) |  | +13.1% | -14.5 | 38% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 1.57-57.68 | 35/2/16 | -92.5% | -78.3 | 5 | 21 of 53 |
| 2009 | 0.42-50.23 | 52/0/0 | +18.4% | -13.3 | 21 | 23 of 52 |
| 2010 | 22.41-57.62 | 52/0/0 | +7.8% | -19.0 | 5 | 8 of 52 |
| 2011 | 20.07-61.18 | 52/0/0 | +61.3% | +27.2 | 36 | 37 of 52 |
| 2012 | 23.54-35.70 | 52/0/0 | +67.8% | +23.1 | 52 | 52 of 52 |
| 2013 | 35.09-52.30 | 7/0/46 | +35.4% | +5.2 | 32 | 14 of 53 |
| 2014 | 47.86-56.42 | 20/0/31 | +10.9% | -2.8 | 0 | 31 of 51 |
| 2015 | 48.87-64.25 | 8/0/45 | +8.8% | -15.6 | 2 | 52 of 53 |
| 2016 | 50.72-66.41 | 0/0/52 | +1.1% | -38.0 | 0 | 52 of 52 |
| 2017 | 59.03-66.81 | 0/0/52 | -10.9% | -35.0 | 0 | 52 of 52 |
| 2018 | 37.40-64.68 | 0/0/52 | -36.6% | -53.6 | 0 | 52 of 52 |
| 2019 | 40.18-57.45 | 0/0/52 | +7.6% | -44.2 | 0 | 52 of 52 |
| 2020 | 19.23-53.46 | 22/2/29 | +75.9% | +60.7 | 46 | 30 of 53 |
| 2021 | 37.44-60.01 | 9/16/27 | +16.4% | +16.2 | 11 | 18 of 52 |
| 2022 | 47.48-64.48 | 48/4/0 | +36.2% | +4.5 | 30 | 43 of 52 |
| 2023 | 47.24-67.75 | 52/0/0 | +38.9% | -10.7 | 36 | 36 of 52 |
| 2024 | 67.50-80.54 | 6/1/44 | +7.6% | -30.1 | 0 | 44 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 386 | +39.2% | +1.4 | 51% |
| tier ACCUMULATE | 18 | +43.7% | +24.8 | 78% |
| tier WATCHLIST | 63 | +19.0% | +12.9 | 75% |
| tier AVOID | 419 | +6.3% | -30.1 | 19% |
| price below the EPP floor | 507 | +32.0% | +2.9 | 53% |
| price above the EPP floor | 379 | +5.1% | -33.1 | 18% |
| CHEAP on the highest EPS of the history | 112 | +36.0% | -6.0 | 40% |
| CHEAP on a lower EPS | 303 | +30.6% | +9.6 | 58% |
| label holds in every robustness variant | 622 | +10.8% | -24.4 | 31% |
| label changes in some variant | 264 | +15.7% | +3.5 | 55% |

**What the whole series says (hypotheses for other tickers, never inputs):**

- **The labels did better than a constant call.** 617 of 886 were right (70%). CHEAP was right on 61% against 42% for calling every date CHEAP, RICH on 78% against 58%. FAIR has 25 dates and says little.
- **RICH was the useful label.** Its dates trailed SPY by a median of 30 points and beat it on 21%. CHEAP dates beat SPY on 53%, little more than a coin toss.
- **Whole years carry the score.** RICH was right on every date of 2016 to 2019, and CHEAP on every date of 2012. CHEAP was right on 8 of 52 dates in 2010. In 2008 AIG lost over 90% on most dates, with CHEAP on 35 of 53.
- **The panic floor separated well:** 53% of dates below it beat SPY, 18% of those above. The AVOID tier beat SPY on 19%, BUY on 51%.
- **Price, P/E percentile, floor distance and Ratio B ranked the return the right way in 14 to 17 of 17 years. The proxy composite did not** (right in 5, wrong in 12). The operating signals added nothing here that the price measures did not hold.
- **The robustness check helped.** Labels that held in every variant were right on 77% of dates, the others on 52%.
- **The anchor decided the label more often than the business did.** The switches of February 2008, 2013, 2014, 2015, 2020, 2022 and 2024 all fall on a change of the EPS year, with price moves of 0-7%.
- **What it cannot say.** Weekly dates overlap: 886 of them hold about eight separate two-year windows of one stock that went through a rescue, a recapitalization and a break-up. SPY's own rise since 2009 favours RICH in every count above.

**Where it stands on 2026-12-18:** $74.48, CHEAP, tier WATCHLIST, on FY25's $5.43 and revenue growth of 17% in one quarter. It has been CHEAP for two weeks. On premium growth instead, that date is not CHEAP, and no outcome exists yet.
