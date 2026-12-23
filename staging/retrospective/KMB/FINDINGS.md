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

# KMB 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 208 models of 2014-2017 were built, validated, firewalled, documented, committed and pushed
(retro/README.md, "KMB 2014-2017"). Hypotheses only; none may feed a fact sheet, a builder, an engine or a rule. Tables:
`python3 retro/generators/kmb/findings_tables.py 2014,2015,2016,2017`. Returns credit the Halyard shares distributed on 2014-11-03 through Yahoo's factor.

## What happened, in one paragraph

The stock (as traded) went from $104.86 (2014-01-10) to $137.49 (2016-04-08) and $120.66 (2017-12-29). Every date was RICH, 206 of them AVOID. Two-year returns
ran from -17.5% to +37.0%, median +11.1%. 14 of 208 dates cleared the 15%/yr hurdle, 72 beat SPY and 51 lost money. The call held (missed the hurdle and
lagged SPY) on 136: 8 of 51 dates in 2014, 30 of 53 in 2015, 52 of 52 in 2016, 46 of 52 in 2017. Landings: XBULL 80, BULL 68, BASE 60, none at
BEAR. The deepest fall within two years was 28.6%, from 2016-04-29.

## Observations (hypotheses)

1. **RICH was right about the hurdle and early about the index.** 194 of 208 dates missed the hurdle. In 2014, 43 of 51 still beat SPY, by a median
   15.7 points over all 51, because the multiple went on rising to 22.7x.
2. **Within RICH, the P/E on the current-year EPS separated the dates.** Under 18.5x: 47 dates, median +29.0%, 43 beat SPY. 18.5-20x: 73 dates, +20.5%, 29 beat it.
   At 20x and more: 88 dates, none beat SPY; at 21x and more (50 dates) the median was -5.5%. The rank correlation of the P/E with the excess
   return is -0.87; of the premium over the EPP floor, -0.67; of the P/E's percentile in its own window, -0.36.
3. **The percentile label aged badly.** The ten-year window filled with high multiples, so about 19x was the 100th percentile on 2014-10-31, the 86th on 2015-01-30 and the
   67th on 2017-12-08. The level of the multiple carried the information, not its rank.
4. **The class had nothing left to say.** With every date RICH, and every robustness variant of every date RICH too, no judgement call moved more than 2 classes.
   The 2 WATCHLIST dates (2017-10-24 and 2017-11-03) returned +27.9% and +26.5% and beat SPY, but two adjacent weeks prove nothing.
5. **Guides near the top of the cycle.** The dates on the FY2016 range of $5.95-6.15 (January to October 2016) had a median return of -10.4%. Organic growth fell from +5% (Q4 2015) to
   about zero (Q3 2016) while the guide in numbers stayed at 3-5% until October, by the words rule.
6. **The spin-off hardly mattered to the labels.** Read as a split, or with 2010-2012 on the reported continuing basis, it moves no class.

These are 208 overlapping two-year windows over one rise to 2016 and one fall to 2018: about two observations.

## What could be used, if it holds elsewhere

- When a staple is RICH for years, stop reading the class and read the P/E level and the gap to the floor. Here nothing bought at 20x or more beat the index in
  two years. To test on other staples, counted by market episode.
- RICH is a statement about the hurdle. It is weak as a timing signal: 2014 would have been sold about two years before the peak.
- Treat "the low end of the range" for organic sales as a warning in its own right. The rule keeps the range, and the next release cut it.

