# AXP retrospective findings (hindsight)

Patterns seen in `outcome.json` for the AXP weekly dates: 105 from 2008-01-04 to 2009-12-31, all American Express Company (NYSE: AXP).
They are **labels and hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker (CLAUDE.md,
"Tickers are separate"). The batch was scored only after its point-in-time build, validation outputs, README section and firewall
result were committed and pushed (7d9e0fbf3, 61d8ae2a0, df874c17f, 6eeb13885), on 2026-11-30. The one-line 2026 profile that
`retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today DURABLE, risk 2, "Closed-loop premium card network with fee
flywheel; credit cycle is the swing") was first seen there, after every model had been built, validated and committed. Every date has
its 6-month, 1-, 2- and 3-year horizons. Total returns include the dividends ($0.15, then $0.18 a quarter). The 15%/yr hurdle is +32.2%
over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). Tables:
`python3 retro/generators/axp/findings_tables.py`.

Every date is CHEAP, so the series tests one call against time, not the classes against each other.

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| 2008-01-04 to 2008-01-25 (FY06's $3.01, then the FY2007 range) | 4 | -8.1% | -14.2% to +0.5% | 0 | 4 | -37.6% | 4 |
| 2008-01-30 to 2008-07-18 (FY08E $3.56, the 4-6% guide) | 25 | -6.1% | -17.4% to +16.0% | 0 | 23 | -24.9% | 23 |
| 2008-07-23 to 2009-01-23 (the guide withdrawn, FY07's $3.39) | 27 | +70.3% | +6.0% to +196.5% | 17 | 27 | +63.7% | 27 |
| 2009-01-28 to 2009-12-31 (FY08's $2.42, then $2.48) | 49 | +81.9% | +13.7% to +340.2% | 40 | 49 | +59.4% | 49 |
| tier BUY | 90 | +47.5% | -17.4% to +340.2% | 52 | 88 | +40.5% | 88 |
| tier ACCUMULATE | 8 | +38.7% | -14.2% to +53.7% | 5 | 8 | +32.2% | 8 |
| tier WATCHLIST | 7 | +19.3% | +13.7% to +28.4% | 0 | 7 | +16.1% | 7 |
| all (class CHEAP) | 105 | +42.1% | -17.4% to +340.2% | 57 | 103 | +32.8% | 103 |

3y (105 dates): median +73.9%, beat SPY 102; 2-yr scenario landing: BEAR 56, BASE 49, BULL 0, XBULL 0

Hypotheses (hindsight; to be tested on other tickers and periods, never folded back):
- **The CHEAP call held on 103 of 105 dates against SPY, but the hurdle only from July 2008.** The 29 dates to 2008-07-18 (FY06's $3.01,
  the FY2007 range and the 4-6% FY2008 guide, at 12x-16x) returned -17% to +16% over two years and none cleared the hurdle; the two
  misses (2008-01-30, 2008-03-20) lagged SPY by under 1pp. A multiple of the last full year's or the guided EPS at the bottom of its own
  range did not anticipate a year in which EPS fell by a quarter and the price by 80% (maximum drawdown -78.9% median for 2008-01 to 09).
- **Once the 2008 guide was withdrawn the same reading paid**: 2008-07-23 on, a median of +70% to +82% over two years and 57 of 76 dates
  above the hurdle, the best from the March 2009 low (+340% from 2009-03-06). The scenario landed at BEAR on 56 dates (all of 2008's
  early dates included) and BASE on 49: the price paths ran through the BEAR case before recovering.
- **The legacy tier ranks the returns**: BUY +47.5% median, ACCUMULATE +38.7%, WATCHLIST +19.3% (the late-2009 dates, where BASE turned
  negative on the 2009 revenue declines and the window's 10th percentile fell); a tier that falls with BASE while the class stays CHEAP
  matched the smaller gains that followed.
- **The signals at their BEAR values** (22 classes to RICH, all from 2009-08-07) would have cost the late-2009 dates, which beat SPY
  (+31pp median for April-December 2009): a hypothesis that credit-cost and revenue signals at the trough read late for a card issuer.
