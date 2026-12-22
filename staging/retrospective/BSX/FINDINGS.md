# BSX retrospective findings (hindsight)

Patterns seen in `outcome.json` for the BSX weekly dates: 105 from 2008-01-04 to 2009-12-31, all Boston Scientific Corporation (NYSE:
BSX). They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (eeaf3c143b, 89e24bd8d5,
934d378182, 8b66c8abb8), on 2026-12-22. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json`
(`profile_drift`: today DURABLE, risk 1, "Boston Scientific: cardiology device leader ...") was first seen there, after every model had
been built, validated and committed. Every date has its 6-month, 1-, 2- and 3-year horizons. No dividend was paid. The 15%/yr hurdle is
+32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should miss the
hurdle and lag it. The tables come from `retro/generators/bsx/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -43.0% | -60.5% to +10.3% | 0 | 0 | -28.0% | 0 |
| FY07E $1.82 (2008-01-04 to 2008-02-01) | 5 | -22.7% | -31.9% to -20.3% | 0 | 0 | -21.9% | 0 |
| FY08E $1.82 (2008-02-06 to 2008-12-26) | 47 | -45.9% | -60.5% to +10.3% | 0 | 0 | -29.5% | 0 |
| latest print Q3 2007 (2008-01-04 to 2008-02-01) | 5 | -22.7% | -31.9% to -20.3% | 0 | 0 | -21.9% | 0 |
| latest print Q4 2007 (2008-02-06 to 2008-04-18) | 11 | -42.0% | -48.8% to -35.0% | 0 | 0 | -26.8% | 0 |
| latest print Q1 2008 (2008-04-23 to 2008-07-18) | 13 | -50.3% | -57.4% to -43.0% | 0 | 0 | -32.3% | 0 |
| latest print Q2 2008 (2008-07-23 to 2008-10-17) | 13 | -55.4% | -60.5% to -16.1% | 0 | 0 | -38.1% | 0 |
| latest print Q3 2008 (2008-10-23 to 2008-12-26) | 10 | -1.7% | -29.2% to +10.3% | 0 | 0 | -8.5% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -54.8% to -12.0%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-10-30) | 44 | -25.5% | -46.2% to +19.0% | 0 | 0 | -29.2% | 0 |
| class RICH, legacy tier BUY (2009-11-06 to 2009-12-31) | 8 | -38.0% | -42.2% to -28.6% | 0 | 0 | -20.8% | 8 |
| class FAIR, legacy tier BUY (2009-11-20 to 2009-11-20) | 1 | -33.0% | -33.0% to -33.0% | 0 | 0 | -16.1% | 0 |
| FY08E $1.82 (2009-01-02 to 2009-01-23) | 4 | -4.3% | -7.4% to -3.9% | 0 | 0 | -14.0% | 0 |
| FY09E $1.82 (2009-01-30 to 2009-04-17) | 12 | -12.1% | -25.7% to +19.0% | 0 | 0 | -20.3% | 0 |
| FY09E $0.515 (2009-04-22 to 2009-07-17) | 13 | -25.5% | -33.4% to -10.0% | 0 | 0 | -29.5% | 0 |
| FY09E $0.5 (2009-07-22 to 2009-10-16) | 13 | -43.2% | -46.2% to -29.0% | 0 | 0 | -37.2% | 0 |
| FY09E $0.455 (2009-10-21 to 2009-10-30) | 2 | -28.4% | -34.3% to -28.4% | 0 | 0 | -15.7% | 0 |
| FY09E $0.255 (2009-11-06 to 2009-12-31) | 9 | -38.0% | -42.2% to -28.6% | 0 | 0 | -20.8% | 8 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | -4.3% | -7.4% to -3.9% | 0 | 0 | -14.0% | 0 |
| latest print Q4 2008 (2009-01-30 to 2009-04-17) | 12 | -12.1% | -25.7% to +19.0% | 0 | 0 | -20.3% | 0 |
| latest print Q1 2009 (2009-04-22 to 2009-07-17) | 13 | -25.5% | -33.4% to -10.0% | 0 | 0 | -29.5% | 0 |
| latest print Q2 2009 (2009-07-22 to 2009-10-16) | 13 | -43.2% | -46.2% to -29.0% | 0 | 0 | -37.2% | 0 |
| latest print Q3 2009 (2009-10-21 to 2009-12-31) | 11 | -35.4% | -42.2% to -28.4% | 0 | 0 | -20.4% | 8 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -52.9% to -10.0%

## What the labels suggest (hypotheses only)

- **No CHEAP call held: 0 of 96.** Every CHEAP date (2008-01-04 to 2009-10-30) lost money over two years (-60.5% to +19.0%, median
  -43.0% in 2008 and -25.5% in 2009), none cleared the hurdle and none beat SPY; 96 of the 105 dates landed in the BEAR scenario band.
  The 2-year drawdowns ran -47% to -62%. The 8 RICH calls of November-December 2009 held (2-year returns -42.2% to -28.6%); the one FAIR
  date (2009-11-20) did not count as held.
- **The CHEAP calls rested on a stale anchor.** For 68 dates (2008-01-04 to 2009-04-17) the current-year EPS was FY05's $1.82 excluding
  net special charges, because 2006-2008 were GAAP losses and no fiscal-year guide was filed (the full-year guides were given on the
  calls). Against it the stock traded at 3.4-7.8x, the 0th-15th percentile of a 2002-2005 window with a 23-25x median: the rules read a
  multiple compressed to a fraction of its own history while the earnings the multiple was measured on were three years old and had not
  recurred (2009's filed GAAP guide was $0.515 a share). The 68 dates of this anchor returned a median of -35.6% over two years. A
  hypothesis for the live model: an EPS anchor that the rollover rule carries across several excluded loss years says little about
  the price; the window's median and the anchor then come from a business that no longer exists in that form (here, before the 2006
  Guidant acquisition and its debt and amortization).
- **The FY2009 GAAP guide midpoints did not rescue the calls.** From 2009-04-22 the guided $0.515, $0.50 and $0.455 put the stock at 16-23x,
  still under the 24-25x window median built on 2002-2005 multiples, so the class stayed CHEAP (28 dates, 2-year returns -46.2% to
  -10.0%). The window had no year of the post-Guidant company in it (2006-2008 were gaps), so the comparison was with the pre-Guidant
  business's own multiples.
- **The sensitivities measured before any outcome would not have changed this.** GAAP throughout (2002-2004 at GAAP, 2005 excluded) moves
  only the 9 late-2009 dates (RICH and FAIR to CHEAP); the adjusted-EPS reading (amortization as a one-off) moves 6 CHEAP dates of 2008 to
  FAIR and 9 late-2009 dates to CHEAP; the signals at BEAR move 6. Each would have left most of the 96 failed CHEAP calls in place. That
  is a hypothesis about the rules (a gap-ridden history and a pre-acquisition window), never a reason to change this batch's encoding.
