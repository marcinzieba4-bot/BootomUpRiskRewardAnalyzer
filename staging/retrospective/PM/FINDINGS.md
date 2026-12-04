# PM retrospective, 2008-2009: findings (HINDSIGHT)

Everything below is computed from `outcome.json` (market data after each date). These are hypotheses for the live model, never
inputs: no rule, parameter or encoding of the PM series (or any other ticker's) changes because of them (retro/README.md, "The one
rule", point 3). The outcomes were computed after every model was built, validated, committed and firewall-tested.

## The numbers

92 weekly dates, 2008-04-04 to 2009-12-31 (the 13 dates before the 2008-03-31 listing are refused: `GATE.md`). Medians per group;
returns are total returns with dividends, "vs SPY" the excess over SPY's total return, "to avg m12-m24" the return to the average price
of months 12-24, "call hit 2y" the share whose 2-year outcome met the class's expectation (CHEAP: clear the 15%/yr hurdle or beat the
benchmark; RICH: fall short of it). `python3 retro/generators/pm/findings_tables.py` prints the table.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 41 | +22.7 | +0.6 | +50.3 | +12.5 | +99.3 | +49.0 | +23.4 | -27.3 | 41/41 |
| RICH | 51 | +14.5 | +9.4 | +53.5 | +25.4 | +97.7 | +58.3 | +31.5 | -18.5 | 0/51 |
| 2008 H1 | 13 | -15.2 | +16.0 | +0.1 | +13.4 | +46.4 | +45.6 | -7.0 | -42.2 | 8/13 |
| 2008 H2 | 26 | -0.2 | +6.5 | +20.1 | +14.8 | +50.1 | +41.6 | -1.2 | -35.7 | 15/26 |
| 2009 H1 | 26 | +28.6 | -7.2 | +76.0 | +17.4 | +130.3 | +65.7 | +41.5 | -18.5 | 18/26 |
| 2009 H2 | 27 | +20.2 | +11.3 | +57.7 | +34.3 | +103.2 | +60.0 | +32.8 | -18.5 | 0/27 |
| all | 92 | +18.8 | +6.9 | +53.5 | +18.2 | +99.0 | +54.8 | +30.9 | -18.5 | 41/92 |

2-year scenario landing by class: CHEAP BASE 18, CHEAP BEAR 10, CHEAP BULL 3, CHEAP XBULL 10, RICH BASE 9, RICH BEAR 7, RICH BULL 2,
RICH XBULL 33.

By year and class (median 2-year excess over SPY / to avg m12-m24): 2008 CHEAP (23) +13.1 / +15.4, 2008 RICH (16) +15.6 / -8.8, 2009
CHEAP (18) +11.0 / +46.6, 2009 RICH (35) +31.7 / +33.2. By legacy tier: BUY (65) +14.7 / +23.2, ACCUMULATE (20) +32.2 / +32.7,
WATCHLIST (7) +34.0 / +30.8.

## What the series suggests (hypotheses)

- **Every class beat the market; the RICH calls all missed.** PM beat SPY over two years from 88 of the 92 dates, whatever the class: the
  51 RICH dates (median +25.4 points) did better than the 41 CHEAP ones (+12.5), and no RICH date's 2-year outcome fell short of the
  hurdle (0 of 51), and 33 of them ended nearest the XBULL scenario price. One stock over 21 months mostly tests "was the stock cheap in 2008-2009",
  and the answer was yes at every price it traded at.
- **A post-listing window measures the price against weeks of its own history.** RICH meant 15-16x the current-year guide against a
  window median of 13.6-16.3x drawn from days to 1.8 years of a spun-off stock's trading, all inside a crash and its recovery. The class
  was a percentile of that short range, not a premium to any longer history. Hypothesis to test on other spin-offs and listings (PYPL,
  CTVA, META, KMI): for a window under two years, the price state is weak evidence; the robustness block (one class across all eight
  variants on 72 dates) did not flag it.
- **The currency-hit guide marked the trough.** The CHEAP run of 2008-10-03 to 2009-05-01 sat on the FY2009 guide of $2.85-3.00,
  "including an adverse currency impact of $0.80" at February 2009's exchange rates; the company raised it twice in 2009 ($3.10-3.20,
  then $3.20-3.25) as the dollar weakened. The 2009 H1 dates returned a median +76% over two years. Hypothesis: a guide cut that the
  company attributes to currency alone, with its currency-neutral growth unchanged (10-14%), is a different signal from an operating cut;
  the method reads both as the same EPS level.
