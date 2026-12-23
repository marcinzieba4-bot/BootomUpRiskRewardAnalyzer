# COST retrospective, 2008-2009: findings (HINDSIGHT)

Everything below is computed from `outcome.json` (market data after each date). These are hypotheses for the live model, never inputs: no rule,
parameter or encoding of the COST series, or of any other ticker, changes because of them (retro/README.md, "The one rule", point 3). The outcomes
were computed after every model was built, validated, committed and firewall-tested.

## The numbers

105 weekly dates, 2008-01-04 to 2009-12-31 (`python3 retro/generators/cost/findings_tables.py --from 2008-01-01 --to 2009-12-31`). Medians per group. Returns
include dividends; "vs SPY" is the excess over SPY's total return; "to avg m12-m24" is the return to the average price of months 12-24. "Call hit 2y" is
the share whose 2-year outcome met the class's expectation (CHEAP: clear the 15%/yr hurdle or beat SPY).

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 71 | +15.3 | -0.1 | +44.6 | +3.5 | +70.5 | +19.2 | +23.9 | -27.9 | 61/71 |
| FAIR | 13 | -31.0 | -3.5 | -16.2 | -1.7 | +18.0 | +17.3 | -17.6 | -48.1 | 10/13 |
| RICH | 21 | +10.9 | +0.4 | +40.2 | +23.3 | +69.0 | +30.5 | +28.6 | -16.1 | 7/21 |
| 2008 H1 | 26 | -31.6 | +5.5 | -9.4 | +3.1 | +15.4 | +14.6 | -20.9 | -48.5 | 26/26 |
| 2008 H2 | 27 | -8.7 | -7.7 | +6.2 | -5.2 | +35.1 | +17.8 | -6.2 | -38.6 | 17/27 |
| 2009 H1 | 25 | +27.9 | -7.0 | +71.3 | +7.4 | +93.5 | +21.0 | +40.9 | -13.2 | 25/25 |
| 2009 H2 | 27 | +14.9 | +1.8 | +49.3 | +27.1 | +81.8 | +46.4 | +31.9 | -16.1 | 10/27 |
| all | 105 | +11.4 | +0.1 | +38.9 | +3.5 | +66.3 | +19.4 | +23.9 | -27.9 | 78/105 |

2-year scenario landing by class: CHEAP BASE 24, CHEAP BEAR 30, CHEAP BULL 17, FAIR BEAR 10, FAIR BULL 3, RICH BEAR 7, RICH BULL 11, RICH XBULL 3

The same classes, split by price phase (2-year medians):

| dates | class | n | 2y total % | 2y vs SPY | cleared the 15%/yr hurdle | call hit |
|---|---|---|---|---|---|---|
| 2008-01-04 to 2008-10-03 | CHEAP | 23 | -6.0 | +3.4 | 0 | 19 |
| 2008-01-04 to 2008-10-03 | FAIR | 10 | -16.4 | -3.9 | 0 | 10 |
| 2008-01-04 to 2008-10-03 | RICH | 7 | -17.5 | -2.4 | 0 | 7 |
| 2008-10-09 to 2009-09-04 | CHEAP | 48 | +61.2 | +4.8 | 42 | 42 |
| 2009-09-11 to 2009-12-31 | FAIR | 3 | +48.4 | +33.4 | 3 | 0 |
| 2009-09-11 to 2009-12-31 | RICH | 14 | +43.7 | +26.6 | 14 | 0 |

## What the series suggests (hypotheses)

- **CHEAP meant two different things.** The 48 dates from October 2008, at 13.7-20.1x the last full year's EPS, returned a median +61.2% over two years. The 23
  dates before, at 22.8-25.8x with the price 20-36% above the EPP floor, lost a median 6.0%, and none cleared the hurdle. Those
  earlier dates count mostly as hits because SPY fell more. Test on other tickers whether CHEAP far above the floor deserves the same name.
