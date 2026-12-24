# SBUX retrospective, 2008-2009: findings (HINDSIGHT)

Everything below is computed from `outcome.json` (market data after each date). These are hypotheses for the live model, never
inputs: no rule, parameter or encoding of the SBUX series (or any other ticker's) changes because of them (retro/README.md, "The one
rule", point 3). The outcomes were computed after every model was built, validated, committed and firewall-tested.

## The numbers

105 weekly dates, 2008-01-04 to 2009-12-31 (`retro/generators/sbux/findings_tables.py`). Medians per group; returns are total returns
(no dividend was paid in the range), "vs SPY" the excess over SPY's total return, "to avg m12-m24" the return to the average price of
months 12-24, "call hit 2y" the share whose 2-year outcome met the class's expectation (CHEAP: clear the 15%/yr hurdle or beat the
benchmark).

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 105 | +40.0 | +35.2 | +100.4 | +85.8 | +162.2 | +149.7 | +71.8 | -22.9 | 105/105 |
| 2008 H1 | 26 | -35.1 | +2.2 | +41.0 | +49.0 | +101.7 | +99.7 | +6.7 | -61.4 | 26/26 |
| 2008 H2 | 27 | +44.5 | +45.7 | +91.6 | +89.8 | +187.1 | +174.8 | +75.5 | -47.5 | 27/27 |
| 2009 H1 | 25 | +107.4 | +70.4 | +212.5 | +149.0 | +387.3 | +305.9 | +142.1 | -18.8 | 25/25 |
| 2009 H2 | 27 | +40.0 | +27.2 | +100.6 | +85.5 | +149.2 | +107.4 | +71.8 | -18.8 | 27/27 |
| all | 105 | +40.0 | +35.2 | +100.4 | +85.8 | +162.2 | +149.7 | +71.8 | -22.9 | 105/105 |

2-year scenario landing by class: CHEAP BASE 46, CHEAP BEAR 45, CHEAP BULL 14

## What the series suggests (hypotheses)

- **CHEAP paid on every date.** All 105 CHEAP and BUY dates met their 2-year expectation (median +100.4% total, +85.8 points against
  SPY; +162.2% over three years). The class rested on Starbucks' own 1998-2007 multiples (median 40-43x current-year EPS) against
  9.7-27.9x prices, and on the company figures excluding the store-closure and transformation charges for FY2008-FY2009. The sensitivity
  runs (no outcome read) showed that only GAAP throughout would have moved classes (37 dates of 2009 to RICH or FAIR), and those dates
  returned well above the hurdle: a hypothesis only, that a company figure excluding a listed restructuring program read the earning power
  better than GAAP here. Test it on other restructuring years of other tickers, never on SBUX's archive.
- **Entry timing still mattered within the class.** The first half of 2008 (BASE on the 17-18% revenue guide, the price already at 16-19x)
  fell a median 35.1% in a year and drew down 61% within two years before recovering; the first half of 2009 (the trough, BASE on -5% to
  -8% revenue) returned a median +212.5% over two years. The class was the same; the entry price relative to the cycle was not.
- **The decline signals did not mark the bottom.** Revenue, stores, EPS and margin sat at BEAR from the Q2 FY08 print to the Q2 FY09 print
  while the price fell further, then the EPS and margin comparisons flipped to BULL and XBULL against the charge-laden year-ago quarters.
  A signal set that compares against a restructuring year reads recovery early; whether it reads it usefully needs other tickers.
- **Scenario landing was split:** BEAR 45, BASE 46, BULL 14 of 105 at two years; the 2008 dates' 2-year EPS paths sat near BEAR (FY2009
  $0.80 against FY2007 $0.87), the 2009 dates' near BASE or BULL.

## Not concluded

Two years of one stock mostly test "buy lower" (retro/README.md, "Scoring a single stock"); a 105-of-105 hit rate in one recovery is not
evidence of a rule.

# SBUX retrospective, 2010-2013: findings (HINDSIGHT)

