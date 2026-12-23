# OXY 2008-2013: findings (HINDSIGHT)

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
