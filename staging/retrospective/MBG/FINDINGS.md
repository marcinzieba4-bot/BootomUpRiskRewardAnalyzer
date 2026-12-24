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

# MBG 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 206 models were built, validated, firewalled, committed and pushed (retro/README.md, "MBG 2014-2017"). The limits named at the
top of this file hold here too: euro returns against SPY in dollars, "$" before euro prices in `SERIES.md`, weekly dates that overlap. Tables:
`python3 retro/generators/mbg/findings_tables.py 2014,2015,2016,2017`. The three refused dates of February 2014 have no outcome.

## What happened, in one paragraph

The share went from €61.73 (2014-01-03) to €93.10 on 2015-03-13, fell to €54.15 (2016-07-08) and ended 2017 at €70.80. Over two years, dividends in, the 206 dates returned -26.2% to +33.3%,
median -4.6%. 8 beat SPY, all in 2014, and one cleared the 15%/yr hurdle (2014-01-03). Over three years none did either. The call check held on 19 of 206. Company profits were at record levels for most of the range.

## Observations (hypotheses)

1. **CHEAP failed here.** 153 dates, median +0.7%: 1 cleared the hurdle and 8 beat SPY. In 2010-2013 the same label at a similar multiple came before large gains. The multiple did not
   recover, and from 2016 on earnings stopped growing. Hypothesis: a low P/E on record earnings of a carmaker is no signal of its own. Test it on other cyclicals, near a peak in margins.
2. **RICH was right on 10 of 10,** as in early 2008 (16 of 16): February to May 2015, median -15.5%. The two stretches are the only times the series said RICH, and both came before losses. They are two events, not 26.
3. **FAIR was no shelter.** 43 dates, median -13.3%, none beat SPY.
4. **The tier kept its order but not its level.** Median BUY 0.0%, ACCUMULATE -5.6%, WATCHLIST -11.5%, AVOID -15.5%. BUY cleared the hurdle on 1 of 130, against 129 of 185 in 2010-2013. The order repeats on the same stock, so it is not an independent test.
5. **The adjusted gap ranked the dates best this time** (rank correlation with the two-year return +0.63), Ratio B next (-0.43). In 2010-2013 the gap pointed the other way (-0.45). A measure whose sign flips between ranges is no rule.
6. **BEAR was too mild.** From February 2015 its earnings growth is 0%, because the fall of 2008-2009 lies in excluded years. The two-year price landed nearest BEAR on 113 of 206 dates. Hypothesis: when the rules take a cyclical's bad years
   out of the history, the bear case should not lose its bad year as well.
7. **The largest one-off call.** With 2013 at €3.69, 128 dates would have left CHEAP or FAIR for a dearer label. Given what followed, that would have scored better, but the count was made before the outcomes and
   the rule did not exclude the year. It is no reason to change the rule.
8. **Few independent events.** One rise, one fall and a flat stretch, seen 206 times.

## Tables