Computed from `outcome.json` after every 2010-2013 model was built, validated, committed and firewall-tested (retro/README.md, "SBUX
2010-2013"); the 2008-2009 findings above were not opened before then. Hypotheses only: no rule, parameter or encoding of SBUX (or any
other ticker) changes because of them.

## The numbers

209 weekly dates, 2010-01-08 to 2013-12-31 (`python3 retro/generators/sbux/findings_tables.py --from 2010-01-01 --to 2013-12-31`).
Medians per group; total returns include the dividends paid from April 2010.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 198 | +37.5 | +17.1 | +68.3 | +39.5 | +114.7 | +68.1 | +47.3 | -21.7 | 192/198 |
| FAIR | 11 | +1.2 | -17.1 | +54.1 | +33.0 | +45.2 | +13.0 | +23.7 | -16.2 | 0/11 |
| 2010 H1 | 25 | +44.0 | +25.4 | +115.6 | +91.4 | +147.0 | +99.6 | +70.7 | -18.8 | 25/25 |
| 2010 H2 | 27 | +49.6 | +41.1 | +91.6 | +62.1 | +185.9 | +129.1 | +85.5 | -30.0 | 27/27 |
| 2011 H1 | 25 | +50.5 | +45.0 | +72.3 | +49.9 | +117.9 | +59.9 | +50.8 | -30.0 | 25/25 |
| 2011 H2 | 27 | +24.4 | +5.1 | +88.8 | +46.3 | +98.1 | +25.3 | +50.1 | -30.0 | 27/27 |
| 2012 H1 | 26 | +15.8 | -2.5 | +43.9 | -0.5 | +88.1 | +26.4 | +38.5 | -30.0 | 20/26 |
| 2012 H2 | 27 | +51.4 | +30.2 | +59.6 | +10.2 | +137.0 | +88.8 | +48.5 | -16.2 | 27/27 |
| 2013 H1 | 25 | +25.4 | +2.9 | +66.0 | +30.2 | +107.4 | +70.3 | +35.2 | -16.2 | 25/25 |
| 2013 H2 | 27 | +5.0 | -12.9 | +57.4 | +34.2 | +48.9 | +19.6 | +25.4 | -16.2 | 16/27 |
| all | 209 | +35.7 | +13.4 | +66.9 | +37.1 | +113.4 | +59.4 | +46.3 | -18.8 | 192/209 |

2-year scenario landing by class: CHEAP BASE 179, CHEAP BEAR 12, CHEAP BULL 7, FAIR BASE 1, FAIR BULL 10.

## What the series suggests (hypotheses)

- **CHEAP kept paying, less than in 2008-2009.** 192 of 198 CHEAP dates met their 2-year expectation (median +68.3%, +39.5 points against
  SPY); the six misses are 2012-04-05 to 2012-05-11 (+14% to +31% over two years, 10-23 points behind SPY), bought at 30-32x FY12E, the
  top of the class's multiple range, just before the 2012 summer drawdown. The CHEAP call rested on the ten-year window still holding the
  growth decade (median 40x falling to 28x); the sensitivity run (no outcome read) showed a five-year window would have called 93 of these
  dates RICH and 21 FAIR, and those dates returned strongly. A hypothesis only: for a recovered compounder, the long window read its
  multiple better than the short one here.
- **FAIR missed by being too cautious.** All 11 FAIR dates (July-October 2013, 34-36x FY13E, the 64th-67th percentile of the window)
  returned +50% to +60% over two years and beat SPY by 27-37 points, landing at BULL; their one-year return was flat (+1.2% median), so the
  call looked right for a year. The engine's 2014 margin step (+150-200bp) was in the inputs; the price simply kept compounding.
- **The guided margin step mattered little to classes** (no step moves 1 class) but every BASE from 2011 on carried it; the 2-year paths
  landed at BASE on 179 of 198 CHEAP dates, so the guides plus the step read the near-term earnings path well.
- **Company figures excluding one-offs:** GAAP throughout would have moved 9 dates from CHEAP to FAIR (2012-04-05, 2012-04-13,
  2012-04-20 and six of July-September 2013); three of them are CHEAP misses of spring 2012, the six of 2013 then beat their hurdle as
  CHEAP did. Mixed on one stock: not evidence for either basis.

