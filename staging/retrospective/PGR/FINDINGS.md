# PGR 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "PGR"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/PGR.json`, `retro/build_pgr.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/pgr/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`: CHEAP should clear the hurdle or beat SPY).

## What happened, in one paragraph

The stock (as traded) went from $18.73 (2008-01-04) to about $20-21 in mid-2008, $10.32 (2009-03-06) and $17.99 by the end of 2009. Every
date was CHEAP and BUY. Over two years the 53 dates of 2008 returned -11.5% to +77.7% (median +8.6%), beating SPY on 48 and clearing the
15%/yr hurdle on 13 (all from the Q3 2008 print, October-December 2008); the 52 dates of 2009 returned +13.0% to +117.4% (median +41.9%),
clearing the hurdle on 30 and beating SPY on 32. The call held on 98 of 105 dates (the 7 misses are the second half of 2009, which trailed
SPY's rebound by 1-4pp). Scenario landings: BASE 92, BEAR 13 (the BULL and XBULL cases, on 2000-2002's +287%/yr run, were never reached).

## Observations (hypotheses)

1. **A loss year from investment marks, with the underwriting intact, was a buy.** FY2008's GAAP loss came from $1.4B of realized losses
   and write-downs (Fannie Mae and Freddie Mac preferred stock among them), while the combined ratio stayed 93-95; excluding the year and
   anchoring on FY07's $1.65 put the stock at 6-9x through the October 2008-March 2009 trough. The best entries were the Q3 and Q4 2008
   print dates (median +49% and +73% over two years). For an insurer the operating figure (excluding realized losses) would have said the
   same here; whether excluding a mark-driven loss year beats the GAAP history elsewhere (CB, AXP) is untested.
