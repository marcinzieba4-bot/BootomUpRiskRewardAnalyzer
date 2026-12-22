# ELV retrospective findings (hindsight)

Patterns seen in `outcome.json` for the ELV weekly dates: 105 from 2008-01-04 to 2009-12-31, WellPoint, Inc. (NYSE: WLP; ELV is the
series key). They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (4467d053fd, def9fef4be), on
2026-12-22. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today DURABLE, risk 2)
was first seen there, after every model had been committed. Every date has its 6-month, 1-, 2- and 3-year horizons (the latest ends
2012-12-31). Dividends (from 2011) are in the total returns. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`:
CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should miss the hurdle and lag it. Tables from
`retro/generators/elv/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2008-01-04 to 2008-02-01) | 4 | -19.6% | -31.8% to -18.7% | 0 | 0 | -41.9% | 4 |
| class CHEAP, legacy tier BUY (2008-01-24 to 2008-12-26) | 48 | +12.6% | -21.0% to +94.8% | 17 | 43 | +13.8% | 45 |
| FY07E $5.56 (2008-01-04 to 2008-01-18) | 3 | -26.6% | -31.8% to -19.6% | 0 | 0 | -45.6% | 3 |
| FY08E $6.41 (2008-01-24 to 2008-03-07) | 7 | -18.7% | -21.0% to -7.3% | 0 | 3 | -33.7% | 4 |
| FY08E $5.88 (2008-03-14 to 2008-04-18) | 6 | +40.1% | +22.0% to +45.8% | 5 | 6 | +15.1% | 6 |
| FY08E $5.54 (2008-04-24 to 2008-07-18) | 13 | +4.8% | -8.1% to +18.3% | 0 | 13 | +6.4% | 13 |
| FY08E $5.5 (2008-07-24 to 2008-10-17) | 13 | +7.2% | -10.0% to +55.8% | 2 | 13 | +8.2% | 13 |
| FY08E $5.46 (2008-10-23 to 2008-12-26) | 10 | +57.5% | +32.3% to +94.8% | 10 | 8 | +55.1% | 10 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | -26.6% | -31.8% to -19.6% | 0 | 0 | -45.6% | 3 |
| latest print Q4 2007 (2008-01-24 to 2008-04-18) | 13 | -7.3% | -21.0% to +45.8% | 5 | 9 | -23.9% | 10 |
| latest print Q1 2008 (2008-04-24 to 2008-07-18) | 13 | +4.8% | -8.1% to +18.3% | 0 | 13 | +6.4% | 13 |
| latest print Q2 2008 (2008-07-24 to 2008-10-17) | 13 | +7.2% | -10.0% to +55.8% | 2 | 13 | +8.2% | 13 |
| latest print Q3 2008 (2008-10-23 to 2008-12-26) | 10 | +57.5% | +32.3% to +94.8% | 10 | 8 | +55.1% | 10 |
3y (52 dates with one): 20 of 52 cleared, 42 beat SPY; range -33.4% to +125.3%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +46.8% | +7.2% to +116.5% | 37 | 36 | +29.3% | 43 |
| FY08E $5.46 (2009-01-02 to 2009-01-23) | 4 | +53.1% | +29.7% to +67.7% | 3 | 1 | +40.8% | 3 |
| FY09E $4.76 (2009-01-29 to 2009-02-20) | 4 | +49.1% | +42.4% to +62.6% | 4 | 0 | +32.3% | 4 |
| FY09E $5.58 (2009-02-27 to 2009-04-17) | 8 | +89.1% | +64.3% to +116.5% | 8 | 8 | +57.0% | 8 |
| FY09E $5.17 (2009-04-23 to 2009-07-24) | 14 | +63.4% | +42.6% to +81.8% | 14 | 13 | +26.9% | 14 |
| FY09E $5.09 (2009-07-30 to 2009-12-31) | 23 | +25.8% | +7.2% to +46.9% | 8 | 14 | +24.8% | 14 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +53.1% | +29.7% to +67.7% | 3 | 1 | +40.8% | 3 |
| latest print Q4 2008 (2009-01-29 to 2009-04-17) | 12 | +84.7% | +42.4% to +116.5% | 12 | 8 | +49.1% | 12 |
| latest print Q1 2009 (2009-04-23 to 2009-07-24) | 14 | +63.4% | +42.6% to +81.8% | 14 | 13 | +26.9% | 14 |
| latest print Q2 2009 (2009-07-30 to 2009-10-23) | 13 | +25.8% | +7.2% to +46.9% | 4 | 7 | +24.4% | 7 |
| latest print Q3 2009 (2009-10-29 to 2009-12-31) | 10 | +29.3% | +13.1% to +46.2% | 4 | 7 | +26.0% | 7 |
3y (53 dates with one): 18 of 53 cleared, 14 beat SPY; range +4.8% to +108.0%

## What the labels suggest (hypotheses only)

- **By class:** CHEAP 101 dates, median 2-year total return +33.2%, 54 cleared the hurdle, 79 beat SPY, call held on 88; RICH 4, median
  -23.1%, none cleared or beat SPY, call held on all 4. Four RICH dates, all within five weeks, are too few to test the class.
- **Before the March 2008 guidance cut,** the 6 CHEAP dates of 2008-01-24 to 2008-03-07 rested on FY08E $6.41 and returned -21% to -7%; none
  cleared the hurdle, 3 beat SPY. The 8-K of 2008-03-10 cut that guide to $5.76-6.01, and 2008 came in at $4.76. A low multiple of a guide is
  only as good as the guide.
- **The crisis lows carried the series:** the 28 dates from 2008-10-10 to 2009-04-17 returned +30% to +117% (median +58%), 27 cleared the
  hurdle, but only 19 beat SPY: much of it was the market's own rebound.
- **From the Q2 2009 print,** the 23 dates returned +7% to +47% (median +26%), 8 cleared the hurdle, 14 beat SPY: the weakest CHEAP calls of
  2009, made nearest to the floor.
- **The legacy tier did not discriminate:** BUY on every date, so it says nothing about timing here.
- **BASE was too low:** the frozen buyback term reads merger shares as dilution (-10% to -12.5% EPS growth a year). It moved 2 classes, and
  the calls rested on the multiple. A hypothesis about acquirers for a future method version, never a rule to fold back.
