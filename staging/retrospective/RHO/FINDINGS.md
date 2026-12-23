# RHO 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 79 models were built, validated, firewalled, committed and pushed (retro/README.md, "RHO"). These are hypotheses for the
live model, to be tested on other tickers and periods; none may feed `retro/facts/RHO.json`, `retro/build_rho.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are
separate"). Tables: `python3 retro/generators/rho/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in Swiss francs, dividends in; "call held" is
`call_check_2y`). The benchmark is SPY in dollars, so the excess returns mix the franc-dollar rate into the comparison (the owner's open question, as for BMW, IBE and SNW).
`SERIES.md` prints "$" before franc prices (the shared table's fixed sign). Weekly dates overlap heavily: 79 dates are far fewer independent observations, and 26 dates (April to July
2008, July to October 2009) are missing because two company releases could not be reached, so compare hit rates with other tickers' only on the same dates.

## What happened, in one paragraph

The bearer share closed at CHF 206.50 on 2008-01-04, 130.30 at its low (2009-03-04) and 181.00 on 2009-12-30. The models said CHEAP and BUY on all 79 dates. Over two years, dividends in, the
39 dates of 2008 returned -23.4% to +3.7% (median -9.7%) and the 40 of 2009 -13.6% to +18.0% (median +1.6%). No date cleared the 15%/yr hurdle. The call check held on 12 of 79, all
between January and April 2008, and only because SPY fell more.

## Observations (hypotheses)

1. **The series' one message was wrong for a buyer.** CHEAP and BUY on every date, a gap of about +0.9 to +2 on the composite, and not one date that earned the hurdle over two or three years.
   The robustness block agreed with itself throughout: eight variants of one input each do not test the shared assumption behind them, the return of the multiple to its own median.
2. **The own-history multiple was the weak link.** The window's median (33x falling to 27x) comes from 1998-2003, on the bearer share, at a premium to the other line of up to 82%. The multiple
   went on falling instead. Hypothesis: when the first half of a ten-year window trades at about twice the second half, its median is no estimate of normal. Before any outcome a three- or
   five-year window moved no class here, so a shorter window alone would not have helped.
3. **Good results did not rescue the price.** Sales grew 4% to 12% in local currencies on every print and Diagnostics scored BULL on most. Hypothesis: for a drug maker the signals of this engine
   say little about the multiple.
4. **All 79 dates landed nearest BEAR at two years,** though BEAR assumes EPS falling 16.5% a year: the BEAR multiple (the 10th percentile), not its EPS, was the realistic part.
5. **The franc and pandemic orders sit inside BASE.** Growth in local currencies was 8 points above growth in francs in 2008. Before any outcome, using francs moved no class.
6. **The better entries were at the lows of February to June 2009** (+1% to +18% over two years on most of them), and even they missed the hurdle. The class did not separate them.
7. No conclusion here can say which EPS basis is better: Core EPS would have changed no class.

## Tables

### 2008 (39 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-30) | 39 | -9.7% | -23.4% to +3.7% | 0 | 12 | -14.9% | 12 |
| FY07E CHF 9.03 (2008-01-04 to 2008-01-25) | 4 | -6.1% | -12.2% to -5.9% | 0 | 3 | -21.1% | 3 |
| FY08E CHF 11.16 (2008-01-31 to 2008-12-30) | 35 | -9.7% | -23.4% to +3.7% | 0 | 9 | -12.2% | 9 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | -6.1% | -12.2% to -5.9% | 0 | 3 | -21.1% | 3 |
| latest print Q4 2007 (2008-01-31 to 2008-04-11) | 11 | -9.4% | -13.5% to -4.3% | 0 | 9 | -20.0% | 9 |
| latest print Q2 2008 (2008-07-22 to 2008-10-17) | 13 | -19.0% | -23.4% to +0.4% | 0 | 0 | -12.2% | 0 |
| latest print Q3 2008 (2008-10-22 to 2008-12-30) | 11 | -8.2% | -11.3% to +3.7% | 0 | 0 | -3.0% | 0 |

3y (39 dates with one): 0 of 39 cleared, 0 beat SPY; range -29.0% to +11.7%

1y range -37.4 13.7 excess 2y -58.8 10.4

drawdown -43.3 -29.9

### 2009 (40 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-12-30) | 40 | +1.6% | -13.6% to +18.0% | 0 | 0 | -4.7% | 0 |
| FY08E CHF 11.16 (2009-01-09 to 2009-01-30) | 4 | -9.7% | -13.6% to -7.2% | 0 | 0 | -8.8% | 0 |
| FY09E CHF 10.28 (2009-02-05 to 2009-12-30) | 36 | +2.3% | -6.8% to +18.0% | 0 | 0 | -4.3% | 0 |
| latest print Q3 2008 (2009-01-09 to 2009-01-30) | 4 | -9.7% | -13.6% to -7.2% | 0 | 0 | -8.8% | 0 |
| latest print Q4 2008 (2009-02-05 to 2009-04-09) | 10 | +2.3% | -2.9% to +18.0% | 0 | 0 | +2.1% | 0 |
| latest print Q1 2009 (2009-04-17 to 2009-07-17) | 14 | +9.1% | -1.4% to +15.3% | 0 | 0 | -3.7% | 0 |
| latest print Q3 2009 (2009-10-16 to 2009-12-30) | 12 | -2.3% | -6.8% to +1.0% | 0 | 0 | -13.9% | 0 |

3y (40 dates with one): 0 of 40 cleared, 0 beat SPY; range +5.2% to +36.3%

1y range -17.8 48.5 excess 2y -80.7 -14.4

drawdown -35.4 -29.9

Landing at two years: BEAR 79.

# RHO 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "RHO 2010-2013"). These are hypotheses to test on other tickers and periods; none may feed the fact sheet, the
builder, the engine or any rule. Tables: `python3 retro/generators/rho/findings_tables.py 2010,2011,2012,2013` (2-year total returns in Swiss francs, dividends in, against SPY in dollars). The weekly dates overlap heavily: 209 dates hold about two independent two-year periods.

## What happened, in one paragraph

The bearer share closed at CHF 183.70 on 2010-01-08, fell to 123.80 in 2011 and ended at 247.40 on 2013-12-30. The models said CHEAP on all 209 dates. Over two years 121 dates cleared the 15%/yr hurdle, 124 beat SPY and the call held on 127; the median return was +45%.
By year of the call the median was +18.7% (2010), +65.6% (2011), +59.1% (2012) and +20.8% (2013); the hurdle was cleared on 15 of 52, 52 of 52, 52 of 52 and 2 of 53 dates.

## Observations (hypotheses)

1. **The same call was wrong in 2008 and 2009, right in 2011 and 2012, and mostly short of the hurdle in 2010 and 2013.** A class that never changes carries no timing. From 2008 to 2013 its record is the share's own path, not a skill of the model.
2. **The best entries came when the price stood at 11x to 13x the standing EPS,** from late 2010 to 2011, after two years in which the same signal had lost money. The class said the same before and after; the multiple itself did not.
3. **The shorter window would have cost the most here.** Before any outcome a five-year window turned 97 dates from 2011-12-16 on to RICH. All 55 dates from then to the end of 2012 cleared the hurdle; of the 53 of 2013 only 2 did. In 2008-2009 the long window was the weak link. Neither length wins on this ticker.
4. **2013 is where the sensitivities pointed.** EPS as reported (from May), the other share line (from late May), kept impairments (from November) and weak signals (from January) each moved classes only in 2013, the year with the poorest result against the hurdle since 2010.
   Hypothesis: a CHEAP that several one-input changes can break deserves less weight than one that none can. It needs a test on other tickers.
5. **The one ACCUMULATE (2013-11-15) says nothing:** it returned +11.6%, like the dates around it.
6. **Flat sales did not stop the rerating.** Growth in local currencies was between 0% and 2% on every print from October 2010 to April 2012, and EPS on this basis fell in 2011. The return came from the multiple.
7. **The scenarios landed on BASE on 153 dates and on BEAR on 56** (2010 and early 2011), never higher.

## Tables

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-30) | 52 | +18.7% | -8.0% to +42.2% | 15 | 16 | +1.1% | 17 |
| FY09E CHF 10.28 (2010-01-08 to 2010-01-29) | 4 | -3.3% | -4.4% to -0.2% | 0 | 0 | -19.0% | 0 |
| FY10E CHF 11.37 (2010-02-04 to 2010-12-30) | 48 | +25.6% | -8.0% to +42.2% | 15 | 16 | +6.6% | 17 |
| latest print Q3 2009 (2010-01-08 to 2010-01-29) | 4 | -3.3% | -4.4% to -0.2% | 0 | 0 | -19.0% | 0 |
| latest print Q4 2009 (2010-02-04 to 2010-04-09) | 10 | +1.0% | -8.0% to +4.8% | 0 | 0 | -15.0% | 0 |
| latest print Q1 2010 (2010-04-16 to 2010-07-16) | 14 | +6.4% | -0.2% to +22.7% | 0 | 0 | -7.1% | 0 |
| latest print Q2 2010 (2010-07-23 to 2010-10-08) | 12 | +31.4% | +25.6% to +42.2% | 5 | 4 | +10.9% | 5 |
| latest print Q3 2010 (2010-10-15 to 2010-12-30) | 12 | +36.2% | +29.6% to +42.1% | 10 | 12 | +18.3% | 12 |

