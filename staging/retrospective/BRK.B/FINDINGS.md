# Berkshire Hathaway Class B (BRK.B) retrospective findings, 2008–2026

**Hindsight only.** In February 2020, two Berkshire purchases four days apart ended up with almost the same two-year closing price. The model called one RICH and the other CHEAP. The first landed at XBULL and the second at BEAR. A new annual earnings figure had moved the price scenarios so far that the model's description of an ordinary recovery reversed.

That is the central problem in this series. Berkshire owns businesses and a large portfolio of securities. Reported net income includes changes in the market value of listed equities from 2018. P/E can move sharply even when the share price barely changes. The model carries the latest eligible annual profit, so the effect lasts long after a new quarterly result arrives. The [methodology and filing discussion](../../../retro/README.md#brkb-berkshire-hathaway-class-b) covers the tax benefit, loss year, investment marks and Class A equivalents.

The 270 completed CHEAP starts gained a median 32.7% to the average price in year two against 17.1% for RICH. Yet fewer than half the CHEAP starts beat SPY. For an investor trying to choose between Berkshire and an index fund, that distinction matters more than the headline count of successful calls.

## How to read the evidence

The [weekly series](SERIES.md) contains 989 starts from January 4, 2008 through December 11, 2026. Only the 885 through December 13, 2024 have complete two-year paths. Adjacent weeks share almost the entire holding period. A year of correct calls can come from one market move.

Each row counts **weekly entry dates**. The first table groups them by start period, then separately by price state. In each period the first table breaks out the states and then the annual legacy tiers. The second follows successive runs with the same reported quarter and annual EPS anchor, split at period boundaries. Its linked date opens the first analysis in that run. Other inputs can move within a run. Entries in different breakdowns count the same weeks.

**All** includes every start. **2y** counts those with a completed two-year horizon. Other than those counts, these tables use only completed paths. **TR** is total return including cash dividends without reinvestment. **vs SPY** is the excess total return in percentage points. **M12–24** is the price change from entry to the average daily close after month 12 through month 24, excluding dividends. It puts less weight on a single exit date. **DD** is the largest decline from a running closing high, starting with the entry price. Performance columns show medians, averaging the middle two observations for an even count. The range gives both extremes of TR. A dash marks an unavailable measure or a singleton range.

**Clear** counts returns at or above the compounded 15% annual hurdle. **Beat** counts strictly positive excess. **Held** counts the saved two-year price-state checks. CHEAP requires either success, RICH requires missing the hurdle and strictly lagging SPY, and FAIR requires finishing within 15 points of SPY, inclusive. The calculations use each outcome's separately rounded fields, including the two-year hurdle of +32.2%. A tie with SPY is neither a win nor a lag. A legacy tier like BUY has no separate success test here.

| Start | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 105 | +9.3 | -27.2 to +82.9 | -9.4 | +15.4 | -31.3 | 23 | 26 | 52 |
| 2010–2013 | 209 | 209 | +32.2 | -3.3 to +74.2 | -0.1 | +25.6 | -10.8 | 105 | 102 | 111 |
| 2014–2017 | 208 | 208 | +20.2 | +2.3 to +70.0 | +0.4 | +19.5 | -16.1 | 63 | 109 | 105 |
| 2018–2021 | 209 | 209 | +26.4 | -15.8 to +101.3 | -5.7 | +13.6 | -26.6 | 71 | 100 | 140 |
| 2022–2026 | 258 | 154 | +36.5 | +6.1 to +78.2 | -3.5 | +32.2 | -14.9 | 86 | 55 | 95 |
| All | 989 | 885 | +24.2 | -27.2 to +101.3 | -1.5 | +20.6 | -16.3 | 348 | 392 | 503 |
| CHEAP | 275 | 270 | +35.7 | -27.2 to +101.3 | -0.6 | +32.7 | -14.9 | 150 | 129 | 183 |
| FAIR | 123 | 75 | +24.5 | -25.7 to +66.6 | +4.4 | +19.0 | -16.1 | 28 | 51 | 44 |
| RICH | 591 | 540 | +19.7 | -21.6 to +82.9 | -3.2 | +17.1 | -16.8 | 170 | 212 | 276 |

### How the two tests combine

| State | 2y | Both | Hurdle only | SPY only | Neither | TR < 0 | M12–24 < 0 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 270 | 96 | 54 | 33 | 87 | 18 | 34 |
| FAIR | 75 | 25 | 3 | 26 | 21 | 5 | 8 |
| RICH | 540 | 122 | 48 | 90 | 280 | 44 | 70 |
| All | 885 | 243 | 105 | 149 | 388 | 67 | 112 |

Of 183 successful CHEAP calls, only 96 satisfied both tests. For RICH, four starts that met neither positive test still failed the strict lag requirement because excess rounded to zero. See [June 6, 2008](2008-06-06/outcome.json), [December 4, 2009](2009-12-04/outcome.json), [February 18, 2011](2011-02-18/outcome.json) and [March 14, 2014](2014-03-14/outcome.json).

### The price path and the scenarios

A landing identifies whichever of the four projected prices lies closest to the two-year closing price, even when the close lies outside the entire range. The next two columns count such misses separately. The last columns compare closes with the model's EPP floor frozen at entry. That estimate multiplies the carried EPS by a low historical multiple derived from annual P/E lows. **Fell through** counts a subsequent close strictly below that floor among starts at or above it. Prices use the entry share basis throughout.

| Start | 2y | BEAR | BASE | BULL | XBULL | Below all | Above all | Below EPP at entry | Fell through |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 25 | 36 | 44 | 0 | 0 | 0 | 14 | 47/91 |
| 2010–2013 | 209 | 0 | 79 | 130 | 0 | 0 | 0 | 0 | 23/209 |
| 2014–2017 | 208 | 0 | 62 | 146 | 0 | 0 | 0 | 0 | 0/208 |
| 2018–2021 | 209 | 14 | 97 | 46 | 52 | 0 | 0 | 53 | 0/156 |
| 2022–2026 | 154 | 0 | 146 | 8 | 0 | 0 | 0 | 96 | 9/58 |
| All | 885 | 39 | 420 | 374 | 52 | 0 | 0 | 163 | 79/722 |

Every two-year endpoint fell inside the full range of projected prices. That seemingly excellent coverage owes much to the distance between the outer cases. On some later dates XBULL is over $50,000 per Class B share. The price was also below the model's floor at entry on 163 completed dates. A range that wide and a floor that can exceed the current price both call for a check against actual dollar outcomes.

## 2008–2009 · A falling price and an even faster fall in earnings

Dates before January 21, 2010 use the Class B share as it traded then. One Class A equivalent represented 30 such shares. The high dollar prices and EPS in this period are intentional. Each return follows the same economic interest through the subsequent split. Berkshire paid no cash dividend, while the SPY comparison includes dividends.

**The opening CHEAP call provided little downside protection.** On [January 4, 2008](2008-01-04/analysis.json), the $4,550 close stood at 19.1× FY2006 EPS of $238.13, above the 15.4× historical median. The classification reflects more than a comparison with that median. The model projected $5,094 at BASE and put its EPP floor at $3,334. The [subsequent path](2008-01-04/outcome.json) reached $2,300 in March 2009, below both that floor and the $2,424 BEAR price. The two-year loss was 27.2%. The price averaged 32.4% below entry in year two.

Of 34 CHEAP starts in 2008 only one cleared the hurdle. Twelve beat SPY and none did both. The median drawdown was 50.5%, and 25 starts had a negative return to the average close in year two. None of the 34 beat the index at three years. Even the [November 21 entry](2008-11-21/outcome.json) at $2,914, which gained 38.6% over two years, lagged SPY by 18.4 points.

**The annual release changed the call near the trough.** On [February 27, 2009](2009-02-27/analysis.json), $2,564 meant 9.0× FY2007 EPS of $284.93. Four days later, [March 3](2009-03-03/analysis.json) showed $2,370 at 22.1× FY2008's $107.47. CHEAP and BUY gave way to RICH and AVOID despite the lower share price. The latest quarter gives a sense of the competing signals. Premiums earned grew 5.1% and the after-tax underwriting margin improved by more than ten percentage points. Consolidated revenue fell 12.3% and the net margin was just 0.5%. The proxy captures both sides of that divergence. It combines premium growth, changes in underwriting profitability, insurance investment income growth, revenue growth, net margin change and a theme assessment. A higher underwriting margin can lift that score even as the earnings figure driving valuation falls.

The [earlier purchase](2009-02-27/outcome.json) earned 65.5% and the [later one](2009-03-03/outcome.json) 82.9%. Each lagged SPY. The scoring rule rewards the first call for clearing the hurdle and penalizes the second for the same reason. Across all ten starts on the Q4 FY2008 release, nine cleared and none beat SPY. Across the thirteen starts on Q2 FY2009, none did either. The annual denominator and the RICH call stayed the same as the opportunity changed.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 105 | +9.3 | -27.2 to +82.9 | -9.4 | +15.4 | -31.3 | 23 | 26 | 52 |
| CHEAP | 43 | 43 | +3.9 | -27.2 to +78.2 | -13.0 | -5.1 | -50.5 | 8 | 12 | 20 |
| FAIR | 5 | 5 | -14.4 | -25.7 to +4.4 | -0.7 | -32.0 | -50.9 | 0 | 1 | 5 |
| RICH | 57 | 57 | +13.7 | -21.6 to +82.9 | -8.7 | +20.4 | -23.6 | 15 | 13 | 27 |
| 2008 · CHEAP · ACCUMULATE | 3 | 3 | -19.2 | -27.2 to -16.6 | -2.4 | -32.1 | -52.0 | 0 | 1 | 1 |
| 2008 · CHEAP · BUY | 31 | 31 | +0.4 | -26.3 to +38.6 | -4.6 | -6.0 | -50.5 | 1 | 11 | 12 |
| 2008 · FAIR · ACCUMULATE | 4 | 4 | -17.1 | -25.7 to -14.3 | -2.0 | -32.6 | -51.5 | 0 | 0 | 4 |
| 2008 · RICH · BUY | 13 | 13 | -3.8 | -21.6 to +4.6 | +9.4 | -15.7 | -50.5 | 0 | 11 | 1 |
| 2008 · FAIR · BUY | 1 | 1 | +4.4 | — | +12.7 | -4.4 | -50.5 | 0 | 1 | 1 |
| 2009 · CHEAP · BUY | 9 | 9 | +41.2 | +20.5 to +78.2 | -19.5 | +36.8 | -23.2 | 7 | 0 | 7 |
| 2009 · RICH · AVOID | 44 | 44 | +20.1 | +0.6 to +82.9 | -12.3 | +25.6 | -17.4 | 15 | 2 | 26 |

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2008-01-04](2008-01-04/analysis.json) · Q3 FY2007 · FY2006 $238.13 | 9 | 9 | -19.8 | -27.2 to -14.3 | -3.4 | -32.0 | -52.0 | 0 | 1 | 5 |
| [2008-03-04](2008-03-04/analysis.json) · Q4 FY2007 · FY2007 $284.93 | 9 | 9 | -7.6 | -13.4 to -4.8 | +2.2 | -24.0 | -50.5 | 0 | 6 | 6 |
| [2008-05-06](2008-05-06/analysis.json) · Q1 FY2008 · FY2007 $284.93 | 14 | 14 | -2.6 | -21.6 to +4.6 | +9.8 | -13.9 | -50.5 | 0 | 12 | 2 |
| [2008-08-12](2008-08-12/analysis.json) · Q2 FY2008 · FY2007 $284.93 | 13 | 13 | +3.6 | -11.1 to +13.6 | -4.6 | -5.5 | -50.5 | 0 | 5 | 5 |
| [2008-11-11](2008-11-11/analysis.json) · Q3 FY2008 · FY2007 $284.93 | 16 | 16 | +31.6 | +14.0 to +78.2 | -20.6 | +28.2 | -29.7 | 8 | 0 | 8 |
| [2009-03-03](2009-03-03/analysis.json) · Q4 FY2008 · FY2008 $107.47 | 10 | 10 | +40.4 | +28.0 to +82.9 | -21.6 | +35.5 | -16.0 | 9 | 0 | 1 |
| [2009-05-12](2009-05-12/analysis.json) · Q1 FY2009 · FY2008 $107.47 | 13 | 13 | +31.3 | +0.6 to +40.1 | -17.8 | +37.2 | -16.0 | 6 | 0 | 7 |
| [2009-08-11](2009-08-11/analysis.json) · Q2 FY2009 · FY2008 $107.47 | 13 | 13 | +8.8 | +1.5 to +21.8 | -10.8 | +20.4 | -24.4 | 0 | 0 | 13 |
| [2009-11-10](2009-11-10/analysis.json) · Q3 FY2009 · FY2008 $107.47 | 8 | 8 | +14.9 | +7.8 to +18.3 | -0.9 | +17.4 | -24.4 | 0 | 2 | 5 |

