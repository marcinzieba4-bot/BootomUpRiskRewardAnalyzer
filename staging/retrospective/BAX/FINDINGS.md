# BAX 2008-2009: hindsight findings (labels, never inputs)

Everything here comes from `outcome.json`, written only after the models, the README section and the firewall result were committed and pushed. These are hypotheses about the method:
no fact sheet, builder, engine or rule may use them. Tables: `python3 retro/generators/bax/findings_tables.py 2008,2009`. All 105 dates have 1-, 2- and 3-year outcomes. Returns
include dividends. The hurdle of 15% a year is +32.2% over two years. "Call held" means that a CHEAP date cleared the hurdle or beat SPY.

**Summary.** 13 of the 96 CHEAP calls held over two years, all from 2008-01-25 to 2008-04-18, and all by beating SPY. No date of either year cleared the hurdle. No date after 2008-04-18 beat SPY.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2008-01-04 to 2008-09-12) | 7 | -33.6% | -35.3% to +4.5% | 0 | 1 | -23.9% | 0 |
| class RICH, legacy tier WATCHLIST (2008-01-11 to 2008-01-18) | 2 | +0.6% | -4.5% to +0.6% | 0 | 2 | -14.1% | 0 |
| class CHEAP, legacy tier BUY (2008-01-25 to 2008-12-26) | 37 | -3.8% | -31.7% to +6.4% | 0 | 13 | -9.7% | 13 |
| class CHEAP, legacy tier ACCUMULATE (2008-07-11 to 2008-10-03) | 6 | -29.4% | -32.3% to -24.8% | 0 | 0 | -22.2% | 0 |
| latest print Q3 FY07 (2008-01-04 to 2008-01-18) | 3 | +0.6% | -4.5% to +4.5% | 0 | 3 | -14.1% | 0 |
| latest print Q4 FY07 (2008-01-25 to 2008-04-11) | 12 | +0.2% | -3.8% to +6.4% | 0 | 12 | -8.2% | 12 |
| latest print Q1 FY08 (2008-04-18 to 2008-07-11) | 13 | -29.1% | -31.7% to -0.2% | 0 | 1 | -10.5% | 1 |
| latest print Q2 FY08 (2008-07-18 to 2008-10-10) | 13 | -32.1% | -35.3% to -8.4% | 0 | 0 | -22.6% | 0 |
| latest print Q3 FY08 (2008-10-17 to 2008-12-26) | 11 | -2.6% | -14.5% to +4.7% | 0 | 0 | -6.8% | 0 |

3y (52 dates with one): 0 of 52 cleared, 4 beat SPY; range -24.6% to +7.8%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +3.9% | -15.7% to +26.7% | 0 | 0 | -4.8% | 0 |
| latest print Q3 FY08 (2009-01-02 to 2009-01-16) | 3 | -4.3% | -4.3% to -4.0% | 0 | 0 | -9.4% | 0 |
| latest print Q4 FY08 (2009-01-23 to 2009-04-09) | 12 | +7.4% | -15.7% to +15.6% | 0 | 0 | -5.2% | 0 |
| latest print Q1 FY09 (2009-04-17 to 2009-07-10) | 13 | +20.0% | +10.4% to +26.7% | 0 | 0 | -2.3% | 0 |
| latest print Q2 FY09 (2009-07-17 to 2009-10-09) | 13 | +0.7% | -4.1% to +17.4% | 0 | 0 | -6.2% | 0 |
| latest print Q3 FY09 (2009-10-16 to 2009-12-31) | 12 | -2.8% | -12.3% to +6.5% | 0 | 0 | -1.6% | 0 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -3.8% to +31.4%

## What the labels suggest (hypotheses only)

- **The calls that held made almost nothing.** The 13 returned -3.8% to +6.4% over two years, and beat SPY by 6.0 to 15.6 points because SPY fell further.
- **One break decided 2008.** The two-year return drops from -0.2% (2008-04-18) to -17.1% (2008-04-25), when the two-year window starts to end after the price fell in late April 2010.
  The 25 dates from 2008-04-25 to 2008-10-10 returned -35.3% to -8.4%.
