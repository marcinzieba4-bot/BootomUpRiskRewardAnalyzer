# STT retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 STT weekly dates from 2008-01-04 to 2009-12-31 (State Street Corporation, NYSE: STT). They are **labels and
hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's. The batch was scored only after its point-in-time
build, validation outputs, README section and firewall result were committed and pushed (3b61bcd71, 350846744, 31c411d84, c7de471f4), on 2026-12-25. Every date has its 6-month,
1-, 2- and 3-year horizons, dividends included. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat
the benchmark (SPY). The tables come from `retro/generators/stt/findings_tables.py 2008,2009`.

## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-31) | 53 | -41.7% | -46.7% to +37.7% | 2 | 0 | -35.8% | 2 |
| FY07E $4.55 (2008-01-04 to 2008-01-11) | 2 | -44.5% | -45.2% to -44.5% | 0 | 0 | -49.9% | 0 |
| FY08E $5.14 (2008-01-16 to 2008-12-31) | 51 | -41.6% | -46.7% to +37.7% | 2 | 0 | -34.8% | 2 |
| latest print Q3 2007 (2008-01-04 to 2008-01-11) | 2 | -44.5% | -45.2% to -44.5% | 0 | 0 | -49.9% | 0 |
| latest print Q4 2007 (2008-01-16 to 2008-04-11) | 13 | -42.8% | -46.7% to -38.8% | 0 | 0 | -46.4% | 0 |
| latest print Q1 2008 (2008-04-16 to 2008-07-11) | 13 | -42.1% | -46.2% to -31.7% | 0 | 0 | -33.8% | 0 |
| latest print Q2 2008 (2008-07-16 to 2008-10-10) | 13 | -43.6% | -46.3% to -9.0% | 0 | 0 | -36.0% | 0 |
| latest print Q3 2008 (2008-10-16 to 2008-12-31) | 12 | +13.7% | -10.5% to +37.7% | 2 | 0 | +5.9% | 2 |

3-year: none of 53 cleared the hurdle, none beat SPY; -53.5% to +19.7%. 1-year total returns: -75.2% to +29.2%. 2-year return less SPY: -45.8 to -16.6 points.
Deepest fall inside the two years: -82.5% to -66.4%.

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-12-31) | 52 | -2.1% | -41.7% to +183.1% | 15 | 7 | +0.4% | 15 |
| FY08E $5.14 (2009-01-09 to 2009-01-16) | 2 | +37.7% | +12.4% to +37.7% | 1 | 0 | +15.0% | 1 |
| FY09E $5.21 (2009-01-21 to 2009-01-30) | 2 | +183.1% | +99.8% to +183.1% | 2 | 2 | +145.2% | 2 |
| FY09E $4.82 (2009-02-06 to 2009-10-16) | 37 | -2.2% | -41.7% to +144.1% | 12 | 5 | -8.4% | 12 |
| FY09E $4.15 (2009-10-21 to 2009-12-31) | 11 | -2.7% | -14.2% to +5.4% | 0 | 0 | +1.2% | 0 |
| latest print Q3 2008 (2009-01-09 to 2009-01-16) | 2 | +37.7% | +12.4% to +37.7% | 1 | 0 | +15.0% | 1 |
| latest print Q4 2008 (2009-01-21 to 2009-04-17) | 13 | +77.6% | +27.5% to +183.1% | 12 | 7 | +66.4% | 12 |
| latest print Q1 2009 (2009-04-22 to 2009-07-17) | 13 | +0.3% | -9.9% to +37.0% | 2 | 0 | -6.9% | 2 |
| latest print Q2 2009 (2009-07-22 to 2009-10-16) | 13 | -35.0% | -41.7% to -9.1% | 0 | 0 | -18.1% | 0 |
| latest print Q3 2009 (2009-10-21 to 2009-12-31) | 11 | -2.7% | -14.2% to +5.4% | 0 | 0 | +1.2% | 0 |

3-year: 7 of 52 cleared, 4 beat SPY; -22.1% to +147.8%. 1-year total returns: -32.3% to +166.6%. 2-year return less SPY: -54.7 to +125.1 points.
Deepest fall inside the two years: -64.2% to -39.3%.

## What the labels suggest (hypotheses only)

- **One call on 105 dates, and it held on 17.** All 17 lie between 2008-11-21 and 2009-05-01. Seven beat SPY, all between 2009-01-21 and 2009-03-20. A series that never
  changes its mind says nothing about timing: the class carried no information here.
- **The distance under the floor did carry some.** Its rank correlation with the two-year return is -0.93, but the price's alone is -0.94, so the floor adds nothing the price does not show.

  | Price against the EPP floor | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|
  | above it | 13 | -44.1% | 0 | 0 |
  | 0-20% under | 25 | -43.3% | 0 | 0 |
  | 20-40% under | 36 | -9.1% | 0 | 0 |
  | 40-60% under | 23 | +18.9% | 9 | 0 |
  | more than 60% under | 8 | +95.7% | 8 | 7 |

- **The floor was set too high for the times.** It rested on earlier lows of 13-19x and on operating EPS goals. The stock traded at 3-5x in the worst weeks and at about 10x in late 2009.
- **The composites pointed the wrong way.** Rank correlation with the two-year return: proxy composite -0.60, adjusted gap -0.43. The gap was widest in 2008, when revenue still carried
  the acquisition, and narrow at the January 2009 low.
- **The conservative case ranked the dates best among the model's outputs (+0.70),** because it is mostly the price over an anchor that moved slowly.
- **The best date was 2009-01-21** ($17.07, +183%, 125 points ahead of SPY), the day after the Q4 2008 release, on a goal of flat EPS that the company cut two weeks later. The worst was
  2008-02-08 ($82.54, -47%).
- **BEAR was the scenario nearest to what happened on 104 of 105 dates.** Its EPS never falls, because operating EPS had not fallen in the ten years behind it.
- **The operating basis did not cause the misses.** At GAAP, with the goals unused, every class would have been the same.

**What could be used from this, once tested elsewhere:** treat "under the floor" as a scale, not a switch. Only prices 40% or more under it paid, and beating the benchmark took more than
60%. When a class has read the same for months, size by that distance and by whether the company's own goals are still being cut. These are one stock's results over two years with overlapping
windows, through one crisis, so they are weak evidence.

# 2010-2013 (209 dates)

