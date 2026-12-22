# SNW 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "SNW"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/SNW.json`, `retro/build_snw.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/snw/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in;
"call held" is `call_check_2y`). The benchmark is SPY in dollars, as for BMW and IBE, so the excess returns mix the euro-dollar rate
into the comparison (an open question for the owner; nothing here adjusts for it). `SERIES.md` prints "$" before euro prices (the
shared table's fixed sign). Weekly dates overlap heavily: 105 dates are far fewer independent observations.

## What happened, in one paragraph

The share fell from €65.47 (2008-01-11) to the high €30s and low €40s in October 2008 to mid-2009, and ended 2009 at €55.06. The models
said CHEAP on all 105 dates. Over two years, dividends in, the 52 dates of 2008 returned -7.8% to +41.2% (median +15.0%) and the 53 of
2009 +2.5% to +46.5%. The call check held on 54 of 105: 41 of 52 in 2008 and 13 of 53 in 2009. Only 15 dates cleared the 15%/yr hurdle
(2 in 2008, 13 in 2009); 40 beat SPY, all in 2008, and none in 2009.

## Observations (hypotheses)

1. **The calls that held in 2008 held mostly by falling less than SPY.** 40 of the 52 dates beat SPY but only 2 cleared the hurdle. A
   "CHEAP" that beats a falling index and still earns about 7% a year is a weaker result than the hit count suggests.
2. **The 2009 calls paid only near the lows.** All 13 that held are dates between the Q4 2008 print and July 2009; from the Q2 2009 print
   on, none did (+2.5% to +25.8%). The class did not separate them, because it was CHEAP throughout.
3. **A median built on acquisition-depressed EPS keeps a stock cheap.** 2005's €1.68 puts multiples of 33-45x in every window. Before any
   outcome, taking 2005 (with 2004) out moved 24 classes to RICH or FAIR. Hypothesis: where a large acquisition's charges sit in an early
   year, the own-history multiple overstates what is normal. Test it elsewhere; the frozen rule stays.
4. **The scenarios sat too high.** At two years 60 dates landed nearest BASE and 45 nearest BEAR, none nearest BULL or XBULL, though BASE
   already assumed falling EPS (the Aventis share issue read as a negative buyback).
5. **The legacy tier's only move, to ACCUMULATE on the last 3 dates, came before weak returns** (+6.6% to +12.0%). Three adjacent
   weeks are no evidence.
6. The adjusted-EPS basis would have changed no class here, so this range says nothing about which EPS basis works better.

## Tables

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-24) | 52 | +15.0% | -7.8% to +41.2% | 2 | 40 | +6.7% | 41 |
| FY07E €2.95 (2008-01-04 to 2008-02-08) | 6 | +4.4% | -7.8% to +10.8% | 0 | 6 | -14.8% | 6 |
| FY08E €3.91 (2008-02-13 to 2008-02-29) | 3 | +13.1% | +7.0% to +18.9% | 0 | 3 | -7.2% | 3 |
| FY08E €3.89 (2008-03-07 to 2008-12-24) | 43 | +17.7% | -1.1% to +41.2% | 2 | 31 | +7.8% | 32 |
| latest print Q3 2007 (2008-01-04 to 2008-02-08) | 6 | +4.4% | -7.8% to +10.8% | 0 | 6 | -14.8% | 6 |
| latest print Q4 2007 (2008-02-13 to 2008-04-25) | 11 | +20.3% | +7.0% to +31.7% | 0 | 11 | +2.0% | 11 |
| latest print Q1 2008 (2008-05-02 to 2008-07-25) | 13 | +15.0% | +6.2% to +30.7% | 0 | 13 | +12.4% | 13 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | +7.9% | -1.1% to +41.2% | 1 | 10 | +7.8% | 10 |
| latest print Q3 2008 (2008-10-31 to 2008-12-24) | 9 | +21.1% | +10.8% to +40.7% | 1 | 0 | +14.8% | 1 |

3y (52 dates with one): 0 of 52 cleared, 38 beat SPY; range -14.3% to +50.7%

1y range -24.5 41.1 excess 2y -33.5 42.2

