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

# PGR 2014-2017 (HINDSIGHT: labels, never inputs)

**Everything below is hindsight.** It was written after the 209 models of 2014-01-03 to 2017-12-29 were built, validated, firewalled,
committed and pushed (retro/README.md, "PGR 2014-2017"), and after the 2008-2013 findings above were first opened. These are hypotheses
for the live model, to be tested on other tickers and periods; none may feed `retro/facts/PGR.json`, `retro/build_pgr.py`, the engine or
any rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables: `python3 retro/generators/pgr/findings_tables.py 2014,2015,2016,2017`
(2-year total returns from `outcome.json`, dividends in; "call held" is `call_check_2y`).

## What happened, in one paragraph

The stock (as traded) went from $26.34 (2014-01-03) to $27.01 at the end of 2014, $31.80 at the end of 2015, $35.50 at the end of 2016 and
$56.32 by 2017-12-29, and kept rising after the range (the 2-year windows of the 2017 dates run into 2019). By class: RICH 196 dates,
median 2-year return +66.4% (range +22.9% to +132.8%; excess over SPY +41.5pp; 178 cleared the 15%/yr hurdle, all 196 beat SPY, the call
held on none); FAIR 13, median +51.1% (excess +34.0pp; all 13 cleared and beat SPY, the call held on none). Per year: 2014 median +37.5%,
2015 +58.7%, 2016 +90.8%, 2017 +81.2% over two years. Scenario landings: XBULL 179, BULL 27, BASE 3, BEAR 0.

## Observations (hypotheses)

