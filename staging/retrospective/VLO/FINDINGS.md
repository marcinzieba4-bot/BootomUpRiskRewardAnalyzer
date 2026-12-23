# VLO retrospective findings (hindsight)

Patterns seen in `outcome.json` for the VLO weekly dates: 105 from 2008-01-04 to 2009-12-31 and 209 from 2010-01-08 to 2013-12-31 (below), Valero Energy Corporation (NYSE: VLO). They are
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
