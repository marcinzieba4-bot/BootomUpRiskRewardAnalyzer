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

# DOW 2022-01-07 to 2026-11-27: findings (HINDSIGHT)

Computed on 2026-12-03 from Yahoo closes and dividends (DOW, benchmark SPY) after the build, validation, README section and firewall
were committed (retro/README.md, "DOW 2022-2026"). These are labels and hypotheses, never inputs: nothing here may change a fact sheet,
a builder, a threshold or a reading, for DOW or any other ticker. Two-year outcomes exist for the 152 dates to 2024-11-29; the 2025
dates have one-year outcomes only, the 2026 dates none.

## What the series says

- **2022, CHEAP on all 52 dates, on FY21's peak $8.38 at 5-8x:** median two-year total return +2.7%, 2 of 52 cleared the 15%/yr hurdle,
  0 beat SPY; the scenario landing was BEAR on every 2022 date. The low multiple was a peak-earnings multiple: FY22 fell to $6.28 and
  FY23 to $0.82.
- **2023:** CHEAP 26 (median -32.3% over two years), FAIR 10 (-35.9%), RICH 16 (-46.0%; the RICH call held on all 16). The RICH dates
  came with BASE at -24% to -27% (the Q2 and Q3 2023 net sales declines), the same mechanism as 2020.
- **2024, CHEAP on 42 dates on FY22's $6.28** (FY2023 excluded as distorted): median -33.5% over two years, none cleared the hurdle or beat
  SPY. Kept at GAAP $0.82 (the statement-line test), 50 of these CHEAP dates would have been RICH (`sens_dow_2226.py`): in hindsight the
  exclusion held an older, higher year as the anchor through the downturn.
- **2025 (one year only):** FAIR 32 dates, median +31.0% over one year (from the April 2025 lows), 22 beat SPY; CHEAP 7, -26.2%; RICH 9,
  -10.6%.
- Across 2022-2024 the scenario landing was BEAR on 126 of 152 dates and BASE on 26.

## Hypotheses (to test on other tickers and periods, never to fold back here)

