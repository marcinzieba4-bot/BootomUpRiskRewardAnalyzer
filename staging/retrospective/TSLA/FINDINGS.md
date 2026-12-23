# TSLA 2008-2021: hindsight findings (labels, never inputs)

**HINDSIGHT.** Everything below uses prices after each as-of date (`outcome.json`). It labels the 49 models of "TSLA 2008-2021"
(retro/README.md) and was written after the build, validation outputs, README section and firewall result were committed and pushed.
Nothing here may feed a fact sheet, a builder, a rule or another ticker's models; a rule changed because of it would be a new method
version with a full re-run.

Coverage on 2026-12-23: 49 of 49 dates have one-, two- and three-year outcomes. Tables from `retro/generators/tsla/findings_tables.py 2021`
(its medians take the upper of the two middle values; the summary uses plain medians).

## Summary

- **No date cleared the 15%/yr hurdle over two years,** whatever its label, and 11 of 49 beat SPY.
- **RICH held on all 18 dates:** median -29.4% over two years, none ahead of SPY.
- **CHEAP and BUY did not pay.** The 6 CHEAP dates returned a median +0.1% over two years (3 beat SPY), the 25 BUY dates +1.3% (11 beat SPY).
  They lost less than the RICH dates, so the ranking was right and the level wrong.
- **The window decides the holding period.** Every date sat through a drawdown of about 73% within two years. Over three years 1 of 49 cleared the
  hurdle and beat SPY (2021-12-17, +54.4%).
- **Scenario landing (two years):** BEAR 29, BASE 20, none at BULL or XBULL.

Hypotheses only (to test on other tickers or later dates, never to fold back):
- a window made only of the re-rated years gives a "median multiple" that is no floor: with one year of thin earnings, CHEAP says cheaper than the
  last few months, not cheap;
- BASE taken from a rebound quarter (+98% against a quarter with plants shut) carried the BUY tier through the autumn of 2021.

The 49 dates overlap and cover eleven months of one stock: this is closer to one observation than to 49.

## 2021 (49 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-29 to 2021-11-05) | 6 | -27.6% | -46.0% to -12.6% | 0 | 0 | -7.3% | 6 |
| class FAIR, legacy tier WATCHLIST (2021-03-05 to 2021-03-05) | 1 | -0.8% | -0.8% to -0.8% | 0 | 0 | +19.7% | 1 |
| class RICH, legacy tier WATCHLIST (2021-03-12 to 2021-12-31) | 9 | -29.5% | -44.2% to -25.0% | 0 | 0 | -39.5% | 9 |
| class RICH, legacy tier ACCUMULATE (2021-03-19 to 2021-04-23) | 3 | -25.0% | -32.1% to -17.5% | 0 | 0 | -9.6% | 3 |
| class FAIR, legacy tier ACCUMULATE (2021-03-26 to 2021-12-17) | 5 | -18.0% | -30.1% to -5.9% | 0 | 0 | -0.1% | 2 |
| class FAIR, legacy tier BUY (2021-04-28 to 2021-10-15) | 19 | +1.3% | -29.0% to +31.0% | 0 | 8 | -9.1% | 13 |
| class CHEAP, legacy tier BUY (2021-05-14 to 2021-06-18) | 6 | +7.2% | -14.5% to +25.4% | 0 | 3 | +5.1% | 3 |
| FY21E $0.64 (FY20's) (2021-01-29 to 2021-12-31) | 49 | -10.6% | -46.0% to +31.0% | 0 | 11 | -9.1% | 37 |
| latest print Q4 2020 (2021-01-29 to 2021-04-23) | 13 | -20.0% | -33.1% to -0.8% | 0 | 0 | -0.1% | 12 |
| latest print Q1 2021 (2021-04-28 to 2021-07-23) | 13 | +14.6% | -29.0% to +31.0% | 0 | 8 | -0.7% | 5 |
| latest print Q2 2021 (2021-07-28 to 2021-10-15) | 12 | +0.5% | -10.6% to +23.5% | 0 | 3 | -15.0% | 11 |
| latest print Q3 2021 (2021-10-22 to 2021-12-31) | 11 | -30.1% | -46.0% to -18.5% | 0 | 0 | -39.5% | 9 |
