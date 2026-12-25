# MDT 2008-2009: hindsight findings (labels, never inputs)

Everything here comes from `outcome.json`, written only after the models, the README section and the firewall result were committed and pushed. These are hypotheses about the method:
no fact sheet, builder, engine or rule may use them. Tables: `python3 retro/generators/mdt/findings_tables.py 2008,2009`. All 105 dates have 6-month, 1-, 2- and 3-year outcomes. Returns
include dividends. The hurdle of 15% a year is +32.2% over two years. "Call held" means that a CHEAP date cleared the hurdle or beat SPY.

**Summary.** Every date was CHEAP and BUY, and 32 of the 105 calls held over two years: 21 by beating SPY and 11 by clearing the hurdle, never both. No date from
2008-05-30 on beat SPY.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -8.5% | -37.5% to +25.7% | 0 | 21 | -21.3% | 21 |
| FY08E $2.41 (2008-01-04 to 2008-05-16) | 20 | -6.4% | -10.6% to +0.2% | 0 | 20 | -22.3% | 20 |
| FY09E $2.6 (2008-05-21 to 2008-12-26) | 32 | -21.4% | -37.5% to +25.7% | 0 | 1 | -20.7% | 1 |
| latest print Q2 FY08 (2008-01-04 to 2008-02-15) | 7 | -6.7% | -10.6% to +0.2% | 0 | 7 | -24.7% | 7 |
| latest print Q3 FY08 (2008-02-20 to 2008-05-16) | 13 | -6.4% | -10.4% to -1.3% | 0 | 13 | -22.1% | 13 |
| latest print Q4 FY08 (2008-05-21 to 2008-08-15) | 13 | -25.8% | -31.2% to -16.9% | 0 | 1 | -21.8% | 1 |
| latest print Q1 FY09 (2008-08-20 to 2008-11-14) | 13 | -29.3% | -37.5% to -1.1% | 0 | 0 | -19.0% | 0 |
| latest print Q2 FY09 (2008-11-19 to 2008-12-26) | 6 | +21.4% | +13.2% to +25.7% | 0 | 0 | +27.4% | 0 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -39.6% to +31.3%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +17.0% | -17.8% to +64.3% | 11 | 0 | +8.1% | 11 |
| FY09E $2.6 (2009-01-02 to 2009-05-15) | 20 | +32.4% | +17.0% to +64.3% | 10 | 0 | +18.9% | 10 |
| FY10E $2.92 (2009-05-20 to 2009-11-20) | 27 | -1.8% | -12.6% to +36.5% | 1 | 0 | +1.9% | 1 |
| FY10E $3.195 (2009-11-25 to 2009-12-31) | 6 | -13.3% | -17.8% to -8.9% | 0 | 0 | -14.4% | 0 |
| latest print Q2 FY09 (2009-01-02 to 2009-02-13) | 7 | +18.8% | +17.0% to +26.1% | 0 | 0 | +17.8% | 0 |
| latest print Q3 FY09 (2009-02-18 to 2009-05-15) | 13 | +37.4% | +25.1% to +64.3% | 10 | 0 | +25.6% | 10 |
| latest print Q4 FY09 (2009-05-20 to 2009-08-21) | 14 | +17.5% | -12.6% to +36.5% | 1 | 0 | +8.1% | 1 |
| latest print Q1 FY10 (2009-08-26 to 2009-11-20) | 13 | -6.2% | -9.8% to +4.4% | 0 | 0 | -1.0% | 0 |
| latest print Q2 FY10 (2009-11-25 to 2009-12-31) | 6 | -13.3% | -17.8% to -8.9% | 0 | 0 | -14.4% | 0 |

3y (53 dates with one): 1 of 53 cleared, 0 beat SPY; range -0.4% to +61.1%

## What the labels suggest (hypotheses only)

- **The 2008 calls that held made nothing.** The 21 dates from 2008-01-04 to 2008-05-21 returned -16.9% to +0.2%, and beat SPY by 1.5 to 12.6 points because SPY fell further.
- **CHEAP was early.** On the 40 dates to 2008-10-03 the price was 10-21% under the EPP floor, and none cleared the hurdle; the median was -13.8% over two years. The price fell on
  to 8.3 times earnings in March 2009, from 19-21 times in January 2008.
- **Only the panic weeks cleared the hurdle.** The ten dates from 2009-02-27 to 2009-05-01 returned +32.4% to +64.3%, all above the hurdle and all behind SPY. One more, 2009-05-20, returned +36.5%.
  All 11 were 45% or more under the floor, but so were 39 dates that failed.
- **The model's own confidence pointed the wrong way.** The 39 dates with the widest adjusted gap (1.5 or more, May 2008 to February 2009) held once and returned a median of -16.9%. The 39 with a gap under 1.0 held 18 times
  and returned +6.7%. The wide gaps came from the growth of the Kyphon purchase and a weak dollar in the constant-currency and sales signals and in BASE.
- **The last dates failed although earnings grew.** From 2009-08-26 to the end of 2009, at 12-14 times earnings, the two-year returns were -17.8% to +4.4%. The company raised its EPS range in November 2009 and the
  multiple still fell.
- **Scenario landing:** BEAR on all 105. The ten-year window's multiples of 23-64 times did not come back within two years.
- One stock over two years tests when, not which. "A window full of growth-stock multiples calls a slowing company CHEAP for years" is a hypothesis to test on other tickers, not a rule.

# MDT 2010-2013: hindsight findings (labels, never inputs)

