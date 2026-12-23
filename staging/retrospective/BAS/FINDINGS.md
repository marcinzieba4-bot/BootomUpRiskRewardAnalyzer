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

# BAS 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "BAS 2014-2017"). The same limits apply
as above: hypotheses only, never inputs. Tables: `python3 retro/generators/bas/findings_tables.py 2014,2015,2016,2017`.

## What happened, in one paragraph

The share went from €76.57 (2014-01-03) to €91.74 (2017-12-29), with a high of €96.72 on 2015-04-10 and a low of €57.85 on 2016-02-12 (weekly closes). Over two years, dividends in, the 52 dates of
2014 returned -23.2% to +34.3%, the 53 of 2015 +1.8% to +44.9%, the 52 of 2016 -24.7% to +65.4% and the 52 of 2017 -24.5% to -9.6%. 36 of the 209 cleared the 15%/yr hurdle and 44 beat SPY (in
dollars). The call check held on 163: 156 of 201 RICH dates and 7 of 8 FAIR.

## Observations (hypotheses)

1. **RICH held on 156 of 201 (78%), but it was almost the only label.** A class given on 96% of the dates cannot time anything. What it did say, that BASF at 12x to 22x earnings would not earn 15% a year,
   was right for most of the range and on all 52 dates of 2017.
2. **The failures cluster after price falls.** All 45 failed RICH dates lie between 2014-10-02 and 2016-06-24, on the prints from Q2 2014 to Q1 2016. All 9 dates on the Q3 2014 print failed, and 8 of the
   10 on the Q3 2015 print. The multiple there stood at the 50th to 86th percentile of its own range (median 68th), against a median of the 89th for the RICH dates that held. Hypothesis: RICH near the median multiple
   is a weak call, and RICH at the top of the range (2017: 18x to 22x) a strong one.
   Test it on other tickers with the P/E percentile, not the label.
3. **The 8 FAIR dates of January and February 2016 were the best of the range** (median +61% over two years, all 8 cleared the hurdle). The only change of class in four years marked the low. That is one episode.
4. **The label turned back to RICH within days of the low.** The Report 2015 cut the standing EPS from €5.61 to €4.34 on 2016-02-29, and the next 9 dates returned +27.5% to +46.4%. This is the trough-earnings
   pattern of 2009-2010 again, milder.
5. **The gas trading disposal did no harm to the classes.** BASE read -18% to -28% for a year for a reason that had little to do with earnings, yet no class depended on it, because the class followed the price against the
   BULL case. In another ticker the same input could mislead.
6. **Few independent observations.** One plateau, one fall, one recovery and one start of a decline; the weekly dates overlap heavily.

## Tables

### 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-12-23) | 52 | -7.0% | -23.2% to +34.3% | 2 | 13 | -6.2% | 39 |
| FY13E €5.25 (2014-01-03 to 2014-02-21) | 8 | -15.3% | -23.2% to -0.5% | 0 | 0 | -0.6% | 8 |
| FY14E €5.27 (2014-02-27 to 2014-12-23) | 44 | -1.0% | -19.0% to +34.3% | 2 | 13 | -7.9% | 31 |
| latest print Q3 2013 (2014-01-03 to 2014-02-21) | 8 | -15.3% | -23.2% to -0.5% | 0 | 0 | -0.6% | 8 |
| latest print Q4 2013 (2014-02-27 to 2014-05-02) | 10 | -7.7% | -19.0% to -6.6% | 0 | 0 | -6.6% | 10 |
| latest print Q1 2014 (2014-05-06 to 2014-07-18) | 11 | -12.2% | -16.2% to -7.2% | 0 | 0 | -17.0% | 11 |
| latest print Q2 2014 (2014-07-25 to 2014-10-24) | 14 | +2.7% | -3.6% to +26.5% | 0 | 4 | -8.3% | 10 |
| latest print Q3 2014 (2014-10-28 to 2014-12-23) | 9 | +26.2% | +15.8% to +34.3% | 2 | 9 | -0.5% | 0 |

3y (52 dates with one): 0 of 52 cleared, 13 beat SPY; range +4.6% to +50.5%

1y range -9.1 28.1 excess 2y -29.5 20.9

