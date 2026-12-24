# MBG 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "MBG"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/MBG.json`, `retro/build_mbg.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/mbg/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in;
"call held" is `call_check_2y`). The benchmark is SPY in dollars, so the excess returns mix the euro-dollar rate into the comparison (the
open BMW question). Weekly dates overlap heavily: 105 dates are far fewer independent observations.
Two display limits of `SERIES.md`, which the shared `series` command writes: it prints "$" before euro prices, and its "latest results known"
column names the last source whose title contains the word "results", so it misses every interim report. The model reports show the right print.

## What happened, in one paragraph

The share fell from €59.17 (2008-01-04) to €18.01 on 2009-02-27 and ended 2009 at €37.23. Over two years, dividends in, the 52 dates of 2008 returned
-40.4% to +153.7% and the 53 of 2009 -8.6% to +186.9%. 64 of 105 dates beat SPY and 44 cleared the 15%/yr hurdle (13 in 2008, none before 2008-10-03; 31 in 2009, none after
2009-07-30). The call check held on 82 of 105: all 16 RICH, both FAIR, and 64 of the 87 CHEAP dates.

## Observations (hypotheses)

1. **RICH in early 2008 was right on 16 of 16.** Those dates lost 21% to 40% over two years and none beat SPY. The reason the model gave was the thin upside: the price stood close to BULL
   while BEAR was almost zero. It did not foresee the fall in demand.
2. **CHEAP worked at depressed prices and failed on the rebound.** From 2008-10-03 to 2009-07-30 every date cleared the hurdle. From 2009-08-21 to the end all 20 CHEAP dates lagged SPY, with a median
   near +4%. The class could not tell €18 from €37, because both are cheap against €4.67 at a 14.8x median.
3. **The standing EPS is the weak point.** 2007's €4.67 stood through a year of quarterly losses because 2008 is excluded by rule. Kept at €1.71, 2008 would have turned the
   46 dates from 2009-02-18 to RICH: wrong on the 26 that beat SPY, right on the 20 that lagged. Neither reading separates the two halves of 2009.
   Hypothesis: when the last year is excluded and the current one is loss-making, the class says little and the price against its own trough says more. Test it on other cyclicals.
4. **The legacy tier ranked the dates better than the class.** BUY cleared the hurdle on 44 of 53 dates (median +102%), ACCUMULATE on 0 of 27 (+5%), WATCHLIST on 0 of 8 (-18%), AVOID on 0 of 17 (-31%).
   Ratio B moves with the price while the class stays CHEAP. In this range its lines separated what the class did not.
5. **2001's €0.73 bends the scenarios.** It makes BEAR €2 and XBULL €293 to €614, so both say nothing about this stock. The tier rests on BULL and the price alone.
6. **One cycle.** The whole range is one fall and one rebound. Every count above is one event seen 105 times.

## Tables


### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-04-25) | 16 | -31.2% | -40.4% to -21.3% | 0 | 0 | -43.0% | 16 |
| class CHEAP, legacy tier AVOID (2008-04-11 to 2008-04-11) | 1 | -28.2% | -28.2% to -28.2% | 0 | 0 | -36.5% | 0 |
| class CHEAP, legacy tier WATCHLIST (2008-04-30 to 2008-06-20) | 6 | -9.1% | -21.1% to -1.2% | 0 | 4 | -25.2% | 4 |
| class FAIR, legacy tier WATCHLIST (2008-05-09 to 2008-05-16) | 2 | -20.9% | -29.5% to -20.9% | 0 | 0 | -36.8% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2008-06-27 to 2008-09-12) | 8 | +6.5% | -4.3% to +12.6% | 0 | 8 | -9.8% | 8 |
| class CHEAP, legacy tier BUY (2008-07-25 to 2008-12-23) | 19 | +94.3% | -2.2% to +153.7% | 13 | 19 | +52.9% | 19 |
| FY07E €3.66 (2008-01-04 to 2008-02-08) | 6 | -29.7% | -32.4% to -25.6% | 0 | 0 | -44.9% | 6 |
| FY08E €4.67 (2008-02-15 to 2008-12-23) | 46 | +6.2% | -40.4% to +153.7% | 13 | 31 | -9.8% | 43 |
| latest print Q3 2007 (2008-01-04 to 2008-02-08) | 6 | -29.7% | -32.4% to -25.6% | 0 | 0 | -44.9% | 6 |
| latest print Q4 2007 (2008-02-15 to 2008-04-25) | 11 | -31.2% | -40.4% to -21.3% | 0 | 0 | -41.3% | 10 |
| latest print Q1 2008 (2008-04-30 to 2008-07-18) | 12 | -1.5% | -29.5% to +12.6% | 0 | 8 | -22.6% | 10 |
| latest print Q2 2008 (2008-07-25 to 2008-10-17) | 13 | +10.8% | -4.3% to +104.0% | 3 | 13 | -7.1% | 13 |
| latest print Q3 2008 (2008-10-24 to 2008-12-23) | 10 | +119.5% | +79.1% to +153.7% | 10 | 10 | +68.8% | 10 |
3y (52 dates with one): 6 of 52 cleared, 33 beat SPY; range -15.8% to +77.4%
1y range -64.1 75.8 excess 2y -26.8 98.3
drawdown -70.5 -37.2

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-09-04) | 34 | +102.8% | +17.1% to +186.9% | 31 | 32 | +85.0% | 32 |
| class CHEAP, legacy tier ACCUMULATE (2009-08-07 to 2009-12-30) | 19 | +3.2% | -8.6% to +30.5% | 0 | 1 | +36.7% | 1 |
| FY08E €4.67 (2009-01-02 to 2009-02-13) | 7 | +136.3% | +85.0% to +165.0% | 7 | 7 | +75.8% | 7 |
| FY09E €4.67 (2009-02-18 to 2009-12-30) | 46 | +73.5% | -8.6% to +186.9% | 24 | 26 | +56.7% | 26 |
| latest print Q3 2008 (2009-01-02 to 2009-02-13) | 7 | +136.3% | +85.0% to +165.0% | 7 | 7 | +75.8% | 7 |
| latest print Q4 2008 (2009-02-18 to 2009-04-24) | 10 | +124.4% | +92.6% to +186.9% | 10 | 10 | +109.7% | 10 |
| latest print Q1 2009 (2009-04-29 to 2009-07-24) | 13 | +97.2% | +73.5% to +123.8% | 13 | 13 | +85.0% | 13 |
| latest print Q2 2009 (2009-07-30 to 2009-10-23) | 13 | +12.8% | +1.8% to +64.4% | 1 | 3 | +46.8% | 3 |
| latest print Q3 2009 (2009-10-28 to 2009-12-30) | 10 | -0.4% | -8.6% to +23.6% | 0 | 0 | +33.0% | 0 |
3y (53 dates with one): 23 of 53 cleared, 21 beat SPY; range +13.5% to +169.5%
1y range 19.0 81.1 excess 2y -23.2 105.2
drawdown -50.1 -19.4

# MBG 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "MBG 2010-2013"). The limits named at the
top of this file hold here too: euro returns against SPY in dollars, "$" before euro prices in `SERIES.md`, weekly dates that overlap. Tables:
`python3 retro/generators/mbg/findings_tables.py 2010,2011,2012,2013`.

## What happened, in one paragraph

The share rose from €36.93 (2010-01-08) to €56.51 (2011-02-11), fell to €29.79 (2011-11-25) and ended 2013 at €62.90. Over two years, dividends in, the 209 dates returned -22.0% to +132.7%,
median +48.6%. 139 beat SPY and 132 cleared the 15%/yr hurdle: 11 of 52 in 2010, 22 of 52 in 2011, 52 of 52 in 2012, 47 of 53 in 2013. The call check held on 140 of 209.

## Observations (hypotheses)

1. **One class for four years.** All 209 dates are CHEAP, so the class carries no information within the range. It was right on 140 dates and wrong on 69, and 65 of the 69 lie in one stretch, 2010-04-28
   to 2011-07-29: 66 dates with a median near -4%, of which one held.
