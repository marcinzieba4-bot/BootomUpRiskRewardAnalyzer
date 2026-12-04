# VMC 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "VMC"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/VMC.json`, `retro/build_vmc.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/vmc/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`: CHEAP should clear the hurdle or beat SPY, RICH should not).

## What happened, in one paragraph

The stock (as traded) went from $71.01 (2008-01-04) to about $75 in August 2008, $35.82 (2009-03-06) and $52.67 by the end of 2009. No
date of either year cleared the 15%/yr hurdle over two years and only three (all CHEAP, in 2008) beat SPY. The 36 CHEAP dates (January to
July 2008 and five dates of October-November 2008) returned -37.5% to +4.8% over two years (median -25.8%): the call held on 3. The 68
RICH dates (from the Q2 2008 print, and every date of 2009) returned -52.6% to +28.2%: the call held on all 68, because the stock
lagged SPY's rebound through 2010-2011. Over three years no date cleared the hurdle or beat SPY. Scenario landings: BEAR 57, BASE 1, BULL
19, XBULL 28 (the 2009 scenarios rest on $0.53-0.85 of EPS, so the price landed above even XBULL).

## Observations (hypotheses)

1. **CHEAP on falling guides was a value trap.** In the first half of 2008 the stock sat at 13-16x the current FY2008 range, the 9th-13th
   percentile of its own decade, while every release cut the range ($4.95, then $4.10, then $3.05, then $2.35; FY2009 came in at $0.53).
   The cheapness was in the denominator: a guide that fell by half within the year. A downward-revision rule (a class held at most FAIR
   while the company is cutting its own EPS range) would have removed every CHEAP date of 2008; untested on other tickers.
2. **RICH in 2009 was right, but for the wrong reason.** The 2009 multiples (55-100x on a $0.53-0.85 guide) were a trough-earnings
   artefact, the classic early-cycle pattern; the price did lag SPY afterwards, so the call held, but the cause was the slow construction
   recovery, not the multiple. The best 2009 entries were the Q4 2008 print dates (February-May 2009, +7% median over two years) at
   FY08's $2.08, the anchor the EPS reading of the impairment year chose.
3. **The signals were right early.** Aggregates shipments were at or below their BASE floor from 2008 and at BEAR from the Q4 2008 print,
   the margins at BEAR, while price growth held up; a signal-led downgrade would have avoided most of 2008's CHEAP dates. The frozen price
   thresholds (BASE and BULL both 3%) gave the price signal little room to separate.
4. **The FY2008 reading moved the class, not the result.** At the 10-K's GAAP loss (FY07's $4.66 standing) the 13 dates of
   2009-03-06 to 2009-06-05 turn CHEAP; their two-year returns were -14% to +28%, none clearing the hurdle or beating SPY. Neither reading
   would have made money on those dates.
5. Profile drift: the 2026 profile files Vulcan DURABLE (risk 1, an aggregates quasi-monopoly) against CYCLICAL (risk 2) here, on the
   company's own 2007-2009 words; no theme involved.

