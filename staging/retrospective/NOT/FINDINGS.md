# NOT retrospective findings (hindsight)

Patterns seen in `outcome.json` for the NOT weekly dates: 105 from 2008-01-04 to 2009-12-31, all Novartis AG (NYSE: NVS; NOT is the series
key). They are **labels and hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's. The batch
was scored only after its point-in-time build, validation, README section and firewall result were committed and pushed (52394c7d9, e0bb97d6f,
2ffb5a013), on 2026-12-23. Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is
+32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), FAIR should land within 15 points
of it, RICH should miss the hurdle and lag it. The tables come from `retro/generators/not/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2008-01-04 to 2008-04-04) | 3 | +10.4% | +1.9% to +12.9% | 0 | 3 | -8.0% | 0 |
| class RICH, legacy tier ACCUMULATE (2008-01-11 to 2008-01-18) | 2 | +4.7% | -2.6% to +4.7% | 0 | 2 | -16.3% | 0 |
| class CHEAP, legacy tier BUY (2008-01-25 to 2008-12-26) | 31 | +19.4% | -7.9% to +41.1% | 3 | 20 | -0.3% | 22 |
| class FAIR, legacy tier BUY (2008-02-01 to 2008-02-01) | 1 | +13.5% | +13.5% to +13.5% | 0 | 1 | -10.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2008-06-27 to 2008-10-03) | 4 | +11.9% | -1.6% to +13.6% | 0 | 4 | -2.9% | 4 |
| class FAIR, legacy tier ACCUMULATE (2008-07-03 to 2008-09-26) | 7 | -1.4% | -8.8% to +11.6% | 0 | 7 | -7.7% | 7 |
| class FAIR, legacy tier WATCHLIST (2008-07-18 to 2008-08-08) | 4 | -6.7% | -11.6% to -6.6% | 0 | 2 | -11.8% | 4 |
| FY07E $2.96 (2008-01-04 to 2008-01-11) | 2 | +1.9% | -2.6% to +1.9% | 0 | 2 | -18.5% | 0 |
| FY08E $2.8 (2008-01-18 to 2008-12-26) | 50 | +12.9% | -11.6% to +41.1% | 3 | 37 | -3.6% | 37 |
| latest print Q3 2007 (2008-01-04 to 2008-01-11) | 2 | +1.9% | -2.6% to +1.9% | 0 | 2 | -18.5% | 0 |
| latest print Q4 2007 (2008-01-18 to 2008-04-18) | 14 | +15.2% | +4.7% to +24.1% | 0 | 14 | -6.5% | 10 |
| latest print Q1 2008 (2008-04-22 to 2008-07-11) | 12 | -0.7% | -8.8% to +13.7% | 0 | 12 | -4.0% | 12 |
| latest print Q2 2008 (2008-07-18 to 2008-10-17) | 14 | +6.3% | -11.6% to +41.1% | 1 | 11 | -5.7% | 13 |
| latest print Q3 2008 (2008-10-21 to 2008-12-26) | 10 | +24.8% | +20.9% to +33.8% | 2 | 0 | +12.1% | 2 |

Over three years none of the 52 dates cleared the hurdle and 41 beat SPY (range +4.4% to +45.7%). The deepest fall within two years was -32.1%
to -44.4%, to the low of March 2009.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +39.6% | +1.1% to +76.7% | 31 | 29 | +26.9% | 40 |
| FY08E $2.8 (2009-01-02 to 2009-01-23) | 4 | +27.9% | +26.2% to +33.3% | 1 | 0 | +12.5% | 1 |
| FY09E $3.56 (2009-01-29 to 2009-12-31) | 49 | +43.7% | +1.1% to +76.7% | 30 | 29 | +28.2% | 39 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +27.9% | +26.2% to +33.3% | 1 | 0 | +12.5% | 1 |
| latest print Q4 2008 (2009-01-29 to 2009-04-17) | 12 | +61.5% | +39.6% to +76.7% | 12 | 2 | +44.7% | 12 |
| latest print Q1 2009 (2009-04-24 to 2009-07-10) | 12 | +66.7% | +54.0% to +72.2% | 12 | 12 | +40.0% | 12 |
| latest print Q2 2009 (2009-07-17 to 2009-10-16) | 14 | +31.3% | +18.8% to +55.4% | 6 | 14 | +24.9% | 14 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +11.7% | +1.1% to +21.6% | 0 | 1 | +6.8% | 1 |

Over three years 14 of the 53 dates cleared the hurdle and 7 beat SPY (range +21.6% to +73.0%). The deepest fall within two years was
-21.1% to -31.6%.

## What the labels say

- **CHEAP did better than the other two classes, in this one sample.** Its 88 dates returned a median +24.5% over two years; 34 cleared the hurdle, and no FAIR or RICH date
  did. FAIR's 12 dates had a median of -5.5%, RICH's 5 a median of +4.7%.
- **Much of that is the date, not the class.** From January to September 2008, where all three classes occur, CHEAP's 22 dates had a median of +12.4% and none cleared the
  hurdle. The large returns come after October 2008, when every date is CHEAP.
- **RICH was right on the return and wrong on the comparison.** All 5 dates missed the hurdle, but SPY fell further, so all 5 beat it and the call counts as failed.
- **The lowest multiples came with the highest returns.** All 24 dates between the Q4 2008 and Q2 2009 releases (9.8-12.0x the standing EPS) cleared the hurdle, with a median of
  +63.6%. Of the 20 dates from 2009-08-21 on, 1 did, though the class was still CHEAP.
- **The multiple did not return to its history.** After two years 54 dates were in the BEAR scenario band and 51 in the BASE one; none reached BULL. The
  window's median of 20-21x rests on 1999-2004.
- **Limits.** One ticker, two years, overlapping horizons and one market fall and rebound: far fewer than 105 independent observations.
