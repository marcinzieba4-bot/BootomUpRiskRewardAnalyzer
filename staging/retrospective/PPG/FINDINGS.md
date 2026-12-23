# PPG retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 991 PPG weekly dates from 2008-01-04 to 2026-12-18. They are **labels and hypotheses**: never feed
them back into the method or the fact sheet, and never into another ticker's. The 2008-2009 batch was scored only after its point-in-time build,
validation outputs, README section and firewall result were committed and pushed (1429c61321, af02fd1eb6, 5eea9d8549, 7ce2aa0173, 210365e390), on 2026-12-22.
The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today CYCLICAL, risk 2) was first seen
there, after every model had been committed; the models keep DURABLE. Every date to 2021 has its 6-month, 1-, 2- and 3-year horizons with dividends; later ones as far as prices reach.
The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat SPY.
The tables come from `retro/generators/ppg/findings_tables.py 2008,2009` (and `2010,2011,2012,2013`; `2014,2015,2016,2017`; `2018,2019,2020,2021`; `2022,2023,2024,2025,2026`).

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier AVOID (2008-01-04 to 2008-01-04) | 1 | -2.8% | -2.8% to -2.8% | 0 | 1 | -27.1% | 1 |
| class FAIR, legacy tier WATCHLIST (2008-01-11 to 2008-01-11) | 1 | +4.3% | +4.3% to +4.3% | 0 | 1 | -22.5% | 0 |
| class CHEAP, legacy tier BUY (2008-01-18 to 2008-12-26) | 50 | +16.5% | -5.1% to +121.1% | 13 | 50 | -3.3% | 50 |
| FY07E $3.92 (2008-01-04 to 2008-01-11) | 2 | +4.3% | -2.8% to +4.3% | 0 | 2 | -22.5% | 1 |
| FY08E $4.91 (2008-01-18 to 2008-12-26) | 50 | +16.5% | -5.1% to +121.1% | 13 | 50 | -3.3% | 50 |
| latest print Q3 2007 (2008-01-04 to 2008-01-11) | 2 | +4.3% | -2.8% to +4.3% | 0 | 2 | -22.5% | 1 |
| latest print Q4 2007 (2008-01-18 to 2008-04-11) | 13 | +6.8% | -5.1% to +18.6% | 0 | 13 | -16.1% | 13 |
| latest print Q1 2008 (2008-04-18 to 2008-07-11) | 13 | +11.4% | +4.7% to +24.3% | 0 | 13 | -6.9% | 13 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | +14.1% | +9.3% to +71.7% | 2 | 13 | +0.0% | 13 |
| latest print Q3 2008 (2008-10-17 to 2008-12-26) | 11 | +86.6% | +63.4% to +121.1% | 11 | 11 | +51.7% | 11 |
3y (52 dates with one): 29 of 52 cleared, 52 beat SPY; range +17.5% to +129.5%
1y range -46.5 59.3 excess 2y 12.9 71.9
drawdown -58.0 -36.8

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-03-27) | 10 | +164.4% | +100.0% to +215.8% | 10 | 10 | +112.6% | 10 |
| class CHEAP, legacy tier ACCUMULATE (2009-01-16 to 2009-02-06) | 3 | +120.5% | +111.1% to +130.5% | 3 | 3 | +78.2% | 3 |
| class FAIR, legacy tier WATCHLIST (2009-04-03 to 2009-04-09) | 2 | +123.1% | +121.6% to +123.1% | 2 | 2 | +67.8% | 0 |
| class RICH, legacy tier AVOID (2009-04-17 to 2009-12-31) | 32 | +48.6% | +27.0% to +117.7% | 30 | 32 | +48.3% | 0 |
| class RICH, legacy tier WATCHLIST (2009-05-01 to 2009-07-10) | 6 | +124.9% | +108.1% to +130.1% | 6 | 6 | +86.2% | 0 |
| FY08E $4.91 (2009-01-02 to 2009-01-09) | 2 | +102.9% | +100.0% to +102.9% | 2 | 2 | +59.6% | 2 |
| FY09E $3.25 (2009-01-16 to 2009-12-31) | 51 | +96.1% | +27.0% to +215.8% | 49 | 51 | +67.4% | 11 |
| latest print Q3 2008 (2009-01-02 to 2009-01-09) | 2 | +102.9% | +100.0% to +102.9% | 2 | 2 | +59.6% | 2 |
| latest print Q4 2008 (2009-01-16 to 2009-04-09) | 13 | +154.8% | +111.1% to +215.8% | 13 | 13 | +97.3% | 11 |
| latest print Q1 2009 (2009-04-17 to 2009-07-10) | 13 | +111.9% | +96.1% to +130.1% | 13 | 13 | +75.9% | 0 |
| latest print Q2 2009 (2009-07-17 to 2009-10-09) | 13 | +39.2% | +27.0% to +89.7% | 11 | 13 | +48.6% | 0 |
| latest print Q3 2009 (2009-10-16 to 2009-12-31) | 12 | +48.6% | +37.2% to +66.2% | 12 | 12 | +42.1% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +103.2% to +229.8%
1y range 23.8 122.4 excess 2y 13.9 117.1
drawdown -36.8 -15.2

## What stands out, 2008-2009

- **Every date beat SPY over two and three years,** whatever its class (two-year excess +13 to +117 points). So the class did not separate
  winners from losers against the index: all 63 CHEAP calls "held", and none of the 38 RICH ones did.
- **The CHEAP calls of early 2008 held by losing less than the market.** The 13 dates after the Q4 2007 print returned -5.1% to +18.6% over
  two years, with a fall of up to 58% on the way, and the price averaged 16% below entry in months 12-24. Only 13 of 2008's 50 CHEAP
  dates cleared the 15%/yr hurdle: 2 in October before the Q3 print and all 11 after it.
- **The CHEAP calls of January to March 2009 were the best of the range** (+100% to +216% over two years; all 13 cleared the hurdle).
- **The RICH calls were wrong on every date** (+27% to +130% over two years; 36 of 38 cleared the hurdle). They multiply FY08's GAAP $3.25,
  which holds $1.34 of listed charges, by the recession quarters' sales decline as BASE (-19% to -30%/yr). The sensitivity run before any
  outcome showed that the company's adjusted $4.59 makes all 38 CHEAP. Hypothesis only: near a trough, GAAP EPS after restructuring and
  acquisition charges, together with a BASE that carries the latest quarter forward, calls a recovering cyclical business RICH.
  It must be tested on other tickers and periods, never folded back.
