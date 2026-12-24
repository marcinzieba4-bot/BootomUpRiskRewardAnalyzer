# RTX retrospective findings (hindsight)

The 2010-2013, the 2014-2017, the 2018-2021 and the 2022-2026 dates have their own parts after it, and a last part covers all years. This first part holds the patterns seen in `outcome.json` for the 105 RTX weekly dates from 2008-01-04 to 2009-12-31, all United Technologies Corporation (NYSE: UTX). They are **labels and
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

# 2014-2017 (hindsight)

Patterns in `outcome.json` for the 209 weekly dates from 2014-01-03 to 2017-12-29, still United Technologies Corporation (NYSE: UTX). They were scored on 2026-12-24, only after the build, validation outputs, README section and firewall result were
committed and pushed (be90b772a, 6e311c122, 98570dbd1). Every date has all its horizons. Three-year windows of dates from April 2017 on cross the distributions of April 2020, which Yahoo's series books as one factor of 1.589; the
scoring uses 1.6954, what holders received by the closes of the day before (`restate_factor` in `retro/retro_tool.py`). That raised 39 three-year returns by 5 to 7 points on 2026-12-24; no other horizon, call or class moved. The tables come from `retro/generators/rtx/findings_tables.py 2014,2015,2016,2017`.

## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-12-26) | 33 | -9.5% | -20.7% to +3.0% | 0 | 0 | -13.7% | 33 |
| class RICH, legacy tier WATCHLIST (2014-07-23 to 2014-11-28) | 16 | +3.1% | -2.7% to +8.1% | 0 | 0 | -8.9% | 16 |
| class RICH, legacy tier ACCUMULATE (2014-10-10 to 2014-10-17) | 2 | +5.2% | +3.2% to +5.2% | 0 | 0 | -0.8% | 2 |
| class FAIR, legacy tier ACCUMULATE (2014-10-22 to 2014-10-22) | 1 | +2.6% | +2.6% to +2.6% | 0 | 0 | -1.8% | 1 |
| FY13E $6.12 (2014-01-03 to 2014-01-17) | 3 | -16.3% | -20.7% to -10.5% | 0 | 0 | -6.3% | 3 |
| FY14E $6.7 (2014-01-23 to 2014-04-17) | 13 | -12.3% | -20.7% to -6.0% | 0 | 0 | -11.6% | 13 |
| FY14E $6.75 (2014-04-23 to 2014-07-18) | 13 | -9.0% | -12.3% to -2.7% | 0 | 0 | -15.4% | 13 |
| FY14E $6.8 (2014-07-23 to 2014-12-26) | 23 | +3.0% | -2.7% to +8.1% | 0 | 0 | -9.2% | 23 |
| latest print Q3 2013 (2014-01-03 to 2014-01-17) | 3 | -16.3% | -20.7% to -10.5% | 0 | 0 | -6.3% | 3 |
| latest print Q4 2013 (2014-01-23 to 2014-04-17) | 13 | -12.3% | -20.7% to -6.0% | 0 | 0 | -11.6% | 13 |
| latest print Q1 2014 (2014-04-23 to 2014-07-18) | 13 | -9.0% | -12.3% to -2.7% | 0 | 0 | -15.4% | 13 |
| latest print Q2 2014 (2014-07-23 to 2014-10-17) | 13 | +3.2% | -2.7% to +8.1% | 0 | 0 | -8.4% | 13 |
| latest print Q3 2014 (2014-10-22 to 2014-12-26) | 10 | +1.6% | -1.2% to +4.6% | 0 | 0 | -9.2% | 10 |

Three years: 0 of 52 cleared, 0 beat SPY; range +1.3% to +27.2%.
One year: -17.9% to +10.3%. Two years against SPY: -32.0 to -5.6 points.
Deepest fall inside the two-year window: -31.8% to -30.0%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-07-22) | 30 | +2.8% | -5.4% to +26.7% | 0 | 1 | -9.5% | 29 |
| class RICH, legacy tier WATCHLIST (2015-07-31 to 2015-12-31) | 13 | +26.5% | +23.3% to +38.3% | 2 | 6 | +17.8% | 7 |
| class RICH, legacy tier ACCUMULATE (2015-08-21 to 2015-12-18) | 9 | +33.6% | +24.5% to +43.0% | 5 | 7 | +23.9% | 2 |
| class CHEAP, legacy tier BUY (2015-09-25 to 2015-09-25) | 1 | +37.0% | +37.0% to +37.0% | 1 | 1 | +29.5% | 1 |
| FY14E $6.8 (2015-01-02 to 2015-01-23) | 4 | -0.2% | -3.7% to +2.3% | 0 | 0 | -12.0% | 4 |
| FY15E $6.95 (2015-01-28 to 2015-06-12) | 20 | +0.2% | -5.4% to +8.4% | 0 | 0 | -9.5% | 20 |
| FY15E $6.7 (2015-06-19 to 2015-07-17) | 5 | +15.9% | +10.6% to +16.4% | 0 | 0 | +0.3% | 5 |
| FY15E $6.22 (2015-07-22 to 2015-12-31) | 24 | +29.6% | +23.3% to +43.0% | 8 | 15 | +20.6% | 10 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | -0.2% | -3.7% to +2.3% | 0 | 0 | -12.0% | 4 |
| latest print Q4 2014 (2015-01-28 to 2015-04-17) | 12 | -1.0% | -5.4% to +2.9% | 0 | 0 | -11.7% | 12 |
| latest print Q1 2015 (2015-04-22 to 2015-07-17) | 13 | +7.9% | +2.8% to +16.4% | 0 | 0 | -7.2% | 13 |
| latest print Q2 2015 (2015-07-22 to 2015-10-16) | 13 | +29.6% | +23.3% to +37.0% | 4 | 10 | +20.6% | 4 |
| latest print Q3 2015 (2015-10-21 to 2015-12-31) | 11 | +28.8% | +23.9% to +43.0% | 4 | 5 | +19.7% | 6 |