1. **RICH and AVOID was wrong on every date.** The class rests on the price against the window's own P/E distribution, and the window
   (2007-2017 ex-FY08) is dominated by the flat-earnings years 2009-2013 ($1.48-$1.65), median 12.5-13.1x. When earnings and premiums began
   to compound (FY13 $1.93, FY14 $2.15; net premiums earned +11% to +14% a quarter from Q3 2015 but
   for the 14-week comparison, BASE +12.5% to +14.4% in 2017), the price rose to the
   80th-100th percentile of that window and stayed there while the multiple kept expanding (16.8-32.0x the last full year's EPS in 2017).
   A window that holds a long stretch of no growth sets a low median just as the business starts to grow; whether the valuation anchor
   should weigh recent growth (or a shorter window when growth re-accelerates) is a hypothesis. A five-year window changed no class here
   (its median was also built on flat years), so it would not have fixed this.
2. **The rollover rule lagged the earnings.** With no guide, the current year's EPS is the last full year's: FY15's $2.15 stood for all of
   2016 and FY16's $1.76 (a weaker year, combined ratio 95.1) for 2017, while the 2017 quarters printed EPS of $0.73, $0.63 and $0.38 against
   $0.44, $0.33 and $0.34 a year earlier. The P/E the class used (up to 32x) was on a stale, low base; a trailing-four-quarter or
   quarter-run-rate anchor would have read 2017 far lower. For a company that publishes no estimates, the rollover rule makes every
   acceleration look expensive; to test on other no-guide tickers (the CB and SCHW cases).
3. **The signals pointed the other way and were outvoted.** From Q4 2016 the data signals were strong (net premiums earned +13% to +14%,
   book value per share +9.8% to +14.9%, the combined ratio down 290-360bp in Q1-Q2 2017), and the XBULL sensitivity (every signal at XBULL)
   moves only 39 classes, none of 2017's 52 RICH dates to CHEAP. The proxy composite cannot overturn a price state set at the top of the
   window's P/E range.
4. **The FAIR calls of early 2015 rested on a 14-week quarter** (Q4 2014's revenue +12.1% with a 53rd week): they did well (+44.5% to
   +56.1%), but no better than the RICH dates around them, and on 13 weeks they would have been RICH. One extra week moved the class, not the
   economics.
5. **The scenario fan was too narrow on the upside.** 179 of 209 dates landed at or beyond XBULL (XBULL +10.2% to +20.5%/yr EPS on the
   decade's best two-year run): the decade's EPS history (flat 2009-2013) did not contain a run like 2016-2018's.
6. Profile drift: the 2026 profile files Progressive CYCLICAL (risk 1) against CYCLICAL (risk 2) here on every date; no theme involved
   (ECOMMERCE, STREAMING, ENERGY_TRANSITION and CLOUD read as out of scope; the FY2016 10-K's autonomous-vehicle risk sentence, unencoded,
   did not matter in this range).

## Tables

## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-12-26) | 36 | +34.1% | +22.9% to +44.3% | 18 | 36 | +24.8% | 0 |
| class FAIR, legacy tier WATCHLIST (2014-01-31 to 2014-02-07) | 2 | +39.5% | +37.4% to +39.5% | 2 | 2 | +27.1% | 0 |
| class RICH, legacy tier WATCHLIST (2014-02-14 to 2014-08-08) | 14 | +46.1% | +37.4% to +52.6% | 14 | 14 | +26.0% | 0 |
| FY13E $1.48 (last full year, FY12) (2014-01-03 to 2014-01-17) | 3 | +24.7% | +24.4% to +29.0% | 0 | 3 | +12.2% | 0 |
| FY14E $1.93 (last full year, FY13) (2014-01-23 to 2014-12-26) | 49 | +37.5% | +22.9% to +52.6% | 34 | 49 | +25.6% | 0 |
| latest print Q3 2013 (2014-01-03 to 2014-01-17) | 3 | +24.7% | +24.4% to +29.0% | 0 | 3 | +12.2% | 0 |
| latest print Q4 2013 (2014-01-23 to 2014-04-04) | 11 | +40.0% | +27.5% to +52.6% | 10 | 11 | +24.2% | 0 |
| latest print Q1 2014 (2014-04-10 to 2014-07-03) | 13 | +38.4% | +29.7% to +51.2% | 11 | 13 | +25.2% | 0 |
| latest print Q2 2014 (2014-07-11 to 2014-10-03) | 13 | +38.5% | +27.5% to +50.6% | 9 | 13 | +29.8% | 0 |
| latest print Q3 2014 (2014-10-10 to 2014-12-26) | 12 | +29.6% | +22.9% to +40.3% | 4 | 12 | +22.3% | 0 |
3y (52 dates with one): 49 of 52 cleared, 52 beat SPY; range +46.5% to +118.5%
1y range 8.3 34.3 excess 2y 13.1 38.6
drawdown -14.2 -12.2

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 42 | +60.3% | +37.1% to +86.4% | 42 | 42 | +28.3% | 0 |
| class FAIR, legacy tier ACCUMULATE (2015-01-29 to 2015-04-10) | 10 | +51.9% | +44.5% to +56.1% | 10 | 10 | +26.2% | 0 |
| class FAIR, legacy tier WATCHLIST (2015-03-20 to 2015-03-20) | 1 | +51.1% | +51.1% to +51.1% | 1 | 1 | +23.1% | 0 |
| FY14E $1.93 (last full year, FY13) (2015-01-02 to 2015-01-23) | 4 | +43.4% | +37.1% to +43.5% | 4 | 4 | +24.6% | 0 |
| FY15E $2.15 (last full year, FY14) (2015-01-29 to 2015-12-31) | 49 | +58.7% | +44.5% to +86.4% | 49 | 49 | +28.1% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | +43.4% | +37.1% to +43.5% | 4 | 4 | +24.6% | 0 |
| latest print Q4 2014 (2015-01-29 to 2015-04-10) | 11 | +51.8% | +44.5% to +56.1% | 11 | 11 | +26.2% | 0 |
| latest print Q1 2015 (2015-04-16 to 2015-07-10) | 13 | +58.5% | +50.3% to +64.8% | 13 | 13 | +28.3% | 0 |
| latest print Q2 2015 (2015-07-17 to 2015-10-09) | 13 | +60.0% | +50.3% to +67.8% | 13 | 13 | +27.4% | 0 |
| latest print Q3 2015 (2015-10-16 to 2015-12-31) | 12 | +72.4% | +51.6% to +86.4% | 12 | 12 | +37.1% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +86.8% to +141.8%
1y range -2.4 35.5 excess 2y 23.4 49.9
drawdown -13.3 -13.3

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +90.8% | +72.0% to +132.8% | 52 | 52 | +64.3% | 0 |
| FY15E $2.15 (last full year, FY14) (2016-01-08 to 2016-01-22) | 3 | +92.3% | +90.4% to +99.6% | 3 | 3 | +51.4% | 0 |
| FY16E $2.15 (last full year, FY15) (2016-01-28 to 2016-12-30) | 49 | +90.3% | +72.0% to +132.8% | 49 | 49 | +65.3% | 0 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +92.3% | +90.4% to +99.6% | 3 | 3 | +51.4% | 0 |
| latest print Q4 2015 (2016-01-28 to 2016-04-08) | 11 | +79.6% | +72.7% to +88.9% | 11 | 11 | +44.5% | 0 |
| latest print Q1 2016 (2016-04-15 to 2016-07-08) | 13 | +92.6% | +81.1% to +101.7% | 13 | 13 | +58.0% | 0 |
| latest print Q2 2016 (2016-07-15 to 2016-10-07) | 13 | +113.2% | +82.0% to +132.8% | 13 | 13 | +75.2% | 0 |
| latest print Q3 2016 (2016-10-14 to 2016-12-30) | 12 | +106.9% | +72.0% to +127.0% | 12 | 12 | +84.2% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +110.9% to +170.0%
1y range 12.3 63.4 excess 2y 25.5 93.3
drawdown -22.3 -12.3

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +81.2% | +35.0% to +102.6% | 52 | 52 | +56.9% | 0 |
| FY16E $2.15 (last full year, FY15) (2017-01-06 to 2017-01-20) | 3 | +75.1% | +70.3% to +81.2% | 3 | 3 | +72.4% | 0 |
| FY17E $1.76 (last full year, FY16) (2017-01-26 to 2017-12-29) | 49 | +83.5% | +35.0% to +102.6% | 49 | 49 | +55.0% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-01-20) | 3 | +75.1% | +70.3% to +81.2% | 3 | 3 | +72.4% | 0 |
| latest print Q4 2016 (2017-01-26 to 2017-04-13) | 12 | +93.3% | +76.4% to +94.6% | 12 | 12 | +65.0% | 0 |
| latest print Q1 2017 (2017-04-19 to 2017-07-14) | 13 | +93.6% | +88.9% to +102.6% | 13 | 13 | +56.9% | 0 |
| latest print Q2 2017 (2017-07-19 to 2017-10-13) | 13 | +67.2% | +62.6% to +83.5% | 13 | 13 | +50.4% | 0 |
| latest print Q3 2017 (2017-10-18 to 2017-12-29) | 11 | +44.2% | +35.0% to +54.2% | 11 | 11 | +41.3% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +78.6% to +138.7%
1y range 7.9 60.2 excess 2y 10.1 77.6
drawdown -22.3 -22.3

# PGR 2018-2021 (HINDSIGHT: labels, never inputs)

**Everything below is hindsight.** It was written after the 209 models of 2018-01-05 to 2021-12-31 were built, validated, firewalled,
committed and pushed (retro/README.md, "PGR 2018-2021"), and after the 2008-2017 findings above were first opened. These are hypotheses
for the live model, to be tested on other tickers and periods; none may feed `retro/facts/PGR.json`, `retro/build_pgr.py`, the engine or
any rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables: `python3 retro/generators/pgr/findings_tables.py 2018,2019,2020,2021`
(2-year total returns from `outcome.json`, dividends in; "call held" is `call_check_2y`).

## What happened, in one paragraph

The stock (as traded) went from $55.53 (2018-01-05) to $59.65 at the end of 2018, $72.15 at the end of 2019, $98.88 at the end of 2020 and
$102.65 by 2021-12-31; the 2-year windows of the 2020-2021 dates run into 2023. By class: RICH 101 dates, median 2-year return +42.1% (range
+20.2% to +74.0%; median excess over SPY +14.8pp; 78 cleared the 15%/yr hurdle, 60 beat SPY, the call held on 18); FAIR 23, median +39.7%
(excess +24.5pp; 20 cleared, 18 beat SPY, held on 6); CHEAP 85, median +50.3% (range +23.8% to +77.0%; excess +31.5pp; 79 cleared, 77 beat
SPY, the call held on all 85). Per year: 2018 median +44.0%, 2019 +37.7%, 2020 +44.3%, 2021 +51.0% over two years. Scenario landings:
BASE 97, BULL 55, XBULL 55, BEAR 2.

## Observations (hypotheses)

1. **RICH and AVOID in 2018 was wrong on 51 of 52 dates** (median +44.4%, 51 beat SPY), the 2014-2017 pattern carried on: the ten-year
   window (2009-2017 ex-FY08, median 13.1-13.3x) is built on the flat-earnings years, and the rollover rule priced 2018 on FY16's $1.76 and
   FY17's $2.72 while the 2018 quarters printed $1.22, $1.19 and $1.57 a share (19-33x the stale anchor). EPS then rose to $4.42, $6.72 and
   $9.66. The same two hypotheses as in 2014-2017: a window dominated by a flat decade and a last-full-year anchor for a no-guide company
   both make an acceleration look expensive.
2. **The class turned when the anchor caught up, not when the price fell.** CHEAP arrived with the Q4 2019 print (FY19's $6.72 as the
   anchor: 10-12x against the 13x median) at prices near the 2019 highs, and held on all 85 CHEAP dates (median +50.3%, 77 beat SPY). The
   price was never cheap in its own history; the trailing EPS had tripled in two years. A trailing-four-quarter anchor would have made this
   turn about a year earlier (a hypothesis, untested).
3. **2019's RICH held on 17 of 45 dates only because the market outran Progressive** (median +36.8% absolute, 6 of 45 beat SPY, mostly the
   2-year windows ending in 2021, a strong year for SPY). "RICH" in a stock that keeps compounding at 15-20% a year is a relative call at best;
   whether the class should be judged against the hurdle rather than SPY is a question for the method, not this series.
