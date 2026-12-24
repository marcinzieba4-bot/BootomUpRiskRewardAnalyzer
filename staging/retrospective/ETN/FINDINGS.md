# ETN retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 990 ETN weekly dates from 2008-01-04 to 2026-12-18 (NYSE: ETN; Eaton Corporation, from 2012-11-30 Eaton Corporation plc). The first two sections cover the 105 dates of 2008-2009, then come the 209 of 2010-2013, the 208 of 2014-2017, the 209 of 2018-2021 and the 259 of 2022-2026, scored the same way; the last section covers all years. They are **labels and hypotheses**: never feed them back into the method or the fact sheet,
and never into another ticker's. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed, on 2026-12-24. The one-line 2026 profile that
`retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today CYCLICAL, risk 1, against DURABLE, risk 2, then) was first seen there and changed nothing. Every date to 2021 has its 6-month, 1-, 2- and 3-year
horizons, with the dividends paid in each; later ones have the horizons that ended by 2026-12-23, the last complete trading day. The 15%/yr hurdle is about +32% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), FAIR should land within 15 points of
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

# 2014-2017

### 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 51 | -8.5% | -32.3% to +16.3% | 0 | 0 | -16.9% | 51 |
| FY13E $3.89 (2014-01-10 to 2014-01-31) | 4 | -28.0% | -32.3% to -25.2% | 0 | 0 | -15.7% | 4 |
| FY14E $4.46 (2014-02-05 to 2014-04-25) | 12 | -10.1% | -19.7% to -6.5% | 0 | 0 | -17.5% | 12 |
| FY14E $4.47 (2014-04-30 to 2014-07-25) | 13 | -12.7% | -22.5% to -7.1% | 0 | 0 | -22.9% | 13 |
| FY14E $4.38 (2014-07-30 to 2014-10-24) | 13 | +3.7% | -3.1% to +16.3% | 0 | 0 | -13.0% | 13 |
| FY14E $4.39 (2014-10-30 to 2014-12-26) | 9 | +4.4% | -2.6% to +14.9% | 0 | 0 | -11.3% | 9 |
| latest print Q3 FY13 (2014-01-10 to 2014-01-31) | 4 | -28.0% | -32.3% to -25.2% | 0 | 0 | -15.7% | 4 |
| latest print Q4 FY13 (2014-02-05 to 2014-04-25) | 12 | -10.1% | -19.7% to -6.5% | 0 | 0 | -17.5% | 12 |
| latest print Q1 FY14 (2014-04-30 to 2014-07-25) | 13 | -12.7% | -22.5% to -7.1% | 0 | 0 | -22.9% | 13 |
| latest print Q2 FY14 (2014-07-30 to 2014-10-24) | 13 | +3.7% | -3.1% to +16.3% | 0 | 0 | -13.0% | 13 |
| latest print Q3 FY14 (2014-10-30 to 2014-12-26) | 9 | +4.4% | -2.6% to +14.9% | 0 | 0 | -11.3% | 9 |
3y (51 dates with one): 0 of 51 cleared, 1 beat SPY; range -3.7% to +43.8%
1y range -24.9 4.4 excess 2y -39.0 -1.6
drawdown -40.5 -35.7

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 43 | +16.7% | +5.0% to +60.8% | 11 | 20 | -2.4% | 23 |
| class FAIR, legacy tier AVOID (2015-09-04 to 2015-10-23) | 4 | +50.1% | +38.5% to +53.0% | 4 | 4 | +32.0% | 2 |
| class FAIR, legacy tier WATCHLIST (2015-09-18 to 2015-12-18) | 6 | +62.1% | +55.9% to +64.3% | 6 | 6 | +42.0% | 0 |
| FY14E $4.39 (2015-01-02 to 2015-01-30) | 5 | +8.0% | +5.4% to +18.7% | 0 | 1 | -5.9% | 4 |
| FY15E $4.84 (2015-02-04 to 2015-04-24) | 12 | +14.0% | +5.0% to +16.7% | 0 | 2 | -4.2% | 10 |
| FY15E $4.74 (2015-04-30 to 2015-07-24) | 13 | +15.8% | +11.2% to +36.1% | 1 | 4 | -3.1% | 9 |
| FY15E $4.44 (2015-07-30 to 2015-10-23) | 13 | +39.9% | +28.6% to +63.9% | 10 | 13 | +29.4% | 2 |
| FY15E $4.18 (2015-10-30 to 2015-12-31) | 10 | +52.7% | +38.1% to +64.3% | 10 | 10 | +36.5% | 0 |
| latest print Q3 FY14 (2015-01-02 to 2015-01-30) | 5 | +8.0% | +5.4% to +18.7% | 0 | 1 | -5.9% | 4 |
| latest print Q4 FY14 (2015-02-04 to 2015-04-24) | 12 | +14.0% | +5.0% to +16.7% | 0 | 2 | -4.2% | 10 |
| latest print Q1 FY15 (2015-04-30 to 2015-07-24) | 13 | +15.8% | +11.2% to +36.1% | 1 | 4 | -3.1% | 9 |
| latest print Q2 FY15 (2015-07-30 to 2015-10-23) | 13 | +39.9% | +28.6% to +63.9% | 10 | 13 | +29.4% | 2 |
| latest print Q3 FY15 (2015-10-30 to 2015-12-31) | 10 | +52.7% | +38.1% to +64.3% | 10 | 10 | +36.5% | 0 |
3y (53 dates with one): 9 of 53 cleared, 23 beat SPY; range +13.6% to +83.7%
1y range -24.3 41.4 excess 2y -10.5 33.8
drawdown -35.7 -12.9

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2016-01-08 to 2016-01-29) | 4 | +83.5% | +76.3% to +85.8% | 4 | 4 | +56.5% | 0 |
| class RICH, legacy tier AVOID (2016-02-04 to 2016-12-30) | 48 | +33.0% | +2.7% to +65.1% | 26 | 18 | +24.6% | 22 |
| FY15E $4.18 (2016-01-08 to 2016-01-29) | 4 | +83.5% | +76.3% to +85.8% | 4 | 4 | +56.5% | 0 |
| FY16E $4.3 (2016-02-04 to 2016-10-28) | 39 | +33.7% | +22.3% to +65.1% | 26 | 18 | +26.1% | 13 |
| FY16E $4.2 (2016-11-02 to 2016-12-30) | 9 | +14.6% | +2.7% to +27.3% | 0 | 0 | +17.8% | 9 |
| latest print Q3 FY15 (2016-01-08 to 2016-01-29) | 4 | +83.5% | +76.3% to +85.8% | 4 | 4 | +56.5% | 0 |
| latest print Q4 FY15 (2016-02-04 to 2016-04-22) | 12 | +44.6% | +30.6% to +65.1% | 11 | 10 | +30.0% | 1 |
| latest print Q1 FY16 (2016-04-29 to 2016-07-29) | 14 | +33.6% | +27.9% to +40.4% | 8 | 5 | +26.8% | 6 |
| latest print Q2 FY16 (2016-08-03 to 2016-10-28) | 13 | +32.8% | +22.3% to +46.7% | 7 | 3 | +23.9% | 6 |
| latest print Q3 FY16 (2016-11-02 to 2016-12-30) | 9 | +14.6% | +2.7% to +27.3% | 0 | 0 | +17.8% | 9 |
3y (52 dates with one): 7 of 52 cleared, 15 beat SPY; range +23.7% to +58.5%
1y range 8.5 48.2 excess 2y -18.3 32.8
drawdown -26.7 -12.9

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +13.8% | +0.7% to +27.2% | 0 | 7 | +4.1% | 45 |
| FY16E $4.2 (2017-01-06 to 2017-01-27) | 4 | +7.7% | +5.4% to +11.3% | 0 | 0 | +15.3% | 4 |
| FY17E $4.45 (2017-02-03 to 2017-04-28) | 13 | +15.2% | +12.0% to +20.6% | 0 | 0 | +6.5% | 13 |
| FY17E $4.6 (2017-05-03 to 2017-12-29) | 35 | +13.4% | +0.7% to +27.2% | 0 | 7 | +1.9% | 28 |
| latest print Q3 FY16 (2017-01-06 to 2017-01-27) | 4 | +7.7% | +5.4% to +11.3% | 0 | 0 | +15.3% | 4 |
| latest print Q4 FY16 (2017-02-03 to 2017-04-28) | 13 | +15.2% | +12.0% to +20.6% | 0 | 0 | +6.5% | 13 |
| latest print Q1 FY17 (2017-05-03 to 2017-07-28) | 13 | +8.1% | +0.7% to +13.6% | 0 | 0 | +0.8% | 13 |
| latest print Q2 FY17 (2017-08-02 to 2017-10-27) | 13 | +13.4% | +7.2% to +21.0% | 0 | 0 | +1.9% | 13 |
| latest print Q3 FY17 (2017-11-01 to 2017-12-29) | 9 | +25.5% | +14.6% to +27.2% | 0 | 7 | +3.8% | 2 |
3y (52 dates with one): 12 of 52 cleared, 26 beat SPY; range +6.6% to +71.7%
1y range -12.7 27.1 excess 2y -21.0 4.0
drawdown -26.7 -26.7
landing {'BASE': 65, 'BULL': 143}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "CYCLICAL", "reviewed": "2026-09-22", "risk": 1, "why": "Eaton: electrical equipment; AI data-center '}
2014-01-10 76.32 RICH FY13E $3.89 Q3 FY13 -30.1 -38.7 32.2 -3.5 -18.1 -38.1 True BASE
2014-01-17 76.85 RICH FY13E $3.89 Q3 FY13 -32.3 -39.0 32.2 -3.7 -19.0 -39.8 True BASE
2014-01-24 73.13 RICH FY13E $3.89 Q3 FY13 -28.0 -39.0 32.2 3.4 -15.3 -40.2 True BASE
2014-01-31 73.09 RICH FY13E $3.89 Q3 FY13 -25.2 -38.4 32.2 5.1 -15.7 -40.5 True BASE
2014-02-05 69.1 RICH FY14E $4.46 Q4 FY13 -14.9 -26.8 32.2 10.9 -11.2 -40.5 True BASE
2014-02-14 72.72 RICH FY14E $4.46 Q4 FY13 -19.7 -25.5 32.2 7.9 -16.2 -40.5 True BASE
2014-02-21 73.5 RICH FY14E $4.46 Q4 FY13 -18.1 -26.9 32.2 6.6 -17.4 -40.5 True BASE
2014-02-28 74.71 RICH FY14E $4.46 Q4 FY13 -17.8 -26.8 32.2 5.0 -19.1 -40.5 True BASE
2014-03-07 76.15 RICH FY14E $4.46 Q4 FY13 -16.9 -27.7 32.2 2.5 -21.0 -40.5 True BASE
2014-03-14 71.27 RICH FY14E $4.46 Q4 FY13 -9.2 -23.2 32.2 10.0 -15.8 -40.5 True BASE
2014-03-21 72.65 RICH FY14E $4.46 Q4 FY13 -6.5 -20.9 32.2 8.1 -17.5 -40.5 True BASE
2014-03-28 74.23 RICH FY14E $4.46 Q4 FY13 -10.1 -24.2 32.2 7.6 -19.4 -40.5 True BASE
2014-04-04 75.57 RICH FY14E $4.46 Q4 FY13 -11.5 -26.6 32.2 7.8 -21.0 -40.5 True BASE
2014-04-11 70.92 RICH FY14E $4.46 Q4 FY13 -8.5 -25.5 32.2 15.5 -16.0 -40.5 True BASE
2014-04-17 73.82 RICH FY14E $4.46 Q4 FY13 -9.1 -25.1 32.2 9.5 -19.5 -40.5 True BASE
2014-04-25 73.95 RICH FY14E $4.46 Q4 FY13 -10.1 -26.5 32.2 12.3 -19.8 -40.5 True BASE
2014-04-30 72.64 RICH FY14E $4.47 Q1 FY14 -7.1 -21.0 32.2 13.1 -18.5 -40.5 True BASE
2014-05-09 71.62 RICH FY14E $4.47 Q1 FY14 -9.3 -23.2 32.2 16.5 -17.6 -40.5 True BASE
2014-05-16 72.21 RICH FY14E $4.47 Q1 FY14 -8.2 -22.6 32.2 16.2 -18.6 -40.5 True BASE
2014-05-23 73.72 RICH FY14E $4.47 Q1 FY14 -12.7 -24.8 32.2 14.4 -20.6 -40.5 True BASE
2014-05-30 73.69 RICH FY14E $4.47 Q1 FY14 -10.5 -23.9 32.2 14.5 -20.8 -40.5 True BASE
2014-06-06 74.89 RICH FY14E $4.47 Q1 FY14 -10.5 -23.0 32.2 10.8 -22.4 -40.5 True BASE
2014-06-13 75.16 RICH FY14E $4.47 Q1 FY14 -13.6 -25.2 32.2 10.1 -22.9 -40.5 True BASE
2014-06-20 77.56 RICH FY14E $4.47 Q1 FY14 -14.1 -24.5 32.2 7.9 -25.5 -40.5 True BASE
2014-06-27 77.26 RICH FY14E $4.47 Q1 FY14 -22.5 -28.7 32.2 7.5 -25.5 -40.5 True BASE
2014-07-03 78.29 RICH FY14E $4.47 Q1 FY14 -17.5 -27.7 32.2 8.6 -26.7 -40.5 True BASE
2014-07-11 77.82 RICH FY14E $4.47 Q1 FY14 -14.3 -27.1 32.2 11.9 -26.4 -40.5 True BASE
2014-07-18 78.57 RICH FY14E $4.47 Q1 FY14 -13.7 -27.4 32.2 10.6 -27.1 -39.8 True BASE
2014-07-25 77.47 RICH FY14E $4.47 Q1 FY14 -12.5 -26.3 32.2 11.0 -26.1 -39.0 True BASE
2014-07-30 69.9 RICH FY14E $4.38 Q2 FY14 -3.1 -17.6 32.2 21.7 -18.0 -35.7 True BASE
2014-08-08 67.71 RICH FY14E $4.38 Q2 FY14 3.7 -13.5 32.2 17.8 -15.2 -35.7 True BASE
2014-08-15 68.11 RICH FY14E $4.38 Q2 FY14 5.8 -10.5 32.2 16.1 -15.5 -35.7 True BASE
2014-08-22 69.81 RICH FY14E $4.38 Q2 FY14 3.3 -10.7 32.2 12.7 -17.3 -35.7 True BASE
2014-08-29 69.81 RICH FY14E $4.38 Q2 FY14 3.3 -9.7 32.2 10.7 -16.9 -35.7 True BASE
2014-09-05 69.17 RICH FY14E $4.38 Q2 FY14 4.0 -8.8 32.2 12.6 -15.9 -35.7 True BASE
2014-09-12 67.09 RICH FY14E $4.38 Q2 FY14 3.4 -9.4 32.2 21.3 -13.0 -35.7 True BASE
2014-09-19 66.37 RICH FY14E $4.38 Q2 FY14 1.9 -8.7 32.2 26.3 -11.8 -35.7 True BASE
2014-09-26 65.31 RICH FY14E $4.38 Q2 FY14 3.0 -9.5 32.2 28.4 -10.1 -35.7 True BASE
2014-10-03 63.15 RICH FY14E $4.38 Q2 FY14 11.3 -2.9 32.2 33.4 -6.6 -35.7 True BASE
2014-10-10 58.92 RICH FY14E $4.38 Q2 FY14 16.3 -1.6 32.2 43.8 0.5 -35.7 True BASE
2014-10-17 61.44 RICH FY14E $4.38 Q2 FY14 9.9 -7.3 32.2 38.1 -3.3 -35.7 True BASE
2014-10-24 63.06 RICH FY14E $4.38 Q2 FY14 7.5 -6.3 32.2 36.9 -5.4 -35.7 True BASE
2014-10-30 66.77 RICH FY14E $4.39 Q3 FY14 0.0 -10.9 32.2 28.8 -10.4 -35.7 True BASE
2014-11-07 69.17 RICH FY14E $4.39 Q3 FY14 -2.6 -11.6 32.2 24.4 -13.4 -35.7 True BASE
2014-11-14 66.94 RICH FY14E $4.39 Q3 FY14 6.9 -3.4 32.2 25.1 -10.2 -35.7 True BASE
2014-11-21 68.39 RICH FY14E $4.39 Q3 FY14 2.4 -8.3 32.2 21.6 -11.8 -35.7 True BASE
2014-11-28 67.83 RICH FY14E $4.39 Q3 FY14 3.9 -6.7 32.2 23.4 -10.9 -35.7 True BASE
2014-12-05 69.41 RICH FY14E $4.39 Q3 FY14 4.4 -5.9 32.2 17.9 -12.7 -35.7 True BASE
2014-12-12 64.72 RICH FY14E $4.39 Q3 FY14 14.9 -2.0 32.2 30.8 -5.8 -35.7 True BULL
2014-12-19 69.16 RICH FY14E $4.39 Q3 FY14 4.5 -8.9 32.2 21.1 -11.4 -35.7 True BASE
2014-12-26 69.43 RICH FY14E $4.39 Q3 FY14 4.8 -7.7 32.2 21.3 -11.3 -35.7 True BASE
2015-01-02 67.93 RICH FY14E $4.39 Q3 FY14 5.4 -7.7 32.2 26.2 -9.0 -35.7 True BASE
2015-01-09 66.06 RICH FY14E $4.39 Q3 FY14 8.0 -7.1 32.2 34.5 -5.9 -35.7 True BASE
2015-01-16 64.59 RICH FY14E $4.39 Q3 FY14 13.2 -3.7 32.2 39.7 -3.2 -35.7 True BULL
2015-01-23 67.01 RICH FY14E $4.39 Q3 FY14 7.8 -6.8 32.2 37.3 -6.2 -35.7 True BASE
2015-01-30 63.09 RICH FY14E $4.39 Q3 FY14 18.7 0.2 32.2 45.2 0.3 -35.7 False BULL
2015-02-04 68.48 RICH FY15E $4.84 Q4 FY14 9.1 -7.6 32.2 34.3 -7.2 -35.7 True BASE
2015-02-13 72.55 RICH FY15E $4.84 Q4 FY14 5.7 -9.4 32.2 22.3 -11.9 -35.7 True BASE
2015-02-20 72.51 RICH FY15E $4.84 Q4 FY14 5.0 -10.5 32.2 22.2 -11.5 -35.7 True BASE
2015-02-27 71.01 RICH FY15E $4.84 Q4 FY14 8.2 -8.5 32.2 25.1 -9.2 -35.7 True BASE
2015-03-06 68.17 RICH FY15E $4.84 Q4 FY14 12.0 -6.7 32.2 28.0 -5.0 -35.7 True BASE
2015-03-13 66.64 RICH FY15E $4.84 Q4 FY14 16.0 -3.8 32.2 32.5 -2.4 -35.7 True BASE
2015-03-20 68.48 RICH FY15E $4.84 Q4 FY14 13.8 -3.0 32.2 28.7 -4.7 -35.7 True BASE
2015-03-27 66.7 RICH FY15E $4.84 Q4 FY14 15.8 -2.1 32.2 30.0 -1.9 -35.7 True BASE
2015-04-02 67.68 RICH FY15E $4.84 Q4 FY14 16.3 -2.2 32.2 25.1 -3.0 -35.7 True BASE
2015-04-10 68.69 RICH FY15E $4.84 Q4 FY14 16.7 0.4 32.2 23.1 -4.0 -35.7 False BASE
2015-04-17 69.11 RICH FY15E $4.84 Q4 FY14 14.0 -3.0 32.2 22.9 -4.2 -35.7 True BASE
2015-04-24 68.58 RICH FY15E $4.84 Q4 FY14 16.7 0.4 32.2 20.9 -3.2 -35.7 False BASE
2015-04-30 68.73 RICH FY15E $4.74 Q1 FY15 15.8 -2.6 32.2 18.5 -3.1 -35.7 True BULL
2015-05-08 72.1 RICH FY15E $4.74 Q1 FY15 12.8 -4.6 32.2 13.6 -7.1 -35.7 True BULL
2015-05-15 73.32 RICH FY15E $4.74 Q1 FY15 11.2 -6.1 32.2 14.3 -8.3 -35.7 True BULL
2015-05-22 73.09 RICH FY15E $4.74 Q1 FY15 12.6 -4.0 32.2 18.0 -7.5 -35.3 True BULL
2015-05-29 71.59 RICH FY15E $4.74 Q1 FY15 14.7 -3.9 32.2 17.4 -5.2 -35.1 True BULL
2015-06-05 71.75 RICH FY15E $4.74 Q1 FY15 13.4 -7.2 32.2 20.6 -5.0 -34.9 True BULL
2015-06-12 71.88 RICH FY15E $4.74 Q1 FY15 11.8 -8.3 32.2 21.7 -4.8 -34.2 True BULL
2015-06-19 70.2 RICH FY15E $4.74 Q1 FY15 17.7 -2.6 32.2 21.5 -2.1 -32.8 True BULL
2015-06-26 68.28 RICH FY15E $4.74 Q1 FY15 19.1 -1.1 32.2 21.0 1.1 -30.8 True BULL
2015-07-02 67.41 RICH FY15E $4.74 Q1 FY15 22.3 1.3 32.2 21.7 2.9 -29.9 False BULL
2015-07-10 65.77 RICH FY15E $4.74 Q1 FY15 29.2 8.1 32.2 29.9 6.0 -28.8 False BULL
2015-07-17 65.11 RICH FY15E $4.74 Q1 FY15 30.2 10.4 32.2 30.4 7.6 -27.6 False BULL
2015-07-24 61.15 RICH FY15E $4.74 Q1 FY15 36.1 13.1 32.2 38.3 15.1 -23.5 False BULL
2015-07-30 61.08 RICH FY15E $4.44 Q2 FY15 35.0 13.6 32.2 41.5 15.7 -23.0 False BULL
2015-08-07 59.85 RICH FY15E $4.44 Q2 FY15 31.4 7.8 32.2 48.9 18.4 -23.0 False BULL
2015-08-14 59.96 RICH FY15E $4.44 Q2 FY15 28.6 6.6 32.2 44.6 18.4 -21.6 False BULL
2015-08-21 56.69 RICH FY15E $4.44 Q2 FY15 33.7 6.3 32.2 56.3 25.4 -19.1 False BULL
2015-08-28 57.05 RICH FY15E $4.44 Q2 FY15 31.6 4.3 32.2 58.0 24.7 -19.1 False BULL
2015-09-04 55.05 FAIR FY15E $4.44 Q2 FY15 38.5 5.2 32.2 62.3 29.4 -19.1 True BULL
2015-09-11 55.72 FAIR FY15E $4.44 Q2 FY15 39.9 8.7 32.2 64.4 28.0 -19.1 True BULL
2015-09-18 52.93 FAIR FY15E $4.44 Q2 FY15 55.9 23.4 32.2 76.6 35.2 -19.1 False BULL
2015-09-25 51.92 FAIR FY15E $4.44 Q2 FY15 58.3 24.4 32.2 80.5 38.4 -19.1 False BULL
2015-10-02 51.4 FAIR FY15E $4.44 Q2 FY15 59.9 25.7 32.2 83.7 40.3 -19.1 False BULL
2015-10-09 54.82 FAIR FY15E $4.44 Q2 FY15 50.1 19.4 32.2 66.9 32.0 -19.1 False BULL
2015-10-16 51.15 FAIR FY15E $4.44 Q2 FY15 63.9 33.8 32.2 69.7 42.0 -19.1 False BULL
2015-10-23 54.31 FAIR FY15E $4.44 Q2 FY15 53.0 25.2 32.2 47.4 34.3 -19.1 False BULL
2015-10-30 55.91 RICH FY15E $4.18 Q3 FY15 50.0 22.1 32.2 37.5 31.0 -19.1 False BULL
2015-11-06 57.22 RICH FY15E $4.18 Q3 FY15 45.0 17.4 32.2 42.0 28.7 -19.1 False BULL
2015-11-13 54.11 RICH FY15E $4.18 Q3 FY15 52.7 20.6 32.2 44.7 36.5 -19.1 False BULL
2015-11-20 57.59 RICH FY15E $4.18 Q3 FY15 39.6 11.8 32.2 37.1 28.7 -19.1 False BULL
2015-11-27 58.1 RICH FY15E $4.18 Q3 FY15 38.1 9.5 32.2 40.0 27.8 -19.1 False BULL
2015-12-04 56.05 RICH FY15E $4.18 Q3 FY15 44.7 14.3 32.2 44.5 32.8 -15.7 False BULL
2015-12-11 50.87 FAIR FY15E $4.18 Q3 FY15 62.1 25.6 32.2 51.2 46.7 -12.9 False BULL
2015-12-18 49.74 FAIR FY15E $4.18 Q3 FY15 64.3 25.6 32.2 50.5 50.4 -12.9 False BULL
2015-12-24 53.25 RICH FY15E $4.18 Q3 FY15 54.3 19.7 32.2 33.1 40.8 -12.9 False BULL
2015-12-31 52.04 RICH FY15E $4.18 Q3 FY15 60.8 25.3 32.2 42.7 44.4 -12.9 False BULL
2016-01-08 49.17 FAIR FY15E $4.18 Q3 FY15 76.3 28.8 32.2 50.9 53.3 -12.9 False BULL
2016-01-15 47.86 FAIR FY15E $4.18 Q3 FY15 85.8 32.8 32.2 58.5 58.0 -12.9 False BULL
2016-01-22 48.51 FAIR FY15E $4.18 Q3 FY15 83.5 30.3 32.2 57.6 56.5 -12.9 False BULL
2016-01-29 50.51 FAIR FY15E $4.18 Q3 FY15 78.7 26.9 32.2 52.7 50.9 -12.9 False BULL
2016-02-04 54.36 RICH FY16E $4.3 Q4 FY15 65.1 16.5 32.2 52.9 40.7 -12.9 False BULL
2016-02-12 54.2 RICH FY16E $4.3 Q4 FY15 60.0 12.8 32.2 52.5 41.5 -12.9 False BULL
2016-02-19 56.01 RICH FY16E $4.3 Q4 FY15 56.2 9.1 32.2 51.4 37.3 -12.9 False BULL
2016-02-26 57.27 RICH FY16E $4.3 Q4 FY15 51.8 4.6 32.2 51.0 34.6 -12.9 False BULL
2016-03-04 57.95 RICH FY16E $4.3 Q4 FY15 44.6 5.7 32.2 49.7 33.3 -12.9 False BULL
2016-03-11 60.13 RICH FY16E $4.3 Q4 FY15 46.2 4.1 32.2 43.8 28.7 -12.9 False BULL
2016-03-18 63.47 RICH FY16E $4.3 Q4 FY15 35.1 -3.7 32.2 39.0 22.2 -12.9 False BULL
2016-03-24 62.37 RICH FY16E $4.3 Q4 FY15 33.0 1.3 32.2 36.5 24.6 -12.9 False BULL
2016-04-01 63.66 RICH FY16E $4.3 Q4 FY15 33.0 1.3 32.2 38.8 22.3 -12.9 False BULL
2016-04-08 59.91 RICH FY16E $4.3 Q4 FY15 34.8 3.2 32.2 49.9 30.0 -13.5 False BULL
2016-04-15 62.83 RICH FY16E $4.3 Q4 FY15 30.6 -1.6 32.2 42.8 24.0 -13.6 True BULL
2016-04-22 62.99 RICH FY16E $4.3 Q4 FY15 33.1 1.0 32.2 44.6 23.9 -13.6 False BULL
2016-04-29 63.27 RICH FY16E $4.3 Q1 FY16 27.9 -5.8 32.2 42.5 23.3 -13.6 True BULL
2016-05-06 61.3 RICH FY16E $4.3 Q1 FY16 30.1 -3.8 32.2 44.1 27.2 -17.1 True BULL
2016-05-13 60.87 RICH FY16E $4.3 Q1 FY16 33.6 -4.2 32.2 39.3 28.1 -17.1 False BULL
2016-05-20 59.8 RICH FY16E $4.3 Q1 FY16 39.5 2.9 32.2 41.6 30.4 -17.1 False BULL
2016-05-27 61.63 RICH FY16E $4.3 Q1 FY16 34.9 1.0 32.2 35.8 26.6 -17.1 False BULL
2016-06-03 61.45 RICH FY16E $4.3 Q1 FY16 33.1 -1.5 32.2 32.9 26.9 -17.1 False BULL
2016-06-10 61.62 RICH FY16E $4.3 Q1 FY16 38.3 1.4 32.2 38.9 26.7 -17.1 False BULL
2016-06-17 61.62 RICH FY16E $4.3 Q1 FY16 36.5 -2.3 32.2 36.2 26.8 -17.1 False BULL
2016-06-24 58.03 RICH FY16E $4.3 Q1 FY16 40.4 0.5 32.2 52.6 34.7 -17.1 False BULL
2016-07-01 60.27 RICH FY16E $4.3 Q1 FY16 32.1 -1.7 32.2 48.4 29.6 -17.1 True BULL
2016-07-08 61.92 RICH FY16E $4.3 Q1 FY16 30.6 -3.4 32.2 41.4 26.1 -17.1 True BULL
2016-07-15 63.83 RICH FY16E $4.3 Q1 FY16 29.4 -4.5 32.2 36.3 22.2 -17.1 True BULL
2016-07-22 63.38 RICH FY16E $4.3 Q1 FY16 30.2 -3.0 32.2 35.4 23.0 -17.1 True BULL
2016-07-29 63.41 RICH FY16E $4.3 Q1 FY16 34.7 0.7 32.2 37.8 23.0 -17.1 False BULL
2016-08-03 64.24 RICH FY16E $4.3 Q2 FY16 33.7 -2.0 32.2 33.4 21.6 -17.1 False BULL
2016-08-12 67.21 RICH FY16E $4.3 Q2 FY16 26.2 -7.8 32.2 25.5 16.5 -17.1 True BULL
2016-08-19 67.66 RICH FY16E $4.3 Q2 FY16 26.1 -8.8 32.2 26.5 15.9 -17.1 True BULL
2016-08-26 67.32 RICH FY16E $4.3 Q2 FY16 27.7 -9.0 32.2 23.7 16.8 -17.1 True BULL
2016-09-02 67.54 RICH FY16E $4.3 Q2 FY16 29.4 -7.9 32.2 29.0 16.8 -17.1 True BULL
2016-09-09 63.57 RICH FY16E $4.3 Q2 FY16 38.6 -0.7 32.2 43.6 24.4 -17.1 False BULL
2016-09-16 62.35 RICH FY16E $4.3 Q2 FY16 46.7 6.4 32.2 49.0 27.2 -17.1 False BULL
2016-09-23 63.31 RICH FY16E $4.3 Q2 FY16 46.6 6.8 32.2 42.7 25.6 -17.1 False BULL
2016-09-30 65.71 RICH FY16E $4.3 Q2 FY16 38.5 -0.4 32.2 36.3 21.3 -17.1 False BULL
2016-10-07 64.48 RICH FY16E $4.3 Q2 FY16 41.1 2.7 32.2 31.4 23.9 -17.1 False BULL
2016-10-14 63.3 RICH FY16E $4.3 Q2 FY16 32.8 -1.3 32.2 37.9 26.4 -17.1 False BULL
2016-10-21 63.71 RICH FY16E $4.3 Q2 FY16 28.0 -5.6 32.2 41.1 25.6 -17.1 True BULL
2016-10-28 62.38 RICH FY16E $4.3 Q2 FY16 22.3 -7.1 32.2 50.1 28.0 -20.5 True BULL
2016-11-02 60.88 RICH FY16E $4.2 Q3 FY16 27.3 -7.0 32.2 57.3 30.9 -20.5 True BULL
2016-11-11 67.31 RICH FY16E $4.2 Q3 FY16 14.6 -18.3 32.2 46.2 18.3 -20.5 True BULL
2016-11-18 64.15 RICH FY16E $4.2 Q3 FY16 21.5 -8.2 32.2 51.7 24.0 -20.5 True BULL
2016-11-25 66.81 RICH FY16E $4.2 Q3 FY16 16.5 -6.8 32.2 47.7 19.0 -20.5 True BULL
2016-12-02 67.76 RICH FY16E $4.2 Q3 FY16 19.0 -10.9 32.2 45.4 17.3 -20.5 True BULL
2016-12-09 69.53 RICH FY16E $4.2 Q3 FY16 7.8 -12.9 32.2 42.8 14.3 -20.5 True BULL
2016-12-16 68.06 RICH FY16E $4.2 Q3 FY16 9.2 -10.3 32.2 47.9 16.6 -20.5 True BULL
2016-12-23 68.26 RICH FY16E $4.2 Q3 FY16 2.7 -8.3 32.2 49.0 16.0 -25.0 True BULL
2016-12-30 67.09 RICH FY16E $4.2 Q3 FY16 7.3 -8.0 32.2 51.3 17.8 -26.7 True BULL
2017-01-06 68.01 RICH FY16E $4.2 Q3 FY16 6.2 -9.2 32.2 49.8 15.9 -26.7 True BULL
2017-01-13 68.66 RICH FY16E $4.2 Q3 FY16 7.7 -10.7 32.2 47.7 14.4 -26.7 True BULL
2017-01-20 67.93 RICH FY16E $4.2 Q3 FY16 11.3 -10.6 32.2 50.5 15.3 -26.7 True BULL
2017-01-27 70.95 RICH FY16E $4.2 Q3 FY16 5.4 -15.0 32.2 42.6 10.0 -26.7 True BULL
2017-02-03 70.22 RICH FY17E $4.45 Q4 FY16 14.2 -7.9 32.2 45.3 10.8 -26.7 True BULL
2017-02-10 71.0 RICH FY17E $4.45 Q4 FY16 12.0 -9.1 32.2 54.2 9.4 -26.7 True BULL
2017-02-17 71.63 RICH FY17E $4.45 Q4 FY16 15.1 -7.1 32.2 53.7 8.3 -26.7 True BULL
2017-02-24 72.39 RICH FY17E $4.45 Q4 FY16 16.7 -5.4 32.2 49.5 7.1 -26.7 True BULL
2017-03-03 71.93 RICH FY17E $4.45 Q4 FY16 15.9 -5.9 32.2 37.4 7.8 -26.7 True BULL
2017-03-10 72.49 RICH FY17E $4.45 Q4 FY16 14.8 -4.8 32.2 31.1 7.0 -26.7 True BULL
2017-03-17 73.25 RICH FY17E $4.45 Q4 FY16 15.2 -7.7 32.2 9.8 5.8 -26.7 True BULL
2017-03-24 72.84 RICH FY17E $4.45 Q4 FY16 13.7 -10.0 32.2 6.9 6.5 -26.7 True BULL
2017-03-31 74.15 RICH FY17E $4.45 Q4 FY16 13.8 -10.3 32.2 14.6 4.6 -26.7 True BULL
2017-04-07 74.57 RICH FY17E $4.45 Q4 FY16 16.8 -10.2 32.2 11.1 4.1 -26.7 True BULL
2017-04-13 73.51 RICH FY17E $4.45 Q4 FY16 19.3 -9.8 32.2 15.7 5.8 -26.7 True BULL
2017-04-21 73.85 RICH FY17E $4.45 Q4 FY16 20.6 -7.4 32.2 13.2 5.4 -26.7 True BULL
2017-04-28 75.64 RICH FY17E $4.45 Q4 FY16 15.8 -11.7 32.2 18.7 3.2 -26.7 True BULL
2017-05-03 76.33 RICH FY17E $4.6 Q1 FY17 13.6 -13.9 32.2 15.5 2.4 -26.7 True BULL
2017-05-12 76.68 RICH FY17E $4.6 Q1 FY17 11.4 -13.4 32.2 9.0 2.1 -26.7 True BULL
2017-05-19 78.01 RICH FY17E $4.6 Q1 FY17 6.0 -18.2 32.2 6.6 0.4 -26.7 True BULL
2017-05-26 77.56 RICH FY17E $4.6 Q1 FY17 4.9 -16.3 32.2 14.4 1.0 -26.7 True BULL
2017-06-02 77.88 RICH FY17E $4.6 Q1 FY17 0.7 -16.2 32.2 18.7 0.5 -26.7 True BULL
2017-06-09 75.74 RICH FY17E $4.6 Q1 FY17 9.6 -12.7 32.2 35.0 3.3 -26.7 True BULL
2017-06-16 76.8 RICH FY17E $4.6 Q1 FY17 7.2 -15.7 32.2 24.7 1.9 -26.7 True BULL
2017-06-23 76.88 RICH FY17E $4.6 Q1 FY17 13.4 -11.8 32.2 22.2 1.9 -26.7 True BULL
2017-06-30 77.83 RICH FY17E $4.6 Q1 FY17 12.1 -13.4 32.2 21.2 0.8 -26.7 True BULL
2017-07-07 79.36 RICH FY17E $4.6 Q1 FY17 8.1 -19.5 32.2 18.7 -1.0 -26.7 True BULL
2017-07-14 80.61 RICH FY17E $4.6 Q1 FY17 5.6 -21.0 32.2 20.9 -2.5 -26.7 True BULL
2017-07-21 78.97 RICH FY17E $4.6 Q1 FY17 6.1 -18.4 32.2 27.1 -0.4 -26.7 True BULL
2017-07-28 78.43 RICH FY17E $4.6 Q1 FY17 9.0 -17.5 32.2 27.7 0.4 -26.7 True BULL
2017-08-02 74.1 RICH FY17E $4.6 Q2 FY17 12.5 -10.0 32.2 34.1 6.2 -26.7 True BULL
2017-08-11 71.48 RICH FY17E $4.6 Q2 FY17 16.2 -7.5 32.2 51.7 10.0 -26.7 True BULL
2017-08-18 71.2 RICH FY17E $4.6 Q2 FY17 14.3 -9.0 32.2 51.2 10.4 -26.7 True BULL
2017-08-25 70.7 RICH FY17E $4.6 Q2 FY17 14.1 -6.6 32.2 55.3 11.1 -26.7 True BULL
2017-09-01 71.63 RICH FY17E $4.6 Q2 FY17 18.3 -3.8 32.2 54.1 9.5 -26.7 True BULL
2017-09-08 72.14 RICH FY17E $4.6 Q2 FY17 21.0 -4.1 32.2 48.9 8.6 -26.7 True BULL
2017-09-15 76.91 RICH FY17E $4.6 Q2 FY17 19.0 -5.5 32.2 42.8 1.9 -26.7 True BULL
2017-09-22 78.1 RICH FY17E $4.6 Q2 FY17 12.2 -11.6 32.2 36.1 0.3 -26.7 True BULL
2017-09-29 76.79 RICH FY17E $4.6 Q2 FY17 13.4 -8.4 32.2 40.8 1.9 -26.7 True BULL
2017-10-06 77.75 RICH FY17E $4.6 Q2 FY17 7.2 -12.6 32.2 43.3 0.5 -26.7 True BULL
2017-10-13 78.53 RICH FY17E $4.6 Q2 FY17 8.8 -11.6 32.2 45.9 -0.6 -26.7 True BULL
2017-10-20 78.93 RICH FY17E $4.6 Q2 FY17 9.7 -10.2 32.2 46.6 -1.1 -26.7 True BULL
2017-10-27 79.77 RICH FY17E $4.6 Q2 FY17 12.4 -8.7 32.2 40.9 -1.8 -26.7 True BULL
2017-11-01 81.51 RICH FY17E $4.6 Q3 FY17 14.6 -8.4 32.2 35.9 -3.6 -26.7 True BULL
2017-11-10 77.92 RICH FY17E $4.6 Q3 FY17 23.7 -0.1 32.2 56.5 1.3 -26.7 True BULL
2017-11-17 75.64 RICH FY17E $4.6 Q3 FY17 26.9 1.9 32.2 62.8 4.9 -26.7 False BULL
2017-11-24 75.92 RICH FY17E $4.6 Q3 FY17 25.0 1.5 32.2 71.7 4.9 -26.7 False BULL
2017-12-01 77.7 RICH FY17E $4.6 Q3 FY17 24.4 1.6 32.2 64.5 2.9 -26.7 False BULL
2017-12-08 77.29 RICH FY17E $4.6 Q3 FY17 25.8 3.3 32.2 61.7 3.8 -26.7 False BULL
2017-12-15 77.29 RICH FY17E $4.6 Q3 FY17 26.5 4.0 32.2 59.9 4.4 -26.7 False BULL
2017-12-22 77.51 RICH FY17E $4.6 Q3 FY17 27.2 3.3 32.2 59.6 4.8 -26.7 False BULL
2017-12-29 79.01 RICH FY17E $4.6 Q3 FY17 25.5 0.5 32.2 57.2 3.4 -26.7 False BULL
no 2-year horizon yet: 0 [] []

### What the labels suggest for 2014-2017 (hypotheses only)

- **RICH held on 141 of 194 dates, all but one of the first 56 among them.** From 2014-01-10 to 2015-01-23 every RICH lagged SPY, by 2 to 39 points; from 2016-10-21 to 2017-11-10 all 56 did, by up to 21.
- **It failed around the low.** Between 2015-07-02 and 2016-04-08, at $48-67, every date but two FAIR ones missed its call, on the upside each time. The 14 FAIR dates returned 39% to 86% over two years, and all cleared the hurdle.
- **The label hardly varied, so it says little.** With 194 of 208 dates RICH, the calls ran like "always RICH". BEAR at -65% a year (2008 to 2009) kept every date from being CHEAP, also at $47.86 in January 2016, at the 12th
  percentile of its own P/E range.
- **The P/E percentile ranked the dates far better than the class** (rank correlation with the two-year return -0.87, with the return over SPY -0.88; the distance to the panic floor -0.72 and -0.81). Below the 40th percentile 24
  of 25 dates cleared the hurdle and all 25 beat SPY; from the 60th up 2 of 126 cleared and 7 beat it. In 2010-2013 the floor distance ranked the dates in the same direction.
- **The signals did not help:** the proxy composite has -0.24 with the return, organic sales growth -0.70. The best quarters came before the weakest returns, and the reverse.
- **The scenarios were too wide again:** two years later 143 of 208 prices lay nearest BULL, 65 BASE, none BEAR or XBULL.
- **The sensitivity without 2009 in the growth rules** would have called 21 of these dates CHEAP, all between 2015-02-04 and 2016-02-19. That was computed before any outcome. It is not a reason to change the rule: any change means a new method version and a full
  re-run across tickers.

**What could be used from this, once tested elsewhere:** for a cyclical-looking industrial whose guide moves by a few per cent a year, the price's place in its own ten-year P/E range said more than the class, while one recession year in the
window fixed the bear case. A reader could look at the percentile and the robustness line first when the label has not changed for a year. These are overlapping two-year windows on one stock, effectively two or three independent
observations, and they are not evidence for a rule.

# 2018-2021

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-14) | 50 | +23.5% | -20.7% to +72.9% | 11 | 36 | +8.3% | 13 |
| class FAIR, legacy tier AVOID (2018-12-21 to 2018-12-28) | 2 | +84.9% | +80.9% to +84.9% | 2 | 2 | +44.1% | 0 |
| FY17E $4.6 (2018-01-05 to 2018-01-26) | 4 | +18.9% | +16.8% to +22.0% | 0 | 1 | -1.0% | 3 |
| FY18E $5.1 (2018-02-02 to 2018-04-27) | 13 | +7.5% | -20.7% to +32.7% | 1 | 8 | +7.2% | 5 |
| FY18E $5.2 (2018-05-02 to 2018-07-27) | 13 | +18.5% | +5.1% to +25.0% | 0 | 9 | +10.8% | 3 |
| FY18E $5.3 (2018-08-01 to 2018-10-26) | 13 | +29.2% | +15.7% to +56.2% | 3 | 11 | +6.6% | 2 |
| FY18E $5.35 (2018-10-31 to 2018-12-28) | 9 | +69.5% | +51.8% to +84.9% | 9 | 9 | +28.8% | 0 |
| latest print Q3 FY17 (2018-01-05 to 2018-01-26) | 4 | +18.9% | +16.8% to +22.0% | 0 | 1 | -1.0% | 3 |
| latest print Q4 FY17 (2018-02-02 to 2018-04-27) | 13 | +7.5% | -20.7% to +32.7% | 1 | 8 | +7.2% | 5 |
| latest print Q1 FY18 (2018-05-02 to 2018-07-27) | 13 | +18.5% | +5.1% to +25.0% | 0 | 9 | +10.8% | 3 |
| latest print Q2 FY18 (2018-08-01 to 2018-10-26) | 13 | +29.2% | +15.7% to +56.2% | 3 | 11 | +6.6% | 2 |
| latest print Q3 FY18 (2018-10-31 to 2018-12-28) | 9 | +69.5% | +51.8% to +84.9% | 9 | 9 | +28.8% | 0 |
3y (52 dates with one): 50 of 52 cleared, 52 beat SPY; range +47.8% to +165.2%
1y range -16.3 46.5 excess 2y -11.4 30.7
drawdown -45.0 -26.7

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier AVOID (2019-01-04 to 2019-01-04) | 1 | +81.7% | +81.7% to +81.7% | 1 | 1 | +40.6% | 0 |
| class RICH, legacy tier AVOID (2019-01-11 to 2019-01-25) | 3 | +79.5% | +79.4% to +89.0% | 3 | 3 | +37.9% | 0 |
| class CHEAP, legacy tier BUY (2019-02-01 to 2019-10-25) | 39 | +93.1% | +64.8% to +128.2% | 39 | 39 | +48.2% | 39 |
| class FAIR, legacy tier ACCUMULATE (2019-10-30 to 2019-12-13) | 7 | +93.4% | +87.4% to +96.5% | 7 | 7 | +57.1% | 0 |
| class FAIR, legacy tier WATCHLIST (2019-12-20 to 2019-12-27) | 2 | +85.9% | +80.1% to +85.9% | 2 | 2 | +57.1% | 0 |
| FY18E $5.35 (2019-01-04 to 2019-01-25) | 4 | +81.7% | +79.4% to +89.0% | 4 | 4 | +38.1% | 0 |
| FY19E $5.85 (2019-02-01 to 2019-04-26) | 13 | +75.4% | +64.8% to +82.0% | 13 | 13 | +27.4% | 13 |
| FY19E $5.84 (2019-05-01 to 2019-07-26) | 13 | +93.2% | +78.9% to +102.9% | 13 | 13 | +48.2% | 13 |
| FY19E $5.81 (2019-07-31 to 2019-10-25) | 13 | +99.4% | +87.7% to +128.2% | 13 | 13 | +63.3% | 13 |
| FY19E $5.58 (2019-10-30 to 2019-12-27) | 9 | +88.9% | +80.1% to +96.5% | 9 | 9 | +57.1% | 0 |
| latest print Q3 FY18 (2019-01-04 to 2019-01-25) | 4 | +81.7% | +79.4% to +89.0% | 4 | 4 | +38.1% | 0 |
| latest print Q4 FY18 (2019-02-01 to 2019-04-26) | 13 | +75.4% | +64.8% to +82.0% | 13 | 13 | +27.4% | 13 |
| latest print Q1 FY19 (2019-05-01 to 2019-07-26) | 13 | +93.2% | +78.9% to +102.9% | 13 | 13 | +48.2% | 13 |
| latest print Q2 FY19 (2019-07-31 to 2019-10-25) | 13 | +99.4% | +87.7% to +128.2% | 13 | 13 | +63.3% | 13 |
| latest print Q3 FY19 (2019-10-30 to 2019-12-27) | 9 | +88.9% | +80.1% to +96.5% | 9 | 9 | +57.1% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +62.4% to +163.0%
1y range -14.2 43.0 excess 2y 17.6 67.2
drawdown -45.0 -45.0

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2020-01-03 to 2020-01-31) | 4 | +83.5% | +72.2% to +84.9% | 4 | 4 | +58.8% | 0 |
| class RICH, legacy tier WATCHLIST (2020-01-24 to 2020-05-22) | 5 | +78.8% | +72.1% to +86.4% | 5 | 5 | +90.9% | 0 |
| class RICH, legacy tier AVOID (2020-02-05 to 2020-12-31) | 37 | +48.2% | +28.6% to +76.6% | 36 | 37 | +48.1% | 0 |
| class CHEAP, legacy tier BUY (2020-03-20 to 2020-04-03) | 3 | +121.5% | +114.9% to +148.9% | 3 | 3 | +119.9% | 3 |
| class RICH, legacy tier ACCUMULATE (2020-04-09 to 2020-05-15) | 3 | +85.7% | +84.1% to +100.0% | 3 | 3 | +97.9% | 0 |
| class RICH, legacy tier BUY (2020-04-24 to 2020-04-24) | 1 | +92.8% | +92.8% to +92.8% | 1 | 1 | +99.0% | 0 |
| FY19E $5.58 (2020-01-03 to 2020-01-31) | 5 | +81.5% | +72.1% to +84.9% | 5 | 5 | +58.5% | 0 |
| FY20E $5.75 (2020-02-05 to 2020-04-24) | 12 | +84.1% | +51.8% to +148.9% | 12 | 12 | +92.5% | 3 |
| FY20E $5.25 (2020-05-01 to 2020-12-31) | 36 | +48.2% | +28.6% to +100.0% | 35 | 36 | +51.0% | 0 |
| latest print Q3 FY19 (2020-01-03 to 2020-01-31) | 5 | +81.5% | +72.1% to +84.9% | 5 | 5 | +58.5% | 0 |
| latest print Q4 FY19 (2020-02-05 to 2020-04-24) | 12 | +84.1% | +51.8% to +148.9% | 12 | 12 | +92.5% | 3 |
| latest print Q1 FY20 (2020-05-01 to 2020-07-24) | 13 | +61.3% | +42.9% to +100.0% | 13 | 13 | +81.9% | 0 |
| latest print Q2 FY20 (2020-07-30 to 2020-10-30) | 14 | +42.3% | +28.6% to +63.6% | 13 | 14 | +47.9% | 0 |
| latest print Q3 FY20 (2020-11-04 to 2020-12-31) | 9 | +42.4% | +35.9% to +55.7% | 9 | 9 | +26.4% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +68.5% to +166.3%
1y range 22.0 109.8 excess 2y 15.1 55.7
drawdown -45.0 -16.5

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | +35.8% | +15.8% to +51.3% | 33 | 52 | +8.1% | 0 |
| FY20E $5.25 (2021-01-08 to 2021-01-29) | 4 | +38.6% | +30.0% to +43.2% | 2 | 4 | +19.3% | 0 |
| FY21E $4.46 (2021-02-03 to 2021-04-30) | 13 | +26.0% | +15.8% to +42.9% | 5 | 13 | +7.8% | 0 |
| FY21E $4.76 (2021-05-05 to 2021-07-30) | 13 | +32.7% | +18.2% to +42.0% | 8 | 13 | +4.9% | 0 |
| FY21E $5.09 (2021-08-04 to 2021-12-31) | 22 | +40.5% | +22.5% to +51.3% | 18 | 22 | +11.7% | 0 |
| latest print Q3 FY20 (2021-01-08 to 2021-01-29) | 4 | +38.6% | +30.0% to +43.2% | 2 | 4 | +19.3% | 0 |
| latest print Q4 FY20 (2021-02-03 to 2021-04-30) | 13 | +26.0% | +15.8% to +42.9% | 5 | 13 | +7.8% | 0 |
| latest print Q1 FY21 (2021-05-05 to 2021-07-30) | 13 | +32.7% | +18.2% to +42.0% | 8 | 13 | +4.9% | 0 |
| latest print Q2 FY21 (2021-08-04 to 2021-10-29) | 13 | +37.9% | +22.5% to +51.3% | 10 | 13 | +10.9% | 0 |
| latest print Q3 FY21 (2021-11-03 to 2021-12-31) | 9 | +40.5% | +31.1% to +47.9% | 8 | 9 | +12.0% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +79.4% to +142.5%
1y range -15.6 41.2 excess 2y 13.4 48.5
drawdown -28.4 -27.6
landing {'BULL': 92, 'BASE': 17, 'XBULL': 100}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "CYCLICAL", "reviewed": "2026-09-22", "risk": 1, "why": "Eaton: electrical equipment; AI data-center '}
2018-01-05 81.39 RICH FY17E $4.6 Q3 FY17 22.0 0.2 32.2 56.1 0.9 -26.7 False BULL
2018-01-12 84.24 RICH FY17E $4.6 Q3 FY17 17.7 -3.4 32.2 60.8 -1.9 -26.7 True BULL
2018-01-19 83.95 RICH FY17E $4.6 Q3 FY17 18.9 -3.3 32.2 57.9 -1.0 -26.7 True BULL
2018-01-26 86.49 RICH FY17E $4.6 Q3 FY17 16.8 -1.7 32.2 47.8 -3.5 -26.7 True BULL
2018-02-02 85.09 RICH FY18E $5.1 Q4 FY17 15.9 -4.8 32.2 49.9 -1.3 -26.7 True BULL
2018-02-09 80.77 RICH FY18E $5.1 Q4 FY17 31.4 0.2 32.2 57.1 4.5 -26.7 False BULL
2018-02-16 82.79 RICH FY18E $5.1 Q4 FY17 30.1 2.6 32.2 59.5 2.6 -26.7 False BULL
2018-02-23 82.22 RICH FY18E $5.1 Q4 FY17 32.7 7.4 32.2 67.8 3.8 -26.7 False BULL
2018-03-02 79.7 RICH FY18E $5.1 Q4 FY17 25.3 6.4 32.2 77.0 7.5 -26.7 False BULL
2018-03-09 83.14 RICH FY18E $5.1 Q4 FY17 4.2 2.0 32.2 71.6 3.4 -26.7 False BASE
2018-03-16 80.98 RICH FY18E $5.1 Q4 FY17 -1.8 7.3 32.2 77.8 6.2 -28.3 False BASE
2018-03-23 78.18 RICH FY18E $5.1 Q4 FY17 -20.7 -11.4 32.2 79.2 9.6 -45.0 True BASE
2018-03-29 79.91 RICH FY18E $5.1 Q4 FY17 -1.4 -1.9 32.2 82.4 7.2 -45.0 True BASE
2018-04-06 75.97 RICH FY18E $5.1 Q4 FY17 7.5 1.2 32.2 95.2 12.5 -45.0 False BASE
2018-04-13 77.26 RICH FY18E $5.1 Q4 FY17 6.9 -1.2 32.2 90.2 10.5 -45.0 True BASE
2018-04-20 79.06 RICH FY18E $5.1 Q4 FY17 3.9 -5.9 32.2 84.2 7.8 -45.0 True BASE
2018-04-27 76.15 RICH FY18E $5.1 Q4 FY17 13.9 2.1 32.2 99.3 11.8 -45.0 False BASE
2018-05-02 72.82 RICH FY18E $5.2 Q1 FY18 18.5 6.9 32.2 106.1 16.9 -45.0 False BASE
2018-05-11 76.47 RICH FY18E $5.2 Q1 FY18 10.7 -0.5 32.2 99.1 11.3 -45.0 True BASE
2018-05-18 78.59 RICH FY18E $5.2 Q1 FY18 5.1 -7.7 32.2 92.9 8.2 -45.0 True BASE
2018-05-25 78.27 RICH FY18E $5.2 Q1 FY18 6.0 -6.6 32.2 91.8 8.7 -45.0 True BASE
2018-06-01 76.9 RICH FY18E $5.2 Q1 FY18 15.7 -0.0 32.2 99.7 10.8 -45.0 False BASE
2018-06-08 80.35 RICH FY18E $5.2 Q1 FY18 24.4 4.3 32.2 92.2 6.4 -45.0 False BULL
2018-06-15 79.25 RICH FY18E $5.2 Q1 FY18 14.8 0.5 32.2 95.7 8.1 -45.0 False BASE
2018-06-22 76.59 RICH FY18E $5.2 Q1 FY18 19.3 2.2 32.2 96.0 12.1 -45.0 False BASE
2018-06-29 74.74 RICH FY18E $5.2 Q1 FY18 22.0 5.7 32.2 105.7 14.9 -45.0 False BASE
2018-07-06 76.02 RICH FY18E $5.2 Q1 FY18 22.6 3.4 32.2 106.5 13.1 -45.0 False BULL
2018-07-13 77.76 RICH FY18E $5.2 Q1 FY18 18.0 1.4 32.2 107.5 10.8 -45.0 False BASE
2018-07-20 77.64 RICH FY18E $5.2 Q1 FY18 25.0 5.1 32.2 107.8 11.3 -45.0 False BULL
2018-07-27 80.57 RICH FY18E $5.2 Q1 FY18 23.5 4.7 32.2 102.8 7.5 -45.0 False BULL
2018-08-01 82.37 RICH FY18E $5.3 Q2 FY18 18.3 -1.9 32.2 100.7 5.4 -45.0 True BULL
2018-08-10 80.55 RICH FY18E $5.3 Q2 FY18 29.2 6.7 32.2 116.8 8.3 -45.0 False BULL
2018-08-17 81.0 RICH FY18E $5.3 Q2 FY18 30.8 8.3 32.2 116.0 8.3 -45.0 False BULL
2018-08-24 81.68 RICH FY18E $5.3 Q2 FY18 32.1 9.0 32.2 117.2 8.0 -45.0 False BULL
2018-08-31 83.14 RICH FY18E $5.3 Q2 FY18 30.6 5.9 32.2 114.4 6.6 -45.0 False BULL
2018-09-07 83.81 RICH FY18E $5.3 Q2 FY18 28.4 5.4 32.2 104.9 6.2 -45.0 False BULL
2018-09-14 87.15 RICH FY18E $5.3 Q2 FY18 24.2 4.0 32.2 88.6 2.5 -45.0 False BULL
2018-09-21 88.5 RICH FY18E $5.3 Q2 FY18 15.7 -0.1 32.2 83.8 1.3 -45.0 True BULL
2018-09-28 86.73 RICH FY18E $5.3 Q2 FY18 23.8 5.0 32.2 86.8 3.8 -45.0 False BULL
2018-10-05 86.67 RICH FY18E $5.3 Q2 FY18 27.1 5.1 32.2 83.8 4.4 -45.0 False BULL
2018-10-12 79.77 RICH FY18E $5.3 Q2 FY18 42.0 10.2 32.2 100.2 14.1 -45.0 False BULL
2018-10-19 77.29 RICH FY18E $5.3 Q2 FY18 46.1 18.3 32.2 119.3 18.5 -45.0 False BULL
2018-10-26 72.01 RICH FY18E $5.3 Q2 FY18 56.2 24.0 32.2 135.2 27.8 -45.0 False BULL
2018-10-31 71.67 RICH FY18E $5.35 Q3 FY18 51.8 27.1 32.2 141.1 28.8 -45.0 False BULL
2018-11-09 73.43 RICH FY18E $5.35 Q3 FY18 62.4 30.7 32.2 148.8 26.3 -45.0 False BULL
2018-11-16 74.24 RICH FY18E $5.35 Q3 FY18 66.0 29.5 32.2 146.0 25.6 -45.0 False BULL
2018-11-23 74.09 RICH FY18E $5.35 Q3 FY18 70.1 30.1 32.2 144.8 26.6 -45.0 False BULL
2018-11-30 76.94 RICH FY18E $5.35 Q3 FY18 64.9 29.5 32.2 122.1 22.5 -45.0 False BULL
2018-12-07 71.25 RICH FY18E $5.35 Q3 FY18 72.9 28.6 32.2 151.8 33.0 -45.0 False BULL
2018-12-14 70.58 RICH FY18E $5.35 Q3 FY18 69.5 25.2 32.2 146.0 34.9 -45.0 False BULL
2018-12-21 66.37 FAIR FY18E $5.35 Q3 FY18 84.9 27.4 32.2 165.2 44.1 -45.0 False BULL
2018-12-28 68.24 FAIR FY18E $5.35 Q3 FY18 80.9 26.2 32.2 163.8 40.7 -45.0 False BULL
2019-01-04 68.53 FAIR FY18E $5.35 Q3 FY18 81.7 31.1 32.2 163.0 40.6 -45.0 False BULL
2019-01-11 70.22 RICH FY18E $5.35 Q3 FY18 89.0 38.4 32.2 151.4 38.1 -45.0 False BULL
2019-01-18 71.87 RICH FY18E $5.35 Q3 FY18 79.4 34.2 32.2 144.1 35.6 -45.0 False BULL
2019-01-25 71.07 RICH FY18E $5.35 Q3 FY18 79.5 30.6 32.2 133.9 37.9 -45.0 False BULL
2019-02-01 76.48 CHEAP FY19E $5.85 Q4 FY18 66.4 22.9 32.2 119.9 28.8 -45.0 True BULL
2019-02-08 75.83 CHEAP FY19E $5.85 Q4 FY18 66.1 17.6 32.2 111.4 30.4 -45.0 True BULL
2019-02-15 78.73 CHEAP FY19E $5.85 Q4 FY18 64.8 19.2 32.2 108.7 26.0 -45.0 True BULL
2019-02-22 80.79 CHEAP FY19E $5.85 Q4 FY18 69.1 26.4 32.2 98.7 23.3 -45.0 True BULL
2019-03-01 80.23 CHEAP FY19E $5.85 Q4 FY18 74.5 31.5 32.2 93.5 25.1 -45.0 True BULL
2019-03-08 79.38 CHEAP FY19E $5.85 Q4 FY18 82.0 38.8 32.2 94.4 27.4 -45.0 True BULL
2019-03-15 80.58 CHEAP FY19E $5.85 Q4 FY18 80.4 35.9 32.2 97.5 26.9 -45.0 True BULL
2019-03-22 79.02 CHEAP FY19E $5.85 Q4 FY18 78.0 33.4 32.2 107.7 31.0 -45.0 True BULL
2019-03-29 80.56 CHEAP FY19E $5.85 Q4 FY18 79.2 35.1 32.2 106.6 30.1 -45.0 True BULL
2019-04-05 83.25 CHEAP FY19E $5.85 Q4 FY18 78.0 33.2 32.2 86.8 27.3 -45.0 True BULL
2019-04-12 83.88 CHEAP FY19E $5.85 Q4 FY18 75.4 29.6 32.2 78.5 27.7 -45.0 True BULL
2019-04-18 85.21 CHEAP FY19E $5.85 Q4 FY18 72.5 24.7 32.2 75.5 27.0 -45.0 True BULL
2019-04-26 83.77 CHEAP FY19E $5.85 Q4 FY18 78.1 31.9 32.2 82.3 30.8 -45.0 True BULL
2019-05-01 81.91 CHEAP FY19E $5.84 Q1 FY19 81.6 34.7 32.2 87.9 35.1 -45.0 True BULL
2019-05-10 81.49 CHEAP FY19E $5.84 Q1 FY19 87.2 38.2 32.2 83.1 37.6 -45.0 True BULL
2019-05-17 78.75 CHEAP FY19E $5.84 Q1 FY19 94.7 45.3 32.2 93.5 44.1 -45.0 True BULL
2019-05-24 77.39 CHEAP FY19E $5.84 Q1 FY19 93.2 40.9 32.2 84.6 48.4 -45.0 True BULL
2019-05-31 74.49 CHEAP FY19E $5.84 Q1 FY19 102.9 46.1 32.2 99.8 55.4 -45.0 True BULL
2019-06-07 79.08 CHEAP FY19E $5.84 Q1 FY19 93.1 42.4 32.2 95.3 47.8 -45.0 True BULL
2019-06-14 78.37 CHEAP FY19E $5.84 Q1 FY19 93.8 42.8 32.2 78.0 50.6 -45.0 True BULL
2019-06-21 83.22 CHEAP FY19E $5.84 Q1 FY19 78.9 31.9 32.2 62.4 43.1 -45.0 True BULL
2019-06-28 83.28 CHEAP FY19E $5.84 Q1 FY19 82.9 33.2 32.2 66.1 44.4 -45.0 True BULL
2019-07-05 81.81 CHEAP FY19E $5.84 Q1 FY19 92.2 43.1 32.2 65.8 48.2 -45.0 True BULL
2019-07-12 81.21 CHEAP FY19E $5.84 Q1 FY19 98.2 49.0 32.2 67.3 50.9 -45.0 True BULL
2019-07-19 79.86 CHEAP FY19E $5.84 Q1 FY19 94.2 47.3 32.2 76.9 55.0 -45.0 True BULL
2019-07-26 81.57 CHEAP FY19E $5.84 Q1 FY19 98.5 48.7 32.2 81.6 53.2 -45.0 True BULL
2019-07-31 82.19 CHEAP FY19E $5.81 Q2 FY19 99.4 48.2 32.2 91.5 53.3 -45.0 True BULL
2019-08-09 79.03 CHEAP FY19E $5.81 Q2 FY19 113.1 57.6 32.2 95.7 61.4 -45.0 True BULL
2019-08-16 77.32 CHEAP FY19E $5.81 Q2 FY19 125.6 66.9 32.2 109.8 66.7 -45.0 True BULL
2019-08-23 76.59 CHEAP FY19E $5.81 Q2 FY19 128.2 67.2 32.2 102.9 70.0 -45.0 True BULL
2019-08-30 80.72 CHEAP FY19E $5.81 Q2 FY19 118.2 59.7 32.2 83.8 62.9 -45.0 True BULL
2019-09-06 83.25 CHEAP FY19E $5.81 Q2 FY19 107.0 51.1 32.2 77.2 59.3 -45.0 True BULL
2019-09-13 87.47 CHEAP FY19E $5.81 Q2 FY19 87.7 35.6 32.2 73.3 52.9 -45.0 True BULL
2019-09-20 83.57 CHEAP FY19E $5.81 Q2 FY19 94.3 45.0 32.2 77.4 61.3 -45.0 True BULL
2019-09-27 83.01 CHEAP FY19E $5.81 Q2 FY19 94.0 40.3 32.2 69.1 63.7 -45.0 True BULL
2019-10-04 79.32 CHEAP FY19E $5.81 Q2 FY19 94.5 45.0 32.2 92.4 72.6 -45.0 True BULL
2019-10-11 81.36 CHEAP FY19E $5.81 Q2 FY19 94.8 44.2 32.2 78.9 69.4 -45.0 True BULL
2019-10-18 82.56 CHEAP FY19E $5.81 Q2 FY19 102.5 48.6 32.2 81.4 68.1 -45.0 True BULL
2019-10-25 85.62 CHEAP FY19E $5.81 Q2 FY19 96.7 41.9 32.2 81.2 63.3 -45.0 True BULL
2019-10-30 88.25 FAIR FY19E $5.58 Q3 FY19 93.4 38.7 32.2 80.6 59.7 -45.0 False BULL
2019-11-08 92.22 FAIR FY19E $5.58 Q3 FY19 94.0 38.6 32.2 80.6 54.3 -45.0 False BULL
2019-11-15 91.79 FAIR FY19E $5.58 Q3 FY19 94.7 41.1 32.2 86.9 56.2 -45.0 False BULL
2019-11-22 90.74 FAIR FY19E $5.58 Q3 FY19 96.5 42.5 32.2 93.6 59.3 -45.0 False BULL
2019-11-29 92.5 FAIR FY19E $5.58 Q3 FY19 87.4 36.0 32.2 85.2 57.1 -45.0 False BULL
2019-12-06 93.08 FAIR FY19E $5.58 Q3 FY19 88.9 39.5 32.2 79.4 57.1 -45.0 False BULL
2019-12-13 93.6 FAIR FY19E $5.58 Q3 FY19 87.7 37.1 32.2 84.7 57.3 -45.0 False BULL
2019-12-20 94.4 FAIR FY19E $5.58 Q3 FY19 80.1 34.7 32.2 74.9 57.1 -45.0 False BULL
2019-12-27 94.99 FAIR FY19E $5.58 Q3 FY19 85.9 34.6 32.2 75.3 56.9 -45.0 False BULL
2020-01-03 95.16 FAIR FY19E $5.58 Q3 FY19 83.5 31.8 32.2 75.4 57.6 -45.0 False BULL
2020-01-10 94.98 FAIR FY19E $5.58 Q3 FY19 81.5 35.1 32.2 78.6 58.8 -45.0 False BULL
2020-01-17 95.68 FAIR FY19E $5.58 Q3 FY19 84.9 41.4 32.2 79.4 58.5 -45.0 False BULL
2020-01-24 96.84 RICH FY19E $5.58 Q3 FY19 72.1 34.9 32.2 76.5 57.3 -45.0 False BULL
2020-01-31 94.47 FAIR FY19E $5.58 Q3 FY19 72.2 31.3 32.2 80.0 62.0 -45.0 False BULL
2020-02-05 102.34 RICH FY20E $5.75 Q4 FY19 53.4 15.1 32.2 68.5 50.3 -45.0 False XBULL
2020-02-14 103.55 RICH FY20E $5.75 Q4 FY19 52.7 19.3 32.2 75.9 49.1 -45.0 False XBULL
2020-02-21 104.93 RICH FY20E $5.75 Q4 FY19 51.8 18.2 32.2 71.5 47.6 -44.9 False XBULL
2020-02-28 90.72 RICH FY20E $5.75 Q4 FY19 76.6 25.4 32.2 103.0 71.1 -41.1 False XBULL
2020-03-06 92.77 RICH FY20E $5.75 Q4 FY19 67.9 18.8 32.2 101.8 67.7 -37.7 False XBULL
2020-03-13 85.56 RICH FY20E $5.75 Q4 FY19 78.8 18.6 32.2 108.6 82.0 -32.5 False XBULL
2020-03-20 64.93 CHEAP FY20E $5.75 Q4 FY19 148.9 49.7 32.2 166.3 140.3 -16.5 True XBULL
2020-03-27 74.54 CHEAP FY20E $5.75 Q4 FY19 114.9 31.8 32.2 132.4 109.8 -16.5 True XBULL
2020-04-03 71.25 CHEAP FY20E $5.75 Q4 FY19 121.5 34.5 32.2 152.4 119.9 -16.5 True XBULL
2020-04-09 81.44 RICH FY20E $5.75 Q4 FY19 85.7 20.7 32.2 103.3 92.5 -17.1 False XBULL
2020-04-17 79.26 RICH FY20E $5.75 Q4 FY19 84.1 27.4 32.2 117.5 97.9 -19.9 False XBULL
2020-04-24 78.86 RICH FY20E $5.75 Q4 FY19 92.8 38.3 32.2 119.5 99.0 -19.9 False XBULL
2020-05-01 82.07 RICH FY20E $5.25 Q1 FY20 84.1 34.4 32.2 117.0 91.3 -19.9 False XBULL
2020-05-08 82.25 RICH FY20E $5.25 Q1 FY20 86.4 41.9 32.2 118.9 90.9 -19.9 False XBULL
2020-05-15 73.71 RICH FY20E $5.25 Q1 FY20 100.0 55.7 32.2 143.4 112.9 -19.9 False XBULL
2020-05-22 78.67 RICH FY20E $5.25 Q1 FY20 78.3 42.6 32.2 133.4 99.3 -23.2 False XBULL
2020-05-29 84.9 RICH FY20E $5.25 Q1 FY20 71.9 31.7 32.2 126.1 84.5 -23.4 False XBULL
2020-06-05 95.43 RICH FY20E $5.25 Q1 FY20 53.5 21.4 32.2 102.3 64.0 -23.4 False XBULL
2020-06-12 86.01 RICH FY20E $5.25 Q1 FY20 66.4 34.6 32.2 131.4 81.9 -23.4 False XBULL
2020-06-19 89.34 RICH FY20E $5.25 Q1 FY20 47.3 25.1 32.2 124.7 74.8 -28.1 False XBULL
2020-06-26 85.5 RICH FY20E $5.25 Q1 FY20 61.3 27.5 32.2 140.4 82.4 -28.1 False XBULL
2020-07-02 88.24 RICH FY20E $5.25 Q1 FY20 51.3 25.5 32.2 138.6 76.3 -28.1 False XBULL
2020-07-10 86.44 RICH FY20E $5.25 Q1 FY20 55.0 28.9 32.2 145.9 79.5 -28.1 False XBULL
2020-07-17 94.57 RICH FY20E $5.25 Q1 FY20 42.9 19.6 32.2 127.8 63.5 -28.4 False XBULL
2020-07-24 93.61 RICH FY20E $5.25 Q1 FY20 52.5 25.8 32.2 131.6 64.7 -28.4 False XBULL
2020-07-30 94.46 RICH FY20E $5.25 Q2 FY20 63.6 32.8 32.2 125.2 63.0 -28.4 False XBULL
2020-08-07 97.76 RICH FY20E $5.25 Q2 FY20 58.3 31.3 32.2 136.7 57.2 -28.4 False XBULL
2020-08-14 100.89 RICH FY20E $5.25 Q2 FY20 57.2 27.0 32.2 126.6 52.0 -28.4 False XBULL
2020-08-21 100.59 RICH FY20E $5.25 Q2 FY20 56.1 28.4 32.2 124.0 52.1 -28.4 False XBULL
2020-08-28 103.51 RICH FY20E $5.25 Q2 FY20 42.3 23.4 32.2 127.8 47.4 -28.4 False XBULL
2020-09-04 102.58 RICH FY20E $5.25 Q2 FY20 39.9 22.0 32.2 137.1 48.1 -28.4 False XBULL
2020-09-11 102.52 RICH FY20E $5.25 Q2 FY20 48.2 23.0 32.2 141.5 47.9 -28.4 False XBULL
2020-09-18 103.4 RICH FY20E $5.25 Q2 FY20 39.7 19.5 32.2 121.2 46.3 -28.4 False XBULL
2020-09-25 99.96 RICH FY20E $5.25 Q2 FY20 40.4 24.9 32.2 125.6 51.0 -28.4 False XBULL
2020-10-02 102.65 RICH FY20E $5.25 Q2 FY20 36.0 25.4 32.2 114.2 46.7 -28.4 False XBULL
2020-10-09 107.53 RICH FY20E $5.25 Q2 FY20 33.0 25.0 32.2 107.3 39.8 -28.4 False XBULL
2020-10-16 109.26 RICH FY20E $5.25 Q2 FY20 28.6 22.2 32.2 102.5 37.2 -28.4 False XBULL
2020-10-23 109.81 RICH FY20E $5.25 Q2 FY20 32.5 20.9 32.2 86.7 36.1 -28.4 False XBULL
2020-10-30 103.79 RICH FY20E $5.25 Q2 FY20 50.8 28.0 32.2 99.8 43.7 -28.4 False XBULL
2020-11-04 105.9 RICH FY20E $5.25 Q3 FY20 55.7 42.7 32.2 112.7 40.6 -28.4 False XBULL
2020-11-13 114.45 RICH FY20E $5.25 Q3 FY20 46.7 32.1 32.2 103.0 29.8 -28.4 False XBULL
2020-11-20 117.4 RICH FY20E $5.25 Q3 FY20 45.9 31.1 32.2 101.6 26.4 -28.4 False XBULL
2020-11-27 121.9 RICH FY20E $5.25 Q3 FY20 41.4 27.5 32.2 95.7 21.6 -28.4 False XBULL
2020-12-04 118.82 RICH FY20E $5.25 Q3 FY20 42.7 29.5 32.2 100.2 24.8 -28.4 False XBULL
2020-12-11 115.6 RICH FY20E $5.25 Q3 FY20 42.4 31.8 32.2 111.4 28.0 -28.4 False XBULL
2020-12-18 116.08 RICH FY20E $5.25 Q3 FY20 38.5 31.4 32.2 112.7 27.4 -28.4 False XBULL
2020-12-24 118.07 RICH FY20E $5.25 Q3 FY20 38.1 31.1 32.2 110.3 25.1 -28.4 False XBULL
2020-12-31 120.14 RICH FY20E $5.25 Q3 FY20 35.9 30.4 32.2 108.5 22.8 -28.4 False XBULL
2021-01-08 126.88 RICH FY20E $5.25 Q3 FY20 31.9 27.0 32.2 96.0 16.0 -28.4 False XBULL
2021-01-15 123.17 RICH FY20E $5.25 Q3 FY20 38.6 29.3 32.2 104.5 19.3 -28.4 False XBULL
2021-01-22 124.43 RICH FY20E $5.25 Q3 FY20 30.0 23.5 32.2 103.8 18.1 -28.4 False XBULL
2021-01-29 117.7 RICH FY20E $5.25 Q3 FY20 43.2 30.3 32.2 119.6 24.9 -28.4 False XBULL
2021-02-03 119.54 RICH FY21E $4.46 Q4 FY20 41.8 30.7 32.2 134.1 23.0 -28.4 False XBULL
2021-02-12 123.98 RICH FY21E $4.46 Q4 FY20 42.9 35.9 32.2 128.9 18.8 -28.4 False XBULL
2021-02-19 127.8 RICH FY21E $4.46 Q4 FY20 42.0 34.5 32.2 124.8 15.6 -28.4 False XBULL
2021-02-26 130.19 RICH FY21E $4.46 Q4 FY20 37.9 30.5 32.2 125.8 13.7 -28.4 False XBULL
2021-03-05 137.39 RICH FY21E $4.46 Q4 FY20 34.4 25.9 32.2 119.6 8.1 -28.4 False XBULL
2021-03-12 140.77 RICH FY21E $4.46 Q4 FY20 26.0 25.1 32.2 119.1 5.9 -28.4 False XBULL
2021-03-19 133.26 RICH FY21E $4.46 Q4 FY20 25.0 21.7 32.2 134.8 12.1 -28.4 False XBULL
2021-03-26 138.69 RICH FY21E $4.46 Q4 FY20 22.6 19.6 32.2 132.2 7.8 -28.4 False XBULL
2021-04-01 139.49 RICH FY21E $4.46 Q4 FY20 27.4 22.2 32.2 130.8 7.4 -28.4 False XBULL
2021-04-09 140.45 RICH FY21E $4.46 Q4 FY20 15.8 13.4 32.2 130.5 6.9 -28.4 False XBULL
2021-04-16 141.15 RICH FY21E $4.46 Q4 FY20 19.2 17.4 32.2 130.4 6.6 -28.4 False XBULL
2021-04-23 142.97 RICH FY21E $4.46 Q4 FY20 18.4 16.5 32.2 125.7 5.4 -28.4 False XBULL
2021-04-30 142.93 RICH FY21E $4.46 Q4 FY20 21.4 18.8 32.2 129.6 5.7 -28.4 False XBULL
2021-05-05 145.48 RICH FY21E $4.76 Q1 FY21 22.6 20.4 32.2 127.8 4.2 -28.4 False XBULL
2021-05-14 148.16 RICH FY21E $4.76 Q1 FY21 18.2 16.4 32.2 129.8 2.7 -28.4 False XBULL
2021-05-21 143.43 RICH FY21E $4.76 Q1 FY21 25.9 22.1 32.2 141.8 6.5 -28.4 False XBULL
2021-05-28 145.25 RICH FY21E $4.76 Q1 FY21 30.1 27.2 32.2 139.2 5.7 -28.4 False XBULL
2021-06-04 148.51 RICH FY21E $4.76 Q1 FY21 29.9 25.8 32.2 119.7 3.9 -28.4 False XBULL
2021-06-11 146.63 RICH FY21E $4.76 Q1 FY21 32.2 27.9 32.2 124.5 5.8 -28.4 False XBULL
2021-06-18 139.26 RICH FY21E $4.76 Q1 FY21 42.0 33.1 32.2 142.5 12.3 -28.4 False XBULL
2021-06-25 146.69 RICH FY21E $4.76 Q1 FY21 37.0 32.5 32.2 126.9 7.3 -28.4 False XBULL
2021-07-02 151.4 RICH FY21E $4.76 Q1 FY21 37.1 32.0 32.2 113.6 4.9 -28.4 False XBULL
2021-07-09 153.56 RICH FY21E $4.76 Q1 FY21 33.5 29.9 32.2 114.1 4.2 -28.4 False XBULL
2021-07-16 152.74 RICH FY21E $4.76 Q1 FY21 37.4 30.4 32.2 124.3 5.7 -28.4 False XBULL
2021-07-23 156.73 RICH FY21E $4.76 Q1 FY21 36.6 31.0 32.2 111.8 4.0 -28.4 False XBULL
2021-07-30 158.05 RICH FY21E $4.76 Q1 FY21 32.7 25.7 32.2 88.1 3.9 -28.4 False XBULL
2021-08-04 161.83 RICH FY21E $5.09 Q2 FY21 37.9 33.3 32.2 79.4 2.3 -28.4 False XBULL
2021-08-13 167.62 RICH FY21E $5.09 Q2 FY21 34.2 31.4 32.2 82.3 -0.4 -28.4 False XBULL
2021-08-20 167.46 RICH FY21E $5.09 Q2 FY21 32.1 30.8 32.2 83.0 0.5 -28.4 False XBULL
2021-08-27 170.03 RICH FY21E $5.09 Q2 FY21 35.8 35.3 32.2 80.1 -0.2 -28.4 False XBULL
2021-09-03 166.38 RICH FY21E $5.09 Q2 FY21 44.4 42.1 32.2 80.3 3.1 -28.4 False XBULL
2021-09-10 160.39 RICH FY21E $5.09 Q2 FY21 51.3 48.5 32.2 86.1 7.9 -28.4 False XBULL
2021-09-17 157.53 RICH FY21E $5.09 Q2 FY21 42.3 39.0 32.2 104.4 10.9 -28.4 False XBULL
2021-09-24 156.01 RICH FY21E $5.09 Q2 FY21 40.5 40.7 32.2 116.4 13.0 -28.4 False XBULL
2021-10-01 150.65 RICH FY21E $5.09 Q2 FY21 45.9 44.6 32.2 124.3 18.1 -28.4 False XBULL
2021-10-08 153.56 RICH FY21E $5.09 Q2 FY21 41.2 40.2 32.2 125.2 16.7 -28.4 False XBULL
2021-10-15 161.45 RICH FY21E $5.09 Q2 FY21 33.3 33.7 32.2 115.7 12.0 -28.4 False XBULL
2021-10-22 162.38 RICH FY21E $5.09 Q2 FY21 23.5 27.8 32.2 117.9 12.1 -28.4 False XBULL
2021-10-29 164.76 RICH FY21E $5.09 Q2 FY21 22.5 30.4 32.2 116.0 11.1 -28.4 False XBULL
2021-11-03 169.49 RICH FY21E $5.09 Q3 FY21 31.1 34.9 32.2 103.7 8.6 -28.4 False XBULL
2021-11-12 171.8 RICH FY21E $5.09 Q3 FY21 33.0 36.0 32.2 120.9 7.9 -28.1 False XBULL
2021-11-19 172.3 RICH FY21E $5.09 Q3 FY21 36.1 37.2 32.2 117.1 8.3 -27.6 False XBULL
2021-11-26 167.51 RICH FY21E $5.09 Q3 FY21 40.5 38.6 32.2 131.5 12.0 -27.6 False XBULL
2021-12-03 166.44 RICH FY21E $5.09 Q3 FY21 42.5 38.4 32.2 130.8 13.5 -27.6 False XBULL
2021-12-10 170.46 RICH FY21E $5.09 Q3 FY21 40.2 39.7 32.2 116.4 11.7 -27.6 False XBULL
2021-12-17 165.07 RICH FY21E $5.09 Q3 FY21 47.9 43.0 32.2 116.6 16.3 -27.6 False XBULL
2021-12-23 168.04 RICH FY21E $5.09 Q3 FY21 46.0 42.6 32.2 107.2 15.2 -27.6 False XBULL
2021-12-31 172.82 RICH FY21E $5.09 Q3 FY21 43.2 40.4 32.2 98.4 12.8 -27.6 False XBULL
no 2-year horizon yet: 0 [] []

### What the labels suggest for 2018-2021 (hypotheses only)

- **RICH held on 13 of 151 dates, all between 2018-01-12 and 2018-09-21.** From October 2018 on no RICH date missed the hurdle and lagged SPY together: every one beat SPY. On the 98 RICH dates of 2020 and 2021 the two-year return was 16% to 100%, and 78 of
  them cleared the hurdle, at 14 to 34 times earnings against a median of 15 to 16.
- **CHEAP held on all 42.** The 39 of 2019 returned 65% to 128% over two years and the three around the March 2020 low 115% to 149%. But everything bought in 2019 did well: the FAIR and RICH dates of that year returned 79% to 97%.
- **FAIR held on none of 16:** the shares beat SPY by more than 15 points each time.
- **The share's own past range stopped being a guide.** The multiple left it and stayed out: from the 90th percentile up, 55 of 75 dates cleared the hurdle and all 75 beat SPY. The percentile's rank correlation is -0.49 with the two-year return and -0.09 with the
  return over SPY; in 2014-2017 it was -0.87 and -0.88. The distance to the panic floor behaves the same way (-0.53, -0.07).
- **The bottom of the range still worked:** below the 40th percentile 56 of 59 dates cleared the hurdle and all 59 beat SPY, as 24 and 25 of 25 did in 2014-2017.
- **The signals did not help:** the proxy composite has -0.29 with the return and organic growth -0.14. The weakest quarter (Q2 2020, organic sales -22%) was followed by 29% to 64%.
- **Reported or adjusted EPS made no difference to 2021:** on either basis the class is RICH on all 52 dates. On reported figures the P/E looks higher (29 to 34 times in the autumn) than on the company's own (about 25).
- **The scenarios were too low this time:** two years later 100 of 209 prices lay nearest XBULL, 92 BULL, 17 BASE and none BEAR.

**What could be used from this, once tested elsewhere:** a low place in the stock's own ten-year range was a good sign in both ranges, while a high one was a warning only as long as the business stayed the same. Eaton sold lighting and hydraulics and bought electrical
and aerospace businesses in these years, and the model, which measures the price against the old company's multiples, had no way to see it. A reader could treat RICH as weaker evidence when a company is replacing a large part of its business. These are
overlapping two-year windows on one stock in a rising market, effectively two or three independent observations, and they are not evidence for a rule.

# 2022-2026

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 52 | +128.7% | +43.9% to +164.7% | 52 | 52 | +81.5% | 0 |
| FY21E $5.09 (2022-01-07 to 2022-01-28) | 4 | +56.5% | +43.9% to +61.2% | 4 | 4 | +23.9% | 0 |
| FY22E $6.25 (2022-02-04 to 2022-04-29) | 13 | +103.9% | +83.3% to +132.5% | 13 | 13 | +42.0% | 0 |
| FY22E $6.19 (2022-05-04 to 2022-10-28) | 26 | +140.8% | +93.1% to +164.7% | 26 | 26 | +94.0% | 0 |
| FY22E $6.05 (2022-11-02 to 2022-12-30) | 9 | +131.1% | +116.4% to +134.6% | 9 | 9 | +94.3% | 0 |
| latest print Q3 FY21 (2022-01-07 to 2022-01-28) | 4 | +56.5% | +43.9% to +61.2% | 4 | 4 | +23.9% | 0 |
| latest print Q4 FY21 (2022-02-04 to 2022-04-29) | 13 | +103.9% | +83.3% to +132.5% | 13 | 13 | +42.0% | 0 |
| latest print Q1 FY22 (2022-05-04 to 2022-07-29) | 13 | +148.8% | +104.6% to +164.7% | 13 | 13 | +83.3% | 0 |
| latest print Q2 FY22 (2022-08-03 to 2022-10-28) | 13 | +128.7% | +93.1% to +162.6% | 13 | 13 | +99.5% | 0 |
| latest print Q3 FY22 (2022-11-02 to 2022-12-30) | 9 | +131.1% | +116.4% to +134.6% | 9 | 9 | +94.3% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +80.6% to +189.2%
1y range -2.1 72.7 excess 2y 40.2 118.1
drawdown -27.1 -18.5

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 52 | +78.0% | +36.8% to +127.3% | 52 | 46 | +66.5% | 0 |
| FY22E $6.05 (2023-01-06 to 2023-02-03) | 5 | +111.7% | +96.5% to +127.3% | 5 | 5 | +97.4% | 0 |
| FY23E $7.11 (2023-02-09 to 2023-04-28) | 12 | +76.3% | +60.4% to +91.5% | 12 | 12 | +93.2% | 0 |
| FY23E $7.28 (2023-05-03 to 2023-07-28) | 13 | +80.8% | +75.0% to +96.9% | 13 | 13 | +66.5% | 0 |
| FY23E $7.56 (2023-08-02 to 2023-10-27) | 13 | +76.1% | +51.3% to +98.7% | 13 | 13 | +52.7% | 0 |
| FY23E $7.84 (2023-11-01 to 2023-12-29) | 9 | +50.8% | +36.8% to +81.2% | 9 | 3 | +46.1% | 0 |
| latest print Q3 FY22 (2023-01-06 to 2023-02-03) | 5 | +111.7% | +96.5% to +127.3% | 5 | 5 | +97.4% | 0 |
| latest print Q4 FY22 (2023-02-09 to 2023-04-28) | 12 | +76.3% | +60.4% to +91.5% | 12 | 12 | +93.2% | 0 |
| latest print Q1 FY23 (2023-05-03 to 2023-07-28) | 13 | +80.8% | +75.0% to +96.9% | 13 | 13 | +66.5% | 0 |
| latest print Q2 FY23 (2023-08-02 to 2023-10-27) | 13 | +76.1% | +51.3% to +98.7% | 13 | 13 | +52.7% | 0 |
| latest print Q3 FY23 (2023-11-01 to 2023-12-29) | 9 | +50.8% | +36.8% to +81.2% | 9 | 3 | +46.1% | 0 |
3y (51 dates with one): 47 of 52 cleared, 42 beat SPY; range +34.2% to +158.7%
1y range 22.2 113.8 excess 2y -11.0 72.9
drawdown -34.7 -20.1

### 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 51 | +29.8% | -15.2% to +56.7% | 21 | 7 | +15.1% | 30 |
| FY23E $7.84 (2024-01-05 to 2024-01-26) | 4 | +40.6% | +38.4% to +43.8% | 4 | 0 | +38.2% | 0 |
| FY24E $8.89 (2024-02-02 to 2024-04-26) | 13 | +29.8% | +11.7% to +43.1% | 5 | 1 | +15.0% | 8 |
| FY24E $9.15 (2024-05-01 to 2024-07-26) | 13 | +28.2% | +17.2% to +39.0% | 3 | 0 | +14.8% | 10 |
| FY24E $9.43 (2024-08-02 to 2024-10-25) | 13 | +36.5% | +8.7% to +56.7% | 9 | 6 | +23.2% | 4 |
| FY24E $9.5 (2024-11-01 to 2024-12-20) | 8 | -4.8% | -15.2% to +12.9% | 0 | 0 | +7.2% | 8 |
| latest print Q3 FY23 (2024-01-05 to 2024-01-26) | 4 | +40.6% | +38.4% to +43.8% | 4 | 0 | +38.2% | 0 |
| latest print Q4 FY23 (2024-02-02 to 2024-04-26) | 13 | +29.8% | +11.7% to +43.1% | 5 | 1 | +15.0% | 8 |
| latest print Q1 FY24 (2024-05-01 to 2024-07-26) | 13 | +28.2% | +17.2% to +39.0% | 3 | 0 | +14.8% | 10 |
| latest print Q2 FY24 (2024-08-02 to 2024-10-25) | 13 | +36.5% | +8.7% to +56.7% | 9 | 6 | +23.2% | 4 |
| latest print Q3 FY24 (2024-11-01 to 2024-12-20) | 8 | -4.8% | -15.2% to +12.9% | 0 | 0 | +7.2% | 8 |
3y: none yet
1y range -24.2 51.6 excess 2y -34.2 12.3
drawdown -34.7 -33.6

No date of 2025 or 2026 has a two-year horizon yet.

landing {'XBULL': 132, 'BULL': 23}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "CYCLICAL", "reviewed": "2026-09-22", "risk": 1, "why": "Eaton: electrical equipment; AI data-center '}
2022-01-07 167.85 RICH FY21E $5.09 Q3 FY21 43.9 40.7 32.2 111.1 16.8 -27.1 False XBULL
2022-01-14 170.92 RICH FY21E $5.09 Q3 FY21 45.6 40.2 32.2 105.1 15.6 -26.8 False XBULL
2022-01-21 160.54 RICH FY21E $5.09 Q3 FY21 56.5 43.4 32.2 129.3 23.9 -22.5 False XBULL
2022-01-28 156.69 RICH FY21E $5.09 Q3 FY21 61.2 48.0 32.2 106.2 28.1 -22.5 False XBULL
2022-02-04 151.0 RICH FY22E $6.25 Q4 FY21 83.3 70.2 32.2 115.3 34.1 -20.6 False XBULL
2022-02-11 150.66 RICH FY22E $6.25 Q4 FY21 88.9 72.2 32.2 117.0 35.8 -20.6 False XBULL
2022-02-18 153.36 RICH FY22E $6.25 Q4 FY21 85.3 67.3 32.2 111.0 34.8 -20.6 False XBULL
2022-02-25 154.12 RICH FY22E $6.25 Q4 FY21 89.2 70.2 32.2 93.3 35.2 -20.6 False XBULL
2022-03-04 149.78 RICH FY22E $6.25 Q4 FY21 102.5 80.9 32.2 93.4 40.9 -20.6 False XBULL
2022-03-11 146.92 RICH FY22E $6.25 Q4 FY21 103.9 79.1 32.2 99.4 45.3 -20.6 False XBULL
2022-03-18 155.58 RICH FY22E $6.25 Q4 FY21 96.4 78.1 32.2 93.7 38.9 -20.6 False XBULL
2022-03-25 154.18 RICH FY22E $6.25 Q4 FY21 106.7 89.0 32.2 101.5 42.0 -20.6 False XBULL
2022-04-01 151.81 RICH FY22E $6.25 Q4 FY21 110.0 91.8 32.2 89.3 45.9 -18.5 False XBULL
2022-04-08 145.18 RICH FY22E $6.25 Q4 FY21 129.1 110.3 32.2 80.6 54.6 -18.5 False XBULL
2022-04-14 139.91 RICH FY22E $6.25 Q4 FY21 132.5 112.8 32.2 106.2 62.4 -18.5 False XBULL
2022-04-22 146.04 RICH FY22E $6.25 Q4 FY21 115.6 95.2 32.2 90.1 57.8 -18.5 False XBULL
2022-04-29 145.02 RICH FY22E $6.25 Q4 FY21 129.8 102.8 32.2 107.8 61.1 -18.5 False XBULL
2022-05-04 149.93 RICH FY22E $6.19 Q1 FY22 118.9 96.7 32.2 107.0 57.3 -18.5 False XBULL
2022-05-13 141.33 RICH FY22E $6.19 Q1 FY22 137.4 104.4 32.2 141.7 69.6 -18.5 False XBULL
2022-05-20 134.14 RICH FY22E $6.19 Q1 FY22 153.6 114.2 32.2 152.8 81.1 -18.5 False XBULL
2022-05-27 139.82 RICH FY22E $6.19 Q1 FY22 148.8 118.1 32.2 142.5 75.8 -18.5 False XBULL
2022-06-03 140.35 RICH FY22E $6.19 Q1 FY22 136.1 104.4 32.2 139.9 77.1 -18.5 False XBULL
2022-06-10 137.03 RICH FY22E $6.19 Q1 FY22 140.8 100.0 32.2 144.6 83.3 -18.5 False XBULL
2022-06-17 125.52 RICH FY22E $6.19 Q1 FY22 164.7 112.0 32.2 172.0 102.2 -18.5 False XBULL
2022-06-24 131.83 RICH FY22E $6.19 Q1 FY22 149.6 107.0 32.2 168.6 94.1 -18.5 False XBULL
2022-07-01 127.37 RICH FY22E $6.19 Q1 FY22 150.7 104.1 32.2 187.3 102.7 -18.5 False XBULL
2022-07-08 127.82 RICH FY22E $6.19 Q1 FY22 155.0 108.7 32.2 187.8 103.5 -18.5 False XBULL
2022-07-15 128.99 RICH FY22E $6.19 Q1 FY22 158.9 109.6 32.2 189.2 103.6 -18.5 False XBULL
2022-07-22 136.65 RICH FY22E $6.19 Q1 FY22 139.5 95.7 32.2 180.7 93.7 -18.5 False XBULL
2022-07-29 148.39 RICH FY22E $6.19 Q1 FY22 104.6 69.1 32.2 170.2 79.7 -18.5 False XBULL
2022-08-03 148.7 RICH FY22E $6.19 Q2 FY22 93.1 61.3 32.2 163.7 80.2 -18.5 False XBULL
2022-08-12 152.44 RICH FY22E $6.19 Q2 FY22 93.8 65.9 32.2 145.6 76.7 -20.1 False XBULL
2022-08-19 150.84 RICH FY22E $6.19 Q2 FY22 101.6 65.9 32.2 138.7 79.7 -20.1 False XBULL
2022-08-26 141.08 RICH FY22E $6.19 Q2 FY22 115.5 73.8 32.2 157.4 93.2 -20.1 False XBULL
2022-09-02 137.3 RICH FY22E $6.19 Q2 FY22 128.7 81.6 32.2 158.5 99.5 -20.1 False XBULL
2022-09-09 145.71 RICH FY22E $6.19 Q2 FY22 103.5 65.8 32.2 146.6 88.6 -20.1 False XBULL
2022-09-16 138.27 RICH FY22E $6.19 Q2 FY22 126.8 77.8 32.2 176.5 99.8 -20.1 False XBULL
2022-09-23 134.14 RICH FY22E $6.19 Q2 FY22 151.1 92.6 32.2 183.0 107.6 -20.1 False XBULL
2022-09-30 133.36 RICH FY22E $6.19 Q2 FY22 153.8 89.4 32.2 189.0 110.5 -20.1 False XBULL
2022-10-07 136.83 RICH FY22E $6.19 Q2 FY22 149.7 89.5 32.2 179.2 107.0 -20.1 False XBULL
2022-10-14 134.31 RICH FY22E $6.19 Q2 FY22 162.6 95.4 32.2 187.0 112.7 -20.1 False XBULL
2022-10-21 139.33 RICH FY22E $6.19 Q2 FY22 154.2 94.6 32.2 176.0 107.1 -20.1 False XBULL
2022-10-28 150.28 RICH FY22E $6.19 Q2 FY22 134.6 81.8 32.2 157.6 94.0 -20.1 False XBULL
2022-11-02 150.61 RICH FY22E $6.05 Q3 FY22 127.1 71.2 32.2 160.7 94.9 -20.1 False XBULL
2022-11-11 161.6 RICH FY22E $6.05 Q3 FY22 134.6 81.0 32.2 134.7 83.7 -20.1 False XBULL
2022-11-18 165.01 RICH FY22E $6.05 Q3 FY22 121.2 69.3 32.2 111.9 81.5 -20.1 False XBULL
2022-11-25 166.11 RICH FY22E $6.05 Q3 FY22 131.1 79.2 32.2 109.5 81.9 -20.1 False XBULL
2022-12-02 163.31 RICH FY22E $6.05 Q3 FY22 132.3 80.7 32.2 110.9 86.6 -20.1 False XBULL
2022-12-09 158.28 RICH FY22E $6.05 Q3 FY22 134.6 77.4 32.2 123.1 94.3 -20.1 False XBULL
2022-12-16 154.5 RICH FY22E $6.05 Q3 FY22 134.5 73.2 32.2 120.9 100.6 -20.1 False XBULL
2022-12-23 156.8 RICH FY22E $6.05 Q3 FY22 120.0 61.1 32.2 113.1 99.0 -20.1 False XBULL
2022-12-30 156.95 RICH FY22E $6.05 Q3 FY22 116.4 59.0 32.2 111.7 99.8 -20.1 False XBULL
2023-01-06 161.1 RICH FY22E $6.05 Q3 FY22 120.8 63.9 32.2 113.7 95.7 -20.1 False XBULL
2023-01-13 164.45 RICH FY22E $6.05 Q3 FY22 111.7 62.3 32.2 109.0 92.8 -20.1 False XBULL
2023-01-20 155.51 RICH FY22E $6.05 Q3 FY22 127.3 72.9 32.2 124.4 105.0 -20.1 False XBULL
2023-01-27 162.24 RICH FY22E $6.05 Q3 FY22 96.5 45.3 32.2 117.3 97.9 -20.1 False XBULL
2023-02-03 163.24 RICH FY22E $6.05 Q3 FY22 97.6 49.3 32.2 129.0 97.4 -20.1 False XBULL
2023-02-09 167.27 RICH FY23E $7.11 Q4 FY22 91.5 40.5 32.2 132.2 93.2 -20.1 False XBULL
2023-02-17 175.24 RICH FY23E $7.11 Q4 FY22 80.5 27.5 32.2 129.9 84.8 -20.1 False XBULL
2023-02-24 173.25 RICH FY23E $7.11 Q4 FY22 71.5 17.3 32.2 122.8 87.1 -23.2 False XBULL
2023-03-03 177.55 RICH FY23E $7.11 Q4 FY22 60.4 12.6 32.2 106.2 82.6 -26.2 False XBULL
2023-03-10 170.3 RICH FY23E $7.11 Q4 FY22 67.3 18.5 32.2 118.8 90.2 -26.5 False XBULL
2023-03-17 160.15 RICH FY23E $7.11 Q4 FY22 90.2 41.6 32.2 134.5 102.2 -26.5 False XBULL
2023-03-24 163.64 RICH FY23E $7.11 Q4 FY22 89.6 41.0 32.2 135.7 97.7 -26.5 False XBULL
2023-03-31 171.34 RICH FY23E $7.11 Q4 FY22 64.3 25.2 32.2 107.3 88.6 -27.4 False BULL
2023-04-06 156.25 RICH FY23E $7.11 Q4 FY22 62.5 35.6 32.2 140.3 106.1 -34.7 False BULL
2023-04-14 161.82 RICH FY23E $7.11 Q4 FY22 76.3 42.2 32.2 155.5 98.3 -34.7 False XBULL
2023-04-21 162.88 RICH FY23E $7.11 Q4 FY22 63.8 35.8 32.2 158.7 96.6 -34.7 False BULL
2023-04-28 167.12 RICH FY23E $7.11 Q4 FY22 76.6 40.8 32.2 154.1 91.2 -34.7 False XBULL
2023-05-03 172.38 RICH FY23E $7.28 Q1 FY23 78.1 35.8 32.2 153.6 85.2 -34.7 False XBULL
2023-05-12 168.58 RICH FY23E $7.28 Q1 FY23 95.5 50.5 32.2 145.2 89.0 -34.7 False XBULL
2023-05-19 174.15 RICH FY23E $7.28 Q1 FY23 93.4 48.0 32.2 120.3 82.9 -34.7 False XBULL
2023-05-26 182.46 RICH FY23E $7.28 Q1 FY23 80.1 38.9 32.2 127.4 74.4 -34.7 False XBULL
2023-06-02 186.48 RICH FY23E $7.28 Q1 FY23 75.0 33.3 32.2 130.3 70.6 -34.7 False XBULL
2023-06-09 187.3 RICH FY23E $7.28 Q1 FY23 78.0 35.3 32.2 120.8 69.9 -34.7 False XBULL
2023-06-16 191.26 RICH FY23E $7.28 Q1 FY23 80.7 40.8 32.2 119.4 66.5 -34.7 False XBULL
2023-06-23 194.46 RICH FY23E $7.28 Q1 FY23 75.1 33.3 32.2 114.5 63.8 -34.7 False XBULL
2023-06-30 201.1 RICH FY23E $7.28 Q1 FY23 81.3 38.7 32.2 117.8 58.7 -34.7 False XBULL
2023-07-07 198.46 RICH FY23E $7.28 Q1 FY23 84.4 39.7 32.2 105.3 61.2 -34.7 False XBULL
2023-07-14 203.46 RICH FY23E $7.28 Q1 FY23 80.8 38.6 32.2 110.0 57.5 -34.7 False XBULL
2023-07-21 207.69 RICH FY23E $7.28 Q1 FY23 83.6 41.4 32.2 99.7 54.9 -34.7 False XBULL
2023-07-28 203.3 RICH FY23E $7.28 Q1 FY23 96.9 54.4 32.2 95.8 59.0 -34.7 False XBULL
2023-08-02 218.87 RICH FY23E $7.56 Q2 FY23 77.7 36.4 32.2 95.1 48.4 -34.7 False XBULL
2023-08-11 218.36 RICH FY23E $7.56 Q2 FY23 68.5 22.6 32.2 115.9 49.6 -34.7 False XBULL
2023-08-18 214.65 RICH FY23E $7.56 Q2 FY23 68.3 17.7 32.2 106.6 52.7 -34.7 False XBULL
2023-08-25 224.25 RICH FY23E $7.56 Q2 FY23 57.6 8.4 32.2 87.9 46.6 -34.7 False XBULL
2023-09-01 233.67 RICH FY23E $7.56 Q2 FY23 52.7 6.7 32.2 72.4 41.1 -34.7 False XBULL
2023-09-08 236.13 RICH FY23E $7.56 Q2 FY23 51.3 2.5 32.2 83.9 40.1 -34.7 False XBULL
2023-09-15 217.64 RICH FY23E $7.56 Q2 FY23 76.1 24.2 32.2 85.8 52.6 -34.7 False XBULL
2023-09-22 212.66 RICH FY23E $7.56 Q2 FY23 81.5 23.3 32.2 113.8 56.6 -34.7 False XBULL
2023-09-29 213.28 RICH FY23E $7.56 Q2 FY23 75.8 17.2 32.2 108.8 56.5 -34.7 False XBULL
2023-10-06 210.19 RICH FY23E $7.56 Q2 FY23 84.5 24.8 32.2 117.5 59.3 -34.7 False XBULL
2023-10-13 208.6 RICH FY23E $7.56 Q2 FY23 83.7 26.7 32.2 111.1 60.9 -34.7 False XBULL
2023-10-20 193.99 RICH FY23E $7.56 Q2 FY23 98.7 35.9 32.2 103.1 73.3 -34.7 False XBULL
2023-10-27 195.31 RICH FY23E $7.56 Q2 FY23 98.4 28.1 32.2 102.9 72.4 -34.7 False XBULL
2023-11-01 214.83 RICH FY23E $7.84 Q3 FY23 81.2 16.5 32.2 77.8 57.1 -34.7 False XBULL
2023-11-10 221.82 RICH FY23E $7.84 Q3 FY23 74.7 16.8 32.2 65.2 52.4 -34.7 False XBULL
2023-11-17 227.8 RICH FY23E $7.84 Q3 FY23 53.9 3.1 32.2 53.4 48.4 -34.7 False XBULL
2023-11-24 228.72 RICH FY23E $7.84 Q3 FY23 47.9 -2.1 32.2 45.0 47.5 -34.7 False XBULL
2023-12-01 230.46 RICH FY23E $7.84 Q3 FY23 50.8 -0.4 32.2 57.8 46.1 -34.7 False XBULL
2023-12-08 232.31 RICH FY23E $7.84 Q3 FY23 51.2 -0.4 32.2 46.9 44.7 -34.7 False XBULL
2023-12-15 237.41 RICH FY23E $7.84 Q3 FY23 43.7 -4.0 32.2 34.2 41.4 -34.7 False XBULL
2023-12-22 238.64 RICH FY23E $7.84 Q3 FY23 37.6 -10.0 32.2 43.2 40.5 -34.7 False XBULL
2023-12-29 240.82 RICH FY23E $7.84 Q3 FY23 36.8 -11.0 32.2 None 39.1 -34.7 False XBULL
2024-01-05 234.86 RICH FY23E $7.84 Q3 FY23 40.6 -9.5 32.2 None 42.6 -34.7 False XBULL
2024-01-12 242.11 RICH FY23E $7.84 Q3 FY23 39.2 -9.6 32.2 None 38.2 -34.7 False XBULL
2024-01-19 244.6 RICH FY23E $7.84 Q3 FY23 43.8 -2.6 32.2 None 36.7 -34.7 False XBULL
2024-01-26 245.89 RICH FY23E $7.84 Q3 FY23 38.4 -6.7 32.2 None 35.8 -34.7 False XBULL
2024-02-02 270.1 RICH FY24E $8.89 Q4 FY23 36.0 -7.6 32.2 None 23.8 -34.7 False XBULL
2024-02-09 277.96 RICH FY24E $8.89 Q4 FY23 38.5 -2.8 32.2 None 20.7 -34.7 False XBULL
2024-02-16 277.52 RICH FY24E $8.89 Q4 FY23 43.1 3.8 32.2 None 21.4 -34.7 False XBULL
2024-02-23 284.93 RICH FY24E $8.89 Q4 FY23 29.8 -7.3 32.2 None 18.6 -34.7 True XBULL
2024-03-01 293.7 RICH FY24E $8.89 Q4 FY23 30.7 -5.9 32.2 None 15.6 -34.7 True XBULL
2024-03-08 297.49 RICH FY24E $8.89 Q4 FY23 19.2 -15.0 32.2 None 14.7 -34.7 True BULL
2024-03-15 297.9 RICH FY24E $8.89 Q4 FY23 22.0 -10.4 32.2 None 15.0 -34.7 True BULL
2024-03-22 316.58 RICH FY24E $8.89 Q4 FY23 15.3 -12.0 32.2 None 8.6 -34.7 True BULL
2024-03-28 312.68 RICH FY24E $8.89 Q4 FY23 16.9 -7.1 32.2 None 10.4 -34.7 True BULL
2024-04-05 330.51 RICH FY24E $8.89 Q4 FY23 11.7 -17.6 32.2 None 5.0 -34.7 True BULL
2024-04-12 318.5 RICH FY24E $8.89 Q4 FY23 29.1 -6.8 32.2 None 9.7 -34.7 True XBULL
2024-04-19 303.02 RICH FY24E $8.89 Q4 FY23 36.7 -9.6 32.2 None 16.0 -34.7 False XBULL
2024-04-26 324.3 RICH FY24E $8.89 Q4 FY23 33.2 -10.1 32.2 None 9.3 -34.7 False XBULL
2024-05-01 312.03 RICH FY24E $9.15 Q1 FY24 39.0 -8.0 32.2 None 14.3 -34.7 False XBULL
2024-05-10 330.57 RICH FY24E $9.15 Q1 FY24 24.0 -20.5 32.2 None 8.6 -34.7 True XBULL
2024-05-17 330.24 RICH FY24E $9.15 Q1 FY24 23.4 -18.9 32.2 None 9.2 -34.7 True XBULL
2024-05-24 340.89 RICH FY24E $9.15 Q1 FY24 17.2 -26.4 32.2 None 6.1 -34.7 True XBULL
2024-05-31 332.85 RICH FY24E $9.15 Q1 FY24 22.8 -23.4 32.2 None 9.1 -34.7 True XBULL
2024-06-07 314.83 RICH FY24E $9.15 Q1 FY24 28.4 -12.5 32.2 None 15.9 -34.7 True XBULL
2024-06-14 319.02 RICH FY24E $9.15 Q1 FY24 25.3 -14.1 32.2 None 14.8 -34.7 True BULL
2024-06-21 320.06 RICH FY24E $9.15 Q1 FY24 34.4 -5.5 32.2 None 14.8 -34.7 False XBULL
2024-06-28 313.55 RICH FY24E $9.15 Q1 FY24 31.1 -5.6 32.2 None 17.6 -34.7 True XBULL
2024-07-05 317.37 RICH FY24E $9.15 Q1 FY24 28.2 -8.8 32.2 None 16.5 -34.7 True XBULL
2024-07-12 330.48 RICH FY24E $9.15 Q1 FY24 25.7 -11.7 32.2 None 12.1 -34.7 True XBULL
2024-07-19 311.89 RICH FY24E $9.15 Q1 FY24 30.9 -7.2 32.2 None 19.0 -34.7 True XBULL
2024-07-26 297.79 RICH FY24E $9.15 Q1 FY24 38.5 0.0 32.2 None 24.8 -34.7 False XBULL
2024-08-02 280.26 RICH FY24E $9.43 Q2 FY24 51.1 8.1 32.2 None 32.7 -34.7 False BULL
2024-08-09 291.64 RICH FY24E $9.43 Q2 FY24 56.7 8.9 32.2 None 28.0 -34.7 False XBULL
2024-08-16 296.68 RICH FY24E $9.43 Q2 FY24 55.0 12.3 32.2 None 26.5 -34.7 False XBULL
2024-08-23 300.0 RICH FY24E $9.43 Q2 FY24 42.5 3.7 32.2 None 25.7 -34.7 False BULL
2024-08-30 306.93 RICH FY24E $9.43 Q2 FY24 34.0 -5.1 32.2 None 23.2 -34.7 False BULL
2024-09-06 284.97 RICH FY24E $9.43 Q2 FY24 47.1 1.9 32.2 None 33.0 -34.7 False BULL
2024-09-13 305.8 RICH FY24E $9.43 Q2 FY24 41.8 3.2 32.2 None 24.3 -34.7 False XBULL
2024-09-20 330.6 RICH FY24E $9.43 Q2 FY24 31.0 -5.6 32.2 None 15.2 -34.7 True XBULL
2024-09-27 328.45 RICH FY24E $9.43 Q2 FY24 36.5 -1.1 32.2 None 16.4 -34.7 False XBULL
2024-10-04 333.05 RICH FY24E $9.43 Q2 FY24 33.5 -3.4 32.2 None 15.1 -34.7 False XBULL
2024-10-11 341.39 RICH FY24E $9.43 Q2 FY24 28.3 -8.6 32.2 None 12.6 -34.7 True XBULL
2024-10-18 348.18 RICH FY24E $9.43 Q2 FY24 14.8 -18.3 32.2 None 10.7 -34.7 True BULL
2024-10-25 344.49 RICH FY24E $9.43 Q2 FY24 8.7 -25.1 32.2 None 11.9 -34.7 True BULL
2024-11-01 335.0 RICH FY24E $9.5 Q3 FY24 12.9 -22.0 32.2 None 15.1 -34.7 True BULL
2024-11-08 366.67 RICH FY24E $9.5 Q3 FY24 -4.8 -30.2 32.2 None 5.0 -34.7 True BULL
2024-11-15 358.99 RICH FY24E $9.5 Q3 FY24 0.7 -30.6 32.2 None 7.2 -34.7 True BULL
2024-11-22 377.41 RICH FY24E $9.5 Q3 FY24 -15.2 -33.6 32.2 None 1.9 -34.7 True BULL
2024-11-29 375.42 RICH FY24E $9.5 Q3 FY24 -10.9 -34.2 32.2 None 2.4 -34.7 True BULL
2024-12-06 371.22 RICH FY24E $9.5 Q3 FY24 -5.4 -27.6 32.2 None 3.6 -33.6 True BULL
2024-12-13 356.01 RICH FY24E $9.5 Q3 FY24 -7.6 -26.8 32.2 None 8.0 -33.6 True BULL
2024-12-20 338.12 RICH FY24E $9.5 Q3 FY24 1.7 -23.9 32.2 None 13.7 -33.6 True BULL
no 2-year horizon yet: 104 ['2024-12-27'] ['2026-12-18']

### What the labels suggest for 2022-2026 (hypotheses only)

- **155 of the 259 dates can be scored over two years, and all 155 are RICH.** The label held on 30, all between 2024-02-23 and 2024-12-20. On the 104 dates of 2022 and 2023 it was wrong every time: the shares returned 37% to 165% and cleared the hurdle on every date.
- **The label did not separate the dates, but the figure under it did.** Below the 80th percentile of the stock's own P/E range 35 of 35 dates cleared the hurdle and beat SPY, from the 80th to the 90th 47 of 47, and from the 90th up 43 and 23 of 73. The percentile's rank
  correlation is -0.86 with the two-year return and -0.84 with the return over SPY; the distance to the panic floor behaves the same way (-0.86, -0.84). Lower prices raise the return by arithmetic when the end prices overlap, so this is weaker than it looks.
- **The turn came at 35 to 40 times earnings.** The eight dates of November and December 2024 returned -15% to +13% over two years and trailed SPY by 22 to 34 points.
- **Why RICH was wrong in 2022-2023: the earnings.** Reported EPS went from $5.34 (2021) to $9.50 (2024), 21% a year. The model's BASE was 6% to 13% a year on those dates and BULL no higher, because the decade behind it held Eaton's slow years. Two years later
  132 of 155 prices lay nearest XBULL and 23 nearest BULL.
- **The signals did not help:** the proxy composite has the wrong sign (-0.17, -0.24). The latest quarter's organic growth has the right one (+0.40, +0.29).
- **The one FAIR date of April 2025** (2025-04-04, 22.8 times earnings) returned 48% in a year, 17 points more than SPY.
- **One-year view of 2025** (51 dates): 30 returned 15% or more and 19 beat SPY. The 28 dates from June on have a median of +12.6%, and 6 beat SPY.
- **Not scored:** the dates from 2024-12-27 over two years, and those from 2025-12-26 over one.

**What could be used from this, once tested elsewhere:** when every date carries the same label, read the percentile and the multiple, not the label. For a company whose growth has just stepped up, a ten-year look back sets both the multiple and the growth too low, and RICH then
says "expensive against the old company". These are overlapping windows on one stock in one boom, about two independent observations, and they are not evidence for a rule.

# ETN across 2008-2026 (HINDSIGHT)

Computed on 2026-12-24 by `python3 retro/tools/all_years_summary.py ETN` from the archived models and outcomes; nothing was rebuilt. Labels and hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a
label adds information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 886 scored dates overlap heavily: they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 183 | 166 (91%) | 67% | +71.4% | +26.3 | 90% |
| FAIR | 71 | 35 (49%) | 41% | +40.2% | +3.3 | 58% |
| RICH | 632 | 258 (41%) | 33% | +31.1% | +3.2 | 55% |
| All | 886 | 459 (52%) |  | +37.2% | +9.2 | 62% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 41.15-96.68 | 38/12/2 | -1.5% | +7.5 | 14 | 48 of 52 |
| 2009 | 31.11-66.21 | 16/0/37 | +112.9% | +65.8 | 52 | 16 of 53 |
| 2010 | 62.00-101.51 | 0/10/42 | +24.6% | -5.4 | 16 | 30 of 52 |
| 2011 | 34.73-112.44 | 49/0/3 | +39.6% | +10.3 | 32 | 39 of 52 |
| 2012 | 38.09-53.84 | 38/14/0 | +54.5% | +12.4 | 51 | 50 of 52 |
| 2013 | 55.75-76.75 | 0/5/48 | +5.3% | -26.5 | 0 | 48 of 53 |
| 2014 | 58.92-78.57 | 0/0/51 | -8.5% | -23.0 | 0 | 51 of 51 |
| 2015 | 49.74-73.32 | 0/10/43 | +22.3% | +1.3 | 21 | 25 of 53 |
| 2016 | 47.86-69.53 | 0/4/48 | +33.1% | -1.6 | 30 | 22 of 52 |
| 2017 | 67.93-81.51 | 0/0/52 | +13.8% | -9.5 | 0 | 45 of 52 |
| 2018 | 66.37-88.50 | 0/2/50 | +23.6% | +4.5 | 13 | 13 of 52 |
| 2019 | 68.53-94.99 | 39/10/3 | +89.0% | +38.7 | 52 | 39 of 52 |
| 2020 | 64.93-121.90 | 3/4/46 | +55.0% | +28.4 | 52 | 3 of 53 |
| 2021 | 117.70-172.82 | 0/0/52 | +35.1% | +30.8 | 33 | 0 of 52 |
| 2022 | 125.52-170.92 | 0/0/52 | +127.9% | +81.0 | 52 | 0 of 52 |
| 2023 | 155.51-240.82 | 0/0/52 | +77.8% | +33.3 | 52 | 0 of 52 |
| 2024 | 234.86-377.41 | 0/0/51 | +29.8% | -8.8 | 21 | 30 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 115 | +87.7% | +38.2 | 100% |
| tier ACCUMULATE | 91 | +41.0% | +8.5 | 78% |
| tier WATCHLIST | 44 | +39.4% | -1.1 | 48% |
| tier AVOID | 636 | +30.6% | +2.5 | 54% |
| price below the EPP floor | 92 | +78.8% | +28.7 | 96% |
| price above the EPP floor | 794 | +34.8% | +5.7 | 58% |
| CHEAP on the highest EPS of the history | 171 | +67.8% | +24.7 | 89% |
| CHEAP on a lower EPS | 12 | +181.3% | +109.9 | 100% |
| label holds in every robustness variant | 633 | +34.4% | +12.0 | 61% |
| label changes in some variant | 253 | +40.4% | +9.1 | 66% |

- **CHEAP carried the information.** It was right on 91% of its 183 dates against 67% for calling every date CHEAP, with a median of +71% over two years. FAIR was right on 49% against 41%.
- **RICH beat its base rate only because it stopped working late.** It was right on 41% against 33%. To 2017 it held on 215 of 326 dates (66%), in 2018 on 13 of 50, from 2019 to 2023 on none of 205, and in 2024 on 30 of 51.
- **The tiers rank at the top:** BUY beat SPY on all 115 of its dates (median +88%), ACCUMULATE on 78%, WATCHLIST on 48% and AVOID on 54%.
- **Below the EPP floor 88 of 92 dates beat SPY,** above it 463 of 794. All 92 lie in 2008, 2009, 2011 and 2012. The stock has not been below the floor since.
- **Across all dates no measure ranks the returns well:** Ratio B -0.25, the P/E percentile -0.16, the EPP gap -0.07, the entry price -0.04, the adjusted gap +0.03, the proxy composite -0.04. Inside single years the percentile is right in 15 of 17, but the end prices of
  one year's dates overlap, so a lower entry price raises the return by arithmetic. The figure across all dates is the harder test, and it fails because the high multiples of 2020-2023 were followed by the best returns.
- **EPS below an earlier peak was no warning:** the 12 CHEAP dates of that kind returned a median of +181%, and the 202 RICH ones beat SPY on 74%.
- **The kind** is DURABLE throughout.
- **Not scored yet:** the 52 dates from 2024-12-27 to 2025-12-19 have a one-year return: the RICH ones a median of +17.6%, and 18 of 51 beat SPY. The last date, 2026-12-18, is RICH, tier AVOID, at $335.34.
- **Hypotheses, to test elsewhere and never to fold into ETN's method:** (1) CHEAP and a price below the floor are worth more than RICH, because a low multiple of the stock's own past was followed by a recovery each time, while a high one can stay; (2) RICH is weak evidence
  once the company has sold a large part of its business or its growth has stepped up, since the ten years behind the label then describe another company.
