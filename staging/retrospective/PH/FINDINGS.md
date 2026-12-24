# PH retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 PH weekly dates from 2008-01-04 to 2009-12-31 (Parker-Hannifin Corporation, NYSE: PH). They are **labels and hypotheses**: never feed them back into the
method or the fact sheet, and never into another ticker's. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed
(a2825428e, 74b5a4cf3, cb30e8c38 and the README wording commit after it), on 2026-12-23. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today CYCLICAL, risk 1; the
models say DURABLE, risk 2) was first seen there and changed nothing. Every date has its 6-month, 1-, 2- and 3-year horizons, with dividends. The 15%/yr hurdle is +32.2% over two years. "Call held" is
`call_check_2y`: CHEAP should clear the hurdle or beat SPY, FAIR should land within 15 points of SPY, RICH should miss the hurdle and lag SPY.
The tables come from `retro/generators/ph/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2008-01-04 to 2008-05-30) | 6 | -19.6% | -25.0% to -6.9% | 0 | 1 | -34.7% | 6 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-11 to 2008-07-25) | 19 | -7.3% | -19.1% to +4.3% | 0 | 14 | -25.1% | 14 |
| class CHEAP, legacy tier WATCHLIST (2008-04-04 to 2008-06-13) | 5 | -19.8% | -22.6% to -8.2% | 0 | 1 | -30.1% | 1 |
| class CHEAP, legacy tier BUY (2008-08-01 to 2008-12-26) | 22 | +82.2% | -2.1% to +141.7% | 14 | 22 | +51.5% | 22 |
| FY08E $5.2 (2008-01-04 to 2008-01-11) | 2 | -7.3% | -19.6% to -7.3% | 0 | 1 | -28.7% | 2 |
| FY08E $5.28 (2008-01-18 to 2008-04-18) | 14 | -3.7% | -14.3% to +4.3% | 0 | 14 | -26.1% | 14 |
| FY08E $5.5 (2008-04-23 to 2008-07-25) | 14 | -17.3% | -25.0% to -4.5% | 0 | 1 | -29.0% | 5 |
| FY09E $5.85 (2008-08-01 to 2008-10-10) | 11 | +9.5% | -2.1% to +82.2% | 3 | 11 | -2.8% | 11 |
| FY09E $5.55 (2008-10-17 to 2008-12-26) | 11 | +126.1% | +75.9% to +141.7% | 11 | 11 | +68.9% | 11 |
| latest print Q1 FY08 (2008-01-04 to 2008-01-11) | 2 | -7.3% | -19.6% to -7.3% | 0 | 1 | -28.7% | 2 |
| latest print Q2 FY08 (2008-01-18 to 2008-04-18) | 14 | -3.7% | -14.3% to +4.3% | 0 | 14 | -26.1% | 14 |
| latest print Q3 FY08 (2008-04-23 to 2008-07-25) | 14 | -17.3% | -25.0% to -4.5% | 0 | 1 | -29.0% | 5 |
| latest print Q4 FY08 (2008-08-01 to 2008-10-10) | 11 | +9.5% | -2.1% to +82.2% | 3 | 11 | -2.8% | 11 |
| latest print Q1 FY09 (2008-10-17 to 2008-12-26) | 11 | +126.1% | +75.9% to +141.7% | 11 | 11 | +68.9% | 11 |

Three years on, 13 of 52 cleared the hurdle and all 52 beat SPY (+3.8% to +144.6%). One-year returns ran from -52.6% to +59.6%; the deepest fall inside the two years from -67.5% to -39.2%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-04-09) | 15 | +149.0% | +95.7% to +212.5% | 15 | 15 | +89.6% | 15 |
| class RICH, legacy tier ACCUMULATE (2009-04-17 to 2009-07-10) | 8 | +116.8% | +104.3% to +138.9% | 8 | 8 | +86.9% | 0 |
| class RICH, legacy tier WATCHLIST (2009-04-24 to 2009-07-24) | 7 | +93.8% | +85.3% to +124.8% | 7 | 7 | +70.7% | 0 |
| class RICH, legacy tier AVOID (2009-07-31 to 2009-12-31) | 23 | +44.6% | +23.9% to +83.6% | 20 | 23 | +55.6% | 0 |
| FY09E $5.55 (2009-01-02 to 2009-01-16) | 3 | +108.5% | +95.7% to +130.6% | 3 | 3 | +59.4% | 3 |
| FY09E $4.05 (2009-01-21 to 2009-04-09) | 12 | +154.3% | +122.3% to +212.5% | 12 | 12 | +92.0% | 12 |
| FY09E $3.05 (2009-04-17 to 2009-07-24) | 15 | +106.2% | +85.3% to +138.9% | 15 | 15 | +81.9% | 0 |
| FY10E $1.5 (2009-07-31 to 2009-10-16) | 12 | +42.0% | +23.9% to +83.6% | 9 | 12 | +67.7% | 0 |
| FY10E $1.8 (2009-10-21 to 2009-12-31) | 11 | +53.0% | +42.6% to +62.9% | 11 | 11 | +53.2% | 0 |
| latest print Q1 FY09 (2009-01-02 to 2009-01-16) | 3 | +108.5% | +95.7% to +130.6% | 3 | 3 | +59.4% | 3 |
| latest print Q2 FY09 (2009-01-21 to 2009-04-09) | 12 | +154.3% | +122.3% to +212.5% | 12 | 12 | +92.0% | 12 |
| latest print Q3 FY09 (2009-04-17 to 2009-07-24) | 15 | +106.2% | +85.3% to +138.9% | 15 | 15 | +81.9% | 0 |
| latest print Q4 FY09 (2009-07-31 to 2009-10-16) | 12 | +42.0% | +23.9% to +83.6% | 9 | 12 | +67.7% | 0 |
| latest print Q1 FY10 (2009-10-21 to 2009-12-31) | 11 | +53.0% | +42.6% to +62.9% | 11 | 11 | +53.2% | 0 |

Three years on, 50 of 53 cleared the hurdle and all 53 beat SPY (+46.6% to +211.5%). One-year returns ran from +21.5% to +123.3%; the deepest fall inside the two years from -39.2% to -23.1%.

## What the labels suggest (hypotheses only)

- **CHEAP held on 52 of 61 dates, FAIR on 6 of 6, RICH on 0 of 38.** Over all 105 dates the call held on 58, while the stock cleared the hurdle on 64 and beat SPY on 91.
- **RICH was wrong every time, for one reason.** From 2009-04-17 the EPS guide was a trough ($3.05, then $1.50 and $1.80), and BASE carried the quarter's sales fall of 26-34% on for two more years. All 38 dates beat SPY
  (median +55%), and 35 cleared the hurdle. The class turned from CHEAP to RICH between 2009-04-09 and 2009-04-17, on one guide cut, with the shares near $40.
- **The other readings mostly do not repair it.** Summing the segment guides moved none of the 38 dates. Using the last full year's EPS moved 15 to CHEAP, all before the Q4 FY2009 release; from then on that EPS is $3.13 and
  the class stays RICH.
- **CHEAP in the first half of 2008 held only against SPY.** The 14 dates from 2008-01-18 to 04-18 returned -14% to +4% and beat SPY; the nine failures all lie between 2008-04-23 and 2008-07-18, at 12-15 times a record EPS guide that
  was later cut by almost half. BUY, the stronger tier, started on 2008-08-01, and its 37 dates all held; the first 11 returned a median of +9.5%.
- **At or under the panic floor all 29 dates cleared the hurdle** (2008-09-26 to 2009-04-09, median about +127%). Above it the gap did not order the dates: 0-20% above gave a median of -2%, 20-50% above +85%, and more than
  50% above +45%. The rank correlation of the gap with the two-year return is -0.39; the price alone gives -0.96, so this is mostly one crash and one recovery.
- **The signals and orders ran the wrong way.** The rank correlation with the two-year return is -0.61 for the proxy composite and -0.57 for total orders growth: the best quarters came before the fall, the worst before the recovery.

**What could be used from this, once tested elsewhere:** (1) for a company whose guide has just collapsed, a RICH that rests on trough EPS and on extrapolated quarterly declines deserves a second look at the EPS
the multiple is applied to; (2) a price under the panic floor on a guide that is still being cut was the most useful single line of these reports; (3) CHEAP on record earnings while orders slow is a weaker CHEAP than the class says.
All three are observations on one stock through one crash, with overlapping two-year windows (effectively two or three independent observations). They are not evidence for a rule.

# 2010-2013 (hindsight)

The 209 weekly dates from 2010-01-08 to 2013-12-31, scored on 2026-12-23 only after their build, validation outputs, README part and firewall result were committed and pushed (58e611b2c, 80677af49). Every date has its 6-month, 1-, 2-
and 3-year horizons. The definitions are those above; the tables come from `retro/generators/ph/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-07-30) | 30 | +38.7% | +20.3% to +61.2% | 25 | 30 | +31.7% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2010-08-04 to 2010-12-31) | 16 | +26.7% | -1.0% to +39.0% | 4 | 3 | +16.2% | 5 |
| class CHEAP, legacy tier BUY (2010-10-20 to 2010-11-26) | 6 | +3.7% | +1.5% to +7.9% | 0 | 0 | +3.4% | 0 |
| FY10E $1.8 (2010-01-08 to 2010-01-15) | 2 | +45.0% | +42.5% to +45.0% | 2 | 2 | +46.5% | 0 |
| FY10E $2.6 (2010-01-20 to 2010-04-16) | 13 | +44.3% | +22.5% to +61.2% | 11 | 13 | +30.0% | 0 |
| FY10E $3.05 (2010-04-21 to 2010-07-30) | 15 | +34.7% | +20.3% to +42.6% | 12 | 15 | +31.5% | 0 |
| FY11E $4 (2010-08-04 to 2010-10-15) | 11 | +28.2% | +17.7% to +39.0% | 4 | 3 | +22.7% | 5 |
| FY11E $5.5 (2010-10-20 to 2010-12-31) | 11 | +3.4% | -1.0% to +7.9% | 0 | 0 | +0.6% | 0 |
| latest print Q1 FY10 (2010-01-08 to 2010-01-15) | 2 | +45.0% | +42.5% to +45.0% | 2 | 2 | +46.5% | 0 |
| latest print Q2 FY10 (2010-01-20 to 2010-04-16) | 13 | +44.3% | +22.5% to +61.2% | 11 | 13 | +30.0% | 0 |
| latest print Q3 FY10 (2010-04-21 to 2010-07-30) | 15 | +34.7% | +20.3% to +42.6% | 12 | 15 | +31.5% | 0 |
| latest print Q4 FY10 (2010-08-04 to 2010-10-15) | 11 | +28.2% | +17.7% to +39.0% | 4 | 3 | +22.7% | 5 |
| latest print Q1 FY11 (2010-10-20 to 2010-12-31) | 11 | +3.4% | -1.0% to +7.9% | 0 | 0 | +0.6% | 0 |