2. **CHEAP on a flat business was only a relative call in early 2008.** January to July 2008 sat at 9-12x FY07's $1.65 and under the 11x
   floor, with premiums shrinking and the combined ratio rising 5-7 points (signals at BEAR); the stock went nowhere for two years (median
   about -3% to +8%) but beat a falling SPY. Cheapness against its own 1998-2007 decade (a 14-16x median that holds 2000's 100x+ days)
   was not a reason to expect a re-rating while margins normalized toward the company's 96 target.
3. **The proxy composite turned before the price.** It rose from 1.15-1.50 in 2008 to 1.85 at the Q1 2009 print (the combined ratio -510bp)
   and 2.30 at the Q3 2009 print (book value +28.8%); the 2009 entries were the batch's best. A signal-improvement trigger on a CHEAP
   insurer is a hypothesis to test.
4. **BASE swings on realized gains and losses.** Total revenues with realized losses in made BASE -37.9%/yr after the Q3 2008 print and
   +66.6%/yr after the Q3 2009 print; neither changed a class here (CHEAP throughout), but on an insurer priced near its median the swing
   would decide the class. Premium growth as the forward rate (tested: 0 classes here) is the steadier input.
5. Profile drift: the 2026 profile files Progressive CYCLICAL (risk 1) against DURABLE (to February 2009) and CYCLICAL (risk 2, from the
   FY2008 10-K) here; no theme involved.

## Tables

## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-31) | 53 | +8.6% | -11.5% to +77.7% | 13 | 48 | -5.0% | 53 |
| FY07E $2.1 (last full year, FY06) (2008-01-04 to 2008-01-11) | 2 | -3.0% | -7.6% to -3.0% | 0 | 2 | -18.2% | 2 |
| FY08E $1.65 (last full year, FY07) (2008-01-17 to 2008-12-31) | 51 | +10.4% | -11.5% to +77.7% | 13 | 46 | -2.6% | 51 |
| latest print Q3 2007 (2008-01-04 to 2008-01-11) | 2 | -3.0% | -7.6% to -3.0% | 0 | 2 | -18.2% | 2 |
| latest print Q4 2007 (2008-01-17 to 2008-04-04) | 12 | -3.2% | -11.5% to +21.7% | 0 | 12 | -13.1% | 12 |
| latest print Q1 2008 (2008-04-10 to 2008-07-03) | 13 | +4.9% | -5.4% to +15.0% | 0 | 13 | -10.0% | 13 |
| latest print Q2 2008 (2008-07-11 to 2008-10-03) | 13 | +7.8% | -2.0% to +26.0% | 0 | 13 | -1.6% | 13 |
| latest print Q3 2008 (2008-10-10 to 2008-12-31) | 13 | +49.4% | +38.0% to +77.7% | 13 | 8 | +35.4% | 13 |
3y (53 dates with one): 3 of 53 cleared, 44 beat SPY; range -4.6% to +64.6%
1y range -40.9 34.5 excess 2y -6.9 42.1
drawdown -52.9 -34.5
## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-12-31) | 52 | +41.9% | +13.0% to +117.4% | 30 | 32 | +27.8% | 45 |
| FY08E $1.65 (last full year, FY07) (2009-01-09 to 2009-01-16) | 2 | +45.8% | +43.5% to +45.8% | 2 | 0 | +38.5% | 2 |
| FY09E $1.65 (last full year, FY07) (2009-01-22 to 2009-12-31) | 50 | +40.7% | +13.0% to +117.4% | 28 | 32 | +27.3% | 43 |
| latest print Q3 2008 (2009-01-09 to 2009-01-16) | 2 | +45.8% | +43.5% to +45.8% | 2 | 0 | +38.5% | 2 |
| latest print Q4 2008 (2009-01-22 to 2009-04-09) | 12 | +72.9% | +54.9% to +117.4% | 12 | 11 | +58.9% | 12 |
| latest print Q1 2009 (2009-04-16 to 2009-07-02) | 12 | +45.4% | +35.9% to +58.8% | 12 | 3 | +31.2% | 12 |
| latest print Q2 2009 (2009-07-10 to 2009-10-09) | 14 | +20.4% | +13.0% to +60.6% | 4 | 9 | +24.7% | 10 |
| latest print Q3 2009 (2009-10-15 to 2009-12-31) | 12 | +19.4% | +13.7% to +31.4% | 0 | 9 | +17.5% | 9 |
3y (52 dates with one): 18 of 52 cleared, 24 beat SPY; range +28.1% to +124.7%
1y range 15.3 69.4 excess 2y -14.2 18.8
drawdown -32.1 -12.8


# PGR 2010-2013 (HINDSIGHT: labels, never inputs)

**Everything below is hindsight.** It was written after the 209 models of 2010-01-08 to 2013-12-31 were built, validated, firewalled,
committed and pushed (retro/README.md, "PGR 2010-2013"), and after the 2008-2009 findings above were first opened. These are hypotheses
for the live model, to be tested on other tickers and periods; none may feed `retro/facts/PGR.json`, `retro/build_pgr.py`, the engine or
any rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables: `python3 retro/generators/pgr/findings_tables.py 2010,2011,2012,2013`
(2-year total returns from `outcome.json`, dividends in; "call held" is `call_check_2y`).

## What happened, in one paragraph

The stock (as traded) went from $17.71 (2010-01-08) to $19.87 at the end of 2010, $17-19 through the second half of 2011, $20.85 at the
end of 2012 and $27.27 by 2013-12-31; the $1.00 special dividends of December 2010, November 2012 and February 2014 are a sizeable part of
the 2-year total returns. By class: CHEAP 78 dates, median 2-year return +20.8% (excess over SPY +0.1pp; 26 cleared the 15%/yr hurdle,
39 beat SPY, the call held on 40); FAIR 39, median +34.2% (excess -3.2pp; 26 cleared, call held on 33); RICH 92, median +24.5% (excess
-14.5pp; 9 cleared, 26 beat SPY, call held on 58). Per year: 2010 (all CHEAP) +2.9% to +40.2%, median +16.6%, beat SPY on 14 of 52; 2011
+20.7% to +67.5%, median +31.8%, beat SPY on 41; 2012 +15.4% to +44.0%, median +32.1%, beat SPY on none; 2013 (all RICH) +12.3% to
+35.7%, median +21.6%, beat SPY on 20 of 53. Scenario landings: BASE 115, BULL 49, XBULL 43, BEAR 2.

## Observations (hypotheses)

1. **CHEAP against a history that holds a near-zero year was a weak call.** All 52 dates of 2010 were CHEAP and BUY at 10.5-14.0x the last
   full year's EPS against a 12.7-13.1x median, but the stock returned a median +16.6% over two years and trailed SPY on 38 of 52: earnings
   were flat ($1.57, $1.61, $1.59, $1.48) and so was the multiple. The window's median then still held the 2002-2007 years, priced on
   growing earnings. Keeping 2000's $0.05 lifted BULL to +46.7%/yr through February 2011 (the 2000 exclusion moves 19 classes, CHEAP to
   FAIR or RICH in late 2010); whether a CHEAP call should need EPS growth in the recent history is a hypothesis to test.
2. **The best entries were the CHEAP dates of August-December 2011** ($17.16-18.67, from the Q2 2011 print; book value -7.4% year on year at
   the Q3 2011 print, after the 2010 special dividend): median +49% to +56% over two years, nearly every one clearing the hurdle. The
   signals were near BASE there (the proxy composite 1.70-1.85, its lowest of the range), so the price, not the signals, made the call.
