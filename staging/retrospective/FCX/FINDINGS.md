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

# FCX 2014-2017: findings (HINDSIGHT)

**Everything here uses prices from after the as-of dates:** labels and hypotheses, never inputs to a fact sheet, a builder, a threshold or
another ticker's models. Nothing in the build was changed after they were computed (2026-12-23). Tables:
`retro/generators/fcx/findings_tables.py 2014,2015,2016,2017`; per date: `SERIES.md`.

The 209 dates (2014-01-03 to 2017-12-29) were 141 CHEAP, 54 RICH and 14 FAIR. The call held on 101 of them: all 54 RICH, 47 of the CHEAP, no FAIR.

## Two-year total returns

| Group | Dates | Median | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 | Call held |
|---|---|---|---|---|---|---|---|
| all | 209 | -19.9% | -83.8% to +407.4% | 46 | 42 | -6.6% | 101 |
| 2014 | 52 | -64.7% | -83.8% to -26.8% | 0 | 0 | -66.7% | 36 |
| 2015 | 53 | -16.9% | -49.0% to +180.1% | 16 | 17 | -31.0% | 35 |
| 2016 | 52 | +38.7% | -31.7% to +407.4% | 30 | 25 | +47.4% | 30 |
| 2017 | 52 | -17.6% | -40.3% to +16.5% | 0 | 0 | -5.1% | 0 |
| CHEAP | 141 | +3.4% | -83.8% to +407.4% | 46 | 42 | +15.1% | 47 |
| FAIR | 14 | -38.8% | -60.3% to -24.7% | 0 | 0 | -55.2% | 0 |
| RICH | 54 | -63.7% | -83.8% to -13.7% | 0 | 0 | -62.2% | 54 |
| CHEAP, 2015-07-10 to 2016-11-04 | 70 | +52.1% | -23.9% to +407.4% | 46 | 42 | +47.1% | 47 |
| CHEAP, 2016-11-11 to 2017-12-29 | 60 | -18.5% | -40.3% to +16.5% | 0 | 0 | +0.7% | 0 |

135 dates lost money over two years. Over three years 15 cleared the hurdle and 23 beat SPY. The largest drawdown within two years was -90.4%
(2014 dates) and -34.1% at best. The two-year price landed at the BEAR scenario on 126 dates and at BASE on 83, never at BULL.

## By distance to the EPP floor, and by robustness

| Group | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|---|
| more than 50% below the floor | 13 | +180.1% | +82.2% to +407.4% | 13 | 13 |
| 30-50% below | 34 | +48.4% | +6.6% to +93.0% | 27 | 22 |
| 10-30% below | 38 | +17.5% | -14.2% to +66.3% | 6 | 7 |
| within 10% of it | 43 | -22.6% | -40.3% to +1.3% | 0 | 0 |
| 10-50% above | 32 | -33.7% | -49.0% to -13.7% | 0 | 0 |
| more than 50% above | 49 | -65.0% | -83.8% to -36.8% | 0 | 0 |
| CHEAP, one class in all eight variants | 128 | +17.5% | -40.3% to +407.4% | 46 | 42 |
| CHEAP, class changes in a variant | 13 | -63.0% | -83.8% to -1.2% | 0 | 0 |

The 13 dates more than 50% below the floor are the same 13 with a negative Ratio B (2015-12-04 to 2016-02-26). All 46 dates that cleared the hurdle
fall between 2015-08-07 and 2016-10-14: one episode, the collapse and recovery of copper, oil and FCX's balance sheet, not 46 observations.

## Hypotheses, to be tested on other tickers and periods, never fitted here

1. **The distance to the floor ranked the returns a third time.** The median falls in every step from +180.1% to -65.0%. In 2008-2009 and here
   only prices below the floor cleared the hurdle, and nearly always by 30% or more; 2010-2013 had none that far down. Two price
   collapses of one stock are two observations.
2. **RICH worked here, for the first time in this series.** All 54 dates lost money. They sit in one seventeen-month decline, so they are one call.
3. **CHEAP on a stale anchor failed once the price had recovered.** The 60 dates from 2016-11-11 rest on 2013's $2.44 while FY2016 was a loss; none
   cleared the hurdle or beat SPY. The adjusted-earnings sensitivity in the README, run before any outcome, reads most of 2017 as RICH.
   Its score was not computed.
4. **A CHEAP that changes class in a robustness variant was weaker again** (median -63.0% against +17.5%), as in 2010-2013.
5. **BUY meant little:** 142 dates carried it, across returns from -42% to +407%.
