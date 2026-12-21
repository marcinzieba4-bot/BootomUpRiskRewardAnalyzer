# Morgan Stanley (MS) retrospective findings, 2008–2026

**Hindsight only.** A two-cent profit mattered to Morgan Stanley's historical model for much longer than it mattered to the share price. A revised tax benefit took FY2012 diluted continuing earnings just above zero. The first valuation on that figure put BASE at $0.48 against a $22.43 close. Two years later MS closed at $35.79. Even after ordinary earnings returned, the history still contained a spectacular percentage recovery off two cents. Some later upside scenarios ran into six figures per share.

That accounting problem and the timing of the 2020 decline explain much of what is unusual about these calls. The 407 completed CHEAP starts had a median price gain of 19.5% to the average close in year two. The median gain including dividends to the two-year anniversary was 46.0%. The distinction matters for a bank with a history of large swings in both directions. An investor who checked only the anniversary could easily miss a year underwater.

These observations follow the frozen weekly analyses. The proxy is the model’s weighted score across net revenue, compensation, expense growth, leverage, pre-tax profitability and the theme assessment. The [filing ledger](../../../retro/generators/ms/README.md) explains the settlement updates, reported net revenues, fiscal year change and exclusions. I use the EPS that the model actually carried at each date. No finding here changes that choice.

## How to read the evidence

The [weekly series](SERIES.md) contains 989 starts from January 4, 2008 through December 11, 2026. Only the 885 through December 13, 2024 have complete two-year paths. Adjacent weeks share almost the entire holding period. A year of correct calls can come from one market move.

Each row counts **weekly entry dates**. The first table groups them by start period, then separately by price state. In each period the first table breaks out the states and then the annual legacy tiers. The second follows successive runs with the same reported quarter and annual EPS anchor, split at period boundaries. Its linked date opens the first analysis in that run. Other inputs can move within a run. Entries in different breakdowns count the same weeks.

**All** includes every start. **2y** counts those with a completed two-year horizon. Other than those counts, these tables use only completed paths. **TR** is total return including cash dividends without reinvestment. **vs SPY** is the excess total return in percentage points. **M12–24** is the price change from entry to the average daily close after month 12 through month 24, excluding dividends. It puts less weight on a single exit date. **DD** is the largest decline from a running closing high, starting with the entry price. Performance columns show medians, averaging the middle two observations for an even count. The range gives both extremes of TR. A dash marks an unavailable measure or a singleton range.

**Clear** counts returns at or above the compounded 15% annual hurdle. **Beat** counts strictly positive excess. **Held** counts the saved two-year price-state checks. CHEAP requires either success, RICH requires missing the hurdle and strictly lagging SPY, and FAIR requires finishing within 15 points of SPY, inclusive. The calculations use each outcome's separately rounded fields, including the two-year hurdle of +32.2%. A tie with SPY is neither a win nor a lag. A legacy tier like BUY has no separate success test here.

| Start | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 105 | -28.9 | -55.2 to +170.4 | -25.4 | -17.2 | -62.1 | 23 | 19 | 95 |
| 2010–2013 | 209 | 209 | +44.5 | -50.9 to +158.9 | +9.9 | +30.6 | -41.6 | 109 | 113 | 69 |
| 2014–2017 | 208 | 208 | +14.4 | -21.8 to +138.8 | -8.3 | +6.4 | -37.2 | 65 | 92 | 108 |
| 2018–2021 | 209 | 209 | +50.3 | -41.8 to +232.6 | +29.4 | +21.4 | -37.2 | 117 | 131 | 140 |
| 2022–2026 | 258 | 154 | +57.8 | -11.8 to +146.1 | +17.6 | +38.3 | -29.2 | 121 | 90 | 30 |
| All | 989 | 885 | +29.1 | -55.2 to +232.6 | +0.5 | +15.3 | -37.2 | 435 | 445 | 442 |
| CHEAP | 408 | 407 | +46.0 | -41.8 to +232.6 | +12.2 | +19.5 | -37.2 | 234 | 231 | 254 |
| FAIR | 144 | 138 | -3.1 | -50.9 to +158.9 | -15.4 | +5.8 | -37.2 | 50 | 57 | 22 |
| RICH | 437 | 340 | +19.8 | -55.2 to +140.1 | -3.0 | +11.2 | -37.2 | 151 | 157 | 166 |

### How the two tests combine

| State | 2y | Both | Hurdle only | SPY only | Neither | TR < 0 | M12–24 < 0 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 407 | 211 | 23 | 20 | 153 | 66 | 105 |
| FAIR | 138 | 49 | 1 | 8 | 80 | 72 | 63 |
| RICH | 340 | 135 | 16 | 22 | 167 | 127 | 157 |
| All | 885 | 395 | 40 | 50 | 400 | 265 | 325 |

Among CHEAP starts, 211 achieved both goals and 43 succeeded on just one. FAIR was especially difficult to satisfy. Of 138 starts, 72 lost money while another 49 both beat SPY and cleared the hurdle. Averages across these groups can conceal large errors in either direction. On [April 6, 2023](2023-04-06/outcome.json) excess rounded to zero. That RICH entry missed the hurdle but failed the strict lag test, which explains the one-count difference between RICH held and neither.

### The price path and the scenarios

A landing identifies whichever of the four projected prices lies closest to the two-year closing price, even when the close lies outside the entire range. The next two columns count such misses separately. The last columns compare closes with the model's EPP floor frozen at entry. That estimate multiplies the carried EPS by a low historical multiple derived from annual P/E lows. **Fell through** counts a subsequent close strictly below that floor among starts at or above it. Prices use the entry share basis throughout.

| Start | 2y | BEAR | BASE | BULL | XBULL | Below all | Above all | Below EPP at entry | Fell through |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 0 | 43 | 62 | 0 | 0 | 0 | 16 | 48/89 |
| 2010–2013 | 209 | 53 | 38 | 73 | 45 | 0 | 0 | 36 | 36/173 |
| 2014–2017 | 208 | 0 | 186 | 22 | 0 | 0 | 0 | 42 | 8/166 |
| 2018–2021 | 209 | 13 | 143 | 53 | 0 | 0 | 0 | 49 | 77/160 |
| 2022–2026 | 154 | 8 | 46 | 50 | 50 | 0 | 41 | 0 | 21/154 |
| All | 885 | 74 | 456 | 260 | 95 | 0 | 41 | 143 | 190/742 |

The median drawdown was identical across the three states at −37.2%. A stock could earn a high total return and visit the same trough as a much poorer entry. On 143 starts the price was already below the stated floor. Of the others, 190 subsequently crossed below it. The unusually broad range between projected outcomes through 2022 deserves particular scrutiny in this bank.

## 2008–2009 · A good warning with a broken growth rate

**The first eleven RICH calls all held.** Q4 FY2007 net revenue was negative $450 million against a positive $7,849 million a year earlier. The resulting −105.7% growth input has little meaning as a forecast. On [January 4, 2008](2008-01-04/analysis.json), the $49.30 stock had a BASE price of zero and a BEAR price of $3.96. The [outcome](2008-01-04/outcome.json) shows a two-year loss of 34.2%, with an 82.2% drawdown. The closest scenario to the $30.91 endpoint was BULL. In fact all eleven of these losses landed at BULL. A correct warning can coexist with poor scenario magnitudes and even a reversal in the order of the cases.

