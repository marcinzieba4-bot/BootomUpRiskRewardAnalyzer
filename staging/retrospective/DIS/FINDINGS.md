# DIS retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 DIS weekly dates from 2008-01-04 to 2009-12-31, all The Walt Disney Company (NYSE: DIS). They are **labels and hypotheses**: never feed them back into the method or the
fact sheet, and never into another ticker's. The batch was scored on 2026-12-25, only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed (b5ebc2466d,
562e32bbac, a3489dad4d, eacfc6f9f6). Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should
clear the hurdle or beat the benchmark (SPY). The tables come from `retro/generators/dis/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +11.5% | -5.3% to +82.4% | 12 | 52 | -3.4% | 52 |
| FY08E $1.92 (2008-01-04 to 2008-10-31) | 44 | +8.3% | -5.3% to +57.8% | 4 | 44 | -9.4% | 44 |
| FY09E $2.27 (2008-11-07 to 2008-12-26) | 8 | +68.5% | +62.2% to +82.4% | 8 | 8 | +51.4% | 8 |
| latest print Q4 FY07 (2008-01-04 to 2008-02-01) | 5 | +5.7% | -1.4% to +9.8% | 0 | 5 | -17.8% | 5 |
| latest print Q1 FY08 (2008-02-07 to 2008-05-02) | 13 | +11.7% | -5.3% to +22.3% | 0 | 13 | -13.5% | 13 |
| latest print Q2 FY08 (2008-05-08 to 2008-07-25) | 12 | +4.2% | -1.3% to +18.0% | 0 | 12 | -5.2% | 12 |
| latest print Q3 FY08 (2008-08-01 to 2008-10-31) | 14 | +12.8% | +2.5% to +57.8% | 4 | 14 | +2.4% | 14 |
| latest print Q4 FY08 (2008-11-07 to 2008-12-26) | 8 | +68.5% | +62.2% to +82.4% | 8 | 8 | +51.4% | 8 |

3y (52 dates with one): 9 of 52 cleared, 48 beat SPY; range -4.1% to +76.6%
1-year total returns: -47.4% to 47.2%. 2-year return less SPY: 5.9 to 38.4 points.
Deepest fall inside the two years: -55.4% to -35.9%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +60.8% | +10.7% to +179.8% | 33 | 48 | +51.0% | 48 |
| FY09E $2.27 (2009-01-02 to 2009-11-06) | 45 | +73.0% | +10.7% to +179.8% | 33 | 42 | +56.2% | 42 |
| FY10E $1.82 (2009-11-13 to 2009-12-31) | 8 | +19.9% | +12.9% to +23.0% | 0 | 6 | +23.4% | 6 |
| latest print Q4 FY08 (2009-01-02 to 2009-01-30) | 5 | +86.6% | +59.9% to +96.5% | 5 | 5 | +60.5% | 5 |
| latest print Q1 FY09 (2009-02-05 to 2009-05-01) | 13 | +135.2% | +99.9% to +179.8% | 13 | 13 | +90.3% | 13 |
| latest print Q2 FY09 (2009-05-07 to 2009-07-24) | 12 | +73.0% | +55.8% to +81.4% | 12 | 12 | +57.9% | 12 |
| latest print Q3 FY09 (2009-07-31 to 2009-11-06) | 15 | +23.5% | +10.7% to +56.7% | 3 | 12 | +39.7% | 12 |
| latest print Q4 FY09 (2009-11-13 to 2009-12-31) | 8 | +19.9% | +12.9% to +23.0% | 0 | 6 | +23.4% | 6 |

3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +57.8% to +173.8%
1-year total returns: 16.9% to 112.1%. 2-year return less SPY: -3.1 to 81.2 points.
Deepest fall inside the two years: -35.9% to -16.5%.

## What the labels suggest (hypotheses only)

- **The class held on 100 of 105 dates, but 55 of those only beat SPY and missed the hurdle.** The other 45 cleared it. A buyer of January to September 2008 earned -5% to +22% in two years, after
  a fall of about 55%. CHEAP and BUY never changed, so the class could not tell these dates from those of early 2009.
- **The five misses are late:** 2009-09-11, 09-25, 10-02, 12-11 and 12-18, each within 3.1 points of SPY. The price had recovered to $27-32 while the EPS anchor was $2.27, then $1.82.
- **The gap to the panic floor ordered the dates.** Its rank correlation with the two-year return is -0.89. At 45% or more under the floor, 30 of 30 dates cleared the hurdle (median +92%); from 30% to 45% under, 14 of 26 (+35%); less than 30% under or above
  it, 1 of 49 (+8% to +10%). The price alone gives -0.93, so this is mostly one crash seen twice.
- **The signals pointed the wrong way.** The proxy composite has a rank correlation of -0.69: it was highest (2.85) in early 2008, before the worst entries, and lowest (1.35) from February to July 2009, before the best. The year-on-year changes trail the price.
- **The stale EPS anchor did no harm here.** $2.27 stood to November 2009 while the last four quarters fell to $1.83. On either figure the class is CHEAP on every date (`sens_dis.py`).
- **Three years were kinder than two:** 62 of 105 dates cleared the three-year hurdle, all 53 of 2009 among them.

**What could be used from this, once tested elsewhere:** for a company whose class never changes, look at how far the price is under the panic floor, not at the class, and do not wait for the quarterly signals to turn. Both are observations on one
stock through one crash, with overlapping two-year windows (effectively two or three independent observations). They are not evidence for a rule.

# 2010-2013 (hindsight)

The 209 weekly dates from 2010-01-08 to 2013-12-31, scored on 2026-12-25 only after their build, validation outputs, README section and firewall result were committed and pushed (d0a8633472, 6d7af2ee28). Every date has its 6-month, 1-, 2- and
3-year horizons. By `call_check_2y`, FAIR is held when the stock lands within 15 points of SPY and RICH when it misses the hurdle and lags SPY. Tables: `retro/generators/dis/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +36.8% | +16.9% to +60.6% | 39 | 50 | +19.4% | 50 |
| FY10E $1.82 (2010-01-08 to 2010-11-12) | 45 | +38.0% | +16.9% to +60.6% | 33 | 43 | +18.4% | 43 |
| FY11E $2.07 (2010-11-16 to 2010-12-31) | 7 | +36.2% | +31.1% to +38.2% | 6 | 7 | +23.1% | 7 |
| latest print Q4 FY09 (2010-01-08 to 2010-02-05) | 5 | +34.5% | +28.3% to +38.8% | 3 | 5 | +26.7% | 5 |
| latest print Q1 FY10 (2010-02-11 to 2010-05-07) | 13 | +28.6% | +16.9% to +40.7% | 4 | 11 | +12.3% | 11 |
| latest print Q2 FY10 (2010-05-13 to 2010-08-06) | 13 | +42.5% | +34.0% to +58.4% | 13 | 13 | +15.4% | 13 |
| latest print Q3 FY10 (2010-08-12 to 2010-11-12) | 14 | +53.8% | +28.3% to +60.6% | 13 | 14 | +22.5% | 14 |
| latest print Q4 FY10 (2010-11-16 to 2010-12-31) | 7 | +36.2% | +31.1% to +38.2% | 6 | 7 | +23.1% | 7 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +64.4% to +109.1%
1-year total returns: -10.0% to 45.3%. 2-year return less SPY: -2.2 to 29.1 points.
Deepest fall inside the two years: -34.2% to -34.2%.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2011-01-07 to 2011-01-28) | 3 | +32.6% | +32.2% to +43.4% | 3 | 3 | +19.3% | 2 |
| class RICH, legacy tier BUY (2011-01-21 to 2011-02-04) | 2 | +35.7% | +35.1% to +35.7% | 2 | 2 | +18.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2011-02-10 to 2011-07-29) | 16 | +44.1% | +27.9% to +70.8% | 12 | 16 | +19.4% | 16 |
| class FAIR, legacy tier ACCUMULATE (2011-05-12 to 2011-07-22) | 7 | +64.4% | +61.0% to +71.3% | 7 | 7 | +36.4% | 0 |
| class CHEAP, legacy tier BUY (2011-06-17 to 2011-12-30) | 24 | +98.6% | +69.7% to +121.6% | 24 | 24 | +71.3% | 24 |
| FY11E $2.07 (2011-01-07 to 2011-11-04) | 44 | +64.9% | +27.9% to +121.6% | 40 | 44 | +36.4% | 34 |
| FY12E $2.54 (2011-11-11 to 2011-12-30) | 8 | +98.8% | +89.9% to +112.1% | 8 | 8 | +68.3% | 8 |
| latest print Q4 FY10 (2011-01-07 to 2011-02-04) | 5 | +35.1% | +32.2% to +43.4% | 5 | 5 | +18.4% | 2 |
| latest print Q1 FY11 (2011-02-10 to 2011-05-06) | 13 | +37.5% | +27.9% to +54.2% | 9 | 13 | +16.0% | 13 |
| latest print Q2 FY11 (2011-05-12 to 2011-08-05) | 13 | +65.5% | +61.0% to +91.5% | 13 | 13 | +37.2% | 6 |
| latest print Q3 FY11 (2011-08-11 to 2011-11-04) | 13 | +101.8% | +91.6% to +121.6% | 13 | 13 | +75.5% | 13 |
| latest print Q4 FY11 (2011-11-11 to 2011-12-30) | 8 | +98.8% | +89.9% to +112.1% | 8 | 8 | +68.3% | 8 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +80.0% to +203.5%
1-year total returns: -2.9% to 78.8%. 2-year return less SPY: 10.3 to 66.4 points.
Deepest fall inside the two years: -34.2% to -11.2%.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 30 | +90.9% | +79.0% to +99.3% | 30 | 30 | +62.0% | 30 |
| class CHEAP, legacy tier ACCUMULATE (2012-06-08 to 2012-06-22) | 3 | +79.3% | +77.9% to +86.5% | 3 | 3 | +53.3% | 3 |
| class FAIR, legacy tier ACCUMULATE (2012-06-29 to 2012-11-02) | 13 | +80.1% | +73.7% to +86.5% | 13 | 13 | +52.7% | 0 |
| class FAIR, legacy tier WATCHLIST (2012-09-07 to 2012-10-19) | 6 | +74.4% | +64.6% to +78.9% | 6 | 6 | +50.1% | 0 |
| FY12E $2.54 (2012-01-06 to 2012-11-02) | 44 | +84.9% | +64.6% to +99.3% | 44 | 44 | +56.2% | 25 |
| FY13E $3.07 (2012-11-09 to 2012-12-28) | 8 | +92.2% | +83.9% to +97.4% | 8 | 8 | +71.5% | 8 |
| latest print Q4 FY11 (2012-01-06 to 2012-02-03) | 5 | +92.3% | +79.0% to +95.0% | 5 | 5 | +63.0% | 5 |
| latest print Q1 FY12 (2012-02-09 to 2012-05-04) | 13 | +90.4% | +84.1% to +99.3% | 13 | 13 | +58.6% | 13 |
| latest print Q2 FY12 (2012-05-10 to 2012-08-03) | 13 | +83.6% | +74.8% to +92.8% | 13 | 13 | +53.1% | 7 |
| latest print Q3 FY12 (2012-08-09 to 2012-11-02) | 13 | +77.1% | +64.6% to +86.5% | 13 | 13 | +51.2% | 0 |
| latest print Q4 FY12 (2012-11-09 to 2012-12-28) | 8 | +92.2% | +83.9% to +97.4% | 8 | 8 | +71.5% | 8 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +94.9% to +165.1%
1-year total returns: 20.1% to 53.7%. 2-year return less SPY: 25.9 to 59.6 points.
Deepest fall inside the two years: -11.2% to -10.3%.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-01-18) | 3 | +85.7% | +83.5% to +90.3% | 3 | 3 | +63.1% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2013-01-25 to 2013-02-22) | 4 | +91.4% | +70.3% to +96.4% | 4 | 4 | +59.3% | 4 |
| class FAIR, legacy tier ACCUMULATE (2013-02-15 to 2013-03-28) | 6 | +90.9% | +84.4% to +94.5% | 6 | 6 | +57.5% | 0 |
| class FAIR, legacy tier WATCHLIST (2013-04-05 to 2013-07-05) | 6 | +84.3% | +75.5% to +87.2% | 6 | 6 | +53.6% | 0 |
| class RICH, legacy tier WATCHLIST (2013-04-12 to 2013-09-06) | 7 | +76.6% | +64.4% to +80.3% | 7 | 7 | +62.4% | 0 |
| class RICH, legacy tier AVOID (2013-05-03 to 2013-12-31) | 26 | +67.9% | +42.5% to +87.1% | 26 | 26 | +50.9% | 0 |
| class FAIR, legacy tier AVOID (2013-06-07 to 2013-06-07) | 1 | +73.2% | +73.2% to +73.2% | 1 | 1 | +47.0% | 0 |
| FY13E $3.07 (2013-01-04 to 2013-11-01) | 44 | +77.9% | +58.0% to +96.4% | 44 | 44 | +54.1% | 7 |
| FY14E $3.39 (2013-11-08 to 2013-12-31) | 9 | +63.6% | +42.5% to +74.8% | 9 | 9 | +50.5% | 0 |
| latest print Q4 FY12 (2013-01-04 to 2013-02-01) | 5 | +83.5% | +70.3% to +90.3% | 5 | 5 | +62.1% | 5 |
| latest print Q1 FY13 (2013-02-07 to 2013-05-03) | 13 | +88.3% | +73.7% to +96.4% | 13 | 13 | +56.6% | 2 |
| latest print Q2 FY13 (2013-05-09 to 2013-08-02) | 13 | +78.2% | +68.2% to +87.1% | 13 | 13 | +50.3% | 0 |
| latest print Q3 FY13 (2013-08-08 to 2013-11-01) | 13 | +65.2% | +58.0% to +76.7% | 13 | 13 | +57.0% | 0 |
| latest print Q4 FY13 (2013-11-08 to 2013-12-31) | 9 | +63.6% | +42.5% to +74.8% | 9 | 9 | +50.5% | 0 |

