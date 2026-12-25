# MET 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed (retro/README.md, "MET").
These are hypotheses for the live model, to be tested on other tickers and periods. None may feed `retro/facts/MET.json`, `retro/build_met.py`, the
engine or any rule of any ticker. Tables: `python3 retro/generators/met/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`;
"call held" is `call_check_2y`: CHEAP should clear the 15%/yr hurdle or beat SPY, FAIR should land within 15 points of SPY).

## What happened

- **The class did not discriminate.** 101 of 105 dates are CHEAP and all 105 are BUY. CHEAP held on 35 of the 101, with a median two-year return of -5.3%. FAIR held on none of 4.
- **Buying in 2008 before the October fall lost money on every date.** The 40 dates to 2008-10-03 returned -39% to -4% over two years, all behind SPY.
- **CHEAP paid from the crash to July 2009.** The call held on 35 of the 42 dates from 2008-10-10 to 2009-07-24, up to +285% from $12.22 on 2009-03-06.
- **From the Q2 2009 print it stopped paying.** The 23 dates from 2009-07-31 returned -23% to +26%, none beat SPY and none held.
- The price landed in the BEAR case on 76 dates and in BASE on 29. It never reached BULL.

## Observations (hypotheses)

1. **Only the distance below the floor separated good from bad dates.** At more than 40% below the EPP floor the call held on 19 of 20 dates (median +75%). At
   20-40% below it held on 16 of 35. At less than 20% below, or above the floor, it held on 0 of 50. The class treats all of these the same.
2. **A P/E on last year's profit hid the 2009 losses.** The models read 2.7-8.7x a $4.54 profit that held $1.8 billion of net investment gains, while three quarters of 2009 were
   losses. That helped at $12-30 and hurt at $34-39.
3. **The EPS line decides the class, and the unused ones did better here.** At operating earnings 38 dates turn RICH and 27 of those calls held. At net income per share 46 turn RICH and 35 held, but
   part of that comes from the 2006 real estate gain in the history, an accident rather than a signal. One company and one crisis do not justify changing the CB rule.
4. **The signals warned and were not heard.** The proxy composite fell from 2.65 to 1.90 in May 2008 and to 1.15 in May 2009, and the class stayed CHEAP. With every signal at BEAR,
   25 dates turn RICH and all 25 calls hold. That is a hypothesis for a cap on CHEAP, to be tested elsewhere.
5. **A guide of net income in dollars added nothing.** The December 2008 range missed the year by a little ($4.14 against $4.52 at the low end) and moved no class.
6. **Few independent observations.** The 105 weeks hold about four episodes: the slide to September 2008, the crash, the rebound and the plateau. Overlapping two-year windows
   make the counts look firmer than they are.

## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2008-01-04 to 2008-02-01) | 4 | -32.9% | -37.9% to -31.5% | 0 | 0 | -46.8% | 0 |
| class CHEAP, legacy tier BUY (2008-01-25 to 2008-12-31) | 49 | -24.0% | -39.2% to +118.2% | 8 | 3 | -29.5% | 8 |
| FY07E $3.85 (last full year, FY06) (2008-01-04 to 2008-02-01) | 5 | -32.9% | -37.9% to -30.6% | 0 | 0 | -46.8% | 0 |
| FY08E $5.43 (last full year, FY07) (2008-02-08 to 2008-02-22) | 3 | -38.7% | -39.2% to -38.0% | 0 | 0 | -44.8% | 0 |
| FY08E $5.44 (last full year, FY07) (2008-02-29 to 2008-11-07) | 37 | -24.3% | -35.0% to +40.3% | 2 | 0 | -31.3% | 2 |
| FY08E $5.22 (last full year, FY07) (2008-11-14 to 2008-12-05) | 4 | +46.1% | +35.3% to +118.2% | 4 | 2 | +40.1% | 4 |
| FY08E $5.06 (EPS guide) (2008-12-12 to 2008-12-31) | 4 | +38.8% | +21.4% to +51.8% | 2 | 1 | +20.6% | 2 |
| latest print Q3 2007 (2008-01-04 to 2008-02-01) | 5 | -32.9% | -37.9% to -30.6% | 0 | 0 | -46.8% | 0 |
| latest print Q4 2007 (2008-02-08 to 2008-04-25) | 12 | -26.3% | -39.2% to -20.1% | 0 | 0 | -42.6% | 0 |
| latest print Q1 2008 (2008-05-02 to 2008-07-25) | 13 | -26.7% | -30.7% to -18.6% | 0 | 0 | -34.8% | 0 |
| latest print Q2 2008 (2008-07-31 to 2008-10-24) | 13 | -22.0% | -30.9% to +40.3% | 2 | 0 | -27.5% | 2 |
| latest print Q3 2008 (2008-10-31 to 2008-12-31) | 10 | +36.4% | +21.4% to +118.2% | 6 | 3 | +28.9% | 6 |

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-12-31) | 52 | +36.4% | -23.3% to +285.0% | 27 | 17 | +33.8% | 27 |
| FY08E $5.06 (EPS guide) (2009-01-09 to 2009-01-30) | 4 | +69.1% | +49.2% to +79.1% | 4 | 4 | +42.7% | 4 |
| FY09E $4.54 (last full year, FY08) (2009-02-05 to 2009-12-31) | 48 | +30.5% | -23.3% to +285.0% | 23 | 13 | +26.7% | 23 |
| latest print Q3 2008 (2009-01-09 to 2009-01-30) | 4 | +69.1% | +49.2% to +79.1% | 4 | 4 | +42.7% | 4 |
| latest print Q4 2008 (2009-02-05 to 2009-04-24) | 12 | +90.0% | +56.8% to +285.0% | 12 | 10 | +72.1% | 12 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +42.3% | +28.3% to +75.8% | 11 | 3 | +40.0% | 11 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | -12.2% | -23.3% to +25.7% | 0 | 0 | +11.0% | 0 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | -5.9% | -11.7% to +12.5% | 0 | 0 | +18.2% | 0 |

Three years on, 1 of the 53 dates of 2008 and 7 of the 52 dates of 2009 cleared the hurdle.

# MET 2010-2013: findings (HINDSIGHT)

**Hindsight again,** written after the 209 models of the range were built, validated, firewalled, committed and pushed (retro/README.md, "MET 2010-2013"). The same limits apply: hypotheses
only, never an input. Tables: `python3 retro/generators/met/findings_tables.py 2010,2011,2012,2013`.

## What happened, 2010-2013

