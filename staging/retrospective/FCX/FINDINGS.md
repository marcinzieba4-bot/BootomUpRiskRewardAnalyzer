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

# FCX 2018-2021: findings (HINDSIGHT)

**Everything here uses prices from after the as-of dates:** labels and hypotheses, never inputs to a fact sheet, a builder, a threshold or
another ticker's models. Nothing in the build was changed after they were computed (2026-12-23). Tables:
`retro/generators/fcx/findings_tables.py 2018,2019,2020,2021`; per date: `SERIES.md`.

The 209 dates (2018-01-05 to 2021-12-31) were 132 RICH, 65 CHEAP and 12 FAIR. The call held on 64 of them: 41 of the CHEAP, 23 of the RICH, no FAIR.

## Two-year total returns

| Group | Dates | Median | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 | Call held |
|---|---|---|---|---|---|---|---|
| all | 209 | +75.7% | -67.0% to +777.8% | 123 | 162 | +27.7% | 64 |
| 2018 | 52 | -25.2% | -67.0% to +149.9% | 12 | 15 | -35.3% | 25 |
| 2019 | 52 | +225.8% | +143.2% to +342.3% | 52 | 52 | +140.3% | 7 |
| 2020 | 53 | +158.5% | +49.2% to +777.8% | 53 | 53 | +196.5% | 22 |
| 2021 | 52 | +11.7% | -16.2% to +77.6% | 6 | 42 | +3.8% | 10 |
| CHEAP | 65 | +88.4% | -46.8% to +777.8% | 38 | 41 | +18.6% | 41 |
| FAIR | 12 | +143.2% | +51.1% to +328.2% | 12 | 12 | +120.9% | 0 |
| RICH | 132 | +59.1% | -67.0% to +305.2% | 73 | 109 | +30.1% | 23 |
| RICH, 2018 | 13 | -51.6% | -67.0% to -30.6% | 0 | 0 | -39.2% | 13 |
| RICH, 2019 and 2020 | 67 | | +49.2% to +305.2% | 67 | 67 | | 0 |
| RICH, 2021 | 52 | +11.7% | -16.2% to +77.6% | 6 | 42 | +3.8% | 10 |

Over three years 160 dates cleared the hurdle and 181 beat SPY. The largest drawdown within two years was -72.9% (2018 dates) and -32.0% at best.
The two-year price landed at or above the XBULL scenario on 132 dates, at BULL on 35, BASE on 16 and BEAR on 26.

## By distance to the EPP floor, and by robustness

| Group | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|---|
| below the floor | 50 | +286.3% | +75.7% to +777.8% | 50 | 50 |
| up to 30% above | 65 | +137.6% | +3.1% to +285.4% | 59 | 62 |
| 30-100% above | 44 | -32.9% | -67.0% to +174.0% | 10 | 10 |
| more than 100% above | 50 | +11.4% | -16.2% to +77.6% | 4 | 40 |
| CHEAP, one class in all eight variants | 35 | +137.6% | -42.7% to +777.8% | 21 | 24 |
| CHEAP, class changes in a variant | 30 | +78.9% | -46.8% to +342.9% | 17 | 17 |

## Hypotheses, to be tested on other tickers and periods, never fitted here

1. **RICH failed in 2019 and 2020.** All 67 dates cleared the hurdle. BASE carried the latest quarter's falling revenue forward for two years, just before
   Grasberg's underground ramp-up and the copper price turned it. In 2014-2015 the same rule was right. A cyclical's last quarter is not a trend.
2. **The distance to the floor beat the class again.** All 50 dates below the floor cleared the hurdle, whatever their class, and 59 of the 65 up
   to 30% above it did. The order broke at the top: beyond 100% (2021, on trough earnings) was better than 30-100% (2018). It is now four ranges
   of one stock, still a handful of independent episodes.
3. **A trough anchor misreads the multiple as a peak anchor does, the other way.** 2021's 63-107x on $0.41 read as RICH throughout; the stock returned a
   median +11.7% and beat SPY on 42 of 52 dates, while clearing the hurdle on 6. AVOID was wrong against the index, mostly right against 15% a year.
4. **CHEAP on the back of a revenue jump was early.** The dates from 2018-04-25 to 2018-07-20 (+45.7% revenue growth) lost 13-47%.
5. **BUY was the better label this time:** 58 dates, none with a loss, median +272.8%, against +13.9% for AVOID. In 2014-2017 it meant little.
6. **One turning point drives it all.** The returns of 2019 and 2020 share the same two events, the fall of March 2020 and the copper rally after it.

# FCX 2022-2026: findings (HINDSIGHT)

**Everything here uses prices from after the as-of dates:** labels and hypotheses, never inputs to a fact sheet, a builder, a threshold or
another ticker's models. Nothing in the build was changed after they were computed (2026-12-23). Tables:
`retro/generators/fcx/findings_tables.py 2022,2023,2024,2025,2026`; per date: `SERIES.md`.

