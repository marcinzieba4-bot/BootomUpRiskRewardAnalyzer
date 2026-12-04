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

## PG 2014-2017 (HINDSIGHT: labels, never inputs)

Written after the build, the validation outputs, the README section ("PG 2014-2017") and the firewall result were committed and pushed,
and after `retro_tool.py outcome` wrote the 209 outcomes. Nothing here may feed a fact sheet, a builder or a rule; changing a rule means a
new method version and a full re-run. The earlier sections of this file were not opened by the session that wrote this one. Tables:
`python3 retro/generators/pg/findings_tables.py 2014,2015,2016,2017`.

What the outcomes show (2-year total returns, against the 15%/yr hurdle and SPY):
- **2014 (RICH on all 52 dates):** median 2-year returns +0.2% to +12.1% by group, none cleared the hurdle and 11 beat SPY; the call held
  on most dates. The ten weeks on the diluted FY2015 ranges with the Batteries impairments (from 2014-10-24, AVOID) returned -3.4% to +5.6%.
- **2015 (RICH on all 53):** the AVOID dates of January to July returned +13.6% to +16.5% (median), none clearing the hurdle; the
  WATCHLIST and ACCUMULATE dates after the August 2015 sell-off returned +20% to +45%, 7 of 14 clearing it: the RICH class missed that
  rebound.
- **2016:** RICH January-July (+0.6% median for the AVOID dates, none cleared); **CHEAP from 2016-08-03 on the FY2017 diluted range with the
  Coty gain**: the first twelve dates returned a median +1.4% (none cleared, none beat SPY), the October-December dates +16.4%.
- **2017:** CHEAP January-July (+22.6% median, 4 of 29 cleared, 12 beat SPY); **RICH from 2017-07-28 on the core FY2018 guide: +40.5%
  median, all 23 dates cleared the hurdle and beat SPY** (the call did not hold on any of them).

Hypotheses (for the owner; not inputs, not rules):
- The 51 CHEAP dates rest on a diluted range that includes a one-time divestiture gain booked in discontinued operations (the README's
  largest call). Their outcomes were middling (median +1.4% for the first twelve, +16% to +23% later), so neither the CHEAP call nor its
  RICH alternative (core words honoured) looks clearly right on these dates; the evidence does not settle the rule.
- RICH on a consumer staple whose ten-year P/E median is about 20x missed both rebounds of the range (late 2015, late 2017). The P/E
  window and the rule-T signal thresholds are fixed from 2007-2008 and were not revisited; a sensitivity of the signals at XBULL moves 65
  classes of 2014-2016, so the signals carry much of the RICH call.
- None of this changes method r2. Any change would be a new method version, re-run over every date, with the reason recorded.


## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2014-01-03 to 2014-08-15) | 33 | +10.0% | +0.3% to +15.1% | 0 | 10 | -1.8% | 23 |
| class RICH, legacy tier ACCUMULATE (2014-08-22 to 2014-10-17) | 9 | +11.6% | +10.1% to +12.6% | 0 | 1 | -3.9% | 8 |
| class RICH, legacy tier AVOID (2014-10-24 to 2014-12-26) | 10 | +0.2% | -3.4% to +5.6% | 0 | 0 | -6.8% | 10 |
| FY14E $4.293 (core EPS guide) (2014-01-03 to 2014-02-07) | 6 | +5.1% | +0.3% to +13.4% | 0 | 2 | -0.8% | 4 |
| FY14E $4.212 (core EPS guide) (2014-02-14 to 2014-04-17) | 10 | +10.1% | +7.9% to +13.7% | 0 | 4 | -1.1% | 6 |
| FY14E $4.181 (core EPS guide) (2014-04-24 to 2014-07-25) | 14 | +10.0% | +5.3% to +14.5% | 0 | 4 | -2.3% | 10 |
| FY15E $4.22 (last full year, FY14) (2014-08-01 to 2014-10-17) | 12 | +12.1% | +10.1% to +15.1% | 0 | 1 | -3.2% | 11 |
| FY15E $3.87 (diluted EPS guide) (2014-10-24 to 2014-11-07) | 3 | +5.0% | +3.1% to +5.6% | 0 | 0 | -5.4% | 3 |
| FY15E $3.469 (diluted EPS guide) (2014-11-14 to 2014-12-26) | 7 | -2.2% | -3.4% to +1.0% | 0 | 0 | -7.8% | 7 |
| latest print Q1 FY14 (2014-01-03 to 2014-01-17) | 3 | +1.0% | +0.3% to +5.1% | 0 | 0 | -1.4% | 3 |
| latest print Q2 FY14 (2014-01-24 to 2014-04-17) | 13 | +10.1% | +4.3% to +13.7% | 0 | 6 | -0.8% | 7 |
| latest print Q3 FY14 (2014-04-24 to 2014-07-25) | 14 | +10.0% | +5.3% to +14.5% | 0 | 4 | -2.3% | 10 |
| latest print Q4 FY14 (2014-08-01 to 2014-10-17) | 12 | +12.1% | +10.1% to +15.1% | 0 | 1 | -3.2% | 11 |
| latest print Q1 FY15 (2014-10-24 to 2014-12-26) | 10 | +0.2% | -3.4% to +5.6% | 0 | 0 | -6.8% | 10 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +6.6% to +27.7%
1y range -14.8 17.4 excess 2y -15.9 3.2
drawdown -27.2 -27.2

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 39 | +15.8% | -2.1% to +31.5% | 0 | 5 | +6.7% | 34 |
| class RICH, legacy tier WATCHLIST (2015-07-31 to 2015-11-27) | 12 | +34.2% | +20.0% to +42.4% | 6 | 6 | +21.4% | 5 |
| class RICH, legacy tier ACCUMULATE (2015-08-07 to 2015-09-11) | 2 | +45.2% | +28.3% to +45.2% | 1 | 2 | +28.6% | 0 |
| FY15E $3.469 (diluted EPS guide) (2015-01-02 to 2015-04-17) | 16 | +13.6% | -2.1% to +18.1% | 0 | 0 | -0.2% | 16 |
| FY15E $3.148 (diluted EPS guide) (2015-04-24 to 2015-07-24) | 14 | +16.5% | +13.0% to +21.5% | 0 | 2 | +8.3% | 12 |
| FY16E $3.855 (diluted EPS guide) (2015-07-31 to 2015-12-31) | 23 | +27.7% | +20.0% to +45.2% | 7 | 11 | +17.1% | 11 |
| latest print Q1 FY15 (2015-01-02 to 2015-01-23) | 4 | -0.6% | -2.1% to +2.5% | 0 | 0 | -7.1% | 4 |
| latest print Q2 FY15 (2015-01-28 to 2015-04-17) | 12 | +13.9% | +8.1% to +18.1% | 0 | 0 | +2.9% | 12 |
| latest print Q3 FY15 (2015-04-24 to 2015-07-24) | 14 | +16.5% | +13.0% to +21.5% | 0 | 2 | +8.3% | 12 |
| latest print Q4 FY15 (2015-07-31 to 2015-10-16) | 12 | +35.0% | +24.6% to +45.2% | 7 | 11 | +21.9% | 0 |
| latest print Q1 FY16 (2015-10-23 to 2015-12-31) | 11 | +23.0% | +20.0% to +27.7% | 0 | 0 | +14.9% | 11 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -1.7% to +37.5%
1y range -14.9 32.1 excess 2y -19.1 14.0
drawdown -25.7 -9.0

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2016-01-08 to 2016-01-15) | 2 | +27.9% | +26.7% to +27.9% | 0 | 0 | +19.6% | 2 |
| class RICH, legacy tier AVOID (2016-01-22 to 2016-07-29) | 28 | +0.6% | -5.1% to +25.8% | 0 | 0 | +6.6% | 28 |
| class CHEAP, legacy tier BUY (2016-08-03 to 2016-12-30) | 22 | +6.9% | -4.3% to +21.5% | 0 | 2 | -3.6% | 2 |
| FY16E $3.855 (diluted EPS guide) (2016-01-08 to 2016-01-22) | 3 | +26.7% | +25.8% to +27.9% | 0 | 0 | +17.9% | 3 |
| FY16E $3.553 (core EPS guide) (2016-01-27 to 2016-04-22) | 13 | +1.7% | -2.1% to +18.2% | 0 | 0 | +8.0% | 13 |
| FY16E $3.591 (core EPS guide) (2016-04-27 to 2016-07-29) | 14 | -1.4% | -5.1% to +0.8% | 0 | 0 | +3.4% | 14 |
| FY17E $5.535 (diluted EPS guide) (2016-08-03 to 2016-10-21) | 12 | +1.4% | -4.3% to +10.1% | 0 | 0 | -4.7% | 0 |
| FY17E $5.443 (diluted EPS guide) (2016-10-26 to 2016-12-30) | 10 | +16.4% | +6.9% to +21.5% | 0 | 2 | -2.0% | 2 |
| latest print Q1 FY16 (2016-01-08 to 2016-01-22) | 3 | +26.7% | +25.8% to +27.9% | 0 | 0 | +17.9% | 3 |
| latest print Q2 FY16 (2016-01-27 to 2016-04-22) | 13 | +1.7% | -2.1% to +18.2% | 0 | 0 | +8.0% | 13 |
| latest print Q3 FY16 (2016-04-27 to 2016-07-29) | 14 | -1.4% | -5.1% to +0.8% | 0 | 0 | +3.4% | 14 |
| latest print Q4 FY16 (2016-08-03 to 2016-10-21) | 12 | +1.4% | -4.3% to +10.1% | 0 | 0 | -4.7% | 0 |
| latest print Q1 FY17 (2016-10-26 to 2016-12-30) | 10 | +16.4% | +6.9% to +21.5% | 0 | 2 | -2.0% | 2 |
3y (52 dates with one): 8 of 52 cleared, 20 beat SPY; range +27.6% to +59.3%
1y range 3.2 16.5 excess 2y -41.0 2.6
drawdown -24.9 -9.0

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2017-01-06 to 2017-07-21) | 29 | +22.6% | +11.0% to +38.5% | 4 | 12 | -1.9% | 12 |
| class RICH, legacy tier AVOID (2017-07-28 to 2017-12-29) | 23 | +40.5% | +33.0% to +49.8% | 23 | 23 | +13.1% | 0 |
| FY17E $5.443 (diluted EPS guide) (2017-01-06 to 2017-01-13) | 2 | +15.9% | +15.3% to +15.9% | 0 | 0 | -1.9% | 0 |
| FY17E $5.498 (diluted EPS guide) (2017-01-20 to 2017-07-21) | 27 | +22.9% | +11.0% to +38.5% | 4 | 12 | -1.4% | 12 |
| FY18E $4.155 (core EPS guide) (2017-07-28 to 2017-12-29) | 23 | +40.5% | +33.0% to +49.8% | 23 | 23 | +13.1% | 0 |
| latest print Q1 FY17 (2017-01-06 to 2017-01-13) | 2 | +15.9% | +15.3% to +15.9% | 0 | 0 | -1.9% | 0 |
| latest print Q2 FY17 (2017-01-20 to 2017-04-21) | 14 | +17.9% | +11.0% to +26.1% | 0 | 0 | -5.6% | 0 |
| latest print Q3 FY17 (2017-04-27 to 2017-07-21) | 13 | +30.4% | +22.6% to +38.5% | 4 | 12 | +4.1% | 12 |
| latest print Q4 FY17 (2017-07-28 to 2017-10-13) | 12 | +36.3% | +33.0% to +43.2% | 12 | 12 | +8.3% | 0 |
| latest print Q1 FY18 (2017-10-20 to 2017-12-29) | 11 | +42.9% | +39.7% to +49.8% | 11 | 11 | +20.9% | 0 |
3y (52 dates with one): 29 of 52 cleared, 51 beat SPY; range +23.5% to +73.8%
1y range -13.9 10.5 excess 2y -10.9 27.2
drawdown -24.9 -22.8
landing {'BASE': 94, 'BEAR': 27, 'BULL': 65, 'XBULL': 23}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "DURABLE", "reviewed": "2026-09-22", "risk": 1, "why": "P&G: consumer staples compounder, 70 dividend'}
2014-01-03 80.45 FY14E $4.293 (core EPS guide) Q1 FY14 5.1 -10.7 32.2 14.4 -1.4 -27.2 True BASE
2014-01-10 80.3 FY14E $4.293 (core EPS guide) Q1 FY14 1.0 -7.6 32.2 13.7 -1.5 -27.2 True BEAR
2014-01-17 79.88 FY14E $4.293 (core EPS guide) Q1 FY14 0.3 -6.3 32.2 16.5 -1.4 -27.2 True BEAR
2014-01-24 79.18 FY14E $4.293 (core EPS guide) Q2 FY14 4.3 -6.7 32.2 20.9 -0.8 -27.2 True BASE
2014-01-31 76.62 FY14E $4.293 (core EPS guide) Q2 FY14 13.4 0.2 32.2 23.5 2.4 -27.2 False BASE
2014-02-07 77.31 FY14E $4.293 (core EPS guide) Q2 FY14 11.8 2.7 32.2 24.1 1.3 -27.2 False BASE
2014-02-14 79.4 FY14E $4.212 (core EPS guide) Q2 FY14 8.6 2.8 32.2 20.6 -1.4 -27.2 False BASE
2014-02-21 77.97 FY14E $4.212 (core EPS guide) Q2 FY14 11.6 2.8 32.2 27.7 0.3 -27.2 False BASE
2014-02-28 78.66 FY14E $4.212 (core EPS guide) Q2 FY14 9.7 0.7 32.2 25.8 -0.7 -27.2 False BASE
2014-03-07 78.38 FY14E $4.212 (core EPS guide) Q2 FY14 12.7 1.9 32.2 25.3 -0.4 -27.2 False BASE
2014-03-14 78.98 FY14E $4.212 (core EPS guide) Q2 FY14 9.4 -4.6 32.2 25.2 -1.1 -27.2 True BASE
2014-03-21 77.88 FY14E $4.212 (core EPS guide) Q2 FY14 13.7 -0.7 32.2 27.2 0.3 -27.2 True BASE
2014-03-28 79.76 FY14E $4.212 (core EPS guide) Q2 FY14 10.1 -3.9 32.2 23.7 -2.1 -27.2 True BASE
2014-04-04 79.77 FY14E $4.212 (core EPS guide) Q2 FY14 10.9 -4.2 32.2 22.6 -2.1 -27.2 True BASE
2014-04-11 80.76 FY14E $4.212 (core EPS guide) Q2 FY14 8.9 -8.0 32.2 21.0 -3.3 -27.2 True BASE
2014-04-17 81.76 FY14E $4.212 (core EPS guide) Q2 FY14 7.9 -8.0 32.2 20.2 -4.5 -27.2 True BASE
2014-04-24 81.15 FY14E $4.181 (core EPS guide) Q3 FY14 6.2 -9.4 32.2 20.2 -3.8 -27.2 True BASE
2014-05-02 81.92 FY14E $4.181 (core EPS guide) Q3 FY14 5.3 -9.7 32.2 15.0 -4.7 -27.2 True BASE
2014-05-09 82.39 FY14E $4.181 (core EPS guide) Q3 FY14 6.0 -7.9 32.2 14.5 -5.2 -27.2 True BASE
2014-05-16 80.33 FY14E $4.181 (core EPS guide) Q3 FY14 8.2 -6.2 32.2 17.3 -2.8 -27.2 True BASE
2014-05-23 80.52 FY14E $4.181 (core EPS guide) Q3 FY14 6.1 -6.0 32.2 16.8 -3.0 -27.2 True BASE
2014-05-30 80.79 FY14E $4.181 (core EPS guide) Q3 FY14 7.3 -6.1 32.2 18.0 -3.3 -27.2 True BASE
2014-06-06 80.03 FY14E $4.181 (core EPS guide) Q3 FY14 10.0 -2.4 32.2 20.9 -2.3 -27.2 True BASE
2014-06-13 79.64 FY14E $4.181 (core EPS guide) Q3 FY14 10.3 -1.4 32.2 20.6 -1.7 -27.2 True BASE
2014-06-20 79.93 FY14E $4.181 (core EPS guide) Q3 FY14 10.5 0.1 32.2 22.1 -2.0 -27.2 False BASE
2014-06-27 79.02 FY14E $4.181 (core EPS guide) Q3 FY14 9.4 3.2 32.2 22.2 -0.8 -27.2 False BASE
2014-07-03 79.98 FY14E $4.181 (core EPS guide) Q3 FY14 12.6 2.4 32.2 19.6 -1.8 -27.2 False BASE
2014-07-11 81.16 FY14E $4.181 (core EPS guide) Q3 FY14 12.1 -0.7 32.2 16.7 -3.2 -27.2 True BASE
2014-07-18 80.55 FY14E $4.181 (core EPS guide) Q3 FY14 12.4 -1.3 32.2 19.1 -2.3 -27.2 True BASE
2014-07-25 79.56 FY14E $4.181 (core EPS guide) Q3 FY14 14.5 0.7 32.2 22.1 -1.0 -27.2 False BASE
2014-08-01 79.65 FY15E $4.22 (last full year, FY14) Q4 FY14 15.1 -1.9 32.2 24.4 -1.0 -27.2 True BASE
2014-08-08 80.95 FY15E $4.22 (last full year, FY14) Q4 FY14 12.5 -4.7 32.2 23.0 -2.3 -27.2 True BASE
2014-08-15 81.78 FY15E $4.22 (last full year, FY14) Q4 FY14 12.9 -3.4 32.2 22.5 -3.0 -27.2 True BASE
2014-08-22 83.39 FY15E $4.22 (last full year, FY14) Q4 FY14 10.5 -3.4 32.2 20.9 -4.6 -27.2 True BASE
2014-08-29 83.11 FY15E $4.22 (last full year, FY14) Q4 FY14 12.6 -0.4 32.2 20.7 -3.9 -27.2 True BASE
2014-09-05 83.77 FY15E $4.22 (last full year, FY14) Q4 FY14 11.6 -1.2 32.2 20.2 -4.2 -27.2 True BASE
2014-09-12 83.26 FY15E $4.22 (last full year, FY14) Q4 FY14 12.3 -0.5 32.2 21.9 -3.2 -27.2 True BASE
2014-09-19 84.47 FY15E $4.22 (last full year, FY14) Q4 FY14 10.9 0.3 32.2 21.0 -4.2 -27.2 False BASE
2014-09-26 84.58 FY15E $4.22 (last full year, FY14) Q4 FY14 10.1 -2.5 32.2 19.0 -3.9 -27.2 True BASE
2014-10-03 83.79 FY15E $4.22 (last full year, FY14) Q4 FY14 12.1 -2.0 32.2 19.5 -2.6 -27.2 True BASE
2014-10-10 84.69 FY15E $4.22 (last full year, FY14) Q4 FY14 11.4 -6.5 32.2 17.6 -3.3 -27.2 True BASE
2014-10-17 83.27 FY15E $4.22 (last full year, FY14) Q4 FY14 11.8 -5.4 32.2 21.1 -1.3 -27.2 True BASE
2014-10-24 85.16 FY15E $3.87 (diluted EPS guide) Q1 FY15 5.0 -8.8 32.2 11.6 -3.3 -27.2 True BASE
2014-10-31 87.27 FY15E $3.87 (diluted EPS guide) Q1 FY15 5.6 -4.0 32.2 8.1 -5.4 -27.2 True BULL
2014-11-07 89.13 FY15E $3.87 (diluted EPS guide) Q1 FY15 3.1 -6.0 32.2 6.6 -7.1 -27.2 True BULL
2014-11-14 88.11 FY15E $3.469 (diluted EPS guide) Q1 FY15 0.2 -10.0 32.2 10.0 -5.8 -27.2 True BULL
2014-11-21 88.6 FY15E $3.469 (diluted EPS guide) Q1 FY15 -0.7 -11.4 32.2 9.2 -6.2 -27.2 True BULL
2014-11-28 90.43 FY15E $3.469 (diluted EPS guide) Q1 FY15 -2.3 -12.8 32.2 7.8 -8.0 -27.2 True BULL
2014-12-05 90.38 FY15E $3.469 (diluted EPS guide) Q1 FY15 -2.3 -12.7 32.2 10.0 -7.8 -27.2 True BULL
2014-12-12 89.55 FY15E $3.469 (diluted EPS guide) Q1 FY15 1.0 -15.9 32.2 9.3 -6.8 -27.2 True BULL
2014-12-19 92.05 FY15E $3.469 (diluted EPS guide) Q1 FY15 -2.2 -15.6 32.2 8.3 -9.2 -27.2 True BULL
2014-12-26 93.46 FY15E $3.469 (diluted EPS guide) Q1 FY15 -3.4 -15.9 32.2 7.6 -10.5 -27.2 True BULL
2015-01-02 90.44 FY15E $3.469 (diluted EPS guide) Q1 FY15 -1.2 -14.2 32.2 9.1 -7.4 -25.7 True BULL
2015-01-09 90.25 FY15E $3.469 (diluted EPS guide) Q1 FY15 -0.6 -15.8 32.2 9.8 -7.1 -25.7 True BULL
2015-01-16 91.25 FY15E $3.469 (diluted EPS guide) Q1 FY15 -2.1 -19.1 32.2 7.7 -7.9 -25.7 True BULL
2015-01-23 90.08 FY15E $3.469 (diluted EPS guide) Q1 FY15 2.5 -12.1 32.2 7.8 -6.6 -24.4 True BULL
2015-01-28 85.15 FY15E $3.469 (diluted EPS guide) Q2 FY15 8.1 -10.7 32.2 12.5 -1.0 -21.5 True BULL
2015-02-06 85.61 FY15E $3.469 (diluted EPS guide) Q2 FY15 8.3 -7.3 32.2 5.7 -1.4 -21.1 True BULL
2015-02-13 85.9 FY15E $3.469 (diluted EPS guide) Q2 FY15 9.0 -6.1 32.2 4.3 -1.5 -21.1 True BULL
2015-02-20 84.87 FY15E $3.469 (diluted EPS guide) Q2 FY15 13.6 -1.8 32.2 5.4 -0.2 -20.4 True BULL
2015-02-27 85.13 FY15E $3.469 (diluted EPS guide) Q2 FY15 13.0 -3.7 32.2 4.1 -0.3 -20.3 True BULL
2015-03-06 82.66 FY15E $3.469 (diluted EPS guide) Q2 FY15 15.8 -3.0 32.2 6.6 2.9 -19.8 True BULL
2015-03-13 81.83 FY15E $3.469 (diluted EPS guide) Q2 FY15 18.1 -1.7 32.2 7.3 4.2 -19.8 True BULL
2015-03-20 84.74 FY15E $3.469 (diluted EPS guide) Q2 FY15 13.9 -2.8 32.2 2.0 0.8 -19.8 True BULL
2015-03-27 82.31 FY15E $3.469 (diluted EPS guide) Q2 FY15 16.4 -1.4 32.2 4.3 4.0 -18.6 True BULL
2015-04-02 82.43 FY15E $3.469 (diluted EPS guide) Q2 FY15 15.5 -3.0 32.2 3.7 4.0 -18.6 True BULL
2015-04-10 83.35 FY15E $3.469 (diluted EPS guide) Q2 FY15 13.8 -2.5 32.2 3.7 3.0 -18.6 True BULL
2015-04-17 82.53 FY15E $3.469 (diluted EPS guide) Q2 FY15 16.0 -1.1 32.2 4.8 4.2 -18.1 True BULL
2015-04-24 81.0 FY15E $3.148 (diluted EPS guide) Q3 FY15 17.2 0.9 32.2 -0.4 6.3 -17.3 False BULL
2015-05-01 80.29 FY15E $3.148 (diluted EPS guide) Q3 FY15 15.1 -2.3 32.2 -0.2 7.5 -17.3 True BULL
2015-05-08 80.96 FY15E $3.148 (diluted EPS guide) Q3 FY15 13.5 -3.9 32.2 -1.7 6.7 -17.3 True BULL
2015-05-15 81.05 FY15E $3.148 (diluted EPS guide) Q3 FY15 13.1 -4.2 32.2 0.1 6.7 -17.3 True BULL
2015-05-22 79.95 FY15E $3.148 (diluted EPS guide) Q3 FY15 14.5 -2.1 32.2 2.8 8.3 -17.3 True BULL
2015-05-29 78.39 FY15E $3.148 (diluted EPS guide) Q3 FY15 18.1 -0.5 32.2 4.9 10.6 -17.3 True BULL
2015-06-05 77.43 FY15E $3.148 (diluted EPS guide) Q3 FY15 21.5 1.0 32.2 6.1 12.1 -17.3 False BULL
2015-06-12 78.87 FY15E $3.148 (diluted EPS guide) Q3 FY15 18.7 -1.4 32.2 8.3 10.2 -17.3 True BULL
2015-06-19 80.54 FY15E $3.148 (diluted EPS guide) Q3 FY15 18.2 -2.1 32.2 4.9 8.0 -17.3 True BULL
2015-06-26 79.34 FY15E $3.148 (diluted EPS guide) Q3 FY15 19.4 -0.9 32.2 8.6 9.8 -17.3 True BULL
2015-07-02 79.93 FY15E $3.148 (diluted EPS guide) Q3 FY15 15.7 -5.2 32.2 7.9 9.1 -17.3 True BULL
2015-07-10 80.95 FY15E $3.148 (diluted EPS guide) Q3 FY15 14.2 -6.9 32.2 8.7 7.8 -17.3 True BULL
2015-07-17 82.24 FY15E $3.148 (diluted EPS guide) Q3 FY15 13.0 -6.8 32.2 7.2 6.1 -17.2 True BULL
2015-07-24 80.29 FY15E $3.148 (diluted EPS guide) Q3 FY15 16.5 -6.5 32.2 8.6 8.8 -15.6 True BULL
2015-07-31 76.7 FY16E $3.855 (diluted EPS guide) Q4 FY15 24.6 3.1 32.2 15.3 14.0 -11.3 False BULL
2015-08-07 75.48 FY16E $3.855 (diluted EPS guide) Q4 FY15 28.3 4.8 32.2 20.3 16.0 -10.9 False BULL
2015-08-14 75.62 FY16E $3.855 (diluted EPS guide) Q4 FY15 28.3 6.3 32.2 18.4 15.9 -10.0 False BULL
2015-08-21 71.84 FY16E $3.855 (diluted EPS guide) Q4 FY15 36.8 9.4 32.2 28.2 22.1 -9.0 False BULL
2015-08-28 71.21 FY16E $3.855 (diluted EPS guide) Q4 FY15 37.4 10.2 32.2 28.7 23.4 -9.0 False BULL
2015-09-04 68.76 FY16E $3.855 (diluted EPS guide) Q4 FY15 42.4 9.0 32.2 32.2 27.9 -9.0 False BULL
2015-09-11 68.42 FY16E $3.855 (diluted EPS guide) Q4 FY15 45.2 14.0 32.2 31.8 28.6 -9.0 False BULL
2015-09-18 69.94 FY16E $3.855 (diluted EPS guide) Q4 FY15 40.9 8.4 32.2 31.8 26.0 -9.0 False BULL
2015-09-25 72.67 FY16E $3.855 (diluted EPS guide) Q4 FY15 35.0 1.2 32.2 25.7 21.4 -9.0 False BULL
2015-10-02 72.42 FY16E $3.855 (diluted EPS guide) Q4 FY15 34.2 0.0 32.2 27.8 21.9 -9.0 False BULL
2015-10-09 74.48 FY16E $3.855 (diluted EPS guide) Q4 FY15 30.9 0.2 32.2 21.4 18.6 -9.0 False BULL
2015-10-16 74.9 FY16E $3.855 (diluted EPS guide) Q4 FY15 31.5 1.4 32.2 19.1 18.1 -9.0 False BULL
2015-10-23 77.03 FY16E $3.855 (diluted EPS guide) Q1 FY16 20.4 -7.5 32.2 23.9 14.9 -9.0 True BULL
2015-10-30 76.38 FY16E $3.855 (diluted EPS guide) Q1 FY16 20.0 -7.9 32.2 27.6 15.9 -9.0 True BASE
2015-11-06 75.57 FY16E $3.855 (diluted EPS guide) Q1 FY16 21.0 -6.6 32.2 32.0 17.1 -9.0 True BASE
2015-11-13 73.96 FY16E $3.855 (diluted EPS guide) Q1 FY16 27.7 -4.4 32.2 37.5 19.8 -9.0 True BULL
2015-11-20 75.82 FY16E $3.855 (diluted EPS guide) Q1 FY16 23.6 -4.2 32.2 32.4 17.0 -9.0 True BULL
2015-11-27 75.7 FY16E $3.855 (diluted EPS guide) Q1 FY16 24.7 -3.9 32.2 33.4 17.3 -9.0 True BULL
2015-12-04 77.83 FY16E $3.855 (diluted EPS guide) Q1 FY16 24.4 -6.0 32.2 30.5 14.3 -9.0 True BULL
2015-12-11 77.78 FY16E $3.855 (diluted EPS guide) Q1 FY16 23.0 -13.5 32.2 31.3 14.5 -9.0 True BULL
2015-12-18 78.13 FY16E $3.855 (diluted EPS guide) Q1 FY16 24.5 -14.2 32.2 28.9 14.2 -9.0 True BULL
2015-12-24 79.79 FY16E $3.855 (diluted EPS guide) Q1 FY16 22.2 -12.4 32.2 19.8 12.0 -9.0 True BULL
2015-12-31 79.41 FY16E $3.855 (diluted EPS guide) Q1 FY16 22.5 -13.0 32.2 25.2 12.6 -9.0 True BULL
2016-01-08 75.97 FY16E $3.855 (diluted EPS guide) Q1 FY16 27.9 -19.7 32.2 32.6 17.9 -9.0 True BULL
2016-01-15 74.98 FY16E $3.855 (diluted EPS guide) Q1 FY16 26.7 -26.2 32.2 33.7 19.6 -9.0 True BULL
2016-01-22 77.36 FY16E $3.855 (diluted EPS guide) Q1 FY16 25.8 -27.5 32.2 27.6 16.0 -9.0 True BULL
2016-01-27 78.8 FY16E $3.553 (core EPS guide) Q2 FY16 18.2 -39.1 32.2 29.3 14.0 -9.0 True BULL
2016-02-05 81.2 FY16E $3.553 (core EPS guide) Q2 FY16 6.5 -38.9 32.2 30.2 10.5 -14.1 True BASE
2016-02-12 80.99 FY16E $3.553 (core EPS guide) Q2 FY16 7.1 -40.0 32.2 32.8 10.6 -15.3 True BASE
2016-02-19 81.79 FY16E $3.553 (core EPS guide) Q2 FY16 7.6 -39.5 32.2 32.4 9.4 -15.3 True BULL
2016-02-26 81.1 FY16E $3.553 (core EPS guide) Q2 FY16 7.4 -39.9 32.2 33.3 10.1 -15.3 True BASE
2016-03-04 83.49 FY16E $3.553 (core EPS guide) Q2 FY16 1.7 -37.2 32.2 28.4 6.7 -16.8 True BASE
2016-03-11 81.75 FY16E $3.553 (core EPS guide) Q2 FY16 4.9 -37.3 32.2 32.0 8.7 -16.8 True BASE
2016-03-18 83.15 FY16E $3.553 (core EPS guide) Q2 FY16 1.5 -37.2 32.2 32.1 6.6 -16.8 True BASE
2016-03-24 82.89 FY16E $3.553 (core EPS guide) Q2 FY16 -1.9 -33.5 32.2 32.7 6.6 -19.6 True BASE
2016-04-01 83.53 FY16E $3.553 (core EPS guide) Q2 FY16 1.4 -30.3 32.2 34.0 5.5 -19.6 True BASE
2016-04-08 83.2 FY16E $3.553 (core EPS guide) Q2 FY16 0.8 -30.8 32.2 36.2 5.7 -19.6 True BASE
2016-04-15 82.3 FY16E $3.553 (core EPS guide) Q2 FY16 1.0 -31.1 32.2 37.7 6.6 -19.6 True BASE
2016-04-22 80.95 FY16E $3.553 (core EPS guide) Q2 FY16 -2.1 -34.1 32.2 41.3 8.0 -21.8 True BASE
2016-04-27 79.89 FY16E $3.591 (core EPS guide) Q3 FY16 -2.0 -33.8 32.2 43.0 9.1 -23.4 True BASE
2016-05-06 82.13 FY16E $3.591 (core EPS guide) Q3 FY16 -5.1 -39.0 32.2 38.9 5.7 -24.9 True BASE
2016-05-13 81.23 FY16E $3.591 (core EPS guide) Q3 FY16 -2.9 -40.8 32.2 41.0 6.6 -24.9 True BASE
2016-05-20 80.02 FY16E $3.591 (core EPS guide) Q3 FY16 -1.4 -38.0 32.2 44.6 7.9 -24.9 True BASE
2016-05-27 81.43 FY16E $3.591 (core EPS guide) Q3 FY16 -2.0 -35.9 32.2 41.3 5.7 -24.9 True BASE
2016-06-03 82.47 FY16E $3.591 (core EPS guide) Q3 FY16 -4.3 -38.9 32.2 36.0 4.1 -24.9 True BASE
2016-06-10 83.2 FY16E $3.591 (core EPS guide) Q3 FY16 -0.6 -37.5 32.2 40.8 2.9 -24.9 True BASE
2016-06-17 83.13 FY16E $3.591 (core EPS guide) Q3 FY16 -0.3 -39.1 32.2 43.6 2.7 -24.9 True BASE
2016-06-24 82.26 FY16E $3.591 (core EPS guide) Q3 FY16 0.8 -39.1 32.2 46.7 3.4 -24.9 True BASE
2016-07-01 84.78 FY16E $3.591 (core EPS guide) Q3 FY16 -1.5 -35.2 32.2 40.2 0.1 -24.9 True BASE
2016-07-08 85.77 FY16E $3.591 (core EPS guide) Q3 FY16 -1.1 -35.1 32.2 42.7 -1.2 -24.9 True BASE
2016-07-15 86.01 FY16E $3.591 (core EPS guide) Q3 FY16 -1.4 -35.4 32.2 44.0 -1.7 -24.9 True BASE
2016-07-22 85.72 FY16E $3.591 (core EPS guide) Q3 FY16 -1.8 -34.9 32.2 44.4 -1.5 -24.9 True BASE
2016-07-29 85.59 FY16E $3.591 (core EPS guide) Q3 FY16 0.6 -33.4 32.2 45.4 -1.6 -24.9 True BASE
2016-08-03 85.97 FY17E $5.535 (diluted EPS guide) Q4 FY16 2.2 -33.4 32.2 45.3 -2.3 -24.9 False BEAR
2016-08-12 87.04 FY17E $5.535 (diluted EPS guide) Q4 FY16 -0.1 -34.1 32.2 43.0 -3.7 -24.9 False BEAR
2016-08-19 87.31 FY17E $5.535 (diluted EPS guide) Q4 FY16 2.2 -32.6 32.2 47.4 -4.2 -24.9 False BEAR
2016-08-26 87.58 FY17E $5.535 (diluted EPS guide) Q4 FY16 1.5 -35.2 32.2 45.9 -4.7 -24.9 False BEAR
2016-09-02 88.2 FY17E $5.535 (diluted EPS guide) Q4 FY16 0.3 -37.0 32.2 45.9 -5.6 -24.9 False BEAR
2016-09-09 86.24 FY17E $5.535 (diluted EPS guide) Q4 FY16 1.4 -37.9 32.2 51.5 -3.6 -24.9 False BEAR
2016-09-16 88.05 FY17E $5.535 (diluted EPS guide) Q4 FY16 1.2 -39.1 32.2 45.6 -5.9 -24.9 False BEAR
2016-09-23 87.76 FY17E $5.535 (diluted EPS guide) Q4 FY16 4.1 -35.6 32.2 50.0 -5.7 -24.9 False BEAR
2016-09-30 89.75 FY17E $5.535 (diluted EPS guide) Q4 FY16 -1.1 -40.0 32.2 48.0 -8.0 -24.9 False BEAR
2016-10-07 90.0 FY17E $5.535 (diluted EPS guide) Q4 FY16 -2.6 -41.0 32.2 45.9 -8.5 -24.9 False BEAR
2016-10-14 88.43 FY17E $5.535 (diluted EPS guide) Q4 FY16 -4.3 -38.4 32.2 45.3 -7.1 -24.9 False BEAR
2016-10-21 84.33 FY17E $5.535 (diluted EPS guide) Q4 FY16 10.1 -23.5 32.2 51.3 -2.8 -24.9 False BEAR
2016-10-26 87.4 FY17E $5.443 (diluted EPS guide) Q1 FY17 6.9 -21.8 32.2 50.8 -6.2 -24.9 False BEAR
2016-11-04 85.08 FY17E $5.443 (diluted EPS guide) Q1 FY17 12.1 -23.0 32.2 50.0 -3.6 -24.9 False BEAR
2016-11-11 83.58 FY17E $5.443 (diluted EPS guide) Q1 FY17 17.2 -15.6 32.2 53.0 -1.8 -24.9 False BEAR
2016-11-18 82.0 FY17E $5.443 (diluted EPS guide) Q1 FY17 21.2 -8.5 32.2 59.1 0.2 -24.9 False BEAR
2016-11-25 83.46 FY17E $5.443 (diluted EPS guide) Q1 FY17 16.4 -6.9 32.2 54.6 -1.4 -24.9 False BEAR
2016-12-02 82.4 FY17E $5.443 (diluted EPS guide) Q1 FY17 21.5 -8.5 32.2 59.3 -0.1 -24.9 False BEAR
2016-12-09 84.37 FY17E $5.443 (diluted EPS guide) Q1 FY17 16.2 -4.5 32.2 58.1 -2.4 -24.9 False BEAR
2016-12-16 84.68 FY17E $5.443 (diluted EPS guide) Q1 FY17 20.7 1.2 32.2 58.4 -2.7 -24.9 True BASE
2016-12-23 84.96 FY17E $5.443 (diluted EPS guide) Q1 FY17 13.6 2.6 32.2 57.1 -3.0 -24.9 True BEAR
2016-12-30 84.08 FY17E $5.443 (diluted EPS guide) Q1 FY17 15.1 -0.2 32.2 58.2 -2.0 -24.9 False BEAR
2017-01-06 85.03 FY17E $5.443 (diluted EPS guide) Q1 FY17 15.3 -0.1 32.2 54.4 -3.1 -24.9 False BEAR
2017-01-13 84.01 FY17E $5.443 (diluted EPS guide) Q1 FY17 15.9 -2.5 32.2 58.8 -1.9 -24.9 False BEAR
2017-01-20 87.45 FY17E $5.498 (diluted EPS guide) Q2 FY17 11.0 -10.9 32.2 53.5 -5.7 -24.9 False BEAR
2017-01-27 86.72 FY17E $5.498 (diluted EPS guide) Q2 FY17 14.4 -6.0 32.2 54.9 -4.9 -24.9 False BEAR
2017-02-03 87.41 FY17E $5.498 (diluted EPS guide) Q2 FY17 17.9 -4.1 32.2 53.0 -5.4 -24.9 False BASE
2017-02-10 87.97 FY17E $5.498 (diluted EPS guide) Q2 FY17 17.5 -3.6 32.2 53.2 -5.6 -24.9 False BASE
2017-02-17 91.09 FY17E $5.498 (diluted EPS guide) Q2 FY17 14.3 -7.9 32.2 47.9 -8.5 -24.9 False BASE
2017-02-24 91.05 FY17E $5.498 (diluted EPS guide) Q2 FY17 16.3 -5.8 32.2 44.9 -8.1 -24.9 False BASE
2017-03-03 90.5 FY17E $5.498 (diluted EPS guide) Q2 FY17 15.0 -6.8 32.2 40.1 -7.1 -24.9 False BASE
2017-03-10 91.07 FY17E $5.498 (diluted EPS guide) Q2 FY17 14.2 -5.4 32.2 41.8 -7.3 -24.9 False BASE
2017-03-17 91.0 FY17E $5.498 (diluted EPS guide) Q2 FY17 18.8 -4.2 32.2 39.4 -6.8 -24.9 False BASE
2017-03-24 90.57 FY17E $5.498 (diluted EPS guide) Q2 FY17 18.5 -5.3 32.2 23.5 -5.8 -24.9 False BASE
2017-03-31 89.85 FY17E $5.498 (diluted EPS guide) Q2 FY17 22.1 -2.0 32.2 37.6 -4.5 -24.9 False BASE
2017-04-07 89.23 FY17E $5.498 (diluted EPS guide) Q2 FY17 22.5 -4.5 32.2 36.0 -3.3 -24.9 False BASE
2017-04-13 90.03 FY17E $5.498 (diluted EPS guide) Q2 FY17 22.9 -6.2 32.2 38.4 -3.5 -24.9 False BASE
2017-04-21 88.62 FY17E $5.498 (diluted EPS guide) Q2 FY17 26.1 -1.9 32.2 44.0 -1.4 -24.9 False BASE
2017-04-27 87.69 FY17E $5.498 (diluted EPS guide) Q3 FY17 27.2 -0.0 32.2 43.9 0.3 -24.9 False BASE
2017-05-05 86.5 FY17E $5.498 (diluted EPS guide) Q3 FY17 29.2 2.3 32.2 44.2 2.5 -24.9 True BASE
2017-05-12 86.19 FY17E $5.498 (diluted EPS guide) Q3 FY17 29.6 4.8 32.2 43.0 3.6 -24.9 True BASE
2017-05-19 86.24 FY17E $5.498 (diluted EPS guide) Q3 FY17 31.2 7.0 32.2 40.5 4.3 -24.9 True BASE
2017-05-26 87.25 FY17E $5.498 (diluted EPS guide) Q3 FY17 28.8 7.6 32.2 38.4 3.9 -24.9 True BASE
2017-06-02 88.59 FY17E $5.498 (diluted EPS guide) Q3 FY17 22.6 5.7 32.2 43.1 2.9 -24.9 True BASE
2017-06-09 88.16 FY17E $5.498 (diluted EPS guide) Q3 FY17 29.8 7.5 32.2 44.1 4.1 -24.9 True BASE
2017-06-16 89.66 FY17E $5.498 (diluted EPS guide) Q3 FY17 30.4 7.5 32.2 41.5 3.1 -24.9 True BASE
2017-06-23 89.42 FY17E $5.498 (diluted EPS guide) Q3 FY17 30.7 5.5 32.2 41.4 4.1 -24.9 True BASE
2017-06-30 87.15 FY17E $5.498 (diluted EPS guide) Q3 FY17 32.3 6.9 32.2 47.2 7.6 -24.9 True BASE
2017-07-07 87.65 FY17E $5.498 (diluted EPS guide) Q3 FY17 35.6 8.0 32.2 49.4 7.6 -24.9 True BASE
2017-07-14 87.1 FY17E $5.498 (diluted EPS guide) Q3 FY17 38.5 11.9 32.2 53.6 9.1 -24.9 True BASE
2017-07-21 88.61 FY17E $5.498 (diluted EPS guide) Q3 FY17 36.3 11.7 32.2 50.2 8.0 -24.9 True BASE
2017-07-28 90.21 FY18E $4.155 (core EPS guide) Q4 FY17 33.5 7.0 32.2 51.5 6.9 -24.9 False XBULL
2017-08-04 90.67 FY18E $4.155 (core EPS guide) Q4 FY17 34.8 12.3 32.2 57.3 7.1 -24.9 False XBULL
2017-08-11 91.34 FY18E $4.155 (core EPS guide) Q4 FY17 34.1 10.4 32.2 55.5 7.1 -24.9 False XBULL
2017-08-18 92.47 FY18E $4.155 (core EPS guide) Q4 FY17 35.1 11.8 32.2 57.2 6.5 -24.9 False XBULL
2017-08-25 92.51 FY18E $4.155 (core EPS guide) Q4 FY17 33.0 12.3 32.2 59.8 7.2 -24.9 False XBULL
2017-09-01 92.53 FY18E $4.155 (core EPS guide) Q4 FY17 36.1 14.0 32.2 58.9 8.0 -24.9 False XBULL
2017-09-08 92.84 FY18E $4.155 (core EPS guide) Q4 FY17 38.5 13.5 32.2 55.9 8.3 -24.9 False XBULL
2017-09-15 93.27 FY18E $4.155 (core EPS guide) Q4 FY17 37.1 12.6 32.2 58.1 8.7 -24.9 False XBULL
2017-09-22 92.24 FY18E $4.155 (core EPS guide) Q4 FY17 38.7 15.0 32.2 59.1 10.7 -23.8 False XBULL
2017-09-29 90.98 FY18E $4.155 (core EPS guide) Q4 FY17 43.2 21.5 32.2 60.6 13.1 -23.8 False XBULL
2017-10-06 92.33 FY18E $4.155 (core EPS guide) Q4 FY17 40.5 20.7 32.2 60.8 12.3 -23.8 False XBULL
2017-10-13 93.04 FY18E $4.155 (core EPS guide) Q4 FY17 36.3 16.0 32.2 64.5 12.3 -23.8 False XBULL
2017-10-20 88.25 FY18E $4.155 (core EPS guide) Q1 FY18 39.7 19.7 32.2 70.7 19.2 -23.3 False XBULL
2017-10-27 87.04 FY18E $4.155 (core EPS guide) Q1 FY18 48.3 27.2 32.2 73.8 21.7 -23.3 False XBULL
2017-11-03 86.58 FY18E $4.155 (core EPS guide) Q1 FY18 49.8 27.2 32.2 73.4 23.1 -23.3 False XBULL
2017-11-10 88.16 FY18E $4.155 (core EPS guide) Q1 FY18 42.4 18.6 32.2 69.2 21.6 -23.3 False XBULL
2017-11-17 88.43 FY18E $4.155 (core EPS guide) Q1 FY18 42.9 17.9 32.2 70.5 21.8 -23.3 False XBULL
2017-11-24 88.45 FY18E $4.155 (core EPS guide) Q1 FY18 42.6 19.1 32.2 66.4 22.4 -23.3 False XBULL
2017-12-01 90.36 FY18E $4.155 (core EPS guide) Q1 FY18 41.5 18.7 32.2 64.1 20.3 -23.3 False XBULL
2017-12-08 90.37 FY18E $4.155 (core EPS guide) Q1 FY18 43.8 21.3 32.2 62.6 20.9 -23.3 False XBULL
2017-12-15 91.89 FY18E $4.155 (core EPS guide) Q1 FY18 42.9 20.4 32.2 58.4 19.6 -23.3 False XBULL
2017-12-22 92.13 FY18E $4.155 (core EPS guide) Q1 FY18 42.4 18.5 32.2 57.9 20.0 -23.3 False XBULL
2017-12-29 91.88 FY18E $4.155 (core EPS guide) Q1 FY18 43.5 18.5 32.2 60.4 20.9 -22.8 False XBULL
no 2-year horizon yet: 0 [] []

