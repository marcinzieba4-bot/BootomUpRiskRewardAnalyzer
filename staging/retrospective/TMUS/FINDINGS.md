# T-Mobile US (TMUS) retrospective findings, 2008–2026

**Hindsight only.** T-Mobile’s earnings recovery showed up in quarterly reports months before it reached the annual figure used to value the stock. By [October 26, 2023](2023-10-26/report.txt) the last four reported quarters added to $6.44 a share. The model still valued TMUS on $2.41 and called it RICH at $142.86. That entry [earned 56.7% in two years](2023-10-26/outcome.json). When FY2023 results finally lifted the annual figure to $6.93 on [January 26, 2024](2024-01-26/report.txt), the model called the higher price of $162.16 CHEAP. The [return was 19.9%](2024-01-26/outcome.json), 25.2 points behind SPY.

The two dates capture a persistent problem with valuation during the Sprint integration. From July 2021 through January 2024 the model gave 130 consecutive RICH readings. Only 18 met the two-year test. Yet the same warning proved useful in late 2024, when price rose against unchanged annual earnings. All nine completed RICH starts from October 18 onward lost between 24.6% and 31.9%, including cash dividends.

## How often did a constant CHEAP call succeed?

[Across 461 completed starts](DIAGNOSTICS.md), an unconditional CHEAP call passed 328 times, compared with 224 for the model. From 2018 through 2021 the difference was only ten. Among the 154 completed starts from 2022 onward it was 74. That period is also where the relationship between Ratio B and subsequent total return reversed. Its Spearman correlation changed from −0.807 in 2018–21 to +0.564 in the later group. The weakest modeled asymmetry coincided with recovering profits.

Using the latest four published quarterly earnings figures gained 52 calls and lost 31. Of those 21 net gains, 15 came from 2018–21. On the 17 first entries into the original price states it gained three and lost two. Treat that one-call advantage cautiously. The quarterly sum also combines different share counts and can include nonrecurring charges. Shortening multiple history alone cost 21 weekly passes, including nine losses and no gains among completed 2022–26 starts.

## What counts as a successful call

The [weekly series](SERIES.md) covers 565 starts from February 18, 2016 through December 11, 2026. The [filing chronology](../../../retro/generators/tmus/README.md) explains the 424 missing weeks and the [dated ledger](../../../retro/facts/TMUS.json) records the inputs. The weekly start is the first trading day after a release’s eligible date within the same week, or the week’s last session if there is no such day. EDGAR filings accepted at or after 4 p.m. Eastern enter on the next trading day. This can lag a press wire. The 45 earnings releases include Q3 2015 for the initial sequential comparison, leaving 44 distinct quarterly reports at entry.

The house rates the business DURABLE with substitution risk 2 out of 5 throughout. Streaming still requires a network connection. Competition for customers and debt commitments matter to the profitability of providing it. The operating score, called the proxy, assigns 20% each to growth in service revenue and in total sales. Changes in phone churn, the service cost ratio and operating margin each receive 15%, as does the substitution assessment. The [price state](../../../scripts/quality_classify.py) also considers valuation, a conservative return and the gap between the adjusted score and the score needed to support a 15% annual return. The legacy tier uses only Ratio B, the downside to BEAR divided by the upside to BULL. It assigns an infinite ratio if BULL offers no upside. Its BUY and AVOID labels have no separate outcome test.

**All** counts weekly starts. **2y** counts those with a two-year endpoint through December 18, 2026. The figures for performance are medians, with the full range for total return (**TR**). Both TMUS and SPY returns include cash dividends with ex-dates after entry through the exit, without reinvestment. Excess is the difference from SPY’s total return in percentage points. **M12–24** is the price return to the mean daily close after month 12 through month 24, excluding cash. **DD** is the largest decline from a running closing high starting at entry. Dashes mark missing data or a range with only one observation.

| Start | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 0 | 0 | — | — | — | — | — | — | — | — |
| 2010–2013 | 0 | 0 | — | — | — | — | — | — | — | — |
| 2014–2017 | 98 | 98 | +28.9 | +6.7 to +75.4 | +0.9 | +18.3 | -19.0 | 38 | 51 | 33 |
| 2018–2021 | 209 | 209 | +39.1 | -9.6 to +110.3 | +11.1 | +32.7 | -26.0 | 117 | 150 | 163 |
| 2022–2026 | 258 | 154 | +36.7 | -31.9 to +95.3 | -0.1 | +30.2 | -19.0 | 90 | 76 | 28 |
| All | 565 | 461 | +34.4 | -31.9 to +110.3 | +4.8 | +28.3 | -26.0 | 245 | 277 | 224 |
| CHEAP | 309 | 218 | +34.1 | -5.0 to +110.3 | +3.8 | +33.4 | -26.0 | 113 | 127 | 150 |
| FAIR | 64 | 52 | +14.2 | -26.7 to +84.4 | +3.4 | +9.5 | -32.0 | 12 | 30 | 31 |
| RICH | 192 | 191 | +39.9 | -31.9 to +95.3 | +5.6 | +29.8 | -19.0 | 120 | 120 | 43 |

**Clear** counts returns at least as high as the compounded 15% annual hurdle, recorded as 32.2% over two years. **Beat** requires strictly positive excess. **Held** applies the saved, separately rounded tests. CHEAP needs either success. RICH needs a miss on the hurdle and a strict lag against SPY. FAIR needs an excess within 15 points of zero, inclusive. The [April 5, 2024](2024-04-05/outcome.json) CHEAP start earned 29.3% with excess rounded to zero, missing both tests.

| State | 2y | Both | Hurdle only | SPY only | Neither | TR < 0 | M12–24 < 0 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 218 | 90 | 23 | 37 | 68 | 3 | 8 |
| FAIR | 52 | 12 | 0 | 18 | 22 | 17 | 13 |
| RICH | 191 | 92 | 28 | 28 | 43 | 14 | 11 |
| All | 461 | 194 | 51 | 83 | 133 | 34 | 32 |

Applying a common test changes the comparison. At least one investment goal was met on **148 of 191 RICH starts** (77.5%) and **150 of 218 CHEAP starts** (68.8%). CHEAP did have fewer outright losses. Of its 68 misses, 65 still made money. The historical mix matters here. Of 104 starts still awaiting two years, 91 are CHEAP and only one is RICH.

