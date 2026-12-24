# NOW 2008-2017: hindsight findings (labels, never inputs)

**HINDSIGHT.** Everything below uses prices after each as-of date (`outcome.json`). It labels the 288 models of "NOW 2008-2017" (retro/README.md) and was
written after the build, validation outputs, README section and firewall result were committed and pushed. Nothing here may feed a fact sheet, a builder, a rule
or another ticker's models. A rule changed because of it would be a new method version with a full re-run.

Coverage on 2026-12-24: all 288 dates have one-, two- and three-year outcomes. Tables from `retro/generators/now/findings_tables.py 2012,2013,2014,2015,2016,2017` and
`retro/tools/all_years_summary.py NOW`.

## Summary

- **Buying on any date worked.** Over two years the median total return is +83.9%, 50 points ahead of SPY; 266 of 288 dates beat SPY and 227 cleared the 15%-a-year hurdle. Over three years 284 beat SPY.
- **The CHEAP label added nothing.** It beat SPY on 178 of 197 dates (90%); calling every date CHEAP would have done so on 92%.
- **FAIR and RICH were wrong.** They came before the best returns: FAIR +138.2% (6 of 66 calls held), RICH +118.8% (0 of 25 held). All 25 RICH dates cleared the hurdle.
- **The ranking ran backwards across years.** The label turned cautious as guided growth slowed in 2016-2017, just before the stock's strongest two years.

  | Year | CHEAP / FAIR / RICH | Median 2-yr return | Beat SPY | Calls held |
  |---|---|---|---|---|
  | 2012 | 27 / 0 / 0 | +100.7% | 27 of 27 | 27 |
  | 2013 | 40 / 12 / 0 | +80.2% | 52 of 52 | 41 |
  | 2014 | 43 / 9 / 0 | +23.2% | 39 of 52 | 36 |
  | 2015 | 52 / 1 / 0 | +38.7% | 44 of 53 | 45 |
  | 2016 | 15 / 28 / 9 | +147.3% | 52 of 52 | 15 |
  | 2017 | 20 / 16 / 16 | +145.6% | 52 of 52 | 20 |

- **Within a year the price did rank.** P/E percentile, distance to the floor, ratio B and the adjusted gap have the right sign in all six years: buying low in the year's own range paid more. Across all years together they do not (rank correlations of at most 0.21 in size, with the wrong sign for all but the percentile, which is near zero).
- **The one cheap moment was February 2016.** The 12 dates on the Q4 2015 print, after the fall from $87 at year-end to $52 on 2016-02-05, returned a median +181.4%; all 12 were CHEAP.
- **The weak entries were early 2014 and early 2015.** The 12 dates on the Q4 2013 print returned a median -2.4% (3 beat SPY), the 11 on the Q4 2014 print +15.2% (4 beat SPY). All 23 said CHEAP or BUY.
- **BUY said nothing:** 283 of 288 dates.