- **SigmaKalon's sales in BASE did not decide a CHEAP call** (one class moved without them, in January 2008), but they set scenario prices
  no 2008 date came near.
- **Scenario landing:** nearest BEAR on 52 dates (2008 to early January 2009), BULL on 15, XBULL on 36, BASE on 2.
- **The dates overlap.** 105 weekly dates over two years are a few independent observations (one crash, one rebound), so no hit rate here is a
  statistic.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-12-31) | 52 | +63.7% | +43.7% to +80.3% | 52 | 52 | +32.2% | 0 |
| FY09E $3.25 (2010-01-08 to 2010-01-15) | 2 | +48.2% | +44.5% to +48.2% | 2 | 2 | +36.8% | 0 |
| FY10E $2.03 (2010-01-22 to 2010-12-31) | 50 | +63.7% | +43.7% to +80.3% | 50 | 50 | +32.0% | 0 |
| latest print Q3 2009 (2010-01-08 to 2010-01-15) | 2 | +48.2% | +44.5% to +48.2% | 2 | 2 | +36.8% | 0 |
| latest print Q4 2009 (2010-01-22 to 2010-04-09) | 12 | +54.6% | +43.7% to +64.0% | 12 | 12 | +36.0% | 0 |
| latest print Q1 2010 (2010-04-16 to 2010-07-09) | 13 | +65.5% | +46.6% to +80.3% | 13 | 13 | +35.2% | 0 |
| latest print Q2 2010 (2010-07-16 to 2010-10-15) | 14 | +69.8% | +57.2% to +73.9% | 14 | 14 | +32.2% | 0 |
| latest print Q3 2010 (2010-10-22 to 2010-12-31) | 11 | +60.0% | +55.4% to +66.5% | 11 | 11 | +27.8% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +103.1% to +164.5%
1y range -2.6 55.3 excess 2y 24.0 48.3
drawdown -28.8 -28.8

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-12-30) | 37 | +73.7% | +42.7% to +137.8% | 37 | 37 | +38.7% | 0 |
| class FAIR, legacy tier AVOID (2011-06-03 to 2011-09-16) | 6 | +89.7% | +84.9% to +116.1% | 6 | 6 | +50.8% | 0 |
| class FAIR, legacy tier WATCHLIST (2011-07-29 to 2011-10-07) | 7 | +127.6% | +97.0% to +143.1% | 7 | 7 | +90.2% | 0 |
| class CHEAP, legacy tier WATCHLIST (2011-08-19 to 2011-09-23) | 2 | +144.3% | +134.5% to +144.3% | 2 | 2 | +105.2% | 2 |
| FY10E $2.03 (2011-01-07 to 2011-01-14) | 2 | +75.2% | +73.5% to +75.2% | 2 | 2 | +30.0% | 0 |
| FY11E $4.63 (2011-01-21 to 2011-12-30) | 50 | +89.0% | +42.7% to +144.3% | 50 | 50 | +50.8% | 2 |
| latest print Q3 2010 (2011-01-07 to 2011-01-14) | 2 | +75.2% | +73.5% to +75.2% | 2 | 2 | +30.0% | 0 |
| latest print Q4 2010 (2011-01-21 to 2011-04-15) | 13 | +59.1% | +42.7% to +79.3% | 13 | 13 | +29.3% | 0 |
| latest print Q1 2011 (2011-04-21 to 2011-07-15) | 13 | +78.5% | +54.5% to +89.7% | 13 | 13 | +41.5% | 0 |
| latest print Q2 2011 (2011-07-22 to 2011-10-14) | 13 | +121.2% | +84.9% to +144.3% | 13 | 13 | +88.2% | 2 |
| latest print Q3 2011 (2011-10-21 to 2011-12-30) | 11 | +126.6% | +107.7% to +137.8% | 11 | 11 | +79.7% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +109.3% to +207.7%
1y range 3.1 74.2 excess 2y 20.8 89.2
drawdown -28.8 -9.8

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-01-06 to 2012-12-28) | 18 | +77.1% | +63.3% to +126.9% | 18 | 18 | +64.0% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2012-01-20 to 2012-06-01) | 11 | +109.6% | +99.1% to +120.8% | 11 | 11 | +78.5% | 11 |
| class FAIR, legacy tier ACCUMULATE (2012-03-16 to 2012-04-13) | 5 | +110.4% | +101.2% to +113.5% | 5 | 5 | +78.5% | 0 |
| class FAIR, legacy tier WATCHLIST (2012-04-27 to 2012-09-07) | 13 | +89.2% | +84.7% to +103.7% | 13 | 13 | +69.1% | 0 |
| class CHEAP, legacy tier WATCHLIST (2012-05-25 to 2012-07-13) | 5 | +101.0% | +97.5% to +106.0% | 5 | 5 | +72.6% | 5 |
| FY11E $4.63 (2012-01-06 to 2012-01-13) | 2 | +126.9% | +120.0% to +126.9% | 2 | 2 | +85.8% | 0 |
| FY12E $6.87 (2012-01-20 to 2012-12-28) | 50 | +91.9% | +63.3% to +120.8% | 50 | 50 | +70.9% | 16 |
| latest print Q3 2011 (2012-01-06 to 2012-01-13) | 2 | +126.9% | +120.0% to +126.9% | 2 | 2 | +85.8% | 0 |
| latest print Q4 2011 (2012-01-20 to 2012-04-13) | 13 | +110.9% | +99.1% to +120.8% | 13 | 13 | +78.5% | 8 |
| latest print Q1 2012 (2012-04-20 to 2012-07-13) | 13 | +101.0% | +87.2% to +108.7% | 13 | 13 | +72.3% | 8 |
| latest print Q2 2012 (2012-07-20 to 2012-10-12) | 13 | +85.1% | +65.0% to +93.6% | 13 | 13 | +68.6% | 0 |
| latest print Q3 2012 (2012-10-19 to 2012-12-28) | 11 | +78.3% | +63.3% to +87.8% | 11 | 11 | +62.3% | 0 |
3y (52 dates with one): 51 of 52 cleared, 52 beat SPY; range +51.8% to +171.7%
1y range 38.7 67.3 excess 2y 24.3 79.3
drawdown -16.0 -9.8

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 46 | +36.7% | +6.1% to +73.5% | 25 | 27 | +37.0% | 17 |
| class FAIR, legacy tier WATCHLIST (2013-02-22 to 2013-04-05) | 4 | +78.4% | +70.3% to +82.7% | 4 | 4 | +56.3% | 0 |
| class FAIR, legacy tier AVOID (2013-03-08 to 2013-04-12) | 3 | +72.2% | +72.2% to +72.6% | 3 | 3 | +53.5% | 0 |
| FY12E $6.87 (2013-01-04 to 2013-01-11) | 2 | +68.1% | +63.3% to +68.1% | 2 | 2 | +43.5% | 0 |
| FY13E $7.94 (2013-01-15 to 2013-07-26) | 28 | +62.2% | +34.8% to +82.7% | 28 | 28 | +45.2% | 0 |
| FY13E $6.44 (2013-08-02 to 2013-12-31) | 23 | +17.0% | +6.1% to +36.7% | 2 | 4 | +23.6% | 17 |
| latest print Q3 2012 (2013-01-04 to 2013-01-11) | 2 | +68.1% | +63.3% to +68.1% | 2 | 2 | +43.5% | 0 |
| latest print Q4 2012 (2013-01-15 to 2013-04-12) | 13 | +72.2% | +61.5% to +82.7% | 13 | 13 | +51.0% | 0 |
| latest print Q1 2013 (2013-04-19 to 2013-07-12) | 13 | +52.4% | +49.0% to +64.8% | 13 | 13 | +39.7% | 0 |
| latest print Q2 2013 (2013-07-19 to 2013-10-11) | 13 | +23.1% | +10.1% to +43.8% | 4 | 6 | +34.9% | 5 |
| latest print Q3 2013 (2013-10-18 to 2013-12-31) | 12 | +16.5% | +6.1% to +18.4% | 0 | 0 | +18.5% | 12 |
3y (53 dates with one): 10 of 53 cleared, 31 beat SPY; range +4.4% to +75.3%
1y range 8.0 52.0 excess 2y -8.7 38.9
drawdown -28.9 -16.0