## Why the nearest scenario can mislead

The scenarios compound annual EPS for two years and apply the stock’s own P/E percentiles over up to a decade. BEAR takes the worst consecutive annual change capped at zero growth and the 10th percentile multiple. BASE uses the latest quarter’s year-over-year change in consolidated sales, adjusts for historical dilution or repurchases and applies the median multiple. T-Mobile’s Adjusted EBITDA guidance supplies no comparable sales or margin forecast. The conservative case reduces BASE growth by two points with a minimum of zero growth, rounds the median multiple down and includes projected dividends. BULL uses the long-run EPS growth rate, at least BASE, and the 75th percentile multiple. XBULL uses the best two-year growth rate, at least BULL, and the 90th percentile multiple.

| Start | 2y | BEAR | BASE | BULL | XBULL | Below all | Above all | Below EPP at entry | Fell through |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0/0 |
| 2010–2013 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0/0 |
| 2014–2017 | 98 | 0 | 46 | 2 | 50 | 0 | 45 | 0 | 0/98 |
| 2018–2021 | 209 | 26 | 160 | 23 | 0 | 0 | 0 | 1 | 6/208 |
| 2022–2026 | 154 | 0 | 47 | 103 | 4 | 0 | 0 | 0 | 10/154 |
| All | 461 | 26 | 253 | 128 | 54 | 0 | 45 | 1 | 16/460 |

The landing is the closest projected price to the terminal close, excluding dividends. Below and above count endpoints outside the whole range separately. **Every BULL or XBULL landing came from a RICH entry. Every BEAR landing came from a CHEAP entry that made money.** Changes in the spacing of the scenarios help explain this reversal. Even among 253 BASE landings, just 45 closes were within 10% of the projected BASE price. The largest gain and the largest loss in the study both landed at BASE.

The earnings power floor (**EPP**) multiplies the carried EPS by the median of annual P/E lows, rounding that multiple down. **Fell through** counts starts at or above the floor that later closed strictly below the original estimate. All 16 breaches cluster around two declines. Six paths shared the $74.32 low on March 18, 2020. The other ten reached lows in October 2026. The first group shared a $76.38 floor and the second a $159.39 floor. The pending paths below show how much this count depends on the cutoff.

## 2008–2009 · Operating history before a listed share

No TMUS common stock traded in either year. The 105 requested weeks have no valid entry price. FY2009 service revenue, total sales and operating profit appear in later comparative statements. Those amounts help set the operating thresholds once the company qualifies. A return starting in 2009 would require a security that the accounting history cannot supply.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 0 | 0 | — | — | — | — | — | — | — | — |

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## 2010–2013 · The issuer identifier spans two different investments

Operating income went from $2.705 billion in 2010 to losses of $4.279 billion in 2011 and $6.397 billion in 2012. Impairments helped widen the historical range of margins. The phone churn series begins only in 2012. Its three annual changes through 2015 are a thin basis for judging retention. The model froze its operating thresholds in February 2016 using annual changes then available. Operating margin could fall 40 basis points and still score BULL. In the 44 distinct quarterly reports, 29 margin changes scored BULL and 15 scored BASE. Neither extreme ever registered, even with changes ranging from −940 to +1,616 basis points.