**The share-count call, seen from here.** Leaving out the pre-conversion share counts was decided before any class was computed. The other reading (META's) would have made 227 of these dates RICH, and the outcomes would have
contradicted nearly all of them. That is a fact about this stock, not evidence for the rule: the next ticker with such a conversion must settle it on the filings again.

Hypotheses only (to test on other tickers or later dates, never to fold back):
- for a company with no current earnings, the label measures the price inside a window of a few months; it can order entries within a year and says nothing about the level;
- slowing guided growth turned the label cautious while margins and scale were improving: a method that anchors on an old tiny profit cannot see losses narrowing;
- a window that restarts each January calls almost anything CHEAP in February, right (2016) or wrong (2014) alike.

The 288 dates overlap and cover five and a half years of one stock that rose about fivefold: closer to three independent observations than to 288.

## 2012 (27 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY | 27 | +100.7% | +54.0% to +149.6% | 27 | 27 | +88.3% | 27 |
| latest print Q1 2012 (2012-06-29 to 2012-07-27) | 5 | +135.8% | +128.0% to +149.6% | 5 | 5 | +116.9% | 5 |
| latest print Q2 2012 (2012-08-03 to 2012-10-19) | 12 | +73.8% | +54.0% to +100.7% | 12 | 12 | +72.3% | 12 |
| latest print Q3 2012 (2012-10-26 to 2012-12-28) | 10 | +112.7% | +96.0% to +141.4% | 10 | 10 | +92.5% | 10 |

3-year: +78.5% to +216.8% (median +166.7%), cleared the 3-yr hurdle 27, beat SPY 27
max drawdown within 2y: -35.4% to -34.4%; 2-yr landing: {'BASE': 21, 'BEAR': 6}

## 2013 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY | 40 | +102.0% | +44.3% to +159.7% | 40 | 40 | +68.8% | 40 |
| class FAIR, legacy tier BUY | 12 | +56.1% | +32.7% to +70.7% | 12 | 12 | +38.4% | 1 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +133.4% | +121.0% to +144.4% | 4 | 4 | +119.1% | 4 |
| latest print Q4 2012 (2013-02-01 to 2013-04-19) | 12 | +129.0% | +102.0% to +159.7% | 12 | 12 | +79.3% | 12 |
| latest print Q1 2013 (2013-04-26 to 2013-07-26) | 14 | +89.6% | +68.8% to +109.2% | 14 | 14 | +67.0% | 14 |
| latest print Q2 2013 (2013-08-02 to 2013-10-18) | 12 | +50.9% | +32.7% to +81.1% | 12 | 12 | +52.2% | 10 |
| latest print Q3 2013 (2013-10-25 to 2013-12-27) | 10 | +58.1% | +39.2% to +70.7% | 10 | 10 | +41.2% | 1 |

3-year: +38.5% to +189.7% (median +64.9%), cleared the 3-yr hurdle 41, beat SPY 52
max drawdown within 2y: -34.4% to -34.4%; 2-yr landing: {'BASE': 52}

## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY | 43 | +22.9% | -25.8% to +56.9% | 14 | 32 | +20.8% | 32 |
| class FAIR, legacy tier BUY | 9 | +23.8% | +8.4% to +31.6% | 0 | 7 | +7.6% | 4 |
| latest print Q3 2013 (2014-01-03 to 2014-01-24) | 4 | +31.6% | +23.0% to +56.9% | 1 | 4 | +32.8% | 1 |
| latest print Q4 2013 (2014-01-31 to 2014-04-17) | 12 | -2.4% | -25.8% to +27.5% | 0 | 3 | +19.9% | 3 |
| latest print Q1 2014 (2014-04-25 to 2014-07-25) | 14 | +32.6% | +3.7% to +55.4% | 7 | 12 | +29.0% | 12 |
| latest print Q2 2014 (2014-08-01 to 2014-10-17) | 12 | +28.9% | +19.7% to +41.7% | 4 | 12 | +20.7% | 12 |
| latest print Q3 2014 (2014-10-24 to 2014-12-26) | 10 | +26.8% | +8.4% to +35.3% | 2 | 8 | +10.9% | 8 |

3-year: +27.7% to +114.2% (median +85.2%), cleared the 3-yr hurdle 39, beat SPY 48
max drawdown within 2y: -47.6% to -34.4%; 2-yr landing: {'BASE': 4, 'BEAR': 48}

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY | 52 | +39.4% | +3.9% to +65.5% | 30 | 44 | +9.5% | 44 |
| class FAIR, legacy tier BUY | 1 | +26.3% | +26.3% to +26.3% | 0 | 0 | +13.0% | 1 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | +22.2% | +10.3% to +30.6% | 0 | 3 | +7.0% | 3 |
| latest print Q4 2014 (2015-01-30 to 2015-04-10) | 11 | +15.2% | +3.9% to +23.6% | 0 | 4 | -1.5% | 4 |
| latest print Q1 2015 (2015-04-17 to 2015-07-24) | 15 | +32.5% | +17.5% to +42.2% | 8 | 15 | +7.3% | 15 |
| latest print Q2 2015 (2015-07-31 to 2015-10-16) | 12 | +56.7% | +38.7% to +65.5% | 12 | 12 | +25.7% | 12 |
| latest print Q3 2015 (2015-10-23 to 2015-12-31) | 11 | +48.6% | +26.3% to +57.2% | 10 | 10 | +20.0% | 11 |

3-year: +82.4% to +186.9% (median +122.1%), cleared the 3-yr hurdle 53, beat SPY 53
max drawdown within 2y: -47.6% to -45.5%; 2-yr landing: {'BEAR': 29, 'BASE': 24}

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY | 15 | +167.1% | +73.2% to +194.0% | 15 | 15 | +96.2% | 15 |
| class RICH, legacy tier BUY | 7 | +128.3% | +99.5% to +146.9% | 7 | 7 | +84.2% | 0 |
| class FAIR, legacy tier BUY | 28 | +148.5% | +113.1% to +169.0% | 28 | 28 | +105.0% | 0 |
| class RICH, legacy tier ACCUMULATE | 2 | +93.6% | +83.1% to +93.6% | 2 | 2 | +92.3% | 0 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +81.0% | +73.2% to +87.7% | 3 | 3 | +40.4% | 3 |
| latest print Q4 2015 (2016-01-29 to 2016-04-15) | 12 | +181.4% | +136.4% to +194.0% | 12 | 12 | +97.1% | 12 |
| latest print Q1 2016 (2016-04-22 to 2016-07-22) | 14 | +154.5% | +128.3% to +169.0% | 14 | 14 | +92.1% | 0 |
| latest print Q2 2016 (2016-07-29 to 2016-10-21) | 13 | +145.5% | +121.3% to +167.7% | 13 | 13 | +105.0% | 0 |
| latest print Q3 2016 (2016-10-28 to 2016-12-30) | 10 | +114.9% | +83.1% to +142.6% | 10 | 10 | +115.3% | 0 |

3-year: +140.8% to +368.6% (median +267.8%), cleared the 3-yr hurdle 52, beat SPY 52
max drawdown within 2y: -41.8% to -15.4%; 2-yr landing: {'BASE': 3, 'BULL': 3, 'XBULL': 46}

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY | 20 | +172.7% | +112.1% to +188.6% | 20 | 20 | +107.1% | 20 |
| class FAIR, legacy tier BUY | 16 | +144.1% | +112.9% to +177.1% | 16 | 16 | +101.3% | 0 |
| class RICH, legacy tier BUY | 13 | +118.9% | +94.7% to +159.1% | 13 | 13 | +93.3% | 0 |
| class RICH, legacy tier ACCUMULATE | 3 | +103.8% | +91.9% to +120.0% | 3 | 3 | +90.6% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-01-20) | 3 | +127.9% | +118.3% to +129.5% | 3 | 3 | +111.3% | 1 |
| latest print Q4 2016 (2017-01-27 to 2017-04-21) | 13 | +168.8% | +112.1% to +188.6% | 13 | 13 | +110.5% | 13 |
| latest print Q1 2017 (2017-04-28 to 2017-07-21) | 13 | +169.0% | +144.1% to +183.7% | 13 | 13 | +101.3% | 6 |
| latest print Q2 2017 (2017-07-28 to 2017-10-20) | 13 | +126.7% | +94.7% to +159.1% | 13 | 13 | +98.4% | 0 |
| latest print Q3 2017 (2017-10-27 to 2017-12-29) | 10 | +118.2% | +91.9% to +130.8% | 10 | 10 | +93.3% | 0 |