Written after the models, the README part and the firewall result of the range were committed and pushed. Tables: `python3 retro/generators/mdt/findings_tables.py 2010,2011,2012,2013`.
All 209 dates have 1-, 2- and 3-year outcomes.

**Summary.** 143 of the 191 CHEAP calls held over two years: 126 cleared the hurdle of +32.2%, 141 beat SPY and 124 did both. All 48 misses fall between 2010-01-08 and 2011-05-20. The two FAIR calls held. None of
the 16 RICH calls did.

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +7.9% | -13.0% to +38.0% | 7 | 11 | -1.9% | 13 |
| FY10E $3.195 (2010-01-08 to 2010-02-19) | 7 | -4.1% | -11.2% to +0.9% | 0 | 0 | -14.3% | 0 |
| FY10E $3.21 (2010-02-24 to 2010-05-21) | 13 | -8.3% | -13.0% to -1.9% | 0 | 0 | -16.2% | 0 |
| FY11E $3.5 (2010-05-26 to 2010-08-20) | 13 | +7.9% | -1.0% to +24.7% | 0 | 0 | -1.9% | 0 |
| FY11E $3.44 (2010-08-25 to 2010-11-19) | 13 | +30.1% | +23.6% to +38.0% | 6 | 7 | +12.9% | 9 |
| FY11E $3.41 (2010-11-24 to 2010-12-31) | 6 | +23.9% | +15.8% to +32.3% | 1 | 4 | +10.0% | 4 |
| latest print Q2 FY10 (2010-01-08 to 2010-02-19) | 7 | -4.1% | -11.2% to +0.9% | 0 | 0 | -14.3% | 0 |
| latest print Q3 FY10 (2010-02-24 to 2010-05-21) | 13 | -8.3% | -13.0% to -1.9% | 0 | 0 | -16.2% | 0 |
| latest print Q4 FY10 (2010-05-26 to 2010-08-20) | 13 | +7.9% | -1.0% to +24.7% | 0 | 0 | -1.9% | 0 |
| latest print Q1 FY11 (2010-08-25 to 2010-11-19) | 13 | +30.1% | +23.6% to +38.0% | 6 | 7 | +12.9% | 9 |
| latest print Q2 FY11 (2010-11-24 to 2010-12-31) | 6 | +23.9% | +15.8% to +32.3% | 1 | 4 | +10.0% | 4 |

3y (52 dates with one): 25 of 52 cleared, 19 beat SPY; range -0.1% to +77.4%

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | +45.4% | +16.4% to +81.6% | 32 | 43 | +17.5% | 43 |
| FY11E $3.41 (2011-01-07 to 2011-02-18) | 7 | +24.0% | +19.0% to +27.4% | 0 | 7 | +4.0% | 7 |
| FY11E $3.39 (2011-02-23 to 2011-05-20) | 13 | +22.0% | +16.4% to +26.5% | 0 | 4 | +3.6% | 4 |
| FY12E $3.37 (2011-05-25 to 2011-08-19) | 13 | +45.4% | +32.6% to +81.6% | 13 | 13 | +17.5% | 13 |
| FY12E $3.465 (2011-08-24 to 2011-12-30) | 19 | +67.7% | +55.4% to +77.9% | 19 | 19 | +41.4% | 19 |
| latest print Q2 FY11 (2011-01-07 to 2011-02-18) | 7 | +24.0% | +19.0% to +27.4% | 0 | 7 | +4.0% | 7 |
| latest print Q3 FY11 (2011-02-23 to 2011-05-20) | 13 | +22.0% | +16.4% to +26.5% | 0 | 4 | +3.6% | 4 |
| latest print Q4 FY11 (2011-05-25 to 2011-08-19) | 13 | +45.4% | +32.6% to +81.6% | 13 | 13 | +17.5% | 13 |
| latest print Q1 FY12 (2011-08-24 to 2011-11-18) | 13 | +68.4% | +57.3% to +77.9% | 13 | 13 | +41.4% | 13 |
| latest print Q2 FY12 (2011-11-23 to 2011-12-30) | 6 | +66.9% | +55.4% to +75.8% | 6 | 6 | +44.0% | 6 |