## Tables

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 51 | +28.9% | +3.2% to +37.0% | 13 | 43 | +12.9% | 8 |
| FY13E $5.7 (adjusted EPS guide) (2014-01-10 to 2014-01-17) | 2 | +31.3% | +30.7% to +31.3% | 0 | 2 | +12.1% | 0 |
| FY14E $6.1 (adjusted EPS guide) (2014-01-24 to 2014-07-18) | 26 | +30.3% | +24.1% to +37.0% | 10 | 26 | +12.1% | 0 |
| FY14E $6.075 (adjusted EPS guide) (2014-07-23 to 2014-10-17) | 13 | +28.9% | +24.4% to +37.0% | 3 | 13 | +23.0% | 0 |
| FY14E $5.98 (adjusted EPS guide) (2014-10-22 to 2014-10-31) | 2 | +17.3% | +11.1% to +17.3% | 0 | 2 | +18.5% | 0 |
| FY14E $5.51 (adjusted EPS from continuing operations guide) (2014-11-07 to 2014-12-26) | 8 | +6.6% | +3.2% to +8.3% | 0 | 0 | +12.2% | 8 |
| latest print Q3 2013 (2014-01-10 to 2014-01-17) | 2 | +31.3% | +30.7% to +31.3% | 0 | 2 | +12.1% | 0 |
| latest print Q4 2013 (2014-01-24 to 2014-04-17) | 13 | +32.6% | +28.1% to +37.0% | 8 | 13 | +10.2% | 0 |
| latest print Q1 2014 (2014-04-22 to 2014-07-18) | 13 | +28.7% | +24.1% to +34.2% | 2 | 13 | +13.3% | 0 |
| latest print Q2 2014 (2014-07-23 to 2014-10-17) | 13 | +28.9% | +24.4% to +37.0% | 3 | 13 | +23.0% | 0 |
| latest print Q3 2014 (2014-10-22 to 2014-12-26) | 10 | +6.7% | +3.2% to +17.3% | 0 | 2 | +12.8% | 8 |
3y (51 dates with one): 0 of 51 cleared, 15 beat SPY; range +8.5% to +37.8%

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +17.8% | -1.0% to +33.3% | 1 | 23 | +13.0% | 30 |
| FY14E $5.51 (adjusted EPS from continuing operations guide) (2015-01-02 to 2015-01-16) | 3 | +5.0% | +3.5% to +5.1% | 0 | 0 | +9.0% | 3 |
| FY15E $5.7 (adjusted EPS guide) (2015-01-23 to 2015-07-17) | 26 | +26.9% | +11.2% to +33.3% | 1 | 23 | +15.3% | 3 |
| FY15E $5.725 (adjusted EPS guide) (2015-07-24 to 2015-10-16) | 13 | +14.9% | +7.2% to +25.3% | 0 | 0 | +11.6% | 13 |
| FY15E $5.75 (adjusted EPS guide) (2015-10-22 to 2015-12-31) | 11 | +2.2% | -1.0% to +6.9% | 0 | 0 | +2.1% | 11 |
| latest print Q3 2014 (2015-01-02 to 2015-01-16) | 3 | +5.0% | +3.5% to +5.1% | 0 | 0 | +9.0% | 3 |
| latest print Q4 2014 (2015-01-23 to 2015-04-17) | 13 | +29.8% | +11.2% to +33.3% | 1 | 11 | +16.6% | 2 |
| latest print Q1 2015 (2015-04-22 to 2015-07-17) | 13 | +23.2% | +17.5% to +30.6% | 0 | 12 | +14.1% | 1 |
| latest print Q2 2015 (2015-07-24 to 2015-10-16) | 13 | +14.9% | +7.2% to +25.3% | 0 | 0 | +11.6% | 13 |
| latest print Q3 2015 (2015-10-22 to 2015-12-31) | 11 | +2.2% | -1.0% to +6.9% | 0 | 0 | +2.1% | 11 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -6.7% to +21.7%

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | -5.2% | -17.5% to +7.9% | 0 | 0 | -8.3% | 52 |
| FY15E $5.75 (adjusted EPS guide) (2016-01-08 to 2016-01-22) | 3 | -1.8% | -3.8% to +1.4% | 0 | 0 | -1.3% | 3 |
| FY16E $6.05 (adjusted EPS guide) (2016-01-26 to 2016-10-21) | 39 | -10.4% | -17.5% to +3.9% | 0 | 0 | -10.2% | 39 |
| FY16E $6.0 (adjusted EPS guide) (2016-10-25 to 2016-12-30) | 10 | +5.9% | -1.2% to +7.9% | 0 | 0 | -3.0% | 10 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | -1.8% | -3.8% to +1.4% | 0 | 0 | -1.3% | 3 |
| latest print Q4 2015 (2016-01-26 to 2016-04-15) | 12 | -10.1% | -16.8% to +3.9% | 0 | 0 | -7.6% | 12 |
| latest print Q1 2016 (2016-04-22 to 2016-07-22) | 14 | -15.3% | -17.5% to -10.4% | 0 | 0 | -10.6% | 14 |
| latest print Q2 2016 (2016-07-26 to 2016-10-21) | 13 | -3.0% | -12.5% to +2.0% | 0 | 0 | -11.5% | 13 |
| latest print Q3 2016 (2016-10-25 to 2016-12-30) | 10 | +5.9% | -1.2% to +7.9% | 0 | 0 | -3.0% | 10 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -4.2% to +30.5%

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 50 | +11.9% | -7.5% to +29.7% | 0 | 4 | -5.3% | 46 |
| class RICH, legacy tier WATCHLIST (2017-10-24 to 2017-11-03) | 2 | +27.9% | +26.5% to +27.9% | 0 | 2 | +13.9% | 0 |
| FY16E $6.0 (adjusted EPS guide) (2017-01-06 to 2017-01-20) | 3 | +7.3% | +2.9% to +9.2% | 0 | 0 | -5.3% | 3 |
| FY17E $6.275 (EPS guide) (2017-01-25 to 2017-12-29) | 49 | +14.7% | -7.5% to +29.7% | 0 | 6 | -5.1% | 43 |
| latest print Q3 2016 (2017-01-06 to 2017-01-20) | 3 | +7.3% | +2.9% to +9.2% | 0 | 0 | -5.3% | 3 |
| latest print Q4 2016 (2017-01-25 to 2017-04-21) | 13 | -1.9% | -7.5% to +1.2% | 0 | 0 | -16.1% | 13 |
| latest print Q1 2017 (2017-04-25 to 2017-07-21) | 13 | +8.5% | -0.7% to +17.9% | 0 | 0 | -11.1% | 13 |
| latest print Q2 2017 (2017-07-26 to 2017-10-20) | 13 | +21.8% | +16.0% to +29.7% | 0 | 4 | +1.2% | 9 |
| latest print Q3 2017 (2017-10-24 to 2017-12-29) | 10 | +21.6% | +19.8% to +27.9% | 0 | 2 | +9.4% | 8 |
3y (52 dates with one): 0 of 52 cleared, 3 beat SPY; range -2.2% to +41.8%

