# EMR retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 990 EMR weekly dates from 2008-01-04 to 2026-12-18, all Emerson Electric Co. (NYSE: EMR). This paragraph and the next section are about the 105 of 2008-2009; 2010-2013, 2014-2017, 2018-2021 and 2022-2026 follow, then all years together. They are **labels and hypotheses**: never feed them back into the
method or the fact sheet, and never into another ticker's. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed
(699d9c4d5, 1d46a4cff, 23874c8de), on 2026-12-23. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today CYCLICAL, risk 2, against DURABLE, risk 2, then) was first
seen there and changed nothing. Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is about +32% over two years. "Call held" is `call_check_2y`:
CHEAP should clear the hurdle or beat the benchmark (SPY), FAIR should land within 15 points of SPY, RICH should miss the hurdle and lag SPY. The tables come from
`retro/generators/emr/findings_tables.py 2008,2009`.

# 2008-2009

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2008-01-04 to 2008-06-13) | 4 | -13.5% | -14.9% to -13.4% | 0 | 4 | -24.6% | 4 |
| class CHEAP, legacy tier BUY (2008-01-11 to 2008-12-26) | 46 | +4.4% | -13.8% to +90.2% | 14 | 46 | -11.0% | 46 |
| class FAIR, legacy tier ACCUMULATE (2008-05-16 to 2008-05-30) | 2 | -10.0% | -15.7% to -10.0% | 0 | 2 | -27.8% | 2 |
| FY08E $2.99 (2008-01-04 to 2008-02-01) | 5 | -12.5% | -14.8% to -4.7% | 0 | 5 | -30.8% | 5 |
| FY08E $3 (2008-02-06 to 2008-05-02) | 13 | +2.2% | -6.6% to +6.4% | 0 | 13 | -24.7% | 13 |
| FY08E $3.05 (2008-05-07 to 2008-08-01) | 13 | -6.9% | -15.7% to +7.8% | 0 | 13 | -21.0% | 13 |
| FY08E $3.08 (2008-08-06 to 2008-10-31) | 13 | +22.9% | +1.9% to +86.6% | 6 | 13 | +4.3% | 13 |
| FY09E $3 (2008-11-05 to 2008-12-26) | 8 | +79.3% | +62.4% to +90.2% | 8 | 8 | +45.2% | 8 |
| latest print Q4 FY07 (2008-01-04 to 2008-02-01) | 5 | -12.5% | -14.8% to -4.7% | 0 | 5 | -30.8% | 5 |
| latest print Q1 FY08 (2008-02-06 to 2008-05-02) | 13 | +2.2% | -6.6% to +6.4% | 0 | 13 | -24.7% | 13 |
| latest print Q2 FY08 (2008-05-07 to 2008-08-01) | 13 | -6.9% | -15.7% to +7.8% | 0 | 13 | -21.0% | 13 |
| latest print Q3 FY08 (2008-08-06 to 2008-10-31) | 13 | +22.9% | +1.9% to +86.6% | 6 | 13 | +4.3% | 13 |
| latest print Q4 FY08 (2008-11-05 to 2008-12-26) | 8 | +79.3% | +62.4% to +90.2% | 8 | 8 | +45.2% | 8 |

3y (52 dates with one): 8 of 52 cleared, 48 beat SPY; range -3.6% to +79.7%

1-year total returns: -46.6% to 38.9%. 2-year return less SPY: 1.3 to 48.8 points.

Deepest fall inside the two years: -57.3% to -36.4%.

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-07-17) | 28 | +83.6% | +53.2% to +148.0% | 28 | 28 | +64.6% | 28 |
| class FAIR, legacy tier BUY (2009-05-06 to 2009-05-06) | 1 | +60.5% | +60.5% to +60.5% | 1 | 1 | +47.4% | 1 |
| class RICH, legacy tier BUY (2009-07-24 to 2009-10-30) | 8 | +38.6% | +25.0% to +57.1% | 5 | 8 | +51.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-09-11 to 2009-10-23) | 6 | +19.5% | +14.9% to +28.4% | 0 | 5 | +39.4% | 0 |
| class RICH, legacy tier WATCHLIST (2009-09-18 to 2009-09-18) | 1 | +17.9% | +17.9% to +17.9% | 0 | 0 | +33.2% | 1 |
| class RICH, legacy tier AVOID (2009-11-04 to 2009-12-31) | 9 | +25.9% | +13.2% to +35.9% | 1 | 7 | +26.8% | 2 |
| FY09E $3 (2009-01-02 to 2009-01-30) | 5 | +80.8% | +57.7% to +83.6% | 5 | 5 | +49.8% | 5 |
| FY09E $2.83 (2009-02-04 to 2009-04-03) | 9 | +120.8% | +93.0% to +148.0% | 9 | 9 | +82.4% | 9 |
| FY09E $2.5 (2009-04-09 to 2009-07-31) | 17 | +71.0% | +42.4% to +93.2% | 17 | 17 | +61.1% | 15 |
| FY09E $2.25 (2009-08-05 to 2009-10-30) | 13 | +25.4% | +14.9% to +39.3% | 3 | 11 | +42.0% | 1 |
| FY10E $2.27 (2009-11-04 to 2009-12-31) | 9 | +25.9% | +13.2% to +35.9% | 1 | 7 | +26.8% | 2 |
| latest print Q4 FY08 (2009-01-02 to 2009-01-30) | 5 | +80.8% | +57.7% to +83.6% | 5 | 5 | +49.8% | 5 |
| latest print Q1 FY09 (2009-02-04 to 2009-05-01) | 13 | +100.7% | +78.4% to +148.0% | 13 | 13 | +66.0% | 13 |
| latest print Q2 FY09 (2009-05-06 to 2009-07-31) | 13 | +67.2% | +42.4% to +93.2% | 13 | 13 | +62.2% | 11 |
| latest print Q3 FY09 (2009-08-05 to 2009-10-30) | 13 | +25.4% | +14.9% to +39.3% | 3 | 11 | +42.0% | 1 |
| latest print Q4 FY09 (2009-11-04 to 2009-12-31) | 9 | +25.9% | +13.2% to +35.9% | 1 | 7 | +26.8% | 2 |

3y (53 dates with one): 23 of 53 cleared, 17 beat SPY; range +26.9% to +110.5%

1-year total returns: 15.7% to 97.9%. 2-year return less SPY: -3.5 to 53.8 points.

Deepest fall inside the two years: -36.4% to -19.3%.

## What the labels suggest (hypotheses only)

- **CHEAP held on all 78 dates, but in two different ways.** All 78 beat SPY; 42 cleared the hurdle, none of them before 2008-09-26. On the 36 to 2008-09-19 the two-year return was between
  -15% and +23%: the call was right only against an index that did worse.
- **RICH held on 3 of 24.** From 2009-07-24 the stock returned +13% to +57% in two years and beat SPY on 20 of the 24 dates. Eighteen of the 24 missed the hurdle, so half of the call was right. The model
  projected guided sales of -12% to -20% for two more years, just as orders and sales were levelling off.
- **Guides at the bottom of a cycle misled BASE.** The next-quarter range used from November 2009 (-20% to -17%) described the quarter, not the two years. The year's range (-7% to -5%) gives the same classes, so the
  fault is not in the choice of range but in carrying any trough guide forward.
- **The distance to the panic floor ordered the dates better than the class did.** At 20% or more under the floor all 25 dates cleared the hurdle (median +84%); from there to the floor 20 of 23 did; up to 10% above it 2 of 25;
  more than 10% above it 2 of 32. The rank correlation of the gap with the two-year return is -0.78 (with the return less SPY -0.87). The price alone gives -0.97 (-0.72), so much of this is one crash and one recovery.
- **The signals pointed the wrong way.** The rank correlation of the proxy composite with the two-year return is -0.43: it was 2.65-3.00 before the fall, 2.00 at the price low of March 2009 and lowest
  (1.30) from August to October 2009, when two-year returns were still +15% to +39%.
