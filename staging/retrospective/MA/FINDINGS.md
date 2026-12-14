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

# MA 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models of 2010-2013 were built, validated, firewalled, committed and
pushed (retro/README.md, "MA 2010-2013"), and after the 2008-2009 findings above were first opened. These are hypotheses for the
live model, to be tested on other tickers and periods; none may feed `retro/facts/MA.json`, `retro/build_ma.py`, the engine or any
rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables: `python3 retro/generators/ma/findings_tables.py 2010,2011,2012,2013`.

## What happened, in one paragraph

The stock (as traded, before the 2014 split) went from $253.98 (2010-01-08) to a low of $196.67 (2010-06-04) and then rose almost
without a break to $835.46 on 2013-12-31. Every one of the 209 dates beat SPY over two years, and 201 cleared the 15%/yr hurdle; the
only misses are RICH dates: 7 of the 12 from 2013-10-18 and one of January 2010 (2010-01-15, +29.6% against a 32.2%
hurdle). The 95 CHEAP dates (17-24x the last full year's company EPS)
returned +57.0% to +141.9% (median +97.8%), and the call held on all 95; the 58 FAIR dates +55.5% to +126.9% (median +78.4%); the 56
RICH dates +19.2% to +88.5% (median +57.5%), and the call held on none. Scenario landings: BULL 204, BASE 5 (the January 2010 dates).

## Observations (hypotheses)

1. **The class ranked the returns, but every class won.** Median two-year returns fall from CHEAP (+97.8%) to FAIR (+78.4%) to RICH
   (+57.5%), the order the method predicts, yet RICH never once lagged SPY: in a stock compounding EPS at 20-25% a year (FY09 $11.19 to
   FY12 $22.04 on the company's figures), a multiple at the 85th-100th percentile of a short listed history was not a ceiling. The
   window starts at the 2006 IPO and its median sits at 17.5-19.8x, built largely from the 2008-2009 sell-off; whether a longer or
   peer-based window would have called 2012-2013 FAIR is a question for the method, not a rule to fold back.
2. **RICH again leaned on a stale denominator.** The four January 2010 RICH dates priced the stock on FY08's $9.45 while FY2009's
   $11.19 was weeks away; they returned +29.6% to +40.1% and beat SPY. Within each year the anchor stays the last full year's EPS while
   the quarters run 15-27% ahead of it, so the multiple drifts up and the class from CHEAP to FAIR to RICH (2012-10 to 2013-12): the same
   artefact as 2008, now over a whole year rather than a month. With no outcome-free fix available (MasterCard filed no guide), this
   is a hypothesis about the rollover rule for growers that give no numeric guide, to test on V, AXP and PYPL.
3. **The 2013 RICH dates did worst, and only they missed the hurdle.** From 2013-10-18 (37-38x FY12's $22.04, the 100th percentile,
   legacy tier AVOID) the two-year return fell to +19.2% to +39.7%, still ahead of SPY but under 15%/yr on 7 of 12 dates; three-year
   returns from late 2013 were the only ones under the hurdle (35 of 53 of 2013's cleared it). The model's late-2013 caution was early
   rather than wrong.
4. **The litigation provisions mattered for the 2012-2013 classes.** Read as recurring (FY2011 at GAAP $14.85, FY2012 $21.94), 37
   classes move toward RICH from 2012-02-03; given that every RICH date beat SPY, that reading would have looked worse here, but one
   stock in one rising market says nothing about which reading is right.
5. **The signals said BULL and the stock did BULL.** Net revenue growth of 10-27% from Q4 2010, operating margins up nearly every
   quarter and a negative expense gap kept most signals at BULL or XBULL; 204 of 209 dates landed on BULL. The signals at their BEAR
   values would have turned 153 dates RICH, which hindsight shows would have been wrong for this period.
6. **Profile drift: none.** The 2026 profile is DURABLE too (risk 1 today against 2 then): the kind held.

## Tables (hindsight)

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2010-01-08 to 2010-01-29) | 4 | +35.8% | +29.6% to +40.1% | 3 | 4 | +21.1% | 0 |
| class CHEAP, legacy tier BUY (2010-02-05 to 2010-10-29) | 30 | +103.9% | +76.2% to +122.3% | 30 | 30 | +78.3% | 30 |
| class FAIR, legacy tier BUY (2010-03-05 to 2010-12-31) | 18 | +87.1% | +61.5% to +126.9% | 18 | 18 | +64.2% | 0 |
| FY09E $9.45 (last full year, FY08) (2010-01-08 to 2010-01-29) | 4 | +35.8% | +29.6% to +40.1% | 3 | 4 | +21.1% | 0 |
| FY10E $11.19 (last full year, FY09) (2010-02-05 to 2010-12-31) | 48 | +97.0% | +61.5% to +126.9% | 48 | 48 | +71.5% | 30 |
| latest print Q3 2009 (2010-01-08 to 2010-01-29) | 4 | +35.8% | +29.6% to +40.1% | 3 | 4 | +21.1% | 0 |
| latest print Q4 2009 (2010-02-05 to 2010-04-30) | 13 | +74.8% | +61.5% to +85.8% | 13 | 13 | +34.4% | 4 |
| latest print Q1 2010 (2010-05-05 to 2010-07-30) | 13 | +100.8% | +85.4% to +122.3% | 13 | 13 | +77.8% | 13 |
| latest print Q2 2010 (2010-08-04 to 2010-10-29) | 13 | +105.7% | +89.4% to +121.6% | 13 | 13 | +83.4% | 13 |
| latest print Q3 2010 (2010-11-03 to 2010-12-31) | 9 | +97.0% | +87.1% to +126.9% | 9 | 9 | +71.4% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +99.8% to +275.1%
1y range -9.6 73.5 excess 2y 10.5 108.6
drawdown -28.2 -14.4

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2011-01-07 to 2011-12-30) | 13 | +119.4% | +94.2% to +125.6% | 13 | 13 | +64.1% | 0 |
| class CHEAP, legacy tier BUY (2011-02-04 to 2011-10-21) | 36 | +106.0% | +86.2% to +118.1% | 36 | 36 | +72.5% | 36 |
| class FAIR, legacy tier ACCUMULATE (2011-12-02 to 2011-12-23) | 3 | +101.9% | +100.7% to +116.4% | 3 | 3 | +57.5% | 0 |
| FY10E $11.19 (last full year, FY09) (2011-01-07 to 2011-01-28) | 4 | +123.9% | +119.7% to +125.6% | 4 | 4 | +88.4% | 0 |
| FY11E $14.05 (last full year, FY10) (2011-02-04 to 2011-12-30) | 48 | +106.0% | +86.2% to +124.4% | 48 | 48 | +68.7% | 36 |
| latest print Q3 2010 (2011-01-07 to 2011-01-28) | 4 | +123.9% | +119.7% to +125.6% | 4 | 4 | +88.4% | 0 |
| latest print Q4 2010 (2011-02-04 to 2011-04-29) | 13 | +108.7% | +91.8% to +114.4% | 13 | 13 | +80.6% | 13 |
| latest print Q1 2011 (2011-05-04 to 2011-07-29) | 13 | +99.3% | +86.2% to +118.1% | 13 | 13 | +68.8% | 13 |
| latest print Q2 2011 (2011-08-04 to 2011-10-28) | 13 | +102.7% | +89.8% to +116.3% | 13 | 13 | +62.2% | 10 |
| latest print Q3 2011 (2011-11-03 to 2011-12-30) | 9 | +110.2% | +100.7% to +124.4% | 9 | 9 | +60.4% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +110.1% to +264.3%
1y range 25.8 74.1 excess 2y 44.1 106.3
drawdown -14.4 -14.4

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-07-27) | 29 | +83.8% | +57.0% to +141.9% | 29 | 29 | +65.3% | 29 |
| class FAIR, legacy tier BUY (2012-04-27 to 2012-10-26) | 11 | +77.5% | +55.5% to +82.4% | 11 | 11 | +72.3% | 0 |
| class RICH, legacy tier BUY (2012-10-05 to 2012-12-28) | 12 | +80.0% | +50.3% to +88.5% | 12 | 12 | +60.4% | 0 |
| FY11E $14.05 (last full year, FY10) (2012-01-06 to 2012-01-27) | 4 | +141.4% | +119.2% to +141.9% | 4 | 4 | +83.8% | 4 |
| FY12E $18.7 (last full year, FY11) (2012-02-03 to 2012-12-28) | 48 | +77.8% | +50.3% to +96.5% | 48 | 48 | +64.2% | 25 |
| latest print Q3 2011 (2012-01-06 to 2012-01-27) | 4 | +141.4% | +119.2% to +141.9% | 4 | 4 | +83.8% | 4 |
| latest print Q4 2011 (2012-02-03 to 2012-04-27) | 13 | +82.7% | +55.5% to +96.5% | 13 | 13 | +58.4% | 12 |
| latest print Q1 2012 (2012-05-03 to 2012-07-27) | 13 | +77.8% | +67.9% to +96.4% | 13 | 13 | +68.5% | 13 |
| latest print Q2 2012 (2012-08-02 to 2012-10-26) | 13 | +69.4% | +50.3% to +82.4% | 13 | 13 | +67.7% | 0 |
| latest print Q3 2012 (2012-11-01 to 2012-12-28) | 9 | +80.1% | +75.8% to +88.5% | 9 | 9 | +60.4% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +98.3% to +150.0%
1y range 17.3 71.8 excess 2y 12.0 97.4
drawdown -18.6 -14.4

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2013-01-04 to 2013-08-30) | 17 | +63.6% | +56.8% to +70.0% | 17 | 17 | +45.4% | 0 |
| class FAIR, legacy tier BUY (2013-02-01 to 2013-04-26) | 13 | +68.2% | +59.6% to +75.4% | 13 | 13 | +50.1% | 0 |
| class RICH, legacy tier BUY (2013-05-02 to 2013-05-02) | 1 | +68.9% | +68.9% to +68.9% | 1 | 1 | +48.6% | 0 |
| class RICH, legacy tier WATCHLIST (2013-08-01 to 2013-10-11) | 10 | +43.7% | +35.3% to +59.9% | 10 | 10 | +32.6% | 0 |
| class RICH, legacy tier AVOID (2013-10-18 to 2013-12-31) | 12 | +31.6% | +19.2% to +39.7% | 5 | 12 | +21.2% | 0 |
| FY12E $18.7 (last full year, FY11) (2013-01-04 to 2013-01-25) | 4 | +64.0% | +61.2% to +68.9% | 4 | 4 | +49.4% | 0 |
| FY13E $22.04 (last full year, FY12) (2013-02-01 to 2013-12-31) | 49 | +59.8% | +19.2% to +75.4% | 42 | 49 | +41.5% | 0 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +64.0% | +61.2% to +68.9% | 4 | 4 | +49.4% | 0 |
| latest print Q4 2012 (2013-02-01 to 2013-04-26) | 13 | +68.2% | +59.6% to +75.4% | 13 | 13 | +50.1% | 0 |
| latest print Q1 2013 (2013-05-02 to 2013-07-26) | 13 | +63.7% | +59.6% to +70.0% | 13 | 13 | +44.5% | 0 |
| latest print Q2 2013 (2013-08-01 to 2013-10-25) | 13 | +41.6% | +35.3% to +59.9% | 13 | 13 | +31.8% | 0 |
| latest print Q3 2013 (2013-11-01 to 2013-12-31) | 10 | +31.1% | +19.2% to +39.7% | 3 | 10 | +21.1% | 0 |
3y (53 dates with one): 35 of 53 cleared, 49 beat SPY; range +25.8% to +89.3%
1y range 0.7 63.0 excess 2y 3.8 36.0
drawdown -18.6 -18.6