Three years on, 40 of 52 cleared the hurdle and 41 beat SPY (+26.5% to +85.5%). One-year returns ran from -10.0% to +69.3%; the deepest fall inside the two years was -38.3% on every date.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2011-01-07 to 2011-07-01) | 18 | +6.1% | -8.1% to +18.4% | 0 | 0 | -7.6% | 0 |
| class CHEAP, legacy tier BUY (2011-05-06 to 2011-12-30) | 34 | +48.8% | +6.5% to +77.5% | 23 | 18 | +22.6% | 23 |
| FY11E $5.5 (2011-01-07 to 2011-01-14) | 2 | +6.1% | +3.0% to +6.1% | 0 | 0 | -3.9% | 0 |
| FY11E $6 (2011-01-21 to 2011-04-21) | 14 | +6.2% | -8.1% to +18.4% | 0 | 0 | -8.3% | 0 |
| FY11E $6.3 (2011-04-28 to 2011-07-29) | 14 | +17.7% | -2.3% to +32.3% | 1 | 0 | -0.6% | 1 |
| FY12E $7.1 (2011-08-03 to 2011-10-14) | 11 | +57.0% | +48.8% to +77.5% | 11 | 11 | +34.2% | 11 |
| FY12E $7.55 (2011-10-19 to 2011-12-30) | 11 | +51.7% | +41.5% to +73.5% | 11 | 7 | +22.6% | 11 |
| latest print Q1 FY11 (2011-01-07 to 2011-01-14) | 2 | +6.1% | +3.0% to +6.1% | 0 | 0 | -3.9% | 0 |
| latest print Q2 FY11 (2011-01-21 to 2011-04-21) | 14 | +6.2% | -8.1% to +18.4% | 0 | 0 | -8.3% | 0 |
| latest print Q3 FY11 (2011-04-28 to 2011-07-29) | 14 | +17.7% | -2.3% to +32.3% | 1 | 0 | -0.6% | 1 |
| latest print Q4 FY11 (2011-08-03 to 2011-10-14) | 11 | +57.0% | +48.8% to +77.5% | 11 | 11 | +34.2% | 11 |
| latest print Q1 FY12 (2011-10-19 to 2011-12-30) | 11 | +51.7% | +41.5% to +73.5% | 11 | 7 | +22.6% | 11 |

Three years on, 26 of 52 cleared the hurdle and 12 beat SPY (+27.2% to +90.8%). One-year returns ran from -14.4% to +39.7%; the deepest fall inside the two years from -38.3% to -20.8%.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-11-23) | 47 | +48.9% | +31.6% to +72.9% | 46 | 36 | +40.3% | 46 |
| class CHEAP, legacy tier ACCUMULATE (2012-11-30 to 2012-12-14) | 2 | +61.8% | +52.0% to +61.8% | 2 | 2 | +47.0% | 2 |
| class FAIR, legacy tier ACCUMULATE (2012-12-07 to 2012-12-28) | 3 | +59.6% | +55.2% to +60.6% | 3 | 3 | +44.4% | 3 |
| FY12E $7.55 (2012-01-06 to 2012-01-13) | 2 | +66.5% | +56.5% to +66.5% | 2 | 2 | +31.6% | 2 |
| FY12E $7.1 (2012-01-20 to 2012-04-20) | 14 | +44.5% | +31.6% to +60.5% | 13 | 8 | +25.6% | 13 |
| FY12E $7.4 (2012-04-25 to 2012-07-27) | 14 | +65.0% | +44.6% to +72.9% | 14 | 14 | +45.6% | 14 |
| FY13E $7.5 (2012-08-03 to 2012-10-12) | 11 | +40.7% | +37.3% to +48.9% | 11 | 6 | +42.3% | 11 |
| FY13E $6.45 (2012-10-19 to 2012-12-28) | 11 | +60.6% | +37.6% to +67.3% | 11 | 11 | +48.1% | 11 |
| latest print Q1 FY12 (2012-01-06 to 2012-01-13) | 2 | +66.5% | +56.5% to +66.5% | 2 | 2 | +31.6% | 2 |
| latest print Q2 FY12 (2012-01-20 to 2012-04-20) | 14 | +44.5% | +31.6% to +60.5% | 13 | 8 | +25.6% | 13 |
| latest print Q3 FY12 (2012-04-25 to 2012-07-27) | 14 | +65.0% | +44.6% to +72.9% | 14 | 14 | +45.6% | 14 |
| latest print Q4 FY12 (2012-08-03 to 2012-10-12) | 11 | +40.7% | +37.3% to +48.9% | 11 | 6 | +42.3% | 11 |
| latest print Q1 FY13 (2012-10-19 to 2012-12-28) | 11 | +60.6% | +37.6% to +67.3% | 11 | 11 | +48.1% | 11 |