3-year: +205.0% to +345.2% (median +284.0%), cleared the 3-yr hurdle 52, beat SPY 52
max drawdown within 2y: -27.2% to -23.4%; 2-yr landing: {'XBULL': 52}
Spearman price: 2y +0.16, m12-24 +0.08
Spearman epp_gap: 2y +0.15, m12-24 +0.17
Spearman ratio_b: 2y +0.21, m12-24 +0.19
Spearman adj_gap: 2y -0.21, m12-24 -0.17
Spearman proxy: 2y +0.27, m12-24 +0.30

---

# NOW 2018-2021: hindsight findings (labels, never inputs)

**HINDSIGHT.** Written after the build, validation outputs, README section and firewall result of 2018-2021 were committed and pushed. The rules at the top of this file apply here too.
All 209 dates have one-, two- and three-year outcomes. Tables from `retro/generators/now/findings_tables.py 2018,2019,2020,2021`.

## Summary

- **The entry year decided the result, not the label.** The median two-year return is +70.0%, 29 points ahead of SPY. Every date of 2018 and 2019 beat SPY; 17 of 53 did in 2020 and 10 of 52 in 2021.

  | Year | CHEAP / FAIR / RICH | Median 2-yr return | Beat SPY | Calls held |
  |---|---|---|---|---|
  | 2018 | 32 / 15 / 5 | +128.6% | 52 of 52 | 32 |
  | 2019 | 11 / 36 / 5 | +128.2% | 52 of 52 | 11 |
  | 2020 | 38 / 12 / 3 | +16.2% | 17 of 53 | 15 |
  | 2021 | 8 / 1 / 43 | -9.0% | 10 of 52 | 40 |

