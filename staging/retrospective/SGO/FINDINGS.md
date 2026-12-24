# SGO 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "SGO"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/SGO.json`, `retro/build_sgo.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/sgo/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in;
"call held" is `call_check_2y`). The benchmark is SPY in dollars, as for BMW, IBE and SNW, so the excess returns mix in the euro-dollar
rate. `SERIES.md` prints "$" before euro prices (the shared table's fixed sign). Weekly dates overlap heavily: 105 dates are far
fewer independent observations, here about one fall and one recovery.

**The rights of February 2009 are missing from the returns.** The outcome tool counts closes and dividends. A holder at the close of
2009-02-20 also received a warrant worth about €2.18 a share (theoretical, from €23.80 and the 2-for-7 terms at €14). That understates the
2-year returns of the 60 dates to 2009-02-20 by about 4 to 9 points. Counted as cash, 7 more CHEAP calls would hold (46 instead of 39 of 94).
The outcome files keep the shared method.

## What happened, in one paragraph

The share fell from €59.81 (2008-01-04) to €18.32 (2009-02-27) and ended 2009 at €38.07. The models said CHEAP on 94 of 105 dates.

| Class | Dates | Median 2-yr return | Range | Beat SPY | Call held |
|---|---|---|---|---|---|
| CHEAP | 94 | +9.7% | -35.2% to +145.8% | 33 | 39 |
| FAIR | 4 | -17.8% | -29.5% to -6.9% | 0 | 1 |
| RICH | 7 | -12.8% | -17.4% to -5.6% | 0 | 7 |

## Observations (hypotheses)

1. **CHEAP came far too early.** It held on 5 of the 41 dates from 2008-01-11 to 2008-10-17 (median -20.9%), on 34 of the 43 from 2008-10-23 to
   2009-08-14 (median +65.6%) and on none of the 10 later ones. A low multiple of the last full year's EPS says little while that EPS is
   still to fall: the P/E looked cheapest on earnings of €5.65 and €5.00, and by mid-2009 the half-year profit was down 81%.
2. **The objectives in words carried the warning that the numbers did not.** They went from "croissance modérée" (January 2008) to "proche de celui de
   2007" (July) to "légèrement en-dessous" (October), while the standing EPS did not move. Hypothesis: a cut in a worded objective deserves a
   flag of its own. Test it elsewhere; the frozen rule stays.
3. **The few RICH and FAIR dates of late 2009 were followed by losses** (-20.0% to -5.6% over two years), but so were most CHEAP dates mixed in
   among them (-19.1% to +11.6% from 2009-09-11). The classes alternate week by week there, so this is one episode, not evidence that the class separates.
4. **The legacy tier said BUY on 104 dates.** It carries no timing information in this range.
5. **Scenarios sat too high:** 86 dates landed nearest BEAR and 19 nearest BASE, none nearest BULL or XBULL.
6. **The largest call cuts both ways.** On EPS as reported, 45 CHEAP dates would have read RICH. Which basis works better cannot be told from one
   crisis, and choosing one by this result would be tuning.

## Tables

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2008-01-04 to 2008-01-04) | 1 | -29.5% | -29.5% to -29.5% | 0 | 0 | -50.5% | 1 |
| class CHEAP, legacy tier BUY (2008-01-11 to 2008-12-24) | 51 | -17.8% | -35.2% to +51.5% | 5 | 5 | -17.3% | 8 |
| FY07E €4.62 (2008-01-04 to 2008-01-18) | 3 | -27.6% | -29.5% to -25.1% | 0 | 0 | -48.3% | 1 |
| FY08E €5.65 (2008-01-25 to 2008-12-24) | 49 | -17.4% | -35.2% to +51.5% | 5 | 5 | -17.1% | 8 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | -27.6% | -29.5% to -25.1% | 0 | 0 | -48.3% | 1 |
| latest print Q4 2007 (2008-01-25 to 2008-04-25) | 14 | -24.7% | -32.4% to -17.8% | 0 | 0 | -39.0% | 0 |
| latest print Q1 2008 (2008-05-02 to 2008-07-18) | 12 | -20.2% | -35.2% to +2.0% | 0 | 3 | -27.4% | 3 |
| latest print Q2 2008 (2008-07-25 to 2008-10-17) | 13 | -14.7% | -26.6% to +39.4% | 2 | 1 | -12.3% | 2 |
| latest print Q3 2008 (2008-10-23 to 2008-12-24) | 10 | +29.7% | +16.2% to +51.5% | 3 | 1 | +14.2% | 3 |

3y (52 dates with one): 0 of 52 cleared, 9 beat SPY; range -27.2% to +39.7%

1y range -61.0 48.0 excess 2y -28.8 11.1

drawdown -70.8 -52.3

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-11-27) | 43 | +65.6% | -19.1% to +145.8% | 29 | 28 | +34.0% | 31 |
| class FAIR, legacy tier BUY (2009-09-18 to 2009-12-18) | 3 | -15.5% | -20.0% to -6.9% | 0 | 0 | +5.9% | 0 |
| class RICH, legacy tier BUY (2009-10-09 to 2009-12-31) | 7 | -12.8% | -17.4% to -5.6% | 0 | 0 | +2.3% | 7 |
| FY08E €5.65 (2009-01-02 to 2009-02-13) | 7 | +48.9% | +12.7% to +65.6% | 5 | 2 | +15.4% | 5 |
| FY09E €5 (2009-02-20 to 2009-12-31) | 46 | +61.8% | -20.0% to +145.8% | 24 | 26 | +33.3% | 33 |
| latest print Q3 2008 (2009-01-02 to 2009-02-13) | 7 | +48.9% | +12.7% to +65.6% | 5 | 2 | +15.4% | 5 |
| latest print Q4 2008 (2009-02-20 to 2009-04-24) | 10 | +101.2% | +71.7% to +145.8% | 10 | 10 | +68.2% | 10 |
| latest print Q1 2009 (2009-04-30 to 2009-07-17) | 12 | +80.8% | +63.3% to +111.0% | 12 | 12 | +47.1% | 12 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +7.6% | -11.7% to +61.8% | 2 | 4 | +23.0% | 6 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | -13.2% | -20.0% to +11.6% | 0 | 0 | +4.1% | 5 |

3y (53 dates with one): 6 of 53 cleared, 2 beat SPY; range -20.2% to +111.2%

1y range -9.0 97.0 excess 2y -35.0 60.8

drawdown -52.3 -28.2