# KMB 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 209 models of 2018-2021 were built, validated, firewalled, documented, committed and pushed
(retro/README.md, "KMB 2018-2021"). Hypotheses only; none may feed a fact sheet, a builder, an engine or a rule. Tables:
`python3 retro/generators/kmb/findings_tables.py 2018,2019,2020,2021`.

## What happened, in one paragraph

The stock went from $118.17 (2018-01-05) down to $100.03 (2018-04-20), up to $158.23 (2020-08-14) and ended at $142.92 (2021-12-31). Two-year returns ran from -22.2%
to +51.1%, median +7.2%. 34 of 209 dates cleared the 15%/yr hurdle, all of them in 2018; 69 beat SPY and 45 lost money. The class was RICH on 177
dates, CHEAP on 19 and FAIR on 13. The call held on 133: 120 of 177 RICH, 13 of 19 CHEAP, 0 of 13 FAIR. By year: 21 of 52 (2018), 52 of 52
(2019), 38 of 53 (2020), 22 of 52 (2021). Landings: BASE 126, BULL 43, BEAR 33, XBULL 7. The deepest fall within two years was 29.0%, from 2020-10-09.

## Observations (hypotheses)

1. **CHEAP was right once and wrong once.** The 13 dates of April to July 2018 (14-15x guided EPS) returned a median +42.4%, and all cleared the hurdle and beat SPY.
   The 6 dates of February and March 2021 returned +2.2% to +6.3% and failed both tests. In 2018 the EPS guide was cut by 5% afterwards; in 2021 by 22%, in three steps,
   from $7.75-8.00 to $6.05-6.25. The multiple looked low in 2021 because the EPS under it was too high.
2. **RICH in 2018 was mostly wrong.** Of 39 RICH dates that year 8 held. The class followed falling margins and volumes while the price stood near its floor.
3. **The legacy tier again ranked the dates better than the class.** Median excess over SPY: BUY +8.8 points, ACCUMULATE -10.6, WATCHLIST -27.0, AVOID -36.8. On the 45 dates that were RICH
   with a BUY tier, 36 beat SPY and 1 lost money. 6 of 82 AVOID dates beat SPY. The same ordering appeared in 2010-2013.
4. **The P/E on the current-year EPS separated the dates again.** Under 16x: 25 dates, median +40.2%, all beat SPY. At 19x and more: 96 dates, 7 beat it. The rank
   correlation with the excess return is -0.66 for the P/E, -0.60 for its percentile, -0.58 for the gap to the EPP floor and about zero (-0.01) for the
   composite's gap, the number that sets the class.
5. **Strong signals marked the top.** The proxy composite correlates -0.44 with the excess return. Gross margin was +526bp in Q2 2020 and -796bp a
   year later; the 13 dates on the Q2 2020 print returned a median -10.2%.
6. **The withdrawal rule gave FAIR on 13 dates, and FAIR failed on all.** They returned -9.1% to +8.0% and trailed SPY by a median 32 points. Carrying one
   stock-up quarter forward at +10.1% made BASE too high; keeping January's guide would have read RICH on 12 of the 13. Known only now; the rule stands.
7. **The EPS basis matters here as nowhere before in this series** (139 classes), and its outcomes were not tested.

These are 209 overlapping two-year windows over one low, one pandemic peak and one margin squeeze: about three observations.

## What could be used, if it holds elsewhere

- For a staple, start from the P/E on guided EPS and the gap to the floor, and use the class second. When the class says RICH and the tier says BUY, the
  tier was the better guide in 2010-2013 and here. To test on other staples, counted by market episode.
- Before acting on a CHEAP label, ask whether the EPS guide rests on input costs that have already turned. In February 2021 the guide itself
  named $450-600 million of cost inflation; it became $1,400-1,500 million by October.
- Do not extrapolate a quarter the company itself attributes to stocking up. When a guide is withdrawn, treat the class as unknown, not as FAIR.

