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