drawdown -41.4 -32.0

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-30) | 53 | +15.0% | +1.8% to +44.9% | 14 | 18 | +1.9% | 34 |
| FY14E €5.27 (2015-01-02 to 2015-02-27) | 9 | +20.8% | +9.0% to +37.1% | 2 | 5 | -8.1% | 4 |
| FY15E €5.61 (2015-03-03 to 2015-12-30) | 44 | +13.8% | +1.8% to +44.9% | 12 | 13 | +7.8% | 30 |
| latest print Q3 2014 (2015-01-02 to 2015-02-27) | 9 | +20.8% | +9.0% to +37.1% | 2 | 5 | -8.1% | 4 |
| latest print Q4 2014 (2015-03-03 to 2015-04-30) | 9 | +6.3% | +1.8% to +12.6% | 0 | 0 | -15.6% | 9 |
| latest print Q1 2015 (2015-05-05 to 2015-07-24) | 12 | +9.6% | +3.6% to +15.0% | 0 | 0 | -1.2% | 12 |
| latest print Q2 2015 (2015-07-28 to 2015-10-23) | 13 | +26.7% | +7.8% to +43.6% | 4 | 5 | +20.9% | 7 |
| latest print Q3 2015 (2015-10-29 to 2015-12-30) | 10 | +38.1% | +26.8% to +44.9% | 8 | 8 | +21.2% | 2 |

3y (53 dates with one): 0 of 53 cleared, 2 beat SPY; range -4.7% to +51.8%

1y range -31.9 29.1 excess 2y -15.7 22.4

drawdown -41.4 -19.8

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier AVOID (2016-01-08 to 2016-01-22) | 2 | +63.7% | +58.5% to +63.7% | 2 | 2 | +40.6% | 2 |
| class FAIR, legacy tier WATCHLIST (2016-01-15 to 2016-02-26) | 6 | +61.3% | +53.5% to +65.4% | 6 | 6 | +47.6% | 5 |
| class RICH, legacy tier AVOID (2016-03-01 to 2016-12-30) | 44 | +23.8% | -24.7% to +46.4% | 12 | 5 | +22.4% | 31 |
| FY15E €5.61 (2016-01-08 to 2016-02-26) | 8 | +61.3% | +53.5% to +65.4% | 8 | 8 | +45.3% | 7 |
| FY16E €4.34 (2016-03-01 to 2016-12-30) | 44 | +23.8% | -24.7% to +46.4% | 12 | 5 | +22.4% | 31 |
| latest print Q3 2015 (2016-01-08 to 2016-02-26) | 8 | +61.3% | +53.5% to +65.4% | 8 | 8 | +45.3% | 7 |
| latest print Q4 2015 (2016-03-01 to 2016-04-29) | 9 | +35.7% | +27.5% to +46.4% | 5 | 3 | +33.5% | 3 |
| latest print Q1 2016 (2016-05-03 to 2016-07-22) | 12 | +33.7% | +22.6% to +41.3% | 7 | 2 | +29.0% | 5 |
| latest print Q2 2016 (2016-07-29 to 2016-10-21) | 13 | +16.3% | -7.6% to +25.9% | 0 | 0 | +20.0% | 13 |
| latest print Q3 2016 (2016-10-28 to 2016-12-30) | 10 | -10.8% | -24.7% to -1.9% | 0 | 0 | +3.4% | 10 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -13.2% to +27.9%

1y range 7.3 58.1 excess 2y -44.0 16.0

drawdown -40.2 -15.1

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | -19.7% | -24.5% to -9.6% | 0 | 0 | -17.9% | 52 |
| FY16E €4.34 (2017-01-06 to 2017-02-24) | 8 | -20.7% | -22.5% to -18.3% | 0 | 0 | -12.8% | 8 |
| FY17E €4.42 (2017-02-28 to 2017-12-29) | 44 | -19.4% | -24.5% to -9.6% | 0 | 0 | -18.7% | 44 |
| latest print Q3 2016 (2017-01-06 to 2017-02-24) | 8 | -20.7% | -22.5% to -18.3% | 0 | 0 | -12.8% | 8 |
| latest print Q4 2016 (2017-02-28 to 2017-04-21) | 8 | -17.6% | -22.9% to -9.6% | 0 | 0 | -17.0% | 8 |
| latest print Q1 2017 (2017-04-28 to 2017-07-21) | 13 | -18.5% | -23.4% to -11.8% | 0 | 0 | -17.3% | 13 |
| latest print Q2 2017 (2017-07-28 to 2017-10-20) | 13 | -20.0% | -24.5% to -14.3% | 0 | 0 | -22.6% | 13 |
| latest print Q3 2017 (2017-10-26 to 2017-12-29) | 10 | -19.6% | -22.4% to -16.5% | 0 | 0 | -30.8% | 10 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -44.3% to -13.7%

