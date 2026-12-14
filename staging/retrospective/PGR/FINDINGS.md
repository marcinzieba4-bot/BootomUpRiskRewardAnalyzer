# PGR 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "PGR"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/PGR.json`, `retro/build_pgr.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/pgr/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`: CHEAP should clear the hurdle or beat SPY).

## What happened, in one paragraph

The stock (as traded) went from $18.73 (2008-01-04) to about $20-21 in mid-2008, $10.32 (2009-03-06) and $17.99 by the end of 2009. Every
date was CHEAP and BUY. Over two years the 53 dates of 2008 returned -11.5% to +77.7% (median +8.6%), beating SPY on 48 and clearing the
15%/yr hurdle on 13 (all from the Q3 2008 print, October-December 2008); the 52 dates of 2009 returned +13.0% to +117.4% (median +41.9%),
clearing the hurdle on 30 and beating SPY on 32. The call held on 98 of 105 dates (the 7 misses are the second half of 2009, which trailed
SPY's rebound by 1-4pp). Scenario landings: BASE 92, BEAR 13 (the BULL and XBULL cases, on 2000-2002's +287%/yr run, were never reached).

## Observations (hypotheses)

1. **A loss year from investment marks, with the underwriting intact, was a buy.** FY2008's GAAP loss came from $1.4B of realized losses
   and write-downs (Fannie Mae and Freddie Mac preferred stock among them), while the combined ratio stayed 93-95; excluding the year and
   anchoring on FY07's $1.65 put the stock at 6-9x through the October 2008-March 2009 trough. The best entries were the Q3 and Q4 2008
   print dates (median +49% and +73% over two years). For an insurer the operating figure (excluding realized losses) would have said the
   same here; whether excluding a mark-driven loss year beats the GAAP history elsewhere (CB, AXP) is untested.
2. **CHEAP on a flat business was only a relative call in early 2008.** January to July 2008 sat at 9-12x FY07's $1.65 and under the 11x
   floor, with premiums shrinking and the combined ratio rising 5-7 points (signals at BEAR); the stock went nowhere for two years (median
   about -3% to +8%) but beat a falling SPY. Cheapness against its own 1998-2007 decade (a 14-16x median that holds 2000's 100x+ days)
   was not a reason to expect a re-rating while margins normalized toward the company's 96 target.
3. **The proxy composite turned before the price.** It rose from 1.15-1.50 in 2008 to 1.85 at the Q1 2009 print (the combined ratio -510bp)
   and 2.30 at the Q3 2009 print (book value +28.8%); the 2009 entries were the batch's best. A signal-improvement trigger on a CHEAP
   insurer is a hypothesis to test.
4. **BASE swings on realized gains and losses.** Total revenues with realized losses in made BASE -37.9%/yr after the Q3 2008 print and
   +66.6%/yr after the Q3 2009 print; neither changed a class here (CHEAP throughout), but on an insurer priced near its median the swing
   would decide the class. Premium growth as the forward rate (tested: 0 classes here) is the steadier input.
5. Profile drift: the 2026 profile files Progressive CYCLICAL (risk 1) against DURABLE (to February 2009) and CYCLICAL (risk 2, from the
   FY2008 10-K) here; no theme involved.

## Tables

## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-31) | 53 | +8.6% | -11.5% to +77.7% | 13 | 48 | -5.0% | 53 |
| FY07E $2.1 (last full year, FY06) (2008-01-04 to 2008-01-11) | 2 | -3.0% | -7.6% to -3.0% | 0 | 2 | -18.2% | 2 |
| FY08E $1.65 (last full year, FY07) (2008-01-17 to 2008-12-31) | 51 | +10.4% | -11.5% to +77.7% | 13 | 46 | -2.6% | 51 |
| latest print Q3 2007 (2008-01-04 to 2008-01-11) | 2 | -3.0% | -7.6% to -3.0% | 0 | 2 | -18.2% | 2 |
| latest print Q4 2007 (2008-01-17 to 2008-04-04) | 12 | -3.2% | -11.5% to +21.7% | 0 | 12 | -13.1% | 12 |
| latest print Q1 2008 (2008-04-10 to 2008-07-03) | 13 | +4.9% | -5.4% to +15.0% | 0 | 13 | -10.0% | 13 |
| latest print Q2 2008 (2008-07-11 to 2008-10-03) | 13 | +7.8% | -2.0% to +26.0% | 0 | 13 | -1.6% | 13 |
| latest print Q3 2008 (2008-10-10 to 2008-12-31) | 13 | +49.4% | +38.0% to +77.7% | 13 | 8 | +35.4% | 13 |
3y (53 dates with one): 3 of 53 cleared, 44 beat SPY; range -4.6% to +64.6%
1y range -40.9 34.5 excess 2y -6.9 42.1
drawdown -52.9 -34.5
## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-12-31) | 52 | +41.9% | +13.0% to +117.4% | 30 | 32 | +27.8% | 45 |
| FY08E $1.65 (last full year, FY07) (2009-01-09 to 2009-01-16) | 2 | +45.8% | +43.5% to +45.8% | 2 | 0 | +38.5% | 2 |
| FY09E $1.65 (last full year, FY07) (2009-01-22 to 2009-12-31) | 50 | +40.7% | +13.0% to +117.4% | 28 | 32 | +27.3% | 43 |
| latest print Q3 2008 (2009-01-09 to 2009-01-16) | 2 | +45.8% | +43.5% to +45.8% | 2 | 0 | +38.5% | 2 |
| latest print Q4 2008 (2009-01-22 to 2009-04-09) | 12 | +72.9% | +54.9% to +117.4% | 12 | 11 | +58.9% | 12 |
| latest print Q1 2009 (2009-04-16 to 2009-07-02) | 12 | +45.4% | +35.9% to +58.8% | 12 | 3 | +31.2% | 12 |
| latest print Q2 2009 (2009-07-10 to 2009-10-09) | 14 | +20.4% | +13.0% to +60.6% | 4 | 9 | +24.7% | 10 |
| latest print Q3 2009 (2009-10-15 to 2009-12-31) | 12 | +19.4% | +13.7% to +31.4% | 0 | 9 | +17.5% | 9 |
3y (52 dates with one): 18 of 52 cleared, 24 beat SPY; range +28.1% to +124.7%
1y range 15.3 69.4 excess 2y -14.2 18.8
drawdown -32.1 -12.8
