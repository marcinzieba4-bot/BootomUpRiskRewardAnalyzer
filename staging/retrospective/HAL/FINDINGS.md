# HAL retrospective findings (hindsight)

Patterns seen in `outcome.json` for the HAL weekly dates: this first part covers the 105 from 2008-01-04 to 2009-12-31 (the 209 of 2010-2013, the 208 of 2014-2017, the 209 of 2018-2021 and the 259 of 2022-2026 follow below, then a section across all years), all Halliburton Company (NYSE: HAL). They are **labels and
hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's. The batch was scored only after its point-in-time build,
validation outputs, README section and firewall result were committed and pushed (9157b0c09, 5d6c9bd0e, 27f361d4e, c404af25a), on 2026-12-23. The one-line 2026
profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today CYCLICAL, risk 2, as then) was first seen there. Every date has its
6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP
should clear the hurdle or beat the benchmark (SPY). The tables come from `retro/generators/hal/findings_tables.py 2008,2009`.


## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -15.9% | -51.8% to +192.6% | 12 | 21 | -33.4% | 21 |
| FY07E $2.16 (2008-01-04 to 2008-01-25) | 4 | -3.9% | -15.9% to +7.3% | 0 | 4 | -28.0% | 4 |
| FY08E $2.66 (2008-01-31 to 2008-12-26) | 48 | -19.4% | -51.8% to +192.6% | 12 | 17 | -33.4% | 17 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | -3.9% | -15.9% to +7.3% | 0 | 4 | -28.0% | 4 |
| latest print Q4 2007 (2008-01-31 to 2008-04-18) | 12 | -14.6% | -31.8% to -9.8% | 0 | 4 | -33.4% | 4 |
| latest print Q1 2008 (2008-04-24 to 2008-07-18) | 13 | -42.5% | -51.8% to -23.9% | 0 | 0 | -42.7% | 0 |
| latest print Q2 2008 (2008-07-24 to 2008-10-17) | 13 | -20.9% | -37.2% to +103.6% | 2 | 3 | -25.5% | 3 |
| latest print Q3 2008 (2008-10-22 to 2008-12-26) | 10 | +131.9% | +64.6% to +192.6% | 10 | 10 | +77.4% | 10 |
3y (52 dates with one): 12 of 52 cleared, 42 beat SPY; range -15.6% to +166.2%
1-year total returns: -60.9% to 97.3%. 2-year return less SPY: -36.3 to 147.7 points.
Deepest fall inside the two years: -75.0% to -39.5%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +118.6% | +9.7% to +214.6% | 40 | 50 | +72.3% | 50 |
| FY08E $2.66 (2009-01-02 to 2009-01-23) | 4 | +118.7% | +106.0% to +129.5% | 4 | 4 | +74.1% | 4 |
| FY09E $2.17 (2009-01-28 to 2009-04-17) | 12 | +180.5% | +129.1% to +214.6% | 12 | 12 | +102.2% | 12 |
| FY09E $2.91 (2009-04-23 to 2009-12-31) | 37 | +72.2% | +9.7% to +189.3% | 24 | 34 | +65.9% | 34 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +118.7% | +106.0% to +129.5% | 4 | 4 | +74.1% | 4 |
| latest print Q4 2008 (2009-01-28 to 2009-04-17) | 12 | +180.5% | +129.1% to +214.6% | 12 | 12 | +102.2% | 12 |
| latest print Q1 2009 (2009-04-23 to 2009-07-17) | 13 | +123.5% | +103.1% to +189.3% | 13 | 13 | +74.0% | 13 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +54.7% | +20.6% to +151.0% | 9 | 13 | +70.2% | 13 |
| latest print Q3 2009 (2009-10-21 to 2009-12-31) | 11 | +22.1% | +9.7% to +36.4% | 2 | 8 | +46.3% | 8 |
3y (53 dates with one): 23 of 53 cleared, 22 beat SPY; range +2.5% to +137.5%
1-year total returns: 2.8% to 113.2%. 2-year return less SPY: -8.5 to 131.3 points.
Deepest fall inside the two years: -49.9% to -39.5%.

## What the labels suggest (hypotheses only)

- **One class, two opposite outcomes.** CHEAP and BUY on all 105 dates held on 71, and 52 cleared the hurdle. It held on the first 8 dates (to 2008-02-22, only by losing less than SPY), on none of the 31
  from 2008-02-29 to 2008-09-26, and on 63 of the 66 from 2008-10-03. A class that never changes cannot tell these stretches apart.
- **The early calls failed on the earnings base and the multiple together.** From 2008-04-24 to 07-18 the price was 17-20 times a record EPS, against a median of 19 times that includes the trough years
  1999, 2000, 2003 and 2004. The two-year return was -24% to -52%. The checks that asked for some caution were
  a three-year window (22 classes, the first on 2008-04-18) and the five signals at BEAR (17, 2008-04-18 to 08-22).
- **The distance to the panic floor ordered the dates better than the class did.** At 20% or more under the floor all 37 dates held and cleared the hurdle (median +132%); from there to the floor 19 of 19 held;
  up to 30% above it 15 of 28; more than 30% above it 0 of 21 (median -39%). The rank correlation of the gap with the two-year return is -0.90. The price alone gives -0.96, so this is mostly one crash seen twice.
- **The signals did not order the dates.** The rank correlation of the proxy composite is -0.03: it was 2.55-2.75 before and after the fall, and at its low (1.65) in late 2009 returns were small but positive.
- **The stale EPS anchor did no harm here** ($2.91 through 2009 against $1.90 over the last four quarters), because the price had fallen further than the earnings. The recast of 2008 from $2.17 to $2.91 changed no class.

**What could be used from this, once tested elsewhere:** for a cyclical company on record earnings, a CHEAP that rests on a median P/E from trough years deserves a second look at the EPS the multiple is
applied to, and the gap to the floor may be worth more than the class. Both are observations on one stock through one crash, with overlapping two-year windows (effectively two or three independent
observations). They are not evidence for a rule.

# 2010-2013 (hindsight)