- **Current guides against stale EPS.** The EPS range fell from $3.075 to $2.25 between October 2008 and August 2009, and the class stayed CHEAP, but for one FAIR date, until late July 2009 because the price had fallen further.

**What could be used from this, once tested elsewhere:** for an industrial with falling guides, a RICH that rests on BASE extrapolating a trough guide deserves a second look, and the gap to the floor may be worth more than the class.
Both are observations on one stock through one crash, with overlapping two-year windows (effectively two or three independent observations). They are not evidence for a rule.

# 2010-2013

209 weekly dates, 2010-01-08 to 2013-12-31, scored on 2026-12-23 after the build, the README section and the firewall result were committed and pushed (69311ca92, 14fd0e038, 83c325275, b19a52c47). Every date
has its 6-month, 1-, 2- and 3-year horizons. The tables come from `retro/generators/emr/findings_tables.py 2010,2011,2012,2013`. By class: CHEAP 97 (median two-year return +36.2%, 64 cleared the hurdle, 25 beat SPY, 64 calls
held), FAIR 38 (+9.2%, 0, 0, 1), RICH 74 (-2.6%, 0, 1, 73).

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-12-31) | 46 | +4.4% | -7.4% to +31.1% | 0 | 1 | -0.5% | 45 |
| class FAIR, legacy tier WATCHLIST (2010-07-02 to 2010-08-27) | 4 | +16.4% | +11.3% to +18.3% | 0 | 0 | +3.6% | 0 |
| class FAIR, legacy tier AVOID (2010-09-03 to 2010-09-10) | 2 | +7.9% | +5.9% to +7.9% | 0 | 0 | -2.2% | 0 |
| FY10E $2.27 (2010-01-08 to 2010-01-29) | 4 | +23.8% | +13.3% to +31.1% | 0 | 1 | +23.8% | 3 |
| FY10E $2.3 (2010-02-03 to 2010-04-30) | 13 | +8.8% | +0.1% to +18.7% | 0 | 0 | +4.5% | 13 |
| FY10E $2.48 (2010-05-05 to 2010-05-14) | 2 | +5.2% | +3.4% to +5.2% | 0 | 0 | +1.7% | 2 |
| FY10E $2.5 (2010-05-21 to 2010-07-30) | 11 | +5.6% | -2.7% to +11.3% | 0 | 0 | +6.9% | 10 |
| FY10E $2.65 (2010-08-04 to 2010-10-29) | 13 | +1.9% | -7.4% to +18.3% | 0 | 0 | -4.7% | 8 |
| FY11E $2.6 (2010-11-03 to 2010-12-31) | 9 | -5.2% | -7.4% to -2.5% | 0 | 0 | -13.5% | 9 |
| latest print Q4 FY09 (2010-01-08 to 2010-01-29) | 4 | +23.8% | +13.3% to +31.1% | 0 | 1 | +23.8% | 3 |
| latest print Q1 FY10 (2010-02-03 to 2010-04-30) | 13 | +8.8% | +0.1% to +18.7% | 0 | 0 | +4.5% | 13 |
| latest print Q2 FY10 (2010-05-05 to 2010-07-30) | 13 | +5.3% | -2.7% to +11.3% | 0 | 0 | +6.5% | 12 |
| latest print Q3 FY10 (2010-08-04 to 2010-10-29) | 13 | +1.9% | -7.4% to +18.3% | 0 | 0 | -4.7% | 8 |
| latest print Q4 FY10 (2010-11-03 to 2010-12-31) | 9 | -5.2% | -7.4% to -2.5% | 0 | 0 | -13.5% | 9 |

3y (52 dates with one): 0 of 52 cleared, 2 beat SPY; range +12.1% to +48.9%

1-year total returns: -20.5% to 40.4%. 2-year return less SPY: -35.7 to 3.8 points.

Deepest fall inside the two years: -34.2% to -34.2%.

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-01-28) | 4 | +2.4% | +0.4% to +5.9% | 0 | 0 | -12.9% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2011-02-02 to 2011-07-22) | 17 | +2.3% | -4.3% to +15.5% | 0 | 0 | -11.4% | 0 |
| class CHEAP, legacy tier WATCHLIST (2011-02-11 to 2011-04-29) | 3 | -1.8% | -3.9% to -0.6% | 0 | 0 | -18.7% | 0 |
| class CHEAP, legacy tier BUY (2011-05-13 to 2011-12-30) | 28 | +42.8% | +6.7% to +64.5% | 22 | 10 | +19.2% | 22 |
| FY11E $2.6 (2011-01-07 to 2011-01-28) | 4 | +2.4% | +0.4% to +5.9% | 0 | 0 | -12.9% | 4 |
| FY11E $3.23 (2011-02-02 to 2011-04-29) | 13 | -1.5% | -4.3% to +5.1% | 0 | 0 | -14.9% | 0 |
| FY11E $3.25 (2011-05-04 to 2011-10-28) | 26 | +35.6% | +2.5% to +64.5% | 13 | 8 | +11.5% | 13 |
| FY12E $3.56 (2011-11-02 to 2011-12-30) | 9 | +42.5% | +35.9% to +57.8% | 9 | 2 | +17.3% | 9 |
| latest print Q4 FY10 (2011-01-07 to 2011-01-28) | 4 | +2.4% | +0.4% to +5.9% | 0 | 0 | -12.9% | 4 |
| latest print Q1 FY11 (2011-02-02 to 2011-04-29) | 13 | -1.5% | -4.3% to +5.1% | 0 | 0 | -14.9% | 0 |
| latest print Q2 FY11 (2011-05-04 to 2011-07-29) | 13 | +13.2% | +2.5% to +28.2% | 0 | 0 | -3.7% | 0 |
| latest print Q3 FY11 (2011-08-03 to 2011-10-28) | 13 | +45.9% | +35.6% to +64.5% | 13 | 8 | +21.1% | 13 |
| latest print Q4 FY11 (2011-11-02 to 2011-12-30) | 9 | +42.5% | +35.9% to +57.8% | 9 | 2 | +17.3% | 9 |

3y (52 dates with one): 6 of 52 cleared, 0 beat SPY; range +11.0% to +63.5%

1-year total returns: -18.3% to 26.9%. 2-year return less SPY: -24.9 to 10.5 points.

Deepest fall inside the two years: -34.2% to -17.5%.

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-11-23) | 31 | +43.1% | +29.9% to +56.7% | 30 | 15 | +36.1% | 30 |
| class CHEAP, legacy tier ACCUMULATE (2012-02-03 to 2012-12-14) | 17 | +33.7% | +19.5% to +37.4% | 12 | 0 | +30.5% | 12 |
| class FAIR, legacy tier ACCUMULATE (2012-08-17 to 2012-12-28) | 4 | +27.0% | +24.0% to +31.4% | 0 | 0 | +26.3% | 1 |
| FY12E $3.56 (2012-01-06 to 2012-02-03) | 5 | +46.7% | +28.7% to +53.0% | 4 | 3 | +23.5% | 4 |
| FY12E $3.52 (2012-02-08 to 2012-04-27) | 12 | +36.2% | +25.8% to +42.7% | 9 | 2 | +21.6% | 9 |
| FY12E $3.42 (2012-05-02 to 2012-08-03) | 14 | +52.0% | +37.6% to +56.7% | 14 | 10 | +39.4% | 14 |
| FY12E $3.38 (2012-08-08 to 2012-11-02) | 13 | +33.8% | +26.8% to +37.6% | 10 | 0 | +33.0% | 11 |
| FY13E $3.39 (2012-11-07 to 2012-12-28) | 8 | +34.3% | +19.5% to +40.5% | 5 | 0 | +30.7% | 5 |
| latest print Q4 FY11 (2012-01-06 to 2012-02-03) | 5 | +46.7% | +28.7% to +53.0% | 4 | 3 | +23.5% | 4 |
| latest print Q1 FY12 (2012-02-08 to 2012-04-27) | 12 | +36.2% | +25.8% to +42.7% | 9 | 2 | +21.6% | 9 |
| latest print Q2 FY12 (2012-05-02 to 2012-08-03) | 14 | +52.0% | +37.6% to +56.7% | 14 | 10 | +39.4% | 14 |
| latest print Q3 FY12 (2012-08-08 to 2012-11-02) | 13 | +33.8% | +26.8% to +37.6% | 10 | 0 | +33.0% | 11 |
| latest print Q4 FY12 (2012-11-07 to 2012-12-28) | 8 | +34.3% | +19.5% to +40.5% | 5 | 0 | +30.7% | 5 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -3.4% to +43.3%