## What stands out, 2010-2013

Written on 2026-12-22, after the build, checks, README part and firewall result of 2010-2013 were committed and pushed. Every date has its 1-, 2- and
3-year horizons.

- **All 156 dates of 2010-2012 cleared the 15%/yr hurdle and beat SPY over two years,** RICH, FAIR and CHEAP alike (+42.7% to +144.3%). As in 2009, the
  class did not separate winners from losers: all 18 CHEAP calls held (+97.5% to +144.3%), and none of the 107 RICH calls of those three years did.
- **CHEAP calls did better than RICH ones within the same year** (2011: medians +144% on 2 dates against +74%; 2012: +110% and +101% against +77%).
  The CHEAP dates are the August-September 2011 lows and the first half of 2012, so this is largely one observation of buying lower.
- **2010's RICH calls stand on a trough.** They set the price against GAAP $3.25 and $2.03, a year with $0.86 of restructuring charges, and the
  company then earned $4.63 and $6.87. No sensitivity changed them. The hypothesis of 2009 (GAAP EPS near a trough calls a recovering business RICH) is
  repeated, not confirmed: it is the same recovery.
- **The RICH calls began to hold only in the second half of 2013.** From 2013-08-02, after the recast to $6.44, 17 of 23 held: two-year returns of +6.1%
  to +36.7%, only 2 above the hurdle. All 12 dates after the Q3 2013 print held, at 24x to 29x. The 28 dates between the Q4 2012 release and the recast
  still returned +34.8% to +82.7%.
- **That success depends on the seam.** On the recast years alone those 23 dates would have been CHEAP or FAIR (the README's sensitivity, run before any
  outcome). So the calls that held did so with a history that mixes two bases: a caution about the evidence, no support for the rule.
- **Acquired sales in BASE did not cause a miss:** without them five CHEAP dates of 2012 become FAIR, and those five cleared the hurdle.
- **Scenario landing:** nearest XBULL on 105 dates and BULL on 104; no date landed nearest BASE or BEAR. XBULL's own prices ($512 to $726 from 2012 on) came
  from the 2009-2011 rebound rate and were never approached.
- **The dates overlap:** 209 weekly dates over two-year horizons are one long recovery that slowed for the latest starts, so no hit rate here is a statistic.

## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-12-26) | 52 | +5.9% | -15.7% to +21.9% | 0 | 7 | +4.0% | 45 |
| FY13E $6.44 (2014-01-03 to 2014-01-10) | 2 | +7.2% | +2.0% to +7.2% | 0 | 0 | +13.8% | 2 |
| FY14E $8.28 (2014-01-17 to 2014-12-26) | 50 | +5.9% | -15.7% to +21.9% | 0 | 7 | +3.0% | 43 |
| latest print Q3 2013 (2014-01-03 to 2014-01-10) | 2 | +7.2% | +2.0% to +7.2% | 0 | 0 | +13.8% | 2 |
| latest print Q4 2013 (2014-01-17 to 2014-04-11) | 13 | +6.1% | -0.1% to +21.9% | 0 | 4 | +10.6% | 9 |
| latest print Q1 2014 (2014-04-17 to 2014-07-11) | 13 | +9.9% | -0.5% to +19.6% | 0 | 3 | +2.6% | 10 |
| latest print Q2 2014 (2014-07-18 to 2014-10-10) | 13 | +6.2% | +2.5% to +10.9% | 0 | 0 | +1.6% | 13 |
| latest print Q3 2014 (2014-10-17 to 2014-12-26) | 11 | -7.5% | -15.7% to +2.1% | 0 | 0 | -4.7% | 11 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +4.5% to +27.4%
1y range -14.3 27.9 excess 2y -28.1 4.9
drawdown -28.9 -28.9

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 44 | -2.6% | -14.8% to +21.5% | 0 | 0 | -9.6% | 44 |
| class FAIR, legacy tier AVOID (2015-08-21 to 2015-12-18) | 5 | +12.8% | +8.6% to +24.0% | 0 | 0 | +6.7% | 2 |
| class FAIR, legacy tier WATCHLIST (2015-09-04 to 2015-10-02) | 4 | +23.2% | +15.5% to +27.2% | 0 | 0 | +11.0% | 3 |
| FY14E $8.28 (2015-01-02 to 2015-01-09) | 2 | -12.5% | -14.8% to -12.5% | 0 | 0 | -10.1% | 2 |
| FY15E $9.75 (2015-01-16 to 2015-06-12) | 22 | -4.4% | -13.8% to +0.2% | 0 | 0 | -10.6% | 22 |
| FY15E $4.88 (2015-06-19 to 2015-12-31) | 29 | +14.0% | -3.5% to +27.2% | 0 | 0 | +1.9% | 25 |
| latest print Q3 2014 (2015-01-02 to 2015-01-09) | 2 | -12.5% | -14.8% to -12.5% | 0 | 0 | -10.1% | 2 |
| latest print Q4 2014 (2015-01-16 to 2015-04-10) | 13 | -9.4% | -13.8% to -3.3% | 0 | 0 | -10.6% | 13 |
| latest print Q1 2015 (2015-04-17 to 2015-07-10) | 13 | -2.7% | -4.4% to +0.2% | 0 | 0 | -10.8% | 13 |
| latest print Q2 2015 (2015-07-17 to 2015-10-09) | 13 | +11.7% | +0.7% to +27.2% | 0 | 0 | +6.0% | 9 |
| latest print Q3 2015 (2015-10-16 to 2015-12-31) | 12 | +15.7% | +12.1% to +24.0% | 0 | 0 | +2.8% | 12 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -7.4% to +31.9%
1y range -21.3 18.6 excess 2y -30.7 -6.7
drawdown -28.9 -21.7

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier AVOID (2016-01-08 to 2016-09-02) | 15 | +6.5% | -2.7% to +29.1% | 0 | 0 | +4.9% | 0 |
| class FAIR, legacy tier WATCHLIST (2016-01-15 to 2016-12-30) | 23 | +14.5% | +5.5% to +32.1% | 0 | 0 | +14.8% | 8 |
| class CHEAP, legacy tier WATCHLIST (2016-01-22 to 2016-02-12) | 3 | +27.7% | +24.1% to +28.9% | 0 | 0 | +18.1% | 0 |
| class RICH, legacy tier AVOID (2016-03-18 to 2016-07-15) | 11 | +0.8% | -1.7% to +8.6% | 0 | 0 | +1.1% | 11 |
| FY15E $4.88 (2016-01-08 to 2016-01-15) | 2 | +32.1% | +29.1% to +32.1% | 0 | 0 | +18.2% | 0 |
| FY16E $5.69 (2016-01-22 to 2016-12-30) | 50 | +7.9% | -2.7% to +29.1% | 0 | 0 | +7.8% | 19 |
| latest print Q3 2015 (2016-01-08 to 2016-01-15) | 2 | +32.1% | +29.1% to +32.1% | 0 | 0 | +18.2% | 0 |
| latest print Q4 2015 (2016-01-22 to 2016-04-15) | 13 | +15.2% | -1.7% to +29.1% | 0 | 0 | +7.9% | 5 |
| latest print Q1 2016 (2016-04-22 to 2016-07-15) | 13 | +0.1% | -2.7% to +5.9% | 0 | 0 | +2.9% | 6 |
| latest print Q2 2016 (2016-07-22 to 2016-10-14) | 13 | +7.9% | +0.7% to +19.0% | 0 | 0 | +6.4% | 0 |
| latest print Q3 2016 (2016-10-21 to 2016-12-30) | 11 | +13.5% | +5.5% to +19.4% | 0 | 0 | +14.9% | 8 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +2.7% to +46.3%
1y range -8.1 29.3 excess 2y -40.5 -4.7
drawdown -21.7 -17.3

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2017-01-06 to 2017-12-29) | 50 | +10.9% | -1.9% to +18.9% | 0 | 0 | +1.0% | 36 |
| class RICH, legacy tier AVOID (2017-10-20 to 2017-10-27) | 2 | +8.7% | +8.4% to +8.7% | 0 | 0 | -5.6% | 2 |
| FY16E $5.69 (2017-01-06 to 2017-01-13) | 2 | +9.4% | +8.2% to +9.4% | 0 | 0 | +13.2% | 2 |
| FY17E $5.82 (2017-01-20 to 2017-12-29) | 50 | +10.9% | -1.9% to +18.9% | 0 | 0 | +0.6% | 36 |
| latest print Q3 2016 (2017-01-06 to 2017-01-13) | 2 | +9.4% | +8.2% to +9.4% | 0 | 0 | +13.2% | 2 |
| latest print Q4 2016 (2017-01-20 to 2017-04-13) | 13 | +10.1% | +4.9% to +14.2% | 0 | 0 | +4.3% | 10 |
| latest print Q1 2017 (2017-04-21 to 2017-07-14) | 13 | +8.2% | -1.9% to +16.6% | 0 | 0 | -2.1% | 2 |
| latest print Q2 2017 (2017-07-21 to 2017-10-13) | 13 | +12.3% | +6.3% to +18.2% | 0 | 0 | +3.3% | 13 |
| latest print Q3 2017 (2017-10-20 to 2017-12-29) | 11 | +15.8% | +8.4% to +18.9% | 0 | 0 | -2.2% | 11 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -15.5% to +40.8%
1y range -15.5 26.2 excess 2y -19.6 -3.6
drawdown -21.7 -21.7

## What stands out, 2014-2017

Written on 2026-12-23, after the build, checks, README part and firewall result of 2014-2017 were committed and pushed (1ebc2a8fa0 to c290067ec9). Every date
has its 1-, 2- and 3-year horizons.

- **No date of the four years cleared the 15%/yr hurdle over two or three years, and 7 of 209 beat SPY over two** (all RICH, in the first half of 2014); none
  did over three. It is the reverse of 2009-2012, when every class cleared it. Again the period, not the class, set the result.
- **The class did order the returns this time:** median two-year return +2.1% on 109 RICH dates (-15.7% to +21.9%), +10.9% on 97 FAIR (-2.7% to +32.1%), +27.7% on 3 CHEAP
  (+24.1% to +28.9%). The same order holds inside 2015 and 2016. The spread is mostly one episode: RICH at $103 to $118 (after the split) to July 2015, FAIR and CHEAP
  after the fall to $88-97.
- **RICH held on 102 of 109 dates, CHEAP on none of 3,** although the three CHEAP dates returned the most: the check asks CHEAP to beat the hurdle or SPY, and SPY rose more. FAIR
  held on 49 of 97.
- **The RICH calls that held rest on the seam,** as in late 2013. On the years from 2008 alone 101 of the 109 would have been FAIR or CHEAP and all 97 FAIR dates CHEAP (the README's sensitivity,
  run before any outcome), and CHEAP would have held on 7 dates at most, those
  that beat SPY. A mixed basis was right here by raising the bar for a price, which is no
  evidence that mixing bases is right.
- **2016's $5.82 did not mislead.** At GAAP $2.11, 48 FAIR dates of 2017 would have been RICH, and they returned -1.9% to +18.9%, below SPY every time. The two readings cannot be told
  apart on these outcomes.