# PG 2018-2021: HINDSIGHT (outcomes are labels, never inputs)

Written after the 2018-2021 build, its validation, README section ("PG 2018-2021"), controls, firewall and scans were committed and
pushed (commits up to 3da207f5), in the session that built the batch, without opening the 2008-2017 outcomes or findings. Nothing here may
feed a fact sheet, a builder or a rule; a pattern below is a hypothesis for the owner, never a method change. Returns are total returns
(dividends in) from each date's close, the 15%/yr hurdle over two years 32.2%; SPY is the benchmark. Tables from
`retro/generators/pg/findings_tables.py 2018,2019,2020,2021`.

**Summary.** Every one of the 209 dates is RICH (AVOID 170, WATCHLIST 18, ACCUMULATE 14, BUY 7). The RICH call held on 64 of 209 dates
(2018 0 of 52, 2019 30 of 52, 2020 30 of 53, 2021 4 of 52). The stock cleared the 15%/yr two-year hurdle from 91 dates (all 52 of 2018, 22
of 2019, 17 of 2020, none of 2021) and beat SPY over two years from 109 (2018 52, 2019 3, 2020 6, 2021 48 through the 2022 market fall).
The two-year price landed at or above the BULL scenario on 188 dates (XBULL 133, BULL 55, BASE 21, none at BEAR). Profile drift: DURABLE
risk 2 then, DURABLE risk 1 in today's profile.