The 209 weekly dates from 2010-01-08 to 2013-12-31, scored on 2026-12-23 only after their build, README part and firewall result were committed and pushed (f1e3efa0e, f69a368f5, 26b6849f7,
629e0331f). The section above was not read before then. FAIR is held when the return lands within 15 points of SPY's, RICH when it misses the hurdle and lags SPY. Tables: `findings_tables.py 2010,2011,2012,2013`.

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-01-22) | 3 | +4.6% | +1.9% to +18.5% | 0 | 0 | +26.2% | 0 |
| class RICH, legacy tier WATCHLIST (2010-01-29 to 2010-11-05) | 13 | +15.0% | +3.4% to +32.7% | 1 | 2 | +38.6% | 11 |
| class RICH, legacy tier AVOID (2010-02-12 to 2010-12-31) | 29 | +4.8% | -18.1% to +29.8% | 0 | 1 | +9.0% | 28 |
| class FAIR, legacy tier WATCHLIST (2010-05-28 to 2010-08-20) | 5 | +27.3% | +5.2% to +28.9% | 0 | 1 | +40.6% | 3 |
| class FAIR, legacy tier ACCUMULATE (2010-06-04 to 2010-06-11) | 2 | +30.9% | +15.7% to +30.9% | 0 | 1 | +65.1% | 2 |
| FY09E $2.91 (2010-01-08 to 2010-01-22) | 3 | +4.6% | +1.9% to +18.5% | 0 | 0 | +26.2% | 0 |
| FY10E $1.28 (2010-01-29 to 2010-12-31) | 49 | +10.6% | -18.1% to +32.7% | 1 | 5 | +22.6% | 44 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +4.6% | +1.9% to +18.5% | 0 | 0 | +26.2% | 0 |
| latest print Q4 2009 (2010-01-29 to 2010-04-16) | 12 | +17.1% | +3.6% to +32.7% | 1 | 3 | +35.9% | 9 |
| latest print Q1 2010 (2010-04-21 to 2010-07-16) | 13 | +14.0% | +2.2% to +30.9% | 0 | 2 | +40.6% | 11 |
| latest print Q2 2010 (2010-07-21 to 2010-10-15) | 13 | +11.7% | -3.5% to +28.4% | 0 | 0 | +11.1% | 13 |
| latest print Q3 2010 (2010-10-20 to 2010-12-31) | 11 | -12.4% | -18.1% to +5.7% | 0 | 0 | -12.6% | 11 |
3y (52 dates with one): 24 of 52 cleared, 20 beat SPY; range +9.2% to +86.7%
1-year total returns: -19.5% to 119.1%. 2-year return less SPY: -37.5 to 6.3 points.
Deepest fall inside the two years: -53.4% to -49.9%.

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-07-29) | 8 | -15.4% | -17.3% to -2.5% | 0 | 0 | -27.8% | 8 |
| class RICH, legacy tier WATCHLIST (2011-01-26 to 2011-09-16) | 28 | -6.8% | -23.6% to +28.8% | 0 | 0 | -24.9% | 28 |
| class CHEAP, legacy tier ACCUMULATE (2011-08-19 to 2011-12-02) | 8 | +45.4% | +24.7% to +53.4% | 7 | 3 | +13.4% | 7 |
| class CHEAP, legacy tier BUY (2011-09-23 to 2011-12-30) | 8 | +55.4% | +48.6% to +68.3% | 8 | 7 | +32.5% | 8 |
| FY10E $1.28 (2011-01-07 to 2011-01-21) | 3 | -2.8% | -8.4% to -2.5% | 0 | 0 | -15.1% | 3 |
| FY11E $1.97 (2011-01-26 to 2011-12-30) | 49 | -3.7% | -23.6% to +68.3% | 15 | 10 | -23.0% | 48 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | -2.8% | -8.4% to -2.5% | 0 | 0 | -15.1% | 3 |
| latest print Q4 2010 (2011-01-26 to 2011-04-15) | 12 | -9.7% | -18.6% to -3.8% | 0 | 0 | -26.3% | 12 |
| latest print Q1 2011 (2011-04-20 to 2011-07-15) | 13 | -12.9% | -23.6% to -1.9% | 0 | 0 | -27.8% | 13 |
| latest print Q2 2011 (2011-07-20 to 2011-10-14) | 13 | +24.7% | -15.7% to +60.5% | 4 | 2 | -0.1% | 12 |
| latest print Q3 2011 (2011-10-20 to 2011-12-30) | 11 | +49.0% | +35.1% to +68.3% | 11 | 8 | +20.1% | 11 |
3y (52 dates with one): 11 of 52 cleared, 3 beat SPY; range +10.2% to +116.0%
1-year total returns: -45.1% to 14.3%. 2-year return less SPY: -50.4 to 8.7 points.
Deepest fall inside the two years: -53.4% to -30.7%.

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 51 | +83.9% | +17.1% to +156.3% | 46 | 43 | +70.2% | 46 |
| class CHEAP, legacy tier ACCUMULATE (2012-01-20 to 2012-01-20) | 1 | +42.4% | +42.4% to +42.4% | 1 | 0 | +26.5% | 1 |
| FY11E $1.97 (2012-01-06 to 2012-01-20) | 3 | +46.4% | +42.4% to +48.7% | 3 | 1 | +29.4% | 3 |
| FY12E $3.26 (2012-01-25 to 2012-12-28) | 49 | +84.3% | +17.1% to +156.3% | 44 | 42 | +70.6% | 44 |
| latest print Q3 2011 (2012-01-06 to 2012-01-20) | 3 | +46.4% | +42.4% to +48.7% | 3 | 1 | +29.4% | 3 |
| latest print Q4 2011 (2012-01-25 to 2012-04-13) | 12 | +62.5% | +33.6% to +83.9% | 12 | 10 | +35.8% | 12 |
| latest print Q1 2012 (2012-04-20 to 2012-07-20) | 14 | +132.9% | +85.8% to +156.3% | 14 | 14 | +79.4% | 14 |
| latest print Q2 2012 (2012-07-25 to 2012-10-12) | 12 | +98.7% | +63.8% to +137.7% | 12 | 12 | +70.6% | 12 |
| latest print Q3 2012 (2012-10-19 to 2012-12-28) | 11 | +53.4% | +17.1% to +84.3% | 6 | 6 | +79.0% | 6 |
3y (52 dates with one): 8 of 52 cleared, 1 beat SPY; range +1.6% to +68.5%
1-year total returns: 4.6% to 86.1%. 2-year return less SPY: -33.8 to 104.3 points.
Deepest fall inside the two years: -48.9% to -16.0%.

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-01-25) | 4 | +10.9% | +6.1% to +11.8% | 0 | 0 | +59.8% | 0 |
| class FAIR, legacy tier ACCUMULATE (2013-01-29 to 2013-04-24) | 9 | +10.0% | -0.4% to +20.3% | 0 | 0 | +40.1% | 0 |
| class FAIR, legacy tier WATCHLIST (2013-02-15 to 2013-08-16) | 19 | +5.9% | -10.9% to +18.3% | 0 | 0 | +22.7% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2013-04-19 to 2013-04-19) | 1 | +29.3% | +29.3% to +29.3% | 0 | 0 | +48.4% | 0 |
| class RICH, legacy tier AVOID (2013-08-23 to 2013-12-31) | 20 | -23.0% | -31.2% to -17.2% | 0 | 0 | -17.3% | 20 |
| FY12E $3.26 (2013-01-04 to 2013-01-25) | 4 | +10.9% | +6.1% to +11.8% | 0 | 0 | +59.8% | 0 |
| FY13E $2.78 (2013-01-29 to 2013-12-31) | 49 | -4.6% | -31.2% to +29.3% | 0 | 0 | +8.9% | 20 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +10.9% | +6.1% to +11.8% | 0 | 0 | +59.8% | 0 |
| latest print Q4 2012 (2013-01-29 to 2013-04-19) | 12 | +8.5% | -1.2% to +29.3% | 0 | 0 | +40.1% | 0 |
| latest print Q1 2013 (2013-04-24 to 2013-07-19) | 13 | +8.9% | -10.0% to +20.3% | 0 | 0 | +23.5% | 0 |
| latest print Q2 2013 (2013-07-23 to 2013-10-18) | 13 | -21.4% | -25.4% to -4.4% | 0 | 0 | -7.3% | 9 |
| latest print Q3 2013 (2013-10-22 to 2013-12-31) | 11 | -26.5% | -31.2% to -20.8% | 0 | 0 | -19.2% | 11 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -27.4% to +15.3%
1-year total returns: -21.9% to 70.3%. 2-year return less SPY: -49.4 to -9.3 points.
Deepest fall inside the two years: -54.9% to -48.9%.