drawdown -43.0 -22.7

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-11) | 50 | +18.3% | +2.5% to +46.5% | 13 | 0 | +8.3% | 13 |
| class CHEAP, legacy tier ACCUMULATE (2009-12-18 to 2009-12-31) | 3 | +8.8% | +6.6% to +12.0% | 0 | 0 | -7.0% | 0 |
| FY08E €3.89 (2009-01-02 to 2009-02-06) | 6 | +16.9% | +14.0% to +23.1% | 0 | 0 | +8.3% | 0 |
| FY09E €2.94 (2009-02-12 to 2009-12-31) | 47 | +18.1% | +2.5% to +46.5% | 13 | 0 | +8.0% | 13 |
| latest print Q3 2008 (2009-01-02 to 2009-02-06) | 6 | +16.9% | +14.0% to +23.1% | 0 | 0 | +8.3% | 0 |
| latest print Q4 2008 (2009-02-12 to 2009-04-24) | 11 | +32.6% | +17.0% to +40.9% | 7 | 0 | +19.0% | 7 |
| latest print Q1 2009 (2009-04-30 to 2009-07-24) | 13 | +31.1% | +18.1% to +46.5% | 6 | 0 | +11.4% | 6 |
| latest print Q2 2009 (2009-07-30 to 2009-10-23) | 13 | +9.7% | +2.5% to +25.8% | 0 | 0 | +5.3% | 0 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +8.8% | +3.8% to +15.0% | 0 | 0 | -0.8% | 0 |

3y (53 dates with one): 20 of 53 cleared, 27 beat SPY; range +28.9% to +65.4%

# SNW 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 209 models of 2010-2013 were built, validated, firewalled, committed and pushed. The
limits at the top of this file apply: hypotheses only, never inputs; SPY is in dollars; weekly dates overlap heavily, and here they hold
about two independent episodes (a cheap spell to October 2012, an expensive one after).
Tables: `python3 retro/generators/snw/findings_tables.py 2010,2011,2012,2013`.

## What happened, in one paragraph

The share moved between €44.57 (2010-07-30) and the mid-50s until 2012, reached €85.13 on 2013-05-10 and ended 2013 at €77.12. The models said
CHEAP on 138 dates, FAIR on 2 and RICH on 69, 63 of them from 2012-10-26 on. The call check held on 160 of 209:

| Class | Dates | Median 2-yr return | Range | Cleared 15%/yr hurdle | Beat SPY | Call held | Median 3-yr return |
|---|---|---|---|---|---|---|---|
| CHEAP | 138 | +46.0% | +10.6% to +74.3% | 107 | 89 | 110 | +66.6% |
| FAIR | 2 | +9.9% | +6.5% to +9.9% | 0 | 0 | 2 | +46.1% |
| RICH | 69 | +22.8% | +8.0% to +64.6% | 7 | 21 | 48 | +7.7% |

## Observations (hypotheses)

1. **The class separated returns.** CHEAP's median was twice RICH's at two years and far above it at three, and the switch of October 2012 came
   within two weeks of the last run of dates to clear the hurdle; one later date did (2013-08-02). It is one switch in one stock, so it counts as one observation.
2. **RICH did not mean a loss.** All 69 RICH dates made money over two years. RICH read as "will not earn 15% a year" held; read as "will
   fall" it did not. At three years the 53 dates of 2013 returned -7.3% to +19.8%.
3. **The short RICH spells of 2011 were wrong.** All 6 (May and July) returned +53.7% to +64.6%, like the CHEAP weeks beside them. They came from a
   BASE growth of a single weak quarter (Q1 2011, -5.2%, against A/H1N1 vaccine sales a year earlier), and the pre-outcome sensitivities
   had them flip on small changes. Hypothesis: a class that changes for a few weeks on one input is noise.
4. **Early 2010 was a CHEAP call that failed.** None of the 14 CHEAP dates to 2010-04-23 held (+10.6% to +17.7%), and the models had no signal for it.
5. **The legacy tier lagged the class.** It said BUY on 14 RICH dates: the 6 of 2011 did well, the 8 of late 2012 returned +13.9% to +31.9%
   and none cleared the hurdle. AVOID (30 dates) returned a median +18.9%, no worse than ACCUMULATE's +18.6% in early 2013.