3y (53 dates with one): 35 of 53 cleared, 53 beat SPY; range +39.8% to +104.2%
1-year total returns: 22.0% to 50.8%. 2-year return less SPY: 26.6 to 59.6 points.
Deepest fall inside the two years: -21.6% to -10.1%.

## What the labels of 2010-2013 suggest (hypotheses only)

| Call | Dates | Median 2-yr return | Median less SPY | Cleared the 2-yr hurdle | Cleared the 3-yr hurdle | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 132 | +69% | +30 points | 115 | 132 | 130 |
| FAIR | 42 | +78% | +38 points | 42 | 42 | 2 |
| RICH | 35 | +68% | +43 points | 35 | 17 | 0 |

- **CHEAP held on 130 of 132 dates, but it had no edge over the other classes.** 207 of the 209 dates beat SPY over two years. FAIR and RICH dates did as well as CHEAP ones, so in this range the class did not separate good entries from bad ones.
- **RICH was wrong on all 35 dates over two years.** From April 2013 the model read 20-22 times last year's earnings as the top of the range, and the stock returned another +35% to +87%. Only over three years does the call show: 17 of 35 cleared that
  hurdle, against all 174 other dates, and the median lead over SPY falls to 20 points from more than 50.
- **The entries that missed the hurdle are early:** 17 dates between January 2010 and March 2011, all CHEAP. They paid 17 to 21 times an EPS anchor of $1.82 or $2.07 before the 34% fall of summer 2011.
- **The best entries followed that fall.** August to December 2011 (22 dates, all CHEAP and BUY, from 6% under the panic floor to 25% above it) returned +90% to +122%.
- **The gap to the panic floor no longer ordered the dates** (rank correlation -0.08, against -0.89 in 2008-2009). The P/E did a little better (-0.49). The proxy composite had no use (+0.18).
- **The window did much of the work.** RICH appears as the multiples of 2000 to 2003 leave the ten years. A shorter window would have called most of these dates FAIR or RICH (163 classes at five years), and been wrong more often.

