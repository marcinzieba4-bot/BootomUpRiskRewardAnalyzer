# MET 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed (retro/README.md, "MET").
These are hypotheses for the live model, to be tested on other tickers and periods. None may feed `retro/facts/MET.json`, `retro/build_met.py`, the
engine or any rule of any ticker. Tables: `python3 retro/generators/met/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`;
"call held" is `call_check_2y`: CHEAP should clear the 15%/yr hurdle or beat SPY, FAIR should land within 15 points of SPY).

## What happened

- **The class did not discriminate.** 101 of 105 dates are CHEAP and all 105 are BUY. CHEAP held on 35 of the 101, with a median two-year return of -5.3%. FAIR held on none of 4.
- **Buying in 2008 before the October fall lost money on every date.** The 40 dates to 2008-10-03 returned -39% to -4% over two years, all behind SPY.
- **CHEAP paid from the crash to July 2009.** The call held on 35 of the 42 dates from 2008-10-10 to 2009-07-24, up to +285% from $12.22 on 2009-03-06.
- **From the Q2 2009 print it stopped paying.** The 23 dates from 2009-07-31 returned -23% to +26%, none beat SPY and none held.
- The price landed in the BEAR case on 76 dates and in BASE on 29. It never reached BULL.

## Observations (hypotheses)

1. **Only the distance below the floor separated good from bad dates.** At more than 40% below the EPP floor the call held on 19 of 20 dates (median +75%). At
   20-40% below it held on 16 of 35. At less than 20% below, or above the floor, it held on 0 of 50. The class treats all of these the same.
2. **A P/E on last year's profit hid the 2009 losses.** The models read 2.7-8.7x a $4.54 profit that held $1.8 billion of net investment gains, while three quarters of 2009 were
   losses. That helped at $12-30 and hurt at $34-39.
3. **The EPS line decides the class, and the unused ones did better here.** At operating earnings 38 dates turn RICH and 27 of those calls held. At net income per share 46 turn RICH and 35 held, but
   part of that comes from the 2006 real estate gain in the history, an accident rather than a signal. One company and one crisis do not justify changing the CB rule.
4. **The signals warned and were not heard.** The proxy composite fell from 2.65 to 1.90 in May 2008 and to 1.15 in May 2009, and the class stayed CHEAP. With every signal at BEAR,
   25 dates turn RICH and all 25 calls hold. That is a hypothesis for a cap on CHEAP, to be tested elsewhere.
5. **A guide of net income in dollars added nothing.** The December 2008 range missed the year by a little ($4.14 against $4.52 at the low end) and moved no class.
6. **Few independent observations.** The 105 weeks hold about four episodes: the slide to September 2008, the crash, the rebound and the plateau. Overlapping two-year windows
   make the counts look firmer than they are.

## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2008-01-04 to 2008-02-01) | 4 | -32.9% | -37.9% to -31.5% | 0 | 0 | -46.8% | 0 |
| class CHEAP, legacy tier BUY (2008-01-25 to 2008-12-31) | 49 | -24.0% | -39.2% to +118.2% | 8 | 3 | -29.5% | 8 |
| FY07E $3.85 (last full year, FY06) (2008-01-04 to 2008-02-01) | 5 | -32.9% | -37.9% to -30.6% | 0 | 0 | -46.8% | 0 |
| FY08E $5.43 (last full year, FY07) (2008-02-08 to 2008-02-22) | 3 | -38.7% | -39.2% to -38.0% | 0 | 0 | -44.8% | 0 |
| FY08E $5.44 (last full year, FY07) (2008-02-29 to 2008-11-07) | 37 | -24.3% | -35.0% to +40.3% | 2 | 0 | -31.3% | 2 |
| FY08E $5.22 (last full year, FY07) (2008-11-14 to 2008-12-05) | 4 | +46.1% | +35.3% to +118.2% | 4 | 2 | +40.1% | 4 |
| FY08E $5.06 (EPS guide) (2008-12-12 to 2008-12-31) | 4 | +38.8% | +21.4% to +51.8% | 2 | 1 | +20.6% | 2 |
| latest print Q3 2007 (2008-01-04 to 2008-02-01) | 5 | -32.9% | -37.9% to -30.6% | 0 | 0 | -46.8% | 0 |
| latest print Q4 2007 (2008-02-08 to 2008-04-25) | 12 | -26.3% | -39.2% to -20.1% | 0 | 0 | -42.6% | 0 |
| latest print Q1 2008 (2008-05-02 to 2008-07-25) | 13 | -26.7% | -30.7% to -18.6% | 0 | 0 | -34.8% | 0 |
| latest print Q2 2008 (2008-07-31 to 2008-10-24) | 13 | -22.0% | -30.9% to +40.3% | 2 | 0 | -27.5% | 2 |
| latest print Q3 2008 (2008-10-31 to 2008-12-31) | 10 | +36.4% | +21.4% to +118.2% | 6 | 3 | +28.9% | 6 |

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-12-31) | 52 | +36.4% | -23.3% to +285.0% | 27 | 17 | +33.8% | 27 |
| FY08E $5.06 (EPS guide) (2009-01-09 to 2009-01-30) | 4 | +69.1% | +49.2% to +79.1% | 4 | 4 | +42.7% | 4 |
| FY09E $4.54 (last full year, FY08) (2009-02-05 to 2009-12-31) | 48 | +30.5% | -23.3% to +285.0% | 23 | 13 | +26.7% | 23 |
| latest print Q3 2008 (2009-01-09 to 2009-01-30) | 4 | +69.1% | +49.2% to +79.1% | 4 | 4 | +42.7% | 4 |
| latest print Q4 2008 (2009-02-05 to 2009-04-24) | 12 | +90.0% | +56.8% to +285.0% | 12 | 10 | +72.1% | 12 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +42.3% | +28.3% to +75.8% | 11 | 3 | +40.0% | 11 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | -12.2% | -23.3% to +25.7% | 0 | 0 | +11.0% | 0 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | -5.9% | -11.7% to +12.5% | 0 | 0 | +18.2% | 0 |

Three years on, 1 of the 53 dates of 2008 and 7 of the 52 dates of 2009 cleared the hurdle.