Three years: 7 of 53 cleared, 13 beat SPY; range +8.3% to +69.3%.
One year: -27.5% to +20.8%. Two years against SPY: -20.9 to +5.7 points.
Deepest fall inside the two-year window: -31.8% to -11.9%.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2016-01-08 to 2016-01-08) | 1 | +52.8% | +52.8% to +52.8% | 1 | 1 | +30.0% | 0 |
| class RICH, legacy tier BUY (2016-01-15 to 2016-02-19) | 6 | +62.8% | +50.9% to +65.8% | 6 | 6 | +37.5% | 0 |
| class RICH, legacy tier WATCHLIST (2016-02-26 to 2016-11-04) | 25 | +31.8% | +23.5% to +44.2% | 11 | 8 | +23.3% | 14 |
| class RICH, legacy tier AVOID (2016-04-15 to 2016-12-30) | 20 | +26.2% | +1.0% to +30.0% | 0 | 1 | +17.4% | 19 |
| FY15E $6.22 (2016-01-08 to 2016-01-22) | 3 | +62.8% | +52.8% to +65.7% | 3 | 3 | +37.1% | 0 |
| FY16E $6.45 (2016-01-28 to 2016-07-22) | 26 | +30.8% | +21.6% to +65.8% | 8 | 6 | +22.4% | 18 |
| FY16E $6.53 (2016-07-27 to 2016-10-21) | 13 | +33.9% | +27.3% to +43.9% | 7 | 6 | +22.6% | 6 |
| FY16E $6.58 (2016-10-26 to 2016-12-30) | 10 | +23.7% | +1.0% to +31.2% | 0 | 1 | +19.0% | 9 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +62.8% | +52.8% to +65.7% | 3 | 3 | +37.1% | 0 |
| latest print Q4 2015 (2016-01-28 to 2016-04-22) | 13 | +39.5% | +21.6% to +65.8% | 8 | 6 | +23.3% | 5 |
| latest print Q1 2016 (2016-04-28 to 2016-07-22) | 13 | +29.5% | +22.7% to +31.8% | 0 | 0 | +21.4% | 13 |
| latest print Q2 2016 (2016-07-27 to 2016-10-21) | 13 | +33.9% | +27.3% to +43.9% | 7 | 6 | +22.6% | 6 |
| latest print Q3 2016 (2016-10-26 to 2016-12-30) | 10 | +23.7% | +1.0% to +31.2% | 0 | 1 | +19.0% | 9 |

Three years: 3 of 52 cleared, 3 beat SPY; range +23.7% to +55.2%.
One year: +8.3% to +32.3%. Two years against SPY: -14.1 to +12.8 points.
Deepest fall inside the two-year window: -28.2% to -11.4%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +17.9% | +0.0% to +33.1% | 1 | 11 | +8.9% | 41 |
| FY16E $6.58 (2017-01-06 to 2017-01-20) | 3 | +4.8% | +0.0% to +7.8% | 0 | 0 | +14.8% | 3 |
| FY17E $6.45 (2017-01-26 to 2017-07-21) | 26 | +15.6% | +8.1% to +25.7% | 0 | 0 | +9.9% | 26 |
| FY17E $6.53 (2017-07-26 to 2017-10-20) | 13 | +17.9% | +12.2% to +27.3% | 0 | 3 | +9.6% | 10 |
| FY17E $6.61 (2017-10-25 to 2017-12-29) | 10 | +25.9% | +22.0% to +33.1% | 1 | 8 | +7.5% | 2 |
| latest print Q3 2016 (2017-01-06 to 2017-01-20) | 3 | +4.8% | +0.0% to +7.8% | 0 | 0 | +14.8% | 3 |
| latest print Q4 2016 (2017-01-26 to 2017-04-21) | 13 | +17.0% | +10.0% to +25.7% | 0 | 0 | +12.3% | 13 |
| latest print Q1 2017 (2017-04-27 to 2017-07-21) | 13 | +12.8% | +8.1% to +23.3% | 0 | 0 | +4.8% | 13 |
| latest print Q2 2017 (2017-07-26 to 2017-10-20) | 13 | +17.9% | +12.2% to +27.3% | 0 | 3 | +9.6% | 10 |
| latest print Q3 2017 (2017-10-25 to 2017-12-29) | 10 | +25.9% | +22.0% to +33.1% | 1 | 8 | +7.5% | 2 |

Three years: 0 of 52 cleared, 0 beat SPY; range -14.7% to +48.6%.
One year: -15.2% to +27.5%. Two years against SPY: -15.4 to +8.1 points.
Deepest fall inside the two-year window: -28.2% to -28.2%.