1y range -32.5 12.0 excess 2y -47.2 -36.3

drawdown -42.5 -40.2

# BAS 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "BAS 2018-2021"). These are hypotheses for the live
model, to be tested on other tickers and periods; none may feed a fact sheet, a builder, the engine or any rule. Tables: `python3 retro/generators/bas/findings_tables.py 2018,2019,2020,2021`
(2-year total returns in euros, dividends in). The benchmark is SPY in dollars, so excess returns mix in the exchange rate. Weekly dates overlap heavily: 209 dates are far fewer independent observations.

## What happened, in one paragraph

The share fell from €94.85 (2018-01-05) to a €40.76 weekly close on 2020-04-03 and ended 2021 at €61.78. Over two years, dividends in, the dates of 2018 returned -46.5% to +18.7%, those of 2019 -5.3% to +31.7%,
those of 2020 -18.6% to +48.6% and those of 2021 -26.2% to -6.8%. No date beat SPY, and 6 cleared the 15%/yr hurdle, all between 2020-03-13 and 2020-05-15. The call check held on 145 of 209 dates:
138 of 144 RICH, 7 of 46 FAIR and none of 19 CHEAP.

## Observations (hypotheses)

1. **CHEAP failed on all 19 dates.** The 17 from October 2018 to February 2019 paid 10-11x the last full year's EPS (€6.62 on the first three, then €5.84) while quarterly earnings were turning down (Q3 2018 EBIT margin -363bp). They returned
   -13.2% to +18.7% over two years, positive at the median but far from the hurdle. A standing EPS after a peak year makes a cyclical look cheap; the reverse of 2009-2010, when it made the share look dear.
2. **The two CHEAP dates of late 2021** (-14.3% and -11.3%) rest on BASE compounding a +30.2% sales outlook for two years. That growth was mostly prices (+36% in Q3 2021). A sales figure that is price inflation
   may not be a volume or an earnings signal.
3. **RICH held on 138 of 144 dates, but its only failures are the best entries of the range:** six dates from 2020-03-13 to 2020-05-15 at €40.76-43.69, which cleared the hurdle. The multiple stood at the median of €2.72 there,
   and the class did not separate the crash low from the rest of 2020.
4. **FAIR was not a neutral call:** 23 dates of 2018 lost 8% to 43%; the 9 of 2019 gained 15% to 25%.
5. **The EPS basis was the largest call before outcomes (113-137 classes), and the total basis would have called many more dates CHEAP.** Since no date of the range beat SPY and few cleared the hurdle, those calls would mostly have failed too.
   This is an outcome-derived remark. It played no part in the choice, which was made and committed before, and it is no argument for the rule.
6. **The two themes going live in 2020 changed nothing:** neither EV nor ENERGY_TRANSITION had evidence in BASF's own words, and the class did not depend on them.
7. **All of this is one path.** A falling cyclical from a 2018 peak favours RICH and punishes CHEAP by construction.