## What the 2010-2013 labels suggest (hypotheses only)

| Class | Dates | Median 2-yr return | Range | Cleared the hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 76 | +61.1% | +1.9% to +156.3% | 62 | 53 | 62 |
| FAIR | 35 | +8.5% | -10.9% to +30.9% | 0 | 2 | 5 |
| RICH | 98 | -6.8% | -31.2% to +32.7% | 1 | 3 | 95 |
| every date | 209 | +11.7% | -31.2% to +156.3% | 63 | 58 | 162 |

- **The classes ordered the dates in this range.** CHEAP cleared the hurdle on 62 of 76 dates and RICH on 1 of 98. That differs from 2008-2009, where one class covered a crash and a recovery.
- **FAIR was too kind.** It held on 5 of 35 dates and beat SPY on 2. All 28 FAIR dates of 2013 lagged SPY by 17 to 40 points (returns of -11% to +20%). For this stock FAIR read like a mild RICH.
- **CHEAP failed mostly just before its earnings base was replaced by a lower one.** 12 of its 14 misses: three in January 2010 ($2.91, then $1.28) and nine from 2012-11-30 to 2013-01-25 ($3.26, then $2.78). In both stretches the
  latest quarter already earned less than a year before ($0.31 against $0.74; $0.67 against $0.92). The other two are 2011-08-19 and 2013-04-19.
- **The gap to the EPP floor ordered the returns again** (rank correlation -0.69; within each year -0.66 to -0.89). Below +20%, 44 of 55 dates cleared the hurdle (median +81%); above +130%, none of 42 did (median -12%). The price alone gives -0.73 and
  the P/E percentile -0.81, so the gap adds little to "cheap against its own past".
- **The signals again did not order the dates** (rank correlation of the proxy composite 0.00): 3.50 in March 2011, before a loss, and 2.20 in November 2012, before a gain.
- **The largest judgement call would have made the labels worse.** 2012 before the Macondo charge ($2.98) moves 13 dates of 2013 one class cheaper, just ahead of the oil price fall of 2014. That is one outcome, not a reason for the rule.

**What could be used from this, once tested elsewhere:** (1) for a cyclical company, treat CHEAP with care when the latest quarter earns well below the year-ago one, because the full-year figure under the multiple is about to fall; (2) prefer entry under or near the EPP floor
(below about +20%) to the class alone; (3) do not read strong year-on-year growth signals as support for a RICH stock. These are observations on one stock through one shale cycle and the oil price fall of 2014, with overlapping two-year windows
(about four independent observations). They are not evidence for a rule.

# 2014-2017 (hindsight)

The 208 weekly dates from 2014-01-10 to 2017-12-29, scored on 2026-12-23 only after their build, README part and firewall result were committed and pushed (820afae52, ad2819f86, 81efebfd0). The sections above were not
read before then. Every date has its 6-month, 1-, 2- and 3-year horizons. Tables: `findings_tables.py 2014,2015,2016,2017`.

