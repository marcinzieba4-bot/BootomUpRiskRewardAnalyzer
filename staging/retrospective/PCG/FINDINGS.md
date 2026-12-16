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

# PCG 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight.** It reads `outcome.json` (labels), which no model, builder, fact sheet or rule may use. The
patterns are hypotheses to test on other tickers or periods, never rules to fold back into this archive (retro/README.md, "The one rule").
Written after the 2014-2017 build, the validation outputs, the README section and the firewall result were committed and pushed. Tables from
`python3 retro/generators/pcg/findings_tables.py 2014,2015,2016,2017`; "Call held" is `retro_tool`'s check (RICH: misses the 15%/yr hurdle
and lags SPY; FAIR: within 15pp of SPY; CHEAP: clears the hurdle or beats SPY).

## The 208 dates at a glance

| Class | Dates | Median 2-yr total return | Median vs SPY | Median m12-24 avg price | Cleared hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|---|
| RICH (AVOID 192, WATCHLIST, BUY, ACCUMULATE 1 each) | 195 | -15.6% | -52.4pp | +7.1% | 72 | 77 | 118 |
| CHEAP (ACCUMULATE 7, BUY 1) | 8 | +25.6% | +14.9pp | +17.2% | 1 | 8 | 8 |
| FAIR (WATCHLIST 4, ACCUMULATE 1) | 5 | +16.6% | +1.0pp | +8.0% | 0 | 3 | 5 |

