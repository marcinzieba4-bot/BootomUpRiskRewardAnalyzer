# VLO retrospective findings (hindsight)

Patterns seen in `outcome.json` for the VLO weekly dates: 105 from 2008-01-04 to 2009-12-31, 209 from 2010-01-08 to 2013-12-31, 208 from 2014-01-10 to 2017-12-29 and 209 from 2018-01-05 to 2021-12-31 (all three below), Valero Energy Corporation (NYSE: VLO). They are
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