### 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-11-21) | 46 | -33.5% | -43.1% to +1.8% | 0 | 0 | -37.1% | 46 |
| class CHEAP, legacy tier WATCHLIST (2014-11-28 to 2014-11-28) | 1 | +19.1% | +19.1% to +19.1% | 0 | 1 | -4.5% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2014-12-05 to 2014-12-26) | 4 | +41.7% | +36.2% to +47.5% | 4 | 4 | +4.7% | 4 |
| FY13E $2.78 (2014-01-10 to 2014-01-17) | 2 | -33.1% | -36.4% to -33.1% | 0 | 0 | -18.7% | 2 |
| FY14E $3.15 (2014-01-22 to 2014-12-26) | 49 | -33.2% | -43.1% to +47.5% | 4 | 5 | -36.7% | 49 |
| latest print Q3 2013 (2014-01-10 to 2014-01-17) | 2 | -33.1% | -36.4% to -33.1% | 0 | 0 | -18.7% | 2 |
| latest print Q4 2013 (2014-01-22 to 2014-04-17) | 13 | -37.1% | -43.1% to -32.4% | 0 | 0 | -29.8% | 13 |
| latest print Q1 2014 (2014-04-23 to 2014-07-18) | 13 | -33.7% | -38.6% to -30.9% | 0 | 0 | -43.6% | 13 |
| latest print Q2 2014 (2014-07-22 to 2014-10-17) | 13 | -33.1% | -38.3% to -9.2% | 0 | 0 | -43.0% | 13 |
| latest print Q3 2014 (2014-10-22 to 2014-12-26) | 10 | +19.1% | -12.9% to +47.5% | 4 | 5 | -4.5% | 10 |
3y (51 dates with one): 0 of 51 cleared, 0 beat SPY; range -39.8% to +28.2%
1-year total returns: -46.1% to -0.7%. 2-year return less SPY: -55.4 to 30.6 points.
Deepest fall inside the two years: -61.5% to -42.1%.

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2015-01-02 to 2015-10-16) | 19 | +17.9% | +4.2% to +44.5% | 4 | 8 | +8.3% | 8 |
| class CHEAP, legacy tier BUY (2015-01-21 to 2015-12-31) | 11 | +30.3% | +9.5% to +47.8% | 5 | 7 | +30.0% | 7 |
| class FAIR, legacy tier WATCHLIST (2015-04-22 to 2015-06-19) | 9 | +2.7% | -3.9% to +5.8% | 0 | 0 | +5.0% | 4 |
| class FAIR, legacy tier ACCUMULATE (2015-06-26 to 2015-12-04) | 8 | +15.6% | +0.0% to +22.1% | 0 | 0 | +24.0% | 5 |
| class RICH, legacy tier ACCUMULATE (2015-07-21 to 2015-11-27) | 5 | +8.6% | -1.5% to +18.2% | 0 | 0 | +15.4% | 5 |
| class FAIR, legacy tier BUY (2015-12-11 to 2015-12-11) | 1 | +26.1% | +26.1% to +26.1% | 0 | 0 | +26.6% | 1 |
| FY14E $3.15 (2015-01-02 to 2015-01-16) | 3 | +43.1% | +40.6% to +44.5% | 3 | 3 | +6.4% | 3 |
| FY15E $4.02 (2015-01-21 to 2015-12-31) | 50 | +13.9% | -3.9% to +47.8% | 6 | 12 | +15.2% | 27 |
| latest print Q3 2014 (2015-01-02 to 2015-01-16) | 3 | +43.1% | +40.6% to +44.5% | 3 | 3 | +6.4% | 3 |
| latest print Q4 2014 (2015-01-21 to 2015-04-17) | 13 | +27.7% | +7.2% to +44.8% | 3 | 9 | +6.1% | 9 |
| latest print Q1 2015 (2015-04-22 to 2015-07-17) | 13 | +3.0% | -3.9% to +13.9% | 0 | 0 | +6.2% | 4 |
| latest print Q2 2015 (2015-07-21 to 2015-10-16) | 13 | +12.6% | -1.5% to +27.6% | 0 | 0 | +26.4% | 3 |
| latest print Q3 2015 (2015-10-20 to 2015-12-31) | 11 | +19.1% | +8.6% to +47.8% | 3 | 3 | +26.6% | 11 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -22.3% to +40.8%
1-year total returns: -32.5% to 63.6%. 2-year return less SPY: -23.9 to 29.3 points.
Deepest fall inside the two years: -42.1% to -32.2%.

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2016-01-08 to 2016-01-22) | 3 | +76.9% | +65.5% to +91.6% | 3 | 3 | +49.9% | 3 |
| class RICH, legacy tier AVOID (2016-01-27 to 2016-12-30) | 49 | +2.9% | -50.2% to +96.3% | 13 | 9 | +6.1% | 36 |
| FY15E $4.02 (2016-01-08 to 2016-01-22) | 3 | +76.9% | +65.5% to +91.6% | 3 | 3 | +49.9% | 3 |
| FY16E $1.56 (2016-01-27 to 2016-12-30) | 49 | +2.9% | -50.2% to +96.3% | 13 | 9 | +6.1% | 36 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +76.9% | +65.5% to +91.6% | 3 | 3 | +49.9% | 3 |
| latest print Q4 2015 (2016-01-27 to 2016-04-29) | 14 | +36.5% | +29.8% to +96.3% | 10 | 8 | +29.0% | 4 |
| latest print Q1 2016 (2016-05-04 to 2016-07-15) | 11 | +11.6% | +2.1% to +37.5% | 3 | 1 | +5.2% | 8 |
| latest print Q2 2016 (2016-07-21 to 2016-10-14) | 13 | -5.0% | -12.6% to +7.1% | 0 | 0 | +6.0% | 13 |
| latest print Q3 2016 (2016-10-20 to 2016-12-30) | 11 | -35.1% | -50.2% to -20.0% | 0 | 0 | -9.0% | 11 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -57.8% to +17.9%
1-year total returns: -19.2% to 102.8%. 2-year return less SPY: -69.3 to 39.0 points.
Deepest fall inside the two years: -56.8% to -33.6%.

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 50 | -44.5% | -56.2% to -30.8% | 0 | 0 | -24.9% | 50 |
| class RICH, legacy tier WATCHLIST (2017-11-17 to 2017-11-24) | 2 | -46.1% | -47.5% to -46.1% | 0 | 0 | -39.7% | 2 |
| FY16E $1.56 (2017-01-06 to 2017-01-20) | 3 | -41.1% | -47.3% to -40.3% | 0 | 0 | -23.7% | 3 |
| FY17E $1.56 (2017-01-24 to 2017-12-29) | 49 | -46.0% | -56.2% to -30.8% | 0 | 0 | -25.3% | 49 |
| latest print Q3 2016 (2017-01-06 to 2017-01-20) | 3 | -41.1% | -47.3% to -40.3% | 0 | 0 | -23.7% | 3 |
| latest print Q4 2016 (2017-01-24 to 2017-04-21) | 13 | -38.9% | -44.5% to -30.8% | 0 | 0 | -22.4% | 13 |
| latest print Q1 2017 (2017-04-25 to 2017-07-21) | 13 | -43.4% | -49.8% to -34.8% | 0 | 0 | -23.1% | 13 |
| latest print Q2 2017 (2017-07-26 to 2017-10-20) | 13 | -49.0% | -56.2% to -43.5% | 0 | 0 | -28.5% | 13 |
| latest print Q3 2017 (2017-10-24 to 2017-12-29) | 10 | -47.1% | -50.2% to -43.0% | 0 | 0 | -42.4% | 10 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -83.7% to -51.1%
1-year total returns: -44.7% to 17.4%. 2-year return less SPY: -77.9 to -58.7 points.
Deepest fall inside the two years: -69.5% to -55.8%.

## What the 2014-2017 labels suggest (hypotheses only)

| Class | Dates | Median 2-yr return | Range | Cleared the hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 38 | +30.2% | +4.2% to +91.6% | 16 | 23 | 23 |
| FAIR | 18 | +5.3% | -3.9% to +26.1% | 0 | 0 | 10 |
| RICH | 152 | -33.8% | -56.2% to +96.3% | 13 | 9 | 139 |
| every date | 208 | -11.6% | -56.2% to +96.3% | 29 | 32 | 172 |

- **The classes ordered the dates again,** as in 2010-2013. RICH held on all 46 dates of 2014 and all 52 of 2017. FAIR beat SPY on none of its 18 dates.
- **RICH failed only at the bottom of the cycle.** All 13 misses fall between 2016-01-27 and 2016-05-20, when the anchor had just dropped from $4.02 to $1.56 and the price stood near its low: the same stock was CHEAP one week earlier. The three CHEAP dates
  just before (2016-01-08 to 01-22) returned +66% to +92%, the first four RICH ones +56% to +96%. A P/E on trough earnings said "expensive" at the low.
- **A low multiple of peak earnings was not enough while the quarters were falling.** CHEAP missed on 15 of 38 dates: four from 2015-03-27 to 04-17, one on 2015-07-17 and ten from 2015-08-07 to 10-16. They still returned +4% to +28%, less than SPY.
- **After the reported recovery RICH was right.** In 2017 revenue growth and margins scored near their best (the proxy composite rose to 3.30), and the two-year return was -31% to -56%. The rank correlation of the proxy composite with the return is -0.44 over the range and
  -0.64 in 2017; it was -0.03 and 0.00 in the two earlier ranges.
- **The gap to the EPP floor ordered the returns once more** (rank correlation -0.55; -0.94 within 2016). At 80% or more above the floor 13 of 133 dates cleared the hurdle; at 20% or less above it, or below it, 9 of 52. The price alone gives -0.59 and the P/E percentile -0.52. In 2017 the sign
  turned (+0.53), as every date lost.
- **The largest judgement call helped the labels.** With the reported figures 2015 is a loss too and leaves the history, and 46 dates of 2016 and 2017 turn from RICH to CHEAP or FAIR, 36 of them in 2017, before a fall. The rule was fixed before the outcomes; this is one stretch, not a reason for it.