- **The call held on 105 of 209 dates:** CHEAP on 93 of 197 (median two-year return +26.6%), RICH on all 12 (median -14.4%).
- **2010 failed whole.** All 52 dates are CHEAP and BUY; none cleared the hurdle or beat SPY (-25% to +15%).
- **RICH in early 2011 was right.** The 12 dates on FY10's $2.99 returned -22% to -7%, all behind SPY.
- **CHEAP paid from August 2011 to April 2013.** The call held on 89 of the 91 dates from 2011-08-05 to 2013-04-26, at $27-40.
- **It faded again as the price recovered.** From the Q1 2013 print on, 4 of 36 dates held; from August 2013 on, none of 23.
- The price landed in BASE on 98 dates and in BEAR on 111, never in BULL.

## Observations, 2010-2013 (hypotheses)

1. **Distance below the floor separated good from bad dates again.** At more than 40% below the EPP floor the call held on 25 of 25 dates, at 20-40% below on 41 of 52, and at less than 20%
   below on 5 of 73. In 2008-2009 the counts were 19 of 20, 16 of 35 and, at less than 20% below or above the floor, 0 of 50. It is one company and few episodes, but the same order twice.
2. **An anchor from before a loss year misled.** In 2010 the models priced the share at 8-10x a 2008 profit. The next reported profit was a third lower, on 9% more shares.
3. **The FY2012 exclusion decided 2013 and was no clear gain.** With FY2012 kept, 47 dates would be RICH. As CHEAP 15 of them held; 38 of the 47 lagged SPY. The rule was fixed
   before this was known and stays.
4. **Growth bought with shares and swings in derivatives drove BASE.** Revenue growth of 72% (Q2 2010) and 66% (Q3 2011) lifted the adjusted gap above 2 on 53 dates; 26 of those calls held, no
   better than the rest. A test of growth per share is a hypothesis for the acquirers among the tickers.
5. **The lower tiers were informative.** ACCUMULATE and WATCHLIST held on 0 of 18 CHEAP dates, all in the first seven months of 2011. BUY held on 93 of 179.
6. **Few independent observations.** Four years of weekly dates hold about four episodes: the plateau of 2010, the fall of 2011, the trough to mid-2012 and the recovery.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | -11.8% | -25.3% to +15.2% | 0 | 0 | -14.1% | 0 |
| FY09E $4.54 (last full year, FY08) (2010-01-08 to 2010-01-29) | 4 | +4.7% | -10.1% to +4.8% | 0 | 0 | +6.2% | 0 |
| FY10E $4.54 (last full year, FY08) (2010-02-04 to 2010-12-03) | 44 | -11.8% | -25.3% to +15.2% | 0 | 0 | -14.1% | 0 |
| FY10E $3.35 (EPS guide) (2010-12-10 to 2010-12-31) | 4 | -22.6% | -24.1% to -21.4% | 0 | 0 | -22.7% | 0 |
| latest print Q3 2009 (2010-01-08 to 2010-01-29) | 4 | +4.7% | -10.1% to +4.8% | 0 | 0 | +6.2% | 0 |
| latest print Q4 2009 (2010-02-04 to 2010-04-23) | 12 | -3.7% | -21.7% to +15.2% | 0 | 0 | -11.5% | 0 |
| latest print Q1 2010 (2010-04-30 to 2010-07-23) | 13 | -20.9% | -25.3% to -11.5% | 0 | 0 | -13.7% | 0 |
| latest print Q2 2010 (2010-07-30 to 2010-10-22) | 13 | -7.1% | -23.6% to -2.2% | 0 | 0 | -16.1% | 0 |
| latest print Q3 2010 (2010-10-29 to 2010-12-31) | 10 | -15.4% | -24.1% to -8.3% | 0 | 0 | -16.1% | 0 |

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2011-01-07 to 2011-07-29) | 14 | +12.0% | -19.1% to +22.7% | 0 | 0 | -15.9% | 0 |
| class RICH, legacy tier AVOID (2011-02-11 to 2011-04-29) | 12 | -14.2% | -22.4% to -7.3% | 0 | 0 | -24.6% | 12 |
| class CHEAP, legacy tier WATCHLIST (2011-05-06 to 2011-07-01) | 4 | +2.3% | -5.4% to +9.2% | 0 | 0 | -21.6% | 0 |
| class CHEAP, legacy tier BUY (2011-08-05 to 2011-12-30) | 22 | +68.1% | +38.0% to +94.2% | 22 | 19 | +31.9% | 22 |
| FY10E $3.35 (EPS guide) (2011-01-07 to 2011-02-04) | 5 | -18.2% | -19.1% to -14.0% | 0 | 0 | -26.0% | 0 |
| FY11E $2.99 (last full year, FY10) (2011-02-11 to 2011-12-30) | 47 | +22.7% | -22.4% to +94.2% | 22 | 19 | -10.5% | 34 |
| latest print Q3 2010 (2011-01-07 to 2011-02-04) | 5 | -18.2% | -19.1% to -14.0% | 0 | 0 | -26.0% | 0 |
| latest print Q4 2010 (2011-02-11 to 2011-04-29) | 12 | -14.2% | -22.4% to -7.3% | 0 | 0 | -24.6% | 12 |
| latest print Q1 2011 (2011-05-06 to 2011-07-22) | 12 | +12.0% | -5.4% to +22.7% | 0 | 0 | -15.9% | 0 |
| latest print Q2 2011 (2011-07-29 to 2011-10-21) | 13 | +58.2% | +22.7% to +84.8% | 12 | 11 | +24.3% | 12 |
| latest print Q3 2011 (2011-10-28 to 2011-12-30) | 10 | +75.5% | +38.0% to +94.2% | 10 | 8 | +37.6% | 10 |

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +64.2% | +29.7% to +97.1% | 51 | 48 | +48.8% | 51 |
| FY11E $2.99 (last full year, FY10) (2012-01-06 to 2012-02-10) | 6 | +50.5% | +29.7% to +68.2% | 5 | 4 | +27.5% | 5 |
| FY12E $6.27 (last full year, FY11) (2012-02-16 to 2012-04-13) | 9 | +43.6% | +35.5% to +50.5% | 9 | 7 | +23.1% | 9 |
| FY12E $5.74 (last full year, FY11) (2012-04-20 to 2012-12-28) | 37 | +69.8% | +43.6% to +97.1% | 37 | 37 | +58.7% | 37 |
| latest print Q3 2011 (2012-01-06 to 2012-02-10) | 6 | +50.5% | +29.7% to +68.2% | 5 | 4 | +27.5% | 5 |
| latest print Q4 2011 (2012-02-16 to 2012-04-20) | 10 | +43.7% | +35.5% to +52.2% | 10 | 8 | +26.3% | 10 |
| latest print Q1 2012 (2012-04-27 to 2012-07-27) | 14 | +88.1% | +46.3% to +97.1% | 14 | 14 | +66.5% | 14 |
| latest print Q2 2012 (2012-08-03 to 2012-10-26) | 13 | +60.5% | +43.6% to +68.4% | 13 | 13 | +48.8% | 13 |
| latest print Q3 2012 (2012-11-02 to 2012-12-28) | 9 | +75.0% | +64.2% to +80.2% | 9 | 9 | +60.8% | 9 |

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-12-31) | 53 | +23.7% | -7.3% to +56.5% | 20 | 13 | +14.6% | 20 |
| FY12E $5.74 (last full year, FY11) (2013-01-04 to 2013-02-08) | 6 | +41.4% | +27.8% to +56.5% | 5 | 4 | +45.6% | 5 |
| FY13E $5.74 (last full year, FY11) (2013-02-15 to 2013-12-31) | 47 | +19.3% | -7.3% to +51.2% | 15 | 9 | +10.7% | 15 |
| latest print Q3 2012 (2013-01-04 to 2013-02-08) | 6 | +41.4% | +27.8% to +56.5% | 5 | 4 | +45.6% | 5 |
| latest print Q4 2012 (2013-02-15 to 2013-04-26) | 11 | +44.9% | +34.0% to +51.2% | 11 | 9 | +43.2% | 11 |
| latest print Q1 2013 (2013-05-03 to 2013-07-26) | 13 | +27.5% | +19.3% to +34.6% | 4 | 0 | +17.3% | 4 |
| latest print Q2 2013 (2013-08-02 to 2013-10-25) | 13 | +5.8% | +3.6% to +19.0% | 0 | 0 | +9.7% | 0 |
| latest print Q3 2013 (2013-11-01 to 2013-12-31) | 10 | +2.2% | -7.3% to +12.2% | 0 | 0 | -0.0% | 0 |