# SGO 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md,
"SGO 2010-2013"). These are hypotheses to test on other tickers and periods; none may feed the fact sheet, the builder, the engine or any
rule of any ticker. Tables: `python3 retro/generators/sgo/findings_tables.py 2010,2011,2012,2013`; the benchmark and the overlap caveats are
those above. 209 weekly dates are about three independent episodes: the rise to April 2011, the fall to July 2012, the recovery.

## What happened, in one paragraph

The weekly closes rose from €38.90 to €46.76 (2011-04-21), fell to €24.55 (2012-07-27) and ended 2013 at €39.97. The models said RICH on 181 of 209 dates.

| Class | Dates | Median 2-yr return | Range | Cleared 15%/yr hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 23 | +47.9% | -5.9% to +71.3% | 16 | 10 | 16 |
| FAIR | 5 | +29.7% | +25.7% to +43.7% | 1 | 0 | 3 |
| RICH | 181 | +10.2% | -35.3% to +59.2% | 41 | 20 | 140 |

## Observations (hypotheses)

1. **RICH held on every one of the 75 dates to 2011-07-22** (median -13.8%), then on 65 of the next 106 (median +27.7%). The 41 failures run from
   2011-09-23 to 2013-07-19.
2. **CHEAP in 2012 was followed by gains:** 16 of 17 dates held (median +48.5%), against none of the six in January and February 2010. But the
   ten RICH dates mixed into the same months of 2012 returned +42.9%. The class changed week by week there; what those dates share is a low price.
3. **RICH at a low multiple was the weak spot.** On the 41 RICH dates at or below the 40th percentile of their own P/E range, 18 cleared the hurdle (median
   +29.3%). On the 112 at or above the 80th, 11 did (median -3.9%). There RICH comes from BASE's growth, a quarter's like-for-like fall
   plus 4 to 5 points a year of share growth inherited from one rights issue. Hypothesis: a one-off issue should not be read as a yearly rate.
   Test it on other issuers; the frozen rule stays, and without the share term only 8 classes move here.
4. **A trough EPS makes the multiple uninformative.** The 28.8x of February 2010 stood on €1.20, half of what 2010 then earned. The
   call held, but the share fell only after April 2011, for reasons the 2009 results did not contain.
5. **Against SPY the share lagged:** 30 of 209 dates beat it over two years, in euros against dollars.
6. **Scenarios:** 134 dates landed nearest BULL, 54 BASE, 16 XBULL and 5 BEAR. BULL's growth is only the ten-year EPS
   trend (-9.7% a year in February 2010, +0.6% in June 2012) or BASE's rate, so a low bar was met.

## Tables

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2010-01-08 to 2010-01-08) | 1 | -19.5% | -19.5% to -19.5% | 0 | 0 | -2.7% | 1 |
| class CHEAP, legacy tier BUY (2010-01-15 to 2010-02-19) | 6 | +14.5% | -5.9% to +20.4% | 0 | 0 | +8.9% | 0 |
| class RICH, legacy tier AVOID (2010-02-26 to 2010-12-30) | 45 | -9.2% | -18.9% to +10.7% | 0 | 0 | -3.6% | 45 |
| FY09E €5 (2010-01-08 to 2010-02-19) | 7 | +5.6% | -19.5% to +20.4% | 0 | 0 | +7.2% | 1 |
| FY10E €1.2 (2010-02-26 to 2010-12-30) | 45 | -9.2% | -18.9% to +10.7% | 0 | 0 | -3.6% | 45 |
| latest print Q3 2009 (2010-01-08 to 2010-02-19) | 7 | +5.6% | -19.5% to +20.4% | 0 | 0 | +7.2% | 1 |
| latest print Q4 2009 (2010-02-26 to 2010-04-16) | 8 | +3.5% | -12.5% to +10.7% | 0 | 0 | +1.5% | 8 |
| latest print Q1 2010 (2010-04-23 to 2010-07-23) | 14 | -3.2% | -18.9% to +6.5% | 0 | 0 | +2.8% | 14 |
| latest print Q2 2010 (2010-07-30 to 2010-10-15) | 12 | -4.4% | -17.6% to +5.5% | 0 | 0 | -3.8% | 12 |
| latest print Q3 2010 (2010-10-22 to 2010-12-30) | 11 | -13.0% | -17.5% to -10.4% | 0 | 0 | -18.5% | 11 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -16.9% to +33.0%

1y range -26.3 54.0 excess 2y -46.4 -10.3

drawdown -49.0 -42.7

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-12-30) | 52 | -16.0% | -35.3% to +52.2% | 9 | 0 | -27.2% | 43 |
| FY10E €1.2 (2011-01-07 to 2011-02-18) | 7 | -19.2% | -25.9% to -6.8% | 0 | 0 | -28.4% | 7 |
| FY11E €2.51 (2011-02-25 to 2011-12-30) | 45 | -11.2% | -35.3% to +52.2% | 9 | 0 | -25.6% | 36 |
| latest print Q3 2010 (2011-01-07 to 2011-02-18) | 7 | -19.2% | -25.9% to -6.8% | 0 | 0 | -28.4% | 7 |
| latest print Q4 2010 (2011-02-25 to 2011-04-21) | 9 | -26.0% | -35.3% to -16.0% | 0 | 0 | -32.3% | 9 |
| latest print Q1 2011 (2011-04-29 to 2011-07-22) | 13 | -21.9% | -29.5% to -15.5% | 0 | 0 | -34.0% | 13 |
| latest print Q2 2011 (2011-07-29 to 2011-10-21) | 13 | +21.1% | -11.2% to +45.7% | 2 | 0 | -3.4% | 11 |
| latest print Q3 2011 (2011-10-26 to 2011-12-30) | 10 | +42.1% | +26.9% to +52.2% | 7 | 0 | +14.0% | 3 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -3.6% to +47.0%

1y range -36.2 20.2 excess 2y -57.3 -4.5

