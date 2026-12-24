# TT retrospective findings (hindsight)

The first part covers 2008-2009, the second 2010-2013, the third 2014-2017, the fourth 2018-2021, the fifth 2022-2026; the last section goes across all years.

Patterns seen in `outcome.json` for the TT weekly dates: 105 from 2008-01-04 to 2009-12-31, all Ingersoll-Rand (NYSE: IR). They are **labels and hypotheses**: never feed them back into the method
or the fact sheet, and never into another ticker's. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed (8b2cd8e7a, 9ddea4050,
77451c8fd), on 2026-12-23. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today DURABLE, risk 1; then DURABLE, risk 2) was first seen there. Every date
has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), RICH
should miss the hurdle, FAIR should land within 15 points of SPY. The tables come from `retro/generators/tt/findings_tables.py 2008,2009`.


## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2008-01-04 to 2008-01-04) | 1 | -12.1% | -12.1% to -12.1% | 0 | 1 | -41.6% | 1 |
| class CHEAP, legacy tier WATCHLIST (2008-01-11 to 2008-02-01) | 3 | -6.5% | -12.6% to -4.3% | 0 | 3 | -33.1% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-18 to 2008-02-08) | 2 | +3.1% | -8.8% to +3.1% | 0 | 2 | -28.8% | 2 |
| class CHEAP, legacy tier BUY (2008-02-15 to 2008-12-26) | 46 | -1.8% | -21.3% to +224.1% | 13 | 35 | -7.5% | 35 |
| FY07E $2.67 (2008-01-04 to 2008-02-08) | 6 | -6.5% | -12.6% to +3.1% | 0 | 6 | -33.0% | 6 |
| FY08E $3.85 (2008-02-15 to 2008-10-10) | 35 | -10.1% | -21.3% to +96.0% | 2 | 24 | -17.6% | 24 |
| FY08E $3.45 (2008-10-17 to 2008-12-12) | 9 | +164.9% | +92.7% to +224.1% | 9 | 9 | +132.0% | 9 |
| FY08E $3.05 (2008-12-19 to 2008-12-26) | 2 | +192.6% | +186.1% to +192.6% | 2 | 2 | +125.8% | 2 |
| latest print Q3 2007 (2008-01-04 to 2008-02-08) | 6 | -6.5% | -12.6% to +3.1% | 0 | 6 | -33.0% | 6 |
| latest print Q4 2007 (2008-02-15 to 2008-04-25) | 11 | -16.8% | -21.3% to -11.1% | 0 | 1 | -33.5% | 1 |
| latest print Q1 2008 (2008-05-01 to 2008-07-25) | 13 | -6.4% | -15.2% to +5.8% | 0 | 12 | -17.6% | 12 |
| latest print Q2 2008 (2008-08-01 to 2008-10-17) | 12 | +0.0% | -10.1% to +96.0% | 3 | 12 | -1.9% | 12 |
| latest print Q3 2008 (2008-10-24 to 2008-12-26) | 10 | +182.7% | +117.9% to +224.1% | 10 | 10 | +132.0% | 10 |

3y (52 dates with one): 10 of 52 cleared, 43 beat SPY; range -24.9% to +150.4%

1-year total returns: -70.7% to 184.3%. 2-year return less SPY: -10.8 to 167.2 points.
Deepest fall inside the two years: -74.6% to -40.9%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-07-10) | 21 | +183.0% | +129.2% to +284.0% | 21 | 21 | +133.3% | 21 |
| class CHEAP, legacy tier ACCUMULATE (2009-05-01 to 2009-07-17) | 8 | +109.1% | +93.3% to +134.8% | 8 | 8 | +96.1% | 8 |
| class RICH, legacy tier WATCHLIST (2009-07-24 to 2009-08-14) | 4 | +31.7% | +7.0% to +49.2% | 1 | 1 | +50.4% | 3 |
| class RICH, legacy tier AVOID (2009-08-21 to 2009-12-31) | 20 | -5.5% | -17.8% to +13.3% | 0 | 0 | +25.9% | 20 |
| FY08E $3.05 (2009-01-02 to 2009-02-06) | 6 | +178.2% | +136.7% to +196.1% | 6 | 6 | +126.8% | 6 |
| FY09E $2.05 (2009-02-12 to 2009-03-27) | 7 | +226.8% | +183.0% to +284.0% | 7 | 7 | +176.0% | 7 |
| FY09E $1.4 (2009-04-03 to 2009-04-17) | 3 | +192.7% | +173.5% to +196.2% | 3 | 3 | +143.7% | 3 |
| FY09E $1.65 (2009-04-23 to 2009-12-31) | 37 | +5.4% | -17.8% to +153.6% | 14 | 14 | +39.2% | 36 |
| latest print Q3 2008 (2009-01-02 to 2009-02-06) | 6 | +178.2% | +136.7% to +196.1% | 6 | 6 | +126.8% | 6 |
| latest print Q4 2008 (2009-02-12 to 2009-04-17) | 10 | +222.8% | +173.5% to +284.0% | 10 | 10 | +168.0% | 10 |
| latest print Q1 2009 (2009-04-23 to 2009-07-17) | 13 | +129.2% | +93.3% to +153.6% | 13 | 13 | +99.5% | 13 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +3.3% | -12.2% to +49.2% | 1 | 1 | +38.9% | 12 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | -12.0% | -17.8% to +4.5% | 0 | 0 | +14.9% | 11 |

3y (53 dates with one): 34 of 53 cleared, 48 beat SPY; range +28.3% to +226.8%

1-year total returns: 8.7% to 189.9%. 2-year return less SPY: -36.9 to 185.4 points.
Deepest fall inside the two years: -49.2% to -18.7%.

## What the labels suggest (hypotheses only)

- **The turn to RICH came in the right quarter.** CHEAP held on 69 of 80 dates and cleared the hurdle on 42 (median +93%); RICH held on 23 of 24 (median -4%), missing only its first date, 2009-07-24 (+49%). The class changed on a price move,
  with the midpoint of the EPS guide unchanged. Over three years the RICH dates did better than that sounds: +28% to +58%, 19 of 24 ahead of SPY, 5 clearing the hurdle.
- **The early CHEAP dates failed.** No CHEAP date before 2008-10-03 cleared the hurdle. Those of 2008-02-15 to 2008-05-01 are 11 of the 12 calls that did not hold (-21% to -11%; 2008-02-22 held narrowly): the multiple looked low (10-12 times)
  on a guide of $3.80-3.90 that counted a purchase still to close. The guide then fell to $3.00-3.10, and the first one for 2009 was $1.85-2.25. Waiting for the closing would have moved four of these dates to FAIR.
- **The distance to the panic floor sorted only the extremes.** At 40% or more under the floor all 27 dates held and 26 cleared the hurdle (median +183%); 20% to 40% under it 23 of 33 held and 2 cleared (median -10%); from there to the floor 18 of
  19 held and 14 cleared; above it 1 of 26 cleared. The middle fails because the floor stood on the guide that was later cut. The rank correlation of the gap with the two-year return is -0.50, that of the price alone -0.92.
- **The scores did not order the dates.** The rank correlation with the two-year return is -0.01 for the adjusted gap and -0.20 for the proxy composite: the signals were strongest before the fall.

**What could be used from this, once tested elsewhere:** a CHEAP that rests on guided EPS from a purchase not yet closed, or on a guide not yet tested by a downturn, deserves a second look at last year's EPS; and a gap of 40% or more under the floor was worth more than
the class. Both are observations on one stock through one crash, with overlapping two-year windows (effectively two or three independent observations). They are not evidence for a rule.

