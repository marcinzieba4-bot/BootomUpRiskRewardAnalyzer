# PPG retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 523 PPG weekly dates from 2008-01-04 to 2017-12-29. They are **labels and hypotheses**: never feed
them back into the method or the fact sheet, and never into another ticker's. The 2008-2009 batch was scored only after its point-in-time build,
validation outputs, README section and firewall result were committed and pushed (1429c61321, af02fd1eb6, 5eea9d8549, 7ce2aa0173, 210365e390), on 2026-12-22.
The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today CYCLICAL, risk 2) was first seen
there, after every model had been committed; the models keep DURABLE. Every date has its 6-month, 1-, 2- and 3-year horizons with dividends.
The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat SPY.
The tables come from `retro/generators/ppg/findings_tables.py 2008,2009` (and `2010,2011,2012,2013`; `2014,2015,2016,2017`).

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