The [2013 Form 10-K](https://www.sec.gov/Archives/edgar/data/1283699/000128369914000012/tmus12312013form10k.htm) identifies private T-Mobile USA as the accounting acquirer in the reverse acquisition. The listed issuer’s identifier also covers MetroPCS. TMUS began trading on May 1, 2013. The builder excludes earlier MetroPCS prices from every market statistic. After listing, investors still lacked an eligible full year of combined earnings. All 209 weeks remain empty.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2010–2013 | 0 | 0 | — | — | — | — | — | — | — | — |

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## 2014–2017 · One annual change takes BULL from $63 to $327

**2014 and 2015.** The February 2014 filing showed $0.05 of FY2013 diluted EPS. Integration, transaction and restructuring charges of $162 million exceeded $51 million of pretax income. The [February 2015 filing](https://www.sec.gov/Archives/edgar/data/1283699/000128369915000010/tmus12312014form10-k.htm) showed FY2014 EPS of $0.30 with an $840 million spectrum gain against $413 million of pretax income. Neither year had a qualifying adjusted EPS. The October 2015 move to Nasdaq continued the same security. The first 110 weeks of this period lack a qualifying annual figure.

**2016.** FY2015’s $0.82 became eligible February 17. On [February 18](2016-02-18/analysis.json), the $36.63 close represented 44.7 times earnings. Service revenue grew 11.69% and postpaid phone churn fell 27 basis points. Total revenue grew only 1.14%. With no annual change in shares or EPS yet measurable, BASE, BULL and XBULL all used the same $0.84 of projected earnings. Even XBULL at $41.58 fell short of the $48.44 hurdle price. The [two-year close](2016-02-18/outcome.json) was $60.06.

All ten entries on the first report beat SPY and the hurdle. Every one was RICH. The warning worked better toward year-end as the price rose. The Q3 2016 report covered ten starts that year and another six in early 2017. Twelve of the 16 warnings held. All 45 above-range closes in the entire study belong to the 52 starts using $0.82.

**2017.** Compare [February 10](2017-02-10/analysis.json) and [February 15](2017-02-15/analysis.json). Price fell from $62.39 to $61.30. The operating score eased from 2.70 to 2.55. FY2016 EPS of $1.69 gave the model its first growth rate, 106.1%. Repeating that gain twice produced $7.18 of BULL earnings. Even as the BULL multiple fell from 55.5× to 45.6×, its price jumped from $63.27 to $327.41. Ratio B fell from 34.00 to 0.08 and RICH became CHEAP.

The [first entry](2017-02-10/outcome.json) gained 9.6% and the [second](2017-02-15/outcome.json) gained 17.5%. Both lagged SPY. The ten starts using Q4 2016 all failed the new CHEAP test. Only one of the next twelve passed. By the Q2 and Q3 reports, 16 of 24 remaining 2017 starts passed, mostly through relative performance. A low Ratio B could persist for months because one exceptional growth rate made the upside enormous.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014–2017 | 98 | 98 | +28.9 | +6.7 to +75.4 | +0.9 | +18.3 | -19.0 | 38 | 51 | 33 |
| CHEAP | 46 | 46 | +21.6 | +7.0 to +42.5 | -1.9 | +11.8 | -15.4 | 4 | 17 | 17 |
| RICH | 52 | 52 | +39.0 | +6.7 to +75.4 | +4.7 | +33.9 | -19.0 | 34 | 34 | 16 |
| 2016 · RICH · WATCHLIST | 8 | 8 | +45.8 | +36.5 to +75.4 | +6.5 | +51.3 | -19.0 | 8 | 7 | 0 |
| 2016 · RICH · AVOID | 36 | 36 | +39.3 | +6.7 to +72.8 | +4.9 | +32.8 | -19.0 | 24 | 23 | 12 |
| 2016 · RICH · ACCUMULATE | 2 | 2 | +53.8 | +45.0 to +62.5 | +20.9 | +58.0 | -19.0 | 2 | 2 | 0 |
| 2017 · RICH · AVOID | 6 | 6 | +12.9 | +9.6 to +20.7 | -9.1 | +5.0 | -19.0 | 0 | 2 | 4 |
| 2017 · CHEAP · BUY | 46 | 46 | +21.6 | +7.0 to +42.5 | -1.9 | +11.8 | -15.4 | 4 | 17 | 17 |

The linked quarter rows group consecutive weeks sharing a report and annual EPS within each period. A report that crosses a period boundary appears on both sides. The year in the EPS column identifies the historical earnings carried into the estimate.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2016-02-18](2016-02-18/analysis.json) · Q4 2015 · FY2015 $0.82 | 10 | 10 | +61.9 | +54.1 to +75.4 | +24.1 | +64.9 | -19.0 | 10 | 10 | 0 |
| [2016-04-27](2016-04-27/analysis.json) · Q1 2016 · FY2015 $0.82 | 13 | 13 | +38.9 | +30.3 to +62.5 | +4.9 | +46.8 | -19.0 | 11 | 9 | 2 |
| [2016-07-28](2016-07-28/analysis.json) · Q2 2016 · FY2015 $0.82 | 13 | 13 | +44.2 | +28.8 to +51.5 | +6.3 | +32.5 | -19.0 | 11 | 11 | 2 |
| [2016-10-25](2016-10-25/analysis.json) · Q3 2016 · FY2015 $0.82 | 16 | 16 | +17.4 | +6.7 to +38.8 | -4.2 | +11.2 | -19.0 | 2 | 4 | 12 |
| [2017-02-15](2017-02-15/analysis.json) · Q4 2016 · FY2016 $1.69 | 10 | 10 | +14.4 | +7.0 to +17.7 | -9.8 | +2.0 | -19.0 | 0 | 0 | 0 |
| [2017-04-26](2017-04-26/analysis.json) · Q1 2017 · FY2016 $1.69 | 12 | 12 | +16.7 | +7.5 to +29.7 | -6.5 | +4.0 | -17.2 | 0 | 1 | 1 |
| [2017-07-21](2017-07-21/analysis.json) · Q2 2017 · FY2016 $1.69 | 14 | 14 | +25.4 | +20.0 to +36.4 | +1.6 | +13.3 | -15.4 | 2 | 9 | 9 |
| [2017-10-24](2017-10-24/analysis.json) · Q3 2017 · FY2016 $1.69 | 10 | 10 | +28.2 | +20.4 to +42.5 | +4.5 | +19.9 | -15.3 | 2 | 7 | 7 |

## 2018–2021 · Sprint enters sales, earnings and the comparison year at different dates

**2018.** The [January 26 model](2018-01-26/model.py) incorporates the reclassification of installment interest into revenue. The revision raised FY2015 sales from $32.053 billion to $32.467 billion and FY2016 sales from $37.242 billion to $37.490 billion. The [February 9 snapshot](2018-02-09/report.txt) used the issuer’s FY2017 figure of $2.29 excluding tax changes, spectrum gains and hurricane effects. GAAP EPS was $5.20. All 52 starts carrying that $2.29 through February 1, 2019 beat SPY. All 41 CHEAP calls held and all 11 FAIR calls failed on the upside.

The line between them was narrow. On [August 10](2018-08-10/analysis.json) and [August 17](2018-08-17/analysis.json) the proxy was 2.50 and Ratio B was 0.06. A 92-cent rise took the conservative return from −4.8% to −6.2%, crossing the −5% limit for CHEAP. Two-year gains of 78.6% and 77.3% earned opposite scores. The [December 21 entry](2018-12-21/outcome.json) delivered the series high of 110.3%. Its $130.22 exit still lay closer to [BASE at $70.87](2018-12-21/analysis.json) than to BULL at $220.80.

**2019.** The [February 1](2019-02-01/analysis.json) FAIR and [February 8](2019-02-08/analysis.json) CHEAP starts each gained 84.4%. The new annual EPS of $3.36 cut the multiple from 30.4× to 20.4×. The dollar price fell only $1.25. All 52 calendar-year entries cleared the hurdle. The [October 30 entry](2019-10-30/outcome.json) shows what the hurdle alone missed. A 38.1% gain trailed SPY by 16.6 points and fell well short of the 58.8% gain to the average second-year close.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018–2021 | 209 | 209 | +39.1 | -9.6 to +110.3 | +11.1 | +32.7 | -26.0 | 117 | 150 | 163 |
| CHEAP | 142 | 142 | +53.0 | +3.8 to +110.3 | +15.6 | +44.8 | -26.0 | 102 | 103 | 126 |
| FAIR | 44 | 44 | +16.1 | -9.6 to +84.4 | +6.8 | +12.8 | -32.0 | 12 | 30 | 31 |
| RICH | 23 | 23 | +17.2 | -5.4 to +38.8 | +20.9 | +17.0 | -17.2 | 3 | 17 | 6 |
| 2018 · CHEAP · BUY | 42 | 42 | +70.5 | +18.2 to +110.3 | +50.0 | +38.5 | -26.0 | 34 | 41 | 41 |
| 2018 · FAIR · BUY | 10 | 10 | +69.6 | +60.1 to +77.3 | +44.3 | +35.6 | -26.0 | 10 | 10 | 0 |
| 2019 · CHEAP · BUY | 51 | 51 | +77.4 | +38.1 to +96.2 | +27.9 | +62.8 | -26.0 | 51 | 42 | 51 |
| 2019 · FAIR · BUY | 1 | 1 | +84.4 | — | +40.9 | +55.0 | -26.0 | 1 | 1 | 0 |
| 2020 · CHEAP · BUY | 45 | 45 | +29.8 | +3.8 to +70.6 | -2.7 | +26.2 | -32.0 | 17 | 16 | 30 |
| 2020 · FAIR · BUY | 8 | 8 | +28.4 | +19.4 to +33.2 | +0.2 | +19.5 | -32.0 | 1 | 4 | 8 |
| 2021 · CHEAP · BUY | 4 | 4 | +13.8 | +10.0 to +17.6 | +4.9 | +5.0 | -32.0 | 0 | 4 | 4 |
| 2021 · FAIR · ACCUMULATE | 25 | 25 | +8.9 | -9.6 to +24.4 | +5.3 | +5.6 | -32.0 | 0 | 15 | 23 |
| 2021 · RICH · AVOID | 22 | 22 | +15.9 | -5.4 to +38.8 | +17.3 | +16.4 | -17.2 | 2 | 16 | 6 |
| 2021 · RICH · WATCHLIST | 1 | 1 | +35.6 | — | +31.5 | +25.8 | -17.0 | 1 | 1 | 0 |

**2020.** The [March 20 close](2020-03-20/analysis.json) at $74.55 was the only completed start already below EPP. The [70.6% gain](2020-03-20/outcome.json) lagged SPY by 28.7 points. It also came with a 32.0% drawdown measured from a later high. The decline came after the share price had reached $149.41 in July 2021.

Sprint closed April 1. The [April 3 report](2020-04-03/report.txt) records the withdrawal of standalone guidance. Q1 still excluded Sprint. On [July 31](2020-07-31/analysis.json) that quarter’s 0.30% sales growth supported BASE of $97.17. On [August 7](2020-08-07/report.txt) reported sales grew 60.95% against a year without Sprint. Operating margin fell 940 basis points and continuing diluted EPS went from $1.09 to a loss of $0.17, with the disposed prepaid operation separate. Annual earnings and the share history still ended in 2019. BASE compounded growth of 59.7% a year and jumped to $253.42.

**What belonged to each share?** The [Q2 supplement](https://www.sec.gov/Archives/edgar/data/1283699/000128369920000161/ngtmus06302020ex992.htm) shows $6,692 million more revenue than a year earlier. Service added $4,684 million, equipment $2,006 million and other sales $2 million. Diluted shares rose 43.8%, leaving 12.0% more revenue per share. Both sales signals reached XBULL, yet service costs consumed an extra 412 basis points of service revenue. Holding projected sales flat while retaining the historical share trend cuts BASE to $96.82 and moves the price state from CHEAP to RICH. The legacy tier stays BUY because the historical EPS growth rate still supports BULL. That disagreement shows how much the assessment of the $115.09 entry depended on repeating acquisition growth.

The stock [closed two years later at $144.56](2020-08-07/outcome.json). A price nearly double BEAR’s $72.36 was still closer to BEAR than to BASE. All 26 starts on Q2 and Q3 2020 landed at BEAR, comprising every BEAR landing in the study. They gained 3.8% to 37.8%. Eighteen beat SPY, while only one cleared the hurdle.

**2021.** On [February 5](2021-02-05/analysis.json) FY2020 continuing EPS of $2.37 replaced $4.02. Annual diluted shares rose from 863 million to 1,155 million. The share contribution to BASE growth fell from −1.20 to −6.56 percentage points a year. The 41% EPS decline became the BEAR growth rate, cutting that case to $14.92 against a $125.28 close. The 25 FAIR starts from February 5 through July 23 produced 23 passes.

The cleanest comparison in the series is [July 23](2021-07-23/analysis.json) versus [July 30](2021-07-30/analysis.json). TMUS closed at $144.00 and $144.02. EDGAR accepted Q2 results at 4:03 p.m. Eastern on July 29. This first year-over-year comparison with Sprint on both sides entered the next session. Sales growth slowed from 77.80% to 12.90%. BASE fell from $191.82 to $73.97 at the same 27.6× multiple. The conservative return went from +27.3% to −51.6%. The respective exits were [$140.90](2021-07-23/outcome.json) and [$140.87](2021-07-30/outcome.json). Both lost 2.2% and passed their tests, first FAIR and then RICH. With only three cents between exits, the change in scenario prices turned a BASE landing into BULL.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2018-01-05](2018-01-05/analysis.json) · Q3 2017 · FY2016 $1.69 | 5 | 5 | +24.5 | +21.0 to +28.9 | +3.8 | +18.9 | -14.9 | 0 | 4 | 4 |
| [2018-02-09](2018-02-09/analysis.json) · Q4 2017 · FY2017 $2.29 | 12 | 12 | +41.8 | +18.2 to +64.1 | +31.9 | +28.5 | -24.9 | 9 | 12 | 12 |
| [2018-05-03](2018-05-03/analysis.json) · Q1 2018 · FY2017 $2.29 | 13 | 13 | +75.3 | +54.1 to +80.7 | +59.2 | +42.7 | -26.0 | 13 | 13 | 13 |
| [2018-08-03](2018-08-03/analysis.json) · Q2 2018 · FY2017 $2.29 | 13 | 13 | +73.6 | +60.1 to +78.6 | +45.4 | +35.7 | -26.0 | 13 | 13 | 3 |
| [2018-11-01](2018-11-01/analysis.json) · Q3 2018 · FY2017 $2.29 | 14 | 14 | +92.1 | +59.1 to +110.3 | +48.3 | +53.5 | -26.0 | 14 | 14 | 13 |
| [2019-02-08](2019-02-08/analysis.json) · Q4 2018 · FY2018 $3.36 | 11 | 11 | +77.4 | +61.1 to +86.8 | +31.6 | +56.9 | -26.0 | 11 | 11 | 11 |
| [2019-04-26](2019-04-26/analysis.json) · Q1 2019 · FY2018 $3.36 | 13 | 13 | +86.3 | +75.9 to +95.6 | +35.9 | +60.3 | -26.0 | 13 | 13 | 13 |
| [2019-07-26](2019-07-26/analysis.json) · Q2 2019 · FY2018 $3.36 | 14 | 14 | +68.2 | +42.0 to +86.4 | +13.8 | +65.5 | -26.0 | 14 | 11 | 14 |
| [2019-10-30](2019-10-30/analysis.json) · Q3 2019 · FY2018 $3.36 | 14 | 14 | +45.6 | +30.7 to +53.7 | -5.7 | +67.0 | -28.6 | 12 | 3 | 12 |
| [2020-02-07](2020-02-07/analysis.json) · Q4 2019 · FY2019 $4.02 | 13 | 13 | +42.9 | +25.8 to +70.6 | -10.6 | +49.1 | -32.0 | 11 | 1 | 11 |
| [2020-05-08](2020-05-08/analysis.json) · Q1 2020 · FY2019 $4.02 | 13 | 13 | +29.8 | +19.4 to +35.1 | -2.9 | +20.5 | -32.0 | 3 | 5 | 10 |
| [2020-08-07](2020-08-07/analysis.json) · Q2 2020 · FY2019 $4.02 | 13 | 13 | +24.2 | +14.4 to +37.8 | +6.2 | +11.0 | -32.0 | 1 | 10 | 10 |
| [2020-11-06](2020-11-06/analysis.json) · Q3 2020 · FY2019 $4.02 | 13 | 13 | +14.0 | +3.8 to +20.5 | +0.8 | +0.6 | -32.0 | 0 | 8 | 8 |
| [2021-02-05](2021-02-05/analysis.json) · Q4 2020 · FY2020 $2.37 | 13 | 13 | +14.7 | +8.9 to +24.4 | +9.2 | +9.6 | -32.0 | 0 | 13 | 12 |
| [2021-05-06](2021-05-06/analysis.json) · Q1 2021 · FY2020 $2.37 | 12 | 12 | -4.9 | -9.6 to +3.4 | -9.2 | -1.6 | -32.0 | 0 | 2 | 11 |
| [2021-07-30](2021-07-30/analysis.json) · Q2 2021 · FY2020 $2.37 | 14 | 14 | +6.5 | -5.4 to +21.7 | +5.0 | +8.9 | -22.4 | 0 | 8 | 6 |
| [2021-11-04](2021-11-04/analysis.json) · Q3 2021 · FY2020 $2.37 | 9 | 9 | +30.9 | +20.3 to +38.8 | +28.9 | +22.7 | -17.0 | 3 | 9 | 0 |

## 2022–2026 · A stale profit, a new multiple and a late warning

**2022.** On [January 7](2022-01-07/outcome.json) the RICH entry earned 49.5% against SPY’s 3.2%. On [February 4](2022-02-04/report.txt) FY2021’s $2.41 took over from $2.37, leaving the stock at 50.2×. That small change had a long life. Identified pretax charges of $3,327 million were just $24 million below pretax income. The annual screen retained GAAP earnings for both FY2020 and FY2021. The selection of exceptional items is a judgment. A further $25 million of qualifying charges would have put FY2021 over the screen’s expense threshold.

Every 2022 start was RICH. All made money, and six met the warning test. In the [October 28 model](2022-10-28/model.py), sales fell 0.75% despite 4.34% service growth. A $14 billion buyback authorization left the share contribution at −6.80 percentage points. The formula uses changes in actual diluted shares. The [July 1 entry](2022-07-01/outcome.json) illustrates the role of cash. Price rose from $136.81 to $179.08, a 30.9% gain. Dividends of $1.95 lifted the return to 32.3%, enough to fail the warning despite a 14.2-point lag against SPY. T-Mobile had yet to announce its first common dividend at entry. The $0.65 quarterly declaration first appears in the [September 29, 2023 snapshot](2023-09-29/model.py).

**2023.** After-tax merger costs alone reached $3.7 billion against FY2022 net income of $2.59 billion. On [February 2](2023-02-02/report.txt) the model excluded $2.06 of reported earnings and the corresponding calendar year of P/E data. The sales and share figures remained. The $2.41 anchor ultimately lasted 103 weeks. All were RICH. Only 12 passed. Median total return was 53.3%.

The earnings recovery was visible in the releases. Continuing diluted EPS was [$1.18](2023-02-02/model.py), [$1.58](2023-04-28/model.py), [$1.86](2023-07-28/model.py) and [$1.82](2023-10-26/model.py) from Q4 2022 through Q3 2023. Adding them gives the $6.44 used here to measure how far the annual figure lagged. Quarterly diluted shares declined from 1,247 million to 1,174 million, so the sum of rounded quarterly figures need not equal full-year EPS. In the [July report](2023-07-28/report.txt), operating margin had improved by 1,616 basis points. Service growth was 2.76% while consolidated sales fell 2.56%. The long history of dilution still took 5.86 points off growth. BASE projected just $2.02 of earnings two years out, little more than the latest quarter alone.

**Why total revenue understated the recovery.** In [Q3 2023](2023-10-26/report.txt) equipment sales fell $779 million. That more than offset $553 million of service growth and $1 million of other growth. Consolidated revenue fell $225 million, although service costs alone fell $826 million. Service revenue less those costs rose $1,379 million before depreciation. Fewer diluted shares lifted revenue per share by 6.0% even as total sales fell. At $142.86 the stock traded at 59.3× the carried FY2021 earnings and 22.2× the last four quarterly reports. Repricing the open year's observations on $6.44 lifts the floor from $65.07 to $141.68 and BASE from $66.77 to $152.06. The state changes from RICH to CHEAP and the legacy tier from AVOID to BUY.

The [March 3, 2023 entry](2023-03-03/outcome.json) earned 95.3%, reaching $272.83 exactly at its two-year high. Its return to the average second-year close was 41.0%. The [August 25 entry](2023-08-25/outcome.json) gained slightly less at 92.7% but had a 76.7% average-price gain, the highest in the study. Even across these overlapping paths, the exit date mattered.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022–2026 | 258 | 154 | +36.7 | -31.9 to +95.3 | -0.1 | +30.2 | -19.0 | 90 | 76 | 28 |
| CHEAP | 121 | 30 | +19.9 | -5.0 to +40.9 | -23.8 | +33.9 | -33.0 | 7 | 7 | 7 |
| FAIR | 20 | 8 | -9.2 | -26.7 to -3.4 | -47.3 | -0.9 | -38.8 | 0 | 0 | 0 |
| RICH | 117 | 116 | +50.3 | -31.9 to +95.3 | +5.9 | +30.4 | -17.0 | 83 | 69 | 21 |
| 2022 · RICH · WATCHLIST | 4 | 4 | +50.1 | +49.5 to +63.2 | +45.6 | +32.5 | -17.0 | 4 | 4 | 0 |
| 2022 · RICH · AVOID | 48 | 48 | +34.3 | +21.4 to +66.1 | +1.1 | +17.2 | -17.0 | 30 | 26 | 6 |
| 2023 · RICH · AVOID | 52 | 52 | +74.5 | +29.8 to +95.3 | +30.1 | +61.2 | -19.0 | 49 | 39 | 3 |
| 2024 · RICH · AVOID | 3 | 3 | +25.5 | +16.7 to +26.9 | -23.3 | +44.3 | -28.5 | 0 | 0 | 3 |
| 2024 · CHEAP · BUY | 30 | 30 | +19.9 | -5.0 to +40.9 | -23.8 | +33.9 | -33.0 | 7 | 7 | 7 |
| 2024 · FAIR · BUY | 9 | 8 | -9.2 | -26.7 to -3.4 | -47.3 | -0.9 | -38.8 | 0 | 0 | 0 |
| 2024 · RICH · BUY | 8 | 7 | -27.3 | -31.9 to -24.6 | -56.0 | -19.5 | -46.3 | 0 | 0 | 7 |
| 2024 · RICH · ACCUMULATE | 2 | 2 | -27.9 | -27.9 to -27.8 | -50.6 | -24.0 | -46.3 | 0 | 0 | 2 |
| 2025 · FAIR · BUY | 11 | 0 | — | — | — | — | — | — | — | — |
| 2025 · CHEAP · BUY | 41 | 0 | — | — | — | — | — | — | — | — |
| 2026 · CHEAP · BUY | 45 | 0 | — | — | — | — | — | — | — | — |
| 2026 · CHEAP · ACCUMULATE | 5 | 0 | — | — | — | — | — | — | — | — |

**January 2024.** On [January 19](2024-01-19/model.py) the 2023 low, recorded June 7, was valued at 52.5 times the carried $2.41. On [January 26](2024-01-26/model.py) that same historical close counted as 18.3 times the newly public $6.93. Recomputing the history cut the median P/E from 33.5× to 27.0×. EPP nonetheless more than doubled from $74.71 to $159.39. The share price declined just $3 and the operating score slipped from 2.30 to 2.15. The RICH run ended.

The new BASE projected $6.44 of EPS, coincidentally the same figure already visible in the four quarters through September 2023. XBULL used the 69.6% annualized rebound from FY2021 to FY2023. Both endpoints qualified even though FY2022 was excluded. That produced a $1,032.37 upside case. The [two-year exit](2024-01-26/outcome.json) of $187.96 was much closer to the $173.88 BASE. It was also just $1.64 higher than the [preceding week’s exit](2024-01-19/outcome.json), with identical dividend cash of $6.49.

**The 2024 reversal.** All 30 CHEAP starts cleared the hurdle and beat SPY after one year. Median TR was 47.0% and median excess was 33.2 points. At two years seven achieved both goals and 23 missed both. The 33.9% median gain to the average second-year price helps reconcile the strong first year with the 19.9% median two-year total return.

A later warning worked. Between [October 11](2024-10-11/analysis.json) and [October 18](2024-10-18/analysis.json) the price rose from $213.04 to $223.21 with the proxy fixed at 2.15. Conservative return crossed the −15% boundary, falling from −12.0% to −16.0%. The adjusted score fell 0.17 below the score required by the hurdle. The state moved from FAIR to RICH while the legacy tier stayed BUY.

On [October 25](2024-10-25/analysis.json) the new quarter lifted the proxy to 2.55. Ratio B was still only 0.65 because BULL was $503.53. The conservative return was −17.2%, keeping the stock RICH. Its [31.9% loss](2024-10-25/outcome.json) and 65.7-point lag were the worst in the sample. The path connects two very different calls. The $272.83 exit for March 3, 2023 was the peak from which this position suffered a 46.3% drawdown to $146.54.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2022-01-07](2022-01-07/analysis.json) · Q3 2021 · FY2020 $2.37 | 4 | 4 | +50.1 | +49.5 to +63.2 | +45.6 | +32.5 | -17.0 | 4 | 4 | 0 |
| [2022-02-04](2022-02-04/analysis.json) · Q4 2021 · FY2021 $2.41 | 12 | 12 | +30.3 | +21.4 to +34.3 | +10.7 | +16.1 | -17.0 | 3 | 12 | 0 |
| [2022-04-28](2022-04-28/analysis.json) · Q1 2022 · FY2021 $2.41 | 13 | 13 | +31.2 | +24.7 to +40.6 | -8.4 | +14.1 | -17.0 | 6 | 2 | 5 |
| [2022-07-28](2022-07-28/analysis.json) · Q2 2022 · FY2021 $2.41 | 13 | 13 | +41.8 | +25.3 to +66.1 | -1.0 | +14.7 | -17.0 | 11 | 4 | 1 |
| [2022-10-28](2022-10-28/analysis.json) · Q3 2022 · FY2021 $2.41 | 14 | 14 | +60.4 | +44.9 to +64.8 | +2.2 | +26.6 | -16.2 | 14 | 9 | 0 |
| [2023-02-02](2023-02-02/analysis.json) · Q4 2022 · FY2021 $2.41 | 12 | 12 | +84.2 | +60.9 to +95.3 | +39.5 | +41.2 | -15.9 | 12 | 12 | 0 |
| [2023-04-28](2023-04-28/analysis.json) · Q1 2023 · FY2021 $2.41 | 13 | 13 | +75.3 | +67.1 to +89.3 | +33.1 | +63.9 | -14.7 | 13 | 13 | 0 |
| [2023-07-28](2023-07-28/analysis.json) · Q2 2023 · FY2021 $2.41 | 13 | 13 | +74.8 | +63.2 to +92.7 | +30.3 | +72.2 | -19.0 | 13 | 13 | 0 |
| [2023-10-26](2023-10-26/analysis.json) · Q3 2023 · FY2021 $2.41 | 13 | 13 | +34.9 | +16.7 to +56.7 | -17.0 | +51.9 | -26.3 | 7 | 0 | 6 |
| [2024-01-26](2024-01-26/analysis.json) · Q4 2023 · FY2023 $6.93 | 13 | 13 | +33.4 | +19.9 to +40.9 | +0.5 | +40.8 | -32.7 | 7 | 7 | 7 |
| [2024-04-26](2024-04-26/analysis.json) · Q1 2024 · FY2023 $6.93 | 14 | 14 | +10.5 | +3.1 to +23.3 | -28.6 | +21.4 | -35.1 | 0 | 0 | 0 |
| [2024-08-01](2024-08-01/analysis.json) · Q2 2024 · FY2023 $6.93 | 12 | 12 | -5.7 | -26.7 to -2.0 | -47.9 | +0.6 | -38.5 | 0 | 0 | 1 |
| [2024-10-25](2024-10-25/analysis.json) · Q3 2024 · FY2023 $6.93 | 14 | 8 | -27.9 | -31.9 to -24.6 | -52.2 | -20.0 | -46.3 | 0 | 0 | 8 |
| [2025-01-30](2025-01-30/analysis.json) · Q4 2024 · FY2024 $9.66 | 12 | 0 | — | — | — | — | — | — | — | — |
| [2025-04-25](2025-04-25/analysis.json) · Q1 2025 · FY2024 $9.66 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2025-07-25](2025-07-25/analysis.json) · Q2 2025 · FY2024 $9.66 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2025-10-24](2025-10-24/analysis.json) · Q3 2025 · FY2024 $9.66 | 16 | 0 | — | — | — | — | — | — | — | — |
| [2026-02-12](2026-02-12/analysis.json) · Q4 2025 · FY2025 $9.72 | 11 | 0 | — | — | — | — | — | — | — | — |
| [2026-04-30](2026-04-30/analysis.json) · Q1 2026 · FY2025 $9.72 | 12 | 0 | — | — | — | — | — | — | — | — |
| [2026-07-24](2026-07-24/analysis.json) · Q2 2026 · FY2025 $9.72 | 14 | 0 | — | — | — | — | — | — | — | — |
| [2026-10-30](2026-10-30/analysis.json) · Q3 2026 · FY2025 $9.72 | 7 | 0 | — | — | — | — | — | — | — | — |