# 2010-2013 (hindsight)

209 dates from 2010-01-08 to 2013-12-31, all Ingersoll-Rand plc (NYSE: IR), scored on 2026-12-23 after the build, validation outputs, README part and firewall result were committed and pushed. Labels and hypotheses only, as above. Every date has its four horizons. Windows that cross 2013-12-02 hold the value of the Allegion
shares once, as if kept in the shares (Yahoo's factor). The tables come from `retro/generators/tt/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-12-31) | 21 | +9.7% | -10.6% to +23.4% | 0 | 0 | -1.9% | 21 |
| class CHEAP, legacy tier ACCUMULATE (2010-02-12 to 2010-02-12) | 1 | +23.5% | +23.5% to +23.5% | 0 | 0 | +23.7% | 0 |
| class CHEAP, legacy tier WATCHLIST (2010-02-19 to 2010-08-27) | 8 | +22.5% | +16.0% to +39.4% | 1 | 2 | +9.8% | 2 |
| class FAIR, legacy tier WATCHLIST (2010-04-09 to 2010-10-29) | 17 | +26.6% | +8.5% to +37.4% | 5 | 3 | +4.6% | 15 |
| class FAIR, legacy tier AVOID (2010-10-08 to 2010-11-26) | 5 | +18.4% | +15.9% to +19.7% | 0 | 0 | +0.1% | 5 |
| FY09E $1.65 (2010-01-08 to 2010-02-05) | 5 | -1.5% | -10.6% to +16.2% | 0 | 0 | +11.6% | 5 |
| FY10E $2.4 (2010-02-12 to 2010-04-16) | 10 | +19.5% | +8.5% to +28.9% | 0 | 1 | +9.8% | 3 |
| FY10E $2.175 (2010-04-23 to 2010-07-16) | 13 | +15.1% | +4.5% to +30.0% | 0 | 0 | +0.7% | 13 |
| FY10E $2.28 (2010-07-23 to 2010-10-15) | 13 | +30.1% | +10.6% to +39.4% | 6 | 4 | +4.6% | 11 |
| FY10E $2.35 (2010-10-22 to 2010-12-31) | 11 | +14.1% | +1.8% to +20.8% | 0 | 0 | -4.0% | 11 |
| latest print Q3 2009 (2010-01-08 to 2010-02-05) | 5 | -1.5% | -10.6% to +16.2% | 0 | 0 | +11.6% | 5 |
| latest print Q4 2009 (2010-02-12 to 2010-04-16) | 10 | +19.5% | +8.5% to +28.9% | 0 | 1 | +9.8% | 3 |
| latest print Q1 2010 (2010-04-23 to 2010-07-16) | 13 | +15.1% | +4.5% to +30.0% | 0 | 0 | +0.7% | 13 |
| latest print Q2 2010 (2010-07-23 to 2010-10-15) | 13 | +30.1% | +10.6% to +39.4% | 6 | 4 | +4.6% | 11 |
| latest print Q3 2010 (2010-10-22 to 2010-12-31) | 11 | +14.1% | +1.8% to +20.8% | 0 | 0 | -4.0% | 11 |

3y (52 dates with one): 43 of 52 cleared, 46 beat SPY; range +38.0% to +91.9%

1-year total returns: -34.4% to 52.6%. 2-year return less SPY: -26.7 to 5.5 points.
Deepest fall inside the two years: -49.2% to -49.2%.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-02-04) | 5 | +10.4% | +7.4% to +13.3% | 0 | 0 | -8.2% | 5 |
| class CHEAP, legacy tier ACCUMULATE (2011-02-10 to 2011-07-15) | 21 | +17.5% | +9.8% to +35.5% | 2 | 2 | -2.8% | 3 |
| class CHEAP, legacy tier BUY (2011-06-17 to 2011-12-30) | 26 | +114.1% | +27.0% to +158.7% | 25 | 24 | +73.6% | 25 |
| FY10E $2.35 (2011-01-07 to 2011-02-04) | 5 | +10.4% | +7.4% to +13.3% | 0 | 0 | -8.2% | 5 |
| FY11E $3 (2011-02-10 to 2011-09-23) | 33 | +22.2% | +9.8% to +123.3% | 13 | 12 | +3.4% | 14 |
| FY11E $2.75 (2011-09-30 to 2011-10-14) | 3 | +136.1% | +119.7% to +136.7% | 3 | 3 | +92.7% | 3 |
| FY11E $2.73 (2011-10-21 to 2011-12-30) | 11 | +121.7% | +112.4% to +158.7% | 11 | 11 | +82.5% | 11 |
| latest print Q3 2010 (2011-01-07 to 2011-02-04) | 5 | +10.4% | +7.4% to +13.3% | 0 | 0 | -8.2% | 5 |
| latest print Q4 2010 (2011-02-10 to 2011-04-15) | 10 | +16.9% | +14.9% to +20.7% | 0 | 0 | -2.9% | 0 |
| latest print Q1 2011 (2011-04-21 to 2011-07-15) | 13 | +22.2% | +9.8% to +35.5% | 3 | 2 | +3.4% | 4 |
| latest print Q2 2011 (2011-07-22 to 2011-10-14) | 13 | +99.3% | +56.0% to +136.7% | 13 | 13 | +66.2% | 13 |
| latest print Q3 2011 (2011-10-21 to 2011-12-30) | 11 | +121.7% | +112.4% to +158.7% | 11 | 11 | +82.5% | 11 |

3y (52 dates with one): 47 of 52 cleared, 52 beat SPY; range +48.1% to +188.1%

1-year total returns: -30.4% to 70.4%. 2-year return less SPY: -13.5 to 107.1 points.
Deepest fall inside the two years: -49.2% to -12.4%.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-02-03) | 5 | +132.1% | +93.6% to +143.6% | 5 | 5 | +78.6% | 5 |
| class CHEAP, legacy tier ACCUMULATE (2012-02-09 to 2012-10-12) | 23 | +86.3% | +58.8% to +104.1% | 23 | 23 | +64.3% | 23 |
| class FAIR, legacy tier ACCUMULATE (2012-04-27 to 2012-11-16) | 11 | +76.5% | +60.9% to +90.3% | 11 | 11 | +60.6% | 0 |
| class FAIR, legacy tier WATCHLIST (2012-08-17 to 2012-12-28) | 6 | +70.9% | +56.7% to +77.0% | 6 | 6 | +59.2% | 0 |
| class RICH, legacy tier WATCHLIST (2012-08-24 to 2012-12-14) | 7 | +67.5% | +62.3% to +68.8% | 7 | 7 | +54.8% | 0 |
| FY11E $2.73 (2012-01-06 to 2012-02-03) | 5 | +132.1% | +93.6% to +143.6% | 5 | 5 | +78.6% | 5 |
| FY12E $3 (2012-02-09 to 2012-07-13) | 23 | +86.3% | +72.3% to +104.1% | 23 | 23 | +62.4% | 18 |
| FY12E $3.2 (2012-07-20 to 2012-12-28) | 24 | +67.7% | +56.7% to +97.9% | 24 | 24 | +59.0% | 5 |
| latest print Q3 2011 (2012-01-06 to 2012-02-03) | 5 | +132.1% | +93.6% to +143.6% | 5 | 5 | +78.6% | 5 |
| latest print Q4 2011 (2012-02-09 to 2012-04-13) | 10 | +86.3% | +75.1% to +101.2% | 10 | 10 | +60.0% | 10 |
| latest print Q1 2012 (2012-04-20 to 2012-07-13) | 13 | +89.9% | +72.3% to +104.1% | 13 | 13 | +65.3% | 8 |
| latest print Q2 2012 (2012-07-20 to 2012-10-12) | 13 | +67.2% | +58.8% to +97.9% | 13 | 13 | +59.0% | 5 |
| latest print Q3 2012 (2012-10-19 to 2012-12-28) | 11 | +68.8% | +56.7% to +77.6% | 11 | 11 | +59.0% | 0 |

