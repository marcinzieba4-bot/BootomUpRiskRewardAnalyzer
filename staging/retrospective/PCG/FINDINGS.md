# PCG 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It reads `outcome.json` (labels), which no model, builder, fact sheet or rule may use. The
patterns are hypotheses to test on other tickers or periods, never rules to fold back into this archive (retro/README.md, "The one rule").
Written after the build, the validation outputs, the README section and the firewall result were committed and pushed. Tables from
`python3 retro/generators/pcg/findings_tables.py 2008,2009`; "Call held" is `retro_tool`'s check (RICH: misses the 15%/yr hurdle and lags
SPY; FAIR: within 15pp of SPY; CHEAP: clears the hurdle or beats SPY).

## The 105 dates at a glance

| Class | Dates | Median 2-yr total return | Median vs SPY | Median m12-24 avg price | Cleared hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|---|
| RICH (AVOID) | 63 | +14.4% | -3.7pp | +6.0% | 3 | 29 | 31 |
| FAIR (AVOID or WATCHLIST) | 40 | +31.4% | -10.4pp | +16.8% | 17 | 15 | 9 |
| CHEAP (ACCUMULATE) | 2 | +66.3% | +32.3pp | +43.8% | 2 | 2 | 2 |

All dates: median 2-year total return +21.0%; 22 of 105 cleared the 15%/yr hurdle (32.2% over two years), 46 beat SPY, 42 calls held.
The 2-year price landed nearest the BASE scenario on 91 dates and the BULL one on 14; never near BEAR (the window's 4x floor).

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-09-12) | 28 | +16.0% | +6.1% to +25.8% | 0 | 28 | +3.7% | 0 |
| class FAIR, legacy tier AVOID (2008-06-06 to 2008-12-26) | 10 | +23.4% | +12.6% to +34.1% | 2 | 8 | +9.6% | 1 |
| class FAIR, legacy tier WATCHLIST (2008-07-25 to 2008-12-12) | 12 | +36.6% | +28.6% to +48.3% | 8 | 7 | +18.3% | 7 |
| class CHEAP, legacy tier ACCUMULATE (2008-10-10 to 2008-10-17) | 2 | +69.1% | +63.4% to +69.1% | 2 | 2 | +46.3% | 2 |
| FY07E $2.75 (the Q3 2007 release's $2.70-2.80) (2008-01-04 to 2008-02-15) | 7 | +11.1% | +6.1% to +18.6% | 0 | 7 | -4.1% | 0 |
| FY08E $2.95 (the Q4 2007 release's $2.90-3.00) (2008-02-22 to 2008-05-02) | 11 | +19.5% | +14.4% to +25.8% | 0 | 11 | +5.1% | 0 |
| FY08E $2.95 (the Q1 2008 release's $2.90-3.00) (2008-05-07 to 2008-08-01) | 13 | +16.0% | +12.5% to +29.3% | 0 | 13 | +7.4% | 0 |
| FY08E $2.95 (the Q2 2008 release's $2.90-3.00) (2008-08-07 to 2008-10-31) | 13 | +27.2% | +14.3% to +69.1% | 4 | 13 | +12.7% | 4 |
| FY08E $2.95 (the Q3 2008 release's $2.90-3.00) (2008-11-07 to 2008-12-26) | 8 | +36.6% | +32.5% to +44.0% | 8 | 1 | +18.3% | 6 |
| latest print Q3 2007 (2008-01-04 to 2008-02-15) | 7 | +11.1% | +6.1% to +18.6% | 0 | 7 | -4.1% | 0 |
| latest print Q4 2007 (2008-02-22 to 2008-05-02) | 11 | +19.5% | +14.4% to +25.8% | 0 | 11 | +5.1% | 0 |
| latest print Q1 2008 (2008-05-07 to 2008-08-01) | 13 | +16.0% | +12.5% to +29.3% | 0 | 13 | +7.4% | 0 |
| latest print Q2 2008 (2008-08-07 to 2008-10-31) | 13 | +27.2% | +14.3% to +69.1% | 4 | 13 | +12.7% | 4 |
| latest print Q3 2008 (2008-11-07 to 2008-12-26) | 8 | +36.6% | +32.5% to +44.0% | 8 | 1 | +18.3% | 6 |

3y (52 dates with one): 2 of 52 cleared, 42 beat SPY; range +9.9% to +63.3%; 2-year maximum drawdown -33.9% to -13.8%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier AVOID (2009-01-02 to 2009-05-01) | 13 | +31.3% | +20.6% to +35.2% | 4 | 0 | +17.7% | 1 |
| class FAIR, legacy tier WATCHLIST (2009-02-20 to 2009-04-24) | 5 | +33.5% | +29.2% to +39.3% | 3 | 0 | +23.0% | 0 |
| class RICH, legacy tier AVOID (2009-05-07 to 2009-12-31) | 35 | +12.3% | -6.9% to +39.3% | 3 | 1 | +11.8% | 31 |
| FY08E $2.95 (the Q3 2008 release's $2.90-3.00) (2009-01-02 to 2009-02-20) | 8 | +32.3% | +27.3% to +39.3% | 5 | 0 | +18.0% | 1 |
| FY09E $3.2 (the Q4 2008 release's $3.15-3.25) (2009-02-25 to 2009-05-01) | 10 | +31.3% | +20.6% to +36.0% | 2 | 0 | +21.1% | 0 |
| FY09E $3.2 (the Q1 2009 release's $3.15-3.25) (2009-05-07 to 2009-07-31) | 13 | +21.4% | +11.5% to +39.3% | 3 | 0 | +20.9% | 10 |
| FY09E $3.2 (the Q2 2009 release's $3.15-3.25) (2009-08-06 to 2009-10-23) | 12 | +12.2% | +8.4% to +14.8% | 0 | 1 | +11.2% | 11 |
| FY09E $3.2 (the Q3 2009 release's $3.15-3.25) (2009-10-30 to 2009-12-31) | 10 | +0.5% | -6.9% to +13.8% | 0 | 0 | +3.8% | 10 |
| latest print Q3 2008 (2009-01-02 to 2009-02-20) | 8 | +32.3% | +27.3% to +39.3% | 5 | 0 | +18.0% | 1 |
| latest print Q4 2008 (2009-02-25 to 2009-05-01) | 10 | +31.3% | +20.6% to +36.0% | 2 | 0 | +21.1% | 0 |
| latest print Q1 2009 (2009-05-07 to 2009-07-31) | 13 | +21.4% | +11.5% to +39.3% | 3 | 0 | +20.9% | 10 |
| latest print Q2 2009 (2009-08-06 to 2009-10-23) | 12 | +12.2% | +8.4% to +14.8% | 0 | 1 | +11.2% | 11 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +0.5% | -6.9% to +13.8% | 0 | 0 | +3.8% | 10 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range +1.2% to +41.2%; 2-year maximum drawdown -24.1% to -12.6%.

## What it suggests (hypotheses, not rules)

- **The window's crisis floor made the class a market-timing call more than a valuation call.** With the 2001-2003 energy crisis and
  Chapter 11 prices in the P/E window (the 10th percentile at 4.0-4.4x), Ratio B stayed high and the class read RICH or AVOID on most
  dates whatever the price did. In 2008 the 28 RICH dates beat SPY by 21-37pp over two years (a defensive utility through the crash),
  so none of those calls held; in 2009 the 35 RICH dates lagged SPY's recovery and 31 held. The same reading of the same company scored
  0 of 28 and then 31 of 35 for reasons the model never saw (the market's path), which says the call carried little stock-specific
  information here. A hypothesis to test on other tickers whose windows hold a bankruptcy or crisis: whether excluding those years from
  the P/E window (the sensitivity that moves 93 classes to FAIR or CHEAP) would have scored better or worse across names, decided by a new
  method version and a full re-run, never for PCG alone.
- **The two CHEAP dates were the October 2008 sell-off** ($29.70 and $30.80, 10.1-10.4x FY08E): +63% and +69% over two years, the best
  of the series. A two-date sample.
- **FAIR in late 2008 and early 2009 was the better entry** (median +31% over two years, 17 of 40 clearing the hurdle), but it lagged
  SPY's 2009 rebound by a median 10pp, so FAIR's own check (within 15pp of SPY) held on only 9.
- **The 3-year view:** 2 of 52 dates of 2008 cleared the hurdle over three years (42 beat SPY); none of 2009's 53 did (and none beat SPY).
- **Profile drift (label only):** every date was DURABLE, risk 2 point in time; today's profile reads SPECIAL, risk 3 (the later
  wildfire liabilities and the 2019 Chapter 11 case, none of it public before 2010 and none of it an input).

The judgement calls that could carry hindsight are listed in retro/README.md, "PCG"; nothing here changes them.