3y (52 dates with one): 44 of 52 cleared, 50 beat SPY; range +43.6% to +124.2%

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +62.5% | +41.4% to +85.5% | 52 | 52 | +44.9% | 52 |
| FY12E $3.465 (2012-01-06 to 2012-02-17) | 7 | +50.4% | +41.4% to +58.8% | 7 | 7 | +32.6% | 7 |
| FY12E $3.455 (2012-02-22 to 2012-05-18) | 13 | +61.4% | +53.7% to +69.2% | 13 | 13 | +43.4% | 13 |
| FY13E $3.66 (2012-05-23 to 2012-12-28) | 32 | +68.8% | +50.6% to +85.5% | 32 | 32 | +46.4% | 32 |
| latest print Q2 FY12 (2012-01-06 to 2012-02-17) | 7 | +50.4% | +41.4% to +58.8% | 7 | 7 | +32.6% | 7 |
| latest print Q3 FY12 (2012-02-22 to 2012-05-18) | 13 | +61.4% | +53.7% to +69.2% | 13 | 13 | +43.4% | 13 |
| latest print Q4 FY12 (2012-05-23 to 2012-08-17) | 13 | +68.9% | +59.8% to +75.9% | 13 | 13 | +50.6% | 13 |
| latest print Q1 FY13 (2012-08-22 to 2012-11-16) | 13 | +59.9% | +50.6% to +73.2% | 13 | 13 | +43.7% | 13 |
| latest print Q2 FY13 (2012-11-21 to 2012-12-28) | 6 | +81.6% | +74.8% to +85.5% | 6 | 6 | +48.9% | 6 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +58.6% to +121.8%

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-08-30) | 35 | +59.8% | +41.1% to +81.2% | 35 | 35 | +39.0% | 35 |
| class FAIR, legacy tier BUY (2013-09-06 to 2013-09-13) | 2 | +35.0% | +33.6% to +35.0% | 2 | 2 | +37.5% | 2 |
| class RICH, legacy tier BUY (2013-09-20 to 2013-12-31) | 16 | +37.8% | +30.8% to +41.7% | 14 | 16 | +31.2% | 0 |
| FY13E $3.66 (2013-01-04 to 2013-01-04) | 1 | +73.9% | +73.9% to +73.9% | 1 | 1 | +48.0% | 1 |
| FY13E $3.68 (2013-01-11 to 2013-05-17) | 19 | +70.7% | +57.1% to +81.2% | 19 | 19 | +43.9% | 19 |
| FY14E $3.825 (2013-05-22 to 2013-12-31) | 33 | +40.3% | +30.8% to +55.6% | 31 | 33 | +33.9% | 17 |
| latest print Q2 FY13 (2013-01-04 to 2013-02-15) | 7 | +64.6% | +57.1% to +74.0% | 7 | 7 | +38.0% | 7 |
| latest print Q3 FY13 (2013-02-20 to 2013-05-17) | 13 | +71.3% | +58.0% to +81.2% | 13 | 13 | +45.3% | 13 |
| latest print Q4 FY13 (2013-05-22 to 2013-08-16) | 13 | +47.1% | +41.1% to +55.6% | 13 | 13 | +35.2% | 13 |
| latest print Q1 FY14 (2013-08-21 to 2013-11-15) | 13 | +35.4% | +30.8% to +46.9% | 11 | 13 | +37.2% | 4 |
| latest print Q2 FY14 (2013-11-20 to 2013-12-31) | 7 | +38.8% | +37.8% to +41.7% | 7 | 7 | +31.1% | 0 |

3y (53 dates with one): 43 of 53 cleared, 53 beat SPY; range +31.2% to +86.4%

### What the labels suggest (hypotheses only)

- **CHEAP stopped being early in mid-2011.** Not one of the 20 dates to 2010-05-21 held; their median return was -8.1%, about 31 points behind SPY. From 2011-05-25 on, every CHEAP date held.
- **The discount to the EPP floor did not rank the calls.** The 31 dates 50% or more under the floor held 13 times, with a median of +23.9%. The 35 dates above the floor, all in 2013, held every time, with a median of +59.8%.
- **The adjusted gap pointed the wrong way again,** as in 2008-2009. The widest third of the CHEAP dates (a gap of 0.70 or more) held 25 of 63 times, the other two thirds 118 of 128.
- **RICH was wrong 16 times out of 16.** From 2013-09-20 the stock returned +30.8% to +41.7% over two years and beat SPY each time. The class turned because the high multiples of 2003 left the ten-year window,
  not because the business or the price changed much.
- **The shorter windows would have done worse.** A five-year window calls 74 more dates RICH, from 2011-04-29 to 2013-09-13. They returned +16.4% to +85.5% (median +58.8%), and 70 of them beat SPY.
- **Scenario landing:** BEAR on 95 dates and BASE on 114 (all of 2013 and all but one of 2012). No date reached BULL.
- These dates overlap: 209 weekly two-year returns of one stock are a handful of independent observations. "The label works once the old multiples have mostly left the window" is a hypothesis to test on other tickers, not
  a rule.

# MDT 2014-2017: hindsight findings (labels, never inputs)

Written after the models, the README part and the firewall result of the range were committed and pushed. Tables: `python3 retro/generators/mdt/findings_tables.py 2014,2015,2016,2017`.
All 208 dates have 1-, 2- and 3-year outcomes. "Call held" means here that a RICH date did not beat SPY over two years.

**Summary.** 127 of the 208 RICH calls held over two years. The median date returned +16.9%, 7 points behind SPY, and 57 dates cleared the hurdle of +32.2%. The calls failed at both ends: every date to 2014-11-14 and
every date from 2017-08-23 beat SPY. Between them 127 of 144 held.

### 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2014-01-10 to 2014-10-17) | 39 | +38.6% | +27.5% to +47.9% | 34 | 39 | +25.2% | 0 |
| class RICH, legacy tier ACCUMULATE (2014-09-12 to 2014-11-14) | 6 | +29.6% | +18.5% to +36.6% | 2 | 6 | +19.4% | 0 |
| class RICH, legacy tier WATCHLIST (2014-11-19 to 2014-12-26) | 6 | +4.2% | -0.5% to +16.9% | 0 | 1 | +9.6% | 5 |
| FY14E $3.825 (2014-01-10 to 2014-02-14) | 6 | +37.4% | +27.5% to +38.9% | 4 | 6 | +32.6% | 0 |
| FY14E $3.82 (2014-02-19 to 2014-05-16) | 13 | +36.2% | +27.5% to +41.1% | 10 | 13 | +27.1% | 0 |
| FY15E $4.05 (2014-05-21 to 2014-12-26) | 32 | +38.0% | -0.5% to +47.9% | 22 | 27 | +21.1% | 5 |
| latest print Q2 FY14 (2014-01-10 to 2014-02-14) | 6 | +37.4% | +27.5% to +38.9% | 4 | 6 | +32.6% | 0 |
| latest print Q3 FY14 (2014-02-19 to 2014-05-16) | 13 | +36.2% | +27.5% to +41.1% | 10 | 13 | +27.1% | 0 |
| latest print Q4 FY14 (2014-05-21 to 2014-08-15) | 13 | +42.7% | +32.8% to +47.9% | 13 | 13 | +22.8% | 0 |
| latest print Q1 FY15 (2014-08-20 to 2014-11-14) | 13 | +37.5% | +18.5% to +41.5% | 9 | 13 | +21.3% | 0 |
| latest print Q2 FY15 (2014-11-19 to 2014-12-26) | 6 | +4.2% | -0.5% to +16.9% | 0 | 1 | +9.6% | 5 |

