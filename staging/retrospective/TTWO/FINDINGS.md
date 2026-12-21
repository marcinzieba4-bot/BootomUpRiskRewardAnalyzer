# Take-Two Interactive Software (TTWO) retrospective findings, 2008–2026

> **Note (Claude review, 2026-12-21).** The tables below were recomputed after that review changed metrics on some dates and moved this series to method r3 ([summary](../../../retro/six_ticker_review.md)). The prose was written for the earlier series and may quote figures that no longer match the tables.

**Hindsight only.** The model recognized attractive prices during Take-Two’s long advance but repeatedly called the end too early. Consider the two forecasts that meet at **$41.37 on August 5, 2016**. That price completed a [101.7% gain](2014-08-07/outcome.json) from a CHEAP entry. The closest forecast was BEAR. At the same $41.37 the new [analysis](2016-08-05/analysis.json) said RICH and put its highest case at $63.21. The next [two-year close](2016-08-05/outcome.json) was $123.41, another 198.3% higher.

The valuation depends on whether a hit game produces a repeatable year of earnings. Retail sales, recognized revenue and annual profit from one launch can appear on three different dates. A subsequent loss can leave that profit in the valuation for years. When annual guidance finally turns positive again, the model can mark the stock sharply *more* expensive. In 2016 and 2026 the new profit estimates were smaller than the old profits they displaced.

## Did valuation add information beyond the long advance?

[Across the 885 completed starts](DIAGNOSTICS.md), labeling every week CHEAP would have passed 558 times against 533 for the model. The gap comes into focus in 2014–17, when a permanent CHEAP call passed 194 of 208 times and the model passed 140. In 2018–21 the order reversed to 86 against 130. The release cycle changed how much the distinction between attractive and expensive prices mattered.

The conservative return estimate ranked actual two-year returns better than entry price in absolute terms (Spearman +0.452 against −0.278). Its association stayed positive at the 67 first entries into new price states (+0.435). The operating score was weakly negative across weeks (−0.137). This gives some support to the ordering of opportunities even where the dollar estimates proved unreliable.

Shortening P/E history cost 96 weekly passes, of which 72 came from 2014–17. The shorter window lost 73 calls and picked up only one in that block. The effect survived counting only the 67 openings across the full history, where the model passed 32 times and the shorter window 25.

## What the calls captured

The [weekly series](SERIES.md) has 989 starts from January 4, 2008 through December 11, 2026. All 434 CHEAP starts have two-year outcomes. Of the 439 RICH starts, 92 are still open. The completed sample favors CHEAP by a wide margin, but much of the advantage comes from one sustained rise.

| Start | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 105 | +14.5 | -66.6 to +162.4 | -3.4 | +16.8 | -38.0 | 40 | 50 | 70 |
| 2010–2013 | 209 | 209 | +45.6 | -15.5 to +186.3 | +12.7 | +41.2 | -38.0 | 120 | 115 | 134 |
| 2014–2017 | 208 | 208 | +102.8 | +1.4 to +262.9 | +85.2 | +79.0 | -22.3 | 191 | 194 | 151 |
| 2018–2021 | 209 | 209 | +14.0 | -50.7 to +118.0 | -13.9 | +4.6 | -38.7 | 64 | 67 | 140 |
| 2022–2026 | 258 | 155 | +47.2 | -10.1 to +94.0 | +4.3 | +41.3 | -27.4 | 100 | 94 | 92 |
| All | 989 | 886 | +46.3 | -66.6 to +262.9 | +8.8 | +40.2 | -31.9 | 515 | 520 | 587 |
| CHEAP | 467 | 464 | +74.4 | -40.7 to +262.9 | +35.0 | +51.3 | -25.3 | 365 | 351 | 373 |
| FAIR | 101 | 88 | +32.0 | -65.5 to +225.5 | -6.2 | +33.4 | -27.7 | 44 | 39 | 20 |
| RICH | 421 | 334 | +18.4 | -66.6 to +185.1 | -10.1 | +7.1 | -38.7 | 106 | 130 | 194 |

Every start from [April 20, 2012](2012-04-20/outcome.json) through [September 1, 2017](2017-09-01/outcome.json) cleared the hurdle and beat SPY. Those **281 consecutive observations** include 182 CHEAP, 12 FAIR and 87 RICH. Even the RICH group gained a median 79.9%. Outside this stretch CHEAP still beat SPY on 138 of 252 dates, but its median excess falls from +29.6 to +3.0 points. RICH outside the stretch had median excess of −13.2 points. CHEAP retains its lead over RICH, though the gap narrows. These dates mark the longest run of dual successes, chosen with hindsight.

### Reading the tables

**All** counts weekly starts. **2y** counts completed two-year paths, the basis for the remaining columns unless a different horizon is specified. The first table in each period groups the same weeks by state and then by year, state and legacy tier. The second follows successive combinations of reported quarter and earnings per share (EPS), split at period boundaries. The linked date opens the first analysis in that group. An E after the fiscal year indicates the company’s outlook. The tables round the EPS display to cents. Calculations can use half-cent midpoints.

**TR** includes cash without reinvestment. **vs SPY** gives the difference in total returns in percentage points. Take-Two paid no regular dividend. For the 2008 rights redemption, the vendor carries $0.001 against the filing’s $0.0001 per right. The outcome calculation uses the vendor amount, which displays as zero at cent precision. **M12–24** compares the average daily close after month 12 through month 24 with the entry price, excluding cash. **DD** is the worst decline from a running closing high beginning at entry. Returns, spreads and drawdowns are medians, with the two middle values averaged when needed. The range shows the extremes. Dashes mark unavailable values or a one-observation range.

**Clear** counts meeting the compounded 15% annual hurdle. **Beat** requires strictly positive excess. **Held** applies the archived tests to separately rounded fields. CHEAP needs either success, RICH needs both a miss and a strict lag, and FAIR needs to finish within 15 points of SPY in either direction. The stored two-year hurdle is 32.2%.

| State | 2y | Both | Hurdle only | SPY only | Neither | TR < 0 | M12–24 < 0 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 464 | 343 | 22 | 8 | 91 | 32 | 23 |
| FAIR | 88 | 38 | 6 | 1 | 43 | 34 | 37 |
| RICH | 334 | 96 | 10 | 34 | 194 | 111 | 130 |
| All | 886 | 477 | 38 | 43 | 328 | 177 | 190 |

Only 15 of 104 FAIR calls held. Of the 34 FAIR entries that cleared both tests, 27 beat SPY by too much to count as correct. All 57 negative FAIR returns missed the band on the downside. Meanwhile 81 successful RICH warnings ended with a positive return. Calling a price expensive and predicting an outright loss would have produced different records.

### How well did the scenarios describe the path?

The [filing ledger](../../../retro/generators/ttwo/README.md) dates after-close acceptances to the next session. A release week uses the first trading day after the effective release date if available that week, otherwise the week’s last close. Studio news can move the price before a filing reaches this record.

The model scores five operating signals against bands set from FY1998–2007 annual changes. Sales growth, changes in gross and operating margins, and growth in marketing and R&D relative to sales combine with a neutral theme score in the proxy. The [price classifier](../../../scripts/quality_classify.py) considers the adjusted score against the score implied by the hurdle, the earnings power floor, the conservative return and Ratio B. Ratio B compares downside to BEAR with upside to BULL. It alone determines the legacy tier, so a BUY can coexist with RICH.

The [frozen engine](../../../retro/templates/ttwo_engine.py.tmpl) pairs four two-year EPS estimates with Take-Two’s 10th, 50th, 75th and 90th percentile P/Es. **BEAR** repeats the worst consecutive annual EPS change, capped at zero. **BASE** carries forward the next quarter’s revenue growth outlook with the historical share-count adjustment. Take-Two supplied no explicit operating margin target. The revenue input uses GAAP guidance in 770 weeks and guidance adjusted for revenue deferrals in 196. A fiscal transition accounts for the remaining 23. **BULL** uses historical compound EPS growth with BASE as a minimum, and **XBULL** uses the best two-year EPS growth with BULL as a minimum.

Only profitable fiscal years supply historical earnings multiples in the window of up to ten years. Loss years remain in sales and share history. The current denominator is positive annual GAAP EPS guidance at its midpoint, otherwise the latest positive diluted EPS from continuing operations where separately available. **EPP** multiplies that denominator by the median of annual P/E lows, rounded down to a whole multiple. **Fell through** counts entries at or above the original floor with at least one later close below it.