### 2014 (49 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2014-01-03 to 2014-12-12) | 39 | +6.3% | -14.9% to +33.3% | 1 | 6 | +7.3% | 6 |
| class CHEAP, legacy tier ACCUMULATE (2014-01-10 to 2014-12-23) | 10 | +9.5% | -1.5% to +17.4% | 0 | 2 | +10.7% | 2 |
| FY13E €5.71 (2014-01-03 to 2014-01-31) | 5 | +12.9% | +4.8% to +33.3% | 1 | 3 | +28.3% | 3 |
| FY14E €6.4 (2014-02-25 to 2014-12-23) | 44 | +5.1% | -14.9% to +25.5% | 0 | 5 | +6.3% | 5 |
| latest print Q3 2013 (2014-01-03 to 2014-01-31) | 5 | +12.9% | +4.8% to +33.3% | 1 | 3 | +28.3% | 3 |
| latest print Q4 2013 (2014-02-25 to 2014-04-25) | 9 | +2.5% | -2.5% to +10.2% | 0 | 0 | +13.8% | 0 |
| latest print Q1 2014 (2014-05-02 to 2014-07-18) | 12 | -7.4% | -14.9% to +1.4% | 0 | 0 | +3.1% | 0 |
| latest print Q2 2014 (2014-07-25 to 2014-10-17) | 13 | +9.1% | +0.8% to +25.5% | 0 | 1 | +7.6% | 1 |
| latest print Q3 2014 (2014-10-24 to 2014-12-23) | 10 | +11.0% | -0.3% to +17.3% | 0 | 4 | -1.0% | 4 |
3y (49 dates with one): 0 of 49 cleared, 0 beat SPY; range +3.7% to +37.4%
1y range 11.7 48.0 excess 2y -25.1 17.4
drawdown -45.7 -34.0

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2015-01-02 to 2015-10-16) | 6 | +4.0% | -5.6% to +11.9% | 0 | 0 | -8.5% | 0 |
| class FAIR, legacy tier WATCHLIST (2015-01-16 to 2015-12-30) | 28 | -11.0% | -20.2% to +2.1% | 0 | 0 | -19.9% | 1 |
| class RICH, legacy tier AVOID (2015-02-27 to 2015-05-22) | 10 | -14.8% | -17.8% to -13.7% | 0 | 0 | -27.7% | 10 |
| class FAIR, legacy tier AVOID (2015-04-30 to 2015-06-26) | 2 | -13.2% | -17.0% to -13.2% | 0 | 0 | -24.3% | 0 |
| class FAIR, legacy tier ACCUMULATE (2015-08-14 to 2015-12-11) | 3 | -3.3% | -13.4% to +2.8% | 0 | 0 | -10.2% | 0 |
| class CHEAP, legacy tier BUY (2015-08-21 to 2015-10-02) | 4 | +11.4% | -5.3% to +14.8% | 0 | 0 | +0.8% | 0 |
| FY14E €6.4 (2015-01-02 to 2015-01-30) | 5 | +2.1% | -5.4% to +11.9% | 0 | 0 | -15.4% | 1 |
| FY15E €6.51 (2015-02-06 to 2015-12-30) | 48 | -11.5% | -20.2% to +14.8% | 0 | 0 | -19.9% | 10 |
| latest print Q3 2014 (2015-01-02 to 2015-01-30) | 5 | +2.1% | -5.4% to +11.9% | 0 | 0 | -15.4% | 1 |
| latest print Q4 2014 (2015-02-06 to 2015-04-24) | 12 | -14.0% | -17.8% to -11.5% | 0 | 0 | -26.5% | 8 |
| latest print Q1 2015 (2015-04-30 to 2015-07-17) | 12 | -14.6% | -17.2% to -11.0% | 0 | 0 | -22.5% | 2 |
| latest print Q2 2015 (2015-07-24 to 2015-10-16) | 13 | -3.3% | -20.2% to +14.8% | 0 | 0 | -8.5% | 0 |
| latest print Q3 2015 (2015-10-23 to 2015-12-30) | 11 | -0.6% | -7.3% to +2.8% | 0 | 0 | -14.4% | 0 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -27.7% to +19.7%
1y range -32.7 16.4 excess 2y -43.7 -1.2
drawdown -45.7 -33.0

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2016-01-08 to 2016-12-23) | 51 | +9.9% | -24.4% to +28.5% | 0 | 0 | +5.7% | 0 |
| class FAIR, legacy tier BUY (2016-12-30 to 2016-12-30) | 1 | -25.3% | -25.3% to -25.3% | 0 | 0 | -14.3% | 0 |
| FY15E €6.51 (2016-01-08 to 2016-01-29) | 4 | +24.8% | +17.7% to +26.9% | 0 | 0 | +4.5% | 0 |
| FY16E €8.08 (2016-02-05 to 2016-02-12) | 2 | +27.2% | +26.0% to +27.2% | 0 | 0 | +11.2% | 0 |
| FY16E €7.87 (2016-02-19 to 2016-12-30) | 46 | +8.8% | -25.3% to +28.5% | 0 | 0 | +6.8% | 0 |
| latest print Q3 2015 (2016-01-08 to 2016-01-29) | 4 | +24.8% | +17.7% to +26.9% | 0 | 0 | +4.5% | 0 |
| latest print Q4 2015 (2016-02-05 to 2016-04-22) | 12 | +16.1% | +9.7% to +27.2% | 0 | 0 | +7.0% | 0 |
| latest print Q1 2016 (2016-04-26 to 2016-07-15) | 12 | +19.7% | +9.9% to +28.5% | 0 | 0 | +16.5% | 0 |
| latest print Q2 2016 (2016-07-22 to 2016-10-21) | 14 | +0.7% | -9.8% to +8.8% | 0 | 0 | +5.7% | 0 |
| latest print Q3 2016 (2016-10-25 to 2016-12-30) | 10 | -11.0% | -25.3% to -2.9% | 0 | 0 | -3.3% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -16.6% to +8.5%
1y range 0.3 24.6 excess 2y -43.8 -8.1
drawdown -40.2 -18.6

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2017-01-06 to 2017-12-01) | 35 | -16.4% | -25.1% to -4.9% | 0 | 0 | -17.3% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2017-03-03 to 2017-11-17) | 8 | -18.6% | -26.2% to -14.0% | 0 | 0 | -27.2% | 0 |
| class FAIR, legacy tier ACCUMULATE (2017-03-17 to 2017-12-29) | 8 | -18.7% | -20.2% to -14.5% | 0 | 0 | -29.7% | 0 |
| class FAIR, legacy tier WATCHLIST (2017-11-03 to 2017-11-03) | 1 | -18.6% | -18.6% to -18.6% | 0 | 0 | -32.6% | 0 |
| FY16E €7.87 (2017-01-06 to 2017-01-27) | 4 | -18.2% | -25.1% to -15.9% | 0 | 0 | -16.2% | 0 |
| FY17E €7.97 (2017-02-03 to 2017-12-29) | 48 | -16.7% | -26.2% to -4.9% | 0 | 0 | -19.3% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-01-27) | 4 | -18.2% | -25.1% to -15.9% | 0 | 0 | -16.2% | 0 |
| latest print Q4 2016 (2017-02-03 to 2017-04-21) | 12 | -14.0% | -19.2% to -4.9% | 0 | 0 | -16.9% | 0 |
| latest print Q1 2017 (2017-04-28 to 2017-07-21) | 13 | -16.4% | -19.0% to -9.2% | 0 | 0 | -18.6% | 0 |
| latest print Q2 2017 (2017-07-28 to 2017-10-20) | 13 | -19.3% | -26.2% to -7.6% | 0 | 0 | -22.4% | 0 |
| latest print Q3 2017 (2017-10-24 to 2017-12-29) | 10 | -16.5% | -20.2% to -14.5% | 0 | 0 | -29.7% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -51.5% to -4.3%
1y range -30.0 12.0 excess 2y -46.0 -32.8
drawdown -46.5 -40.8