**What could be used from this, once tested elsewhere:** (1) treat RICH on a business whose earnings are growing as a reason to trim position size or shorten the horizon, not as a sell signal; (2) take a drop back toward the panic floor in such a company as the
moment to add, which is where both ranges earned most; (3) distrust a class that rests on multiples about to leave the ten-year window. One stock in one bull market, with overlapping two-year windows, gives perhaps three independent observations: this is
no evidence for a rule, and none of it goes back into the method.

# 2014-2017 (hindsight)

The 208 weekly dates from 2014-01-10 to 2017-12-29, scored on 2026-12-25 only after their build, validation outputs, README section and firewall result were committed and pushed (68cc9d2293, e24b15245f, 38edeabc29). Every date has its 6-month, 1-, 2- and
3-year horizons. By `call_check_2y`, FAIR is held when the stock lands within 15 points of SPY and RICH when it misses the hurdle and lags SPY. Tables: `retro/generators/dis/findings_tables.py 2014,2015,2016,2017`.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 51 | +18.2% | +5.9% to +36.9% | 6 | 33 | +20.6% | 17 |
| FY14E $3.39 (2014-01-10 to 2014-10-31) | 43 | +20.9% | +5.9% to +36.9% | 6 | 29 | +26.6% | 14 |
| FY15E $4.32 (2014-11-07 to 2014-12-26) | 8 | +13.4% | +8.5% to +16.9% | 0 | 4 | +6.7% | 3 |
| latest print Q4 FY13 (2014-01-10 to 2014-01-31) | 4 | +35.4% | +30.3% to +36.7% | 3 | 4 | +48.7% | 0 |
| latest print Q1 FY14 (2014-02-07 to 2014-05-02) | 13 | +26.4% | +18.2% to +36.9% | 2 | 13 | +33.9% | 0 |
| latest print Q2 FY14 (2014-05-08 to 2014-08-01) | 13 | +20.5% | +13.6% to +32.4% | 1 | 12 | +24.5% | 1 |
| latest print Q3 FY14 (2014-08-07 to 2014-10-31) | 13 | +9.0% | +5.9% to +15.8% | 0 | 0 | +13.3% | 13 |
| latest print Q4 FY14 (2014-11-07 to 2014-12-26) | 8 | +13.4% | +8.5% to +16.9% | 0 | 4 | +6.7% | 3 |