2. **The multiple ranked what the class did not.** The quarter of the dates with the lowest P/E on the standing EPS (6.4x to 7.6x) returned +81% in the median and cleared the hurdle on 51 of 52. The
   highest quarter (10.2x to 12.4x) returned -2% and cleared it on 9 of 53. All of it was called CHEAP, because a ten-year median of 11.5x to 14.8x sits above both.
   Hypothesis: for a cyclical whose old multiples come from another regime, its recent range says more than its ten-year median.
3. **Strong signals came at the wrong time.** The signal score fell as later returns rose (rank correlation -0.75). The 29 dates with a score of 3.3 or more (2010-07-29 to 2011-02-11, record
   growth after the crisis) all missed both the hurdle and SPY. The 19 dates at 2.0 or less cleared the hurdle on 16. BASE carries the latest quarter's growth forward (+22% a year in autumn 2010), so it rates the
   rebound's best quarter highest. Hypothesis: for cyclicals, year-on-year signals mark the phase of the cycle, not the prospect.
4. **The legacy tier ranked the dates again.** BUY cleared the hurdle on 129 of 185 (median +61%), ACCUMULATE on 3 of 24 (-13%). Ratio B had the strongest link with the later return of the
   model's own figures (rank correlation -0.78). This repeats the finding of 2008-2009 on the same stock, so it is not an independent test.
5. **The adjusted gap pointed the wrong way** (rank correlation -0.45), because the signal score is part of it.
6. **Excluding 2008 mattered, this time in the model's favour.** Kept at €1.71, 2008 would have moved 61 dates out of CHEAP. That count was made before the outcomes; which of those dates would have
   gained was not worked out.
7. **Few independent events.** The range holds one peak, one trough and one recovery. The counts above are those three events seen 209 times.