## Tables

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-06-15) | 20 | -30.1% | -46.5% to -19.0% | 0 | 0 | -30.1% | 20 |
| class FAIR, legacy tier WATCHLIST (2018-03-23 to 2018-11-16) | 14 | -23.8% | -43.3% to -8.1% | 0 | 0 | -26.5% | 0 |
| class FAIR, legacy tier AVOID (2018-03-29 to 2018-07-27) | 9 | -30.9% | -42.5% to -28.7% | 0 | 0 | -29.3% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2018-10-12 to 2018-12-28) | 7 | +10.8% | -13.2% to +18.7% | 0 | 0 | -12.4% | 0 |
| class CHEAP, legacy tier WATCHLIST (2018-11-23 to 2018-11-30) | 2 | +5.4% | -1.2% to +5.4% | 0 | 0 | -16.9% | 0 |
| FY17E €4.42 (2018-01-05 to 2018-02-23) | 8 | -23.9% | -27.5% to -19.0% | 0 | 0 | -28.2% | 8 |
| FY18E €6.62 (2018-03-01 to 2018-10-26) | 35 | -30.4% | -46.5% to -11.3% | 0 | 0 | -28.8% | 12 |
| FY18E €5.84 (2018-10-30 to 2018-12-28) | 9 | +5.4% | -19.1% to +18.7% | 0 | 0 | -16.9% | 0 |
| latest print Q3 2017 (2018-01-05 to 2018-02-23) | 8 | -23.9% | -27.5% to -19.0% | 0 | 0 | -28.2% | 8 |
| latest print Q4 2017 (2018-03-01 to 2018-05-04) | 10 | -39.9% | -46.5% to -30.1% | 0 | 0 | -24.9% | 6 |
| latest print Q1 2018 (2018-05-08 to 2018-07-27) | 12 | -30.9% | -44.9% to -28.7% | 0 | 0 | -30.1% | 6 |
| latest print Q2 2018 (2018-07-31 to 2018-10-26) | 13 | -23.8% | -34.1% to -11.3% | 0 | 0 | -27.0% | 0 |
| latest print Q3 2018 (2018-10-30 to 2018-12-28) | 9 | +5.4% | -19.1% to +18.7% | 0 | 0 | -16.9% | 0 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -22.0% to +18.4%

1y range -30.3 19.1 excess 2y -57.7 -27.1

drawdown -56.5 -37.4

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier WATCHLIST (2019-01-04 to 2019-02-22) | 6 | +12.8% | +9.1% to +15.7% | 0 | 0 | -17.8% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2019-01-11 to 2019-02-08) | 2 | +18.1% | +17.5% to +18.1% | 0 | 0 | -14.6% | 0 |
| class RICH, legacy tier AVOID (2019-02-28 to 2019-12-27) | 27 | +6.9% | -5.3% to +19.1% | 0 | 0 | -5.8% | 27 |
| class FAIR, legacy tier WATCHLIST (2019-05-17 to 2019-07-19) | 9 | +22.1% | +15.3% to +24.9% | 0 | 0 | -1.7% | 0 |
| class RICH, legacy tier WATCHLIST (2019-07-26 to 2019-10-04) | 8 | +23.7% | +15.5% to +31.7% | 0 | 0 | +7.6% | 8 |
| FY18E €5.84 (2019-01-04 to 2019-02-22) | 8 | +13.0% | +9.1% to +18.1% | 0 | 0 | -17.3% | 0 |
| FY19E €4.29 (2019-02-28 to 2019-12-27) | 44 | +14.1% | -5.3% to +31.7% | 0 | 0 | -2.5% | 35 |
| latest print Q3 2018 (2019-01-04 to 2019-02-22) | 8 | +13.0% | +9.1% to +18.1% | 0 | 0 | -17.3% | 0 |
| latest print Q4 2018 (2019-02-28 to 2019-05-03) | 10 | +11.6% | +5.5% to +19.1% | 0 | 0 | -18.8% | 10 |
| latest print Q1 2019 (2019-05-07 to 2019-07-19) | 11 | +19.2% | +12.5% to +24.9% | 0 | 0 | -1.8% | 2 |
| latest print Q2 2019 (2019-07-26 to 2019-10-18) | 13 | +17.0% | +6.6% to +31.7% | 0 | 0 | +4.5% | 13 |
| latest print Q3 2019 (2019-10-25 to 2019-12-27) | 10 | -2.2% | -5.3% to +0.6% | 0 | 0 | -2.9% | 10 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -22.1% to +24.7%

1y range -36.7 11.5 excess 2y -58.8 -24.1

