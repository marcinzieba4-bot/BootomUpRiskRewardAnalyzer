# DHR retrospective findings (hindsight)

Patterns seen in `outcome.json` for the DHR weekly dates: 105 from 2008-01-04 to 2009-12-31, all Danaher Corporation (NYSE: DHR).
They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (2fd2f464d8, 17b99b58fc,
f7a1c5cedf, 8c3a195556), on 2026-12-21/22. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json`
(`profile_drift`: today DURABLE, risk 1, "Danaher: life-science tools compounder") was first seen there, after every model had been
built, validated and committed. Every date has its 6-month, 1-, 2- and 3-year horizons. The 15%/yr hurdle is +32.2% over two years.
"Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should miss the hurdle and lag it, FAIR
sits between. Tables: `python3 retro/generators/dhr/findings_tables.py 2008,2009`.
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2008-01-04 to 2008-01-04) | 1 | -11.0% | -11.0% to -11.0% | 0 | 1 | -26.8% | 1 |
| class CHEAP, legacy tier BUY (2008-01-11 to 2008-12-26) | 51 | +2.6% | -11.4% to +81.3% | 12 | 51 | -9.1% | 51 |
| FY07E $3.44 (FY06's, GAAP; no guide) (2008-01-04 to 2008-01-18) | 3 | -2.1% | -11.0% to -0.7% | 0 | 3 | -21.7% | 3 |
| FY08E $3.83 (FY07's, adjusted; no guide) (2008-01-25 to 2008-12-26) | 49 | +3.3% | -11.4% to +81.3% | 12 | 49 | -9.1% | 49 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | -2.1% | -11.0% to -0.7% | 0 | 3 | -21.7% | 3 |
| latest print Q4 2007 (2008-01-25 to 2008-04-11) | 12 | +1.8% | -5.0% to +8.2% | 0 | 12 | -12.8% | 12 |
| latest print Q1 2008 (2008-04-18 to 2008-07-11) | 13 | +2.1% | -4.6% to +10.5% | 0 | 13 | -9.5% | 13 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | -4.4% | -11.4% to +48.7% | 1 | 13 | -8.2% | 13 |
| latest print Q3 2008 (2008-10-17 to 2008-12-26) | 11 | +62.1% | +46.9% to +81.3% | 11 | 11 | +44.6% | 11 |
3y (52 dates with one): 12 of 52 cleared, 52 beat SPY; range -1.0% to +90.2%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 46 | +69.9% | +23.8% to +106.5% | 39 | 46 | +49.3% | 46 |
| class FAIR, legacy tier BUY (2009-09-04 to 2009-10-02) | 2 | +31.4% | +30.1% to +31.4% | 0 | 2 | +49.0% | 1 |
| class RICH, legacy tier BUY (2009-09-11 to 2009-10-16) | 5 | +29.6% | +25.1% to +35.3% | 1 | 5 | +42.2% | 0 |
| FY08E $3.83 (FY07's, adjusted; no guide) (2009-01-02 to 2009-01-23) | 4 | +75.4% | +63.7% to +80.9% | 4 | 4 | +50.1% | 4 |
| FY09E $4.23 (FY08's, adjusted; no guide) (2009-01-27 to 2009-12-31) | 49 | +63.5% | +23.8% to +106.5% | 36 | 49 | +46.7% | 43 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +75.4% | +63.7% to +80.9% | 4 | 4 | +50.1% | 4 |
| latest print Q4 2008 (2009-01-27 to 2009-04-17) | 12 | +90.5% | +63.4% to +106.5% | 12 | 12 | +57.7% | 12 |
| latest print Q1 2009 (2009-04-24 to 2009-07-17) | 13 | +77.2% | +63.5% to +87.3% | 13 | 13 | +49.1% | 13 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +32.1% | +25.1% to +65.7% | 6 | 13 | +49.0% | 7 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +31.6% | +23.8% to +49.6% | 5 | 11 | +35.0% | 11 |
3y (53 dates with one): 43 of 53 cleared, 53 beat SPY; range +44.3% to +112.7%

## What the labels suggest (hypotheses only)

- **The calls held on 99 of 105 dates:** CHEAP on 97 of 97, FAIR on 2 of 3, RICH on none of 5. Every date beat SPY over two years
  (+1.8 to +36.4 points in 2008, +4.4 to +34.9 in 2009) and over three, so the CHEAP calls held on the benchmark leg even where the
  return missed the hurdle (39 of 51 CHEAP dates of 2008, 2008-01-11 to 2008-10-03, returned -11% to +30% over two years).
- **The five RICH dates of September-October 2009** (BASE on Q2 2009's -15% core growth, the only forward input with no guide filed)
  returned +25% to +35% over two years and beat SPY on all five: the call failed on both legs. They rest on the fallback that reads the
  latest quarter's core growth as the next two years' revenue growth, at the trough of the cycle; the model was CHEAP again from the Q3
  2009 print. This is the one place the classes and the labels part.
- **The best entries were the Q3 2008 to Q1 2009 prints' dates** (2008-10-17 to 2009-07-17, 11.7-15.5x the last full year's adjusted EPS,
  the 0th-7th percentile of the window): +47% to +107% over two years, every one clearing the hurdle.
- **The adjusted EPS anchor did not decide much:** GAAP throughout moves 8 classes (README, "DHR"), all in July-October 2009, where the
  labels are all positive; the calls at both anchors are CHEAP or near it in 2008.
- **Scenario landing:** BASE 86, BEAR 10 (late January to March 2008, after the fall in 2008-2009), BULL 9.
- **The kind:** CYCLICAL then, on the 10-Ks' own risk factor; DURABLE at risk 1 in today's profile (a life-science tools company after the
  2016 and 2023 separations). The label never changed a class.

# DHR 2010-2013 (HINDSIGHT: labels, never inputs)

Written after the 209 models, validation outputs, README section ("DHR 2010-2013") and firewall result were committed and pushed, from
the outcome.json files (`retro/generators/dhr/findings_tables_1013.py 2010,2011,2012,2013`), without reading this file's 2008-2009
sections. These are hypotheses about the method on one stock, not rules: nothing here may feed a fact sheet, a builder, a parameter or
another ticker. Prices are as Yahoo's split- and distribution-adjusted series makes them; the benchmark is SPY.

**Summary.** Every one of the 209 dates had a positive 2-year total return (+9.4% to +67.7%) and 135 landed at the BULL scenario, 74 at
BASE. By class:

| Class | Dates | Median 2-yr total return | Cleared 15%/yr hurdle | Beat SPY over 2 years | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 124 | +42.3% | 109 | 85 | +31.9% | 110 |
| FAIR | 30 | +32.3% | 15 | 23 | +24.7% | 29 |
| RICH | 55 | +29.1% | 17 | 48 | +19.9% | 7 |

The ordering CHEAP > FAIR > RICH holds on the median 2-year return and the average-price measure; RICH dates still beat SPY on 48 of 55,
so on this stock in these years RICH meant "lower expected return than CHEAP", not "loss".

Observations (hypotheses):
- **The 2010 RICH calls** (26 dates, on FY09's adjusted EPS against a rising price and BASE on +12.5% to +14% core growth) were followed
  by +16% to +49% over two years; most cleared the hurdle in early 2010 but none of the 14 RICH/AVOID dates of April-December 2010 did.
  The anchor (last year's EPS with no filed guide) lagged a recovery year.
- **The recast vintage's GAAP $2.58 with the Apex gain** (41 dates, all CHEAP): the dates from the Q2 2011 print on returned +32% to
  +68%; the 13 dates of April-July 2011 (latest print Q1 2011) returned only +9% to +30% and beat SPY on none. The sensitivity run had
  this call at 27 classes; the outcomes split inside it by the August 2011 drawdown, not by the anchor.
- **The FY2012 GAAP ranges** (52 dates, all CHEAP) were followed by +29% to +59% and cleared the hurdle on 50 of 52.
- **The FY2013 adjusted range** turned RICH from 2013-07-12 (26 dates, BASE on +1% to +3% core growth): +20% to +37% followed, clearing
  the hurdle on 5 and beating SPY on 25; the CHEAP dates of the first half of 2013 returned +35% to +48%.
- 3-year returns: cleared on 173 of 209 dates (2010 47, 2011 32, 2012 51, 2013 43); the worst 2-year drawdown inside any window was -27.5%
  (2011).
- Today's profile calls Danaher DURABLE (a life-science tools compounder); the dated filings of 2010-2013 call it CYCLICAL. The drift is
  recorded, not used.

## Tables
### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2010-01-08 to 2010-01-15) | 2 | +32.9% | +26.2% to +32.9% | 1 | 2 | +28.5% | 1 |
| class CHEAP, legacy tier BUY (2010-01-22 to 2010-01-22) | 1 | +40.3% | +40.3% to +40.3% | 1 | 1 | +33.6% | 1 |
| class RICH, legacy tier ACCUMULATE (2010-01-29 to 2010-02-26) | 4 | +47.0% | +43.8% to +49.4% | 4 | 4 | +37.8% | 0 |
| class RICH, legacy tier WATCHLIST (2010-02-19 to 2010-04-16) | 8 | +38.6% | +35.8% to +44.0% | 8 | 8 | +28.5% | 0 |
| class RICH, legacy tier AVOID (2010-04-23 to 2010-12-31) | 14 | +20.2% | +16.4% to +29.1% | 0 | 8 | +17.8% | 6 |
| class FAIR, legacy tier WATCHLIST (2010-05-07 to 2010-10-01) | 13 | +34.8% | +27.9% to +39.7% | 9 | 13 | +27.0% | 13 |
| class FAIR, legacy tier ACCUMULATE (2010-07-02 to 2010-07-16) | 2 | +44.2% | +34.9% to +44.2% | 2 | 2 | +36.9% | 2 |
| class CHEAP, legacy tier WATCHLIST (2010-07-23 to 2010-07-30) | 2 | +38.0% | +33.9% to +38.0% | 2 | 2 | +30.0% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2010-08-13 to 2010-08-27) | 3 | +46.2% | +45.8% to +48.5% | 3 | 3 | +36.9% | 3 |
| class FAIR, legacy tier AVOID (2010-09-24 to 2010-10-15) | 3 | +34.7% | +33.2% to +37.8% | 3 | 3 | +23.8% | 3 |
| FY09E $4.23 (FY08's, adjusted; no guide) (2010-01-08 to 2010-01-22) | 3 | +32.9% | +26.2% to +40.3% | 2 | 3 | +28.5% | 2 |
| FY10E $3.53 (FY09's, adjusted; no guide) (2010-01-29 to 2010-06-11) | 20 | +37.8% | +23.9% to +49.4% | 15 | 20 | +26.7% | 5 |
| FY10E $1.765 (FY09's, adjusted; no guide) (2010-06-18 to 2010-12-31) | 29 | +33.9% | +16.4% to +48.5% | 16 | 23 | +24.7% | 24 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +32.9% | +26.2% to +40.3% | 2 | 3 | +28.5% | 2 |
| latest print Q4 2009 (2010-01-29 to 2010-04-16) | 12 | +43.1% | +35.8% to +49.4% | 12 | 12 | +29.6% | 0 |
| latest print Q1 2010 (2010-04-23 to 2010-07-16) | 13 | +29.7% | +23.9% to +44.2% | 6 | 13 | +25.2% | 10 |
| latest print Q2 2010 (2010-07-23 to 2010-10-15) | 13 | +37.1% | +33.2% to +48.5% | 13 | 13 | +28.0% | 13 |
| latest print Q3 2010 (2010-10-22 to 2010-12-31) | 11 | +19.8% | +16.4% to +22.8% | 0 | 5 | +17.8% | 6 |
3y (52 dates with one): 47 of 52 cleared, 48 beat SPY; range +39.0% to +83.4%
1y range -0.7 50.6 excess 2y -4.0 19.7
drawdown -27.5 -27.5

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-01-21) | 3 | +26.8% | +24.3% to +31.1% | 0 | 3 | +13.7% | 0 |
| class CHEAP, legacy tier BUY (2011-01-28 to 2011-12-30) | 29 | +53.7% | +20.5% to +67.7% | 25 | 25 | +34.0% | 25 |
| class CHEAP, legacy tier ACCUMULATE (2011-02-04 to 2011-07-15) | 10 | +17.6% | +9.4% to +30.4% | 0 | 1 | +4.3% | 1 |
| class FAIR, legacy tier WATCHLIST (2011-02-11 to 2011-04-15) | 8 | +18.3% | +14.0% to +21.8% | 0 | 2 | +6.0% | 8 |
| class FAIR, legacy tier ACCUMULATE (2011-02-25 to 2011-03-18) | 2 | +23.0% | +18.9% to +23.0% | 0 | 1 | +8.9% | 2 |
| FY10E $1.765 (FY09's, adjusted; no guide) (2011-01-07 to 2011-01-21) | 3 | +26.8% | +24.3% to +31.1% | 0 | 3 | +13.7% | 0 |
| FY11E $2.31 (FY10's, adjusted; no guide) (2011-01-28 to 2011-04-15) | 12 | +19.5% | +14.0% to +32.2% | 1 | 5 | +7.2% | 12 |
| FY11E $2.58 (FY10's, GAAP; no guide) (2011-04-21 to 2011-12-30) | 37 | +51.1% | +9.4% to +67.7% | 24 | 24 | +31.6% | 24 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +26.8% | +24.3% to +31.1% | 0 | 3 | +13.7% | 0 |
| latest print Q4 2010 (2011-01-28 to 2011-04-15) | 12 | +19.5% | +14.0% to +32.2% | 1 | 5 | +7.2% | 12 |
| latest print Q1 2011 (2011-04-21 to 2011-07-15) | 13 | +18.5% | +9.4% to +30.4% | 0 | 0 | +5.3% | 0 |
| latest print Q2 2011 (2011-07-22 to 2011-10-14) | 13 | +53.7% | +32.3% to +65.8% | 13 | 13 | +39.2% | 13 |
| latest print Q3 2011 (2011-10-21 to 2011-12-30) | 11 | +58.0% | +42.3% to +67.7% | 11 | 11 | +35.1% | 11 |
3y (52 dates with one): 32 of 52 cleared, 19 beat SPY; range +33.5% to +89.3%
1y range -5.6 33.8 excess 2y -13.7 13.1
drawdown -27.5 -11.7

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 51 | +45.5% | +29.2% to +59.4% | 50 | 30 | +37.5% | 50 |
| class CHEAP, legacy tier ACCUMULATE (2012-01-27 to 2012-01-27) | 1 | +42.2% | +42.2% to +42.2% | 1 | 1 | +28.2% | 1 |
| FY11E $2.58 (FY10's, GAAP; no guide) (2012-01-06 to 2012-01-27) | 4 | +52.1% | +42.2% to +57.4% | 4 | 4 | +31.5% | 4 |
| FY12E $3.275 (Q4 2011 GAAP range) (2012-02-01 to 2012-04-13) | 11 | +40.8% | +32.4% to +46.2% | 11 | 7 | +27.7% | 11 |
| FY12E $3.300 (Q1 2012 GAAP range) (2012-04-20 to 2012-07-13) | 13 | +52.7% | +34.1% to +58.0% | 13 | 7 | +40.0% | 13 |
| FY12E $3.225 (Q2 2012 GAAP range) (2012-07-20 to 2012-10-12) | 13 | +40.7% | +29.2% to +47.6% | 12 | 2 | +38.2% | 12 |
| FY12E $3.165 (Q3 2012 GAAP range) (2012-10-19 to 2012-12-28) | 11 | +55.6% | +41.0% to +59.4% | 11 | 11 | +42.8% | 11 |
| latest print Q3 2011 (2012-01-06 to 2012-01-27) | 4 | +52.1% | +42.2% to +57.4% | 4 | 4 | +31.5% | 4 |
| latest print Q4 2011 (2012-02-01 to 2012-04-13) | 11 | +40.8% | +32.4% to +46.2% | 11 | 7 | +27.7% | 11 |
| latest print Q1 2012 (2012-04-20 to 2012-07-13) | 13 | +52.7% | +34.1% to +58.0% | 13 | 7 | +40.0% | 13 |
| latest print Q2 2012 (2012-07-20 to 2012-10-12) | 13 | +40.7% | +29.2% to +47.6% | 12 | 2 | +38.2% | 12 |
| latest print Q3 2012 (2012-10-19 to 2012-12-28) | 11 | +55.6% | +41.0% to +59.4% | 11 | 11 | +42.8% | 11 |
3y (52 dates with one): 51 of 52 cleared, 43 beat SPY; range +50.9% to +85.7%
1y range 9.8 43.6 excess 2y -9.1 9.6
drawdown -11.7 -9.5

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-07-05) | 27 | +39.3% | +35.5% to +48.4% | 27 | 22 | +29.7% | 27 |
| class RICH, legacy tier ACCUMULATE (2013-07-12 to 2013-10-11) | 14 | +30.2% | +23.1% to +37.3% | 5 | 13 | +23.8% | 1 |
| class RICH, legacy tier WATCHLIST (2013-10-18 to 2013-12-13) | 9 | +29.6% | +24.7% to +31.5% | 0 | 9 | +16.5% | 0 |
| class RICH, legacy tier AVOID (2013-12-20 to 2013-12-31) | 3 | +22.1% | +20.5% to +22.4% | 0 | 3 | +14.0% | 0 |
| FY12E $3.165 (Q3 2012 GAAP range) (2013-01-04 to 2013-01-25) | 4 | +43.9% | +37.2% to +48.4% | 4 | 2 | +29.7% | 4 |
| FY13E $3.395 (Q4 2012 adjusted range) (2013-01-30 to 2013-04-12) | 11 | +40.0% | +36.8% to +43.5% | 11 | 8 | +28.1% | 11 |
| FY13E $3.395 (Q1 2013 adjusted range) (2013-04-19 to 2013-07-12) | 13 | +37.6% | +28.1% to +43.5% | 12 | 12 | +30.8% | 13 |
| FY13E $3.395 (Q2 2013 adjusted range) (2013-07-19 to 2013-10-11) | 13 | +30.2% | +23.1% to +37.3% | 5 | 13 | +23.8% | 0 |
| FY13E $3.395 (Q3 2013 adjusted range) (2013-10-18 to 2013-12-31) | 12 | +29.6% | +20.5% to +31.5% | 0 | 12 | +16.4% | 0 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +43.9% | +37.2% to +48.4% | 4 | 2 | +29.7% | 4 |
| latest print Q4 2012 (2013-01-30 to 2013-04-12) | 11 | +40.0% | +36.8% to +43.5% | 11 | 8 | +28.1% | 11 |
| latest print Q1 2013 (2013-04-19 to 2013-07-12) | 13 | +37.6% | +28.1% to +43.5% | 12 | 12 | +30.8% | 13 |
| latest print Q2 2013 (2013-07-19 to 2013-10-11) | 13 | +30.2% | +23.1% to +37.3% | 5 | 13 | +23.8% | 0 |
| latest print Q3 2013 (2013-10-18 to 2013-12-31) | 12 | +29.6% | +20.5% to +31.5% | 0 | 12 | +16.4% | 0 |
3y (53 dates with one): 43 of 53 cleared, 53 beat SPY; range +39.4% to +122.8%
1y range 4.0 32.0 excess 2y -3.5 11.4
drawdown -11.1 -11.1

# DHR 2014-2017 (HINDSIGHT: labels, never inputs)

Written after the 209 models, validation outputs, README section ("DHR 2014-2017") and firewall result were committed and pushed, from
the outcome.json files (`retro/generators/dhr/findings_tables_1417.py 2014,2015,2016,2017`). These are hypotheses about the method on one
stock, not rules: nothing here may feed a fact sheet, a builder, a parameter or another ticker. Prices are as Yahoo's split- and
distribution-adjusted series makes them; the benchmark is SPY.

**A data correction first.** Yahoo's DHR series books the Fortive distribution twice: as the 1319:1000 split factor of 2016-07-05 and as
a $24.56 "dividend" on the same day. `retro_tool.py outcome` reads the split-adjusted closes on the AS_OF share basis (which already carry
the Fortive shares) and adds the dividends, so it counts the Fortive shares twice for any horizon that spans 2016-07-05: 104 of the 209
2-year returns (2014-07-11 to 2016-07-01) are inflated by 35.7 to 50.9 points in their outcome.json files (the 2014-07-25 date: +91.3% in
the file, +43.0% without the double count). The shared tool is left unchanged; the tables below remove that one cash event (on the AS_OF
share basis) from the 1-, 2- and 3-year returns and their excess over SPY and re-derive the 2-year call check by the tool's own rule (9
call checks change); the m12-24 average price and the scenario landing use prices only and are unaffected. The same double count reaches
the 2010-2013 section's 3-year figures for its dates from mid-2013 (horizons past 2016-07-05); they are not restated here.

**Summary.** Every one of the 209 dates had a positive 2-year total return (+10.6% to +77.4%, corrected); 144 landed at the BULL scenario,
61 at XBULL, 4 at BASE. By class (corrected):

| Class | Dates | Median 2-yr total return | Cleared 15%/yr hurdle | Beat SPY over 2 years | Median m12-24 avg price | Call held | Median 2-yr return in outcome.json |
|---|---|---|---|---|---|---|---|
| RICH | 199 | +34.6% | 122 | 171 | +23.8% | 18 | +67.8% |
| FAIR | 7 | +25.7% | 0 | 7 | +17.8% | 6 | +25.7% |
| CHEAP | 3 | +24.2% | 0 | 0 | +16.3% | 0 | +24.2% |

The ordering is inverted (RICH > FAIR > CHEAP on the median 2-year return), and the RICH call ("should miss the hurdle and lag the
benchmark") held on 18 of 199 dates: on this stock in these years RICH did not mean a low return.

Observations (hypotheses):
- **The 2014 dates** (RICH 45, FAIR 7): the FAIR dates of the Q4 2013 range with BASE on the 2-4% core range returned +14.5% to +29.9% and
  beat SPY on all 7 (6 calls held); the RICH dates returned +10.6% to +48.0% and beat SPY on all 45, clearing the hurdle on 19.
- **The 2015 dates** (all RICH, the GAAP ranges with amortization in at 21.5-25.2x against a 19.6-20.0x window of mostly adjusted
  EPS): +18.3% to +37.7%, clearing the hurdle on 21 and beating SPY on 40; the 8 calls that held are in the second half (latest print
  Q2-Q3 2015).
- **The ranges without Fortive** (2016-07-26 to 2017-01-27, 27 dates, RICH at 26.7-28.8x against 20.3x): +24.7% to +43.2%, clearing the
  hurdle on 11 and beating SPY on 15; 9 of the 18 RICH calls that held in the batch are here. The window then still priced Danaher with
  Fortive against EPS with Fortive, so the multiple compared two bases; the sensitivity run had the ex-Fortive ranges unused at 22 classes
  (most to CHEAP) for these dates, which the outcomes do not favour either way (returns of +25% to +43% against SPY's).
- **The 3 CHEAP dates** (2016-07-08 to 2016-07-22: the price after the distribution, as traded, against the Q1 2016 range with Fortive)
  returned +24.0% to +26.1%, missed the hurdle and lagged SPY: the call failed. They exist only because the distribution's price drop came
  three weeks before the first range without Fortive (the distribution read as a split moves exactly these 3 classes).
- **The 2017 dates** (all RICH, the window's median 24.9-25.5x once the FY2016 10-K restated 2012-2016 without Fortive against prices
  with it): +26.4% to +77.4%, clearing the hurdle on 48 and beating SPY on all 52; no call held.
- The sensitivity run's largest call, the company's adjusted ranges (amortization out) as the guides, moved 45 classes from RICH to
  FAIR or CHEAP, all from 2016-01-28; the outcomes of those dates (mostly above the hurdle) are what the adjusted reading would have
  called. A hypothesis about the GAAP-against-adjusted basis mix of this range, not a rule.
- 3-year returns (corrected): cleared on 151 of 209 dates (2014 13, 2015 34, 2016 52, 2017 52) and beat SPY on all 209; the worst drawdown
  inside any 2-year window was -14.1%.
- Today's profile calls Danaher DURABLE (a life-science tools compounder); the dated filings of 2014-2017 call it CYCLICAL. The drift is
  recorded, not used.

## Tables (2014-2017, corrected for the distribution's double count)
### 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-12-26) | 18 | +24.2% | +10.6% to +30.1% | 0 | 18 | +15.6% | 0 |
| class RICH, legacy tier WATCHLIST (2014-01-24 to 2014-10-24) | 26 | +35.2% | +12.3% to +48.0% | 18 | 26 | +22.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2014-01-30 to 2014-04-11) | 7 | +25.7% | +14.5% to +29.9% | 0 | 7 | +17.8% | 6 |
| class RICH, legacy tier ACCUMULATE (2014-10-10 to 2014-10-10) | 1 | +45.1% | +45.1% to +45.1% | 1 | 1 | +34.5% | 0 |
| FY13E $3.395 (Q3 2013 adjusted range) (2014-01-03 to 2014-01-24) | 4 | +16.4% | +10.6% to +22.5% | 0 | 4 | +14.9% | 0 |
| FY14E $3.675 (Q4 2013 GAAP range) (2014-01-30 to 2014-04-11) | 11 | +17.8% | +12.3% to +29.9% | 0 | 11 | +17.4% | 6 |
| FY14E $3.675 (Q1 2014 GAAP range) (2014-04-17 to 2014-07-11) | 13 | +30.1% | +23.6% to +36.1% | 5 | 13 | +15.7% | 0 |
| FY14E $3.695 (Q2 2014 GAAP range) (2014-07-18 to 2014-12-26) | 24 | +35.6% | +21.1% to +48.0% | 14 | 24 | +23.3% | 0 |
| latest print Q3 2013 (2014-01-03 to 2014-01-24) | 4 | +16.4% | +10.6% to +22.5% | 0 | 4 | +14.9% | 0 |
| latest print Q4 2013 (2014-01-30 to 2014-04-11) | 11 | +17.8% | +12.3% to +29.9% | 0 | 11 | +17.4% | 6 |
| latest print Q1 2014 (2014-04-17 to 2014-07-11) | 13 | +30.1% | +23.6% to +36.1% | 5 | 13 | +15.7% | 0 |
| latest print Q2 2014 (2014-07-18 to 2014-10-10) | 13 | +42.3% | +28.8% to +48.0% | 12 | 13 | +24.1% | 0 |
| latest print Q3 2014 (2014-10-17 to 2014-12-26) | 11 | +26.4% | +21.1% to +37.3% | 2 | 11 | +17.3% | 0 |
3y (52 dates with one): 13 of 52 cleared, 52 beat SPY; range +37.8% to +62.5%
1y range 6.5 25.5 excess 2y 3.7 31.0
drawdown -14.1 -11.1

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +31.2% | +18.3% to +37.7% | 21 | 40 | +22.4% | 8 |
| FY14E $3.695 (Q2 2014 GAAP range) (2015-01-02 to 2015-01-23) | 4 | +26.9% | +21.2% to +31.4% | 0 | 4 | +18.6% | 0 |
| FY15E $3.860 (Q4 2014 GAAP range) (2015-01-28 to 2015-04-17) | 12 | +34.6% | +27.8% to +37.2% | 7 | 12 | +20.9% | 0 |
| FY15E $3.790 (Q1 2015 GAAP range) (2015-04-24 to 2015-07-17) | 13 | +31.8% | +27.1% to +34.4% | 5 | 13 | +24.4% | 0 |
| FY15E $3.860 (Q2 2015 GAAP range) (2015-07-24 to 2015-12-31) | 24 | +30.0% | +18.3% to +37.7% | 9 | 11 | +22.0% | 8 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | +26.9% | +21.2% to +31.4% | 0 | 4 | +18.6% | 0 |
| latest print Q4 2014 (2015-01-28 to 2015-04-17) | 12 | +34.6% | +27.8% to +37.2% | 7 | 12 | +20.9% | 0 |
| latest print Q1 2015 (2015-04-24 to 2015-07-17) | 13 | +31.8% | +27.1% to +34.4% | 5 | 13 | +24.4% | 0 |
| latest print Q2 2015 (2015-07-24 to 2015-10-16) | 13 | +29.2% | +18.3% to +36.3% | 4 | 5 | +23.3% | 7 |
| latest print Q3 2015 (2015-10-23 to 2015-12-31) | 11 | +31.2% | +28.2% to +37.7% | 5 | 6 | +18.2% | 1 |
3y (53 dates with one): 34 of 53 cleared, 53 beat SPY; range +36.1% to +69.5%
1y range -1.6 25.8 excess 2y -4.1 20.2
drawdown -14.1 -10.0

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 46 | +37.4% | +24.7% to +56.1% | 31 | 31 | +26.0% | 10 |
| class RICH, legacy tier WATCHLIST (2016-01-28 to 2016-02-12) | 3 | +51.6% | +49.9% to +63.7% | 3 | 3 | +36.1% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2016-07-08 to 2016-07-22) | 3 | +24.2% | +24.0% to +26.1% | 0 | 0 | +16.3% | 0 |
| FY15E $3.860 (Q2 2015 GAAP range) (2016-01-08 to 2016-01-22) | 3 | +55.5% | +43.5% to +56.1% | 3 | 2 | +33.9% | 0 |
| FY16E $4.085 (Q4 2015 GAAP range) (2016-01-28 to 2016-04-15) | 12 | +49.9% | +34.8% to +63.7% | 12 | 12 | +29.2% | 0 |
| FY16E $4.335 (Q1 2016 GAAP range) (2016-04-22 to 2016-07-22) | 14 | +37.6% | +24.0% to +40.1% | 10 | 9 | +23.5% | 1 |
| FY16E $2.825 (Q2 2016 GAAP range) (2016-07-26 to 2016-10-14) | 12 | +37.3% | +24.7% to +41.0% | 6 | 4 | +25.5% | 6 |
| FY16E $2.880 (Q3 2016 GAAP range) (2016-10-21 to 2016-12-30) | 11 | +30.4% | +25.7% to +43.2% | 3 | 7 | +27.4% | 3 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +55.5% | +43.5% to +56.1% | 3 | 2 | +33.9% | 0 |
| latest print Q4 2015 (2016-01-28 to 2016-04-15) | 12 | +49.9% | +34.8% to +63.7% | 12 | 12 | +29.2% | 0 |
| latest print Q1 2016 (2016-04-22 to 2016-07-22) | 14 | +37.6% | +24.0% to +40.1% | 10 | 9 | +23.5% | 1 |
| latest print Q2 2016 (2016-07-26 to 2016-10-14) | 12 | +37.3% | +24.7% to +41.0% | 6 | 4 | +25.5% | 6 |
| latest print Q3 2016 (2016-10-21 to 2016-12-30) | 11 | +30.4% | +25.7% to +43.2% | 3 | 7 | +27.4% | 3 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +56.7% to +98.8%
1y range -1.3 31.2 excess 2y -12.0 17.1
drawdown -13.4 -9.7

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +59.4% | +26.4% to +77.4% | 48 | 52 | +35.5% | 0 |
| FY16E $2.880 (Q3 2016 GAAP range) (2017-01-06 to 2017-01-27) | 4 | +32.8% | +26.4% to +34.9% | 2 | 4 | +25.8% | 0 |
| FY17E $3.180 (Q4 2016 GAAP range) (2017-02-02 to 2017-04-13) | 11 | +48.5% | +31.5% to +55.8% | 9 | 11 | +21.4% | 0 |
| FY17E $3.180 (Q1 2017 GAAP range) (2017-04-21 to 2017-07-14) | 13 | +61.9% | +53.4% to +75.4% | 13 | 13 | +31.5% | 0 |
| FY17E $3.195 (Q2 2017 GAAP range) (2017-07-21 to 2017-10-13) | 13 | +70.2% | +61.2% to +77.4% | 13 | 13 | +43.5% | 0 |
| FY17E $3.250 (Q3 2017 GAAP range) (2017-10-20 to 2017-12-29) | 11 | +54.6% | +48.0% to +66.1% | 11 | 11 | +38.2% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-01-27) | 4 | +32.8% | +26.4% to +34.9% | 2 | 4 | +25.8% | 0 |
| latest print Q4 2016 (2017-02-02 to 2017-04-13) | 11 | +48.5% | +31.5% to +55.8% | 9 | 11 | +21.4% | 0 |
| latest print Q1 2017 (2017-04-21 to 2017-07-14) | 13 | +61.9% | +53.4% to +75.4% | 13 | 13 | +31.5% | 0 |
| latest print Q2 2017 (2017-07-21 to 2017-10-13) | 13 | +70.2% | +61.2% to +77.4% | 13 | 13 | +43.5% | 0 |
| latest print Q3 2017 (2017-10-20 to 2017-12-29) | 11 | +54.6% | +48.0% to +66.1% | 11 | 11 | +38.2% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +52.3% to +162.1%
1y range 6.0 28.9 excess 2y 9.1 53.7
drawdown -13.4 -13.4


# DHR 2018-2021 (HINDSIGHT: labels, never inputs)

Written after the 209 models, validation outputs, README section ("DHR 2018-2021") and firewall result were committed and pushed, from
the outcome.json files (`retro/generators/dhr/findings_tables_1821.py 2018,2019,2020,2021`). These are hypotheses about the method on one
stock, not rules: nothing here may feed a fact sheet, a builder, a parameter or another ticker. Prices are as Yahoo's split- and
distribution-adjusted series makes them; the benchmark is SPY.

**Distributions.** No 2-year or 3-year horizon of a 2018-2021 date spans the Fortive double count of 2016-07-05 (the script's correction
is nil: 0 returns and 0 call checks change). The Envista split-off of 2019-12-18 was an exchange (no Yahoo factor, no cash event), and
Yahoo books the 2023-10-02 Veralto distribution only as its 1128:1000 split factor, with no matching cash "dividend" in the series'
events, so the 3-year horizons of the 2021 dates that span it are not double-counted.

**Summary.** The method called 208 of 209 dates RICH (AVOID on all 209). 150 landed at the XBULL scenario, 24 at BULL, 35 at BASE.

| Class | Dates | Median 2-yr total return | Cleared 15%/yr hurdle | Beat SPY over 2 years | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|
| RICH | 208 | +64.3% | 140 | 166 | +50.8% | 42 |
| FAIR | 1 | -2.4% | 0 | 0 | +7.1% | 1 |

The RICH call ("should miss the hurdle and lag the benchmark") held on 42 of 208 dates, every one of them from 2020-10-23 on; on the
146 dates of 2018-01-05 to 2020-10-16 it held on none (2-year returns +12.3% to +143.2%, beating SPY on all 146).

Observations (hypotheses):
- **2018-2019** (104 dates, all RICH at 26-48x the year's GAAP range against a window median of 25-27x): 2-year returns +26.5% to +143.2%,
  clearing the hurdle on 102 and beating SPY on all 104; 3-year returns cleared on all 104. The GAAP ranges (amortization in) against a
  window whose earlier EPS was the company's adjusted figures, and the COVID-era bioprocessing and diagnostics demand that followed
  (Cytiva and Cepheid in the figures from 2020), meant RICH was no signal of a low return here.
- **FY19's $3.26 standing after the 2020 withdrawal** (2020-04-17 to 2021-01-22, 41 dates, 48-75x): the dates to the Q2 2020 print
  returned +34.8% to +60.9% over 2 years and cleared the hurdle; from the Q3 2020 print (2020-10-23 on) the 2-year returns fell to +1.3% to
  +24.0%, none cleared the hurdle, and the RICH call held on 3 of 11. The withdrawal itself moved no class (the sensitivity run).
- **2021** (FY20's $4.89 standing, 43.9-68.0x against 30.3-32.4x): 2-year returns -31.4% to +16.8%, none cleared the hurdle, 12 beat SPY
  (all to the Q4 2020 print's dates); the RICH call held on 39 of 51 and on every date from the Q1 2021 print (2021-04-23). The one FAIR
  date (2021-06-04) returned -2.4% over 2 years, 6.5 points behind SPY, inside the tool's FAIR band (the call held).
- The sensitivity run's largest calls, a five-year window (63 classes) and the company's adjusted ranges as guides (62, RICH to FAIR,
  2018-01-31 to 2021-06-18), would have softened the 2018-2020 RICH calls whose dates returned the most; the 2021 dates they also touch
  (to 2021-06-18) fell. A hypothesis about the GAAP-against-adjusted basis mix of this range, not a rule.
- The worst drawdown inside any 2-year window was -36.5% (a 2021 date); 3-year returns cleared the hurdle on 121 of 209 (2018 52, 2019 52,
  2020 17, 2021 0).
- Today's profile calls Danaher DURABLE (a life-science tools compounder); the dated filings of 2018-2021 call it CYCLICAL. The drift is
  recorded, not used.

## Tables (2018-2021)
### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +85.3% | +26.5% to +143.2% | 50 | 52 | +49.7% | 0 |
| FY17E $3.250 (Q3 2017 GAAP range) (2018-01-05 to 2018-01-26) | 4 | +63.5% | +57.6% to +64.2% | 4 | 4 | +35.9% | 0 |
| FY18E $3.550 (Q4 2017 GAAP range) (2018-01-31 to 2018-04-13) | 11 | +48.6% | +26.5% to +72.9% | 9 | 11 | +43.9% | 0 |
| FY18E $3.655 (Q1 2018 GAAP range) (2018-04-20 to 2018-07-13) | 13 | +67.8% | +55.1% to +85.6% | 13 | 13 | +44.1% | 0 |
| FY18E $3.675 (Q2 2018 GAAP range) (2018-07-20 to 2018-10-12) | 13 | +99.9% | +89.1% to +119.7% | 13 | 13 | +53.0% | 0 |
| FY18E $3.735 (Q3 2018 GAAP range) (2018-10-19 to 2018-12-28) | 11 | +123.9% | +106.3% to +143.2% | 11 | 11 | +73.9% | 0 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | +63.5% | +57.6% to +64.2% | 4 | 4 | +35.9% | 0 |
| latest print Q4 2017 (2018-01-31 to 2018-04-13) | 11 | +48.6% | +26.5% to +72.9% | 9 | 11 | +43.9% | 0 |
| latest print Q1 2018 (2018-04-20 to 2018-07-13) | 13 | +67.8% | +55.1% to +85.6% | 13 | 13 | +44.1% | 0 |
| latest print Q2 2018 (2018-07-20 to 2018-10-12) | 13 | +99.9% | +89.1% to +119.7% | 13 | 13 | +53.0% | 0 |
| latest print Q3 2018 (2018-10-19 to 2018-12-28) | 11 | +123.9% | +106.3% to +143.2% | 11 | 11 | +73.9% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +110.5% to +222.3%
1y range 3.1 55.9 excess 2y 35.5 111.1
drawdown -28.2 -13.4

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +111.9% | +69.7% to +136.4% | 52 | 52 | +70.7% | 0 |
| FY18E $3.735 (Q3 2018 GAAP range) (2019-01-04 to 2019-01-25) | 4 | +125.3% | +121.6% to +133.3% | 4 | 4 | +78.9% | 0 |
| FY19E $3.900 (Q4 2018 GAAP range) (2019-01-30 to 2019-04-12) | 11 | +77.7% | +69.7% to +122.3% | 11 | 11 | +57.1% | 0 |
| FY19E $3.380 (Q1 2019 GAAP range) (2019-04-18 to 2019-07-12) | 13 | +92.5% | +75.7% to +99.6% | 13 | 13 | +60.7% | 0 |
| FY19E $3.405 (Q2 2019 GAAP range) (2019-07-19 to 2019-10-18) | 14 | +122.3% | +101.4% to +136.4% | 14 | 14 | +71.1% | 0 |
| FY19E $3.395 (Q3 2019 GAAP range) (2019-10-25 to 2019-12-27) | 10 | +120.0% | +106.6% to +127.9% | 10 | 10 | +83.9% | 0 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | +125.3% | +121.6% to +133.3% | 4 | 4 | +78.9% | 0 |
| latest print Q4 2018 (2019-01-30 to 2019-04-12) | 11 | +77.7% | +69.7% to +122.3% | 11 | 11 | +57.1% | 0 |
| latest print Q1 2019 (2019-04-18 to 2019-07-12) | 13 | +92.5% | +75.7% to +99.6% | 13 | 13 | +60.7% | 0 |
| latest print Q2 2019 (2019-07-19 to 2019-10-18) | 14 | +122.3% | +101.4% to +136.4% | 14 | 14 | +71.1% | 0 |
| latest print Q3 2019 (2019-10-25 to 2019-12-27) | 10 | +120.0% | +106.6% to +127.9% | 10 | 10 | +83.9% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +68.8% to +208.1%
1y range -4.0 82.0 excess 2y 25.0 82.7
drawdown -28.2 -28.2

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 53 | +44.6% | +1.3% to +137.3% | 38 | 50 | +61.6% | 3 |
| FY19E $3.395 (Q3 2019 GAAP range) (2020-01-03 to 2020-01-24) | 4 | +92.6% | +71.6% to +105.9% | 4 | 4 | +74.8% | 0 |
| FY20E $4.010 (Q4 2019 GAAP range) (2020-01-31 to 2020-04-09) | 11 | +86.8% | +64.5% to +137.3% | 11 | 11 | +95.3% | 0 |
| FY20E $3.26 (FY19's, GAAP; no guide) (2020-04-17 to 2020-12-31) | 38 | +38.9% | +1.3% to +78.0% | 23 | 35 | +40.5% | 3 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +92.6% | +71.6% to +105.9% | 4 | 4 | +74.8% | 0 |
| latest print Q4 2019 (2020-01-31 to 2020-05-01) | 14 | +84.7% | +57.2% to +137.3% | 14 | 14 | +91.0% | 0 |
| latest print Q1 2020 (2020-05-08 to 2020-07-17) | 11 | +50.6% | +34.8% to +60.9% | 11 | 11 | +69.3% | 0 |
| latest print Q2 2020 (2020-07-24 to 2020-10-16) | 13 | +37.9% | +12.3% to +46.2% | 9 | 13 | +39.2% | 0 |
| latest print Q3 2020 (2020-10-23 to 2020-12-31) | 11 | +16.7% | +1.3% to +24.0% | 0 | 8 | +21.6% | 3 |
3y (53 dates with one): 17 of 53 cleared, 18 beat SPY; range -9.0% to +99.8%
1y range 19.3 79.1 excess 2y -12.3 54.1
drawdown -28.7 -21.1

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 51 | -11.7% | -31.4% to +16.8% | 0 | 12 | -7.0% | 39 |
| class FAIR, legacy tier AVOID (2021-06-04 to 2021-06-04) | 1 | -2.4% | -2.4% to -2.4% | 0 | 0 | +7.1% | 1 |
| FY20E $3.26 (FY19's, GAAP; no guide) (2021-01-08 to 2021-01-22) | 3 | +16.0% | +4.5% to +16.4% | 0 | 2 | +12.7% | 1 |
| FY21E $4.89 (FY20's, GAAP; no guide) (2021-01-29 to 2021-12-31) | 49 | -11.9% | -31.4% to +16.8% | 0 | 10 | -9.5% | 39 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | +16.0% | +4.5% to +16.4% | 0 | 2 | +12.7% | 1 |
| latest print Q4 2020 (2021-01-29 to 2021-04-16) | 12 | +12.5% | +4.3% to +16.8% | 0 | 10 | +16.8% | 2 |
| latest print Q1 2021 (2021-04-23 to 2021-07-16) | 13 | -8.6% | -15.3% to -2.0% | 0 | 0 | +1.0% | 13 |
| latest print Q2 2021 (2021-07-23 to 2021-10-15) | 13 | -19.3% | -24.1% to -11.5% | 0 | 0 | -18.9% | 13 |
| latest print Q3 2021 (2021-10-22 to 2021-12-31) | 11 | -22.3% | -31.4% to -17.6% | 0 | 0 | -21.0% | 11 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -20.3% to +34.4%
1y range -21.6 32.6 excess 2y -27.0 11.5
drawdown -36.5 -28.7

# DHR 2022-2026 (HINDSIGHT: labels, never inputs)

Written after the 2022-2026 build, validation outputs, README section and firewall result were committed and pushed, from
`outcome.json` (`retro/generators/dhr/findings_tables_2226.py`). Nothing here may feed a fact sheet, a builder or a rule; each pattern is a
hypothesis for other tickers or periods. 155 of the 259 dates (2022-01-07 to 2024-12-20) have a 2-year horizon; the 104 from 2024-12-27
have none yet. No horizon spans the 2016 Fortive distribution, and Yahoo books the 2023 Veralto distribution as a split factor only, so no
return needed the Fortive correction (the script asserts 0).

- **Every one of the 155 dates missed the 15%/yr hurdle and SPY over two years** (2-yr excess -11.6 to -80.5 points). Danaher's
  post-COVID derating and the 2023-2024 bioprocessing destocking (core growth to -11.5%) dominate the period.
- **RICH (68 dates with a horizon): median 2-yr total return -15.7%, every call held** (below the hurdle and behind SPY). Nearly all are
  2024's FY24E dates on FY23's GAAP $5.65 (40-49x): median -19.7%, the dates after the Q1 2024 print worst (-28.4%). The 3 January 2022 RICH dates
  (FY20's $4.89 standing at 57-60x) held too (-11.4%).
- **CHEAP (85): median +1.7%, no call held** under retro_tool's check (none cleared the hurdle or beat SPY). The 2022 CHEAP dates rest on
  FY21's $8.50, the COVID-19 testing year, standing for 2022 (+6.4% median, still far behind SPY); 2023's on FY22's $9.66 with Veralto
  (median -2.3%). The rollover rule against a peak-earnings year read as cheap what the following years' earnings did not support.
- **FAIR (2):** +1.6% and +7.2%.
- Scenario landing over two years: BASE 118, BEAR 36, BULL 1. Profile drift: the 2026 profile calls Danaher DURABLE, risk 1 (a label the
  method never read); the models' CYCLICAL from the 10-Ks' own words.
- Hypotheses only: (1) a GAAP last-full-year anchor right after an exceptional year (COVID-19 testing) makes CHEAP calls that a
  normalized-earnings anchor would not; (2) with amortization in, the RICH calls of 2024 held, while the adjusted-EPS sensitivity (116
  classes RICH/FAIR to CHEAP) would have turned most of them into misses. Test elsewhere, never fold back.

## Tables (2022-2026)
### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-01-21) | 3 | -11.4% | -12.7% to -6.3% | 0 | 0 | -15.9% | 3 |
| class CHEAP, legacy tier BUY (2022-01-28 to 2022-12-30) | 43 | +7.7% | -5.8% to +26.4% | 0 | 0 | +1.9% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2022-03-18 to 2022-08-19) | 6 | +2.0% | -7.2% to +5.9% | 0 | 0 | -10.0% | 0 |
| FY21E $4.89 (FY20's, GAAP; no guide) (2022-01-07 to 2022-01-21) | 3 | -11.4% | -12.7% to -6.3% | 0 | 0 | -15.9% | 3 |
| FY22E $8.50 (FY21's, GAAP; no guide) (2022-01-28 to 2022-12-30) | 49 | +6.4% | -7.2% to +26.4% | 0 | 0 | +0.4% | 0 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | -11.4% | -12.7% to -6.3% | 0 | 0 | -15.9% | 3 |
| latest print Q4 2021 (2022-01-28 to 2022-04-14) | 12 | -1.5% | -7.2% to +9.4% | 0 | 0 | -11.3% | 0 |
| latest print Q1 2022 (2022-04-22 to 2022-07-15) | 13 | +12.0% | +1.5% to +21.1% | 0 | 0 | +1.9% | 0 |
| latest print Q2 2022 (2022-07-22 to 2022-10-14) | 13 | +8.7% | +2.0% to +22.3% | 0 | 0 | -3.2% | 0 |
| latest print Q3 2022 (2022-10-21 to 2022-12-30) | 11 | +1.3% | -1.5% to +26.4% | 0 | 0 | +8.5% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -33.0% to +3.3%
1y range -17.6 1.8 excess 2y -59.7 -11.6
drawdown -31.9 -24.6

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-08) | 36 | -2.3% | -16.5% to +16.9% | 0 | 0 | +9.7% | 0 |
| class RICH, legacy tier BUY (2023-05-05 to 2023-12-29) | 15 | -10.8% | -16.1% to +0.7% | 0 | 0 | -1.7% | 15 |
| class FAIR, legacy tier BUY (2023-12-15 to 2023-12-15) | 1 | +1.6% | +1.6% to +1.6% | 0 | 0 | -8.5% | 0 |
| FY22E $8.50 (FY21's, GAAP; no guide) (2023-01-06 to 2023-01-20) | 3 | -0.3% | -1.2% to +7.3% | 0 | 0 | +4.0% | 0 |
| FY23E $9.66 (FY22's, GAAP; no guide) (2023-01-25 to 2023-12-29) | 49 | -5.2% | -16.5% to +16.9% | 0 | 0 | +7.7% | 15 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | -0.3% | -1.2% to +7.3% | 0 | 0 | +4.0% | 0 |
| latest print Q4 2022 (2023-01-25 to 2023-04-21) | 13 | -7.4% | -16.5% to +6.3% | 0 | 0 | +10.5% | 0 |
| latest print Q1 2023 (2023-04-26 to 2023-07-21) | 13 | -6.0% | -16.1% to +0.7% | 0 | 0 | +12.0% | 3 |
| latest print Q2 2023 (2023-07-26 to 2023-10-20) | 13 | -10.8% | -15.7% to +2.4% | 0 | 0 | -1.7% | 10 |
| latest print Q3 2023 (2023-10-25 to 2023-12-29) | 10 | +4.3% | -0.0% to +16.9% | 0 | 0 | -4.4% | 2 |
3y (50 dates with one): 0 of 52 cleared, 0 beat SPY; range -19.5% to +21.8%
1y range -6.7 33.8 excess 2y -72.8 -42.9
drawdown -37.8 -22.9

### 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2024-01-05 to 2024-01-26) | 3 | +3.2% | +2.6% to +3.2% | 0 | 0 | -10.1% | 3 |
| class FAIR, legacy tier BUY (2024-01-12 to 2024-01-12) | 1 | +7.2% | +7.2% to +7.2% | 0 | 0 | -7.7% | 0 |
| class RICH, legacy tier AVOID (2024-01-31 to 2024-12-20) | 47 | -19.7% | -38.1% to +3.2% | 0 | 0 | -18.6% | 47 |
| FY23E $9.66 (FY22's, GAAP; no guide) (2024-01-05 to 2024-01-26) | 4 | +3.2% | +2.6% to +7.2% | 0 | 0 | -9.8% | 3 |
| FY24E $5.65 (FY23's, GAAP; no guide) (2024-01-31 to 2024-12-20) | 47 | -19.7% | -38.1% to +3.2% | 0 | 0 | -18.6% | 47 |
| latest print Q3 2023 (2024-01-05 to 2024-01-26) | 4 | +3.2% | +2.6% to +7.2% | 0 | 0 | -9.8% | 3 |
| latest print Q4 2023 (2024-01-31 to 2024-04-19) | 12 | -16.8% | -26.3% to -7.8% | 0 | 0 | -16.8% | 12 |
| latest print Q1 2024 (2024-04-24 to 2024-07-19) | 13 | -28.4% | -38.1% to -15.2% | 0 | 0 | -18.8% | 13 |
| latest print Q2 2024 (2024-07-24 to 2024-10-18) | 13 | -21.0% | -28.6% to -15.5% | 0 | 0 | -24.6% | 13 |
| latest print Q3 2024 (2024-10-23 to 2024-12-20) | 9 | -4.2% | -8.9% to +3.2% | 0 | 0 | -12.3% | 9 |
3y: none yet
1y range -32.4 6.0 excess 2y -80.5 -20.0
drawdown -42.3 -35.4

