# TJX retrospective findings (hindsight)

Patterns in `outcome.json` for the 990 TJX weekly dates from 2008-01-04 to 2026-12-18. They are **labels and hypotheses**: never feed them back into the method or the fact sheet, and never into another
ticker's. The 2008-2009 batch was scored on 2026-12-25, after its build, validation outputs, README section and firewall result were committed and pushed (d5b11c7afe, a2bf1b529f). The one-line 2026 profile that
`retro_tool outcome` copies into each `outcome.json` (`profile_drift`) was first seen there. The hurdle is 15% a year, +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle
or beat SPY. The 2010-2013 batch was scored the same day, after its own were (255d021784, 8530d18139), and so were the 2014-2017 batch (a74295091b, 8577ec3f4b), the 2018-2021 batch (e14e6b78d9, 9aa1ee07b0) and the 2022-2026 batch (2f5a0c75d, f722d02c7). The year tables come from
`retro/generators/tjx/findings_tables.py 2008,2009`, `2010,2011,2012,2013`, `2014,2015,2016,2017`, `2018,2019,2020,2021` and `2022,2023,2024`; 2025 and 2026 have no two-year horizon yet.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +39.3% | +15.4% to +136.4% | 37 | 52 | +19.9% | 52 |
| FY08E $1.87 (guide figure) (2008-01-04 to 2008-02-15) | 7 | +28.2% | +22.7% to +39.3% | 3 | 7 | +10.7% | 7 |
| FY09E $2.23 (guide figure) (2008-02-21 to 2008-08-08) | 25 | +38.5% | +15.4% to +52.1% | 19 | 25 | +17.9% | 25 |
| FY09E $2.29 (guide figure) (2008-08-13 to 2008-11-07) | 13 | +44.1% | +16.3% to +98.3% | 8 | 13 | +29.0% | 13 |
| FY09E $2.09 (guide figure) (2008-11-13 to 2008-12-26) | 7 | +127.2% | +107.1% to +136.4% | 7 | 7 | +112.3% | 7 |
| latest print Q3 FY08 (2008-01-04 to 2008-02-15) | 7 | +28.2% | +22.7% to +39.3% | 3 | 7 | +10.7% | 7 |
| latest print Q4 FY08 (2008-02-21 to 2008-05-09) | 12 | +35.8% | +28.6% to +52.1% | 9 | 12 | +9.8% | 12 |
| latest print Q1 FY09 (2008-05-14 to 2008-08-08) | 13 | +38.7% | +15.4% to +47.2% | 10 | 13 | +21.1% | 13 |
| latest print Q2 FY09 (2008-08-13 to 2008-11-07) | 13 | +44.1% | +16.3% to +98.3% | 8 | 13 | +29.0% | 13 |
| latest print Q3 FY09 (2008-11-13 to 2008-12-26) | 7 | +127.2% | +107.1% to +136.4% | 7 | 7 | +112.3% | 7 |

