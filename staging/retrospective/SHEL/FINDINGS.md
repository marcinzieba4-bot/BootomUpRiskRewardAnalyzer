# SHEL 2008-2009: findings (HINDSIGHT)

**Everything here uses prices from after the as-of dates.** These are labels and hypotheses. They are never inputs to a fact sheet, a
builder, a threshold or another ticker's models. They were computed on 2026-12-23, after the 105 models, the README section and the firewall
result were committed and pushed, and nothing in the build was changed afterwards. Tables: `retro/generators/shel/findings_tables.py 2008,2009`
and `retro/tools/all_years_summary.py SHEL`; per date: `SERIES.md`. Returns are on the Class A ADR (NYSE: RDS.A) in dollars, dividends included.

All 105 dates (2008-01-04 to 2009-12-31) were CHEAP and BUY, so neither the class nor the tier separates anything.

## Two-year total returns

| Group | Dates | Median | Range | Cleared 15%/yr | Beat SPY | Median return to the average price of months 12-24 |
|---|---|---|---|---|---|---|
| all | 105 | +27.1% | -31.1% to +88.4% | 47 | 63 | +13.4% |
| 2008 | 52 | -9.8% | -31.1% to +57.9% | 10 | 26 | -20.9% |
| 2009 | 53 | +42.4% | +17.7% to +88.4% | 37 | 37 | +21.8% |
| Q3 2007 print (2008-01-04 to 01-25) | 4 | -11.0% | -18.2% to -9.8% | 0 | 1 | -29.4% |
| Q4 2007 print (2008-02-01 to 04-25) | 13 | -11.3% | -14.3% to -0.9% | 0 | 8 | -23.1% |
| Q1 2008 print (2008-04-30 to 07-25) | 13 | -25.7% | -31.1% to -13.0% | 0 | 0 | -28.9% |
| Q2 2008 print (2008-08-01 to 10-24) | 13 | +0.6% | -13.2% to +55.5% | 3 | 12 | -8.9% |
| Q3 2008 print (2008-10-31 to 12-26) | 9 | +38.3% | +28.2% to +57.9% | 7 | 5 | +10.8% |
| Q3 2008 print (2009-01-02 to 01-23) | 4 | +47.6% | +33.3% to +56.4% | 4 | 0 | +15.9% |
| Q4 2008 print (2009-01-30 to 04-24) | 13 | +72.2% | +45.8% to +88.4% | 13 | 5 | +33.7% |
| Q1 2009 print (2009-04-30 to 07-24) | 13 | +54.8% | +38.8% to +84.3% | 13 | 9 | +27.3% |
| Q2 2009 print (2009-07-31 to 10-23) | 13 | +24.5% | +18.2% to +52.5% | 3 | 13 | +21.2% |
| Q3 2009 print (2009-10-30 to 12-31) | 10 | +31.2% | +17.7% to +33.5% | 4 | 10 | +14.0% |

The call held (hurdle cleared or SPY beaten) on 82 of 105 dates: 29 of 52 in 2008 and all 53 in 2009. Over three years 32 cleared the
hurdle and 59 beat SPY. The largest drawdown within two years was -55.6% (2008-01-04), the smallest -21.6% (2009-02-20).

## By distance to the EPP floor on the as-of date

| Price against the floor | Dates | Cleared 15%/yr | Beat SPY | Median 2-yr return |
|---|---|---|---|---|
| 15% below it to 6% above | 30 | 4 | 14 | -11.2% |
| 15% to 30% below | 44 | 17 | 31 | +22.4% |
| more than 30% below | 31 | 26 | 18 | +48.6% |

The deepest group is September 2008 to July 2009: one market bottom, not 31 independent observations.

## Hypotheses, to be tested on other tickers and periods, never fitted here

1. **A CHEAP label on record earnings said little for an oil company.** The 30 dates to 2008-07-25 were bought at 6.6-10.6x peak or near-peak
   earnings; none cleared the hurdle, and the 13 bought between the Q1 and Q2 2008 prints all lost to SPY.
2. **Distance below the EPP floor ranked the returns that the class did not** (rank correlation with the two-year return -0.68), mostly because
   it follows the price itself (-0.97). One cycle of one stock can't set a threshold.
3. **The signals pointed the wrong way.** The proxy composite was highest when oil was (rank correlation -0.75, the wrong sign in both years).
4. **The scenario prices were too high.** The price two years on was nearest to the BEAR scenario on 92 dates and to BASE on 13, never to BULL. BASE's
   +43% to +58% a year in 2008 is one quarter's oil price carried forward.
5. **The long window, not the stock, made every date CHEAP.** The sensitivity runs (point in time) show 39-40 dates RICH or FAIR on a five-year window or IFRS
   years alone. The dates bought in 2009 did well on any label.