4. **The five-year window would have moved 74 classes** (RICH to FAIR 50, FAIR to CHEAP 22), the largest sensitivity, all in the
   direction the outcomes favoured; in 2014-2017 the same variant moved none. A shorter window helps only once the flat years have left it,
   which is a property of this history, not a rule (to test on other tickers before any change).
5. **The scenario fan fitted better** than in 2014-2017: XBULL rose to +58.5%/yr (the 2016-2018 run) from the Q4 2018 print, and the
   landings spread (BASE 97, BULL 55, XBULL 55, BEAR 2) where 179 of 209 had landed at XBULL before.
6. **The batch's own calls did not matter to the outcomes:** FY2020 with or without the policyholder credits, the dividend rate under the
   2019 policy and the Protective quarters each move 0 classes; FY2017 without the Tax Act benefit moves 8 (7 RICH to FAIR in 2019-2020,
   where FAIR fared no better than RICH).
7. Profile drift: the 2026 profile files Progressive CYCLICAL (risk 1) against CYCLICAL (risk 2) here on every date; no theme involved
   (EV, CRYPTO, ECOMMERCE, STREAMING, ENERGY_TRANSITION and CLOUD read as out of scope on Progressive's words; the autonomous-vehicle risk
   sentence did not matter in this range).

## Tables

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +44.4% | +20.2% to +74.0% | 46 | 51 | +25.8% | 1 |
| FY17E $1.76 (last full year, FY16) (2018-01-05 to 2018-01-19) | 3 | +43.0% | +40.9% to +43.2% | 3 | 3 | +33.4% | 0 |
| FY18E $2.72 (last full year, FY17) (2018-01-25 to 2018-12-28) | 49 | +44.7% | +20.2% to +74.0% | 43 | 48 | +25.3% | 1 |
| latest print Q3 2017 (2018-01-05 to 2018-01-19) | 3 | +43.0% | +40.9% to +43.2% | 3 | 3 | +33.4% | 0 |
| latest print Q4 2017 (2018-01-25 to 2018-04-13) | 12 | +46.0% | +20.2% to +69.3% | 9 | 12 | +31.8% | 0 |
| latest print Q1 2018 (2018-04-18 to 2018-07-13) | 13 | +38.1% | +25.6% to +46.6% | 11 | 13 | +25.8% | 0 |
| latest print Q2 2018 (2018-07-18 to 2018-10-12) | 13 | +46.7% | +39.8% to +59.8% | 13 | 13 | +15.7% | 0 |
| latest print Q3 2018 (2018-10-17 to 2018-12-28) | 11 | +50.9% | +31.0% to +74.0% | 10 | 10 | +25.3% | 1 |
3y (52 dates with one): 44 of 52 cleared, 32 beat SPY; range +41.6% to +93.2%
1y range 4.5 49.0 excess 2y -0.7 40.6
drawdown -22.3 -21.1

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 45 | +36.8% | +22.8% to +72.3% | 28 | 6 | +23.2% | 17 |
| class FAIR, legacy tier WATCHLIST (2019-04-17 to 2019-09-13) | 7 | +41.0% | +31.2% to +54.3% | 6 | 2 | +17.7% | 6 |
| FY18E $2.72 (last full year, FY17) (2019-01-04 to 2019-01-18) | 3 | +70.5% | +62.8% to +72.3% | 3 | 3 | +38.7% | 0 |
| FY19E $4.42 (last full year, FY18) (2019-01-24 to 2019-12-27) | 49 | +37.1% | +22.8% to +56.9% | 31 | 5 | +22.4% | 23 |
| latest print Q3 2018 (2019-01-04 to 2019-01-18) | 3 | +70.5% | +62.8% to +72.3% | 3 | 3 | +38.7% | 0 |
| latest print Q4 2018 (2019-01-24 to 2019-04-12) | 12 | +37.1% | +30.4% to +56.9% | 9 | 1 | +21.8% | 3 |
| latest print Q1 2019 (2019-04-17 to 2019-07-12) | 13 | +31.2% | +22.8% to +54.3% | 6 | 2 | +16.2% | 11 |
| latest print Q2 2019 (2019-07-18 to 2019-10-11) | 13 | +31.2% | +25.1% to +39.7% | 5 | 0 | +23.2% | 9 |
| latest print Q3 2019 (2019-10-17 to 2019-12-27) | 11 | +43.0% | +38.2% to +55.7% | 11 | 2 | +31.8% | 0 |
3y (52 dates with one): 46 of 52 cleared, 48 beat SPY; range +47.5% to +98.4%
1y range -3.6 40.4 excess 2y -28.1 21.7
drawdown -21.1 -20.6

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-01-24) | 4 | +52.8% | +49.4% to +58.5% | 4 | 3 | +28.1% | 0 |
| class CHEAP, legacy tier BUY (2020-01-30 to 2020-07-10) | 24 | +54.1% | +34.9% to +72.8% | 24 | 16 | +30.1% | 24 |
| class CHEAP, legacy tier ACCUMULATE (2020-07-16 to 2020-12-04) | 12 | +40.9% | +30.6% to +56.5% | 11 | 12 | +17.6% | 12 |
| class FAIR, legacy tier WATCHLIST (2020-09-11 to 2020-12-31) | 10 | +37.4% | +25.8% to +42.6% | 8 | 10 | +17.5% | 0 |
| class FAIR, legacy tier ACCUMULATE (2020-10-30 to 2020-12-11) | 3 | +45.1% | +44.3% to +48.5% | 3 | 3 | +22.1% | 0 |
| FY19E $4.42 (last full year, FY18) (2020-01-03 to 2020-01-24) | 4 | +52.8% | +49.4% to +58.5% | 4 | 3 | +28.1% | 0 |
| FY20E $6.72 (last full year, FY19) (2020-01-30 to 2020-12-31) | 49 | +43.7% | +25.8% to +72.8% | 46 | 41 | +21.1% | 36 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +52.8% | +49.4% to +58.5% | 4 | 3 | +28.1% | 0 |
| latest print Q4 2019 (2020-01-30 to 2020-04-09) | 11 | +43.9% | +34.9% to +72.8% | 11 | 5 | +24.2% | 11 |
| latest print Q1 2020 (2020-04-16 to 2020-07-10) | 13 | +56.5% | +38.9% to +63.7% | 13 | 11 | +30.4% | 13 |
| latest print Q2 2020 (2020-07-16 to 2020-10-09) | 13 | +38.6% | +28.9% to +46.2% | 11 | 13 | +15.6% | 10 |
| latest print Q3 2020 (2020-10-15 to 2020-12-31) | 12 | +39.1% | +25.8% to +56.5% | 11 | 12 | +19.9% | 2 |
3y (53 dates with one): 45 of 53 cleared, 52 beat SPY; range +42.3% to +114.2%
1y range -4.1 48.2 excess 2y -26.4 42.6
drawdown -20.6 -16.0

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2021-01-08 to 2021-01-15) | 2 | +44.9% | +43.4% to +44.9% | 2 | 2 | +24.7% | 0 |
| class FAIR, legacy tier ACCUMULATE (2021-01-22 to 2021-01-22) | 1 | +40.8% | +40.8% to +40.8% | 1 | 1 | +28.4% | 0 |
| class CHEAP, legacy tier BUY (2021-01-28 to 2021-12-31) | 49 | +52.3% | +23.8% to +77.0% | 44 | 49 | +36.5% | 49 |
| FY20E $6.72 (last full year, FY19) (2021-01-08 to 2021-01-22) | 3 | +43.4% | +40.8% to +44.9% | 3 | 3 | +24.7% | 0 |
| FY21E $9.66 (last full year, FY20) (2021-01-28 to 2021-12-31) | 49 | +52.3% | +23.8% to +77.0% | 44 | 49 | +36.5% | 49 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | +43.4% | +40.8% to +44.9% | 3 | 3 | +24.7% | 0 |
| latest print Q4 2020 (2021-01-28 to 2021-04-09) | 11 | +56.3% | +49.8% to +67.7% | 11 | 11 | +35.9% | 11 |
| latest print Q1 2021 (2021-04-16 to 2021-07-09) | 13 | +37.7% | +25.3% to +43.3% | 9 | 13 | +29.2% | 13 |
| latest print Q2 2021 (2021-07-16 to 2021-10-08) | 13 | +39.6% | +23.8% to +59.6% | 12 | 13 | +37.2% | 13 |
| latest print Q3 2021 (2021-10-15 to 2021-12-31) | 12 | +69.2% | +52.7% to +77.0% | 12 | 12 | +42.0% | 12 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +77.7% to +187.0%
1y range 2.4 44.3 excess 2y 16.8 78.2
drawdown -23.0 -16.0