- **2018 (52 dates): the call failed on every date.** Median two-year returns +55% to +68% by tier, every date over the hurdle and ahead of
  SPY, the m12-24 average price 24-61% above the entry. The current-FY P/E was 17.3-22.0x on the converted core guides, under or near the
  ten-year median (20.8-20.9x), yet each date was RICH because the price sat 1-25% above the EPP floor (the median of the calendar-year P/E
  lows); the stock re-rated to 25-27x as organic sales moved from +1% (fiscal 2018) to +4-7% (fiscal 2019-2020). The legacy tiers ranked
  the dates the right way round (BUY +67.7%, ACCUMULATE +65.8%, WATCHLIST +64.2%, AVOID +55.5% median), the class did not.
- **2019 (52 dates):** RICH at 20.5-25.9x; median +30.9%, 22 dates over the hurdle (21 of them before the Q4 FY19 print), 3 ahead of
  SPY; the call held on 30, 29 of them from the Q3 FY19 print on.
- **2020 (53 dates):** median +22.5%, 17 over the hurdle (to July 2020; the COVID trough of 2020-03-20, WATCHLIST, returned +53.1%), 6 ahead
  of SPY; the call held on 30, among them all 12 dates after the Q4 FY20 print and 6 of the 11 after the Q1 FY21 print (two-year returns
  -8.6% to +15.9%).