Three years on, 16 of 52 cleared the hurdle and none beat SPY (+18.1% to +63.9%). One-year returns ran from +5.3% to +54.9%; the deepest fall inside the two years from -20.8% to -15.3%.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2013-01-04 to 2013-04-26) | 6 | +45.7% | +36.6% to +49.8% | 6 | 5 | +36.6% | 0 |
| class RICH, legacy tier WATCHLIST (2013-01-18 to 2013-09-13) | 28 | +28.2% | +4.8% to +36.5% | 9 | 1 | +25.7% | 19 |
| class RICH, legacy tier AVOID (2013-08-02 to 2013-12-31) | 17 | -7.7% | -22.2% to +11.2% | 0 | 0 | +0.8% | 17 |
| class FAIR, legacy tier WATCHLIST (2013-08-07 to 2013-08-30) | 2 | +13.2% | +11.4% to +13.2% | 0 | 0 | +19.5% | 2 |
| FY13E $6.45 (2013-01-04 to 2013-08-02) | 31 | +32.1% | +11.2% to +49.8% | 15 | 6 | +28.4% | 16 |
| FY14E $7.75 (2013-08-07 to 2013-10-11) | 10 | +6.0% | -7.2% to +14.0% | 0 | 0 | +15.5% | 10 |
| FY14E $6.4 (2013-10-18 to 2013-12-31) | 12 | -8.7% | -22.2% to -5.7% | 0 | 0 | -2.0% | 12 |
| latest print Q1 FY13 (2013-01-04 to 2013-01-11) | 2 | +49.8% | +45.7% to +49.8% | 2 | 2 | +36.6% | 0 |
| latest print Q2 FY13 (2013-01-18 to 2013-04-19) | 14 | +33.4% | +24.9% to +46.7% | 10 | 2 | +29.2% | 4 |
| latest print Q3 FY13 (2013-04-26 to 2013-08-02) | 15 | +26.5% | +11.2% to +42.6% | 3 | 2 | +23.5% | 12 |
| latest print Q4 FY13 (2013-08-07 to 2013-10-11) | 10 | +6.0% | -7.2% to +14.0% | 0 | 0 | +15.5% | 10 |
| latest print Q1 FY14 (2013-10-18 to 2013-12-31) | 12 | -8.7% | -22.2% to -5.7% | 0 | 0 | -2.0% | 12 |

Three years on, none of 53 cleared the hurdle or beat SPY (+0.1% to +41.0%). One-year returns ran from -5.4% to +48.7%; the deepest fall inside the two years from -29.5% to -20.5%.

## What the labels of 2010-2013 suggest (hypotheses only)

- **CHEAP held on 76 of 123 dates, FAIR on 5 of 5, RICH on 36 of 81.** Over all 209 dates the call held on 117, while the stock cleared the hurdle on 118 and beat SPY on 98.
- **RICH failed on all 30 dates of 2010 and mostly held in 2013.** To July 2010 it rested on the same trough EPS as in 2009 ($1.80 to $3.05). From 2013-01-04 it held on 36 of 51: the 15 misses all lie before 2013-05-17, at $86-96, and all 17 dates of the AVOID tier
  from August 2013 lagged SPY by a wide margin (median -7.7%).
- **CHEAP depended on what it rested on.** From 2010-08-04 to 2011-07-29 it came at 12.5-17.8 times the EPS guide, near the middle of the stock's own range, on BASE growth of 22-27% a year taken from one quarter's rebound: 6 of 52 held. From
  2011-08-03, at 8.8-12.9 times, 68 of 71 dates in the lowest third of the range: 70 of 71 held, median about +51%.
- **Within 20% of the panic floor all 57 dates cleared the hurdle** (12 at or under it, median +64%; 45 up to 20% above, median +50%). Between 20% and 50% above, 36 of 94 did (median +19%). The 2008-2009 dates showed the same thing at or under the floor only.
- **The P/E percentile ordered the dates, growth did not.** Rank correlations with the two-year return: P/E percentile -0.57, gap to the floor -0.53, price -0.60; proxy composite -0.25, BASE growth -0.22, orders -0.35, all with the wrong sign for a signal.
- **The joint-venture gain** in the EPS guide made two dates FAIR (2013-08-07 and 08-30). Both held as FAIR and both lagged SPY by 14-15 points, so RICH, the class without the gain, would have held too.

**What could be used from this, once tested elsewhere:** (1) a CHEAP that sits near the median multiple and leans on a recovery quarter's growth deserves less weight than one in the lowest third of its own range; (2) distance to the panic floor sorted
these dates better than the class did; (3) RICH on EPS that has just troughed has now failed on all 68 dates from April 2009 to July 2010. These are observations on one stock through one recovery, with overlapping two-year windows (two or three
independent observations). They are not evidence for a rule.

# 2014-2017 (hindsight)

The 209 weekly dates from 2014-01-03 to 2017-12-29, scored on 2026-12-23 only after their build, validation outputs, README part and firewall result were committed and pushed (388474441, b430d5158, 4f7332d1a). Every date has its 6-month, 1-, 2-
and 3-year horizons. The definitions are those above; the tables come from `retro/generators/ph/findings_tables.py 2014,2015,2016,2017`.

## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-12-26) | 51 | -3.5% | -27.3% to +19.4% | 0 | 7 | -11.4% | 44 |
| class FAIR, legacy tier WATCHLIST (2014-10-17 to 2014-10-17) | 1 | +24.0% | +24.0% to +24.0% | 0 | 1 | +4.7% | 1 |
| FY14E $6.4 (2014-01-03 to 2014-04-25) | 17 | -10.2% | -27.3% to -1.9% | 0 | 0 | -9.7% | 17 |
| FY14E $6.5 (2014-04-30 to 2014-08-01) | 14 | -5.1% | -16.1% to +3.5% | 0 | 0 | -14.5% | 14 |
| FY15E $7.65 (2014-08-07 to 2014-10-24) | 12 | +11.5% | +7.9% to +24.0% | 0 | 3 | -5.8% | 10 |
| FY15E $7.75 (2014-10-29 to 2014-12-26) | 9 | +12.1% | +1.2% to +19.1% | 0 | 5 | -12.9% | 4 |
| latest print Q1 FY14 (2014-01-03 to 2014-01-17) | 3 | -25.2% | -27.3% to -20.2% | 0 | 0 | -11.8% | 3 |
| latest print Q2 FY14 (2014-01-23 to 2014-04-25) | 14 | -6.0% | -20.5% to -1.9% | 0 | 0 | -9.5% | 14 |
| latest print Q3 FY14 (2014-04-30 to 2014-08-01) | 14 | -5.1% | -16.1% to +3.5% | 0 | 0 | -14.5% | 14 |
| latest print Q4 FY14 (2014-08-07 to 2014-10-24) | 12 | +11.5% | +7.9% to +24.0% | 0 | 3 | -5.8% | 10 |
| latest print Q1 FY15 (2014-10-29 to 2014-12-26) | 9 | +12.1% | +1.2% to +19.1% | 0 | 5 | -12.9% | 4 |