## What the shorter and longer horizons add

| Horizon | First start | Last start | N | TR % | vs SPY pp | Clear | Beat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 6m | 2016-02-18 | 2026-06-18 | 540 | +8.3 | -0.2 | 286 | 268 |
| 1y | 2016-02-18 | 2025-12-12 | 513 | +15.5 | +3.4 | 265 | 275 |
| 2y | 2016-02-18 | 2024-12-13 | 461 | +34.4 | +4.8 | 245 | 277 |
| 3y | 2016-02-18 | 2023-12-15 | 409 | +69.2 | +16.4 | 256 | 254 |

Longer horizons omit the latest starts. Within the same 409 starts with all horizons, median two-year return was 39.0% and excess was 6.5 points. At three years those figures rose to 69.2% and 16.4 points, even as the count beating SPY fell from 270 to 254.

**Longer holding periods hurt the 2023 group.** Among its 50 starts with three years of data, 49 had cleared the two-year hurdle and 39 beat SPY. At three years only six cleared the corresponding hurdle and none beat SPY. For [October 26](2023-10-26/outcome.json) excess went from +18.2 points at one year to −10.9 at two and −80.8 at three. The two-year test fixes one judgment date in a much longer reversal.

| Longest horizon · state | First start | Last start | N | TR % | vs SPY pp | Clear | Beat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1y · CHEAP | 2025-01-30 | 2025-12-12 | 39 | -20.7 | -43.6 | 0 | 0 |
| 1y · FAIR | 2024-12-20 | 2025-04-17 | 12 | -16.2 | -31.8 | 0 | 0 |
| 1y · RICH | 2024-12-27 | 2024-12-27 | 1 | -8.2 | -25.5 | 0 | 0 |
| 6m · CHEAP | 2025-12-19 | 2026-06-18 | 27 | -14.9 | -19.6 | 0 | 0 |
| None · CHEAP | 2026-06-26 | 2026-12-11 | 25 | — | — | — | — |

