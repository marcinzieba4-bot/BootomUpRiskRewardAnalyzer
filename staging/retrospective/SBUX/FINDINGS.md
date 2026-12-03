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
