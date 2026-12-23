# EMR retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 314 EMR weekly dates from 2008-01-04 to 2013-12-31, all Emerson Electric Co. (NYSE: EMR). This paragraph and the next section are about the 105 of 2008-2009; 2010-2013 follows. They are **labels and hypotheses**: never feed them back into the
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