3y (52 dates with one): 30 of 52 cleared, 31 beat SPY; range +14.6% to +88.0%

1y range -23.4 21.3 excess 2y -36.1 24.4

drawdown -35.4 -23.1

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | +65.6% | +44.4% to +91.6% | 52 | 51 | +38.7% | 52 |
| FY10E CHF 11.37 (2011-01-07 to 2011-01-28) | 4 | +46.7% | +44.4% to +48.0% | 4 | 4 | +22.5% | 4 |
| FY11E CHF 12.30 (2011-02-03 to 2011-12-30) | 48 | +67.0% | +46.7% to +91.6% | 48 | 47 | +38.9% | 48 |
| latest print Q3 2010 (2011-01-07 to 2011-01-28) | 4 | +46.7% | +44.4% to +48.0% | 4 | 4 | +22.5% | 4 |
| latest print Q4 2010 (2011-02-03 to 2011-04-08) | 10 | +59.5% | +46.7% to +75.2% | 10 | 10 | +26.2% | 10 |
| latest print Q1 2011 (2011-04-15 to 2011-07-15) | 14 | +62.2% | +54.0% to +79.8% | 14 | 14 | +24.3% | 14 |
| latest print Q2 2011 (2011-07-22 to 2011-10-07) | 12 | +74.9% | +61.4% to +91.6% | 12 | 12 | +47.0% | 12 |
| latest print Q3 2011 (2011-10-14 to 2011-12-30) | 12 | +70.5% | +50.6% to +80.8% | 12 | 11 | +45.8% | 12 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +71.5% to +112.1%

1y range 3.6 40.9 excess 2y -1.3 50.3

drawdown -23.1 -16.9

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +59.1% | +45.1% to +76.8% | 52 | 51 | +41.9% | 52 |
| FY11E CHF 12.30 (2012-01-06 to 2012-01-27) | 4 | +55.2% | +54.7% to +60.1% | 4 | 4 | +37.6% | 4 |
| FY12E CHF 11.90 (2012-02-02 to 2012-12-28) | 48 | +59.6% | +45.1% to +76.8% | 48 | 47 | +42.1% | 48 |
| latest print Q3 2011 (2012-01-06 to 2012-01-27) | 4 | +55.2% | +54.7% to +60.1% | 4 | 4 | +37.6% | 4 |
| latest print Q4 2011 (2012-02-02 to 2012-04-05) | 10 | +66.4% | +58.7% to +72.6% | 10 | 10 | +45.3% | 10 |
| latest print Q1 2012 (2012-04-13 to 2012-07-20) | 15 | +60.6% | +52.1% to +76.8% | 15 | 15 | +47.2% | 15 |
| latest print Q2 2012 (2012-07-27 to 2012-10-12) | 12 | +53.8% | +45.8% to +61.2% | 12 | 12 | +39.9% | 12 |
| latest print Q3 2012 (2012-10-17 to 2012-12-28) | 11 | +56.7% | +45.1% to +64.6% | 11 | 10 | +40.0% | 11 |

3y (52 dates with one): 49 of 52 cleared, 49 beat SPY; range +49.7% to +88.1%

1y range 16.3 62.5 excess 2y -1.0 32.2