## Tables

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2010-01-08 to 2010-12-30) | 16 | -10.6% | -22.0% to +48.5% | 3 | 4 | -20.8% | 4 |
| class CHEAP, legacy tier BUY (2010-02-19 to 2010-11-05) | 36 | +4.7% | -16.3% to +60.8% | 8 | 10 | -2.4% | 10 |
| FY09E €4.67 (2010-01-08 to 2010-02-12) | 6 | +33.3% | +3.7% to +48.5% | 3 | 4 | +28.8% | 4 |
| FY10E €4.67 (2010-02-19 to 2010-12-30) | 46 | -1.4% | -22.0% to +60.8% | 8 | 10 | -6.0% | 10 |
| latest print Q3 2009 (2010-01-08 to 2010-02-12) | 6 | +33.3% | +3.7% to +48.5% | 3 | 4 | +28.8% | 4 |
| latest print Q4 2009 (2010-02-19 to 2010-04-23) | 10 | +42.4% | +12.0% to +60.8% | 8 | 9 | +23.3% | 9 |
| latest print Q1 2010 (2010-04-28 to 2010-07-23) | 13 | -3.7% | -10.0% to +22.1% | 0 | 1 | -2.1% | 1 |
| latest print Q2 2010 (2010-07-29 to 2010-10-22) | 13 | -1.4% | -13.5% to +18.8% | 0 | 0 | -11.9% | 0 |
| latest print Q3 2010 (2010-10-29 to 2010-12-30) | 10 | -16.3% | -22.0% to -10.6% | 0 | 0 | -22.8% | 0 |
3y (52 dates with one): 6 of 52 cleared, 6 beat SPY; range +18.9% to +57.3%
1y range -38.6 74.1 excess 2y -43.6 32.8
drawdown -50.1 -50.1

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2011-01-07 to 2011-02-11) | 6 | -13.2% | -14.7% to -12.0% | 0 | 0 | -26.7% | 0 |
| class CHEAP, legacy tier BUY (2011-02-18 to 2011-12-30) | 46 | +14.3% | -15.7% to +118.3% | 22 | 21 | -12.4% | 22 |
| FY10E €4.67 (2011-01-07 to 2011-02-11) | 6 | -13.2% | -14.7% to -12.0% | 0 | 0 | -26.7% | 0 |
| FY11E €4.28 (2011-02-18 to 2011-12-30) | 46 | +14.3% | -15.7% to +118.3% | 22 | 21 | -12.4% | 22 |
| latest print Q3 2010 (2011-01-07 to 2011-02-11) | 6 | -13.2% | -14.7% to -12.0% | 0 | 0 | -26.7% | 0 |
| latest print Q4 2010 (2011-02-18 to 2011-04-29) | 11 | -7.8% | -15.7% to +8.6% | 0 | 0 | -21.6% | 0 |
| latest print Q1 2011 (2011-05-03 to 2011-07-22) | 12 | +9.1% | -7.0% to +14.3% | 0 | 0 | -17.8% | 0 |
| latest print Q2 2011 (2011-07-29 to 2011-10-21) | 13 | +70.4% | +12.6% to +90.8% | 12 | 11 | +24.0% | 12 |
| latest print Q3 2011 (2011-10-28 to 2011-12-30) | 10 | +94.0% | +62.0% to +118.3% | 10 | 10 | +46.5% | 10 |
3y (52 dates with one): 30 of 52 cleared, 28 beat SPY; range +24.9% to +144.6%
1y range -29.7 34.9 excess 2y -36.3 57.6
drawdown -50.1 -31.1

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +74.6% | +43.2% to +116.2% | 52 | 52 | +59.0% | 52 |
| FY11E €4.28 (2012-01-06 to 2012-02-03) | 5 | +67.7% | +43.2% to +80.8% | 5 | 5 | +22.9% | 5 |
| FY12E €5.32 (2012-02-10 to 2012-12-28) | 47 | +74.6% | +45.7% to +116.2% | 47 | 47 | +59.3% | 47 |
| latest print Q3 2011 (2012-01-06 to 2012-02-03) | 5 | +67.7% | +43.2% to +80.8% | 5 | 5 | +22.9% | 5 |
| latest print Q4 2011 (2012-02-10 to 2012-04-27) | 12 | +55.5% | +45.7% to +75.2% | 12 | 12 | +21.5% | 12 |
| latest print Q1 2012 (2012-05-02 to 2012-07-20) | 12 | +105.9% | +70.9% to +116.2% | 12 | 12 | +70.1% | 12 |
| latest print Q2 2012 (2012-07-27 to 2012-10-19) | 13 | +63.1% | +53.4% to +78.1% | 13 | 13 | +59.7% | 13 |
| latest print Q3 2012 (2012-10-26 to 2012-12-28) | 10 | +84.7% | +74.6% to +91.9% | 10 | 10 | +73.0% | 10 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +80.5% to +165.0%
1y range -4.3 72.0 excess 2y 7.1 67.0
drawdown -31.1 -17.2

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-12-20) | 51 | +71.7% | +19.4% to +132.7% | 47 | 50 | +46.7% | 50 |
| class CHEAP, legacy tier ACCUMULATE (2013-12-27 to 2013-12-30) | 2 | +30.8% | +30.7% to +30.8% | 0 | 2 | +27.6% | 2 |
| FY12E €5.32 (2013-01-04 to 2013-02-01) | 5 | +81.9% | +71.4% to +95.5% | 5 | 5 | +51.2% | 5 |
| FY13E €5.71 (2013-02-08 to 2013-12-30) | 48 | +67.3% | +19.4% to +132.7% | 42 | 47 | +43.1% | 47 |
| latest print Q3 2012 (2013-01-04 to 2013-02-01) | 5 | +81.9% | +71.4% to +95.5% | 5 | 5 | +51.2% | 5 |
| latest print Q4 2012 (2013-02-08 to 2013-04-19) | 11 | +112.1% | +90.5% to +132.7% | 11 | 11 | +51.6% | 11 |
| latest print Q1 2013 (2013-04-26 to 2013-07-19) | 13 | +88.0% | +67.3% to +121.0% | 13 | 13 | +54.5% | 13 |
| latest print Q2 2013 (2013-07-26 to 2013-10-18) | 13 | +36.8% | +19.4% to +65.6% | 10 | 12 | +36.8% | 12 |
| latest print Q3 2013 (2013-10-25 to 2013-12-30) | 11 | +39.0% | +30.7% to +42.9% | 8 | 11 | +30.4% | 11 |
3y (53 dates with one): 19 of 53 cleared, 24 beat SPY; range +17.2% to +89.5%
1y range -0.1 79.0 excess 2y -0.6 95.7
drawdown -34.0 -21.3
