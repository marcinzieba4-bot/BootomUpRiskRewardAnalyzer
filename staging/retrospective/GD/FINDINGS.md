# GD retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 GD weekly dates from 2008-01-04 to 2009-12-31 (General Dynamics Corporation, NYSE: GD). They are **labels and hypotheses**: never feed them back into the
method or the fact sheet, and never into another ticker's. The batch was scored on 2026-12-25, only after its point-in-time build, validation outputs, README section and firewall result were
committed and pushed (aa0ac450f, 742fb8ea5, fa49f1566, 8337a442f). Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is +32.2% over two years.
"Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). The tables come from `retro/generators/gd/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 51 | -12.5% | -34.5% to +37.3% | 5 | 13 | -24.5% | 18 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-11 to 2008-01-11) | 1 | -15.0% | -15.0% to -15.0% | 0 | 0 | -34.1% | 0 |
| FY07E $5.03 (2008-01-04 to 2008-01-18) | 3 | -15.0% | -16.3% to -9.0% | 0 | 2 | -33.9% | 2 |
| FY08E $5.6 (2008-01-24 to 2008-07-18) | 26 | -15.2% | -25.8% to -3.7% | 0 | 11 | -27.8% | 11 |
| FY08E $6.03 (2008-07-24 to 2008-12-26) | 23 | +15.9% | -34.5% to +37.3% | 5 | 0 | +9.7% | 5 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | -15.0% | -16.3% to -9.0% | 0 | 2 | -33.9% | 2 |
| latest print Q4 2007 (2008-01-24 to 2008-04-18) | 13 | -9.1% | -16.9% to -3.7% | 0 | 9 | -28.3% | 9 |
| latest print Q1 2008 (2008-04-24 to 2008-07-18) | 13 | -21.2% | -25.8% to -8.0% | 0 | 2 | -23.6% | 2 |
| latest print Q2 2008 (2008-07-24 to 2008-10-17) | 13 | -26.1% | -34.5% to +17.4% | 0 | 0 | -21.1% | 0 |
| latest print Q3 2008 (2008-10-23 to 2008-12-26) | 10 | +32.6% | +18.1% to +37.3% | 5 | 0 | +21.4% | 5 |

Three years: 0 of 52 cleared, 0 beat SPY; range -31.5% to +37.1%. One-year returns: -54.4% to +34.0%. Two-year return less SPY: -22.7 to +5.8 points. Deepest fall inside the two years: -61.6% to -40.7%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +29.7% | -5.9% to +117.9% | 24 | 7 | +19.3% | 24 |
| FY08E $6.03 (2009-01-02 to 2009-01-23) | 4 | +38.1% | +24.0% to +42.9% | 2 | 0 | +23.7% | 2 |
| FY09E $6.72 (2009-01-29 to 2009-02-27) | 5 | +48.0% | +32.8% to +80.6% | 5 | 0 | +24.9% | 5 |
| FY09E $6.05 (2009-03-06 to 2009-07-24) | 21 | +47.3% | +21.6% to +117.9% | 17 | 7 | +31.6% | 17 |
| FY09E $6.1 (2009-07-30 to 2009-10-23) | 13 | +3.3% | -5.9% to +29.7% | 0 | 0 | +10.8% | 0 |
| FY09E $6.17 (2009-10-29 to 2009-12-31) | 10 | +2.2% | -3.7% to +8.3% | 0 | 0 | +2.4% | 0 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +38.1% | +24.0% to +42.9% | 2 | 0 | +23.7% | 2 |
| latest print Q4 2008 (2009-01-29 to 2009-04-24) | 13 | +73.1% | +32.8% to +117.9% | 13 | 7 | +52.0% | 13 |
| latest print Q1 2009 (2009-04-30 to 2009-07-24) | 13 | +37.7% | +21.6% to +51.3% | 9 | 0 | +23.6% | 9 |
| latest print Q2 2009 (2009-07-30 to 2009-10-23) | 13 | +3.3% | -5.9% to +29.7% | 0 | 0 | +10.8% | 0 |
| latest print Q3 2009 (2009-10-29 to 2009-12-31) | 10 | +2.2% | -3.7% to +8.3% | 0 | 0 | +2.4% | 0 |

Three years: 9 of 53 cleared, 5 beat SPY; range +2.3% to +108.1%. One-year returns: -3.2% to +106.2%. Two-year return less SPY: -23.5 to +33.7 points. Deepest fall inside the two years: -40.7% to -29.0%.

## What the labels suggest (hypotheses only)

- **CHEAP on every date was mostly wrong: it held on 42 of 105.** Only 29 dates cleared the hurdle, all between 2008-11-21 and 2009-07-24; the other 13 lost money but less than SPY. The BUY tier did no better (42 of 104).
- **The stock rarely beat the index.** It did on 20 of 105 dates over two years: 13 to early May 2008 and 7 in March and April 2009. A buyer of the lows earned a good return, but SPY earned about as much or more.
- **The distance to the panic floor ordered the dates; the class could not.** At 30% or more under the floor 25 of 26 dates cleared the hurdle (median +48%); from 15% to 30% under it 4 of 35 (+16%); closer than
  that 0 of 44. The rank correlation of the gap with the two-year return is -0.93. The price alone gives -0.95, so this is mostly one crash seen twice, and with the return over SPY the gap has none (+0.12).
- **The low multiple stayed low.** On all 105 dates the price two years later was closer to the BEAR scenario than to any other, although earnings guides held near $6. A CHEAP that rests on a return to the ten-year median P/E
  (about 16x) needed something these inputs did not show.
- **The signals pointed the wrong way for the return and the right way against SPY** (rank correlation of the proxy composite -0.49 and +0.49): highest in early 2008, lowest at the end of 2009.
- **From 2009-07-30 the call failed on all 23 dates** ($55-69, -6% to +30%). By then operating earnings had stopped growing and the margin was falling, while the model's multiple was still near its lowest decile.

**What could be used from this, once tested elsewhere.**

- Treat a CHEAP on a defense stock as weak until the price is well under the panic floor: here only the dates 30% or more below it paid.
- When the P/E is low and earnings growth is turning negative, don't count on the ten-year median multiple; test the position at today's multiple first.
- Ask what the index offers at the same moment: the best GD dates were also the index's best.

These are observations on one stock through one crash, with overlapping two-year windows (effectively two or three independent observations). They are not evidence for a rule.
