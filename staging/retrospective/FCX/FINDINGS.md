# FCX 2008-2009: findings (HINDSIGHT)

**Everything here uses prices from after the as-of dates.** These are labels and hypotheses. They are never inputs to a fact sheet, a
builder, a threshold or another ticker's models, and nothing in the FCX build was changed after they were computed (2026-12-22). Tables:
`retro/generators/fcx/findings_tables.py 2008,2009`; per date: `SERIES.md`.

All 105 dates (2008-01-04 to 2009-12-31) were CHEAP and BUY, so the class separates nothing. The only variation is in how far the price
stood below the model's floor.

## Two-year total returns

| Group | Dates | Median | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 |
|---|---|---|---|---|---|---|
| all | 105 | +23.4% | -46.3% to +553.9% | 50 | 60 | |
| 2008 | 52 | -17.7% | -46.3% to +553.9% | 14 | 22 | -30.5% |
| 2009 | 53 | +95.9% | -13.8% to +394.9% | 36 | 38 | +72.2% |
| Q3 2007 print (2008-01-04 to 2008-01-18) | 3 | -4.9% | -14.5% to +2.0% | 0 | 3 | -40.0% |
| Q4 2007 print (2008-01-25 to 2008-04-18) | 13 | -19.2% | -27.6% to -8.1% | 0 | 2 | -36.1% |
| Q1 2008 print (2008-04-25 to 2008-07-18) | 13 | -41.7% | -46.3% to -30.4% | 0 | 0 | -38.1% |
| Q2 2008 print (2008-07-24 to 2008-10-17) | 13 | +7.8% | -23.7% to +200.5% | 4 | 7 | +0.8% |
| Q3 2008 print (2008-10-23 to 2008-12-26) | 10 | +395.5% | +229.3% to +553.9% | 10 | 10 | +244.1% |
| Q3 2008 print (2009-01-02 to 2009-01-23) | 4 | +385.8% | +315.2% to +394.9% | 4 | 4 | +239.9% |
| Q4 2008 print (2009-01-28 to 2009-04-17) | 12 | +212.3% | +142.5% to +288.9% | 12 | 12 | +158.0% |
| Q1 2009 print (2009-04-24 to 2009-07-17) | 13 | +107.4% | +73.9% to +175.1% | 13 | 13 | +90.4% |
| Q2 2009 print (2009-07-23 to 2009-10-16) | 13 | +35.7% | -2.6% to +93.7% | 7 | 9 | +54.9% |
| Q3 2009 print (2009-10-23 to 2009-12-31) | 11 | +3.1% | -13.8% to +23.4% | 0 | 0 | +22.1% |

The call held (hurdle cleared or SPY beaten) on 60 of 105 dates. Over three years 32 cleared the hurdle and 56 beat SPY. The largest
drawdown within two years was -86.7% on the January 2008 dates and -34.0% at best. The two-year price landed at the BEAR scenario on the 29
dates to 2008-07-18 and at BASE on the 76 after.

## By distance to the EPP floor on the as-of date

| Price against the floor | Dates | Cleared 15%/yr | Beat SPY | Median 2-yr return |
|---|---|---|---|---|
| more than 50% below | 33 | 33 | 33 | +258.7% |
| 30-50% below | 19 | 17 | 17 | +81.5% |
| 10-30% below | 27 | 0 | 7 | -2.6% |
| from 10% below to above it | 26 | 0 | 3 | -29.0% |

The 50 dates that cleared the hurdle are consecutive, 2008-09-26 to 2009-09-04. They are one episode (the copper price collapse and
recovery), not 50 independent observations.

## Hypotheses, to be tested on other tickers and periods, never fitted here

1. **A commodity producer that looks cheap on record earnings is not a buy signal in itself.** The 29 dates to 2008-07-18 were CHEAP at
   11-17x earnings against an 18-20x median, and none cleared the hurdle.
2. **The size of the discount carried the information the class did not.** Within CHEAP, only prices at least 30% under the floor cleared the
   hurdle here. One cycle of one stock can't set a threshold.
3. **The median of a window that spans a transforming merger describes a company that no longer exists.** The five-year window
   (a sensitivity in the README, decided before any outcome) reads 27 of these dates as FAIR or RICH; whether it would have helped was not computed.