- **CHEAP added little:** 60 of 89 dates beat SPY (67%), against 131 of 209 for all dates (63%).
- **FAIR was wrong again** (1 of 64 calls held, median +119.8%), because most FAIR dates fall in 2019.
- **RICH held for the first time:** 36 of 56, and 36 of the 43 in 2021 (0 of 25 in 2008-2017). It came with the new $0.59 anchor. Over three years 54 of the 56 RICH dates still beat SPY.
- **AVOID and WATCHLIST meant something once two years of EPS existed.** The 10 AVOID dates returned a median -12.6% and none beat SPY. All are from 2021, so this is one episode.
- **The 2020 margin step pointed the wrong way.** Without it, 39 dates from 2020-05-01 to 2021-01-22 would have been RICH. With it they read CHEAP or FAIR, and none beat SPY over two years (median -6.0%).
- **Within a year a lower price paid more, except in 2018.** Price, distance to the floor and the adjusted gap have the right sign in 2019, 2020 and 2021: very strong in 2020 (rank correlation -0.97 for the price), weak in 2021 (-0.15). In 2018 price and floor ranked backwards.

**The margin step, seen from here.** The frozen step was applied as written on guides of 2-5%, before any class was computed. The result above is one stock in one bear market (2022), not a reason to change the rule here. A cap for guided margins near zero would be a new method version, tested on every ticker.

Hypotheses only (to test on other tickers or later dates, never to fold back):
- a guided step measured on a margin of a few percent inflates BASE and hides a high price; the BMW dates of 2024-2026 show the same arithmetic;
- tiers may say something only once at least two years of EPS stand in the history;
- a change of anchor moves the label more than any news in the release that brings it.

The 209 dates overlap and cover four years of one stock: closer to two independent observations than to 209.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE | 3 | +116.3% | +115.6% to +119.7% | 3 | 3 | +86.9% | 0 |
| class RICH, legacy tier WATCHLIST | 1 | +106.6% | +106.6% to +106.6% | 1 | 1 | +75.3% | 0 |
| class CHEAP, legacy tier BUY | 32 | +128.8% | +55.0% to +240.0% | 32 | 32 | +72.7% | 32 |
| class FAIR, legacy tier BUY | 15 | +134.0% | +56.2% to +188.5% | 15 | 15 | +66.9% | 0 |
| class RICH, legacy tier BUY | 1 | +69.1% | +69.1% to +69.1% | 1 | 1 | +59.4% | 0 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | +116.3% | +106.6% to +119.7% | 4 | 4 | +86.9% | 0 |
| latest print Q4 2017 (2018-02-02 to 2018-04-20) | 12 | +79.1% | +55.0% to +135.0% | 12 | 12 | +67.9% | 9 |
| latest print Q1 2018 (2018-04-27 to 2018-07-20) | 13 | +115.5% | +89.1% to +135.1% | 13 | 13 | +64.1% | 10 |
| latest print Q2 2018 (2018-07-27 to 2018-10-19) | 13 | +143.5% | +125.7% to +194.6% | 13 | 13 | +72.7% | 4 |
| latest print Q3 2018 (2018-10-26 to 2018-12-28) | 10 | +193.6% | +166.2% to +240.0% | 10 | 10 | +118.0% | 9 |

3-year: +158.5% to +305.8% (median +228.9%), cleared the 3-yr hurdle 52, beat SPY 52
max drawdown within 2y: -30.2% to -27.2%; 2-yr landing: {'XBULL': 48, 'BULL': 3, 'BASE': 1}

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY | 11 | +170.3% | +98.4% to +193.9% | 11 | 11 | +116.4% | 11 |
| class FAIR, legacy tier BUY | 36 | +126.6% | +66.5% to +178.6% | 36 | 36 | +98.2% | 0 |
| class RICH, legacy tier BUY | 5 | +87.4% | +86.6% to +101.9% | 5 | 5 | +73.5% | 0 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | +181.5% | +170.3% to +193.9% | 4 | 4 | +121.2% | 4 |
| latest print Q4 2018 (2019-02-01 to 2019-04-18) | 12 | +128.5% | +96.9% to +157.2% | 12 | 12 | +88.9% | 5 |
| latest print Q1 2019 (2019-04-26 to 2019-07-19) | 13 | +86.6% | +66.5% to +109.4% | 13 | 13 | +79.0% | 0 |
| latest print Q2 2019 (2019-07-26 to 2019-10-18) | 13 | +135.5% | +101.9% to +174.2% | 13 | 13 | +100.3% | 1 |
| latest print Q3 2019 (2019-10-25 to 2019-12-27) | 10 | +140.3% | +114.2% to +185.6% | 10 | 10 | +108.9% | 1 |