Three years on, 11 of 52 cleared the hurdle and 40 beat SPY (+17.1% to +81.1%). One-year returns ran from -25.0% to +7.2%; the deepest fall inside the two years ran from -34.8% to -29.5%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +43.0% | +12.3% to +117.1% | 42 | 52 | +20.9% | 1 |
| FY15E $7.75 (2015-01-02 to 2015-01-23) | 4 | +21.0% | +12.3% to +26.1% | 0 | 3 | -2.3% | 1 |
| FY15E $8.1 (2015-01-28 to 2015-04-24) | 13 | +35.3% | +26.9% to +40.2% | 8 | 13 | +5.9% | 0 |
| FY15E $7.65 (2015-04-29 to 2015-07-31) | 14 | +38.6% | +30.7% to +54.0% | 12 | 14 | +17.0% | 0 |
| FY16E $7 (2015-08-05 to 2015-10-16) | 11 | +61.8% | +43.7% to +88.2% | 11 | 11 | +42.8% | 0 |
| FY16E $6.1 (2015-10-23 to 2015-12-31) | 11 | +86.5% | +78.7% to +117.1% | 11 | 11 | +57.4% | 0 |
| latest print Q1 FY15 (2015-01-02 to 2015-01-23) | 4 | +21.0% | +12.3% to +26.1% | 0 | 3 | -2.3% | 1 |
| latest print Q2 FY15 (2015-01-28 to 2015-04-24) | 13 | +35.3% | +26.9% to +40.2% | 8 | 13 | +5.9% | 0 |
| latest print Q3 FY15 (2015-04-29 to 2015-07-31) | 14 | +38.6% | +30.7% to +54.0% | 12 | 14 | +17.0% | 0 |
| latest print Q4 FY15 (2015-08-05 to 2015-10-16) | 11 | +61.8% | +43.7% to +88.2% | 11 | 11 | +42.8% | 0 |
| latest print Q1 FY16 (2015-10-23 to 2015-12-31) | 11 | +86.5% | +78.7% to +117.1% | 11 | 11 | +57.4% | 0 |

Three years on, 33 of 53 cleared the hurdle and 53 beat SPY (+38.5% to +102.9%). One-year returns ran from -26.0% to +55.2%; the deepest fall inside the two years ran from -33.0% to -14.0%.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +53.5% | +5.9% to +144.6% | 43 | 43 | +54.6% | 8 |
| FY16E $6.1 (2016-01-08 to 2016-04-22) | 16 | +84.4% | +56.2% to +144.6% | 16 | 16 | +68.2% | 0 |
| FY16E $6.3 (2016-04-27 to 2016-07-29) | 14 | +53.6% | +45.0% to +68.5% | 14 | 14 | +57.2% | 0 |
| FY17E $6.75 (2016-08-05 to 2016-12-30) | 22 | +38.7% | +5.9% to +60.8% | 13 | 13 | +44.0% | 8 |
| latest print Q1 FY16 (2016-01-08 to 2016-01-22) | 3 | +139.8% | +132.7% to +144.6% | 3 | 3 | +87.7% | 0 |
| latest print Q2 FY16 (2016-01-27 to 2016-04-22) | 13 | +69.9% | +56.2% to +134.3% | 13 | 13 | +59.8% | 0 |
| latest print Q3 FY16 (2016-04-27 to 2016-07-29) | 14 | +53.6% | +45.0% to +68.5% | 14 | 14 | +57.2% | 0 |
| latest print Q4 FY16 (2016-08-05 to 2016-10-14) | 11 | +46.8% | +38.7% to +60.8% | 11 | 11 | +44.4% | 0 |
| latest print Q1 FY17 (2016-10-21 to 2016-12-30) | 11 | +23.7% | +5.9% to +38.6% | 2 | 2 | +27.1% | 8 |

Three years on, 35 of 52 cleared the hurdle and 48 beat SPY (+35.0% to +85.3%). One-year returns ran from +26.8% to +69.1%; the deepest fall inside the two years ran from -33.1% to -14.0%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +9.7% | -1.3% to +26.5% | 0 | 0 | +4.8% | 52 |
| FY17E $6.75 (2017-01-06 to 2017-01-27) | 4 | +11.8% | +10.9% to +17.9% | 0 | 0 | +19.7% | 4 |
| FY17E $7.3 (2017-02-03 to 2017-04-21) | 12 | +15.7% | +7.9% to +26.5% | 0 | 0 | +7.6% | 12 |
| FY17E $7.85 (2017-04-28 to 2017-07-28) | 14 | +9.2% | -1.3% to +17.3% | 0 | 0 | +5.1% | 14 |
| FY18E $8.8 (2017-08-04 to 2017-10-27) | 13 | +6.5% | +2.1% to +11.3% | 0 | 0 | -1.1% | 13 |
| FY18E $9.4 (2017-11-03 to 2017-12-29) | 9 | +9.6% | +6.9% to +13.0% | 0 | 0 | -8.7% | 9 |
| latest print Q1 FY17 (2017-01-06 to 2017-01-27) | 4 | +11.8% | +10.9% to +17.9% | 0 | 0 | +19.7% | 4 |
| latest print Q2 FY17 (2017-02-03 to 2017-04-21) | 12 | +15.7% | +7.9% to +26.5% | 0 | 0 | +7.6% | 12 |
| latest print Q3 FY17 (2017-04-28 to 2017-07-28) | 14 | +9.2% | -1.3% to +17.3% | 0 | 0 | +5.1% | 14 |
| latest print Q4 FY17 (2017-08-04 to 2017-10-27) | 13 | +6.5% | +2.1% to +11.3% | 0 | 0 | -1.1% | 13 |
| latest print Q1 FY18 (2017-11-03 to 2017-12-29) | 9 | +9.6% | +6.9% to +13.0% | 0 | 0 | -8.7% | 9 |

Three years on, 2 of 52 cleared the hurdle and 7 beat SPY (-20.4% to +58.1%). One-year returns ran from -25.5% to +49.9%; the deepest fall inside the two years was -33.1% on every date.

## What the labels of 2014-2017 suggest (hypotheses only)

- **One label, two halves.** RICH held on 105 of 208 dates and the single FAIR held. Over all 209 dates the stock cleared the hurdle on 85 and beat SPY on 103 (median two-year return +17.9%). RICH held on 44 of 51 dates in 2014 and all 52 in 2017, on 1 of 53 in 2015 and 8 of 52 in 2016.
- **The industrial downturn was the time to buy, and the class could not say so.** The company's total orders were falling on 77 dates (2015-04-29 to 2016-10-14). All 77 beat SPY, 75 cleared the hurdle (median +57.1%), and RICH held on none. With orders rising, 132 dates: median +9.7%, 10 cleared, the call held on 106.
- **The orders sign was opposite to a signal's.** Rank correlations with the two-year return: orders -0.85, sales growth -0.81, P/E -0.53, P/E percentile -0.50, BASE growth -0.47, adjusted gap -0.38. In a cyclical stock weak current numbers came before good returns; the method reads them as bad news three times
  (EPS guide, BASE, signals).
- **The P/E percentile still sorted the dates under the class.** Below the 70th percentile (30 dates) the median was +52.1% and 23 cleared; from the 70th to the 89th (66) +35.3% and 35; at the 90th or higher (113) +10.6% and 27.
- **The multiple on depressed EPS misled again.** On 2016-01-15 the stock cost $87.99, 14.4 times a guide of $6.10 that was near its low, and returned +144.6%. The FY2018 guide was $9.40 by the end of 2017. This is the 2009-2010 pattern in a milder form.
- **In 2017 the caution paid relative to SPY, not in absolute terms:** all 52 dates lagged SPY, 51 of them with a positive two-year return.

