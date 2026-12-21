# Electronic Arts (EA) retrospective findings, 2008–2026

> **Note (Claude review, 2026-12-21).** The tables below were recomputed after that review changed metrics on some dates ([summary](../../../retro/six_ticker_review.md)). The prose was written for the earlier series and may quote figures that no longer match the tables.

**Hindsight only.** The model called Electronic Arts expensive for two years of its recovery, then cheap for the next two. Every one of 104 consecutive RICH starts from [May 9, 2012](2012-05-09/analysis.json) beat SPY and cleared the 15% annual hurdle over two years. So did all 105 CHEAP starts immediately following them. Between [May 2](2014-05-02/report.txt) and [May 8, 2014](2014-05-08/report.txt), the annual earnings per share (EPS) used for valuation jumped from $0.24 to $2.37 and the BASE projection from $15.41 to $278.19. The share price went from $28.50 to $34.28. Two years later the respective closes were $1.05 apart at [$62.89](2014-05-02/outcome.json) and [$63.94](2014-05-08/outcome.json).

That one CHEAP stretch supplied 105 of the 130 CHEAP starts that beat SPY. Adjacent weeks share almost the entire two-year path. Across all six CHEAP stretches, the median two-year lead was 32.6 percentage points when counting every week and just 1.6 points when counting each opening week once. The weekly results give a much more favorable impression of the model's ability to spot a recovery than the handful of distinct calls can support.

## Did multiple history or operating momentum do more work?

[The two-year tests](DIAGNOSTICS.md) separate a long recovery from repeatable timing. The original calls passed on 595 of 866 starts, ahead of the 487 passes for a constant RICH label. Across the 42 openings of original price-state runs the counts were 23 and 24. A favorable result that persists for many weeks helps the first comparison much more than the second.

Ratio B ranked subsequent total return in a similar direction across all weeks (Spearman −0.304) and run openings (−0.318). The conservative return forecast changed sign, from +0.260 to −0.272. The operating score had almost no relationship across all weeks (+0.041). The recovery in the share price and the timing of the change in usable earnings make it risky to treat a forecast return as a calibrated estimate.

Using five years of P/E data changed 355 completed calls. It gained 27 passes and lost 241. The two middle periods, 2010–13 and 2014–17, account for 166 of the 214 net losses. The same test changed no states at all in 2018–21. At first entries the original history retained an advantage, passing 23 times against 14 for the shorter window.

## What the weeks measure

The [series](SERIES.md) follows the Nasdaq shares from January 4, 2008 to the last public close on August 4, 2026. The trading symbol changed from ERTS to EA on December 20, 2011. The archived inputs were frozen in `7c1e14399` before scoring. The [filing ledger](../../../retro/generators/ea/README.md) dates SEC submissions accepted at or after 4 p.m. Eastern to the next trading session. Throughout the study EA's fiscal year ended on the Saturday nearest March 31. Fiscal labels below refer to the company's reporting year and calendar groups to the entry date.

**All** counts weekly starts. **2y** counts completed two-year paths. Unless a different horizon is specified, all performance figures use only those paths. **TR** includes ex-date cash dividends without reinvestment. **vs SPY** subtracts SPY's own total return in percentage points. **M12–24** is the price return from entry to the average daily close after month 12 through month 24, excluding dividends. **DD** is the steepest drop from a running closing high, beginning at entry. These columns report medians, averaging the middle two observations for an even count. The range gives both TR extremes. Dashes indicate missing observations or a singleton range.

**Clear** counts returns meeting the compounded 15% annual hurdle, recorded as +32.2% over two years. **Beat** requires strictly positive excess. **Held** applies the house tests to the separately rounded fields. CHEAP needs either win. RICH needs a miss on the hurdle and strictly negative excess. FAIR requires excess within ±15 points inclusive.

| Start | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 105 | -8.5 | -69.5 to +42.0 | -51.4 | -16.2 | -38.9 | 3 | 12 | 73 |
| 2010–2013 | 209 | 209 | +33.9 | -30.5 to +247.2 | -11.7 | +27.5 | -35.2 | 106 | 101 | 107 |
| 2014–2017 | 208 | 208 | +63.5 | -24.3 to +190.9 | +37.3 | +49.0 | -27.7 | 144 | 141 | 163 |
| 2018–2021 | 209 | 209 | +5.4 | -31.0 to +84.4 | -13.2 | -0.7 | -25.1 | 53 | 35 | 156 |
| 2022–2026 | 240 | 135 | +22.7 | -7.3 to +69.1 | -14.1 | +15.5 | -30.6 | 53 | 39 | 82 |
| All | 971 | 866 | +18.6 | -69.5 to +247.2 | -12.1 | +18.0 | -27.7 | 359 | 328 | 581 |
| CHEAP | 148 | 148 | +68.8 | -46.4 to +145.4 | +38.8 | +44.7 | -27.7 | 131 | 132 | 132 |
| FAIR | 62 | 55 | +28.0 | -29.5 to +96.8 | -18.8 | +40.6 | -30.6 | 26 | 21 | 7 |
| RICH | 761 | 663 | +10.5 | -69.5 to +247.2 | -16.6 | +6.3 | -30.6 | 202 | 175 | 442 |

### Why a successful call can still lag

| State | 2y | Both | Hurdle only | SPY only | Neither | TR < 0 | M12–24 < 0 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 148 | 131 | 0 | 1 | 16 | 14 | 13 |
| FAIR | 55 | 21 | 5 | 0 | 29 | 9 | 2 |
| RICH | 663 | 156 | 46 | 19 | 442 | 240 | 277 |
| All | 866 | 308 | 51 | 20 | 487 | 263 | 292 |

All 20 CHEAP calls that succeeded on the hurdle alone arose during one year of tax-inflated guidance. Nineteen lagged SPY. On [June 7, 2019](2019-06-07/outcome.json) EA earned 50.8% against 50.7% for SPY, but the excess calculated before rounding came to 0.0 points at the precision used for scoring. The tie counts as neither a win nor a lag.

In the other direction, 131 RICH starts beat both tests, including 104 from the single stretch above. Just two of 115 completed FAIR starts had negative M12–24 returns, yet 68 failed the proximity test. [April 19, 2024](2024-04-19/outcome.json) held at the precise upper boundary of +15.0 points.

The [price state](../../../scripts/quality_classify.py) considers the downside to BEAR relative to the upside to BULL, distance from the earnings power floor, the gap between model and market scores, and the conservative return. The legacy tier, such as BUY or AVOID, uses only that downside-to-upside ratio. It has no separate success test here. Within each period, the first table groups the same weeks by state and then by year, state and tier. The second follows each uninterrupted combination of reported quarter and displayed EPS, restarting at the period boundary. Links open the first analysis in each group. EPS midpoints can carry a third decimal in the model.

### How wide was the range of outcomes?

The [engine](../../../retro/templates/ea_engine.py.tmpl) compounds an earnings estimate for two years. A positive midpoint for full-year GAAP EPS guidance supplies the anchor for 690 weeks. Otherwise the most recent usable annual profit stands. The sales growth input comes from next-quarter guidance on 839 dates, full-year guidance on 91 and reported growth on 41.

BEAR takes the worst qualifying annual EPS growth rate, capped at zero. BASE adds expected sales growth, the guided operating margin contribution when available and historical net share shrinkage. BULL uses long-run earnings growth with BASE as its minimum. XBULL uses the best two-year growth rate with BULL as its minimum. The respective exit multiples are the 10th, 50th, 75th and 90th percentiles of EA's eligible daily P/Es over up to ten years.

Each landing is the closest projected price to the actual two-year close, even outside the range. **EPP** multiplies the earnings anchor by the median calendar-year P/E low rounded down to a whole turn. **Fell through** counts a subsequent close strictly below that fixed estimate among entries at or above it.

| Start | 2y | BEAR | BASE | BULL | XBULL | Below all | Above all | Below EPP at entry | Fell through |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 44 | 26 | 35 | 0 | 0 | 0 | 0 | 42/105 |
| 2010–2013 | 209 | 0 | 60 | 92 | 57 | 0 | 35 | 0 | 86/209 |
| 2014–2017 | 208 | 52 | 105 | 34 | 17 | 0 | 17 | 87 | 4/121 |
| 2018–2021 | 209 | 0 | 34 | 113 | 62 | 0 | 48 | 0 | 0/209 |
| 2022–2026 | 135 | 0 | 25 | 101 | 9 | 0 | 1 | 0 | 0/135 |
| All | 866 | 96 | 250 | 375 | 145 | 0 | 101 | 87 | 132/779 |