## 2010–2013 · The split left RICH intact and a weaker earnings year prolonged it

**The apparent January price collapse is a change of units.** The [January 15, 2010 model](2010-01-15/analysis.json) showed $3,247 and FY2008 EPS of $107.47. Divide both by 50 and the equivalent values are $64.94 and about $2.15. After the split one Class A equivalent represented 1,500 Class B shares. The [January 22 model](2010-01-22/analysis.json) showed $70.10 and $2.15. P/E rose from 30.2× to 32.6×. The call stayed RICH and AVOID. The first start's [two-year price](2010-01-15/outcome.json) of $3,888.50 is $77.77 in the new units, close to the second start's [$79.91](2010-01-22/outcome.json).

There was little reward to entry in 2010 whichever price state applied. Across 52 starts, none cleared the hurdle and only one beat SPY. Median excess was −21.0 points. The thirteen CHEAP dates all failed, with a median M12–24 of −1.5% on the eleven ACCUMULATE dates and +8.7% on the two BUY dates. The exact split treatment matters to getting the arithmetic right. It cannot explain the broad relative weakness after January.

**The 2011 retreat proved a better entry.** All thirteen starts on the Q2 FY2011 figures cleared both tests. [September 23](2011-09-23/analysis.json) was the single CHEAP and BUY observation in the year. At $66.37 the multiple was 12.6× against a 15.6× median. The latest quarter had 30.4% growth in premiums and an underwriting margin near zero. The [two-year return](2011-09-23/outcome.json) reached 74.2%, with a 54.9% gain to the average price in year two and a 9.6% drawdown.