3y (51 dates with one): 0 of 51 cleared, 36 beat SPY; range +14.2% to +51.8%

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2015-01-02 to 2015-01-30) | 4 | +7.5% | +3.4% to +8.9% | 0 | 0 | +12.0% | 4 |
| class RICH, legacy tier AVOID (2015-01-23 to 2015-12-31) | 49 | +12.1% | +1.2% to +24.1% | 0 | 4 | +6.7% | 45 |
| FY15E $4.05 (2015-01-02 to 2015-05-29) | 22 | +8.9% | +1.2% to +15.7% | 0 | 0 | +6.4% | 22 |
| FY16E $2.41 (2015-06-03 to 2015-12-31) | 31 | +13.5% | +6.6% to +24.1% | 0 | 4 | +8.1% | 27 |
| latest print Q2 FY15 (2015-01-02 to 2015-02-13) | 7 | +6.2% | +1.2% to +8.9% | 0 | 0 | +8.2% | 7 |
| latest print Q3 FY15 (2015-02-18 to 2015-05-29) | 15 | +9.3% | +4.5% to +15.7% | 0 | 0 | +5.6% | 15 |
| latest print Q4 FY15 (2015-06-03 to 2015-08-28) | 13 | +16.3% | +11.8% to +24.1% | 0 | 4 | +7.9% | 9 |
| latest print Q1 FY16 (2015-09-04 to 2015-11-27) | 13 | +11.8% | +6.6% to +22.1% | 0 | 0 | +9.4% | 13 |
| latest print Q2 FY16 (2015-12-04 to 2015-12-31) | 5 | +9.5% | +6.6% to +13.8% | 0 | 0 | +5.5% | 5 |

3y (53 dates with one): 1 of 53 cleared, 0 beat SPY; range +7.4% to +56.0%

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +13.5% | +2.2% to +39.9% | 2 | 6 | +4.3% | 46 |
| FY16E $2.41 (2016-01-08 to 2016-05-27) | 21 | +11.1% | +5.7% to +20.6% | 0 | 0 | +8.0% | 21 |
| FY17E $2.48 (2016-06-01 to 2016-12-30) | 31 | +15.2% | +2.2% to +39.9% | 2 | 6 | -1.5% | 25 |
| latest print Q2 FY16 (2016-01-08 to 2016-02-26) | 8 | +17.9% | +11.1% to +20.6% | 0 | 0 | +10.6% | 8 |
| latest print Q3 FY16 (2016-03-02 to 2016-05-27) | 13 | +9.5% | +5.7% to +12.0% | 0 | 0 | +6.7% | 13 |
| latest print Q4 FY16 (2016-06-01 to 2016-08-19) | 12 | +7.4% | +2.2% to +13.5% | 0 | 0 | -5.3% | 12 |
| latest print Q1 FY17 (2016-08-26 to 2016-11-18) | 13 | +16.8% | +13.5% to +19.7% | 0 | 0 | -1.1% | 13 |
| latest print Q2 FY17 (2016-11-23 to 2016-12-30) | 6 | +31.9% | +25.6% to +39.9% | 2 | 6 | +21.0% | 0 |

3y (52 dates with one): 6 of 52 cleared, 6 beat SPY; range +12.9% to +66.1%

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +21.9% | +8.8% to +45.4% | 19 | 25 | +12.6% | 27 |
| FY17E $2.48 (2017-01-06 to 2017-05-19) | 20 | +17.2% | +8.8% to +25.4% | 0 | 3 | +11.9% | 17 |
| FY18E $2.89 (2017-05-26 to 2017-12-29) | 32 | +37.7% | +11.8% to +45.4% | 19 | 22 | +17.2% | 10 |
| latest print Q2 FY17 (2017-01-06 to 2017-02-17) | 7 | +20.8% | +17.3% to +25.4% | 0 | 3 | +17.2% | 4 |
| latest print Q3 FY17 (2017-02-22 to 2017-05-19) | 13 | +12.9% | +8.8% to +21.9% | 0 | 0 | +8.9% | 13 |
| latest print Q4 FY17 (2017-05-26 to 2017-08-18) | 13 | +15.9% | +11.8% to +27.3% | 0 | 3 | +5.8% | 10 |
| latest print Q1 FY18 (2017-08-23 to 2017-11-17) | 13 | +40.4% | +34.0% to +45.4% | 13 | 13 | +18.9% | 0 |
| latest print Q2 FY18 (2017-11-22 to 2017-12-29) | 6 | +43.8% | +38.8% to +44.8% | 6 | 6 | +20.3% | 0 |

3y (52 dates with one): 7 of 52 cleared, 21 beat SPY; range +4.1% to +66.3%

### What the labels suggest (hypotheses only)

- **The legacy tier sorted these dates and the class did not.** All 208 are RICH. The 45 BUY and ACCUMULATE dates all beat SPY (BUY: median +38.6%). Of the 163 WATCHLIST and AVOID dates 127 held; the 153 AVOID dates
  returned a median of +14.8%, about 10 points behind SPY.