The 259 dates (2022-01-07 to 2026-12-18) were 212 RICH, 28 CHEAP and 19 FAIR. **Only 155 of them, to 2024-12-20, have a two-year outcome.** The 104 later ones, all RICH,
have what the tool gives for shorter horizons. The call held on 97 of the 155: 72 of the 108 RICH, 17 of the 28 CHEAP and 8 of the 19 FAIR.

## Two-year total returns

| Group | Dates | Median | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 | Call held |
|---|---|---|---|---|---|---|---|
| all | 155 | +22.6% | -24.7% to +99.9% | 56 | 52 | +10.8% | 97 |
| 2022 | 52 | +29.1% | -21.1% to +99.9% | 25 | 21 | +17.9% | 35 |
| 2023 | 52 | +11.6% | -24.7% to +28.1% | 0 | 0 | +7.8% | 44 |
| 2024 (to 12-20) | 51 | +41.0% | +7.9% to +84.8% | 31 | 31 | +12.9% | 18 |
| CHEAP | 28 | +40.5% | -9.9% to +99.9% | 17 | 16 | +20.0% | 17 |
| FAIR | 19 | +12.8% | -21.1% to +54.5% | 6 | 6 | +5.4% | 8 |
| RICH | 108 | +21.5% | -24.7% to +84.8% | 33 | 30 | +10.4% | 72 |
| RICH, 2022 | 14 | +13.9% | -4.4% to +53.4% | 3 | 0 | +18.5% | 11 |
| RICH, 2023 | 44 | +9.9% | -24.7% to +24.8% | 0 | 0 | +7.1% | 44 |
| RICH, 2024 | 50 | +40.4% | +7.9% to +84.8% | 30 | 30 | +13.6% | 17 |

Over three years 47 of the 103 dates with an outcome cleared the hurdle and 19 beat SPY. The largest drawdown within two years was -51.7% (early 2022) and -28.8%
at best. The two-year price landed at BULL on 120 dates, BASE on 28 and BEAR on 7, never at XBULL.

One year on, the 51 RICH dates of 2025 with an outcome returned a median +60.3% (+4.8% to +115.2%); 49 cleared 15% and 50 beat SPY.

## By distance to the EPP floor, and by robustness

| Group | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|---|
| below the floor | 1 | +99.9% | | 1 | 1 |
| up to 30% above | 22 | +52.6% | +9.9% to +87.0% | 20 | 17 |
| 30-100% above | 81 | +11.5% | -24.7% to +54.5% | 7 | 4 |
| more than 100% above | 51 | +39.2% | -4.4% to +84.8% | 28 | 30 |
| CHEAP, one class in all eight variants | 14 | +40.5% | +7.5% to +99.9% | 10 | 9 |
| CHEAP, class changes in a variant | 14 | +39.2% | -9.9% to +87.0% | 7 | 7 |

## Hypotheses, to be tested on other tickers and periods, never fitted here

1. **The distance to the floor was the best order again, and broke at the top again.** 21 of the 23 dates less than 30% above the floor cleared the hurdle, against 7 of 81 at
   30-100%. Beyond 100% the returns were better than in the middle, as in 2021. Such a gap here says that the anchor year's EPS is low, not only that the price is high.
2. **RICH was right in 2023 and wrong from 2024.** All 44 RICH dates of 2023 missed the hurdle; 30 of the 50 of 2024 cleared it, and the one-year returns of 2025 point the same
   way. From 2024 on the class never changed, so it told nothing about when to buy.
3. **CHEAP worked when the price had fallen, not when revenue had jumped.** The seven CHEAP dates from 2022-07-22 to 2022-10-14 ($27-29) returned +50% to +87%; the four of January and
   February 2022, on +37% revenue growth at $37-43, returned -10% to +10%. The same showed in 2018.
4. **The class changed on the quarter's revenue.** On 2022-10-21 it went from CHEAP to RICH on a -17.8% quarter, and that date returned +53.4%.
5. **The Grasberg Block Cave incident was a low, not a trend.** The six dates from 2025-09-12 to 2025-10-17 returned a median +76.0% over one year. r2 had no input for the event, so
   it neither helped nor hurt the call, which was RICH before and after.
6. **BUY was again the better label:** 19 dates, median +54.4%, 15 cleared, against +20.9% and 32 of 108 for AVOID.
7. **Few independent episodes.** One low (July 2022), one flat stretch (2023) and one rally (2025-2026) explain nearly all of it.

