# PH retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 PH weekly dates from 2008-01-04 to 2009-12-31 (Parker-Hannifin Corporation, NYSE: PH). They are **labels and hypotheses**: never feed them back into the
method or the fact sheet, and never into another ticker's. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed
(a2825428e, 74b5a4cf3, cb30e8c38 and the README wording commit after it), on 2026-12-23. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today CYCLICAL, risk 1; the
models say DURABLE, risk 2) was first seen there and changed nothing. Every date has its 6-month, 1-, 2- and 3-year horizons, with dividends. The 15%/yr hurdle is +32.2% over two years. "Call held" is
`call_check_2y`: CHEAP should clear the hurdle or beat SPY, FAIR should land within 15 points of SPY, RICH should miss the hurdle and lag SPY.
The tables come from `retro/generators/ph/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2008-01-04 to 2008-05-30) | 6 | -19.6% | -25.0% to -6.9% | 0 | 1 | -34.7% | 6 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-11 to 2008-07-25) | 19 | -7.3% | -19.1% to +4.3% | 0 | 14 | -25.1% | 14 |
| class CHEAP, legacy tier WATCHLIST (2008-04-04 to 2008-06-13) | 5 | -19.8% | -22.6% to -8.2% | 0 | 1 | -30.1% | 1 |
| class CHEAP, legacy tier BUY (2008-08-01 to 2008-12-26) | 22 | +82.2% | -2.1% to +141.7% | 14 | 22 | +51.5% | 22 |
| FY08E $5.2 (2008-01-04 to 2008-01-11) | 2 | -7.3% | -19.6% to -7.3% | 0 | 1 | -28.7% | 2 |
| FY08E $5.28 (2008-01-18 to 2008-04-18) | 14 | -3.7% | -14.3% to +4.3% | 0 | 14 | -26.1% | 14 |
| FY08E $5.5 (2008-04-23 to 2008-07-25) | 14 | -17.3% | -25.0% to -4.5% | 0 | 1 | -29.0% | 5 |
| FY09E $5.85 (2008-08-01 to 2008-10-10) | 11 | +9.5% | -2.1% to +82.2% | 3 | 11 | -2.8% | 11 |
| FY09E $5.55 (2008-10-17 to 2008-12-26) | 11 | +126.1% | +75.9% to +141.7% | 11 | 11 | +68.9% | 11 |
| latest print Q1 FY08 (2008-01-04 to 2008-01-11) | 2 | -7.3% | -19.6% to -7.3% | 0 | 1 | -28.7% | 2 |
| latest print Q2 FY08 (2008-01-18 to 2008-04-18) | 14 | -3.7% | -14.3% to +4.3% | 0 | 14 | -26.1% | 14 |
| latest print Q3 FY08 (2008-04-23 to 2008-07-25) | 14 | -17.3% | -25.0% to -4.5% | 0 | 1 | -29.0% | 5 |
| latest print Q4 FY08 (2008-08-01 to 2008-10-10) | 11 | +9.5% | -2.1% to +82.2% | 3 | 11 | -2.8% | 11 |
| latest print Q1 FY09 (2008-10-17 to 2008-12-26) | 11 | +126.1% | +75.9% to +141.7% | 11 | 11 | +68.9% | 11 |

Three years on, 13 of 52 cleared the hurdle and all 52 beat SPY (+3.8% to +144.6%). One-year returns ran from -52.6% to +59.6%; the deepest fall inside the two years from -67.5% to -39.2%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-04-09) | 15 | +149.0% | +95.7% to +212.5% | 15 | 15 | +89.6% | 15 |
| class RICH, legacy tier ACCUMULATE (2009-04-17 to 2009-07-10) | 8 | +116.8% | +104.3% to +138.9% | 8 | 8 | +86.9% | 0 |
| class RICH, legacy tier WATCHLIST (2009-04-24 to 2009-07-24) | 7 | +93.8% | +85.3% to +124.8% | 7 | 7 | +70.7% | 0 |
| class RICH, legacy tier AVOID (2009-07-31 to 2009-12-31) | 23 | +44.6% | +23.9% to +83.6% | 20 | 23 | +55.6% | 0 |
| FY09E $5.55 (2009-01-02 to 2009-01-16) | 3 | +108.5% | +95.7% to +130.6% | 3 | 3 | +59.4% | 3 |
| FY09E $4.05 (2009-01-21 to 2009-04-09) | 12 | +154.3% | +122.3% to +212.5% | 12 | 12 | +92.0% | 12 |
| FY09E $3.05 (2009-04-17 to 2009-07-24) | 15 | +106.2% | +85.3% to +138.9% | 15 | 15 | +81.9% | 0 |
| FY10E $1.5 (2009-07-31 to 2009-10-16) | 12 | +42.0% | +23.9% to +83.6% | 9 | 12 | +67.7% | 0 |
| FY10E $1.8 (2009-10-21 to 2009-12-31) | 11 | +53.0% | +42.6% to +62.9% | 11 | 11 | +53.2% | 0 |
| latest print Q1 FY09 (2009-01-02 to 2009-01-16) | 3 | +108.5% | +95.7% to +130.6% | 3 | 3 | +59.4% | 3 |
| latest print Q2 FY09 (2009-01-21 to 2009-04-09) | 12 | +154.3% | +122.3% to +212.5% | 12 | 12 | +92.0% | 12 |
| latest print Q3 FY09 (2009-04-17 to 2009-07-24) | 15 | +106.2% | +85.3% to +138.9% | 15 | 15 | +81.9% | 0 |
| latest print Q4 FY09 (2009-07-31 to 2009-10-16) | 12 | +42.0% | +23.9% to +83.6% | 9 | 12 | +67.7% | 0 |
| latest print Q1 FY10 (2009-10-21 to 2009-12-31) | 11 | +53.0% | +42.6% to +62.9% | 11 | 11 | +53.2% | 0 |

Three years on, 50 of 53 cleared the hurdle and all 53 beat SPY (+46.6% to +211.5%). One-year returns ran from +21.5% to +123.3%; the deepest fall inside the two years from -39.2% to -23.1%.

## What the labels suggest (hypotheses only)

- **CHEAP held on 52 of 61 dates, FAIR on 6 of 6, RICH on 0 of 38.** Over all 105 dates the call held on 58, while the stock cleared the hurdle on 64 and beat SPY on 91.
- **RICH was wrong every time, for one reason.** From 2009-04-17 the EPS guide was a trough ($3.05, then $1.50 and $1.80), and BASE carried the quarter's sales fall of 26-34% on for two more years. All 38 dates beat SPY
  (median +55%), and 35 cleared the hurdle. The class turned from CHEAP to RICH between 2009-04-09 and 2009-04-17, on one guide cut, with the shares near $40.
- **The other readings mostly do not repair it.** Summing the segment guides moved none of the 38 dates. Using the last full year's EPS moved 15 to CHEAP, all before the Q4 FY2009 release; from then on that EPS is $3.13 and
  the class stays RICH.
- **CHEAP in the first half of 2008 held only against SPY.** The 14 dates from 2008-01-18 to 04-18 returned -14% to +4% and beat SPY; the nine failures all lie between 2008-04-23 and 2008-07-18, at 12-15 times a record EPS guide that
  was later cut by almost half. BUY, the stronger tier, started on 2008-08-01, and its 37 dates all held; the first 11 returned a median of +9.5%.
- **At or under the panic floor all 29 dates cleared the hurdle** (2008-09-26 to 2009-04-09, median about +127%). Above it the gap did not order the dates: 0-20% above gave a median of -2%, 20-50% above +85%, and more than
  50% above +45%. The rank correlation of the gap with the two-year return is -0.39; the price alone gives -0.96, so this is mostly one crash and one recovery.
- **The signals and orders ran the wrong way.** The rank correlation with the two-year return is -0.61 for the proxy composite and -0.57 for total orders growth: the best quarters came before the fall, the worst before the recovery.

**What could be used from this, once tested elsewhere:** (1) for a company whose guide has just collapsed, a RICH that rests on trough EPS and on extrapolated quarterly declines deserves a second look at the EPS
the multiple is applied to; (2) a price under the panic floor on a guide that is still being cut was the most useful single line of these reports; (3) CHEAP on record earnings while orders slow is a weaker CHEAP than the class says.
All three are observations on one stock through one crash, with overlapping two-year windows (effectively two or three independent observations). They are not evidence for a rule.
