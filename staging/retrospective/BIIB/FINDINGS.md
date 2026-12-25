# BIIB retrospective findings (hindsight)

Patterns seen in `outcome.json` for the BIIB weekly dates: first the 100 from 2008-02-07 to 2009-12-31, then [2010-2013](#2010-2013-209-dates-2010-01-08-to-2013-12-31). They are **labels and hypotheses**: never feed them back into
the method or the fact sheet. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were committed and
pushed (fee40bbc1c), on 2026-12-25. Every date has its 6-month, 1-, 2- and 3-year horizons; the latest ends in December 2012. No split or dividend falls in these
windows. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). The five
refused dates (2008-01-04 to 2008-02-01) are not scored. Tables from `retro/generators/biib/findings_tables.py 2008,2009`.

## 2008 (47 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-02-07 to 2008-12-26) | 46 | +1.8% | -24.4% to +63.7% | 11 | 26 | -11.0% | 31 |
| class RICH, legacy tier BUY (2008-07-23 to 2008-07-23) | 1 | -25.1% | -25.1% to -25.1% | 0 | 0 | -28.4% | 1 |
| FY08E $2.31 (2008-02-07 to 2008-04-18) | 11 | -7.7% | -17.5% to +1.8% | 0 | 9 | -18.0% | 9 |
| FY08E $2.38 (2008-04-24 to 2008-12-26) | 36 | +11.9% | -25.1% to +63.7% | 11 | 17 | +3.2% | 23 |
| latest print Q4 2007 (2008-02-07 to 2008-04-18) | 11 | -7.7% | -17.5% to +1.8% | 0 | 9 | -18.0% | 9 |
| latest print Q1 2008 (2008-04-24 to 2008-07-18) | 13 | -18.8% | -24.4% to -13.1% | 0 | 1 | -18.2% | 1 |
| latest print Q2 2008 (2008-07-23 to 2008-10-17) | 13 | +13.4% | -25.1% to +34.6% | 1 | 10 | +3.9% | 12 |
| latest print Q3 2008 (2008-10-22 to 2008-12-26) | 10 | +47.4% | +35.4% to +63.7% | 10 | 6 | +24.6% | 10 |

3y (47 dates with one): 32 of 47 cleared, 47 beat SPY; range +6.0% to +179.0%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +90.5% | +25.6% to +181.8% | 50 | 38 | +49.3% | 50 |
| FY08E $2.38 (2009-01-02 to 2009-01-30) | 5 | +38.3% | +30.4% to +40.8% | 4 | 0 | +17.4% | 4 |
| FY09E $2.65 (2009-02-06 to 2009-12-31) | 48 | +97.1% | +25.6% to +181.8% | 46 | 38 | +53.8% | 46 |
| latest print Q3 2008 (2009-01-02 to 2009-01-30) | 5 | +38.3% | +30.4% to +40.8% | 4 | 0 | +17.4% | 4 |
| latest print Q4 2008 (2009-02-06 to 2009-04-09) | 10 | +39.1% | +25.6% to +60.9% | 8 | 0 | +18.0% | 8 |
| latest print Q1 2009 (2009-04-17 to 2009-07-10) | 13 | +96.9% | +65.6% to +141.1% | 13 | 13 | +30.6% | 13 |
| latest print Q2 2009 (2009-07-17 to 2009-10-16) | 14 | +97.1% | +77.5% to +125.7% | 14 | 14 | +56.6% | 14 |
| latest print Q3 2009 (2009-10-21 to 2009-12-31) | 11 | +132.7% | +105.7% to +181.8% | 11 | 11 | +84.1% | 11 |

3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +127.0% to +239.3%

## What the series shows