drawdown -16.9 -16.9

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-12-30) | 52 | +20.8% | +11.1% to +49.2% | 2 | 6 | +13.5% | 6 |
| class CHEAP, legacy tier ACCUMULATE (2013-11-15 to 2013-11-15) | 1 | +11.6% | +11.6% to +11.6% | 0 | 0 | +4.8% | 0 |
| FY12E CHF 11.90 (2013-01-04 to 2013-01-25) | 4 | +47.5% | +28.5% to +49.2% | 2 | 2 | +34.3% | 2 |
| FY13E CHF 13.21 (2013-01-31 to 2013-03-15) | 7 | +29.1% | +26.6% to +31.6% | 0 | 0 | +23.8% | 0 |
| FY13E CHF 13.08 (2013-03-22 to 2013-12-30) | 42 | +18.3% | +11.1% to +31.9% | 0 | 4 | +11.7% | 4 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +47.5% | +28.5% to +49.2% | 2 | 2 | +34.3% | 2 |
| latest print Q4 2012 (2013-01-31 to 2013-04-05) | 10 | +29.1% | +24.7% to +31.9% | 0 | 0 | +22.9% | 0 |
| latest print Q1 2013 (2013-04-12 to 2013-07-19) | 15 | +20.8% | +14.1% to +28.2% | 0 | 0 | +13.1% | 0 |
| latest print Q2 2013 (2013-07-26 to 2013-10-11) | 12 | +18.7% | +11.1% to +27.4% | 0 | 0 | +13.4% | 0 |
| latest print Q3 2013 (2013-10-18 to 2013-12-30) | 12 | +15.2% | +11.6% to +20.5% | 0 | 4 | +7.1% | 4 |

3y (53 dates with one): 1 of 53 cleared, 7 beat SPY; range +0.2% to +52.1%

1y range 7.6 34.2 excess 2y -19.2 5.4

drawdown -16.9 -15.4

Landing at two years: BASE 153, BEAR 56.

# RHO 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 208 models were built, validated, firewalled, committed and pushed (retro/README.md, "RHO 2014-2017"). These are hypotheses to test on other tickers and periods; none may feed the fact sheet, the
builder, the engine or any rule. Tables: `python3 retro/generators/rho/findings_tables.py 2014,2015,2016,2017` (2-year total returns in Swiss francs, dividends in, against SPY in dollars). The weekly dates overlap heavily: 208 dates hold about two independent two-year periods.

## What happened, in one paragraph

The bearer share closed at CHF 255.25 on 2014-01-10 and at 246.20 on 2017-12-29: four years without a gain in the price. The models said CHEAP on 11 dates, FAIR on 10 and RICH on 187, every date from 2015-02-20 among them. Over two years the median return was +3.6%; 6 dates of 208 cleared the 15%/yr hurdle and 16 beat SPY.
The call held on 183: 173 of 187 RICH, 8 of 10 FAIR and 2 of 11 CHEAP. The 14 RICH calls that failed all date from 2017-09-29 on.

## Observations (hypotheses)

1. **RICH was right for three years and wrong at the end.** All 135 RICH dates of 2014-2016 held (median +0.2%, 23.8 points behind SPY at the median). From late July 2017 on 14 of 23 beat SPY, with a median return of +22.9%, and the model still said RICH and AVOID. As with CHEAP in 2008-2013, a class that does not change carries no timing.
2. **The tiers did not rank the returns.** Median two-year return: BUY +5.7% (8 dates), ACCUMULATE +1.3% (31), WATCHLIST +1.0% (34), AVOID +6.1% (135). The AVOID figure comes from 2017; the eight BUY dates lie between January and April 2014.
3. **CHEAP was wrong when it stood on the window alone.** Nine of the 11 CHEAP dates of early 2014 failed. Before any outcome a five-year window turned all 11 to RICH, and so did weak signals or EPS as reported in every year. It repeats what 2013 suggested: a CHEAP that several one-input changes break deserves less weight.
   It is the same share and the same months, so not an independent test.
4. **The firm part of the series was the better one.** No single change of EPS basis, share line or five-year window moved a RICH date after 2015-02-13, and those calls held on 136 of 150 dates (91%). The fragile 58 dates before them held on 47 (81%), a small difference. Worth testing on other tickers: does the count of one-input changes that move a class predict whether it holds?
5. **Reported growth was not the driver.** Growth in local currencies was 4% to 6% on every print, and the share still went nowhere for three years; EPS on this basis fell from CHF 13.88 (2013) to 12.51 (2015) as InterMune's amortisation came in. The return of 2018-2019 followed prints that looked no different from those before.
6. **The half-year 2015 results left at the full year 2014 cost nothing visible:** the 27 dates are RICH on either basis, and all held.
7. **The scenarios landed on BASE on 176 dates, BULL on 30 and XBULL on 2,** never on BEAR; the deepest fall within two years was 22%.

## Tables

### 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2014-01-10 to 2014-04-04) | 5 | -1.9% | -2.7% to +8.4% | 0 | 0 | +0.4% | 0 |
| class CHEAP, legacy tier BUY (2014-01-17 to 2014-04-11) | 6 | +7.6% | +4.5% to +14.2% | 0 | 2 | +5.6% | 2 |
| class FAIR, legacy tier ACCUMULATE (2014-02-21 to 2014-10-17) | 5 | +1.1% | -3.6% to +4.0% | 0 | 0 | -0.6% | 3 |
| class FAIR, legacy tier BUY (2014-04-16 to 2014-04-25) | 2 | +5.6% | +4.9% to +5.6% | 0 | 0 | +3.6% | 2 |
| class RICH, legacy tier ACCUMULATE (2014-05-09 to 2014-10-10) | 19 | +1.9% | -1.3% to +6.3% | 0 | 0 | -1.1% | 19 |
| class RICH, legacy tier WATCHLIST (2014-09-12 to 2014-12-30) | 14 | -6.6% | -13.3% to -3.5% | 0 | 0 | -7.8% | 14 |
| class RICH, legacy tier AVOID (2014-12-05 to 2014-12-05) | 1 | -16.2% | -16.2% to -16.2% | 0 | 0 | -14.0% | 1 |
| FY13E CHF 13.08 (2014-01-10 to 2014-01-24) | 3 | +8.4% | +7.6% to +14.2% | 0 | 2 | +5.6% | 2 |
| FY14E CHF 13.88 (2014-01-31 to 2014-12-30) | 49 | +0.2% | -16.2% to +11.5% | 0 | 0 | -1.5% | 39 |
| latest print Q3 2013 (2014-01-10 to 2014-01-24) | 3 | +8.4% | +7.6% to +14.2% | 0 | 2 | +5.6% | 2 |
| latest print Q4 2013 (2014-01-31 to 2014-04-11) | 11 | +1.6% | -3.6% to +11.5% | 0 | 0 | +0.4% | 2 |
| latest print Q1 2014 (2014-04-16 to 2014-07-18) | 14 | +4.4% | -0.7% to +6.3% | 0 | 0 | -0.1% | 14 |
| latest print Q2 2014 (2014-07-25 to 2014-10-10) | 12 | +0.1% | -5.9% to +4.9% | 0 | 0 | -1.9% | 12 |
| latest print Q3 2014 (2014-10-17 to 2014-12-30) | 12 | -8.6% | -16.2% to -3.5% | 0 | 0 | -9.0% | 11 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -7.7% to +15.7%