## Tables

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-01-19) | 2 | +32.1% | +21.8% to +32.1% | 0 | 1 | +13.3% | 1 |
| class RICH, legacy tier WATCHLIST (2018-01-12 to 2018-12-14) | 3 | +31.3% | +23.0% to +38.9% | 1 | 2 | +16.1% | 1 |
| class RICH, legacy tier ACCUMULATE (2018-01-24 to 2018-12-28) | 14 | +34.7% | +23.0% to +42.6% | 7 | 9 | +22.3% | 5 |
| class RICH, legacy tier BUY (2018-02-02 to 2018-11-16) | 20 | +33.6% | +15.1% to +51.1% | 13 | 18 | +27.2% | 1 |
| class CHEAP, legacy tier BUY (2018-04-24 to 2018-07-20) | 13 | +42.4% | +38.7% to +49.3% | 13 | 13 | +31.4% | 13 |
| FY17E $6.275 (EPS guide) (2018-01-05 to 2018-01-19) | 3 | +31.3% | +21.8% to +32.1% | 0 | 2 | +13.3% | 1 |
| FY18E $7.05 (adjusted EPS guide) (2018-01-24 to 2018-07-20) | 26 | +39.9% | +15.1% to +49.3% | 19 | 26 | +29.6% | 13 |
| FY18E $6.7 (adjusted EPS guide) (2018-07-25 to 2018-12-28) | 23 | +37.0% | +23.0% to +51.1% | 15 | 15 | +23.9% | 7 |
| latest print Q3 2017 (2018-01-05 to 2018-01-19) | 3 | +31.3% | +21.8% to +32.1% | 0 | 2 | +13.3% | 1 |
| latest print Q4 2017 (2018-01-24 to 2018-04-20) | 13 | +31.5% | +15.1% to +47.9% | 6 | 13 | +20.2% | 0 |
| latest print Q1 2018 (2018-04-24 to 2018-07-20) | 13 | +42.4% | +38.7% to +49.3% | 13 | 13 | +31.4% | 13 |
| latest print Q2 2018 (2018-07-25 to 2018-10-19) | 13 | +39.1% | +32.1% to +51.1% | 12 | 13 | +21.0% | 0 |
| latest print Q3 2018 (2018-10-23 to 2018-12-28) | 10 | +28.8% | +23.0% to +39.4% | 3 | 2 | +25.6% | 7 |
3y (52 dates with one): 1 of 52 cleared, 0 beat SPY; range +20.8% to +54.9%

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2019-01-04 to 2019-03-01) | 6 | +26.2% | +18.2% to +26.8% | 0 | 0 | +26.2% | 6 |
| class RICH, legacy tier WATCHLIST (2019-02-08 to 2019-04-05) | 6 | +20.5% | +17.1% to +22.2% | 0 | 0 | +18.7% | 6 |
| class RICH, legacy tier AVOID (2019-03-22 to 2019-12-27) | 40 | +7.2% | -0.6% to +19.6% | 0 | 0 | +1.8% | 40 |
| FY18E $6.7 (adjusted EPS guide) (2019-01-04 to 2019-01-18) | 3 | +19.5% | +19.3% to +26.7% | 0 | 0 | +21.0% | 3 |
| FY19E $6.6 (adjusted EPS guide) (2019-01-24 to 2019-07-19) | 26 | +16.0% | +0.4% to +26.8% | 0 | 0 | +13.2% | 26 |
| FY19E $6.725 (adjusted EPS guide) (2019-07-24 to 2019-10-18) | 13 | +4.6% | -0.6% to +11.0% | 0 | 0 | -1.2% | 13 |
| FY19E $6.825 (adjusted EPS guide) (2019-10-23 to 2019-12-27) | 10 | +7.7% | +5.2% to +9.0% | 0 | 0 | +0.1% | 10 |
| latest print Q3 2018 (2019-01-04 to 2019-01-18) | 3 | +19.5% | +19.3% to +26.7% | 0 | 0 | +21.0% | 3 |
| latest print Q4 2018 (2019-01-24 to 2019-04-18) | 13 | +19.0% | +16.0% to +26.8% | 0 | 0 | +17.8% | 13 |
| latest print Q1 2019 (2019-04-23 to 2019-07-19) | 13 | +7.7% | +0.4% to +14.1% | 0 | 0 | +4.5% | 13 |
| latest print Q2 2019 (2019-07-24 to 2019-10-18) | 13 | +4.6% | -0.6% to +11.0% | 0 | 0 | -1.2% | 13 |
| latest print Q3 2019 (2019-10-23 to 2019-12-27) | 10 | +7.7% | +5.2% to +9.0% | 0 | 0 | +0.1% | 10 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -9.4% to +39.6%

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-10-16) | 22 | -5.7% | -22.2% to +11.4% | 0 | 0 | -9.4% | 22 |
| class RICH, legacy tier WATCHLIST (2020-02-28 to 2020-09-18) | 5 | +2.7% | -10.2% to +5.9% | 0 | 0 | +1.7% | 5 |
| class RICH, legacy tier BUY (2020-03-20 to 2020-12-31) | 5 | +7.5% | +0.6% to +9.7% | 0 | 2 | -2.7% | 3 |
| class RICH, legacy tier ACCUMULATE (2020-03-27 to 2020-12-11) | 8 | +2.0% | -10.1% to +6.9% | 0 | 0 | -4.3% | 8 |
| class FAIR, legacy tier WATCHLIST (2020-04-23 to 2020-07-17) | 13 | +0.7% | -9.1% to +8.0% | 0 | 0 | -4.3% | 0 |
| FY19E $6.825 (adjusted EPS guide) (2020-01-03 to 2020-01-17) | 3 | +9.4% | +5.2% to +11.4% | 0 | 0 | -4.1% | 3 |
| FY20E $7.225 (adjusted EPS guide) (2020-01-24 to 2020-04-17) | 13 | +2.7% | -5.8% to +9.7% | 0 | 0 | -4.5% | 13 |
| FY20E $6.89 (last full year, FY19) (2020-04-23 to 2020-07-17) | 13 | +0.7% | -9.1% to +8.0% | 0 | 0 | -4.3% | 0 |
| FY20E $7.5 (adjusted EPS guide) (2020-07-24 to 2020-10-16) | 13 | -10.2% | -22.2% to -4.0% | 0 | 0 | -12.5% | 13 |
| FY20E $7.575 (adjusted EPS guide) (2020-10-23 to 2020-12-31) | 11 | +2.0% | -10.1% to +9.3% | 0 | 2 | -4.2% | 9 |
| latest print Q3 2019 (2020-01-03 to 2020-01-17) | 3 | +9.4% | +5.2% to +11.4% | 0 | 0 | -4.1% | 3 |
| latest print Q4 2019 (2020-01-24 to 2020-04-17) | 13 | +2.7% | -5.8% to +9.7% | 0 | 0 | -4.5% | 13 |
| latest print Q1 2020 (2020-04-23 to 2020-07-17) | 13 | +0.7% | -9.1% to +8.0% | 0 | 0 | -4.3% | 0 |
| latest print Q2 2020 (2020-07-24 to 2020-10-16) | 13 | -10.2% | -22.2% to -4.0% | 0 | 0 | -12.5% | 13 |
| latest print Q3 2020 (2020-10-23 to 2020-12-31) | 11 | +2.0% | -10.1% to +9.3% | 0 | 2 | -4.2% | 9 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -13.2% to +20.1%

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2021-01-08 to 2021-07-09) | 20 | +10.4% | -1.4% to +16.6% | 0 | 16 | -1.8% | 4 |
| class CHEAP, legacy tier BUY (2021-02-05 to 2021-03-19) | 6 | +4.5% | +2.2% to +6.3% | 0 | 0 | -1.0% | 0 |
| class RICH, legacy tier ACCUMULATE (2021-05-07 to 2021-07-16) | 2 | +14.0% | +4.3% to +14.0% | 0 | 1 | -3.7% | 1 |
| class RICH, legacy tier AVOID (2021-07-23 to 2021-12-31) | 18 | -2.6% | -8.4% to +7.9% | 0 | 5 | -3.3% | 13 |
| class RICH, legacy tier WATCHLIST (2021-08-06 to 2021-10-22) | 6 | -0.5% | -3.6% to +2.9% | 0 | 2 | -1.1% | 4 |
| FY20E $7.575 (adjusted EPS guide) (2021-01-08 to 2021-01-22) | 3 | +11.2% | +9.2% to +12.1% | 0 | 3 | -1.3% | 0 |
| FY21E $7.875 (adjusted EPS guide) (2021-01-26 to 2021-04-16) | 12 | +4.5% | -1.4% to +6.6% | 0 | 2 | -2.0% | 4 |
| FY21E $7.425 (adjusted EPS guide) (2021-04-23 to 2021-07-16) | 13 | +11.4% | +4.3% to +16.6% | 0 | 12 | -1.4% | 1 |
| FY21E $6.775 (adjusted EPS guide) (2021-07-23 to 2021-10-22) | 14 | -0.2% | -3.6% to +7.9% | 0 | 4 | -3.0% | 10 |
| FY21E $6.15 (adjusted EPS guide) (2021-10-26 to 2021-12-31) | 10 | -2.8% | -8.4% to -1.5% | 0 | 3 | -3.0% | 7 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | +11.2% | +9.2% to +12.1% | 0 | 3 | -1.3% | 0 |
| latest print Q4 2020 (2021-01-26 to 2021-04-16) | 12 | +4.5% | -1.4% to +6.6% | 0 | 2 | -2.0% | 4 |
| latest print Q1 2021 (2021-04-23 to 2021-07-16) | 13 | +11.4% | +4.3% to +16.6% | 0 | 12 | -1.4% | 1 |
| latest print Q2 2021 (2021-07-23 to 2021-10-22) | 14 | -0.2% | -3.6% to +7.9% | 0 | 4 | -3.0% | 10 |
| latest print Q3 2021 (2021-10-26 to 2021-12-31) | 10 | -2.8% | -8.4% to -1.5% | 0 | 3 | -3.0% | 7 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -1.5% to +21.0%