**2025.** The [January 30 snapshot](2025-01-30/analysis.json) brought $9.66 of annual EPS and a $202.86 floor. At $234.37 the new CHEAP start [lost 14.3% in one year](2025-01-30/outcome.json). UScellular assets entered operations August 1. The [October 24 model](2025-10-24/model.py) showed 9.06% service growth including the acquisition, while margin fell 316 basis points and quarterly EPS declined from $2.61 to $2.41. That entry [lost 30.8%](2025-10-24/outcome.json) over one year including $4.08 cash. All 52 starts whose longest horizon is one year lost money, including two from December 2024.

**2026.** On [April 30](2026-04-30/model.py), the $77 billion target covered service revenue only. BASE used reported total sales growth of 10.63% before the share adjustment. Account churn rose ten basis points to 1.04%. The missing phone churn measure received the neutral BASE score. The [six-month loss](2026-04-30/outcome.json) was 18.9%. Among 27 starts with six months as their longest horizon, [January 16](2026-01-16/outcome.json) was the sole gain. Its 4.6% gain missed both goals.

The floor test is especially sensitive to the cutoff. Among the 104 pending starts, 25 were already below their own EPP at entry. **All 79 others have already closed below theirs.** Each includes the October 23, 2026 close of $146.54 as its lowest observation so far. The [December 11 snapshot](2026-12-11/analysis.json) was still CHEAP at $158.27 against EPP of $184.68. These partial paths remain outside the completed table. Two-year outcomes for the 86 consecutive CHEAP starts from April 25, 2025 onward are entirely open.