- **The CHEAP call held on 81 of 99 dates.** 61 cleared the two-year hurdle and 64 beat SPY. But CHEAP on every date would have been right 81 times in 100, so the label itself added nothing here.
- **The year of entry decided the result.** The dates of February to July 2008, at $56 to $71, returned -25% to +2% over two years; those from November 2008 on, at $39.64 to $53.50, returned +26% to +182%. 45 of 2008's 47 dates landed in the BEAR band; in 2009 it was 11 of 53.
- **One date was RICH, and it was right:** 2008-07-23 ($71.38) lost 25.1% in two years, 14.8 points behind SPY, and had the highest price of the series. By the next weekly date, 2008-08-01, the stock was at $50.01: on 2008-07-31 the company had told regulators of two PML cases in patients on TYSABRI. No input could have known that.
- **The first months of 2009 mostly cleared the hurdle (12 of 15 dates to 2009-04-09) but lagged the rebound:** none beat SPY; they trailed it by 2 to 46 points.
- **Three years were good from every date:** all 100 beat SPY; 32 of 2008's 47 dates and all of 2009's cleared the three-year hurdle.
- **Within the CHEAP dates a lower entry price ranked best** (correlation with the two-year return -0.70), then Ratio B (-0.46). The adjusted gap ranked nothing (+0.03), and the proxy composite was the wrong way round (-0.85): it fell in 2009 as growth slowed, just before the best returns.

## Hypotheses to test on other tickers or periods (not rules)

- A CHEAP reading built on one to three years of the stock's own multiples may say little beyond "the price fell".
- Signals set against a decade with a merger in it hardly move; where they do, slowing growth may be a poor guide to the next two years.
- A stock whose growth leans on one new medicine with a known safety risk may need a wider BEAR case than its own P/E range gives.
- Holding to the last numeric guide while the company raises its floor kept the 2008 EPS low ($2.38 against $2.65 reported for the year); it changed one class.

One stock over two years, with overlapping two-year windows: these dates are close to one or two independent observations, not 100.

# 2010-2013 (209 dates, 2010-01-08 to 2013-12-31)

