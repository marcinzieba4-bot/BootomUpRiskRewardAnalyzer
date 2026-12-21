# JNJ retrospective findings (hindsight)

Patterns seen in `outcome.json` for the JNJ weekly dates: 105 from 2008-01-04 to 2009-12-31, all Johnson & Johnson (NYSE: JNJ). They
are **labels and hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's (the ABBV, DHR,
ABT, MRK and BSX batches built at the same time are separate). The batch was scored only after its point-in-time build, validation
outputs, README section and firewall result were committed and pushed (bb5feb65bb, 383377c542, 8453497c8b, c8f7a7bd06), on 2026-12-21.
The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today DURABLE, risk 1) was first
seen there, after every model had been built, validated and committed. Every date has its 6-month, 1-, 2- and 3-year horizons, with the
dividends paid in each. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat
the benchmark (SPY). The tables come from `retro/generators/jnj/findings_tables.py 2008,2009`.
## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-31) | 53 | +3.9% | -13.0% to +20.3% | 0 | 32 | -7.1% | 32 |
| FY07E $3.73 (2008-01-04 to 2008-01-18) | 3 | +3.0% | +0.1% to +3.9% | 0 | 3 | -12.5% | 3 |
| FY08E $3.63 (2008-01-23 to 2008-12-31) | 50 | +4.5% | -13.0% to +20.3% | 0 | 29 | -6.6% | 29 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | +3.0% | +0.1% to +3.9% | 0 | 3 | -12.5% | 3 |
| latest print Q4 2007 (2008-01-23 to 2008-04-11) | 12 | +6.2% | +4.2% to +10.3% | 0 | 12 | -7.1% | 12 |
| latest print Q1 2008 (2008-04-16 to 2008-07-11) | 13 | -1.6% | -6.8% to +4.7% | 0 | 13 | -6.6% | 13 |
| latest print Q2 2008 (2008-07-16 to 2008-10-10) | 13 | -9.4% | -13.0% to +20.3% | 0 | 4 | -11.6% | 4 |
| latest print Q3 2008 (2008-10-15 to 2008-12-31) | 12 | +13.2% | +10.3% to +15.4% | 0 | 0 | +5.8% | 0 |
3y (53 dates with one): 0 of 53 cleared, 25 beat SPY; range -6.1% to +26.4%

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-12-31) | 52 | +15.3% | +4.4% to +35.9% | 3 | 0 | +7.3% | 3 |
| FY08E $3.63 (2009-01-09 to 2009-01-16) | 2 | +15.9% | +12.9% to +15.9% | 0 | 0 | +8.1% | 0 |
| FY09E $4.57 (2009-01-21 to 2009-12-31) | 50 | +15.3% | +4.4% to +35.9% | 3 | 0 | +7.3% | 3 |
| latest print Q3 2008 (2009-01-09 to 2009-01-16) | 2 | +15.9% | +12.9% to +15.9% | 0 | 0 | +8.1% | 0 |
| latest print Q4 2008 (2009-01-21 to 2009-04-09) | 12 | +21.3% | +10.9% to +35.9% | 1 | 0 | +17.6% | 1 |
| latest print Q1 2009 (2009-04-15 to 2009-07-10) | 13 | +26.2% | +22.4% to +33.9% | 2 | 0 | +10.8% | 2 |
| latest print Q2 2009 (2009-07-15 to 2009-10-09) | 13 | +13.3% | +8.7% to +21.5% | 0 | 0 | +4.5% | 0 |
| latest print Q3 2009 (2009-10-14 to 2009-12-31) | 12 | +8.7% | +4.4% to +18.3% | 0 | 0 | +1.7% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +18.4% to +47.5%

## What the labels suggest (hypotheses only)

- **Every date was CHEAP and BUY; the call held on 35 of 105** (32 of 2008's 53, 3 of 2009's 52), almost always by beating SPY rather
  than by clearing the hurdle: no 2008 date and 3 of 2009's cleared +32.2% over two years. The two-year total return ran -13.0% to +20.3%
  from 2008 dates (median +3.9%) and +4.4% to +35.9% from 2009 dates (median +15.3%), with a maximum drawdown within the two years of
  -23% to -36% from 2008 dates and -14% to -21% from 2009 dates.
- **The class said cheap against a window that held 1998-2001's multiples.** The price was 15-20x the last full year's GAAP EPS in 2008
  and 10.5-16x in 2009, the 0th-35th percentile of a ten-year window whose median fell from 24.5x to 19.8x. The stock did not re-rate
  toward that median within two years: the m12-24 average price was below the entry price on most 2008 dates (median -7.1%) and only
  modestly above it from 2009 (median +7.3%). That is a hypothesis about long windows over a de-rating decade; the five-year window
  tested before any outcome moved 14 of these dates to RICH or FAIR. Never a rule to fold back.
- **The 2008 calls "held" by losing less than the market:** the 32 held 2008 dates (2008-01-04 to 2008-08-29) returned -13.0% to
  +10.3% over two years while SPY fell more; from September 2008 the market's later rebound outran JNJ, and none of the 12 dates after
  the Q3 2008 print held (+10% to +15% against SPY's larger rebound).
- **The 2009 calls missed against SPY on every date** (2y excess -1 to -63 points): JNJ, at 10.5-16x, rose +4% to +36% while the market
  rebounded from its March 2009 low. The three held (2009-03-06 at $47.97, 2009-04-24 and 2009-05-01 at $50.92 and $52.59: +32.8%
  to +35.9%) are the dates nearest the low.
- **Scenario landing: BEAR on all 105 dates.** The two-year price landed nearest the BEAR scenario (the 10th-percentile P/E on BEAR
  EPS) everywhere: the multiples stayed at the bottom of the decade's range while EPS grew, so the scenario prices above it (the
  decade's median and higher P/Es) did not arrive within two years.
- **The kind held:** DURABLE then (no 10-K called the business cyclical), DURABLE in today's profile, at a lower risk (1). Label only.
