# BIIB retrospective findings (hindsight)

Patterns seen in `outcome.json` for the BIIB weekly dates: first the 100 from 2008-02-07 to 2009-12-31, then [2010-2013](#2010-2013-209-dates-2010-01-08-to-2013-12-31), [2014-2017](#2014-2017-208-dates-2014-01-10-to-2017-12-29) [2018-2021](#2018-2021-209-dates-2018-01-05-to-2021-12-31), [2022-2026](#2022-2026-259-dates-2022-01-07-to-2026-12-18) and, over all of them, [2008-2026](#across-2008-2026-985-dates). They are **labels and hypotheses**: never feed them back into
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

# 2014-2017 (208 dates, 2014-01-10 to 2017-12-29)

Scored on 2026-12-25, only after the range's build, validation outputs, firewall result and README part were committed and pushed (38c7eb9e3). Every date has its 6-month, 1-, 2- and 3-year
horizons; the latest ends in December 2020. Tables from `retro/generators/biib/findings_tables.py 2014,2015,2016,2017`.

**A known gap in these returns:** the Bioverativ share distributed on 2017-02-01 (one for two) is not in Yahoo's data, so every window that crosses 2017-02-02 is too low: the two-year ones of the 104 dates from 2015-02-06 to 2017-01-27. BIIB closed at $281.69
the day before and $264.23 the day after, $17.46 less, which is 4 to 8 points of return on these dates (a rough size: it holds that day's market move too). With it, about six more CHEAP dates would hold. The picture below does not change.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-03-21) | 11 | -18.0% | -24.7% to -6.3% | 0 | 0 | +4.0% | 11 |
| class RICH, legacy tier WATCHLIST (2014-03-28 to 2014-07-18) | 11 | -14.4% | -29.4% to -7.6% | 0 | 0 | -6.3% | 11 |
| class RICH, legacy tier ACCUMULATE (2014-04-11 to 2014-04-11) | 1 | -3.2% | -3.2% to -3.2% | 0 | 0 | +15.7% | 1 |
| class FAIR, legacy tier ACCUMULATE (2014-04-24 to 2014-05-23) | 5 | -5.7% | -11.6% to -3.0% | 0 | 0 | +5.5% | 0 |
| class FAIR, legacy tier BUY (2014-07-24 to 2014-12-26) | 16 | -7.8% | -22.7% to -3.2% | 0 | 0 | -16.8% | 0 |
| class CHEAP, legacy tier BUY (2014-10-17 to 2014-11-28) | 7 | -4.9% | -11.7% to +5.3% | 0 | 0 | -9.0% | 0 |
| FY13E $7.6 (2014-01-10 to 2014-01-24) | 3 | -8.1% | -11.4% to -6.3% | 0 | 0 | +17.5% | 3 |
| FY14E $9.84 (2014-01-30 to 2014-04-17) | 12 | -16.4% | -24.7% to -3.2% | 0 | 0 | +8.1% | 12 |
| FY14E $9.9 (2014-04-24 to 2014-07-18) | 13 | -11.6% | -29.4% to -3.0% | 0 | 0 | -6.2% | 8 |
| FY14E $11.4 (2014-07-24 to 2014-10-17) | 13 | -6.8% | -14.6% to -3.2% | 0 | 0 | -16.0% | 0 |
| FY14E $12.1 (2014-10-23 to 2014-12-26) | 10 | -8.0% | -22.7% to +5.3% | 0 | 0 | -12.9% | 0 |
| latest print Q3 2013 (2014-01-10 to 2014-01-24) | 3 | -8.1% | -11.4% to -6.3% | 0 | 0 | +17.5% | 3 |
| latest print Q4 2013 (2014-01-30 to 2014-04-17) | 12 | -16.4% | -24.7% to -3.2% | 0 | 0 | +8.1% | 12 |
| latest print Q1 2014 (2014-04-24 to 2014-07-18) | 13 | -11.6% | -29.4% to -3.0% | 0 | 0 | -6.2% | 8 |
| latest print Q2 2014 (2014-07-24 to 2014-10-17) | 13 | -6.8% | -14.6% to -3.2% | 0 | 0 | -16.0% | 0 |
| latest print Q3 2014 (2014-10-23 to 2014-12-26) | 10 | -8.0% | -22.7% to +5.3% | 0 | 0 | -12.9% | 0 |

3y (51 dates with one): 0 of 51 cleared, 0 beat SPY; range -22.8% to +12.3%

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2015-01-02 to 2015-07-17) | 17 | -31.1% | -37.3% to -12.7% | 0 | 0 | -29.3% | 0 |
| class CHEAP, legacy tier BUY (2015-01-30 to 2015-12-31) | 31 | +4.0% | -33.9% to +23.2% | 0 | 0 | -4.6% | 0 |
| class FAIR, legacy tier ACCUMULATE (2015-03-06 to 2015-04-17) | 4 | -34.7% | -36.7% to -29.2% | 0 | 0 | -32.3% | 0 |
| class RICH, legacy tier WATCHLIST (2015-03-20 to 2015-03-20) | 1 | -42.3% | -42.3% to -42.3% | 0 | 0 | -40.3% | 1 |
| FY14E $12.1 (2015-01-02 to 2015-01-23) | 4 | -17.1% | -22.8% to -12.7% | 0 | 0 | -18.1% | 0 |
| FY15E $15.7 (2015-01-30 to 2015-07-17) | 25 | -32.9% | -42.3% to -28.8% | 0 | 0 | -29.5% | 1 |
| FY15E $14.5 (2015-07-24 to 2015-10-16) | 13 | +1.1% | -9.8% to +23.2% | 0 | 0 | -6.0% | 0 |
| FY15E $14.8 (2015-10-22 to 2015-12-31) | 11 | +8.7% | +4.0% to +22.1% | 0 | 0 | -1.1% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | -17.1% | -22.8% to -12.7% | 0 | 0 | -18.1% | 0 |
| latest print Q4 2014 (2015-01-30 to 2015-04-17) | 12 | -29.2% | -42.3% to -28.8% | 0 | 0 | -31.1% | 1 |
| latest print Q1 2015 (2015-04-24 to 2015-07-17) | 13 | -32.9% | -37.3% to -29.5% | 0 | 0 | -28.5% | 0 |
| latest print Q2 2015 (2015-07-24 to 2015-10-16) | 13 | +1.1% | -9.8% to +23.2% | 0 | 0 | -6.0% | 0 |
| latest print Q3 2015 (2015-10-22 to 2015-12-31) | 11 | +8.7% | +4.0% to +22.1% | 0 | 0 | -1.1% | 0 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -41.2% to +28.0%

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2016-01-08 to 2016-12-30) | 52 | +10.5% | -7.0% to +42.3% | 3 | 1 | +9.3% | 3 |
| FY15E $14.8 (2016-01-08 to 2016-01-22) | 3 | +22.9% | +17.5% to +29.3% | 0 | 0 | +7.1% | 0 |
| FY16E $17 (2016-01-28 to 2016-07-15) | 25 | +9.6% | -7.0% to +42.3% | 3 | 1 | +13.6% | 3 |
| FY16E $18.2 (2016-07-22 to 2016-12-30) | 24 | +10.5% | -2.4% to +24.6% | 0 | 0 | +5.6% | 0 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +22.9% | +17.5% to +29.3% | 0 | 0 | +7.1% | 0 |
| latest print Q4 2015 (2016-01-28 to 2016-04-15) | 12 | +10.1% | -4.9% to +38.3% | 1 | 0 | +14.0% | 1 |
| latest print Q1 2016 (2016-04-22 to 2016-07-15) | 13 | +7.8% | -7.0% to +42.3% | 2 | 1 | +13.6% | 2 |
| latest print Q2 2016 (2016-07-22 to 2016-10-21) | 14 | +11.9% | +8.9% to +24.6% | 0 | 0 | +2.8% | 0 |
| latest print Q3 2016 (2016-10-27 to 2016-12-30) | 10 | +4.9% | -2.4% to +12.9% | 0 | 0 | +9.3% | 0 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -29.9% to +29.9%

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2017-01-06 to 2017-12-29) | 48 | -10.1% | -31.5% to +25.0% | 0 | 2 | +8.2% | 2 |
| class FAIR, legacy tier BUY (2017-09-08 to 2017-09-08) | 1 | -31.2% | -31.2% to -31.2% | 0 | 0 | -14.0% | 0 |
| class RICH, legacy tier BUY (2017-10-06 to 2017-10-20) | 3 | -33.9% | -34.9% to -31.6% | 0 | 0 | -20.2% | 3 |
| FY16E $18.2 (2017-01-06 to 2017-01-20) | 3 | +17.0% | +7.9% to +20.2% | 0 | 0 | +9.9% | 0 |
| FY17E $18.4 (2017-01-27 to 2017-07-21) | 26 | -11.2% | -21.1% to +25.0% | 0 | 2 | +14.7% | 2 |
| FY17E $17.4 (2017-07-26 to 2017-12-29) | 23 | -16.9% | -34.9% to -3.2% | 0 | 0 | -14.4% | 3 |
| latest print Q3 2016 (2017-01-06 to 2017-01-20) | 3 | +17.0% | +7.9% to +20.2% | 0 | 0 | +9.9% | 0 |
| latest print Q4 2016 (2017-01-27 to 2017-04-21) | 13 | +12.2% | -21.1% to +25.0% | 0 | 2 | +14.3% | 2 |
| latest print Q1 2017 (2017-04-26 to 2017-07-21) | 13 | -13.8% | -18.3% to -8.3% | 0 | 0 | +17.7% | 0 |
| latest print Q2 2017 (2017-07-26 to 2017-10-20) | 13 | -26.3% | -34.9% to -16.0% | 0 | 0 | -12.5% | 3 |
| latest print Q3 2017 (2017-10-25 to 2017-12-29) | 10 | -5.8% | -10.1% to -3.2% | 0 | 0 | -15.6% | 0 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -24.4% to +25.5%