Three years: 50 of 52 dates cleared the hurdle and 52 beat SPY (+41.7% to +234.7%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 30 | +85.1% | +47.8% to +151.0% | 30 | 30 | +57.5% | 30 |
| class FAIR, legacy tier BUY (2009-04-03 to 2009-04-03) | 1 | +89.6% | +89.6% to +89.6% | 1 | 1 | +69.7% | 0 |
| class RICH, legacy tier BUY (2009-04-09 to 2009-05-15) | 6 | +91.7% | +85.3% to +107.6% | 6 | 6 | +64.0% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2009-07-10 to 2009-09-25) | 4 | +56.8% | +44.7% to +76.6% | 4 | 4 | +35.1% | 4 |
| class RICH, legacy tier WATCHLIST (2009-07-17 to 2009-11-13) | 7 | +57.1% | +51.8% to +60.7% | 7 | 7 | +32.8% | 0 |
| class FAIR, legacy tier ACCUMULATE (2009-09-18 to 2009-11-06) | 5 | +53.8% | +50.5% to +64.9% | 5 | 5 | +32.9% | 0 |
| FY09E $2.09 (guide figure) (2009-01-02 to 2009-02-20) | 8 | +139.7% | +110.8% to +151.0% | 8 | 8 | +108.5% | 8 |
| FY10E $2.01 (FY09's) (2009-02-26 to 2009-08-14) | 25 | +85.3% | +51.8% to +140.4% | 25 | 25 | +60.5% | 13 |
| FY10E $2.32 (guide figure) (2009-08-19 to 2009-11-13) | 13 | +53.8% | +44.7% to +64.9% | 13 | 13 | +33.9% | 6 |
| FY10E $2.58 (guide figure) (2009-11-18 to 2009-12-31) | 7 | +72.6% | +55.4% to +81.0% | 7 | 7 | +43.9% | 7 |
| latest print Q3 FY09 (2009-01-02 to 2009-02-20) | 8 | +139.7% | +110.8% to +151.0% | 8 | 8 | +108.5% | 8 |
| latest print Q4 FY09 (2009-02-26 to 2009-05-15) | 12 | +96.3% | +85.3% to +140.4% | 12 | 12 | +70.1% | 5 |
| latest print Q1 FY10 (2009-05-20 to 2009-08-14) | 13 | +64.8% | +51.8% to +89.9% | 13 | 13 | +49.1% | 8 |
| latest print Q2 FY10 (2009-08-19 to 2009-11-13) | 13 | +53.8% | +44.7% to +64.9% | 13 | 13 | +33.9% | 6 |
| latest print Q3 FY10 (2009-11-18 to 2009-12-31) | 7 | +72.6% | +55.4% to +81.0% | 7 | 7 | +43.9% | 7 |

Three years: 53 of 53 dates cleared the hurdle and 53 beat SPY (+119.3% to +256.4%).

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +90.4% | +71.3% to +126.7% | 52 | 52 | +61.2% | 52 |
| FY10E $2.58 (guide figure) (2010-01-08 to 2010-02-19) | 7 | +81.6% | +75.7% to +86.4% | 7 | 7 | +45.5% | 7 |
| FY11E $3.13 (guide figure) (2010-02-25 to 2010-05-14) | 12 | +83.0% | +71.3% to +93.1% | 12 | 12 | +36.1% | 12 |
| FY11E $3.27 (guide figure) (2010-05-19 to 2010-08-13) | 13 | +107.4% | +82.3% to +120.6% | 13 | 13 | +58.8% | 13 |
| FY11E $3.32 (guide figure) (2010-08-18 to 2010-11-12) | 13 | +106.1% | +80.8% to +126.7% | 13 | 13 | +72.0% | 13 |
| FY11E $3.35 (guide figure) (2010-11-17 to 2010-12-31) | 7 | +92.2% | +90.5% to +104.5% | 7 | 7 | +80.3% | 7 |
| latest print Q3 FY10 (2010-01-08 to 2010-02-19) | 7 | +81.6% | +75.7% to +86.4% | 7 | 7 | +45.5% | 7 |
| latest print Q4 FY10 (2010-02-25 to 2010-05-14) | 12 | +83.0% | +71.3% to +93.1% | 12 | 12 | +36.1% | 12 |
| latest print Q1 FY11 (2010-05-19 to 2010-08-13) | 13 | +107.4% | +82.3% to +120.6% | 13 | 13 | +58.8% | 13 |
| latest print Q2 FY11 (2010-08-18 to 2010-11-12) | 13 | +106.1% | +80.8% to +126.7% | 13 | 13 | +72.0% | 13 |
| latest print Q3 FY11 (2010-11-17 to 2010-12-31) | 7 | +92.2% | +90.5% to +104.5% | 7 | 7 | +80.3% | 7 |

Three years: 52 of 52 dates cleared the hurdle and 52 beat SPY (+101.2% to +191.4%).

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | +95.6% | +79.4% to +118.4% | 52 | 52 | +70.5% | 52 |
| FY11E $3.35 (guide figure) (2011-01-07 to 2011-02-18) | 7 | +91.7% | +81.6% to +97.4% | 7 | 7 | +76.2% | 7 |
| FY12E $3.85 (guide figure) (2011-02-24 to 2011-05-13) | 12 | +88.2% | +79.4% to +92.9% | 12 | 12 | +70.6% | 12 |
| FY12E $3.87 (guide figure) (2011-05-18 to 2011-08-12) | 13 | +97.4% | +88.8% to +109.3% | 13 | 13 | +71.6% | 13 |
| FY12E $3.93 (guide figure) (2011-08-17 to 2011-11-11) | 13 | +101.7% | +88.7% to +112.0% | 13 | 13 | +67.8% | 13 |
| FY12E $3.95 (guide figure) (2011-11-16 to 2011-12-30) | 7 | +101.5% | +95.1% to +118.4% | 7 | 7 | +62.5% | 7 |
| latest print Q3 FY11 (2011-01-07 to 2011-02-18) | 7 | +91.7% | +81.6% to +97.4% | 7 | 7 | +76.2% | 7 |
| latest print Q4 FY11 (2011-02-24 to 2011-05-13) | 12 | +88.2% | +79.4% to +92.9% | 12 | 12 | +70.6% | 12 |
| latest print Q1 FY12 (2011-05-18 to 2011-08-12) | 13 | +97.4% | +88.8% to +109.3% | 13 | 13 | +71.6% | 13 |
| latest print Q2 FY12 (2011-08-17 to 2011-11-11) | 13 | +101.7% | +88.7% to +112.0% | 13 | 13 | +67.8% | 13 |
| latest print Q3 FY12 (2011-11-16 to 2011-12-30) | 7 | +101.5% | +95.1% to +118.4% | 7 | 7 | +62.5% | 7 |

Three years: 52 of 52 dates cleared the hurdle and 52 beat SPY (+92.1% to +182.7%).

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 13 | +66.5% | +55.3% to +96.2% | 13 | 13 | +45.9% | 13 |
| class RICH, legacy tier ACCUMULATE (2012-02-03 to 2012-02-17) | 3 | +74.4% | +65.7% to +75.1% | 3 | 3 | +55.1% | 0 |
| class FAIR, legacy tier ACCUMULATE (2012-03-30 to 2012-11-30) | 8 | +47.8% | +44.7% to +54.4% | 8 | 7 | +38.3% | 6 |
| class RICH, legacy tier WATCHLIST (2012-04-27 to 2012-04-27) | 1 | +39.4% | +39.4% to +39.4% | 1 | 1 | +33.8% | 0 |
| class FAIR, legacy tier WATCHLIST (2012-05-04 to 2012-10-05) | 20 | +31.6% | +20.0% to +44.0% | 8 | 2 | +30.4% | 10 |
| class CHEAP, legacy tier ACCUMULATE (2012-05-25 to 2012-12-14) | 7 | +51.0% | +35.8% to +56.8% | 7 | 3 | +40.3% | 7 |
| FY12E $3.95 (guide figure) (2012-01-06 to 2012-01-27) | 4 | +92.3% | +75.4% to +96.2% | 4 | 4 | +59.4% | 4 |
| FY12E $1.98 (guide figure) (2012-02-03 to 2012-02-17) | 3 | +74.4% | +65.7% to +75.1% | 3 | 3 | +55.1% | 0 |
| FY13E $2.26 (guide figure) (2012-02-23 to 2012-05-11) | 12 | +54.4% | +39.4% to +70.1% | 12 | 12 | +41.5% | 9 |
| FY13E $2.32 (guide figure) (2012-05-16 to 2012-08-10) | 13 | +25.7% | +20.0% to +40.6% | 4 | 0 | +33.7% | 4 |
| FY13E $2.42 (guide figure) (2012-08-15 to 2012-11-09) | 13 | +36.5% | +20.6% to +59.7% | 10 | 5 | +30.9% | 12 |
| FY13E $2.46 (guide figure) (2012-11-14 to 2012-12-28) | 7 | +53.7% | +47.5% to +66.5% | 7 | 5 | +38.9% | 7 |
| latest print Q3 FY12 (2012-01-06 to 2012-02-17) | 7 | +75.4% | +65.7% to +96.2% | 7 | 7 | +57.6% | 4 |
| latest print Q4 FY12 (2012-02-23 to 2012-05-11) | 12 | +54.4% | +39.4% to +70.1% | 12 | 12 | +41.5% | 9 |
| latest print Q1 FY13 (2012-05-16 to 2012-08-10) | 13 | +25.7% | +20.0% to +40.6% | 4 | 0 | +33.7% | 4 |
| latest print Q2 FY13 (2012-08-15 to 2012-11-09) | 13 | +36.5% | +20.6% to +59.7% | 10 | 5 | +30.9% | 12 |
| latest print Q3 FY13 (2012-11-14 to 2012-12-28) | 7 | +53.7% | +47.5% to +66.5% | 7 | 5 | +38.9% | 7 |

Three years: 52 of 52 dates cleared the hurdle and 39 beat SPY (+54.7% to +111.3%).

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2013-01-04 to 2013-05-03) | 4 | +56.9% | +34.9% to +58.3% | 4 | 3 | +35.4% | 4 |
| class FAIR, legacy tier WATCHLIST (2013-01-18 to 2013-08-30) | 8 | +51.9% | +31.1% to +56.7% | 7 | 7 | +32.3% | 8 |
| class CHEAP, legacy tier BUY (2013-02-28 to 2013-04-19) | 6 | +54.2% | +41.6% to +55.5% | 6 | 6 | +34.7% | 6 |
| class CHEAP, legacy tier ACCUMULATE (2013-04-05 to 2013-04-26) | 3 | +43.7% | +39.6% to +49.8% | 3 | 3 | +27.7% | 3 |
| class RICH, legacy tier WATCHLIST (2013-05-22 to 2013-09-13) | 14 | +33.8% | +29.9% to +42.7% | 12 | 12 | +24.3% | 1 |
| class RICH, legacy tier ACCUMULATE (2013-06-21 to 2013-06-28) | 2 | +38.6% | +37.4% to +38.6% | 2 | 1 | +27.8% | 0 |
| class RICH, legacy tier AVOID (2013-09-20 to 2013-12-31) | 16 | +20.4% | +3.4% to +33.5% | 1 | 7 | +11.8% | 8 |
| FY13E $2.46 (guide figure) (2013-01-04 to 2013-02-22) | 8 | +55.3% | +48.3% to +58.3% | 8 | 8 | +33.4% | 8 |
| FY14E $2.72 (guide figure) (2013-02-28 to 2013-05-17) | 12 | +49.8% | +31.1% to +55.5% | 11 | 10 | +30.8% | 12 |
| FY14E $2.74 (guide figure) (2013-05-22 to 2013-08-16) | 13 | +33.7% | +29.9% to +42.7% | 11 | 10 | +24.6% | 1 |
| FY14E $2.77 (guide figure) (2013-08-21 to 2013-11-15) | 13 | +28.6% | +3.4% to +36.8% | 5 | 11 | +18.6% | 3 |
| FY14E $2.81 (guide figure) (2013-11-20 to 2013-12-31) | 7 | +14.3% | +13.2% to +17.8% | 0 | 0 | +9.1% | 6 |
| latest print Q3 FY13 (2013-01-04 to 2013-02-22) | 8 | +55.3% | +48.3% to +58.3% | 8 | 8 | +33.4% | 8 |
| latest print Q4 FY13 (2013-02-28 to 2013-05-17) | 12 | +49.8% | +31.1% to +55.5% | 11 | 10 | +30.8% | 12 |
| latest print Q1 FY14 (2013-05-22 to 2013-08-16) | 13 | +33.7% | +29.9% to +42.7% | 11 | 10 | +24.6% | 1 |
| latest print Q2 FY14 (2013-08-21 to 2013-11-15) | 13 | +28.6% | +3.4% to +36.8% | 5 | 11 | +18.6% | 3 |
| latest print Q3 FY14 (2013-11-20 to 2013-12-31) | 7 | +14.3% | +13.2% to +17.8% | 0 | 0 | +9.1% | 6 |