3y (52 dates with one): 47 of 52 cleared, 49 beat SPY; range +48.7% to +146.5%

1-year total returns: 28.1% to 65.2%. 2-year return less SPY: 15.1 to 95.8 points.
Deepest fall inside the two years: -16.9% to -12.4%.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2013-01-04 to 2013-07-12) | 16 | +58.6% | +44.8% to +63.3% | 16 | 16 | +44.2% | 0 |
| class FAIR, legacy tier WATCHLIST (2013-02-01 to 2013-04-19) | 12 | +60.6% | +56.0% to +67.7% | 12 | 12 | +43.3% | 0 |
| class RICH, legacy tier AVOID (2013-07-19 to 2013-12-31) | 25 | +8.9% | -8.9% to +39.1% | 2 | 3 | +20.8% | 22 |
| FY12E $3.2 (2013-01-04 to 2013-01-25) | 4 | +61.3% | +56.5% to +63.3% | 4 | 4 | +51.4% | 0 |
| FY13E $3.55 (2013-02-01 to 2013-10-11) | 37 | +55.7% | +1.2% to +67.7% | 26 | 27 | +38.5% | 10 |
| FY13E $3.575 (2013-10-18 to 2013-11-29) | 7 | +8.2% | +4.2% to +14.5% | 0 | 0 | +17.5% | 7 |
| FY13E $2.575 (2013-12-06 to 2013-12-31) | 5 | -5.5% | -8.9% to +6.4% | 0 | 0 | +4.5% | 5 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +61.3% | +56.5% to +63.3% | 4 | 4 | +51.4% | 0 |
| latest print Q4 2012 (2013-02-01 to 2013-04-19) | 12 | +60.6% | +56.0% to +67.7% | 12 | 12 | +43.3% | 0 |
| latest print Q1 2013 (2013-04-24 to 2013-07-12) | 12 | +56.8% | +44.8% to +62.7% | 12 | 12 | +39.5% | 0 |
| latest print Q2 2013 (2013-07-19 to 2013-10-11) | 13 | +21.6% | +1.2% to +39.1% | 2 | 3 | +28.9% | 10 |
| latest print Q3 2013 (2013-10-18 to 2013-12-31) | 12 | +6.4% | -8.9% to +14.5% | 0 | 0 | +15.2% | 12 |

3y (53 dates with one): 5 of 53 cleared, 39 beat SPY; range +22.5% to +59.6%

1-year total returns: 5.9% to 59.8%. 2-year return less SPY: -23.5 to 26.1 points.
Deepest fall inside the two years: -28.6% to -16.9%.

## What the labels of 2010-2013 suggest (hypotheses only)

- **CHEAP paid, but only after the fall of 2011.** CHEAP held on 58 of 84 dates and cleared the hurdle on 56 (median +82%). The 26 that failed all date from 2010-02-12 to 2011-07-01, when the price was $31 to $51 and the two-year window ended near the lows of 2012. From 2011-07-22 every CHEAP date cleared the hurdle.
  Over three years 78 of 84 cleared it and all 84 beat SPY.
- **RICH and FAIR left the recovery too early.** From 2012-08-24 to 2013-07-12 all 23 RICH dates cleared the hurdle (+45% to +69%), and so did all 29 FAIR dates of 2012-04-27 to 2013-04-19 (+56% to +90%). All 26 RICH dates of 2010 and early 2011 held, and 22 of the 25 from 2013-07-19 on: 48 of 74 in all.
- **The distance to the panic floor sorted the dates best.** At 20% or more under the floor the median was +120% and all 20 dates cleared the hurdle; from there to the floor +82% (35 of 45); up to 20% above +34% (46 of 91); 20% to 40% above +27% (14 of 34); 40% or more above +4% (0 of 19). The rank correlation with the two-year return
  is -0.75, against -0.38 for the price alone and 0.34 for the adjusted gap. In 2008-2009 it was -0.50.
- **The signals carried nothing here either.** The rank correlation of the proxy composite with the two-year return is 0.00.
- **The guides read on year-ago quarters that held a sold business made 2012 look worse than it was.** They set BASE at -4% to -7% a year while the shares doubled, though only 4 classes depend on that reading.

**What could be used from this, once tested elsewhere:** the distance to the floor as the first sort, ahead of the class: a price 40% or more above it never cleared the hurdle in either range (0 of 28),
and one far under it paid where the guide behind the floor was not about to be cut (20 of 20 here at 20% under, but 28 of 60 in 2008-2009); and an EPS guide that rises while the
multiple stays below its median (2012 and early 2013) as a reason not to leave on a RICH reading. One stock in one recovery, with overlapping windows (about two independent two-year observations): not evidence for a rule.

# 2014-2017 (hindsight)

209 dates from 2014-01-03 to 2017-12-29, all Ingersoll-Rand plc (NYSE: IR), scored on 2026-12-23 after the build, validation outputs, README part and firewall result were committed and pushed. Labels and hypotheses only, as above. Every date has its four horizons. Three-year windows that cross 2020-03-02 hold the value of what Yahoo's
factor of that day stands for once, as if kept in the shares. The tables come from `retro/generators/tt/findings_tables.py 2014,2015,2016,2017`.

## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-12-26) | 52 | +13.1% | -14.7% to +29.3% | 0 | 22 | -0.4% | 30 |
| FY13E $2.58 (2014-01-03 to 2014-02-07) | 6 | -9.4% | -14.7% to -6.3% | 0 | 0 | +2.7% | 6 |
| FY14E $3.12 (2014-02-12 to 2014-07-18) | 23 | +11.1% | -8.8% to +19.0% | 0 | 4 | -0.4% | 19 |
| FY14E $3.22 (2014-07-23 to 2014-12-26) | 23 | +17.8% | +9.0% to +29.3% | 0 | 18 | -0.7% | 5 |
| latest print Q3 2013 (2014-01-03 to 2014-02-07) | 6 | -9.4% | -14.7% to -6.3% | 0 | 0 | +2.7% | 6 |
| latest print Q4 2013 (2014-02-12 to 2014-04-17) | 10 | +9.0% | -8.8% to +15.6% | 0 | 0 | +4.9% | 10 |
| latest print Q1 2014 (2014-04-24 to 2014-07-18) | 13 | +11.6% | -1.9% to +19.0% | 0 | 4 | -4.3% | 9 |
| latest print Q2 2014 (2014-07-23 to 2014-10-17) | 13 | +16.9% | +9.0% to +27.3% | 0 | 9 | -0.6% | 4 |
| latest print Q3 2014 (2014-10-23 to 2014-12-26) | 10 | +22.3% | +10.7% to +29.3% | 0 | 9 | -0.7% | 1 |

3y (52 dates with one): 17 of 52 cleared, 49 beat SPY; range +26.9% to +74.5%

