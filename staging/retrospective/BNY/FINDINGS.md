# BNY retrospective findings (hindsight)

The first part covers 2008-2009, the parts headed "2010-2013", "2014-2017" and "2018-2021" the next ranges. Patterns seen in `outcome.json` for the 105 BNY weekly dates from 2008-01-04 to 2009-12-31 (The Bank of New York Mellon Corporation, NYSE: BK). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (e69682036, 3bdb90723, b95182b7d), on 2026-12-25. Every date has its
6-month, 1-, 2- and 3-year horizons, dividends included. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the
hurdle or beat the benchmark (SPY). The tables come from `retro/generators/bny/findings_tables.py 2008,2009`.

## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-31) | 53 | -26.5% | -39.0% to +17.9% | 0 | 0 | -25.9% | 0 |
| FY07E $2.14 (2008-01-04 to 2008-01-11) | 2 | -34.4% | -38.2% to -34.4% | 0 | 0 | -41.1% | 0 |
| FY08E $2.62 (2008-01-18 to 2008-02-22) | 6 | -34.6% | -39.0% to -29.4% | 0 | 0 | -39.8% | 0 |
| FY08E $2.64 (2008-02-29 to 2008-12-31) | 45 | -25.5% | -36.3% to +17.9% | 0 | 0 | -23.0% | 0 |
| latest print Q3 2007 (2008-01-04 to 2008-01-11) | 2 | -34.4% | -38.2% to -34.4% | 0 | 0 | -41.1% | 0 |
| latest print Q4 2007 (2008-01-18 to 2008-04-11) | 13 | -30.8% | -39.0% to -19.9% | 0 | 0 | -37.1% | 0 |
| latest print Q1 2008 (2008-04-18 to 2008-07-18) | 14 | -30.0% | -36.3% to -22.4% | 0 | 0 | -31.1% | 0 |
| latest print Q2 2008 (2008-07-22 to 2008-10-17) | 13 | -25.8% | -33.6% to +4.0% | 0 | 0 | -21.9% | 0 |
| latest print Q3 2008 (2008-10-21 to 2008-12-31) | 11 | -3.5% | -21.4% to +17.9% | 0 | 0 | -8.4% | 0 |

3-year: none of 53 cleared the hurdle, none beat SPY; -46.3% to -18.4%. 1-year total returns: -55.9% to +10.7%. 2-year return less SPY: -50.2 to -9.4 points.
Deepest fall inside the two years: -63.1% to -36.8%.

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-01-16) | 2 | +44.8% | +23.6% to +44.8% | 1 | 0 | +21.3% | 1 |
| class RICH, legacy tier BUY (2009-01-23 to 2009-02-20) | 5 | +30.1% | +11.7% to +42.0% | 2 | 0 | +11.2% | 3 |
| class FAIR, legacy tier BUY (2009-02-27 to 2009-02-27) | 1 | +41.4% | +41.4% to +41.4% | 1 | 0 | +27.1% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-03-06 to 2009-03-06) | 1 | +68.7% | +68.7% to +68.7% | 1 | 0 | +54.6% | 0 |
| class RICH, legacy tier AVOID (2009-03-13 to 2009-12-31) | 43 | -13.5% | -35.0% to +25.4% | 0 | 0 | -3.0% | 43 |
| FY08E $2.64 (2009-01-09 to 2009-01-16) | 2 | +44.8% | +23.6% to +44.8% | 1 | 0 | +21.3% | 1 |
| FY09E $2.38 (2009-01-23 to 2009-02-27) | 6 | +36.4% | +11.7% to +42.0% | 3 | 0 | +16.8% | 3 |
| FY09E $1.47 (2009-03-06 to 2009-12-31) | 44 | -12.8% | -35.0% to +68.7% | 1 | 0 | -3.0% | 43 |
| latest print Q3 2008 (2009-01-09 to 2009-01-16) | 2 | +44.8% | +23.6% to +44.8% | 1 | 0 | +21.3% | 1 |
| latest print Q4 2008 (2009-01-23 to 2009-04-17) | 13 | +24.4% | +0.7% to +68.7% | 4 | 0 | +11.2% | 9 |
| latest print Q1 2009 (2009-04-24 to 2009-07-17) | 13 | -2.6% | -13.5% to +14.7% | 0 | 0 | +0.2% | 13 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | -27.4% | -35.0% to -0.8% | 0 | 0 | -4.6% | 13 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | -24.6% | -29.5% to -12.8% | 0 | 0 | -4.4% | 11 |

3-year: none of 52 cleared, none beat SPY; -25.9% to +25.4%. 1-year total returns: -14.9% to +64.7%. 2-year return less SPY: -60.5 to -12.5 points.
Deepest fall inside the two years: -45.6% to -25.8%.