3y (51 dates with one): 3 of 51 cleared, 22 beat SPY; range +12.5% to +58.3%
1-year total returns: 11.2% to 42.7%. 2-year return less SPY: -7.0 to 26.4 points.
Deepest fall inside the two years: -27.0% to -21.6%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +2.0% | -11.9% to +25.1% | 0 | 4 | -5.0% | 49 |
| FY15E $4.32 (2015-01-02 to 2015-10-30) | 44 | +3.0% | -11.2% to +25.1% | 0 | 4 | -5.0% | 40 |
| FY16E $5.15 (2015-11-06 to 2015-12-31) | 9 | -0.9% | -11.9% to +6.0% | 0 | 0 | -7.2% | 9 |
| latest print Q4 FY14 (2015-01-02 to 2015-01-30) | 5 | +16.5% | +14.2% to +25.1% | 0 | 4 | +3.6% | 1 |
| latest print Q1 FY15 (2015-02-05 to 2015-05-01) | 13 | +8.0% | +6.4% to +10.2% | 0 | 0 | -5.0% | 13 |
| latest print Q2 FY15 (2015-05-06 to 2015-07-31) | 13 | -3.9% | -9.3% to +4.7% | 0 | 0 | -8.6% | 13 |
| latest print Q3 FY15 (2015-08-06 to 2015-10-30) | 13 | -1.7% | -11.2% to +5.4% | 0 | 0 | +0.1% | 13 |
| latest print Q4 FY15 (2015-11-06 to 2015-12-31) | 9 | -0.9% | -11.9% to +6.0% | 0 | 0 | -7.2% | 9 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -5.6% to +26.0%
1-year total returns: -18.9% to 13.5%. 2-year return less SPY: -39.7 to 6.6 points.
Deepest fall inside the two years: -27.0% to -16.3%.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 34 | +10.1% | -1.2% to +23.1% | 0 | 0 | +6.4% | 34 |
| class FAIR, legacy tier WATCHLIST (2016-02-05 to 2016-02-26) | 4 | +17.6% | +14.8% to +18.5% | 0 | 0 | +13.5% | 0 |
| class RICH, legacy tier WATCHLIST (2016-04-08 to 2016-12-02) | 14 | +24.1% | +7.3% to +31.3% | 0 | 0 | +13.6% | 14 |
| FY16E $5.15 (2016-01-08 to 2016-11-04) | 44 | +15.4% | -1.2% to +31.3% | 0 | 0 | +8.3% | 40 |
| FY17E $5.72 (2016-11-11 to 2016-12-30) | 8 | +16.7% | +2.3% to +24.1% | 0 | 0 | +9.3% | 8 |
| latest print Q4 FY15 (2016-01-08 to 2016-02-05) | 5 | +17.9% | +14.0% to +23.1% | 0 | 0 | +11.3% | 4 |
| latest print Q1 FY16 (2016-02-11 to 2016-05-06) | 13 | +6.8% | -1.2% to +18.5% | 0 | 0 | +7.8% | 10 |
| latest print Q2 FY16 (2016-05-12 to 2016-08-05) | 13 | +10.1% | +3.4% to +22.4% | 0 | 0 | +5.0% | 13 |
| latest print Q3 FY16 (2016-08-11 to 2016-11-04) | 13 | +23.6% | +18.6% to +31.3% | 0 | 0 | +13.6% | 13 |
| latest print Q4 FY16 (2016-11-11 to 2016-12-30) | 8 | +16.7% | +2.3% to +24.1% | 0 | 0 | +9.3% | 8 |

3y (52 dates with one): 6 of 52 cleared, 21 beat SPY; range +16.3% to +58.0%
1-year total returns: 0.9% to 22.6%. 2-year return less SPY: -35.4 to -2.4 points.
Deepest fall inside the two years: -16.3% to -16.3%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 40 | +26.3% | -0.5% to +47.8% | 17 | 22 | +5.6% | 18 |
| class RICH, legacy tier WATCHLIST (2017-08-10 to 2017-11-03) | 12 | +37.7% | +33.6% to +47.3% | 12 | 12 | +25.8% | 0 |
| FY17E $5.72 (2017-01-06 to 2017-11-03) | 44 | +31.9% | -0.5% to +47.3% | 21 | 26 | +9.1% | 18 |
| FY18E $5.70 (2017-11-10 to 2017-12-29) | 8 | +43.2% | +34.7% to +47.8% | 8 | 8 | +21.5% | 0 |
| latest print Q4 FY16 (2017-01-06 to 2017-02-03) | 5 | +4.7% | +3.6% to +7.3% | 0 | 0 | -0.6% | 5 |
| latest print Q1 FY17 (2017-02-09 to 2017-05-05) | 13 | +5.6% | -0.5% to +23.9% | 0 | 0 | -2.1% | 13 |
| latest print Q2 FY17 (2017-05-11 to 2017-08-04) | 13 | +34.6% | +25.4% to +41.2% | 9 | 13 | +9.9% | 0 |
| latest print Q3 FY17 (2017-08-10 to 2017-11-03) | 13 | +37.6% | +31.9% to +47.3% | 12 | 13 | +25.6% | 0 |
| latest print Q4 FY17 (2017-11-10 to 2017-12-29) | 8 | +43.2% | +34.7% to +47.8% | 8 | 8 | +21.5% | 0 |

3y (52 dates with one): 3 of 52 cleared, 7 beat SPY; range -11.7% to +68.2%
1-year total returns: -12.8% to 21.3%. 2-year return less SPY: -24.2 to 24.5 points.
Deepest fall inside the two years: -16.3% to -15.6%.

## What the labels of 2014-2017 suggest (hypotheses only)

| Dates | Number | Median 2-yr return | Median less SPY | Cleared the 2-yr hurdle | Cleared the 3-yr hurdle | Call held |
|---|---|---|---|---|---|---|
| all | 208 | +14% | -8 points | 35 | 12 | 132 |
| RICH | 204 | +14% | -8 points | 35 | 12 | 132 |
| FAIR | 4 | +16% | -31 points | 0 | 0 | 0 |
| January to July 2014 | 30 | +25% | +12 points | 6 | 3 | 1 |
| August 2014 to January 2015 | 26 | +11% | -2 points | 0 | 0 | 17 |
| February 2015 to May 5, 2017 | 118 | +6% | -21 points | 0 | 6 | 114 |
| May 11 to December 2017 | 34 | +37% | +14 points | 29 | 3 | 0 |

- **RICH was right for most of the range, after being wrong on all 35 dates of 2013.** From February 2015 to early May 2017 not one of 118 dates beat SPY or cleared the two-year hurdle. The model first called the stock RICH in April 2013, so the call came about two years early.
- **The four FAIR dates are misses the other way.** Bought at $90-95 in February 2016, the cheapest prices of that year, the stock still lagged SPY by about 31 points over two years.
- **The best entries came at the end, under the label that reads worst.** All 34 dates from May 2017 beat SPY, and the 8 dates re-filed under STREAMING returned +35% to +48%, though their two-year windows end in late 2019. Over three years only 3 of the 34 cleared the hurdle. The
  releases had named the subscriber losses for more than two years by then.
- **The gap to the panic floor ordered the dates again** (rank correlation -0.55, the P/E -0.54): from 30% to 45% above the floor the median was +29%; from 85% up, +8%. It is not a straight line: 45% to 60% above it, the median was +6%. The proxy composite pointed the wrong way (-0.25).
- **A better dashboard went with worse returns.** It read best (3.15) in November 2015 and worst (1.65) in November 2017. It did the same in 2008-2009.

**What could be used from this, once tested elsewhere:** (1) a price 85% or more above the panic floor was a poor entry (12 of 57 dates beat SPY); (2) a drop to within about 45% of the panic floor was the better entry even in a RICH
range; (3) a disruption label that arrives after two years of flat prices can mark the end of the derating rather than its start. One stock with overlapping two-year windows gives two or three independent observations: this is no evidence for a rule, and none of it goes back into
the method.

# 2018-2021 (hindsight)

