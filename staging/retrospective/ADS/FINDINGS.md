# ADS 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 35 models were built, validated, firewalled, committed and pushed (retro/README.md, "ADS"). These are hypotheses for the live
model, to be tested on other tickers and periods; none may feed `retro/facts/ADS.json`, `retro/build_ads.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/ads/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in; "call held" is `call_check_2y`). The benchmark is SPY in
dollars, so the excess returns mix the euro-dollar rate into the comparison (the owner's open question, as for BMW). `SERIES.md` prints "$" before euro prices (the shared table's fixed sign).

**A thin series.** 70 of 105 weekly dates are missing because six company releases could not be reached (`GATE.md`). The 35 dates form two clusters, nine in spring 2008 and 26 in an unbroken run
from November 2008 to April 2009. Weekly dates overlap heavily, so this is close to two observations, not 35. Compare hit rates with other tickers' only on the same dates.

## What happened, in one paragraph

The stock closed at €39.99 on 2008-03-07, €21.48 on 2008-11-21 (the lowest built date) and €28.62 on 2009-04-30. The models said FAIR or RICH on the nine dates of spring 2008 and CHEAP and BUY on the 26 from
November. Over two years, dividends in, the first group returned -5.2% to +11.9%, after a fall of up to 54% on the way; the second +61.1% to +127.9%. No date of spring 2008 cleared the 15%/yr hurdle and all 26 later ones did.
The call check held on 31 of 35.

## Observations (hypotheses)

1. **The class separated the two clusters.** It did so on the multiple alone: 15 to 16 times earnings against a 16.0x median, then 7.5 to 11.3 times. Hypothesis: an own-history multiple works as an entry signal where
   the history is stable (the 10th to 90th percentile here was 13.5 to 18.5 times on 2008-05-02) and the earnings base survives. With two clusters around one market low this cannot be told apart from "buying the low of 2009 worked".
2. **The signals pointed the other way.** The proxy composite was highest in spring 2008 (2.95: backlogs +17%, gross margin +283bp) and lowest in March 2009 (2.00: backlogs and inventories both BEAR), the better entry by far.
   Hypothesis: for a company with published order backlogs, the signals peak with the price and trough with it; as timing evidence they would have hurt.
3. **The anchor was about to break, and it did not matter for the return.** In March and April 2009 the models rested on €3.07 while the company guided to lower sales and earnings. No earnings after FY2008 are in this
   series, so the size of the break is not measured here. Hypothesis: at 7.5 to 10 times trailing earnings the entry multiple left room for a large earnings miss.
4. **"At least 15 %" read as no field kept spring 2008 out of CHEAP.** Read as €2.89 of 2008 EPS, all nine dates would have been CHEAP and BUY before a 54% drawdown. The rule that a one-sided bound is no figure helped here;
   one case is no proof of it.
5. **Spring 2008 still beat SPY** by 3 to 25 points over two years, so AVOID on the three RICH dates failed the call check: the stock fell with the market, not more. RICH here meant at most three euros above the FAIR dates.
6. **Every date landed nearest BASE at two years,** from both starting points.
7. **What the gap hides.** The fall from May to October 2008 and the rebound from May 2009 are where a class changes and is tested hardest. No conclusion about the turning points can be drawn from this series.

## Tables

### 2008 (17 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2008-03-07 to 2008-05-02) | 6 | +2.3% | -5.2% to +11.9% | 0 | 6 | -17.4% | 5 |
| class RICH, legacy tier AVOID (2008-03-28 to 2008-04-25) | 3 | -1.7% | -2.1% to +8.9% | 0 | 3 | -21.3% | 0 |
| class CHEAP, legacy tier BUY (2008-11-07 to 2008-12-23) | 8 | +101.6% | +71.5% to +127.9% | 8 | 8 | +66.0% | 8 |
| FY08E €2.57 (2008-03-07 to 2008-12-23) | 17 | +11.9% | -5.2% to +127.9% | 8 | 17 | -15.5% | 13 |
| latest print Q4 2007 (2008-03-07 to 2008-05-02) | 9 | +1.2% | -5.2% to +11.9% | 0 | 9 | -19.4% | 5 |
| latest print Q3 2008 (2008-11-07 to 2008-12-23) | 8 | +101.6% | +71.5% to +127.9% | 8 | 8 | +66.0% | 8 |

3y (17 dates with one): 8 of 17 cleared, 17 beat SPY; range +9.5% to +134.4%

1y range -41.4 67.6 excess 2y 2.9 74.4

drawdown -54.1 -22.2

### 2009 (18 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-04-30) | 18 | +78.9% | +61.1% to +108.1% | 18 | 18 | +64.3% | 18 |
| FY08E €2.57 (2009-01-02 to 2009-02-27) | 9 | +78.9% | +61.1% to +105.2% | 9 | 9 | +60.5% | 9 |
| FY09E €3.07 (2009-03-06 to 2009-04-30) | 9 | +78.6% | +62.9% to +108.1% | 9 | 9 | +64.8% | 9 |
| latest print Q3 2008 (2009-01-02 to 2009-02-27) | 9 | +78.9% | +61.1% to +105.2% | 9 | 9 | +60.5% | 9 |
| latest print Q4 2008 (2009-03-06 to 2009-04-30) | 9 | +78.6% | +62.9% to +108.1% | 9 | 9 | +64.8% | 9 |

3y (18 dates with one): 18 of 18 cleared, 18 beat SPY; range +90.8% to +160.1%

1y range 22.7 64.9 excess 2y 3.4 38.8

drawdown -22.2 -18.7

Landing at two years: BASE 35.

# ADS 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 46 models were built, validated, firewalled, committed and pushed (retro/README.md, "ADS 2010-2013").
Seven more dates, 2013-09-20 to 11-01, were built and checked the same way on 2026-12-24 and are in the figures below; they were scored last. Hypotheses only; none may feed a fact sheet, a builder, the engine or a rule.
Tables: `python3 retro/generators/ads/findings_tables.py 2010,2011,2012,2013`. The benchmark is SPY in dollars, so excess returns hold the euro-dollar rate.

**A thinner series still.** 156 of 209 weekly dates are missing (`GATE.md`). The 53 dates form five short runs: about five observations, not 53.

## What happened, in one paragraph

The stock went from €39.29 (2010-03-24) to €92.64 (2013-12-30). The models said RICH on 50 dates and FAIR on 3. Over two years, dividends in, the dates of 2010 returned +30.6% to +50.0%, 2011 +53.7% to +89.9%, 2012 +31.2% to +38.2% and
2013 -17.6% to +6.7%. The 15%/yr hurdle was cleared on 5 of 6, 9 of 9, 5 of 7 and 0 of 31. The call check held on 35 of 53: none in 2010 and 2011, 4 of 7 in 2012, all 31 in 2013.

## Observations (hypotheses)

1. **One bad year blinded the class.** 2009's EPS fall of 60% is the BEAR case of every date, so Ratio B was above 1.75 on 52 of 53 dates whatever the price. RICH was wrong for the 14 RICH dates of 2010 and 2011 and right for the 31 of 2013, but the class
   had not changed between them: it said the same thing all the time. Hypothesis: after a deep earnings trough the label carries little information until the trough leaves the ten years, and the multiple's own percentile says more.
2. **The multiple did separate the groups.** In spring 2011 the stock stood at 14 to 17 times the guided EPS, around its median (27th to 63rd percentile): the best two-year returns of the range. In 2013 it stood at 18 to 23 times, the 78th percentile or higher: the
   worst. Spring 2010 (19 to 21 times, about the 90th percentile) is the exception: +31% to +50% as earnings recovered. Hypothesis: a high multiple on depressed earnings is not the warning that a high multiple on record earnings is.
3. **Without 2009 the model would have said CHEAP on 18 dates of spring 2010 to April 2012,** all of which gained 30% to 90% in two years. That is what the sensitivity shows, not a reason to drop the year: the rule that keeps it was fixed before, and one stock proves nothing.
4. **The adjusted gap was the better reading in 2012.** It was positive on all seven dates (+0.10 to +0.23) while Ratio B said AVOID; the two-year returns were +31.2% to +38.2%. Against SPY only two of the seven were ahead.
5. **Outlooks were met until they were not.** The ranges for 2010 to 2012 were reached or beaten in the later reports of this series (€2.71 against 2.05-2.30; €3.20 against 2.98-3.12; €3.78 before impairment against 3.52-3.68). The range for 2013 was cut in September from €4.25-4.40 to
   €3.92-4.06. The six dates of August and September 2013, on the old range, had the worst two-year returns (-17.6% to -8.9%). Hypothesis: a sales outlook lowered while the EPS range is kept (August 2013) is an early warning.
   The seven dates after the cut returned -8.7% to +1.0%: the share had not fallen on it (€79.75 the week before, €80.11 after), and the cut was the first of two (July 2014).
6. **2013's calls were right on two years and wrong on three.** 22 of its 31 dates cleared the three-year hurdle and 26 beat SPY, after a drawdown of up to 42%. The horizon decides the verdict.
7. **What the gap hides:** every summer and autumn before August 2013, among them the summer of 2011.

## Tables

### 2010 (6 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-03-24 to 2010-04-30) | 6 | +47.3% | +30.6% to +50.0% | 5 | 6 | +26.9% | 0 |
| FY10E €2.02 (2010-03-24 to 2010-04-16) | 4 | +48.7% | +47.3% to +50.0% | 4 | 4 | +28.8% | 0 |
| FY10E €2.17 (2010-04-23 to 2010-04-30) | 2 | +45.3% | +30.6% to +45.3% | 1 | 2 | +19.1% | 0 |
| latest print Q4 2009 (2010-03-24 to 2010-04-30) | 6 | +47.3% | +30.6% to +50.0% | 5 | 6 | +26.9% | 0 |

3y (6 dates with one): 6 of 6 cleared, 6 beat SPY; range +83.1% to +109.3%

1y range 11.0 15.3 excess 2y 14.2 28.3

drawdown -23.5 -23.5

### 2011 (9 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-03-04 to 2011-04-29) | 8 | +72.5% | +53.7% to +86.4% | 8 | 8 | +39.6% | 0 |
| class FAIR, legacy tier WATCHLIST (2011-03-18 to 2011-03-18) | 1 | +89.9% | +89.9% to +89.9% | 1 | 1 | +47.9% | 0 |
| FY11E €3.05 (2011-03-04 to 2011-04-29) | 9 | +72.5% | +53.7% to +89.9% | 9 | 9 | +39.6% | 0 |
| latest print Q4 2010 (2011-03-04 to 2011-04-29) | 9 | +72.5% | +53.7% to +89.9% | 9 | 9 | +39.6% | 0 |

3y (9 dates with one): 9 of 9 cleared, 9 beat SPY; range +59.2% to +90.7%

1y range 20.6 38.6 excess 2y 34.0 64.1

drawdown -23.5 -23.5

### 2012 (7 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-03-14 to 2012-04-27) | 5 | +32.5% | +31.2% to +38.2% | 3 | 1 | +40.7% | 2 |
| class FAIR, legacy tier AVOID (2012-03-23 to 2012-04-13) | 2 | +38.1% | +35.9% to +38.1% | 2 | 1 | +44.8% | 2 |
| FY12E €3.60 (2012-03-14 to 2012-04-27) | 7 | +35.9% | +31.2% to +38.2% | 5 | 2 | +40.8% | 4 |
| latest print Q4 2011 (2012-03-14 to 2012-04-27) | 7 | +35.9% | +31.2% to +38.2% | 5 | 2 | +40.8% | 4 |

3y (7 dates with one): 0 of 7 cleared, 0 beat SPY; range +24.9% to +38.2%

1y range 30.5 40.3 excess 2y -8.7 1.7

drawdown -18.9 -18.0

### 2013 (31 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-03-08 to 2013-12-30) | 31 | -2.3% | -17.6% to +6.7% | 0 | 0 | -18.3% | 31 |
| FY13E €4.33 (2013-03-08 to 2013-09-13) | 15 | -8.7% | -17.6% to +2.7% | 0 | 0 | -17.2% | 15 |
| FY13E €3.99 (2013-09-20 to 2013-12-30) | 16 | +1.2% | -8.7% to +6.7% | 0 | 0 | -19.4% | 16 |
| latest print Q4 2012 (2013-03-08 to 2013-05-03) | 9 | -2.3% | -10.8% to +2.7% | 0 | 0 | -16.6% | 9 |
| latest print Q2 2013 (2013-08-09 to 2013-11-01) | 13 | -8.7% | -17.6% to +1.0% | 0 | 0 | -18.2% | 13 |
| latest print Q3 2013 (2013-11-08 to 2013-12-30) | 9 | +2.3% | +0.3% to +6.7% | 0 | 0 | -20.8% | 9 |

3y (31 dates with one): 22 of 31 cleared, 26 beat SPY; range +31.1% to +100.3%

1y range -36.6 7.3 excess 2y -48.6 -12.3

drawdown -42.0 -42.0
Landing at two years: BASE 27, XBULL 13, BULL 13.

# ADS 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 208 models were built, validated, firewalled, committed and pushed (retro/README.md, "ADS 2014-2017"). Hypotheses only; none may feed a fact sheet, a builder, the engine or a rule.
Tables: `python3 retro/generators/ads/findings_tables.py 2014,2015,2016,2017`. The benchmark is SPY in dollars, so excess returns hold the euro-dollar rate.

**The first unbroken stretch.** No date is missing, but weekly dates with two-year windows overlap: 208 dates are about two independent observations of one stock in one rise.

## What happened, in one paragraph

The stock went from €90.00 (2014-01-10) to €54.64 (2014-10-17, the lowest built date) and €199.95 (2017-08-04, the highest), and closed 2017 at €167.15. The models said RICH and AVOID on every date. Over two years, dividends in, the dates returned
-4.2% to +206.7%: 187 of 208 cleared the 15%/yr hurdle and 193 beat SPY. The call check held on 10 of 208: 4 in early 2014, 2 in 2016, 4 in spring 2017. This is the worst stretch of the series for the class.

## Observations (hypotheses)

1. **The class was wrong for four years and never moved.** 2009's EPS fall of 60% is the BEAR case of every date (bear price €7 to €15), so Ratio B stayed above the AVOID line whatever the price. With 2010-2013 this makes 258 RICH dates out of 261.
   Hypothesis: when the bear case is one trough year, RICH says "this company once had a bad year", not "this price is high". Read Ratio B with the bear case at 0% beside it before acting on AVOID.
2. **Taking the trough out would not have saved it.** Without 2009 no class changes, and with a flat bear case only 16 of 208 turn FAIR. The other half of the verdict is the multiple, at or above its median on every date. An own-history multiple cannot call a re-rating:
   it went from 17 to 33 times while earnings grew.
3. **Inside the RICH label the multiple still ranked the dates.** By P/E percentile, the median two-year return was +162% below the 70th (16 dates), +147% from the 70th to the 84th (58), +77% from the 85th to the 94th (79) and +38% from the 95th (55). The rank correlation is -0.64 over all dates
   and -0.57 to -0.82 within each year. Hypothesis: the percentile is worth more than the class for a stock whose class is stuck. Even the most expensive group had a median above the hurdle.
4. **The signals ranked the wrong way again.** The proxy composite's rank correlation with the two-year return is -0.60, as in 2008-2009: best when the price had already moved.
5. **The profit warning was the entry.** The 21 dates from 2014-08-08 to 2014-12-23, after the net income outlook fell from €830-930M to €650M, returned +117% to +192%, against -4% to +22% for the eight dates before the 2014 outlook. Hypothesis: a cut that resets the outlook low enough to be met, with
   the two main brands still growing (+14% and +9% in that quarter), differs from a cut with falling demand. In this series that is one case.
6. **Outlooks turned from too high to too low.** After 2013 and 2014, both cut, the outlook of 2015 was raised once and beaten (€720M against 7% to 10% on €642M), and that of 2016 was raised three times (€800M in March, €1,019M reached). BASE's growth took each raise only when it was in figures. Hypothesis: the direction
   of the last two outlook changes is information that the models hold in text only.
7. **2017 was right on price, wrong on the label.** Its dates returned +18% to +79% over two years, but only 18 of 52 cleared the three-year hurdle. The four calls that held (March and April 2017) follow the jump on the 2016 results.

## Tables


### 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-23) | 51 | +76.4% | -4.2% to +191.8% | 42 | 47 | +22.6% | 4 |
| FY13E €3.99 (2014-01-10 to 2014-02-28) | 8 | +9.7% | -4.2% to +21.5% | 0 | 4 | -10.5% | 4 |
| FY14E €4.21 (2014-03-07 to 2014-07-25) | 21 | +50.8% | +24.3% to +99.6% | 20 | 21 | +7.8% | 0 |
| FY14E €3.02 (2014-08-01 to 2014-08-01) | 1 | +160.3% | +160.3% to +160.3% | 1 | 1 | +64.1% | 0 |
| FY14E €3.10 (2014-08-08 to 2014-12-23) | 21 | +161.5% | +117.0% to +191.8% | 21 | 21 | +87.3% | 0 |
| latest print Q3 2013 (2014-01-10 to 2014-02-28) | 8 | +9.7% | -4.2% to +21.5% | 0 | 4 | -10.5% | 4 |
| latest print Q4 2013 (2014-03-07 to 2014-05-02) | 9 | +35.9% | +24.3% to +51.8% | 8 | 9 | +3.6% | 0 |
| latest print Q1 2014 (2014-05-08 to 2014-08-01) | 13 | +64.8% | +44.4% to +160.3% | 13 | 13 | +16.8% | 0 |
| latest print Q2 2014 (2014-08-08 to 2014-10-31) | 13 | +168.5% | +145.8% to +191.8% | 13 | 13 | +79.5% | 0 |
| latest print Q3 2014 (2014-11-07 to 2014-12-23) | 8 | +138.4% | +117.0% to +161.7% | 8 | 8 | +100.4% | 0 |

3y (51 dates with one): 51 of 51 cleared, 51 beat SPY; range +66.0% to +262.8%

1y range -36.0 61.6 excess 2y -12.5 173.9

drawdown -42.0 -17.5

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-30) | 53 | +150.9% | +89.9% to +206.7% | 53 | 53 | +108.2% | 0 |
| FY14E €3.10 (2015-01-02 to 2015-02-27) | 9 | +151.0% | +120.1% to +173.7% | 9 | 9 | +112.1% | 0 |
| FY15E €3.33 (2015-03-06 to 2015-07-31) | 22 | +150.9% | +126.6% to +163.4% | 22 | 22 | +101.5% | 0 |
| FY15E €3.44 (2015-08-07 to 2015-10-30) | 13 | +178.1% | +134.1% to +206.7% | 13 | 13 | +132.9% | 0 |
| FY15E €3.50 (2015-11-06 to 2015-12-30) | 9 | +104.3% | +89.9% to +118.7% | 9 | 9 | +95.8% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-02-27) | 9 | +151.0% | +120.1% to +173.7% | 9 | 9 | +112.1% | 0 |
| latest print Q4 2014 (2015-03-06 to 2015-04-30) | 9 | +147.0% | +126.6% to +162.5% | 9 | 9 | +93.1% | 0 |
| latest print Q1 2015 (2015-05-07 to 2015-07-31) | 13 | +150.9% | +133.4% to +163.4% | 13 | 13 | +118.5% | 0 |
| latest print Q2 2015 (2015-08-07 to 2015-10-30) | 13 | +178.1% | +134.1% to +206.7% | 13 | 13 | +132.9% | 0 |
| latest print Q3 2015 (2015-11-06 to 2015-12-30) | 9 | +104.3% | +89.9% to +118.7% | 9 | 9 | +95.8% | 0 |

3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +109.8% to +232.9%

1y range 35.3 141.5 excess 2y 55.8 175.4

drawdown -17.5 -17.4

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +58.7% | +24.5% to +111.3% | 48 | 46 | +47.6% | 2 |
| FY15E €3.50 (2016-01-08 to 2016-02-26) | 8 | +104.2% | +85.3% to +111.3% | 8 | 8 | +98.2% | 0 |
| FY16E €3.97 (2016-03-04 to 2016-04-22) | 8 | +97.3% | +77.9% to +105.3% | 8 | 8 | +77.3% | 0 |
| FY16E €4.17 (2016-04-29 to 2016-05-06) | 2 | +84.8% | +72.0% to +84.8% | 2 | 2 | +63.1% | 0 |
| FY16E €4.47 (2016-05-13 to 2016-07-22) | 11 | +69.2% | +42.0% to +76.7% | 11 | 11 | +56.3% | 0 |
| FY16E €4.90 (2016-07-29 to 2016-12-30) | 23 | +38.9% | +24.5% to +58.7% | 19 | 17 | +28.1% | 2 |
| latest print Q3 2015 (2016-01-08 to 2016-02-26) | 8 | +104.2% | +85.3% to +111.3% | 8 | 8 | +98.2% | 0 |
| latest print Q4 2015 (2016-03-04 to 2016-04-29) | 9 | +95.5% | +77.9% to +105.3% | 9 | 9 | +77.0% | 0 |
| latest print Q1 2016 (2016-05-06 to 2016-07-29) | 13 | +69.2% | +32.1% to +76.7% | 12 | 12 | +56.3% | 1 |
| latest print Q2 2016 (2016-08-05 to 2016-10-28) | 13 | +38.9% | +25.5% to +50.9% | 12 | 8 | +22.8% | 1 |
| latest print Q3 2016 (2016-11-04 to 2016-12-30) | 9 | +44.0% | +24.5% to +58.7% | 7 | 9 | +38.3% | 0 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +70.8% to +144.6%

1y range 12.7 84.4 excess 2y -8.6 73.1

drawdown -17.4 -16.8

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +46.1% | +18.4% to +78.6% | 44 | 47 | +21.4% | 4 |
| FY16E €4.90 (2017-01-06 to 2017-03-03) | 9 | +37.0% | +35.1% to +38.4% | 9 | 9 | +31.8% | 0 |
| FY17E €5.88 (2017-03-10 to 2017-07-21) | 20 | +51.6% | +18.4% to +65.4% | 12 | 15 | +18.7% | 4 |
| FY17E €6.67 (2017-07-28 to 2017-12-29) | 23 | +48.2% | +38.3% to +78.6% | 23 | 23 | +21.4% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-03-03) | 9 | +37.0% | +35.1% to +38.4% | 9 | 9 | +31.8% | 0 |
| latest print Q4 2016 (2017-03-10 to 2017-04-28) | 8 | +27.1% | +18.4% to +31.2% | 0 | 3 | +12.1% | 4 |
| latest print Q1 2017 (2017-05-05 to 2017-07-28) | 13 | +54.1% | +38.1% to +65.4% | 13 | 13 | +20.5% | 0 |
| latest print Q2 2017 (2017-08-04 to 2017-11-03) | 14 | +46.0% | +38.3% to +53.4% | 14 | 14 | +20.3% | 0 |
| latest print Q3 2017 (2017-11-10 to 2017-12-29) | 8 | +64.9% | +47.1% to +78.6% | 8 | 8 | +39.9% | 0 |

3y (52 dates with one): 18 of 52 cleared, 38 beat SPY; range -1.2% to +114.3%

1y range -3.9 24.0 excess 2y -4.5 53.6

drawdown -16.8 -16.6
Landing at two years: BULL 115, XBULL 93.

# ADS 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "ADS 2018-2021"). Hypotheses only; none may feed a fact sheet, a builder, the engine or a rule.
Tables: `python3 retro/generators/ads/findings_tables.py 2018,2019,2020,2021`. The benchmark is SPY in dollars, so excess returns hold the euro-dollar rate.

**Overlap.** Weekly dates with two-year windows overlap: 209 dates are about two independent observations of one stock, and nearly every window from the autumn of 2019 on ends in the same fall of 2021-2022.

## What happened, in one paragraph

The stock went from €172.05 (2018-01-05) to €319.30 (2021-08-13, the highest built date) and closed the range at €253.20. Over two years, dividends in, the dates returned -60.9% (2020-10-23) to +86.9%: 37 of 209 cleared the 15%/yr hurdle, the last on 2019-03-22,
and 45 beat SPY, the last on 2019-02-22. The call check held on 105 of 209: 10 in 2018, 33 in 2019, 44 in 2020 and 18 in 2021. RICH held on 101 of 153 dates, FAIR on 3 of 47, CHEAP on 1 of 9.

## Observations (hypotheses)

1. **RICH finally paid, after years of being early.** It failed on 198 of the 208 dates of 2014-2017 and on 42 of 50 dates of 2018, then held on all 21 dates after the half-year 2019 print, on all 44 of 2020 and all 18 of 2021. The label did not change; the price caught up with it.
   Hypothesis: a RICH that has stood for years carries no timing, and the hit rate of one stretch says more about the stretch than about the label.
2. **The frozen margin step turned the peak into BUY.** From May to December 2021 the models read FAIR or CHEAP on 34 dates, 22 of them BUY, at 34 to 46 times earnings; all 34 lost 21% to 47% over two years. Without the step in 2021 all 34 are RICH (retro/README.md, the sensitivity table, computed before the outcomes).
   Hypothesis: after a collapse the step counts the recovery twice, once in the guided EPS and once in BASE's growth. In a live model, set it to zero when the year's EPS outlook already holds the guided margin. Test it on other tickers' recoveries of 2010 and 2021 first; this is one case.
3. **The same step in reverse was harmless in 2014.** There the class did not move. The error is one-sided: a rebound from a depressed margin gives a step near 60 points, the years 2018 to 2020 gave 3 to 10.
4. **The outlook without the virus was the trap of March 2020.** The four CHEAP dates used €10.78 of EPS, given "subject to change" and void five weeks later; the year earned €2.15. They still returned +3% to +20%, the best dates of 2020, because the price stood 46% below its high of the year on the first of them. Hypothesis: a range that
   names what it leaves out deserves the last full year's EPS beside it.
5. **Standing on the last full year's EPS hid the cost of 2020.** From April 2020 to March 2021 the multiple rested on 2019's €9.70: 21 to 31 times. On the €2.15 that the year earned it was 93 to 139 times. The class was RICH anyway, so the label did not suffer, but the multiple printed in those models understates the price paid.
6. **The percentile of the multiple ranked the dates in three years of four.** The rank correlation with the two-year return is -0.46 over all dates, and 0.01, -0.84, -0.52 and -0.83 in 2018, 2019, 2020 and 2021. The proxy composite's is +0.29 (-0.60, +0.73, +0.29 and +0.41).
7. **The best entry of the range was the dullest.** The dates before the outlook for 2018 (January to March 2018) and the turn of 2018-2019 returned +34% to +87%; both came after a fall in a year of growing earnings, not after a warning.

## Tables

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-14) | 50 | +30.8% | -6.4% to +86.9% | 23 | 40 | +34.6% | 8 |
| class FAIR, legacy tier WATCHLIST (2018-12-21 to 2018-12-28) | 2 | +65.9% | +57.4% to +65.9% | 2 | 1 | +40.0% | 2 |
| FY17E €6.67 (2018-01-05 to 2018-03-09) | 10 | +66.8% | +34.3% to +86.9% | 10 | 10 | +46.6% | 0 |
| FY18E €8.05 (2018-03-16 to 2018-08-03) | 21 | +16.2% | -6.4% to +38.4% | 1 | 15 | +35.5% | 6 |
| FY18E €8.07 (2018-08-10 to 2018-11-02) | 13 | +31.4% | +19.3% to +50.4% | 6 | 11 | +22.9% | 2 |
| FY18E €8.29 (2018-11-09 to 2018-12-28) | 8 | +48.2% | +36.0% to +65.9% | 8 | 5 | +30.5% | 2 |
| latest print Q3 2017 (2018-01-05 to 2018-03-09) | 10 | +66.8% | +34.3% to +86.9% | 10 | 10 | +46.6% | 0 |
| latest print Q4 2017 (2018-03-16 to 2018-04-27) | 7 | +4.0% | -6.4% to +9.3% | 0 | 4 | +30.4% | 3 |
| latest print Q1 2018 (2018-05-04 to 2018-08-03) | 14 | +25.6% | +3.7% to +38.4% | 1 | 11 | +35.5% | 3 |
| latest print Q2 2018 (2018-08-10 to 2018-11-02) | 13 | +31.4% | +19.3% to +50.4% | 6 | 11 | +22.9% | 2 |
| latest print Q3 2018 (2018-11-09 to 2018-12-28) | 8 | +48.2% | +36.0% to +65.9% | 8 | 5 | +30.5% | 2 |

3y (52 dates with one): 22 of 52 cleared, 17 beat SPY; range +29.5% to +75.5%

1y range 8.3 62.2 excess 2y -7.8 65.8

drawdown -47.2 -16.6


### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 38 | +10.6% | -14.9% to +56.4% | 10 | 4 | +4.5% | 28 |
| class FAIR, legacy tier ACCUMULATE (2019-03-15 to 2019-04-12) | 3 | +26.4% | +23.5% to +39.4% | 1 | 0 | +20.0% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2019-03-22 to 2019-03-22) | 1 | +34.0% | +34.0% to +34.0% | 1 | 0 | +23.2% | 1 |
| class FAIR, legacy tier WATCHLIST (2019-04-05 to 2019-05-31) | 7 | +17.3% | +5.3% to +21.2% | 0 | 0 | +6.5% | 0 |
| class RICH, legacy tier WATCHLIST (2019-08-09 to 2019-08-23) | 3 | +21.7% | +19.2% to +22.9% | 0 | 0 | +10.0% | 3 |
| FY18E €8.29 (2019-01-04 to 2019-03-08) | 10 | +44.3% | +33.5% to +56.4% | 10 | 4 | +27.2% | 0 |
| FY19E €9.47 (2019-03-15 to 2019-08-02) | 21 | +17.2% | +5.3% to +39.4% | 2 | 0 | +5.0% | 12 |
| FY19E €9.64 (2019-08-09 to 2019-12-27) | 21 | +2.5% | -14.9% to +22.9% | 0 | 0 | +4.5% | 21 |
| latest print Q3 2018 (2019-01-04 to 2019-03-08) | 10 | +44.3% | +33.5% to +56.4% | 10 | 4 | +27.2% | 0 |
| latest print Q4 2018 (2019-03-15 to 2019-05-03) | 8 | +23.5% | +5.3% to +39.4% | 2 | 0 | +16.4% | 2 |
| latest print Q1 2019 (2019-05-07 to 2019-08-02) | 13 | +14.8% | +8.7% to +18.0% | 0 | 0 | +1.9% | 10 |
| latest print Q2 2019 (2019-08-09 to 2019-11-01) | 13 | +3.1% | -5.7% to +22.9% | 0 | 0 | +4.9% | 13 |
| latest print Q3 2019 (2019-11-08 to 2019-12-27) | 8 | -7.5% | -14.9% to +9.2% | 0 | 0 | +3.2% | 8 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -62.4% to +38.6%

1y range -21.6 58.6 excess 2y -63.9 5.8

drawdown -47.2 -47.2


### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-30) | 32 | -44.5% | -60.9% to -10.2% | 0 | 0 | -20.4% | 32 |
| class FAIR, legacy tier WATCHLIST (2020-02-28 to 2020-04-17) | 3 | -14.2% | -21.2% to -6.7% | 0 | 0 | +14.9% | 0 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-04-03) | 4 | +14.7% | +3.1% to +20.4% | 0 | 0 | +44.0% | 0 |
| class FAIR, legacy tier ACCUMULATE (2020-04-09 to 2020-04-24) | 2 | -1.4% | -6.1% to -1.4% | 0 | 0 | +30.4% | 0 |
| class RICH, legacy tier WATCHLIST (2020-04-29 to 2020-07-31) | 10 | -23.5% | -29.7% to -7.4% | 0 | 0 | +6.9% | 10 |
| class RICH, legacy tier ACCUMULATE (2020-05-08 to 2020-05-15) | 2 | -6.5% | -11.3% to -6.5% | 0 | 0 | +31.3% | 2 |
| FY19E €9.64 (2020-01-03 to 2020-03-06) | 10 | -18.0% | -22.1% to -10.2% | 0 | 0 | -2.3% | 8 |
| FY20E €10.78 (2020-03-13 to 2020-04-09) | 5 | +13.0% | -6.1% to +20.4% | 0 | 0 | +42.9% | 0 |
| FY20E €9.70 (2020-04-17 to 2020-12-30) | 38 | -33.5% | -60.9% to -1.4% | 0 | 0 | -12.4% | 36 |
| latest print Q3 2019 (2020-01-03 to 2020-03-06) | 10 | -18.0% | -22.1% to -10.2% | 0 | 0 | -2.3% | 8 |
| latest print Q4 2019 (2020-03-13 to 2020-04-24) | 7 | +3.1% | -6.7% to +20.4% | 0 | 0 | +30.4% | 0 |
| latest print Q1 2020 (2020-04-29 to 2020-07-31) | 14 | -23.5% | -29.7% to -6.5% | 0 | 0 | +6.9% | 14 |
| latest print Q2 2020 (2020-08-07 to 2020-11-06) | 14 | -49.4% | -60.9% to -28.7% | 0 | 0 | -22.9% | 14 |
| latest print Q3 2020 (2020-11-12 to 2020-12-30) | 8 | -52.6% | -56.1% to -48.2% | 0 | 0 | -34.2% | 8 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -52.7% to -10.2%

1y range -14.0 73.8 excess 2y -84.6 -39.8

drawdown -72.1 -37.5


### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-05-07) | 18 | -43.7% | -50.6% to -35.5% | 0 | 0 | -44.1% | 18 |
| class FAIR, legacy tier ACCUMULATE (2021-05-11 to 2021-07-30) | 12 | -43.2% | -46.7% to -37.7% | 0 | 0 | -51.3% | 0 |
| class FAIR, legacy tier BUY (2021-08-06 to 2021-12-10) | 18 | -37.7% | -43.0% to -22.5% | 0 | 0 | -45.3% | 0 |
| class CHEAP, legacy tier BUY (2021-12-03 to 2021-12-30) | 4 | -22.2% | -25.7% to -20.5% | 0 | 0 | -34.5% | 0 |
| FY20E €9.70 (2021-01-08 to 2021-03-05) | 9 | -45.8% | -50.6% to -39.9% | 0 | 0 | -42.6% | 9 |
| FY21E €6.92 (2021-03-12 to 2021-07-30) | 21 | -42.6% | -47.8% to -35.5% | 0 | 0 | -49.3% | 9 |
| FY21E €7.43 (2021-08-06 to 2021-12-30) | 22 | -37.2% | -43.0% to -20.5% | 0 | 0 | -44.4% | 0 |
| latest print Q3 2020 (2021-01-08 to 2021-03-05) | 9 | -45.8% | -50.6% to -39.9% | 0 | 0 | -42.6% | 9 |
| latest print Q4 2020 (2021-03-12 to 2021-05-07) | 9 | -38.1% | -47.8% to -35.5% | 0 | 0 | -45.4% | 9 |
| latest print Q1 2021 (2021-05-11 to 2021-07-30) | 12 | -43.2% | -46.7% to -37.7% | 0 | 0 | -51.3% | 0 |
| latest print Q2 2021 (2021-08-06 to 2021-11-05) | 14 | -37.9% | -43.0% to -36.9% | 0 | 0 | -47.1% | 0 |
| latest print Q3 2021 (2021-11-12 to 2021-12-30) | 8 | -25.3% | -37.7% to -20.5% | 0 | 0 | -35.6% | 0 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -37.9% to -2.3%

1y range -63.8 -8.7 excess 2y -58.0 -23.0

drawdown -72.1 -64.0