**How much did the price matter?** The first 37 dates were RICH. All lost money and lagged SPY. Then the September results arrived and MS closed at $22.55 on [September 18](2008-09-18/analysis.json), down from $37.23 six days earlier. With the annual EPS still $2.37, the multiple fell from 15.7× to 9.5×. The proxy also improved as Q3 entered. The following two observations help separate those effects.

On [October 10](2008-10-10/analysis.json) and [October 17](2008-10-17/analysis.json) the quarterly information, 2.50 proxy, $26.07 floor and $39.25 BASE were identical. One entry cost $9.68 and the other $19.24. Both closed near $25 two years later. Buying a week apart produced [170.4%](2008-10-10/outcome.json) and [33.1%](2008-10-17/outcome.json) total returns. Even the better entry suffered a 58.1% peak-to-trough drawdown. The lower entry price explains most of the return difference in this pair. Neither the BUY tier nor the floor measures the risk of financing a position through such a decline.

**A second repricing happened on paper.** The Q4 FY2008 release set the annual anchor at $1.54. The 18 starts on that release had a positive 36.5% median gain to the average price in year two yet lagged SPY by a median 26.8 points at the endpoint. The bank's November year-end had changed to December. The model kept the intervening month out of the annual EPS sequence.

The MSCI recast then cut the FY2008 anchor to $0.65. Compare [August 21](2009-08-21/analysis.json) and [August 28, 2009](2009-08-28/analysis.json). The stock moved just 18 cents, the proxy stayed at 1.80 and the multiple jumped from 19.3× to 45.4×. RICH held on both dates, with losses over 40%. The recast made the valuation look much more extreme while adding no distinction between these outcomes. A test on other financial firms could ask whether large multiple changes driven by a scope revision convey any information beyond the pre-revision price state.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 105 | -28.9 | -55.2 to +170.4 | -25.4 | -17.2 | -62.1 | 23 | 19 | 95 |
| CHEAP | 16 | 16 | +69.5 | +5.1 to +170.4 | +28.0 | +73.2 | -39.2 | 13 | 16 | 16 |
| FAIR | 2 | 2 | +66.0 | +63.9 to +68.0 | -3.4 | +58.8 | -36.1 | 2 | 1 | 0 |
| RICH | 87 | 87 | -33.4 | -55.2 to +63.8 | -32.9 | -24.1 | -63.5 | 8 | 2 | 79 |
| 2008 · RICH · AVOID | 37 | 37 | -33.7 | -40.7 to -21.1 | -19.8 | -32.9 | -80.7 | 0 | 0 | 37 |
| 2008 · CHEAP · BUY | 11 | 11 | +71.8 | +21.2 to +170.4 | +34.9 | +74.0 | -42.4 | 10 | 11 | 11 |
| 2008 · CHEAP · ACCUMULATE | 3 | 3 | +8.2 | +5.1 to +91.4 | +6.3 | +19.4 | -61.5 | 1 | 3 | 3 |
| 2008 · CHEAP · WATCHLIST | 1 | 1 | +65.6 | — | +20.6 | +67.3 | -36.1 | 1 | 1 | 1 |
| 2009 · FAIR · WATCHLIST | 2 | 2 | +66.0 | +63.9 to +68.0 | -3.4 | +58.8 | -36.1 | 2 | 1 | 0 |
| 2009 · RICH · AVOID | 50 | 50 | -21.6 | -55.2 to +63.8 | -61.7 | -8.9 | -39.8 | 8 | 2 | 42 |
| 2009 · CHEAP · WATCHLIST | 1 | 1 | +90.0 | — | +32.7 | +72.9 | -36.1 | 1 | 1 | 1 |

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2008-01-04](2008-01-04/analysis.json) · Q4 FY2007 · FY2007 $2.37 | 11 | 11 | -32.8 | -40.7 to -21.1 | -17.9 | -35.9 | -81.8 | 0 | 0 | 11 |
| [2008-03-20](2008-03-20/analysis.json) · Q1 FY2008 · FY2007 $2.37 | 13 | 13 | -35.9 | -40.4 to -26.6 | -23.5 | -35.3 | -81.7 | 0 | 0 | 13 |
| [2008-06-19](2008-06-19/analysis.json) · Q2 FY2008 · FY2007 $2.37 | 13 | 13 | -33.4 | -36.7 to -23.7 | -20.4 | -25.4 | -79.7 | 0 | 0 | 13 |
| [2008-09-18](2008-09-18/analysis.json) · Q3 FY2008 · FY2007 $2.37 | 13 | 13 | +67.2 | +5.1 to +170.4 | +23.2 | +73.6 | -51.3 | 10 | 13 | 13 |
| [2008-12-18](2008-12-18/analysis.json) · Q4 FY2008 · FY2008 $1.54 | 18 | 18 | +48.5 | +9.1 to +91.4 | -26.8 | +36.5 | -36.1 | 13 | 6 | 8 |
| [2009-04-23](2009-04-23/analysis.json) · Q1 FY2009 · FY2008 $1.54 | 13 | 13 | -14.2 | -24.1 to +22.5 | -64.0 | -6.0 | -36.1 | 0 | 0 | 13 |
| [2009-07-23](2009-07-23/analysis.json) · Q2 FY2009 · FY2008 $1.54 | 5 | 5 | -34.6 | -44.8 to -14.9 | -57.7 | -13.8 | -44.9 | 0 | 0 | 5 |
| [2009-08-28](2009-08-28/analysis.json) · Q2 FY2009 · FY2008 $0.65 | 8 | 8 | -49.5 | -54.4 to -40.8 | -65.5 | -18.5 | -60.7 | 0 | 0 | 8 |
| [2009-10-22](2009-10-22/analysis.json) · Q3 FY2009 · FY2008 $0.65 | 11 | 11 | -47.5 | -55.2 to -38.6 | -65.7 | -26.5 | -62.1 | 0 | 0 | 11 |

## 2010–2013 · The problem with the last eligible profit

**A weak annual anchor and a strong quarter pointed in different directions.** FY2009 was a loss, so the model carried the latest admissible FY2008 figure. The 2010 dates divided equally between RICH and FAIR. All 52 lost money, missed the hurdle and lagged SPY. All 52 also had a negative return to the average close in year two. The losses persisted across much of the holding period.

[July 22, 2010](2010-07-22/analysis.json) shows why the less cautious calls deserve attention. Net revenue was up 53% on the year and diluted quarterly EPS had recovered to $0.80 from a loss of $1.36. The proxy reached 3.40, while the $26.79 stock still traded at 30.4× the $0.88 annual figure. FAIR and ACCUMULATE permitted a much stronger recovery than the [subsequent path](2010-07-22/outcome.json) delivered. MS lost 50.8% in two years and trailed SPY by 80.2 points, the largest lag in the series. In a separate sample of recovering banks, it would be useful to distinguish a surge against a loss quarter from improvement against an already profitable comparison.

**The same earnings supported very different entry prices.** FY2010's $2.44 took over on January 21, 2011. The next 23 starts through June were CHEAP at a median 11.1×. None met the test. The 27 starts in the second half were also CHEAP, at a median 6.7×. Of these, 22 held. Median year-two average-price performance went from −35.7% to +41.5%. The crossing of calendar years then produced the opposite problem. All 52 starts in 2012 cleared the hurdle and beat SPY. Only two were CHEAP. As the earnings anchor fell to FY2011's $1.26 the stock looked expensive again even at depressed prices.

