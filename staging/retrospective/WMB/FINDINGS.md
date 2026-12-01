# WMB 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "WMB"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/WMB.json`, `retro/build_wmb.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/wmb/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`).

## What happened, in one paragraph

The stock fell from $35.59 (2008-01-04) to $9.83 (2009-03-06) and recovered to $21.08 by the end of 2009. Every class of 2008 before
the October 2008 crash lost money over two years; every date of 2009 made 35-223% over two years and beat SPY.

## Observations (hypotheses)

1. **The RICH calls of January-February 2008 held** (7 of 7, -26% to -37% over two years). They rest on FY07E being FY06's recurring
   $0.89 (no guide on the history's basis) against a three-year window: a hindsight-friendly outcome from a short window and a stale
   EPS anchor, not evidence that the window is right.
2. **The CHEAP calls of February-September 2008 failed** (the 18 FY08E $1.44 dates and the 14 FY08E $2.56 dates before the crash: no
   date cleared the hurdle). A peak-commodity-earnings company priced at 11-27x looked cheap against its own short window; the method
   had no way to see that 2008's recurring EPS ($2.23) was a cyclical high: DURABLE (no 10-K uses the word cyclical) is the label behind
   it, and the CB/NEM-style CYCLICAL reading would not have been available from Williams' own words. Hypothesis: for producers and
   processors whose segment profit moves with commodity prices, a P/E window that holds only the up-cycle overstates cheapness.
3. **The CHEAP calls of late 2008 to September 2009 held** (all 36 of 2009, +48% to +223%), including the 27 dates on the June 2008
   'Recurring EPS' range ($2.505) that the company's after-MTM guidance had cut by two thirds. They held for the wrong input: the EPS
   anchor was stale; price simply sat near the trough. The guide-basis rule (last usable range stands) produced the right class at the
   wrong P/E (4-7x).
4. **The RICH calls from 2009-09-11 failed** (16 of 16 cleared the hurdle anyway, +35% to +70%): on the fresh $0.805 range the stock
   sat near the window median while BASE read -35% to -48% revenue growth. Hypothesis: BASE on reported revenue growth for a commodity
   seller at the trough of prices is a lagging, pro-cyclical input.
5. Scenario landings: BEAR 77, BASE 17, BULL 11 of 105.

## Tables

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-02-15) | 7 | -33.6% | -36.8% to -26.1% | 0 | 0 | -48.6% | 7 |
| class CHEAP, legacy tier BUY (2008-02-22 to 2008-12-26) | 45 | -28.8% | -50.9% to +89.2% | 8 | 8 | -37.0% | 8 |
| FY07E $0.89 (last full year, FY06) (2008-01-04 to 2008-02-15) | 7 | -33.6% | -36.8% to -26.1% | 0 | 0 | -48.6% | 7 |
| FY08E $1.44 (last full year, FY07) (2008-02-22 to 2008-06-20) | 18 | -34.3% | -48.6% to -26.2% | 0 | 0 | -48.1% | 0 |
| FY08E $2.56 (the 8-K of 2008-06-25's $2.31-2.81) (2008-06-27 to 2008-12-26) | 27 | -22.5% | -50.9% to +89.2% | 8 | 8 | -19.0% | 8 |
| latest print Q3 2007 (2008-01-04 to 2008-02-15) | 7 | -33.6% | -36.8% to -26.1% | 0 | 0 | -48.6% | 7 |
| latest print Q4 2007 (2008-02-22 to 2008-04-25) | 10 | -29.5% | -37.8% to -26.2% | 0 | 0 | -47.1% | 0 |
| latest print Q1 2008 (2008-05-02 to 2008-08-01) | 14 | -42.7% | -50.9% to -34.3% | 0 | 0 | -47.8% | 0 |
| latest print Q2 2008 (2008-08-08 to 2008-10-31) | 13 | -23.1% | -37.1% to +43.3% | 1 | 1 | -22.9% | 1 |
| latest print Q3 2008 (2008-11-07 to 2008-12-26) | 8 | +73.4% | +19.4% to +89.2% | 7 | 7 | +48.7% | 7 |
3y (52 dates with one): 12 of 52 cleared, 17 beat SPY; range -27.2% to +162.3%
1y range -70.6 58.8 excess 2y -35.8 44.3
drawdown -75.6 -39.7

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-09-04) | 36 | +96.7% | +48.2% to +223.1% | 36 | 36 | +58.2% | 36 |
| class RICH, legacy tier BUY (2009-09-11 to 2009-12-31) | 16 | +59.0% | +34.6% to +69.6% | 16 | 16 | +43.1% | 0 |
| class FAIR, legacy tier BUY (2009-10-30 to 2009-10-30) | 1 | +71.7% | +71.7% to +71.7% | 1 | 1 | +47.6% | 0 |
| FY08E $2.56 (the 8-K of 2008-06-25's $2.31-2.81) (2009-01-02 to 2009-02-13) | 7 | +81.7% | +63.2% to +99.3% | 7 | 7 | +42.2% | 7 |
| FY09E $2.505 (the 8-K of 2008-06-25's $2.08-2.93) (2009-02-20 to 2009-08-21) | 27 | +107.3% | +48.2% to +223.1% | 27 | 27 | +62.7% | 27 |
| FY09E $2.18 (last full year, FY08) (2009-08-28 to 2009-09-04) | 2 | +61.6% | +56.8% to +61.6% | 2 | 2 | +59.6% | 2 |
| FY09E $0.805 (the 8-K of 2009-09-10's $0.73-0.88) (2009-09-11 to 2009-12-31) | 17 | +59.0% | +34.6% to +71.7% | 17 | 17 | +43.1% | 0 |
| latest print Q3 2008 (2009-01-02 to 2009-02-13) | 7 | +81.7% | +63.2% to +99.3% | 7 | 7 | +42.2% | 7 |
| latest print Q4 2008 (2009-02-20 to 2009-04-24) | 10 | +170.0% | +129.0% to +223.1% | 10 | 10 | +91.9% | 10 |
| latest print Q1 2009 (2009-05-01 to 2009-07-31) | 14 | +96.7% | +75.4% to +136.1% | 14 | 14 | +57.9% | 14 |
| latest print Q2 2009 (2009-08-07 to 2009-10-23) | 12 | +53.3% | +34.6% to +70.6% | 12 | 12 | +53.1% | 5 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +62.6% | +54.3% to +71.7% | 10 | 10 | +42.6% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +97.9% to +288.2%
1y range 2.7 139.8 excess 2y 15.5 124.5
drawdown -39.7 -27.9
landing {'BEAR': 77, 'BASE': 17, 'BULL': 11}
