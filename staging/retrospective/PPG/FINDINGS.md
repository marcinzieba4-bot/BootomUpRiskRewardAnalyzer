# PPG retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 PPG weekly dates from 2008-01-04 to 2009-12-31. They are **labels and hypotheses**: never feed
them back into the method or the fact sheet, and never into another ticker's. The batch was scored only after its point-in-time build,
validation outputs, README section and firewall result were committed and pushed (1429c61321, af02fd1eb6, 5eea9d8549, 7ce2aa0173, 210365e390), on 2026-12-22.
The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today CYCLICAL, risk 2) was first seen
there, after every model had been committed; the models keep DURABLE. Every date has its 6-month, 1-, 2- and 3-year horizons with dividends.
The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat SPY.
The tables come from `retro/generators/ppg/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier AVOID (2008-01-04 to 2008-01-04) | 1 | -2.8% | -2.8% to -2.8% | 0 | 1 | -27.1% | 1 |
| class FAIR, legacy tier WATCHLIST (2008-01-11 to 2008-01-11) | 1 | +4.3% | +4.3% to +4.3% | 0 | 1 | -22.5% | 0 |
| class CHEAP, legacy tier BUY (2008-01-18 to 2008-12-26) | 50 | +16.5% | -5.1% to +121.1% | 13 | 50 | -3.3% | 50 |
| FY07E $3.92 (2008-01-04 to 2008-01-11) | 2 | +4.3% | -2.8% to +4.3% | 0 | 2 | -22.5% | 1 |
| FY08E $4.91 (2008-01-18 to 2008-12-26) | 50 | +16.5% | -5.1% to +121.1% | 13 | 50 | -3.3% | 50 |
| latest print Q3 2007 (2008-01-04 to 2008-01-11) | 2 | +4.3% | -2.8% to +4.3% | 0 | 2 | -22.5% | 1 |
| latest print Q4 2007 (2008-01-18 to 2008-04-11) | 13 | +6.8% | -5.1% to +18.6% | 0 | 13 | -16.1% | 13 |
| latest print Q1 2008 (2008-04-18 to 2008-07-11) | 13 | +11.4% | +4.7% to +24.3% | 0 | 13 | -6.9% | 13 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | +14.1% | +9.3% to +71.7% | 2 | 13 | +0.0% | 13 |
| latest print Q3 2008 (2008-10-17 to 2008-12-26) | 11 | +86.6% | +63.4% to +121.1% | 11 | 11 | +51.7% | 11 |
3y (52 dates with one): 29 of 52 cleared, 52 beat SPY; range +17.5% to +129.5%
1y range -46.5 59.3 excess 2y 12.9 71.9
drawdown -58.0 -36.8

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-03-27) | 10 | +164.4% | +100.0% to +215.8% | 10 | 10 | +112.6% | 10 |
| class CHEAP, legacy tier ACCUMULATE (2009-01-16 to 2009-02-06) | 3 | +120.5% | +111.1% to +130.5% | 3 | 3 | +78.2% | 3 |
| class FAIR, legacy tier WATCHLIST (2009-04-03 to 2009-04-09) | 2 | +123.1% | +121.6% to +123.1% | 2 | 2 | +67.8% | 0 |
| class RICH, legacy tier AVOID (2009-04-17 to 2009-12-31) | 32 | +48.6% | +27.0% to +117.7% | 30 | 32 | +48.3% | 0 |
| class RICH, legacy tier WATCHLIST (2009-05-01 to 2009-07-10) | 6 | +124.9% | +108.1% to +130.1% | 6 | 6 | +86.2% | 0 |
| FY08E $4.91 (2009-01-02 to 2009-01-09) | 2 | +102.9% | +100.0% to +102.9% | 2 | 2 | +59.6% | 2 |
| FY09E $3.25 (2009-01-16 to 2009-12-31) | 51 | +96.1% | +27.0% to +215.8% | 49 | 51 | +67.4% | 11 |
| latest print Q3 2008 (2009-01-02 to 2009-01-09) | 2 | +102.9% | +100.0% to +102.9% | 2 | 2 | +59.6% | 2 |
| latest print Q4 2008 (2009-01-16 to 2009-04-09) | 13 | +154.8% | +111.1% to +215.8% | 13 | 13 | +97.3% | 11 |
| latest print Q1 2009 (2009-04-17 to 2009-07-10) | 13 | +111.9% | +96.1% to +130.1% | 13 | 13 | +75.9% | 0 |
| latest print Q2 2009 (2009-07-17 to 2009-10-09) | 13 | +39.2% | +27.0% to +89.7% | 11 | 13 | +48.6% | 0 |
| latest print Q3 2009 (2009-10-16 to 2009-12-31) | 12 | +48.6% | +37.2% to +66.2% | 12 | 12 | +42.1% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +103.2% to +229.8%
1y range 23.8 122.4 excess 2y 13.9 117.1
drawdown -36.8 -15.2

## What stands out

- **Every date beat SPY over two and three years,** whatever its class (two-year excess +13 to +117 points). So the class did not separate
  winners from losers against the index: all 63 CHEAP calls "held", and none of the 38 RICH ones did.
- **The CHEAP calls of early 2008 held by losing less than the market.** The 13 dates after the Q4 2007 print returned -5.1% to +18.6% over
  two years, with a fall of up to 58% on the way, and the price averaged 16% below entry in months 12-24. Only 13 of 2008's 50 CHEAP
  dates cleared the 15%/yr hurdle: 2 in October before the Q3 print and all 11 after it.
- **The CHEAP calls of January to March 2009 were the best of the range** (+100% to +216% over two years; all 13 cleared the hurdle).
- **The RICH calls were wrong on every date** (+27% to +130% over two years; 36 of 38 cleared the hurdle). They multiply FY08's GAAP $3.25,
  which holds $1.34 of listed charges, by the recession quarters' sales decline as BASE (-19% to -30%/yr). The sensitivity run before any
  outcome showed that the company's adjusted $4.59 makes all 38 CHEAP. Hypothesis only: near a trough, GAAP EPS after restructuring and
  acquisition charges, together with a BASE that carries the latest quarter forward, calls a recovering cyclical business RICH.
  It must be tested on other tickers and periods, never folded back.
- **SigmaKalon's sales in BASE did not decide a CHEAP call** (one class moved without them, in January 2008), but they set scenario prices
  no 2008 date came near.
- **Scenario landing:** nearest BEAR on 52 dates (2008 to early January 2009), BULL on 15, XBULL on 36, BASE on 2.
- **The dates overlap.** 105 weekly dates over two years are a few independent observations (one crash, one rebound), so no hit rate here is a
  statistic.
