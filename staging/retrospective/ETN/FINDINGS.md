# ETN retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 314 ETN weekly dates from 2008-01-04 to 2013-12-31 (NYSE: ETN; Eaton Corporation, from 2012-11-30 Eaton Corporation plc). The first two sections cover the 105 dates of 2008-2009, the last the 209 of 2010-2013, which was scored the same way. They are **labels and hypotheses**: never feed them back into the method or the fact sheet,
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

# 2010-2013

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-12-31) | 42 | +25.4% | +8.5% to +72.6% | 14 | 21 | +22.2% | 21 |
| class FAIR, legacy tier AVOID (2010-06-04 to 2010-10-29) | 6 | +24.2% | +8.7% to +29.5% | 0 | 1 | +17.5% | 6 |
| class FAIR, legacy tier WATCHLIST (2010-07-02 to 2010-08-27) | 4 | +33.8% | +11.7% to +36.3% | 2 | 0 | +23.7% | 3 |
| FY09E $2.1 (2010-01-08 to 2010-01-22) | 3 | +51.0% | +44.5% to +54.3% | 3 | 3 | +44.0% | 0 |
| FY10E $3.65 (2010-01-26 to 2010-04-16) | 12 | +45.7% | +24.1% to +72.6% | 10 | 12 | +28.7% | 0 |
| FY10E $4.3 (2010-04-21 to 2010-07-16) | 13 | +26.9% | +13.4% to +37.5% | 1 | 7 | +31.0% | 7 |
| FY10E $4.85 (2010-07-22 to 2010-10-15) | 13 | +22.6% | +11.7% to +36.3% | 2 | 0 | +12.5% | 12 |
| FY10E $5.35 (2010-10-21 to 2010-12-31) | 11 | +10.6% | +8.5% to +13.7% | 0 | 0 | -6.2% | 11 |
| latest print Q3 FY09 (2010-01-08 to 2010-01-22) | 3 | +51.0% | +44.5% to +54.3% | 3 | 3 | +44.0% | 0 |
| latest print Q4 FY09 (2010-01-26 to 2010-04-16) | 12 | +45.7% | +24.1% to +72.6% | 10 | 12 | +28.7% | 0 |
| latest print Q1 FY10 (2010-04-21 to 2010-07-16) | 13 | +26.9% | +13.4% to +37.5% | 1 | 7 | +31.0% | 7 |
| latest print Q2 FY10 (2010-07-22 to 2010-10-15) | 13 | +22.6% | +11.7% to +36.3% | 2 | 0 | +12.5% | 12 |
| latest print Q3 FY10 (2010-10-21 to 2010-12-31) | 11 | +10.6% | +8.5% to +13.7% | 0 | 0 | -6.2% | 11 |
3y (52 dates with one): 51 of 52 cleared, 50 beat SPY; range +52.0% to +120.8%
1y range -14.5 80.5 excess 2y -17.6 41.9
drawdown -39.2 -39.2

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-01-21) | 3 | +14.3% | +11.8% to +16.3% | 0 | 0 | -8.4% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2011-01-28 to 2011-07-26) | 22 | +28.5% | +7.9% to +41.6% | 8 | 12 | -2.8% | 12 |
| class CHEAP, legacy tier WATCHLIST (2011-02-11 to 2011-04-01) | 3 | +14.3% | +10.7% to +14.7% | 0 | 0 | -13.7% | 0 |
| class CHEAP, legacy tier BUY (2011-06-10 to 2011-12-30) | 24 | +71.8% | +44.2% to +109.1% | 24 | 24 | +44.5% | 24 |
| FY10E $5.35 (2011-01-07 to 2011-01-21) | 3 | +14.3% | +11.8% to +16.3% | 0 | 0 | -8.4% | 3 |
| FY11E $7.22 (2011-01-28 to 2011-02-25) | 5 | +14.3% | +7.9% to +15.6% | 0 | 0 | -13.2% | 0 |
| FY11E $3.61 (2011-03-04 to 2011-04-15) | 7 | +19.0% | +14.7% to +28.5% | 0 | 1 | -9.0% | 1 |
| FY11E $3.81 (2011-04-21 to 2011-07-22) | 14 | +38.7% | +11.2% to +49.9% | 9 | 12 | +3.8% | 12 |
| FY11E $3.96 (2011-07-26 to 2011-12-30) | 23 | +71.8% | +39.8% to +109.1% | 23 | 23 | +44.5% | 23 |
| latest print Q3 FY10 (2011-01-07 to 2011-01-21) | 3 | +14.3% | +11.8% to +16.3% | 0 | 0 | -8.4% | 3 |
| latest print Q4 FY10 (2011-01-28 to 2011-04-15) | 12 | +15.6% | +7.9% to +28.5% | 0 | 1 | -9.3% | 1 |
| latest print Q1 FY11 (2011-04-21 to 2011-07-22) | 14 | +38.7% | +11.2% to +49.9% | 9 | 12 | +3.8% | 12 |
| latest print Q2 FY11 (2011-07-26 to 2011-10-21) | 13 | +71.8% | +39.8% to +109.1% | 13 | 13 | +44.9% | 13 |
| latest print Q3 FY11 (2011-10-25 to 2011-12-30) | 10 | +73.3% | +60.7% to +87.3% | 10 | 10 | +44.4% | 10 |
3y (52 dates with one): 35 of 52 cleared, 28 beat SPY; range +32.0% to +102.0%
1y range -23.0 42.8 excess 2y -10.4 53.9
drawdown -39.2 -29.5

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-07-24) | 14 | +97.1% | +67.8% to +113.3% | 14 | 14 | +76.2% | 14 |
| class CHEAP, legacy tier ACCUMULATE (2012-01-13 to 2012-10-26) | 24 | +54.5% | +38.0% to +65.5% | 24 | 23 | +43.7% | 24 |
| class FAIR, legacy tier ACCUMULATE (2012-09-07 to 2012-11-16) | 8 | +45.6% | +40.2% to +53.3% | 8 | 5 | +53.2% | 8 |
| class FAIR, legacy tier WATCHLIST (2012-11-23 to 2012-12-28) | 6 | +37.6% | +30.0% to +39.6% | 5 | 0 | +36.4% | 4 |
| FY11E $3.96 (2012-01-06 to 2012-01-20) | 3 | +65.5% | +58.6% to +73.5% | 3 | 3 | +37.0% | 3 |
| FY12E $4.3 (2012-01-27 to 2012-04-20) | 13 | +53.3% | +40.7% to +64.3% | 13 | 13 | +34.4% | 13 |
| FY12E $4.43 (2012-04-24 to 2012-07-20) | 13 | +91.6% | +61.5% to +113.3% | 13 | 13 | +75.5% | 13 |
| FY12E $4.24 (2012-07-24 to 2012-12-28) | 23 | +45.2% | +30.0% to +97.1% | 22 | 13 | +53.2% | 21 |
| latest print Q3 FY11 (2012-01-06 to 2012-01-20) | 3 | +65.5% | +58.6% to +73.5% | 3 | 3 | +37.0% | 3 |
| latest print Q4 FY11 (2012-01-27 to 2012-04-20) | 13 | +53.3% | +40.7% to +64.3% | 13 | 13 | +34.4% | 13 |
| latest print Q1 FY12 (2012-04-24 to 2012-07-20) | 13 | +91.6% | +61.5% to +113.3% | 13 | 13 | +75.5% | 13 |
| latest print Q2 FY12 (2012-07-24 to 2012-10-26) | 14 | +53.3% | +38.0% to +97.1% | 14 | 13 | +56.8% | 14 |
| latest print Q3 FY12 (2012-11-01 to 2012-12-28) | 9 | +39.2% | +30.0% to +47.4% | 8 | 0 | +37.3% | 7 |
3y (52 dates with one): 18 of 52 cleared, 12 beat SPY; range +5.0% to +97.9%
1y range 15.2 83.6 excess 2y -16.4 63.4
drawdown -29.5 -12.0

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2013-01-04 to 2013-02-01) | 5 | +22.8% | +16.0% to +26.1% | 0 | 0 | +24.7% | 0 |
| class RICH, legacy tier AVOID (2013-02-06 to 2013-12-31) | 48 | +1.1% | -28.8% to +27.9% | 0 | 0 | +2.6% | 48 |
| FY12E $4.24 (2013-01-04 to 2013-02-01) | 5 | +22.8% | +16.0% to +26.1% | 0 | 0 | +24.7% | 0 |
| FY13E $4.02 (2013-02-06 to 2013-04-26) | 12 | +20.4% | +12.5% to +27.9% | 0 | 0 | +15.5% | 12 |
| FY13E $4.03 (2013-04-30 to 2013-07-26) | 13 | +14.3% | -4.4% to +19.0% | 0 | 0 | +4.7% | 13 |
| FY13E $3.95 (2013-08-02 to 2013-10-18) | 12 | -10.0% | -19.7% to -2.2% | 0 | 0 | +0.5% | 12 |
| FY13E $3.89 (2013-10-25 to 2013-12-31) | 11 | -18.6% | -28.8% to -13.1% | 0 | 0 | -11.7% | 11 |
| latest print Q3 FY12 (2013-01-04 to 2013-02-01) | 5 | +22.8% | +16.0% to +26.1% | 0 | 0 | +24.7% | 0 |
| latest print Q4 FY12 (2013-02-06 to 2013-04-26) | 12 | +20.4% | +12.5% to +27.9% | 0 | 0 | +15.5% | 12 |
| latest print Q1 FY13 (2013-04-30 to 2013-07-26) | 13 | +14.3% | -4.4% to +19.0% | 0 | 0 | +4.7% | 13 |
| latest print Q2 FY13 (2013-08-02 to 2013-10-18) | 12 | -10.0% | -19.7% to -2.2% | 0 | 0 | +0.5% | 12 |
| latest print Q3 FY13 (2013-10-25 to 2013-12-31) | 11 | -18.6% | -28.8% to -13.1% | 0 | 0 | -11.7% | 11 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -7.7% to +20.7%
1y range -12.3 39.9 excess 2y -43.4 -10.6
drawdown -37.4 -26.6
landing {'BULL': 30, 'XBULL': 2, 'BASE': 177}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "CYCLICAL", "reviewed": "2026-09-22", "risk": 1, "why": "Eaton: electrical equipment; AI data-center '}
2010-01-08 66.05 RICH FY09E $2.1 Q3 FY09 44.5 28.8 32.2 78.6 44.0 -39.2 False BULL
2010-01-15 67.75 RICH FY09E $2.1 Q3 FY09 51.0 33.4 32.2 75.8 40.2 -39.2 False XBULL
2010-01-22 65.88 RICH FY09E $2.1 Q3 FY09 54.3 29.0 32.2 85.0 44.0 -39.2 False XBULL
2010-01-26 64.13 RICH FY10E $3.65 Q4 FY09 60.2 35.1 32.2 91.7 47.9 -39.2 False BULL
2010-02-05 62.0 RICH FY10E $3.65 Q4 FY09 72.6 41.9 32.2 103.5 52.6 -39.2 False BULL
2010-02-12 65.02 RICH FY10E $3.65 Q4 FY09 66.1 37.3 32.2 96.6 45.2 -39.2 False BULL
2010-02-19 67.72 RICH FY10E $3.65 Q4 FY09 57.7 30.6 32.2 92.6 39.2 -39.2 False BULL
2010-02-26 68.12 RICH FY10E $3.65 Q4 FY09 59.5 31.5 32.2 85.8 38.3 -39.2 False BULL
2010-03-05 73.14 RICH FY10E $3.65 Q4 FY09 45.7 21.8 32.2 80.1 28.7 -39.2 False BULL
2010-03-12 74.42 RICH FY10E $3.65 Q4 FY09 37.6 14.2 32.2 80.0 26.3 -39.2 False BULL
2010-03-19 74.15 RICH FY10E $3.65 Q4 FY09 44.1 18.4 32.2 76.7 26.7 -39.2 False BULL
2010-03-26 74.57 RICH FY10E $3.65 Q4 FY09 41.7 16.0 32.2 75.1 25.8 -39.2 False BULL
2010-04-01 76.05 RICH FY10E $3.65 Q4 FY09 37.8 14.0 32.2 71.8 23.1 -39.2 False BULL
2010-04-09 80.21 RICH FY10E $3.65 Q4 FY09 24.4 4.6 32.2 61.1 16.4 -39.2 False BULL
2010-04-16 79.39 RICH FY10E $3.65 Q4 FY09 24.1 5.2 32.2 59.2 17.3 -39.2 False BULL
2010-04-21 78.09 RICH FY10E $4.3 Q1 FY10 28.1 9.6 32.2 56.5 19.0 -39.2 False BULL
2010-04-30 77.16 RICH FY10E $4.3 Q1 FY10 31.5 9.6 32.2 69.9 20.2 -39.2 False BULL
2010-05-07 70.25 RICH FY10E $4.3 Q1 FY10 37.5 9.8 32.2 92.9 31.7 -39.2 False BULL
2010-05-14 73.92 RICH FY10E $4.3 Q1 FY10 26.9 4.8 32.2 87.7 24.8 -39.2 False BULL
2010-05-21 69.32 RICH FY10E $4.3 Q1 FY10 29.2 3.7 32.2 110.6 32.6 -39.2 False BASE
2010-05-28 69.95 RICH FY10E $4.3 Q1 FY10 31.5 6.2 32.2 108.6 31.0 -39.2 False BULL
2010-06-04 67.18 FAIR FY10E $4.3 Q1 FY10 24.8 0.2 32.2 108.1 36.0 -39.2 True BASE
2010-06-11 70.53 RICH FY10E $4.3 Q1 FY10 21.3 -3.0 32.2 95.3 29.2 -39.2 True BASE
2010-06-18 74.32 RICH FY10E $4.3 Q1 FY10 13.5 -11.4 32.2 88.8 22.2 -39.2 True BASE
2010-06-25 70.2 RICH FY10E $4.3 Q1 FY10 13.4 -13.1 32.2 92.2 28.8 -39.2 True BASE
2010-07-02 63.7 FAIR FY10E $4.3 Q1 FY10 31.6 -7.0 32.2 120.8 41.2 -39.2 True BASE
2010-07-09 67.5 RICH FY10E $4.3 Q1 FY10 24.1 -6.0 32.2 114.5 32.7 -39.2 True BASE
2010-07-16 67.2 FAIR FY10E $4.3 Q1 FY10 20.8 -11.0 32.2 110.7 32.4 -39.2 True BASE
2010-07-22 74.75 FAIR FY10E $4.85 Q2 FY10 11.7 -17.6 32.2 93.8 18.5 -39.2 False BASE
2010-07-30 78.46 RICH FY10E $4.85 Q2 FY10 18.9 -11.6 32.2 85.1 12.5 -39.2 True BASE
2010-08-06 79.15 RICH FY10E $4.85 Q2 FY10 19.0 -9.8 32.2 76.7 11.5 -39.2 True BASE
2010-08-13 75.27 FAIR FY10E $4.85 Q2 FY10 29.5 -5.2 32.2 89.6 17.5 -39.2 True BASE
2010-08-20 73.04 FAIR FY10E $4.85 Q2 FY10 33.8 -3.2 32.2 90.4 21.4 -39.2 True BASE
2010-08-27 71.86 FAIR FY10E $4.85 Q2 FY10 36.3 -1.0 32.2 90.6 23.7 -39.2 True BASE
2010-09-03 76.5 FAIR FY10E $4.85 Q2 FY10 24.2 -7.7 32.2 76.5 16.4 -39.2 True BASE
2010-09-10 78.56 RICH FY10E $4.85 Q2 FY10 27.1 -6.3 32.2 84.1 13.6 -39.2 True BASE
2010-09-17 79.85 RICH FY10E $4.85 Q2 FY10 25.4 -9.1 32.2 82.0 12.1 -39.2 True BASE
2010-09-24 82.42 RICH FY10E $4.85 Q2 FY10 22.6 -8.9 32.2 81.7 9.2 -39.2 True BASE
2010-10-01 82.53 RICH FY10E $4.85 Q2 FY10 21.0 -9.6 32.2 77.9 9.5 -39.2 True BASE
2010-10-08 83.21 RICH FY10E $4.85 Q2 FY10 20.1 -9.4 32.2 69.0 9.1 -39.2 True BASE
2010-10-15 83.88 RICH FY10E $4.85 Q2 FY10 15.3 -11.6 32.2 70.2 8.4 -39.2 True BASE
2010-10-21 88.09 FAIR FY10E $5.35 Q3 FY10 11.2 -14.7 32.2 65.3 3.4 -39.2 True BASE
2010-10-29 88.83 FAIR FY10E $5.35 Q3 FY10 8.7 -15.0 32.2 70.5 2.6 -39.2 True BASE
2010-11-05 93.88 RICH FY10E $5.35 Q3 FY10 13.7 -6.2 32.2 59.0 -2.8 -39.2 True BASE
2010-11-12 94.26 RICH FY10E $5.35 Q3 FY10 11.2 -8.2 32.2 62.2 -3.0 -39.2 True BASE
2010-11-19 96.48 RICH FY10E $5.35 Q3 FY10 10.1 -9.9 32.2 57.2 -5.1 -39.2 True BASE
2010-11-26 97.99 RICH FY10E $5.35 Q3 FY10 10.3 -12.9 32.2 58.0 -6.2 -39.2 True BASE
2010-12-03 99.64 RICH FY10E $5.35 Q3 FY10 8.5 -11.0 32.2 52.0 -7.5 -39.2 True BASE
2010-12-10 98.91 RICH FY10E $5.35 Q3 FY10 11.7 -7.1 32.2 55.0 -6.5 -39.2 True BASE
2010-12-17 100.04 RICH FY10E $5.35 Q3 FY10 10.6 -8.8 32.2 56.0 -7.2 -39.2 True BASE
2010-12-23 101.47 RICH FY10E $5.35 Q3 FY10 11.8 -6.4 32.2 57.7 -8.1 -39.2 True BASE
2010-12-31 101.51 RICH FY10E $5.35 Q3 FY10 10.3 -5.6 32.2 58.7 -7.9 -39.2 True BASE
2011-01-07 102.6 RICH FY10E $5.35 Q3 FY10 14.3 -5.0 32.2 56.1 -8.4 -39.2 True BASE
2011-01-14 104.15 RICH FY10E $5.35 Q3 FY10 11.8 -6.3 32.2 54.1 -9.5 -39.2 True BASE
2011-01-21 102.45 RICH FY10E $5.35 Q3 FY10 16.3 -3.7 32.2 60.5 -7.8 -39.2 True BASE
2011-01-28 104.26 CHEAP FY11E $7.22 Q4 FY10 15.3 -6.6 32.2 49.8 -9.1 -39.2 False BASE
2011-02-04 109.56 CHEAP FY11E $7.22 Q4 FY10 7.9 -10.4 32.2 33.0 -13.2 -39.2 False BASE
2011-02-11 112.44 CHEAP FY11E $7.22 Q4 FY10 10.7 -7.6 32.2 32.0 -15.2 -39.2 False BASE
2011-02-18 110.92 CHEAP FY11E $7.22 Q4 FY10 14.3 -3.0 32.2 38.3 -13.7 -38.9 False BASE
2011-02-25 106.93 CHEAP FY11E $7.22 Q4 FY10 15.6 -1.3 32.2 48.8 -10.2 -38.9 False BASE
2011-03-04 54.35 CHEAP FY11E $3.61 Q4 FY10 19.0 -0.8 32.2 43.7 -11.3 -38.9 False BASE
2011-03-11 51.62 CHEAP FY11E $3.61 Q4 FY10 28.5 4.9 32.2 53.5 -6.1 -38.9 True BASE
2011-03-18 51.75 CHEAP FY11E $3.61 Q4 FY10 25.2 -0.7 32.2 50.8 -5.8 -38.9 False BASE
2011-03-25 54.01 CHEAP FY11E $3.61 Q4 FY10 20.2 -2.2 32.2 45.6 -9.3 -38.9 False BASE
2011-04-01 55.91 CHEAP FY11E $3.61 Q4 FY10 14.7 -6.8 32.2 43.9 -12.1 -38.9 False BASE
2011-04-08 54.26 CHEAP FY11E $3.61 Q4 FY10 16.6 -5.3 32.2 43.9 -9.0 -38.5 False BASE
2011-04-15 52.35 CHEAP FY11E $3.61 Q4 FY10 15.0 -6.9 32.2 46.3 -5.2 -38.5 False BASE
2011-04-21 53.89 CHEAP FY11E $3.81 Q1 FY11 11.2 -9.4 32.2 45.9 -7.6 -38.5 False BASE
2011-04-29 53.56 CHEAP FY11E $3.81 Q1 FY11 18.1 -3.0 32.2 43.5 -6.5 -36.2 False BASE
2011-05-06 51.78 CHEAP FY11E $3.81 Q1 FY11 25.7 0.9 32.2 49.2 -2.8 -35.4 True BASE
2011-05-13 51.92 CHEAP FY11E $3.81 Q1 FY11 29.6 3.2 32.2 50.3 -2.3 -35.4 True BASE
2011-05-20 50.97 CHEAP FY11E $3.81 Q1 FY11 39.5 10.2 32.2 51.0 0.4 -35.4 True BASE
2011-05-27 51.38 CHEAP FY11E $3.81 Q1 FY11 38.7 10.5 32.2 54.0 0.5 -35.4 True BASE
2011-06-03 48.91 CHEAP FY11E $3.81 Q1 FY11 41.6 11.1 32.2 60.3 6.5 -35.4 True BASE
2011-06-10 45.81 CHEAP FY11E $3.81 Q1 FY11 49.9 16.2 32.2 74.7 14.7 -35.4 True BASE
2011-06-17 47.0 CHEAP FY11E $3.81 Q1 FY11 44.2 10.7 32.2 72.4 12.9 -35.4 True BASE
2011-06-24 48.19 CHEAP FY11E $3.81 Q1 FY11 35.4 6.7 32.2 70.8 11.1 -35.4 True BASE
2011-07-01 52.65 CHEAP FY11E $3.81 Q1 FY11 32.0 7.0 32.2 56.2 2.7 -35.4 True BASE
2011-07-08 52.53 CHEAP FY11E $3.81 Q1 FY11 35.2 8.7 32.2 56.7 3.8 -35.0 True BASE
2011-07-15 51.33 CHEAP FY11E $3.81 Q1 FY11 38.8 6.5 32.2 62.6 7.4 -35.0 True BASE
2011-07-22 51.16 CHEAP FY11E $3.81 Q1 FY11 39.1 8.7 32.2 62.6 8.9 -35.0 True BASE
2011-07-26 50.83 CHEAP FY11E $3.96 Q2 FY11 39.8 8.5 32.2 62.0 10.4 -32.8 True BASE
2011-08-05 42.35 CHEAP FY11E $3.96 Q2 FY11 64.0 16.8 32.2 71.2 33.9 -29.5 True BASE
2011-08-12 41.81 CHEAP FY11E $3.96 Q2 FY11 66.4 18.2 32.2 74.5 36.6 -29.5 True BASE
2011-08-19 37.9 CHEAP FY11E $3.96 Q2 FY11 79.3 27.7 32.2 95.8 51.8 -29.5 True BASE
2011-08-26 40.23 CHEAP FY11E $3.96 Q2 FY11 71.8 25.9 32.2 86.5 44.0 -29.5 True BASE
2011-09-02 40.32 CHEAP FY11E $3.96 Q2 FY11 64.8 20.8 32.2 86.7 44.5 -29.5 True BASE
2011-09-09 38.66 CHEAP FY11E $3.96 Q2 FY11 80.7 30.9 32.2 89.4 51.6 -29.5 True BASE
2011-09-16 39.74 CHEAP FY11E $3.96 Q2 FY11 80.3 35.7 32.2 80.5 48.5 -29.5 True BASE
2011-09-23 34.73 CHEAP FY11E $3.96 Q2 FY11 109.1 53.9 32.2 102.0 71.2 -29.5 True BASE
2011-09-30 35.5 CHEAP FY11E $3.96 Q2 FY11 102.7 48.7 32.2 92.6 68.8 -29.5 True BASE
2011-10-07 38.63 CHEAP FY11E $3.96 Q2 FY11 82.1 32.0 32.2 72.7 56.2 -29.5 True BASE
2011-10-14 42.17 CHEAP FY11E $3.96 Q2 FY11 70.9 26.3 32.2 51.9 44.1 -29.5 True BASE
2011-10-21 42.25 CHEAP FY11E $3.96 Q2 FY11 69.2 23.5 32.2 60.7 44.9 -29.5 True BASE
2011-10-25 43.14 CHEAP FY11E $3.96 Q3 FY11 73.3 25.2 32.2 57.8 42.8 -29.5 True BASE
2011-11-04 45.94 CHEAP FY11E $3.96 Q3 FY11 60.7 14.8 32.2 58.0 35.0 -29.5 True BASE
2011-11-11 45.64 CHEAP FY11E $3.96 Q3 FY11 62.6 17.6 32.2 60.2 36.8 -29.5 True BASE
2011-11-18 43.92 CHEAP FY11E $3.96 Q3 FY11 71.4 19.2 32.2 65.2 43.2 -29.5 True BASE
2011-11-25 40.55 CHEAP FY11E $3.96 Q3 FY11 87.3 26.7 32.2 84.0 56.0 -29.5 True BASE
2011-12-02 44.83 CHEAP FY11E $3.96 Q3 FY11 67.5 17.9 32.2 64.3 42.0 -29.5 True BASE
2011-12-09 44.35 CHEAP FY11E $3.96 Q3 FY11 70.2 21.4 32.2 66.1 44.4 -29.5 True BASE
2011-12-16 42.19 CHEAP FY11E $3.96 Q3 FY11 80.3 28.4 32.2 66.7 52.7 -29.5 True BASE
2011-12-23 44.36 CHEAP FY11E $3.96 Q3 FY11 77.3 27.8 32.2 68.1 46.2 -29.5 True BASE
2011-12-30 43.53 CHEAP FY11E $3.96 Q3 FY11 82.0 30.4 32.2 69.8 49.8 -29.5 True BASE
2012-01-06 45.29 CHEAP FY11E $3.96 Q3 FY11 73.5 25.7 32.2 53.6 44.7 -29.5 True BASE
2012-01-13 48.71 CHEAP FY11E $3.96 Q3 FY11 58.6 12.6 32.2 45.0 35.3 -29.5 True BASE
2012-01-20 48.38 CHEAP FY11E $3.96 Q3 FY11 65.5 21.4 32.2 44.6 37.0 -29.5 True BASE
2012-01-27 49.57 CHEAP FY12E $4.3 Q4 FY11 53.3 13.4 32.2 41.6 34.4 -29.5 True BASE
2012-02-03 50.93 CHEAP FY12E $4.3 Q4 FY11 43.5 9.3 32.2 46.4 31.4 -29.5 True BASE
2012-02-10 51.44 CHEAP FY12E $4.3 Q4 FY11 40.7 1.9 32.2 46.8 30.5 -29.5 True BASE
2012-02-17 50.82 CHEAP FY12E $4.3 Q4 FY11 48.6 9.0 32.2 51.3 32.5 -29.5 True BASE
2012-02-24 51.75 CHEAP FY12E $4.3 Q4 FY11 50.3 10.6 32.2 47.8 30.5 -29.5 True BASE
2012-03-02 51.27 CHEAP FY12E $4.3 Q4 FY11 51.2 10.8 32.2 47.8 32.3 -27.8 True BASE
2012-03-09 49.01 CHEAP FY12E $4.3 Q4 FY11 62.1 20.6 32.2 50.6 38.9 -27.4 True BASE
2012-03-16 51.02 CHEAP FY12E $4.3 Q4 FY11 46.2 10.4 32.2 43.3 33.8 -27.4 True BASE
2012-03-23 49.3 CHEAP FY12E $4.3 Q4 FY11 54.1 16.0 32.2 48.9 38.9 -26.3 True BASE
2012-03-30 49.83 CHEAP FY12E $4.3 Q4 FY11 55.6 19.1 32.2 46.8 37.8 -26.1 True BASE
2012-04-05 48.0 CHEAP FY12E $4.3 Q4 FY11 64.3 26.2 32.2 52.1 43.7 -24.5 True BASE
2012-04-13 46.87 CHEAP FY12E $4.3 Q4 FY11 58.4 21.2 32.2 57.2 47.7 -24.5 True BASE
2012-04-20 47.44 CHEAP FY12E $4.3 Q4 FY11 62.6 22.6 32.2 58.4 46.6 -24.5 True BASE
2012-04-24 48.46 CHEAP FY12E $4.43 Q1 FY12 61.5 19.9 32.2 52.5 43.9 -24.5 True BASE
2012-05-04 45.37 CHEAP FY12E $4.43 Q1 FY12 68.1 26.0 32.2 68.2 54.5 -18.8 True BASE
2012-05-11 44.71 CHEAP FY12E $4.43 Q1 FY12 67.8 24.3 32.2 73.9 57.2 -17.2 True BASE
2012-05-18 42.4 CHEAP FY12E $4.43 Q1 FY12 78.4 28.3 32.2 86.2 66.1 -15.4 True BASE
2012-05-25 43.3 CHEAP FY12E $4.43 Q1 FY12 78.2 29.0 32.2 81.5 62.8 -15.4 True BASE
2012-06-01 40.24 CHEAP FY12E $4.43 Q1 FY12 91.6 36.1 32.2 91.6 75.5 -12.0 True BASE
2012-06-08 41.24 CHEAP FY12E $4.43 Q1 FY12 89.9 38.1 32.2 87.1 71.6 -12.0 True BASE
2012-06-15 39.84 CHEAP FY12E $4.43 Q1 FY12 97.2 48.1 32.2 91.7 78.2 -12.0 True BASE
2012-06-22 38.26 CHEAP FY12E $4.43 Q1 FY12 111.7 59.7 32.2 97.9 86.2 -12.0 True BASE
2012-06-29 39.63 CHEAP FY12E $4.43 Q1 FY12 103.6 54.6 32.2 82.8 80.4 -12.0 True BASE
2012-07-06 39.5 CHEAP FY12E $4.43 Q1 FY12 106.9 55.5 32.2 82.9 81.4 -12.0 True BASE
2012-07-13 38.09 CHEAP FY12E $4.43 Q1 FY12 113.3 63.4 32.2 88.8 88.7 -12.0 True BASE
2012-07-20 39.06 CHEAP FY12E $4.43 Q1 FY12 109.9 60.0 32.2 81.1 84.6 -12.0 True BASE
2012-07-24 41.0 CHEAP FY12E $4.24 Q2 FY12 97.1 43.6 32.2 62.6 76.2 -12.0 True BASE
2012-08-03 44.23 CHEAP FY12E $4.24 Q2 FY12 59.9 16.8 32.2 49.1 63.5 -15.4 True BASE
2012-08-10 46.15 CHEAP FY12E $4.24 Q2 FY12 54.4 12.3 32.2 45.3 56.8 -16.0 True BASE
2012-08-17 46.36 CHEAP FY12E $4.24 Q2 FY12 54.5 12.0 32.2 42.4 56.2 -16.0 True BASE
2012-08-24 46.44 CHEAP FY12E $4.24 Q2 FY12 57.9 12.3 32.2 29.2 56.1 -16.0 True BASE
2012-08-31 44.72 CHEAP FY12E $4.24 Q2 FY12 64.0 16.9 32.2 40.3 62.3 -16.0 True BASE
2012-09-07 47.43 FAIR FY12E $4.24 Q2 FY12 53.3 9.1 32.2 28.0 53.2 -16.0 True BASE
2012-09-14 47.23 FAIR FY12E $4.24 Q2 FY12 49.5 9.6 32.2 27.8 53.9 -16.0 True BASE
2012-09-21 48.13 FAIR FY12E $4.24 Q2 FY12 45.2 2.8 32.2 22.4 50.9 -16.5 True BASE
2012-09-28 47.27 FAIR FY12E $4.24 Q2 FY12 45.6 3.3 32.2 17.9 53.4 -18.9 True BASE
2012-10-05 47.28 FAIR FY12E $4.24 Q2 FY12 40.2 0.9 32.2 22.8 53.2 -21.9 True BASE
2012-10-12 44.97 CHEAP FY12E $4.24 Q2 FY12 38.0 -0.3 32.2 32.2 60.8 -25.8 True BASE
2012-10-19 45.81 CHEAP FY12E $4.24 Q2 FY12 41.0 4.6 32.2 23.5 57.5 -26.6 True BASE
2012-10-26 45.12 CHEAP FY12E $4.24 Q2 FY12 46.7 2.8 32.2 30.9 59.6 -26.6 True BASE
2012-11-01 49.59 FAIR FY12E $4.24 Q3 FY12 44.3 -1.9 32.2 23.4 45.0 -26.6 True BASE
2012-11-09 49.05 FAIR FY12E $4.24 Q3 FY12 47.4 -4.9 32.2 26.8 46.5 -26.6 True BASE
2012-11-16 48.94 FAIR FY12E $4.24 Q3 FY12 44.2 -10.7 32.2 25.2 46.7 -26.6 True BASE
2012-11-23 51.58 FAIR FY12E $4.24 Q3 FY12 39.6 -11.6 32.2 22.3 39.0 -26.6 True BASE
2012-11-30 52.16 FAIR FY12E $4.24 Q3 FY12 37.0 -13.7 32.2 22.7 37.3 -26.6 True BASE
2012-12-07 52.47 FAIR FY12E $4.24 Q3 FY12 39.2 -11.8 32.2 15.4 36.4 -26.6 True BASE
2012-12-14 52.57 FAIR FY12E $4.24 Q3 FY12 30.0 -16.3 32.2 6.9 36.0 -26.6 False BASE
2012-12-21 53.84 FAIR FY12E $4.24 Q3 FY12 35.2 -14.4 32.2 5.0 32.5 -26.6 True BASE
2012-12-28 53.09 FAIR FY12E $4.24 Q3 FY12 37.6 -16.4 32.2 10.1 34.1 -26.6 False BASE
2013-01-04 56.75 FAIR FY12E $4.24 Q3 FY12 26.1 -19.1 32.2 2.3 25.3 -26.6 False BASE
2013-01-11 55.75 FAIR FY12E $4.24 Q3 FY12 25.0 -18.7 32.2 -1.4 27.2 -26.6 False BASE
2013-01-18 56.67 FAIR FY12E $4.24 Q3 FY12 20.4 -20.4 32.2 -5.2 24.7 -26.6 False BASE
2013-01-25 57.52 FAIR FY12E $4.24 Q3 FY12 22.8 -18.4 32.2 -7.7 22.6 -26.6 False BASE
2013-02-01 57.52 FAIR FY12E $4.24 Q3 FY12 16.0 -20.6 32.2 -2.5 22.3 -26.6 False BASE
2013-02-06 59.65 RICH FY13E $4.02 Q4 FY12 23.5 -17.2 32.2 1.4 17.9 -26.6 True BULL
2013-02-15 60.87 RICH FY13E $4.02 Q4 FY12 25.2 -17.5 32.2 -1.4 15.5 -26.6 True BULL
2013-02-22 59.75 RICH FY13E $4.02 Q4 FY12 27.4 -16.4 32.2 6.3 17.7 -26.6 True BULL
2013-03-01 62.66 RICH FY13E $4.02 Q4 FY12 19.1 -24.1 32.2 2.0 12.1 -26.6 True BULL
2013-03-08 63.35 RICH FY13E $4.02 Q4 FY12 13.6 -24.6 32.2 0.8 10.7 -26.6 True BASE
2013-03-15 62.57 RICH FY13E $4.02 Q4 FY12 12.5 -23.7 32.2 6.2 11.9 -26.6 True BASE
2013-03-22 63.27 RICH FY13E $4.02 Q4 FY12 14.2 -25.8 32.2 9.7 10.5 -26.6 True BASE
2013-03-28 61.25 RICH FY13E $4.02 Q4 FY12 15.1 -21.0 32.2 11.8 14.0 -26.6 True BASE
2013-04-05 59.32 RICH FY13E $4.02 Q4 FY12 20.4 -17.4 32.2 11.9 17.4 -26.6 True BASE
2013-04-12 60.3 RICH FY13E $4.02 Q4 FY12 20.2 -16.8 32.2 12.0 15.4 -26.6 True BASE
2013-04-19 56.96 RICH FY13E $4.02 Q4 FY12 27.9 -10.6 32.2 20.7 22.0 -26.6 True BULL
2013-04-26 58.65 RICH FY13E $4.02 Q4 FY12 23.4 -15.1 32.2 18.1 18.3 -26.6 True BASE
2013-04-30 61.41 RICH FY13E $4.03 Q1 FY13 19.0 -16.2 32.2 12.8 12.9 -26.6 True BASE
2013-05-10 64.93 RICH FY13E $4.03 Q1 FY13 17.0 -17.0 32.2 5.1 6.7 -26.6 True BULL
2013-05-17 66.86 RICH FY13E $4.03 Q1 FY13 15.5 -16.2 32.2 0.9 3.7 -26.6 True BULL
2013-05-24 68.23 RICH FY13E $4.03 Q1 FY13 12.8 -20.5 32.2 -2.5 1.6 -26.6 True BULL
2013-05-31 66.06 RICH FY13E $4.03 Q1 FY13 14.3 -19.4 32.2 2.6 4.9 -26.6 True BULL
2013-06-07 65.62 RICH FY13E $4.03 Q1 FY13 15.3 -16.5 32.2 4.6 5.5 -26.6 True BULL
2013-06-14 64.58 RICH FY13E $4.03 Q1 FY13 17.3 -15.9 32.2 3.1 7.1 -26.6 True BULL
2013-06-21 63.96 RICH FY13E $4.03 Q1 FY13 15.9 -21.5 32.2 6.3 8.0 -26.6 True BULL
2013-06-28 65.81 RICH FY13E $4.03 Q1 FY13 9.7 -25.9 32.2 -4.3 4.7 -26.6 True BASE
2013-07-05 67.72 RICH FY13E $4.03 Q1 FY13 5.3 -26.5 32.2 -4.2 1.5 -26.6 True BASE
2013-07-12 68.34 RICH FY13E $4.03 Q1 FY13 1.9 -26.5 32.2 2.6 0.2 -26.6 True BASE
2013-07-19 68.28 RICH FY13E $4.03 Q1 FY13 1.1 -29.0 32.2 1.3 -0.0 -26.6 True BASE
2013-07-26 68.03 RICH FY13E $4.03 Q1 FY13 -4.4 -31.9 32.2 3.9 -0.1 -26.6 True BASE
2013-08-02 66.06 RICH FY13E $3.95 Q2 FY13 -2.2 -29.8 32.2 5.6 2.6 -26.6 True BASE
2013-08-09 65.62 RICH FY13E $3.95 Q2 FY13 -2.7 -30.0 32.2 9.9 3.1 -26.6 True BASE
2013-08-16 65.44 RICH FY13E $3.95 Q2 FY13 -2.2 -33.1 32.2 12.4 3.1 -26.6 True BASE
2013-08-23 66.89 RICH FY13E $3.95 Q2 FY13 -9.2 -32.5 32.2 10.6 0.5 -28.6 True BASE
2013-08-30 63.32 RICH FY13E $3.95 Q2 FY13 -3.5 -30.0 32.2 16.0 5.7 -33.6 True BASE
2013-09-06 65.63 RICH FY13E $3.95 Q2 FY13 -10.0 -30.6 32.2 11.1 1.6 -33.6 True BASE
2013-09-13 67.33 RICH FY13E $3.95 Q2 FY13 -11.3 -31.9 32.2 3.2 -1.2 -33.6 True BASE
2013-09-20 70.57 RICH FY13E $3.95 Q2 FY13 -19.3 -38.3 32.2 -2.2 -6.1 -33.6 True BASE
2013-09-27 69.69 RICH FY13E $3.95 Q2 FY13 -19.7 -38.5 32.2 0.0 -5.3 -34.6 True BASE
2013-10-04 69.05 RICH FY13E $3.95 Q2 FY13 -19.7 -39.8 32.2 2.3 -4.8 -37.0 True BASE
2013-10-11 69.3 RICH FY13E $3.95 Q2 FY13 -15.1 -37.9 32.2 0.2 -5.3 -37.0 True BASE
2013-10-18 68.73 RICH FY13E $3.95 Q2 FY13 -19.7 -40.8 32.2 1.1 -4.7 -37.0 True BASE
2013-10-25 71.64 RICH FY13E $3.89 Q3 FY13 -18.6 -40.9 32.2 -3.0 -8.8 -37.0 True BASE
2013-11-01 70.67 RICH FY13E $3.89 Q3 FY13 -15.8 -38.2 32.2 -5.8 -7.9 -37.0 True BASE
2013-11-08 70.6 RICH FY13E $3.89 Q3 FY13 -13.1 -35.9 32.2 -1.6 -8.2 -37.0 True BASE
2013-11-15 72.3 RICH FY13E $3.89 Q3 FY13 -19.4 -36.2 32.2 -0.0 -10.7 -37.0 True BASE
2013-11-22 73.0 RICH FY13E $3.89 Q3 FY13 -15.4 -35.5 32.2 -1.3 -11.8 -37.0 True BASE
2013-11-29 72.66 RICH FY13E $3.89 Q3 FY13 -14.3 -34.4 32.2 -0.7 -11.7 -37.0 True BASE
2013-12-06 72.42 RICH FY13E $3.89 Q3 FY13 -16.9 -37.0 32.2 3.4 -11.7 -37.0 True BASE
2013-12-13 70.97 RICH FY13E $3.89 Q3 FY13 -22.5 -40.2 32.2 6.1 -10.3 -37.0 True BASE
2013-12-20 75.72 RICH FY13E $3.89 Q3 FY13 -28.8 -43.4 32.2 -1.1 -16.3 -37.4 True BASE
2013-12-27 76.75 RICH FY13E $3.89 Q3 FY13 -25.2 -41.4 32.2 -2.4 -17.8 -37.4 True BASE
2013-12-31 76.12 RICH FY13E $3.89 Q3 FY13 -25.4 -41.3 32.2 -3.4 -17.3 -37.4 True BASE
no 2-year horizon yet: 0 [] []

