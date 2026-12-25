# ALL 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed (retro/README.md, "ALL").
These are hypotheses for the live model, to be tested on other tickers and periods. None may feed `retro/facts/ALL.json`, `retro/build_all.py`, the
engine or any rule of any ticker. Tables: `python3 retro/generators/all/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`;
"call held" is `call_check_2y`: CHEAP should clear the 15%/yr hurdle or beat SPY).

## What happened

- **CHEAP on every date failed: the call held on 20 of 105.** The median two-year return was -5.2%, 61 dates lost money, and 5 beat SPY.
- **2008 was the worst part:** 2 of 53 held, the median was -30.0%, and no date beat SPY. The stock fell 57-73% inside the two years after each of those dates.
- **The calls that held were the lowest prices.** All 16 dates under $24 held (+39% to +129%). Of the 89 at $24 or more, 4 did.
- **The best start was 2009-03-06:** $14.55 returned +128.9%, 30 points more than SPY.
- **After Q2 2009 no call held:** 22 dates from 2009-08-07 at $27.79-31.92 returned -20.6% to +0.4%.
- The price landed in the BEAR case on 93 dates and in the BASE case on 12. The model's own probabilities had put BEAR above BASE on 79 of the 105.

## Observations (hypotheses)

1. **A peak-year anchor made the label useless.** $7.84 and $7.77 were the two highest years of the history. Against them any price looked cheap, so CHEAP carried no information.
   For an insurer after two years with few catastrophes, a multi-year average of EPS is worth testing.
2. **The loss-year rule kept the peak alive.** With FY2008 out, 2007's earnings stood for all of 2009, a year after they had gone. The company's own $3.22 for 2008 would have turned only 4-6 dates away
   from CHEAP, so the anchor of the last year alone does not explain the failure.
3. **The signals had seen it.** The proxy composite was 1.15-1.80 for all but nine dates, below BASE. The class does not use it, and no signal value could have moved a class (README, sensitivities).
4. **The scores ranked returns weakly or backwards.** Over the 105 dates the rank correlation with the two-year return is -0.48 for the proxy composite, +0.38 for the adjusted gap and -0.94 for the price.
   The composite was highest (2.15) from November 2009, when returns were about -3%: the combined ratio was compared with the hurricane quarter of 2008.
5. **BASE and BULL multiples of 10x and 18x came from years of low earnings** (2001, 2002, 2005). A multiple measured on a trough was applied to a peak. The same pairing can arise in any cyclical history.
6. **Few independent observations.** The 105 weeks hold about three episodes, all inside one market fall and rebound.


## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-31) | 53 | -30.0% | -38.1% to +49.3% | 2 | 0 | -36.2% | 2 |
| FY07E $7.84 (last full year, FY06) (2008-01-04 to 2008-01-25) | 4 | -34.6% | -35.7% to -31.2% | 0 | 0 | -48.6% | 0 |
| FY08E $7.77 (last full year, FY07) (2008-01-31 to 2008-12-31) | 49 | -29.4% | -38.1% to +49.3% | 2 | 0 | -35.1% | 2 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | -34.6% | -35.7% to -31.2% | 0 | 0 | -48.6% | 0 |
| latest print Q4 2007 (2008-01-31 to 2008-04-18) | 12 | -28.9% | -34.2% to -26.3% | 0 | 0 | -42.5% | 0 |
| latest print Q1 2008 (2008-04-25 to 2008-07-18) | 13 | -32.7% | -38.1% to -25.2% | 0 | 0 | -40.9% | 0 |
| latest print Q2 2008 (2008-07-25 to 2008-10-17) | 13 | -31.0% | -35.5% to +27.0% | 0 | 0 | -33.7% | 0 |
| latest print Q3 2008 (2008-10-24 to 2008-12-31) | 11 | +19.8% | +2.0% to +49.3% | 2 | 0 | +13.0% | 2 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -43.5% to +30.3%

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-12-31) | 52 | +23.7% | -20.6% to +128.9% | 18 | 5 | +16.9% | 18 |
| FY08E $7.77 (last full year, FY07) (2009-01-09 to 2009-01-23) | 3 | +12.3% | +9.4% to +23.7% | 0 | 0 | +6.7% | 0 |
| FY09E $7.77 (last full year, FY07) (2009-01-30 to 2009-12-31) | 49 | +25.8% | -20.6% to +128.9% | 18 | 5 | +17.0% | 18 |
| latest print Q3 2008 (2009-01-09 to 2009-01-23) | 3 | +12.3% | +9.4% to +23.7% | 0 | 0 | +6.7% | 0 |
| latest print Q4 2008 (2009-01-30 to 2009-05-01) | 14 | +55.5% | +41.0% to +128.9% | 14 | 5 | +45.2% | 14 |
| latest print Q1 2009 (2009-05-08 to 2009-07-31) | 13 | +28.5% | +9.0% to +39.9% | 4 | 0 | +23.9% | 4 |
| latest print Q2 2009 (2009-08-07 to 2009-10-30) | 13 | -9.4% | -20.6% to +0.4% | 0 | 0 | +3.8% | 0 |
| latest print Q3 2009 (2009-11-06 to 2009-12-31) | 9 | -3.2% | -7.6% to -0.2% | 0 | 0 | +1.5% | 0 |
3y (52 dates with one): 15 of 52 cleared, 17 beat SPY; range +1.7% to +131.3%