drawdown -49.0 -35.4

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-01-06 to 2012-12-28) | 28 | +28.0% | +8.4% to +54.8% | 10 | 6 | +16.8% | 18 |
| class CHEAP, legacy tier AVOID (2012-04-13 to 2012-06-29) | 3 | +50.9% | +48.4% to +54.3% | 3 | 2 | +30.8% | 3 |
| class CHEAP, legacy tier WATCHLIST (2012-06-01 to 2012-10-12) | 14 | +48.5% | +26.1% to +71.3% | 13 | 8 | +46.5% | 13 |
| class FAIR, legacy tier WATCHLIST (2012-08-24 to 2012-11-16) | 5 | +29.7% | +25.7% to +43.7% | 1 | 0 | +44.7% | 3 |
| class RICH, legacy tier WATCHLIST (2012-10-05 to 2012-11-09) | 2 | +27.7% | +25.2% to +27.7% | 0 | 0 | +40.4% | 2 |
| FY11E €2.51 (2012-01-06 to 2012-02-10) | 6 | +28.0% | +11.1% to +42.0% | 2 | 0 | +1.1% | 4 |
| FY12E €3.24 (2012-02-17 to 2012-12-28) | 46 | +38.5% | +8.4% to +71.3% | 25 | 16 | +35.0% | 35 |
| latest print Q3 2011 (2012-01-06 to 2012-02-10) | 6 | +28.0% | +11.1% to +42.0% | 2 | 0 | +1.1% | 4 |
| latest print Q4 2011 (2012-02-17 to 2012-04-27) | 11 | +28.0% | +17.4% to +54.8% | 5 | 5 | +3.1% | 7 |
| latest print Q1 2012 (2012-05-04 to 2012-07-20) | 12 | +50.9% | +40.5% to +71.3% | 12 | 8 | +40.2% | 9 |
| latest print Q2 2012 (2012-07-27 to 2012-10-19) | 13 | +38.5% | +25.2% to +58.8% | 8 | 3 | +44.9% | 11 |
| latest print Q3 2012 (2012-10-26 to 2012-12-28) | 10 | +26.9% | +8.4% to +31.6% | 0 | 0 | +31.1% | 8 |

3y (52 dates with one): 14 of 52 cleared, 14 beat SPY; range +12.4% to +80.6%

1y range -13.4 49.9 excess 2y -38.0 19.5

drawdown -35.4 -18.1

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 53 | +25.9% | +2.0% to +59.2% | 22 | 14 | +16.1% | 31 |
| FY12E €3.24 (2013-01-04 to 2013-02-15) | 7 | +27.7% | +10.8% to +36.3% | 2 | 0 | +24.4% | 5 |
| FY13E €2.12 (2013-02-21 to 2013-12-31) | 46 | +25.9% | +2.0% to +59.2% | 20 | 14 | +11.4% | 26 |
| latest print Q3 2012 (2013-01-04 to 2013-02-15) | 7 | +27.7% | +10.8% to +36.3% | 2 | 0 | +24.4% | 5 |
| latest print Q4 2012 (2013-02-21 to 2013-04-19) | 9 | +44.7% | +32.9% to +59.2% | 9 | 5 | +28.1% | 0 |
| latest print Q1 2013 (2013-04-26 to 2013-07-19) | 13 | +35.5% | +30.0% to +41.9% | 11 | 9 | +18.7% | 2 |
| latest print Q2 2013 (2013-07-25 to 2013-10-18) | 13 | +14.1% | +3.9% to +25.9% | 0 | 0 | +5.4% | 13 |
| latest print Q3 2013 (2013-10-25 to 2013-12-31) | 11 | +3.8% | +2.0% to +10.7% | 0 | 0 | +1.8% | 11 |

3y (53 dates with one): 0 of 53 cleared, 5 beat SPY; range +5.3% to +51.0%

1y range -14.3 72.3 excess 2y -34.4 21.4

drawdown -32.3 -32.3

# SGO 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md,
"SGO 2014-2017"). These are hypotheses to test on other tickers and periods; none may feed the fact sheet, the builder, the engine or any
rule of any ticker. Tables: `python3 retro/generators/sgo/findings_tables.py 2014,2015,2016,2017`; the benchmark (SPY in dollars) and the overlap caveats are
those above. In the tables, "FY14E €1.85" is the year's standing EPS. 209 weekly dates are about three independent episodes: the fall to October 2014 and the
rebound to April 2015, the sideways market to mid-2016, and the rise to May 2017 with the fall that followed in 2018.

## What happened, in one paragraph

The share went from €39.13 (2014-01-03) to €31.65 (2014-10-10), €52.28 (2017-05-05, the highest weekly close) and €45.98 (2017-12-29). The models said RICH and AVOID on all 209 dates.

| Class | Dates | Median 2-yr return | Range | Beat SPY | Call held |
|---|---|---|---|---|---|
| RICH | 209 | +5.9% | -31.0% to +42.3% | 38 | 164 |

## Observations (hypotheses)

1. **The class was right on average and never moved.** 164 of 209 calls held, 95 dates lost money over two years and only 15 cleared the 15% a year hurdle. But a
   label that is the same on every date cannot be tested for timing: any stock that lags its hurdle would score as well. This range gives no evidence that the model separates good dates from bad ones.
2. **It missed the two buying windows.** The 45 calls that failed lie between 2014-10-03 and 2016-02-26 (median +27.5% over two years), 20 of them in one row from 2014-10-03 to
   2015-02-13 and 7 around the low of early 2016. Both followed sharp falls in the price while the class stood still.
3. **The best numbers came just before the worst returns.** 2017 had the strongest like-for-like growth (+7.6% in Q1, +5.6% in Q3), and every one of its 52 dates lost 13% to 31% over
   two years. Growth in the latest quarter helps BASE and the growth factor, so the gap to the market narrowed exactly there (-0.19 at the end of 2017).
4. **RICH rests on one crisis.** With 2008's €5.00 and 2009's €1.20 in the ten-year history, EPS never grew over the span (BULL is held to BASE) and BEAR repeats a fall of 76% two years
   running. No single change in the table of README moved the class except EPS as reported (3 dates). Hypothesis: where the history holds a rights issue and a crisis year, the class
   says more about the history than about the date. Test it on other tickers with a 2009 seam; the frozen rule stays.
5. **Scenarios:** 142 dates landed nearest BULL and 67 nearest BASE, none nearest BEAR or XBULL. BULL and BASE share one EPS here, so that split is only about the multiple.
6. **The three FAIR dates that reported EPS would have given** (2016-06-24 to 07-08) returned +17% to +19% over two years, below the hurdle. Three neighbouring weeks prove nothing either way.
7. **ECOMMERCE and Sika** changed no class, so the outcomes say nothing about either reading.

## Tables