## What 2014-2017 shows

- **CHEAP failed on 133 of its 138 dates.** The median two-year return after a CHEAP call was +3.5% (from -34% to +42%); 3 dates cleared the hurdle and 3 beat SPY. It is the reverse of 2010-2013, where RICH failed on 138 of 151.
- **RICH held on all 27 dates** (median -20%), but so would RICH on almost any date: only 3 of the 208 cleared the hurdle and 129 lost money. The order was right even so: CHEAP +3.5%, FAIR -17%, RICH -20%.
- **The multiple fell while EPS grew.** GAAP EPS went from $7.81 (2013) to $16.93 (2016) and the share from about $300 to $319 over the range. 160 dates landed in the BEAR band, 48 in BASE and none above it.
- **The CHEAP calls rested on the BULL case**: 27% or more EPS growth a year, the decade's rate, at the 75th percentile of the stock's own multiples. The company was guiding to 2% to 19%. Rule R1 has no way to say that growth has slowed.
- **The tier was no better here.** BUY stood on 175 dates and cleared the hurdle on 3. Ratio B ranked the two-year return at -0.55, the adjusted gap at +0.63, the price at -0.66: they order the dates, but their level was far too kind.
- **The guide cut of 2015-07-24 was not the bottom for the call.** The 13 dates after it returned -10% to +23% over two years, none cleared the hurdle.
- **The excluded years again decided part of the labels** (53 to 66 classes, all to the cheaper side). This time the change would have scored worse, as it would have scored better in 2010-2013: the exclusion has no systematic effect on the hit rate.