**What could be used from this, once tested elsewhere:** (1) for a cyclical company, distrust RICH in the first weeks after the full-year EPS has collapsed while the price sits near its low, and distrust strong growth signals when the price is far above the floor;
(2) avoid the stock when it is RICH and its last full year is a peak or a recovery is already in the price (2014, 2017); (3) treat FAIR as "no edge": over 2010-2017 it beat SPY on 2 of 53 dates. These are observations on one stock through one oil cycle, with overlapping two-year windows
(about four independent observations). They are not evidence for a rule.

# 2018-2021 (hindsight)

The 209 weekly dates from 2018-01-05 to 2021-12-31, scored on 2026-12-23 only after their build, README part and firewall result were committed and pushed (126df0170, b317b9ad6, dedd29f58). The sections above were not
read before then. Every date has its 6-month, 1-, 2- and 3-year horizons. Tables: `findings_tables.py 2018,2019,2020,2021`.

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-14) | 50 | -62.3% | -85.6% to -31.1% | 0 | 0 | -58.3% | 50 |
| class FAIR, legacy tier WATCHLIST (2018-12-21 to 2018-12-28) | 2 | -21.1% | -24.7% to -21.1% | 0 | 0 | -43.3% | 0 |
| FY17E $1.56 (2018-01-05 to 2018-01-19) | 3 | -52.0% | -52.1% to -49.4% | 0 | 0 | -54.3% | 3 |
| FY18E $1.22 (2018-01-24 to 2018-12-28) | 49 | -63.2% | -85.6% to -21.1% | 0 | 0 | -58.4% | 47 |
| latest print Q3 2017 (2018-01-05 to 2018-01-19) | 3 | -52.0% | -52.1% to -49.4% | 0 | 0 | -54.3% | 3 |
| latest print Q4 2017 (2018-01-24 to 2018-04-20) | 13 | -79.6% | -85.6% to -50.2% | 0 | 0 | -53.1% | 13 |
| latest print Q1 2018 (2018-04-24 to 2018-07-20) | 13 | -71.1% | -79.9% to -63.2% | 0 | 0 | -62.4% | 13 |
| latest print Q2 2018 (2018-07-24 to 2018-10-19) | 13 | -60.3% | -68.8% to -53.4% | 0 | 0 | -59.7% | 13 |
| latest print Q3 2018 (2018-10-23 to 2018-12-28) | 10 | -39.8% | -60.0% to -21.1% | 0 | 0 | -51.3% | 8 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -62.1% to -7.6%
1-year total returns: -55.2% to -2.5%. 2-year return less SPY: -96.7 to -71.3 points.
Deepest fall inside the two years: -91.5% to -68.2%.

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-01-18) | 3 | -30.1% | -32.5% to -29.6% | 0 | 0 | -53.1% | 3 |
| class FAIR, legacy tier WATCHLIST (2019-01-24 to 2019-05-03) | 14 | -29.0% | -41.2% to -11.1% | 0 | 0 | -49.7% | 0 |
| class FAIR, legacy tier ACCUMULATE (2019-03-08 to 2019-05-17) | 3 | -6.8% | -8.0% to -2.0% | 0 | 0 | -34.2% | 0 |
| class CHEAP, legacy tier BUY (2019-05-24 to 2019-12-06) | 27 | +9.2% | -7.5% to +44.5% | 3 | 0 | -0.8% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2019-07-12 to 2019-12-27) | 5 | -3.3% | -12.4% to -2.4% | 0 | 0 | -11.3% | 0 |
| FY18E $1.22 (2019-01-04 to 2019-01-18) | 3 | -30.1% | -32.5% to -29.6% | 0 | 0 | -53.1% | 3 |
| FY19E $1.9 (2019-01-24 to 2019-12-27) | 49 | -0.4% | -41.2% to +44.5% | 3 | 0 | -18.6% | 3 |
| latest print Q3 2018 (2019-01-04 to 2019-01-18) | 3 | -30.1% | -32.5% to -29.6% | 0 | 0 | -53.1% | 3 |
| latest print Q4 2018 (2019-01-24 to 2019-04-18) | 13 | -29.0% | -41.2% to -8.0% | 0 | 0 | -49.9% | 0 |
| latest print Q1 2019 (2019-04-23 to 2019-07-19) | 13 | +1.9% | -35.9% to +15.9% | 0 | 0 | -21.5% | 0 |
| latest print Q2 2019 (2019-07-23 to 2019-10-18) | 13 | +9.0% | -12.4% to +44.5% | 2 | 0 | +1.2% | 2 |
| latest print Q3 2019 (2019-10-22 to 2019-12-27) | 10 | +9.2% | -9.0% to +33.3% | 1 | 0 | +2.1% | 1 |
3y (52 dates with one): 22 of 52 cleared, 29 beat SPY; range -7.6% to +101.7%
1-year total returns: -79.9% to -7.9%. 2-year return less SPY: -84.7 to -9.3 points.
Deepest fall inside the two years: -85.7% to -81.8%.

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2020-01-03 to 2020-06-05) | 2 | +192.4% | -1.1% to +192.4% | 1 | 1 | +89.3% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2020-01-10 to 2020-09-18) | 6 | +100.1% | +9.4% to +111.9% | 4 | 4 | +102.2% | 4 |
| class RICH, legacy tier AVOID (2020-01-23 to 2020-12-31) | 10 | +69.8% | +18.9% to +111.7% | 9 | 9 | +64.1% | 1 |
| class FAIR, legacy tier WATCHLIST (2020-02-28 to 2020-02-28) | 1 | +100.6% | +100.6% to +100.6% | 1 | 1 | +37.9% | 0 |
| class CHEAP, legacy tier BUY (2020-03-06 to 2020-10-16) | 23 | +220.8% | +103.4% to +622.3% | 23 | 23 | +146.5% | 23 |
| class RICH, legacy tier ACCUMULATE (2020-08-07 to 2020-11-13) | 2 | +174.4% | +90.1% to +174.4% | 2 | 2 | +119.7% | 0 |
| class RICH, legacy tier WATCHLIST (2020-08-14 to 2020-11-27) | 6 | +94.3% | +80.8% to +134.6% | 6 | 6 | +87.2% | 0 |
| class FAIR, legacy tier BUY (2020-10-20 to 2020-11-06) | 3 | +202.9% | +153.1% to +218.1% | 3 | 3 | +154.0% | 0 |
| FY19E $1.9 (2020-01-03 to 2020-01-17) | 3 | +9.4% | -1.1% to +22.0% | 0 | 0 | -8.8% | 0 |
| FY20E $1.24 (2020-01-23 to 2020-12-31) | 50 | +144.9% | +18.9% to +622.3% | 49 | 49 | +117.9% | 28 |
| latest print Q3 2019 (2020-01-03 to 2020-01-17) | 3 | +9.4% | -1.1% to +22.0% | 0 | 0 | -8.8% | 0 |
| latest print Q4 2019 (2020-01-23 to 2020-04-17) | 13 | +164.5% | +18.9% to +622.3% | 12 | 12 | +80.2% | 8 |
| latest print Q1 2020 (2020-04-21 to 2020-07-17) | 13 | +220.4% | +116.9% to +427.9% | 13 | 13 | +132.0% | 12 |
| latest print Q2 2020 (2020-07-21 to 2020-10-16) | 13 | +100.1% | +80.8% to +146.4% | 13 | 13 | +102.2% | 8 |
| latest print Q3 2020 (2020-10-20 to 2020-12-31) | 11 | +111.7% | +69.8% to +218.1% | 11 | 11 | +82.2% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +56.0% to +526.6%
1-year total returns: -22.4% to 335.0%. 2-year return less SPY: -52.8 to 523.0 points.
Deepest fall inside the two years: -81.8% to -33.2%.

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | +67.3% | +27.4% to +133.6% | 50 | 52 | +63.2% | 0 |
| FY20E $1.24 (2021-01-08 to 2021-01-15) | 2 | +108.9% | +103.1% to +108.9% | 2 | 2 | +67.1% | 0 |
| FY21E $0.65 (2021-01-21 to 2021-12-31) | 50 | +67.1% | +27.4% to +133.6% | 48 | 50 | +61.2% | 0 |
| latest print Q3 2020 (2021-01-08 to 2021-01-15) | 2 | +108.9% | +103.1% to +108.9% | 2 | 2 | +67.1% | 0 |
| latest print Q4 2020 (2021-01-21 to 2021-04-16) | 13 | +66.4% | +39.4% to +133.6% | 13 | 13 | +63.4% | 0 |
| latest print Q1 2021 (2021-04-23 to 2021-07-16) | 13 | +38.3% | +27.4% to +88.3% | 11 | 13 | +48.4% | 0 |
| latest print Q2 2021 (2021-07-22 to 2021-10-15) | 13 | +98.3% | +65.8% to +121.3% | 13 | 13 | +68.9% | 0 |
| latest print Q3 2021 (2021-10-20 to 2021-12-31) | 11 | +66.7% | +50.6% to +80.4% | 11 | 11 | +59.9% | 0 |
3y (52 dates with one): 34 of 52 cleared, 43 beat SPY; range +13.4% to +118.3%
1-year total returns: 12.3% to 99.1%. 2-year return less SPY: 25.7 to 120.7 points.
Deepest fall inside the two years: -45.8% on every date (the same peak and low).

