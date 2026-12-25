# PRU 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed (retro/README.md, "PRU").
These are hypotheses for the live model, to be tested on other tickers and periods. None may feed `retro/facts/PRU.json`, `retro/build_pru.py`, the
engine or any rule of any ticker. Tables: `python3 retro/generators/pru/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`;
"call held" is `call_check_2y`: CHEAP should clear the 15%/yr hurdle or beat SPY).

## What happened

- **The class did not discriminate at all.** All 105 dates are CHEAP and BUY. The call held on 50 of them.
- **Buying before October 2008 lost money on almost every date.** The 39 dates to 2008-09-26 returned -41% to +0.2% over two years, median -21%. Six of them held,
  each because SPY fell a little more.
- **CHEAP paid from the crash to July 2009.** The call held on all 43 dates from 2008-10-10 to 2009-07-31, median +105%, up to +478% from $11.38 on 2009-03-06.
- **From August 2009 it stopped paying.** The 22 dates from 2009-08-07 returned -6% to +31%, and 1 held.
- The price landed in the BEAR case on 94 dates and in BASE on 11. It never reached BULL.

## Observations (hypotheses)

1. **The distance below the floor separated good from bad dates; the class did not.** At more than 60% below the EPP floor the call held on 26 of 26 dates (median +138%), at 40-60%
   below on 18 of 30, at 20-40% below on 4 of 15, and nearer the floor or above it on 2 of 34.
2. **The multiple says the same.** Below 5x the call held on 33 of 33 dates, at 5-8x on 12 of 34, at 8x and more on 5 of 38. The first line is one crash and one rebound.
3. **The signals pointed the wrong way.** The proxy composite was highest where the calls failed (2.40-2.45 to April 2008 and 3.20 from November 2009: 0 of 25 held) and lowest where they
   paid (1.50 from October 2008 to February 2009 and from May to August 2009: 29 of 30). Quarterly figures lag the price in a crash and a rebound.
4. **The peak-year anchor hid the change.** FY07's $7.58 stood for 97 dates. The scenario prices built on it were too high throughout: 94 landings in BEAR.
5. **The adjusted operating basis would not have helped.** It moves no class, only 14 tiers.
6. **Few independent observations.** The 105 weeks hold about four episodes: the slide to September 2008, the crash, the rebound and the plateau. Overlapping two-year windows
   make the counts look firmer than they are.

## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-31) | 53 | -17.9% | -41.3% to +241.3% | 12 | 19 | -28.9% | 19 |
| FY07E $6.36 (last full year, FY06) (2008-01-04 to 2008-02-22) | 8 | -32.8% | -41.3% to -27.9% | 0 | 0 | -50.2% | 0 |
| FY08E $7.58 (last full year, FY07) (2008-02-29 to 2008-12-31) | 45 | -15.5% | -34.5% to +241.3% | 12 | 19 | -26.1% | 19 |
| latest print Q3 2007 (2008-01-04 to 2008-02-22) | 8 | -32.8% | -41.3% to -27.9% | 0 | 0 | -50.2% | 0 |
| latest print Q4 2007 (2008-02-29 to 2008-04-25) | 9 | -19.3% | -26.4% to -11.9% | 0 | 0 | -40.3% | 0 |
| latest print Q1 2008 (2008-05-02 to 2008-07-25) | 13 | -15.4% | -22.3% to +0.2% | 0 | 6 | -28.3% | 6 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | -22.1% | -34.5% to +56.7% | 2 | 3 | -26.1% | 3 |
| latest print Q3 2008 (2008-10-31 to 2008-12-31) | 10 | +119.0% | +63.5% to +241.3% | 10 | 10 | +106.7% | 10 |

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-12-31) | 52 | +59.7% | -6.2% to +477.5% | 30 | 30 | +45.8% | 31 |
| FY08E $7.58 (last full year, FY07) (2009-01-09 to 2009-02-20) | 7 | +144.5% | +94.6% to +272.1% | 7 | 7 | +114.0% | 7 |
| FY09E $7.58 (last full year, FY07) (2009-02-27 to 2009-12-31) | 45 | +36.7% | -6.2% to +477.5% | 23 | 23 | +29.9% | 24 |
| latest print Q3 2008 (2009-01-09 to 2009-02-20) | 7 | +144.5% | +94.6% to +272.1% | 7 | 7 | +114.0% | 7 |
| latest print Q4 2008 (2009-02-27 to 2009-05-08) | 11 | +170.0% | +42.5% to +477.5% | 11 | 10 | +143.5% | 11 |
| latest print Q1 2009 (2009-05-12 to 2009-08-07) | 13 | +62.9% | +16.7% to +95.8% | 12 | 12 | +47.4% | 12 |
| latest print Q2 2009 (2009-08-11 to 2009-11-06) | 13 | +1.2% | -6.2% to +30.8% | 0 | 1 | +20.0% | 1 |
| latest print Q3 2009 (2009-11-10 to 2009-12-31) | 8 | +7.3% | -1.4% to +15.3% | 0 | 0 | +18.2% | 0 |

Three years on, 11 of the 53 dates of 2008 and 17 of the 52 dates of 2009 cleared the hurdle.

# PRU 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the range's 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "PRU 2010-2013"). The rules at the top of this file apply.
Tables: `python3 retro/generators/pru/findings_tables.py 2010,2011,2012,2013`.

## What happened

- **CHEAP failed on 79 dates in a row, then held on 85 in a row.** All 79 CHEAP dates to 2011-07-08 returned -16% to +29% over two years (median +1%) and none held. All 85 from 2011-07-15 held, +34% or more, median +67%.
- **The ten FAIR dates were missed gains.** February to May 2013 returned +34% to +56%, and all ten cleared the hurdle. FAIR counts as held in the tables because its test is looser.
- **RICH held on 32 of 35 dates.** From May 2013 the two-year return was -8% to +36%, median +7%. The three misses are the first weeks (May and June 2013).
- **The label was right for a reason that has little to do with value.** It rests on FY2012's $0.91, set by currency and derivative marks and one assumption review. The price had risen 47% from its low of June 2012 to May 2013, and that did the work.
- The price landed in the BEAR case on 109 dates, in BASE on 65 and in BULL on 35. All 35 BULL landings are RICH dates, whose BULL case is $12 to $16.

