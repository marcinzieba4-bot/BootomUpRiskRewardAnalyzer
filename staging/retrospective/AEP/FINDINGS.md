# AEP 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "AEP"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/AEP.json`, `retro/build_aep.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/aep/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`).

## What happened, in one paragraph

The stock fell from $46-48 in January 2008 to $24.81 on 2009-03-06 (7.8x the FY2009 ongoing guide) and ended 2009 at $34.79. Every
date before August 2008 lost money over two years (-1% to -20%), though most of them beat SPY; from the Q2 2008 print on, two-year
returns were positive on nearly every date (to +67%), and the dates of 2009 cleared the 15%/yr hurdle on 33 of 53 and beat SPY on 29.
Calls held on 78 of 105 dates.

## Observations (hypotheses)

1. **The RICH and FAIR calls of January to June 2008 held** (RICH 7 of 8, FAIR 16 of 16: -6% to -20% over two years). On its own window
   from 2001 (median 13.7x) the stock sat at 13-16x the ongoing guide. But 12 of the 24 beat SPY: a regulated utility's fall was smaller
   than the market's, so a RICH or FAIR call that "held" against the 15% hurdle still beat an index buyer.
2. **The early CHEAP calls (June-July 2008 at 12.3-12.6x, ACCUMULATE) were held by the classifier but lost money** (-1% to -10%); they beat
   SPY on all six. Cheap against its own 2001-2007 range was not cheap enough for the October 2008 crash.
3. **CHEAP and BUY from the Q2 2008 print to the end of 2009 mostly held** (CHEAP and BUY or ACCUMULATE: +16% to +67% over two years),
   strongest on the dates of the 2009 trough on the revised $2.75-3.05 guide (FY09E $2.90: 17 of 17 cleared the hurdle). The FY2009 guide
   was cut by the equity issue's dilution and the downturn, and the class still read CHEAP at 8-10x.
4. **The seven RICH dates of 2009-06-12 to 2009-07-24 were wrong in sign** (+33% to +47% over two years, all seven cleared the hurdle). They
   sat at 9.7-10.7x, the 10th-16th percentile of the stock's own range; RICH came from BASE reading Q1 2009's flat revenue (fuel and
   power prices passing through) against a BEAR built on 2003's -11.5%, not from the multiple. Hypothesis, as in the WMB and EIX findings:
   BASE on reported revenue for a utility whose revenue carries fuel and purchased-power pass-through is a pro-cyclical, misleading growth
   input; the release's ongoing EPS guide was the steadier read.
5. **The release's rounded revenue mattered on the five Q4 2008 dates** (BASE +6.1%/yr against the 10-K's -1.2%); they cleared the hurdle
   anyway (+16% to +56%), so the rounding changed no outcome there.
6. Scenario landings at two years: BEAR 53, BASE 32, BULL 20 of 105 (the 2008 dates on BEAR, the 2009 trough dates on BULL).
7. Profile drift: today's profile reads AEP as DURABLE, risk 1 (a regulated transmission and distribution utility); on these dates the
   filings gave DURABLE, risk 2 and no theme. Nothing of it enters a model.