- **BASE excluding currency ran 4-9% while reported revenue swung from +17% to -9%.** The signals (reported revenue, margins) carried
  the currency swing into the dashboard; at XBULL the signals move 51 classes, more than any EPS reading. Hypothesis: a company that
  reports in dollars but earns abroad needs its signals on a currency-neutral basis too, which a later method version could test
  (it would need currency-neutral rule-T history).

Caveats: 92 dates of one stock, overlapping 2-year windows, one regime (the 2008-2009 crash and recovery). Nothing here is evidence
about the method's skill at selection; it is a record of how its rules read one spin-off's first 21 months.

# PM retrospective, 2010-2013: findings (HINDSIGHT)

Everything below uses `outcome.json` (prices after each as-of date). These are labels and hypotheses, never inputs: no rule, parameter
or fact sheet entry was changed because of them. The 209 models were built, validated, controlled and firewalled before any 2010-2013
outcome was computed (retro/README.md, "PM 2010-2013"). Tables: `python3 retro/generators/pm/findings_tables.py --from 2010-01-01 --to 2013-12-31`.

## The numbers

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 68 | +34.8 | +18.5 | +72.8 | +41.0 | +68.2 | +12.1 | +40.5 | -14.6 | 56/68 |
| FAIR | 9 | +19.7 | +13.5 | +48.5 | +26.0 | +37.3 | -11.7 | +33.7 | -14.6 | 0/9 |
| RICH | 132 | +3.5 | -17.0 | +4.3 | -33.9 | +19.2 | -16.1 | -3.4 | -19.4 | 98/132 |
| 2010 H1 | 25 | +32.1 | +16.4 | +79.3 | +55.7 | +103.0 | +60.6 | +43.9 | -18.5 | 20/25 |
| 2010 H2 | 27 | +31.2 | +21.8 | +73.1 | +42.2 | +69.5 | +13.8 | +47.7 | -14.6 | 15/27 |
| 2011 H1 | 25 | +36.4 | +30.5 | +51.4 | +27.8 | +42.5 | -8.4 | +36.7 | -14.6 | 6/25 |
| 2011 H2 | 27 | +33.3 | +13.2 | +33.5 | -10.2 | +37.0 | -35.8 | +29.9 | -14.0 | 15/27 |
| 2012 H1 | 26 | +12.0 | -5.6 | +5.7 | -37.5 | +9.0 | -54.0 | +1.8 | -21.8 | 19/26 |
| 2012 H2 | 26 | +0.6 | -23.4 | +3.2 | -44.2 | +5.4 | -45.0 | -5.2 | -21.8 | 26/26 |
| 2013 H1 | 26 | -6.0 | -27.5 | -1.8 | -41.3 | +17.1 | -18.6 | -7.6 | -21.8 | 26/26 |
| 2013 H2 | 27 | +2.2 | -17.1 | +5.6 | -18.7 | +24.3 | -8.8 | -4.8 | -17.8 | 27/27 |
| all | 209 | +18.3 | +2.1 | +18.1 | -14.7 | +29.8 | -13.8 | +16.0 | -17.8 | 154/209 |

Medians. Legacy tiers, median 2-year excess over SPY: BUY (66) +42.7pp, ACCUMULATE (43) -6.5pp, WATCHLIST (64) -26.4pp, AVOID (36)
-42.5pp. 2-year scenario landing: CHEAP XBULL 41, BASE 26, BEAR 1; RICH BASE 87, XBULL 30, BEAR 11, BULL 4; FAIR BASE 4, XBULL 5.

## What the series suggests (hypotheses)

