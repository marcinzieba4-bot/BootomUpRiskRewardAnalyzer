# ECL retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 ECL weekly dates from 2008-01-04 to 2009-12-31, all Ecolab Inc. (NYSE: ECL). They are **labels
and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time build, validation
outputs, README section and firewall result were committed and pushed (891e69f08a, 9bf62eae63, 20fe76f65f), on 2026-12-22. Every date has its
6-month, 1-, 2- and 3-year horizons. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle
or beat the benchmark (SPY), RICH should miss the hurdle and lag it, FAIR sits between. Tables: `retro/generators/ecl/findings_tables.py`.

## What stands out

- **88 of 105 calls held:** CHEAP 88 of 100, RICH 0 of 5. All five RICH dates (January and February 2008) returned -7.9% to -1.0% over two
  years, so they missed the hurdle as called, but beat SPY by 8 to 11 points: "RICH" was right on return and wrong on relative return.
- **CHEAP was mostly a relative call in 2008.** Of its 47 dates that year only 10 cleared the hurdle, all from 2008-10-10 on, and 41 beat SPY.
  Bought from February to July 2008 near 23-26x earnings, the stock returned -9.9% to +13.9% in two years with a drawdown of 40%.
- **The price against the EPP floor separates the absolute returns.** The dates at least 11% below the floor (2008-10-10 to 2009-07-24, 42 dates)
  returned +30.1% to +65.9%, and 40 of them cleared the hurdle. The CHEAP dates less than 11% below it or above it returned -9.9% to +32.7%, and
  1 of 58 cleared it.
- **The weakest CHEAP group is August to October 2009** (the Q2 2009 print, $40.90-47.05): 4 of 13 held, +6.6% to +25.4%. The price had
  recovered to the floor while BASE growth was under 1%/yr.
- **The bear market's fixed-currency sales signals did not matter:** the 13 dates with all five data signals at BEAR (the Q1 2009 print) returned
  +35.5% to +54.9%.

**A testable use for the live model** (a hypothesis from one ticker and one recession, with overlapping two-year windows, so far fewer than 105
independent observations): split CHEAP by the distance to the EPP floor, and treat only "well below the floor" as a call on absolute return. Test it
on other tickers and periods before relying on it.


## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2008-01-04 to 2008-02-01) | 3 | -7.2% | -7.9% to -3.7% | 0 | 3 | -18.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2008-01-18 to 2008-02-08) | 2 | -1.0% | -6.3% to -1.0% | 0 | 2 | -14.6% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-25 to 2008-01-25) | 1 | -0.3% | -0.3% to -0.3% | 0 | 1 | -12.9% | 1 |
| class CHEAP, legacy tier BUY (2008-02-13 to 2008-12-26) | 46 | +8.2% | -9.9% to +52.8% | 10 | 40 | -0.1% | 44 |
| FY07E $1.655 (the Q3 2007 release's $1.65-1.66) (2008-01-04 to 2008-02-08) | 6 | -3.7% | -7.9% to -0.3% | 0 | 6 | -15.8% | 1 |
| FY08E $1.86 (the Q4 2007 release's $1.84-1.88) (2008-02-13 to 2008-04-18) | 10 | +1.7% | -9.9% to +4.1% | 0 | 10 | -5.6% | 10 |
| FY08E $1.86 (the Q1 2008 release's $1.84-1.88) (2008-04-25 to 2008-07-18) | 13 | +7.9% | +2.6% to +13.9% | 0 | 13 | -1.1% | 13 |
| FY08E $1.865 (the Q2 2008 release's $1.85-1.88) (2008-07-25 to 2008-10-17) | 13 | +11.2% | +2.7% to +33.7% | 2 | 12 | +0.6% | 13 |
| FY08E $1.86 (the Q3 2008 release's $1.85-1.87) (2008-10-24 to 2008-12-26) | 10 | +39.6% | +30.1% to +52.8% | 8 | 5 | +32.0% | 8 |
| latest print Q3 2007 (2008-01-04 to 2008-02-08) | 6 | -3.7% | -7.9% to -0.3% | 0 | 6 | -15.8% | 1 |
| latest print Q4 2007 (2008-02-13 to 2008-04-18) | 10 | +1.7% | -9.9% to +4.1% | 0 | 10 | -5.6% | 10 |
| latest print Q1 2008 (2008-04-25 to 2008-07-18) | 13 | +7.9% | +2.6% to +13.9% | 0 | 13 | -1.1% | 13 |
| latest print Q2 2008 (2008-07-25 to 2008-10-17) | 13 | +11.2% | +2.7% to +33.7% | 2 | 12 | +0.6% | 13 |
| latest print Q3 2008 (2008-10-24 to 2008-12-26) | 10 | +39.6% | +30.1% to +52.8% | 8 | 5 | +32.0% | 8 |
3y (52 dates with one): 8 of 52 cleared, 49 beat SPY; range +2.3% to +75.5%
1y range -32.4 41.9 excess 2y -12.8 26.6
drawdown -41.7 -18.4

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +38.6% | +6.6% to +65.9% | 31 | 20 | +28.4% | 43 |
| FY08E $1.86 (the Q3 2008 release's $1.85-1.87) (2009-01-02 to 2009-01-16) | 3 | +44.1% | +36.7% to +50.6% | 3 | 2 | +31.8% | 3 |
| FY08E $1.86 (the 8-K of 2009-01-20's $1.85-1.87) (2009-01-23 to 2009-02-06) | 3 | +46.9% | +43.9% to +48.6% | 3 | 0 | +35.6% | 3 |
| FY09E $2.00 (the Q4 2008 release's $1.95-2.05) (2009-02-13 to 2009-04-24) | 11 | +51.6% | +38.5% to +65.9% | 11 | 0 | +45.4% | 11 |
| FY09E $2.00 (the Q1 2009 release's $1.95-2.05) (2009-04-29 to 2009-07-24) | 13 | +46.1% | +35.5% to +54.9% | 13 | 5 | +31.7% | 13 |
| FY09E $1.99 (the Q2 2009 release's $1.96-2.02) (2009-07-29 to 2009-10-23) | 13 | +16.7% | +6.6% to +25.4% | 0 | 4 | +15.2% | 4 |
| FY09E $1.995 (the Q3 2009 release's $1.98-2.01) (2009-10-28 to 2009-12-31) | 10 | +26.3% | +22.6% to +32.7% | 1 | 9 | +14.4% | 9 |
| latest print Q3 2008 (2009-01-02 to 2009-02-06) | 6 | +46.9% | +36.7% to +50.6% | 6 | 2 | +35.6% | 6 |
| latest print Q4 2008 (2009-02-13 to 2009-04-24) | 11 | +51.6% | +38.5% to +65.9% | 11 | 0 | +45.4% | 11 |
| latest print Q1 2009 (2009-04-29 to 2009-07-24) | 13 | +46.1% | +35.5% to +54.9% | 13 | 5 | +31.7% | 13 |
| latest print Q2 2009 (2009-07-29 to 2009-10-23) | 13 | +16.7% | +6.6% to +25.4% | 0 | 4 | +15.2% | 4 |
| latest print Q3 2009 (2009-10-28 to 2009-12-31) | 10 | +26.3% | +22.6% to +32.7% | 1 | 9 | +14.4% | 9 |
3y (53 dates with one): 48 of 53 cleared, 49 beat SPY; range +39.7% to +105.2%
1y range 6.6 46.1 excess 2y -32.8 15.8
drawdown -21.5 -13.0