## Tables
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-05-02) | 8 | -15.8% | -18.1% to -5.9% | 0 | 1 | -29.8% | 7 |
| class FAIR, legacy tier WATCHLIST (2008-01-30 to 2008-06-20) | 12 | -16.4% | -19.7% to -9.7% | 0 | 8 | -26.4% | 12 |
| class FAIR, legacy tier ACCUMULATE (2008-02-29 to 2008-03-28) | 4 | -7.7% | -9.8% to -7.4% | 0 | 3 | -24.6% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2008-03-14 to 2008-07-25) | 6 | -5.0% | -9.8% to -1.4% | 0 | 6 | -17.5% | 6 |
| class CHEAP, legacy tier BUY (2008-08-01 to 2008-12-26) | 22 | +23.3% | -2.2% to +41.0% | 2 | 11 | +8.6% | 12 |
| FY07E $2.95 (the Q3 2007 release's $2.90-3.00) (2008-01-04 to 2008-01-25) | 4 | -12.3% | -18.1% to -5.9% | 0 | 1 | -33.2% | 3 |
| FY08E $3.2 (the Q4 2007 release's $3.10-3.30) (2008-01-30 to 2008-04-18) | 12 | -9.8% | -17.1% to -7.1% | 0 | 8 | -27.5% | 12 |
| FY08E $3.2 (the Q1 2008 release's $3.10-3.30) (2008-04-25 to 2008-07-25) | 14 | -15.8% | -19.7% to -1.4% | 0 | 9 | -23.1% | 14 |
| FY08E $3.2 (the Q2 2008 release's $3.10-3.30) (2008-08-01 to 2008-10-24) | 13 | +2.6% | -2.2% to +41.0% | 1 | 11 | -11.7% | 11 |
| FY08E $3.2 (the Q3 2008 release's $3.15-3.25) (2008-10-31 to 2008-12-26) | 9 | +28.8% | +22.4% to +34.8% | 1 | 0 | +11.7% | 1 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | -12.3% | -18.1% to -5.9% | 0 | 1 | -33.2% | 3 |
| latest print Q4 2007 (2008-01-30 to 2008-04-18) | 12 | -9.8% | -17.1% to -7.1% | 0 | 8 | -27.5% | 12 |
| latest print Q1 2008 (2008-04-25 to 2008-07-25) | 14 | -15.8% | -19.7% to -1.4% | 0 | 9 | -23.1% | 14 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | +2.6% | -2.2% to +41.0% | 1 | 11 | -11.7% | 11 |
| latest print Q3 2008 (2008-10-31 to 2008-12-26) | 9 | +28.8% | +22.4% to +34.8% | 1 | 0 | +11.7% | 1 |
3y (52 dates with one): 1 of 52 cleared, 20 beat SPY; range -14.7% to +56.1%
1y range -38.8 24.8 excess 2y -26.8 14.0
drawdown -50.0 -28.6

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-11-27) | 37 | +36.2% | +15.7% to +67.0% | 25 | 18 | +19.0% | 29 |
| class RICH, legacy tier BUY (2009-06-12 to 2009-07-24) | 7 | +44.8% | +33.0% to +47.2% | 7 | 2 | +26.7% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2009-08-21 to 2009-10-16) | 4 | +28.9% | +27.9% to +34.1% | 1 | 4 | +15.5% | 4 |
| class FAIR, legacy tier ACCUMULATE (2009-12-04 to 2009-12-04) | 1 | +26.7% | +26.7% to +26.7% | 0 | 1 | +9.3% | 1 |
| class RICH, legacy tier WATCHLIST (2009-12-11 to 2009-12-11) | 1 | +21.7% | +21.7% to +21.7% | 0 | 1 | +4.1% | 0 |
| class FAIR, legacy tier WATCHLIST (2009-12-18 to 2009-12-31) | 3 | +28.5% | +23.2% to +29.0% | 0 | 3 | +5.9% | 3 |
| FY08E $3.2 (the Q3 2008 release's $3.15-3.25) (2009-01-02 to 2009-01-23) | 4 | +20.7% | +15.7% to +24.6% | 0 | 0 | +7.3% | 0 |
| FY09E $3.2 (the Q4 2008 release's $3.00-3.40) (2009-01-30 to 2009-03-27) | 9 | +35.0% | +16.1% to +56.1% | 6 | 0 | +25.0% | 6 |
| FY09E $2.9 (the 8-K of 2009-03-30 (Item 8.01, exhibit 99.1)'s $2.75-3.05) (2009-04-03 to 2009-04-17) | 3 | +46.6% | +42.2% to +48.0% | 3 | 0 | +33.2% | 3 |
| FY09E $2.9 (the Q1 2009 release's $2.75-3.05) (2009-04-24 to 2009-07-24) | 14 | +48.0% | +33.0% to +67.0% | 14 | 7 | +30.9% | 7 |
| FY09E $2.9 (the Q2 2009 release's $2.75-3.05) (2009-07-31 to 2009-10-23) | 13 | +31.3% | +25.9% to +38.4% | 6 | 12 | +17.3% | 12 |
| FY09E $2.975 (the Q3 2009 release's $2.90-3.05) (2009-10-30 to 2009-12-31) | 10 | +29.2% | +21.7% to +42.0% | 4 | 10 | +16.4% | 9 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +20.7% | +15.7% to +24.6% | 0 | 0 | +7.3% | 0 |
| latest print Q4 2008 (2009-01-30 to 2009-04-17) | 12 | +42.2% | +16.1% to +56.1% | 9 | 0 | +28.7% | 9 |
| latest print Q1 2009 (2009-04-24 to 2009-07-24) | 14 | +48.0% | +33.0% to +67.0% | 14 | 7 | +30.9% | 7 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +31.3% | +25.9% to +38.4% | 6 | 12 | +17.3% | 12 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +29.2% | +21.7% to +42.0% | 4 | 10 | +16.4% | 9 |
3y (53 dates with one): 35 of 53 cleared, 35 beat SPY; range +33.7% to +75.5%
1y range 5.0 44.7 excess 2y -47.1 22.1
drawdown -28.6 -15.2