1-year total returns: 6.4% to 44.5%. 2-year return less SPY: -27.0 to 6.8 points.

Deepest fall inside the two years: -17.5% to -11.0%.

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2013-01-04 to 2013-07-19) | 15 | +7.4% | -4.5% to +18.4% | 0 | 0 | +8.9% | 0 |
| class FAIR, legacy tier ACCUMULATE (2013-02-06 to 2013-06-28) | 13 | +8.5% | +4.8% to +12.6% | 0 | 0 | +12.2% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2013-04-19 to 2013-04-19) | 1 | +15.8% | +15.8% to +15.8% | 0 | 0 | +17.4% | 0 |
| class RICH, legacy tier WATCHLIST (2013-07-26 to 2013-09-06) | 7 | -14.4% | -19.6% to -9.3% | 0 | 0 | -3.2% | 7 |
| class RICH, legacy tier AVOID (2013-09-13 to 2013-12-31) | 17 | -24.5% | -30.4% to -19.5% | 0 | 0 | -17.6% | 17 |
| FY13E $3.39 (2013-01-04 to 2013-02-01) | 5 | +14.1% | +3.9% to +18.4% | 0 | 0 | +15.9% | 0 |
| FY13E $3.58 (2013-02-06 to 2013-05-03) | 13 | +7.4% | +2.0% to +15.8% | 0 | 0 | +12.0% | 0 |
| FY13E $3.53 (2013-05-08 to 2013-08-02) | 13 | +8.9% | -11.6% to +14.7% | 0 | 0 | +7.7% | 2 |
| FY13E $3.52 (2013-08-07 to 2013-11-01) | 13 | -22.5% | -27.0% to -13.2% | 0 | 0 | -10.9% | 13 |
| FY14E $3.74 (2013-11-06 to 2013-12-31) | 9 | -24.5% | -30.4% to -19.5% | 0 | 0 | -19.1% | 9 |
| latest print Q4 FY12 (2013-01-04 to 2013-02-01) | 5 | +14.1% | +3.9% to +18.4% | 0 | 0 | +15.9% | 0 |
| latest print Q1 FY13 (2013-02-06 to 2013-05-03) | 13 | +7.4% | +2.0% to +15.8% | 0 | 0 | +12.0% | 0 |
| latest print Q2 FY13 (2013-05-08 to 2013-08-02) | 13 | +8.9% | -11.6% to +14.7% | 0 | 0 | +7.7% | 2 |
| latest print Q3 FY13 (2013-08-07 to 2013-11-01) | 13 | -22.5% | -27.0% to -13.2% | 0 | 0 | -10.9% | 13 |
| latest print Q4 FY13 (2013-11-06 to 2013-12-31) | 9 | -24.5% | -30.4% to -19.5% | 0 | 0 | -19.1% | 9 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -18.5% to +14.1%

1-year total returns: -9.1% to 31.1%. 2-year return less SPY: -46.6 to -18.6 points.

Deepest fall inside the two years: -39.1% to -17.2%.

## What the 2010-2013 labels suggest (hypotheses only)

- **RICH held on 73 of 74 dates.** Median two-year return -3%, none cleared the hurdle, one beat SPY (January 2010). The 24 of July to December 2013 lost 9% to 30% while SPY rose. In 2009 RICH held on 3 of 24, so
  the call was poor on trough guides and good once guides described growth.
- **CHEAP held on 64 of 97, and the misses are bunched.** All 26 dates from 2011-02-02 to 2011-07-29 missed (-4% to +28%): the P/E was at its 7th to 63rd percentile and the price $49-62, while a guided +18% a year for EPS carried
  BASE. From 2011-08-03 to the end of 2012, 64 of 70 cleared the hurdle.
- **Growth made the early CHEAP, price made the later one.** CHEAP with the P/E under its 15th percentile cleared the hurdle on 60 of 69 dates (median +41%); above it on 4 of 28 (median +5%).
- **The panic floor split the dates cleanly again.** Below the floor 64 of 70 cleared the hurdle; at or above it none of 139. The rank correlation of the gap with the two-year return is -0.81 (-0.61 with the
  return less SPY), against -0.78 (-0.87) in 2008-2009. The price alone gives -0.78 (-0.76) and the P/E percentile -0.87 (-0.67).
- **The signals said nothing.** The rank correlation of the proxy composite with the two-year return is -0.04 (-0.43 in 2008-2009). The adjusted gap, which adds price, gives +0.58.
- **FAIR held on 1 of 38.** All 38 lagged SPY, 37 of them by more than 15 points. SPY's own return over 2012-2015 did much of that: only 25 of the 97 CHEAP dates beat it.
- **The stock lagged the market on 183 of 209 dates.** A date could clear 15% a year and still be the wrong place to hold money: 39 of the 64 dates that cleared the hurdle did not beat SPY.

**What could be used from this, once tested elsewhere:** in this stock, treat a price at or below the panic floor as the condition for a CHEAP call, and a CHEAP above it as a bet on the growth guide. Expect the
class to speak about absolute return, not about beating the index. Both rest on one stock and on overlapping two-year windows (about two independent ones here), and the floor's record in 2008-2009 is
the same stock. They are hypotheses, not evidence for a rule.

# 2014-2017

208 weekly dates, 2014-01-10 to 2017-12-29, scored on 2026-12-23 after the build, the README section and the firewall result were committed and pushed (156042da8, bc4259048, 5bd3d1199). Every date has its 6-month, 1-, 2- and
3-year horizons. The tables come from `retro/generators/emr/findings_tables.py 2014,2015,2016,2017`. By class: CHEAP 34 (median two-year return +16.9%, 9 cleared the hurdle, 16 beat SPY, 16 calls held), FAIR 12 (+3.6%, 0, 0, 7),
RICH 162 (+16.6%, 46, 53, 107).

### 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 43 | -14.1% | -32.4% to -3.5% | 0 | 0 | -22.5% | 43 |
| class RICH, legacy tier WATCHLIST (2014-02-21 to 2014-10-24) | 4 | -12.2% | -18.4% to -7.8% | 0 | 0 | -18.4% | 4 |
| class FAIR, legacy tier WATCHLIST (2014-08-06 to 2014-12-12) | 4 | -6.5% | -12.7% to +4.2% | 0 | 0 | -14.4% | 1 |
| FY14E $3.74 (2014-01-10 to 2014-10-31) | 43 | -14.1% | -32.4% to -6.1% | 0 | 0 | -22.5% | 40 |
| FY15E $3.75 (2014-11-05 to 2014-12-26) | 8 | -6.4% | -17.4% to +4.2% | 0 | 0 | -19.4% | 8 |
| latest print Q4 FY13 (2014-01-10 to 2014-01-31) | 4 | -28.3% | -32.4% to -24.7% | 0 | 0 | -20.9% | 4 |
| latest print Q1 FY14 (2014-02-05 to 2014-05-02) | 13 | -13.8% | -22.9% to -10.2% | 0 | 0 | -22.0% | 13 |
| latest print Q2 FY14 (2014-05-07 to 2014-08-01) | 13 | -15.4% | -20.9% to -6.1% | 0 | 0 | -25.9% | 13 |
| latest print Q3 FY14 (2014-08-06 to 2014-10-31) | 13 | -12.4% | -15.9% to -6.5% | 0 | 0 | -20.3% | 10 |
| latest print Q4 FY14 (2014-11-05 to 2014-12-26) | 8 | -6.4% | -17.4% to +4.2% | 0 | 0 | -19.4% | 8 |

