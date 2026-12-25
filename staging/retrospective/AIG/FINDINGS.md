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
