# AIG 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed (retro/README.md, "AIG").
These are hypotheses for the live model, to be tested on other tickers and periods. None may feed `retro/facts/AIG.json`, `retro/build_aig.py`, the
engine or any rule of any ticker. Tables: `python3 retro/generators/aig/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`;
"call held" is `call_check_2y`: CHEAP should clear the 15%/yr hurdle or beat SPY).

## What happened

- **The series failed as a stock-picking signal in 2008.** CHEAP held on 28 of 87 dates. The first 8 dates (CHEAP and BUY at $46-58) lost 96-97% over two
  years, and the 13 CHEAP dates from 2008-07-03 to 2008-09-26 lost 42-93%.
- **RICH was right on all 16 dates** (2008-02-29 to 2008-06-20), each a loss of 93-96%. The two FAIR dates lost as much. The legacy tier said BUY,
  ACCUMULATE or WATCHLIST on all of those dates, never AVOID.
- **CHEAP paid after the collapse.** The call held on 20 dates from 2008-11-21 to 2009-04-24, among them +462% from $0.42 (2009-02-27). The
  nine from 2008-10-03 to 2008-12-05 that fell short, and 2009-04-17, returned -50% to +30%.
- **From August 2009 it stopped paying again.** The 22 dates from the Q2 2009 print returned -36% to +31%, and the call held on 2.
- The price landed in the BEAR case on 90 dates and in BASE on 15.

## Observations (hypotheses)

1. **A P/E on last year's profit cannot see a solvency problem.** From July 2008 the models read 0.2-11x a 2007 profit as deep value while three quarters
   of losses had already passed that profit. A gate for "the trailing four quarters are a loss larger than the anchor year's profit" is worth testing on C, BAC and MS. It would also
   have removed the winning dates of early 2009.
2. **Keeping the swap marks in FY2007 made the only useful sell call.** With FY2007 excluded, or at the company's adjusted figure, all 18 dates of spring 2008
   turn CHEAP, and all 18 lost over 92%. Marks that management called unlikely to become real losses were the warning.
3. **The signals warned while the class did not.** On the 45 dates from the Q4 2007 print to the end of 2008 the proxy composite sat at 1.35-1.55, with the combined
   ratio, investment income, book value and margin mostly at BEAR. The class still turned CHEAP on price alone. A cap on CHEAP when most data signals are at BEAR is a hypothesis, and one
   that would have missed the lowest prices of 2009, where the composite was lowest too (1.30).
4. **Total revenue growth breaks down for a financial company in crisis.** BASE went from -98% to -229% to +2,801% a year. No class rested on it here, because the price was so far below
   the anchor. Near the median it would have decided the class.
5. **Dilution is invisible to the rules.** The share counts leave out the government's 77.9% stake. The released book value of $19.60 a share at the end of 2008 was
   $3.65 pro forma for it.
6. **Few independent observations.** The 105 weeks hold about six episodes. The early 2009 gains rest on one rebound from a price under $1.

The two-year returns of dates before 2011-01-20 count $8.70 a share that Yahoo books as a dividend on that day.

## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-31) | 35 | -90.0% | -96.7% to +83.2% | 5 | 3 | -91.1% | 5 |
| class RICH, legacy tier WATCHLIST (2008-02-29 to 2008-05-02) | 9 | -95.2% | -96.0% to -94.4% | 0 | 0 | -96.7% | 9 |
| class FAIR, legacy tier ACCUMULATE (2008-03-14 to 2008-03-14) | 1 | -94.8% | -94.8% to -94.8% | 0 | 0 | -96.3% | 0 |
| class RICH, legacy tier ACCUMULATE (2008-05-09 to 2008-05-23) | 3 | -94.0% | -94.2% to -93.9% | 0 | 0 | -95.9% | 3 |
| class RICH, legacy tier BUY (2008-05-30 to 2008-06-20) | 4 | -93.9% | -94.2% to -93.4% | 0 | 0 | -95.3% | 4 |
| class FAIR, legacy tier BUY (2008-06-27 to 2008-06-27) | 1 | -92.5% | -92.5% to -92.5% | 0 | 0 | -94.2% | 0 |
| FY07E $5.35 (last full year, FY06) (2008-01-04 to 2008-02-22) | 8 | -96.2% | -96.7% to -95.7% | 0 | 0 | -97.3% | 0 |
| FY08E $2.39 (last full year, FY07) (2008-02-29 to 2008-12-31) | 45 | -91.8% | -96.0% to +83.2% | 5 | 3 | -93.0% | 21 |
| latest print Q3 2007 (2008-01-04 to 2008-02-22) | 8 | -96.2% | -96.7% to -95.7% | 0 | 0 | -97.3% | 0 |
| latest print Q4 2007 (2008-02-29 to 2008-05-02) | 10 | -95.1% | -96.0% to -94.4% | 0 | 0 | -96.6% | 9 |
| latest print Q1 2008 (2008-05-09 to 2008-08-01) | 13 | -93.4% | -94.2% to -91.3% | 0 | 0 | -95.0% | 7 |
| latest print Q2 2008 (2008-08-08 to 2008-11-07) | 14 | -49.7% | -91.8% to +22.2% | 0 | 0 | -54.6% | 0 |
| latest print Q3 2008 (2008-11-11 to 2008-12-31) | 8 | +36.0% | -6.0% to +83.2% | 5 | 3 | +9.7% | 5 |

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-12-31) | 52 | +19.9% | -36.4% to +462.4% | 21 | 21 | +21.6% | 23 |
| FY08E $2.39 (last full year, FY07) (2009-01-09 to 2009-02-27) | 8 | +134.1% | +88.7% to +462.4% | 8 | 8 | +88.9% | 8 |
| FY09E $2.39 (last full year, FY07) (2009-03-03 to 2009-06-26) | 17 | +30.1% | -2.0% to +437.3% | 8 | 6 | +32.8% | 8 |
| FY09E $47.8 (last full year, FY07) (2009-07-02 to 2009-12-31) | 27 | -6.1% | -36.4% to +229.1% | 5 | 7 | +1.6% | 7 |
| latest print Q3 2008 (2009-01-09 to 2009-02-27) | 8 | +134.1% | +88.7% to +462.4% | 8 | 8 | +88.9% | 8 |
| latest print Q4 2008 (2009-03-03 to 2009-05-01) | 9 | +86.2% | +30.1% to +437.3% | 8 | 6 | +74.3% | 8 |
| latest print Q1 2009 (2009-05-08 to 2009-07-31) | 13 | +19.9% | -2.0% to +229.1% | 5 | 5 | +27.3% | 5 |
| latest print Q2 2009 (2009-08-07 to 2009-10-30) | 13 | -15.9% | -36.4% to +30.6% | 0 | 2 | -8.7% | 2 |
| latest print Q3 2009 (2009-11-06 to 2009-12-31) | 9 | +5.8% | -13.6% to +15.7% | 0 | 0 | +1.6% | 0 |

Three years on, 0 of the 53 dates of 2008 and 18 of the 52 dates of 2009 cleared the hurdle.
