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