- **The ranking inside 2008 was right, the level was not.** Before October 2008, CHEAP did better than FAIR and FAIR about as well as RICH, but all three lost money.
- **RICH at the trough of earnings was wrong every time.** All 14 RICH dates from September 2009 cleared the hurdle and beat SPY. Twelve of them came after fiscal
  2009's $2.47 replaced $2.89, which raised the P/E and set the BEAR rate at -14.5% together. For a company without a guide, the rollover rule reads a
  one-year earnings dip twice. Test this on other tickers without EPS guides.
- **Weak quarters did not mark weak returns.** The proxy composite was lowest (1.15) on the Q2 FY09 print, and every CHEAP date of 2009 H1 met its call.
- **The July 2008 warning reset the price, not the earnings anchor.** The class moved from RICH (2008-07-18) to CHEAP (2008-07-25) on the fall alone, and that did not
  pay: three of the four CHEAP dates of August 2008 missed.

## Not concluded

One stock over two years mostly tests "buy lower" (retro/README.md, "Scoring a single stock"). The weekly dates overlap heavily, so 105 dates are far fewer
independent observations, and every result here shares one crash and one recovery.

# COST retrospective, 2010-2013: findings (HINDSIGHT)

Labels only, computed after every model of the range was built, validated, committed and firewall-tested. No rule, parameter or encoding changes because of them.

## The numbers

209 weekly dates, 2010-01-08 to 2013-12-31 (`python3 retro/generators/cost/findings_tables.py --from 2010-01-01 --to 2013-12-31`), medians per group, columns as
above.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 1 | +51.9 | +18.5 | +77.5 | +38.9 | +122.8 | +56.8 | +54.7 | -16.1 | 1/1 |
| FAIR | 25 | +38.3 | +20.6 | +56.1 | +31.7 | +109.7 | +55.9 | +44.5 | -16.1 | 0/25 |
| RICH | 183 | +21.6 | +5.5 | +46.5 | +8.8 | +67.4 | +15.4 | +25.9 | -12.2 | 8/183 |
| 2010 H1 | 25 | +28.0 | +9.8 | +48.5 | +25.4 | +94.6 | +52.5 | +37.2 | -16.1 | 0/25 |
| 2010 H2 | 27 | +33.2 | +23.4 | +58.9 | +33.4 | +103.0 | +48.1 | +39.9 | -16.1 | 1/27 |
| 2011 H1 | 25 | +14.6 | +9.9 | +51.4 | +30.0 | +63.3 | +16.2 | +27.9 | -16.1 | 0/25 |
| 2011 H2 | 27 | +23.2 | +4.3 | +54.6 | +8.7 | +70.5 | +3.4 | +31.1 | -10.3 | 0/27 |
| 2012 H1 | 26 | +31.6 | +15.2 | +44.8 | +1.9 | +87.5 | +26.1 | +32.7 | -12.2 | 1/26 |
| 2012 H2 | 26 | +27.1 | +5.2 | +36.4 | -6.1 | +69.1 | +16.9 | +21.5 | -12.2 | 3/26 |
| 2013 H1 | 26 | +8.6 | -11.6 | +42.0 | +4.3 | +53.5 | +15.2 | +22.1 | -12.2 | 2/26 |
| 2013 H2 | 27 | +12.2 | -6.3 | +34.3 | +13.2 | +42.7 | +9.2 | +21.9 | -14.9 | 2/27 |
| all | 209 | +22.7 | +6.4 | +48.0 | +11.8 | +72.3 | +20.0 | +27.3 | -13.4 | 9/209 |

2-year scenario landing by class: CHEAP XBULL 1, FAIR BULL 3, FAIR XBULL 22, RICH BULL 7, RICH XBULL 176

By the P/E's percentile in its own ten years, and by the proxy composite of the signals (2-year medians; the hurdle is 15%/yr):

