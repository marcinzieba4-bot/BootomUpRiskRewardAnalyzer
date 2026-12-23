# HD retrospective findings (hindsight)

Patterns in `outcome.json` for the 105 HD weekly dates from 2008-01-04 to 2009-12-31. They are **labels and hypotheses**: never feed them back into the method or the fact sheet,
and never into another ticker's. The batch was scored on 2026-12-23, after its build, validation outputs, README section and firewall result were committed and pushed
(e0bc14659, 3b8ab6390). The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`) was first seen there. The hurdle is 15% a year,
+32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat SPY. The year tables come from
`retro/generators/hd/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 48 | +27.2% | -0.9% to +80.0% | 16 | 47 | +7.7% | 48 |
| class FAIR, legacy tier BUY (2008-08-29 to 2008-09-19) | 2 | +15.9% | +12.7% to +15.9% | 0 | 2 | +9.5% | 0 |
| class RICH, legacy tier BUY (2008-09-05 to 2008-09-12) | 2 | +10.8% | +9.4% to +10.8% | 0 | 2 | +4.0% | 0 |
| FY07E $2.32 (guide figure) (2008-01-04 to 2008-02-22) | 8 | +15.6% | -0.9% to +22.1% | 0 | 8 | -6.7% | 8 |
| FY08E $1.78 (guide figure) (2008-02-27 to 2008-08-15) | 25 | +26.4% | +5.8% to +39.4% | 3 | 25 | +4.5% | 25 |
| FY08E $1.73 (guide figure) (2008-08-20 to 2008-12-26) | 19 | +44.8% | +9.4% to +80.0% | 13 | 18 | +28.7% | 15 |
| latest print Q3 FY07 (2008-01-04 to 2008-02-22) | 8 | +15.6% | -0.9% to +22.1% | 0 | 8 | -6.7% | 8 |
| latest print Q4 FY07 (2008-02-27 to 2008-05-16) | 12 | +26.2% | +14.1% to +33.1% | 1 | 12 | -3.3% | 12 |
| latest print Q1 FY08 (2008-05-21 to 2008-08-15) | 13 | +26.9% | +5.8% to +39.4% | 2 | 13 | +12.4% | 13 |
| latest print Q2 FY08 (2008-08-20 to 2008-11-14) | 13 | +38.8% | +9.4% to +80.0% | 7 | 13 | +25.9% | 9 |
| latest print Q3 FY08 (2008-11-19 to 2008-12-26) | 6 | +54.4% | +42.1% to +67.3% | 6 | 5 | +32.0% | 6 |

Three years: 21 of 52 dates cleared the hurdle and 52 beat SPY (+20.3% to +113.5%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-11-06) | 14 | +64.2% | +33.6% to +117.0% | 14 | 14 | +39.9% | 14 |
| class FAIR, legacy tier BUY (2009-02-25 to 2009-10-16) | 9 | +32.7% | +23.6% to +91.6% | 5 | 9 | +28.5% | 5 |
| class RICH, legacy tier BUY (2009-03-13 to 2009-09-18) | 19 | +53.4% | +29.4% to +88.4% | 18 | 12 | +37.4% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-07-31 to 2009-12-04) | 7 | +42.0% | +19.7% to +49.3% | 5 | 5 | +28.7% | 2 |
| class RICH, legacy tier WATCHLIST (2009-12-11 to 2009-12-24) | 3 | +48.2% | +48.0% to +51.1% | 3 | 3 | +25.3% | 0 |
| class RICH, legacy tier AVOID (2009-12-31 to 2009-12-31) | 1 | +52.2% | +52.2% to +52.2% | 1 | 1 | +24.9% | 0 |
| FY08E $1.73 (guide figure) (2009-01-02 to 2009-02-20) | 8 | +76.6% | +51.8% to +107.2% | 8 | 8 | +45.4% | 8 |
| FY09E $1.27 (guide figure) (2009-02-25 to 2009-08-14) | 25 | +54.9% | +19.7% to +117.0% | 23 | 16 | +37.7% | 5 |
| FY09E $1.47 (guide figure) (2009-08-19 to 2009-11-13) | 13 | +32.9% | +23.6% to +51.6% | 8 | 13 | +29.2% | 8 |
| FY09E $1.55 (guide figure) (2009-11-18 to 2009-12-31) | 7 | +48.2% | +39.0% to +52.2% | 7 | 7 | +25.7% | 0 |
| latest print Q3 FY08 (2009-01-02 to 2009-02-20) | 8 | +76.6% | +51.8% to +107.2% | 8 | 8 | +45.4% | 8 |
| latest print Q4 FY08 (2009-02-25 to 2009-05-15) | 12 | +59.3% | +50.8% to +117.0% | 12 | 5 | +35.8% | 2 |
| latest print Q1 FY09 (2009-05-20 to 2009-08-14) | 13 | +53.2% | +19.7% to +71.0% | 11 | 11 | +38.0% | 3 |
| latest print Q2 FY09 (2009-08-19 to 2009-11-13) | 13 | +32.9% | +23.6% to +51.6% | 8 | 13 | +29.2% | 8 |
| latest print Q3 FY09 (2009-11-18 to 2009-12-31) | 7 | +48.2% | +39.0% to +52.2% | 7 | 7 | +25.7% | 0 |

