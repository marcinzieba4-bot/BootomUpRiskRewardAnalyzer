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
