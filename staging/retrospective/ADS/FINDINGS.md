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
