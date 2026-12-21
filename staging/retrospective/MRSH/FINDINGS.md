# Marsh McLennan (MRSH, formerly MMC) retrospective findings, 2008–2026

**Hindsight only.** The strongest statistic in these results is also the easiest to misread. Of 242 completed CHEAP starts, 235 met the test. But 156 of them came in 2010–2013, when **every start beat SPY**, including all the FAIR and RICH ones. Another 52 came in 2009 as the market recovered. Together those five years supply 208 of the 242 observations. The first CHEAP calls after 2018 still have no two-year result.

The more revealing question is what investors gave up by staying out of a stock the model considered expensive. For 182 RICH starts in 2018–2021, the median return to the average price in year two was +26.5%. The weakest such reading was still positive. In 2024 the 48 completed RICH starts had a median of −13.3% on that measure. Something changed beyond a high multiple. This history lets us examine the accounting basis, the operating comparisons and the starting prices. It cannot isolate a single explanation.

The proxy combines consolidated revenue, Risk and Insurance Services, Consulting, expenses relative to sales, operating margin and a theme assessment. The [source and accounting notes](../../../retro/generators/mrsh/README.md) describe the continuing-operations recasts and why the annual series switches from issuer-adjusted earnings to GAAP. The archive follows the same issuer across the 2026 ticker change. Earlier snapshots show MMC even though the directory and price history use MRSH.

## How to read the evidence

The [weekly series](SERIES.md) contains 989 starts from January 4, 2008 through December 11, 2026. Only the 885 through December 13, 2024 have complete two-year paths. Adjacent weeks share almost the entire holding period. A year of correct calls can come from one market move.

Each row counts **weekly entry dates**. The first table groups them by start period, then separately by price state. In each period the first table breaks out the states and then the annual legacy tiers. The second follows successive runs with the same reported quarter and annual EPS anchor, split at period boundaries. Its linked date opens the first analysis in that run. Other inputs can move within a run. Entries in different breakdowns count the same weeks.

**All** includes every start. **2y** counts those with a completed two-year horizon. Other than those counts, these tables use only completed paths. **TR** is total return including cash dividends without reinvestment. **vs SPY** is the excess total return in percentage points. **M12–24** is the price change from entry to the average daily close after month 12 through month 24, excluding dividends. It puts less weight on a single exit date. **DD** is the largest decline from a running closing high, starting with the entry price. Performance columns show medians, averaging the middle two observations for an even count. The range gives both extremes of TR. A dash marks an unavailable measure or a singleton range.

**Clear** counts returns at or above the compounded 15% annual hurdle. **Beat** counts strictly positive excess. **Held** counts the saved two-year price-state checks. CHEAP requires either success, RICH requires missing the hurdle and strictly lagging SPY, and FAIR requires finishing within 15 points of SPY, inclusive. The calculations use each outcome's separately rounded fields, including the two-year hurdle of +32.2%. A tie with SPY is neither a win nor a lag. A legacy tier like BUY has no separate success test here.

| Start | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 105 | +19.4 | -23.5 to +77.5 | +3.3 | +2.3 | -28.9 | 40 | 60 | 84 |
| 2010–2013 | 209 | 209 | +51.1 | +17.9 to +75.5 | +15.6 | +32.6 | -13.3 | 182 | 209 | 176 |
| 2014–2017 | 208 | 208 | +32.5 | +12.3 to +65.8 | +10.1 | +18.6 | -14.3 | 108 | 184 | 62 |
| 2018–2021 | 209 | 209 | +40.2 | -0.6 to +119.8 | +16.5 | +25.7 | -22.3 | 162 | 167 | 22 |
| 2022–2026 | 258 | 154 | +19.5 | -21.0 to +54.0 | -25.8 | +16.4 | -19.2 | 47 | 31 | 98 |
| All | 989 | 885 | +35.8 | -23.5 to +119.8 | +10.1 | +22.6 | -18.5 | 539 | 651 | 442 |
| CHEAP | 292 | 242 | +51.9 | -13.7 to +77.5 | +14.1 | +32.0 | -18.5 | 203 | 218 | 235 |
| FAIR | 214 | 189 | +34.0 | -8.6 to +63.4 | +16.3 | +22.3 | -14.3 | 127 | 176 | 72 |
| RICH | 483 | 454 | +31.0 | -23.5 to +119.8 | +2.3 | +19.3 | -19.2 | 209 | 257 | 135 |

### How the two tests combine

| State | 2y | Both | Hurdle only | SPY only | Neither | TR < 0 | M12–24 < 0 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 242 | 186 | 17 | 32 | 7 | 8 | 13 |
| FAIR | 189 | 124 | 3 | 52 | 10 | 3 | 4 |
| RICH | 454 | 148 | 61 | 109 | 136 | 80 | 74 |
| All | 885 | 458 | 81 | 193 | 153 | 91 | 91 |

The dividend in the conservative projection uses the declaration available at entry. The [July 5, 2013 report](2013-07-05/report.txt) used May's $0.25 quarterly rate, or $1.00 annualized. That gave $2.06 of assumed two-year cash against [$2.12 realized](2013-07-05/outcome.json). The [June 12, 2015 report](2015-06-12/report.txt) used $0.31 per quarter and $2.55 projected against [$2.60 realized](2015-06-12/outcome.json). Both beat the index, by 13.0 and 17.1 points respectively. The first met its CHEAP test and the second missed the FAIR band. A change to a declaration date can affect the projected return near a classification boundary while the realized dividend stream remains the same.

The two loss columns each total 91, but only 77 entries were negative on both measures. Fourteen were down at the endpoint after a positive average-price result and another fourteen had the reverse pattern. The two measures also treat dividends differently. The [April 14, 2022](2022-04-14/outcome.json) RICH entry tied SPY at the saved precision and missed the hurdle, explaining why the number of RICH calls held is one short of the count under neither.

### The price path and the scenarios

A landing identifies whichever of the four projected prices lies closest to the two-year closing price, even when the close lies outside the entire range. The next two columns count such misses separately. The last columns compare closes with the model's EPP floor frozen at entry. That estimate multiplies the carried EPS by a low historical multiple derived from annual P/E lows. **Fell through** counts a subsequent close strictly below that floor among starts at or above it. Prices use the entry share basis throughout.

| Start | 2y | BEAR | BASE | BULL | XBULL | Below all | Above all | Below EPP at entry | Fell through |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 44 | 61 | 0 | 0 | 6 | 0 | 49 | 56/56 |
| 2010–2013 | 209 | 0 | 185 | 24 | 0 | 0 | 0 | 64 | 16/145 |
| 2014–2017 | 208 | 0 | 77 | 131 | 0 | 0 | 0 | 0 | 0/208 |
| 2018–2021 | 209 | 0 | 7 | 49 | 153 | 0 | 149 | 0 | 0/209 |
| 2022–2026 | 154 | 1 | 60 | 90 | 3 | 0 | 3 | 0 | 0/154 |
| All | 885 | 45 | 390 | 294 | 156 | 6 | 152 | 113 | 72/772 |

