# OXY 2008-2026: findings (HINDSIGHT)

**Everything here uses prices from after the as-of dates.** These are labels and hypotheses. They are never inputs to a fact sheet, a
builder, a threshold or another ticker's models, and nothing in the OXY build was changed after they were computed (2026-12-23). Tables:
`retro/generators/oxy/findings_tables.py 2008,2009`; per date: `SERIES.md`.

The class separated the dates: CHEAP returned a median of +70.1% (2008) and +79.5% (2009) over two years, RICH +5.8% and +20.6%. The call
held (`outcome.json`'s own check) on 57 of 105 dates: 40 of 40 CHEAP, 7 of 13 FAIR, 10 of 52 RICH. The RICH calls failed because the
stock still beat SPY (42 of 52 dates), although only 7 of the 52 cleared the 15%/yr hurdle.

## Two-year total returns

| Group | Dates | Median | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 | Call held |
|---|---|---|---|---|---|---|---|
| all | 105 | +21.9% | -12.9% to +120.0% | 45 | 95 | +23.2% | 57 |
| 2008 | 52 | +12.1% | -12.9% to +104.5% | 13 | 52 | +0.6% | 24 |
| 2009 | 53 | +57.9% | -2.1% to +120.0% | 32 | 43 | +34.1% | 33 |
| RICH, 2008 | 24 | +5.8% | -12.9% to +23.7% | 0 | 24 | -8.7% | 0 |
| RICH, 2009 | 28 | +20.6% | -2.1% to +63.2% | 7 | 18 | +24.2% | 10 |
| FAIR, 2008 | 10 | +2.7% | -5.0% to +15.2% | 0 | 10 | +1.2% | 6 |
| FAIR, 2009 | 3 | +63.1% | +57.9% to +67.4% | 3 | 3 | +41.2% | 1 |
| CHEAP, 2008 | 18 | +70.1% | +10.5% to +104.5% | 13 | 18 | +50.5% | 18 |
| CHEAP, 2009 | 22 | +79.5% | +62.3% to +120.0% | 22 | 22 | +49.8% | 22 |
| tier AVOID | 9 | -5.3% | -12.9% to +5.8% | 0 | 9 | -13.0% | 0 |
| tier WATCHLIST | 17 | +12.2% | -9.4% to +21.8% | 0 | 17 | -3.8% | 2 |
| tier ACCUMULATE | 11 | +3.1% | -5.0% to +23.7% | 0 | 11 | +4.2% | 7 |
| tier BUY | 68 | +63.2% | -2.1% to +120.0% | 45 | 58 | +41.8% | 48 |
| Q3 2007 print (2008-01-04 to 2008-01-25) | 4 | +18.6% | +10.1% to +23.7% | 0 | 4 | -3.0% | 0 |
| Q4 2007 print (2008-01-30 to 2008-04-18) | 12 | +15.0% | +5.8% to +21.8% | 0 | 12 | -3.5% | 3 |
| Q1 2008 print (2008-04-25 to 2008-07-18) | 13 | -4.6% | -12.9% to +9.0% | 0 | 13 | -11.4% | 0 |
| Q2 2008 print (2008-07-25 to 2008-10-24) | 14 | +7.2% | -5.0% to +95.7% | 4 | 14 | +5.9% | 12 |
| Q3 2008 print (2008-10-29 to 2009-01-23) | 13 | +75.8% | +60.1% to +104.5% | 13 | 13 | +51.5% | 13 |
| Q4 2008 print (2009-01-30 to 2009-04-17) | 12 | +80.1% | +70.5% to +120.0% | 12 | 12 | +50.9% | 12 |
| Q1 2009 print (2009-04-24 to 2009-07-17) | 13 | +66.6% | +54.3% to +100.5% | 13 | 13 | +42.3% | 7 |
| Q2 2009 print (2009-07-24 to 2009-10-16) | 13 | +12.3% | -2.1% to +53.2% | 2 | 4 | +26.9% | 9 |
| Q3 2009 print (2009-10-23 to 2009-12-31) | 11 | +21.9% | +9.5% to +33.0% | 1 | 10 | +17.8% | 1 |

Over three years 32 dates cleared the hurdle and 62 beat SPY. The largest drawdown within two years was -58.4% (from 2008-01-04 on), the
smallest -19.7%.

## By distance to the EPP floor on the as-of date

| Price against the floor | Dates | Median | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 | Call held |
|---|---|---|---|---|---|---|---|
| at or below the floor | 3 | +109.0% | +104.1% to +120.0% | 3 | 3 | +69.5% | 3 |
| up to 40% above | 37 | +71.6% | +0.5% to +104.5% | 31 | 33 | +46.9% | 27 |
| 40% to 100% above | 35 | +21.8% | -2.1% to +87.0% | 11 | 29 | +19.6% | 21 |
| more than 100% above | 30 | +3.4% | -12.9% to +17.5% | 0 | 30 | -6.0% | 6 |

The groups are close to "before", "during" and "after" the crash of autumn 2008: one episode, not 105 independent observations.

## Hypotheses, to be tested on other tickers and periods, never fitted here

1. **The distance to the EPP floor ordered the returns.** None of the 30 dates more than 100% above it cleared the hurdle; 34 of the 40 dates within
   40% of it did. The floor moved with FY2008's $8.95 in January 2009, so part of this is the anchor, not the price.
2. **CHEAP worked when it came with a fallen price, less so when it came from a growth rate.** The three CHEAP dates of January to March 2008
   (13-14x earnings, on net sales growth of +36.6%) beat SPY and missed the hurdle; so did the two of early September 2008. All 35 from
   October 2008 on cleared it.
3. **The tier said BUY too long.** Its 28 BUY dates with a RICH class (2009-05-29 to 2009-12-31) returned a median of +20.6%, and 7 cleared the hurdle.
   The bull scenarios behind the tier rest on 1999's $0.345.
4. **RICH on falling sales was early in spring 2009.** The four RICH dates from 2009-05-29 to 2009-07-17 returned +54% to +63%: BASE carried the
   quarter's -49% sales growth forward while oil prices were already recovering.

# 2010-2013

Computed on 2026-12-23, after the build, the validation outputs, the README section and the firewall result were committed. Tables:
`retro/generators/oxy/findings_tables.py 2010,2011,2012,2013`; per date: `SERIES.md`.

The stock returned a median of +3.8% over two years and beat SPY on 11 of 209 dates, so almost any cautious call held: 144 of 155 RICH, 1 of 44 FAIR and 2 of 10 CHEAP
(147 of 209 in all). The order of the classes was right (medians of -2.7%, +17.1% and +21.8%), but CHEAP was not cheap enough: 2 of its 10 dates cleared the 15%/yr hurdle and none
beat SPY.

## Two-year total returns, 2010-2013

| Group | Dates | Median | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 | Call held |
|---|---|---|---|---|---|---|---|
| all | 209 | +3.8% | -20.9% to +38.1% | 9 | 11 | +3.0% | 147 |
| 2010 | 52 | +10.6% | -19.1% to +38.1% | 5 | 11 | +14.2% | 41 |
| 2011 | 52 | -5.7% | -20.3% to +37.2% | 2 | 0 | -12.6% | 42 |
| 2012 | 52 | +17.8% | -10.4% to +37.2% | 2 | 0 | +9.7% | 14 |
| 2013 | 53 | -6.8% | -20.9% to +12.4% | 0 | 0 | -4.0% | 50 |
| RICH, 2010 | 52 | +10.6% | -19.1% to +38.1% | 5 | 11 | +14.2% | 41 |
| RICH, 2011 | 40 | -9.6% | -20.3% to +17.7% | 0 | 0 | -16.1% | 40 |
| RICH, 2012 | 13 | -1.4% | -10.4% to +19.0% | 0 | 0 | -8.2% | 13 |
| RICH, 2013 | 50 | -8.2% | -20.9% to +12.4% | 0 | 0 | -4.2% | 50 |
| FAIR, 2011 | 9 | +12.4% | +5.9% to +17.4% | 0 | 0 | +1.4% | 0 |
| FAIR, 2012 | 32 | +19.6% | -7.5% to +37.2% | 2 | 0 | +10.6% | 1 |
| FAIR, 2013 | 3 | +3.8% | +3.4% to +12.1% | 0 | 0 | +16.9% | 0 |
| CHEAP, 2011 | 3 | +32.7% | +29.2% to +37.2% | 2 | 0 | +17.4% | 2 |
| CHEAP, 2012 | 7 | +20.7% | +8.7% to +24.5% | 0 | 0 | +25.6% | 0 |
| tier AVOID | 144 | -4.2% | -20.9% to +38.1% | 4 | 8 | -4.8% | 136 |
| tier WATCHLIST | 31 | +12.4% | -7.5% to +29.2% | 0 | 0 | +4.2% | 5 |
| tier ACCUMULATE | 31 | +20.7% | +3.8% to +37.2% | 4 | 0 | +17.4% | 6 |
| tier BUY | 3 | +27.9% | +18.3% to +36.2% | 1 | 3 | +21.1% | 0 |
| Q3 2009 print (2010-01-08 to 2010-01-22) | 3 | +27.9% | +18.3% to +36.2% | 1 | 3 | +21.1% | 0 |
| Q4 2009 print (2010-01-29 to 2010-04-23) | 13 | +27.2% | +4.5% to +38.1% | 4 | 8 | +17.3% | 5 |
| Q1 2010 print (2010-04-30 to 2010-07-23) | 13 | +6.7% | -0.9% to +17.3% | 0 | 0 | +13.2% | 13 |
| Q2 2010 print (2010-07-28 to 2010-10-15) | 12 | +17.9% | +0.7% to +24.3% | 0 | 0 | +16.6% | 12 |
| Q3 2010 print (2010-10-20 to 2011-01-21) | 14 | -11.2% | -19.1% to +8.9% | 0 | 0 | -3.8% | 14 |
| Q4 2010 print (2011-01-27 to 2011-04-21) | 13 | -16.5% | -20.3% to -5.7% | 0 | 0 | -16.8% | 13 |
| Q1 2011 print (2011-04-29 to 2011-07-22) | 13 | -9.9% | -19.5% to -2.5% | 0 | 0 | -19.8% | 13 |
| Q2 2011 print (2011-07-27 to 2011-10-21) | 13 | +13.1% | -6.2% to +37.2% | 2 | 0 | +1.7% | 3 |
| Q3 2011 print (2011-10-28 to 2012-01-20) | 13 | +3.7% | -5.1% to +17.7% | 0 | 0 | -7.7% | 13 |
| Q4 2011 print (2012-01-26 to 2012-04-20) | 13 | +0.8% | -10.4% to +14.5% | 0 | 0 | -9.9% | 5 |
| Q1 2012 print (2012-04-27 to 2012-07-20) | 13 | +25.1% | +10.4% to +37.2% | 2 | 0 | +10.6% | 1 |
| Q2 2012 print (2012-07-27 to 2012-10-19) | 13 | +18.7% | +11.0% to +28.0% | 0 | 0 | +10.5% | 5 |
| Q3 2012 print (2012-10-26 to 2013-01-25) | 14 | +16.8% | +3.8% to +24.5% | 0 | 0 | +23.8% | 3 |
| Q4 2012 print (2013-02-01 to 2013-04-19) | 12 | +3.6% | -2.6% to +12.4% | 0 | 0 | +11.6% | 10 |
| Q1 2013 print (2013-04-26 to 2013-07-26) | 14 | -5.5% | -15.1% to +2.4% | 0 | 0 | -3.3% | 14 |
| Q2 2013 print (2013-07-31 to 2013-10-25) | 13 | -13.5% | -20.9% to -5.0% | 0 | 0 | -8.5% | 13 |
| Q3 2013 print (2013-10-30 to 2013-12-31) | 10 | -15.9% | -20.3% to -11.3% | 0 | 0 | -17.9% | 10 |

Over three years no date cleared the hurdle and none beat SPY. The largest drawdown within two years was -40.7% (from 2010-01-08 on), the smallest -14.0%.

## By distance to the EPP floor on the as-of date, 2010-2013

| Price against the floor | Dates | Median | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 | Call held |
|---|---|---|---|---|---|---|---|
| up to 40% above | 45 | +18.9% | +3.4% to +37.2% | 2 | 0 | +13.1% | 9 |
| 40% to 100% above | 74 | -3.1% | -20.9% to +37.2% | 3 | 3 | -3.8% | 56 |
| more than 100% above | 90 | +2.0% | -20.3% to +38.1% | 4 | 8 | -3.8% | 82 |

Two-year windows overlap: these are two or three episodes (the peak of spring 2011, the fall of autumn 2011, the oil price's fall from late 2014), not 209 independent observations.

## Hypotheses, to be tested on other tickers and periods, never fitted here

1. **RICH on trough earnings was wrong at first and right later.** The 16 dates before the Q1 2010 print returned a median of +27.5%, 11 beat SPY and 5 cleared the hurdle; the P/E
   of 20-23x stood on 2009's $3.78, which 2010 exceeded by half. From 2010-04-29 all 139 RICH calls held, none beat SPY.
2. **The distance to the EPP floor ordered the returns only near it.** The 45 dates within 40% of the floor had a median of +18.9%; above that the two groups do not separate (-3.1% and
   +2.0%). In 2008-2009 the order ran through all groups.
3. **CHEAP needed a fallen price again, and SPY still won.** The three CHEAP dates of September and October 2011 returned +29% to +37%; the seven of late 2012, at a P/E near its median, +9% to
   +25%. Every one of the ten trailed SPY by 17 to 38 points: the class measures the stock against its own history, not against the market.
4. **Agreement of the robustness variants carried information on the dear side only.** The 119 unanimous dates had a median of -5.4% (109 calls held), the 90 split ones +12.4% (38 held). All
   unanimous dates are RICH; every FAIR and CHEAP date depended on one input or another.
5. **The tier was the better label here.** ACCUMULATE returned a median of +20.7%, WATCHLIST +12.4%, AVOID -4.2%. The bull scenarios no longer rest on 1999.

# 2014-2017

Computed on 2026-12-23, after the build, the validation outputs, the README section and the firewall result were committed. Tables:
`retro/generators/oxy/findings_tables.py 2014,2015,2016,2017`; per date: `SERIES.md`. The California Resources shares of 2014 and 2016 count at Yahoo's factors, as if turned into Occidental shares on the
day.

The stock returned a median of -5.4% over two years; no date cleared the 15%/yr hurdle and none beat SPY (the closest, 2017-03-03, trailed it by 8 points). So the call held on all 208 dates: 207 RICH and
1 FAIR. That is a poor test of the model. Any label that said "will lag" would have scored 100%, and 100 of the 208 calls are one reading repeated (a price over earnings of $0.12).

## Two-year total returns, 2014-2017

| Group | Dates | Median | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 | Call held |
|---|---|---|---|---|---|---|---|
| all | 208 | -5.4% | -38.0% to +31.8% | 0 | 0 | -8.0% | 208 |
| 2014 | 51 | -15.1% | -23.5% to +4.4% | 0 | 0 | -21.9% | 51 |
| 2015 | 53 | -5.4% | -16.8% to +18.1% | 0 | 0 | -8.4% | 53 |
| 2016 | 52 | +13.4% | -8.3% to +31.8% | 0 | 0 | -4.9% | 52 |
| 2017 | 52 | -6.7% | -38.0% to +17.8% | 0 | 0 | +8.3% | 52 |
| RICH, 2014 | 50 | -15.2% | -23.5% to -2.7% | 0 | 0 | -22.0% | 50 |
| RICH, 2015 | 53 | -5.4% | -16.8% to +18.1% | 0 | 0 | -8.4% | 53 |
| RICH, 2016 | 52 | +13.4% | -8.3% to +31.8% | 0 | 0 | -4.9% | 52 |
| RICH, 2017 | 52 | -6.7% | -38.0% to +17.8% | 0 | 0 | +8.3% | 52 |
| FAIR, 2014 | 1 | +4.4% | +4.4% to +4.4% | 0 | 0 | -3.2% | 1 |
| tier AVOID | 207 | -5.4% | -38.0% to +31.8% | 0 | 0 | -8.0% | 207 |
| tier WATCHLIST | 1 | +4.4% | +4.4% to +4.4% | 0 | 0 | -3.2% | 1 |
| Q3 2013 print (2014-01-10 to 2014-01-24) | 3 | -21.1% | -23.5% to -17.6% | 0 | 0 | -15.0% | 3 |
| Q4 2013 print (2014-01-31 to 2014-05-02) | 14 | -17.6% | -20.8% to -9.2% | 0 | 0 | -21.0% | 14 |
| Q1 2014 print (2014-05-06 to 2014-07-25) | 12 | -15.4% | -19.3% to -10.2% | 0 | 0 | -26.2% | 12 |
| Q2 2014 print (2014-08-01 to 2014-10-17) | 12 | -15.5% | -20.1% to -7.4% | 0 | 0 | -23.8% | 12 |
| Q3 2014 print (2014-10-24 to 2015-01-23) | 14 | -5.1% | -13.6% to +4.4% | 0 | 0 | -11.8% | 14 |
| Q4 2014 print (2015-01-30 to 2015-05-01) | 14 | -8.6% | -16.8% to -4.0% | 0 | 0 | -8.9% | 14 |
| Q1 2015 print (2015-05-07 to 2015-07-24) | 12 | -13.1% | -16.5% to -4.2% | 0 | 0 | -9.2% | 12 |
| Q2 2015 print (2015-07-31 to 2015-10-23) | 13 | -3.4% | -9.1% to +7.0% | 0 | 0 | -5.5% | 13 |
| Q3 2015 print (2015-10-29 to 2016-01-29) | 14 | +14.6% | -3.9% to +31.8% | 0 | 0 | -6.6% | 14 |
| Q4 2015 print (2016-02-05 to 2016-04-29) | 13 | +5.1% | -1.1% to +17.8% | 0 | 0 | -7.3% | 13 |
| Q1 2016 print (2016-05-06 to 2016-07-29) | 13 | +18.8% | +10.2% to +22.1% | 0 | 0 | -8.7% | 13 |
| Q2 2016 print (2016-08-04 to 2016-10-28) | 13 | +13.5% | +0.6% to +23.2% | 0 | 0 | +1.2% | 13 |
| Q3 2016 print (2016-11-02 to 2017-02-03) | 14 | +6.1% | -8.3% to +22.7% | 0 | 0 | +7.8% | 14 |
| Q4 2016 print (2017-02-10 to 2017-04-28) | 12 | +11.3% | +3.9% to +17.8% | 0 | 0 | +16.6% | 12 |
| Q1 2017 print (2017-05-05 to 2017-07-28) | 13 | -5.5% | -11.4% to +6.2% | 0 | 0 | +15.3% | 13 |
| Q2 2017 print (2017-08-04 to 2017-10-27) | 13 | -17.5% | -28.7% to -7.6% | 0 | 0 | -0.1% | 13 |
| Q3 2017 print (2017-11-03 to 2017-12-29) | 9 | -35.4% | -38.0% to -28.9% | 0 | 0 | -22.1% | 9 |

Over three years no date cleared the hurdle and none beat SPY. The largest drawdown within two years was -56.8% (from 2017-12-15 on), the smallest -21.5%.

## By distance to the EPP floor on the as-of date, 2014-2017

| Price against the floor | Dates | Median | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 | Call held |
|---|---|---|---|---|---|---|---|
| up to 40% above | 17 | +4.4% | -6.0% to +31.8% | 0 | 0 | -3.2% | 17 |
| 40% to 100% above | 91 | -12.6% | -23.5% to +14.5% | 0 | 0 | -13.3% | 91 |
| more than 100% above | 100 | +5.2% | -38.0% to +23.2% | 0 | 0 | +2.2% | 100 |

Two-year windows overlap: these are two episodes (the oil price's fall from late 2014 to early 2016, and the fall from late 2018 through 2019), not 208 independent observations.

## Hypotheses, to be tested on other tickers and periods, never fitted here

1. **A positive but tiny core EPS says nothing about value, yet the label was right.** The 100 dates on $0.12 returned a median of +5.2% (-38.0% to +23.2%) and trailed SPY by a median of 24 points; the 108 before them returned
   -10.4% and trailed by 28. The class could not tell the +23% dates of 2016 from the -38% dates of December 2017: all 100 are RICH with no upside in the bull case.
2. **Leaving FY2015 out would have looked better argued and scored worse.** That variant turns 31 dates between 2017-05-05 and 2017-12-08 CHEAP or FAIR; the 32 dates of that span returned a median of -14.8% and all trailed SPY.
   One episode, and no evidence for either reading.
3. **The distance to the EPP floor ordered the returns again while earnings were real.** The 17 dates within 40% of the floor had a median of +4.4%, the 91 from 40% to 100% above it -12.6%. Beyond that the $0.12 dates carry no order.
4. **RICH at 11-15x in 2014 was right for a reason the model did not see.** Its case was slow growth against a decade of lower multiples; the loss came from the oil price. The spin-off changed little: the eight dates between it and its
   restatement had a median of -3.9%.
5. **Unanimity of the robustness variants carried nothing here.** The 197 unanimous dates had a median of -5.5%, the 11 split ones -4.1%.

# 2018-2021

Computed on 2026-12-23, after the build, the validation outputs, the README section and the firewall result were committed. Tables:
`retro/generators/oxy/findings_tables.py 2018,2019,2020,2021`; per date: `SERIES.md`. Yahoo's dividends of 2018-2024 equal the amounts declared in the filings, quarter by quarter. The warrants of 2020-08-03 (0.125 a share) are in no return:
Yahoo books nothing for them, so holdings from before that day earned somewhat more than the table says.

The two-year return depended on one thing, the side of March 2020 on which the holding began. The 112 dates to 2020-02-21 all missed the 15%/yr hurdle and all trailed SPY; the 97 from 2020-02-28 all cleared the hurdle and all but one beat SPY.
The call held on 116 of 209 dates: 44 of 51 RICH, 72 of 126 CHEAP, none of 32 FAIR. CHEAP was wrong on all 54 dates before the crash and right on all 72 after it.

## Two-year total returns, 2018-2021

| Group | Dates | Median | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 | Call held |
|---|---|---|---|---|---|---|---|
| all | 209 | -13.8% | -81.7% to +691.7% | 97 | 96 | -28.9% | 116 |
| 2018 | 52 | -72.3% | -81.7% to -29.2% | 0 | 0 | -59.7% | 44 |
| 2019 | 52 | -40.6% | -66.1% to -11.5% | 0 | 0 | -60.8% | 0 |
| 2020 | 53 | +307.8% | -27.6% to +691.7% | 45 | 44 | +162.2% | 45 |
| 2021 | 52 | +125.9% | +73.1% to +234.5% | 52 | 52 | +131.8% | 27 |
| RICH, 2018 | 44 | -73.5% | -81.7% to -29.2% | 0 | 0 | -57.4% | 44 |
| RICH, 2021 | 7 | +97.8% | +73.1% to +111.4% | 7 | 7 | +108.3% | 0 |
| FAIR, 2018 | 8 | -68.7% | -80.0% to -64.3% | 0 | 0 | -69.7% | 0 |
| FAIR, 2019 | 6 | -62.7% | -66.1% to -54.7% | 0 | 0 | -73.6% | 0 |
| FAIR, 2021 | 18 | +133.3% | +107.3% to +167.5% | 18 | 18 | +145.8% | 0 |
| CHEAP, 2019 | 46 | -38.3% | -58.1% to -11.5% | 0 | 0 | -59.8% | 0 |
| CHEAP, 2020 | 53 | +307.8% | -27.6% to +691.7% | 45 | 44 | +162.2% | 45 |
| CHEAP, 2021 | 27 | +115.1% | +85.8% to +234.5% | 27 | 27 | +119.7% | 27 |
| tier AVOID | 51 | -71.6% | -81.7% to +112.6% | 10 | 10 | -45.9% | 41 |
| tier WATCHLIST | 18 | +133.3% | -79.8% to +167.5% | 15 | 15 | +145.8% | 3 |
| tier ACCUMULATE | 10 | -40.0% | -48.8% to +214.0% | 4 | 4 | -60.5% | 4 |
| tier BUY | 130 | +88.2% | -80.0% to +691.7% | 68 | 67 | +85.6% | 68 |
| Q3 2017 print (2018-01-05 to 2018-02-09) | 6 | -32.5% | -37.5% to -29.4% | 0 | 0 | -31.9% | 6 |
| Q4 2017 print (2018-02-15 to 2018-05-04) | 12 | -71.2% | -75.6% to -29.2% | 0 | 0 | -31.1% | 12 |
| Q1 2018 print (2018-05-10 to 2018-08-03) | 13 | -74.1% | -76.4% to -65.0% | 0 | 0 | -58.3% | 13 |
| Q2 2018 print (2018-08-10 to 2018-11-02) | 13 | -79.1% | -81.7% to -72.1% | 0 | 0 | -65.6% | 13 |
| Q3 2018 print (2018-11-07 to 2019-02-08) | 14 | -64.6% | -80.0% to -54.7% | 0 | 0 | -70.3% | 0 |
| Q4 2018 print (2019-02-14 to 2019-05-03) | 12 | -54.0% | -58.1% to -47.5% | 0 | 0 | -74.5% | 0 |
| Q1 2019 print (2019-05-07 to 2019-07-26) | 12 | -39.5% | -48.8% to -29.0% | 0 | 0 | -61.0% | 0 |
| Q2 2019 print (2019-08-02 to 2019-11-01) | 14 | -36.8% | -44.9% to -13.3% | 0 | 0 | -49.9% | 0 |
| Q3 2019 print (2019-11-06 to 2020-02-21) | 16 | -18.6% | -28.6% to +1.2% | 0 | 0 | -31.7% | 0 |
| Q4 2019 print (2020-02-28 to 2020-05-01) | 10 | +309.6% | +36.2% to +451.7% | 10 | 9 | +137.4% | 10 |
| Q1 2020 print (2020-05-07 to 2020-08-07) | 14 | +265.9% | +184.1% to +448.7% | 14 | 14 | +155.5% | 14 |
| Q2 2020 print (2020-08-12 to 2020-11-06) | 13 | +527.1% | +342.7% to +691.7% | 13 | 13 | +371.7% | 13 |
| Q3 2020 print (2020-11-11 to 2021-02-19) | 15 | +234.5% | +141.1% to +528.3% | 15 | 15 | +206.2% | 13 |
| Q4 2020 print (2021-02-24 to 2021-05-07) | 11 | +124.2% | +97.8% to +167.5% | 11 | 11 | +133.6% | 0 |
| Q1 2021 print (2021-05-12 to 2021-07-30) | 12 | +121.2% | +73.1% to +141.3% | 12 | 12 | +133.2% | 0 |
| Q2 2021 print (2021-08-05 to 2021-10-29) | 13 | +144.5% | +85.8% to +196.0% | 13 | 13 | +134.5% | 13 |
| Q3 2021 print (2021-11-05 to 2021-12-31) | 9 | +106.2% | +87.6% to +115.1% | 9 | 9 | +112.2% | 9 |

Over three years 118 dates cleared the hurdle and 125 beat SPY. The largest drawdown within two years was -88.8% (from 2018-03-23 on), the smallest -26.2%.

## By distance to the EPP floor on the as-of date, 2018-2021

| Price against the floor | Dates | Median | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 | Call held |
|---|---|---|---|---|---|---|---|
| at or below the floor | 85 | -3.2% | -55.4% to +691.7% | 40 | 40 | -29.7% | 40 |
| up to 40% above | 33 | +145.5% | -58.1% to +239.1% | 24 | 24 | +146.5% | 15 |
| 40% to 100% above | 33 | +110.2% | +36.2% to +160.7% | 33 | 32 | +112.2% | 17 |
| more than 100% above | 58 | -72.0% | -81.7% to -29.2% | 0 | 0 | -61.4% | 44 |

Two-year windows overlap: this is one episode (the purchase of Anadarko, the slump of 2020 and the recovery), not 209 independent observations.

## Hypotheses, to be tested on other tickers and periods, never fitted here

1. **CHEAP at the bottom of its own P/E range was a trap while the balance sheet changed.** The 54 dates on FY2018's $5.01 stood at or near the lowest multiples of ten years (percentiles 0-27) and returned a median of -37.1%, 88 points behind SPY. The models
   quoted the offer for Anadarko from 2019-04-26 and debt of $47.6 billion from 2019-11-06, but no rule of r2 reads debt or a pending purchase. All 54 dates were unanimous in the robustness variants, which move the inputs of r2 and not what it leaves out.
2. **The same reading was right a few weeks later.** The 50 CHEAP dates on FY2019's $1.45 cleared the hurdle, most with returns above +200%. They held a year's earnings that the quarters of 2020 already contradicted, so the class was right for a price of $9-33 and not for its EPS.
3. **RICH on trough earnings was right in 2018, as in 2016 and 2017.** The 44 RICH dates of 2018 returned a median of -73.5% at 71-96x (or 568-643x) earnings, although 2018 earned $5.01. The cause was the purchase and the slump, which no input of 2018 held.
4. **More than 100% above the EPP floor never cleared the hurdle:** 58 dates, median -72.0%. The same group cleared it on 0 of 30 dates in 2008-2009, 4 of 90 in 2010-2013 and 0 of 100 in 2014-2017. At or below the floor the 85 dates split by date, not by distance: 45 missed
   (to 2020-02-21) and 40 cleared.
5. **FAIR carried nothing here.** Its 14 dates of the winter of 2018-2019 returned a median of -64.6%, its 18 of 2021 +133.3%; the call failed on all 32.
6. **Leaving FY2019 out for its marks to market would have scored better in 2021 and is no evidence for it.** That variant turns 25 dates from 2021-02-12 to 07-30 CHEAP; they returned a median of +129.9%, as did every date of the recovery.

# 2022-2026

Computed on 2026-12-23, after the build, the validation outputs, the README section and the firewall result were committed. Tables:
`retro/generators/oxy/findings_tables.py 2022,2023,2024,2025,2026`; per date: `SERIES.md`. Yahoo's dividends of 2022-2026 equal the amounts declared in the filings, quarter by quarter. The 104 dates from 2024-12-27 have no two-year horizon yet and are
in none of these tables; 52 of them have one year.

The call failed on almost every scored date. It held on 10 of 155: 10 of 139 CHEAP and none of 16 FAIR. The first seven dates of 2022, at $33-43, did well (median +58.7%, all seven beat SPY). The 148 after them, at $39-74, returned a median of -16.4% and two beat SPY. The tier
said BUY on all 155.

## Two-year total returns, 2022-2026

| Group | Dates | Median | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 | Call held |
|---|---|---|---|---|---|---|---|
| all | 155 | -15.1% | -38.6% to +81.2% | 9 | 9 | -13.4% | 10 |
| 2022 | 52 | +2.4% | -28.9% to +81.2% | 8 | 9 | -1.4% | 9 |
| 2023 | 52 | -24.8% | -38.6% to -12.8% | 0 | 0 | -16.0% | 0 |
| 2024 | 51 | -2.2% | -26.9% to +33.1% | 1 | 0 | -20.9% | 1 |
| FAIR, 2022 | 14 | -22.0% | -28.9% to -10.7% | 0 | 0 | -14.9% | 0 |
| FAIR, 2024 | 2 | -9.9% | -13.3% to -6.4% | 0 | 0 | -34.8% | 0 |
| CHEAP, 2022 | 38 | +9.1% | -22.9% to +81.2% | 8 | 9 | +3.8% | 9 |
| CHEAP, 2023 | 52 | -24.8% | -38.6% to -12.8% | 0 | 0 | -16.0% | 0 |
| CHEAP, 2024 | 49 | -2.0% | -26.9% to +33.1% | 1 | 0 | -20.6% | 1 |
| tier BUY | 155 | -15.1% | -38.6% to +81.2% | 9 | 9 | -13.4% | 10 |
| Q3 2021 print (2022-01-07 to 2022-02-18) | 7 | +58.7% | +36.6% to +81.2% | 7 | 7 | +62.4% | 7 |
| Q4 2021 print (2022-02-25 to 2022-05-06) | 11 | +14.7% | +2.2% to +58.1% | 1 | 2 | +4.9% | 2 |
| Q1 2022 print (2022-05-12 to 2022-07-29) | 12 | +2.7% | -11.9% to +12.4% | 0 | 0 | +2.0% | 0 |
| Q2 2022 print (2022-08-04 to 2022-11-04) | 14 | -17.6% | -28.9% to +2.8% | 0 | 0 | -10.2% | 0 |
| Q3 2022 print (2022-11-10 to 2023-02-24) | 16 | -22.2% | -26.4% to -12.8% | 0 | 0 | -10.7% | 0 |
| Q4 2022 print (2023-03-01 to 2023-05-05) | 10 | -25.3% | -38.6% to -14.8% | 0 | 0 | -12.3% | 0 |
| Q1 2023 print (2023-05-11 to 2023-07-28) | 12 | -24.5% | -27.8% to -18.5% | 0 | 0 | -14.7% | 0 |
| Q2 2023 print (2023-08-04 to 2023-11-03) | 14 | -28.5% | -34.3% to -22.2% | 0 | 0 | -27.4% | 0 |
| Q3 2023 print (2023-11-09 to 2024-02-09) | 14 | -25.9% | -30.8% to -15.6% | 0 | 0 | -24.4% | 0 |
| Q4 2023 print (2024-02-16 to 2024-05-03) | 12 | -8.9% | -20.8% to +3.4% | 0 | 0 | -30.1% | 0 |
| Q1 2024 print (2024-05-09 to 2024-08-02) | 13 | -6.4% | -17.7% to +2.3% | 0 | 0 | -21.6% | 0 |
| Q2 2024 print (2024-08-09 to 2024-11-08) | 14 | +15.4% | -1.0% to +33.1% | 1 | 0 | -1.8% | 1 |
| Q3 2024 print (2024-11-14 to 2024-12-20) | 6 | +10.8% | +7.6% to +19.9% | 0 | 0 | +11.0% | 0 |

Over three years 3 of 103 dates cleared the hurdle and 3 beat SPY. The largest drawdown within two years was -47.9% (from 2023-04-14 on), the smallest -26.9%.

## By distance to the EPP floor on the as-of date, 2022-2026

| Price against the floor | Dates | Median | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 | Call held |
|---|---|---|---|---|---|---|---|
| at or below the floor | 65 | -23.6% | -38.6% to +33.1% | 1 | 0 | -15.9% | 1 |
| up to 40% above | 31 | -5.9% | -20.8% to +58.1% | 1 | 1 | -23.7% | 1 |
| 40% to 100% above | 45 | +2.8% | -23.8% to +81.2% | 7 | 8 | +2.2% | 8 |
| more than 100% above | 14 | -22.0% | -28.9% to -10.7% | 0 | 0 | -14.9% | 0 |

Two-year windows overlap: this is one episode (the oil price's peak of 2022 and the slide to 2025), not 155 independent observations.

## One year on, for the dates without two

The 51 dates of 2025 returned a median of +30.4% in one year, 12 points ahead of SPY; 41 cleared 15% and 35 beat SPY. All were CHEAP. The 52 dates from 2025-12-26 have no one-year return, so the 37 RICH dates and the 7 FAIR ones of 2026 are untested.

## Hypotheses, to be tested on other tickers and periods, never fitted here

1. **CHEAP on a peak year's earnings was the worst group.** The 50 dates on FY2022's $9.35, at 6-7 times it and at the bottom of their own range, returned a median of -25.6%, 71 points behind SPY; none cleared the hurdle or beat it. The quarters already earned a fifth to a half of the
   year before. It is 2019 again (FY2018's $5.01, 54 dates, none right).
2. **Unanimity of the robustness variants pointed the wrong way.** The 82 unanimous dates returned a median of -20.6%, the 73 split ones -10.1%. The variants move the inputs of r2 together; none asks whether the year in use is a peak.
3. **Below the EPP floor was no floor.** The 65 dates at or below it had a median of -23.6%, the 45 from 40% to 100% above it +2.8%. The floor is a multiple of the same peak earnings.
4. **Better-argued variants would have been right more often here, which is no evidence for them.** Without FY2015 and FY2017, 118 of the 199 CHEAP dates turn FAIR or RICH, on a five-year window 71, and from late February 2022 to December 2024 almost any cautious label held. The same variants would have
   to be judged on all tickers and years, not on this one slide.
5. **The entry price ordered the returns inside the range:** the seven dates at $33-43 did best, and the 20 from August to December 2024, at $47-58, did better (median +14.4%, still behind SPY) than the 91 between November 2022 and early August 2024. That is one price path, seen from its end.

# OXY across 2008-2026 (HINDSIGHT)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py OXY` from the archived models and outcomes; nothing was rebuilt. Labels and
hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 886 scored dates overlap heavily:
they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 315 | 124 (39%) | 24% | +8.0% | -30.6 | 38% |
| FAIR | 106 | 9 (8%) | 13% | +11.9% | -27.1 | 29% |
| RICH | 465 | 405 (87%) | 76% | -4.4% | -28.5 | 13% |
| All | 886 | 538 (61%) |  | -0.5% | -28.6 | 24% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 43.90-94.99 | 18/10/24 | +12.1% | +21.6 | 13 | 24 of 52 |
| 2009 | 50.06-82.47 | 22/3/28 | +57.9% | +11.3 | 32 | 33 of 53 |
| 2010 | 75.06-98.10 | 0/0/52 | +10.6% | -16.9 | 5 | 41 of 52 |
| 2011 | 71.50-114.29 | 3/9/40 | -5.7% | -37.0 | 2 | 42 of 52 |
| 2012 | 73.81-104.36 | 7/32/13 | +17.8% | -28.1 | 2 | 14 of 52 |
| 2013 | 78.37-99.37 | 0/3/50 | -6.8% | -36.6 | 0 | 50 of 53 |
| 2014 | 74.22-104.00 | 0/1/50 | -15.1% | -27.6 | 0 | 51 of 51 |
| 2015 | 65.96-83.11 | 0/0/53 | -5.4% | -27.9 | 0 | 53 of 53 |
| 2016 | 62.79-77.51 | 0/0/52 | +13.4% | -21.6 | 0 | 52 of 52 |
| 2017 | 58.68-73.66 | 0/0/52 | -6.7% | -30.9 | 0 | 52 of 52 |
| 2018 | 59.98-85.47 | 0/8/44 | -72.3% | -90.9 | 0 | 44 of 52 |
| 2019 | 37.71-68.04 | 46/6/0 | -40.6% | -94.2 | 0 | 0 of 52 |
| 2020 | 9.13-45.90 | 53/0/0 | +307.8% | +258.1 | 45 | 45 of 53 |
| 2021 | 20.06-33.93 | 27/18/7 | +125.9% | +124.4 | 52 | 27 of 52 |
| 2022 | 33.21-73.55 | 38/14/0 | +2.4% | -41.3 | 8 | 9 of 52 |
| 2023 | 56.07-66.91 | 52/0/0 | -24.8% | -72.1 | 0 | 0 of 52 |
| 2024 | 47.13-69.25 | 49/2/0 | -2.2% | -41.6 | 1 | 1 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 356 | +3.1% | -29.6 | 38% |
| tier ACCUMULATE | 52 | +19.0% | -23.6 | 29% |
| tier WATCHLIST | 67 | +14.7% | -20.9 | 48% |
| tier AVOID | 411 | -6.2% | -30.1 | 7% |
| price below the EPP floor | 153 | -19.1% | -66.3 | 28% |
| price above the EPP floor | 733 | +1.4% | -27.4 | 23% |
| CHEAP on the highest EPS of the history | 90 | -18.3% | -61.3 | 44% |
| CHEAP on a lower EPS | 225 | +10.3% | -29.1 | 36% |
| label holds in every robustness variant | 560 | -4.1% | -28.7 | 21% |
| label changes in some variant | 326 | +4.7% | -28.4 | 29% |

- **The stock itself decided most calls.** Over two years OXY returned a median of -0.5% and trailed SPY on 76% of the dates. RICH was right on 87% of its dates against 76% for calling every date RICH, CHEAP on 39% against 24%; FAIR (8% against 13%) did worse. Two labels carry some
  information, and a constant "will lag" would have beaten the model (76% against 61%).
- **CHEAP was right in two crashes and wrong everywhere else.** The 35 CHEAP dates from October 2008 to 2009 and the 79 from 2020-02-28 to 2022-02-18 were right on all 114. The other 201 were right on 10 and returned a median of -17.9%, 66 points behind SPY. In the crashes the price
  had fallen; in 2019 and 2023 the earnings in use were about to.
- **All 99 dates below $34 cleared the hurdle,** and 98 beat SPY. They are one episode, 2020-02-28 to 2022-01-21.
- **The entry price ranked the returns best (Spearman -0.31), then Ratio B (-0.19), the EPP gap (-0.16) and the P/E percentile (-0.15).** The entry price is right inside all seventeen years. The adjusted gap (-0.02) carries nothing and the proxy composite (-0.21) has the wrong sign: strong quarters came near the
  tops. Read the year counts with care: the end prices of one year's dates overlap, so a lower entry price raises the return by arithmetic. The figure across all dates is the harder test.
- **The EPP floor did not work for this producer.** Below it 43 of 153 dates beat SPY, 40 of them in 2020 and 3 in 2009; none did in 2019 (0 of 37), 2023 (0 of 44) or 2024 (0 of 21). The floor is a multiple of the last full year's EPS and falls after the earnings do. More than 100% above it 4 of 292 dates cleared the
  hurdle.
- **BUY meant little:** 356 dates carried it and 38% beat SPY, with a median 30 points behind. AVOID was the useful tier: 93% of its 411 calls held and 7% of the dates beat SPY.
- **Agreement of the robustness variants** made the calls right more often (73% against 40%), because most unanimous dates are RICH; the return itself was no better (-4.1% against +4.7%).
- **The kind** is DURABLE on every date, by the rule that reads the 10-K's own words. A producer whose adjusted EPS went from $4.83 to $0.12 and from $1.45 to a loss to $9.35 is cyclical in all but the wording. The label moves no price state.
- **Not scored yet:** 52 CHEAP dates from late December 2024 to December 2025 returned a median of +30.1% in one year and 35 beat SPY. The last date, 2026-12-18 ($50.14), is RICH with an AVOID tier.
- **Hypotheses, to test elsewhere and never to fold into OXY's method:** (1) for a producer, CHEAP is worth reading when the price has fallen and not when the last year was a peak; (2) a panic floor built on one year's EPS needs earnings that have already fallen; (3) debt and pending purchases, which r2
  does not read, preceded the worst group (2018-2019).