## What the labels suggest (hypotheses only)

- **The stock lagged SPY over two and three years from every one of the 105 dates.** No call that expected it to win could hold against the benchmark.
- **CHEAP failed: 1 of 55 held. RICH worked: 46 of 49.** The two halves of the period explain most of it, not weekly judgement: the class changed for good once, in January 2009.
- **The merger's growth made the 2008 calls.** On the 42 dates to 2008-10-17 BASE was +64% to +124% a year, because the year-ago quarter was The Bank of New York
  alone. All were CHEAP and BUY; the median two-year return was -29% and none held. Growth per share was far lower: the merger's shares came with the revenue.
- **The floor was no floor.** It rested on FY07's $2.64, and the price first closed a week under it on 2008-06-27. At 10% or more under it (26 dates) the median was +10%, 5
  cleared the hurdle and 4 calls held.
- **The best entries came with the worst readings.** The proxy composite's rank correlation with the two-year return is -0.75, the price's -0.76. The best date
  was 2009-03-06 ($18.25, +69%, 30 points behind SPY), rated RICH.
- **The switch to $1.47 was right for the wrong reason.** From 2009-03-13 the calls were RICH and AVOID on 43 dates and all held (median -14%), on an EPS that kept charges
  the company had called separate six weeks before. With $2.38 kept, 14 dates from March 2009 would have read CHEAP.
- **RICH beside BUY (5 dates, 2009-01-23 to 2009-02-20) split:** the class held on 3, and 2 cleared the hurdle.

**What could be used from this, once tested elsewhere:** in the four quarters after a merger, do not let as-published revenue growth stand in for growth per share;
check it against the release's pro forma figure and the share count. When a company prints two adjusted EPS figures for one year, read the call on both. These
are one stock's results over two years with overlapping windows, so they are weak evidence.

# 2010-2013 (209 dates, 2010-01-08 to 2013-12-31)

Scored only after the range's build, validation outputs, README part and firewall result were committed and pushed (65d732e10, 8fbc8b998), on 2026-12-25. Every date has its 6-month, 1-, 2- and
3-year horizons, dividends included. The tables come from `retro/generators/bny/findings_tables.py 2010,2011,2012,2013`. Labels and hypotheses only.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-01-15) | 2 | -23.2% | -27.9% to -23.2% | 0 | 0 | -15.2% | 2 |
| class FAIR, legacy tier WATCHLIST (2010-01-21 to 2010-10-08) | 14 | -20.9% | -27.9% to -8.3% | 0 | 0 | -25.3% | 0 |
| class CHEAP, legacy tier WATCHLIST (2010-01-29 to 2010-10-15) | 5 | -20.1% | -27.4% to -6.9% | 0 | 0 | -17.6% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2010-02-05 to 2010-09-17) | 18 | -11.9% | -21.4% to -3.0% | 0 | 0 | -16.2% | 0 |
| class FAIR, legacy tier ACCUMULATE (2010-05-21 to 2010-05-28) | 2 | -20.7% | -23.5% to -20.7% | 0 | 0 | -19.5% | 0 |
| class CHEAP, legacy tier BUY (2010-10-20 to 2010-12-31) | 11 | -9.9% | -12.6% to +1.2% | 0 | 0 | -20.8% | 0 |
| FY09E $1.47 (2010-01-08 to 2010-01-15) | 2 | -23.2% | -27.9% to -23.2% | 0 | 0 | -15.2% | 2 |
| FY10E $1.47 (2010-01-21 to 2010-12-31) | 50 | -12.6% | -27.9% to +1.2% | 0 | 0 | -18.7% | 0 |
| latest print Q3 2009 (2010-01-08 to 2010-01-15) | 2 | -23.2% | -27.9% to -23.2% | 0 | 0 | -15.2% | 2 |
| latest print Q4 2009 (2010-01-21 to 2010-04-16) | 13 | -20.9% | -27.9% to -15.9% | 0 | 0 | -21.5% | 0 |
| latest print Q1 2010 (2010-04-21 to 2010-07-16) | 13 | -20.1% | -26.4% to -6.0% | 0 | 0 | -18.9% | 0 |
| latest print Q2 2010 (2010-07-21 to 2010-10-15) | 13 | -7.5% | -13.9% to -3.0% | 0 | 0 | -16.3% | 0 |
| latest print Q3 2010 (2010-10-20 to 2010-12-31) | 11 | -9.9% | -12.6% to +1.2% | 0 | 0 | -20.8% | 0 |