1-year total returns: -16.0% to 28.0%. 2-year return less SPY: -23.2 to 13.5 points.
Deepest fall inside the two years: -31.2% to -28.6%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-07-17) | 28 | +26.0% | +19.8% to +41.7% | 9 | 28 | +4.6% | 0 |
| class FAIR, legacy tier WATCHLIST (2015-07-10 to 2015-12-31) | 16 | +50.8% | +42.1% to +70.8% | 16 | 16 | +44.4% | 0 |
| class FAIR, legacy tier ACCUMULATE (2015-08-28 to 2015-12-18) | 8 | +70.5% | +55.4% to +75.7% | 8 | 8 | +51.7% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2015-10-02 to 2015-10-02) | 1 | +80.7% | +80.7% to +80.7% | 1 | 1 | +59.5% | 1 |
| FY14E $3.22 (2015-01-02 to 2015-01-23) | 4 | +25.4% | +22.6% to +29.5% | 0 | 4 | +5.2% | 0 |
| FY15E $3.73 (2015-01-30 to 2015-10-23) | 39 | +36.7% | +19.8% to +80.7% | 24 | 39 | +8.1% | 1 |
| FY15E $3.71 (2015-10-28 to 2015-12-31) | 10 | +60.3% | +48.3% to +70.5% | 10 | 10 | +48.7% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | +25.4% | +22.6% to +29.5% | 0 | 4 | +5.2% | 0 |
| latest print Q4 2014 (2015-01-30 to 2015-04-17) | 12 | +23.8% | +19.8% to +26.0% | 0 | 12 | +3.4% | 0 |
| latest print Q1 2015 (2015-04-24 to 2015-07-24) | 14 | +36.7% | +26.5% to +45.3% | 11 | 14 | +8.1% | 0 |
| latest print Q2 2015 (2015-07-29 to 2015-10-23) | 13 | +66.2% | +44.0% to +80.7% | 13 | 13 | +47.5% | 1 |
| latest print Q3 2015 (2015-10-28 to 2015-12-31) | 10 | +60.3% | +48.3% to +70.5% | 10 | 10 | +48.7% | 0 |

3y (53 dates with one): 25 of 53 cleared, 42 beat SPY; range +23.5% to +111.5%

1-year total returns: -22.7% to 49.2%. 2-year return less SPY: 2.0 to 46.6 points.
Deepest fall inside the two years: -31.2% to -12.8%.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2016-01-08 to 2016-02-19) | 7 | +82.3% | +80.9% to +88.3% | 7 | 7 | +68.9% | 7 |
| class FAIR, legacy tier WATCHLIST (2016-02-26 to 2016-09-16) | 18 | +45.8% | +37.1% to +68.9% | 18 | 18 | +42.6% | 13 |
| class RICH, legacy tier AVOID (2016-04-15 to 2016-12-30) | 27 | +44.9% | +20.5% to +66.4% | 23 | 27 | +32.2% | 0 |
| FY15E $3.71 (2016-01-08 to 2016-02-05) | 5 | +82.3% | +82.0% to +88.3% | 5 | 5 | +68.9% | 5 |
| FY16E $3.9 (2016-02-10 to 2016-04-22) | 11 | +50.2% | +34.6% to +86.1% | 11 | 11 | +46.7% | 6 |
| FY16E $4.03 (2016-04-27 to 2016-07-22) | 13 | +40.5% | +35.2% to +49.6% | 13 | 13 | +34.8% | 9 |
| FY16E $4.05 (2016-07-28 to 2016-10-21) | 13 | +52.9% | +46.4% to +68.9% | 13 | 13 | +33.7% | 0 |
| FY16E $4.2 (2016-10-27 to 2016-12-30) | 10 | +40.3% | +20.5% to +47.9% | 6 | 10 | +23.9% | 0 |
| latest print Q3 2015 (2016-01-08 to 2016-02-05) | 5 | +82.3% | +82.0% to +88.3% | 5 | 5 | +68.9% | 5 |
| latest print Q4 2015 (2016-02-10 to 2016-04-22) | 11 | +50.2% | +34.6% to +86.1% | 11 | 11 | +46.7% | 6 |
| latest print Q1 2016 (2016-04-27 to 2016-07-22) | 13 | +40.5% | +35.2% to +49.6% | 13 | 13 | +34.8% | 9 |
| latest print Q2 2016 (2016-07-28 to 2016-10-21) | 13 | +52.9% | +46.4% to +68.9% | 13 | 13 | +33.7% | 0 |
| latest print Q3 2016 (2016-10-27 to 2016-12-30) | 10 | +40.3% | +20.5% to +47.9% | 6 | 10 | +23.9% | 0 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +74.7% to +115.8%

1-year total returns: 12.8% to 66.6%. 2-year return less SPY: 2.4 to 39.9 points.
Deepest fall inside the two years: -18.3% to -12.8%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +40.6% | +22.7% to +59.2% | 44 | 52 | +20.1% | 0 |
| FY16E $4.2 (2017-01-06 to 2017-01-27) | 4 | +27.6% | +22.7% to +28.9% | 0 | 4 | +21.0% | 0 |
| FY17E $4.4 (2017-02-02 to 2017-04-21) | 12 | +36.4% | +30.0% to +44.4% | 11 | 12 | +18.3% | 0 |
| FY17E $4.42 (2017-04-27 to 2017-07-21) | 13 | +40.3% | +31.0% to +46.7% | 12 | 13 | +13.4% | 0 |
| FY17E $4.5 (2017-07-27 to 2017-12-29) | 23 | +44.1% | +29.7% to +59.2% | 21 | 23 | +27.0% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-01-27) | 4 | +27.6% | +22.7% to +28.9% | 0 | 4 | +21.0% | 0 |
| latest print Q4 2016 (2017-02-02 to 2017-04-21) | 12 | +36.4% | +30.0% to +44.4% | 11 | 12 | +18.3% | 0 |
| latest print Q1 2017 (2017-04-27 to 2017-07-21) | 13 | +40.3% | +31.0% to +46.7% | 12 | 13 | +13.4% | 0 |
| latest print Q2 2017 (2017-07-27 to 2017-10-20) | 13 | +43.0% | +29.7% to +46.9% | 11 | 13 | +23.7% | 0 |
| latest print Q3 2017 (2017-10-26 to 2017-12-29) | 10 | +55.9% | +37.9% to +59.2% | 10 | 10 | +33.0% | 0 |

3y (52 dates with one): 35 of 52 cleared, 45 beat SPY; range +19.3% to +133.0%

1-year total returns: -1.8% to 24.8%. 2-year return less SPY: 2.3 to 36.5 points.
Deepest fall inside the two years: -18.3% to -18.3%.

## What the labels of 2014-2017 suggest (hypotheses only)

- **RICH was wrong from 2015 on.** It held on 30 of 159 dates, all of them from 2014-01-03 to 2014-10-23. All 107 RICH dates of 2015-2017 beat SPY and 76 of them cleared the hurdle (+20% to +66% in two years). The company's guided EPS rose from $3.74 to $4.50 over them, and the price followed.
- **CHEAP was right and rare.** All 8 dates, 2015-10-02 to 2016-02-19 at $50 to $52, cleared the hurdle (median +82%). FAIR understated the rest of that low: all 42 dates cleared it (median +51%), so only 13 count as held.
- **The largest judgement call of the range decides this result.** RICH rests on 2008 at $3.34 beside a 2009 without Allegion (retro/README.md, "TT 2014-2017"). The call was made by the rule of the earlier ranges, before any outcome, and it stays: that the labels turned out wrong is no reason to change it. It is a reason to look at how a seam between two sets of
  operations feeds the bear case, on other stocks and for a new method version.