drawdown -47.6 -42.8

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-30) | 50 | +2.8% | -18.6% to +48.6% | 6 | 0 | +10.7% | 44 |
| class FAIR, legacy tier WATCHLIST (2020-01-31 to 2020-02-21) | 2 | +23.0% | +19.7% to +23.0% | 0 | 0 | +9.1% | 1 |
| class FAIR, legacy tier ACCUMULATE (2020-02-28 to 2020-02-28) | 1 | +24.1% | +24.1% to +24.1% | 0 | 0 | +24.6% | 0 |
| FY19E €4.29 (2020-01-03 to 2020-02-28) | 9 | +16.9% | +2.8% to +24.1% | 0 | 0 | +6.0% | 7 |
| FY20E €2.72 (2020-03-03 to 2020-12-30) | 44 | +1.1% | -18.6% to +48.6% | 6 | 0 | +13.1% | 38 |
| latest print Q3 2019 (2020-01-03 to 2020-02-28) | 9 | +16.9% | +2.8% to +24.1% | 0 | 0 | +6.0% | 7 |
| latest print Q4 2019 (2020-03-03 to 2020-04-30) | 9 | +34.8% | +15.0% to +48.6% | 5 | 0 | +45.3% | 4 |
| latest print Q1 2020 (2020-05-05 to 2020-07-24) | 12 | +8.0% | -7.5% to +38.8% | 1 | 0 | +19.3% | 11 |
| latest print Q2 2020 (2020-07-31 to 2020-10-23) | 13 | -6.1% | -13.9% to +7.1% | 0 | 0 | +6.4% | 13 |
| latest print Q3 2020 (2020-10-30 to 2020-12-30) | 10 | -7.6% | -18.6% to +10.5% | 0 | 0 | -16.2% | 10 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -12.5% to +44.3%

1y range -1.6 84.0 excess 2y -50.7 -4.5

drawdown -46.5 -28.0

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-10-15) | 39 | -20.6% | -26.2% to -6.8% | 0 | 0 | -30.2% | 39 |
| class FAIR, legacy tier AVOID (2021-09-24 to 2021-10-22) | 3 | -23.6% | -23.9% to -21.8% | 0 | 0 | -25.7% | 0 |
| class FAIR, legacy tier WATCHLIST (2021-10-29 to 2021-12-30) | 8 | -13.1% | -22.5% to -8.7% | 0 | 0 | -23.9% | 6 |
| class CHEAP, legacy tier WATCHLIST (2021-11-26 to 2021-12-03) | 2 | -11.3% | -14.3% to -11.3% | 0 | 0 | -19.2% | 0 |
| FY20E €2.72 (2021-01-08 to 2021-02-26) | 8 | -11.6% | -19.1% to -6.8% | 0 | 0 | -27.4% | 8 |
| FY21E €2.72 (2021-03-02 to 2021-12-30) | 44 | -21.7% | -26.2% to -8.7% | 0 | 0 | -29.4% | 37 |
| latest print Q3 2020 (2021-01-08 to 2021-02-26) | 8 | -11.6% | -19.1% to -6.8% | 0 | 0 | -27.4% | 8 |
| latest print Q4 2020 (2021-03-02 to 2021-04-23) | 8 | -22.5% | -26.2% to -20.0% | 0 | 0 | -33.4% | 8 |
| latest print Q1 2021 (2021-04-30 to 2021-07-23) | 13 | -21.8% | -25.8% to -18.7% | 0 | 0 | -30.8% | 13 |
| latest print Q2 2021 (2021-07-30 to 2021-10-22) | 13 | -21.8% | -24.9% to -15.2% | 0 | 0 | -27.2% | 10 |
| latest print Q3 2021 (2021-10-29 to 2021-12-30) | 10 | -13.1% | -22.5% to -8.7% | 0 | 0 | -23.3% | 6 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -25.3% to -7.3%

1y range -33.5 12.5 excess 2y -30.2 -12.4

drawdown -46.5 -43.4

# BAS 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 259 models were built, validated, firewalled, committed and pushed (retro/README.md, "BAS 2022-2026"). These are hypotheses for the live
model, to be tested on other tickers and periods; none may feed a fact sheet, a builder, the engine or any rule. Tables: `python3 retro/generators/bas/findings_tables.py 2022,2023,2024,2025,2026`
(2-year total returns in euros, dividends in). The benchmark is SPY in dollars, so excess returns mix in the exchange rate. Weekly dates overlap heavily: 259 dates are far fewer independent observations.
155 dates have a two-year outcome (to 2024-12-20); the 104 after them do not, all 42 RICH dates among them.

## What happened, in one paragraph