| group | dates | 2y total % | 2y vs SPY | cleared the hurdle | beat SPY |
|---|---|---|---|---|---|
| percentile up to 69 | 33 | +54.5 | +30.8 | 33 | 33 |
| percentile 70-89 | 42 | +53.0 | +30.1 | 42 | 42 |
| percentile 90-96 | 49 | +50.1 | +8.0 | 49 | 44 |
| percentile 97-100 | 85 | +36.7 | +1.7 | 67 | 49 |
| Ratio B infinite | 28 | +32.5 | -6.1 | 15 | 11 |
| proxy composite up to 2.00 | 45 | +42.1 | +10.0 | 44 | 40 |
| proxy composite 2.01-2.40 | 76 | +46.4 | +5.8 | 59 | 49 |
| proxy composite above 2.40 | 88 | +50.7 | +26.0 | 88 | 79 |

## What the series suggests (hypotheses)

- **RICH was wrong as a call to stay away.** 165 of the 183 RICH dates cleared the hurdle and 142 beat SPY; 8 missed both and count as hits. No date of the range
  lost money over two years (the lowest is +26.9%).
- **The order was still right.** The higher the P/E stood in its own range, the lower the median two-year return, and the excess over SPY nearly vanished from the
  97th percentile. An infinite Ratio B marked the weakest group. For Costco the percentile ranked returns; the level of the RICH line did not separate good from bad.
- **The anchor lagged the earnings.** EPS went from $2.92 to $4.63 in three fiscal years, 16.6% a year, above the BULL rate on 181 of the 209 dates. With no guide, each
  model priced the year behind it: 199 dates landed in the XBULL scenario and 10 in BULL. Test on other tickers without EPS guides whether the
  last full year's EPS biases a steady grower toward RICH.
- **Strong signals went with better returns** (proxy composite above 2.40), but the group is mostly 2010 to early 2011, when the P/E was also lowest, so the two can't be told apart here.
- **The one CHEAP date (2010-07-02) had the best one-year return of 2010 (+51.9%),** with the same signals as its FAIR neighbours: one date, no evidence.

## Not concluded

One stock in one rising market. The two-year windows overlap almost entirely, so 209 dates are perhaps two independent observations. The 2008-2009 dates, where CHEAP
before the crash lost money, show how far the sign of these results depends on the years.

# COST retrospective, 2014-2017: findings (HINDSIGHT)

Labels only, computed after every model of the range was built, validated, committed and firewall-tested. No rule, parameter or encoding changes because of them.

## The numbers

208 weekly dates, 2014-01-10 to 2017-12-29 (`python3 retro/generators/cost/findings_tables.py --from 2014-01-01 --to 2017-12-31`), medians per group, columns as
above.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| RICH | 208 | +17.2 | +6.2 | +36.2 | +14.6 | +64.5 | +24.2 | +22.9 | -17.5 | 40/208 |
| 2014 H1 | 25 | +32.2 | +17.6 | +38.5 | +27.2 | +58.2 | +24.5 | +30.3 | -15.2 | 0/25 |
| 2014 H2 | 26 | +21.1 | +17.6 | +26.2 | +12.8 | +42.1 | +9.6 | +22.8 | -16.3 | 0/26 |
| 2015 H1 | 26 | +3.2 | +4.8 | +20.3 | +4.2 | +42.7 | +4.4 | +8.8 | -16.3 | 6/26 |
| 2015 H2 | 27 | +6.0 | -8.2 | +16.6 | -11.6 | +58.3 | +16.6 | +11.0 | -17.5 | 26/27 |
| 2016 H1 | 25 | +14.0 | -6.3 | +36.0 | -5.1 | +65.5 | +20.8 | +14.0 | -17.5 | 8/25 |
| 2016 H2 | 27 | +12.4 | -8.5 | +52.2 | +17.9 | +95.1 | +51.2 | +28.6 | -17.5 | 0/27 |
| 2017 H1 | 26 | +16.8 | +0.2 | +44.0 | +20.6 | +85.8 | +52.6 | +28.0 | -22.2 | 0/26 |
| 2017 H2 | 26 | +42.5 | +27.4 | +80.4 | +56.2 | +119.5 | +79.6 | +50.2 | -22.2 | 0/26 |