## Hypotheses from 2014-2017 to test on other tickers or periods (not rules)

- When the guided EPS growth is far below the decade's EPS CAGR, a CHEAP class may only say that the past was better.
- A class from the stock's own multiples works as a ranking inside a period and fails as a level when the multiple is on a long slide: 2010-2013 and 2014-2017 are the two halves of one round trip (14x to 40x and back).
- CHEAP and BUY on every date for two years may be a warning that the model's upper cases are stale, not a stronger signal.
- Growth that leans on one medicine (TECFIDERA) may deserve a check of its own quarterly path before the decade's rate is carried forward.

One stock over four years, with overlapping two-year windows and one long de-rating: these are two or three independent observations, not 208.

# 2018-2021 (209 dates, 2018-01-05 to 2021-12-31)

Scored on 2026-12-25, only after the point-in-time build, validation outputs, README section and firewall result were committed and pushed (2fc7b5234). Every date has its 6-month, 1-, 2- and 3-year horizons; the latest ends on 2024-12-30.
No split, dividend or distribution falls in these windows, and none crosses 2017-02-02. The hurdle is +32.2% over two years. Tables from `retro/generators/biib/findings_tables.py 2018,2019,2020,2021`. Labels and hypotheses only.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2018-01-05 to 2018-01-19) | 2 | -15.1% | -16.6% to -15.1% | 0 | 0 | -23.1% | 2 |
| class CHEAP, legacy tier BUY (2018-01-12 to 2018-12-28) | 50 | -12.3% | -29.0% to +29.0% | 0 | 8 | -9.4% | 8 |
| FY17E $17.4 (2018-01-05 to 2018-01-19) | 3 | -15.1% | -16.6% to -11.7% | 0 | 0 | -23.1% | 2 |
| FY18E $22.7 (2018-01-26 to 2018-07-20) | 26 | +6.4% | -24.5% to +29.0% | 0 | 8 | -7.6% | 8 |
| FY18E $22.1 (2018-07-25 to 2018-12-28) | 23 | -19.2% | -29.0% to -11.5% | 0 | 0 | -13.2% | 0 |
| latest print Q3 2017 (2018-01-05 to 2018-01-19) | 3 | -15.1% | -16.6% to -11.7% | 0 | 0 | -23.1% | 2 |
| latest print Q4 2017 (2018-01-26 to 2018-04-20) | 13 | +8.4% | -24.4% to +29.0% | 0 | 7 | -9.4% | 7 |
| latest print Q1 2018 (2018-04-25 to 2018-07-20) | 13 | -0.7% | -24.5% to +16.2% | 0 | 1 | -6.1% | 1 |
| latest print Q2 2018 (2018-07-25 to 2018-10-19) | 13 | -18.7% | -29.0% to -11.9% | 0 | 0 | -16.6% | 0 |
| latest print Q3 2018 (2018-10-24 to 2018-12-28) | 10 | -22.0% | -28.0% to -11.5% | 0 | 0 | -8.5% | 0 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -29.4% to +30.4%

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-12-27) | 52 | +19.4% | -25.4% to +78.4% | 14 | 4 | +17.7% | 14 |
| FY18E $22.1 (2019-01-04 to 2019-01-25) | 4 | -18.3% | -23.7% to -18.2% | 0 | 0 | -14.7% | 0 |
| FY19E $27.1 (2019-01-30 to 2019-07-19) | 25 | +19.4% | -21.1% to +78.4% | 7 | 4 | +18.4% | 7 |
| FY19E $30 (2019-07-24 to 2019-12-27) | 23 | +24.3% | -25.4% to +56.7% | 7 | 0 | +16.8% | 7 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | -18.3% | -23.7% to -18.2% | 0 | 0 | -14.7% | 0 |
| latest print Q4 2018 (2019-01-30 to 2019-04-18) | 12 | -12.3% | -21.1% to +25.7% | 0 | 0 | -9.5% | 0 |
| latest print Q1 2019 (2019-04-25 to 2019-07-19) | 13 | +40.2% | +14.2% to +78.4% | 7 | 4 | +19.1% | 7 |
| latest print Q2 2019 (2019-07-24 to 2019-10-18) | 13 | +34.9% | +22.6% to +56.7% | 7 | 0 | +26.0% | 7 |
| latest print Q3 2019 (2019-10-23 to 2019-12-27) | 10 | -15.7% | -25.4% to -3.7% | 0 | 0 | -2.9% | 0 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -40.2% to +22.8%

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2020-01-03 to 2020-12-31) | 53 | -23.7% | -38.3% to +25.2% | 0 | 8 | -11.9% | 8 |
| FY19E $30 (2020-01-03 to 2020-01-24) | 4 | -16.2% | -20.6% to -16.1% | 0 | 0 | +1.1% | 0 |
| FY20E $30.5 (2020-01-31 to 2020-07-17) | 25 | -31.6% | -38.3% to -16.2% | 0 | 0 | -10.7% | 0 |
| FY20E $33 (2020-07-23 to 2020-10-16) | 13 | -23.7% | -29.4% to -3.8% | 0 | 0 | -17.8% | 0 |
| FY20E $26 (2020-10-22 to 2020-12-31) | 11 | +14.2% | -14.3% to +25.2% | 0 | 8 | -8.5% | 8 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | -16.2% | -20.6% to -16.1% | 0 | 0 | +1.1% | 0 |
| latest print Q4 2019 (2020-01-31 to 2020-04-17) | 12 | -33.1% | -38.0% to -16.2% | 0 | 0 | -8.5% | 0 |
| latest print Q1 2020 (2020-04-23 to 2020-07-17) | 13 | -29.2% | -38.3% to -18.1% | 0 | 0 | -10.7% | 0 |
| latest print Q2 2020 (2020-07-23 to 2020-10-16) | 13 | -23.7% | -29.4% to -3.8% | 0 | 0 | -17.8% | 0 |
| latest print Q3 2020 (2020-10-22 to 2020-12-31) | 11 | +14.2% | -14.3% to +25.2% | 0 | 8 | -8.5% | 8 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -24.4% to +12.2%

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2021-01-08 to 2021-12-31) | 52 | -2.4% | -23.6% to +16.1% | 0 | 14 | -9.2% | 14 |
| FY20E $26 (2021-01-08 to 2021-01-29) | 4 | +6.1% | +2.6% to +10.6% | 0 | 1 | -14.0% | 1 |
| FY21E $24.8 (2021-02-04 to 2021-12-31) | 48 | -4.5% | -23.6% to +16.1% | 0 | 13 | -9.1% | 13 |
| latest print Q3 2020 (2021-01-08 to 2021-01-29) | 4 | +6.1% | +2.6% to +10.6% | 0 | 1 | -14.0% | 1 |
| latest print Q4 2020 (2021-02-04 to 2021-04-16) | 11 | -0.2% | -3.6% to +6.9% | 0 | 2 | -12.2% | 2 |
| latest print Q1 2021 (2021-04-23 to 2021-07-16) | 13 | +4.9% | -23.4% to +16.1% | 0 | 7 | -9.4% | 7 |
| latest print Q2 2021 (2021-07-23 to 2021-10-15) | 13 | -15.1% | -23.6% to -6.7% | 0 | 0 | -16.8% | 0 |
| latest print Q3 2021 (2021-10-21 to 2021-12-31) | 11 | -4.5% | -16.9% to +9.6% | 0 | 4 | +13.3% | 4 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -43.1% to +2.2%