## Tables

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-11-21) | 36 | -25.8% | -37.5% to +4.8% | 0 | 3 | -27.9% | 3 |
| class RICH, legacy tier WATCHLIST (2008-08-07 to 2008-08-07) | 1 | -34.6% | -34.6% to -34.6% | 0 | 0 | -28.0% | 1 |
| class RICH, legacy tier AVOID (2008-08-15 to 2008-12-26) | 14 | -33.4% | -52.6% to -18.1% | 0 | 0 | -33.8% | 14 |
| class FAIR, legacy tier ACCUMULATE (2008-10-03 to 2008-10-03) | 1 | -37.5% | -37.5% to -37.5% | 0 | 0 | -27.1% | 0 |
| FY07E $4.79 (last full year, FY06) (2008-01-04 to 2008-02-08) | 6 | -20.9% | -37.5% to -17.3% | 0 | 0 | -32.4% | 0 |
| FY08E $4.95 (EPS guide) (2008-02-15 to 2008-05-02) | 12 | -25.8% | -33.5% to -10.2% | 0 | 1 | -29.1% | 1 |
| FY08E $4.1 (EPS guide) (2008-05-07 to 2008-08-01) | 13 | -24.8% | -30.5% to -5.8% | 0 | 2 | -23.2% | 2 |
| FY08E $3.05 (EPS guide) (2008-08-07 to 2008-10-31) | 13 | -44.0% | -52.6% to -18.7% | 0 | 0 | -34.5% | 8 |
| FY08E $2.35 (EPS guide) (2008-11-07 to 2008-12-26) | 8 | -27.7% | -33.4% to +4.8% | 0 | 0 | -24.7% | 7 |
| latest print Q3 2007 (2008-01-04 to 2008-02-08) | 6 | -20.9% | -37.5% to -17.3% | 0 | 0 | -32.4% | 0 |
| latest print Q4 2007 (2008-02-15 to 2008-05-02) | 12 | -25.8% | -33.5% to -10.2% | 0 | 1 | -29.1% | 1 |
| latest print Q1 2008 (2008-05-07 to 2008-08-01) | 13 | -24.8% | -30.5% to -5.8% | 0 | 2 | -23.2% | 2 |
| latest print Q2 2008 (2008-08-07 to 2008-10-31) | 13 | -44.0% | -52.6% to -18.7% | 0 | 0 | -34.5% | 8 |
| latest print Q3 2008 (2008-11-07 to 2008-12-26) | 8 | -27.7% | -33.4% to +4.8% | 0 | 0 | -24.7% | 7 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -57.7% to -13.3%
1y range -44.1 26.9 excess 2y -79.3 3.3
drawdown -58.4 -50.6

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2009-01-02 to 2009-12-31) | 51 | -20.3% | -42.0% to +28.2% | 0 | 0 | -16.0% | 51 |
| class RICH, legacy tier WATCHLIST (2009-01-30 to 2009-02-06) | 2 | -10.6% | -11.7% to -10.6% | 0 | 0 | -11.1% | 2 |
| FY08E $2.35 (EPS guide) (2009-01-02 to 2009-02-06) | 6 | -19.2% | -32.8% to -10.6% | 0 | 0 | -17.2% | 6 |
| FY09E $2.08 (last full year, FY08) (2009-02-11 to 2009-06-05) | 17 | +4.3% | -13.7% to +28.2% | 0 | 0 | -2.2% | 17 |
| FY09E $0.85 (EPS guide) (2009-06-12 to 2009-07-31) | 8 | -9.4% | -23.6% to -1.4% | 0 | 0 | -4.6% | 8 |
| FY09E $0.525 (EPS guide) (2009-08-05 to 2009-12-31) | 22 | -31.3% | -42.0% to -18.6% | 0 | 0 | -21.5% | 22 |
| latest print Q3 2008 (2009-01-02 to 2009-02-06) | 6 | -19.2% | -32.8% to -10.6% | 0 | 0 | -17.2% | 6 |
| latest print Q4 2008 (2009-02-11 to 2009-05-01) | 12 | +7.1% | -12.4% to +28.2% | 0 | 0 | -1.5% | 12 |
| latest print Q1 2009 (2009-05-06 to 2009-07-31) | 13 | -9.4% | -23.6% to +4.3% | 0 | 0 | -5.0% | 13 |
| latest print Q2 2009 (2009-08-05 to 2009-10-30) | 13 | -35.2% | -42.0% to -23.5% | 0 | 0 | -21.5% | 13 |
| latest print Q3 2009 (2009-11-04 to 2009-12-31) | 9 | -28.6% | -36.0% to -18.6% | 0 | 0 | -22.2% | 9 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -38.9% to +29.0%
1y range -34.5 30.8 excess 2y -83.0 -33.3
drawdown -55.5 -41.1