Three years on, 0 of the 52 dates of 2010, 20 of 2011, 30 of 2012 and 0 of the 53 dates of 2013 cleared the hurdle.

# MET 2014-2017: findings (HINDSIGHT)

**Hindsight again,** written after the 208 models of the range were built, validated, firewalled, committed and pushed (retro/README.md, "MET 2014-2017"). The same limits apply: hypotheses
only, never an input. Tables: `python3 retro/generators/met/findings_tables.py 2014,2015,2016,2017`. Returns across 2017-08-07 treat Yahoo's 1122:1000 as a split: the value of the
Brighthouse Financial shares goes back into MetLife on that day.

## What happened, 2014-2017

- **The call held on 154 of 208 dates:** RICH on 138 of 144 (median two-year return +2.1%), CHEAP on 9 of 56 (+11.4%), FAIR on 7 of 8 (+25.9%).
- **That is a weak share, not a strong model.** Only 18 dates cleared the hurdle or beat SPY, so calling every date RICH would have held on 190.
- **RICH on FY13's $2.91 was right.** The 52 dates to 2015-02-06 returned -29% to +25% (median -10%), and the call held on 49.
- **CHEAP on FY14's $5.42 was wrong at once.** The 24 dates from 2015-02-13 to 2015-07-24 returned -3% to +12%, and none held.
- **From August 2015 to October 2016 the class did not separate good from bad.** RICH and CHEAP dates at $37-56 returned a median of +24% and +30%. Buying in January and February 2016 at
  $37-45 was the best entry, and those dates carry all three classes.
- **From November 2016 every call held.** All 61 dates are RICH and returned -14% to +13%.
- The price landed in BASE on 113 dates, in BULL on 41, in XBULL on 39 and in BEAR on 15.

## Observations, 2014-2017 (hypotheses)

1. **The distance to the floor kept part of its order.** At more than 40% above the EPP floor the two-year return was poor (median -8% at 40-100% above, +5% beyond) and below it better (+25% at up to
   20% below, +30% on the five dates a little over 20% below). But even below the floor CHEAP held on only 9 of 43 dates. The range has no date more than 40% below, where CHEAP held on 44 of 45 in 2008-2013.
2. **The anchor followed derivative results.** FY13's $2.91, FY14's $5.42 and FY16's $0.63 differ mainly by them, and the class changed with each release while the price moved by a tenth. The calls of 2014 and 2017
   were right and those of 2015 wrong for a reason the models do not see.
3. **At operating earnings 64 more dates turn RICH,** among them all 56 CHEAP dates. RICH would have held on 52 of the 64, where CHEAP held on 9 of the 56. The unused line would have scored better again,
   as in 2008. It is one company, and RICH scored well on nearly every date here.