### 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-12-24) | 52 | +0.1% | -16.8% to +36.5% | 1 | 13 | +1.2% | 39 |
| FY13E €2.12 (2014-01-03 to 2014-02-14) | 7 | -7.4% | -16.2% to +5.9% | 0 | 0 | -0.0% | 7 |
| FY14E €1.85 (2014-02-20 to 2014-12-24) | 45 | +3.9% | -16.8% to +36.5% | 1 | 13 | +1.2% | 32 |
| latest print Q3 2013 (2014-01-03 to 2014-02-14) | 7 | -7.4% | -16.2% to +5.9% | 0 | 0 | -0.0% | 7 |
| latest print Q4 2013 (2014-02-20 to 2014-04-25) | 10 | -8.7% | -16.0% to -4.0% | 0 | 0 | -8.1% | 10 |
| latest print Q1 2014 (2014-04-30 to 2014-07-25) | 13 | -6.3% | -16.8% to +3.9% | 0 | 0 | -6.3% | 13 |
| latest print Q2 2014 (2014-07-31 to 2014-10-17) | 12 | +10.7% | +5.9% to +27.6% | 0 | 3 | +5.8% | 9 |
| latest print Q3 2014 (2014-10-24 to 2014-12-24) | 10 | +24.6% | +13.8% to +36.5% | 1 | 10 | +10.5% | 0 |

3y (52 dates with one): 6 of 52 cleared, 23 beat SPY; range +8.8% to +66.4%

1y range -17.0 27.2 excess 2y -28.6 19.6

drawdown -32.3 -27.9

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-30) | 53 | +23.0% | +14.7% to +42.3% | 7 | 25 | +5.1% | 28 |
| FY14E €1.85 (2015-01-02 to 2015-02-20) | 8 | +25.8% | +14.8% to +40.9% | 2 | 7 | +3.1% | 1 |
| FY15E €1.96 (2015-02-26 to 2015-12-30) | 45 | +22.8% | +14.7% to +42.3% | 5 | 18 | +5.5% | 27 |
| latest print Q3 2014 (2015-01-02 to 2015-02-20) | 8 | +25.8% | +14.8% to +40.9% | 2 | 7 | +3.1% | 1 |
| latest print Q4 2014 (2015-02-26 to 2015-04-24) | 9 | +17.8% | +14.7% to +24.6% | 0 | 3 | -0.8% | 6 |
| latest print Q1 2015 (2015-04-29 to 2015-07-24) | 13 | +22.3% | +15.8% to +29.3% | 0 | 9 | +2.8% | 4 |
| latest print Q2 2015 (2015-07-30 to 2015-10-23) | 13 | +23.4% | +16.2% to +36.9% | 4 | 4 | +12.6% | 9 |
| latest print Q3 2015 (2015-10-29 to 2015-12-30) | 10 | +27.3% | +20.6% to +42.3% | 1 | 2 | +19.7% | 8 |

3y (53 dates with one): 2 of 53 cleared, 3 beat SPY; range -19.3% to +52.7%

1y range -15.5 16.0 excess 2y -13.5 24.0

drawdown -27.9 -20.8

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +14.2% | -28.7% to +42.2% | 7 | 0 | +19.4% | 45 |
| FY15E €1.96 (2016-01-08 to 2016-02-19) | 7 | +35.3% | +28.7% to +42.2% | 6 | 0 | +35.0% | 1 |
| FY16E €2.08 (2016-02-26 to 2016-12-30) | 45 | +6.3% | -28.7% to +37.0% | 1 | 0 | +17.1% | 44 |
| latest print Q3 2015 (2016-01-08 to 2016-02-19) | 7 | +35.3% | +28.7% to +42.2% | 6 | 0 | +35.0% | 1 |
| latest print Q4 2015 (2016-02-26 to 2016-04-22) | 9 | +22.8% | +14.2% to +37.0% | 1 | 0 | +26.2% | 8 |
| latest print Q1 2016 (2016-04-28 to 2016-07-22) | 13 | +16.8% | +8.8% to +24.1% | 0 | 0 | +23.5% | 13 |
| latest print Q2 2016 (2016-07-29 to 2016-10-21) | 13 | -0.3% | -11.0% to +6.3% | 0 | 0 | +13.9% | 13 |
| latest print Q3 2016 (2016-10-28 to 2016-12-30) | 10 | -16.0% | -28.7% to -8.8% | 0 | 0 | +0.1% | 10 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -9.5% to +11.1%

1y range 6.7 42.2 excess 2y -48.8 -8.0

drawdown -46.1 -19.0

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | -23.6% | -31.0% to -13.4% | 0 | 0 | -28.9% | 52 |
| FY16E €2.08 (2017-01-06 to 2017-02-17) | 7 | -28.8% | -31.0% to -22.5% | 0 | 0 | -18.1% | 7 |
| FY17E €2.52 (2017-02-24 to 2017-12-29) | 45 | -23.0% | -30.0% to -13.4% | 0 | 0 | -29.7% | 45 |
| latest print Q3 2016 (2017-01-06 to 2017-02-17) | 7 | -28.8% | -31.0% to -22.5% | 0 | 0 | -18.1% | 7 |
| latest print Q4 2016 (2017-02-24 to 2017-04-21) | 9 | -23.7% | -27.8% to -14.6% | 0 | 0 | -23.0% | 9 |
| latest print Q1 2017 (2017-04-27 to 2017-07-21) | 13 | -25.4% | -30.0% to -21.1% | 0 | 0 | -30.1% | 13 |
| latest print Q2 2017 (2017-07-28 to 2017-10-20) | 13 | -23.6% | -25.6% to -17.3% | 0 | 0 | -31.0% | 13 |
| latest print Q3 2017 (2017-10-27 to 2017-12-29) | 10 | -15.9% | -22.0% to -13.4% | 0 | 0 | -29.6% | 10 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -49.5% to -8.8%

1y range -35.6 9.3 excess 2y -52.9 -35.9

drawdown -46.1 -42.0

landing {'BULL': 142, 'BASE': 67}

# SGO 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md,
"SGO 2018-2021"). These are hypotheses to test on other tickers and periods; none may feed the fact sheet, the builder, the engine or any
rule of any ticker. Tables: `python3 retro/generators/sgo/findings_tables.py 2018,2019,2020,2021`; the benchmark (SPY in dollars) and the overlap caveats are
those above. In the tables, "FY20E €3.52" is the year's standing EPS. 209 weekly dates are about three independent episodes: the fall of 2018, the
pandemic low with its recovery, and the peak of 2021.

## What happened, in one paragraph

The share went from €47.76 (2018-01-05) to €28.60 (2018-12-21), €18.72 (2020-03-20, the lowest weekly close), €64.60 (2021-08-13, the highest) and €61.87 (2021-12-31).

| Class | Dates | Median 2-yr return | Range | Cleared the hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 117 | +59.5% | -11.5% to +215.6% | 86 | 89 | 99 |
| FAIR | 12 | -3.1% | -8.5% to +19.8% | 0 | 1 | 3 |
| RICH | 80 | +2.6% | -52.2% to +54.9% | 8 | 34 | 44 |