3y (51 dates with one): 0 of 51 cleared, 0 beat SPY; range -10.5% to +23.9%

1-year total returns: -27.7% to -4.3%. 2-year return less SPY: -39.3 to -12.7 points.

Deepest fall inside the two years: -39.2% to -32.6%.

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-24) | 6 | +36.7% | -3.6% to +52.3% | 3 | 4 | +20.1% | 1 |
| class FAIR, legacy tier WATCHLIST (2015-01-09 to 2015-01-23) | 3 | +0.9% | -1.5% to +6.8% | 0 | 0 | -12.7% | 1 |
| class CHEAP, legacy tier WATCHLIST (2015-01-30 to 2015-01-30) | 1 | +10.5% | +10.5% to +10.5% | 0 | 0 | -6.5% | 0 |
| class CHEAP, legacy tier BUY (2015-02-04 to 2015-10-30) | 31 | +22.0% | +6.5% to +54.0% | 9 | 16 | +8.0% | 16 |
| class FAIR, legacy tier ACCUMULATE (2015-05-06 to 2015-06-12) | 5 | +6.2% | +3.3% to +8.6% | 0 | 0 | -5.9% | 5 |
| class RICH, legacy tier ACCUMULATE (2015-05-22 to 2015-05-22) | 1 | +2.4% | +2.4% to +2.4% | 0 | 0 | -9.8% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2015-06-19 to 2015-06-26) | 2 | +12.2% | +11.0% to +12.2% | 0 | 0 | -0.3% | 0 |
| class RICH, legacy tier WATCHLIST (2015-11-13 to 2015-12-31) | 4 | +54.4% | +35.7% to +61.9% | 4 | 4 | +32.8% | 0 |
| FY15E $3.75 (2015-01-02 to 2015-01-30) | 5 | +0.9% | -3.6% to +10.5% | 0 | 0 | -12.7% | 2 |
| FY15E $4.55 (2015-02-04 to 2015-05-01) | 13 | +11.6% | +6.5% to +15.7% | 0 | 0 | -4.1% | 0 |
| FY15E $4.25 (2015-05-06 to 2015-07-31) | 13 | +11.0% | +2.4% to +26.0% | 0 | 3 | -3.1% | 9 |
| FY15E $4.02 (2015-08-05 to 2015-10-30) | 13 | +43.5% | +27.9% to +54.0% | 9 | 13 | +25.2% | 13 |
| FY16E $3.15 (2015-11-04 to 2015-12-31) | 9 | +40.2% | +27.8% to +61.9% | 7 | 8 | +25.5% | 0 |
| latest print Q4 FY14 (2015-01-02 to 2015-01-30) | 5 | +0.9% | -3.6% to +10.5% | 0 | 0 | -12.7% | 2 |
| latest print Q1 FY15 (2015-02-04 to 2015-05-01) | 13 | +11.6% | +6.5% to +15.7% | 0 | 0 | -4.1% | 0 |
| latest print Q2 FY15 (2015-05-06 to 2015-07-31) | 13 | +11.0% | +2.4% to +26.0% | 0 | 3 | -3.1% | 9 |
| latest print Q3 FY15 (2015-08-05 to 2015-10-30) | 13 | +43.5% | +27.9% to +54.0% | 9 | 13 | +25.2% | 13 |
| latest print Q4 FY15 (2015-11-04 to 2015-12-31) | 9 | +40.2% | +27.8% to +61.9% | 7 | 8 | +25.5% | 0 |

3y (53 dates with one): 13 of 53 cleared, 26 beat SPY; range +23.7% to +89.5%

1-year total returns: -25.5% to 30.6%. 2-year return less SPY: -16.7 to 23.1 points.

Deepest fall inside the two years: -31.6% to -12.5%.

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2016-01-08 to 2016-02-19) | 5 | +61.4% | +59.9% to +72.4% | 5 | 5 | +35.3% | 0 |
| class RICH, legacy tier ACCUMULATE (2016-01-15 to 2016-01-22) | 2 | +80.4% | +78.6% to +80.4% | 2 | 2 | +43.3% | 0 |
| class RICH, legacy tier AVOID (2016-02-26 to 2016-12-30) | 45 | +42.4% | +6.9% to +59.3% | 32 | 33 | +26.4% | 11 |
| FY16E $3.15 (2016-01-08 to 2016-07-29) | 30 | +45.0% | +30.3% to +80.4% | 24 | 24 | +25.4% | 5 |
| FY16E $2.95 (2016-08-03 to 2016-10-28) | 13 | +51.9% | +40.0% to +59.3% | 13 | 13 | +33.4% | 0 |
| FY17E $2.42 (2016-11-02 to 2016-12-30) | 9 | +26.1% | +6.9% to +46.8% | 2 | 3 | +27.6% | 6 |
| latest print Q4 FY15 (2016-01-08 to 2016-01-29) | 4 | +78.6% | +67.1% to +80.4% | 4 | 4 | +42.9% | 0 |
| latest print Q1 FY16 (2016-02-03 to 2016-04-29) | 13 | +39.5% | +30.3% to +61.4% | 8 | 9 | +18.9% | 4 |
| latest print Q2 FY16 (2016-05-04 to 2016-07-29) | 13 | +43.8% | +31.0% to +52.0% | 12 | 11 | +25.4% | 1 |
| latest print Q3 FY16 (2016-08-03 to 2016-10-28) | 13 | +51.9% | +40.0% to +59.3% | 13 | 13 | +33.4% | 0 |
| latest print Q4 FY16 (2016-11-02 to 2016-12-30) | 9 | +26.1% | +6.9% to +46.8% | 2 | 3 | +27.6% | 6 |

3y (52 dates with one): 7 of 52 cleared, 11 beat SPY; range +17.4% to +59.4%

1-year total returns: 8.1% to 40.7%. 2-year return less SPY: -4.5 to 27.5 points.

Deepest fall inside the two years: -29.3% to -12.4%.

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +15.7% | +4.0% to +31.3% | 0 | 5 | +14.6% | 47 |
| FY17E $2.42 (2017-01-06 to 2017-02-03) | 5 | +14.8% | +12.7% to +18.4% | 0 | 0 | +19.1% | 5 |
| FY17E $2.54 (2017-02-08 to 2017-04-28) | 12 | +20.8% | +13.1% to +31.3% | 0 | 2 | +15.8% | 10 |
| FY17E $2.6 (2017-05-03 to 2017-10-20) | 25 | +11.3% | +4.0% to +26.5% | 0 | 0 | +13.7% | 25 |
| FY17E $2.64 (2017-10-27 to 2017-11-03) | 2 | +18.1% | +10.9% to +18.1% | 0 | 0 | +1.9% | 2 |
| FY18E $2.85 (2017-11-08 to 2017-12-29) | 8 | +20.2% | +15.1% to +29.4% | 0 | 3 | +1.6% | 5 |
| latest print Q4 FY16 (2017-01-06 to 2017-02-03) | 5 | +14.8% | +12.7% to +18.4% | 0 | 0 | +19.1% | 5 |
| latest print Q1 FY17 (2017-02-08 to 2017-04-28) | 12 | +20.8% | +13.1% to +31.3% | 0 | 2 | +15.8% | 10 |
| latest print Q2 FY17 (2017-05-03 to 2017-07-28) | 13 | +15.7% | +8.1% to +26.5% | 0 | 0 | +15.1% | 13 |
| latest print Q3 FY17 (2017-08-02 to 2017-11-03) | 14 | +9.5% | +4.0% to +18.1% | 0 | 0 | +6.2% | 14 |
| latest print Q4 FY17 (2017-11-08 to 2017-12-29) | 8 | +20.2% | +15.1% to +29.4% | 0 | 3 | +1.6% | 5 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -14.4% to +47.0%

1-year total returns: -15.6% to 33.8%. 2-year return less SPY: -16.9 to 4.4 points.