## Not concluded

Four years of one stock in a long bull market mostly test "buy lower" (retro/README.md, "Scoring a single stock"); 192 of 198 is not
evidence of a rule.

# SBUX retrospective, 2014-2017: findings (HINDSIGHT)

Everything below reads the `outcome.json` files of the 210 weekly dates of 2014-01-03 to 2017-12-29: labels, never inputs. Nothing here
changes a rule, a fact or a model; a change of rule would be a new method version and a full re-run (CLAUDE.md). The batch was built,
validated and firewalled before any of these outcomes was computed (retro/README.md, "SBUX 2014-2017").

## The numbers

Medians by class and half-year (`retro/generators/sbux/findings_tables.py --from 2014-01-01 --to 2017-12-31`; total returns include
dividends, "vs SPY" is the excess over SPY's total return; the call is the price-state call's own two-year check):

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 68 | +42.1 | +32.5 | +47.7 | +35.1 | +52.9 | +18.4 | +48.5 | -15.5 | 67/68 |
| FAIR | 22 | +6.2 | -1.8 | +20.2 | +0.4 | +27.5 | -6.6 | +6.8 | -18.5 | 21/22 |
| RICH | 120 | +1.1 | -15.4 | +8.5 | -25.2 | +37.5 | +3.1 | +2.8 | -21.3 | 71/120 |
| 2014 H1 | 26 | +33.5 | +19.4 | +60.8 | +48.1 | +63.9 | +31.0 | +53.2 | -14.8 | 26/26 |
| 2014 H2 | 27 | +50.1 | +48.4 | +46.8 | +34.0 | +49.6 | +16.6 | +49.2 | -16.5 | 27/27 |
| 2015 H1 | 26 | +24.2 | +25.7 | +25.2 | +7.6 | +26.3 | -9.4 | +18.1 | -18.5 | 26/26 |
| 2015 H2 | 27 | -4.0 | -14.8 | -1.8 | -33.1 | +2.3 | -43.4 | -1.9 | -18.5 | 26/27 |
| 2016 H1 | 25 | +2.2 | -18.5 | +4.0 | -33.6 | +30.9 | -17.6 | -0.1 | -18.4 | 25/25 |
| 2016 H2 | 27 | +2.9 | -16.2 | +9.2 | -29.9 | +64.4 | +18.7 | +0.9 | -24.8 | 26/27 |
| 2017 H1 | 26 | +0.0 | -18.0 | +31.1 | +6.7 | +34.9 | +6.2 | +3.0 | -24.8 | 3/26 |
| 2017 H2 | 26 | +5.8 | -10.7 | +60.0 | +37.6 | +66.9 | +26.6 | +37.8 | -21.3 | 0/26 |
| all | 210 | +6.2 | -9.1 | +27.8 | +7.0 | +48.2 | +11.1 | +8.1 | -18.5 | 159/210 |

Two-year scenario landing by class: CHEAP BASE 68, FAIR BASE 22, RICH BASE 82, RICH BULL 38.

## What the series suggests (hypotheses)

- **CHEAP (2014 to March 2015) was right, and by a wide margin:** +47.7% over two years, +35.1 points over SPY, 67 of 68 calls held.
  The CHEAP dates are those where BASE still carried the 16-18% revenue guides (the Starbucks Japan consolidation in them) and the
  margin steps, at 29-30x the current year's EPS.
- **RICH from mid-2015 to 2016 was right for two years and wrong at three:** the RICH dates of 2015 H2 to 2016 H2 trailed SPY by 30-34
  points over two years, then the three-year column turns (2016 H2 +18.7 points), as the stock's 2018-2019 rerating arrives inside a
  third year the method does not score.