| Start | 2y | BEAR | BASE | BULL | XBULL | Below all | Above all | Below EPP at entry | Fell through |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 34 | 71 | 0 | 0 | 0 | 0 | 50 | 55/55 |
| 2010–2013 | 209 | 66 | 89 | 53 | 1 | 0 | 0 | 47 | 55/162 |
| 2014–2017 | 208 | 38 | 36 | 19 | 115 | 0 | 113 | 62 | 10/146 |
| 2018–2021 | 209 | 0 | 155 | 35 | 19 | 0 | 17 | 0 | 19/209 |
| 2022–2026 | 155 | 13 | 72 | 70 | 0 | 0 | 0 | 0 | 27/155 |
| All | 886 | 151 | 423 | 177 | 135 | 0 | 130 | 159 | 166/727 |

A landing identifies the closest dollar forecast to the final close, including exits outside all four prices. Only 156 of 885 exits had even one forecast within 10% of the realized close. The median absolute difference to the nearest forecast was 25.9% of the close. BASE was below BEAR on 78 dates, all of which ultimately made money. Of the 207 BEAR landings, 126 cleared the hurdle. These labels give very little information about how painful a holding period was.

The 159 entries already below EPP were all CHEAP. Of these, 158 had positive M12–24 and [one rounded to zero](2011-01-21/outcome.json). Ten ended with a loss. The [last entry below the floor](2015-09-04/analysis.json) was in September 2015. There is no comparable sample for the combined business after Zynga.

## 2008–2009 · A blockbuster and a takeover offer

In the first 50 weeks the last usable profit was FY2005’s $0.50. None beat SPY or cleared the hurdle. The ten initial RICH warnings held. The next 25 starts, all FAIR, ended closest to BEAR.

**Grand Theft Auto IV produced a record signal score.** In the [August 15, 2008 report](2008-08-15/report.txt), quarterly sales were up 162.8% and the operating margin had risen 43.8 percentage points to 19.1%. The proxy was 3.70 out of four. The $24.84 close was near Electronic Arts’ reduced $25.74 offer. The valuation assumed standalone results, so neither the probability of a deal nor the price after a failed bid entered the scenarios directly. The [September 5 report](2008-09-05/report.txt) recorded the offer’s expiry. The August start lost [66.6%](2008-08-15/outcome.json), the worst two-year return in the series. Ratio B of 0.61 supported BUY, but the stock stood 148% above EPP, too high to qualify as CHEAP.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 105 | +14.5 | -66.6 to +162.4 | -3.4 | +16.8 | -38.0 | 40 | 50 | 70 |
| CHEAP | 63 | 63 | +54.3 | -40.7 to +162.4 | +12.0 | +32.6 | -36.4 | 40 | 46 | 46 |
| FAIR | 14 | 14 | -46.0 | -65.5 to -31.5 | -30.1 | -46.0 | -79.7 | 0 | 0 | 0 |
| RICH | 28 | 28 | -59.9 | -66.6 to +23.5 | -48.7 | -61.5 | -79.6 | 0 | 4 | 24 |
| 2008 · FAIR · WATCHLIST | 7 | 7 | -41.7 | -46.8 to -34.7 | -25.3 | -43.3 | -79.7 | 0 | 0 | 0 |
| 2008 · FAIR · ACCUMULATE | 5 | 5 | -56.5 | -65.5 to -31.5 | -46.7 | -56.9 | -77.6 | 0 | 0 | 0 |
| 2008 · RICH · AVOID | 14 | 14 | -59.9 | -63.7 to -57.2 | -49.4 | -62.0 | -79.7 | 0 | 0 | 14 |
| 2008 · RICH · WATCHLIST | 4 | 4 | -61.2 | -62.2 to -59.7 | -47.3 | -61.5 | -78.9 | 0 | 0 | 4 |
| 2008 · RICH · ACCUMULATE | 5 | 5 | -61.6 | -66.6 to -58.2 | -52.5 | -58.4 | -77.6 | 0 | 0 | 5 |
| 2008 · FAIR · BUY | 2 | 2 | -58.0 | -59.8 to -56.3 | -50.5 | -55.0 | -75.2 | 0 | 0 | 0 |
| 2008 · CHEAP · BUY | 15 | 15 | -8.6 | -40.7 to +60.8 | -40.7 | -17.1 | -54.9 | 2 | 2 | 2 |
| 2009 · CHEAP · BUY | 48 | 48 | +68.6 | +6.3 to +162.4 | +17.9 | +36.1 | -36.4 | 38 | 44 | 44 |
| 2009 · RICH · BUY | 5 | 5 | +18.8 | +16.1 to +23.5 | +1.2 | +16.8 | -38.0 | 0 | 4 | 1 |

**The entry price changed what the March low meant.** On [December 12](2008-12-12/analysis.json) the stock cost $12.35 on $0.50. By [December 19](2008-12-19/analysis.json) the price had fallen to $8.43 and the new $1.28 annual profit put EPP at $12.80. Both the August and December 19 paths reached $5.62 on March 3, 2009. The latter [earned 53.4%](2008-12-19/outcome.json) despite a 36.4% drawdown. A floor that still left room to lose a third of the entry price gave little guidance about position size.

All 53 starts in 2009 were CHEAP and BUY. Forty-eight beat SPY at two years, only 17 at three. The [July 17 report](2009-07-17/report.txt) incorporated the BioShock 2 delay and a $120–130 million quarterly sales outlook against $433.8 million a year earlier. The model compounded a 75.1% annual EPS decline to get BASE of $1.38, below BEAR at $2.96. An [exit at $14.37](2009-07-17/outcome.json) still landed closest to BEAR. The direction held even though BASE missed that exit by almost $13.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2008-01-04](2008-01-04/analysis.json) · Q4 FY2007 · FY2005 $0.50 | 10 | 10 | -41.9 | -63.7 to -31.5 | -26.1 | -44.1 | -79.7 | 0 | 0 | 2 |
| [2008-03-13](2008-03-13/analysis.json) · Q1 FY2008 · FY2005 $0.50 | 12 | 12 | -59.4 | -63.1 to -57.2 | -48.2 | -62.0 | -79.7 | 0 | 0 | 12 |
| [2008-06-06](2008-06-06/analysis.json) · Q2 FY2008 · FY2005 $0.50 | 13 | 13 | -61.6 | -66.6 to -55.6 | -49.3 | -58.4 | -77.6 | 0 | 0 | 9 |
| [2008-09-05](2008-09-05/analysis.json) · Q3 FY2008 · FY2005 $0.50 | 15 | 15 | -10.9 | -59.8 to +9.6 | -45.5 | -18.1 | -55.0 | 0 | 0 | 0 |
| [2008-12-19](2008-12-19/analysis.json) · Q4 FY2008 · FY2008 $1.28 | 12 | 12 | +74.1 | +53.4 to +162.4 | +15.8 | +36.9 | -36.4 | 12 | 12 | 12 |
| [2009-03-12](2009-03-12/analysis.json) · Q1 FY2009 · FY2008 $1.28 | 11 | 11 | +81.3 | +65.9 to +117.5 | +22.6 | +34.6 | -36.4 | 11 | 11 | 11 |
| [2009-05-28](2009-05-28/analysis.json) · Q2 FY2009 · FY2008 $1.28 | 14 | 14 | +56.2 | +6.3 to +94.9 | +11.8 | +39.4 | -36.4 | 10 | 11 | 11 |
| [2009-09-03](2009-09-03/analysis.json) · Q3 FY2009 · FY2008 $1.28 | 15 | 15 | +19.4 | +14.5 to +80.8 | +4.6 | +23.2 | -38.0 | 4 | 13 | 10 |
| [2009-12-18](2009-12-18/analysis.json) · Q4 FY2009 · FY2008 $1.28 | 3 | 3 | +37.0 | +34.8 to +51.9 | +20.4 | +42.9 | -38.0 | 3 | 3 | 3 |

## 2010–2013 · The stock moved ahead of recognized revenue

**The Red Dead Redemption quarter looked better before the final close.** The [September 3, 2010 report](2010-09-03/report.txt) cited shipments of more than 6.9 million units and 273% sales growth. The $9.50 entry rose to $17.41 in May 2011, then fell to $7.82 on August 2, 2012. Its [two-year return](2010-09-03/outcome.json) was +7.9%, against +38.2% to the average close in year two. None of the 36 CHEAP starts from June 10, 2010 through February 10, 2011 passed either test. Twenty-eight still had positive M12–24.

The move from an October to a March year-end made the figures harder to interpret. The [October quarter](2010-12-17/report.txt) could inform signals. The overlapping twelve-month $0.58 profit and five-month transition loss stayed out of annual EPS. Discontinued distribution cut the carried FY2008 profit from $1.28 to $1.22 in the [December 23 observation](2010-12-23/analysis.json). Two missing prior-quarter comparisons left 23 weeks using reported sales growth in place of the outlook.