- **The RICH calls came only from a guide cut.** The 8-K of 2009-11-06 cut the FY2009 GAAP guide to $0.23-0.28 (the DOJ agreement charge),
  and at 32-35x that midpoint the class turned RICH; the two-year returns (-42% to -29%) were similar to the CHEAP dates just before it.
  The class change was the charge, not a change in the business: the labels do not separate the late-2009 dates.


# BSX 2010-2013 findings (hindsight)

Patterns seen in `outcome.json` for the 209 BSX weekly dates from 2010-01-08 to 2013-12-31, all Boston Scientific Corporation (NYSE: BSX).
They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (c3b9d646c6, d42a3a3a8a,
895e426714), on 2026-12-22; the 2008-2009 findings above were first read after those commits. Every date has its 6-month, 1-, 2- and
3-year horizons. No dividend was paid. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`, as above. The tables
come from `retro/generators/bsx/findings_tables_1013.py 2010,2011,2012,2013`. Scenario landing at two years: BULL 77, BASE 70, BEAR 62.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2010-01-08 to 2010-02-05) | 5 | -33.6% | -41.5% to -26.6% | 0 | 0 | -27.2% | 5 |
| class CHEAP, legacy tier BUY (2010-02-12 to 2010-12-31) | 47 | -10.3% | -26.3% to +6.6% | 0 | 0 | -10.0% | 0 |
| FY09E $0.255 (2010-01-08 to 2010-02-05) | 5 | -33.6% | -41.5% to -26.6% | 0 | 0 | -27.2% | 5 |
| FY10E $0.43 (2010-02-12 to 2010-04-23) | 11 | -19.3% | -26.0% to -13.3% | 0 | 0 | -14.2% | 0 |
| FY10E $1.82 (2010-04-28 to 2010-12-31) | 36 | -8.7% | -26.3% to +6.6% | 0 | 0 | -3.9% | 0 |
| latest print Q3 2009 (2010-01-08 to 2010-02-05) | 5 | -33.6% | -41.5% to -26.6% | 0 | 0 | -27.2% | 5 |
| latest print Q4 2009 (2010-02-12 to 2010-04-23) | 11 | -19.3% | -26.0% to -13.3% | 0 | 0 | -14.2% | 0 |
| latest print Q1 2010 (2010-04-28 to 2010-07-16) | 12 | -5.5% | -13.0% to -1.1% | 0 | 0 | -2.9% | 0 |
| latest print Q2 2010 (2010-07-22 to 2010-10-15) | 13 | -1.9% | -9.3% to +6.6% | 0 | 0 | +1.6% | 0 |
| latest print Q3 2010 (2010-10-21 to 2010-12-31) | 11 | -22.7% | -26.3% to -14.0% | 0 | 0 | -17.0% | 0 |
3y (52 dates with one): 27 of 52 cleared, 24 beat SPY; range -32.0% to +124.2%
1y range -32.8 27.9 excess 2y -59.1 -25.9
drawdown -47.1 -35.2

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 37 | +77.1% | -17.9% to +128.9% | 22 | 22 | +17.6% | 22 |
| class RICH, legacy tier BUY (2011-04-21 to 2011-07-22) | 14 | +33.7% | +0.0% to +42.0% | 7 | 11 | -7.0% | 3 |
| class FAIR, legacy tier BUY (2011-07-29 to 2011-07-29) | 1 | +53.2% | +53.2% to +53.2% | 1 | 1 | -2.3% | 0 |
| FY10E $1.82 (2011-01-07 to 2011-01-28) | 4 | -6.4% | -17.9% to -1.9% | 0 | 0 | -19.9% | 0 |
| FY11E $0.605 (2011-02-03 to 2011-04-15) | 11 | +1.7% | -2.3% to +10.9% | 0 | 0 | -17.7% | 0 |
| FY11E $0.21 (2011-04-21 to 2011-07-22) | 14 | +33.7% | +0.0% to +42.0% | 7 | 11 | -7.0% | 3 |
| FY11E $0.26 (2011-07-29 to 2011-10-14) | 12 | +82.5% | +53.2% to +114.6% | 12 | 12 | +20.0% | 11 |
| FY11E $0.3 (2011-10-21 to 2011-12-30) | 11 | +119.5% | +99.3% to +128.9% | 11 | 11 | +65.9% | 11 |
| latest print Q3 2010 (2011-01-07 to 2011-01-28) | 4 | -6.4% | -17.9% to -1.9% | 0 | 0 | -19.9% | 0 |
| latest print Q4 2010 (2011-02-03 to 2011-04-15) | 11 | +1.7% | -2.3% to +10.9% | 0 | 0 | -17.7% | 0 |
| latest print Q1 2011 (2011-04-21 to 2011-07-22) | 14 | +33.7% | +0.0% to +42.0% | 7 | 11 | -7.0% | 3 |
| latest print Q2 2011 (2011-07-29 to 2011-10-14) | 12 | +82.5% | +53.2% to +114.6% | 12 | 12 | +20.0% | 11 |
| latest print Q3 2011 (2011-10-21 to 2011-12-30) | 11 | +119.5% | +99.3% to +128.9% | 11 | 11 | +65.9% | 11 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +67.7% to +152.4%
1y range -27.2 11.3 excess 2y -37.1 81.0
drawdown -36.2 -21.9

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +125.8% | +101.7% to +159.9% | 52 | 52 | +116.5% | 52 |
| FY11E $0.3 (2012-01-06 to 2012-01-27) | 4 | +132.6% | +122.8% to +134.1% | 4 | 4 | +77.7% | 4 |
| FY12E $0.315 (2012-02-03 to 2012-07-20) | 25 | +118.6% | +101.7% to +137.7% | 25 | 25 | +88.8% | 25 |
| FY12E $0.29 (2012-07-27 to 2012-12-28) | 23 | +129.3% | +107.1% to +159.9% | 23 | 23 | +128.1% | 23 |
| latest print Q3 2011 (2012-01-06 to 2012-01-27) | 4 | +132.6% | +122.8% to +134.1% | 4 | 4 | +77.7% | 4 |
| latest print Q4 2011 (2012-02-03 to 2012-04-13) | 11 | +118.3% | +109.3% to +130.3% | 11 | 11 | +76.7% | 11 |
| latest print Q1 2012 (2012-04-20 to 2012-07-20) | 14 | +125.0% | +101.7% to +137.7% | 14 | 14 | +109.7% | 14 |
| latest print Q2 2012 (2012-07-27 to 2012-10-12) | 12 | +122.6% | +107.1% to +151.1% | 12 | 12 | +125.5% | 12 |
| latest print Q3 2012 (2012-10-19 to 2012-12-28) | 11 | +132.3% | +117.8% to +159.9% | 11 | 11 | +130.5% | 11 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +139.6% to +262.7%
1y range 11.7 135.2 excess 2y 58.2 107.9
drawdown -21.9 -12.9

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2013-01-04 to 2013-01-04) | 1 | +123.3% | +123.3% to +123.3% | 1 | 1 | +117.6% | 1 |
| class RICH, legacy tier AVOID (2013-01-11 to 2013-12-31) | 52 | +85.5% | +39.0% to +153.1% | 52 | 52 | +54.8% | 0 |
| FY12E $0.29 (2013-01-04 to 2013-01-25) | 4 | +123.3% | +115.8% to +130.3% | 4 | 4 | +103.0% | 1 |
| FY13E $0.33 (2013-01-30 to 2013-04-19) | 12 | +125.4% | +91.2% to +153.1% | 12 | 12 | +77.7% | 0 |
| FY13E $0.29 (2013-04-26 to 2013-12-31) | 37 | +57.6% | +39.0% to +146.2% | 37 | 37 | +41.9% | 0 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +123.3% | +115.8% to +130.3% | 4 | 4 | +103.0% | 1 |
| latest print Q4 2012 (2013-01-30 to 2013-04-19) | 12 | +125.4% | +91.2% to +153.1% | 12 | 12 | +77.7% | 0 |
| latest print Q1 2013 (2013-04-26 to 2013-07-19) | 13 | +95.2% | +83.1% to +146.2% | 13 | 13 | +56.6% | 0 |
| latest print Q2 2013 (2013-07-26 to 2013-10-18) | 13 | +44.7% | +39.0% to +61.3% | 13 | 13 | +35.5% | 0 |
| latest print Q3 2013 (2013-10-25 to 2013-12-31) | 11 | +55.2% | +44.0% to +58.9% | 11 | 11 | +41.8% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +72.9% to +203.9%
1y range -7.4 106.1 excess 2y 18.0 114.6
drawdown -18.7 -18.7

## What the labels suggest (hypotheses only)

- **CHEAP held on 75 of 137 dates, RICH on 8 of 71.** The CHEAP calls failed through 2010 (47 dates, 0 held; median 2-year return
  -10.3%) and on the 15 dates of January to mid-April 2011, then held on all 75 CHEAP dates of 2011-08-05 to 2013-01-04 (each cleared the
  hurdle and beat SPY; 2012's 52 returned +102% to +160%); the one FAIR date between (2011-07-29, +53.2%) does not count as held. The RICH calls held only on the 5 dates of January 2010
  and 3 of the 14 of April-July 2011; the 52 RICH and AVOID dates of 2013 all cleared the hurdle and beat SPY (+39% to +153%).
- **The stale anchor failed again.** On the 40 dates where the FY2010 loss guides left FY05's $1.82 as current-year EPS (2010-04-28 to
  2011-01-28), the stock traded at 2.9-4.2x it and the class was CHEAP; the 36 of 2010 returned a median of -8.7% and none held. The
  2008-2009 hypothesis (an EPS anchor carried across excluded loss years says little about the price) is repeated here, not tested
  afresh: the same rule produced it.
- **The 2013 RICH calls rested on GAAP figures far below the company's adjusted ones.** FY11's GAAP $0.29 (kept by the summed one-off
  test; its adjusted figure was $0.67) and the FY2013 GAAP guides ($0.33, then loss ranges, so FY11's $0.29 stood) put the stock at 22-32x
  against a window median of about 23.5x built on the 2002-2005 multiples, so the class turned RICH as the price rose. Measured before any
  outcome, excluding FY2011 on its charges alone moved 52 classes of 2013 (49 RICH to CHEAP, 3 to FAIR) and the adjusted-EPS reading 39;
  in hindsight those readings would have held where the encoding used did not. A hypothesis for the live model: where GAAP EPS stays far
  under the company's adjusted EPS for years because of recurring amortization plus repeated impairments, a GAAP anchor and a window of
  pre-acquisition multiples can make a recovering stock look rich. It is never a reason to change this batch's encoding.
- **The turn came with the prints, not with the class.** The 2-year returns rise print by print through 2011 (Q4 2010 print +1.7%, Q1
  2011 +33.7%, Q2 2011 +82.5%, Q3 2011 +119.5%), while the next-quarter guides stayed negative (-7.6% to +3.7%) and the signals sat at BASE;
  the class followed the guide midpoints and the window, not the business's direction.
- **The signals at BEAR** (a sensitivity measured before any outcome: 48 CHEAP dates of 2011-2013 to RICH) would have turned most of the
  later CHEAP calls that held into RICH calls that failed: the frozen 1997-2006 thresholds left every signal at BASE on most dates, so
  the class rested on the multiple alone.

# BSX 2014-2017 findings (hindsight)

Patterns seen in `outcome.json` for the 209 BSX weekly dates from 2014-01-03 to 2017-12-29, all Boston Scientific Corporation (NYSE: BSX).
They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (0f5aecc5e9, d6444f4297,
a862f89107, cb0f3f1188), on 2026-12-22; the 2008-2013 findings above were first read after those commits. Every date has its 6-month,
1-, 2- and 3-year horizons. No dividend was paid. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`, as above.
The tables come from `retro/generators/bsx/findings_tables_1417.py 2014,2015,2016,2017`. Scenario landing at two years: XBULL 176, BULL 29,
BASE 4.

## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-12-26) | 52 | +72.3% | +25.1% to +102.0% | 46 | 52 | +44.5% | 0 |
| FY13E $0.29 (2014-01-03 to 2014-01-31) | 5 | +33.0% | +29.6% to +54.6% | 4 | 5 | +30.3% | 0 |
| FY14E $0.375 (2014-02-05 to 2014-04-25) | 12 | +39.4% | +25.1% to +51.1% | 7 | 12 | +33.5% | 0 |
| FY14E $0.385 (2014-04-30 to 2014-07-18) | 12 | +77.1% | +72.3% to +86.1% | 12 | 12 | +41.2% | 0 |
| FY14E $0.3 (2014-07-25 to 2014-10-17) | 13 | +93.7% | +80.8% to +102.0% | 13 | 13 | +59.2% | 0 |
| FY14E $0.23 (2014-10-23 to 2014-12-26) | 10 | +65.6% | +55.6% to +79.5% | 10 | 10 | +62.1% | 0 |
| latest print Q3 2013 (2014-01-03 to 2014-01-31) | 5 | +33.0% | +29.6% to +54.6% | 4 | 5 | +30.3% | 0 |
| latest print Q4 2013 (2014-02-05 to 2014-04-25) | 12 | +39.4% | +25.1% to +51.1% | 7 | 12 | +33.5% | 0 |
| latest print Q1 2014 (2014-04-30 to 2014-07-18) | 12 | +77.1% | +72.3% to +86.1% | 12 | 12 | +41.2% | 0 |
| latest print Q2 2014 (2014-07-25 to 2014-10-17) | 13 | +93.7% | +80.8% to +102.0% | 13 | 13 | +59.2% | 0 |
| latest print Q3 2014 (2014-10-23 to 2014-12-26) | 10 | +65.6% | +55.6% to +79.5% | 10 | 10 | +62.1% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +76.3% to +158.6%
1y range 7.0 50.1 excess 2y 15.7 89.2
drawdown -18.7 -15.2

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +54.8% | +33.8% to +77.0% | 53 | 51 | +40.8% | 0 |
| FY14E $0.23 (2015-01-02 to 2015-01-30) | 5 | +61.0% | +51.5% to +64.7% | 5 | 5 | +46.4% | 0 |
| FY15E $0.45 (2015-02-05 to 2015-04-24) | 12 | +46.8% | +33.8% to +68.9% | 12 | 12 | +31.8% | 0 |
| FY15E $0.35 (2015-04-29 to 2015-07-17) | 12 | +54.1% | +48.0% to +58.4% | 12 | 12 | +33.7% | 0 |
| FY15E $0.31 (2015-07-24 to 2015-10-23) | 14 | +70.8% | +53.1% to +77.0% | 14 | 14 | +48.4% | 0 |
| FY15E $0.035 (2015-10-29 to 2015-12-31) | 10 | +48.1% | +34.1% to +62.5% | 10 | 8 | +43.8% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-01-30) | 5 | +61.0% | +51.5% to +64.7% | 5 | 5 | +46.4% | 0 |
| latest print Q4 2014 (2015-02-05 to 2015-04-24) | 12 | +46.8% | +33.8% to +68.9% | 12 | 12 | +31.8% | 0 |
| latest print Q1 2015 (2015-04-29 to 2015-07-17) | 12 | +54.1% | +48.0% to +58.4% | 12 | 12 | +33.7% | 0 |
| latest print Q2 2015 (2015-07-24 to 2015-10-23) | 14 | +70.8% | +53.1% to +77.0% | 14 | 14 | +48.4% | 0 |
| latest print Q3 2015 (2015-10-29 to 2015-12-31) | 10 | +48.1% | +34.1% to +62.5% | 10 | 8 | +43.8% | 0 |
3y (53 dates with one): 51 of 53 cleared, 53 beat SPY; range +51.5% to +136.7%
1y range 0.6 49.4 excess 2y -1.0 53.8
drawdown -17.9 -17.9

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +52.5% | +33.9% to +85.1% | 52 | 49 | +38.8% | 0 |
| FY15E $0.035 (2016-01-08 to 2016-01-29) | 4 | +55.2% | +48.1% to +61.6% | 4 | 4 | +52.5% | 0 |
| FY16E $0.645 (2016-02-05 to 2016-04-22) | 12 | +54.1% | +41.6% to +60.5% | 12 | 12 | +51.6% | 0 |
| FY16E $0.665 (2016-04-28 to 2016-06-03) | 6 | +34.2% | +33.9% to +36.1% | 6 | 3 | +23.8% | 0 |
| FY16E $0.62 (2016-06-10 to 2016-07-22) | 7 | +41.2% | +38.8% to +46.6% | 7 | 7 | +20.3% | 0 |
| FY16E $0.325 (2016-07-29 to 2016-10-21) | 13 | +52.5% | +38.9% to +61.8% | 13 | 13 | +25.3% | 0 |
| FY16E $0.33 (2016-10-27 to 2016-12-30) | 10 | +70.5% | +50.5% to +85.1% | 10 | 10 | +47.7% | 0 |
| latest print Q3 2015 (2016-01-08 to 2016-01-29) | 4 | +55.2% | +48.1% to +61.6% | 4 | 4 | +52.5% | 0 |
| latest print Q4 2015 (2016-02-05 to 2016-04-22) | 12 | +54.1% | +41.6% to +60.5% | 12 | 12 | +51.6% | 0 |
| latest print Q1 2016 (2016-04-28 to 2016-07-22) | 13 | +38.8% | +33.9% to +46.6% | 13 | 10 | +22.9% | 0 |
| latest print Q2 2016 (2016-07-29 to 2016-10-21) | 13 | +52.5% | +38.9% to +61.8% | 13 | 13 | +25.3% | 0 |
| latest print Q3 2016 (2016-10-27 to 2016-12-30) | 10 | +70.5% | +50.5% to +85.1% | 10 | 10 | +47.7% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +60.9% to +140.6%
1y range 10.5 51.7 excess 2y -3.7 55.2
drawdown -18.7 -16.8

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +53.4% | +29.6% to +82.4% | 50 | 52 | +36.6% | 0 |
| FY16E $0.33 (2017-01-06 to 2017-01-27) | 4 | +56.9% | +49.3% to +57.7% | 4 | 4 | +37.4% | 0 |
| FY17E $0.885 (2017-02-03 to 2017-04-21) | 12 | +55.5% | +41.2% to +64.6% | 12 | 12 | +40.1% | 0 |
| FY17E $0.835 (2017-04-28 to 2017-07-21) | 13 | +45.7% | +39.2% to +55.1% | 13 | 13 | +34.2% | 0 |
| FY17E $0.72 (2017-07-28 to 2017-10-20) | 13 | +50.9% | +29.6% to +63.6% | 11 | 13 | +34.4% | 0 |
| FY17E $0.73 (2017-10-27 to 2017-12-29) | 10 | +65.4% | +42.8% to +82.4% | 10 | 10 | +51.1% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-01-27) | 4 | +56.9% | +49.3% to +57.7% | 4 | 4 | +37.4% | 0 |
| latest print Q4 2016 (2017-02-03 to 2017-04-21) | 12 | +55.5% | +41.2% to +64.6% | 12 | 12 | +40.1% | 0 |
| latest print Q1 2017 (2017-04-28 to 2017-07-21) | 13 | +45.7% | +39.2% to +55.1% | 13 | 13 | +34.2% | 0 |
| latest print Q2 2017 (2017-07-28 to 2017-10-20) | 13 | +50.9% | +29.6% to +63.6% | 11 | 13 | +34.4% | 0 |
| latest print Q3 2017 (2017-10-27 to 2017-12-29) | 10 | +65.4% | +42.8% to +82.4% | 10 | 10 | +51.1% | 0 |
3y (52 dates with one): 8 of 52 cleared, 28 beat SPY; range +16.0% to +104.7%
1y range 2.9 44.1 excess 2y 9.5 57.4
drawdown -18.7 -18.7