3-year: none of 52 cleared the hurdle, none beat SPY; -11.9% to +34.5%. 1-year total returns: -33.3% to +20.2%. 2-year return less SPY: -54.7 to -22.5 points.
Deepest fall inside the two years: -45.6% to -45.3%.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 31 | +59.2% | -14.4% to +97.1% | 22 | 21 | +36.0% | 22 |
| class CHEAP, legacy tier ACCUMULATE (2011-01-20 to 2011-07-01) | 21 | -1.8% | -13.0% to +18.8% | 0 | 0 | -18.8% | 0 |
| FY10E $1.47 (2011-01-07 to 2011-01-14) | 2 | -9.3% | -14.4% to -9.3% | 0 | 0 | -26.2% | 0 |
| FY11E $2.11 (2011-01-20 to 2011-12-30) | 50 | +26.5% | -13.0% to +97.1% | 22 | 21 | +3.7% | 22 |
| latest print Q3 2010 (2011-01-07 to 2011-01-14) | 2 | -9.3% | -14.4% to -9.3% | 0 | 0 | -26.2% | 0 |
| latest print Q4 2010 (2011-01-20 to 2011-04-15) | 13 | -5.6% | -13.0% to +2.5% | 0 | 0 | -21.5% | 0 |
| latest print Q1 2011 (2011-04-20 to 2011-07-15) | 13 | +13.3% | -1.8% to +26.5% | 0 | 0 | -6.9% | 0 |
| latest print Q2 2011 (2011-07-20 to 2011-10-14) | 13 | +59.2% | +29.9% to +75.6% | 11 | 10 | +36.6% | 11 |
| latest print Q3 2011 (2011-10-20 to 2011-12-30) | 11 | +77.3% | +46.9% to +97.1% | 11 | 11 | +50.0% | 11 |

3-year: 27 of 52 cleared, 25 beat SPY; +4.5% to +136.5%. 1-year total returns: -32.8% to +41.0%. 2-year return less SPY: -33.2 to +36.4 points.
Deepest fall inside the two years: -45.3% to -20.9%.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-10-12) | 41 | +70.4% | +41.9% to +89.9% | 41 | 41 | +48.4% | 41 |
| class CHEAP, legacy tier ACCUMULATE (2012-10-18 to 2012-12-28) | 11 | +66.5% | +50.4% to +74.9% | 11 | 11 | +46.2% | 11 |
| FY11E $2.11 (2012-01-06 to 2012-01-13) | 2 | +76.3% | +61.3% to +76.3% | 2 | 2 | +46.7% | 2 |
| FY12E $2.03 (2012-01-19 to 2012-12-28) | 50 | +69.2% | +41.9% to +89.9% | 50 | 50 | +48.4% | 50 |
| latest print Q3 2011 (2012-01-06 to 2012-01-13) | 2 | +76.3% | +61.3% to +76.3% | 2 | 2 | +46.7% | 2 |
| latest print Q4 2011 (2012-01-19 to 2012-04-13) | 13 | +50.1% | +41.9% to +63.2% | 13 | 13 | +38.0% | 13 |
| latest print Q1 2012 (2012-04-19 to 2012-07-13) | 13 | +73.2% | +45.8% to +81.8% | 13 | 13 | +51.5% | 13 |
| latest print Q2 2012 (2012-07-19 to 2012-10-12) | 13 | +77.5% | +66.8% to +89.9% | 13 | 13 | +51.1% | 13 |
| latest print Q3 2012 (2012-10-18 to 2012-12-28) | 11 | +66.5% | +50.4% to +74.9% | 11 | 11 | +46.2% | 11 |

3-year: all 52 cleared and beat SPY; +64.8% to +127.8%. 1-year total returns: +17.0% to +55.7%. 2-year return less SPY: +6.1 to +42.4 points.
Deepest fall inside the two years: -20.9% to -11.6%.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier WATCHLIST (2013-01-04 to 2013-06-28) | 19 | +48.1% | +36.3% to +58.0% | 19 | 17 | +35.6% | 19 |
| class FAIR, legacy tier WATCHLIST (2013-03-08 to 2013-03-08) | 1 | +42.2% | +42.2% to +42.2% | 1 | 1 | +31.5% | 1 |
| class RICH, legacy tier AVOID (2013-05-17 to 2013-12-31) | 32 | +36.4% | +22.0% to +56.1% | 24 | 32 | +30.4% | 0 |
| class CHEAP, legacy tier AVOID (2013-08-30 to 2013-08-30) | 1 | +41.2% | +41.2% to +41.2% | 1 | 1 | +36.5% | 1 |
| FY12E $2.03 (2013-01-04 to 2013-01-11) | 2 | +52.8% | +50.4% to +52.8% | 2 | 2 | +36.6% | 2 |
| FY13E $2.03 (2013-01-17 to 2013-12-31) | 51 | +42.2% | +22.0% to +58.0% | 43 | 49 | +32.4% | 19 |
| latest print Q3 2012 (2013-01-04 to 2013-01-11) | 2 | +52.8% | +50.4% to +52.8% | 2 | 2 | +36.6% | 2 |
| latest print Q4 2012 (2013-01-17 to 2013-04-12) | 13 | +46.4% | +36.3% to +52.9% | 13 | 11 | +34.6% | 13 |
| latest print Q1 2013 (2013-04-18 to 2013-07-12) | 13 | +54.4% | +43.1% to +58.0% | 13 | 13 | +35.9% | 5 |
| latest print Q2 2013 (2013-07-18 to 2013-10-11) | 13 | +38.6% | +30.2% to +48.8% | 10 | 13 | +31.6% | 1 |
| latest print Q3 2013 (2013-10-17 to 2013-12-31) | 12 | +33.5% | +22.0% to +37.3% | 7 | 12 | +22.8% | 0 |