On [May 20, 2011](2011-05-20/analysis.json) the stock cost $16.88 on that $1.22. Six days later [FY2011’s $0.62](2011-05-26/analysis.json) took over. The stock was down 12 cents but the multiple rose from 13.8× to 27.0×. FAIR became RICH. Ten of the first eleven warnings held. The last ten warnings of that 62-week RICH run all failed.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2010–2013 | 209 | 209 | +45.6 | -15.5 to +186.3 | +12.7 | +41.2 | -38.0 | 120 | 115 | 134 |
| CHEAP | 144 | 144 | +65.5 | -15.5 to +186.3 | +35.0 | +54.0 | -22.3 | 99 | 101 | 101 |
| FAIR | 13 | 13 | -3.0 | -8.1 to +56.4 | -24.8 | -23.4 | -55.1 | 2 | 2 | 0 |
| RICH | 52 | 52 | +26.4 | -4.4 to +71.9 | -20.9 | +9.6 | -51.9 | 19 | 12 | 33 |
| 2010 · CHEAP · BUY | 52 | 52 | +9.2 | -15.5 to +74.4 | -18.1 | +36.9 | -46.9 | 16 | 18 | 18 |
| 2011 · CHEAP · BUY | 5 | 5 | -3.1 | -11.4 to +5.7 | -22.4 | -2.5 | -55.1 | 0 | 0 | 0 |
| 2011 · CHEAP · ACCUMULATE | 4 | 4 | +1.8 | -2.5 to +5.6 | -22.1 | -21.4 | -55.1 | 0 | 0 | 0 |
| 2011 · FAIR · ACCUMULATE | 11 | 11 | -4.0 | -8.1 to +2.9 | -24.8 | -24.0 | -55.1 | 0 | 0 | 0 |
| 2011 · RICH · AVOID | 32 | 32 | +22.9 | -4.4 to +71.9 | -23.2 | +7.4 | -51.9 | 8 | 5 | 24 |
| 2012 · RICH · AVOID | 20 | 20 | +34.0 | +13.1 to +70.6 | -4.9 | +9.9 | -51.5 | 11 | 7 | 9 |
| 2012 · CHEAP · BUY | 32 | 32 | +122.3 | +70.7 to +186.3 | +74.9 | +86.5 | -16.3 | 32 | 32 | 32 |
| 2013 · CHEAP · BUY | 39 | 39 | +84.1 | +51.1 to +133.3 | +54.7 | +60.8 | -22.3 | 39 | 39 | 39 |
| 2013 · FAIR · BUY | 2 | 2 | +54.4 | +52.4 to +56.4 | +19.4 | +48.4 | -21.2 | 2 | 2 | 0 |
| 2013 · CHEAP · ACCUMULATE | 12 | 12 | +66.0 | +53.4 to +86.7 | +39.2 | +47.1 | -22.3 | 12 | 12 | 12 |

The low in that September 2010 path was itself a [CHEAP entry on August 2, 2012](2012-08-02/report.txt). The quarter containing Max Payne 3 showed a $110.8 million loss and an operating margin of −44.6%. The proxy fell to 1.30. But $225 million of guided quarterly sales against $107 million implied more than a doubling. BASE rose from [$6.56](2012-07-27/analysis.json) to $54.47 on the same $0.62 EPS. The [return of 186.3%](2012-08-02/outcome.json) rewarded the reversal. The preceding RICH week also [gained 158.4%](2012-07-27/outcome.json).

The proxy hit its series high of 3.70 again with the [November 1 report](2012-11-01/report.txt), led by Borderlands 2. Just three reports achieved that score. The 13 starts on Grand Theft Auto IV in 2008 and the 15 on Red Dead Redemption in 2010 all missed both performance tests. The 14 on this report all passed both, despite a still negative operating margin. The signal recognized a surge in activity. The returns depended on what followed.

**Grand Theft Auto V produced three very different readings.** The [September 20, 2013 filing record](2013-09-20/report.txt) put worldwide retail sales above $1 billion in three days. The [October 31 report](2013-10-31/report.txt) showed adjusted quarterly revenue of $1.269 billion, up 340.4%, alongside GAAP revenue of just $149 million, down 45.5%. The proxy fell to 1.50. The following [February report](2014-02-05/report.txt) showed GAAP revenue of $1.864 billion, up 348.3%, and a 3.30 proxy. The stock cost $17.91 and $18.00 on the two observation dates. Both the [October](2013-10-31/outcome.json) and [February](2014-02-05/outcome.json) entries gained 85.4%. FAIR and RICH both missed. All 53 starts in 2013 passed both performance tests.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2010-01-08](2010-01-08/analysis.json) · Q4 FY2009 · FY2008 $1.28 | 8 | 8 | +62.1 | +41.7 to +74.4 | +34.6 | +52.7 | -38.0 | 8 | 8 | 8 |
| [2010-03-05](2010-03-05/analysis.json) · Q1 FY2010 · FY2008 $1.28 | 14 | 14 | +34.8 | -1.2 to +61.0 | +11.4 | +38.0 | -38.0 | 8 | 10 | 10 |
| [2010-06-10](2010-06-10/analysis.json) · Q2 FY2010 · FY2008 $1.28 | 12 | 12 | -1.3 | -15.5 to +22.2 | -30.6 | +40.0 | -48.9 | 0 | 0 | 0 |
| [2010-09-03](2010-09-03/analysis.json) · Q3 FY2010 · FY2008 $1.28 | 15 | 15 | +7.6 | -0.9 to +13.4 | -20.8 | +21.1 | -55.1 | 0 | 0 | 0 |
| [2010-12-17](2010-12-17/analysis.json) · Three months to October 2010 · FY2008 $1.28 | 1 | 1 | -2.6 | — | -22.0 | -4.4 | -55.1 | 0 | 0 | 0 |
| [2010-12-23](2010-12-23/analysis.json) · Three months to October 2010 · FY2008 $1.22 | 7 | 7 | -6.4 | -11.4 to +5.7 | -24.4 | -2.5 | -55.1 | 0 | 0 | 0 |
| [2011-02-10](2011-02-10/analysis.json) · Q3 FY2011 · FY2008 $1.22 | 15 | 15 | -2.5 | -8.1 to +5.6 | -24.7 | -23.2 | -55.1 | 0 | 0 | 0 |
| [2011-05-26](2011-05-26/analysis.json) · Q4 FY2011 · FY2011 $0.62 | 11 | 11 | +6.1 | -4.4 to +50.4 | -25.5 | -14.3 | -51.9 | 1 | 1 | 10 |
| [2011-08-10](2011-08-10/analysis.json) · Q1 FY2012 · FY2011 $0.62 | 13 | 13 | +33.8 | +9.1 to +71.9 | -20.8 | +9.9 | -51.9 | 7 | 4 | 6 |
| [2011-11-10](2011-11-10/analysis.json) · Q2 FY2012 · FY2011 $0.62 | 12 | 12 | +20.9 | +13.1 to +28.9 | -25.9 | +13.9 | -51.9 | 0 | 0 | 12 |
| [2012-02-03](2012-02-03/analysis.json) · Q3 FY2012 · FY2011 $0.62 | 16 | 16 | +36.3 | +16.7 to +70.6 | -1.1 | +11.5 | -50.4 | 11 | 7 | 5 |
| [2012-05-24](2012-05-24/analysis.json) · Q4 FY2012 · FY2011 $0.62 | 10 | 10 | +126.9 | +70.7 to +158.4 | +76.4 | +92.3 | -20.6 | 10 | 10 | 10 |
| [2012-08-02](2012-08-02/analysis.json) · Q1 FY2013 · FY2011 $0.62 | 13 | 13 | +120.2 | +93.6 to +186.3 | +75.3 | +89.8 | -16.3 | 13 | 13 | 13 |
| [2012-11-01](2012-11-01/analysis.json) · Q2 FY2013 · FY2011 $0.62 | 14 | 14 | +131.4 | +114.8 to +163.1 | +85.0 | +79.8 | -16.3 | 14 | 14 | 14 |
| [2013-02-07](2013-02-07/analysis.json) · Q3 FY2013 · FY2011 $0.62 | 14 | 14 | +62.2 | +52.4 to +94.5 | +25.0 | +55.0 | -20.2 | 14 | 14 | 12 |
| [2013-05-15](2013-05-15/analysis.json) · Q4 FY2013 · FY2011 $0.62 | 11 | 11 | +78.0 | +51.1 to +91.2 | +48.9 | +54.1 | -22.3 | 11 | 11 | 11 |
| [2013-08-01](2013-08-01/analysis.json) · Q1 FY2014 · FY2011 $0.62 | 13 | 13 | +67.3 | +53.4 to +93.0 | +44.8 | +49.8 | -22.3 | 13 | 13 | 13 |
| [2013-10-31](2013-10-31/analysis.json) · Q2 FY2014 · FY2011 $0.62 | 10 | 10 | +103.2 | +84.1 to +119.3 | +87.2 | +66.8 | -22.3 | 10 | 10 | 10 |

