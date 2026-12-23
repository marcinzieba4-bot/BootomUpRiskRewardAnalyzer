# HD retrospective findings (hindsight)

Patterns in `outcome.json` for the 105 HD weekly dates from 2008-01-04 to 2009-12-31 (first part), the 209 from 2010-01-08 to 2013-12-31 (second part), the 208 from 2014-01-10 to 2017-12-29 (third part) and the 209 from 2018-01-05 to 2021-12-31 (fourth part). They are **labels and hypotheses**: never feed them back into the method or the fact sheet,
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

# 2010-2013 (hindsight)

Scored on 2026-12-23, after the build, validation outputs, README section and firewall result were committed and pushed (b48c2a8bc, a9a1f4f9c). Same rules as above: labels and hypotheses
only. The tables come from `retro/generators/hd/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-05-14) | 9 | +55.9% | +46.0% to +68.5% | 9 | 9 | +23.4% | 0 |
| class RICH, legacy tier WATCHLIST (2010-01-22 to 2010-01-29) | 2 | +67.7% | +67.3% to +67.7% | 2 | 2 | +32.0% | 0 |
| class FAIR, legacy tier ACCUMULATE (2010-02-24 to 2010-11-26) | 14 | +101.2% | +56.1% to +115.5% | 14 | 14 | +55.9% | 0 |
| class FAIR, legacy tier WATCHLIST (2010-03-05 to 2010-12-31) | 14 | +59.8% | +42.8% to +100.7% | 14 | 14 | +19.3% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2010-06-25 to 2010-09-17) | 4 | +100.3% | +77.5% to +104.3% | 4 | 4 | +54.9% | 4 |
| class CHEAP, legacy tier BUY (2010-07-02 to 2010-08-27) | 9 | +97.5% | +87.8% to +104.5% | 9 | 9 | +52.5% | 9 |
| FY09E $1.55 (guide figure) (2010-01-08 to 2010-02-19) | 7 | +63.2% | +55.9% to +68.5% | 7 | 7 | +27.8% | 0 |
| FY10E $1.79 (guide figure) (2010-02-24 to 2010-05-14) | 12 | +56.1% | +46.0% to +61.7% | 12 | 12 | +17.0% | 0 |
| FY10E $1.88 (guide figure) (2010-05-19 to 2010-08-13) | 13 | +87.8% | +42.8% to +101.1% | 13 | 13 | +50.1% | 8 |
| FY10E $1.90 (guide figure) (2010-08-18 to 2010-11-12) | 13 | +101.4% | +94.5% to +104.5% | 13 | 13 | +55.5% | 5 |
| FY10E $1.94 (guide figure) (2010-11-17 to 2010-12-31) | 7 | +89.7% | +79.3% to +115.5% | 7 | 7 | +52.7% | 0 |
| latest print Q3 FY09 (2010-01-08 to 2010-02-19) | 7 | +63.2% | +55.9% to +68.5% | 7 | 7 | +27.8% | 0 |
| latest print Q4 FY09 (2010-02-24 to 2010-05-14) | 12 | +56.1% | +46.0% to +61.7% | 12 | 12 | +17.0% | 0 |
| latest print Q1 FY10 (2010-05-19 to 2010-08-13) | 13 | +87.8% | +42.8% to +101.1% | 13 | 13 | +50.1% | 8 |
| latest print Q2 FY10 (2010-08-18 to 2010-11-12) | 13 | +101.4% | +94.5% to +104.5% | 13 | 13 | +55.5% | 5 |
| latest print Q3 FY10 (2010-11-17 to 2010-12-31) | 7 | +89.7% | +79.3% to +115.5% | 7 | 7 | +52.7% | 0 |

Three years: 52 of 52 dates cleared the hurdle and 52 beat SPY (+110.7% to +208.6%).

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2011-01-07 to 2011-11-25) | 9 | +117.8% | +89.2% to +135.1% | 9 | 9 | +85.4% | 0 |
| class RICH, legacy tier AVOID (2011-01-14 to 2011-12-30) | 23 | +96.4% | +81.2% to +113.5% | 23 | 23 | +56.3% | 0 |
| class RICH, legacy tier WATCHLIST (2011-05-27 to 2011-11-16) | 8 | +125.8% | +104.9% to +132.3% | 8 | 8 | +83.6% | 0 |
| class FAIR, legacy tier ACCUMULATE (2011-06-10 to 2011-10-14) | 7 | +129.2% | +125.3% to +140.4% | 7 | 7 | +103.0% | 0 |
| class CHEAP, legacy tier BUY (2011-08-05 to 2011-09-09) | 4 | +167.1% | +138.4% to +167.2% | 4 | 4 | +119.9% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2011-09-30 to 2011-09-30) | 1 | +138.7% | +138.7% to +138.7% | 1 | 1 | +114.6% | 1 |
| FY10E $1.94 (guide figure) (2011-01-07 to 2011-02-18) | 7 | +85.3% | +81.2% to +90.1% | 7 | 7 | +50.0% | 0 |
| FY11E $2.20 (guide figure) (2011-02-23 to 2011-05-13) | 12 | +97.3% | +81.7% to +113.5% | 12 | 12 | +57.7% | 0 |
| FY11E $2.24 (guide figure) (2011-05-18 to 2011-08-12) | 13 | +127.7% | +111.4% to +167.2% | 13 | 13 | +83.6% | 2 |
| FY11E $2.34 (guide figure) (2011-08-17 to 2011-11-11) | 13 | +129.1% | +104.9% to +139.1% | 13 | 13 | +103.0% | 3 |
| FY11E $2.38 (guide figure) (2011-11-16 to 2011-12-30) | 7 | +104.6% | +97.9% to +125.9% | 7 | 7 | +82.4% | 0 |
| latest print Q3 FY10 (2011-01-07 to 2011-02-18) | 7 | +85.3% | +81.2% to +90.1% | 7 | 7 | +50.0% | 0 |
| latest print Q4 FY10 (2011-02-23 to 2011-05-13) | 12 | +97.3% | +81.7% to +113.5% | 12 | 12 | +57.7% | 0 |
| latest print Q1 FY11 (2011-05-18 to 2011-08-12) | 13 | +127.7% | +111.4% to +167.2% | 13 | 13 | +83.6% | 2 |
| latest print Q2 FY11 (2011-08-17 to 2011-11-11) | 13 | +129.1% | +104.9% to +139.1% | 13 | 13 | +103.0% | 3 |
| latest print Q3 FY11 (2011-11-16 to 2011-12-30) | 7 | +104.6% | +97.9% to +125.9% | 7 | 7 | +82.4% | 0 |

Three years: 52 of 52 dates cleared the hurdle and 52 beat SPY (+109.2% to +197.0%).

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-01-06 to 2012-12-28) | 49 | +62.2% | +51.1% to +94.0% | 49 | 49 | +49.9% | 0 |
| class FAIR, legacy tier WATCHLIST (2012-02-22 to 2012-06-01) | 2 | +72.8% | +72.7% to +72.8% | 2 | 2 | +63.9% | 0 |
| class RICH, legacy tier WATCHLIST (2012-05-16 to 2012-05-16) | 1 | +64.6% | +64.6% to +64.6% | 1 | 1 | +60.0% | 0 |
| FY11E $2.38 (guide figure) (2012-01-06 to 2012-02-17) | 7 | +82.0% | +72.3% to +94.0% | 7 | 7 | +68.4% | 0 |
| FY12E $2.79 (guide figure) (2012-02-22 to 2012-05-11) | 12 | +62.2% | +54.2% to +78.8% | 12 | 12 | +55.0% | 0 |
| FY12E $2.90 (guide figure) (2012-05-16 to 2012-08-10) | 13 | +60.0% | +56.4% to +72.7% | 13 | 13 | +50.4% | 0 |
| FY12E $2.95 (guide figure) (2012-08-15 to 2012-11-09) | 13 | +60.9% | +51.1% to +69.7% | 13 | 13 | +35.4% | 0 |
| FY12E $3.03 (guide figure) (2012-11-14 to 2012-12-28) | 7 | +65.1% | +56.6% to +76.7% | 7 | 7 | +35.0% | 0 |
| latest print Q3 FY11 (2012-01-06 to 2012-02-17) | 7 | +82.0% | +72.3% to +94.0% | 7 | 7 | +68.4% | 0 |
| latest print Q4 FY11 (2012-02-22 to 2012-05-11) | 12 | +62.2% | +54.2% to +78.8% | 12 | 12 | +55.0% | 0 |
| latest print Q1 FY12 (2012-05-16 to 2012-08-10) | 13 | +60.0% | +56.4% to +72.7% | 13 | 13 | +50.4% | 0 |
| latest print Q2 FY12 (2012-08-15 to 2012-11-09) | 13 | +60.9% | +51.1% to +69.7% | 13 | 13 | +35.4% | 0 |
| latest print Q3 FY12 (2012-11-14 to 2012-12-28) | 7 | +65.1% | +56.6% to +76.7% | 7 | 7 | +35.0% | 0 |

Three years: 52 of 52 dates cleared the hurdle and 52 beat SPY (+97.3% to +154.6%).

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 53 | +62.9% | +45.0% to +76.4% | 53 | 53 | +32.8% | 0 |
| FY12E $3.03 (guide figure) (2013-01-04 to 2013-02-22) | 8 | +69.2% | +60.3% to +76.4% | 8 | 8 | +32.0% | 0 |
| FY13E $3.37 (guide figure) (2013-02-27 to 2013-05-17) | 12 | +65.2% | +52.2% to +74.1% | 12 | 12 | +30.0% | 0 |
| FY13E $3.52 (guide figure) (2013-05-22 to 2013-08-16) | 13 | +49.1% | +45.0% to +64.0% | 13 | 13 | +29.8% | 0 |
| FY13E $3.60 (guide figure) (2013-08-21 to 2013-11-15) | 13 | +62.9% | +54.8% to +72.3% | 13 | 13 | +43.8% | 0 |
| FY13E $3.72 (guide figure) (2013-11-20 to 2013-12-31) | 7 | +68.3% | +67.1% to +73.8% | 7 | 7 | +42.1% | 0 |
| latest print Q3 FY12 (2013-01-04 to 2013-02-22) | 8 | +69.2% | +60.3% to +76.4% | 8 | 8 | +32.0% | 0 |
| latest print Q4 FY12 (2013-02-27 to 2013-05-17) | 12 | +65.2% | +52.2% to +74.1% | 12 | 12 | +30.0% | 0 |
| latest print Q1 FY13 (2013-05-22 to 2013-08-16) | 13 | +49.1% | +45.0% to +64.0% | 13 | 13 | +29.8% | 0 |
| latest print Q2 FY13 (2013-08-21 to 2013-11-15) | 13 | +62.9% | +54.8% to +72.3% | 13 | 13 | +43.8% | 0 |
| latest print Q3 FY13 (2013-11-20 to 2013-12-31) | 7 | +68.3% | +67.1% to +73.8% | 7 | 7 | +42.1% | 0 |

Three years: 53 of 53 dates cleared the hurdle and 53 beat SPY (+63.8% to +116.6%).

## What the 2010-2013 labels suggest (hypotheses only)

- **Every one of the 209 dates cleared the hurdle and beat SPY,** after two years and after three. The lowest two-year return is +42.8% (2010-05-19), the smallest excess +5.4 pp. Any buy call
  would have held and any caution failed, so these dates cannot test the classes as yes-or-no calls. CHEAP held on 18 of 18, FAIR and RICH on 0 of 191.
- **The order was still right.** Cheaper dates returned more, on total and on excess return:

  | Class | Dates | Median 2-yr return | Median excess over SPY |
  |---|---|---|---|
  | CHEAP | 18 | +100.7% | +66.7 pp |
  | FAIR | 46 | +99.9% | +70.4 pp |
  | RICH | 145 | +65.5% | +32.3 pp |

  FAIR and CHEAP are level. The tiers rank nearly the same way: BUY +101.1%, ACCUMULATE +103.0%, WATCHLIST +89.5%, AVOID +64.3%.
- **The multiple ranked the return best.** Rank correlation with the two-year return: P/E on the guided EPS -0.76, its own percentile -0.71, adjusted gap +0.55, proxy composite -0.44 (the wrong
  sign). In 2008-2009 none of them ranked anything (P/E +0.07).

  | P/E (groups cut after seeing the outcomes) | Dates | Median 2-yr return | Median excess |
  |---|---|---|---|
  | below 15x | 15 | +132.9% | +83.3 pp |
  | 15-17x | 51 | +104.3% | +71.2 pp |
  | 17-19x | 62 | +63.6% | +34.7 pp |
  | 19-21x | 36 | +65.3% | +30.0 pp |
  | 21x and above | 45 | +60.0% | +23.6 pp |

- **AVOID was the costly label.** 134 dates carry it, among them every date from 2012-06-08, and their median return was +64.3%. The window's median multiple (about 16x) came from the housing slump and its
  aftermath, so a stock at 20-22x with rising margins read as expensive for a year and a half. The guide of each year was also raised in every later release from May 2010 on.
- **Agreement between the robustness variants was no help here:** all eight agree on 87 dates, 85 of them RICH calls that failed.
- **The scenarios were too low.** The two-year price fell nearest XBULL on 146 dates and BULL on 63, never BASE or BEAR. BEAR repeats fiscal 2008's -21.6% for two years.
- **Drawdowns** within two years ran from -9.0% to -25.9%; the deepest belongs to every entry up to 2011-02-18, and entries to July 2011 saw at least -18%.
- **The kind held:** DURABLE, risk 2 then; DURABLE, risk 1 in the 2026 profile. Label only.

Neighbouring weeks overlap, and the whole range is one housing recovery: treat it as one or two observations, not 209.

# 2014-2017 (hindsight)

Scored on 2026-12-23, after the build, validation outputs, README section and firewall result were committed and pushed (2e31c918b, 156ea2e58). Same rules as above: labels and hypotheses
only. The tables come from `retro/generators/hd/findings_tables.py 2014,2015,2016,2017`.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 47 | +58.0% | +31.7% to +81.1% | 45 | 47 | +48.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2014-04-11 to 2014-04-11) | 1 | +81.6% | +81.6% to +81.6% | 1 | 1 | +59.0% | 0 |
| class RICH, legacy tier WATCHLIST (2014-04-17 to 2014-06-13) | 3 | +74.6% | +69.7% to +80.9% | 3 | 3 | +57.6% | 0 |
| FY13E $3.72 (guide figure) (2014-01-10 to 2014-02-21) | 7 | +57.8% | +52.4% to +69.2% | 7 | 7 | +51.7% | 0 |
| FY14E $4.38 (guide figure) (2014-02-26 to 2014-05-16) | 12 | +77.0% | +58.0% to +81.6% | 12 | 12 | +52.8% | 0 |
| FY14E $4.42 (guide figure) (2014-05-21 to 2014-08-15) | 13 | +70.9% | +59.4% to +79.9% | 13 | 13 | +55.3% | 0 |
| FY14E $4.52 (guide figure) (2014-08-20 to 2014-09-12) | 4 | +52.9% | +49.6% to +54.4% | 4 | 4 | +40.7% | 0 |
| FY14E $4.54 (guide figure) (2014-09-19 to 2014-12-26) | 15 | +37.9% | +31.7% to +44.1% | 13 | 15 | +33.1% | 0 |
| latest print Q3 FY13 (2014-01-10 to 2014-02-21) | 7 | +57.8% | +52.4% to +69.2% | 7 | 7 | +51.7% | 0 |
| latest print Q4 FY13 (2014-02-26 to 2014-05-16) | 12 | +77.0% | +58.0% to +81.6% | 12 | 12 | +52.8% | 0 |
| latest print Q1 FY14 (2014-05-21 to 2014-08-15) | 13 | +70.9% | +59.4% to +79.9% | 13 | 13 | +55.3% | 0 |
| latest print Q2 FY14 (2014-08-20 to 2014-11-14) | 13 | +42.6% | +31.7% to +54.4% | 11 | 13 | +39.2% | 0 |
| latest print Q3 FY14 (2014-11-19 to 2014-12-26) | 6 | +37.8% | +35.1% to +40.0% | 6 | 6 | +30.1% | 0 |

Three years: 51 of 51 dates cleared the hurdle and 51 beat SPY (+69.6% to +114.2%).

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +37.5% | +24.8% to +48.1% | 46 | 53 | +20.1% | 0 |
| FY14E $4.54 (guide figure) (2015-01-02 to 2015-02-20) | 8 | +34.6% | +29.6% to +37.5% | 5 | 8 | +23.9% | 0 |
| FY15E $5.14 (guide figure) (2015-02-25 to 2015-05-15) | 12 | +33.8% | +29.9% to +45.7% | 10 | 12 | +17.5% | 0 |
| FY15E $5.25 (guide figure) (2015-05-20 to 2015-08-14) | 13 | +39.6% | +31.4% to +46.3% | 12 | 13 | +23.1% | 0 |
| FY15E $5.33 (guide figure) (2015-08-19 to 2015-11-13) | 13 | +38.7% | +24.8% to +44.3% | 12 | 13 | +20.6% | 0 |
| FY15E $5.36 (guide figure) (2015-11-18 to 2015-12-31) | 7 | +44.6% | +33.7% to +48.1% | 7 | 7 | +17.0% | 0 |
| latest print Q3 FY14 (2015-01-02 to 2015-02-20) | 8 | +34.6% | +29.6% to +37.5% | 5 | 8 | +23.9% | 0 |
| latest print Q4 FY14 (2015-02-25 to 2015-05-15) | 12 | +33.8% | +29.9% to +45.7% | 10 | 12 | +17.5% | 0 |
| latest print Q1 FY15 (2015-05-20 to 2015-08-14) | 13 | +39.6% | +31.4% to +46.3% | 12 | 13 | +23.1% | 0 |
| latest print Q2 FY15 (2015-08-19 to 2015-11-13) | 13 | +38.7% | +24.8% to +44.3% | 12 | 13 | +20.6% | 0 |
| latest print Q3 FY15 (2015-11-18 to 2015-12-31) | 7 | +44.6% | +33.7% to +48.1% | 7 | 7 | +17.0% | 0 |

Three years: 44 of 53 dates cleared the hurdle and 53 beat SPY (+26.8% to +102.7%).

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 40 | +48.0% | +24.5% to +71.7% | 39 | 40 | +30.8% | 0 |
| class RICH, legacy tier WATCHLIST (2016-06-24 to 2016-12-02) | 9 | +61.7% | +44.8% to +71.9% | 9 | 9 | +46.2% | 0 |
| class FAIR, legacy tier WATCHLIST (2016-10-28 to 2016-11-16) | 3 | +47.1% | +45.3% to +54.9% | 3 | 3 | +53.0% | 0 |
| FY15E $5.36 (guide figure) (2016-01-08 to 2016-02-19) | 7 | +63.7% | +58.8% to +71.7% | 7 | 7 | +32.0% | 0 |
| FY16E $6.15 (guide figure) (2016-02-24 to 2016-05-13) | 12 | +41.3% | +32.9% to +55.0% | 12 | 12 | +26.0% | 0 |
| FY16E $6.27 (guide figure) (2016-05-18 to 2016-08-12) | 13 | +50.0% | +44.5% to +63.2% | 13 | 13 | +31.0% | 0 |
| FY16E $6.31 (guide figure) (2016-08-17 to 2016-11-11) | 13 | +55.0% | +45.3% to +71.9% | 13 | 13 | +46.1% | 0 |
| FY16E $6.33 (guide figure) (2016-11-16 to 2016-12-30) | 7 | +33.9% | +24.5% to +47.1% | 6 | 7 | +42.3% | 0 |
| latest print Q3 FY15 (2016-01-08 to 2016-02-19) | 7 | +63.7% | +58.8% to +71.7% | 7 | 7 | +32.0% | 0 |
| latest print Q4 FY15 (2016-02-24 to 2016-05-13) | 12 | +41.3% | +32.9% to +55.0% | 12 | 12 | +26.0% | 0 |
| latest print Q1 FY16 (2016-05-18 to 2016-08-12) | 13 | +50.0% | +44.5% to +63.2% | 13 | 13 | +31.0% | 0 |
| latest print Q2 FY16 (2016-08-17 to 2016-11-11) | 13 | +55.0% | +45.3% to +71.9% | 13 | 13 | +46.1% | 0 |
| latest print Q3 FY16 (2016-11-16 to 2016-12-30) | 7 | +33.9% | +24.5% to +47.1% | 6 | 7 | +42.3% | 0 |

Three years: 46 of 52 dates cleared the hurdle and 52 beat SPY (+48.1% to +104.6%).

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +39.4% | +21.1% to +56.3% | 39 | 48 | +24.6% | 3 |
| FY16E $6.33 (guide figure) (2017-01-06 to 2017-02-17) | 7 | +38.1% | +35.8% to +39.9% | 7 | 7 | +35.5% | 0 |
| FY17E $7.13 (guide figure) (2017-02-22 to 2017-05-12) | 12 | +35.7% | +27.3% to +45.3% | 8 | 12 | +26.9% | 0 |
| FY17E $7.15 (guide figure) (2017-05-17 to 2017-08-11) | 13 | +41.2% | +26.9% to +52.3% | 10 | 13 | +24.6% | 0 |
| FY17E $7.29 (guide figure) (2017-08-16 to 2017-11-10) | 13 | +48.2% | +39.4% to +56.3% | 13 | 13 | +21.6% | 0 |
| FY17E $7.36 (guide figure) (2017-11-15 to 2017-12-29) | 7 | +22.7% | +21.1% to +48.9% | 1 | 3 | +12.4% | 3 |
| latest print Q3 FY16 (2017-01-06 to 2017-02-17) | 7 | +38.1% | +35.8% to +39.9% | 7 | 7 | +35.5% | 0 |
| latest print Q4 FY16 (2017-02-22 to 2017-05-12) | 12 | +35.7% | +27.3% to +45.3% | 8 | 12 | +26.9% | 0 |
| latest print Q1 FY17 (2017-05-17 to 2017-08-11) | 13 | +41.2% | +26.9% to +52.3% | 10 | 13 | +24.6% | 0 |
| latest print Q2 FY17 (2017-08-16 to 2017-11-10) | 13 | +48.2% | +39.4% to +56.3% | 13 | 13 | +21.6% | 0 |
| latest print Q3 FY17 (2017-11-15 to 2017-12-29) | 7 | +22.7% | +21.1% to +48.9% | 1 | 3 | +12.4% | 3 |

Three years: 42 of 52 dates cleared the hurdle and 52 beat SPY (+25.2% to +100.8%).

## What the 2014-2017 labels suggest (hypotheses only)

- **RICH held on 3 of 204 dates, FAIR on 0 of 4.** 185 of the 208 dates cleared the hurdle and 204 beat SPY. The four that did not beat it are 2017-12-08 to 2017-12-29 (-0.0 to -3.9 pp). The median two-year return
  is +44.2%, the median excess +17.8 pp, the lowest return +21.1%. With one class on 98% of the dates, the range cannot test the classes against each other.

  | Class or tier | Dates | Median 2-yr return | Median excess over SPY | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|---|
  | FAIR | 4 | +54.9% | +19.8 pp | 4 | 4 |
  | RICH | 204 | +44.1% | +17.8 pp | 181 | 200 |
  | WATCHLIST | 16 | +66.7% | +27.7 pp | 16 | 16 |
  | AVOID | 192 | +42.8% | +17.5 pp | 169 | 188 |

- **The order inside RICH was right, the line was not.** Rank correlation with the two-year return: P/E on the guided EPS -0.59, its own percentile -0.56, adjusted gap +0.59, proxy composite +0.01. In 2010-2013
  the P/E gave -0.76, in 2008-2009 +0.07. The adjusted gap ranks the return better than the class does.

  | P/E (groups cut after seeing the outcomes) | Dates | Median 2-yr return | Median excess | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|---|
  | below 19x | 25 | +72.5% | +59.1 pp | 25 | 25 |
  | 19-20.5x | 23 | +52.9% | +24.4 pp | 23 | 23 |
  | 20.5-22x | 96 | +42.7% | +17.4 pp | 87 | 96 |
  | 22x and above | 64 | +37.4% | +13.7 pp | 50 | 60 |

- **By year** the median two-year return is +59.7% (2014), +37.5% (2015), +48.9% (2016) and +39.4% (2017). The only RICH calls that held are three of the last four dates, at the highest multiples of the range.
- **The guides were a floor.** No release of the four years lowered the year's EPS guide, and most raised it. The model reads the guide as the forecast.
- **The scenarios were too low again.** The two-year price fell nearest XBULL on 161 dates and BULL on 47, never BASE or BEAR.
- **Agreement between the robustness variants did not help:** all eight agree on 150 dates, all of them RICH, and 3 of those calls held.
- **Drawdowns** within two years ran from -9.6% to -26.1%; the deepest belongs to every entry from 2016-12-30 on.
- **Three years on,** 183 of 208 dates cleared the hurdle and all beat SPY (+25.2% to +114.2%).
- **The kind held:** DURABLE, risk 2 then; DURABLE, risk 1 in the 2026 profile. ECOMMERCE stayed a watch item. Label only.

Neighbouring weeks overlap: this is one long advance, two or three observations rather than 208.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-09-21) | 8 | +22.5% | +16.6% to +36.2% | 3 | 4 | +9.1% | 4 |
| class FAIR, legacy tier ACCUMULATE (2018-02-21 to 2018-10-12) | 4 | +39.2% | +22.2% to +54.8% | 2 | 4 | +17.1% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2018-03-02 to 2018-11-09) | 5 | +20.2% | -2.2% to +51.1% | 2 | 5 | +21.1% | 5 |
| class CHEAP, legacy tier BUY (2018-03-23 to 2018-12-28) | 14 | +60.2% | +0.4% to +76.0% | 10 | 14 | +35.6% | 14 |
| class RICH, legacy tier ACCUMULATE (2018-05-11 to 2018-08-15) | 5 | +34.8% | +29.6% to +50.0% | 4 | 5 | +17.0% | 0 |
| class RICH, legacy tier WATCHLIST (2018-06-08 to 2018-10-05) | 16 | +36.8% | +25.6% to +49.2% | 12 | 16 | +14.4% | 0 |
| FY17E $7.36 (guide figure) (2018-01-05 to 2018-02-16) | 7 | +19.9% | +16.6% to +36.2% | 2 | 3 | +8.0% | 4 |
| FY18E $9.31 (guide figure) (2018-02-21 to 2018-08-10) | 25 | +31.5% | -2.2% to +45.3% | 11 | 25 | +16.7% | 11 |
| FY18E $9.42 (guide figure) (2018-08-15 to 2018-11-09) | 13 | +49.2% | +33.4% to +66.6% | 13 | 13 | +18.5% | 4 |
| FY18E $9.75 (guide figure) (2018-11-14 to 2018-12-28) | 7 | +60.8% | +58.6% to +76.0% | 7 | 7 | +43.1% | 7 |
| latest print Q3 FY17 (2018-01-05 to 2018-02-16) | 7 | +19.9% | +16.6% to +36.2% | 2 | 3 | +8.0% | 4 |
| latest print Q4 FY17 (2018-02-21 to 2018-05-11) | 12 | +22.1% | -2.2% to +39.2% | 2 | 12 | +21.1% | 11 |
| latest print Q1 FY18 (2018-05-16 to 2018-08-10) | 13 | +33.8% | +25.6% to +45.3% | 9 | 13 | +14.9% | 0 |
| latest print Q2 FY18 (2018-08-15 to 2018-11-09) | 13 | +49.2% | +33.4% to +66.6% | 13 | 13 | +18.5% | 4 |
| latest print Q3 FY18 (2018-11-14 to 2018-12-28) | 7 | +60.8% | +58.6% to +76.0% | 7 | 7 | +43.1% | 7 |

Three years: 47 of 52 dates cleared the hurdle and 52 beat SPY (+43.4% to +154.6%).

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-05-31) | 16 | +59.8% | +46.9% to +81.3% | 16 | 16 | +39.7% | 16 |
| class CHEAP, legacy tier ACCUMULATE (2019-02-15 to 2019-02-22) | 2 | +50.2% | +49.3% to +50.2% | 2 | 2 | +32.4% | 2 |
| class FAIR, legacy tier BUY (2019-04-05 to 2019-04-05) | 1 | +61.9% | +61.9% to +61.9% | 1 | 1 | +30.6% | 0 |
| class RICH, legacy tier BUY (2019-04-12 to 2019-12-13) | 15 | +62.3% | +52.6% to +99.9% | 15 | 15 | +36.7% | 0 |
| class RICH, legacy tier ACCUMULATE (2019-07-12 to 2019-12-27) | 13 | +54.8% | +48.2% to +90.6% | 13 | 9 | +32.0% | 0 |
| class RICH, legacy tier WATCHLIST (2019-09-13 to 2019-11-15) | 5 | +54.4% | +48.6% to +61.6% | 5 | 3 | +28.2% | 0 |
| FY18E $9.75 (guide figure) (2019-01-04 to 2019-02-22) | 8 | +57.9% | +49.3% to +64.4% | 8 | 8 | +39.4% | 8 |
| FY19E $10.03 (guide figure) (2019-02-27 to 2019-12-27) | 44 | +61.6% | +46.9% to +99.9% | 44 | 38 | +36.1% | 10 |
| latest print Q3 FY18 (2019-01-04 to 2019-02-22) | 8 | +57.9% | +49.3% to +64.4% | 8 | 8 | +39.4% | 8 |
| latest print Q4 FY18 (2019-02-27 to 2019-05-17) | 12 | +63.1% | +46.9% to +81.3% | 12 | 12 | +37.4% | 8 |
| latest print Q1 FY19 (2019-05-22 to 2019-08-16) | 13 | +58.3% | +52.6% to +74.2% | 13 | 13 | +37.0% | 2 |
| latest print Q2 FY19 (2019-08-21 to 2019-11-15) | 13 | +53.9% | +48.2% to +63.7% | 13 | 7 | +29.5% | 0 |
| latest print Q3 FY19 (2019-11-20 to 2019-12-27) | 6 | +90.6% | +81.7% to +99.9% | 6 | 6 | +47.3% | 0 |

Three years: 30 of 52 dates cleared the hurdle and 43 beat SPY (+25.4% to +148.2%).

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2020-01-03 to 2020-05-01) | 2 | +92.4% | +43.4% to +92.4% | 2 | 1 | +56.7% | 0 |
| class RICH, legacy tier ACCUMULATE (2020-01-10 to 2020-05-15) | 8 | +62.2% | +29.1% to +78.4% | 6 | 4 | +45.8% | 2 |
| class RICH, legacy tier WATCHLIST (2020-02-07 to 2020-11-27) | 18 | +19.9% | +2.2% to +55.9% | 3 | 5 | +36.0% | 13 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-04-17) | 6 | +69.9% | +51.6% to +132.5% | 6 | 2 | +80.3% | 6 |
| class FAIR, legacy tier BUY (2020-04-24 to 2020-04-24) | 1 | +47.6% | +47.6% to +47.6% | 1 | 0 | +61.6% | 1 |
| class RICH, legacy tier AVOID (2020-06-05 to 2020-10-16) | 9 | +17.4% | +0.9% to +24.9% | 0 | 0 | +23.4% | 9 |
| class FAIR, legacy tier WATCHLIST (2020-09-04 to 2020-12-31) | 9 | +22.9% | +6.0% to +29.6% | 0 | 6 | +19.0% | 4 |
| FY19E $10.03 (guide figure) (2020-01-03 to 2020-02-21) | 8 | +65.8% | +46.5% to +92.4% | 8 | 8 | +43.4% | 0 |
| FY20E $10.45 (guide figure) (2020-02-26 to 2020-05-15) | 12 | +51.6% | +29.1% to +132.5% | 10 | 2 | +63.9% | 9 |
| FY20E $10.25 (FY19's) (2020-05-20 to 2020-12-31) | 33 | +18.4% | +0.9% to +29.6% | 0 | 8 | +20.6% | 26 |
| latest print Q3 FY19 (2020-01-03 to 2020-02-21) | 8 | +65.8% | +46.5% to +92.4% | 8 | 8 | +43.4% | 0 |
| latest print Q4 FY19 (2020-02-26 to 2020-05-15) | 12 | +51.6% | +29.1% to +132.5% | 10 | 2 | +63.9% | 9 |
| latest print Q1 FY20 (2020-05-20 to 2020-08-14) | 13 | +19.9% | +15.2% to +29.4% | 0 | 0 | +34.9% | 13 |
| latest print Q2 FY20 (2020-08-19 to 2020-11-13) | 13 | +6.0% | +0.9% to +18.6% | 0 | 1 | +18.0% | 12 |
| latest print Q3 FY20 (2020-11-18 to 2020-12-31) | 7 | +24.3% | +21.2% to +29.6% | 0 | 7 | +17.0% | 1 |

Three years: 5 of 53 dates cleared the hurdle and 17 beat SPY (+8.5% to +103.8%).

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2021-01-08 to 2021-04-09) | 7 | +22.2% | -5.0% to +25.3% | 0 | 6 | +9.7% | 5 |
| class RICH, legacy tier WATCHLIST (2021-01-22 to 2021-05-14) | 6 | -2.8% | -10.3% to +15.9% | 0 | 1 | -7.5% | 5 |
| class CHEAP, legacy tier BUY (2021-02-24 to 2021-06-25) | 9 | +4.2% | -2.8% to +23.3% | 0 | 4 | -1.1% | 4 |
| class FAIR, legacy tier ACCUMULATE (2021-03-26 to 2021-04-01) | 2 | +0.7% | -2.0% to +0.7% | 0 | 0 | -1.0% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2021-05-28 to 2021-08-13) | 8 | +3.1% | -3.6% to +5.6% | 0 | 1 | -6.9% | 1 |
| class RICH, legacy tier AVOID (2021-08-18 to 2021-12-31) | 20 | -8.2% | -21.5% to +6.5% | 0 | 4 | -15.9% | 16 |
| FY20E $10.25 (FY19's) (2021-01-08 to 2021-02-19) | 7 | +22.2% | +15.9% to +25.3% | 0 | 7 | +9.7% | 4 |
| FY21E $11.94 (FY20's) (2021-02-24 to 2021-12-31) | 45 | -2.6% | -21.5% to +23.3% | 0 | 9 | -7.9% | 29 |
| latest print Q3 FY20 (2021-01-08 to 2021-02-19) | 7 | +22.2% | +15.9% to +25.3% | 0 | 7 | +9.7% | 4 |
| latest print Q4 FY20 (2021-02-24 to 2021-05-14) | 12 | -2.0% | -10.3% to +23.3% | 0 | 4 | -2.4% | 12 |
| latest print Q1 FY21 (2021-05-19 to 2021-08-13) | 13 | +0.8% | -3.6% to +5.6% | 0 | 1 | -6.3% | 1 |
| latest print Q2 FY21 (2021-08-18 to 2021-11-12) | 13 | -4.8% | -21.5% to +6.5% | 0 | 4 | -8.9% | 9 |
| latest print Q3 FY21 (2021-11-17 to 2021-12-31) | 7 | -17.6% | -19.0% to -4.6% | 0 | 0 | -23.7% | 7 |

Three years: 1 of 52 dates cleared the hurdle and 11 beat SPY (-0.1% to +58.2%).

## What the 2018-2021 labels suggest (hypotheses only)

- **CHEAP held on 48 of 60 dates, FAIR on 15 of 24, RICH on 49 of 125.** 103 of the 209 dates cleared the hurdle and 128 beat SPY. The median two-year return is +31.5%, the median excess +6.8 pp. It is the first range since
  2010-2013 with all three classes.

  | Class or tier | Dates | Median 2-yr return | Median excess over SPY | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|---|
  | CHEAP | 60 | +51.4% | +9.6 pp | 36 | 44 |
  | FAIR | 24 | +23.1% | +12.0 pp | 4 | 17 |
  | RICH | 125 | +33.4% | +2.9 pp | 63 | 67 |
  | BUY | 64 | +59.3% | +12.1 pp | 51 | 53 |
  | ACCUMULATE | 47 | +39.9% | +6.8 pp | 29 | 30 |
  | WATCHLIST | 61 | +24.8% | +9.4 pp | 20 | 37 |
  | AVOID | 37 | +4.3% | -6.1 pp | 3 | 8 |

  The four tiers fall in order on the return; the classes don't (RICH is above FAIR).
- **CHEAP worked while the company gave a guide and failed on a pandemic quarter's growth.**

  | Dates | Class | Dates | Median 2-yr return | Median excess | Cleared the hurdle | Beat SPY | Call held |
  |---|---|---|---|---|---|---|---|
  | with a numeric guide (to 2020-05-15) | CHEAP | 43 | +59.3% | +14.6 pp | 36 | 39 | 43 |
  | | FAIR | 6 | +43.4% | +13.2 pp | 4 | 5 | 4 |
  | | RICH | 75 | +48.8% | +12.9 pp | 63 | 60 | 6 |
  | without one (from 2020-05-20) | CHEAP | 17 | +3.1% | -3.8 pp | 0 | 5 | 5 |
  | | FAIR | 18 | +21.7% | +11.8 pp | 0 | 12 | 11 |
  | | RICH | 50 | +4.0% | -8.2 pp | 0 | 7 | 43 |

  From 2021-05-19 to 2021-08-13 the model put +37%/yr into BASE, called the stock CHEAP at 25x to 28x, and 1 of the 13 calls held. The README's sensitivity with no growth assumed where no guide stands turns 15 of the 17
  CHEAP dates RICH. That test was written before the outcomes and is no reason to change the rule here; it is a question for other tickers' unguided years.
- **The plain multiple ranked the return better than the model's composites.** Rank correlation with the two-year return: P/E on the year's EPS -0.76, its own percentile -0.75, adjusted gap +0.14, proxy composite -0.50. In 2014-2017 the P/E gave
  -0.59 and the gap +0.59.

  | P/E (groups cut after seeing the outcomes) | Dates | Median 2-yr return | Median excess | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|---|
  | below 18x | 8 | +66.1% | +15.4 pp | 8 | 7 |
  | 18-20x | 37 | +57.9% | +14.6 pp | 29 | 35 |
  | 20-22x | 48 | +48.5% | +15.0 pp | 40 | 43 |
  | 22-25x | 36 | +48.6% | +1.0 pp | 24 | 20 |
  | 25x and above | 80 | +4.4% | -4.7 pp | 2 | 23 |

- **By year** the median two-year return is +34.8% (2018), +59.5% (2019), +24.8% (2020) and +0.2% (2021). Within 2019 every date cleared the hurdle, whatever its class.
- **Buying the March 2020 fall** (six CHEAP dates, 2020-03-13 to 2020-04-17) gave +51.6% to +132.5% in two years, but only two of the six beat SPY, which fell and recovered too.
- **The guides were a floor again until they stopped:** no release lowered an EPS guide of 2018 or 2019, though the 2019 sales guide was cut twice.
- **Agreement between the robustness variants did not help:** all eight agree on 116 dates and 53 of those calls held (46%), against 59 of the other 93 (63%).
- **The scenarios:** the two-year price fell nearest BULL on 78 dates, BASE on 63, XBULL on 48 and BEAR on 20, the first range here since 2010 with BEAR landings.
- **Drawdowns** within two years ran from -25.9% to -38.4%.
- **Three years on,** 83 of 209 dates cleared the hurdle and 123 beat SPY (-0.1% to +154.6%).
- **The kind held:** DURABLE, risk 2 then; DURABLE, risk 1 in the 2026 profile. Label only.

Neighbouring weeks overlap: two falls (late 2018, March 2020), one surge and one peak, so four or five observations rather than 209.