- **RICH in 2017 failed:** 3 of 26 and 0 of 26 calls held, two-year excess +6.7 and +37.6 points. On those dates the ten-year window had
  lost the 2000s' 40x multiples, so 29-33x the current year's EPS sat at the window's 74th-88th percentile; and from the Q4 FY17 print the
  current-year EPS was FY17's GAAP $1.97 (no fiscal 2018 figure in a filing, BEAR at the 0% cap). The hindsight question, not concluded,
  is whether a window that has lost a growth decade reads a business at its own steady multiple as rich; the five-year window (72
  classes in the sensitivity) would have moved the opposite way for some of these dates.
- **The batch's own readings matter little next to the frozen parts:** non-GAAP EPS from fiscal 2015 moves 25 classes (2015-2016), the
  other readings 0-1; the signals at BEAR or XBULL (74 and 132) and the window (72) dominate, as in 2010-2013.

## Not concluded

- Whether the RICH calls of 2017 fail because of the window, the GAAP basis, the missing fiscal 2018 target or the market's 2018-2019
  rally: the outcomes cannot separate them, and none of them may be tuned on this evidence.
- 2017 H2's two-year window ends in late 2019; the three-year columns of 2017 reach into 2020's drawdown and are not read here.

# SBUX retrospective, 2018-2021: findings (HINDSIGHT)

Everything below reads the `outcome.json` files of the 209 weekly dates of 2018-01-05 to 2021-12-31: labels, never inputs. Nothing here
changes a rule, a fact or a model; a change of rule would be a new method version and a full re-run (CLAUDE.md). The batch was built,
validated and firewalled before any of these outcomes was computed (retro/README.md, "SBUX 2018-2021").

## The numbers

Medians by class and half-year (`retro/generators/sbux/findings_tables.py --from 2018-01-01 --to 2021-12-31`; total returns include
dividends, "vs SPY" is the excess over SPY's total return; the call is the price-state call's own two-year check):

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 74 | +31.4 | +20.1 | +27.9 | +16.4 | +90.2 | +39.4 | +44.1 | -43.2 | 45/74 |
| FAIR | 37 | -11.1 | -21.4 | -0.6 | -7.7 | -7.5 | -39.3 | -15.8 | -44.6 | 30/37 |
| RICH | 98 | +19.0 | +1.3 | +34.5 | -12.9 | +23.2 | -16.8 | +23.8 | -43.2 | 43/98 |
| 2018 H1 | 26 | +30.9 | +23.8 | +41.5 | +26.9 | +102.1 | +45.5 | +46.4 | -43.2 | 23/26 |
| 2018 H2 | 27 | +56.7 | +52.5 | +56.4 | +30.5 | +105.3 | +49.6 | +41.2 | -43.2 | 17/27 |
| 2019 H1 | 25 | +1.5 | +0.4 | +52.7 | +7.1 | +19.0 | -39.8 | +19.2 | -43.2 | 0/25 |
| 2019 H2 | 27 | +2.7 | -13.7 | +33.7 | -17.8 | +6.8 | -25.1 | +25.4 | -39.9 | 10/27 |
| 2020 H1 | 25 | +48.3 | +6.3 | +10.7 | -32.7 | +42.7 | -2.4 | +36.0 | -38.2 | 19/25 |
| 2020 H2 | 27 | +32.5 | +0.4 | +4.9 | -9.9 | +17.0 | -18.4 | +6.6 | -44.6 | 26/27 |
| 2021 H1 | 25 | -21.5 | -27.4 | -2.3 | -6.5 | -12.2 | -45.8 | -16.2 | -44.6 | 19/25 |
| 2021 H2 | 27 | -20.9 | -6.5 | -12.1 | -14.1 | -11.5 | -43.5 | -13.5 | -40.2 | 4/27 |
| all | 209 | +17.7 | +1.6 | +23.5 | -8.3 | +20.8 | -18.9 | +21.7 | -43.2 | 118/209 |

Two-year scenario landing by class: CHEAP BASE 32, CHEAP BEAR 42, FAIR BASE 4, FAIR BEAR 33, RICH BASE 14, RICH BULL 64, RICH XBULL 20

