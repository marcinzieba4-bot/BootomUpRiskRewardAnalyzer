# MRK retrospective findings (hindsight)

Patterns seen in `outcome.json` for the MRK weekly dates: 105 from 2008-01-04 to 2009-12-31, Merck & Co., Inc. (NYSE: MRK; from
2009-11-05 the successor registrant's shares, one for one). They are **labels and hypotheses**: never feed them back into the method or
the fact sheet. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were
committed and pushed (e7bade00e6, 89eb6f803d), on 2026-12-22. The one-line 2026 profile that `retro_tool outcome` copies into each
`outcome.json` (`profile_drift`: today DURABLE, risk 3) was first seen there, after every model had been built, validated and committed.
Every date has its 6-month, 1-, 2- and 3-year horizons (the latest ends 2012-12-31, before Yahoo's 2021 factor). Dividends are in the
total returns. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the
benchmark (SPY), RICH should miss the hurdle and lag it. Tables from `retro/generators/mrk/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-01-18) | 3 | -29.6% | -32.5% to -20.3% | 0 | 0 | -47.9% | 3 |
| class FAIR, legacy tier WATCHLIST (2008-01-25 to 2008-08-29) | 4 | +5.8% | -12.5% to +6.6% | 0 | 4 | -2.5% | 1 |
| class CHEAP, legacy tier BUY (2008-01-31 to 2008-12-26) | 41 | +3.4% | -15.9% to +57.3% | 11 | 34 | -7.8% | 40 |
| class CHEAP, legacy tier ACCUMULATE (2008-08-01 to 2008-08-01) | 1 | +12.7% | +12.7% to +12.7% | 0 | 1 | +5.1% | 1 |
| class FAIR, legacy tier ACCUMULATE (2008-08-22 to 2008-09-12) | 3 | +11.5% | +6.3% to +16.2% | 0 | 3 | +3.0% | 0 |
| FY07E $2.03 (2008-01-04 to 2008-01-25) | 4 | -20.3% | -32.5% to -12.5% | 0 | 1 | -43.9% | 4 |
| FY08E $3.9 (2008-01-31 to 2008-04-18) | 12 | -5.2% | -15.9% to +1.9% | 0 | 11 | -26.7% | 11 |
| FY08E $3.92 (2008-04-22 to 2008-07-18) | 13 | -3.3% | -10.2% to +10.2% | 0 | 13 | -10.5% | 13 |
| FY08E $2.03 (2008-07-23 to 2008-10-17) | 13 | +16.2% | +5.2% to +52.3% | 2 | 13 | +5.1% | 7 |
| FY08E $3.5 (2008-10-23 to 2008-12-26) | 10 | +39.1% | +27.1% to +57.3% | 9 | 4 | +32.4% | 10 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | -20.3% | -32.5% to -12.5% | 0 | 1 | -43.9% | 4 |
| latest print Q4 2007 (2008-01-31 to 2008-04-18) | 12 | -5.2% | -15.9% to +1.9% | 0 | 11 | -26.7% | 11 |
| latest print Q1 2008 (2008-04-22 to 2008-07-18) | 13 | -3.3% | -10.2% to +10.2% | 0 | 13 | -10.5% | 13 |
| latest print Q2 2008 (2008-07-23 to 2008-10-17) | 13 | +16.2% | +5.2% to +52.3% | 2 | 13 | +5.1% | 7 |
| latest print Q3 2008 (2008-10-23 to 2008-12-26) | 10 | +39.1% | +27.1% to +57.3% | 9 | 4 | +32.4% | 10 |
3y (52 dates with one): 1 of 52 cleared, 20 beat SPY; range -31.4% to +58.6%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-10-30) | 8 | +32.2% | +23.3% to +57.1% | 4 | 0 | +27.2% | 4 |
| class RICH, legacy tier AVOID (2009-02-04 to 2009-12-31) | 27 | +11.6% | -0.2% to +48.1% | 6 | 0 | +9.1% | 21 |
| class RICH, legacy tier WATCHLIST (2009-02-20 to 2009-05-22) | 2 | +53.2% | +27.7% to +53.2% | 1 | 0 | +33.8% | 1 |
| class RICH, legacy tier ACCUMULATE (2009-03-13 to 2009-11-13) | 7 | +32.1% | +13.7% to +48.3% | 3 | 3 | +30.3% | 4 |
| class RICH, legacy tier BUY (2009-03-20 to 2009-05-15) | 8 | +57.5% | +30.8% to +61.4% | 7 | 3 | +37.1% | 1 |
| class FAIR, legacy tier BUY (2009-10-23 to 2009-10-23) | 1 | +12.2% | +12.2% to +12.2% | 0 | 0 | +5.6% | 1 |
| FY08E $3.5 (2009-01-02 to 2009-01-30) | 5 | +31.0% | +26.1% to +40.6% | 2 | 0 | +25.4% | 2 |
| FY09E $3.06 (2009-02-04 to 2009-04-17) | 11 | +32.1% | +20.2% to +57.1% | 5 | 0 | +31.5% | 8 |
| FY09E $2.96 (2009-04-22 to 2009-10-16) | 26 | +39.2% | +5.3% to +61.4% | 14 | 6 | +27.0% | 12 |
| FY09E $3.79 (2009-10-23 to 2009-10-30) | 2 | +23.3% | +12.2% to +23.3% | 0 | 0 | +10.5% | 1 |
| FY09E $3.64 (2009-11-06 to 2009-12-31) | 9 | +5.2% | -0.2% to +17.9% | 0 | 0 | -6.5% | 9 |
| latest print Q3 2008 (2009-01-02 to 2009-01-30) | 5 | +31.0% | +26.1% to +40.6% | 2 | 0 | +25.4% | 2 |
| latest print Q4 2008 (2009-02-04 to 2009-04-17) | 11 | +32.1% | +20.2% to +57.1% | 5 | 0 | +31.5% | 8 |
| latest print Q1 2009 (2009-04-22 to 2009-07-17) | 13 | +48.1% | +39.2% to +61.4% | 13 | 6 | +34.7% | 0 |
| latest print Q2 2009 (2009-07-22 to 2009-10-16) | 13 | +11.0% | +5.3% to +32.9% | 1 | 0 | +9.1% | 12 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +10.8% | -0.2% to +23.3% | 0 | 0 | -6.4% | 10 |
3y (53 dates with one): 38 of 53 cleared, 30 beat SPY; range +24.3% to +88.8%

## What the labels suggest (hypotheses only)

- **By class:** CHEAP 50 dates, median 2-year total return +12.7%, 15 cleared the hurdle, 35 beat SPY, call held on 45; RICH 47, median
  +20.2%, 17 cleared, 6 beat SPY, held on 30; FAIR 8, median +6.6%. Two-year landings: BEAR 40, BASE 32, BULL 18, XBULL 15.
- **January 2008 RICH (FY06's $2.03 standing for FY07E):** -20% to -33% over two years; the calls held.
- **2008 CHEAP:** the dates to 2008-07-18 (FY08E $3.90-3.92) returned -16% to +10% yet beat SPY on 24 of 25 (the crisis); the dates from
  the Q3 2008 print (FY08E $3.50) returned +27% to +57%, 9 of 10 clearing the hurdle.
- **2009 RICH rested on the short window:** with 2007 excluded, the window was 2008-2009 alone and its 8-10x median made 44 of 48 dates
  RICH; the 12 RICH dates of 2009-03-13 to 2009-05-29 returned +31% to +61% and 9 of them cleared the hurdle, while the dates from the Q2 2009 print returned +5% to +33%
  and lagged SPY. The sensitivities measured before any outcome showed the same dates CHEAP with 2007 kept (59 classes) or on the
  company's non-GAAP basis (55). That is a hypothesis about a window anchored on one crisis year, never a rule to fold back.
- **After the merger** (FY08's $3.64 standing, 9 dates, RICH): -0.2% to +17.9%, none cleared the hurdle; the calls held.