## What the labels suggest (hypotheses only)

- **RICH held on 0 of 209 dates.** Every date was RICH and AVOID; 201 cleared the 15%/yr hurdle over two years and 204 beat SPY (median
  2-year returns +72.3% in 2014, +54.8% in 2015, +52.5% in 2016, +53.4% in 2017), and the two-year price landed in the XBULL scenario's band on 176.
  The three-year returns from the 2017 dates were lower (8 of 52 cleared the hurdle), but the class is scored at two years.
- **The 2013 hypothesis repeats, now on every date.** The GAAP anchor (the guide midpoints, then FY11's $0.29 in the history) sat far
  under the company's adjusted EPS ($0.73 to $1.27), and the window held 2004-2005's multiples on the company's EPS excluding special
  charges and 2011's days; with BEAR at the 0% cap and, from 2016, BULL and XBULL at BASE's rate (one EPS year), the scenarios could not
  reach the prices that followed. It is the same rule producing the same pattern, not a fresh test.
- **The batch's deciding call would have helped only in 2017.** Measured before any outcome, keeping FY2016 at GAAP moved 48 classes of
  2017 (45 RICH to CHEAP, 3 to FAIR); every 2017 date cleared or nearly cleared the hurdle at two years (+29.6% to +82.4%), so those CHEAP
  calls would have held. The adjusted-EPS reading moved only 3 classes (February 2014): the window's own multiples, not the EPS basis
  alone, kept the class RICH. A hypothesis for the live model, not for this archive: an EPS history emptied by a decade of excluded loss
  and distorted years leaves no measurable growth rule and a window of stale multiples, and the class then says little.
- **The guide midpoints after litigation charges did not mark the tops.** The dates priced at 498-537x the Q3 2015 range's $0.035 returned
  +34% to +62% over two years, about what the dates around them did; the 2016 ranges after the mesh charges ($0.325, $0.33) the same.
- **The prints and the signals did not separate the dates.** Two-year returns ran +25% to +102% across every print and guide, while the
  class stayed RICH on all of them.

# BSX 2018-2021 findings (hindsight)

Patterns seen in `outcome.json` for the 209 BSX weekly dates from 2018-01-05 to 2021-12-31, all Boston Scientific Corporation (NYSE: BSX).
They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (e59f02d6a5, 985a6dd7a2,
63fcbdc458, fe203c413e), on 2026-12-22; the 2008-2017 findings above were first read after those commits. Every date has its 6-month,
1-, 2- and 3-year horizons. No dividend was paid on the common stock. The 15%/yr hurdle is +32.2% over two years. "Call held" is
`call_check_2y`, as above. The tables come from `retro/generators/bsx/findings_tables_1821.py 2018,2019,2020,2021`. Scenario landing at two
years: BULL 100, XBULL 54, BASE 51, BEAR 4.


## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +13.3% | -12.0% to +73.2% | 9 | 23 | +21.7% | 29 |
| FY17E $0.73 (2018-01-05 to 2018-01-26) | 4 | +66.3% | +52.0% to +73.2% | 4 | 4 | +47.7% | 0 |
| FY18E $0.955 (2018-02-02 to 2018-04-20) | 12 | +29.2% | -1.8% to +62.8% | 5 | 12 | +49.4% | 0 |
| FY18E $0.92 (2018-04-26 to 2018-07-20) | 13 | +18.5% | +3.3% to +26.1% | 0 | 7 | +25.8% | 6 |
| FY18E $1.01 (2018-07-26 to 2018-10-19) | 13 | +12.4% | -1.3% to +16.2% | 0 | 0 | +8.9% | 13 |
| FY18E $1.09 (2018-10-25 to 2018-12-28) | 10 | -1.0% | -12.0% to +6.1% | 0 | 0 | +6.8% | 10 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | +66.3% | +52.0% to +73.2% | 4 | 4 | +47.7% | 0 |
| latest print Q4 2017 (2018-02-02 to 2018-04-20) | 12 | +29.2% | -1.8% to +62.8% | 5 | 12 | +49.4% | 0 |
| latest print Q1 2018 (2018-04-26 to 2018-07-20) | 13 | +18.5% | +3.3% to +26.1% | 0 | 7 | +25.8% | 6 |
| latest print Q2 2018 (2018-07-26 to 2018-10-19) | 13 | +12.4% | -1.3% to +16.2% | 0 | 0 | +8.9% | 13 |
| latest print Q3 2018 (2018-10-25 to 2018-12-28) | 10 | -1.0% | -12.0% to +6.1% | 0 | 0 | +6.8% | 10 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +1.1% to +51.4%
1y range 3.4 52.2 excess 2y -54.1 51.4
drawdown -43.5 -18.7

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 33 | +0.8% | -12.9% to +10.6% | 0 | 0 | -7.6% | 33 |
| class RICH, legacy tier WATCHLIST (2019-02-07 to 2019-11-08) | 16 | +7.0% | +0.0% to +17.3% | 0 | 0 | -1.0% | 16 |
| class RICH, legacy tier ACCUMULATE (2019-04-18 to 2019-10-11) | 3 | +16.5% | +10.2% to +18.2% | 0 | 0 | +5.0% | 3 |
| FY18E $1.09 (2019-01-04 to 2019-02-01) | 5 | -1.8% | -5.2% to +3.1% | 0 | 0 | -1.5% | 5 |
| FY19E $1.16 (2019-02-07 to 2019-04-18) | 11 | +0.3% | -4.5% to +16.5% | 0 | 0 | -5.6% | 11 |
| FY19E $1.11 (2019-04-25 to 2019-07-19) | 13 | +5.2% | -2.4% to +18.2% | 0 | 0 | -5.4% | 13 |
| FY19E $0.96 (2019-07-25 to 2019-10-18) | 13 | +5.7% | +0.8% to +11.3% | 0 | 0 | -6.4% | 13 |
| FY19E $0.735 (2019-10-24 to 2019-12-27) | 10 | -2.7% | -12.9% to +10.6% | 0 | 0 | -3.7% | 10 |
| latest print Q3 2018 (2019-01-04 to 2019-02-01) | 5 | -1.8% | -5.2% to +3.1% | 0 | 0 | -1.5% | 5 |
| latest print Q4 2018 (2019-02-07 to 2019-04-18) | 11 | +0.3% | -4.5% to +16.5% | 0 | 0 | -5.6% | 11 |
| latest print Q1 2019 (2019-04-25 to 2019-07-19) | 13 | +5.2% | -2.4% to +18.2% | 0 | 0 | -5.4% | 13 |
| latest print Q2 2019 (2019-07-25 to 2019-10-18) | 13 | +5.7% | +0.8% to +11.3% | 0 | 0 | -6.4% | 13 |
| latest print Q3 2019 (2019-10-24 to 2019-12-27) | 10 | -2.7% | -12.9% to +10.6% | 0 | 0 | -3.7% | 10 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -12.9% to +27.6%
1y range -27.0 31.5 excess 2y -62.2 -28.8
drawdown -43.5 -43.5

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-03-06) | 10 | +1.0% | -7.1% to +18.1% | 0 | 0 | -0.5% | 10 |
| class RICH, legacy tier WATCHLIST (2020-03-13 to 2020-10-09) | 6 | +6.6% | -3.4% to +29.0% | 0 | 0 | +3.7% | 6 |
| class CHEAP, legacy tier BUY (2020-03-20 to 2020-03-20) | 1 | +62.3% | +62.3% to +62.3% | 1 | 0 | +56.9% | 1 |
| class RICH, legacy tier ACCUMULATE (2020-03-27 to 2020-11-13) | 19 | +7.0% | -1.6% to +42.1% | 1 | 0 | +10.7% | 18 |
| class FAIR, legacy tier BUY (2020-04-03 to 2020-04-03) | 1 | +44.3% | +44.3% to +44.3% | 1 | 0 | +37.8% | 0 |
| class RICH, legacy tier BUY (2020-05-15 to 2020-12-31) | 16 | +27.5% | +5.3% to +37.6% | 3 | 9 | +21.4% | 7 |
| FY19E $0.735 (2020-01-03 to 2020-01-31) | 5 | -1.3% | -7.1% to +2.1% | 0 | 0 | -5.4% | 5 |
| FY20E $0.975 (2020-02-06 to 2020-03-27) | 8 | +18.1% | -0.6% to +62.3% | 2 | 0 | +13.7% | 7 |
| FY20E $1.19 (2020-04-03 to 2020-12-31) | 40 | +9.1% | -3.4% to +44.3% | 4 | 9 | +15.2% | 30 |
| latest print Q3 2019 (2020-01-03 to 2020-01-31) | 5 | -1.3% | -7.1% to +2.1% | 0 | 0 | -5.4% | 5 |
| latest print Q4 2019 (2020-02-06 to 2020-04-24) | 12 | +19.0% | -0.6% to +62.3% | 3 | 0 | +16.9% | 10 |
| latest print Q1 2020 (2020-04-30 to 2020-07-24) | 13 | +7.4% | -1.6% to +14.2% | 0 | 0 | +16.9% | 13 |
| latest print Q2 2020 (2020-07-30 to 2020-10-23) | 13 | +5.1% | -3.4% to +9.3% | 0 | 0 | +7.9% | 13 |
| latest print Q3 2020 (2020-10-29 to 2020-12-31) | 10 | +29.2% | +12.0% to +37.6% | 3 | 9 | +20.9% | 1 |
3y (53 dates with one): 13 of 53 cleared, 19 beat SPY; range +0.9% to +79.3%
1y range -20.1 40.1 excess 2y -55.8 27.0
drawdown -43.5 -21.5

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2021-01-08 to 2021-01-29) | 4 | +28.1% | +23.2% to +29.5% | 0 | 4 | +15.5% | 0 |
| class RICH, legacy tier AVOID (2021-02-04 to 2021-10-01) | 24 | +20.5% | +12.9% to +29.7% | 0 | 24 | +8.5% | 0 |
| class RICH, legacy tier WATCHLIST (2021-05-14 to 2021-12-23) | 15 | +22.4% | +11.6% to +30.9% | 0 | 15 | +5.9% | 0 |
| class FAIR, legacy tier ACCUMULATE (2021-07-09 to 2021-12-31) | 5 | +36.6% | +20.0% to +44.2% | 4 | 5 | +24.7% | 0 |
| class FAIR, legacy tier BUY (2021-07-16 to 2021-07-23) | 2 | +26.0% | +20.5% to +26.0% | 0 | 2 | +9.8% | 1 |
| class RICH, legacy tier ACCUMULATE (2021-11-19 to 2021-12-10) | 2 | +33.5% | +32.4% to +33.5% | 2 | 2 | +23.3% | 0 |
| FY20E $1.19 (2021-01-08 to 2021-01-29) | 4 | +28.1% | +23.2% to +29.5% | 0 | 4 | +15.5% | 0 |
| FY21E $0.77 (2021-02-04 to 2021-04-23) | 12 | +25.1% | +19.6% to +29.7% | 0 | 12 | +9.4% | 0 |
| FY21E $0.845 (2021-04-29 to 2021-07-23) | 13 | +22.4% | +18.2% to +28.4% | 0 | 13 | +4.7% | 1 |
| FY21E $0.81 (2021-07-28 to 2021-10-22) | 13 | +15.1% | +11.6% to +21.2% | 0 | 13 | +7.9% | 0 |
| FY21E $0.84 (2021-10-28 to 2021-12-31) | 10 | +33.5% | +14.5% to +44.2% | 6 | 10 | +22.3% | 0 |
| latest print Q3 2020 (2021-01-08 to 2021-01-29) | 4 | +28.1% | +23.2% to +29.5% | 0 | 4 | +15.5% | 0 |
| latest print Q4 2020 (2021-02-04 to 2021-04-23) | 12 | +25.1% | +19.6% to +29.7% | 0 | 12 | +9.4% | 0 |
| latest print Q1 2021 (2021-04-29 to 2021-07-23) | 13 | +22.4% | +18.2% to +28.4% | 0 | 13 | +4.7% | 1 |
| latest print Q2 2021 (2021-07-28 to 2021-10-22) | 13 | +15.1% | +11.6% to +21.2% | 0 | 13 | +7.9% | 0 |
| latest print Q3 2021 (2021-10-28 to 2021-12-31) | 10 | +33.5% | +14.5% to +44.2% | 6 | 10 | +22.3% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +59.0% to +133.9%
1y range -16.3 23.5 excess 2y 6.8 42.3
drawdown -25.2 -25.2