3-year: 3 of 53 cleared, 43 beat SPY; +26.4% to +54.3%. 1-year total returns: +13.8% to +33.9%. 2-year return less SPY: -0.8 to +24.0 points.
Deepest fall inside the two years: -16.5% to -11.6%.

## What the 2010-2013 labels suggest (hypotheses only)

- **CHEAP held on 94 of 158 dates, and the split is by time, not by reading.** None of the 64 CHEAP calls to 2011-07-29 held; all 94 from 2011-08-05, the first date to clear the hurdle, did.
- **RICH failed: 2 of 34 held.** The 32 RICH dates from May 2013 returned a median +36%, 24 cleared the hurdle and all beat SPY.
- **Distance below the floor ranked best.** The gap to the EPP floor has a rank correlation of -0.86 with the two-year return (-0.74 with the return less SPY). At 20% or more under the floor
  (73 dates) the median was +68% and 69 cleared; above it (75 dates) -10% and 13. In 2008-2009 the same reading was no floor at all.
- **The proxy composite ranked the wrong way again** (-0.58). Servicing fees were strongest just after the 2010 acquisitions, before the fall, and shrank after the sale, before the rise.
- **The 13 dates on nine-month growth of +132.6% all failed:** CHEAP and BUY, two-year returns of -14% to +1%. Every other growth rate tried would have made them FAIR or RICH.
- **The tiers did not order the outcomes.** BUY had a median of +60%, ACCUMULATE -5%, WATCHLIST +36%, AVOID +36%.
- **Best date:** 2011-11-25 ($17.70, +97%, 36 points ahead of SPY), CHEAP and BUY, 44% under the floor and at the lowest multiple of its ten years. **Worst:** 2010-01-08 ($29.53, -28%), RICH and AVOID.
- **One company, one cycle.** Neighbouring weeks share most of their horizon, so the 209 dates are a handful of independent observations.

# 2014-2017 (208 dates, 2014-01-10 to 2017-12-29)

Scored only after the range's build, validation outputs, README part and firewall result were committed and pushed (3a6288369, 98a76571d), on 2026-12-25. Every date has its 6-month, 1-, 2- and
3-year horizons, dividends included. The tables come from `retro/generators/bny/findings_tables.py 2014,2015,2016,2017`. Labels and hypotheses only.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 50 | +15.8% | +2.1% to +26.2% | 0 | 30 | +10.4% | 20 |
| class FAIR, legacy tier WATCHLIST (2014-10-17 to 2014-10-17) | 1 | +11.9% | +11.9% to +11.9% | 0 | 0 | +8.7% | 1 |
| FY13E $2.03 (2014-01-10 to 2014-01-10) | 1 | +12.4% | +12.4% to +12.4% | 0 | 1 | +20.7% | 0 |
| FY14E $2.24 (2014-01-17 to 2014-12-26) | 50 | +15.8% | +2.1% to +26.2% | 0 | 29 | +8.7% | 21 |
| latest print Q3 2013 (2014-01-10 to 2014-01-10) | 1 | +12.4% | +12.4% to +12.4% | 0 | 1 | +20.7% | 0 |
| latest print Q4 2013 (2014-01-17 to 2014-04-17) | 14 | +13.5% | +10.3% to +18.0% | 0 | 10 | +26.3% | 4 |
| latest print Q1 2014 (2014-04-23 to 2014-07-11) | 12 | +20.8% | +2.8% to +26.2% | 0 | 9 | +16.3% | 3 |
| latest print Q2 2014 (2014-07-18 to 2014-10-10) | 13 | +7.4% | +2.1% to +14.0% | 0 | 0 | +1.5% | 13 |
| latest print Q3 2014 (2014-10-17 to 2014-12-26) | 11 | +19.8% | +11.9% to +24.3% | 0 | 10 | -0.1% | 1 |

