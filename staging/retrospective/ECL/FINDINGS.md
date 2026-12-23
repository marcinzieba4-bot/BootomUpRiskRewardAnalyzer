# ECL retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 ECL weekly dates from 2008-01-04 to 2009-12-31, all Ecolab Inc. (NYSE: ECL). They are **labels
and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time build, validation
outputs, README section and firewall result were committed and pushed (891e69f08a, 9bf62eae63, 20fe76f65f), on 2026-12-22. Every date has its
6-month, 1-, 2- and 3-year horizons. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle
or beat the benchmark (SPY), RICH should miss the hurdle and lag it, FAIR sits between. Tables: `retro/generators/ecl/findings_tables.py`.

## What stands out

- **88 of 105 calls held:** CHEAP 88 of 100, RICH 0 of 5. All five RICH dates (January and February 2008) returned -7.9% to -1.0% over two
  years, so they missed the hurdle as called, but beat SPY by 8 to 11 points: "RICH" was right on return and wrong on relative return.
- **CHEAP was mostly a relative call in 2008.** Of its 47 dates that year only 10 cleared the hurdle, all from 2008-10-10 on, and 41 beat SPY.
  Bought from February to July 2008 near 23-26x earnings, the stock returned -9.9% to +13.9% in two years with a drawdown of 40%.
- **The price against the EPP floor separates the absolute returns.** The dates at least 11% below the floor (2008-10-10 to 2009-07-24, 42 dates)
  returned +30.1% to +65.9%, and 40 of them cleared the hurdle. The CHEAP dates less than 11% below it or above it returned -9.9% to +32.7%, and
  1 of 58 cleared it.
- **The weakest CHEAP group is August to October 2009** (the Q2 2009 print, $40.90-47.05): 4 of 13 held, +6.6% to +25.4%. The price had
  recovered to the floor while BASE growth was under 1%/yr.
- **The bear market's fixed-currency sales signals did not matter:** the 13 dates with all five data signals at BEAR (the Q1 2009 print) returned
  +35.5% to +54.9%.

**A testable use for the live model** (a hypothesis from one ticker and one recession, with overlapping two-year windows, so far fewer than 105
independent observations): split CHEAP by the distance to the EPP floor, and treat only "well below the floor" as a call on absolute return. Test it
on other tickers and periods before relying on it.


## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2008-01-04 to 2008-02-01) | 3 | -7.2% | -7.9% to -3.7% | 0 | 3 | -18.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2008-01-18 to 2008-02-08) | 2 | -1.0% | -6.3% to -1.0% | 0 | 2 | -14.6% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-25 to 2008-01-25) | 1 | -0.3% | -0.3% to -0.3% | 0 | 1 | -12.9% | 1 |
| class CHEAP, legacy tier BUY (2008-02-13 to 2008-12-26) | 46 | +8.2% | -9.9% to +52.8% | 10 | 40 | -0.1% | 44 |
| FY07E $1.655 (the Q3 2007 release's $1.65-1.66) (2008-01-04 to 2008-02-08) | 6 | -3.7% | -7.9% to -0.3% | 0 | 6 | -15.8% | 1 |
| FY08E $1.86 (the Q4 2007 release's $1.84-1.88) (2008-02-13 to 2008-04-18) | 10 | +1.7% | -9.9% to +4.1% | 0 | 10 | -5.6% | 10 |
| FY08E $1.86 (the Q1 2008 release's $1.84-1.88) (2008-04-25 to 2008-07-18) | 13 | +7.9% | +2.6% to +13.9% | 0 | 13 | -1.1% | 13 |
| FY08E $1.865 (the Q2 2008 release's $1.85-1.88) (2008-07-25 to 2008-10-17) | 13 | +11.2% | +2.7% to +33.7% | 2 | 12 | +0.6% | 13 |
| FY08E $1.86 (the Q3 2008 release's $1.85-1.87) (2008-10-24 to 2008-12-26) | 10 | +39.6% | +30.1% to +52.8% | 8 | 5 | +32.0% | 8 |
| latest print Q3 2007 (2008-01-04 to 2008-02-08) | 6 | -3.7% | -7.9% to -0.3% | 0 | 6 | -15.8% | 1 |
| latest print Q4 2007 (2008-02-13 to 2008-04-18) | 10 | +1.7% | -9.9% to +4.1% | 0 | 10 | -5.6% | 10 |
| latest print Q1 2008 (2008-04-25 to 2008-07-18) | 13 | +7.9% | +2.6% to +13.9% | 0 | 13 | -1.1% | 13 |
| latest print Q2 2008 (2008-07-25 to 2008-10-17) | 13 | +11.2% | +2.7% to +33.7% | 2 | 12 | +0.6% | 13 |
| latest print Q3 2008 (2008-10-24 to 2008-12-26) | 10 | +39.6% | +30.1% to +52.8% | 8 | 5 | +32.0% | 8 |
3y (52 dates with one): 8 of 52 cleared, 49 beat SPY; range +2.3% to +75.5%
1y range -32.4 41.9 excess 2y -12.8 26.6
drawdown -41.7 -18.4

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +38.6% | +6.6% to +65.9% | 31 | 20 | +28.4% | 43 |
| FY08E $1.86 (the Q3 2008 release's $1.85-1.87) (2009-01-02 to 2009-01-16) | 3 | +44.1% | +36.7% to +50.6% | 3 | 2 | +31.8% | 3 |
| FY08E $1.86 (the 8-K of 2009-01-20's $1.85-1.87) (2009-01-23 to 2009-02-06) | 3 | +46.9% | +43.9% to +48.6% | 3 | 0 | +35.6% | 3 |
| FY09E $2.00 (the Q4 2008 release's $1.95-2.05) (2009-02-13 to 2009-04-24) | 11 | +51.6% | +38.5% to +65.9% | 11 | 0 | +45.4% | 11 |
| FY09E $2.00 (the Q1 2009 release's $1.95-2.05) (2009-04-29 to 2009-07-24) | 13 | +46.1% | +35.5% to +54.9% | 13 | 5 | +31.7% | 13 |
| FY09E $1.99 (the Q2 2009 release's $1.96-2.02) (2009-07-29 to 2009-10-23) | 13 | +16.7% | +6.6% to +25.4% | 0 | 4 | +15.2% | 4 |
| FY09E $1.995 (the Q3 2009 release's $1.98-2.01) (2009-10-28 to 2009-12-31) | 10 | +26.3% | +22.6% to +32.7% | 1 | 9 | +14.4% | 9 |
| latest print Q3 2008 (2009-01-02 to 2009-02-06) | 6 | +46.9% | +36.7% to +50.6% | 6 | 2 | +35.6% | 6 |
| latest print Q4 2008 (2009-02-13 to 2009-04-24) | 11 | +51.6% | +38.5% to +65.9% | 11 | 0 | +45.4% | 11 |
| latest print Q1 2009 (2009-04-29 to 2009-07-24) | 13 | +46.1% | +35.5% to +54.9% | 13 | 5 | +31.7% | 13 |
| latest print Q2 2009 (2009-07-29 to 2009-10-23) | 13 | +16.7% | +6.6% to +25.4% | 0 | 4 | +15.2% | 4 |
| latest print Q3 2009 (2009-10-28 to 2009-12-31) | 10 | +26.3% | +22.6% to +32.7% | 1 | 9 | +14.4% | 9 |
3y (53 dates with one): 48 of 53 cleared, 49 beat SPY; range +39.7% to +105.2%
1y range 6.6 46.1 excess 2y -32.8 15.8
drawdown -21.5 -13.0

# ECL 2010-2013 (hindsight)

The 209 weekly dates from 2010-01-08 to 2013-12-31, under the same warning: **labels and hypotheses**, never inputs. Scored only after the build,
validation outputs, checks, README part and firewall result were committed and pushed (21a1151b70 to 0c24905f4b), on 2026-12-22. Every date has
its 1-, 2- and 3-year horizons. Tables: `findings_tables.py 2010,2011,2012,2013`.

## What stands out

- **173 of 209 calls held:** CHEAP 152 of 160, FAIR 2 of 4, RICH 19 of 45. Every date gained: +10.4% to +108.6% over two years, with 178 of 209
  over the 15%/yr hurdle (+32.2%) and the same number ahead of SPY.
- **CHEAP worked throughout,** +22.4% to +108.6%. The eight misses fall short of both tests by a little (behind SPY by 0.9 to 4.2 points): four
  from 2010-09-17 to 2010-10-08 and four from 2013-07-31 to 2013-08-30.
- **RICH near the median multiple was wrong every time; RICH far above it was right.** The 25 RICH dates at or under the 60th percentile of
  the stock's own P/E range (February 2012 to 2013-07-05) held 0 of 25: all cleared the hurdle, 23 beat SPY. The 20 above it (from
  2013-07-12, the 63rd to 95th percentile) held 19 of 20, returning +10.4% to +26.9%.
- **The four summer 2013 CHEAP misses are the dates Champion's sales lifted BASE growth to 12.5%/yr** at a 66th-68th percentile multiple. On the
  releases' growth excluding acquisitions three of the four are not CHEAP (`sens_ecl_2010.py`). All four returned +22.4% to +29.5% and lagged SPY.
- **The Nalco reading cost calls.** Pro forma growth for 2012 made 19 dates RICH (2012-10-19 to 2013-02-22) that reported growth would have made
  CHEAP, and those returned +41% to +66%. That is luck, not evidence: an +80% growth rate is not a forecast, and the rule stays as decided.
- **Returns came down as the multiple rose:** the 0-25th percentile dates returned +28.6% to +108.6%, the 81st and above +10.4% to +22.9%.

**A testable use for the live model** (a hypothesis from one ticker in one rising market, with overlapping windows, so far fewer than 209
independent observations): act on RICH only when the stock is also well above its own usual multiple, say over the 60th percentile, and check
whether an acquisition is what makes BASE growth high before trusting a CHEAP at an above-median multiple. The 2008-2009 idea, to trust CHEAP on
absolute return only well below the floor, finds no support here: 91 of 95 dates at or below the adjusted floor cleared the hurdle, and so did 87
of 114 above it. Test both on other tickers before relying on either.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +41.1% | +28.6% to +56.3% | 47 | 48 | +22.2% | 48 |
| FY09E $1.995 (the Q3 2009 release's $1.98-2.01) (2010-01-08 to 2010-02-05) | 5 | +37.6% | +31.7% to +45.0% | 4 | 5 | +16.7% | 5 |
| FY10E $2.21 (the Q4 2009 release's $2.17-2.25) (2010-02-12 to 2010-04-23) | 11 | +42.1% | +33.2% to +52.0% | 11 | 11 | +24.7% | 11 |
| FY10E $2.235 (the Q1 2010 release's $2.21-2.26) (2010-04-28 to 2010-07-23) | 13 | +41.0% | +37.4% to +56.3% | 13 | 13 | +20.4% | 13 |
| FY10E $2.235 (the Q2 2010 release's $2.21-2.26) (2010-07-28 to 2010-10-22) | 13 | +34.0% | +28.6% to +42.4% | 9 | 9 | +20.3% | 9 |
| FY10E $2.23 (the Q3 2010 release's $2.22-2.24) (2010-10-27 to 2010-12-31) | 10 | +45.5% | +43.4% to +53.4% | 10 | 10 | +28.8% | 10 |
| latest print Q3 2009 (2010-01-08 to 2010-02-05) | 5 | +37.6% | +31.7% to +45.0% | 4 | 5 | +16.7% | 5 |
| latest print Q4 2009 (2010-02-12 to 2010-04-23) | 11 | +42.1% | +33.2% to +52.0% | 11 | 11 | +24.7% | 11 |
| latest print Q1 2010 (2010-04-28 to 2010-07-23) | 13 | +41.0% | +37.4% to +56.3% | 13 | 13 | +20.4% | 13 |
| latest print Q2 2010 (2010-07-28 to 2010-10-22) | 13 | +34.0% | +28.6% to +42.4% | 9 | 9 | +20.3% | 9 |
| latest print Q3 2010 (2010-10-27 to 2010-12-31) | 10 | +45.5% | +43.4% to +53.4% | 10 | 10 | +28.8% | 10 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +63.3% to +126.3%
1y range -4.7 27.9 excess 2y -4.2 34.5
drawdown -21.5 -21.5

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | +70.1% | +48.8% to +108.6% | 52 | 52 | +39.0% | 52 |
| FY10E $2.23 (the Q3 2010 release's $2.22-2.24) (2011-01-07 to 2011-02-11) | 6 | +52.6% | +48.8% to +53.2% | 6 | 6 | +33.9% | 6 |
| FY11E $2.50 (the Q4 2010 release's $2.47-2.53) (2011-02-18 to 2011-04-21) | 10 | +62.0% | +54.2% to +68.4% | 10 | 10 | +37.8% | 10 |
| FY11E $2.51 (the Q1 2011 release's $2.49-2.53) (2011-04-27 to 2011-07-15) | 12 | +63.1% | +55.0% to +71.2% | 12 | 12 | +35.1% | 12 |
| FY11E $2.54 (the 8-K of 2011-07-20's $2.52-2.56) (2011-07-22 to 2011-07-22) | 1 | +80.9% | +80.9% to +80.9% | 1 | 1 | +41.6% | 1 |
| FY11E $2.54 (the Q2 2011 release's $2.52-2.56) (2011-07-28 to 2011-10-21) | 13 | +94.0% | +80.1% to +108.6% | 13 | 13 | +57.0% | 13 |
| FY11E $2.54 (the Q3 2011 release's $2.53-2.55) (2011-10-26 to 2011-12-30) | 10 | +92.5% | +83.2% to +102.2% | 10 | 10 | +56.0% | 10 |
| latest print Q3 2010 (2011-01-07 to 2011-02-11) | 6 | +52.6% | +48.8% to +53.2% | 6 | 6 | +33.9% | 6 |
| latest print Q4 2010 (2011-02-18 to 2011-04-21) | 10 | +62.0% | +54.2% to +68.4% | 10 | 10 | +37.8% | 10 |
| latest print Q1 2011 (2011-04-27 to 2011-07-22) | 13 | +63.1% | +55.0% to +80.9% | 13 | 13 | +35.1% | 13 |
| latest print Q2 2011 (2011-07-28 to 2011-10-21) | 13 | +94.0% | +80.1% to +108.6% | 13 | 13 | +57.0% | 13 |
| latest print Q3 2011 (2011-10-26 to 2011-12-30) | 10 | +92.5% | +83.2% to +102.2% | 10 | 10 | +56.0% | 10 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +87.2% to +161.7%
1y range 15.8 51.7 excess 2y 26.5 57.0
drawdown -21.5 -8.0

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-10-12) | 37 | +71.4% | +61.4% to +87.3% | 37 | 37 | +56.7% | 37 |
| class FAIR, legacy tier BUY (2012-02-03 to 2012-02-10) | 2 | +67.3% | +62.2% to +67.3% | 2 | 2 | +51.2% | 0 |
| class RICH, legacy tier BUY (2012-02-17 to 2012-12-28) | 13 | +60.4% | +48.1% to +69.7% | 13 | 13 | +53.3% | 0 |
| FY11E $2.54 (the Q3 2011 release's $2.53-2.55) (2012-01-06 to 2012-01-20) | 3 | +75.7% | +75.5% to +78.5% | 3 | 3 | +51.5% | 3 |
| FY11E $2.54 (the 8-K of 2012-01-20's $2.54) (2012-01-27 to 2012-02-24) | 5 | +66.2% | +62.2% to +69.7% | 5 | 5 | +50.4% | 1 |
| FY12E $3.00 (the Q4 2011 release's $2.95-3.05) (2012-02-29 to 2012-04-27) | 9 | +77.3% | +67.8% to +87.1% | 9 | 9 | +57.7% | 9 |
| FY12E $3.00 (the Q1 2012 release's $2.95-3.05) (2012-05-02 to 2012-07-27) | 13 | +66.3% | +61.4% to +79.4% | 13 | 13 | +53.2% | 13 |
| FY12E $2.985 (the Q2 2012 release's $2.95-3.02) (2012-08-01 to 2012-10-26) | 13 | +73.8% | +59.1% to +87.3% | 13 | 13 | +62.3% | 11 |
| FY12E $2.98 (the Q3 2012 release's $2.96-3.00) (2012-11-02 to 2012-12-28) | 9 | +54.3% | +48.1% to +65.9% | 9 | 9 | +53.3% | 0 |
| latest print Q3 2011 (2012-01-06 to 2012-02-24) | 8 | +69.7% | +62.2% to +78.5% | 8 | 8 | +51.2% | 4 |
| latest print Q4 2011 (2012-02-29 to 2012-04-27) | 9 | +77.3% | +67.8% to +87.1% | 9 | 9 | +57.7% | 9 |
| latest print Q1 2012 (2012-05-02 to 2012-07-27) | 13 | +66.3% | +61.4% to +79.4% | 13 | 13 | +53.2% | 13 |
| latest print Q2 2012 (2012-08-01 to 2012-10-26) | 13 | +73.8% | +59.1% to +87.3% | 13 | 13 | +62.3% | 11 |
| latest print Q3 2012 (2012-11-02 to 2012-12-28) | 9 | +54.3% | +48.1% to +65.9% | 9 | 9 | +53.3% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +63.2% to +99.2%
1y range 20.5 57.4 excess 2y 0.3 48.7
drawdown -14.0 -8.0

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2013-01-04 to 2013-07-05) | 12 | +43.1% | +32.8% to +53.5% | 12 | 10 | +46.0% | 0 |
| class CHEAP, legacy tier BUY (2013-02-27 to 2013-06-28) | 15 | +42.8% | +37.1% to +52.2% | 15 | 15 | +33.7% | 15 |
| class RICH, legacy tier ACCUMULATE (2013-07-12 to 2013-07-26) | 3 | +23.2% | +20.3% to +26.9% | 0 | 0 | +20.2% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2013-07-31 to 2013-08-30) | 4 | +28.5% | +22.4% to +29.5% | 0 | 0 | +22.3% | 0 |
| class FAIR, legacy tier ACCUMULATE (2013-08-09 to 2013-09-06) | 2 | +25.4% | +17.4% to +25.4% | 0 | 0 | +20.6% | 2 |
| class RICH, legacy tier WATCHLIST (2013-09-13 to 2013-12-13) | 6 | +17.4% | +12.0% to +22.9% | 0 | 1 | +13.7% | 5 |
| class RICH, legacy tier AVOID (2013-10-18 to 2013-12-31) | 11 | +13.2% | +10.4% to +20.3% | 0 | 0 | +6.5% | 11 |
| FY12E $2.98 (the Q3 2012 release's $2.96-3.00) (2013-01-04 to 2013-01-04) | 1 | +43.1% | +43.1% to +43.1% | 1 | 0 | +46.0% | 0 |
| FY12E $2.98 (the 8-K of 2013-01-08's $2.96-3.00) (2013-01-11 to 2013-02-22) | 7 | +46.2% | +41.3% to +53.5% | 7 | 6 | +46.9% | 0 |
| FY13E $3.43 (the Q4 2012 release's $3.38-3.48) (2013-02-27 to 2013-04-26) | 9 | +45.7% | +42.0% to +52.2% | 9 | 9 | +37.4% | 9 |
| FY13E $3.50 (the Q1 2013 release's $3.45-3.55) (2013-05-01 to 2013-07-26) | 13 | +34.8% | +20.3% to +42.6% | 10 | 10 | +29.1% | 9 |
| FY13E $3.52 (the Q2 2013 release's $3.48-3.56) (2013-07-31 to 2013-09-06) | 6 | +25.4% | +17.4% to +29.5% | 0 | 0 | +22.3% | 2 |
| FY13E $3.52 (the 8-K of 2013-09-12's $3.48-3.56) (2013-09-13 to 2013-10-25) | 7 | +17.4% | +15.1% to +22.9% | 0 | 1 | +12.2% | 6 |
| FY13E $3.53 (the Q3 2013 release's $3.51-3.55) (2013-10-30 to 2013-12-31) | 10 | +13.1% | +10.4% to +15.4% | 0 | 0 | +6.8% | 10 |
| latest print Q3 2012 (2013-01-04 to 2013-02-22) | 8 | +46.2% | +41.3% to +53.5% | 8 | 6 | +46.9% | 0 |
| latest print Q4 2012 (2013-02-27 to 2013-04-26) | 9 | +45.7% | +42.0% to +52.2% | 9 | 9 | +37.4% | 9 |
| latest print Q1 2013 (2013-05-01 to 2013-07-26) | 13 | +34.8% | +20.3% to +42.6% | 10 | 10 | +29.1% | 9 |
| latest print Q2 2013 (2013-07-31 to 2013-10-25) | 13 | +20.3% | +15.1% to +29.5% | 0 | 1 | +16.8% | 8 |
| latest print Q3 2013 (2013-10-30 to 2013-12-31) | 10 | +13.1% | +10.4% to +15.4% | 0 | 0 | +6.8% | 10 |
3y (53 dates with one): 1 of 53 cleared, 27 beat SPY; range +9.6% to +56.0%
1y range 0.9 46.1 excess 2y -10.4 11.5
drawdown -16.2 -14.0

# ECL 2014-2017 (hindsight)

The 208 weekly dates from 2014-01-10 to 2017-12-29, under the same warning: **labels and hypotheses**, never inputs. Scored only after the build,
validation outputs, checks, README part and firewall result were committed and pushed (1b8a8d2fe6 to 5a4efaa342), on 2026-12-23. Every date has
its 1-, 2- and 3-year horizons. Tables: `findings_tables.py 2014,2015,2016,2017`.

## What stands out

- **105 of 208 calls held, close to a coin toss:** RICH 90 of 160, FAIR 5 of 7, CHEAP 10 of 41. In 2008-2009 it was 88 of 105 and in 2010-2013 173 of 209.
- **CHEAP failed.** None of the 41 dates cleared the 15%/yr hurdle (+32.2%), and only 10 beat SPY: -2.8% to +31.0% over two years.
- **The Champion CHEAPs were the worst.** On the 23 dates from 2014-02-21 to 2014-07-25 acquired sales lifted growth to about 18% and BASE to about
  +16.5%/yr; 3 held, returning -2.8% to +14.0%. On the releases' own +5% to +6% excluding acquisitions, only 7 of them stop being CHEAP
  (`sens_ecl_2014.py`): the multiple against the stock's own history did the rest.
- **RICH was right until October 2016 and then wrong every time.** Before 2016-10-28 it held on 90 of 98 dates (+0.9% to +36.5%, mostly behind SPY). From
  2016-10-28 all 62 dates are RICH and none held: +23.9% to +61.6%, all ahead of SPY, 54 over the hurdle. Growth near zero (energy, currency,
  Venezuela) was the low point, and the rule carried it forward for two years.
- **The multiple did not sort the RICH dates.** Above the 90th percentile of the stock's own range 5 of 30 held; at the 50th to 60th 16 of 17 did.
- **The robust calls were the wrong ones:** the 109 dates on which all eight variants agree held 41 times, the 99 on which they split 64 times. The agreement
  is mostly 2017's RICH, so it says that the inputs pointed one way, not that they were right.

**Earlier ideas, checked here.** "Act on RICH only above the 60th percentile" (from 2010-2013) fails: 74 of 141 held above it, 16 of 19 at or below.
"Check whether an acquisition makes BASE growth high before trusting a CHEAP" holds again, on 23 dates.

**A testable use for the live model** (a hypothesis from one ticker, with overlapping windows, so far fewer than 208 independent observations):
treat a CHEAP that rests on acquired growth as unproven, and a RICH that rests on growth near a cyclical low as a relative-value note, not a
reason to sell. Test both on other tickers before relying on either.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-01-17) | 2 | +1.4% | +0.9% to +1.4% | 0 | 0 | +9.3% | 2 |
| class RICH, legacy tier WATCHLIST (2014-01-24 to 2014-11-21) | 11 | +8.0% | +1.9% to +10.2% | 0 | 0 | +0.4% | 10 |
| class CHEAP, legacy tier BUY (2014-02-21 to 2014-12-19) | 22 | +10.7% | -2.8% to +21.0% | 0 | 5 | +5.3% | 5 |
| class CHEAP, legacy tier ACCUMULATE (2014-03-21 to 2014-07-25) | 4 | +10.7% | +0.7% to +11.4% | 0 | 0 | +2.7% | 0 |
| class RICH, legacy tier ACCUMULATE (2014-07-30 to 2014-12-05) | 10 | +9.9% | +2.8% to +11.5% | 0 | 1 | +4.0% | 9 |
| class FAIR, legacy tier ACCUMULATE (2014-08-08 to 2014-08-08) | 1 | +14.5% | +14.5% to +14.5% | 0 | 0 | +4.3% | 1 |
| class FAIR, legacy tier BUY (2014-12-26 to 2014-12-26) | 1 | +13.5% | +13.5% to +13.5% | 0 | 1 | +7.6% | 1 |
| FY13E $3.53 (the Q3 2013 release's $3.51-3.55) (2014-01-10 to 2014-02-14) | 6 | +8.2% | +0.9% to +9.8% | 0 | 0 | +13.2% | 5 |
| FY14E $4.15 (the Q4 2013 release's $4.10-4.20) (2014-02-21 to 2014-04-25) | 10 | +7.0% | -2.8% to +12.4% | 0 | 0 | +5.3% | 0 |
| FY14E $4.15 (the Q1 2014 release's $4.10-4.20) (2014-04-29 to 2014-07-25) | 13 | +11.2% | +7.8% to +14.0% | 0 | 3 | +4.1% | 3 |
| FY14E $4.17 (the Q2 2014 release's $4.14-4.20) (2014-07-30 to 2014-10-24) | 13 | +9.9% | +1.9% to +14.5% | 0 | 0 | +0.7% | 12 |
| FY14E $4.18 (the Q3 2014 release's $4.16-4.20) (2014-10-29 to 2014-12-26) | 9 | +9.3% | +2.7% to +21.0% | 0 | 4 | +5.5% | 8 |
| latest print Q3 2013 (2014-01-10 to 2014-02-14) | 6 | +8.2% | +0.9% to +9.8% | 0 | 0 | +13.2% | 5 |
| latest print Q4 2013 (2014-02-21 to 2014-04-25) | 10 | +7.0% | -2.8% to +12.4% | 0 | 0 | +5.3% | 0 |
| latest print Q1 2014 (2014-04-29 to 2014-07-25) | 13 | +11.2% | +7.8% to +14.0% | 0 | 3 | +4.1% | 3 |
| latest print Q2 2014 (2014-07-30 to 2014-10-24) | 13 | +9.9% | +1.9% to +14.5% | 0 | 0 | +0.7% | 12 |
| latest print Q3 2014 (2014-10-29 to 2014-12-26) | 9 | +9.3% | +2.7% to +21.0% | 0 | 4 | +5.5% | 8 |
3y (51 dates with one): 0 of 51 cleared, 0 beat SPY; range +14.3% to +35.6%
1y range -6.7 14.4 excess 2y -16.8 4.2
drawdown -18.0 -16.2

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2015-01-02 to 2015-04-24) | 14 | +13.0% | +10.9% to +20.0% | 0 | 5 | +5.1% | 5 |
| class RICH, legacy tier ACCUMULATE (2015-02-13 to 2015-12-31) | 13 | +14.1% | +11.2% to +19.9% | 0 | 0 | +4.9% | 13 |
| class FAIR, legacy tier BUY (2015-04-10 to 2015-09-04) | 2 | +27.4% | +10.6% to +27.4% | 0 | 0 | +16.6% | 2 |
| class RICH, legacy tier BUY (2015-04-29 to 2015-12-18) | 23 | +18.7% | +12.0% to +23.2% | 0 | 1 | +8.4% | 22 |
| class RICH, legacy tier WATCHLIST (2015-11-03 to 2015-11-03) | 1 | +11.8% | +11.8% to +11.8% | 0 | 0 | +5.4% | 1 |
| FY14E $4.18 (the Q3 2014 release's $4.16-4.20) (2015-01-02 to 2015-02-20) | 8 | +15.3% | +11.6% to +20.0% | 0 | 5 | +10.5% | 7 |
| FY15E $4.60 (the Q4 2014 release's $4.50-4.70) (2015-02-25 to 2015-04-24) | 9 | +11.1% | +10.6% to +13.0% | 0 | 0 | +3.3% | 1 |
| FY15E $4.525 (the Q1 2015 release's $4.45-4.60) (2015-04-29 to 2015-07-24) | 13 | +17.3% | +12.0% to +23.1% | 0 | 1 | +5.5% | 12 |
| FY15E $4.525 (the Q2 2015 release's $4.45-4.60) (2015-07-29 to 2015-10-30) | 14 | +17.9% | +11.2% to +27.4% | 0 | 0 | +9.5% | 14 |
| FY15E $4.40 (the Q3 2015 release's $4.35-4.45) (2015-11-03 to 2015-12-31) | 9 | +17.5% | +11.8% to +23.2% | 0 | 0 | +9.0% | 9 |
| latest print Q3 2014 (2015-01-02 to 2015-02-20) | 8 | +15.3% | +11.6% to +20.0% | 0 | 5 | +10.5% | 7 |
| latest print Q4 2014 (2015-02-25 to 2015-04-24) | 9 | +11.1% | +10.6% to +13.0% | 0 | 0 | +3.3% | 1 |
| latest print Q1 2015 (2015-04-29 to 2015-07-24) | 13 | +17.3% | +12.0% to +23.1% | 0 | 1 | +5.5% | 12 |
| latest print Q2 2015 (2015-07-29 to 2015-10-30) | 14 | +17.9% | +11.2% to +27.4% | 0 | 0 | +9.5% | 14 |
| latest print Q3 2015 (2015-11-03 to 2015-12-31) | 9 | +17.5% | +11.8% to +23.2% | 0 | 0 | +9.0% | 9 |
3y (53 dates with one): 0 of 53 cleared, 5 beat SPY; range +16.8% to +46.5%
1y range -9.2 17.7 excess 2y -18.8 4.8
drawdown -18.0 -12.4

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2016-01-08 to 2016-11-02) | 11 | +27.9% | +22.4% to +40.8% | 3 | 1 | +21.7% | 8 |
| class FAIR, legacy tier BUY (2016-01-15 to 2016-03-11) | 3 | +29.3% | +23.0% to +37.1% | 1 | 0 | +23.5% | 1 |
| class CHEAP, legacy tier BUY (2016-02-24 to 2016-02-24) | 1 | +31.0% | +31.0% to +31.0% | 0 | 0 | +28.4% | 0 |
| class RICH, legacy tier ACCUMULATE (2016-04-15 to 2016-12-30) | 23 | +29.2% | +20.6% to +42.2% | 5 | 6 | +16.0% | 16 |
| class RICH, legacy tier WATCHLIST (2016-06-10 to 2016-12-23) | 14 | +23.9% | +20.0% to +36.5% | 2 | 3 | +13.6% | 9 |
| FY15E $4.40 (the Q3 2015 release's $4.35-4.45) (2016-01-08 to 2016-02-19) | 7 | +30.2% | +24.7% to +37.1% | 3 | 0 | +23.1% | 4 |
| FY16E $4.45 (the Q4 2015 release's $4.35-4.55) (2016-02-24 to 2016-04-29) | 10 | +29.3% | +22.4% to +31.0% | 0 | 0 | +19.3% | 8 |
| FY16E $4.45 (the Q1 2016 release's $4.35-4.55) (2016-05-04 to 2016-07-29) | 13 | +23.4% | +20.0% to +29.4% | 0 | 0 | +14.3% | 13 |
| FY16E $4.425 (the Q2 2016 release's $4.35-4.50) (2016-08-03 to 2016-10-28) | 13 | +30.7% | +22.4% to +36.5% | 3 | 1 | +16.7% | 9 |
| FY16E $4.40 (the Q3 2016 release's $4.35-4.45) (2016-11-02 to 2016-12-30) | 9 | +34.1% | +23.9% to +42.2% | 5 | 9 | +23.1% | 0 |
| latest print Q3 2015 (2016-01-08 to 2016-02-19) | 7 | +30.2% | +24.7% to +37.1% | 3 | 0 | +23.1% | 4 |
| latest print Q4 2015 (2016-02-24 to 2016-04-29) | 10 | +29.3% | +22.4% to +31.0% | 0 | 0 | +19.3% | 8 |
| latest print Q1 2016 (2016-05-04 to 2016-07-29) | 13 | +23.4% | +20.0% to +29.4% | 0 | 0 | +14.3% | 13 |
| latest print Q2 2016 (2016-08-03 to 2016-10-28) | 13 | +30.7% | +22.4% to +36.5% | 3 | 1 | +16.7% | 9 |
| latest print Q3 2016 (2016-11-02 to 2016-12-30) | 9 | +34.1% | +23.9% to +42.2% | 5 | 9 | +23.1% | 0 |
3y (52 dates with one): 48 of 52 cleared, 52 beat SPY; range +47.1% to +75.0%
1y range 6.9 24.3 excess 2y -22.4 12.9
drawdown -14.1 -9.0

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2017-01-06 to 2017-11-10) | 30 | +50.1% | +26.0% to +61.6% | 27 | 30 | +26.2% | 0 |
| class RICH, legacy tier ACCUMULATE (2017-01-20 to 2017-05-03) | 11 | +42.7% | +33.2% to +51.4% | 11 | 11 | +21.9% | 0 |
| class RICH, legacy tier AVOID (2017-06-02 to 2017-12-29) | 11 | +45.4% | +39.5% to +51.0% | 11 | 11 | +34.9% | 0 |
| FY16E $4.40 (the Q3 2016 release's $4.35-4.45) (2017-01-06 to 2017-02-17) | 7 | +33.2% | +26.0% to +34.5% | 4 | 7 | +21.1% | 0 |
| FY17E $4.80 (the Q4 2016 release's $4.70-4.90) (2017-02-22 to 2017-04-28) | 10 | +43.5% | +38.3% to +51.4% | 10 | 10 | +21.1% | 0 |
| FY17E $4.80 (the Q1 2017 release's $4.70-4.90) (2017-05-03 to 2017-07-28) | 13 | +50.3% | +39.5% to +53.9% | 13 | 13 | +23.1% | 0 |
| FY17E $4.80 (the Q2 2017 release's $4.70-4.90) (2017-08-02 to 2017-09-01) | 5 | +57.8% | +53.0% to +61.6% | 5 | 5 | +30.0% | 0 |
| FY17E $4.80 (the 8-K of 2017-09-05's $4.70-4.90) (2017-09-08 to 2017-10-27) | 8 | +51.9% | +47.8% to +60.2% | 8 | 8 | +33.5% | 0 |
| FY17E $4.70 (the Q3 2017 release's $4.65-4.75) (2017-11-01 to 2017-12-29) | 9 | +45.4% | +39.8% to +48.8% | 9 | 9 | +36.8% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-02-17) | 7 | +33.2% | +26.0% to +34.5% | 4 | 7 | +21.1% | 0 |
| latest print Q4 2016 (2017-02-22 to 2017-04-28) | 10 | +43.5% | +38.3% to +51.4% | 10 | 10 | +21.1% | 0 |
| latest print Q1 2017 (2017-05-03 to 2017-07-28) | 13 | +50.3% | +39.5% to +53.9% | 13 | 13 | +23.1% | 0 |
| latest print Q2 2017 (2017-08-02 to 2017-10-27) | 13 | +54.4% | +47.8% to +61.6% | 13 | 13 | +32.0% | 0 |
| latest print Q3 2017 (2017-11-01 to 2017-12-29) | 9 | +45.4% | +39.8% to +48.8% | 9 | 9 | +36.8% | 0 |
3y (52 dates with one): 42 of 52 cleared, 52 beat SPY; range +27.7% to +73.3%
1y range 3.3 23.5 excess 2y 9.1 38.3
drawdown -14.1 -14.1

# ECL 2018-2021 (hindsight)

The 209 weekly dates from 2018-01-05 to 2021-12-31, under the same warning: **labels and hypotheses**, never inputs. Scored only after the build,
validation outputs, checks, README part and firewall result were committed and pushed (0b1d9cb78e to ffcd7fb0ee), on 2026-12-23. Every date has
its 1-, 2- and 3-year horizons. Tables: `findings_tables.py 2018,2019,2020,2021`.

## What stands out

- **150 of 209 calls held:** RICH 150 of 208, the one CHEAP missed. In 2008-2009 it was 88 of 105, in 2010-2013 173 of 209 and in 2014-2017 105 of 208.
- **One long RICH call, wrong first and right later.** The stock is RICH on every date but one, so the split is by time. Up to 2019-02-15 1 of 59 dates held:
  -2.6% to +62.8% over two years, median +39.2%. From 2019-02-20 all 149 held: median -13.2%, every one behind SPY by 15 to 70 points. With the 62 RICH
  dates from October 2016, none of which held, the call was early by about 28 months.
- **The level of the multiple sorted this range.** Under 30x the year's EPS 11 of 63 RICH dates held (median +38.3%), at 30x to 35.5x 60 of 66 (+12.2%), above that all 79.
  By the stock's own percentile 6 of 40 held at the 90th or below and 144 of 168 above it. In 2014-2017 the percentile did not sort the dates.
- **Last year's EPS did no harm.** With the 2020 range withdrawn and none for 2021, the P/E sits on 2019's and then 2020's EPS, up to 59x. All 88 dates from 2020-04-29
  returned -32.5% to -8.6% over two years.
- **The one CHEAP date (2020-03-20, $141.88) returned +23.4%** over two years, short of the +32.2% hurdle and 76 points behind SPY, which had fallen further. Its
  average price in months 12 to 24 was 51% higher: the miss is in the end point and the benchmark.
- **The split-off left no visible mark:** the calls before and after June 2020 are the same, and no reading of the recasts moves a class (`sens_ecl_2018.py`).
- **The legacy tiers separated what the class did not:** AVOID held on 145 of 170 dates (median -10.8%), WATCHLIST, ACCUMULATE and BUY on 5 of 38
  RICH dates (+25% to +41% by tier median).

**Earlier ideas, checked here.** "A RICH that rests on growth near a cyclical low is a relative-value note" (from 2014-2017) fails: the low-growth dates of 2020 (from the Q2 print)
were the best RICH calls. "Act on RICH only above the 60th percentile" cannot be tested: 5 dates lie at or below it, 1 held.

**A testable use for the live model** (a hypothesis from one ticker, with overlapping windows, so far fewer than 209 independent observations): give a RICH
more weight when the legacy tier says AVOID and the multiple is above the 90th percentile of its own range, and none for timing. Test both on other tickers before relying on either.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-14) | 20 | +39.8% | +18.9% to +60.4% | 15 | 17 | +27.0% | 1 |
| class RICH, legacy tier WATCHLIST (2018-02-09 to 2018-12-28) | 20 | +39.2% | +26.3% to +62.8% | 17 | 18 | +32.0% | 0 |
| class RICH, legacy tier BUY (2018-02-21 to 2018-03-23) | 3 | +52.3% | -2.6% to +62.5% | 2 | 3 | +47.0% | 0 |
| class RICH, legacy tier ACCUMULATE (2018-03-09 to 2018-07-27) | 9 | +42.0% | +15.2% to +53.0% | 6 | 9 | +37.5% | 0 |
| FY17E $4.70 (the Q3 2017 release's $4.65-4.75) (2018-01-05 to 2018-01-19) | 3 | +40.6% | +39.8% to +42.5% | 3 | 3 | +35.2% | 0 |
| FY17E $4.69 (the 8-K of 2018-01-23's $4.68-4.70) (2018-01-26 to 2018-02-16) | 4 | +60.4% | +45.7% to +62.8% | 4 | 4 | +44.8% | 0 |
| FY18E $5.35 (the Q4 2017 release's $5.25-5.45) (2018-02-21 to 2018-04-27) | 10 | +26.3% | -2.6% to +62.5% | 3 | 10 | +39.6% | 0 |
| FY18E $5.40 (the Q1 2018 release's $5.30-5.50) (2018-05-02 to 2018-07-27) | 13 | +42.5% | +34.2% to +59.9% | 13 | 13 | +33.5% | 0 |
| FY18E $5.40 (the Q2 2018 release's $5.30-5.50) (2018-08-01 to 2018-10-26) | 13 | +35.1% | +26.8% to +41.4% | 9 | 13 | +29.4% | 0 |
| FY18E $5.25 (the Q3 2018 release's $5.20-5.30) (2018-10-31 to 2018-12-28) | 9 | +42.0% | +22.3% to +52.5% | 8 | 4 | +26.9% | 1 |
| latest print Q3 2017 (2018-01-05 to 2018-02-16) | 7 | +45.7% | +39.8% to +62.8% | 7 | 7 | +35.9% | 0 |
| latest print Q4 2017 (2018-02-21 to 2018-04-27) | 10 | +26.3% | -2.6% to +62.5% | 3 | 10 | +39.6% | 0 |
| latest print Q1 2018 (2018-05-02 to 2018-07-27) | 13 | +42.5% | +34.2% to +59.9% | 13 | 13 | +33.5% | 0 |
| latest print Q2 2018 (2018-08-01 to 2018-10-26) | 13 | +35.1% | +26.8% to +41.4% | 9 | 13 | +29.4% | 0 |
| latest print Q3 2018 (2018-10-31 to 2018-12-28) | 9 | +42.0% | +22.3% to +52.5% | 8 | 4 | +26.9% | 1 |
3y (52 dates with one): 37 of 52 cleared, 13 beat SPY; range +39.3% to +71.9%
1y range 8.1 42.9 excess 2y -5.0 39.7
drawdown -40.5 -14.1

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2019-01-04 to 2019-02-20) | 2 | +48.7% | +28.2% to +48.7% | 1 | 0 | +34.9% | 1 |
| class RICH, legacy tier AVOID (2019-01-11 to 2019-12-27) | 50 | +20.8% | +7.4% to +50.3% | 6 | 0 | +12.5% | 44 |
| FY18E $5.25 (the Q3 2018 release's $5.20-5.30) (2019-01-04 to 2019-02-01) | 5 | +39.7% | +33.5% to +50.3% | 5 | 0 | +29.4% | 0 |
| FY18E $5.25 (the 8-K of 2019-02-04's $5.25) (2019-02-08 to 2019-02-15) | 2 | +38.7% | +36.8% to +38.7% | 2 | 0 | +25.4% | 0 |
| FY19E $5.90 (the Q4 2018 release's $5.80-6.00) (2019-02-20 to 2019-04-26) | 10 | +24.7% | +20.8% to +28.2% | 0 | 0 | +15.2% | 10 |
| FY19E $5.90 (the Q1 2019 release's $5.80-6.00) (2019-05-01 to 2019-07-26) | 13 | +11.7% | +7.4% to +26.3% | 0 | 0 | +6.5% | 13 |
| FY19E $5.90 (the Q2 2019 release's $5.80-6.00) (2019-07-31 to 2019-10-25) | 13 | +11.3% | +7.9% to +17.4% | 0 | 0 | +7.4% | 13 |
| FY19E $5.85 (the Q3 2019 release's $5.80-5.90) (2019-10-30 to 2019-12-27) | 9 | +23.7% | +16.7% to +30.6% | 0 | 0 | +14.2% | 9 |
| latest print Q3 2018 (2019-01-04 to 2019-02-15) | 7 | +38.8% | +33.5% to +50.3% | 7 | 0 | +28.7% | 0 |
| latest print Q4 2018 (2019-02-20 to 2019-04-26) | 10 | +24.7% | +20.8% to +28.2% | 0 | 0 | +15.2% | 10 |
| latest print Q1 2019 (2019-05-01 to 2019-07-26) | 13 | +11.7% | +7.4% to +26.3% | 0 | 0 | +6.5% | 13 |
| latest print Q2 2019 (2019-07-31 to 2019-10-25) | 13 | +11.3% | +7.9% to +17.4% | 0 | 0 | +7.4% | 13 |
| latest print Q3 2019 (2019-10-30 to 2019-12-27) | 9 | +23.7% | +16.7% to +30.6% | 0 | 0 | +14.2% | 9 |
3y (52 dates with one): 2 of 52 cleared, 0 beat SPY; range -24.2% to +63.1%
1y range -17.9 30.4 excess 2y -49.8 -0.3
drawdown -40.5 -40.5

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 48 | -18.5% | -32.5% to +23.4% | 0 | 0 | -0.8% | 48 |
| class RICH, legacy tier WATCHLIST (2020-02-28 to 2020-03-13) | 2 | -0.2% | -9.7% to -0.2% | 0 | 0 | +20.0% | 2 |
| class CHEAP, legacy tier BUY (2020-03-20 to 2020-03-20) | 1 | +23.4% | +23.4% to +23.4% | 0 | 0 | +50.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2020-03-27 to 2020-03-27) | 1 | +15.2% | +15.2% to +15.2% | 0 | 0 | +35.5% | 1 |
| class RICH, legacy tier BUY (2020-04-03 to 2020-04-03) | 1 | +25.1% | +25.1% to +25.1% | 0 | 0 | +44.4% | 1 |
| FY19E $5.85 (the Q3 2019 release's $5.80-5.90) (2020-01-03 to 2020-02-14) | 7 | -0.8% | -9.9% to +23.4% | 0 | 0 | +11.5% | 7 |
| FY20E $6.43 (the Q4 2019 release's $6.33-6.53) (2020-02-19 to 2020-03-13) | 4 | -9.7% | -13.2% to -0.2% | 0 | 0 | +19.3% | 4 |
| FY20E $5.82 (FY19's, a bound or no range) (2020-03-20 to 2020-07-17) | 18 | -14.7% | -24.4% to +25.1% | 0 | 0 | +5.2% | 17 |
| FY20E $5.12 (FY19's, a bound or no range) (2020-07-24 to 2020-12-31) | 24 | -23.4% | -32.5% to -8.6% | 0 | 0 | -7.8% | 24 |
| latest print Q3 2019 (2020-01-03 to 2020-02-14) | 7 | -0.8% | -9.9% to +23.4% | 0 | 0 | +11.5% | 7 |
| latest print Q4 2019 (2020-02-19 to 2020-04-24) | 10 | +1.0% | -13.2% to +25.1% | 0 | 0 | +19.3% | 9 |
| latest print Q1 2020 (2020-04-29 to 2020-07-24) | 13 | -20.1% | -24.4% to -12.3% | 0 | 0 | -0.5% | 13 |
| latest print Q2 2020 (2020-07-29 to 2020-10-23) | 13 | -19.1% | -29.8% to -8.6% | 0 | 0 | -6.3% | 13 |
| latest print Q3 2020 (2020-10-28 to 2020-12-31) | 10 | -30.4% | -32.5% to -12.7% | 0 | 0 | -22.6% | 10 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -23.1% to +16.8%
1y range -5.3 48.5 excess 2y -75.9 -24.9
drawdown -44.3 -33.5

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | -19.5% | -31.8% to -9.2% | 0 | 0 | -26.2% | 52 |
| FY20E $5.12 (FY19's, a bound or no range) (2021-01-08 to 2021-02-12) | 6 | -26.1% | -31.8% to -23.6% | 0 | 0 | -23.9% | 6 |
| FY21E $4.02 (FY20's, a bound or no range) (2021-02-17 to 2021-12-31) | 46 | -18.0% | -26.9% to -9.2% | 0 | 0 | -26.3% | 46 |
| latest print Q3 2020 (2021-01-08 to 2021-02-12) | 6 | -26.1% | -31.8% to -23.6% | 0 | 0 | -23.9% | 6 |
| latest print Q4 2020 (2021-02-17 to 2021-04-23) | 10 | -22.3% | -25.2% to -19.5% | 0 | 0 | -26.0% | 10 |
| latest print Q1 2021 (2021-04-28 to 2021-07-23) | 13 | -15.4% | -22.6% to -9.2% | 0 | 0 | -26.5% | 13 |
| latest print Q2 2021 (2021-07-28 to 2021-10-22) | 13 | -17.6% | -25.9% to -14.3% | 0 | 0 | -26.4% | 13 |
| latest print Q3 2021 (2021-10-27 to 2021-12-31) | 10 | -15.4% | -26.9% to -11.0% | 0 | 0 | -25.8% | 10 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -8.8% to +21.8%
1y range -40.7 4.5 excess 2y -38.8 -14.6
drawdown -44.3 -44.0

# ECL 2022-2026 (hindsight)

The 259 weekly dates from 2022-01-07 to 2026-12-18, under the same warning: **labels and hypotheses**, never inputs. Scored only after the build,
validation outputs, checks, README part and firewall result were committed and pushed (33e44bb9a3 to ed9aff7a9c), on 2026-12-23, with prices to 2026-12-22.
**Only the 155 dates to 2024-12-20 have a two-year horizon** and are scored; 52 more have one year, 26 six months and the last 26 (from 2026-06-26) none.
Tables: `findings_tables.py 2022,2023,2024`.

## What stands out

- **88 of 155 calls held:** CHEAP 11 of 11, FAIR 34 of 44, RICH 43 of 100. In 2008-2009 it was 88 of 105, in 2010-2013 173 of 209, in 2014-2017 105 of 208 and in
  2018-2021 150 of 209.
- **The class ordered the returns:** two-year medians of +75.5% (CHEAP), +56.9% (FAIR) and +28.4% (RICH). Every
  CHEAP and FAIR date cleared the +32.2% hurdle and beat SPY, so a FAIR here was worth buying: its ten misses are all returns of +45% or more.
- **The RICH calls failed at the low and after the recovery began, and held at both ends.** January to 11 February 2022: 6 of 6. Then 0 of 10 to April 2022 (+20% to +44%), and 0 of 39 from
  May 2023 to February 2024 (+35% to +68%), when the P/E sat on 2022's $4.49 because no 2023 range existed and EPS then rose 16% and 28%. From 2024-02-14, on dollar
  ranges for the year, 37 of 45 held (+8% to +40%, median +17%).
- **Last year's EPS did harm this time.** In 2018-2021 it did not; in 2023, a recovery year, it made the stock look dearer than it was. Reading the 2023 growth words as numbers
  moves 21 classes, most of them RICH to FAIR (`sens_ecl_2022.py`). One range, one ticker: a hypothesis, not a rule change.
- **The percentile did not sort the RICH dates:** 20 of 31 held at the 60th to 70th, 19 of 58 at the 70th to 80th, 0 of 7 at the 80th to 90th, 2 of 2 above.
- **Dates on which all eight robustness variants agree were no better:** 6 of 19 held, against 82 of 136 for the rest.
- **The unscored dates so far:** the 48 RICH dates from 2024-12-27 to 2025-12-19 returned -3% to +22% in one year, 12 of them ahead of SPY; the four FAIR dates of April 2025 +12% to +17%,
  none ahead. The nine CHEAP dates of March to June 2026 are up +4% to +26% after six months, the seven RICH ones before them -6% to +8%. None of these is a result yet.

**Earlier ideas, checked here.** "More weight to a RICH when the tier says AVOID and the multiple is above the 90th percentile" (from 2018-2021): only 2 dates qualify, both held, so it stays
untested. AVOID alone held on 43 of 99 dates (145 of 170 before): it does not carry over.

**A testable use for the live model** (a hypothesis from one ticker, with overlapping windows, so far fewer than 155 independent observations): treat a RICH as weak evidence when the
year has no EPS range and last year's EPS was depressed, and read a FAIR as a buy candidate when sales grow at
double-digit rates while margins are still falling on costs (April 2022 to April 2023). Test both on other tickers first.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-04-22) | 15 | +25.7% | -13.2% to +36.9% | 2 | 9 | -0.3% | 6 |
| class RICH, legacy tier WATCHLIST (2022-03-11 to 2022-03-11) | 1 | +43.6% | +43.6% to +43.6% | 1 | 1 | +14.9% | 0 |
| class FAIR, legacy tier WATCHLIST (2022-04-27 to 2022-09-09) | 15 | +45.7% | +32.2% to +59.3% | 15 | 15 | +21.9% | 15 |
| class FAIR, legacy tier ACCUMULATE (2022-06-17 to 2022-12-09) | 11 | +63.8% | +52.1% to +68.8% | 11 | 11 | +35.6% | 8 |
| class CHEAP, legacy tier ACCUMULATE (2022-09-23 to 2022-12-30) | 6 | +73.7% | +64.2% to +80.7% | 6 | 6 | +61.0% | 6 |
| class CHEAP, legacy tier BUY (2022-09-30 to 2022-11-02) | 4 | +81.4% | +76.6% to +86.9% | 4 | 4 | +58.0% | 4 |
| FY21E $4.02 (FY20's, a bound or no range) (2022-01-07 to 2022-01-14) | 2 | -6.0% | -13.2% to -6.0% | 0 | 0 | -19.4% | 2 |
| FY21E $4.68 (the 8-K of 2022-01-20's $4.66-4.70) (2022-01-21 to 2022-02-11) | 4 | +8.9% | +4.6% to +12.2% | 0 | 0 | -5.5% | 4 |
| FY22E $4.69 (FY21's, a bound or no range) (2022-02-16 to 2022-12-30) | 46 | +53.8% | +20.1% to +86.9% | 39 | 46 | +27.1% | 33 |
| latest print Q3 2021 (2022-01-07 to 2022-02-11) | 6 | +8.6% | -13.2% to +12.2% | 0 | 0 | -5.7% | 6 |
| latest print Q4 2021 (2022-02-16 to 2022-04-22) | 10 | +28.7% | +20.1% to +43.6% | 3 | 10 | +6.8% | 0 |
| latest print Q1 2022 (2022-04-27 to 2022-07-22) | 13 | +52.1% | +32.2% to +66.7% | 13 | 13 | +24.7% | 13 |
| latest print Q2 2022 (2022-07-27 to 2022-10-28) | 14 | +63.4% | +38.8% to +86.9% | 14 | 14 | +35.6% | 13 |
| latest print Q3 2022 (2022-11-02 to 2022-12-30) | 9 | +68.7% | +63.8% to +81.4% | 9 | 9 | +54.4% | 7 |
3y (52 dates with one): 38 of 52 cleared, 41 beat SPY; range +3.5% to +100.7%
1y range -34.1 38.2 excess 2y -16.4 25.5
drawdown -42.9 -17.5

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2023-01-06 to 2023-03-17) | 6 | +64.6% | +54.1% to +65.9% | 6 | 6 | +55.7% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2023-02-10 to 2023-02-10) | 1 | +71.5% | +71.5% to +71.5% | 1 | 1 | +63.7% | 1 |
| class FAIR, legacy tier WATCHLIST (2023-02-15 to 2023-10-27) | 12 | +64.2% | +42.6% to +80.8% | 12 | 12 | +48.8% | 7 |
| class RICH, legacy tier AVOID (2023-05-03 to 2023-12-29) | 33 | +50.8% | +35.2% to +67.9% | 33 | 23 | +40.0% | 0 |
| FY22E $4.69 (FY21's, a bound or no range) (2023-01-06 to 2023-02-10) | 6 | +64.6% | +54.1% to +71.5% | 6 | 6 | +55.7% | 5 |
| FY23E $4.49 (FY22's, a bound or no range) (2023-02-15 to 2023-12-29) | 46 | +52.0% | +35.2% to +80.8% | 46 | 36 | +41.8% | 7 |
| latest print Q3 2022 (2023-01-06 to 2023-02-10) | 6 | +64.6% | +54.1% to +71.5% | 6 | 6 | +55.7% | 5 |
| latest print Q4 2022 (2023-02-15 to 2023-04-28) | 11 | +60.4% | +42.6% to +70.9% | 11 | 11 | +47.9% | 6 |
| latest print Q1 2023 (2023-05-03 to 2023-07-28) | 13 | +50.0% | +44.2% to +59.2% | 13 | 13 | +39.9% | 0 |
| latest print Q2 2023 (2023-08-02 to 2023-10-27) | 13 | +58.1% | +43.7% to +80.8% | 13 | 12 | +43.9% | 1 |
| latest print Q3 2023 (2023-11-01 to 2023-12-29) | 9 | +41.2% | +35.2% to +56.3% | 9 | 0 | +35.3% | 0 |
3y (51 dates with one): 47 of 52 cleared, 18 beat SPY; range +43.7% to +110.1%
1y range 21.1 64.9 excess 2y -15.3 22.1
drawdown -17.5 -16.4

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 51 | +21.2% | +8.2% to +45.5% | 9 | 11 | +13.8% | 37 |
| FY23E $4.49 (FY22's, a bound or no range) (2024-01-05 to 2024-02-09) | 6 | +44.6% | +37.4% to +45.5% | 6 | 3 | +32.6% | 0 |
| FY24E $6.30 (the Q4 2023 release's $6.10-6.50) (2024-02-14 to 2024-04-26) | 11 | +25.6% | +14.1% to +40.2% | 3 | 3 | +19.8% | 8 |
| FY24E $6.55 (the Q1 2024 release's $6.40-6.70) (2024-05-01 to 2024-07-26) | 13 | +12.5% | +8.2% to +21.4% | 0 | 0 | +13.7% | 13 |
| FY24E $6.60 (the Q2 2024 release's $6.50-6.70) (2024-07-31 to 2024-10-25) | 13 | +15.4% | +9.4% to +23.4% | 0 | 0 | +8.5% | 13 |
| FY24E $6.65 (the Q3 2024 release's $6.60-6.70) (2024-10-30 to 2024-12-20) | 8 | +27.4% | +22.1% to +29.1% | 0 | 5 | +11.4% | 3 |
| latest print Q3 2023 (2024-01-05 to 2024-02-09) | 6 | +44.6% | +37.4% to +45.5% | 6 | 3 | +32.6% | 0 |
| latest print Q4 2023 (2024-02-14 to 2024-04-26) | 11 | +25.6% | +14.1% to +40.2% | 3 | 3 | +19.8% | 8 |
| latest print Q1 2024 (2024-05-01 to 2024-07-26) | 13 | +12.5% | +8.2% to +21.4% | 0 | 0 | +13.7% | 13 |
| latest print Q2 2024 (2024-07-31 to 2024-10-25) | 13 | +15.4% | +9.4% to +23.4% | 0 | 0 | +8.5% | 13 |
| latest print Q3 2024 (2024-10-30 to 2024-12-20) | 8 | +27.4% | +22.1% to +29.1% | 0 | 5 | +11.4% | 3 |
3y: none yet
1y range 2.8 26.7 excess 2y -34.2 5.1
drawdown -20.3 -16.4

# ECL across 2008-2026 (HINDSIGHT)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py ECL` from the archived models and outcomes; nothing was rebuilt. Labels and
hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 886 scored dates overlap heavily:
they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 313 | 261 (83%) | 59% | +42.7% | +12.4 | 75% |
| FAIR | 55 | 41 (75%) | 50% | +53.8% | +12.2 | 85% |
| RICH | 518 | 302 (58%) | 41% | +22.4% | -6.6 | 36% |
| All | 886 | 604 (68%) |  | +30.1% | +1.6 | 52% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 32.77-50.35 | 47/0/5 | +6.6% | +10.9 | 10 | 45 of 52 |
| 2009 | 29.90-47.05 | 53/0/0 | +38.6% | -3.1 | 31 | 43 of 53 |
| 2010 | 41.79-52.06 | 52/0/0 | +41.0% | +15.8 | 47 | 48 of 52 |
| 2011 | 44.53-57.81 | 52/0/0 | +69.2% | +40.8 | 52 | 52 of 52 |
| 2012 | 58.29-72.72 | 37/2/13 | +67.9% | +26.9 | 52 | 37 of 52 |
| 2013 | 72.81-107.61 | 19/2/32 | +32.8% | -0.7 | 27 | 36 of 53 |
| 2014 | 99.35-118.07 | 26/2/23 | +9.8% | -3.1 | 0 | 28 of 51 |
| 2015 | 101.33-122.10 | 14/2/37 | +15.5% | -5.7 | 0 | 43 of 53 |
| 2016 | 102.13-124.05 | 1/3/48 | +28.3% | -8.9 | 11 | 34 of 52 |
| 2017 | 118.40-135.33 | 0/0/52 | +47.8% | +21.9 | 49 | 0 of 52 |
| 2018 | 127.86-160.49 | 0/0/52 | +39.5% | +17.6 | 40 | 1 of 52 |
| 2019 | 146.67-206.81 | 0/0/52 | +21.5% | -28.6 | 7 | 45 of 52 |
| 2020 | 141.88-229.56 | 1/0/52 | -14.8% | -44.1 | 0 | 52 of 53 |
| 2021 | 204.51-235.67 | 0/0/52 | -19.6% | -20.3 | 0 | 52 of 52 |
| 2022 | 137.23-229.87 | 10/26/16 | +51.0% | +11.9 | 39 | 39 of 52 |
| 2023 | 146.02-198.35 | 1/18/33 | +53.7% | +7.7 | 52 | 12 of 52 |
| 2024 | 195.25-261.46 | 0/0/51 | +21.2% | -15.7 | 9 | 37 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 368 | +40.8% | +8.6 | 70% |
| tier ACCUMULATE | 108 | +28.9% | +0.3 | 50% |
| tier WATCHLIST | 117 | +41.0% | +11.9 | 71% |
| tier AVOID | 293 | +14.1% | -18.8 | 24% |
| price below the EPP floor | 165 | +45.0% | +15.7 | 77% |
| price above the EPP floor | 721 | +24.7% | -1.3 | 47% |
| CHEAP on the highest EPS of the history | 302 | +42.0% | +12.1 | 74% |
| CHEAP on a lower EPS | 11 | +75.5% | +16.4 | 100% |
| label holds in every robustness variant | 565 | +31.0% | +2.7 | 52% |
| label changes in some variant | 321 | +28.3% | +0.9 | 53% |

- **Every label beat its base rate.** CHEAP was right on 83% of its dates against 59% for calling every date CHEAP, FAIR on 75% against 50%, RICH on
  58% against 41%.
- **The CHEAP evidence is mostly one recovery.** 300 of the 313 scored CHEAP dates fall in 2008-2015. Of the other 13, 11 held.
- **RICH failed for two years in a row:** it held on 1 of 104 dates in 2017 and 2018. It then held on 149 of 156 from 2019 to 2021.
- **The EPP gap (Spearman -0.52), Ratio B (-0.51) and the P/E percentile (-0.47) ranked the returns, with the adjusted gap (+0.38) and the entry price
  (-0.36) behind them.** The percentile is right inside all seventeen years. The proxy composite (-0.23) has the wrong sign and is wrong inside
  twelve. Read the year counts with care: the end prices of one year's dates overlap, so a lower entry price raises the return by arithmetic. The
  figure across all dates is the harder test.
- **The tiers rank at the ends:** BUY beat SPY on 70% of its dates (median +40.8%), AVOID on 24% (median +14.1%). WATCHLIST (71%) did as well as BUY.
- **Below the EPP floor 127 of 165 dates beat SPY, above it 338 of 721.** All 165 lie in 2008-2012, and in 2009 only 18 of 47 beat SPY.
- **The kind** is DURABLE throughout.
- **Not scored yet:** 48 RICH dates from late December 2024 returned a median of +5.5% in one year and 12 beat SPY.
- **Hypotheses, to test elsewhere and never to fold into ECL's method:** (1) the method suits a company with steady EPS growth and few one-off years,
  because last year's EPS is then a fair anchor; (2) RICH near the median multiple is weak evidence, RICH far above it is not.
