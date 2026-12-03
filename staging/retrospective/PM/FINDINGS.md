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