# KMB 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 259 models of 2022-2026 were built, validated, firewalled, documented, committed and pushed
(retro/README.md, "KMB 2022-2026"). Hypotheses only; none may feed a fact sheet, a builder, an engine or a rule. Tables:
`python3 retro/generators/kmb/findings_tables.py 2022,2023,2024,2025,2026`. Two-year returns exist to 2024-12-20 (155 dates); the 104 later dates are not scored.

## What happened, in one paragraph

The stock went from $143.74 (2022-01-07) to a high of $146.91 (2024-09-06), fell 13% between the weekly dates of 2025-10-31 and 2025-11-07, around the Kenvue agreement, and
stood at $102.83 on 2026-12-18. Of the 155 scored dates none beat SPY, 4 cleared the 15%/yr hurdle (all of September and October 2022) and 73 lost money; the median two-year return was +1.5%, 41 points
behind SPY. The call held on 125: 125 of 129 RICH, 0 of 18 CHEAP, 0 of 8 FAIR. By year: 48 of 52 (2022), 29 of 52 (2023), 48 of 51 (2024).
Landings: BASE 71, BEAR 43, BULL 38, XBULL 3. The deepest fall within two years was 37.3%, from 2024-04-12.

## Observations (hypotheses)

1. **RICH was right because everything lagged.** RICH on every date would have held on 151 of 155. The label did not separate good dates from bad ones.
2. **CHEAP failed on all 18 dates** (2023-09-22 to 2024-01-19): median -6.2%, 57 points behind SPY. FAIR failed on all 8 before them. The price was $119-124, 18-20x guided EPS.
3. **All 26 of those dates rest on the guided margin step of 2023.** The guide of +150 and +170bp was close (the year came in at +150bp), but method r2 carries a step on for two
   more years, so BASE read +16% to +18%/yr. Without the step 7 of the 18 CHEAP dates would have been RICH and 11 FAIR. Known only now; the rule stands.