Deepest fall inside the two years: -29.3% to -29.3%.

## What the 2014-2017 labels suggest (hypotheses only)

- **The class did not separate the dates.** CHEAP and RICH have the same median two-year return (+16.9% and +16.6%). RICH held on all 47 dates of 2014 and 47 of 52 in 2017, but on 2 of 11 in 2015 and 11 of 52 in 2016.
- **RICH at the low of the cycle was wrong, as in 2009.** None of the 19 dates from 2015-11-04 to 2016-03-11 held: the stock was $43-51 and returned +28% to +80% in two years. BASE carried guided sales of -2% to -10% forward for two
  years. On the 33 dates to the end of October 2016 it held on 5. The trough guide of autumn 2009 had failed in the same way (3 of 24).
- **CHEAP in 2015 rested on a gain, and held on 16 of 34.** The 18 dates to 2015-07-10 missed, 17 of them on an EPS guide with $0.75-0.77 of one-off gain in it, all with the P/E in the lowest fifth of its range. The 13 from 2015-08-05 all beat SPY and 9
  cleared the hurdle, at $44-50. The price separates those two groups; the guide has the gain in both.
- **The panic floor lost its power.** Its rank correlation with the two-year return is +0.02 (-0.78 and -0.81 in the two earlier ranges). Below the floor 12 of 32 dates cleared the hurdle; at 20% to 40% above it, 31 of 48. The floor moved with
  EPS that first held a gain and then lost two businesses, so its level is not comparable across these years.
- **Price alone ordered the dates:** -0.86 with the return, -0.89 with the return less SPY. The P/E percentile gives only -0.14, because the basis of EPS changed three times.
- **The signals pointed the wrong way again:** -0.47 for the proxy composite (-0.43 in 2008-2009, -0.04 in 2010-2013).
- **The stock beat SPY on 69 of 208 dates,** nearly all between July 2015 and November 2016.

**What could be used from this, once tested elsewhere:** (1) check what an EPS guide contains before trusting a low P/E: a CHEAP that turns up on the day a one-off gain enters the guide deserves a second look; (2) a RICH that rests on
a falling-sales guide near a multi-year price low has now failed twice in this stock; (3) after a large divestiture, a multiple measured against years that still hold the business says little. All three rest on one stock and overlapping
two-year windows (about two independent ones here). They are hypotheses, not evidence for a rule.

# 2018-2021

209 weekly dates, 2018-01-05 to 2021-12-31, scored on 2026-12-23 after the build, the README section and the firewall result were committed and pushed (eea57e6f1, 0a61d7ef8, cf3bf8205). Every date has its 6-month, 1-, 2- and
3-year horizons. The tables come from `retro/generators/emr/findings_tables.py 2018,2019,2020,2021`. By class: CHEAP 19 (median two-year return +77.0%, 19 cleared the hurdle, 14 beat SPY, 19 calls held), FAIR 37 (+39.6%, 29, 15, 25),
RICH 153 (+5.1%, 29, 57, 85).

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-11-02) | 44 | -5.5% | -37.6% to +12.7% | 0 | 0 | -7.7% | 44 |
| class FAIR, legacy tier WATCHLIST (2018-11-07 to 2018-11-30) | 4 | +19.7% | +6.0% to +24.3% | 0 | 0 | -3.2% | 0 |
| class FAIR, legacy tier ACCUMULATE (2018-12-07 to 2018-12-07) | 1 | +32.1% | +32.1% to +32.1% | 0 | 0 | +3.9% | 1 |
| class CHEAP, legacy tier BUY (2018-12-14 to 2018-12-28) | 3 | +41.8% | +39.6% to +48.7% | 3 | 0 | +11.1% | 3 |
| FY18E $2.85 (2018-01-05 to 2018-02-02) | 5 | +9.4% | +7.0% to +11.7% | 0 | 0 | -7.4% | 5 |
| FY18E $3.1 (2018-02-07 to 2018-04-27) | 12 | -19.4% | -37.6% to +12.7% | 0 | 0 | -3.2% | 12 |
| FY18E $3.15 (2018-05-02 to 2018-08-03) | 14 | -6.7% | -17.5% to +0.2% | 0 | 0 | -9.6% | 14 |
| FY18E $3.35 (2018-08-08 to 2018-11-02) | 13 | -2.8% | -11.6% to +8.2% | 0 | 0 | -14.2% | 13 |
| FY19E $3.62 (2018-11-07 to 2018-12-28) | 8 | +32.1% | +6.0% to +48.7% | 3 | 0 | +3.9% | 4 |
| latest print Q4 FY17 (2018-01-05 to 2018-02-02) | 5 | +9.4% | +7.0% to +11.7% | 0 | 0 | -7.4% | 5 |
| latest print Q1 FY18 (2018-02-07 to 2018-04-27) | 12 | -19.4% | -37.6% to +12.7% | 0 | 0 | -3.2% | 12 |
| latest print Q2 FY18 (2018-05-02 to 2018-08-03) | 14 | -6.7% | -17.5% to +0.2% | 0 | 0 | -9.6% | 14 |
| latest print Q3 FY18 (2018-08-08 to 2018-11-02) | 13 | -2.8% | -11.6% to +8.2% | 0 | 0 | -14.2% | 13 |
| latest print Q4 FY18 (2018-11-07 to 2018-12-28) | 8 | +32.1% | +6.0% to +48.7% | 3 | 0 | +3.9% | 4 |

3y (52 dates with one): 7 of 52 cleared, 0 beat SPY; range +17.7% to +70.6%.

1-year total returns: -22.1% to +37.6%. 2-year return less SPY: -31.6 to -4.7 points.

Deepest fall inside the two years: -51.5% to -29.3%.

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-08-30) | 6 | +83.4% | +37.3% to +87.1% | 6 | 5 | +44.0% | 6 |
| class CHEAP, legacy tier ACCUMULATE (2019-01-11 to 2019-08-02) | 4 | +61.5% | +39.6% to +68.2% | 4 | 3 | +24.8% | 4 |
| class FAIR, legacy tier ACCUMULATE (2019-01-18 to 2019-09-06) | 10 | +53.5% | +35.2% to +75.7% | 10 | 8 | +22.0% | 9 |
| class FAIR, legacy tier WATCHLIST (2019-02-01 to 2019-07-26) | 16 | +34.4% | +27.2% to +53.5% | 13 | 1 | +1.8% | 14 |
| class RICH, legacy tier WATCHLIST (2019-09-13 to 2019-10-18) | 6 | +51.7% | +45.4% to +57.4% | 6 | 3 | +33.2% | 0 |
| class RICH, legacy tier AVOID (2019-10-25 to 2019-12-27) | 10 | +33.7% | +22.6% to +42.0% | 5 | 0 | +25.1% | 5 |
| FY19E $3.62 (2019-01-04 to 2019-02-01) | 5 | +36.2% | +27.2% to +39.6% | 4 | 0 | +3.4% | 4 |
| FY19E $3.67 (2019-02-06 to 2019-05-03) | 13 | +34.4% | +30.8% to +44.3% | 11 | 1 | +0.1% | 12 |
| FY19E $3.65 (2019-05-08 to 2019-11-01) | 26 | +55.1% | +42.0% to +87.1% | 26 | 19 | +27.8% | 17 |
| FY20E $3.6 (2019-11-06 to 2019-12-27) | 8 | +28.5% | +22.6% to +38.5% | 3 | 0 | +24.3% | 5 |
| latest print Q4 FY18 (2019-01-04 to 2019-02-01) | 5 | +36.2% | +27.2% to +39.6% | 4 | 0 | +3.4% | 4 |
| latest print Q1 FY19 (2019-02-06 to 2019-05-03) | 13 | +34.4% | +30.8% to +44.3% | 11 | 1 | +0.1% | 12 |
| latest print Q2 FY19 (2019-05-08 to 2019-08-02) | 13 | +55.1% | +48.4% to +68.2% | 13 | 11 | +22.7% | 13 |
| latest print Q3 FY19 (2019-08-07 to 2019-11-01) | 13 | +51.9% | +42.0% to +87.1% | 13 | 8 | +34.8% | 4 |
| latest print Q4 FY19 (2019-11-06 to 2019-12-27) | 8 | +28.5% | +22.6% to +38.5% | 3 | 0 | +24.3% | 5 |