# PGR 2022-2026 (HINDSIGHT: labels, never inputs)

**Everything below is hindsight.** It was written after the 258 models of 2022-01-07 to 2026-12-11 were built, validated, firewalled,
committed and pushed (retro/README.md, "PGR 2022-2026"), and after the 2008-2021 findings above were first opened. These are hypotheses
for the live model, to be tested on other tickers and periods; none may feed `retro/facts/PGR.json`, `retro/build_pgr.py`, the engine or
any rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables: `python3 retro/generators/pgr/findings_tables.py
2022,2023,2024,2025,2026` (2-year total returns from `outcome.json`, dividends in; "call held" is `call_check_2y`; a 1-year table for the
dates whose 2-year horizon has not elapsed). Outcomes were computed on 2026-12-14: 153 dates (2022-01-07 to 2024-12-06) have a 2-year
horizon, 52 (2024-12-13 to 2025-12-05) a 1-year one only, 26 (2025-12-12 to 2026-06-05) six months only, and the 27 after that none, so
the 2025-2026 calls are mostly unscored.

## What happened, in one paragraph

The stock (as traded) went from $109.18 (2022-01-07) to $129.71 at the end of 2022, $159.28 at the end of 2023, $239.61 at the end of 2024
(the FY2024 Ten Year Summary's close), $286.03 on 2025-05-16 (the highest weekly close), $227.72 at the end of 2025 and $223.23 on 2026-12-11 (with the $4.50
and $13.50 annual dividends paid in January 2025 and 2026). Over two years: CHEAP 3 dates (January 2022), median +54.5%, all beat SPY;
RICH 150 dates, median +79.2% (range -10.7% to +127.6%; median excess +36.8pp; 103 cleared the 15%/yr hurdle, 91 beat SPY, the call held
on 47). By year: 2022 RICH median +87.9% (49 of 49 beat SPY), 2023 RICH +89.8% (42 of 52), 2024 RICH +4.5% (0 of 49 beat SPY, the call
held on 47). Over one year, the 2025 dates fell: RICH median -18.1%, FAIR -8.7% to -19.4%, none beat SPY; the eight CHEAP dates from the
Q3 2025 print rose +4.8% to +19.0% (5 beat SPY). Scenario landings (2-year): XBULL 100, BULL 50, BASE 3.