# MBG 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "MBG 2018-2021"). The limits named at the
top of this file hold here too: euro returns against SPY in dollars, "$" before euro prices in `SERIES.md`, weekly dates that overlap. Returns that cross 2021-12-10 count the truck shares through the
price factor. Tables: `python3 retro/generators/mbg/findings_tables.py 2018,2019,2020,2021`.

## What happened, in one paragraph

The share fell from €72.98 (2018-01-05) to €45.91 (2018-12-28) and €22.67 (2020-03-20), then rose to €89.79 (2021-11-19) and stood at €67.59 without the trucks on 2021-12-30. Over two years, dividends in,
the 209 dates returned -56.9% to +242.0%, median +38.5%. 135 beat SPY and 119 cleared the 15%/yr hurdle: 2 of 52 in 2018, 47 of 52 in 2019, 53 of 53 in 2020, 17 of 52 in 2021. The call check held on 62 of 209.

## Observations (hypotheses)

1. **The class was wrong more often than right.** RICH held on 9 of 90 dates, FAIR on 13 of 28, CHEAP on 40 of 91. RICH dates returned more in the median (+36%) than CHEAP ones (+20%).
2. **CHEAP failed at record earnings.** From 2018-02-02 to 2018-10-19 the share stood at 5x to 7x record EPS of €9.61 to €9.84. None of the 42 dates of 2018 to that day cleared the hurdle, 38 of them CHEAP, with a median of
   -29% for the 42. From 2018-10-26 on, 40 of the 53 CHEAP dates cleared it. Hypothesis: for a cyclical, a low multiple on a record year warns of the peak; test it on other carmakers and on trucks.
3. **RICH failed at depressed earnings.** From August 2020 to October 2021 all 63 RICH dates beat SPY and 37 cleared the hurdle (median +36%). The price was set against falling growth, then against 2020's €3.39, while
   quarterly EPS had already reached €4.01 and €3.36. This is the mirror of observation 2: both come from a last full year that stands while the cycle turns.
4. **The price level said more than the model's figures.** The quarter of the dates with the lowest prices (€22.67 to €46.81) cleared the hurdle on 51 of 52, the highest quarter on 9 of 52 (rank correlation of price and later return -0.77).
   The multiple's was -0.27, the adjusted gap's -0.18 and Ratio B's 0.07: the ranking by Ratio B that held in 2008-2013 did not hold here.
5. **Strong signals came at the wrong time again.** The signal score's rank correlation with the later return is -0.63 (2010-2013: -0.75). Year-on-year signals mark the phase of the cycle.
6. **Excluding 2019 helped.** Kept at €2.22, it would have turned 27 dates between 2020-02-13 and 2020-10-27 to RICH, in a year in which every date beat SPY. The rule was applied before outcomes; one case proves nothing about it.
7. **The spin-off encoding did not matter.** The four dates after 2021-12-10 are RICH on every reading tried.
8. **Few independent events.** One peak, one crash and one recovery, seen 209 times.

**What a user of the live model can take from it.** Before trusting CHEAP or RICH on a cyclical, compare the standing EPS with the last four quarters and with the ten-year average. If it is a record or a trough, the class mostly restates
the cycle. This is a hypothesis from one stock, not a rule.