3. **RICH on flat earnings was early, not wrong.** 2012-2013 were RICH on 86 of 105 dates as the price rose above the window's 12.3x
   median (the 62nd-100th percentile); the 2-year returns stayed positive (+12% to +44%) but under the hurdle on most and under a strong
   SPY in 2012. The 2013 RICH and AVOID dates returned a median +21.6% and beat SPY on 20 of 53: the multiple kept expanding (14-19x on
   FY12's $1.48 within 2013) and the price did not revert to the window's median.
4. **A collapsed scenario fan.** From the FY2012 10-K (history 2003-2012, EPS from $1.42 to $1.48) the decade CAGR and every two-year run
   fell under BASE, so BULL and XBULL equal BASE's rate; 43 of the 53 dates of 2013 "landed" at XBULL with ordinary returns. The landing
   label says little when the bull cases are floored at BASE.
5. **FAIR did better than RICH in 2012** (median +35% against +27%) on the same flat earnings: the class boundary at the window's 80th
   percentile separated the dates by price level, and the lower entries did better. One stock and one period; untested.
6. Profile drift: the 2026 profile files Progressive CYCLICAL (risk 1) against CYCLICAL (risk 2) here on every date; no theme involved
   (CLOUD, live from 2012-10-30, read as out of scope).

## Tables

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 46 | +15.8% | +2.9% to +38.5% | 3 | 8 | +1.4% | 8 |
| class CHEAP, legacy tier ACCUMULATE (2010-01-21 to 2010-02-26) | 6 | +35.5% | +28.9% to +40.2% | 5 | 6 | +18.4% | 6 |
| FY09E $1.65 (last full year, FY07) (2010-01-08 to 2010-01-15) | 2 | +20.7% | +19.0% to +20.7% | 0 | 2 | +13.1% | 2 |
| FY10E $1.57 (last full year, FY09) (2010-01-21 to 2010-12-31) | 50 | +16.5% | +2.9% to +40.2% | 8 | 12 | +2.2% | 12 |
| latest print Q3 2009 (2010-01-08 to 2010-01-15) | 2 | +20.7% | +19.0% to +20.7% | 0 | 2 | +13.1% | 2 |
| latest print Q4 2009 (2010-01-21 to 2010-04-09) | 12 | +35.5% | +27.0% to +40.2% | 8 | 12 | +15.5% | 12 |
| latest print Q1 2010 (2010-04-15 to 2010-07-09) | 13 | +16.6% | +10.5% to +21.6% | 0 | 0 | +1.3% | 0 |
| latest print Q2 2010 (2010-07-15 to 2010-10-08) | 13 | +8.8% | +2.9% to +12.3% | 0 | 0 | -0.1% | 0 |
| latest print Q3 2010 (2010-10-15 to 2010-12-31) | 12 | +16.5% | +9.4% to +18.5% | 0 | 0 | +0.6% | 0 |
3y (52 dates with one): 9 of 52 cleared, 15 beat SPY; range +33.7% to +63.8%
1y range -13.0 30.3 excess 2y -29.1 15.1
drawdown -22.2 -22.1

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-11-25) | 20 | +49.2% | +20.7% to +67.5% | 12 | 20 | +29.6% | 20 |
| class RICH, legacy tier WATCHLIST (2011-03-04 to 2011-04-08) | 5 | +27.3% | +25.5% to +28.5% | 0 | 5 | +3.5% | 0 |
| class RICH, legacy tier ACCUMULATE (2011-03-18 to 2011-03-18) | 1 | +28.8% | +28.8% to +28.8% | 0 | 1 | +5.1% | 0 |
| class FAIR, legacy tier WATCHLIST (2011-04-15 to 2011-07-08) | 10 | +27.4% | +22.8% to +29.9% | 0 | 6 | +3.9% | 10 |
| class FAIR, legacy tier ACCUMULATE (2011-06-10 to 2011-12-30) | 10 | +40.5% | +25.4% to +47.9% | 8 | 4 | +17.7% | 10 |
| class CHEAP, legacy tier ACCUMULATE (2011-10-21 to 2011-12-16) | 6 | +55.8% | +50.0% to +60.4% | 6 | 5 | +34.6% | 6 |
| FY10E $1.57 (last full year, FY09) (2011-01-07 to 2011-01-14) | 2 | +25.1% | +20.7% to +25.1% | 0 | 2 | +9.4% | 2 |
| FY11E $1.61 (last full year, FY10) (2011-01-21 to 2011-12-30) | 50 | +36.9% | +21.1% to +67.5% | 26 | 39 | +12.6% | 44 |
| latest print Q3 2010 (2011-01-07 to 2011-01-14) | 2 | +25.1% | +20.7% to +25.1% | 0 | 2 | +9.4% | 2 |
| latest print Q4 2010 (2011-01-21 to 2011-04-08) | 12 | +26.9% | +21.1% to +28.8% | 0 | 12 | +5.3% | 6 |
| latest print Q1 2011 (2011-04-15 to 2011-07-08) | 13 | +27.4% | +22.8% to +32.3% | 1 | 6 | +4.8% | 13 |
| latest print Q2 2011 (2011-07-15 to 2011-10-07) | 13 | +49.9% | +36.9% to +67.1% | 13 | 13 | +29.7% | 13 |
| latest print Q3 2011 (2011-10-13 to 2011-12-30) | 12 | +55.2% | +43.5% to +67.5% | 12 | 8 | +33.6% | 12 |
3y (52 dates with one): 19 of 52 cleared, 0 beat SPY; range +24.2% to +73.0%
1y range -2.1 32.1 excess 2y -3.7 11.9
drawdown -22.1 -17.4

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2012-01-06 to 2012-01-13) | 2 | +42.8% | +40.7% to +42.8% | 2 | 0 | +31.6% | 2 |
| class RICH, legacy tier WATCHLIST (2012-01-20 to 2012-11-09) | 3 | +31.6% | +27.1% to +32.6% | 1 | 0 | +23.3% | 2 |
| class RICH, legacy tier AVOID (2012-02-03 to 2012-11-16) | 30 | +26.6% | +15.4% to +38.6% | 6 | 0 | +18.8% | 24 |
| class FAIR, legacy tier WATCHLIST (2012-07-13 to 2012-12-28) | 17 | +35.2% | +25.9% to +44.0% | 16 | 0 | +27.1% | 11 |
| FY11E $1.61 (last full year, FY10) (2012-01-06 to 2012-01-13) | 2 | +42.8% | +40.7% to +42.8% | 2 | 0 | +31.6% | 2 |
| FY12E $1.59 (last full year, FY11) (2012-01-20 to 2012-12-28) | 50 | +32.0% | +15.4% to +44.0% | 23 | 0 | +19.6% | 37 |
| latest print Q3 2011 (2012-01-06 to 2012-01-13) | 2 | +42.8% | +40.7% to +42.8% | 2 | 0 | +31.6% | 2 |
| latest print Q4 2011 (2012-01-20 to 2012-04-05) | 12 | +23.8% | +15.4% to +31.6% | 0 | 0 | +20.0% | 12 |
| latest print Q1 2012 (2012-04-12 to 2012-07-06) | 13 | +29.0% | +17.0% to +38.6% | 4 | 0 | +19.6% | 9 |
| latest print Q2 2012 (2012-07-13 to 2012-10-05) | 13 | +36.2% | +30.3% to +44.0% | 11 | 0 | +27.9% | 10 |
| latest print Q3 2012 (2012-10-11 to 2012-12-28) | 12 | +33.5% | +20.1% to +38.1% | 8 | 0 | +14.8% | 6 |
3y (52 dates with one): 28 of 52 cleared, 23 beat SPY; range +31.1% to +75.8%
1y range 12.2 40.4 excess 2y -24.8 -0.1
drawdown -19.7 -17.4

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2013-01-04 to 2013-01-11) | 2 | +29.4% | +28.5% to +29.4% | 0 | 0 | +12.4% | 2 |
| class RICH, legacy tier AVOID (2013-01-18 to 2013-12-31) | 51 | +21.5% | +12.3% to +35.7% | 2 | 20 | +3.3% | 30 |
| FY12E $1.59 (last full year, FY11) (2013-01-04 to 2013-01-11) | 2 | +29.4% | +28.5% to +29.4% | 0 | 0 | +12.4% | 2 |
| FY13E $1.48 (last full year, FY12) (2013-01-18 to 2013-12-31) | 51 | +21.5% | +12.3% to +35.7% | 2 | 20 | +3.3% | 30 |
| latest print Q3 2012 (2013-01-04 to 2013-01-11) | 2 | +29.4% | +28.5% to +29.4% | 0 | 0 | +12.4% | 2 |
| latest print Q4 2012 (2013-01-18 to 2013-04-05) | 12 | +19.9% | +14.1% to +23.9% | 0 | 0 | +3.9% | 12 |
| latest print Q1 2013 (2013-04-11 to 2013-07-05) | 13 | +16.4% | +12.3% to +23.3% | 0 | 0 | +2.5% | 13 |
| latest print Q2 2013 (2013-07-12 to 2013-10-04) | 13 | +25.0% | +20.2% to +32.1% | 0 | 8 | +2.3% | 4 |
| latest print Q3 2013 (2013-10-10 to 2013-12-31) | 13 | +26.3% | +19.2% to +35.7% | 2 | 12 | +6.3% | 1 |
3y (53 dates with one): 1 of 53 cleared, 46 beat SPY; range +24.1% to +53.2%
1y range -5.7 19.6 excess 2y -27.3 13.3
drawdown -19.7 -17.2
