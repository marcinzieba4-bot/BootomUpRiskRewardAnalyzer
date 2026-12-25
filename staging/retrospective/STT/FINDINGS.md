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
