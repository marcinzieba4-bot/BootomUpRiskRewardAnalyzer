# PG 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "PG"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/PG.json`, `retro/build_pg.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/pg/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`: CHEAP should clear the hurdle or beat SPY).

## What happened, in one paragraph

The stock (as traded) went from $72.02 (2008-01-04) to $73.15 (2008-09-12), $45.71 (2009-03-06) and $60.63 by the end of 2009. Every
one of the 105 dates was CHEAP and BUY. Over two years the dates of 2008 returned -12.6% to +13.8% (none cleared the 15%/yr hurdle; 35 of
52 beat SPY, every date to 2008-08-29 and none after it), the dates of 2009 +3.9% to +43.8% (17 of 53 cleared the hurdle, all between
2009-02-13 and 2009-07-31; 11 beat SPY). The call held on 63 of 105 dates. Scenario landings: BEAR 73, BASE 32.

## Observations (hypotheses)

1. **CHEAP against its own decade was a relative call that held only while the market fell faster.** The ten-year P/E window keeps the
   late 1990s' 25-38x, so the current-FY P/E sat at the 0th-13th percentile on every date (20.7x in January 2008, 11x in March 2009).
   From the first half of 2008 a staple at 18-20x lost little while SPY lost a third: the call held by beating SPY, not by making money
   (2-year returns -12.6% to +4.5%). From September 2008 to January 2009 PG fell less than SPY in the crash but then lagged its rebound:
   23 consecutive dates (2008-09-05 to 2009-02-06) where the call failed. A five-year window (untested on outcomes) moves 13 classes, all
   in January-September 2008, to FAIR.
2. **The best entries were the lowest P/E percentiles near the trough** (Q2 FY09 print dates, February-April 2009, 11-12x the anchor
   EPS: +25% to +44% over two years, 10 of 13 clearing the hurdle), as for IBM, but the 2-year prices landed nearest BEAR on 73 dates and BASE on
   32, none higher. The multiple, not the earnings, failed to mean-revert to the decade's median.
3. **The EPS reading did not matter.** The GAAP-only FY2009 ranges with the Folgers gain, core EPS, diluted ranges and no guide at all
   move no class: in a window this skewed every reading is CHEAP. The anchor's measure changed only the depth (Ratio B), not the class.
4. **The signals turned before the price did:** organic volume was under its BASE floor from Q4 FY08 (August 2008) and organic sales,
   volume and net sales at BEAR from the Q2 FY09 print, while the class stayed CHEAP: the valuation factor and the EPP floor dominated.
   A signal-led downgrade would have avoided the September 2008 to January 2009 dates that lagged SPY, but would also have sat out
   February-April 2009 (signals still at BEAR), the best entries.
5. Profile drift: the 2026 profile files P&G DURABLE (risk 1) against DURABLE (risk 2) here; no theme involved.

## Tables
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -1.1% | -12.6% to +13.8% | 0 | 35 | -10.9% | 35 |
| FY08E $3.475 (diluted EPS guide) (2008-01-04 to 2008-01-25) | 4 | -5.1% | -10.6% to -2.0% | 0 | 4 | -18.9% | 4 |
| FY08E $3.48 (diluted EPS guide) (2008-02-01 to 2008-04-25) | 13 | -1.1% | -5.6% to +1.9% | 0 | 13 | -16.6% | 13 |
| FY08E $3.49 (diluted EPS guide) (2008-05-01 to 2008-08-01) | 14 | -0.4% | -3.0% to +4.5% | 0 | 14 | -7.0% | 14 |
| FY09E $3.835 (adjusted EPS guide) (2008-08-06 to 2008-10-24) | 12 | -8.3% | -12.6% to +13.8% | 0 | 4 | -12.7% | 4 |
| FY09E $4.2 (diluted EPS guide) (2008-10-30 to 2008-11-07) | 2 | +6.5% | +6.4% to +6.5% | 0 | 0 | -2.0% | 0 |
| FY09E $4.33 (diluted EPS guide) (2008-11-14 to 2008-12-26) | 7 | +7.6% | +2.2% to +13.7% | 0 | 0 | -1.1% | 0 |
| latest print Q1 FY08 (2008-01-04 to 2008-01-25) | 4 | -5.1% | -10.6% to -2.0% | 0 | 4 | -18.9% | 4 |
| latest print Q2 FY08 (2008-02-01 to 2008-04-25) | 13 | -1.1% | -5.6% to +1.9% | 0 | 13 | -16.6% | 13 |
| latest print Q3 FY08 (2008-05-01 to 2008-08-01) | 14 | -0.4% | -3.0% to +4.5% | 0 | 14 | -7.0% | 14 |
| latest print Q4 FY08 (2008-08-06 to 2008-10-24) | 12 | -8.3% | -12.6% to +13.8% | 0 | 4 | -12.7% | 4 |
| latest print Q1 FY09 (2008-10-30 to 2008-12-26) | 9 | +7.2% | +2.2% to +13.7% | 0 | 0 | -1.8% | 0 |
3y (52 dates with one): 0 of 52 cleared, 20 beat SPY; range -7.9% to +20.7%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +24.6% | +3.9% to +43.8% | 17 | 11 | +18.0% | 28 |
| FY09E $4.33 (diluted EPS guide) (2009-01-02 to 2009-01-23) | 4 | +19.8% | +8.2% to +24.3% | 0 | 0 | +7.9% | 0 |
| FY09E $4.275 (diluted EPS guide) (2009-01-30 to 2009-04-24) | 13 | +33.9% | +24.6% to +43.8% | 10 | 0 | +25.9% | 10 |
| FY09E $4.225 (diluted EPS guide) (2009-05-01 to 2009-05-22) | 4 | +38.7% | +33.9% to +39.4% | 4 | 0 | +23.4% | 4 |
| FY09E $3.645 (core EPS guide) (2009-05-29 to 2009-07-31) | 10 | +30.3% | +17.7% to +35.2% | 3 | 0 | +20.7% | 3 |
| FY10E $3.725 (EPS from continuing operations guide) (2009-08-06 to 2009-09-04) | 5 | +24.9% | +21.0% to +25.6% | 0 | 5 | +19.9% | 5 |
| FY10E $3.515 (core EPS guide) (2009-09-11 to 2009-10-23) | 7 | +18.1% | +12.2% to +21.8% | 0 | 6 | +10.6% | 6 |
| FY10E $3.53 (core EPS guide) (2009-10-30 to 2009-12-31) | 10 | +10.5% | +3.9% to +18.4% | 0 | 0 | +3.5% | 0 |
| latest print Q1 FY09 (2009-01-02 to 2009-01-23) | 4 | +19.8% | +8.2% to +24.3% | 0 | 0 | +7.9% | 0 |
| latest print Q2 FY09 (2009-01-30 to 2009-04-24) | 13 | +33.9% | +24.6% to +43.8% | 10 | 0 | +25.9% | 10 |
| latest print Q3 FY09 (2009-05-01 to 2009-07-31) | 14 | +33.1% | +17.7% to +39.4% | 7 | 0 | +20.8% | 7 |
| latest print Q4 FY09 (2009-08-06 to 2009-10-23) | 12 | +21.0% | +12.2% to +25.6% | 0 | 11 | +13.9% | 11 |
| latest print Q1 FY10 (2009-10-30 to 2009-12-31) | 10 | +10.5% | +3.9% to +18.4% | 0 | 0 | +3.5% | 0 |
3y (53 dates with one): 3 of 53 cleared, 0 beat SPY; range +15.2% to +60.1%