- For a business that calls itself cyclical (as Dow's FY2025 10-K finally did), the last full year's EPS at a cycle peak makes the class
  CHEAP when the earnings are about to fall; the rollover rule has no cycle adjustment.
- Excluding a trough year as distorted (here on the AAPL FY2002 test of the release's significant items) keeps an earlier, higher year as
  the anchor, which deepens that effect in a downturn; the statement-line test would have kept the trough year.
- The RICH calls that come from a negative BASE (the latest quarter's sales decline) held in 2023 as they did in 2020.

## Tables


## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-12-30) | 52 | +2.7% | -10.6% to +37.1% | 2 | 0 | -0.6% | 2 |
| FY21E $1.64 (FY20's) (2022-01-07 to 2022-01-21) | 3 | +2.2% | -2.9% to +3.0% | 0 | 0 | -9.4% | 0 |
| FY22E $8.38 (FY21's) (2022-01-28 to 2022-12-30) | 49 | +2.7% | -10.6% to +37.1% | 2 | 0 | +2.0% | 2 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | +2.2% | -2.9% to +3.0% | 0 | 0 | -9.4% | 0 |
| latest print Q4 2021 (2022-01-28 to 2022-04-14) | 12 | -0.1% | -3.4% to +6.4% | 0 | 0 | -13.0% | 0 |
| latest print Q1 2022 (2022-04-22 to 2022-07-15) | 13 | -3.8% | -9.3% to +18.8% | 0 | 0 | -19.3% | 0 |
| latest print Q2 2022 (2022-07-22 to 2022-10-14) | 13 | +18.0% | +3.4% to +37.1% | 2 | 0 | +7.0% | 2 |
| latest print Q3 2022 (2022-10-21 to 2022-12-30) | 11 | -2.4% | -10.6% to +23.3% | 0 | 0 | +7.0% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -47.0% to -11.9%
1y range -24.1 23.7 excess 2y -69.6 -0.9
drawdown -38.5 -21.4

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-11-10) | 26 | -32.3% | -46.4% to -13.8% | 0 | 0 | -13.0% | 0 |
| class FAIR, legacy tier BUY (2023-01-27 to 2023-10-06) | 10 | -35.9% | -43.0% to -19.4% | 0 | 0 | -19.4% | 0 |
| class RICH, legacy tier BUY (2023-07-26 to 2023-12-29) | 16 | -46.0% | -52.3% to -42.1% | 0 | 0 | -33.0% | 16 |
| FY22E $8.38 (FY21's) (2023-01-06 to 2023-01-20) | 3 | -18.8% | -22.9% to -17.6% | 0 | 0 | -9.0% | 0 |
| FY23E $6.28 (FY22's) (2023-01-27 to 2023-12-29) | 49 | -38.5% | -52.3% to -13.8% | 0 | 0 | -22.5% | 16 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | -18.8% | -22.9% to -17.6% | 0 | 0 | -9.0% | 0 |
| latest print Q4 2022 (2023-01-27 to 2023-04-21) | 13 | -26.2% | -39.0% to -13.8% | 0 | 0 | -12.0% | 0 |
| latest print Q1 2023 (2023-04-26 to 2023-07-21) | 13 | -35.9% | -39.8% to -30.1% | 0 | 0 | -16.2% | 0 |
| latest print Q2 2023 (2023-07-26 to 2023-10-20) | 13 | -45.4% | -52.3% to -42.1% | 0 | 0 | -31.9% | 9 |
| latest print Q3 2023 (2023-10-25 to 2023-12-29) | 10 | -45.5% | -48.6% to -36.8% | 0 | 0 | -40.9% | 7 |
3y (48 dates with one): 0 of 52 cleared, 0 beat SPY; range -41.6% to -10.2%
1y range -22.5 20.3 excess 2y -107.9 -62.4
drawdown -65.6 -35.4

## 2024 (48 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2024-01-05 to 2024-01-19) | 3 | -41.2% | -45.6% to -38.5% | 0 | 0 | -46.9% | 3 |
| class CHEAP, legacy tier BUY (2024-01-26 to 2024-11-29) | 42 | -33.5% | -42.5% to -16.2% | 0 | 0 | -45.5% | 0 |
| class FAIR, legacy tier BUY (2024-04-05 to 2024-05-17) | 3 | -26.8% | -30.3% to -23.0% | 0 | 0 | -52.6% | 0 |
| FY23E $6.28 (FY22's) (2024-01-05 to 2024-01-19) | 3 | -41.2% | -45.6% to -38.5% | 0 | 0 | -46.9% | 3 |
| FY24E $6.28 (FY22's) (2024-01-26 to 2024-11-29) | 45 | -33.2% | -42.5% to -16.2% | 0 | 0 | -46.4% | 0 |
| latest print Q3 2023 (2024-01-05 to 2024-01-19) | 3 | -41.2% | -45.6% to -38.5% | 0 | 0 | -46.9% | 3 |
| latest print Q4 2023 (2024-01-26 to 2024-04-19) | 13 | -31.5% | -38.8% to -21.7% | 0 | 0 | -51.7% | 0 |
| latest print Q1 2024 (2024-04-26 to 2024-07-19) | 13 | -31.5% | -38.9% to -21.4% | 0 | 0 | -48.5% | 0 |
| latest print Q2 2024 (2024-07-26 to 2024-10-18) | 13 | -36.3% | -42.5% to -31.7% | 0 | 0 | -44.5% | 0 |
| latest print Q3 2024 (2024-10-25 to 2024-11-29) | 6 | -24.2% | -27.7% to -16.2% | 0 | 0 | -31.0% | 0 |
3y: none yet
1y range -57.0 -17.0 excess 2y -95.7 -45.7
drawdown -65.6 -53.5

## 2025 (0 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|

## 2026 (0 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|

```
landing {'BEAR': 126, 'BASE': 26}
2022-01-07 59.1 FY21E $1.64 (FY20's) Q3 2021 2.2 -0.9 32.2 -19.1 -9.4 -38.5 False BEAR
2022-01-14 60.74 FY21E $1.64 (FY20's) Q3 2021 -2.9 -8.3 32.2 -20.2 -11.9 -38.5 False BEAR
2022-01-21 56.72 FY21E $1.64 (FY20's) Q3 2021 3.0 -10.1 32.2 -11.9 -5.8 -38.5 False BEAR
2022-01-28 60.04 FY22E $8.38 (FY21's) Q4 2021 -0.6 -13.9 32.2 -17.0 -11.2 -38.5 False BEAR
2022-02-04 60.6 FY22E $8.38 (FY21's) Q4 2021 -2.6 -15.7 32.2 -22.5 -12.2 -38.5 False BEAR
2022-02-11 61.09 FY22E $8.38 (FY21's) Q4 2021 -2.5 -19.2 32.2 -23.0 -13.1 -38.5 False BEAR
2022-02-18 60.59 FY22E $8.38 (FY21's) Q4 2021 0.8 -17.2 32.2 -20.6 -12.5 -38.5 False BEAR
2022-02-25 59.65 FY22E $8.38 (FY21's) Q4 2021 2.7 -16.2 32.2 -21.3 -11.2 -38.5 False BEAR
2022-03-04 58.83 FY22E $8.38 (FY21's) Q4 2021 6.4 -15.1 32.2 -25.2 -10.0 -38.5 False BEAR
2022-03-11 60.91 FY22E $8.38 (FY21's) Q4 2021 3.5 -21.3 32.2 -26.0 -13.0 -38.5 False BEAR
2022-03-18 62.39 FY22E $8.38 (FY21's) Q4 2021 -0.1 -18.4 32.2 -26.3 -14.9 -38.5 False BEAR
2022-03-25 64.7 FY22E $8.38 (FY21's) Q4 2021 -2.6 -20.4 32.2 -32.4 -17.7 -38.5 False BEAR
2022-04-01 64.18 FY22E $8.38 (FY21's) Q4 2021 -0.5 -18.7 32.2 -33.0 -16.9 -38.5 False BEAR
2022-04-08 61.68 FY22E $8.38 (FY21's) Q4 2021 5.6 -13.3 32.2 -44.5 -13.4 -38.5 False BEAR
2022-04-14 65.49 FY22E $8.38 (FY21's) Q4 2021 -3.4 -23.1 32.2 -43.1 -18.4 -38.5 False BEAR
2022-04-22 68.5 FY22E $8.38 (FY21's) Q1 2022 -8.6 -29.0 32.2 -45.4 -22.0 -38.5 False BEAR
2022-04-29 66.5 FY22E $8.38 (FY21's) Q1 2022 -4.7 -31.7 32.2 -41.3 -19.5 -38.5 False BEAR
2022-05-06 67.93 FY22E $8.38 (FY21's) Q1 2022 -7.3 -36.1 32.2 -45.2 -21.1 -38.0 False BEAR
2022-05-13 67.56 FY22E $8.38 (FY21's) Q1 2022 -3.8 -36.8 32.2 -42.0 -20.5 -38.0 False BEAR
2022-05-20 68.11 FY22E $8.38 (FY21's) Q1 2022 -4.8 -44.2 32.2 -43.9 -20.9 -37.2 False BEAR
2022-05-27 69.06 FY22E $8.38 (FY21's) Q1 2022 -9.3 -39.9 32.2 -47.0 -21.8 -37.2 False BEAR
2022-06-03 67.03 FY22E $8.38 (FY21's) Q1 2022 -8.0 -39.8 32.2 -46.0 -19.3 -35.6 False BEAR
2022-06-10 61.87 FY22E $8.38 (FY21's) Q1 2022 -0.4 -41.2 32.2 -36.8 -12.4 -29.9 False BEAR
2022-06-17 54.77 FY22E $8.38 (FY21's) Q1 2022 11.1 -41.6 32.2 -30.9 -1.0 -22.7 False BEAR
2022-06-24 53.14 FY22E $8.38 (FY21's) Q1 2022 13.3 -29.2 32.2 -32.4 2.1 -22.7 False BEAR
2022-07-01 51.69 FY22E $8.38 (FY21's) Q1 2022 12.7 -33.9 32.2 -29.9 5.0 -22.7 False BEAR
2022-07-08 51.38 FY22E $8.38 (FY21's) Q1 2022 13.7 -32.6 32.2 -27.1 5.6 -22.7 False BEAR
2022-07-15 49.55 FY22E $8.38 (FY21's) Q1 2022 18.8 -30.5 32.2 -26.6 9.5 -22.7 False BEAR
2022-07-22 50.85 FY22E $8.38 (FY21's) Q2 2022 18.0 -25.7 32.2 -25.2 6.7 -22.7 False BEAR
2022-07-29 53.21 FY22E $8.38 (FY21's) Q2 2022 9.9 -25.6 32.2 -36.9 2.0 -22.7 False BEAR
2022-08-05 51.49 FY22E $8.38 (FY21's) Q2 2022 9.9 -18.4 32.2 -40.2 5.3 -22.7 False BEAR
2022-08-12 55.93 FY22E $8.38 (FY21's) Q2 2022 3.4 -24.6 32.2 -46.2 -3.2 -22.7 False BEAR
2022-08-19 55.49 FY22E $8.38 (FY21's) Q2 2022 6.8 -29.0 32.2 -42.5 -2.4 -22.2 False BEAR
2022-08-26 54.46 FY22E $8.38 (FY21's) Q2 2022 9.5 -32.2 32.2 -39.1 -0.6 -21.4 False BEAR
2022-09-02 49.31 FY22E $8.38 (FY21's) Q2 2022 20.0 -27.1 32.2 -34.2 9.7 -21.4 False BEAR
2022-09-09 50.51 FY22E $8.38 (FY21's) Q2 2022 12.7 -25.0 32.2 -36.3 7.0 -21.4 False BEAR
2022-09-16 46.42 FY22E $8.38 (FY21's) Q2 2022 21.2 -27.8 32.2 -29.9 16.3 -21.4 False BEAR
2022-09-23 43.9 FY22E $8.38 (FY21's) Q2 2022 31.3 -27.2 32.2 -29.6 23.0 -21.4 False BEAR
2022-09-30 43.93 FY22E $8.38 (FY21's) Q2 2022 37.1 -27.3 32.2 -29.5 23.0 -21.4 True BEAR
2022-10-07 44.41 FY22E $8.38 (FY21's) Q2 2022 35.6 -24.6 32.2 -31.2 21.9 -21.4 True BEAR
2022-10-14 45.12 FY22E $8.38 (FY21's) Q2 2022 31.1 -36.1 32.2 -33.6 20.1 -21.4 False BEAR
2022-10-21 46.87 FY22E $8.38 (FY21's) Q3 2022 23.3 -36.2 32.2 -36.4 15.7 -21.4 False BEAR
2022-10-28 47.48 FY22E $8.38 (FY21's) Q3 2022 17.3 -35.4 32.2 -29.6 14.4 -21.4 False BEAR
2022-11-04 49.03 FY22E $8.38 (FY21's) Q3 2022 9.2 -45.8 32.2 -37.5 10.8 -21.4 False BEAR
2022-11-11 53.14 FY22E $8.38 (FY21's) Q3 2022 -2.4 -56.0 32.2 -42.9 2.2 -23.5 False BEAR
2022-11-18 50.07 FY22E $8.38 (FY21's) Q3 2022 -0.5 -52.4 32.2 -40.3 8.2 -27.2 False BEAR
2022-11-25 51.56 FY22E $8.38 (FY21's) Q3 2022 -0.2 -52.1 32.2 -39.4 4.7 -27.9 False BEAR
2022-12-02 51.55 FY22E $8.38 (FY21's) Q3 2022 -3.0 -54.7 32.2 -38.8 4.6 -27.9 False BEAR
2022-12-09 50.2 FY22E $8.38 (FY21's) Q3 2022 -3.7 -60.9 32.2 -38.6 7.0 -30.6 False BEAR
2022-12-16 49.8 FY22E $8.38 (FY21's) Q3 2022 -8.2 -69.6 32.2 -38.7 7.4 -33.7 False BEAR
2022-12-23 50.86 FY22E $8.38 (FY21's) Q3 2022 -10.4 -69.3 32.2 -39.8 4.6 -35.4 False BEAR
2022-12-30 50.39 FY22E $8.38 (FY21's) Q3 2022 -10.6 -68.0 32.2 -38.1 5.1 -35.4 False BEAR
2023-01-06 55.02 FY22E $8.38 (FY21's) Q3 2022 -17.6 -74.5 32.2 -39.6 -4.2 -35.4 False BEAR
2023-01-13 58.68 FY22E $8.38 (FY21's) Q3 2022 -22.9 -72.2 32.2 -41.6 -10.6 -36.4 False BEAR
2023-01-20 57.44 FY22E $8.38 (FY21's) Q3 2022 -18.8 -73.2 32.2 -40.3 -9.0 -36.4 False BEAR
2023-01-27 58.97 FY23E $6.28 (FY22's) Q4 2022 -19.4 -70.5 32.2 -39.8 -11.7 -36.4 False BASE
2023-02-03 60.0 FY23E $6.28 (FY22's) Q4 2022 -28.4 -76.7 32.2 -36.4 -13.7 -38.2 False BASE
2023-02-10 59.82 FY23E $6.28 (FY22's) Q4 2022 -26.2 -77.8 32.2 -31.0 -14.0 -38.0 False BASE
2023-02-17 58.13 FY23E $6.28 (FY22's) Q4 2022 -23.8 -76.9 32.2 -32.7 -12.0 -37.7 False BASE
2023-02-24 57.79 FY23E $6.28 (FY22's) Q4 2022 -22.7 -76.9 32.2 -32.9 -12.0 -37.7 False BASE
2023-03-03 58.32 FY23E $6.28 (FY22's) Q4 2022 -28.6 -76.4 32.2 -34.7 -13.4 -39.9 False BASE
2023-03-10 53.88 FY23E $6.28 (FY22's) Q4 2022 -20.2 -69.0 32.2 -23.5 -7.0 -40.6 False BASE
2023-03-17 50.02 FY23E $6.28 (FY22's) Q4 2022 -13.8 -62.4 32.2 -11.5 -0.6 -40.6 False BASE
2023-03-24 51.78 FY23E $6.28 (FY22's) Q4 2022 -19.1 -67.7 32.2 -11.8 -4.8 -40.6 False BASE
2023-03-31 54.82 FY23E $6.28 (FY22's) Q4 2022 -27.1 -66.2 32.2 -10.2 -10.7 -42.7 False BASE
2023-04-06 54.66 FY23E $6.28 (FY22's) Q4 2022 -38.2 -65.0 32.2 -12.3 -11.5 -53.0 False BEAR
2023-04-14 56.5 FY23E $6.28 (FY22's) Q4 2022 -39.0 -73.0 32.2 -17.7 -15.6 -57.0 False BEAR
2023-04-21 54.87 FY23E $6.28 (FY22's) Q4 2022 -38.5 -66.6 32.2 -16.8 -14.0 -57.0 False BEAR
2023-04-26 52.58 FY23E $6.28 (FY22's) Q1 2023 -32.3 -71.9 32.2 -12.5 -11.1 -57.0 False BASE
2023-05-05 54.41 FY23E $6.28 (FY22's) Q1 2023 -36.5 -76.4 32.2 -11.5 -15.2 -57.0 False BEAR
2023-05-12 52.31 FY23E $6.28 (FY22's) Q1 2023 -30.1 -75.1 32.2 -10.6 -13.0 -57.0 False BASE
2023-05-19 51.95 FY23E $6.28 (FY22's) Q1 2023 -31.3 -76.7 32.2 -13.2 -13.5 -57.0 False BASE
2023-05-26 50.34 FY23E $6.28 (FY22's) Q1 2023 -32.6 -73.8 32.2 -15.3 -11.7 -57.0 False BEAR
2023-06-02 51.61 FY23E $6.28 (FY22's) Q1 2023 -36.4 -78.2 32.2 -19.2 -14.9 -57.0 False BEAR
2023-06-09 51.74 FY23E $6.28 (FY22's) Q1 2023 -32.4 -75.1 32.2 -22.3 -16.2 -57.0 False BASE
2023-06-16 53.16 FY23E $6.28 (FY22's) Q1 2023 -32.0 -71.9 32.2 -24.8 -19.4 -57.0 False BASE
2023-06-23 51.36 FY23E $6.28 (FY22's) Q1 2023 -36.8 -78.5 32.2 -27.3 -17.4 -57.0 False BEAR
2023-06-30 53.26 FY23E $6.28 (FY22's) Q1 2023 -39.8 -82.3 32.2 -35.5 -21.4 -57.0 False BEAR
2023-07-07 53.1 FY23E $6.28 (FY22's) Q1 2023 -37.7 -82.4 32.2 -32.9 -21.9 -57.0 False BEAR
2023-07-14 52.92 FY23E $6.28 (FY22's) Q1 2023 -36.0 -78.2 32.2 -29.5 -22.5 -57.0 False BEAR
2023-07-21 53.05 FY23E $6.28 (FY22's) Q1 2023 -35.9 -78.1 32.2 -29.4 -23.6 -57.0 False BEAR
2023-07-26 53.7 FY23E $6.28 (FY22's) Q2 2023 -42.1 -85.0 32.2 -31.4 -25.4 -58.2 True BEAR
2023-08-04 54.51 FY23E $6.28 (FY22's) Q2 2023 -50.1 -94.5 32.2 -31.5 -27.7 -64.0 True BEAR
2023-08-11 55.45 FY23E $6.28 (FY22's) Q2 2023 -52.3 -98.1 32.2 -31.0 -30.1 -65.2 True BEAR
2023-08-18 54.02 FY23E $6.28 (FY22's) Q2 2023 -46.6 -97.2 32.2 -29.3 -29.3 -65.2 True BEAR
2023-08-25 53.98 FY23E $6.28 (FY22's) Q2 2023 -43.5 -92.7 32.2 -31.2 -30.4 -65.2 True BEAR
2023-09-01 55.29 FY23E $6.28 (FY22's) Q2 2023 -46.0 -92.0 32.2 -32.9 -33.0 -65.2 True BEAR
2023-09-08 53.71 FY23E $6.28 (FY22's) Q2 2023 -45.6 -94.4 32.2 -32.6 -31.9 -65.2 True BEAR
2023-09-15 53.84 FY23E $6.28 (FY22's) Q2 2023 -45.4 -97.2 32.2 -32.2 -33.0 -65.2 True BEAR
2023-09-22 50.25 FY23E $6.28 (FY22's) Q2 2023 -43.4 -101.7 32.2 -30.6 -29.4 -65.2 False BEAR
2023-09-29 51.56 FY23E $6.28 (FY22's) Q2 2023 -45.4 -104.0 32.2 -33.6 -32.4 -65.2 True BEAR
2023-10-06 50.28 FY23E $6.28 (FY22's) Q2 2023 -43.0 -102.7 32.2 -30.8 -31.9 -65.2 False BEAR
2023-10-13 49.73 FY23E $6.28 (FY22's) Q2 2023 -46.4 -103.3 32.2 -29.3 -32.4 -65.6 False BEAR
2023-10-20 48.99 FY23E $6.28 (FY22's) Q2 2023 -45.1 -107.9 32.2 -23.8 -32.7 -65.6 False BEAR
2023-10-25 47.54 FY23E $6.28 (FY22's) Q3 2023 -36.8 -102.4 32.2 -17.4 -31.7 -65.6 False BEAR
2023-11-03 49.73 FY23E $6.28 (FY22's) Q3 2023 -42.7 -103.2 32.2 -18.7 -35.8 -65.6 False BEAR
2023-11-10 49.48 FY23E $6.28 (FY22's) Q3 2023 -44.7 -102.6 32.2 -22.9 -36.5 -65.6 False BEAR
2023-11-17 51.7 FY23E $6.28 (FY22's) Q3 2023 -47.9 -98.8 32.2 -26.5 -40.1 -65.6 True BEAR
2023-11-24 51.67 FY23E $6.28 (FY22's) Q3 2023 -46.2 -96.2 32.2 -31.1 -40.9 -65.6 True BEAR
2023-12-01 52.3 FY23E $6.28 (FY22's) Q3 2023 -45.0 -96.3 32.2 -31.3 -42.3 -65.6 True BEAR
2023-12-08 50.92 FY23E $6.28 (FY22's) Q3 2023 -45.5 -97.1 32.2 None -41.5 -65.6 True BEAR
2023-12-15 54.24 FY23E $6.28 (FY22's) Q3 2023 -47.7 -95.4 32.2 None -45.7 -65.6 True BEAR
2023-12-22 55.12 FY23E $6.28 (FY22's) Q3 2023 -48.6 -96.2 32.2 None -47.2 -65.6 True BEAR
2023-12-29 54.84 FY23E $6.28 (FY22's) Q3 2023 -48.5 -96.2 32.2 None -47.4 -65.6 True BEAR
2024-01-05 54.82 FY23E $6.28 (FY22's) Q3 2023 -45.6 -95.7 32.2 None -47.9 -65.6 True BEAR
2024-01-12 53.37 FY23E $6.28 (FY22's) Q3 2023 -41.2 -90.0 32.2 None -46.9 -65.6 True BEAR
2024-01-19 52.81 FY23E $6.28 (FY22's) Q3 2023 -38.5 -84.9 32.2 None -46.8 -65.6 True BEAR
2024-01-26 54.06 FY24E $6.28 (FY22's) Q4 2023 -38.8 -83.9 32.2 None -48.4 -65.6 False BEAR
2024-02-02 53.42 FY24E $6.28 (FY22's) Q4 2023 -36.8 -80.3 32.2 None -48.3 -65.6 False BEAR
2024-02-09 53.99 FY24E $6.28 (FY22's) Q4 2023 -31.5 -72.8 32.2 None -49.1 -65.6 False BEAR
2024-02-16 55.48 FY24E $6.28 (FY22's) Q4 2023 -32.6 -72.0 32.2 None -50.7 -65.6 False BEAR
2024-02-23 56.39 FY24E $6.28 (FY22's) Q4 2023 -37.6 -74.8 32.2 None -51.7 -65.6 False BEAR
2024-03-01 55.77 FY24E $6.28 (FY22's) Q4 2023 -36.7 -73.3 32.2 None -51.5 -65.6 False BEAR
2024-03-08 56.61 FY24E $6.28 (FY22's) Q4 2023 -33.2 -67.4 32.2 None -52.3 -65.6 False BEAR
2024-03-15 57.04 FY24E $6.28 (FY22's) Q4 2023 -27.8 -60.2 32.2 None -52.7 -65.6 False BASE
2024-03-22 57.68 FY24E $6.28 (FY22's) Q4 2023 -28.6 -55.8 32.2 None -53.3 -65.6 False BASE
2024-03-28 57.93 FY24E $6.28 (FY22's) Q4 2023 -21.7 -45.7 32.2 None -53.4 -65.6 False BASE
2024-04-05 59.69 FY24E $6.28 (FY22's) Q4 2023 -23.0 -52.3 32.2 None -54.5 -65.5 False BASE
2024-04-12 57.69 FY24E $6.28 (FY22's) Q4 2023 -24.5 -60.3 32.2 None -52.5 -65.4 False BASE
2024-04-19 56.66 FY24E $6.28 (FY22's) Q4 2023 -29.1 -75.5 32.2 None -51.3 -65.4 False BASE
2024-04-26 57.29 FY24E $6.28 (FY22's) Q1 2024 -24.6 -67.9 32.2 None -51.5 -65.4 False BASE
2024-05-03 57.04 FY24E $6.28 (FY22's) Q1 2024 -21.4 -65.2 32.2 None -51.0 -65.4 False BASE
2024-05-10 59.41 FY24E $6.28 (FY22's) Q1 2024 -30.3 -74.7 32.2 None -52.6 -65.4 False BASE
2024-05-17 59.19 FY24E $6.28 (FY22's) Q1 2024 -26.8 -69.2 32.2 None -52.2 -65.1 False BASE
2024-05-24 57.76 FY24E $6.28 (FY22's) Q1 2024 -29.8 -73.4 32.2 None -50.7 -64.4 False BASE
2024-05-31 57.63 FY24E $6.28 (FY22's) Q1 2024 -34.1 -80.4 32.2 None -50.4 -64.2 False BEAR
2024-06-07 55.73 FY24E $6.28 (FY22's) Q1 2024 -31.5 -72.3 32.2 None -48.5 -63.3 False BEAR
2024-06-14 55.02 FY24E $6.28 (FY22's) Q1 2024 -30.8 -70.2 32.2 None -47.7 -62.8 False BEAR
2024-06-21 53.99 FY24E $6.28 (FY22's) Q1 2024 -33.5 -73.3 32.2 None -46.6 -62.7 False BEAR
2024-06-28 53.05 FY24E $6.28 (FY22's) Q1 2024 -37.3 -74.0 32.2 None -45.5 -62.7 False BEAR
2024-07-05 52.23 FY24E $6.28 (FY22's) Q1 2024 -38.9 -75.8 32.2 None -44.7 -62.7 False BEAR
2024-07-12 52.91 FY24E $6.28 (FY22's) Q1 2024 -37.2 -74.6 32.2 None -45.4 -62.7 False BEAR
2024-07-19 53.9 FY24E $6.28 (FY22's) Q1 2024 -36.7 -74.8 32.2 None -46.4 -62.7 False BEAR
2024-07-26 52.86 FY24E $6.28 (FY22's) Q2 2024 -35.6 -74.0 32.2 None -45.2 -62.7 False BEAR
2024-08-02 52.01 FY24E $6.28 (FY22's) Q2 2024 -33.7 -76.6 32.2 None -44.1 -62.7 False BEAR
2024-08-09 52.66 FY24E $6.28 (FY22's) Q2 2024 -36.3 -84.1 32.2 None -44.5 -62.7 False BEAR
2024-08-16 53.91 FY24E $6.28 (FY22's) Q2 2024 -34.6 -77.3 32.2 None -45.5 -62.7 False BEAR
2024-08-23 53.53 FY24E $6.28 (FY22's) Q2 2024 -31.7 -70.6 32.2 None -44.8 -62.7 False BEAR
2024-08-30 53.58 FY24E $6.28 (FY22's) Q2 2024 -36.5 -75.6 32.2 None -44.6 -62.7 False BEAR
2024-09-06 50.68 FY24E $6.28 (FY22's) Q2 2024 -34.3 -79.6 32.2 None -41.2 -62.7 False BEAR
2024-09-13 50.15 FY24E $6.28 (FY22's) Q2 2024 -34.4 -73.0 32.2 None -40.4 -62.7 False BEAR
2024-09-20 51.71 FY24E $6.28 (FY22's) Q2 2024 -37.0 -73.6 32.2 None -42.0 -62.7 False BEAR
2024-09-27 55.08 FY24E $6.28 (FY22's) Q2 2024 -42.1 -79.7 32.2 None -45.4 -62.7 False BEAR
2024-10-04 55.34 FY24E $6.28 (FY22's) Q2 2024 -42.5 -79.4 32.2 None -45.5 -62.7 False BEAR
2024-10-11 53.78 FY24E $6.28 (FY22's) Q2 2024 -40.0 -76.9 32.2 None -43.6 -61.6 False BEAR
2024-10-18 53.11 FY24E $6.28 (FY22's) Q2 2024 -36.4 -69.5 32.2 None -42.7 -61.1 False BEAR
2024-10-25 49.7 FY24E $6.28 (FY22's) Q3 2024 -26.6 -60.4 32.2 None -38.4 -58.8 False BEAR
2024-11-01 48.97 FY24E $6.28 (FY22's) Q3 2024 -21.3 -56.2 32.2 None -37.1 -57.8 False BEAR
2024-11-08 46.49 FY24E $6.28 (FY22's) Q3 2024 -24.2 -49.6 32.2 None -33.3 -55.6 False BEAR
2024-11-15 44.04 FY24E $6.28 (FY22's) Q3 2024 -16.2 -47.6 32.2 None -29.2 -55.0 False BEAR
2024-11-22 45.46 FY24E $6.28 (FY22's) Q3 2024 -27.7 -46.0 32.2 None -31.0 -55.0 False BEAR
2024-11-29 44.21 FY24E $6.28 (FY22's) Q3 2024 -24.6 -47.9 32.2 None -28.8 -53.5 False BEAR
no 2-year horizon yet: 104 ['2024-12-06'] ['2026-11-27']
1y 2019 RICH: 23 dates, median +7.0%, beat SPY 1
1y 2020 CHEAP: 1 dates, median +161.3%, beat SPY 1
1y 2020 RICH: 52 dates, median +43.8%, beat SPY 30
1y 2021 CHEAP: 24 dates, median -10.2%, beat SPY 11
1y 2021 FAIR: 5 dates, median -12.8%, beat SPY 1
1y 2021 RICH: 23 dates, median +5.0%, beat SPY 9
1y 2022 CHEAP: 52 dates, median +4.1%, beat SPY 16
1y 2023 CHEAP: 26 dates, median +10.6%, beat SPY 0
1y 2023 FAIR: 10 dates, median +5.3%, beat SPY 0
1y 2023 RICH: 16 dates, median -0.4%, beat SPY 0
1y 2024 CHEAP: 46 dates, median -43.4%, beat SPY 0
1y 2024 FAIR: 3 dates, median -45.7%, beat SPY 0
1y 2024 RICH: 3 dates, median -22.6%, beat SPY 0
1y 2025 CHEAP: 7 dates, median -26.2%, beat SPY 3
1y 2025 FAIR: 32 dates, median +31.0%, beat SPY 22
1y 2025 RICH: 9 dates, median -10.6%, beat SPY 1
```