**What could be used from this, once tested elsewhere:** (1) for a cyclical, RICH while orders fall and the guide has been cut deserves a second look, not an automatic pass; it failed on all 77 such dates here and on all 68 dates from April 2009 to July 2010; (2) when one label covers a whole range, the
P/E percentile inside it carried more information than the label; (3) RICH at the 90th percentile or higher with orders rising was the reliable form of the call (held on 85 of 87). These are observations on one stock through one mild cycle, with overlapping two-year windows (two or three independent observations). They are not evidence for a rule.

# 2018-2021 (hindsight)

The 209 weekly dates from 2018-01-05 to 2021-12-31, scored on 2026-12-23 only after their build, validation outputs, README part and firewall result were committed and pushed. Every date has its 6-month, 1-, 2-
and 3-year horizons. The definitions are those above; the tables come from `retro/generators/ph/findings_tables.py 2018,2019,2020,2021`.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-09-21) | 10 | +4.6% | -32.0% to +20.8% | 0 | 0 | -4.1% | 10 |
| class FAIR, legacy tier AVOID (2018-02-09 to 2018-04-20) | 3 | +13.4% | -20.1% to +21.2% | 0 | 0 | +2.0% | 2 |
| class FAIR, legacy tier WATCHLIST (2018-03-23 to 2018-10-05) | 20 | +9.8% | -38.5% to +23.7% | 0 | 0 | +3.0% | 12 |
| class CHEAP, legacy tier WATCHLIST (2018-06-22 to 2018-07-13) | 4 | +20.3% | +13.1% to +23.2% | 0 | 3 | +12.7% | 3 |
| class FAIR, legacy tier ACCUMULATE (2018-08-10 to 2018-11-30) | 7 | +34.4% | +25.7% to +60.4% | 4 | 7 | +10.0% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2018-10-19 to 2018-11-23) | 3 | +44.7% | +39.1% to +70.5% | 3 | 3 | +16.1% | 3 |
| class CHEAP, legacy tier BUY (2018-10-26 to 2018-12-28) | 5 | +83.4% | +55.0% to +92.1% | 5 | 5 | +28.4% | 5 |
| FY18E $9.4 (2018-01-05 to 2018-01-26) | 4 | +1.1% | -2.4% to +4.6% | 0 | 0 | -14.7% | 4 |
| FY18E $9.85 (2018-02-02 to 2018-04-20) | 12 | -15.7% | -38.5% to +21.2% | 0 | 0 | +2.0% | 7 |
| FY18E $10.1 (2018-04-27 to 2018-07-27) | 14 | +13.1% | -9.8% to +23.2% | 0 | 3 | +6.8% | 9 |
| FY19E $11.1 (2018-08-03 to 2018-10-26) | 13 | +23.7% | +8.0% to +55.0% | 3 | 6 | +3.0% | 13 |
| FY19E $11.4 (2018-11-02 to 2018-12-28) | 9 | +70.5% | +39.1% to +92.1% | 9 | 9 | +16.1% | 6 |
| latest print Q1 FY18 (2018-01-05 to 2018-01-26) | 4 | +1.1% | -2.4% to +4.6% | 0 | 0 | -14.7% | 4 |
| latest print Q2 FY18 (2018-02-02 to 2018-04-20) | 12 | -15.7% | -38.5% to +21.2% | 0 | 0 | +2.0% | 7 |
| latest print Q3 FY18 (2018-04-27 to 2018-07-27) | 14 | +13.1% | -9.8% to +23.2% | 0 | 3 | +6.8% | 9 |
| latest print Q4 FY18 (2018-08-03 to 2018-10-26) | 13 | +23.7% | +8.0% to +55.0% | 3 | 6 | +3.0% | 13 |
| latest print Q1 FY19 (2018-11-02 to 2018-12-28) | 9 | +70.5% | +39.1% to +92.1% | 9 | 9 | +16.1% | 6 |

Three years on, 47 of 52 cleared the hurdle and 47 beat SPY (+32.1% to +121.5%). One-year returns ran from -24.3% to +44.4%; the deepest fall inside the two years ran from -54.7% to -26.0%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-08-30) | 13 | +86.3% | +75.7% to +107.0% | 13 | 13 | +56.7% | 13 |
| class CHEAP, legacy tier ACCUMULATE (2019-01-18 to 2019-10-04) | 11 | +79.8% | +67.4% to +90.0% | 11 | 11 | +52.5% | 11 |
| class FAIR, legacy tier ACCUMULATE (2019-02-15 to 2019-09-20) | 10 | +77.0% | +63.1% to +88.9% | 10 | 10 | +32.8% | 0 |
| class FAIR, legacy tier WATCHLIST (2019-04-05 to 2019-04-26) | 4 | +77.9% | +72.8% to +78.2% | 4 | 4 | +22.7% | 0 |
| class RICH, legacy tier ACCUMULATE (2019-09-13 to 2019-10-18) | 4 | +64.3% | +62.9% to +65.3% | 4 | 4 | +57.8% | 0 |
| class RICH, legacy tier WATCHLIST (2019-10-25 to 2019-10-25) | 1 | +63.2% | +63.2% to +63.2% | 1 | 1 | +52.5% | 0 |
| class RICH, legacy tier AVOID (2019-11-01 to 2019-12-27) | 9 | +57.7% | +46.9% to +70.8% | 9 | 9 | +47.6% | 0 |
| FY19E $11.4 (2019-01-04 to 2019-01-25) | 4 | +80.4% | +71.9% to +84.2% | 4 | 4 | +25.7% | 4 |
| FY19E $11.6 (2019-02-01 to 2019-07-26) | 26 | +80.9% | +63.1% to +107.0% | 26 | 26 | +33.3% | 13 |
| FY20E $11.9 (2019-08-02 to 2019-10-25) | 13 | +69.5% | +62.9% to +90.9% | 13 | 13 | +60.4% | 7 |
| FY20E $10.5 (2019-11-01 to 2019-12-27) | 9 | +57.7% | +46.9% to +70.8% | 9 | 9 | +47.6% | 0 |
| latest print Q1 FY19 (2019-01-04 to 2019-01-25) | 4 | +80.4% | +71.9% to +84.2% | 4 | 4 | +25.7% | 4 |
| latest print Q2 FY19 (2019-02-01 to 2019-04-26) | 13 | +75.7% | +63.1% to +94.6% | 13 | 13 | +23.3% | 4 |
| latest print Q3 FY19 (2019-05-03 to 2019-07-26) | 13 | +86.3% | +72.6% to +107.0% | 13 | 13 | +53.5% | 9 |
| latest print Q4 FY19 (2019-08-02 to 2019-10-25) | 13 | +69.5% | +62.9% to +90.9% | 13 | 13 | +60.4% | 7 |
| latest print Q1 FY20 (2019-11-01 to 2019-12-27) | 9 | +57.7% | +46.9% to +70.8% | 9 | 9 | +47.6% | 0 |