- **Scenario landing:** nearest BASE on 184 dates and BULL on 25, none nearest BEAR or XBULL. BEAR (-61%/yr) and XBULL (+82%/yr and more) both come from the 2007-2009 and 2009-2011 steps and
  were never approached.
- **The dates overlap:** 209 weekly dates over two-year horizons are a few independent observations (a flat stock in a rising market), so no hit rate here is a statistic.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-01-26) | 4 | +11.7% | +6.7% to +12.3% | 0 | 0 | -1.2% | 4 |
| class FAIR, legacy tier WATCHLIST (2018-02-02 to 2018-02-09) | 2 | +12.5% | +7.0% to +12.5% | 0 | 0 | +5.3% | 1 |
| class CHEAP, legacy tier BUY (2018-02-16 to 2018-12-28) | 46 | +9.0% | -30.2% to +55.9% | 10 | 7 | +6.6% | 11 |
| FY17E $5.82 (2018-01-05 to 2018-01-12) | 2 | +12.3% | +11.6% to +12.3% | 0 | 0 | -1.2% | 2 |
| FY18E $5.87 (2018-01-19 to 2018-06-22) | 23 | -3.2% | -30.2% to +12.7% | 0 | 0 | +6.3% | 3 |
| FY18E $5.86 (2018-06-29 to 2018-12-28) | 27 | +19.7% | +0.4% to +55.9% | 10 | 7 | +6.5% | 11 |
| latest print Q3 2017 (2018-01-05 to 2018-01-12) | 2 | +12.3% | +11.6% to +12.3% | 0 | 0 | -1.2% | 2 |
| latest print Q4 2017 (2018-01-19 to 2018-04-13) | 13 | -0.9% | -30.2% to +12.5% | 0 | 0 | +2.7% | 3 |
| latest print Q1 2018 (2018-04-20 to 2018-07-13) | 13 | +1.7% | -14.7% to +12.7% | 0 | 0 | +8.1% | 0 |
| latest print Q2 2018 (2018-07-20 to 2018-10-12) | 13 | +13.4% | +0.4% to +47.3% | 1 | 1 | +2.2% | 1 |
| latest print Q3 2018 (2018-10-19 to 2018-12-28) | 11 | +38.4% | +30.2% to +55.9% | 9 | 6 | +10.6% | 10 |

Three-year horizons: 30 of 52 cleared the hurdle and 13 beat SPY (total return +20.0% to +84.3%). One-year total return -14.4% to +39.6%; two-year return less SPY's -25.5 to +15.5 points; worst drawdown within two years -45.8% to -19.2%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-12-27) | 52 | +39.8% | +24.4% to +75.7% | 34 | 11 | +21.1% | 34 |
| FY18E $5.86 (2019-01-04 to 2019-01-11) | 2 | +50.7% | +45.5% to +50.7% | 2 | 1 | +16.1% | 2 |
| FY19E $5.92 (2019-01-18 to 2019-10-11) | 39 | +43.4% | +24.4% to +75.7% | 31 | 10 | +21.1% | 31 |
| FY19E $6.22 (2019-10-18 to 2019-12-27) | 11 | +29.2% | +24.6% to +32.5% | 1 | 0 | +21.3% | 1 |
| latest print Q3 2018 (2019-01-04 to 2019-01-11) | 2 | +50.7% | +45.5% to +50.7% | 2 | 1 | +16.1% | 2 |
| latest print Q4 2018 (2019-01-18 to 2019-04-12) | 13 | +37.0% | +24.4% to +44.3% | 10 | 0 | +9.2% | 10 |
| latest print Q1 2019 (2019-04-18 to 2019-07-12) | 13 | +51.5% | +43.1% to +75.7% | 13 | 10 | +21.1% | 13 |
| latest print Q2 2019 (2019-07-19 to 2019-10-11) | 13 | +43.4% | +26.3% to +56.9% | 8 | 0 | +29.4% | 8 |
| latest print Q3 2019 (2019-10-18 to 2019-12-27) | 11 | +29.2% | +24.6% to +32.5% | 1 | 0 | +21.3% | 1 |

Three-year horizons: 6 of 52 cleared the hurdle and 0 beat SPY (total return -4.9% to +77.7%). One-year total return -28.3% to +31.8%; two-year return less SPY's -26.5 to +19.0 points; worst drawdown within two years -45.8% to -45.7%.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2020-01-03 to 2020-07-31) | 31 | +31.8% | +8.4% to +72.1% | 14 | 1 | +45.7% | 14 |
| class FAIR, legacy tier BUY (2020-08-07 to 2020-08-07) | 1 | +15.5% | +15.5% to +15.5% | 0 | 0 | +26.3% | 1 |
| class RICH, legacy tier BUY (2020-08-14 to 2020-10-02) | 8 | +4.7% | -6.5% to +17.8% | 0 | 0 | +15.9% | 8 |
| class RICH, legacy tier ACCUMULATE (2020-10-09 to 2020-10-16) | 2 | -12.4% | -16.2% to -12.4% | 0 | 0 | +1.6% | 2 |
| class FAIR, legacy tier ACCUMULATE (2020-10-21 to 2020-10-30) | 2 | -8.4% | -12.6% to -8.4% | 0 | 0 | +4.3% | 0 |
| class FAIR, legacy tier WATCHLIST (2020-11-06 to 2020-12-11) | 4 | -5.6% | -13.5% to -5.5% | 0 | 0 | -6.5% | 0 |
| class RICH, legacy tier WATCHLIST (2020-11-27 to 2020-12-31) | 5 | -9.4% | -10.0% to -3.4% | 0 | 0 | -10.4% | 5 |
| FY19E $6.22 (2020-01-03 to 2020-01-10) | 2 | +34.9% | +33.1% to +34.9% | 2 | 0 | +24.6% | 2 |
| FY20E $6.22 (2020-01-17 to 2020-12-31) | 51 | +15.5% | -16.2% to +72.1% | 12 | 1 | +31.1% | 28 |
| latest print Q3 2019 (2020-01-03 to 2020-01-10) | 2 | +34.9% | +33.1% to +34.9% | 2 | 0 | +24.6% | 2 |
| latest print Q4 2019 (2020-01-17 to 2020-04-24) | 15 | +32.4% | +26.6% to +72.1% | 8 | 0 | +59.0% | 8 |
| latest print Q1 2020 (2020-04-29 to 2020-07-10) | 11 | +22.9% | +10.4% to +46.0% | 4 | 1 | +48.6% | 4 |
| latest print Q2 2020 (2020-07-17 to 2020-10-16) | 14 | +7.0% | -16.2% to +24.3% | 0 | 0 | +15.9% | 11 |
| latest print Q3 2020 (2020-10-21 to 2020-12-31) | 11 | -8.4% | -13.5% to -3.4% | 0 | 0 | -8.2% | 5 |