- **The distance to the panic floor sorted the low end only.** Under the floor 8 of 8 cleared the hurdle (median +82%), up to 10% above it 18 of 18 (+66%), 10% to 20% above 38 of 46 (+45%), 20% to 40% above 42 of 108 (+26%). At 40% or more above it 20 of 29 cleared it (+39%), all in 2017, against 0 of 28 in the two earlier ranges: that pattern broke here.
  The rank correlation with the two-year return is -0.46 (-0.50 in 2008-2009, -0.75 in 2010-2013).
- **The adjusted gap ordered the dates best here, 0.74,** after -0.01 and 0.34 in the earlier ranges; the proxy composite was -0.39, the price alone 0.03. A score whose sign or strength changes from range to range is not a finding.

**What could be used from this, once tested elsewhere:** a price at or near the panic floor (up to 10% above it) with a guide that is not being cut cleared the hurdle on all 26 dates here; and a RICH reading while the EPS guide keeps rising was a poor reason to sell, as in 2012 and early 2013.
One stock in one long rise, with overlapping windows (about two independent two-year observations): not evidence for a rule.

# 2018-2021 (hindsight)

209 dates from 2018-01-05 to 2021-12-31, Ingersoll-Rand plc (NYSE: IR) to 2020-02-28 and Trane Technologies plc (NYSE: TT) from 2020-03-06, scored on 2026-12-23 after the build, validation outputs, README part and firewall result were committed and pushed. Labels and hypotheses only, as above. Every date has its four horizons. Windows that cross
2020-03-02 hold the value of the Gardner Denver shares once, as if kept in the shares. The tables come from `retro/generators/tt/findings_tables.py 2018,2019,2020,2021`.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-11-30) | 41 | +48.5% | +14.7% to +92.8% | 34 | 41 | +34.8% | 0 |
| class FAIR, legacy tier AVOID (2018-07-26 to 2018-12-14) | 8 | +79.9% | +41.5% to +90.6% | 8 | 8 | +35.5% | 0 |
| class FAIR, legacy tier WATCHLIST (2018-10-19 to 2018-12-28) | 3 | +109.5% | +80.2% to +111.4% | 3 | 3 | +54.9% | 0 |
| FY17E $4.5 (2018-01-05 to 2018-01-26) | 4 | +51.8% | +43.6% to +53.0% | 4 | 4 | +31.5% | 0 |
| FY18E $5.1 (2018-02-01 to 2018-07-20) | 25 | +36.9% | +14.7% to +66.1% | 18 | 25 | +37.7% | 0 |
| FY18E $5.5 (2018-07-26 to 2018-10-19) | 13 | +57.7% | +41.5% to +80.2% | 13 | 13 | +25.8% | 0 |
| FY18E $5.58 (2018-10-25 to 2018-12-28) | 10 | +90.0% | +79.3% to +111.4% | 10 | 10 | +38.3% | 0 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | +51.8% | +43.6% to +53.0% | 4 | 4 | +31.5% | 0 |
| latest print Q4 2017 (2018-02-01 to 2018-04-20) | 12 | +42.7% | +14.7% to +66.1% | 10 | 12 | +43.3% | 0 |
| latest print Q1 2018 (2018-04-26 to 2018-07-20) | 13 | +33.1% | +21.5% to +50.1% | 8 | 13 | +37.1% | 0 |
| latest print Q2 2018 (2018-07-26 to 2018-10-19) | 13 | +57.7% | +41.5% to +80.2% | 13 | 13 | +25.8% | 0 |
| latest print Q3 2018 (2018-10-25 to 2018-12-28) | 10 | +90.0% | +79.3% to +111.4% | 10 | 10 | +38.3% | 0 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +97.5% to +193.9%

1-year total returns: 2.8% to 54.1%. 2-year return less SPY: 8.7 to 59.8 points.
Deepest fall inside the two years: -39.5% to -18.3%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2019-01-04 to 2019-01-25) | 3 | +111.1% | +104.6% to +111.8% | 3 | 3 | +52.4% | 0 |
| class FAIR, legacy tier AVOID (2019-01-18 to 2019-01-18) | 1 | +105.6% | +105.6% to +105.6% | 1 | 1 | +50.0% | 0 |
| class CHEAP, legacy tier BUY (2019-01-31 to 2019-10-25) | 32 | +100.1% | +87.8% to +122.7% | 32 | 32 | +49.0% | 32 |
| class FAIR, legacy tier BUY (2019-06-07 to 2019-12-27) | 16 | +93.9% | +86.8% to +100.4% | 16 | 16 | +69.0% | 0 |
| FY18E $5.58 (2019-01-04 to 2019-01-25) | 4 | +111.1% | +104.6% to +111.8% | 4 | 4 | +52.4% | 0 |
| FY19E $6.25 (2019-01-31 to 2019-04-26) | 13 | +97.2% | +89.6% to +108.9% | 13 | 13 | +44.6% | 13 |
| FY19E $6.35 (2019-05-01 to 2019-07-26) | 13 | +99.5% | +87.8% to +114.4% | 13 | 13 | +47.3% | 6 |
| FY19E $6.4 (2019-07-31 to 2019-12-27) | 22 | +96.3% | +86.8% to +122.7% | 22 | 22 | +71.2% | 13 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | +111.1% | +104.6% to +111.8% | 4 | 4 | +52.4% | 0 |
| latest print Q4 2018 (2019-01-31 to 2019-04-26) | 13 | +97.2% | +89.6% to +108.9% | 13 | 13 | +44.6% | 13 |
| latest print Q1 2019 (2019-05-01 to 2019-07-26) | 13 | +99.5% | +87.8% to +114.4% | 13 | 13 | +47.3% | 6 |
| latest print Q2 2019 (2019-07-31 to 2019-10-25) | 13 | +100.2% | +91.6% to +122.7% | 13 | 13 | +71.7% | 13 |
| latest print Q3 2019 (2019-10-30 to 2019-12-27) | 9 | +93.9% | +86.8% to +99.1% | 9 | 9 | +70.7% | 0 |

3y (52 dates with one): 43 of 52 cleared, 51 beat SPY; range +34.7% to +178.5%