**Then earnings weakened and the recovery continued.** The [February 28, 2012 release observation](2012-02-28/analysis.json) carried $4.14 against the previous $5.29. Premiums grew 8%, insurance investment income fell 9.4% and the after-tax underwriting margin turned negative. At $79.44 and 19.2× the stock was RICH. It [rose 45.7%](2012-02-28/outcome.json). All 53 starts on the $4.14 anchor through March 1, 2013 were RICH and AVOID. All 53 beat SPY and cleared the hurdle. All landed at BULL. The smallest M12–24 gain was 33.1%.

The next 52 starts on $5.98 produced a median M12–24 of 23.6% and only twelve wins against the index. The stronger earnings base came after a considerable rise in price. One hypothesis for other insurers is that unusually weak underwriting years can make a recovery look expensive long after much of the loss is understood. Testing it would require independent loss episodes and separating underwriting from investment results.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2010–2013 | 209 | 209 | +32.2 | -3.3 to +74.2 | -0.1 | +25.6 | -10.8 | 105 | 102 | 111 |
| CHEAP | 33 | 33 | +28.0 | -1.7 to +74.2 | +4.4 | +8.9 | -20.8 | 14 | 19 | 19 |
| FAIR | 30 | 30 | +47.6 | -0.2 to +65.9 | +3.5 | +26.2 | -15.1 | 23 | 20 | 16 |
| RICH | 146 | 146 | +25.1 | -3.3 to +72.5 | -2.4 | +26.4 | -8.6 | 68 | 63 | 76 |
| 2010 · RICH · AVOID | 35 | 35 | +6.9 | -3.3 to +19.8 | -21.9 | -2.1 | -24.4 | 0 | 1 | 34 |
| 2010 · FAIR · WATCHLIST | 4 | 4 | +2.9 | -0.2 to +10.8 | -17.1 | -1.8 | -24.4 | 0 | 0 | 0 |
| 2010 · CHEAP · ACCUMULATE | 11 | 11 | +6.2 | -1.7 to +9.3 | -22.1 | -1.5 | -24.4 | 0 | 0 | 0 |
| 2010 · CHEAP · BUY | 2 | 2 | +12.4 | +12.3 to +12.6 | -12.5 | +8.7 | -24.4 | 0 | 0 | 0 |
| 2011 · RICH · AVOID | 8 | 8 | +17.0 | +14.4 to +19.1 | -1.9 | +2.5 | -24.4 | 0 | 0 | 7 |
| 2011 · FAIR · WATCHLIST | 20 | 20 | +49.6 | +19.7 to +57.0 | +14.1 | +25.5 | -15.5 | 17 | 15 | 11 |
| 2011 · CHEAP · WATCHLIST | 7 | 7 | +28.0 | +22.3 to +37.1 | +7.0 | +8.4 | -20.8 | 1 | 6 | 6 |
| 2011 · FAIR · ACCUMULATE | 2 | 2 | +62.2 | +58.6 to +65.9 | +8.4 | +43.1 | -8.2 | 2 | 1 | 1 |
| 2011 · CHEAP · ACCUMULATE | 12 | 12 | +59.9 | +46.2 to +67.3 | +10.7 | +43.5 | -9.6 | 12 | 12 | 12 |
| 2011 · CHEAP · BUY | 1 | 1 | +74.2 | — | +19.1 | +54.9 | -9.6 | 1 | 1 | 1 |
| 2011 · RICH · WATCHLIST | 2 | 2 | +49.5 | +48.3 to +50.6 | +2.9 | +38.5 | -6.8 | 2 | 2 | 0 |
| 2012 · FAIR · WATCHLIST | 1 | 1 | +52.2 | — | +4.4 | +44.6 | -6.7 | 1 | 1 | 1 |
| 2012 · RICH · WATCHLIST | 7 | 7 | +42.9 | +36.2 to +46.6 | +1.7 | +40.7 | -8.4 | 7 | 6 | 0 |
| 2012 · RICH · AVOID | 44 | 44 | +56.9 | +45.7 to +72.5 | +14.6 | +42.7 | -8.5 | 44 | 44 | 0 |
| 2013 · RICH · AVOID | 50 | 50 | +21.8 | +9.5 to +58.9 | -4.4 | +24.4 | -10.8 | 15 | 10 | 35 |
| 2013 · FAIR · AVOID | 3 | 3 | +41.9 | +40.1 to +42.3 | +1.9 | +33.1 | -8.5 | 3 | 3 | 3 |

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2010-01-08](2010-01-08/analysis.json) · Q3 FY2009 · FY2008 $107.47 | 2 | 2 | +17.4 | +15.0 to +19.8 | +0.7 | +18.0 | -24.4 | 0 | 1 | 1 |
| [2010-01-22](2010-01-22/analysis.json) · Q3 FY2009 · FY2008 $2.15 | 6 | 6 | +3.2 | -0.1 to +14.0 | -24.8 | +0.8 | -24.4 | 0 | 0 | 6 |
| [2010-03-02](2010-03-02/analysis.json) · Q4 FY2009 · FY2009 $3.46 | 10 | 10 | -0.4 | -3.3 to +10.8 | -22.5 | -4.8 | -24.4 | 0 | 0 | 6 |
| [2010-05-11](2010-05-11/analysis.json) · Q1 FY2010 · FY2009 $3.46 | 13 | 13 | +7.9 | -1.7 to +12.6 | -21.3 | -0.6 | -24.4 | 0 | 0 | 0 |
| [2010-08-10](2010-08-10/analysis.json) · Q2 FY2010 · FY2009 $3.46 | 13 | 13 | +6.9 | +3.3 to +10.3 | -23.6 | -2.8 | -24.4 | 0 | 0 | 13 |
| [2010-11-09](2010-11-09/analysis.json) · Q3 FY2010 · FY2009 $3.46 | 16 | 16 | +13.4 | +5.4 to +19.1 | -4.6 | +2.6 | -24.4 | 0 | 0 | 15 |
| [2011-03-01](2011-03-01/analysis.json) · Q4 FY2010 · FY2010 $5.29 | 10 | 10 | +25.7 | +19.7 to +37.1 | +4.4 | +6.9 | -21.0 | 1 | 6 | 9 |
| [2011-05-10](2011-05-10/analysis.json) · Q1 FY2011 · FY2010 $5.29 | 13 | 13 | +49.6 | +37.7 to +65.9 | +19.1 | +25.2 | -15.5 | 13 | 13 | 3 |
| [2011-08-09](2011-08-09/analysis.json) · Q2 FY2011 · FY2010 $5.29 | 13 | 13 | +60.0 | +46.2 to +74.2 | +10.8 | +44.2 | -9.6 | 13 | 13 | 13 |
| [2011-11-08](2011-11-08/analysis.json) · Q3 FY2011 · FY2010 $5.29 | 16 | 16 | +48.6 | +36.2 to +58.6 | +1.6 | +41.2 | -6.7 | 16 | 12 | 7 |
| [2012-02-28](2012-02-28/analysis.json) · Q4 FY2011 · FY2011 $4.14 | 10 | 10 | +54.1 | +45.7 to +61.2 | +15.8 | +42.2 | -8.5 | 10 | 10 | 0 |
| [2012-05-08](2012-05-08/analysis.json) · Q1 FY2012 · FY2011 $4.14 | 13 | 13 | +54.1 | +47.0 to +62.4 | +4.1 | +42.9 | -8.5 | 13 | 13 | 0 |
| [2012-08-07](2012-08-07/analysis.json) · Q2 FY2012 · FY2011 $4.14 | 13 | 13 | +57.0 | +52.3 to +62.7 | +14.9 | +40.3 | -8.5 | 13 | 13 | 0 |
| [2012-11-06](2012-11-06/analysis.json) · Q3 FY2012 · FY2011 $4.14 | 17 | 17 | +58.9 | +44.4 to +72.5 | +14.5 | +39.2 | -8.5 | 17 | 17 | 0 |
| [2013-03-05](2013-03-05/analysis.json) · Q4 FY2012 · FY2012 $5.98 | 9 | 9 | +37.8 | +32.0 to +42.3 | +0.0 | +32.1 | -8.5 | 8 | 4 | 4 |
| [2013-05-07](2013-05-07/analysis.json) · Q1 FY2013 · FY2012 $5.98 | 13 | 13 | +22.9 | +19.3 to +32.2 | -9.1 | +23.4 | -8.7 | 1 | 0 | 12 |
| [2013-08-06](2013-08-06/analysis.json) · Q2 FY2013 · FY2012 $5.98 | 13 | 13 | +15.9 | +9.5 to +23.7 | -5.8 | +24.4 | -16.3 | 0 | 0 | 13 |
| [2013-11-05](2013-11-05/analysis.json) · Q3 FY2013 · FY2012 $5.98 | 9 | 9 | +14.2 | +12.1 to +19.4 | -3.4 | +21.5 | -16.3 | 0 | 0 | 9 |