## Tables

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2018-01-05 to 2018-01-05) | 1 | -23.3% | -23.3% to -23.3% | 0 | 0 | -32.0% | 0 |
| class RICH, legacy tier WATCHLIST (2018-01-12 to 2018-01-26) | 3 | -28.6% | -32.0% to -24.1% | 0 | 0 | -33.8% | 3 |
| class CHEAP, legacy tier BUY (2018-02-02 to 2018-12-28) | 48 | -25.7% | -56.9% to +36.8% | 2 | 0 | -28.1% | 2 |
| FY17E €7.97 (2018-01-05 to 2018-01-26) | 4 | -24.1% | -32.0% to -23.3% | 0 | 0 | -33.0% | 3 |
| FY18E €9.84 (2018-02-02 to 2018-03-23) | 8 | -31.6% | -56.9% to -29.0% | 0 | 0 | -29.9% | 0 |
| FY18E €9.61 (2018-03-28 to 2018-12-28) | 40 | -17.3% | -53.2% to +36.8% | 2 | 0 | -26.7% | 2 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | -24.1% | -32.0% to -23.3% | 0 | 0 | -33.0% | 3 |
| latest print Q4 2017 (2018-02-02 to 2018-04-27) | 13 | -48.6% | -56.9% to -29.0% | 0 | 0 | -30.3% | 0 |
| latest print Q1 2018 (2018-05-02 to 2018-07-20) | 12 | -30.7% | -49.0% to -24.8% | 0 | 0 | -31.3% | 0 |
| latest print Q2 2018 (2018-07-27 to 2018-10-19) | 13 | -14.3% | -25.7% to +3.1% | 0 | 0 | -26.6% | 0 |
| latest print Q3 2018 (2018-10-26 to 2018-12-28) | 10 | +21.9% | -6.0% to +36.8% | 2 | 0 | -18.0% | 2 |
3y (52 dates with one): 12 of 52 cleared, 8 beat SPY; range -15.5% to +97.5%
1y range -30.5 15.6 excess 2y -62.2 -11.9
drawdown -68.6 -42.5

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-10-04) | 10 | +72.9% | +17.2% to +85.5% | 5 | 5 | +46.7% | 5 |
| class CHEAP, legacy tier ACCUMULATE (2019-02-08 to 2019-09-27) | 5 | +59.3% | +46.9% to +74.0% | 5 | 4 | +36.6% | 5 |
| class FAIR, legacy tier WATCHLIST (2019-02-15 to 2019-12-27) | 17 | +66.1% | +32.8% to +80.2% | 17 | 13 | +31.7% | 10 |
| class RICH, legacy tier AVOID (2019-04-05 to 2019-04-30) | 5 | +39.8% | +36.4% to +44.3% | 5 | 0 | -13.2% | 0 |
| class RICH, legacy tier WATCHLIST (2019-05-10 to 2019-06-21) | 3 | +49.6% | +47.1% to +64.5% | 3 | 2 | +0.1% | 0 |
| class FAIR, legacy tier ACCUMULATE (2019-05-24 to 2019-07-12) | 5 | +69.9% | +62.9% to +73.1% | 5 | 5 | +18.4% | 3 |
| class RICH, legacy tier ACCUMULATE (2019-06-28 to 2019-10-18) | 7 | +59.9% | +50.8% to +81.2% | 7 | 7 | +34.4% | 0 |
| FY18E €9.61 (2019-01-04 to 2019-02-01) | 5 | +19.5% | +17.2% to +29.7% | 0 | 0 | -17.9% | 0 |
| FY19E €6.78 (2019-02-08 to 2019-12-27) | 47 | +62.9% | +32.8% to +85.5% | 47 | 36 | +28.9% | 23 |
| latest print Q3 2018 (2019-01-04 to 2019-02-01) | 5 | +19.5% | +17.2% to +29.7% | 0 | 0 | -17.9% | 0 |
| latest print Q4 2018 (2019-02-08 to 2019-04-26) | 12 | +43.8% | +32.8% to +55.1% | 12 | 3 | -12.6% | 8 |
| latest print Q1 2019 (2019-04-30 to 2019-07-19) | 12 | +62.9% | +36.4% to +73.1% | 12 | 10 | +18.4% | 4 |
| latest print Q2 2019 (2019-07-26 to 2019-10-18) | 13 | +73.9% | +50.8% to +85.5% | 13 | 13 | +43.5% | 8 |
| latest print Q3 2019 (2019-10-25 to 2019-12-27) | 10 | +73.1% | +61.0% to +80.2% | 10 | 10 | +41.4% | 3 |
3y (52 dates with one): 41 of 52 cleared, 41 beat SPY; range +37.6% to +98.5%
1y range -50.4 19.5 excess 2y -31.7 31.4
drawdown -63.2 -56.3

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2020-01-03 to 2020-10-27) | 2 | +72.9% | +65.9% to +72.9% | 2 | 2 | +62.8% | 0 |
| class FAIR, legacy tier WATCHLIST (2020-01-10 to 2020-01-10) | 1 | +82.2% | +82.2% to +82.2% | 1 | 1 | +52.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2020-01-17 to 2020-01-17) | 1 | +96.0% | +96.0% to +96.0% | 1 | 1 | +62.7% | 1 |
| class CHEAP, legacy tier BUY (2020-01-24 to 2020-07-31) | 27 | +130.7% | +80.3% to +242.0% | 27 | 27 | +126.1% | 27 |
| class FAIR, legacy tier BUY (2020-07-24 to 2020-08-07) | 2 | +92.6% | +83.0% to +92.6% | 2 | 2 | +96.6% | 0 |
| class RICH, legacy tier BUY (2020-08-14 to 2020-09-04) | 4 | +87.7% | +71.4% to +90.7% | 4 | 4 | +85.2% | 0 |
| class RICH, legacy tier ACCUMULATE (2020-09-11 to 2020-10-23) | 6 | +61.4% | +46.6% to +66.9% | 6 | 6 | +67.7% | 0 |
| class RICH, legacy tier WATCHLIST (2020-10-16 to 2020-11-13) | 3 | +62.4% | +46.0% to +64.4% | 3 | 3 | +56.0% | 0 |
| class RICH, legacy tier AVOID (2020-11-20 to 2020-12-30) | 7 | +45.0% | +38.6% to +53.6% | 7 | 7 | +29.3% | 0 |
| FY19E €6.78 (2020-01-03 to 2020-02-07) | 6 | +94.7% | +72.9% to +106.3% | 6 | 6 | +74.2% | 4 |
| FY20E €6.78 (2020-02-13 to 2020-12-30) | 47 | +92.6% | +38.6% to +242.0% | 47 | 47 | +92.8% | 24 |
| latest print Q3 2019 (2020-01-03 to 2020-02-07) | 6 | +94.7% | +72.9% to +106.3% | 6 | 6 | +74.2% | 4 |
| latest print Q4 2019 (2020-02-13 to 2020-04-24) | 11 | +169.9% | +106.5% to +242.0% | 11 | 11 | +172.0% | 11 |
| latest print Q1 2020 (2020-04-30 to 2020-07-17) | 12 | +139.6% | +80.3% to +204.7% | 12 | 12 | +126.1% | 12 |
| latest print Q2 2020 (2020-07-24 to 2020-10-23) | 14 | +71.4% | +46.0% to +103.6% | 14 | 14 | +79.7% | 1 |
| latest print Q3 2020 (2020-10-27 to 2020-12-30) | 10 | +48.0% | +38.6% to +65.9% | 10 | 10 | +35.2% | 0 |
3y (53 dates with one): 51 of 53 cleared, 53 beat SPY; range +48.0% to +303.0%
1y range 18.5 229.3 excess 2y 21.2 160.4
drawdown -56.0 -25.1

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-30) | 52 | +26.9% | -8.8% to +56.4% | 17 | 46 | +2.5% | 6 |
| FY20E €6.78 (2021-01-08 to 2021-02-12) | 6 | +51.3% | +40.2% to +56.4% | 6 | 6 | +27.5% | 0 |
| FY21E €3.39 (2021-02-19 to 2021-12-30) | 46 | +25.5% | -8.8% to +44.5% | 11 | 40 | +1.5% | 6 |
| latest print Q3 2020 (2021-01-08 to 2021-02-12) | 6 | +51.3% | +40.2% to +56.4% | 6 | 6 | +27.5% | 0 |
| latest print Q4 2020 (2021-02-19 to 2021-04-23) | 10 | +24.3% | +16.9% to +44.5% | 4 | 10 | +2.5% | 0 |
| latest print Q1 2021 (2021-04-27 to 2021-07-16) | 12 | +28.1% | +21.0% to +38.5% | 4 | 12 | +1.5% | 0 |
| latest print Q2 2021 (2021-07-23 to 2021-10-29) | 15 | +29.2% | -6.9% to +33.8% | 3 | 15 | +5.1% | 0 |
| latest print Q3 2021 (2021-11-02 to 2021-12-30) | 9 | -1.2% | -8.8% to +8.5% | 0 | 3 | -4.8% | 6 |
3y (52 dates with one): 2 of 52 cleared, 21 beat SPY; range -8.5% to +56.1%
1y range -15.4 62.2 excess 2y -6.7 47.1
drawdown -33.4 -33.4
landing {'BEAR': 57, 'BASE': 5, 'BULL': 106, 'XBULL': 41}

