# BAS 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "BAS"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/BAS.json`, `retro/build_bas.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/bas/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in;
"call held" is `call_check_2y`). The benchmark is SPY in dollars, so the excess returns mix the euro-dollar rate into the comparison (the
open BMW question). `SERIES.md` prints "$" before euro prices. Weekly dates overlap heavily: 105 dates are far fewer independent observations.

## What happened, in one paragraph

On the split basis the share fell from €51.09 (2008-01-04) to a €20.74 weekly close on 2009-03-06 and ended 2009 at €43.46. Over two years, dividends
in, the 52 dates of 2008 returned -5.0% to +181.6% and the 53 of 2009 +26.0% to +209.8%. All 105 dates beat SPY; 65 cleared the 15%/yr hurdle
(15 in 2008, 50 in 2009). The call check held on 81 of 105: every one of the 80 CHEAP dates, one of the 6 FAIR, and none of the 19 RICH.

## Observations (hypotheses)

1. **CHEAP held on 80 of 80, but the first eight months earned little.** Dates to 2008-09-12 beat SPY without clearing the hurdle, and the worst drawdown was
   62%. The call was right against the index and early by most of a year.
2. **Every RICH call was wrong.** The 19 RICH dates returned +29.3% to +126.5% over two years. They rest on BASE, which carried the trough quarters'
   sales decline forward (EPS -17% to -23% a year for two years) from an EPS that had already fallen (2008's €3.13).
   Hypothesis: for a cyclical, extrapolating the latest quarter's year-on-year sales change flips the class just as the comparison base is about to ease. Test it on other cyclicals.
3. **The legacy tier disagreed and did better there.** It said BUY on 15 of the 19 RICH dates, and all 15 cleared the hurdle. Ratio B rests on BULL and BEAR, which the
   trough quarter does not move.
4. **The adjusted EPS would have looked better, for a reason that proves nothing.** At €3.85 for 2008, 23 of the 25 RICH and FAIR dates turn CHEAP. That call was
   made on the existing rule before any outcome, and it stays.
5. **One cycle.** The whole range is one fall and one recovery; the last date's strong outcome is the same recovery as the first.

## Tables

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier WATCHLIST (2008-01-04 to 2008-01-11) | 2 | -4.6% | -5.0% to -4.6% | 0 | 2 | -35.8% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-18 to 2008-02-15) | 3 | +3.1% | +0.5% to +3.8% | 0 | 3 | -24.7% | 3 |
| class CHEAP, legacy tier BUY (2008-01-25 to 2008-12-23) | 47 | +17.0% | -3.5% to +181.6% | 15 | 47 | -0.3% | 47 |
| FY07E €6.37 (2008-01-04 to 2008-02-15) | 7 | +3.1% | -5.0% to +4.6% | 0 | 7 | -24.7% | 7 |
| FY08E €8.32 (2008-02-22 to 2008-06-20) | 18 | +8.1% | -3.5% to +15.8% | 0 | 18 | -16.8% | 18 |
| FY08E €4.16 (2008-06-27 to 2008-12-23) | 27 | +44.6% | +12.5% to +181.6% | 15 | 27 | +22.6% | 27 |
| latest print Q3 2007 (2008-01-04 to 2008-02-15) | 7 | +3.1% | -5.0% to +4.6% | 0 | 7 | -24.7% | 7 |
| latest print Q4 2007 (2008-02-22 to 2008-04-18) | 9 | +14.3% | +6.7% to +15.8% | 0 | 9 | -17.3% | 9 |
| latest print Q1 2008 (2008-04-25 to 2008-07-25) | 14 | +10.4% | -3.5% to +21.8% | 0 | 14 | -14.3% | 14 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | +25.2% | +16.0% to +152.1% | 6 | 13 | +12.5% | 13 |
| latest print Q3 2008 (2008-10-31 to 2008-12-23) | 9 | +147.1% | +114.5% to +181.6% | 9 | 9 | +79.7% | 9 |

3y (52 dates with one): 29 of 52 cleared, 52 beat SPY; range +25.5% to +167.2%

1y range -45.5 93.9 excess 2y 9.7 133.0