# MA 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 208 models of 2014-2017 were built, validated, firewalled, committed and
pushed (retro/README.md, "MA 2014-2017"), and after the 2008-2013 findings above were first opened. These are hypotheses for the
live model, to be tested on other tickers and periods; none may feed `retro/facts/MA.json`, `retro/build_ma.py`, the engines or any
rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables: `python3 retro/generators/ma/findings_tables.py 2014,2015,2016,2017`.

## What happened, in one paragraph

The stock went from $834.76 on 2014-01-10 (as traded, before the ten-for-one split of 2014-01-22: $83.48 on the split basis) to a low
of $68.68 (2014-04-11) and then to $151.36 on 2017-12-29. Every one of the 208 dates beat SPY over two years, and 142 cleared the 15%/yr
hurdle; the 66 misses all fall between 2014-01-10 and 2015-07-30 (62 RICH, 4 FAIR). The 178 RICH dates returned +9.1% to +124.2% over
two years (median +55.5%), and the call (miss the hurdle and lag SPY) held on none; the 30 FAIR dates returned +28.4% to +127.3% (median
+104.7%), the call holding on 4 (the FAIR dates of early 2015). There was no CHEAP date. Scenario landings: BULL 152, XBULL 55, BASE 1.

## Observations (hypotheses)