## How much independent evidence survives

Each chain begins in the first available week of the named year and takes the first start strictly after each previous two-year exit. The two rows overlap one another. Each individually contains only four or five disjoint intervals.

| First year | Entry dates | N | TR % | vs SPY pp | M12–24 % | Held |
| --- | --- | --- | --- | --- | --- | --- |
| 2016 | 2016-02-18, 2018-02-23, 2020-02-28, 2022-03-04, 2024-03-08 | 5 | +39.3 | +12.1 | +39.7 | 3 |
| 2017 | 2017-01-06, 2019-01-11, 2021-01-15, 2023-01-20 | 4 | +36.1 | +5.9 | +21.3 | 2 |

Counting just the first week on each quarterly report reduces 461 completed starts to 36. This also removes the duplication of reports that cross period boundaries. RICH passed on four of 15, with a higher median return than CHEAP.

| First start per print | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 27 | 19 | +30.8 | -3.8 to +84.4 | +4.8 | +35.2 | -26.0 | 9 | 10 | 11 |
| FAIR | 2 | 2 | +9.7 | +3.4 to +15.9 | +4.2 | +5.7 | -32.0 | 0 | 2 | 2 |
| RICH | 15 | 15 | +34.3 | -31.9 to +72.8 | +3.0 | +25.5 | -19.0 | 9 | 9 | 4 |
| All | 44 | 36 | +32.2 | -31.9 to +84.4 | +3.9 | +30.0 | -23.1 | 18 | 21 | 17 |

