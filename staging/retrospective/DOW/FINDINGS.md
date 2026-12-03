# DOW 2019-07-26 to 2021-12-31: findings (HINDSIGHT)

**Hindsight.** Everything below comes from `outcome.json` (labels), computed after the build, validation, README section and firewall
were committed and pushed. These are hypotheses for the live model, never inputs: nothing here may feed `retro/facts/DOW.json`,
`retro/build_dow.py`, the engine or any rule (retro/README.md, "The one rule"). Tables: `retro/generators/dow/findings_tables.py
2019,2020,2021`. Every date has a 2-year and a 3-year horizon. One stock's point returns depend on where the price happened to be;
read the m12-24 average-price column first.

## What the series says

- **2019 (RICH on all 23 dates, legacy tier AVOID).** RICH came from BASE, the latest quarter's net sales decline (-13.9%, -14.8%), not
  from the multiple (12-14x FY18's $3.80, near the short window's median). The 2-year median was +34.6% and the m12-24 average +22.7%,
  but only 3 of 23 beat SPY, and 1 of 23 cleared the hurdle over 3 years. Every date went through a drawdown of about 60% (March 2020)
  inside the two years. The call held on 11 of 23 dates.
- **2020: the calls missed the rebound.** The class stayed RICH through the COVID-19 low, because BASE was the latest quarter's decline (to
  -24.1% on Q2 2020) and BULL took BASE's rate in a one-year history. The only CHEAP date (2020-03-13, $25.69) returned +158.9% over two
  years; the RICH dates of March to May 2020 returned +112% to +150%. The dates after the Q4 2019 and Q1 2020 prints (25 dates) cleared
  the hurdle on 24 and held the call on 1. RICH was right only after the recovery was priced: the Q3 2020 print's dates returned a median
  +3.3%, and the call held on 10 of 11.
- **2021: CHEAP on the recovery quarters was wrong.** From the Q2 2021 print BASE took +66.2% and +52.8% (net sales growth on 2020's
  depressed quarters), and the class turned CHEAP on 24 dates. Those dates returned a median of -2.0% over two years (m12-24 average
  -8.8%), cleared the hurdle on none, and beat SPY on 7. No 2021 date of any class cleared the hurdle at 2 or 3 years. The RICH dates of
  early 2021 held the call on 16 of 21.
- **Scenario landings** (2-year): BEAR 78, XBULL 37, BASE 9, BULL 4. The rebound from March 2020 put the 2020 dates in XBULL; the
  2019 and 2021 dates landed in BEAR.
- **Profile drift:** the live profile today reads Dow as CYCLICAL ("commodity chemicals at trough earnings"); every built date read
  DURABLE, as no filing of the range called the business cyclical.

## Hypotheses (to test on other tickers and periods, never to fold back here)

1. **The latest quarter's revenue growth is a poor BASE for a commodity producer at a cycle turn.** It read the trough quarters as the
   future in 2020 (RICH at the low) and the recovery quarters as the future in 2021 (CHEAP at the peak). A test: on cyclical names with
   no guide, compare the latest-quarter BASE with a multi-year revenue median.
2. **A one-year history turns BULL into BASE.** With no EPS CAGR to measure, a negative BASE left no upside in any scenario (Ratio B
   infinite). This is the bounds rule working as written; its effect on newly listed cyclicals is worth a cross-ticker look (CTVA, LYB).
3. **The FY2019 exclusion mattered more than the EPS basis.** Read at its pro forma Operating EPS, FY2019 moves 32 classes. On these
   outcomes that would have moved most of the 2021 CHEAP dates to FAIR. That reading is hindsight and is not adopted.

## Tables

