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