## What the 2018-2021 labels suggest (hypotheses only)

| Class | Dates | Median 2-yr return | Range | Cleared the hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 61 | +30.5% | -12.4% to +622.3% | 30 | 27 | 30 |
| FAIR | 25 | -22.3% | -41.2% to +218.1% | 5 | 5 | 0 |
| RICH | 123 | +39.4% | -85.6% to +174.4% | 67 | 69 | 54 |
| every date | 209 | +27.5% | -85.6% to +622.3% | 102 | 101 | 84 |

- **The classes did not order the dates this time.** The median RICH date returned more than the median CHEAP one. RICH held on the first 54 dates (2018-01-05 to 2020-01-23) and on none of the 69 after them. The date of the call mattered more than the class:
  no date of 2018 cleared the hurdle or beat SPY, and 99 of the 105 dates of 2020 and 2021 cleared it.
- **RICH failed on the way up from a collapse, as in 2016.** The anchor fell to $1.24 in January 2020 and to $0.65 in January 2021, and the multiple of a trough year said "expensive" through all of 2021, whose dates returned +27% to +134%. Where revenue had just halved, BASE carried the fall
  forward: from 2020-08-07 to 2021-01-15 fifteen dates were RICH at $14-21 and returned +70% to +174%.
- **CHEAP was early by about a year.** Its 31 misses run from 2019-05-24 to 2020-01-17, on the last good year's $1.90 while the quarters fell. They returned -12% to +31% over two years, through a fall of 82%. The CHEAP calls after the price broke (2020-03-06 to
  2020-10-16) all held, at +99% to +622%.
- **The gap to the EPP floor ordered the returns within every year** (rank correlation -0.64, -0.91, -0.87 and -0.77), but not across them as well (-0.61): at 130% or more above the floor, none of 48 dates cleared the hurdle in 2018-2019 and 47 of 49 did in 2020-2021. The price alone
  gives -0.92 over the range, more than any multiple.
- **Strong growth signals came before losses again.** The rank correlation of the proxy composite with the return is -0.57 over the range (-0.44 in 2014-2017), but its sign changes from year to year.
- **The largest judgement call cut both ways.** With the reported figures the losses leave the history: all 52 dates of 2018 turn cheaper, before a fall, and 24 dates of 2021 do, before a rise. The rule was fixed before the outcomes; neither stretch is a reason to change it.

**What could be used from this, once tested elsewhere:** (1) for a cyclical company, do not read RICH as "avoid" when the last full year is a trough year and the price is far below its level of a normal year; (2) wait with CHEAP while the quarters earn less than
the year-ago ones, since the anchor is about to fall (2019, as the 2010-2013 section suggested); (3) the distance to the EPP floor ranks dates within a year better than the class does, but its level cannot be compared across years when the anchor jumps. These are observations on one stock through the
fall of 2018-2020 and the recovery, with overlapping two-year windows (about four independent observations). They are not evidence for a rule.

# 2022-2026 (hindsight)

