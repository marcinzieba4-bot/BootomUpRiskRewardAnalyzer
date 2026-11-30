# UPS retrospective findings (hindsight)

Patterns seen in `outcome.json` for the UPS weekly dates: 105 from 2008-01-04 to 2009-12-31, all United Parcel Service, Inc. (NYSE: UPS,
the class B common stock). They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored
only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed (b4f8a73ec, eb26df6a9,
b4c5980e5), on 2026-11-30. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today
DURABLE, risk 3, then CYCLICAL, risk 2) was first seen there, after every model had been built, validated and committed. Every date has its
6-month, 1-, 2- and 3-year horizons. Total returns include the dividends ($0.42-$0.45 a quarter in the range). The 15%/yr hurdle is +32.2%
over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should miss the hurdle and
lag it, FAIR sits between. Tables: `python3 retro/generators/ups/findings_tables.py 2008,2009`.
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +3.6% | -17.5% to +57.9% | 10 | 44 | -9.7% | 48 |
| FY07E $4.175 (the Q4 2006 release's $4.10-4.25) (2008-01-04 to 2008-02-01) | 5 | -9.2% | -16.0% to -2.4% | 0 | 5 | -24.6% | 5 |
| FY08E $4.40 (the Q4 2007 release's $4.30-4.50) (2008-02-05 to 2008-04-18) | 11 | -8.9% | -17.5% to -1.9% | 0 | 9 | -23.2% | 9 |
| FY08E $4.05 (the Q1 2008 release's $3.90-4.20) (2008-04-25 to 2008-07-18) | 13 | -0.7% | -6.5% to +9.8% | 0 | 13 | -14.9% | 13 |
| FY08E $3.60 (the Q2 2008 release's $3.50-3.70) (2008-07-25 to 2008-12-26) | 23 | +26.4% | +3.6% to +57.9% | 10 | 17 | +10.1% | 21 |
| latest print Q3 2007 (2008-01-04 to 2008-02-01) | 5 | -9.2% | -16.0% to -2.4% | 0 | 5 | -24.6% | 5 |
| latest print Q4 2007 (2008-02-05 to 2008-04-18) | 11 | -8.9% | -17.5% to -1.9% | 0 | 9 | -23.2% | 9 |
| latest print Q1 2008 (2008-04-25 to 2008-07-18) | 13 | -0.7% | -6.5% to +9.8% | 0 | 13 | -14.9% | 13 |
| latest print Q2 2008 (2008-07-25 to 2008-10-24) | 14 | +10.2% | +3.6% to +57.9% | 3 | 14 | -4.9% | 14 |
| latest print Q3 2008 (2008-10-28 to 2008-12-26) | 9 | +41.5% | +26.4% to +47.2% | 7 | 3 | +20.9% | 7 |
3y (52 dates with one): 2 of 52 cleared, 45 beat SPY; range +1.4% to +64.5%
## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 51 | +44.0% | +16.0% to +93.5% | 36 | 40 | +32.1% | 51 |
| class FAIR, legacy tier BUY (2009-09-11 to 2009-09-18) | 2 | +19.9% | +15.8% to +19.9% | 0 | 2 | +20.6% | 2 |
| FY08E $3.60 (the Q2 2008 release's $3.50-3.70) (2009-01-02 to 2009-01-30) | 5 | +58.0% | +35.9% to +75.1% | 5 | 4 | +35.3% | 5 |
| FY09E $3.50 (the last full year, FY08's $3.50) (2009-02-06 to 2009-12-31) | 48 | +40.4% | +15.8% to +93.5% | 31 | 38 | +32.0% | 48 |
| latest print Q3 2008 (2009-01-02 to 2009-01-30) | 5 | +58.0% | +35.9% to +75.1% | 5 | 4 | +35.3% | 5 |
| latest print Q4 2008 (2009-02-06 to 2009-04-24) | 12 | +68.5% | +39.9% to +93.5% | 12 | 5 | +48.0% | 12 |
| latest print Q1 2009 (2009-04-28 to 2009-07-17) | 12 | +50.3% | +35.1% to +61.4% | 12 | 9 | +37.6% | 12 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +27.5% | +15.8% to +46.0% | 2 | 13 | +31.2% | 13 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +31.8% | +22.6% to +40.4% | 5 | 11 | +23.2% | 11 |
3y (53 dates with one): 30 of 53 cleared, 38 beat SPY; range +34.9% to +106.9%

## What the labels suggest (hypotheses only)

- **The CHEAP calls held on 99 of 103 dates, the FAIR calls on both;** BUY was the tier on all 105. "Held" is mostly the benchmark leg: in
  2008 only 10 of 52 CHEAP dates cleared the 15%/yr hurdle (all from the late-July FY08E $3.60 guide on), and the January-April 2008 dates
  lost 2-18% over two years while mostly beating SPY in the crash; 44 of 52 beat SPY. In 2009, 36 of 51 CHEAP dates cleared the hurdle (all 24 from
  February to July) and 40 beat SPY.
- **The four misses** are 2008-02-15 and 2008-03-07 (lagging SPY by 1-4 points on -17.5% and -12.3%) and 2008-11-28 and 2008-12-05 (+26% and
  +31%, under the hurdle, behind SPY's rebound by 10-14 points).
- **CHEAP rested on the window, not on a low price:** the 1999-2009 window's 22.5-24.4x median comes from UPS's listing-era multiples, so
  16-18x in early 2008 sat at the 0th-10th percentile and called CHEAP while the stock still had a fall of 32-49% ahead of it within two
  years (the maximum drawdown of every 2008 date). A shorter window (33 classes in the sensitivity, mostly CHEAP to RICH in 2009) would have
  called those dates differently; whether that is better is a hypothesis for other tickers' listing-era windows, not a rule here.
- **FY2009 on FY08's $3.50** (no fiscal-year guide): 2009's EPS turned out lower, so the 2009 P/Es were understated; the CHEAP calls held
  anyway on the price recovery. The FY2008-at-GAAP sensitivity (36 classes, CHEAP to RICH from April 2009) would have missed most of them.
- **Scenario landing:** the two-year price landed nearest BEAR on 57 dates and BASE on 48, never BULL: the BULL scenario's decade CAGR
  (on the 1997 strike year in the FY2006 vintage) was not reached in 2010-2011.

These are one stock's labels over one crash and recovery; the method is unchanged.
