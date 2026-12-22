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