Three years on, 42 of 52 cleared the hurdle and 49 beat SPY (+38.7% to +121.3%). One-year returns ran from -35.2% to +39.0%; the deepest fall inside the two years was -54.7% on every date.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 30 | +31.9% | +8.4% to +62.2% | 14 | 28 | +38.4% | 2 |
| class RICH, legacy tier WATCHLIST (2020-02-28 to 2020-06-05) | 2 | +64.5% | +45.8% to +64.5% | 2 | 2 | +65.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2020-03-06 to 2020-07-31) | 10 | +50.9% | +33.6% to +76.7% | 10 | 10 | +64.7% | 0 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-05-15) | 9 | +103.1% | +72.9% to +191.0% | 9 | 9 | +118.4% | 9 |
| class FAIR, legacy tier BUY (2020-04-09 to 2020-05-22) | 2 | +94.0% | +59.9% to +94.0% | 2 | 2 | +109.1% | 0 |
| FY20E $10.5 (2020-01-03 to 2020-01-24) | 4 | +61.6% | +56.4% to +62.2% | 4 | 4 | +47.3% | 0 |
| FY20E $10.6 (2020-01-31 to 2020-04-24) | 13 | +94.0% | +43.0% to +191.0% | 13 | 13 | +109.1% | 6 |
| FY20E $11.8 (2020-05-01 to 2020-07-31) | 14 | +51.4% | +33.6% to +81.9% | 14 | 14 | +65.5% | 3 |
| FY21E $7.91 (2020-08-07 to 2020-10-30) | 13 | +31.9% | +17.9% to +52.3% | 6 | 13 | +38.4% | 0 |
| FY21E $10.2 (2020-11-06 to 2020-12-31) | 9 | +11.3% | +8.4% to +29.0% | 0 | 7 | +3.8% | 2 |
| latest print Q1 FY20 (2020-01-03 to 2020-01-24) | 4 | +61.6% | +56.4% to +62.2% | 4 | 4 | +47.3% | 0 |
| latest print Q2 FY20 (2020-01-31 to 2020-04-24) | 13 | +94.0% | +43.0% to +191.0% | 13 | 13 | +109.1% | 6 |
| latest print Q3 FY20 (2020-05-01 to 2020-07-31) | 14 | +51.4% | +33.6% to +81.9% | 14 | 14 | +65.5% | 3 |
| latest print Q4 FY20 (2020-08-07 to 2020-10-30) | 13 | +31.9% | +17.9% to +52.3% | 6 | 13 | +38.4% | 0 |
| latest print Q1 FY21 (2020-11-06 to 2020-12-31) | 9 | +11.3% | +8.4% to +29.0% | 0 | 7 | +3.8% | 2 |

Three years on, 52 of 53 cleared the hurdle and all 53 beat SPY (+47.1% to +221.0%). One-year returns ran from +12.2% to +207.1%; the deepest fall inside the two years ran from -54.7% to -18.9%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | +28.8% | +0.3% to +53.5% | 21 | 50 | +2.5% | 2 |
| FY21E $10.2 (2021-01-08 to 2021-01-29) | 4 | +14.5% | +13.1% to +24.3% | 0 | 4 | +1.9% | 0 |
| FY21E $12.2 (2021-02-05 to 2021-04-23) | 12 | +11.3% | +0.3% to +30.5% | 0 | 10 | -7.6% | 2 |
| FY21E $13.1 (2021-04-30 to 2021-07-30) | 14 | +25.9% | +3.7% to +35.4% | 3 | 14 | -0.9% | 0 |
| FY22E $14.5 (2021-08-06 to 2021-10-29) | 13 | +38.2% | +27.0% to +49.3% | 11 | 13 | +16.1% | 0 |
| FY22E $14.9 (2021-11-05 to 2021-12-31) | 9 | +43.5% | +26.3% to +53.5% | 7 | 9 | +15.5% | 0 |
| latest print Q1 FY21 (2021-01-08 to 2021-01-29) | 4 | +14.5% | +13.1% to +24.3% | 0 | 4 | +1.9% | 0 |
| latest print Q2 FY21 (2021-02-05 to 2021-04-23) | 12 | +11.3% | +0.3% to +30.5% | 0 | 10 | -7.6% | 2 |
| latest print Q3 FY21 (2021-04-30 to 2021-07-30) | 14 | +25.9% | +3.7% to +35.4% | 3 | 14 | -0.9% | 0 |
| latest print Q4 FY21 (2021-08-06 to 2021-10-29) | 13 | +38.2% | +27.0% to +49.3% | 11 | 13 | +16.1% | 0 |
| latest print Q1 FY22 (2021-11-05 to 2021-12-31) | 9 | +43.5% | +26.3% to +53.5% | 7 | 9 | +15.5% | 0 |

Three years on, all 52 cleared the hurdle and beat SPY (+66.6% to +135.1%). One-year returns ran from -19.0% to +18.1%; the deepest fall inside the two years ran from -29.2% to -27.9%.

## What the labels of 2018-2021 suggest (hypotheses only)

- **CHEAP worked, RICH did not.** CHEAP held on 44 of 45 dates (median two-year return +83.4%, 41 cleared the hurdle, 44 beat SPY). RICH held on 14 of 118 (median +34.5%, 61 cleared, 104 beat SPY), 10 of them in 2018. FAIR held on 18 of 46. Over all 209 dates the median was +40.9%,
  122 cleared and 171 beat SPY, so part of CHEAP's record is the period itself.
- **The P/E percentile sorted the dates again, up to the 90th.** Below the 30th (23 dates) the median was +89.2% and all cleared; 30th to 49th (44) +69.5% and 41; 50th to 69th (26) +33.6% and 13; 70th to 89th (19) -2.0% and 1; at the 90th or higher (97) +29.7% and 44, 87 of them ahead of SPY.
  Rank correlations with the two-year return: P/E -0.68, P/E percentile -0.67, gap to the EPP floor -0.62, BASE growth -0.51, orders -0.37, sales growth -0.30, adjusted gap +0.08.
- **Falling orders came before good returns for a third time.** Total orders were falling on 92 dates in a row (2019-05-03 to 2021-01-29): median +59.9%, 72 cleared, 90 beat SPY. RICH held on 2 of the 60 among them; CHEAP on all 25.
- **The form of RICH that looked reliable in 2014-2017 failed here.** At the 90th percentile or higher with orders not falling it held on 8 of 54 dates (85 of 87 before). In 2021 the multiple stood on guides that the company went on raising: the FY2021 midpoint went from $7.91 to $13.11 and the year gave $13.35.
- **RICH from August 2020 held on 4 of 74 dates,** and the choice of basis does not explain it: on the company's adjusted ranges only 16 of those dates would have been FAIR.
- **After the withdrawal** (14 dates, May to July 2020) every date cleared the hurdle. Three were CHEAP; the ten RICH calls rested on Q3 FY20's sales growth and pre-tax margin change.
- **CHEAP does not protect against a shock.** Every date of 2019 saw a fall of 54.7% from its price path's peak within two years, the CHEAP ones too; the one-year returns of that year start at -35.2%.

**What could be used from this, once tested elsewhere:** (1) CHEAP with the P/E below the 50th percentile of its own range was the dependable signal here (42 dates, all held); (2) RICH while orders fall and the guide has just been cut has now failed in 2009-2010, 2015-2016 and 2019-2021 on this stock:
treat it as "wait for the turn", not as a sell; (3) RICH at a high percentile said little about this compounder's next two years once EPS guides were rising, so on its own it is a reason not to add, not a reason to leave. These are observations on one stock, with overlapping two-year windows
(two or three independent observations) that all end in a strong market for industrials. They are not evidence for a rule.

# 2022-2026 (hindsight)

The 259 weekly dates from 2022-01-07 to 2026-12-18, scored on 2026-12-24 on closes to 2026-12-23, only after their build, validation outputs, README part and firewall result were committed and pushed. The definitions are those above; the tables come
from `retro/generators/ph/findings_tables.py 2022,2023,2024`.

