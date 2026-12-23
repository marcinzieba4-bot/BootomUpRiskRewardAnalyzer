# CVX retrospective findings (hindsight)

Patterns seen in `outcome.json` for the CVX weekly dates: 105 from 2008-01-04 to 2009-12-31, Chevron Corporation (NYSE: CVX). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time build,
validation outputs, README section and firewall result were committed and pushed (0ed19a87e5, a4d0fbfb33, 64e45bb9fc), on 2026-12-23. The one-line 2026
profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today CYCLICAL, risk 2, as in the models) was first seen
there. Every date has its 6-month, 1-, 2- and 3-year horizons (the latest ends 2012-12-31). Dividends are in the total returns. The 15%/yr
hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). Tables from
`retro/generators/cvx/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2008-01-04 to 2008-01-04) | 1 | -9.7% | -9.7% to -9.7% | 0 | 1 | -24.8% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-11 to 2008-01-25) | 3 | -2.5% | -5.1% to +1.2% | 0 | 3 | -15.6% | 3 |
| class CHEAP, legacy tier BUY (2008-02-01 to 2008-12-26) | 48 | -4.5% | -26.3% to +54.5% | 5 | 27 | -13.8% | 30 |
| FY07E $7.8 (2008-01-04 to 2008-01-25) | 4 | -2.5% | -9.7% to +1.2% | 0 | 4 | -15.6% | 4 |
| FY08E $8.77 (2008-02-01 to 2008-12-26) | 48 | -4.5% | -26.3% to +54.5% | 5 | 27 | -13.8% | 30 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | -2.5% | -9.7% to +1.2% | 0 | 4 | -15.6% | 4 |
| latest print Q4 2007 (2008-02-01 to 2008-04-25) | 13 | -6.7% | -10.5% to -3.5% | 0 | 12 | -16.5% | 12 |
| latest print Q1 2008 (2008-05-02 to 2008-07-25) | 13 | -17.8% | -26.3% to -4.5% | 0 | 4 | -24.9% | 4 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | -0.4% | -8.6% to +54.5% | 3 | 11 | -10.9% | 12 |
| latest print Q3 2008 (2008-10-31 to 2008-12-26) | 9 | +23.1% | +10.8% to +36.7% | 2 | 0 | +4.7% | 2 |

3-year, all 52 dates: 8 of 52 cleared, 48 beat SPY; range +6.7% to +84.4%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +48.0% | +25.6% to +87.6% | 51 | 39 | +29.2% | 52 |
| FY08E $8.77 (2009-01-02 to 2009-01-23) | 4 | +37.1% | +26.4% to +40.2% | 3 | 0 | +9.6% | 3 |
| FY09E $11.7 (2009-01-30 to 2009-12-31) | 49 | +48.6% | +25.6% to +87.6% | 48 | 39 | +30.4% | 49 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +37.1% | +26.4% to +40.2% | 3 | 0 | +9.6% | 3 |
| latest print Q4 2008 (2009-01-30 to 2009-04-24) | 13 | +66.4% | +37.0% to +87.6% | 13 | 3 | +24.0% | 13 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +63.4% | +45.0% to +81.7% | 13 | 13 | +32.3% | 13 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +45.1% | +35.6% to +57.9% | 13 | 13 | +35.1% | 13 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +44.8% | +25.6% to +50.8% | 9 | 10 | +28.7% | 10 |

3-year, all 53 dates: 45 of 53 cleared, 41 beat SPY; range +44.3% to +101.8%

## What stands out

- **One class, two results.** All but one of the 105 dates are CHEAP, so the class says nothing about when to buy. The 52 dates of 2008 cleared the
  hurdle 5 times in two years (median about -5%), the 53 of 2009 cleared it 51 times (median +48.0%).
- **Peak earnings.** The weakest group is the Q1 2008 print (2008-05-02 to 2008-07-25: median -17.8%, none cleared), when BASE carried +36.7%/yr of
  oil-price growth. The strongest is the Q4 2008 print (median +66.4%, all 13 cleared), when BASE was about -26%/yr. In this range BASE was
  highest just before the worst returns and negative before the best ones.
- **Beating SPY and clearing the hurdle part ways.** From 2008-10-31 to 2009-01-23 no date beat SPY, though 5 of 13 cleared the hurdle; from 2009-05-01
  every date beat SPY. On 25 dates of 2008 the stock lost money and still beat
  SPY, so the call held.
- **Three years helped 2008.** 48 of its 52 dates beat SPY over three years, but only 8 cleared the hurdle.

Hypotheses for other tickers and periods, not for this archive: for a commodity producer, a CHEAP built on the last full year's EPS near a price
peak needs a check on where that year stands in the cycle; and BASE from reported revenue growth may work as a contrary sign at extremes. The dates
overlap heavily (weekly starts, two-year horizons), so 105 dates are about one oil-price cycle, not 105 tests.