- **2021 (52 dates):** median +13.9%, none over the hurdle, 48 ahead of SPY (the 2022 market fall), the call held on 4 (within-two-year
  drawdowns of 25%, the m12-24 average price +1% to +13%).

Hypotheses for the owner (hindsight, not rules):
- The EPP floor (the median of the calendar-year P/E lows over the window) sat at 17-18x through 2018-2019 while the window's median was
  21x: a quality compounder trading under its own median multiple was still RICH whenever its price cleared that floor, and in 2018 that
  call met two-year returns of +36% to +90%.
- The core EPS guides were met or beaten every year (FY19 $4.52 against $4.35-4.56, FY20 $5.12 against $4.88-5.02, FY21 $5.66 against
  $5.53-5.63, from the facts), so the misses of 2018-2019 came from the multiple, not the earnings inputs.
- None of the encoding calls of the batch moves a class (sens_pg_1821.py); only the frozen signals at XBULL (41 classes, 2018-02-02 to
  2020-03-20) and a five-year window (8, all in early 2018) would have turned some of the 2018 dates away from RICH.

Tables (two-year horizons; "Call held" counts dates whose class was confirmed by the two-year outcome):
## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 14 | +55.5% | +40.7% to +61.0% | 14 | 14 | +35.4% | 0 |
| class RICH, legacy tier WATCHLIST (2018-02-09 to 2018-10-26) | 17 | +64.2% | +44.8% to +73.4% | 17 | 17 | +45.6% | 0 |
| class RICH, legacy tier ACCUMULATE (2018-03-23 to 2018-10-12) | 14 | +65.8% | +36.4% to +90.3% | 14 | 14 | +52.2% | 0 |
| class RICH, legacy tier BUY (2018-04-20 to 2018-06-01) | 7 | +67.7% | +59.5% to +70.4% | 7 | 7 | +61.1% | 0 |
| FY18E $4.155 (core EPS guide) (2018-01-05 to 2018-01-19) | 3 | +44.4% | +40.7% to +44.8% | 3 | 3 | +24.0% | 0 |
| FY18E $4.175 (core EPS guide) (2018-01-24 to 2018-04-13) | 12 | +55.4% | +36.4% to +65.1% | 12 | 12 | +45.9% | 0 |
| FY18E $4.194 (core EPS guide) (2018-04-20 to 2018-07-27) | 15 | +64.2% | +58.3% to +70.4% | 15 | 15 | +54.0% | 0 |
| FY19E $4.452 (core EPS guide) (2018-08-01 to 2018-12-28) | 22 | +68.6% | +46.9% to +90.3% | 22 | 22 | +42.9% | 0 |
| latest print Q1 FY18 (2018-01-05 to 2018-01-19) | 3 | +44.4% | +40.7% to +44.8% | 3 | 3 | +24.0% | 0 |
| latest print Q2 FY18 (2018-01-24 to 2018-04-13) | 12 | +55.4% | +36.4% to +65.1% | 12 | 12 | +45.9% | 0 |
| latest print Q3 FY18 (2018-04-20 to 2018-07-27) | 15 | +64.2% | +58.3% to +70.4% | 15 | 15 | +54.0% | 0 |
| latest print Q4 FY18 (2018-08-01 to 2018-10-12) | 11 | +73.0% | +66.3% to +90.3% | 11 | 11 | +47.6% | 0 |
| latest print Q1 FY19 (2018-10-19 to 2018-12-28) | 11 | +58.2% | +46.9% to +68.6% | 11 | 11 | +37.7% | 0 |
3y (52 dates with one): 52 of 52 cleared, 42 beat SPY; range +55.7% to +99.2%
1y range 3.5 56.9 excess 2y 0.3 60.6
drawdown -23.2 -11.6

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +30.9% | +17.1% to +56.8% | 22 | 3 | +20.4% | 30 |
| FY19E $4.452 (core EPS guide) (2019-01-04 to 2019-07-26) | 30 | +35.2% | +24.7% to +56.8% | 21 | 3 | +25.6% | 9 |
| FY20E $4.814 (core EPS guide) (2019-07-31 to 2019-10-18) | 12 | +24.5% | +17.1% to +28.5% | 0 | 0 | +13.5% | 12 |
| FY20E $4.859 (core EPS guide) (2019-10-23 to 2019-12-27) | 10 | +27.8% | +19.8% to +33.6% | 1 | 0 | +11.3% | 9 |
| latest print Q1 FY19 (2019-01-04 to 2019-01-18) | 3 | +55.6% | +53.3% to +56.8% | 3 | 3 | +39.2% | 0 |
| latest print Q2 FY19 (2019-01-24 to 2019-04-18) | 13 | +35.8% | +31.5% to +44.4% | 12 | 0 | +28.0% | 1 |
| latest print Q3 FY19 (2019-04-24 to 2019-07-26) | 14 | +31.2% | +24.7% to +37.1% | 6 | 0 | +22.8% | 8 |
| latest print Q4 FY19 (2019-07-31 to 2019-10-18) | 12 | +24.5% | +17.1% to +28.5% | 0 | 0 | +13.5% | 12 |
| latest print Q1 FY20 (2019-10-23 to 2019-12-27) | 10 | +27.8% | +19.8% to +33.6% | 1 | 0 | +11.3% | 9 |
3y (52 dates with one): 21 of 52 cleared, 18 beat SPY; range +10.8% to +87.0%
1y range 3.7 40.7 excess 2y -35.1 8.0
drawdown -23.2 -23.2

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 52 | +22.5% | -8.6% to +45.4% | 16 | 6 | +12.8% | 30 |
| class RICH, legacy tier WATCHLIST (2020-03-20 to 2020-03-20) | 1 | +53.1% | +53.1% to +53.1% | 1 | 0 | +41.4% | 0 |
| FY20E $4.859 (core EPS guide) (2020-01-03 to 2020-01-17) | 3 | +34.7% | +31.6% to +38.2% | 2 | 0 | +12.7% | 1 |
| FY20E $4.949 (core EPS guide) (2020-01-24 to 2020-07-24) | 27 | +32.5% | +17.0% to +53.1% | 15 | 1 | +25.7% | 11 |
| FY21E $5.376 (core EPS guide) (2020-07-31 to 2020-10-16) | 12 | +6.3% | -8.6% to +14.0% | 0 | 0 | +8.6% | 12 |
| FY21E $5.453 (core EPS guide) (2020-10-21 to 2020-12-31) | 11 | +10.9% | -4.8% to +15.9% | 0 | 5 | +6.1% | 6 |
| latest print Q1 FY20 (2020-01-03 to 2020-01-17) | 3 | +34.7% | +31.6% to +38.2% | 2 | 0 | +12.7% | 1 |
| latest print Q2 FY20 (2020-01-24 to 2020-04-09) | 12 | +34.2% | +29.5% to +53.1% | 9 | 0 | +26.5% | 3 |
| latest print Q3 FY20 (2020-04-17 to 2020-07-24) | 15 | +31.1% | +17.0% to +43.2% | 6 | 1 | +25.7% | 8 |
| latest print Q4 FY20 (2020-07-31 to 2020-10-16) | 12 | +6.3% | -8.6% to +14.0% | 0 | 0 | +8.6% | 12 |
| latest print Q1 FY21 (2020-10-21 to 2020-12-31) | 11 | +10.9% | -4.8% to +15.9% | 0 | 5 | +6.1% | 6 |
3y (53 dates with one): 0 of 53 cleared, 3 beat SPY; range +7.7% to +51.7%
1y range 0.2 28.1 excess 2y -46.5 8.9
drawdown -24.6 -15.5

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | +13.9% | -5.9% to +22.6% | 0 | 48 | +4.6% | 4 |
| FY21E $5.453 (core EPS guide) (2021-01-08 to 2021-01-15) | 2 | +17.1% | +16.0% to +17.1% | 0 | 2 | +8.9% | 0 |
| FY21E $5.581 (core EPS guide) (2021-01-21 to 2021-07-23) | 27 | +15.6% | +11.9% to +22.6% | 0 | 27 | +6.4% | 0 |
| FY22E $5.915 (core EPS guide) (2021-07-30 to 2021-12-31) | 23 | +8.3% | -5.9% to +15.1% | 0 | 19 | +1.4% | 4 |
| latest print Q1 FY21 (2021-01-08 to 2021-01-15) | 2 | +17.1% | +16.0% to +17.1% | 0 | 2 | +8.9% | 0 |
| latest print Q2 FY21 (2021-01-21 to 2021-04-16) | 13 | +15.6% | +12.6% to +18.5% | 0 | 13 | +12.6% | 0 |
| latest print Q3 FY21 (2021-04-21 to 2021-07-23) | 14 | +16.2% | +11.9% to +22.6% | 0 | 14 | +5.9% | 0 |
| latest print Q4 FY21 (2021-07-30 to 2021-10-15) | 12 | +11.4% | +5.2% to +15.1% | 0 | 12 | +1.9% | 0 |
| latest print Q1 FY22 (2021-10-20 to 2021-12-31) | 11 | +7.6% | -5.9% to +10.7% | 0 | 7 | +1.0% | 4 |
3y (52 dates with one): 0 of 52 cleared, 9 beat SPY; range +9.1% to +38.5%
1y range -10.9 30.9 excess 2y -8.8 20.1
drawdown -24.6 -24.6