4. **The close one-off test of 2016 did no harm either way.** With FY2016 out, 13 dates from August 2017 would be FAIR or CHEAP. As RICH all 13 held (median -0.1%).
5. **The distribution moved no class.** The 21 dates after it are RICH under every encoding tried, and all held.
6. **The lower tiers carried little here.** CHEAP with ACCUMULATE held on 0 of 13 dates, as in 2011; CHEAP with BUY on 9 of 43.
7. **Few independent observations.** Four years of weekly dates hold about four episodes: the plateau of 2014, the slide to early 2016, the rebound after the November 2016 election and the plateau of 2017.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2014-01-10 to 2014-02-07) | 5 | -13.4% | -17.1% to -3.3% | 0 | 0 | +2.9% | 0 |
| class RICH, legacy tier AVOID (2014-02-14 to 2014-12-26) | 46 | -11.3% | -28.9% to +12.9% | 0 | 0 | -13.0% | 46 |
| FY13E $5.74 (last full year, FY11) (2014-01-10 to 2014-02-07) | 5 | -13.4% | -17.1% to -3.3% | 0 | 0 | +2.9% | 0 |
| FY14E $2.91 (last full year, FY13) (2014-02-14 to 2014-12-26) | 46 | -11.3% | -28.9% to +12.9% | 0 | 0 | -13.0% | 46 |
| latest print Q3 2013 (2014-01-10 to 2014-02-07) | 5 | -13.4% | -17.1% to -3.3% | 0 | 0 | +2.9% | 0 |
| latest print Q4 2013 (2014-02-14 to 2014-04-25) | 11 | -11.8% | -20.0% to -3.8% | 0 | 0 | -4.4% | 11 |
| latest print Q1 2014 (2014-05-02 to 2014-07-25) | 13 | -15.8% | -28.9% to -4.3% | 0 | 0 | -12.6% | 13 |
| latest print Q2 2014 (2014-08-01 to 2014-10-24) | 13 | -14.4% | -19.2% to +1.7% | 0 | 0 | -16.3% | 13 |
| latest print Q3 2014 (2014-10-31 to 2014-12-26) | 9 | +4.2% | -7.9% to +12.9% | 0 | 0 | -19.1% | 9 |

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-02-06) | 6 | +17.1% | +5.6% to +24.6% | 0 | 3 | -7.5% | 3 |
| class CHEAP, legacy tier BUY (2015-02-13 to 2015-12-18) | 26 | +9.7% | -0.4% to +34.6% | 1 | 0 | -5.8% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2015-06-12 to 2015-07-24) | 7 | +1.7% | -2.9% to +5.7% | 0 | 0 | -12.0% | 0 |
| class RICH, legacy tier ACCUMULATE (2015-07-31 to 2015-08-14) | 3 | +4.7% | +3.2% to +4.9% | 0 | 0 | -7.0% | 3 |
| class FAIR, legacy tier BUY (2015-08-21 to 2015-12-31) | 3 | +24.4% | +12.1% to +24.7% | 0 | 0 | +13.5% | 2 |
| class RICH, legacy tier BUY (2015-08-28 to 2015-12-04) | 8 | +23.8% | +12.3% to +26.4% | 0 | 0 | +7.0% | 8 |
| FY14E $2.91 (last full year, FY13) (2015-01-02 to 2015-02-06) | 6 | +17.1% | +5.6% to +24.6% | 0 | 3 | -7.5% | 3 |
| FY15E $5.42 (last full year, FY14) (2015-02-13 to 2015-12-31) | 47 | +9.7% | -2.9% to +34.6% | 1 | 0 | -5.8% | 14 |
| latest print Q3 2014 (2015-01-02 to 2015-02-06) | 6 | +17.1% | +5.6% to +24.6% | 0 | 3 | -7.5% | 3 |
| latest print Q4 2014 (2015-02-13 to 2015-05-01) | 12 | +9.0% | +5.9% to +11.5% | 0 | 0 | -7.2% | 0 |
| latest print Q1 2015 (2015-05-08 to 2015-07-24) | 12 | +3.0% | -2.9% to +7.5% | 0 | 0 | -10.2% | 0 |
| latest print Q2 2015 (2015-07-31 to 2015-10-30) | 14 | +23.8% | +3.2% to +31.3% | 0 | 0 | +7.6% | 6 |
| latest print Q3 2015 (2015-11-06 to 2015-12-31) | 9 | +24.2% | +19.4% to +34.6% | 1 | 0 | +9.1% | 8 |

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2016-01-08 to 2016-08-26) | 12 | +33.8% | +24.3% to +46.4% | 8 | 2 | +32.8% | 8 |
| class FAIR, legacy tier BUY (2016-01-22 to 2016-02-12) | 3 | +43.9% | +42.6% to +44.0% | 3 | 0 | +24.6% | 3 |
| class RICH, legacy tier BUY (2016-02-05 to 2016-04-08) | 6 | +41.2% | +24.7% to +42.2% | 3 | 0 | +37.5% | 3 |
| class RICH, legacy tier ACCUMULATE (2016-03-11 to 2016-09-30) | 10 | +26.1% | +20.6% to +30.7% | 0 | 0 | +23.2% | 10 |
| class CHEAP, legacy tier ACCUMULATE (2016-05-06 to 2016-07-22) | 6 | +28.4% | +21.3% to +31.3% | 0 | 0 | +28.0% | 0 |
| class FAIR, legacy tier ACCUMULATE (2016-05-27 to 2016-09-02) | 2 | +27.0% | +24.2% to +27.0% | 0 | 0 | +26.0% | 2 |
| class RICH, legacy tier WATCHLIST (2016-10-07 to 2016-11-04) | 5 | +12.2% | +1.8% to +19.6% | 0 | 0 | +14.7% | 5 |
| class RICH, legacy tier AVOID (2016-11-11 to 2016-12-30) | 8 | -7.1% | -14.4% to +1.0% | 0 | 0 | -4.4% | 8 |
| FY15E $5.42 (last full year, FY14) (2016-01-08 to 2016-01-29) | 4 | +46.4% | +43.9% to +46.4% | 4 | 0 | +27.6% | 4 |
| FY16E $4.57 (last full year, FY15) (2016-02-05 to 2016-12-30) | 48 | +27.0% | -14.4% to +42.6% | 10 | 2 | +24.5% | 35 |
| latest print Q3 2015 (2016-01-08 to 2016-01-29) | 4 | +46.4% | +43.9% to +46.4% | 4 | 0 | +27.6% | 4 |
| latest print Q4 2015 (2016-02-05 to 2016-04-29) | 13 | +28.4% | +20.6% to +42.6% | 4 | 0 | +30.2% | 10 |
| latest print Q1 2016 (2016-05-06 to 2016-07-29) | 13 | +28.4% | +21.3% to +38.6% | 3 | 0 | +28.1% | 4 |
| latest print Q2 2016 (2016-08-05 to 2016-10-28) | 13 | +27.0% | +1.8% to +35.9% | 3 | 2 | +24.1% | 12 |
| latest print Q3 2016 (2016-11-04 to 2016-12-30) | 9 | -7.1% | -14.4% to +11.0% | 0 | 0 | -4.4% | 9 |

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +2.9% | -8.5% to +12.8% | 0 | 0 | -5.8% | 52 |
| FY16E $4.57 (last full year, FY15) (2017-01-06 to 2017-01-27) | 4 | -1.9% | -6.0% to +0.0% | 0 | 0 | -5.8% | 4 |
| FY17E $0.63 (last full year, FY16) (2017-02-03 to 2017-10-27) | 39 | +4.6% | -8.5% to +12.8% | 0 | 0 | -4.9% | 39 |
| FY17E $3.04 (last full year, FY16) (2017-11-03 to 2017-12-29) | 9 | +2.0% | -8.1% to +7.9% | 0 | 0 | -11.4% | 9 |
| latest print Q3 2016 (2017-01-06 to 2017-01-27) | 4 | -1.9% | -6.0% to +0.0% | 0 | 0 | -5.8% | 4 |
| latest print Q4 2016 (2017-02-03 to 2017-04-28) | 13 | +2.0% | -3.0% to +7.7% | 0 | 0 | -4.2% | 13 |
| latest print Q1 2017 (2017-05-05 to 2017-07-28) | 13 | +9.6% | +7.8% to +12.8% | 0 | 0 | -4.9% | 13 |
| latest print Q2 2017 (2017-08-04 to 2017-10-27) | 13 | -0.1% | -8.5% to +7.4% | 0 | 0 | -6.3% | 13 |
| latest print Q3 2017 (2017-11-03 to 2017-12-29) | 9 | +2.0% | -8.1% to +7.9% | 0 | 0 | -11.4% | 9 |

Three years on, 0 of the 51 dates of 2014, 0 of the 53 of 2015, 3 of the 52 of 2016 and 0 of the 52 of 2017 cleared the hurdle.