## 2014–2017 · Four years without a CHEAP observation

Berkshire earned positive two-year returns on every one of these 208 starts. Only 63 cleared the hurdle. The model called 192 RICH and sixteen FAIR. All sixteen FAIR starts met their relative test, but the full period's excess returns already occupied a narrow range from −12.3 to +16.7 points. Most of the available outcomes were inside or close to the FAIR band. These four years offer no direct comparison with CHEAP.

**What did RICH get right?** Every 2014 date was RICH and AVOID, and none cleared the hurdle. The median return was +11.6% with M12–24 of +6.8%. In 2017 none of the 40 RICH dates cleared either. The median gain then was +17.8%, with a lag of 5.2 points against SPY. These warnings often identified slower absolute compounding even though selling would have sacrificed a positive return.

**The same label missed much of the 2016 advance.** Of 48 RICH starts, 40 cleared the hurdle, 43 beat SPY and just three warnings held. All 52 dates in the year had positive M12–24 of at least 23.1%. At three years only thirteen of the 52 still beat SPY. The strong second year was real, but the relative advantage proved sensitive to the horizon.

The annual releases help separate a change in entry multiple from a change in reported profit. On [March 1, 2016](2016-03-01/analysis.json), $136.94 on FY2015 EPS of $9.77 was 14.0×. Insurance investment income had risen 17.4% and premiums 10.6%. The price state was FAIR with an AVOID legacy tier. The [two-year closing price](2016-03-01/outcome.json) was $201.53, within twenty cents of BULL.