## What the 2014-2017 labels suggest (hypotheses only)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 1 | +37.0% | +37.0% to +37.0% | 1 | 1 | 1 |
| FAIR | 1 | +2.6% | +2.6% to +2.6% | 0 | 0 | 1 |
| RICH | 207 | +16.0% | -20.7% to +65.8% | 26 | 41 | 163 |
| all dates | 209 | +16.0% | -20.7% to +65.8% | 27 | 42 | 165 |
| tier BUY | 7 | +54.4% | +37.0% to +65.8% | 7 | 7 | 1 |
| tier ACCUMULATE | 13 | +29.6% | +2.6% to +52.8% | 6 | 8 | 5 |
| tier WATCHLIST | 54 | +27.4% | -2.7% to +44.2% | 13 | 14 | 37 |
| tier AVOID | 135 | +11.3% | -20.7% to +33.1% | 1 | 13 | 122 |

- **RICH was right as an average and blind as a ranking.** It held on 163 of 207 dates, but it was the label on all but two, so it could not point to the best ones. The stock itself did that: only 27 of 209 dates cleared 15% a year.
- **The missed opportunity was January and February 2016.** Under the 20th percentile of the multiple, all six RICH dates cleared the hurdle and beat SPY (median +62.8%). The class read a low growth guide and a quarter with $1.6B of charges; the tier said BUY.
- **Distance to the EPP floor ranked the dates, for the third range running:** under 10% above it, all 11 dates cleared; 10-20%, 15 of 62; 20-30%, 1 of 66; 30% or more, none of 70 (median -0.6%). Its rank correlation with the two-year return is -0.73 (-0.60 less SPY),
  against -0.64 (-0.53) for the P/E percentile.
- **The adjusted gap and the signals did not help.** The gap's correlation is +0.16. The signals' composite is -0.47: weak quarters came near the low and strong ones near the top. It also had the wrong sign in both earlier ranges.
- **The tier beat the class where they disagreed.** The 18 RICH dates with ACCUMULATE or BUY returned a median of +37.9%, 12 cleared the hurdle and 14 beat SPY.
- **The basis mismatch of 2015 cost calls.** On the 27 dates whose sales guide without Sikorsky was read on 2014 with it, RICH dominated and only 10 calls held (median +29.6%, 18 beat SPY). A like-for-like base would have moved only 3 classes, so the basis explains a small part.
- **Agreement among the variants said nothing:** 202 of 209 dates agree, because growth of 2-5% a year fails the hurdle under every variant.

**What could be used from this, once tested elsewhere:** for a slow grower like this one, treat the class as a statement on the 15% hurdle and rank dates by the distance to the EPP floor, then by the P/E percentile. Under 10% above the floor was the zone to buy here and in 2010-2013 (43 of 48 dates cleared), whatever the class said; ahead of the 2008 crash the same zone was a trap (5 of 23 in 2008-2009). At 30% or more above it no
date paid the hurdle in 2010-2013 or here. Do not read a quarter of one-off charges as a signal to sell when the multiple is already in its lowest fifth.

**Limits.** One company, one slow market stretch and one sharp low. The 11 dates near the floor are essentially one opportunity: nine lie between January and March 2016, one in September 2015 and one in October 2016. Weekly rows share almost all of their windows.

# 2018-2021 (hindsight)

Patterns in `outcome.json` for the 179 weekly dates from 2018-01-05 to 2021-12-31: United Technologies Corporation (NYSE: UTX) to 2020-03-27, Raytheon Technologies Corporation (NYSE: RTX) from 2020-10-28; the 30 dates between are refused and have no outcome. They were scored on 2026-12-24, only after
the build, validation outputs, README section and firewall result were committed and pushed (048e9b9a5, c95398b24, 4bba30150). Every date has all its horizons. Returns that cross 2020-04-03 count the Carrier and Otis shares once, through the factor of 1.6954 (`restate_factor` in `retro/retro_tool.py`), as if
they were sold that day for the share. The tables come from `retro/generators/rtx/findings_tables.py 2018,2019,2020,2021`.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-11-23) | 46 | -11.7% | -34.0% to +30.1% | 0 | 0 | +1.1% | 46 |
| class FAIR, legacy tier WATCHLIST (2018-10-24 to 2018-12-14) | 4 | +6.2% | -8.2% to +8.8% | 0 | 0 | -3.3% | 0 |
| class CHEAP, legacy tier BUY (2018-12-21 to 2018-12-28) | 2 | +19.5% | +17.0% to +19.5% | 0 | 0 | +8.0% | 0 |
| FY17E $6.61 (2018-01-05 to 2018-01-19) | 3 | +17.9% | +15.4% to +20.9% | 0 | 0 | -0.9% | 3 |
| FY18E $6.97 (2018-01-25 to 2018-04-20) | 13 | -5.8% | -34.0% to +30.1% | 0 | 0 | +7.1% | 13 |
| FY18E $7.05 (2018-04-25 to 2018-07-20) | 13 | -11.3% | -17.7% to +3.2% | 0 | 0 | +3.3% | 13 |
| FY18E $7.17 (2018-07-25 to 2018-10-19) | 13 | -16.9% | -24.3% to -13.7% | 0 | 0 | -6.7% | 13 |
| FY18E $7.25 (2018-10-24 to 2018-11-23) | 5 | -8.2% | -21.1% to +0.2% | 0 | 0 | -10.0% | 4 |
| FY18E $7.15 (2018-11-30 to 2018-12-28) | 5 | +8.8% | +4.8% to +19.5% | 0 | 0 | -3.3% | 0 |
| latest print Q3 2017 (2018-01-05 to 2018-01-19) | 3 | +17.9% | +15.4% to +20.9% | 0 | 0 | -0.9% | 3 |
| latest print Q4 2017 (2018-01-25 to 2018-04-20) | 13 | -5.8% | -34.0% to +30.1% | 0 | 0 | +7.1% | 13 |
| latest print Q1 2018 (2018-04-25 to 2018-07-20) | 13 | -11.3% | -17.7% to +3.2% | 0 | 0 | +3.3% | 13 |
| latest print Q2 2018 (2018-07-25 to 2018-10-19) | 13 | -16.9% | -24.3% to -13.7% | 0 | 0 | -6.7% | 13 |
| latest print Q3 2018 (2018-10-24 to 2018-12-28) | 10 | +4.8% | -21.1% to +19.5% | 0 | 0 | -3.5% | 4 |