drawdown -61.9 -25.8

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-11-06) | 28 | +151.0% | +47.1% to +209.8% | 28 | 28 | +96.3% | 28 |
| class RICH, legacy tier BUY (2009-06-05 to 2009-10-09) | 15 | +46.4% | +32.9% to +126.5% | 15 | 15 | +65.2% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-10-16 to 2009-10-23) | 2 | +40.1% | +39.7% to +40.1% | 2 | 2 | +48.8% | 0 |
| class FAIR, legacy tier ACCUMULATE (2009-11-13 to 2009-12-11) | 5 | +34.5% | +26.0% to +39.6% | 4 | 5 | +42.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2009-12-18 to 2009-12-18) | 1 | +29.4% | +29.4% to +29.4% | 0 | 1 | +33.4% | 1 |
| class RICH, legacy tier WATCHLIST (2009-12-23 to 2009-12-30) | 2 | +33.0% | +29.3% to +33.0% | 1 | 2 | +31.3% | 0 |
| FY08E €4.16 (2009-01-02 to 2009-02-20) | 8 | +157.7% | +127.1% to +199.9% | 8 | 8 | +100.2% | 8 |
| FY09E €3.13 (2009-02-27 to 2009-12-30) | 45 | +90.9% | +26.0% to +209.8% | 42 | 45 | +66.5% | 21 |
| latest print Q3 2008 (2009-01-02 to 2009-02-20) | 8 | +157.7% | +127.1% to +199.9% | 8 | 8 | +100.2% | 8 |
| latest print Q4 2008 (2009-02-27 to 2009-04-30) | 10 | +155.7% | +149.4% to +209.8% | 10 | 10 | +107.0% | 10 |
| latest print Q1 2009 (2009-05-05 to 2009-07-24) | 12 | +131.5% | +105.5% to +161.3% | 12 | 12 | +81.3% | 8 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +42.4% | +32.9% to +90.9% | 13 | 13 | +61.0% | 0 |
| latest print Q3 2009 (2009-10-30 to 2009-12-30) | 10 | +34.5% | +26.0% to +61.3% | 7 | 10 | +42.4% | 3 |

3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +75.9% to +229.2%

1y range 18.3 117.2 excess 2y 12.1 120.4

drawdown -37.1 -16.1

# BAS 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "BAS 2010-2013"). The same limits apply
as above: hypotheses only, never inputs. Tables: `python3 retro/generators/bas/findings_tables.py 2010,2011,2012,2013`.

## What happened, in one paragraph

The share rose from €44.02 (2010-01-08) to €77.49 (2013-12-30), with a fall in the summer of 2011. Over two years, dividends in, the 52 dates of 2010 returned +20.3% to +66.3%,
those of 2011 +6.8% to +75.3%, those of 2012 +3.4% to +71.3% and the 53 of 2013 -1.9% to +49.2%. 101 of the 209 cleared the 15%/yr hurdle and 102 beat SPY (in dollars). The call check
held on 98: 52 of 103 CHEAP dates, 23 of 31 FAIR and 23 of 75 RICH.

## Observations (hypotheses)

1. **The class did not sort the returns.** The median two-year return was +30.6% for CHEAP, +30.0% for FAIR and +31.9% for RICH. In this range the label alone had no use as a ranking.
2. **RICH failed after the trough and held at the top.** On 45 dates of 2010 it rested on the crisis year's €1.54 (28x to 40x), and only one call held; all 7 in early 2011 failed too. In 2013 the same
   label rested on ordinary earnings (€5.25 to €5.31), and all 22 held. Hypothesis: a RICH call on trough earnings says little; look at whether the standing EPS is a depressed year
   before acting on it. Test it on other cyclicals.
3. **CHEAP worked after a price fall, not on record earnings alone.** Dates on the Q2 and Q3 2011 prints (after the summer fall) held on 27 of 29, and those on the Q1 2012 print on 12 of 12. Dates on the
   Q4 2010 and Q1 2011 prints, near the price high with record earnings, held on 6 of 22. Those on the Q3 2012 print held on 0 of 18. Hypothesis: for a cyclical, CHEAP at peak earnings needs a price that has already fallen.
4. **BUY did better than ACCUMULATE among the CHEAP dates:** 42 of 60 held against 9 of 41 (and 1 of 2 WATCHLIST). Ratio B carried information that the class did not.
5. **The adjusted EPS would have changed 68 classes,** many of them the failed RICH dates of 2010. As in 2008-2009, that proves nothing: the call follows a rule set before any outcome, and it stays.
6. **One recovery and one plateau.** The dates overlap heavily, so these are a handful of independent observations.