Three-year horizons: 9 of 53 cleared the hurdle and 8 beat SPY (total return -4.4% to +82.7%). One-year total return +6.8% to +108.5%; two-year return less SPY's -31.2 to +1.7 points; worst drawdown within two years -44.5% to -32.0%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2021-01-08 to 2021-01-29) | 3 | -7.4% | -10.2% to -2.0% | 0 | 0 | -13.6% | 3 |
| class RICH, legacy tier AVOID (2021-01-22 to 2021-12-31) | 36 | -12.0% | -22.9% to -0.3% | 0 | 0 | -17.8% | 36 |
| class FAIR, legacy tier WATCHLIST (2021-07-21 to 2021-11-26) | 7 | -9.1% | -11.5% to -3.5% | 0 | 0 | -18.5% | 5 |
| class CHEAP, legacy tier BUY (2021-09-10 to 2021-10-15) | 6 | -8.1% | -16.8% to -5.5% | 0 | 0 | -10.8% | 0 |
| FY20E $6.22 (2021-01-08 to 2021-01-15) | 2 | -7.4% | -10.2% to -7.4% | 0 | 0 | -13.6% | 2 |
| FY21E $5.7 (2021-01-22 to 2021-12-31) | 50 | -10.3% | -22.9% to -0.3% | 0 | 0 | -17.7% | 42 |
| latest print Q3 2020 (2021-01-08 to 2021-01-15) | 2 | -7.4% | -10.2% to -7.4% | 0 | 0 | -13.6% | 2 |
| latest print Q4 2020 (2021-01-22 to 2021-04-09) | 12 | -3.4% | -15.9% to -0.3% | 0 | 0 | -10.1% | 12 |
| latest print Q1 2021 (2021-04-16 to 2021-07-16) | 14 | -15.3% | -22.9% to -9.2% | 0 | 0 | -26.6% | 14 |
| latest print Q2 2021 (2021-07-21 to 2021-10-15) | 13 | -8.4% | -16.8% to -3.5% | 0 | 0 | -16.7% | 5 |
| latest print Q3 2021 (2021-10-22 to 2021-12-31) | 11 | -10.4% | -21.8% to -6.7% | 0 | 0 | -17.3% | 11 |

Three-year horizons: 0 of 52 cleared the hurdle and 0 beat SPY (total return -26.5% to +11.4%). One-year total return -33.4% to +16.6%; two-year return less SPY's -25.8 to -7.5 points; worst drawdown within two years -40.5% to -37.4%.

## What stands out, 2018-2021

Written on 2026-12-23, after the build, checks, README part and firewall result of 2018-2021 were committed and pushed (f59fb412ea to 40d18ea888). Every date has its 1-, 2- and
3-year horizons.

- **The class ordered the returns, mostly by period.** Median two-year return +30.2% on 135 CHEAP dates (-30.2% to +75.7%), -6.9% on 16 FAIR (-13.5% to +15.5%), -9.2% on 58 RICH (-22.9% to +17.8%). CHEAP is
  2018 to July 2020 and RICH is almost all August 2020 to 2021, so this is one rise and one fall. Inside 2021 it does not hold: the three classes had medians between -8% and -12%.
- **RICH held on 58 of 58 dates, FAIR on 7 of 16, CHEAP on 59 of 135.** No RICH or FAIR date cleared the 15%/yr hurdle or beat SPY over two years. CHEAP cleared it on 58 and beat SPY on 19.
- **CHEAP was early in 2018.** The 35 dates from 2018-02-16 to 2018-10-12 held once: their two years end in 2020, 12 of them nearest BEAR in the pandemic. The same dates returned a median +56.5% over three. The 94
  dates from 2018-10-19 to 2020-07-31 held 58 times (median +36.4%).
- **What the seam's exit did.** 106 of the 135 CHEAP dates are CHEAP only because the FY2017 10-K dropped 2007 (the README's sensitivity, run before any outcome). In 2014-2017 the seam was in and the RICH calls
  held; in 2018-2020 it was out and the CHEAP dates rose. A change in the history's first year, no news, decided both, so neither is evidence about the rule.
- **The six CHEAP dates after the withdrawal of 2021-09-07 all failed** (-5.5% to -16.8%, every one nearest BEAR). They come from a fallback that reads growth over the pandemic quarter as a forecast. Hypothesis for the live model,
  to be tested on other tickers: a withdrawn guide should not raise BASE. It is no rule change here.
- **2021's EPS basis mattered little to the result.** On the company's $7.40-7.60 and $6.67-6.73, 17 dates would have moved toward CHEAP, and every one of 2021's dates lost money over two years.
- **The accounting investigation left no mark in the classes, and little in the returns:** the 13 dates from 2018-04-20 to 2018-07-13 returned a median +1.7% over two years and +73.2% over three.
- **Scenario landing:** nearest BASE on 190 dates and BEAR on 19 (12 in 2018, 7 in 2021), none nearest BULL or XBULL.
- **The dates overlap:** 209 weekly dates over two-year horizons are a few independent observations, the pandemic among all of them until 2020. No hit rate here is a statistic.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-01-28) | 4 | -5.4% | -10.0% to -4.4% | 0 | 0 | -11.5% | 4 |
| class RICH, legacy tier WATCHLIST (2022-02-04 to 2022-02-04) | 1 | -5.2% | -5.2% to -5.2% | 0 | 0 | -10.2% | 1 |
| class FAIR, legacy tier WATCHLIST (2022-02-11 to 2022-02-18) | 2 | -1.8% | -3.6% to -1.8% | 0 | 0 | -7.9% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-02-25 to 2022-12-02) | 4 | -1.8% | -8.9% to +5.9% | 0 | 0 | -0.3% | 1 |
| class CHEAP, legacy tier BUY (2022-03-04 to 2022-12-30) | 38 | +10.1% | -2.7% to +24.3% | 0 | 0 | +10.4% | 0 |
| class FAIR, legacy tier BUY (2022-04-01 to 2022-04-01) | 1 | +10.7% | +10.7% to +10.7% | 0 | 0 | +4.0% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2022-11-11 to 2022-12-09) | 2 | +1.3% | +0.3% to +1.3% | 0 | 0 | +3.0% | 0 |
| FY21E $5.7 (2022-01-07 to 2022-01-14) | 2 | -8.8% | -10.0% to -8.8% | 0 | 0 | -17.2% | 2 |
| FY22E $5.93 (2022-01-21 to 2022-12-30) | 50 | +8.7% | -8.9% to +24.3% | 0 | 0 | +6.8% | 5 |
| latest print Q3 2021 (2022-01-07 to 2022-01-14) | 2 | -8.8% | -10.0% to -8.8% | 0 | 0 | -17.2% | 2 |
| latest print Q4 2021 (2022-01-21 to 2022-04-14) | 13 | +8.7% | -5.4% to +22.7% | 0 | 0 | +4.0% | 5 |
| latest print Q1 2022 (2022-04-22 to 2022-07-15) | 13 | +10.1% | +2.5% to +21.2% | 0 | 0 | +13.9% | 0 |
| latest print Q2 2022 (2022-07-22 to 2022-10-14) | 13 | +4.8% | -8.9% to +24.3% | 0 | 0 | +6.8% | 0 |
| latest print Q3 2022 (2022-10-21 to 2022-12-30) | 11 | +0.3% | -4.5% to +19.0% | 0 | 0 | +4.1% | 0 |

