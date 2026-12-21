# ABBV 2013: findings (HINDSIGHT)

**Everything below is hindsight.** It reads the `outcome.json` files, written by `retro_tool.py outcome` after the models, the
validation and the firewall were committed (retro/README.md, "ABBV"). These are hypotheses for the live model, never inputs: no rule of
the ABBV archive changes because of them (method r2, "The one rule", point 3), and nothing here enters another ticker's models.

Tables: `python3 retro/generators/abbv/findings_tables.py` (outcomes are total returns with dividends; "vs SPY" is the excess over SPY's
total return; "to avg m12-m24" the return to the average price of months 12 to 24; "call hit 2y" whether the class's expectation held:
RICH should miss the 15%/yr hurdle and lag the benchmark).

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| RICH | 43 | +28.9 | +9.0 | +50.7 | +16.6 | +51.6 | +15.7 | +36.7 | -20.4 | 4/43 |
| 2013 H1 | 16 | +28.9 | +6.5 | +53.9 | +18.5 | +54.0 | +15.8 | +38.8 | -20.4 | 0/16 |
| 2013 H2 | 27 | +30.6 | +11.9 | +33.8 | +15.0 | +47.0 | +14.1 | +35.7 | -26.3 | 4/27 |
| all | 43 | +28.9 | +9.0 | +50.7 | +16.6 | +51.6 | +15.7 | +36.7 | -20.4 | 4/43 |

2-year scenario landing by class: RICH BULL 3, RICH XBULL 40

What the labels say (hypotheses only):
- **RICH missed on 39 of 43 dates.** Every 2013 date was RICH, and the stock beat SPY over two years from 39 of them (median +16.6
  points, +50.7% total), landing in the XBULL scenario 40 times. The four hits are 2013-10-25 and 2013-12-06 to 2013-12-20, whose two-year
  ends fall in late 2015.
- **The class rested on a window that was the stock's own first year.** From 51 to 252 trading days, every day priced on the year's EPS,
  the percentile of a rising new listing sits near the top of its own range almost by construction (the 48th-100th on every date). The
  hypothesis this suggests for the live model, to test on other listings and spin-offs rather than here: a P/E percentile over less than
  a year of trading says little about value, so a class built on it needs a floor on the window's length or a peer reference.
- **The EPS anchor mattered less than the window.** The adjusted guides, BASE at reported growth and the signals at either extreme moved no
  class (`sens_abbv.py`); the outcomes do not distinguish between those readings.
- **Profile drift:** the outcome files record the 2026 profile (DURABLE, risk 2) beside the 2013 one (DURABLE, risk 2): no drift.
