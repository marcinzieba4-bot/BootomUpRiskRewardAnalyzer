# TRV 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed (retro/README.md, "TRV").
These are hypotheses for the live model, to be tested on other tickers and periods. None may feed `retro/facts/TRV.json`, `retro/build_trv.py`, the
engine or any rule of any ticker. Tables: `python3 retro/generators/trv/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`;
"call held" is `call_check_2y`: CHEAP should clear the 15%/yr hurdle or beat SPY).

## What happened

- **CHEAP worked: it held on 64 of 66 dates.** In 2008 it worked mainly against the market: 45 of 53 dates beat SPY, only 12 cleared the 15%/yr hurdle, and the median two-year return was +18.6%.
  In 2009 all 13 CHEAP dates cleared the hurdle (+33% to +79%), but only one beat SPY.
- **RICH failed when it first appeared.** All 16 RICH dates from 2009-04-03 to 2009-07-31 were wrong: the stock returned +34% to +70% over two years.
- **RICH held later.** All 18 dates from 2009-08-07 to 2009-12-11 fell short of the hurdle and of SPY (+3% to +18%).
- **The best buys were the lowest prices.** $30.50 on 2008-10-10 returned +81.6% and $34.44 on 2009-03-06 +78.6%, both CHEAP and BUY.
- The price landed in the BASE case on 58 dates, BULL on 27 and BEAR on 20.

## Observations (hypotheses)

1. **The switch to RICH in April 2009 came from the anchor, not the price.** From the Q4 2008 print the EPS fell from $6.86 to $4.82 and the worst year from flat to -29.7%. On 2009-04-03 the stock cost
   $42.61, less than on every date of the first half of 2008. A catastrophe year as anchor marks an insurer rich just as its earnings recover.
2. **The encoding of FY2004 matters most, and the reading used here did worse.** With FY2004 kept, 13 RICH dates turn CHEAP and 18 turn FAIR. That is a result known only now, so it is no
   reason to change the rule.
3. **BULL and XBULL from a two- or three-year history carried no information.** Scenarios of $150-350 made Ratio B about zero on every date of 2008. A minimum history length before the CAGR is used is
   worth testing on other late starts.
4. **The composite did not separate good dates from bad.** It was lowest (1.30) from October 2008 to January 2009, when returns were +29% to +52%, and highest (2.75) from
   October 2009, when they were +9% to +25%.
5. **Losses and value came together.** The combined ratio of 104.7% in Q3 2008 was a catastrophe quarter, not a trend, and the two years after it paid well.
6. **Few independent observations.** The 105 weeks hold about four episodes, all inside one market fall and rebound.


## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-31) | 53 | +18.6% | -1.0% to +81.6% | 12 | 45 | +11.8% | 51 |
| FY07E $5.91 (last full year, FY06) (2008-01-04 to 2008-01-25) | 4 | +10.9% | -1.0% to +12.9% | 0 | 4 | -3.6% | 4 |
| FY08E $6.86 (last full year, FY07) (2008-01-30 to 2008-12-31) | 49 | +18.7% | +2.2% to +81.6% | 12 | 41 | +12.4% | 47 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | +10.9% | -1.0% to +12.9% | 0 | 4 | -3.6% | 4 |
| latest print Q4 2007 (2008-01-30 to 2008-04-18) | 12 | +15.8% | +8.5% to +23.8% | 0 | 12 | -3.1% | 12 |
| latest print Q1 2008 (2008-04-25 to 2008-07-18) | 13 | +10.6% | +2.2% to +21.6% | 0 | 13 | +2.7% | 13 |
| latest print Q2 2008 (2008-07-24 to 2008-10-17) | 13 | +20.2% | +8.8% to +81.6% | 3 | 13 | +14.6% | 13 |
| latest print Q3 2008 (2008-10-23 to 2008-12-31) | 11 | +36.8% | +28.7% to +51.5% | 9 | 3 | +22.0% | 9 |
3y (53 dates with one): 3 of 53 cleared, 46 beat SPY; range +6.4% to +81.0%

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-04-24) | 12 | +56.7% | +33.3% to +78.6% | 12 | 1 | +37.2% | 12 |
| class CHEAP, legacy tier ACCUMULATE (2009-01-28 to 2009-01-28) | 1 | +41.7% | +41.7% to +41.7% | 1 | 0 | +27.0% | 1 |
| class RICH, legacy tier ACCUMULATE (2009-04-03 to 2009-07-31) | 12 | +46.0% | +34.5% to +61.3% | 12 | 7 | +31.2% | 0 |
| class FAIR, legacy tier ACCUMULATE (2009-04-17 to 2009-04-17) | 1 | +47.0% | +47.0% to +47.0% | 1 | 0 | +26.4% | 1 |
| class RICH, legacy tier BUY (2009-05-08 to 2009-07-10) | 4 | +63.6% | +57.6% to +70.4% | 4 | 3 | +42.8% | 0 |
| class RICH, legacy tier WATCHLIST (2009-08-07 to 2009-10-16) | 11 | +6.4% | +3.0% to +16.7% | 0 | 0 | +16.9% | 11 |
| class RICH, legacy tier AVOID (2009-10-23 to 2009-12-11) | 7 | +15.1% | +9.1% to +17.6% | 0 | 0 | +9.1% | 7 |
| class FAIR, legacy tier WATCHLIST (2009-10-30 to 2009-12-31) | 4 | +25.2% | +24.7% to +25.3% | 0 | 3 | +13.3% | 4 |
| FY08E $6.86 (last full year, FY07) (2009-01-09 to 2009-01-23) | 3 | +39.5% | +33.3% to +52.0% | 3 | 0 | +27.1% | 3 |
| FY09E $4.82 (last full year, FY08) (2009-01-28 to 2009-12-31) | 49 | +41.7% | +3.0% to +78.6% | 27 | 14 | +26.4% | 33 |
| latest print Q3 2008 (2009-01-09 to 2009-01-23) | 3 | +39.5% | +33.3% to +52.0% | 3 | 0 | +27.1% | 3 |
| latest print Q4 2008 (2009-01-28 to 2009-04-24) | 13 | +56.6% | +41.7% to +78.6% | 13 | 1 | +35.6% | 11 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +57.6% | +39.7% to +70.4% | 13 | 10 | +36.3% | 0 |
| latest print Q2 2009 (2009-07-31 to 2009-10-16) | 12 | +8.4% | +3.0% to +34.5% | 1 | 0 | +17.4% | 11 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +17.5% | +9.1% to +25.3% | 0 | 3 | +10.4% | 11 |
3y (52 dates with one): 33 of 52 cleared, 33 beat SPY; range +36.8% to +77.0%