No endpoint fell below all four projections. On [July 18, 2008](2008-07-18/analysis.json) the model put BEAR at $0.96 against a $48.46 share price. The [worst two-year loss](2008-07-18/outcome.json) in the series, 69.5%, still left a $14.79 stock.

Of the 132 floor breaches, 128 came from starts through 2012. The 139 starts already below the floor were all CHEAP and all had positive two-year returns. They fell into just two intervals, 87 weeks in 2014–15 and 52 in 2019–20. In 104 of those 139 cases the closest scenario was BEAR.

## 2008–2009 · The same $17.01 price eleven months apart

The first 40 weeks were RICH and all 40 calls held. [January 4, 2008](2008-01-04/report.txt) combined a $54.51 share price with a quarterly loss of $0.62, revenue down 18.4% and a full-year loss forecast. Dividing by the last usable profit, FY2007's $0.24, gave 227.1×. The [path](2008-01-04/outcome.json) reached $14.86 in February 2009, a 72.8% drawdown from the intervening high. The seven 2008 starts carrying the BUY tier alongside RICH each lost at least 60.8%.

The first CHEAP entry came on [October 10](2008-10-10/report.txt) at $27.99. Reported net revenue had more than doubled, the score was 3.50 out of four and the annual GAAP outlook still implied $0.345 a share. Three weeks later the [revised EPS range](2008-10-31/report.txt) straddled zero with a negative midpoint. The model reverted to $0.24. Across both earnings figures, 14 of the 15 CHEAP entries in this period lost money and all 15 lagged SPY.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 105 | -8.5 | -69.5 to +42.0 | -51.4 | -16.2 | -38.9 | 3 | 12 | 73 |
| CHEAP | 15 | 15 | -10.7 | -46.4 to +4.0 | -66.2 | -6.5 | -38.9 | 0 | 0 | 0 |
| FAIR | 5 | 5 | +17.6 | +4.4 to +22.7 | -67.4 | +1.6 | -38.9 | 0 | 0 | 0 |
| RICH | 85 | 85 | -6.4 | -69.5 to +42.0 | -49.4 | -25.1 | -38.9 | 3 | 12 | 73 |
| 2008 · RICH · AVOID | 24 | 24 | -65.7 | -69.5 to -58.5 | -53.8 | -61.5 | -70.7 | 0 | 0 | 24 |
| 2008 · RICH · ACCUMULATE | 8 | 8 | -64.7 | -67.0 to -61.2 | -51.4 | -63.1 | -72.8 | 0 | 0 | 8 |
| 2008 · RICH · BUY | 7 | 7 | -62.0 | -64.9 to -60.8 | -54.0 | -59.7 | -72.8 | 0 | 0 | 7 |
| 2008 · RICH · WATCHLIST | 3 | 3 | -30.6 | -49.7 to -30.5 | -57.7 | -28.2 | -39.2 | 0 | 0 | 3 |
| 2008 · CHEAP · ACCUMULATE | 7 | 7 | -22.6 | -37.0 to -8.5 | -68.9 | -16.1 | -38.9 | 0 | 0 | 0 |
| 2008 · CHEAP · WATCHLIST | 1 | 1 | -46.4 | — | -77.5 | -42.6 | -53.9 | 0 | 0 | 0 |
| 2008 · CHEAP · BUY | 2 | 2 | -1.5 | -7.0 to +4.0 | -48.5 | +3.8 | -38.9 | 0 | 0 | 0 |
| 2009 · CHEAP · ACCUMULATE | 4 | 4 | -9.4 | -10.7 to -6.1 | -61.9 | -4.8 | -38.9 | 0 | 0 | 0 |
| 2009 · CHEAP · BUY | 1 | 1 | -2.8 | — | -62.4 | +7.3 | -38.9 | 0 | 0 | 0 |
| 2009 · RICH · AVOID | 43 | 43 | +11.8 | -6.4 to +42.0 | -28.1 | -9.7 | -32.7 | 3 | 12 | 31 |
| 2009 · FAIR · WATCHLIST | 4 | 4 | +17.6 | +7.6 to +22.7 | -64.6 | +1.9 | -38.9 | 0 | 0 | 0 |
| 2009 · FAIR · AVOID | 1 | 1 | +4.4 | — | -73.4 | -5.7 | -38.9 | 0 | 0 | 0 |

**A warning could leave the arithmetic intact.** On [December 12, 2008](2008-12-12/report.txt) management's expected miss was public. Without a replacement range the model still used $4.90–5.15 billion of annual sales, implying growth of 37.1%. At $17.01 the model said CHEAP and BUY. BASE was $31.06. The [two-year return](2008-12-12/outcome.json) was −7.0%, trailing by 51.9 points.

On [November 27, 2009](2009-11-27/report.txt) the price, $0.24 earnings, 70.9× multiple and $11.28 floor were identical. The new fiscal year's revenue guide implied a 10.9% decline. The operating score had fallen from 2.80 to 1.75 and BASE was $12.67. This RICH and AVOID entry [earned 22.5%](2009-11-27/outcome.json), beating SPY by 12.0 points. Both calls failed. Different business comparisons and exit dates mattered even with entry price and earnings held fixed.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2008-01-04](2008-01-04/analysis.json) · Q2 FY2008 · FY2007 $0.24 | 4 | 4 | -65.5 | -66.7 to -64.4 | -50.6 | -62.8 | -72.8 | 0 | 0 | 4 |
| [2008-02-01](2008-02-01/analysis.json) · Q3 FY2008 · FY2007 $0.24 | 15 | 15 | -63.0 | -67.0 to -60.8 | -52.0 | -61.4 | -72.8 | 0 | 0 | 15 |
| [2008-05-15](2008-05-15/analysis.json) · Q4 FY2008 · FY2009 $0.39 | 11 | 11 | -66.3 | -69.5 to -65.3 | -51.4 | -60.7 | -70.4 | 0 | 0 | 11 |
| [2008-07-31](2008-07-31/analysis.json) · Q1 FY2009 · FY2009 $0.34 | 13 | 13 | -63.1 | -68.1 to -36.9 | -56.8 | -60.1 | -68.1 | 0 | 0 | 10 |
| [2008-10-31](2008-10-31/analysis.json) · Q2 FY2009 · FY2007 $0.24 | 14 | 14 | -10.2 | -30.6 to +4.0 | -60.8 | -5.8 | -38.9 | 0 | 0 | 2 |
| [2009-02-05](2009-02-05/analysis.json) · Q3 FY2009 · FY2007 $0.24 | 13 | 13 | +4.4 | -4.7 to +22.7 | -61.8 | -9.7 | -38.9 | 0 | 0 | 8 |
| [2009-05-07](2009-05-07/analysis.json) · Q4 FY2009 · FY2007 $0.24 | 13 | 13 | +7.9 | +3.6 to +19.5 | -38.5 | -15.0 | -34.8 | 0 | 0 | 13 |
| [2009-08-06](2009-08-06/analysis.json) · Q1 FY2010 · FY2007 $0.24 | 14 | 14 | +16.1 | -6.4 to +32.6 | -1.9 | +0.5 | -31.5 | 1 | 6 | 8 |
| [2009-11-11](2009-11-11/analysis.json) · Q2 FY2010 · FY2007 $0.24 | 8 | 8 | +24.8 | +15.2 to +42.0 | +10.9 | +19.6 | -29.7 | 2 | 6 | 2 |

## 2010–2013 · Four loss years followed by three small profits

**2010 looked better before the exit.** The median return to the average price in year two was +12.8%. Median total return at the endpoint was −14.9%, and all 52 starts lagged SPY. On [August 5](2010-08-05/report.txt), quarterly growth of 26.6% and a 3.35 score coexisted with guidance of $600–650 million against $788 million a year earlier. The midpoint implied a 20.7% contraction. BASE fell to $9.31 against a $17.23 close. The [two-year result](2010-08-05/outcome.json) was −30.5% despite a positive 4.5% M12–24.