1y range -4.6 12.7 excess 2y -30.0 3.2

drawdown -22.3 -15.4

### 2015 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2015-01-09 to 2015-10-09) | 18 | +2.9% | -5.5% to +8.3% | 0 | 0 | -5.5% | 18 |
| class FAIR, legacy tier ACCUMULATE (2015-01-16 to 2015-01-23) | 2 | +3.6% | -0.0% to +3.6% | 0 | 0 | -0.9% | 2 |
| class FAIR, legacy tier WATCHLIST (2015-02-13 to 2015-02-13) | 1 | +5.3% | +5.3% to +5.3% | 0 | 0 | -1.1% | 1 |
| class RICH, legacy tier AVOID (2015-03-20 to 2015-12-30) | 31 | -1.9% | -8.5% to +6.2% | 0 | 0 | -8.7% | 31 |
| FY14E CHF 13.88 (2015-01-09 to 2015-01-23) | 3 | -0.0% | -5.5% to +3.6% | 0 | 0 | -2.4% | 3 |
| FY15E CHF 13.75 (2015-01-29 to 2015-12-30) | 49 | +0.7% | -8.5% to +8.3% | 0 | 0 | -7.0% | 49 |
| latest print Q3 2014 (2015-01-09 to 2015-01-23) | 3 | -0.0% | -5.5% to +3.6% | 0 | 0 | -2.4% | 3 |
| latest print Q4 2014 (2015-01-29 to 2015-04-17) | 12 | +2.2% | -1.2% to +5.3% | 0 | 0 | -6.4% | 12 |
| latest print Q1 2015 (2015-04-23 to 2015-07-17) | 13 | +3.8% | -1.5% to +8.3% | 0 | 0 | -7.0% | 13 |
| latest print Q2 2015 (2015-07-24 to 2015-10-16) | 13 | +0.2% | -4.8% to +4.6% | 0 | 0 | -5.7% | 13 |
| latest print Q3 2015 (2015-10-23 to 2015-12-30) | 11 | -4.1% | -8.5% to -2.3% | 0 | 0 | -8.8% | 11 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -11.0% to +6.5%

1y range -14.2 7.5 excess 2y -42.3 -9.1

drawdown -21.1 -18.8

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 51 | +1.1% | -10.0% to +21.9% | 0 | 0 | -2.8% | 51 |
| class RICH, legacy tier WATCHLIST (2016-01-15 to 2016-01-15) | 1 | +4.0% | +4.0% to +4.0% | 0 | 0 | -1.9% | 1 |
| FY15E CHF 13.75 (2016-01-08 to 2016-01-22) | 3 | +2.6% | -2.7% to +4.0% | 0 | 0 | -4.6% | 3 |
| FY16E CHF 12.51 (2016-01-29 to 2016-12-30) | 49 | +1.1% | -10.0% to +21.9% | 0 | 0 | -2.7% | 49 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +2.6% | -2.7% to +4.0% | 0 | 0 | -4.6% | 3 |
| latest print Q4 2015 (2016-01-29 to 2016-04-15) | 12 | -3.5% | -8.6% to -0.3% | 0 | 0 | -0.4% | 12 |
| latest print Q1 2016 (2016-04-20 to 2016-07-15) | 13 | -5.0% | -10.0% to +3.7% | 0 | 0 | -4.6% | 13 |
| latest print Q2 2016 (2016-07-22 to 2016-10-14) | 13 | +6.1% | +1.1% to +9.0% | 0 | 0 | -3.9% | 13 |
| latest print Q3 2016 (2016-10-21 to 2016-12-30) | 11 | +13.0% | +6.9% to +21.9% | 0 | 0 | -0.3% | 11 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +5.4% to +44.8%

1y range -6.7 15.6 excess 2y -56.3 -3.3

drawdown -22.1 -15.2

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +16.1% | +1.7% to +35.0% | 6 | 14 | +3.0% | 38 |
| FY16E CHF 12.51 (2017-01-06 to 2017-01-27) | 4 | +12.5% | +8.2% to +15.1% | 0 | 0 | -2.0% | 4 |
| FY17E CHF 13.49 (2017-02-02 to 2017-12-29) | 48 | +16.5% | +1.7% to +35.0% | 6 | 14 | +4.1% | 34 |
| latest print Q3 2016 (2017-01-06 to 2017-01-27) | 4 | +12.5% | +8.2% to +15.1% | 0 | 0 | -2.0% | 4 |
| latest print Q4 2016 (2017-02-02 to 2017-04-21) | 12 | +13.8% | +9.7% to +17.1% | 0 | 0 | -4.2% | 12 |
| latest print Q1 2017 (2017-04-28 to 2017-07-21) | 13 | +12.4% | +1.7% to +22.0% | 0 | 0 | -1.5% | 13 |
| latest print Q2 2017 (2017-07-28 to 2017-10-13) | 12 | +18.2% | +13.9% to +22.9% | 0 | 3 | +5.6% | 9 |
| latest print Q3 2017 (2017-10-20 to 2017-12-29) | 11 | +32.3% | +27.4% to +35.0% | 6 | 11 | +12.2% | 0 |

3y (52 dates with one): 0 of 52 cleared, 27 beat SPY; range +21.4% to +48.5%

1y range -14.4 12.2 excess 2y -23.1 11.4

drawdown -22.1 -16.8

Landing at two years: BASE 176, BULL 30, XBULL 2.

# RHO 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "RHO 2018-2021"). These are hypotheses to test on other tickers and periods; none may feed the fact sheet, the
builder, the engine or any rule. Tables: `python3 retro/generators/rho/findings_tables.py 2018,2019,2020,2021` (2-year total returns in Swiss francs, dividends in, against SPY in dollars). The weekly dates overlap heavily: 209 dates hold about two independent two-year periods.

## What happened, in one paragraph