# PG 2022-2026: HINDSIGHT (outcomes are labels, never inputs)

Written after the 2022-2026 build, its validation, README section ("PG 2022-2026"), controls, firewall and scans were committed and
pushed (commits up to 372dc6b0), in the session that built the batch, without opening the 2008-2021 outcomes or findings. Nothing here may
feed a fact sheet, a builder or a rule; a pattern below is a hypothesis for the owner, never a method change. Returns are total returns
(dividends in) from each date's close, the 15%/yr hurdle over two years 32.2%; SPY is the benchmark. Tables from
`retro/generators/pg/findings_tables.py 2022,2023,2024,2025,2026`. Only the 152 dates to 2024-11-29 have a two-year horizon; the 104 from
2024-12-06 to 2026-11-27 have none yet (their tables are empty).

**Summary.** Every one of the 256 dates is RICH (AVOID 108, WATCHLIST 51, ACCUMULATE 27, BUY 70). Of the 152 dates with a two-year
outcome, the RICH call held on 144 (2022 45 of 52, 2023 51 of 52, 2024 48 of 48). The stock cleared the 15%/yr two-year hurdle from 8
dates (7 of 2022, around the September-October 2022 low, 1 of 2023, 2023-03-10) and beat SPY over two years from none: its two-year
excess return over SPY runs -6 to -62 points. The two-year price landed at BEAR on 18 dates, BASE 58, BULL 60, XBULL 16. Profile drift:
DURABLE risk 2 then, DURABLE risk 1 in today's profile.