3-year: 5 of 51 cleared the hurdle, all 51 beat SPY; +35.3% to +58.2%. 1-year total returns: -0.8% to +29.3%. 2-year return less SPY: -12.3 to +13.1 points.
Deepest fall inside the two years: -27.7% to -17.9%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +23.4% | +11.0% to +40.8% | 13 | 35 | +7.3% | 17 |
| FY14E $2.24 (2015-01-02 to 2015-01-16) | 3 | +25.6% | +20.6% to +31.2% | 0 | 3 | +3.7% | 0 |
| FY15E $2.39 (2015-01-23 to 2015-12-31) | 50 | +23.4% | +11.0% to +40.8% | 13 | 32 | +7.4% | 17 |
| latest print Q3 2014 (2015-01-02 to 2015-01-16) | 3 | +25.6% | +20.6% to +31.2% | 0 | 3 | +3.7% | 0 |
| latest print Q4 2014 (2015-01-23 to 2015-04-17) | 13 | +21.6% | +18.6% to +28.0% | 0 | 13 | +6.9% | 0 |
| latest print Q1 2015 (2015-04-23 to 2015-07-17) | 13 | +13.8% | +11.0% to +28.0% | 0 | 3 | +1.9% | 10 |
| latest print Q2 2015 (2015-07-22 to 2015-10-16) | 13 | +34.1% | +22.5% to +40.8% | 8 | 12 | +19.5% | 1 |
| latest print Q3 2015 (2015-10-21 to 2015-12-31) | 11 | +28.3% | +19.8% to +39.2% | 5 | 4 | +17.8% | 6 |

3-year: 4 of 53 cleared, 19 beat SPY; +14.3% to +64.0%. 1-year total returns: -12.0% to +21.0%. 2-year return less SPY: -8.8 to +14.2 points.
Deepest fall inside the two years: -27.7% to -20.6%.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 47 | +37.6% | -2.2% to +67.7% | 33 | 26 | +34.5% | 14 |
| class FAIR, legacy tier WATCHLIST (2016-01-22 to 2016-02-19) | 4 | +65.8% | +62.6% to +68.7% | 4 | 4 | +47.2% | 1 |
| class CHEAP, legacy tier WATCHLIST (2016-02-12 to 2016-02-12) | 1 | +66.3% | +66.3% to +66.3% | 1 | 1 | +51.5% | 1 |
| FY15E $2.39 (2016-01-08 to 2016-01-15) | 2 | +67.7% | +52.5% to +67.7% | 2 | 2 | +40.8% | 0 |
| FY16E $2.85 (2016-01-22 to 2016-12-30) | 50 | +38.9% | -2.2% to +68.7% | 36 | 29 | +34.5% | 16 |
| latest print Q3 2015 (2016-01-08 to 2016-01-15) | 2 | +67.7% | +52.5% to +67.7% | 2 | 2 | +40.8% | 0 |
| latest print Q4 2015 (2016-01-22 to 2016-04-15) | 13 | +56.0% | +40.5% to +68.7% | 13 | 13 | +41.5% | 2 |
| latest print Q1 2016 (2016-04-22 to 2016-07-15) | 13 | +42.7% | +37.5% to +53.9% | 13 | 13 | +33.7% | 0 |
| latest print Q2 2016 (2016-07-22 to 2016-10-14) | 13 | +33.1% | +29.0% to +39.4% | 10 | 3 | +34.8% | 3 |
| latest print Q3 2016 (2016-10-21 to 2016-12-30) | 11 | +8.1% | -2.2% to +14.3% | 0 | 0 | +12.8% | 11 |

3-year: 7 of 52 cleared, 10 beat SPY; +7.9% to +64.3%. 1-year total returns: +10.8% to +40.6%. 2-year return less SPY: -25.0 to +19.1 points.
Deepest fall inside the two years: -23.8% to -14.2%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | -3.2% | -18.0% to +23.7% | 0 | 2 | -2.2% | 50 |
| FY16E $2.85 (2017-01-06 to 2017-01-13) | 2 | +4.7% | +3.4% to +4.7% | 0 | 0 | +10.4% | 2 |
| FY17E $3.17 (2017-01-20 to 2017-12-29) | 50 | -3.2% | -18.0% to +23.7% | 0 | 2 | -3.8% | 48 |
| latest print Q3 2016 (2017-01-06 to 2017-01-13) | 2 | +4.7% | +3.4% to +4.7% | 0 | 0 | +10.4% | 2 |
| latest print Q4 2016 (2017-01-20 to 2017-04-13) | 13 | +16.6% | +11.0% to +23.7% | 0 | 2 | +11.0% | 11 |
| latest print Q1 2017 (2017-04-21 to 2017-07-14) | 13 | -5.8% | -12.8% to +9.2% | 0 | 0 | +7.2% | 13 |
| latest print Q2 2017 (2017-07-21 to 2017-10-13) | 13 | -11.3% | -18.0% to -4.9% | 0 | 0 | -7.6% | 13 |
| latest print Q3 2017 (2017-10-20 to 2017-12-29) | 11 | -3.2% | -10.6% to +1.0% | 0 | 0 | -10.7% | 11 |

