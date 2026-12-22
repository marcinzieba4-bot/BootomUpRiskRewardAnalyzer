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
