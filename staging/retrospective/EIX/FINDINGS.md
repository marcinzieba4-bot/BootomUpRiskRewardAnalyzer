# EIX 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "EIX"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/EIX.json`, `retro/build_eix.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/eix/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`).

## What happened, in one paragraph

The stock fell from about $53 in January 2008 to $23.73 (2009-03-06) and ended 2009 at $34.78. Every date of 2008 before October lost
money over two years (-6% to -35%) and none beat SPY; from the October 2008 crash on, two-year returns were positive on every date
(+11% to +63%), and the dates of 2009 cleared the 15%/yr hurdle on 20 of 53 and beat SPY on 14. Calls held on 65 of 105 dates.

## Observations (hypotheses)

1. **The RICH calls of January to mid-2008 held** (24 of 24 RICH and AVOID dates, -26% to -35% over two years). They rest on a 6-yr
   window (FY2002 on, after the energy crisis years) whose median (13.0-13.4x) sat below the 14-16x the stock traded at on its core
   guide. The window's start is the batch's largest call (FY2001 kept moves 42 classes): a hypothesis is that a window that holds a
   utility's post-crisis recovery years understates its normal multiple, and these calls held partly because 2008 fell for everyone.
2. **The FAIR and early CHEAP calls of March-October 2008 failed** (FAIR 11, CHEAP 5 before October 10: -6% to -30%). An electric
   utility holding with a merchant generator (EMG) at 11-13x core EPS looked fair or cheap against its own window just before the
   merchant power margins and the multiple fell together; DURABLE (no 10-K says cyclical) hides the merchant side's commodity exposure.
3. **The CHEAP and BUY calls from 2008-10-10 to mid-2009 held** (CHEAP and BUY or ACCUMULATE: +11% to +63%; 16 of the 23 CHEAP dates of
   2009 cleared the hurdle) but none beat SPY: the stock rose with the market, not ahead of it.
4. **The RICH calls from the Q2 2009 print were wrong in sign** (16 RICH dates of 2009: +13% to +29% over two years, 9 beat SPY, none
   cleared the hurdle). On the FY09E $3.05 core guide the stock sat at 10-12x, below its window median; RICH came from BASE reading the
   2009 quarters' revenue (-15% to -19%, fuel and power prices passing through), not from the multiple. Hypothesis, as for WMB: BASE on
   reported revenue for a utility whose revenue carries fuel and purchased-power pass-through is a pro-cyclical, misleading growth input.
5. Scenario landings at two years: BASE 80, BEAR 24, BULL 1 of 105.
6. Profile drift: today's profile reads EIX as SPECIAL risk 3 (the California wildfire exposure of later years); on these dates the
   filings gave DURABLE, risk 2 and no theme. Nothing of it enters a model.

