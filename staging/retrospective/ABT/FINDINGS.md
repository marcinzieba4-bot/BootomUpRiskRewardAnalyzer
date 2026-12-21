# ABT retrospective findings (hindsight)

Patterns seen in `outcome.json` for the ABT weekly dates: 105 from 2008-01-04 to 2009-12-31, all Abbott Laboratories (NYSE: ABT).
They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (a0cb273fe2, c91e9263ee, 9a532a14f7,
d309238e1e), on 2026-12-21. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today
DURABLE, risk 1, "Abbott: diversified devices/diagnostics/nutrition") was first seen there, after every model had been built, validated
and committed. Every date has its 6-month, 1-, 2- and 3-year horizons; the latest 3-year horizon (2012-12-31) precedes the 2013 AbbVie
separation, so no horizon crosses Yahoo's 2013 factor. Dividends are in the total returns. The 15%/yr hurdle is +32.2% over two years.
"Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should miss the hurdle and lag it.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 50 | -2.0% | -12.6% to +12.5% | 0 | 32 | -8.0% | 32 |
| class FAIR, legacy tier ACCUMULATE (2008-01-11 to 2008-01-11) | 1 | -4.2% | -4.2% to -4.2% | 0 | 1 | -19.8% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-18 to 2008-01-18) | 1 | -1.5% | -1.5% to -1.5% | 0 | 1 | -18.2% | 1 |
| FY07E $2.39 (2008-01-04 to 2008-01-18) | 3 | -1.5% | -4.2% to +2.9% | 0 | 3 | -18.2% | 3 |
| FY08E $3.15 (2008-01-24 to 2008-07-11) | 25 | +0.9% | -10.1% to +12.4% | 0 | 24 | -8.0% | 24 |
| FY08E $3.18 (2008-07-17 to 2008-10-10) | 13 | -7.4% | -12.6% to +12.5% | 0 | 7 | -12.2% | 7 |
| FY08E $3.24 (2008-10-16 to 2008-12-26) | 11 | -1.6% | -5.8% to +2.8% | 0 | 0 | -3.2% | 0 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | -1.5% | -4.2% to +2.9% | 0 | 3 | -18.2% | 3 |
| latest print Q4 2007 (2008-01-24 to 2008-04-11) | 12 | +4.9% | -2.0% to +12.4% | 0 | 12 | -10.1% | 12 |
| latest print Q1 2008 (2008-04-17 to 2008-07-11) | 13 | -5.6% | -10.1% to +8.7% | 0 | 12 | -6.9% | 12 |
| latest print Q2 2008 (2008-07-17 to 2008-10-10) | 13 | -7.4% | -12.6% to +12.5% | 0 | 7 | -12.2% | 7 |
| latest print Q3 2008 (2008-10-16 to 2008-12-26) | 11 | -1.6% | -5.8% to +2.8% | 0 | 0 | -3.2% | 0 |
3y (52 dates with one): 0 of 52 cleared, 12 beat SPY; range -13.7% to +17.1%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +14.3% | -13.4% to +33.6% | 1 | 4 | +5.3% | 5 |
| FY08E $3.24 (2009-01-02 to 2009-01-09) | 2 | +0.9% | -4.4% to +0.9% | 0 | 0 | -1.1% | 0 |
| FY08E $3.05 (2009-01-16 to 2009-01-16) | 1 | +0.7% | +0.7% to +0.7% | 0 | 0 | +1.1% | 0 |
| FY09E $3.67 (2009-01-22 to 2009-12-31) | 50 | +15.2% | -13.4% to +33.6% | 1 | 4 | +5.5% | 5 |
| latest print Q3 2008 (2009-01-02 to 2009-01-16) | 3 | +0.7% | -4.4% to +0.9% | 0 | 0 | -1.1% | 0 |
| latest print Q4 2008 (2009-01-22 to 2009-04-09) | 12 | +7.8% | -13.4% to +22.3% | 0 | 0 | +4.7% | 0 |
| latest print Q1 2009 (2009-04-16 to 2009-07-10) | 13 | +24.5% | +15.8% to +33.6% | 1 | 0 | +9.7% | 1 |
| latest print Q2 2009 (2009-07-16 to 2009-10-09) | 13 | +19.6% | +9.7% to +25.9% | 0 | 4 | +9.7% | 4 |
| latest print Q3 2009 (2009-10-15 to 2009-12-31) | 12 | +9.8% | +2.9% to +14.3% | 0 | 0 | -5.3% | 0 |
3y (53 dates with one): 18 of 53 cleared, 18 beat SPY; range +6.2% to +63.2%

## What the labels suggest (hypotheses only)

- **Every date was CHEAP but one (FAIR, 2008-01-11), and only one cleared the hurdle.** The 105 dates returned -13.4% to +33.6% over
  two years; only 2009-05-01's +33.6% cleared the 15%/yr hurdle. The call held on 39 dates, every one by beating SPY rather than by
  clearing the hurdle: 34 of 2008's 52 (to 2008-10-10, as SPY fell through the crisis while ABT, a low-beta stock (its 1-year beta 0.34-0.67 on these dates), held its price),
  5 of 2009's 53 (SPY's 2009-2011 rally outran ABT's +10% to +34%).
- **Every date's two-year price landed at the BEAR scenario** (`scenario_landing_2y` BEAR on all 105): the stock's own multiple fell
  further while the dividends and modest price changes made the total returns. The CHEAP class rested on the 2007-2009 window the
  2006 reading leaves (2007's days at 21-26x FY07's $2.31 against 2008-2009's 11-19x the current-year guide); the window's own decline
  continued after AS_OF. That is a hypothesis about a short window anchored on one re-rated year, never a rule to fold back.
- **The 2009 CHEAP dates at 11-13x missed the hurdle by a wide margin less often than 2008's** (median +14.3% against -2.0%), but beat
  SPY on only 4 of 53, while 18 of 53 cleared the 3-year hurdle (+52.1%) against none of 2008's 52.
- The sensitivities measured before any outcome (the 2006 reading, the specified-items basis, BASE on reported growth, the Hospira
  distribution) moved at most 3 classes, all in January 2008; the signals at BEAR moved 10 (to RICH, 2008-01-04 to 2008-10-03), dates
  whose two-year returns were -12.6% to +12.5%.