The final check keeps only the first start of each uninterrupted state, including the first observation. New earnings, EPS changes and legacy tier changes leave a run intact until the price state changes. Both this and the report sample still have overlapping return windows.

| First start per state run | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 11 | 7 | +25.6 | -2.0 to +84.4 | -1.4 | +38.8 | -26.0 | 3 | 3 | 3 |
| FAIR | 12 | 7 | +27.6 | -6.4 to +84.4 | +6.4 | +24.5 | -32.0 | 3 | 4 | 2 |
| RICH | 4 | 3 | -2.2 | -25.3 to +64.0 | -9.2 | -1.0 | -29.9 | 1 | 1 | 2 |
| All | 27 | 17 | +25.6 | -25.3 to +84.4 | -1.4 | +24.5 | -29.9 | 7 | 8 | 7 |

The ordering reverses with just three completed RICH runs. Their first entries returned +64.0%, −2.2% and −25.3%. Giving July 30, 2021 a single observation credits its accurate warning while dropping the next 129 weeks, including 112 misses. Conversely, counting every week makes one long integration disproportionately important. Neither weighting settles whether the signal transfers to another merger.

## What moved the classifications

The [issuer tests](../../../retro/generators/tmus/sensitivity.py) and [common checks](../../../retro/tools/extended_review.py) vary assumptions across all 565 starts. The numbers below count input sensitivity, including open weeks. They leave the archived calls and labels unchanged.