3-year: none of 52 cleared, none beat SPY; -30.8% to +13.0%. 1-year total returns: -15.4% to +30.5%. 2-year return less SPY: -39.5 to +3.3 points.
Deepest fall inside the two years: -29.9% to -23.8%.

## What the 2014-2017 labels suggest (hypotheses only)

- **RICH on 202 of 208 dates was right half the time: 101 held.** It failed most in 2014-2016 (51 of 150 held) and worked in 2017 (50 of 52). The class did not move, so the split is by time.
- **RICH was no loss call before 2017.** The median two-year return was +16% in 2014, +23% in 2015 and +38% on the RICH dates of 2016; 46 RICH dates cleared the hurdle, all between
  2015-08-28 and 2016-10-07.
- **The one soft spell was the best entry.** The five weekly dates that were not RICH in 2016 (2016-01-22 to 02-19, the price at or near the $34.20 floor) returned +63% to +69% and beat SPY by 12 to 19 points.
  Four of them read FAIR, one CHEAP: the class saw it, but only just.
- **The multiple and the floor ranked in the right direction.** Rank correlation with the two-year return: percentile of its own P/E -0.57, distance above the floor -0.47 (-0.57 and -0.59 with the return less
  SPY). At the 80th percentile or above (63 dates) the median was +7% and none cleared; below the median multiple (52 dates) it was +35% and 30 cleared.
- **The proxy composite ranked nothing** (0.06), after ranking the wrong way in both earlier ranges.
- **The two quarters distorted by the 2014 gains hurt little.** Growth of +21.9% (14 dates) left all but one date RICH, and growth of -17.8% (13 dates) kept the class where it was; the second set returned a median +34%,
  so RICH held on 6 of 13.
- **Best date:** 2016-01-22 ($35.15, +69%, 15 points ahead of SPY), FAIR, 3% above the floor. **Worst:** 2017-08-25 ($52.65, -18%, 39 points behind), RICH and AVOID, 38% above the floor at the 83rd percentile.
- **One company, one cycle.** Neighbouring weeks share most of their horizon, so the 208 dates are a handful of independent observations.

**What could be used from this, once tested elsewhere:** when a class sits at RICH for years, the P/E percentile and the distance to the floor still carry information inside it. A RICH reading at the 80th percentile or
above was a reason to stay out; a RICH reading below the median multiple was not.

# 2018-2021 (209 dates, 2018-01-05 to 2021-12-31)

Scored only after the range's build, validation outputs, README part and firewall result were committed and pushed (cd0779ec9, 286fd4210), on 2026-12-25. Every date has its 6-month, 1-, 2- and
3-year horizons, dividends included. The tables come from `retro/generators/bny/findings_tables.py 2018,2019,2020,2021`. Labels and hypotheses only.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-06-22) | 19 | -27.6% | -42.8% to -4.3% | 0 | 0 | -18.6% | 19 |
| class RICH, legacy tier WATCHLIST (2018-03-02 to 2018-11-30) | 16 | -25.8% | -31.9% to -19.0% | 0 | 0 | -20.3% | 16 |
| class RICH, legacy tier ACCUMULATE (2018-03-23 to 2018-12-14) | 11 | -21.0% | -41.3% to -13.2% | 0 | 0 | -18.0% | 11 |
| class RICH, legacy tier BUY (2018-10-19 to 2018-12-28) | 4 | -10.4% | -20.5% to -6.0% | 0 | 0 | -15.5% | 4 |
| class CHEAP, legacy tier BUY (2018-10-26 to 2018-12-21) | 2 | -1.8% | -14.0% to -1.8% | 0 | 0 | -11.7% | 0 |
| FY17E $3.17 (2018-01-05 to 2018-01-12) | 2 | -4.3% | -9.7% to -4.3% | 0 | 0 | -13.0% | 2 |
| FY18E $3.72 (2018-01-19 to 2018-03-02) | 7 | -16.1% | -21.9% to -8.4% | 0 | 0 | -15.7% | 7 |
| FY18E $3.57 (2018-03-09 to 2018-12-28) | 43 | -25.8% | -42.8% to -1.8% | 0 | 0 | -20.0% | 41 |
| latest print Q3 2017 (2018-01-05 to 2018-01-12) | 2 | -4.3% | -9.7% to -4.3% | 0 | 0 | -13.0% | 2 |
| latest print Q4 2017 (2018-01-19 to 2018-04-13) | 13 | -21.9% | -42.8% to -8.4% | 0 | 0 | -15.7% | 13 |
| latest print Q1 2018 (2018-04-20 to 2018-07-13) | 13 | -28.4% | -36.6% to -22.3% | 0 | 0 | -22.1% | 13 |
| latest print Q2 2018 (2018-07-20 to 2018-10-12) | 13 | -26.2% | -31.9% to -18.1% | 0 | 0 | -20.3% | 13 |
| latest print Q3 2018 (2018-10-19 to 2018-12-28) | 11 | -14.3% | -20.5% to -1.8% | 0 | 0 | -18.3% | 9 |

