# ORLY retrospective findings (hindsight)

Patterns in `outcome.json` for the 990 ORLY weekly dates from 2008-01-04 to 2026-12-18. They are **labels and hypotheses**: never feed them back into the method or the fact sheet, and never into
another ticker's. All five batches were scored on 2026-12-24, each after its build, validation outputs, README section and firewall result were committed and pushed (2008-2009: cde8a0e3d, b8209773e, 0e0d7b604;
2010-2013: f0c660989, 89c694cb3, befbe78e5; 2014-2017: e4fe6d63d, 61f2e8c44, 70b6a988c; 2018-2021: ce7606b06, acbee69d3; 2022-2026: 54cdc5bca, 1db8b0b50). The one-line
2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`) was first seen there. The hurdle is 15% a year, about +32% over two years. "Call held" is `call_check_2y`:
CHEAP should clear the hurdle or beat SPY, RICH should do neither, FAIR should land within 15 points of SPY. The year tables come from `retro/generators/orly/findings_tables.py 2008,2009`, `2010,2011,2012,2013`, `2014,2015,2016,2017`, `2018,2019,2020,2021` and `2022,2023,2024`; the last section comes from `retro/tools/all_years_summary.py ORLY`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +82.0% | +24.9% to +156.6% | 49 | 52 | +49.8% | 52 |
| FY07E $1.55 (FY06's) (2008-01-04 to 2008-02-22) | 8 | +39.2% | +24.9% to +52.2% | 5 | 8 | +32.0% | 8 |
| FY08E $1.67 (FY07's) (2008-02-26 to 2008-04-18) | 8 | +51.4% | +36.4% to +56.9% | 8 | 8 | +38.3% | 8 |
| FY08E $1.83 (guide midpoint) (2008-04-24 to 2008-07-18) | 13 | +95.1% | +64.1% to +115.7% | 13 | 13 | +56.7% | 13 |
| FY08E $1.59 (guide midpoint) (2008-07-25 to 2008-10-24) | 14 | +89.2% | +58.8% to +156.0% | 14 | 14 | +52.7% | 14 |
| FY08E $1.58 (guide midpoint) (2008-10-31 to 2008-12-26) | 9 | +115.8% | +104.4% to +156.6% | 9 | 9 | +66.0% | 9 |
| latest print Q3 FY07 (2008-01-04 to 2008-02-22) | 8 | +39.2% | +24.9% to +52.2% | 5 | 8 | +32.0% | 8 |
| latest print Q4 FY07 (2008-02-26 to 2008-04-18) | 8 | +51.4% | +36.4% to +56.9% | 8 | 8 | +38.3% | 8 |
| latest print Q1 FY08 (2008-04-24 to 2008-07-18) | 13 | +95.1% | +64.1% to +115.7% | 13 | 13 | +56.7% | 13 |
| latest print Q2 FY08 (2008-07-25 to 2008-10-24) | 14 | +89.2% | +58.8% to +156.0% | 14 | 14 | +52.7% | 14 |
| latest print Q3 FY08 (2008-10-31 to 2008-12-26) | 9 | +115.8% | +104.4% to +156.6% | 9 | 9 | +66.0% | 9 |

Three years: all 52 dates cleared the hurdle and beat SPY (+85.9% to +236.8%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +75.1% | +45.5% to +115.7% | 53 | 43 | +55.2% | 53 |
| FY08E $1.58 (guide midpoint) (2009-01-02 to 2009-02-13) | 7 | +98.1% | +87.4% to +101.4% | 7 | 7 | +72.3% | 7 |
| FY09E $1.85 (guide midpoint) (2009-02-20 to 2009-04-24) | 10 | +60.5% | +45.5% to +75.4% | 10 | 1 | +49.9% | 10 |
| FY09E $1.94 (guide midpoint) (2009-05-01 to 2009-07-24) | 13 | +65.4% | +51.4% to +76.9% | 13 | 12 | +47.9% | 13 |
| FY09E $2.11 (guide midpoint) (2009-07-31 to 2009-10-23) | 13 | +83.8% | +46.3% to +101.1% | 13 | 13 | +57.9% | 13 |
| FY09E $2.23 (guide midpoint) (2009-10-30 to 2009-12-31) | 10 | +104.1% | +93.7% to +115.7% | 10 | 10 | +63.5% | 10 |
| latest print Q3 FY08 (2009-01-02 to 2009-02-13) | 7 | +98.1% | +87.4% to +101.4% | 7 | 7 | +72.3% | 7 |
| latest print Q4 FY08 (2009-02-20 to 2009-04-24) | 10 | +60.5% | +45.5% to +75.4% | 10 | 1 | +49.9% | 10 |
| latest print Q1 FY09 (2009-05-01 to 2009-07-24) | 13 | +65.4% | +51.4% to +76.9% | 13 | 12 | +47.9% | 13 |
| latest print Q2 FY09 (2009-07-31 to 2009-10-23) | 13 | +83.8% | +46.3% to +101.1% | 13 | 13 | +57.9% | 13 |
| latest print Q3 FY09 (2009-10-30 to 2009-12-31) | 10 | +104.1% | +93.7% to +115.7% | 10 | 10 | +63.5% | 10 |

Three years: all 53 dates cleared the hurdle and beat SPY (+111.6% to +190.9%).

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-23) | 48 | +92.4% | +44.6% to +126.2% | 48 | 48 | +67.2% | 48 |
| class CHEAP, legacy tier ACCUMULATE (2010-12-03 to 2010-12-10) | 2 | +51.5% | +46.9% to +51.5% | 2 | 2 | +44.3% | 2 |
| class FAIR, legacy tier ACCUMULATE (2010-12-17 to 2010-12-17) | 1 | +44.3% | +44.3% to +44.3% | 1 | 1 | +41.6% | 0 |
| class FAIR, legacy tier BUY (2010-12-31 to 2010-12-31) | 1 | +45.8% | +45.8% to +45.8% | 1 | 1 | +47.7% | 0 |
| FY09E $2.23 (guide midpoint) (2010-01-08 to 2010-02-12) | 6 | +115.3% | +109.7% to +118.4% | 6 | 6 | +72.3% | 6 |
| FY10E $2.53 (guide midpoint) (2010-02-19 to 2010-04-23) | 10 | +117.9% | +106.1% to +126.2% | 10 | 10 | +71.1% | 10 |
| FY10E $2.70 (guide midpoint) (2010-04-30 to 2010-07-30) | 14 | +93.8% | +74.6% to +124.6% | 14 | 14 | +61.9% | 14 |
| FY10E $2.80 (guide midpoint) (2010-08-04 to 2010-10-22) | 12 | +69.5% | +48.7% to +82.1% | 12 | 12 | +69.4% | 12 |
| FY10E $2.96 (guide midpoint) (2010-10-29 to 2010-12-31) | 10 | +49.4% | +44.3% to +53.7% | 10 | 10 | +47.6% | 8 |
| latest print Q3 FY09 (2010-01-08 to 2010-02-12) | 6 | +115.3% | +109.7% to +118.4% | 6 | 6 | +72.3% | 6 |
| latest print Q4 FY09 (2010-02-19 to 2010-04-23) | 10 | +117.9% | +106.1% to +126.2% | 10 | 10 | +71.1% | 10 |
| latest print Q1 FY10 (2010-04-30 to 2010-07-30) | 14 | +93.8% | +74.6% to +124.6% | 14 | 14 | +61.9% | 14 |
| latest print Q2 FY10 (2010-08-04 to 2010-10-22) | 12 | +69.5% | +48.7% to +82.1% | 12 | 12 | +69.4% | 12 |
| latest print Q3 FY10 (2010-10-29 to 2010-12-31) | 10 | +49.4% | +44.3% to +53.7% | 10 | 10 | +47.6% | 8 |

Three years: all 52 dates cleared the hurdle and beat SPY (+101.9% to +172.3%).

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-11-25) | 46 | +83.8% | +54.5% to +119.7% | 46 | 46 | +56.7% | 46 |
| class RICH, legacy tier ACCUMULATE (2011-11-11 to 2011-12-30) | 5 | +57.8% | +52.8% to +60.7% | 5 | 5 | +38.8% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2011-12-02 to 2011-12-02) | 1 | +61.7% | +61.7% to +61.7% | 1 | 1 | +44.2% | 1 |
| FY10E $2.96 (guide midpoint) (2011-01-07 to 2011-02-18) | 7 | +60.9% | +54.5% to +83.4% | 7 | 7 | +56.7% | 7 |
| FY11E $3.42 (guide midpoint) (2011-02-24 to 2011-04-21) | 9 | +83.8% | +71.2% to +88.1% | 9 | 9 | +63.4% | 9 |
| FY11E $3.54 (guide midpoint) (2011-04-29 to 2011-07-22) | 13 | +84.2% | +73.3% to +92.3% | 13 | 13 | +55.3% | 13 |
| FY11E $3.58 (guide midpoint) (2011-07-29 to 2011-10-21) | 13 | +91.3% | +76.0% to +119.7% | 13 | 13 | +55.4% | 13 |
| FY11E $3.70 (guide midpoint) (2011-10-28 to 2011-12-30) | 10 | +61.6% | +52.8% to +65.9% | 10 | 10 | +41.9% | 5 |
| latest print Q3 FY10 (2011-01-07 to 2011-02-18) | 7 | +60.9% | +54.5% to +83.4% | 7 | 7 | +56.7% | 7 |
| latest print Q4 FY10 (2011-02-24 to 2011-04-21) | 9 | +83.8% | +71.2% to +88.1% | 9 | 9 | +63.4% | 9 |
| latest print Q1 FY11 (2011-04-29 to 2011-07-22) | 13 | +84.2% | +73.3% to +92.3% | 13 | 13 | +55.3% | 13 |
| latest print Q2 FY11 (2011-07-29 to 2011-10-21) | 13 | +91.3% | +76.0% to +119.7% | 13 | 13 | +55.4% | 13 |
| latest print Q3 FY11 (2011-10-28 to 2011-12-30) | 10 | +61.6% | +52.8% to +65.9% | 10 | 10 | +41.9% | 5 |

Three years: all 52 dates cleared the hurdle and beat SPY (+113.4% to +181.9%).

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2012-01-06 to 2012-01-13) | 2 | +62.2% | +59.6% to +62.2% | 2 | 2 | +43.2% | 0 |
| class RICH, legacy tier WATCHLIST (2012-01-20 to 2012-02-03) | 3 | +61.2% | +58.2% to +64.7% | 3 | 3 | +41.5% | 0 |
| class CHEAP, legacy tier BUY (2012-02-10 to 2012-12-28) | 28 | +81.0% | +59.0% to +120.2% | 28 | 28 | +64.2% | 28 |
| class FAIR, legacy tier ACCUMULATE (2012-03-09 to 2012-06-22) | 9 | +56.4% | +50.4% to +66.4% | 9 | 9 | +35.6% | 5 |
| class CHEAP, legacy tier ACCUMULATE (2012-03-16 to 2012-05-18) | 2 | +66.0% | +56.8% to +66.0% | 2 | 2 | +39.8% | 2 |
| class FAIR, legacy tier WATCHLIST (2012-04-20 to 2012-05-11) | 3 | +43.1% | +39.6% to +51.8% | 3 | 2 | +24.9% | 3 |
| class RICH, legacy tier AVOID (2012-04-27 to 2012-04-27) | 1 | +39.3% | +39.3% to +39.3% | 1 | 1 | +20.9% | 0 |
| class FAIR, legacy tier BUY (2012-11-16 to 2012-12-07) | 2 | +107.1% | +99.9% to +107.1% | 2 | 2 | +66.3% | 0 |
| class RICH, legacy tier BUY (2012-11-23 to 2012-11-30) | 2 | +94.2% | +93.3% to +94.2% | 2 | 2 | +60.6% | 0 |
| FY11E $3.70 (guide midpoint) (2012-01-06 to 2012-02-03) | 5 | +61.2% | +58.2% to +64.7% | 5 | 5 | +41.5% | 0 |
| FY12E $4.32 (guide midpoint) (2012-02-10 to 2012-04-27) | 12 | +66.0% | +39.3% to +83.1% | 12 | 12 | +37.2% | 7 |
| FY12E $4.52 (guide midpoint) (2012-05-02 to 2012-07-20) | 12 | +56.8% | +39.6% to +78.8% | 12 | 11 | +39.8% | 12 |
| FY12E $4.61 (guide midpoint) (2012-07-27 to 2012-10-19) | 13 | +81.0% | +72.7% to +91.9% | 13 | 13 | +65.8% | 13 |
| FY12E $4.66 (guide midpoint) (2012-10-26 to 2012-12-28) | 10 | +101.6% | +93.3% to +120.2% | 10 | 10 | +66.3% | 6 |
| latest print Q3 FY11 (2012-01-06 to 2012-02-03) | 5 | +61.2% | +58.2% to +64.7% | 5 | 5 | +41.5% | 0 |
| latest print Q4 FY11 (2012-02-10 to 2012-04-27) | 12 | +66.0% | +39.3% to +83.1% | 12 | 12 | +37.2% | 7 |
| latest print Q1 FY12 (2012-05-02 to 2012-07-20) | 12 | +56.8% | +39.6% to +78.8% | 12 | 11 | +39.8% | 12 |
| latest print Q2 FY12 (2012-07-27 to 2012-10-19) | 13 | +81.0% | +72.7% to +91.9% | 13 | 13 | +65.8% | 13 |
| latest print Q3 FY12 (2012-10-26 to 2012-12-28) | 10 | +101.6% | +93.3% to +120.2% | 10 | 10 | +66.3% | 6 |

Three years: all 52 dates cleared the hurdle and beat SPY (+108.1% to +213.0%).

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2013-01-04 to 2013-07-19) | 15 | +101.7% | +99.8% to +109.6% | 15 | 15 | +64.7% | 0 |
| class CHEAP, legacy tier BUY (2013-01-11 to 2013-04-19) | 13 | +105.7% | +95.0% to +115.4% | 13 | 13 | +62.2% | 13 |
| class FAIR, legacy tier BUY (2013-04-26 to 2013-04-26) | 1 | +115.5% | +115.5% to +115.5% | 1 | 1 | +63.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2013-07-26 to 2013-12-31) | 23 | +97.9% | +88.0% to +122.4% | 23 | 23 | +67.0% | 0 |
| class RICH, legacy tier WATCHLIST (2013-10-18 to 2013-10-18) | 1 | +89.7% | +89.7% to +89.7% | 1 | 1 | +61.0% | 0 |
| FY12E $4.66 (guide midpoint) (2013-01-04 to 2013-02-01) | 5 | +106.2% | +100.6% to +113.4% | 5 | 5 | +72.0% | 2 |
| FY13E $5.62 (guide midpoint) (2013-02-08 to 2013-04-19) | 11 | +103.6% | +95.0% to +115.4% | 11 | 11 | +60.2% | 11 |
| FY13E $5.69 (guide midpoint) (2013-04-26 to 2013-07-19) | 13 | +101.7% | +99.8% to +115.5% | 13 | 13 | +63.0% | 0 |
| FY13E $5.84 (guide midpoint) (2013-07-26 to 2013-10-18) | 13 | +95.9% | +88.0% to +106.6% | 13 | 13 | +63.6% | 0 |
| FY13E $5.93 (guide midpoint) (2013-10-25 to 2013-12-31) | 11 | +106.6% | +95.2% to +122.4% | 11 | 11 | +79.1% | 0 |
| latest print Q3 FY12 (2013-01-04 to 2013-02-01) | 5 | +106.2% | +100.6% to +113.4% | 5 | 5 | +72.0% | 2 |
| latest print Q4 FY12 (2013-02-08 to 2013-04-19) | 11 | +103.6% | +95.0% to +115.4% | 11 | 11 | +60.2% | 11 |
| latest print Q1 FY13 (2013-04-26 to 2013-07-19) | 13 | +101.7% | +99.8% to +115.5% | 13 | 13 | +63.0% | 0 |
| latest print Q2 FY13 (2013-07-26 to 2013-10-18) | 13 | +95.9% | +88.0% to +106.6% | 13 | 13 | +63.6% | 0 |
| latest print Q3 FY13 (2013-10-25 to 2013-12-31) | 11 | +106.6% | +95.2% to +122.4% | 11 | 11 | +79.1% | 0 |

Three years: all 53 dates cleared the hurdle and beat SPY (+107.6% to +184.0%).

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2014-01-10 to 2014-10-31) | 7 | +67.7% | +49.8% to +80.6% | 7 | 7 | +56.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2014-01-31 to 2014-10-17) | 31 | +79.8% | +62.2% to +99.2% | 31 | 31 | +68.7% | 0 |
| class RICH, legacy tier BUY (2014-04-11 to 2014-04-11) | 1 | +88.1% | +88.1% to +88.1% | 1 | 1 | +73.8% | 0 |
| class FAIR, legacy tier ACCUMULATE (2014-05-16 to 2014-10-10) | 4 | +86.3% | +78.9% to +92.6% | 4 | 4 | +75.3% | 0 |
| class RICH, legacy tier AVOID (2014-11-07 to 2014-12-26) | 8 | +46.6% | +44.2% to +50.8% | 8 | 8 | +46.2% | 0 |
| FY13E $5.93 (guide midpoint) (2014-01-10 to 2014-01-31) | 4 | +80.6% | +71.4% to +99.2% | 4 | 4 | +77.3% | 0 |
| FY14E $6.79 (guide midpoint) (2014-02-07 to 2014-04-17) | 11 | +81.1% | +62.2% to +88.1% | 11 | 11 | +63.5% | 0 |
| FY14E $6.87 (guide midpoint) (2014-04-25 to 2014-07-18) | 13 | +78.9% | +68.7% to +83.0% | 13 | 13 | +68.7% | 0 |
| FY14E $7.05 (guide midpoint) (2014-07-25 to 2014-10-17) | 13 | +83.3% | +78.2% to +92.6% | 13 | 13 | +71.8% | 0 |
| FY14E $7.21 (guide midpoint) (2014-10-24 to 2014-12-26) | 10 | +47.1% | +44.2% to +63.8% | 10 | 10 | +48.4% | 0 |
| latest print Q3 FY13 (2014-01-10 to 2014-01-31) | 4 | +80.6% | +71.4% to +99.2% | 4 | 4 | +77.3% | 0 |
| latest print Q4 FY13 (2014-02-07 to 2014-04-17) | 11 | +81.1% | +62.2% to +88.1% | 11 | 11 | +63.5% | 0 |
| latest print Q1 FY14 (2014-04-25 to 2014-07-18) | 13 | +78.9% | +68.7% to +83.0% | 13 | 13 | +68.7% | 0 |
| latest print Q2 FY14 (2014-07-25 to 2014-10-17) | 13 | +83.3% | +78.2% to +92.6% | 13 | 13 | +71.8% | 0 |
| latest print Q3 FY14 (2014-10-24 to 2014-12-26) | 10 | +47.1% | +44.2% to +63.8% | 10 | 10 | +48.4% | 0 |

Three years: 23 of 51 dates cleared the hurdle and 31 beat SPY (+13.0% to +111.5%).

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | -2.2% | -26.6% to +52.6% | 5 | 16 | +15.6% | 37 |
| FY14E $7.21 (guide midpoint) (2015-01-02 to 2015-01-30) | 5 | +44.9% | +39.4% to +52.6% | 5 | 5 | +43.8% | 0 |
| FY15E $8.25 (guide midpoint) (2015-02-06 to 2015-04-17) | 11 | +27.1% | +15.9% to +31.7% | 0 | 10 | +29.8% | 1 |
| FY15E $8.47 (guide midpoint) (2015-04-24 to 2015-07-24) | 14 | +8.1% | -26.6% to +17.4% | 0 | 1 | +19.8% | 13 |
| FY15E $8.64 (guide midpoint) (2015-07-31 to 2015-10-23) | 13 | -17.0% | -22.0% to -14.6% | 0 | 0 | +1.3% | 13 |
| FY15E $8.99 (guide midpoint) (2015-10-30 to 2015-12-31) | 10 | -5.1% | -23.6% to -0.7% | 0 | 0 | -7.8% | 10 |
| latest print Q3 FY14 (2015-01-02 to 2015-01-30) | 5 | +44.9% | +39.4% to +52.6% | 5 | 5 | +43.8% | 0 |
| latest print Q4 FY14 (2015-02-06 to 2015-04-17) | 11 | +27.1% | +15.9% to +31.7% | 0 | 10 | +29.8% | 1 |
| latest print Q1 FY15 (2015-04-24 to 2015-07-24) | 14 | +8.1% | -26.6% to +17.4% | 0 | 1 | +19.8% | 13 |
| latest print Q2 FY15 (2015-07-31 to 2015-10-23) | 13 | -17.0% | -22.0% to -14.6% | 0 | 0 | +1.3% | 13 |
| latest print Q3 FY15 (2015-10-30 to 2015-12-31) | 10 | -5.1% | -23.6% to -0.7% | 0 | 0 | -7.8% | 10 |

Three years: none of 53 dates cleared the hurdle and 3 beat SPY (-2.1% to +46.5%).

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 45 | +8.5% | -17.9% to +26.8% | 0 | 4 | -11.5% | 41 |
| class RICH, legacy tier WATCHLIST (2016-02-12 to 2016-11-18) | 7 | +23.7% | -2.6% to +35.0% | 2 | 2 | +4.2% | 5 |
| FY15E $8.99 (guide midpoint) (2016-01-08 to 2016-02-05) | 5 | +10.8% | +1.8% to +13.7% | 0 | 0 | -2.6% | 5 |
| FY16E $10.30 (guide midpoint) (2016-02-12 to 2016-07-22) | 24 | -0.2% | -17.9% to +8.8% | 0 | 0 | -13.2% | 24 |
| FY16E $10.50 (guide midpoint) (2016-07-29 to 2016-10-21) | 13 | +21.6% | +3.4% to +24.4% | 0 | 0 | -7.9% | 13 |
| FY16E $10.63 (guide midpoint) (2016-10-28 to 2016-12-30) | 10 | +24.7% | +16.7% to +35.0% | 2 | 6 | +4.6% | 4 |
| latest print Q3 FY15 (2016-01-08 to 2016-02-05) | 5 | +10.8% | +1.8% to +13.7% | 0 | 0 | -2.6% | 5 |
| latest print Q4 FY15 (2016-02-12 to 2016-04-22) | 11 | -9.2% | -17.9% to -1.9% | 0 | 0 | -14.7% | 11 |
| latest print Q1 FY16 (2016-04-29 to 2016-07-22) | 13 | +4.5% | -2.4% to +8.8% | 0 | 0 | -13.0% | 13 |
| latest print Q2 FY16 (2016-07-29 to 2016-10-21) | 13 | +21.6% | +3.4% to +24.4% | 0 | 0 | -7.9% | 13 |
| latest print Q3 FY16 (2016-10-28 to 2016-12-30) | 10 | +24.7% | +16.7% to +35.0% | 2 | 6 | +4.6% | 4 |

Three years: 11 of 52 dates cleared the hurdle and 19 beat SPY (+25.2% to +69.3%).

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-01-20) | 3 | +21.3% | +21.3% to +28.3% | 0 | 3 | +6.3% | 0 |
| class RICH, legacy tier WATCHLIST (2017-01-27 to 2017-02-03) | 2 | +33.4% | +27.9% to +33.4% | 1 | 2 | +15.8% | 0 |
| class FAIR, legacy tier ACCUMULATE (2017-02-09 to 2017-03-24) | 3 | +34.9% | +31.1% to +38.5% | 2 | 3 | +15.0% | 3 |
| class CHEAP, legacy tier BUY (2017-02-17 to 2017-11-03) | 29 | +83.4% | +43.9% to +123.3% | 29 | 29 | +74.4% | 29 |
| class CHEAP, legacy tier ACCUMULATE (2017-02-24 to 2017-03-10) | 3 | +37.1% | +35.0% to +42.9% | 3 | 3 | +14.7% | 3 |
| class RICH, legacy tier BUY (2017-05-05 to 2017-12-29) | 10 | +83.7% | +42.8% to +102.7% | 10 | 10 | +62.0% | 0 |
| class FAIR, legacy tier BUY (2017-05-19 to 2017-11-10) | 2 | +104.8% | +40.4% to +104.8% | 2 | 2 | +75.9% | 0 |
| FY16E $10.63 (guide midpoint) (2017-01-06 to 2017-02-03) | 5 | +27.9% | +21.3% to +33.4% | 1 | 5 | +8.8% | 0 |
| FY17E $12.10 (guide midpoint) (2017-02-09 to 2017-07-21) | 24 | +50.5% | +31.1% to +123.3% | 23 | 24 | +32.9% | 21 |
| FY17E $11.82 (guide midpoint) (2017-07-28 to 2017-10-20) | 13 | +90.3% | +80.4% to +100.8% | 13 | 13 | +79.2% | 13 |
| FY17E $11.87 (guide midpoint) (2017-10-27 to 2017-12-29) | 10 | +101.9% | +77.5% to +105.7% | 10 | 10 | +71.9% | 1 |
| latest print Q3 FY16 (2017-01-06 to 2017-02-03) | 5 | +27.9% | +21.3% to +33.4% | 1 | 5 | +8.8% | 0 |
| latest print Q4 FY16 (2017-02-09 to 2017-04-21) | 11 | +42.9% | +31.1% to +61.2% | 10 | 11 | +16.1% | 11 |
| latest print Q1 FY17 (2017-04-28 to 2017-07-21) | 13 | +64.2% | +40.4% to +123.3% | 13 | 13 | +48.1% | 10 |
| latest print Q2 FY17 (2017-07-28 to 2017-10-20) | 13 | +90.3% | +80.4% to +100.8% | 13 | 13 | +79.2% | 13 |
| latest print Q3 FY17 (2017-10-27 to 2017-12-29) | 10 | +101.9% | +77.5% to +105.7% | 10 | 10 | +71.9% | 1 |

Three years: 41 of 52 dates cleared the hurdle and 49 beat SPY (+2.0% to +144.2%).

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2018-01-05 to 2018-10-19) | 13 | +38.0% | +31.7% to +68.9% | 11 | 13 | +22.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2018-01-19 to 2018-01-26) | 2 | +61.4% | +56.4% to +61.4% | 2 | 2 | +44.6% | 0 |
| class CHEAP, legacy tier BUY (2018-02-09 to 2018-07-27) | 25 | +49.9% | +9.0% to +68.7% | 22 | 25 | +48.7% | 25 |
| class FAIR, legacy tier BUY (2018-08-03 to 2018-12-28) | 12 | +35.4% | +26.1% to +51.9% | 7 | 4 | +26.9% | 7 |
| FY17E $11.87 (guide midpoint) (2018-01-05 to 2018-02-02) | 5 | +61.4% | +56.4% to +68.9% | 5 | 5 | +50.3% | 0 |
| FY18E $15.15 (guide midpoint) (2018-02-09 to 2018-04-20) | 11 | +54.1% | +9.0% to +68.7% | 8 | 11 | +60.0% | 11 |
| FY18E $15.35 (guide midpoint) (2018-04-27 to 2018-07-20) | 13 | +49.6% | +46.8% to +54.4% | 13 | 13 | +44.5% | 13 |
| FY18E $15.75 (guide midpoint) (2018-07-27 to 2018-10-19) | 13 | +38.0% | +31.7% to +51.9% | 11 | 13 | +22.9% | 1 |
| FY18E $16.00 (guide midpoint) (2018-10-26 to 2018-12-28) | 10 | +33.6% | +26.1% to +39.8% | 5 | 2 | +23.1% | 7 |
| latest print Q3 FY17 (2018-01-05 to 2018-02-02) | 5 | +61.4% | +56.4% to +68.9% | 5 | 5 | +50.3% | 0 |
| latest print Q4 FY17 (2018-02-09 to 2018-04-20) | 11 | +54.1% | +9.0% to +68.7% | 8 | 11 | +60.0% | 11 |
| latest print Q1 FY18 (2018-04-27 to 2018-07-20) | 13 | +49.6% | +46.8% to +54.4% | 13 | 13 | +44.5% | 13 |
| latest print Q2 FY18 (2018-07-27 to 2018-10-19) | 13 | +38.0% | +31.7% to +51.9% | 11 | 13 | +22.9% | 1 |
| latest print Q3 FY18 (2018-10-26 to 2018-12-28) | 10 | +33.6% | +26.1% to +39.8% | 5 | 2 | +23.1% | 7 |

Three years: all 52 dates cleared the hurdle and beat SPY (+65.0% to +142.1%).

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2019-01-04 to 2019-08-30) | 25 | +44.1% | +21.6% to +62.5% | 19 | 7 | +25.4% | 20 |
| class RICH, legacy tier BUY (2019-02-15 to 2019-10-18) | 15 | +49.8% | +11.6% to +58.3% | 12 | 7 | +24.1% | 3 |
| class RICH, legacy tier ACCUMULATE (2019-04-05 to 2019-12-27) | 12 | +46.1% | +26.9% to +58.4% | 10 | 3 | +22.9% | 2 |
| FY18E $16.00 (guide midpoint) (2019-01-04 to 2019-02-01) | 5 | +32.8% | +25.9% to +42.8% | 4 | 0 | +23.3% | 2 |
| FY19E $17.42 (guide midpoint) (2019-02-08 to 2019-10-18) | 37 | +47.2% | +11.6% to +62.5% | 27 | 14 | +25.8% | 23 |
| FY19E $17.80 (guide midpoint) (2019-10-25 to 2019-12-27) | 10 | +48.4% | +41.8% to +58.4% | 10 | 3 | +22.9% | 0 |
| latest print Q3 FY18 (2019-01-04 to 2019-02-01) | 5 | +32.8% | +25.9% to +42.8% | 4 | 0 | +23.3% | 2 |
| latest print Q4 FY18 (2019-02-08 to 2019-04-18) | 11 | +27.9% | +11.6% to +32.8% | 1 | 0 | +13.2% | 8 |
| latest print Q1 FY19 (2019-04-26 to 2019-07-19) | 13 | +47.2% | +37.2% to +56.7% | 13 | 6 | +24.1% | 9 |
| latest print Q2 FY19 (2019-07-26 to 2019-10-18) | 13 | +58.1% | +46.3% to +62.5% | 13 | 8 | +29.9% | 6 |
| latest print Q3 FY19 (2019-10-25 to 2019-12-27) | 10 | +48.4% | +41.8% to +58.4% | 10 | 3 | +22.9% | 0 |

Three years: all 52 dates cleared the hurdle and beat SPY (+53.8% to +104.5%).

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2020-01-03 to 2020-07-24) | 12 | +54.5% | +39.0% to +58.6% | 12 | 12 | +49.9% | 0 |
| class RICH, legacy tier BUY (2020-01-31 to 2020-06-12) | 7 | +56.1% | +41.4% to +83.9% | 7 | 7 | +56.2% | 0 |
| class CHEAP, legacy tier BUY (2020-02-07 to 2020-12-31) | 19 | +87.6% | +63.5% to +161.6% | 19 | 19 | +55.8% | 19 |
| class FAIR, legacy tier WATCHLIST (2020-07-31 to 2020-07-31) | 1 | +47.4% | +47.4% to +47.4% | 1 | 1 | +35.6% | 0 |
| class FAIR, legacy tier ACCUMULATE (2020-08-07 to 2020-10-23) | 9 | +52.4% | +49.2% to +60.0% | 9 | 9 | +41.8% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2020-09-25 to 2020-12-24) | 5 | +58.2% | +53.5% to +80.5% | 5 | 5 | +48.8% | 5 |
| FY19E $17.80 (guide midpoint) (2020-01-03 to 2020-01-31) | 5 | +54.5% | +52.7% to +58.6% | 5 | 5 | +30.3% | 0 |
| FY20E $19.08 (guide midpoint) (2020-02-07 to 2020-04-17) | 11 | +90.5% | +63.5% to +161.6% | 11 | 11 | +66.6% | 11 |
| FY20E $17.88 (FY19's) (2020-04-24 to 2020-12-31) | 37 | +56.4% | +39.0% to +93.2% | 37 | 37 | +51.3% | 13 |
| latest print Q3 FY19 (2020-01-03 to 2020-01-31) | 5 | +54.5% | +52.7% to +58.6% | 5 | 5 | +30.3% | 0 |
| latest print Q4 FY19 (2020-02-07 to 2020-04-17) | 11 | +90.5% | +63.5% to +161.6% | 11 | 11 | +66.6% | 11 |
| latest print Q1 FY20 (2020-04-24 to 2020-07-24) | 14 | +55.1% | +39.0% to +83.9% | 14 | 14 | +54.1% | 0 |
| latest print Q2 FY20 (2020-07-31 to 2020-10-23) | 13 | +53.5% | +47.4% to +60.0% | 13 | 13 | +42.2% | 3 |
| latest print Q3 FY20 (2020-10-30 to 2020-12-31) | 10 | +86.5% | +76.7% to +93.2% | 10 | 10 | +54.8% | 10 |

Three years: all 53 dates cleared the hurdle and beat SPY (+83.7% to +209.4%).

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2021-01-08 to 2021-12-31) | 6 | +57.9% | +34.5% to +76.3% | 6 | 6 | +36.6% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2021-01-15 to 2021-01-15) | 1 | +74.7% | +74.7% to +74.7% | 1 | 1 | +52.3% | 1 |
| class CHEAP, legacy tier BUY (2021-01-22 to 2021-11-26) | 25 | +69.6% | +48.6% to +90.6% | 25 | 25 | +44.8% | 25 |
| class FAIR, legacy tier BUY (2021-03-12 to 2021-12-23) | 20 | +54.7% | +38.6% to +69.9% | 20 | 20 | +39.7% | 0 |
| FY20E $17.88 (FY19's) (2021-01-08 to 2021-02-05) | 5 | +76.3% | +73.5% to +81.3% | 5 | 5 | +56.0% | 4 |
| FY21E $22.80 (guide midpoint) (2021-02-12 to 2021-04-23) | 11 | +69.7% | +60.0% to +90.6% | 11 | 11 | +51.2% | 4 |
| FY21E $24.85 (guide midpoint) (2021-04-30 to 2021-07-23) | 13 | +67.3% | +54.0% to +75.4% | 13 | 13 | +39.3% | 8 |
| FY21E $26.90 (guide midpoint) (2021-07-30 to 2021-10-22) | 13 | +53.8% | +36.7% to +62.0% | 13 | 13 | +41.5% | 5 |
| FY21E $29.35 (guide midpoint) (2021-10-29 to 2021-12-31) | 10 | +48.7% | +34.5% to +55.3% | 10 | 10 | +37.1% | 5 |
| latest print Q3 FY20 (2021-01-08 to 2021-02-05) | 5 | +76.3% | +73.5% to +81.3% | 5 | 5 | +56.0% | 4 |
| latest print Q4 FY20 (2021-02-12 to 2021-04-23) | 11 | +69.7% | +60.0% to +90.6% | 11 | 11 | +51.2% | 4 |
| latest print Q1 FY21 (2021-04-30 to 2021-07-23) | 13 | +67.3% | +54.0% to +75.4% | 13 | 13 | +39.3% | 8 |
| latest print Q2 FY21 (2021-07-30 to 2021-10-22) | 13 | +53.8% | +36.7% to +62.0% | 13 | 13 | +41.5% | 5 |
| latest print Q3 FY21 (2021-10-29 to 2021-12-31) | 10 | +48.7% | +34.5% to +55.3% | 10 | 10 | +37.1% | 5 |

Three years: all 52 dates cleared the hurdle and beat SPY (+67.1% to +142.1%).

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2022-01-07 to 2022-01-14) | 2 | +40.4% | +35.6% to +40.4% | 2 | 2 | +34.2% | 0 |
| class CHEAP, legacy tier BUY (2022-01-21 to 2022-07-08) | 25 | +60.5% | +50.3% to +77.8% | 25 | 25 | +43.8% | 25 |
| class RICH, legacy tier BUY (2022-07-15 to 2022-10-21) | 15 | +60.3% | +52.3% to +64.3% | 15 | 13 | +45.0% | 0 |
| class RICH, legacy tier WATCHLIST (2022-10-28 to 2022-12-30) | 5 | +44.7% | +39.8% to +45.2% | 5 | 0 | +26.3% | 0 |
| class RICH, legacy tier ACCUMULATE (2022-11-04 to 2022-12-23) | 5 | +50.6% | +41.9% to +56.3% | 5 | 0 | +31.0% | 0 |
| FY21E $29.35 (guide midpoint) (2022-01-07 to 2022-02-04) | 5 | +58.9% | +35.6% to +62.0% | 5 | 5 | +42.8% | 3 |
| FY22E $32.60 (guide midpoint) (2022-02-11 to 2022-12-30) | 34 | +55.3% | +39.8% to +77.8% | 34 | 24 | +39.6% | 22 |
| FY22E $31.50 (guide midpoint) (2022-07-29 to 2022-10-21) | 13 | +60.8% | +52.3% to +64.3% | 13 | 11 | +42.7% | 0 |
| latest print Q3 FY21 (2022-01-07 to 2022-02-04) | 5 | +58.9% | +35.6% to +62.0% | 5 | 5 | +42.8% | 3 |
| latest print Q4 FY21 (2022-02-11 to 2022-04-22) | 11 | +59.9% | +50.3% to +69.3% | 11 | 11 | +37.9% | 11 |
| latest print Q1 FY22 (2022-04-29 to 2022-07-22) | 13 | +59.8% | +51.5% to +77.8% | 13 | 13 | +56.0% | 11 |
| latest print Q2 FY22 (2022-07-29 to 2022-10-21) | 13 | +60.8% | +52.3% to +64.3% | 13 | 11 | +42.7% | 0 |
| latest print Q3 FY22 (2022-10-28 to 2022-12-30) | 10 | +45.1% | +39.8% to +56.3% | 10 | 0 | +30.3% | 0 |

Three years: all 52 dates cleared the hurdle and 46 beat SPY (+62.6% to +142.1%).

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2023-01-06 to 2023-07-21) | 7 | +45.3% | +39.2% to +47.7% | 7 | 4 | +30.2% | 0 |
| class RICH, legacy tier ACCUMULATE (2023-01-13 to 2023-12-01) | 29 | +54.2% | +43.8% to +71.4% | 29 | 24 | +37.6% | 0 |
| class RICH, legacy tier BUY (2023-01-27 to 2023-10-20) | 11 | +66.3% | +58.1% to +77.5% | 11 | 11 | +42.6% | 0 |
| class FAIR, legacy tier BUY (2023-10-27 to 2023-10-27) | 1 | +55.4% | +55.4% to +55.4% | 1 | 0 | +48.6% | 1 |
| class FAIR, legacy tier ACCUMULATE (2023-12-08 to 2023-12-29) | 4 | +50.0% | +44.6% to +55.6% | 4 | 2 | +48.4% | 4 |
| FY22E $32.60 (guide midpoint) (2023-01-06 to 2023-02-03) | 5 | +53.4% | +43.7% to +66.3% | 5 | 2 | +40.2% | 0 |
| FY23E $36.00 (guide midpoint) (2023-02-10 to 2023-04-21) | 11 | +61.4% | +51.1% to +68.9% | 11 | 10 | +36.6% | 0 |
| FY23E $36.75 (guide midpoint) (2023-04-28 to 2023-07-21) | 13 | +47.7% | +39.2% to +53.1% | 13 | 11 | +31.3% | 0 |
| FY23E $37.30 (guide midpoint) (2023-07-28 to 2023-10-20) | 13 | +65.8% | +57.2% to +77.5% | 13 | 13 | +40.0% | 0 |
| FY23E $38.05 (guide midpoint) (2023-10-27 to 2023-12-29) | 10 | +50.4% | +44.4% to +55.6% | 10 | 5 | +47.8% | 5 |
| latest print Q3 FY22 (2023-01-06 to 2023-02-03) | 5 | +53.4% | +43.7% to +66.3% | 5 | 2 | +40.2% | 0 |
| latest print Q4 FY22 (2023-02-10 to 2023-04-21) | 11 | +61.4% | +51.1% to +68.9% | 11 | 10 | +36.6% | 0 |
| latest print Q1 FY23 (2023-04-28 to 2023-07-21) | 13 | +47.7% | +39.2% to +53.1% | 13 | 11 | +31.3% | 0 |
| latest print Q2 FY23 (2023-07-28 to 2023-10-20) | 13 | +65.8% | +57.2% to +77.5% | 13 | 13 | +40.0% | 0 |
| latest print Q3 FY23 (2023-10-27 to 2023-12-29) | 10 | +50.4% | +44.4% to +55.6% | 10 | 5 | +47.8% | 5 |

Three years (51 dates with one): 16 cleared the hurdle and 4 beat SPY (+33.8% to +95.7%).

## 2024 (52 dates; 51 with a two-year horizon, to 2024-12-20)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2024-01-05 to 2024-05-24) | 2 | +46.8% | +39.4% to +46.8% | 2 | 0 | +52.9% | 2 |
| class FAIR, legacy tier ACCUMULATE (2024-01-12 to 2024-01-12) | 1 | +50.5% | +50.5% to +50.5% | 1 | 1 | +48.7% | 1 |
| class RICH, legacy tier WATCHLIST (2024-01-19 to 2024-11-01) | 22 | +19.7% | +10.3% to +47.0% | 3 | 1 | +27.1% | 19 |
| class RICH, legacy tier ACCUMULATE (2024-02-09 to 2024-07-19) | 10 | +31.8% | +20.4% to +37.9% | 4 | 0 | +37.6% | 6 |
| class RICH, legacy tier BUY (2024-05-03 to 2024-06-14) | 4 | +36.8% | +31.2% to +43.2% | 3 | 0 | +42.3% | 1 |
| class CHEAP, legacy tier BUY (2024-05-31 to 2024-06-07) | 2 | +38.4% | +35.3% to +38.4% | 2 | 0 | +49.5% | 2 |
| class RICH, legacy tier AVOID (2024-10-11 to 2024-12-20) | 10 | +10.7% | +6.1% to +16.2% | 0 | 0 | +12.7% | 10 |
| FY23E $38.05 (guide midpoint) (2024-01-05 to 2024-02-02) | 5 | +46.8% | +38.2% to +50.5% | 5 | 2 | +39.4% | 2 |
| FY24E $41.30 (guide midpoint) (2024-02-09 to 2024-04-19) | 11 | +29.6% | +12.2% to +37.9% | 3 | 0 | +32.3% | 8 |
| FY24E $41.60 (guide midpoint) (2024-04-26 to 2024-07-19) | 13 | +33.8% | +20.4% to +43.2% | 7 | 0 | +41.3% | 9 |
| FY24E $41.00 (guide midpoint) (2024-07-26 to 2024-10-18) | 13 | +17.5% | +9.2% to +24.8% | 0 | 0 | +25.7% | 13 |
| FY24E $40.85 (guide midpoint) (2024-10-25 to 2024-12-20) | 9 | +12.8% | +6.1% to +16.2% | 0 | 0 | +11.7% | 9 |
| latest print Q3 FY23 (2024-01-05 to 2024-02-02) | 5 | +46.8% | +38.2% to +50.5% | 5 | 2 | +39.4% | 2 |
| latest print Q4 FY23 (2024-02-09 to 2024-04-19) | 11 | +29.6% | +12.2% to +37.9% | 3 | 0 | +32.3% | 8 |
| latest print Q1 FY24 (2024-04-26 to 2024-07-19) | 13 | +33.8% | +20.4% to +43.2% | 7 | 0 | +41.3% | 9 |
| latest print Q2 FY24 (2024-07-26 to 2024-10-18) | 13 | +17.5% | +9.2% to +24.8% | 0 | 0 | +25.7% | 13 |
| latest print Q3 FY24 (2024-10-25 to 2024-12-20) | 9 | +12.8% | +6.1% to +16.2% | 0 | 0 | +11.7% | 9 |

No date has a three-year horizon yet. Over one year all 52 rose (+11.1% to +43.3%) and 47 beat SPY.

## 2025-2026 (103 dates; no two-year horizon yet)

- **2025: RICH and AVOID on all 52 dates.** Over one year (51 dates, to 2025-12-19) the entries returned -20.2% to +18.7%, median -3.9%, and one beat SPY (median 25.3 points behind).
- **2026: RICH on 49, FAIR on 2.** Only six-month outcomes exist (25 dates, to 2026-06-18): -13.2% to +10.8%, median -4.4%, 6 beating SPY. Too short to read.
- The within-two-year figures in the `outcome.json` of every date after 2024-12-20 cover part of the window, to the close of 2026-12-23, and are not used here. The last date, 2026-12-18, has no horizon.

## What the labels of 2008-2009 suggest (hypotheses only)

- **The call held on all 105 dates.** 102 cleared the two-year hurdle and 95 beat SPY; the median two-year return was +75.1%. With one class throughout, the series cannot show whether the class separates good dates
  from bad: buying on any date worked. The evidence is one company in one recovery, and the weekly windows overlap, so it is far fewer than 105 independent tests.
- **The right label came partly from the wrong reason.** From the Q3 FY08 to the Q2 FY09 print, CSK's sales put BASE at +65% to +82%/yr and the two-year BASE price at $84-124. The shares were worth
  $55-67 two years on, on the dates sampled. On 36 of those 52 dates the outcome landed nearest the BEAR scenario although the return cleared the hurdle. The class held; the scenario prices did not.
- **A stricter growth reading would have been wrong here.** Comparable store sales instead of reported growth turns 29 of those dates RICH or FAIR, and every one of the 52 cleared the hurdle. This is no argument
  for the rule: the return came from margins and EPS, which the growth input does not measure.
- **Closes at or below the EPP floor did better:** a median of +98.4% on 21 dates, against +67.8% on the 84 above it. The groups were compared after seeing the outcomes.
- **February to July 2009 was the weakest stretch against SPY:** 14 of 24 dates beat it, because the market itself rebounded from its low.
- **Drawdowns stayed moderate:** at worst -31.8% within two years, from 2008-01-04.

## What the labels of 2010-2013 suggest (hypotheses only)

- **Every one of the 209 dates cleared the two-year hurdle, and 208 beat SPY.** The median two-year return was +87.4%, the lowest +39.3% (2012-04-27). So the call held on all 140 CHEAP dates, on 8 of 17 FAIR and on none of the
  52 RICH ones. The weekly windows overlap and it is one company in one bull market: far fewer than 209 independent tests.
- **RICH was wrong each time, and not only by a little.** The 52 RICH dates had a median of +98.3%, more than the 84.0% of the CHEAP ones, because 39 of them fall in 2013, when every date did well. A high multiple against
  the stock's own ten years did not mark a poor entry here.
- **Within a year the class did rank a little.** In 2012 the 30 CHEAP dates returned a median +80.0%, the 22 others +58.9%. In 2013 the 13 CHEAP and 39 RICH dates were nearly level (+105.7% and +100.6%).
- **The scenarios were too low.** The price two years on landed nearest XBULL on 118 dates and nearest BULL on 91, never nearest BASE or BEAR. In 2008-2009 it was the other way round: CSK's sales inflated BASE. From 2011
  BASE carried only guided sales, the margin step and a share count that still grew, while the company was buying back stock.
- **Distance to the EPP floor ranked the dates, unevenly:** medians of +91.6%, +90.4% and +62.2% from the nearest third to the farthest. The split was made after seeing the outcomes.
- **April to mid-June 2012 was the weakest entry.** The multiple reached the top of its ten-year range on 2012-04-27, the only AVOID, and that date has the lowest return. The second quarter's sales miss followed, and the
  deepest drawdown of the batch was -25.1%.

## What the labels of 2014-2017 suggest (hypotheses only)

- **The first dates that did badly.** 105 of 208 cleared the two-year hurdle and 125 beat SPY; the median two-year return was +33%. In 2015 it was -2.2% and in 2016 +8.5%, against +79% in 2014 and mostly +40% to +120% from spring 2017. The weekly
  windows overlap, and it is one company with one fall: far fewer than 208 independent tests.
- **Here the class did rank.** All 32 CHEAP dates cleared the hurdle and beat SPY (median +81.8%), against 65 and 84 of the 167 RICH ones (median +23.8%). All 32 lie in 2017, around the fall of that July, so this is one episode.
- **RICH was right in 2015-2016 and wrong on both sides of it.** The call held on 83 of 105 dates of those two years and on none of the 62 RICH dates of 2014 and 2017. The stock was already RICH from late 2011, so a reader who left at the first RICH
  missed a multiple of that price before the label came good.
- **AVOID was the sharper mark:** a median of +8.5% on 109 dates, against +83.6% for BUY and +79.5% for ACCUMULATE. The eight AVOID dates of 2014 still returned +44% to +51%.
- **Distance to the EPP floor ranked the dates in order:** medians of +82.8%, +27.0% and +1.8% from the nearest third to the farthest. In 2010-2013 the same split was uneven. It was made after seeing the outcomes.
- **The best and the worst date lie two years apart.** From 2015-07-10 (27.9x earnings, 74% above the floor) the stock lost 26.6%; from 2017-07-07 (14.3x, 2% above it) it returned +123.3%. The guides were raised after the first and cut after the second, so the multiple moved the outcome more than the guide did.
- **The BEAR scenario was never the nearest** two years on: XBULL on 56 dates, BULL on 106, BASE on 46.
- **The ten RICH dates of late spring and autumn 2017 are the misses that matter:** all beat SPY, at a median of +82.8%. They sit near a line: eight follow the October guide, at 18x to 21x earnings with BASE growth down to +3.2%.

## What the labels of 2018-2021 suggest (hypotheses only)

- **Nearly every date did well.** 188 of 209 cleared the two-year hurdle, 166 beat SPY and all 209 beat both over three years; the median two-year return was +52.5%. The weekly windows overlap, and it is one company in one long rise: far fewer than 209 independent tests.
- **CHEAP was right on all 75 dates** (median +63.5%, +51.9 points against SPY). The 25 of 2018 and the 11 of February to April 2020 follow guides that put the multiple near or below its median; the others follow the withdrawal and the guides of 2021.
- **RICH held on 5 of 61 dates,** all in 2019, and FAIR on 27 of 73. RICH returned a median of +49.8%, no less than FAIR's +49.2%. Both lagged CHEAP, chiefly against SPY (+7.0 and +22.1 points).
- **2019 is the weak year against the market, not in return:** a median near +46%, but only 17 of 52 dates beat SPY. The two worst relative dates of the range are 2019-02-15 and 2019-02-22, just after the Q4 FY18 print (34.0 and 23.8 points behind).
- **The withdrawal cost nothing here.** All 42 dates on 2019's EPS cleared the hurdle and beat SPY (median +58.0%), the 14 RICH and 11 FAIR ones among them included. The growth that BASE extrapolated did not fade within two years; nothing on the dates said that it would not.
- **Distance to the EPP floor separated only the nearest third** (at most 42% above it): a median of +57.0% and +46.6 points against SPY. The middle third did worse than the farthest (+46.2% against +52.1%). The split was made after seeing the outcomes.
- **The best and the worst date lie two years apart,** as in 2014-2017: 2020-03-20 (13.8x earnings, 1% below the floor) returned +161.6%, while 2018-03-23 returned +9.0% because its window ends in the fall of March 2020. The average price of months 12 to 24 puts that second date at +65.8%: the endpoint made it.
- **The scenarios were too low:** BULL was the nearest on 129 dates, XBULL on 51, BASE on 28 and BEAR on one.

## What the labels of 2022-2026 suggest (hypotheses only)

Based on the 155 dates with a two-year horizon (2022-01-07 to 2024-12-20). The weekly windows overlap: they hold about two independent two-year periods.

- **The calls held on 71 of 155 dates:** CHEAP on 27 of 27, FAIR on 8 of 10, RICH on 36 of 118. The median two-year return was +50.0% (+6.1% to +77.8%); 119 dates cleared the hurdle and 83 beat SPY.
- **RICH was wrong, then right.** It held on none of the 72 dates of 2022 and 2023, and on 36 of the 46 of 2024. The run of RICH began at 21x earnings in July 2022 and the multiple went on to 37x in September 2025; from 2024-02-02 on every entry lagged SPY, by up to 27.7 points (2024-10-11).
- **CHEAP needed no luck with timing:** the 25 dates of 2022, at 18x to 23x with a guide cut still ahead, returned +50.3% to +77.8%, and all beat SPY. The two of 2024 cleared the hurdle but lagged SPY.
- **The turn from CHEAP to RICH in July 2022 was a thin line.** It came on 2022-07-15 on a price 4% higher (20.2x to 21.0x earnings), two weeks before the guide was cut. The 13 RICH dates on the cut guide then returned a median of +60.8%, as much as the CHEAP dates before them (+60.5%); the EPS range was back at its old level three months later.
- **The tiers ranked these three years in order:** BUY +59.8%, ACCUMULATE +50.4%, WATCHLIST +29.2%, AVOID +10.6% (medians). AVOID is ten dates, all from October 2024 on.
- **Ranks across the 155 dates (Spearman, two-year return and excess over SPY):** Ratio B -0.72 and -0.76, the EPP gap -0.58 and -0.64, the adjusted gap +0.55 and +0.67 (all the right sign); the proxy composite +0.06 and +0.20. Price did the work, the quarter's signals almost none.
- **The scenarios were again on the low side:** BULL was the nearest on 137 dates, XBULL on 16, BASE on two, BEAR on none.
- **The split left no trace in the calls:** RICH and AVOID on both sides of 2025-06-10.

# ORLY across 2008-2026 (HINDSIGHT)

Computed on 2026-12-24 by `python3 retro/tools/all_years_summary.py ORLY` from the archived models and outcomes; nothing was rebuilt. Labels and
hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 886 scored dates overlap heavily:
they span about nine separate two-year periods, so small differences mean nothing. It is also one company whose share price rose about 43-fold.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 379 | 379 (100%) | 85% | +76.9% | +52.0 | 97% |
| FAIR | 109 | 46 (42%) | 25% | +50.4% | +16.3 | 71% |
| RICH | 398 | 124 (31%) | 15% | +46.8% | +5.7 | 59% |
| All | 886 | 549 (62%) |  | +58.5% | +31.1 | 76% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 21.10-30.62 | 52/0/0 | +78.4% | +77.3 | 49 | 52 of 52 |
| 2009 | 28.28-41.07 | 53/0/0 | +75.1% | +34.8 | 53 | 53 of 53 |
| 2010 | 37.80-62.77 | 50/2/0 | +88.5% | +59.4 | 52 | 50 of 52 |
| 2011 | 54.58-81.55 | 47/0/5 | +80.5% | +48.0 | 52 | 47 of 52 |
| 2012 | 79.86-106.71 | 30/14/8 | +74.6% | +30.2 | 52 | 38 of 52 |
| 2013 | 88.01-133.93 | 13/1/39 | +102.1% | +70.0 | 53 | 13 of 53 |
| 2014 | 130.98-193.99 | 0/4/47 | +79.1% | +65.8 | 51 | 0 of 51 |
| 2015 | 182.91-276.26 | 0/0/53 | -2.2% | -26.4 | 5 | 37 of 53 |
| 2016 | 232.16-290.63 | 0/0/52 | +8.5% | -29.8 | 2 | 46 of 52 |
| 2017 | 172.85-281.78 | 32/5/15 | +74.2% | +50.3 | 47 | 35 of 52 |
| 2018 | 221.48-354.74 | 25/12/15 | +46.8% | +28.1 | 42 | 32 of 52 |
| 2019 | 337.44-445.57 | 0/25/27 | +46.2% | -5.8 | 41 | 25 of 52 |
| 2020 | 263.77-477.38 | 24/10/19 | +58.5% | +31.3 | 53 | 24 of 53 |
| 2021 | 425.47-706.23 | 26/26/0 | +61.9% | +59.0 | 52 | 26 of 52 |
| 2022 | 572.57-858.41 | 25/2/25 | +57.6% | +20.8 | 52 | 25 of 52 |
| 2023 | 771.17-987.16 | 0/5/47 | +55.1% | +7.3 | 52 | 5 of 52 |
| 2024 | 925.40-1270.60 | 2/3/46 | +23.3% | -11.2 | 15 | 41 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 526 | +68.5% | +44.5 | 90% |
| tier ACCUMULATE | 182 | +58.0% | +24.9 | 83% |
| tier WATCHLIST | 58 | +38.7% | -5.8 | 40% |
| tier AVOID | 120 | +9.1% | -20.4 | 27% |
| price below the EPP floor | 21 | +102.2% | +107.5 | 100% |
| price above the EPP floor | 865 | +58.1% | +29.8 | 76% |
| CHEAP on the highest EPS of the history | 345 | +74.1% | +48.6 | 97% |
| CHEAP on a lower EPS | 34 | +98.2% | +78.2 | 100% |
| label holds in every robustness variant | 482 | +60.8% | +37.0 | 73% |
| label changes in some variant | 404 | +56.8% | +23.2 | 80% |

- **The calls held on 549 of 886 dates (62%), each label above its base rate.** CHEAP was right on all 379 of its dates, against 85% for calling every date CHEAP; FAIR on 42% against 25%; RICH on 31% against 15%.
- **CHEAP is the result to keep, with its caveat:** 97% beat SPY, by a median of 52 points; the 12 that did not are ten dates of 2009 and the two of 2024. The caveat is the base rate: the stock cleared the hurdle or beat SPY from 85% of all dates.
- **RICH held in four years only:** 2015 (37 of 53), 2016 (46 of 52), 2019 (5 of 27) and 2024 (36 of 46). On its 220 dates in the other years it never held. After a RICH call the median return was still +46.8%, 5.7 points ahead of SPY: it marks a lower return, not a poor one.
- **The price signals have the right sign across all dates:** EPP gap -0.68, Ratio B -0.61, P/E percentile -0.59, adjusted gap +0.56, entry price -0.50. Inside single years the EPP gap and the P/E percentile are right in sixteen of seventeen, all but 2019. Read the year counts with care:
  the end prices of one year's dates overlap, so a lower entry price raises the return by arithmetic. The figure across all dates is the harder test.
- **The proxy composite says nothing (-0.01)** and has the wrong sign inside twelve of seventeen years.
- **The tiers ranked the dates in order:** BUY +68.5%, ACCUMULATE +58.0%, WATCHLIST +38.7%, AVOID +9.1%, with 90%, 83%, 40% and 27% beating SPY.
- **Robust labels were right more often:** 78% where no robustness variant changed the class, 43% where one did.
- **The EPP floor was reached on 21 dates,** 20 in 2008 and one in March 2020. All beat SPY, by a median of 107.5 points.
- **The kind** is DURABLE throughout, and no theme ever set a class.
- **Not scored yet:** the 52 RICH dates from 2024-12-27 to 2025-12-19 returned a median of -3.8% in one year, and one beat SPY. That is what RICH and AVOID at 29x to 37x earnings said, on half the horizon.
- **Hypotheses, to test elsewhere and never to fold into ORLY's method:** (1) for a steady compounder that shrinks its share count, distance to the panic floor and Ratio B sort the entries better than any reading of the quarter; (2) RICH means something only when the tier agrees: RICH with
  AVOID held on 88 of 120 dates, RICH with BUY or ACCUMULATE on 12 of 224.