- **The classes separated cleanly.** CHEAP dates (2010-2011, 12-13x the guide midpoint) beat SPY by a median 41pp over two years;
  RICH dates (mostly 2012-2013, about 16x, the 71st-95th percentile of the stock's own window) lagged it by 34pp, though their absolute
  two-year return stayed positive (+4.3%): RICH here meant "no further rerating and slowing currency-neutral growth", not a loss.
- **The tiers ranked the same way, monotonically** (BUY +43pp to AVOID -43pp), the clearest ordering of any PM period so far.
- **The window is still short and young** (1.8-5.8 years, all after the 2008 listing, its median 13.6-14.9x). A stock that rerated from
  its spin-off low reads RICH as soon as it trades above that short history; the 2012-2013 RICH call was right in relative terms, but it
  rests on a window that holds only one cycle. A hypothesis for later ranges: whether RICH persists once the window reaches ten years.
- **BASE slowing to +0.5% to +3.5% in 2012-2013** (currency-neutral revenue) came before the relative underperformance; whether the
  signal or the multiple did the work cannot be separated on one stock.
- **The 8-K guide revisions, the reported ranges' one-off items and the FY2008 two-class restatement moved almost nothing**; the frozen
  signals (69-100 classes at BEAR or XBULL) and the buyback term (36) are the levers, and both point in the direction the outcomes went
  only by coincidence of period, not by design.
- One stock over four years mostly tests "buy lower"; these are hypotheses for the cross-ticker study, never rules.

## PM 2014-2017 (HINDSIGHT: hypotheses, never inputs)

Written after the 2014-2017 build, its controls, scans and firewall were committed (retro/README.md, "PM 2014-2017"), from the 209
`outcome.json` files of 2014-01-03 to 2017-12-29 (computed 2026-12-03, serially, one price refresh). The 2008-2013 sections above were
not opened while building this range. Tables from `python3 retro/generators/pm/findings_tables.py --from 2014-01-01 --to 2017-12-31`
(medians; "vs SPY" is the excess over SPY's total return; horizons past the last price are left out).

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| RICH | 209 | +9.5 | -2.7 | +19.2 | -7.4 | +8.9 | -39.1 | +5.5 | -17.5 | 110/209 |
| 2014 H1 | 26 | +3.0 | -11.5 | +25.1 | +12.2 | +48.2 | +14.9 | +3.6 | -17.5 | 1/26 |
| 2014 H2 | 26 | +4.1 | -1.8 | +24.9 | +10.3 | +49.4 | +13.6 | +10.0 | -16.2 | 1/26 |
| 2015 H1 | 26 | +22.4 | +22.8 | +45.0 | +27.8 | +39.0 | +0.9 | +20.1 | -15.7 | 0/26 |
| 2015 H2 | 27 | +21.1 | +13.9 | +45.8 | +14.9 | +14.4 | -28.7 | +25.7 | -15.7 | 5/27 |
| 2016 H1 | 25 | +17.5 | -0.4 | +8.5 | -24.9 | -1.0 | -47.6 | +12.0 | -22.2 | 24/25 |
| 2016 H2 | 27 | +20.1 | +2.3 | -6.4 | -40.1 | -2.3 | -47.8 | -1.6 | -37.5 | 27/27 |
| 2017 H1 | 26 | -7.8 | -22.4 | -15.5 | -39.7 | -22.6 | -48.9 | -26.2 | -46.3 | 26/26 |
| 2017 H2 | 26 | -22.6 | -36.4 | -18.8 | -41.6 | -19.6 | -59.3 | -27.1 | -42.7 | 26/26 |
| all | 209 | +9.5 | -2.7 | +19.2 | -7.4 | +8.9 | -39.1 | +5.5 | -17.5 | 110/209 |

2-year scenario landing: BASE 101, BULL 59, XBULL 42, BEAR 7. Legacy tiers, median 2-year excess over SPY: AVOID (176 dates, 2014-05-30
to 2017-12-29) -23.4%, WATCHLIST (20) +10.3%, ACCUMULATE (11, 2014 Q1) +14.8%, BUY (2) +8.7%.

What the outcomes suggest (hypotheses only):
- **RICH on every date was right late and wrong early.** From 2014 to mid-2015 the stock rose with SPY or ahead of it (2-year excess
  +10% to +28%) although the price sat at the 43rd-100th percentile of its own window: the window from the 2008 listing held the
  crisis-era multiples (yearly lows 10-12x), so a median of 15-16x may have understated what the market was then willing to pay for a
  currency-hit but defensive earnings stream. From 2016 H1 the RICH call hit on 103 of 104 dates (2-year excess -25% to -42%).
- **The class never moved** (every tested encoding but the signals at XBULL leaves all 209 RICH), so the hit rate here is the window's
  verdict, not the signals' or the guides'. The legacy tiers did separate: AVOID's 176 dates trailed SPY by a median 23% over two years,
  the 33 non-AVOID dates of 2014 led it.
- **A hypothesis to test on other ranges, never to fold back:** a window that starts at a crisis-era listing biases the percentile
  toward RICH for years after; whether a stock's own short window misprices a defensive franchise is a question for a new method
  version, with the reason recorded, not a change to this one.

## PM 2018-2021 (HINDSIGHT: hypotheses, never inputs)

Written after the 2018-2021 build, its validation, controls, scans and firewall were committed (retro/README.md, "PM 2018-2021"), from
the 209 `outcome.json` files of 2018-01-05 to 2021-12-31 (computed 2026-12-03, serially, after the firewall, every price file checked to
parse). The 2008-2017 sections above were not opened while building this range. Tables from
`python3 retro/generators/pm/findings_tables.py --from 2018-01-01 --to 2021-12-31` (medians; "vs SPY" is the excess over SPY's total
return; horizons past the last price are left out).

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 76 | +16.1 | +2.5 | +22.9 | +6.7 | +43.8 | -6.6 | +10.3 | -25.8 | 56/76 |
| FAIR | 56 | +2.1 | -1.1 | +6.6 | -4.4 | +32.1 | -12.5 | -3.5 | -29.5 | 27/56 |
| RICH | 77 | +1.1 | -13.3 | +23.9 | -25.1 | +34.7 | -3.2 | +7.6 | -33.1 | 47/77 |
| 2018 H1 | 26 | -7.2 | -13.9 | -6.7 | -18.4 | +4.2 | -50.9 | -17.6 | -39.3 | 7/26 |
| 2018 H2 | 26 | +2.5 | -7.2 | +2.8 | -20.9 | +33.2 | -29.8 | -6.3 | -34.7 | 15/26 |
| 2019 H1 | 26 | -2.5 | -8.6 | +22.4 | -25.6 | +42.0 | -18.9 | -5.8 | -33.1 | 16/26 |
| 2019 H2 | 26 | +0.3 | -14.6 | +30.9 | -24.5 | +35.3 | +0.6 | +10.3 | -33.1 | 18/26 |
| 2020 H1 | 26 | +26.8 | -16.0 | +45.4 | -6.3 | +45.6 | +2.7 | +29.9 | -20.6 | 19/26 |
| 2020 H2 | 27 | +34.3 | +0.3 | +35.3 | +16.1 | +42.4 | +5.4 | +26.8 | -25.8 | 8/27 |
| 2021 H1 | 25 | +15.3 | +11.5 | +17.8 | +16.1 | +21.1 | -11.2 | +8.0 | -25.8 | 21/25 |
| 2021 H2 | 27 | +2.1 | +10.2 | +7.3 | +4.9 | +38.1 | +6.2 | -0.2 | -25.8 | 26/27 |
| all | 209 | +5.1 | -4.5 | +19.6 | -9.9 | +35.5 | -7.7 | +3.8 | -33.1 | 130/209 |

2-year scenario landing by class: CHEAP BASE 47, BEAR 21, BULL 8; FAIR BASE 36, BEAR 12, BULL 8; RICH BASE 51, BULL 24, BEAR 2. Legacy
tiers, median 2-year excess over SPY: BUY (54 dates) +7.3%, ACCUMULATE (59) -0.2%, WATCHLIST (66) -19.0%, AVOID (30) -30.1%. By year,
median 2-year excess: 2018 RICH -34.4%, FAIR -19.0%, CHEAP -15.8%; 2019 RICH -28.1%, FAIR -24.5%, CHEAP -15.4%; 2020 CHEAP +20.5%,
RICH +6.4% (FAIR 4 dates); 2021 CHEAP +12.5%, FAIR +3.1%.

What the outcomes suggest (hypotheses only):
- **The ordering held within each year, not across them.** In every year CHEAP beat RICH over two years (by 12-19 points in 2018-2019,
  14 in 2020), and the legacy tiers ranked in order (BUY +7.3% to AVOID -30.1%). But the level was the period's: every class of
  2018-2019 trailed SPY, every class of 2020-2021 led it, so the hit rate (130 of 209) mixes a working ranking with a market regime the
  classes did not see.
- **BASE did most of the sorting.** With the multiple near the window's median, the classes followed the forward revenue term (the
  2018 guides, the quarters' growth); RICH dates sat on weak or negative BASE and trailed SPY by 25 points at two years, CHEAP dates on
  strong BASE led it by 7. Whether the forecasts' net revenue assumptions (new in this batch) carried that is testable only offline
  (sensitivity: 18 classes move without them); not to be folded back.
- **The bounds and the withdrawal produced the clearest misses.** 2019's dates, priced on FY18's .08 while every 2019 forecast was
  "at least", were RICH on 34 of 52 and trailed SPY by 28 points; the CHEAP calls of 2020 that came on FY19's .61 after the
  withdrawal and on the depressed Q2 2020 price rebounded strongly. A hypothesis for other tickers with one-sided guidance, never a
  rule change here.

## PM 2022-2026 (HINDSIGHT: hypotheses, never inputs)

Written after the 2022-2026 build, its validation, controls, scans and firewall were committed (retro/README.md, "PM 2022-2026"), from
the 256 `outcome.json` files of 2022-01-07 to 2026-11-27 (computed 2026-12-04, serially, after the firewall, every price file checked to
parse; Yahoo's prices end on 2026-12-03, so two-year horizons reach only the dates of 2022-2024 and one-year horizons those to late 2025).
The 2008-2021 sections above were not opened while building this range. Tables from
`python3 retro/generators/pm/findings_tables.py --from 2022-01-01 --to 2026-11-27` (medians; "vs SPY" is the excess over SPY's total
return; horizons past the last price are left out).

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 31 | +9.0 | +11.1 | +53.0 | -5.4 | +87.8 | +24.9 | +18.4 | -22.0 | 22/31 |
| FAIR | 13 | +75.8 | +64.2 | +82.7 | +38.3 | +101.1 | +39.2 | +67.5 | -22.0 | 1/11 |
| RICH | 212 | +17.4 | -0.1 | +68.8 | +26.5 | +93.5 | +27.6 | +23.4 | -19.3 | 25/110 |
| 2022 H1 | 25 | +2.5 | +6.5 | +4.9 | -20.8 | +75.0 | +32.7 | -7.5 | -23.5 | 16/25 |
| 2022 H2 | 27 | +3.7 | -9.4 | +36.2 | -8.3 | +85.7 | +11.2 | +5.1 | -17.0 | 15/27 |
| 2023 H1 | 26 | -0.1 | -25.5 | +72.9 | +33.0 | +95.0 | +22.2 | +23.9 | -13.8 | 6/26 |
| 2023 H2 | 26 | +35.7 | +7.4 | +83.1 | +27.8 | +117.3 | +42.1 | +64.8 | -15.9 | 0/26 |
| 2024 H1 | 26 | +75.4 | +64.5 | +91.5 | +57.0 | n/a | n/a | +74.9 | -22.0 | 11/26 |
| 2024 H2 | 26 | +36.9 | +20.6 | +66.6 | +29.5 | n/a | n/a | +43.0 | -22.0 | 0/22 |
| 2025 H1 | 26 | +10.4 | -8.7 | n/a | n/a | n/a | n/a | +19.0 | -22.0 | 0/0 |
| 2025 H2 | 26 | +19.5 | +1.8 | n/a | n/a | n/a | n/a | +18.6 | -19.3 | 0/0 |
| 2026 H1 | 26 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -14.9 | 0/0 |
| 2026 H2 | 22 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -14.9 | 0/0 |
| all | 256 | +17.0 | +2.1 | +69.0 | +26.5 | +91.0 | +27.1 | +23.4 | -19.3 | 48/152 |

2-year scenario landing by class (dates with a 2-year horizon): CHEAP XBULL 11, BASE 9, BEAR 7, BULL 4; FAIR XBULL 8, BASE 2, BEAR 1;
RICH XBULL 68, BULL 20, BASE 18, BEAR 4. Legacy tiers, median 2-year excess over SPY: BUY (29 dates) +33.8%, WATCHLIST (41) +18.6%,
ACCUMULATE (37) +15.0%, AVOID (45) +26.5%. By year, median 2-year excess: 2022 CHEAP -7.5%, RICH -20.5%, FAIR -21.4% (3 dates); 2023
RICH +32.9%, CHEAP +30.0% (3 dates); 2024 CHEAP +64.5%, FAIR +48.5%, RICH +33.0%.

What the outcomes suggest (hypotheses only):
- **A re-rating the window could not see.** From 2023 the stock outran the market by 28 to 57 points at two years while the method,
  measuring the price against a ten-year window of 2012-2021 multiples (median 17.5x to 18.7x), called it RICH on 212 of 256 dates; RICH
  hit its two-year call on 25 of 110 and landed in XBULL on 68. The re-rating came with the smoke-free mix (IQOS, then ZYN after the
  Swedish Match acquisition), which none of the frozen 2004-2007 cigarette signals measures. A hypothesis about a mix shift the signal
  set cannot represent, never a reason to retune this series.
- **The ordering held within a year more than across years.** In 2022 CHEAP led RICH by 13 points at two years and in 2024 by 31, with
  FAIR between; in 2023 the three CHEAP dates and the RICH dates were level. The level was the period's, as in 2018-2021: every class of
  2022 trailed SPY, every class of 2023-2024 led it.
- **The tiers did not rank.** BUY led (+33.8%), but AVOID (+26.5%) beat WATCHLIST and ACCUMULATE: the tier adds the EPP floor and
  scenario spread to the class, and in a re-rating both read the same rising price as overvaluation.
- **The 2023 margin guide marked a trough, not a trend.** The 2023 dates carried the forecast's 50-150 basis point margin decline as a
  -2.7%/yr step in BASE (new in this batch) and were RICH on 48 of 52; they trailed SPY by 8.5 points at one year and led it by 33 at two.
  Whether a guided step that annualises a one-year decline over the two-year horizon misreads troughs is testable only offline (no
  margin step moves 17 classes, all in 2022-2023); not to be folded back.