6. **2005 in the window mattered, and here it mostly helped.** Without it 67 of the 138 CHEAP dates would have been RICH or FAIR, and as
   110 of the 138 held, at least 39 of those 67 did. In 2008-2009 the same
   high median looked like a flaw (observation 3 above). The two ranges point opposite ways, so neither supports changing the rule.
7. **Landing.** 165 dates landed nearest BASE, 42 nearest BULL and 2 nearest BEAR. The BULL landings are all RICH dates, whose scenarios
   were built on falling EPS.

## Tables, 2010-2013

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2010-01-08 to 2010-01-15) | 2 | +9.9% | +6.5% to +9.9% | 0 | 0 | -7.8% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2010-01-22 to 2010-01-29) | 2 | +13.3% | +10.6% to +13.3% | 0 | 0 | -3.7% | 0 |
| class CHEAP, legacy tier BUY (2010-02-05 to 2010-12-30) | 48 | +43.2% | +10.8% to +61.7% | 27 | 30 | +14.0% | 30 |
| FY09E €2.94 (2010-01-08 to 2010-02-05) | 5 | +10.6% | +6.5% to +17.7% | 0 | 0 | -5.7% | 2 |
| FY10E €4.03 (2010-02-11 to 2010-12-30) | 47 | +43.2% | +10.8% to +61.7% | 27 | 30 | +14.0% | 30 |
| latest print Q3 2009 (2010-01-08 to 2010-02-05) | 5 | +10.6% | +6.5% to +17.7% | 0 | 0 | -5.7% | 2 |
| latest print Q4 2009 (2010-02-11 to 2010-04-23) | 11 | +12.9% | +10.8% to +16.5% | 0 | 0 | -4.2% | 0 |
| latest print Q1 2010 (2010-04-30 to 2010-07-23) | 13 | +25.5% | +20.3% to +46.3% | 4 | 7 | +9.1% | 7 |
| latest print Q2 2010 (2010-07-30 to 2010-10-22) | 13 | +52.7% | +43.2% to +61.7% | 13 | 13 | +18.8% | 13 |
| latest print Q3 2010 (2010-10-29 to 2010-12-30) | 10 | +54.9% | +43.6% to +57.4% | 10 | 10 | +24.4% | 10 |

3y (52 dates with one): 41 of 52 cleared, 52 beat SPY; range +40.2% to +98.8%.

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 46 | +63.1% | +44.0% to +74.3% | 46 | 42 | +38.2% | 46 |
| class RICH, legacy tier BUY (2011-05-06 to 2011-07-22) | 6 | +55.2% | +53.7% to +64.6% | 6 | 6 | +30.9% | 0 |
| FY10E €4.03 (2011-01-07 to 2011-02-04) | 5 | +52.6% | +48.8% to +59.0% | 5 | 5 | +24.7% | 5 |
| FY11E €4.19 (2011-02-10 to 2011-02-25) | 3 | +52.2% | +47.3% to +56.2% | 3 | 3 | +26.2% | 3 |
| FY11E €4.18 (2011-03-04 to 2011-12-30) | 44 | +63.5% | +44.0% to +74.3% | 44 | 40 | +38.5% | 38 |
| latest print Q3 2010 (2011-01-07 to 2011-02-04) | 5 | +52.6% | +48.8% to +59.0% | 5 | 5 | +24.7% | 5 |
| latest print Q4 2010 (2011-02-10 to 2011-04-21) | 11 | +63.4% | +47.3% to +72.0% | 11 | 11 | +29.2% | 11 |
| latest print Q1 2011 (2011-04-29 to 2011-07-22) | 13 | +64.6% | +53.7% to +68.3% | 13 | 13 | +30.9% | 7 |
| latest print Q2 2011 (2011-07-29 to 2011-10-28) | 14 | +63.1% | +54.6% to +74.3% | 14 | 14 | +52.6% | 14 |
| latest print Q3 2011 (2011-11-04 to 2011-12-30) | 9 | +59.6% | +44.0% to +74.1% | 9 | 5 | +48.3% | 9 |

