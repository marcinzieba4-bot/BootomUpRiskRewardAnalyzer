# RTX retrospective findings (hindsight)

The 2010-2013 dates have their own part at the end. This first part holds the patterns seen in `outcome.json` for the 105 RTX weekly dates from 2008-01-04 to 2009-12-31, all United Technologies Corporation (NYSE: UTX). They are **labels and
hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's. The batch was scored only after its point-in-time build, validation outputs,
README section and firewall result were committed and pushed (ea05da4ec, abdacc752, 744775272, 3ec5be563, fff35f5eb), on 2026-12-24. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json`
(`profile_drift`: today DURABLE, risk 1; then CYCLICAL, risk 2) was first seen there. Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is
+32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should do neither, FAIR should land within 15 points of it. The
tables come from `retro/generators/rtx/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2008-01-04 to 2008-01-04) | 1 | -0.7% | -0.7% to -0.7% | 0 | 1 | -26.4% | 0 |
| class FAIR, legacy tier ACCUMULATE (2008-01-11 to 2008-01-11) | 1 | +4.7% | +4.7% to +4.7% | 0 | 1 | -22.5% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-18 to 2008-05-16) | 7 | +3.8% | -5.0% to +10.0% | 0 | 7 | -14.0% | 7 |
| class CHEAP, legacy tier BUY (2008-01-24 to 2008-12-26) | 43 | +11.8% | -4.6% to +68.3% | 13 | 43 | +4.1% | 43 |
| FY07E $4.24 (2008-01-04 to 2008-01-18) | 3 | +4.7% | -0.7% to +10.0% | 0 | 3 | -22.5% | 1 |
| FY08E $4.75 (2008-01-24 to 2008-07-11) | 25 | +3.8% | -5.0% to +16.3% | 0 | 25 | -12.7% | 25 |
| FY08E $4.88 (2008-07-18 to 2008-10-10) | 13 | +13.1% | +6.4% to +59.8% | 2 | 13 | +5.9% | 13 |
| FY08E $4.92 (2008-10-17 to 2008-12-26) | 11 | +61.8% | +41.9% to +68.3% | 11 | 11 | +40.0% | 11 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | +4.7% | -0.7% to +10.0% | 0 | 3 | -22.5% | 1 |
| latest print Q4 2007 (2008-01-24 to 2008-04-11) | 12 | +7.5% | -5.0% to +11.8% | 0 | 12 | -14.6% | 12 |
| latest print Q1 2008 (2008-04-18 to 2008-07-11) | 13 | +3.8% | -0.9% to +16.3% | 0 | 13 | -7.8% | 13 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | +13.1% | +6.4% to +59.8% | 2 | 13 | +5.9% | 13 |
| latest print Q3 2008 (2008-10-17 to 2008-12-26) | 11 | +61.8% | +41.9% to +68.3% | 11 | 11 | +40.0% | 11 |

3y (52 dates with one): 13 of 52 cleared, 52 beat SPY; range +10.2% to +72.6%