Three-year horizons: 0 of 52 cleared the hurdle and 0 beat SPY (total return -26.4% to +6.2%). One-year total return -21.9% to +32.3%; two-year return less SPY's -60.1 to -2.1 points; worst drawdown within two years -35.8% to -21.0%.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2023-01-06 to 2023-01-06) | 1 | -6.4% | -6.4% to -6.4% | 0 | 0 | +1.9% | 0 |
| class FAIR, legacy tier ACCUMULATE (2023-01-13 to 2023-01-13) | 1 | -9.4% | -9.4% to -9.4% | 0 | 0 | -1.6% | 0 |
| class RICH, legacy tier AVOID (2023-01-20 to 2023-12-29) | 50 | -16.6% | -26.9% to +1.7% | 0 | 0 | -13.3% | 50 |
| FY22E $5.93 (2023-01-06 to 2023-01-13) | 2 | -6.4% | -9.4% to -6.4% | 0 | 0 | +1.9% | 0 |
| FY23E $4.33 (2023-01-20 to 2023-12-29) | 50 | -16.6% | -26.9% to +1.7% | 0 | 0 | -13.3% | 50 |
| latest print Q3 2022 (2023-01-06 to 2023-01-13) | 2 | -6.4% | -9.4% to -6.4% | 0 | 0 | +1.9% | 0 |
| latest print Q4 2022 (2023-01-20 to 2023-04-14) | 13 | -5.8% | -24.4% to +1.7% | 0 | 0 | -1.2% | 13 |
| latest print Q1 2023 (2023-04-21 to 2023-07-14) | 13 | -17.1% | -26.3% to -13.4% | 0 | 0 | -14.3% | 13 |
| latest print Q2 2023 (2023-07-21 to 2023-10-13) | 13 | -17.9% | -21.5% to -11.7% | 0 | 0 | -14.3% | 13 |
| latest print Q3 2023 (2023-10-20 to 2023-12-29) | 11 | -25.8% | -26.9% to -8.2% | 0 | 0 | -18.8% | 11 |

Three-year horizons (50 of 52 dates have one): none cleared the hurdle or beat SPY (total return -22.9% to +8.6%). One-year total return -17.7% to +15.7%; two-year return less SPY's -82.3 to -49.4 points; worst drawdown within two years -39.6% to -24.7%.

## 2024 (52 dates, 51 with a two-year horizon)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 51 | -8.1% | -27.9% to +5.1% | 0 | 0 | -15.5% | 51 |
| FY23E $4.33 (2024-01-05 to 2024-01-12) | 2 | -22.0% | -24.2% to -22.0% | 0 | 0 | -25.5% | 2 |
| FY24E $5.35 (2024-01-19 to 2024-12-20) | 49 | -7.7% | -27.9% to +5.1% | 0 | 0 | -15.5% | 49 |
| latest print Q3 2023 (2024-01-05 to 2024-01-12) | 2 | -22.0% | -24.2% to -22.0% | 0 | 0 | -25.5% | 2 |
| latest print Q4 2023 (2024-01-19 to 2024-04-12) | 13 | -17.4% | -27.9% to -4.1% | 0 | 0 | -22.9% | 13 |
| latest print Q1 2024 (2024-04-19 to 2024-07-12) | 13 | -8.1% | -19.5% to +4.5% | 0 | 0 | -16.5% | 13 |
| latest print Q2 2024 (2024-07-19 to 2024-10-11) | 13 | -6.0% | -15.9% to +5.1% | 0 | 0 | -13.7% | 13 |
| latest print Q3 2024 (2024-10-18 to 2024-12-20) | 10 | +1.6% | -13.7% to +5.0% | 0 | 0 | -9.9% | 10 |

No three-year horizon yet. One-year total return -26.8% to -3.4% on the 51 dates; two-year return less SPY's -74.2 to -17.6 points; worst drawdown within two years -37.8% to -26.3%. 2024-12-27 has no two-year horizon yet.

## 2025 and 2026 (103 dates, none with a two-year horizon yet)

| Class | Dates with 6 months | Median 6-month total return | Beat SPY | Dates with a year | Median 1-year total return | Range | Beat SPY |
|---|---|---|---|---|---|---|---|
| 2025 FAIR | 26 | +9.5% | 14 | 25 | +11.4% | +0.5% to +30.1% | 8 |
| 2025 RICH | 26 | -2.4% | 3 | 26 | +2.5% | -9.7% to +13.9% | 1 |
| 2026 CHEAP | 16 | +6.8% | 6 | 0 | | | |
| 2026 FAIR | 8 | +2.2% | 4 | 0 | | | |
| 2026 RICH | 1 | +2.6% | 0 | 0 | | | |

## What stands out, 2022-2026

Written on 2026-12-23, after the build, checks, README part and firewall result of 2022-2026 were committed and pushed (3bbc85a75d to 5e8df37566). 155 of the 259 dates have a two-year horizon and
102 a three-year one; the rest get only what the tool gives.

- **No date of the range has cleared the 15%/yr hurdle or beaten SPY over two years,** whatever its class: 0 of 155. PPG fell or moved sideways while the index rose. A series like this can only confirm RICH calls.
- **The class still ordered the returns.** Median two-year return +9.4% on 41 CHEAP dates (-6.4% to +24.3%), -1.8% on 8 FAIR (-9.4% to +10.7%), -13.8% on 106 RICH (-27.9% to +5.1%). The one-year medians have the same order
  (+13.3%, +8.9%, -8.1%). CHEAP is 2022 (and one date of January 2023) and RICH is nearly all 2023-2024, so again this is a few periods and not 155 tests.