On [February 28, 2017](2017-02-28/analysis.json) EPS was almost unchanged at $9.76 while the price had reached $171.42. Premiums grew 16.2% but investment income fell 13.9%. The multiple was now 17.6×, and the stock was RICH. Its [two-year close](2017-02-28/outcome.json) was $201.30. Essentially the same exit price yielded 47.2% on the first purchase and 17.4% on the second. Both landed at BULL. This is a useful check on how much of the return difference arose from paying more for very similar trailing earnings.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014–2017 | 208 | 208 | +20.2 | +2.3 to +70.0 | +0.4 | +19.5 | -16.1 | 63 | 109 | 105 |
| FAIR | 16 | 16 | +25.1 | +18.7 to +66.6 | +0.3 | +22.9 | -16.1 | 4 | 9 | 16 |
| RICH | 192 | 192 | +18.6 | +2.3 to +70.0 | +0.5 | +16.1 | -16.1 | 59 | 100 | 89 |
| 2014 · RICH · AVOID | 51 | 51 | +11.6 | +2.3 to +16.4 | -1.7 | +6.8 | -18.7 | 0 | 16 | 34 |
| 2015 · RICH · AVOID | 53 | 53 | +21.7 | +6.5 to +53.9 | +1.4 | +12.3 | -14.1 | 19 | 31 | 22 |
| 2016 · RICH · AVOID | 48 | 48 | +38.5 | +16.2 to +70.0 | +6.8 | +33.2 | -14.9 | 40 | 43 | 3 |
| 2016 · FAIR · WATCHLIST | 2 | 2 | +61.0 | +55.5 to +66.6 | +11.9 | +40.9 | -9.2 | 2 | 2 | 2 |
| 2016 · FAIR · AVOID | 2 | 2 | +42.3 | +37.4 to +47.2 | +6.5 | +32.0 | -11.9 | 2 | 2 | 2 |
| 2017 · RICH · AVOID | 40 | 40 | +17.8 | +9.8 to +31.3 | -5.2 | +16.1 | -16.1 | 0 | 10 | 30 |
| 2017 · FAIR · WATCHLIST | 12 | 12 | +22.5 | +18.7 to +27.6 | -0.8 | +21.7 | -16.1 | 0 | 5 | 12 |

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2014-01-10](2014-01-10/analysis.json) · Q3 FY2013 · FY2012 $5.98 | 8 | 8 | +13.0 | +9.6 to +16.3 | +3.1 | +21.5 | -18.7 | 0 | 8 | 0 |
| [2014-03-04](2014-03-04/analysis.json) · Q4 FY2013 · FY2013 $7.90 | 9 | 9 | +14.7 | +12.8 to +16.4 | -0.3 | +10.3 | -18.7 | 0 | 3 | 5 |
| [2014-05-06](2014-05-06/analysis.json) · Q1 FY2014 · FY2013 $7.90 | 13 | 13 | +11.8 | +8.8 to +16.0 | -0.6 | +7.4 | -18.7 | 0 | 5 | 8 |
| [2014-08-05](2014-08-05/analysis.json) · Q2 FY2014 · FY2013 $7.90 | 14 | 14 | +5.6 | +2.3 to +13.8 | -6.8 | +0.3 | -18.7 | 0 | 0 | 14 |
| [2014-11-11](2014-11-11/analysis.json) · Q3 FY2014 · FY2013 $7.90 | 16 | 16 | +8.9 | +5.6 to +15.8 | -3.9 | -3.0 | -17.6 | 0 | 0 | 16 |
| [2015-03-03](2015-03-03/analysis.json) · Q4 FY2014 · FY2014 $8.06 | 9 | 9 | +16.7 | +15.4 to +21.8 | -0.2 | +6.2 | -16.3 | 0 | 4 | 5 |
| [2015-05-05](2015-05-05/analysis.json) · Q1 FY2015 · FY2014 $8.06 | 14 | 14 | +20.6 | +12.8 to +24.0 | -0.9 | +11.8 | -14.1 | 0 | 6 | 8 |
| [2015-08-11](2015-08-11/analysis.json) · Q2 FY2015 · FY2014 $8.06 | 13 | 13 | +38.1 | +22.8 to +42.8 | +8.1 | +25.1 | -10.3 | 11 | 13 | 0 |
| [2015-11-10](2015-11-10/analysis.json) · Q3 FY2015 · FY2014 $8.06 | 16 | 16 | +54.6 | +32.9 to +70.0 | +12.8 | +35.6 | -9.0 | 16 | 16 | 2 |
| [2016-03-01](2016-03-01/analysis.json) · Q4 FY2015 · FY2015 $9.77 | 10 | 10 | +38.0 | +35.3 to +51.4 | +6.2 | +29.5 | -11.9 | 10 | 10 | 2 |
| [2016-05-10](2016-05-10/analysis.json) · Q1 FY2016 · FY2015 $9.77 | 13 | 13 | +36.2 | +29.7 to +39.0 | +1.5 | +33.3 | -13.1 | 10 | 8 | 3 |
| [2016-08-09](2016-08-09/analysis.json) · Q2 FY2016 · FY2015 $9.77 | 13 | 13 | +44.5 | +37.8 to +52.1 | +8.9 | +36.6 | -14.9 | 13 | 13 | 0 |
| [2016-11-08](2016-11-08/analysis.json) · Q3 FY2016 · FY2015 $9.77 | 16 | 16 | +23.6 | +16.2 to +50.5 | +4.6 | +24.1 | -16.1 | 3 | 14 | 2 |
| [2017-02-28](2017-02-28/analysis.json) · Q4 FY2016 · FY2016 $9.76 | 10 | 10 | +22.1 | +13.6 to +31.3 | -3.5 | +21.9 | -16.1 | 0 | 4 | 6 |
| [2017-05-09](2017-05-09/analysis.json) · Q1 FY2017 · FY2016 $9.76 | 13 | 13 | +21.7 | +12.6 to +27.6 | -1.3 | +21.5 | -16.1 | 0 | 5 | 13 |
| [2017-08-08](2017-08-08/analysis.json) · Q2 FY2017 · FY2016 $9.76 | 13 | 13 | +12.5 | +9.8 to +18.7 | -9.3 | +13.3 | -16.1 | 0 | 0 | 13 |
| [2017-11-07](2017-11-07/analysis.json) · Q3 FY2017 · FY2016 $9.76 | 8 | 8 | +14.2 | +13.2 to +21.4 | -8.8 | +5.5 | -16.1 | 0 | 0 | 8 |

## 2018–2021 · How a 46% gain landed at BEAR

**The denominator initially stood still.** The FY2017 tax benefit of $29.1 billion exceeded half of net earnings, and the operating earnings measure also removed investment and derivative gains. Without a published EPS figure excluding just the tax benefit, the model skipped the year for valuation. It kept FY2016's $9.76 even as quarterly information advanced. The [February 27, 2018 model](2018-02-27/analysis.json) therefore carried that older EPS alongside a Q4 net margin above 55% and a negative underwriting margin.

All 52 starts in 2018 were RICH. All missed the hurdle and lagged SPY. On [December 28](2018-12-28/outcome.json), the $202.08 entry rose 13.0% over two years while SPY returned 54.8%. The 41.8-point lag was the largest in the series. The average close in year two was only 1.4% above entry. That comparison makes a stronger case for relative weakness than the anniversary price alone.