## Observations (hypotheses)

1. **RICH and AVOID in 2022-2023 was wrong on 101 of 101 dates** (2-year medians +87.9% and +89.8%; 91 beat SPY). The rollover anchor
   priced the stock on FY21's $5.66 (a year whose combined ratio rose 7.6 points) and then FY22's $1.18 (the realized losses on securities,
   the $224.8M goodwill impairment and a Q2 2022 loss): 19-23x, then 114-144x against a 13-15x median. Premiums grew 10-20% a year
   throughout, the underwriting margin recovered with rate increases, and EPS went to $6.58, $14.40 and $19.23. The same hypothesis as in
   2014-2021, now stronger: for a no-guide insurer the last full year is a trough anchor, and an insurer's trough is often marks plus a
   pricing lag that the next year's rates repair. Excluding FY2022 (tested: 12 classes) does not fix it, since FY21's $5.66 was itself
   depressed; an anchor on net premiums earned times a normal margin, or on a trailing four quarters, would have (untested).
2. **The RICH call in 2024 held (47 of 49), but on a stale anchor.** It priced 2024 at 27-37x FY23's $6.58 while 2024 printed $14.40; at
   the actual earnings the stock was 17-19x, near its median. The 2-year returns were poor (median +4.5%, none beat SPY) because the price
   peaked in the first half of 2025 and fell as premium growth slowed (net premiums earned +20% in Q1 2025, +10% in Q4 2025, +5% by Q3 2026) and the
   combined ratio stopped improving, with the Florida policyholder credits in Q3 2025. Right class, wrong reason: a hypothesis is that
   growth deceleration from a record margin, not the P/E against a stale year, was the signal that mattered.