## 2014–2017 · A profit that lasted longer in the model than in the accounts

Grand Theft Auto products contributed 68.9% of FY2014 sales. The annual profit of $3.20 replaced $0.62 on [May 15, 2014](2014-05-15/analysis.json). The proxy fell to 1.80, yet TTWO became CHEAP at $18.81 and EPP rose from $12.40 to $38.40. FY2015 and FY2016 losses kept $3.20 in place for 116 starts through July 29, 2016. All 116 cleared both tests. Only [April 1, 2016](2016-04-01/analysis.json) was FAIR.

The opening example begins on [August 7, 2014](2014-08-07/report.txt). Management expected $95–110 million of deferral-adjusted sales in the coming quarter against $1.269 billion in the launch comparison. The model’s annual EPS growth assumption of −96.9%, repeated twice, reduced $3.20 to less than half a cent. Rounding EPS before multiplication produced **a zero BASE price** for twelve weeks. With no consecutive profitable years available in this history, BEAR used flat EPS and came to $16.96. The conservative case also floors growth at zero. Its projected return was **+149.6%** even as BASE implied a total loss.

**How much downside did BEAR miss?** That quarter supplied just 7.3% of the full-year revenue midpoint. At the FY2014 mix, offsetting a 1% fall in Grand Theft Auto revenue required 2.22% growth from every other title combined. Carrying the weak quarter through two years produced the lowest scenario. At $20.51 the return to BEAR was −17.3%. Measuring downside to the zero BASE price instead raised Ratio B from 0.03× to 0.20×. The $123.75 BULL case kept the legacy tier at BUY even against a complete loss. Across all 78 inversions using the lowest scenario in Ratio B changed no tier. The confidence implied by that stability depends on very large modeled upside.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014–2017 | 208 | 208 | +102.8 | +1.4 to +262.9 | +85.2 | +79.0 | -22.3 | 191 | 194 | 151 |
| CHEAP | 137 | 137 | +116.9 | +35.1 to +262.9 | +100.2 | +72.9 | -22.3 | 137 | 137 | 137 |
| FAIR | 18 | 18 | +201.1 | +159.6 to +225.5 | +165.0 | +162.4 | -25.3 | 18 | 18 | 0 |
| RICH | 53 | 53 | +52.1 | +1.4 to +185.1 | +28.5 | +79.9 | -38.7 | 36 | 39 | 14 |
| 2014 · CHEAP · BUY | 51 | 51 | +80.3 | +58.6 to +108.4 | +69.7 | +54.3 | -22.3 | 51 | 51 | 51 |
| 2015 · CHEAP · BUY | 53 | 53 | +164.6 | +74.7 to +257.1 | +145.2 | +87.4 | -13.2 | 53 | 53 | 53 |
| 2016 · CHEAP · BUY | 23 | 23 | +212.1 | +183.3 to +262.9 | +177.6 | +163.4 | -25.3 | 23 | 23 | 23 |
| 2016 · FAIR · BUY | 6 | 6 | +189.8 | +159.6 to +225.5 | +154.2 | +163.4 | -25.3 | 6 | 6 | 0 |
| 2016 · RICH · BUY | 1 | 1 | +157.4 | — | +125.7 | +149.2 | -23.1 | 1 | 1 | 0 |
| 2016 · FAIR · WATCHLIST | 12 | 12 | +201.1 | +168.5 to +217.3 | +165.0 | +161.4 | -25.3 | 12 | 12 | 0 |
| 2016 · RICH · AVOID | 10 | 10 | +123.6 | +103.2 to +185.1 | +99.0 | +139.7 | -25.3 | 10 | 10 | 0 |
| 2017 · RICH · AVOID | 42 | 42 | +41.5 | +1.4 to +111.3 | +17.0 | +24.7 | -38.7 | 25 | 28 | 14 |
| 2017 · CHEAP · ACCUMULATE | 9 | 9 | +48.8 | +35.1 to +57.2 | +25.9 | +45.1 | -38.7 | 9 | 9 | 9 |
| 2017 · CHEAP · BUY | 1 | 1 | +54.6 | — | +29.4 | +52.1 | -38.7 | 1 | 1 | 1 |

**The same rule overshot in the other direction in 2015.** The [August 12](2015-08-12/report.txt) outlook compared a $300 million midpoint with $135.4 million. The [November 6](2015-11-06/report.txt) midpoint rose to $425 million, but the prior comparison jumped to $954 million. BASE collapsed from $209.38 to $7.80. Both entries were CHEAP and both more than doubled. The [$89.30 exit](2015-08-12/outcome.json) landed at BEAR. The [$107 exit](2015-11-06/outcome.json) exceeded XBULL. Even the closest scenario depended on which prior-year release the next quarter had to match.

The [August 5, 2016 report](2016-08-05/report.txt) returned to GAAP revenue guidance and brought in a positive FY2017 EPS outlook of $1.98–2.29. Bookings fell 28.4% while reported revenue rose 13.2%. With only 848 daily P/Es in the 8.8-year span, the 90th percentile was 21.5×. The smaller denominator and a $2.94 upside EPS projection left XBULL at $63.21. All 52 starts in 2016 eventually exceeded their highest case, including all 22 RICH calls.

On [May 24, 2017](2017-05-24/report.txt), the amended release put recurrent spending at 24% of revenue, down from the original 26% disclosure. The much larger valuation change came from the $4.50 FY2018 EPS midpoint. By [August 4](2017-08-04/report.txt) that midpoint was $1.125. Recurrent spending had reached 41%, the proxy had improved from 2.95 to 3.35, and EPP had fallen from $54 to $13.50. CHEAP became RICH. The August [gain of 38.7%](2017-08-04/outcome.json) exceeded May’s [35.1%](2017-05-24/outcome.json). The warning worked better later. All eight November and December starts on the $0.675 midpoint lagged SPY and missed the hurdle.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2014-01-10](2014-01-10/analysis.json) · Q2 FY2014 · FY2011 $0.62 | 4 | 4 | +82.8 | +80.9 to +91.1 | +73.0 | +63.3 | -22.3 | 4 | 4 | 4 |
| [2014-02-05](2014-02-05/analysis.json) · Q3 FY2014 · FY2011 $0.62 | 14 | 14 | +75.7 | +60.0 to +85.4 | +59.5 | +54.1 | -22.3 | 14 | 14 | 14 |
| [2014-05-15](2014-05-15/analysis.json) · Q4 FY2014 · FY2014 $3.20 | 12 | 12 | +81.2 | +58.6 to +99.9 | +67.8 | +55.2 | -22.3 | 12 | 12 | 12 |
| [2014-08-07](2014-08-07/analysis.json) · Q1 FY2015 · FY2014 $3.20 | 12 | 12 | +95.5 | +84.9 to +108.4 | +81.0 | +59.4 | -22.3 | 12 | 12 | 12 |
| [2014-10-31](2014-10-31/analysis.json) · Q2 FY2015 · FY2014 $3.20 | 14 | 14 | +75.8 | +69.0 to +89.5 | +61.9 | +41.3 | -22.3 | 14 | 14 | 14 |
| [2015-02-05](2015-02-05/analysis.json) · Q3 FY2015 · FY2014 $3.20 | 15 | 15 | +134.0 | +87.5 to +180.6 | +115.0 | +78.5 | -13.2 | 15 | 15 | 15 |
| [2015-05-20](2015-05-20/analysis.json) · Q4 FY2015 · FY2014 $3.20 | 12 | 12 | +162.3 | +144.4 to +187.7 | +141.7 | +81.8 | -13.2 | 12 | 12 | 12 |
| [2015-08-12](2015-08-12/analysis.json) · Q1 FY2016 · FY2014 $3.20 | 12 | 12 | +231.1 | +195.1 to +247.8 | +202.1 | +113.5 | -11.4 | 12 | 12 | 12 |
| [2015-11-06](2015-11-06/analysis.json) · Q2 FY2016 · FY2014 $3.20 | 13 | 13 | +229.8 | +179.8 to +262.9 | +192.0 | +123.6 | -14.2 | 13 | 13 | 13 |
| [2016-02-05](2016-02-05/analysis.json) · Q3 FY2016 · FY2014 $3.20 | 15 | 15 | +207.7 | +157.4 to +251.5 | +168.8 | +161.8 | -21.3 | 15 | 15 | 8 |
| [2016-05-20](2016-05-20/analysis.json) · Q4 FY2016 · FY2014 $3.20 | 11 | 11 | +212.1 | +188.7 to +227.6 | +178.3 | +165.1 | -25.3 | 11 | 11 | 11 |
| [2016-08-05](2016-08-05/analysis.json) · Q1 FY2017 · FY2017E $2.13 | 13 | 13 | +199.8 | +168.5 to +217.3 | +163.9 | +159.8 | -25.3 | 13 | 13 | 0 |
| [2016-11-04](2016-11-04/analysis.json) · Q2 FY2017 · FY2017E $1.94 | 14 | 14 | +110.7 | +93.1 to +165.8 | +92.5 | +134.3 | -26.4 | 14 | 14 | 0 |
| [2017-02-09](2017-02-09/analysis.json) · Q3 FY2017 · FY2017E $1.20 | 15 | 15 | +56.3 | +45.7 to +73.4 | +33.6 | +91.3 | -38.7 | 15 | 15 | 0 |
| [2017-05-24](2017-05-24/analysis.json) · Q4 FY2017 · FY2018E $4.50 | 10 | 10 | +50.4 | +35.1 to +57.2 | +25.9 | +46.4 | -38.7 | 10 | 10 | 10 |
| [2017-08-04](2017-08-04/analysis.json) · Q1 FY2018 · FY2018E $1.12 | 14 | 14 | +25.8 | +7.3 to +44.3 | +1.7 | +8.7 | -38.7 | 5 | 8 | 6 |
| [2017-11-09](2017-11-09/analysis.json) · Q2 FY2018 · FY2018E $0.68 | 8 | 8 | +9.6 | +1.4 to +15.8 | -13.1 | -0.3 | -38.7 | 0 | 0 | 8 |

