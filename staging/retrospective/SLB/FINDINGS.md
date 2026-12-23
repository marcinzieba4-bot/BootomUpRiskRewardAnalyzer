# SLB retrospective findings (hindsight)

Patterns seen in `outcome.json` for the SLB weekly dates: 105 from 2008-01-04 to 2009-12-31, all Schlumberger Limited (NYSE: SLB). They are **labels and
hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's (the CVX, PSX, COP and DVN batches built at
the same time are separate). The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were
committed and pushed (abcd7506b5, be3891446f, ad739afd5f, 6ab1e39d7f, 81e27cb8b5), on 2026-12-23. The one-line 2026 profile that `retro_tool outcome` copies into each
`outcome.json` (`profile_drift`: today CYCLICAL, risk 2, as then) was first seen there. Every date has its 6-month, 1-, 2- and 3-year horizons, with the
dividends paid in each. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the
benchmark (SPY). The tables come from `retro/generators/slb/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -26.6% | -44.4% to +116.0% | 11 | 14 | -32.3% | 14 |
| FY07E $3.04 (2008-01-04 to 2008-01-11) | 2 | -23.1% | -29.8% to -23.1% | 0 | 0 | -42.5% | 0 |
| FY08E $4.18 (2008-01-18 to 2008-12-26) | 50 | -26.6% | -44.4% to +116.0% | 11 | 14 | -31.5% | 14 |
| latest print Q3 2007 (2008-01-04 to 2008-01-11) | 2 | -23.1% | -29.8% to -23.1% | 0 | 0 | -42.5% | 0 |
| latest print Q4 2007 (2008-01-18 to 2008-04-11) | 13 | -21.5% | -27.5% to -8.8% | 0 | 3 | -31.4% | 3 |
| latest print Q1 2008 (2008-04-18 to 2008-07-11) | 13 | -38.6% | -44.4% to -26.6% | 0 | 0 | -39.4% | 0 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | -33.9% | -42.0% to +7.8% | 0 | 0 | -31.5% | 0 |
| latest print Q3 2008 (2008-10-17 to 2008-12-26) | 11 | +55.4% | +32.4% to +116.0% | 11 | 11 | +31.7% | 11 |
3y (52 dates with one): 8 of 52 cleared, 22 beat SPY; range -23.4% to +104.3%
1-year total returns: -56.1% to 67.7%. 2-year return less SPY: -31.6 to 71.1 points.
Deepest fall inside the two years: -68.0% to -29.3%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +51.8% | +2.5% to +162.4% | 36 | 40 | +41.7% | 40 |
| FY08E $4.18 (2009-01-02 to 2009-01-16) | 3 | +93.6% | +86.7% to +122.0% | 3 | 3 | +52.2% | 3 |
| FY09E $4.5 (2009-01-23 to 2009-12-31) | 50 | +51.6% | +2.5% to +162.4% | 33 | 37 | +40.7% | 37 |
| latest print Q3 2008 (2009-01-02 to 2009-01-16) | 3 | +93.6% | +86.7% to +122.0% | 3 | 3 | +52.2% | 3 |
| latest print Q4 2008 (2009-01-23 to 2009-04-17) | 13 | +111.7% | +89.8% to +162.4% | 13 | 13 | +62.3% | 13 |
| latest print Q1 2009 (2009-04-24 to 2009-07-17) | 13 | +60.2% | +41.7% to +84.0% | 13 | 13 | +39.7% | 13 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +32.4% | +2.5% to +72.2% | 7 | 9 | +40.4% | 9 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +15.4% | +6.1% to +25.2% | 0 | 2 | +28.9% | 2 |
3y (53 dates with one): 17 of 53 cleared, 11 beat SPY; range +8.9% to +118.2%
1-year total returns: -5.4% to 79.6%. 2-year return less SPY: -12.9 to 82.9 points.
Deepest fall inside the two years: -39.3% to -29.3%.

## What the labels suggest (hypotheses only)

- **One class, two opposite outcomes.** CHEAP on all 105 dates held on 54. It held on 3 of the first 41 dates (to 2008-10-10), on all 49 from 2008-10-17 to 2009-09-18, and on 2 of
  the last 15. A class that never changes cannot tell these stretches apart.
- **The early calls failed on the earnings base and the multiple together.** From April to September 2008 the price was 20-25 times a record EPS, against a median of about 33 times set in
  1998-2003, when EPS was depressed. The two-year return was -27% to -44%. The only checks that asked for caution were the BEAR price ($22) and the five-year window, which turns
  no more than seven dates.
- **The best dates carried falling signals.** From January to April 2009 the proxy composite was 2.20, under 2008's 2.35, and the two-year return was +90% to +162%. The composite reached its low
  (1.50) in July 2009, when returns had already shrunk. For this cyclical stock the signals trailed the price.
- **The distance to the panic floor ordered the dates better than the class did.** The price was from 7% over to 29% under the floor in the first half of 2008 (3 of 26 held),
  and 53-67% under it from 2008-10-17 to 2009-04-17 (27 of 27 held). Over the 105 dates the rank correlation of the gap with the two-year return is -0.97.
- **The stale EPS anchor did no harm here** ($4.50 through 2009 against $3.14 over the last four quarters), because the price had fallen further than the earnings.

**What could be used from this, once tested elsewhere:** for a cyclical company on record earnings, a CHEAP that rests on a median P/E from a trough decade deserves a second
look at the EPS the multiple is applied to; and the gap to the floor may be worth more than the class. Both are observations on one stock through one crash, with overlapping two-year
windows (effectively two or three independent observations). They are not evidence for a rule.