**The two-cent year.** The initial FY2012 continuing loss of $0.03 left the anchor at $1.26. The [January 25, 2013](2013-01-25/analysis.json) FAIR entry [earned 57.3%](2013-01-25/outcome.json). It beat SPY by 16.1 points, just outside the upper boundary. On [February 22, 2013](2013-02-22/analysis.json) the stock was FAIR at $23.58. After the 10-K revised the tax benefit, [March 1](2013-03-01/analysis.json) showed RICH at the lower price of $22.43. The proxy held at 3.35. P/E went from 18.7× to 1,121.5×, the floor from $12.60 to $0.20 and BASE from $26.14 to $0.48. The [second entry](2013-03-01/outcome.json) gained 62.2% in two years.

Across the 46 starts using $0.02 through January 10, 2014, all were RICH, 32 beat SPY and only 14 calls held. Median M12–24 was +35.8%. Forty-five landed at XBULL. That concentration reflects the distance between the three depressed cases and the remaining high-multiple case. It gives little reason to infer extraordinary operating execution.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2010–2013 | 209 | 209 | +44.5 | -50.9 to +158.9 | +9.9 | +30.6 | -41.6 | 109 | 113 | 69 |
| CHEAP | 53 | 53 | +24.5 | -24.9 to +140.9 | -10.5 | -7.5 | -48.3 | 25 | 24 | 25 |
| FAIR | 49 | 49 | -29.5 | -50.9 to +158.9 | -59.0 | -31.6 | -59.8 | 23 | 23 | 3 |
| RICH | 107 | 107 | +48.1 | -49.5 to +124.0 | +16.5 | +36.2 | -23.5 | 61 | 66 | 41 |
| 2010 · RICH · AVOID | 26 | 26 | -32.1 | -49.5 to -24.0 | -54.9 | -34.1 | -61.0 | 0 | 0 | 26 |
| 2010 · FAIR · BUY | 21 | 21 | -41.5 | -50.9 to -27.5 | -71.0 | -34.3 | -60.1 | 0 | 0 | 0 |
| 2010 · FAIR · ACCUMULATE | 5 | 5 | -47.4 | -50.8 to -37.4 | -76.2 | -40.1 | -60.1 | 0 | 0 | 0 |
| 2011 · RICH · AVOID | 2 | 2 | -28.9 | -29.4 to -28.4 | -47.5 | -41.6 | -60.1 | 0 | 0 | 2 |
| 2011 · CHEAP · BUY | 47 | 47 | +24.5 | -24.9 to +140.9 | -10.5 | -7.5 | -48.3 | 22 | 21 | 22 |
| 2011 · CHEAP · ACCUMULATE | 3 | 3 | -13.5 | -20.8 to -6.2 | -34.6 | -32.1 | -52.7 | 0 | 0 | 0 |
| 2012 · CHEAP · BUY | 2 | 2 | +94.7 | +88.0 to +101.4 | +47.8 | +59.6 | -41.6 | 2 | 2 | 2 |
| 2012 · RICH · AVOID | 32 | 32 | +92.8 | +44.5 to +124.0 | +53.5 | +70.4 | -16.5 | 32 | 32 | 0 |
| 2012 · FAIR · WATCHLIST | 14 | 14 | +129.2 | +94.6 to +149.4 | +80.8 | +107.8 | -16.5 | 14 | 14 | 0 |
| 2012 · FAIR · ACCUMULATE | 4 | 4 | +139.8 | +129.1 to +158.9 | +87.4 | +123.3 | -16.5 | 4 | 4 | 0 |
| 2013 · RICH · AVOID | 47 | 47 | +47.2 | +4.1 to +94.5 | +16.5 | +36.5 | -14.8 | 29 | 34 | 13 |
| 2013 · CHEAP · WATCHLIST | 1 | 1 | +58.4 | — | +17.6 | +47.0 | -16.5 | 1 | 1 | 1 |
| 2013 · FAIR · WATCHLIST | 5 | 5 | +56.6 | +46.4 to +58.4 | +14.5 | +41.6 | -16.5 | 5 | 5 | 3 |

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2010-01-08](2010-01-08/analysis.json) · Q3 FY2009 · FY2008 $0.65 | 2 | 2 | -46.7 | -49.5 to -43.9 | -63.4 | -31.5 | -61.1 | 0 | 0 | 2 |
| [2010-01-21](2010-01-21/analysis.json) · Q4 FY2009 · FY2008 $0.65 | 5 | 5 | -28.6 | -36.0 to -24.0 | -55.7 | -24.5 | -61.0 | 0 | 0 | 5 |
| [2010-02-26](2010-02-26/analysis.json) · Q4 FY2009 · FY2008 $0.88 | 8 | 8 | -34.8 | -40.7 to -25.2 | -59.0 | -34.1 | -61.0 | 0 | 0 | 8 |
| [2010-04-22](2010-04-22/analysis.json) · Q1 FY2010 · FY2008 $0.88 | 13 | 13 | -44.5 | -50.9 to -32.8 | -71.4 | -32.8 | -60.1 | 0 | 0 | 0 |
| [2010-07-22](2010-07-22/analysis.json) · Q2 FY2010 · FY2008 $0.88 | 13 | 13 | -40.4 | -50.8 to -27.5 | -74.2 | -38.1 | -60.1 | 0 | 0 | 0 |
| [2010-10-21](2010-10-21/analysis.json) · Q3 FY2010 · FY2008 $0.88 | 13 | 13 | -30.1 | -35.4 to -27.1 | -53.0 | -37.3 | -60.1 | 0 | 0 | 13 |
| [2011-01-21](2011-01-21/analysis.json) · Q4 FY2010 · FY2010 $2.44 | 13 | 13 | -19.1 | -24.9 to -14.7 | -40.6 | -39.4 | -57.1 | 0 | 0 | 0 |
| [2011-04-21](2011-04-21/analysis.json) · Q1 FY2011 · FY2010 $2.44 | 13 | 13 | +6.9 | -20.8 to +28.4 | -19.8 | -19.2 | -48.9 | 0 | 0 | 0 |
| [2011-07-22](2011-07-22/analysis.json) · Q2 FY2011 · FY2010 $2.44 | 13 | 13 | +63.9 | +17.2 to +102.4 | +19.9 | +34.9 | -41.6 | 11 | 10 | 11 |
| [2011-10-20](2011-10-20/analysis.json) · Q3 FY2011 · FY2010 $2.44 | 13 | 13 | +99.9 | +51.8 to +140.9 | +50.4 | +59.1 | -41.6 | 13 | 13 | 13 |
| [2012-01-20](2012-01-20/analysis.json) · Q4 FY2011 · FY2011 $1.26 | 13 | 13 | +63.4 | +44.5 to +83.8 | +25.0 | +42.4 | -41.6 | 13 | 13 | 0 |
| [2012-04-20](2012-04-20/analysis.json) · Q1 FY2012 · FY2011 $1.26 | 13 | 13 | +126.8 | +78.3 to +146.0 | +76.8 | +107.9 | -16.5 | 13 | 13 | 0 |
| [2012-07-20](2012-07-20/analysis.json) · Q2 FY2012 · FY2011 $1.26 | 13 | 13 | +122.1 | +93.2 to +158.9 | +80.0 | +104.0 | -16.5 | 13 | 13 | 0 |
| [2012-10-19](2012-10-19/analysis.json) · Q3 FY2012 · FY2011 $1.26 | 13 | 13 | +106.4 | +85.6 to +124.0 | +57.5 | +79.8 | -16.5 | 13 | 13 | 0 |
| [2013-01-18](2013-01-18/analysis.json) · Q4 FY2012 · FY2011 $1.26 | 6 | 6 | +57.0 | +46.4 to +58.4 | +15.2 | +41.9 | -16.5 | 6 | 6 | 4 |
| [2013-03-01](2013-03-01/analysis.json) · Q4 FY2012 · FY2012 $0.02 | 7 | 7 | +65.7 | +56.6 to +70.0 | +27.3 | +52.3 | -14.8 | 7 | 7 | 0 |
| [2013-04-19](2013-04-19/analysis.json) · Q1 FY2013 · FY2012 $0.02 | 13 | 13 | +60.9 | +48.1 to +81.5 | +26.3 | +43.5 | -14.8 | 13 | 13 | 0 |
| [2013-07-19](2013-07-19/analysis.json) · Q2 FY2013 · FY2012 $0.02 | 13 | 13 | +33.0 | +19.4 to +48.2 | +8.9 | +34.9 | -21.7 | 7 | 11 | 2 |
| [2013-10-18](2013-10-18/analysis.json) · Q3 FY2013 · FY2012 $0.02 | 12 | 12 | +12.7 | +4.1 to +23.3 | -8.4 | +17.9 | -23.5 | 0 | 1 | 11 |