Every 2008–2009 entry either began below the floor or subsequently crossed it. From 2014 through the last scored start there was no breach. How far the floor lay below the stock changed greatly as the multiple history developed. The absence of breaches in the later years can simply indicate a distant floor.

## 2008–2009 · A short valuation history and two kinds of success

The opening multiple distribution had little history behind it. The Putnam recast left large settlements and restructuring charges in FY2004 and FY2005. With the earnings window starting in FY2006, just one full year's EPS anchored the opening model. Historical trading days give many price observations but cannot provide additional independent years of profit. That matters when judging a floor derived from historical multiples.

On [January 4, 2008](2008-01-04/analysis.json), MMC cost $27.00, or 23.7× the $1.14 continuing EPS. That was below a historical median of 25.7×. The model called it CHEAP and BUY, with an EPP floor of $23.94 and even a BEAR price of $25.42. The [path](2008-01-04/outcome.json) reached $17.74 on March 2, 2009 and ended at $21.87 after two years. Adding $1.60 of dividends still left a 13.1% loss. The call held because SPY did worse. The decline to the average close in year two was 20.6%.

**Relative resilience accounted for every successful CHEAP call in 2008.** Ten of the sixteen beat SPY, none cleared the hurdle and thirteen had negative M12–24. All 13 RICH and AVOID observations lost money, with a median loss of 19.3%, and eleven lagged SPY. That distinction between degrees of loss offers little comfort about preserving capital.

**The first twelve starts on FY2008's $1.45 tell the reverse story.** They were CHEAP and BUY. Every one cleared the hurdle, with a median return of 55.6%. Every one lagged SPY. On [February 12, 2009](2009-02-12/analysis.json), a $21.46 price meant 14.8× adjusted earnings. The [two-year return](2009-02-12/outcome.json) was +41.8% while SPY returned +64.4%. Investors could earn an unusually high absolute return and still give up a substantial part of the market rebound.

The next two releases revised FY2008 EPS to $1.42 and then $1.40. Twelve of thirteen starts on the first revision beat SPY. The median price paid in those thirteen weeks was about $19.60 against $20.10 in the previous twelve. The entry prices changed much less than the relative results. Most of the swing came from which part of the index rebound fell inside each window. There is little here to suggest that an earnings revision of three cents explained the shift.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 105 | +19.4 | -23.5 to +77.5 | +3.3 | +2.3 | -28.9 | 40 | 60 | 84 |
| CHEAP | 68 | 68 | +38.2 | -13.7 to +77.5 | +7.5 | +22.2 | -19.0 | 40 | 44 | 61 |
| FAIR | 4 | 4 | -2.6 | -8.6 to +13.3 | +8.0 | -15.1 | -47.2 | 0 | 3 | 3 |
| RICH | 33 | 33 | -12.8 | -23.5 to +16.1 | -4.4 | -19.4 | -47.2 | 0 | 13 | 20 |
| 2008 · CHEAP · BUY | 13 | 13 | +1.2 | -13.7 to +25.9 | +0.1 | -11.4 | -47.2 | 0 | 7 | 7 |
| 2008 · RICH · BUY | 2 | 2 | -2.3 | -16.7 to +12.1 | -21.6 | -12.9 | -38.8 | 0 | 1 | 1 |
| 2008 · FAIR · ACCUMULATE | 3 | 3 | -6.5 | -8.6 to +1.2 | +8.0 | -16.8 | -47.2 | 0 | 3 | 3 |
| 2008 · CHEAP · ACCUMULATE | 3 | 3 | +2.3 | -2.6 to +3.1 | +11.7 | -13.4 | -47.2 | 0 | 3 | 3 |
| 2008 · RICH · WATCHLIST | 11 | 11 | -10.2 | -14.0 to -5.7 | +4.2 | -16.7 | -47.2 | 0 | 8 | 3 |
| 2008 · RICH · AVOID | 13 | 13 | -19.3 | -23.5 to -9.4 | -8.1 | -27.2 | -47.2 | 0 | 2 | 11 |
| 2008 · RICH · ACCUMULATE | 6 | 6 | -0.4 | -13.9 to +12.5 | -30.8 | -10.9 | -35.4 | 0 | 2 | 4 |
| 2008 · FAIR · BUY | 1 | 1 | +13.3 | — | -30.6 | -2.3 | -30.4 | 0 | 0 | 0 |
| 2009 · RICH · ACCUMULATE | 1 | 1 | +16.1 | — | -24.0 | -4.5 | -28.9 | 0 | 0 | 1 |
| 2009 · CHEAP · BUY | 52 | 52 | +50.8 | +13.5 to +77.5 | +8.1 | +25.4 | -19.0 | 40 | 34 | 51 |

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2008-01-04](2008-01-04/analysis.json) · Q3 FY2007 · FY2006 $1.14 | 6 | 6 | -13.3 | -16.7 to -10.3 | +2.5 | -20.9 | -47.2 | 0 | 5 | 4 |
| [2008-02-13](2008-02-13/analysis.json) · Q4 FY2007 · FY2007 $0.99 | 12 | 12 | -0.7 | -9.4 to +8.8 | +8.9 | -14.2 | -47.2 | 0 | 12 | 9 |
| [2008-05-08](2008-05-08/analysis.json) · Q1 FY2008 · FY2007 $0.99 | 13 | 13 | -12.8 | -16.0 to -6.0 | +4.2 | -15.6 | -47.2 | 0 | 9 | 4 |
| [2008-08-07](2008-08-07/analysis.json) · Q2 FY2008 · FY2007 $0.99 | 13 | 13 | -19.3 | -23.5 to +5.3 | -17.2 | -27.2 | -47.2 | 0 | 0 | 11 |
| [2008-11-06](2008-11-06/analysis.json) · Q3 FY2008 · FY2007 $0.99 | 14 | 14 | +23.2 | +4.6 to +52.1 | -24.6 | +2.0 | -28.9 | 4 | 0 | 9 |
| [2009-02-12](2009-02-12/analysis.json) · Q4 FY2008 · FY2008 $1.45 | 12 | 12 | +55.6 | +41.8 to +77.5 | -9.8 | +26.3 | -19.0 | 12 | 0 | 12 |
| [2009-05-07](2009-05-07/analysis.json) · Q1 FY2009 · FY2008 $1.42 | 13 | 13 | +61.2 | +51.4 to +76.4 | +15.3 | +35.7 | -19.0 | 13 | 12 | 13 |
| [2009-08-06](2009-08-06/analysis.json) · Q2 FY2009 · FY2008 $1.40 | 13 | 13 | +26.5 | +13.5 to +39.0 | +7.8 | +18.2 | -19.0 | 2 | 13 | 13 |
| [2009-11-05](2009-11-05/analysis.json) · Q3 FY2009 · FY2008 $1.40 | 9 | 9 | +44.3 | +35.4 to +50.9 | +27.6 | +31.0 | -18.9 | 9 | 9 | 9 |

## 2010–2013 · An expanding franchise and a moving accounting basis