## Observations (hypotheses)

1. **The class separated good dates from bad ones, for the first time in this series.** RICH in 2018 held on all 28 dates (median -22.1%); the unbroken CHEAP run from 2018-10-05 to
   2020-07-24 held on 86 of 95 (median +65.3%). But that is one turn down and one turn up, and the change of class followed the price, so it is two episodes, not 123 tests.
2. **CHEAP was early again, by about two months.** The 11 CHEAP dates to 2018-11-30 returned -0.7% to +30.0% over two years and none held; every one from 2018-12-07 to 2020-07-24 did. The run also
   sat through a fall of up to 54% from its starting prices. In 2008 the same reading was early by ten months and more.
3. **One quarter read as a yearly rate made the worst calls.** On 2020-07-31 the class went from CHEAP to RICH because Q2's like-for-like sales fell 19.2%. Those 13 dates returned +10.3% to
   +54.9% (3 held). A year later +42.2% against the lockdown quarter gave CHEAP and FAIR near the peak: 13 dates, median 0.0%, none cleared the hurdle. The README's table had 2021's 13 classes moving to RICH on
   growth against 2019. Hypothesis: after a break of this size BASE needs a two-year basis. Test it on other tickers with a 2020 seam; the frozen rule stays.
4. **The standing EPS lagged the turn.** From 2021-01-08 to 02-19 the class was RICH on 2019's €3.52 while the company had just said that second-half profit would pass €2.0B. All 7 dates
   returned +27% to +39% and none held. The floor in that release filled no field. Reading it as +6.0% in BASE would have moved only 2 of the 7.
5. **RICH in late 2021 was right about the hurdle and wrong about the market.** The 10 dates from 2021-10-29 returned -7.5% to +19.9%; none cleared 15% a year, 8 beat SPY.
6. **The largest call.** On EPS as reported, 71 dates would have moved to RICH, 53 of them in the run that went on to do best. That is what leaving €2.0B of write-downs out of 2018 is worth here. It says nothing about
   companies whose write-downs come back every year, and choosing the basis by this result would be tuning.
7. **2009 leaving the history** (February 2019 and 2020) ended the -76% BEAR price that had held the class at RICH through 2014-2017. By then the price had already made the class CHEAP, so the two effects cannot be told apart.
8. **Scenarios:** 180 dates landed nearest BASE, 21 nearest BULL, 8 nearest BEAR (March to May 2018, read at the pandemic low), none nearest XBULL.
9. **ECOMMERCE, EV, CRYPTO and Sika** changed no class, so the outcomes say nothing about those readings.

## Tables

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-07-20) | 28 | -22.1% | -52.2% to -8.1% | 0 | 0 | -23.4% | 28 |
| class FAIR, legacy tier AVOID (2018-07-13 to 2018-07-13) | 1 | -8.0% | -8.0% to -8.0% | 0 | 0 | -12.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2018-07-27 to 2018-09-28) | 8 | -4.0% | -8.5% to +3.4% | 0 | 0 | -12.7% | 0 |
| class CHEAP, legacy tier WATCHLIST (2018-08-17 to 2018-11-30) | 9 | +10.7% | -0.7% to +30.0% | 0 | 0 | -0.7% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2018-10-12 to 2018-12-28) | 6 | +36.2% | +9.4% to +36.8% | 4 | 0 | +10.1% | 4 |
| FY17E €2.52 (2018-01-05 to 2018-02-16) | 7 | -19.2% | -21.3% to -11.1% | 0 | 0 | -28.0% | 7 |
| FY18E €2.95 (2018-02-23 to 2018-12-28) | 45 | -8.0% | -52.2% to +36.8% | 4 | 0 | -13.7% | 25 |
| latest print Q3 2017 (2018-01-05 to 2018-02-16) | 7 | -19.2% | -21.3% to -11.1% | 0 | 0 | -28.0% | 7 |
| latest print Q4 2017 (2018-02-23 to 2018-04-20) | 9 | -37.9% | -52.2% to -15.3% | 0 | 0 | -22.4% | 9 |
| latest print Q1 2018 (2018-04-27 to 2018-07-20) | 13 | -22.1% | -42.0% to -8.0% | 0 | 0 | -23.4% | 12 |
| latest print Q2 2018 (2018-07-27 to 2018-10-19) | 13 | -0.7% | -8.5% to +15.2% | 0 | 0 | -11.6% | 0 |
| latest print Q3 2018 (2018-10-26 to 2018-12-28) | 10 | +30.0% | +10.3% to +36.8% | 4 | 0 | +3.0% | 4 |

3y (52 dates with one): 27 of 52 cleared, 23 beat SPY; range -14.4% to +122.8%

1y range -37.2 34.5 excess 2y -52.7 -5.3

drawdown -60.7 -39.3

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2019-01-04 to 2019-12-13) | 5 | +47.0% | +35.2% to +57.4% | 5 | 3 | +11.1% | 5 |
| class CHEAP, legacy tier WATCHLIST (2019-01-25 to 2019-02-15) | 3 | +40.1% | +35.1% to +43.7% | 3 | 0 | +6.7% | 3 |
| class CHEAP, legacy tier BUY (2019-02-22 to 2019-12-27) | 44 | +66.3% | +37.0% to +105.9% | 44 | 43 | +28.6% | 44 |
| FY18E €2.95 (2019-01-04 to 2019-02-15) | 7 | +42.4% | +35.1% to +53.2% | 7 | 2 | +9.9% | 7 |
| FY19E €3.16 (2019-02-22 to 2019-12-27) | 45 | +66.3% | +37.0% to +105.9% | 45 | 44 | +28.6% | 45 |
| latest print Q3 2018 (2019-01-04 to 2019-02-15) | 7 | +42.4% | +35.1% to +53.2% | 7 | 2 | +9.9% | 7 |
| latest print Q4 2018 (2019-02-22 to 2019-04-18) | 9 | +48.2% | +37.0% to +60.7% | 9 | 8 | +4.2% | 9 |
| latest print Q1 2019 (2019-04-26 to 2019-07-19) | 13 | +69.4% | +49.6% to +79.1% | 13 | 13 | +23.1% | 13 |
| latest print Q2 2019 (2019-07-26 to 2019-10-18) | 13 | +75.7% | +64.8% to +105.9% | 13 | 13 | +38.3% | 13 |
| latest print Q3 2019 (2019-10-25 to 2019-12-27) | 10 | +65.3% | +57.4% to +70.8% | 10 | 10 | +41.9% | 10 |