The share fell from €68.69 (2022-02-11) to a €39.60 weekly close on 2022-09-30 and stood at €49.44 on 2026-12-18. Over two years, dividends in, the dates of 2022 returned -26.0% to +37.3%, those of 2023
-7.8% to +32.0% and those of 2024 -2.0% to +36.2%. Six of 155 dates cleared the 15%/yr hurdle and seven beat SPY, all seven in late 2024. The call check held on 11 of 155 dates: 11 of 148 CHEAP and none of 7 FAIR.

## Observations (hypotheses)

1. **CHEAP mostly failed again: 137 of 148 dates missed.** The median two-year return was +14.6% (2022), +7.1% (2023) and +18.5% (2024): positive, and far from the hurdle. The dividend did much of that work, since the median
   average price of months 12 to 24 was about where each date started.
2. **The class rested on one old year.** €6.05 (2021) stood for four years while the company's own adjusted EPS fell to €2.78 (2023). A multiple of 7-8x on it said nothing about what BASF was earning. When several years in a row are
   left out as distorted, "one-off" describes them badly. The same pattern as late 2018 (observation 1 of 2018-2021): a standing EPS after a peak makes a cyclical look cheap.
3. **What worked was the entry price, not the class.** CHEAP covers every date from February 2022 to February 2026, so it could not tell September 2022 (€39.60) from February 2024. The few dates that cleared the hurdle are in the range's
   dips: autumn 2022 and the second half of 2024.
4. **FAIR lost most:** the seven dates of January and February 2022, just before the invasion of Ukraine, returned -26.0% to -18.9%.
5. **2025 looks better so far, on one year only:** 51 CHEAP dates have a one-year outcome, median +20.0%, 34 above one year's hurdle and 22 ahead of SPY. The two-year check is still open.
6. **The switch to RICH on 2026-03-03 is not a market signal.** The price barely moved; the standing EPS went from €6.05 to €1.63. The 16 RICH dates with a six-month outcome returned +1.5% at the median. Too short to judge.
7. **The largest calls before outcomes were the years left out (52 to 105 classes toward RICH if kept).** RICH from 2024 on would have passed the call check more often than CHEAP did. This is an outcome-derived remark. It played no part in
   the choice, which was made and committed before, and it is no argument for changing the rule on this ticker.
8. **All of this is one path,** in one cycle, for one company.

## Tables

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2022-01-07 to 2022-02-18) | 3 | -20.6% | -22.8% to -18.9% | 0 | 0 | -31.0% | 0 |
| class FAIR, legacy tier AVOID (2022-01-14 to 2022-02-11) | 4 | -24.3% | -26.0% to -23.4% | 0 | 0 | -31.7% | 0 |
| class CHEAP, legacy tier WATCHLIST (2022-02-25 to 2022-02-25) | 1 | -11.6% | -11.6% to -11.6% | 0 | 0 | -24.5% | 0 |
| class CHEAP, legacy tier BUY (2022-03-01 to 2022-12-30) | 44 | +14.7% | -1.3% to +37.3% | 2 | 0 | -0.2% | 2 |
| FY21E €2.72 (2022-01-07 to 2022-02-25) | 8 | -22.8% | -26.0% to -11.6% | 0 | 0 | -31.0% | 0 |
| FY22E €6.05 (2022-03-01 to 2022-12-30) | 44 | +14.7% | -1.3% to +37.3% | 2 | 0 | -0.2% | 2 |
| latest print Q3 2021 (2022-01-07 to 2022-02-25) | 8 | -22.8% | -26.0% to -11.6% | 0 | 0 | -31.0% | 0 |
| latest print Q4 2021 (2022-03-01 to 2022-04-29) | 9 | +13.1% | -1.3% to +18.1% | 0 | 0 | -11.9% | 0 |
| latest print Q1 2022 (2022-05-03 to 2022-07-22) | 12 | +17.6% | +5.2% to +25.5% | 0 | 0 | +2.2% | 0 |
| latest print Q2 2022 (2022-07-29 to 2022-10-21) | 13 | +21.7% | +8.2% to +37.3% | 2 | 0 | +6.8% | 2 |
| latest print Q3 2022 (2022-10-28 to 2022-12-30) | 10 | +6.3% | +0.4% to +16.2% | 0 | 0 | -0.9% | 0 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -22.6% to +37.8%