2-year scenario landing: RICH BULL 19, RICH XBULL 189

By the P/E's percentile in its own ten years, by Ratio B and by the proxy composite of the signals (2-year medians; the hurdle is 15%/yr, +32.25% in two years):

| group | dates | 2y total % | 2y vs SPY | cleared the hurdle | beat SPY |
|---|---|---|---|---|---|
| percentile 74-89 | 22 | +59.5 | +34.5 | 22 | 22 |
| percentile 90-96 | 69 | +40.4 | +23.4 | 54 | 55 |
| percentile 97-99 | 69 | +33.5 | +10.7 | 37 | 51 |
| percentile 100 | 48 | +20.6 | +3.8 | 13 | 32 |
| Ratio B finite | 119 | +41.6 | +26.0 | 93 | 96 |
| Ratio B infinite | 89 | +24.4 | +4.8 | 33 | 64 |
| proxy composite up to 1.70 | 63 | +40.6 | +23.2 | 51 | 56 |
| proxy composite 1.71-2.05 | 111 | +34.8 | +5.7 | 62 | 71 |
| proxy composite above 2.05 | 34 | +22.4 | +7.5 | 13 | 33 |

## What the series suggests (hypotheses)

- **RICH on every date carried no information about when to own the stock.** 126 of the 208 dates cleared the hurdle and 160 beat SPY; 40 missed both and count as hits.
  None lost money over two years (the lowest is +7.3%, 2015-10-09).
- **The percentile ranked returns again,** as in 2010-2013: the higher the P/E in its own ten years, the lower the median return, on every step. The 48 dates at the very top of the
  range still returned a median +20.6%. An infinite Ratio B again marked the weaker group.
- **The one stretch where RICH worked was the second half of 2015** (26 of 27 calls hit). The P/E was mostly near the top of its window then, but it was there in 2017 too, when the call failed.
- **The weakest RICH dates were the best to buy.** The five WATCHLIST dates of October and November 2017 returned a median +88.6% over two years. They followed the 53-week
  year's EPS step and a fall in the price: five neighbouring dates, one event.
- **Signals did not help here.** The lowest composites went with the better returns, the opposite of 2010-2013. Neither sign should be used.
- **The anchor lagged less, the multiple did the rest.** EPS grew 9.3% a year from fiscal 2014 to 2017, near the models' BULL rate, yet 189 dates landed in XBULL.
  Test on other tickers whether a P/E held at its own ten-year percentiles is too low for a steady grower whose multiple keeps rising.

## Not concluded

One stock in one rising market, with two-year windows that overlap almost entirely: perhaps two independent observations. The percentile result now holds in two
ranges, but they share the same rise of one multiple.

# COST retrospective, 2018-2021: findings (HINDSIGHT)

Labels only, computed after every model of the range was built, validated, committed and firewall-tested. No rule, parameter or encoding changes because of them.

## The numbers