3y (52 dates with one): 11 of 52 cleared, 16 beat SPY; range +19.2% to +70.5%.

1-year total returns: -32.9% to +31.3%. 2-year return less SPY: -25.6 to +27.2 points.

Deepest fall inside the two years: -51.1% to -51.1%.

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 40 | +30.8% | +17.1% to +51.8% | 17 | 33 | +31.9% | 5 |
| class RICH, legacy tier WATCHLIST (2020-02-28 to 2020-02-28) | 1 | +51.3% | +51.3% to +51.3% | 1 | 0 | +48.5% | 0 |
| class FAIR, legacy tier ACCUMULATE (2020-03-06 to 2020-05-15) | 4 | +75.2% | +53.9% to +87.4% | 4 | 4 | +80.6% | 1 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-04-17) | 6 | +124.1% | +90.5% to +129.2% | 6 | 6 | +109.3% | 6 |
| class FAIR, legacy tier WATCHLIST (2020-05-08 to 2020-05-22) | 2 | +64.1% | +57.0% to +64.1% | 2 | 2 | +70.8% | 0 |
| FY20E $3.6 (2020-01-03 to 2020-01-31) | 5 | +29.1% | +25.4% to +32.3% | 1 | 0 | +22.5% | 4 |
| FY20E $3.67 (2020-02-05 to 2020-04-17) | 11 | +90.5% | +30.8% to +129.2% | 10 | 8 | +85.0% | 8 |
| FY20E $3.1 (2020-04-22 to 2020-07-31) | 15 | +48.5% | +31.7% to +87.4% | 14 | 15 | +56.1% | 0 |
| FY20E $3.27 (2020-08-05 to 2020-10-30) | 13 | +24.6% | +17.1% to +46.0% | 4 | 13 | +33.8% | 0 |
| FY21E $3.45 (2020-11-04 to 2020-12-31) | 9 | +26.0% | +19.2% to +36.7% | 1 | 9 | +11.1% | 0 |
| latest print Q4 FY19 (2020-01-03 to 2020-01-31) | 5 | +29.1% | +25.4% to +32.3% | 1 | 0 | +22.5% | 4 |
| latest print Q1 FY20 (2020-02-05 to 2020-04-17) | 11 | +90.5% | +30.8% to +129.2% | 10 | 8 | +85.0% | 8 |
| latest print Q2 FY20 (2020-04-22 to 2020-07-31) | 15 | +48.5% | +31.7% to +87.4% | 14 | 15 | +56.1% | 0 |
| latest print Q3 FY20 (2020-08-05 to 2020-10-30) | 13 | +24.6% | +17.1% to +46.0% | 4 | 13 | +33.8% | 0 |
| latest print Q4 FY20 (2020-11-04 to 2020-12-31) | 9 | +26.0% | +19.2% to +36.7% | 1 | 9 | +11.1% | 0 |

3y (53 dates with one): 22 of 53 cleared, 36 beat SPY; range +16.4% to +104.2%.

1-year total returns: +7.8% to +105.3%. 2-year return less SPY: -26.4 to +41.9 points.

Deepest fall inside the two years: -51.1% to -17.9%.

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | -1.1% | -12.6% to +24.7% | 0 | 21 | -6.4% | 31 |
| FY21E $3.45 (2021-01-08 to 2021-01-29) | 4 | +23.3% | +9.2% to +24.7% | 0 | 4 | +8.6% | 0 |
| FY21E $3.7 (2021-02-03 to 2021-04-30) | 13 | -1.9% | -6.4% to +14.1% | 0 | 1 | -3.7% | 12 |
| FY21E $3.9 (2021-05-06 to 2021-07-30) | 13 | -5.6% | -12.6% to -0.8% | 0 | 0 | -11.0% | 13 |
| FY21E $4.07 (2021-08-05 to 2021-10-29) | 13 | -1.1% | -5.0% to +6.8% | 0 | 8 | -8.4% | 5 |
| FY22E $4.29 (2021-11-04 to 2021-12-31) | 9 | +2.6% | -7.5% to +10.2% | 0 | 8 | -3.2% | 1 |
| latest print Q4 FY20 (2021-01-08 to 2021-01-29) | 4 | +23.3% | +9.2% to +24.7% | 0 | 4 | +8.6% | 0 |
| latest print Q1 FY21 (2021-02-03 to 2021-04-30) | 13 | -1.9% | -6.4% to +14.1% | 0 | 1 | -3.7% | 12 |
| latest print Q2 FY21 (2021-05-06 to 2021-07-30) | 13 | -5.6% | -12.6% to -0.8% | 0 | 0 | -11.0% | 13 |
| latest print Q3 FY21 (2021-08-05 to 2021-10-29) | 13 | -1.1% | -5.0% to +6.8% | 0 | 8 | -8.4% | 5 |
| latest print Q4 FY21 (2021-11-04 to 2021-12-31) | 9 | +2.6% | -7.5% to +10.2% | 0 | 8 | -3.2% | 1 |

3y (52 dates with one): 2 of 52 cleared, 11 beat SPY; range +2.7% to +54.7%.

1-year total returns: -21.2% to +20.2%. 2-year return less SPY: -15.6 to +19.8 points.

Deepest fall inside the two years: -30.9% to -26.2%.

## What the 2018-2021 labels suggest (hypotheses only)

- **The class separated the dates here,** as it did not in 2014-2017: median two-year returns of +77.0%, +39.6% and +5.1% for CHEAP, FAIR and RICH. All 19 CHEAP dates cleared the hurdle.
- **CHEAP came with price falls while the EPS basis held still:** December 2018 to January 2019, May to August 2019, and March and April 2020. None rests on a one-off in a guide, unlike the CHEAP dates of early 2015. But the six of spring 2020 stood on
  a February guide that left the pandemic out: the price made the call, not the EPS.
- **RICH held at the top and failed after the fall.** It held on all 44 dates to 2018-11-02 (-38% to +13%) and on 31 of 52 in 2021. It held on 5 of 16 from September to December 2019, and on none of the 32 from 2020-05-29 to the end of 2020
  (+17% to +52%, all ahead of SPY). A trough guide of -9% to -7% was again carried forward for two years: the failure of autumn 2009 (3 of 24) and of 2015-2016 (5 of 33) a third time.
- **The panic floor worked again.** Its gap ranks the two-year return at -0.82 (-0.78, -0.81 and +0.02 in the earlier ranges). Below the floor 6 of 6 cleared the hurdle; up to 20% above it 29 of 30; at 20% to 40%, 40 of 57; beyond 40%, 2 of 116.
- **The P/E percentile ranked as well,** at -0.83 (-0.14 in 2014-2017). Price alone gives -0.71. Against the return less SPY all three are weak (-0.30 to -0.37).
- **The signals pointed the wrong way again:** -0.48 for the proxy composite (-0.43, -0.04 and -0.47 before).
- **The stock beat SPY on 86 of 209 dates,** most of them from May 2019 to early 2021.

**What could be used from this, once tested elsewhere:** (1) the gap to the panic floor has ranked EMR's two-year returns in three of four ranges, and failed in the one where the EPS basis changed: use it only while the basis is stable;
(2) a RICH that rests on a falling-sales guide after a deep price fall has now failed three times in this stock; (3) a price more than 40% above the floor almost never paid 15% a year. All three rest on one stock and overlapping two-year
windows (about two independent ones here), one of them the crash and rebound of 2020. They are hypotheses, not evidence for a rule.

# 2022-2026