**A positive guide created a still smaller denominator in 2011.** After four fiscal losses, projected FY2012 EPS moved from $0.14 on [July 8](2011-07-08/analysis.json) to $0.11 with the [PopCap update](2011-07-15/report.txt). The [July 28 release snapshot](2011-07-28/report.txt) used the midpoint of a $0.10 loss to a $0.21 profit. At $22.56 divided by $0.055, P/E reached 410.2×. BULL was just $5.88. The [actual close](2011-07-28/outcome.json) was $25.82, a gain of 14.5% after a 56.5% drawdown. RICH held because the gain fell short of the hurdle and trailed SPY by 20.0 points.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2010–2013 | 209 | 209 | +33.9 | -30.5 to +247.2 | -11.7 | +27.5 | -35.2 | 106 | 101 | 107 |
| CHEAP | 14 | 14 | +70.3 | +35.6 to +88.5 | +31.9 | +41.0 | -36.5 | 14 | 14 | 14 |
| FAIR | 10 | 10 | -20.6 | -29.5 to +9.3 | -48.5 | +26.0 | -52.6 | 0 | 0 | 0 |
| RICH | 185 | 185 | +29.6 | -30.5 to +247.2 | -14.4 | +24.1 | -30.9 | 92 | 87 | 93 |
| 2010 · RICH · AVOID | 42 | 42 | -14.0 | -30.5 to +11.5 | -38.0 | +6.9 | -56.5 | 0 | 0 | 42 |
| 2010 · FAIR · AVOID | 6 | 6 | -21.9 | -29.5 to +9.3 | -46.5 | +21.2 | -50.2 | 0 | 0 | 0 |
| 2010 · FAIR · WATCHLIST | 4 | 4 | -19.7 | -22.0 to -15.9 | -51.7 | +27.4 | -52.8 | 0 | 0 | 0 |
| 2011 · RICH · AVOID | 52 | 52 | +0.3 | -16.3 to +37.6 | -32.2 | -20.5 | -56.5 | 3 | 0 | 49 |
| 2012 · RICH · AVOID | 38 | 38 | +185.1 | +14.5 to +247.2 | +139.4 | +120.3 | -25.1 | 36 | 34 | 2 |
| 2012 · CHEAP · ACCUMULATE | 11 | 11 | +69.5 | +35.6 to +76.5 | +28.7 | +36.9 | -37.3 | 11 | 11 | 11 |
| 2012 · CHEAP · BUY | 3 | 3 | +84.7 | +84.1 to +88.5 | +46.4 | +66.5 | -31.0 | 3 | 3 | 3 |
| 2013 · RICH · AVOID | 53 | 53 | +196.3 | +134.3 to +238.9 | +167.9 | +121.0 | -25.1 | 53 | 53 | 0 |

The 14 CHEAP starts from [February 3, 2012](2012-02-03/analysis.json) all achieved both goals. The model then abandoned that view at a lower price. Between [May 4](2012-05-04/report.txt) and [May 9](2012-05-09/report.txt), the close fell from $15.12 to $14.12. Forward sales growth changed from +33.0% to −4.9%, the median multiple from 64.7× to 33.3× and BASE from $28.47 to $6.99. The new year carried a loss forecast. FY2012 had earned $76 million, but a $58 million acquisition-related tax allowance release disqualified it. That brought back FY2007.

The same fallback persisted through much of 2013. FY2013's $98 million profit came with a $64 million acquisition contingency credit and a $39 million investment gain. The [May 9 outlook](2013-05-09/report.txt) projected a $0.97 loss. The ensuing [two-year close](2013-05-09/outcome.json) of $61.88 exceeded the $43.54 XBULL. All 53 entries in 2013 were RICH and AVOID. Every one more than doubled and 35 finished above the entire scenario range. Even the brief use of a positive $0.28 guide [in February](2013-02-01/analysis.json) failed to capture the recovery.

Of 240 weeks using FY2007 earnings, the first 150 through April 2011 had median excess of −41.1 points. The other 90 from May 2012 through May 2014 beat SPY by a median 146.5 points. An old earnings figure could warn effectively during contraction and then say very little about the size of the rebound.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2010-01-08](2010-01-08/analysis.json) · Q2 FY2010 · FY2007 $0.24 | 5 | 5 | +6.9 | +5.9 to +11.5 | -15.8 | +24.5 | -30.4 | 0 | 0 | 5 |
| [2010-02-10](2010-02-10/analysis.json) · Q3 FY2010 · FY2007 $0.24 | 13 | 13 | -9.8 | -25.5 to +9.3 | -35.6 | +14.9 | -35.2 | 0 | 0 | 12 |
| [2010-05-13](2010-05-13/analysis.json) · Q4 FY2010 · FY2007 $0.24 | 12 | 12 | -19.7 | -29.5 to -13.9 | -46.8 | +21.7 | -51.8 | 0 | 0 | 3 |
| [2010-08-05](2010-08-05/analysis.json) · Q1 FY2011 · FY2007 $0.24 | 13 | 13 | -17.9 | -30.5 to -12.6 | -50.9 | +4.5 | -56.5 | 0 | 0 | 13 |
| [2010-11-04](2010-11-04/analysis.json) · Q2 FY2011 · FY2007 $0.24 | 13 | 13 | -9.5 | -18.0 to +0.3 | -27.6 | -5.1 | -56.5 | 0 | 0 | 13 |
| [2011-02-03](2011-02-03/analysis.json) · Q3 FY2011 · FY2007 $0.24 | 13 | 13 | -10.6 | -16.3 to +3.2 | -30.6 | -26.4 | -56.5 | 0 | 0 | 13 |
| [2011-05-06](2011-05-06/analysis.json) · Q4 FY2011 · FY2012 $0.14 | 10 | 10 | -4.5 | -15.9 to +0.9 | -33.2 | -35.0 | -56.5 | 0 | 0 | 10 |
| [2011-07-15](2011-07-15/analysis.json) · Q4 FY2011 · FY2012 $0.11 | 2 | 2 | +1.4 | +0.3 to +2.5 | -30.0 | -30.8 | -56.5 | 0 | 0 | 2 |
| [2011-07-28](2011-07-28/analysis.json) · Q1 FY2012 · FY2012 $0.06 | 13 | 13 | +23.2 | +0.2 to +37.6 | -22.9 | -14.2 | -56.5 | 3 | 0 | 10 |
| [2011-10-28](2011-10-28/analysis.json) · Q2 FY2012 · FY2012 $0.26 | 14 | 14 | +9.6 | -4.8 to +34.9 | -39.7 | +2.8 | -49.4 | 2 | 0 | 12 |
| [2012-02-03](2012-02-03/analysis.json) · Q3 FY2012 · FY2012 $0.26 | 14 | 14 | +70.3 | +35.6 to +88.5 | +31.9 | +41.0 | -36.5 | 14 | 14 | 14 |
| [2012-05-09](2012-05-09/analysis.json) · Q4 FY2012 · FY2007 $0.24 | 12 | 12 | +188.7 | +144.3 to +220.4 | +139.6 | +117.2 | -25.1 | 12 | 12 | 0 |
| [2012-08-02](2012-08-02/analysis.json) · Q1 FY2013 · FY2007 $0.24 | 13 | 13 | +177.3 | +156.3 to +205.2 | +134.8 | +124.2 | -25.1 | 13 | 13 | 0 |
| [2012-11-01](2012-11-01/analysis.json) · Q2 FY2013 · FY2007 $0.24 | 13 | 13 | +217.6 | +193.5 to +247.2 | +169.0 | +141.9 | -25.1 | 13 | 13 | 0 |
| [2013-02-01](2013-02-01/analysis.json) · Q3 FY2013 · FY2013 $0.28 | 14 | 14 | +228.4 | +192.9 to +238.9 | +189.5 | +124.1 | -25.1 | 14 | 14 | 0 |
| [2013-05-09](2013-05-09/analysis.json) · Q4 FY2013 · FY2007 $0.24 | 11 | 11 | +186.0 | +166.4 to +202.7 | +152.7 | +103.3 | -25.1 | 11 | 11 | 0 |
| [2013-07-25](2013-07-25/analysis.json) · Q1 FY2014 · FY2007 $0.24 | 14 | 14 | +165.9 | +134.3 to +202.7 | +141.0 | +105.9 | -24.0 | 14 | 14 | 0 |
| [2013-10-31](2013-10-31/analysis.json) · Q2 FY2014 · FY2007 $0.24 | 10 | 10 | +199.9 | +174.6 to +216.5 | +182.9 | +172.3 | -15.6 | 10 | 10 | 0 |

