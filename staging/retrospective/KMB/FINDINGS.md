# KMB 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "KMB"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/KMB.json`, `retro/build_kmb.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/kmb/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`: CHEAP should clear the hurdle or beat SPY; the hurdle is 32.2% over two years).

## What happened, in one paragraph

The stock (as traded) went from $68.97 (2008-01-04) to $43.92 (2009-03-06) and $63.71 (2009-12-31). The dates were CHEAP on 104 and FAIR on
one; BUY on all 105. The 52 dates of 2008 returned -4.2% to +32.6% over two years (1 cleared the 15%/yr hurdle, 40 beat SPY); the 53 of
2009 returned +12.9% to +59.2% (27 cleared, 15 beat SPY). The call held on 83 of 105 dates. Scenario landings: BEAR 69, BASE 36, none higher.
No date lost more than 4.2% in total return over two years, though the price fell up to 37.5% on the way.

## Observations (hypotheses)

1. **The class carried almost no information; the distance to the floor did.** With 104 of 105 dates CHEAP, only the depth separates them.
   The 21 dates more than 10% under the EPP floor returned a median +43% and 19 cleared the hurdle. The 46 dates at or above the floor
   returned a median +11% and none cleared it. These dates sit next to each other around one market low (December 2008 to April
   2009), so this is close to one observation, not 21.
2. **"Held" has two meanings here.** To early October 2008 the call held by beating a falling SPY, with a median near +5%, far under the hurdle. From
   January to July 2009 it held by clearing the hurdle while SPY's rebound beat the stock on every date. No date did both.
3. **The failures follow the two turns.** From 2008-10-10 to early 2009 KMB had fallen less than SPY and then lagged its rebound (11 of 12 dates to
   2008-12-26 failed). On 9 dates from 2009-07-24 to 2009-08-14 and 2009-10-30 to 2009-12-11 it
   had already recovered, and returns of +15% to +26% missed both tests.
4. **The signals pointed the wrong way for entries.** With no data signal at BEAR (29 dates, all to July 2008) the median was +3%; with one or
   more at BEAR it was +22% to +32%. The input-cost shock showed in the gross margin (-247bp in Q2 2008) and its release in +364bp and +588bp a
   year later. The signals described the business correctly and the price had moved first.
5. **The multiple did not return to its decade.** Prices landed nearest BEAR or BASE on every date: guided EPS rose from $4.10 to $4.55 in 2009, but
   the ten-year median of 16.5-17.6x was not regained. A five-year window moves 22 classes, 20 of them to RICH; its outcomes were not tested.
6. **The basis of EPS mattered little** (1 class at EPS as reported), so nothing here depends on reading the cost reduction plan as a one-off.

## What could be used, if it holds elsewhere

- For a stable consumer staple, read a CHEAP label together with the gap to the EPP floor, and expect the hurdle only from a deep gap. To test: the
  same split on other tickers' dates, counted by market episode and not by week.
- Judge defensive CHEAP calls against the hurdle and against SPY separately. Beating a falling index was the usual way this one "held" in 2008.

