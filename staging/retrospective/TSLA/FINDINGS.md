# TSLA 2008-2026: hindsight findings (labels, never inputs)

**HINDSIGHT.** Everything below uses prices after each as-of date (`outcome.json`). It labels the 49 models of "TSLA 2008-2021"
(retro/README.md), then those of "TSLA 2022-2026" and the years together, and was written after the build, validation outputs, README section and firewall result were committed and pushed.
Nothing here may feed a fact sheet, a builder, a rule or another ticker's models; a rule changed because of it would be a new method
version with a full re-run.

Coverage on 2026-12-23: 49 of 49 dates have one-, two- and three-year outcomes. Tables from `retro/generators/tsla/findings_tables.py 2021`
(its medians take the upper of the two middle values; the summary uses plain medians).

## Summary of 2021

- **No date cleared the 15%/yr hurdle over two years,** whatever its label, and 11 of 49 beat SPY.
- **RICH held on all 18 dates:** median -29.4% over two years, none ahead of SPY.
- **CHEAP and BUY did not pay.** The 6 CHEAP dates returned a median +0.1% over two years (3 beat SPY), the 25 BUY dates +1.3% (11 beat SPY).
  They lost less than the RICH dates, so the ranking was right and the level wrong.
- **The window decides the holding period.** Every date sat through a drawdown of about 73% within two years. Over three years 1 of 49 cleared the
  hurdle and beat SPY (2021-12-17, +54.4%).
- **Scenario landing (two years):** BEAR 29, BASE 20, none at BULL or XBULL.

Hypotheses only (to test on other tickers or later dates, never to fold back):
- a window made only of the re-rated years gives a "median multiple" that is no floor: with one year of thin earnings, CHEAP says cheaper than the
  last few months, not cheap;
- BASE taken from a rebound quarter (+98% against a quarter with plants shut) carried the BUY tier through the autumn of 2021.

The 49 dates overlap and cover eleven months of one stock: this is closer to one observation than to 49.