4. **The ranks inside the range turned over.** The P/E on the EPS in use, its percentile and Ratio B correlate +0.37 to +0.45 with the excess return, the wrong sign, and the tier did not help:
   BUY dates (11) trailed SPY by 57 points, AVOID by 39. Low multiples came late in 2023, just before the longest lag.
5. **Strong signals marked the top again.** The proxy composite correlates -0.62 with the excess return. Gross margin rose 339 to 527bp in the first three quarters of 2023, and the dates on the prints of January to October 2024
   lost 10% to 21% at the median.
6. **A deal ended the period.** Dates from November 2023 on carry the fall of November 2025 in their two-year window; no input could have known it, and it weighs on observations 2 to 4.
7. **The one-year view of 2025 is a little better for CHEAP.** Of the 52 dates with one year, 13 CHEAP returned a median +4.7% (3 beat SPY), 7 FAIR -16.1%, 32 RICH -18.4% (0 beat it).

These are 155 overlapping windows that share one market: a strong index and one deal. Count them as one or two observations.

## What could be used, if it holds elsewhere

- Treat a guided margin recovery as one year's gain, not a growth rate, when reading a CHEAP label. Look at what the class would be without the step.
- For a staple, RICH with a high multiple has been a reason to wait, not a forecast of loss: half of these dates still made money.
- When a company moves its outlook from numbers to words, the models stand on last year's EPS and say less. Read the class with that in mind.