3y (52 dates with one): 24 of 52 cleared, 25 beat SPY; range +12.4% to +136.9%

1y range -35.6 28.3 excess 2y -15.4 47.3

drawdown -53.7 -51.6

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2020-01-03 to 2020-10-30) | 31 | +81.3% | +31.8% to +215.6% | 30 | 31 | +84.6% | 31 |
| class RICH, legacy tier BUY (2020-07-31 to 2020-10-23) | 9 | +28.3% | +15.2% to +54.9% | 4 | 7 | +61.5% | 2 |
| class RICH, legacy tier ACCUMULATE (2020-09-18 to 2020-10-16) | 4 | +13.7% | +10.3% to +19.3% | 0 | 2 | +46.8% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2020-11-06 to 2020-12-31) | 8 | +27.1% | +19.6% to +31.4% | 0 | 8 | +30.5% | 8 |
| class FAIR, legacy tier ACCUMULATE (2020-11-27 to 2020-11-27) | 1 | +19.8% | +19.8% to +19.8% | 0 | 1 | +24.7% | 1 |
| FY19E €3.16 (2020-01-03 to 2020-02-21) | 8 | +73.6% | +68.4% to +89.6% | 8 | 8 | +60.0% | 8 |
| FY20E €3.52 (2020-02-28 to 2020-12-31) | 45 | +38.9% | +10.3% to +215.6% | 26 | 41 | +70.9% | 35 |
| latest print Q3 2019 (2020-01-03 to 2020-02-21) | 8 | +73.6% | +68.4% to +89.6% | 8 | 8 | +60.0% | 8 |
| latest print Q4 2019 (2020-02-28 to 2020-04-17) | 8 | +139.9% | +63.6% to +215.6% | 8 | 8 | +149.5% | 8 |
| latest print Q1 2020 (2020-04-24 to 2020-07-24) | 14 | +86.1% | +33.2% to +147.5% | 14 | 14 | +95.7% | 14 |
| latest print Q2 2020 (2020-07-31 to 2020-10-23) | 13 | +25.1% | +10.3% to +54.9% | 4 | 9 | +53.3% | 3 |
| latest print Q3 2020 (2020-10-30 to 2020-12-31) | 10 | +27.1% | +19.6% to +31.8% | 0 | 10 | +30.5% | 10 |

3y (53 dates with one): 51 of 53 cleared, 53 beat SPY; range +40.8% to +190.7%

1y range 3.2 159.5 excess 2y -0.8 116.4

drawdown -50.7 -27.1

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2021-01-08 to 2021-02-19) | 6 | +31.3% | +27.3% to +37.6% | 2 | 6 | +12.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2021-01-29 to 2021-01-29) | 1 | +39.1% | +39.1% to +39.1% | 1 | 1 | +17.0% | 0 |
| class RICH, legacy tier AVOID (2021-02-26 to 2021-12-31) | 32 | +5.2% | -7.5% to +32.6% | 1 | 18 | -11.0% | 13 |
| class CHEAP, legacy tier WATCHLIST (2021-07-30 to 2021-10-15) | 7 | -0.3% | -7.7% to +8.0% | 0 | 3 | -17.0% | 3 |
| class FAIR, legacy tier WATCHLIST (2021-08-06 to 2021-08-13) | 2 | +1.6% | +0.0% to +1.6% | 0 | 0 | -22.9% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2021-09-17 to 2021-10-22) | 4 | +1.4% | -11.5% to +7.1% | 0 | 1 | -12.5% | 1 |
| FY20E €3.52 (2021-01-08 to 2021-02-19) | 7 | +31.3% | +27.3% to +39.1% | 3 | 7 | +12.8% | 0 |
| FY21E €2.76 (2021-02-26 to 2021-12-31) | 45 | +2.6% | -11.5% to +32.6% | 1 | 22 | -12.8% | 19 |
| latest print Q3 2020 (2021-01-08 to 2021-02-19) | 7 | +31.3% | +27.3% to +39.1% | 3 | 7 | +12.8% | 0 |
| latest print Q4 2020 (2021-02-26 to 2021-04-23) | 9 | +9.3% | +0.3% to +32.6% | 1 | 7 | -6.3% | 1 |
| latest print Q1 2021 (2021-04-30 to 2021-07-23) | 13 | +2.9% | -2.3% to +7.8% | 0 | 3 | -15.3% | 10 |
| latest print Q2 2021 (2021-07-30 to 2021-10-22) | 13 | +0.0% | -11.5% to +8.0% | 0 | 4 | -16.7% | 6 |
| latest print Q3 2021 (2021-10-29 to 2021-12-31) | 10 | +9.5% | -7.5% to +19.9% | 0 | 8 | -9.0% | 2 |

3y (52 dates with one): 20 of 52 cleared, 50 beat SPY; range +21.3% to +75.6%

1y range -36.1 56.9 excess 2y -7.3 28.2

drawdown -46.8 -46.8

# SGO 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 259 models were built, validated, firewalled, committed and pushed (retro/README.md,
"SGO 2022-2026"). These are hypotheses to test on other tickers and periods; none may feed the fact sheet, the builder, the engine or any
rule of any ticker. Tables: `python3 retro/generators/sgo/findings_tables.py 2022,2023,2024,2025,2026`; the benchmark (SPY in dollars) and the overlap caveats are
those above. In the tables, "FY23E €6.47" is the year's standing EPS. **Only the 155 dates to 2024-12-20 have a two-year outcome**; the 104 later ones have none yet. The 155 are about two
independent episodes: one long rise, and the flat stretch at its end.

## What happened, in one paragraph

The share went from €65.00 (2022-01-07) to €37.05 (2022-09-30) (the lowest weekly close), €105.90 (2025-03-07) (the highest) and €71.12 (2026-12-18).

| Class | Dates | Median 2-yr return | Range | Cleared the hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 110 | +73.1% | +2.1% to +132.4% | 102 | 89 | 105 |
| FAIR | 9 | +11.7% | -13.3% to +21.8% | 0 | 0 | 0 |
| RICH | 36 | +1.5% | -16.2% to +18.0% | 0 | 3 | 33 |

## Observations (hypotheses)

1. **The class separated good dates from bad ones, as in 2018-2021.** CHEAP held on 105 of 110 dates and RICH on 33 of 36. It is one unbroken CHEAP run and one turn, so two episodes, not 146 tests. Over all of 2008-2024 the separation is much weaker:
   CHEAP cleared the hurdle on 238 of 344 dates, RICH on 64 of 513.
