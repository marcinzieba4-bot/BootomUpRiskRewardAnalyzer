# D retrospective findings (hindsight)

Patterns seen in `outcome.json` for the D weekly dates: 105 from 2008-01-04 to 2009-12-31, all Dominion Resources, Inc. (NYSE: D). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time build,
validation outputs, README section and firewall result were committed and pushed (52e1ffd069, f0e7795274, d1e41b31b6), on 2026-12-16. The
one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`, from `data/business_profiles.json`: today
"SPECIAL", a company being acquired) was first seen there, after every model had been built, validated and committed. Every date has its
6-month, 1-, 2- and 3-year horizons (the last ends 2012-12-31). Total returns include the quarterly dividends ($3.52-3.80 a share over two
years). Yahoo's split factors all precede every built date, so every price is as traded. Medians of an even count take the upper middle
value (`statistics.median_high`). The 15%/yr hurdle is +32.2% over two years and +52.1% over three. "Call held" is `call_check_2y`: CHEAP
should clear the hurdle or beat the benchmark (SPY), FAIR should land within ±15pp of the benchmark, and RICH should miss the hurdle and lag
the benchmark. A year's table runs to the last date of the calendar year.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-10-03) | 26 | -1.3% | -10.3% to +16.1% | 0 | 26 | -19.2% | 0 |
| class RICH, legacy tier WATCHLIST (2008-01-25 to 2008-01-25) | 1 | +0.9% | +0.9% to +0.9% | 0 | 1 | -17.6% | 0 |
| class CHEAP, legacy tier BUY (2008-01-31 to 2008-12-26) | 24 | +23.4% | -6.0% to +43.2% | 4 | 15 | +11.1% | 17 |
| class CHEAP, legacy tier ACCUMULATE (2008-04-18 to 2008-04-18) | 1 | +0.9% | +0.9% to +0.9% | 0 | 1 | -19.5% | 1 |
| FY07E $2.58 (2008-01-04 to 2008-01-25) | 4 | -4.7% | -10.2% to +0.9% | 0 | 4 | -23.7% | 0 |
| FY08E $3.10 (2008-01-31 to 2008-04-25) | 13 | +3.7% | -6.0% to +8.9% | 0 | 13 | -17.8% | 13 |
| FY08E $2.56 (2008-05-02 to 2008-12-26) | 35 | +8.7% | -10.3% to +43.2% | 4 | 26 | -10.5% | 5 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | -4.7% | -10.2% to +0.9% | 0 | 4 | -23.7% | 0 |
| latest print Q4 2007 (2008-01-31 to 2008-04-25) | 13 | +3.7% | -6.0% to +8.9% | 0 | 13 | -17.8% | 13 |
| latest print Q1 2008 (2008-05-02 to 2008-07-25) | 13 | -4.5% | -10.3% to +5.9% | 0 | 13 | -19.7% | 0 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | +10.2% | +6.3% to +43.2% | 3 | 12 | -8.9% | 3 |
| latest print Q3 2008 (2008-10-31 to 2008-12-26) | 9 | +30.6% | +23.4% to +33.4% | 1 | 1 | +13.8% | 2 |

- **The RICH calls all failed** (27 dates: the 4 of January 2008 on FY06's $2.58, the 23 of 2008-05-02 to 2008-10-03 on FY07's $2.56):
  -10.3% to +16.1% over two years, none over the hurdle, but every one ahead of SPY (+3.8pp to +24.6pp) as the market fell further, and all
  27 ahead of SPY over three years too (+0.4% to +32.0%). The 23 of May-October 2008 rest on the Peoples and Hope reading (the operating
  ranges unused, so FY07's $2.56 stood for FY2008): read as published, the README's sensitivity turns them CHEAP (12) or FAIR (11). That the
  reading's RICH calls lagged nothing is a hypothesis about the reading's cost, never an input: changing it would be a new rule and a full
  re-run, with the reason recorded.
- **The CHEAP calls of February-April 2008 held on all 13 dates** (FY08E $3.10, the operating range): -6.0% to +8.9%, none over the hurdle,
  every one 10.8-17.2pp ahead of SPY; the 12 CHEAP dates of October-December 2008 returned +23.4% to +43.2% (4 over the hurdle), 3 ahead of
  SPY, with a 26-28% drawdown inside the two years.
- Over three years 10 of the 52 dates of 2008 cleared the hurdle (range +0.4% to +68.3%) and 51 beat SPY.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +55.6% | +26.7% to +74.9% | 51 | 38 | +33.3% | 51 |
| FY08E $2.56 (2009-01-02 to 2009-01-23) | 4 | +34.1% | +26.7% to +34.6% | 3 | 0 | +19.1% | 3 |
| FY09E $3.16 (2009-01-30 to 2009-12-31) | 49 | +56.1% | +27.8% to +74.9% | 48 | 38 | +33.7% | 48 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +34.1% | +26.7% to +34.6% | 3 | 0 | +19.1% | 3 |
| latest print Q4 2008 (2009-01-30 to 2009-04-24) | 13 | +58.8% | +27.8% to +74.9% | 12 | 2 | +40.0% | 12 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +58.7% | +52.6% to +69.2% | 13 | 13 | +35.5% | 13 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +56.1% | +51.0% to +62.8% | 13 | 13 | +33.3% | 13 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +46.2% | +39.2% to +61.7% | 10 | 10 | +28.3% | 10 |

- **The CHEAP calls of 2009 held on 51 of 53 dates** (every 2009 date, FY09E at FY08's $3.16 from 2009-01-30): +26.7% to +74.9% over two
  years, 51 over the hurdle (the two misses, 2009-01-02 and 2009-02-06, at +26.7% and +27.8%), 38 ahead of SPY; the 15 that lagged SPY are
  the dates of January to early April 2009, entered before the market's March 2009 low (-1.0pp to -28.2pp). Over three years 47 of 53 cleared
  the hurdle (+46.4% to +99.7%) and 44 beat SPY.
- The 2009 prices sat under the EPP floor on every date but the last and under the BEAR scenario's price on 15 dates: the hindsight
  returns from those dates (+51.3% to +74.9% for the BEAR-price dates) are the batch's best, a label on the floor's reading, not an input.

Scenario landing over two years (the price against the model's four scenario prices): BASE 61, BULL 36, BEAR 8.

What this batch does not show: one utility over one cycle. The RICH calls failed only against SPY's 2008-2009 fall (none cleared the
hurdle), and the deciding call that made most of them is a basis reading the README records with its size; a test of it needs other
tickers and other years, never this archive.

## D 2010-2013 (209 dates, scored 2026-12-16)

The 2010-2013 batch was scored only after its build, validation outputs, README section and firewall result were committed and pushed
(279c8e2c4d, its validation commit, c6eac22521), and its models were built in a new session without opening the 2008-2009 outcomes,
SERIES.md or this file. Every date has its 2- and 3-year horizons (the last ends 2016-12-30). The `profile_drift` label (today
"SPECIAL", being acquired) is the 2026 profile, first seen in the outcomes.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-01-22) | 3 | +43.2% | +40.0% to +43.8% | 3 | 3 | +24.1% | 3 |
| class RICH, legacy tier BUY (2010-01-29 to 2010-02-12) | 3 | +44.6% | +42.5% to +47.4% | 3 | 3 | +30.7% | 0 |
| class RICH, legacy tier ACCUMULATE (2010-02-19 to 2010-02-26) | 2 | +43.9% | +38.8% to +43.9% | 2 | 2 | +28.3% | 0 |
| class RICH, legacy tier WATCHLIST (2010-03-05 to 2010-07-23) | 15 | +35.4% | +31.0% to +42.6% | 12 | 15 | +20.6% | 0 |
| class CHEAP, legacy tier WATCHLIST (2010-05-21 to 2010-12-23) | 16 | +33.8% | +24.1% to +50.9% | 8 | 16 | +24.2% | 16 |
| class RICH, legacy tier AVOID (2010-08-06 to 2010-10-22) | 12 | +30.4% | +27.5% to +33.4% | 4 | 3 | +17.2% | 6 |
| class FAIR, legacy tier WATCHLIST (2010-12-31 to 2010-12-31) | 1 | +29.1% | +29.1% to +29.1% | 0 | 1 | +21.7% | 1 |
| FY09E $3.16 (2010-01-08 to 2010-01-22) | 3 | +43.2% | +40.0% to +43.8% | 3 | 3 | +24.1% | 3 |
| FY10E $3.30 (2010-01-29 to 2010-07-23) | 26 | +39.8% | +31.0% to +50.9% | 23 | 26 | +24.2% | 6 |
| FY10E $3.33 (2010-07-29 to 2010-10-22) | 13 | +30.4% | +27.5% to +41.3% | 5 | 4 | +17.2% | 7 |
| FY10E $3.35 (2010-10-29 to 2010-12-31) | 10 | +29.3% | +24.1% to +33.8% | 1 | 10 | +21.7% | 10 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +43.2% | +40.0% to +43.8% | 3 | 3 | +24.1% | 3 |
| latest print Q4 2009 (2010-01-29 to 2010-04-23) | 13 | +38.8% | +31.0% to +47.4% | 10 | 13 | +23.4% | 0 |
| latest print Q1 2010 (2010-04-30 to 2010-07-23) | 13 | +41.1% | +34.1% to +50.9% | 13 | 13 | +24.2% | 6 |
| latest print Q2 2010 (2010-07-29 to 2010-10-22) | 13 | +30.4% | +27.5% to +41.3% | 5 | 4 | +17.2% | 7 |
| latest print Q3 2010 (2010-10-29 to 2010-12-31) | 10 | +29.3% | +24.1% to +33.8% | 1 | 10 | +21.7% | 10 |

- **The CHEAP calls of 2010 held on all 19 dates** (January on FY08's $3.16; 2010-05-21 to 2010-12-23 on the guide's midpoints):
  +24.1% to +50.9% over two years, 11 over the hurdle, all 19 ahead of SPY.
- **The RICH calls of 2010 held on 6 of 32 dates**: +27.5% to +47.4%, 21 over the hurdle and 23 ahead of SPY; the 20 of 2010-01-29 to
  2010-07-23 rest on BASE's year-ago revenue falls (Q4 2009 -21.7%, Q1 2010 -9.1%) while the multiple sat at the 5th-20th percentile of its
  window, and missed every one; the 6 held are among the 12 of August-October 2010 (most of which lagged SPY). That a revenue-driven BASE
  failed here is a hypothesis about that frozen rule, never an input.
- Over three years 41 of the 52 dates of 2010 cleared the hurdle (+44.2% to +72.9%) and 36 beat SPY; drawdowns inside two years were
  8-11%.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2011-01-07 to 2011-04-21) | 14 | +33.0% | +31.3% to +45.7% | 11 | 14 | +18.9% | 9 |
| class CHEAP, legacy tier ACCUMULATE (2011-03-18 to 2011-03-18) | 1 | +38.4% | +38.4% to +38.4% | 1 | 1 | +20.6% | 1 |
| class FAIR, legacy tier ACCUMULATE (2011-04-15 to 2011-04-15) | 1 | +42.6% | +42.6% to +42.6% | 1 | 1 | +20.1% | 0 |
| class RICH, legacy tier AVOID (2011-04-29 to 2011-12-30) | 36 | +31.5% | +23.4% to +42.7% | 15 | 5 | +13.5% | 20 |
| FY10E $3.35 (2011-01-07 to 2011-01-21) | 3 | +31.4% | +31.3% to +31.5% | 0 | 3 | +20.3% | 3 |
| FY11E $3.15 (2011-01-28 to 2011-04-21) | 13 | +33.3% | +32.4% to +45.7% | 13 | 13 | +18.7% | 7 |
| FY11E $3.34 (2011-04-29 to 2011-12-30) | 36 | +31.5% | +23.4% to +42.7% | 15 | 5 | +13.5% | 20 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +31.4% | +31.3% to +31.5% | 0 | 3 | +20.3% | 3 |
| latest print Q4 2010 (2011-01-28 to 2011-04-21) | 13 | +33.3% | +32.4% to +45.7% | 13 | 13 | +18.7% | 7 |
| latest print Q1 2011 (2011-04-29 to 2011-07-22) | 13 | +28.6% | +23.4% to +40.8% | 4 | 5 | +14.6% | 8 |
| latest print Q2 2011 (2011-07-29 to 2011-10-21) | 13 | +31.2% | +28.1% to +34.8% | 3 | 0 | +13.5% | 10 |
| latest print Q3 2011 (2011-10-28 to 2011-12-30) | 10 | +34.7% | +29.3% to +42.7% | 8 | 0 | +13.3% | 2 |

- **FAIR on 15 of the 16 dates to 2011-04-21** (FY11E $3.15): +31.3% to +45.7%, 12 over the hurdle, all ahead of SPY; 9 of 15 held (within
  15pp of SPY); the one CHEAP date (2011-03-18) held.
- **The RICH calls from 2011-04-29 held on 20 of 36 dates**, all of them in the guide-unused months on FY10's operating $3.34 (Kewaunee's
  own results read as recurring): +23.4% to +42.7%, 15 over the hurdle but only 5 ahead of SPY (excess -23.3pp to +25.2pp); the misses
  are mostly dates that cleared the hurdle.
- Over three years 46 of 52 cleared the hurdle and 25 beat SPY.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-01-06 to 2012-12-28) | 52 | +42.7% | +32.0% to +64.3% | 51 | 25 | +23.6% | 1 |
| FY11E $3.34 (2012-01-06 to 2012-01-20) | 3 | +39.7% | +32.0% to +41.4% | 2 | 0 | +18.1% | 1 |
| FY12E $3.23 (2012-01-27 to 2012-04-20) | 13 | +46.9% | +41.9% to +49.2% | 13 | 13 | +21.8% | 0 |
| FY12E $2.45 (2012-04-27 to 2012-12-28) | 36 | +42.3% | +34.0% to +64.3% | 36 | 12 | +26.9% | 0 |
| latest print Q3 2011 (2012-01-06 to 2012-01-20) | 3 | +39.7% | +32.0% to +41.4% | 2 | 0 | +18.1% | 1 |
| latest print Q4 2011 (2012-01-27 to 2012-04-20) | 13 | +46.9% | +41.9% to +49.2% | 13 | 13 | +21.8% | 0 |
| latest print Q1 2012 (2012-04-27 to 2012-07-27) | 14 | +39.7% | +35.3% to +47.4% | 14 | 2 | +22.0% | 0 |
| latest print Q2 2012 (2012-08-02 to 2012-10-19) | 12 | +38.5% | +34.0% to +42.7% | 12 | 3 | +27.8% | 0 |
| latest print Q3 2012 (2012-10-26 to 2012-12-28) | 10 | +51.8% | +44.6% to +64.3% | 10 | 7 | +35.6% | 0 |

- **The RICH calls of 2012 failed on 51 of 52 dates**: +32.0% to +64.3% over two years, 51 over the hurdle, 25 ahead of SPY. Every date
  of the year stood on FY11's GAAP $2.45 (Kewaunee's results read as recurring, the 2012 guide unused from 2012-04-26) or the guide's
  $3.225, at 15-21x against a 15x window median; the stock's multiple kept rising instead of mean-reverting. That RICH failed under the
  basis reading is a hypothesis about that reading's cost (the README: guides used all year move 0 classes here, as the guide's own
  midpoint is RICH too), never an input.
- Over three years only 19 of 52 cleared the hurdle (+37.6% to +73.0%) and 11 beat SPY: the 2015 pullback (drawdowns of 12%) gave part
  back.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 53 | +27.8% | +8.3% to +55.7% | 16 | 15 | +20.0% | 31 |
| FY12E $2.45 (2013-01-04 to 2013-01-25) | 4 | +55.4% | +53.4% to +55.7% | 4 | 4 | +33.2% | 0 |
| FY13E $3.35 (2013-02-01 to 2013-04-19) | 12 | +35.5% | +24.8% to +50.5% | 7 | 2 | +26.4% | 5 |
| FY13E $2.49 (2013-04-26 to 2013-12-31) | 37 | +24.8% | +8.3% to +39.6% | 5 | 9 | +17.2% | 26 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +55.4% | +53.4% to +55.7% | 4 | 4 | +33.2% | 0 |
| latest print Q4 2012 (2013-02-01 to 2013-04-19) | 12 | +35.5% | +24.8% to +50.5% | 7 | 2 | +26.4% | 5 |
| latest print Q1 2013 (2013-04-26 to 2013-08-02) | 15 | +28.1% | +23.3% to +34.2% | 3 | 2 | +21.5% | 11 |
| latest print Q2 2013 (2013-08-07 to 2013-11-01) | 13 | +20.6% | +18.6% to +39.6% | 2 | 7 | +15.4% | 6 |
| latest print Q3 2013 (2013-11-06 to 2013-12-31) | 9 | +11.1% | +8.3% to +13.9% | 0 | 0 | +10.3% | 9 |

- **The RICH calls of 2013 held on 31 of 53 dates**: +8.3% to +55.7% over two years, 16 over the hurdle (the 4 of January 2013 at +53-56%
  among them, all failed calls), 15 ahead of SPY; the 37 dates from 2013-04-26 on FY11's $2.49 (FY2012 excluded, the 2013 guide unused on the
  trusts' gains) returned +8.3% to +39.6% and held on 26; the 9 from the Q3 2013 print (+8.3% to +13.9%) all held.
- Over three years 1 of 53 cleared the hurdle (+16.8% to +52.8%) and 32 beat SPY; the worst drawdown inside two years was 19%.

Across 2010-2013: call held on 88 of 209 dates (CHEAP 20 of 20, FAIR 10 of 16, RICH 58 of 173); 103 of the 173 RICH dates cleared the
hurdle anyway. Scenario landing over two years: XBULL 116, BULL 67, BASE 26, BEAR 0.

What this batch does not show: one utility in a rising market for regulated utilities. The RICH calls rest mostly on the basis readings
(the decommissioning trusts' gains and the plants' own results read as recurring, so GAAP or the last full year stood) and on a window
median the 2008-2009 GAAP years pulled down; the README records each reading's size. That the stock rose through every RICH call of 2012
is a label, never an input: changing a reading would be a new method version and a full re-run, with the reason recorded.

## D 2014-2017 (208 dates, scored 2026-12-16)

The 2014-2017 batch was scored only after its build, validation outputs, README section and firewall result were committed and pushed
(be91535841, 73b16cae30, 57d1b28570, cbece53e92), and its models were built in a new session without opening the 2008-2013 outcomes,
SERIES.md or this file. Every date has its 2- and 3-year horizons (the last ends 2020-12-31). The `profile_drift` label (today "SPECIAL",
being acquired by NextEra in an all-stock deal) is the 2026 profile, first seen in the outcomes.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 51 | +11.5% | +3.6% to +23.0% | 0 | 22 | +1.2% | 29 |
| FY13E $2.49 (2014-01-10 to 2014-01-24) | 3 | +11.4% | +9.9% to +13.4% | 0 | 3 | +6.5% | 0 |
| FY14E $3.50 (2014-01-31 to 2014-12-26) | 48 | +11.6% | +3.6% to +23.0% | 0 | 19 | +1.1% | 29 |
| latest print Q3 2013 (2014-01-10 to 2014-01-24) | 3 | +11.4% | +9.9% to +13.4% | 0 | 3 | +6.5% | 0 |
| latest print Q4 2013 (2014-01-31 to 2014-04-25) | 13 | +10.8% | +4.0% to +14.4% | 0 | 3 | +0.1% | 10 |
| latest print Q1 2014 (2014-05-01 to 2014-07-25) | 13 | +13.0% | +5.6% to +21.0% | 0 | 7 | +1.1% | 6 |
| latest print Q2 2014 (2014-07-31 to 2014-10-24) | 13 | +15.7% | +9.8% to +23.0% | 0 | 8 | +3.8% | 5 |
| latest print Q3 2014 (2014-10-31 to 2014-12-26) | 9 | +8.6% | +3.6% to +11.2% | 0 | 1 | +0.0% | 8 |

- **The RICH calls of 2014 held on 29 of 51 dates**: +3.6% to +23.0% over two years, none over the hurdle, 22 ahead of SPY (the misses: the
  five of January-February and 2014-03-07, and 16 of June-October 2014).
- Over three years none of the 51 cleared the hurdle (+12.0% to +28.1%) and none beat SPY; drawdowns inside two years reached 19%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +18.2% | +2.4% to +38.7% | 3 | 11 | +7.1% | 41 |
| FY14E $3.50 (2015-01-02 to 2015-02-06) | 6 | +4.9% | +2.4% to +6.0% | 0 | 0 | -4.0% | 6 |
| FY15E $3.43 (2015-02-10 to 2015-05-01) | 12 | +16.0% | +2.7% to +18.5% | 0 | 1 | +4.1% | 11 |
| FY15E $3.67 (2015-05-05 to 2015-12-31) | 35 | +21.8% | +10.5% to +38.7% | 3 | 10 | +10.2% | 24 |
| latest print Q3 2014 (2015-01-02 to 2015-02-06) | 6 | +4.9% | +2.4% to +6.0% | 0 | 0 | -4.0% | 6 |
| latest print Q4 2014 (2015-02-10 to 2015-05-01) | 12 | +16.0% | +2.7% to +18.5% | 0 | 1 | +4.1% | 11 |
| latest print Q1 2015 (2015-05-05 to 2015-07-31) | 13 | +20.1% | +15.2% to +28.5% | 0 | 7 | +10.2% | 6 |
| latest print Q2 2015 (2015-08-06 to 2015-10-30) | 13 | +18.9% | +10.5% to +26.4% | 0 | 0 | +7.7% | 13 |
| latest print Q3 2015 (2015-11-03 to 2015-12-31) | 9 | +28.5% | +22.2% to +38.7% | 3 | 3 | +15.4% | 5 |

- **The RICH calls of 2015 held on 41 of 53 dates**: +2.4% to +38.7%, 3 over the hurdle (2015-12-04 to 2015-12-18, at the year's
  lowest prices) and 11 ahead of SPY.
- Over three years none cleared the hurdle (-0.2% to +31.6%) and none beat SPY.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +4.0% | -6.3% to +20.6% | 0 | 0 | +1.0% | 52 |
| FY15E $3.67 (2016-01-08 to 2016-01-29) | 4 | +18.7% | +12.1% to +20.6% | 0 | 0 | +12.6% | 4 |
| FY16E $3.80 (2016-02-02 to 2016-07-29) | 26 | -1.2% | -6.3% to +17.6% | 0 | 0 | +6.2% | 26 |
| FY16E $3.44 (2016-08-04 to 2016-12-30) | 22 | +6.0% | +0.1% to +12.2% | 0 | 0 | -2.8% | 22 |
| latest print Q3 2015 (2016-01-08 to 2016-01-29) | 4 | +18.7% | +12.1% to +20.6% | 0 | 0 | +12.6% | 4 |
| latest print Q4 2015 (2016-02-02 to 2016-04-29) | 13 | +4.2% | -4.3% to +17.6% | 0 | 0 | +8.4% | 13 |
| latest print Q1 2016 (2016-05-05 to 2016-07-29) | 13 | -2.1% | -6.3% to -0.6% | 0 | 0 | +1.0% | 13 |
| latest print Q2 2016 (2016-08-04 to 2016-10-28) | 13 | +4.0% | +0.1% to +9.5% | 0 | 0 | -2.1% | 13 |
| latest print Q3 2016 (2016-11-01 to 2016-12-30) | 9 | +8.5% | +2.8% to +12.2% | 0 | 0 | -3.4% | 9 |

- **The RICH calls of 2016 held on all 52 dates**: -6.3% to +20.6% over two years, none over the hurdle or ahead of SPY (excess -43pp
  to -5pp); the FY16E $3.80 dates of February-July (on the guide's midpoint) and the FY15 $3.44 dates of August-December (the guide
  unused) did alike.
- Over three years none cleared the hurdle (+7.9% to +29.9%) or beat SPY; drawdowns inside two years reached 27%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 35 | +6.5% | -0.9% to +15.3% | 0 | 0 | -6.3% | 35 |
| class CHEAP, legacy tier WATCHLIST (2017-02-02 to 2017-02-02) | 1 | +7.9% | +7.9% to +7.9% | 0 | 0 | -2.2% | 0 |
| class FAIR, legacy tier WATCHLIST (2017-02-10 to 2017-07-28) | 16 | +8.0% | +4.9% to +11.6% | 0 | 0 | -7.9% | 4 |
| FY16E $3.44 (2017-01-06 to 2017-01-27) | 4 | +1.3% | -0.9% to +2.2% | 0 | 0 | -7.0% | 4 |
| FY17E $3.65 (2017-02-02 to 2017-04-28) | 13 | +7.6% | +4.9% to +8.7% | 0 | 0 | -8.5% | 4 |
| FY17E $3.80 (2017-05-05 to 2017-12-29) | 35 | +7.4% | -0.3% to +15.3% | 0 | 0 | -6.0% | 31 |
| latest print Q3 2016 (2017-01-06 to 2017-01-27) | 4 | +1.3% | -0.9% to +2.2% | 0 | 0 | -7.0% | 4 |
| latest print Q4 2016 (2017-02-02 to 2017-04-28) | 13 | +7.6% | +4.9% to +8.7% | 0 | 0 | -8.5% | 4 |
| latest print Q1 2017 (2017-05-05 to 2017-07-28) | 13 | +6.3% | -0.3% to +11.6% | 0 | 0 | -8.0% | 9 |
| latest print Q2 2017 (2017-08-03 to 2017-10-27) | 13 | +7.4% | +3.2% to +15.3% | 0 | 0 | -5.7% | 13 |
| latest print Q3 2017 (2017-10-31 to 2017-12-29) | 9 | +9.3% | +3.5% to +11.1% | 0 | 0 | -6.6% | 9 |

- **The RICH calls of 2017 held on all 35 dates** (-0.9% to +15.3%, none over the hurdle or ahead of SPY).
- **The FAIR and CHEAP calls held on 4 of 17**: CHEAP on 2017-02-02 (+7.9%, behind SPY by 15pp) and FAIR on 16 (+4.9% to +11.6%, 12 more
  than 15pp behind SPY). Every one of these rests on BASE carrying Questar's acquired revenue (Q4 2016 +20.6%, Q1 2017 +15.8%); with BASE at
  0% on those quarters all 17 are RICH (the README's sensitivity), which would have held. That an acquisition's revenue in the frozen BASE
  rule lifted the class here is a hypothesis about that rule, never an input (pro forma figures stay unused).
- Over three years none cleared the hurdle (-3.0% to +33.6%) and one beat SPY; drawdowns inside two years reached 27%.

Across 2014-2017: the RICH calls held on 157 of 191 dates; the 17 FAIR and CHEAP calls of 2017 on 4. No date cleared the 15%/yr hurdle
over three years, and 3 of 208 did over two. Where the stock beat SPY over two years (2014-2015, 33 dates) the RICH call missed, 31 of them
with the stock's own return under the hurdle. These are labels: none of them feeds the fact sheet, the builder or a rule.

## D 2018-2021 (209 dates, scored 2026-12-16)

The 2018-2021 batch was scored only after its set-up, build, validation outputs, README section and firewall result were committed and
pushed (5e73ae70de, 70de92ed85, 5aa42dad58, 6d0fe0edd7), and its models were built in a new session without opening the 2008-2017 outcomes,
SERIES.md or this file. Every date has its 2- and 3-year horizons (the last ends 2024-12-31). The `profile_drift` label (today "SPECIAL",
being acquired by NextEra in an all-stock deal) is the 2026 profile, first seen in the outcomes. Total returns include the dividends, cut
by a third for 2021 (no factor: every price is as traded).

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-03-16) | 11 | +21.4% | +7.3% to +27.6% | 0 | 6 | +3.9% | 5 |
| class FAIR, legacy tier WATCHLIST (2018-03-23 to 2018-04-20) | 4 | +22.7% | -1.2% to +32.0% | 0 | 4 | +19.5% | 1 |
| class CHEAP, legacy tier WATCHLIST (2018-04-13 to 2018-12-14) | 3 | +10.1% | +6.1% to +35.5% | 1 | 1 | +6.3% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2018-04-27 to 2018-12-28) | 27 | +20.5% | +9.0% to +35.2% | 1 | 10 | +12.6% | 10 |
| class CHEAP, legacy tier BUY (2018-05-04 to 2018-06-15) | 7 | +37.4% | +26.5% to +49.6% | 6 | 7 | +23.9% | 7 |
| FY17E $3.80 (2018-01-05 to 2018-01-26) | 4 | +20.5% | +15.5% to +21.4% | 0 | 1 | +3.3% | 3 |
| FY18E $4.03 (2018-01-30 to 2018-04-20) | 12 | +24.1% | -1.2% to +35.5% | 1 | 10 | +12.5% | 4 |
| FY18E $4.72 (2018-04-27 to 2018-12-28) | 36 | +22.7% | +6.1% to +49.6% | 7 | 17 | +13.0% | 17 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | +20.5% | +15.5% to +21.4% | 0 | 1 | +3.3% | 3 |
| latest print Q4 2017 (2018-01-30 to 2018-04-20) | 12 | +24.1% | -1.2% to +35.5% | 1 | 10 | +12.5% | 4 |
| latest print Q1 2018 (2018-04-27 to 2018-07-27) | 14 | +33.5% | +15.4% to +49.6% | 7 | 11 | +20.7% | 11 |
| latest print Q2 2018 (2018-08-02 to 2018-10-26) | 13 | +20.5% | +19.7% to +25.7% | 0 | 5 | +12.8% | 5 |
| latest print Q3 2018 (2018-11-02 to 2018-12-28) | 9 | +15.2% | +6.1% to +27.3% | 0 | 1 | +9.3% | 1 |

- **The CHEAP calls of 2018 held on 18 of 37**: all 7 BUY dates of May-June 2018 (+26.5% to +49.6% over two years, 6 over the hurdle, all
  ahead of SPY), 10 of the 27 ACCUMULATE dates and 1 of 3 WATCHLIST; the 19 misses (2018-07-06 to 2018-12-28) returned +6.1% to +26.9%,
  under the hurdle and behind SPY. Every one rests on FY17's GAAP $4.72 with its tax remeasurement benefit standing once the 2018 guide was unused
  (the README: the guides used all year or operating EPS throughout move most of them).
- **The RICH calls held on 5 of 11** (+7.3% to +27.6%; the misses beat SPY), **the FAIR calls on 1 of 4**.
- Over three years none of the 52 cleared the hurdle (+7.6% to +38.3%) and none beat SPY; drawdowns inside two years reached 34%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2019-01-04 to 2019-01-25) | 4 | +15.2% | +12.2% to +16.7% | 0 | 0 | +14.7% | 0 |
| class RICH, legacy tier WATCHLIST (2019-02-01 to 2019-02-01) | 1 | +12.4% | +12.4% to +12.4% | 0 | 0 | +11.4% | 1 |
| class RICH, legacy tier AVOID (2019-02-08 to 2019-07-26) | 25 | +8.0% | +1.8% to +15.7% | 0 | 0 | +1.8% | 25 |
| class FAIR, legacy tier ACCUMULATE (2019-08-01 to 2019-09-13) | 7 | +10.3% | +5.4% to +12.6% | 0 | 0 | +0.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2019-09-20 to 2019-12-27) | 15 | -0.9% | -4.8% to +2.3% | 0 | 0 | -7.2% | 0 |
| FY18E $4.72 (2019-01-04 to 2019-01-25) | 4 | +15.2% | +12.2% to +16.7% | 0 | 0 | +14.7% | 0 |
| FY19E $4.22 (2019-02-01 to 2019-04-26) | 13 | +7.8% | +1.8% to +14.4% | 0 | 0 | +2.8% | 13 |
| FY19E $3.74 (2019-05-03 to 2019-12-27) | 35 | +5.4% | -4.8% to +15.7% | 0 | 0 | -1.2% | 13 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | +15.2% | +12.2% to +16.7% | 0 | 0 | +14.7% | 0 |
| latest print Q4 2018 (2019-02-01 to 2019-04-26) | 13 | +7.8% | +1.8% to +14.4% | 0 | 0 | +2.8% | 13 |
| latest print Q1 2019 (2019-05-03 to 2019-07-26) | 13 | +8.6% | +3.7% to +15.7% | 0 | 0 | +0.9% | 13 |
| latest print Q2 2019 (2019-08-01 to 2019-10-25) | 13 | +5.4% | -4.8% to +12.6% | 0 | 0 | -2.4% | 0 |
| latest print Q3 2019 (2019-11-01 to 2019-12-27) | 9 | +0.0% | -3.5% to +2.3% | 0 | 0 | -8.2% | 0 |

- **The RICH calls of 2019 held on all 26** (+1.8% to +15.7%, none over the hurdle or ahead of SPY).
- **The FAIR calls held on none of 22** (2019-08-01 to 2019-12-27: -4.8% to +12.6%, every one more than 15pp behind SPY) and **the CHEAP calls
  on none of 4** (January 2019, on FY17's $4.72: +12.2% to +16.7%, behind SPY). The 22 FAIR dates rest on BASE carrying SCANA's acquired
  revenue (Q2 2019 +28.6%, Q3 2019 +23.7%, Q4 2019 +33.1% against year-ago quarters without it); with BASE at 0% on the SCANA quarters 24
  FAIR and 9 CHEAP calls turn RICH (the README's sensitivity), which would have held. As with Questar in 2017, that an acquisition's revenue
  in the frozen BASE rule lifted the class is a hypothesis about that rule, never an input (pro forma figures stay unused).
- Over three years none cleared the hurdle (-17.5% to +28.4%) or beat SPY.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2020-01-03 to 2020-07-10) | 3 | +4.5% | +3.1% to +15.3% | 0 | 0 | -7.8% | 1 |
| class RICH, legacy tier WATCHLIST (2020-01-17 to 2020-02-07) | 4 | +1.3% | -0.4% to +1.6% | 0 | 0 | -10.0% | 4 |
| class CHEAP, legacy tier BUY (2020-02-12 to 2020-05-01) | 11 | +15.3% | -0.9% to +32.3% | 1 | 0 | -1.9% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2020-02-21 to 2020-02-21) | 1 | -4.8% | -4.8% to -4.8% | 0 | 0 | -14.7% | 0 |
| class RICH, legacy tier AVOID (2020-05-06 to 2020-12-31) | 34 | +4.6% | -21.3% to +15.8% | 0 | 0 | -0.4% | 34 |
| FY19E $3.74 (2020-01-03 to 2020-02-07) | 6 | +1.6% | -0.4% to +4.5% | 0 | 0 | -9.8% | 4 |
| FY20E $4.42 (2020-02-12 to 2020-05-01) | 12 | +15.3% | -4.8% to +32.3% | 1 | 0 | -1.9% | 1 |
| FY20E $3.74 (2020-05-06 to 2020-12-31) | 35 | +4.6% | -21.3% to +15.8% | 0 | 0 | -0.4% | 35 |
| latest print Q3 2019 (2020-01-03 to 2020-02-07) | 6 | +1.6% | -0.4% to +4.5% | 0 | 0 | -9.8% | 4 |
| latest print Q4 2019 (2020-02-12 to 2020-05-01) | 12 | +15.3% | -4.8% to +32.3% | 1 | 0 | -1.9% | 1 |
| latest print Q1 2020 (2020-05-06 to 2020-07-24) | 12 | +6.9% | -3.5% to +15.4% | 0 | 0 | -2.0% | 12 |
| latest print Q2 2020 (2020-07-31 to 2020-10-30) | 14 | +9.1% | -15.0% to +15.8% | 0 | 0 | -0.1% | 14 |
| latest print Q3 2020 (2020-11-06 to 2020-12-31) | 9 | -15.3% | -21.3% to -11.1% | 0 | 0 | +1.8% | 9 |

- **The RICH calls of 2020 held on all 38** (-21.3% to +15.8%), the 34 of May-December on FY18's $3.74 standing once the 2020 guide was
  unused and FY2019 excluded.
- **The CHEAP calls held on 1 of 12** (2020-02-12 to 2020-05-01, on FY20E $4.425 and the March 2020 lows: -4.8% to +32.3%, one over the
  hurdle, none ahead of SPY), **the FAIR calls on 1 of 3**.
- Over three years none cleared the hurdle (-41.6% to -4.8%) or beat SPY; drawdowns inside two years reached 34%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | -24.5% | -41.4% to -5.5% | 0 | 0 | -15.3% | 52 |
| FY20E $3.74 (2021-01-08 to 2021-02-05) | 5 | -7.2% | -11.3% to -5.5% | 0 | 0 | +4.2% | 5 |
| FY21E $3.85 (2021-02-12 to 2021-04-30) | 12 | -17.3% | -22.1% to -9.0% | 0 | 0 | -1.4% | 12 |
| FY21E $3.19 (2021-05-05 to 2021-12-31) | 35 | -29.1% | -41.4% to -20.8% | 0 | 0 | -23.2% | 35 |
| latest print Q3 2020 (2021-01-08 to 2021-02-05) | 5 | -7.2% | -11.3% to -5.5% | 0 | 0 | +4.2% | 5 |
| latest print Q4 2020 (2021-02-12 to 2021-04-30) | 12 | -17.3% | -22.1% to -9.0% | 0 | 0 | -1.4% | 12 |
| latest print Q1 2021 (2021-05-05 to 2021-07-30) | 13 | -23.9% | -28.0% to -20.8% | 0 | 0 | -13.8% | 13 |
| latest print Q2 2021 (2021-08-06 to 2021-10-29) | 13 | -32.1% | -41.4% to -27.4% | 0 | 0 | -24.0% | 13 |
| latest print Q3 2021 (2021-11-05 to 2021-12-31) | 9 | -30.4% | -36.1% to -28.8% | 0 | 0 | -29.7% | 9 |

- **The RICH calls of 2021 held on all 52**: -41.4% to -5.5% over two years, every one behind SPY by 13pp or more. They hold under every
  tested encoding (FY2020 kept at its $1.82 or excluded with FY18's $3.19 standing, the README), so the batch's deciding call moved no
  outcome.
- Over three years none cleared the hurdle (-30.6% to -8.4%) or beat SPY; drawdowns inside two years reached 55%.

Across 2018-2021: the RICH calls held on 121 of 127 dates, the CHEAP calls on 19 of 53 (all of May-June 2018's BUY dates among them), the
FAIR calls on 2 of 29. No date cleared the 15%/yr hurdle over three years, and 9 of 209 did over two. Where the stock beat SPY over two years
(28 dates, all to 2018-11-02) the CHEAP calls of 2018 held and the RICH calls of January-March 2018 and three of the four
FAIR calls missed. These are labels: none of
them feeds the fact sheet, the builder or a rule.

## D 2022-2026 (258 dates, scored 2026-12-16)

The 2022-2026 batch was scored only after its set-up, build, validation outputs, README section and firewall result were committed and
pushed (ceed13024f, 1895872198, b571ab6363, 4253002901, 8706dc8c6c), and its models were built in a new session without opening the
2008-2021 outcomes, SERIES.md or this file. The outcomes run to 2026-12-16, so only the 154 dates to 2024-12-13 have a 2-year horizon, the
104 from 2024-12-20 to 2026-12-11 are left out of the tables (1-year and 6-month lines below), and only the 102 dates to 2023-12-15 have a
3-year one. The `profile_drift` label (today "SPECIAL", being acquired by NextEra in an all-stock deal, reviewed 2026-09-22) is the 2026
profile, first seen in the outcomes; the merger was agreed on 2026-05-15 and is in the models as text only from the 8-K of 2026-05-18.
Total returns include the $2.67 a year dividends (no factor: every price is as traded). The 2-year hurdle is +32.2%.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-09-23) | 36 | -30.8% | -38.8% to -18.7% | 0 | 0 | -40.8% | 36 |
| class RICH, legacy tier WATCHLIST (2022-02-11 to 2022-02-18) | 2 | -35.3% | -36.7% to -35.3% | 0 | 0 | -36.8% | 2 |
| class FAIR, legacy tier WATCHLIST (2022-09-30 to 2022-10-28) | 2 | -5.7% | -8.6% to -5.7% | 0 | 0 | -27.0% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-10-07 to 2022-10-21) | 3 | -3.0% | -3.2% to -0.2% | 0 | 0 | -23.0% | 0 |
| class CHEAP, legacy tier BUY (2022-11-04 to 2022-12-30) | 9 | +3.0% | -6.2% to +6.6% | 0 | 0 | -14.2% | 0 |
| FY21E $3.19 (2022-01-07 to 2022-02-04) | 5 | -35.9% | -36.4% to -32.2% | 0 | 0 | -35.8% | 5 |
| FY22E $4.10 (2022-02-11 to 2022-04-29) | 12 | -35.6% | -38.8% to -30.8% | 0 | 0 | -40.3% | 12 |
| FY22E $3.19 (2022-05-06 to 2022-12-30) | 35 | -25.2% | -34.3% to +6.6% | 0 | 0 | -38.5% | 21 |
| latest print Q3 2021 (2022-01-07 to 2022-02-04) | 5 | -35.9% | -36.4% to -32.2% | 0 | 0 | -35.8% | 5 |
| latest print Q4 2021 (2022-02-11 to 2022-04-29) | 12 | -35.6% | -38.8% to -30.8% | 0 | 0 | -40.3% | 12 |
| latest print Q1 2022 (2022-05-06 to 2022-08-05) | 14 | -28.8% | -34.3% to -25.4% | 0 | 0 | -40.9% | 14 |
| latest print Q2 2022 (2022-08-09 to 2022-10-28) | 12 | -18.7% | -28.0% to -0.2% | 0 | 0 | -36.9% | 7 |
| latest print Q3 2022 (2022-11-04 to 2022-12-30) | 9 | +3.0% | -6.2% to +6.6% | 0 | 0 | -14.2% | 0 |

- **The RICH calls of 2022 held on all 38** (-38.8% to -18.7% over two years, every one behind SPY), on FY18's and FY21's $3.19 and the FY22E
  $4.10 guide; **the FAIR calls of October 2022 missed on all 5** (-8.6% to -0.2%, 35pp or more behind SPY) and **the CHEAP calls of
  November-December 2022 missed on all 9** (-6.2% to +6.6%, none over the hurdle or ahead of SPY).
- Over three years none of the 52 cleared the hurdle (-34.7% to +17.4%) or beat SPY; drawdowns inside two years reached 55%.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-29) | 50 | +18.4% | -6.5% to +66.9% | 20 | 3 | +6.3% | 20 |
| class CHEAP, legacy tier ACCUMULATE (2023-08-11 to 2023-12-15) | 2 | +34.8% | +34.5% to +34.8% | 2 | 0 | +18.0% | 2 |
| FY22E $3.19 (2023-01-06 to 2023-02-03) | 5 | -2.9% | -6.5% to +2.3% | 0 | 0 | -15.2% | 0 |
| FY23E $3.19 (2023-02-09 to 2023-12-29) | 47 | +23.6% | -0.5% to +66.9% | 22 | 3 | +10.2% | 22 |
| latest print Q3 2022 (2023-01-06 to 2023-02-03) | 5 | -2.9% | -6.5% to +2.3% | 0 | 0 | -15.2% | 0 |
| latest print Q4 2022 (2023-02-09 to 2023-04-28) | 12 | +7.9% | -0.5% to +16.3% | 0 | 0 | -4.2% | 0 |
| latest print Q1 2023 (2023-05-05 to 2023-07-28) | 13 | +18.1% | +5.8% to +24.6% | 0 | 0 | +5.3% | 0 |
| latest print Q2 2023 (2023-08-04 to 2023-10-27) | 13 | +36.0% | +34.3% to +66.9% | 13 | 3 | +18.4% | 13 |
| latest print Q3 2023 (2023-11-03 to 2023-12-29) | 9 | +40.3% | +33.7% to +47.3% | 9 | 0 | +22.1% | 9 |

- **The CHEAP calls of 2023 (all 52, every one resting on FY2022's exclusion with FY21's $3.19 standing) held on 22**: the 22 from the Q2 2023
  print on (2023-08-04 to 2023-12-29: +33.7% to +66.9%, all over the hurdle, 3 ahead of SPY); the 30 before it (2023-01-06 to 2023-07-28:
  -6.5% to +24.6%) missed, under the hurdle and behind SPY.
- Over three years 17 of the 50 with one cleared the hurdle (+6.5% to +83.1%) and none beat SPY.

## 2024 (50 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2024-01-05 to 2024-01-05) | 1 | +30.6% | +30.6% to +30.6% | 0 | 0 | +17.2% | 0 |
| class CHEAP, legacy tier BUY (2024-01-12 to 2024-02-16) | 6 | +46.7% | +34.7% to +56.7% | 6 | 3 | +26.8% | 6 |
| class RICH, legacy tier AVOID (2024-02-23 to 2024-12-13) | 42 | +33.5% | +14.5% to +52.9% | 24 | 19 | +15.1% | 14 |
| class CHEAP, legacy tier WATCHLIST (2024-03-01 to 2024-03-01) | 1 | +52.9% | +52.9% to +52.9% | 1 | 1 | +30.5% | 1 |
| FY23E $3.19 (2024-01-05 to 2024-02-16) | 7 | +44.0% | +30.6% to +56.7% | 6 | 3 | +26.8% | 6 |
| FY24E $2.48 (2024-02-23 to 2024-12-13) | 34 | +28.0% | +14.5% to +52.9% | 16 | 13 | +13.1% | 14 |
| FY24E $2.75 (2024-03-01 to 2024-04-26) | 9 | +40.2% | +33.9% to +52.9% | 9 | 7 | +21.8% | 1 |
| latest print Q3 2023 (2024-01-05 to 2024-02-16) | 7 | +44.0% | +30.6% to +56.7% | 6 | 3 | +26.8% | 6 |
| latest print Q4 2023 (2024-02-23 to 2024-04-26) | 10 | +42.2% | +33.9% to +52.9% | 10 | 8 | +21.9% | 1 |
| latest print Q1 2024 (2024-05-03 to 2024-07-26) | 13 | +45.1% | +25.4% to +52.9% | 11 | 7 | +18.6% | 2 |
| latest print Q2 2024 (2024-08-02 to 2024-10-25) | 13 | +19.8% | +14.5% to +33.5% | 3 | 0 | +11.2% | 10 |
| latest print Q3 2024 (2024-11-01 to 2024-12-13) | 7 | +26.7% | +22.0% to +32.9% | 1 | 5 | +10.7% | 2 |

- **The CHEAP calls of January-March 2024 held on 7 of 8** (+30.6% to +56.7%; the ACCUMULATE date of 2024-01-05 missed at +30.6%), the last
  of them the single FY24E $2.745 date of 2024-03-01 (+52.9%, ahead of SPY).
- **The RICH calls of 2024 held on 14 of 42** (2024-02-23 to 2024-12-13: +14.5% to +52.9%; 24 cleared the hurdle and 19 beat SPY). The 28 misses
  include the eight RICH dates of the FY24E $2.745 guide (March-April 2024), 2024-02-23 and 11 of the 13 dates of May-July 2024 on FY23's
  $2.48 (the guide unused from the Q1 release and the trusts' marks read as recurring: the README's largest calls, 64 and 83 classes).

**2025 and 2026 (104 dates, no 2-year horizon yet).** Over one year, the 11 CHEAP dates of February-April 2025 (FY25E $3.40) returned +13.8%
to +26.9% (median +20.5%, 5 ahead of SPY), the 39 RICH dates of 2025 with a 1-year horizon +4.0% to +31.1% (median +16.1%, 17 ahead of SPY);
over six months the 8 RICH dates of January-February 2026 returned +4.3% to +22.1%, the 16 CHEAP dates from 2026-02-24 to 2026-06-12 -4.2% to
+13.0%. These are partial labels; the 2-year calls are not scored.

Across 2022-2024 (154 dates with a 2-year horizon): the RICH calls held on 52 of 80, the CHEAP calls on 29 of 69, the FAIR calls on 0 of 5.
No date beat SPY over three years. The CHEAP calls of 2023 that held all came after the Q2 2023 print; the RICH calls of 2022 held throughout.
These are labels: none of them feeds the fact sheet, the builder or a rule.