Three years: 0 of 52 cleared, 0 beat SPY; range -11.9% to +47.5%.
One year: -17.4% to +45.5%. Two years against SPY: -48.0 to -0.9 points.
Deepest fall inside the two-year window: -52.2% to -28.2%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-10-23) | 36 | +13.8% | +0.5% to +25.1% | 0 | 0 | -8.0% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2019-01-11 to 2019-01-11) | 1 | +13.2% | +13.2% to +13.2% | 0 | 0 | +2.4% | 0 |
| class FAIR, legacy tier ACCUMULATE (2019-01-18 to 2019-01-18) | 1 | +8.4% | +8.4% to +8.4% | 0 | 0 | -1.8% | 0 |
| class RICH, legacy tier BUY (2019-04-24 to 2019-12-06) | 7 | +4.1% | -0.8% to +7.4% | 0 | 0 | -6.9% | 7 |
| class FAIR, legacy tier BUY (2019-09-27 to 2019-10-18) | 2 | +17.2% | +13.3% to +17.2% | 0 | 0 | -2.7% | 0 |
| class RICH, legacy tier ACCUMULATE (2019-11-08 to 2019-12-27) | 5 | +0.5% | -3.7% to +7.6% | 0 | 0 | -7.1% | 5 |
| FY18E $7.15 (2019-01-04 to 2019-01-18) | 3 | +13.2% | +8.4% to +14.1% | 0 | 0 | +2.4% | 0 |
| FY19E $7.85 (2019-01-24 to 2019-04-18) | 13 | +4.4% | +0.5% to +12.0% | 0 | 0 | -13.7% | 0 |
| FY19E $7.9 (2019-04-24 to 2019-07-19) | 13 | +15.6% | +2.2% to +25.1% | 0 | 0 | -9.3% | 2 |
| FY19E $7.97 (2019-07-24 to 2019-10-18) | 13 | +16.4% | +7.4% to +22.6% | 0 | 0 | -4.4% | 1 |
| FY19E $8.1 (2019-10-23 to 2019-12-27) | 10 | +4.1% | -3.7% to +15.9% | 0 | 0 | -6.9% | 9 |
| latest print Q3 2018 (2019-01-04 to 2019-01-18) | 3 | +13.2% | +8.4% to +14.1% | 0 | 0 | +2.4% | 0 |
| latest print Q4 2018 (2019-01-24 to 2019-04-18) | 13 | +4.4% | +0.5% to +12.0% | 0 | 0 | -13.7% | 0 |
| latest print Q1 2019 (2019-04-24 to 2019-07-19) | 13 | +15.6% | +2.2% to +25.1% | 0 | 0 | -9.3% | 2 |
| latest print Q2 2019 (2019-07-24 to 2019-10-18) | 13 | +16.4% | +7.4% to +22.6% | 0 | 0 | -4.4% | 1 |
| latest print Q3 2019 (2019-10-23 to 2019-12-27) | 10 | +4.1% | -3.7% to +15.9% | 0 | 0 | -6.9% | 9 |

Three years: 0 of 52 cleared, 0 beat SPY; range +8.0% to +51.5%.
One year: -35.1% to +46.0%. Two years against SPY: -52.2 to -25.9 points.
Deepest fall inside the two-year window: -52.2% to -52.2%.

## 2020 (23 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2020-01-03 to 2020-01-24) | 4 | +4.5% | +0.4% to +5.6% | 0 | 0 | -7.4% | 4 |
| class RICH, legacy tier WATCHLIST (2020-01-29 to 2020-02-21) | 3 | +7.2% | +4.5% to +8.3% | 0 | 0 | -6.1% | 3 |
| class RICH, legacy tier AVOID (2020-02-07 to 2020-02-07) | 1 | +5.8% | +5.8% to +5.8% | 0 | 0 | -8.5% | 1 |
| class CHEAP, legacy tier BUY (2020-02-28 to 2020-11-13) | 8 | +69.6% | +38.4% to +108.4% | 8 | 6 | +52.8% | 8 |
| class CHEAP, legacy tier ACCUMULATE (2020-11-20 to 2020-12-31) | 4 | +47.0% | +42.7% to +47.2% | 4 | 4 | +33.0% | 4 |
| class FAIR, legacy tier ACCUMULATE (2020-11-27 to 2020-12-11) | 3 | +40.5% | +37.5% to +42.3% | 3 | 3 | +25.5% | 0 |
| FY19E $8.1 (2020-01-03 to 2020-01-24) | 4 | +4.5% | +0.4% to +5.6% | 0 | 0 | -7.4% | 4 |
| FY20E $8.26 (2020-01-29 to 2020-03-27) | 9 | +38.4% | +4.5% to +108.4% | 5 | 3 | +11.4% | 9 |
| FY20E $4.06 (2020-10-28 to 2020-12-31) | 10 | +47.0% | +37.5% to +89.5% | 10 | 10 | +33.0% | 7 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +4.5% | +0.4% to +5.6% | 0 | 0 | -7.4% | 4 |
| latest print Q4 2019 (2020-01-29 to 2020-03-27) | 9 | +38.4% | +4.5% to +108.4% | 5 | 3 | +11.4% | 9 |
| latest print Q3 2020 (2020-10-28 to 2020-12-31) | 10 | +47.0% | +37.5% to +89.5% | 10 | 10 | +33.0% | 7 |