3-year: none of 52 cleared the hurdle, none beat SPY; -22.5% to +38.0%. 1-year total returns: -21.5% to +16.1%. 2-year return less SPY: -60.8 to -26.1 points.
Deepest fall inside the two years: -52.4% to -29.6%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2019-01-04 to 2019-12-27) | 9 | +5.5% | -7.9% to +21.3% | 0 | 0 | -18.2% | 9 |
| class CHEAP, legacy tier BUY (2019-01-17 to 2019-11-29) | 42 | +20.1% | -18.7% to +37.9% | 6 | 0 | -4.8% | 6 |
| class FAIR, legacy tier BUY (2019-12-06 to 2019-12-06) | 1 | +16.8% | +16.8% to +16.8% | 0 | 0 | +0.3% | 0 |
| FY18E $3.57 (2019-01-04 to 2019-01-11) | 2 | -0.2% | -7.9% to -0.2% | 0 | 0 | -20.2% | 2 |
| FY19E $4.21 (2019-01-17 to 2019-12-27) | 50 | +17.1% | -18.7% to +37.9% | 6 | 0 | -4.8% | 13 |
| latest print Q3 2018 (2019-01-04 to 2019-01-11) | 2 | -0.2% | -7.9% to -0.2% | 0 | 0 | -20.2% | 2 |
| latest print Q4 2018 (2019-01-17 to 2019-04-12) | 13 | -7.5% | -18.7% to -0.9% | 0 | 0 | -27.1% | 0 |
| latest print Q1 2019 (2019-04-18 to 2019-07-12) | 13 | +20.1% | +0.2% to +27.8% | 0 | 0 | -6.8% | 4 |
| latest print Q2 2019 (2019-07-18 to 2019-10-11) | 13 | +25.6% | +10.8% to +37.9% | 3 | 0 | +3.1% | 3 |
| latest print Q3 2019 (2019-10-17 to 2019-12-27) | 11 | +24.5% | +16.6% to +34.5% | 3 | 0 | +0.8% | 6 |

3-year: none of 52 cleared the hurdle, none beat SPY; -6.0% to +38.9%. 1-year total returns: -40.0% to +7.6%. 2-year return less SPY: -67.5 to -18.3 points.
Deepest fall inside the two years: -49.1% to -46.6%.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2020-01-03 to 2020-01-10) | 2 | +29.3% | +21.4% to +29.3% | 0 | 0 | +1.6% | 2 |
| class CHEAP, legacy tier BUY (2020-01-17 to 2020-12-31) | 51 | +28.2% | +8.0% to +88.8% | 15 | 20 | +38.3% | 34 |
| FY19E $4.21 (2020-01-03 to 2020-01-10) | 2 | +29.3% | +21.4% to +29.3% | 0 | 0 | +1.6% | 2 |
| FY20E $4.02 (2020-01-17 to 2020-12-31) | 51 | +28.2% | +8.0% to +88.8% | 15 | 20 | +38.3% | 34 |
| latest print Q3 2019 (2020-01-03 to 2020-01-10) | 2 | +29.3% | +21.4% to +29.3% | 0 | 0 | +1.6% | 2 |
| latest print Q4 2019 (2020-01-17 to 2020-04-09) | 13 | +39.6% | +30.9% to +88.8% | 12 | 1 | +34.3% | 12 |
| latest print Q1 2020 (2020-04-17 to 2020-07-10) | 13 | +27.2% | +11.5% to +43.7% | 3 | 0 | +44.8% | 3 |
| latest print Q2 2020 (2020-07-16 to 2020-10-09) | 13 | +25.3% | +11.8% to +31.5% | 0 | 7 | +42.8% | 7 |
| latest print Q3 2020 (2020-10-16 to 2020-12-31) | 12 | +17.9% | +8.0% to +31.1% | 0 | 12 | +24.9% | 12 |