## Tables

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2010-01-08 to 2010-01-08) | 1 | +35.9% | +35.9% to +35.9% | 1 | 1 | +29.5% | 0 |
| class FAIR, legacy tier ACCUMULATE (2010-01-15 to 2010-02-12) | 5 | +56.2% | +48.0% to +65.4% | 5 | 5 | +41.0% | 0 |
| class FAIR, legacy tier WATCHLIST (2010-02-19 to 2010-02-19) | 1 | +59.0% | +59.0% to +59.0% | 1 | 1 | +36.1% | 0 |
| class RICH, legacy tier AVOID (2010-02-26 to 2010-12-30) | 45 | +43.5% | +20.3% to +66.3% | 31 | 43 | +24.8% | 1 |
| FY09E €3.13 (2010-01-08 to 2010-02-19) | 7 | +56.2% | +35.9% to +65.4% | 7 | 7 | +38.5% | 0 |
| FY10E €1.54 (2010-02-26 to 2010-12-30) | 45 | +43.5% | +20.3% to +66.3% | 31 | 43 | +24.8% | 1 |
| latest print Q3 2009 (2010-01-08 to 2010-02-19) | 7 | +56.2% | +35.9% to +65.4% | 7 | 7 | +38.5% | 0 |
| latest print Q4 2009 (2010-02-26 to 2010-04-23) | 9 | +56.8% | +41.5% to +66.3% | 9 | 9 | +28.1% | 0 |
| latest print Q1 2010 (2010-04-30 to 2010-07-23) | 13 | +36.1% | +24.4% to +55.3% | 9 | 11 | +29.4% | 1 |
| latest print Q2 2010 (2010-07-30 to 2010-10-22) | 13 | +53.9% | +32.4% to +60.7% | 13 | 13 | +25.0% | 0 |
| latest print Q3 2010 (2010-10-29 to 2010-12-30) | 10 | +24.5% | +20.3% to +30.6% | 0 | 10 | +4.2% | 0 |

3y (52 dates with one): 43 of 52 cleared, 42 beat SPY; range +34.1% to +102.5%

1y range -15.3 66.9 excess 2y -2.1 38.3

drawdown -37.1 -37.1


### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-02-18) | 7 | +33.7% | +23.7% to +42.6% | 5 | 7 | +10.0% | 0 |
| class CHEAP, legacy tier BUY (2011-02-25 to 2011-12-23) | 24 | +54.7% | +25.8% to +75.3% | 20 | 21 | +38.4% | 23 |
| class CHEAP, legacy tier ACCUMULATE (2011-04-01 to 2011-12-30) | 21 | +17.4% | +6.8% to +55.7% | 4 | 4 | +4.7% | 4 |
| FY10E €1.54 (2011-01-07 to 2011-02-18) | 7 | +33.7% | +23.7% to +42.6% | 5 | 7 | +10.0% | 0 |
| FY11E €4.96 (2011-02-25 to 2011-12-30) | 45 | +33.9% | +6.8% to +75.3% | 24 | 25 | +15.0% | 27 |
| latest print Q3 2010 (2011-01-07 to 2011-02-18) | 7 | +33.7% | +23.7% to +42.6% | 5 | 7 | +10.0% | 0 |
| latest print Q4 2010 (2011-02-25 to 2011-05-06) | 11 | +18.0% | +6.8% to +40.5% | 3 | 5 | +4.7% | 5 |
| latest print Q1 2011 (2011-05-10 to 2011-07-22) | 11 | +19.0% | +8.5% to +29.6% | 0 | 1 | +5.2% | 1 |
| latest print Q2 2011 (2011-07-29 to 2011-10-21) | 13 | +54.5% | +13.3% to +74.8% | 11 | 9 | +42.7% | 11 |
| latest print Q3 2011 (2011-10-28 to 2011-12-30) | 10 | +55.7% | +46.9% to +75.3% | 10 | 10 | +37.6% | 10 |

3y (52 dates with one): 15 of 52 cleared, 12 beat SPY; range +29.8% to +93.0%

1y range -15.7 59.0 excess 2y -21.7 20.7

drawdown -37.1 -23.7


### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2012-01-06 to 2012-12-28) | 13 | +17.0% | +3.4% to +45.8% | 5 | 1 | +16.5% | 5 |
| class CHEAP, legacy tier WATCHLIST (2012-02-03 to 2012-02-03) | 1 | +35.5% | +35.5% to +35.5% | 1 | 1 | +18.1% | 1 |
| class FAIR, legacy tier WATCHLIST (2012-02-17 to 2012-02-24) | 2 | +38.6% | +36.6% to +38.6% | 2 | 0 | +15.5% | 2 |
| class CHEAP, legacy tier BUY (2012-02-28 to 2012-11-16) | 36 | +33.1% | +11.6% to +71.3% | 19 | 12 | +25.5% | 19 |
| FY11E €4.96 (2012-01-06 to 2012-02-24) | 8 | +38.6% | +35.5% to +45.8% | 8 | 2 | +20.2% | 8 |
| FY12E €6.74 (2012-02-28 to 2012-12-28) | 44 | +30.4% | +3.4% to +71.3% | 19 | 12 | +22.8% | 19 |
| latest print Q3 2011 (2012-01-06 to 2012-02-24) | 8 | +38.6% | +35.5% to +45.8% | 8 | 2 | +20.2% | 8 |
| latest print Q4 2011 (2012-02-28 to 2012-04-27) | 9 | +30.4% | +20.7% to +35.3% | 4 | 0 | +12.2% | 4 |
| latest print Q1 2012 (2012-05-02 to 2012-07-20) | 12 | +62.4% | +41.3% to +71.3% | 12 | 12 | +36.2% | 12 |
| latest print Q2 2012 (2012-07-27 to 2012-10-19) | 13 | +28.9% | +11.6% to +45.4% | 3 | 0 | +22.8% | 3 |
| latest print Q3 2012 (2012-10-26 to 2012-12-28) | 10 | +16.1% | +3.4% to +19.1% | 0 | 0 | +16.0% | 0 |

3y (52 dates with one): 16 of 52 cleared, 6 beat SPY; range +5.6% to +71.4%

1y range 2.9 44.0 excess 2y -46.7 19.3

drawdown -24.9 -14.6


### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2013-01-04 to 2013-02-22) | 7 | +8.6% | +3.4% to +25.2% | 0 | 0 | +7.5% | 0 |
| class CHEAP, legacy tier WATCHLIST (2013-02-01 to 2013-02-01) | 1 | +11.8% | +11.8% to +11.8% | 0 | 0 | +2.1% | 0 |
| class FAIR, legacy tier WATCHLIST (2013-02-28 to 2013-10-04) | 23 | +27.6% | +2.0% to +49.2% | 7 | 6 | +15.1% | 21 |
| class RICH, legacy tier AVOID (2013-03-15 to 2013-12-30) | 22 | +8.5% | -1.9% to +27.6% | 0 | 0 | +6.1% | 22 |
| FY12E €6.74 (2013-01-04 to 2013-02-22) | 8 | +11.8% | +3.4% to +25.2% | 0 | 0 | +7.5% | 0 |
| FY13E €5.31 (2013-02-28 to 2013-03-22) | 4 | +27.6% | +26.0% to +37.9% | 1 | 0 | +7.5% | 3 |
| FY13E €5.25 (2013-03-28 to 2013-12-30) | 41 | +19.2% | -1.9% to +49.2% | 6 | 6 | +9.6% | 40 |
| latest print Q3 2012 (2013-01-04 to 2013-02-22) | 8 | +11.8% | +3.4% to +25.2% | 0 | 0 | +7.5% | 0 |
| latest print Q4 2012 (2013-02-28 to 2013-04-26) | 9 | +37.9% | +26.0% to +49.2% | 6 | 4 | +10.5% | 8 |
| latest print Q1 2013 (2013-04-30 to 2013-07-19) | 12 | +27.2% | +19.2% to +30.0% | 0 | 0 | +12.2% | 12 |
| latest print Q2 2013 (2013-07-26 to 2013-10-25) | 14 | +9.6% | +1.2% to +33.9% | 1 | 2 | +15.1% | 13 |
| latest print Q3 2013 (2013-10-29 to 2013-12-30) | 10 | +2.9% | -1.9% to +9.2% | 0 | 0 | +3.6% | 10 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -9.6% to +28.2%

1y range -7.9 34.0 excess 2y -41.8 12.2

drawdown -32.0 -24.9