**The FY2018 result then made the stock look extraordinarily expensive.** The [accounting change](https://www.berkshirehathaway.com/news/may0518.pdf) put unrealized equity gains and losses into net earnings. On [March 15, 2019](2019-03-15/analysis.json), a $204.31 share cost 125.3× on the $1.63 annual figure. The floor was $21.20, BASE $28.73 and BULL $34.78. The stock [closed two years later](2019-03-15/outcome.json) at $254.61, up 24.6% but 19.9 points behind SPY. RICH held. The closest scenario was XBULL at $375.69, still more than $120 away. Every one of the 52 starts using $1.63 landed at XBULL. Only three beat SPY.

**The next annual release reversed the call.** Compare [February 21](2020-02-21/analysis.json) with [February 25, 2020](2020-02-25/analysis.json). The stock fell from $229.33 to $218.05 while eligible EPS rose from $1.63 to $33.22. P/E fell from 140.6× to 6.6× and the floor rose from $21.20 to $398.62. The [first exit](2020-02-21/outcome.json) at $314.80 was nearest XBULL. The [second](2020-02-25/outcome.json) at $319.24 was nearest BEAR. Both cleared the hurdle and beat SPY. A 46.4% gain counted as a BEAR landing because BASE was over $517.

The [May 15 purchase](2020-05-15/analysis.json) at $169.25 earned the largest excess of the series. Its [83.4% gain](2020-05-15/outcome.json) beat SPY by 39.1 points. Even this landed at BEAR. The latest quarter had a $49.7 billion net loss alongside a positive underwriting margin and higher insurance investment income. The annual $33.22 was still in force. Across all 53 starts on it the stock beat SPY, but the next 52 on $17.78 also beat SPY despite nineteen FAIR and 33 RICH readings. That continuity across a wholesale change of state weakens a simple interpretation of the CHEAP streak.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018–2021 | 209 | 209 | +26.4 | -15.8 to +101.3 | -5.7 | +13.6 | -26.6 | 71 | 100 | 140 |
| CHEAP | 53 | 53 | +39.4 | +24.7 to +101.3 | +22.7 | +42.9 | -25.6 | 42 | 53 | 53 |
| FAIR | 19 | 19 | +21.9 | +15.6 to +32.9 | +20.9 | +13.9 | -26.6 | 1 | 19 | 3 |
| RICH | 137 | 137 | +19.5 | -15.8 to +46.6 | -17.6 | +6.7 | -29.6 | 28 | 28 | 84 |
| 2018 · RICH · AVOID | 44 | 44 | +0.1 | -14.1 to +16.0 | -20.1 | +0.8 | -29.6 | 0 | 0 | 44 |
| 2018 · RICH · WATCHLIST | 8 | 8 | -4.5 | -15.8 to +16.3 | -20.8 | +8.1 | -29.6 | 0 | 0 | 8 |
| 2019 · RICH · AVOID | 52 | 52 | +30.5 | +9.6 to +46.6 | -18.4 | +13.2 | -29.6 | 20 | 0 | 32 |
| 2020 · RICH · AVOID | 8 | 8 | +38.9 | +33.0 to +40.8 | -2.0 | +22.9 | -29.4 | 8 | 3 | 0 |
| 2020 · CHEAP · BUY | 45 | 45 | +46.4 | +24.7 to +101.3 | +22.7 | +45.6 | -25.6 | 38 | 45 | 45 |
| 2021 · CHEAP · BUY | 8 | 8 | +32.1 | +26.4 to +36.2 | +22.2 | +29.8 | -26.6 | 4 | 8 | 8 |
| 2021 · FAIR · WATCHLIST | 9 | 9 | +23.5 | +16.4 to +32.9 | +17.5 | +16.6 | -26.6 | 1 | 9 | 3 |
| 2021 · FAIR · AVOID | 10 | 10 | +21.6 | +15.6 to +28.6 | +21.4 | +10.8 | -26.6 | 0 | 10 | 0 |
| 2021 · RICH · AVOID | 25 | 25 | +21.5 | +10.8 to +28.7 | +17.1 | +10.2 | -26.6 | 0 | 25 | 0 |

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2018-01-05](2018-01-05/analysis.json) · Q3 FY2017 · FY2016 $9.76 | 8 | 8 | +9.6 | +4.5 to +16.0 | -13.7 | +2.0 | -16.1 | 0 | 0 | 8 |
| [2018-02-27](2018-02-27/analysis.json) · Q4 FY2017 · FY2016 $9.76 | 10 | 10 | -7.3 | -15.8 to -0.9 | -11.9 | +5.8 | -29.6 | 0 | 0 | 10 |
| [2018-05-08](2018-05-08/analysis.json) · Q1 FY2018 · FY2016 $9.76 | 13 | 13 | -4.4 | -10.5 to +2.8 | -21.7 | +6.5 | -29.6 | 0 | 0 | 13 |
| [2018-08-07](2018-08-07/analysis.json) · Q2 FY2018 · FY2016 $9.76 | 13 | 13 | +0.4 | -3.4 to +5.0 | -21.0 | -2.5 | -29.6 | 0 | 0 | 13 |
| [2018-11-06](2018-11-06/analysis.json) · Q3 FY2018 · FY2016 $9.76 | 16 | 16 | +13.6 | -4.4 to +21.3 | -32.0 | +0.8 | -29.6 | 0 | 0 | 16 |
| [2019-02-26](2019-02-26/analysis.json) · Q4 FY2018 · FY2018 $1.63 | 10 | 10 | +27.4 | +19.1 to +29.6 | -18.4 | +2.5 | -29.6 | 0 | 0 | 10 |
| [2019-05-07](2019-05-07/analysis.json) · Q1 FY2019 · FY2018 $1.63 | 13 | 13 | +37.2 | +29.7 to +46.6 | -12.7 | +12.2 | -29.6 | 10 | 0 | 3 |
| [2019-08-06](2019-08-06/analysis.json) · Q2 FY2019 · FY2018 $1.63 | 13 | 13 | +35.4 | +31.0 to +44.9 | -18.0 | +23.1 | -29.6 | 10 | 0 | 3 |
| [2019-11-05](2019-11-05/analysis.json) · Q3 FY2019 · FY2018 $1.63 | 16 | 16 | +32.1 | +26.4 to +40.8 | -18.0 | +20.9 | -29.6 | 8 | 3 | 8 |
| [2020-02-25](2020-02-25/analysis.json) · Q4 FY2019 · FY2019 $33.22 | 10 | 10 | +80.0 | +46.4 to +101.3 | +13.4 | +57.0 | -13.0 | 10 | 10 | 10 |
| [2020-05-05](2020-05-05/analysis.json) · Q1 FY2020 · FY2019 $33.22 | 14 | 14 | +55.1 | +39.4 to +83.4 | +27.2 | +65.3 | -25.5 | 14 | 14 | 14 |
| [2020-08-11](2020-08-11/analysis.json) · Q2 FY2020 · FY2019 $33.22 | 13 | 13 | +31.1 | +24.7 to +48.4 | +15.6 | +41.8 | -25.6 | 6 | 13 | 13 |
| [2020-11-10](2020-11-10/analysis.json) · Q3 FY2020 · FY2019 $33.22 | 16 | 16 | +34.8 | +26.4 to +37.1 | +23.3 | +30.9 | -26.6 | 12 | 16 | 16 |
| [2021-03-02](2021-03-02/analysis.json) · Q4 FY2020 · FY2020 $17.78 | 9 | 9 | +17.5 | +16.4 to +23.5 | +15.7 | +16.4 | -26.6 | 0 | 9 | 3 |
| [2021-05-04](2021-05-04/analysis.json) · Q1 FY2021 · FY2020 $17.78 | 14 | 14 | +20.9 | +10.8 to +25.7 | +15.1 | +8.6 | -26.6 | 0 | 14 | 0 |
| [2021-08-10](2021-08-10/analysis.json) · Q2 FY2021 · FY2020 $17.78 | 13 | 13 | +23.6 | +15.6 to +32.9 | +23.7 | +13.8 | -26.6 | 1 | 13 | 0 |
| [2021-11-09](2021-11-09/analysis.json) · Q3 FY2021 · FY2020 $17.78 | 8 | 8 | +22.1 | +19.3 to +28.7 | +23.4 | +15.0 | -26.6 | 0 | 8 | 0 |

## 2022–2026 · Two years on FY2021 earnings

**A loss extended the use of a strong year.** On [March 1, 2022](2022-03-01/analysis.json) Berkshire at $316.84 cost about eight times FY2021 EPS of $39.64. The floor was $475.68 and BASE was $707.40. The [two-year exit](2022-03-01/outcome.json) at $407.11 gained 28.5%, enough to beat SPY but short of the hurdle. It landed at BASE while still more than $300 below that projection. The model's nearest price need not be a close estimate.