1-year total returns: -15.7% to 50.2%. 2-year return less SPY: 32.1 to 65.3 points.
Deepest fall inside the two years: -39.5% to -39.5%.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2020-01-03 to 2020-07-02) | 8 | +77.6% | +40.8% to +93.0% | 8 | 8 | +88.5% | 0 |
| class RICH, legacy tier ACCUMULATE (2020-01-30 to 2020-07-24) | 2 | +68.5% | +38.8% to +68.5% | 2 | 2 | +72.8% | 0 |
| class RICH, legacy tier WATCHLIST (2020-02-07 to 2020-09-11) | 7 | +38.8% | +36.2% to +46.8% | 7 | 6 | +59.7% | 0 |
| class RICH, legacy tier BUY (2020-02-28 to 2020-07-17) | 4 | +48.2% | +31.1% to +58.2% | 3 | 4 | +81.4% | 0 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-06-26) | 12 | +73.9% | +48.3% to +115.8% | 12 | 11 | +113.8% | 12 |
| class RICH, legacy tier AVOID (2020-08-14 to 2020-12-31) | 20 | +25.6% | +12.0% to +43.3% | 4 | 20 | +21.1% | 0 |
| FY19E $6.4 (2020-01-03 to 2020-01-24) | 4 | +91.2% | +77.6% to +93.0% | 4 | 4 | +76.4% | 0 |
| FY20E $6.37 (2020-01-30 to 2020-02-28) | 5 | +46.8% | +37.2% to +68.5% | 5 | 5 | +64.9% | 0 |
| FY20E $4.86 (2020-03-06 to 2020-12-31) | 44 | +39.0% | +12.0% to +115.8% | 27 | 42 | +49.8% | 12 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +91.2% | +77.6% to +93.0% | 4 | 4 | +76.4% | 0 |
| latest print Q4 2019 (2020-01-30 to 2020-05-01) | 14 | +68.5% | +37.2% to +115.8% | 14 | 12 | +96.9% | 8 |
| latest print Q1 2020 (2020-05-06 to 2020-07-24) | 12 | +50.4% | +31.1% to +84.7% | 11 | 12 | +93.3% | 4 |
| latest print Q2 2020 (2020-07-30 to 2020-10-23) | 13 | +33.3% | +12.0% to +44.2% | 7 | 13 | +35.5% | 0 |
| latest print Q3 2020 (2020-10-29 to 2020-12-31) | 10 | +25.6% | +18.9% to +29.7% | 0 | 10 | +9.1% | 0 |

3y (53 dates with one): 51 of 53 cleared, 53 beat SPY; range +45.8% to +149.4%

1-year total returns: 29.6% to 141.4%. 2-year return less SPY: -11.9 to 44.8 points.
Deepest fall inside the two years: -41.4% to -30.9%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | +11.4% | -7.7% to +28.1% | 0 | 41 | -4.1% | 11 |
| FY20E $4.86 (2021-01-08 to 2021-01-29) | 4 | +26.0% | +14.6% to +27.0% | 0 | 4 | +2.6% | 0 |
| FY21E $5.4 (2021-02-05 to 2021-04-30) | 13 | +14.3% | +3.7% to +28.1% | 0 | 13 | -4.1% | 0 |
| FY21E $6 (2021-05-06 to 2021-07-30) | 13 | +0.0% | -7.7% to +11.0% | 0 | 2 | -11.0% | 11 |
| FY21E $6.05 (2021-08-05 to 2021-12-31) | 22 | +19.3% | +4.6% to +26.4% | 0 | 22 | -2.6% | 0 |
| latest print Q3 2020 (2021-01-08 to 2021-01-29) | 4 | +26.0% | +14.6% to +27.0% | 0 | 4 | +2.6% | 0 |
| latest print Q4 2020 (2021-02-05 to 2021-04-30) | 13 | +14.3% | +3.7% to +28.1% | 0 | 13 | -4.1% | 0 |
| latest print Q1 2021 (2021-05-06 to 2021-07-30) | 13 | +0.0% | -7.7% to +11.0% | 0 | 2 | -11.0% | 11 |
| latest print Q2 2021 (2021-08-05 to 2021-10-29) | 13 | +9.1% | +4.6% to +22.0% | 0 | 13 | -2.6% | 0 |
| latest print Q3 2021 (2021-11-04 to 2021-12-31) | 9 | +20.6% | +18.2% to +26.4% | 0 | 9 | -2.9% | 0 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +64.6% to +135.6%

1-year total returns: -31.3% to 25.6%. 2-year return less SPY: -10.6 to 27.7 points.
Deepest fall inside the two years: -41.4% to -40.1%.

## What the labels of 2018-2021 suggest (hypotheses only)

- **CHEAP was right on all 44 dates** (32 in 2019, 12 from March to June 2020): each cleared the hurdle, median +97%, worst +48%. FAIR was as good: all 39 dates cleared it (median +91%) and all beat SPY by more than 15 points, so none counts as held.
- **RICH was two different calls.** In 2018 it was wrong: all 41 dates beat SPY and 34 cleared the hurdle. From 2020-10-29 to the end it was right about the hurdle: none of the 62 dates cleared it (median +17%). Yet those dates still beat SPY except for 11 from May to July 2021, the only RICH dates that count as held.
- **What separates the two is the distance to the panic floor, not the class.** At 70% or more above the floor 0 of 61 dates cleared the hurdle; below that 133 of 148 did. The rank correlation of the distance with the two-year return is -0.65 (-0.50, -0.75 and -0.46 in the earlier ranges): the one measure that has kept its sign in all four.
- **The largest judgement calls decide the classes of 2018 and 2019, not the returns.** 2008 leaving the history turned FAIR into CHEAP within a week, while the two-year returns stayed level: +79% to +112% on the 14 dates before it and +90% to +109% on the 13 after. The change of label carried no information about the stock. The calls were made by the rule of the earlier ranges before any outcome, and they stay.
- **The adjusted gap ordered the dates again, 0.68** (0.74 in 2014-2017, -0.01 and 0.34 before). It holds the same valuation as the floor distance, so it is not a second finding.
- **The suspended guide of May 2020** left BASE at a fall in revenue while the stock was at 16x to 21x the last year's EPS. All 12 dates of that print beat SPY and 11 cleared the hurdle: a guide withdrawn for a shock from outside said little about the next two years.

**What could be used from this, once tested elsewhere:** a price 70% or more above the stock's own panic floor as a reason not to expect 15% a year, and a price within 40% of it as a reason not to sell on RICH alone (34 of 42 such RICH dates cleared the hurdle). A sale was the costly mistake here, not the holding: 196 of 209 dates beat SPY over two years.
One stock in one long rise, with overlapping windows (about two independent two-year observations): not evidence for a rule.

# 2022-2026 (hindsight)

259 dates from 2022-01-07 to 2026-12-18, Trane Technologies plc (NYSE: TT), scored on 2026-12-24 after the build, validation outputs, README part and firewall result were committed and pushed (f122f1247, 6cc49fc6a). Labels and hypotheses only, as above. Closes run to 2026-12-23, so the windows of the later dates are still open: 233 dates have a
six-month horizon, 207 one year, 155 two years (to 2024-12-20) and 103 three years. The tables below hold only the dates with a full two years, and an open window counts neither for nor against a call. The tables come from `retro/generators/tt/findings_tables.py 2022,2023,2024,2025,2026`.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-01-28) | 4 | +45.5% | +30.1% to +49.4% | 3 | 4 | +13.3% | 0 |
| class RICH, legacy tier WATCHLIST (2022-02-01 to 2022-12-09) | 6 | +134.8% | +65.3% to +139.2% | 6 | 6 | +79.0% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-02-11 to 2022-09-16) | 12 | +106.7% | +82.4% to +140.9% | 12 | 12 | +46.5% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2022-03-11 to 2022-10-07) | 6 | +144.7% | +94.0% to +170.9% | 6 | 6 | +69.6% | 6 |
| class FAIR, legacy tier WATCHLIST (2022-03-18 to 2022-12-30) | 9 | +124.4% | +87.5% to +147.9% | 9 | 9 | +86.9% | 0 |
| class CHEAP, legacy tier BUY (2022-04-29 to 2022-10-21) | 15 | +157.6% | +119.3% to +189.5% | 15 | 15 | +89.7% | 15 |
| FY21E $6.05 (2022-01-07 to 2022-01-28) | 4 | +45.5% | +30.1% to +49.4% | 3 | 4 | +13.3% | 0 |
| FY22E $7.05 (2022-02-01 to 2022-07-29) | 26 | +129.9% | +65.3% to +182.2% | 26 | 26 | +67.4% | 16 |
| FY22E $7.1 (2022-08-04 to 2022-10-28) | 13 | +140.9% | +107.2% to +189.5% | 13 | 13 | +81.1% | 5 |
| FY22E $7.17 (2022-11-03 to 2022-12-30) | 9 | +134.4% | +124.4% to +139.2% | 9 | 9 | +86.0% | 0 |
| latest print Q3 2021 (2022-01-07 to 2022-01-28) | 4 | +45.5% | +30.1% to +49.4% | 3 | 4 | +13.3% | 0 |
| latest print Q4 2021 (2022-02-01 to 2022-04-29) | 13 | +94.3% | +65.3% to +119.3% | 13 | 13 | +38.2% | 4 |
| latest print Q1 2022 (2022-05-05 to 2022-07-29) | 13 | +149.2% | +129.9% to +182.2% | 13 | 13 | +86.9% | 12 |
| latest print Q2 2022 (2022-08-04 to 2022-10-28) | 13 | +140.9% | +107.2% to +189.5% | 13 | 13 | +81.1% | 5 |
| latest print Q3 2022 (2022-11-03 to 2022-12-30) | 9 | +134.4% | +124.4% to +139.2% | 9 | 9 | +86.0% | 0 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +105.5% to +256.7%

