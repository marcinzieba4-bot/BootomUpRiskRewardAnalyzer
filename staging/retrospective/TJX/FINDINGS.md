# TJX retrospective findings (hindsight)

Patterns in `outcome.json` for the 105 TJX weekly dates from 2008-01-04 to 2009-12-31. They are **labels and hypotheses**: never feed them back into the method or the fact sheet, and never into another
ticker's. The batch was scored on 2026-12-25, after its build, validation outputs, README section and firewall result were committed and pushed (d5b11c7afe, a2bf1b529f). The one-line 2026 profile that
`retro_tool outcome` copies into each `outcome.json` (`profile_drift`) was first seen there. The hurdle is 15% a year, +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle
or beat SPY. The year tables come from `retro/generators/tjx/findings_tables.py 2008,2009`.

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

## What the labels suggest (hypotheses only)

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
