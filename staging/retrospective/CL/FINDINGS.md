# CL retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 CL weekly dates from 2008-01-04 to 2009-12-31, all Colgate-Palmolive Company (NYSE: CL). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time build,
validation outputs, README section and firewall result were committed and pushed (499b83522, 33a134e06, 8ca9475a2), on 2026-12-23. Every date has
its 6-month, 1-, 2- and 3-year horizons. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle
or beat the benchmark (SPY). Tables: `retro/generators/cl/findings_tables.py`.

## What stands out

- **72 of 105 calls held, but the class says little here:** it is CHEAP and BUY on every date, so 72 of 105 is also what "always CHEAP" would score. It
  separates no good date from a bad one.
- **Cheap against its history was not cheap against the hurdle.** Only 18 dates earned 15% a year over two years; the median return was +21.9% (about 10% a
  year), and one date lost money (2008-09-12, -1.5%). Three years on, 33 of 105 cleared the hurdle.
- **The two ways a call can hold never overlapped much.** From January to September 2008 all 39 dates held by beating SPY (by 6 to 37 points) and none cleared the
  hurdle (-1.5% to +25.9%). Of the 18 that cleared it, 17 lagged SPY, by up to 53 points: a defensive stock bought at the market's low.
- **The distance to the EPP floor separates the absolute returns.** The 21 dates at least 10% below the floor (2008-10-10 to 2009-05-29) returned +22.0% to +45.2%,
  median +40.9%, and 17 cleared the hurdle. Of the other 84, one did. All 12 dates at least 16% below it cleared.

  | Price against the EPP floor | Dates | Median 2-yr return | Range | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|---|
  | 10% or more below | 21 | +40.9% | +22.0% to +45.2% | 17 | 1 |
  | up to 10% below | 22 | +28.6% | +21.9% to +34.4% | 1 | 6 |
  | up to 10% above | 27 | +21.4% | +10.9% to +28.5% | 0 | 20 |
  | 10% or more above | 35 | +10.6% | -1.5% to +17.7% | 0 | 28 |

- **The 33 misses** lie between 2008-10-03 and 2009-12-18. They returned +6.2% to +31.3%: gains, but under the hurdle and behind a rebounding SPY.
- **The volume signal did not warn or help:** volume scored BEAR from the Q3 2008 print to the end, over the best and the weakest entries alike.

**A testable use for the live model** (a hypothesis from one ticker and one recession; the two-year windows overlap, so these are far fewer than 105
independent observations, and the 10% line was drawn after seeing the outcomes): for a stable compounder, read CHEAP as a relative, defensive call unless the
price is also well below the EPP floor. Test it on other tickers and periods before relying on it.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +13.8% | -1.5% to +44.1% | 2 | 41 | +6.7% | 42 |
| FY07E $3.00 (FY06's, guided in words) (2008-01-04 to 2008-01-25) | 4 | +9.3% | +6.3% to +13.7% | 0 | 4 | -7.9% | 4 |
| FY08E $3.38 (FY07's, guided in words) (2008-02-01 to 2008-12-26) | 48 | +14.7% | -1.5% to +44.1% | 2 | 37 | +7.2% | 38 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | +9.3% | +6.3% to +13.7% | 0 | 4 | -7.9% | 4 |
| latest print Q4 2007 (2008-02-01 to 2008-04-25) | 13 | +13.0% | +10.2% to +16.9% | 0 | 13 | -3.7% | 13 |
| latest print Q1 2008 (2008-05-01 to 2008-07-25) | 13 | +19.0% | +9.7% to +25.9% | 0 | 13 | +9.4% | 13 |
| latest print Q2 2008 (2008-07-30 to 2008-10-24) | 13 | +6.2% | -1.5% to +44.1% | 1 | 10 | +6.2% | 10 |
| latest print Q3 2008 (2008-10-31 to 2008-12-26) | 9 | +29.4% | +23.8% to +38.4% | 1 | 1 | +28.0% | 2 |

Three years: 7 of 52 cleared the hurdle, 49 beat SPY; +5.2% to +73.9%. One year: -23.9% to +44.6%. Two-year excess over SPY: -25.6 to +37.1 points.
Worst drawdown within two years: -32.4% to -20.6%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +26.4% | +8.8% to +45.2% | 16 | 14 | +12.0% | 30 |
| FY08E $3.38 (FY07's, guided in words) (2009-01-02 to 2009-01-23) | 4 | +29.1% | +21.4% to +34.4% | 1 | 0 | +25.6% | 1 |
| FY09E $3.87 (FY08's, guided in words) (2009-01-30 to 2009-12-31) | 49 | +24.7% | +8.8% to +45.2% | 15 | 14 | +11.1% | 29 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +29.1% | +21.4% to +34.4% | 1 | 0 | +25.6% | 1 |
| latest print Q4 2008 (2009-01-30 to 2009-04-24) | 13 | +40.9% | +22.0% to +45.2% | 10 | 0 | +32.2% | 10 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +29.8% | +22.2% to +43.9% | 5 | 0 | +12.1% | 5 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +23.8% | +20.1% to +30.4% | 0 | 12 | +8.1% | 12 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +14.7% | +8.8% to +21.5% | 0 | 2 | +2.7% | 2 |

Three years: 26 of 53 cleared the hurdle, 32 beat SPY; +34.2% to +77.6%. One year: -6.1% to +53.4%. Two-year excess over SPY: -53.5 to +10.5 points.
Worst drawdown within two years: -20.6% to -14.1%.

Landing after two years, by nearest scenario price: BASE 53, BEAR 52, never BULL or XBULL. The scenarios' multiples come from a window that still held the late
1990s, and the multiple did not go back there.

`profile_drift`: DURABLE on every date and today; the risk score is 2 then and 1 in today's profile.