The bearer share closed at CHF 254.20 on 2018-01-05 and at 408.80 on 2021-12-30, then lost up to 43% within two years of the last dates. The models said CHEAP on 4 dates, FAIR on 32 and RICH on 173. Over two years the median return was +29.8%; 89 dates of 209 cleared the 15%/yr hurdle and
73 beat SPY. The call held on 95: 78 of 173 RICH, 14 of 32 FAIR and 3 of 4 CHEAP. RICH failed on almost every date of 2018 and 2019 and held on 46 of 52 in 2021.

## Observations (hypotheses)

1. **RICH was wrong for two years, then right.** Of the 55 RICH dates up to January 2019 only 5 held (median +41.0%, 24 points ahead of SPY at the median). In 2020 26 of 50 held, in 2021 46 of 52 (median -17.7%). Together with 2015-2017 the share was RICH for most of seven years, and the timing inside that run did not come from the class.
2. **What the model missed in 2018 was the EPS step.** EPS on this basis stood still from 2013 to 2017 and rose 20.5% in 2018, more than half of it the US tax reform. The Core EPS target of high single digits, then mid-teens, was public from February and July 2018, but the rule reads no target on another basis, so EPS stood at 2017's CHF 13.99 all year.
   A hypothesis for other tickers: does a published target far above the standing EPS's growth predict a failed RICH?
3. **The tiers ranked the returns in this range.** Median two-year return: ACCUMULATE +45.9% (31 dates), WATCHLIST +41.0% (60), AVOID +16.5% (117), BUY +44.5% (1). They did not in 2014-2017. AVOID covers nearly all of 2021, so this is mostly one fall.
4. **The firm part of the series was the better one again, but less clearly than it looks.** On the 90 dates from 2020-04-17, which no one-input change but the best signals moves, the call held on 64 (71%); on the 119 before, on 31 (26%). In 2014-2017 the split was 91% against 81%. The calendar explains much of it: the firm dates are those before the fall.
5. **The dates off RICH beat the hurdle and lost to SPY.** The 36 CHEAP and FAIR dates returned +36.1% at the median, and 5 beat SPY, which rose more after the spring of 2020. The franc price cleared 15% a year on 19 of them.
6. **The highest multiple came with the worst returns.** From August to December 2021 the P/E stood at 21.6 to 23.1 times on COVID-19 test sales the company itself expected to fall (release of 22 July 2021). The price landed at BEAR on 17 dates, all from 2021-08-20 on. The model shows the test sales in a note and does not take them out of growth.
7. **The half-year 2019 results left at the full year 2018 cost little:** 24 of those 27 dates cleared the hurdle whatever the class. The figures published a year later would have moved 7 from FAIR to RICH, the worse call.
8. **The repurchase from Novartis changed no class,** and it is text only in the models, so this series says nothing about what it was worth.

## Tables

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-14) | 22 | +37.4% | +24.1% to +49.6% | 16 | 16 | +28.0% | 5 |
| class RICH, legacy tier WATCHLIST (2018-02-02 to 2018-12-28) | 23 | +50.0% | +31.5% to +62.5% | 22 | 21 | +31.2% | 0 |
| class RICH, legacy tier ACCUMULATE (2018-02-09 to 2018-06-15) | 6 | +60.0% | +33.0% to +65.9% | 6 | 6 | +34.5% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2018-06-08 to 2018-06-08) | 1 | +63.0% | +63.0% to +63.0% | 1 | 1 | +41.7% | 1 |
| FY17E CHF 13.49 (2018-01-05 to 2018-01-26) | 4 | +42.9% | +28.7% to +43.1% | 3 | 4 | +16.8% | 0 |
| FY18E CHF 13.99 (2018-02-02 to 2018-12-28) | 48 | +44.4% | +24.1% to +65.9% | 42 | 40 | +29.5% | 6 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | +42.9% | +28.7% to +43.1% | 3 | 4 | +16.8% | 0 |
| latest print Q4 2017 (2018-02-02 to 2018-04-20) | 12 | +47.6% | +31.5% to +59.4% | 11 | 12 | +29.5% | 0 |
| latest print Q1 2018 (2018-04-27 to 2018-07-20) | 13 | +60.0% | +47.6% to +65.9% | 13 | 13 | +33.6% | 1 |
| latest print Q2 2018 (2018-07-27 to 2018-10-12) | 12 | +39.0% | +36.2% to +50.0% | 12 | 12 | +29.4% | 0 |
| latest print Q3 2018 (2018-10-18 to 2018-12-28) | 11 | +32.5% | +24.1% to +37.2% | 6 | 3 | +29.1% | 5 |

3y (52 dates with one): 41 of 52 cleared, 34 beat SPY; range +31.6% to +84.1%

1y range 1.1 34.0 excess 2y -22.3 53.3

drawdown -22.5 -9.9

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 7 | +32.6% | +31.6% to +37.8% | 6 | 0 | +25.5% | 1 |
| class FAIR, legacy tier ACCUMULATE (2019-02-01 to 2019-09-13) | 21 | +36.1% | +26.2% to +59.4% | 12 | 4 | +21.8% | 11 |
| class FAIR, legacy tier WATCHLIST (2019-02-15 to 2019-10-17) | 10 | +24.5% | +18.4% to +45.0% | 3 | 0 | +18.2% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2019-05-10 to 2019-05-10) | 1 | +31.5% | +31.5% to +31.5% | 0 | 0 | +24.4% | 0 |
| class RICH, legacy tier WATCHLIST (2019-06-21 to 2019-12-13) | 13 | +42.2% | +36.2% to +45.8% | 13 | 0 | +18.8% | 0 |
| FY18E CHF 13.99 (2019-01-04 to 2019-01-25) | 4 | +32.6% | +32.4% to +36.6% | 4 | 0 | +26.4% | 0 |
| FY19E CHF 16.86 (2019-02-01 to 2019-12-27) | 48 | +38.8% | +18.4% to +59.4% | 30 | 4 | +19.7% | 15 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | +32.6% | +32.4% to +36.6% | 4 | 0 | +26.4% | 0 |
| latest print Q4 2018 (2019-02-01 to 2019-04-12) | 11 | +24.5% | +18.4% to +29.1% | 0 | 0 | +18.4% | 1 |
| latest print Q1 2019 (2019-04-18 to 2019-07-19) | 14 | +36.1% | +26.7% to +53.7% | 8 | 2 | +20.3% | 4 |
| latest print Q2 2019 (2019-07-26 to 2019-10-11) | 12 | +52.4% | +40.1% to +59.4% | 12 | 2 | +22.1% | 8 |
| latest print Q3 2019 (2019-10-17 to 2019-12-27) | 11 | +40.5% | +31.6% to +45.8% | 10 | 0 | +18.2% | 2 |