1. **RICH did not cap a compounder, a third time.** The class sat at RICH on 178 of 208 dates (26-40x the last full year's company
   EPS, the 81st-100th percentile of a window built from the 2006 listing, whose median rose from 18.7x to 22.6x), and not one RICH
   date lagged SPY. The 2010-2013 observation repeats: in a stock compounding EPS at about 13% a year (FY13 $2.61 to FY16 $3.77), a high
   percentile of its own short history was not a ceiling. RICH did flag the weaker entry points: the 62 RICH misses of the hurdle are
   2014 and early-2015 dates (2014 RICH medians +20.9% and +26.3%), when the stock went sideways for about eighteen months.
2. **Within a year the class order is mixed.** FAIR beat RICH in 2014 (median +42.9% against +20.9% and +26.3%) and in 2016 (+105% to
   +115% against +90% to +96.5%), but not in 2015 (+30.9% against +35.0% and +47.2%); the year of entry mattered more than the class,
   and 2016's FAIR dates owe their returns to the 2017-2018 run. One stock cannot separate the class from the calendar.
3. **2015's BASE was the strong dollar, not the business.** With no guide, BASE is the latest quarter's reported net revenue growth: 0.9%
   to 2.7% through 2015 while the releases' currency-adjusted growth was 7-8%. Those dates returned +22% to +61% over two years. The
   method's known limitation (a local-currency guide against dollar history) has a mirror here: a company with no guide is read on dollar
   growth in a currency year. A hypothesis for the live model (prefer stated currency-neutral growth where no guide exists), to test on
   V, AXP and PYPL; not a rule to fold back.
4. **The five-year window was the batch's largest call** (48 classes, 11 RICH to CHEAP, 9 FAIR to CHEAP, 2014-07-11 to 2017-01-27):
   the window from the listing still held the 2008-2009 lows. Whether a shorter or a peer-based window would have read 2014-2016 better
   is a question for the method across tickers, not for MA's archive.
5. **The special-items reading barely mattered** (GAAP throughout 27 classes, 20 of them FAIR to RICH, 2014-04-25 to 2016-12-02; the 2011-2016 provisions
   alone 14), and the batch's mechanical encodings (the split basis, the prepaid fees revision, Q4 2016's n/r gross revenue, FY2012's
   rounded $2.20) moved no class.
6. **Profile drift: none.** The 2026 profile is DURABLE (risk 1 today against 2 then): the kind held.