## 2014–2017 · Settlement dates and the delayed effect of FY2012

The FHFA settlement reduced FY2013 continuing EPS from $1.43 to $1.38. The first three weeks on the original figure and the next 23 FAIR dates on the revised basis all missed their two-year test. Twenty of those 26 starts had a positive year-two average-price return and every one beat SPY over three years. Their poor anniversary coincided with the early 2016 weakness. A settlement explanation alone would have trouble accounting for the difference between horizons.

**The next settlement moved the call much more.** On [February 20, 2015](2015-02-20/analysis.json) a $36.74 close against $2.96 of FY2014 EPS meant CHEAP and BUY. The DOJ update cut EPS to $1.61. On [February 27](2015-02-27/analysis.json) $35.79 meant RICH and AVOID. The quarterly proxy was still 2.40. The detailed amended quarter first appears in the [March 6 observation](2015-03-06/analysis.json), when the proxy dropped to 1.80.

Both February entries experienced a 46.5% drawdown and negative M12–24 returns. The respective [29.3%](2015-02-20/outcome.json) and [31.9%](2015-02-27/outcome.json) two-year returns both beat SPY and missed the hurdle. The score therefore rewards CHEAP and penalizes RICH even though the second entry earned slightly more. This is a useful pair for checking that the date of the annual revision stays separate from the date of the revised quarterly detail.

**The percentage rebound still dominated the outer scenario.** On February 20 the best two-year EPS run from $0.02 to $2.96 implied growth above 1,100% a year. On February 27, even the revised $1.61 implied roughly 797% annual growth. The resulting XBULL values were $295,923 and $87,552. Both would be poor yardsticks for judging the risk of a position worth about $36.