## 2014–2017 · Why a longer P/E history could mean a less useful price

**Seven missing years in a ten-year window.** FY2014 contributed $8 million of net income against a $48 million college football settlement. Its exclusion left FY2005–07 as the only completed years supplying EPS in the [May 8, 2014 model](2014-05-08/model.py). The new $2.37 FY2015 forecast supplied the current year. Of 756 daily P/Es available to the model, 728 belonged to FY2005–07. Only 28 used the new forecast. The market was paying 14.5× that estimate. BASE assumed 73.4×, while BULL took 199.4×. The [86.5% gain](2014-05-08/outcome.json) still put the endpoint closest to BEAR.

**The profit recovery was real.** By [May 7, 2015](2015-05-07/model.py) EA had reported $2.69 in FY2015, ahead of the original $2.37. The next guide was down to $1.90, and the share price had reached $60.27. Yet the floor had risen to $127.30. Five calendar years contributed lows of 68.5×, 67.5×, 200.9×, 9.9× and 17.1×. The middle value was still a pre-loss multiple. Every 2015 start beat SPY, and every entry price was already below the floor.

A single new calendar year could reshape the calculation. On [December 31, 2015](2015-12-31/report.txt), four lows gave a 42× floor multiple. By [January 8, 2016](2016-01-08/report.txt) the new year's 26.9× low had become the median of five. The floor fell from $97.44 to $60.32 on unchanged earnings of $2.32. Both dates remained CHEAP.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014–2017 | 208 | 208 | +63.5 | -24.3 to +190.9 | +37.3 | +49.0 | -27.7 | 144 | 141 | 163 |
| CHEAP | 105 | 105 | +77.4 | +43.3 to +145.4 | +52.0 | +54.5 | -27.7 | 105 | 105 | 105 |
| FAIR | 17 | 17 | +77.7 | +4.4 to +96.8 | +43.1 | +56.3 | -17.3 | 12 | 12 | 0 |
| RICH | 86 | 86 | +9.9 | -24.3 to +190.9 | -13.6 | +28.0 | -49.8 | 27 | 24 | 58 |
| 2014 · RICH · AVOID | 17 | 17 | +126.6 | +104.0 to +190.9 | +114.8 | +137.3 | -27.7 | 17 | 17 | 0 |
| 2014 · CHEAP · BUY | 34 | 34 | +111.8 | +66.0 to +145.4 | +98.7 | +90.2 | -27.7 | 34 | 34 | 34 |
| 2015 · CHEAP · BUY | 53 | 53 | +59.8 | +43.3 to +82.4 | +37.9 | +36.5 | -27.7 | 53 | 53 | 53 |
| 2016 · CHEAP · BUY | 18 | 18 | +89.5 | +70.1 to +119.2 | +54.0 | +72.5 | -17.3 | 18 | 18 | 18 |
| 2016 · FAIR · BUY | 16 | 16 | +79.1 | +4.4 to +96.8 | +43.5 | +56.4 | -17.3 | 12 | 12 | 0 |
| 2016 · RICH · BUY | 5 | 5 | +4.8 | +0.7 to +69.6 | -14.6 | +51.9 | -45.5 | 2 | 2 | 3 |
| 2016 · RICH · ACCUMULATE | 12 | 12 | +36.2 | -5.1 to +58.8 | -2.5 | +48.0 | -25.1 | 8 | 4 | 4 |
| 2016 · FAIR · ACCUMULATE | 1 | 1 | +14.8 | — | -20.1 | +51.0 | -38.9 | 0 | 0 | 0 |
| 2017 · RICH · BUY | 1 | 1 | +6.8 | — | -8.6 | +48.9 | -49.8 | 0 | 0 | 1 |
| 2017 · RICH · ACCUMULATE | 14 | 14 | +12.5 | +9.5 to +22.4 | -10.1 | +30.7 | -49.8 | 0 | 1 | 13 |
| 2017 · RICH · WATCHLIST | 3 | 3 | -0.4 | -3.4 to +1.3 | -27.9 | +15.7 | -49.8 | 0 | 0 | 3 |
| 2017 · RICH · AVOID | 34 | 34 | -16.2 | -24.3 to +3.2 | -39.0 | -13.8 | -49.8 | 0 | 0 | 34 |

**Five trading sessions took $839.85 off XBULL.** On [December 2, 2016](2016-12-02/analysis.json), 80 of 757 P/Es came from FY2007. On [December 9](2016-12-09/analysis.json) just 75 did. Each exceeded 200× while every newer observation was below 32×. The 90th percentile, the 681st value in ascending order, crossed the gap from 203.9× to 31.8×. With projected EPS unchanged at $4.88, XBULL went from $995.03 to $155.18. The other three scenario prices were unchanged. The market score needed to support the hurdle rose from 1.87 to 2.44 as the share price also rose $2.89. The conservative return slipped from −14.5% to −17.6% and the adjusted score gap narrowed from +0.95 to +0.36. Together these crossed the RICH thresholds of −15% or worse and a gap below +0.50. The tier stayed BUY. Both entries trailed SPY by more than 15 points.

**Every 2017 state check held**, including eight FAIR calls, but the timing was demanding. [January 6](2017-01-06/outcome.json) gained 48.9% to the average price in year two and just 6.8% at exit. The [July 28](2017-07-28/outcome.json) entry lost 24.3% and lagged by 50.8 points. Both paths included the fall from $148.93 on July 18, 2018 to $74.72 on December 24. The 52 successful calls shared that 49.8% drawdown.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2014-01-10](2014-01-10/analysis.json) · Q2 FY2014 · FY2007 $0.24 | 3 | 3 | +174.4 | +174.1 to +190.9 | +167.5 | +173.1 | -18.6 | 3 | 3 | 0 |
| [2014-01-30](2014-01-30/analysis.json) · Q3 FY2014 · FY2007 $0.24 | 14 | 14 | +123.1 | +104.0 to +148.0 | +110.8 | +134.8 | -27.7 | 14 | 14 | 0 |
| [2014-05-08](2014-05-08/analysis.json) · Q4 FY2014 · FY2015 $2.37 | 11 | 11 | +108.1 | +86.5 to +122.5 | +96.4 | +91.4 | -27.7 | 11 | 11 | 11 |
| [2014-07-24](2014-07-24/analysis.json) · Q1 FY2015 · FY2015 $1.78 | 14 | 14 | +126.4 | +107.2 to +145.4 | +112.2 | +94.8 | -27.7 | 14 | 14 | 14 |
| [2014-10-30](2014-10-30/analysis.json) · Q2 FY2015 · FY2015 $2.06 | 13 | 13 | +68.0 | +60.4 to +99.4 | +55.6 | +57.3 | -27.7 | 13 | 13 | 13 |
| [2015-01-29](2015-01-29/analysis.json) · Q3 FY2015 · FY2015 $2.57 | 14 | 14 | +53.9 | +47.8 to +64.1 | +36.3 | +36.3 | -27.7 | 14 | 14 | 14 |
| [2015-05-07](2015-05-07/analysis.json) · Q4 FY2015 · FY2016 $1.90 | 12 | 12 | +68.8 | +49.0 to +82.3 | +48.6 | +30.6 | -27.7 | 12 | 12 | 12 |
| [2015-07-31](2015-07-31/analysis.json) · Q1 FY2016 · FY2016 $1.98 | 13 | 13 | +71.2 | +51.7 to +82.4 | +43.3 | +36.6 | -27.7 | 13 | 13 | 13 |
| [2015-10-30](2015-10-30/analysis.json) · Q2 FY2016 · FY2016 $2.32 | 13 | 13 | +55.6 | +43.3 to +79.3 | +20.8 | +49.2 | -23.3 | 13 | 13 | 13 |
| [2016-01-29](2016-01-29/analysis.json) · Q3 FY2016 · FY2016 $2.23 | 15 | 15 | +93.4 | +80.3 to +119.2 | +56.2 | +73.8 | -17.3 | 15 | 15 | 15 |
| [2016-05-12](2016-05-12/analysis.json) · Q4 FY2016 · FY2017 $2.53 | 12 | 12 | +84.2 | +74.2 to +96.8 | +48.8 | +57.0 | -17.3 | 12 | 12 | 0 |
| [2016-08-04](2016-08-04/analysis.json) · Q1 FY2017 · FY2017 $2.56 | 13 | 13 | +37.9 | +21.1 to +69.6 | -1.4 | +48.4 | -25.1 | 10 | 6 | 3 |
| [2016-11-03](2016-11-03/analysis.json) · Q2 FY2017 · FY2017 $2.69 | 13 | 13 | +8.8 | -5.1 to +15.5 | -16.1 | +50.0 | -46.2 | 0 | 0 | 8 |
| [2017-02-02](2017-02-02/analysis.json) · Q3 FY2017 · FY2017 $2.91 | 14 | 14 | +11.2 | -3.4 to +22.4 | -11.9 | +25.4 | -49.8 | 0 | 1 | 13 |
| [2017-05-11](2017-05-11/analysis.json) · Q4 FY2017 · FY2018 $3.57 | 11 | 11 | -14.0 | -22.0 to -4.2 | -38.9 | -5.0 | -49.8 | 0 | 0 | 11 |
| [2017-07-28](2017-07-28/analysis.json) · Q1 FY2018 · FY2018 $3.57 | 14 | 14 | -20.4 | -24.3 to -16.3 | -41.5 | -20.0 | -49.8 | 0 | 0 | 14 |
| [2017-11-02](2017-11-02/analysis.json) · Q2 FY2018 · FY2018 $3.63 | 9 | 9 | -4.7 | -15.4 to +3.2 | -27.5 | -13.3 | -49.8 | 0 | 0 | 9 |