## Tables (hindsight)

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 11 | +20.9% | +9.1% to +29.3% | 0 | 11 | +12.1% | 0 |
| class RICH, legacy tier WATCHLIST (2014-01-31 to 2014-12-12) | 35 | +26.3% | +10.0% to +38.8% | 5 | 35 | +23.6% | 0 |
| class FAIR, legacy tier ACCUMULATE (2014-04-11 to 2014-10-17) | 3 | +42.9% | +37.9% to +47.6% | 3 | 3 | +34.3% | 0 |
| class RICH, legacy tier ACCUMULATE (2014-04-25 to 2014-10-24) | 2 | +41.3% | +39.0% to +41.3% | 2 | 2 | +32.4% | 0 |
| FY13E $22.04 (last full year, FY12) (2014-01-10 to 2014-01-17) | 2 | +9.8% | +9.1% to +9.8% | 0 | 2 | +13.6% | 0 |
| FY13E $2.204 (last full year, FY12) (2014-01-24 to 2014-01-24) | 1 | +13.6% | +13.6% to +13.6% | 0 | 1 | +18.5% | 0 |
| FY14E $2.61 (last full year, FY13) (2014-01-31 to 2014-12-26) | 48 | +26.7% | +10.0% to +47.6% | 10 | 48 | +23.1% | 0 |
| latest print Q3 2013 (2014-01-10 to 2014-01-24) | 3 | +9.8% | +9.1% to +13.6% | 0 | 3 | +13.6% | 0 |
| latest print Q4 2013 (2014-01-31 to 2014-04-25) | 13 | +19.2% | +10.0% to +39.0% | 3 | 13 | +22.9% | 0 |
| latest print Q1 2014 (2014-05-02 to 2014-07-25) | 13 | +26.0% | +17.4% to +34.2% | 1 | 13 | +23.8% | 0 |
| latest print Q2 2014 (2014-08-01 to 2014-10-24) | 13 | +30.7% | +27.0% to +47.6% | 6 | 13 | +24.6% | 0 |
| latest print Q3 2014 (2014-10-31 to 2014-12-26) | 9 | +22.0% | +17.8% to +29.3% | 0 | 9 | +12.1% | 0 |
3y (51 dates with one): 40 of 51 cleared, 51 beat SPY; range +30.9% to +109.8%
1y range 1.7 37.3 excess 2y 0.5 29.7
drawdown -20.5 -16.1

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-01-02) | 1 | +22.1% | +22.1% to +22.1% | 0 | 1 | +11.9% | 0 |
| class RICH, legacy tier WATCHLIST (2015-01-09 to 2015-12-31) | 41 | +35.0% | +22.1% to +60.8% | 24 | 41 | +13.7% | 0 |
| class FAIR, legacy tier ACCUMULATE (2015-01-30 to 2015-04-17) | 5 | +30.9% | +28.4% to +35.0% | 1 | 5 | +16.1% | 4 |
| class RICH, legacy tier ACCUMULATE (2015-02-13 to 2015-09-25) | 6 | +47.2% | +25.9% to +53.5% | 3 | 6 | +23.2% | 0 |
| FY14E $2.61 (last full year, FY13) (2015-01-02 to 2015-01-23) | 4 | +31.5% | +22.1% to +31.6% | 0 | 4 | +14.8% | 0 |
| FY15E $3.1 (last full year, FY14) (2015-01-30 to 2015-12-31) | 49 | +35.0% | +22.1% to +60.8% | 28 | 49 | +15.5% | 4 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | +31.5% | +22.1% to +31.6% | 0 | 4 | +14.8% | 0 |
| latest print Q4 2014 (2015-01-30 to 2015-04-24) | 13 | +28.5% | +22.1% to +35.0% | 1 | 13 | +13.9% | 4 |
| latest print Q1 2015 (2015-04-30 to 2015-07-24) | 13 | +31.4% | +26.3% to +37.6% | 5 | 13 | +12.6% | 0 |
| latest print Q2 2015 (2015-07-30 to 2015-10-23) | 13 | +48.9% | +31.6% to +57.2% | 12 | 13 | +22.1% | 0 |
| latest print Q3 2015 (2015-10-30 to 2015-12-31) | 10 | +56.2% | +47.0% to +60.8% | 10 | 10 | +25.6% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +79.8% to +146.1%
1y range -5.6 14.4 excess 2y 5.5 28.1
drawdown -20.5 -17.2

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2016-01-08 to 2016-07-22) | 21 | +96.5% | +79.1% to +128.5% | 21 | 21 | +53.6% | 0 |
| class FAIR, legacy tier ACCUMULATE (2016-01-29 to 2016-12-02) | 10 | +115.3% | +91.2% to +122.1% | 10 | 10 | +77.1% | 0 |
| class FAIR, legacy tier BUY (2016-02-05 to 2016-07-08) | 7 | +105.1% | +100.1% to +127.3% | 7 | 7 | +57.6% | 0 |
| class FAIR, legacy tier WATCHLIST (2016-09-23 to 2016-10-21) | 5 | +110.4% | +99.3% to +120.5% | 5 | 5 | +76.7% | 0 |
| class RICH, legacy tier WATCHLIST (2016-10-28 to 2016-12-30) | 9 | +90.0% | +69.1% to +98.3% | 9 | 9 | +79.5% | 0 |
| FY15E $3.1 (last full year, FY14) (2016-01-08 to 2016-01-22) | 3 | +84.9% | +79.1% to +93.2% | 3 | 3 | +45.6% | 0 |
| FY16E $3.43 (last full year, FY15) (2016-01-29 to 2016-12-30) | 49 | +101.3% | +69.1% to +128.5% | 49 | 49 | +74.2% | 0 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +84.9% | +79.1% to +93.2% | 3 | 3 | +45.6% | 0 |
| latest print Q4 2015 (2016-01-29 to 2016-04-22) | 13 | +96.2% | +82.1% to +108.8% | 13 | 13 | +53.1% | 0 |
| latest print Q1 2016 (2016-04-29 to 2016-07-22) | 13 | +112.0% | +83.2% to +128.5% | 13 | 13 | +63.3% | 0 |
| latest print Q2 2016 (2016-07-29 to 2016-10-21) | 13 | +115.3% | +99.3% to +122.1% | 13 | 13 | +77.0% | 0 |
| latest print Q3 2016 (2016-10-28 to 2016-12-30) | 10 | +90.7% | +69.1% to +100.7% | 10 | 10 | +81.6% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +117.0% to +210.6%
1y range 15.9 49.2 excess 2y 31.5 94.5
drawdown -22.0 -7.4

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2017-01-06 to 2017-02-01) | 5 | +85.5% | +77.6% to +105.5% | 5 | 5 | +77.4% | 0 |
| class RICH, legacy tier AVOID (2017-02-10 to 2017-12-29) | 47 | +106.6% | +83.5% to +124.2% | 47 | 47 | +73.8% | 0 |
| FY16E $3.43 (last full year, FY15) (2017-01-06 to 2017-01-27) | 4 | +85.5% | +77.6% to +86.6% | 4 | 4 | +77.4% | 0 |
| FY17E $3.77 (last full year, FY16) (2017-02-01 to 2017-12-29) | 48 | +106.6% | +83.5% to +124.2% | 48 | 48 | +74.2% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-01-27) | 4 | +85.5% | +77.6% to +86.6% | 4 | 4 | +77.4% | 0 |
| latest print Q4 2016 (2017-02-01 to 2017-04-28) | 13 | +106.6% | +101.3% to +116.6% | 13 | 13 | +79.8% | 0 |
| latest print Q1 2017 (2017-05-03 to 2017-07-21) | 12 | +115.0% | +102.5% to +124.2% | 12 | 12 | +76.8% | 0 |
| latest print Q2 2017 (2017-07-28 to 2017-10-27) | 14 | +106.5% | +83.5% to +122.3% | 14 | 14 | +68.9% | 0 |
| latest print Q3 2017 (2017-11-01 to 2017-12-29) | 9 | +94.5% | +85.4% to +100.2% | 9 | 9 | +64.3% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +96.5% to +214.7%
1y range 16.8 65.9 excess 2y 61.6 96.7
drawdown -22.0 -22.0