FY2022 recorded an annual loss. On [February 28, 2023](2023-02-28/analysis.json), the model still carried $39.64 even though the latest quarter showed a 64.1% increase in insurance investment income and a sharp contraction in consolidated net margin. The [two-year result](2023-02-28/outcome.json) was +68.4%, with M12–24 of +44.3%. Retaining a prior profitable year helped preserve continuity of the multiple, but it also meant that the share price and trailing earnings could reflect substantially different portfolio values.

The [May 9, 2023 report](2023-05-09/report.txt) reflects a more subtle update. Under ASU 2018-12 the Q1 filing revised FY2021 Class B earnings from $39.64 to $39.70 and the FY2022 loss from $10.36 to $10.33. FY2022 remained ineligible. The six-cent increase in the earlier year applied for 42 starts. It affected valuation even though the year printed beside the anchor stayed the same.

All 104 starts on FY2021 earnings from March 1, 2022 through February 23, 2024 were CHEAP and BUY and landed at BASE. Of these, 40 both cleared the hurdle and beat SPY. Another 46 cleared only the hurdle and four beat only SPY. Ninety calls held, but the median excess was −0.8 points. The median M12–24 was +37.6%, a strong absolute result across the second year.

**The new record profit failed to restore relative performance.** On [February 27, 2024](2024-02-27/analysis.json), the $44.27 anchor put Berkshire at 9.2×. Premiums were up 7.1% and insurance investment income up 38%. The $408.91 share [gained 23.5%](2024-02-27/outcome.json) while SPY gained 38.2%. Across the 42 completed starts using $44.27, none cleared the hurdle and only three beat the index. All had positive M12–24. The 37 CHEAP entries in that group had just one win against SPY, on [December 13](2024-12-13/outcome.json), the final mature date. Treating every positive absolute return as a successful relative call would obscure this deterioration.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022–2026 | 258 | 154 | +36.5 | +6.1 to +78.2 | -3.5 | +32.2 | -14.9 | 86 | 55 | 95 |
| CHEAP | 146 | 141 | +39.6 | +8.8 to +78.2 | -5.6 | +34.4 | -14.9 | 86 | 45 | 91 |
| FAIR | 53 | 5 | +20.2 | +6.1 to +26.1 | -3.1 | +5.2 | -14.9 | 0 | 2 | 4 |
| RICH | 59 | 8 | +23.6 | +12.2 to +30.7 | +10.5 | +8.3 | -26.6 | 0 | 8 | 0 |
| 2022 · RICH · AVOID | 8 | 8 | +23.6 | +12.2 to +30.7 | +10.5 | +8.3 | -26.6 | 0 | 8 | 0 |
| 2022 · CHEAP · BUY | 44 | 44 | +48.5 | +14.3 to +72.4 | +0.1 | +33.5 | -13.9 | 33 | 22 | 37 |
| 2023 · CHEAP · BUY | 52 | 52 | +44.3 | +28.0 to +78.2 | -4.7 | +39.5 | -10.9 | 50 | 22 | 50 |
| 2024 · CHEAP · BUY | 36 | 36 | +19.2 | +9.4 to +37.1 | -19.2 | +20.0 | -14.9 | 3 | 0 | 3 |
| 2024 · FAIR · ACCUMULATE | 5 | 5 | +20.2 | +6.1 to +26.1 | -3.1 | +5.2 | -14.9 | 0 | 2 | 4 |
| 2024 · CHEAP · ACCUMULATE | 11 | 9 | +12.0 | +8.8 to +22.5 | -24.7 | +7.9 | -14.9 | 0 | 1 | 1 |
| 2025 · CHEAP · ACCUMULATE | 2 | 0 | — | — | — | — | — | — | — | — |
| 2025 · CHEAP · BUY | 1 | 0 | — | — | — | — | — | — | — | — |
| 2025 · FAIR · ACCUMULATE | 5 | 0 | — | — | — | — | — | — | — | — |
| 2025 · FAIR · WATCHLIST | 31 | 0 | — | — | — | — | — | — | — | — |
| 2025 · RICH · WATCHLIST | 10 | 0 | — | — | — | — | — | — | — | — |
| 2025 · FAIR · AVOID | 3 | 0 | — | — | — | — | — | — | — | — |
| 2026 · FAIR · WATCHLIST | 3 | 0 | — | — | — | — | — | — | — | — |
| 2026 · FAIR · AVOID | 6 | 0 | — | — | — | — | — | — | — | — |
| 2026 · RICH · AVOID | 41 | 0 | — | — | — | — | — | — | — | — |

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2022-01-07](2022-01-07/analysis.json) · Q3 FY2021 · FY2020 $17.78 | 8 | 8 | +23.6 | +12.2 to +30.7 | +10.5 | +8.3 | -26.6 | 0 | 8 | 0 |
| [2022-03-01](2022-03-01/analysis.json) · Q4 FY2021 · FY2021 $39.64 | 9 | 9 | +19.4 | +14.3 to +28.5 | -0.9 | +4.6 | -25.2 | 0 | 4 | 4 |
| [2022-05-03](2022-05-03/analysis.json) · Q1 FY2022 · FY2021 $39.64 | 14 | 14 | +43.7 | +25.7 to +56.0 | -0.1 | +29.8 | -13.9 | 12 | 6 | 12 |
| [2022-08-09](2022-08-09/analysis.json) · Q2 FY2022 · FY2021 $39.64 | 13 | 13 | +64.3 | +47.4 to +72.4 | +11.4 | +42.8 | -10.5 | 13 | 12 | 13 |
| [2022-11-08](2022-11-08/analysis.json) · Q3 FY2022 · FY2021 $39.64 | 16 | 16 | +51.2 | +39.8 to +63.9 | -1.6 | +39.0 | -10.5 | 16 | 5 | 16 |
| [2023-02-28](2023-02-28/analysis.json) · Q4 FY2022 · FY2021 $39.64 | 10 | 10 | +64.7 | +56.3 to +78.2 | +27.8 | +44.3 | -10.5 | 10 | 10 | 10 |
| [2023-05-09](2023-05-09/analysis.json) · Q1 FY2023 · FY2021 $39.70 | 13 | 13 | +44.9 | +31.2 to +58.1 | +3.7 | +39.7 | -10.5 | 12 | 7 | 12 |
| [2023-08-08](2023-08-08/analysis.json) · Q2 FY2023 · FY2021 $39.70 | 13 | 13 | +37.1 | +28.0 to +47.1 | -15.7 | +36.3 | -14.9 | 12 | 0 | 12 |
| [2023-11-07](2023-11-07/analysis.json) · Q3 FY2023 · FY2021 $39.70 | 16 | 16 | +38.5 | +18.4 to +44.2 | -11.8 | +35.7 | -14.9 | 11 | 0 | 11 |
| [2024-02-27](2024-02-27/analysis.json) · Q4 FY2023 · FY2023 $44.27 | 10 | 10 | +17.6 | +11.4 to +23.8 | -15.0 | +21.8 | -14.9 | 0 | 0 | 0 |
| [2024-05-07](2024-05-07/analysis.json) · Q1 FY2024 · FY2023 $44.27 | 13 | 13 | +18.0 | +13.0 to +23.5 | -23.5 | +18.0 | -14.9 | 0 | 0 | 0 |
| [2024-08-06](2024-08-06/analysis.json) · Q2 FY2024 · FY2023 $44.27 | 13 | 13 | +12.0 | +6.1 to +24.3 | -25.7 | +8.4 | -14.9 | 0 | 0 | 0 |
| [2024-11-05](2024-11-05/analysis.json) · Q3 FY2024 · FY2023 $44.27 | 16 | 6 | +23.1 | +19.6 to +28.6 | +0.1 | +6.7 | -14.9 | 0 | 3 | 5 |
| [2025-02-25](2025-02-25/analysis.json) · Q4 FY2024 · FY2024 $41.27 | 10 | 0 | — | — | — | — | — | — | — | — |
| [2025-05-06](2025-05-06/analysis.json) · Q1 FY2025 · FY2024 $41.27 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2025-08-05](2025-08-05/analysis.json) · Q2 FY2025 · FY2024 $41.27 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2025-11-04](2025-11-04/analysis.json) · Q3 FY2025 · FY2024 $41.27 | 17 | 0 | — | — | — | — | — | — | — | — |
| [2026-03-03](2026-03-03/analysis.json) · Q4 FY2025 · FY2025 $31.04 | 9 | 0 | — | — | — | — | — | — | — | — |
| [2026-05-05](2026-05-05/analysis.json) · Q1 FY2026 · FY2025 $31.04 | 14 | 0 | — | — | — | — | — | — | — | — |
| [2026-08-11](2026-08-11/analysis.json) · Q2 FY2026 · FY2025 $31.04 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2026-11-10](2026-11-10/analysis.json) · Q3 FY2026 · FY2025 $31.04 | 5 | 0 | — | — | — | — | — | — | — | — |

