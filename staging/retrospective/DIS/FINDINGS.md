# DIS retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 DIS weekly dates from 2008-01-04 to 2009-12-31, all The Walt Disney Company (NYSE: DIS). They are **labels and hypotheses**: never feed them back into the method or the
fact sheet, and never into another ticker's. The batch was scored on 2026-12-25, only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed (b5ebc2466d,
562e32bbac, a3489dad4d, eacfc6f9f6). Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should
clear the hurdle or beat the benchmark (SPY). The tables come from `retro/generators/dis/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +11.5% | -5.3% to +82.4% | 12 | 52 | -3.4% | 52 |
| FY08E $1.92 (2008-01-04 to 2008-10-31) | 44 | +8.3% | -5.3% to +57.8% | 4 | 44 | -9.4% | 44 |
| FY09E $2.27 (2008-11-07 to 2008-12-26) | 8 | +68.5% | +62.2% to +82.4% | 8 | 8 | +51.4% | 8 |
| latest print Q4 FY07 (2008-01-04 to 2008-02-01) | 5 | +5.7% | -1.4% to +9.8% | 0 | 5 | -17.8% | 5 |
| latest print Q1 FY08 (2008-02-07 to 2008-05-02) | 13 | +11.7% | -5.3% to +22.3% | 0 | 13 | -13.5% | 13 |
| latest print Q2 FY08 (2008-05-08 to 2008-07-25) | 12 | +4.2% | -1.3% to +18.0% | 0 | 12 | -5.2% | 12 |
| latest print Q3 FY08 (2008-08-01 to 2008-10-31) | 14 | +12.8% | +2.5% to +57.8% | 4 | 14 | +2.4% | 14 |
| latest print Q4 FY08 (2008-11-07 to 2008-12-26) | 8 | +68.5% | +62.2% to +82.4% | 8 | 8 | +51.4% | 8 |

3y (52 dates with one): 9 of 52 cleared, 48 beat SPY; range -4.1% to +76.6%
1-year total returns: -47.4% to 47.2%. 2-year return less SPY: 5.9 to 38.4 points.
Deepest fall inside the two years: -55.4% to -35.9%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +60.8% | +10.7% to +179.8% | 33 | 48 | +51.0% | 48 |
| FY09E $2.27 (2009-01-02 to 2009-11-06) | 45 | +73.0% | +10.7% to +179.8% | 33 | 42 | +56.2% | 42 |
| FY10E $1.82 (2009-11-13 to 2009-12-31) | 8 | +19.9% | +12.9% to +23.0% | 0 | 6 | +23.4% | 6 |
| latest print Q4 FY08 (2009-01-02 to 2009-01-30) | 5 | +86.6% | +59.9% to +96.5% | 5 | 5 | +60.5% | 5 |
| latest print Q1 FY09 (2009-02-05 to 2009-05-01) | 13 | +135.2% | +99.9% to +179.8% | 13 | 13 | +90.3% | 13 |
| latest print Q2 FY09 (2009-05-07 to 2009-07-24) | 12 | +73.0% | +55.8% to +81.4% | 12 | 12 | +57.9% | 12 |
| latest print Q3 FY09 (2009-07-31 to 2009-11-06) | 15 | +23.5% | +10.7% to +56.7% | 3 | 12 | +39.7% | 12 |
| latest print Q4 FY09 (2009-11-13 to 2009-12-31) | 8 | +19.9% | +12.9% to +23.0% | 0 | 6 | +23.4% | 6 |

3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +57.8% to +173.8%
1-year total returns: 16.9% to 112.1%. 2-year return less SPY: -3.1 to 81.2 points.
Deepest fall inside the two years: -35.9% to -16.5%.

## What the labels suggest (hypotheses only)

- **The class held on 100 of 105 dates, but 55 of those only beat SPY and missed the hurdle.** The other 45 cleared it. A buyer of January to September 2008 earned -5% to +22% in two years, after
  a fall of about 55%. CHEAP and BUY never changed, so the class could not tell these dates from those of early 2009.
- **The five misses are late:** 2009-09-11, 09-25, 10-02, 12-11 and 12-18, each within 3.1 points of SPY. The price had recovered to $27-32 while the EPS anchor was $2.27, then $1.82.
- **The gap to the panic floor ordered the dates.** Its rank correlation with the two-year return is -0.89. At 45% or more under the floor, 30 of 30 dates cleared the hurdle (median +92%); from 30% to 45% under, 14 of 26 (+35%); less than 30% under or above
  it, 1 of 49 (+8% to +10%). The price alone gives -0.93, so this is mostly one crash seen twice.
- **The signals pointed the wrong way.** The proxy composite has a rank correlation of -0.69: it was highest (2.85) in early 2008, before the worst entries, and lowest (1.35) from February to July 2009, before the best. The year-on-year changes trail the price.
- **The stale EPS anchor did no harm here.** $2.27 stood to November 2009 while the last four quarters fell to $1.83. On either figure the class is CHEAP on every date (`sens_dis.py`).
- **Three years were kinder than two:** 62 of 105 dates cleared the three-year hurdle, all 53 of 2009 among them.

**What could be used from this, once tested elsewhere:** for a company whose class never changes, look at how far the price is under the panic floor, not at the class, and do not wait for the quarterly signals to turn. Both are observations on one
stock through one crash, with overlapping two-year windows (effectively two or three independent observations). They are not evidence for a rule.