- **The adjusted gap pointed the right way,** unlike in 2008-2013. The least negative third of the dates returned a median of +36.3% and 52 of its 70 beat SPY; in the other two thirds 29 of 138 did.
- **The change of EPS basis did not make the calls.** On the old basis the dates were already RICH, and AVOID on every date from 2015-02-18; all 22 dates of early 2015 held. After the change the multiple reads about 30 times reported
  earnings on every date, so from there the label carries little information about the timing: it was the same in 2016, when the stock lagged, and in late 2017, when it did not.
- **RICH from 2013-09-20 to 2014-11-14 was wrong every time** (16 dates of the last range and 45 of this one). The price then stood at 14.5 to 17 times the company's EPS, about its ten-year median.
- **Scenario landing:** XBULL on 132 dates, BULL on 44 and BASE on 32, never BEAR. On reported earnings the scenario prices sit far below the stock, so a landing in XBULL from June 2015 says little.
- These dates overlap: 208 weekly two-year returns of one stock are a handful of independent observations. "Trust the tier over the class when the class does not move" is a hypothesis to test on other tickers, not a rule.

# MDT 2018-2021: hindsight findings (labels, never inputs)

Written after the models, the README part and the firewall result of the range were committed and pushed. Tables: `python3 retro/generators/mdt/findings_tables.py 2018,2019,2020,2021`.
All 209 dates have 1-, 2- and 3-year outcomes. "Call held" means here that a RICH date neither cleared the hurdle of +32.2% over two years nor beat SPY.

**Summary.** 159 of the 209 RICH calls held over two years. The median date returned +9.4%, about 28 points behind SPY. Of the 50 misses, 25 beat SPY and the other 25 cleared the hurdle in a stronger market. All but two of them
came before 2019-08-03; from 2019-08-09 on, 125 of 127 calls held.

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +20.1% | -0.7% to +54.2% | 11 | 22 | +17.0% | 28 |
| FY18E $2.89 (2018-01-05 to 2018-05-18) | 20 | +31.7% | -0.7% to +54.2% | 9 | 20 | +27.5% | 0 |
| FY19E $2.27 (2018-05-25 to 2018-12-28) | 32 | +14.9% | +7.2% to +34.7% | 2 | 2 | +14.3% | 28 |
| latest print Q2 FY18 (2018-01-05 to 2018-02-16) | 7 | +41.5% | +37.3% to +54.2% | 7 | 7 | +16.8% | 0 |
| latest print Q3 FY18 (2018-02-21 to 2018-05-18) | 13 | +22.0% | -0.7% to +44.8% | 2 | 13 | +28.1% | 0 |
| latest print Q4 FY18 (2018-05-25 to 2018-08-17) | 13 | +13.0% | +9.2% to +20.4% | 0 | 2 | +18.8% | 11 |
| latest print Q1 FY19 (2018-08-22 to 2018-11-16) | 13 | +15.8% | +7.2% to +25.1% | 0 | 0 | +8.2% | 13 |
| latest print Q2 FY19 (2018-11-21 to 2018-12-28) | 6 | +24.1% | +21.0% to +34.7% | 2 | 0 | +10.8% | 4 |

3y (52 dates with one): 17 of 52 cleared, 14 beat SPY; range +16.3% to +68.0%

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +31.7% | -8.4% to +54.8% | 24 | 3 | +14.4% | 28 |
| FY19E $2.27 (2019-01-04 to 2019-05-17) | 20 | +38.8% | +26.9% to +54.8% | 17 | 3 | +18.1% | 3 |
| FY20E $3.41 (2019-05-24 to 2019-12-27) | 32 | +24.8% | -8.4% to +42.5% | 7 | 0 | +12.5% | 25 |
| latest print Q2 FY19 (2019-01-04 to 2019-02-15) | 7 | +37.6% | +30.9% to +44.9% | 6 | 0 | +17.1% | 1 |
| latest print Q3 FY19 (2019-02-20 to 2019-05-17) | 13 | +40.3% | +26.9% to +54.8% | 11 | 3 | +19.4% | 2 |
| latest print Q4 FY19 (2019-05-24 to 2019-08-16) | 13 | +32.3% | +26.3% to +42.5% | 7 | 0 | +14.5% | 6 |
| latest print Q1 FY20 (2019-08-21 to 2019-11-15) | 13 | +19.9% | +9.1% to +28.3% | 0 | 0 | +11.3% | 13 |
| latest print Q2 FY20 (2019-11-20 to 2019-12-27) | 6 | +3.2% | -8.4% to +9.0% | 0 | 0 | +8.4% | 6 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -25.6% to +36.6%

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 53 | -4.6% | -29.9% to +48.4% | 2 | 0 | +7.1% | 51 |
| FY20E $3.41 (2020-01-03 to 2020-05-15) | 20 | +10.2% | -10.3% to +48.4% | 2 | 0 | +18.6% | 18 |
| FY21E $3.54 (2020-05-22 to 2020-12-31) | 33 | -9.6% | -29.9% to +13.4% | 0 | 0 | +0.8% | 33 |
| latest print Q2 FY20 (2020-01-03 to 2020-02-14) | 7 | -7.0% | -10.3% to -2.7% | 0 | 0 | +2.6% | 7 |
| latest print Q3 FY20 (2020-02-19 to 2020-05-15) | 13 | +14.5% | -7.4% to +48.4% | 2 | 0 | +21.1% | 11 |
| latest print Q4 FY20 (2020-05-22 to 2020-08-21) | 14 | +1.2% | -4.6% to +13.4% | 0 | 0 | +17.7% | 14 |
| latest print Q1 FY21 (2020-08-26 to 2020-11-20) | 13 | -15.0% | -21.6% to -8.7% | 0 | 0 | -2.6% | 13 |
| latest print Q2 FY21 (2020-11-25 to 2020-12-31) | 6 | -25.7% | -29.9% to -25.6% | 0 | 0 | -15.2% | 6 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -29.0% to +12.4%

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | -28.1% | -39.5% to -12.6% | 0 | 0 | -31.5% | 52 |
| FY21E $3.54 (2021-01-08 to 2021-05-21) | 20 | -26.2% | -31.7% to -20.6% | 0 | 0 | -23.4% | 20 |
| FY22E $2.66 (2021-05-28 to 2021-12-31) | 32 | -30.6% | -39.5% to -12.6% | 0 | 0 | -32.9% | 32 |
| latest print Q2 FY21 (2021-01-08 to 2021-02-19) | 7 | -25.8% | -28.2% to -20.6% | 0 | 0 | -20.3% | 7 |
| latest print Q3 FY21 (2021-02-24 to 2021-05-21) | 13 | -27.4% | -31.7% to -24.8% | 0 | 0 | -28.1% | 13 |
| latest print Q4 FY21 (2021-05-28 to 2021-08-20) | 13 | -28.1% | -33.2% to -23.4% | 0 | 0 | -33.3% | 13 |
| latest print Q1 FY22 (2021-08-25 to 2021-11-19) | 13 | -35.0% | -39.5% to -31.6% | 0 | 0 | -34.7% | 13 |
| latest print Q2 FY22 (2021-11-24 to 2021-12-31) | 6 | -15.1% | -26.3% to -12.6% | 0 | 0 | -20.9% | 6 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -33.7% to -11.1%