# MET 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "MET 2018-2021"). These are hypotheses, never inputs.
Tables: `python3 retro/generators/met/findings_tables.py 2018,2019,2020,2021`. "Call held" is as above: CHEAP should clear the 15%/yr hurdle or beat SPY, FAIR should land within 15 points of SPY, RICH should do
neither. All 209 dates have a full two-year and three-year window.

## What happened, 2018-2021

- **The call held on 136 of 209 dates:** CHEAP on 109 of 176 (median two-year return +35%), FAIR on 9 of 9 (+12%), RICH on 18 of 24 (+1%).
- **That is slightly more than one fixed label would give.** Calling every date CHEAP would have held on 123, and every date RICH on 86.
- **CHEAP in 2018 failed on every date.** None of the 43 held: two years later most had met the fall of March 2020. They returned -39% to +27%.
- **CHEAP in 2019 held on 34 of 52,** on the hurdle, not against the index: only 4 beat SPY.
- **CHEAP in 2020 held on 52 of 53.** All 48 dates on FY19's $6.06 cleared the hurdle and beat SPY, up to +196% from $24.38 on 2020-03-20.
- **2021 separated the classes a little.** CHEAP held on 23 of 28, FAIR on 9 of 9, RICH on 9 of 15. The six RICH dates that failed beat an index that returned only -5% to +7%.
- The price landed in BASE on 174 dates, in BEAR on 25 and in BULL on 10. The largest fall inside a two-year window was -55%, on every date of 2019.

## Observations, 2018-2021 (hypotheses)

1. **The distance to the floor kept its order.** At more than 40% below the EPP floor all 33 dates held (median +87%), at 20-40% below 19 of 22 (+62%), at up to 20% below 44 of 102 (+26%).
   Above the floor the median was +6%. The 40% line had held on 44 of 45 dates in 2008-2013 and had no date in 2014-2017. Both times it marks a market crash.
2. **The tier added something inside CHEAP.** BUY held on 51 of 68 and ACCUMULATE on 36 of 45, against 22 of 54 for WATCHLIST and 0 of 9 for AVOID. In 2014-2017 ACCUMULATE had held on none of 13.
3. **The 2018 and 2020 calls look alike to the model.** Both are CHEAP and BUY at 9-11x and 4-8x. The first group failed because the crash came inside its window, the second paid because it began after it.
4. **RICH turned on one quarter of derivative losses.** The 13 dates of May to July 2021 are RICH on Q1 2021's revenue fall of 15%. Nine held, after a median return of -6%. The calls on either side, at the
   same price, were CHEAP or FAIR.
5. **The revised accounts of 2018 did not matter.** The restated quarter moves no class, and with none of the revisions the classes move on 13 dates.
6. **The adjusted earnings line would not have scored better here.** It changes 125 dates. As built, 66 of them held; on that line 63 would have: better in 2018, worse in 2020 and 2021. In 2014-2017 it
   looked better, so it is no stable improvement.