## 2018–2021 · A tax benefit changed the meaning of BEAR

**Sales and bookings gave different readings.** On [August 31, 2018](2018-08-31/report.txt) the latest quarter showed a 21.5% drop in GAAP net revenue. Net bookings fell only from $775 million to $749 million. EA had cut the annual bookings target to $5.20 billion. The model still carried the $5.60 billion GAAP sales outlook and $3.55 EPS. Bookings measure activity on a different basis, and the ledger compares only the paired figures published in each release. The RICH call [held by 0.4 points](2018-08-31/outcome.json) against SPY despite a 24.2% gain.

On [December 21](2018-12-21/analysis.json) the close of $76.57 produced the year's only CHEAP call. The same earnings of $3.11, score of 3.05 and BASE of $48.64 applied a week either side. The two FAIR neighbors returned [71.8%](2018-12-14/outcome.json) and [77.7%](2018-12-28/outcome.json). The CHEAP entry [earned 84.4%](2018-12-21/outcome.json). All three finished above XBULL. The price distinction caught the lowest weekly entry but understated the scale of the rebound on either side.

**Two independent checks changed the same call.** On [February 7, 2019](2019-02-07/report.txt), digital sales supplied $128 million of the $129 million increase in recognized revenue. GAAP sales rose 11.1% while bookings fell 18.4%. Substituting bookings growth in the dashboard alone cut the operating score from 2.85 to 2.65 and moved FAIR to RICH.

Separately, at $84.10, BEAR of $34.22 implied 59.3% downside. BASE of $10.37 implied 87.7%. Keeping BULL at $122.10 and using the lower price for downside moved Ratio B from 1.31× to 1.94×, WATCHLIST to AVOID and FAIR to RICH. This was the only one of 52 inverted weeks where that substitution changed the tier or state. In 38 of the 52, BULL already offered no upside. EA [returned 68.1% over two years](2019-02-07/outcome.json), beating SPY by 20.4 points. Both FAIR and RICH missed. The warning identifies a weakness in the risk estimate even when correcting it does nothing for accuracy.

**Two entries six days apart earned exactly the same reported return.** On [May 3, 2019](2019-05-03/report.txt), EA was RICH at $92.50. Projected GAAP revenue was down 26.5% for the coming print and implied annual operating margin was 20.16% against 27.84% in FY2018. The model expressed that decline as a fraction of the guided margin and compounded the combined −64.3% annual growth rate twice. BASE came to $10.54, below even the $34.22 BEAR. BASE fell below BEAR on 52 completed starts across four quarterly reports. The engine allows a more severe forward contraction than its historical worst year.

The [May 9 guide](2019-05-09/report.txt) included a tax benefit and supplied no separate ex-benefit EPS. At $93.32 the new $8.56 estimate cut the multiple from 28.9× to 10.9×. The margin outlook improved too. BASE rose to $295.34 and the call became CHEAP despite the score falling from 2.85 to 1.60. The two-year closes were [$141.18](2019-05-03/outcome.json) and [$142.42](2019-05-09/outcome.json), both with $0.34 cash and +53.0% TR. The first landed nearest XBULL and the second nearest BEAR.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018–2021 | 209 | 209 | +5.4 | -31.0 to +84.4 | -13.2 | -0.7 | -25.1 | 53 | 35 | 156 |
| CHEAP | 14 | 14 | +57.3 | +27.2 to +84.4 | +12.7 | +40.2 | -23.4 | 12 | 13 | 13 |
| FAIR | 15 | 15 | +28.0 | +19.5 to +68.1 | -25.0 | +38.2 | -23.4 | 6 | 1 | 5 |
| RICH | 180 | 180 | -2.4 | -31.0 to +62.8 | -14.0 | -4.8 | -25.1 | 35 | 21 | 138 |
| 2018 · RICH · AVOID | 29 | 29 | -9.5 | -31.0 to -1.2 | -24.4 | -22.6 | -49.8 | 0 | 0 | 29 |
| 2018 · RICH · WATCHLIST | 5 | 5 | +8.8 | +1.8 to +10.4 | -12.8 | -16.8 | -43.4 | 0 | 0 | 5 |
| 2018 · RICH · ACCUMULATE | 6 | 6 | +12.3 | +9.8 to +24.2 | -8.0 | -1.0 | -38.0 | 0 | 0 | 6 |
| 2018 · RICH · BUY | 2 | 2 | +25.3 | +23.4 to +27.2 | -4.5 | +11.8 | -29.1 | 0 | 0 | 2 |
| 2018 · FAIR · BUY | 1 | 1 | +31.7 | — | -0.5 | +21.9 | -23.4 | 0 | 0 | 1 |
| 2018 · CHEAP · WATCHLIST | 1 | 1 | +27.2 | — | +3.7 | +25.1 | -23.4 | 0 | 1 | 1 |
| 2018 · CHEAP · ACCUMULATE | 5 | 5 | +47.4 | +31.6 to +58.8 | +7.4 | +42.2 | -23.4 | 4 | 4 | 4 |
| 2018 · CHEAP · BUY | 3 | 3 | +77.7 | +71.8 to +84.4 | +26.9 | +53.8 | -23.4 | 3 | 3 | 3 |
| 2019 · CHEAP · ACCUMULATE | 4 | 4 | +59.9 | +55.9 to +65.5 | +12.9 | +36.3 | -23.4 | 4 | 4 | 4 |
| 2019 · CHEAP · WATCHLIST | 1 | 1 | +50.4 | — | +5.2 | +33.6 | -23.4 | 1 | 1 | 1 |
| 2019 · FAIR · WATCHLIST | 11 | 11 | +28.0 | +21.1 to +68.1 | -24.3 | +40.6 | -23.4 | 5 | 1 | 4 |
| 2019 · RICH · AVOID | 34 | 34 | +48.5 | +28.7 to +60.7 | -3.6 | +42.2 | -23.4 | 32 | 12 | 2 |
| 2019 · RICH · WATCHLIST | 2 | 2 | +62.4 | +62.0 to +62.8 | +14.1 | +54.4 | -23.4 | 2 | 2 | 0 |
| 2020 · FAIR · WATCHLIST | 3 | 3 | +26.7 | +19.5 to +46.4 | -26.9 | +29.5 | -23.4 | 1 | 0 | 0 |
| 2020 · RICH · AVOID | 50 | 50 | +4.5 | -13.9 to +34.6 | -22.5 | +4.2 | -25.1 | 1 | 0 | 49 |
| 2021 · RICH · AVOID | 52 | 52 | -9.2 | -23.4 to +11.3 | -12.6 | -11.4 | -25.5 | 0 | 7 | 45 |