## Tables
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-07-11) | 24 | -31.1% | -34.5% to -25.6% | 0 | 0 | -36.9% | 24 |
| class FAIR, legacy tier WATCHLIST (2008-03-07 to 2008-08-29) | 10 | -23.8% | -27.0% to -18.6% | 0 | 0 | -28.3% | 5 |
| class FAIR, legacy tier AVOID (2008-07-18 to 2008-07-18) | 1 | -29.6% | -29.6% to -29.6% | 0 | 0 | -32.7% | 0 |
| class CHEAP, legacy tier WATCHLIST (2008-09-05 to 2008-09-12) | 2 | -12.6% | -13.2% to -12.6% | 0 | 0 | -20.7% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2008-09-19 to 2008-10-03) | 3 | -8.0% | -9.2% to -6.0% | 0 | 0 | -15.9% | 0 |
| class CHEAP, legacy tier BUY (2008-10-10 to 2008-12-26) | 12 | +24.7% | +10.7% to +32.5% | 1 | 0 | +6.0% | 1 |
| FY07E $3.415 (the Q3 2007 release's $3.24-3.59) (2008-01-04 to 2008-02-22) | 8 | -30.2% | -32.4% to -25.6% | 0 | 0 | -38.1% | 8 |
| FY08E $3.81 (the Q4 2007 release's $3.61-4.01) (2008-02-28 to 2008-05-02) | 10 | -27.9% | -31.7% to -24.3% | 0 | 0 | -35.9% | 6 |
| FY08E $3.81 (the Q1 2008 release's $3.61-4.01) (2008-05-09 to 2008-08-01) | 13 | -31.3% | -34.5% to -23.8% | 0 | 0 | -35.0% | 11 |
| FY08E $3.81 (the Q2 2008 release's $3.61-4.01) (2008-08-08 to 2008-10-31) | 13 | -9.2% | -21.8% to +24.7% | 0 | 0 | -16.0% | 4 |
| FY08E $3.81 (the Q3 2008 release's $3.61-4.01) (2008-11-07 to 2008-12-26) | 8 | +27.8% | +15.6% to +32.5% | 1 | 0 | +8.3% | 1 |
| latest print Q3 2007 (2008-01-04 to 2008-02-22) | 8 | -30.2% | -32.4% to -25.6% | 0 | 0 | -38.1% | 8 |
| latest print Q4 2007 (2008-02-28 to 2008-05-02) | 10 | -27.9% | -31.7% to -24.3% | 0 | 0 | -35.9% | 6 |
| latest print Q1 2008 (2008-05-09 to 2008-08-01) | 13 | -31.3% | -34.5% to -23.8% | 0 | 0 | -35.0% | 11 |
| latest print Q2 2008 (2008-08-08 to 2008-10-31) | 13 | -9.2% | -21.8% to +24.7% | 0 | 0 | -16.0% | 4 |
| latest print Q3 2008 (2008-11-07 to 2008-12-26) | 8 | +27.8% | +15.6% to +32.5% | 1 | 0 | +8.3% | 1 |
3y (52 dates with one): 0 of 52 cleared, 2 beat SPY; range -24.5% to +44.6%
1y range -49.7 18.7 excess 2y -29.1 -3.5
drawdown -56.8 -29.7
## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-05-15) | 15 | +34.0% | +18.0% to +62.9% | 8 | 0 | +23.5% | 8 |
| class CHEAP, legacy tier ACCUMULATE (2009-03-27 to 2009-07-10) | 8 | +39.1% | +34.0% to +46.7% | 8 | 0 | +22.4% | 8 |
| class FAIR, legacy tier ACCUMULATE (2009-05-08 to 2009-11-20) | 11 | +30.7% | +18.2% to +38.8% | 4 | 2 | +16.9% | 9 |
| class RICH, legacy tier ACCUMULATE (2009-08-14 to 2009-10-23) | 3 | +25.4% | +15.7% to +29.0% | 0 | 2 | +15.5% | 1 |
| class RICH, legacy tier WATCHLIST (2009-08-21 to 2009-12-31) | 13 | +16.9% | +12.9% to +26.4% | 0 | 7 | +9.6% | 6 |
| class FAIR, legacy tier WATCHLIST (2009-11-06 to 2009-11-27) | 3 | +30.0% | +19.5% to +30.5% | 0 | 3 | +13.8% | 3 |
| FY08E $3.81 (the Q3 2008 release's $3.61-4.01) (2009-01-02 to 2009-02-27) | 9 | +24.5% | +18.0% to +41.5% | 2 | 0 | +7.8% | 2 |
| FY09E $3.84 (last full year, FY08) (2009-03-03 to 2009-03-13) | 2 | +62.9% | +46.0% to +62.9% | 2 | 0 | +41.4% | 2 |
| FY09E $3.05 (the 8-K of 2009-03-16's $2.90-3.20) (2009-03-20 to 2009-05-01) | 7 | +38.1% | +34.0% to +46.9% | 7 | 0 | +22.8% | 7 |
| FY09E $3.05 (the Q1 2009 release's $2.90-3.20) (2009-05-08 to 2009-07-31) | 13 | +35.2% | +25.6% to +48.3% | 8 | 0 | +19.1% | 11 |
| FY09E $3.05 (the Q2 2009 release's $2.90-3.20) (2009-08-07 to 2009-10-30) | 13 | +16.9% | +12.9% to +36.0% | 1 | 6 | +12.8% | 8 |
| FY09E $3.05 (the Q3 2009 release's $2.95-3.15) (2009-11-06 to 2009-12-31) | 9 | +22.6% | +14.8% to +30.5% | 0 | 8 | +9.5% | 5 |
| latest print Q3 2008 (2009-01-02 to 2009-02-27) | 9 | +24.5% | +18.0% to +41.5% | 2 | 0 | +7.8% | 2 |
| latest print Q4 2008 (2009-03-03 to 2009-05-01) | 9 | +42.6% | +34.0% to +62.9% | 9 | 0 | +23.5% | 9 |
| latest print Q1 2009 (2009-05-08 to 2009-07-31) | 13 | +35.2% | +25.6% to +48.3% | 8 | 0 | +19.1% | 11 |
| latest print Q2 2009 (2009-08-07 to 2009-10-30) | 13 | +16.9% | +12.9% to +36.0% | 1 | 6 | +12.8% | 8 |
| latest print Q3 2009 (2009-11-06 to 2009-12-31) | 9 | +22.6% | +14.8% to +30.5% | 0 | 8 | +9.5% | 5 |
3y (53 dates with one): 30 of 53 cleared, 29 beat SPY; range +33.5% to +87.6%
1y range 0.3 39.1 excess 2y -43.5 11.8
drawdown -29.7 -14.5