## Observations (hypotheses)

1. **Price to book sorted the CHEAP dates; the class and the distance to the floor did not.** Below 0.8 times attributed equity the call held on 70 of 73 dates, at 0.8-0.9 on 12 of 25, at 0.9 and above on 3 of 66. The gap to the EPP floor shows no
   order: 20 of 57 held at 30-40% below it, 5 of 14 above it. That contradicts the first observation of 2008-2009.
2. **The highest signal scores again came before the weak returns.** The proxy composite of 3.0 and above held on 23 of 70 CHEAP dates, 2.5 to 3.0 on 46 of 78, below 2.5 on 16 of 16. The same order as in 2008-2009.
3. **A shrinking BASE was no warning.** With BASE at or below zero the call held on 29 of 39 dates, at +20% to +50% on 13 of 47. One quarter's revenues say little here.
4. **An anchor year that includes a large one-off gain weakened nothing visible.** FY09's $7.59 stood for 52 dates, none of which held, but the last usable year before it, $7.47, would have given the same class.
5. **The two calls that matter most cut opposite ways.** With FY2012 left out, 22 of the 35 RICH dates would have been CHEAP or FAIR and the ten FAIR ones CHEAP: right for the ten, wrong for most of the rest.
6. **Few independent observations.** The 209 weeks hold about three episodes: the plateau of 2010 to mid-2011, the trough of late 2011 and 2012, and the rise of 2013.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +3.3% | -16.2% to +28.7% | 0 | 0 | -1.9% | 0 |
| FY09E $7.58 (last full year, FY07) (2010-01-08 to 2010-02-26) | 8 | +21.5% | +3.3% to +28.7% | 0 | 0 | +12.8% | 0 |
| FY10E $7.59 (last full year, FY09) (2010-03-02 to 2010-12-31) | 44 | -0.3% | -16.2% to +20.2% | 0 | 0 | -3.7% | 0 |
| latest print Q3 2009 (2010-01-08 to 2010-02-26) | 8 | +21.5% | +3.3% to +28.7% | 0 | 0 | +12.8% | 0 |
| latest print Q4 2009 (2010-03-02 to 2010-05-07) | 10 | +7.7% | -6.5% to +20.2% | 0 | 0 | -5.3% | 0 |
| latest print Q1 2010 (2010-05-11 to 2010-08-06) | 13 | -12.6% | -16.2% to -4.6% | 0 | 0 | -5.2% | 0 |
| latest print Q2 2010 (2010-08-10 to 2010-11-05) | 13 | +9.0% | -4.6% to +15.2% | 0 | 0 | -0.3% | 0 |
| latest print Q3 2010 (2010-11-09 to 2010-12-31) | 8 | -1.7% | -5.4% to +6.4% | 0 | 0 | -1.1% | 0 |

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 41 | +59.8% | -10.2% to +106.1% | 25 | 25 | +14.8% | 25 |
| class CHEAP, legacy tier ACCUMULATE (2011-03-01 to 2011-07-08) | 11 | +6.3% | -10.1% to +25.2% | 0 | 0 | -13.8% | 0 |
| FY10E $7.59 (last full year, FY09) (2011-01-07 to 2011-02-25) | 8 | -2.4% | -10.2% to +1.3% | 0 | 0 | -11.3% | 0 |
| FY11E $5.73 (last full year, FY10) (2011-03-01 to 2011-12-30) | 44 | +48.9% | -10.1% to +106.1% | 25 | 25 | +11.6% | 25 |
| latest print Q3 2010 (2011-01-07 to 2011-02-25) | 8 | -2.4% | -10.2% to +1.3% | 0 | 0 | -11.3% | 0 |
| latest print Q4 2010 (2011-03-01 to 2011-05-06) | 10 | +0.5% | -10.1% to +8.7% | 0 | 0 | -13.2% | 0 |
| latest print Q1 2011 (2011-05-10 to 2011-08-05) | 13 | +25.2% | +6.3% to +59.8% | 4 | 4 | -5.3% | 4 |
| latest print Q2 2011 (2011-08-09 to 2011-11-04) | 13 | +69.8% | +48.9% to +87.2% | 13 | 13 | +29.9% | 13 |
| latest print Q3 2011 (2011-11-08 to 2011-12-30) | 8 | +88.4% | +67.3% to +106.1% | 8 | 8 | +39.5% | 8 |

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +70.2% | +36.0% to +103.7% | 52 | 51 | +55.7% | 52 |
| FY11E $5.73 (last full year, FY10) (2012-01-06 to 2012-02-24) | 8 | +51.6% | +39.9% to +77.9% | 8 | 8 | +28.1% | 8 |
| FY12E $7.14 (last full year, FY11) (2012-02-28 to 2012-04-20) | 8 | +41.9% | +36.0% to +49.2% | 8 | 7 | +24.6% | 8 |
| FY12E $6.86 (last full year, FY11) (2012-04-27 to 2012-12-28) | 36 | +73.6% | +37.8% to +103.7% | 36 | 36 | +64.5% | 36 |
| latest print Q3 2011 (2012-01-06 to 2012-02-24) | 8 | +51.6% | +39.9% to +77.9% | 8 | 8 | +28.1% | 8 |
| latest print Q4 2011 (2012-02-28 to 2012-05-04) | 10 | +41.9% | +36.0% to +62.4% | 10 | 9 | +26.6% | 10 |
| latest print Q1 2012 (2012-05-08 to 2012-08-03) | 13 | +92.8% | +68.9% to +103.7% | 13 | 13 | +73.3% | 13 |
| latest print Q2 2012 (2012-08-07 to 2012-11-02) | 13 | +64.6% | +48.1% to +74.2% | 13 | 13 | +52.3% | 13 |
| latest print Q3 2012 (2012-11-09 to 2012-12-28) | 8 | +75.8% | +70.1% to +81.3% | 8 | 8 | +65.9% | 8 |

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-02-22) | 8 | +47.1% | +35.6% to +66.3% | 8 | 7 | +49.6% | 8 |
| class FAIR, legacy tier BUY (2013-02-26 to 2013-05-03) | 10 | +47.7% | +34.1% to +55.9% | 10 | 9 | +45.2% | 10 |
| class RICH, legacy tier AVOID (2013-05-07 to 2013-12-31) | 35 | +7.1% | -7.9% to +35.9% | 3 | 2 | +7.2% | 32 |
| FY12E $6.86 (last full year, FY11) (2013-01-04 to 2013-02-22) | 8 | +47.1% | +35.6% to +66.3% | 8 | 7 | +49.6% | 8 |
| FY13E $0.91 (last full year, FY12) (2013-02-26 to 2013-12-31) | 45 | +16.4% | -7.9% to +55.9% | 13 | 11 | +9.0% | 42 |
| latest print Q3 2012 (2013-01-04 to 2013-02-22) | 8 | +47.1% | +35.6% to +66.3% | 8 | 7 | +49.6% | 8 |
| latest print Q4 2012 (2013-02-26 to 2013-05-03) | 10 | +47.7% | +34.1% to +55.9% | 10 | 9 | +45.2% | 10 |
| latest print Q1 2013 (2013-05-07 to 2013-08-02) | 13 | +29.0% | +12.4% to +35.9% | 3 | 2 | +19.0% | 10 |
| latest print Q2 2013 (2013-08-09 to 2013-11-01) | 13 | +5.1% | +1.4% to +18.5% | 0 | 0 | +7.0% | 13 |
| latest print Q3 2013 (2013-11-08 to 2013-12-31) | 9 | +0.1% | -7.9% to +6.0% | 0 | 0 | -6.0% | 9 |

