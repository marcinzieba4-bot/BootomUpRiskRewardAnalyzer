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