### What the labels suggest (hypotheses only)

- **RICH paid off late.** The label had been on since September 2013. The first 21 dates of 2018 still beat SPY. From June 2018 to July 2019 the stock mostly trailed SPY but often cleared the hurdle.
  Every date from 2020-04-09 on held, and the 52 dates of 2021 returned a median of -28.1%, all behind SPY.
- **Only two dates of 2020 cleared the hurdle, both near the March low.** 2020-03-20, 8% above the EPP floor and the closest of the range, returned +48.4%, and 2020-04-03 returned +36.0%. Both still trailed SPY by about 51 points.
  A three-year P/E window is the one encoding that would have called these two dates CHEAP and FAIR.
- **The distance to the floor pointed the wrong way.** The 70 dates furthest above it (146% or more, all before May 2019) held 31 times, with a median of +24.9%. The 70 closest (61% or less) held 68 times, with a median of -9.4%.
  The reason is the floor itself, which rose from 11 to 23 times earnings as the low multiples of 2008-2013 left the window.
- **The adjusted gap did not rank the dates.** By thirds, from most to least negative, 60, 42 and 57 calls held.
- **BASE for fiscal 2021 was far too low.** The frozen rule projected the pandemic quarter's -24.8% for two years, while the company grew 4.2% in fiscal 2021. The calls held all the same, because the multiple fell. The label was right
  for another reason than its text gave.
- **The class and the tier never moved,** so on these dates they say nothing about timing.
- **Scenario landing:** XBULL on 91 dates (2018-2019), BULL on 49 and BASE on 69 (17 in 2020 and all of 2021), never BEAR.
- These dates overlap: 209 weekly two-year returns of one stock are a handful of independent observations. "RICH on reported earnings needs a turn in the business before it pays" is a hypothesis to test on other tickers, not a rule.

# MDT 2022-2026: hindsight findings (labels, never inputs)

Written after the models, the README part and the firewall result of the range were committed and pushed. Tables: `python3 retro/generators/mdt/findings_tables.py 2022,2023,2024`.
Of the 259 dates, 155 (to 2024-12-20) have a 2-year outcome and 103 (to 2023-12-22) a 3-year one. "Call held" means that a RICH date neither cleared the hurdle of +32.2% over two years nor beat SPY, that a
CHEAP date did one of the two, and that a FAIR date ended within 15 points of SPY.