## What 2018-2021 shows

- **CHEAP failed on 163 of its 207 dates.** The median two-year return after a CHEAP call was -11.5% (from -38% to +78%); 14 dates cleared the hurdle and 34 beat SPY. 131 of all 209 dates lost money. With 2014-2017 that is 49 hits on 345 CHEAP calls in eight years.
- **The two RICH dates held** (-15% and -17%). Two dates in January 2018 prove nothing.
- **The label carried no information.** One class and one tier stood on almost every date, so only the levels could rank them: the price ranked the two-year return at -0.74, Ratio B at -0.39, the adjusted gap at +0.44.
- **The only stretch that paid followed the end of the trials.** The 31 dates from 2019-03-22 to 2019-10-18, at $217 to $242, returned +28% at the median, and all 14 dates over the hurdle are there. The six dates before the stop lost 12% to 21%, the 15 after the revival lost 4% to 25%.
- **Buying the jumps lost.** The 13 dates from 2021-06-11 to 2021-09-03, after the approval, lost 14% to 24%; 2020-11-06, a jump of 30% on a week's news, lost 14%.
- **The EPS that stood for 2021 mattered.** Read on the last four quarters' EPS, the 30 dates from 2021-06-11 would have been RICH, and 26 of them would have held. This is known only now, and the rule stays as it is.
- **The floor did not hold as one.** 178 dates were below the EPP floor and returned -5% at the median; the 31 above it, -20%. The order was right and the level far too kind.
- **BULL never came.** 159 dates landed in the BEAR band, 50 in BASE and none above, while BULL grew EPS 18% to 27% a year. GAAP EPS peaked in 2019.