2. **CHEAP on a record year was right here, against the usual worry.** From 2022-02-25 the P/E fell to about half because the EPS nearly doubled. Reading 2021 as a peak would have been the natural objection; the EPS rose again in 2022 and stayed near €6.4 to €7.0. In February 2009
   the same picture (a low P/E on a record year) came before a fall in EPS of three quarters. The rule cannot tell the two apart, and one good case does not show that it should be trusted.
3. **CHEAP was early by about seven months.** The share fell a further 36% to its low of September 2022, and only 6 of the 9 dates on the 2021 results cleared the hurdle.
4. **Beating the hurdle is not beating the market.** Of the 10 CHEAP dates on the Q3 2023 print all cleared 15% a year and 2 beat SPY. None of the 51 dates of 2024 beat it.
5. **RICH from April 2024 did its work slowly.** RICH dates of 2024 still returned up to +33.3% over one year; over two years they came out at -16.2% to +16.5%. The one-year outcomes of December 2024 to December 2025, all there is so far, have a median
   of -18.3% on RICH dates (32) and -11.1% on FAIR ones (20).
6. **RICH in January and February 2022** (on 2020's €2.76) returned +1.3% to +18.0%: none cleared the hurdle, 3 of 7 beat SPY, 4 held.
7. **The new definition of recurring profit** moves classes only from 2025-04-25, where no two-year outcome exists yet. The same holds for most of the dates that the margin floors would move to RICH. The outcomes so far say nothing about these two calls.
8. **Scenarios:** 148 dates landed nearest BASE, 7 nearest BULL, none nearest BEAR or XBULL. XBULL's +53.1% a year (2020 to 2022) was never approached.
9. **The 2023 margin range, GENAI, GLP1, EV, CRYPTO and ECOMMERCE** changed no class, so the outcomes say nothing about those readings.

## Tables

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-02-18) | 7 | +14.6% | +1.3% to +18.0% | 0 | 3 | -8.7% | 4 |
| class CHEAP, legacy tier BUY (2022-02-25 to 2022-12-30) | 45 | +90.6% | +25.9% to +132.4% | 42 | 45 | +52.3% | 45 |
| FY21E €2.76 (2022-01-07 to 2022-02-18) | 7 | +14.6% | +1.3% to +18.0% | 0 | 3 | -8.7% | 4 |
| FY22E €5.37 (2022-02-25 to 2022-12-30) | 45 | +90.6% | +25.9% to +132.4% | 42 | 45 | +52.3% | 45 |
| latest print Q3 2021 (2022-01-07 to 2022-02-18) | 7 | +14.6% | +1.3% to +18.0% | 0 | 3 | -8.7% | 4 |
| latest print Q4 2021 (2022-02-25 to 2022-04-22) | 9 | +35.2% | +25.9% to +51.7% | 6 | 9 | +8.5% | 9 |
| latest print Q1 2022 (2022-04-29 to 2022-07-22) | 13 | +64.1% | +39.1% to +98.5% | 13 | 13 | +20.8% | 13 |
| latest print Q2 2022 (2022-07-28 to 2022-10-21) | 13 | +104.1% | +68.7% to +132.4% | 13 | 13 | +65.7% | 13 |
| latest print Q3 2022 (2022-10-28 to 2022-12-30) | 10 | +105.6% | +94.0% to +113.2% | 10 | 10 | +66.8% | 10 |

3y (52 dates with one): 49 of 52 cleared, 52 beat SPY; range +35.6% to +168.4%

1y range -17.3 58.9 excess 2y -9.8 73.9

drawdown -46.8 -19.1

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-29) | 52 | +74.3% | +35.5% to +110.5% | 52 | 44 | +57.4% | 52 |
| FY22E €5.37 (2023-01-06 to 2023-02-17) | 7 | +72.6% | +63.9% to +86.5% | 7 | 7 | +46.5% | 7 |
| FY23E €6.47 (2023-02-24 to 2023-12-29) | 45 | +75.1% | +35.5% to +110.5% | 45 | 37 | +58.9% | 45 |
| latest print Q3 2022 (2023-01-06 to 2023-02-17) | 7 | +72.6% | +63.9% to +86.5% | 7 | 7 | +46.5% | 7 |
| latest print Q4 2022 (2023-02-24 to 2023-04-21) | 9 | +76.8% | +71.7% to +110.5% | 9 | 9 | +60.6% | 9 |
| latest print Q1 2023 (2023-04-28 to 2023-07-21) | 13 | +89.0% | +80.2% to +96.6% | 13 | 13 | +57.5% | 13 |
| latest print Q2 2023 (2023-07-27 to 2023-10-20) | 13 | +72.2% | +57.1% to +90.4% | 13 | 13 | +60.1% | 13 |
| latest print Q3 2023 (2023-10-27 to 2023-12-29) | 10 | +47.8% | +35.5% to +83.6% | 10 | 2 | +59.4% | 10 |

3y (50 dates with one): 21 of 52 cleared, 2 beat SPY; range +19.7% to +79.8%

1y range 20.8 74.6 excess 2y -12.2 62.0

drawdown -27.7 -19.1

### 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-04-19) | 13 | +34.0% | +2.1% to +43.3% | 8 | 0 | +34.2% | 8 |
| class FAIR, legacy tier BUY (2024-03-28 to 2024-08-09) | 8 | +13.2% | +2.0% to +21.8% | 0 | 0 | +19.1% | 0 |
| class RICH, legacy tier BUY (2024-04-26 to 2024-09-06) | 2 | +8.8% | +7.0% to +8.8% | 0 | 0 | +18.5% | 2 |
| class RICH, legacy tier ACCUMULATE (2024-05-03 to 2024-10-25) | 19 | +1.7% | -15.8% to +16.5% | 0 | 0 | +7.1% | 19 |
| class RICH, legacy tier WATCHLIST (2024-10-18 to 2024-12-20) | 8 | -11.1% | -16.2% to -8.5% | 0 | 0 | -10.2% | 8 |
| class FAIR, legacy tier ACCUMULATE (2024-10-30 to 2024-10-30) | 1 | -13.3% | -13.3% to -13.3% | 0 | 0 | -6.3% | 0 |
| FY23E €6.47 (2024-01-05 to 2024-02-23) | 8 | +36.5% | +32.2% to +43.3% | 8 | 0 | +43.5% | 8 |
| FY24E €6.4 (2024-03-01 to 2024-12-20) | 43 | +2.1% | -16.2% to +32.0% | 0 | 0 | +8.1% | 29 |
| latest print Q3 2023 (2024-01-05 to 2024-02-23) | 8 | +36.5% | +32.2% to +43.3% | 8 | 0 | +43.5% | 8 |
| latest print Q4 2023 (2024-03-01 to 2024-04-19) | 8 | +11.7% | +2.0% to +32.0% | 0 | 0 | +27.7% | 0 |
| latest print Q1 2024 (2024-04-26 to 2024-07-19) | 13 | +3.8% | -3.3% to +17.2% | 0 | 0 | +9.6% | 10 |
| latest print Q2 2024 (2024-07-26 to 2024-10-25) | 14 | -1.2% | -16.2% to +21.8% | 0 | 0 | +3.8% | 12 |
| latest print Q3 2024 (2024-10-30 to 2024-12-20) | 8 | -11.1% | -13.5% to -8.5% | 0 | 0 | -10.2% | 7 |