Three years: 32 of 53 dates cleared the hurdle and 43 beat SPY (+19.6% to +74.0%).

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 20 | +21.6% | +6.8% to +28.6% | 0 | 19 | +15.8% | 1 |
| class RICH, legacy tier WATCHLIST (2014-02-27 to 2014-10-17) | 18 | +31.2% | +24.2% to +36.5% | 7 | 18 | +21.7% | 0 |
| class RICH, legacy tier ACCUMULATE (2014-05-21 to 2014-08-08) | 7 | +42.4% | +36.2% to +51.6% | 7 | 7 | +31.6% | 0 |
| class RICH, legacy tier BUY (2014-06-27 to 2014-08-15) | 6 | +56.8% | +42.4% to +59.0% | 6 | 6 | +38.3% | 0 |
| FY14E $2.81 (guide figure) (2014-01-10 to 2014-02-21) | 7 | +19.4% | +6.8% to +26.8% | 0 | 6 | +15.8% | 1 |
| FY15E $3.12 (guide figure) (2014-02-27 to 2014-05-16) | 12 | +31.9% | +24.6% to +35.9% | 5 | 12 | +20.1% | 0 |
| FY15E $3.11 (guide figure) (2014-05-21 to 2014-12-26) | 19 | +42.4% | +14.9% to +59.0% | 13 | 19 | +31.6% | 0 |
| FY15E $3.14 (guide figure) (2014-08-20 to 2014-11-14) | 13 | +24.5% | +17.3% to +36.5% | 2 | 13 | +22.2% | 0 |
| latest print Q3 FY14 (2014-01-10 to 2014-02-21) | 7 | +19.4% | +6.8% to +26.8% | 0 | 6 | +15.8% | 1 |
| latest print Q4 FY14 (2014-02-27 to 2014-05-16) | 12 | +31.9% | +24.6% to +35.9% | 5 | 12 | +20.1% | 0 |
| latest print Q1 FY15 (2014-05-21 to 2014-08-15) | 13 | +46.1% | +36.2% to +59.0% | 13 | 13 | +35.0% | 0 |
| latest print Q2 FY15 (2014-08-20 to 2014-11-14) | 13 | +24.5% | +17.3% to +36.5% | 2 | 13 | +22.2% | 0 |
| latest print Q3 FY15 (2014-11-19 to 2014-12-26) | 6 | +20.7% | +14.9% to +28.0% | 0 | 6 | +14.8% | 0 |

Three years: 0 of 51 dates cleared the hurdle and 20 beat SPY (+11.2% to +42.5%).

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 52 | +11.5% | -3.6% to +21.4% | 0 | 8 | +10.9% | 44 |
| class RICH, legacy tier WATCHLIST (2015-11-13 to 2015-11-13) | 1 | +13.6% | +13.6% to +13.6% | 0 | 0 | +16.0% | 1 |
| FY15E $3.11 (guide figure) (2015-01-02 to 2015-02-20) | 8 | +15.0% | +12.8% to +16.4% | 0 | 1 | +12.0% | 7 |
| FY16E $3.21 (guide figure) (2015-02-26 to 2015-05-15) | 12 | +18.3% | +13.7% to +21.4% | 0 | 6 | +12.9% | 6 |
| FY16E $3.24 (guide figure) (2015-05-20 to 2015-08-14) | 13 | +5.7% | +1.6% to +20.4% | 0 | 1 | +12.7% | 12 |
| FY16E $3.26 (guide figure) (2015-08-19 to 2015-11-13) | 13 | +4.4% | -3.6% to +13.6% | 0 | 0 | +4.3% | 13 |
| FY16E $3.27 (guide figure) (2015-11-18 to 2015-12-31) | 7 | +10.6% | +2.5% to +12.0% | 0 | 0 | +4.5% | 7 |
| latest print Q3 FY15 (2015-01-02 to 2015-02-20) | 8 | +15.0% | +12.8% to +16.4% | 0 | 1 | +12.0% | 7 |
| latest print Q4 FY15 (2015-02-26 to 2015-05-15) | 12 | +18.3% | +13.7% to +21.4% | 0 | 6 | +12.9% | 6 |
| latest print Q1 FY16 (2015-05-20 to 2015-08-14) | 13 | +5.7% | +1.6% to +20.4% | 0 | 1 | +12.7% | 12 |
| latest print Q2 FY16 (2015-08-19 to 2015-11-13) | 13 | +4.4% | -3.6% to +13.6% | 0 | 0 | +4.3% | 13 |
| latest print Q3 FY16 (2015-11-18 to 2015-12-31) | 7 | +10.6% | +2.5% to +12.0% | 0 | 0 | +4.5% | 7 |

Three years: 13 of 53 dates cleared the hurdle and 29 beat SPY (+13.2% to +72.5%).

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 51 | +21.1% | +6.4% to +53.2% | 12 | 16 | +3.7% | 35 |
| class RICH, legacy tier WATCHLIST (2016-11-04 to 2016-11-04) | 1 | +55.8% | +55.8% to +55.8% | 1 | 1 | +24.2% | 0 |
| FY16E $3.27 (guide figure) (2016-01-08 to 2016-02-19) | 7 | +16.3% | +11.2% to +19.2% | 0 | 0 | +7.5% | 7 |
| FY17E $3.33 (guide figure) (2016-02-25 to 2016-05-13) | 12 | +11.1% | +6.4% to +18.5% | 0 | 0 | -2.0% | 12 |
| FY17E $3.38 (guide figure) (2016-05-18 to 2016-08-12) | 13 | +24.1% | +16.7% to +30.6% | 0 | 0 | -0.9% | 13 |
| FY17E $3.41 (guide figure) (2016-08-17 to 2016-11-11) | 13 | +49.4% | +31.6% to +55.8% | 12 | 12 | +14.5% | 1 |
| FY17E $3.47 (guide figure) (2016-11-16 to 2016-12-30) | 7 | +20.2% | +13.2% to +38.3% | 1 | 5 | +18.9% | 2 |
| latest print Q3 FY16 (2016-01-08 to 2016-02-19) | 7 | +16.3% | +11.2% to +19.2% | 0 | 0 | +7.5% | 7 |
| latest print Q4 FY16 (2016-02-25 to 2016-05-13) | 12 | +11.1% | +6.4% to +18.5% | 0 | 0 | -2.0% | 12 |
| latest print Q1 FY17 (2016-05-18 to 2016-08-12) | 13 | +24.1% | +16.7% to +30.6% | 0 | 0 | -0.9% | 13 |
| latest print Q2 FY17 (2016-08-17 to 2016-11-11) | 13 | +49.4% | +31.6% to +55.8% | 12 | 12 | +14.5% | 1 |
| latest print Q3 FY17 (2016-11-16 to 2016-12-30) | 7 | +20.2% | +13.2% to +38.3% | 1 | 5 | +18.9% | 2 |

Three years: 16 of 52 dates cleared the hurdle and 27 beat SPY (+28.6% to +69.0%).

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-02-17) | 6 | +33.1% | +23.0% to +33.8% | 3 | 6 | +23.4% | 0 |
| class RICH, legacy tier WATCHLIST (2017-01-27 to 2017-05-12) | 12 | +38.1% | +33.0% to +44.2% | 12 | 12 | +26.3% | 0 |
| class RICH, legacy tier ACCUMULATE (2017-04-07 to 2017-12-29) | 21 | +55.6% | +37.6% to +71.8% | 21 | 21 | +41.3% | 0 |
| class CHEAP, legacy tier BUY (2017-06-23 to 2017-11-15) | 7 | +62.9% | +53.5% to +78.0% | 7 | 7 | +47.9% | 7 |
| class CHEAP, legacy tier ACCUMULATE (2017-06-30 to 2017-08-11) | 2 | +52.8% | +50.6% to +52.8% | 2 | 2 | +46.1% | 2 |
| class RICH, legacy tier BUY (2017-10-27 to 2017-11-24) | 4 | +72.7% | +71.6% to +73.7% | 4 | 4 | +49.2% | 0 |
| FY17E $3.47 (guide figure) (2017-01-06 to 2017-02-17) | 7 | +33.1% | +23.0% to +35.2% | 4 | 7 | +23.4% | 0 |
| FY18E $3.85 (guide figure) (2017-02-23 to 2017-08-11) | 25 | +44.2% | +33.0% to +66.7% | 25 | 25 | +34.4% | 8 |
| FY18E $3.91 (guide figure) (2017-08-16 to 2017-11-10) | 13 | +57.7% | +47.9% to +73.7% | 13 | 13 | +44.4% | 0 |
| FY18E $3.92 (guide figure) (2017-11-15 to 2017-12-29) | 7 | +66.6% | +61.6% to +78.0% | 7 | 7 | +44.0% | 1 |
| latest print Q3 FY17 (2017-01-06 to 2017-02-17) | 7 | +33.1% | +23.0% to +35.2% | 4 | 7 | +23.4% | 0 |
| latest print Q4 FY17 (2017-02-23 to 2017-05-12) | 12 | +40.9% | +33.0% to +45.9% | 12 | 12 | +26.3% | 0 |
| latest print Q1 FY18 (2017-05-17 to 2017-08-11) | 13 | +52.8% | +37.6% to +66.7% | 13 | 13 | +45.9% | 8 |
| latest print Q2 FY18 (2017-08-16 to 2017-11-10) | 13 | +57.7% | +47.9% to +73.7% | 13 | 13 | +44.4% | 0 |
| latest print Q3 FY18 (2017-11-15 to 2017-12-29) | 7 | +66.6% | +61.6% to +78.0% | 7 | 7 | +44.0% | 1 |