## What the labels suggest (hypotheses only)

- **RICH held on 122 of 200 dates, by year: 29 of 52 in 2018, 52 of 52 in 2019, 41 of 51 in 2020, 0 of 45 in 2021.** The 2019 dates and
  most of 2020's returned -12.9% to +29% over two years through the 2020 collapse and lagged SPY on every date; the later 2018 dates
  (from 2018-04-26) the same. The 2021 RICH dates all beat SPY (+11.6% to +33.5%) without clearing the hurdle, so none counts as held.
- **The one CHEAP date held and the FAIR dates mostly did not.** 2020-03-20 (CHEAP at 27.9x FY20E's $0.975, BASE the withdrawn-to-be Q1
  2020 guide) returned +62.3%; 2020-04-03 (FAIR, 26.2x FY18's $1.19 after the withdrawal) +44.3%, more than 15 points ahead of SPY; of the
  7 FAIR dates of 2021, 1 held (the others beat SPY by more than 15 points).
- **The batch's two largest calls would not have helped.** Measured before any outcome, keeping FY2017 at GAAP ($0.08) moved 188 classes
  and keeping FY2019 at GAAP ($3.33) 53; scored now, the dates they move held 119 and 32 times as built and would have held 79 and 14
  times under the other reading (84 and 106 of 209 overall, against 124 as built). A label, not a reason to revisit the summed one-off
  reading.
- **The early-2018 dates were the series' 2014-2017 pattern again.** The 16 dates to 2018-04-20 (FY17E $0.73 and FY18E $0.955, 28-36x)
  returned -1.8% to +73.2% over two years, 9 cleared the hurdle and all 16 beat SPY, so none held; from the Q1 2018 print the returns fell
  and the RICH calls began to hold. The class did not change at that turn (RICH throughout).
- **The 2020 withdrawal and the COVID quarters did not mark a turn.** The dates priced on FY18's $1.19 with BASE at the latest quarter's
  growth (+2.0%, -23.9%, -1.8%) returned a median of +9.1%; the RICH calls held on 30 of the 40, and the stock rose through 2021 after
  them. The preliminary sales estimates and the withdrawal moved one class each (measured before any outcome).
- **2021 was 2014-2017 again in reverse:** the FY2021 GAAP guides ($0.77-0.85, after amortization and the year's acquisition and
  other charges) put the stock at 46-56x against a window median of 25-32x, and the stock beat SPY over two years on every date
  (three-year returns +59% to +134%, every date clearing the hurdle). The 2013 and 2014-2017 hypothesis (a GAAP anchor far under the
  company's adjusted EPS and a window of stale multiples make a recovering stock look rich) is the same rule producing the same pattern,
  not a fresh test.

# BSX 2022-2026 findings (hindsight)

Patterns seen in `outcome.json` for the 259 BSX weekly dates from 2022-01-07 to 2026-12-18, all Boston Scientific Corporation (NYSE: BSX).
They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (1fb6bb6943, 2619517d05 and
f857977f5e), on 2026-12-22; the 2008-2021 findings above were first read after those commits. The 155 dates to 2024-12-20 have their
2-year horizon (and the 2022-2023 ones their 3-year one); the 52 dates of 2024-12-27 to 2025-12-19 have only a 1-year horizon, the 26 of
2025-12-26 to 2026-06-18 only a 6-month one, and the last 26 none: their classes cannot be scored yet. No dividend was paid on the common
stock. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`, as above. The tables come from
`retro/generators/bsx/findings_tables_2226.py 2022,2023,2024,2025,2026`. Scenario landing at two years (155 dates): XBULL 92, BEAR 34,
BULL 17, BASE 12.


## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2022-01-07 to 2022-07-15) | 13 | +53.2% | +38.1% to +111.6% | 13 | 13 | +24.1% | 0 |
| class FAIR, legacy tier WATCHLIST (2022-01-14 to 2022-07-22) | 5 | +101.1% | +33.6% to +105.3% | 5 | 5 | +60.1% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2022-02-03 to 2022-03-25) | 4 | +54.7% | +51.1% to +54.7% | 4 | 4 | +25.3% | 4 |
| class CHEAP, legacy tier BUY (2022-03-11 to 2022-03-11) | 1 | +58.6% | +58.6% to +58.6% | 1 | 1 | +30.7% | 1 |
| class RICH, legacy tier AVOID (2022-04-28 to 2022-12-30) | 24 | +100.3% | +71.2% to +119.0% | 24 | 24 | +64.2% | 0 |
| class RICH, legacy tier WATCHLIST (2022-05-06 to 2022-06-03) | 5 | +83.6% | +77.6% to +92.1% | 5 | 5 | +45.7% | 0 |
| FY21E $0.84 (2022-01-07 to 2022-01-28) | 4 | +41.8% | +33.6% to +43.0% | 4 | 4 | +22.3% | 0 |
| FY22E $0.99 (2022-02-03 to 2022-04-22) | 12 | +53.4% | +48.6% to +58.6% | 12 | 12 | +24.7% | 5 |
| FY22E $0.83 (2022-04-28 to 2022-07-22) | 13 | +101.0% | +71.2% to +111.6% | 13 | 13 | +58.9% | 0 |
| FY22E $0.725 (2022-07-28 to 2022-10-21) | 13 | +100.3% | +78.2% to +119.0% | 13 | 13 | +59.7% | 0 |
| FY22E $0.6 (2022-10-27 to 2022-12-30) | 10 | +102.2% | +91.9% to +110.5% | 10 | 10 | +65.3% | 0 |
| latest print Q3 2021 (2022-01-07 to 2022-01-28) | 4 | +41.8% | +33.6% to +43.0% | 4 | 4 | +22.3% | 0 |
| latest print Q4 2021 (2022-02-03 to 2022-04-22) | 12 | +53.4% | +48.6% to +58.6% | 12 | 12 | +24.7% | 5 |
| latest print Q1 2022 (2022-04-28 to 2022-07-22) | 13 | +101.0% | +71.2% to +111.6% | 13 | 13 | +58.9% | 0 |
| latest print Q2 2022 (2022-07-28 to 2022-10-21) | 13 | +100.3% | +78.2% to +119.0% | 13 | 13 | +59.7% | 0 |
| latest print Q3 2022 (2022-10-27 to 2022-12-30) | 10 | +102.2% | +91.9% to +110.5% | 10 | 10 | +65.3% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +100.2% to +182.5%

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 37 | +96.7% | +65.2% to +122.8% | 37 | 37 | +78.9% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2023-02-02 to 2023-03-24) | 3 | +112.9% | +106.3% to +112.9% | 3 | 3 | +74.6% | 3 |
| class CHEAP, legacy tier BUY (2023-02-10 to 2023-03-10) | 5 | +122.1% | +102.5% to +128.0% | 5 | 5 | +73.9% | 5 |
| class FAIR, legacy tier ACCUMULATE (2023-03-31 to 2023-04-21) | 4 | +83.1% | +79.1% to +98.6% | 4 | 4 | +69.7% | 0 |
| class FAIR, legacy tier WATCHLIST (2023-10-27 to 2023-11-10) | 2 | +106.8% | +95.7% to +106.8% | 2 | 2 | +100.4% | 0 |
| class RICH, legacy tier WATCHLIST (2023-11-03 to 2023-11-03) | 1 | +87.7% | +87.7% to +87.7% | 1 | 1 | +89.5% | 0 |
| FY22E $0.6 (2023-01-06 to 2023-01-27) | 4 | +116.3% | +97.0% to +122.8% | 4 | 4 | +70.8% | 0 |
| FY23E $1.16 (2023-02-02 to 2023-04-21) | 12 | +112.9% | +79.1% to +128.0% | 12 | 12 | +72.4% | 8 |
| FY23E $0.975 (2023-04-27 to 2023-07-21) | 13 | +96.7% | +86.8% to +104.7% | 13 | 13 | +70.3% | 0 |
| FY23E $0.9 (2023-07-28 to 2023-10-20) | 13 | +100.7% | +81.0% to +110.5% | 13 | 13 | +86.7% | 0 |
| FY23E $1.02 (2023-10-27 to 2023-12-29) | 10 | +79.9% | +65.2% to +106.8% | 10 | 10 | +83.0% | 0 |
| latest print Q3 2022 (2023-01-06 to 2023-01-27) | 4 | +116.3% | +97.0% to +122.8% | 4 | 4 | +70.8% | 0 |
| latest print Q4 2022 (2023-02-02 to 2023-04-21) | 12 | +112.9% | +79.1% to +128.0% | 12 | 12 | +72.4% | 8 |
| latest print Q1 2023 (2023-04-27 to 2023-07-21) | 13 | +96.7% | +86.8% to +104.7% | 13 | 13 | +70.3% | 0 |
| latest print Q2 2023 (2023-07-28 to 2023-10-20) | 13 | +100.7% | +81.0% to +110.5% | 13 | 13 | +86.7% | 0 |
| latest print Q3 2023 (2023-10-27 to 2023-12-29) | 10 | +79.9% | +65.2% to +106.8% | 10 | 10 | +83.0% | 0 |
3y (50 dates with one): 9 of 52 cleared, 5 beat SPY; range -21.1% to +111.1%

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 34 | -42.6% | -53.4% to +64.2% | 4 | 3 | -4.4% | 30 |
| class FAIR, legacy tier WATCHLIST (2024-02-01 to 2024-05-24) | 17 | +1.0% | -29.4% to +44.3% | 1 | 0 | +40.3% | 1 |
| FY23E $1.02 (2024-01-05 to 2024-01-26) | 4 | +59.7% | +44.5% to +64.2% | 4 | 3 | +68.4% | 0 |
| FY24E $1.4 (2024-02-01 to 2024-04-19) | 12 | +5.5% | -9.2% to +44.3% | 1 | 0 | +46.7% | 1 |
| FY24E $1.46 (2024-04-25 to 2024-07-19) | 13 | -37.0% | -43.2% to -15.3% | 0 | 0 | +13.9% | 8 |
| FY24E $1.36 (2024-07-25 to 2024-10-18) | 13 | -42.7% | -50.9% to -33.8% | 0 | 0 | -10.0% | 13 |
| FY24E $1.29 (2024-10-24 to 2024-12-20) | 9 | -50.1% | -53.4% to -46.3% | 0 | 0 | -31.9% | 9 |
| latest print Q3 2023 (2024-01-05 to 2024-01-26) | 4 | +59.7% | +44.5% to +64.2% | 4 | 3 | +68.4% | 0 |
| latest print Q4 2023 (2024-02-01 to 2024-04-19) | 12 | +5.5% | -9.2% to +44.3% | 1 | 0 | +46.7% | 1 |
| latest print Q1 2024 (2024-04-25 to 2024-07-19) | 13 | -37.0% | -43.2% to -15.3% | 0 | 0 | +13.9% | 8 |
| latest print Q2 2024 (2024-07-25 to 2024-10-18) | 13 | -42.7% | -50.9% to -33.8% | 0 | 0 | -10.0% | 13 |
| latest print Q3 2024 (2024-10-24 to 2024-12-20) | 9 | -50.1% | -53.4% to -46.3% | 0 | 0 | -31.9% | 9 |
3y: none yet

## The dates with no 2-year horizon yet (2024-12-27 to 2026-12-18)

1-year total return (52 dates, 2024-12-27 to 2025-12-19):

| Group | Dates | Median 1-yr total return | Range | Beat SPY |
|---|---|---|---|---|
| RICH (2024-12-27 to 2025-07-18) | 14 | -52.4% | -58.5% to +6.0% | 0 |
| FAIR (2025-02-06 to 2025-09-12) | 16 | -49.8% | -58.3% to -26.0% | 0 |
| CHEAP (2025-03-07 to 2025-12-19) | 22 | -53.9% | -58.3% to -28.0% | 0 |
| FY24E $1.29 (2024-12-27 to 2025-01-31) | 6 | +2.9% | -10.7% to +6.0% | 0 |
| FY25E $1.9 (2025-02-06 to 2025-05-23) | 16 | -30.4% | -50.3% to -26.0% | 0 |
| FY25E $1.25 (2025-05-30 to 2025-07-18) | 8 | -55.3% | -58.5% to -52.4% | 0 |
| FY25E $1.91 (2025-07-24 to 2025-10-17) | 13 | -55.4% | -58.3% to -49.8% | 0 |
| FY25E $1.99 (2025-10-23 to 2025-12-19) | 9 | -55.5% | -58.3% to -52.5% | 0 |

6-month total return (26 dates, 2025-12-26 to 2026-06-18):

| Group | Dates | Median 6-month total return | Range | Beat SPY |
|---|---|---|---|---|
| CHEAP (2025-12-26 to 2026-06-18) | 26 | -32.2% | -54.0% to -0.6% | 1 |
| FY25E $1.99 (2025-12-26 to 2026-01-30) | 6 | -52.3% | -54.0% to -49.3% | 0 |
| FY26E $1.94 (2026-02-05 to 2026-06-18) | 20 | -30.8% | -39.3% to -0.6% | 1 |

No horizon yet: the 26 dates of 2026-06-26 to 2026-12-18, all CHEAP on FY25's $1.94 (FY26E).

## What the labels suggest (hypotheses only)

- **The 2022-2023 RICH calls failed and the CHEAP ones held.** All 67 RICH dates of 2022-2023 (at 47-78x the falling GAAP guide
  midpoints, the 43rd-100th percentile of a window holding only 2018's and 2021's days) returned +65% to +123% over two years and beat SPY;
  the 13 CHEAP dates (February-March 2022 and 2023, at 40-44x a fresh guide midpoint) returned +51% to +128%. The GAAP EPS anchor (the
  company's guides with amortization and its listed charges in) priced the stock at a high multiple while the business compounded: a
  hypothesis that GAAP EPS understated the earning power in these years, which the method's amortization reading (recurring) does not
  test. The adjusted-EPS sensitivity (88 classes, most FAIR and CHEAP to RICH) would not have helped.
- **The 2024 RICH calls held.** The 30 RICH dates of 2024-05-31 to 2024-12-20 (at 52-79x the FY2024 guide midpoints) all missed the
  hurdle and lagged SPY over two years (-34% to -53%); the four of January 2024 (FY23E $1.02) did not (+45% to +64%). The 17 FAIR dates of February-May 2024 ranged from
  -29% to +44%.
- **The 2025-2026 dates all fell, whatever the class.** The 1-year returns of every 2025 date are -26% to -58% (but for the six of
  January 2025, +3% median), RICH, FAIR and CHEAP alike, and the 6-month returns of the CHEAP dates of 2026 -1% to -54%: the decline the
  2026 releases and 8-Ks describe (the slowing growth guides, the cybersecurity incident of August 2026, the fourth-quarter 2026 decline
  guide) came after the classes were set. The CHEAP calls of 2026 rest on FY25's $1.94 (no GAAP guide for 2026) and on the window's
  2018-2025 multiples; whether they hold is not yet known.
- **FY2022's exclusion** (the batch's own largest call): kept at GAAP, it would have turned 43 RICH dates of 2023-03-31 to 2025-09-12 to
  FAIR and 18 more to CHEAP. Not a rule change: one range's labels, and the hypotheses above are never inputs.
