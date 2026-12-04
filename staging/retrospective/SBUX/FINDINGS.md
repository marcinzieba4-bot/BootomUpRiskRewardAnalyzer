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