Three years: 38 of 52 dates cleared the hurdle and 49 beat SPY (+10.6% to +86.8%).

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2018-01-05 to 2018-02-09) | 2 | +66.6% | +63.0% to +66.6% | 2 | 2 | +47.2% | 0 |
| class RICH, legacy tier WATCHLIST (2018-01-12 to 2018-08-17) | 8 | +63.0% | +15.2% to +67.1% | 6 | 6 | +39.7% | 2 |
| class CHEAP, legacy tier BUY (2018-03-01 to 2018-12-28) | 17 | +20.9% | -3.7% to +63.0% | 6 | 17 | +33.9% | 17 |
| class CHEAP, legacy tier ACCUMULATE (2018-06-01 to 2018-11-21) | 2 | +33.9% | +21.3% to +33.9% | 1 | 1 | +22.3% | 2 |
| class FAIR, legacy tier ACCUMULATE (2018-06-08 to 2018-11-30) | 3 | +24.1% | +14.3% to +32.3% | 1 | 1 | +16.5% | 3 |
| class FAIR, legacy tier WATCHLIST (2018-06-15 to 2018-11-16) | 9 | +9.8% | +5.7% to +20.8% | 0 | 0 | +14.2% | 7 |
| class RICH, legacy tier AVOID (2018-08-22 to 2018-11-09) | 11 | +2.8% | -3.1% to +11.8% | 0 | 0 | +0.6% | 11 |
| FY18E $3.92 (guide figure) (2018-01-05 to 2018-02-23) | 8 | +63.4% | +54.6% to +67.1% | 8 | 8 | +41.2% | 0 |
| FY19E $4.78 (guide figure) (2018-03-01 to 2018-05-18) | 12 | +19.3% | -3.7% to +48.5% | 2 | 12 | +36.0% | 12 |
| FY19E $4.79 (guide figure) (2018-05-23 to 2018-08-17) | 13 | +13.7% | +8.8% to +25.0% | 0 | 3 | +15.9% | 13 |
| FY19E $4.86 (guide figure) (2018-08-22 to 2018-11-02) | 11 | +2.8% | -3.1% to +8.3% | 0 | 0 | +0.7% | 10 |
| FY19E $2.43 (guide figure) (2018-11-09 to 2018-11-16) | 2 | +20.8% | +11.8% to +20.8% | 0 | 0 | +6.8% | 1 |
| FY19E $2.42 (guide figure) (2018-11-21 to 2018-12-28) | 6 | +47.9% | +32.3% to +63.0% | 6 | 4 | +22.2% | 6 |
| latest print Q3 FY18 (2018-01-05 to 2018-02-23) | 8 | +63.4% | +54.6% to +67.1% | 8 | 8 | +41.2% | 0 |
| latest print Q4 FY18 (2018-03-01 to 2018-05-18) | 12 | +19.3% | -3.7% to +48.5% | 2 | 12 | +36.0% | 12 |
| latest print Q1 FY19 (2018-05-23 to 2018-08-17) | 13 | +13.7% | +8.8% to +25.0% | 0 | 3 | +15.9% | 13 |
| latest print Q2 FY19 (2018-08-22 to 2018-11-16) | 13 | +4.4% | -3.1% to +20.8% | 0 | 0 | +0.7% | 11 |
| latest print Q3 FY19 (2018-11-21 to 2018-12-28) | 6 | +47.9% | +32.3% to +63.0% | 6 | 4 | +22.2% | 6 |

Three years: 27 of 52 dates cleared the hurdle and 20 beat SPY (+18.9% to +87.4%).

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-01-04) | 1 | +49.6% | +49.6% to +49.6% | 1 | 0 | +22.5% | 1 |
| class FAIR, legacy tier ACCUMULATE (2019-01-11 to 2019-02-08) | 5 | +41.5% | +33.3% to +46.4% | 5 | 0 | +14.6% | 5 |
| class FAIR, legacy tier WATCHLIST (2019-02-15 to 2019-02-22) | 2 | +40.5% | +37.7% to +40.5% | 2 | 0 | +11.9% | 2 |
| class RICH, legacy tier WATCHLIST (2019-02-28 to 2019-10-04) | 26 | +29.1% | +21.2% to +40.7% | 7 | 0 | +15.6% | 19 |
| class RICH, legacy tier ACCUMULATE (2019-03-08 to 2019-08-16) | 4 | +36.7% | +30.8% to +39.3% | 2 | 0 | +21.9% | 2 |
| class RICH, legacy tier AVOID (2019-07-12 to 2019-12-27) | 14 | +21.9% | +9.1% to +24.2% | 0 | 0 | +13.8% | 14 |
| FY19E $2.42 (guide figure) (2019-01-04 to 2019-02-22) | 8 | +41.5% | +33.3% to +49.6% | 8 | 0 | +14.6% | 8 |
| FY20E $2.58 (guide figure) (2019-02-28 to 2019-11-15) | 38 | +28.4% | +9.1% to +40.7% | 9 | 0 | +14.8% | 29 |
| FY20E $2.62 (guide figure) (2019-11-20 to 2019-12-27) | 6 | +23.2% | +17.7% to +24.2% | 0 | 0 | +13.8% | 6 |
| latest print Q3 FY19 (2019-01-04 to 2019-02-22) | 8 | +41.5% | +33.3% to +49.6% | 8 | 0 | +14.6% | 8 |
| latest print Q4 FY19 (2019-02-28 to 2019-05-17) | 12 | +31.0% | +25.4% to +38.0% | 4 | 0 | +9.7% | 8 |
| latest print Q1 FY20 (2019-05-22 to 2019-08-16) | 13 | +28.0% | +21.2% to +39.3% | 3 | 0 | +17.7% | 10 |
| latest print Q2 FY20 (2019-08-21 to 2019-11-15) | 13 | +21.4% | +9.1% to +40.7% | 2 | 0 | +16.0% | 11 |
| latest print Q3 FY20 (2019-11-20 to 2019-12-27) | 6 | +23.2% | +17.7% to +24.2% | 0 | 0 | +13.8% | 6 |

