# OXY 2008-2009: findings (HINDSIGHT)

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
