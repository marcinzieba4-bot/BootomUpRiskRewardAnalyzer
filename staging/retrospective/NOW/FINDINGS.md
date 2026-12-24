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
