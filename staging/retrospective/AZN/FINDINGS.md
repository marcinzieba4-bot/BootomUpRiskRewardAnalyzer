# AZN retrospective findings (hindsight)

Patterns seen in `outcome.json` for the AZN weekly dates: 105 from 2008-01-04 to 2009-12-31, all AstraZeneca PLC (NYSE: AZN). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's. The batch was scored
only after its point-in-time build, validation, README section and firewall result were committed and pushed (1c08842216, f12c1c4e90,
f16832fc73), on 2026-12-22. Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is
+32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). The tables come from
`retro/generators/azn/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +23.2% | +6.1% to +56.6% | 10 | 45 | +6.9% | 48 |
| FY07E $3.85 (2008-01-04 to 2008-01-25) | 4 | +23.4% | +13.7% to +24.6% | 0 | 4 | -1.9% | 4 |
| FY08E $3.73 (2008-02-01 to 2008-12-26) | 48 | +23.2% | +6.1% to +56.6% | 10 | 41 | +8.0% | 44 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | +23.4% | +13.7% to +24.6% | 0 | 4 | -1.9% | 4 |
| latest print Q4 2007 (2008-02-01 to 2008-04-18) | 12 | +25.7% | +17.1% to +34.7% | 3 | 12 | +12.1% | 12 |
| latest print Q1 2008 (2008-04-25 to 2008-07-25) | 14 | +16.1% | +6.1% to +21.4% | 0 | 14 | +6.4% | 14 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | +22.9% | +12.4% to +55.5% | 3 | 13 | +0.3% | 13 |
| latest print Q3 2008 (2008-10-31 to 2008-12-26) | 9 | +29.4% | +25.8% to +56.6% | 4 | 2 | +20.5% | 5 |

Over three years 1 of the 52 dates cleared the hurdle and 42 beat SPY (range -1.2% to +52.8%). The deepest fall within two years was -27.3%
to -39.3%, to the low of March 2009.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +21.4% | +5.2% to +75.1% | 20 | 3 | +10.9% | 22 |
| FY08E $3.73 (2009-01-02 to 2009-01-23) | 4 | +29.9% | +24.0% to +32.5% | 1 | 0 | +18.4% | 1 |
| FY09E $4.2 (2009-01-30 to 2009-12-31) | 49 | +21.1% | +5.2% to +75.1% | 19 | 3 | +10.5% | 21 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +29.9% | +24.0% to +32.5% | 1 | 0 | +18.4% | 1 |
| latest print Q4 2008 (2009-01-30 to 2009-04-24) | 13 | +54.6% | +36.9% to +75.1% | 13 | 0 | +38.0% | 13 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +28.4% | +14.7% to +55.5% | 6 | 1 | +15.2% | 6 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +10.5% | +6.0% to +18.8% | 0 | 2 | +7.1% | 2 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +11.9% | +5.2% to +21.1% | 0 | 0 | +4.5% | 0 |

Over three years 7 of the 53 dates cleared the hurdle and none beat SPY (range +12.4% to +69.1%). The deepest fall within two years was
-18.8% to -27.3%.

## What the labels say

- **CHEAP made money on every date but seldom earned the hurdle.** The two-year total return was positive on all 105 dates (+5.2% to
  +75.1%), and 30 of 105 cleared +32.2%.
- **The call held on 70 of 105 dates for two different reasons.** In 2008 it held on 48 of 52 mostly by beating a falling SPY (45 dates;
  10 cleared the hurdle). In 2009 it held on 22 of 53 mostly by clearing the hurdle (20); SPY's rebound beat AZN on 50.
- **The price paid mattered more than the class.** The class never changed, so it separates nothing. All 13 dates between the Q4 2008 and
  Q1 2009 prints (7.3-9.2x the standing EPS) cleared the hurdle; none of the 23 from the Q2 2009 print on did.
- **The multiple did not return to its history.** Every date landed in the BEAR scenario band after two years. The window's median of
  17-22x comes from 1999-2004, and the CHEAP class rests on it. A hypothesis for the live model, to be tested on other tickers: a ten-year
  P/E window that opens on a peak in the sector's multiple overstates the upside of its scenarios.
- **Limits.** One ticker, two years, overlapping horizons and one class: these are far fewer than 105 independent observations.

# 2010-2013 (hindsight)

209 dates from 2010-01-08 to 2013-12-31, scored only after the point-in-time build, validation, controls, scans, firewall result and README
part were committed and pushed (ee125eb4ab, 2eb9baa7a5, 7af515edf0), on 2026-12-22. The same rules apply: **labels and hypotheses, never inputs.** The tables
come from `retro/generators/azn/findings_tables.py 2010,2011,2012,2013`. RICH holds when the two-year return misses the hurdle and SPY.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +8.0% | -2.2% to +19.6% | 0 | 0 | -1.5% | 0 |
| FY09E $4.2 (2010-01-08 to 2010-01-22) | 3 | +7.5% | +6.1% to +11.3% | 0 | 0 | -2.5% | 0 |
| FY10E $5.19 (2010-01-29 to 2010-12-31) | 49 | +8.0% | -2.2% to +19.6% | 0 | 0 | -1.5% | 0 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +7.5% | +6.1% to +11.3% | 0 | 0 | -2.5% | 0 |
| latest print Q4 2009 (2010-01-29 to 2010-04-23) | 13 | +14.0% | +9.5% to +18.2% | 0 | 0 | +6.0% | 0 |
| latest print Q1 2010 (2010-04-30 to 2010-07-23) | 13 | +7.1% | +3.0% to +19.6% | 0 | 0 | +1.8% | 0 |
| latest print Q2 2010 (2010-07-30 to 2010-10-22) | 13 | +2.0% | -2.2% to +5.1% | 0 | 0 | -12.4% | 0 |
| latest print Q3 2010 (2010-10-29 to 2010-12-31) | 10 | +10.6% | +3.0% to +15.2% | 0 | 0 | -5.1% | 0 |

Over three years none of the 52 dates cleared the hurdle or beat SPY (range +10.8% to +46.9%). The deepest fall within two years was -23.5%
to -25.2%.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | +15.9% | +3.8% to +43.3% | 7 | 0 | -1.2% | 7 |
| FY10E $5.19 (2011-01-07 to 2011-01-21) | 3 | +14.3% | +13.4% to +14.3% | 0 | 0 | -3.6% | 0 |
| FY11E $5.57 (2011-01-28 to 2011-12-30) | 49 | +16.3% | +3.8% to +43.3% | 7 | 0 | -0.4% | 7 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +14.3% | +13.4% to +14.3% | 0 | 0 | -3.6% | 0 |
| latest print Q4 2010 (2011-01-28 to 2011-04-21) | 13 | +12.6% | +3.8% to +19.7% | 0 | 0 | -4.6% | 0 |
| latest print Q1 2011 (2011-04-29 to 2011-07-22) | 13 | +11.3% | +6.0% to +15.9% | 0 | 0 | -5.2% | 0 |
| latest print Q2 2011 (2011-07-29 to 2011-10-21) | 13 | +23.7% | +15.7% to +33.6% | 1 | 0 | +7.8% | 1 |
| latest print Q3 2011 (2011-10-28 to 2011-12-30) | 10 | +38.7% | +20.0% to +43.3% | 6 | 0 | +9.6% | 6 |

Over three years 44 of the 52 dates cleared the hurdle and 42 beat SPY (range +42.4% to +93.1%). The deepest fall within two years was
-17.6% to -23.6%.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +63.4% | +37.4% to +107.1% | 52 | 50 | +34.5% | 52 |
| FY11E $5.57 (2012-01-06 to 2012-01-27) | 4 | +45.5% | +37.4% to +46.4% | 4 | 2 | +8.4% | 4 |
| FY12E $7.3 (2012-02-03 to 2012-12-28) | 48 | +66.3% | +44.0% to +107.1% | 48 | 48 | +36.7% | 48 |
| latest print Q3 2011 (2012-01-06 to 2012-01-27) | 4 | +45.5% | +37.4% to +46.4% | 4 | 2 | +8.4% | 4 |
| latest print Q4 2011 (2012-02-03 to 2012-04-20) | 12 | +57.4% | +44.0% to +63.4% | 12 | 12 | +20.2% | 12 |
| latest print Q1 2012 (2012-04-27 to 2012-07-20) | 13 | +88.9% | +70.5% to +107.1% | 13 | 13 | +34.5% | 13 |
| latest print Q2 2012 (2012-07-27 to 2012-10-19) | 13 | +62.2% | +55.2% to +74.4% | 13 | 13 | +37.3% | 13 |
| latest print Q3 2012 (2012-10-26 to 2012-12-28) | 10 | +67.8% | +62.5% to +76.9% | 10 | 10 | +47.9% | 10 |

Over three years 50 of the 52 dates cleared the hurdle and 47 beat SPY (range +47.4% to +88.8%). The deepest fall within two years was
-10.9% to -17.6%.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-02-22) | 5 | +57.8% | +52.5% to +64.2% | 5 | 5 | +45.3% | 5 |
| class RICH, legacy tier BUY (2013-02-01 to 2013-07-05) | 9 | +52.1% | +47.5% to +59.3% | 9 | 9 | +47.0% | 0 |
| class FAIR, legacy tier BUY (2013-02-15 to 2013-03-08) | 3 | +61.3% | +57.4% to +63.9% | 3 | 3 | +56.5% | 0 |
| class RICH, legacy tier ACCUMULATE (2013-04-12 to 2013-11-15) | 29 | +41.2% | +28.0% to +50.2% | 26 | 29 | +38.2% | 0 |
| class RICH, legacy tier WATCHLIST (2013-11-22 to 2013-12-31) | 7 | +25.8% | +22.1% to +31.8% | 0 | 7 | +17.7% | 0 |
| FY12E $7.3 (2013-01-04 to 2013-01-25) | 4 | +57.8% | +52.5% to +58.5% | 4 | 4 | +45.3% | 4 |
| FY13E $4.98 (2013-02-01 to 2013-12-31) | 49 | +43.0% | +22.1% to +64.2% | 39 | 49 | +38.7% | 1 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +57.8% | +52.5% to +58.5% | 4 | 4 | +45.3% | 4 |
| latest print Q4 2012 (2013-02-01 to 2013-04-19) | 12 | +57.4% | +47.1% to +64.2% | 12 | 12 | +50.4% | 1 |
| latest print Q1 2013 (2013-04-26 to 2013-07-26) | 14 | +45.3% | +40.3% to +52.1% | 14 | 14 | +39.8% | 0 |
| latest print Q2 2013 (2013-08-02 to 2013-10-25) | 13 | +40.1% | +29.5% to +45.1% | 12 | 13 | +36.6% | 0 |
| latest print Q3 2013 (2013-11-01 to 2013-12-31) | 10 | +28.6% | +22.1% to +32.7% | 1 | 10 | +18.3% | 0 |

Over three years 2 of the 53 dates cleared the hurdle and 29 beat SPY (range +5.8% to +56.2%). The deepest fall within two years was -17.2%
to -25.3%.

## What the 2010-2013 labels say

- **The same class, opposite results.** All 156 dates of 2010-2012 are CHEAP. The call held on 0 of 52 in 2010, 7 of 52 in 2011 and 52 of 52 in
  2012. The class did not say when; the later the entry, the better the two-year return (median +8.0%, +15.9%, +63.4%).
- **2013's RICH was wrong on every date.** All 45 RICH dates beat SPY over two years and 35 also cleared the hurdle. The class turned RICH on
  2013-02-01, when FY2012's lower EPS entered, and the price rose while the EPS stood still.
- **Within 2013 the order was right.** The two-year median falls from +57.8% (CHEAP) to +41.2% (RICH, ACCUMULATE) and +25.8% (RICH, WATCHLIST).
- **A hypothesis for the live model, to be tested on other tickers:** after a known patent cliff, rules that take the worst year and the latest
  quarter's decline forward (BEAR -31.8%, BASE down to -15.3% a year) can turn RICH just when the decline is ending.
- **Multiples recovered this time.** 2010 and 2011 landed in the BEAR band on every date; 2012 landed in BASE on 38 of 52, and 2013 in BASE on 42
  and BULL on 11 of 53. The 2008-2009 hypothesis, that a window opening on a peak overstates the upside, holds for 2010-2011 and not after.
- **Limits.** One ticker, overlapping horizons, and one re-rating (which includes the takeover interest of spring 2014) behind most of the
  2012-2013 results: far fewer than 209 independent observations.

# 2014-2017 (hindsight)

209 dates from 2014-01-03 to 2017-12-29, scored only after the point-in-time build, validation, controls, scans, firewall result and README
part were committed and pushed (3775b37c7f, 59a38beee5), on 2026-12-22. The same rules apply: **labels and hypotheses, never inputs.** The tables come from
`retro/generators/azn/findings_tables.py 2014,2015,2016,2017`. RICH holds when the two-year return misses the hurdle and SPY. EPS is per
ordinary share to 2015-07-24 and per ADS after ($1.11 is $1.115).

## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2014-01-03 to 2014-01-10) | 2 | +24.9% | +14.3% to +24.9% | 0 | 2 | +14.3% | 0 |
| class RICH, legacy tier AVOID (2014-01-17 to 2014-12-26) | 50 | -5.0% | -22.4% to +10.3% | 0 | 0 | -13.5% | 50 |
| FY13E $4.98 (2014-01-03 to 2014-01-31) | 5 | +10.3% | +4.8% to +24.9% | 0 | 2 | +5.2% | 3 |
| FY14E $2.04 (2014-02-07 to 2014-12-26) | 47 | -5.7% | -22.4% to +8.9% | 0 | 0 | -14.8% | 47 |
| latest print Q3 2013 (2014-01-03 to 2014-01-31) | 5 | +10.3% | +4.8% to +24.9% | 0 | 2 | +5.2% | 3 |
| latest print Q4 2013 (2014-02-07 to 2014-04-17) | 11 | -2.7% | -5.7% to +3.0% | 0 | 0 | +0.6% | 11 |
| latest print Q1 2014 (2014-04-25 to 2014-07-25) | 14 | -12.2% | -21.3% to -4.4% | 0 | 0 | -16.4% | 14 |
| latest print Q2 2014 (2014-08-01 to 2014-10-31) | 14 | +0.3% | -13.9% to +8.9% | 0 | 0 | -13.5% | 14 |
| latest print Q3 2014 (2014-11-07 to 2014-12-26) | 8 | -17.0% | -22.4% to -15.1% | 0 | 0 | -15.4% | 8 |

Over three years none of the 52 dates cleared the hurdle or beat SPY (range -13.8% to +15.0%). The deepest fall within two years was -25.3%
to -31.1%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +3.8% | -15.9% to +18.6% | 0 | 0 | -8.6% | 53 |
| FY14E $2.04 (2015-01-02 to 2015-01-30) | 5 | -14.4% | -15.9% to -9.8% | 0 | 0 | -15.6% | 5 |
| FY15E $0.98 (2015-02-06 to 2015-07-24) | 25 | -1.3% | -8.7% to +14.4% | 0 | 0 | -12.3% | 25 |
| FY15E $0.49 (2015-07-31 to 2015-12-31) | 23 | +7.5% | -4.7% to +18.6% | 0 | 0 | -5.5% | 23 |
| latest print Q3 2014 (2015-01-02 to 2015-01-30) | 5 | -14.4% | -15.9% to -9.8% | 0 | 0 | -15.6% | 5 |
| latest print Q4 2014 (2015-02-06 to 2015-04-17) | 11 | -6.6% | -8.7% to -1.2% | 0 | 0 | -13.9% | 11 |
| latest print Q1 2015 (2015-04-24 to 2015-07-24) | 14 | +9.6% | -8.0% to +14.4% | 0 | 0 | -8.6% | 14 |
| latest print Q2 2015 (2015-07-31 to 2015-10-30) | 14 | +7.5% | -4.7% to +18.6% | 0 | 0 | -5.4% | 14 |
| latest print Q3 2015 (2015-11-06 to 2015-12-31) | 9 | +8.0% | +3.1% to +15.4% | 0 | 0 | -6.4% | 9 |

Over three years none of the 53 dates cleared the hurdle and 2 beat SPY (range +7.2% to +46.0%). The deepest fall within two years was -25.2%
to -29.6%.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +30.6% | +19.0% to +64.6% | 21 | 16 | +12.9% | 30 |
| FY15E $0.49 (2016-01-08 to 2016-01-29) | 4 | +23.1% | +20.9% to +25.7% | 0 | 0 | +2.2% | 4 |
| FY16E $1.11 (2016-02-05 to 2016-12-30) | 48 | +31.7% | +19.0% to +64.6% | 21 | 16 | +13.8% | 26 |
| latest print Q3 2015 (2016-01-08 to 2016-01-29) | 4 | +23.1% | +20.9% to +25.7% | 0 | 0 | +2.2% | 4 |
| latest print Q4 2015 (2016-02-05 to 2016-04-22) | 12 | +26.7% | +21.8% to +33.8% | 1 | 2 | +12.2% | 10 |
| latest print Q1 2016 (2016-04-29 to 2016-07-22) | 13 | +33.3% | +24.6% to +42.2% | 9 | 3 | +15.8% | 4 |
| latest print Q2 2016 (2016-07-29 to 2016-11-04) | 15 | +24.4% | +19.0% to +47.0% | 3 | 3 | +5.8% | 12 |
| latest print Q3 2016 (2016-11-11 to 2016-12-30) | 8 | +56.4% | +47.6% to +64.6% | 8 | 8 | +34.8% | 0 |

Over three years 23 of the 52 dates cleared the hurdle and 39 beat SPY (range +23.4% to +103.1%). The deepest fall within two years was
-18.3% to -25.2%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +43.6% | +14.4% to +63.6% | 41 | 49 | +24.7% | 3 |
| FY16E $1.11 (2017-01-06 to 2017-01-27) | 4 | +45.4% | +39.1% to +47.7% | 4 | 4 | +36.6% | 0 |
| FY17E $1.38 (2017-02-03 to 2017-12-29) | 48 | +43.6% | +14.4% to +63.6% | 37 | 45 | +23.0% | 3 |
| latest print Q3 2016 (2017-01-06 to 2017-01-27) | 4 | +45.4% | +39.1% to +47.7% | 4 | 4 | +36.6% | 0 |
| latest print Q4 2016 (2017-02-03 to 2017-04-21) | 12 | +45.0% | +34.8% to +50.8% | 12 | 12 | +26.9% | 0 |
| latest print Q1 2017 (2017-04-28 to 2017-07-21) | 13 | +25.9% | +14.4% to +35.3% | 2 | 10 | +13.8% | 3 |
| latest print Q2 2017 (2017-07-28 to 2017-11-03) | 15 | +48.5% | +34.0% to +63.6% | 15 | 15 | +23.0% | 0 |
| latest print Q3 2017 (2017-11-10 to 2017-12-29) | 8 | +54.2% | +50.0% to +58.5% | 8 | 8 | +25.0% | 0 |

Over three years 50 of the 52 dates cleared the hurdle and all 52 beat SPY (range +44.0% to +109.3%). The deepest fall within two years was
-14.5% to -18.3%.

## What the 2014-2017 labels say

- **RICH held on 136 of 209 dates, and the split is by year:** 50 of 52 in 2014, 53 of 53 in 2015, 30 of 52 in 2016, 3 of 52 in 2017. The class and
  the tier were the same on nearly every date, so they cannot separate the years in which avoiding the stock paid from those in which it cost.
- **The later the entry, the better the two-year return.** The median went from -5.0% (2014, AVOID dates) to +3.8%, +30.6% and +43.6%. No 2014 or 2015
  date cleared the hurdle; 21 of 2016 and 41 of 2017 did, among them every date dated from the Q2 and Q3 2017 prints.
- **The scenario bands missed.** No date landed in BEAR, the scenario the models weighted most on 131 dates (BASE on the other 78): 5 landed in BASE, 151 in BULL and 53 in XBULL. BEAR
  repeats a -58.7% year on a base already cut by impairments and amortization, so its price is a few dollars. A hypothesis for the live
  model, to be tested on other tickers: when reported EPS is far below the company's own core figure for several years, the P/E percentile and the
  BEAR step both count the same charges, and RICH says more about the accounting than about the price.
- **The evidence is mixed on that point.** On Core EPS the classes are the same (README, sensitivities), and in 2014-2015 RICH was right.
- **Limits.** One ticker, overlapping horizons, one class: the 209 dates are perhaps four independent two-year observations.

# 2018-2021 (hindsight)

Written on 2026-12-22, after the facts, models, checks, README part and firewall results of 2018-2021 were committed and pushed. Labels, never
inputs: nothing here may feed a fact sheet, a builder or a rule. Tables from `retro/generators/azn/findings_tables.py 2018,2019,2020,2021`.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +50.7% | +17.3% to +65.4% | 49 | 49 | +28.7% | 0 |
| FY17E $1.38 (2018-01-05 to 2018-01-26) | 4 | +47.7% | +42.2% to +52.7% | 4 | 4 | +19.6% | 0 |
| FY18E $1.19 (2018-02-02 to 2018-12-28) | 48 | +50.8% | +17.3% to +65.4% | 45 | 45 | +29.1% | 0 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | +47.7% | +42.2% to +52.7% | 4 | 4 | +19.6% | 0 |
| latest print Q4 2017 (2018-02-02 to 2018-05-11) | 15 | +46.5% | +17.3% to +55.9% | 12 | 15 | +26.5% | 0 |
| latest print Q1 2018 (2018-05-18 to 2018-07-20) | 10 | +57.5% | +50.8% to +65.4% | 10 | 10 | +28.5% | 0 |
| latest print Q2 2018 (2018-07-27 to 2018-11-02) | 15 | +51.7% | +40.9% to +56.3% | 15 | 15 | +29.4% | 0 |
| latest print Q3 2018 (2018-11-09 to 2018-12-28) | 8 | +40.0% | +34.9% to +49.4% | 8 | 5 | +32.5% | 0 |

Over three years 45 of the 52 dates cleared the hurdle and 33 beat SPY (range +47.0% to +83.4%). The deepest fall within two years was
-14.5% to -26.4%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +37.8% | +17.6% to +59.4% | 37 | 15 | +26.2% | 15 |
| FY18E $1.19 (2019-01-04 to 2019-02-08) | 6 | +45.2% | +36.1% to +58.9% | 6 | 3 | +41.9% | 0 |
| FY19E $0.85 (2019-02-15 to 2019-12-27) | 46 | +37.0% | +17.6% to +59.4% | 31 | 12 | +24.8% | 15 |
| latest print Q3 2018 (2019-01-04 to 2019-02-08) | 6 | +45.2% | +36.1% to +58.9% | 6 | 3 | +41.9% | 0 |
| latest print Q4 2018 (2019-02-15 to 2019-04-18) | 10 | +30.4% | +21.3% to +38.0% | 3 | 0 | +27.2% | 7 |
| latest print Q1 2019 (2019-04-26 to 2019-07-19) | 13 | +52.3% | +45.2% to +59.4% | 13 | 12 | +35.8% | 0 |
| latest print Q2 2019 (2019-07-26 to 2019-10-18) | 13 | +37.4% | +31.1% to +46.2% | 12 | 0 | +21.2% | 1 |
| latest print Q3 2019 (2019-10-25 to 2019-12-27) | 10 | +23.7% | +17.6% to +39.2% | 3 | 0 | +14.5% | 7 |

Over three years 35 of the 52 dates cleared the hurdle and 39 beat SPY (range +26.2% to +91.6%). The deepest fall within two years was
-26.4% to -26.4%.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 53 | +25.6% | +3.5% to +67.6% | 15 | 14 | +13.9% | 29 |
| FY19E $0.85 (2020-01-03 to 2020-02-07) | 6 | +21.7% | +20.1% to +27.5% | 0 | 0 | +13.6% | 6 |
| FY20E $0.515 (2020-02-14 to 2020-02-28) | 3 | +26.1% | +24.9% to +45.5% | 1 | 0 | +17.9% | 2 |
| FY20E $0.85 (2020-03-06 to 2020-12-31) | 44 | +25.9% | +3.5% to +67.6% | 14 | 14 | +14.3% | 21 |
| latest print Q3 2019 (2020-01-03 to 2020-02-07) | 6 | +21.7% | +20.1% to +27.5% | 0 | 0 | +13.6% | 6 |
| latest print Q4 2019 (2020-02-14 to 2020-04-24) | 11 | +45.5% | +24.9% to +67.6% | 8 | 1 | +29.6% | 3 |
| latest print Q1 2020 (2020-04-30 to 2020-07-24) | 13 | +26.1% | +14.9% to +32.4% | 2 | 2 | +11.9% | 9 |
| latest print Q2 2020 (2020-07-31 to 2020-10-30) | 14 | +18.6% | +3.5% to +25.9% | 0 | 3 | +13.1% | 10 |
| latest print Q3 2020 (2020-11-06 to 2020-12-31) | 9 | +32.7% | +14.4% to +46.0% | 5 | 8 | +15.4% | 1 |

Over three years 10 of the 53 dates cleared the hurdle and 28 beat SPY (range +16.8% to +80.2%). The deepest fall within two years was
-18.7% to -26.4%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-11-05) | 41 | +33.3% | +3.9% to +51.3% | 23 | 41 | +16.7% | 0 |
| class FAIR, legacy tier AVOID (2021-08-06 to 2021-09-17) | 3 | +28.1% | +26.4% to +28.1% | 0 | 3 | +19.6% | 0 |
| class FAIR, legacy tier ACCUMULATE (2021-11-12 to 2021-11-12) | 1 | +12.4% | +12.4% to +12.4% | 0 | 1 | +17.1% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2021-11-19 to 2021-12-31) | 7 | +20.6% | +18.3% to +24.8% | 0 | 7 | +21.6% | 7 |
| FY20E $0.85 (2021-01-08 to 2021-02-05) | 5 | +35.2% | +33.3% to +44.8% | 5 | 5 | +24.2% | 0 |
| FY21E $1.22 (2021-02-12 to 2021-12-31) | 47 | +26.4% | +3.9% to +51.3% | 18 | 47 | +17.6% | 7 |
| latest print Q3 2020 (2021-01-08 to 2021-02-05) | 5 | +35.2% | +33.3% to +44.8% | 5 | 5 | +24.2% | 0 |
| latest print Q4 2020 (2021-02-12 to 2021-04-23) | 11 | +42.0% | +38.5% to +51.3% | 11 | 11 | +29.6% | 0 |
| latest print Q1 2021 (2021-04-30 to 2021-07-23) | 13 | +32.8% | +13.6% to +45.2% | 7 | 13 | +14.6% | 0 |
| latest print Q2 2021 (2021-07-30 to 2021-11-05) | 15 | +20.2% | +3.9% to +29.7% | 0 | 15 | +13.8% | 0 |
| latest print Q3 2021 (2021-11-12 to 2021-12-31) | 8 | +20.6% | +12.4% to +24.8% | 0 | 8 | +21.6% | 7 |

Over three years 3 of the 52 dates cleared the hurdle and 40 beat SPY (range +12.0% to +56.2%). The deepest fall within two years was
-25.5% to -25.5%.

## What the 2018-2021 labels say

- **RICH held on 44 of 198 dates:** 0 of 52 in 2018, 15 of 52 in 2019, 29 of 53 in 2020 and 0 of 41 in 2021. Every date had a positive two-year return, and 124
  of the 209 cleared the 15% a year hurdle. Avoiding the stock cost most in 2018 (median +50.7%) and least in 2020 (+25.6%).
- **The seven CHEAP dates "held", but do not show that CHEAP was the better call.** They returned +18.3% to +24.8%, beat SPY through its 2022 fall and missed the
  hurdle; RICH dates of the same year had a median of +33.3%. CHEAP came with one acquisition-inflated quarter, not with a lower price.
- **The scenario bands missed again.** 188 dates landed in BULL and 21 in BASE, none in BEAR.
- **A hypothesis for the live model, to be tested on other tickers:** a quarter's growth that holds an acquisition absent from the year-ago base should not be
  read as growth per share. A second, already noted for 2014-2017: when reported EPS stays far below the company's own core figure for years, a high P/E
  percentile measures the charges as much as the price. On Core EPS the classes hardly change (README, sensitivities), so that reading is not proven here.
- **Excluding 2019** changed six classes at most, all in 2021, so it explains none of the missed calls of 2018-2020.
- **Limits.** One ticker, overlapping horizons, almost one class: the 209 dates are perhaps four independent two-year observations.

# 2022-2026 (hindsight)

Written on 2026-12-22, after the facts, models, checks, README part and firewall results of 2022-2026 were committed and pushed. Labels, never
inputs: nothing here may feed a fact sheet, a builder or a rule. Tables from `retro/generators/azn/findings_tables.py 2022,2023,2024,2025,2026`.
The 155 dates to 2024-12-20 have a two-year horizon; the 104 from 2024-12-27 do not yet.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2022-01-07 to 2022-10-21) | 18 | +24.6% | +5.6% to +47.4% | 6 | 5 | +15.7% | 11 |
| class CHEAP, legacy tier BUY (2022-02-11 to 2022-06-17) | 6 | +17.0% | +12.2% to +34.6% | 1 | 0 | +14.1% | 1 |
| class FAIR, legacy tier ACCUMULATE (2022-04-01 to 2022-07-15) | 10 | +20.3% | -0.8% to +23.0% | 0 | 0 | +2.5% | 3 |
| class RICH, legacy tier WATCHLIST (2022-07-29 to 2022-08-26) | 3 | +24.5% | +22.7% to +35.0% | 1 | 0 | +5.6% | 2 |
| class RICH, legacy tier AVOID (2022-08-12 to 2022-12-30) | 10 | +2.8% | +1.0% to +30.6% | 0 | 1 | +7.7% | 9 |
| class FAIR, legacy tier WATCHLIST (2022-09-02 to 2022-11-04) | 5 | +37.8% | +21.9% to +49.2% | 4 | 2 | +19.6% | 3 |
| FY21E $1.22 (2022-01-07 to 2022-02-04) | 5 | +22.9% | +17.5% to +24.0% | 0 | 5 | +16.3% | 5 |
| FY22E $1.22 (2022-02-11 to 2022-12-30) | 47 | +20.8% | -0.8% to +49.2% | 12 | 3 | +7.7% | 24 |
| latest print Q3 2021 (2022-01-07 to 2022-02-04) | 5 | +22.9% | +17.5% to +24.0% | 0 | 5 | +16.3% | 5 |
| latest print Q4 2021 (2022-02-11 to 2022-04-22) | 11 | +10.9% | -0.8% to +17.8% | 0 | 0 | +8.0% | 1 |
| latest print Q1 2022 (2022-04-29 to 2022-07-22) | 13 | +22.6% | +18.0% to +34.6% | 2 | 0 | +3.9% | 4 |
| latest print Q2 2022 (2022-07-29 to 2022-11-04) | 15 | +37.8% | +21.9% to +49.2% | 10 | 3 | +19.6% | 11 |
| latest print Q3 2022 (2022-11-11 to 2022-12-30) | 8 | +2.3% | +1.0% to +7.9% | 0 | 0 | +7.9% | 8 |

Over three years 3 of the 52 dates cleared the hurdle and 1 beat SPY (range -2.5% to +63.1%). The deepest fall within two years was
-19.5% to -27.9%.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 52 | +13.5% | -7.5% to +49.1% | 11 | 0 | +6.4% | 41 |
| FY22E $1.22 (2023-01-06 to 2023-02-03) | 5 | +0.6% | -3.4% to +14.7% | 0 | 0 | +5.7% | 5 |
| FY23E $1.05 (2023-02-10 to 2023-12-29) | 47 | +14.0% | -7.5% to +49.1% | 11 | 0 | +6.4% | 36 |
| latest print Q3 2022 (2023-01-06 to 2023-02-03) | 5 | +0.6% | -3.4% to +14.7% | 0 | 0 | +5.7% | 5 |
| latest print Q4 2022 (2023-02-10 to 2023-04-21) | 11 | +10.9% | -7.5% to +23.1% | 0 | 0 | +7.5% | 11 |
| latest print Q1 2023 (2023-04-28 to 2023-07-21) | 13 | +1.8% | -3.7% to +12.0% | 0 | 0 | +1.8% | 13 |
| latest print Q2 2023 (2023-07-28 to 2023-11-03) | 15 | +21.2% | +4.9% to +40.7% | 3 | 0 | +5.9% | 12 |
| latest print Q3 2023 (2023-11-10 to 2023-12-29) | 8 | +44.4% | +41.9% to +49.1% | 8 | 0 | +15.0% | 0 |

Over three years 10 of the 51 dates that have the horizon cleared the hurdle and none beat SPY (range +18.7% to +62.6%). The deepest fall within
two years was -27.9%.

## 2024 (51 of 52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-08-30) | 8 | +39.3% | -4.2% to +48.2% | 5 | 2 | +12.3% | 3 |
| class FAIR, legacy tier WATCHLIST (2024-02-09 to 2024-10-25) | 23 | +16.2% | +2.7% to +64.7% | 2 | 2 | +13.4% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2024-02-23 to 2024-12-20) | 12 | +45.3% | +36.6% to +66.2% | 12 | 12 | +33.7% | 12 |
| class FAIR, legacy tier ACCUMULATE (2024-03-28 to 2024-04-19) | 4 | +54.0% | +43.7% to +55.5% | 4 | 4 | +22.6% | 1 |
| class CHEAP, legacy tier WATCHLIST (2024-04-26 to 2024-11-01) | 2 | +34.4% | +30.4% to +34.4% | 1 | 0 | +26.2% | 1 |
| class FAIR, legacy tier AVOID (2024-08-02 to 2024-09-06) | 2 | +7.5% | +1.1% to +7.5% | 0 | 0 | +9.7% | 0 |
| FY23E $1.05 (2024-01-05 to 2024-02-02) | 5 | +45.0% | +37.9% to +48.2% | 5 | 2 | +16.6% | 0 |
| FY24E $1.91 (2024-02-09 to 2024-12-20) | 46 | +24.8% | -4.2% to +66.2% | 19 | 18 | +16.3% | 20 |
| latest print Q3 2023 (2024-01-05 to 2024-02-02) | 5 | +45.0% | +37.9% to +48.2% | 5 | 2 | +16.6% | 0 |
| latest print Q4 2023 (2024-02-09 to 2024-04-19) | 11 | +54.0% | +43.3% to +66.2% | 11 | 11 | +22.6% | 7 |
| latest print Q1 2024 (2024-04-26 to 2024-07-19) | 13 | +22.5% | +11.3% to +30.4% | 0 | 0 | +11.4% | 2 |
| latest print Q2 2024 (2024-07-26 to 2024-11-08) | 16 | +7.5% | -4.2% to +48.6% | 2 | 1 | +15.0% | 5 |
| latest print Q3 2024 (2024-11-13 to 2024-12-20) | 6 | +42.5% | +36.6% to +45.3% | 6 | 6 | +37.8% | 6 |

No date has a three-year horizon yet. The deepest fall within two years was -25.7% to -27.9%.

## 2025 and 2026 (no two-year horizon yet)

One-year returns only, for the dates that have them: CHEAP in 2025 (19 dates) a median of +38.7%, 17 beating SPY; FAIR (22) +22.9%, 14 beating it; RICH in the
autumn (10) +0.2%, none beating it. The last date with one is 2025-12-19; no 2026 date has a yearly horizon.

## What the 2022-2026 labels say

- **The classes ranked the returns in this range,** as they did not in 2018-2021. Two-year medians: CHEAP +34.5% (38 dates), FAIR +20.8% (44), RICH +12.0% (73).
  RICH held on 55 of 73 dates, CHEAP on 25 of 38 and FAIR on 10 of 44.
- **Little of it beat the market.** Only 28 of the 155 dates beat SPY over two years: 17 CHEAP, 8 FAIR and 3 RICH. No date of 2023 did.
- **The two CHEAP spells differ.** That of 2022 rested on growth bought with Alexion: of its 24 dates 7 cleared the hurdle and 5 beat SPY. That of 2024 came with reported EPS
  rising and the multiple falling: of its 14 dates 13 cleared the hurdle and 12 beat SPY.
- **The long RICH call faded late.** From November 2022 to October 2023 it held on nearly every date. The 13 dates from 2023-11-10 to 2024-02-02 returned +37.9% to +49.1%, and none held.
- **The scenario bands** put 91 dates in BASE and 64 in BULL, none in BEAR.
- **Hypotheses for the live model, to be tested on other tickers:** that CHEAP is worth more when it comes from rising reported EPS than from one quarter's acquired growth
  (the 2018-2021 note, seen again); and that a standing EPS taken from a year of large charges keeps a stock RICH too long once they end.
- **Limits.** One ticker and overlapping horizons: the 155 dates are perhaps two or three independent two-year observations. The sensitivities (README) move dozens of
  classes, so the ranking could be luck. The CHEAP and BUY of the last date is a model output with no label, not a recommendation.