**Windows still open.** Two years are complete for the 155 dates to 2024-12-20, three years for the 103 to 2023-12-22, one year for the 207 to 2025-12-19 and six months for the 233 to 2026-06-18. The 26 dates from 2026-06-26 have no horizon yet, and 2026-12-18 only three closes after it.
On dates with an open two-year window the `within_2y` figures (high, low, drawdown) cover the days so far. Yahoo's file has no close for 2026-12-22, for PH, SPY or the S&P 500.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 33 | +107.0% | +43.4% to +141.7% | 33 | 33 | +65.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2022-03-04 to 2022-10-14) | 18 | +109.8% | +92.6% to +165.6% | 18 | 18 | +82.9% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-06-17 to 2022-06-17) | 1 | +119.0% | +119.0% to +119.0% | 1 | 1 | +95.0% | 0 |
| FY22E $14.9 (2022-01-07 to 2022-01-28) | 4 | +53.5% | +43.4% to +56.3% | 4 | 4 | +21.3% | 0 |
| FY22E $14.7 (2022-02-04 to 2022-04-29) | 13 | +93.4% | +72.0% to +110.6% | 13 | 13 | +42.0% | 0 |
| FY22E $13.2 (2022-05-06 to 2022-07-29) | 13 | +107.0% | +89.5% to +124.0% | 13 | 13 | +73.7% | 0 |
| FY23E $16.5 (2022-08-05 to 2022-10-28) | 13 | +131.1% | +76.8% to +165.6% | 13 | 13 | +85.5% | 0 |
| FY23E $13.2 (2022-11-04 to 2022-12-30) | 9 | +133.4% | +117.4% to +141.2% | 9 | 9 | +85.8% | 0 |
| latest print Q1 FY22 (2022-01-07 to 2022-01-28) | 4 | +53.5% | +43.4% to +56.3% | 4 | 4 | +21.3% | 0 |
| latest print Q2 FY22 (2022-02-04 to 2022-04-29) | 13 | +93.4% | +72.0% to +110.6% | 13 | 13 | +42.0% | 0 |
| latest print Q3 FY22 (2022-05-06 to 2022-07-29) | 13 | +107.0% | +89.5% to +124.0% | 13 | 13 | +73.7% | 0 |
| latest print Q4 FY22 (2022-08-05 to 2022-10-28) | 13 | +131.1% | +76.8% to +165.6% | 13 | 13 | +85.5% | 0 |
| latest print Q1 FY23 (2022-11-04 to 2022-12-30) | 9 | +133.4% | +117.4% to +141.2% | 9 | 9 | +85.8% | 0 |

Three years on, all 52 cleared the hurdle and beat SPY (+98.2% to +220.6%). One-year returns ran from -3.1% to +63.1%; the deepest fall inside the two years ran from -27.9% to -15.9%.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 52 | +96.2% | +69.5% to +123.2% | 52 | 52 | +70.4% | 0 |
| FY23E $13.2 (2023-01-06 to 2023-01-27) | 4 | +111.7% | +104.8% to +123.2% | 4 | 4 | +85.4% | 0 |
| FY23E $13.8 (2023-02-03 to 2023-04-28) | 13 | +87.6% | +69.5% to +107.9% | 13 | 13 | +79.9% | 0 |
| FY23E $14.9 (2023-05-05 to 2023-07-28) | 13 | +88.2% | +82.1% to +110.4% | 13 | 13 | +68.9% | 0 |
| FY24E $18.6 (2023-08-04 to 2023-10-27) | 13 | +89.0% | +76.7% to +115.0% | 13 | 13 | +69.9% | 0 |
| FY24E $19.1 (2023-11-03 to 2023-12-29) | 9 | +96.8% | +92.9% to +103.6% | 9 | 9 | +59.1% | 0 |
| latest print Q1 FY23 (2023-01-06 to 2023-01-27) | 4 | +111.7% | +104.8% to +123.2% | 4 | 4 | +85.4% | 0 |
| latest print Q2 FY23 (2023-02-03 to 2023-04-28) | 13 | +87.6% | +69.5% to +107.9% | 13 | 13 | +79.9% | 0 |
| latest print Q3 FY23 (2023-05-05 to 2023-07-28) | 13 | +88.2% | +82.1% to +110.4% | 13 | 13 | +68.9% | 0 |
| latest print Q4 FY23 (2023-08-04 to 2023-10-27) | 13 | +89.0% | +76.7% to +115.0% | 13 | 13 | +69.9% | 0 |
| latest print Q1 FY24 (2023-11-03 to 2023-12-29) | 9 | +96.8% | +92.9% to +103.6% | 9 | 9 | +59.1% | 0 |

Three years on, all 51 dates with that horizon cleared the hurdle and beat SPY (+105.4% to +214.8%). One-year returns ran from +26.7% to +83.2%; the deepest fall inside the two years ran from -27.1% to -14.5%.

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 51 | +71.0% | +25.4% to +104.7% | 49 | 51 | +46.9% | 0 |
| FY24E $19.1 (2024-01-05 to 2024-01-26) | 4 | +103.6% | +100.7% to +104.7% | 4 | 4 | +56.3% | 0 |
| FY24E $20.3 (2024-02-02 to 2024-04-26) | 13 | +81.3% | +62.3% to +95.3% | 13 | 13 | +42.2% | 0 |
| FY24E $20.9 (2024-05-03 to 2024-08-02) | 14 | +80.6% | +59.1% to +94.3% | 14 | 14 | +60.0% | 0 |
| FY25E $23 (2024-08-09 to 2024-10-25) | 12 | +63.1% | +44.0% to +90.9% | 12 | 12 | +49.7% | 0 |
| FY25E $23.1 (2024-11-01 to 2024-12-20) | 8 | +38.9% | +25.4% to +47.5% | 6 | 8 | +35.3% | 0 |
| latest print Q1 FY24 (2024-01-05 to 2024-01-26) | 4 | +103.6% | +100.7% to +104.7% | 4 | 4 | +56.3% | 0 |
| latest print Q2 FY24 (2024-02-02 to 2024-04-26) | 13 | +81.3% | +62.3% to +95.3% | 13 | 13 | +42.2% | 0 |
| latest print Q3 FY24 (2024-05-03 to 2024-08-02) | 14 | +80.6% | +59.1% to +94.3% | 14 | 14 | +60.0% | 0 |
| latest print Q4 FY24 (2024-08-09 to 2024-10-25) | 12 | +63.1% | +44.0% to +90.9% | 12 | 12 | +49.7% | 0 |
| latest print Q1 FY25 (2024-11-01 to 2024-12-20) | 8 | +38.9% | +25.4% to +47.5% | 6 | 8 | +35.3% | 0 |

The table holds the 51 dates with a two-year horizon; 2024-12-27 has none yet. One-year returns ran from -7.6% to +45.4%; the deepest fall inside the two years ran from -27.1% to -26.8%.

## 2025 and 2026: no two-year result yet

| Dates | Class | Horizon | Dates with it | Median total return | Range | Beat SPY |
|---|---|---|---|---|---|---|
| 2025 (52) | RICH 52 | 6 months | 52 | +25.1% | -0.6% to +48.3% | 44 |
| 2025 (52) | RICH 52 | 1 year | 51 | +35.4% | +4.8% to +77.5% | 47 |
| 2026 (51) | RICH 51 | 6 months | 25 | +4.6% | -9.2% to +11.2% | 7 |

## What the labels of 2022-2026 suggest (hypotheses only)