The 209 weekly dates from 2018-01-05 to 2021-12-31, scored on 2026-12-25, only after the range's build, validation outputs, README section and firewall result were committed and pushed (7e0fe4bf13, 954f144bf8, a1b4d6cb4b, f992ceecd5). Every date has its 6-month, 1-, 2- and 3-year
horizons. The 15%/yr hurdle is +32.2% over two years and +52.1% over three. The tables come from `retro/generators/dis/findings_tables.py 2018,2019,2020,2021`.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-11-02) | 42 | +12.3% | -4.3% to +42.6% | 5 | 16 | +19.8% | 26 |
| class RICH, legacy tier WATCHLIST (2018-03-23 to 2018-03-23) | 1 | -9.4% | -9.4% to -9.4% | 0 | 0 | +36.6% | 1 |
| class FAIR, legacy tier WATCHLIST (2018-06-01 to 2018-06-01) | 1 | +23.0% | +23.0% to +23.0% | 0 | 1 | +31.3% | 1 |
| class CHEAP, legacy tier BUY (2018-11-09 to 2018-12-28) | 8 | +38.8% | +23.1% to +68.3% | 5 | 3 | +11.3% | 5 |
| FY18E $5.7 (2018-01-05 to 2018-11-02) | 44 | +12.3% | -9.4% to +42.6% | 5 | 17 | +21.7% | 28 |
| FY19E $7.08 (2018-11-09 to 2018-12-28) | 8 | +38.8% | +23.1% to +68.3% | 5 | 3 | +11.3% | 5 |
| latest print Q4 FY17 (2018-01-05 to 2018-02-02) | 5 | +31.7% | +28.0% to +34.4% | 2 | 5 | +18.6% | 0 |
| latest print Q1 FY18 (2018-02-08 to 2018-05-04) | 13 | +5.5% | -9.4% to +42.6% | 3 | 6 | +32.3% | 7 |
| latest print Q2 FY18 (2018-05-10 to 2018-08-03) | 13 | +10.8% | +4.3% to +25.8% | 0 | 4 | +22.5% | 10 |
| latest print Q3 FY18 (2018-08-09 to 2018-11-02) | 13 | +16.0% | +6.6% to +23.4% | 0 | 2 | +11.2% | 11 |
| latest print Q4 FY18 (2018-11-09 to 2018-12-28) | 8 | +38.8% | +23.1% to +68.3% | 5 | 3 | +11.3% | 5 |

3y (52 dates with one): 41 of 52 cleared, 34 beat SPY; range +27.8% to +95.1%
1-year total returns: -0.3% to 42.7%. 2-year return less SPY: -21.1 to 13.5 points.
Deepest fall inside the two years: -43.4% to -15.6%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-11-01) | 26 | +55.2% | +28.9% to +79.8% | 20 | 13 | +22.1% | 20 |
| class FAIR, legacy tier BUY (2019-02-22 to 2019-02-22) | 1 | +67.9% | +67.9% to +67.9% | 1 | 1 | +13.9% | 0 |
| class RICH, legacy tier BUY (2019-04-12 to 2019-04-12) | 1 | +44.7% | +44.7% to +44.7% | 1 | 0 | +9.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2019-04-18 to 2019-06-07) | 7 | +36.6% | +27.3% to +42.7% | 5 | 0 | +11.4% | 2 |
| class RICH, legacy tier WATCHLIST (2019-04-26 to 2019-08-02) | 9 | +25.3% | +24.2% to +33.0% | 1 | 0 | +11.3% | 8 |
| class FAIR, legacy tier ACCUMULATE (2019-11-08 to 2019-12-27) | 5 | +4.8% | -0.3% to +28.8% | 0 | 0 | +21.0% | 0 |
| class FAIR, legacy tier WATCHLIST (2019-11-22 to 2019-12-06) | 3 | +2.4% | -1.9% to +4.6% | 0 | 0 | +19.5% | 0 |
| FY19E $7.08 (2019-01-04 to 2019-11-01) | 44 | +35.6% | +24.2% to +79.8% | 28 | 14 | +15.7% | 30 |
| FY20E $6.27 (2019-11-08 to 2019-12-27) | 8 | +4.6% | -1.9% to +28.8% | 0 | 0 | +20.9% | 0 |
| latest print Q4 FY18 (2019-01-04 to 2019-02-01) | 5 | +56.3% | +55.2% to +63.7% | 5 | 5 | +15.4% | 5 |
| latest print Q1 FY19 (2019-02-07 to 2019-05-03) | 13 | +67.9% | +33.0% to +79.8% | 13 | 9 | +16.3% | 8 |
| latest print Q2 FY19 (2019-05-10 to 2019-08-02) | 13 | +27.3% | +24.2% to +38.8% | 3 | 0 | +11.6% | 10 |
| latest print Q3 FY19 (2019-08-08 to 2019-11-01) | 13 | +33.1% | +28.9% to +37.8% | 7 | 0 | +28.3% | 7 |
| latest print Q4 FY19 (2019-11-08 to 2019-12-27) | 8 | +4.6% | -1.9% to +28.8% | 0 | 0 | +20.9% | 0 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -40.8% to +43.7%
1-year total returns: -26.4% to 35.3%. 2-year return less SPY: -53.3 to 35.8 points.
Deepest fall inside the two years: -43.4% to -42.1%.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2020-01-03 to 2020-07-24) | 11 | -6.8% | -19.8% to +8.3% | 0 | 0 | +23.6% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2020-02-06 to 2020-02-21) | 3 | +8.1% | -0.5% to +8.9% | 0 | 0 | +23.5% | 0 |
| class CHEAP, legacy tier BUY (2020-02-28 to 2020-07-02) | 14 | +22.4% | -14.3% to +63.2% | 3 | 0 | +53.7% | 3 |
| class FAIR, legacy tier BUY (2020-06-12 to 2020-07-31) | 3 | -13.9% | -17.5% to -9.3% | 0 | 0 | +32.7% | 0 |
| class RICH, legacy tier AVOID (2020-08-06 to 2020-12-31) | 19 | -22.3% | -52.0% to -5.7% | 0 | 0 | -1.5% | 19 |
| class RICH, legacy tier WATCHLIST (2020-09-25 to 2020-10-30) | 3 | -19.8% | -23.0% to -12.6% | 0 | 0 | +6.8% | 3 |
| FY20E $6.27 (2020-01-03 to 2020-11-06) | 45 | -6.9% | -25.5% to +63.2% | 3 | 0 | +23.6% | 17 |
| FY21E $6.26 (2020-11-13 to 2020-12-31) | 8 | -35.5% | -52.0% to -31.3% | 0 | 0 | -22.7% | 8 |
| latest print Q4 FY19 (2020-01-03 to 2020-01-31) | 5 | +5.3% | -1.9% to +8.3% | 0 | 0 | +21.3% | 0 |
| latest print Q1 FY20 (2020-02-06 to 2020-05-01) | 13 | +22.4% | -0.5% to +63.2% | 3 | 0 | +53.7% | 3 |
| latest print Q2 FY20 (2020-05-07 to 2020-07-31) | 13 | -12.9% | -19.8% to +4.5% | 0 | 0 | +32.7% | 0 |
| latest print Q3 FY20 (2020-08-06 to 2020-11-06) | 14 | -15.8% | -25.5% to -5.7% | 0 | 0 | +3.5% | 14 |
| latest print Q4 FY20 (2020-11-13 to 2020-12-31) | 8 | -35.5% | -52.0% to -31.3% | 0 | 0 | -22.7% | 8 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -50.0% to +9.6%
1-year total returns: -14.0% to 122.3%. 2-year return less SPY: -57.6 to -24.7 points.
Deepest fall inside the two years: -58.3% to -33.8%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 39 | -46.8% | -52.5% to -34.9% | 0 | 0 | -43.5% | 39 |
| class FAIR, legacy tier WATCHLIST (2021-08-13 to 2021-09-17) | 5 | -53.7% | -55.7% to -50.8% | 0 | 0 | -47.0% | 0 |
| class CHEAP, legacy tier WATCHLIST (2021-08-20 to 2021-11-05) | 6 | -52.2% | -54.0% to -50.9% | 0 | 0 | -46.5% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2021-10-22 to 2021-10-29) | 2 | -51.2% | -53.1% to -51.2% | 0 | 0 | -45.0% | 0 |
| FY21E $6.26 (2021-01-08 to 2021-11-05) | 44 | -49.6% | -55.7% to -34.9% | 0 | 0 | -44.4% | 31 |
| FY22E $1.11 (2021-11-12 to 2021-12-31) | 8 | -38.9% | -44.7% to -35.1% | 0 | 0 | -39.7% | 8 |
| latest print Q4 FY20 (2021-01-08 to 2021-02-05) | 5 | -40.1% | -47.4% to -34.9% | 0 | 0 | -35.6% | 5 |
| latest print Q1 FY21 (2021-02-12 to 2021-05-07) | 13 | -46.8% | -52.5% to -42.4% | 0 | 0 | -45.0% | 13 |
| latest print Q2 FY21 (2021-05-14 to 2021-08-06) | 13 | -49.9% | -51.3% to -47.0% | 0 | 0 | -43.8% | 13 |
| latest print Q3 FY21 (2021-08-13 to 2021-11-05) | 13 | -53.1% | -55.7% to -50.8% | 0 | 0 | -46.5% | 0 |
| latest print Q4 FY21 (2021-11-12 to 2021-12-31) | 8 | -38.9% | -44.7% to -35.1% | 0 | 0 | -39.7% | 8 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -52.3% to -19.8%
1-year total returns: -46.9% to -11.4%. 2-year return less SPY: -58.5 to -37.1 points.
Deepest fall inside the two years: -58.3% to -49.8%.