**The 52 CHEAP calls using FY2020 guidance all landed nearest BEAR.** Every entry made money. Of 34 starts in 2019, 28 cleared the hurdle and ten beat SPY. Of 18 in 2020, two cleared and none beat SPY. The latter group gained a median 21.8% while trailing by 29.0 points. A low P/E on an exceptional benefit was compatible with a substantial opportunity cost.

On [May 7, 2020](2020-05-07/report.txt) the new $3.35 FY2021 guide replaced $9.90, halving the floor from $148.50 to $73.70. FY2020's $10.30 GAAP actual initially dropped out of the history. Only the May 21 annual filing supplied $4.33 excluding the one-time benefit. The [May 22 model](2020-05-22/model.py) admitted that figure to history while retaining $3.35 as the current anchor. All 35 remaining 2020 starts from May 7 were RICH and all held.

**The reverse error arrived in 2021.** On [May 13](2021-05-13/report.txt), a $1.34 guide and a projected margin of 12.46% against 18.58% left BASE at $9.77 and XBULL at $77.78, far below the $139.13 close. The [endpoint](2021-05-13/outcome.json) was $125.47 plus $1.44 cash. This was an 8.8% loss and a successful RICH call. Across the year 33 exits exceeded every forecast, including 26 that lost money. All 52 entries had negative M12–24 returns. The warning often held even when all four projections overstated the loss.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2018-01-05](2018-01-05/analysis.json) · Q2 FY2018 · FY2018 $3.63 | 4 | 4 | -3.4 | -4.6 to -2.5 | -25.1 | -15.1 | -49.8 | 0 | 0 | 4 |
| [2018-02-01](2018-02-01/analysis.json) · Q3 FY2018 · FY2018 $3.25 | 14 | 14 | -13.8 | -31.0 to -1.2 | -21.9 | -19.1 | -49.8 | 0 | 0 | 14 |
| [2018-05-10](2018-05-10/analysis.json) · Q4 FY2018 · FY2019 $3.55 | 11 | 11 | -9.1 | -13.7 to -4.0 | -25.2 | -26.3 | -49.8 | 0 | 0 | 11 |
| [2018-07-27](2018-07-27/analysis.json) · Q1 FY2019 · FY2019 $3.55 | 14 | 14 | +10.9 | +1.8 to +31.7 | -9.3 | -1.5 | -38.0 | 0 | 0 | 14 |
| [2018-11-01](2018-11-01/analysis.json) · Q2 FY2019 · FY2019 $3.11 | 14 | 14 | +57.3 | +27.2 to +84.4 | +12.7 | +40.2 | -23.4 | 12 | 13 | 13 |
| [2019-02-07](2019-02-07/analysis.json) · Q3 FY2019 · FY2019 $3.20 | 13 | 13 | +41.1 | +28.7 to +68.1 | -2.1 | +30.9 | -23.4 | 11 | 5 | 2 |
| [2019-05-09](2019-05-09/analysis.json) · Q4 FY2019 · FY2019 $3.33 | 12 | 12 | +53.4 | +41.7 to +62.8 | +2.0 | +45.3 | -23.4 | 12 | 8 | 0 |
| [2019-08-01](2019-08-01/analysis.json) · Q1 FY2020 · FY2019 $3.33 | 13 | 13 | +48.8 | +32.5 to +56.9 | -6.3 | +44.6 | -23.4 | 13 | 2 | 1 |
| [2019-10-31](2019-10-31/analysis.json) · Q2 FY2020 · FY2019 $3.33 | 13 | 13 | +23.5 | +16.3 to +46.2 | -26.0 | +33.3 | -23.4 | 3 | 0 | 5 |
| [2020-01-31](2020-01-31/analysis.json) · Q3 FY2020 · FY2019 $3.33 | 14 | 14 | +22.6 | +5.1 to +46.4 | -38.4 | +27.8 | -20.5 | 2 | 0 | 12 |
| [2020-05-07](2020-05-07/analysis.json) · Q4 FY2020 · FY2021 $3.35 | 12 | 12 | +0.1 | -10.1 to +20.0 | -31.4 | +5.9 | -25.1 | 0 | 0 | 12 |
| [2020-07-31](2020-07-31/analysis.json) · Q1 FY2021 · FY2021 $2.97 | 14 | 14 | -5.4 | -10.8 to +8.2 | -22.1 | -0.2 | -25.1 | 0 | 0 | 14 |
| [2020-11-06](2020-11-06/analysis.json) · Q2 FY2021 · FY2021 $3.15 | 13 | 13 | -8.7 | -13.9 to +10.0 | -17.7 | -8.5 | -25.1 | 0 | 0 | 13 |
| [2021-02-04](2021-02-04/analysis.json) · Q3 FY2021 · FY2021 $2.54 | 14 | 14 | -11.2 | -23.4 to -8.3 | -15.1 | -10.7 | -26.5 | 0 | 0 | 14 |
| [2021-05-13](2021-05-13/analysis.json) · Q4 FY2021 · FY2022 $1.34 | 12 | 12 | -8.6 | -13.0 to -3.0 | -13.1 | -13.0 | -25.5 | 0 | 0 | 12 |
| [2021-08-06](2021-08-06/analysis.json) · Q1 FY2022 · FY2022 $1.58 | 13 | 13 | -11.1 | -16.8 to -1.5 | -12.8 | -11.5 | -24.9 | 0 | 0 | 13 |
| [2021-11-05](2021-11-05/analysis.json) · Q2 FY2022 · FY2022 $2.03 | 9 | 9 | +5.0 | -7.7 to +11.3 | +3.3 | -4.8 | -22.8 | 0 | 7 | 2 |

## 2022–2026 · A cash offer divides the last completed paths

**2022 had 49 profitable starts and just two wins over SPY.** On [November 3](2022-11-03/report.txt), quarterly net revenue rose 4.3% even as bookings fell from $1.851 billion to $1.754 billion. Projected annual operating margin climbed to 19.77% against 16.15% in FY2022. This was the first FAIR reading after 130 consecutive RICH weeks. The [20.7% gain](2022-11-03/outcome.json) fell 36.9 points behind SPY. All five FAIR starts missed on the low side.

The [February 2, 2023](2023-02-02/report.txt) revision cut the annual EPS midpoint from $3.225 to $3.04. A projected fourth-quarter sales decline of 4.1% replaced the previous outlook for third-quarter growth. The share price was down to $115.99 and the state back to RICH. The [7.3% gain](2023-02-02/outcome.json) trailed SPY by 40.4 points. The year's first 38 entries through September 22 all lagged, despite a median gain of 19.8%.

**The next week's exit fell on the agreement date.** Compare [September 22](2023-09-22/outcome.json) and [September 29, 2023](2023-09-29/outcome.json). Both were FAIR with the same $3.67 guide. Entry prices were $119.00 and $120.40. The shares gained 25.9% and 25.1% to their respective year-two average closes. Both suffered a 30.6% drawdown and collected $1.52. Their two-year exits, $173.42 and $202.05, spanned the September 29, 2025 cash announcement. Excess swung from −11.2 to +10.5 points, still inside the FAIR band each time.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022–2026 | 240 | 135 | +22.7 | -7.3 to +69.1 | -14.1 | +15.5 | -30.6 | 53 | 39 | 82 |
| FAIR | 15 | 8 | +57.3 | +49.5 to +61.3 | +20.5 | +40.0 | -30.6 | 8 | 8 | 2 |
| RICH | 225 | 127 | +21.6 | -7.3 to +69.1 | -16.8 | +14.5 | -30.6 | 45 | 31 | 80 |
| 2022 · RICH · AVOID | 50 | 50 | +12.6 | -4.5 to +34.0 | -25.0 | +4.6 | -19.2 | 1 | 2 | 47 |
| 2022 · RICH · WATCHLIST | 2 | 2 | +12.1 | +9.6 to +14.6 | -15.8 | +11.9 | -22.8 | 0 | 0 | 2 |
| 2023 · RICH · AVOID | 43 | 43 | +21.0 | -7.3 to +69.1 | -19.1 | +16.5 | -30.6 | 12 | 2 | 31 |
| 2023 · RICH · WATCHLIST | 9 | 9 | +49.5 | +48.0 to +55.4 | -1.7 | +17.5 | -30.6 | 9 | 4 | 0 |
| 2024 · RICH · WATCHLIST | 4 | 4 | +49.3 | +47.7 to +51.8 | +2.2 | +20.1 | -30.6 | 4 | 4 | 0 |
| 2024 · RICH · AVOID | 40 | 19 | +48.4 | +41.7 to +58.9 | +6.7 | +37.8 | -30.6 | 19 | 19 | 0 |
| 2024 · FAIR · WATCHLIST | 8 | 8 | +57.3 | +49.5 to +61.3 | +20.5 | +40.0 | -30.6 | 8 | 8 | 2 |
| 2025 · RICH · AVOID | 45 | 0 | — | — | — | — | — | — | — | — |
| 2025 · FAIR · ACCUMULATE | 1 | 0 | — | — | — | — | — | — | — | — |
| 2025 · FAIR · WATCHLIST | 6 | 0 | — | — | — | — | — | — | — | — |
| 2026 · RICH · AVOID | 32 | 0 | — | — | — | — | — | — | — | — |