The 259 weekly dates from 2022-01-07 to 2026-12-18, scored on 2026-12-23 only after their build, README part and firewall result were committed and pushed (75e54bc71, 4bf98c2d2, 165a540fd, f15e6bcce). The sections above were not
read before then. 155 dates (to 2024-12-20) have a two-year horizon; the 104 after them do not yet, and their `outcome.json` holds the shorter horizons that have passed. The prices run to the close of 2026-12-22, the last full session. Tables: `findings_tables.py 2022,2023,2024`.

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 30 | +6.3% | -29.4% to +42.5% | 1 | 3 | -0.1% | 27 |
| class RICH, legacy tier WATCHLIST (2022-01-26 to 2022-12-16) | 10 | -7.9% | -19.1% to +25.5% | 0 | 1 | +3.3% | 9 |
| class FAIR, legacy tier WATCHLIST (2022-07-15 to 2022-07-15) | 1 | +30.8% | +30.8% to +30.8% | 0 | 0 | +34.6% | 0 |
| class RICH, legacy tier ACCUMULATE (2022-07-20 to 2022-10-14) | 7 | +10.3% | +1.0% to +21.7% | 0 | 0 | +25.5% | 7 |
| class CHEAP, legacy tier ACCUMULATE (2022-08-05 to 2022-08-05) | 1 | +15.5% | +15.5% to +15.5% | 0 | 0 | +34.1% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-09-16 to 2022-09-16) | 1 | +5.3% | +5.3% to +5.3% | 0 | 0 | +28.2% | 0 |
| class CHEAP, legacy tier BUY (2022-09-23 to 2022-09-30) | 2 | +27.0% | +23.2% to +27.0% | 0 | 0 | +46.1% | 0 |
| FY21E $0.65 (2022-01-07 to 2022-01-21) | 3 | +27.4% | +23.9% to +42.5% | 1 | 3 | +31.7% | 0 |
| FY22E $1.08 (2022-01-26 to 2022-12-30) | 49 | +6.4% | -29.4% to +30.8% | 0 | 1 | +3.3% | 43 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | +27.4% | +23.9% to +42.5% | 1 | 3 | +31.7% | 0 |
| latest print Q4 2021 (2022-01-26 to 2022-04-14) | 12 | +6.5% | +0.2% to +25.5% | 0 | 1 | +5.2% | 11 |
| latest print Q1 2022 (2022-04-20 to 2022-07-15) | 13 | +6.7% | -14.7% to +30.8% | 0 | 0 | +2.7% | 12 |
| latest print Q2 2022 (2022-07-20 to 2022-10-21) | 14 | +10.3% | -12.8% to +27.0% | 0 | 0 | +25.6% | 10 |
| latest print Q3 2022 (2022-10-26 to 2022-12-30) | 10 | -18.6% | -29.4% to -7.9% | 0 | 0 | -6.9% | 10 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -47.2% to +13.8%
1-year total returns: -25.7% to 67.7%. 2-year return less SPY: -88.3 to 39.4 points.
Deepest fall inside the two years: -45.8% to -34.6%.

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-01-20) | 3 | -27.9% | -31.7% to -23.3% | 0 | 0 | -18.8% | 3 |
| class CHEAP, legacy tier BUY (2023-01-26 to 2023-07-14) | 25 | -29.7% | -37.5% to -9.0% | 0 | 0 | -11.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2023-07-20 to 2023-12-08) | 5 | -36.6% | -38.1% to -15.7% | 0 | 0 | -31.6% | 0 |
| class CHEAP, legacy tier WATCHLIST (2023-08-04 to 2023-12-29) | 10 | -39.5% | -46.3% to -16.9% | 0 | 0 | -35.3% | 0 |
| class FAIR, legacy tier WATCHLIST (2023-09-15 to 2023-12-01) | 9 | -29.2% | -45.0% to -24.1% | 0 | 0 | -39.9% | 0 |
| FY22E $1.08 (2023-01-06 to 2023-01-20) | 3 | -27.9% | -31.7% to -23.3% | 0 | 0 | -18.8% | 3 |
| FY23E $2.15 (2023-01-26 to 2023-12-29) | 49 | -30.4% | -46.3% to -9.0% | 0 | 0 | -27.6% | 0 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | -27.9% | -31.7% to -23.3% | 0 | 0 | -18.8% | 3 |
| latest print Q4 2022 (2023-01-26 to 2023-04-21) | 13 | -29.0% | -34.9% to -9.0% | 0 | 0 | -10.2% | 0 |
| latest print Q1 2023 (2023-04-26 to 2023-07-14) | 12 | -29.7% | -37.5% to -21.1% | 0 | 0 | -11.4% | 0 |
| latest print Q2 2023 (2023-07-20 to 2023-10-20) | 14 | -41.0% | -46.3% to -33.5% | 0 | 0 | -36.8% | 0 |
| latest print Q3 2023 (2023-10-25 to 2023-12-29) | 10 | -24.1% | -30.9% to -15.7% | 0 | 0 | -36.5% | 0 |
3y (51 dates with one): 1 of 52 cleared, 0 beat SPY; range -19.0% to +52.8%
1-year total returns: -32.2% to 31.9%. 2-year return less SPY: -105.8 to -55.7 points.
Deepest fall inside the two years: -55.5% to -40.4%.

### 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier WATCHLIST (2024-01-05 to 2024-01-05) | 1 | -7.5% | -7.5% to -7.5% | 0 | 0 | -33.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2024-01-12 to 2024-04-24) | 7 | -1.5% | -4.1% to +7.7% | 0 | 0 | -31.5% | 0 |
| class CHEAP, legacy tier BUY (2024-01-24 to 2024-12-20) | 43 | +9.6% | -7.1% to +35.6% | 3 | 1 | -7.7% | 3 |
| FY23E $2.15 (2024-01-05 to 2024-01-19) | 3 | -3.5% | -7.5% to -0.1% | 0 | 0 | -30.2% | 0 |
| FY24E $3.13 (2024-01-24 to 2024-12-20) | 48 | +7.7% | -7.1% to +35.6% | 3 | 1 | -9.2% | 3 |
| latest print Q3 2023 (2024-01-05 to 2024-01-19) | 3 | -3.5% | -7.5% to -0.1% | 0 | 0 | -30.2% | 0 |
| latest print Q4 2023 (2024-01-24 to 2024-04-19) | 13 | -1.5% | -7.1% to +6.0% | 0 | 0 | -31.5% | 0 |
| latest print Q1 2024 (2024-04-24 to 2024-07-12) | 12 | +11.1% | +3.7% to +24.4% | 0 | 0 | -13.4% | 0 |
| latest print Q2 2024 (2024-07-19 to 2024-11-01) | 16 | +18.8% | +0.9% to +35.6% | 3 | 1 | +9.5% | 3 |
| latest print Q3 2024 (2024-11-08 to 2024-12-20) | 7 | +13.6% | -0.2% to +18.4% | 0 | 0 | +17.8% | 0 |
3y: none yet
1-year total returns: -49.9% to 9.4%. 2-year return less SPY: -57.5 to 0.6 points.
Deepest fall inside the two years: -53.3% to -35.6%.

### 2025 and 2026 (103 dates and the last one of 2024: no two-year horizon yet)

One year has passed for 52 dates (2024-12-27 to 2025-12-19), all CHEAP: median total return +52.0%, 48 of them ahead of SPY. Of the 2026 dates 25 have six months: 8 CHEAP with a median of +7.4%, 17 FAIR with -14.9%.
These say nothing yet about the two-year calls.

## What the 2022-2026 labels suggest (hypotheses only)

| Class | Dates | Median 2-yr return | Range | Cleared the hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 94 | -1.7% | -46.3% to +35.6% | 3 | 1 | 3 |
| FAIR | 11 | -29.0% | -45.0% to +30.8% | 0 | 0 | 0 |
| RICH | 50 | +6.3% | -31.7% to +42.5% | 1 | 4 | 46 |
| every date | 155 | -0.1% | -46.3% to +42.5% | 4 | 5 | 49 |

- **CHEAP failed for two years running.** 3 of its 94 scored dates held, all in autumn 2024 at $28-29. The 40 of 2023 were all wrong, at $29-41, with a median of -30.4%: the earnings rose as the anchor said ($2.15 to $3.13), and the multiple fell by more.
- **The ten-year median P/E was the wrong yardstick.** BASE priced a return to about 20x, a level set by 2017, when a depressed EPS carried 32x to 48x. The stock went from 19x to 7x its last full year's EPS between January 2023 and April 2025. The sensitivity table
  in the README, written before the outcomes, shows that a three-year window would have changed 153 classes. That is an observation, not a reason to change the rule.