## Hypotheses from 2018-2021 to test on other tickers or periods (not rules)

- A CHEAP class on every date for three years or more may mark a business whose earnings are about to fall, not a price that is wrong.
- When the revenue guide is negative, a BULL case at the decade's EPS rate may need a second look before a BUY is read as one.
- When a company stops giving a GAAP range and its own measure points far down, last year's EPS may be a poor anchor; the last four quarters may do better.
- For a company with one binary trial, entries after a failure may do better than entries after good news. One stock and one drug: a single observation.

One stock over four years, with overlapping two-year windows and three jumps on one medicine: these are a few independent observations, not 209.

# 2022-2026 (259 dates, 2022-01-07 to 2026-12-18)

Scored on 2026-12-25 on closes to 2026-12-24, only after the point-in-time build, validation outputs, README section and firewall result were committed and pushed (84ae57b25). The 155 dates to 2024-12-20 have a two-year horizon,
the 207 to 2025-12-19 a one-year horizon, the 233 to 2026-06-18 a six-month horizon. No split, dividend or distribution falls in these windows. The hurdle is +32.2% over two years. Tables from
`retro/generators/biib/findings_tables.py 2022,2023,2024,2025,2026`. Labels and hypotheses only.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-01-28) | 4 | +10.9% | +3.7% to +13.4% | 0 | 2 | +19.7% | 2 |
| class RICH, legacy tier AVOID (2022-02-04 to 2022-12-30) | 39 | -4.6% | -48.0% to +12.3% | 0 | 0 | +9.9% | 39 |
| class RICH, legacy tier WATCHLIST (2022-03-11 to 2022-09-23) | 9 | +13.2% | -1.0% to +16.4% | 0 | 0 | +22.8% | 9 |
| FY21E $24.8 (2022-01-07 to 2022-01-28) | 4 | +10.9% | +3.7% to +13.4% | 0 | 2 | +19.7% | 2 |
| FY22E $10.4 (2022-02-04 to 2022-12-30) | 48 | +2.0% | -48.0% to +16.4% | 0 | 0 | +14.5% | 48 |
| latest print Q3 2021 (2022-01-07 to 2022-01-28) | 4 | +10.9% | +3.7% to +13.4% | 0 | 2 | +19.7% | 2 |
| latest print Q4 2021 (2022-02-04 to 2022-04-29) | 13 | +4.4% | -7.6% to +16.4% | 0 | 0 | +24.3% | 13 |
| latest print Q1 2022 (2022-05-04 to 2022-07-15) | 11 | +10.0% | +2.1% to +16.0% | 0 | 0 | +20.3% | 11 |
| latest print Q2 2022 (2022-07-21 to 2022-10-21) | 14 | -4.2% | -31.0% to +5.8% | 0 | 0 | +9.0% | 14 |
| latest print Q3 2022 (2022-10-26 to 2022-12-30) | 10 | -45.2% | -48.0% to -35.2% | 0 | 0 | -25.2% | 10 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -47.5% to -27.3%

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-02-10) | 6 | -48.7% | -50.8% to -45.1% | 0 | 0 | -29.3% | 6 |
| class CHEAP, legacy tier BUY (2023-02-16 to 2023-12-29) | 42 | -47.6% | -60.4% to -23.8% | 0 | 0 | -42.5% | 0 |
| class RICH, legacy tier ACCUMULATE (2023-05-05 to 2023-05-05) | 1 | -61.7% | -61.7% to -61.7% | 0 | 0 | -44.4% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2023-05-12 to 2023-05-12) | 1 | -59.8% | -59.8% to -59.8% | 0 | 0 | -43.5% | 0 |
| class FAIR, legacy tier ACCUMULATE (2023-05-19 to 2023-06-09) | 2 | -56.6% | -58.0% to -56.6% | 0 | 0 | -44.0% | 0 |
| FY22E $10.4 (2023-01-06 to 2023-02-10) | 6 | -48.7% | -50.8% to -45.1% | 0 | 0 | -29.3% | 6 |
| FY23E $20.9 (2023-02-16 to 2023-12-29) | 46 | -48.0% | -61.7% to -23.8% | 0 | 0 | -42.9% | 1 |
| latest print Q3 2022 (2023-01-06 to 2023-02-10) | 6 | -48.7% | -50.8% to -45.1% | 0 | 0 | -29.3% | 6 |
| latest print Q4 2022 (2023-02-16 to 2023-04-21) | 10 | -47.7% | -60.4% to -41.3% | 0 | 0 | -29.3% | 0 |
| latest print Q1 2023 (2023-04-26 to 2023-07-21) | 13 | -56.3% | -61.7% to -52.3% | 0 | 0 | -43.5% | 1 |
| latest print Q2 2023 (2023-07-26 to 2023-11-03) | 15 | -45.4% | -53.2% to -35.9% | 0 | 0 | -44.0% | 0 |
| latest print Q3 2023 (2023-11-09 to 2023-12-29) | 8 | -27.8% | -32.3% to -23.8% | 0 | 0 | -40.5% | 0 |