209 weekly dates, 2018-01-05 to 2021-12-31 (`python3 retro/generators/cost/findings_tables.py --from 2018-01-01 --to 2021-12-31`), medians per group, columns as
above.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| RICH | 209 | +27.2 | +15.9 | +55.9 | +28.5 | +95.3 | +47.1 | +40.0 | -22.2 | 0/209 |
| 2018 H1 | 26 | +25.9 | +17.8 | +59.2 | +44.3 | +98.2 | +41.6 | +46.4 | -22.2 | 0/26 |
| 2018 H2 | 26 | +29.9 | +19.1 | +56.3 | +32.4 | +109.2 | +46.5 | +37.4 | -21.0 | 0/26 |
| 2019 H1 | 26 | +28.9 | +24.2 | +59.5 | +11.4 | +139.0 | +76.3 | +42.2 | -20.5 | 0/26 |
| 2019 H2 | 26 | +24.5 | +8.5 | +66.7 | +11.9 | +80.4 | +45.0 | +33.2 | -20.5 | 0/26 |
| 2020 H1 | 26 | +26.1 | -10.7 | +70.9 | +28.0 | +70.3 | +29.8 | +56.6 | -20.5 | 0/26 |
| 2020 H2 | 27 | +37.0 | +3.0 | +41.7 | +27.1 | +67.6 | +30.6 | +45.5 | -31.5 | 0/27 |
| 2021 H1 | 25 | +45.4 | +32.4 | +37.3 | +33.1 | +111.4 | +79.2 | +37.5 | -31.5 | 0/25 |
| 2021 H2 | 27 | +4.6 | +20.1 | +21.0 | +19.7 | +95.7 | +66.3 | +9.2 | -31.5 | 0/27 |

2-year scenario landing: RICH XBULL 209

By the P/E's percentile in its own ten years, by Ratio B and by the proxy composite of the signals (2-year medians; the hurdle is 15%/yr, +32.25% in two years):

| group | dates | 2y total % | 2y vs SPY | cleared the hurdle | beat SPY |
|---|---|---|---|---|---|
| percentile 80-89 | 2 | +93.3 | +37.1 | 2 | 2 |
| percentile 90-96 | 32 | +69.5 | +36.2 | 32 | 31 |
| percentile 97-99 | 72 | +62.5 | +31.7 | 65 | 72 |
| percentile 100 | 103 | +51.6 | +25.4 | 78 | 103 |
| Ratio B finite | 75 | +60.6 | +36.3 | 71 | 74 |
| Ratio B infinite | 134 | +52.8 | +25.4 | 106 | 134 |
| proxy composite up to 2.00 | 62 | +70.9 | +23.5 | 62 | 61 |
| proxy composite 2.01-2.40 | 92 | +57.6 | +34.5 | 91 | 92 |
| proxy composite above 2.40 | 55 | +30.4 | +24.0 | 24 | 55 |

## What the series suggests (hypotheses)

- **RICH failed on every date.** 177 of the 209 dates cleared the hurdle, 208 beat SPY and none missed both, so no call is a hit. The lowest two-year return is
  +9.5% (2021-11-19). Every date landed in the XBULL scenario: the models' whole range of outcomes was too low.
- **The percentile ranked returns for the third range in a row:** the median two-year return falls on every step from 80 to 100. It ranks, it does not warn: the 103 dates at the top of
  the window still returned a median +51.6%. An infinite Ratio B again marked the weaker group, by a small margin.
- **The weakest RICH dates were again the best to buy.** The two WATCHLIST dates of December 2018 returned a median +93.3%, as those of late 2017 had done: one market
  low each time, not independent evidence.
- **Strong signals came late.** The proxy composite above 2.40 (from the Q4 FY20 print) went with the lowest median return, the opposite of 2010-2013 and the same as 2014-2017.
- **Neither the pandemic nor the tax law shows in the calls.** The classes did not move, and the one-off items of those years would not have moved them.
- **Growth and the multiple both ran past the models.** EPS went from $7.09 to $11.27 in three fiscal years, 16.7% a year, and the P/E on the last full year's EPS
  from 27.4x (2018-12-21) to 51.6x (2021-09-10). Test on other tickers whether a cap at the 90th percentile of its own past fits a steady grower.

## Not concluded

One stock whose multiple rose for a decade, with two-year windows that overlap almost entirely: perhaps two independent observations. A class that never changes can't be tested inside this
range. The one-year return of the last date is -19.0% (2021-12-31), so the sign of the short horizon already depends on the year.