Scored on 2026-12-25, only after the range's build, validation outputs, firewall result and README part were committed and pushed (9f0476bf7). Every date has its 6-month, 1-, 2- and 3-year
horizons; the latest ends in December 2016. No split or dividend falls in these windows. Tables from `retro/generators/biib/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-11-05) | 44 | +158.7% | +101.2% to +194.6% | 44 | 44 | +113.7% | 44 |
| class FAIR, legacy tier BUY (2010-11-12 to 2010-11-26) | 3 | +121.1% | +116.2% to +128.2% | 3 | 3 | +103.6% | 0 |
| class RICH, legacy tier BUY (2010-12-03 to 2010-12-31) | 5 | +124.0% | +117.8% to +131.0% | 5 | 5 | +102.1% | 0 |
| FY09E $2.65 (2010-01-08 to 2010-02-05) | 5 | +120.6% | +113.6% to +127.7% | 5 | 5 | +77.9% | 5 |
| FY10E $3.35 (2010-02-10 to 2010-12-31) | 47 | +152.3% | +101.2% to +194.6% | 47 | 47 | +110.3% | 39 |
| latest print Q3 2009 (2010-01-08 to 2010-02-05) | 5 | +120.6% | +113.6% to +127.7% | 5 | 5 | +77.9% | 5 |
| latest print Q4 2009 (2010-02-10 to 2010-04-16) | 10 | +116.3% | +101.2% to +134.5% | 10 | 10 | +79.5% | 10 |
| latest print Q1 2010 (2010-04-21 to 2010-07-16) | 13 | +176.9% | +141.3% to +194.6% | 13 | 13 | +124.6% | 13 |
| latest print Q2 2010 (2010-07-21 to 2010-10-22) | 14 | +162.6% | +147.3% to +173.7% | 14 | 14 | +118.2% | 14 |
| latest print Q3 2010 (2010-10-27 to 2010-12-31) | 10 | +124.0% | +116.2% to +131.0% | 10 | 10 | +103.5% | 2 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +164.0% to +407.8%

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2011-01-07 to 2011-09-30) | 14 | +139.6% | +116.1% to +158.5% | 14 | 14 | +97.5% | 0 |
| class CHEAP, legacy tier BUY (2011-01-28 to 2011-04-08) | 11 | +147.5% | +130.5% to +164.9% | 11 | 11 | +108.5% | 11 |
| class RICH, legacy tier ACCUMULATE (2011-04-21 to 2011-10-14) | 11 | +130.6% | +103.9% to +140.9% | 11 | 11 | +70.7% | 0 |
| class RICH, legacy tier WATCHLIST (2011-06-24 to 2011-12-30) | 15 | +123.3% | +93.8% to +171.0% | 15 | 15 | +76.9% | 0 |
| class RICH, legacy tier AVOID (2011-10-28 to 2011-10-28) | 1 | +114.3% | +114.3% to +114.3% | 1 | 1 | +64.0% | 0 |
| FY10E $3.35 (2011-01-07 to 2011-01-28) | 4 | +117.3% | +116.1% to +130.5% | 4 | 4 | +106.7% | 1 |
| FY11E $3.94 (2011-02-02 to 2011-12-30) | 48 | +137.8% | +93.8% to +171.0% | 48 | 48 | +85.4% | 10 |
| latest print Q3 2010 (2011-01-07 to 2011-01-28) | 4 | +117.3% | +116.1% to +130.5% | 4 | 4 | +106.7% | 1 |
| latest print Q4 2010 (2011-02-02 to 2011-04-15) | 11 | +147.5% | +137.8% to +164.9% | 11 | 11 | +105.3% | 10 |
| latest print Q1 2011 (2011-04-21 to 2011-07-22) | 14 | +124.4% | +93.8% to +152.4% | 14 | 14 | +63.0% | 0 |
| latest print Q2 2011 (2011-07-27 to 2011-10-21) | 13 | +132.6% | +119.3% to +158.5% | 13 | 13 | +94.4% | 0 |
| latest print Q3 2011 (2011-10-28 to 2011-12-30) | 10 | +153.4% | +107.1% to +171.0% | 10 | 10 | +85.4% | 0 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +167.9% to +410.9%

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2012-01-06 to 2012-12-21) | 24 | +123.5% | +102.5% to +144.5% | 24 | 24 | +98.1% | 0 |
| class RICH, legacy tier AVOID (2012-01-20 to 2012-01-27) | 2 | +151.8% | +151.2% to +151.8% | 2 | 2 | +90.0% | 0 |
| class RICH, legacy tier BUY (2012-02-01 to 2012-06-01) | 12 | +169.1% | +118.6% to +197.0% | 12 | 12 | +102.7% | 0 |
| class RICH, legacy tier ACCUMULATE (2012-04-05 to 2012-12-28) | 14 | +125.1% | +108.6% to +137.8% | 14 | 14 | +100.9% | 0 |
| FY11E $3.94 (2012-01-06 to 2012-01-27) | 4 | +151.2% | +138.1% to +151.8% | 4 | 4 | +89.3% | 0 |
| FY12E $5.51 (2012-02-01 to 2012-10-19) | 38 | +127.4% | +108.6% to +197.0% | 38 | 38 | +98.5% | 0 |
| FY12E $5.68 (2012-10-26 to 2012-12-28) | 10 | +127.8% | +102.5% to +140.6% | 10 | 10 | +114.9% | 0 |
| latest print Q3 2011 (2012-01-06 to 2012-01-27) | 4 | +151.2% | +138.1% to +151.8% | 4 | 4 | +89.3% | 0 |
| latest print Q4 2011 (2012-02-01 to 2012-04-27) | 13 | +163.3% | +114.6% to +197.0% | 13 | 13 | +102.1% | 0 |
| latest print Q1 2012 (2012-05-02 to 2012-07-20) | 12 | +122.8% | +108.6% to +152.0% | 12 | 12 | +93.8% | 0 |
| latest print Q2 2012 (2012-07-25 to 2012-10-19) | 13 | +122.7% | +109.7% to +136.0% | 13 | 13 | +98.1% | 0 |
| latest print Q3 2012 (2012-10-26 to 2012-12-28) | 10 | +127.8% | +102.5% to +140.6% | 10 | 10 | +114.9% | 0 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +79.8% to +283.4%

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2013-01-04 to 2013-02-22) | 7 | +144.5% | +129.5% to +148.2% | 7 | 7 | +118.2% | 0 |
| class RICH, legacy tier WATCHLIST (2013-02-15 to 2013-11-08) | 12 | +51.1% | +24.8% to +167.4% | 11 | 12 | +77.0% | 0 |
| class RICH, legacy tier AVOID (2013-03-28 to 2013-12-31) | 34 | +67.2% | -2.2% to +123.2% | 19 | 21 | +54.8% | 13 |
| FY12E $5.68 (2013-01-04 to 2013-01-25) | 4 | +144.5% | +134.4% to +144.5% | 4 | 4 | +122.2% | 0 |
| FY13E $6.5 (2013-01-29 to 2013-04-19) | 12 | +133.8% | +105.6% to +167.4% | 12 | 12 | +91.2% | 0 |
| FY13E $6.74 (2013-04-26 to 2013-07-19) | 13 | +76.5% | +67.2% to +106.5% | 13 | 13 | +60.8% | 0 |
| FY13E $7.41 (2013-07-26 to 2013-10-25) | 14 | +34.4% | +9.8% to +51.1% | 8 | 10 | +60.9% | 4 |
| FY13E $7.6 (2013-10-29 to 2013-12-31) | 10 | +9.1% | -2.2% to +24.8% | 0 | 1 | +27.4% | 9 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +144.5% | +134.4% to +144.5% | 4 | 4 | +122.2% | 0 |
| latest print Q4 2012 (2013-01-29 to 2013-04-19) | 12 | +133.8% | +105.6% to +167.4% | 12 | 12 | +91.2% | 0 |
| latest print Q1 2013 (2013-04-26 to 2013-07-19) | 13 | +76.5% | +67.2% to +106.5% | 13 | 13 | +60.8% | 0 |
| latest print Q2 2013 (2013-07-26 to 2013-10-25) | 14 | +34.4% | +9.8% to +51.1% | 8 | 10 | +60.9% | 4 |
| latest print Q3 2013 (2013-10-29 to 2013-12-31) | 10 | +9.1% | -2.2% to +24.8% | 0 | 1 | +27.4% | 9 |

3y (53 dates with one): 8 of 53 cleared, 18 beat SPY; range +0.1% to +101.9%

## What 2010-2013 shows

- **The RICH call failed on 138 of its 151 dates.** RICH held on 13, all from 2013-09-27 on. 135 of the 151 cleared the two-year hurdle and 138 beat SPY; the median two-year return after a RICH call was +123%.
- **CHEAP held on all 55 dates** (median +152%), but so would CHEAP on any date to 2013-09-20. Reading CHEAP on every date would have been right 196 times in 209, the model was right 68 times.
- **The stock outran its own history.** 138 dates landed in the XBULL band, 62 in BULL, 9 in BASE and none in BEAR. EPS grew from $3.35 to $5.76 over the range's full years, and the multiple went from 14x to 38x at the same time. A model whose upper case is the stock's own 75th
  percentile multiple cannot see the second part.
- **The legacy tier was the better guide.** 31 of the RICH dates carried a BUY tier: all cleared the hurdle. All 32 ACCUMULATE dates and 50 of 51 WATCHLIST dates did too, but 22 of 37 AVOID dates. Ratio B ranked the two-year return at -0.62, the adjusted gap at +0.59, the price at -0.60.
- **From late 2013 the caution was right.** The ten dates after the Q3 2013 print returned -2% to +25% over two years, none cleared the hurdle, and one beat SPY. Over three years only 8 of 2013's 53 dates cleared, against every date of 2010-2012.
- **The excluded years decided the label.** With 2004-2006 in the history, 140 to 154 of these classes would have been CHEAP or FAIR, which would have scored far better. That is no reason to change the rule: keeping them rests on multiples of 60x to 970x on EPS cut by the merger and purchased research, and the better score
  would come from the wrong reason.

## Hypotheses from 2010-2013 to test on other tickers or periods (not rules)

- When a history starts in a trough of the multiple, RICH says "above the last few years", not "expensive"; a window under about seven years may deserve less weight in the class.
- Where the class says RICH and the tier says BUY, the tier may be the one to follow.
- RICH near the top of the range together with AVOID, on a multiple far above every earlier one, may be the only form of the call worth acting on.
- Guides given only as floors by a company that then beats them leave the year's EPS too low; reading them as points moved 27 classes, all to the side that proved right here.
- Growth signals set against a merger decade read normal growth as BEAR; on this stock that cost calls.

One stock over four years, with overlapping two-year windows and one long rise: these are two or three independent observations, not 209.