# PRU 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the range's 208 models were built, validated, firewalled, committed and pushed (retro/README.md, "PRU 2014-2017"). The rules at the top of this file apply.
Tables: `python3 retro/generators/pru/findings_tables.py 2014,2015,2016,2017`.

## What happened

- **The call held on 73 of 208 dates: RICH 43 of 100, CHEAP 30 of 73, FAIR 0 of 35.**
- **RICH was right for ten months and then wrong for fifteen.** All 43 dates to 2014-10-31 returned -22% to +11% over two years. From 2014-11-07 to 2016-02-19 none of the 57 RICH dates held: +10% to +87%.
- **CHEAP was right for six months and then wrong.** All 27 dates from 2016-02-23 to 2016-08-26 returned +34% to +78%. From 2016-09-02 to 2016-11-04 3 of 10 held. From 2016-11-08 none of 36 did: -20% to +17%.
- **FAIR was wrong on both sides.** The eleven dates of 2015 and early 2016 returned +35% to +84%, the 24 of 2017 -17% to +1%. FAIR holds when the return stays within 15 points of SPY, and none did.
- **The turning points are the anchor's, one year late.** The largest gains came while $3.20 was in force, just before the 10-K with $12.17. The losses came after the price had risen 72% under that $12.17.
- The price landed in BASE on 92 dates, in BULL on 62, in XBULL on 39 and in BEAR on 15. All 39 XBULL landings are RICH dates on FY12's $1.01, an artefact of that anchor: its bull case is far below any price of the period.

## Observations (hypotheses)

1. **Price to book sorted the returns again; the class did not.** Below 0.8 times equity 32 of 43 dates cleared the hurdle, at 0.8-1.0 45 of 98, at 1.0 and above none of 67. Among the CHEAP dates the call held on 25 of 36 below 0.8,
   on 5 of 17 at 0.8-0.9 and on none of 20 above.
2. **The gap to the EPP floor sorted the CHEAP dates this time.** At 30% or more below the floor the call held on 30 of 36 dates, nearer to it or above on 0 of 37. That agrees with 2008-2009 and not with 2010-2013.
3. **The highest signal scores came before the weak returns a third time.** Among CHEAP dates the call held on 30 of 45 with a proxy composite below 2.3, and on 0 of 28 above it.
4. **A BUY that rests on a bull multiple from depressed years was worthless here.** All 45 dates on FY16's $9.71 carry BUY, with a 26x bull multiple out of 2012 and 2014. None held.
5. **An anchor year far from the others marks a date to distrust, in either direction.** The long runs of wrong calls, RICH on $1.01 and $3.20 and CHEAP on
   $12.17, all stood on a year far from the $9 to $10 of adjusted earnings the company reported each year from 2013 to 2016.