3-year: +32.7% to +237.0% (median +70.7%), cleared the 3-yr hurdle 39, beat SPY 52
max drawdown within 2y: -30.2% to -30.2%; 2-yr landing: {'XBULL': 51, 'BULL': 1}

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY | 38 | +22.8% | -23.4% to +127.7% | 15 | 14 | +49.3% | 15 |
| class RICH, legacy tier BUY | 3 | +70.0% | +69.9% to +91.4% | 3 | 3 | +86.4% | 0 |
| class FAIR, legacy tier BUY | 12 | -26.8% | -34.9% to -19.3% | 0 | 0 | -5.1% | 0 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +91.4% | +69.9% to +116.5% | 4 | 4 | +92.8% | 1 |
| latest print Q4 2019 (2020-01-31 to 2020-04-24) | 13 | +72.4% | +55.6% to +127.7% | 13 | 13 | +92.1% | 13 |
| latest print Q1 2020 (2020-05-01 to 2020-07-24) | 13 | +21.1% | +3.3% to +40.8% | 1 | 0 | +48.3% | 1 |
| latest print Q2 2020 (2020-07-31 to 2020-10-23) | 13 | -6.0% | -34.9% to +16.2% | 0 | 0 | +20.5% | 0 |
| latest print Q3 2020 (2020-10-30 to 2020-12-31) | 10 | -22.9% | -32.4% to -15.5% | 0 | 0 | -6.7% | 0 |

3-year: +5.1% to +86.1% (median +31.2%), cleared the 3-yr hurdle 6, beat SPY 15
max drawdown within 2y: -51.3% to -30.2%; 2-yr landing: {'XBULL': 4, 'BEAR': 46, 'BASE': 3}

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY | 8 | -1.1% | -30.8% to +19.0% | 0 | 3 | -7.2% | 3 |
| class RICH, legacy tier ACCUMULATE | 9 | -10.7% | -20.2% to +5.9% | 0 | 0 | -18.8% | 9 |
| class RICH, legacy tier WATCHLIST | 18 | -3.1% | -23.1% to +13.4% | 0 | 6 | -22.4% | 12 |
| class RICH, legacy tier BUY | 6 | -8.8% | -15.2% to +7.2% | 0 | 1 | -11.0% | 5 |
| class FAIR, legacy tier BUY | 1 | -10.1% | -10.1% to -10.1% | 0 | 0 | -10.2% | 1 |
| class RICH, legacy tier AVOID | 10 | -12.3% | -21.0% to -3.2% | 0 | 0 | -28.3% | 10 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | -19.2% | -30.8% to -18.3% | 0 | 0 | -12.2% | 0 |
| latest print Q4 2020 (2021-01-29 to 2021-04-23) | 13 | -15.2% | -23.1% to -6.3% | 0 | 0 | -15.7% | 12 |
| latest print Q1 2021 (2021-04-30 to 2021-07-23) | 13 | +1.8% | -10.1% to +19.0% | 0 | 4 | -14.1% | 11 |
| latest print Q2 2021 (2021-07-30 to 2021-10-22) | 13 | -10.9% | -21.0% to -3.1% | 0 | 0 | -27.4% | 13 |
| latest print Q3 2021 (2021-10-29 to 2021-12-31) | 10 | +7.6% | -20.6% to +13.4% | 0 | 6 | -20.1% | 4 |