By run of consecutive classes (median two-year excess over SPY; calls held): RICH 2018-01-05 to 01-19 (3; +32.9; 0), CHEAP 2018-01-26
to 10-26 (40; +31.4; 40 of 40), RICH 2018-11-02 to 2020-02-21 (69; -11.9; 17), CHEAP 2020-03-06 to 04-24 (8; -42.2; 3), RICH
2020-04-30 to 10-23 (26; -14.9; 26 of 26), FAIR 2020-10-30 to 2021-05-07 (28; -6.7; 27), then CHEAP and FAIR alternating to 2021-12-31
(34 dates, -2.6 to -18.2; 5 calls held).

## What the series suggests (hypotheses)

- **CHEAP in 2018 was right:** all 40 calls held, +31.4 points over SPY over two years. Those dates rest on FY18E $3.34, the GAAP range
  with the East China gain, the batch's closest EPS call (14 classes at a derived $2.25, 12 of them these CHEAP dates turning RICH). The
  gain flattered the year's EPS, yet the stock still outran SPY: the hindsight question, not concluded, is whether the call was right
  for the wrong reason.
- **RICH from late 2018 to February 2020 was mixed:** -11.9 points over two years at the median, 17 of 69 calls held; 2019 H1's dates
  (0 of 25) had the 2019 rerating ahead of them, 2019 H2's had the 2020 drawdown inside their window.