- **No call held.** All 155 scored dates beat SPY and 153 cleared the hurdle (median +91.9%). The 136 RICH dates should have missed it and the 19 FAIR dates should have landed near SPY; each of the 155 was wrong on the same side.
- **Inside RICH and FAIR the P/E percentile still ranked the dates.** Below the 50th (7 dates) the median was +152.4%, 50th to 69th (4) +115.0%, 70th to 79th (12) +107.4%, 80th to 89th (69) +96.8%, at the 90th or higher (63) +78.5%. Rank correlations with the two-year return: percentile -0.72, P/E -0.66,
  gap to the EPP floor -0.64, BASE growth -0.15, sales growth +0.30, orders +0.51, adjusted gap +0.57. It ranked good returns against better ones, so it would not have kept anyone out of a loss.
- **EPS did the work, and reported EPS more than the label could show.** It went from $10.09 in FY2022 to $28.48 in FY2026, a rise that starts from a year with a hedge loss of $7.79 a share before tax. The multiple rose too, from about 21x to about 31x the current-year guide.
- **The Meggitt guide was read as damage.** On 2022-11-04 the first guide with the purchase cut the reported midpoint from $16.53 to $13.20 and BASE to -0.9%; the 13 dates on it returned +104.8% to +141.2%.
- **The price of waiting was small.** The deepest fall inside any completed two-year window was 27.9%.
- **2026 may be different, and is not known yet.** The 25 dates of 2026 with a six-month horizon returned a median of +4.6%, and 7 beat SPY.

**What could be used from this, once tested elsewhere:** (1) RICH at a high percentile did not say "sell" on this compounder while the company kept raising its guide; (2) the percentile was more useful to rank entry dates than to rule them out; (3) reported EPS in a year with a large purchase
understates what the year is worth to the next two, and the company's own reconciliation says by how much. These are observations on one stock in one rising market, with overlapping two-year windows (one or two independent observations). They are not evidence for a rule.

# PH across 2008-2026 (HINDSIGHT)

Computed on 2026-12-24 by `python3 retro/tools/all_years_summary.py PH` from the archived models and outcomes; nothing was rebuilt. Labels and hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 887 scored dates overlap heavily: they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 229 | 172 (75%) | 73% | +46.2% | +8.7 | 68% |
| FAIR | 77 | 30 (39%) | 40% | +59.4% | +8.6 | 61% |
| RICH | 581 | 155 (27%) | 27% | +41.2% | +16.0 | 72% |
| All | 887 | 357 (40%) |  | +42.6% | +13.4 | 70% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 34.44-85.00 | 46/6/0 | -2.0% | +9.1 | 14 | 43 of 52 |
| 2009 | 28.63-56.26 | 15/0/38 | +93.8% | +48.6 | 50 | 15 of 53 |
| 2010 | 54.97-86.30 | 22/0/30 | +33.4% | +3.8 | 29 | 5 of 52 |
| 2011 | 62.32-96.56 | 52/0/0 | +18.5% | -9.0 | 23 | 23 of 52 |
| 2012 | 73.90-90.15 | 49/3/0 | +50.5% | +6.2 | 51 | 51 of 52 |
| 2013 | 85.55-128.64 | 0/2/51 | +23.5% | -10.4 | 15 | 38 of 53 |
| 2014 | 104.42-131.84 | 0/1/51 | -3.5% | -17.7 | 0 | 45 of 52 |
| 2015 | 93.62-129.16 | 0/0/53 | +43.0% | +21.7 | 42 | 1 of 53 |
| 2016 | 87.99-142.75 | 0/0/52 | +52.6% | +15.3 | 43 | 8 of 52 |
| 2017 | 141.49-199.58 | 0/0/52 | +9.7% | -13.7 | 0 | 52 of 52 |
| 2018 | 145.46-210.94 | 12/30/10 | +16.8% | -4.0 | 12 | 39 of 52 |
| 2019 | 151.33-207.00 | 24/14/14 | +75.5% | +28.3 | 52 | 24 of 52 |
| 2020 | 102.43-275.74 | 9/2/42 | +47.3% | +15.8 | 37 | 11 of 53 |
| 2021 | 264.61-334.00 | 0/0/52 | +28.6% | +24.4 | 21 | 2 of 52 |
| 2022 | 236.37-326.93 | 0/19/33 | +109.3% | +72.8 | 52 | 0 of 52 |
| 2023 | 304.92-460.70 | 0/0/52 | +96.0% | +45.5 | 52 | 0 of 52 |
| 2024 | 453.55-706.87 | 0/0/51 | +71.0% | +35.2 | 49 | 0 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 153 | +60.5% | +15.7 | 78% |
| tier ACCUMULATE | 118 | +38.9% | +7.8 | 69% |
| tier WATCHLIST | 98 | +26.0% | -2.8 | 40% |
| tier AVOID | 518 | +41.0% | +17.2 | 73% |
| price below the EPP floor | 44 | +120.9% | +66.5 | 100% |
| price above the EPP floor | 843 | +40.5% | +12.3 | 68% |
| CHEAP on the highest EPS of the history | 165 | +43.5% | +7.0 | 68% |
| CHEAP on a lower EPS | 64 | +71.6% | +27.7 | 67% |
| label holds in every robustness variant | 573 | +45.5% | +16.4 | 74% |
| label changes in some variant | 314 | +36.1% | +6.5 | 61% |

- **CHEAP and the base rate are level.** CHEAP was right on 172 of 229 dates (75%), against 73% for calling every date CHEAP: the stock beat SPY or cleared the hurdle on most dates whatever the label. FAIR was right on 39% against 40%, RICH on 27% against 27%. The class added almost nothing over seventeen years.
- **RICH cost the most.** The 581 RICH dates returned a median of +41.2% and 72% of them beat SPY, a higher share than CHEAP's 68%. RICH held in 2013, 2014 and 2017 (132 of 154 dates) and on 23 of the 427 others.
- **Below the EPP floor is the one group that never failed.** All 44 such dates (2008, 2009, 2011, 2012 and 2020) cleared the hurdle and beat SPY, median +120.9%. They come from three or four separate falls, and the price has not been below the floor since 2020.
- **BUY was right on 133 of 153 dates (87%)** and beat SPY on 78%. ACCUMULATE (69%), AVOID (73%) and WATCHLIST (40%) do not rank below it in order.
- **The percentile ranks dates within a year, less so across years.** Its rank correlation with the two-year return is -0.26 over all dates, with the right sign in fifteen of seventeen years; the EPP gap has -0.22 and fourteen. The entry price has +0.16 over all dates: the later and dearer, the better. The adjusted gap (-0.06) and
  the proxy composite (-0.21) have the wrong sign. End prices of one year's dates overlap, so a lower entry price raises the return by arithmetic: read the year counts with care.
- **Robust labels were no better:** right on 40% of dates, like those that change in some variant.
- **The kind** is DURABLE on every date; today's live profile says CYCLICAL. It changes the label only.
- **Not scored yet:** the 52 RICH dates from 2024-12-27 to 2025-12-19 returned a median of +35.5% in one year and 48 beat SPY. The last date, 2026-12-18, is RICH, tier AVOID, at $939.69 and 31.3x the FY2027 guide.
- **Hypotheses, to test elsewhere and never to fold into PH's method:** (1) for an industrial that compounds, a price below the trough-multiple floor is a buy signal, and a high percentile alone is a reason not to add rather than to leave; (2) RICH held only where an industrial slowdown or a fall of the whole market came inside the two years (2013-2014, 2017),
  which the label itself did not foresee; (3) a mix of adjusted and reported EPS in one window makes RICH more likely after a change of basis, which is worth measuring on every ticker that changed.