## 2018–2021 · A useful warning after two more years of gains

Take the $123.41 exit from the 2016 example as a new entry on [August 3, 2018](2018-08-03/analysis.json). The stock was again RICH. It [gained 35.9%](2018-08-03/outcome.json) over the next two years, beating SPY by 16 points. The average close in year two was just 3.0% above entry. The final close, $167.69, was the highest in that entire window. Of the 44 RICH starts in 2018, only five cleared the hurdle but 27 beat SPY. A hurdle miss alone was insufficient for the warning to count as correct.

**Red Dead Redemption 2 brought another jump in reported sales.** On [November 9, 2018](2018-11-09/report.txt), Take-Two guided to quarterly revenue of $1.10–1.15 billion against $481 million, with prior periods left on their original basis after adoption of Topic 606. BASE reached $486.08. By [February 7, 2019](2019-02-07/report.txt), reported revenue led by Red Dead Redemption 2 reached $1.249 billion. Annual EPS guidance rose from $1.73–1.98 to $3.07–3.18. Even as earnings improved, the smaller growth assumption for the following quarter cut BASE to $161.25. At $96.39 the stock became CHEAP. All 14 starts on that report beat SPY. Just one of the 13 CHEAP starts on the [August report](2019-08-07/report.txt) did so. Only five of the 52 starts in 2019 beat SPY over three years.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018–2021 | 209 | 209 | +14.0 | -50.7 to +118.0 | -13.9 | +4.6 | -38.7 | 64 | 67 | 140 |
| CHEAP | 62 | 62 | +43.8 | -17.1 to +118.0 | -8.0 | +45.3 | -31.9 | 41 | 26 | 41 |
| FAIR | 30 | 30 | +42.4 | -40.7 to +99.0 | -1.3 | +30.5 | -25.4 | 18 | 14 | 9 |
| RICH | 117 | 117 | -10.4 | -50.7 to +41.0 | -18.0 | -8.2 | -51.4 | 5 | 27 | 90 |
| 2018 · RICH · AVOID | 23 | 23 | +10.2 | -2.3 to +28.8 | +2.6 | +3.5 | -38.7 | 0 | 12 | 11 |
| 2018 · RICH · WATCHLIST | 21 | 21 | +23.9 | +12.9 to +41.0 | +3.6 | +3.7 | -38.7 | 5 | 15 | 6 |
| 2018 · FAIR · ACCUMULATE | 3 | 3 | +42.5 | +41.5 to +64.6 | +9.9 | +22.3 | -25.7 | 3 | 3 | 2 |
| 2018 · FAIR · BUY | 5 | 5 | +88.7 | +62.3 to +99.0 | +37.5 | +38.4 | -25.4 | 5 | 5 | 0 |
| 2019 · CHEAP · BUY | 42 | 42 | +57.8 | +14.0 to +118.0 | +4.2 | +49.9 | -25.9 | 33 | 23 | 33 |
| 2019 · FAIR · ACCUMULATE | 1 | 1 | +89.4 | — | +38.8 | +36.5 | -25.4 | 1 | 1 | 0 |
| 2019 · FAIR · BUY | 9 | 9 | +51.2 | +42.0 to +91.5 | +2.1 | +50.3 | -25.4 | 9 | 5 | 7 |
| 2020 · CHEAP · BUY | 15 | 15 | +34.3 | -2.6 to +55.5 | -14.9 | +44.3 | -33.0 | 8 | 3 | 8 |
| 2020 · CHEAP · ACCUMULATE | 5 | 5 | +6.7 | -17.1 to +17.4 | -47.9 | +29.9 | -38.3 | 0 | 0 | 0 |
| 2020 · RICH · AVOID | 20 | 20 | -27.0 | -50.7 to -5.4 | -51.0 | -13.0 | -51.4 | 0 | 0 | 20 |
| 2020 · RICH · WATCHLIST | 13 | 13 | -23.6 | -41.9 to -1.5 | -42.5 | -8.2 | -51.4 | 0 | 0 | 13 |
| 2021 · RICH · AVOID | 38 | 38 | -15.3 | -50.2 to -4.8 | -18.1 | -30.0 | -51.5 | 0 | 0 | 38 |
| 2021 · RICH · WATCHLIST | 2 | 2 | -43.3 | -44.4 to -42.3 | -51.0 | -37.7 | -52.6 | 0 | 0 | 2 |
| 2021 · FAIR · WATCHLIST | 5 | 5 | -33.8 | -40.7 to -29.1 | -37.8 | -34.6 | -51.5 | 0 | 0 | 0 |
| 2021 · FAIR · ACCUMULATE | 7 | 7 | -31.5 | -35.0 to -25.0 | -34.8 | -29.9 | -51.5 | 0 | 0 | 0 |

The [May 15, 2020 CHEAP entry](2020-05-15/analysis.json) suffered the largest relative loss in the study. A $132.54 entry rose to $213.34 in February 2021 and fell to $109.93 at the [two-year close](2020-05-15/outcome.json). M12–24 was +22.9%, TR was −17.1% and the lag was 61.4 points.

By [August 5, 2020](2020-08-05/report.txt) bookings were up 135.9%, revenue 53.8% and recurrent spending accounted for 58% of revenue. The contemporaneous 10-Q corrected prior marketing to $91.821 million, putting marketing growth 61.5 points below sales growth. Yet paying $176.02 required 55.5× guided EPS. This RICH call [held](2020-08-05/outcome.json) with a 27.8% loss. Every RICH start in 2020 and 2021 held, and all 105 starts across both years lagged SPY at three years.

