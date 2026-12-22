# VRTX 2018-2021: hindsight findings (labels, never inputs)

**HINDSIGHT.** Everything below uses prices after each as-of date (`outcome.json`). It labels the 205 models of "VRTX 2014-2021"
(retro/README.md) and was computed after the build, validation, README section and firewall result were committed and pushed. Nothing here may
feed a fact sheet, a builder, a rule or another ticker's models.

All 205 dates have two- and three-year horizons (prices to 2026-12-22). Tables from
`retro/generators/vrtx/findings_tables.py 2018,2019,2020,2021`.

## Summary

| Class | Dates | Median 2-year return | Cleared 15%/yr | Beat SPY |
|---|---:|---:|---:|---:|
| CHEAP | 135 | +40.2% | 83 | 84 |
| FAIR | 20 | +45.8% | 14 | 17 |
| RICH | 50 | +11.0% | 2 | 2 |

- **RICH was right relative to the hurdle.** 48 of the 50 RICH dates missed the 15% a year hurdle over two years and trailed SPY. The stock still rose on most
  of them, and the 44 RICH dates of 2019 returned a median +47.0% over one year.
- **CHEAP depended on the year.** It worked in 2018 (23 of 29 cleared) and 2021 (50 of 52), and mostly failed in 2020 (9 of 49 cleared, 14
  beat SPY). In 2020 the class rested on EPS growth measured from 2017's $1.04.
- **FAIR did as well as CHEAP**, on 20 dates, almost all of 2018.
- **Scenario landing after two years:** BASE 85, BEAR 84, XBULL 20, BULL 16.

These dates are overlapping two-year windows on one stock, so they are far fewer independent observations than 205.

**Hypotheses only**, to test on other tickers or later dates, never to fold back:

- when the EPS history starts from a very small first profit, CHEAP calls that rest on its growth rate are weak until a second normal year;
- a class that flips within a week because a new year's EPS replaces a tiny one says more about the anchor than about the price.