3-year: +23.2% to +81.1% (median +40.3%), cleared the 3-yr hurdle 12, beat SPY 50
max drawdown within 2y: -51.3% to -47.3%; 2-yr landing: {'BEAR': 18, 'BASE': 34}
Spearman price: 2y -0.83, m12-24 -0.77
Spearman epp_gap: 2y -0.52, m12-24 -0.52
Spearman ratio_b: 2y -0.23, m12-24 -0.44
Spearman adj_gap: 2y +0.18, m12-24 +0.40
Spearman proxy: 2y +nan, m12-24 +nan

---

# NOW 2022-2026: hindsight findings (labels, never inputs)

**HINDSIGHT.** Written after the build, validation outputs, README section and firewall result of 2022-2026 were committed and pushed. The rules at the top of this file apply here too.
Prices to 2026-12-23: 155 of 259 dates have a two-year outcome (to 2024-12-20), 207 a one-year one (to 2025-12-19), 233 a six-month one. Tables from
`retro/generators/now/findings_tables.py 2022,2023,2024,2025,2026`.

## Summary

- **CHEAP was right for two years, then wrong for two.** The label hardly moved while the result turned over:

  | Entry | CHEAP / FAIR / RICH | Result | Beat SPY |
  |---|---|---|---|
  | 2022 | 49 / 0 / 3 | +62.1% median over two years | 52 of 52 |
  | 2023 | 52 / 0 / 0 | +71.4% over two years | 43 of 52 |
  | 2024 | 38 / 14 / 0 | -30.0% over two years (51 scored) | 0 of 51 |
  | 2025 | 48 / 4 / 0 | -40.8% over one year (51 scored) | 0 of 51 |
  | 2026 | 51 / 0 / 0 | +13.6% over six months (25 scored) | 14 of 25 |

- **The turn came in one week.** Every date from 2022-01-28 to 2023-10-27 beat SPY over two years (92 of 92). Not one from 2023-11-03 to 2024-12-20 did (0 of 60, median -28.2%).
- **"Below the floor" worked, then failed badly.** The 42 dates of 2022 and 2023 at or below it returned a median +136.9% and +105.0% over two years, and all beat SPY. The 47 scored dates from 2025-01-31 lost a median 42.6% in one year, and none beat SPY.
  The floor rose from $643 to $1,457 a share in one week that January (2025-01-24 to 2025-01-31), because the EPS in use went from $1.60 to $6.84 while the multiple under it came mostly from the years of tiny profits.
- **FAIR was the most cautious label, and the caution was right.** The 18 dates of September 2024 to January 2025, at the high, lost a median 22.7% in one year (0 beat SPY). Two years on, the 13 scored are at -49.4%. The call check still counts them as misses, because FAIR means a result within 15 points of SPY.
- **RICH missed again** (3 dates of January 2022, +19.4% to +47.5% over two years).
- **Within the scored dates price was everything:** rank correlation with the two-year return -0.92 for the price, -0.83 for the distance to the floor.
- **GENAI's place on the watch list fell in the bad stretch** (99 dates from 2025-01-31, 47 scored over one year: median -42.6%). The list marked the 10-K's wording and changed no class. One stock, one episode.

**The long window, seen from here.** The model said CHEAP at $1,018 (2025-01-31) and at $79.49 (2026-12-18), which is $397 before the split. It measured the distance from the multiples of 2020-2022, when earnings were close to zero. The rule was kept as written before any class was seen, and that stands.

Hypotheses only (to test on other tickers or later dates, never to fold back):
- when EPS has grown many times over inside the window, an old P/E percentile is not a floor: the panic floor needs a multiple from years with earnings of a similar size;
- "price below the bear case" may mean that the model's multiples are out of date rather than that the stock is cheap;
- a label that reads CHEAP on 238 of 259 dates holds no timing information.

The 259 dates overlap and cover one rise and one fall of one stock: closer to two independent observations than to 259.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE | 1 | +19.4% | +19.4% to +19.4% | 0 | 1 | -4.8% | 0 |
| class RICH, legacy tier BUY | 2 | +47.5% | +37.3% to +47.5% | 2 | 2 | +8.4% | 0 |
| class CHEAP, legacy tier BUY | 49 | +63.5% | +30.3% to +186.5% | 48 | 49 | +47.5% | 49 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | +37.3% | +19.4% to +47.5% | 2 | 3 | +2.8% | 0 |
| latest print Q4 2021 (2022-01-28 to 2022-04-22) | 13 | +39.3% | +30.3% to +53.2% | 12 | 13 | +7.6% | 13 |
| latest print Q1 2022 (2022-04-29 to 2022-07-22) | 13 | +59.1% | +34.0% to +78.8% | 13 | 13 | +39.9% | 13 |
| latest print Q2 2022 (2022-07-29 to 2022-10-21) | 13 | +96.8% | +57.9% to +176.4% | 13 | 13 | +63.9% | 13 |
| latest print Q3 2022 (2022-10-28 to 2022-12-30) | 10 | +163.9% | +124.8% to +186.5% | 10 | 10 | +105.7% | 10 |