Three years: 3 of 52 dates cleared the hurdle and 6 beat SPY (+7.7% to +73.7%).

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 16 | +21.5% | +6.5% to +31.6% | 0 | 8 | +9.0% | 8 |
| class FAIR, legacy tier WATCHLIST (2020-02-27 to 2020-03-06) | 2 | +13.2% | +9.0% to +13.2% | 0 | 0 | +17.8% | 0 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-05-15) | 10 | +29.7% | +21.6% to +70.6% | 4 | 0 | +43.3% | 4 |
| class RICH, legacy tier ACCUMULATE (2020-05-22 to 2020-11-06) | 13 | +18.8% | +10.6% to +35.5% | 2 | 4 | +27.2% | 9 |
| class RICH, legacy tier WATCHLIST (2020-06-05 to 2020-10-23) | 10 | +16.4% | +11.1% to +21.9% | 0 | 5 | +16.4% | 5 |
| class RICH, legacy tier BUY (2020-06-26 to 2020-10-30) | 2 | +46.4% | +24.8% to +46.4% | 1 | 1 | +35.0% | 1 |
| FY20E $2.62 (guide figure) (2020-01-03 to 2020-02-21) | 8 | +15.6% | +6.5% to +25.4% | 0 | 0 | +12.1% | 8 |
| FY21E $2.80 (guide figure) (2020-02-27 to 2020-03-13) | 3 | +13.2% | +9.0% to +21.6% | 0 | 0 | +17.8% | 0 |
| FY21E $2.67 (FY20's) (2020-03-20 to 2020-12-31) | 42 | +22.0% | +10.6% to +70.6% | 7 | 18 | +25.3% | 19 |
| latest print Q3 FY20 (2020-01-03 to 2020-02-21) | 8 | +15.6% | +6.5% to +25.4% | 0 | 0 | +12.1% | 8 |
| latest print Q4 FY20 (2020-02-27 to 2020-05-15) | 12 | +28.8% | +9.0% to +70.6% | 4 | 0 | +41.1% | 4 |
| latest print Q1 FY21 (2020-05-22 to 2020-08-14) | 13 | +16.4% | +10.6% to +25.4% | 0 | 0 | +27.2% | 13 |
| latest print Q2 FY21 (2020-08-20 to 2020-11-13) | 13 | +18.8% | +11.1% to +46.4% | 3 | 11 | +18.5% | 2 |
| latest print Q3 FY21 (2020-11-19 to 2020-12-31) | 7 | +22.0% | +17.9% to +31.6% | 0 | 7 | -1.4% | 0 |

Three years: 33 of 53 dates cleared the hurdle and 50 beat SPY (+28.4% to +108.4%).

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 20 | +20.9% | +9.4% to +31.3% | 0 | 20 | -0.5% | 0 |
| class CHEAP, legacy tier BUY (2021-05-20 to 2021-11-12) | 26 | +29.4% | +17.4% to +42.6% | 9 | 26 | +9.9% | 26 |
| class RICH, legacy tier WATCHLIST (2021-11-18 to 2021-12-23) | 6 | +27.8% | +22.5% to +33.2% | 1 | 6 | +13.4% | 0 |
| FY21E $2.67 (FY20's) (2021-01-08 to 2021-02-19) | 7 | +21.3% | +20.9% to +31.3% | 0 | 7 | -1.3% | 0 |
| FY22E $2.67 (FY20's) (2021-02-25 to 2021-12-31) | 45 | +25.2% | +9.4% to +42.6% | 10 | 45 | +9.5% | 26 |
| latest print Q3 FY21 (2021-01-08 to 2021-02-19) | 7 | +21.3% | +20.9% to +31.3% | 0 | 7 | -1.3% | 0 |
| latest print Q4 FY21 (2021-02-25 to 2021-05-14) | 12 | +15.1% | +9.4% to +27.8% | 0 | 12 | -0.2% | 0 |
| latest print Q1 FY22 (2021-05-20 to 2021-08-13) | 13 | +25.2% | +17.4% to +31.8% | 0 | 13 | +9.4% | 13 |
| latest print Q2 FY22 (2021-08-19 to 2021-11-12) | 13 | +36.1% | +23.8% to +42.6% | 9 | 13 | +15.2% | 13 |
| latest print Q3 FY22 (2021-11-18 to 2021-12-31) | 7 | +26.8% | +22.5% to +33.2% | 1 | 7 | +13.1% | 0 |

Three years: 38 of 52 dates cleared the hurdle and 52 beat SPY (+37.1% to +87.6%).

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2022-01-07 to 2022-10-21) | 5 | +38.4% | +26.6% to +75.0% | 4 | 5 | +18.8% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-01-21 to 2022-02-11) | 3 | +45.2% | +44.5% to +46.9% | 3 | 3 | +24.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2022-02-18 to 2022-02-18) | 1 | +52.0% | +52.0% to +52.0% | 1 | 1 | +29.7% | 1 |
| class CHEAP, legacy tier BUY (2022-02-24 to 2022-08-12) | 25 | +67.9% | +54.0% to +101.9% | 25 | 25 | +48.0% | 25 |
| class RICH, legacy tier BUY (2022-08-26 to 2022-10-14) | 5 | +93.5% | +85.5% to +95.5% | 5 | 5 | +59.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2022-09-09 to 2022-10-07) | 3 | +79.7% | +77.7% to +89.1% | 3 | 3 | +53.8% | 0 |
| class RICH, legacy tier AVOID (2022-10-28 to 2022-12-30) | 10 | +61.2% | +55.6% to +64.8% | 10 | 8 | +36.1% | 0 |
| FY22E $2.67 (FY20's) (2022-01-07 to 2022-02-18) | 7 | +44.5% | +26.6% to +52.0% | 6 | 7 | +23.1% | 1 |
| FY23E $2.85 (FY22's) (2022-02-24 to 2022-05-13) | 12 | +60.6% | +54.0% to +76.5% | 12 | 12 | +43.6% | 12 |
| FY23E $3.17 (guide figure) (2022-05-19 to 2022-08-12) | 13 | +86.4% | +62.1% to +101.9% | 13 | 13 | +55.0% | 13 |
| FY23E $3.09 (guide figure) (2022-08-18 to 2022-12-30) | 20 | +67.8% | +55.6% to +95.5% | 20 | 18 | +44.9% | 0 |
| latest print Q3 FY22 (2022-01-07 to 2022-02-18) | 7 | +44.5% | +26.6% to +52.0% | 6 | 7 | +23.1% | 1 |
| latest print Q4 FY22 (2022-02-24 to 2022-05-13) | 12 | +60.6% | +54.0% to +76.5% | 12 | 12 | +43.6% | 12 |
| latest print Q1 FY23 (2022-05-19 to 2022-08-12) | 13 | +86.4% | +62.1% to +101.9% | 13 | 13 | +55.0% | 13 |
| latest print Q2 FY23 (2022-08-18 to 2022-11-11) | 13 | +79.7% | +61.2% to +95.5% | 13 | 13 | +53.8% | 0 |
| latest print Q3 FY23 (2022-11-17 to 2022-12-30) | 7 | +57.4% | +55.6% to +64.8% | 7 | 5 | +35.3% | 0 |

Three years: 52 of 52 dates cleared the hurdle and 52 beat SPY (+66.8% to +139.6%).

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-08-11) | 9 | +56.7% | +47.7% to +59.3% | 9 | 8 | +37.5% | 0 |
| class RICH, legacy tier ACCUMULATE (2023-02-23 to 2023-06-16) | 12 | +62.9% | +54.5% to +72.9% | 12 | 12 | +47.7% | 0 |
| class RICH, legacy tier BUY (2023-03-10 to 2023-06-02) | 5 | +63.5% | +57.6% to +68.2% | 5 | 5 | +52.1% | 0 |
| class RICH, legacy tier WATCHLIST (2023-06-23 to 2023-08-04) | 6 | +54.6% | +48.9% to +55.6% | 6 | 6 | +42.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2023-08-17 to 2023-12-22) | 8 | +64.2% | +53.6% to +73.9% | 8 | 8 | +41.8% | 8 |
| class FAIR, legacy tier ACCUMULATE (2023-09-01 to 2023-12-29) | 6 | +57.6% | +50.7% to +70.1% | 6 | 5 | +40.5% | 5 |
| class CHEAP, legacy tier BUY (2023-10-27 to 2023-12-15) | 6 | +73.2% | +67.8% to +79.0% | 6 | 5 | +45.9% | 6 |
| FY23E $3.09 (guide figure) (2023-01-06 to 2023-02-17) | 7 | +56.7% | +49.5% to +59.3% | 7 | 6 | +37.2% | 0 |
| FY24E $3.45 (guide figure) (2023-02-23 to 2023-05-12) | 12 | +62.2% | +54.5% to +72.9% | 12 | 12 | +48.9% | 0 |
| FY24E $3.54 (guide figure) (2023-05-18 to 2023-08-11) | 13 | +55.6% | +47.7% to +71.9% | 13 | 13 | +46.0% | 0 |
| FY24E $3.69 (guide figure) (2023-08-17 to 2023-11-10) | 13 | +59.7% | +50.7% to +67.8% | 13 | 11 | +40.5% | 13 |
| FY24E $3.73 (guide figure) (2023-11-16 to 2023-12-29) | 7 | +73.2% | +68.8% to +79.0% | 7 | 7 | +45.8% | 6 |
| latest print Q3 FY23 (2023-01-06 to 2023-02-17) | 7 | +56.7% | +49.5% to +59.3% | 7 | 6 | +37.2% | 0 |
| latest print Q4 FY23 (2023-02-23 to 2023-05-12) | 12 | +62.2% | +54.5% to +72.9% | 12 | 12 | +48.9% | 0 |
| latest print Q1 FY24 (2023-05-18 to 2023-08-11) | 13 | +55.6% | +47.7% to +71.9% | 13 | 13 | +46.0% | 0 |
| latest print Q2 FY24 (2023-08-17 to 2023-11-10) | 13 | +59.7% | +50.7% to +67.8% | 13 | 11 | +40.5% | 13 |
| latest print Q3 FY24 (2023-11-16 to 2023-12-29) | 7 | +73.2% | +68.8% to +79.0% | 7 | 7 | +45.8% | 6 |

Three years: 48 of 51 dates cleared the hurdle and 34 beat SPY (+40.0% to +120.8%).