1-year total returns: -4.3% to 57.0%. 2-year return less SPY: 26.9 to 129.5 points.
Deepest fall inside the two years: -38.0% to -15.9%.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2023-01-06 to 2023-10-13) | 7 | +111.3% | +81.3% to +118.4% | 7 | 7 | +91.0% | 0 |
| class RICH, legacy tier AVOID (2023-01-13 to 2023-12-29) | 10 | +83.0% | +63.4% to +113.8% | 10 | 10 | +74.8% | 0 |
| class FAIR, legacy tier WATCHLIST (2023-01-20 to 2023-09-29) | 23 | +107.6% | +84.0% to +141.4% | 23 | 23 | +93.5% | 0 |
| class FAIR, legacy tier ACCUMULATE (2023-03-17 to 2023-10-27) | 11 | +130.8% | +85.9% to +152.4% | 11 | 11 | +109.0% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2023-05-26 to 2023-05-26) | 1 | +157.7% | +157.7% to +157.7% | 1 | 1 | +119.2% | 1 |
| FY22E $7.17 (2023-01-06 to 2023-01-27) | 4 | +118.4% | +109.1% to +132.8% | 4 | 4 | +94.2% | 0 |
| FY23E $8.35 (2023-02-03 to 2023-04-28) | 13 | +94.4% | +81.3% to +102.3% | 13 | 13 | +93.2% | 0 |
| FY23E $8.4 (2023-05-04 to 2023-07-28) | 13 | +133.3% | +127.2% to +157.7% | 13 | 13 | +100.4% | 1 |
| FY23E $8.85 (2023-08-03 to 2023-10-27) | 13 | +110.5% | +102.2% to +135.6% | 13 | 13 | +93.9% | 0 |
| FY23E $9 (2023-11-02 to 2023-12-29) | 9 | +82.4% | +63.4% to +113.8% | 9 | 9 | +74.8% | 0 |
| latest print Q3 2022 (2023-01-06 to 2023-01-27) | 4 | +118.4% | +109.1% to +132.8% | 4 | 4 | +94.2% | 0 |
| latest print Q4 2022 (2023-02-03 to 2023-04-28) | 13 | +94.4% | +81.3% to +102.3% | 13 | 13 | +93.2% | 0 |
| latest print Q1 2023 (2023-05-04 to 2023-07-28) | 13 | +133.3% | +127.2% to +157.7% | 13 | 13 | +100.4% | 1 |
| latest print Q2 2023 (2023-08-03 to 2023-10-27) | 13 | +110.5% | +102.2% to +135.6% | 13 | 13 | +93.9% | 0 |
| latest print Q3 2023 (2023-11-02 to 2023-12-29) | 9 | +82.4% | +63.4% to +113.8% | 9 | 9 | +74.8% | 0 |

3y (51 dates with one): 51 of 51 cleared, 51 beat SPY; range +66.6% to +182.3%

1-year total returns: 35.9% to 116.7%. 2-year return less SPY: 15.8 to 116.5 points.
Deepest fall inside the two years: -24.8% to -15.9%.

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 51 | +42.3% | -5.8% to +73.2% | 34 | 27 | +30.7% | 17 |
| FY23E $9 (2024-01-05 to 2024-01-26) | 4 | +59.2% | +59.0% to +65.1% | 4 | 4 | +62.5% | 0 |
| FY24E $10.2 (2024-02-02 to 2024-04-26) | 13 | +59.0% | +38.8% to +73.2% | 13 | 13 | +42.7% | 0 |
| FY24E $10.4 (2024-05-01 to 2024-07-26) | 13 | +44.4% | +35.4% to +56.5% | 13 | 10 | +30.7% | 0 |
| FY24E $10.8 (2024-08-01 to 2024-10-25) | 13 | +23.4% | +13.2% to +47.0% | 4 | 0 | +20.8% | 9 |
| FY24E $11.1 (2024-10-31 to 2024-12-20) | 8 | +4.2% | -5.8% to +12.6% | 0 | 0 | +9.0% | 8 |
| latest print Q3 2023 (2024-01-05 to 2024-01-26) | 4 | +59.2% | +59.0% to +65.1% | 4 | 4 | +62.5% | 0 |
| latest print Q4 2023 (2024-02-02 to 2024-04-26) | 13 | +59.0% | +38.8% to +73.2% | 13 | 13 | +42.7% | 0 |
| latest print Q1 2024 (2024-05-01 to 2024-07-26) | 13 | +44.4% | +35.4% to +56.5% | 13 | 10 | +30.7% | 0 |
| latest print Q2 2024 (2024-08-01 to 2024-10-25) | 13 | +23.4% | +13.2% to +47.0% | 4 | 0 | +20.8% | 9 |
| latest print Q3 2024 (2024-10-31 to 2024-12-20) | 8 | +4.2% | -5.8% to +12.6% | 0 | 0 | +9.0% | 8 |

3y: none yet

1-year total returns: -1.9% to 60.7%. 2-year return less SPY: -27.1 to 33.9 points.
Deepest fall inside the two years: -24.8% to -23.3%.

## 2025 and 2026 (no full two years yet)

One year on, the 52 dates from 2024-12-27 to 2025-12-19, all RICH, returned -7.9% to +43.8% (median +9.8%); 13 beat SPY and 17 returned 15% or more. The 13 that beat it are all from 2025-01-01 to 2025-04-30; none of the 34 from May to December 2025 did. Six months on, the 25 dates of 2026 to 2026-06-18 returned a median +2.9% and 4 beat SPY.

## What the labels of 2022-2026 suggest (hypotheses only)