- **2022 (52 dates):** median two-year returns +16.5% (AVOID, 42 dates) to +43.2% (BUY, 4 dates of 2022-09-30 to 2022-10-20); the 7 dates
  over the hurdle are those of the June and September-October 2022 lows; none ahead of SPY.
- **2023 (52 dates):** median +7% to +13% by tier, 1 date over the hurdle (2023-03-10, +34.2%), none ahead of SPY.
- **2024 (48 dates):** median -5.6% (AVOID) to +0.8%, every call held, none ahead of SPY.

Hypotheses for the owner (hindsight, not rules):
- The price sat 2-47% above the EPP floor (19-20x) on every date while the current-FY P/E (20.3-27.9x) was at or under the window's median
  on many of them; in 2022-2024 that RICH call met flat to moderate absolute returns and a large shortfall against SPY, the opposite of 2018.
- The legacy tiers ranked 2022 the right way round (BUY +43.2%, WATCHLIST +30.9%, AVOID +16.5% median), the classes could not, as all
  were RICH.
- The guided core EPS was met each year (FY22 $5.81 against the $5.83 point, FY23 $5.90 against $5.81-6.04, FY24 $6.59 against the last
  $6.49-6.55, FY25 $6.83 against $6.72-6.82, FY26 $6.89 against $6.83-7.10, from the facts), so the outcomes came from the multiple, not
  the earnings inputs.