## 2024 (51 dates with a two-year horizon)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2024-01-05 to 2024-01-05) | 1 | +71.1% | +71.1% to +71.1% | 1 | 1 | +44.7% | 1 |
| class FAIR, legacy tier ACCUMULATE (2024-01-12 to 2024-05-03) | 5 | +68.6% | +68.1% to +75.5% | 5 | 5 | +50.3% | 0 |
| class FAIR, legacy tier WATCHLIST (2024-01-26 to 2024-04-26) | 7 | +61.4% | +57.2% to +69.9% | 7 | 7 | +39.7% | 2 |
| class RICH, legacy tier WATCHLIST (2024-02-23 to 2024-05-17) | 6 | +61.9% | +50.3% to +66.3% | 6 | 6 | +42.5% | 0 |
| class RICH, legacy tier AVOID (2024-03-28 to 2024-12-20) | 32 | +28.1% | +8.0% to +61.3% | 14 | 12 | +33.0% | 17 |
| FY24E $3.73 (guide figure) (2024-01-05 to 2024-02-23) | 8 | +61.9% | +57.2% to +71.1% | 8 | 8 | +39.7% | 3 |
| FY25E $3.98 (guide figure) (2024-02-29 to 2024-05-17) | 12 | +66.3% | +50.3% to +75.5% | 12 | 12 | +45.9% | 0 |
| FY25E $4.06 (guide figure) (2024-05-23 to 2024-08-16) | 13 | +44.2% | +35.3% to +61.3% | 13 | 10 | +34.8% | 0 |
| FY25E $4.11 (guide figure) (2024-08-22 to 2024-11-15) | 13 | +18.1% | +8.0% to +30.4% | 0 | 0 | +29.0% | 13 |
| FY25E $4.16 (guide figure) (2024-11-21 to 2024-12-20) | 5 | +17.2% | +11.1% to +19.5% | 0 | 1 | +20.2% | 4 |
| latest print Q3 FY24 (2024-01-05 to 2024-02-23) | 8 | +61.9% | +57.2% to +71.1% | 8 | 8 | +39.7% | 3 |
| latest print Q4 FY24 (2024-02-29 to 2024-05-17) | 12 | +66.3% | +50.3% to +75.5% | 12 | 12 | +45.9% | 0 |
| latest print Q1 FY25 (2024-05-23 to 2024-08-16) | 13 | +44.2% | +35.3% to +61.3% | 13 | 10 | +34.8% | 0 |
| latest print Q2 FY25 (2024-08-22 to 2024-11-15) | 13 | +18.1% | +8.0% to +30.4% | 0 | 0 | +29.0% | 13 |
| latest print Q3 FY25 (2024-11-21 to 2024-12-20) | 5 | +17.2% | +11.1% to +19.5% | 0 | 1 | +20.2% | 4 |

No date has a three-year horizon yet.

## What the labels suggest, 2008-2009 (hypotheses only)

- **CHEAP held on all 86 dates, RICH on none of 13.** But every date of both years beat SPY and 90 of 105 cleared the hurdle, so a CHEAP call could hardly miss and a RICH call could not hit.

  | Class | Dates | Median 2-yr return | Median excess over SPY | Cleared the hurdle | Beat SPY | Call held |
  |---|---|---|---|---|---|---|
  | CHEAP | 86 | +53.8% | +44.8 pp | 71 | 86 | 86 |
  | FAIR | 6 | +57.5% | +36.6 pp | 6 | 6 | 0 |
  | RICH | 13 | +60.7% | +31.2 pp | 13 | 13 | 0 |
  | all | 105 | +56.3% | +42.5 pp | 90 | 105 | 86 |

- **The class ranked excess return, not total return.** By excess over SPY the order is CHEAP, FAIR, RICH, as intended. By total return it is the reverse, because all FAIR and RICH dates fall in 2009.
- **The EPP floor marked the best entries.** The price was below it on 24 dates (2008-10-10 to 2009-03-20).

  | Price against the EPP floor | Dates | Median 2-yr return | Median excess over SPY | Cleared the hurdle |
  |---|---|---|---|---|
  | at or below | 24 | +123.4% | +69.8 pp | 24 |
  | above | 81 | +50.5% | +40.6 pp | 66 |

- **The multiple was the input that ranked the return.** Rank correlation with the two-year return: P/E on the EPS in force -0.63, Ratio B -0.28, adjusted gap +0.11, proxy composite -0.38. With the excess
  over SPY: -0.63, -0.71, +0.70 and -0.06.

  | P/E (groups cut after seeing the outcomes) | Dates | Median 2-yr return | Median excess over SPY | Cleared the hurdle |
  |---|---|---|---|---|
  | below 12x | 22 | +125.8% | +70.3 pp | 22 |
  | 12-14.5x | 34 | +52.3% | +46.0 pp | 33 |
  | 14.5-16x | 32 | +44.6% | +35.2 pp | 23 |
  | 16x and above | 17 | +53.7% | +36.2 pp | 12 |

- **The signals did not help.** The proxy composite was weakest from February to May 2009 (1.30), near the low, and rose to 2.70 in August 2008, just before the fall: five of the fifteen dates that missed
  the hurdle carry that score.
- **RICH came from stale earnings.** With no fiscal 2010 guide, the model held $2.01 to August 2009. The company then guided $2.26-2.38 and, three months later, $2.55-2.61.
- **Robustness flagged the thin calls.** The call held on 67 of the 69 dates where every variant agreed, 15 of 21 with two classes among the variants and 4 of 15 with three.
- **The entry was rough even when the call was right.** 2008 entries saw a drawdown of up to 50% within two years. CHEAP said nothing about timing.
- **Landing.** The two-year price fell nearest the BASE scenario on 51 dates, BULL on 32, XBULL on 22 and BEAR on none.
- **Three years on,** every date beat SPY and 103 of 105 cleared the hurdle.
- **The kind held:** DURABLE, risk 2 then; DURABLE, risk 1 in the 2026 profile. Label only.

Neighbouring weeks overlap, so this is close to one episode (the low of the winter of 2008-09 and the recovery from it), not 105 tests.

## What the labels suggest, 2010-2013 (hypotheses only)

- **Every date made money, and 179 of 209 cleared the hurdle.** 172 beat SPY. The class ranked the total return in the intended order; by excess over SPY, FAIR and RICH are level.

  | Class | Dates | Median 2-yr return | Median excess over SPY | Cleared the hurdle | Beat SPY | Call held |
  |---|---|---|---|---|---|---|
  | CHEAP | 133 | +90.0% | +60.0 pp | 133 | 129 | 133 |
  | FAIR | 40 | +37.0% | -0.4 pp | 27 | 19 | 28 |
  | RICH | 36 | +32.5% | +3.2 pp | 19 | 24 | 9 |
  | all | 209 | +75.7% | +45.1 pp | 179 | 172 | 170 |

- **The tier ranked the return in order too:** BUY +90.6% (123 of 123 cleared), ACCUMULATE +49.8% (27 of 27), WATCHLIST +33.8% (28 of 43), AVOID +19.1% (1 of 16).
- **The multiple ranked the return again.** Rank correlation with the two-year return: P/E on the EPS in force -0.90, Ratio B -0.91, conservative return +0.78, adjusted gap +0.56, proxy composite -0.28. With the excess over
  SPY the figures are nearly the same.

  | P/E (groups cut after seeing the outcomes) | Dates | Median 2-yr return | Median excess over SPY | Cleared the hurdle |
  |---|---|---|---|---|
  | below 13.5x | 38 | +101.7% | +73.4 pp | 38 |
  | 13.5-15x | 53 | +89.6% | +61.5 pp | 53 |
  | 15-18x | 54 | +60.0% | +16.9 pp | 54 |
  | 18x and above | 64 | +32.8% | +0.1 pp | 34 |

- **RICH was a warning about the size of the return, not its sign.** The nine RICH calls that held came with +3% to +30% over two years. The other 27 include the three dates of February 2012 (+66% to +75%), where the class
  turned on a gap of -0.51 to -0.54 against a limit of -0.50.
- **Below the EPP floor was the best place again:** 18 dates, median +117.9%, excess +85.2 points. Above it +65.7% and +28.2.
- **The signals did not help again.** The proxy composite ranked the return slightly the wrong way (-0.28), as in 2008-2009.
- **The weak spell for excess return is May to October 2012** (19x earnings, up to 28 points behind SPY), then the winter of 2013.
- **Robustness was a mild flag.** The call held on 94 of 101 dates where every variant agreed, 45 of 62 with two classes among the variants and 31 of 46 with three.
- **Landing.** The two-year price fell nearest BULL on 172 dates and XBULL on 37, never BASE or BEAR.
- **Three years on,** 188 of 209 dates cleared the hurdle and 186 beat SPY.