```

## 2019 (23 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-07-26 to 2019-12-27) | 23 | +34.6% | +8.2% to +66.2% | 12 | 3 | +22.7% | 11 |
| FY19E $3.80 (FY18's) (2019-07-26 to 2019-12-27) | 23 | +34.6% | +8.2% to +66.2% | 12 | 3 | +22.7% | 11 |
| latest print Q2 2019 (2019-07-26 to 2019-10-18) | 13 | +40.8% | +28.1% to +66.2% | 12 | 3 | +26.4% | 1 |
| latest print Q3 2019 (2019-10-25 to 2019-12-27) | 10 | +17.0% | +8.2% to +27.4% | 0 | 0 | +14.3% | 10 |
3y (23 dates with one): 1 of 23 cleared, 1 beat SPY; range +3.7% to +57.3%
1y range -8.9 18.9 excess 2y -40.8 5.2
drawdown -60.7 -59.9

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 46 | +28.9% | -0.5% to +123.7% | 22 | 23 | +26.5% | 21 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-03-13) | 1 | +158.9% | +158.9% to +158.9% | 1 | 1 | +138.1% | 1 |
| class RICH, legacy tier BUY (2020-03-20 to 2020-04-03) | 3 | +147.8% | +146.1% to +149.5% | 3 | 3 | +118.6% | 0 |
| class RICH, legacy tier WATCHLIST (2020-05-01 to 2020-05-08) | 2 | +114.2% | +112.5% to +114.2% | 2 | 2 | +80.6% | 0 |
| class RICH, legacy tier ACCUMULATE (2020-05-15 to 2020-05-15) | 1 | +118.0% | +118.0% to +118.0% | 1 | 1 | +82.5% | 0 |
| FY19E $3.80 (FY18's) (2020-01-03 to 2020-01-24) | 4 | +24.4% | +19.2% to +28.3% | 0 | 0 | +18.5% | 4 |
| FY20E $3.80 (FY18's) (2020-01-30 to 2020-12-31) | 49 | +36.6% | -0.5% to +158.9% | 29 | 30 | +36.0% | 18 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +24.4% | +19.2% to +28.3% | 0 | 0 | +18.5% | 4 |
| latest print Q4 2019 (2020-01-30 to 2020-04-24) | 13 | +84.0% | +35.4% to +158.9% | 13 | 11 | +67.1% | 1 |
| latest print Q1 2020 (2020-05-01 to 2020-07-17) | 12 | +65.2% | +26.3% to +118.0% | 11 | 12 | +52.7% | 0 |
| latest print Q2 2020 (2020-07-24 to 2020-10-16) | 13 | +13.0% | +1.3% to +43.2% | 5 | 6 | +26.5% | 7 |
| latest print Q3 2020 (2020-10-23 to 2020-12-31) | 11 | +3.3% | -0.5% to +16.7% | 0 | 1 | +3.1% | 10 |
3y (53 dates with one): 14 of 53 cleared, 28 beat SPY; range +6.2% to +136.7%
1y range 1.5 161.3 excess 2y -32.5 98.7
drawdown -58.8 -25.6

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-06-11) | 21 | -4.6% | -19.3% to +24.4% | 0 | 5 | -13.4% | 16 |
| class RICH, legacy tier WATCHLIST (2021-04-23 to 2021-04-30) | 2 | -2.6% | -4.0% to -2.6% | 0 | 0 | -12.5% | 2 |
| class FAIR, legacy tier WATCHLIST (2021-06-18 to 2021-07-02) | 3 | -7.3% | -10.0% to -5.2% | 0 | 0 | -17.5% | 3 |
| class FAIR, legacy tier ACCUMULATE (2021-07-09 to 2021-07-16) | 2 | -2.5% | -6.9% to -2.5% | 0 | 0 | -12.8% | 2 |
| class CHEAP, legacy tier BUY (2021-07-23 to 2021-12-31) | 24 | -2.0% | -8.9% to +10.6% | 0 | 7 | -8.8% | 7 |
| FY20E $3.80 (FY18's) (2021-01-08 to 2021-01-22) | 3 | +9.6% | +4.1% to +12.2% | 0 | 2 | -3.1% | 1 |
| FY21E $1.64 (FY20's) (2021-01-29 to 2021-12-31) | 49 | -4.0% | -19.3% to +24.4% | 0 | 10 | -12.9% | 29 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | +9.6% | +4.1% to +12.2% | 0 | 2 | -3.1% | 1 |
| latest print Q4 2020 (2021-01-29 to 2021-04-16) | 12 | +1.6% | -13.0% to +24.4% | 0 | 3 | -11.6% | 9 |
| latest print Q1 2021 (2021-04-23 to 2021-07-16) | 13 | -10.0% | -19.3% to -2.5% | 0 | 0 | -17.8% | 13 |
| latest print Q2 2021 (2021-07-23 to 2021-10-15) | 13 | -2.4% | -8.9% to +2.9% | 0 | 0 | -13.0% | 0 |
| latest print Q3 2021 (2021-10-22 to 2021-12-31) | 11 | -0.1% | -8.3% to +10.6% | 0 | 7 | -5.6% | 7 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -15.7% to +20.4%
1y range -20.2 21.1 excess 2y -22.9 11.5
drawdown -38.8 -38.5
landing {'BEAR': 78, 'XBULL': 37, 'BULL': 4, 'BASE': 9}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "CYCLICAL", "reviewed": "2026-09-22", "risk": 2, "why": "Dow: commodity chemicals at trough earnings;'}
2019-07-26 49.11 FY19E $3.80 (FY18's) Q2 2019 37.7 -12.1 32.2 21.6 15.7 -60.7 False BEAR
2019-08-02 45.6 FY19E $3.80 (FY18's) Q2 2019 46.5 -6.9 32.2 31.5 25.4 -60.7 False BEAR
2019-08-09 46.64 FY19E $3.80 (FY18's) Q2 2019 44.6 -10.9 32.2 31.0 23.5 -60.7 False BEAR
2019-08-16 44.51 FY19E $3.80 (FY18's) Q2 2019 54.8 -3.8 32.2 44.9 30.2 -60.7 False BEAR
2019-08-23 40.71 FY19E $3.80 (FY18's) Q2 2019 66.2 5.2 32.2 57.3 43.2 -60.7 False BEAR
2019-08-30 42.63 FY19E $3.80 (FY18's) Q2 2019 63.2 4.7 32.2 40.2 37.6 -60.7 False BEAR
2019-09-06 43.24 FY19E $3.80 (FY18's) Q2 2019 56.6 0.8 32.2 31.8 36.3 -60.7 False BEAR
2019-09-13 48.2 FY19E $3.80 (FY18's) Q2 2019 37.6 -14.5 32.2 16.7 22.7 -60.7 False BEAR
2019-09-20 48.21 FY19E $3.80 (FY18's) Q2 2019 28.1 -21.2 32.2 13.0 23.0 -60.7 True BEAR
2019-09-27 47.07 FY19E $3.80 (FY18's) Q2 2019 38.7 -15.0 32.2 10.9 26.4 -60.7 False BEAR
2019-10-04 45.34 FY19E $3.80 (FY18's) Q2 2019 40.8 -8.7 32.2 21.3 31.8 -60.7 False BEAR
2019-10-11 47.13 FY19E $3.80 (FY18's) Q2 2019 35.4 -15.1 32.2 11.1 27.2 -60.7 False BEAR
2019-10-18 47.96 FY19E $3.80 (FY18's) Q2 2019 34.6 -19.3 32.2 14.2 25.4 -60.7 False BEAR
2019-10-25 50.48 FY19E $3.80 (FY18's) Q3 2019 27.4 -27.4 32.2 11.4 19.5 -60.7 True BEAR
2019-11-01 52.31 FY19E $3.80 (FY18's) Q3 2019 20.5 -33.5 32.2 5.8 15.7 -60.7 True BEAR
2019-11-08 55.99 FY19E $3.80 (FY18's) Q3 2019 14.6 -40.8 32.2 3.7 8.5 -60.7 True BEAR
2019-11-15 54.86 FY19E $3.80 (FY18's) Q3 2019 19.4 -34.1 32.2 9.4 11.0 -60.3 True BEAR
2019-11-22 54.2 FY19E $3.80 (FY18's) Q3 2019 18.8 -35.2 32.2 10.6 12.5 -60.3 True BEAR
2019-11-29 53.37 FY19E $3.80 (FY18's) Q3 2019 17.0 -34.4 32.2 10.6 14.3 -60.2 True BEAR
2019-12-06 53.22 FY19E $3.80 (FY18's) Q3 2019 11.8 -37.5 32.2 11.7 14.6 -60.2 True BEAR
2019-12-13 53.28 FY19E $3.80 (FY18's) Q3 2019 10.6 -40.0 32.2 12.5 14.5 -60.2 True BEAR
2019-12-20 54.61 FY19E $3.80 (FY18's) Q3 2019 8.2 -37.2 32.2 6.3 11.7 -60.2 True BEAR
2019-12-27 54.83 FY19E $3.80 (FY18's) Q3 2019 12.1 -39.2 32.2 8.7 11.2 -59.9 True BEAR
2020-01-03 52.42 FY19E $3.80 (FY18's) Q3 2019 19.2 -32.5 32.2 13.4 16.4 -58.8 True BEAR
2020-01-10 51.5 FY19E $3.80 (FY18's) Q3 2019 24.3 -22.2 32.2 26.0 18.5 -58.8 True BEAR
2020-01-17 53.34 FY19E $3.80 (FY18's) Q3 2019 24.4 -19.1 32.2 23.4 14.4 -58.8 True BEAR
2020-01-24 48.49 FY19E $3.80 (FY18's) Q3 2019 28.3 -8.9 32.2 37.3 25.9 -55.7 True BEAR
2020-01-30 48.47 FY20E $3.80 (FY18's) Q4 2019 35.4 -2.9 32.2 36.9 26.1 -55.7 False BEAR
2020-02-07 48.03 FY20E $3.80 (FY18's) Q4 2019 36.4 -1.7 32.2 43.5 27.5 -55.4 False BEAR
2020-02-14 48.63 FY20E $3.80 (FY18's) Q4 2019 36.6 3.2 32.2 40.2 26.1 -54.9 False BEAR
2020-02-21 48.3 FY20E $3.80 (FY18's) Q4 2019 37.0 3.4 32.2 35.1 27.0 -54.5 False BEAR
2020-02-28 40.41 FY20E $3.80 (FY18's) Q4 2019 59.8 8.5 32.2 62.3 51.7 -47.5 False BEAR
2020-03-06 38.97 FY20E $3.80 (FY18's) Q4 2019 65.3 16.2 32.2 68.1 57.2 -43.5 False BEAR
2020-03-13 25.69 FY20E $3.80 (FY18's) Q4 2019 158.9 98.7 32.2 136.7 138.1 -25.6 True XBULL
2020-03-20 27.44 FY20E $3.80 (FY18's) Q4 2019 147.8 48.5 32.2 117.4 122.7 -25.6 False XBULL
2020-03-27 28.56 FY20E $3.80 (FY18's) Q4 2019 146.1 63.0 32.2 111.5 114.0 -25.6 False XBULL
2020-04-03 27.97 FY20E $3.80 (FY18's) Q4 2019 149.5 62.4 32.2 127.9 118.6 -25.6 False XBULL
2020-04-09 36.56 FY20E $3.80 (FY18's) Q4 2019 84.0 19.1 32.2 72.5 67.1 -25.6 False XBULL
2020-04-17 33.42 FY20E $3.80 (FY18's) Q4 2019 112.7 56.0 32.2 95.4 82.8 -25.6 False XBULL
2020-04-24 33.12 FY20E $3.80 (FY18's) Q4 2019 123.7 69.2 32.2 92.6 84.7 -25.6 False XBULL
2020-05-01 33.93 FY20E $3.80 (FY18's) Q1 2020 112.5 62.8 32.2 84.2 80.6 -25.6 False XBULL
2020-05-08 34.33 FY20E $3.80 (FY18's) Q1 2020 114.2 69.6 32.2 82.2 78.5 -25.6 False XBULL
2020-05-15 33.56 FY20E $3.80 (FY18's) Q1 2020 118.0 73.7 32.2 80.8 82.5 -25.6 False XBULL
2020-05-22 36.12 FY20E $3.80 (FY18's) Q1 2020 104.1 68.3 32.2 66.6 69.5 -25.6 False XBULL
2020-05-29 38.6 FY20E $3.80 (FY18's) Q1 2020 93.4 53.2 32.2 50.4 58.6 -25.6 False XBULL
2020-06-05 43.97 FY20E $3.80 (FY18's) Q1 2020 65.2 33.1 32.2 36.2 39.1 -25.6 False XBULL
2020-06-12 41.23 FY20E $3.80 (FY18's) Q1 2020 63.6 31.8 32.2 46.0 48.2 -25.6 False XBULL
2020-06-19 41.65 FY20E $3.80 (FY18's) Q1 2020 44.9 22.7 32.2 47.8 46.4 -25.6 False XBULL
2020-06-26 39.8 FY20E $3.80 (FY18's) Q1 2020 47.6 13.7 32.2 51.6 52.7 -28.0 False XBULL
2020-07-02 41.59 FY20E $3.80 (FY18's) Q1 2020 37.7 11.9 32.2 48.3 45.6 -28.0 False XBULL
2020-07-10 40.76 FY20E $3.80 (FY18's) Q1 2020 39.8 13.8 32.2 51.3 48.2 -28.5 False XBULL
2020-07-17 43.67 FY20E $3.80 (FY18's) Q1 2020 26.3 3.0 32.2 39.3 37.7 -31.0 False XBULL
2020-07-24 42.61 FY20E $3.80 (FY18's) Q2 2020 32.5 5.7 32.2 43.0 40.8 -31.0 False XBULL
2020-07-31 41.06 FY20E $3.80 (FY18's) Q2 2020 43.2 13.5 32.2 55.5 45.6 -31.0 False XBULL
2020-08-07 42.63 FY20E $3.80 (FY18's) Q2 2020 33.9 6.9 32.2 49.9 39.8 -31.0 False BEAR
2020-08-14 44.87 FY20E $3.80 (FY18's) Q2 2020 37.1 6.9 32.2 42.1 32.4 -31.0 False BEAR
2020-08-21 43.59 FY20E $3.80 (FY18's) Q2 2020 40.1 12.4 32.2 43.5 36.0 -31.0 False BEAR
2020-08-28 46.05 FY20E $3.80 (FY18's) Q2 2020 28.9 10.0 32.2 35.3 28.4 -31.0 False BEAR
2020-09-04 48.6 FY20E $3.80 (FY18's) Q2 2020 13.0 -4.9 32.2 31.0 21.2 -31.0 True BEAR
2020-09-11 49.85 FY20E $3.80 (FY18's) Q2 2020 12.6 -12.6 32.2 24.5 17.8 -31.5 True BEAR
2020-09-18 50.37 FY20E $3.80 (FY18's) Q2 2020 3.3 -16.9 32.2 22.7 16.1 -34.5 True BEAR
2020-09-25 46.04 FY20E $3.80 (FY18's) Q2 2020 7.5 -8.0 32.2 29.2 26.5 -38.1 True BEAR
2020-10-02 47.31 FY20E $3.80 (FY18's) Q2 2020 4.7 -5.8 32.2 26.2 22.5 -38.8 True BEAR
2020-10-09 49.36 FY20E $3.80 (FY18's) Q2 2020 1.3 -6.7 32.2 20.0 16.9 -38.8 True BEAR
2020-10-16 49.3 FY20E $3.80 (FY18's) Q2 2020 2.9 -3.5 32.2 18.8 16.5 -38.8 True BEAR
2020-10-23 48.53 FY20E $3.80 (FY18's) Q3 2020 8.1 -3.5 32.2 16.7 17.8 -38.8 True XBULL
2020-10-30 45.49 FY20E $3.80 (FY18's) Q3 2020 16.7 -6.1 32.2 24.7 25.2 -38.8 True XBULL
2020-11-06 48.23 FY20E $3.80 (FY18's) Q3 2020 13.3 2.4 32.2 19.7 17.7 -38.8 False XBULL
2020-11-13 51.97 FY20E $3.80 (FY18's) Q3 2020 13.0 -1.6 32.2 10.9 8.9 -38.8 True XBULL
2020-11-20 54.73 FY20E $3.80 (FY18's) Q3 2020 1.7 -13.1 32.2 9.8 3.1 -38.8 True XBULL
2020-11-27 55.4 FY20E $3.80 (FY18's) Q3 2020 1.9 -12.0 32.2 6.2 1.6 -38.8 True XBULL
2020-12-04 55.05 FY20E $3.80 (FY18's) Q3 2020 3.8 -9.4 32.2 9.9 2.2 -38.8 True XBULL
2020-12-11 54.0 FY20E $3.80 (FY18's) Q3 2020 3.3 -7.3 32.2 10.5 4.0 -38.8 True XBULL
2020-12-18 55.66 FY20E $3.80 (FY18's) Q3 2020 -0.5 -7.5 32.2 12.6 0.8 -38.8 True XBULL
2020-12-24 54.79 FY20E $3.80 (FY18's) Q3 2020 3.0 -4.0 32.2 15.9 2.2 -38.8 True XBULL
2020-12-31 55.5 FY20E $3.80 (FY18's) Q3 2020 0.9 -4.6 32.2 13.9 0.7 -38.8 True XBULL
2021-01-08 58.21 FY20E $3.80 (FY18's) Q3 2020 4.1 -0.8 32.2 9.1 -4.1 -38.8 True XBULL
2021-01-15 57.31 FY20E $3.80 (FY18's) Q3 2020 12.2 2.9 32.2 7.8 -2.7 -38.8 False XBULL
2021-01-22 57.5 FY20E $3.80 (FY18's) Q3 2020 9.6 3.1 32.2 7.8 -3.1 -38.8 False XBULL
2021-01-29 51.9 FY21E $1.64 (FY20's) Q4 2020 24.4 11.5 32.2 20.4 7.4 -38.8 False BULL
2021-02-05 57.24 FY21E $1.64 (FY20's) Q4 2020 14.6 5.1 32.2 7.5 -2.7 -38.8 False XBULL
2021-02-12 58.15 FY21E $1.64 (FY20's) Q4 2020 12.5 5.5 32.2 8.7 -4.2 -38.8 False XBULL
2021-02-19 60.39 FY21E $1.64 (FY20's) Q4 2020 5.5 -2.0 32.2 5.8 -7.8 -38.8 True BULL
2021-02-26 59.31 FY21E $1.64 (FY20's) Q4 2020 5.7 -1.7 32.2 7.5 -6.2 -38.8 True BULL
2021-03-05 62.91 FY21E $1.64 (FY20's) Q4 2020 1.6 -6.9 32.2 3.9 -11.6 -38.8 True BULL
2021-03-12 64.34 FY21E $1.64 (FY20's) Q4 2020 -7.6 -8.5 32.2 2.7 -13.7 -38.8 True BASE
2021-03-19 63.91 FY21E $1.64 (FY20's) Q4 2020 -13.0 -16.3 32.2 2.0 -13.4 -38.8 True BASE
2021-03-26 63.99 FY21E $1.64 (FY20's) Q4 2020 -10.3 -13.4 32.2 2.3 -13.9 -38.8 True BASE
2021-04-01 64.6 FY21E $1.64 (FY20's) Q4 2020 -6.5 -11.7 32.2 3.2 -15.1 -38.8 True BASE
2021-04-09 63.14 FY21E $1.64 (FY20's) Q4 2020 -4.6 -7.0 32.2 8.1 -13.3 -38.8 True BASE
2021-04-16 64.68 FY21E $1.64 (FY20's) Q4 2020 -4.0 -5.8 32.2 0.9 -15.6 -38.8 True BASE
2021-04-23 62.11 FY21E $1.64 (FY20's) Q1 2021 -2.6 -4.5 32.2 4.9 -12.5 -38.8 True BASE
2021-04-30 62.5 FY21E $1.64 (FY20's) Q1 2021 -4.0 -6.6 32.2 4.5 -13.4 -38.8 True BASE
2021-05-07 69.04 FY21E $1.64 (FY20's) Q1 2021 -13.1 -13.7 32.2 -3.3 -22.1 -38.8 True BASE
2021-05-14 69.83 FY21E $1.64 (FY20's) Q1 2021 -17.1 -18.8 32.2 -2.5 -23.3 -38.8 True BEAR
2021-05-21 68.83 FY21E $1.64 (FY20's) Q1 2021 -16.4 -20.2 32.2 -2.2 -22.7 -38.5 True BEAR
2021-05-28 68.42 FY21E $1.64 (FY20's) Q1 2021 -19.3 -22.2 32.2 -3.9 -22.7 -38.5 True BEAR
2021-06-04 70.37 FY21E $1.64 (FY20's) Q1 2021 -18.7 -22.9 32.2 -9.7 -25.3 -38.5 True BEAR
2021-06-11 68.0 FY21E $1.64 (FY20's) Q1 2021 -15.7 -19.9 32.2 -5.1 -23.1 -38.5 True BEAR
2021-06-18 61.98 FY21E $1.64 (FY20's) Q1 2021 -5.2 -14.1 32.2 3.0 -15.7 -38.5 True BEAR
2021-06-25 63.29 FY21E $1.64 (FY20's) Q1 2021 -10.0 -14.5 32.2 -2.7 -17.5 -38.5 True BEAR
2021-07-02 63.51 FY21E $1.64 (FY20's) Q1 2021 -7.3 -12.4 32.2 -3.8 -17.8 -38.5 True BEAR
2021-07-09 63.08 FY21E $1.64 (FY20's) Q1 2021 -6.9 -10.5 32.2 -4.9 -17.2 -38.5 True BEAR
2021-07-16 60.01 FY21E $1.64 (FY20's) Q1 2021 -2.5 -9.5 32.2 5.1 -12.8 -38.5 True BEAR
2021-07-23 60.11 FY21E $1.64 (FY20's) Q2 2021 -2.4 -8.1 32.2 3.9 -12.9 -38.5 False BEAR
2021-07-30 62.16 FY21E $1.64 (FY20's) Q2 2021 -1.8 -8.8 32.2 -0.1 -15.7 -38.5 False BEAR
2021-08-06 62.0 FY21E $1.64 (FY20's) Q2 2021 -3.0 -6.9 32.2 -1.8 -15.4 -38.5 False BEAR
2021-08-13 63.69 FY21E $1.64 (FY20's) Q2 2021 -4.1 -6.9 32.2 -4.0 -17.6 -38.5 False BEAR
2021-08-20 60.89 FY21E $1.64 (FY20's) Q2 2021 -2.1 -3.4 32.2 0.4 -13.9 -38.5 False BEAR
2021-08-27 65.38 FY21E $1.64 (FY20's) Q2 2021 -8.9 -9.4 32.2 -4.9 -19.8 -38.5 False BEAR
2021-09-03 62.12 FY21E $1.64 (FY20's) Q2 2021 -2.0 -4.3 32.2 -2.9 -15.5 -38.5 False BEAR
2021-09-10 60.41 FY21E $1.64 (FY20's) Q2 2021 -1.8 -4.7 32.2 -2.0 -13.0 -38.5 False BEAR
2021-09-17 57.75 FY21E $1.64 (FY20's) Q2 2021 2.9 -0.4 32.2 3.7 -8.7 -38.5 False BEAR
2021-09-24 56.81 FY21E $1.64 (FY20's) Q2 2021 -1.7 -1.5 32.2 8.9 -7.0 -38.5 False BEAR
2021-10-01 58.58 FY21E $1.64 (FY20's) Q2 2021 -2.4 -3.8 32.2 7.4 -9.6 -38.5 False BEAR
2021-10-08 58.71 FY21E $1.64 (FY20's) Q2 2021 -4.8 -5.8 32.2 4.9 -9.6 -38.5 False BEAR
2021-10-15 58.96 FY21E $1.64 (FY20's) Q2 2021 -6.2 -5.8 32.2 3.4 -9.8 -38.5 False BEAR
2021-10-22 58.4 FY21E $1.64 (FY20's) Q3 2021 -6.5 -2.3 32.2 3.5 -8.8 -38.5 False BEAR
2021-10-29 55.97 FY21E $1.64 (FY20's) Q3 2021 -4.0 3.8 32.2 3.4 -4.8 -38.5 True BEAR
2021-11-05 58.31 FY21E $1.64 (FY20's) Q3 2021 -5.1 -0.6 32.2 -3.4 -8.6 -38.5 False BEAR
2021-11-12 60.06 FY21E $1.64 (FY20's) Q3 2021 -8.3 -5.3 32.2 -11.0 -11.3 -38.5 False BEAR
2021-11-19 57.34 FY21E $1.64 (FY20's) Q3 2021 -0.1 1.1 32.2 -9.2 -7.0 -38.5 True BEAR
2021-11-26 57.6 FY21E $1.64 (FY20's) Q3 2021 -0.6 -2.5 32.2 -8.1 -7.5 -38.5 False BEAR
2021-12-03 53.07 FY21E $1.64 (FY20's) Q3 2021 9.1 5.1 32.2 -1.5 0.5 -38.5 True BEAR
2021-12-10 54.68 FY21E $1.64 (FY20's) Q3 2021 3.4 2.9 32.2 -7.5 -2.5 -38.5 True BEAR
2021-12-17 54.1 FY21E $1.64 (FY20's) Q3 2021 10.6 5.7 32.2 -9.5 -1.4 -38.5 True BEAR
2021-12-23 55.14 FY21E $1.64 (FY20's) Q3 2021 10.1 6.7 32.2 -12.3 -3.0 -38.5 True BEAR
2021-12-31 56.72 FY21E $1.64 (FY20's) Q3 2021 6.6 3.8 32.2 -15.7 -5.6 -38.5 True BEAR
no 2-year horizon yet: 0 [] []
1y 2019 RICH: 23 dates, median +7.0%, beat SPY 1
1y 2020 CHEAP: 1 dates, median +161.3%, beat SPY 1
1y 2020 RICH: 52 dates, median +43.8%, beat SPY 30
1y 2021 CHEAP: 24 dates, median -10.2%, beat SPY 11
1y 2021 FAIR: 5 dates, median -12.8%, beat SPY 1
1y 2021 RICH: 23 dates, median +5.0%, beat SPY 9
```