# MBG 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 259 models were built, validated, firewalled, committed and pushed (retro/README.md, "MBG 2022-2026"). The limits named at the
top of this file hold here too: euro returns against SPY in dollars, "$" before euro prices in `SERIES.md`, weekly dates that overlap. Prices to 2026-12-22, completed closes only: 155 dates to 2024-12-20 have a
two-year result, 104 later ones have none yet. Tables: `python3 retro/generators/mbg/findings_tables.py 2022,2023,2024,2025,2026`.

## What happened, in one paragraph

The share stood between €52 and €76 from 2022 to early 2025, peaked at €76.10 on 2023-06-16 and was at €36.87 on 2026-12-18, while EPS went from €13.55 (2022) and €13.46 (2023) to €10.19 and €5.34. Over two years, dividends in, the 155
scored dates returned -21.2% to +44.7%, median -3.5%. 12 cleared the 15%/yr hurdle and 8 beat SPY, all of them in 2022. The call check held on 21 of 155.

## Observations (hypotheses)

1. **CHEAP failed on all 103 scored dates of 2023 and 2024.** The model saw 4x to 6x EPS of €13.46 to €13.55 (the first seven dates 6.5x to 7.5x 2021's €10.00), all BUY. EPS then fell by a quarter in 2024 and by almost half in 2025. No date cleared the hurdle or beat SPY.
2. **The low multiple marked the peak, as in 2018.** Within the range a lower P/E went with a lower later return (rank correlation of P/E and return +0.39). Every date from 2023-02-21 to 2024-12-20 used a record or near-record EPS.
   The hypothesis of the range before (a low multiple on a record year warns of the peak) gets a second case from the same stock, which is weak support.
3. **RICH held on all 7 scored dates** (January and February 2022, median +0.9%), when the price was set against 2020's €3.39. It was right for the wrong reason: the EPS in use was already out of date and tripled a week later.
4. **The price level ranked the returns, weakly** (-0.42). The adjusted gap (0.07) and Ratio B (0.16) did not. The signal score had the right sign here (0.21), unlike in 2010-2013 and 2018-2021.
5. **The one-year view of 2025** (52 dates, 2024-12-27 to 2025-12-19): median -2.7%, range -34.8% to +26.3%, 2 beat SPY. CHEAP did better in the median (+5.0%) than FAIR (-21.4%) and RICH (-16.2%). No two-year result exists yet.
6. **RICH in 2026 looks right so far.** 19 dates from 2026-02-13 have a six-month result: median -18.2%, all negative. The class came from replacing €10.19 with €5.34, after most of the fall in earnings was already reported.
7. **Quarterly EPS had turned long before the class did.** The Q3 2024 print showed €1.81 against €3.44 on 2024-10-28; the class stayed CHEAP until the year's EPS changed on 2025-02-21. The rule reads the last full year only.
8. **The truck encodings mattered little:** the truck signal moves 4 to 12 classes, all but 2022-02-25 from 2025 on; 2021 at €12.89 instead of €10.00 moves 6.
9. **Few independent events.** One earnings peak and one decline, seen 259 times.

**What a user of the live model can take from it.** For a carmaker, a class resting on a record year deserves a second look at the last four quarters: here the last four quarters summed to €12.63 on 2024-05-02, below the standing €13.46, almost ten months before the class moved. One stock, one
cycle: a hypothesis, not a rule.

## Tables

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-02-18) | 7 | +0.9% | -4.3% to +9.9% | 0 | 0 | -7.8% | 7 |
| class FAIR, legacy tier ACCUMULATE (2022-02-25 to 2022-02-25) | 1 | +13.6% | +13.6% to +13.6% | 0 | 0 | -7.1% | 1 |
| class CHEAP, legacy tier BUY (2022-03-04 to 2022-12-30) | 41 | +23.5% | -2.2% to +44.7% | 12 | 8 | +8.7% | 13 |
| class CHEAP, legacy tier ACCUMULATE (2022-04-29 to 2022-06-03) | 3 | +16.3% | +14.1% to +26.7% | 0 | 0 | +0.5% | 0 |
| FY21E €3.39 (2022-01-07 to 2022-02-18) | 7 | +0.9% | -4.3% to +9.9% | 0 | 0 | -7.8% | 7 |
| FY22E €10 (2022-02-25 to 2022-12-30) | 45 | +23.0% | -2.2% to +44.7% | 12 | 8 | +7.5% | 14 |
| latest print Q3 2021 (2022-01-07 to 2022-02-18) | 7 | +0.9% | -4.3% to +9.9% | 0 | 0 | -7.8% | 7 |
| latest print Q4 2021 (2022-02-25 to 2022-04-22) | 9 | +33.4% | +13.6% to +44.7% | 7 | 8 | +6.2% | 9 |
| latest print Q1 2022 (2022-04-29 to 2022-07-22) | 13 | +25.2% | +14.1% to +41.8% | 4 | 0 | +8.2% | 4 |
| latest print Q2 2022 (2022-07-29 to 2022-10-21) | 13 | +23.5% | +11.6% to +32.4% | 1 | 0 | +15.3% | 1 |
| latest print Q3 2022 (2022-10-28 to 2022-12-30) | 10 | +3.0% | -2.2% to +16.7% | 0 | 0 | +2.5% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -5.1% to +33.0%
1y range -4.8 46.8 excess 2y -56.8 23.2
drawdown -33.4 -27.2

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-29) | 52 | -5.7% | -21.1% to +20.5% | 0 | 0 | -16.0% | 0 |
| FY22E €10 (2023-01-06 to 2023-02-17) | 7 | -2.4% | -6.0% to +1.6% | 0 | 0 | -9.2% | 0 |
| FY23E €13.6 (2023-02-21 to 2023-12-29) | 45 | -6.9% | -21.1% to +20.5% | 0 | 0 | -16.7% | 0 |
| latest print Q3 2022 (2023-01-06 to 2023-02-17) | 7 | -2.4% | -6.0% to +1.6% | 0 | 0 | -9.2% | 0 |
| latest print Q4 2022 (2023-02-21 to 2023-04-28) | 10 | -6.4% | -15.1% to +0.5% | 0 | 0 | -14.2% | 0 |
| latest print Q1 2023 (2023-05-03 to 2023-07-21) | 12 | -15.2% | -21.1% to -8.0% | 0 | 0 | -21.3% | 0 |
| latest print Q2 2023 (2023-07-28 to 2023-10-20) | 13 | -5.7% | -18.4% to +2.3% | 0 | 0 | -18.1% | 0 |
| latest print Q3 2023 (2023-10-27 to 2023-12-29) | 10 | +14.2% | +9.6% to +20.5% | 0 | 0 | -7.7% | 0 |
3y (51 dates with one): 0 of 52 cleared, 0 beat SPY; range -22.6% to +14.7%
1y range -11.0 17.8 excess 2y -68.5 -34.6
drawdown -39.1 -32.9