For the 209 dates the median two-year total return was +51.1%. The smallest gain was +17.9%. Every entry beat SPY at both two and three years. All had a positive return to the average price in year two, ranging from +11.0% to +49.2%. This unusually persistent trend makes it easy for any rule favouring exposure to score well.

**The Kroll recast illustrates how much the multiple can change without changing the investment.** On [August 27, 2010](2010-08-27/analysis.json), the $23.96 close was 15.2× FY2009 adjusted EPS of $1.58. After the September recast, [September 3](2010-09-03/analysis.json) showed $24.58 against $0.96 from continuing operations, or 25.6×. The proxy remained 2.20. The historical median also rose, from 19.8× to 29.0×. The change to earlier earnings shifted the comparison as well as today's denominator. Both dates were CHEAP, although the legacy tier eased from BUY to ACCUMULATE.

The [August entry](2010-08-27/outcome.json) ended at $34.26 and the [September entry](2010-09-03/outcome.json) at $34.17. Each received $1.74 of dividends. Keeping the original and revised figures on their actual dates preserves this distinction between a change in measurement and a change in prospects. Over all 24 starts using $0.96, the stock beat SPY every time and cleared the hurdle 23 times.

The next annual release restored an adjusted comparison for FY2009 and supplied $1.61 for FY2010. The multiple dropped from 30.0× on [February 11, 2011](2011-02-11/analysis.json) to 18.8× on [February 16](2011-02-16/analysis.json) as the price rose. The new quarter also showed real operating improvement, with revenue up 8.6% and expenses down 5.1%. FAIR and WATCHLIST gave way to CHEAP and BUY. Both entries beat SPY. Only the earlier entry cleared the absolute hurdle.

**The distinction between absolute and relative success persisted as the stock became expensive.** The eleven RICH starts in 2013 gained a median 21.3%. None cleared the hurdle. All beat SPY, by a median 2.9 points. That is a fairly good warning about the absolute pace of compounding, yet the house test marks every one wrong. The 156 CHEAP starts in the full period produced a much higher median return of 54.6%. Their concentration in the earlier years makes them a weak comparison group for those late RICH dates.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2010–2013 | 209 | 209 | +51.1 | +17.9 to +75.5 | +15.6 | +32.6 | -13.3 | 182 | 209 | 176 |
| CHEAP | 156 | 156 | +54.6 | +24.2 to +75.5 | +16.1 | +34.0 | -10.8 | 147 | 156 | 156 |
| FAIR | 42 | 42 | +41.4 | +25.0 to +62.5 | +15.6 | +30.7 | -13.3 | 35 | 42 | 20 |
| RICH | 11 | 11 | +21.3 | +17.9 to +26.2 | +2.9 | +18.9 | -13.9 | 0 | 11 | 0 |
| 2010 · CHEAP · BUY | 37 | 37 | +50.3 | +36.1 to +58.5 | +19.7 | +32.8 | -18.5 | 37 | 37 | 37 |
| 2010 · CHEAP · ACCUMULATE | 5 | 5 | +48.4 | +46.1 to +50.6 | +16.1 | +30.5 | -18.5 | 5 | 5 | 5 |
| 2010 · FAIR · ACCUMULATE | 6 | 6 | +42.2 | +38.7 to +46.1 | +20.3 | +28.5 | -18.5 | 6 | 6 | 0 |
| 2010 · FAIR · WATCHLIST | 4 | 4 | +34.3 | +31.6 to +36.2 | +16.2 | +21.4 | -18.5 | 3 | 4 | 1 |
| 2011 · FAIR · WATCHLIST | 6 | 6 | +32.8 | +32.4 to +36.9 | +14.1 | +20.1 | -18.5 | 6 | 6 | 4 |
| 2011 · CHEAP · BUY | 46 | 46 | +47.2 | +24.2 to +74.0 | +9.6 | +23.1 | -13.8 | 37 | 46 | 46 |
| 2012 · CHEAP · BUY | 51 | 51 | +59.5 | +42.7 to +75.5 | +16.2 | +41.1 | -8.7 | 51 | 51 | 51 |
| 2012 · FAIR · BUY | 1 | 1 | +62.5 | — | +11.3 | +40.3 | -8.7 | 1 | 1 | 1 |
| 2013 · CHEAP · BUY | 17 | 17 | +58.3 | +44.8 to +68.1 | +19.0 | +42.7 | -8.7 | 17 | 17 | 17 |
| 2013 · FAIR · BUY | 25 | 25 | +43.9 | +25.0 to +57.3 | +14.3 | +33.4 | -8.7 | 19 | 25 | 14 |
| 2013 · RICH · BUY | 2 | 2 | +24.8 | +23.4 to +26.2 | +3.1 | +23.3 | -13.9 | 0 | 2 | 0 |
| 2013 · RICH · ACCUMULATE | 9 | 9 | +20.9 | +17.9 to +23.6 | +2.9 | +17.7 | -13.9 | 0 | 9 | 0 |

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2010-01-08](2010-01-08/analysis.json) · Q3 FY2009 · FY2008 $1.40 | 5 | 5 | +52.1 | +46.2 to +55.2 | +27.9 | +35.1 | -18.9 | 5 | 5 | 5 |
| [2010-02-11](2010-02-11/analysis.json) · Q4 FY2009 · FY2009 $1.58 | 12 | 12 | +41.2 | +36.1 to +52.3 | +17.8 | +24.4 | -18.9 | 12 | 12 | 12 |
| [2010-05-05](2010-05-05/analysis.json) · Q1 FY2010 · FY2009 $1.58 | 13 | 13 | +50.8 | +40.2 to +58.5 | +20.3 | +33.9 | -18.5 | 13 | 13 | 13 |
| [2010-08-04](2010-08-04/analysis.json) · Q2 FY2010 · FY2009 $1.58 | 4 | 4 | +51.0 | +46.7 to +55.1 | +17.4 | +31.6 | -18.5 | 4 | 4 | 4 |
| [2010-09-03](2010-09-03/analysis.json) · Q2 FY2010 · FY2009 $0.96 | 10 | 10 | +48.3 | +38.7 to +52.9 | +17.6 | +30.4 | -18.5 | 10 | 10 | 7 |
| [2010-11-10](2010-11-10/analysis.json) · Q3 FY2010 · FY2009 $0.96 | 14 | 14 | +34.3 | +31.6 to +48.7 | +16.2 | +21.4 | -18.5 | 13 | 14 | 6 |
| [2011-02-16](2011-02-16/analysis.json) · Q4 FY2010 · FY2010 $1.61 | 11 | 11 | +30.0 | +24.2 to +33.5 | +8.8 | +13.9 | -18.5 | 2 | 11 | 11 |
| [2011-05-05](2011-05-05/analysis.json) · Q1 FY2011 · FY2010 $1.61 | 13 | 13 | +40.2 | +33.9 to +47.6 | +9.1 | +16.9 | -18.5 | 13 | 13 | 13 |
| [2011-08-04](2011-08-04/analysis.json) · Q2 FY2011 · FY2010 $1.61 | 13 | 13 | +55.9 | +48.5 to +73.2 | +10.4 | +31.8 | -11.3 | 13 | 13 | 13 |
| [2011-11-03](2011-11-03/analysis.json) · Q3 FY2011 · FY2010 $1.61 | 15 | 15 | +58.3 | +42.7 to +74.0 | +11.0 | +31.7 | -10.3 | 15 | 15 | 15 |
| [2012-02-15](2012-02-15/analysis.json) · Q4 FY2011 · FY2011 $1.77 | 11 | 11 | +57.2 | +52.2 to +59.5 | +17.5 | +34.4 | -10.3 | 11 | 11 | 11 |
| [2012-05-02](2012-05-02/analysis.json) · Q1 FY2012 · FY2011 $1.77 | 14 | 14 | +65.3 | +47.7 to +73.2 | +13.9 | +43.0 | -8.7 | 14 | 14 | 14 |
| [2012-08-08](2012-08-08/analysis.json) · Q2 FY2012 · FY2011 $1.77 | 13 | 13 | +59.0 | +50.9 to +64.5 | +16.2 | +41.4 | -8.7 | 13 | 13 | 13 |
| [2012-11-07](2012-11-07/analysis.json) · Q3 FY2012 · FY2011 $1.77 | 14 | 14 | +67.4 | +55.6 to +75.5 | +21.0 | +44.8 | -8.7 | 14 | 14 | 12 |
| [2013-02-13](2013-02-13/analysis.json) · Q4 FY2012 · FY2012 $2.15 | 11 | 11 | +58.0 | +51.9 to +61.8 | +18.2 | +42.6 | -8.7 | 11 | 11 | 11 |
| [2013-05-03](2013-05-03/analysis.json) · Q1 FY2013 · FY2012 $2.15 | 14 | 14 | +49.5 | +41.5 to +56.5 | +16.4 | +35.3 | -8.7 | 14 | 14 | 6 |
| [2013-08-08](2013-08-08/analysis.json) · Q2 FY2013 · FY2012 $2.15 | 13 | 13 | +28.7 | +23.4 to +44.6 | +6.5 | +30.1 | -13.3 | 5 | 13 | 9 |
| [2013-11-07](2013-11-07/analysis.json) · Q3 FY2013 · FY2012 $2.15 | 9 | 9 | +20.9 | +17.9 to +27.8 | +3.2 | +17.7 | -13.9 | 0 | 9 | 1 |

