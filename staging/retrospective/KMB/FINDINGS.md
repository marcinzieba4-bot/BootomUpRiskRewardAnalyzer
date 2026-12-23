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