6. **Few independent observations.** The 208 weeks hold about three episodes: the plateau of 2014 and 2015, the low of early 2016, and the high of 2017. Overlapping two-year windows make the counts look firmer than they are.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 51 | -6.7% | -22.0% to +26.7% | 0 | 8 | -9.0% | 43 |
| FY13E $0.91 (last full year, FY12) (2014-01-10 to 2014-02-21) | 7 | -16.1% | -22.0% to -11.5% | 0 | 0 | -2.8% | 7 |
| FY14E $1.01 (last full year, FY12) (2014-02-28 to 2014-12-26) | 44 | -5.2% | -19.2% to +26.7% | 0 | 8 | -10.2% | 36 |
| latest print Q3 2013 (2014-01-10 to 2014-02-21) | 7 | -16.1% | -22.0% to -11.5% | 0 | 0 | -2.8% | 7 |
| latest print Q4 2013 (2014-02-28 to 2014-05-02) | 10 | -7.1% | -15.1% to +3.7% | 0 | 0 | -3.5% | 10 |
| latest print Q1 2014 (2014-05-09 to 2014-08-01) | 13 | -9.5% | -19.2% to +2.8% | 0 | 0 | -11.4% | 13 |
| latest print Q2 2014 (2014-08-08 to 2014-10-31) | 13 | -6.0% | -8.8% to +10.6% | 0 | 0 | -13.5% | 13 |
| latest print Q3 2014 (2014-11-07 to 2014-12-26) | 8 | +23.6% | +10.1% to +26.7% | 0 | 8 | -10.0% | 0 |

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 43 | +34.7% | +20.4% to +53.3% | 30 | 43 | +12.2% | 0 |
| class FAIR, legacy tier BUY (2015-02-24 to 2015-05-01) | 10 | +39.2% | +35.4% to +44.2% | 10 | 10 | +10.0% | 0 |
| FY14E $1.01 (last full year, FY12) (2015-01-02 to 2015-02-20) | 8 | +43.1% | +21.3% to +46.0% | 6 | 8 | +3.9% | 0 |
| FY15E $3.2 (last full year, FY14) (2015-02-24 to 2015-12-31) | 45 | +37.8% | +20.4% to +53.3% | 34 | 45 | +12.2% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-02-20) | 8 | +43.1% | +21.3% to +46.0% | 6 | 8 | +3.9% | 0 |
| latest print Q4 2014 (2015-02-24 to 2015-05-01) | 10 | +39.2% | +35.4% to +44.2% | 10 | 10 | +10.0% | 0 |
| latest print Q1 2015 (2015-05-08 to 2015-07-31) | 13 | +30.8% | +20.4% to +34.4% | 4 | 13 | +9.0% | 0 |
| latest print Q2 2015 (2015-08-07 to 2015-10-30) | 13 | +41.3% | +24.7% to +49.9% | 11 | 13 | +29.7% | 0 |
| latest print Q3 2015 (2015-11-06 to 2015-12-31) | 9 | +41.3% | +33.0% to +53.3% | 9 | 9 | +26.8% | 0 |

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-01-29) | 4 | +86.2% | +68.9% to +87.2% | 4 | 4 | +56.2% | 0 |
| class RICH, legacy tier WATCHLIST (2016-02-05 to 2016-02-19) | 2 | +78.4% | +75.2% to +78.4% | 2 | 2 | +68.0% | 0 |
| class FAIR, legacy tier WATCHLIST (2016-02-12 to 2016-02-12) | 1 | +84.4% | +84.4% to +84.4% | 1 | 1 | +78.1% | 0 |
| class CHEAP, legacy tier BUY (2016-02-23 to 2016-12-30) | 45 | +37.0% | -19.9% to +78.0% | 30 | 25 | +39.7% | 30 |
| FY15E $3.2 (last full year, FY14) (2016-01-08 to 2016-02-19) | 7 | +84.4% | +68.9% to +87.2% | 7 | 7 | +56.3% | 0 |
| FY16E $12.17 (last full year, FY15) (2016-02-23 to 2016-12-30) | 45 | +37.0% | -19.9% to +78.0% | 30 | 25 | +39.7% | 30 |
| latest print Q3 2015 (2016-01-08 to 2016-02-19) | 7 | +84.4% | +68.9% to +87.2% | 7 | 7 | +56.3% | 0 |
| latest print Q4 2015 (2016-02-23 to 2016-05-06) | 11 | +50.7% | +40.2% to +78.0% | 11 | 11 | +49.0% | 11 |
| latest print Q1 2016 (2016-05-10 to 2016-08-05) | 13 | +38.9% | +33.5% to +45.2% | 13 | 12 | +43.0% | 13 |
| latest print Q2 2016 (2016-08-09 to 2016-11-04) | 13 | +31.9% | +14.3% to +38.3% | 6 | 2 | +32.1% | 6 |
| latest print Q3 2016 (2016-11-08 to 2016-12-30) | 8 | -4.5% | -19.9% to +16.5% | 0 | 0 | +1.8% | 0 |

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2017-01-06 to 2017-09-29) | 28 | -6.4% | -15.9% to +5.2% | 0 | 0 | -8.7% | 0 |
| class FAIR, legacy tier BUY (2017-02-22 to 2017-12-29) | 24 | -10.3% | -16.5% to +1.1% | 0 | 0 | -14.8% | 0 |
| FY16E $12.17 (last full year, FY15) (2017-01-06 to 2017-02-17) | 7 | -10.0% | -12.8% to -6.4% | 0 | 0 | -7.4% | 0 |
| FY17E $9.71 (last full year, FY16) (2017-02-22 to 2017-12-29) | 45 | -8.1% | -16.5% to +5.2% | 0 | 0 | -12.0% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-02-17) | 7 | -10.0% | -12.8% to -6.4% | 0 | 0 | -7.4% | 0 |
| latest print Q4 2016 (2017-02-22 to 2017-05-05) | 11 | -6.5% | -9.8% to +5.2% | 0 | 0 | -10.6% | 0 |
| latest print Q1 2017 (2017-05-09 to 2017-08-04) | 13 | -1.3% | -15.0% to +3.2% | 0 | 0 | -11.3% | 0 |
| latest print Q2 2017 (2017-08-08 to 2017-11-03) | 13 | -11.5% | -16.5% to -5.5% | 0 | 0 | -11.9% | 0 |
| latest print Q3 2017 (2017-11-07 to 2017-12-29) | 8 | -12.1% | -14.7% to -6.8% | 0 | 0 | -18.7% | 0 |

Three years on, none of the 51 dates of 2014 cleared the hurdle, 4 of the 53 of 2015, 8 of the 52 of 2016 and none of the 52 of 2017.

# PRU 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the range's 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "PRU 2018-2021"). The rules at the top of this file apply.
Tables: `python3 retro/generators/pru/findings_tables.py 2018,2019,2020,2021`.

## What happened

- **The call held on 70 of 209 dates: RICH 39 of 48, CHEAP 26 of 106, FAIR 5 of 55.**
- **CHEAP on the Tax Act year was wrong every time.** None of the 54 CHEAP dates from 2018-02-09 to 2019-02-15 held: -53% to +8% over two years, median -22%. All but two of them stood on FY17's $17.86.
- **CHEAP in the crash was right every time.** All 18 CHEAP dates of 2020, from 2020-02-28 to 2020-11-06, returned +60% to +194%, the most from $42.26 on 2020-03-20.
- **CHEAP in 2021 earned nothing.** The 34 dates returned -18% to +8%. None cleared the hurdle; 8 held because SPY did a little worse.
- **RICH held, but not because the share fell.** The 30 RICH dates of 2019 returned +3% to +34%. A RICH call holds when the return misses the hurdle and lags SPY, and SPY returned far more.
- **FAIR missed the recovery.** The 27 FAIR dates of June to December 2020 returned +39% to +79%. None held.
- The price landed in BASE on 143 dates, in BEAR on 42, in BULL on 24.

## Observations (hypotheses)

1. **Price to book sorted the returns a fourth time; the class did not.** Below 0.5 times equity 49 of 50 dates cleared the hurdle, at 0.5-0.6 9 of 38, at 0.6-0.7 1 of 31, at 0.7 and above none of 90. Among CHEAP dates the call
   held on 18 of 18 below 0.6, on 8 of 46 at 0.6-0.8 and on none of 42 above. The level that worked was lower than in 2014-2017 (0.8), so the order is the hypothesis, not a threshold.