- **RICH was wrong for two years, then right.** The 27 RICH dates of 2022 and 2023 all beat SPY and 26 cleared the hurdle. Of the 51 scored dates of 2024, all RICH, 34 cleared it, but only 4 of the 21 from August on, and none of those 21 beat SPY. So far the one-year returns of 2025 point the same way.
- **CHEAP was right on all 22 dates** (median +156%, worst +94%), and FAIR was as good: all 55 scored dates cleared the hurdle (median +114%, worst +82%) and none counts as held, as each beat SPY by more than 36 points. FAIR said "in line" about the best two years of the series.
- **The distance to the panic floor kept its sign for the fifth range, -0.83** (-0.47, -0.41 and -0.90 inside 2022, 2023 and 2024). The threshold of the last range did not keep: at 70% or more above the floor 16 of 34 dates cleared the hurdle (33 of the 34 are in 2024), against 0 of 61 in 2018-2021. Below 70% all 121 did. The order held, the level did not.
- **The adjusted gap ordered the dates as well, 0.87.** It rests on the same valuation, so it is not a second finding.
- **The models missed both the growth and the multiple.** The two-year price landed nearest XBULL on 144 of 155 dates and nearest BULL on 11. EPS went from the $7.05 guided for 2022 to $13.06 in 2025, and the P/E from 17 times (June 2022) to 34 (December 2024). BASE had 10% to 16% a year.
- **The largest judgement call would have made more dates CHEAP.** Without 2016, 50 dates of the range would be a class cheaper, 47 of them in 2022 and 2023, where every date but one cleared the hurdle. That is hindsight: the rule was applied before any outcome was computed, and it stays.

**What could be used from this, once tested elsewhere:** the order by distance to the floor, not a fixed line. As a reason not to sell: no RICH date less than 40% above the floor missed the hurdle here (14 of 14), after 34 of 42 in 2018-2021. On 2026-12-18 the price is 44% above the floor, just outside that group.
One stock in one long rise, with overlapping windows (about one and a half independent two-year observations): not evidence for a rule.

# Across 2008-2026 (hindsight)

991 dates from 2008-01-04 to 2026-12-18, 887 of them scored over two years (to 2024-12-20). The numbers come from `retro/tools/all_years_summary.py TT`; `--check` proves that the tables match the archive.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 238 | 201 (84%) | 79% | +94.1% | +47.0 | 83% |
| FAIR | 188 | 34 (18%) | 38% | +76.1% | +34.5 | 90% |
| RICH | 461 | 129 (28%) | 21% | +29.2% | +10.4 | 70% |
| All | 887 | 364 (41%) |  | +44.4% | +17.7 | 78% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 12.84-46.58 | 51/1/0 | -3.5% | +7.8 | 13 | 41 of 52 |
| 2009 | 11.84-36.86 | 29/0/24 | +104.9% | +61.8 | 30 | 52 of 53 |
| 2010 | 31.26-47.09 | 9/22/21 | +17.1% | -7.7 | 6 | 43 of 52 |
| 2011 | 27.56-50.50 | 47/0/5 | +33.1% | +0.3 | 27 | 33 of 52 |
| 2012 | 32.02-48.78 | 28/17/7 | +77.3% | +37.4 | 52 | 28 of 52 |
| 2013 | 49.60-71.42 | 0/12/41 | +50.5% | +16.3 | 30 | 22 of 53 |
| 2014 | 54.39-64.59 | 0/0/52 | +13.1% | -0.9 | 0 | 30 of 52 |
| 2015 | 51.39-70.91 | 1/24/28 | +39.4% | +19.1 | 34 | 1 of 53 |
| 2016 | 49.55-78.45 | 7/18/27 | +46.5% | +12.7 | 48 | 20 of 52 |
| 2017 | 75.06-93.51 | 0/0/52 | +40.5% | +16.4 | 44 | 0 of 52 |
| 2018 | 83.19-104.35 | 0/11/41 | +53.1% | +33.5 | 45 | 0 of 52 |
| 2019 | 93.10-135.01 | 32/20/0 | +98.2% | +48.5 | 52 | 32 of 52 |
| 2020 | 75.68-147.99 | 12/8/33 | +40.8% | +13.8 | 36 | 12 of 53 |
| 2021 | 143.35-203.61 | 0/0/52 | +11.4% | +8.8 | 0 | 11 of 52 |
| 2022 | 120.97-189.27 | 21/21/10 | +132.4% | +84.3 | 51 | 21 of 52 |
| 2023 | 166.80-243.90 | 1/34/17 | +107.8% | +58.6 | 52 | 1 of 52 |
| 2024 | 240.56-417.49 | 0/0/51 | +42.3% | +1.7 | 34 | 17 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 185 | +98.3% | +50.6 | 92% |
| tier ACCUMULATE | 114 | +82.4% | +40.5 | 82% |
| tier WATCHLIST | 166 | +59.6% | +21.8 | 86% |
| tier AVOID | 422 | +25.3% | +9.5 | 67% |
| price below the EPP floor | 154 | +89.8% | +42.8 | 86% |
| price above the EPP floor | 733 | +42.1% | +16.0 | 76% |
| CHEAP on the highest EPS of the history | 131 | +94.7% | +45.4 | 91% |
| CHEAP on a lower EPS | 107 | +93.6% | +48.2 | 74% |
| label holds in every robustness variant | 438 | +30.6% | +12.7 | 73% |
| label changes in some variant | 449 | +55.9% | +22.0 | 83% |

- **Owning the stock did more than the labels.** Every scored date together returned a median +44% over two years, 17.7 points more than SPY, and 78% beat it. Calling CHEAP every week would have been right on 79% of the dates; the CHEAP label was right on 84%, five points better. The RICH label was right on 28%, against 21% for RICH on every date.
- **The order of the labels held:** median +94% for CHEAP, +76% for FAIR and +29% for RICH. So did the order of the tiers, from BUY (+98%) to AVOID (+25%). The levels did not fit the names: AVOID beat SPY on 67% of its dates and FAIR on 90%.
- **RICH was right mainly when earnings were below their peak.** It held on 69% of the 122 dates whose EPS in use was not the highest in the history, nearly all of those hits in 2009-2011 and 2014, and on 13% of the 339 dates at record earnings. A high multiple on record earnings that kept rising was not a reason to sell.
- **Ratio B ranked the return with the right sign in all 17 years** (-0.57 over all dates). The P/E percentile and the distance to the panic floor did so in 15, all but 2017 and 2018. The proxy composite, the signals themselves, ranked nothing (-0.04; right in 8 years, wrong in 8). For three signals out of five that is no surprise: they have been without a value, one after another, since 2010, 2014 and 2020.
- **Distance to the floor, over all years:** 70% or more above it, 16 of 96 dates cleared the hurdle (median +20%); below that, 538 of 791 did. Of the 152 dates below the floor 131 beat SPY, though the 50 of 2008 had a median loss first.
- **When the calls failed.** CHEAP missed on 37 dates, all from February to May 2008, February to April 2010 and February to July 2011. RICH did not hold on one of the 215 dates of 2012, 2015-2018, 2020, 2022 and 2023, nor FAIR on one of the 147 of 2012, 2013, 2015, 2018-2020, 2022 and 2023: the stock nearly always did better than both labels say.

**What could be used from this, once tested elsewhere:** (1) treat RICH at record earnings as "expect less", not as "sell"; (2) use Ratio B and the distance to the floor to rank dates or to size a position, not to cross a line; (3) take the 70% distance as the only level at which 15% a year was unlikely (83% missed it). On 2026-12-18 TT is FAIR, ACCUMULATE, at 26 times earnings and
44% above its floor, a group in which 86 of 129 dates cleared the hurdle. One stock in one rise from 2009 on, about eight independent two-year windows: a hypothesis, not a forecast.