**Summary.** 123 of the 155 scored calls held: 123 of 133 RICH, 0 of 16 CHEAP and 0 of 6 FAIR. The median date returned +11.1%, about 32 points behind SPY, and only one date (2024-11-20) beat it.

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-09-16) | 35 | -11.4% | -21.5% to +7.1% | 0 | 0 | -19.8% | 35 |
| class FAIR, legacy tier WATCHLIST (2022-06-17 to 2022-12-30) | 6 | +10.7% | -3.2% to +13.9% | 0 | 0 | +7.6% | 0 |
| class CHEAP, legacy tier WATCHLIST (2022-09-23 to 2022-12-16) | 9 | +14.5% | +12.0% to +18.3% | 0 | 0 | +0.4% | 0 |
| class RICH, legacy tier WATCHLIST (2022-11-23 to 2022-12-02) | 2 | +16.1% | +15.6% to +16.1% | 0 | 0 | +6.7% | 2 |
| FY22E $2.66 (2022-01-07 to 2022-05-20) | 20 | -14.4% | -21.5% to -9.4% | 0 | 0 | -20.8% | 20 |
| FY23E $3.73 (2022-05-27 to 2022-12-30) | 32 | +7.9% | -11.4% to +18.3% | 0 | 0 | -6.9% | 17 |
| latest print Q2 FY22 (2022-01-07 to 2022-02-18) | 7 | -12.2% | -14.5% to -9.4% | 0 | 0 | -20.2% | 7 |
| latest print Q3 FY22 (2022-02-23 to 2022-05-20) | 13 | -17.3% | -21.5% to -11.6% | 0 | 0 | -23.2% | 13 |
| latest print Q4 FY22 (2022-05-27 to 2022-08-19) | 13 | -7.6% | -11.4% to -3.2% | 0 | 0 | -11.4% | 12 |
| latest print Q1 FY23 (2022-08-24 to 2022-11-18) | 13 | +12.3% | +5.1% to +18.3% | 0 | 0 | -1.2% | 3 |
| latest print Q2 FY23 (2022-11-23 to 2022-12-30) | 6 | +13.9% | +9.6% to +16.1% | 0 | 0 | +8.8% | 2 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -19.8% to +38.6%

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2023-01-06 to 2023-11-10) | 16 | +12.2% | -1.5% to +43.6% | 3 | 0 | +1.1% | 13 |
| class CHEAP, legacy tier WATCHLIST (2023-03-03 to 2023-04-14) | 5 | +15.6% | +10.1% to +19.7% | 0 | 0 | +6.0% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2023-03-10 to 2023-03-17) | 2 | +29.5% | +26.3% to +29.5% | 0 | 0 | +10.9% | 0 |
| class RICH, legacy tier AVOID (2023-05-26 to 2023-12-29) | 29 | +20.7% | +3.8% to +39.6% | 6 | 0 | +7.6% | 23 |
| FY23E $3.73 (2023-01-06 to 2023-05-19) | 20 | +12.2% | -1.5% to +29.5% | 0 | 0 | +2.3% | 13 |
| FY24E $2.82 (2023-05-26 to 2023-12-29) | 32 | +23.3% | +3.8% to +43.6% | 9 | 0 | +9.2% | 23 |
| latest print Q2 FY23 (2023-01-06 to 2023-02-17) | 7 | +15.2% | +5.6% to +18.7% | 0 | 0 | +2.3% | 7 |
| latest print Q3 FY23 (2023-02-22 to 2023-05-19) | 13 | +11.2% | -1.5% to +29.5% | 0 | 0 | +1.8% | 6 |
| latest print Q4 FY23 (2023-05-26 to 2023-08-18) | 13 | +8.6% | +3.8% to +20.7% | 0 | 0 | +0.6% | 13 |
| latest print Q1 FY24 (2023-08-23 to 2023-11-17) | 13 | +32.0% | +17.5% to +43.6% | 6 | 0 | +16.0% | 7 |
| latest print Q2 FY24 (2023-11-22 to 2023-12-29) | 6 | +34.7% | +23.5% to +36.3% | 3 | 0 | +11.9% | 3 |

3y (51 dates with one): 1 of 52 cleared, 0 beat SPY; range -4.3% to +55.7%

### 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 51 | +12.9% | -4.8% to +26.2% | 0 | 1 | +8.5% | 50 |
| FY24E $2.82 (2024-01-05 to 2024-05-17) | 20 | +15.9% | -4.8% to +26.2% | 0 | 0 | +9.4% | 20 |
| FY25E $2.76 (2024-05-24 to 2024-12-20) | 31 | +11.7% | -2.4% to +25.6% | 0 | 1 | +7.5% | 30 |
| latest print Q2 FY24 (2024-01-05 to 2024-02-16) | 7 | +22.8% | +17.3% to +26.2% | 0 | 0 | +6.1% | 7 |
| latest print Q3 FY24 (2024-02-21 to 2024-05-17) | 13 | +11.0% | -4.8% to +23.5% | 0 | 0 | +10.8% | 13 |
| latest print Q4 FY24 (2024-05-24 to 2024-08-16) | 13 | +11.7% | -2.4% to +14.9% | 0 | 0 | +13.1% | 13 |
| latest print Q1 FY25 (2024-08-21 to 2024-11-15) | 13 | +9.5% | +4.3% to +24.0% | 0 | 0 | +1.3% | 13 |
| latest print Q2 FY25 (2024-11-20 to 2024-12-20) | 5 | +18.7% | +16.8% to +25.6% | 0 | 1 | +7.7% | 4 |

3y: none yet

### What the labels suggest (hypotheses only)

- **RICH held again.** Nine of its ten misses are dates of October to December 2023 at $69-80, the low of the range. They cleared the hurdle but still trailed SPY by 12 to 27 points. The tenth is the one date that beat SPY.
- **CHEAP failed on all 16 scored dates** (2022-09-23 to 2023-04-14). They returned +10.1% to +29.5%, a positive result but always short of the hurdle and 17 to 50 points behind SPY. The label rested on fiscal 2022's $3.73, and the
  next two years earned $2.82 and $2.76.
- **The same trap was open on the other side.** RICH in October 2023 stood on the low $2.82, and those were the best entries of the range.
- **Distance to the EPP floor:** the 51 dates closest to it held 26 times, the 51 furthest 51 times.
- **The dates without a 2-year outcome:** the 10 CHEAP dates of May to August 2025 gained a median of 16.0% in six months and lost 3.5% over one year; none beat SPY over the year. The 15 CHEAP dates of 2026 with six months behind them gained
  a median of 16.2%, and 10 beat SPY. That is too short to judge the label.
- **Scenario landing:** BASE on 120 dates, BULL on 35, never BEAR or XBULL.
- These dates overlap: 155 weekly two-year returns of one stock are about one and a half independent observations.

# MDT across 2008-2026 (HINDSIGHT)