7. **Few independent observations.** Four years of weekly dates hold about four episodes: the plateau of 2018, the climb of 2019, the crash and recovery of 2020 and the plateau of 2021.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-06-08) | 9 | +4.8% | -22.8% to +23.3% | 0 | 0 | -6.1% | 9 |
| class CHEAP, legacy tier ACCUMULATE (2018-02-15 to 2018-04-27) | 7 | -21.8% | -36.1% to +19.2% | 0 | 0 | -0.2% | 0 |
| class CHEAP, legacy tier BUY (2018-03-02 to 2018-10-26) | 17 | -9.0% | -38.8% to +8.4% | 0 | 0 | -6.5% | 0 |
| class CHEAP, legacy tier AVOID (2018-05-04 to 2018-07-27) | 6 | -11.6% | -19.9% to -9.4% | 0 | 0 | -3.5% | 0 |
| class CHEAP, legacy tier WATCHLIST (2018-06-29 to 2018-12-28) | 13 | +11.4% | -10.4% to +27.0% | 0 | 0 | -1.5% | 0 |
| FY17E $3.04 (last full year, FY16) (2018-01-05 to 2018-02-09) | 6 | +5.1% | -0.2% to +23.3% | 0 | 0 | -9.5% | 6 |
| FY18E $4.29 (last full year, FY17) (2018-02-15 to 2018-02-23) | 2 | +19.2% | +15.2% to +19.2% | 0 | 0 | +2.2% | 0 |
| FY18E $4.53 (last full year, FY17) (2018-03-02 to 2018-12-28) | 44 | -9.0% | -38.8% to +27.0% | 0 | 0 | -4.3% | 3 |
| latest print Q3 2017 (2018-01-05 to 2018-02-09) | 6 | +5.1% | -0.2% to +23.3% | 0 | 0 | -9.5% | 6 |
| latest print Q4 2017 (2018-02-15 to 2018-04-27) | 11 | -24.2% | -38.8% to +19.2% | 0 | 0 | +0.8% | 0 |
| latest print Q1 2018 (2018-05-04 to 2018-07-27) | 13 | -10.4% | -22.8% to -2.0% | 0 | 0 | -3.5% | 3 |
| latest print Q2 2018 (2018-08-03 to 2018-10-26) | 13 | -7.7% | -16.1% to +8.4% | 0 | 0 | -8.2% | 0 |
| latest print Q3 2018 (2018-11-02 to 2018-12-28) | 9 | +18.5% | -2.1% to +27.0% | 0 | 0 | -5.6% | 0 |

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier WATCHLIST (2019-01-04 to 2019-12-27) | 29 | +32.8% | +17.4% to +50.1% | 15 | 0 | +1.1% | 15 |
| class CHEAP, legacy tier AVOID (2019-01-18 to 2019-02-01) | 3 | +19.1% | +14.3% to +20.7% | 0 | 0 | -12.2% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2019-02-22 to 2019-12-06) | 20 | +44.8% | +28.1% to +52.5% | 19 | 4 | +3.2% | 19 |
| FY18E $4.53 (last full year, FY17) (2019-01-04 to 2019-02-01) | 5 | +19.1% | +14.3% to +21.1% | 0 | 0 | -11.9% | 0 |
| FY19E $4.91 (last full year, FY18) (2019-02-08 to 2019-12-27) | 47 | +40.4% | +19.7% to +52.5% | 34 | 4 | +2.3% | 34 |
| latest print Q3 2018 (2019-01-04 to 2019-02-01) | 5 | +19.1% | +14.3% to +21.1% | 0 | 0 | -11.9% | 0 |
| latest print Q4 2018 (2019-02-08 to 2019-04-26) | 12 | +44.7% | +32.1% to +52.5% | 11 | 4 | -5.0% | 11 |
| latest print Q1 2019 (2019-05-03 to 2019-07-26) | 13 | +37.2% | +19.7% to +49.3% | 7 | 0 | -0.2% | 7 |
| latest print Q2 2019 (2019-08-02 to 2019-10-25) | 13 | +44.8% | +30.0% to +50.1% | 12 | 0 | +16.5% | 12 |
| latest print Q3 2019 (2019-11-01 to 2019-12-27) | 9 | +30.3% | +21.3% to +43.5% | 4 | 0 | +18.5% | 4 |

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier WATCHLIST (2020-01-03 to 2020-01-31) | 5 | +35.7% | +31.0% to +40.4% | 4 | 0 | +18.3% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2020-02-07 to 2020-12-31) | 7 | +61.2% | +40.8% to +70.3% | 7 | 7 | +37.1% | 7 |
| class CHEAP, legacy tier BUY (2020-02-28 to 2020-12-24) | 41 | +79.8% | +63.3% to +196.2% | 41 | 41 | +71.1% | 41 |
| FY19E $4.91 (last full year, FY18) (2020-01-03 to 2020-01-31) | 5 | +35.7% | +31.0% to +40.4% | 4 | 0 | +18.3% | 4 |
| FY20E $6.06 (last full year, FY19) (2020-02-07 to 2020-12-31) | 48 | +76.4% | +40.8% to +196.2% | 48 | 48 | +68.3% | 48 |
| latest print Q3 2019 (2020-01-03 to 2020-01-31) | 5 | +35.7% | +31.0% to +40.4% | 4 | 0 | +18.3% | 4 |
| latest print Q4 2019 (2020-02-07 to 2020-05-01) | 13 | +109.7% | +40.8% to +196.2% | 13 | 13 | +84.7% | 13 |
| latest print Q1 2020 (2020-05-08 to 2020-07-31) | 13 | +79.8% | +63.3% to +111.9% | 13 | 13 | +73.9% | 13 |
| latest print Q2 2020 (2020-08-07 to 2020-10-30) | 13 | +76.0% | +69.9% to +103.4% | 13 | 13 | +65.7% | 13 |
| latest print Q3 2020 (2020-11-06 to 2020-12-31) | 9 | +66.7% | +61.2% to +91.4% | 9 | 9 | +43.6% | 9 |

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2021-01-08 to 2021-10-22) | 11 | +36.4% | -2.7% to +57.7% | 7 | 10 | +21.7% | 10 |
| class CHEAP, legacy tier WATCHLIST (2021-03-05 to 2021-04-23) | 7 | +1.7% | -4.2% to +24.4% | 0 | 3 | +10.7% | 3 |
| class FAIR, legacy tier WATCHLIST (2021-04-16 to 2021-12-31) | 9 | +12.4% | +2.3% to +16.8% | 0 | 8 | +3.2% | 9 |
| class RICH, legacy tier AVOID (2021-05-07 to 2021-11-12) | 15 | +0.1% | -17.8% to +15.3% | 0 | 6 | +1.8% | 9 |
| class CHEAP, legacy tier BUY (2021-08-06 to 2021-10-29) | 10 | +10.8% | -0.8% to +12.8% | 0 | 10 | +4.6% | 10 |
| FY20E $6.06 (last full year, FY19) (2021-01-08 to 2021-01-29) | 4 | +56.8% | +45.6% to +57.7% | 4 | 4 | +36.5% | 4 |
| FY21E $5.68 (last full year, FY20) (2021-02-05 to 2021-12-31) | 48 | +7.0% | -17.8% to +39.2% | 3 | 33 | +5.0% | 37 |
| latest print Q3 2020 (2021-01-08 to 2021-01-29) | 4 | +56.8% | +45.6% to +57.7% | 4 | 4 | +36.5% | 4 |
| latest print Q4 2020 (2021-02-05 to 2021-04-30) | 13 | +2.5% | -4.2% to +39.2% | 3 | 8 | +11.1% | 9 |
| latest print Q1 2021 (2021-05-07 to 2021-07-30) | 13 | -6.1% | -17.8% to +15.3% | 0 | 4 | +6.2% | 9 |
| latest print Q2 2021 (2021-08-06 to 2021-10-29) | 13 | +8.3% | -2.7% to +12.8% | 0 | 12 | +3.2% | 12 |
| latest print Q3 2021 (2021-11-05 to 2021-12-31) | 9 | +12.4% | +0.5% to +16.8% | 0 | 9 | +2.8% | 7 |

Three years on, 11 of the 52 dates of 2018, 33 of the 52 of 2019, 41 of the 53 of 2020 and 4 of the 52 of 2021 cleared the hurdle.

# MET 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 259 models were built, validated, firewalled, committed and pushed (retro/README.md, "MET 2022-2026"). These are hypotheses, never inputs.
Tables: `python3 retro/generators/met/findings_tables.py 2022,2023,2024,2025,2026`. "Call held" is as above: CHEAP should clear the 15%/yr hurdle or beat SPY, FAIR should land within 15 points of SPY, RICH
should do neither. 155 dates, to 2024-12-20, have a full two-year window. The 104 later ones are not scored.

## What happened, 2022-2026

- **The call held on 74 of 155 dates:** CHEAP on 25 of 78 (median two-year return +23%), FAIR on 1 of 11 (+29%), RICH on 48 of 66 (+22%).
- **A fixed label would have done better.** Calling every date RICH would have held on 111, every date CHEAP on 44.
- **The three classes returned about the same.** MetLife rose steadily and trailed a strong index: 17 of 155 dates beat SPY.
- **CHEAP in 2022 failed on 43 of 48 dates.** The share returned +1% to +43% over two years, short of the hurdle of 32% on most dates and behind the index on all.
- **CHEAP in 2023 held on 20 of 30.** The dates from 2023-05-05 to 2023-07-14, after the bank failures of that spring, all held: +41% to +69%.
- **RICH in 2024 held on 40 of 51,** at 36-49x FY23's $1.81. The share still returned a median of +22%; it was the hurdle and the index that it missed.
- The price landed in BASE on 73 dates, XBULL on 54, BULL on 17 and BEAR on 11. The 54 are dates on a low year's EPS ($2.91 or $1.81), whose scenario prices were far too low.

## Observations, 2022-2026 (hypotheses)

1. **The accounting change of April 2023 improved the calls after it.** The 11 dates on $2.91 are RICH and held on 7. From 2023-04-21 the restated $6.30 made the same price CHEAP, and 20 of the 26 CHEAP dates on it held.
   Without the supplement, those dates would have been RICH.
