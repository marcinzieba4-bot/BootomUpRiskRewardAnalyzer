# PCG 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It reads `outcome.json` (labels), which no model, builder, fact sheet or rule may use. The
patterns are hypotheses to test on other tickers or periods, never rules to fold back into this archive (retro/README.md, "The one rule").
Written after the build, the validation outputs, the README section and the firewall result were committed and pushed. Tables from
`python3 retro/generators/pcg/findings_tables.py 2008,2009`; "Call held" is `retro_tool`'s check (RICH: misses the 15%/yr hurdle and lags
SPY; FAIR: within 15pp of SPY; CHEAP: clears the hurdle or beats SPY).

## The 105 dates at a glance

| Class | Dates | Median 2-yr total return | Median vs SPY | Median m12-24 avg price | Cleared hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|---|
| RICH (AVOID) | 63 | +14.4% | -3.7pp | +6.0% | 3 | 29 | 31 |
| FAIR (AVOID or WATCHLIST) | 40 | +31.4% | -10.4pp | +16.8% | 17 | 15 | 9 |
| CHEAP (ACCUMULATE) | 2 | +66.3% | +32.3pp | +43.8% | 2 | 2 | 2 |

All dates: median 2-year total return +21.0%; 22 of 105 cleared the 15%/yr hurdle (32.2% over two years), 46 beat SPY, 42 calls held.
The 2-year price landed nearest the BASE scenario on 91 dates and the BULL one on 14; never near BEAR (the window's 4x floor).

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-09-12) | 28 | +16.0% | +6.1% to +25.8% | 0 | 28 | +3.7% | 0 |
| class FAIR, legacy tier AVOID (2008-06-06 to 2008-12-26) | 10 | +23.4% | +12.6% to +34.1% | 2 | 8 | +9.6% | 1 |
| class FAIR, legacy tier WATCHLIST (2008-07-25 to 2008-12-12) | 12 | +36.6% | +28.6% to +48.3% | 8 | 7 | +18.3% | 7 |
| class CHEAP, legacy tier ACCUMULATE (2008-10-10 to 2008-10-17) | 2 | +69.1% | +63.4% to +69.1% | 2 | 2 | +46.3% | 2 |
| FY07E $2.75 (the Q3 2007 release's $2.70-2.80) (2008-01-04 to 2008-02-15) | 7 | +11.1% | +6.1% to +18.6% | 0 | 7 | -4.1% | 0 |
| FY08E $2.95 (the Q4 2007 release's $2.90-3.00) (2008-02-22 to 2008-05-02) | 11 | +19.5% | +14.4% to +25.8% | 0 | 11 | +5.1% | 0 |
| FY08E $2.95 (the Q1 2008 release's $2.90-3.00) (2008-05-07 to 2008-08-01) | 13 | +16.0% | +12.5% to +29.3% | 0 | 13 | +7.4% | 0 |
| FY08E $2.95 (the Q2 2008 release's $2.90-3.00) (2008-08-07 to 2008-10-31) | 13 | +27.2% | +14.3% to +69.1% | 4 | 13 | +12.7% | 4 |
| FY08E $2.95 (the Q3 2008 release's $2.90-3.00) (2008-11-07 to 2008-12-26) | 8 | +36.6% | +32.5% to +44.0% | 8 | 1 | +18.3% | 6 |
| latest print Q3 2007 (2008-01-04 to 2008-02-15) | 7 | +11.1% | +6.1% to +18.6% | 0 | 7 | -4.1% | 0 |
| latest print Q4 2007 (2008-02-22 to 2008-05-02) | 11 | +19.5% | +14.4% to +25.8% | 0 | 11 | +5.1% | 0 |
| latest print Q1 2008 (2008-05-07 to 2008-08-01) | 13 | +16.0% | +12.5% to +29.3% | 0 | 13 | +7.4% | 0 |
| latest print Q2 2008 (2008-08-07 to 2008-10-31) | 13 | +27.2% | +14.3% to +69.1% | 4 | 13 | +12.7% | 4 |
| latest print Q3 2008 (2008-11-07 to 2008-12-26) | 8 | +36.6% | +32.5% to +44.0% | 8 | 1 | +18.3% | 6 |

3y (52 dates with one): 2 of 52 cleared, 42 beat SPY; range +9.9% to +63.3%; 2-year maximum drawdown -33.9% to -13.8%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier AVOID (2009-01-02 to 2009-05-01) | 13 | +31.3% | +20.6% to +35.2% | 4 | 0 | +17.7% | 1 |
| class FAIR, legacy tier WATCHLIST (2009-02-20 to 2009-04-24) | 5 | +33.5% | +29.2% to +39.3% | 3 | 0 | +23.0% | 0 |
| class RICH, legacy tier AVOID (2009-05-07 to 2009-12-31) | 35 | +12.3% | -6.9% to +39.3% | 3 | 1 | +11.8% | 31 |
| FY08E $2.95 (the Q3 2008 release's $2.90-3.00) (2009-01-02 to 2009-02-20) | 8 | +32.3% | +27.3% to +39.3% | 5 | 0 | +18.0% | 1 |
| FY09E $3.2 (the Q4 2008 release's $3.15-3.25) (2009-02-25 to 2009-05-01) | 10 | +31.3% | +20.6% to +36.0% | 2 | 0 | +21.1% | 0 |
| FY09E $3.2 (the Q1 2009 release's $3.15-3.25) (2009-05-07 to 2009-07-31) | 13 | +21.4% | +11.5% to +39.3% | 3 | 0 | +20.9% | 10 |
| FY09E $3.2 (the Q2 2009 release's $3.15-3.25) (2009-08-06 to 2009-10-23) | 12 | +12.2% | +8.4% to +14.8% | 0 | 1 | +11.2% | 11 |
| FY09E $3.2 (the Q3 2009 release's $3.15-3.25) (2009-10-30 to 2009-12-31) | 10 | +0.5% | -6.9% to +13.8% | 0 | 0 | +3.8% | 10 |
| latest print Q3 2008 (2009-01-02 to 2009-02-20) | 8 | +32.3% | +27.3% to +39.3% | 5 | 0 | +18.0% | 1 |
| latest print Q4 2008 (2009-02-25 to 2009-05-01) | 10 | +31.3% | +20.6% to +36.0% | 2 | 0 | +21.1% | 0 |
| latest print Q1 2009 (2009-05-07 to 2009-07-31) | 13 | +21.4% | +11.5% to +39.3% | 3 | 0 | +20.9% | 10 |
| latest print Q2 2009 (2009-08-06 to 2009-10-23) | 12 | +12.2% | +8.4% to +14.8% | 0 | 1 | +11.2% | 11 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +0.5% | -6.9% to +13.8% | 0 | 0 | +3.8% | 10 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range +1.2% to +41.2%; 2-year maximum drawdown -24.1% to -12.6%.

## What it suggests (hypotheses, not rules)

- **The window's crisis floor made the class a market-timing call more than a valuation call.** With the 2001-2003 energy crisis and
  Chapter 11 prices in the P/E window (the 10th percentile at 4.0-4.4x), Ratio B stayed high and the class read RICH or AVOID on most
  dates whatever the price did. In 2008 the 28 RICH dates beat SPY by 21-37pp over two years (a defensive utility through the crash),
  so none of those calls held; in 2009 the 35 RICH dates lagged SPY's recovery and 31 held. The same reading of the same company scored
  0 of 28 and then 31 of 35 for reasons the model never saw (the market's path), which says the call carried little stock-specific
  information here. A hypothesis to test on other tickers whose windows hold a bankruptcy or crisis: whether excluding those years from
  the P/E window (the sensitivity that moves 93 classes to FAIR or CHEAP) would have scored better or worse across names, decided by a new
  method version and a full re-run, never for PCG alone.
- **The two CHEAP dates were the October 2008 sell-off** ($29.70 and $30.80, 10.1-10.4x FY08E): +63% and +69% over two years, the best
  of the series. A two-date sample.
- **FAIR in late 2008 and early 2009 was the better entry** (median +31% over two years, 17 of 40 clearing the hurdle), but it lagged
  SPY's 2009 rebound by a median 10pp, so FAIR's own check (within 15pp of SPY) held on only 9.
- **The 3-year view:** 2 of 52 dates of 2008 cleared the hurdle over three years (42 beat SPY); none of 2009's 53 did (and none beat SPY).
- **Profile drift (label only):** every date was DURABLE, risk 2 point in time; today's profile reads SPECIAL, risk 3 (the later
  wildfire liabilities and the 2019 Chapter 11 case, none of it public before 2010 and none of it an input).

The judgement calls that could carry hindsight are listed in retro/README.md, "PCG"; nothing here changes them.


# PCG 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight.** It reads `outcome.json` (labels), which no model, builder, fact sheet or rule may use. The
patterns are hypotheses to test on other tickers or periods, never rules to fold back into this archive (retro/README.md, "The one rule").
Written after the 2010-2013 build, the validation outputs, the README section and the firewall result were committed and pushed. Tables from
`python3 retro/generators/pcg/findings_tables.py 2010,2011,2012,2013`; "Call held" is `retro_tool`'s check (RICH: misses the 15%/yr hurdle
and lags SPY; FAIR: within 15pp of SPY; CHEAP: clears the hurdle or beats SPY).

## The 209 dates at a glance

| Class | Dates | Median 2-yr total return | Median vs SPY | Median m12-24 avg price | Cleared hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|---|
| RICH (AVOID) | 181 | +13.5% | -17.0pp | +0.6% | 32 | 25 | 145 |
| FAIR (WATCHLIST) | 28 | +9.4% | -38.7pp | +5.3% | 0 | 0 | 0 |

All dates: median 2-year total return +12.8%; 32 of 209 cleared the 15%/yr hurdle, 25 beat SPY, 145 calls held. The 2-year price landed
nearest the BASE scenario on 127 dates, BULL on 38 and XBULL on 44; never near BEAR.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-12-31) | 52 | +6.9% | -9.4% to +20.7% | 0 | 0 | -4.2% | 52 |
| FY09E $3.2 (the Q3 2009 release's $3.15-3.25) (2010-01-08 to 2010-02-12) | 6 | +5.3% | -0.2% to +9.4% | 0 | 0 | +0.7% | 6 |
| FY10E $3.425 (the Q4 2009 release's $3.35-3.50) (2010-02-19 to 2010-04-30) | 11 | +8.3% | +6.3% to +10.1% | 0 | 0 | -1.8% | 11 |
| FY10E $3.425 (the Q1 2010 release's $3.35-3.50) (2010-05-07 to 2010-07-30) | 13 | +13.2% | +9.4% to +20.7% | 0 | 0 | -1.0% | 13 |
| FY10E $3.425 (the Q2 2010 release's $3.35-3.50) (2010-08-05 to 2010-10-29) | 13 | +0.7% | -4.6% to +10.9% | 0 | 0 | -7.3% | 13 |
| FY10E $3.425 (the Q3 2010 release's $3.35-3.50) (2010-11-05 to 2010-12-31) | 9 | -7.0% | -9.4% to -5.3% | 0 | 0 | -10.3% | 9 |
| latest print Q3 2009 (2010-01-08 to 2010-02-12) | 6 | +5.3% | -0.2% to +9.4% | 0 | 0 | +0.7% | 6 |
| latest print Q4 2009 (2010-02-19 to 2010-04-30) | 11 | +8.3% | +6.3% to +10.1% | 0 | 0 | -1.8% | 11 |
| latest print Q1 2010 (2010-05-07 to 2010-07-30) | 13 | +13.2% | +9.4% to +20.7% | 0 | 0 | -1.0% | 13 |
| latest print Q2 2010 (2010-08-05 to 2010-10-29) | 13 | +0.7% | -4.6% to +10.9% | 0 | 0 | -7.3% | 13 |
| latest print Q3 2010 (2010-11-05 to 2010-12-31) | 9 | -7.0% | -9.4% to -5.3% | 0 | 0 | -10.3% | 9 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -4.4% to +26.5%
1y range -17.2 17.9 excess 2y -37.3 -6.8
drawdown -24.1 -23.0

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-07-29) | 30 | +12.4% | -6.2% to +20.4% | 0 | 0 | -3.7% | 30 |
| class FAIR, legacy tier WATCHLIST (2011-08-05 to 2011-12-30) | 22 | +9.8% | +1.7% to +21.3% | 0 | 0 | +5.8% | 0 |
| FY10E $3.425 (the Q3 2010 release's $3.35-3.50) (2011-01-07 to 2011-02-11) | 6 | -1.8% | -6.2% to -0.4% | 0 | 0 | -7.7% | 6 |
| FY11E $3.725 (the Q4 2010 release's $3.65-3.80) (2011-02-18 to 2011-04-29) | 11 | +8.7% | -1.5% to +13.8% | 0 | 0 | -4.3% | 11 |
| FY11E $3.525 (the Q1 2011 release's $3.45-3.60) (2011-05-05 to 2011-07-29) | 13 | +14.7% | +9.0% to +20.4% | 0 | 0 | +2.8% | 13 |
| FY11E $3.525 (the Q2 2011 release's $3.45-3.60) (2011-08-05 to 2011-10-28) | 13 | +6.4% | +1.7% to +21.3% | 0 | 0 | +2.6% | 0 |
| FY11E $3.525 (the Q3 2011 release's $3.45-3.60) (2011-11-04 to 2011-12-30) | 9 | +12.4% | +6.5% to +18.8% | 0 | 0 | +8.2% | 0 |
| latest print Q3 2010 (2011-01-07 to 2011-02-11) | 6 | -1.8% | -6.2% to -0.4% | 0 | 0 | -7.7% | 6 |
| latest print Q4 2010 (2011-02-18 to 2011-04-29) | 11 | +8.7% | -1.5% to +13.8% | 0 | 0 | -4.3% | 11 |
| latest print Q1 2011 (2011-05-05 to 2011-07-29) | 13 | +14.7% | +9.0% to +20.4% | 0 | 0 | +2.8% | 13 |
| latest print Q2 2011 (2011-08-05 to 2011-10-28) | 13 | +6.4% | +1.7% to +21.3% | 0 | 0 | +2.6% | 0 |
| latest print Q3 2011 (2011-11-04 to 2011-12-30) | 9 | +12.4% | +6.5% to +18.8% | 0 | 0 | +8.2% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -3.3% to +49.9%
1y range -10.1 18.1 excess 2y -48.8 -6.8
drawdown -22.3 -14.9

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2012-01-06 to 2012-02-10) | 6 | +9.1% | +5.5% to +11.2% | 0 | 0 | +5.3% | 0 |
| class RICH, legacy tier AVOID (2012-02-17 to 2012-12-28) | 46 | +13.0% | +4.4% to +46.2% | 6 | 0 | -0.1% | 40 |
| FY11E $3.525 (the Q3 2011 release's $3.45-3.60) (2012-01-06 to 2012-02-10) | 6 | +9.1% | +5.5% to +11.2% | 0 | 0 | +5.3% | 0 |
| FY12E $3.2 (the Q4 2011 release's $3.10-3.30) (2012-02-17 to 2012-04-27) | 11 | +12.2% | +4.9% to +14.3% | 0 | 0 | +0.8% | 11 |
| FY12E $3.2 (the Q1 2012 release's $3.10-3.30) (2012-05-03 to 2012-08-03) | 14 | +10.8% | +4.4% to +18.2% | 0 | 0 | -4.3% | 14 |
| FY12E $3.2 (the Q2 2012 release's $3.10-3.30) (2012-08-08 to 2012-10-26) | 12 | +15.2% | +5.8% to +21.0% | 0 | 0 | +2.3% | 12 |
| FY12E $3.2 (the Q3 2012 release's $3.10-3.30) (2012-11-02 to 2012-12-28) | 9 | +33.7% | +28.5% to +46.2% | 6 | 0 | +10.0% | 3 |
| latest print Q3 2011 (2012-01-06 to 2012-02-10) | 6 | +9.1% | +5.5% to +11.2% | 0 | 0 | +5.3% | 0 |
| latest print Q4 2011 (2012-02-17 to 2012-04-27) | 11 | +12.2% | +4.9% to +14.3% | 0 | 0 | +0.8% | 11 |
| latest print Q1 2012 (2012-05-03 to 2012-08-03) | 14 | +10.8% | +4.4% to +18.2% | 0 | 0 | -4.3% | 14 |
| latest print Q2 2012 (2012-08-08 to 2012-10-26) | 12 | +15.2% | +5.8% to +21.0% | 0 | 0 | +2.3% | 12 |
| latest print Q3 2012 (2012-11-02 to 2012-12-28) | 9 | +33.7% | +28.5% to +46.2% | 6 | 0 | +10.0% | 3 |
3y (52 dates with one): 3 of 52 cleared, 0 beat SPY; range +21.0% to +58.9%
1y range -1.8 16.1 excess 2y -42.3 -7.8
drawdown -18.2 -18.2

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 53 | +31.5% | +16.6% to +50.7% | 26 | 25 | +13.1% | 23 |
| FY12E $3.2 (the Q3 2012 release's $3.10-3.30) (2013-01-04 to 2013-02-15) | 7 | +45.2% | +35.1% to +50.7% | 7 | 4 | +11.8% | 0 |
| FY13E $2.65 (the Q4 2012 release's $2.55-2.75) (2013-02-22 to 2013-04-26) | 10 | +27.3% | +17.2% to +39.6% | 2 | 0 | +11.2% | 8 |
| FY13E $2.65 (the Q1 2013 release's $2.55-2.75) (2013-05-03 to 2013-07-26) | 13 | +20.3% | +16.6% to +27.2% | 0 | 0 | +11.3% | 13 |
| FY13E $2.65 (the Q2 2013 release's $2.55-2.75) (2013-08-01 to 2013-10-25) | 13 | +35.4% | +21.2% to +40.7% | 7 | 11 | +24.8% | 2 |
| FY13E $2.65 (the Q3 2013 release's $2.55-2.75) (2013-10-31 to 2013-12-31) | 10 | +39.7% | +33.0% to +42.9% | 10 | 10 | +30.3% | 0 |
| latest print Q3 2012 (2013-01-04 to 2013-02-15) | 7 | +45.2% | +35.1% to +50.7% | 7 | 4 | +11.8% | 0 |
| latest print Q4 2012 (2013-02-22 to 2013-04-26) | 10 | +27.3% | +17.2% to +39.6% | 2 | 0 | +11.2% | 8 |
| latest print Q1 2013 (2013-05-03 to 2013-07-26) | 13 | +20.3% | +16.6% to +27.2% | 0 | 0 | +11.3% | 13 |
| latest print Q2 2013 (2013-08-01 to 2013-10-25) | 13 | +35.4% | +21.2% to +40.7% | 7 | 11 | +24.8% | 2 |
| latest print Q3 2013 (2013-10-31 to 2013-12-31) | 10 | +39.7% | +33.0% to +42.9% | 10 | 10 | +30.3% | 0 |
3y (53 dates with one): 25 of 53 cleared, 48 beat SPY; range +30.3% to +67.5%
1y range -3.7 39.6 excess 2y -21.3 27.0
drawdown -20.9 -15.3

## What it suggests (hypotheses, not rules)

- **RICH held through 2010-2012 and failed in 2013.** On the 128 RICH dates of 2010-2012 the stock trailed SPY on every date and missed the
  hurdle on all but 6 (the late-2012 dates); on the 53 dates of 2013 it cleared the hurdle 26 times and beat SPY 25 times. The 2013 RICH
  call rests on the FY2013 guide ($2.55-2.75, the lowest since 2005, with the San Bruno costs and a lower authorized return on equity in
  it) putting the price at 15-18x against a 13-14x window median; the next two years' prices did not follow the guide down. A hypothesis to
  test elsewhere: a guided trough year after a one-off shock reads as RICH on the guide while the market prices the recovery.
- **The 28 FAIR dates (2011-08-05 to 2012-02-10) held none.** They lagged SPY by a median 38.7pp. They sit on the FY2011 guide after its
  cut and on BASE taken from the Q2 and Q3 2011 revenue growth (+14.0%, +9.9%); with the natural gas matters read as recurring (GAAP
  for 2011-2012 and the GAAP ranges as guides), or with every signal at BEAR, the same 28 dates would have been RICH. That is an outcome
  that favours the other reading of the batch's deciding call: recorded here as a label, not a reason to change the call or the rule.
- **The window's floor.** BEAR stayed -57.2%/yr (2003's GAAP EPS against 2002's) and the 10th-percentile P/E near 4.5x into 2011, so the
  bear price sat far below any traded price; the 2-year price never landed near BEAR. As the 2001-2003 prices aged out (2012-2013) the
  10th percentile rose to 11.6x and BEAR to -10.1%/yr, and the classes stopped depending on the Chapter 11 years: with those years out the
  rebuild moves 128 classes, nearly all before 2013.
- **San Bruno itself** (2010-09-09) did not move a class: the dates around it were RICH before and after, as the Q3 2010 release's earnings
  from operations kept the FY2010 guide and the window and BEAR were unchanged.
