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

## 2018-2021 (209 dates, 2018-01-05 to 2021-12-31; HINDSIGHT, computed 2026-11-30 after the build, the README section, the controls and the firewall were committed)

Every date has its 1-, 2- and 3-year horizons (benchmark SPY, total returns; "beat" = excess over SPY above 0; the 2-year call check is
`retro_tool outcome`'s: CHEAP should clear the hurdle and beat SPY, RICH should miss both).

| Class | Dates | 1y total / excess (median), beat | 2y total / excess (median), beat | 3y total / excess (median), beat | 2y call hit |
|---|---|---|---|---|---|
| CHEAP | 10 | +41.8% / +29.5pp, 10 of 10 | +37.5% / +28.4pp, 8 of 10 | +237.0% / +175.3pp, 8 of 10 | 9 of 10 |
| FAIR | 40 | +38.4% / +30.1pp, 34 of 40 | +86.2% / +70.2pp, 33 of 40 | -10.6% / -45.6pp, 17 of 40 | 0 of 40 |
| RICH | 159 | +23.6% / +6.1pp, 95 of 159 | -44.5% / -67.0pp, 68 of 159 | -56.6% / -92.2pp, 31 of 159 | 91 of 159 |

By year the RICH call is two different stories:
- **2018-2019 (RICH 63, FAIR 33, CHEAP 8): the call was early.** Every 2018 and 2019 date, of every class, beat SPY over two years
  (2-year excess medians +70pp to +100pp; the 2-year scenario landing XBULL on 96 of 104): the stock ran from about $75-120 to $250-300 into
  2020-2021 on the pandemic's digital payments volume, which no 2018-2019 filing could guide. Over three years the 2019 dates (horizons in
  2022) turn negative (-51pp FAIR, -60pp RICH), so RICH in 2019 was wrong at two years and right at three.
- **2020-2021 (RICH 96, FAIR 7, CHEAP 2): the call was right.** RICH from 2020-04-09 to 2021-11-19 at 53-93x the GAAP guide: 1-year medians
  +67% for the 2020 dates, then 2-year -51% (2020) and -75% (2021) and 3-year -61% and -75%; the 2-year call hit on 91 of 96 RICH dates,
  landing at BEAR on 83. The six FAIR dates of late 2021 (51-53x, Ratio B under 0.6, legacy BUY) fell 54-68% over one to three years: the
  window median of 46.6-46.8x, built from the stock's own rising history, made 52x look fair.
- **The ten CHEAP dates** (2018-02-09, 2018-03-23 to 2018-05-04, 2020-03-20, 2020-04-03) beat SPY at one year on all ten; the two 2020
  dates were bought near the March 2020 low and gave the gain back by their 2-year horizon.
- Legacy tiers: AVOID (119) is the tier that worked at two and three years (2-year excess median -74pp); BUY (16, mostly late 2021) did not
  (-61.5pp at two years).

Hypotheses (to test elsewhere, never to fold back here):
- A P/E window drawn only from a young stock's own listing years inherits that stock's re-rating: here the median rose from 34.5x to 46.8x,
  so "FAIR" in late 2021 sat at a multiple the window had only recently learned. A minimum window length (or a reference band beyond the
  stock's own years) may matter more for new listings than for the decade-long series.
- The RICH call measured at two years can be wrong for the reason the 2018-2019 dates were (a demand shock the filings could not guide)
  and still be right at three; horizon choice matters most for high-multiple growth stocks.
- Treating strategic investment gains as recurring, and the 2020 withdrawal as no guide, barely mattered (6 and 0 classes): the
  non-GAAP reading (126 classes) is the call that decides PYPL's classes, as in 2016-2017.
