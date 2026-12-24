# BA retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 BA weekly dates from 2008-01-04 to 2009-12-31 (The Boeing Company, NYSE: BA). They are **labels and hypotheses**: never feed them back into the
method or the fact sheet, and never into another ticker's. The batch was scored on 2026-12-24, only after its point-in-time build, validation outputs, README section and firewall result were
committed and pushed (4ea69560b, cc4b5dad4). The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today TURNAROUND, risk 2; then CYCLICAL, risk
2) was first seen there. Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear
the hurdle or beat the benchmark (SPY), RICH should miss the hurdle and lag SPY. The tables come from `retro/generators/ba/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +1.4% | -30.7% to +76.8% | 12 | 42 | -13.8% | 42 |
| FY07E $5.1 (2008-01-04 to 2008-01-25) | 4 | -20.3% | -30.7% to -18.2% | 0 | 0 | -41.6% | 0 |
| FY08E $5.78 (2008-01-31 to 2008-12-26) | 48 | +3.6% | -26.1% to +76.8% | 12 | 42 | -10.3% | 42 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | -20.3% | -30.7% to -18.2% | 0 | 0 | -41.6% | 0 |
| latest print Q4 2007 (2008-01-31 to 2008-04-18) | 12 | -5.8% | -26.1% to +3.3% | 0 | 7 | -35.0% | 7 |
| latest print Q1 2008 (2008-04-24 to 2008-07-18) | 13 | -8.5% | -18.4% to +7.7% | 0 | 12 | -24.8% | 12 |
| latest print Q2 2008 (2008-07-24 to 2008-10-17) | 13 | +10.9% | +1.4% to +73.6% | 2 | 13 | -2.4% | 13 |
| latest print Q3 2008 (2008-10-23 to 2008-12-26) | 10 | +65.8% | +41.1% to +76.8% | 10 | 10 | +59.5% | 10 |

Three years: 9 of 52 cleared, 31 beat SPY; range -16.2% to +94.9%. One-year returns: -60.1% to +46.1%. Two-year return less SPY: -14.4 to +36.8 points. Deepest fall inside the two years: -66.3% to -36.6%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-10-16) | 42 | +78.8% | +22.0% to +149.7% | 35 | 42 | +58.7% | 42 |
| class RICH, legacy tier AVOID (2009-10-22 to 2009-12-31) | 11 | +38.4% | +26.1% to +49.6% | 10 | 11 | +31.8% | 0 |
| FY08E $5.78 (2009-01-02 to 2009-01-23) | 4 | +72.9% | +51.6% to +78.8% | 4 | 4 | +56.4% | 4 |
| FY09E $5.2 (2009-01-29 to 2009-04-17) | 12 | +105.3% | +73.2% to +149.7% | 12 | 12 | +80.5% | 12 |
| FY09E $4.85 (2009-04-23 to 2009-10-16) | 26 | +60.0% | +22.0% to +107.8% | 19 | 26 | +52.2% | 26 |
| FY09E $1.45 (2009-10-22 to 2009-12-31) | 11 | +38.4% | +26.1% to +49.6% | 10 | 11 | +31.8% | 0 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +72.9% | +51.6% to +78.8% | 4 | 4 | +56.4% | 4 |
| latest print Q4 2008 (2009-01-29 to 2009-04-17) | 12 | +105.3% | +73.2% to +149.7% | 12 | 12 | +80.5% | 12 |
| latest print Q1 2009 (2009-04-23 to 2009-07-17) | 13 | +80.5% | +47.8% to +107.8% | 13 | 13 | +59.4% | 13 |
| latest print Q2 2009 (2009-07-23 to 2009-10-16) | 13 | +29.6% | +22.0% to +81.2% | 6 | 13 | +36.7% | 13 |
| latest print Q3 2009 (2009-10-22 to 2009-12-31) | 11 | +38.4% | +26.1% to +49.6% | 10 | 11 | +31.8% | 0 |

Three years: 37 of 53 cleared, 49 beat SPY; range +38.0% to +157.9%. One-year returns: +18.4% to +131.3%. Two-year return less SPY: +5.9 to +55.6 points. Deepest fall inside the two years: -36.6% to -20.5%.

## What the labels suggest (hypotheses only)

- **CHEAP held on 84 of 94 dates, but cleared the hurdle on only 47.** Of the 37 that held without clearing it, most of those before October 2008 lost less than SPY or gained a little. It failed on 10 dates, all between
  2008-01-04 and 2008-05-09.
- **RICH was wrong on all 11 dates.** From 2009-10-22 the stock returned +26% to +50% in two years, beat SPY on every date and cleared the hurdle on 10. The class came from the 787 and 747 charges inside the guided
  $1.45, not from the price: on the guide before the charges the same dates are CHEAP. This is the one call in the README's list that decides any outcome here.
- **The distance to the panic floor ordered the CHEAP dates.** At 30% or more under it all 38 dates cleared the hurdle (median +79%); from 15% to 30% under it 9 of 24; closer than that 0 of 32, with 10 misses, all above the floor.
  The rank correlation of the gap with the two-year return is -0.92 over the CHEAP dates. The price alone gives -0.97, so this is mostly one crash seen twice.
- **The signals pointed the wrong way.** The rank correlation of the proxy composite with the two-year return is -0.91: it was highest (2.85) with a record backlog in early 2008 and lowest (1.55) after the strike quarter, when returns were best.
- **The guide kept through the strike did no harm** (no class rests on it). It was $5.775 against $3.65 reported, and the price had already fallen further.

**What could be used from this, once tested elsewhere.**

- When a RICH class appears within a week because one-off charges enter the guided EPS, check the multiple on the guide before them before acting on it. It is a reason to look twice, not a reversal rule.
- Treat a CHEAP near the floor as a weaker call than one far under it: here size would have followed the gap, not the class.
- Don't add on strong backlog alone while the price is near its high.

These are observations on one stock through one crash, with overlapping two-year windows (effectively two or three independent observations). They are not evidence for a rule.