## What the labels of 2018-2021 suggest (hypotheses only)

| Dates | Number | Median 2-yr return | Median less SPY | Cleared the 2-yr hurdle | Cleared the 3-yr hurdle | Beat SPY over 2 years | Call held |
|---|---|---|---|---|---|---|---|
| all | 209 | +6% | -32 points | 41 | 41 | 34 | 127 |
| RICH | 121 | -7% | -30 points | 12 | 40 | 16 | 98 |
| FAIR | 29 | -2% | -46 points | 1 | 1 | 2 | 1 |
| CHEAP | 59 | +32% | -25 points | 28 | 0 | 16 | 28 |
| CHEAP, November 2018 to April 2019 | 21 | +64% | +12 points | 18 | 0 | 16 | 18 |
| CHEAP, August to November 2019 | 13 | +33% | -23 points | 7 | 0 | 0 | 7 |
| CHEAP, February to July 2020 | 17 | +17% | -38 points | 3 | 0 | 0 | 3 |
| CHEAP, August to November 2021 | 8 | -53% | -52 points | 0 | 0 | 0 | 0 |
| RICH, 2018 | 43 | +12% | -2 points | 5 | 40 | 16 | 27 |
| RICH, April to August 2019 | 17 | +28% | -21 points | 7 | 0 | 0 | 10 |
| RICH, from August 2020 | 61 | -43% | -48 points | 0 | 0 | 0 | 61 |

- **CHEAP worked when the price was low against the earnings, and failed when only the growth was high.** The 21 dates from November 2018 to April 2019, at 15 to 17 times earnings, returned a median +64%, and 16 beat SPY. The 8 dates from August to November 2021, at 27 to 29 times and
  +45% quarterly growth against a closed year, lost half their value. The worst two-year returns of the whole DIS series are the FAIR and CHEAP dates of those weeks.
- **RICH from August 2020 held on all 61 dates** (median -43%). It rested on 2019's earnings, which neither the loss year nor the company's own figures had matched since.
- **The distance to the panic floor ordered the dates again** (rank correlation -0.79, the P/E -0.80, the proxy composite +0.16). Up to 30% above the floor the median was +39%; from 85% up it was -49%, and none of those 49 dates beat SPY.
- **The March 2020 low was a good price and a poor two-year holding.** The dates from 2020-03-20 to 2020-04-03 cleared the hurdle (+44% to +63%), but even they lagged SPY by 36 to 41 points, and no date after 2019-04-05 beat it.
- **Three-year results invert 2018 and 2019.** 41 of the 52 dates of 2018 cleared the three-year hurdle, because their windows end near the 2021 peak; none from 2019 on did.
- **Re-filing under STREAMING marked poor dates in 2021 and good ones before.** The 21 dates of 2021 lost 35% to 51%; of the 10 earlier ones, 7 cleared the hurdle and 7 beat SPY.

**What could be used from this, once tested elsewhere:** (1) do not act on CHEAP when the price is 60% or more above the panic floor: none of the 75 such dates here cleared the hurdle or beat SPY; (2) treat a quarter's growth that comes from an acquisition or from a closed year-ago
quarter as no evidence of cheapness, and look at the P/E percentile instead; (3) within 30% of the panic floor, half the dates beat SPY and 23 of 43 cleared the hurdle. One stock with overlapping two-year windows gives two or three independent observations: this is no evidence for a rule, and none of it goes back
into the method.

# 2022-2026 (hindsight)