4. **An anchor two years old hid the earnings collapse.** FY2007's $7.41 stood through a year in which a quarter earned $0.11. It happened to
   resemble later earnings; with a slower recovery the same rule would have kept saying CHEAP.
5. **The bull scenarios were unusable** (over $400 against a price of $28-85 in 2009), so Ratio B stayed below 0.32 and gave no ranking.

# FCX 2010-2013: findings (HINDSIGHT)

**Everything here uses prices from after the as-of dates:** labels and hypotheses, never inputs to a fact sheet, a builder, a threshold or
another ticker's models. Nothing in the build was changed after they were computed (2026-12-22). Tables:
`retro/generators/fcx/findings_tables.py 2010,2011,2012,2013`; per date: `SERIES.md`.

The 209 dates (2010-01-08 to 2013-12-31) were 187 CHEAP and 22 FAIR. **The call held on 3 of them.** The model said CHEAP through most of a
four-year decline.

## Two-year total returns

| Group | Dates | Median | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 |
|---|---|---|---|---|---|---|
| all | 209 | -15.7% | -77.5% to +46.2% | 2 | 3 | -13.3% |
| 2010 | 52 | +3.5% | -40.3% to +46.2% | 2 | 3 | +7.7% |
| 2011 | 52 | -28.9% | -43.6% to +20.8% | 0 | 0 | -27.9% |
| 2012 | 52 | -5.9% | -24.9% to +28.0% | 0 | 0 | -11.7% |
| 2013 | 53 | -36.4% | -77.5% to -12.6% | 0 | 0 | -12.1% |
| CHEAP | 187 | -14.1% | -77.5% to +46.2% | 2 | 3 | -11.7% |
| FAIR | 22 | -35.2% | -64.4% to -3.8% | 0 | 0 | -32.9% |

145 dates lost money over two years. Over three years none cleared the hurdle or beat SPY. The largest drawdown within two years was -84.3%
(2013 dates) and -31.2% at best. The two-year price landed at the BEAR scenario on 134 dates and at BASE on 75, never at BULL. The three
dates that beat SPY are 2010-01-29, 2010-02-05 and 2010-02-12; only the first two cleared the hurdle.

## By distance to the EPP floor, and by robustness

| Group | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|---|
| under 10% above the floor, or below it | 12 | +16.2% | -6.2% to +46.2% | 2 | 2 |
| 10-30% above | 59 | +8.6% | -31.5% to +29.1% | 0 | 1 |
| 30-50% above | 63 | -13.3% | -40.4% to +12.6% | 0 | 0 |
| more than 50% above | 75 | -36.1% | -77.5% to -3.8% | 0 | 0 |
| one class in all eight variants | 132 | -2.0% | -43.6% to +46.2% | 2 | 3 |
| class changes in a variant | 77 | -30.1% | -77.5% to 0.0% | 0 | 0 |

The returns overlap by up to two years, so the 209 dates are a handful of independent episodes, not 209.

## Hypotheses, to be tested on other tickers and periods, never fitted here

1. **A low multiple of cyclical earnings kept saying CHEAP while the earnings fell.** EPS went from $4.78 (FY11) to $3.19 (FY12), and the anchor followed
   a year late each time. It repeats hypothesis 1 of 2008-2009.
2. **The distance to the floor ranked the returns again, and the class did not.** The median falls in every step from +16.2% to -36.1%. In
   2008-2009 only prices at least 30% under the floor cleared the hurdle; here the price was never more than 3% under it, and 2 of 209 cleared.
3. **A CHEAP that fails one robustness variant was weaker** (median -30.1% against -2.0%). It overlaps with hypothesis 2 and with 2013.
4. **Growth bought with debt and shares read as growth.** Q3 2013's +39.6% revenue growth, mostly the oil and gas business, moved the class from FAIR back
   to CHEAP on 2013-10-23, and those 11 dates have the worst median (-71.7%).
5. **Bull scenarios built from a $0.26-1.07 base** held Ratio B under 0.7 until 2013 and signalled BUY on 184 dates, so Ratio B gave no warning.