## 2014–2017 · Most of the FAIR misses were gains above the band

The 109 FAIR starts are a useful check on what the success statistic means. Only 37 finished within the required band. **All 72 misses were more than 15 points ahead of SPY.** The worst relative result was a lag of 9.7 points, and every entry had a positive return to the average price in year two. A low count of correct FAIR calls here describes the model's tendency to understate upside.

Take [February 6, 2015](2015-02-06/analysis.json). Reported Risk and Insurance Services revenue grew 3.6% and Consulting 5.0%. The stock was $55.43 against $2.82 of adjusted annual EPS. The model called it FAIR even as the legacy screen said BUY. The [two-year return](2015-02-06/outcome.json) was 30.7% including $2.54 in cash. SPY earned 15.6%. A margin of just one tenth of a point outside the upper boundary made this a miss. Of the 43 FAIR and BUY starts in 2015, 40 missed on the high side.

**The twelve CHEAP dates occupied one narrow stretch.** All fell between September 4, 2015 and March 4, 2016, with a median purchase multiple of 18.7×. Every one cleared the hurdle and beat SPY. M12–24 ranged from +36.9% to +49.3%. On [February 5, 2016](2016-02-05/analysis.json), the stock cost $54.65 on $3.05 of FY2015 profit. The [result](2016-02-05/outcome.json) was +56.1% with only an 8.4% drawdown. It would be easy to treat these twelve dates as evidence for buying a broker at a particular multiple. They capture a single retreat and recovery, with almost all the same subsequent trading days.