3y (51 dates with one): 0 of 52 cleared, 0 beat SPY; range -42.1% to +25.4%

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-02-09) | 6 | -26.5% | -34.2% to -19.6% | 0 | 0 | -41.4% | 0 |
| class RICH, legacy tier AVOID (2024-02-14 to 2024-12-20) | 45 | -4.3% | -17.2% to +104.0% | 9 | 9 | -20.5% | 36 |
| FY23E $20.9 (2024-01-05 to 2024-02-09) | 6 | -26.5% | -34.2% to -19.6% | 0 | 0 | -41.4% | 0 |
| FY24E $7.97 (2024-02-14 to 2024-12-20) | 45 | -4.3% | -17.2% to +104.0% | 9 | 9 | -20.5% | 36 |
| latest print Q3 2023 (2024-01-05 to 2024-02-09) | 6 | -26.5% | -34.2% to -19.6% | 0 | 0 | -41.4% | 0 |
| latest print Q4 2023 (2024-02-14 to 2024-04-19) | 10 | -13.0% | -17.2% to -8.8% | 0 | 0 | -31.0% | 10 |
| latest print Q1 2024 (2024-04-25 to 2024-07-26) | 14 | -12.2% | -16.3% to -4.2% | 0 | 0 | -26.0% | 14 |
| latest print Q2 2024 (2024-08-02 to 2024-10-25) | 13 | +10.0% | -1.3% to +38.0% | 1 | 1 | -7.1% | 12 |
| latest print Q3 2024 (2024-10-31 to 2024-12-20) | 8 | +64.5% | +43.5% to +104.0% | 8 | 8 | +27.2% | 0 |