Three years: 4 of 23 cleared, 6 beat SPY; range +12.3% to +113.0%.
One year: -23.9% to +74.2%. Two years against SPY: -51.3 to +66.8 points.
Deepest fall inside the two-year window: -52.2% to -22.8%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2021-01-08 to 2021-01-15) | 2 | +52.6% | +48.6% to +52.6% | 2 | 2 | +36.2% | 2 |
| class CHEAP, legacy tier BUY (2021-01-22 to 2021-01-22) | 1 | +45.8% | +45.8% to +45.8% | 1 | 1 | +39.6% | 1 |
| class FAIR, legacy tier WATCHLIST (2021-01-27 to 2021-01-27) | 1 | +58.4% | +58.4% to +58.4% | 1 | 1 | +44.3% | 0 |
| class RICH, legacy tier AVOID (2021-02-05 to 2021-12-31) | 48 | +12.8% | -18.2% to +44.3% | 8 | 35 | +10.7% | 13 |
| FY20E $4.06 (2021-01-08 to 2021-01-22) | 3 | +48.6% | +45.8% to +52.6% | 3 | 3 | +36.2% | 3 |
| FY21E $4.06 (2021-01-27 to 2021-12-31) | 49 | +12.8% | -18.2% to +58.4% | 9 | 36 | +10.7% | 13 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | +48.6% | +45.8% to +52.6% | 3 | 3 | +36.2% | 3 |
| latest print Q4 2020 (2021-01-27 to 2021-04-23) | 13 | +35.4% | +27.6% to +58.4% | 9 | 13 | +22.6% | 0 |
| latest print Q1 2021 (2021-04-28 to 2021-07-23) | 13 | +17.4% | +10.0% to +25.3% | 0 | 13 | +10.5% | 0 |
| latest print Q2 2021 (2021-07-28 to 2021-10-22) | 13 | +1.5% | -18.2% to +8.4% | 0 | 5 | +9.0% | 8 |
| latest print Q3 2021 (2021-10-27 to 2021-12-31) | 10 | +1.8% | -6.3% to +7.0% | 0 | 5 | +6.6% | 5 |

Three years: 4 of 52 cleared, 35 beat SPY; range +23.0% to +54.2%.
One year: -6.8% to +39.4%. Two years against SPY: -19.1 to +47.7 points.
Deepest fall inside the two-year window: -33.9% to -22.8%.

## What the 2018-2021 labels suggest (hypotheses only)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 54 | +16.4% | +0.5% to +108.4% | 15 | 13 | 15 |
| FAIR | 11 | +13.3% | -8.2% to +58.4% | 4 | 4 | 0 |
| RICH | 114 | +3.0% | -34.0% to +44.3% | 8 | 35 | 79 |
| all dates | 179 | +7.4% | -34.0% to +108.4% | 27 | 52 | 94 |
| tier BUY | 56 | +14.1% | -0.8% to +108.4% | 9 | 7 | 16 |
| tier ACCUMULATE | 20 | +13.2% | -3.7% to +52.6% | 9 | 9 | 15 |
| tier WATCHLIST | 8 | +7.2% | -8.2% to +58.4% | 1 | 1 | 3 |
| tier AVOID | 95 | +1.5% | -34.0% to +44.3% | 8 | 35 | 60 |

- **CHEAP failed on all 39 dates of December 2018 to October 2019, and held on all 15 from February 2020 to January 2021.** In 2019 the call rested on a bought growth rate: Rockwell Collins lifted the sales guide by about 16%, BASE carried it two years on, and the multiple was ordinary (the 12th to
  81st percentile). None of those dates cleared the hurdle or beat SPY; the median return was +13.8% in 2019. The README names that growth as the call's support, before any outcome.
- **The low of March 2020 was the opportunity, and the model saw it.** On the four dates below the EPP floor (2020-03-13, 03-20, 03-27 and 2020-10-28) the class was CHEAP, the tier BUY and the percentile 0 to 1. They returned +62% to +108%, and all four beat SPY.
- **RICH was right to November 2018 (46 of 46) and too cautious in 2021 (13 of 48).** In 2021 it stood on 2019's $4.06 while earnings recovered. 35 of the 48 beat SPY, though only 8 cleared the hurdle, all by April.
- **Distance to the EPP floor ranked the dates least badly again,** but weaker: its rank correlation with the two-year return is -0.27, against -0.73 in 2014-2017. Within the two halves it is -0.36 (to March 2020) and -0.88 (from October 2020). Under the floor 4 of 4 cleared; 0-10% above it 2 of 6; 10-20% 4 of 14;
  20-30% 10 of 62; 30-40% 6 of 51; over 40% 1 of 42.
- **The signals had the wrong sign for the fourth range running** (-0.75): the best quarters came before the pandemic, the worst at the start of the recovery.
- **The tier was no better than the class.** BUY held on 2019 as well, and cleared on 9 of 56 dates.
- **Agreement among the variants helped little:** 67 of 118 calls held where all eight agreed, 27 of 61 where they did not.
- **The refused dates were expensive to refuse.** From April to October 2020 the share stood at $50 to $72. The rule refused them for want of a filing, and a CHEAP label there would have come from setting $8.26 of the old company against the new share. That the shares then rose doesn't make that reading right.