2. **The distance to the floor said little here.** Below the EPP floor 13 of 50 dates cleared the hurdle or beat SPY, up to 20% above it 17 of 43. No date was more than 20% below it, where the calls of earlier years paid.
3. **The label RICH on a low year is right for the wrong reason.** The 47 scored dates on $1.81 held on 36, because the index did better, not because the multiple of 40x was real. One year later EPS was $5.94.
4. **A large quarter drives the class without information.** The +34% BASE of November 2022 to January 2023 comes from one pension transfer. Those 13 dates are CHEAP and none held.
5. **FAIR was too few to judge.** 1 of 11 held; all lagged the index by more than expected.
6. **The unscored dates.** One year on, the 49 RICH dates of December 2024 to December 2025 had a median return of +11%, and 21 of them beat SPY. From August 2025 most did.
7. **Few independent observations.** The scored weeks hold about three episodes: the plateau of 2022, the fall and recovery of 2023 and the climb of 2024.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-01-28) | 4 | +11.2% | +6.6% to +13.4% | 0 | 3 | -6.5% | 1 |
| class CHEAP, legacy tier WATCHLIST (2022-02-04 to 2022-02-11) | 2 | +1.4% | +0.8% to +1.4% | 0 | 0 | -10.6% | 0 |
| class CHEAP, legacy tier BUY (2022-02-18 to 2022-12-30) | 46 | +18.1% | +4.7% to +42.6% | 5 | 0 | +1.6% | 5 |
| FY21E $5.68 (last full year, FY20) (2022-01-07 to 2022-01-28) | 4 | +11.2% | +6.6% to +13.4% | 0 | 3 | -6.5% | 1 |
| FY22E $7.31 (last full year, FY21) (2022-02-04 to 2022-12-30) | 48 | +17.8% | +0.8% to +42.6% | 5 | 0 | +1.1% | 5 |
| latest print Q3 2021 (2022-01-07 to 2022-01-28) | 4 | +11.2% | +6.6% to +13.4% | 0 | 3 | -6.5% | 1 |
| latest print Q4 2021 (2022-02-04 to 2022-04-29) | 13 | +9.3% | +0.8% to +18.1% | 0 | 0 | -10.6% | 0 |
| latest print Q1 2022 (2022-05-06 to 2022-07-29) | 13 | +18.7% | +12.3% to +33.1% | 1 | 0 | +4.1% | 1 |
| latest print Q2 2022 (2022-08-05 to 2022-10-28) | 13 | +25.3% | +9.2% to +42.6% | 4 | 0 | +5.3% | 4 |
| latest print Q3 2022 (2022-11-04 to 2022-12-30) | 9 | +18.5% | +11.6% to +21.7% | 0 | 0 | -3.0% | 0 |

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-10-27) | 19 | +44.9% | +17.2% to +69.2% | 13 | 10 | +38.3% | 13 |
| class RICH, legacy tier AVOID (2023-02-03 to 2023-04-14) | 11 | +27.9% | +18.5% to +62.7% | 4 | 3 | +24.3% | 7 |
| class CHEAP, legacy tier ACCUMULATE (2023-07-21 to 2023-11-10) | 11 | +34.9% | +24.6% to +41.4% | 7 | 0 | +28.8% | 7 |
| class FAIR, legacy tier ACCUMULATE (2023-08-11 to 2023-12-08) | 8 | +28.7% | +25.1% to +33.3% | 2 | 0 | +25.0% | 1 |
| class FAIR, legacy tier WATCHLIST (2023-12-15 to 2023-12-29) | 3 | +30.2% | +27.6% to +31.1% | 0 | 0 | +20.3% | 0 |
| FY22E $7.31 (last full year, FY21) (2023-01-06 to 2023-01-27) | 4 | +26.6% | +17.2% to +29.6% | 0 | 0 | +5.3% | 0 |
| FY23E $2.91 (last full year, FY22) (2023-02-03 to 2023-04-14) | 11 | +27.9% | +18.5% to +62.7% | 4 | 3 | +24.3% | 7 |
| FY23E $6.3 (last full year, FY22) (2023-04-21 to 2023-12-29) | 37 | +34.9% | +24.1% to +69.2% | 22 | 10 | +29.7% | 21 |
| latest print Q3 2022 (2023-01-06 to 2023-01-27) | 4 | +26.6% | +17.2% to +29.6% | 0 | 0 | +5.3% | 0 |
| latest print Q4 2022 (2023-02-03 to 2023-04-28) | 13 | +27.9% | +18.5% to +62.7% | 4 | 3 | +27.6% | 7 |
| latest print Q1 2023 (2023-05-05 to 2023-07-28) | 13 | +49.9% | +31.0% to +69.2% | 11 | 10 | +43.3% | 11 |
| latest print Q2 2023 (2023-08-04 to 2023-10-27) | 13 | +33.3% | +24.6% to +42.8% | 9 | 0 | +28.0% | 8 |
| latest print Q3 2023 (2023-11-03 to 2023-12-29) | 9 | +28.7% | +25.2% to +35.3% | 2 | 0 | +25.0% | 2 |

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2024-01-05 to 2024-01-26) | 4 | +20.2% | +15.1% to +25.0% | 0 | 0 | +15.3% | 4 |
| class RICH, legacy tier AVOID (2024-02-02 to 2024-12-20) | 47 | +22.2% | -2.6% to +45.9% | 9 | 1 | +7.3% | 36 |
| FY23E $6.3 (last full year, FY22) (2024-01-05 to 2024-01-26) | 4 | +20.2% | +15.1% to +25.0% | 0 | 0 | +15.3% | 4 |
| FY24E $1.81 (last full year, FY23) (2024-02-02 to 2024-12-20) | 47 | +22.2% | -2.6% to +45.9% | 9 | 1 | +7.3% | 36 |
| latest print Q3 2023 (2024-01-05 to 2024-01-26) | 4 | +20.2% | +15.1% to +25.0% | 0 | 0 | +15.3% | 4 |
| latest print Q4 2023 (2024-02-02 to 2024-04-26) | 13 | +11.7% | -2.6% to +27.7% | 0 | 0 | +10.4% | 13 |
| latest print Q1 2024 (2024-05-03 to 2024-07-26) | 13 | +27.0% | +12.7% to +36.2% | 2 | 0 | +7.5% | 11 |
| latest print Q2 2024 (2024-08-02 to 2024-10-25) | 13 | +30.4% | +17.8% to +45.9% | 6 | 0 | +4.8% | 7 |
| latest print Q3 2024 (2024-11-01 to 2024-12-20) | 8 | +22.2% | +12.4% to +33.3% | 1 | 1 | +4.6% | 5 |

## 1-year returns where no 2-year horizon has elapsed (52 dates, 2024-12-27 to 2025-12-19)