3y (52 dates with one): 23 of 52 cleared, 31 beat SPY; range +25.1% to +72.4%

1y range -0.5 35.8 excess 2y -24.6 6.9

drawdown -22.5 -22.5

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-30) | 37 | +22.4% | +4.5% to +36.8% | 2 | 12 | +17.7% | 23 |
| class RICH, legacy tier WATCHLIST (2020-01-31 to 2020-12-23) | 13 | +30.1% | +23.0% to +47.3% | 5 | 7 | +25.7% | 3 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-03-13) | 1 | +44.5% | +44.5% to +44.5% | 1 | 0 | +35.4% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2020-03-20 to 2020-03-20) | 1 | +45.9% | +45.9% to +45.9% | 1 | 0 | +32.7% | 1 |
| class FAIR, legacy tier ACCUMULATE (2020-03-27 to 2020-03-27) | 1 | +43.3% | +43.3% to +43.3% | 1 | 0 | +28.3% | 0 |
| FY19E CHF 16.86 (2020-01-03 to 2020-01-24) | 4 | +32.5% | +21.6% to +36.8% | 2 | 0 | +15.2% | 2 |
| FY20E CHF 18.57 (2020-01-31 to 2020-12-30) | 49 | +25.1% | +4.5% to +47.3% | 8 | 19 | +21.0% | 26 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +32.5% | +21.6% to +36.8% | 2 | 0 | +15.2% | 2 |
| latest print Q4 2019 (2020-01-31 to 2020-04-17) | 12 | +35.1% | +15.3% to +47.3% | 6 | 0 | +20.6% | 8 |
| latest print Q1 2020 (2020-04-23 to 2020-07-17) | 13 | +17.2% | +4.5% to +22.5% | 0 | 0 | +15.1% | 13 |
| latest print Q2 2020 (2020-07-24 to 2020-10-09) | 12 | +27.2% | +17.5% to +30.3% | 0 | 7 | +22.0% | 5 |
| latest print Q3 2020 (2020-10-16 to 2020-12-30) | 12 | +30.1% | +21.5% to +42.5% | 2 | 12 | +25.9% | 0 |

3y (53 dates with one): 0 of 53 cleared, 1 beat SPY; range -12.1% to +25.6%

1y range -6.1 37.2 excess 2y -53.4 26.2

drawdown -22.5 -16.2

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2021-01-08 to 2021-01-08) | 1 | +22.2% | +22.2% to +22.2% | 0 | 1 | +24.4% | 0 |
| class RICH, legacy tier AVOID (2021-01-15 to 2021-12-30) | 51 | -18.3% | -33.7% to +14.8% | 0 | 5 | -9.8% | 46 |
| FY20E CHF 18.57 (2021-01-08 to 2021-01-29) | 4 | +14.8% | +12.6% to +22.2% | 0 | 4 | +21.0% | 0 |
| FY21E CHF 17.70 (2021-02-05 to 2021-12-30) | 48 | -20.7% | -33.7% to +9.0% | 0 | 2 | -12.1% | 46 |
| latest print Q3 2020 (2021-01-08 to 2021-01-29) | 4 | +14.8% | +12.6% to +22.2% | 0 | 4 | +21.0% | 0 |
| latest print Q4 2020 (2021-02-05 to 2021-04-16) | 11 | -3.5% | -8.8% to +9.0% | 0 | 0 | +16.9% | 11 |
| latest print Q1 2021 (2021-04-22 to 2021-07-16) | 13 | -3.5% | -21.3% to +2.6% | 0 | 2 | +2.3% | 11 |
| latest print Q2 2021 (2021-07-23 to 2021-10-15) | 13 | -25.0% | -28.3% to -18.3% | 0 | 0 | -17.0% | 13 |
| latest print Q3 2021 (2021-10-21 to 2021-12-30) | 11 | -31.1% | -33.7% to -27.9% | 0 | 0 | -25.2% | 11 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -27.6% to -2.7%

1y range -10.1 35.8 excess 2y -35.8 17.3

drawdown -42.9 -20.8

Landing at two years: BULL 84, BASE 60, XBULL 48, BEAR 17.

# RHO 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 207 models were built, validated, firewalled, committed and pushed (retro/README.md, "RHO 2022-2026"). These are hypotheses to test on other tickers and periods; none may feed the fact sheet, the
builder, the engine or any rule. Tables: `python3 retro/generators/rho/findings_tables.py 2022,2023,2024,2025,2026` (2-year total returns in Swiss francs, dividends in, against SPY in dollars). Only the 108 dates to 2024-01-26 have a two-year result; they overlap heavily and hold about one
independent two-year period. The 99 dates from 2025-01-31 on wait for their horizon.
The 52 dates from 2024-02-02 to 2025-01-24 were refused: the amortisation of 2023, which EPS on this basis needs, is in no permitted document before the Finance Report 2024 (30 January 2025), and a year standing at 2022's figures would carry the wrong name.
The returns count CHF 10.799 in March 2026, what a holder of the bearer share received in cash: the dividend of CHF 9.80 and CHF 0.999 of par value repaid. Yahoo's figure is right.

## What happened, in one paragraph

The bearer share closed at CHF 404.20 on 2022-01-07, peaked at 433.00 on 2022-04-08, fell to 231.60 on 2024-04-05 and stood at 410.80 on 2026-12-18. The models said RICH to February 2023, mostly CHEAP from then to January 2024 and from April to November 2025, and RICH since. Over two years the
108 scored dates returned -12.9% at the median; 8 cleared the 15%/yr hurdle and none beat SPY. The call held on 79: all 71 RICH, 8 of 32 CHEAP and none of 5 FAIR.

## Observations (hypotheses)

