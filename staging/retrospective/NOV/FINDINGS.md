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
