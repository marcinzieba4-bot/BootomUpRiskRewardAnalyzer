# PYPL retrospective: findings (HINDSIGHT)

**Everything here is hindsight**, computed by `retro_tool.py outcome` after the 2008-2017 batch's build, validation outputs, README
section and firewall result were committed and pushed (retro/README.md, "PYPL"). The outcomes are labels, never inputs: no pattern below
may feed `retro/facts/PYPL.json`, `retro/build_pypl.py`, the engine or a rule, and none was used to choose an encoding. They are
hypotheses to test on other tickers or periods.

## Totals (101 dates, 2016-01-29 to 2017-12-29; every date has its 2-year and 3-year horizons)

- **Class CHEAP 54, RICH 44, FAIR 3; legacy tier BUY 69, AVOID 24, ACCUMULATE 6, WATCHLIST 2.** Every date but one cleared the 15%/yr
  hurdle over two years (100 of 101) and all 101 beat SPY over two and three years: PYPL closed between $73.86 and $120.12 two years after these
  dates (the as-of closes were $34.30 to $78.57). In a series where everything worked, the test is the ordering, not the hit rate.
- **By the 2-year call check:** CHEAP held on all 54 (median +122.9%); FAIR (3) and RICH (44) held on none, as the stock kept rising
  (RICH median +87.0%, 43 of 44 still clearing the hurdle).
- **The ordering held loosely.** The 24 AVOID dates (2017-07-14 to 2017-12-29, at 43.8-58.2x the GAAP guide) returned a median +53.2%
  (range +29.5% to +110.1%), against +122.2% for BUY: the RICH/AVOID calls of late 2017 picked the dates with the lowest forward returns,
  but not losses.
- **Scenario landing at two years:** XBULL on all 101. The scenarios rest on a one- or two-year GAAP EPS history (the bounds rule: BEAR
  flat EPS, BULL and XBULL at BASE's rate), so they spread only by multiple; the landing count is a property of that short history, not
  a test of the cases.
- **Profile drift:** `retro_tool outcome` compares the models' DURABLE, risk 2 with today's profile (TURNAROUND, risk 3, a 2026
  judgement in `data/business_profiles.json`), which was never an input.

## 2016 (49 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2016-01-29 to 2016-12-30) | 42 | +117.8% | +87.4% to +149.1% | 42 | 42 | +93.7% | 42 |
| class FAIR, legacy tier BUY (2016-04-22 to 2016-11-18) | 3 | +112.2% | +95.3% to +116.5% | 3 | 3 | +103.2% | 0 |
| class RICH, legacy tier BUY (2016-10-28 to 2016-11-25) | 3 | +99.6% | +93.6% to +104.2% | 3 | 3 | +98.6% | 0 |
| class RICH, legacy tier ACCUMULATE (2016-10-21) | 1 | +92.0% | +92.0% | 1 | 1 | +82.8% | 0 |

3-year total returns +129.8% to +232.1%, all 49 above SPY; 1-year +8.7% to +95.2%; maximum drawdown within two years -15.4% to -18.9%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2017-01-27 to 2017-04-13) | 12 | +131.7% | +122.6% to +154.9% | 12 | 12 | +100.6% | 12 |
| class RICH, legacy tier BUY (2017-01-06 to 2017-05-26) | 9 | +123.6% | +108.1% to +145.1% | 9 | 9 | +85.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2017-06-02 to 2017-07-07) | 5 | +113.5% | +105.1% to +124.1% | 5 | 5 | +75.5% | 0 |
| class RICH, legacy tier WATCHLIST (2017-06-23 to 2017-08-11) | 2 | +97.2% | +80.6% to +113.9% | 2 | 2 | +70.1% | 0 |
| class RICH, legacy tier AVOID (2017-07-14 to 2017-12-29) | 24 | +53.2% | +29.5% to +110.1% | 23 | 24 | +49.0% | 0 |

3-year total returns +125.5% to +239.9%, all 52 above SPY; 1-year -0.8% to +112.2%; maximum drawdown within two years -18.9% to -20.3%.

## Hypotheses (to test elsewhere, never to fold back here)

- A P/E window of under three years after a listing makes the class a short-range percentile call: PYPL's RICH dates were the window's
  top decile while the business compounded, and the stock re-rated past every band the window held. Whether a listing's first years
  carry a usable multiple range needs other recent listings (CTVA, KMI, LYB, TRGP, FANG) on the same question.
- The GAAP EPS guide carried the series; a non-GAAP anchor (stock-based compensation out) would have shown 33 more CHEAP dates
  (sensitivity, README), which here would have looked better in hindsight. That is exactly the kind of outcome-driven reading the method
  forbids folding back.
- A signal that scores BEAR on every date (the transaction margin, compressed 300-450bp a quarter against thresholds from three falling
  years) carried no information about the outcome in this period.