**What could be used from this, once tested elsewhere:** check what CHEAP rests on before acting on it. When BASE is above the hurdle only because a purchase entered the sales guide, and the price stands more than 10% above the EPP floor, treat the call as no call. The combination that paid here was a price below the floor with the
multiple in its lowest tenth. After a spin-off or a large merger, wait for a full year on the share's own basis: 2021's RICH came from a year too old to say much.

**Limits.** One company, one crash and one recovery. The four dates below the floor are two moments. The windows of 99 dates, 2018-03-23 to 2020-02-07, hold the same fall of 52%. Weekly rows share almost all of their windows. The 2019 result and the 2020 result are each a single bet, counted many times.

# 2022-2026 (hindsight)

Patterns in `outcome.json` for the 259 weekly dates from 2022-01-07 to 2026-12-18: Raytheon Technologies Corporation (NYSE: RTX) to 2023-07-14, RTX Corporation from 2023-07-21. They were scored on 2026-12-24, on closes to 2026-12-23, only after the build, validation outputs, README section and
firewall result were committed and pushed (2cefd5223, 83085458f, 8be3503d3). 155 dates have a two-year horizon (to 2024-12-20). 52 more have a one-year horizon only (2024-12-27 to 2025-12-19), and the 52 dates of 2025-12-26 to 2026-12-18 have no one-year result yet.
The tables come from `retro/generators/rtx/findings_tables.py 2022,2023,2024,2025,2026`.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 52 | +18.9% | -5.1% to +56.6% | 10 | 2 | -1.5% | 41 |
| FY21E $4.06 (2022-01-07 to 2022-01-21) | 3 | -0.6% | -1.6% to +3.2% | 0 | 0 | -0.5% | 3 |
| FY22E $2.58 (2022-01-26 to 2022-12-30) | 49 | +20.1% | -5.1% to +56.6% | 10 | 2 | -1.6% | 38 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | -0.6% | -1.6% to +3.2% | 0 | 0 | -0.5% | 3 |
| latest print Q4 2021 (2022-01-26 to 2022-04-22) | 13 | +0.5% | -5.1% to +6.6% | 0 | 0 | -9.6% | 13 |
| latest print Q1 2022 (2022-04-27 to 2022-07-22) | 13 | +15.1% | +7.2% to +22.8% | 0 | 0 | -5.7% | 13 |
| latest print Q2 2022 (2022-07-27 to 2022-10-21) | 13 | +45.4% | +27.6% to +56.6% | 8 | 2 | +6.9% | 4 |
| latest print Q3 2022 (2022-10-26 to 2022-12-30) | 10 | +26.7% | +18.9% to +43.5% | 2 | 0 | +7.6% | 8 |

Three years: 32 of 52 cleared, 41 beat SPY; range +20.2% to +113.4%.
One year: -16.2% to +15.7%. Two years against SPY: -39.2 to +5.3 points.
Deepest fall inside the two-year window: -33.9% to -33.7%.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 48 | +54.9% | +16.0% to +134.3% | 40 | 31 | +26.7% | 7 |
| class FAIR, legacy tier WATCHLIST (2023-09-22 to 2023-10-20) | 4 | +134.4% | +128.5% to +149.2% | 4 | 4 | +87.8% | 0 |
| FY22E $2.58 (2023-01-06 to 2023-01-20) | 3 | +24.2% | +16.0% to +33.4% | 1 | 0 | +9.8% | 2 |
| FY23E $3.51 (2023-01-25 to 2023-12-29) | 49 | +60.4% | +24.6% to +149.2% | 43 | 35 | +30.2% | 5 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | +24.2% | +16.0% to +33.4% | 1 | 0 | +9.8% | 2 |
| latest print Q4 2022 (2023-01-25 to 2023-04-21) | 13 | +32.2% | +24.6% to +44.7% | 7 | 2 | +15.1% | 5 |
| latest print Q1 2023 (2023-04-26 to 2023-07-21) | 13 | +48.2% | +33.2% to +62.4% | 13 | 10 | +25.7% | 0 |
| latest print Q2 2023 (2023-07-26 to 2023-10-20) | 13 | +92.0% | +84.0% to +149.2% | 13 | 13 | +57.7% | 0 |
| latest print Q3 2023 (2023-10-25 to 2023-12-29) | 10 | +125.3% | +110.4% to +134.3% | 10 | 10 | +75.5% | 0 |

Three years: 51 of the 51 dates with one cleared and beat SPY; range +86.2% to +177.8%.
One year: -14.4% to +82.5%. Two years against SPY: -40.9 to +89.5 points.
Deepest fall inside the two-year window: -33.7% to -16.2%.

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 51 | +81.2% | +52.2% to +142.1% | 51 | 51 | +65.6% | 0 |
| FY23E $3.51 (2024-01-05 to 2024-01-19) | 3 | +130.5% | +126.5% to +142.1% | 3 | 3 | +73.6% | 0 |
| FY24E $2.23 (2024-01-24 to 2024-12-20) | 48 | +80.8% | +52.2% to +136.6% | 48 | 48 | +64.8% | 0 |
| latest print Q3 2023 (2024-01-05 to 2024-01-19) | 3 | +130.5% | +126.5% to +142.1% | 3 | 3 | +73.6% | 0 |
| latest print Q4 2023 (2024-01-24 to 2024-04-19) | 13 | +124.2% | +98.1% to +136.6% | 13 | 13 | +71.2% | 0 |
| latest print Q1 2024 (2024-04-24 to 2024-07-19) | 13 | +77.7% | +68.7% to +103.8% | 13 | 13 | +68.1% | 0 |
| latest print Q2 2024 (2024-07-26 to 2024-10-18) | 13 | +74.1% | +52.2% to +96.6% | 13 | 13 | +56.9% | 0 |
| latest print Q3 2024 (2024-10-23 to 2024-12-20) | 9 | +71.6% | +54.4% to +79.7% | 9 | 9 | +61.7% | 0 |