## Tables

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 51 | +10.3% | -8.4% to +35.2% | 3 | 0 | -2.2% | 48 |
| class RICH, legacy tier WATCHLIST (2022-10-07 to 2022-10-07) | 1 | +37.2% | +37.2% to +37.2% | 1 | 0 | +18.9% | 0 |
| FY21E $6.15 (adjusted EPS guide) (2022-01-07 to 2022-01-21) | 3 | -7.8% | -8.4% to -6.8% | 0 | 0 | -9.9% | 3 |
| FY22E $5.8 (EPS guide) (2022-01-27 to 2022-04-14) | 12 | +5.5% | -5.1% to +15.9% | 0 | 0 | +1.0% | 12 |
| FY22E $5.8 (adjusted EPS guide) (2022-04-22 to 2022-12-30) | 37 | +11.5% | -0.1% to +37.2% | 4 | 0 | -1.8% | 33 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | -7.8% | -8.4% to -6.8% | 0 | 0 | -9.9% | 3 |
| latest print Q4 2021 (2022-01-27 to 2022-04-14) | 12 | +5.5% | -5.1% to +15.9% | 0 | 0 | +1.0% | 12 |
| latest print Q1 2022 (2022-04-22 to 2022-07-22) | 14 | +10.8% | -0.1% to +23.1% | 0 | 0 | -5.6% | 14 |
| latest print Q2 2022 (2022-07-27 to 2022-10-21) | 13 | +23.6% | +9.1% to +37.2% | 4 | 0 | +1.5% | 9 |
| latest print Q3 2022 (2022-10-26 to 2022-12-30) | 10 | +10.1% | +2.8% to +20.7% | 0 | 0 | -1.5% | 10 |
3y (52 dates with one): 0 of 52 cleared, 1 beat SPY; range -16.3% to +34.8%

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-07-21) | 29 | +5.9% | -3.2% to +28.4% | 0 | 0 | +0.8% | 29 |
| class FAIR, legacy tier WATCHLIST (2023-07-26 to 2023-08-25) | 5 | +10.0% | +4.0% to +12.5% | 0 | 0 | +6.0% | 0 |
| class FAIR, legacy tier ACCUMULATE (2023-09-01 to 2023-09-15) | 3 | +9.0% | +8.2% to +9.5% | 0 | 0 | +6.2% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2023-09-22 to 2023-12-01) | 6 | +8.0% | -4.6% to +9.7% | 0 | 0 | +10.6% | 0 |
| class CHEAP, legacy tier BUY (2023-10-25 to 2023-12-29) | 9 | -6.4% | -8.7% to +8.4% | 0 | 0 | +7.5% | 0 |
| FY22E $5.8 (adjusted EPS guide) (2023-01-06 to 2023-01-20) | 3 | -1.3% | -2.0% to +1.3% | 0 | 0 | -2.1% | 3 |
| FY23E $5.855 (adjusted EPS guide) (2023-01-26 to 2023-04-21) | 13 | +11.8% | +5.8% to +28.4% | 0 | 0 | +4.3% | 13 |
| FY23E $6.08 (adjusted EPS guide) (2023-04-26 to 2023-07-21) | 13 | +2.0% | -3.2% to +11.2% | 0 | 0 | -0.1% | 13 |
| FY23E $6.306 (adjusted EPS guide) (2023-07-26 to 2023-10-20) | 13 | +9.0% | +4.0% to +12.5% | 0 | 0 | +6.5% | 0 |
| FY23E $6.531 (adjusted EPS guide) (2023-10-25 to 2023-12-29) | 10 | -6.2% | -8.7% to +8.4% | 0 | 0 | +7.5% | 0 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | -1.3% | -2.0% to +1.3% | 0 | 0 | -2.1% | 3 |
| latest print Q4 2022 (2023-01-26 to 2023-04-21) | 13 | +11.8% | +5.8% to +28.4% | 0 | 0 | +4.3% | 13 |
| latest print Q1 2023 (2023-04-26 to 2023-07-21) | 13 | +2.0% | -3.2% to +11.2% | 0 | 0 | -0.1% | 13 |
| latest print Q2 2023 (2023-07-26 to 2023-10-20) | 13 | +9.0% | +4.0% to +12.5% | 0 | 0 | +6.5% | 0 |
| latest print Q3 2023 (2023-10-25 to 2023-12-29) | 10 | -6.2% | -8.7% to +8.4% | 0 | 0 | +7.5% | 0 |
3y (50 dates with one): 0 of 52 cleared, 0 beat SPY; range -23.3% to +5.3%

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-01-19) | 2 | -11.0% | -11.7% to -11.0% | 0 | 0 | +3.7% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2024-01-12 to 2024-01-12) | 1 | -12.9% | -12.9% to -12.9% | 0 | 0 | +1.7% | 0 |
| class RICH, legacy tier WATCHLIST (2024-01-25 to 2024-02-23) | 5 | -4.3% | -10.5% to +0.9% | 0 | 0 | +3.7% | 5 |
| class RICH, legacy tier AVOID (2024-03-01 to 2024-12-20) | 43 | -15.9% | -25.9% to -1.3% | 0 | 0 | -22.5% | 43 |
| FY23E $6.531 (adjusted EPS guide) (2024-01-05 to 2024-01-19) | 3 | -11.7% | -12.9% to -11.0% | 0 | 0 | +2.5% | 0 |
| FY24E $6.57 (last full year, FY23) (2024-01-25 to 2024-12-20) | 48 | -14.8% | -25.9% to +0.9% | 0 | 0 | -20.6% | 48 |
| latest print Q3 2023 (2024-01-05 to 2024-01-19) | 3 | -11.7% | -12.9% to -11.0% | 0 | 0 | +2.5% | 0 |
| latest print Q4 2023 (2024-01-25 to 2024-04-19) | 13 | -10.5% | -16.0% to +0.9% | 0 | 0 | -2.7% | 13 |
| latest print Q1 2024 (2024-04-24 to 2024-07-19) | 13 | -19.3% | -21.7% to -9.8% | 0 | 0 | -16.9% | 13 |
| latest print Q2 2024 (2024-07-24 to 2024-10-18) | 13 | -20.5% | -25.9% to -14.7% | 0 | 0 | -26.1% | 13 |
| latest print Q3 2024 (2024-10-23 to 2024-12-20) | 9 | -12.3% | -15.9% to -10.9% | 0 | 0 | -23.3% | 9 |
3y: none yet