1y range -20.4 21.6 excess 2y -52.9 -0.7

drawdown -43.4 -24.9

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-29) | 52 | +7.4% | -7.8% to +32.0% | 0 | 0 | -2.8% | 0 |
| FY22E €6.05 (2023-01-06 to 2023-02-24) | 8 | +1.7% | -7.8% to +16.1% | 0 | 0 | -12.4% | 0 |
| FY23E €6.05 (2023-02-28 to 2023-12-29) | 44 | +8.3% | -2.5% to +32.0% | 0 | 0 | -1.7% | 0 |
| latest print Q3 2022 (2023-01-06 to 2023-02-24) | 8 | +1.7% | -7.8% to +16.1% | 0 | 0 | -12.4% | 0 |
| latest print Q4 2022 (2023-02-28 to 2023-04-21) | 8 | +15.5% | -1.8% to +32.0% | 0 | 0 | -4.2% | 0 |
| latest print Q1 2023 (2023-04-28 to 2023-07-28) | 14 | +4.2% | +1.3% to +11.1% | 0 | 0 | -2.6% | 0 |
| latest print Q2 2023 (2023-08-01 to 2023-10-27) | 13 | +12.3% | -2.5% to +20.6% | 0 | 0 | +1.0% | 0 |
| latest print Q3 2023 (2023-11-02 to 2023-12-29) | 9 | +8.9% | +1.7% to +16.5% | 0 | 0 | -0.2% | 0 |

3y (50 dates with one): 0 of 52 cleared, 0 beat SPY; range +0.4% to +47.7%

1y range -11.5 23.5 excess 2y -64.0 -16.6

drawdown -27.7 -25.6

### 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-12-20) | 51 | +18.5% | -2.0% to +36.2% | 4 | 7 | +2.9% | 9 |
| FY23E €6.05 (2024-01-05 to 2024-02-23) | 8 | +17.0% | +5.9% to +23.4% | 0 | 0 | -0.4% | 0 |
| FY24E €6.05 (2024-02-27 to 2024-12-20) | 43 | +18.9% | -2.0% to +36.2% | 4 | 7 | +3.7% | 9 |
| latest print Q3 2023 (2024-01-05 to 2024-02-23) | 8 | +17.0% | +5.9% to +23.4% | 0 | 0 | -0.4% | 0 |
| latest print Q4 2023 (2024-02-27 to 2024-04-19) | 8 | +9.5% | -2.0% to +16.8% | 0 | 0 | -10.9% | 0 |
| latest print Q1 2024 (2024-04-26 to 2024-07-26) | 14 | +16.6% | +14.3% to +21.3% | 0 | 0 | +2.9% | 0 |
| latest print Q2 2024 (2024-07-30 to 2024-10-25) | 13 | +24.4% | +12.8% to +35.4% | 2 | 0 | +5.5% | 2 |
| latest print Q3 2024 (2024-11-01 to 2024-12-20) | 8 | +27.2% | +20.6% to +36.2% | 2 | 7 | +14.8% | 7 |

3y: none yet

1y range -16.6 16.9 excess 2y -44.2 10.1

drawdown -27.7 -27.2

2025 (52 dates) and 2026 (51 dates): no two-year outcome yet, nor for 2024-12-27.