### 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-12-20) | 51 | -12.4% | -21.2% to +13.6% | 0 | 0 | -14.5% | 0 |
| FY23E €13.6 (2024-01-05 to 2024-02-16) | 7 | +10.2% | -0.2% to +13.6% | 0 | 0 | -12.4% | 0 |
| FY24E €13.5 (2024-02-23 to 2024-12-20) | 44 | -14.6% | -21.2% to -4.0% | 0 | 0 | -14.9% | 0 |
| latest print Q3 2023 (2024-01-05 to 2024-02-16) | 7 | +10.2% | -0.2% to +13.6% | 0 | 0 | -12.4% | 0 |
| latest print Q4 2023 (2024-02-23 to 2024-04-26) | 10 | -11.8% | -17.7% to -5.3% | 0 | 0 | -25.9% | 0 |
| latest print Q1 2024 (2024-05-03 to 2024-07-26) | 13 | -15.0% | -20.8% to -9.7% | 0 | 0 | -16.9% | 0 |
| latest print Q2 2024 (2024-07-30 to 2024-10-25) | 13 | -12.2% | -18.0% to -4.0% | 0 | 0 | -10.3% | 0 |
| latest print Q3 2024 (2024-10-29 to 2024-12-20) | 8 | -13.1% | -21.2% to -5.7% | 0 | 0 | -6.3% | 0 |
3y: none yet
1y range -29.0 22.5 excess 2y -59.5 -31.1
drawdown -42.0 -29.3

