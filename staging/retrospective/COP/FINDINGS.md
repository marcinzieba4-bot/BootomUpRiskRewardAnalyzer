# COP 2008-2009: findings (HINDSIGHT)

**Everything here uses prices from after the as-of dates.** These are labels and hypotheses. They are never inputs to a fact sheet, a
builder, a threshold or another ticker's models, and nothing in the COP build was changed after they were computed (2026-12-23). Tables:
`retro/generators/cop/findings_tables.py 2008,2009`; per date: `SERIES.md`. The 2012-05-01 distribution counts as value kept in the returns that
cross it (three-year horizons from May 2009 on).

103 of the 105 dates (2008-01-04 to 2009-12-31) were CHEAP and all 105 were BUY, so neither the class nor the tier separates anything.

## Two-year total returns

| Group | Dates | Median | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 |
|---|---|---|---|---|---|---|
| all | 105 | +40.3% | -42.6% to +138.2% | 58 | 48 | +13.6% |
| 2008 | 52 | -27.5% | -42.6% to +46.4% | 6 | 0 | -38.4% |
| 2009 | 53 | +61.5% | +31.6% to +138.2% | 52 | 48 | +46.8% |
| Q3 2007 print (2008-01-04 to 2008-01-18) | 3 | -30.9% | -34.1% to -22.1% | 0 | 0 | -45.2% |
| Q4 2007 print (2008-01-24 to 2008-04-18) | 13 | -29.1% | -37.3% to -24.7% | 0 | 0 | -40.0% |
| Q1 2008 print (2008-04-25 to 2008-07-18) | 13 | -36.2% | -42.6% to -25.9% | 0 | 0 | -45.4% |
| Q2 2008 print (2008-07-24 to 2008-10-17) | 13 | -24.0% | -30.4% to +31.8% | 0 | 0 | -33.2% |
| Q3 2008 print (2008-10-23 to 2008-12-26) | 10 | +36.1% | +22.0% to +46.4% | 6 | 0 | +8.1% |
| Q3 2008 print (2009-01-02 to 2009-01-23) | 4 | +45.4% | +31.6% to +48.9% | 3 | 0 | +13.6% |
| Q4 2008 print (2009-01-29 to 2009-04-17) | 12 | +109.5% | +58.0% to +138.2% | 12 | 11 | +52.8% |
| Q1 2009 print (2009-04-24 to 2009-07-24) | 14 | +78.8% | +64.5% to +106.2% | 14 | 14 | +50.5% |
| Q2 2009 print (2009-07-30 to 2009-10-23) | 13 | +53.5% | +35.5% to +77.4% | 13 | 13 | +50.8% |
| Q3 2009 print (2009-10-29 to 2009-12-31) | 10 | +49.1% | +36.6% to +52.7% | 10 | 10 | +40.2% |

The call held (hurdle cleared or SPY beaten) on 58 of 105 dates. Over three years 58 cleared the hurdle and 70 beat SPY. The largest drawdown
within two years was -63.3% (2008-01-04), the smallest -18.2% (2009-02-20).

## By distance to the EPP floor on the as-of date

| Price against the floor | Dates | Cleared 15%/yr | Beat SPY | Median 2-yr return |
|---|---|---|---|---|
| above it | 42 | 1 | 0 | -30.0% |
| at or below it | 63 | 57 | 48 | +53.7% |

Prices were first below the floor on 2008-10-10. The two groups are almost the same as before and after the crash of autumn 2008: one episode, not
105 independent observations.

## Hypotheses, to be tested on other tickers and periods, never fitted here

1. **Cheap on record earnings is not a buy signal by itself for an oil company.** The 29 dates to 2008-07-18 were bought at 7.5-9.5x earnings
   near the stock's own median (39th-65th percentile), and none cleared the hurdle or beat SPY.
2. **The distance to the EPP floor carried the information the class did not.** One cycle of one stock can't set a threshold.
3. **The class was CHEAP through the bull scenarios.** BULL (+41.4%/yr from 1998's $0.44) and XBULL (+186.2%/yr) held Ratio B under 0.6 on every date,
   so the tier never moved.
4. **The adjusted anchor did not hurt in 2009.** The price was read on 2008's $10.66 while quarters earned $0.56 to $1.00; the recovery of 2010-2011
   made that look right. A slower recovery would have left the same CHEAP calls wrong.