# MA 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models of 2018-2021 were built, validated, firewalled, committed and
pushed (retro/README.md, "MA 2018-2021"), and after the 2008-2017 findings above were first opened. These are hypotheses for the
live model, to be tested on other tickers and periods; none may feed `retro/facts/MA.json`, `retro/build_ma.py`, the engines or any
rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables: `python3 retro/generators/ma/findings_tables.py 2018,2019,2020,2021`.

## What happened, in one paragraph

The stock went from $159.04 on 2018-01-05 to $359.32 on 2021-12-31, through the February-March 2020 fall ($211.42 on 2020-03-20) and a
2021 that ended about where it began. Over two years 93 of the 209 dates cleared the 15%/yr hurdle and 105 beat SPY: every 2018 date beat
SPY (50 of 52 cleared), 19 of 52 in 2019, none of the 53 of 2020 (the pandemic low lifted SPY more), and 34 of 52 in 2021 (none
cleared). The 206 RICH dates returned -15.2% to +99.4% (median +24.6%); the RICH call (miss the hurdle and lag SPY) held on 79, 47 of
them in 2020 and 17 in 2021. The one CHEAP date (2020-03-20) returned +67.2% and cleared the hurdle, but lagged SPY by 32 points; the two
FAIR dates (2020-03-27, 2020-04-03) returned +42.3% and +55.0%. Scenario landings: XBULL 111, BULL 98.

## Observations (hypotheses)

1. **RICH worked late, not early.** In 2018 the class was RICH on all 52 dates at 36-49x the last full year's EPS, and every one beat
   SPY by 23-73 points; the RICH call held on none of them. From the Q2 2019 print it began to hold (6 of 13, then all 9 of the Q3 2019
   dates), and in 2020 it held on 47 of 50 RICH dates. In this stock a top-percentile multiple was not a ceiling until the multiple
   itself (45-50x) met an EPS stall (FY2020 below FY2019). Two readings, to test across tickers: the class's precision rises with the
   absolute multiple, or it rises only when the history's growth rate breaks; MA alone cannot separate them.
2. **The CHEAP and FAIR dates were the March 2020 dip, and they cleared the hurdle without beating SPY.** 2020-03-20 (CHEAP, 26.6x FY19's
   $7.94, BASE on the filed 9-10% Q1 guide) returned +67.2%, but SPY from its own low returned more. A single-stock class cannot be judged
   against an index that fell further in the same week; relative calls at market-wide dislocations need a peer or beta-adjusted benchmark.
3. **The filed Q1 2020 guide and its revision moved no class** (the guide unused, or kept to the print: 0 classes): the class on those
   dates is driven by the price against the window, not by BASE. The encoding questions of the batch (the 2019 methodology seam, the
   Q4 n/r gross revenue, the special items in the margins) were all small; the largest call was again the window (a five-year window: 18
   classes, mostly RICH to FAIR in 2020-2021).
4. **The 2019 GAAP seam set BEAR, not the class.** From 2021-01-29 BEAR is -19.8%/yr (FY2020's $6.37 against FY2019's GAAP $7.94,
   which carries $0.12 of equity gains); the 2021 dates stayed RICH at 41-62x FY20's pandemic-year EPS and returned a median +8.7% over two
   years (none cleared the hurdle, 34 beat SPY). Every date's scenario landing was BULL (98) or XBULL (111): the EPS that followed beat the
   BASE path even where the price did not, so the misses were multiple compression from the top of the window, not earnings.
5. **Profile drift: none.** The 2026 profile is DURABLE (risk 1 today against 2 then): the kind held; CRYPTO stayed a watch-list item
   with no market read, and nothing in the outcomes ties the 2021 drawdown to it.