landing {'XBULL': 6, 'BULL': 1, 'BASE': 23, 'BEAR': 125}

# MBG 2008-2026: across all years (HINDSIGHT)

**Hindsight only,** written after the last range was scored; nothing here feeds a fact, a rule or a model of any ticker. 988 weekly models from 2008-01-04 to 2026-12-18; 884 have a two-year result, to 2024-12-20. Three weekly
dates were refused and have no model: **2014-02-07, 2014-02-14 and 2014-02-21** (GATE.md: no permitted source prints the 2013 earnings per share before the fact sheet of 2014-02-21). Tables:
`python3 retro/tools/all_years_summary.py MBG --tables`; `--check` proves that they still match the archive.

1. **The class carried no useful information over the whole period.** The call check held on 324 of 884 dates (37%). CHEAP was right on 39% of its dates, against 42% if every date had been called CHEAP. RICH was right on 34%, against 58%.
   RICH dates returned more in the median (+26.1%) than CHEAP ones (+11.0%).
2. **The reason is the cycle in the EPS.** The rule sets the price against the last full year. CHEAP dates that used the highest EPS of the ten years returned +8.9% in the median and beat SPY on 27% of 461 dates; CHEAP dates on a lower EPS
   returned +29.4% and beat it on 58% of 226. RICH on the highest EPS was right on all 13 dates; RICH on a lower one on 29 of 110. The same split shows in both turns: 2018 and 2023-2024 at the peak, 2020-2021 after the trough.
