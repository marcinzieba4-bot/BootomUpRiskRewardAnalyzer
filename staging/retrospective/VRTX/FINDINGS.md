# VRTX: hindsight findings for all 565 dates (labels, never inputs)

**HINDSIGHT.** Nothing here may feed a fact sheet, a builder, a rule or another ticker's models. The three parts below were written after their
own ranges were built, validated and committed; joining them changed no figure.

| Range | Dates | CHEAP / FAIR / RICH | Basis |
| --- | ---: | --- | --- |
| 2012-02-03 to 2013-12-31 | 101 | 43 / 7 / 51 | 2011's $0.14, by the owner's exception |
| 2018-02-02 to 2021-12-31 | 205 | 135 / 20 / 50 | the rule; 2017 the first anchor |
| 2022-01-07 to 2026-12-18 | 259 | 140 / 84 / 35 | the rule |

Don't pool the first range with the others: its dates exist only by the exception, and its history, signals and thresholds differ.

# VRTX 2012-2013: what happened after each call (HINDSIGHT)

Labels only. Nothing here may feed a fact sheet, a builder or a rule. Computed on 2026-12-22 from Yahoo prices, after the models, the README
section and the firewall result were committed. Tables: `python3 retro/generators/vrtx/findings_tables.py 2012,2013`.

