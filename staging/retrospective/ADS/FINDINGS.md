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

**Everything below is hindsight,** written after the 46 models were built, validated, firewalled, committed and pushed (retro/README.md, "ADS 2010-2013"). Hypotheses only; none may feed a fact sheet, a builder, the engine or a rule.
Tables: `python3 retro/generators/ads/findings_tables.py 2010,2011,2012,2013`. The benchmark is SPY in dollars, so excess returns hold the euro-dollar rate.

**A thinner series still.** 163 of 209 weekly dates are missing (`GATE.md`). The 46 dates form six short runs: about six observations, not 46.

## What happened, in one paragraph

The stock went from €39.29 (2010-03-24) to €92.64 (2013-12-30). The models said RICH on 43 dates and FAIR on 3. Over two years, dividends in, the dates of 2010 returned +30.6% to +50.0%, 2011 +53.7% to +89.9%, 2012 +31.2% to +38.2% and
2013 -17.6% to +6.7%. The 15%/yr hurdle was cleared on 5 of 6, 9 of 9, 5 of 7 and 0 of 24. The call check held on 28 of 46: none in 2010 and 2011, 4 of 7 in 2012, all 24 in 2013.

## Observations (hypotheses)

1. **One bad year blinded the class.** 2009's EPS fall of 60% is the BEAR case of every date, so Ratio B was above 1.75 on 45 of 46 dates whatever the price. RICH was wrong for the 14 RICH dates of 2010 and 2011 and right for the 24 of 2013, but the class
   had not changed between them: it said the same thing all the time. Hypothesis: after a deep earnings trough the label carries little information until the trough leaves the ten years, and the multiple's own percentile says more.
2. **The multiple did separate the groups.** In spring 2011 the stock stood at 14 to 17 times the guided EPS, around its median (27th to 63rd percentile): the best two-year returns of the range. In 2013 it stood at 18 to 23 times, the 78th percentile or higher: the
   worst. Spring 2010 (19 to 21 times, about the 90th percentile) is the exception: +31% to +50% as earnings recovered. Hypothesis: a high multiple on depressed earnings is not the warning that a high multiple on record earnings is.
3. **Without 2009 the model would have said CHEAP on 18 dates of spring 2010 to April 2012,** all of which gained 30% to 90% in two years. That is what the sensitivity shows, not a reason to drop the year: the rule that keeps it was fixed before, and one stock proves nothing.
4. **The adjusted gap was the better reading in 2012.** It was positive on all seven dates (+0.10 to +0.23) while Ratio B said AVOID; the two-year returns were +31.2% to +38.2%. Against SPY only two of the seven were ahead.
5. **Outlooks were met until they were not.** The ranges for 2010 to 2012 were reached or beaten in the later reports of this series (€2.71 against 2.05-2.30; €3.20 against 2.98-3.12; €3.78 before impairment against 3.52-3.68). The range for 2013 was cut in September from €4.25-4.40 to
   €3.92-4.06. The six dates of August and September 2013, on the old range, had the worst two-year returns (-17.6% to -8.9%). Hypothesis: a sales outlook lowered while the EPS range is kept (August 2013) is an early warning.
6. **2013's calls were right on two years and wrong on three.** 15 of its 24 dates cleared the three-year hurdle and 19 beat SPY, after a drawdown of up to 42%. The horizon decides the verdict.
7. **What the gap hides:** every summer and autumn before August 2013, among them the summer of 2011, and the weeks after the September 2013 cut.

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

### 2013 (24 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-03-08 to 2013-12-30) | 24 | -1.8% | -17.6% to +6.7% | 0 | 0 | -18.3% | 24 |
| FY13E €4.33 (2013-03-08 to 2013-09-13) | 15 | -8.7% | -17.6% to +2.7% | 0 | 0 | -17.2% | 15 |
| FY13E €3.99 (2013-11-08 to 2013-12-30) | 9 | +2.3% | +0.3% to +6.7% | 0 | 0 | -20.8% | 9 |
| latest print Q4 2012 (2013-03-08 to 2013-05-03) | 9 | -2.3% | -10.8% to +2.7% | 0 | 0 | -16.6% | 9 |
| latest print Q2 2013 (2013-08-09 to 2013-09-13) | 6 | -13.6% | -17.6% to -8.9% | 0 | 0 | -17.7% | 6 |
| latest print Q3 2013 (2013-11-08 to 2013-12-30) | 9 | +2.3% | +0.3% to +6.7% | 0 | 0 | -20.8% | 9 |

3y (24 dates with one): 15 of 24 cleared, 19 beat SPY; range +31.1% to +96.0%

1y range -36.6 7.3 excess 2y -48.6 -12.3

drawdown -42.0 -42.0
Landing at two years: BASE 22, XBULL 13, BULL 11.