2. **A CHEAP call on a year with a large one-off benefit was worthless.** FY17's $17.86 passes the exclusion test, and it is 1.6 times the year without the benefit. Excluding it at $11.25 would have moved only 9 tiers, all later. The company's adjusted
   $10.58 was the better anchor in this case, as in 2014-2017.
3. **CHEAP carried by BASE at +28% to +43% a year was worthless too.** All 34 CHEAP dates of 2021 rest on revenues against a pandemic quarter or on a pension transfer. No date with BASE at 10% or more cleared the hurdle (0 of 70), while 59 of 139 below 10% did.
4. **The gap to the EPP floor did not sort this range.** Among CHEAP dates below the floor 15 of 63 held, above it 11 of 43. In 2018 the price stood below a floor built on $17.86.
5. **A high signal score was no help.** Among CHEAP dates the call held on 11 of 50 with a proxy composite of 2.3 or more, and on 15 of 56 below. The earlier pattern (high scores before weak returns) is weaker here.
6. **Few independent observations.** The 209 weeks hold about three episodes: the slide of 2018, the crash and recovery of 2020, and the plateau of 2021. Every two-year window that opened between April 2018 and early 2020 holds the crash.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2018-01-05 to 2018-02-02) | 2 | -14.3% | -15.9% to -14.3% | 0 | 0 | -19.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2018-01-12 to 2018-01-26) | 3 | -17.8% | -19.8% to -15.7% | 0 | 0 | -24.4% | 3 |
| class CHEAP, legacy tier BUY (2018-02-09 to 2018-12-28) | 47 | -25.4% | -53.3% to +7.8% | 0 | 0 | -17.8% | 0 |
| FY17E $9.71 (last full year, FY16) (2018-01-05 to 2018-02-16) | 7 | -15.7% | -19.8% to -3.6% | 0 | 0 | -20.4% | 3 |
| FY18E $17.86 (last full year, FY17) (2018-02-21 to 2018-12-28) | 45 | -26.4% | -53.3% to +7.8% | 0 | 0 | -18.0% | 0 |
| latest print Q3 2017 (2018-01-05 to 2018-02-16) | 7 | -15.7% | -19.8% to -3.6% | 0 | 0 | -20.4% | 3 |
| latest print Q4 2017 (2018-02-21 to 2018-05-04) | 11 | -40.1% | -53.3% to -7.6% | 0 | 0 | -14.4% | 0 |
| latest print Q1 2018 (2018-05-08 to 2018-08-03) | 13 | -27.1% | -36.6% to -17.7% | 0 | 0 | -17.0% | 0 |
| latest print Q2 2018 (2018-08-07 to 2018-11-02) | 13 | -21.9% | -30.3% to -17.2% | 0 | 0 | -24.8% | 0 |
| latest print Q3 2018 (2018-11-09 to 2018-12-28) | 8 | +2.9% | -14.8% to +7.8% | 0 | 0 | -18.5% | 0 |

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-02-15) | 7 | -1.8% | -6.1% to +1.6% | 0 | 0 | -26.0% | 0 |
| class FAIR, legacy tier WATCHLIST (2019-02-20 to 2019-09-06) | 11 | +10.5% | -2.5% to +43.3% | 4 | 0 | -22.9% | 0 |
| class FAIR, legacy tier AVOID (2019-04-05 to 2019-08-06) | 4 | +25.2% | +2.6% to +31.6% | 0 | 0 | -15.8% | 0 |
| class RICH, legacy tier AVOID (2019-04-18 to 2019-12-27) | 30 | +20.9% | +3.1% to +33.7% | 3 | 0 | +0.1% | 27 |
| FY18E $17.86 (last full year, FY17) (2019-01-04 to 2019-02-15) | 7 | -1.8% | -6.1% to +1.6% | 0 | 0 | -26.0% | 0 |
| FY19E $9.5 (last full year, FY18) (2019-02-20 to 2019-12-27) | 45 | +17.9% | -2.5% to +43.3% | 7 | 0 | -15.8% | 27 |
| latest print Q3 2018 (2019-01-04 to 2019-02-15) | 7 | -1.8% | -6.1% to +1.6% | 0 | 0 | -26.0% | 0 |
| latest print Q4 2018 (2019-02-20 to 2019-05-03) | 11 | +3.5% | -2.5% to +10.5% | 0 | 0 | -28.8% | 3 |
| latest print Q1 2019 (2019-05-07 to 2019-08-02) | 13 | +13.5% | +3.4% to +25.2% | 0 | 0 | -19.8% | 11 |
| latest print Q2 2019 (2019-08-06 to 2019-11-01) | 13 | +33.0% | +20.9% to +43.3% | 7 | 0 | +2.8% | 5 |
| latest print Q3 2019 (2019-11-07 to 2019-12-27) | 8 | +23.7% | +17.0% to +30.4% | 0 | 0 | +4.6% | 8 |

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-02-19) | 8 | +30.9% | +26.6% to +35.5% | 3 | 1 | +8.9% | 5 |
| class CHEAP, legacy tier WATCHLIST (2020-02-28 to 2020-02-28) | 1 | +60.1% | +60.1% to +60.1% | 1 | 1 | +39.0% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2020-03-06 to 2020-11-06) | 9 | +83.5% | +65.5% to +114.3% | 9 | 9 | +81.7% | 9 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-05-22) | 8 | +124.0% | +89.6% to +194.2% | 8 | 8 | +99.9% | 8 |
| class FAIR, legacy tier ACCUMULATE (2020-06-05 to 2020-10-30) | 16 | +58.3% | +47.9% to +79.0% | 16 | 16 | +63.8% | 0 |
| class FAIR, legacy tier WATCHLIST (2020-08-14 to 2020-12-31) | 11 | +49.5% | +39.4% to +63.4% | 11 | 11 | +36.6% | 0 |
| FY19E $9.5 (last full year, FY18) (2020-01-03 to 2020-02-14) | 7 | +30.8% | +26.6% to +35.5% | 2 | 0 | +8.9% | 5 |
| FY20E $10.11 (last full year, FY19) (2020-02-19 to 2020-12-31) | 46 | +63.4% | +32.3% to +194.2% | 46 | 46 | +64.8% | 18 |
| latest print Q3 2019 (2020-01-03 to 2020-02-14) | 7 | +30.8% | +26.6% to +35.5% | 2 | 0 | +8.9% | 5 |
| latest print Q4 2019 (2020-02-19 to 2020-05-08) | 12 | +117.6% | +32.3% to +194.2% | 12 | 12 | +90.4% | 11 |
| latest print Q1 2020 (2020-05-12 to 2020-07-31) | 12 | +74.3% | +58.3% to +101.4% | 12 | 12 | +77.6% | 6 |
| latest print Q2 2020 (2020-08-07 to 2020-10-30) | 13 | +56.5% | +47.9% to +79.0% | 13 | 13 | +56.8% | 0 |
| latest print Q3 2020 (2020-11-06 to 2020-12-31) | 9 | +44.0% | +39.4% to +80.0% | 9 | 9 | +36.0% | 1 |

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2021-01-08 to 2021-04-01) | 10 | +30.8% | -5.3% to +44.2% | 4 | 7 | +25.2% | 4 |
| class RICH, legacy tier AVOID (2021-01-15 to 2021-04-30) | 7 | -1.6% | -3.8% to +32.0% | 0 | 3 | +4.9% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2021-05-07 to 2021-10-29) | 25 | -3.0% | -17.9% to +5.6% | 0 | 2 | -10.3% | 2 |
| class FAIR, legacy tier ACCUMULATE (2021-10-22 to 2021-10-22) | 1 | -12.1% | -12.1% to -12.1% | 0 | 0 | -17.7% | 1 |
| class CHEAP, legacy tier BUY (2021-11-05 to 2021-12-31) | 9 | +3.4% | -8.1% to +7.9% | 0 | 6 | -13.8% | 6 |
| FY20E $10.11 (last full year, FY19) (2021-01-08 to 2021-02-19) | 7 | +36.8% | +30.8% to +44.2% | 4 | 7 | +27.0% | 0 |
| FY21E $10.11 (last full year, FY19) (2021-02-23 to 2021-12-31) | 45 | -1.6% | -17.9% to +26.5% | 0 | 11 | -10.2% | 17 |
| latest print Q3 2020 (2021-01-08 to 2021-02-19) | 7 | +36.8% | +30.8% to +44.2% | 4 | 7 | +27.0% | 0 |
| latest print Q4 2020 (2021-02-23 to 2021-04-30) | 10 | -1.6% | -5.3% to +26.5% | 0 | 3 | +8.4% | 8 |
| latest print Q1 2021 (2021-05-07 to 2021-07-30) | 13 | -10.4% | -17.9% to +5.6% | 0 | 0 | -8.7% | 0 |
| latest print Q2 2021 (2021-08-06 to 2021-10-29) | 13 | -1.9% | -12.1% to +5.1% | 0 | 2 | -11.7% | 3 |
| latest print Q3 2021 (2021-11-05 to 2021-12-31) | 9 | +3.4% | -8.1% to +7.9% | 0 | 6 | -13.8% | 6 |
Three years on, none of the 52 dates of 2018 cleared the hurdle, none of the 52 of 2019, 36 of the 53 of 2020 and 1 of the 52 of 2021.