1-year total returns: -40.8% to +48.9%. 2-year return less SPY: +10.7 to +27.8 points. Deepest fall inside the two years: -50.0% to -31.6%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-07-22) | 30 | +79.2% | +49.2% to +123.5% | 30 | 30 | +51.1% | 30 |
| class FAIR, legacy tier BUY (2009-07-31 to 2009-07-31) | 1 | +58.3% | +58.3% to +58.3% | 1 | 1 | +46.5% | 0 |
| class RICH, legacy tier BUY (2009-08-07 to 2009-12-31) | 22 | +20.8% | +9.4% to +39.4% | 3 | 18 | +27.7% | 4 |
| FY08E $4.92 (2009-01-02 to 2009-01-16) | 3 | +56.2% | +49.2% to +61.1% | 3 | 3 | +35.8% | 3 |
| FY09E $4.9 (2009-01-22 to 2009-04-17) | 13 | +94.2% | +70.5% to +123.5% | 13 | 13 | +63.0% | 13 |
| FY09E $4.25 (2009-04-22 to 2009-07-17) | 13 | +72.7% | +53.6% to +92.7% | 13 | 13 | +47.9% | 13 |
| FY09E $4.1 (2009-07-22 to 2009-12-31) | 24 | +20.8% | +9.4% to +71.5% | 5 | 20 | +29.1% | 5 |
| latest print Q3 2008 (2009-01-02 to 2009-01-16) | 3 | +56.2% | +49.2% to +61.1% | 3 | 3 | +35.8% | 3 |
| latest print Q4 2008 (2009-01-22 to 2009-04-17) | 13 | +94.2% | +70.5% to +123.5% | 13 | 13 | +63.0% | 13 |
| latest print Q1 2009 (2009-04-22 to 2009-07-17) | 13 | +72.7% | +53.6% to +92.7% | 13 | 13 | +47.9% | 13 |
| latest print Q2 2009 (2009-07-22 to 2009-10-16) | 13 | +23.8% | +17.6% to +71.5% | 4 | 13 | +34.1% | 1 |
| latest print Q3 2009 (2009-10-21 to 2009-12-31) | 11 | +17.2% | +9.4% to +35.0% | 1 | 7 | +18.2% | 4 |

3y (53 dates with one): 23 of 53 cleared, 19 beat SPY; range +21.1% to +126.2%

1-year total returns: +12.6% to +89.0%. 2-year return less SPY: -6.5 to +33.5 points. Deepest fall inside the two years: -31.6% to -17.8%.

Two-year price nearest to: BASE on 89 dates, BEAR on 8, BULL on 8 (both years).

## What the labels suggest (hypotheses only)

- **The call held on 84 of 105 dates: all 80 CHEAP, 4 of 22 RICH, none of 3 FAIR.** The stock beat SPY over two years on 101 of the 105 dates, so "CHEAP beats SPY" was true almost whatever the model said.
  The fairer test is the hurdle: 43 of 80 CHEAP dates cleared 15% a year, against 3 of 22 RICH ones.
- **CHEAP before the fall was a relative call only.** On the 23 CHEAP dates to 2008-06-20 the median two-year return was +1.8% and none cleared the hurdle; the deepest fall inside each window was 45-50%.
  From 2008-10-03 to 2009-07-22 all 43 cleared it, with a median of +70.5%.
- **The distance to the EPP floor separated these two.** At 20% or more under the floor (26 dates) all cleared, median +69%; from there to the floor 15 of 29; up to 10% above it 5 of 23; further above it 1 of 27.
  The rank correlation with the two-year return is -0.67, and still -0.68 on the return less SPY. Price alone gives -0.94 and -0.48: against the market the gap says more than the price does.
- **RICH was right on size and wrong on sign.** The 22 dates returned a median of +20.8% in two years: under the hurdle, yet 3.5 points ahead of SPY. The four that held are the last four, from 2009-12-11.
- **The class turned RICH on a guide, not on a multiple.** BASE carried the 2009 revenue fall (-9.7%) two years forward, while the multiple was still under its median in August. The two-year price landed
  in the BASE scenario on 89 of 105 dates, and in BULL on 8 around the turn (2009-05-01 to 07-31).
- **The tier ranked badly in 2009.** BUY on all 22 RICH dates, because BULL starts from 1999's earnings after its charges.
- **The signals ran against the return** (rank correlation -0.60 with the two-year return): they scored best early in 2008 and worst in 2009. Against SPY the figure is +0.18, close to nothing.
- **The stale $4.65-5.15 range did no harm.** The five dates from 2009-03-20 to 04-17 returned +83% to +106%.
- **Agreement among the robustness variants helped little beyond the class:** the call held on 75 of the 82 dates where all agree and on 9 of the 23 others, but the 80 CHEAP dates explain most of that.

**What could be used from this, once tested elsewhere:** for a cyclical, diversified company, treat CHEAP above the EPP floor as "should beat the market" and only CHEAP well under it as "should earn 15% a year";
do not act on the legacy BUY tier where the class says RICH; and read a RICH call that rests on a falling revenue guide as "no hurdle return", not as a reason to expect a loss.