Of the 135 completed starts since 2022, two of 90 ending before the agreement beat SPY, compared with 37 of 45 ending on or after it. The comparison mixes different entries and market conditions. Indeed EA had already closed at [$193.35](2025-09-26/analysis.json) the previous Friday. Assigning the entire difference to one announcement would overstate what those paths can establish.

**All 31 completed 2024 entries cleared both tests.** The 13 RICH calls failed. On [August 1](2024-08-01/report.txt), the first explicit annual margin midpoint of 19.30% accompanied a 13.7% quarterly sales decline. At $148.40, the market price exceeded BASE by $40.06. The [last available two-year result](2024-08-01/outcome.json) used $209.86 on July 31, 2026 plus $1.52 cash, a 42.4% gain and a 2.2-point lead. None of the other 21 entries from 2024 has a two-year close.

**2025 repeated the distinction between an update and a new forecast.** The [January 24 report](2025-01-24/report.txt) noted lower annual bookings guidance of $7.00–7.15 billion. The quarter's preliminary figures left the prior GAAP anchor and BASE unchanged. In the week since [January 17](2025-01-17/analysis.json) the price had fallen from $142.00 to $116.56, moving RICH to FAIR. By [July 24](2025-01-24/outcome.json), before the agreement, that entry had already gained 31.3% including cash. The one-year gain of 75.7% spans the deal.

The [October 3 report](2025-10-03/report.txt) was the first weekly snapshot after the $210 agreement. The profile changed from CYCLICAL risk 2 to SPECIAL risk 3. At $200.69, the spread to stated consideration was $9.31. On [October 30](2025-10-30/report.txt), withdrawal of guidance replaced $3.44 with FY2025's $4.25 and put reported sales growth into BASE. Standalone values could neither estimate closing probability nor forecast the time to payment.

The October multiple of 47.0× divided the $199.92 close by the previous year's $4.25. It carried no updated forecast of FY2026 earnings. Live services and other revenue rose as a share of sales from 64.6% to 66.4% even as it fell $88 million year on year. Full games declined another $98 million. The shift in mix reflected the faster contraction of full games. Net bookings fell 12.6% across the business.

**The final 2026 model still treated the sale as conditional.** The [July 31 update](2026-07-31/report.txt) recorded regulatory clearance. The Q1 FY2027 filing arrived after the August 3 close. It entered the [August 4 report](2026-08-04/report.txt) with full-game sales up 77.9% and live services and other revenue up 6.5%. The $3.51 annual anchor gave a standalone BASE of $186.64 against a final close of $209.70, just $0.30 short of the offer. The subsequent [completion filing](https://www.sec.gov/Archives/edgar/data/712515/000114036126031157/ef20079099_8k.htm) establishes the end of trading. No $210 close or post-delisting weeks enter this study.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2022-01-07](2022-01-07/analysis.json) · Q2 FY2022 · FY2022 $2.03 | 4 | 4 | +5.4 | +0.2 to +6.9 | -2.8 | -4.4 | -22.8 | 0 | 2 | 2 |
| [2022-02-03](2022-02-03/analysis.json) · Q3 FY2022 · FY2022 $2.43 | 14 | 14 | +7.1 | +0.4 to +14.6 | -12.2 | +2.5 | -22.8 | 0 | 0 | 14 |
| [2022-05-12](2022-05-12/analysis.json) · Q4 FY2022 · FY2023 $2.83 | 12 | 12 | +8.9 | -4.5 to +19.0 | -33.1 | +1.3 | -19.2 | 0 | 0 | 12 |
| [2022-08-04](2022-08-04/analysis.json) · Q1 FY2023 · FY2023 $2.83 | 13 | 13 | +17.8 | +12.2 to +25.3 | -28.1 | +7.6 | -17.5 | 0 | 0 | 13 |
| [2022-11-03](2022-11-03/analysis.json) · Q2 FY2023 · FY2023 $3.23 | 13 | 13 | +22.5 | -7.3 to +34.0 | -35.0 | +13.0 | -16.1 | 1 | 0 | 12 |
| [2023-02-02](2023-02-02/analysis.json) · Q3 FY2023 · FY2023 $3.04 | 14 | 14 | +18.2 | +7.3 to +30.0 | -20.2 | +20.5 | -30.6 | 0 | 0 | 14 |
| [2023-05-11](2023-05-11/analysis.json) · Q4 FY2023 · FY2024 $3.56 | 12 | 12 | +18.2 | +9.5 to +24.5 | -24.6 | +13.1 | -30.6 | 0 | 0 | 12 |
| [2023-08-03](2023-08-03/analysis.json) · Q1 FY2024 · FY2024 $3.67 | 13 | 13 | +45.6 | +28.1 to +69.1 | -4.2 | +23.4 | -30.6 | 12 | 2 | 1 |
| [2023-11-03](2023-11-03/analysis.json) · Q2 FY2024 · FY2024 $4.38 | 13 | 13 | +49.4 | +47.7 to +55.4 | +0.5 | +18.3 | -30.6 | 13 | 8 | 0 |
| [2024-02-01](2024-02-01/analysis.json) · Q3 FY2024 · FY2024 $4.45 | 14 | 14 | +51.5 | +41.7 to +61.3 | +14.2 | +33.2 | -30.6 | 14 | 14 | 2 |
| [2024-05-09](2024-05-09/analysis.json) · Q4 FY2024 · FY2025 $3.67 | 12 | 12 | +49.7 | +42.7 to +58.9 | +9.9 | +39.2 | -30.6 | 12 | 12 | 0 |
| [2024-08-01](2024-08-01/analysis.json) · Q1 FY2025 · FY2025 $3.67 | 13 | 1 | +42.4 | — | +2.2 | +33.3 | -30.6 | 1 | 1 | 0 |
| [2024-10-31](2024-10-31/analysis.json) · Q2 FY2025 · FY2025 $4.08 | 14 | 0 | — | — | — | — | — | — | — | — |
| [2025-02-06](2025-02-06/analysis.json) · Q3 FY2025 · FY2025 $4.08 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2025-05-08](2025-05-08/analysis.json) · Q4 FY2025 · FY2026 $3.44 | 12 | 0 | — | — | — | — | — | — | — | — |
| [2025-07-31](2025-07-31/analysis.json) · Q1 FY2026 · FY2026 $3.44 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2025-10-30](2025-10-30/analysis.json) · Q2 FY2026 · FY2025 $4.25 | 14 | 0 | — | — | — | — | — | — | — | — |
| [2026-02-05](2026-02-05/analysis.json) · Q3 FY2026 · FY2025 $4.25 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2026-05-07](2026-05-07/analysis.json) · Q4 FY2026 · FY2026 $3.51 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2026-08-04](2026-08-04/analysis.json) · Q1 FY2027 · FY2026 $3.51 | 1 | 0 | — | — | — | — | — | — | — | — |

## Which assumptions changed the classification?

The [sensitivity reruns](../../../retro/generators/ea/sensitivity.py) alter one assumption at a time across all 971 dates, including those without outcomes. These tests measure how often a decision about data changed a call. The archived results use the original inputs throughout.

