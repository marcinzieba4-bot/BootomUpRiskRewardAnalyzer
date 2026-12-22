# GILD retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 GILD weekly dates from 2008-01-04 to 2009-12-31. They are **labels and hypotheses**: never
feed them back into the method or the fact sheet. The batch was scored only after its point-in-time build, validation outputs, README
section and firewall result were committed and pushed (0008e5fc91), on 2026-12-22. The one-line 2026 profile that `retro_tool outcome`
copies into each `outcome.json` (`profile_drift`: today DURABLE, risk 2) was first seen there. Every date has its 6-month, 1-, 2- and
3-year horizons; the latest ends in December 2012, before the 2013 split. Gilead paid no dividend. The 15%/yr hurdle is +32.2% over two
years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). Tables from
`retro/generators/gild/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -19.4% | -39.9% to +11.6% | 0 | 12 | -11.5% | 12 |
| FY07E $1.26 (2008-01-04 to 2008-01-18) | 3 | -5.7% | -7.8% to -1.4% | 0 | 3 | -0.5% | 3 |
| FY08E $1.68 (2008-01-25 to 2008-12-26) | 49 | -21.8% | -39.9% to +11.6% | 0 | 9 | -12.2% | 9 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | -5.7% | -7.8% to -1.4% | 0 | 3 | -0.5% | 3 |
| latest print Q4 2007 (2008-01-25 to 2008-04-11) | 12 | +0.6% | -12.8% to +11.6% | 0 | 9 | -3.6% | 9 |
| latest print Q1 2008 (2008-04-18 to 2008-07-11) | 13 | -31.2% | -36.6% to -11.7% | 0 | 0 | -15.1% | 0 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | -35.5% | -39.9% to -3.0% | 0 | 0 | -14.9% | 0 |
| latest print Q3 2008 (2008-10-17 to 2008-12-26) | 11 | -16.5% | -27.5% to -8.2% | 0 | 0 | -11.5% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -35.1% to +8.5%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | -13.2% | -30.5% to +0.6% | 0 | 0 | -15.4% | 0 |
| FY08E $1.68 (2009-01-02 to 2009-01-23) | 4 | -20.8% | -30.5% to -20.8% | 0 | 0 | -19.3% | 0 |
| FY09E $2.1 (2009-01-29 to 2009-12-31) | 49 | -12.9% | -26.0% to +0.6% | 0 | 0 | -15.1% | 0 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | -20.8% | -30.5% to -20.8% | 0 | 0 | -19.3% | 0 |
| latest print Q4 2008 (2009-01-29 to 2009-04-17) | 12 | -10.1% | -26.0% to -5.2% | 0 | 0 | -16.9% | 0 |
| latest print Q1 2009 (2009-04-23 to 2009-07-17) | 13 | -8.6% | -16.4% to -3.2% | 0 | 0 | -16.1% | 0 |
| latest print Q2 2009 (2009-07-23 to 2009-10-16) | 13 | -14.4% | -19.3% to -10.6% | 0 | 0 | -15.0% | 0 |
| latest print Q3 2009 (2009-10-22 to 2009-12-31) | 11 | -12.7% | -16.0% to +0.6% | 0 | 0 | -14.3% | 0 |
3y (53 dates with one): 10 of 53 cleared, 16 beat SPY; range -21.6% to +77.1%

## What the series shows

- **The CHEAP call failed.** The models said CHEAP and BUY on all 105 dates. No date cleared the hurdle over two years, and only 12
  "held", all in January to March 2008 and all by beating SPY through the crash. The two-year return ran from -39.9% to +11.6%.
- **Every date landed in the BEAR band.** Earnings kept growing (GAAP $2.82 in FY2009, Q4 2009 release) while the price went nowhere, so
  the multiple did the damage: the median of 2002-2009 that the scenarios return to was a growth-phase multiple.
- **2009 lagged a rebounding market by 22 to 106 points** over two years. The stock had held up in 2008 and had no crash to recover from.
- **Three years helped only the late dates.** 10 of the 53 dates of 2009, all from 2009-10-02 on, cleared the three-year hurdle; none of 2008's did.
- **A single class says nothing about timing.** With one class and one tier throughout, this series cannot test the ranking of dates.

## Hypotheses to test on other tickers or periods (not rules)

- A CHEAP reading that rests on a hyper-growth history (here an EPS CAGR of 64-85% as BULL) may carry little information; Ratio B near zero for
  two years was a sign of a stretched BULL case, not of safety.
- A median multiple taken from a company's fast-growth years may overstate the multiple it keeps once growth slows.
- The variants that moved the 2008 dates to FAIR or RICH (GAAP throughout, a later history start, no growth carried forward) would have
  been nearer the outcome in 2008, but none of them changed the 2009 calls. Choosing among them now would be tuning on the result.

One stock over two years, with overlapping two-year windows: these dates are close to one or two independent observations, not 105.