# BAS across 2008-2026 (HINDSIGHT)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py BAS` from the archived models and outcomes; nothing was rebuilt. Labels and
hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 887 scored dates overlap heavily:
they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 350 | 143 (41%) | 33% | +17.6% | -14.3 | 36% |
| FAIR | 98 | 38 (39%) | 31% | +18.8% | -14.8 | 27% |
| RICH | 439 | 317 (72%) | 67% | +6.5% | -20.2 | 24% |
| All | 887 | 498 (56%) |  | +14.7% | -17.4 | 29% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 21.68-102.17 | 52/0/0 | +15.4% | +26.5 | 15 | 52 of 52 |
| 2009 | 20.74-43.87 | 28/6/19 | +119.2% | +70.1 | 50 | 29 of 53 |
| 2010 | 39.43-61.42 | 0/6/46 | +44.5% | +19.4 | 38 | 1 of 52 |
| 2011 | 44.20-69.40 | 45/0/7 | +33.8% | +4.0 | 29 | 27 of 52 |
| 2012 | 54.06-72.04 | 50/2/0 | +32.7% | -7.0 | 27 | 27 of 52 |
| 2013 | 64.79-78.60 | 8/23/22 | +19.5% | -13.0 | 7 | 43 of 53 |
| 2014 | 66.58-87.36 | 0/0/52 | -7.0% | -21.2 | 2 | 39 of 52 |
| 2015 | 66.71-96.72 | 0/0/53 | +15.0% | -4.5 | 14 | 34 of 53 |
| 2016 | 57.85-88.31 | 0/8/44 | +27.1% | -6.7 | 20 | 38 of 52 |
| 2017 | 79.64-97.01 | 0/0/52 | -19.7% | -42.5 | 0 | 52 of 52 |
| 2018 | 60.10-97.67 | 9/23/20 | -27.4% | -46.0 | 0 | 20 of 52 |
| 2019 | 56.85-74.16 | 8/9/35 | +12.9% | -34.5 | 0 | 35 of 52 |
| 2020 | 40.76-67.27 | 0/3/50 | +4.9% | -24.0 | 6 | 45 of 53 |
| 2021 | 57.91-72.60 | 2/11/39 | -20.0% | -22.8 | 0 | 45 of 52 |
| 2022 | 39.60-68.69 | 45/7/0 | +11.9% | -26.1 | 2 | 2 of 52 |
| 2023 | 40.99-54.04 | 52/0/0 | +7.1% | -39.3 | 0 | 0 of 52 |
| 2024 | 41.37-53.83 | 51/0/0 | +18.5% | -19.0 | 4 | 9 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 297 | +20.7% | -10.2 | 44% |
| tier ACCUMULATE | 66 | +18.1% | -9.6 | 30% |
| tier WATCHLIST | 95 | +17.0% | -17.7 | 21% |
| tier AVOID | 429 | +1.9% | -21.7 | 21% |
| price below the EPP floor | 209 | +17.0% | -22.9 | 28% |
| price above the EPP floor | 678 | +12.1% | -14.9 | 29% |
| CHEAP on the highest EPS of the history | 310 | +17.4% | -14.5 | 34% |
| CHEAP on a lower EPS | 40 | +32.9% | +6.2 | 50% |
| label holds in every robustness variant | 547 | +12.9% | -20.1 | 28% |
| label changes in some variant | 340 | +17.0% | -14.4 | 31% |

- **Each label beat its base rate by a little.** CHEAP was right on 41% of its dates against 33% for calling every date CHEAP, FAIR on 39% against
  31%, RICH on 72% against 67%. RICH looks good mainly because the share lagged: it beat SPY on 29% of all dates.
- **The history is one recovery and one long decline.** 187 of the 209 dates in 2008-2011 beat SPY; from 2017 to 2024 it was 7 of 416.
- **CHEAP failed in the decline:** 11 of its 148 dates in 2022-2024 held.
- **The entry price ranked the returns best (Spearman -0.63), then Ratio B (-0.37), the P/E percentile (-0.34) and the EPP gap (-0.29); the adjusted
  gap is +0.13 and the proxy composite -0.20, the wrong sign.** The first four have the right sign inside all seventeen years. Read the year counts
  with care: the end prices of one year's dates overlap, so a lower entry price raises the return by arithmetic. The figure across all dates is the
  harder test.
- **The EPP floor carried no information over the whole history:** 28% of the 209 dates below it beat SPY and 29% of the 678 above it. The total hides
  two opposite halves: all 52 dates below the floor in 2008-2011 beat SPY, and 7 of the 157 in 2018-2024 did.
- **AVOID was the better tier:** right on 72% of its dates, BUY on 43%.
- **The kind** is CYCLICAL throughout.
- **The benchmark is SPY in dollars** against euro returns, so every comparison with it mixes in the exchange rate.
- **Not scored yet:** 52 CHEAP dates from late December 2024 returned a median of +19.8% in one year and 22 beat SPY.
- **Hypotheses, to test elsewhere and never to fold into BAS's method:** (1) a floor built from past multiples fails when the earning power behind
  them is shrinking; (2) CHEAP needs a second reading that separates a cyclical low from a structural decline.
