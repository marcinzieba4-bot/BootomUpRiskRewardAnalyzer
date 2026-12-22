# NOV (Novo Nordisk A/S) 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed (retro/README.md,
"NOV"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed `retro/facts/NOV.json`,
`retro/build_nov.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate"). Outcomes come from
`retro/generators/nov/outcome_nov.py` (Yahoo's rows with no volume dropped); tables from `retro/generators/nov/findings_tables.py 2008,2009`.
Returns are in kroner with dividends; the benchmark is SPY in dollars, so the excess mixes in the currency (the BMW and IBE question).

## What happened

The B shares (as traded) went from DKK 308 in January 2008 to 242.5 on 2009-04-03 (the lowest weekly date, the day after the FDA advisory
committee on liraglutide) and 331 at the end of 2009. Over two years the 52 dates of 2008 returned +11.4% to +131.3% and the 53 of 2009 +67.8% to +179.8%. All 105 beat SPY
and 94 cleared the 15%/yr hurdle. Calls held on 64 of 105: every CHEAP (64 of 64), no RICH (0 of 22) and no FAIR (0 of 19).

## Observations (hypotheses)

1. **CHEAP held on all 64 dates, but so would any buy.** With every date beating SPY, the series cannot tell skill from a rising stock. The
   ordering is the evidence: median two-year return +96.8% for 2008's CHEAP dates, +59.8% to +68.1% for its FAIR ones, +15.2% to +66.0% for its RICH ones.
2. **RICH on 22 dates of January to August 2008 was wrong on both tests.** All beat SPY and 11 cleared the hurdle; but the average
   price in months 12-24 was within 10% of the start for 20 of the 22, so the multiple fell while EPS grew, and the endpoint came from the later rise. Hypothesis: the
   valuation factor and kroner growth signals penalize a steady compounder in a weak-dollar year.
3. **The four AVOID dates of January 2008 rest on stale EPS.** They priced the stock at about 30x FY2006's 10.00 while the year just ended earned
   13.39. An EPS derived from the outlook would have moved some of them. They had the lowest returns (+11.4% to +20.7%) all the same.
4. **Currency drives the signals.** Sales growth in kroner scored BEAR on Q4 2007 while the outlook guided 10% in local currencies; the 2009
   signals rose with the dollar. Whether local-currency quarter growth reads a European exporter better is worth testing elsewhere.
5. **The scenario band was too low.** At two years 63 dates landed nearest BULL and 42 nearest XBULL, none nearest BASE or BEAR. BASE (the sales
   outlook plus buyback) holds no margin gain, and the operating margin rose by several points in these two years.
6. **FAIR in November and December 2009** (0 of 8 held, +87.7% to +104.7%) followed the Q3 2009 print's slower growth at 21-22x earnings.

No profile named NOV exists in today's `data/business_profiles.json`, so no profile drift is recorded.

## Tables


### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-01-25) | 4 | +15.2% | +11.4% to +20.7% | 0 | 4 | -0.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2008-02-01 to 2008-05-09) | 9 | +39.9% | +21.8% to +46.6% | 6 | 9 | +1.1% | 0 |
| class RICH, legacy tier WATCHLIST (2008-02-15 to 2008-05-16) | 7 | +23.8% | +17.7% to +47.1% | 3 | 7 | -6.4% | 0 |
| class FAIR, legacy tier ACCUMULATE (2008-05-23 to 2008-10-31) | 5 | +59.8% | +45.0% to +85.1% | 5 | 5 | +12.5% | 0 |
| class FAIR, legacy tier BUY (2008-06-13 to 2008-11-07) | 6 | +68.1% | +62.4% to +86.3% | 6 | 6 | +25.0% | 0 |
| class CHEAP, legacy tier BUY (2008-07-18 to 2008-12-23) | 19 | +96.8% | +72.3% to +131.3% | 19 | 19 | +50.7% | 19 |
| class RICH, legacy tier BUY (2008-08-08 to 2008-08-15) | 2 | +66.0% | +65.8% to +66.0% | 2 | 2 | +27.3% | 0 |
| FY07E DKK 9.99 (2008-01-04 to 2008-01-25) | 4 | +15.2% | +11.4% to +20.7% | 0 | 4 | -0.8% | 0 |
| FY08E DKK 13.4 (2008-02-01 to 2008-12-23) | 48 | +66.0% | +17.7% to +131.3% | 41 | 48 | +25.2% | 19 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | +15.2% | +11.4% to +20.7% | 0 | 4 | -0.8% | 0 |
| latest print Q4 2007 (2008-02-01 to 2008-04-25) | 13 | +29.5% | +17.7% to +42.8% | 6 | 13 | -1.3% | 0 |
| latest print Q1 2008 (2008-05-02 to 2008-08-01) | 14 | +64.0% | +43.1% to +78.4% | 14 | 14 | +18.4% | 2 |
| latest print Q2 2008 (2008-08-08 to 2008-10-24) | 12 | +91.8% | +65.8% to +115.0% | 12 | 12 | +47.9% | 10 |
| latest print Q3 2008 (2008-10-31 to 2008-12-23) | 9 | +99.8% | +85.1% to +131.3% | 9 | 9 | +58.2% | 7 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +86.2% to +139.5%
1y range -24.7 27.2 excess 2y 25.5 107.0
drawdown -33.4 -25.7

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-11-06) | 45 | +126.3% | +67.8% to +179.8% | 45 | 45 | +96.5% | 45 |
| class FAIR, legacy tier BUY (2009-11-13 to 2009-12-30) | 8 | +92.9% | +87.7% to +104.7% | 8 | 8 | +85.6% | 0 |
| FY08E DKK 13.4 (2009-01-02 to 2009-01-23) | 4 | +126.3% | +112.2% to +128.6% | 4 | 4 | +72.3% | 4 |
| FY09E DKK 15.5 (2009-01-30 to 2009-12-30) | 49 | +112.2% | +67.8% to +179.8% | 49 | 49 | +93.4% | 41 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +126.3% | +112.2% to +128.6% | 4 | 4 | +72.3% | 4 |
| latest print Q4 2008 (2009-01-30 to 2009-04-24) | 13 | +154.1% | +103.1% to +179.8% | 13 | 13 | +101.5% | 13 |
| latest print Q1 2009 (2009-05-01 to 2009-07-31) | 14 | +136.8% | +112.2% to +151.3% | 14 | 14 | +107.4% | 14 |
| latest print Q2 2009 (2009-08-07 to 2009-10-23) | 12 | +76.5% | +67.8% to +86.2% | 12 | 12 | +91.7% | 12 |
| latest print Q3 2009 (2009-10-30 to 2009-12-30) | 10 | +92.9% | +87.7% to +104.7% | 10 | 10 | +86.7% | 2 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +118.7% to +257.3%
1y range 17.1 92.3 excess 2y 44.6 116.5
drawdown -25.7 -9.6

# NOV 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models of 2010-2013 were built, checked, firewalled, documented (retro/README.md, "NOV
2010-2013"), committed and pushed. The same limits hold: hypotheses only, never inputs to a fact sheet, a builder, the engine or a rule of any
ticker. Tables from `retro/generators/nov/findings_tables.py 2010,2011,2012,2013`; returns in kroner with dividends, SPY in dollars.

## What happened

The B shares went from DKK 340 (2010-01-08) to 994 (2013-12-30), as traded, with EPS up from 15.54 to 38.85. Two-year total returns ran from +34.3% to
+122.3% (median +64.8%). All 209 dates cleared the 15%/yr hurdle and 189 beat SPY; the 20 that did not lie between 2012-05-16 and
2013-02-08, before the fall of 11 February 2013. Calls held on 3 of 209: the 3 CHEAP dates; none of the 199 RICH and none of the 7 FAIR.

## Observations (hypotheses)

1. **RICH was wrong 199 times out of 199.** It is the clearest failure of the series. The price was high against its own history on last year's EPS, and
   EPS then grew 38%, 22% and 30% in 2010-2012. At two years 208 of 209 dates landed nearest XBULL, one nearest BULL. As the dates overlap, this is one long
   episode, not 199 independent errors.
2. **Stale EPS is the prime suspect, and it was the largest call before any outcome was seen.** Without an EPS guide the current P/E uses last year's EPS while
   the window's past years use their own. To test elsewhere: for a company that guides operating profit, financial items and tax, does an EPS built
   from them classify better? It would have moved 84 dates toward CHEAP or FAIR here. One ticker with one outcome cannot justify the change.
3. **The tier ordered returns inside each year although the class did not.** Median two-year return, BUY / ACCUMULATE / WATCHLIST / AVOID: (RICH dates only)
   2010 +103 / +100 / +94 / +80%; 2011 +81 / +79 / +61 / +53%; 2013 +114 / +105 / +101 / +46%; 2012 is AVOID on 51 of 52. Some groups hold one or two dates. Pullbacks in a compounder labelled RICH
   were the better entries. The level was wrong, the ranking was useful.
4. **BASE has no margin term.** The operating margin went from 29.2% (2009) to 37.8% (2012), and buybacks took 2% of the shares a year. BASE stayed at
   9.6-14.4%, BULL at 16.5-21.0%. A company whose profit grows faster than its sales is read as growing only with sales.
5. **The weakest entries were the ones before the regulator's letter.** The six dates of
   2013-01-04 to 2013-02-08 returned +34.3% to +48.2%; those after the fall of 11 February +53.4% on 2013-02-15, rising past +100% by 2013-03-27. The model
   has no field for a pending approval.
6. **The earlier hypotheses, checked on new dates.** RICH penalizing a steady compounder (2008-2009, no. 2) is repeated, far more strongly.
   CHEAP held again, on 3 dates only. The scenario band was too low again (no. 5).

## Tables

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-01-22) | 3 | +105.1% | +102.2% to +105.2% | 3 | 3 | +81.8% | 3 |
| class RICH, legacy tier ACCUMULATE (2010-01-29 to 2010-03-05) | 4 | +100.9% | +86.4% to +101.0% | 4 | 4 | +61.7% | 0 |
| class RICH, legacy tier BUY (2010-02-03 to 2010-02-26) | 2 | +110.2% | +96.6% to +110.2% | 2 | 2 | +63.5% | 0 |
| class RICH, legacy tier WATCHLIST (2010-03-12 to 2010-04-09) | 4 | +94.6% | +86.2% to +100.9% | 4 | 4 | +50.4% | 0 |
| class RICH, legacy tier AVOID (2010-03-26 to 2010-12-30) | 39 | +79.9% | +48.5% to +96.5% | 39 | 39 | +43.0% | 0 |
| FY09E DKK 15.5 (2010-01-08 to 2010-01-29) | 4 | +105.1% | +86.4% to +105.2% | 4 | 4 | +81.8% | 3 |
| FY10E DKK 17.8 (2010-02-03 to 2010-12-30) | 48 | +84.5% | +48.5% to +110.2% | 48 | 48 | +43.8% | 0 |
| latest print Q3 2009 (2010-01-08 to 2010-01-29) | 4 | +105.1% | +86.4% to +105.2% | 4 | 4 | +81.8% | 3 |
| latest print Q4 2009 (2010-02-03 to 2010-04-23) | 12 | +96.6% | +86.2% to +110.2% | 12 | 12 | +55.5% | 0 |
| latest print Q1 2010 (2010-04-28 to 2010-07-30) | 14 | +84.1% | +62.9% to +96.5% | 14 | 14 | +41.1% | 0 |
| latest print Q2 2010 (2010-08-06 to 2010-10-22) | 12 | +85.1% | +69.3% to +95.5% | 12 | 12 | +44.7% | 0 |
| latest print Q3 2010 (2010-10-28 to 2010-12-30) | 10 | +63.0% | +48.5% to +72.3% | 10 | 10 | +43.2% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +60.3% to +200.8%
1y range 0.9 94.6 excess 2y 30.3 89.5
drawdown -25.5 -25.5

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-12-30) | 32 | +53.6% | +43.9% to +66.4% | 32 | 32 | +42.8% | 0 |
| class FAIR, legacy tier WATCHLIST (2011-02-03 to 2011-02-03) | 1 | +75.5% | +75.5% to +75.5% | 1 | 1 | +45.2% | 0 |
| class RICH, legacy tier WATCHLIST (2011-06-17 to 2011-11-25) | 7 | +61.2% | +43.2% to +73.5% | 7 | 7 | +57.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2011-08-05 to 2011-09-30) | 6 | +80.7% | +71.3% to +82.6% | 6 | 6 | +70.6% | 0 |
| class RICH, legacy tier BUY (2011-08-26 to 2011-10-21) | 6 | +81.8% | +78.1% to +94.4% | 6 | 6 | +78.0% | 0 |
| FY10E DKK 17.8 (2011-01-07 to 2011-01-28) | 4 | +65.6% | +48.3% to +66.4% | 4 | 4 | +40.1% | 0 |
| FY11E DKK 24.6 (2011-02-03 to 2011-12-30) | 48 | +57.0% | +43.2% to +94.4% | 48 | 48 | +48.3% | 0 |
| latest print Q3 2010 (2011-01-07 to 2011-01-28) | 4 | +65.6% | +48.3% to +66.4% | 4 | 4 | +40.1% | 0 |
| latest print Q4 2010 (2011-02-03 to 2011-04-20) | 12 | +50.4% | +43.9% to +75.5% | 12 | 12 | +37.9% | 0 |
| latest print Q1 2011 (2011-04-29 to 2011-07-29) | 14 | +51.1% | +43.2% to +60.8% | 14 | 14 | +44.3% | 0 |
| latest print Q2 2011 (2011-08-05 to 2011-10-21) | 12 | +80.7% | +71.3% to +94.4% | 12 | 12 | +74.3% | 0 |
| latest print Q3 2011 (2011-10-28 to 2011-12-30) | 10 | +61.2% | +55.5% to +73.5% | 10 | 10 | +53.5% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +64.3% to +167.2%
1y range 5.5 83.8 excess 2y 3.6 55.5
drawdown -25.5 -20.2

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-01-06 to 2012-12-28) | 51 | +52.2% | +35.3% to +66.2% | 51 | 33 | +24.9% | 0 |
| class RICH, legacy tier WATCHLIST (2012-02-03 to 2012-02-03) | 1 | +56.1% | +56.1% to +56.1% | 1 | 1 | +31.9% | 0 |
| FY11E DKK 24.6 (2012-01-06 to 2012-01-27) | 4 | +60.3% | +54.7% to +60.8% | 4 | 4 | +42.0% | 0 |
| FY12E DKK 30 (2012-02-03 to 2012-12-28) | 48 | +50.8% | +35.3% to +66.2% | 48 | 30 | +24.9% | 0 |
| latest print Q3 2011 (2012-01-06 to 2012-01-27) | 4 | +60.3% | +54.7% to +60.8% | 4 | 4 | +42.0% | 0 |
| latest print Q4 2011 (2012-02-03 to 2012-04-20) | 12 | +58.2% | +42.7% to +66.2% | 12 | 12 | +23.5% | 0 |
| latest print Q1 2012 (2012-04-27 to 2012-08-03) | 15 | +46.1% | +37.8% to +59.5% | 15 | 7 | +23.0% | 0 |
| latest print Q2 2012 (2012-08-10 to 2012-10-26) | 12 | +44.3% | +35.3% to +60.8% | 12 | 7 | +22.9% | 0 |
| latest print Q3 2012 (2012-11-01 to 2012-12-28) | 9 | +50.0% | +44.6% to +55.7% | 9 | 4 | +33.8% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +92.1% to +157.7%
1y range -1.3 54.8 excess 2y -7.7 28.1
drawdown -20.2 -20.2

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-03-01) | 7 | +45.8% | +34.3% to +62.6% | 7 | 5 | +28.5% | 0 |
| class RICH, legacy tier WATCHLIST (2013-02-15 to 2013-12-30) | 19 | +101.1% | +53.4% to +110.7% | 19 | 19 | +61.6% | 0 |
| class FAIR, legacy tier ACCUMULATE (2013-03-22 to 2013-04-05) | 2 | +106.7% | +90.2% to +106.7% | 2 | 2 | +43.9% | 0 |
| class FAIR, legacy tier WATCHLIST (2013-03-27 to 2013-04-19) | 3 | +103.7% | +100.6% to +111.1% | 3 | 3 | +42.4% | 0 |
| class RICH, legacy tier ACCUMULATE (2013-05-31 to 2013-12-13) | 20 | +105.8% | +95.6% to +122.3% | 20 | 20 | +76.9% | 0 |
| class FAIR, legacy tier BUY (2013-06-21 to 2013-06-21) | 1 | +112.8% | +112.8% to +112.8% | 1 | 1 | +69.8% | 0 |
| class RICH, legacy tier BUY (2013-06-28 to 2013-06-28) | 1 | +113.9% | +113.9% to +113.9% | 1 | 1 | +67.7% | 0 |
| FY12E DKK 30 (2013-01-04 to 2013-01-25) | 4 | +47.7% | +42.8% to +48.2% | 4 | 3 | +29.7% | 0 |
| FY13E DKK 38.9 (2013-02-01 to 2013-12-30) | 49 | +103.5% | +34.3% to +122.3% | 49 | 48 | +64.2% | 0 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +47.7% | +42.8% to +48.2% | 4 | 3 | +29.7% | 0 |
| latest print Q4 2012 (2013-02-01 to 2013-04-25) | 13 | +73.1% | +34.3% to +111.1% | 13 | 12 | +35.0% | 0 |
| latest print Q1 2013 (2013-05-02 to 2013-08-02) | 14 | +110.5% | +89.7% to +122.3% | 14 | 14 | +61.6% | 0 |
| latest print Q2 2013 (2013-08-09 to 2013-10-25) | 12 | +101.7% | +95.1% to +106.8% | 12 | 12 | +76.5% | 0 |
| latest print Q3 2013 (2013-11-01 to 2013-12-30) | 10 | +104.5% | +97.4% to +108.4% | 10 | 10 | +82.2% | 0 |
3y (53 dates with one): 42 of 53 cleared, 51 beat SPY; range +26.6% to +114.1%
1y range 5.2 56.4 excess 2y -5.8 92.2
drawdown -20.2 -13.0

# NOV 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight**, written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "NOV
2014-2017"). These are hypotheses for the live model; none may feed the fact sheet, the builder, the engine or any rule. Outcomes and tables as above
(`findings_tables.py 2014,2015,2016,2017`); returns are in kroner with dividends against SPY in dollars. Prices are as traded, on the DKK 0.20 share.

## What happened

On the weekly dates the B shares rose from DKK 204.90 (2014-01-03) to a high of 401.30 (2015-07-17), stood at 225.50 on 2016-11-25 and ended 2017 at 334.50. Calls held on 155 of
209: 116 of 157 RICH, 38 of 50 CHEAP, 1 of 2 FAIR. 79 dates beat SPY over two years and 49 cleared the 15%/yr hurdle.

| Class | Dates | Held | Median 2-yr return | Median excess over SPY | Cleared the hurdle | Beat SPY |
|---|---|---|---|---|---|---|
| RICH | 157 | 116 | -6.0% | -30.6pp | 32 | 41 |
| CHEAP | 50 | 38 | +28.1% | +3.6pp | 17 | 38 |
| FAIR | 2 | 1 | +16.9% | -2.9pp | 0 | 0 |

## Observations (hypotheses)

1. **The first range where the classes separate.** In 2010-2013 RICH was mostly wrong; here RICH held on all 94 dates of 2015 and 2016 and CHEAP
   returned about 34pp more over two years than RICH. The price then stood far above its own range (27.7-39.9x in 2015 against medians near 20.5x), not a few points.
   Hypothesis: a RICH call on a compounder needs a wide margin over its history before it says anything.
2. **RICH was right only once growth faded.** It failed on every date of 2014 to 2014-09-19 (medians +55% to +78% by tier outside AVOID) and held from 2014-09-26 on. The
   multiple was similar on both sides; what changed later was the outlook (8-11% for 2014, -1% to 4% for 2017). The class could not date the turn.
3. **CHEAP waited for the fall.** The class turned on 2016-10-28, the day of the cut outlook, after about two fifths had gone from the 2015 high. Its 12 misses all
   returned +13% to +32% and missed SPY by at most 9pp: a strong benchmark, not a loss.
4. **Tier BUY with class RICH was a warning in 2016.** The 11 such dates before the October 2016 fall (2016-08-12 to 2016-10-21) returned +3.4% to +15.4%, a median 29pp behind
   SPY; the 40 CHEAP and BUY dates of 2017 returned +13.4% to +52.2%. Hypothesis: when ratio B says BUY and the composite gap says RICH, trust the class.
5. **AVOID was the best tier signal.** Its 95 dates returned a median -11.2%, 12 of them beat SPY. BUY's 74 returned +24.3%. ACCUMULATE and WATCHLIST look better
   than BUY (+57.3%, +41.2%) only because they fall mostly in early 2014, before the last leg up.
6. **BULL and XBULL were out of reach from 2016.** They extrapolate the decade's EPS CAGR (21-23%) and best two years (29.8%). All 52 dates of 2017 and 48 of 52 in 2016 landed nearest BASE,
   which carries the outlook. In 2014, 29 of 52 landed nearest XBULL, through the multiple.
7. **The NNIT adjustment did not matter for the calls** (3 classes, all in February 2016).

No profile named NOV exists in today's `data/business_profiles.json`, so no profile drift is recorded.

## Tables

### 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2014-01-03 to 2014-08-15) | 18 | +55.0% | +32.0% to +99.8% | 17 | 18 | +52.8% | 0 |
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-23) | 26 | +11.2% | -10.8% to +84.1% | 7 | 12 | +33.4% | 14 |
| class RICH, legacy tier BUY (2014-01-31 to 2014-01-31) | 1 | +77.8% | +77.8% to +77.8% | 1 | 1 | +68.1% | 0 |
| class RICH, legacy tier ACCUMULATE (2014-02-07 to 2014-05-28) | 7 | +59.5% | +44.8% to +65.0% | 7 | 7 | +59.4% | 0 |
| FY13E DKK 7.77 (2014-01-03 to 2014-01-24) | 4 | +84.1% | +76.5% to +99.8% | 4 | 4 | +74.4% | 0 |
| FY14E DKK 9.35 (2014-01-31 to 2014-12-23) | 48 | +42.1% | -10.8% to +77.8% | 28 | 34 | +46.9% | 14 |
| latest print Q3 2013 (2014-01-03 to 2014-01-24) | 4 | +84.1% | +76.5% to +99.8% | 4 | 4 | +74.4% | 0 |
| latest print Q4 2013 (2014-01-31 to 2014-04-25) | 13 | +55.5% | +38.5% to +77.8% | 13 | 13 | +55.1% | 0 |
| latest print Q1 2014 (2014-05-02 to 2014-08-01) | 14 | +55.0% | +39.1% to +65.0% | 14 | 14 | +50.3% | 0 |
| latest print Q2 2014 (2014-08-08 to 2014-10-24) | 12 | +14.7% | +1.7% to +34.2% | 1 | 7 | +37.5% | 5 |
| latest print Q3 2014 (2014-10-31 to 2014-12-23) | 9 | -6.3% | -10.8% to +3.3% | 0 | 0 | +25.5% | 9 |
3y (52 dates with one): 0 of 52 cleared, 2 beat SPY; range -0.4% to +37.2%
1y range 21.4 72.1 excess 2y -21.3 83.9
drawdown -46.3 -15.8

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-30) | 53 | -16.1% | -33.1% to +3.8% | 0 | 0 | -26.6% | 53 |
| FY14E DKK 9.35 (2015-01-02 to 2015-01-23) | 4 | -0.1% | -11.9% to +3.8% | 0 | 0 | +19.1% | 4 |
| FY15E DKK 10.1 (2015-01-30 to 2015-12-30) | 49 | -17.3% | -33.1% to -6.9% | 0 | 0 | -26.8% | 49 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | -0.1% | -11.9% to +3.8% | 0 | 0 | +19.1% | 4 |
| latest print Q4 2014 (2015-01-30 to 2015-04-24) | 13 | -26.1% | -33.1% to -10.2% | 0 | 0 | -10.6% | 13 |
| latest print Q1 2015 (2015-04-30 to 2015-07-31) | 14 | -21.9% | -30.0% to -16.0% | 0 | 0 | -26.0% | 14 |
| latest print Q2 2015 (2015-08-07 to 2015-10-23) | 12 | -13.2% | -28.7% to -8.0% | 0 | 0 | -28.6% | 12 |
| latest print Q3 2015 (2015-10-30 to 2015-12-30) | 10 | -10.5% | -12.6% to -6.9% | 0 | 0 | -29.0% | 10 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -20.4% to +35.1%
1y range -39.1 53.7 excess 2y -52.2 -9.3
drawdown -46.3 -45.4

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-07-29) | 16 | -12.1% | -20.5% to -2.2% | 0 | 0 | -18.5% | 16 |
| class RICH, legacy tier ACCUMULATE (2016-02-04 to 2016-08-05) | 3 | -3.8% | -10.4% to +1.8% | 0 | 0 | -9.6% | 3 |
| class FAIR, legacy tier ACCUMULATE (2016-02-12 to 2016-02-12) | 1 | +0.6% | +0.6% to +0.6% | 0 | 0 | -9.5% | 0 |
| class RICH, legacy tier WATCHLIST (2016-02-19 to 2016-07-01) | 11 | -11.6% | -17.4% to -3.0% | 0 | 0 | -16.0% | 11 |
| class RICH, legacy tier BUY (2016-08-12 to 2016-10-21) | 11 | +6.8% | +3.4% to +15.4% | 0 | 0 | +5.3% | 11 |
| class CHEAP, legacy tier BUY (2016-10-28 to 2016-12-30) | 10 | +31.6% | +22.2% to +38.6% | 4 | 8 | +30.5% | 8 |
| FY15E DKK 10.1 (2016-01-08 to 2016-01-29) | 4 | -2.6% | -6.3% to -2.2% | 0 | 0 | -23.9% | 4 |
| FY16E DKK 12.6 (2016-02-04 to 2016-12-30) | 48 | -3.0% | -20.5% to +38.6% | 4 | 8 | -9.6% | 45 |
| latest print Q3 2015 (2016-01-08 to 2016-01-29) | 4 | -2.6% | -6.3% to -2.2% | 0 | 0 | -23.9% | 4 |
| latest print Q4 2015 (2016-02-04 to 2016-04-21) | 12 | -12.4% | -20.5% to +0.6% | 0 | 0 | -17.8% | 11 |
| latest print Q1 2016 (2016-04-29 to 2016-07-29) | 14 | -10.7% | -17.4% to -8.3% | 0 | 0 | -16.2% | 14 |
| latest print Q2 2016 (2016-08-05 to 2016-10-21) | 12 | +6.8% | +1.8% to +15.4% | 0 | 0 | +5.3% | 12 |
| latest print Q3 2016 (2016-10-28 to 2016-12-30) | 10 | +31.6% | +22.2% to +38.6% | 4 | 8 | +30.5% | 8 |
3y (52 dates with one): 10 of 52 cleared, 10 beat SPY; range -13.7% to +80.6%
1y range -35.4 47.8 excess 2y -56.7 15.3
drawdown -43.0 -22.2

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2017-01-06 to 2017-10-13) | 40 | +28.1% | +13.4% to +52.2% | 13 | 30 | +15.2% | 30 |
| class FAIR, legacy tier BUY (2017-10-06 to 2017-10-06) | 1 | +16.9% | +16.9% to +16.9% | 0 | 0 | +3.4% | 1 |
| class RICH, legacy tier BUY (2017-10-20 to 2017-12-29) | 11 | +21.6% | +15.0% to +27.4% | 0 | 3 | +2.6% | 8 |
| FY16E DKK 12.6 (2017-01-06 to 2017-01-27) | 4 | +31.8% | +27.7% to +32.9% | 1 | 4 | +21.7% | 4 |
| FY17E DKK 15 (2017-02-03 to 2017-12-29) | 48 | +24.6% | +13.4% to +52.2% | 12 | 29 | +10.3% | 35 |
| latest print Q3 2016 (2017-01-06 to 2017-01-27) | 4 | +31.8% | +27.7% to +32.9% | 1 | 4 | +21.7% | 4 |
| latest print Q4 2016 (2017-02-03 to 2017-04-28) | 13 | +40.3% | +29.3% to +52.2% | 12 | 13 | +24.6% | 13 |
| latest print Q1 2017 (2017-05-04 to 2017-08-04) | 14 | +22.6% | +13.4% to +30.0% | 0 | 6 | +12.6% | 6 |
| latest print Q2 2017 (2017-08-10 to 2017-10-27) | 12 | +23.2% | +15.0% to +28.2% | 0 | 7 | +6.6% | 10 |
| latest print Q3 2017 (2017-11-02 to 2017-12-29) | 9 | +21.8% | +17.9% to +27.4% | 0 | 3 | +2.8% | 6 |
3y (52 dates with one): 36 of 52 cleared, 43 beat SPY; range +34.3% to +89.0%
1y range -11.1 43.5 excess 2y -8.8 28.4
drawdown -24.1 -24.1

# NOV 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight**, written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "NOV
2018-2021"). These are hypotheses for the live model; none may feed the fact sheet, the builder, the engine or any rule. Outcomes and tables as above
(`findings_tables.py 2018,2019,2020,2021`); returns are in kroner with dividends against SPY in dollars. Prices are as traded, on the DKK 0.20 share.

## What happened

On the weekly dates the B shares fell from DKK 338.35 (2018-01-05) to 273.35 (2018-10-12), then rose to 453.80 (2020-10-09) and 764.90 (2021-12-17). Over two years
every date made money (+18.0% to +160.9%); 202 of 209 cleared the 15%/yr hurdle and 188 beat SPY. Calls held on 43 of 209.

| Class | Dates | Held | Median 2-yr return | Median excess over SPY | Cleared the hurdle | Beat SPY |
|---|---|---|---|---|---|---|
| RICH | 165 | 1 | +86.3% | +51.3pp | 159 | 157 |
| CHEAP | 43 | 42 | +60.3% | +11.7pp | 42 | 30 |
| FAIR | 1 | 0 | +65.8% | +38.0pp | 1 | 1 |

| Tier | Dates | Median 2-yr return | Median excess over SPY | Beat SPY |
|---|---|---|---|---|
| BUY | 104 | +51.2% | +20.8pp | 84 |
| ACCUMULATE | 19 | +102.8% | +76.5pp | 19 |
| WATCHLIST | 37 | +96.7% | +76.9pp | 36 |
| AVOID | 49 | +95.3% | +92.7pp | 49 |

## Observations (hypotheses)

1. **RICH failed on 164 of 165 dates.** The one that held is 2018-01-05. This is the 2010-2013 pattern again, and the opposite of 2015-2016. What separated the periods was the
   direction of the outlook: raised through 2019-2021, cut through 2016. The class does not read direction; it reads the level of growth against price.
2. **The order of the classes and tiers is reversed.** RICH returned more than CHEAP, and AVOID more than BUY. Part of this is the calendar: BUY falls in 2018-2019, AVOID in 2020-2021, and the
   later dates caught more of the re-rating. It is not evidence that a high multiple is good.
3. **A price above the BULL scenario did not mark a top.** The 24 such dates of 2021 (up to 42.5x) returned +73.0% to +121.6%. In 2015 the same reading (43 dates) mostly preceded losses. Hypothesis: the reading
   says only that a decade of past EPS growth does not support the price; it needs a view on whether growth is speeding up or slowing.
4. **RICH and BUY together was not a warning here.** Its 60 dates returned a median +47.5% and 53 beat SPY; in 2016 the same pair trailed. The 2014-2017 hypothesis ("trust the class") does not carry over.
5. **CHEAP was safe, not best.** All 43 dates gained at least 28.9%. The one miss (2019-03-29) failed the hurdle by a little over 3 points; 13 dates of February to April 2019 trailed SPY, whose own two years from there were strong.
6. **The scenarios were too low from 2020.** 104 of the 105 dates of 2020-2021 landed nearest XBULL, against 42 of 52 nearest BASE in 2018. EPS grew faster than the scenario's inputs and the multiple rose too.
7. **The biggest input call did not matter to the result.** Deriving the current-year EPS would have moved 8 classes toward CHEAP, a small part of the 164 RICH misses.

What to take from it for the live model, as a question to test on other tickers: does adding the direction of the latest outlook change (raised, held or cut) separate the RICH calls that hold (2015-2016) from those that
fail (2010-2013, 2018-2021)? On this one ticker it looks so, but the idea comes from the outcomes, so this series cannot test it.

No profile named NOV exists in today's `data/business_profiles.json`, so no profile drift is recorded.

## Tables

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2018-01-05 to 2018-12-28) | 49 | +44.8% | +18.0% to +61.1% | 43 | 45 | +26.5% | 1 |
| class CHEAP, legacy tier BUY (2018-10-12 to 2018-10-26) | 2 | +76.0% | +65.7% to +76.0% | 2 | 2 | +51.3% | 2 |
| class FAIR, legacy tier BUY (2018-10-19 to 2018-10-19) | 1 | +65.8% | +65.8% to +65.8% | 1 | 1 | +46.8% | 0 |
| FY17E DKK 15 (2018-01-05 to 2018-01-26) | 4 | +22.9% | +18.0% to +25.1% | 0 | 3 | +1.2% | 1 |
| FY18E DKK 15.4 (2018-02-02 to 2018-12-28) | 48 | +47.6% | +22.7% to +76.0% | 46 | 45 | +27.8% | 2 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | +22.9% | +18.0% to +25.1% | 0 | 3 | +1.2% | 1 |
| latest print Q4 2017 (2018-02-02 to 2018-04-26) | 13 | +41.5% | +22.7% to +61.1% | 11 | 13 | +18.4% | 0 |
| latest print Q1 2018 (2018-05-03 to 2018-08-03) | 14 | +49.3% | +34.6% to +55.4% | 14 | 14 | +24.0% | 0 |
| latest print Q2 2018 (2018-08-09 to 2018-10-26) | 12 | +49.8% | +36.7% to +76.0% | 12 | 12 | +34.9% | 2 |
| latest print Q3 2018 (2018-11-02 to 2018-12-28) | 9 | +50.3% | +42.6% to +53.2% | 9 | 6 | +41.5% | 0 |
3y (52 dates with one): 46 of 52 cleared, 41 beat SPY; range +32.6% to +169.2%
1y range -10.6 38.1 excess 2y -4.5 51.3
drawdown -24.1 -18.8

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2019-01-04 to 2019-12-13) | 9 | +89.2% | +42.3% to +106.6% | 9 | 6 | +40.4% | 0 |
| class CHEAP, legacy tier BUY (2019-02-01 to 2019-10-25) | 39 | +59.1% | +28.9% to +95.9% | 38 | 26 | +34.3% | 38 |
| class RICH, legacy tier ACCUMULATE (2019-11-08 to 2019-12-27) | 4 | +94.2% | +77.2% to +94.7% | 4 | 4 | +41.5% | 0 |
| FY18E DKK 15.4 (2019-01-04 to 2019-01-25) | 4 | +44.7% | +42.3% to +53.9% | 4 | 1 | +35.6% | 0 |
| FY19E DKK 15.9 (2019-02-01 to 2019-12-27) | 48 | +76.5% | +28.9% to +106.6% | 47 | 35 | +34.8% | 38 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | +44.7% | +42.3% to +53.9% | 4 | 1 | +35.6% | 0 |
| latest print Q4 2018 (2019-02-01 to 2019-04-26) | 13 | +41.8% | +28.9% to +45.1% | 12 | 0 | +30.2% | 12 |
| latest print Q1 2019 (2019-05-03 to 2019-08-02) | 14 | +60.3% | +51.5% to +82.8% | 14 | 14 | +36.8% | 14 |
| latest print Q2 2019 (2019-08-09 to 2019-10-25) | 12 | +91.9% | +82.0% to +95.9% | 12 | 12 | +38.1% | 12 |
| latest print Q3 2019 (2019-11-01 to 2019-12-27) | 9 | +92.5% | +77.2% to +106.6% | 9 | 9 | +40.9% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +108.1% to +171.6%
1y range 7.7 42.9 excess 2y -15.3 53.1
drawdown -20.7 -20.7

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2020-01-03 to 2020-03-27) | 2 | +92.6% | +90.6% to +92.6% | 2 | 2 | +61.3% | 0 |
| class RICH, legacy tier ACCUMULATE (2020-01-10 to 2020-12-04) | 8 | +94.4% | +59.2% to +121.0% | 8 | 8 | +76.2% | 0 |
| class RICH, legacy tier WATCHLIST (2020-01-17 to 2020-12-30) | 26 | +91.5% | +49.7% to +124.7% | 26 | 25 | +68.6% | 0 |
| class RICH, legacy tier AVOID (2020-02-06 to 2020-12-18) | 15 | +76.0% | +51.2% to +112.4% | 15 | 15 | +52.5% | 0 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-03-20) | 2 | +111.4% | +95.5% to +111.4% | 2 | 2 | +70.1% | 2 |
| FY19E DKK 15.9 (2020-01-03 to 2020-01-31) | 5 | +59.2% | +49.7% to +90.6% | 5 | 5 | +40.2% | 0 |
| FY20E DKK 16.4 (2020-02-06 to 2020-12-30) | 48 | +90.4% | +51.2% to +124.7% | 48 | 47 | +66.7% | 2 |
| latest print Q3 2019 (2020-01-03 to 2020-01-31) | 5 | +59.2% | +49.7% to +90.6% | 5 | 5 | +40.2% | 0 |
| latest print Q4 2019 (2020-02-06 to 2020-05-01) | 13 | +86.7% | +51.2% to +111.4% | 13 | 12 | +49.1% | 2 |
| latest print Q1 2020 (2020-05-07 to 2020-07-31) | 13 | +85.4% | +70.6% to +109.5% | 13 | 13 | +56.2% | 0 |
| latest print Q2 2020 (2020-08-07 to 2020-10-23) | 12 | +89.3% | +75.2% to +103.2% | 12 | 12 | +72.5% | 0 |
| latest print Q3 2020 (2020-10-30 to 2020-12-30) | 10 | +112.4% | +91.5% to +124.7% | 10 | 10 | +80.6% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +124.6% to +247.0%
1y range 2.2 78.4 excess 2y -0.4 118.6
drawdown -21.0 -20.7

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2021-01-08 to 2021-05-06) | 11 | +127.6% | +115.0% to +160.9% | 11 | 11 | +83.3% | 0 |
| class RICH, legacy tier ACCUMULATE (2021-02-26 to 2021-04-09) | 7 | +141.1% | +126.5% to +156.5% | 7 | 7 | +94.1% | 0 |
| class RICH, legacy tier AVOID (2021-05-12 to 2021-12-30) | 34 | +103.8% | +73.0% to +150.3% | 34 | 34 | +60.9% | 0 |
| FY20E DKK 16.4 (2021-01-08 to 2021-01-29) | 4 | +127.6% | +116.2% to +132.1% | 4 | 4 | +83.3% | 0 |
| FY21E DKK 18 (2021-02-04 to 2021-12-30) | 48 | +114.2% | +73.0% to +160.9% | 48 | 48 | +69.3% | 0 |
| latest print Q3 2020 (2021-01-08 to 2021-01-29) | 4 | +127.6% | +116.2% to +132.1% | 4 | 4 | +83.3% | 0 |
| latest print Q4 2020 (2021-02-04 to 2021-04-29) | 13 | +141.1% | +115.0% to +160.9% | 13 | 13 | +90.8% | 0 |
| latest print Q1 2021 (2021-05-06 to 2021-07-30) | 13 | +117.5% | +86.1% to +150.3% | 13 | 13 | +78.5% | 0 |
| latest print Q2 2021 (2021-08-06 to 2021-10-29) | 13 | +103.8% | +73.0% to +121.6% | 13 | 13 | +57.9% | 0 |
| latest print Q3 2021 (2021-11-04 to 2021-12-30) | 9 | +92.1% | +76.9% to +104.7% | 9 | 9 | +52.5% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +76.0% to +329.3%
1y range 9.6 90.7 excess 2y 69.2 159.1
drawdown -21.0 -17.2

# NOV 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight**, written after the 259 models were built, validated, firewalled, committed and pushed (retro/README.md, "NOV
2022-2026"). These are hypotheses for the live model; none may feed the fact sheet, the builder, the engine or any rule. Outcomes and tables as above
(`findings_tables.py 2022,2023,2024,2025,2026`); returns are in kroner with dividends against SPY in dollars. Prices are as traded: on the DKK 0.20 share to 2023-09-08, on the DKK 0.10 share after.

**Not finished:** 155 dates (to 2024-12-20) have a two-year horizon. The 104 later ones, which hold all but one of the CHEAP calls, do not, so the main call of this range is still open.

## What happened

On the weekly dates the B shares rose from DKK 663.90 (2022-01-07; 331.95 on today's share) to 1,005.60 (2024-06-28), then fell to 228.50 (2026-03-27) and stood at 272.95 on 2026-12-18. The two-year returns turn with
the starting date: +36.7% to +166.7% for 2022, -56.9% to +37.8% for 2023, -71.5% to -42.8% for 2024. Calls held on 98 of 155.

| Class | Dates with two years | Held | Median 2-yr return | Median excess over SPY | Cleared the hurdle | Beat SPY |
|---|---|---|---|---|---|---|
| RICH | 153 | 98 | -20.2% | -58.4pp | 55 | 50 |
| FAIR | 1 | 0 | -57.6% | -88.9pp | 0 | 0 |
| CHEAP | 1 | 0 | -49.7% | -75.3pp | 0 | 0 |

The tiers match the classes one for one on these dates (RICH is AVOID).

| CHEAP dates, shorter horizons | Dates | Median return | Range | Beat SPY |
|---|---|---|---|---|
| 2025-01-17 to 2025-07-25, one year | 27 | -36.5% | -61.3% to -17.6% | 0 |
| 2025-08-01 to 2025-12-19, one year | 21 | -11.3% | -31.3% to +3.0% | 0 |
| 2026-01-02 to 2026-06-19, six months | 25 | +1.1% | -18.2% to +29.0% | 7 |

## Observations (hypotheses)

1. **RICH was wrong for all of 2022 and right from 2023.** It failed on 52 of 52 dates in 2022 and held on 49 of 52 in 2023 and 49 of 49 in 2024. With 2018-2021 that is 216 misses in five years before it paid. The class never named the turn: it read RICH at DKK 332 and at
   DKK 1,006 on today's share alike.
2. **CHEAP came early and has lost money so far.** The first one, on the day of the 20.7% fall of December 2024, lost 49.7% over two years. None of the 48 CHEAP dates of 2025 with a full year beat SPY, and 2 of them made money. The medians say the later start lost less.
3. **The direction of the outlook does not separate the calls here.** The 2018-2021 findings asked whether RICH fails while the outlook is raised and holds when it is cut. The outlook was raised all through 2023 and most of 2024, and RICH held on 98 of 101 of those dates. The question
   gets a "no" from this range of the same ticker.
4. **CHEAP came with a falling outlook.** The sales outlook was cut in May, July and November 2025 and turned negative for 2026, while the model compared the price with a ten-year P/E median (22-24x) and a ten-year EPS CAGR (13-15%/yr) earned under other growth. Hypothesis for the live model: a CHEAP call that rests on the
   multiple alone, with BASE growth far below the decade's, needs a lower size or a later entry. The rules do not say this today.
5. **A price above the BULL scenario marked the losses this time.** All 67 such dates of 2023-2024 lost money or trailed SPY over two years; the 52 of 2022 did not. In 2021 it marked nothing. It is still not a timing signal.
6. **The scenarios missed on both sides.** All 52 dates of 2022 landed nearest XBULL and 50 of 51 in 2024 nearest BEAR, whose price was still too high for many: BEAR assumes flat EPS and a tenth-percentile multiple, and the multiple went below anything in its ten years.
7. **The largest input call would not have helped.** Deriving the current-year EPS moves 37 dates from RICH to FAIR and 5 from FAIR to CHEAP, all between April 2023 and January 2025, just before or during the fall. The rule against deriving it gave the better reading here, and the worse one in 2010-2013.

What to take from it for the live model, as a question to test on other tickers: does a CHEAP call do better when it waits for the outlook to stop falling? The first raised range after the cuts came on 2026-05-06. This series cannot test it: the idea comes from its own outcomes, and those dates have no full horizon yet.

No profile drift is recorded for these dates.

## Tables

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 52 | +133.1% | +36.7% to +166.7% | 52 | 50 | +88.7% | 0 |
| FY21E DKK 18 (2022-01-07 to 2022-01-28) | 4 | +136.0% | +122.5% to +136.4% | 4 | 4 | +89.7% | 0 |
| FY22E DKK 20.7 (2022-02-03 to 2022-12-30) | 48 | +132.5% | +36.7% to +166.7% | 48 | 46 | +88.5% | 0 |
| latest print Q3 2021 (2022-01-07 to 2022-01-28) | 4 | +136.0% | +122.5% to +136.4% | 4 | 4 | +89.7% | 0 |
| latest print Q4 2021 (2022-02-03 to 2022-04-22) | 12 | +153.7% | +115.1% to +162.1% | 12 | 12 | +82.1% | 0 |
| latest print Q1 2022 (2022-04-29 to 2022-07-29) | 14 | +141.4% | +110.7% to +166.7% | 14 | 14 | +85.3% | 0 |
| latest print Q2 2022 (2022-08-05 to 2022-10-28) | 13 | +126.1% | +94.0% to +150.6% | 13 | 13 | +109.5% | 0 |
| latest print Q3 2022 (2022-11-03 to 2022-12-30) | 9 | +76.8% | +36.7% to +97.4% | 9 | 7 | +88.7% | 0 |
3y (52 dates with one): 11 of 52 cleared, 13 beat SPY; range -28.9% to +102.0%
1y range 25.2 81.1 excess 2y -22.0 143.0
drawdown -42.7 -14.2

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 52 | -21.4% | -56.9% to +37.8% | 3 | 0 | +25.2% | 49 |
| FY22E DKK 20.7 (2023-01-06 to 2023-01-27) | 4 | +34.5% | +17.7% to +34.9% | 2 | 0 | +77.8% | 2 |
| FY23E DKK 24.4 (2023-02-02 to 2023-09-08) | 32 | -13.4% | -45.6% to +37.8% | 1 | 0 | +30.8% | 31 |
| FY23E DKK 12.2 (2023-09-15 to 2023-12-29) | 16 | -49.1% | -56.9% to -36.8% | 0 | 0 | -26.9% | 16 |
| latest print Q3 2022 (2023-01-06 to 2023-01-27) | 4 | +34.5% | +17.7% to +34.9% | 2 | 0 | +77.8% | 2 |
| latest print Q4 2022 (2023-02-02 to 2023-04-28) | 13 | +13.3% | -24.1% to +37.8% | 1 | 0 | +62.8% | 12 |
| latest print Q1 2023 (2023-05-04 to 2023-08-04) | 14 | -13.4% | -37.1% to -6.0% | 0 | 0 | +27.6% | 14 |
| latest print Q2 2023 (2023-08-11 to 2023-10-27) | 12 | -42.1% | -45.6% to -36.8% | 0 | 0 | -15.2% | 12 |
| latest print Q3 2023 (2023-11-03 to 2023-12-29) | 9 | -51.9% | -56.9% to -49.1% | 0 | 0 | -32.8% | 9 |
3y (51 dates with one): 0 of 52 cleared, 0 beat SPY; range -59.5% to -10.8%
1y range -13.8 86.4 excess 2y -115.6 -9.9
drawdown -72.1 -42.7

### 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-13) | 49 | -64.6% | -71.5% to -42.8% | 0 | 0 | -61.8% | 49 |
| class FAIR, legacy tier WATCHLIST (2024-11-15 to 2024-11-15) | 1 | -57.6% | -57.6% to -57.6% | 0 | 0 | -58.9% | 0 |
| class CHEAP, legacy tier BUY (2024-12-20 to 2024-12-20) | 1 | -49.7% | -49.7% to -49.7% | 0 | 0 | -50.9% | 0 |
| FY23E DKK 12.2 (2024-01-05 to 2024-01-26) | 4 | -44.8% | -49.3% to -42.8% | 0 | 0 | -41.2% | 4 |
| FY24E DKK 18.6 (2024-02-01 to 2024-12-20) | 47 | -64.8% | -71.5% to -49.7% | 0 | 0 | -61.8% | 45 |
| latest print Q3 2023 (2024-01-05 to 2024-01-26) | 4 | -44.8% | -49.3% to -42.8% | 0 | 0 | -41.2% | 4 |
| latest print Q4 2023 (2024-02-01 to 2024-04-26) | 13 | -69.5% | -71.5% to -50.3% | 0 | 0 | -58.4% | 13 |
| latest print Q1 2024 (2024-05-03 to 2024-08-02) | 14 | -64.6% | -68.8% to -60.7% | 0 | 0 | -64.1% | 14 |
| latest print Q2 2024 (2024-08-08 to 2024-11-01) | 13 | -64.9% | -67.4% to -62.0% | 0 | 0 | -63.7% | 13 |
| latest print Q3 2024 (2024-11-07 to 2024-12-20) | 7 | -59.9% | -61.7% to -49.7% | 0 | 0 | -61.2% | 5 |
3y: none yet
1y range -63.3 -10.8 excess 2y -113.6 -75.3
drawdown -77.8 -65.2