## Tables (hindsight)

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +60.0% | +19.8% to +99.4% | 50 | 52 | +50.4% | 0 |
| FY17E $3.77 (last full year, FY16) (2018-01-05 to 2018-01-26) | 4 | +93.2% | +90.4% to +95.5% | 4 | 4 | +59.9% | 0 |
| FY18E $4.58 (last full year, FY17) (2018-02-02 to 2018-12-28) | 48 | +56.7% | +19.8% to +99.4% | 46 | 48 | +47.9% | 0 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | +93.2% | +90.4% to +95.5% | 4 | 4 | +59.9% | 0 |
| latest print Q4 2017 (2018-02-02 to 2018-04-27) | 13 | +52.6% | +19.8% to +99.4% | 11 | 13 | +56.7% | 0 |
| latest print Q1 2018 (2018-05-03 to 2018-07-20) | 12 | +52.4% | +42.3% to +56.5% | 12 | 12 | +43.7% | 0 |
| latest print Q2 2018 (2018-07-27 to 2018-10-26) | 14 | +62.1% | +49.0% to +73.8% | 14 | 14 | +41.0% | 0 |
| latest print Q3 2018 (2018-10-31 to 2018-12-28) | 9 | +71.0% | +47.5% to +92.5% | 9 | 9 | +56.1% | 0 |
3y (52 dates with one): 52 of 52 cleared, 44 beat SPY; range +54.1% to +123.6%
1y range 19.8 71.2 excess 2y 22.7 73.3
drawdown -41.0 -22.0

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +40.4% | +11.7% to +86.8% | 37 | 19 | +31.0% | 15 |
| FY18E $4.58 (last full year, FY17) (2019-01-04 to 2019-01-25) | 4 | +79.3% | +61.5% to +86.8% | 4 | 4 | +58.5% | 0 |
| FY19E $6.49 (last full year, FY18) (2019-02-01 to 2019-12-27) | 48 | +39.0% | +11.7% to +68.7% | 33 | 15 | +30.0% | 15 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | +79.3% | +61.5% to +86.8% | 4 | 4 | +58.5% | 0 |
| latest print Q4 2018 (2019-02-01 to 2019-04-26) | 13 | +57.0% | +51.8% to +68.7% | 13 | 13 | +37.5% | 0 |
| latest print Q1 2019 (2019-05-01 to 2019-07-26) | 13 | +42.1% | +33.8% to +54.9% | 13 | 2 | +30.0% | 0 |
| latest print Q2 2019 (2019-07-31 to 2019-10-25) | 13 | +33.7% | +17.9% to +42.9% | 7 | 0 | +28.9% | 6 |
| latest print Q3 2019 (2019-10-30 to 2019-12-27) | 9 | +17.8% | +11.7% to +29.9% | 0 | 0 | +22.8% | 9 |
3y (52 dates with one): 12 of 52 cleared, 8 beat SPY; range +5.6% to +100.3%
1y range -7.8 60.9 excess 2y -39.7 36.2
drawdown -41.0 -41.0

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 50 | +10.5% | -15.2% to +39.0% | 3 | 0 | +10.9% | 47 |
| class CHEAP, legacy tier BUY (2020-03-20 to 2020-03-20) | 1 | +67.2% | +67.2% to +67.2% | 1 | 0 | +70.5% | 1 |
| class FAIR, legacy tier WATCHLIST (2020-03-27 to 2020-04-03) | 2 | +55.0% | +42.3% to +55.0% | 2 | 0 | +51.9% | 0 |
| FY19E $6.49 (last full year, FY18) (2020-01-03 to 2020-01-24) | 4 | +18.1% | +9.0% to +24.6% | 0 | 0 | +15.1% | 4 |
| FY20E $7.94 (last full year, FY19) (2020-01-30 to 2020-12-31) | 49 | +10.5% | -15.2% to +67.2% | 6 | 0 | +10.9% | 44 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +18.1% | +9.0% to +24.6% | 0 | 0 | +15.1% | 4 |
| latest print Q4 2019 (2020-01-30 to 2020-04-24) | 13 | +25.5% | +9.9% to +67.2% | 5 | 0 | +33.6% | 9 |
| latest print Q1 2020 (2020-04-30 to 2020-07-24) | 13 | +15.2% | +6.0% to +33.4% | 1 | 0 | +19.5% | 12 |
| latest print Q2 2020 (2020-07-31 to 2020-10-23) | 13 | -4.9% | -15.2% to +15.8% | 0 | 0 | +3.7% | 13 |
| latest print Q3 2020 (2020-10-29 to 2020-12-31) | 10 | +4.7% | -1.5% to +13.6% | 0 | 0 | +1.6% | 10 |
3y (53 dates with one): 2 of 53 cleared, 0 beat SPY; range +6.4% to +67.8%
1y range -5.9 69.4 excess 2y -40.8 -2.9
drawdown -41.0 -22.6

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | +8.7% | -8.3% to +30.0% | 0 | 34 | +0.0% | 17 |
| FY20E $7.94 (last full year, FY19) (2021-01-08 to 2021-01-22) | 3 | +15.5% | +5.0% to +17.4% | 0 | 2 | +3.6% | 0 |
| FY21E $6.37 (last full year, FY20) (2021-01-29 to 2021-12-31) | 49 | +8.4% | -8.3% to +30.0% | 0 | 32 | -1.8% | 17 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | +15.5% | +5.0% to +17.4% | 0 | 2 | +3.6% | 0 |
| latest print Q4 2020 (2021-01-29 to 2021-04-23) | 13 | +0.9% | -8.3% to +19.5% | 0 | 4 | -5.5% | 9 |
| latest print Q1 2021 (2021-04-30 to 2021-07-23) | 13 | +3.6% | +0.5% to +6.0% | 0 | 6 | -6.1% | 7 |
| latest print Q2 2021 (2021-07-30 to 2021-10-22) | 13 | +13.0% | +2.9% to +23.4% | 0 | 12 | +2.0% | 1 |
| latest print Q3 2021 (2021-10-29 to 2021-12-31) | 10 | +19.1% | +9.7% to +30.0% | 0 | 10 | +9.5% | 0 |
3y (52 dates with one): 6 of 52 cleared, 28 beat SPY; range +14.0% to +65.5%
1y range -20.5 21.5 excess 2y -9.3 26.6
drawdown -28.6 -28.6