- **The COVID dates split:** CHEAP in March-April 2020 (on FY20E $2.865, then FY19's $2.92 after the withdrawal) trailed SPY's rebound
  by 42 points over two years, while RICH on FY20E $0.53-0.575 (April-October 2020) held all 26 calls. A depressed-year EPS made the
  stock look rich exactly when it later lagged; whether that is the method or the period cannot be told from 34 dates.
- **2021 failed in both directions:** FAIR (on the guided GAAP margin level, the batch's largest own call at 52 classes) and the CHEAP
  dates after the Q3 FY21 print all trailed SPY over two years (-3 to -18 points). The margin level kept these dates off RICH; without
  it they would have been RICH, which the two-year outcomes would have favoured. That is a hindsight observation about one reading, not a
  reason to change it.
- **The frozen parts still dominate:** the signals at XBULL (86 classes) and BEAR (61) move more than any of the batch's readings; a
  five-year window moves 16.

## Not concluded

- Whether the 2018 CHEAP calls rest on the East China gain or on the 2018-2019 rerating: the outcomes cannot separate them.
- The 2020-2021 dates' two- and three-year windows include the pandemic rebound and the 2022 drawdown; one regime cannot support a rule.
- The three-year columns of 2021 reach into 2024 and are not read here.

# SBUX retrospective, 2022-2026: findings (HINDSIGHT)

Everything below reads the `outcome.json` files of the 256 weekly dates of 2022-01-07 to 2026-11-27: labels, never inputs. Nothing here
changes a rule, a fact or a model; a change of rule would be a new method version and a full re-run (CLAUDE.md). The batch was built,
validated and firewalled before any of these outcomes was computed (retro/README.md, "SBUX 2022-2026"). Outcomes run to the price data of
2026-12-03, so two-year results exist only to late 2024 and one-year results to late 2025.

## The numbers

Medians by class and half-year (`retro/generators/sbux/findings_tables.py --from 2022-01-01 --to 2026-12-31`; total returns include
dividends, "vs SPY" is the excess over SPY's total return; the call is the price-state call's own two-year check):

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 19 | +16.9 | +23.2 | +8.3 | -11.1 | +17.1 | -16.1 | +9.8 | -25.9 | 1/19 |
| FAIR | 34 | +17.5 | +4.0 | +8.0 | -27.0 | +23.5 | -33.6 | +15.6 | -32.3 | 9/32 |
| RICH | 203 | +3.2 | -21.6 | +2.5 | -43.7 | +6.8 | -73.9 | -0.6 | -32.3 | 98/101 |
| 2022 H1 | 25 | +22.6 | +23.2 | +7.9 | -12.9 | +19.5 | -18.8 | +18.8 | -28.0 | 1/25 |
| 2022 H2 | 27 | +10.0 | -3.2 | +7.0 | -44.8 | +4.7 | -76.2 | +2.8 | -36.7 | 22/27 |
| 2023 H1 | 26 | -13.8 | -40.0 | -3.9 | -46.0 | -0.1 | -75.5 | -12.7 | -36.7 | 26/26 |
| 2023 H2 | 26 | -0.7 | -29.6 | -5.7 | -57.5 | +11.6 | -63.8 | -5.0 | -32.4 | 22/26 |
| 2024 H1 | 26 | +10.8 | -0.6 | +14.7 | -20.0 | n/a | n/a | +0.1 | -32.3 | 16/26 |
| 2024 H2 | 26 | -8.5 | -24.0 | +13.1 | -19.8 | n/a | n/a | -0.1 | -32.3 | 21/22 |
| 2025 H1 | 26 | +6.3 | -15.8 | n/a | n/a | n/a | n/a | +9.7 | -20.1 | 0/0 |
| 2025 H2 | 26 | +20.8 | +2.0 | n/a | n/a | n/a | n/a | +19.6 | -16.4 | 0/0 |
| 2026 H1 | 26 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -16.4 | 0/0 |
| 2026 H2 | 22 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -7.3 | 0/0 |
| all | 256 | +8.5 | -11.6 | +5.1 | -37.5 | +9.1 | -64.9 | +1.9 | -32.3 | 108/152 |

Two-year scenario landing by class: CHEAP BASE 15, CHEAP BEAR 4, FAIR BASE 31, FAIR BEAR 1, RICH BASE 94, RICH BULL 7 (102 RICH, 2 FAIR
dates too recent).

By run of consecutive classes (median two-year excess over SPY; calls held): CHEAP and FAIR alternating 2022-01-07 to 07-29 (30 dates,
-9 to -45; 1 call held), RICH 2022-08-04 to 2023-12-01 (70; -49.8; 70 of 70), FAIR 2023-12-08 to 2024-01-26 (8; -52.0; 0), RICH, FAIR and
one CHEAP date alternating 2024-02-01 to 08-09 (28 dates, -26 to +8; 21 held), RICH 2024-08-16 to 2026-10-23 (115; -25.1 on the 16 with a
two-year result, all held; one-year -14.3 at the median of those with one), and the last four dates on FY2027E $3.20 with no outcome yet.

## What the series suggests (hypotheses)

- **RICH was right where it could be scored:** the 70 RICH dates of August 2022 to December 2023 trailed SPY by about 50 points over two
  years and every call held; the 16 scored RICH dates of late 2024 also held. Those dates rest on the last full year's EPS standing in
  for the fiscal 2023 and 2024 targets, which were given only on calls (unread), so the class came from the rollover rule rather than
  from a guide.
- **CHEAP and FAIR in 2022 beat SPY over one year (+20 to +39 points) and trailed it over two (-9 to -45):** the dates sat on FY21's
  $3.54 standing for fiscal 2022 after the guidance was suspended. Which horizon the method's call should be judged on decides whether
  these were right; not concluded.
- **The EPS-basis switch barely mattered:** GAAP throughout moves 13 of 256 classes (sensitivity, before outcomes), as most dates were
  RICH on either basis. The batch's outcomes cannot test the switch in a meaningful way.
- **GLP1 on the watch list (106 dates from 2024-11-21)** is text only by construction; the stock trailed SPY by 8 points over one year at
  the median of the 54 dates with a result, a number that says nothing about weight-loss drugs.
- **The frozen parts still dominate:** a five-year window (70 classes) and the signals at XBULL (50) and BEAR (37) move more than any of
  the batch's own readings.

## Not concluded

- Whether the RICH run of 2022-2023 reflects the method or the period: SBUX's two-year windows of 2022-2025 include its own derating
  and a strong SPY.
- The 2025-2026 dates (the Back to Starbucks turnaround, the fiscal 2026 non-GAAP guides and the China joint venture) have one-year
  results at most; their two-year checks are not available.