**All 101 dates rest on the owner's exception:** 2011's $0.14 is used although the one-off test excludes it (retro/README.md, "VRTX
2008-2013"). By the unamended rule none of them would exist.

## Result: the classes did not separate good dates from bad ones

Two-year total return from each date, against a 15%-a-year hurdle (32.2% over two years) and SPY:

| Class | Dates | Median | Range | Cleared the hurdle | Beat SPY | Call held |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| CHEAP | 43 | +95.6% | +29.0% to +203.4% | 41 | 41 | 41 |
| FAIR | 7 | +9.5% | +4.9% to +66.4% | 2 | 2 | 0 |
| RICH | 51 | +70.0% | +35.7% to +158.7% | 51 | 51 | 0 |
| All | 101 | +78.1% | +4.9% to +203.4% | 94 | 94 | 41 |

- **RICH was wrong on all 51 dates.** Two are from autumn 2012. From 2013-01-31 on, every date is RICH and AVOID, on a falling revenue
  guide and a P/E of 320 to 632. The stock returned between 35.7% and 158.7% over the next two years.
- **CHEAP looks good only because almost everything rose.** It cleared the hurdle on 41 of 43 dates, against 94 of 101 for all dates and 51 of
  51 for RICH.
- **The misses are clustered.** All seven dates below the hurdle are from May and June 2012, just after the stock rose from about $37 to about
  $60: five FAIR and two CHEAP.
- **Three years on, 2013 looks different.** All 48 dates of 2012 cleared the three-year hurdle, but only 13 of the 53 dates of 2013 did.

## How much this is worth

Very little as evidence about the method.

- The dates overlap: 101 weekly starts in under two years of one stock are close to one observation.
- One $0.14 year carries every P/E, so the classes follow the price and the revenue guide, not earnings.
- Drug development results moved this stock, and the method does not read them.

Hypothesis for other tickers, not a rule: a company priced on its pipeline, with one small positive year, may be outside what a P/E method can
classify. That is also what the refusal rule says.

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

# VRTX 2022-2026: hindsight findings (labels, never inputs)

**HINDSIGHT.** The same labels for the 259 models of "VRTX 2022-2026" (retro/README.md), computed after the build, validation, README part and
firewall result were committed and pushed. 155 dates have a two-year horizon (to 2024-12-20) and 103 have three years; 2025 and 2026 have none.
Prices to 2026-12-22. Tables from `retro/generators/vrtx/findings_tables.py 2022,2023,2024,2025,2026`.

## Summary, 2022-2026

| Class | Dates with 2 years | Median 2-year return | Cleared 15%/yr | Beat SPY | Dates with 1 year | Median 1-year return | Beat SPY |
|---|---:|---:|---:|---:|---:|---:|---:|
| CHEAP | 108 | +48.4% | 75 | 54 | 124 | +27.9% | 95 |
| FAIR | 34 | +10.4% | 0 | 0 | 54 | +1.8% | 13 |
| RICH | 13 | +9.2% | 0 | 0 | 29 | -11.8% | 0 |

- **CHEAP worked in 2022 and faded in 2023.** All 52 dates of 2022 cleared the 15% a year hurdle. In 2023 it was 23 of 51, nearly all before August.
- **Above CHEAP, nothing cleared.** None of the 34 FAIR and 13 RICH dates with two years cleared the hurdle or beat SPY.
- **Over one year the classes are in order,** CHEAP above FAIR above RICH, and no RICH date beat SPY.
- **The legacy tier said BUY on every date,** so it separated nothing.
- **Scenario landing after two years:** BASE on all 155.

The dates are overlapping windows on one stock: a handful of independent observations, not 259. The years also differ in class mix, so part of the
class effect is a year effect.

**Hypotheses only**, to test on other tickers or later dates, never to fold back:

- once a history that starts from a tiny first profit has several normal years, the class (a P/E and price measure) informs while the tier
  (which uses BULL's growth) does not;
- FAIR and RICH dates of a maturing growth company miss a 15% hurdle more often than its CHEAP ones.

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-12-30) | 52 | +65.2% | +37.7% to +90.7% | 52 | 39 | +44.9% | 52 |
| FY21E $10.29 (FY20's) (2022-01-07 to 2022-01-21) | 3 | +87.7% | +85.2% to +90.7% | 3 | 3 | +51.6% | 3 |
| FY22E $9.01 (FY21's) (2022-01-28 to 2022-12-30) | 49 | +63.8% | +37.7% to +89.6% | 49 | 36 | +44.5% | 49 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | +87.7% | +85.2% to +90.7% | 3 | 3 | +51.6% | 3 |
| latest print Q4 2021 (2022-01-28 to 2022-04-29) | 14 | +75.3% | +37.7% to +86.8% | 14 | 14 | +44.9% | 14 |
| latest print Q1 2022 (2022-05-06 to 2022-07-29) | 13 | +72.4% | +58.5% to +89.6% | 13 | 13 | +43.3% | 13 |
| latest print Q2 2022 (2022-08-05 to 2022-10-21) | 12 | +63.2% | +51.9% to +76.4% | 12 | 8 | +45.8% | 12 |
| latest print Q3 2022 (2022-10-28 to 2022-12-30) | 10 | +51.8% | +38.3% to +65.4% | 10 | 1 | +43.7% | 10 |

- Three years: 32 of 52 dates cleared, 25 beat SPY; range +30.2% to +108.6%
- One-year return, lowest and highest (%): 9.3 40.9; two-year excess over SPY (points): -19.1 84.6
- Two-year maximum drawdown, deepest and shallowest (%): -23.2 -11.9

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-29) | 51 | +29.6% | +7.0% to +74.1% | 23 | 14 | +34.7% | 23 |
| class FAIR, legacy tier BUY (2023-12-15 to 2023-12-15) | 1 | +11.0% | +11.0% to +11.0% | 0 | 0 | +7.6% | 0 |
| FY22E $9.01 (FY21's) (2023-01-06 to 2023-02-03) | 5 | +38.1% | +36.2% to +56.3% | 5 | 1 | +49.7% | 5 |
| FY23E $12.82 (FY22's) (2023-02-09 to 2023-12-29) | 47 | +26.5% | +7.0% to +74.1% | 18 | 13 | +33.2% | 18 |
| latest print Q3 2022 (2023-01-06 to 2023-02-03) | 5 | +38.1% | +36.2% to +56.3% | 5 | 1 | +49.7% | 5 |
| latest print Q4 2022 (2023-02-09 to 2023-04-28) | 12 | +60.9% | +44.2% to +74.1% | 12 | 12 | +54.1% | 12 |
| latest print Q1 2023 (2023-05-03 to 2023-07-28) | 13 | +30.2% | +26.5% to +44.7% | 5 | 1 | +35.3% | 5 |
| latest print Q2 2023 (2023-08-03 to 2023-11-03) | 14 | +13.1% | +7.0% to +32.9% | 1 | 0 | +30.5% | 1 |
| latest print Q3 2023 (2023-11-08 to 2023-12-29) | 8 | +20.1% | +8.6% to +26.2% | 0 | 0 | +25.5% | 0 |

- Three years: 16 of 51 dates cleared, 0 beat SPY; range +22.4% to +73.8%
- One-year return, lowest and highest (%): -2.0 49.7; two-year excess over SPY (points): -52.1 25.3
- Two-year maximum drawdown, deepest and shallowest (%): -29.1 -23.2

### 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2024-01-05 to 2024-12-13) | 33 | +9.2% | -7.5% to +18.6% | 0 | 0 | +2.7% | 4 |
| class CHEAP, legacy tier BUY (2024-04-12 to 2024-12-20) | 5 | +10.0% | +5.7% to +32.1% | 0 | 1 | +11.5% | 1 |
| class RICH, legacy tier BUY (2024-08-02 to 2024-11-06) | 13 | +9.2% | -3.5% to +16.7% | 0 | 0 | -3.9% | 13 |
| FY23E $12.82 (FY22's) (2024-01-05 to 2024-02-02) | 5 | +7.8% | +1.5% to +11.1% | 0 | 0 | +3.7% | 0 |
| FY24E $13.89 (FY23's) (2024-02-07 to 2024-12-20) | 46 | +9.3% | -7.5% to +32.1% | 0 | 1 | -0.2% | 18 |
| latest print Q3 2023 (2024-01-05 to 2024-02-02) | 5 | +7.8% | +1.5% to +11.1% | 0 | 0 | +3.7% | 0 |
| latest print Q4 2023 (2024-02-07 to 2024-05-03) | 13 | +10.4% | +3.6% to +16.4% | 0 | 0 | +7.9% | 0 |
| latest print Q1 2024 (2024-05-08 to 2024-07-26) | 12 | -1.7% | -7.5% to +11.3% | 0 | 0 | -6.5% | 0 |
| latest print Q2 2024 (2024-08-02 to 2024-11-01) | 14 | +9.3% | -3.5% to +18.6% | 0 | 0 | -3.1% | 12 |
| latest print Q3 2024 (2024-11-06 to 2024-12-20) | 7 | +14.2% | +10.8% to +32.1% | 0 | 1 | +4.4% | 6 |

- Three years: none yet
- One-year return, lowest and highest (%): -21.8 25.0; two-year excess over SPY (points): -48.5 6.5
- Two-year maximum drawdown, deepest and shallowest (%): -29.1 -28.7
