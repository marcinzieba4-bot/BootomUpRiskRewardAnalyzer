# TMO retrospective findings (hindsight)

Patterns seen in `outcome.json` for the TMO weekly dates: 105 from 2008-01-04 to 2009-12-31, all Thermo Fisher Scientific Inc. (NYSE:
TMO). They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (3aa9904b8, 46d01929a, 80542e522,
3f71aa825, 9748f0fc1), on 2026-12-01. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json`
(`profile_drift`: today DURABLE, risk 1, "Thermo Fisher: life-science tools leader") was first seen there, after every model had been
built, validated and committed. Every date has its 6-month, 1-, 2- and 3-year horizons. No dividend was paid in the range or the two years
after it. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark
(SPY), RICH should miss the hurdle and lag it, FAIR sits between.
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-02-01) | 5 | -10.0% | -15.1% to -8.2% | 0 | 5 | -19.9% | 0 |
| class FAIR, legacy tier BUY (2008-02-07 to 2008-09-26) | 29 | -13.8% | -29.3% to -4.0% | 0 | 13 | -19.0% | 25 |
| class RICH, legacy tier BUY (2008-05-02 to 2008-06-13) | 5 | -11.5% | -12.2% to -5.7% | 0 | 5 | -19.8% | 0 |
| class CHEAP, legacy tier BUY (2008-10-03 to 2008-12-26) | 13 | +44.3% | -5.4% to +74.1% | 9 | 8 | +38.2% | 9 |
| FY07E $0.82 (FY06's GAAP; adjusted-only guides) (2008-01-04 to 2008-02-01) | 5 | -10.0% | -15.1% to -8.2% | 0 | 5 | -19.9% | 0 |
| FY08E $1.76 (FY07's GAAP; adjusted-only guides) (2008-02-07 to 2008-12-26) | 47 | -9.4% | -29.3% to +74.1% | 9 | 26 | -18.0% | 34 |
| latest print Q3 2007 (2008-01-04 to 2008-02-01) | 5 | -10.0% | -15.1% to -8.2% | 0 | 5 | -19.9% | 0 |
| latest print Q4 2007 (2008-02-07 to 2008-04-18) | 11 | -10.7% | -17.4% to -4.0% | 0 | 8 | -21.9% | 11 |
| latest print Q1 2008 (2008-04-25 to 2008-07-18) | 13 | -11.5% | -16.2% to -4.1% | 0 | 10 | -18.5% | 8 |
| latest print Q2 2008 (2008-07-25 to 2008-10-17) | 13 | -19.8% | -29.3% to +15.7% | 0 | 0 | -17.2% | 6 |
| latest print Q3 2008 (2008-10-24 to 2008-12-26) | 10 | +55.6% | +26.7% to +74.1% | 9 | 8 | +45.4% | 9 |
3y (52 dates with one): 0 of 52 cleared, 18 beat SPY; range -18.2% to +51.6%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +46.3% | -9.3% to +79.8% | 31 | 19 | +27.6% | 33 |
| FY08E $1.76 (FY07's GAAP; adjusted-only guides) (2009-01-02 to 2009-01-30) | 5 | +58.7% | +45.6% to +66.8% | 5 | 3 | +41.0% | 5 |
| FY09E $2.27 (FY08's GAAP; adjusted-only guides) (2009-02-05 to 2009-07-02) | 22 | +57.6% | +43.8% to +79.8% | 22 | 11 | +40.8% | 22 |
| FY09E $2.24 (FY08's GAAP; adjusted-only guides) (2009-07-10 to 2009-12-31) | 26 | +12.4% | -9.3% to +68.8% | 4 | 5 | +22.2% | 6 |
| latest print Q3 2008 (2009-01-02 to 2009-01-30) | 5 | +58.7% | +45.6% to +66.8% | 5 | 3 | +41.0% | 5 |
| latest print Q4 2008 (2009-02-05 to 2009-04-17) | 11 | +53.2% | +43.8% to +66.9% | 11 | 0 | +40.8% | 11 |
| latest print Q1 2009 (2009-04-24 to 2009-07-17) | 13 | +64.5% | +49.2% to +79.8% | 13 | 13 | +37.9% | 13 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +17.1% | +7.1% to +46.3% | 2 | 3 | +22.5% | 4 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | -3.8% | -9.3% to +14.2% | 0 | 0 | +18.2% | 0 |
3y (53 dates with one): 9 of 53 cleared, 3 beat SPY; range +12.7% to +72.3%

## What the labels suggest (hypotheses only)

- **The calls held on 67 of 105 dates:** FAIR on 25 of 29, CHEAP on 42 of 66 (9 of 13 in 2008, 33 of 53 in 2009), RICH on none of 10.
  Every RICH date (the 5 of January 2008 on FY06's $0.82, 63-68x; the 5 of May-June 2008 at the 63rd-64th percentile) lost money over two
  years (-6% to -15%) but beat a falling SPY, so the call fails on the benchmark leg, not on the hurdle.
- **The GAAP anchor overstated the multiple, but not the direction in 2008:** the FAIR dates on FY07's $1.76 (26-35x GAAP, about 18-20x
  the company's adjusted $3.05-3.17 guides) returned -4% to -29% over two years, near SPY (13 of 29 beat it). The sensitivity that reads
  the adjusted midpoints would have made 39 of those dates CHEAP; the labels do not support that reading for February-September 2008.
- **The best entries were late October 2008 to mid-July 2009** (the Q3 2008 to Q1 2009 prints' dates, 2008-10-24 to 2009-07-17, 15-23x
  the last full year's GAAP EPS, under or near the EPP floor): +27% to +80% over two years, every date from the Q4 2008 print to the Q1
  2009 print clearing the hurdle.
- **The late-2009 CHEAP calls failed:** the Q2 and Q3 2009 prints' dates (2009-07-24 to 2009-12-31, 20-22x, BASE -15.5% to -16.5%/yr)
  returned -9% to +46% and lagged SPY on 21 of 24, as in the other industrial series of the period: the class stayed CHEAP after the
  recovery had been priced. Of the tested encodings, FY2001's exclusion (history from 2002) and the signals at BEAR are the ones whose
  moves reach the last date (README, "TMO"); which of these dates they move is not broken out here.
- **Scenario landing:** BASE 103, BULL 2 of 105: the two-year price landed in the band of BASE's negative growth (the merger dilution) at
  the window's median multiple, which held up better than the falling revenue guides of 2009 suggested.
- **The kind held:** DURABLE then (no 10-K of the period called the business cyclical), DURABLE in today's profile, at a lower risk (1).
  Label only.
- One stock and two years: "a GAAP anchor that carries heavy acquisition amortization makes a serial acquirer look expensive against its
  own history" is a hypothesis to test on other acquisitive companies over the same dates, not a rule.

## TMO 2010-2013 (209 dates, 2010-01-08 to 2013-12-31): hindsight, hypotheses only

Computed on 2026-12-01 after the build, the validation, the README section ("TMO 2010-2013") and the firewall were committed and pushed;
written in a new session that did not open the 2008-2009 outcomes or findings above. Every number here is a label: none may enter a
TMO model, a rule or another ticker's analysis. Tables by `retro/generators/tmo/findings_tables_1013.py`; total returns include
dividends; "vs SPY" is the excess over SPY's total return.

By class (all 209 dates):

| group | dates | 1y TR | 1y vs SPY | 2y TR | 2y vs SPY (median) | avg price m12-m24 | max drawdown | 2y TR > 0 |
|---|---|---|---|---|---|---|---|---|
| CHEAP | 77 | +25.3% | +8.3% | +66.8% | +29.4% (+21.5%) | +43.0% | -24.8% | 75 of 77 |
| FAIR | 81 | +27.6% | +12.6% | +62.2% | +28.9% (+28.8%) | +43.1% | -22.4% | 75 of 81 |
| RICH | 51 | +32.1% | +13.6% | +51.3% | +22.1% (+18.9%) | +42.0% | -16.6% | 51 of 51 |

By legacy tier:

| group | dates | 1y TR | 1y vs SPY | 2y TR | 2y vs SPY (median) | avg price m12-m24 | max drawdown | 2y TR > 0 |
|---|---|---|---|---|---|---|---|---|
| BUY | 66 | +18.0% | +2.6% | +39.2% | +7.7% (-6.2%) | +23.7% | -29.9% | 58 of 66 |
| ACCUMULATE | 34 | +17.4% | +3.1% | +70.6% | +34.4% (+25.2%) | +42.7% | -23.5% | 34 of 34 |
| WATCHLIST | 58 | +33.7% | +18.5% | +82.3% | +45.5% (+40.9%) | +56.4% | -18.5% | 58 of 58 |
| AVOID | 51 | +40.8% | +19.8% | +59.7% | +27.7% (+20.9%) | +52.1% | -14.1% | 51 of 51 |

By year and class:

| group | dates | 1y TR | 1y vs SPY | 2y TR | 2y vs SPY (median) | avg price m12-m24 | max drawdown | 2y TR > 0 |
|---|---|---|---|---|---|---|---|---|
| 2010 CHEAP | 27 | +17.7% | +2.0% | +17.2% | -11.8% (-9.6%) | +12.9% | -33.6% | 25 of 27 |
| 2010 FAIR | 24 | +5.1% | -6.8% | +9.4% | -12.9% (-14.9%) | +3.7% | -33.6% | 18 of 24 |
| 2010 RICH | 1 | -18.8% | -20.6% | +14.6% | -1.3% (-1.3%) | +1.5% | -33.6% | 1 of 1 |
| 2011 CHEAP | 34 | +15.1% | -0.2% | +76.5% | +37.4% (+28.2%) | +41.7% | -23.9% | 34 of 34 |
| 2011 FAIR | 13 | -15.8% | -19.9% | +36.7% | +8.9% (+7.5%) | +5.5% | -33.1% | 13 of 13 |
| 2011 RICH | 5 | -14.6% | -18.2% | +28.9% | +4.5% (+3.1%) | +4.1% | -33.4% | 5 of 5 |
| 2012 CHEAP | 16 | +59.9% | +37.2% | +130.0% | +81.8% (+84.6%) | +96.5% | -11.8% | 16 of 16 |
| 2012 FAIR | 30 | +50.6% | +31.4% | +111.4% | +69.6% (+72.8%) | +83.6% | -13.0% | 30 of 30 |
| 2012 RICH | 6 | +65.0% | +35.0% | +102.6% | +52.1% (+51.8%) | +86.9% | -13.4% | 6 of 6 |
| 2013 FAIR | 14 | +56.8% | +35.6% | +70.8% | +32.0% (+31.4%) | +58.9% | -13.4% | 14 of 14 |
| 2013 RICH | 39 | +34.3% | +15.3% | +47.2% | +20.4% (+18.9%) | +41.0% | -14.5% | 39 of 39 |

By class and robustness (robust: all eight variants give the same class):

| group | dates | 1y TR | 1y vs SPY | 2y TR | 2y vs SPY (median) | avg price m12-m24 | max drawdown | 2y TR > 0 |
|---|---|---|---|---|---|---|---|---|
| CHEAP robust | 17 | +26.8% | +12.3% | +60.0% | +22.8% (-4.6%) | +41.2% | -27.5% | 16 of 17 |
| CHEAP not robust | 60 | +24.9% | +7.2% | +68.8% | +31.3% (+25.2%) | +43.5% | -24.0% | 59 of 60 |
| FAIR robust | 18 | +7.6% | -5.1% | +10.5% | -13.0% (-10.9%) | +4.5% | -33.6% | 13 of 18 |
| FAIR not robust | 63 | +33.2% | +17.6% | +77.0% | +40.9% (+40.3%) | +54.2% | -19.2% | 62 of 63 |
| RICH robust | 24 | +28.0% | +10.9% | +39.0% | +16.8% (+15.3%) | +34.1% | -15.1% | 24 of 24 |
| RICH not robust | 27 | +35.7% | +16.1% | +62.3% | +26.8% (+21.3%) | +48.9% | -17.9% | 27 of 27 |

SPY-relative 2y excess by class, share of dates beating SPY:
- CHEAP: 50 of 77
- FAIR: 60 of 81
- RICH: 49 of 51

What the tables suggest (hypotheses, never inputs):
- **The classes did not separate on 2010-2013.** Every class rose: 2-year total returns averaged +66.8% (CHEAP), +62.2% (FAIR) and +51.3%
  (RICH), each beating SPY on average (+29.4, +28.9, +22.1 points); the order of the 2-year returns matches the classes, weakly, while
  the 1-year order is reversed. RICH dates beat SPY over two years on 49 of 51 dates: the stock's re-rating from 2012 lifted every class.
- **The year mattered more than the class.** The 2010 dates (on FY08's and FY09's GAAP EPS) lagged SPY by 12-13 points over two years
  whatever their class; the 34 CHEAP dates of 2011 beat it by 37 points on average and the 52 dates of 2012 by 52-82 points
  by class.
- **The GAAP anchor and the 2013 RICH calls.** The 35 RICH dates of 2013 rest on FY12's GAAP $3.43 against a price rising from $84 to
  $111 (the adjusted EPS guides' midpoints would have made all of them CHEAP: the sensitivity table in the README); they still returned
  +47% on average over two years. A hypothesis to test across tickers, never a rule to fold back: for a serial acquirer whose GAAP EPS
  carries growing acquisition amortization, the GAAP anchor may read RICH while the business compounds.
- **The legacy tiers inverted:** BUY dates returned +39.2% over two years (+7.7 points over SPY, median -6.2), AVOID dates +59.7% (+27.7);
  BUY sits mostly on 2010, AVOID on 2013.
- **Robust calls were not better:** the 18 FAIR dates on which all eight robustness variants agree (2010) lagged SPY by 13 points over two
  years; the robust CHEAP and RICH dates did no better than the rest of their class.

## TMO 2014-2017 (hindsight: labels, never inputs)

Written after the 209 outcomes were computed, without reading the 2008-2013 sections above. Every finding here is a hypothesis from
hindsight and must not feed a rule, a parameter or a later batch's encoding (retro/README.md, "TMO 2014-2017"; CLAUDE.md).
Tables from `retro/generators/tmo/findings_tables_1417.py`:

By class (all 209 dates):

| group | dates | 1y TR | 1y vs SPY | 2y TR | 2y vs SPY (median) | avg price m12-m24 | max drawdown | 2y TR > 0 |
|---|---|---|---|---|---|---|---|---|
| CHEAP | 1 | +23.4% | -1.0% | +70.1% | +24.7% (+24.7%) | +45.7% | -12.5% | 1 of 1 |
| FAIR | 15 | +17.2% | +2.2% | +51.8% | +15.7% (+15.6%) | +31.8% | -13.7% | 15 of 15 |
| RICH | 193 | +17.4% | +6.2% | +41.9% | +19.3% (+15.5%) | +28.1% | -15.4% | 193 of 193 |

By legacy tier:

| group | dates | 1y TR | 1y vs SPY | 2y TR | 2y vs SPY (median) | avg price m12-m24 | max drawdown | 2y TR > 0 |
|---|---|---|---|---|---|---|---|---|
| BUY | 1 | +23.4% | -1.0% | +70.1% | +24.7% (+24.7%) | +45.7% | -12.5% | 1 of 1 |
| ACCUMULATE | 4 | +19.5% | -4.4% | +64.2% | +15.8% (+15.6%) | +39.1% | -12.5% | 4 of 4 |
| WATCHLIST | 42 | +23.9% | +5.0% | +54.2% | +23.0% (+19.6%) | +39.4% | -13.0% | 42 of 42 |
| AVOID | 162 | +15.6% | +6.4% | +39.1% | +18.1% (+14.9%) | +25.3% | -15.9% | 162 of 162 |

By year and class:

| group | dates | 1y TR | 1y vs SPY | 2y TR | 2y vs SPY (median) | avg price m12-m24 | max drawdown | 2y TR > 0 |
|---|---|---|---|---|---|---|---|---|
| 2014 RICH | 52 | +9.4% | +0.4% | +22.7% | +10.0% (+13.1%) | +14.5% | -16.0% | 52 of 52 |
| 2015 FAIR | 7 | +18.2% | +10.6% | +45.3% | +17.2% (+20.7%) | +27.5% | -15.1% | 7 of 7 |
| 2015 RICH | 46 | +11.0% | +7.8% | +31.5% | +9.0% (+8.5%) | +18.9% | -15.5% | 46 of 46 |
| 2016 CHEAP | 1 | +23.4% | -1.0% | +70.1% | +24.7% (+24.7%) | +45.7% | -12.5% | 1 of 1 |
| 2016 FAIR | 8 | +16.4% | -5.1% | +57.5% | +14.4% (+15.2%) | +35.6% | -12.5% | 8 of 8 |
| 2016 RICH | 43 | +20.0% | +1.4% | +52.1% | +18.0% (+15.3%) | +36.8% | -12.3% | 43 of 43 |
| 2017 RICH | 52 | +28.6% | +14.4% | +62.0% | +38.8% (+37.2%) | +42.8% | -17.3% | 52 of 52 |

By class and robustness (robust: all eight variants give the same class):

| group | dates | 1y TR | 1y vs SPY | 2y TR | 2y vs SPY (median) | avg price m12-m24 | max drawdown | 2y TR > 0 |
|---|---|---|---|---|---|---|---|---|
| CHEAP not robust | 1 | +23.4% | -1.0% | +70.1% | +24.7% (+24.7%) | +45.7% | -12.5% | 1 of 1 |
| FAIR robust | 5 | +17.8% | -4.7% | +60.9% | +16.0% (+15.6%) | +38.1% | -12.5% | 5 of 5 |
| FAIR not robust | 10 | +16.9% | +5.7% | +47.2% | +15.6% (+16.9%) | +28.7% | -14.3% | 10 of 10 |
| RICH robust | 125 | +21.5% | +8.6% | +49.2% | +24.4% (+25.6%) | +34.0% | -15.3% | 125 of 125 |
| RICH not robust | 68 | +9.6% | +1.7% | +28.5% | +10.1% (+11.8%) | +17.4% | -15.6% | 68 of 68 |

SPY-relative 2y excess by class, share of dates beating SPY:
- CHEAP: 1 of 1
- FAIR: 14 of 15
- RICH: 179 of 193

What the labels say (hypotheses):
- **The RICH calls did not pay as a warning.** RICH and AVOID on 193 of 209 dates, yet every one of the 209 dates had a positive two-year
  total return and RICH beat SPY over two years on 179 of 193 (mean +19.3 points). The worst RICH cohort (2014, on FY13's $3.50 at
  32-37x) still returned +22.7% in two years; the most expensive (2017, 30-39x FY16's $5.10, the 88th-100th percentile) returned +62.0%.
- **The anchor is the likeliest cause.** Every date rests on the last full year's GAAP EPS, which carries the recurring amortization of
  the Life Technologies, Affymetrix, FEI and Patheon intangibles; the company's adjusted EPS guides ($6.70-9.38) were 1.4-1.9x the GAAP
  anchor. The sensitivity run (no outcome consulted) showed the adjusted midpoints would have moved 163 of these dates from RICH to
  CHEAP. In hindsight that is the call to examine first, across tickers whose acquisitions put large recurring amortization into GAAP
  EPS, not by retuning TMO.
- **The ten-year window held the market's lower multiples of 2004-2013,** a median of 23-25x, while the price re-rated; the five-year
  window moved only 21 classes, so the window length is not the main driver.
- **The few FAIR and CHEAP dates did no better than RICH** over two years (FAIR +51.8%, CHEAP +70.1% on one date, RICH +41.9%;
  against SPY +15.7 and +24.7 points against +19.3): too few dates, all in the 2015-2016 dips, to read as a signal.
- The robust RICH dates (all eight variants RICH, 125) did better than the non-robust ones (68): +24.4 points against +10.1 versus SPY.
  So robustness did not mark the warnings that held.

## TMO 2018-2021 (hindsight: labels, never inputs)

Written after the 209 outcomes of 2018-01-05 to 2021-12-31 were computed (serially, after one price-cache refresh, every cached price
file checked to parse), without reading this file's 2008-2017 sections. These are hypotheses about the method, never inputs: no rule,
parameter or fact of any TMO date changes because of them, and changing a rule would mean a new method version and a full re-run.
The tables come from `retro/generators/tmo/findings_tables_1821.py` (2y vs SPY: total return less SPY's over the same two years).


By class (all 209 dates):

| group | dates | 1y TR | 1y vs SPY | 2y TR | 2y vs SPY (median) | avg price m12-m24 | max drawdown | 2y TR > 0 |
|---|---|---|---|---|---|---|---|---|
| CHEAP | 25 | +16.9% | +13.6% | +15.1% | +10.4% (+12.3%) | +15.2% | -27.4% | 24 of 25 |
| FAIR | 8 | +29.1% | +7.9% | +42.1% | +6.6% (-1.1%) | +37.2% | -25.2% | 6 of 8 |
| RICH | 176 | +28.8% | +14.2% | +59.5% | +29.9% (+33.5%) | +44.2% | -25.1% | 157 of 176 |

By legacy tier:

| group | dates | 1y TR | 1y vs SPY | 2y TR | 2y vs SPY (median) | avg price m12-m24 | max drawdown | 2y TR > 0 |
|---|---|---|---|---|---|---|---|---|
| BUY | 25 | +16.9% | +13.6% | +15.1% | +10.4% (+12.3%) | +15.2% | -27.4% | 24 of 25 |
| WATCHLIST | 9 | +32.0% | +9.8% | +47.2% | +9.9% (-0.8%) | +42.8% | -24.8% | 7 of 9 |
| AVOID | 175 | +28.6% | +14.1% | +59.4% | +29.9% (+33.4%) | +44.0% | -25.2% | 156 of 175 |

By year and class:

| group | dates | 1y TR | 1y vs SPY | 2y TR | 2y vs SPY (median) | avg price m12-m24 | max drawdown | 2y TR > 0 |
|---|---|---|---|---|---|---|---|---|
| 2018 RICH | 52 | +26.4% | +18.0% | +71.9% | +50.7% (+51.5%) | +44.2% | -23.3% | 52 of 52 |
| 2019 RICH | 52 | +36.7% | +24.6% | +90.6% | +40.6% (+41.5%) | +63.5% | -24.9% | 52 of 52 |
| 2020 FAIR | 3 | +63.4% | -1.5% | +111.0% | +21.2% (+23.5%) | +98.8% | -21.5% | 3 of 3 |
| 2020 RICH | 50 | +39.2% | +5.7% | +46.4% | +17.1% (+15.7%) | +47.7% | -24.7% | 49 of 50 |
| 2021 CHEAP | 25 | +16.9% | +13.6% | +15.1% | +10.4% (+12.3%) | +15.2% | -27.4% | 24 of 25 |
| 2021 FAIR | 5 | +8.5% | +13.5% | +0.8% | -2.2% (-1.4%) | +0.2% | -27.4% | 3 of 5 |
| 2021 RICH | 22 | -8.0% | -0.2% | -13.4% | -15.2% (-18.2%) | -8.8% | -31.1% | 4 of 22 |

By class and robustness (robust: all eight variants give the same class):

| group | dates | 1y TR | 1y vs SPY | 2y TR | 2y vs SPY (median) | avg price m12-m24 | max drawdown | 2y TR > 0 |
|---|---|---|---|---|---|---|---|---|
| CHEAP robust | 25 | +16.9% | +13.6% | +15.1% | +10.4% (+12.3%) | +15.2% | -27.4% | 24 of 25 |
| FAIR not robust | 8 | +29.1% | +7.9% | +42.1% | +6.6% (-1.1%) | +37.2% | -25.2% | 6 of 8 |
| RICH robust | 162 | +31.5% | +15.1% | +65.0% | +33.6% (+34.5%) | +47.8% | -24.7% | 155 of 162 |
| RICH not robust | 14 | -2.6% | +3.3% | -4.0% | -12.0% (-16.4%) | +2.9% | -30.0% | 2 of 14 |

SPY-relative 2y excess by class, share of dates beating SPY:
- CHEAP: 22 of 25
- FAIR: 3 of 8
- RICH: 153 of 176

What the labels say (hindsight):
- **RICH was wrong-signed on 2018-2020 and right on late 2021.** The 154 RICH dates of 2018-2020 earned +46% to +91% over two years on
  average and beat SPY on 150 of 154 (the 2018-2019 dates +45.7% against SPY on average); the 22 RICH dates of August-December 2021 lost
  13.4% over two years (-15.2% against SPY, 4 of 22 positive). The anchor is the last full year's GAAP EPS, which trailed the company's
  adjusted guides by 1.4-2.1x; on the adjusted midpoints (the batch's largest call) 116 dates move, 109 of them RICH to CHEAP, and those
  116 beat SPY by +32.2% on average over two years (92 of 116). As in the 2014-2017 findings' brief, the GAAP anchor against a
  non-GAAP guide is the call the labels point to first, now over four more years; it is not adopted (the AVGO, PFE and V rule stands
  for every ticker, and changing it would be a new method version).
- **The 25 CHEAP dates of February-July 2021 were right on average** (+15.1% over two years, +10.4% against SPY, 22 of 25 beating it),
  but they rest on two calls made knowing 2021-2023: FY2020's GAAP EPS with the COVID-19 response revenue in (excluded, all 25 go RICH)
  and BASE at the latest quarter's 51-53% organic growth in the weeks before the first filed 2021 guide (at 0%, all 25 go FAIR). The
  move from CHEAP to RICH within 2021 came with the filed FY2021 guides (+11% then +15%), not with a change in the price's position in
  its window (60th-95th percentile throughout).
- **The FAIR dates** (March-April 2020's fall; August 2021) split: the three of 2020 beat SPY by +21%, the five of 2021 lagged it by 2%.
- **Robustness:** the 162 robust RICH dates beat SPY by +33.6% on average; the 14 RICH dates where a variant disagrees lagged it by 12.0%
  (12 of them September-December 2021, two in February-March 2020).

## TMO 2022-2026 (hindsight: hypotheses, never inputs)

Written in the session that built the 256 dates of 2022-01-07 to 2026-11-27 (retro/README.md, "TMO 2022-2026"), after the build,
validation, controls and firewall were committed, and without reading this file's 2008-2021 sections. Outcomes were computed on
2026-12-01, serially after one price-cache refresh, every cached price file checked to parse. **The horizons are short at the end:** the
2-year horizon exists for the 152 dates to late 2024, the 1-year for 204, the 6-month for 230; the 2025 and 2026 rows are partial and say
little. Tables: `python3 retro/generators/tmo/findings_tables_2226.py`.

256 dates with an outcome; 0 without (): no close after AS_OF yet
horizons reached: 6m 230, 1y 204, 2y 152

By class (all dates with an outcome):

| group | dates | 6m vs SPY | 1y TR (n) | 1y vs SPY | 2y TR (n) | 2y vs SPY (median) | avg price m12-m24 | max drawdown | 2y call hit |
|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 84 | +9.9% | +11.0% (61) | -12.1% | +11.1% (36) | -41.2% (-39.9%) | +19.8% | -26.3% | 0 of 36 |
| FAIR | 30 | -10.6% | +0.1% (23) | -18.3% | +6.5% (14) | -37.5% (-34.0%) | +2.1% | -27.6% | 0 of 14 |
| RICH | 142 | -13.4% | -2.6% (120) | -17.5% | -5.8% (102) | -42.9% (-48.2%) | -3.1% | -31.0% | 98 of 102 |

By legacy tier:

| group | dates | 6m vs SPY | 1y TR (n) | 1y vs SPY | 2y TR (n) | 2y vs SPY (median) | avg price m12-m24 | max drawdown | 2y call hit |
|---|---|---|---|---|---|---|---|---|---|
| BUY | 118 | +4.5% | +6.2% (100) | -13.0% | +3.1% (78) | -41.8% (-39.9%) | +9.8% | -28.7% | 31 of 78 |
| ACCUMULATE | 35 | -10.8% | +5.7% (29) | -16.5% | -9.1% (22) | -50.8% (-54.9%) | +3.4% | -29.1% | 19 of 22 |
| WATCHLIST | 27 | -18.6% | +8.0% (20) | -9.4% | +8.8% (7) | -26.3% (-45.4%) | +9.4% | -27.5% | 4 of 7 |
| AVOID | 76 | -15.6% | -10.7% (55) | -23.4% | -4.6% (45) | -40.3% (-43.8%) | -6.8% | -30.0% | 44 of 45 |

By year and class:

| group | dates | 6m vs SPY | 1y TR (n) | 1y vs SPY | 2y TR (n) | 2y vs SPY (median) | avg price m12-m24 | max drawdown | 2y call hit |
|---|---|---|---|---|---|---|---|---|---|
| 2022 CHEAP | 22 | -1.7% | -4.1% (22) | -18.8% | +9.0% (22) | -40.5% (-41.3%) | +3.5% | -28.7% | 0 of 22 |
| 2022 FAIR | 7 | -2.3% | -5.3% (7) | -17.2% | +3.0% (7) | -36.7% (-32.0%) | -3.9% | -28.7% | 0 of 7 |
| 2022 RICH | 23 | +2.1% | -3.3% (23) | -2.1% | -1.6% (23) | -26.6% (-19.9%) | -6.2% | -29.2% | 23 of 23 |
| 2023 CHEAP | 14 | -0.3% | +15.9% (14) | -18.0% | +14.2% (14) | -42.2% (-36.3%) | +2.8% | -36.9% | 0 of 14 |
| 2023 FAIR | 3 | -7.3% | +5.8% (3) | -21.1% | +4.3% (3) | -44.8% (-38.2%) | -5.2% | -37.5% | 0 of 3 |
| 2023 RICH | 35 | -14.5% | +5.1% (35) | -20.9% | -13.6% (35) | -58.1% (-58.0%) | -0.9% | -33.1% | 35 of 35 |
| 2024 FAIR | 4 | -13.4% | +1.8% (4) | -23.9% | +14.3% (4) | -33.3% (-34.0%) | -8.0% | -37.5% | 0 of 4 |
| 2024 RICH | 48 | -15.1% | -13.0% (48) | -27.7% | -1.8% (44) | -39.2% (-43.8%) | -7.7% | -37.0% | 40 of 44 |
| 2025 CHEAP | 25 | +15.2% | +21.5% (25) | -2.8% | - (0) | - (-) | +43.7% | -31.5% | 0 of 0 |
| 2025 FAIR | 9 | -17.8% | +1.5% (9) | -15.7% | - (0) | - (-) | +13.7% | -31.5% | 0 of 0 |
| 2025 RICH | 18 | -24.8% | +14.5% (14) | +0.4% | - (0) | - (-) | +12.4% | -32.6% | 0 of 0 |
| 2026 CHEAP | 23 | +26.8% | - (0) | - | - (0) | - (-) | - | -11.8% | 0 of 0 |
| 2026 FAIR | 7 | -6.3% | - (0) | - | - (0) | - (-) | - | -11.5% | 0 of 0 |
| 2026 RICH | 18 | -20.6% | - (0) | - | - (0) | - (-) | - | -11.7% | 0 of 0 |

By class and robustness (robust: all eight variants give the same class):

| group | dates | 6m vs SPY | 1y TR (n) | 1y vs SPY | 2y TR (n) | 2y vs SPY (median) | avg price m12-m24 | max drawdown | 2y call hit |
|---|---|---|---|---|---|---|---|---|---|
| CHEAP robust | 47 | +15.6% | +11.6% (35) | -15.0% | +18.5% (19) | -38.3% (-38.8%) | +24.4% | -26.8% | 0 of 19 |
| CHEAP not robust | 37 | +2.4% | +10.2% (26) | -8.1% | +2.7% (17) | -44.5% (-47.7%) | +13.7% | -25.6% | 0 of 17 |
| FAIR robust | 6 | -12.2% | +1.0% (6) | -24.9% | +12.9% (6) | -34.7% (-34.8%) | -7.4% | -37.5% | 0 of 6 |
| FAIR not robust | 24 | -10.1% | -0.3% (17) | -15.9% | +1.7% (8) | -39.5% (-32.9%) | +5.5% | -25.1% | 0 of 8 |
| RICH robust | 86 | -13.8% | -6.9% (73) | -21.4% | -7.2% (65) | -43.7% (-45.3%) | -5.7% | -32.5% | 63 of 65 |
| RICH not robust | 56 | -12.7% | +4.0% (47) | -11.5% | -3.3% (37) | -41.4% (-53.7%) | +1.0% | -28.6% | 35 of 37 |

SPY-relative excess by class, share of dates beating SPY (dates with the horizon):
- CHEAP 1y: 11 of 61
- CHEAP 2y: 0 of 36
- FAIR 1y: 2 of 23
- FAIR 2y: 0 of 14
- RICH 1y: 25 of 120
- RICH 2y: 4 of 102

What the labels suggest (hypotheses to test on other tickers and periods, not rules to fold back):

- **TMO lagged SPY over two years on almost every date of 2022-2024** (2y excess -26% to -58% by group; 4 of 152 dates beat it). In
  that stretch any class that is not RICH is "wrong" by the 2-year check: RICH hits 98 of 102, CHEAP 0 of 36, FAIR 0 of 14. The
  classes ranked the dates only weakly: CHEAP dates still had the best absolute 2-year return (+11.1% against RICH -5.8%) and the best
  average price in months 12-24 (+19.8% against -3.1%).
- **The 2022 CHEAP calls rested on FY2021's GAAP EPS of $19.46, with $9.23 billion of COVID-19 response revenue in it** (the build kept
  it as operating results). The earnings fell to $17.63 and $15.45 in the next two years, so the 2022 multiples that looked at or below
  the window's median were on a peak. The excluded-COVID-years variant (FY2020 and FY2021 as gaps) moved 23 CHEAP dates to RICH (from
  2022-04-29; not all of them in 2022): on those dates the label sides with the variant the build did not take. Hypothesis: a year inflated by a demand shock the company itself sizes (the
  release's own "COVID-19 response revenue") deserves the one-off test even when no filing lists it as one; testing it needs a rule
  written before outcomes, on other tickers' shock years.
- **The adjusted-EPS anchor would have made it worse:** that variant turned 96 RICH dates of 2022-2024 CHEAP, and the RICH dates of 2022-2024
  lagged SPY by 27-58% on average over two years (by year). GAAP as the anchor is again the call the labels side with in this period.
- **2025-2026 (partial):** the CHEAP dates of 2025 returned +21.5% over one year (still -2.8% against SPY) with the average price in months
  12-24 +43.7% so far, and the CHEAP dates of 2026 lead SPY by +26.8% over six months, while the RICH dates of 2025-2026 trail it by 21-25%
  over six months. Too few horizons to score.
- **Robustness:** the robust RICH dates (all eight variants agree) hit 63 of 65; the robust CHEAP dates still missed (0 of 19), so
  agreement across the method's own variants did not protect against the earnings peak.
