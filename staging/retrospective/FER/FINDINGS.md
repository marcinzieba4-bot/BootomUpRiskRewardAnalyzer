# FER 2015-2017: findings

**Hindsight only.** These are labels computed after the models were built, validated, committed and firewalled. They are hypotheses to test on
other tickers and periods, never inputs (retro/README.md, "FER 2014-2017"). Returns are in euros with the flexible dividend's cash price; the
benchmark is SPY in dollars, so the comparison also holds the euro's move against the dollar.

## Results by class and period

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| RICH | 149 | -0.2 | -14.2 | +8.9 | -17.1 | +26.7 | -13.7 | -1.4 | -21.9 | 117/149 |
| 2015 H1 | 18 | -3.4 | -4.5 | +3.4 | -14.3 | -2.0 | -35.8 | -9.2 | -31.6 | 18/18 |
| 2015 H2 | 27 | -14.2 | -24.4 | -6.6 | -37.9 | -5.8 | -49.0 | -15.0 | -31.6 | 27/27 |
| 2016 H1 | 25 | +3.7 | -12.3 | +1.9 | -35.4 | +23.8 | -21.6 | -0.4 | -21.9 | 25/25 |
| 2016 H2 | 27 | +10.0 | -7.7 | +9.9 | -24.9 | +56.9 | +12.2 | +2.4 | -21.9 | 27/27 |
| 2017 H1 | 26 | -5.0 | -19.5 | +18.2 | -6.4 | +34.9 | +6.8 | -2.4 | -21.9 | 20/26 |
| 2017 H2 | 26 | +0.7 | -14.4 | +47.9 | +25.1 | +31.0 | -11.6 | +13.2 | -18.1 | 0/26 |
| all | 149 | -0.2 | -14.2 | +8.9 | -17.1 | +26.7 | -13.7 | -1.4 | -21.9 | 117/149 |

2-year scenario landing by class: RICH BASE 42, RICH BEAR 1, RICH BULL 48, RICH XBULL 58

(`python3 retro/generators/fer/findings_tables.py`; medians.)

## What the labels say

- **The class carried no information by itself.** All 149 dates are RICH, so 117 hits of 149 is the hit rate of saying RICH every week. The median two-year return was
  +8.9% against a 32% hurdle and 17 points behind SPY.
- **The misses are all late.** The first is 2017-01-27, and every date of the second half of 2017 missed: the share returned a median +48% over the two years to late 2019, 25 points ahead of SPY.
- **The tier separated the dates; the class did not.** Ratio B falls when the price comes near the BEAR scenario:

  | Tier | Dates | 2y total %, median | 2y vs SPY, median | Missed the 32% hurdle | Lagged SPY |
  |---|---|---|---|---|---|
  | AVOID | 108 | +4.3 | -25.4 | 108 of 108 | 103 of 108 |
  | WATCHLIST | 24 | +32.7 | +7.9 | 12 of 24 | 9 of 24 |
  | ACCUMULATE | 15 | +50.9 | +27.7 | 3 of 15 | 3 of 15 |
  | BUY | 2 | +12.7 | -27.4 | 2 of 2 | 2 of 2 |

  Read with care: 12 of the 15 ACCUMULATE dates and 15 of the 24 WATCHLIST dates are in 2017, so this is largely one episode, the rise of 2018-2019.
- **The price level did most of the work.** Rank correlation with the two-year return: price -0.58, adjusted gap -0.23. With one year of EPS as the anchor on every date, the P/E is the price, so this is
  a statement about a share that moved between 16 and 23 euros and nothing finer.
- **The signals were weak, and two had the wrong sign:** 407 ETR traffic +0.33, like-for-like sales +0.15, EBITDA margin -0.15, EBIT margin -0.31, construction order book -0.33.
- **The EPP floor held nearly every time.** The low of the next two years was at or under the floor on 7 of 149 dates, and a median 7% above it. The lowest close was 15.95 on 2016-06-27, after the vote in the United Kingdom.

## What to doubt

- The windows overlap: 149 weekly dates hold about three independent two-year periods.
- One year of EPS (EUR 0.55) anchors every date. With FY2015 kept, 97 dates would be CHEAP, and with growth as reported in BASE, 54 classes would change. The class result rests on those rules, which were older than this ticker.
- Net profit is a poor anchor for a holder of the 407 ETR and Heathrow: it moved from 0.55 to 0.98 to 0.51 on sales of assets, derivatives and tax. An anchor on the projects' dividends is a hypothesis for a later method, not for this archive.