3-year: +41.1% to +166.6% (median +104.8%), cleared the 3-yr hurdle 49, beat SPY 52
max drawdown within 2y: -44.3% to -20.9%; 2-yr landing: {'BASE': 26, 'BEAR': 26}

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY | 52 | +71.7% | +9.4% to +193.9% | 45 | 43 | +73.0% | 45 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | +144.8% | +142.5% to +193.9% | 3 | 3 | +103.4% | 3 |
| latest print Q4 2022 (2023-01-27 to 2023-04-21) | 13 | +96.3% | +52.5% to +148.6% | 13 | 13 | +90.6% | 13 |
| latest print Q1 2023 (2023-04-28 to 2023-07-21) | 13 | +86.9% | +64.9% to +124.9% | 13 | 13 | +69.7% | 13 |
| latest print Q2 2023 (2023-07-28 to 2023-10-20) | 13 | +64.7% | +53.6% to +73.1% | 13 | 13 | +71.9% | 13 |
| latest print Q3 2023 (2023-10-27 to 2023-12-29) | 10 | +22.1% | +9.4% to +70.8% | 3 | 1 | +41.3% | 3 |

3-year: -44.7% to +103.0% (median +10.3%), cleared the 3-yr hurdle 2, beat SPY 1
max drawdown within 2y: -38.3% to -20.9%; 2-yr landing: {'BASE': 7, 'BEAR': 45}

## 2024 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY | 38 | -29.7% | -46.0% to +9.1% | 0 | 0 | +7.8% | 0 |
| class FAIR, legacy tier BUY | 13 | -49.4% | -66.3% to -16.4% | 0 | 0 | -39.1% | 0 |
| latest print Q3 2023 (2024-01-05 to 2024-01-19) | 3 | -2.2% | -15.0% to +9.1% | 0 | 0 | +25.5% | 0 |
| latest print Q4 2023 (2024-01-26 to 2024-04-19) | 13 | -30.2% | -46.0% to -11.4% | 0 | 0 | +12.1% | 0 |
| latest print Q1 2024 (2024-04-26 to 2024-07-19) | 13 | -34.1% | -37.9% to -5.3% | 0 | 0 | +2.1% | 0 |
| latest print Q2 2024 (2024-07-26 to 2024-10-18) | 13 | -24.6% | -40.3% to -14.4% | 0 | 0 | -22.7% | 0 |
| latest print Q3 2024 (2024-10-25 to 2024-12-20) | 9 | -55.8% | -66.3% to -16.4% | 0 | 0 | -43.4% | 0 |
max drawdown within 2y: -67.7% to -38.3%; 2-yr landing: {'BEAR': 51, None: 1}

## 2025 (52 dates)

No two-year outcome yet. One year (51 dates): median -40.8%, range -56.3% to -14.6%, none beat SPY.

max drawdown within 2y: -67.7% to -52.5%; 2-yr landing: {None: 52}

## 2026 (51 dates)

No two-year or one-year outcome yet. Six months (25 dates): median +13.6%, range -30.9% to +76.3%, 14 beat SPY.

max drawdown within 2y: -52.5% to -1.8%; 2-yr landing: {None: 51}
Spearman price: 2y -0.92, m12-24 -0.86
Spearman epp_gap: 2y -0.83, m12-24 -0.85
Spearman ratio_b: 2y -0.84, m12-24 -0.77
Spearman adj_gap: 2y +0.84, m12-24 +0.82
Spearman proxy: 2y +nan, m12-24 +nan

---

# Across all years, 2012-2026 (labels, never inputs)

**HINDSIGHT.** 756 dates from the listing on 2012-06-29 to 2026-12-18; 652 have a two-year outcome (to 2024-12-20). Tables from `python3 retro/tools/all_years_summary.py NOW --tables`; `--check` proves they match the archive.

