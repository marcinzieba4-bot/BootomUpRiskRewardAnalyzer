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