## What changes on operating earnings?

The [independent valuation checks](../../../retro/financial_checks.md) treat operating earnings as a separate exercise. On [May 9, 2023](2023-05-09/analysis.json), the staged model used $39.70, a $476.43 floor and an XBULL above $51,900. Using issuer operating earnings across the entire history gives $13.98 per equivalent B share, a $251.56 floor and a $599.58 XBULL. The price state stays CHEAP while the tier eases from BUY to ACCUMULATE. Changing only the years from FY2018 gives the same $13.98 and $251.56 but a $498.65 XBULL and a FAIR and WATCHLIST call. The earlier years still set part of the distribution.

Across all 989 starts the two exercises change 445 and 269 price states respectively. Even a stable price state can conceal large changes in the estimates an investor would rely on. These replays inspect accounting dependence only. No alternative was selected by comparing realized returns.

## Which starts can be scored?

The market series ends on December 16, 2026. Each horizon includes every start for which that much time has elapsed. Changes down the table reflect both horizon and sample composition.

| Horizon | First start | Last start | N | TR % | vs SPY pp | Clear | Beat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 6m | 2008-01-04 | 2026-06-12 | 963 | +7.0 | -0.4 | 475 | 455 |
| 1y | 2008-01-04 | 2025-12-12 | 937 | +12.8 | -0.8 | 429 | 432 |
| 2y | 2008-01-04 | 2024-12-13 | 885 | +24.2 | -1.5 | 348 | 392 |
| 3y | 2008-01-04 | 2023-12-15 | 833 | +43.4 | -2.5 | 279 | 345 |

The 104 starts after December 13, 2024 have no two-year result. Each appears once below at its longest elapsed horizon. The first and last dates bound each group, which can include gaps. A partial high, low or average in an outcome file counts toward none of the two-year tests.

| Longest horizon · state | First start | Last start | N | TR % | vs SPY pp | Clear | Beat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1y · CHEAP | 2024-12-20 | 2025-01-24 | 5 | +9.2 | -8.1 | 0 | 0 |
| 1y · FAIR | 2025-01-17 | 2025-12-12 | 37 | +2.5 | -17.1 | 3 | 7 |
| 1y · RICH | 2025-08-22 | 2025-10-24 | 10 | +2.4 | -15.2 | 0 | 0 |
| 6m · FAIR | 2025-12-19 | 2026-02-27 | 11 | +0.1 | -9.1 | 0 | 0 |
| 6m · RICH | 2026-03-03 | 2026-06-12 | 15 | +14.6 | +8.5 | 11 | 9 |
| None · RICH | 2026-06-18 | 2026-12-11 | 26 | — | — | — | — |

The five later CHEAP starts with one year of results gained a median 9.2% but all lagged SPY. The [March 3, 2026](2026-03-03/analysis.json) update to FY2025 earnings of $31.04 led into a run of RICH calls, fifteen with a six-month result and another 26 without one. A positive six-month median cannot settle the two-year warning.

## How much independent history is there?

Start with the first observation of the indicated year, take the next observation strictly after its two-year closing date and repeat. These are two illustrations of sensitivity to the starting week. Each row avoids overlapping two-year windows internally. The rows overlap each other. Neither is a backtested portfolio.

| First year | Entry dates | N | TR % | vs SPY pp | M12–24 % | Held |
| --- | --- | --- | --- | --- | --- | --- |
| 2008 | 2008-01-04, 2010-01-08, 2012-01-13, 2014-01-17, 2016-01-22, 2018-01-26, 2020-01-31, 2022-02-04, 2024-02-09 | 9 | +24.1 | -0.7 | +21.1 | 2 |
| 2009 | 2009-01-02, 2011-01-07, 2013-01-11, 2015-01-16, 2017-01-20, 2019-01-25, 2021-01-29, 2023-02-03 | 8 | +24.1 | +0.1 | +22.5 | 5 |

The two schedules give the same median two-year gain to one decimal place and similarly small excess returns, yet one records two successful calls in nine and the other five in eight. That sensitivity and the long runs on a single annual anchor make a high-precision success rate misleading.

An independent study could separate insurers with large public equity portfolios from those with predominantly fixed-income assets. The useful comparison would record the size of investment marks relative to operating earnings and measure the movement of scenario prices around annual releases, including firms whose calls do not change. The two adjacent February 2020 entries show why looking only at classifications or nearest landings would miss much of the effect. The choice of earnings basis needs to precede any examination of subsequent prices.

### Reproduction

Run `python3 retro/tools/financial_findings.py BRK.B` from the repository root to print all tables in order. Add `--check` to compare them with this file. The [script](../../../retro/tools/financial_findings.py) reads saved analyses, model literals and outcome files. The [weekly series](SERIES.md) links individual observations. The dated examples and proposed tests are hindsight. Keep them out of the facts, builders, engines and rules of every ticker.