- **RICH held on 46 of 50 dates,** though the median RICH date returned +6.3% and the median CHEAP one -1.7%: both lagged an index that rose fast. The four misses are the first four dates of January 2022, at $26-31.
- **The price ordered the dates better than any multiple** (rank correlation with the two-year return -0.63 over the range, against -0.18 for the gap to the EPP floor), as in 2018-2021. Inside each year the gap did order them (-0.49, -0.49, -0.70).
- **Below the EPP floor** 35 of 40 dates (all in 2024) made money over two years, with a median of +10.0%, but one beat SPY. Above it 41 of 115 made money. The floor marked a low price here, not a good relative return.
- **The proxy composite had the wrong sign again** (-0.29): the strongest growth prints, in the second half of 2022, came before the losses.

**What could be used from this, once tested elsewhere:** (1) for a cyclical company, read CHEAP against a median taken from trough years as a warning about the median first, and (2) the first CHEAP call after a jump in the last full year's EPS (January 2023) is not
evidence of value, because the week before had the same price and the opposite class. One stock, overlapping windows, about one and a half independent two-year periods.

# HAL across 2008-2026 (HINDSIGHT)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py HAL` from the archived models and outcomes; nothing was rebuilt. Labels and
hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 886 scored dates overlap heavily:
they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 374 | 189 (51%) | 32% | +22.1% | -5.1 | 47% |
| FAIR | 89 | 15 (17%) | 17% | +3.0% | -29.4 | 8% |
| RICH | 423 | 334 (79%) | 68% | -12.1% | -40.5 | 20% |
| All | 886 | 538 (61%) |  | +5.9% | -24.2 | 30% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 14.31-52.16 | 52/0/0 | -16.0% | -8.2 | 12 | 21 of 52 |
| 2009 | 15.12-31.03 | 53/0/0 | +118.6% | +72.2 | 40 | 50 of 53 |
| 2010 | 23.11-41.15 | 3/7/42 | +10.4% | -15.8 | 1 | 44 of 52 |
| 2011 | 30.52-55.27 | 16/0/36 | -3.6% | -27.2 | 15 | 51 of 52 |
| 2012 | 27.80-38.51 | 52/0/0 | +83.0% | +44.5 | 47 | 47 of 52 |
| 2013 | 36.62-56.23 | 5/28/20 | -1.2% | -35.5 | 0 | 20 of 53 |
| 2014 | 37.93-73.29 | 5/0/46 | -33.2% | -45.6 | 4 | 51 of 51 |
| 2015 | 33.44-49.11 | 30/18/5 | +15.2% | -10.8 | 9 | 30 of 53 |
| 2016 | 29.06-54.84 | 3/0/49 | +5.0% | -31.0 | 16 | 39 of 52 |
| 2017 | 38.90-56.66 | 0/0/52 | -46.0% | -68.9 | 0 | 52 of 52 |
| 2018 | 25.85-55.34 | 0/2/50 | -61.3% | -82.2 | 0 | 50 of 52 |
| 2019 | 17.72-32.25 | 32/17/3 | -1.5% | -51.2 | 3 | 6 of 52 |
| 2020 | 5.05-24.76 | 29/6/18 | +122.9% | +112.3 | 49 | 28 of 53 |
| 2021 | 17.63-26.46 | 0/0/52 | +67.2% | +69.2 | 50 | 0 of 52 |
| 2022 | 24.58-41.95 | 3/2/47 | +6.5% | -29.3 | 1 | 43 of 52 |
| 2023 | 28.61-42.66 | 40/9/3 | -30.2% | -78.5 | 0 | 3 of 52 |
| 2024 | 25.97-41.24 | 51/0/0 | +6.8% | -30.1 | 3 | 3 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 309 | +27.1% | +0.4 | 51% |
| tier ACCUMULATE | 96 | +13.9% | -15.5 | 24% |
| tier WATCHLIST | 131 | -6.1% | -34.5 | 9% |
| tier AVOID | 350 | -21.1% | -44.0 | 21% |
| price below the EPP floor | 186 | +75.2% | +38.0 | 61% |
| price above the EPP floor | 700 | -4.2% | -33.0 | 22% |
| CHEAP on the highest EPS of the history | 175 | +40.3% | +11.6 | 64% |
| CHEAP on a lower EPS | 199 | +13.6% | -26.9 | 32% |
| label holds in every robustness variant | 618 | +7.9% | -18.5 | 36% |
| label changes in some variant | 268 | +3.2% | -30.8 | 17% |

- **CHEAP and RICH beat their base rates; FAIR did not.** CHEAP was right on 51% of its dates against 32% for calling every date CHEAP, RICH on 79% against 68%. FAIR (17% against 17%) told nothing. The stock beat SPY on 30% of all dates.
- **CHEAP worked in three years, and has not since.** 2009, 2012 and 2020 hold 124 of its 189 right calls. In 2019 and 2022-2024 it was right on 6 of 126.
- **RICH held through the long decline and broke at the turn:** all 153 RICH dates of 2014, 2015, 2017 and 2018 were right, but 1 of 70 in 2020 and 2021, when a trough year's EPS made a low price look dear.
- **The entry price ranked the returns best (Spearman -0.74), then the P/E percentile (-0.54), the EPP gap (-0.53), Ratio B (-0.42) and the adjusted gap (+0.19).** The first four are right inside sixteen of the seventeen years, all but 2017. The proxy
  composite (-0.25) has the wrong sign. Read the year counts with care: the end prices of one year's dates overlap, so a lower entry price raises the return by arithmetic. The figure across all dates is the harder test.
- **Below the EPP floor 114 of 186 dates beat SPY, above it 153 of 700.** The floor worked at the lows of 2008-2009 (56 of 56), 2012 (19 of 19) and 2020 (31 of 31), and failed in 2015 (4 of 23), 2019 (0 of 14) and 2024 (1 of 40).
- **Record earnings were not the problem:** CHEAP on the highest EPS of the history beat SPY on 64% of 175 dates, on a lower one on 32% of 199.
- **A label that held in every robustness variant** was right on 407 of 618 dates (66%), one that changed on 131 of 268 (49%).
- **The kind** is CYCLICAL throughout.
- **Not scored yet:** 104 dates from 2024-12-27 on, 74 CHEAP and 30 FAIR. The 52 with one year behind them, all CHEAP, returned a median of +52.0%, and 48 beat SPY. The last date, 2026-12-18 at $29.40, is CHEAP with the tier BUY.
- **Hypotheses, to test elsewhere and never to fold into HAL's method:** (1) the floor and CHEAP pay at a market-wide low (2008-2009, 2020) and not in a slow fall of customers' spending (2015, 2019, 2023-2024); (2) RICH on the EPS of a trough year is a
  reading of the anchor, not of the price; (3) a stable label deserves more weight than one that flips in a variant.
