# HAL retrospective findings (hindsight)

Patterns seen in `outcome.json` for the HAL weekly dates: 105 from 2008-01-04 to 2009-12-31, all Halliburton Company (NYSE: HAL). They are **labels and
hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's. The batch was scored only after its point-in-time build,
validation outputs, README section and firewall result were committed and pushed (9157b0c09, 5d6c9bd0e, 27f361d4e, c404af25a), on 2026-12-23. The one-line 2026
profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today CYCLICAL, risk 2, as then) was first seen there. Every date has its
6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP
should clear the hurdle or beat the benchmark (SPY). The tables come from `retro/generators/hal/findings_tables.py 2008,2009`.


## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -15.9% | -51.8% to +192.6% | 12 | 21 | -33.4% | 21 |
| FY07E $2.16 (2008-01-04 to 2008-01-25) | 4 | -3.9% | -15.9% to +7.3% | 0 | 4 | -28.0% | 4 |
| FY08E $2.66 (2008-01-31 to 2008-12-26) | 48 | -19.4% | -51.8% to +192.6% | 12 | 17 | -33.4% | 17 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | -3.9% | -15.9% to +7.3% | 0 | 4 | -28.0% | 4 |
| latest print Q4 2007 (2008-01-31 to 2008-04-18) | 12 | -14.6% | -31.8% to -9.8% | 0 | 4 | -33.4% | 4 |
| latest print Q1 2008 (2008-04-24 to 2008-07-18) | 13 | -42.5% | -51.8% to -23.9% | 0 | 0 | -42.7% | 0 |
| latest print Q2 2008 (2008-07-24 to 2008-10-17) | 13 | -20.9% | -37.2% to +103.6% | 2 | 3 | -25.5% | 3 |
| latest print Q3 2008 (2008-10-22 to 2008-12-26) | 10 | +131.9% | +64.6% to +192.6% | 10 | 10 | +77.4% | 10 |
3y (52 dates with one): 12 of 52 cleared, 42 beat SPY; range -15.6% to +166.2%
1-year total returns: -60.9% to 97.3%. 2-year return less SPY: -36.3 to 147.7 points.
Deepest fall inside the two years: -75.0% to -39.5%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +118.6% | +9.7% to +214.6% | 40 | 50 | +72.3% | 50 |
| FY08E $2.66 (2009-01-02 to 2009-01-23) | 4 | +118.7% | +106.0% to +129.5% | 4 | 4 | +74.1% | 4 |
| FY09E $2.17 (2009-01-28 to 2009-04-17) | 12 | +180.5% | +129.1% to +214.6% | 12 | 12 | +102.2% | 12 |
| FY09E $2.91 (2009-04-23 to 2009-12-31) | 37 | +72.2% | +9.7% to +189.3% | 24 | 34 | +65.9% | 34 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +118.7% | +106.0% to +129.5% | 4 | 4 | +74.1% | 4 |
| latest print Q4 2008 (2009-01-28 to 2009-04-17) | 12 | +180.5% | +129.1% to +214.6% | 12 | 12 | +102.2% | 12 |
| latest print Q1 2009 (2009-04-23 to 2009-07-17) | 13 | +123.5% | +103.1% to +189.3% | 13 | 13 | +74.0% | 13 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +54.7% | +20.6% to +151.0% | 9 | 13 | +70.2% | 13 |
| latest print Q3 2009 (2009-10-21 to 2009-12-31) | 11 | +22.1% | +9.7% to +36.4% | 2 | 8 | +46.3% | 8 |
3y (53 dates with one): 23 of 53 cleared, 22 beat SPY; range +2.5% to +137.5%
1-year total returns: 2.8% to 113.2%. 2-year return less SPY: -8.5 to 131.3 points.
Deepest fall inside the two years: -49.9% to -39.5%.

## What the labels suggest (hypotheses only)

- **One class, two opposite outcomes.** CHEAP and BUY on all 105 dates held on 71, and 52 cleared the hurdle. It held on the first 8 dates (to 2008-02-22, only by losing less than SPY), on none of the 31
  from 2008-02-29 to 2008-09-26, and on 63 of the 66 from 2008-10-03. A class that never changes cannot tell these stretches apart.
- **The early calls failed on the earnings base and the multiple together.** From 2008-04-24 to 07-18 the price was 17-20 times a record EPS, against a median of 19 times that includes the trough years
  1999, 2000, 2003 and 2004. The two-year return was -24% to -52%. The checks that asked for some caution were
  a three-year window (22 classes, the first on 2008-04-18) and the five signals at BEAR (17, 2008-04-18 to 08-22).
- **The distance to the panic floor ordered the dates better than the class did.** At 20% or more under the floor all 37 dates held and cleared the hurdle (median +132%); from there to the floor 19 of 19 held;
  up to 30% above it 15 of 28; more than 30% above it 0 of 21 (median -39%). The rank correlation of the gap with the two-year return is -0.90. The price alone gives -0.96, so this is mostly one crash seen twice.
- **The signals did not order the dates.** The rank correlation of the proxy composite is -0.03: it was 2.55-2.75 before and after the fall, and at its low (1.65) in late 2009 returns were small but positive.
- **The stale EPS anchor did no harm here** ($2.91 through 2009 against $1.90 over the last four quarters), because the price had fallen further than the earnings. The recast of 2008 from $2.17 to $2.91 changed no class.

**What could be used from this, once tested elsewhere:** for a cyclical company on record earnings, a CHEAP that rests on a median P/E from trough years deserves a second look at the EPS the multiple is
applied to, and the gap to the floor may be worth more than the class. Both are observations on one stock through one crash, with overlapping two-year windows (effectively two or three independent
observations). They are not evidence for a rule.