A tenth of a point mattered at the **FAIR boundary**. On [February 19, 2021](2021-02-19/analysis.json) and [February 26](2021-02-26/analysis.json), EPS was $4.13 and the proxy 2.50. The price fell from $194.86 to $184.46. Conservative return improved from −19.5% to −14.9%, just beyond the −15% cutoff for a RICH warning at that small adjusted gap. The FAIR week [lost 40.7%](2021-02-26/outcome.json), barely better than the preceding [42.3% loss](2021-02-19/outcome.json). All twelve FAIR starts in 2021 failed.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2018-01-05](2018-01-05/analysis.json) · Q2 FY2018 · FY2018E $0.68 | 5 | 5 | +5.0 | +2.4 to +10.1 | -13.5 | -4.4 | -38.7 | 0 | 0 | 5 |
| [2018-02-09](2018-02-09/analysis.json) · Q3 FY2018 · FY2018E $1.55 | 14 | 14 | +12.2 | -2.3 to +28.2 | +6.9 | +9.2 | -38.7 | 0 | 9 | 5 |
| [2018-05-18](2018-05-18/analysis.json) · Q4 FY2018 · FY2019E $1.67 | 11 | 11 | +18.9 | +12.9 to +29.9 | +2.2 | +4.2 | -38.7 | 0 | 7 | 4 |
| [2018-08-03](2018-08-03/analysis.json) · Q1 FY2019 · FY2019E $1.57 | 14 | 14 | +28.5 | +16.7 to +41.0 | +4.8 | +1.6 | -38.7 | 5 | 11 | 3 |
| [2018-11-09](2018-11-09/analysis.json) · Q2 FY2019 · FY2019E $1.85 | 13 | 13 | +88.7 | +41.5 to +99.0 | +37.5 | +38.4 | -25.4 | 13 | 13 | 4 |
| [2019-02-07](2019-02-07/analysis.json) · Q3 FY2019 · FY2019E $3.12 | 14 | 14 | +90.4 | +63.5 to +118.0 | +45.5 | +74.0 | -25.4 | 14 | 14 | 14 |
| [2019-05-15](2019-05-15/analysis.json) · Q4 FY2019 · FY2020E $3.52 | 12 | 12 | +54.7 | +42.0 to +76.2 | +6.1 | +55.0 | -25.4 | 12 | 8 | 12 |
| [2019-08-07](2019-08-07/analysis.json) · Q1 FY2020 · FY2020E $3.83 | 13 | 13 | +26.1 | +14.0 to +57.2 | -32.6 | +40.6 | -30.2 | 4 | 1 | 4 |
| [2019-11-08](2019-11-08/analysis.json) · Q2 FY2020 · FY2020E $3.50 | 13 | 13 | +38.0 | +12.8 to +58.3 | -11.7 | +43.3 | -31.9 | 9 | 1 | 9 |
| [2020-02-07](2020-02-07/analysis.json) · Q3 FY2020 · FY2020E $3.48 | 15 | 15 | +31.6 | -17.1 to +55.5 | -45.8 | +44.3 | -33.5 | 7 | 3 | 7 |
| [2020-05-22](2020-05-22/analysis.json) · Q4 FY2020 · FY2021E $2.73 | 11 | 11 | -13.5 | -19.1 to -1.5 | -41.1 | +10.5 | -51.4 | 0 | 0 | 11 |
| [2020-08-05](2020-08-05/analysis.json) · Q1 FY2021 · FY2021E $3.17 | 13 | 13 | -26.2 | -33.4 to -16.8 | -42.7 | -11.2 | -51.4 | 0 | 0 | 13 |
| [2020-11-06](2020-11-06/analysis.json) · Q2 FY2021 · FY2021E $3.36 | 14 | 14 | -46.4 | -50.7 to -36.8 | -55.8 | -34.9 | -56.1 | 0 | 0 | 14 |
| [2021-02-10](2021-02-10/analysis.json) · Q3 FY2021 · FY2021E $4.13 | 14 | 14 | -32.0 | -44.4 to -25.0 | -35.6 | -33.6 | -51.5 | 0 | 0 | 2 |
| [2021-05-20](2021-05-20/analysis.json) · Q4 FY2021 · FY2022E $2.08 | 11 | 11 | -18.4 | -28.1 to -12.0 | -22.9 | -32.0 | -51.5 | 0 | 0 | 11 |
| [2021-08-04](2021-08-04/analysis.json) · Q1 FY2022 · FY2022E $2.08 | 13 | 13 | -11.7 | -25.7 to -5.8 | -15.1 | -24.0 | -51.5 | 0 | 0 | 13 |
| [2021-11-05](2021-11-05/analysis.json) · Q2 FY2022 · FY2022E $2.88 | 9 | 9 | -9.0 | -25.8 to -4.8 | -12.2 | -25.0 | -48.6 | 0 | 0 | 9 |

## 2022–2026 · A loss after Zynga made the shares look cheaper

**The first combined results raised the model’s EPS.** On [August 5, 2022](2022-08-05/report.txt) the model still used standalone annual guidance of $1.90–2.15. The [August 10 report](2022-08-10/report.txt) included 39 days of Zynga and forecast a $2.50–2.75 loss. The model reverted to the last profitable year, FY2022 at $3.58. The price fell just $3.37, but P/E dropped from 62.8× to 34.6× and EPP rose from $62.77 to $100.24. Growth against standalone sales helped lift BASE from $80.79 to $348.29. RICH became CHEAP despite a weaker proxy.

All 13 starts on that first combined report subsequently fell through EPP and lagged SPY. On [November 9](2022-11-09/report.txt) management guided to an even larger annual loss, but the stock cost $94.09, just $1.01 above the new floor. Its [two-year return](2022-11-09/outcome.json) was +89.1%. The 27 consecutive CHEAP starts from then through May 12, 2023 all passed both tests. None broke the floor.

The [May 19, 2023](2023-05-19/report.txt) and [August 10](2023-08-10/report.txt) outlooks both put annual revenue at $5.37–5.47 billion. Their next-quarter midpoints rose from $1.235 billion to $1.285 billion. The comparison quarter now included a full period of Zynga, lifting the prior sales base from $1.102 billion to $1.394 billion. BASE fell from $165.06 to $112.00. The August RICH call [missed](2023-08-10/outcome.json) with a 57% gain. Every 2023 entry beat SPY at two years, including all 25 RICH starts. Of the 50 with three-year results only 13 still beat it.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022–2026 | 258 | 155 | +47.2 | -10.1 to +94.0 | +4.3 | +41.3 | -27.4 | 100 | 94 | 92 |
| CHEAP | 61 | 58 | +64.2 | +17.0 to +94.0 | +21.0 | +46.3 | -25.1 | 48 | 41 | 48 |
| FAIR | 26 | 13 | +30.9 | +16.1 to +89.1 | -3.1 | +40.7 | -27.7 | 6 | 5 | 11 |
| RICH | 171 | 84 | +37.2 | -10.1 to +86.6 | +2.1 | +31.7 | -27.4 | 46 | 48 | 33 |
| 2022 · RICH · AVOID | 28 | 28 | +6.3 | -10.1 to +28.9 | -20.3 | +4.2 | -33.5 | 0 | 1 | 27 |
| 2022 · FAIR · WATCHLIST | 2 | 2 | +25.2 | +20.7 to +29.8 | -2.6 | +25.7 | -31.5 | 0 | 1 | 2 |
| 2022 · FAIR · ACCUMULATE | 1 | 1 | +30.9 | — | -2.0 | +34.1 | -31.5 | 0 | 0 | 1 |
| 2022 · CHEAP · BUY | 21 | 21 | +36.3 | +17.0 to +89.1 | -13.1 | +37.4 | -25.5 | 12 | 8 | 12 |
| 2023 · CHEAP · BUY | 19 | 19 | +78.3 | +63.5 to +94.0 | +33.8 | +42.6 | -20.0 | 19 | 19 | 19 |
| 2023 · RICH · AVOID | 32 | 32 | +64.8 | +49.1 to +86.6 | +19.6 | +41.4 | -20.0 | 32 | 32 | 0 |
| 2023 · FAIR · WATCHLIST | 1 | 1 | +89.1 | — | +18.8 | +61.1 | -20.0 | 1 | 1 | 0 |
| 2024 · RICH · AVOID | 18 | 18 | +42.8 | +26.3 to +62.6 | +3.4 | +54.1 | -27.4 | 14 | 13 | 2 |
| 2024 · FAIR · AVOID | 1 | 1 | +50.8 | — | +4.5 | +65.2 | -27.7 | 1 | 1 | 1 |
| 2024 · CHEAP · BUY | 18 | 18 | +52.3 | +31.6 to +70.2 | +13.3 | +51.9 | -27.7 | 17 | 14 | 17 |
| 2024 · FAIR · BUY | 8 | 8 | +31.7 | +16.1 to +50.3 | -6.2 | +42.4 | -27.7 | 4 | 2 | 7 |
| 2024 · RICH · BUY | 1 | 1 | +20.8 | — | -4.6 | +26.0 | -27.7 | 0 | 0 | 1 |
| 2024 · RICH · ACCUMULATE | 6 | 5 | +22.2 | +11.6 to +25.1 | -1.1 | +18.7 | -27.7 | 0 | 2 | 3 |
| 2025 · RICH · ACCUMULATE | 23 | 0 | — | — | — | — | — | — | — | — |
| 2025 · FAIR · BUY | 1 | 0 | — | — | — | — | — | — | — | — |
| 2025 · RICH · WATCHLIST | 28 | 0 | — | — | — | — | — | — | — | — |
| 2026 · RICH · WATCHLIST | 2 | 0 | — | — | — | — | — | — | — | — |
| 2026 · RICH · ACCUMULATE | 3 | 0 | — | — | — | — | — | — | — | — |
| 2026 · FAIR · ACCUMULATE | 3 | 0 | — | — | — | — | — | — | — | — |
| 2026 · CHEAP · BUY | 3 | 0 | — | — | — | — | — | — | — | — |
| 2026 · FAIR · BUY | 9 | 0 | — | — | — | — | — | — | — | — |
| 2026 · RICH · AVOID | 30 | 0 | — | — | — | — | — | — | — | — |