One year: +18.0% to +58.6%. Two years against SPY: +15.3 to +102.4 points.
Deepest fall inside the two-year window: -20.1% to -16.2%.

## 2025 and 2026 (no two-year horizon yet)

All 104 dates without a two-year horizon are RICH and AVOID. The 52 with one year behind them (2024-12-27 to 2025-12-19) returned a median of +35.5% in it (+8.7% to +69.4%), and 47 beat SPY. The call is not scored on one year, but so far it points the wrong way again.

## What the 2022-2026 labels suggest (hypotheses only)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 0 | | | | | |
| FAIR (tier WATCHLIST) | 4 | +134.4% | +128.5% to +149.2% | 4 | 4 | 0 |
| RICH (tier AVOID) | 151 | +54.4% | -5.1% to +142.1% | 101 | 84 | 48 |
| all dates | 155 | +54.5% | -5.1% to +149.2% | 105 | 88 | 48 |

- **The model failed on this range.** It said RICH on 255 of 259 dates, and 48 of the 155 scored calls held: 41 in 2022, 7 in 2023, none in 2024. The shares went from about $70 in October 2023 to about $200 by the end of 2026.
- **RICH held in 2022 for a reason it didn't give.** The two-year windows of early 2022 end in the fall that followed the powder-metal charge. SPY also did better than RTX from almost every date of that year.
- **The label could not turn.** The price stood at or above the 70th percentile of its own ten years on every date, because those years hold the old company at 13-20x. BASE never passed the 15% hurdle, because the ten-year share history reads the Raytheon merger as dilution. The README says both before any outcome.
- **The EPS basis is not the culprit.** On the company's adjusted EPS throughout, history and guides, 5 of 259 classes change. What the model lacked was the recovery itself: reported EPS went from $2.23 to $4.96 in two years (+49% a year), and no guide in the model's basis announced it.
- **The low was visible in the price, not in the class.** The four FAIR dates of September and October 2023, $70-73 a week or more after the charge was sized, returned +128% to +149%. They were among the best of the range, and the only ones where the model eased.
- **Inside the range the P/E percentile ranked best:** its rank correlation with the two-year return is -0.44, and -0.93 and -0.82 in the two halves (to 2023-09-08, and after). Below the 80th percentile 27 of 27 dates cleared the hurdle and beat SPY; at the 95th or above, 41 of 83 did.
- **Distance to the EPP floor said nothing overall** (-0.10), because the EPS under the floor jumps with each Q4 release. Inside the halves it ranked well (-0.68, -0.87).
- **The signals had the wrong sign for the fifth range running** (-0.24).
- **Agreement among the variants was no comfort:** all eight agreed on 149 scored dates, and 48 held.

**What could be used from this, once tested elsewhere:** after a merger or a spin-off that changes what the share is, don't act on RICH or CHEAP until the ten-year window holds mostly years of the new company. Read the percentile against the share's own recent years instead: a window from April 2020 alone puts 30 dates of 2023 at FAIR or CHEAP.
And when a sized one-off charge takes the price to the bottom of that range while the company keeps its guide without the charge, treat it as a date to look at, whatever the class says.

**Limits.** One company, one fall and one long rise in a strong market for defense and air travel. 67 of the 155 windows start after the powder-metal 8-K and hold the same recovery. The window from April 2020 was tried before the outcomes as a sensitivity, but choosing it now would be fitting.

# Across 2008-2026 (hindsight)

The whole series: 961 weekly dates, 2008-01-04 to 2026-12-18, of which 857 have a two-year horizon (to 2024-12-20). It was United Technologies Corporation (UTX) to 2020-04-02, Raytheon Technologies Corporation (RTX) to 2023-07-16 and RTX Corporation since. The numbers come from `python3 retro/tools/all_years_summary.py RTX`;
`--check` proves that the tables still match the archive. All of it is outcome-derived: never an input.

**30 dates of 2020 are refused and stand in no table** (`GATE.md`). From the distribution of Carrier and Otis on 2020-04-03 to the 8-K of 2020-10-27, no filing gave a full year's EPS without them: 2020-04-03, 04-09, 04-17, 04-24, 05-01, 05-08, 05-15, 05-22, 05-29, 06-05, 06-12, 06-19, 06-26, 07-02, 07-10, 07-17, 07-24, 07-29, 08-07, 08-14,
08-21, 08-28, 09-04, 09-11, 09-18, 09-25, 10-02, 10-09, 10-16 and 10-23. The share stood at $50 to $72 on them, near the low of these years. So 2020 has 23 dates, and the results below leave out one of the best times to buy.