# FCX across 2008-2026 (HINDSIGHT)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py FCX` from the archived models and outcomes; nothing was rebuilt. Labels and
hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 887 scored dates overlap heavily:
they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 526 | 168 (32%) | 37% | +2.0% | -23.2 | 31% |
| FAIR | 67 | 8 (12%) | 19% | -12.7% | -41.0 | 27% |
| RICH | 294 | 149 (51%) | 63% | +17.2% | -3.6 | 47% |
| All | 887 | 325 (37%) |  | +6.6% | -21.0 | 36% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 16.80-124.18 | 52/0/0 | -18.0% | -4.2 | 14 | 22 of 52 |
| 2009 | 22.81-84.57 | 53/0/0 | +95.9% | +50.2 | 36 | 38 of 53 |
| 2010 | 58.54-120.09 | 45/7/0 | +3.5% | -24.7 | 2 | 3 of 52 |
| 2011 | 30.45-118.35 | 50/2/0 | -28.9% | -55.5 | 0 | 0 of 52 |
| 2012 | 31.70-46.48 | 45/7/0 | -6.0% | -45.5 | 0 | 0 of 52 |
| 2013 | 27.34-37.74 | 47/6/0 | -36.4% | -76.2 | 0 | 0 of 53 |
| 2014 | 21.78-38.71 | 8/8/36 | -64.8% | -78.6 | 0 | 36 of 52 |
| 2015 | 6.21-23.66 | 29/6/18 | -16.9% | -31.5 | 16 | 35 of 53 |
| 2016 | 3.94-16.00 | 52/0/0 | +38.5% | -0.9 | 30 | 30 of 52 |
| 2017 | 11.29-18.96 | 52/0/0 | -17.6% | -41.2 | 0 | 0 of 52 |
| 2018 | 10.05-19.96 | 36/3/13 | -27.9% | -46.8 | 12 | 25 of 52 |
| 2019 | 8.83-14.00 | 7/5/40 | +225.1% | +176.1 | 52 | 7 of 52 |
| 2020 | 5.52-26.02 | 22/4/27 | +158.5% | +132.7 | 53 | 22 of 53 |
| 2021 | 25.79-43.97 | 0/0/52 | +11.6% | +7.8 | 6 | 10 of 52 |
| 2022 | 25.82-51.93 | 24/14/14 | +29.1% | -5.8 | 25 | 35 of 52 |
| 2023 | 33.67-45.45 | 4/4/44 | +11.6% | -36.1 | 0 | 44 of 52 |
| 2024 | 37.36-54.23 | 0/1/50 | +41.0% | +5.4 | 31 | 18 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 508 | +4.9% | -19.6 | 34% |
| tier ACCUMULATE | 103 | -32.9% | -50.3 | 27% |
| tier WATCHLIST | 71 | -4.8% | -36.0 | 37% |
| tier AVOID | 205 | +15.9% | -8.3 | 44% |
| price below the EPP floor | 250 | +54.4% | +23.5 | 60% |
| price above the EPP floor | 637 | -2.8% | -34.6 | 26% |
| CHEAP on the highest EPS of the history | 205 | -2.0% | -25.1 | 29% |
| CHEAP on a lower EPS | 321 | +6.4% | -22.8 | 32% |
| label holds in every robustness variant | 609 | +10.3% | -12.9 | 38% |
| label changes in some variant | 278 | -13.0% | -44.5 | 32% |

- **No label beat its own base rate.** CHEAP was right on 32% of its dates, against 37% for calling every date CHEAP; FAIR 12% against 19%; RICH 51%
  against 63%. The class carried no usable information across the seventeen years.
- **The misses come in blocks at the turns.** CHEAP held on none of its 142 dates in 2011, 2012 and 2013 and on none of 52 in 2017. RICH held on none
  of its 67 dates in 2019 and 2020, just before the best returns of the history (medians of +225.1% and +158.5%).
- **The distance to the EPP floor ranked the returns best (Spearman -0.47), ahead of the P/E percentile (-0.44), the entry price (-0.34) and Ratio B
  (-0.14).** The adjusted gap (-0.16) and the proxy composite (-0.25) have the wrong sign; the composite is wrong inside twelve of seventeen years.
  Read the year counts with care: the end prices of one year's dates overlap, so a lower entry price raises the return by arithmetic. The figure
  across all dates is the harder test.
- **Below the floor the stock beat SPY on 151 of 250 dates, above it on 168 of 637.** It was no rule: 2017 had 36 dates below the floor and none beat
  SPY, 2016 had 49 and 25 did.
- **The tiers do not rank.** BUY beat SPY on 34% of its dates, AVOID on 44%. CHEAP did equally badly on the highest EPS of the history (29%) and on a
  lower one (32%).
- **The kind** is DURABLE to 2009-02-20 and CYCLICAL from the FY2008 10-K (2009-02-27). It changes the label only.
- **Not scored yet:** the 52 RICH dates from 2024-12-27 to 2025-12-19 returned a median of +59.6% in one year and 51 beat SPY.
- **Hypotheses, to test elsewhere and never to fold into FCX's method:** (1) for a miner the last year's EPS marks the point in the copper cycle, so
  CHEAP and RICH arrive late at both ends; (2) a trough multiple is a better yardstick than the ten-year median, but only while the EPS it multiplies
  is not itself falling.