By [February 3, 2017](2017-02-03/analysis.json), the price reached $70.52 on $3.42 of FY2016 EPS. At 20.6× against a 17.2× historical median, the call was RICH and AVOID. The stock [closed two years later](2017-02-03/outcome.json) at $90.25, close to the $90.09 BULL. In calendar 2017 all 52 starts were RICH. Only 15 cleared the absolute hurdle while 51 beat SPY. If current earnings growth supported a higher multiple for longer than the model assumed, the test would need independent broker histories with similar changes in margins and growth. One rising stock cannot establish a new normal multiple.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014–2017 | 208 | 208 | +32.5 | +12.3 to +65.8 | +10.1 | +18.6 | -14.3 | 108 | 184 | 62 |
| CHEAP | 12 | 12 | +57.2 | +47.2 to +65.8 | +10.1 | +39.2 | -8.4 | 12 | 12 | 12 |
| FAIR | 109 | 109 | +34.0 | +18.3 to +63.4 | +16.9 | +19.4 | -14.3 | 71 | 101 | 37 |
| RICH | 87 | 87 | +29.7 | +12.3 to +43.3 | +5.8 | +15.7 | -15.2 | 25 | 71 | 13 |
| 2014 · RICH · ACCUMULATE | 5 | 5 | +22.2 | +12.3 to +22.7 | +9.3 | +9.3 | -14.3 | 0 | 5 | 0 |
| 2014 · FAIR · BUY | 38 | 38 | +32.5 | +18.3 to +38.4 | +18.3 | +14.8 | -14.3 | 21 | 38 | 9 |
| 2014 · RICH · BUY | 3 | 3 | +32.0 | +27.4 to +35.5 | +21.6 | +11.2 | -14.3 | 1 | 3 | 0 |
| 2014 · FAIR · ACCUMULATE | 5 | 5 | +26.2 | +21.1 to +27.7 | +15.4 | +10.9 | -14.3 | 0 | 5 | 2 |
| 2015 · FAIR · ACCUMULATE | 5 | 5 | +23.8 | +23.0 to +31.8 | +9.1 | +13.2 | -14.3 | 0 | 5 | 5 |
| 2015 · FAIR · BUY | 43 | 43 | +39.5 | +30.7 to +61.1 | +17.7 | +21.8 | -12.5 | 39 | 43 | 3 |
| 2015 · RICH · BUY | 1 | 1 | +39.2 | — | +18.9 | +17.4 | -13.7 | 1 | 1 | 0 |
| 2015 · CHEAP · BUY | 4 | 4 | +60.5 | +54.9 to +65.8 | +27.3 | +38.8 | -10.5 | 4 | 4 | 4 |
| 2016 · CHEAP · BUY | 8 | 8 | +54.1 | +47.2 to +62.8 | +8.6 | +42.4 | -8.4 | 8 | 8 | 8 |
| 2016 · FAIR · BUY | 5 | 5 | +45.7 | +37.5 to +63.4 | +7.7 | +33.8 | -8.4 | 5 | 5 | 5 |
| 2016 · FAIR · ACCUMULATE | 7 | 7 | +35.1 | +30.9 to +39.1 | +1.3 | +28.1 | -8.4 | 5 | 4 | 7 |
| 2016 · FAIR · WATCHLIST | 6 | 6 | +29.4 | +25.9 to +34.4 | -8.1 | +23.7 | -8.4 | 1 | 1 | 6 |
| 2016 · RICH · AVOID | 26 | 26 | +29.1 | +17.5 to +36.9 | -4.6 | +23.1 | -8.2 | 8 | 11 | 12 |
| 2017 · RICH · AVOID | 52 | 52 | +30.4 | +19.7 to +43.3 | +6.9 | +13.9 | -15.2 | 15 | 51 | 1 |

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2014-01-10](2014-01-10/analysis.json) · Q3 FY2013 · FY2012 $2.15 | 5 | 5 | +18.3 | +12.3 to +24.1 | +7.3 | +20.9 | -14.3 | 0 | 5 | 3 |
| [2014-02-12](2014-02-12/analysis.json) · Q4 FY2013 · FY2013 $2.48 | 11 | 11 | +24.6 | +21.0 to +34.0 | +15.1 | +16.2 | -14.3 | 3 | 11 | 5 |
| [2014-05-02](2014-05-02/analysis.json) · Q1 FY2014 · FY2013 $2.48 | 13 | 13 | +34.4 | +27.4 to +36.4 | +21.6 | +13.0 | -14.3 | 11 | 13 | 0 |
| [2014-07-30](2014-07-30/analysis.json) · Q2 FY2014 · FY2013 $2.48 | 13 | 13 | +32.6 | +29.4 to +38.4 | +19.0 | +14.1 | -14.3 | 8 | 13 | 0 |
| [2014-10-29](2014-10-29/analysis.json) · Q3 FY2014 · FY2013 $2.48 | 14 | 14 | +23.9 | +21.1 to +31.8 | +11.2 | +11.3 | -14.3 | 0 | 14 | 8 |
| [2015-02-06](2015-02-06/analysis.json) · Q4 FY2014 · FY2014 $2.82 | 12 | 12 | +33.8 | +30.7 to +38.7 | +16.9 | +18.1 | -14.3 | 10 | 12 | 0 |
| [2015-05-01](2015-05-01/analysis.json) · Q1 FY2015 · FY2014 $2.82 | 13 | 13 | +38.3 | +31.1 to +42.4 | +18.2 | +19.8 | -14.3 | 11 | 13 | 3 |
| [2015-07-29](2015-07-29/analysis.json) · Q2 FY2015 · FY2014 $2.82 | 13 | 13 | +55.0 | +38.3 to +65.8 | +23.8 | +34.6 | -10.5 | 13 | 13 | 4 |
| [2015-10-28](2015-10-28/analysis.json) · Q3 FY2015 · FY2014 $2.82 | 14 | 14 | +56.2 | +49.0 to +63.4 | +19.4 | +39.5 | -9.8 | 14 | 14 | 4 |
| [2016-02-05](2016-02-05/analysis.json) · Q4 FY2015 · FY2015 $3.05 | 12 | 12 | +46.5 | +36.1 to +56.1 | +6.4 | +34.7 | -8.4 | 12 | 12 | 12 |
| [2016-04-29](2016-04-29/analysis.json) · Q1 FY2016 · FY2015 $3.05 | 13 | 13 | +30.2 | +24.5 to +36.0 | -5.8 | +23.5 | -8.4 | 4 | 3 | 11 |
| [2016-07-29](2016-07-29/analysis.json) · Q2 FY2016 · FY2015 $3.05 | 13 | 13 | +29.2 | +25.2 to +36.1 | -6.5 | +23.6 | -8.2 | 3 | 0 | 10 |
| [2016-10-26](2016-10-26/analysis.json) · Q3 FY2016 · FY2015 $3.05 | 14 | 14 | +26.1 | +17.5 to +36.9 | +5.5 | +21.6 | -12.0 | 4 | 14 | 1 |
| [2017-02-03](2017-02-03/analysis.json) · Q4 FY2016 · FY2016 $3.42 | 12 | 12 | +30.5 | +25.8 to +35.7 | +6.7 | +14.2 | -15.2 | 3 | 12 | 0 |
| [2017-04-28](2017-04-28/analysis.json) · Q1 FY2017 · FY2016 $3.42 | 13 | 13 | +30.6 | +26.2 to +35.3 | +7.2 | +12.8 | -15.2 | 4 | 13 | 0 |
| [2017-07-28](2017-07-28/analysis.json) · Q2 FY2017 · FY2016 $3.42 | 13 | 13 | +27.1 | +19.7 to +34.3 | +2.3 | +12.2 | -15.2 | 3 | 12 | 1 |
| [2017-10-27](2017-10-27/analysis.json) · Q3 FY2017 · FY2016 $3.42 | 10 | 10 | +32.4 | +24.6 to +43.3 | +9.1 | +14.7 | -15.2 | 5 | 10 | 0 |

## 2018–2021 · The annual earnings measure changed before the largest misses

The FY2017 anchor was $3.92 on the issuer's adjusted basis. From FY2018 the reconciliation also removed investment marks and later amortization associated with acquired intangibles. The model retained GAAP earnings. This changes how much operating performance a dollar of carried EPS represents. The lagged comparisons also span a revenue recognition change and the addition of Jardine Lloyd Thompson (JLT).

**The change is visible around the annual release.** On [January 25, 2019](2019-01-25/analysis.json), $83.52 equated to 21.3× the adjusted figure. On [February 1](2019-02-01/analysis.json) the stock had risen to $90.25 and the anchor had fallen to $3.23, giving 27.9×. The proxy held at 2.00. The floor fell from $58.80 to $48.45 and BASE from $74.56 to $56.92. Both calls were RICH. The change from ACCUMULATE to AVOID also reflected a much wider gap between the price and the projected earnings value.

On the first twelve starts using $3.23, none beat SPY. On the last thirteen, all did. The JLT period complicates an operating interpretation. [Q2 FY2019](2019-07-31/analysis.json) showed growth of 22.8% in Risk and Insurance Services versus 9.1% in Consulting. Expenses grew 20.6% against revenue growth of 16.5% and the margin fell 287 basis points. A reported growth comparison spanning an acquisition cannot separate recurring organic growth from consolidation. The subsequent returns give no basis for treating that growth rate as sustainable.

**The extreme scenario became commonplace.** Of 209 starts in these years, 153 landed at XBULL and 149 ended above every scenario. All 53 starts in 2020 exceeded even the highest projected price. On [March 20](2020-03-20/analysis.json) the $79.87 stock was still RICH at 23.4×. The [two-year price](2020-03-20/outcome.json) reached $162.33 against a maximum scenario of $130.02. M12–24 of +88.7% shows that the recovery lasted through much of the second year.