3. **FAIR and RICH from 2024-12-13 to 2025-10-10 fell over one year (0 of 44 beat SPY)**, at 14-20x FY24's $14.40, the best margin year in the decade (a combined
   ratio of 88.8). A cyclical insurer at a peak margin trades on the margin's direction; the frozen signals (premium growth, the combined
   ratio change, the pre-tax margin change) were mostly at BASE-BULL then. The 2026 profile's own words ("combined ratio is at a cyclical
   peak") say the same in hindsight.
4. **CHEAP from the Q3 2025 print and all of 2026** (10-15x FY24's, then FY25's EPS) is too recent to score: the eight dates with a 1-year
   horizon rose +4.8% to +19.0% (5 of 8 beat SPY), the 26 with six months a median +6.8% (8 beat SPY). The test of observation 3 is whether
   CHEAP at a margin peak with slowing premiums holds once the 2027-2028 outcomes exist.
5. **BEAR at -79.2%/yr from the Q4 2022 print** (FY21 to FY22, the marks year) and XBULL at +249.3%/yr from the Q4 2024 print (FY22 to
   FY24) are both artefacts of the same trough year; the scenario landings (XBULL 100 of 153) say the trough's rebound, not a forecast,
   set the range. Neither changed a class here.
6. Profile drift: the 2026 profile files Progressive CYCLICAL (risk 1) against CYCLICAL (risk 2) here; no theme involved (GENAI and GLP1
   read as out of scope on Progressive's own words).

## Tables
## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-01-21) | 3 | +54.5% | +49.7% to +58.9% | 3 | 3 | +28.7% | 3 |
| class RICH, legacy tier AVOID (2022-01-27 to 2022-12-30) | 49 | +87.9% | +67.1% to +119.7% | 49 | 49 | +48.0% | 0 |
| FY21E $9.66 (last full year, FY20) (2022-01-07 to 2022-01-21) | 3 | +54.5% | +49.7% to +58.9% | 3 | 3 | +28.7% | 3 |
| FY22E $5.66 (last full year, FY21) (2022-01-27 to 2022-12-30) | 49 | +87.9% | +67.1% to +119.7% | 49 | 49 | +48.0% | 0 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | +54.5% | +49.7% to +58.9% | 3 | 3 | +28.7% | 3 |
| latest print Q4 2021 (2022-01-27 to 2022-04-08) | 11 | +78.8% | +67.1% to +87.9% | 11 | 11 | +34.5% | 0 |
| latest print Q1 2022 (2022-04-14 to 2022-07-08) | 13 | +86.5% | +70.7% to +98.4% | 13 | 13 | +45.3% | 0 |
| latest print Q2 2022 (2022-07-15 to 2022-10-07) | 13 | +95.9% | +79.6% to +119.7% | 13 | 13 | +53.0% | 0 |
| latest print Q3 2022 (2022-10-14 to 2022-12-30) | 12 | +100.4% | +85.9% to +118.7% | 12 | 12 | +65.3% | 0 |
3y (52 dates with one): 52 of 52 cleared, 48 beat SPY; range +68.4% to +170.2%
1y range 1.0 36.2 excess 2y 28.5 77.6
drawdown -23.0 -23.0

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 52 | +89.8% | +34.3% to +127.6% | 52 | 42 | +76.7% | 0 |
| FY22E $5.66 (last full year, FY21) (2023-01-06 to 2023-01-20) | 3 | +80.9% | +79.1% to +95.7% | 3 | 3 | +66.7% | 0 |
| FY23E $1.18 (last full year, FY22) (2023-01-26 to 2023-12-29) | 49 | +89.8% | +34.3% to +127.6% | 49 | 39 | +77.5% | 0 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | +80.9% | +79.1% to +95.7% | 3 | 3 | +66.7% | 0 |
| latest print Q4 2022 (2023-01-26 to 2023-04-06) | 11 | +96.5% | +79.0% to +118.1% | 11 | 11 | +66.2% | 0 |
| latest print Q1 2023 (2023-04-14 to 2023-07-07) | 13 | +109.6% | +92.3% to +127.6% | 13 | 13 | +91.0% | 0 |
| latest print Q2 2023 (2023-07-14 to 2023-10-06) | 13 | +88.7% | +72.6% to +117.0% | 13 | 13 | +93.3% | 0 |
| latest print Q3 2023 (2023-10-13 to 2023-12-29) | 12 | +45.6% | +34.3% to +58.0% | 12 | 2 | +61.6% | 0 |
3y (49 dates with one): 47 of 52 cleared, 10 beat SPY; range +46.9% to +111.1%
1y range 21.1 87.0 excess 2y -26.2 85.9
drawdown -30.1 -13.2

## 2024 (49 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-06) | 49 | +4.5% | -10.7% to +42.9% | 2 | 0 | +5.9% | 47 |
| FY23E $1.18 (last full year, FY22) (2024-01-05 to 2024-01-19) | 3 | +39.8% | +30.0% to +42.9% | 2 | 0 | +48.5% | 1 |
| FY24E $6.58 (last full year, FY23) (2024-01-25 to 2024-12-06) | 46 | +4.4% | -10.7% to +26.3% | 0 | 0 | +5.3% | 46 |
| latest print Q3 2023 (2024-01-05 to 2024-01-19) | 3 | +39.8% | +30.0% to +42.9% | 2 | 0 | +48.5% | 1 |
| latest print Q4 2023 (2024-01-25 to 2024-04-05) | 11 | +16.3% | +1.4% to +26.3% | 0 | 0 | +28.5% | 11 |
| latest print Q1 2024 (2024-04-12 to 2024-07-12) | 14 | +5.6% | -1.4% to +19.4% | 0 | 0 | +9.1% | 14 |
| latest print Q2 2024 (2024-07-17 to 2024-10-11) | 13 | -4.4% | -10.7% to +7.9% | 0 | 0 | -13.7% | 13 |
| latest print Q3 2024 (2024-10-16 to 2024-12-06) | 8 | -2.6% | -7.1% to +3.0% | 0 | 0 | -16.9% | 8 |
3y: none yet
1y range -15.0 52.7 excess 2y -49.7 -7.1
drawdown -34.6 -30.1

landing {'BASE': 3, 'BULL': 50, 'XBULL': 100}
drift {'{"then": {"kind": "CYCLICAL", "risk": 2}, "today": {"kind": "CYCLICAL", "reviewed": "2026-09-22", "risk": 1, "why": "Progressive: elite underwriter, but combine'}
no 2-year horizon yet: 105 ['2024-12-13'] ['2026-12-11']

## 1-year returns where no 2-year horizon has elapsed (52 dates, 2024-12-13 to 2025-12-05)

| Group | Dates | Median 1-yr total return | Range | Cleared 15% hurdle | Beat SPY |
|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-12-13 to 2025-05-30) | 16 | -18.1% | -28.3% to -2.8% | 0 | 0 |
| class FAIR, legacy tier WATCHLIST (2025-01-30 to 2025-10-10) | 22 | -8.7% | -19.0% to -0.1% | 0 | 0 |
| class FAIR, legacy tier AVOID (2025-02-14 to 2025-06-13) | 6 | -19.4% | -24.5% to -16.8% | 0 | 0 |
| class CHEAP, legacy tier WATCHLIST (2025-10-16 to 2025-12-05) | 5 | +9.0% | +4.8% to +10.9% | 0 | 3 |
| class CHEAP, legacy tier ACCUMULATE (2025-10-24 to 2025-11-07) | 3 | +11.2% | +10.4% to +19.0% | 1 | 2 |
| FY24E $6.58 (last full year, FY23) (2024-12-13 to 2025-01-24) | 7 | -4.8% | -11.2% to -2.8% | 0 | 0 |
| FY25E $14.4 (last full year, FY24) (2025-01-30 to 2025-12-05) | 45 | -9.9% | -28.3% to +19.0% | 1 | 5 |
| latest print Q3 2024 (2024-12-13 to 2025-01-24) | 7 | -4.8% | -11.2% to -2.8% | 0 | 0 |
| latest print Q4 2024 (2025-01-30 to 2025-04-11) | 11 | -19.3% | -24.5% to -11.0% | 0 | 0 |
| latest print Q1 2025 (2025-04-17 to 2025-07-11) | 13 | -19.0% | -28.3% to -0.1% | 0 | 0 |
| latest print Q2 2025 (2025-07-17 to 2025-10-10) | 13 | -6.8% | -10.3% to -3.6% | 0 | 0 |
| latest print Q3 2025 (2025-10-16 to 2025-12-05) | 8 | +10.6% | +4.8% to +19.0% | 1 | 5 |