# PRU 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the range's 259 models were built, validated, firewalled, committed and pushed (retro/README.md, "PRU 2022-2026"). The rules at the top of this file apply.
Tables: `python3 retro/generators/pru/findings_tables.py 2022,2023,2024,2025,2026`. Prices run to 2026-12-24. 155 dates have a two-year result (to 2024-12-20), 52 more only a one-year one.

## What happened

- **The call held on 63 of 155 dates: RICH 36 of 36, CHEAP 26 of 108, FAIR 1 of 11.**
- **CHEAP made money and still failed.** The 108 dates returned -1% to +59% over two years, median +25%. That is below the 15%-a-year hurdle (+32%) and a median 17 points behind SPY. Five dates beat SPY, four of them in March and April 2023.
- **All 26 CHEAP dates that held lie between 2022-06-17 and 2023-06-30,** at $78-100. The 17 dates on FY21's figure before that window and the 33 after it all missed.
- **RICH held because SPY ran away.** The 36 dates of February to October 2024 returned -11% to +24%, and every one trailed SPY by more than 18 points.
- **BUY carried by +136% growth was worthless so far.** The eight scored FAIR dates of November and December 2024 returned -3% to +7%. The seven later ones returned -4% to +8% in one year.
- **RICH in 2025 is mixed on its one-year view:** 45 dates, median +11%; 16 of them cleared 15% and 16 beat SPY. No verdict yet.
- The price landed in BASE on 100 dates, in BEAR on 34, in BULL on 21.

## Observations (hypotheses)

1. **Price to book as the filings print it stopped sorting the returns.** The four earlier ranges found that order. Here the dates at 0.6-0.8 times equity (early 2022) cleared the hurdle 1 time in 18, and those above 1.5 times 4 in 52. Book value fell from $161 to $44 a share on
   interest rate marks, then came back to $77-85 with the new accounting. The ratio measured the marks, not the price.
2. **Price to book without accumulated other comprehensive income still sorted them.** Below 0.9 times 15 of 19 dates cleared the hurdle, at 0.9-1.0 10 of 36, at 1.0 and above none of 100. This version was chosen after seeing that the first one failed, so it carries more
   hindsight than the earlier ones and needs a test on another insurer.
