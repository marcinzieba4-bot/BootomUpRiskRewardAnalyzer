# TJX retrospective findings (hindsight)

Patterns in `outcome.json` for the 314 TJX weekly dates from 2008-01-04 to 2013-12-31. They are **labels and hypotheses**: never feed them back into the method or the fact sheet, and never into another
ticker's. The 2008-2009 batch was scored on 2026-12-25, after its build, validation outputs, README section and firewall result were committed and pushed (d5b11c7afe, a2bf1b529f). The one-line 2026 profile that
`retro_tool outcome` copies into each `outcome.json` (`profile_drift`) was first seen there. The hurdle is 15% a year, +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle
or beat SPY. The 2010-2013 batch was scored the same day, after its own were (255d021784, 8530d18139). The year tables come from
`retro/generators/tjx/findings_tables.py 2008,2009` and `2010,2011,2012,2013`.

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