| Group | Dates | Median 1-yr total return | Range | Cleared 15% hurdle | Beat SPY |
|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-12-27 to 2025-12-19) | 49 | +10.8% | -14.0% to +35.1% | 21 | 21 |
| class FAIR, legacy tier WATCHLIST (2025-05-23 to 2025-08-01) | 3 | +17.8% | +11.8% to +33.0% | 2 | 1 |
| FY24E $1.81 (last full year, FY23) (2024-12-27 to 2025-01-31) | 6 | +0.4% | -9.3% to +1.8% | 0 | 0 |
| FY25E $5.94 (last full year, FY24) (2025-02-07 to 2025-12-19) | 46 | +17.5% | -14.0% to +35.1% | 23 | 22 |
| latest print Q3 2024 (2024-12-27 to 2025-01-31) | 6 | +0.4% | -9.3% to +1.8% | 0 | 0 |
| latest print Q4 2024 (2025-02-07 to 2025-04-25) | 12 | -2.6% | -14.0% to +10.8% | 0 | 0 |
| latest print Q1 2025 (2025-05-02 to 2025-08-01) | 14 | +11.8% | +1.5% to +33.0% | 5 | 3 |
| latest print Q2 2025 (2025-08-08 to 2025-10-31) | 13 | +25.7% | +17.5% to +31.4% | 13 | 12 |
| latest print Q3 2025 (2025-11-07 to 2025-12-19) | 7 | +30.6% | +10.8% to +35.1% | 5 | 7 |

# MET across 2008-2026 (HINDSIGHT)

**Everything here is hindsight,** never an input. 990 weekly dates, 2008-01-04 to 2026-12-18; 886 have a full two-year window (to 2024-12-20). Tables: `python3 retro/tools/all_years_summary.py MET --tables`, checked with
`--check`. "Right" is the "call held" of the sections above.

## What the whole series shows

- **504 of 886 calls held (57%). RICH on every date would have held on 65%.** The class as a whole added nothing to that fixed label.
- **RICH carried the information.** It held on 216 of 246 dates (88%, against 65% for the same label on every date), with a median two-year return of +5%.
- **CHEAP was right on 271 of 608 (45%,** against 35% on every date). Its median return of +26% was above RICH's, but 10 points behind SPY.
- **CHEAP paid best in three episodes:** the crash of 2008-2009, 2012, and 2020. In 2008, 2010, 2018 and 2022 it held on 13 of 192 CHEAP dates.
- **The share trailed the index.** 211 of 886 dates (24%) beat SPY over two years, 192 of 834 over three.

## Hypotheses across all years

1. **The distance to the EPP floor ranks the dates best** (rank correlation -0.50 with the two-year return, the right sign in 15 of 17 years). More than 40% below the floor, 73 of 74 dates cleared the hurdle or beat
   SPY (median +81%); 20-40% below, 81 of 116; up to 20% below, 70 of 314. The first group lies in 2008-2009, 2012 and 2020 only; most of the second lies in 2009, 2012, 2013 and 2020.
2. **The proxy composite has the wrong sign** (-0.12, wrong in 13 of 17 years). The signals follow one quarter's revenue, benefits and marks, and those reverse. They added nothing about the return.
3. **The current EPS decides the class, and GAAP EPS of a life insurer moves with derivative results.** RICH never occurs on a record EPS. On a record EPS, CHEAP held on 51%; on a lower one, on 40%.
4. **One accounting change moved the class without any news of the business:** April 2023, from RICH to CHEAP. The new figure was the better anchor afterwards. The recast of 2012 for acquisition costs moved none.
5. **A verdict that changes in some robustness variant was weaker:** 43% right, against 61% for one that holds in all.
6. **Few independent observations.** Nineteen years of weekly dates hold about fifteen episodes, and the result by year runs from 0% to 100%.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 608 | 271 (45%) | 35% | +25.6% | -10.4 | 31% |
| FAIR | 32 | 17 (53%) | 41% | +24.5% | -11.9 | 25% |
| RICH | 246 | 216 (88%) | 65% | +5.3% | -18.7 | 7% |
| All | 886 | 504 (57%) |  | +17.1% | -13.1 | 24% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 18.48-62.17 | 49/4/0 | -24.3% | -13.0 | 8 | 8 of 53 |
| 2009 | 12.22-39.32 | 52/0/0 | +35.2% | -7.2 | 27 | 27 of 52 |
| 2010 | 34.64-47.10 | 52/0/0 | -12.5% | -37.9 | 0 | 0 of 52 |
| 2011 | 26.82-48.23 | 40/0/12 | +16.1% | -14.1 | 22 | 34 of 52 |
| 2012 | 27.83-38.67 | 52/0/0 | +63.4% | +20.1 | 51 | 51 of 52 |
| 2013 | 35.32-53.96 | 53/0/0 | +23.7% | -8.2 | 20 | 20 of 53 |
| 2014 | 48.86-57.22 | 5/0/46 | -11.8% | -24.7 | 0 | 46 of 51 |
| 2015 | 46.45-57.49 | 33/3/17 | +10.8% | -8.8 | 1 | 17 of 53 |
| 2016 | 37.43-57.39 | 18/5/29 | +27.2% | -8.9 | 14 | 39 of 52 |
| 2017 | 46.81-56.17 | 0/0/52 | +2.7% | -21.1 | 0 | 52 of 52 |
| 2018 | 38.63-54.77 | 43/0/9 | -7.0% | -27.4 | 0 | 9 of 52 |
| 2019 | 41.79-51.36 | 52/0/0 | +37.5% | -13.9 | 34 | 34 of 52 |
| 2020 | 24.38-52.61 | 53/0/0 | +75.6% | +56.6 | 52 | 52 of 53 |
| 2021 | 48.15-67.16 | 28/9/15 | +8.1% | +7.2 | 7 | 41 of 52 |
| 2022 | 59.03-76.95 | 48/0/4 | +16.7% | -18.2 | 5 | 6 of 52 |
| 2023 | 50.22-73.58 | 30/11/11 | +32.2% | -17.9 | 26 | 28 of 52 |
| 2024 | 65.95-88.23 | 0/0/51 | +22.1% | -13.6 | 9 | 40 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 480 | +24.1% | -8.2 | 34% |
| tier ACCUMULATE | 106 | +28.2% | -12.6 | 20% |
| tier WATCHLIST | 81 | +21.1% | -17.4 | 14% |
| tier AVOID | 219 | +2.8% | -20.6 | 7% |
| price below the EPP floor | 509 | +27.7% | -9.6 | 30% |
| price above the EPP floor | 377 | +7.9% | -17.5 | 16% |
| CHEAP on the highest EPS of the history | 252 | +33.2% | -4.7 | 44% |
| CHEAP on a lower EPS | 356 | +20.2% | -14.3 | 21% |
| label holds in every robustness variant | 686 | +18.8% | -13.2 | 27% |
| label changes in some variant | 200 | +13.1% | -13.0 | 14% |
