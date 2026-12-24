# VLO retrospective findings (hindsight)

Patterns seen in `outcome.json` for the VLO weekly dates: 105 from 2008-01-04 to 2009-12-31, 209 from 2010-01-08 to 2013-12-31, 208 from 2014-01-10 to 2017-12-29, 209 from 2018-01-05 to 2021-12-31 and 259 from 2022-01-07 to 2026-12-18 (all below, with a section across all years at the end), Valero Energy Corporation (NYSE: VLO). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time build,
validation outputs, README section and firewall result were committed and pushed (698df5860), on 2026-12-23. The one-line 2026 profile that
`retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today CYCLICAL, risk 2, as in the models) was first seen there. Every date of 2008-2009
has its 6-month, 1-, 2- and 3-year horizons (the latest ends 2012-12-31). Dividends are in the total returns. The 15%/yr hurdle is +32.2% over
two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). Tables from
`retro/generators/vlo/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2008-01-04 to 2008-01-04) | 1 | -70.3% | -70.3% to -70.3% | 0 | 0 | -70.1% | 0 |
| class CHEAP, legacy tier BUY (2008-01-11 to 2008-12-26) | 51 | -51.1% | -68.5% to +29.0% | 0 | 0 | -50.3% | 0 |
| FY07E $8.3 (2008-01-04 to 2008-01-25) | 4 | -64.2% | -70.3% to -63.1% | 0 | 0 | -65.4% | 0 |
| FY08E $7.79 (2008-01-30 to 2008-12-26) | 48 | -50.2% | -68.5% to +29.0% | 0 | 0 | -47.5% | 0 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | -64.2% | -70.3% to -63.1% | 0 | 0 | -65.4% | 0 |
| latest print Q4 2007 (2008-01-30 to 2008-04-25) | 13 | -60.6% | -68.5% to -55.7% | 0 | 0 | -64.5% | 0 |
| latest print Q1 2008 (2008-04-30 to 2008-07-25) | 13 | -55.3% | -61.3% to -42.1% | 0 | 0 | -58.3% | 0 |
| latest print Q2 2008 (2008-07-30 to 2008-10-24) | 13 | -47.7% | -51.1% to +16.2% | 0 | 0 | -46.2% | 0 |
| latest print Q3 2008 (2008-10-29 to 2008-12-26) | 9 | +11.0% | -3.7% to +29.0% | 0 | 0 | -4.3% | 0 |

3-year, all 52 dates: 2 of 52 cleared, 2 beat SPY; range -61.7% to +59.3%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +30.0% | -2.5% to +80.8% | 24 | 22 | +23.2% | 32 |
| FY08E $7.79 (2009-01-02 to 2009-01-23) | 4 | +2.9% | +1.4% to +7.3% | 0 | 0 | -21.4% | 0 |
| FY09E $5.42 (2009-01-28 to 2009-12-31) | 49 | +31.4% | -2.5% to +80.8% | 24 | 22 | +23.8% | 32 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +2.9% | +1.4% to +7.3% | 0 | 0 | -21.4% | 0 |
| latest print Q4 2008 (2009-01-28 to 2009-04-24) | 13 | +51.0% | +2.8% to +80.8% | 9 | 0 | +2.3% | 9 |
| latest print Q1 2009 (2009-04-29 to 2009-07-24) | 13 | +44.3% | +18.0% to +72.0% | 9 | 8 | +26.0% | 9 |
| latest print Q2 2009 (2009-07-29 to 2009-10-23) | 13 | +15.1% | -2.5% to +45.3% | 1 | 4 | +25.4% | 4 |
| latest print Q3 2009 (2009-10-28 to 2009-12-31) | 10 | +35.5% | +25.9% to +51.2% | 5 | 10 | +47.6% | 10 |

3-year, all 53 dates: 28 of 53 cleared, 23 beat SPY; range -13.7% to +112.0%

## What stands out, 2008-2009

- **The CHEAP label failed through 2008.** None of its 51 CHEAP dates cleared the hurdle or beat SPY over two years (median -51.1%), although Ratio B
  said BUY on every one and all eight robustness variants agreed. A unanimous robustness block was no protection.
- **Peak earnings again.** The $8.30 and $7.79 behind those calls were the two best years of the history, and the quarter's throughput margin per barrel was already
  falling (-14% to -40% on the year in the prints of Q4 2007 to Q2 2008) while BASE, on reported revenue, carried about +40% a year.
- **The floor did not hold.** On the 35 dates at or below the EPP floor the median two-year return was -42.1% and 2 cleared the hurdle; on the 70 above it,
  +18.4% and 22. A floor multiplied by peak earnings is not a floor.
- **2009 was better, not good.** 24 of 53 dates cleared the hurdle, 9 of 13 on the Q4 2008 print; none of those 13 beat SPY. Buying from June 2009 beat SPY on
  22 of 31 dates.
- **The class did not separate the two years.** 104 of 105 dates read CHEAP: the scenarios are set by 1999's near-zero year (README, "Seen in the build").

Hypotheses for other tickers and periods, not for this archive: for a refiner, a CHEAP on last year's EPS needs the direction of the margin per barrel beside it;
revenue growth is a poor BASE where revenue follows the crude price; and a near-zero year inside the EPS history makes the scenario ratios
uninformative. The dates overlap heavily (weekly starts, two-year horizons), so 105 dates are about one refining cycle, not 105 tests.

# 2010-2013 (209 dates)