**An old hit left the history in 2024.** Compare [May 10](2024-05-10/report.txt) with [May 17](2024-05-17/report.txt). The quarter included $2.177 billion of goodwill impairment. The $3.58 earnings denominator survived. But FY2014’s $3.20 dropped out of the historical growth calculation, and two loss years made $0.72 in FY2017 the new starting point. The annual growth rate to FY2022 rose from 1.4% to 37.8%. BULL rose from $185.84 to $352.92, while the assumed multiple moved just 1.4 turns. Ratio B fell from 2.26 to 0.46. The switch from RICH to CHEAP coincided with [51.1%](2024-05-10/outcome.json) and [64.0%](2024-05-17/outcome.json) gains, respectively. The growth calculation still ended in FY2022, before Zynga.

The [May 2, 2025 notice](2025-05-02/report.txt) moved Grand Theft Auto VI to May 2026. A [November 7 update](2025-11-07/report.txt) moved it again to November 2026. The first entry [rose 16.8% in six months](2025-05-02/outcome.json) but lost 1.6% over one year. The second [lost 7.4%](2025-11-07/outcome.json) over one year. These windows cover many other developments. Neither measures the announcement’s immediate price effect.

**How much of the loss came from goodwill?** In the [May 23, 2025 report](2025-05-23/report.txt), adding $3,545.2 million of impairment back to FY2025 operating income still left a loss of $845.9 million, or 15.0% of revenue. Recovering the $3.58 used in P/E would have required a 10.55% net margin at the FY2026 sales midpoint and the latest diluted share count. The company guided to a $2.62 loss at midpoint. The opposite extreme, carrying the heavily impaired net margin into the two-year BULL bridge with just 40 basis points of improvement, gave a $31.35 loss per share. The positive $6.80 BULL scenario required a 17.16% net margin on those same sales and shares. Treat that gap as a measure of how much profit recovery the valuation assumes.

**A percentile jumped before the launch.** The $3.58 figure lasted 197 weeks, including 123 completed two-year paths. All 123 finished above entry, yet 31 lagged SPY. From [May 15, 2026](2026-05-15/analysis.json) to [May 22](2026-05-22/report.txt), a positive $0.55–0.75 FY2027 outlook pushed P/E from 67.7× to 350.1× as the price fell. EPP dropped from $132.46 to $22.75. The low denominator then began to change the stock’s own P/E distribution.

On [October 30](2026-10-30/report.txt), 148 of 1,512 eligible daily P/Es used FY2027 earnings. By [November 6](2026-11-06/report.txt) that count reached 153. Every one exceeded the highest multiple in the older years. The [builder](../../../retro/build_ttwo.py) selects the 153rd highest observation for the 90th percentile at this sample size. It moved from 82.4× to **292.6×**, the October 30 close of $190.17 divided by $0.65. With projected EPS unchanged at $2.62, XBULL went from $215.89 to $766.61. Five trading sessions had put the current fiscal year in control of the highest scenario.

The [November 20 notice](2026-11-20/report.txt) reported $3.79 billion in estimated first-day retail sales. The model kept the publisher’s quarterly revenue guidance of $3.27–3.42 billion and EPS midpoint of $0.66 for the full year. As with the 2013 launch, the two sales numbers measure different transactions. No six-month result is available for this entry.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2022-01-07](2022-01-07/analysis.json) · Q2 FY2022 · FY2022E $2.88 | 5 | 5 | -1.0 | -4.6 to +6.0 | -7.8 | -17.0 | -46.6 | 0 | 1 | 4 |
| [2022-02-09](2022-02-09/analysis.json) · Q3 FY2022 · FY2022E $3.15 | 14 | 14 | -2.2 | -10.1 to +30.9 | -20.3 | -5.0 | -40.2 | 0 | 1 | 14 |
| [2022-05-18](2022-05-18/analysis.json) · Q4 FY2022 · FY2023E $2.02 | 12 | 12 | +22.3 | +9.7 to +28.9 | -22.4 | +17.9 | -31.5 | 0 | 0 | 12 |
| [2022-08-10](2022-08-10/analysis.json) · Q1 FY2023 · FY2022 $3.58 | 13 | 13 | +26.1 | +17.0 to +50.1 | -22.8 | +23.4 | -25.5 | 4 | 0 | 4 |
| [2022-11-09](2022-11-09/analysis.json) · Q2 FY2023 · FY2022 $3.58 | 13 | 13 | +80.4 | +64.4 to +89.1 | +23.5 | +51.5 | -20.0 | 13 | 13 | 13 |
| [2023-02-08](2023-02-08/analysis.json) · Q3 FY2023 · FY2022 $3.58 | 14 | 14 | +80.7 | +63.5 to +94.0 | +36.4 | +41.5 | -20.0 | 14 | 14 | 14 |
| [2023-05-19](2023-05-19/analysis.json) · Q4 FY2023 · FY2022 $3.58 | 12 | 12 | +65.2 | +49.1 to +74.2 | +23.1 | +30.4 | -20.0 | 12 | 12 | 0 |
| [2023-08-10](2023-08-10/analysis.json) · Q1 FY2024 · FY2022 $3.58 | 13 | 13 | +79.7 | +57.0 to +89.1 | +22.7 | +48.4 | -20.0 | 13 | 13 | 0 |
| [2023-11-10](2023-11-10/analysis.json) · Q2 FY2024 · FY2022 $3.58 | 13 | 13 | +53.5 | +32.8 to +62.6 | +5.0 | +41.7 | -20.0 | 13 | 12 | 0 |
| [2024-02-09](2024-02-09/analysis.json) · Q3 FY2024 · FY2022 $3.58 | 14 | 14 | +37.2 | +26.3 to +51.1 | +3.9 | +57.3 | -27.5 | 10 | 10 | 3 |
| [2024-05-17](2024-05-17/analysis.json) · Q4 FY2024 · FY2022 $3.58 | 12 | 12 | +53.5 | +30.1 to +69.1 | +16.0 | +50.6 | -27.7 | 11 | 9 | 12 |
| [2024-08-09](2024-08-09/analysis.json) · Q1 FY2025 · FY2022 $3.58 | 13 | 13 | +37.6 | +16.1 to +70.2 | +0.7 | +48.6 | -27.7 | 10 | 7 | 11 |
| [2024-11-08](2024-11-08/analysis.json) · Q2 FY2025 · FY2022 $3.58 | 13 | 7 | +22.2 | +11.6 to +28.3 | -3.1 | +20.0 | -27.7 | 0 | 2 | 5 |
| [2025-02-07](2025-02-07/analysis.json) · Q3 FY2025 · FY2022 $3.58 | 14 | 0 | — | — | — | — | — | — | — | — |
| [2025-05-16](2025-05-16/analysis.json) · Q4 FY2025 · FY2022 $3.58 | 12 | 0 | — | — | — | — | — | — | — | — |
| [2025-08-08](2025-08-08/analysis.json) · Q1 FY2026 · FY2022 $3.58 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2025-11-07](2025-11-07/analysis.json) · Q2 FY2026 · FY2022 $3.58 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2026-02-05](2026-02-05/analysis.json) · Q3 FY2026 · FY2022 $3.58 | 15 | 0 | — | — | — | — | — | — | — | — |
| [2026-05-22](2026-05-22/analysis.json) · Q4 FY2026 · FY2027E $0.65 | 11 | 0 | — | — | — | — | — | — | — | — |
| [2026-08-07](2026-08-07/analysis.json) · Q1 FY2027 · FY2027E $0.65 | 14 | 0 | — | — | — | — | — | — | — | — |
| [2026-11-11](2026-11-11/analysis.json) · Q2 FY2027 · FY2027E $0.66 | 5 | 0 | — | — | — | — | — | — | — | — |

## Did bookings anticipate next quarter’s revenue?

The [recognition test](../../../retro/generators/ttwo/recognition.py) uses one observation per release from Q2 FY2018, when the ledger first reports Net Bookings. For each of 36 completed pairs, compare next quarter’s actual GAAP revenue growth with three estimates available at the first release. Carry forward either reported revenue growth or net bookings growth, or use the midpoint of the company’s next-quarter GAAP revenue range against the published prior-year figure. All growth rates are year over year. This test ends with [Q2 FY2027 results](2026-11-11/report.txt). The earlier deferral-adjusted revenue, Bookings and Net Sales series stay separate.

Each count measures correct directions. Parentheses give the median absolute error in percentage points. The last line isolates quarters when bookings and recognized revenue moved in opposite directions.

* **Q2 FY2018–Q4 FY2022** · reported revenue 11/19 (18.3 pp), net bookings 10/19 (20.6 pp), management guidance 16/19 (7.0 pp).
* **Q1 FY2023 onward** · reported revenue 12/17 (6.5 pp), net bookings 13/17 (7.4 pp), management guidance 15/17 (3.6 pp).
* **All completed pairs** · reported revenue 23/36 (13.8 pp), net bookings 23/36 (11.7 pp), management guidance 31/36 (4.8 pp).
* **Only opposing signs** · reported revenue 3/6 (13.8 pp), net bookings 3/6 (8.6 pp), management guidance 5/6 (4.1 pp).