Neighbouring weeks overlap, so this is one long re-rating from 12x to 23x earnings with rising profits, not 209 tests.

## What the labels suggest, 2014-2017 (hypotheses only)

- **RICH held on 81 of 199 dates, CHEAP on all 9.** Every CHEAP date falls in the second half of 2017, when nearly every date did well.

  | Class | Dates | Median 2-yr return | Median excess over SPY | Cleared the hurdle | Beat SPY | Call held |
  |---|---|---|---|---|---|---|
  | CHEAP | 9 | +58.9% | +31.9 pp | 9 | 9 | 9 |
  | RICH | 199 | +24.1% | +7.0 pp | 73 | 118 | 81 |
  | all | 208 | +24.6% | +8.2 pp | 82 | 127 | 90 |

- **RICH was right from January 2015 to August 2016 and wrong on both sides of it.** 80 of its 81 hits fall in 2015 and 2016. In 2014 it missed on 50 of 51 dates, in 2017 on all 43.
- **The tier said more than the class,** which hardly moved:

  | Tier | Dates | Median 2-yr return | Median excess over SPY | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|---|
  | BUY | 17 | +59.0% | +40.0 pp | 17 | 17 |
  | ACCUMULATE | 30 | +52.5% | +31.8 pp | 30 | 30 |
  | WATCHLIST | 32 | +34.2% | +16.1 pp | 20 | 31 |
  | AVOID | 129 | +17.3% | -3.3 pp | 15 | 49 |

- **The multiple ranked the return a third time.** Rank correlation with the two-year return: P/E on the EPS in force -0.63, Ratio B -0.81, conservative return +0.86, adjusted gap +0.54, proxy composite -0.45. With the excess
  over SPY: -0.78, -0.85, +0.83, +0.36 and -0.61.

  | P/E (groups cut after seeing the outcomes) | Dates | Median 2-yr return | Median excess over SPY | Cleared the hurdle |
  |---|---|---|---|---|
  | below 18.5x | 29 | +56.8% | +37.3 pp | 29 |
  | 18.5-20x | 45 | +34.7% | +18.4 pp | 26 |
  | 20-21.5x | 51 | +19.2% | +3.0 pp | 12 |
  | 21.5x and above | 83 | +15.3% | -9.8 pp | 15 |

- **A frozen ten-year window can call a re-rated stock RICH for years.** The range of 2014-2017 (17x to 24x) never came back to the medians of 15-17x it was measured against. BASE lands there; the two-year price fell nearest
  BULL on 193 dates, XBULL on 10 and BASE on 5.
- **The signals pointed the wrong way again** (-0.45), as in the two ranges before.
- **Robustness was a weak flag.** The call held on 69 of 131 dates where every variant agreed, 20 of 65 with two classes among the variants and 1 of 12 with three.
- **RICH was no sell signal.** Three of 208 dates lost money over two years, at worst -3.6%.
- **Three years on,** 67 of 208 dates cleared the hurdle and 125 beat SPY.

Neighbouring weeks overlap, so this is about three episodes (the dip of mid-2014, the flat stretch from 2015 to 2017, the recovery after the dip of 2017), not 208 tests.

## What the labels suggest, 2018-2021 (hypotheses only)

- **CHEAP held on 50 of 56 dates, FAIR on 17 of 21, RICH on 71 of 132.**

  | Class | Dates | Median 2-yr return | Median excess over SPY | Cleared the hurdle | Beat SPY | Call held |
  |---|---|---|---|---|---|---|
  | CHEAP | 56 | +28.8% | +15.9 pp | 21 | 44 | 50 |
  | FAIR | 21 | +14.3% | -7.8 pp | 8 | 1 | 17 |
  | RICH | 132 | +22.1% | -11.5 pp | 21 | 52 | 71 |
  | all | 209 | +23.8% | -3.1 pp | 50 | 97 | 138 |

- **By episode the picture is far less tidy than the total:**

  | Dates | Class | Median 2-yr return | Median excess over SPY | Call held |
  |---|---|---|---|---|
  | January and February 2018 (8) | RICH | +63.2% | +40.2 pp | 0 |
  | March to 1 June 2018 (14) | CHEAP | +19.6% | +9.3 pp | 14 |
  | the winter of 2018 (7) | mostly CHEAP | +47.9% | +2.7 pp | 7 |
  | 13 March to 15 May 2020 (10) | CHEAP | +29.2% | -28.4 pp | 4 |
  | 22 May to 13 November 2020 (26) | RICH | +18.5% | -2.3 pp | 15 |
  | 19 November 2020 to 14 May 2021 (26) | RICH | +20.9% | +13.3 pp | 0 |
  | 20 May to 12 November 2021 (26) | CHEAP | +29.1% | +23.1 pp | 26 |
  | from 18 November 2021 (7) | RICH | +26.8% | +24.4 pp | 0 |

- **The 26 hits of 2021 are no evidence for the model.** They rest on a sales growth of +129% and +81% against closed stores (retro/README.md, "TJX 2018-2021"). The RICH calls on both sides of them, on the usual kind of input,
  failed on all 33 dates. The whole of 2021 did well against SPY, which fell in 2022. Nine of the 26 cleared the hurdle.
- **The fall of March 2020 was a fine price and a poor relative trade.** The best date of the range is 2020-03-20 (+70.6%), the only one below the EPP floor, yet it trailed SPY by 28.7 points, and none of the ten CHEAP dates
  beat the index.
- **The multiple ranked the return only while the EPS was fresh.** Rank correlation with the two-year return, and with the excess over SPY:

  | | P/E on the EPS in force | Ratio B | conservative return | adjusted gap | proxy composite |
  |---|---|---|---|---|---|
  | to 2020-03-13, guided (115 dates) | -0.40, -0.79 | -0.42, -0.76 | +0.09, +0.60 | +0.01, +0.68 | -0.40, +0.24 |
  | the whole range (209) | -0.19, +0.28 | -0.44, -0.32 | +0.34, +0.25 | +0.35, +0.28 | +0.14, +0.24 |

  Against an EPS of fiscal 2020 a multiple of 24x and more (56 dates) went with a median excess of +19.6 points; at 22-24x (34 dates, most of them guided) it was -22.8.
- **AVOID never cleared the hurdle** (0 of 61), as in 1 of 16 and 15 of 129 dates of the two ranges before. It beat SPY on 28.
- **Robustness did not help.** The call held on 86 of 137 dates where every variant agreed, 34 of 50 with two classes among the variants and 18 of 22 with three.
- **Landing.** The two-year price fell nearest BULL on 113 dates, BASE on 49, BEAR on 28 and XBULL on 19.
- **RICH was no sell signal again.** Two of 209 dates lost money over two years (2018-03-23, a CHEAP one, -3.7%, and 2018-11-02, -3.1%); the first ends on
  2020-03-23, the low of the pandemic, the second on 2020-11-02.
- **Three years on,** 101 of 209 dates cleared the hurdle and 128 beat SPY.

Neighbouring weeks overlap, so this is about five episodes, two of them made by one pandemic, not 209 tests.

## What the labels suggest, 2022-2026 (hypotheses only)

155 of the 259 dates have a two-year horizon, 2022-01-07 to 2024-12-20.

- **Every call that was not CHEAP was too careful.** CHEAP held on 41 of 41 dates, FAIR on 7 of 21, RICH on 17 of 93.

  | Class | Dates | Median 2-yr return | Median excess over SPY | Cleared the hurdle | Beat SPY | Call held |
  |---|---|---|---|---|---|---|
  | CHEAP | 41 | +67.8% | +34.9 pp | 41 | 40 | 41 |
  | FAIR | 21 | +61.4% | +21.7 pp | 21 | 20 | 7 |
  | RICH | 93 | +56.5% | +8.4 pp | 74 | 70 | 17 |
  | all | 155 | +59.7% | +15.5 pp | 136 | 130 | 65 |