- No encoding call of the batch moves more than 1 class (sens_pg_2226.py); only the frozen signals at XBULL (148 classes) and a five-year
  window (17, all from December 2025, no outcome yet) would have turned dates away from RICH.

Tables (two-year horizons; "Call held" counts dates whose class was confirmed by the two-year outcome):

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 42 | +16.5% | -4.9% to +31.2% | 0 | 0 | +5.5% | 42 |
| class RICH, legacy tier ACCUMULATE (2022-06-17 to 2022-06-17) | 1 | +32.2% | +32.2% to +32.2% | 1 | 0 | +16.9% | 0 |
| class RICH, legacy tier WATCHLIST (2022-09-02 to 2022-11-04) | 5 | +30.9% | +28.5% to +33.8% | 2 | 0 | +17.4% | 3 |
| class RICH, legacy tier BUY (2022-09-30 to 2022-10-20) | 4 | +43.2% | +40.6% to +44.0% | 4 | 0 | +28.4% | 0 |
| FY22E $5.915 (core EPS guide) (2022-01-07 to 2022-04-14) | 15 | +3.1% | -4.9% to +18.0% | 0 | 0 | -4.9% | 15 |
| FY22E $5.83 (core EPS guide) (2022-04-21 to 2022-07-22) | 14 | +18.6% | +1.9% to +32.2% | 1 | 0 | +7.2% | 13 |
| FY23E $5.926 (diluted EPS guide) (2022-07-29 to 2022-12-30) | 23 | +26.2% | +15.2% to +44.0% | 6 | 0 | +13.1% | 17 |
| latest print Q1 FY22 (2022-01-07 to 2022-01-14) | 2 | -1.2% | -4.9% to -1.2% | 0 | 0 | -7.0% | 2 |
| latest print Q2 FY22 (2022-01-20 to 2022-04-14) | 13 | +5.5% | -4.3% to +18.0% | 0 | 0 | -4.3% | 13 |
| latest print Q3 FY22 (2022-04-21 to 2022-07-22) | 14 | +18.6% | +1.9% to +32.2% | 1 | 0 | +7.2% | 13 |
| latest print Q4 FY22 (2022-07-29 to 2022-10-14) | 12 | +31.2% | +17.6% to +44.0% | 5 | 0 | +14.8% | 7 |
| latest print Q1 FY23 (2022-10-20 to 2022-12-30) | 11 | +24.4% | +15.2% to +40.9% | 1 | 0 | +11.0% | 10 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +0.4% to +32.2%
1y range -10.2 19.5 excess 2y -43.7 -6.0
drawdown -24.6 -11.3

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-09-01) | 26 | +12.7% | +2.3% to +24.2% | 0 | 0 | +10.5% | 26 |
| class RICH, legacy tier WATCHLIST (2023-01-27 to 2023-12-01) | 16 | +7.4% | +1.5% to +30.1% | 0 | 0 | +8.7% | 16 |
| class RICH, legacy tier ACCUMULATE (2023-03-10 to 2023-12-29) | 10 | +7.5% | +0.9% to +34.2% | 1 | 0 | +10.8% | 9 |
| FY23E $5.926 (diluted EPS guide) (2023-01-06 to 2023-07-21) | 29 | +16.3% | +6.6% to +34.2% | 1 | 0 | +12.8% | 28 |
| FY24E $6.342 (diluted EPS guide) (2023-07-28 to 2023-12-29) | 23 | +6.3% | +0.9% to +10.8% | 0 | 0 | +8.2% | 23 |
| latest print Q1 FY23 (2023-01-06 to 2023-01-13) | 2 | +10.4% | +9.3% to +10.4% | 0 | 0 | +9.8% | 2 |
| latest print Q2 FY23 (2023-01-20 to 2023-04-14) | 13 | +23.8% | +12.7% to +34.2% | 1 | 0 | +17.2% | 12 |
| latest print Q3 FY23 (2023-04-21 to 2023-07-21) | 14 | +12.7% | +6.6% to +19.9% | 0 | 0 | +11.6% | 14 |
| latest print Q4 FY23 (2023-07-28 to 2023-10-13) | 12 | +7.3% | +2.3% to +10.8% | 0 | 0 | +8.2% | 12 |
| latest print Q1 FY24 (2023-10-19 to 2023-12-29) | 11 | +3.8% | +0.9% to +8.6% | 0 | 0 | +8.2% | 11 |
3y (48 dates with one): 0 of 52 cleared, 0 beat SPY; range -1.7% to +27.3%
1y range -1.8 22.5 excess 2y -61.7 -14.2
drawdown -23.0 -11.3

## 2024 (48 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2024-01-05 to 2024-07-31) | 3 | +0.7% | -5.2% to +2.8% | 0 | 0 | +6.8% | 3 |
| class RICH, legacy tier WATCHLIST (2024-01-12 to 2024-11-15) | 10 | +0.8% | -9.5% to +5.2% | 0 | 0 | -11.2% | 10 |
| class RICH, legacy tier AVOID (2024-02-02 to 2024-11-29) | 35 | -5.6% | -11.8% to +10.5% | 0 | 0 | -9.2% | 35 |
| FY24E $6.342 (diluted EPS guide) (2024-01-05 to 2024-01-19) | 3 | +0.7% | +0.7% to +2.8% | 0 | 0 | +6.8% | 3 |
| FY24E $6.402 (core EPS guide) (2024-01-24 to 2024-04-12) | 12 | +2.1% | -7.0% to +10.5% | 0 | 0 | -1.2% | 12 |
| FY24E $6.52 (core EPS guide) (2024-04-19 to 2024-07-26) | 15 | -6.3% | -10.6% to -2.5% | 0 | 0 | -9.2% | 15 |
| FY25E $6.985 (core EPS guide) (2024-07-31 to 2024-11-29) | 18 | -6.7% | -11.8% to +5.2% | 0 | 0 | -12.6% | 18 |
| latest print Q1 FY24 (2024-01-05 to 2024-01-19) | 3 | +0.7% | +0.7% to +2.8% | 0 | 0 | +6.8% | 3 |
| latest print Q2 FY24 (2024-01-24 to 2024-04-12) | 12 | +2.1% | -7.0% to +10.5% | 0 | 0 | -1.2% | 12 |
| latest print Q3 FY24 (2024-04-19 to 2024-07-26) | 15 | -6.3% | -10.6% to -2.5% | 0 | 0 | -9.2% | 15 |
| latest print Q4 FY24 (2024-07-31 to 2024-10-11) | 11 | -9.6% | -11.8% to -5.2% | 0 | 0 | -13.4% | 11 |
| latest print Q1 FY25 (2024-10-18 to 2024-11-29) | 7 | +1.2% | -2.6% to +5.2% | 0 | 0 | -12.2% | 7 |
3y: none yet
1y range -15.0 14.7 excess 2y -57.4 -17.4
drawdown -23.2 -23.0

## 2025 (0 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|

## 2026 (0 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