1. **RICH had its best stretch.** All 71 scored dates held, with a median return of -21.0%, 57 points behind SPY. With 2021 that makes 117 of 123. The multiple of 2021 and early 2022 rested on test sales that the company itself said would fall.
2. **CHEAP was right about the price and wrong against the index.** Its 32 scored dates returned +20.1% at the median, between -4.2% and +42.6%, but only 8 cleared 15% a year and none beat SPY, which was 30 points ahead at the median. The franc's rise against the dollar is part of that gap.
3. **It came early.** The first CHEAP date (2023-02-10, CHF 307.00) was followed by another fall of about a quarter. All eight dates that cleared the hurdle lie between 2023-11-24 and 2024-01-26, near the low.
4. **Class and tier disagreed in 2023.** Between May and September 14 RICH dates carried ACCUMULATE or BUY: the P/E sat just above the line while the EPP gap was already small. They returned -6.5% to +9.1%, so RICH was the better word there.
5. **The gap sits where the shares were cheapest.** The lowest close of the range, CHF 231.60, falls among the 52 refused dates. Results for CHEAP in this range are therefore incomplete, and probably look worse than a full series would: the shares stood at 293.00 on the last refused date.
6. **An early look at 2025.** The one-year view of the 29 CHEAP dates is +29.2% at the median and that of the 19 RICH dates with one is +23.7%: a rising share lifted both, and CHEAP by a little more. One year is not the horizon the call is judged on.
7. **The CHEAP dates rest on leaving impairments out of EPS** (41 of the 61 change with EPS as reported). Nothing here says which basis is better: only 32 of them have a result.

## Tables

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 50 | -22.7% | -41.8% to -13.3% | 0 | 0 | -29.6% | 50 |
| class RICH, legacy tier WATCHLIST (2022-05-13 to 2022-06-17) | 2 | -16.1% | -23.3% to -16.1% | 0 | 0 | -23.7% | 2 |
| FY21E CHF 17.70 (2022-01-07 to 2022-01-28) | 4 | -26.6% | -28.0% to -25.3% | 0 | 0 | -26.8% | 4 |
| FY22E CHF 18.25 (2022-02-04 to 2022-12-30) | 48 | -22.3% | -41.8% to -13.3% | 0 | 0 | -29.7% | 48 |
| latest print Q3 2021 (2022-01-07 to 2022-01-28) | 4 | -26.6% | -28.0% to -25.3% | 0 | 0 | -26.8% | 4 |
| latest print Q4 2021 (2022-02-04 to 2022-04-22) | 12 | -32.0% | -41.8% to -27.1% | 0 | 0 | -28.8% | 12 |
| latest print Q1 2022 (2022-04-26 to 2022-07-15) | 12 | -23.0% | -32.3% to -16.1% | 0 | 0 | -28.7% | 12 |
| latest print Q2 2022 (2022-07-22 to 2022-10-14) | 13 | -18.2% | -23.1% to -13.3% | 0 | 0 | -32.0% | 13 |
| latest print Q3 2022 (2022-10-19 to 2022-12-30) | 11 | -21.5% | -23.1% to -18.6% | 0 | 0 | -28.0% | 11 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -32.1% to +1.6%

1y range -35.2 -7.1 excess 2y -86.8 -31.2

drawdown -46.5 -36.1

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-01-27) | 4 | -12.5% | -17.9% to -7.5% | 0 | 0 | -22.1% | 4 |
| class RICH, legacy tier WATCHLIST (2023-02-03 to 2023-02-03) | 1 | -0.6% | -0.6% to -0.6% | 0 | 0 | -16.7% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2023-02-10 to 2023-02-10) | 1 | +7.1% | +7.1% to +7.1% | 0 | 0 | -10.8% | 0 |
| class CHEAP, legacy tier BUY (2023-02-17 to 2023-12-29) | 27 | +19.3% | -4.2% to +37.2% | 5 | 0 | +5.9% | 5 |
| class FAIR, legacy tier BUY (2023-04-27 to 2023-10-13) | 5 | +0.4% | -2.7% to +18.5% | 0 | 0 | -2.4% | 0 |
| class RICH, legacy tier ACCUMULATE (2023-05-05 to 2023-06-09) | 6 | -4.1% | -6.5% to +0.9% | 0 | 0 | -7.5% | 6 |
| class RICH, legacy tier BUY (2023-06-16 to 2023-09-15) | 8 | +4.7% | -2.9% to +9.1% | 0 | 0 | +2.4% | 8 |
| FY22E CHF 18.25 (2023-01-06 to 2023-01-27) | 4 | -12.5% | -17.9% to -7.5% | 0 | 0 | -22.1% | 4 |
| FY23E CHF 19.25 (2023-02-03 to 2023-12-29) | 48 | +6.7% | -6.5% to +37.2% | 5 | 0 | +1.8% | 20 |
| latest print Q3 2022 (2023-01-06 to 2023-01-27) | 4 | -12.5% | -17.9% to -7.5% | 0 | 0 | -22.1% | 4 |
| latest print Q4 2022 (2023-02-03 to 2023-04-21) | 12 | +15.0% | -4.2% to +22.4% | 0 | 0 | -2.6% | 1 |
| latest print Q1 2023 (2023-04-27 to 2023-07-21) | 13 | -0.6% | -6.5% to +3.3% | 0 | 0 | -3.9% | 7 |
| latest print Q2 2023 (2023-07-28 to 2023-10-13) | 12 | +6.0% | -2.9% to +20.4% | 0 | 0 | +4.4% | 7 |
| latest print Q3 2023 (2023-10-20 to 2023-12-29) | 11 | +27.5% | +15.2% to +37.2% | 5 | 0 | +12.7% | 5 |

3y (51 dates with one): 10 of 52 cleared, 6 beat SPY; range +2.4% to +75.2%

1y range -21.6 26.2 excess 2y -74.8 -10.5

drawdown -35.1 -24.7

### 2024 (4 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-01-26) | 4 | +41.7% | +29.5% to +42.6% | 3 | 0 | +11.8% | 3 |
| FY23E CHF 19.25 (2024-01-05 to 2024-01-26) | 4 | +41.7% | +29.5% to +42.6% | 3 | 0 | +11.8% | 3 |
| latest print Q3 2023 (2024-01-05 to 2024-01-26) | 4 | +41.7% | +29.5% to +42.6% | 3 | 0 | +11.8% | 3 |

3y: none yet

1y range 3.6 14.8 excess 2y -20.5 -2.5

drawdown -24.7 -24.7

Landing at two years: BEAR 65, BASE 43. The dates of 2025 and 2026 have no two-year result yet.