The 259 weekly dates from 2022-01-07 to 2026-12-18, scored on 2026-12-25 only after their build, validation outputs, README section and firewall result were committed and pushed (2dd885e893, 034d80763f, 08dcef8443). The last close used is that of 2026-12-24. The 155 dates
to 2024-12-20 have their two-year horizon, 103 their three-year one, 207 their one-year one; the 104 dates from 2024-12-27 on have no two-year result yet. RICH is held when the stock misses the hurdle and lags SPY. Tables: `retro/generators/dis/findings_tables.py 2022,2023,2024,2025,2026`.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 52 | -5.8% | -42.2% to +29.0% | 0 | 0 | -9.9% | 52 |
| FY22E $1.11 (2022-01-07 to 2022-11-04) | 44 | -10.8% | -42.2% to +7.9% | 0 | 0 | -12.8% | 44 |
| FY23E $1.75 (2022-11-10 to 2022-12-30) | 8 | +24.5% | +10.3% to +29.0% | 0 | 0 | +10.0% | 8 |
| latest print Q4 FY21 (2022-01-07 to 2022-02-04) | 5 | -32.0% | -42.2% to -31.0% | 0 | 0 | -35.6% | 5 |
| latest print Q1 FY22 (2022-02-11 to 2022-05-06) | 13 | -14.0% | -27.7% to +5.9% | 0 | 0 | -32.0% | 13 |
| latest print Q2 FY22 (2022-05-13 to 2022-08-05) | 13 | +0.8% | -17.0% to +7.9% | 0 | 0 | -5.7% | 13 |
| latest print Q3 FY22 (2022-08-12 to 2022-11-04) | 13 | -8.5% | -28.7% to +2.8% | 0 | 0 | -6.6% | 13 |
| latest print Q4 FY22 (2022-11-10 to 2022-12-30) | 8 | +24.5% | +10.3% to +29.0% | 0 | 0 | +10.0% | 8 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -37.1% to +35.0%
1-year total returns: -40.5% to 4.3%. 2-year return less SPY: -65.8 to -22.9 points.
Deepest fall inside the two years: -49.8% to -30.3%.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 49 | +24.7% | -15.2% to +47.8% | 17 | 1 | +14.3% | 32 |
| class RICH, legacy tier WATCHLIST (2023-07-21 to 2023-08-04) | 3 | +40.6% | +40.3% to +41.8% | 3 | 0 | +20.7% | 0 |
| FY23E $1.75 (2023-01-06 to 2023-11-03) | 44 | +27.2% | -15.2% to +47.8% | 20 | 1 | +11.2% | 24 |
| FY24E $1.75 (2023-11-10 to 2023-12-29) | 8 | +20.6% | +7.9% to +29.1% | 0 | 0 | +19.0% | 8 |
| latest print Q4 FY22 (2023-01-06 to 2023-02-03) | 5 | +4.6% | +4.1% to +19.6% | 0 | 0 | -0.3% | 5 |
| latest print Q1 FY23 (2023-02-10 to 2023-05-05) | 13 | +2.3% | -15.2% to +12.8% | 0 | 0 | +2.5% | 13 |
| latest print Q2 FY23 (2023-05-12 to 2023-08-04) | 13 | +35.1% | +21.5% to +41.8% | 8 | 0 | +14.3% | 5 |
| latest print Q3 FY23 (2023-08-11 to 2023-11-03) | 13 | +38.1% | +28.4% to +47.8% | 12 | 1 | +30.6% | 1 |
| latest print Q4 FY23 (2023-11-10 to 2023-12-29) | 8 | +20.6% | +7.9% to +29.1% | 0 | 0 | +19.0% | 8 |

3y (51 dates with one): 0 of 52 cleared, 0 beat SPY; range -3.6% to +49.5%
1-year total returns: -12.7% to 27.7%. 2-year return less SPY: -49.8 to 1.1 points.
Deepest fall inside the two years: -33.5% to -30.3%.

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 51 | +5.6% | -22.7% to +27.9% | 0 | 0 | +8.5% | 51 |
| FY24E $1.75 (2024-01-05 to 2024-11-08) | 45 | +4.6% | -22.7% to +27.9% | 0 | 0 | +9.5% | 45 |
| FY25E $2.72 (2024-11-15 to 2024-12-20) | 6 | +13.5% | +4.2% to +18.4% | 0 | 0 | -8.7% | 6 |
| latest print Q4 FY23 (2024-01-05 to 2024-02-02) | 5 | +21.9% | +9.8% to +27.9% | 0 | 0 | +18.3% | 5 |
| latest print Q1 FY24 (2024-02-09 to 2024-05-03) | 13 | -7.0% | -22.7% to +0.9% | 0 | 0 | -2.1% | 13 |
| latest print Q2 FY24 (2024-05-08 to 2024-08-02) | 13 | +3.4% | +0.1% to +10.2% | 0 | 0 | +9.8% | 13 |
| latest print Q3 FY24 (2024-08-08 to 2024-11-08) | 14 | +20.4% | +10.0% to +25.0% | 0 | 0 | +12.3% | 14 |
| latest print Q4 FY24 (2024-11-15 to 2024-12-20) | 6 | +13.5% | +4.2% to +18.4% | 0 | 0 | -8.7% | 6 |

3y: none yet
1-year total returns: -28.6% to 36.2%. 2-year return less SPY: -51.2 to -0.8 points.
Deepest fall inside the two years: -33.5% to -28.3%.

## 2025 and 2026 (103 dates, and 2024-12-27: no two-year horizon yet)

| Call | Horizon | Dates | Median total return | Median less SPY | Beat SPY |
|---|---|---|---|---|---|
| RICH, 2024-12-27 to 2025-11-07 | 6 months | 46 | -2.9% | -12 points | 13 |
| RICH, 2024-12-27 to 2025-11-07 | 1 year | 46 | -3.9% | -22 points | 0 |
| CHEAP, 2025-11-14 to 2026-06-18 | 6 months | 32 | +3.1% | -11 points | 9 |
| CHEAP, 2025-11-14 to 2025-12-19 | 1 year | 6 | +18.5% | +12 points | 6 |

## What the labels of 2022-2026 suggest (hypotheses only)

| Dates | Number | Median 2-yr return | Median less SPY | Cleared the 2-yr hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| all scored, every one RICH | 155 | +6% | -36 points | 20 | 1 | 135 |
| January to April 2022 | 17 | -19% | -41 points | 0 | 0 | 17 |
| May to November 4, 2022 | 27 | -5% | -51 points | 0 | 0 | 27 |
| November 10, 2022 to May 5, 2023 | 26 | +9% | -41 points | 0 | 0 | 26 |
| May 12 to November 3, 2023 | 26 | +38% | -15 points | 20 | 1 | 6 |
| November 10, 2023 to February 2, 2024 | 13 | +21% | -27 points | 0 | 0 | 13 |
| February 9 to May 3, 2024 | 13 | -7% | -43 points | 0 | 0 | 13 |
| from May 8, 2024 | 33 | +10% | -24 points | 0 | 0 | 33 |