3y: none yet

## 2025 and 2026 (no two-year horizon yet)

One year on, the 45 dates from 2025-02-13 to 2025-12-19 returned +23% to +73% (median +54%), and all 45 beat SPY: 34 were CHEAP, 6 FAIR, 5 RICH.

## What 2022-2026 shows

- **RICH held on 91 of 100 dates, CHEAP on 2 of 53.** The median two-year return after a CHEAP call was -45% (49 of 53 lost money), after a RICH call -4%. The share fell from $318.06 (2023-05-05) to $115.17 (2025-04-11): 107 of the 155 scored dates lost money.
- **The CHEAP calls of 2023 rested on one year of gains.** From 2023-02-16 to 2024-02-09 the model valued FY22's $20.87, which holds $662.8M of net one-off gains. All 52 dates lost 20% to 62% over two years. With FY2022 left out, its 49 CHEAP
  dates would have read RICH, and all would have held. This is known only now, and the rule stays as it is.
- **The mirror case came a year later.** In 2024 FY23's $7.97, cut by Reata's costs, made every date RICH. That held for 36 of the 45 scored dates and failed for the last 9 (from 2024-10-25 on), which returned +38% to +104%.
- **The 2025 turn was called CHEAP, so far.** FY24's $11.18 gave 34 CHEAP dates in 2025; all of them beat SPY over the first year. Their two-year horizon ends in 2027.
- **Inside the range only the price ranked well** (-0.93 with the two-year return). Ratio B (+0.23) and the adjusted gap (-0.23) had the wrong sign, because the anchor year moves them more than the price does.
- **The floor failed again.** The 31 scored dates below the EPP floor were the four of January 2022 and 27 of the 2023 group: none of the 27 beat SPY.
- **The jump on lecanemab's trial (2022-09-23, $197.78, to 2022-09-30, $267.00) was given back.** The dates of October to December 2022 lost 28% to 48% over two years. As in 2021, buying good news on an Alzheimer's medicine lost.

## Hypotheses from 2022-2026 to test on other tickers or periods (not rules)

- When a class flips on the day a 10-K moves the anchor year, and the price has not moved, neither class is a call. Compare the class on two anchors before reading it.
- A CHEAP class whose anchor year holds large net one-off gains, although under the one-off test, may need the EPS without them beside it.
- For a company that guides non-GAAP EPS only for years, the rollover rule makes one-off items the main driver of the label.
- After four years of losses against the index, a RICH class on a year cut by acquisition costs may miss the turn.

One stock over three scored years, with overlapping two-year windows: these are one or two independent observations, not 155.

# Across 2008-2026 (985 dates)