## 2018 (48 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2018-02-02 to 2018-12-28) | 23 | +49.9% | +19.7% to +88.5% | 17 | 12 | +38.7% | 17 |
| class FAIR, legacy tier ACCUMULATE (2018-02-16 to 2018-10-05) | 11 | +51.7% | +25.7% to +84.2% | 10 | 11 | +26.7% | 0 |
| class FAIR, legacy tier WATCHLIST (2018-03-02 to 2018-07-06) | 4 | +36.6% | +13.7% to +68.0% | 2 | 4 | +13.3% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2018-04-20 to 2018-10-12) | 6 | +48.5% | +46.4% to +72.8% | 6 | 6 | +34.4% | 6 |
| class FAIR, legacy tier BUY (2018-05-11 to 2018-06-15) | 2 | +82.9% | +72.7% to +82.9% | 2 | 2 | +38.8% | 0 |
| class RICH, legacy tier WATCHLIST (2018-07-13 to 2018-07-20) | 2 | +70.9% | +57.8% to +70.9% | 2 | 2 | +27.3% | 0 |
| FY18E $1.04 (FY17's) (2018-02-02 to 2018-12-28) | 48 | +51.2% | +13.7% to +88.5% | 39 | 37 | +32.7% | 23 |
| latest print Q4 2017 (2018-02-02 to 2018-04-20) | 12 | +48.5% | +13.7% to +72.8% | 9 | 12 | +19.9% | 4 |
| latest print Q1 2018 (2018-04-27 to 2018-07-20) | 13 | +76.0% | +57.8% to +88.5% | 13 | 13 | +31.8% | 4 |
| latest print Q2 2018 (2018-07-27 to 2018-10-19) | 13 | +48.5% | +25.5% to +65.1% | 12 | 12 | +32.7% | 10 |
| latest print Q3 2018 (2018-10-26 to 2018-12-28) | 10 | +34.1% | +19.7% to +49.9% | 5 | 0 | +47.6% | 5 |

- Three years (48 dates with one): 0 of 48 cleared, 0 beat SPY; range -5.9% to +43.8%
- One-year return, lowest and highest (%): -13.5 41.0; two-year excess over SPY (points): -12.4 72.8
- Two-year maximum drawdown, deepest and shallowest (%): -31.7 -19.4

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-01-04) | 1 | +32.8% | +32.8% to +32.8% | 1 | 0 | +45.8% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2019-01-11 to 2019-02-01) | 4 | +24.7% | +15.8% to +27.3% | 0 | 0 | +32.9% | 0 |
| class RICH, legacy tier AVOID (2019-02-07 to 2019-12-27) | 29 | +13.8% | -16.7% to +30.5% | 0 | 0 | +31.7% | 29 |
| class RICH, legacy tier WATCHLIST (2019-05-10 to 2019-10-25) | 15 | +10.1% | -4.9% to +28.2% | 0 | 0 | +23.0% | 15 |
| class FAIR, legacy tier ACCUMULATE (2019-09-27 to 2019-09-27) | 1 | +10.0% | +10.0% to +10.0% | 0 | 0 | +28.6% | 0 |
| class FAIR, legacy tier WATCHLIST (2019-10-04 to 2019-10-11) | 2 | +4.2% | +2.9% to +4.2% | 0 | 0 | +23.3% | 0 |
| FY18E $1.04 (FY17's) (2019-01-04 to 2019-02-01) | 5 | +24.7% | +15.8% to +32.8% | 1 | 0 | +32.9% | 1 |
| FY19E $1.04 (FY17's) (2019-02-07 to 2019-12-27) | 47 | +10.8% | -16.7% to +30.5% | 0 | 0 | +28.6% | 44 |
| latest print Q3 2018 (2019-01-04 to 2019-02-01) | 5 | +24.7% | +15.8% to +32.8% | 1 | 0 | +32.9% | 1 |
| latest print Q4 2018 (2019-02-07 to 2019-04-26) | 12 | +17.8% | +9.5% to +30.5% | 0 | 0 | +35.9% | 12 |
| latest print Q1 2019 (2019-05-02 to 2019-07-26) | 13 | +19.2% | +2.0% to +28.7% | 0 | 0 | +38.1% | 13 |
| latest print Q2 2019 (2019-08-02 to 2019-10-25) | 13 | +9.0% | -4.9% to +11.2% | 0 | 0 | +22.3% | 10 |
| latest print Q3 2019 (2019-11-01 to 2019-12-27) | 9 | -7.7% | -16.7% to +0.6% | 0 | 0 | -6.3% | 9 |

- Three years (52 dates with one): 27 of 52 cleared, 36 beat SPY; range +18.7% to +74.4%
- One-year return, lowest and highest (%): -1.3 73.3; two-year excess over SPY (points): -70.8 -17.3
- Two-year maximum drawdown, deepest and shallowest (%): -41.6 -31.7

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-01-24) | 4 | +0.3% | -2.2% to +2.1% | 0 | 0 | -10.8% | 4 |
| class CHEAP, legacy tier BUY (2020-01-31 to 2020-12-31) | 49 | +7.0% | -14.5% to +50.6% | 9 | 14 | -11.9% | 14 |
| FY19E $1.04 (FY17's) (2020-01-03 to 2020-01-24) | 4 | +0.3% | -2.2% to +2.1% | 0 | 0 | -10.8% | 4 |
| FY20E $4.51 (FY19's) (2020-01-31 to 2020-12-31) | 49 | +7.0% | -14.5% to +50.6% | 9 | 14 | -11.9% | 14 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +0.3% | -2.2% to +2.1% | 0 | 0 | -10.8% | 4 |
| latest print Q4 2019 (2020-01-31 to 2020-04-24) | 13 | +6.5% | -6.8% to +20.9% | 0 | 0 | -12.3% | 0 |
| latest print Q1 2020 (2020-05-01 to 2020-07-24) | 13 | -1.3% | -14.5% to +7.2% | 0 | 0 | -22.9% | 0 |
| latest print Q2 2020 (2020-07-31 to 2020-10-23) | 13 | +9.4% | +3.1% to +41.8% | 2 | 4 | -8.7% | 4 |
| latest print Q3 2020 (2020-10-30 to 2020-12-31) | 10 | +39.3% | +22.2% to +50.6% | 7 | 10 | +17.4% | 10 |

- Three years (53 dates with one): 12 of 53 cleared, 18 beat SPY; range +14.6% to +75.1%
- One-year return, lowest and highest (%): -35.9 8.4; two-year excess over SPY (points): -78.3 31.4
- Two-year maximum drawdown, deepest and shallowest (%): -41.6 -26.6

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2021-01-08 to 2021-12-31) | 52 | +73.1% | +22.5% to +104.1% | 50 | 52 | +54.8% | 52 |
| FY20E $4.51 (FY19's) (2021-01-08 to 2021-01-29) | 4 | +33.4% | +22.5% to +40.3% | 2 | 4 | +22.3% | 4 |
| FY21E $10.29 (FY20's) (2021-02-03 to 2021-12-31) | 48 | +75.1% | +34.0% to +104.1% | 48 | 48 | +55.5% | 48 |
| latest print Q3 2020 (2021-01-08 to 2021-01-29) | 4 | +33.4% | +22.5% to +40.3% | 2 | 4 | +22.3% | 4 |
| latest print Q4 2020 (2021-02-03 to 2021-04-23) | 12 | +42.7% | +34.0% to +52.0% | 12 | 12 | +34.3% | 12 |
| latest print Q1 2021 (2021-04-30 to 2021-07-23) | 13 | +70.7% | +56.2% to +85.2% | 13 | 13 | +52.9% | 13 |
| latest print Q2 2021 (2021-07-30 to 2021-10-29) | 14 | +85.3% | +69.7% to +104.1% | 14 | 14 | +70.1% | 14 |
| latest print Q3 2021 (2021-11-04 to 2021-12-31) | 9 | +91.4% | +68.3% to +99.5% | 9 | 9 | +63.3% | 9 |

- Three years (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +76.8% to +166.4%
- One-year return, lowest and highest (%): -6.4 72.0; two-year excess over SPY (points): 17.5 104.5
- Two-year maximum drawdown, deepest and shallowest (%): -26.6 -19.2