Three years: 53 of 53 dates cleared the hurdle and 53 beat SPY (+86.2% to +175.4%).

## What the labels suggest (hypotheses only)

- **CHEAP held on all 62 dates, RICH on 2 of 32.** All CHEAP calls held, 61 by beating SPY; only 30 of them cleared the hurdle.

  | Class | Dates | Median 2-yr return | Median excess over SPY | Cleared the hurdle | Beat SPY | Call held |
  |---|---|---|---|---|---|---|
  | CHEAP | 62 | +30.8% | +28.5 pp | 30 | 61 | 62 |
  | FAIR | 11 | +29.6% | +15.2 pp | 5 | 11 | 5 |
  | RICH | 32 | +51.2% | +10.2 pp | 27 | 23 | 2 |

- **RICH was wrong because earnings, not the multiple, moved.** The 2009 RICH dates measure 17-21x on a guide of $1.27, the low point of the earnings. They returned a median of about +50%.
  The model carries a trough guide forward and applies the worst year again (BEAR -21.6%/yr), so it reads a normal price on trough earnings as expensive.
- **The class did better on excess return than on total return.** Ranked by excess over SPY the order is CHEAP, FAIR, RICH, as intended. Ranked by total return RICH comes first, because
  most RICH dates fall in 2009, when everything rose.
- **No input ranked the two-year return.** Rank correlations: P/E on the EPS in force +0.07, adjusted gap -0.14, proxy composite +0.09. The relation with P/E is a U:

  | P/E (groups cut after seeing the outcomes) | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|
  | below 13x | 19 | +60.3% | 11 | 19 |
  | 13-16x | 35 | +29.3% | 15 | 34 |
  | 16-18.5x | 26 | +36.3% | 16 | 25 |
  | 18.5x and above | 25 | +51.4% | 20 | 17 |

- **Robustness flagged the thin calls.** The call held on 24 of the 24 dates where every variant agreed, 41 of 66 with two classes among the variants and 4 of 15 with three.
- **The entry was rough even when the call was right.** The worst drawdown within two years was -26% to -41%, whatever the class. CHEAP said nothing about timing.
- **Landing.** The two-year price fell nearest the BEAR scenario on 60 dates, BULL on 34 and BASE on 11. BASE, built on the guided margin step, was the least useful scenario.
- **Three years on,** every date beat SPY and 74 of 105 cleared the hurdle.
- **The kind held:** DURABLE, risk 2 then; DURABLE, risk 1 in the 2026 profile. Label only.

Neighbouring weeks overlap, so this is close to one episode (the low of early 2009 and the recovery from it), not 105 tests.