The largest excess came from [January 22, 2021](2021-01-22/analysis.json). Latest reported revenue was flat, Risk and Insurance Services grew 3.9% and Consulting contracted 5.0%. At 32.7×, the $111.52 share already cost more than BULL. It [earned 59.0%](2021-01-22/outcome.json) against SPY's 6.5%. Across the 182 RICH starts, 177 beat SPY at three years too. The pattern survived a longer horizon. It still represents one revaluation over a changing business and earnings basis.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018–2021 | 209 | 209 | +40.2 | -0.6 to +119.8 | +16.5 | +25.7 | -22.3 | 162 | 167 | 22 |
| CHEAP | 6 | 6 | +41.0 | -0.6 to +51.0 | +17.6 | +26.8 | -35.8 | 4 | 6 | 6 |
| FAIR | 21 | 21 | +32.7 | +7.6 to +47.6 | +16.3 | +23.2 | -35.8 | 12 | 21 | 7 |
| RICH | 182 | 182 | +42.8 | +11.8 to +119.8 | +16.4 | +26.5 | -19.2 | 146 | 140 | 9 |
| 2018 · RICH · AVOID | 4 | 4 | +39.9 | +36.7 to +43.1 | +18.9 | +19.0 | -15.2 | 4 | 4 | 0 |
| 2018 · FAIR · WATCHLIST | 6 | 6 | +30.8 | +8.2 to +36.1 | +14.4 | +19.1 | -31.1 | 3 | 6 | 3 |
| 2018 · CHEAP · ACCUMULATE | 6 | 6 | +41.0 | -0.6 to +51.0 | +17.6 | +26.8 | -35.8 | 4 | 6 | 6 |
| 2018 · FAIR · ACCUMULATE | 15 | 15 | +32.8 | +7.6 to +47.6 | +16.5 | +23.9 | -35.8 | 9 | 15 | 4 |
| 2018 · RICH · WATCHLIST | 12 | 12 | +38.3 | +28.4 to +41.1 | +8.6 | +23.6 | -35.8 | 10 | 7 | 1 |
| 2018 · RICH · ACCUMULATE | 7 | 7 | +42.9 | +39.9 to +44.5 | +21.4 | +28.6 | -35.8 | 7 | 6 | 0 |
| 2018 · RICH · BUY | 2 | 2 | +51.9 | +50.6 to +53.1 | -4.3 | +39.4 | -35.8 | 2 | 0 | 0 |
| 2019 · RICH · ACCUMULATE | 4 | 4 | +40.8 | +37.3 to +46.5 | -7.7 | +32.5 | -35.8 | 4 | 0 | 0 |
| 2019 · RICH · AVOID | 48 | 48 | +47.6 | +25.9 to +77.3 | -2.1 | +21.9 | -35.8 | 41 | 22 | 7 |
| 2020 · RICH · AVOID | 53 | 53 | +48.7 | +31.0 to +119.8 | +19.8 | +41.3 | -19.2 | 52 | 49 | 1 |
| 2021 · RICH · AVOID | 52 | 52 | +31.9 | +11.8 to +60.6 | +27.5 | +17.7 | -19.2 | 26 | 52 | 0 |

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2018-01-05](2018-01-05/analysis.json) · Q3 FY2017 · FY2016 $3.42 | 4 | 4 | +39.9 | +36.7 to +43.1 | +18.9 | +19.0 | -15.2 | 4 | 4 | 0 |
| [2018-02-02](2018-02-02/analysis.json) · Q4 FY2017 · FY2017 $3.92 | 12 | 12 | +20.2 | -0.6 to +49.3 | +15.7 | +22.8 | -21.4 | 5 | 12 | 6 |
| [2018-04-27](2018-04-27/analysis.json) · Q1 FY2018 · FY2017 $3.92 | 13 | 13 | +32.8 | +19.1 to +38.6 | +16.5 | +24.8 | -35.8 | 9 | 13 | 5 |
| [2018-07-27](2018-07-27/analysis.json) · Q2 FY2018 · FY2017 $3.92 | 13 | 13 | +42.7 | +37.9 to +51.0 | +20.5 | +24.9 | -35.8 | 13 | 13 | 2 |
| [2018-10-26](2018-10-26/analysis.json) · Q3 FY2018 · FY2017 $3.92 | 14 | 14 | +39.1 | +28.4 to +53.1 | -2.7 | +30.2 | -35.8 | 12 | 2 | 1 |
| [2019-02-01](2019-02-01/analysis.json) · Q4 FY2018 · FY2018 $3.23 | 12 | 12 | +31.6 | +25.9 to +39.9 | -11.8 | +19.0 | -35.8 | 5 | 0 | 7 |
| [2019-04-26](2019-04-26/analysis.json) · Q1 FY2019 · FY2018 $3.23 | 14 | 14 | +44.2 | +39.8 to +48.6 | -5.4 | +20.1 | -35.8 | 14 | 1 | 0 |
| [2019-07-31](2019-07-31/analysis.json) · Q2 FY2019 · FY2018 $3.23 | 13 | 13 | +60.9 | +52.8 to +77.3 | +7.0 | +26.8 | -35.8 | 13 | 12 | 0 |
| [2019-10-30](2019-10-30/analysis.json) · Q3 FY2019 · FY2018 $3.23 | 13 | 13 | +58.1 | +42.1 to +64.8 | +7.0 | +27.0 | -35.8 | 13 | 13 | 0 |
| [2020-01-31](2020-01-31/analysis.json) · Q4 FY2019 · FY2019 $3.41 | 13 | 13 | +55.6 | +31.0 to +119.8 | +2.7 | +52.0 | -22.3 | 12 | 9 | 1 |
| [2020-05-01](2020-05-01/analysis.json) · Q1 FY2020 · FY2019 $3.41 | 13 | 13 | +47.6 | +36.3 to +70.6 | +15.8 | +50.0 | -16.1 | 13 | 13 | 0 |
| [2020-07-31](2020-07-31/analysis.json) · Q2 FY2020 · FY2019 $3.41 | 13 | 13 | +42.4 | +33.9 to +55.0 | +23.4 | +39.7 | -19.2 | 13 | 13 | 0 |
| [2020-10-30](2020-10-30/analysis.json) · Q3 FY2020 · FY2019 $3.41 | 13 | 13 | +51.9 | +45.1 to +62.4 | +39.6 | +41.4 | -19.2 | 13 | 13 | 0 |
| [2021-01-29](2021-01-29/analysis.json) · Q4 FY2020 · FY2020 $3.94 | 13 | 13 | +43.6 | +37.0 to +60.6 | +37.1 | +38.7 | -19.2 | 13 | 13 | 0 |
| [2021-04-28](2021-04-28/analysis.json) · Q1 FY2021 · FY2020 $3.94 | 12 | 12 | +35.0 | +28.5 to +38.2 | +29.8 | +19.0 | -19.2 | 9 | 12 | 0 |
| [2021-07-23](2021-07-23/analysis.json) · Q2 FY2021 · FY2020 $3.94 | 13 | 13 | +26.5 | +20.9 to +32.9 | +25.5 | +11.1 | -19.2 | 1 | 13 | 0 |
| [2021-10-22](2021-10-22/analysis.json) · Q3 FY2021 · FY2020 $3.94 | 11 | 11 | +16.7 | +11.8 to +23.7 | +17.8 | +6.7 | -19.2 | 0 | 11 | 0 |

## 2022–2026 · A relative warning became an absolute one