- **A price below the floor was not enough.** All 54 dates below the EPP floor (2008-11-21 on) missed the hurdle and trailed SPY; their median was +4.6%. The floor of 16 times earnings is a level
  of 1998-2007, and the share stood at 13-16 times for most of 2009.
- **The model's confidence did not help the call, but it did rank returns.** The 34 dates with an adjusted gap of 1.0 or more returned a median of +9.1% and none held. The 32 CHEAP dates with a gap under 0.5 returned
  -21.5%, and they hold all 13 calls that were right, because SPY was the easier test in early 2008.
- **FAIR and RICH were no worse guides than CHEAP.** Six of the seven FAIR dates returned -35.3% to -31.6%, and the two RICH dates about zero. FAIR came within a few points of price of CHEAP all
  through July to October 2008.
- **The company met its ranges and the share still lagged.** The EPS range rose at every release of the two years, while the multiple fell from 21 to 15 times.
- **Scenario landing:** BEAR on 89 dates and BASE on 16; none reached BULL.
- One stock over two years tests when, not which. "A steady grower called CHEAP against a ten-year multiple trails a market rebound" is a hypothesis to test on other tickers, not a rule.

# BAX 2010-2013: hindsight findings (labels, never inputs)

Written the same way, after the 209 models, the README part and the firewall result were committed and pushed. Tables: `python3 retro/generators/bax/findings_tables.py 2010,2011,2012,2013`.
All 209 dates have 1-, 2- and 3-year outcomes. Horizons that end after 2015-07-01 carry the factor Yahoo books on that day (1841:1000), so the shares handed out then count at that factor.

**Summary.** 88 of the 206 CHEAP calls held over two years: 71 cleared the hurdle and 57 beat SPY. They lie between 2010-04-30 and 2012-08-31. No CHEAP date after 2012-08-31 held. Both RICH calls (2013-05-17 and 07-12)
held. The median date returned +26.3% over two years and trailed SPY by 10.1 points.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +29.0% | -12.7% to +44.0% | 19 | 31 | +13.5% | 33 |
| latest print Q3 FY09 (2010-01-08 to 2010-01-22) | 3 | -11.1% | -12.7% to -6.2% | 0 | 0 | -8.1% | 0 |
| latest print Q4 FY09 (2010-01-29 to 2010-04-16) | 12 | +5.1% | -4.2% to +6.9% | 0 | 0 | -4.5% | 0 |
| latest print Q1 FY10 (2010-04-23 to 2010-07-16) | 13 | +28.5% | +14.8% to +35.4% | 3 | 8 | +30.5% | 9 |
| latest print Q2 FY10 (2010-07-23 to 2010-10-15) | 13 | +35.6% | +30.5% to +44.0% | 9 | 12 | +21.9% | 13 |
| latest print Q3 FY10 (2010-10-22 to 2010-12-31) | 11 | +34.9% | +25.4% to +39.8% | 7 | 11 | +12.0% | 11 |

3y (52 dates with one): 22 of 52 cleared, 23 beat SPY; range +15.4% to +89.9%

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | +33.9% | +21.6% to +48.8% | 30 | 18 | +18.0% | 33 |
| latest print Q3 FY10 (2011-01-07 to 2011-01-21) | 3 | +41.2% | +40.9% to +44.4% | 3 | 3 | +18.0% | 3 |
| latest print Q4 FY10 (2011-01-28 to 2011-04-15) | 12 | +38.7% | +33.4% to +46.6% | 12 | 12 | +14.9% | 12 |
| latest print Q1 FY11 (2011-04-21 to 2011-07-15) | 13 | +26.0% | +21.6% to +29.2% | 0 | 3 | +8.6% | 3 |
| latest print Q2 FY11 (2011-07-22 to 2011-10-14) | 13 | +34.4% | +22.5% to +44.3% | 8 | 0 | +25.0% | 8 |
| latest print Q3 FY11 (2011-10-21 to 2011-12-30) | 11 | +41.5% | +25.1% to +48.8% | 7 | 0 | +37.2% | 7 |