## 2021 (49 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-29 to 2021-11-05) | 6 | -27.6% | -46.0% to -12.6% | 0 | 0 | -7.3% | 6 |
| class FAIR, legacy tier WATCHLIST (2021-03-05 to 2021-03-05) | 1 | -0.8% | -0.8% to -0.8% | 0 | 0 | +19.7% | 1 |
| class RICH, legacy tier WATCHLIST (2021-03-12 to 2021-12-31) | 9 | -29.5% | -44.2% to -25.0% | 0 | 0 | -39.5% | 9 |
| class RICH, legacy tier ACCUMULATE (2021-03-19 to 2021-04-23) | 3 | -25.0% | -32.1% to -17.5% | 0 | 0 | -9.6% | 3 |
| class FAIR, legacy tier ACCUMULATE (2021-03-26 to 2021-12-17) | 5 | -18.0% | -30.1% to -5.9% | 0 | 0 | -0.1% | 2 |
| class FAIR, legacy tier BUY (2021-04-28 to 2021-10-15) | 19 | +1.3% | -29.0% to +31.0% | 0 | 8 | -9.1% | 13 |
| class CHEAP, legacy tier BUY (2021-05-14 to 2021-06-18) | 6 | +7.2% | -14.5% to +25.4% | 0 | 3 | +5.1% | 3 |
| FY21E $0.64 (FY20's) (2021-01-29 to 2021-12-31) | 49 | -10.6% | -46.0% to +31.0% | 0 | 11 | -9.1% | 37 |
| latest print Q4 2020 (2021-01-29 to 2021-04-23) | 13 | -20.0% | -33.1% to -0.8% | 0 | 0 | -0.1% | 12 |
| latest print Q1 2021 (2021-04-28 to 2021-07-23) | 13 | +14.6% | -29.0% to +31.0% | 0 | 8 | -0.7% | 5 |
| latest print Q2 2021 (2021-07-28 to 2021-10-15) | 12 | +0.5% | -10.6% to +23.5% | 0 | 3 | -15.0% | 11 |
| latest print Q3 2021 (2021-10-22 to 2021-12-31) | 11 | -30.1% | -46.0% to -18.5% | 0 | 0 | -39.5% | 9 |

# TSLA 2022-2026

Coverage on 2026-12-23 (completed closes to 2026-12-21; Yahoo gives none for 12-22): of the 259 dates, 155 have a two-year outcome (to 2024-12-20), 207 a one-year one (to 2025-12-19) and 102 a
three-year one. The 104 dates from 2024-12-27 on are not scored over two years. Tables from `retro/generators/tsla/findings_tables.py 2022,2023,2024`.

- **CHEAP was right or wrong by the year, not by the label.** The model said CHEAP on every date from 2022-01-07 to 2024-11-01. In 2022 it held on 8 of 52 (only from
  2022-11-11, below $200), in 2023 on 41 of 52, in 2024 on all 44.
- **2022 repeats 2021's error.** At $650 to $1,085 (before the split) CHEAP meant cheaper than a window made of 2020 and 2021. The median two-year return was -25.2%.
- **The late-2022 low was the opportunity.** The 11 dates on the Q3 2022 print returned a median +85.2% over two years, and 8 cleared the hurdle.
- **2023's 11 misses** sit in March 2023 and from June to early August 2023, where the later price rise did not reach the hurdle or SPY.
- **BUY said nothing.** Every one of the 156 dates of 2023, 2024 and 2025 is a BUY, because BULL and XBULL carry the growth from FY2020's $0.21. BULL and XBULL were never the nearest scenario: the
  two-year price landed nearest BEAR on 92 dates and BASE on 63.
- **RICH and FAIR (from 2024-11-08) are mostly unscored.** Over one year the 11 FAIR dates of 2025 (January, March and April) returned a median +38.3% (7 beat SPY), the 40 RICH dates +4.5% (9 beat SPY).

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier WATCHLIST (2022-01-07 to 2022-01-14) | 2 | -30.6% | -37.4% to -30.6% | 0 | 0 | -35.9% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2022-01-21 to 2022-01-21) | 1 | -32.6% | -32.6% to -32.6% | 0 | 0 | -29.1% | 0 |
| class CHEAP, legacy tier BUY (2022-01-28 to 2022-12-30) | 49 | -24.9% | -57.6% to +249.7% | 8 | 8 | -17.2% | 8 |
| FY21E $0.64 (FY20's) (2022-01-07 to 2022-01-21) | 3 | -32.6% | -37.4% to -30.6% | 0 | 0 | -35.9% | 0 |
| FY22E $4.90 (FY21's) (2022-01-28 to 2022-08-19) | 30 | -31.0% | -57.6% to +5.2% | 0 | 0 | -21.1% | 0 |
| FY22E $1.633 (FY21's) (2022-08-26 to 2022-12-30) | 19 | +14.9% | -27.8% to +249.7% | 8 | 8 | +1.1% | 8 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | -32.6% | -37.4% to -30.6% | 0 | 0 | -35.9% | 0 |
| latest print Q4 2021 (2022-01-28 to 2022-04-14) | 12 | -35.0% | -51.5% to -28.9% | 0 | 0 | -21.9% | 0 |
| latest print Q1 2022 (2022-04-22 to 2022-07-15) | 13 | -25.2% | -57.6% to +5.2% | 0 | 0 | -11.5% | 0 |
| latest print Q2 2022 (2022-07-22 to 2022-10-14) | 13 | -21.9% | -34.2% to +8.0% | 0 | 0 | -26.0% | 0 |
| latest print Q3 2022 (2022-10-21 to 2022-12-30) | 11 | +85.2% | +2.1% to +249.7% | 8 | 8 | +17.8% | 8 |

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-29) | 52 | +70.8% | +7.1% to +263.6% | 40 | 33 | +37.7% | 41 |
| FY22E $1.633 (FY21's) (2023-01-06 to 2023-01-20) | 3 | +229.5% | +219.7% to +263.6% | 3 | 3 | +92.1% | 3 |
| FY23E $3.62 (FY22's) (2023-01-27 to 2023-12-29) | 49 | +64.8% | +7.1% to +123.2% | 37 | 30 | +33.1% | 38 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | +229.5% | +219.7% to +263.6% | 3 | 3 | +92.1% | 3 |
| latest print Q4 2022 (2023-01-27 to 2023-04-14) | 12 | +46.2% | +27.0% to +123.2% | 8 | 7 | +36.4% | 9 |
| latest print Q1 2023 (2023-04-21 to 2023-07-14) | 13 | +37.8% | +7.1% to +89.9% | 8 | 7 | +33.1% | 8 |
| latest print Q2 2023 (2023-07-21 to 2023-10-13) | 13 | +45.3% | +21.8% to +77.3% | 10 | 5 | +26.7% | 10 |
| latest print Q3 2023 (2023-10-20 to 2023-12-29) | 11 | +87.5% | +74.5% to +118.2% | 11 | 11 | +49.3% | 11 |

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-11-01) | 44 | +105.1% | +38.3% to +172.4% | 44 | 44 | +91.5% | 44 |
| class FAIR, legacy tier BUY (2024-11-08 to 2024-12-20) | 6 | +11.5% | -6.6% to +21.7% | 0 | 0 | +14.1% | 3 |
| class RICH, legacy tier BUY (2024-12-13 to 2024-12-13) | 1 | -20.0% | -20.0% to -20.0% | 0 | 0 | -10.3% | 1 |
| FY23E $3.62 (FY22's) (2024-01-05 to 2024-01-19) | 3 | +105.1% | +90.2% to +106.2% | 3 | 3 | +63.7% | 3 |
| FY24E $4.30 (FY23's) (2024-01-26 to 2024-12-20) | 48 | +75.7% | -20.0% to +172.4% | 41 | 41 | +89.0% | 45 |
| latest print Q3 2023 (2024-01-05 to 2024-01-19) | 3 | +105.1% | +90.2% to +106.2% | 3 | 3 | +63.7% | 3 |
| latest print Q4 2023 (2024-01-26 to 2024-04-19) | 13 | +115.6% | +98.6% to +172.4% | 13 | 13 | +109.5% | 13 |
| latest print Q1 2024 (2024-04-25 to 2024-07-19) | 13 | +120.3% | +56.4% to +154.3% | 13 | 13 | +118.9% | 13 |
| latest print Q2 2024 (2024-07-25 to 2024-10-18) | 13 | +58.7% | +42.1% to +75.7% | 13 | 13 | +84.0% | 13 |
| latest print Q3 2024 (2024-10-25 to 2024-12-20) | 9 | +11.5% | -20.0% to +60.6% | 2 | 2 | +14.1% | 6 |

## Across 2021-2026

Hindsight. Tables from `python3 retro/tools/all_years_summary.py TSLA --tables` (plain medians); `--check` proves they match the archive. 204 of 308 dates have a two-year outcome.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 154 | 96 (62%) | 51% | +51.4% | +14.1 | 57% |
| FAIR | 31 | 19 (61%) | 21% | +0.2% | -6.2 | 26% |
| RICH | 19 | 19 (100%) | 49% | -29.4% | -34.0 | 0% |
| All | 204 | 134 (66%) |  | +24.4% | -2.4 | 47% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2021 | 580.88-1222.09 | 6/25/18 | -10.6% | -11.2 | 0 | 37 of 49 |
| 2022 | 123.15-1084.59 | 52/0/0 | -25.2% | -57.5 | 8 | 8 of 52 |
| 2023 | 113.06-281.38 | 52/0/0 | +69.3% | +17.2 | 40 | 41 of 52 |
| 2024 | 147.05-436.23 | 44/6/1 | +90.2% | +40.1 | 44 | 48 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 177 | +37.8% | +5.1 | 54% |
| tier ACCUMULATE | 9 | -18.5% | -23.3 | 0% |
| tier WATCHLIST | 12 | -30.1% | -33.6 | 0% |
| tier AVOID | 6 | -30.2% | -38.0 | 0% |
| price below the EPP floor | 50 | +76.4% | +25.7 | 74% |
| price above the EPP floor | 154 | +1.1% | -13.8 | 38% |
| CHEAP on the highest EPS of the history | 132 | +51.4% | +14.1 | 58% |
| CHEAP on a lower EPS | 22 | +47.8% | -6.4 | 50% |
| label holds in every robustness variant | 176 | +38.0% | +5.0 | 53% |
| label changes in some variant | 28 | -22.1% | -25.3 | 11% |

- **The price state added a little.** CHEAP was right on 62% of its dates against 51% for calling every date CHEAP. RICH was right on all 19 scored dates, but these are one episode (2021) plus one date.
- **The entry price and the P/E percentile ranked the outcome in every one of the four scored years** (-0.91 and -0.77 over all dates). The proxy composite ranked it the wrong way in three of four:
  the operating signals were best when the stock was dearest. The adjusted gap, which mixes both, ranked nothing (+0.01).
- **Below the panic floor (EPP) was the best group:** 50 dates, median +76.4%, 43 over the hurdle, 37 ahead of SPY. All 50 fall between 2022-11-18 and 2023-12-29, so it is one low, not 50.
- **Tiers ran in the right order** (BUY above the other three), but BUY covers 177 of 204 dates and AVOID six.
- **FY2023's tax benefit decided nothing before November 2024.** The dates it moves fall from 2024-11-08 on and are mostly not scored yet.

Hypotheses only (to test on other tickers or later dates, never to fold back):
- after a first profitable year, ratio B and its tier need several years of history before they carry information; the class, driven by the gap, recovers sooner;
- for a stock re-rated in the first year of its window, distance below the EPP floor separates better than CHEAP does;
- when the tier says BUY and the class says RICH, as on 47 dates of 2024-2026, the class is the one to test first.

The dates overlap week by week and describe one stock with one crash and one recovery: read them as a handful of observations.