- **RICH was right for owners of the index:** 154 of 155 dates lagged SPY over two years, by a median 36 points, and all 103 with a three-year result lagged it too. It never changed, though, so it could not tell a good year from a bad one.
- **It was wrong where the stock was cheapest in dollars.** The 20 misses are all between 2023-06-16 and 2023-11-03, at $79 to $93: +32% to +48% in two years, enough for the hurdle, and still behind SPY on all but one (2023-09-01).
- **The distance to the panic floor ordered the dates** (rank correlation -0.85; the price alone -0.88), though the floor itself, $17 to $49, was never near. Up to 200% above it the median was +37%, from 300% up it was below zero. The proxy composite pointed the wrong way (-0.65): it was
  highest while the parks reopened in 2022, before the worst entries.
- **The turn to CHEAP in November 2025 is not tested yet.** Its first six dates beat SPY over one year. Over six months 9 of 32 did. The $6.85 behind it holds $2.11 a share of one-time tax benefits, and the class would be the same without them.
- **Re-filing under STREAMING did not mark the poor dates:** the 70 re-filed dates returned a median +23%, the 85 on the watch list +1%.

**What could be used from this, once tested elsewhere:** (1) when a class rests on depressed reported earnings, judge the entry by price against its own last year or two, because that is what separated +38% from -19% here; (2) do not take a two-year gain as proof of a good choice: 20 of these dates cleared 15% a year
and 19 of them still lost to the index; (3) treat the present CHEAP as an open position with one good early reading, not as a confirmed signal. One stock with overlapping two-year windows gives two independent observations: this is no evidence for a rule, and none of it goes back into the method.

# Across 2008-2026 (hindsight)

All 990 weekly dates, 886 of them scored over two years (2008-01-04 to 2024-12-20). The tables are `retro/tools/all_years_summary.py DIS --tables`; `--check` proves that they match the archive.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 296 | 258 (87%) | 51% | +44.0% | +18.9 | 83% |
| FAIR | 75 | 3 (4%) | 29% | +62.6% | +28.3 | 59% |
| RICH | 515 | 365 (71%) | 49% | +10.1% | -18.8 | 24% |
| All | 886 | 626 (71%) |  | +21.5% | -3.5 | 47% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 21.08-34.91 | 52/0/0 | +10.9% | +20.1 | 12 | 52 of 52 |
| 2009 | 15.83-32.29 | 53/0/0 | +60.8% | +19.9 | 33 | 48 of 53 |
| 2010 | 29.54-37.75 | 52/0/0 | +36.8% | +12.9 | 39 | 50 of 52 |
| 2011 | 29.83-43.56 | 40/10/2 | +69.5% | +39.2 | 48 | 42 of 52 |
| 2012 | 38.40-52.97 | 33/19/0 | +86.3% | +40.0 | 52 | 33 of 52 |
| 2013 | 50.58-76.40 | 7/13/33 | +74.8% | +44.8 | 53 | 7 of 53 |
| 2014 | 72.61-95.03 | 0/0/51 | +18.2% | +6.8 | 6 | 17 of 51 |
| 2015 | 90.96-120.07 | 0/0/53 | +2.0% | -24.2 | 0 | 49 of 53 |
| 2016 | 90.31-105.54 | 0/4/48 | +15.1% | -24.0 | 0 | 48 of 52 |
| 2017 | 97.07-115.60 | 0/0/52 | +34.2% | +11.2 | 29 | 18 of 52 |
| 2018 | 98.54-118.90 | 8/1/43 | +16.1% | -1.6 | 10 | 33 of 52 |
| 2019 | 108.23-151.58 | 26/9/17 | +33.0% | -20.6 | 28 | 30 of 52 |
| 2020 | 85.98-181.18 | 17/14/22 | -12.6% | -39.0 | 3 | 25 of 53 |
| 2021 | 146.22-197.16 | 8/5/39 | -47.8% | -52.2 | 0 | 39 of 52 |
| 2022 | 86.88-157.83 | 0/0/52 | -6.2% | -44.2 | 0 | 52 of 52 |
| 2023 | 79.33-110.71 | 0/0/52 | +25.8% | -25.9 | 20 | 32 of 52 |
| 2024 | 85.96-122.36 | 0/0/51 | +5.6% | -32.4 | 0 | 51 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 272 | +43.6% | +18.8 | 84% |
| tier ACCUMULATE | 77 | +48.8% | +25.9 | 64% |
| tier WATCHLIST | 80 | +27.6% | -7.1 | 40% |
| tier AVOID | 457 | +8.0% | -21.7 | 23% |
| price below the EPP floor | 106 | +22.6% | +20.1 | 95% |
| price above the EPP floor | 780 | +21.2% | -8.8 | 40% |
| CHEAP on the highest EPS of the history | 179 | +63.7% | +22.6 | 88% |
| CHEAP on a lower EPS | 117 | +36.2% | +12.0 | 75% |
| label holds in every robustness variant | 561 | +16.2% | -7.7 | 41% |
| label changes in some variant | 325 | +32.6% | +11.2 | 57% |

**What nineteen years of labels suggest (hypotheses only)**

- **CHEAP carried information.** It was right on 258 of 296 dates (87%), where the same label on every date would be right on 51%. Its median lead over SPY is 19 points. RICH was right on 365 of 515 (71%, against 49%), and its dates lag by 19 points.
- **FAIR carried none:** 3 of 75 calls held. The stock moved more than 15 points away from SPY almost every time, up in 2011-2013 and down in 2019-2021.
- **The two failures are at the turns.** From April 2013 the model called RICH a stock that went on to earn 42% to 87% in two years, because the high multiples of 2000 to 2003 had just left the window. From August to November 2021 it called CHEAP and FAIR a stock that would
  halve, because one quarter's growth against closed parks fed BASE.
- **What it paid beat what it reported.** Entry price, P/E percentile and distance to the panic floor each rank the two-year return the right way in 16 of 17 years. The proxy composite, built on the latest quarter, does so in 7 of 17.
- **CHEAP worked best with earnings at their high:** 158 of 179 such dates beat SPY (88%), against 88 of 117 (75%) with lower ones. Below the panic floor, 101 of 106 beat it, and 104 of the 106 are dates of 2008 and 2009.
- **From 2015 on the stock is a different one for an index investor:** 73 of 521 scored dates beat SPY, against 340 of 365 before.

**What could be used from this, once tested elsewhere:** (1) lean on CHEAP when the P/E is low in its own range and current earnings are at or near their high, and ignore it when it comes from one quarter's growth; (2) use RICH as a reason not to add, not as a reason to short: 102 of 515 such dates still cleared 15% a year; (3) ignore
FAIR and the quarterly composite for timing; (4) on the last date, 2026-12-18 ($129.12), the model says CHEAP and BUY, but at the 62nd percentile of its own P/E range, with earnings below last year's, and on growth that includes a 53rd week: without that week the class is FAIR. By (1) that is the weak kind of CHEAP. One stock over nineteen
years holds about nine independent two-year windows, and the reader of this page knows how they ended. Nothing here goes back into the method.
