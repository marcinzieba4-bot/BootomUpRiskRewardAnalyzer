# MA 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "MA"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/MA.json`, `retro/build_ma.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/ma/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`: CHEAP should clear the hurdle or beat SPY, RICH should not).

## What happened, in one paragraph

The stock (as traded) went from $201.19 (2008-01-04) to its high of $320.00 (2008-06-02), down to $119.18 (2009-01-20) and back to
$255.98 by the end of 2009. The 45 CHEAP dates (2008-02-29, 2008-03-07, and every date from 2008-09-26 to 2009-07-17, at 17-21x the
last full year's company EPS) returned +18.7% to +97.1% over two years; 42 cleared the 15%/yr hurdle, 31 beat SPY, and the call held on
all 45. The 49 FAIR dates split by year: the 2008 ones (33, mostly the run-up of March-September 2008 at 25-37x FY07's $7.58) returned
-33.1% to +51.1% (median about -10%), the 2009 ones (16, July-November) +45% to +70%. The 11 RICH dates held their call once (2008-05-30,
-34.2%): the January 2008 RICH dates returned +28% and +31%, and the eight of November-December 2009 +43% to +58%, all beating SPY.
Over three years 68 of 105 dates cleared the hurdle and 97 beat SPY. Scenario landings: BASE 91, BULL 14.

## Observations (hypotheses)

1. **CHEAP at a mid-cycle multiple of the company's own earnings worked.** Every CHEAP date priced the stock at 17-21x the last full
   year's EPS excluding the litigation settlements (FY07's $7.58, then FY08's $9.45), the 29th-53rd percentile of its short listed
   history, while the prints still grew (Q3 2008 +23.6%, Q4 2008 +14.2%) and only Q1 2009 shrank (-2.2%). The call held on all 45. That
   the anchor was the company's figure, not GAAP's $(1.95) for 2008, mattered: the GAAP reading moves 35 classes (2008-01-18 to
   2009-11-04), most of them FAIR to CHEAP in 2008; whether the company's exclusion of recurring litigation settlements is the better
   anchor for a payments network is a hypothesis to test on V and AXP, not a rule.
2. **RICH was mostly a stale-denominator artefact.** On the four January 2008 dates FY2007 had ended but its Q4 print was pending, so the
   rollover rule priced the stock on FY06's $3.37 (52-60x) for a year the company would report at $7.58 a month later; two of the four
   came out RICH and both beat SPY by 45 points. In November-December 2009 the eight RICH dates (25-27x FY08's $9.45, the 82nd-88th
   percentile of a three-year window that began at the 2006 IPO) also rose 43-58%. A short window (1.6-3.6 years) of a stock that
   re-rated from 13x to 60x after its listing gives percentiles that move fast; untested elsewhere.
3. **FAIR in mid-2008 was the costly call.** The dates of April-September 2008 (25-37x, the 79th-100th percentile, one RICH) lost 5-34%
   over two years from the June 2008 high; the model's ACCUMULATE and BUY tiers on them came from a BASE of +23-29%/yr (the prints'
   revenue growth) that the 2009 prints did not sustain. The revenue signal was at XBULL on all of them; it gave no warning before Q1 2009.
4. **The signals at BEAR would have moved 82 classes**, almost all toward RICH: with a three-year history the multiple and BASE carry the
   class, and the frozen thresholds (revenue's BEAR band at 8%, above the 2009 prints) scored 2009 revenue at BEAR without changing it.
5. **The longer-term objectives as a guide** (12-15% revenue growth from the May 2008 meeting) would have made 15 FAIR dates of
   July-November 2009 CHEAP and 8 RICH dates FAIR; those dates returned +43% to +70%. Treating multi-year objectives as a fiscal-year
   guide stays a hypothesis; the 2009 prints were far below the objective.
6. Profile drift: the 2026 profile files MasterCard DURABLE, risk 1 ("Payments network duopoly"), against DURABLE, risk 2 here; no theme
   involved.

## Tables
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-01-04) | 1 | +28.3% | +28.3% to +28.3% | 0 | 1 | -6.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2008-01-11 to 2008-01-18) | 2 | +51.1% | +40.1% to +51.1% | 2 | 2 | +10.1% | 0 |
| class RICH, legacy tier WATCHLIST (2008-01-25 to 2008-01-25) | 1 | +31.1% | +31.1% to +31.1% | 0 | 1 | +0.6% | 0 |
| class FAIR, legacy tier BUY (2008-02-01 to 2008-09-19) | 28 | -10.1% | -29.4% to +20.4% | 0 | 15 | -5.9% | 16 |
| class CHEAP, legacy tier BUY (2008-02-29 to 2008-12-26) | 16 | +62.7% | +18.7% to +93.7% | 13 | 15 | +55.2% | 16 |
| class FAIR, legacy tier ACCUMULATE (2008-05-09 to 2008-06-13) | 3 | -29.5% | -33.1% to -21.8% | 0 | 0 | -23.9% | 3 |
| class RICH, legacy tier ACCUMULATE (2008-05-30 to 2008-05-30) | 1 | -34.2% | -34.2% to -34.2% | 0 | 0 | -28.3% | 1 |
| FY07E $3.37 (last full year, FY06) (2008-01-04 to 2008-01-25) | 4 | +40.1% | +28.3% to +51.1% | 2 | 4 | +6.2% | 0 |
| FY08E $7.58 (last full year, FY07) (2008-02-01 to 2008-12-26) | 48 | +11.4% | -34.2% to +93.7% | 13 | 30 | -3.3% | 36 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | +40.1% | +28.3% to +51.1% | 2 | 4 | +6.2% | 0 |
| latest print Q4 2007 (2008-02-01 to 2008-04-25) | 13 | +13.1% | +10.0% to +25.1% | 0 | 13 | -3.8% | 2 |
| latest print Q1 2008 (2008-04-30 to 2008-07-25) | 13 | -21.8% | -34.2% to -10.4% | 0 | 1 | -21.3% | 12 |
| latest print Q2 2008 (2008-08-01 to 2008-10-31) | 14 | -4.6% | -14.3% to +86.7% | 5 | 9 | +3.1% | 14 |
| latest print Q3 2008 (2008-11-05 to 2008-12-26) | 8 | +70.1% | +46.0% to +93.7% | 8 | 7 | +63.1% | 8 |
3y (52 dates with one): 15 of 52 cleared, 44 beat SPY; range -7.9% to +179.4%
1y range -43.1 83.2 excess 2y -17.7 61.3
drawdown -62.8 -28.2

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-07-17) | 29 | +60.6% | +46.4% to +97.1% | 29 | 16 | +41.9% | 29 |
| class FAIR, legacy tier BUY (2009-07-24 to 2009-11-04) | 16 | +59.4% | +45.4% to +70.0% | 16 | 16 | +26.4% | 0 |
| class RICH, legacy tier BUY (2009-11-13 to 2009-12-31) | 8 | +55.2% | +42.6% to +58.2% | 8 | 8 | +19.5% | 0 |
| FY08E $7.58 (last full year, FY07) (2009-01-02 to 2009-01-30) | 5 | +73.9% | +50.4% to +87.1% | 5 | 5 | +67.6% | 5 |
| FY09E $9.45 (last full year, FY08) (2009-02-06 to 2009-12-31) | 48 | +58.2% | +42.6% to +97.1% | 48 | 35 | +32.7% | 24 |
| latest print Q3 2008 (2009-01-02 to 2009-01-30) | 5 | +73.9% | +50.4% to +87.1% | 5 | 5 | +67.6% | 5 |
| latest print Q4 2008 (2009-02-06 to 2009-04-24) | 12 | +57.3% | +46.4% to +76.2% | 12 | 1 | +40.9% | 12 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +65.6% | +48.8% to +97.1% | 13 | 11 | +38.6% | 12 |
| latest print Q2 2009 (2009-07-31 to 2009-10-30) | 14 | +56.9% | +45.4% to +65.2% | 14 | 14 | +26.4% | 0 |
| latest print Q3 2009 (2009-11-04 to 2009-12-31) | 9 | +55.2% | +42.6% to +60.6% | 9 | 9 | +19.5% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +89.6% to +187.9%
1y range -14.3 105.3 excess 2y -28.1 52.1
drawdown -28.2 -28.2