Hindsight. Numbers from `python3 retro/tools/all_years_summary.py BIIB`; `--check` proves the tables. 881 dates, 2008-02-07 to 2024-12-20, are scored over two years. "The same call on every date" is what a fixed label would have scored: a label has to beat it.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 552 | 187 (34%) | 38% | +3.1% | -21.5 | 29% |
| FAIR | 48 | 0 (0%) | 20% | -17.0% | -32.0 | 6% |
| RICH | 281 | 134 (48%) | 62% | +38.0% | +12.4 | 52% |
| All | 881 | 321 (36%) |  | +5.5% | -18.5 | 35% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 39.64-71.38 | 46/0/1 | +1.1% | +3.5 | 11 | 32 of 47 |
| 2009 | 42.13-53.50 | 53/0/0 | +90.5% | +62.5 | 50 | 50 of 53 |
| 2010 | 46.22-68.14 | 44/3/5 | +144.3% | +122.3 | 52 | 44 of 52 |
| 2011 | 65.08-118.72 | 11/0/41 | +134.6% | +101.0 | 52 | 11 of 52 |
| 2012 | 115.50-154.57 | 0/0/52 | +127.8% | +81.2 | 52 | 0 of 52 |
| 2013 | 143.79-290.97 | 0/0/53 | +71.5% | +40.6 | 37 | 13 of 53 |
| 2014 | 274.00-360.67 | 7/21/23 | -8.7% | -23.5 | 0 | 23 of 51 |
| 2015 | 269.16-475.98 | 31/21/1 | -19.3% | -36.2 | 0 | 1 of 53 |
| 2016 | 229.02-319.18 | 52/0/0 | +10.3% | -25.5 | 3 | 3 of 52 |
| 2017 | 250.09-338.10 | 48/1/3 | -11.5% | -35.5 | 0 | 5 of 52 |
| 2018 | 257.65-383.83 | 50/0/2 | -13.8% | -38.0 | 0 | 10 of 52 |
| 2019 | 216.71-337.42 | 52/0/0 | +19.2% | -29.6 | 14 | 14 of 52 |
| 2020 | 241.43-342.55 | 53/0/0 | -23.7% | -51.9 | 0 | 8 of 53 |
| 2021 | 223.92-396.64 | 52/0/0 | -3.0% | -6.2 | 0 | 14 of 52 |
| 2022 | 196.03-305.15 | 4/0/48 | +2.4% | -36.1 | 0 | 50 of 52 |
| 2023 | 224.65-318.06 | 43/2/7 | -48.5% | -97.7 | 0 | 7 of 52 |
| 2024 | 146.47-257.88 | 6/0/45 | -8.9% | -44.3 | 9 | 36 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 625 | +2.6% | -20.8 | 31% |
| tier ACCUMULATE | 46 | +122.8% | +80.2 | 70% |
| tier WATCHLIST | 72 | +111.0% | +71.0 | 71% |
| tier AVOID | 138 | +2.0% | -27.8 | 24% |
| price below the EPP floor | 233 | -7.0% | -24.3 | 19% |
| price above the EPP floor | 648 | +10.0% | -14.8 | 41% |
| CHEAP on the highest EPS of the history | 411 | +11.1% | -18.1 | 33% |
| CHEAP on a lower EPS | 141 | -23.2% | -47.8 | 17% |
| label holds in every robustness variant | 615 | +9.8% | -13.6 | 35% |
| label changes in some variant | 266 | -7.7% | -23.6 | 35% |

- **No label beat a fixed one.** CHEAP was right on 34% of its dates against 38% for CHEAP on every date; RICH on 48% against 62%; FAIR never. 321 of 881 calls were right (36%).
- **The order was upside down.** RICH returned +38% over two years at the median, CHEAP +3%. The reason is the calendar: RICH stood through the best years (2011 to 2013), CHEAP through most of the ten years after the peak of 2015.
- **Inside a year the signals ranked, across years they did not.** The entry price, the P/E percentile, the EPP gap and Ratio B had the right sign in all 17 scored years, the adjusted gap in 16. Over all dates only the price still did (-0.73);
  the P/E percentile (+0.11), the EPP gap (+0.26) and the adjusted gap (-0.03) lost it. The level of a multiple against its own past said little about this stock; its direction within the year said more.
- **Three phases explain most of it.** To 2013 growing EPS and a rising multiple (every year from 2009 beat SPY at the median), 2014 to 2024 a falling one (the median lost to SPY in each of the eleven years), and from 2025 a recovery that is not scored yet.
- **The EPP floor was no floor.** 233 scored dates were below it; 45 beat SPY. Since 2016 it was 37 of 224.
- **BUY was not better than the rest:** 625 dates, +3% at the median, 31% beat SPY. AVOID was right on 105 of 138 dates, most of them in 2022 to 2024.
- **CHEAP on a lower EPS than the history's best was the worst group** (141 dates, -23% at the median, none cleared the hurdle). CHEAP on the best EPS returned +11%.
- **What decided the labels was often one encoding:** leaving out 2004-2006 to 2015, FY20's EPS standing for 2021, FY22's gains in 2023, the GAAP anchor from 2022. The README sections give the number of classes for each.

Hypotheses over the whole series, for other tickers (never rules here):
- A long-run class from a stock's own multiples may work for a business in a steady state and fail for one whose main product is being launched or replaced.
- Use the model's signals to rank dates within a year or two, not to compare years.
- A CHEAP reading while EPS is below its own peak may deserve an extra test before it counts.

One stock, nineteen years, three phases: a handful of independent observations, not 881.