**Limits.** One company, one crash and one recovery. Weekly dates share almost all of their two-year windows, so the 105 rows are a handful of independent observations.

# 2010-2013 (hindsight)

The 209 weekly dates from 2010-01-08 to 2013-12-31, all United Technologies Corporation (NYSE: UTX), scored on 2026-12-24 only after the build, the validation outputs, the README section and the firewall result were committed and
pushed (dab744e5f, cbb6e2d48, d940a7c4a, 495b4541c). Same definitions as above; every date has its 6-month, 1-, 2- and 3-year horizons. The tables come from `retro/generators/rtx/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2010-01-08 to 2010-01-22) | 3 | +10.6% | +9.7% to +16.2% | 0 | 0 | +13.2% | 3 |
| class RICH, legacy tier ACCUMULATE (2010-01-28 to 2010-07-16) | 13 | +18.2% | +13.7% to +32.5% | 1 | 2 | +16.5% | 11 |
| class RICH, legacy tier WATCHLIST (2010-03-05 to 2010-12-10) | 17 | +10.7% | +6.4% to +22.5% | 0 | 0 | +6.0% | 17 |
| class FAIR, legacy tier BUY (2010-06-04 to 2010-06-04) | 1 | +15.3% | +15.3% to +15.3% | 0 | 0 | +20.2% | 1 |
| class CHEAP, legacy tier BUY (2010-07-02 to 2010-07-02) | 1 | +22.4% | +22.4% to +22.4% | 0 | 0 | +20.5% | 0 |
| class FAIR, legacy tier ACCUMULATE (2010-07-22 to 2010-10-01) | 7 | +15.5% | +10.6% to +23.6% | 0 | 0 | +9.0% | 3 |
| class FAIR, legacy tier WATCHLIST (2010-08-06 to 2010-10-15) | 3 | +10.4% | +7.9% to +12.7% | 0 | 0 | +5.0% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2010-08-20 to 2010-09-03) | 3 | +23.1% | +22.5% to +26.7% | 0 | 0 | +12.8% | 0 |
| class RICH, legacy tier AVOID (2010-12-03 to 2010-12-31) | 4 | +7.6% | +6.3% to +8.7% | 0 | 0 | -0.7% | 4 |
| FY09E $4.1 (2010-01-08 to 2010-01-22) | 3 | +10.6% | +9.7% to +16.2% | 0 | 0 | +13.2% | 3 |
| FY10E $4.53 (2010-01-28 to 2010-04-16) | 12 | +22.0% | +13.3% to +32.5% | 1 | 2 | +11.8% | 10 |
| FY10E $4.58 (2010-04-22 to 2010-07-16) | 13 | +15.3% | +10.6% to +22.4% | 0 | 0 | +14.5% | 12 |
| FY10E $4.65 (2010-07-22 to 2010-10-15) | 13 | +15.5% | +7.9% to +26.7% | 0 | 0 | +9.0% | 3 |
| FY10E $4.7 (2010-10-21 to 2010-12-31) | 11 | +7.8% | +6.3% to +9.7% | 0 | 0 | +1.5% | 11 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +10.6% | +9.7% to +16.2% | 0 | 0 | +13.2% | 3 |
| latest print Q4 2009 (2010-01-28 to 2010-04-16) | 12 | +22.0% | +13.3% to +32.5% | 1 | 2 | +11.8% | 10 |
| latest print Q1 2010 (2010-04-22 to 2010-07-16) | 13 | +15.3% | +10.6% to +22.4% | 0 | 0 | +14.5% | 12 |
| latest print Q2 2010 (2010-07-22 to 2010-10-15) | 13 | +15.5% | +7.9% to +26.7% | 0 | 0 | +9.0% | 3 |
| latest print Q3 2010 (2010-10-21 to 2010-12-31) | 11 | +7.8% | +6.3% to +9.7% | 0 | 0 | +1.5% | 11 |

Three years: 18 of 52 cleared, 5 beat SPY; range +26.2% to +67.3%.
One year: -5.8% to +42.9%. Two years against SPY: -19.9 to +3.7 points.
Deepest fall inside the two-year window: -26.2% to -26.2%.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-07-08) | 5 | +11.9% | +9.6% to +13.4% | 0 | 0 | -1.5% | 5 |
| class RICH, legacy tier WATCHLIST (2011-01-27 to 2011-04-15) | 11 | +13.4% | +9.7% to +19.2% | 0 | 0 | -4.1% | 11 |
| class FAIR, legacy tier ACCUMULATE (2011-03-18 to 2011-07-29) | 2 | +31.7% | +20.7% to +31.7% | 0 | 0 | +5.0% | 2 |
| class FAIR, legacy tier WATCHLIST (2011-04-21 to 2011-07-21) | 12 | +15.8% | +6.7% to +20.8% | 0 | 0 | -2.9% | 8 |
| class CHEAP, legacy tier BUY (2011-08-05 to 2011-12-30) | 20 | +51.3% | +44.1% to +64.7% | 20 | 18 | +27.5% | 20 |
| class CHEAP, legacy tier ACCUMULATE (2011-10-28 to 2011-11-11) | 2 | +40.5% | +38.5% to +40.5% | 2 | 0 | +19.0% | 2 |
| FY10E $4.7 (2011-01-07 to 2011-01-21) | 3 | +13.3% | +11.9% to +13.4% | 0 | 0 | -0.5% | 3 |
| FY11E $5.2 (2011-01-27 to 2011-04-15) | 12 | +13.6% | +9.7% to +20.7% | 0 | 0 | -3.7% | 12 |
| FY11E $5.33 (2011-04-21 to 2011-07-15) | 13 | +13.3% | +6.7% to +19.3% | 0 | 0 | -5.6% | 9 |
| FY11E $5.4 (2011-07-21 to 2011-10-14) | 13 | +50.7% | +20.8% to +64.7% | 11 | 11 | +24.6% | 13 |
| FY11E $5.47 (2011-10-20 to 2011-12-30) | 11 | +50.6% | +38.5% to +61.2% | 11 | 7 | +26.5% | 11 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +13.3% | +11.9% to +13.4% | 0 | 0 | -0.5% | 3 |
| latest print Q4 2010 (2011-01-27 to 2011-04-15) | 12 | +13.6% | +9.7% to +20.7% | 0 | 0 | -3.7% | 12 |
| latest print Q1 2011 (2011-04-21 to 2011-07-15) | 13 | +13.3% | +6.7% to +19.3% | 0 | 0 | -5.6% | 9 |
| latest print Q2 2011 (2011-07-21 to 2011-10-14) | 13 | +50.7% | +20.8% to +64.7% | 11 | 11 | +24.6% | 13 |
| latest print Q3 2011 (2011-10-20 to 2011-12-30) | 11 | +50.6% | +38.5% to +61.2% | 11 | 7 | +26.5% | 11 |

Three years: 13 of 52 cleared, 4 beat SPY; range +33.3% to +70.5%.
One year: -15.9% to +22.1%. Two years against SPY: -16.4 to +9.6 points.
Deepest fall inside the two-year window: -26.2% to -18.4%.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-11-16) | 20 | +59.0% | +38.7% to +67.5% | 20 | 18 | +46.7% | 20 |
| class CHEAP, legacy tier ACCUMULATE (2012-02-24 to 2012-11-09) | 6 | +43.9% | +37.5% to +57.2% | 6 | 3 | +45.6% | 6 |
| class RICH, legacy tier WATCHLIST (2012-03-16 to 2012-12-21) | 4 | +43.7% | +36.8% to +45.6% | 4 | 2 | +35.6% | 0 |
| class FAIR, legacy tier ACCUMULATE (2012-03-23 to 2012-10-24) | 14 | +42.6% | +36.0% to +52.3% | 14 | 6 | +40.4% | 14 |
| class RICH, legacy tier ACCUMULATE (2012-08-17 to 2012-12-28) | 8 | +43.1% | +37.0% to +50.7% | 8 | 0 | +39.5% | 0 |
| FY11E $5.47 (2012-01-06 to 2012-01-20) | 3 | +54.4% | +53.8% to +58.3% | 3 | 3 | +31.4% | 3 |
| FY12E $5.9 (2012-01-26 to 2012-03-09) | 7 | +43.5% | +38.7% to +49.9% | 7 | 6 | +22.3% | 7 |
| FY12E $5.4 (2012-03-16 to 2012-07-20) | 19 | +59.0% | +36.8% to +67.5% | 19 | 19 | +44.8% | 17 |
| FY12E $5.3 (2012-07-27 to 2012-12-28) | 23 | +42.2% | +36.0% to +52.6% | 23 | 1 | +42.2% | 13 |
| latest print Q3 2011 (2012-01-06 to 2012-01-20) | 3 | +54.4% | +53.8% to +58.3% | 3 | 3 | +31.4% | 3 |
| latest print Q4 2011 (2012-01-26 to 2012-04-20) | 13 | +43.9% | +36.8% to +51.7% | 13 | 12 | +25.1% | 11 |
| latest print Q1 2012 (2012-04-25 to 2012-07-20) | 13 | +61.9% | +52.1% to +67.5% | 13 | 13 | +47.5% | 13 |
| latest print Q2 2012 (2012-07-27 to 2012-10-19) | 13 | +40.2% | +36.0% to +52.6% | 13 | 1 | +42.8% | 10 |
| latest print Q3 2012 (2012-10-24 to 2012-12-28) | 10 | +45.9% | +39.1% to +50.7% | 10 | 0 | +42.2% | 3 |

Three years: 25 of 52 cleared, 3 beat SPY; range +19.9% to +73.3%.
One year: +9.1% to +47.2%. Two years against SPY: -8.0 to +15.2 points.
Deepest fall inside the two-year window: -18.4% to -9.5%.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2013-01-04 to 2013-08-30) | 11 | +18.4% | -4.8% to +40.7% | 3 | 0 | +16.2% | 8 |
| class CHEAP, legacy tier ACCUMULATE (2013-01-24 to 2013-03-01) | 3 | +40.1% | +38.0% to +40.4% | 3 | 0 | +25.2% | 3 |
| class FAIR, legacy tier ACCUMULATE (2013-02-01 to 2013-06-28) | 16 | +30.1% | +27.3% to +42.3% | 5 | 0 | +21.7% | 16 |
| class RICH, legacy tier ACCUMULATE (2013-03-22 to 2013-03-22) | 1 | +32.6% | +32.6% to +32.6% | 1 | 0 | +20.8% | 0 |
| class FAIR, legacy tier WATCHLIST (2013-05-10 to 2013-05-10) | 1 | +29.2% | +29.2% to +29.2% | 0 | 0 | +18.7% | 1 |
| class RICH, legacy tier AVOID (2013-07-24 to 2013-12-31) | 21 | -8.2% | -15.7% to -0.8% | 0 | 0 | +1.1% | 21 |
| FY12E $5.3 (2013-01-04 to 2013-01-18) | 3 | +39.2% | +38.8% to +40.7% | 3 | 0 | +31.6% | 0 |
| FY13E $6 (2013-01-24 to 2013-07-19) | 26 | +30.1% | +12.7% to +42.3% | 9 | 0 | +21.4% | 25 |
| FY13E $6.08 (2013-07-24 to 2013-10-18) | 13 | -6.3% | -15.7% to +0.5% | 0 | 0 | +5.6% | 13 |
| FY13E $6.12 (2013-10-23 to 2013-12-31) | 11 | -8.2% | -12.1% to -0.8% | 0 | 0 | -1.0% | 11 |
| latest print Q3 2012 (2013-01-04 to 2013-01-18) | 3 | +39.2% | +38.8% to +40.7% | 3 | 0 | +31.6% | 0 |
| latest print Q4 2012 (2013-01-24 to 2013-04-19) | 13 | +32.8% | +28.5% to +42.3% | 9 | 0 | +22.6% | 12 |
| latest print Q1 2013 (2013-04-24 to 2013-07-19) | 13 | +28.9% | +12.7% to +31.3% | 0 | 0 | +19.3% | 13 |
| latest print Q2 2013 (2013-07-24 to 2013-10-18) | 13 | -6.3% | -15.7% to +0.5% | 0 | 0 | +5.6% | 13 |
| latest print Q3 2013 (2013-10-23 to 2013-12-31) | 11 | -8.2% | -12.1% to -0.8% | 0 | 0 | -1.0% | 11 |

Three years: 0 of 53 cleared, 0 beat SPY; range -1.7% to +22.7%.
One year: -4.4% to +36.2%. Two years against SPY: -34.5 to -1.5 points.
Deepest fall inside the two-year window: -30.0% to -17.4%.

## What the 2010-2013 labels suggest (hypotheses only)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 55 | +50.6% | +22.4% to +67.5% | 51 | 39 | 51 |
| FAIR | 56 | +29.0% | +6.7% to +52.3% | 19 | 6 | 45 |
| RICH | 98 | +13.3% | -15.7% to +50.7% | 17 | 4 | 80 |
| all dates | 209 | +26.7% | -15.7% to +67.5% | 87 | 49 | 176 |

- **The classes ranked the return here.** CHEAP cleared the hurdle on 51 of 55 dates, FAIR on 19 of 56, RICH on 17 of 98. The stock beat SPY on only 49 of 209 dates, 39 of them CHEAP, so this is not the market's rise alone.
- **The multiple did the work, the signals did not.** The P/E percentile has a rank correlation of -0.80 with the two-year return (-0.71 less SPY), the distance to the EPP floor -0.81 (-0.70), the adjusted gap +0.71 (+0.55), and the signals' own composite -0.13 (-0.24).
  In 2008-2009 the signals also ran against the return.
- **Distance to the floor, again:** under 10% above it, 32 of 37 dates cleared the hurdle; 10-20%, 47 of 82; 20-30%, 8 of 58; 30% or more, none of 32.
- **RICH worked at both ends and failed in the middle.** It held on 51 of 53 dates to July 2011 (median +13.4%) and on all 29 from April 2013 (median -6.3%). It failed on all 16 from March 2012 to March 2013 (median +42%): the multiple stood near its median, and the
  signals were weak from the businesses sold, Goodrich's lower margin and the restructuring.
- **The 2012 failures are absolute, not relative.** 14 of those 16 dates trailed SPY, which returned more still. A RICH call there cost an investor the hurdle, not an edge over the index.
- **The base-business guide did no harm.** The seven CHEAP dates on $5.80-6.00 returned +39% to +50%; the six after the change of basis (RICH and FAIR) returned +37% to +52%. The class changed; the outcome did not.
- **The tier ranked well this time:** BUY median +51%, ACCUMULATE +33%, WATCHLIST +14%, AVOID -5% with none of 30 clearing. In 2009 it was misled by 1999's trough, which had left by then.
- **Agreement among the robustness variants helped a little:** the call held on 74 of 86 dates where all agree, 66 of 78 where two classes show and 36 of 45 where all three do.

**What could be used from this, once tested elsewhere:** for a company like this one, rank dates by the P/E percentile and the distance to the EPP floor first. Treat under 10% above the floor as the zone where 15% a year was plausible, and 30% or more above it, or AVOID, as the zone
where it was not. Distrust a RICH call that rests on weak signals while the multiple is near its median and a large purchase is being absorbed.

**Limits.** One company and one market rise. The 209 rows share almost all of their two-year windows: August 2011 to July 2012 is one buying opportunity, and the second half of 2013 one top.
