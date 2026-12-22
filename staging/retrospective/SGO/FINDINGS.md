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