259 weekly dates, 2022-01-07 to 2026-12-18, scored on 2026-12-24 with closes to 2026-12-23, after the build, the README section and the firewall result were committed and pushed (ea2810eb2, 78622a672, ba41d015d). 155 dates, to 2024-12-20, have a two-year
horizon and 103, to 2023-12-22, a three-year one; 52 more have one year and 26 six months, and the last 26 dates have none. For open windows the lines inside two years (high, low, drawdown, average price) run only to 2026-12-23. Yahoo gives no close for 2026-12-22; no horizon ends on it.
The tables come from `retro/generators/emr/findings_tables.py 2022,2023,2024,2025,2026`. By class, over two years: CHEAP 33 (median +33.0%, 17 cleared the hurdle, 9 beat SPY, 21 calls held), FAIR 7 (+18.8%, 1, 4, 7), RICH 115 (+42.3%, 83, 47, 26).

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 13 | +34.1% | +1.6% to +42.9% | 8 | 1 | +11.5% | 4 |
| class FAIR, legacy tier WATCHLIST (2022-02-03 to 2022-04-08) | 6 | +18.8% | +1.6% to +25.7% | 0 | 3 | -5.0% | 6 |
| class CHEAP, legacy tier WATCHLIST (2022-02-18 to 2022-04-22) | 6 | +22.4% | +18.6% to +25.8% | 0 | 4 | -0.3% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2022-04-29 to 2022-08-05) | 4 | +25.4% | +22.3% to +26.3% | 0 | 0 | +9.0% | 0 |
| class CHEAP, legacy tier BUY (2022-05-13 to 2022-10-28) | 23 | +38.4% | +21.8% to +55.1% | 17 | 5 | +21.9% | 17 |
| FY22E $4.29 (2022-01-07 to 2022-01-28) | 4 | +6.3% | +1.6% to +9.4% | 0 | 1 | -3.8% | 3 |
| FY22E $4.79 (2022-02-03 to 2022-04-29) | 13 | +19.6% | +1.6% to +26.3% | 0 | 7 | -2.2% | 10 |
| FY22E $4.84 (2022-05-05 to 2022-08-05) | 14 | +39.6% | +22.3% to +52.2% | 10 | 5 | +16.3% | 10 |
| FY22E $5.3 (2022-08-10 to 2022-10-28) | 12 | +36.3% | +21.8% to +55.1% | 7 | 0 | +25.7% | 7 |
| FY23E $3.58 (2022-11-01 to 2022-12-30) | 9 | +41.5% | +31.2% to +42.9% | 8 | 0 | +15.1% | 1 |
| latest print Q4 FY21 (2022-01-07 to 2022-01-28) | 4 | +6.3% | +1.6% to +9.4% | 0 | 1 | -3.8% | 3 |
| latest print Q1 FY22 (2022-02-03 to 2022-04-29) | 13 | +19.6% | +1.6% to +26.3% | 0 | 7 | -2.2% | 10 |
| latest print Q2 FY22 (2022-05-05 to 2022-08-05) | 14 | +39.6% | +22.3% to +52.2% | 10 | 5 | +16.3% | 10 |
| latest print Q3 FY22 (2022-08-10 to 2022-10-28) | 12 | +36.3% | +21.8% to +55.1% | 7 | 0 | +25.7% | 7 |
| latest print Q4 FY22 (2022-11-01 to 2022-12-30) | 9 | +41.5% | +31.2% to +42.9% | 8 | 0 | +15.1% | 1 |

3y (52 dates with one): 23 of 52 cleared, 16 beat SPY; range +6.2% to +87.8%.

1-year total returns: -14.5% to +34.7%. 2-year return less SPY: -24.8 to +8.6 points.

Deepest fall inside the two years: -26.2% to -20.9%.

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 51 | +46.9% | +17.5% to +68.9% | 44 | 16 | +31.9% | 7 |
| class FAIR, legacy tier WATCHLIST (2023-05-26 to 2023-05-26) | 1 | +54.0% | +54.0% to +54.0% | 1 | 1 | +43.8% | 1 |
| FY23E $3.58 (2023-01-06 to 2023-02-03) | 5 | +44.5% | +25.3% to +48.9% | 3 | 0 | +24.0% | 2 |
| FY23E $3.62 (2023-02-09 to 2023-04-28) | 12 | +41.9% | +17.5% to +52.0% | 7 | 0 | +37.1% | 5 |
| FY23E $3.63 (2023-05-04 to 2023-07-28) | 13 | +54.0% | +36.0% to +68.9% | 13 | 12 | +33.3% | 1 |
| FY23E $3.56 (2023-08-03 to 2023-11-03) | 14 | +41.7% | +37.7% to +57.5% | 14 | 1 | +26.4% | 0 |
| FY24E $3.92 (2023-11-08 to 2023-12-29) | 8 | +50.1% | +43.3% to +57.8% | 8 | 4 | +40.4% | 0 |
| latest print Q4 FY22 (2023-01-06 to 2023-02-03) | 5 | +44.5% | +25.3% to +48.9% | 3 | 0 | +24.0% | 2 |
| latest print Q1 FY23 (2023-02-09 to 2023-04-28) | 12 | +41.9% | +17.5% to +52.0% | 7 | 0 | +37.1% | 5 |
| latest print Q2 FY23 (2023-05-04 to 2023-07-28) | 13 | +54.0% | +36.0% to +68.9% | 13 | 12 | +33.3% | 1 |
| latest print Q3 FY23 (2023-08-03 to 2023-11-03) | 14 | +41.7% | +37.7% to +57.5% | 14 | 1 | +26.4% | 0 |
| latest print Q4 FY23 (2023-11-08 to 2023-12-29) | 8 | +50.1% | +43.3% to +57.8% | 8 | 4 | +40.4% | 0 |

3y (51 dates with one): 50 of 51 cleared, 22 beat SPY; range +48.8% to +99.2%.

1-year total returns: -1.0% to +52.6%. 2-year return less SPY: -28.0 to +26.5 points.

Deepest fall inside the two years: -29.9% to -17.4%.

### 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 51 | +38.4% | +14.3% to +62.7% | 31 | 30 | +25.5% | 15 |
| FY24E $3.92 (2024-01-05 to 2024-02-02) | 5 | +61.3% | +54.1% to +62.7% | 5 | 5 | +34.1% | 0 |
| FY24E $2.88 (2024-02-08 to 2024-05-03) | 13 | +32.5% | +14.3% to +57.9% | 7 | 4 | +20.3% | 6 |
| FY24E $3.03 (2024-05-09 to 2024-08-02) | 13 | +31.0% | +21.7% to +42.9% | 4 | 1 | +22.1% | 9 |
| FY24E $2.85 (2024-08-08 to 2024-11-01) | 13 | +53.4% | +46.7% to +62.5% | 13 | 13 | +33.2% | 0 |
| FY25E $4.52 (2024-11-06 to 2024-12-20) | 7 | +30.8% | +19.4% to +34.7% | 2 | 7 | +13.8% | 0 |
| latest print Q4 FY23 (2024-01-05 to 2024-02-02) | 5 | +61.3% | +54.1% to +62.7% | 5 | 5 | +34.1% | 0 |
| latest print Q1 FY24 (2024-02-08 to 2024-05-03) | 13 | +32.5% | +14.3% to +57.9% | 7 | 4 | +20.3% | 6 |
| latest print Q2 FY24 (2024-05-09 to 2024-08-02) | 13 | +31.0% | +21.7% to +42.9% | 4 | 1 | +22.1% | 9 |
| latest print Q3 FY24 (2024-08-08 to 2024-11-01) | 13 | +53.4% | +46.7% to +62.5% | 13 | 13 | +33.2% | 0 |
| latest print Q4 FY24 (2024-11-06 to 2024-12-20) | 7 | +30.8% | +19.4% to +34.7% | 2 | 7 | +13.8% | 0 |

3y: none yet.

1-year total returns: -15.6% to +40.5%. 2-year return less SPY: -20.7 to +21.1 points.

Deepest fall inside the two years: -29.9% to -28.2%.

### 2025 and 2026 (103 dates, none with a two-year horizon yet)

