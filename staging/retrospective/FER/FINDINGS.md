# FER 2015-2021: findings

**Hindsight only.** These are labels computed after the models were built, validated, committed and firewalled. They are hypotheses to test on
other tickers and periods, never inputs (retro/README.md, "FER 2014-2017"). Returns are in euros with the flexible dividend's cash price; the
benchmark is SPY in dollars, so the comparison also holds the euro's move against the dollar.

# 2015-2017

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

# 2018-2021

Hindsight only, computed after the 209 models, the README part and the firewall result were committed (retro/README.md, "FER 2018-2021").

## Results by class and period

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| RICH | 209 | +10.9 | +6.6 | +20.6 | +2.3 | +42.4 | -14.7 | +10.3 | -28.6 | 94/209 |
| 2018 H1 | 26 | +24.2 | +15.9 | +45.6 | +31.9 | +40.6 | -15.7 | +40.9 | -42.6 | 0/26 |
| 2018 H2 | 26 | +48.3 | +36.6 | +33.9 | +5.3 | +52.5 | -13.3 | +37.2 | -42.6 | 4/26 |
| 2019 H1 | 26 | +16.8 | +13.9 | +13.7 | -32.6 | +25.1 | -31.6 | +7.4 | -42.6 | 26/26 |
| 2019 H2 | 26 | -10.8 | -28.6 | +4.2 | -47.7 | +1.6 | -31.2 | -10.5 | -42.6 | 26/26 |
| 2020 H1 | 26 | -0.8 | -42.0 | +4.7 | -45.9 | +22.8 | -26.9 | +2.9 | -28.6 | 25/26 |
| 2020 H2 | 27 | +14.7 | -17.0 | +16.0 | +0.1 | +42.9 | +8.0 | +11.2 | -17.8 | 13/27 |
| 2021 H1 | 25 | +12.3 | +3.9 | +26.9 | +22.9 | +63.9 | +33.9 | +13.4 | -17.8 | 0/25 |
| 2021 H2 | 27 | +3.1 | +11.4 | +22.5 | +20.7 | +56.8 | +26.2 | +6.2 | -17.8 | 0/27 |
| all | 209 | +10.9 | +6.6 | +20.6 | +2.3 | +42.4 | -14.7 | +10.3 | -28.6 | 94/209 |

2-year scenario landing by class: RICH BASE 17, RICH BEAR 1, RICH BULL 41, RICH XBULL 150

(`python3 retro/generators/fer/findings_tables.py --from 2018-01-01 --to 2021-12-31`; medians.)

## What the labels say

- **RICH was the wrong call more often than not.** All 209 dates are RICH and 94 hits is worse than a coin toss: the median date returned +20.6% in two years, 2 points ahead of SPY. Every date of the first half of 2018 and of 2021 missed.
- **The tier separated the dates again; the class did not.**

  | Tier | Dates | 2y total %, median | 2y vs SPY, median | Missed the 32% hurdle | Lagged SPY |
  |---|---|---|---|---|---|
  | AVOID | 132 | +15.1 | -22.6 | 127 of 132 | 79 of 132 |
  | WATCHLIST | 17 | +16.9 | +3.5 | 15 of 17 | 6 of 17 |
  | ACCUMULATE | 15 | +34.0 | +22.9 | 7 of 15 | 5 of 15 |
  | BUY | 45 | +36.2 | +19.4 | 14 of 45 | 11 of 45 |

  Read with care: 43 of the 45 BUY dates run from February 2018 to early January 2019, one episode of a share between 16 and 19 euros before the rise of 2019.
- **The price level did most of the work, as in 2015-2017.** Rank correlation with the two-year return: price -0.71. The anchor moved only between 0.55, 0.62 and 0.61, so the P/E is still close to being the price.
- **The adjusted gap ranked the dates better than before** (+0.46; it was -0.23 in 2015-2017), so its sign is not stable.
- **The signals were weak:** 407 ETR traffic +0.27, order book +0.15, like-for-like sales +0.14, EBIT margin -0.07, EBITDA margin -0.12.
- **The pandemic did not break the pattern.** The low close of the fall, 18.96 among the weekly dates (2020-03-20), was AVOID, and returned +40.6%: with 2019 out, the model compared it with a P/E range of calmer years.

## What to doubt

- The windows overlap: 209 weekly dates hold about four independent two-year periods, one of them the pandemic.
- The BUY result holds two years of EPS on two bases as its anchor. Leaving FY2017 out, a test that EUR 14M decides, moves 73 tiers.
- The value that the market paid for (the 407 ETR, the Texas managed lanes, the sale of Services) is hardly in an EPS that was a loss in two of the four years. RICH measures the anchor as much as the share.