# MA 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 258 models of 2022-2026 were built, validated, firewalled, committed and
pushed (retro/README.md, "MA 2022-2026"), and after the 2008-2021 findings above were first opened. These are hypotheses for the
live model, to be tested on other tickers and periods; none may feed `retro/facts/MA.json`, `retro/build_ma.py`, the engines or any
rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables: `python3 retro/generators/ma/findings_tables.py 2022,2023,2024,2025,2026`.

**Coverage.** The price data end on 2026-12-11. Of the 258 dates, 153 (2022-01-07 to 2024-12-06) have a 2-year outcome; 104 (2024-12-13 to
2026-12-04) have only shorter horizons and are left out of the 2-year tables; 2026-12-11, the last date, has no outcome at all.

## What happened, in one paragraph

The stock went from $369.65 on 2022-01-07 to $661.33 on 2026-12-11, with its low of the range at $284.34 on 2022-09-30 and its high at
$668.06 on 2026-12-04. Over two years 87 of the 153 scored dates cleared the 15%/yr hurdle and 63 beat SPY: the 2022 dates did best (every
2-year return +14.5% to +77.2%, the CHEAP ones +31.6% to +77.2%), the 2023 dates cleared the hurdle on 51 of 52 but beat SPY on 26, and the
2024 dates cleared it on 2 of 49 and beat SPY on 4. The 19 scored CHEAP dates returned +31.6% to +77.2% (median +45.7%), 18 cleared the
hurdle and the call held on 18; the 31 FAIR dates +25.0% to +60.5% (median +37.2%), the call held on 28; the 103 RICH dates +1.8% to
+59.7% (median +27.9%), the call (miss the hurdle and lag SPY) held on 44, 41 of them in 2024. Scenario landings: BULL 122, BASE 31.

## Observations (hypotheses)

1. **The class ranked the 2022 dates correctly.** Within 2022 the median 2-year return rose from RICH (+48.9% for 11 dates, mostly the
   late-2022 ones; +14.5% to +24.3% for the three January dates on FY20's $6.37) through FAIR to CHEAP (+39.6% to +77.2% by tier), and the
   two BUY dates of October 2022 returned +75-77%. The buy signal there came from the price's fall (to 32-38x) while BASE still carried the
   2021 rebound's growth; whether BASE on a rebound quarter is a help or luck cannot be told from one stock.
2. **RICH failed in 2023 and worked in 2024 at similar multiples.** 2023's RICH dates (35-43x FY22's $10.22) returned a median +44% and
   cleared the hurdle on 41 of 42; 2024's (37-45x FY23's $11.83) returned a median +16.6% and cleared it on 2 of 49. The class did not
   change between them; the multiple at exit did. As in 2018-2021, the RICH call's precision is a timing question MA alone cannot answer.
3. **The n/r net-to-gross signal was a small call.** From Q1 2023 the signal sits at BASE on every date (no filing reports gross revenue);
   at its extremes it moves 6-8 classes, and none of the scored 2023-2024 classes rests on it alone. Losing a signal for good did not
   distort the class; it narrowed the dashboard.
4. **The EPS anchor's lag mattered more than any encoding.** Every date prices the last full year's EPS (no outlook in any filing), so the
   multiple runs 30-58x and the class turns mostly on the window's percentile; the largest calls were again the window (a five-year window:
   151 classes) and FY2017-FY2018 at GAAP (51), not this batch's own readings.
5. **The 2025-2026 dates (no 2-year outcome yet):** the 41 RICH dates of 2024-12-13 to 2025-10-24 with a 1-year outcome returned -16.2% to
   +14.7% (median -3.6%) and none beat SPY over a year; the 11 FAIR dates of 2025 returned -1.5% to +23.1% (median +16.2%). The CHEAP dates
   of 2026 have no outcome to judge. Provisional only.
6. **Profile drift: none.** The 2026 profile is DURABLE (risk 1 today against 2 then); GENAI and GLP1 stayed out of scope and CRYPTO a
   watch-list item with no market read.

