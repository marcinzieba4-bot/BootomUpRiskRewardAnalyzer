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