Scored on 2026-12-23, only after the range's build, validation outputs, README part and firewall result were committed and pushed (fa1b38ab0). Every date has its
6-month, 1-, 2- and 3-year horizons. Total returns include dividends and the CST Brands shares distributed in May 2013 (Yahoo's factor). Tables from
`retro/generators/vlo/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +47.2% | +11.7% to +96.2% | 36 | 44 | +31.7% | 44 |
| FY09E $5.42 (2010-01-08 to 2010-01-22) | 3 | +14.7% | +11.7% to +32.1% | 0 | 1 | +31.2% | 1 |
| FY10E $5.35 (2010-01-28 to 2010-12-31) | 49 | +47.3% | +12.5% to +96.2% | 36 | 43 | +31.7% | 43 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +14.7% | +11.7% to +32.1% | 0 | 1 | +31.2% | 1 |
| latest print Q4 2009 (2010-01-28 to 2010-04-23) | 13 | +38.4% | +21.8% to +43.0% | 9 | 13 | +23.2% | 13 |
| latest print Q1 2010 (2010-04-28 to 2010-07-23) | 13 | +26.1% | +12.5% to +54.2% | 4 | 7 | +29.1% | 7 |
| latest print Q2 2010 (2010-07-28 to 2010-10-22) | 13 | +84.9% | +57.4% to +96.2% | 13 | 13 | +40.8% | 13 |
| latest print Q3 2010 (2010-10-27 to 2010-12-31) | 10 | +55.8% | +47.3% to +66.4% | 10 | 10 | +27.5% | 10 |

3-year, all 52 dates: 52 of 52 cleared, 52 beat SPY; range +91.7% to +174.1%

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-01-21) | 3 | +48.1% | +45.2% to +56.3% | 3 | 3 | +13.8% | 3 |
| class RICH, legacy tier AVOID (2011-01-27 to 2011-10-28) | 28 | +60.4% | +39.0% to +81.6% | 28 | 28 | +22.7% | 0 |
| class RICH, legacy tier WATCHLIST (2011-08-05 to 2011-11-11) | 10 | +85.9% | +75.6% to +100.1% | 10 | 10 | +72.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2011-08-19 to 2011-09-30) | 3 | +109.9% | +108.2% to +118.4% | 3 | 3 | +107.7% | 3 |
| class RICH, legacy tier ACCUMULATE (2011-10-07 to 2011-12-02) | 2 | +134.0% | +95.7% to +134.0% | 2 | 2 | +95.2% | 0 |
| class FAIR, legacy tier ACCUMULATE (2011-11-18 to 2011-12-30) | 6 | +156.8% | +121.3% to +160.2% | 6 | 6 | +100.0% | 0 |
| FY10E $5.35 (2011-01-07 to 2011-01-21) | 3 | +48.1% | +45.2% to +56.3% | 3 | 3 | +13.8% | 3 |
| FY11E $1.62 (2011-01-27 to 2011-12-30) | 49 | +73.0% | +39.0% to +160.2% | 49 | 49 | +45.3% | 3 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +48.1% | +45.2% to +56.3% | 3 | 3 | +13.8% | 3 |
| latest print Q4 2010 (2011-01-27 to 2011-04-21) | 13 | +58.8% | +39.0% to +73.0% | 13 | 13 | +6.7% | 0 |
| latest print Q1 2011 (2011-04-27 to 2011-07-22) | 13 | +60.8% | +49.1% to +81.6% | 13 | 13 | +37.4% | 0 |
| latest print Q2 2011 (2011-07-27 to 2011-10-28) | 14 | +91.7% | +60.0% to +118.4% | 14 | 14 | +79.1% | 3 |
| latest print Q3 2011 (2011-11-02 to 2011-12-30) | 9 | +146.0% | +83.9% to +160.2% | 9 | 9 | +94.6% | 0 |

3-year, all 52 dates: 52 of 52 cleared, 52 beat SPY; range +94.7% to +228.4%

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2012-01-06 to 2012-12-07) | 10 | +78.8% | +59.5% to +175.4% | 10 | 10 | +71.5% | 0 |
| class RICH, legacy tier ACCUMULATE (2012-01-20 to 2012-12-28) | 5 | +71.2% | +57.9% to +145.9% | 5 | 5 | +69.5% | 0 |
| class RICH, legacy tier WATCHLIST (2012-01-27 to 2012-01-27) | 1 | +131.3% | +131.3% to +131.3% | 1 | 1 | +80.8% | 0 |
| class CHEAP, legacy tier BUY (2012-02-01 to 2012-08-01) | 27 | +137.9% | +108.2% to +205.3% | 27 | 27 | +95.3% | 27 |
| class FAIR, legacy tier BUY (2012-08-10 to 2012-11-16) | 9 | +94.1% | +73.8% to +107.9% | 9 | 9 | +87.7% | 0 |
| FY11E $1.62 (2012-01-06 to 2012-01-27) | 4 | +175.3% | +131.3% to +175.4% | 4 | 4 | +104.3% | 0 |
| FY12E $3.69 (2012-02-01 to 2012-12-28) | 48 | +113.2% | +57.9% to +205.3% | 48 | 48 | +83.6% | 27 |
| latest print Q3 2011 (2012-01-06 to 2012-01-27) | 4 | +175.3% | +131.3% to +175.4% | 4 | 4 | +104.3% | 0 |
| latest print Q4 2011 (2012-02-01 to 2012-04-27) | 13 | +130.9% | +108.2% to +165.0% | 13 | 13 | +77.3% | 13 |
| latest print Q1 2012 (2012-05-02 to 2012-07-27) | 13 | +172.5% | +113.2% to +205.3% | 13 | 13 | +111.6% | 13 |
| latest print Q2 2012 (2012-08-01 to 2012-10-26) | 13 | +86.2% | +59.5% to +109.9% | 13 | 13 | +78.7% | 1 |
| latest print Q3 2012 (2012-11-01 to 2012-12-28) | 9 | +77.4% | +57.9% to +97.3% | 9 | 9 | +75.1% | 0 |

3-year, all 52 dates: 52 of 52 cleared, 52 beat SPY; range +107.4% to +226.8%

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2013-01-04 to 2013-01-11) | 2 | +61.8% | +59.3% to +61.8% | 2 | 2 | +61.5% | 0 |
| class RICH, legacy tier WATCHLIST (2013-01-18 to 2013-01-25) | 2 | +49.4% | +40.7% to +49.4% | 2 | 1 | +52.1% | 0 |
| class RICH, legacy tier AVOID (2013-01-30 to 2013-12-31) | 49 | +65.6% | +34.6% to +102.4% | 49 | 46 | +40.4% | 0 |
| FY12E $3.69 (2013-01-04 to 2013-01-25) | 4 | +59.3% | +40.7% to +61.8% | 4 | 3 | +58.9% | 0 |
| FY13E $3.75 (2013-01-30 to 2013-12-31) | 49 | +65.6% | +34.6% to +102.4% | 49 | 46 | +40.4% | 0 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +59.3% | +40.7% to +61.8% | 4 | 3 | +58.9% | 0 |
| latest print Q4 2012 (2013-01-30 to 2013-04-26) | 13 | +50.1% | +34.6% to +67.0% | 13 | 10 | +27.7% | 0 |
| latest print Q1 2013 (2013-05-01 to 2013-07-19) | 12 | +72.1% | +50.8% to +102.4% | 12 | 12 | +48.8% | 0 |
| latest print Q2 2013 (2013-07-24 to 2013-10-25) | 14 | +83.5% | +62.8% to +99.4% | 14 | 14 | +56.7% | 0 |
| latest print Q3 2013 (2013-10-30 to 2013-12-31) | 10 | +65.2% | +47.5% to +84.6% | 10 | 10 | +31.4% | 0 |

3-year, all 53 dates: 41 of 53 cleared, 53 beat SPY; range +39.9% to +129.1%

## What stands out, 2010-2013

| Class | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY |
|---|---|---|---|---|---|
| CHEAP | 85 | +64.0% | +11.7% to +205.3% | 69 | 77 |
| FAIR | 25 | +95.7% | +59.5% to +175.4% | 25 | 25 |
| RICH | 99 | +65.8% | +34.6% to +145.9% | 99 | 95 |
| all | 209 | +69.1% | +11.7% to +205.3% | 193 | 197 |

- **Every RICH call was wrong.** All 99 dates cleared the 15%/yr hurdle over two years and 95 beat SPY. An AVOID on Valero from January 2011 or in 2013 cost a holder the best stretch of the series.
- **CHEAP was right 77 times in 85, but that is the period, not the label.** 193 of all 209 dates cleared the hurdle, and RICH's median (+65.8%) is no lower than CHEAP's (+64.0%). The class did not rank the
  dates of this range.
- **Trough earnings, the mirror of 2008.** The RICH calls of 2011 rest on FY10's $1.62, the first profit after a loss year, at 11-19x; those of 2013 on 9-13x FY12's $3.75, a figure after $1.84 a share of impairments and
  severance. With 2008's failure on peak earnings, the P/E on last year's EPS read backwards at both ends of the cycle.
- **The one useful CHEAP** is 2012's (26 dates from 2012-02-01 to 2012-07-27, on FY11's $3.69 at 5.6-7.7x): every date at least doubled in two years.
- **Distance to the floor did not protect or warn.** Median two-year return +49.4% on the 43 dates at or below the EPP floor, +126.8% at 0-50% above it, +84.5% at 50-100% and +65.2% on the 83 dates more than 100% above it.
- **Unanimous robustness meant little again:** 142 dates kept one class in all eight variants, 49 of them the RICH dates from 2013-01-30, each of which cleared the hurdle.

Hypotheses for other tickers and periods, not for this archive: for a refiner, a high P/E on earnings just after a loss year is a sign of an early cycle rather than of a dear share; a mid-cycle EPS might rank
dates better than last year's; and a class that flips the day after a Q4 release says more about the anchor than about the price. The dates overlap heavily, so 209 dates are one recovery, not 209 tests. Together with
2008-2009 the series covers one fall and one rise.

# 2014-2017 (208 dates)

Scored on 2026-12-23, only after the range's build, validation outputs, README part and firewall result were committed and pushed (5c86d17bd). Every date has its
6-month, 1-, 2- and 3-year horizons (the latest ends 2020-12-29). Tables from `retro/generators/vlo/findings_tables.py 2014,2015,2016,2017`.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 51 | +23.3% | -3.9% to +53.3% | 11 | 30 | +20.0% | 21 |
| FY13E $3.75 (2014-01-10 to 2014-01-24) | 3 | +34.5% | +33.4% to +44.0% | 3 | 3 | +21.8% | 0 |
| FY14E $4.42 (2014-01-30 to 2014-12-26) | 48 | +23.2% | -3.9% to +53.3% | 8 | 27 | +20.0% | 21 |
| latest print Q3 2013 (2014-01-10 to 2014-01-24) | 3 | +34.5% | +33.4% to +44.0% | 3 | 3 | +21.8% | 0 |
| latest print Q4 2013 (2014-01-30 to 2014-04-25) | 13 | +24.5% | +11.8% to +37.4% | 1 | 11 | +20.3% | 2 |
| latest print Q1 2014 (2014-04-30 to 2014-07-25) | 13 | +5.7% | -3.9% to +10.4% | 0 | 0 | +16.6% | 13 |
| latest print Q2 2014 (2014-07-31 to 2014-10-31) | 14 | +23.3% | +8.2% to +29.6% | 0 | 8 | +23.1% | 6 |
| latest print Q3 2014 (2014-11-05 to 2014-12-26) | 8 | +39.7% | +24.2% to +53.3% | 7 | 8 | +20.0% | 0 |

3-year, all 51 dates: 17 of 51 cleared, 40 beat SPY; range +21.6% to +102.8%

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +20.2% | +5.4% to +55.3% | 10 | 19 | +1.0% | 32 |
| FY14E $4.42 (2015-01-02 to 2015-01-23) | 4 | +44.9% | +40.3% to +55.3% | 4 | 4 | +20.5% | 0 |
| FY15E $6.68 (2015-01-30 to 2015-12-31) | 49 | +19.7% | +5.4% to +37.3% | 6 | 15 | +0.8% | 32 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | +44.9% | +40.3% to +55.3% | 4 | 4 | +20.5% | 0 |
| latest print Q4 2014 (2015-01-30 to 2015-04-24) | 13 | +18.6% | +14.2% to +36.8% | 1 | 9 | -0.2% | 4 |
| latest print Q1 2015 (2015-04-29 to 2015-07-24) | 13 | +16.2% | +6.2% to +20.0% | 0 | 3 | +1.0% | 10 |
| latest print Q2 2015 (2015-07-31 to 2015-10-23) | 13 | +26.9% | +5.4% to +33.4% | 1 | 1 | +4.3% | 12 |
| latest print Q3 2015 (2015-10-29 to 2015-12-31) | 10 | +25.7% | +19.7% to +37.3% | 4 | 2 | -1.1% | 6 |

3-year, all 53 dates: 43 of 53 cleared, 45 beat SPY; range +7.5% to +127.0%

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 19 | +49.5% | +12.6% to +86.1% | 14 | 15 | +23.4% | 2 |
| class RICH, legacy tier WATCHLIST (2016-02-05 to 2016-11-04) | 25 | +113.1% | +53.9% to +134.6% | 25 | 25 | +73.5% | 0 |
| class FAIR, legacy tier WATCHLIST (2016-06-10 to 2016-06-10) | 1 | +134.5% | +134.5% to +134.5% | 1 | 1 | +61.7% | 0 |
| class FAIR, legacy tier ACCUMULATE (2016-06-17 to 2016-07-22) | 5 | +126.2% | +124.2% to +133.6% | 5 | 5 | +73.6% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2016-07-08 to 2016-07-08) | 1 | +137.6% | +137.6% to +137.6% | 1 | 1 | +88.4% | 1 |
| class RICH, legacy tier ACCUMULATE (2016-07-27 to 2016-07-27) | 1 | +133.6% | +133.6% to +133.6% | 1 | 1 | +76.7% | 0 |
| FY15E $6.68 (2016-01-08 to 2016-01-22) | 3 | +53.5% | +45.6% to +53.5% | 3 | 2 | +6.6% | 0 |
| FY16E $9.24 (2016-01-29 to 2016-12-30) | 49 | +95.7% | +12.6% to +137.6% | 44 | 46 | +61.7% | 3 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +53.5% | +45.6% to +53.5% | 3 | 2 | +6.6% | 0 |
| latest print Q4 2015 (2016-01-29 to 2016-04-29) | 14 | +63.2% | +46.7% to +95.7% | 14 | 13 | +25.5% | 0 |
| latest print Q1 2016 (2016-05-04 to 2016-07-22) | 12 | +126.4% | +111.6% to +137.6% | 12 | 12 | +68.2% | 1 |
| latest print Q2 2016 (2016-07-27 to 2016-10-21) | 13 | +123.0% | +76.8% to +133.6% | 13 | 13 | +77.3% | 0 |
| latest print Q3 2016 (2016-10-26 to 2016-12-30) | 10 | +39.8% | +12.6% to +68.7% | 5 | 8 | +62.6% | 2 |

3-year, all 52 dates: 37 of 52 cleared, 44 beat SPY; range +25.6% to +91.0%

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +31.0% | +8.8% to +48.4% | 23 | 41 | +36.0% | 11 |
| FY16E $9.24 (2017-01-06 to 2017-01-27) | 4 | +31.0% | +24.5% to +33.7% | 1 | 4 | +52.5% | 0 |
| FY17E $3.72 (2017-02-01 to 2017-12-29) | 48 | +31.6% | +8.8% to +48.4% | 22 | 37 | +34.7% | 11 |
| latest print Q3 2016 (2017-01-06 to 2017-01-27) | 4 | +31.0% | +24.5% to +33.7% | 1 | 4 | +52.5% | 0 |
| latest print Q4 2016 (2017-02-01 to 2017-04-21) | 12 | +38.1% | +29.1% to +46.3% | 11 | 12 | +51.1% | 0 |
| latest print Q1 2017 (2017-04-26 to 2017-07-21) | 13 | +33.8% | +23.7% to +48.4% | 9 | 13 | +43.7% | 0 |
| latest print Q2 2017 (2017-07-28 to 2017-10-20) | 13 | +21.8% | +18.0% to +36.0% | 1 | 7 | +22.7% | 6 |
| latest print Q3 2017 (2017-10-27 to 2017-12-29) | 10 | +26.8% | +8.8% to +36.2% | 1 | 5 | +0.0% | 5 |

3-year, all 52 dates: 2 of 52 cleared, 2 beat SPY; range -38.3% to +59.4%

## What stands out, 2014-2017

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY |
|---|---|---|---|---|---|
| CHEAP | 1 | +137.6% | +137.6% | 1 | 1 |
| FAIR | 6 | +126.3% | +124.2% to +134.5% | 6 | 6 |
| RICH | 201 | +28.9% | -3.9% to +134.6% | 84 | 131 |
| tier ACCUMULATE | 7 | +126.4% | +124.2% to +137.6% | 7 | 7 |
| tier WATCHLIST | 26 | +114.9% | +53.9% to +134.6% | 26 | 26 |
| tier AVOID | 175 | +25.7% | -3.9% to +86.1% | 58 | 105 |
| all | 208 | +29.2% | -3.9% to +137.6% | 91 | 138 |

- **RICH was a weak warning.** It held on 66 of 201 dates: 84 cleared the 15%/yr hurdle and 131 beat SPY over two years. The label was on 97% of the dates, so it said little.
- **The order inside the label was right.** The seven dates that were not RICH returned +124% to +138%, and the tiers rank the medians: ACCUMULATE +126%, WATCHLIST +115%, AVOID +26%. All 33 dates above AVOID lie
  between February and November 2016, one episode.
- **Where the call held:** the 13 dates on the Q1 2014 print (none cleared or beat SPY, median +5.7%) and most of the rest of 2015 (28 of 36 dates on the prints of Q1 to Q3 2015).
- **The gap to the floor separated one group only.** Up to 25% above the EPP floor, 28 of 28 dates cleared the hurdle (median +124.9%). Beyond that the medians are +25% to +27% at every distance.
- **A high EPS anchor did not hurt this time.** In 2016 the P/E of 5-7x stood on FY15's $9.24, the best year of the history, with the throughput margin per barrel down 35% to 37% in each print from Q1 2016, the same picture as in 2008. Two years later 45 of 53 dates had cleared
  the hurdle; in 2008 none of 48 had. The low P/E on peak earnings does not tell the two apart.
- **Three years on, 2017 looks different:** 2 of 52 dates cleared the hurdle and 2 beat SPY, because the horizon ends in 2020.
- **Unanimous robustness again added nothing:** 57 of the 174 dates with one class in all eight variants cleared the hurdle, all of them RICH.

Hypotheses for other tickers and periods, not for this archive: for a refiner, the tier and the gap to the floor may carry more than the class, whose RICH side is reached too easily when BASE follows a falling product price; and a two-year
hurdle near the end of the ten-year window is mostly a bet on the cycle. The dates overlap heavily, so 208 dates are about two episodes, 2014-2015 and 2016-2017, not 208 tests. Over all 522 dates the class
ranked the returns in this range only, and here on seven dates.

# 2018-2021 (209 dates)

Scored on 2026-12-23, only after the range's build, validation outputs, README part and firewall result were committed and pushed (fba8dcded). Every date has its
6-month, 1-, 2- and 3-year horizons (the latest ends 2024-12-31). Yahoo's 29 dividends from February 2018 to January 2025 were compared, for the labels only, with the amounts a share in the company's XBRL facts:
every quarter from 2018 to 2024 agrees. Tables from `retro/generators/vlo/findings_tables.py 2018,2019,2020,2021`.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-11-30) | 47 | -42.2% | -57.0% to +7.2% | 0 | 0 | -28.9% | 47 |
| class RICH, legacy tier WATCHLIST (2018-11-23 to 2018-12-28) | 5 | -14.1% | -17.4% to -11.9% | 0 | 0 | -19.4% | 5 |
| FY17E $3.72 (2018-01-05 to 2018-01-26) | 4 | +4.6% | -2.7% to +7.2% | 0 | 0 | -11.4% | 4 |
| FY18E $4.96 (2018-02-02 to 2018-12-28) | 48 | -42.1% | -57.0% to +3.0% | 0 | 0 | -28.9% | 48 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | +4.6% | -2.7% to +7.2% | 0 | 0 | -11.4% | 4 |
| latest print Q4 2017 (2018-02-02 to 2018-04-20) | 12 | -30.7% | -56.6% to +3.0% | 0 | 0 | -8.2% | 12 |
| latest print Q1 2018 (2018-04-27 to 2018-07-20) | 13 | -40.4% | -43.7% to -30.9% | 0 | 0 | -30.9% | 13 |
| latest print Q2 2018 (2018-07-27 to 2018-10-19) | 13 | -49.1% | -57.0% to -43.3% | 0 | 0 | -36.9% | 13 |
| latest print Q3 2018 (2018-10-26 to 2018-12-28) | 10 | -17.4% | -48.6% to -11.9% | 0 | 0 | -20.2% | 10 |

3-year, all 52 dates: 0 of 52 cleared, 0 beat SPY; range -36.5% to +17.0%

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2019-01-04 to 2019-10-04) | 27 | -5.2% | -17.9% to +20.9% | 0 | 0 | -24.6% | 27 |
| class RICH, legacy tier AVOID (2019-01-11 to 2019-12-27) | 23 | -14.3% | -25.2% to -2.8% | 0 | 0 | -31.4% | 23 |
| class FAIR, legacy tier WATCHLIST (2019-03-08 to 2019-03-08) | 1 | +10.5% | +10.5% to +10.5% | 0 | 0 | -31.0% | 0 |
| class RICH, legacy tier ACCUMULATE (2019-05-31 to 2019-05-31) | 1 | +25.1% | +25.1% to +25.1% | 0 | 0 | -14.6% | 1 |
| FY18E $4.96 (2019-01-04 to 2019-01-25) | 4 | -17.9% | -20.3% to -15.7% | 0 | 0 | -26.9% | 4 |
| FY19E $7.37 (2019-02-01 to 2019-12-27) | 48 | -6.5% | -25.2% to +25.1% | 0 | 0 | -26.3% | 47 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | -17.9% | -20.3% to -15.7% | 0 | 0 | -26.9% | 4 |
| latest print Q4 2018 (2019-02-01 to 2019-04-18) | 12 | -5.6% | -25.2% to +10.5% | 0 | 0 | -34.0% | 11 |
| latest print Q1 2019 (2019-04-26 to 2019-07-19) | 13 | +4.8% | -16.8% to +25.1% | 0 | 0 | -25.5% | 13 |
| latest print Q2 2019 (2019-07-26 to 2019-10-18) | 13 | -7.0% | -14.6% to -2.0% | 0 | 0 | -22.6% | 13 |
| latest print Q3 2019 (2019-10-25 to 2019-12-27) | 10 | -15.4% | -20.4% to -8.9% | 0 | 0 | -26.3% | 10 |

3-year, all 52 dates: 15 of 52 cleared, 35 beat SPY; range +11.2% to +109.7%

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-06-05) | 11 | +14.1% | -8.3% to +109.6% | 3 | 2 | -12.0% | 8 |
| class RICH, legacy tier WATCHLIST (2020-03-06 to 2020-12-31) | 17 | +107.5% | +48.7% to +158.3% | 17 | 16 | +52.7% | 0 |
| class FAIR, legacy tier ACCUMULATE (2020-03-13 to 2020-04-24) | 4 | +117.7% | +99.4% to +121.7% | 4 | 4 | +50.6% | 0 |
| class CHEAP, legacy tier BUY (2020-03-20 to 2020-11-06) | 7 | +181.6% | +133.3% to +257.8% | 7 | 7 | +139.2% | 7 |
| class RICH, legacy tier ACCUMULATE (2020-07-10 to 2020-12-18) | 11 | +136.3% | +114.1% to +186.2% | 11 | 11 | +84.2% | 0 |
| class FAIR, legacy tier BUY (2020-09-25 to 2020-10-09) | 2 | +178.7% | +146.8% to +178.7% | 2 | 2 | +125.1% | 0 |
| class RICH, legacy tier BUY (2020-10-23 to 2020-10-23) | 1 | +223.0% | +223.0% to +223.0% | 1 | 1 | +137.7% | 0 |
| FY19E $7.37 (2020-01-03 to 2020-01-24) | 4 | -3.2% | -8.3% to +2.0% | 0 | 0 | -20.5% | 4 |
| FY20E $5.7 (2020-01-31 to 2020-12-31) | 49 | +121.7% | +5.9% to +257.8% | 45 | 43 | +67.3% | 11 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | -3.2% | -8.3% to +2.0% | 0 | 0 | -20.5% | 4 |
| latest print Q4 2019 (2020-01-31 to 2020-04-24) | 13 | +99.4% | +5.9% to +170.5% | 9 | 7 | +48.9% | 7 |
| latest print Q1 2020 (2020-04-30 to 2020-07-24) | 13 | +102.7% | +88.4% to +132.6% | 13 | 13 | +35.1% | 0 |
| latest print Q2 2020 (2020-07-31 to 2020-10-16) | 12 | +140.2% | +110.9% to +203.2% | 12 | 12 | +97.0% | 2 |
| latest print Q3 2020 (2020-10-23 to 2020-12-31) | 11 | +158.3% | +107.5% to +257.8% | 11 | 11 | +97.9% | 2 |

3-year, all 53 dates: 51 of 53 cleared, 53 beat SPY; range +44.0% to +272.7%

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2021-01-08 to 2021-02-12) | 6 | +146.9% | +126.1% to +167.7% | 6 | 6 | +92.2% | 0 |
| class RICH, legacy tier AVOID (2021-02-19 to 2021-07-23) | 23 | +69.9% | +40.8% to +105.5% | 23 | 23 | +59.7% | 0 |
| class CHEAP, legacy tier BUY (2021-07-30 to 2021-12-31) | 23 | +95.5% | +70.1% to +136.6% | 23 | 23 | +82.9% | 23 |
| FY20E $5.7 (2021-01-08 to 2021-01-22) | 3 | +146.9% | +134.6% to +153.3% | 3 | 3 | +92.2% | 0 |
| FY21E $5.7 (2021-01-29 to 2021-12-31) | 49 | +87.6% | +40.8% to +167.7% | 49 | 49 | +69.4% | 23 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | +146.9% | +134.6% to +153.3% | 3 | 3 | +92.2% | 0 |
| latest print Q4 2020 (2021-01-29 to 2021-04-16) | 12 | +92.7% | +69.9% to +167.7% | 12 | 12 | +66.0% | 0 |
| latest print Q1 2021 (2021-04-23 to 2021-07-23) | 14 | +60.4% | +40.8% to +105.5% | 14 | 14 | +59.2% | 0 |
| latest print Q2 2021 (2021-07-30 to 2021-10-15) | 12 | +118.8% | +70.4% to +136.6% | 12 | 12 | +86.1% | 12 |
| latest print Q3 2021 (2021-10-22 to 2021-12-31) | 11 | +84.5% | +70.1% to +98.8% | 11 | 11 | +77.2% | 11 |

3-year, all 52 dates: 52 of 52 cleared, 52 beat SPY; range +75.6% to +166.3%

## What stands out, 2018-2021

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY |
|---|---|---|---|---|---|
| CHEAP | 30 | +103.9% | +70.1% to +257.8% | 30 | 30 |
| FAIR | 7 | +117.7% | +10.5% to +178.7% | 6 | 6 |
| RICH | 172 | -2.8% | -57.0% to +223.0% | 61 | 59 |
| tier BUY | 33 | +110.2% | +70.1% to +257.8% | 33 | 33 |
| tier ACCUMULATE | 16 | +128.2% | +25.1% to +186.2% | 15 | 15 |
| tier WATCHLIST | 56 | +6.8% | -17.9% to +167.7% | 23 | 22 |
| tier AVOID | 104 | -14.1% | -57.0% to +109.6% | 26 | 25 |

- **RICH was right for two years and wrong for the next two.** On the 103 dates of 2018 and 2019 it held every time: none cleared the 15%/yr hurdle or beat SPY (median -15.4%). On the 69 of 2020 and 2021 it held on 8,
  and the median return was +95.9%. The label did not change; the cycle did.
- **CHEAP held on 30 of 30 dates, but 23 of them are not evidence.** Those of the second half of 2021 come from a revenue growth of +87% to +167% against the shut-down quarters, an artefact named in the README part before
  scoring. RICH dates of the same year did as well (all 29 cleared the hurdle). The seven of 2020 (2020-03-20 to 2020-04-03 and four from 2020-10-02 to 2020-11-06) are real lows in the P/E, with a median of +181.6%.
- **The gap to the floor ordered the returns better than the class:** below the EPP floor +246.6% (3 dates), 0 to 25% above it +169.1% (10), 25 to 50% +117.7% (47), 50 to 100% +7.0% (89), more than 100% -38.2% (60, none cleared
  the hurdle).
- **Leaving 2020 out helped here.** With 2019's $5.70 as the anchor the low P/E of 2020 was measured on earnings that came back. In 2009 the same rule kept 2008's figure through a loss year, and the class said CHEAP then too.
- **The weak BASE of the 2020 prints pointed the wrong way:** on the 26 dates of the Q2 and Q3 2020 prints (BASE -60.5% and -38.4%) every date cleared the hurdle (median +143.5%), while the label was RICH on 20 of them.
- **Three years on, 2019 looks different:** 15 of its 52 dates cleared the hurdle and 35 beat SPY, because the horizon reaches 2022.
- **Unanimous robustness again added nothing:** 68 of the 157 dates with one class in all eight variants cleared the hurdle, 29 of the 52 others.

Hypotheses for other tickers and periods, not for this archive: for a refiner, the distance to the floor may carry more than the class; a reported-revenue BASE is a contrary signal at the turn of a cycle; and growth measured on a shut-down
quarter should not be read at all. The dates overlap heavily, so 209 dates are about two episodes, the fall of 2018 to 2020 and the rebound after it. Over all 731 dates the tiers do not rank the medians (BUY +45.1%, ACCUMULATE
+121.7%, WATCHLIST +83.9%, AVOID +28.6%), and CHEAP (+42.9%) is close to RICH (+33.8%).

# 2022-2026 (259 dates)

Scored on 2026-12-23, only after the range's build, validation outputs, README part and firewall result were committed and pushed (2e73b3048). Prices run to that day, so 155 dates have a 2-year horizon (2022-01-07 to 2024-12-20),
103 of them a 3-year one, and the 104 from 2024-12-27 on wait for theirs; the 26 latest dates have no horizon at all. Yahoo's 21 dividends from November 2021 to November 2026 were compared, for the labels only, with the "Dividends per common
share" row of the twenty releases: every quarter agrees (the last is after the Q3 2026 release and repeats its rate). Tables from `retro/generators/vlo/findings_tables.py 2022,2023,2024`.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-01-21) | 3 | +69.1% | +63.7% to +71.7% | 3 | 3 | +57.2% | 3 |
| class FAIR, legacy tier BUY (2022-01-28 to 2022-03-18) | 7 | +76.4% | +68.3% to +92.8% | 7 | 7 | +46.6% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-02-11 to 2022-04-01) | 3 | +78.5% | +64.3% to +81.6% | 3 | 3 | +32.7% | 0 |
| class RICH, legacy tier ACCUMULATE (2022-04-08 to 2022-04-22) | 3 | +73.2% | +68.8% to +83.1% | 3 | 3 | +26.4% | 0 |
| class RICH, legacy tier AVOID (2022-04-27 to 2022-12-30) | 29 | +25.7% | +0.9% to +58.8% | 9 | 4 | +17.5% | 20 |
| class RICH, legacy tier WATCHLIST (2022-06-24 to 2022-09-30) | 7 | +48.5% | +34.1% to +52.9% | 7 | 4 | +36.9% | 0 |
| FY21E $5.7 (2022-01-07 to 2022-01-21) | 3 | +69.1% | +63.7% to +71.7% | 3 | 3 | +57.2% | 3 |
| FY22E $2.81 (2022-01-28 to 2022-12-30) | 49 | +38.7% | +0.9% to +92.8% | 29 | 21 | +27.0% | 20 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | +69.1% | +63.7% to +71.7% | 3 | 3 | +57.2% | 3 |
| latest print Q4 2021 (2022-01-28 to 2022-04-22) | 13 | +76.4% | +64.3% to +92.8% | 13 | 13 | +39.2% | 0 |
| latest print Q1 2022 (2022-04-27 to 2022-07-22) | 13 | +41.7% | +15.8% to +58.8% | 8 | 5 | +21.4% | 5 |
| latest print Q2 2022 (2022-07-29 to 2022-10-21) | 13 | +34.1% | +12.5% to +49.5% | 8 | 3 | +27.3% | 5 |
| latest print Q3 2022 (2022-10-26 to 2022-12-30) | 10 | +9.9% | +0.9% to +24.6% | 0 | 0 | +15.0% | 10 |

3-year, all 52 dates: 18 of 52 cleared, 13 beat SPY; range +0.2% to +91.5%

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-01-20) | 3 | +4.1% | +2.3% to +4.7% | 0 | 0 | +7.2% | 3 |
| class CHEAP, legacy tier BUY (2023-01-27 to 2023-12-29) | 49 | +20.6% | -14.7% to +53.2% | 13 | 0 | +10.7% | 13 |
| FY22E $2.81 (2023-01-06 to 2023-01-20) | 3 | +4.1% | +2.3% to +4.7% | 0 | 0 | +7.2% | 3 |
| FY23E $29.2 (2023-01-27 to 2023-12-29) | 49 | +20.6% | -14.7% to +53.2% | 13 | 0 | +10.7% | 13 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | +4.1% | +2.3% to +4.7% | 0 | 0 | +7.2% | 3 |
| latest print Q4 2022 (2023-01-27 to 2023-04-21) | 13 | +4.0% | -14.7% to +11.9% | 0 | 0 | +9.9% | 0 |
| latest print Q1 2023 (2023-04-28 to 2023-07-21) | 13 | +25.7% | +7.5% to +38.7% | 2 | 0 | +19.5% | 2 |
| latest print Q2 2023 (2023-07-28 to 2023-10-20) | 13 | +18.8% | +1.0% to +36.0% | 2 | 0 | -0.5% | 2 |
| latest print Q3 2023 (2023-10-27 to 2023-12-29) | 10 | +48.1% | +30.4% to +53.2% | 9 | 0 | +11.4% | 9 |

3-year, 51 of the 52 dates have one: 46 cleared, 41 beat SPY; range +36.7% to +272.8%

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-12-20) | 51 | +78.4% | +36.3% to +231.2% | 51 | 46 | +25.9% | 51 |
| FY23E $29.2 (2024-01-05 to 2024-01-19) | 3 | +46.8% | +43.3% to +50.0% | 3 | 1 | +12.2% | 3 |
| FY24E $24.9 (2024-01-26 to 2024-12-20) | 48 | +95.8% | +36.3% to +231.2% | 48 | 45 | +27.1% | 48 |
| latest print Q3 2023 (2024-01-05 to 2024-01-19) | 3 | +46.8% | +43.3% to +50.0% | 3 | 1 | +12.2% | 3 |
| latest print Q4 2023 (2024-01-26 to 2024-04-19) | 13 | +46.3% | +36.3% to +56.2% | 13 | 10 | +3.6% | 13 |
| latest print Q1 2024 (2024-04-26 to 2024-07-19) | 13 | +63.3% | +47.6% to +114.9% | 13 | 13 | +19.8% | 13 |
| latest print Q2 2024 (2024-07-26 to 2024-10-18) | 13 | +183.1% | +95.8% to +231.2% | 13 | 13 | +67.6% | 13 |
| latest print Q3 2024 (2024-10-25 to 2024-12-20) | 9 | +177.6% | +142.9% to +223.6% | 9 | 9 | +99.0% | 9 |

3-year: none yet

## 2025 and 2026 (104 dates with 2024-12-27, no 2-year horizon yet)

| Group | View | Dates | Median total return | Range | Cleared 15%/yr hurdle | Beat SPY |
|---|---|---|---|---|---|---|
| CHEAP, 2024-12-27 | 1 year | 1 | +40.9% | +40.9% to +40.9% | 1 | 1 |
| CHEAP, January 2025 | 1 year | 4 | +37.2% | +33.3% to +49.3% | 4 | 4 |
| RICH, 2025-01-31 to 2025-12-19 | 1 year | 47 | +107.4% | +39.0% to +184.9% | 47 | 47 |
| RICH, first half of 2026 | 6 months | 25 | +64.4% | +29.5% to +99.9% | 25 | 25 |

## What stands out, 2022-2026

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY |
|---|---|---|---|---|---|
| CHEAP | 103 | +46.6% | -14.7% to +231.2% | 67 | 49 |
| FAIR | 10 | +77.7% | +64.3% to +92.8% | 10 | 10 |
| RICH | 42 | +30.9% | +0.9% to +83.1% | 19 | 11 |
| tier BUY | 110 | +47.6% | -14.7% to +231.2% | 74 | 56 |
| tier ACCUMULATE | 6 | +78.5% | +64.3% to +83.1% | 6 | 6 |
| tier WATCHLIST | 7 | +48.5% | +34.1% to +52.9% | 7 | 4 |
| tier AVOID | 32 | +24.6% | +0.9% to +58.8% | 9 | 4 |

- **The ranking looks right for once, but it is two calls.** CHEAP (+46.6%) beats RICH (+30.9%) only because of 2024. The CHEAP of 2023, on $29.16, cleared the hurdle on 13 of 49 dates and beat SPY on none; the CHEAP of 2024,
  on $24.90, cleared it on 51 of 51 and beat SPY on 46. Both read a peak year as the anchor.
- **The deepest discount came first and was the worst.** More than 40% below the EPP floor (43 dates, nearly all of 2023) 14 cleared the hurdle and one beat SPY; 20% to 40% below, 18 of 25; around the floor (31 dates, 2024) all 31 cleared and 30 beat SPY.
- **RICH since January 2025 is wrong so far, by a wide margin:** all 47 dates with one year behind them beat SPY (median +107.4%), and so did all 25 of 2026 with six months. The anchor was 2024's $8.48, then 2025's $10.61, while the last four quarters
  reached $44.46 by October 2026. These are not two-year results.
- **2022 split by price, not by label:** the dates to April (CHEAP, FAIR and RICH in turn) returned 64% to 93%, those from late October +10% at the median.
- **Three years on, 2023 looks different:** 46 of its 51 dates cleared the hurdle, because the horizon reaches 2026.
- **Unanimous robustness again added nothing:** 70 of the 124 dates with one class in all eight variants cleared the hurdle, 26 of the 31 others.

Hypotheses for other tickers and periods, not for this archive: for a refiner, a low P/E on a peak year's earnings and a high one on a trough's are both statements about the cycle; and the four latest quarters may say sooner than the
full year where it stands. The dates overlap heavily: 155 scored dates are about two episodes.

# Across 2008-2026 (990 dates, 886 with a 2-year horizon)

Hindsight over the whole series, from `python3 retro/tools/all_years_summary.py VLO` (`--check` proves that the tables match the archive). The dates overlap, so 886 of them are some eight or nine independent two-year periods.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 323 | 207 (64%) | 64% | +44.3% | +6.7 | 55% |
| FAIR | 49 | 0 (0%) | 28% | +95.7% | +57.2 | 96% |
| RICH | 514 | 200 (39%) | 36% | +33.7% | +8.2 | 58% |
| All | 886 | 407 (46%) |  | +40.2% | +9.6 | 59% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 15.96-64.14 | 51/1/0 | -51.4% | -42.1 | 0 | 0 of 52 |
| 2009 | 15.57-25.25 | 53/0/0 | +30.0% | -6.0 | 24 | 32 of 53 |
| 2010 | 16.10-23.12 | 52/0/0 | +45.1% | +16.8 | 36 | 44 of 52 |
| 2011 | 17.78-30.02 | 6/6/40 | +72.4% | +39.6 | 52 | 6 of 52 |
| 2012 | 20.37-34.14 | 27/19/6 | +116.2% | +72.6 | 52 | 27 of 52 |
| 2013 | 33.85-50.40 | 0/0/53 | +65.2% | +37.2 | 53 | 0 of 53 |
| 2014 | 44.74-57.36 | 0/0/51 | +23.3% | +10.4 | 11 | 21 of 51 |
| 2015 | 45.40-72.94 | 0/0/53 | +20.2% | -2.1 | 10 | 32 of 53 |
| 2016 | 47.73-68.96 | 1/6/45 | +83.2% | +51.0 | 47 | 3 of 52 |
| 2017 | 62.10-91.91 | 0/0/52 | +30.9% | +8.5 | 23 | 11 of 52 |
| 2018 | 71.64-123.78 | 0/0/52 | -40.9% | -57.0 | 0 | 52 of 52 |
| 2019 | 70.40-100.86 | 0/1/51 | -7.4% | -60.6 | 0 | 51 of 52 |
| 2020 | 38.17-96.89 | 7/6/40 | +117.7% | +81.2 | 45 | 15 of 53 |
| 2021 | 56.43-83.24 | 23/0/29 | +89.9% | +84.6 | 52 | 23 of 52 |
| 2022 | 79.29-140.51 | 3/10/39 | +40.4% | -0.5 | 32 | 23 of 52 |
| 2023 | 107.04-145.27 | 49/0/3 | +20.4% | -27.1 | 13 | 16 of 52 |
| 2024 | 118.59-183.39 | 51/0/0 | +78.4% | +39.1 | 51 | 51 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 339 | +46.6% | +8.0 | 57% |
| tier ACCUMULATE | 57 | +117.7% | +64.4 | 98% |
| tier WATCHLIST | 102 | +76.9% | +34.9 | 63% |
| tier AVOID | 388 | +28.1% | +1.9 | 54% |
| price below the EPP floor | 180 | +38.0% | -0.9 | 48% |
| price above the EPP floor | 706 | +40.5% | +11.3 | 62% |
| CHEAP on the highest EPS of the history | 56 | +20.6% | -23.7 | 4% |
| CHEAP on a lower EPS | 267 | +49.8% | +15.4 | 66% |
| label holds in every robustness variant | 702 | +31.2% | +3.7 | 53% |
| label changes in some variant | 184 | +76.8% | +45.0 | 80% |

- **The label added nothing.** CHEAP was right on 64% of its dates, and calling every date CHEAP would also have been right on 64%. RICH held on 39% against 36%. FAIR never held: its 49 dates returned a median of +95.7%.
- **RICH was the costliest word.** On 514 dates the median return was +33.7% and 58% beat SPY. It was right on every one of its dates in 2018 and 2019, and wrong for the whole of 2013 and nearly all of 2016.
- **The class followed the EPS anchor.** The last full year's EPS stands until the next Q4 release, so the class turned on release days (January 2011, 2012, 2023 and 2025), not on the price. CHEAP on the highest EPS of the history beat SPY on 2 of 56 dates;
  CHEAP on a lower EPS on 177 of 267.
- **Price ranked best within a year, and weakly across years.** Entry price, P/E percentile, the gap to the floor and Ratio B had the useful sign in 15 to 17 of the 17 scored years, but a rank correlation of only -0.14 to -0.25 over all dates. Read the
  yearly count with care: the end prices of one year's dates overlap, so a lower entry price raises the return by arithmetic. The figure across all dates is the harder test. The adjusted gap was the strongest over all dates
  (+0.28), with the useful sign in 12 of 17 years; the proxy composite had the wrong sign in 11.
- **The EPP floor did not protect.** Below it 48% of 180 dates beat SPY, above it 62%. By year: none of 31 in 2008, 37 of 43 in 2010, none of 49 in 2023 and 45 of 50 in 2024.
- **The tiers do not rank:** ACCUMULATE beat SPY most often (98% of 57 dates), then WATCHLIST (63%), BUY (57%) and AVOID (54%).
- **Agreement was no comfort:** dates whose label survives all eight robustness variants beat SPY 53% of the time, the others 80%.
- **The kind** is CYCLICAL throughout, and today's profile says the same.
- **Not scored yet:** 47 RICH dates of 2025 returned a median of +107.4% in one year and all beat SPY; the 5 CHEAP dates before them +37.2%, all ahead of it. The last date, 2026-12-18, is RICH, tier AVOID, at $357.36.
- **Hypotheses, to test elsewhere and never to fold into VLO's method:** (1) for a refiner the model's class says where last year stood in the cycle, not what the stock is worth; (2) CHEAP on a record year is a warning; (3) a class that
  waits for the full year's figure turns up to a year late, in both directions.
