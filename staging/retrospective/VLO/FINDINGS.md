# VLO retrospective findings (hindsight)

Patterns seen in `outcome.json` for the VLO weekly dates: 105 from 2008-01-04 to 2009-12-31, Valero Energy Corporation (NYSE: VLO). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time build,
validation outputs, README section and firewall result were committed and pushed (698df5860), on 2026-12-23. The one-line 2026 profile that
`retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today CYCLICAL, risk 2, as in the models) was first seen there. Every date
has its 6-month, 1-, 2- and 3-year horizons (the latest ends 2012-12-31). Dividends are in the total returns. The 15%/yr hurdle is +32.2% over
two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). Tables from
`retro/generators/vlo/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2008-01-04 to 2008-01-04) | 1 | -70.3% | -70.3% to -70.3% | 0 | 0 | -70.1% | 0 |
| class CHEAP, legacy tier BUY (2008-01-11 to 2008-12-26) | 51 | -51.1% | -68.5% to +29.0% | 0 | 0 | -50.3% | 0 |
| FY07E $8.3 (2008-01-04 to 2008-01-25) | 4 | -64.2% | -70.3% to -63.1% | 0 | 0 | -65.4% | 0 |
| FY08E $7.79 (2008-01-30 to 2008-12-26) | 48 | -50.2% | -68.5% to +29.0% | 0 | 0 | -47.5% | 0 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | -64.2% | -70.3% to -63.1% | 0 | 0 | -65.4% | 0 |
| latest print Q4 2007 (2008-01-30 to 2008-04-25) | 13 | -60.6% | -68.5% to -55.7% | 0 | 0 | -64.5% | 0 |
| latest print Q1 2008 (2008-04-30 to 2008-07-25) | 13 | -55.3% | -61.3% to -42.1% | 0 | 0 | -58.3% | 0 |
| latest print Q2 2008 (2008-07-30 to 2008-10-24) | 13 | -47.7% | -51.1% to +16.2% | 0 | 0 | -46.2% | 0 |
| latest print Q3 2008 (2008-10-29 to 2008-12-26) | 9 | +11.0% | -3.7% to +29.0% | 0 | 0 | -4.3% | 0 |

3-year, all 52 dates: 2 of 52 cleared, 2 beat SPY; range -61.7% to +59.3%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +30.0% | -2.5% to +80.8% | 24 | 22 | +23.2% | 32 |
| FY08E $7.79 (2009-01-02 to 2009-01-23) | 4 | +2.9% | +1.4% to +7.3% | 0 | 0 | -21.4% | 0 |
| FY09E $5.42 (2009-01-28 to 2009-12-31) | 49 | +31.4% | -2.5% to +80.8% | 24 | 22 | +23.8% | 32 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +2.9% | +1.4% to +7.3% | 0 | 0 | -21.4% | 0 |
| latest print Q4 2008 (2009-01-28 to 2009-04-24) | 13 | +51.0% | +2.8% to +80.8% | 9 | 0 | +2.3% | 9 |
| latest print Q1 2009 (2009-04-29 to 2009-07-24) | 13 | +44.3% | +18.0% to +72.0% | 9 | 8 | +26.0% | 9 |
| latest print Q2 2009 (2009-07-29 to 2009-10-23) | 13 | +15.1% | -2.5% to +45.3% | 1 | 4 | +25.4% | 4 |
| latest print Q3 2009 (2009-10-28 to 2009-12-31) | 10 | +35.5% | +25.9% to +51.2% | 5 | 10 | +47.6% | 10 |

3-year, all 53 dates: 28 of 53 cleared, 23 beat SPY; range -13.7% to +112.0%

## What stands out

- **The CHEAP label failed through 2008.** None of its 51 CHEAP dates cleared the hurdle or beat SPY over two years (median -51.1%), although Ratio B
  said BUY on every one and all eight robustness variants agreed. A unanimous robustness block was no protection.
- **Peak earnings again.** The $8.30 and $7.79 behind those calls were the two best years of the history, and the quarter's throughput margin per barrel was already
  falling (-14% to -40% on the year in the prints of Q4 2007 to Q2 2008) while BASE, on reported revenue, carried about +40% a year.
- **The floor did not hold.** On the 35 dates at or below the EPP floor the median two-year return was -42.1% and 2 cleared the hurdle; on the 70 above it,
  +18.4% and 22. A floor multiplied by peak earnings is not a floor.
- **2009 was better, not good.** 24 of 53 dates cleared the hurdle, 9 of 13 on the Q4 2008 print; none of those 13 beat SPY. Buying from June 2009 beat SPY on
  22 of 31 dates.
- **The class did not separate the two years.** 104 of 105 dates read CHEAP: the scenarios are set by 1999's near-zero year (README, "Seen in the build").

Hypotheses for other tickers and periods, not for this archive: for a refiner, a CHEAP on last year's EPS needs the direction of the margin per barrel beside it;
revenue growth is a poor BASE where revenue follows the crude price; and a near-zero year inside the EPS history makes the scenario ratios
uninformative. The dates overlap heavily (weekly starts, two-year horizons), so 105 dates are about one refining cycle, not 105 tests.
