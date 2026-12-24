# ETN retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 ETN weekly dates from 2008-01-04 to 2009-12-31, all Eaton Corporation (NYSE: ETN). They are **labels and hypotheses**: never feed them back into the method or the fact sheet,
and never into another ticker's. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed, on 2026-12-24. The one-line 2026 profile that
`retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today CYCLICAL, risk 1, against DURABLE, risk 2, then) was first seen there and changed nothing. Every date has its 6-month, 1-, 2- and 3-year
horizons, with the dividends paid in each. The 15%/yr hurdle is about +32% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), FAIR should land within 15 points of
SPY, RICH should miss the hurdle and lag SPY. The tables come from `retro/generators/etn/findings_tables.py 2008,2009`.

# 2008-2009


### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-01-11) | 2 | -15.1% | -25.8% to -15.1% | 0 | 0 | -41.0% | 2 |
| class FAIR, legacy tier WATCHLIST (2008-01-18 to 2008-06-20) | 5 | -22.4% | -23.8% to -11.5% | 0 | 0 | -34.4% | 5 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-23 to 2008-07-11) | 14 | -4.2% | -21.1% to +6.7% | 0 | 10 | -31.0% | 10 |
| class FAIR, legacy tier ACCUMULATE (2008-04-25 to 2008-07-03) | 7 | -11.9% | -18.6% to -3.8% | 0 | 5 | -30.1% | 7 |
| class CHEAP, legacy tier BUY (2008-07-16 to 2008-12-26) | 24 | +81.9% | -3.0% to +143.1% | 14 | 24 | +47.4% | 24 |
| FY07E $6.55 (2008-01-04 to 2008-01-18) | 3 | -15.1% | -25.8% to -11.5% | 0 | 0 | -41.0% | 3 |
| FY08E $7.5 (2008-01-23 to 2008-04-11) | 12 | -4.2% | -21.1% to +6.7% | 0 | 9 | -32.7% | 9 |
| FY08E $7.55 (2008-04-15 to 2008-07-11) | 13 | -13.3% | -23.8% to +3.3% | 0 | 6 | -30.7% | 12 |
| FY08E $7.35 (2008-07-16 to 2008-10-17) | 14 | +15.7% | -3.0% to +98.0% | 4 | 14 | -3.7% | 14 |
| FY08E $7.15 (2008-10-21 to 2008-12-12) | 8 | +131.6% | +105.5% to +143.1% | 8 | 8 | +70.4% | 8 |
| FY08E $6.49 (2008-12-19 to 2008-12-26) | 2 | +128.7% | +124.6% to +128.7% | 2 | 2 | +67.9% | 2 |
| latest print Q3 FY07 (2008-01-04 to 2008-01-18) | 3 | -15.1% | -25.8% to -11.5% | 0 | 0 | -41.0% | 3 |
| latest print Q4 FY07 (2008-01-23 to 2008-04-11) | 12 | -4.2% | -21.1% to +6.7% | 0 | 9 | -32.7% | 9 |
| latest print Q1 FY08 (2008-04-15 to 2008-07-11) | 13 | -13.3% | -23.8% to +3.3% | 0 | 6 | -30.7% | 12 |
| latest print Q2 FY08 (2008-07-16 to 2008-10-17) | 14 | +15.7% | -3.0% to +98.0% | 4 | 14 | -3.7% | 14 |
| latest print Q3 FY08 (2008-10-21 to 2008-12-26) | 10 | +128.7% | +105.5% to +143.1% | 10 | 10 | +70.2% | 10 |

3y (52 dates with one): 14 of 52 cleared, 52 beat SPY; range +3.2% to +140.8%

1-year total returns: -57.9% to 61.7%. 2-year return less SPY: -9.5 to 98.3 points.

Deepest fall inside the two years: -68.7% to -42.1%.

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-03-27) | 10 | +188.8% | +103.9% to +263.4% | 10 | 10 | +122.5% | 10 |
| class CHEAP, legacy tier ACCUMULATE (2009-01-27 to 2009-04-17) | 6 | +157.5% | +143.6% to +176.5% | 6 | 6 | +97.3% | 6 |
| class RICH, legacy tier AVOID (2009-04-21 to 2009-12-31) | 37 | +56.8% | +31.5% to +169.9% | 36 | 37 | +77.4% | 0 |
| FY08E $6.49 (2009-01-02 to 2009-01-23) | 4 | +123.0% | +103.9% to +135.2% | 4 | 4 | +63.3% | 4 |
| FY09E $4.3 (2009-01-27 to 2009-04-17) | 12 | +186.1% | +143.6% to +263.4% | 12 | 12 | +107.5% | 12 |
| FY09E $2.35 (2009-04-21 to 2009-07-17) | 13 | +139.2% | +95.5% to +169.9% | 13 | 13 | +106.5% | 0 |
| FY09E $1.75 (2009-07-21 to 2009-10-16) | 13 | +47.4% | +31.5% to +119.7% | 12 | 13 | +77.0% | 0 |
| FY09E $2.1 (2009-10-20 to 2009-12-31) | 11 | +45.1% | +33.8% to +63.2% | 11 | 11 | +50.2% | 0 |
| latest print Q3 FY08 (2009-01-02 to 2009-01-23) | 4 | +123.0% | +103.9% to +135.2% | 4 | 4 | +63.3% | 4 |
| latest print Q4 FY08 (2009-01-27 to 2009-04-17) | 12 | +186.1% | +143.6% to +263.4% | 12 | 12 | +107.5% | 12 |
| latest print Q1 FY09 (2009-04-21 to 2009-07-17) | 13 | +139.2% | +95.5% to +169.9% | 13 | 13 | +106.5% | 0 |
| latest print Q2 FY09 (2009-07-21 to 2009-10-16) | 13 | +47.4% | +31.5% to +119.7% | 12 | 13 | +77.0% | 0 |
| latest print Q3 FY09 (2009-10-20 to 2009-12-31) | 11 | +45.1% | +33.8% to +63.2% | 11 | 11 | +50.2% | 0 |

3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +56.5% to +236.0%

1-year total returns: 26.6% to 141.5%. 2-year return less SPY: 18.3 to 164.7 points.

Deepest fall inside the two years: -42.1% to -20.8%.

## What the labels suggest (hypotheses only)

- **CHEAP held on 50 of 54 dates, in two different ways.** The 24 dates to 2008-09-19 never cleared the hurdle (two-year returns of -21% to +23%): where the call held, it was only against an index that did worse.
  All 30 dates from 2008-09-26 to 2009-04-17 cleared it, at +49% to +263%.
- **RICH held on 2 of 39, the first two.** On the 37 dates from 2009-04-21 the stock returned +32% to +170% in two years and beat SPY every time; 36 cleared the hurdle. The 13 dates to 2009-07-17 say AVOID at $41-49,
  around the $44.75 at which the model said CHEAP on 2009-04-17.
- **The switch was the guide, not the price.** On 2009-04-20 the EPS guide fell from $4.30 to $2.35 and the class went from CHEAP to RICH with the price down 7%. A P/E on trough EPS, and a BASE that carries guided
  organic growth of -13% to -20% forward for two years, both count the recession twice.
- **The distance to the panic floor worked on falling prices and failed on falling EPS.** At 20% or more under the floor all 22 dates cleared the hurdle (median +124%), and from there to the floor 8 of 30. Up to 20%
  above it none of 16 did, but 36 of the 37 further above it did: there the floor had sunk with the EPS guide. The rank correlation of the gap with the two-year return is only -0.23.
- **The signals pointed the wrong way.** The rank correlation of the proxy composite with the two-year return is -0.35: it was at its lowest (1.15) in the months after April 2009, when two-year returns were largest after those of the first quarter.
- **The price alone ranked the dates best** (-0.97). That is one crash and one recovery, not a signal.

**What could be used from this, once tested elsewhere:** for a cyclical industrial, a RICH that appears because the EPS guide is cut, not because the price rises, deserves a second look on mid-cycle EPS before it is
acted on; and a CHEAP on guides that have not yet been cut (January to July 2008 here) deserves the opposite doubt. Both are observations on one stock through one crash, with overlapping two-year windows (effectively two
or three independent observations). They are not evidence for a rule.