The 141 completed RICH starts in this period produced 93 successful warnings. Those successes accumulated late. Six came from 2022, 39 from 2023 and 48 from 2024. The median return to the average price in year two for all 141 was still +14.8%. An investor who used every warning to exit would frequently have given up positive absolute performance.

**2023 is a good illustration.** All 52 starts were RICH and AVOID. All had positive M12–24, at least +6.7%. Only seven beat SPY in two years and none of the 50 starts with three-year results beat it over that longer horizon. On [November 3](2023-11-03/analysis.json) the latest quarter showed a 12.8% rise in revenue, 12.4% growth in Risk and Insurance Services and 13.1% in Consulting. Operating margin improved 192 basis points. This looked like broad growth. At $193.93 the multiple was already 32.1× against a 24.5× historical median.

The [one-year return](2023-11-03/outcome.json) was +14.6%. In the second year the price averaged 11.9% above entry, yet the endpoint of $177.13 was the lowest close within the two-year path. Even with $6.48 of cash, total return was −5.3% against SPY's +60.5%. The 65.8-point lag is as much a statement about what the index did as about the size of the stock's loss.

**The 2024 starts had weaker paths.** Of the 50 completed dates, 41 had negative M12–24 and none beat SPY or cleared the hurdle. On [January 26](2024-01-26/analysis.json), growth of 10.6% and a higher $7.53 EPS anchor briefly supported FAIR at $192.99. That entry [lost 1.8%](2024-01-26/outcome.json) against a 45.1% gain in SPY. The model's FAIR band gave little protection against the combination of a weaker share price and an unusually strong index.

The [October 17, 2025](2025-10-17/analysis.json) CHEAP call arrived at $189.59. With FY2024 EPS of $8.18 it cost 23.2×, now below a 25.4× historical median. Reported revenue was growing 11.5% while the operating margin fell 103 basis points. The shift in valuation reflected both a higher earnings anchor and a history now containing expensive years. This is the first opportunity since 2018 to see how CHEAP behaves on the newer earnings convention. Its full two-year result is pending.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022–2026 | 258 | 154 | +19.5 | -21.0 to +54.0 | -25.8 | +16.4 | -19.2 | 47 | 31 | 98 |
| CHEAP | 50 | 0 | — | — | — | — | — | — | — | — |
| FAIR | 38 | 13 | +34.2 | -1.8 to +50.0 | +10.7 | +21.8 | -19.2 | 9 | 9 | 5 |
| RICH | 170 | 141 | +12.9 | -21.0 to +54.0 | -27.3 | +14.8 | -19.2 | 38 | 22 | 93 |
| 2022 · RICH · AVOID | 37 | 37 | +33.1 | +19.5 to +51.3 | -1.0 | +21.8 | -13.8 | 21 | 15 | 6 |
| 2022 · FAIR · WATCHLIST | 11 | 11 | +34.9 | +29.5 to +50.0 | +15.2 | +22.4 | -19.2 | 9 | 9 | 5 |
| 2022 · RICH · WATCHLIST | 4 | 4 | +52.5 | +48.1 to +53.5 | -11.8 | +35.5 | -12.3 | 4 | 0 | 0 |
| 2023 · RICH · AVOID | 52 | 52 | +19.4 | -7.9 to +54.0 | -26.2 | +20.9 | -13.2 | 13 | 7 | 39 |
| 2024 · RICH · AVOID | 50 | 48 | -12.2 | -21.0 to +1.6 | -51.4 | -13.3 | -35.6 | 0 | 0 | 48 |
| 2024 · FAIR · AVOID | 2 | 2 | -0.5 | -1.8 to +0.8 | -44.8 | +8.0 | -27.7 | 0 | 0 | 0 |
| 2025 · RICH · AVOID | 27 | 0 | — | — | — | — | — | — | — | — |
| 2025 · FAIR · WATCHLIST | 12 | 0 | — | — | — | — | — | — | — | — |
| 2025 · FAIR · ACCUMULATE | 2 | 0 | — | — | — | — | — | — | — | — |
| 2025 · CHEAP · ACCUMULATE | 9 | 0 | — | — | — | — | — | — | — | — |
| 2025 · CHEAP · BUY | 2 | 0 | — | — | — | — | — | — | — | — |
| 2026 · CHEAP · ACCUMULATE | 11 | 0 | — | — | — | — | — | — | — | — |
| 2026 · CHEAP · BUY | 28 | 0 | — | — | — | — | — | — | — | — |
| 2026 · FAIR · ACCUMULATE | 5 | 0 | — | — | — | — | — | — | — | — |
| 2026 · FAIR · WATCHLIST | 6 | 0 | — | — | — | — | — | — | — | — |

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2022-01-07](2022-01-07/analysis.json) · Q3 FY2021 · FY2020 $3.94 | 3 | 3 | +24.6 | +19.5 to +29.9 | +16.8 | +13.6 | -19.2 | 0 | 3 | 0 |
| [2022-01-28](2022-01-28/analysis.json) · Q4 FY2021 · FY2021 $6.13 | 12 | 12 | +31.2 | +19.7 to +41.0 | +13.7 | +19.5 | -19.2 | 5 | 11 | 1 |
| [2022-04-22](2022-04-22/analysis.json) · Q1 FY2022 · FY2021 $6.13 | 13 | 13 | +37.7 | +21.0 to +50.0 | -1.0 | +24.1 | -13.8 | 9 | 5 | 7 |
| [2022-07-22](2022-07-22/analysis.json) · Q2 FY2022 · FY2021 $6.13 | 13 | 13 | +43.0 | +29.0 to +53.5 | -1.8 | +26.4 | -12.3 | 12 | 5 | 0 |
| [2022-10-21](2022-10-21/analysis.json) · Q3 FY2022 · FY2021 $6.13 | 14 | 14 | +34.6 | +25.2 to +47.0 | -20.0 | +25.2 | -12.3 | 8 | 0 | 6 |
| [2023-01-27](2023-01-27/analysis.json) · Q4 FY2022 · FY2022 $6.04 | 12 | 12 | +44.1 | +31.0 to +54.0 | +1.6 | +30.5 | -10.6 | 11 | 7 | 1 |
| [2023-04-21](2023-04-21/analysis.json) · Q1 FY2023 · FY2022 $6.04 | 13 | 13 | +25.7 | +17.6 to +36.5 | -14.5 | +22.7 | -13.2 | 2 | 0 | 11 |
| [2023-07-21](2023-07-21/analysis.json) · Q2 FY2023 · FY2022 $6.04 | 13 | 13 | +8.5 | +4.0 to +13.3 | -39.4 | +14.8 | -19.0 | 0 | 0 | 13 |
| [2023-10-20](2023-10-20/analysis.json) · Q3 FY2023 · FY2022 $6.04 | 14 | 14 | -2.8 | -7.9 to +5.0 | -55.1 | +9.6 | -27.7 | 0 | 0 | 14 |
| [2024-01-26](2024-01-26/analysis.json) · Q4 FY2023 · FY2023 $7.53 | 12 | 12 | -10.0 | -14.6 to +0.8 | -44.2 | +0.4 | -29.9 | 0 | 0 | 10 |
| [2024-04-19](2024-04-19/analysis.json) · Q1 FY2024 · FY2023 $7.53 | 13 | 13 | -16.5 | -21.0 to -9.8 | -57.0 | -8.6 | -34.9 | 0 | 0 | 13 |
| [2024-07-19](2024-07-19/analysis.json) · Q2 FY2024 · FY2023 $7.53 | 13 | 13 | -13.9 | -20.4 to -9.7 | -55.2 | -19.4 | -35.6 | 0 | 0 | 13 |
| [2024-10-18](2024-10-18/analysis.json) · Q3 FY2024 · FY2023 $7.53 | 15 | 9 | -5.1 | -13.0 to +1.3 | -31.3 | -19.6 | -35.6 | 0 | 0 | 9 |
| [2025-01-31](2025-01-31/analysis.json) · Q4 FY2024 · FY2024 $8.18 | 11 | 0 | — | — | — | — | — | — | — | — |
| [2025-04-17](2025-04-17/analysis.json) · Q1 FY2025 · FY2024 $8.18 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2025-07-18](2025-07-18/analysis.json) · Q2 FY2025 · FY2024 $8.18 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2025-10-17](2025-10-17/analysis.json) · Q3 FY2025 · FY2024 $8.18 | 15 | 0 | — | — | — | — | — | — | — | — |
| [2026-01-30](2026-01-30/analysis.json) · Q4 FY2025 · FY2025 $8.43 | 11 | 0 | — | — | — | — | — | — | — | — |
| [2026-04-17](2026-04-17/analysis.json) · Q1 FY2026 · FY2025 $8.43 | 14 | 0 | — | — | — | — | — | — | — | — |
| [2026-07-22](2026-07-22/analysis.json) · Q2 FY2026 · FY2025 $8.43 | 12 | 0 | — | — | — | — | — | — | — | — |
| [2026-10-16](2026-10-16/analysis.json) · Q3 FY2026 · FY2025 $8.43 | 9 | 0 | — | — | — | — | — | — | — | — |

