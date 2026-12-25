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