- **RICH held on 106 of 106 dates, FAIR on 2 of 8, CHEAP on 0 of 41.** CHEAP in 2022 stood on FY21's $5.93 and a BASE of +11% to +17%/yr from price increases. The next print gave $4.33. Hypothesis, to be tested on other
  tickers: growth that is all price, with volumes falling and the gross margin down by hundreds of basis points, should not feed EPS growth one for one.
- **What the EPS basis did.** GAAP made 2023 and 2024 RICH. With the amortization put back, 42 of those 102 dates would have been CHEAP. Those with a two-year horizon (41) returned a median -6.4%, and none cleared the hurdle or beat
  SPY; the 46 that stay RICH returned -18.0%. So the stricter basis avoided 41 failed CHEAP calls here, while the put-back figure ranked the dates within the stretch. Both were seen after the choice, which rests on the rule on
  published figures and not on this.
- **The recast barely mattered:** the business sold in December 2024 moves 10 classes, all in 2025-2026, too late for a two-year result.
- **Scenario landing over two years:** nearest BASE on 144 dates, BEAR on 7, BULL on 4, XBULL on none.
- **The dates overlap,** as before: weekly dates over two-year horizons are a handful of independent observations. No hit rate here is a statistic.

## PPG across 2008-2026 (HINDSIGHT)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py PPG` from the archived models and outcomes; nothing was rebuilt. Labels and
hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 887 scored dates overlap heavily:
they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 260 | 140 (54%) | 41% | +25.6% | -6.9 | 38% |
| FAIR | 163 | 59 (36%) | 29% | +12.5% | -12.0 | 26% |
| RICH | 464 | 283 (61%) | 59% | +7.0% | -8.9 | 39% |
| All | 887 | 482 (54%) |  | +14.2% | -9.3 | 36% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 38.52-67.77 | 50/2/0 | +15.7% | +26.1 | 13 | 51 of 52 |
| 2009 | 29.42-61.30 | 13/2/38 | +98.3% | +52.3 | 51 | 13 of 53 |
| 2010 | 58.34-84.07 | 0/0/52 | +63.5% | +35.5 | 52 | 0 of 52 |
| 2011 | 68.82-95.34 | 2/13/37 | +86.6% | +56.7 | 52 | 2 of 52 |
| 2012 | 84.76-133.26 | 16/18/18 | +92.8% | +48.0 | 52 | 16 of 52 |
| 2013 | 131.73-189.66 | 0/7/46 | +49.2% | +16.1 | 32 | 17 of 53 |
| 2014 | 181.60-231.59 | 0/0/52 | +5.8% | -6.7 | 0 | 45 of 52 |
| 2015 | 88.34-236.77 | 0/9/44 | -0.5% | -20.9 | 0 | 49 of 53 |
| 2016 | 91.78-115.35 | 3/38/11 | +8.0% | -27.1 | 0 | 19 of 52 |
| 2017 | 95.59-117.93 | 0/50/2 | +10.3% | -12.1 | 0 | 38 of 52 |
| 2018 | 95.09-121.47 | 46/2/4 | +9.8% | -10.5 | 10 | 16 of 52 |
| 2019 | 99.91-133.31 | 52/0/0 | +39.0% | -8.6 | 34 | 34 of 52 |
| 2020 | 79.72-147.78 | 31/7/15 | +17.8% | -14.9 | 14 | 30 of 53 |
| 2021 | 134.71-182.33 | 6/7/39 | -10.2% | -14.1 | 0 | 44 of 52 |
| 2022 | 110.02-167.71 | 40/7/5 | +6.8% | -32.6 | 0 | 7 of 52 |
| 2023 | 120.72-149.74 | 1/1/50 | -16.5% | -62.3 | 0 | 50 of 52 |
| 2024 | 119.24-145.94 | 0/0/51 | -8.1% | -47.9 | 0 | 51 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 243 | +19.0% | -8.8 | 33% |
| tier ACCUMULATE | 31 | +104.2% | +60.7 | 61% |
| tier WATCHLIST | 144 | +14.1% | -11.6 | 28% |
| tier AVOID | 469 | +8.1% | -8.7 | 39% |
| price below the EPP floor | 91 | +47.3% | +29.9 | 88% |
| price above the EPP floor | 796 | +12.2% | -11.4 | 30% |
| CHEAP on the highest EPS of the history | 200 | +29.9% | -2.5 | 44% |
| CHEAP on a lower EPS | 60 | +11.1% | -23.1 | 22% |
| label holds in every robustness variant | 469 | +17.0% | -7.6 | 40% |
| label changes in some variant | 418 | +12.2% | -11.3 | 32% |

- **CHEAP added information, RICH hardly any.** CHEAP was right on 54% of its dates against 41% for calling every date CHEAP, FAIR on 36% against 29%,
  RICH on 61% against 59%.
- **The period decided more than the label.** All 261 dates of 2008-2012 beat SPY over two years; of the 573 dates from 2014 to 2024, 26 did. RICH was
  therefore wrong on every date of 2010 and right on 106 of 106 in 2022-2024.
- **The entry price ranked the returns best (Spearman -0.63), then the EPP gap (-0.37), the P/E percentile (-0.33) and Ratio B (-0.23); the adjusted
  gap (+0.28) and the proxy composite (+0.13) also have the right sign.** The price figure mostly restates the point above: the price rose while the
  later returns fell.
- **Below the EPP floor 80 of 91 dates beat SPY, above it 241 of 796.** 76 of the 91 are in 2008 and 2009 and all of those beat SPY; in 2020 it was 1
  of 11.
- **The tiers do not rank:** BUY beat SPY on 33% of its dates, AVOID on 39%.
- **CHEAP worked on record earnings and failed on lower ones:** right on 127 of 200 dates when the EPS in use was the highest of the history, on 13 of
  60 when it was not. 40 of those 60 are 2022 dates, so this is close to one episode. Labels that hold in every robustness variant were right on 62%
  of dates, the others on 46%.
- **The kind** is DURABLE throughout.
- **Not scored yet:** 27 RICH dates from late December 2024 returned a median of +2.0% in one year and 1 beat SPY; 25 FAIR dates returned +11.4% and 8
  did.
- **Hypotheses, to test elsewhere and never to fold into PPG's method:** (1) for a slow-growing industrial, CHEAP on record EPS is worth more than
  CHEAP after EPS has slipped; (2) a price below the floor is a crisis reading, useful in a market-wide fall and rare otherwise.