3. **CHEAP on a record year is a weak call.** It held on 26 of 108 dates here, on none of the Tax Act year's 54 and on 50 of 105 in 2008-2009. The multiple is low because the year was high.
4. **The low point of a banking scare was the best entry again.** $77.58 on 2023-03-24 returned +59%, the most of the range.
5. **BASE at 10% or more was a bad sign again.** 9 of 76 such dates cleared the hurdle, against 16 of 79 below 10%.
6. **Below the EPP floor was necessary, not sufficient.** All 25 dates that cleared the hurdle stood below it, out of 102; none of the 53 above it did.
7. **Few independent observations.** The 155 weeks hold about three episodes: the fall of 2022 to March 2023, the recovery to early 2024 and the plateau since.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-12-30) | 48 | +28.8% | -0.6% to +52.9% | 13 | 0 | +6.0% | 13 |
| class FAIR, legacy tier ACCUMULATE (2022-01-14 to 2022-02-11) | 3 | -3.7% | -4.5% to -3.7% | 0 | 0 | -21.7% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2022-01-28 to 2022-01-28) | 1 | +5.3% | +5.3% to +5.3% | 0 | 0 | -15.9% | 0 |
| FY21E $10.11 (last full year, FY19) (2022-01-07 to 2022-02-11) | 6 | -0.6% | -4.5% to +5.3% | 0 | 0 | -19.4% | 1 |
| FY22E $19.51 (last full year, FY21) (2022-02-18 to 2022-12-30) | 46 | +28.9% | +2.0% to +52.9% | 13 | 0 | +6.1% | 13 |
| latest print Q3 2021 (2022-01-07 to 2022-02-11) | 6 | -0.6% | -4.5% to +5.3% | 0 | 0 | -19.4% | 1 |
| latest print Q4 2021 (2022-02-18 to 2022-04-29) | 11 | +6.6% | +2.0% to +14.5% | 0 | 0 | -17.6% | 0 |
| latest print Q1 2022 (2022-05-06 to 2022-07-29) | 13 | +30.9% | +17.3% to +46.8% | 5 | 0 | +5.6% | 5 |
| latest print Q2 2022 (2022-08-05 to 2022-10-28) | 13 | +38.0% | +12.2% to +52.9% | 7 | 0 | +13.1% | 7 |
| latest print Q3 2022 (2022-11-04 to 2022-12-30) | 9 | +28.9% | +22.6% to +33.7% | 1 | 0 | +7.1% | 1 |

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-29) | 52 | +26.1% | +16.2% to +59.2% | 12 | 5 | +19.2% | 13 |
| FY22E $19.51 (last full year, FY21) (2023-01-06 to 2023-02-10) | 6 | +26.7% | +18.7% to +31.0% | 0 | 0 | +15.5% | 0 |
| FY23E $19.51 (last full year, FY21) (2023-02-17 to 2023-04-06) | 8 | +31.8% | +18.7% to +59.2% | 3 | 4 | +41.2% | 4 |
| FY23E $22.4 (last full year, FY21) (2023-04-14 to 2023-12-29) | 38 | +25.0% | +16.2% to +49.0% | 9 | 1 | +20.3% | 9 |
| latest print Q3 2022 (2023-01-06 to 2023-02-10) | 6 | +26.7% | +18.7% to +31.0% | 0 | 0 | +15.5% | 0 |
| latest print Q4 2022 (2023-02-17 to 2023-04-28) | 11 | +30.6% | +18.7% to +59.2% | 3 | 4 | +36.7% | 4 |
| latest print Q1 2023 (2023-05-05 to 2023-07-28) | 13 | +37.3% | +18.6% to +49.0% | 9 | 1 | +36.6% | 9 |
| latest print Q2 2023 (2023-08-04 to 2023-10-27) | 13 | +22.3% | +16.2% to +27.6% | 0 | 0 | +18.3% | 0 |
| latest print Q3 2023 (2023-11-03 to 2023-12-29) | 9 | +21.6% | +19.1% to +27.7% | 0 | 0 | +10.6% | 0 |

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-02-16) | 7 | +18.2% | +6.2% to +24.3% | 0 | 0 | +3.0% | 0 |
| class RICH, legacy tier AVOID (2024-02-22 to 2024-10-25) | 36 | +1.6% | -11.4% to +23.6% | 0 | 0 | -10.5% | 36 |
| class FAIR, legacy tier BUY (2024-11-01 to 2024-12-20) | 8 | +2.9% | -2.9% to +6.8% | 0 | 0 | -10.2% | 0 |
| FY23E $22.4 (last full year, FY21) (2024-01-05 to 2024-02-16) | 7 | +18.2% | +6.2% to +24.3% | 0 | 0 | +3.0% | 0 |
| FY24E $6.74 (last full year, FY23) (2024-02-22 to 2024-12-20) | 44 | +1.6% | -11.4% to +23.6% | 0 | 0 | -10.5% | 36 |
| latest print Q3 2023 (2024-01-05 to 2024-02-16) | 7 | +18.2% | +6.2% to +24.3% | 0 | 0 | +3.0% | 0 |
| latest print Q4 2023 (2024-02-22 to 2024-04-26) | 10 | -3.0% | -11.4% to +5.4% | 0 | 0 | -5.2% | 10 |
| latest print Q1 2024 (2024-05-03 to 2024-08-02) | 14 | +1.6% | -7.4% to +20.5% | 0 | 0 | -11.4% | 14 |
| latest print Q2 2024 (2024-08-06 to 2024-10-25) | 12 | +7.9% | -0.5% to +23.6% | 0 | 0 | -10.7% | 12 |
| latest print Q3 2024 (2024-11-01 to 2024-12-20) | 8 | +2.9% | -2.9% to +6.8% | 0 | 0 | -10.2% | 0 |

## 1-year returns where no 2-year horizon has elapsed (52 dates, 2024-12-27 to 2025-12-19)

| Group | Dates | Median 1-yr total return | Range | Cleared 15% hurdle | Beat SPY |
|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2024-12-27 to 2025-02-07) | 7 | -1.6% | -4.1% to +7.8% | 0 | 0 |
| class RICH, legacy tier AVOID (2025-02-14 to 2025-12-19) | 45 | +10.7% | -10.7% to +26.7% | 16 | 16 |
| FY24E $6.74 (last full year, FY23) (2024-12-27 to 2025-02-07) | 7 | -1.6% | -4.1% to +7.8% | 0 | 0 |
| FY25E $7.5 (last full year, FY24) (2025-02-14 to 2025-12-19) | 45 | +10.7% | -10.7% to +26.7% | 16 | 16 |
| latest print Q3 2024 (2024-12-27 to 2025-02-07) | 7 | -1.6% | -4.1% to +7.8% | 0 | 0 |
| latest print Q4 2024 (2025-02-14 to 2025-04-25) | 11 | -3.1% | -10.7% to +7.7% | 0 | 0 |
| latest print Q1 2025 (2025-05-02 to 2025-07-25) | 13 | +6.2% | +0.0% to +20.6% | 2 | 2 |
| latest print Q2 2025 (2025-08-01 to 2025-10-24) | 13 | +19.7% | +13.6% to +26.7% | 10 | 8 |
| latest print Q3 2025 (2025-10-31 to 2025-12-19) | 8 | +17.3% | -4.6% to +20.5% | 4 | 6 |

