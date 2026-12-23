# TT retrospective findings (hindsight)

Patterns seen in `outcome.json` for the TT weekly dates: 105 from 2008-01-04 to 2009-12-31, all Ingersoll-Rand (NYSE: IR). They are **labels and hypotheses**: never feed them back into the method
or the fact sheet, and never into another ticker's. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed (8b2cd8e7a, 9ddea4050,
77451c8fd), on 2026-12-23. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today DURABLE, risk 1; then DURABLE, risk 2) was first seen there. Every date
has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), RICH
should miss the hurdle, FAIR should land within 15 points of SPY. The tables come from `retro/generators/tt/findings_tables.py 2008,2009`.


## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2008-01-04 to 2008-01-04) | 1 | -12.1% | -12.1% to -12.1% | 0 | 1 | -41.6% | 1 |
| class CHEAP, legacy tier WATCHLIST (2008-01-11 to 2008-02-01) | 3 | -6.5% | -12.6% to -4.3% | 0 | 3 | -33.1% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-18 to 2008-02-08) | 2 | +3.1% | -8.8% to +3.1% | 0 | 2 | -28.8% | 2 |
| class CHEAP, legacy tier BUY (2008-02-15 to 2008-12-26) | 46 | -1.8% | -21.3% to +224.1% | 13 | 35 | -7.5% | 35 |
| FY07E $2.67 (2008-01-04 to 2008-02-08) | 6 | -6.5% | -12.6% to +3.1% | 0 | 6 | -33.0% | 6 |
| FY08E $3.85 (2008-02-15 to 2008-10-10) | 35 | -10.1% | -21.3% to +96.0% | 2 | 24 | -17.6% | 24 |
| FY08E $3.45 (2008-10-17 to 2008-12-12) | 9 | +164.9% | +92.7% to +224.1% | 9 | 9 | +132.0% | 9 |
| FY08E $3.05 (2008-12-19 to 2008-12-26) | 2 | +192.6% | +186.1% to +192.6% | 2 | 2 | +125.8% | 2 |
| latest print Q3 2007 (2008-01-04 to 2008-02-08) | 6 | -6.5% | -12.6% to +3.1% | 0 | 6 | -33.0% | 6 |
| latest print Q4 2007 (2008-02-15 to 2008-04-25) | 11 | -16.8% | -21.3% to -11.1% | 0 | 1 | -33.5% | 1 |
| latest print Q1 2008 (2008-05-01 to 2008-07-25) | 13 | -6.4% | -15.2% to +5.8% | 0 | 12 | -17.6% | 12 |
| latest print Q2 2008 (2008-08-01 to 2008-10-17) | 12 | +0.0% | -10.1% to +96.0% | 3 | 12 | -1.9% | 12 |
| latest print Q3 2008 (2008-10-24 to 2008-12-26) | 10 | +182.7% | +117.9% to +224.1% | 10 | 10 | +132.0% | 10 |

3y (52 dates with one): 10 of 52 cleared, 43 beat SPY; range -24.9% to +150.4%

1-year total returns: -70.7% to 184.3%. 2-year return less SPY: -10.8 to 167.2 points.
Deepest fall inside the two years: -74.6% to -40.9%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-07-10) | 21 | +183.0% | +129.2% to +284.0% | 21 | 21 | +133.3% | 21 |
| class CHEAP, legacy tier ACCUMULATE (2009-05-01 to 2009-07-17) | 8 | +109.1% | +93.3% to +134.8% | 8 | 8 | +96.1% | 8 |
| class RICH, legacy tier WATCHLIST (2009-07-24 to 2009-08-14) | 4 | +31.7% | +7.0% to +49.2% | 1 | 1 | +50.4% | 3 |
| class RICH, legacy tier AVOID (2009-08-21 to 2009-12-31) | 20 | -5.5% | -17.8% to +13.3% | 0 | 0 | +25.9% | 20 |
| FY08E $3.05 (2009-01-02 to 2009-02-06) | 6 | +178.2% | +136.7% to +196.1% | 6 | 6 | +126.8% | 6 |
| FY09E $2.05 (2009-02-12 to 2009-03-27) | 7 | +226.8% | +183.0% to +284.0% | 7 | 7 | +176.0% | 7 |
| FY09E $1.4 (2009-04-03 to 2009-04-17) | 3 | +192.7% | +173.5% to +196.2% | 3 | 3 | +143.7% | 3 |
| FY09E $1.65 (2009-04-23 to 2009-12-31) | 37 | +5.4% | -17.8% to +153.6% | 14 | 14 | +39.2% | 36 |
| latest print Q3 2008 (2009-01-02 to 2009-02-06) | 6 | +178.2% | +136.7% to +196.1% | 6 | 6 | +126.8% | 6 |
| latest print Q4 2008 (2009-02-12 to 2009-04-17) | 10 | +222.8% | +173.5% to +284.0% | 10 | 10 | +168.0% | 10 |
| latest print Q1 2009 (2009-04-23 to 2009-07-17) | 13 | +129.2% | +93.3% to +153.6% | 13 | 13 | +99.5% | 13 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +3.3% | -12.2% to +49.2% | 1 | 1 | +38.9% | 12 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | -12.0% | -17.8% to +4.5% | 0 | 0 | +14.9% | 11 |

3y (53 dates with one): 34 of 53 cleared, 48 beat SPY; range +28.3% to +226.8%

1-year total returns: 8.7% to 189.9%. 2-year return less SPY: -36.9 to 185.4 points.
Deepest fall inside the two years: -49.2% to -18.7%.

## What the labels suggest (hypotheses only)

- **The turn to RICH came in the right quarter.** CHEAP held on 69 of 80 dates and cleared the hurdle on 42 (median +93%); RICH held on 23 of 24 (median -4%), missing only its first date, 2009-07-24 (+49%). The class changed on a price move,
  with the midpoint of the EPS guide unchanged. Over three years the RICH dates did better than that sounds: +28% to +58%, 19 of 24 ahead of SPY, 5 clearing the hurdle.
- **The early CHEAP dates failed.** No CHEAP date before 2008-10-03 cleared the hurdle. Those of 2008-02-15 to 2008-05-01 are 11 of the 12 calls that did not hold (-21% to -11%; 2008-02-22 held narrowly): the multiple looked low (10-12 times)
  on a guide of $3.80-3.90 that counted a purchase still to close. The guide then fell to $3.00-3.10, and the first one for 2009 was $1.85-2.25. Waiting for the closing would have moved four of these dates to FAIR.
- **The distance to the panic floor sorted only the extremes.** At 40% or more under the floor all 27 dates held and 26 cleared the hurdle (median +183%); 20% to 40% under it 23 of 33 held and 2 cleared (median -10%); from there to the floor 18 of
  19 held and 14 cleared; above it 1 of 26 cleared. The middle fails because the floor stood on the guide that was later cut. The rank correlation of the gap with the two-year return is -0.50, that of the price alone -0.92.
- **The scores did not order the dates.** The rank correlation with the two-year return is -0.01 for the adjusted gap and -0.20 for the proxy composite: the signals were strongest before the fall.

**What could be used from this, once tested elsewhere:** a CHEAP that rests on guided EPS from a purchase not yet closed, or on a guide not yet tested by a downturn, deserves a second look at last year's EPS; and a gap of 40% or more under the floor was worth more than
the class. Both are observations on one stock through one crash, with overlapping two-year windows (effectively two or three independent observations). They are not evidence for a rule.