All dates: median 2-year total return -9.2%; 73 of 208 cleared the 15%/yr hurdle, 88 beat SPY, 131 calls held. The 2-year price landed
nearest XBULL on 74 dates (42 of 2014, 32 of 2015), BEAR on 61 (9 of 2016 and all 52 of 2017), BASE on 57 and BULL on 16. The RICH dates
split in two: the 91 of 2014-2015 returned a median +37.6% over two years (72 cleared the hurdle, 77 beat SPY, 14 calls held); the 104
of 2016-2017 a median -58.1% (none cleared, none beat SPY, all held). The first date with a negative 2-year return is 2015-12-24.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-10-24) | 42 | +40.4% | +33.5% to +52.3% | 42 | 42 | +22.6% | 0 |
| class CHEAP, legacy tier BUY (2014-10-29 to 2014-10-29) | 1 | +33.4% | +33.4% to +33.4% | 1 | 1 | +20.9% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2014-11-07 to 2014-12-19) | 7 | +24.6% | +21.6% to +28.7% | 0 | 7 | +16.8% | 7 |
| class FAIR, legacy tier WATCHLIST (2014-12-26 to 2014-12-26) | 1 | +18.3% | +18.3% to +18.3% | 0 | 1 | +8.8% | 1 |
| FY13E $2.65 (the Q3 2013 release's $2.55-2.75) (2014-01-10 to 2014-02-07) | 5 | +38.0% | +37.2% to +43.2% | 5 | 5 | +28.9% | 0 |
| FY14E $2.72 (last full year, FY13) (2014-02-12 to 2014-10-24) | 37 | +40.6% | +33.5% to +52.3% | 37 | 37 | +20.1% | 0 |
| FY14E $3.5 (the Q3 2014 release's $3.45-3.55) (2014-10-29 to 2014-12-26) | 9 | +24.6% | +18.3% to +33.4% | 1 | 9 | +16.8% | 9 |
| latest print Q3 2013 (2014-01-10 to 2014-02-07) | 5 | +38.0% | +37.2% to +43.2% | 5 | 5 | +28.9% | 0 |
| latest print Q4 2013 (2014-02-12 to 2014-04-25) | 11 | +40.1% | +33.5% to +47.3% | 11 | 11 | +19.2% | 0 |
| latest print Q1 2014 (2014-05-02 to 2014-07-25) | 13 | +42.3% | +37.0% to +47.1% | 13 | 13 | +17.6% | 0 |
| latest print Q2 2014 (2014-08-01 to 2014-10-24) | 13 | +43.4% | +36.1% to +52.3% | 13 | 13 | +25.1% | 0 |
| latest print Q3 2014 (2014-10-29 to 2014-12-26) | 9 | +24.6% | +18.3% to +33.4% | 1 | 9 | +16.8% | 9 |
3y (51 dates with one): 38 of 51 cleared, 40 beat SPY; range -8.5% to +73.0%
1y range 1.6 48.7 excess 2y 5.1 38.9
drawdown -20.9 -20.9

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2015-01-02 to 2015-01-02) | 1 | +21.0% | +21.0% to +21.0% | 0 | 1 | +12.1% | 1 |
| class FAIR, legacy tier WATCHLIST (2015-01-09 to 2015-02-06) | 3 | +14.7% | +10.6% to +16.6% | 0 | 1 | +7.4% | 3 |
| class RICH, legacy tier AVOID (2015-01-23 to 2015-12-31) | 48 | +34.2% | -10.1% to +55.7% | 29 | 34 | +20.9% | 14 |
| class RICH, legacy tier WATCHLIST (2015-06-26 to 2015-06-26) | 1 | +43.8% | +43.8% to +43.8% | 1 | 1 | +27.9% | 0 |
| FY14E $3.5 (the Q3 2014 release's $3.45-3.55) (2015-01-02 to 2015-02-06) | 6 | +14.7% | +9.4% to +21.0% | 0 | 2 | +7.4% | 6 |
| FY15E $3.5 (last full year, FY14) (2015-02-11 to 2015-04-24) | 11 | +33.2% | +21.5% to +36.1% | 6 | 11 | +16.8% | 0 |
| FY15E $3.6 (the Q1 2015 release's $3.50-3.70) (2015-04-30 to 2015-07-24) | 13 | +37.0% | +32.3% to +43.8% | 13 | 13 | +24.0% | 0 |
| FY15E $3.0 (the Q2 2015 release's $2.90-3.10) (2015-07-30 to 2015-10-23) | 13 | +37.9% | +6.2% to +55.7% | 11 | 11 | +22.4% | 2 |
| FY15E $3.05 (the Q3 2015 release's $3.00-3.10) (2015-10-29 to 2015-12-31) | 10 | +10.1% | -10.1% to +16.9% | 0 | 0 | +22.6% | 10 |
| latest print Q3 2014 (2015-01-02 to 2015-02-06) | 6 | +14.7% | +9.4% to +21.0% | 0 | 2 | +7.4% | 6 |
| latest print Q4 2014 (2015-02-11 to 2015-04-24) | 11 | +33.2% | +21.5% to +36.1% | 6 | 11 | +16.8% | 0 |
| latest print Q1 2015 (2015-04-30 to 2015-07-24) | 13 | +37.0% | +32.3% to +43.8% | 13 | 13 | +24.0% | 0 |
| latest print Q2 2015 (2015-07-30 to 2015-10-23) | 13 | +37.9% | +6.2% to +55.7% | 11 | 11 | +22.4% | 2 |
| latest print Q3 2015 (2015-10-29 to 2015-12-31) | 10 | +10.1% | -10.1% to +16.9% | 0 | 0 | +22.6% | 10 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -49.8% to +8.0%
1y range -8.0 34.9 excess 2y -44.7 24.4
drawdown -37.9 -11.2

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | -21.7% | -59.5% to -6.4% | 0 | 0 | -17.8% | 52 |
| FY15E $3.05 (the Q3 2015 release's $3.00-3.10) (2016-01-08 to 2016-02-12) | 6 | -9.9% | -22.5% to -6.4% | 0 | 0 | +20.3% | 6 |
| FY16E $3.75 (the Q4 2015 release's $3.65-3.85) (2016-02-19 to 2016-04-29) | 11 | -20.8% | -21.8% to -14.5% | 0 | 0 | +0.7% | 11 |
| FY16E $3.75 (the Q1 2016 release's $3.65-3.85) (2016-05-05 to 2016-07-22) | 12 | -26.6% | -32.4% to -19.0% | 0 | 0 | -13.9% | 12 |
| FY16E $3.75 (the Q2 2016 release's $3.65-3.85) (2016-07-29 to 2016-10-28) | 14 | -21.4% | -29.5% to -15.6% | 0 | 0 | -22.4% | 14 |
| FY16E $3.75 (the Q3 2016 release's $3.65-3.85) (2016-11-04 to 2016-12-30) | 9 | -54.0% | -59.5% to -17.3% | 0 | 0 | -25.8% | 9 |
| latest print Q3 2015 (2016-01-08 to 2016-02-12) | 6 | -9.9% | -22.5% to -6.4% | 0 | 0 | +20.3% | 6 |
| latest print Q4 2015 (2016-02-19 to 2016-04-29) | 11 | -20.8% | -21.8% to -14.5% | 0 | 0 | +0.7% | 11 |
| latest print Q1 2016 (2016-05-05 to 2016-07-22) | 12 | -26.6% | -32.4% to -19.0% | 0 | 0 | -13.9% | 12 |
| latest print Q2 2016 (2016-07-29 to 2016-10-28) | 14 | -21.4% | -29.5% to -15.6% | 0 | 0 | -22.4% | 14 |
| latest print Q3 2016 (2016-11-04 to 2016-12-30) | 9 | -54.0% | -59.5% to -17.3% | 0 | 0 | -25.8% | 9 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -90.4% to -54.6%
1y range -23.8 21.6 excess 2y -84.5 -46.5
drawdown -75.2 -39.2

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-15) | 50 | -73.0% | -91.2% to -57.6% | 0 | 0 | -55.9% | 50 |
| class RICH, legacy tier BUY (2017-12-22 to 2017-12-22) | 1 | -75.3% | -75.3% to -75.3% | 0 | 0 | -65.8% | 1 |
| class RICH, legacy tier ACCUMULATE (2017-12-29 to 2017-12-29) | 1 | -76.7% | -76.7% to -76.7% | 0 | 0 | -66.5% | 1 |
| FY16E $3.75 (the Q3 2016 release's $3.65-3.85) (2017-01-06 to 2017-02-10) | 6 | -75.1% | -85.7% to -57.6% | 0 | 0 | -34.8% | 6 |
| FY17E $3.65 (the Q4 2016 release's $3.55-3.75) (2017-02-17 to 2017-04-28) | 11 | -69.1% | -73.4% to -63.5% | 0 | 0 | -47.0% | 11 |
| FY17E $3.65 (the Q1 2017 release's $3.55-3.75) (2017-05-03 to 2017-07-21) | 12 | -70.0% | -73.6% to -64.7% | 0 | 0 | -55.5% | 12 |
| FY17E $3.65 (the Q2 2017 release's $3.55-3.75) (2017-07-28 to 2017-10-27) | 14 | -83.5% | -91.2% to -71.5% | 0 | 0 | -64.8% | 14 |
| FY17E $3.65 (the Q3 2017 release's $3.55-3.75) (2017-11-03 to 2017-12-29) | 9 | -86.2% | -88.7% to -75.3% | 0 | 0 | -69.6% | 9 |
| latest print Q3 2016 (2017-01-06 to 2017-02-10) | 6 | -75.1% | -85.7% to -57.6% | 0 | 0 | -34.8% | 6 |
| latest print Q4 2016 (2017-02-17 to 2017-04-28) | 11 | -69.1% | -73.4% to -63.5% | 0 | 0 | -47.0% | 11 |
| latest print Q1 2017 (2017-05-03 to 2017-07-21) | 12 | -70.0% | -73.6% to -64.7% | 0 | 0 | -55.5% | 12 |
| latest print Q2 2017 (2017-07-28 to 2017-10-27) | 14 | -83.5% | -91.2% to -71.5% | 0 | 0 | -64.8% | 14 |
| latest print Q3 2017 (2017-11-03 to 2017-12-29) | 9 | -86.2% | -88.7% to -75.3% | 0 | 0 | -69.6% | 9 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -86.2% to -69.1%
1y range -55.9 -15.6 excess 2y -112.4 -73.1
drawdown -93.3 -75.2

## What it suggests (hypotheses, not rules)

- **The rollover anchor in a rate case year.** The 42 RICH dates of 2014 to 2014-10-24 rest on FY13's $2.72 (and on 5 dates the FY2013
  guide's $2.65) because the Q4 2013 release gave no 2014 range "in view of pending major rate cases"; the year's earnings from operations
  came in at $3.50 with the 2014 GRC decision (the Q3 2014 range was $3.45-3.55), and every one of the 42 cleared the hurdle and beat SPY.
  The 37 dates of 2014-02-12 to 2014-10-24 had no guide to read, so the "no EPS guide" rebuild leaves them as they are. A
  hypothesis to test elsewhere: when a regulated company withholds guidance pending a rate decision, the last full year's EPS understates
  the year the decision lands in.
- **CHEAP and FAIR held every call** (late 2014 to early 2015, 13 dates): they sit on the FY2014 range and BASE taken from the Q3 2014
  quarter's +18.3% revenue growth (the GRC decision's retroactive revenue), and the stock beat SPY on all 8 CHEAP dates.
- **RICH from 2016 held, for reasons the model does not carry.** The 104 RICH dates of 2016-2017 lost a median 58% over two years; the 52
  of 2017 landed nearest BEAR on every date and fell 58-91% (2-year drawdowns to -93%), through the 2017-2018 wildfires and the 2019
  Chapter 11 filing. The model's BEAR (-15.5%/yr EPS at 11.8x, about $31) sat far above where the stock went; the RICH class came from the
  price against a 13.7x window median on guided earnings from operations, not from any reading of wildfire liability (DURABLE, risk 2,
  no theme). A hypothesis: an uninsurable tail (a utility's inverse condemnation liability) is outside what an earnings-based scenario
  band can price; the class was right, the bear anatomy was not.
- **The batch's own readings moved little.** The Butte fire costs read as one-offs moved no class; every item impacting comparability
  read as recurring (GAAP) moves 24 classes, mostly RICH to FAIR from 2014-12-26 on, which on the 2016-2017 dates would have turned held
  RICH calls into FAIR calls that lagged SPY far beyond 15pp: recorded as a label, not a reason to change the call or the rule.
- **The dividend suspension** (2017-12-20) left the two last dates RICH (the tier BUY and ACCUMULATE as the price fell to 12.2x); both lost
  about three quarters of their value over two years.

# PCG 2018-2021: hindsight findings

HINDSIGHT. Computed from `outcome.json` (labels, never inputs) after the 2018-2021 build. Everything below is a label on the archive; its
patterns are hypotheses to test on other tickers or periods, never rules to fold back into this archive (retro/README.md, "The one rule").
Written after the 2018-2021 build, the validation outputs, the README section and the firewall result were committed and pushed. Tables from
`python3 retro/generators/pcg/findings_tables.py 2018,2019,2020,2021`; "Call held" is `retro_tool`'s check (RICH: misses the 15%/yr hurdle
and lags SPY; FAIR: within 15pp of SPY; CHEAP: clears the hurdle or beats SPY).

## The 209 dates at a glance

| Class | Dates | Median 2-yr total return | Median vs SPY | Median m12-24 avg price | Cleared hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|---|
| CHEAP (BUY 146) | 146 | +8.4% | -36.3pp | +1.2% | 39 | 52 | 55 |
| RICH (AVOID 27, BUY 14, ACCUMULATE 14, WATCHLIST 5) | 60 | -68.6% | -75.4pp | -65.3% | 27 | 27 | 33 |
| FAIR (BUY 3) | 3 | -71.9% | -87.6pp | -69.9% | 0 | 0 | 0 |

All dates: median 2-year total return +4.1%; 66 of 209 cleared the 15%/yr hurdle, 79 beat SPY, 88 calls held. The 2-year price landed
nearest BEAR on 182 dates (every date of 2018-2020 and 25 of 2021), BULL on 14 and XBULL on 13 (all in 2021). The first date with a
positive 2-year return is 2019-01-18 (the week of the Chapter 11 announcement, $7.23).

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2018-01-05 to 2018-07-13) | 14 | -73.9% | -81.2% to -56.4% | 0 | 0 | -66.5% | 14 |
| class FAIR, legacy tier BUY (2018-02-02 to 2018-06-29) | 3 | -71.9% | -78.7% to -63.3% | 0 | 0 | -69.9% | 0 |
| class CHEAP, legacy tier BUY (2018-02-09 to 2018-12-28) | 16 | -55.0% | -79.2% to -46.1% | 0 | 0 | -61.3% | 0 |
| class RICH, legacy tier ACCUMULATE (2018-03-16 to 2018-10-26) | 14 | -79.4% | -80.2% to -73.8% | 0 | 0 | -73.9% | 14 |
| class RICH, legacy tier WATCHLIST (2018-10-05 to 2018-11-06) | 5 | -79.1% | -79.7% to -77.9% | 0 | 0 | -77.9% | 5 |
| FY17E $3.65 (the Q3 2017 release's $3.55-3.75) (2018-01-05 to 2018-02-02) | 5 | -70.5% | -76.7% to -63.3% | 0 | 0 | -66.5% | 4 |
| FY18E $3.68 (last full year, FY17) (2018-02-09 to 2018-12-28) | 47 | -77.5% | -81.2% to -46.1% | 0 | 0 | -70.4% | 29 |
| latest print Q3 2017 (2018-01-05 to 2018-02-02) | 5 | -70.5% | -76.7% to -63.3% | 0 | 0 | -66.5% | 4 |
| latest print Q4 2017 (2018-02-09 to 2018-04-27) | 12 | -74.4% | -81.2% to -55.0% | 0 | 0 | -66.5% | 10 |
| latest print Q1 2018 (2018-05-04 to 2018-07-20) | 12 | -73.9% | -79.7% to -69.7% | 0 | 0 | -70.4% | 7 |
| latest print Q2 2018 (2018-07-27 to 2018-11-02) | 15 | -79.3% | -80.2% to -77.9% | 0 | 0 | -77.1% | 11 |
| latest print Q3 2018 (2018-11-06 to 2018-12-28) | 8 | -51.4% | -79.1% to -46.1% | 0 | 0 | -55.6% | 1 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -80.5% to -46.9%
1y range -89.2 -44.9 excess 2y -110.5 -71.1
drawdown -92.2 -84.4

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-12-27) | 52 | -35.3% | -55.3% to +133.2% | 8 | 7 | -36.2% | 8 |
| FY18E $3.68 (last full year, FY17) (2019-01-04 to 2019-02-22) | 8 | -16.3% | -50.0% to +69.3% | 1 | 1 | -22.4% | 1 |
| FY19E $4.0 (last full year, FY18) (2019-03-01 to 2019-12-27) | 44 | -36.3% | -55.3% to +133.2% | 7 | 6 | -37.0% | 7 |
| latest print Q3 2018 (2019-01-04 to 2019-02-22) | 8 | -16.3% | -50.0% to +69.3% | 1 | 1 | -22.4% | 1 |
| latest print Q4 2018 (2019-03-01 to 2019-04-26) | 9 | -42.4% | -53.9% to -35.3% | 0 | 0 | -45.2% | 0 |
| latest print Q1 2019 (2019-05-03 to 2019-08-02) | 14 | -47.4% | -55.3% to -36.3% | 0 | 0 | -42.4% | 0 |
| latest print Q2 2019 (2019-08-09 to 2019-11-01) | 13 | -10.2% | -52.4% to +133.2% | 3 | 2 | +2.9% | 3 |
| latest print Q3 2019 (2019-11-08 to 2019-12-27) | 8 | +66.0% | +9.1% to +79.2% | 4 | 4 | +45.9% | 4 |
3y (52 dates with one): 11 of 52 cleared, 12 beat SPY; range -56.4% to +202.6%
1y range -62.8 105.0 excess 2y -107.9 78.4
drawdown -84.4 -60.0

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2020-01-03 to 2020-12-31) | 53 | +18.6% | -34.8% to +60.4% | 11 | 20 | +6.7% | 22 |
| FY19E $4.0 (last full year, FY18) (2020-01-03 to 2020-02-14) | 7 | -14.7% | -30.4% to +19.9% | 0 | 0 | -23.7% | 0 |
| FY20E $3.93 (last full year, FY19) (2020-02-19 to 2020-12-31) | 46 | +24.8% | -34.8% to +60.4% | 11 | 20 | +10.1% | 22 |
| latest print Q3 2019 (2020-01-03 to 2020-02-14) | 7 | -14.7% | -30.4% to +19.9% | 0 | 0 | -23.7% | 0 |
| latest print Q4 2019 (2020-02-19 to 2020-04-24) | 10 | +7.8% | -34.8% to +60.4% | 2 | 0 | +3.4% | 2 |
| latest print Q1 2020 (2020-05-01 to 2020-07-24) | 13 | +8.4% | -4.3% to +24.8% | 0 | 0 | +8.5% | 0 |
| latest print Q2 2020 (2020-07-31 to 2020-10-23) | 13 | +33.6% | +16.1% to +42.3% | 7 | 10 | +20.2% | 10 |
| latest print Q3 2020 (2020-10-30 to 2020-12-31) | 10 | +30.2% | +18.6% to +59.5% | 2 | 10 | +1.6% | 10 |
3y (53 dates with one): 28 of 53 cleared, 40 beat SPY; range -11.1% to +121.6%
1y range -33.5 56.0 excess 2y -77.9 40.0
drawdown -60.0 -33.5

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2021-01-08 to 2021-12-31) | 25 | +43.0% | +29.6% to +54.0% | 20 | 25 | +19.3% | 25 |
| class RICH, legacy tier AVOID (2021-04-30 to 2021-10-29) | 27 | +67.8% | +34.6% to +100.9% | 27 | 27 | +45.7% | 0 |
| FY20E $3.93 (last full year, FY19) (2021-01-08 to 2021-02-19) | 7 | +31.7% | +29.8% to +40.5% | 3 | 7 | +9.1% | 7 |
| FY21E $3.93 (last full year, FY19) (2021-02-26 to 2021-12-31) | 18 | +46.8% | +29.6% to +54.0% | 17 | 18 | +33.2% | 18 |
| FY21E $0.14 (the Q1 2021 release's GAAP $0.07 to $0.21) (2021-04-30 to 2021-07-23) | 13 | +62.9% | +51.1% to +94.8% | 13 | 13 | +41.2% | 0 |
| FY21E $0.08 (the Q2 2021 release's GAAP $0.01 to $0.15) (2021-07-30 to 2021-10-29) | 14 | +79.9% | +34.6% to +100.9% | 14 | 14 | +70.0% | 0 |
| latest print Q3 2020 (2021-01-08 to 2021-02-19) | 7 | +31.7% | +29.8% to +40.5% | 3 | 7 | +9.1% | 7 |
| latest print Q4 2020 (2021-02-26 to 2021-04-23) | 9 | +45.2% | +29.6% to +54.0% | 8 | 9 | +18.7% | 9 |
| latest print Q1 2021 (2021-04-30 to 2021-07-23) | 13 | +62.9% | +51.1% to +94.8% | 13 | 13 | +41.2% | 0 |
| latest print Q2 2021 (2021-07-30 to 2021-10-29) | 14 | +79.9% | +34.6% to +100.9% | 14 | 14 | +70.0% | 0 |
| latest print Q3 2021 (2021-11-02 to 2021-12-31) | 9 | +47.2% | +36.9% to +48.6% | 9 | 9 | +37.6% | 9 |
3y (52 dates with one): 37 of 52 cleared, 51 beat SPY; range +35.0% to +118.3%
1y range -6.3 39.4 excess 2y 20.5 96.4
drawdown -32.3 -24.9

## What it suggests (hypotheses, not rules)

- **CHEAP on earnings the company no longer earned per share.** The 146 CHEAP dates split by period: the 9 of 2018 to the Camp fire lost a
  median 77.5% (no call held); the 59 from 2018-11-16 to 2019 lost a median 39.2% (8 held); the 53 of 2020 returned +18.6% (22 held); the 25
  of 2021 +43.0% (all held). Every CHEAP date from the Camp fire on rests on FY17's, FY18's or FY19's earnings from operations ($3.68-$4.00)
  per share of a company whose wildfire liabilities were being settled for stock: the 2020 Plan's issuance took the diluted count from 528
  million to 1,257 million for the year (about 2,100 million by 2021), so the 1.2-5.9x P/E was on a per-share figure no later year was
  likely to repeat. A hypothesis to test elsewhere: when a bankruptcy plan pays claims in new equity, the rollover rule's last full year of
  per-share earnings overstates the next ones; the price-state call needs the post-plan share count, which no frozen rule here reads.
- **The 2018 RICH and FAIR dates held, for reasons the model did not carry** (as in 2016-2017). The 36 RICH and FAIR dates of 2018 (to
  2018-11-06) lost 56-81% over two years; the model's RICH came from the price against a 13.5x window median on FY17's $3.68, its BEAR
  (worst year -15.5%/yr at an 11.7x P/E, about $31) far above where the stock went. The wildfire liability that drove it was outside any
  earnings-based band (DURABLE, risk 2, no theme), the 2014-2017 findings' hypothesis seen again.
- **The 27 RICH dates of mid-2021 failed on the GAAP ranges.** FY21E $0.14 and $0.08, the Q1 and Q2 2021 GAAP ranges with $1.8-2.0 billion of
  non-core items in, put the price at 66-149x; the stock returned +35% to +101% over two years and every one beat SPY. The non-GAAP core
  range ($0.95-1.05) would have put it near 10x; the core range was left unused because it excludes the Wildfire Fund amortization, a
  recurring expense (the EIX reading). The sensitivity "the GAAP ranges unused" moves exactly these 27 dates to CHEAP. A hypothesis:
  a GAAP range dominated by one-time items (here a securitization charge and Chapter 11 costs) is a poor anchor even when the company's
  adjusted range removes one recurring line; recorded as a label, not a reason to change the rule.
- **The loss-midpoint reading held.** The 18 CHEAP dates that fell back on FY19's $3.93 because the Q4 2020 and Q3 2021 GAAP ranges had loss
  midpoints all held (+30% to +54%), where keeping the last positive range would have made them RICH.
- **No date of 2018-2020 escaped the BEAR landing.** Every 2018-2020 date's two-year price landed nearest BEAR; only the 2021 dates landed near BULL or XBULL, as the stock rose from about $9 to $16-17 by 2023.


# PCG 2022-2026: hindsight findings

HINDSIGHT. Computed from `outcome.json` (labels, never inputs) after the 2022-2026 build. Everything below is a label on the archive; its
patterns are hypotheses to test on other tickers or periods, never rules to fold back into this archive (retro/README.md, "The one rule").
Written after the 2022-2026 build, the validation outputs, the README section and the firewall result were committed and pushed. Tables from
`python3 retro/generators/pcg/findings_tables.py 2022,2023,2024,2025,2026`; "Call held" is `retro_tool`'s check (RICH: misses the 15%/yr hurdle
and lags SPY; FAIR: within 15pp of SPY; CHEAP: clears the hurdle or beats SPY). Only the 154 dates to 2024-12-13 have a 2-year horizon; the
104 from 2024-12-20 have none yet (1-year returns exist to 2025-12-12).

## The 154 dates with a 2-year horizon at a glance

| Class | Dates | Median 2-yr total return | Median vs SPY | Median m12-24 avg price | Cleared hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|---|
| CHEAP (BUY 10, ACCUMULATE 10, WATCHLIST 4) | 24 | +50.0% | +25.2pp | +47.8% | 24 | 24 | 24 |
| FAIR (WATCHLIST 14) | 14 | +13.0% | -20.5pp | -2.9% | 4 | 5 | 3 |
| RICH (AVOID 116) | 116 | -2.3% | -49.3pp | +3.2% | 17 | 9 | 99 |

All 154: median 2-year total return +1.5%; 45 cleared the 15%/yr hurdle, 38 beat SPY, 126 calls held. The 2-year price landed nearest
BULL on 83 dates, BASE on 42, XBULL on 24 and BEAR on 5. On a 1-year horizon (206 dates to 2025-12-12): CHEAP 26 median +39.0% (all 26
beat SPY), FAIR 14 +3.2%, RICH 166 +3.3% (median -18.3pp against SPY, 19 beat it).

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-07-15) | 10 | +67.6% | +34.0% to +82.0% | 10 | 10 | +65.7% | 10 |
| class CHEAP, legacy tier ACCUMULATE (2022-02-11 to 2022-07-22) | 10 | +52.6% | +38.8% to +72.0% | 10 | 10 | +49.7% | 10 |
| class CHEAP, legacy tier WATCHLIST (2022-03-25 to 2022-04-22) | 4 | +37.1% | +35.1% to +39.9% | 4 | 4 | +39.6% | 4 |
| class FAIR, legacy tier WATCHLIST (2022-04-08 to 2022-06-03) | 5 | +40.8% | +31.1% to +49.6% | 4 | 5 | +34.9% | 3 |
| class RICH, legacy tier AVOID (2022-07-29 to 2022-12-30) | 23 | +43.2% | +22.1% to +68.6% | 17 | 9 | +22.4% | 6 |
| FY21E $3.93 (last full year, FY19) (2022-01-07 to 2022-02-04) | 5 | +37.9% | +34.0% to +46.6% | 5 | 5 | +37.1% | 5 |
| FY22E $1.06 (the Q4 2021 release's GAAP $0.89 to $1.23) (2022-02-11 to 2022-04-22) | 11 | +39.9% | +31.1% to +52.7% | 10 | 11 | +46.1% | 11 |
| FY22E $1.005 (the Q1 2022 release's GAAP $0.85 to $1.16) (2022-04-29 to 2022-07-22) | 13 | +67.6% | +36.6% to +82.0% | 13 | 13 | +55.5% | 11 |
| FY22E $0.88 (the Q2 2022 release's GAAP $0.74 to $1.02) (2022-07-29 to 2022-10-21) | 13 | +53.3% | +32.3% to +68.6% | 13 | 9 | +38.0% | 0 |
| FY22E $0.905 (the Q3 2022 release's GAAP $0.80 to $1.01) (2022-10-28 to 2022-12-30) | 10 | +31.5% | +22.1% to +43.2% | 4 | 0 | +17.0% | 6 |
| latest print Q3 2021 (2022-01-07 to 2022-02-04) | 5 | +37.9% | +34.0% to +46.6% | 5 | 5 | +37.1% | 5 |
| latest print Q4 2021 (2022-02-11 to 2022-04-22) | 11 | +39.9% | +31.1% to +52.7% | 10 | 11 | +46.1% | 11 |
| latest print Q1 2022 (2022-04-29 to 2022-07-22) | 13 | +67.6% | +36.6% to +82.0% | 13 | 13 | +55.5% | 11 |
| latest print Q2 2022 (2022-07-29 to 2022-10-21) | 13 | +53.3% | +32.3% to +68.6% | 13 | 9 | +38.0% | 0 |
| latest print Q3 2022 (2022-10-28 to 2022-12-30) | 10 | +31.5% | +22.1% to +43.2% | 4 | 0 | +17.0% | 6 |
3y (52 dates with one): 1 of 52 cleared, 10 beat SPY; range -4.2% to +64.2%
1y range 3.7 77.9 excess 2y -39.2 43.4
drawdown -24.9 -16.5

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 52 | -1.5% | -24.9% to +25.4% | 0 | 0 | +5.4% | 52 |
| FY22E $0.905 (the Q3 2022 release's GAAP $0.80 to $1.01) (2023-01-06 to 2023-02-17) | 7 | +1.8% | -2.1% to +25.4% | 0 | 0 | +17.6% | 7 |
| FY23E $1.055 (the Q4 2022 release's GAAP $0.98 to $1.13) (2023-02-24 to 2023-04-28) | 10 | +1.5% | -1.1% to +9.9% | 0 | 0 | +13.5% | 10 |
| FY23E $1.065 (the Q1 2023 release's GAAP $1.00 to $1.13) (2023-05-05 to 2023-07-21) | 12 | -13.1% | -24.9% to +7.3% | 0 | 0 | +6.3% | 12 |
| FY23E $1.085 (the Q2 2023 release's GAAP $1.04 to $1.13) (2023-07-28 to 2023-10-20) | 13 | -10.0% | -20.2% to +5.0% | 0 | 0 | +3.3% | 13 |
| FY23E $1.035 (the Q3 2023 release's GAAP $0.99 to $1.08) (2023-10-27 to 2023-11-24) | 5 | -5.0% | -10.7% to +4.8% | 0 | 0 | -1.8% | 5 |
| FY23E $1.06 (the investor presentation of 2023-11-28 (8-K Item 7.01)'s GAAP $1.04 to $1.08) (2023-12-01 to 2023-12-29) | 5 | -10.6% | -14.4% to -8.4% | 0 | 0 | -9.5% | 5 |
| latest print Q3 2022 (2023-01-06 to 2023-02-17) | 7 | +1.8% | -2.1% to +25.4% | 0 | 0 | +17.6% | 7 |
| latest print Q4 2022 (2023-02-24 to 2023-04-28) | 10 | +1.5% | -1.1% to +9.9% | 0 | 0 | +13.5% | 10 |
| latest print Q1 2023 (2023-05-05 to 2023-07-21) | 12 | -13.1% | -24.9% to +7.3% | 0 | 0 | +6.3% | 12 |
| latest print Q2 2023 (2023-07-28 to 2023-10-20) | 13 | -10.0% | -20.2% to +5.0% | 0 | 0 | +3.3% | 13 |
| latest print Q3 2023 (2023-10-27 to 2023-12-29) | 10 | -8.4% | -14.4% to +4.8% | 0 | 0 | -8.4% | 10 |
3y (50 dates with one): 0 of 52 cleared, 0 beat SPY; range -23.2% to +19.5%
1y range -1.6 29.0 excess 2y -72.0 -27.8
drawdown -39.9 -16.5

## 2024 (50 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-13) | 41 | -9.3% | -36.5% to +11.6% | 0 | 0 | -11.9% | 41 |
| class FAIR, legacy tier WATCHLIST (2024-02-23 to 2024-04-19) | 9 | +9.6% | +3.5% to +15.5% | 0 | 0 | -4.7% | 0 |
| FY23E $1.06 (the investor presentation of 2023-11-28 (8-K Item 7.01)'s GAAP $1.04 to $1.08) (2024-01-05 to 2024-02-16) | 7 | -8.3% | -9.5% to +11.6% | 0 | 0 | -6.9% | 7 |
| FY24E $1.12 (the Q4 2023 release's GAAP $1.10 to $1.14) (2024-02-23 to 2024-04-19) | 9 | +9.6% | +3.5% to +15.5% | 0 | 0 | -4.7% | 0 |
| FY24E $1.175 (the Q1 2024 release's GAAP $1.15 to $1.20) (2024-04-26 to 2024-07-19) | 13 | -5.1% | -12.1% to +0.7% | 0 | 0 | -10.5% | 13 |
| FY24E $1.14 (the Q2 2024 release's GAAP $1.11 to $1.17) (2024-07-26 to 2024-11-01) | 15 | -28.9% | -36.5% to +0.4% | 0 | 0 | -16.7% | 15 |
| FY24E $1.115 (the Q3 2024 release's GAAP $1.09 to $1.14) (2024-11-08 to 2024-12-13) | 6 | -31.9% | -35.6% to -26.9% | 0 | 0 | -21.8% | 6 |
| latest print Q3 2023 (2024-01-05 to 2024-02-16) | 7 | -8.3% | -9.5% to +11.6% | 0 | 0 | -6.9% | 7 |
| latest print Q4 2023 (2024-02-23 to 2024-04-19) | 9 | +9.6% | +3.5% to +15.5% | 0 | 0 | -4.7% | 0 |
| latest print Q1 2024 (2024-04-26 to 2024-07-19) | 13 | -5.1% | -12.1% to +0.7% | 0 | 0 | -10.5% | 13 |
| latest print Q2 2024 (2024-07-26 to 2024-11-01) | 15 | -28.9% | -36.5% to +0.4% | 0 | 0 | -16.7% | 15 |
| latest print Q3 2024 (2024-11-08 to 2024-12-13) | 6 | -31.9% | -35.6% to -26.9% | 0 | 0 | -21.8% | 6 |
3y: none yet
1y range -26.2 14.3 excess 2y -74.0 -19.7
drawdown -44.8 -39.9

## 2025-2026 (104 dates, no 2-year horizon yet)

Of the 50 dates of 2025 with a 1-year horizon, RICH 48 and CHEAP 2 (2025-07-11 and 2025-07-18, at $13.42 and $13.45 on FY25E $1.32): median 1-year
total return -0.7%, -16.9pp against SPY. The 2026 dates (RICH on all 44 on FY25's $1.18) have no horizon at all.

## What it suggests (hypotheses, not rules)

- **The early-2022 CHEAP calls held, all of them**: the 24 CHEAP dates (January to July 2022, at 3.1x FY19's old-count $3.93, then 9.7-12.6x
  the first post-emergence GAAP guides) returned +34% to +82% over two years, every one clearing the hurdle and beating SPY. A hypothesis to
  test elsewhere: a company's first GAAP guide after a reorganization, priced near its own trough multiple, marks a value point; but here the
  CHEAP calls rest partly on prices that had already fallen (the window's 2018-2021 lows), so the pattern may be the stock's recovery path,
  not the method.
- **RICH held as a call (99 of 116) but mostly by lagging SPY rather than by falling**: the median RICH date returned -2.3% in two years (-49pp
  against SPY), and 17 RICH dates of late 2022 still cleared the hurdle (+22% to +69%). The RICH class rests on a window whose 10th
  percentile (4.9x) is the bankruptcy-era prices over the old share count's earnings; a P/E of 14-18x on the guide reads RICH against that
  floor even near the window's median. Hypothesis: a window that spans a per-share basis change (the 2020 issuance quadrupled the shares)
  makes the BEAR multiple a relic of another capital structure (118 classes move with the pre-2022 years out); test on other post-
  reorganization series before thinking of a rule.
- **FAIR was the weak class** (14 dates, median +13.0%, 3 calls held): the nine FAIR dates of February-April 2024 (FY24E $1.12, 14.5-15.2x)
  returned +3.5% to +15.5%, inside the hurdle but well behind SPY.
- **The guides tracked the outcome less than the window did**: the 2024 RICH dates on the higher Q1 and Q2 2024 ranges (FY24E $1.14-1.175) fell
  furthest (median -28.9% and -31.9% for the Q2 and Q3 2024 ranges' dates), as the stock fell through 2025. Not a rule: the encodings that
  produced these classes were fixed before any outcome was seen, and changing them now would be tuning.