* **Sales mix.** Using service growth for BASE changed 46 states and 35 legacy tiers. It turned the first start from RICH to CHEAP, lifting BASE from $38.89 to $47.23. It left the entire 130-week RICH stretch intact.
* **Exceptional earnings.** Restoring GAAP FY2017 changed 123 states and 11 tiers. On August 17, 2018 it raised BULL from $241.28 to $1,243.35. Retaining FY2022 changed only 15 states and seven tiers. The first state change came August 16, 2024, after $6.93 had replaced the carried figure. Using the lower $2.06 would have left every 2023 warning intact.
* **Multiple history and capital returns.** A five-year P/E window changed 62 states and 45 tiers. Flat shares changed 21 states and 23 tiers. Removing modeled dividends changed 14 states and no tiers. Actual cash in the outcomes is a separate calculation.
* **Churn.** Applying phone thresholds to account churn changed 33 proxy scores and no states or tiers. On April 30, 2026 the proxy fell from 2.25 to 2.10. An account can contain multiple phone lines, so these changes measure different customer behavior.

**The same mix shift preceded very different returns.** Service revenue grew while total sales fell in seven releases. Six in succession from [Q2 2022](2022-07-28/report.txt) through [Q3 2023](2023-10-26/report.txt) accounted for 78 RICH starts. Seventy cleared the two-year hurdle and 51 beat SPY. The seventh release, [Q1 2024](2024-04-26/report.txt), accounted for 14 CHEAP starts. All 14 missed the hurdle and trailed SPY. Substituting service growth for total growth in BASE left all 92 classifications intact. The direction of service growth alone gave very little guidance on what to pay for it.

**Removing repeated acquisition growth.** Four releases compare a business including Sprint with one excluding it. Across the 51 weekly starts from [August 7, 2020](2020-08-07/report.txt) through [July 23, 2021](2021-07-23/report.txt), flat projected sales changed every price state and 25 legacy tiers. The 26 CHEAP readings became 18 RICH and eight FAIR. The 25 FAIR readings all became RICH. The revised calls passed 24 times against the original 41. Zero growth avoids compounding the jump but also discards underlying growth. The reported totals alone cannot identify how much growth the combined business would have delivered on a comparable basis.

**Faster recognition of earnings carried a cost.** All 130 consecutive RICH entries retained that classification under the seven alternatives in each saved analysis. A separate test set every operating signal to XBULL. Even then, just six of the 130 moved to FAIR and none to CHEAP. Each test still used the same annual earnings. Substituting the sum of four quarterly EPS releases where available changed 107 states and 93 legacy tiers across the study. On the 461 completed starts, passes rose from 224 to 245.

The timing matters. Within that 130-week run the quarterly sum moved 26 RICH starts to CHEAP, bringing passes from 18 to 32. But on [October 18, 2024](2024-10-18/report.txt) the same test replaced $6.93 with $7.98, raised BASE from $179.83 to $202.26 and erased a useful RICH warning. All nine completed starts from that date through year-end switched to CHEAP and failed. The quarterly sum captures recoveries sooner, but can also capitalize peak earnings and one-time benefits. These are overlapping observations from one integration and recovery. A stronger test would examine other acquisitions with the same comparison rules fixed in advance.

### Reproduction

The [audit instructions](../../../retro/extended_checks.md) and [issuer guide](../../../retro/generators/tmus/README.md) cover the inputs and replay. The house date rule caps target days at 30, or 28 in February, then takes the last close on or before that date. Using exact calendar anniversaries changed three two-year exit dates and no verdicts. From the repository root, with the study price caches, the following commands reproduce the table, observation, sensitivity and path checks.

```sh
python3 retro/tools/extended_findings.py TMUS --check
python3 retro/tools/extended_findings.py TMUS --rows
python3 retro/tools/extended_review.py TMUS sensitivity --cache retro/.cache --details
python3 retro/tools/extended_labels.py TMUS --cache retro/.cache
```