All 103 are RICH, tier AVOID. The 51 dates of 2025 to 2025-12-19 returned -1.7% to +49.2% in one year (median +20.1%), and 29 of them beat SPY. The 25 dates of 2026 to 2026-06-18 returned -6.2% to +27.1% in six months (median +11.3%), and 12 beat SPY.

## What the 2022-2026 labels suggest (hypotheses only)

- **RICH failed.** It held on 26 of 115 dates: the median two-year return was +42.3%, better than the +33.0% of CHEAP, and 83 dates cleared the hurdle. RICH was half right, because only 47 of the 115 beat SPY. The class did not separate the dates: CHEAP and RICH both lagged SPY at the median (-6.0 and -3.8 points).
- **The EPS basis explains most of it.** Reported EPS from continuing operations carries $0.61 to $1.43 a share of amortization, and in 2024 also the costs of a purchase and of a sale. The multiple on it, 34x to 40x in 2024, was set against years with much less of both. The stock did not need the median multiple to
  return to pay: current-year EPS rose from $2.845 to $5.70 in two years as those costs passed.
- **The gap to the panic floor ranks nothing across the whole range** (+0.02), but it ranks each side of the change of basis: -0.83 on the 43 dates before 2022-11-01 and -0.36 on the 112 after it. That is the picture of 2014-2017 again, when the basis changed as well.
- **More than 40% above the floor no longer meant a poor return:** 66 of 95 such dates cleared 15% a year. In 2018-2021 it was 2 of 116, so the third hypothesis of that section does not survive.
- **CHEAP held on 21 of 33,** seventeen of them because the stock cleared the hurdle. The CHEAP dates rested on guides that held $0.60 to $1.32 of gains, so the label came from the wrong EPS and from a low price at the same time. The five dates below the floor all cleared the hurdle and none beat SPY.
- **The signals ranked nothing:** +0.08 for the proxy composite, -0.21 against the return less SPY.

**What could be used from this, once tested elsewhere:** when a large purchase or sale changes what reported EPS holds, treat RICH and the gap to the floor as unreliable until the P/E window is on the new basis, and compare the company's own figure beside it. Three changes of basis in this stock (2015-2016, 2022, 2024) point the same way. The
two-year windows overlap and hold about one and a half independent periods, in a strong market. It is a hypothesis, not a rule, and it says nothing about the last date, 2026-12-18, which is RICH at 28.5x with no outcome.

## EMR across 2008-2026 (HINDSIGHT)

Computed on 2026-12-24 by `python3 retro/tools/all_years_summary.py EMR` from the archived models and outcomes; nothing was rebuilt. Labels and hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds information only above it.
"EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 886 scored dates overlap heavily: they span about eight and a half separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 261 | 198 (76%) | 53% | +36.3% | +1.5 | 54% |
| FAIR | 97 | 43 (44%) | 58% | +16.9% | -14.9 | 23% |
| RICH | 528 | 294 (56%) | 47% | +18.0% | -7.3 | 34% |
| All | 886 | 535 (60%) |  | +23.9% | -4.7 | 39% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 30.63-58.18 | 50/2/0 | +3.0% | +12.8 | 14 | 52 of 52 |
| 2009 | 25.17-43.36 | 28/1/24 | +57.7% | +15.3 | 35 | 32 of 53 |
| 2010 | 41.54-58.33 | 0/6/46 | +5.2% | -20.6 | 0 | 45 of 52 |
| 2011 | 41.31-61.78 | 48/0/4 | +15.3% | -14.6 | 22 | 26 of 52 |
| 2012 | 44.94-53.01 | 48/4/0 | +36.9% | -4.4 | 42 | 43 of 52 |
| 2013 | 53.48-70.21 | 1/28/24 | +2.0% | -35.3 | 0 | 24 of 53 |
| 2014 | 58.43-69.12 | 0/4/47 | -13.4% | -26.7 | 0 | 48 of 51 |
| 2015 | 43.78-61.79 | 34/8/11 | +15.7% | -3.1 | 16 | 24 of 53 |
| 2016 | 43.09-57.49 | 0/0/52 | +44.4% | +7.7 | 39 | 11 of 52 |
| 2017 | 56.40-69.69 | 0/0/52 | +15.6% | -7.5 | 0 | 47 of 52 |
| 2018 | 56.87-78.06 | 3/5/44 | -3.5% | -24.1 | 3 | 48 of 52 |
| 2019 | 57.00-76.51 | 10/26/16 | +42.0% | -5.0 | 44 | 38 of 52 |
| 2020 | 44.09-82.42 | 6/6/41 | +33.8% | +11.2 | 30 | 12 of 53 |
| 2021 | 79.35-105.38 | 0/0/52 | -1.2% | -4.0 | 0 | 31 of 52 |
| 2022 | 73.22-98.51 | 33/6/13 | +30.4% | -6.6 | 25 | 31 of 52 |
| 2023 | 79.51-98.95 | 0/1/51 | +47.0% | -3.8 | 45 | 8 of 52 |
| 2024 | 93.98-132.60 | 0/0/51 | +38.4% | +3.4 | 31 | 15 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 211 | +41.5% | +5.5 | 66% |
| tier ACCUMULATE | 97 | +19.5% | -11.5 | 29% |
| tier WATCHLIST | 93 | +18.4% | -12.6 | 25% |
| tier AVOID | 485 | +17.1% | -8.1 | 31% |
| price below the EPP floor | 158 | +47.6% | +2.9 | 61% |
| price above the EPP floor | 728 | +17.0% | -8.1 | 34% |
| CHEAP on the highest EPS of the history | 219 | +31.7% | -1.4 | 46% |
| CHEAP on a lower EPS | 42 | +83.8% | +29.3 | 100% |
| label holds in every robustness variant | 628 | +25.9% | -4.1 | 39% |
| label changes in some variant | 258 | +11.8% | -10.7 | 38% |

- **CHEAP added information, RICH some, FAIR none.** CHEAP was right on 76% of its dates against 53% for calling every date CHEAP, RICH on 56% against 47%, FAIR on 44% against 58%.
- **CHEAP paid through the hurdle more than through SPY:** 151 of 261 dates cleared 15% a year and 142 beat SPY. In 2011, 2012 and 2022 a CHEAP Emerson mostly lagged the index.
- **The P/E percentile ranked the returns best (Spearman -0.34), then Ratio B (-0.26), the EPP gap (-0.25) and the entry price (-0.21).** Each has the right sign inside all 17 scored years, so they order the weeks of a year better than they order the years.
- **The proxy composite pointed the wrong way** (-0.18; wrong in 7 of 17 years).
- **Below the EPP floor 129 of 158 dates cleared the hurdle, above it 217 of 728.** Against SPY it was 97 of 158 and 245 of 728. The dates below lie in 2008-2009, 2011-2013, 2015, 2020 and 2022.
- **BUY ranks, the other tiers do not:** BUY was right on 83% of its dates (median +41.5%); ACCUMULATE, WATCHLIST and AVOID have medians of +17% to +20%.
- **RICH worked on record EPS and failed on lower ones:** right on 107 of 140 dates when the EPS in use was the highest of the history, on 187 of 388 when it was not. CHEAP on a lower EPS was right on 42 of 42, all from November 2008 to July 2009 and in March and April 2020: two episodes.
- **RICH after a fall in EPS is the recurring failure:** autumn 2009, 2016, late 2020 and 2023-2024. In each, a depressed or newly defined EPS met a price that already looked past it.
- **The kind** is DURABLE throughout.
- **Not scored yet:** 104 RICH dates from 2024-12-27. The 52 with one year behind them returned a median of +20.0%, and 29 beat SPY.
- **Hypotheses, to test elsewhere and never to fold into EMR's method:** (1) a price below the floor, or CHEAP with tier BUY, was worth acting on in this stock; (2) RICH deserves trust on record EPS and little trust when EPS has just fallen or changed its definition; (3) the size of the proxy composite is no reason to buy.