3y (52 dates with one): 8 of 52 cleared, 3 beat SPY; range +31.0% to +63.0%

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +30.0% | +10.9% to +56.1% | 22 | 8 | +19.9% | 22 |
| latest print Q3 FY11 (2012-01-06 to 2012-01-20) | 3 | +43.5% | +39.4% to +45.4% | 3 | 0 | +35.3% | 3 |
| latest print Q4 FY11 (2012-01-27 to 2012-04-13) | 12 | +26.6% | +17.3% to +30.3% | 0 | 0 | +19.9% | 0 |
| latest print Q1 FY12 (2012-04-20 to 2012-07-13) | 13 | +47.5% | +37.9% to +56.1% | 13 | 8 | +32.0% | 13 |
| latest print Q2 FY12 (2012-07-20 to 2012-10-12) | 13 | +32.1% | +23.8% to +42.9% | 6 | 0 | +19.7% | 6 |
| latest print Q3 FY12 (2012-10-19 to 2012-12-28) | 11 | +15.9% | +10.9% to +20.6% | 0 | 0 | +10.1% | 0 |

3y (52 dates with one): 1 of 52 cleared, 0 beat SPY; range +8.1% to +52.9%

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-12-31) | 49 | +5.8% | -2.3% to +13.3% | 0 | 0 | +2.3% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2013-01-11 to 2013-01-11) | 1 | +10.7% | +10.7% to +10.7% | 0 | 0 | +4.9% | 0 |
| class RICH, legacy tier BUY (2013-05-17 to 2013-07-12) | 2 | +1.1% | +0.6% to +1.1% | 0 | 0 | -1.3% | 2 |
| class FAIR, legacy tier BUY (2013-05-24 to 2013-05-24) | 1 | -0.1% | -0.1% to -0.1% | 0 | 0 | +0.5% | 0 |
| latest print Q3 FY12 (2013-01-04 to 2013-01-18) | 3 | +12.9% | +10.7% to +13.3% | 0 | 0 | +5.7% | 0 |
| latest print Q4 FY12 (2013-01-25 to 2013-04-12) | 12 | +6.1% | -0.1% to +10.9% | 0 | 0 | +5.1% | 0 |
| latest print Q1 FY13 (2013-04-19 to 2013-07-12) | 13 | +4.1% | -1.3% to +9.7% | 0 | 0 | +2.0% | 2 |
| latest print Q2 FY13 (2013-07-19 to 2013-10-11) | 13 | +0.8% | -2.3% to +11.6% | 0 | 0 | -0.4% | 0 |
| latest print Q3 FY13 (2013-10-18 to 2013-12-31) | 12 | +6.9% | +0.4% to +13.1% | 0 | 0 | +2.7% | 0 |

3y (53 dates with one): 0 of 53 cleared, 10 beat SPY; range +2.9% to +45.4%

## What the labels suggest for 2010-2013 (hypotheses only)

- **The fall of April 2010 made the entry.** On 2010-04-22 the EPS range was cut by $0.28 and the price fell to the 40s; the 15 dates up to 2010-04-16 held no call, and 33 of the 37 dates after it in 2010 did.
- **This time the EPP floor sorted the dates.** 110 CHEAP dates below the floor returned a median of +34.1% and 78 held; 96 at or above it returned +10.9% and 10 held. In 2008-2009 it did not: all 54 dates below it failed. The two
  ranges together do not support a rule.
- **A larger adjusted gap was not a better call.** The CHEAP dates with a gap of 1.0 or more returned +24.8% (12 of 35 held), those between 0.5 and 1.0 +35.9% (47 of 65), those under zero +8.2% (none of 36).
- **CHEAP on a ten-year median wore out.** From September 2012 the share stood at 13-16 times against a median of 16 that still held the years before 2008. Those CHEAP dates cleared nothing and beat nothing. A
  three-year window calls most of them RICH; that is a comparison made with hindsight, not a reason to change the window.
- **Against SPY it was mostly a miss.** SPY returned a median of +44% over the two years from 2012 dates, and 8 of those 52 dates beat it.
- **The guides with Gambro did not matter for the call.** BASE of +12.5% and +15.5% a year sits on 25 dates that all missed; they were CHEAP without it as well.
- **Scenario landing:** BASE on 150 dates and BEAR on 59 (36 in 2010, 23 in 2013); none reached BULL.
- One stock again: these are hypotheses to test on other tickers, not rules.