3. **The entry price ranked the returns best** (-0.63), with the right sign in all 17 scored years. The P/E percentile (-0.29), the EPP gap (-0.27) and Ratio B (-0.17) also have the right sign within every year, because within a year they
   mostly restate the price. The adjusted gap, which sets the class, is at -0.01.
4. **The signal score points the wrong way** (-0.27; wrong within 14 of 17 years). Unit sales, revenue and margins against the year before mark where the cycle stands, not where it goes.
5. **Years decide more than labels.** 2009, 2012, 2013, 2019 and 2020 returned +60% to +93% over two years in the median; 2008, 2015, 2017, 2018, 2023 and 2024 lost money. CHEAP covers most dates of both groups.
6. **The panic floor worked only in a crash.** Below the EPP floor 187 of 400 dates beat SPY (47%), above it 167 of 484 (35%). In 2012, 2013 and 2020 every such date beat SPY; in 2018, 2023 and 2024 none of 120 did, because the floor
   itself stood on peak earnings.
7. **Limits.** One stock and three or four cycles; weekly dates overlap; euro returns are set against SPY in dollars. EPS changes basis at the truck spin-off, and 2003, 2008, 2009 and 2019 are excluded. The last 104 dates have no
   two-year result: over one year, CHEAP 29 dates +5.0% in the median, FAIR 15 dates -21.4%, RICH 8 dates -16.2%. The series ends RICH, tier AVOID, at €36.87.

**Hypothesis to test on other cyclicals, not a rule:** split CHEAP and RICH by whether the EPS in use is the highest of its ten years. Here that split separated the good calls from the bad ones better than the class did.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 687 | 265 (39%) | 42% | +11.0% | -17.2 | 37% |
| FAIR | 74 | 17 (23%) | 19% | -3.2% | -28.5 | 31% |
| RICH | 123 | 42 (34%) | 58% | +26.1% | +14.5 | 61% |
| All | 884 | 324 (37%) |  | +11.5% | -13.1 | 40% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 20.24-59.17 | 34/2/16 | -1.6% | +10.6 | 13 | 49 of 52 |
| 2009 | 18.01-37.42 | 53/0/0 | +85.0% | +35.6 | 31 | 33 of 53 |
| 2010 | 30.66-54.87 | 52/0/0 | +3.0% | -26.1 | 11 | 14 of 52 |
| 2011 | 29.79-56.51 | 52/0/0 | +11.0% | -18.3 | 22 | 22 of 52 |
| 2012 | 34.03-47.78 | 52/0/0 | +74.3% | +30.5 | 52 | 52 of 52 |
| 2013 | 38.84-63.15 | 53/0/0 | +71.4% | +38.1 | 47 | 52 of 53 |
| 2014 | 56.01-71.14 | 49/0/0 | +6.3% | -5.9 | 1 | 8 of 49 |
| 2015 | 64.58-93.10 | 10/33/10 | -11.5% | -32.2 | 0 | 11 of 53 |
| 2016 | 54.15-71.03 | 51/1/0 | +9.8% | -27.8 | 0 | 0 of 52 |
| 2017 | 59.80-73.25 | 43/9/0 | -16.8% | -39.9 | 0 | 0 of 52 |
| 2018 | 45.91-75.01 | 48/1/3 | -26.6% | -45.2 | 2 | 5 of 52 |
| 2019 | 40.72-59.31 | 15/22/15 | +60.2% | +10.7 | 47 | 23 of 52 |
| 2020 | 22.67-58.67 | 28/5/20 | +92.6% | +58.3 | 53 | 28 of 53 |
| 2021 | 56.26-89.79 | 0/0/52 | +26.5% | +24.8 | 17 | 6 of 52 |
| 2022 | 52.35-75.59 | 44/1/7 | +20.8% | -14.9 | 12 | 21 of 52 |
| 2023 | 56.21-76.10 | 52/0/0 | -5.8% | -54.3 | 0 | 0 of 52 |
| 2024 | 52.27-75.37 | 51/0/0 | -12.4% | -49.8 | 0 | 0 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 603 | +14.4% | -18.2 | 39% |
| tier ACCUMULATE | 116 | +4.8% | -8.1 | 36% |
| tier WATCHLIST | 65 | -1.5% | -14.8 | 35% |
| tier AVOID | 100 | +17.0% | +4.3 | 53% |
| price below the EPP floor | 400 | +18.2% | -8.5 | 47% |
| price above the EPP floor | 484 | +6.0% | -15.9 | 35% |
| CHEAP on the highest EPS of the history | 461 | +8.9% | -25.2 | 27% |
| CHEAP on a lower EPS | 226 | +29.4% | +15.2 | 58% |
| label holds in every robustness variant | 591 | +14.6% | -12.5 | 45% |
| label changes in some variant | 293 | +3.5% | -14.1 | 31% |
