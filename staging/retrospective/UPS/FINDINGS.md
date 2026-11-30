# UPS retrospective findings (hindsight)

Patterns seen in `outcome.json` for the UPS weekly dates: 105 from 2008-01-04 to 2009-12-31, all United Parcel Service, Inc. (NYSE: UPS,
the class B common stock). They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored
only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed (b4f8a73ec, eb26df6a9,
b4c5980e5), on 2026-11-30. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today
DURABLE, risk 3, then CYCLICAL, risk 2) was first seen there, after every model had been built, validated and committed. Every date has its
6-month, 1-, 2- and 3-year horizons. Total returns include the dividends ($0.42-$0.45 a quarter in the range). The 15%/yr hurdle is +32.2%
over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should miss the hurdle and
lag it, FAIR sits between. Tables: `python3 retro/generators/ups/findings_tables.py 2008,2009`.
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +3.6% | -17.5% to +57.9% | 10 | 44 | -9.7% | 48 |
| FY07E $4.175 (the Q4 2006 release's $4.10-4.25) (2008-01-04 to 2008-02-01) | 5 | -9.2% | -16.0% to -2.4% | 0 | 5 | -24.6% | 5 |
| FY08E $4.40 (the Q4 2007 release's $4.30-4.50) (2008-02-05 to 2008-04-18) | 11 | -8.9% | -17.5% to -1.9% | 0 | 9 | -23.2% | 9 |
| FY08E $4.05 (the Q1 2008 release's $3.90-4.20) (2008-04-25 to 2008-07-18) | 13 | -0.7% | -6.5% to +9.8% | 0 | 13 | -14.9% | 13 |
| FY08E $3.60 (the Q2 2008 release's $3.50-3.70) (2008-07-25 to 2008-12-26) | 23 | +26.4% | +3.6% to +57.9% | 10 | 17 | +10.1% | 21 |
| latest print Q3 2007 (2008-01-04 to 2008-02-01) | 5 | -9.2% | -16.0% to -2.4% | 0 | 5 | -24.6% | 5 |
| latest print Q4 2007 (2008-02-05 to 2008-04-18) | 11 | -8.9% | -17.5% to -1.9% | 0 | 9 | -23.2% | 9 |
| latest print Q1 2008 (2008-04-25 to 2008-07-18) | 13 | -0.7% | -6.5% to +9.8% | 0 | 13 | -14.9% | 13 |
| latest print Q2 2008 (2008-07-25 to 2008-10-24) | 14 | +10.2% | +3.6% to +57.9% | 3 | 14 | -4.9% | 14 |
| latest print Q3 2008 (2008-10-28 to 2008-12-26) | 9 | +41.5% | +26.4% to +47.2% | 7 | 3 | +20.9% | 7 |
3y (52 dates with one): 2 of 52 cleared, 45 beat SPY; range +1.4% to +64.5%
## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 51 | +44.0% | +16.0% to +93.5% | 36 | 40 | +32.1% | 51 |
| class FAIR, legacy tier BUY (2009-09-11 to 2009-09-18) | 2 | +19.9% | +15.8% to +19.9% | 0 | 2 | +20.6% | 2 |
| FY08E $3.60 (the Q2 2008 release's $3.50-3.70) (2009-01-02 to 2009-01-30) | 5 | +58.0% | +35.9% to +75.1% | 5 | 4 | +35.3% | 5 |
| FY09E $3.50 (the last full year, FY08's $3.50) (2009-02-06 to 2009-12-31) | 48 | +40.4% | +15.8% to +93.5% | 31 | 38 | +32.0% | 48 |
| latest print Q3 2008 (2009-01-02 to 2009-01-30) | 5 | +58.0% | +35.9% to +75.1% | 5 | 4 | +35.3% | 5 |
| latest print Q4 2008 (2009-02-06 to 2009-04-24) | 12 | +68.5% | +39.9% to +93.5% | 12 | 5 | +48.0% | 12 |
| latest print Q1 2009 (2009-04-28 to 2009-07-17) | 12 | +50.3% | +35.1% to +61.4% | 12 | 9 | +37.6% | 12 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +27.5% | +15.8% to +46.0% | 2 | 13 | +31.2% | 13 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +31.8% | +22.6% to +40.4% | 5 | 11 | +23.2% | 11 |
3y (53 dates with one): 30 of 53 cleared, 38 beat SPY; range +34.9% to +106.9%

## What the labels suggest (hypotheses only)

- **The CHEAP calls held on 99 of 103 dates, the FAIR calls on both;** BUY was the tier on all 105. "Held" is mostly the benchmark leg: in
  2008 only 10 of 52 CHEAP dates cleared the 15%/yr hurdle (all from the late-July FY08E $3.60 guide on), and the January-April 2008 dates
  lost 2-18% over two years while mostly beating SPY in the crash; 44 of 52 beat SPY. In 2009, 36 of 51 CHEAP dates cleared the hurdle (all 24 from
  February to July) and 40 beat SPY.
- **The four misses** are 2008-02-15 and 2008-03-07 (lagging SPY by 1-4 points on -17.5% and -12.3%) and 2008-11-28 and 2008-12-05 (+26% and
  +31%, under the hurdle, behind SPY's rebound by 10-14 points).
- **CHEAP rested on the window, not on a low price:** the 1999-2009 window's 22.5-24.4x median comes from UPS's listing-era multiples, so
  16-18x in early 2008 sat at the 0th-10th percentile and called CHEAP while the stock still had a fall of 32-49% ahead of it within two
  years (the maximum drawdown of every 2008 date). A shorter window (33 classes in the sensitivity, mostly CHEAP to RICH in 2009) would have
  called those dates differently; whether that is better is a hypothesis for other tickers' listing-era windows, not a rule here.
- **FY2009 on FY08's $3.50** (no fiscal-year guide): 2009's EPS turned out lower, so the 2009 P/Es were understated; the CHEAP calls held
  anyway on the price recovery. The FY2008-at-GAAP sensitivity (36 classes, CHEAP to RICH from April 2009) would have missed most of them.
- **Scenario landing:** the two-year price landed nearest BEAR on 57 dates and BASE on 48, never BULL: the BULL scenario's decade CAGR
  (on the 1997 strike year in the FY2006 vintage) was not reached in 2010-2011.

These are one stock's labels over one crash and recovery; the method is unchanged.

# UPS 2010-2013 (hindsight, labels never inputs)

Written after the 2010-2013 build, validation outputs, README section ("UPS 2010-2013") and firewall result were committed and pushed,
from `outcome.json` by `retro/generators/ups/findings_tables.py 2010,2011,2012,2013`. Nothing here may feed a fact sheet, a builder or a
rule; a change prompted by it would be a new method version and a full re-run.

**Over the 209 dates:** CHEAP 126 (median 2-year total return +33.2%; cleared the 15%/yr hurdle 67, beat SPY 32, call held 75), FAIR 44
(+22.6%; 5, 9, 37), RICH 39 (+20.0%; 8, 14, 25). Every class made money over two years in a strong market: SPY beat UPS on most dates
(55 of 209 beat it). The landing scenario was BASE on 191 dates and BULL on 18.
## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2010-01-08 to 2010-01-15) | 2 | +28.7% | +26.1% to +28.7% | 0 | 2 | +17.6% | 0 |
| class FAIR, legacy tier BUY (2010-01-22 to 2010-01-22) | 1 | +35.1% | +35.1% to +35.1% | 1 | 1 | +20.5% | 1 |
| class CHEAP, legacy tier BUY (2010-01-29 to 2010-07-23) | 2 | +38.5% | +29.0% to +38.5% | 1 | 2 | +22.7% | 2 |
| class RICH, legacy tier AVOID (2010-02-03 to 2010-04-23) | 12 | +32.9% | +20.7% to +42.8% | 8 | 12 | +14.3% | 0 |
| class FAIR, legacy tier WATCHLIST (2010-04-28 to 2010-12-31) | 7 | +8.9% | +6.4% to +28.0% | 0 | 2 | +4.2% | 7 |
| class FAIR, legacy tier ACCUMULATE (2010-05-21 to 2010-06-18) | 3 | +26.3% | +26.0% to +31.1% | 0 | 3 | +15.8% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2010-06-04 to 2010-11-26) | 22 | +19.6% | +9.7% to +46.0% | 4 | 6 | +12.6% | 6 |
| class CHEAP, legacy tier WATCHLIST (2010-10-22 to 2010-12-03) | 3 | +8.6% | +6.7% to +11.3% | 0 | 0 | +7.7% | 0 |
| FY09E $3.50 (the last full year, FY08's $3.50) (2010-01-08 to 2010-01-29) | 4 | +35.1% | +26.1% to +38.5% | 2 | 4 | +20.5% | 2 |
| FY10E $2.875 (the Q4 2009 release's $2.70-3.05) (2010-02-03 to 2010-04-09) | 10 | +35.1% | +29.2% to +42.8% | 8 | 10 | +19.6% | 0 |
| FY10E $3.175 (the 8-K of 2010-04-14's $3.05-3.30) (2010-04-16 to 2010-04-23) | 2 | +22.6% | +20.7% to +22.6% | 0 | 2 | +5.3% | 0 |
| FY10E $3.175 (the Q1 2010 release's $3.05-3.30) (2010-04-28 to 2010-07-16) | 12 | +30.7% | +20.8% to +46.0% | 4 | 11 | +18.3% | 12 |
| FY10E $3.41 (the Q2 2010 release's $3.35-3.47) (2010-07-23 to 2010-12-31) | 24 | +14.1% | +6.4% to +29.0% | 0 | 1 | +10.0% | 5 |
| latest print Q3 2009 (2010-01-08 to 2010-01-29) | 4 | +35.1% | +26.1% to +38.5% | 2 | 4 | +20.5% | 2 |
| latest print Q4 2009 (2010-02-03 to 2010-04-23) | 12 | +32.9% | +20.7% to +42.8% | 8 | 12 | +14.3% | 0 |
| latest print Q1 2010 (2010-04-28 to 2010-07-16) | 12 | +30.7% | +20.8% to +46.0% | 4 | 11 | +18.3% | 12 |
| latest print Q2 2010 (2010-07-23 to 2010-10-15) | 13 | +17.7% | +10.9% to +29.0% | 0 | 1 | +11.8% | 1 |
| latest print Q3 2010 (2010-10-22 to 2010-12-31) | 11 | +8.9% | +6.4% to +14.8% | 0 | 0 | +7.7% | 4 |
3y (52 dates with one): 17 of 52 cleared, 17 beat SPY; range +30.9% to +64.1%
1y range -4.8 37.6 excess 2y -19.2 14.0
drawdown -19.7 -19.3

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2011-01-07 to 2011-01-21) | 3 | +15.3% | +11.9% to +16.1% | 0 | 0 | +4.5% | 3 |
| class CHEAP, legacy tier WATCHLIST (2011-01-28 to 2011-01-28) | 1 | +22.8% | +22.8% to +22.8% | 0 | 1 | +7.4% | 1 |
| class CHEAP, legacy tier BUY (2011-02-02 to 2011-12-16) | 34 | +40.5% | +13.9% to +59.5% | 21 | 7 | +20.3% | 24 |
| class CHEAP, legacy tier ACCUMULATE (2011-02-11 to 2011-12-30) | 14 | +24.3% | +14.2% to +49.9% | 3 | 1 | +6.3% | 4 |
| FY10E $3.41 (the Q2 2010 release's $3.35-3.47) (2011-01-07 to 2011-01-28) | 4 | +16.1% | +11.9% to +22.8% | 0 | 1 | +4.9% | 4 |
| FY11E $4.235 (the Q4 2010 release's $4.12-4.35) (2011-02-02 to 2011-04-21) | 12 | +19.5% | +13.9% to +25.5% | 0 | 3 | +5.1% | 3 |
| FY11E $4.275 (the Q1 2011 release's $4.15-4.40) (2011-04-27 to 2011-07-22) | 13 | +24.9% | +21.4% to +32.7% | 1 | 1 | +7.1% | 2 |
| FY11E $4.275 (the Q2 2011 release's $4.15-4.40) (2011-07-28 to 2011-10-21) | 13 | +41.6% | +32.4% to +54.8% | 13 | 0 | +23.4% | 13 |
| FY11E $4.275 (the Q3 2011 release's $4.15-4.40) (2011-10-26 to 2011-12-30) | 10 | +49.4% | +44.5% to +59.5% | 10 | 4 | +20.9% | 10 |
| latest print Q3 2010 (2011-01-07 to 2011-01-28) | 4 | +16.1% | +11.9% to +22.8% | 0 | 1 | +4.9% | 4 |
| latest print Q4 2010 (2011-02-02 to 2011-04-21) | 12 | +19.5% | +13.9% to +25.5% | 0 | 3 | +5.1% | 3 |
| latest print Q1 2011 (2011-04-27 to 2011-07-22) | 13 | +24.9% | +21.4% to +32.7% | 1 | 1 | +7.1% | 2 |
| latest print Q2 2011 (2011-07-28 to 2011-10-21) | 13 | +41.6% | +32.4% to +54.8% | 13 | 0 | +23.4% | 13 |
| latest print Q3 2011 (2011-10-26 to 2011-12-30) | 10 | +49.4% | +44.5% to +59.5% | 10 | 4 | +20.9% | 10 |
3y (52 dates with one): 27 of 52 cleared, 3 beat SPY; range +34.4% to +72.4%
1y range 2.6 27.6 excess 2y -9.1 3.5
drawdown -19.3 -13.7

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2012-01-06 to 2012-12-28) | 40 | +39.8% | +26.6% to +60.8% | 33 | 14 | +28.6% | 33 |
| class FAIR, legacy tier ACCUMULATE (2012-01-20 to 2012-01-27) | 2 | +38.8% | +31.4% to +38.8% | 1 | 0 | +19.1% | 2 |
| class CHEAP, legacy tier BUY (2012-02-01 to 2012-11-16) | 10 | +33.6% | +29.7% to +59.9% | 5 | 1 | +19.4% | 5 |
| FY11E $4.275 (the Q3 2011 release's $4.15-4.40) (2012-01-06 to 2012-01-27) | 4 | +41.6% | +31.4% to +45.0% | 3 | 0 | +20.6% | 4 |
| FY12E $4.875 (the Q4 2011 release's $4.75-5.00) (2012-02-01 to 2012-04-20) | 12 | +29.7% | +26.6% to +33.6% | 1 | 0 | +17.7% | 1 |
| FY12E $4.875 (the Q1 2012 release's $4.75-5.00) (2012-04-27 to 2012-07-20) | 13 | +37.1% | +30.4% to +48.6% | 12 | 0 | +23.0% | 12 |
| FY12E $4.60 (the Q2 2012 release's $4.50-4.70) (2012-07-25 to 2012-10-19) | 13 | +39.9% | +32.2% to +46.1% | 13 | 5 | +33.9% | 13 |
| FY12E $4.60 (the Q3 2012 release's $4.55-4.65) (2012-10-26 to 2012-12-28) | 10 | +57.4% | +44.7% to +60.8% | 10 | 10 | +37.8% | 10 |
| latest print Q3 2011 (2012-01-06 to 2012-01-27) | 4 | +41.6% | +31.4% to +45.0% | 3 | 0 | +20.6% | 4 |
| latest print Q4 2011 (2012-02-01 to 2012-04-20) | 12 | +29.7% | +26.6% to +33.6% | 1 | 0 | +17.7% | 1 |
| latest print Q1 2012 (2012-04-27 to 2012-07-20) | 13 | +37.1% | +30.4% to +48.6% | 12 | 0 | +23.0% | 12 |
| latest print Q2 2012 (2012-07-25 to 2012-10-19) | 13 | +39.9% | +32.2% to +46.1% | 13 | 5 | +33.9% | 13 |
| latest print Q3 2012 (2012-10-26 to 2012-12-28) | 10 | +57.4% | +44.7% to +60.8% | 10 | 10 | +37.8% | 10 |
3y (52 dates with one): 10 of 52 cleared, 8 beat SPY; range +29.8% to +58.8%
1y range 6.3 47.7 excess 2y -14.6 11.7
drawdown -13.7 -10.9

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2013-01-04 to 2013-03-01) | 6 | +30.0% | +28.5% to +50.9% | 2 | 2 | +26.7% | 6 |
| class FAIR, legacy tier WATCHLIST (2013-01-18 to 2013-07-12) | 22 | +21.8% | +17.2% to +43.9% | 1 | 1 | +18.9% | 15 |
| class RICH, legacy tier AVOID (2013-07-19 to 2013-12-31) | 25 | +15.1% | -2.3% to +25.8% | 0 | 0 | +10.9% | 25 |
| FY12E $4.60 (the Q3 2012 release's $4.55-4.65) (2013-01-04 to 2013-01-25) | 4 | +47.3% | +31.1% to +50.9% | 3 | 3 | +29.5% | 4 |
| FY13E $4.935 (the Q4 2012 release's $4.80-5.07) (2013-02-01 to 2013-04-26) | 13 | +24.5% | +18.6% to +30.0% | 0 | 0 | +21.7% | 7 |
| FY13E $4.93 (the Q1 2013 release's $4.80-5.06) (2013-04-30 to 2013-07-05) | 10 | +22.6% | +17.2% to +24.4% | 0 | 0 | +17.9% | 9 |
| FY13E $4.75 (the 8-K of 2013-07-12's $4.65-4.85) (2013-07-12 to 2013-07-19) | 2 | +18.8% | +16.9% to +18.8% | 0 | 0 | +17.9% | 2 |
| FY13E $4.75 (the Q2 2013 release's $4.65-4.85) (2013-07-24 to 2013-10-25) | 14 | +17.7% | +13.4% to +25.8% | 0 | 0 | +15.2% | 14 |
| FY13E $4.75 (the Q3 2013 release's $4.65-4.85) (2013-10-29 to 2013-12-31) | 10 | +6.4% | -2.3% to +10.9% | 0 | 0 | -0.2% | 10 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +47.3% | +31.1% to +50.9% | 3 | 3 | +29.5% | 4 |
| latest print Q4 2012 (2013-02-01 to 2013-04-26) | 13 | +24.5% | +18.6% to +30.0% | 0 | 0 | +21.7% | 7 |
| latest print Q1 2013 (2013-04-30 to 2013-07-19) | 12 | +21.8% | +16.9% to +24.4% | 0 | 0 | +17.9% | 11 |
| latest print Q2 2013 (2013-07-24 to 2013-10-25) | 14 | +17.7% | +13.4% to +25.8% | 0 | 0 | +15.2% | 14 |
| latest print Q3 2013 (2013-10-29 to 2013-12-31) | 10 | +6.4% | -2.3% to +10.9% | 0 | 0 | -0.2% | 10 |
3y (53 dates with one): 0 of 53 cleared, 3 beat SPY; range +17.4% to +38.7%
1y range 7.1 37.9 excess 2y -18.1 5.6
drawdown -17.3 -10.9

## What the labels suggest (hypotheses only)

- The order of the classes held on medians (CHEAP above FAIR above RICH), but the spread is narrow and RICH lost money over two years only on its last two dates (2013-12-27 -1.7%, 2013-12-31 -2.3%):
  a RICH call here meant "below the hurdle", not "a loss".
- The RICH run of February-April 2010 (the FY2010 guide's $2.875 at 20-22x) returned +20.7% to +42.8%, beating SPY on all 12 dates: the
  guide was raised three times in 2010, and a midpoint read on the first range of a recovery year sat well below the year's outcome.
  A hypothesis about first-in-recovery guides, never a rule.
- CHEAP from mid-2011 through 2012 (FY11E $4.275, FY12E $4.60-4.875, P/E 14-17x against a 20x median) is where the hurdle was cleared
  most often (all 23 dates after the Q2 2011 print, then 35 of 36 in 2012 from the Q1 2012 print).
- The RICH run from 2013-07-19 (FY13E $4.75 at 18-22x, BASE +1-3%) held its call on all 25 dates: no date cleared the hurdle or beat SPY.
- The profile drift line: the 2026 profile reads UPS as DURABLE, risk 3; the dated filings read CYCLICAL, risk 2. The label only.

# UPS 2014-2017 (hindsight, labels never inputs)

Written after the build, the validation outputs, the README section and the firewall were committed; these outcomes were computed only
then (`retro_tool outcome`, total return with dividends against SPY, 15%/yr hurdle). Nothing here feeds any model. 209 dates, all
RICH and AVOID (no CHEAP or FAIR date to compare against inside the batch).

| Year | Dates | 1y total (median) | 1y vs SPY (median) | 2y total | 2y vs SPY | 2y beat hurdle | 3y total | 3y vs SPY |
|---|---|---|---|---|---|---|---|---|
| 2014 | 52 | +3.3% | -7.7pp | +11.2% | -1.3pp | 0 of 52 | +19.1% | -14.2pp |
| 2015 | 53 | +9.5% | +5.1pp | +16.4% | -5.1pp | 0 of 53 | +21.9% | -17.7pp |
| 2016 | 52 | +6.7% | -11.4pp | +14.8% | -24.3pp | 4 of 52 | +16.2% | -29.5pp |
| 2017 | 52 | +4.4% | -9.5pp | +6.1% | -15.8pp | 0 of 52 | +12.6% | -17.5pp |

- The 2y call check ("RICH: should miss the hurdle and lag the benchmark") holds on **180 of 209** dates. The 29 misses: 20 dates of 2014
  and 5 of 2015 that beat SPY over two years without clearing the hurdle (SPY was flat from mid-2015 into early 2016), and the 4 dates of
  2016 that cleared the roughly 32% two-year hurdle.
- At 1y, the 2015 dates beat SPY on 44 of 53 (SPY's 2015-2016 drawdown), but by 2y and 3y every 2015 date lags.
- The 3y excess is negative on every date of 2014-2016 and on 31 of 52 of 2017.

## What the labels suggest (hypotheses only)

- A guided multiple a few turns above the stock's own ten-year median, with low single-digit BASE growth, was followed by
  benchmark-lagging returns over 2-3 years throughout this batch. One ticker, one regime; test elsewhere before reading anything into it.
- The largest sensitivity (2013-2016 at GAAP, 48 dates of 2017 to FAIR) would have moved dates that then lagged SPY by about 16pp over
  two years: the adjusted reading's RICH fits those labels better here, which is no reason to change the rule (rule 3 of the README).
- Never fold these into the UPS archive or any other ticker's models.

# UPS 2018-2021 (hindsight, labels never inputs)

Written after the build, the validation outputs, the README section and the firewall were committed and pushed; these outcomes were
computed only then (`retro_tool outcome`, total return with dividends against SPY, 15%/yr hurdle). Nothing here feeds any model. 209
dates: CHEAP 128, RICH 43, FAIR 38. Tables: `python3 retro/generators/ups/findings_tables.py 2018,2019,2020,2021`.

| Year | Dates | 1y total (median) | 1y vs SPY (median) | 2y total | 2y vs SPY | 2y beat hurdle | 3y total | 3y vs SPY |
|---|---|---|---|---|---|---|---|---|
| 2018 | 52 | +3.4% | -5.4pp | +10.3% | -5.2pp | 21 of 52 | +76.5% | +15.9pp |
| 2019 | 52 | +19.5% | +4.8pp | +75.6% | +19.7pp | 52 of 52 | +83.6% | +37.1pp |
| 2020 | 53 | +47.7% | +21.6pp | +69.1% | +38.2pp | 33 of 53 | +66.5% | +25.5pp |
| 2021 | 52 | -4.1% | +4.7pp | -7.5% | -11.7pp | 0 of 52 | -23.1% | -53.2pp |

| Class | Dates | Median 2y total | Cleared the hurdle | Beat SPY over 2y | 2y call held |
|---|---|---|---|---|---|
| CHEAP | 128 | +68.2% | 92 | 102 | 102 |
| RICH | 43 | +4.6% | 2 | 18 | 25 |
| FAIR | 38 | -0.2% | 12 | 16 | 25 |

- The 2y call check holds on **152 of 209** dates. The classes are ordered as the method intends across the batch (CHEAP well above RICH
  and FAIR), but not inside every year:
  - **2018:** the 25 CHEAP dates of 2018-02-02 to 2018-07-20 (FY18E $7.20 at 14-17x) returned -15% to +16% over two years (0 cleared the
    hurdle, 1 beat SPY: the 2019 trough came inside their window), while the 14 FAIR dates of 2018-07-26 to 2018-11-30 returned +6% to +59%
    (12 cleared). The 4 RICH dates of January 2018 (FY17E at 21-22x) fell 3-8%.
  - **2019:** all 52 CHEAP dates cleared the hurdle (+51% to +140%), their second year being 2020-2021's e-commerce surge.
  - **2020:** the 31 CHEAP dates to 2020-07-31 all cleared (+43% to +144%); the 22 RICH dates from 2020-08-07 (FY19's $7.53 after the
    withdrawal, at 19-23x) returned -3% to +37% (2 cleared, 14 beat SPY): the stock kept rising for a year after the class turned RICH.
  - **2021:** no date cleared the hurdle at 2y or 3y. RICH (17) returned -31% to +24% (median -14.8%), FAIR (24) -20% to +15%, CHEAP
    (11, February-April and October) -9% to +26% (9 beat SPY over 2y).
- Scenario landing at 2y: BASE 72, BULL 70, BEAR 52, XBULL 15.
- `retro_tool` records a profile drift on every date: CYCLICAL, risk 2 then; today's (2026) profile reads DURABLE, risk 3. That profile
  is a 2026 analysis and was not opened for the build.

## What the labels suggest (hypotheses only)

- The 2021 guided margin step lifted BASE to +31-35%/yr on dates that then lagged: without the step 14 FAIR dates of late 2021 would have
  been RICH, which fits the labels better there (the FAIR dates of 2021-07-28 to 2021-10-15: median -9.3% over 2y). This is one year of one ticker, and the step is method r2's
  rule for any fiscal-year margin target; it is no reason to change the rule (rule 3 of the README).
- The 2018 CHEAP dates that lagged were also the 51 dates the "no EPS guide" sensitivity moves (the guide midpoint $7.20 against FY17's
  $6.01 is the difference between CHEAP and FAIR or RICH): the guide's jump on the Tax Act year did not translate into returns within two
  years. A hypothesis about guides that embed a tax-rate change, to test on other tickers' 2018 dates, never to fold back.
- After the 2020 withdrawal the last full year's EPS anchored the class while the price ran ahead of it; the RICH call was early by about a
  year, then right in 2021. Labels, not inputs.
- Never fold these into the UPS archive or any other ticker's models.


# UPS 2022-2026 (hindsight, labels never inputs)

Computed on 2026-11-30 with `retro_tool.py outcome` after the build, the validation outputs, the README section ("UPS 2022-2026") and the
firewall result were committed and pushed. Nothing here feeds a fact sheet, a builder or a rule. Tables:
`python3 retro/generators/ups/findings_tables.py 2022,2023,2024,2025,2026`. 255 of the 256 dates have an outcome (2026-11-27 has no close
after it yet); 151 (2022-01-07 to 2024-11-22) have a 2-year horizon, 203 a 1-year one.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2022-01-07 to 2022-02-02) | 2 | -21.5% | -33.5% to -21.5% | 0 | 0 | -21.7% | 2 |
| class FAIR, legacy tier WATCHLIST (2022-01-14 to 2022-01-14) | 1 | -17.3% | -17.3% to -17.3% | 0 | 0 | -17.5% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-01-21 to 2022-01-28) | 2 | -13.3% | -16.1% to -13.3% | 0 | 0 | -14.4% | 0 |
| class CHEAP, legacy tier BUY (2022-02-11 to 2022-12-30) | 47 | -18.5% | -33.6% to -6.2% | 0 | 0 | -17.8% | 0 |
| FY21E $8.23 (the last full year, FY20's $8.23) (2022-01-07 to 2022-01-28) | 4 | -16.1% | -21.5% to -13.3% | 0 | 0 | -15.8% | 1 |
| FY22E $12.13 (the last full year, FY21's $12.13) (2022-02-02 to 2022-12-30) | 48 | -18.5% | -33.6% to -6.2% | 0 | 0 | -17.8% | 1 |
| latest print Q3 2021 (2022-01-07 to 2022-01-28) | 4 | -16.1% | -21.5% to -13.3% | 0 | 0 | -15.8% | 1 |
| latest print Q4 2021 (2022-02-02 to 2022-04-22) | 12 | -22.4% | -33.5% to -14.8% | 0 | 0 | -20.6% | 1 |
| latest print Q1 2022 (2022-04-27 to 2022-07-22) | 13 | -14.1% | -20.0% to -6.2% | 0 | 0 | -14.1% | 0 |
| latest print Q2 2022 (2022-07-27 to 2022-10-21) | 13 | -23.0% | -33.6% to -7.6% | 0 | 0 | -17.8% | 0 |
| latest print Q3 2022 (2022-10-26 to 2022-12-30) | 10 | -19.8% | -22.4% to -11.0% | 0 | 0 | -20.5% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -48.6% to -22.1%
1y range -18.9 8.1 excess 2y -81.9 -22.6
drawdown -41.9 -35.3

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-11-24) | 21 | -28.8% | -37.9% to -18.0% | 0 | 0 | -26.3% | 0 |
| class FAIR, legacy tier BUY (2023-03-17 to 2023-12-01) | 8 | -33.2% | -41.3% to -29.8% | 0 | 0 | -28.8% | 0 |
| class RICH, legacy tier BUY (2023-03-31 to 2023-12-29) | 23 | -36.8% | -45.8% to -28.1% | 0 | 0 | -32.8% | 23 |
| FY22E $12.13 (the last full year, FY21's $12.13) (2023-01-06 to 2023-01-27) | 4 | -19.9% | -24.2% to -18.0% | 0 | 0 | -22.6% | 0 |
| FY23E $12.94 (the last full year, FY22's $12.94) (2023-02-01 to 2023-12-29) | 48 | -35.1% | -45.8% to -24.1% | 0 | 0 | -29.7% | 23 |
| latest print Q3 2022 (2023-01-06 to 2023-01-27) | 4 | -19.9% | -24.2% to -18.0% | 0 | 0 | -22.6% | 0 |
| latest print Q4 2022 (2023-02-01 to 2023-04-21) | 12 | -30.8% | -44.0% to -26.4% | 0 | 0 | -27.6% | 3 |
| latest print Q1 2023 (2023-04-26 to 2023-08-04) | 15 | -36.4% | -45.8% to -33.0% | 0 | 0 | -28.5% | 12 |
| latest print Q2 2023 (2023-08-09 to 2023-10-20) | 11 | -39.5% | -44.4% to -34.2% | 0 | 0 | -30.2% | 4 |
| latest print Q3 2023 (2023-10-27 to 2023-12-29) | 10 | -28.1% | -30.6% to -24.1% | 0 | 0 | -32.1% | 4 |
3y (47 dates with one): 0 of 52 cleared, 0 beat SPY; range -41.0% to -6.6%
1y range -28.0 6.8 excess 2y -97.0 -68.2
drawdown -53.6 -37.4

## 2024 (47 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2024-01-05 to 2024-01-26) | 4 | -23.5% | -27.5% to -23.5% | 0 | 0 | -37.0% | 4 |
| class RICH, legacy tier WATCHLIST (2024-01-31 to 2024-10-18) | 21 | -11.4% | -20.3% to -0.5% | 0 | 0 | -23.7% | 21 |
| class RICH, legacy tier AVOID (2024-02-09 to 2024-07-19) | 17 | -18.1% | -30.3% to -9.9% | 0 | 0 | -33.5% | 17 |
| class FAIR, legacy tier WATCHLIST (2024-10-25 to 2024-11-22) | 5 | -9.5% | -16.9% to -6.4% | 0 | 0 | -22.6% | 0 |
| FY23E $12.94 (the last full year, FY22's $12.94) (2024-01-05 to 2024-01-26) | 4 | -23.5% | -27.5% to -23.5% | 0 | 0 | -37.0% | 4 |
| FY24E $8.78 (the last full year, FY23's $8.78) (2024-01-31 to 2024-11-22) | 43 | -12.8% | -30.3% to -0.5% | 0 | 0 | -27.9% | 38 |
| latest print Q3 2023 (2024-01-05 to 2024-01-26) | 4 | -23.5% | -27.5% to -23.5% | 0 | 0 | -37.0% | 4 |
| latest print Q4 2023 (2024-01-31 to 2024-04-19) | 12 | -16.3% | -30.3% to -10.4% | 0 | 0 | -33.5% | 12 |
| latest print Q1 2024 (2024-04-24 to 2024-07-19) | 13 | -13.6% | -26.0% to -9.2% | 0 | 0 | -29.5% | 13 |
| latest print Q2 2024 (2024-07-24 to 2024-10-18) | 13 | -10.0% | -20.3% to -0.5% | 0 | 0 | -21.9% | 13 |
| latest print Q3 2024 (2024-10-25 to 2024-11-22) | 5 | -9.5% | -16.9% to -6.4% | 0 | 0 | -22.6% | 0 |
3y: none yet
1y range -33.6 -12.4 excess 2y -77.5 -29.8
drawdown -48.8 -40.0

## 2025 and 2026 (no 2-year horizon yet)

1-year total returns where they exist (to 2025-11-21): CHEAP 31 dates of 2025 (2025-04-04 to 2025-11-21), median +19.7% (+4.1% to
+28.3%), 16 beat SPY; FAIR 16 dates of 2025, median -4.2%, 1 beat SPY. The 2026 dates have no 1-year horizon.

## What the labels suggest (hypotheses only)

- **Every date with a 2-year horizon lost money and none beat SPY** (151 dates, 2022-01-07 to 2024-11-22): CHEAP median -21.5% (68
  dates), FAIR -23.6% (16), RICH -23.5% (67). The class separated nothing in sign; the RICH calls "held" (67 of 67) and the CHEAP calls
  failed (0 of 68) because the stock fell whatever the class.
- **The 2022-2023 CHEAP calls rested on a peak-year anchor.** With no EPS guide from 2022 to mid-2026, the rollover rule priced the stock
  on the last full year's adjusted EPS: FY21's $12.13 through 2022 and FY22's $12.94 through 2023, against a ten-year median of 17-18x,
  while the guides themselves (revenue cut from $97.0-99.4B to $91.3-92.3B in 2023, the margin from 12.8-13.6% to 10.8-11.3%) already
  pointed down. The next anchors were $8.78, $7.72 and $7.16. A hypothesis for a later method version, not an input: when a company
  guides revenue and margin but not EPS, the last full year's EPS overstates the year a falling guide describes.
- **The 1-year labels of 2025 run the other way:** the CHEAP dates of April-November 2025 (FY24's $7.72 at 10.7-13.1x, after the Q2 2025
  release ended the year's guidance) gained a median +19.7% in a year; their 2-year labels are not yet in.
- **The tested calls that move the most classes** (the README's sensitivity list) are the frozen signals (90-104), the GAAP basis (75),
  the margin step (54-55) and the window (53); none was tuned to these labels, and none should be changed because of them without a new
  method version and a full re-run.
- **Profile drift:** the 2026 profile in `data/business_profiles.json` reads UPS as DURABLE, risk 3 (the outcome files' `profile_drift`);
  the models read CYCLICAL to the FY2022 vintage and DURABLE from the FY2023 vintage on the 10-Ks' own words, risk 2 throughout (label
  only: CYCLICAL kept moves no class).