### What the labels suggest for 2010-2013 (hypotheses only)

- **CHEAP held on 74 of 87 dates.** All 13 misses lie between 2011-01-28 and 2011-04-29, at $104-112 before the split and $52-56 after it, where the P/E was near its own median (41st to 58th percentile) and the
  call rested on a guide 32% above 2010's EPS. Every CHEAP from 2011-05-06 on held, and in 2012 all 38 dates cleared the hurdle.
- **RICH was right in 2013 and wrong in early 2010.** In 2013 all 48 dates lagged SPY, by 11 to 43 points (median two-year return -1%). The first 21 dates of 2010, to 2010-05-28, returned more than SPY every
  time: there RICH compared the price with a guide that the company raised in April, July and October. This continues the 37 failed RICH dates of 2009.
- **FAIR was neutral as a label but poor in 2013:** its five dates, to 2013-02-01, lagged SPY by 18 to 21 points, as every other date of that year did.
- **The distance to the panic floor ranked these dates well** (rank correlation with the two-year return -0.80, with the return over SPY -0.70). The 39 dates under the floor all cleared the hurdle (median +78%); of the 61
  that lay 40% to 100% above it 7 did (median +10%). In 2008-2009 the same correlation was only -0.23, because the floor sank with the EPS guide.
- **The tiers ordered as they should:** BUY +78% (38 of 38 cleared), ACCUMULATE +44%, WATCHLIST +28%, AVOID +15% at the median.
- **The signals did not rank the dates** (proxy composite -0.14 with the return, +0.05 with the return over SPY). They were at their best from April 2010 to October 2011, when CHEAP missed on 13 dates and RICH held on 24.
- **The scenarios were too wide.** Two years later 177 of 209 prices lay nearest the BASE case, 30 BULL, 2 XBULL and none BEAR, although BEAR stood at about -65% a year in EPS from January 2010 on.

**What could be used from this, once tested elsewhere:** for this industrial the calls worked when the EPS guide moved slowly and the price did the moving (2011-07 to 2013-12), and failed when the guide was
rebounding from a trough (April 2009 to May 2010) or priced in a strong year already (January to April 2011). A reader could ask of any CHEAP or RICH which of the two moved. These are overlapping two-year windows on one
stock, effectively three or four independent observations, and they are not evidence for a rule.
