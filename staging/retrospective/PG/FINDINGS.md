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

# PG 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models of 2010-2013 were built, validated, firewalled, committed and
pushed (retro/README.md, "PG 2010-2013"). The 2008-2009 findings above were first opened at this step. These are hypotheses for the live
model, to be tested on other tickers and periods; none may feed `retro/facts/PG.json`, `retro/build_pg.py`, the engine or any rule of any
ticker (CLAUDE.md, "Tickers are separate"). Tables: `python3 retro/generators/pg/findings_tables.py 2010,2011,2012,2013`.

## What happened, in one paragraph

The stock (as traded) went from $60.44 (2010-01-08) to $59-67 through 2010-2012 and $76-85 in 2013 ($81.41 on 2013-12-31). The dates
were CHEAP on 149 (to 2012-11-02 but for 2012-02-17), RICH on 59 (from February 2013) and FAIR on 1; BUY on all 209. Two-year total
returns: 2010 +6.1% to +22.4% (none cleared the 15%/yr hurdle, 1 beat SPY), 2011 +12.7% to +47.5% (23 cleared, 21 beat SPY), 2012 +22.4%
to +46.5% (20 cleared, none beat SPY), 2013 -7.0% to +38.0% (3 cleared, none beat SPY; the 23 dates of FY14E $4.29 -7.0% to +4.7%). The
call held on 100 of 209 dates: CHEAP on 50 of 149, RICH on 50 of 59. Scenario landings: BASE 122, BEAR 87.

## Observations (hypotheses)

1. **CHEAP against the decade was again a relative reading that a rising market overran.** At 14-18x guided core EPS the stock sat at the
   3rd-40th percentile of a window still holding 1999-2002's high multiples, and the class held mostly CHEAP for three years, while PG
   returned 6-47% over two years and lagged SPY on all but 22 of 209 dates. The anchor (guided core EPS rising $3.53 to $4.29) and the
   organic-growth BASE (+0.5% to +3.9%/yr) were close to what PG delivered; the miss was the benchmark, not the stock's own path. A
   five-year window (untested on outcomes) moves 43 classes from CHEAP to RICH, mostly 2012-2013.
2. **The cheapest P/E dates did best**, as in 2008-2009: the August-December 2011 dates at 14-15x FY12E (+25% to +48% over two years, 14 of
   22 clearing the hurdle) and May-July 2012 after the Q3 FY12 cut to $3.82-3.88 (11 of 14 cleared). Dates after a guide cut, with the
   price falling into it, beat the dates after a raise.
3. **RICH from 2013 held as a call but not as a warning.** The 51 RICH dates of 2013 returned -7.0% to +38.0% over two years (median
   +6.2%): RICH avoided a hurdle that was not cleared, but the stock did not fall; the FY14E dates (19x at the window median) went flat.
   RICH arrived as the window's median fell to 19x and the price rose, not because the earnings anchor weakened.
4. **The batch's judgement calls barely mattered:** core vs GAAP EPS, the ex-gain range, the FY2014 conversion, the core operating margin
   and BASE on the fiscal-year range each move 1-12 classes. The window length and the signal values decide the class far more (43 and
   17-60 classes in the sensitivity runs).
5. **The impairment quarter (Q2 FY12, operating margin at BEAR) did not mark a low or a high:** the 13 dates after it returned +22% to
   +30% over two years, in line with the year.