## KMB across 2008-2026 (HINDSIGHT)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py KMB` from the archived models and outcomes; nothing was rebuilt. Labels and
hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 886 scored dates overlap heavily:
they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 231 | 184 (80%) | 46% | +32.5% | +10.1 | 66% |
| FAIR | 23 | 2 (9%) | 42% | +5.8% | -37.1 | 4% |
| RICH | 632 | 411 (65%) | 54% | +11.2% | -12.7 | 29% |
| All | 886 | 597 (67%) |  | +17.0% | -8.1 | 38% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 51.11-68.97 | 52/0/0 | +7.8% | +14.6 | 1 | 41 of 52 |
| 2009 | 43.92-65.87 | 52/1/0 | +32.5% | -8.8 | 27 | 42 of 53 |
| 2010 | 58.86-66.56 | 52/0/0 | +38.5% | +11.0 | 37 | 51 of 52 |
| 2011 | 62.99-73.73 | 38/1/13 | +54.5% | +24.4 | 52 | 39 of 52 |
| 2012 | 71.56-87.34 | 0/0/52 | +46.5% | -2.1 | 48 | 4 of 52 |
| 2013 | 85.10-109.26 | 0/0/53 | +25.5% | -1.9 | 10 | 26 of 53 |
| 2014 | 104.86-118.28 | 0/0/51 | +28.9% | +15.7 | 13 | 8 of 51 |
| 2015 | 103.52-127.30 | 0/0/53 | +17.8% | -5.7 | 1 | 30 of 53 |
| 2016 | 112.35-137.49 | 0/0/52 | -5.5% | -46.5 | 0 | 52 of 52 |
| 2017 | 110.79-133.89 | 0/0/52 | +13.2% | -10.4 | 0 | 46 of 52 |
| 2018 | 100.03-119.71 | 13/0/39 | +37.1% | +17.1 | 34 | 21 of 52 |
| 2019 | 111.44-142.06 | 0/0/52 | +8.4% | -43.5 | 0 | 52 of 52 |
| 2020 | 118.28-158.23 | 0/13/40 | +0.5% | -32.2 | 0 | 38 of 53 |
| 2021 | 128.33-142.92 | 6/0/46 | +2.9% | -0.8 | 0 | 22 of 52 |
| 2022 | 109.59-143.74 | 0/0/52 | +10.4% | -24.3 | 4 | 48 of 52 |
| 2023 | 118.78-145.18 | 15/8/29 | +6.0% | -41.7 | 0 | 29 of 52 |
| 2024 | 118.29-146.91 | 3/0/48 | -14.7% | -54.1 | 0 | 48 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 297 | +33.3% | +10.5 | 71% |
| tier ACCUMULATE | 50 | +25.9% | -10.6 | 34% |
| tier WATCHLIST | 68 | +14.8% | -22.2 | 18% |
| tier AVOID | 471 | +7.7% | -22.3 | 20% |
| price below the EPP floor | 147 | +38.9% | +10.1 | 69% |
| price above the EPP floor | 739 | +10.8% | -11.4 | 32% |
| CHEAP on the highest EPS of the history | 162 | +37.0% | +15.4 | 90% |
| CHEAP on a lower EPS | 69 | +29.0% | -18.6 | 12% |
| label holds in every robustness variant | 702 | +12.9% | -11.8 | 32% |
| label changes in some variant | 184 | +40.8% | +5.5 | 61% |

- **CHEAP added information, in one long period and one short one.** It was right on 184 of 231 dates against 46% for the same call every day. 171 of those rights fall in 2008 to 2011 and 13 in 2018;
  the 24 CHEAP dates of 2021, 2023 and 2024 were all wrong. RICH was right on 65% against 54%, FAIR on 2 of 23.
- **What went wrong each time was the EPS under the multiple.** CHEAP on the highest EPS of the history beat SPY on 90% of 162 dates, CHEAP on a lower EPS on 12% of 69. Those 69 are
  two episodes, October 2008 to 2009 and September 2023 to January 2024, when the EPS in use was still below an earlier peak. The 6 wrong dates of 2021 stood on a record guide that was then cut by 22%.
- **The price ranked the outcomes, the business signals did not.** The entry price has the right sign in 16 of 17 years (-0.75 over all dates), the gap to the EPP floor (-0.53), Ratio B (-0.50) and the P/E
  percentile (-0.41) in 15. The adjusted gap, which sets the class, is right in 8, and the proxy composite has the wrong sign in 13: margins and volumes were strongest near
  the price peaks of 2020 and 2023-2024. Part of the price's rank is only time: SPY and the stock rose together to 2013 and apart after.
- **The tier separated better than the class.** BUY beat SPY on 71% of 297 dates, the other three tiers on 18% to 34%. Below the EPP floor (147 dates, 2008 to 2011) 69% did, above it 32%.
- **The stock itself lagged.** Over all scored dates it returned a median +17.0% in two years, 8 points behind SPY, and since 2019 it beat SPY on 26 of 312 dates. For most of this history the useful call was RICH.
- **Now:** 2026-12-18 is $102.83, RICH with the WATCHLIST tier, 1% under the EPP floor. The class changes to CHEAP if the EPS keep the tissue business, if the outlook in words is read as a number, or on
  a five-year window, and no figure holds Kenvue yet. Price below the floor on an EPS below the history's highest is a mix this history has scored only in 2008 and 2009 (43 dates).

To test elsewhere, not to use here: (1) for a staple, a low multiple counts when the EPS under it is a record, not a recovery; (2) read the tier and the floor before the class; (3) improving
margins are a late sign for the price.
