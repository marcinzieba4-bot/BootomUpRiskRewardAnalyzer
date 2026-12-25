# GE retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 GE weekly dates from 2008-01-04 to 2009-12-31 (General Electric Company, NYSE: GE). They are **labels and hypotheses**: never feed them back into the method or the fact
sheet, and never into another ticker's. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed (last of them 60aebe3b6), on 2026-12-25.
The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`) was first seen there. Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The
15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). The tables come from `retro/generators/ge/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -40.0% | -52.0% to +24.4% | 0 | 0 | -44.3% | 0 |
| FY07E $2.21 (2008-01-04 to 2008-01-11) | 2 | -47.1% | -52.0% to -47.1% | 0 | 0 | -62.1% | 0 |
| FY08E $2.2 (2008-01-18 to 2008-04-04) | 12 | -46.7% | -49.9% to -44.2% | 0 | 0 | -60.2% | 0 |
| FY08E $2.25 (2008-04-11 to 2008-09-19) | 24 | -40.0% | -43.6% to -34.1% | 0 | 0 | -44.3% | 0 |
| FY08E $2.02 (2008-09-26 to 2008-12-26) | 14 | -0.8% | -29.1% to +24.4% | 0 | 0 | -8.3% | 0 |
| latest print Q3 2007 (2008-01-04 to 2008-01-11) | 2 | -47.1% | -52.0% to -47.1% | 0 | 0 | -62.1% | 0 |
| latest print Q4 2007 (2008-01-18 to 2008-04-04) | 12 | -46.7% | -49.9% to -44.2% | 0 | 0 | -60.2% | 0 |
| latest print Q1 2008 (2008-04-11 to 2008-07-03) | 13 | -40.0% | -43.1% to -36.5% | 0 | 0 | -49.4% | 0 |
| latest print Q2 2008 (2008-07-11 to 2008-10-03) | 13 | -39.7% | -43.6% to -18.4% | 0 | 0 | -42.5% | 0 |
| latest print Q3 2008 (2008-10-10 to 2008-12-26) | 12 | +1.0% | -14.6% to +24.4% | 0 | 0 | -4.7% | 0 |

3 years: none of 52 cleared the hurdle or beat SPY; range -42.9% to +24.7%. 1-year total returns: -74.2% to +17.0%. 2-year return less SPY: -51.4 to -22.7 points. Deepest fall inside the two years: -82.7% to -61.0%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +42.5% | -1.5% to +201.3% | 29 | 31 | +31.0% | 33 |
| FY08E $2.02 (2009-01-02 to 2009-01-16) | 3 | +21.9% | +13.4% to +42.5% | 1 | 0 | +3.6% | 1 |
| FY09E $1.78 (2009-01-23 to 2009-12-31) | 50 | +45.6% | -1.5% to +201.3% | 28 | 31 | +31.8% | 32 |
| latest print Q3 2008 (2009-01-02 to 2009-01-16) | 3 | +21.9% | +13.4% to +42.5% | 1 | 0 | +3.6% | 1 |
| latest print Q4 2008 (2009-01-23 to 2009-04-09) | 12 | +95.8% | +73.0% to +201.3% | 12 | 12 | +60.8% | 12 |
| latest print Q1 2009 (2009-04-17 to 2009-07-10) | 13 | +61.0% | +42.3% to +85.0% | 13 | 12 | +37.6% | 13 |
| latest print Q2 2009 (2009-07-17 to 2009-10-09) | 13 | +17.1% | -1.0% to +66.2% | 3 | 4 | +28.4% | 4 |
| latest print Q3 2009 (2009-10-16 to 2009-12-31) | 12 | +13.4% | -1.5% to +28.0% | 0 | 3 | +16.8% | 3 |

3 years: 35 of 53 cleared the hurdle, 47 beat SPY; range +14.8% to +182.7%. 1-year total returns: -7.8% to +137.3%. 2-year return less SPY: -26.6 to +102.6 points. Deepest fall inside the two years: -61.0% to -28.8%.

Two-year price nearest to: BEAR on 103 dates, BASE on 2 (both years).

## What the labels suggest (hypotheses only)

- **The model said CHEAP and BUY 105 times and the call held 33 times: 0 of 52 in 2008, 33 of 53 in 2009.** A label that never changes cannot rank anything, so what follows is about the numbers under it.
- **Before the crash the call failed completely.** On the 38 dates to 2008-09-19 the two-year return was -52% to -34%, about 30 points behind SPY. The stock was not cheap against what it would earn: the guide of $2.20-2.30
  became $1.78, then about $1.
- **Full agreement was no protection.** All eight robustness variants said CHEAP on every date, and no reading of a guide, dividend or vintage changed that (README). They move one input at a time and share the same earnings figure and the same ten-year multiple.
- **The multiple's own history misled.** A median of 21-22x came from 1998-2001. The two-year price landed nearest to BEAR on 103 of 105 dates.
- **The distance to the EPP floor separated good dates from bad ones.** At 60% or more under the floor (17 dates, from 2008-11-21) 16 cleared the hurdle, median +92%. From 45% to 60% under it 13 of 47 did, median +15%.
  Less than 45% under it none of 41 did, and all 41 lost money. The rank correlation with the two-year return is -0.95, and -0.70 on the return less SPY. Price alone gives -0.97 and -0.85, so the gap adds nothing to price here.
- **The signals did not time it.** The proxy composite ran against the return (-0.66; -0.79 against SPY): it was highest early in 2008 (2.75) and low through the recovery (1.35, then 1.15 from July 2009).
- **What worked was January to July 2009:** all 26 dates from 2009-01-23 to 07-17 cleared the hurdle and 25 beat SPY, median +74%. By then the capital had been raised and the funding guaranteed; the buyer still sat through falls
  of 29-51%.
- **From August 2009 the call was a coin toss at best:** 2 of 24 dates cleared the hurdle and 6 beat SPY. These are mostly the dates that turn RICH on the last four quarters' EPS or on a three-year window (README).

**What could be used from this, once tested elsewhere:** when a company earns a large part of its profit from lending, do not act on CHEAP while its own guide is being cut or withdrawn; wait until the funding question is
settled. Treat a BUY that rests on a multiple from another era, or on last year's EPS when the last four quarters are far below it, as unproven. Size a deep-value entry for a further fall of a third to a half.

**Limits.** One company, one crash and one recovery. Weekly dates share almost all of their two-year windows, so the 105 rows are a handful of independent observations.