- **Five years of multiples** changed 376 states and 441 tiers. On May 8, 2014 only the 28 current-year observations survived the shorter window. BASE fell to $45.10 and the floor to $26.07. Across the 105-week CHEAP stretch the shorter window produced 70 RICH, 21 FAIR and just 14 CHEAP readings. The same change moved no states or tiers in 2018–21.
- **Every positive GAAP profit** changed 297 states and 306 tiers. Restoring FY2014's $0.03 put a rise to FY2016's $3.50 in the two-year growth history. On [January 6, 2017](2017-01-06/analysis.json), that alternative produced a $245,007.08 XBULL against the frozen $151.28. All 52 calls in 2017 changed state. An apparently broader sample can give almost all the influence over the upper case to one tiny profit.
- **Last usable annual earnings** in place of guidance changed 207 states and 226 tiers. On May 9, 2019 that meant using $3.33, cutting BASE to $116.74 and the floor to $63.27. The test returned RICH. Changing only forward sales growth to reported growth moved 121 states and 149 tiers. Removing margin guidance moved 81 and 92. On November 3, 2022 the latter reduced BASE from $142.64 to $103.61 and changed FAIR to RICH.
- **Operating signals** overlap. Rule T sets thresholds from FY1998–2007 annual comparisons. The score weights sales growth and gross margin change at 20% each. Development and marketing growth relative to sales, operating margin change and the theme each carry 15%. Both expenses feed operating profit, and development spending can support future releases. Setting the five operating readings to their BEAR levels changed 125 states, and setting them to XBULL changed 81. Neither changed any legacy tier. Flat share counts changed 11 states and 18 tiers. Removing projected dividends changed neither classification on any date.
- **Net bookings** moved opposite to GAAP revenue in 10 of 36 quarterly disclosures with paired figures, covering 129 of 458 weeks. Replacing just the revenue signal with bookings growth changed the operating score 170 times but only two price states. At [December 21, 2018](2018-12-21/report.txt), the score fell from 3.05 to 2.85 and a successful CHEAP became a failed FAIR. At [February 7, 2019](2019-02-07/report.txt), both readings missed. Among the 353 completed starts with bookings, 259 original calls held against 258 under the alternative. The two changed dates came from adjacent quarters. This offers little evidence for applying the same historical sales cutoffs to bookings.

## How much of each path survives?

The [price history](../../../retro/ea_prices.py) joins archived Yahoo closes to Stock Analysis in August 2021. The sources agree to the cent over 342 overlapping sessions. Ex-date cash consists of six $0.17 and seventeen $0.19 payments. Returns add distributions after entry through the exit to closing prices that exclude cash. The house date rule caps target days at 30, or 28 in February, then takes the last available close on or before that date. Using exact calendar anniversaries moved six two-year exits and changed no verdicts.

| Horizon | First start | Last start | N | TR % | vs SPY pp | Clear | Beat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 6m | 2008-01-04 | 2026-01-30 | 944 | +5.0 | -2.7 | 423 | 410 |
| 1y | 2008-01-04 | 2025-07-31 | 918 | +13.1 | -0.2 | 442 | 458 |
| 2y | 2008-01-04 | 2024-08-01 | 866 | +18.6 | -12.1 | 359 | 328 |
| 3y | 2008-01-04 | 2023-08-03 | 814 | +32.1 | -15.6 | 311 | 267 |

The sample changes by horizon. Of 971 starts, 970 have a later close and 866 have a complete two-year path. The following table assigns each of the other 105 to its longest available horizon. Group dates can contain gaps. The final start has no outcome file.

| Longest horizon · state | First start | Last start | N | TR % | vs SPY pp | Clear | Beat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1y · FAIR | 2025-01-24 | 2025-04-04 | 7 | +55.6 | +39.2 | 7 | 7 |
| 1y · RICH | 2024-08-09 | 2025-07-31 | 45 | +37.3 | +12.2 | 43 | 41 |
| 6m · RICH | 2025-08-08 | 2026-01-30 | 26 | +1.6 | -5.0 | 7 | 9 |
| None · RICH | 2026-02-05 | 2026-08-04 | 27 | — | — | — | — |

The 26 starts with only six months of data include eight entries before the agreement and 18 after. All seven hurdle clears belonged to the earlier group. The 18 post-agreement returns ranged from −0.7% to +3.0% and just one beat SPY. None of the 45 SPECIAL weeks has even a full year. A two-year standalone verdict on the transaction period is unavailable.

## How much evidence comes from distinct episodes?

Take the first start in each indicated year and then the first start strictly after each preceding two-year exit. The holding periods within a row are disjoint. The rows overlap each other. Each contains just two CHEAP starts, one success and one failure. In each row the largest gain came from a RICH entry.

| First year | Entry dates | N | TR % | vs SPY pp | M12–24 % | Held |
| --- | --- | --- | --- | --- | --- | --- |
| 2008 | 2008-01-04, 2010-01-08, 2012-01-13, 2014-01-17, 2016-01-22, 2018-01-26, 2020-01-31, 2022-02-03, 2024-02-09 | 9 | +23.0 | -13.0 | +21.1 | 7 |
| 2009 | 2009-01-02, 2011-01-07, 2013-01-11, 2015-01-16, 2017-01-20, 2019-01-25, 2021-01-29, 2023-02-02 | 8 | +11.4 | -14.1 | +28.9 | 6 |

Another way to reduce repetition is to take only the first observation using each new quarterly report. Eight of the 13 CHEAP observations still come from the uninterrupted 2014–16 run. Neither failed CHEAP run from 2008–09 appears because both began between prints.

| First start per print | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 10 | 10 | +64.2 | +27.2 to +107.2 | +37.5 | +36.3 | -27.7 | 9 | 10 | 10 |
| FAIR | 6 | 5 | +46.2 | +9.3 to +77.1 | -8.9 | +49.2 | -23.4 | 3 | 2 | 1 |
| RICH | 60 | 53 | +6.4 | -66.7 to +238.9 | -19.1 | +4.5 | -30.6 | 15 | 15 | 37 |
| All | 76 | 68 | +14.7 | -66.7 to +238.9 | -12.9 | +16.5 | -27.7 | 27 | 27 | 48 |

Finally, take the first date and then each change of price state, ignoring changes in tier, quarter or EPS. These windows can still overlap. The six opening CHEAP excess returns in time order were −73.7, −66.5, +1.3, +72.5, +26.9 and +1.8 points.

| First start per state run | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 5 | 5 | +27.2 | -36.9 to +86.5 | +1.3 | +17.5 | -38.9 | 2 | 3 | 3 |
| FAIR | 13 | 11 | +46.2 | -17.3 to +77.1 | -8.9 | +43.5 | -23.4 | 6 | 3 | 3 |
| RICH | 16 | 14 | +10.6 | -66.7 to +148.7 | -25.0 | +24.9 | -30.8 | 6 | 3 | 8 |
| All | 34 | 30 | +29.4 | -66.7 to +148.7 | -18.0 | +29.4 | -30.6 | 14 | 9 | 14 |

From [February 3, 2012](2012-02-03/outcome.json) through [August 26, 2016](2016-08-26/outcome.json), 239 consecutive starts achieved both goals. That one interval accounts for 239 of 308 such results across the entire series. Outside it, just 11 of 68 CHEAP starts beat SPY. This interval was identified from returns, so the exclusion is a concentration check. A stronger test on other publishers would define a recovery from filings alone, record the age of the last usable profit and the share of P/Es predating the losses, then follow the first call and subsequent earnings revisions separately.

### Reproduction

From the repository root, `python3 retro/tools/extended_findings.py EA --check` verifies all 18 tables. Replace `--check` with `--rows` for the dated observations or omit it to print the tables. Run `python3 retro/tools/extended_labels.py EA --cache retro/.cache` for the paths and `python3 retro/tools/extended_review.py EA sensitivity --cache retro/.cache --details` for the alternatives. The [verification guide](../../../retro/extended_checks.md) covers the underlying inputs. To reproduce the historical multiple counts, use the [builder's fiscal boundaries](../../../retro/build_ea.py) and the dated model's EPS history plus the current-year estimate, dropping days without an eligible denominator. Keep these hindsight comparisons out of future model inputs.