Added on 2026-12-25 with the same rules, after the range's build, validation outputs, README section and firewall result were committed and pushed (b3f713d4d, 6a80cadcd). Every date has all four
horizons. Tables: `retro/generators/stt/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +6.7% | -12.1% to +40.0% | 1 | 1 | -2.4% | 1 |
| FY09E $4.15 (2010-01-08 to 2010-01-15) | 2 | +2.4% | -6.6% to +2.4% | 0 | 0 | -2.9% | 0 |
| FY10E $4.11 (2010-01-21 to 2010-12-31) | 50 | +7.4% | -12.1% to +40.0% | 1 | 1 | -1.7% | 1 |
| latest print Q3 2009 (2010-01-08 to 2010-01-15) | 2 | +2.4% | -6.6% to +2.4% | 0 | 0 | -2.9% | 0 |
| latest print Q4 2009 (2010-01-21 to 2010-04-16) | 13 | -4.9% | -12.1% to +1.9% | 0 | 0 | -10.9% | 0 |
| latest print Q1 2010 (2010-04-21 to 2010-07-16) | 13 | +12.1% | +4.3% to +40.0% | 1 | 1 | +7.0% | 1 |
| latest print Q2 2010 (2010-07-21 to 2010-10-15) | 13 | +13.9% | +6.4% to +18.1% | 0 | 0 | +7.6% | 0 |
| latest print Q3 2010 (2010-10-20 to 2010-12-31) | 11 | +4.4% | +1.0% to +13.8% | 0 | 0 | -5.8% | 0 |

3-year: 34 of 52 cleared the hurdle, 34 beat SPY; +11.7% to +107.5%. 1-year total returns: -18.3% to +41.2%. 2-year return less SPY: -39.2 to +1.4 points.
Deepest fall inside the two years: -39.3% to -39.3%.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-11-25) | 14 | +105.7% | +5.4% to +121.2% | 12 | 12 | +70.3% | 12 |
| class RICH, legacy tier WATCHLIST (2011-01-20 to 2011-04-15) | 13 | +29.7% | +15.7% to +40.9% | 4 | 12 | +1.4% | 1 |
| class FAIR, legacy tier WATCHLIST (2011-04-20 to 2011-12-23) | 14 | +50.3% | +27.5% to +79.1% | 11 | 14 | +11.5% | 5 |
| class FAIR, legacy tier ACCUMULATE (2011-06-10 to 2011-12-30) | 4 | +80.2% | +61.8% to +85.2% | 4 | 4 | +53.4% | 0 |
| class CHEAP, legacy tier WATCHLIST (2011-07-20 to 2011-07-20) | 1 | +66.9% | +66.9% to +66.9% | 1 | 1 | +23.5% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2011-07-29 to 2011-12-16) | 6 | +86.3% | +69.7% to +89.4% | 6 | 6 | +55.7% | 6 |
| FY10E $4.11 (2011-01-07 to 2011-01-14) | 2 | +9.7% | +5.4% to +9.7% | 0 | 0 | -7.4% | 0 |
| FY11E $3.09 (2011-01-20 to 2011-12-30) | 50 | +62.2% | +15.7% to +121.2% | 38 | 49 | +18.9% | 25 |
| latest print Q3 2010 (2011-01-07 to 2011-01-14) | 2 | +9.7% | +5.4% to +9.7% | 0 | 0 | -7.4% | 0 |
| latest print Q4 2010 (2011-01-20 to 2011-04-15) | 13 | +29.7% | +15.7% to +40.9% | 4 | 12 | +1.4% | 1 |
| latest print Q1 2011 (2011-04-20 to 2011-07-15) | 13 | +47.1% | +27.5% to +62.2% | 10 | 13 | +11.3% | 5 |
| latest print Q2 2011 (2011-07-20 to 2011-10-14) | 13 | +105.7% | +66.9% to +121.2% | 13 | 13 | +67.9% | 13 |
| latest print Q3 2011 (2011-10-19 to 2011-12-30) | 11 | +82.1% | +67.8% to +104.3% | 11 | 11 | +55.7% | 6 |

3-year: 43 of 52 cleared the hurdle, 45 beat SPY; +41.0% to +148.4%. 1-year total returns: -14.3% to +44.0%. 2-year return less SPY: -12.7 to +68.4 points.
Deepest fall inside the two years: -39.3% to -15.9%.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2012-01-06 to 2012-01-13) | 2 | +83.6% | +74.5% to +83.6% | 2 | 2 | +54.6% | 0 |
| class CHEAP, legacy tier BUY (2012-01-19 to 2012-10-12) | 33 | +68.7% | +45.8% to +83.9% | 33 | 33 | +62.8% | 33 |
| class CHEAP, legacy tier ACCUMULATE (2012-04-18 to 2012-12-28) | 15 | +71.9% | +42.1% to +80.4% | 15 | 15 | +54.0% | 15 |
| class FAIR, legacy tier BUY (2012-09-14 to 2012-09-21) | 2 | +76.0% | +73.4% to +76.0% | 2 | 2 | +57.5% | 0 |
| FY11E $3.09 (2012-01-06 to 2012-01-13) | 2 | +83.6% | +74.5% to +83.6% | 2 | 2 | +54.6% | 0 |
| FY12E $3.79 (2012-01-19 to 2012-12-28) | 50 | +71.1% | +42.1% to +83.9% | 50 | 50 | +56.9% | 48 |
| latest print Q3 2011 (2012-01-06 to 2012-01-13) | 2 | +83.6% | +74.5% to +83.6% | 2 | 2 | +54.6% | 0 |
| latest print Q4 2011 (2012-01-19 to 2012-04-13) | 13 | +61.2% | +45.8% to +83.9% | 13 | 13 | +59.1% | 13 |
| latest print Q1 2012 (2012-04-18 to 2012-07-13) | 13 | +58.0% | +42.1% to +68.7% | 13 | 13 | +55.5% | 13 |
| latest print Q2 2012 (2012-07-18 to 2012-10-12) | 13 | +76.0% | +69.6% to +82.1% | 13 | 13 | +64.5% | 11 |
| latest print Q3 2012 (2012-10-17 to 2012-12-28) | 11 | +76.4% | +55.6% to +80.4% | 11 | 11 | +54.9% | 11 |

3-year: 51 of 52 cleared the hurdle, 50 beat SPY; +49.1% to +102.3%. 1-year total returns: +20.0% to +75.8%. 2-year return less SPY: +4.6 to +41.0 points.
Deepest fall inside the two years: -16.1% to -15.7%.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2013-01-04 to 2013-04-26) | 16 | +35.8% | +26.0% to +63.1% | 10 | 2 | +24.7% | 15 |
| class FAIR, legacy tier ACCUMULATE (2013-01-18 to 2013-01-18) | 1 | +42.2% | +42.2% to +42.2% | 1 | 1 | +31.9% | 1 |
| class RICH, legacy tier WATCHLIST (2013-05-03 to 2013-05-10) | 2 | +34.4% | +34.2% to +34.4% | 2 | 1 | +22.2% | 0 |
| class RICH, legacy tier AVOID (2013-05-17 to 2013-12-31) | 34 | +8.5% | -6.2% to +25.5% | 0 | 0 | +9.6% | 34 |
| FY12E $3.79 (2013-01-04 to 2013-01-11) | 2 | +63.1% | +54.7% to +63.1% | 2 | 2 | +42.4% | 1 |
| FY13E $4.2 (2013-01-18 to 2013-12-31) | 51 | +17.9% | -6.2% to +42.2% | 11 | 2 | +12.3% | 49 |
| latest print Q3 2012 (2013-01-04 to 2013-01-11) | 2 | +63.1% | +54.7% to +63.1% | 2 | 2 | +42.4% | 1 |
| latest print Q4 2012 (2013-01-18 to 2013-04-12) | 13 | +32.2% | +26.0% to +42.2% | 7 | 1 | +24.0% | 13 |
| latest print Q1 2013 (2013-04-19 to 2013-07-12) | 13 | +25.0% | +13.5% to +36.9% | 4 | 1 | +14.0% | 11 |
| latest print Q2 2013 (2013-07-19 to 2013-10-18) | 14 | +9.4% | +1.6% to +19.1% | 0 | 0 | +11.7% | 14 |
| latest print Q3 2013 (2013-10-23 to 2013-12-31) | 11 | +2.4% | -6.2% to +6.8% | 0 | 0 | +4.7% | 11 |

3-year: 0 of 53 cleared the hurdle, 0 beat SPY; -16.9% to +39.0%. 1-year total returns: -1.8% to +53.4%. 2-year return less SPY: -21.8 to +17.8 points.
Deepest fall inside the two years: -19.9% to -16.1%.

## What the 2010-2013 labels suggest (hypotheses only)

- **The class did carry information here, against the hurdle:** 124 of 209 calls held.

  | Class | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY | Call held |
  |---|---|---|---|---|---|
  | CHEAP | 121 | +54.3% | 68 | 68 | 68 |
  | FAIR | 39 | +42.9% | 30 | 25 | 21 |
  | RICH | 49 | +16.6% | 6 | 13 | 35 |

- **CHEAP meant two different things.** In 2010 it held on 1 of 52 dates (median +6.7%); in 2011-2012 on 67 of 69 (median +73.5%). In 2010 the model valued the stock on $4.11, the last year's EPS on the old
  basis, while the company said its earnings without the accretion would be "only slightly above" $3.32 and GAAP came in at $3.09. The label was cheap against a year that was over.
- **The RICH calls of January to April 2011 failed (1 of 13 held).** They came from one-off losses inside the GAAP EPS of $3.09 and from a quarter's negative revenue growth, not from the price.
  So the change of EPS basis cost twice: a stale high anchor in 2010, then a depressed one in early 2011.
- **RICH on price worked.** From 2013-05-17 the tier was AVOID on all 34 dates: the calls all held, none cleared the hurdle and none beat SPY over two years.
- **The EPP floor no longer ranked the dates.** The rank correlation of the distance to it with the two-year return is -0.01 (it was -0.93 in 2008-2009); the adjusted gap's is +0.10, the price's -0.48.
  More than 20% under the floor was the worst zone (47 dates, 5 cleared), because all but a few of those dates were in 2010.
- **The best date was 2011-09-23** ($30.94, +121%, 66 points ahead of SPY), in the summer sell-off, at the 7th percentile of its own P/E. The worst was 2010-02-19 ($46.64, -12%), also CHEAP, at the 11th.
- **BULL was the scenario nearest to what happened on 116 dates,** BASE on 58, BEAR on 35. In 2008-2009 it had been BEAR on 104 of 105.

**What could be used from this, once tested elsewhere:** before acting on a CHEAP label, check the EPS under it. A label that rests on a year the company has already said it will not repeat was worth
little (2010); the same label on a reported, falling-price anchor was worth a lot (2011-2012). When a class jumps on a results day while the price hardly moves, treat it as an accounting change until
the one-offs are read. At a price 40% or more over its floor, this stock lagged the index. These are one stock's results over two years with overlapping windows, in a rising market, so they are weak evidence.

# 2014-2017 (208 dates)

Added on 2026-12-25 with the same rules, after the range's build, validation outputs, README section and firewall result were committed and pushed (4eebf9414, 36bf5f590, 2a16e9735). Every date has all four
horizons. Tables: `retro/generators/stt/findings_tables.py 2014,2015,2016,2017`.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 47 | -3.2% | -21.8% to +10.2% | 0 | 0 | -6.5% | 47 |
| class FAIR, legacy tier WATCHLIST (2014-03-14 to 2014-04-11) | 2 | -6.9% | -7.3% to -6.9% | 0 | 0 | +8.9% | 0 |
| class RICH, legacy tier WATCHLIST (2014-04-25 to 2014-05-16) | 2 | +0.3% | -1.5% to +0.3% | 0 | 0 | +7.5% | 2 |
| FY13E $4.2 (2014-01-10 to 2014-01-17) | 2 | -18.4% | -21.8% to -18.4% | 0 | 0 | -0.0% | 2 |
| FY14E $4.62 (2014-01-24 to 2014-12-26) | 49 | -3.0% | -20.6% to +10.2% | 0 | 0 | -5.5% | 47 |
| latest print Q3 2013 (2014-01-10 to 2014-01-17) | 2 | -18.4% | -21.8% to -18.4% | 0 | 0 | -0.0% | 2 |
| latest print Q4 2013 (2014-01-24 to 2014-04-17) | 13 | -11.8% | -16.9% to -5.2% | 0 | 0 | +5.2% | 11 |
| latest print Q1 2014 (2014-04-25 to 2014-07-18) | 13 | -3.9% | -20.6% to +0.9% | 0 | 0 | +0.1% | 13 |
| latest print Q2 2014 (2014-07-23 to 2014-10-17) | 13 | +0.3% | -13.4% to +9.5% | 0 | 0 | -11.3% | 13 |
| latest print Q3 2014 (2014-10-24 to 2014-12-26) | 10 | +3.2% | -3.6% to +10.2% | 0 | 0 | -17.4% | 10 |

3-year: none of 51 cleared the hurdle, 21 beat SPY; +13.8% to +52.0%. 1-year total returns: -17.2% to +25.1%. 2-year return less SPY: -29.7 to -3.5 points.
Deepest fall inside the two years: -37.2% to -27.4%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +20.2% | +2.7% to +56.3% | 15 | 26 | -2.7% | 27 |
| FY14E $4.62 (2015-01-02 to 2015-01-16) | 3 | +10.7% | +2.7% to +16.3% | 0 | 0 | -14.9% | 3 |
| FY15E $4.69 (2015-01-23 to 2015-02-20) | 5 | +7.5% | +5.2% to +12.3% | 0 | 0 | -12.7% | 5 |
| FY15E $4.57 (2015-02-27 to 2015-12-31) | 45 | +24.3% | +5.6% to +56.3% | 15 | 26 | +1.4% | 19 |
| latest print Q3 2014 (2015-01-02 to 2015-01-16) | 3 | +10.7% | +2.7% to +16.3% | 0 | 0 | -14.9% | 3 |
| latest print Q4 2014 (2015-01-23 to 2015-04-17) | 13 | +10.1% | +5.2% to +13.1% | 0 | 0 | -7.9% | 13 |
| latest print Q1 2015 (2015-04-24 to 2015-07-17) | 13 | +11.5% | +6.4% to +24.3% | 0 | 2 | -6.5% | 11 |
| latest print Q2 2015 (2015-07-24 to 2015-10-16) | 13 | +35.9% | +22.8% to +48.2% | 7 | 13 | +13.7% | 0 |
| latest print Q3 2015 (2015-10-23 to 2015-12-31) | 11 | +39.5% | +29.4% to +56.3% | 8 | 11 | +23.0% | 0 |

3-year: 3 of 53 cleared the hurdle, 17 beat SPY; -4.0% to +61.0%. 1-year total returns: -28.7% to +23.9%. 2-year return less SPY: -11.1 to +19.8 points.
Deepest fall inside the two years: -37.2% to -23.5%.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2016-01-08 to 2016-07-08) | 9 | +93.9% | +75.1% to +119.2% | 9 | 9 | +66.0% | 0 |
| class RICH, legacy tier AVOID (2016-02-19 to 2016-12-30) | 43 | +32.6% | -19.4% to +94.8% | 22 | 21 | +44.1% | 21 |
| FY15E $4.57 (2016-01-08 to 2016-01-22) | 3 | +100.6% | +75.1% to +100.7% | 3 | 3 | +59.5% | 0 |
| FY16E $4.47 (2016-01-28 to 2016-12-30) | 49 | +63.6% | -19.4% to +119.2% | 28 | 27 | +53.3% | 21 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +100.6% | +75.1% to +100.7% | 3 | 3 | +59.5% | 0 |
| latest print Q4 2015 (2016-01-28 to 2016-04-22) | 13 | +86.1% | +66.1% to +119.2% | 13 | 13 | +59.8% | 0 |
| latest print Q1 2016 (2016-04-28 to 2016-07-22) | 13 | +68.8% | +52.9% to +84.1% | 13 | 13 | +64.9% | 0 |
| latest print Q2 2016 (2016-07-28 to 2016-10-21) | 13 | +27.8% | +7.5% to +37.8% | 2 | 1 | +39.6% | 11 |
| latest print Q3 2016 (2016-10-27 to 2016-12-30) | 10 | -4.2% | -19.4% to +4.1% | 0 | 0 | +19.6% | 10 |

3-year: none of 52 cleared the hurdle, none beat SPY; -20.5% to +46.9%. 1-year total returns: +19.6% to +73.6%. 2-year return less SPY: -35.8 to +62.7 points.
Deepest fall inside the two years: -47.0% to -15.6%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | -17.5% | -42.7% to -0.7% | 0 | 0 | -18.9% | 52 |
| FY16E $4.47 (2017-01-06 to 2017-01-20) | 3 | -15.1% | -18.0% to -5.5% | 0 | 0 | +9.6% | 3 |
| FY17E $4.97 (2017-01-26 to 2017-12-29) | 49 | -21.0% | -42.7% to -0.7% | 0 | 0 | -22.3% | 49 |
| latest print Q3 2016 (2017-01-06 to 2017-01-20) | 3 | -15.1% | -18.0% to -5.5% | 0 | 0 | +9.6% | 3 |
| latest print Q4 2016 (2017-01-26 to 2017-04-21) | 13 | -6.5% | -13.0% to -0.7% | 0 | 0 | +6.2% | 13 |
| latest print Q1 2017 (2017-04-27 to 2017-07-21) | 13 | -30.1% | -36.2% to -15.5% | 0 | 0 | -13.8% | 13 |
| latest print Q2 2017 (2017-07-27 to 2017-10-20) | 13 | -37.7% | -42.7% to -31.2% | 0 | 0 | -28.4% | 13 |
| latest print Q3 2017 (2017-10-24 to 2017-12-29) | 10 | -16.1% | -28.6% to -14.6% | 0 | 0 | -34.0% | 10 |

3-year: none of 52 cleared the hurdle, none beat SPY; -32.5% to +11.3%. 1-year total returns: -36.8% to +46.9%. 2-year return less SPY: -65.2 to -20.9 points.
Deepest fall inside the two years: -56.7% to -47.0%.

## What the 2014-2017 labels suggest (hypotheses only)

- **RICH on 206 of 208 dates, and it held on 149.** It held on all 49 RICH dates of 2014 and all 52 of 2017, but on only 27 of 53 in 2015 and 21 of 52 in 2016. The class never moved, so it could not
  tell the good weeks from the bad ones.

  | Price above the EPP floor | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY | Call held |
  |---|---|---|---|---|---|
  | under 20% | 2 | +119.2% | 2 | 2 | 0 |
  | 20-40% | 29 | +75.1% | 25 | 25 | 3 |
  | 40-60% | 80 | +3.1% | 18 | 20 | 58 |
  | 60-80% | 67 | +5.6% | 1 | 9 | 58 |
  | 80% or more | 30 | -31.2% | 0 | 0 | 30 |

- **The distance to the floor ranked the dates again** (rank correlation with the two-year return -0.63), as did the P/E (-0.64) and the price alone (-0.71). The adjusted gap hardly did (+0.23).
- **The tier marked the best window, though the class did not.** Nine dates between 2016-01-08 and 2016-07-08 were RICH with tier WATCHLIST instead of AVOID: all nine cleared the hurdle and beat SPY (median +93.9%). In 2014 the
  same pair meant nothing (two dates, about 0%).
- **Every date under 13x earnings cleared the hurdle** (15 of 15, median +91.5%); no date at 17x or more did (58, median -16.7%). All 46 dates that cleared lie between 2015-09-04 and 2016-08-05.
- **Why the model missed early 2016:** falling quarterly revenue was carried forward as the growth rate, BEAR was fixed at -26.7% a year by the 2008-2009 step, and the floor rested on the lows of the crisis.
- **The best date was 2016-01-28** ($51.98, +119%, 63 points ahead of SPY), the day after the Q4 2015 release. The worst was 2017-08-25 ($93.47, -43%), at the 99th percentile of its own P/E.
- **BULL was the scenario nearest to what happened on 95 dates,** BASE on 91, XBULL on 18, BEAR on 4.

**What could be used from this, once tested elsewhere:** when a class has read RICH for years, look at the multiple inside it. For this stock, under 13x and within 40% of the floor was the time to buy even with revenue falling, and 17x
or more was the time to be out. A move from AVOID to WATCHLIST at a low multiple may be worth a second look. These are one stock's results over two years with overlapping windows, and the good dates are one
episode, so they are weak evidence.

# 2018-2021 (209 dates)

Added on 2026-12-25 with the same rules, after the range's build, validation outputs, README section and firewall result were committed and pushed (f07889c90, 739fc418b, c8b70c7f1). Every date has all four
horizons. Tables: `retro/generators/stt/findings_tables.py 2018,2019,2020,2021`.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-10-05) | 34 | -27.2% | -51.9% to -14.8% | 0 | 0 | -35.4% | 34 |
| class FAIR, legacy tier WATCHLIST (2018-06-29 to 2018-11-30) | 10 | -12.6% | -30.2% to +2.6% | 0 | 0 | -20.9% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2018-10-26 to 2018-10-26) | 1 | +1.7% | +1.7% to +1.7% | 0 | 0 | +0.4% | 0 |
| class FAIR, legacy tier ACCUMULATE (2018-11-02 to 2018-11-23) | 3 | +3.0% | -9.0% to +3.7% | 0 | 0 | -7.5% | 0 |
| class CHEAP, legacy tier BUY (2018-12-07 to 2018-12-28) | 4 | +23.0% | +17.6% to +23.6% | 0 | 0 | +3.9% | 0 |
| FY17E $4.97 (2018-01-05 to 2018-01-19) | 3 | -19.8% | -20.3% to -15.5% | 0 | 0 | -39.6% | 3 |
| FY18E $6.41 (2018-01-24 to 2018-12-28) | 49 | -24.3% | -51.9% to +23.6% | 0 | 0 | -30.6% | 31 |
| latest print Q3 2017 (2018-01-05 to 2018-01-19) | 3 | -19.8% | -20.3% to -15.5% | 0 | 0 | -39.6% | 3 |
| latest print Q4 2017 (2018-01-24 to 2018-04-13) | 12 | -30.5% | -51.9% to -17.1% | 0 | 0 | -37.1% | 12 |
| latest print Q1 2018 (2018-04-20 to 2018-07-13) | 13 | -32.7% | -41.1% to -25.5% | 0 | 0 | -35.8% | 10 |
| latest print Q2 2018 (2018-07-20 to 2018-10-12) | 13 | -21.4% | -28.0% to -12.1% | 0 | 0 | -23.9% | 9 |
| latest print Q3 2018 (2018-10-19 to 2018-12-28) | 11 | +3.0% | -9.0% to +23.6% | 0 | 0 | -5.0% | 0 |

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-11-22) | 46 | +49.6% | +4.4% to +88.4% | 30 | 20 | +21.2% | 30 |
| class CHEAP, legacy tier ACCUMULATE (2019-01-11 to 2019-11-29) | 2 | +29.7% | +22.7% to +29.7% | 0 | 0 | +11.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2019-12-06 to 2019-12-27) | 4 | +22.3% | +19.0% to +27.0% | 0 | 0 | +7.5% | 4 |
| FY18E $6.41 (2019-01-04 to 2019-01-11) | 2 | +22.7% | +18.9% to +22.7% | 0 | 0 | +2.1% | 0 |
| FY19E $7.22 (2019-01-18 to 2019-12-27) | 50 | +43.5% | +4.4% to +88.4% | 30 | 20 | +17.5% | 34 |
| latest print Q3 2018 (2019-01-04 to 2019-01-11) | 2 | +22.7% | +18.9% to +22.7% | 0 | 0 | +2.1% | 0 |
| latest print Q4 2018 (2019-01-18 to 2019-04-18) | 14 | +20.8% | +4.4% to +35.1% | 1 | 0 | -5.6% | 1 |
| latest print Q1 2019 (2019-04-24 to 2019-07-12) | 12 | +54.4% | +28.9% to +64.9% | 10 | 9 | +29.8% | 10 |
| latest print Q2 2019 (2019-07-19 to 2019-10-11) | 13 | +62.1% | +39.5% to +88.4% | 13 | 9 | +36.1% | 13 |
| latest print Q3 2019 (2019-10-18 to 2019-12-27) | 11 | +37.3% | +19.0% to +56.4% | 6 | 2 | +12.9% | 10 |

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2020-01-03 to 2020-12-31) | 7 | +14.2% | +7.6% to +29.1% | 0 | 3 | +5.8% | 3 |
| class RICH, legacy tier AVOID (2020-01-17 to 2020-02-14) | 4 | +30.9% | +25.2% to +32.2% | 1 | 0 | +11.3% | 3 |
| class FAIR, legacy tier WATCHLIST (2020-01-31 to 2020-01-31) | 1 | +29.5% | +29.5% to +29.5% | 0 | 0 | +15.8% | 1 |
| class FAIR, legacy tier ACCUMULATE (2020-02-21 to 2020-02-21) | 1 | +26.6% | +26.6% to +26.6% | 0 | 0 | +15.3% | 1 |
| class CHEAP, legacy tier BUY (2020-02-28 to 2020-11-06) | 36 | +19.2% | +0.2% to +99.7% | 9 | 6 | +36.5% | 12 |
| class RICH, legacy tier BUY (2020-10-16 to 2020-12-18) | 4 | +17.8% | -1.5% to +24.7% | 0 | 3 | +14.7% | 1 |
| FY19E $7.22 (2020-01-03 to 2020-01-10) | 2 | +29.1% | +24.1% to +29.1% | 0 | 0 | +8.0% | 2 |
| FY20E $6.17 (2020-01-17 to 2020-12-31) | 51 | +18.2% | -1.5% to +99.7% | 10 | 12 | +31.0% | 19 |
| latest print Q3 2019 (2020-01-03 to 2020-01-10) | 2 | +29.1% | +24.1% to +29.1% | 0 | 0 | +8.0% | 2 |
| latest print Q4 2019 (2020-01-17 to 2020-04-09) | 13 | +32.2% | +25.2% to +99.7% | 7 | 2 | +31.0% | 11 |
| latest print Q1 2020 (2020-04-17 to 2020-07-10) | 13 | +20.6% | +1.0% to +37.0% | 2 | 0 | +44.0% | 2 |
| latest print Q2 2020 (2020-07-17 to 2020-10-09) | 13 | +13.4% | +0.2% to +20.2% | 0 | 1 | +27.2% | 1 |
| latest print Q3 2020 (2020-10-16 to 2020-12-31) | 12 | +14.7% | -1.5% to +34.6% | 1 | 9 | +14.4% | 5 |

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2021-01-08 to 2021-06-18) | 6 | +10.5% | -3.4% to +19.6% | 0 | 4 | -5.7% | 2 |
| class CHEAP, legacy tier BUY (2021-01-20 to 2021-02-26) | 6 | +32.2% | +15.9% to +36.2% | 3 | 6 | +2.8% | 6 |
| class RICH, legacy tier WATCHLIST (2021-03-12 to 2021-08-06) | 16 | -9.0% | -17.9% to +0.8% | 0 | 0 | -12.7% | 16 |
| class FAIR, legacy tier WATCHLIST (2021-07-16 to 2021-12-31) | 16 | -13.6% | -24.0% to -9.6% | 0 | 0 | -14.5% | 3 |
| class RICH, legacy tier AVOID (2021-08-13 to 2021-11-12) | 8 | -23.3% | -31.2% to -13.6% | 0 | 0 | -19.4% | 8 |
| FY20E $6.17 (2021-01-08 to 2021-01-15) | 2 | +13.4% | +10.5% to +13.4% | 0 | 2 | -1.6% | 0 |
| FY21E $6.7 (2021-01-20 to 2021-12-31) | 50 | -12.0% | -31.2% to +36.2% | 3 | 8 | -13.3% | 35 |
| latest print Q3 2020 (2021-01-08 to 2021-01-15) | 2 | +13.4% | +10.5% to +13.4% | 0 | 2 | -1.6% | 0 |
| latest print Q4 2020 (2021-01-20 to 2021-04-09) | 12 | +19.6% | -11.2% to +36.2% | 3 | 7 | -1.7% | 11 |
| latest print Q1 2021 (2021-04-16 to 2021-07-09) | 13 | -8.3% | -17.9% to +5.3% | 0 | 1 | -11.6% | 12 |
| latest print Q2 2021 (2021-07-16 to 2021-10-15) | 14 | -14.4% | -25.4% to -9.6% | 0 | 0 | -13.9% | 7 |
| latest print Q3 2021 (2021-10-19 to 2021-12-31) | 11 | -19.3% | -31.2% to -10.1% | 0 | 0 | -20.7% | 5 |
## What the 2018-2021 labels suggest (hypotheses only)

- **The class separated the dates, unlike 2008-2009 and 2014-2017, when it hardly moved.** The three-year horizon was weaker: only 14 of 209 dates cleared its hurdle and 8 beat SPY.

  | Class | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY | Call held |
  |---|---|---|---|---|---|
  | CHEAP | 95 | +29.8% | 42 | 32 | 48 |
  | FAIR | 31 | -12.6% | 0 | 0 | 5 |
  | RICH | 83 | -15.7% | 1 | 10 | 71 |

- **The distance to the floor ranked the dates best** (rank correlation with the two-year return -0.91), level with the P/E (-0.91) and ahead of the price (-0.88). The adjusted gap did less (+0.65).

  | Price against the EPP floor | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY | Call held |
  |---|---|---|---|---|---|
  | at or under it | 60 | +41.5% | 36 | 24 | 37 |
  | up to 20% above | 56 | +16.1% | 6 | 14 | 19 |
  | 20-40% above | 59 | -12.4% | 1 | 4 | 39 |
  | 40% or more above | 34 | -30.4% | 0 | 0 | 29 |

- **Where class and tier disagreed, neither was right.** On 21 dates of 2019-2021 the class was RICH and the tier BUY or ACCUMULATE: median +14.7%, none cleared the hurdle, 10 beat SPY. RICH with AVOID or WATCHLIST held on
  61 of 62 dates (median -21.8%).
- **CHEAP came too early twice.** The 22 CHEAP dates from October 2018 to April 2019 cleared once, although the price stood near or under the floor: the stock went on from $65-73 to $50 in August 2019. From May 2020 on, 25 of 27 did not clear, as their
  two years ended in the falling market of 2022.
- **Under 9x earnings, 28 of 29 dates cleared the hurdle** (median +58.8%). At 13x or more, none of 61 did.
- **Against the index the case is thinner.** Only 32 of 95 CHEAP dates beat SPY, because the index itself rose fast.
- **The best date was 2020-03-20** ($46.67, +99.7%, level with SPY). The worst was 2018-03-23 ($97.71, -51.9%), whose two years ended at the low of the pandemic.
- **BASE was the scenario nearest to what happened on 141 dates,** BEAR on 63, BULL on 5, XBULL on none.

**What could be used from this, once tested elsewhere:** buy under the floor and under about 9x earnings, stand aside above 13x or 20% over the floor, and treat a RICH class with a BUY tier as no signal. The first CHEAP reading in a falling
market was several months early, so buying in steps rather than at once is worth testing (it was not tested here). These are one stock's results over two years with overlapping windows, and most good dates fall in two episodes
(May to November 2019, March and April 2020), so they are weak evidence. The class also rests on the choice of EPS: at GAAP 52 dates read differently.

# 2022-2026 (259 dates)

Added on 2026-12-25 with the same rules, after the range's build, validation outputs, README section and firewall result were committed and pushed (66e46ece9, b0747203f, a79a6691e). Only completed closes are used, the last
of 2026-12-24. **155 dates have a two-year result** (to 2024-12-20) and 103 a three-year one; 52 have only one year (to 2025-12-19) and 52 have none. Tables: `retro/generators/stt/findings_tables.py 2022,2023,2024`.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-01-14) | 2 | -18.1% | -21.4% to -18.1% | 0 | 0 | -27.2% | 2 |
| class FAIR, legacy tier WATCHLIST (2022-01-20 to 2022-01-28) | 2 | -14.1% | -14.4% to -14.1% | 0 | 0 | -21.5% | 0 |
| class RICH, legacy tier WATCHLIST (2022-02-04 to 2022-02-11) | 2 | -20.6% | -21.5% to -20.6% | 0 | 0 | -26.0% | 2 |
| class FAIR, legacy tier ACCUMULATE (2022-02-18 to 2022-03-25) | 4 | -11.4% | -17.0% to -10.9% | 0 | 0 | -19.6% | 0 |
| class CHEAP, legacy tier BUY (2022-03-04 to 2022-11-18) | 34 | +24.4% | -4.4% to +57.7% | 7 | 0 | +6.2% | 7 |
| class RICH, legacy tier BUY (2022-08-12 to 2022-12-30) | 8 | +33.1% | +10.5% to +36.7% | 6 | 0 | +3.0% | 2 |
| FY21E $6.7 (2022-01-07 to 2022-01-14) | 2 | -18.1% | -21.4% to -18.1% | 0 | 0 | -27.2% | 2 |
| FY22E $7.44 (2022-01-20 to 2022-12-30) | 50 | +22.0% | -21.5% to +57.7% | 13 | 0 | +3.1% | 11 |
| latest print Q3 2021 (2022-01-07 to 2022-01-14) | 2 | -18.1% | -21.4% to -18.1% | 0 | 0 | -27.2% | 2 |
| latest print Q4 2021 (2022-01-20 to 2022-04-08) | 12 | -11.4% | -21.5% to -1.8% | 0 | 0 | -19.6% | 2 |
| latest print Q1 2022 (2022-04-14 to 2022-07-08) | 13 | +17.9% | +6.8% to +24.8% | 0 | 0 | +6.7% | 0 |
| latest print Q2 2022 (2022-07-15 to 2022-10-14) | 14 | +30.0% | +10.5% to +57.7% | 5 | 0 | +6.5% | 6 |
| latest print Q3 2022 (2022-10-19 to 2022-12-30) | 11 | +33.1% | +25.9% to +50.0% | 8 | 0 | +3.3% | 3 |

3-year: 32 of 52 cleared the hurdle, 21 beat SPY; -0.8% to +103.4%. 1-year total returns: -18.3% to +23.4%. 2-year return less SPY: -38.2 to -8.0 points.
Deepest fall inside the two years: -42.3% to -33.1%.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2023-01-06 to 2023-12-29) | 7 | +73.8% | +20.5% to +77.3% | 5 | 5 | +35.1% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2023-01-20 to 2023-01-20) | 1 | +22.4% | +22.4% to +22.4% | 0 | 0 | -2.1% | 0 |
| class RICH, legacy tier WATCHLIST (2023-01-27 to 2023-03-03) | 5 | +13.8% | +11.9% to +16.6% | 0 | 0 | -8.3% | 5 |
| class FAIR, legacy tier ACCUMULATE (2023-02-24 to 2023-02-24) | 1 | +19.4% | +19.4% to +19.4% | 0 | 0 | -2.4% | 0 |
| class CHEAP, legacy tier BUY (2023-03-10 to 2023-11-24) | 38 | +58.0% | +7.6% to +95.4% | 31 | 28 | +31.3% | 31 |
| FY22E $7.44 (2023-01-06 to 2023-01-13) | 2 | +28.9% | +20.5% to +28.9% | 0 | 0 | +1.4% | 2 |
| FY23E $7.41 (2023-01-20 to 2023-12-29) | 50 | +56.9% | +7.6% to +95.4% | 36 | 33 | +30.0% | 36 |
| latest print Q3 2022 (2023-01-06 to 2023-01-13) | 2 | +28.9% | +20.5% to +28.9% | 0 | 0 | +1.4% | 2 |
| latest print Q4 2022 (2023-01-20 to 2023-04-14) | 13 | +15.6% | +7.6% to +37.3% | 1 | 0 | -2.1% | 6 |
| latest print Q1 2023 (2023-04-18 to 2023-07-07) | 12 | +48.6% | +16.1% to +56.4% | 10 | 8 | +24.6% | 10 |
| latest print Q2 2023 (2023-07-14 to 2023-10-13) | 14 | +72.2% | +56.9% to +88.5% | 14 | 14 | +38.2% | 14 |
| latest print Q3 2023 (2023-10-19 to 2023-12-29) | 11 | +76.8% | +67.8% to +95.4% | 11 | 11 | +45.3% | 6 |

3-year (51 dates so far): 48 cleared the hurdle, 41 beat SPY; +48.6% to +199.2%. 1-year total returns: -18.5% to +48.1%. 2-year return less SPY: -39.7 to +29.9 points.
Deepest fall inside the two years: -33.1% to -21.4%.

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2024-01-05 to 2024-04-05) | 6 | +77.9% | +65.5% to +81.9% | 6 | 6 | +45.8% | 0 |
| class FAIR, legacy tier BUY (2024-01-26 to 2024-01-26) | 1 | +78.0% | +78.0% to +78.0% | 1 | 1 | +42.7% | 0 |
| class CHEAP, legacy tier BUY (2024-02-02 to 2024-11-22) | 28 | +103.4% | +66.1% to +145.2% | 28 | 28 | +61.1% | 28 |
| class RICH, legacy tier ACCUMULATE (2024-07-17 to 2024-09-13) | 6 | +130.3% | +121.3% to +140.9% | 6 | 6 | +65.5% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2024-08-02 to 2024-12-20) | 5 | +72.5% | +60.9% to +135.5% | 5 | 5 | +59.2% | 5 |
| class FAIR, legacy tier ACCUMULATE (2024-08-16 to 2024-08-16) | 1 | +144.1% | +144.1% to +144.1% | 1 | 1 | +69.5% | 0 |
| class RICH, legacy tier WATCHLIST (2024-09-20 to 2024-10-11) | 4 | +112.9% | +102.1% to +113.9% | 4 | 4 | +65.9% | 0 |
| FY23E $7.41 (2024-01-05 to 2024-01-12) | 2 | +81.9% | +77.9% to +81.9% | 2 | 2 | +38.6% | 0 |
| FY24E $7.66 (2024-01-19 to 2024-12-20) | 49 | +103.4% | +60.9% to +145.2% | 49 | 49 | +60.7% | 33 |
| latest print Q3 2023 (2024-01-05 to 2024-01-12) | 2 | +81.9% | +77.9% to +81.9% | 2 | 2 | +38.6% | 0 |
| latest print Q4 2023 (2024-01-19 to 2024-04-05) | 12 | +78.2% | +65.5% to +92.7% | 12 | 12 | +48.8% | 7 |
| latest print Q1 2024 (2024-04-12 to 2024-07-12) | 14 | +114.2% | +92.2% to +145.2% | 14 | 14 | +62.3% | 14 |
| latest print Q2 2024 (2024-07-17 to 2024-10-11) | 13 | +129.3% | +102.1% to +144.3% | 13 | 13 | +65.9% | 2 |
| latest print Q3 2024 (2024-10-16 to 2024-12-20) | 10 | +81.6% | +60.9% to +93.0% | 10 | 10 | +61.1% | 10 |

No three-year result yet. 1-year total returns: +4.5% to +53.8%. 2-year return less SPY: +27.8 to +105.9 points. Deepest fall inside the two years: -26.3% on every date.

## 2025 and 2026 (104 dates with no two-year result yet, the last of 2024 among them)

One year on, the 52 dates from 2024-12-27 to 2025-12-19 all rose and all beat SPY: 17 CHEAP dates by +38.6% at the median and 29 RICH dates by +60.7% (calendar 2025). The 51 dates of 2026 are all RICH and open. An open window is no result: the
RICH calls of 2025 and 2026 can still be right or wrong.

## What the 2022-2024 labels suggest (hypotheses only)

- **CHEAP did well, RICH and FAIR did not.** After the first months of 2022 the stock rose through every window, so any call to stay out was wrong.

  | Class | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY | Call held |
  |---|---|---|---|---|---|
  | CHEAP | 106 | +57.3% | 71 | 61 | 71 |
  | FAIR | 9 | -11.4% | 2 | 2 | 0 |
  | RICH | 40 | +66.7% | 27 | 21 | 13 |

- **RICH dates returned more than CHEAP ones at the median.** 27 of the 40 were RICH with tier BUY or ACCUMULATE: the P/E was low and the class came from slow or shrinking quarterly revenue alone. Those 27 returned +73.8% at the median
  and 23 cleared the hurdle. The 21 RICH dates with shrinking revenue returned +65.5%. The UNP rule, which carries one quarter's growth two years forward, misread this company at its turning points.
- **The distance to the floor ranked the dates inside 2022 (-0.79) and 2023 (-0.69), hardly in 2024 (-0.21), and not at all across the three years (+0.02):** later dates did better at any price.
- **Three phases.** The 14 dates to 2022-04-08, at 10.8x to 15.5x, lost 13.4% at the median and none cleared. The 53 from there to 2023-04-14 gained 24.4%, 14 cleared and none beat SPY. The 64 from October 2023 on gained 88.7%, and all of them cleared the
  hurdle and beat SPY.
- **The loss on securities in Q3 2023 made two errors that happened to cost differently:** as a bad quarter it turned dates RICH before the best returns; as a low base a year later it turned dates CHEAP, and those held (10 of 10).
- **The best date was 2024-06-14** ($70.91, +145.2%, 106 points ahead of SPY). The worst was 2022-02-11 ($99.17, -21.5%).
- **BASE was the scenario nearest to what happened on 64 dates,** BULL on 41, BEAR on 27, XBULL on 23.

**What could be used from this, once tested elsewhere:** when the class says RICH but the tier says BUY or ACCUMULATE at a multiple under the stock's own median, look at why. If one weak quarter is the only reason, the warning was worth little here. In
2018-2021 the same pair had been no signal at all. These are one stock's results, with overlapping windows and one long rise, so they are weak evidence.

# Across 2008-2026 (990 dates)

Written on 2026-12-25 when the last range was scored. Tables: `python3 retro/tools/all_years_summary.py STT --tables`; `--check` proves they match the archive. 886 dates have a two-year result (to 2024-12-20). "The same call on every date" is the share
that would have been right had the label been given on all 886.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 427 | 204 (48%) | 39% | +28.4% | -12.7 | 39% |
| FAIR | 81 | 26 (32%) | 32% | +26.7% | -10.3 | 33% |
| RICH | 378 | 268 (71%) | 60% | +5.8% | -13.6 | 26% |
| All | 886 | 498 (56%) |  | +16.3% | -12.9 | 33% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 31.78-83.97 | 53/0/0 | -41.7% | -30.6 | 2 | 2 of 53 |
| 2009 | 17.07-55.17 | 52/0/0 | -2.2% | -32.8 | 15 | 15 of 52 |
| 2010 | 32.81-47.22 | 52/0/0 | +6.6% | -17.8 | 1 | 1 of 52 |
| 2011 | 30.94-49.99 | 21/18/13 | +60.0% | +25.9 | 38 | 25 of 52 |
| 2012 | 39.06-46.41 | 48/4/0 | +71.5% | +23.9 | 52 | 48 of 52 |
| 2013 | 49.39-73.39 | 0/17/36 | +19.1% | -12.0 | 13 | 50 of 53 |
| 2014 | 63.19-79.90 | 0/2/49 | -3.2% | -16.1 | 0 | 49 of 51 |
| 2015 | 64.73-80.64 | 0/0/53 | +20.2% | -0.6 | 15 | 27 of 53 |
| 2016 | 51.98-80.53 | 0/0/52 | +65.3% | +29.9 | 31 | 21 of 52 |
| 2017 | 76.58-99.26 | 0/0/52 | -17.8% | -43.1 | 0 | 52 of 52 |
| 2018 | 60.17-112.71 | 5/13/34 | -23.4% | -43.3 | 0 | 34 of 52 |
| 2019 | 49.96-80.12 | 48/0/4 | +40.7% | -8.2 | 30 | 34 of 52 |
| 2020 | 46.67-82.56 | 36/2/15 | +19.2% | -10.4 | 10 | 21 of 53 |
| 2021 | 70.00-99.07 | 6/16/30 | -11.8% | -15.1 | 3 | 35 of 52 |
| 2022 | 60.81-103.77 | 34/6/12 | +21.9% | -20.7 | 13 | 13 of 52 |
| 2023 | 62.93-92.58 | 39/1/12 | +54.6% | +10.4 | 36 | 38 of 52 |
| 2024 | 70.91-100.46 | 33/2/16 | +102.1% | +59.1 | 51 | 33 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 424 | +26.9% | -13.4 | 37% |
| tier ACCUMULATE | 68 | +52.3% | +11.1 | 66% |
| tier WATCHLIST | 117 | +25.1% | -8.8 | 38% |
| tier AVOID | 277 | -0.7% | -16.6 | 17% |
| price below the EPP floor | 288 | +24.4% | -14.2 | 36% |
| price above the EPP floor | 598 | +12.8% | -12.5 | 32% |
| CHEAP on the highest EPS of the history | 177 | +25.1% | -17.6 | 31% |
| CHEAP on a lower EPS | 250 | +30.6% | -7.9 | 45% |
| label holds in every robustness variant | 541 | +10.2% | -14.9 | 27% |
| label changes in some variant | 345 | +28.7% | -7.9 | 43% |

**What the whole record says**

- **The calls were right on 56% of dates, but the stock lost to the index.** It returned +16.3% over two years at the median, 12.9 points behind SPY, and beat it on a third of dates. Any rule that only decides when to own State Street starts from
  that handicap.
- **RICH was the more useful label:** right on 71% of its dates, against 60% for the same call on every date. CHEAP: 48% against 39%. FAIR told nothing (32% against 32%).
- **AVOID carried the RICH result.** RICH with AVOID (277 dates in nine years) returned -0.7% at the median and beat SPY on 17%. RICH with any other tier (101 dates) returned +25.9% and beat SPY on 52%.
- **Buying cheap worked by the calendar, not by the label.** CHEAP failed in 2008-2010 (18 of 157 calls held) and held in 2012, 2019, 2023 and 2024. In 2008-2010 the floor was built on operating EPS from before the crisis, with lows of 13-19x.
- **Price and P/E ranked the dates inside 16 of 17 years** (all but 2014), and the distance to the floor did the same. The adjusted gap managed 10 of 17, and the proxy composite pointed the wrong way in 11. For this company the growth side of the
  model subtracted.

  | P/E on the EPS in use | Dates | Years | Median 2-yr return | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|---|
  | under 8x | 42 | 5 | +57.2% | 81% | 57% |
  | 8-10x | 171 | 9 | +31.0% | 48% | 36% |
  | 10-12x | 216 | 13 | +22.5% | 43% | 44% |
  | 12-14x | 159 | 12 | +11.9% | 43% | 39% |
  | 14-16x | 158 | 10 | +3.6% | 21% | 28% |
  | 16x or more | 140 | 7 | -4.4% | 1% | 6% |

- **A label that holds in every robustness variant was no safer** (56% right, against 57% for labels that change).
- **The EPS basis matters as much as any rule.** GAAP to FY2016 and the company's figure from FY2017 set the floor, the anchor and the best two-year run. In 2018-2021 and 2022-2026 GAAP would have moved 52 and 60 classes, all towards RICH.

**What could be used, once tested on other custody banks and asset managers:**
1. **Treat 16x or more as a reason to stay out:** 1 of 140 dates cleared the hurdle, in seven different years. It is the strongest line in the record.
2. **Under 8x to 10x, buy in steps.** The odds were good, but 2008 and the autumn of 2018 show that a low multiple on last year's EPS can be months or years early.
3. **Take RICH seriously only when the tier says AVOID.** RICH with a BUY tier was close to a coin toss.
4. **Compare with the index first.** Even at 8-10x the stock beat SPY on only 36% of dates.

**Where the last date stands (2026-12-18, $154.68):** RICH, AVOID, 15.0x the $10.30 of FY2025. In the past, 14-16x returned +3.6% over two years at the median. The EPS in use is a year old, though, and the company earned $10.17 excluding notable items in the first nine
months of 2026. On the last four quarters ($13.15) the multiple is 11.8x, a level that did much better. The Q4 2026 release in January settles which reading applies.

**Limits.** The windows overlap: 886 weekly dates hold about eight separate two-year periods of one stock. Every threshold above was read off the results it describes. None of it is an input to any model.