- **The label did not beat a constant.** CHEAP was right on 333 of 425 dates (78%); saying CHEAP on every date would have been right on 76%. FAIR was right on 7 of 143.
- **FAIR came before the best returns** (median +121.3%), because most FAIR dates fall in 2016-2019, when the stock looked full in its own short window and then doubled.
- **RICH was right 43% of the time, 36 of its 84 dates, all of them in 2021.**
- **The tier says little.** BUY on 605 of 652 scored dates. AVOID was right on all 10 of its dates, all from 2021.
- **Within each year the order was useful.** P/E percentile, ratio B and the adjusted gap have the right sign in all 13 scored years, the floor gap in 12. Across years they carry almost nothing (0.12 or less in size). Buying in the lower part of a year's own range paid; the level said nothing about the year.
- **The two-year tables hide the last two years.** 104 dates have no two-year outcome yet. The 52 of them with a one-year result (2024-12-27 to 2025-12-19) all trail SPY: CHEAP median -42.6% (47 dates), FAIR -31.3% (5). The line "price below the EPP floor, 100%" rests on 2022-2023 alone;
  the 47 scored dates below the floor since January 2025 all failed over one year.
- **A label that holds under all eight variants was no safer:** 72% beat SPY, against 85% for the others.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 425 | 333 (78%) | 76% | +61.7% | +26.8 | 78% |
| FAIR | 143 | 7 (5%) | 18% | +121.3% | +80.4 | 80% |
| RICH | 84 | 36 (43%) | 24% | +13.1% | +8.6 | 57% |
| All | 652 | 376 (58%) |  | +68.0% | +31.2 | 75% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2012 | 24.18-39.63 | 27/0/0 | +100.7% | +55.1 | 27 | 27 of 27 |
| 2013 | 27.40-56.69 | 40/12/0 | +80.2% | +51.8 | 52 | 41 of 52 |
| 2014 | 46.46-70.12 | 43/9/0 | +23.2% | +10.4 | 14 | 36 of 52 |
| 2015 | 63.96-89.99 | 52/1/0 | +38.7% | +14.0 | 30 | 45 of 53 |
| 2016 | 50.08-87.74 | 15/28/9 | +147.3% | +112.8 | 52 | 15 of 52 |
| 2017 | 82.10-130.39 | 20/16/16 | +145.6% | +125.3 | 52 | 20 of 52 |
| 2018 | 135.01-202.97 | 32/15/5 | +128.6% | +106.2 | 52 | 32 of 52 |
| 2019 | 179.23-301.13 | 11/36/5 | +128.2% | +77.3 | 52 | 11 of 52 |
| 2020 | 249.57-565.43 | 38/12/3 | +16.2% | -17.4 | 18 | 15 of 53 |
| 2021 | 460.33-697.76 | 8/1/43 | -9.0% | -10.6 | 0 | 40 of 52 |
| 2022 | 341.76-583.72 | 49/0/3 | +62.1% | +31.9 | 50 | 49 of 52 |
| 2023 | 366.53-706.49 | 52/0/0 | +71.4% | +31.1 | 45 | 45 of 52 |
| 2024 | 656.93-1124.34 | 38/13/0 | -30.0% | -69.2 | 0 | 0 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 605 | +70.9% | +34.4 | 79% |
| tier ACCUMULATE | 18 | +12.6% | +6.8 | 50% |
| tier WATCHLIST | 19 | -3.1% | -7.9 | 37% |
| tier AVOID | 10 | -12.6% | -13.6 | 0% |
| price below the EPP floor | 41 | +122.9% | +68.3 | 100% |
| price above the EPP floor | 611 | +62.9% | +28.3 | 74% |
| CHEAP on the highest EPS of the history | 425 | +61.7% | +26.8 | 78% |
| label holds in every robustness variant | 468 | +55.5% | +22.6 | 72% |
| label changes in some variant | 184 | +117.7% | +81.2 | 85% |

What this series can teach a model: how a price sits in its own recent range, how that ranks entries within a year, and how a change of anchor (January 2021, 2022, 2023, 2025) moves every output at once. What it cannot teach: value on earnings.
For most of the fourteen years GAAP earnings were a loss, one old $0.08, or a small figure growing many times over inside the window.

Fourteen years of one stock, with overlapping two-year windows: about six or seven independent observations.