# RHO across 2008-2026 (HINDSIGHT)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py RHO` from the archived models and outcomes; nothing was rebuilt. Labels and hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a
label adds information only above it. The 813 scored dates overlap heavily: they span about eight separate two-year periods, so small differences mean nothing. Returns are in Swiss francs, the index (SPY) in dollars. 78 dates are missing (26 of 2008-2009, 52 of 2024-2025: data
reachability), both times around a low of the price.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 335 | 152 (45%) | 34% | +22.7% | -6.0 | 41% |
| FAIR | 47 | 22 (47%) | 39% | +26.7% | -16.5 | 9% |
| RICH | 431 | 322 (75%) | 66% | +4.3% | -17.1 | 19% |
| All | 813 | 496 (61%) |  | +13.4% | -13.4 | 28% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 155.20-225.00 | 39/0/0 | -9.7% | -10.7 | 0 | 12 of 39 |
| 2009 | 133.50-181.00 | 40/0/0 | +1.3% | -44.9 | 0 | 0 of 40 |
| 2010 | 138.50-189.70 | 52/0/0 | +18.2% | -11.7 | 15 | 17 of 52 |
| 2011 | 131.90-166.60 | 52/0/0 | +64.8% | +30.5 | 52 | 52 of 52 |
| 2012 | 159.00-189.60 | 52/0/0 | +58.9% | +13.3 | 52 | 52 of 52 |
| 2013 | 191.80-254.00 | 53/0/0 | +20.5% | -8.3 | 2 | 6 of 53 |
| 2014 | 243.00-289.00 | 11/7/34 | +0.7% | -12.4 | 0 | 41 of 52 |
| 2015 | 246.90-277.75 | 0/3/49 | +0.6% | -20.8 | 0 | 52 of 52 |
| 2016 | 224.60-263.75 | 0/0/52 | +1.9% | -34.1 | 0 | 52 of 52 |
| 2017 | 231.20-270.00 | 0/0/52 | +16.1% | -6.6 | 6 | 38 of 52 |
| 2018 | 211.60-257.20 | 1/0/51 | +43.0% | +25.8 | 45 | 6 of 52 |
| 2019 | 248.80-312.20 | 1/31/20 | +36.8% | -13.4 | 34 | 15 of 52 |
| 2020 | 277.40-352.20 | 2/1/50 | +25.7% | -5.9 | 10 | 28 of 53 |
| 2021 | 303.80-409.60 | 0/0/52 | -18.0% | -23.1 | 0 | 46 of 52 |
| 2022 | 346.20-433.00 | 0/0/52 | -22.9% | -60.3 | 0 | 52 of 52 |
| 2023 | 251.00-357.00 | 28/5/19 | +5.7% | -40.6 | 5 | 24 of 52 |
| 2024 | 263.40-272.20 | 4/0/0 | +38.8% | -8.8 | 3 | 3 of 4 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 340 | +20.9% | -7.7 | 41% |
| tier ACCUMULATE | 70 | +6.0% | -11.9 | 16% |
| tier WATCHLIST | 97 | +27.7% | -14.2 | 30% |
| tier AVOID | 306 | +2.5% | -22.3 | 15% |
| price below the EPP floor | 282 | +22.8% | -3.5 | 46% |
| price above the EPP floor | 531 | +9.7% | -14.7 | 18% |
| CHEAP on a lower EPS | 335 | +22.7% | -6.0 | 41% |
| label holds in every robustness variant | 515 | +11.5% | -11.1 | 34% |
| label changes in some variant | 298 | +14.8% | -14.6 | 16% |

**Two rows need care.** The tool cannot read the EPS in use from RHO's summaries (it expects a price without a blank, and these say "CHF 282"), so "CHEAP on the highest EPS" shows no date and "CHEAP on a lower EPS" simply repeats all CHEAP dates. Read from the models' own fields instead:

| Call and the EPS it stands on | dates | right | median 2y return | beat SPY |
|---|---|---|---|---|
| CHEAP, the highest EPS of the history | 243 | 102 (42%) | +20.8% | 90 |
| CHEAP, a lower EPS | 92 | 50 (54%) | +49.3% | 49 |
| RICH, the highest EPS of the history | 171 | 82 (48%) | +27.7% | 62 |
| RICH, a lower EPS | 260 | 240 (92%) | -1.9% | 20 |

- **Both labels added information.** CHEAP was right on 45% of its dates against 34% for calling every date CHEAP, RICH on 75% against 66%. FAIR was right on 47% against 39%, on 47 dates.
- **Each label was a few long calls, not many decisions.** CHEAP stood on every built date from January 2008 to February 2014, RICH on 172 dates to June 2018 and on 149 from April 2020 to February 2023. CHEAP failed in 2008-2010 and 2013 and was right on all 104 dates of 2011 and 2012.
  RICH mostly held in 2014-2017 and 2021-2023 and mostly failed in 2018 and 2019. The year decided more than the label did.
- **RICH worked when earnings stood below their peak:** right on 240 of 260 dates, against 82 of 171 when the EPS in use was the highest of the history. Nearly all of the first group is 2015-2017 and 2021-2022, two episodes in which EPS on this basis stalled at a high multiple.
- **Which signals ranked the returns** (Spearman over all dates): the entry price (-0.49, the right sign in 15 of 16 years), the EPP gap (-0.45, 16 of 16), the P/E percentile (-0.42, 16 of 16) and Ratio B (-0.39, 15 of 16). The adjusted gap is weaker (+0.29, 12 of 16). The proxy composite has the
  wrong sign (-0.12, wrong in 9 years): good quarterly numbers did not come before good returns.
- **Below the EPP floor 130 of 282 dates beat SPY, above it 95 of 531.** Nearly all the wins below it are 2011 and 2012 (102 of 104); in 2009, 2023 and 2024 none of 87 beat SPY.
- **The tiers separate only the ends:** BUY beat SPY on 41% of its dates and AVOID on 15%, with ACCUMULATE (16%) and WATCHLIST (30%) out of order between them. WATCHLIST has the best median return (+27.7%), because it fell on 2018 and 2019.
- **Against the index the share lost most of the time:** 28% of all dates beat SPY over two years, and 28% cleared 15% a year.
- **Labels that hold in every robustness variant were right more often than the others** (67% against 51%).
- **The kind** is DURABLE throughout; no disruption theme ever applied.
- **Not scored yet:** the 48 dates from 2025-01-31 to 2025-12-23 have a one-year view (CHEAP +29.2%, RICH +23.7% at the median); the 51 of 2025-12-30 to 2026-12-18 have none. The last, 2026-12-18, is RICH, AVOID at CHF 410.80.
- **Hypotheses, to test elsewhere and never to fold into RHO's method:** (1) RICH is worth acting on when the EPS in use is below its peak, and worth little on record EPS; (2) the distance to the EPP floor ranks entries within a year better than the class does; (3) a
  ten-year median that rests on an older regime (the bearer share's premium of 1998-2003, the multiples of 2004-2007) makes CHEAP last for years without a payoff.