## Tables (hindsight)
## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 11 | +48.9% | +14.5% to +54.8% | 6 | 6 | +29.3% | 0 |
| class FAIR, legacy tier AVOID (2022-02-11 to 2022-04-29) | 4 | +27.7% | +25.0% to +29.5% | 0 | 4 | +7.5% | 4 |
| class CHEAP, legacy tier WATCHLIST (2022-03-04 to 2022-09-09) | 9 | +39.6% | +31.6% to +46.4% | 8 | 5 | +26.9% | 8 |
| class FAIR, legacy tier WATCHLIST (2022-03-18 to 2022-12-23) | 18 | +33.2% | +25.0% to +60.3% | 10 | 11 | +21.2% | 15 |
| class CHEAP, legacy tier ACCUMULATE (2022-06-17 to 2022-10-21) | 8 | +59.4% | +38.9% to +72.0% | 8 | 5 | +40.0% | 8 |
| class CHEAP, legacy tier BUY (2022-09-30 to 2022-10-14) | 2 | +77.2% | +75.3% to +77.2% | 2 | 2 | +56.4% | 2 |
| FY21E $6.37 (last full year, FY20) (2022-01-07 to 2022-01-21) | 3 | +16.5% | +14.5% to +24.3% | 0 | 3 | +4.6% | 0 |
| FY22E $8.76 (last full year, FY21) (2022-01-28 to 2022-12-30) | 49 | +38.9% | +15.8% to +77.2% | 34 | 30 | +26.9% | 37 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | +16.5% | +14.5% to +24.3% | 0 | 3 | +4.6% | 0 |
| latest print Q4 2021 (2022-01-28 to 2022-04-22) | 13 | +31.4% | +15.8% to +45.8% | 6 | 13 | +15.4% | 8 |
| latest print Q1 2022 (2022-04-29 to 2022-07-22) | 13 | +35.6% | +25.1% to +45.7% | 8 | 3 | +26.0% | 12 |
| latest print Q2 2022 (2022-07-29 to 2022-10-21) | 13 | +51.3% | +25.0% to +77.2% | 10 | 10 | +35.9% | 13 |
| latest print Q3 2022 (2022-10-28 to 2022-12-30) | 10 | +54.8% | +48.9% to +60.3% | 10 | 4 | +35.9% | 4 |
3y (52 dates with one): 44 of 52 cleared, 42 beat SPY; range +38.1% to +102.8%
1y range -3.8 40.0 excess 2y -14.3 21.4
drawdown -28.6 -12.7

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 42 | +44.2% | +31.8% to +56.9% | 41 | 17 | +33.5% | 1 |
| class FAIR, legacy tier WATCHLIST (2023-02-17 to 2023-10-27) | 9 | +56.2% | +36.7% to +60.5% | 9 | 8 | +38.3% | 9 |
| class RICH, legacy tier WATCHLIST (2023-06-09 to 2023-06-09) | 1 | +59.7% | +59.7% to +59.7% | 1 | 1 | +39.0% | 0 |
| FY22E $8.76 (last full year, FY21) (2023-01-06 to 2023-01-20) | 3 | +40.4% | +35.8% to +40.8% | 3 | 0 | +27.2% | 0 |
| FY23E $10.22 (last full year, FY22) (2023-01-27 to 2023-12-29) | 49 | +46.6% | +31.8% to +60.5% | 48 | 26 | +34.8% | 10 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | +40.4% | +35.8% to +40.8% | 3 | 0 | +27.2% | 0 |
| latest print Q4 2022 (2023-01-27 to 2023-04-21) | 13 | +53.6% | +36.7% to +60.5% | 13 | 12 | +35.6% | 8 |
| latest print Q1 2023 (2023-04-28 to 2023-07-21) | 13 | +47.3% | +38.8% to +59.7% | 13 | 11 | +32.3% | 0 |
| latest print Q2 2023 (2023-07-28 to 2023-10-20) | 13 | +46.6% | +41.9% to +50.4% | 13 | 3 | +35.6% | 0 |
| latest print Q3 2023 (2023-10-27 to 2023-12-29) | 10 | +37.1% | +31.8% to +58.8% | 9 | 0 | +34.8% | 2 |
3y (49 dates with one): 10 of 52 cleared, 1 beat SPY; range +30.1% to +70.0%
1y range 10.0 40.1 excess 2y -19.1 17.0
drawdown -16.7 -12.7

## 2024 (49 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-06) | 46 | +16.6% | +1.8% to +36.9% | 2 | 4 | +17.8% | 40 |
| class RICH, legacy tier WATCHLIST (2024-07-12 to 2024-07-26) | 3 | +23.9% | +21.1% to +24.6% | 0 | 0 | +22.5% | 3 |
| FY23E $10.22 (last full year, FY22) (2024-01-05 to 2024-01-26) | 4 | +33.3% | +21.6% to +36.9% | 2 | 0 | +30.4% | 2 |
| FY24E $11.83 (last full year, FY23) (2024-02-01 to 2024-12-06) | 45 | +16.3% | +1.8% to +27.9% | 0 | 4 | +16.8% | 41 |
| latest print Q3 2023 (2024-01-05 to 2024-01-26) | 4 | +33.3% | +21.6% to +36.9% | 2 | 0 | +30.4% | 2 |
| latest print Q4 2023 (2024-02-01 to 2024-04-26) | 13 | +9.7% | +1.8% to +18.2% | 0 | 0 | +18.5% | 13 |
| latest print Q1 2024 (2024-05-02 to 2024-07-26) | 13 | +11.9% | +8.7% to +24.6% | 0 | 0 | +21.4% | 13 |
| latest print Q2 2024 (2024-08-01 to 2024-10-25) | 13 | +22.8% | +12.2% to +25.8% | 0 | 0 | +9.0% | 13 |
| latest print Q3 2024 (2024-11-01 to 2024-12-06) | 6 | +26.9% | +21.4% to +27.9% | 0 | 4 | +4.3% | 2 |
3y: none yet
1y range 3.2 31.8 excess 2y -34.7 5.4
drawdown -21.3 -16.7

## 2025 (0 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|

## 2026 (0 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|

landing {'BULL': 122, 'BASE': 31}
no 2-year horizon yet: 105 ['2024-12-13'] ['2026-12-11']