## Which accounting choices move the calls?

The [separate input checks](../../../retro/financial_checks.md) show that using positive continuing GAAP profits throughout and skipping nonpositive years changes 357 states. Keeping the issuer's adjustment only where GAAP is nonpositive changes 307. On February 12, 2009, the first test falls back to $0.99 from the previous year. The floor drops from $24.65 to $20.79. CHEAP becomes RICH and the legacy tier moves from BUY to ACCUMULATE. Changing the earnings history also changes the comparator multiples and scenario growth rates.

By comparison, setting the expense signal to its BASE score changes 4 classifications. Removing its weight and redistributing it proportionally over the other five components changes 9. These checks use the dated financial inputs alone. They establish the importance of the earnings definition to the classification, leaving the choice of convention to independent accounting evidence.

## Which starts can be scored?

The market series ends on December 16, 2026. Each horizon includes every start for which that much time has elapsed. Changes down the table reflect both horizon and sample composition.

| Horizon | First start | Last start | N | TR % | vs SPY pp | Clear | Beat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 6m | 2008-01-04 | 2026-06-12 | 963 | +8.0 | +1.6 | 509 | 583 |
| 1y | 2008-01-04 | 2025-12-12 | 937 | +16.4 | +4.7 | 528 | 609 |
| 2y | 2008-01-04 | 2024-12-13 | 885 | +35.8 | +10.1 | 539 | 651 |
| 3y | 2008-01-04 | 2023-12-15 | 833 | +60.9 | +20.2 | 572 | 699 |

The 104 starts after December 13, 2024 have no two-year result. Each appears once below at its longest elapsed horizon. The first and last dates bound each group, which can include gaps. A partial high, low or average in an outcome file counts toward none of the two-year tests.

| Longest horizon · state | First start | Last start | N | TR % | vs SPY pp | Clear | Beat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1y · CHEAP | 2025-10-17 | 2025-12-12 | 9 | +15.7 | +5.1 | 6 | 7 |
| 1y · FAIR | 2025-07-11 | 2025-10-10 | 14 | -10.1 | -28.9 | 0 | 0 |
| 1y · RICH | 2024-12-20 | 2025-07-03 | 29 | -20.8 | -40.2 | 0 | 0 |
| 6m · CHEAP | 2025-12-19 | 2026-06-12 | 26 | +4.7 | -7.2 | 10 | 9 |
| None · CHEAP | 2026-06-18 | 2026-10-16 | 15 | — | — | — | — |
| None · FAIR | 2026-08-07 | 2026-12-11 | 11 | — | — | — | — |

The nine CHEAP starts with one year of data gained a median 15.7%. The 26 with six months at most lagged SPY by a median 7.2 points. These are different purchases with different endpoints. The [January 16, 2026 observation](2026-01-16/analysis.json) is the first under the new trading symbol. None of the 50 later-period CHEAP starts contributes to the headline success rate.

## How much independent history is there?

Start with the first observation of the indicated year, take the next observation strictly after its two-year closing date and repeat. These are two illustrations of sensitivity to the starting week. Each row avoids overlapping two-year windows internally. The rows overlap each other. Neither is a backtested portfolio.

| First year | Entry dates | N | TR % | vs SPY pp | M12–24 % | Held |
| --- | --- | --- | --- | --- | --- | --- |
| 2008 | 2008-01-04, 2010-01-08, 2012-01-13, 2014-01-17, 2016-01-22, 2018-01-26, 2020-01-31, 2022-02-04, 2024-02-09 | 9 | +36.7 | +9.5 | +20.3 | 5 |
| 2009 | 2009-01-02, 2011-01-07, 2013-01-11, 2015-01-16, 2017-01-20, 2019-01-25, 2021-01-29, 2023-02-03 | 8 | +34.0 | +6.5 | +23.6 | 4 |

Both schedules show positive median excess and roughly half the calls held. These few observations suggest a distinction worth testing elsewhere. A broker can compound earnings and outperform for years while its own backward-looking multiple distribution repeatedly labels it expensive. Comparing similarly acquisitive brokers over the same dates would help separate valuation from business mix. Keep their accounting conventions and publication dates explicit.

A second question concerns evidence from expenses. Expense growth relative to revenue and change in operating margin are algebraically linked. If revenue grows by a fraction *g* and expenses grow by *g + d*, the margin change equals −(1 − prior margin) × *d* / (1 + *g*). Different thresholds can give different scores, but an expense gap and a margin decline often describe the same event. They cannot provide two independent confirmations of deteriorating operations. The later profile's lower risk score also offers no independent evidence about earlier calls. The historical models used risk 2.

### Reproduction

Run `python3 retro/tools/financial_findings.py MRSH` from the repository root to print all tables in order. Add `--check` to compare them with this file. The [script](../../../retro/tools/financial_findings.py) reads saved analyses, model literals and outcome files. The [weekly series](SERIES.md) links individual observations. The dated examples and proposed tests are hindsight. Keep them out of the facts, builders, engines and rules of every ticker.
