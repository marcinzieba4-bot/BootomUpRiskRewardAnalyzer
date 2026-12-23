# HAL retrospective findings (hindsight)

Patterns seen in `outcome.json` for the HAL weekly dates: this first part covers the 105 from 2008-01-04 to 2009-12-31 (the 209 of 2010-2013 and the 208 of 2014-2017 follow below), all Halliburton Company (NYSE: HAL). They are **labels and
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