A more informative comparison pairs consecutive years of almost identical reported profit. The 52 starts on FY2015's $2.91 were all CHEAP and BUY. At a median 9.7×, 42 met the test and median M12–24 was +80.2%. The 52 starts on FY2016's $2.92 cost a median 15.8×. None cleared the hurdle or beat SPY. Median M12–24 fell to −2.0%. All 104 landed at BASE. That shared label conceals one of the largest differences in realized performance in the study.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014–2017 | 208 | 208 | +14.4 | -21.8 to +138.8 | -8.3 | +6.4 | -37.2 | 65 | 92 | 108 |
| CHEAP | 93 | 93 | +43.7 | -7.8 to +138.8 | +12.2 | +32.3 | -26.9 | 52 | 57 | 57 |
| FAIR | 50 | 50 | -7.7 | -21.8 to +92.0 | -23.9 | +4.7 | -46.5 | 6 | 12 | 9 |
| RICH | 65 | 65 | +5.7 | -13.4 to +57.9 | -10.2 | -11.6 | -46.5 | 7 | 23 | 42 |
| 2014 · RICH · AVOID | 17 | 17 | -5.1 | -10.4 to +16.4 | -19.0 | -16.0 | -46.5 | 0 | 3 | 14 |
| 2014 · FAIR · WATCHLIST | 20 | 20 | -13.9 | -21.8 to -6.7 | -26.4 | +5.8 | -46.5 | 0 | 0 | 0 |
| 2014 · FAIR · ACCUMULATE | 6 | 6 | -13.8 | -18.9 to -8.9 | -24.1 | +16.9 | -43.2 | 0 | 0 | 0 |
| 2014 · RICH · WATCHLIST | 8 | 8 | +7.2 | -1.1 to +22.0 | -3.3 | -18.4 | -46.5 | 0 | 4 | 4 |
| 2015 · RICH · AVOID | 16 | 16 | +31.4 | +12.4 to +57.9 | +13.1 | -4.3 | -46.5 | 7 | 14 | 2 |
| 2015 · RICH · WATCHLIST | 9 | 9 | +17.8 | +12.7 to +29.1 | -3.1 | -2.7 | -46.5 | 0 | 2 | 7 |
| 2015 · CHEAP · BUY | 5 | 5 | +28.5 | +26.2 to +31.5 | +12.8 | -12.2 | -46.5 | 0 | 5 | 5 |
| 2015 · FAIR · WATCHLIST | 10 | 10 | +19.4 | +12.8 to +75.3 | +1.4 | -3.4 | -46.5 | 1 | 7 | 9 |
| 2015 · CHEAP · ACCUMULATE | 9 | 9 | +47.8 | +35.0 to +60.4 | +15.3 | +28.0 | -38.7 | 9 | 9 | 9 |
| 2015 · FAIR · AVOID | 4 | 4 | +68.3 | +61.8 to +70.0 | +32.8 | +41.8 | -34.5 | 4 | 4 | 0 |
| 2016 · FAIR · WATCHLIST | 1 | 1 | +92.0 | — | +44.4 | +63.1 | -23.8 | 1 | 1 | 0 |
| 2016 · CHEAP · WATCHLIST | 1 | 1 | +118.4 | — | +65.5 | +79.0 | -17.4 | 1 | 1 | 1 |
| 2016 · CHEAP · BUY | 50 | 50 | +84.3 | -7.8 to +138.8 | +50.3 | +82.2 | -20.7 | 42 | 42 | 42 |
| 2017 · CHEAP · BUY | 25 | 25 | +2.6 | -6.5 to +19.9 | -18.6 | +7.6 | -37.2 | 0 | 0 | 0 |
| 2017 · CHEAP · ACCUMULATE | 3 | 3 | +3.3 | +0.8 to +4.1 | -22.5 | -1.2 | -37.2 | 0 | 0 | 0 |
| 2017 · FAIR · WATCHLIST | 7 | 7 | -4.1 | -9.4 to +2.2 | -27.4 | -4.2 | -37.2 | 0 | 0 | 0 |
| 2017 · FAIR · AVOID | 2 | 2 | -2.9 | -7.6 to +1.8 | -26.4 | -7.2 | -37.2 | 0 | 0 | 0 |
| 2017 · RICH · AVOID | 15 | 15 | -0.9 | -13.4 to +5.7 | -23.4 | -13.9 | -37.2 | 0 | 0 | 15 |

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2014-01-10](2014-01-10/analysis.json) · Q3 FY2013 · FY2012 $0.02 | 1 | 1 | -6.5 | — | -15.0 | +14.2 | -30.0 | 0 | 0 | 1 |
| [2014-01-17](2014-01-17/analysis.json) · Q4 FY2013 · FY2013 $1.43 | 3 | 3 | -12.9 | -19.6 to -8.9 | -23.9 | +16.3 | -38.9 | 0 | 0 | 0 |
| [2014-02-07](2014-02-07/analysis.json) · Q4 FY2013 · FY2013 $1.38 | 10 | 10 | -15.3 | -18.9 to -11.8 | -27.1 | +10.5 | -46.5 | 0 | 0 | 0 |
| [2014-04-17](2014-04-17/analysis.json) · Q1 FY2014 · FY2013 $1.38 | 13 | 13 | -12.4 | -21.8 to -6.7 | -25.1 | +2.3 | -46.5 | 0 | 0 | 0 |
| [2014-07-18](2014-07-18/analysis.json) · Q2 FY2014 · FY2013 $1.38 | 13 | 13 | -5.3 | -10.4 to +2.3 | -19.7 | -13.7 | -46.5 | 0 | 0 | 13 |
| [2014-10-17](2014-10-17/analysis.json) · Q3 FY2014 · FY2013 $1.38 | 14 | 14 | +14.4 | -1.1 to +29.1 | +2.8 | -19.0 | -46.5 | 0 | 9 | 5 |
| [2015-01-21](2015-01-21/analysis.json) · Q4 FY2014 · FY2014 $2.96 | 5 | 5 | +28.5 | +26.2 to +31.5 | +12.8 | -12.2 | -46.5 | 0 | 5 | 5 |
| [2015-02-27](2015-02-27/analysis.json) · Q4 FY2014 · FY2014 $1.61 | 8 | 8 | +24.2 | +16.6 to +34.9 | +6.6 | -5.8 | -46.5 | 1 | 7 | 1 |
| [2015-04-21](2015-04-21/analysis.json) · Q1 FY2015 · FY2014 $1.61 | 13 | 13 | +17.2 | +12.7 to +22.6 | -2.9 | -3.7 | -46.5 | 0 | 4 | 13 |
| [2015-07-21](2015-07-21/analysis.json) · Q2 FY2015 · FY2014 $1.61 | 13 | 13 | +38.0 | +19.7 to +60.4 | +10.3 | +23.6 | -38.7 | 9 | 12 | 12 |
| [2015-10-20](2015-10-20/analysis.json) · Q3 FY2015 · FY2014 $1.61 | 13 | 13 | +61.8 | +46.1 to +118.4 | +30.7 | +36.1 | -38.6 | 13 | 13 | 1 |
| [2016-01-20](2016-01-20/analysis.json) · Q4 FY2015 · FY2015 $2.91 | 13 | 13 | +127.6 | +112.3 to +138.8 | +86.1 | +91.1 | -15.0 | 13 | 13 | 13 |
| [2016-04-19](2016-04-19/analysis.json) · Q1 FY2016 · FY2015 $2.91 | 13 | 13 | +102.7 | +78.1 to +120.2 | +66.8 | +90.9 | -15.2 | 13 | 13 | 13 |
| [2016-07-21](2016-07-21/analysis.json) · Q2 FY2016 · FY2015 $2.91 | 13 | 13 | +60.6 | +41.3 to +83.3 | +21.8 | +63.7 | -20.7 | 13 | 13 | 13 |
| [2016-10-20](2016-10-20/analysis.json) · Q3 FY2016 · FY2015 $2.91 | 13 | 13 | +9.7 | -7.8 to +46.9 | -16.7 | +21.7 | -26.9 | 3 | 3 | 3 |
| [2017-01-18](2017-01-18/analysis.json) · Q4 FY2016 · FY2016 $2.92 | 13 | 13 | +0.9 | -6.5 to +19.9 | -22.0 | +9.2 | -37.2 | 0 | 0 | 0 |
| [2017-04-20](2017-04-20/analysis.json) · Q1 FY2017 · FY2016 $2.92 | 13 | 13 | +4.8 | -0.0 to +16.8 | -16.0 | +6.3 | -37.2 | 0 | 0 | 0 |
| [2017-07-20](2017-07-20/analysis.json) · Q2 FY2017 · FY2016 $2.92 | 13 | 13 | -5.2 | -13.4 to +2.2 | -28.1 | -5.5 | -37.2 | 0 | 0 | 4 |
| [2017-10-18](2017-10-18/analysis.json) · Q3 FY2017 · FY2016 $2.92 | 11 | 11 | -0.1 | -8.4 to +5.7 | -23.1 | -15.9 | -37.2 | 0 | 0 | 11 |

## 2018–2021 · One recovery underlies 105 successful calls

**How much of the result comes from 2019 and 2020?** Of 189 CHEAP starts in these four years, 129 beat SPY. Every one of the 105 starts in the two middle years was CHEAP and beat SPY. The remaining 84 CHEAP starts in 2018 and 2021 produced only 24 wins against SPY, a median excess of −8.5 points and a median M12–24 of −5.5%. This division by calendar year illustrates concentration. It offers no way for a contemporary investor to identify the right years in advance.

The 44 CHEAP dates of 2018 used FY2017 earnings excluding discrete tax effects. Seven beat SPY at two years, 38 at three. The two-year comparison captured the 2020 decline for many of them. A negative M12–24 on 31 dates also shows that the stock often spent a substantial part of year two below the entry price.

**A profitable entry could still lose half its value from a subsequent high.** All 52 starts in 2019 shared a 51.6% drawdown. For the [January 18 start](2019-01-18/analysis.json), the $43.69 close was below the $46.10 floor. The [March 23, 2020 low](2019-01-18/outcome.json) of $27.81 followed a January high of $57.51. The stock then closed at $75.24 at the two-year endpoint. Adding $2.70 in cash gives +78.4%, against just +14.6% to the average close in year two.

Entering near that low changed both measures. On [March 20, 2020](2020-03-20/analysis.json), the close was $29.67, about six times FY2019 EPS. The [result](2020-03-20/outcome.json) was +232.6% with M12–24 of +219.8%, the kind of gain visible well before the final close. It landed at BASE because the model's $97.75 estimate was close to the realized $94.82.