Computed on 2026-12-25 by `python3 retro/tools/all_years_summary.py MDT` from the archived models and outcomes; nothing was rebuilt. Labels and hypotheses, **never inputs**. "The same call on every date" is the share of
all scored dates on which that label would have been right: a label adds information only above it. The 886 scored dates overlap heavily: they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 312 | 175 (56%) | 38% | +24.4% | +1.9 | 52% |
| FAIR | 8 | 2 (25%) | 29% | +11.0% | -42.7 | 25% |
| RICH | 566 | 409 (72%) | 62% | +14.0% | -20.6 | 22% |
| All | 886 | 586 (66%) |  | +16.1% | -16.2 | 32% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 29.91-56.01 | 52/0/0 | -8.6% | -12.2 | 0 | 21 of 52 |
| 2009 | 24.92-44.12 | 53/0/0 | +17.0% | -26.5 | 11 | 11 of 53 |
| 2010 | 31.87-45.99 | 52/0/0 | +7.3% | -22.2 | 7 | 13 of 52 |
| 2011 | 31.29-42.69 | 52/0/0 | +44.8% | +11.4 | 32 | 43 of 52 |
| 2012 | 36.11-44.67 | 52/0/0 | +62.2% | +19.1 | 52 | 52 of 52 |
| 2013 | 42.66-58.55 | 35/2/16 | +47.1% | +20.4 | 51 | 37 of 53 |
| 2014 | 55.59-75.04 | 0/0/51 | +37.4% | +24.7 | 36 | 5 of 51 |
| 2015 | 66.53-78.50 | 0/0/53 | +11.8% | -9.5 | 0 | 49 of 53 |
| 2016 | 71.23-88.36 | 0/0/52 | +13.5% | -26.3 | 2 | 46 of 52 |
| 2017 | 72.87-89.20 | 0/0/52 | +21.5% | -0.7 | 19 | 27 of 52 |
| 2018 | 76.55-98.37 | 0/0/52 | +19.9% | -5.6 | 11 | 28 of 52 |
| 2019 | 84.22-113.74 | 0/0/52 | +31.3% | -17.9 | 24 | 28 of 52 |
| 2020 | 77.46-119.26 | 0/0/53 | -4.6% | -34.8 | 2 | 51 of 53 |
| 2021 | 100.63-134.63 | 0/0/52 | -28.1% | -32.3 | 0 | 52 of 52 |
| 2022 | 76.72-112.52 | 9/6/37 | -7.8% | -41.3 | 0 | 37 of 52 |
| 2023 | 69.43-90.95 | 7/0/45 | +16.8% | -31.0 | 9 | 36 of 52 |
| 2024 | 77.61-92.24 | 0/0/51 | +12.9% | -26.1 | 0 | 50 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 353 | +33.6% | +8.5 | 62% |
| tier ACCUMULATE | 8 | +28.6% | +15.4 | 75% |
| tier WATCHLIST | 48 | +11.7% | -37.2 | 2% |
| tier AVOID | 477 | +12.1% | -23.2 | 13% |
| price below the EPP floor | 290 | +18.9% | -6.7 | 44% |
| price above the EPP floor | 596 | +14.9% | -17.6 | 27% |
| CHEAP on the highest EPS of the history | 296 | +25.4% | +3.8 | 55% |
| CHEAP on a lower EPS | 16 | +15.1% | -39.4 | 0% |
| label holds in every robustness variant | 738 | +14.5% | -18.1 | 28% |
| label changes in some variant | 148 | +36.2% | +13.7 | 56% |

- **CHEAP and RICH beat their base rates.** CHEAP was right on 56% of its dates against 38% for calling every date CHEAP, RICH on 72% against 62%. FAIR has 8 dates and says nothing. The stock beat SPY on 32% of all dates.
- **CHEAP worked in one stretch.** 2011 to 2013 hold 130 of its 175 right calls; in 2022 and 2023 it was right on none of 16.
- **RICH came early and held late.** It was right on 5 of 51 dates in 2014, 95 of 105 in 2015-2016, 83 of 156 in 2017-2019 and 226 of 238 from 2020 on.
- **The entry price ranked the returns best** (Spearman -0.46), then Ratio B (-0.28), the P/E percentile (-0.21) and the EPP gap (-0.13). The adjusted gap (+0.09) told almost nothing and the proxy composite (-0.29) has the wrong sign.
  Inside a year, a lower entry price raises the return by arithmetic, so the count of years is the weaker test.
- **Below the EPP floor** 127 of 290 dates beat SPY, above it 160 of 596. The floor worked in 2011-2012 (95 of 104) and failed in 2009 (0 of 53) and 2022-2023 (0 of 29).
- **CHEAP needs record earnings here:** on the highest EPS of the history it beat SPY on 162 of 296 dates, on a lower EPS on 0 of 16.
- **The EPS basis changes in fiscal 2015** (the company's figure before, reported EPS after), and with it the median multiple. All 312 scored CHEAP dates but 16 lie before the seam and most RICH dates after it, so the two labels also compare two bases.
- **The kind** is DURABLE throughout.
- **Not scored yet:** 104 dates from 2024-12-27 on, 50 CHEAP, 19 FAIR and 35 RICH. The 52 with one year behind them did poorly under every label (medians of -3.5%, +1.2% and +3.1%). The last date, 2026-12-18 at $93.21, is CHEAP with the tier
  ACCUMULATE.
- **Hypotheses, to test elsewhere and never to fold into MDT's method:** (1) a device maker's CHEAP pays when its reported EPS is about to grow, not when it rests on a peak year; (2) RICH after a deal that dilutes reported EPS measures the charges as much
  as the price; (3) the distance to the floor means little once the multiples of a different EPS basis are in the window.