## Tables (2010-2013)

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +12.7% | +6.1% to +22.4% | 0 | 1 | +4.0% | 1 |
| FY10E $3.53 (core EPS guide) (2010-01-08 to 2010-01-22) | 3 | +16.3% | +14.7% to +16.5% | 0 | 1 | +5.5% | 1 |
| FY10E $3.58 (core EPS guide) (2010-01-29 to 2010-04-23) | 13 | +11.6% | +8.6% to +13.3% | 0 | 0 | +1.6% | 0 |
| FY10E $3.65 (core EPS guide) (2010-04-30 to 2010-07-30) | 14 | +9.1% | +6.1% to +13.3% | 0 | 0 | +4.8% | 0 |
| FY11E $3.96 (core EPS guide) (2010-08-04 to 2010-12-31) | 22 | +18.1% | +10.9% to +22.4% | 0 | 0 | +5.3% | 0 |
| latest print Q1 FY10 (2010-01-08 to 2010-01-22) | 3 | +16.3% | +14.7% to +16.5% | 0 | 1 | +5.5% | 1 |
| latest print Q2 FY10 (2010-01-29 to 2010-04-23) | 13 | +11.6% | +8.6% to +13.3% | 0 | 0 | +1.6% | 0 |
| latest print Q3 FY10 (2010-04-30 to 2010-07-30) | 14 | +9.1% | +6.1% to +13.3% | 0 | 0 | +4.8% | 0 |
| latest print Q4 FY10 (2010-08-04 to 2010-10-22) | 12 | +18.5% | +14.8% to +22.4% | 0 | 0 | +7.1% | 0 |
| latest print Q1 FY11 (2010-10-28 to 2010-12-31) | 10 | +14.5% | +10.9% to +18.7% | 0 | 0 | +2.8% | 0 |
3y (52 dates with one): 0 of 52 cleared, 1 beat SPY; range +23.5% to +47.4%
1y range -2.1 12.5 excess 2y -28.6 0.6
drawdown -13.3 -13.3

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | +30.9% | +12.7% to +47.5% | 23 | 21 | +12.1% | 35 |
| FY11E $3.96 (core EPS guide) (2011-01-07 to 2011-04-21) | 16 | +30.6% | +12.7% to +35.6% | 6 | 12 | +7.2% | 12 |
| FY11E $3.935 (core EPS guide) (2011-04-29 to 2011-07-29) | 14 | +28.3% | +24.0% to +37.6% | 3 | 9 | +10.3% | 9 |
| FY12E $4.25 (core EPS guide) (2011-08-05 to 2011-10-28) | 13 | +32.7% | +25.4% to +41.8% | 7 | 0 | +19.4% | 7 |
| FY12E $4.24 (core EPS guide) (2011-11-04 to 2011-12-30) | 9 | +36.0% | +28.8% to +47.5% | 7 | 0 | +19.9% | 7 |
| latest print Q1 FY11 (2011-01-07 to 2011-01-21) | 3 | +12.8% | +12.7% to +13.0% | 0 | 0 | +1.1% | 0 |
| latest print Q2 FY11 (2011-01-28 to 2011-04-21) | 13 | +30.9% | +21.7% to +35.6% | 6 | 12 | +8.9% | 12 |
| latest print Q3 FY11 (2011-04-29 to 2011-07-29) | 14 | +28.3% | +24.0% to +37.6% | 3 | 9 | +10.3% | 9 |
| latest print Q4 FY11 (2011-08-05 to 2011-10-21) | 12 | +32.7% | +25.4% to +41.8% | 6 | 0 | +19.4% | 6 |
| latest print Q1 FY12 (2011-10-28 to 2011-12-30) | 10 | +36.0% | +28.8% to +47.5% | 8 | 0 | +19.9% | 8 |
3y (52 dates with one): 1 of 52 cleared, 0 beat SPY; range +29.3% to +57.2%
1y range -2.7 17.7 excess 2y -27.2 15.0
drawdown -13.3 -12.7

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 44 | +29.4% | +22.4% to +46.5% | 14 | 0 | +21.0% | 14 |
| class RICH, legacy tier BUY (2012-02-17 to 2012-12-21) | 8 | +35.1% | +29.5% to +41.1% | 6 | 0 | +17.2% | 2 |
| FY12E $4.24 (core EPS guide) (2012-01-06 to 2012-01-20) | 3 | +28.4% | +26.7% to +28.5% | 0 | 0 | +19.5% | 0 |
| FY12E $4.05 (core EPS guide) (2012-01-27 to 2012-02-10) | 3 | +29.3% | +28.0% to +29.4% | 0 | 0 | +24.2% | 0 |
| FY12E $3.365 (diluted EPS guide) (2012-02-17 to 2012-02-17) | 1 | +29.5% | +29.5% to +29.5% | 0 | 0 | +22.3% | 1 |
| FY12E $3.98 (core EPS guide) (2012-02-24 to 2012-04-20) | 9 | +25.0% | +22.4% to +29.8% | 0 | 0 | +18.4% | 0 |
| FY12E $3.85 (core EPS guide) (2012-04-27 to 2012-07-27) | 14 | +35.1% | +29.6% to +41.5% | 11 | 0 | +27.3% | 11 |
| FY13E $3.9 (core EPS guide) (2012-08-03 to 2012-12-28) | 22 | +31.6% | +27.3% to +46.5% | 9 | 0 | +18.2% | 4 |
| latest print Q1 FY12 (2012-01-06 to 2012-01-20) | 3 | +28.4% | +26.7% to +28.5% | 0 | 0 | +19.5% | 0 |
| latest print Q2 FY12 (2012-01-27 to 2012-04-20) | 13 | +25.6% | +22.4% to +29.8% | 0 | 0 | +19.0% | 1 |
| latest print Q3 FY12 (2012-04-27 to 2012-07-27) | 14 | +35.1% | +29.6% to +41.5% | 11 | 0 | +27.3% | 11 |
| latest print Q4 FY12 (2012-08-03 to 2012-10-19) | 12 | +29.0% | +27.3% to +31.7% | 0 | 0 | +19.2% | 0 |
| latest print Q1 FY13 (2012-10-26 to 2012-12-28) | 10 | +36.5% | +29.7% to +46.5% | 9 | 0 | +17.4% | 4 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +9.2% to +48.4%
1y range 7.4 34.7 excess 2y -19.4 -3.8
drawdown -12.7 -11.4

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2013-01-04 to 2013-12-31) | 51 | +6.2% | -7.0% to +38.0% | 3 | 0 | +5.2% | 48 |
| class CHEAP, legacy tier BUY (2013-01-25 to 2013-01-25) | 1 | +29.8% | +29.8% to +29.8% | 0 | 0 | +13.3% | 0 |
| class FAIR, legacy tier BUY (2013-10-04 to 2013-10-04) | 1 | +2.0% | +2.0% to +2.0% | 0 | 0 | +8.2% | 0 |
| FY13E $3.9 (core EPS guide) (2013-01-04 to 2013-01-18) | 3 | +37.5% | +36.7% to +38.0% | 3 | 0 | +19.3% | 0 |
| FY13E $4.02 (core EPS guide) (2013-01-25 to 2013-02-08) | 3 | +19.6% | +17.6% to +29.8% | 0 | 0 | +10.0% | 2 |
| FY13E $3.99 (core EPS guide) (2013-02-15 to 2013-04-19) | 10 | +13.7% | +7.5% to +18.7% | 0 | 0 | +8.8% | 10 |
| FY13E $4.0 (core EPS guide) (2013-04-25 to 2013-07-26) | 14 | +8.5% | +3.8% to +12.4% | 0 | 0 | +7.7% | 14 |
| FY14E $4.293 (core EPS guide) (2013-08-02 to 2013-12-31) | 23 | -0.0% | -7.0% to +4.7% | 0 | 0 | +3.0% | 22 |
| latest print Q1 FY13 (2013-01-04 to 2013-01-18) | 3 | +37.5% | +36.7% to +38.0% | 3 | 0 | +19.3% | 0 |
| latest print Q2 FY13 (2013-01-25 to 2013-04-19) | 13 | +16.1% | +7.5% to +29.8% | 0 | 0 | +9.1% | 12 |
| latest print Q3 FY13 (2013-04-25 to 2013-07-26) | 14 | +8.5% | +3.8% to +12.4% | 0 | 0 | +7.7% | 14 |
| latest print Q4 FY13 (2013-08-02 to 2013-10-18) | 12 | -0.0% | -7.0% to +2.0% | 0 | 0 | +5.0% | 11 |
| latest print Q1 FY14 (2013-10-25 to 2013-12-31) | 11 | +0.5% | -6.7% to +4.7% | 0 | 0 | -2.9% | 11 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range +6.7% to +26.4%
1y range 1.0 19.9 excess 2y -31.1 -4.1
drawdown -27.2 -11.4
landing {'BASE': 122, 'BEAR': 87}