The recovery raised the price investors paid on FY2020's $6.58 excluding integration costs. Of the 40 CHEAP starts in 2021, only six cleared the hurdle, 17 beat SPY and 24 had negative M12–24. The bank could carry a stronger earnings base and still offer weaker forward returns. A comparison with other dealers through the same shock would help distinguish market exposure from stock selection.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018–2021 | 209 | 209 | +50.3 | -41.8 to +232.6 | +29.4 | +21.4 | -37.2 | 117 | 131 | 140 |
| CHEAP | 189 | 189 | +68.4 | -41.8 to +232.6 | +34.6 | +25.1 | -51.6 | 117 | 129 | 129 |
| FAIR | 18 | 18 | -9.8 | -40.6 to +28.5 | -14.5 | -15.4 | -33.0 | 0 | 2 | 9 |
| RICH | 2 | 2 | +0.0 | -0.9 to +0.9 | -21.4 | -17.9 | -37.2 | 0 | 0 | 2 |
| 2018 · RICH · AVOID | 2 | 2 | +0.0 | -0.9 to +0.9 | -21.4 | -17.9 | -37.2 | 0 | 0 | 2 |
| 2018 · FAIR · WATCHLIST | 6 | 6 | -1.7 | -40.6 to +4.3 | -24.6 | -20.9 | -37.2 | 0 | 0 | 0 |
| 2018 · CHEAP · ACCUMULATE | 32 | 32 | +10.2 | -41.8 to +62.1 | -11.4 | -5.5 | -51.6 | 4 | 4 | 4 |
| 2018 · CHEAP · WATCHLIST | 9 | 9 | -19.4 | -32.3 to +5.8 | -32.0 | -16.4 | -51.6 | 0 | 0 | 0 |
| 2018 · CHEAP · BUY | 3 | 3 | +79.7 | +62.9 to +87.2 | +24.9 | +24.6 | -51.6 | 3 | 3 | 3 |
| 2019 · CHEAP · ACCUMULATE | 19 | 19 | +103.4 | +71.1 to +138.2 | +52.0 | +73.3 | -51.6 | 19 | 19 | 19 |
| 2019 · CHEAP · BUY | 33 | 33 | +112.9 | +68.4 to +167.8 | +63.0 | +52.7 | -51.6 | 33 | 33 | 33 |
| 2020 · CHEAP · ACCUMULATE | 10 | 10 | +62.8 | +43.2 to +106.1 | +42.5 | +54.1 | -33.0 | 10 | 10 | 10 |
| 2020 · CHEAP · BUY | 41 | 41 | +85.2 | +54.1 to +232.6 | +58.8 | +88.8 | -33.0 | 41 | 41 | 41 |
| 2020 · CHEAP · WATCHLIST | 2 | 2 | +32.6 | +31.4 to +33.9 | +26.4 | +27.5 | -33.0 | 1 | 2 | 2 |
| 2021 · FAIR · WATCHLIST | 12 | 12 | -10.6 | -15.3 to +28.5 | -12.7 | -13.3 | -33.0 | 0 | 2 | 9 |
| 2021 · CHEAP · BUY | 24 | 24 | +11.8 | -3.9 to +51.5 | +8.8 | +5.5 | -33.0 | 6 | 16 | 16 |
| 2021 · CHEAP · ACCUMULATE | 10 | 10 | -10.4 | -18.3 to +13.3 | -10.1 | -12.1 | -35.3 | 0 | 1 | 1 |
| 2021 · CHEAP · WATCHLIST | 6 | 6 | -8.7 | -26.3 to +5.7 | -12.1 | -11.2 | -33.0 | 0 | 0 | 0 |

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2018-01-05](2018-01-05/analysis.json) · Q3 FY2017 · FY2016 $2.92 | 2 | 2 | +0.0 | -0.9 to +0.9 | -21.4 | -17.9 | -37.2 | 0 | 0 | 2 |
| [2018-01-19](2018-01-19/analysis.json) · Q4 FY2017 · FY2017 $3.60 | 13 | 13 | -10.5 | -41.8 to +10.3 | -28.7 | -17.1 | -37.2 | 0 | 0 | 0 |
| [2018-04-19](2018-04-19/analysis.json) · Q1 FY2018 · FY2017 $3.60 | 13 | 13 | -7.6 | -24.0 to +9.9 | -23.3 | -13.3 | -51.6 | 0 | 0 | 0 |
| [2018-07-19](2018-07-19/analysis.json) · Q2 FY2018 · FY2017 $3.60 | 13 | 13 | +10.4 | +3.2 to +22.9 | -10.9 | -5.5 | -51.6 | 0 | 0 | 0 |
| [2018-10-17](2018-10-17/analysis.json) · Q3 FY2018 · FY2017 $3.60 | 13 | 13 | +46.2 | +13.3 to +88.7 | +10.0 | +10.8 | -51.6 | 9 | 9 | 9 |
| [2019-01-18](2019-01-18/analysis.json) · Q4 FY2018 · FY2018 $4.61 | 13 | 13 | +88.6 | +68.4 to +102.9 | +40.1 | +24.1 | -51.6 | 13 | 13 | 13 |
| [2019-04-18](2019-04-18/analysis.json) · Q1 FY2019 · FY2018 $4.61 | 13 | 13 | +107.1 | +71.1 to +130.4 | +57.8 | +51.2 | -51.6 | 13 | 13 | 13 |
| [2019-07-19](2019-07-19/analysis.json) · Q2 FY2019 · FY2018 $4.61 | 13 | 13 | +146.0 | +107.6 to +167.8 | +94.9 | +80.3 | -51.6 | 13 | 13 | 13 |
| [2019-10-18](2019-10-18/analysis.json) · Q3 FY2019 · FY2018 $4.61 | 13 | 13 | +106.4 | +95.0 to +139.5 | +55.3 | +76.6 | -51.6 | 13 | 13 | 13 |
| [2020-01-17](2020-01-17/analysis.json) · Q4 FY2019 · FY2019 $4.98 | 13 | 13 | +110.1 | +78.0 to +232.6 | +60.1 | +109.9 | -40.2 | 13 | 13 | 13 |
| [2020-04-17](2020-04-17/analysis.json) · Q1 FY2020 · FY2019 $4.98 | 13 | 13 | +105.1 | +62.5 to +133.3 | +64.9 | +115.7 | -27.7 | 13 | 13 | 13 |
| [2020-07-17](2020-07-17/analysis.json) · Q2 FY2020 · FY2019 $4.98 | 13 | 13 | +80.2 | +56.9 to +86.9 | +54.8 | +82.3 | -33.0 | 13 | 13 | 13 |
| [2020-10-16](2020-10-16/analysis.json) · Q3 FY2020 · FY2019 $4.98 | 14 | 14 | +49.9 | +23.1 to +81.2 | +37.5 | +38.0 | -33.0 | 11 | 14 | 12 |
| [2021-01-21](2021-01-21/analysis.json) · Q4 FY2020 · FY2020 $6.58 | 12 | 12 | +31.3 | +8.1 to +51.5 | +23.4 | +11.1 | -33.0 | 6 | 12 | 12 |
| [2021-04-16](2021-04-16/analysis.json) · Q1 FY2021 · FY2020 $6.58 | 13 | 13 | +1.1 | -3.9 to +19.3 | -3.3 | -1.6 | -33.0 | 0 | 5 | 5 |
| [2021-07-16](2021-07-16/analysis.json) · Q2 FY2021 · FY2020 $6.58 | 13 | 13 | -9.8 | -15.3 to +5.7 | -12.6 | -12.7 | -33.0 | 0 | 0 | 9 |
| [2021-10-15](2021-10-15/analysis.json) · Q3 FY2021 · FY2020 $6.58 | 12 | 12 | -12.4 | -26.3 to +1.3 | -14.1 | -12.5 | -35.3 | 0 | 0 | 0 |