Three years on, none of the 52 dates of 2022 cleared the hurdle and none of the 51 of 2023 that have a three-year result.

# PRU 2008-2026: across all years (HINDSIGHT)

**Everything below is hindsight,** drawn from the outcomes of all five ranges. It is a set of hypotheses for the live model, never an input. Tables: `python3 retro/tools/all_years_summary.py PRU --tables`; `--check` proves them against the archive.
990 dates, 2008-01-04 to 2026-12-18; 886 have a two-year result (to 2024-12-20).

## What the series says

- **The CHEAP label added nothing.** It was right on 39% of its 556 dates, and CHEAP on every one of the 886 dates would also have been right on 39%.
- **RICH did a little better than chance,** 68% against 61%. It lost all of 2015 (0 of 43) on FY2012's $1.01 and FY2014's $3.20.
- **FAIR was the worst label:** 14% against 34%. It missed the recoveries of 2015 and 2020.
- **The share trailed the index.** The median two-year return is +18% and 12 points behind SPY. 34% of the dates beat it, most of them bought in 2008-2009, 2012, 2015-2016 and 2020.
- **CHEAP depended on which year was the anchor.** On the highest EPS of the history it beat SPY on 22% of 366 dates, on a lower one on 57% of 190. A low multiple of a record year was a warning more often than an offer.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 556 | 217 (39%) | 39% | +18.7% | -10.1 | 34% |
| FAIR | 111 | 16 (14%) | 34% | +34.1% | -5.8 | 49% |
| RICH | 219 | 150 (68%) | 61% | +10.6% | -17.7 | 29% |
| All | 886 | 383 (43%) |  | +17.6% | -11.6 | 34% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 16.30-91.36 | 53/0/0 | -17.9% | -5.0 | 12 | 19 of 53 |
| 2009 | 11.38-52.69 | 52/0/0 | +56.9% | +10.8 | 30 | 31 of 52 |
| 2010 | 48.14-65.82 | 52/0/0 | +3.0% | -22.2 | 0 | 0 of 52 |
| 2011 | 43.93-67.02 | 52/0/0 | +28.8% | -2.9 | 25 | 25 of 52 |
| 2012 | 44.74-63.71 | 52/0/0 | +70.2% | +23.2 | 52 | 52 of 52 |
| 2013 | 54.64-92.22 | 8/10/35 | +22.3% | -9.6 | 21 | 50 of 53 |
| 2014 | 77.61-93.16 | 0/0/51 | -6.7% | -19.6 | 0 | 43 of 51 |
| 2015 | 75.40-90.72 | 0/10/43 | +37.8% | +13.1 | 40 | 0 of 53 |
| 2016 | 61.64-106.20 | 45/1/6 | +38.6% | +3.5 | 37 | 30 of 52 |
| 2017 | 98.91-117.15 | 28/24/0 | -8.1% | -29.9 | 0 | 0 of 52 |
| 2018 | 78.45-126.02 | 47/2/3 | -23.5% | -45.0 | 0 | 3 of 52 |
| 2019 | 79.13-103.89 | 7/15/30 | +15.5% | -34.4 | 7 | 27 of 52 |
| 2020 | 42.26-97.10 | 18/27/8 | +59.5% | +38.3 | 48 | 23 of 53 |
| 2021 | 78.28-113.99 | 34/11/7 | -1.0% | -2.9 | 4 | 17 of 52 |
| 2022 | 85.78-120.86 | 49/3/0 | +26.6% | -12.8 | 13 | 14 of 52 |
| 2023 | 77.58-103.86 | 52/0/0 | +25.6% | -24.0 | 12 | 13 of 52 |
| 2024 | 103.21-129.41 | 7/8/36 | +2.8% | -33.1 | 0 | 36 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 561 | +19.4% | -11.2 | 35% |
| tier ACCUMULATE | 71 | +2.5% | -3.1 | 38% |
| tier WATCHLIST | 36 | +39.8% | +26.1 | 61% |
| tier AVOID | 218 | +10.9% | -17.9 | 28% |
| price below the EPP floor | 456 | +26.1% | -8.8 | 38% |
| price above the EPP floor | 430 | +5.2% | -16.4 | 31% |
| CHEAP on the highest EPS of the history | 366 | +15.1% | -15.6 | 22% |
| CHEAP on a lower EPS | 190 | +40.4% | +2.9 | 57% |
| label holds in every robustness variant | 632 | +19.4% | -11.1 | 35% |
| label changes in some variant | 254 | +7.2% | -15.5 | 33% |

## What ranked the returns

Rank correlation with the two-year return, over all 886 dates and within each year of entry (`all_years_summary.py PRU`):

- **The entry price, the P/E percentile and the gap to the EPP floor had the right sign in all 17 years** (-0.55, -0.27 and -0.31 overall). Within a year the anchor changes only once, so the three are largely one signal: the lower price of the year was the better one.
- **Ratio B** had it in 14 of 17 years (-0.12 overall).
- **The adjusted gap** had it in 9 of 17 (+0.12), and **the proxy composite** in 4 of 17 (-0.05). The quarterly signals did not help; more often they pointed the wrong way.

## Hypotheses to test on other insurers

1. **Rank by price to book without accumulated other comprehensive income.** Below 0.9 times it, 91 of 96 dates cleared the 15%-a-year hurdle over two years; at 0.9-1.0, 41 of 96; at 1.0 and above, 84 of 467. The ratio is in the models from 2012-05-08 only (659 dates), was chosen
   after the fact, and most of the 96 dates belong to 2012 and 2020. On 2026-12-18 it stands at 1.03.
2. **Distrust CHEAP on a record EPS year,** and look at the multiple of an average year as well.
3. **Distrust BASE when one quarter's revenues carry it.** Pension transfers and derivative marks moved it between -81% and +358% a year.
4. **Within a year, wait for the lower price.** The gap to the EPP floor marks it as well as anything here does.

**How much evidence this is.** Two-year windows of weekly dates overlap almost completely. The 886 dates hold about ten independent episodes in one share, and two crashes supply most of the high returns.
