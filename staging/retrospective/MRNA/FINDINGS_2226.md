# MRNA 2022-2026: hindsight findings (labels, never inputs)

**HINDSIGHT.** Everything below uses prices after each as-of date (`outcome.json`). It is a label set for the 249 models of
"MRNA 2022-2026" (retro/README.md), written after the build, validation outputs, README section and firewall result were committed and
pushed. Nothing here may feed a fact sheet, a builder, a rule or another ticker's models; a rule changed because of it would be a new
method version with a full re-run. MRNA had no earlier outcome or finding to open.

Coverage on 2026-12-01: 249 of 249 dates have an outcome; 145 have a two-year horizon (2022-02-25 to 2024-11-29), the 2025 dates a
one-year one. Tables from `retro/generators/mrna/findings_tables.py 2022,2023,2024`.

## Summary

- **2022-2023: every class lost.** The stock fell about 75-85% over two years from every 2022-2023 date; none cleared the hurdle or beat
  SPY. CHEAP (35 dates of 2022, on FY21's $28.29, the peak year) returned a median -33.9% over two years: the anchor was a pandemic peak
  the earnings never returned to. RICH (2022-11-18 to 2024-08-30, on FY22's $20.12) returned -75.7% (2023) and -52.1% (2024): the call
  "held", but as a relative label only.
- **Late 2024 and 2025: CHEAP paid.** The 9 CHEAP dates of October-November 2024 returned a median +305.9% over two years (all cleared,
  all beat SPY), and the 48 CHEAP dates of 2025 a median +98.6% over one year (45 beat SPY), from prices under the EPP floor.
- **Scenario landing (two years):** BEAR 92, BASE 37, BULL 1, XBULL 15 of 145.

Hypotheses only (to test on other tickers or later dates, never to fold back): an anchor that is a one-off peak year (a pandemic
product) makes the first "cheap" reads wrong until the price falls below the floor that same anchor sets; the classes turned right only
once the price had fallen far below that floor.

## 2022 (45 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-02-25 to 2022-10-28) | 35 | -33.9% | -63.7% to +16.9% | 0 | 0 | -26.2% | 0 |
| class FAIR, legacy tier BUY (2022-08-04 to 2022-11-11) | 3 | -66.2% | -75.0% to -55.4% | 0 | 0 | -43.2% | 0 |
| class RICH, legacy tier BUY (2022-11-18 to 2022-12-30) | 5 | -75.7% | -78.2% to -74.3% | 0 | 0 | -46.9% | 5 |
| class RICH, legacy tier ACCUMULATE (2022-12-16 to 2022-12-16) | 1 | -78.4% | -78.4% to -78.4% | 0 | 0 | -51.6% | 1 |
| class RICH, legacy tier WATCHLIST (2022-12-23 to 2022-12-23) | 1 | -80.1% | -80.1% to -80.1% | 0 | 0 | -53.5% | 1 |
| FY22E $28.29 (FY21's) (2022-02-25 to 2022-12-30) | 45 | -40.2% | -80.1% to +16.9% | 0 | 0 | -29.4% | 7 |
| latest print Q4 2021 (2022-02-25 to 2022-04-29) | 10 | -33.5% | -41.7% to -17.0% | 0 | 0 | -26.2% | 0 |
| latest print Q1 2022 (2022-05-05 to 2022-07-29) | 13 | -8.9% | -33.9% to +16.9% | 0 | 0 | -26.9% | 0 |
| latest print Q2 2022 (2022-08-04 to 2022-10-28) | 13 | -49.8% | -63.7% to -38.4% | 0 | 0 | -25.8% | 0 |
| latest print Q3 2022 (2022-11-04 to 2022-12-30) | 9 | -75.7% | -80.1% to -66.2% | 0 | 0 | -46.9% | 7 |
3y (45 dates with one): 0 of 45 cleared, 0 beat SPY; range -86.8% to -75.6%
1y range -59.1 4.9 excess 2y -139.7 -17.8
drawdown -82.5 -66.9

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2023-01-06 to 2023-01-06) | 1 | -76.4% | -76.4% to -76.4% | 0 | 0 | -49.8% | 1 |
| class RICH, legacy tier ACCUMULATE (2023-01-13 to 2023-11-10) | 3 | -78.0% | -81.7% to -64.7% | 0 | 0 | -54.0% | 3 |
| class RICH, legacy tier WATCHLIST (2023-01-20 to 2023-10-27) | 2 | -62.9% | -82.4% to -62.9% | 0 | 0 | -54.4% | 2 |
| class FAIR, legacy tier BUY (2023-02-03 to 2023-02-17) | 3 | -80.2% | -81.2% to -78.9% | 0 | 0 | -50.0% | 0 |
| class RICH, legacy tier AVOID (2023-02-24 to 2023-12-29) | 43 | -75.7% | -84.1% to -63.2% | 0 | 0 | -59.3% | 43 |
| FY22E $28.29 (FY21's) (2023-01-06 to 2023-02-17) | 7 | -80.2% | -82.4% to -76.4% | 0 | 0 | -50.4% | 4 |
| FY23E $20.12 (FY22's) (2023-02-24 to 2023-12-29) | 45 | -75.5% | -84.1% to -62.9% | 0 | 0 | -59.2% | 45 |
| latest print Q3 2022 (2023-01-06 to 2023-02-17) | 7 | -80.2% | -82.4% to -76.4% | 0 | 0 | -50.4% | 4 |
| latest print Q4 2022 (2023-02-24 to 2023-04-28) | 10 | -78.9% | -84.1% to -74.0% | 0 | 0 | -47.6% | 10 |
| latest print Q1 2023 (2023-05-05 to 2023-07-28) | 13 | -78.3% | -80.1% to -71.4% | 0 | 0 | -55.5% | 13 |
| latest print Q2 2023 (2023-08-04 to 2023-10-27) | 13 | -74.5% | -79.2% to -62.9% | 0 | 0 | -65.1% | 13 |
| latest print Q3 2023 (2023-11-03 to 2023-12-29) | 9 | -67.6% | -69.7% to -63.2% | 0 | 0 | -62.3% | 9 |
3y (47 dates with one): 10 of 52 cleared, 8 beat SPY; range -80.2% to +258.1%
1y range -59.6 32.0 excess 2y -136.9 -110.2
drawdown -86.6 -81.0

## 2024 (48 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-08-30) | 35 | -52.1% | -71.9% to +78.3% | 2 | 2 | -69.0% | 33 |
| class RICH, legacy tier WATCHLIST (2024-09-06 to 2024-09-06) | 1 | +99.7% | +99.7% to +99.7% | 1 | 1 | -32.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2024-09-13 to 2024-09-27) | 3 | +134.5% | +110.9% to +202.5% | 3 | 3 | -18.7% | 0 |
| class CHEAP, legacy tier BUY (2024-10-04 to 2024-11-29) | 9 | +305.9% | +215.6% to +506.2% | 9 | 9 | +37.3% | 9 |
| FY23E $20.12 (FY22's) (2024-01-05 to 2024-02-16) | 7 | -56.4% | -71.0% to -52.0% | 0 | 0 | -70.9% | 7 |
| FY24E $20.12 (FY22's) (2024-02-23 to 2024-11-29) | 41 | -43.6% | -71.9% to +506.2% | 15 | 15 | -67.3% | 35 |
| latest print Q3 2023 (2024-01-05 to 2024-02-16) | 7 | -56.4% | -71.0% to -52.0% | 0 | 0 | -70.9% | 7 |
| latest print Q4 2023 (2024-02-23 to 2024-04-26) | 10 | -49.4% | -53.5% to -43.6% | 0 | 0 | -69.0% | 10 |
| latest print Q1 2024 (2024-05-03 to 2024-07-26) | 13 | -55.7% | -71.9% to -32.6% | 0 | 0 | -72.1% | 13 |
| latest print Q2 2024 (2024-08-02 to 2024-11-01) | 14 | +134.5% | -36.7% to +305.9% | 11 | 11 | -18.7% | 8 |
| latest print Q3 2024 (2024-11-08 to 2024-11-29) | 4 | +442.8% | +374.3% to +506.2% | 4 | 4 | +112.3% | 4 |
3y: none yet
1y range -84.2 -32.8 excess 2y -121.1 474.8
drawdown -86.6 -53.0
1y 2022 CHEAP: 35 dates, median -14.5%, beat SPY 5
1y 2022 FAIR: 3 dates, median -51.1%, beat SPY 0
1y 2022 RICH: 7 dates, median -55.5%, beat SPY 0
1y 2023 FAIR: 3 dates, median -47.0%, beat SPY 0
1y 2023 RICH: 49 dates, median -30.7%, beat SPY 1
1y 2024 CHEAP: 13 dates, median -42.3%, beat SPY 0
1y 2024 RICH: 39 dates, median -69.0%, beat SPY 0
1y 2025 CHEAP: 48 dates, median +98.6%, beat SPY 45