## 2022–2026 · A peak earnings anchor gave way to a recovery the model missed

All 52 starts in 2022 were CHEAP. The model spent most of the year using $8.22 of FY2021 earnings excluding integration expenses. Twenty-three starts cleared the hurdle, only three beat SPY and the median return to the average close in year two was +4.5%. At three years, 51 beat SPY. A claim that these entries offered a durable advantage over the index depends heavily on the exit convention.

The [March 4, 2022 case](2022-03-04/analysis.json) illustrates another limit of the nearest-price convention. The [exit](2022-03-04/outcome.json) was $90.04, just 16.5 cents above the midpoint of the $66.82 BEAR and $112.93 BASE prices. That gives it a BASE landing. It was still nearly $23 from either projection, and a gain of 11.6% including cash lagged SPY by 9.9 points. A small change to either projection could alter that landing with no change in the investor's return.

**Two January observations show how the score can flip while the relative result barely moves.** On [January 13, 2023](2023-01-13/analysis.json), MS at $91.66 was CHEAP on $8.22. The [January 18 observation](2023-01-18/analysis.json) brought in $6.36 of FY2022 earnings, a 12.2% fall in quarterly net revenue and a weaker proxy. At $96.58 the multiple had risen from 11.2× to 15.2×. The call became RICH. The change of fiscal year also removed FY2012 from the rolling history. XBULL fell from nearly $13,000 to about $263. With so many changes at once, the pair cannot isolate the effect of removing FY2012.

The two entries respectively [earned 42.7%](2023-01-13/outcome.json) and [49.8%](2023-01-18/outcome.json), both about six points behind SPY. One call held and the other failed. Across the 52 dates using $6.36, median M12–24 reached +39.9% and even the lowest such reading was positive. The improving path was already visible before the eventual exit.

**Every completed 2024 start beat SPY.** The 50 RICH and AVOID calls returned a median of +109.7%, with M12–24 of +70.2%. On [January 17](2024-01-17/analysis.json), MS traded at $84.41 on FY2023 EPS of $5.18. Expense growth exceeded quarterly revenue growth by 8.3 points. The $65.69 BASE sat well below spot. The [two-year price](2024-01-17/outcome.json) of $189.09 exceeded even the $170.57 XBULL, before $7.40 of cash. Forty-one of the 50 endpoints exceeded all four scenario prices. This repeated miss coincided with a much narrower scenario range after the two-cent year left the history.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022–2026 | 258 | 154 | +57.8 | -11.8 to +146.1 | +17.6 | +38.3 | -29.2 | 121 | 90 | 30 |
| CHEAP | 57 | 56 | +29.4 | -11.8 to +146.1 | -8.6 | +5.8 | -30.2 | 27 | 5 | 27 |
| FAIR | 25 | 19 | +81.0 | +49.3 to +128.9 | +36.2 | +43.2 | -29.2 | 19 | 19 | 1 |
| RICH | 176 | 79 | +87.5 | +26.8 to +140.1 | +53.2 | +61.8 | -29.2 | 75 | 66 | 2 |
| 2022 · CHEAP · WATCHLIST | 1 | 1 | -4.4 | — | -7.6 | -16.9 | -35.3 | 0 | 0 | 0 |
| 2022 · CHEAP · ACCUMULATE | 1 | 1 | -3.0 | — | -8.4 | -12.5 | -35.3 | 0 | 0 | 0 |
| 2022 · CHEAP · BUY | 50 | 50 | +28.0 | -11.8 to +57.9 | -9.3 | +5.3 | -30.2 | 23 | 3 | 23 |
| 2023 · CHEAP · BUY | 2 | 2 | +48.7 | +42.7 to +54.7 | -4.4 | +14.7 | -30.2 | 2 | 0 | 2 |
| 2023 · RICH · AVOID | 13 | 13 | +48.1 | +28.4 to +102.5 | -3.0 | +11.4 | -29.2 | 12 | 5 | 1 |
| 2023 · RICH · WATCHLIST | 16 | 16 | +62.1 | +26.8 to +101.7 | +19.9 | +35.5 | -29.2 | 14 | 11 | 1 |
| 2023 · FAIR · WATCHLIST | 16 | 16 | +74.7 | +49.3 to +123.9 | +32.3 | +40.5 | -29.2 | 16 | 16 | 1 |
| 2023 · FAIR · ACCUMULATE | 3 | 3 | +124.3 | +108.7 to +128.9 | +63.8 | +77.2 | -29.2 | 3 | 3 | 0 |
| 2023 · CHEAP · ACCUMULATE | 2 | 2 | +136.8 | +127.5 to +146.1 | +72.1 | +86.7 | -29.2 | 2 | 2 | 2 |
| 2024 · RICH · AVOID | 52 | 50 | +109.7 | +29.1 to +140.1 | +67.4 | +70.2 | -29.2 | 49 | 50 | 0 |
| 2025 · RICH · AVOID | 45 | 0 | — | — | — | — | — | — | — | — |
| 2025 · FAIR · WATCHLIST | 6 | 0 | — | — | — | — | — | — | — | — |
| 2025 · CHEAP · ACCUMULATE | 1 | 0 | — | — | — | — | — | — | — | — |
| 2026 · RICH · AVOID | 50 | 0 | — | — | — | — | — | — | — | — |

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2022-01-07](2022-01-07/analysis.json) · Q3 FY2021 · FY2020 $6.58 | 2 | 2 | -3.7 | -4.4 to -3.0 | -8.0 | -14.7 | -35.3 | 0 | 0 | 0 |
| [2022-01-20](2022-01-20/analysis.json) · Q4 FY2021 · FY2021 $8.22 | 12 | 12 | -1.1 | -11.8 to +18.4 | -19.0 | -10.2 | -30.2 | 0 | 0 | 0 |
| [2022-04-14](2022-04-14/analysis.json) · Q1 FY2022 · FY2021 $8.22 | 13 | 13 | +30.4 | +9.2 to +42.0 | -8.2 | +6.6 | -30.2 | 6 | 0 | 6 |
| [2022-07-15](2022-07-15/analysis.json) · Q2 FY2022 · FY2021 $8.22 | 13 | 13 | +27.6 | +10.7 to +44.8 | -16.1 | +4.0 | -30.2 | 5 | 0 | 5 |
| [2022-10-14](2022-10-14/analysis.json) · Q3 FY2022 · FY2021 $8.22 | 14 | 14 | +54.5 | +42.7 to +57.9 | -2.1 | +13.4 | -30.2 | 14 | 3 | 14 |
| [2023-01-18](2023-01-18/analysis.json) · Q4 FY2022 · FY2022 $6.36 | 13 | 13 | +44.9 | +26.8 to +56.3 | -3.4 | +11.4 | -29.2 | 11 | 2 | 1 |
| [2023-04-20](2023-04-20/analysis.json) · Q1 FY2023 · FY2022 $6.36 | 13 | 13 | +61.3 | +28.4 to +81.0 | +18.6 | +37.5 | -29.2 | 12 | 11 | 2 |
| [2023-07-19](2023-07-19/analysis.json) · Q2 FY2023 · FY2022 $6.36 | 13 | 13 | +83.9 | +58.8 to +108.7 | +35.0 | +47.1 | -29.2 | 13 | 13 | 0 |
| [2023-10-19](2023-10-19/analysis.json) · Q3 FY2023 · FY2022 $6.36 | 13 | 13 | +116.4 | +100.9 to +146.1 | +66.1 | +70.1 | -29.2 | 13 | 13 | 2 |
| [2024-01-17](2024-01-17/analysis.json) · Q4 FY2023 · FY2023 $5.18 | 13 | 13 | +101.4 | +76.2 to +132.8 | +64.7 | +70.6 | -29.2 | 13 | 13 | 0 |
| [2024-04-17](2024-04-17/analysis.json) · Q1 FY2024 · FY2023 $5.18 | 13 | 13 | +120.5 | +99.8 to +140.1 | +74.3 | +69.9 | -29.2 | 13 | 13 | 0 |
| [2024-07-17](2024-07-17/analysis.json) · Q2 FY2024 · FY2023 $5.18 | 13 | 13 | +114.9 | +79.2 to +136.8 | +75.8 | +78.8 | -29.2 | 13 | 13 | 0 |
| [2024-10-17](2024-10-17/analysis.json) · Q3 FY2024 · FY2023 $5.18 | 13 | 9 | +46.4 | +29.1 to +64.7 | +17.0 | +47.3 | -29.2 | 8 | 9 | 0 |
| [2025-01-17](2025-01-17/analysis.json) · Q4 FY2024 · FY2024 $7.95 | 12 | 0 | — | — | — | — | — | — | — | — |
| [2025-04-11](2025-04-11/analysis.json) · Q1 FY2025 · FY2024 $7.95 | 14 | 0 | — | — | — | — | — | — | — | — |
| [2025-07-17](2025-07-17/analysis.json) · Q2 FY2025 · FY2024 $7.95 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2025-10-16](2025-10-16/analysis.json) · Q3 FY2025 · FY2024 $7.95 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2026-01-16](2026-01-16/analysis.json) · Q4 FY2025 · FY2025 $10.21 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2026-04-16](2026-04-16/analysis.json) · Q1 FY2026 · FY2025 $10.21 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2026-07-16](2026-07-16/analysis.json) · Q2 FY2026 · FY2025 $10.21 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2026-10-15](2026-10-15/analysis.json) · Q3 FY2026 · FY2025 $10.21 | 6 | 0 | — | — | — | — | — | — | — | — |
| [2026-11-27](2026-11-27/analysis.json) · Q3 FY2026 · FY2025 $10.14 | 3 | 0 | — | — | — | — | — | — | — | — |