The guide was more accurate in both periods, even including the [May 2022 standalone forecast](2022-05-18/report.txt) of 2.7% growth against the [combined business’s 35.5% increase](2022-08-10/report.txt). The split uses the first reporting quarter with Zynga as the new starting point. Adjacent pairs share a release, and last year’s comparison can include a different portfolio of games.

[August 2026](2026-08-07/report.txt) illustrates what bookings contributed. Sales rose 2.0% while bookings fell 2.6%. Next quarter’s revenue dropped 15.6%, closer to management’s projected 18.5% decline. Six disagreements yielded three wins apiece for bookings and revenue. The results support using guidance over a single quarter. They offer little evidence for extrapolating one quarter over two years. On [November 20](2026-11-20/report.txt), the launch quarter alone made up 41.4% of planned sales. Its implied growth of 96.9% compared with just 21.4% for the year.

## Which choices changed the conclusions?

The [sensitivity review](../../../retro/extended_checks.md) repeats each calculation with a single changed assumption. Counts include all 989 starts and overlap across tests. The replays use dated inputs and never consult outcomes.

* Shortening the P/E history to five years changed 217 states and 215 tiers. Using the last profitable actual instead of positive annual guidance changed 163 states and 201 tiers. Both recalculate the P/E distribution. On August 5, 2016, using $3.20 restored CHEAP and BUY. On May 24, 2017, using $0.72 reversed CHEAP to RICH and BUY to AVOID. The substitution fixed the 2016 warning at the cost of missing the 2017 gain.
* Repeating reported sales growth changed 184 states and 148 tiers. On [August 1, 2013](2013-08-01/report.txt), a 36.9% reported contraction gave a replayed BASE of $5.20 and RICH. The adjusted outlook ahead of Grand Theft Auto V gave $99.67 and CHEAP. The eventual [close of $31.58](2013-08-01/outcome.json) shows the scale of the extrapolation in both directions. Using comparable full-year revenue guidance instead changed 144 states and 153 tiers.
* Holding share count flat changed 40 states and 14 tiers. Inferring an operating margin from cost ranges when both margins were positive changed just four states and seven tiers. Forcing all five operating signals to BEAR changed 272 states and forcing them to XBULL changed 99. Neither changed any tier because those signals do not enter Ratio B.

DURABLE at risk 2 reflects franchise reuse. The static franchise and liquidity scores cannot estimate the success of the next title or the effect of added debt. The model put [generative AI on watch](2024-05-24/report.txt) after the FY2024 filing. The disclosure alone could not establish a loss of demand. The geographic bridge allocates annual guidance in proportion to recent sales and offers no independent estimate of demand. A title delay can change the timing of sales in both regions at once.

## How much independent evidence remains?

Prices run through December 18, 2026. Each row uses its own eligible set and the last close on or before the target date. The house convention caps the target day at 30, or 28 in February. Exact calendar anniversaries change seven two-year exit dates and no verdicts.

| Horizon | First start | Last start | N | TR % | vs SPY pp | Clear | Beat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 6m | 2008-01-04 | 2026-06-18 | 964 | +10.1 | +2.0 | 539 | 519 |
| 1y | 2008-01-04 | 2025-12-19 | 938 | +22.7 | +4.4 | 547 | 498 |
| 2y | 2008-01-04 | 2024-12-20 | 886 | +46.3 | +8.8 | 515 | 520 |
| 3y | 2008-01-04 | 2023-12-15 | 833 | +68.3 | +9.8 | 497 | 454 |

The 104 starts after December 13, 2024 appear once each below at their longest available horizon. The bounding dates can include gaps. Partial paths contribute no two-year result.

| Longest horizon · state | First start | Last start | N | TR % | vs SPY pp | Clear | Beat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1y · FAIR | 2025-01-10 | 2025-01-10 | 1 | +40.4 | +19.5 | 1 | 1 |
| 1y · RICH | 2024-12-27 | 2025-12-19 | 51 | -2.7 | -21.0 | 5 | 5 |
| 6m · CHEAP | 2026-02-05 | 2026-04-10 | 3 | +8.3 | -6.8 | 2 | 1 |
| 6m · FAIR | 2026-01-30 | 2026-05-08 | 12 | +1.9 | -10.8 | 4 | 3 |
| 6m · RICH | 2025-12-26 | 2026-06-18 | 11 | -1.8 | -8.6 | 2 | 3 |
| None · RICH | 2026-06-26 | 2026-12-11 | 25 | — | — | — | — |

The following chains take the first weekly start of the indicated year and then the first start strictly after each completed exit. The two rows overlap one another. Within each row the windows are disjoint. Moving the first year by one changes median excess from −13.5 to +34.9 points despite similar fractions of calls holding.

| First year | Entry dates | N | TR % | vs SPY pp | M12–24 % | Held |
| --- | --- | --- | --- | --- | --- | --- |
| 2008 | 2008-01-04, 2010-01-08, 2012-01-13, 2014-01-17, 2016-01-22, 2018-01-26, 2020-01-31, 2022-02-04, 2024-02-09 | 9 | +27.4 | -13.5 | +38.3 | 6 |
| 2009 | 2009-01-02, 2011-01-07, 2013-01-11, 2015-01-16, 2017-01-20, 2019-01-25, 2021-01-29, 2023-02-03 | 8 | +73.5 | +34.9 | +43.0 | 6 |

Another approach gives each quarter one observation at its first appearance. Adjacent quarters still share most of their two-year paths. The 77 observed reports include 69 mature starts. CHEAP wins against SPY on 27 of 34.

| First start per print | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 39 | 38 | +73.6 | -2.6 to +251.5 | +37.8 | +56.5 | -25.4 | 31 | 31 | 31 |
| FAIR | 4 | 4 | +0.6 | -59.8 to +198.3 | -7.0 | -12.3 | -51.0 | 2 | 2 | 1 |
| RICH | 34 | 27 | +16.7 | -60.5 to +165.8 | -18.3 | +4.2 | -46.0 | 9 | 9 | 17 |
| All | 77 | 69 | +53.4 | -60.5 to +251.5 | +13.4 | +43.1 | -32.9 | 42 | 42 | 49 |

Taking the first entry in every uninterrupted state, including the opening week, also gives 77 starts by coincidence. Changes in earnings, quarter or legacy tier alone do not restart the count. Here only 67 starts have matured.

| First start per state run | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 25 | 22 | +49.5 | -40.7 to +218.4 | +16.1 | +45.4 | -27.7 | 14 | 16 | 17 |
| FAIR | 32 | 27 | +41.5 | -65.5 to +214.1 | +4.5 | +39.8 | -27.7 | 15 | 14 | 8 |
| RICH | 23 | 21 | +18.8 | -66.3 to +185.1 | -0.2 | +18.5 | -38.0 | 7 | 10 | 11 |
| All | 80 | 70 | +36.1 | -66.3 to +218.4 | +4.5 | +28.6 | -27.7 | 36 | 40 | 36 |

Eight of the 21 CHEAP runs began during the long 2012–2017 stretch identified above. All eight beat SPY. Of the remaining 13, six beat it and median excess was −5.6 points. Outside that same stretch, the 20 newly reported quarters that opened CHEAP beat SPY 13 times, with median excess of +12.4 points. The distinction matters for implementation. Acting once when a state changes gives much less weight to an extended period of favorable prices across successive releases.

An independent study could separate publishers reporting first positive guidance after losses from those still valued on their last hit. Record the age of that profit, how much of the multiple history uses current guidance, and whether the coming comparison contains a major release. Follow comparable publishers through the following two years using both report dates and state changes. The sharp shifts here make those distinctions worth testing before interpreting the weekly hit rate as repeatable.

### Reproduction

Run these commands from the repository root with the [reviewed price cache](../../../retro/extended_checks.md). The [findings script](../../../retro/tools/extended_findings.py) reads saved analyses, model literals and labels. The row export supports the additional date ranges and landing counts above. For the nearest-price error, use the minimum absolute distance from the four saved scenario prices to the two-year close, divided by that close.

```sh
python3 -I retro/generators/ttwo/recognition.py --check
python3 retro/tools/extended_findings.py TTWO --check
python3 retro/tools/extended_findings.py TTWO --rows
python3 retro/tools/extended_labels.py TTWO --cache retro/.cache
python3 retro/tools/extended_review.py TTWO sensitivity --cache retro/.cache --details
```

These findings use hindsight after the model freeze at `2df74345f`. They leave the source ledger, dated analyses and classifications unchanged.