- **By episode:**

  | Dates | Class | Median 2-yr return | Median excess over SPY | Call held |
  |---|---|---|---|---|
  | 18 February to 12 August 2022 (26) | CHEAP | +67.7% | +42.0 pp | 26 |
  | 18 August 2022 to 11 August 2023 (52) | RICH | +61.5% | +12.3 pp | 0 |
  | 17 August 2023 to 5 January 2024 (15) | CHEAP | +67.8% | +6.7 pp | 15 |
  | 23 February to 17 May 2024 (7) | RICH | +59.0% | +28.5 pp | 0 |
  | 23 May to 16 August 2024 (13) | RICH | +44.2% | +4.2 pp | 0 |
  | 22 August to 20 December 2024 (18) | RICH | +17.6% | -10.6 pp | 17 |

- **The CHEAP hits prove little about the model.** Of the 124 dates to mid-May 2024, 121 returned 40% or more whatever the class said. The 26 of 2022 rest on growth over closed stores, the 15 of 2023 on a margin step and an extra
  week (retro/README.md, "TJX 2022-2026"). A year's growth rate would have called 18 of the 26 RICH, and they would have been wrong.
- **A full year of RICH calls failed, 52 of 52.** They follow the end of the closed-store comparison (Q2 FY23, sales -1.9%), when the frozen growth rule cut BASE to +2% a year just before margins recovered.
- **The multiple ranked the returns better than the class did.** Rank correlation with the two-year return, and with the excess over SPY, 155 dates: P/E on the EPS in force -0.79 and -0.75, Ratio B -0.74 and -0.77, conservative return
  +0.50 and +0.66, adjusted gap +0.37 and +0.50, proxy composite -0.24 and -0.26.

  | P/E on the EPS in force | Dates | Median 2-yr return | Median excess over SPY | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|---|
  | below 22x | 35 | +76.5% | +40.1 pp | 35 | 35 |
  | 22x to 26x | 79 | +61.2% | +15.3 pp | 79 | 75 |
  | 26x and above | 41 | +36.9% | -1.0 pp | 22 | 20 |

- **AVOID beat SPY on 28 of 51 dates,** WATCHLIST on 24 of 24, ACCUMULATE on 38 of 39, BUY on 40 of 41.
- **Robustness did not help.** The call held on 38 of 97 dates where every variant agreed, 12 of 29 with two classes among the variants and 15 of 29 with three.
- **Landing.** The two-year price fell nearest XBULL on 134 of 155 dates, BULL on 11 and BASE on 10: the multiple rose past the top of its own ten-year range.
- **No date lost money over two years;** the weakest is 2024-09-13 (+8.0%, 30.6 points behind SPY), the best 2022-07-01 (+101.9%), the lowest multiple of the range.
- **Three years on,** 100 of 103 dates cleared the hurdle and 86 beat SPY.
- **Not scored yet:** the 52 dates from 2024-12-27 to 2025-12-19, all RICH, returned a median of +23.6% in one year, and 25 beat SPY.

Neighbouring weeks overlap, so this is about one and a half independent two-year periods, not 155 tests.

## TJX across 2008-2026 (HINDSIGHT)

Computed on 2026-12-25 by `python3 retro/tools/all_years_summary.py TJX` from the archived models and outcomes; nothing was rebuilt. Labels and hypotheses, **never inputs**. "The same call on every date" is the share of all
scored dates on which that label would have been right: a label adds information only above it. The 886 scored dates overlap heavily: they span about eight separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 325 | 319 (98%) | 76% | +70.1% | +44.6 | 95% |
| FAIR | 88 | 52 (59%) | 36% | +44.6% | +0.6 | 52% |
| RICH | 473 | 178 (38%) | 24% | +28.0% | +5.3 | 59% |
| All | 886 | 549 (62%) |  | +40.8% | +14.0 | 71% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 19.80-36.87 | 52/0/0 | +39.0% | +46.0 | 37 | 52 of 52 |
| 2009 | 19.42-39.78 | 34/6/13 | +74.4% | +37.0 | 53 | 34 of 53 |
| 2010 | 36.74-48.01 | 52/0/0 | +90.2% | +65.5 | 52 | 52 of 52 |
| 2011 | 45.65-65.31 | 52/0/0 | +95.3% | +62.0 | 52 | 52 of 52 |
| 2012 | 34.36-67.37 | 20/28/4 | +46.0% | +1.5 | 40 | 36 of 52 |
| 2013 | 43.96-63.73 | 9/12/32 | +34.6% | +5.7 | 35 | 30 of 53 |
| 2014 | 52.55-68.07 | 0/0/51 | +28.6% | +16.2 | 20 | 1 of 51 |
| 2015 | 64.21-74.87 | 0/0/53 | +11.5% | -14.5 | 0 | 45 of 53 |
| 2016 | 66.93-82.87 | 0/0/52 | +21.2% | -9.9 | 13 | 35 of 52 |
| 2017 | 68.60-79.22 | 9/0/43 | +52.0% | +28.8 | 49 | 9 of 52 |
| 2018 | 41.93-112.02 | 19/12/21 | +19.0% | +2.7 | 16 | 42 of 52 |
| 2019 | 45.40-61.13 | 1/7/44 | +28.6% | -21.4 | 17 | 43 of 52 |
| 2020 | 37.37-68.29 | 10/2/41 | +20.7% | -11.7 | 7 | 27 of 53 |
| 2021 | 62.72-75.92 | 26/0/26 | +24.9% | +21.5 | 10 | 26 of 52 |
| 2022 | 56.04-81.03 | 26/3/23 | +64.5% | +35.0 | 51 | 26 of 52 |
| 2023 | 74.30-93.81 | 14/6/32 | +59.9% | +9.8 | 52 | 19 of 52 |
| 2024 | 91.71-126.09 | 1/12/38 | +48.7% | +7.1 | 33 | 20 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 326 | +74.0% | +45.3 | 96% |
| tier ACCUMULATE | 134 | +52.8% | +18.1 | 78% |
| tier WATCHLIST | 169 | +33.3% | +7.0 | 60% |
| tier AVOID | 257 | +19.2% | -2.1 | 44% |
| price below the EPP floor | 43 | +118.4% | +71.3 | 98% |
| price above the EPP floor | 843 | +37.6% | +13.0 | 70% |
| CHEAP on the highest EPS of the history | 325 | +70.1% | +44.6 | 95% |
| label holds in every robustness variant | 535 | +34.7% | +14.9 | 69% |
| label changes in some variant | 351 | +49.4% | +13.5 | 75% |

- **CHEAP added information, and RICH less than it seems.** CHEAP was right on 98% of its dates against 76% for calling every date CHEAP, FAIR on 59% against 36%, RICH on 38% against 24%. RICH still beat SPY on 59% of its dates.
- **TJX rose through almost every call.** The median two-year return is +40.8% over all scored dates, and 71% beat SPY. A buyer of every RICH date got +28.0%.
- **Cheapness against its own history ranked the returns.** Spearman with the two-year return over all dates: EPP gap -0.75, Ratio B -0.67, P/E percentile -0.66, each with the right sign in 16 of 17 years (2011 is the
  exception). The adjusted gap (+0.49) has it in 13, the proxy composite (-0.03) in 7: the signal dashboard added nothing.
- **The growth input is the weak point.** The 52 CHEAP dates of 2021 and of February to August 2022 rest on sales growth over closed stores, and the RICH calls of mid-2020 (26) and of August 2022 to February 2023 (27) on its mirror.
  All 52 CHEAP calls held, 15 of the first 26 RICH ones and none of the 27, so the hit rates of 2020 to 2022 say more about the stock than about the rule.
- **Below the EPP floor 42 of 43 dates beat SPY, above it 589 of 843.** All 42 are in 2008 to 2011; the one date of 2020 did not.
- **The tiers rank:** BUY beat SPY on 96% of its dates, ACCUMULATE on 78%, WATCHLIST on 60%, AVOID on 44%. Most of the BUY dates are in 2008 to 2012.
- **The EPS in use was the highest of the history on every date,** also in 2020 and 2021, because fiscal 2021 is excluded. The split by EPS level says nothing here.
- **Robustness:** labels that hold in every variant were right on 66% of dates, the others on 56%.
- **The kind** is DURABLE throughout.
- **Not scored yet:** 52 RICH dates from 2024-12-27 to 2025-12-19 returned a median of +23.6% in one year, and 25 beat SPY.
- **Hypotheses, to test elsewhere and never to fold into TJX's method:** (1) for a steady compounder, distance to the panic floor and Ratio B carry the information, and the composite of quarterly signals does not; (2) RICH on such a stock
  means a lower return, not a loss: it is a reason to size down or wait, not to sell; (3) a quarter measured against closed stores should not drive a two-year growth rate.