## How much the treatment of FY2012 matters

The [valuation checks](../../../retro/financial_checks.md) rerun the model without reading outcomes. On March 1, 2013, omitting the two-cent year would have left $1.26 as the anchor and $12.60 as the floor. Using the filing's $1.64 excluding the debt valuation adjustment would have put the floor at $16.40. Both replayed classifications are CHEAP. The legacy tiers differ, WATCHLIST on the older earnings and ACCUMULATE on the adjusted figure. A positive earnings figure close to zero can therefore matter more than the quarter's operating signals.

Across the series, omitting the year changes 118 states while substituting the issuer's figure changes 192. These totals count all affected starts, including those for which FY2012 remained in the rolling history after more recent earnings had replaced it as the anchor. The replay measures dependence on an accounting decision. It supplies no justification for selecting an alternative on the basis of its subsequent returns.

## Which starts can be scored?

The market series ends on December 16, 2026. Each horizon includes every start for which that much time has elapsed. Changes down the table reflect both horizon and sample composition.

| Horizon | First start | Last start | N | TR % | vs SPY pp | Clear | Beat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 6m | 2008-01-04 | 2026-06-12 | 963 | +7.6 | +0.3 | 493 | 485 |
| 1y | 2008-01-04 | 2025-12-12 | 937 | +16.6 | +2.0 | 480 | 495 |
| 2y | 2008-01-04 | 2024-12-13 | 885 | +29.1 | +0.5 | 435 | 445 |
| 3y | 2008-01-04 | 2023-12-15 | 833 | +45.2 | +6.6 | 367 | 459 |

The 104 starts after December 13, 2024 have no two-year result. Each appears once below at its longest elapsed horizon. The first and last dates bound each group, which can include gaps. A partial high, low or average in an outcome file counts toward none of the two-year tests.

| Longest horizon · state | First start | Last start | N | TR % | vs SPY pp | Clear | Beat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1y · CHEAP | 2025-04-04 | 2025-04-04 | 1 | +70.0 | +38.8 | 1 | 1 |
| 1y · FAIR | 2025-03-07 | 2025-04-17 | 6 | +39.2 | +23.4 | 6 | 6 |
| 1y · RICH | 2024-12-20 | 2025-12-12 | 45 | +46.5 | +25.0 | 39 | 40 |
| 6m · RICH | 2025-12-19 | 2026-06-12 | 26 | +17.1 | +7.6 | 17 | 15 |
| None · RICH | 2026-06-18 | 2026-12-11 | 26 | — | — | — | — |

The single later CHEAP start, [April 4, 2025](2025-04-04/outcome.json), gained 70.0% over one year. The 45 RICH starts with that same maximum horizon gained a median 46.5%. Both observations remain open at two years. The [November 27, 2026](2026-11-27/analysis.json) revision of FY2025 EPS from $10.21 to $10.14 has no six-month result. The revised basis belongs in the dated model only from its publication.

## How much independent history is there?

Start with the first observation of the indicated year, take the next observation strictly after its two-year closing date and repeat. These are two illustrations of sensitivity to the starting week. Each row avoids overlapping two-year windows internally. The rows overlap each other. Neither is a backtested portfolio.

| First year | Entry dates | N | TR % | vs SPY pp | M12–24 % | Held |
| --- | --- | --- | --- | --- | --- | --- |
| 2008 | 2008-01-04, 2010-01-08, 2012-01-13, 2014-01-17, 2016-01-20, 2018-01-26, 2020-01-31, 2022-02-04, 2024-02-09 | 9 | -1.1 | -17.9 | +6.5 | 5 |
| 2009 | 2009-01-02, 2011-01-07, 2013-01-11, 2015-01-16, 2017-01-18, 2019-01-25, 2021-01-29, 2023-02-03 | 8 | +48.2 | +18.0 | +16.3 | 3 |

Moving the first entry forward one year takes median excess from −17.9 to +18.0 points. Eight or nine disjoint observations are thin evidence for a dependable stock-selection effect. The historical profile treated MS as DURABLE at risk 2. The later CYCLICAL profile recorded in the outcomes is descriptive only. Neither assessment resolves whether earnings near zero are meaningful inputs to a compound growth estimate.

A useful independent test would identify profitable banks whose preceding annual EPS crossed zero through a filing revision, record the remaining width of their scenario ranges and follow subsequent revisions and prices separately. It would also need ordinary profitable years as controls. Here one tax revision, one settlement sequence and one pandemic recovery recur in hundreds of windows. Those windows cannot settle that question.

### Reproduction

Run `python3 retro/tools/financial_findings.py MS` from the repository root to print all tables in order. Add `--check` to compare them with this file. The [script](../../../retro/tools/financial_findings.py) reads saved analyses, model literals and outcome files. The [weekly series](SERIES.md) links individual observations. The dated examples and proposed tests are hindsight. Keep them out of the facts, builders, engines and rules of every ticker.