**How the calls held over two years.** "The same call on every date" is what the label would have scored if it had been given every week.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 190 | 147 (77%) | 46% | +42.5% | +10.6 | 70% |
| FAIR | 75 | 46 (61%) | 54% | +28.9% | -6.2 | 23% |
| RICH | 592 | 374 (63%) | 54% | +17.1% | -6.7 | 31% |
| All | 857 | 567 (66%) |  | +20.5% | -4.6 | 39% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 46.67-75.10 | 50/2/0 | +10.2% | +18.8 | 13 | 50 of 52 |
| 2009 | 38.54-70.36 | 30/1/22 | +58.3% | +15.3 | 34 | 34 of 53 |
| 2010 | 64.29-79.50 | 4/11/37 | +14.4% | -10.8 | 1 | 39 of 52 |
| 2011 | 67.45-90.35 | 22/14/16 | +19.2% | -5.0 | 22 | 48 of 52 |
| 2012 | 72.02-85.48 | 26/14/12 | +46.0% | +3.6 | 52 | 40 of 52 |
| 2013 | 84.98-113.80 | 3/17/33 | +18.4% | -13.3 | 12 | 49 of 53 |
| 2014 | 99.94-119.65 | 0/1/51 | -6.1% | -17.9 | 0 | 52 of 52 |
| 2015 | 87.30-124.11 | 1/0/52 | +15.9% | -6.8 | 8 | 39 of 53 |
| 2016 | 85.63-110.65 | 0/0/52 | +30.2% | -4.2 | 18 | 33 of 52 |
| 2017 | 109.55-127.57 | 0/0/52 | +17.7% | -5.2 | 1 | 41 of 52 |
| 2018 | 105.34-142.08 | 2/4/46 | -10.4% | -29.2 | 0 | 46 of 52 |
| 2019 | 107.02-150.28 | 37/3/12 | +9.1% | -39.0 | 0 | 12 of 52 |
| 2020 | 52.34-156.83 | 12/3/8 | +40.5% | +2.5 | 15 | 20 of 23 |
| 2021 | 65.50-91.86 | 3/1/48 | +16.7% | +10.8 | 12 | 16 of 52 |
| 2022 | 81.86-104.27 | 0/0/52 | +17.9% | -16.1 | 10 | 41 of 52 |
| 2023 | 69.77-102.46 | 0/4/48 | +55.2% | +14.4 | 44 | 7 of 52 |
| 2024 | 85.38-127.21 | 0/0/51 | +81.2% | +48.8 | 51 | 0 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 204 | +33.8% | +7.4 | 70% |
| tier ACCUMULATE | 116 | +30.7% | -3.4 | 31% |
| tier WATCHLIST | 126 | +17.6% | -6.9 | 17% |
| tier AVOID | 411 | +16.0% | -8.0 | 32% |
| price below the EPP floor | 62 | +63.8% | +22.4 | 100% |
| price above the EPP floor | 795 | +18.4% | -6.0 | 34% |
| CHEAP on the highest EPS of the history | 171 | +40.5% | +9.6 | 69% |
| CHEAP on a lower EPS | 19 | +70.4% | +23.0 | 79% |
| label holds in every robustness variant | 591 | +20.3% | -3.9 | 42% |
| label changes in some variant | 266 | +20.8% | -6.1 | 31% |

- **CHEAP carried information, RICH little.** CHEAP was right on 77% of its dates against 46% for the same call every week. RICH was right on 63% against 54%, and that edge comes from 2010-2018. From 2021 to 2024 it was right on 61 of 199.
- **Two periods hold almost all of CHEAP's gains:** 2008-2009 (80 dates, near the low of the crash) and 2011-2012 (48). In 2019 CHEAP was wrong on all 37 dates: it rested on the bought growth of Rockwell Collins. No date since January 2021 is CHEAP.
- **Below the EPP floor the record is clean:** 62 of 62 dates beat SPY, median +63.8%. They are 27 dates of 2008, 28 of 2009, one of 2011, two of 2016 and four of 2020: a handful of falls, not 62 independent cases. Above the floor 34% beat SPY.
- **The price's place in its own history ranked the return best, the operating signals worst.** Rank correlation with the two-year return over all dates: P/E percentile -0.28, EPP gap -0.16, ratio B -0.12, adjusted gap +0.25 (the right sign for each). The proxy composite is -0.33, the wrong sign, and wrong in 15 of 17 years: good quarters came late in each cycle.
- **The highest P/E is not the same warning in every state of earnings.** RICH on the highest EPS of the history returned a median of +3.0% and was right on 77% of its dates. RICH on a lower EPS, when earnings were still recovering, returned +27.5% and was right on 51%.
- **The tier adds nothing to the class.** AVOID and WATCHLIST returned about the same (+16.0% and +17.6%).
- **Agreement among the eight variants is no filter:** the median return is the same with it and without it.

**What could be used from this, once tested on other companies:**

1. A price below the EPP floor is the one state to act on: rare (62 dates in 19 years), and it always beat the index here.
2. Treat CHEAP that rests on growth from a purchase as no call (2019), and RICH as weak evidence while EPS is below its own high (2021-2024).
3. After a merger or spin-off, discount every label until the window holds mostly the new company's years. That covers 2020 to at least 2026 here.
4. On the last date, 2026-12-18, the state is RICH and AVOID at $201.70: 40.7x reported EPS, the 91st percentile, 85% above the floor. EPS is at the high of its history, the state in which RICH was right on 77% of its dates over the full series. The label's own record since 2021 argues for a small weight on it.

**Limits.** One company that changed its business in 2015, 2018 and 2020. Weekly rows share most of their windows, so 857 dates are about nine independent two-year periods. The last 104 dates have no two-year result: the 52 with one year behind them returned a median of +35.5%, and 47 beat SPY, all of them RICH.