3y: none yet

1y range -6.5 57.5 excess 2y -52.7 -4.0

drawdown -38.8 -27.7

2025 and 2026: no date has a two-year outcome yet (nor has 2024-12-27).

# SGO across 2008-2026 (HINDSIGHT)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py SGO` from the archived models and outcomes; nothing was rebuilt. Labels and
hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 887 scored dates overlap heavily:
they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 344 | 259 (75%) | 43% | +54.2% | +12.4 | 64% |
| FAIR | 30 | 7 (23%) | 40% | +1.8% | -24.4 | 3% |
| RICH | 513 | 388 (76%) | 56% | +5.0% | -19.5 | 19% |
| All | 887 | 654 (74%) |  | +17.6% | -8.6 | 36% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 26.00-59.81 | 51/1/0 | -18.6% | -12.2 | 5 | 9 of 52 |
| 2009 | 18.32-38.53 | 43/3/7 | +49.6% | +1.6 | 29 | 38 of 53 |
| 2010 | 28.75-39.33 | 6/0/46 | -5.3% | -31.9 | 0 | 46 of 52 |
| 2011 | 27.28-46.76 | 0/0/52 | -16.2% | -38.6 | 9 | 43 of 52 |
| 2012 | 24.55-37.12 | 17/5/30 | +36.7% | -9.6 | 27 | 39 of 52 |
| 2013 | 27.42-40.00 | 0/0/53 | +25.9% | -5.7 | 22 | 31 of 53 |
| 2014 | 31.65-46.00 | 0/0/52 | -0.5% | -13.1 | 1 | 39 of 52 |
| 2015 | 33.44-43.56 | 0/0/53 | +23.0% | -0.1 | 7 | 28 of 53 |
| 2016 | 33.01-44.26 | 0/0/52 | +13.8% | -22.2 | 7 | 45 of 52 |
| 2017 | 44.37-52.28 | 0/0/52 | -23.6% | -46.7 | 0 | 52 of 52 |
| 2018 | 28.60-48.10 | 15/9/28 | -9.8% | -28.6 | 4 | 32 of 52 |
| 2019 | 28.89-38.07 | 52/0/0 | +65.2% | +15.5 | 52 | 52 of 52 |
| 2020 | 18.72-40.30 | 39/1/13 | +46.9% | +23.4 | 34 | 43 of 53 |
| 2021 | 41.08-64.60 | 11/2/39 | +4.8% | +0.4 | 4 | 19 of 52 |
| 2022 | 37.05-66.33 | 45/0/7 | +74.2% | +37.5 | 42 | 49 of 52 |
| 2023 | 49.05-66.66 | 52/0/0 | +74.1% | +21.6 | 52 | 52 of 52 |
| 2024 | 61.81-90.68 | 13/9/29 | +3.8% | -31.8 | 8 | 37 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 315 | +59.4% | +14.3 | 64% |
| tier ACCUMULATE | 50 | +10.3% | -14.3 | 32% |
| tier WATCHLIST | 64 | +25.7% | -9.1 | 27% |
| tier AVOID | 458 | +5.2% | -18.5 | 18% |
| price below the EPP floor | 325 | +44.7% | +7.9 | 60% |
| price above the EPP floor | 562 | +5.5% | -17.4 | 22% |
| CHEAP on the highest EPS of the history | 194 | +54.4% | +15.5 | 65% |
| CHEAP on a lower EPS | 150 | +53.8% | +5.7 | 63% |
| label holds in every robustness variant | 676 | +18.4% | -5.7 | 40% |
| label changes in some variant | 211 | +12.5% | -14.6 | 22% |

- **CHEAP and RICH both beat their base rates by a wide margin.** CHEAP was right on 75% of its dates against 43% for calling every date CHEAP, RICH
  on 76% against 56%. FAIR (23% against 40%) is 30 dates and did worse.
- **The two weak years are 2008 and 2021.** In 2008 the calls held on 9 of 52 dates because CHEAP came before the fall; in 2021 on 19 of 52, when RICH
  missed a share that kept pace with SPY.
- **The P/E percentile and the EPP gap ranked the returns best (Spearman -0.51 each), then Ratio B (-0.43), the adjusted gap (+0.41) and the entry
  price (-0.38).** The proxy composite (-0.15) has the wrong sign and is wrong inside nine of seventeen years. Read the year counts with care: the end
  prices of one year's dates overlap, so a lower entry price raises the return by arithmetic. The figure across all dates is the harder test.
- **The tiers rank at the ends:** BUY beat SPY on 64% of its dates (median +59.4%), AVOID on 18% (median +5.2%).
- **Below the EPP floor 196 of 325 dates beat SPY, above it 121 of 562.** The floor failed in 2008 (5 of 49) and 2018 (none of 13) and worked from
  2019 to 2023 (148 of 158).
- **Record earnings did not spoil CHEAP:** it was right on 77% of dates when the EPS in use was the highest of the history and on 73% when it was
  lower. Labels that hold in every robustness variant were right on 80% of dates, the others on 54%.
- **The kind** is DURABLE to 2009-03-20 and CYCLICAL from 2009-03-27. It changes the label only.
- **The benchmark is SPY in dollars** against euro returns, so every comparison with it mixes in the exchange rate.
- **Not scored yet:** 32 RICH dates from late December 2024 returned a median of -18.2% in one year and 20 FAIR dates -11.1%; none beat SPY.
- **Hypotheses, to test elsewhere and never to fold into SGO's method:** (1) a label that survives every robustness variant deserves more weight than
  one that does not; (2) CHEAP during a fall is early, by months, and the fall in the company's own words comes before the fall in its numbers.