## Tables

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +8.0% | -4.2% to +32.6% | 1 | 40 | -3.3% | 41 |
| FY07E $4.24 (adjusted EPS guide) (2008-01-04 to 2008-01-18) | 3 | +0.9% | +0.0% to +2.9% | 0 | 3 | -17.1% | 3 |
| FY08E $4.525 (adjusted EPS guide) (2008-01-25 to 2008-07-11) | 25 | +3.1% | -4.2% to +12.2% | 0 | 25 | -8.0% | 25 |
| FY08E $4.25 (adjusted EPS guide) (2008-07-18 to 2008-10-17) | 14 | +13.3% | +7.5% to +26.1% | 0 | 12 | +0.2% | 12 |
| FY08E $4.175 (adjusted EPS guide) (2008-10-23 to 2008-12-26) | 10 | +20.8% | +11.4% to +32.6% | 1 | 0 | +13.3% | 1 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | +0.9% | +0.0% to +2.9% | 0 | 3 | -17.1% | 3 |
| latest print Q4 2007 (2008-01-25 to 2008-04-18) | 13 | +1.9% | -4.2% to +5.5% | 0 | 13 | -11.4% | 13 |
| latest print Q1 2008 (2008-04-23 to 2008-07-18) | 13 | +5.8% | +2.2% to +21.7% | 0 | 13 | -3.8% | 13 |
| latest print Q2 2008 (2008-07-25 to 2008-10-17) | 13 | +12.4% | +7.5% to +26.1% | 0 | 11 | -0.3% | 11 |
| latest print Q3 2008 (2008-10-23 to 2008-12-26) | 10 | +20.8% | +11.4% to +32.6% | 1 | 0 | +13.3% | 1 |
3y (52 dates with one): 2 of 52 cleared, 43 beat SPY; range +1.9% to +56.7%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 52 | +32.8% | +12.9% to +59.2% | 27 | 14 | +20.5% | 41 |
| class FAIR, legacy tier BUY (2009-08-28 to 2009-08-28) | 1 | +22.3% | +22.3% to +22.3% | 0 | 1 | +8.9% | 1 |
| FY08E $4.175 (adjusted EPS guide) (2009-01-02 to 2009-01-23) | 4 | +33.3% | +26.9% to +34.8% | 2 | 0 | +20.6% | 2 |
| FY09E $4.1 (adjusted EPS guide) (2009-01-27 to 2009-04-17) | 12 | +47.3% | +34.7% to +59.2% | 12 | 0 | +32.0% | 12 |
| FY09E $4.1 (EPS guide) (2009-04-23 to 2009-07-17) | 13 | +38.6% | +32.5% to +45.4% | 13 | 0 | +24.0% | 13 |
| FY09E $4.175 (EPS guide) (2009-07-24 to 2009-10-16) | 13 | +25.0% | +18.6% to +30.8% | 0 | 9 | +11.3% | 9 |
| FY09E $4.55 (EPS guide) (2009-10-23 to 2009-12-31) | 11 | +19.4% | +12.9% to +27.2% | 0 | 6 | +3.5% | 6 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +33.3% | +26.9% to +34.8% | 2 | 0 | +20.6% | 2 |
| latest print Q4 2008 (2009-01-27 to 2009-04-17) | 12 | +47.3% | +34.7% to +59.2% | 12 | 0 | +32.0% | 12 |
| latest print Q1 2009 (2009-04-23 to 2009-07-17) | 13 | +38.6% | +32.5% to +45.4% | 13 | 0 | +24.0% | 13 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +25.0% | +18.6% to +30.8% | 0 | 9 | +11.3% | 9 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +19.4% | +12.9% to +27.2% | 0 | 6 | +3.5% | 6 |
3y (53 dates with one): 40 of 53 cleared, 40 beat SPY; range +41.9% to +81.8%

# KMB 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 209 models of 2010-2013 were built, validated, firewalled, documented, committed and pushed
(retro/README.md, "KMB 2010-2013"). Hypotheses only; none may feed a fact sheet, a builder, an engine or a rule. Tables:
`python3 retro/generators/kmb/findings_tables.py 2010,2011,2012,2013`. Returns credit the shares distributed on 2014-11-03 through Yahoo's factor.

## What happened, in one paragraph

The stock went from $62.71 (2010-01-08) to $104.46 (2013-12-31). Every date made money over two years: +11.3% to +69.5%, median +41.1%. 147 of 209 cleared
the 15%/yr hurdle and 140 beat SPY. The class was CHEAP on 90 dates, FAIR on 1 and RICH on 118. The call held on 120: 89 of 90 CHEAP, 1 of 1
FAIR, 30 of 118 RICH. Landings: XBULL 114, BASE 53, BULL 36, BEAR 6. The price never fell more than 13.1% below the start within two years.

## Observations (hypotheses)

1. **CHEAP was right almost every time, and it separated relative more than absolute return.** CHEAP dates had a median two-year return of +44.0%
   and beat SPY by a median 15.6 points (86 of 90 dates). RICH dates returned a median +37.3% and lagged by 1.2 points (54 of 118 beat it).
2. **RICH failed as a warning about absolute return.** 71 of 118 RICH dates cleared the hurdle. The rule expects a miss of both tests, and only 30 did.
3. **The first RICH dates were the most wrong.** The 29 from 2011-09-30 to 2012-04-20 stood at the 27th to 43rd percentile of the P/E range and at
   most 9% over the floor; they returned a median +57.2%, all 29 cleared the hurdle and none held. The composite gap made them RICH, not the multiple. The legacy tier still said BUY
   or ACCUMULATE on every one of them.
4. **The legacy tier ranked the dates better than the class.** Median excess over SPY: BUY +15.5 points, ACCUMULATE +1.5, WATCHLIST -3.8, AVOID -7.9.
   19 of 60 AVOID dates beat SPY, against 108 of 117 BUY dates.
5. **The multiple did what 2008-2009 did not.** It rose from 12.0x to 19.2x, the top of its ten-year range, while the current-year EPS rose from
   $4.55 to $5.70. That is why 114 dates landed at XBULL.
6. **The 2011 gross margin seam cost calls.** Read without the restructuring charges it would have turned 10 dates from RICH to CHEAP and one to FAIR, all of
   them in the stretch of observation 3. That is known only now and changes nothing: the basis was fixed by the rule before any class was seen.