3-year: 1 of 53 cleared the hurdle, 11 beat SPY; -0.0% to +62.7%. 1-year total returns: -13.1% to +76.1%. 2-year return less SPY: -32.9 to +18.1 points.
Deepest fall inside the two years: -46.6% to -21.7%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2021-01-08 to 2021-04-16) | 3 | +13.1% | +6.7% to +13.6% | 0 | 3 | +1.2% | 3 |
| class RICH, legacy tier BUY (2021-01-21 to 2021-06-18) | 14 | +20.2% | -4.1% to +32.7% | 1 | 8 | +0.1% | 6 |
| class RICH, legacy tier ACCUMULATE (2021-04-30 to 2021-09-17) | 7 | -6.2% | -10.4% to -4.3% | 0 | 0 | -11.4% | 7 |
| class RICH, legacy tier WATCHLIST (2021-05-07 to 2021-12-03) | 15 | -11.5% | -17.0% to -5.8% | 0 | 0 | -15.1% | 15 |
| class RICH, legacy tier AVOID (2021-08-27 to 2021-12-31) | 13 | -17.3% | -24.8% to -5.0% | 0 | 0 | -21.6% | 13 |
| FY20E $4.02 (2021-01-08 to 2021-01-15) | 2 | +13.6% | +13.1% to +13.6% | 0 | 2 | +3.6% | 2 |
| FY21E $4.01 (2021-01-21 to 2021-12-31) | 50 | -7.6% | -24.8% to +32.7% | 1 | 9 | -13.7% | 42 |
| latest print Q3 2020 (2021-01-08 to 2021-01-15) | 2 | +13.6% | +13.1% to +13.6% | 0 | 2 | +3.6% | 2 |
| latest print Q4 2020 (2021-01-21 to 2021-04-09) | 12 | +23.8% | -4.1% to +32.7% | 1 | 8 | +6.7% | 4 |
| latest print Q1 2021 (2021-04-16 to 2021-07-09) | 13 | -8.9% | -17.0% to +6.7% | 0 | 1 | -13.3% | 13 |
| latest print Q2 2021 (2021-07-16 to 2021-10-15) | 14 | -9.2% | -22.8% to -4.3% | 0 | 0 | -15.5% | 14 |
| latest print Q3 2021 (2021-10-20 to 2021-12-31) | 11 | -11.3% | -24.8% to -5.0% | 0 | 0 | -21.7% | 11 |

3-year: 1 of 52 cleared the hurdle, 32 beat SPY; +19.5% to +56.0%. 1-year total returns: -32.9% to +51.8%. 2-year return less SPY: -22.5 to +22.2 points.
Deepest fall inside the two years: -41.4% to -41.4%.

## What the 2018-2021 labels suggest (hypotheses only)

- **RICH was right: 102 of 110 dates held,** with a median two-year return of -14%. All 50 of 2018 held (median -24%, no date ahead of SPY). The 8 misses all fall between 2021-01-21 and 2021-03-12.
- **CHEAP earned money but seldom beat the market.** 43 of 98 held: the median was +22%, 21 cleared the hurdle and 23 beat SPY. The 42 CHEAP dates of 2019 returned a median +20% and none beat SPY (median 31 points
  behind). In 2020 the median was +28% and 34 of 51 held.
- **The multiple and the floor ranked very well,** about as the floor did in 2010-2013 (-0.86). Rank correlation with the two-year return: percentile of its own P/E -0.88, distance above the floor -0.87 (-0.45 and -0.42 with the return
  less SPY). At the 80th percentile or above (22 dates) the median was -25% and none was positive. At the 20th or below (87 dates) it was +26% and every one was positive. All 60 dates under the floor were positive too.
- **The tier separated what RICH did not.** RICH with BUY (29 dates) returned a median +5% and was positive on 18; RICH with any other tier (81 dates) was never positive.
- **The growth input misled when one quarter held a single sale.** The +19.2% of Q4 2019 changed no class. The 12 dates of early 2021 on the -19.6% of Q4 2020 were all RICH at a price
  near the floor: median +24%, 8 of them ahead of SPY. On the company's growth without notable items 6 of the 12 would have been CHEAP, so the gain explains half of that error, and it was visible on the day (the texts name it).
- **The proxy composite again ranked nothing** (-0.09).
- **Best date:** 2020-03-20 ($29.07, +89%), CHEAP and BUY, 28% under the floor at the lowest multiple of ten years, and still 10 points behind SPY. **Worst:** 2018-03-16 ($55.00, -43%), RICH and AVOID, 40% above the
  floor. Its two years end in the crash of March 2020.
- **One shock dominates.** The two-year windows of March 2018 to early 2019 end in the crash or its first year, and most of those of 2020 start in it or after it. The 209 dates are a handful of independent observations.

**What could be used from this, once tested elsewhere:** for this stock the P/E percentile and the distance to the floor said more than the class. Two habits follow as hypotheses: read a RICH beside a BUY as "wait", not as
"sell", and before trusting a class that rests on one quarter's growth, check whether that quarter or the year-ago one holds a sale. For excess return the evidence is weak: a cheap BNY rose, but the index mostly rose more.