3y (52 dates with one): 49 of 52 cleared, 38 beat SPY; range +46.6% to +103.5%.

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-10-19) | 42 | +39.5% | +23.8% to +57.0% | 34 | 17 | +32.4% | 34 |
| class RICH, legacy tier BUY (2012-10-26 to 2012-12-28) | 8 | +17.6% | +13.9% to +31.9% | 0 | 0 | +12.9% | 8 |
| class RICH, legacy tier ACCUMULATE (2012-12-14 to 2012-12-21) | 2 | +12.0% | +8.9% to +12.0% | 0 | 0 | +8.0% | 2 |
| FY11E €4.18 (2012-01-06 to 2012-02-03) | 5 | +41.4% | +39.0% to +45.7% | 5 | 2 | +38.1% | 5 |
| FY12E €4.31 (2012-02-09 to 2012-03-02) | 4 | +40.8% | +35.7% to +42.2% | 4 | 2 | +37.1% | 4 |
| FY12E €4.29 (2012-03-09 to 2012-12-28) | 43 | +36.6% | +8.9% to +57.0% | 25 | 13 | +16.8% | 35 |
| latest print Q3 2011 (2012-01-06 to 2012-02-03) | 5 | +41.4% | +39.0% to +45.7% | 5 | 2 | +38.1% | 5 |
| latest print Q4 2011 (2012-02-09 to 2012-04-20) | 11 | +39.5% | +29.4% to +44.3% | 10 | 7 | +35.6% | 10 |
| latest print Q1 2012 (2012-04-27 to 2012-07-20) | 13 | +44.7% | +30.6% to +57.0% | 12 | 8 | +32.2% | 12 |
| latest print Q2 2012 (2012-07-27 to 2012-10-19) | 13 | +33.6% | +23.8% to +41.6% | 7 | 0 | +13.8% | 7 |
| latest print Q3 2012 (2012-10-26 to 2012-12-28) | 10 | +14.6% | +8.9% to +31.9% | 0 | 0 | +12.0% | 10 |

3y (52 dates with one): 32 of 52 cleared, 29 beat SPY; range +15.8% to +93.9%.

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2013-01-04 to 2013-02-01) | 5 | +18.6% | +9.0% to +22.0% | 0 | 0 | +6.3% | 5 |
| class RICH, legacy tier WATCHLIST (2013-02-08 to 2013-12-13) | 18 | +25.7% | +14.2% to +31.2% | 0 | 10 | +15.4% | 8 |
| class RICH, legacy tier AVOID (2013-03-22 to 2013-12-31) | 30 | +18.9% | +8.0% to +35.7% | 1 | 5 | +6.2% | 25 |
| FY12E €4.29 (2013-01-04 to 2013-02-01) | 5 | +18.6% | +9.0% to +22.0% | 0 | 0 | +6.3% | 5 |
| FY13E €3.76 (2013-02-08 to 2013-03-01) | 4 | +29.1% | +27.6% to +31.2% | 0 | 0 | +9.2% | 4 |
| FY13E €3.74 (2013-03-08 to 2013-12-31) | 44 | +23.3% | +8.0% to +35.7% | 1 | 15 | +9.7% | 29 |
| latest print Q3 2012 (2013-01-04 to 2013-02-01) | 5 | +18.6% | +9.0% to +22.0% | 0 | 0 | +6.3% | 5 |
| latest print Q4 2012 (2013-02-08 to 2013-04-26) | 12 | +28.0% | +22.7% to +31.2% | 0 | 0 | +4.3% | 12 |
| latest print Q1 2013 (2013-05-03 to 2013-07-26) | 13 | +17.9% | +10.9% to +31.6% | 0 | 2 | +3.5% | 11 |
| latest print Q2 2013 (2013-08-02 to 2013-10-25) | 13 | +28.2% | +21.4% to +35.7% | 1 | 12 | +15.4% | 1 |
| latest print Q3 2013 (2013-10-31 to 2013-12-31) | 10 | +14.2% | +8.0% to +24.1% | 0 | 1 | +14.3% | 9 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -7.3% to +19.8%.