These are 209 overlapping two-year windows inside one long rise of the stock: closer to two or three observations than to 209.

## What could be used, if it holds elsewhere

- For a staple, act on CHEAP, and read RICH as "expect to lag the index", not as "expect to lose money".
- When the class says RICH while the price is within 10% of the EPP floor and the P/E is below its own median, give the tier and the floor
  more weight than the class. To test on other tickers, counted by market episode.
- When a restructuring charge sits in the gross margin, check the class with and without it before acting on it.

## Tables

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +38.5% | +24.5% to +49.4% | 37 | 49 | +15.3% | 51 |
| FY09E $4.55 (EPS guide) (2010-01-08 to 2010-01-15) | 2 | +25.6% | +24.5% to +25.6% | 0 | 2 | +8.7% | 2 |
| FY10E $4.9 (adjusted EPS guide) (2010-01-22 to 2010-10-22) | 40 | +37.1% | +26.1% to +48.0% | 27 | 37 | +14.9% | 39 |
| FY10E $4.65 (adjusted EPS guide) (2010-10-27 to 2010-12-31) | 10 | +45.5% | +40.9% to +49.4% | 10 | 10 | +27.2% | 10 |
| latest print Q3 2009 (2010-01-08 to 2010-01-15) | 2 | +25.6% | +24.5% to +25.6% | 0 | 2 | +8.7% | 2 |
| latest print Q4 2009 (2010-01-22 to 2010-04-16) | 13 | +28.9% | +26.1% to +31.7% | 0 | 12 | +12.7% | 12 |
| latest print Q1 2010 (2010-04-23 to 2010-07-16) | 13 | +39.6% | +34.9% to +48.0% | 13 | 13 | +15.2% | 13 |
| latest print Q2 2010 (2010-07-23 to 2010-10-22) | 14 | +38.5% | +32.9% to +45.9% | 14 | 12 | +15.6% | 14 |
| latest print Q3 2010 (2010-10-27 to 2010-12-31) | 10 | +45.5% | +40.9% to +49.4% | 10 | 10 | +27.2% | 10 |
3y (52 dates with one): 50 of 52 cleared, 47 beat SPY; range +47.4% to +89.8%

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-11-25) | 38 | +54.6% | +41.3% to +69.5% | 38 | 37 | +31.1% | 38 |
| class FAIR, legacy tier BUY (2011-09-23 to 2011-09-23) | 1 | +45.6% | +45.6% to +45.6% | 1 | 0 | +33.3% | 1 |
| class RICH, legacy tier BUY (2011-09-30 to 2011-12-16) | 11 | +59.7% | +40.9% to +64.9% | 11 | 7 | +35.6% | 0 |
| class RICH, legacy tier ACCUMULATE (2011-12-23 to 2011-12-30) | 2 | +52.4% | +50.2% to +52.4% | 2 | 2 | +33.3% | 0 |
| FY10E $4.65 (adjusted EPS guide) (2011-01-07 to 2011-01-21) | 3 | +43.6% | +43.2% to +44.0% | 3 | 3 | +26.7% | 3 |
| FY11E $4.975 (adjusted EPS guide) (2011-01-26 to 2011-04-21) | 13 | +54.2% | +41.3% to +69.5% | 13 | 13 | +29.1% | 13 |
| FY11E $4.925 (adjusted EPS guide) (2011-04-26 to 2011-10-21) | 26 | +55.4% | +40.9% to +68.2% | 26 | 20 | +35.0% | 22 |
| FY11E $4.85 (adjusted EPS guide) (2011-10-25 to 2011-12-30) | 10 | +60.4% | +50.2% to +66.6% | 10 | 10 | +36.6% | 1 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +43.6% | +43.2% to +44.0% | 3 | 3 | +26.7% | 3 |
| latest print Q4 2010 (2011-01-26 to 2011-04-21) | 13 | +54.2% | +41.3% to +69.5% | 13 | 13 | +29.1% | 13 |
| latest print Q1 2011 (2011-04-26 to 2011-07-22) | 13 | +59.3% | +52.7% to +68.2% | 13 | 13 | +34.9% | 13 |
| latest print Q2 2011 (2011-07-26 to 2011-10-21) | 13 | +46.9% | +40.9% to +64.4% | 13 | 7 | +35.9% | 9 |
| latest print Q3 2011 (2011-10-25 to 2011-12-30) | 10 | +60.4% | +50.2% to +66.6% | 10 | 10 | +36.6% | 1 |
3y (52 dates with one): 52 of 52 cleared, 42 beat SPY; range +61.1% to +87.0%

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2012-01-06 to 2012-04-20) | 15 | +58.1% | +52.2% to +62.7% | 15 | 15 | +38.4% | 0 |
| class RICH, legacy tier ACCUMULATE (2012-01-20 to 2012-06-01) | 7 | +48.9% | +46.8% to +51.6% | 7 | 4 | +31.1% | 0 |
| class RICH, legacy tier WATCHLIST (2012-06-08 to 2012-12-28) | 18 | +45.4% | +35.9% to +56.4% | 18 | 3 | +28.4% | 0 |
| class RICH, legacy tier AVOID (2012-06-29 to 2012-11-23) | 12 | +34.2% | +29.8% to +43.1% | 8 | 0 | +25.1% | 4 |
| FY11E $4.85 (adjusted EPS guide) (2012-01-06 to 2012-01-20) | 3 | +52.2% | +51.2% to +52.6% | 3 | 3 | +35.4% | 0 |
| FY12E $5.075 (adjusted EPS guide) (2012-01-25 to 2012-07-20) | 26 | +54.6% | +39.7% to +62.7% | 26 | 16 | +34.4% | 0 |
| FY12E $5.125 (adjusted EPS guide) (2012-07-27 to 2012-10-19) | 13 | +34.2% | +29.8% to +37.7% | 9 | 0 | +26.5% | 4 |
| FY12E $5.2 (adjusted EPS guide) (2012-10-25 to 2012-12-28) | 10 | +46.2% | +43.1% to +56.4% | 10 | 3 | +30.5% | 0 |
| latest print Q3 2011 (2012-01-06 to 2012-01-20) | 3 | +52.2% | +51.2% to +52.6% | 3 | 3 | +35.4% | 0 |
| latest print Q4 2011 (2012-01-25 to 2012-04-13) | 12 | +59.0% | +54.6% to +62.7% | 12 | 12 | +39.5% | 0 |
| latest print Q1 2012 (2012-04-20 to 2012-07-20) | 14 | +46.8% | +39.7% to +55.4% | 14 | 4 | +30.0% | 0 |
| latest print Q2 2012 (2012-07-27 to 2012-10-19) | 13 | +34.2% | +29.8% to +37.7% | 9 | 0 | +26.5% | 4 |
| latest print Q3 2012 (2012-10-25 to 2012-12-28) | 10 | +46.2% | +43.1% to +56.4% | 10 | 3 | +30.5% | 0 |
3y (52 dates with one): 37 of 52 cleared, 35 beat SPY; range +41.7% to +79.7%

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 48 | +25.4% | +11.3% to +49.0% | 7 | 19 | +15.7% | 26 |
| class RICH, legacy tier WATCHLIST (2013-01-11 to 2013-09-06) | 4 | +32.5% | +23.5% to +49.9% | 2 | 3 | +24.3% | 0 |
| class RICH, legacy tier ACCUMULATE (2013-01-25 to 2013-01-25) | 1 | +42.7% | +42.7% to +42.7% | 1 | 1 | +29.6% | 0 |
| FY12E $5.2 (adjusted EPS guide) (2013-01-04 to 2013-01-18) | 3 | +49.0% | +47.2% to +49.9% | 3 | 3 | +28.5% | 0 |
| FY13E $5.575 (adjusted EPS guide) (2013-01-25 to 2013-04-12) | 12 | +28.3% | +16.8% to +42.7% | 4 | 1 | +19.4% | 8 |
| FY13E $5.675 (adjusted EPS guide) (2013-04-19 to 2013-10-18) | 27 | +24.2% | +11.3% to +34.8% | 1 | 10 | +16.4% | 16 |
| FY13E $5.7 (adjusted EPS guide) (2013-10-23 to 2013-12-31) | 11 | +26.4% | +18.4% to +36.0% | 2 | 9 | +10.2% | 2 |
| latest print Q3 2012 (2013-01-04 to 2013-01-18) | 3 | +49.0% | +47.2% to +49.9% | 3 | 3 | +28.5% | 0 |
| latest print Q4 2012 (2013-01-25 to 2013-04-12) | 12 | +28.3% | +16.8% to +42.7% | 4 | 1 | +19.4% | 8 |
| latest print Q1 2013 (2013-04-19 to 2013-07-19) | 14 | +20.8% | +11.3% to +25.6% | 0 | 0 | +13.9% | 14 |
| latest print Q2 2013 (2013-07-23 to 2013-10-18) | 13 | +27.3% | +20.7% to +34.8% | 1 | 10 | +19.5% | 2 |
| latest print Q3 2013 (2013-10-23 to 2013-12-31) | 11 | +26.4% | +18.4% to +36.0% | 2 | 9 | +10.2% | 2 |
3y (53 dates with one): 22 of 53 cleared, 40 beat SPY; range +18.5% to +66.2%
