# AT&T (T) retrospective findings, 2008–2026

> **Note (Claude review, 2026-12-22).** The tables below were recomputed after owner decision 4 made FY2008 a gap instead of restarting the EPS history in FY2009, which changed metrics on 368 weeks from 2011-01-14 to 2018-01-26 ([summary](../../../retro/six_ticker_review.md)). The prose was written for the earlier series and may quote figures that no longer match the tables.

> **Note (Claude review, 2026-12-22, decision 6).** The tables below were also recomputed after owner decision 6 gave each P/E reading one perimeter after the WarnerMedia spin-off, which changed metrics on 243 weeks from 2022-04-22 ([summary](../../../retro/six_ticker_review.md)). The prose was written for the earlier series and may quote figures that no longer match the tables.

**Hindsight only.** AT&T more than doubled from its [August 18, 2023](2023-08-18/report.txt) close of $14.05. Even the [highest close](2023-08-18/outcome.json) over the next two years, $28.94, fell well short of the model’s $36.24 earnings power floor. Across **all 101 CHEAP starts in 2022 and 2023**, the stock never reached the entry model’s floor within two years. Yet 61 passed the return test. The model identified a stretch of unusually good entry prices in 2023 while substantially overstating what a recovery had to deliver.

The timing matters. That uninterrupted CHEAP run began on [January 27, 2022](2022-01-27/analysis.json) and lasted 139 weeks through September 20, 2024. The first entry [earned 7.1%](2022-01-27/outcome.json) in two years and trailed SPY by 8.9 points. The run produced 91 of the 133 CHEAP hurdle successes in the archive. Across the whole history, 163 of 302 completed CHEAP starts passed. Count just the first start of each uninterrupted CHEAP run and that falls to **2 of 14**. Neither cleared the 15% annual hurdle. A weekly tally gives a long recovery many chances to count.

## Would a permanent warning have done as well?

[The two-year scorecard](DIAGNOSTICS.md) gives the original model 599 passes in 885 weeks, ahead of the 568 from a constant RICH label. That advantage disappears when only the 34 changes into a fresh price state count, including the first observation. The original model passed 12 times and a constant RICH call passed 26 times. Long runs account for much of the apparent advantage.

The difference also varied by period. In 2018–21, RICH every week passed 201 of 209 times against 150 for the model. Among completed starts from 2022 onward, RICH passed only 63 times against 103 for the model. A low entry price was informative in the later block, with a Spearman correlation of −0.885 to the two-year total return versus −0.094 in 2018–21. The operating score’s relationship to returns was weak across the full history (+0.063).

A shorter multiple history had little to offer. Five years of P/E data changed 65 completed calls, gaining 12 and losing 26. The 12 state changes in 2018–21 changed no verdicts because the return tests for different states can overlap.

## Reading the record

The [weekly series](SERIES.md) covers January 4, 2008 through December 11, 2026. The 989 frozen reports draw on 77 successive quarterly results, beginning with Q3 FY2007. Filings accepted at or after 4 p.m. Eastern move to the next session. When the calendar permits, the weekly snapshot takes the first session after a new release becomes eligible. The [filing and accounting notes](../../../retro/generators/t/README.md) explain publication dates, revised accounts and the prior quarter needed for the opening comparison. Recurring network subscriptions support the DURABLE designation at risk 2 throughout. The business covered by an AT&T share changed considerably.

The model scores revenue, domestic wireless service, subscriber volume, operating expense growth relative to revenue, operating margin and a neutral theme signal. Expense and margin share many of the same costs and together carry 30% of that score, called the proxy. The model adjusts it for structural factors and distance from the floor, then compares it with the score implied by a 15% annual return target. This gap, the floor, the conservative return and the ratio of BEAR downside to BULL upside determine the [price state](../../../scripts/quality_classify.py). The legacy tier, such as BUY, uses that last ratio alone.

**All** counts weekly starts. **2y** counts completed paths. The following performance columns use only completed paths. **TR** includes ex-date cash without reinvestment. **vs SPY** gives the total return difference in percentage points. **M12–24** compares the average daily close after month 12 through month 24 with the entry price, excluding cash. **DD** measures the worst fall from a running closing high, starting at entry. Returns, spreads and drawdowns are medians, averaging the middle pair for even counts. The range gives both extremes. A dash indicates missing evidence or a single start with no range.

**Clear** counts returns reaching the compounded hurdle, +32.2% at two years on the stored one-decimal basis. **Beat** requires strictly positive excess. **Held** applies the saved check. CHEAP needs either success, RICH must miss the hurdle and strictly lag SPY, and FAIR must finish within 15 points of SPY inclusive. The return and excess fields round separately. Each period below shows the same weeks grouped first by state and annual tier, then by successive runs of the reported quarter and annual earnings per share (EPS) used for valuation. Links open the first observation of each run within that period.

| Start | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 105 | +18.0 | -30.9 to +47.3 | -6.8 | +3.0 | -26.2 | 18 | 33 | 56 |
| 2010–2013 | 209 | 209 | +25.3 | -5.5 to +63.2 | -13.8 | +13.8 | -14.0 | 64 | 73 | 179 |
| 2014–2017 | 208 | 208 | +16.3 | -24.5 to +41.0 | -11.3 | -0.2 | -24.4 | 20 | 82 | 122 |
| 2018–2021 | 209 | 209 | -2.4 | -30.5 to +20.1 | -24.5 | -12.3 | -33.1 | 0 | 8 | 150 |
| 2022–2026 | 258 | 155 | +39.6 | -8.9 to +121.6 | -5.4 | +17.3 | -30.9 | 91 | 70 | 106 |
| All | 989 | 886 | +12.5 | -30.9 to +121.6 | -12.9 | +0.3 | -25.7 | 193 | 266 | 613 |
| CHEAP | 337 | 297 | +30.5 | -25.2 to +121.6 | -6.5 | +9.9 | -26.2 | 136 | 128 | 166 |
| FAIR | 94 | 88 | +30.4 | -23.3 to +54.7 | -10.3 | +16.1 | -14.4 | 33 | 41 | 44 |
| RICH | 558 | 501 | +4.6 | -30.9 to +41.0 | -18.0 | -4.5 | -29.7 | 24 | 97 | 403 |

### How much did the state add?

| State | 2y | Both | Hurdle only | SPY only | Neither | TR < 0 | M12–24 < 0 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 297 | 98 | 38 | 30 | 131 | 44 | 106 |
| FAIR | 88 | 21 | 12 | 20 | 35 | 2 | 8 |
| RICH | 501 | 23 | 1 | 74 | 403 | 185 | 319 |
| All | 886 | 142 | 51 | 124 | 569 | 231 | 433 |

A constant RICH label would have passed on 568 starts. The actual calls passed on 599. The final period more than accounted for that 31-call advantage. Through 2021 the scores were 505 for constant RICH and 496 for the model. From 2022 they were 63 and 103 respectively. This comparison measures the effect of the scoring convention in a sample where T usually lagged SPY. It does not measure portfolio returns.

A successful warning could still mean a profit. Of 412 RICH successes, 230 had positive total returns. Across all states, 187 two-year closing prices were below entry even though cash took the return above zero. The distinction between total return and price is particularly important for AT&T.

### Cash and the WarnerMedia distribution

The [April 8, 2022 announcement](https://www.sec.gov/Archives/edgar/data/732717/000119312522101751/d315217dex991.htm) gave holders 0.241917 Warner Bros. Discovery shares per AT&T share. Trading began April 11. The 104 completed two-year paths starting from April 17, 2020 through April 8, 2022 cross that event. They use Yahoo’s 1.324 adjustment, equivalent to converting the distribution into additional T exposure. There is no separate WBD holding or second credit for it. In this group every M12–24 reading was negative, even though 90 endpoints landed closest to BASE. A holder who kept both securities would have a different path.

The [scoring routine](../../../retro/retro_tool.py) uses AT&T’s declared quarterly amounts on Yahoo’s ex-dates. Before the separation, Yahoo supplied original dollars beside distribution-adjusted prices. Dividing the cash by 1.324 first lets the routine express both series on the entry share basis. After separation it preserves the full $0.2775 quarterly rate. For example, [January 4, 2008](2008-01-04/outcome.json) earned four payments each of $0.40 and $0.41, or $3.24. Scaling the original cash again gives $4.29. Using raw vendor cash throughout would change 43 verdicts. The median overstatement per start is 3.5 percentage points. The overall median two-year return falls from 15.9% to 12.5% after correction. The tables use the corrected cash throughout.

### What the price scenarios measured

BEAR pairs the worst eligible annual EPS change, capped at zero growth, with the tenth percentile of AT&T’s own P/E. BASE combines revenue growth and historical changes in diluted share count at the median multiple. A qualifying annual sales outlook takes precedence over quarterly growth. BULL uses long-run earnings growth and the 75th percentile. XBULL uses the best two-year earnings run and the 90th percentile. The two upside cases each take at least the preceding case’s growth. The nearest projected price gets the landing, even outside the range. **Below all** and **Above all** count those extremes.

The **EPP** floor multiplies the carried EPS by the median of calendar-year P/E lows, rounded down to a whole multiple. **Fell through** counts a subsequent close strictly below that fixed estimate among starts at or above it. A low P/E from an earlier business mix can still be a high multiple for the remaining company.

| Start | 2y | BEAR | BASE | BULL | XBULL | Below all | Above all | Below EPP at entry | Fell through |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 27 | 78 | 0 | 0 | 0 | 0 | 65 | 40/40 |
| 2010–2013 | 209 | 0 | 62 | 147 | 0 | 0 | 0 | 19 | 14/190 |
| 2014–2017 | 208 | 21 | 59 | 120 | 8 | 0 | 0 | 0 | 5/208 |
| 2018–2021 | 209 | 67 | 102 | 34 | 6 | 8 | 0 | 30 | 123/179 |
| 2022–2026 | 155 | 23 | 131 | 1 | 0 | 0 | 0 | 140 | 15/15 |
| All | 886 | 138 | 432 | 302 | 14 | 8 | 0 | 254 | 197/632 |

Eight closes fell below every projection, all from late 2019 starts. The 46 above every projection came from 2011 and 2012. Of 302 CHEAP starts, 252 already traded below EPP. Of the remaining 50, another 37 crossed below it. A modeled floor offered little information about how far prices could subsequently fall.

## 2008–2009 · A merger in the growth rate

**The first 16 entries were all CHEAP, all lost money and all lagged SPY.** The [opening report](2008-01-04/report.txt) contains the clue. AT&T showed 92.7% revenue growth in Q3 FY2007. Including BellSouth and Cingular on both sides gave 3.2%. Carrying the reported increase into EPS growth produced 91.2% a year and a $121.62 BASE on a $40.89 stock. The same report’s operating calculation put BULL earnings at $2.37 against the scenario’s $6.91. That discrepancy was visible before the [22.2% loss](2008-01-04/outcome.json).

All eight standard robustness cases still said CHEAP. Substituting only AT&T’s combined-company growth for the forward input takes BASE to $34.50 and changes the call to RICH. The corresponding Q4 comparison was 91.0% versus 2.9%. Across both releases, the substitution changes all 16 states and all 16 tiers. A standard stress to the exit multiple left the source of the earnings error intact.

Compare [April 18](2008-04-18/analysis.json) with [April 23](2008-04-23/analysis.json). Earnings stayed at $1.94 and the price rose $1.02. Q1 growth of 6.1% brought BASE down from $117.84 to $34.35. The call switched to RICH. The two-year losses were similar at [22.1%](2008-04-18/outcome.json) and [23.4%](2008-04-23/outcome.json). The second warning held. Every one of the period’s 40 entries at or above EPP later traded below it.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 105 | +18.0 | -30.9 to +47.3 | -6.8 | +3.0 | -26.2 | 18 | 33 | 56 |
| CHEAP | 81 | 81 | +23.2 | -25.2 to +47.3 | -8.9 | +6.4 | -15.6 | 18 | 23 | 40 |
| FAIR | 4 | 4 | +4.8 | -3.9 to +11.1 | +6.2 | -13.6 | -28.1 | 0 | 3 | 3 |
| RICH | 20 | 20 | -14.9 | -30.9 to -1.3 | -3.5 | -20.7 | -34.9 | 0 | 7 | 13 |
| 2008 · CHEAP · BUY | 20 | 20 | -19.8 | -25.2 to +40.7 | -8.9 | -29.2 | -46.4 | 1 | 1 | 1 |
| 2008 · RICH · AVOID | 20 | 20 | -14.9 | -30.9 to -1.3 | -3.5 | -20.7 | -34.9 | 0 | 7 | 13 |
| 2008 · FAIR · WATCHLIST | 3 | 3 | +3.4 | -3.9 to +6.3 | +7.5 | -14.2 | -28.6 | 0 | 3 | 3 |
| 2008 · CHEAP · ACCUMULATE | 5 | 5 | +16.4 | +14.2 to +20.7 | -14.8 | -4.2 | -27.6 | 0 | 1 | 1 |
| 2008 · CHEAP · WATCHLIST | 4 | 4 | +13.7 | +9.4 to +15.7 | -30.5 | -5.7 | -26.9 | 0 | 0 | 0 |
| 2009 · FAIR · WATCHLIST | 1 | 1 | +11.1 | — | -28.9 | -9.4 | -26.2 | 0 | 0 | 0 |
| 2009 · CHEAP · ACCUMULATE | 6 | 6 | +19.2 | +15.8 to +21.2 | -0.6 | +4.7 | -15.6 | 0 | 3 | 3 |
| 2009 · CHEAP · BUY | 46 | 46 | +26.6 | +14.2 to +47.3 | -7.7 | +12.2 | -15.6 | 17 | 18 | 35 |

**In 2009 no CHEAP entry passed both tests.** All 52 CHEAP entries gained money. Seventeen reached the hurdle, 21 beat SPY and 38 passed, so no start managed both. The [March 6 entry](2009-03-06/outcome.json) gained 38.4% while trailing SPY by 60.2 points. The [October 23 entry](2009-10-23/outcome.json) gained just 26.4% yet beat SPY by 7.4 points. Both used $2.16 of FY2008 EPS and a $32.40 floor. The benchmark recovery mattered as much to the verdict as the stock’s own recovery.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2008-01-04](2008-01-04/analysis.json) · Q3 FY2007 · FY2006 $1.89 | 3 | 3 | -20.9 | -22.2 to -19.6 | -6.2 | -33.0 | -46.4 | 0 | 0 | 0 |
| [2008-01-25](2008-01-25/analysis.json) · Q4 FY2007 · FY2007 $1.94 | 13 | 13 | -20.3 | -25.2 to -17.6 | -10.4 | -30.0 | -46.4 | 0 | 0 | 0 |
| [2008-04-23](2008-04-23/analysis.json) · Q1 FY2008 · FY2007 $1.94 | 13 | 13 | -23.4 | -30.9 to -12.9 | -9.7 | -32.3 | -43.2 | 0 | 1 | 12 |
| [2008-07-24](2008-07-24/analysis.json) · Q2 FY2008 · FY2007 $1.94 | 13 | 13 | -2.4 | -9.0 to +40.7 | +6.2 | -16.2 | -33.3 | 1 | 11 | 6 |
| [2008-10-23](2008-10-23/analysis.json) · Q3 FY2008 · FY2007 $1.94 | 14 | 14 | +17.6 | +9.4 to +25.9 | -29.6 | -3.2 | -26.9 | 0 | 0 | 0 |
| [2009-01-29](2009-01-29/analysis.json) · Q4 FY2008 · FY2008 $2.16 | 12 | 12 | +30.8 | +20.1 to +38.4 | -39.6 | +8.0 | -15.6 | 3 | 0 | 3 |
| [2009-04-23](2009-04-23/analysis.json) · Q1 FY2009 · FY2008 $2.16 | 13 | 13 | +39.8 | +32.6 to +47.3 | -9.3 | +15.0 | -15.6 | 13 | 0 | 13 |
| [2009-07-24](2009-07-24/analysis.json) · Q2 FY2009 · FY2008 $2.16 | 13 | 13 | +23.7 | +15.8 to +32.4 | +3.0 | +12.4 | -15.6 | 1 | 11 | 12 |
| [2009-10-23](2009-10-23/analysis.json) · Q3 FY2009 · FY2008 $2.16 | 11 | 11 | +20.0 | +14.2 to +29.1 | +3.3 | +8.7 | -15.6 | 0 | 10 | 10 |

## 2010–2013 · The pension recast shortened the history

**Every 2010 start beat SPY.** A 60-cent price difference shows how FAIR could fail even then. On [July 30](2010-07-30/analysis.json) and [August 6](2010-08-06/analysis.json) the proxy was 2.50, the floor $25.44 and all four scenarios were identical. A move from $25.94 to $26.54 took the downside-to-upside ratio from 0.81 to 0.90, across the 0.85 CHEAP threshold for this pair. The tier stayed ACCUMULATE. The first call passed with [27.2 points of excess](2010-07-30/outcome.json). The second, now FAIR, failed because the [26.0-point gain over SPY](2010-08-06/outcome.json) was too large.

**In January 2011 the price fell and the stock became RICH.** Between [January 7](2011-01-07/analysis.json) and [January 14](2011-01-14/report.txt), the pension recast turned FY2008 into a loss. The earnings history shrank to FY2009 alone. The anchor slipped seven cents to $2.05, while the P/E window contracted from ten years to two. With no annual earnings change left to measure, the four prices compressed from $16.18–59.74 to $24.39–26.83. The [exit at $34.02](2011-01-14/outcome.json) exceeded them all.

The [January 28 model](2011-01-28/analysis.json) incorporated the previous day’s release, with FY2009 and FY2010 earnings of $2.07 and $2.29 excluding significant items. A 0.30 downside-to-upside ratio earned BUY. The adjusted score fell 1.44 short of the required score, enough for RICH. Thirty starts in 2011 shared that pairing, and only nine RICH checks passed. Another oddity lasted 14 weeks from [October 21](2011-10-21/report.txt). The short earnings series had no decline, so BEAR assumed flat earnings. The longer share history still contained considerable dilution. BASE assumed a 6.3% annual decline on October 21, putting its $24.72 below BEAR at $25.42.

**The lower price mattered to the tier twice.** At the [October 28 close](2011-10-28/report.txt) of $29.74, the $25.42 BEAR and $35.56 BULL prices gave $4.32 of downside against $5.82 of upside. Using the lower $24.92 BASE price put $4.82 at risk and raised Ratio B from 0.74 to 0.83, enough to move BUY to ACCUMULATE. [January 6, 2012](2012-01-06/report.txt) was the other switch, from 0.72 to 0.81. All 14 starts remained RICH under this check and all lagged SPY. These weeks share one set of Q3 results.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2010–2013 | 209 | 209 | +25.3 | -5.5 to +63.2 | -13.8 | +13.8 | -14.0 | 64 | 73 | 179 |
| CHEAP | 33 | 33 | +37.5 | +22.1 to +63.2 | +14.9 | +18.7 | -14.0 | 27 | 33 | 33 |
| FAIR | 51 | 51 | +34.7 | +25.3 to +54.7 | +10.1 | +20.2 | -14.0 | 33 | 31 | 30 |
| RICH | 125 | 125 | +9.4 | -5.5 to +36.2 | -23.4 | -0.3 | -18.1 | 4 | 9 | 116 |
| 2010 · CHEAP · BUY | 25 | 25 | +39.5 | +22.1 to +63.2 | +17.5 | +18.7 | -14.0 | 21 | 25 | 25 |
| 2010 · CHEAP · ACCUMULATE | 5 | 5 | +33.7 | +28.9 to +57.6 | +9.1 | +13.8 | -14.0 | 3 | 5 | 5 |
| 2010 · FAIR · ACCUMULATE | 5 | 5 | +52.6 | +46.1 to +54.7 | +15.5 | +17.0 | -14.0 | 5 | 5 | 2 |
| 2010 · FAIR · WATCHLIST | 17 | 17 | +33.6 | +25.3 to +46.9 | +11.3 | +15.6 | -14.0 | 9 | 17 | 16 |
| 2011 · FAIR · WATCHLIST | 27 | 27 | +33.2 | +28.5 to +42.3 | -12.9 | +22.8 | -14.6 | 17 | 7 | 12 |
| 2011 · CHEAP · BUY | 1 | 1 | +36.9 | — | +14.9 | +24.1 | -14.0 | 1 | 1 | 1 |
| 2011 · CHEAP · ACCUMULATE | 2 | 2 | +38.0 | +37.5 to +38.5 | +20.4 | +22.5 | -14.0 | 2 | 2 | 2 |
| 2011 · FAIR · ACCUMULATE | 2 | 2 | +36.0 | +36.0 to +36.0 | +18.2 | +20.6 | -14.0 | 2 | 2 | 0 |
| 2011 · RICH · AVOID | 20 | 20 | +29.0 | +22.5 to +36.2 | -1.1 | +15.4 | -13.6 | 4 | 9 | 11 |
| 2012 · RICH · AVOID | 52 | 52 | +13.4 | +1.6 to +28.5 | -36.8 | +2.4 | -18.3 | 0 | 0 | 52 |
| 2013 · RICH · AVOID | 53 | 53 | +7.1 | -5.5 to +12.4 | -22.0 | -3.3 | -13.4 | 0 | 0 | 53 |

**All 105 warnings in 2012–13 held.** Thirty-two 2012 exits still exceeded every projected price. On [July 25, 2012](2012-07-25/analysis.json) even XBULL at $33.46 was below the $35.33 close. The [exit](2012-07-25/outcome.json) was $35.54. With $3.62 cash that meant +10.8%, trailing SPY by 41.9 points. Crossing the highest scenario required very little appreciation.

On [April 25, 2013](2013-04-25/report.txt) AT&T projected annual sales growth **above** 2% on a $126.412 billion base excluding Advertising Solutions. The latest quarter showed a 1.5% decline. Even with the outlook, historical share growth reduced BASE earnings growth to −4.0%. Holding shares constant lifts BASE from $28.12 to $31.68 and leaves RICH unchanged at $37.28. The [exit at $34.01](2013-04-25/outcome.json) left a $3.27 price loss. Dividends of $3.68 more than covered it, producing a 1.1% total return. In 45 of 53 starts the average year-two price was underwater.

**How sensitive was the call to that lower bound?** AT&T supplied no midpoint. Replacing the 2% assumption with the latest quarter’s growth cuts April 25 BASE from $28.12 to $26.14. A second lower bound arrived in April 2014, when AT&T raised its 2–3% range to at least 4%. Retaining the January range instead lowers [April 24](2014-04-24/report.txt) BASE from $32.70 to $31.76. Ignoring just these open-ended updates changes BASE on all 59 affected starts, 53 under FY2013 guidance and six under FY2014. Every price state and legacy tier survives.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2010-01-08](2010-01-08/analysis.json) · Q3 FY2009 · FY2008 $2.16 | 3 | 3 | +29.9 | +22.1 to +33.6 | +8.4 | +14.0 | -14.0 | 1 | 3 | 3 |
| [2010-01-29](2010-01-29/analysis.json) · Q4 FY2009 · FY2009 $2.12 | 12 | 12 | +33.0 | +28.5 to +37.7 | +8.2 | +16.1 | -14.0 | 9 | 12 | 12 |
| [2010-04-22](2010-04-22/analysis.json) · Q1 FY2010 · FY2009 $2.12 | 13 | 13 | +52.8 | +30.6 to +63.2 | +25.7 | +20.9 | -14.0 | 12 | 13 | 13 |
| [2010-07-23](2010-07-23/analysis.json) · Q2 FY2010 · FY2009 $2.12 | 13 | 13 | +46.9 | +36.6 to +57.6 | +14.5 | +15.6 | -14.0 | 13 | 13 | 9 |
| [2010-10-22](2010-10-22/analysis.json) · Q3 FY2010 · FY2009 $2.12 | 12 | 12 | +31.4 | +25.3 to +36.9 | +10.9 | +16.2 | -14.0 | 4 | 12 | 12 |
| [2011-01-14](2011-01-14/analysis.json) · Q3 FY2010 · FY2009 $2.05 | 2 | 2 | +31.2 | +30.4 to +32.0 | +12.2 | +19.9 | -14.0 | 0 | 2 | 2 |
| [2011-01-28](2011-01-28/analysis.json) · Q4 FY2010 · FY2010 $2.29 | 12 | 12 | +37.2 | +33.1 to +42.3 | +16.7 | +21.6 | -14.0 | 12 | 12 | 3 |
| [2011-04-21](2011-04-21/analysis.json) · Q1 FY2011 · FY2010 $2.29 | 13 | 13 | +29.0 | +22.5 to +36.2 | -0.8 | +15.4 | -13.6 | 1 | 6 | 7 |
| [2011-07-22](2011-07-22/analysis.json) · Q2 FY2011 · FY2010 $2.29 | 13 | 13 | +33.2 | +28.5 to +36.3 | -14.8 | +24.1 | -14.2 | 7 | 0 | 7 |
| [2011-10-21](2011-10-21/analysis.json) · Q3 FY2011 · FY2010 $2.29 | 14 | 14 | +31.4 | +22.2 to +42.0 | -17.9 | +20.5 | -15.1 | 5 | 0 | 9 |
| [2012-01-27](2012-01-27/analysis.json) · Q4 FY2011 · FY2011 $2.20 | 13 | 13 | +20.7 | +14.2 to +28.5 | -17.2 | +14.0 | -18.3 | 0 | 0 | 13 |
| [2012-04-25](2012-04-25/analysis.json) · Q1 FY2012 · FY2011 $2.20 | 13 | 13 | +12.8 | +8.2 to +20.0 | -38.5 | +0.2 | -18.3 | 0 | 0 | 13 |
| [2012-07-25](2012-07-25/analysis.json) · Q2 FY2012 · FY2011 $2.20 | 13 | 13 | +3.2 | +1.6 to +10.8 | -39.5 | -7.0 | -18.3 | 0 | 0 | 13 |
| [2012-10-25](2012-10-25/analysis.json) · Q3 FY2012 · FY2011 $2.20 | 13 | 13 | +11.4 | +5.3 to +19.3 | -37.4 | +1.9 | -18.3 | 0 | 0 | 13 |
| [2013-01-25](2013-01-25/analysis.json) · Q4 FY2012 · FY2012 $2.31 | 13 | 13 | +1.3 | -5.5 to +9.2 | -36.9 | -4.6 | -18.3 | 0 | 0 | 13 |
| [2013-04-25](2013-04-25/analysis.json) · Q1 FY2013 · FY2012 $2.31 | 13 | 13 | +7.1 | +0.0 to +12.4 | -25.1 | -4.1 | -12.6 | 0 | 0 | 13 |
| [2013-07-25](2013-07-25/analysis.json) · Q2 FY2013 · FY2012 $2.31 | 13 | 13 | +7.8 | +5.7 to +10.4 | -15.1 | -0.5 | -13.4 | 0 | 0 | 13 |
| [2013-10-25](2013-10-25/analysis.json) · Q3 FY2013 · FY2012 $2.31 | 11 | 11 | +6.5 | +1.7 to +9.6 | -14.2 | -3.9 | -13.4 | 0 | 0 | 11 |

## 2014–2017 · A warning that depended on the exit year

**Every 2014 warning failed at two years.** Just six of 51 starts beat SPY at one year, all 51 did at two and only 12 did at three. [July 25, 2014](2014-07-25/report.txt) illustrates the disagreement. Wireless service revenue fell 1.4% despite subscriber growth of 8.1%. The annual revenue outlook was about +5%, but dilution left BASE EPS growth at −0.2%. The stock lagged SPY by [5.5 points at one year](2014-07-25/outcome.json), led by 17.6 at two and lagged by 13.7 at three. Its gain to the average price during the second year was just 2.3%.

**DIRECTV brought another abrupt growth comparison.** Streaming entered the watch list in [August 2015](2015-08-07/analysis.json). The theme score stayed neutral. From [October 16](2015-10-16/analysis.json) to [October 23](2015-10-23/report.txt), the stock slipped nine cents to $33.74. With DIRECTV in the quarter, reported growth jumped from 1.4% to 18.6%. Domestic wireless service fell 2.1%, margin contracted 186 basis points and the proxy weakened. Yet BASE rose from $31.73 to $44.01 and RICH became CHEAP. The adjacent entries lagged SPY by [11.7](2015-10-16/outcome.json) and [11.9](2015-10-23/outcome.json) points. All eight CHEAP starts on those Q3 results, including January 8, 2016, failed.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014–2017 | 208 | 208 | +16.3 | -24.5 to +41.0 | -11.3 | -0.2 | -24.4 | 20 | 82 | 122 |
| FAIR | 21 | 21 | +21.3 | +10.8 to +29.5 | -11.9 | +13.1 | -24.4 | 0 | 7 | 11 |
| RICH | 187 | 187 | +13.1 | -24.5 to +41.0 | -10.2 | -3.1 | -24.4 | 20 | 75 | 111 |
| 2014 · RICH · AVOID | 43 | 43 | +24.4 | +10.9 to +36.9 | +10.7 | +2.3 | -13.1 | 5 | 43 | 0 |
| 2014 · FAIR · WATCHLIST | 7 | 7 | +25.8 | +19.3 to +29.5 | +15.5 | +4.9 | -13.4 | 0 | 7 | 2 |
| 2014 · RICH · WATCHLIST | 1 | 1 | +39.7 | — | +22.8 | +20.9 | -16.9 | 1 | 1 | 0 |
| 2015 · RICH · AVOID | 30 | 30 | +24.2 | +15.0 to +37.3 | +3.2 | +17.1 | -16.9 | 6 | 21 | 9 |
| 2015 · RICH · WATCHLIST | 12 | 12 | +35.3 | +21.0 to +41.0 | +18.6 | +21.7 | -16.9 | 8 | 7 | 4 |
| 2015 · FAIR · WATCHLIST | 8 | 8 | +18.3 | +11.7 to +26.0 | -12.3 | +15.6 | -24.4 | 0 | 0 | 7 |
| 2015 · FAIR · ACCUMULATE | 3 | 3 | +17.8 | +10.8 to +22.9 | -14.3 | +17.9 | -24.4 | 0 | 0 | 2 |
| 2016 · FAIR · WATCHLIST | 3 | 3 | +20.0 | +18.9 to +24.2 | -32.9 | +13.1 | -24.4 | 0 | 0 | 0 |
| 2016 · RICH · WATCHLIST | 5 | 5 | +10.4 | -1.8 to +17.4 | -35.5 | +4.0 | -24.4 | 0 | 0 | 5 |
| 2016 · RICH · AVOID | 44 | 44 | -7.7 | -24.5 to +11.4 | -41.6 | -11.6 | -29.0 | 0 | 0 | 44 |
| 2017 · RICH · AVOID | 52 | 52 | -1.9 | -19.9 to +29.1 | -26.0 | -17.7 | -30.8 | 0 | 3 | 49 |

**The 2016 warnings worked even with high growth in BASE.** The [July 22 report](2016-07-22/report.txt) used FY2015’s $2.37 of reported EPS. The issuer’s adjusted EPS of $2.71 excluded recurring amortization. Replaying the issuer-adjusted series moves AVOID to WATCHLIST and leaves the state RICH. The quarter showed 22.7% consolidated growth and a 1.3% service decline. At $43.11, downside to BEAR was 3.60 times upside to BULL. The [two-year loss](2016-07-22/outcome.json) was 18.7%. By [October 25](2016-10-25/analysis.json) reported growth had slowed to 4.6% and BASE was $33.36. All 27 RICH and AVOID starts in 2016 lost money. All 52 starts lagged SPY.

**In 2017 every average year-two price was below entry**, including 24 starts that avoided a negative total return. The [October 26 start](2017-10-26/outcome.json) gained 21.6% with $4.04 of cash and missed SPY by just half a point. It passed RICH, as did [January 27](2017-01-27/outcome.json) with a 17.5% loss. The annual median M12–24 of −17.7% captures the persistence of weakness better than the −1.9% median total return alone.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2014-01-10](2014-01-10/analysis.json) · Q3 FY2013 · FY2012 $2.31 | 3 | 3 | +12.0 | +10.9 to +16.3 | +5.3 | +0.6 | -13.4 | 0 | 3 | 0 |
| [2014-01-30](2014-01-30/analysis.json) · Q4 FY2013 · FY2013 $2.50 | 12 | 12 | +22.5 | +17.2 to +29.5 | +12.1 | +2.0 | -13.4 | 0 | 12 | 2 |
| [2014-04-24](2014-04-24/analysis.json) · Q1 FY2014 · FY2013 $2.50 | 13 | 13 | +23.1 | +17.0 to +31.8 | +10.7 | +0.1 | -13.1 | 0 | 13 | 0 |
| [2014-07-25](2014-07-25/analysis.json) · Q2 FY2014 · FY2013 $2.50 | 13 | 13 | +28.1 | +23.6 to +35.5 | +15.1 | +6.4 | -12.1 | 3 | 13 | 0 |
| [2014-10-24](2014-10-24/analysis.json) · Q3 FY2014 · FY2013 $2.50 | 14 | 14 | +28.8 | +11.2 to +39.7 | +15.1 | +14.3 | -16.9 | 7 | 14 | 0 |
| [2015-01-29](2015-01-29/analysis.json) · Q4 FY2014 · FY2014 $2.51 | 12 | 12 | +36.2 | +28.3 to +41.0 | +18.6 | +21.1 | -16.9 | 9 | 12 | 0 |
| [2015-04-24](2015-04-24/analysis.json) · Q1 FY2015 · FY2014 $2.51 | 13 | 13 | +22.2 | +15.0 to +29.0 | +2.8 | +17.1 | -16.9 | 0 | 9 | 4 |
| [2015-07-24](2015-07-24/analysis.json) · Q2 FY2015 · FY2014 $2.51 | 13 | 13 | +24.4 | +16.9 to +32.9 | -3.2 | +18.9 | -17.2 | 1 | 3 | 9 |
| [2015-10-23](2015-10-23/analysis.json) · Q3 FY2015 · FY2014 $2.51 | 14 | 14 | +19.4 | +10.8 to +26.0 | -13.6 | +15.6 | -24.4 | 0 | 0 | 9 |
| [2016-01-28](2016-01-28/analysis.json) · Q4 FY2015 · FY2015 $2.37 | 13 | 13 | +6.1 | -0.7 to +17.4 | -32.8 | -1.6 | -24.4 | 0 | 0 | 13 |
| [2016-04-28](2016-04-28/analysis.json) · Q1 FY2016 · FY2015 $2.37 | 12 | 12 | -7.5 | -17.1 to -4.3 | -44.3 | -8.6 | -27.8 | 0 | 0 | 12 |
| [2016-07-22](2016-07-22/analysis.json) · Q2 FY2016 · FY2015 $2.37 | 14 | 14 | -9.6 | -19.1 to -1.8 | -47.6 | -14.4 | -29.7 | 0 | 0 | 14 |
| [2016-10-25](2016-10-25/analysis.json) · Q3 FY2016 · FY2015 $2.37 | 13 | 13 | -15.0 | -24.5 to -5.1 | -38.0 | -16.2 | -32.4 | 0 | 0 | 13 |
| [2017-01-27](2017-01-27/analysis.json) · Q4 FY2016 · FY2016 $2.10 | 13 | 13 | -17.1 | -19.9 to -9.8 | -39.2 | -22.0 | -35.8 | 0 | 0 | 13 |
| [2017-04-27](2017-04-27/analysis.json) · Q1 FY2017 · FY2016 $2.10 | 13 | 13 | -5.9 | -13.1 to +3.8 | -28.3 | -17.8 | -30.8 | 0 | 0 | 13 |
| [2017-07-27](2017-07-27/analysis.json) · Q2 FY2017 · FY2016 $2.10 | 13 | 13 | +5.8 | -3.1 to +19.6 | -15.9 | -16.6 | -30.8 | 0 | 0 | 13 |
| [2017-10-26](2017-10-26/analysis.json) · Q3 FY2017 · FY2016 $2.10 | 10 | 10 | +17.6 | +10.6 to +29.1 | -5.5 | -7.0 | -30.2 | 0 | 3 | 7 |

## 2018–2021 · Time Warner and the stale earnings problem

**A tax benefit changed the usable denominator in 2018.** The $3.16 benefit exceeded half of FY2017’s $4.76 reported EPS. Excluding that year left FY2016’s $2.10 in place. On [February 2](2018-02-02/analysis.json) the stock at $38.07 looked RICH at 18.1 times earnings. Using all positive GAAP years changes the whole earnings and multiple history. In that replay the floor rises from $25.20 to $57.12 and XBULL from $43.79 to $955.39. The [actual close](2018-02-02/outcome.json) was $37.62 two years later.

After the Time Warner acquisition, [October 25](2018-10-25/report.txt) brought 15.3% consolidated growth against a 3.4% domestic service decline. From [October 19](2018-10-19/analysis.json), BASE rose $10.86 to $39.06, and RICH became FAIR. None of the 11 FAIR or three CHEAP starts using that quarter passed. All 14 lagged SPY.

**The next annual earnings figure amplified the signal.** On [January 31, 2019](2019-01-31/analysis.json) FY2018’s $2.85 lifted the floor to $34.20 against a $30.06 close. All 37 CHEAP entries through October 11 landed closest to BEAR. None passed. Their median return was +2.7% and their median lag 47.2 points. The January entry itself gained [9.0%](2019-01-31/outcome.json) thanks to $4.13 cash despite a $28.63 exit.

The correction to the call came late. Between [October 25](2019-10-25/analysis.json) and [October 29](2019-10-29/report.txt) reported growth swung from +15.3% to −2.5% and BASE fell from $50.55 to $35.89. The two entries lost [19.3%](2019-10-25/outcome.json) and [22.7%](2019-10-29/outcome.json). RICH held on the latter. The eight starts from November 8 through December 27 all finished below the entire range.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018–2021 | 209 | 209 | -2.4 | -30.5 to +20.1 | -24.5 | -12.3 | -33.1 | 0 | 8 | 150 |
| CHEAP | 43 | 43 | +5.0 | -19.7 to +20.1 | -45.1 | -8.6 | -33.1 | 0 | 2 | 2 |
| FAIR | 12 | 12 | +7.2 | -23.3 to +14.7 | -31.2 | +3.2 | -33.1 | 0 | 0 | 0 |
| RICH | 154 | 154 | -3.8 | -30.5 to +17.9 | -18.6 | -14.0 | -34.8 | 0 | 6 | 148 |
| 2018 · RICH · AVOID | 42 | 42 | +4.7 | -11.2 to +17.9 | -9.9 | +2.5 | -32.5 | 0 | 2 | 40 |
| 2018 · FAIR · ACCUMULATE | 6 | 6 | +7.8 | +3.1 to +14.7 | -26.6 | +5.8 | -33.1 | 0 | 0 | 0 |
| 2018 · CHEAP · ACCUMULATE | 1 | 1 | +11.5 | — | -28.5 | +8.9 | -33.1 | 0 | 0 | 0 |
| 2018 · FAIR · WATCHLIST | 1 | 1 | +5.2 | — | -30.2 | +1.9 | -33.1 | 0 | 0 | 0 |
| 2018 · CHEAP · BUY | 2 | 2 | +15.9 | +14.8 to +17.0 | -40.2 | +10.1 | -33.1 | 0 | 0 | 0 |
| 2019 · FAIR · ACCUMULATE | 5 | 5 | +7.6 | -23.3 to +10.6 | -40.5 | -0.6 | -33.1 | 0 | 0 | 0 |
| 2019 · CHEAP · BUY | 33 | 33 | +5.0 | -19.3 to +20.1 | -45.1 | -8.6 | -33.1 | 0 | 0 | 0 |
| 2019 · CHEAP · ACCUMULATE | 5 | 5 | -16.5 | -19.7 to -15.7 | -68.5 | -23.1 | -33.1 | 0 | 0 | 0 |
| 2019 · RICH · AVOID | 9 | 9 | -26.3 | -30.5 to -22.7 | -77.6 | -26.2 | -39.3 | 0 | 0 | 9 |
| 2020 · RICH · AVOID | 53 | 53 | -4.6 | -27.3 to +9.3 | -32.6 | -14.2 | -33.3 | 0 | 0 | 53 |
| 2021 · RICH · AVOID | 50 | 50 | -13.2 | -22.1 to +5.0 | -13.8 | -16.4 | -36.9 | 0 | 4 | 46 |
| 2021 · CHEAP · WATCHLIST | 2 | 2 | +9.7 | +7.8 to +11.6 | +7.4 | -4.1 | -36.9 | 0 | 2 | 2 |

**The 109 consecutive RICH calls from October 29, 2019 through November 26, 2021 included 107 successes.** All 53 starts in 2020 passed. On [March 20](2020-03-20/outcome.json) a loss of only 3.8% produced the series’ worst excess return, −103.0 points, against a 99.3% SPY gain. The [April 23 model](2020-04-23/report.txt) reflected withdrawal of the 1–2% annual growth outlook, taking quarterly growth of −4.6% into BASE. The entire year had negative M12–24 readings.

The FY2020 loss kept FY2019 EPS of $1.89 in use through 2021. Only [December 3](2021-12-03/report.txt) and [December 10](2021-12-10/analysis.json) were CHEAP that year. The 2–3% outlook excluded the DIRECTV deal. Its separate $9 billion reduction affected the sales bridge. Using the quarter’s −5.7% growth drops December 3 BASE from $27.50 to $23.18. Those two dates are the only state changes in the entire quarterly-growth replay. Both [December 3](2021-12-03/outcome.json) and [December 10](2021-12-10/outcome.json) beat SPY with modest returns and 36.9% drawdowns.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2018-01-05](2018-01-05/analysis.json) · Q3 FY2017 · FY2016 $2.10 | 4 | 4 | +13.6 | +12.5 to +15.5 | -7.0 | -8.3 | -30.1 | 0 | 0 | 4 |
| [2018-02-02](2018-02-02/analysis.json) · Q4 FY2017 · FY2016 $2.10 | 12 | 12 | +2.8 | -11.2 to +17.9 | -8.9 | -3.4 | -27.6 | 0 | 2 | 10 |
| [2018-04-27](2018-04-27/analysis.json) · Q1 FY2018 · FY2016 $2.10 | 13 | 13 | +5.8 | +3.6 to +10.3 | -9.2 | +8.8 | -32.5 | 0 | 0 | 13 |
| [2018-07-26](2018-07-26/analysis.json) · Q2 FY2018 · FY2016 $2.10 | 13 | 13 | +2.8 | -5.7 to +10.9 | -18.9 | +4.2 | -32.5 | 0 | 0 | 13 |
| [2018-10-25](2018-10-25/analysis.json) · Q3 FY2018 · FY2016 $2.10 | 14 | 14 | +8.8 | +3.1 to +17.0 | -31.2 | +5.2 | -33.1 | 0 | 0 | 0 |
| [2019-01-31](2019-01-31/analysis.json) · Q4 FY2018 · FY2018 $2.85 | 12 | 12 | +8.6 | +4.5 to +13.9 | -36.2 | -4.3 | -33.1 | 0 | 0 | 0 |
| [2019-04-25](2019-04-25/analysis.json) · Q1 FY2019 · FY2018 $2.85 | 13 | 13 | +2.7 | -3.0 to +20.1 | -47.2 | -9.0 | -33.1 | 0 | 0 | 0 |
| [2019-07-25](2019-07-25/analysis.json) · Q2 FY2019 · FY2018 $2.85 | 14 | 14 | -14.1 | -23.3 to -4.5 | -68.4 | -20.9 | -33.1 | 0 | 0 | 0 |
| [2019-10-29](2019-10-29/analysis.json) · Q3 FY2019 · FY2018 $2.85 | 13 | 13 | -25.0 | -30.5 to -18.3 | -77.5 | -27.4 | -43.2 | 0 | 0 | 13 |
| [2020-01-30](2020-01-30/analysis.json) · Q4 FY2019 · FY2019 $1.89 | 12 | 12 | -20.8 | -27.3 to +2.5 | -72.8 | -21.8 | -37.9 | 0 | 0 | 12 |
| [2020-04-23](2020-04-23/analysis.json) · Q1 FY2020 · FY2019 $1.89 | 13 | 13 | +3.0 | -3.3 to +9.3 | -31.9 | -14.0 | -33.3 | 0 | 0 | 13 |
| [2020-07-24](2020-07-24/analysis.json) · Q2 FY2020 · FY2019 $1.89 | 13 | 13 | -9.0 | -17.1 to -2.9 | -30.2 | -13.1 | -32.1 | 0 | 0 | 13 |
| [2020-10-23](2020-10-23/analysis.json) · Q3 FY2020 · FY2019 $1.89 | 14 | 14 | +0.0 | -6.6 to +4.3 | -12.1 | -15.1 | -40.6 | 0 | 0 | 14 |
| [2021-01-28](2021-01-28/analysis.json) · Q4 FY2020 · FY2019 $1.89 | 12 | 12 | -1.4 | -7.4 to +4.1 | -6.8 | -16.5 | -40.6 | 0 | 0 | 12 |
| [2021-04-23](2021-04-23/analysis.json) · Q1 FY2021 · FY2019 $1.89 | 13 | 13 | -16.7 | -20.8 to -12.4 | -21.2 | -17.4 | -33.9 | 0 | 0 | 13 |
| [2021-07-23](2021-07-23/analysis.json) · Q2 FY2021 · FY2019 $1.89 | 13 | 13 | -17.9 | -22.1 to -14.0 | -20.2 | -16.3 | -36.9 | 0 | 0 | 13 |
| [2021-10-22](2021-10-22/analysis.json) · Q3 FY2021 · FY2019 $1.89 | 11 | 11 | +0.5 | -10.1 to +11.6 | +0.1 | -10.0 | -36.9 | 0 | 6 | 7 |

## 2022–2026 · A recovery from below the estimated floor

**Three changes arrived on different dates in 2022.** The March 25 dividend declaration became usable March 28. The [April 1 report](2022-04-01/report.txt) cut annual cash from $2.08 to $1.11. The modeled conservative return fell from [80.1%](2022-03-25/analysis.json) to 70.7% while entry rose 14 cents. The state stayed CHEAP.

The [April 8](2022-04-08/analysis.json) price of $24.14 still included WarnerMedia. The first weekly close after distribution was [$19.54 on April 14](2022-04-14/report.txt). Comparing those dollars directly would omit the WBD shares. On the adjusted series the latter close was worth about $25.87 per former T share. The valuation still used consolidated FY2021 EPS of $2.76, leaving a price for the smaller company paired with the old earnings.

Then the April 18 supplement put continuing FY2021 earnings at $3.05. The [April 22 report](2022-04-22/report.txt) also had Q1 continuing sales of $29.713 billion against $35.878 billion, down 17.2%. The headline $38.105 billion and quarterly EPS still included WarnerMedia. The proxy fell from 2.60 to 1.80. The floor rose to $39.65 at a multiple of 13, even though the 2021 and 2022 P/E lows in that calculation were 7.3 and 6.4.

The conservative case deserves scrutiny here. It subtracts two points from BASE earnings growth, then sets negative results to zero. This kept earnings flat while BASE assumed a 19.5% annual contraction. At 14 times $3.05, the conservative exit was $42.70, far above BASE at $27.78. Adding 2.06 times annual cash implied a 130.5% return. The [actual close](2022-04-22/outcome.json) was $16.31 and dividends totaled $2.22, a 5.1% loss. All 13 starts on Q1 results landed at BEAR, all missed the test and ten lost money.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022–2026 | 258 | 155 | +39.6 | -8.9 to +121.6 | -5.4 | +17.3 | -30.9 | 91 | 70 | 106 |
| CHEAP | 180 | 140 | +47.0 | -7.4 to +121.6 | -0.4 | +26.4 | -30.9 | 91 | 70 | 91 |
| FAIR | 6 | 0 | — | — | — | — | — | — | — | — |
| RICH | 72 | 15 | +6.8 | -8.9 to +26.0 | -15.7 | +8.1 | -30.9 | 0 | 0 | 15 |
| 2022 · RICH · AVOID | 3 | 3 | -6.0 | -8.9 to -2.2 | -14.3 | -17.8 | -36.9 | 0 | 0 | 3 |
| 2022 · CHEAP · BUY | 49 | 49 | +11.6 | -7.4 to +58.8 | -19.9 | -9.5 | -35.3 | 13 | 1 | 13 |
| 2023 · CHEAP · BUY | 52 | 52 | +73.3 | +21.6 to +121.6 | +25.0 | +52.6 | -17.5 | 48 | 44 | 48 |
| 2024 · CHEAP · BUY | 8 | 8 | +72.7 | +54.1 to +83.0 | +27.2 | +61.0 | -22.3 | 8 | 8 | 8 |
| 2024 · CHEAP · ACCUMULATE | 19 | 19 | +59.5 | +21.5 to +82.1 | +15.0 | +54.3 | -22.3 | 16 | 15 | 16 |
| 2024 · CHEAP · WATCHLIST | 12 | 12 | +32.2 | +14.2 to +41.9 | -8.2 | +30.9 | -30.9 | 6 | 2 | 6 |
| 2024 · RICH · AVOID | 13 | 12 | +7.2 | +4.3 to +26.0 | -15.8 | +10.4 | -30.9 | 0 | 0 | 12 |
| 2025 · RICH · AVOID | 52 | 0 | — | — | — | — | — | — | — | — |
| 2026 · RICH · AVOID | 4 | 0 | — | — | — | — | — | — | — | — |
| 2026 · CHEAP · BUY | 33 | 0 | — | — | — | — | — | — | — | — |
| 2026 · CHEAP · ACCUMULATE | 7 | 0 | — | — | — | — | — | — | — | — |
| 2026 · FAIR · ACCUMULATE | 6 | 0 | — | — | — | — | — | — | — | — |

**The 2023 recovery came on old earnings.** The FY2022 loss left the [January 26 model](2023-01-26/analysis.json) using revised FY2021 EPS of $3.02. Across the 12 starts using Q2 FY2023 results, the median two-year gain was 110.2%, median excess was 64.9 points and median M12–24 was +74.0%. Each landed at BASE. The strongest start, [August 18](2023-08-18/analysis.json), illustrates the scale of that miss. An [exit at $28.92 plus $2.22 cash](2023-08-18/outcome.json) delivered 121.6%. The exit still missed BASE by $10.70. Even the best outcome needed much less earnings recovery or multiple expansion than the valuation implied.

**Wireless growth hid a weaker business elsewhere.** The [July 27, 2023 report](2023-07-27/report.txt) shows a $741 million year-over-year rise in domestic wireless service revenue. A $467 million decline across other activities and eliminations left only $274 million of consolidated growth. Operating income rose $1.45 billion, but net nonoperating items deteriorated by $1.545 billion, leaving pretax income down $95 million. The gap includes financing and other items, so a change in interest expense alone cannot be inferred. Even the apparently modest 36.8% payout ratio compared $1.11 of annualized dividends with carried FY2021 earnings of $3.02. It says little about current cash left after network spending.

**The floor caught up with the business in 2024.** From [January 19](2024-01-19/analysis.json) to [January 25](2024-01-25/analysis.json) the annual EPS input fell from $3.02 to FY2023’s $1.97. At the same 11 times earnings, EPP dropped from $33.22 to $21.67. BASE fell from $39.47 to $26.50. The two-year exits were just ten cents apart at [$23.49](2024-01-19/outcome.json) and [$23.59](2024-01-25/outcome.json), yet the landing moved from BEAR to BASE. Both returns exceeded 50%.

Subscriber counts also changed basis. The [April 25 comparison](2024-04-25/report.txt) excluded connected devices, giving 114.513 million subscribers and 3.3% growth. Comparing that count directly to the prior quarter’s 241.532 million would invent a collapse in customers. The [October 24 report](2024-10-24/report.txt) showed wireless service up 4.0% while operating expenses grew 14.8 points faster than sales. All eight completed RICH calls starting then passed, with a median 6.3% gain and 17.8-point lag.

**The remaining DIRECTV stake left the watch list in 2025.** The sale of the 70% interest closed July 2. The model waited for the July 23 release, so three more weekly dates retained the watch. The [July 24 entry](2025-07-24/analysis.json) at $27.92 lost [9.6% over one year](2025-07-24/outcome.json). Of the 50 starts in 2025 with a full year available, only [February 14](2025-02-14/outcome.json) beat SPY. All 52 calls were RICH and all remain open at two years.

**The gain on sale carried into 2026.** From [January 23](2026-01-23/analysis.json) to [January 29](2026-01-29/analysis.json) the share price rose from $23.59 to $25.13 but earnings more than doubled from $1.49 to $3.04. FY2025 included a DIRECTV gain of $0.80, below the exclusion threshold. The [issuer reconciliation](../../../retro/facts/T.json) also removed $0.21 of equity income. On reported earnings RICH became CHEAP. On the issuer-adjusted series with a $2.12 anchor the replay says RICH and values BASE at $22.88 against $35.71 in the report. The change to retail wireless in [April](2026-04-23/report.txt) brought another definition break, with 109.292 million subscribers and 0.8% growth on the matched comparison. The [December 11 snapshot](2026-12-11/analysis.json) still used $3.04 and has no six-month result.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2022-01-07](2022-01-07/analysis.json) · Q3 FY2021 · FY2019 $1.89 | 3 | 3 | -6.0 | -8.9 to -2.2 | -14.3 | -17.8 | -36.9 | 0 | 0 | 3 |
| [2022-01-27](2022-01-27/analysis.json) · Q4 FY2021 · FY2021 $2.76 | 12 | 12 | +6.9 | -5.2 to +11.6 | -11.8 | -9.9 | -36.9 | 0 | 0 | 0 |
| [2022-04-22](2022-04-22/analysis.json) · Q1 FY2022 · FY2021 $3.05 | 13 | 13 | -1.8 | -7.4 to +2.6 | -42.7 | -21.7 | -36.9 | 0 | 0 | 0 |
| [2022-07-22](2022-07-22/analysis.json) · Q2 FY2022 · FY2021 $3.05 | 13 | 13 | +28.7 | +12.5 to +58.8 | -10.5 | -0.9 | -34.1 | 6 | 1 | 6 |
| [2022-10-21](2022-10-21/analysis.json) · Q3 FY2022 · FY2021 $3.05 | 14 | 14 | +32.1 | +21.6 to +39.6 | -22.8 | -0.9 | -34.1 | 7 | 0 | 7 |
| [2023-01-26](2023-01-26/analysis.json) · Q4 FY2022 · FY2021 $3.02 | 12 | 12 | +49.0 | +24.7 to +60.2 | +9.8 | +8.4 | -32.6 | 11 | 7 | 11 |
| [2023-04-21](2023-04-21/analysis.json) · Q1 FY2023 · FY2021 $3.02 | 14 | 14 | +89.9 | +56.7 to +102.6 | +48.9 | +46.4 | -16.6 | 14 | 14 | 14 |
| [2023-07-27](2023-07-27/analysis.json) · Q2 FY2023 · FY2021 $3.02 | 12 | 12 | +110.2 | +92.5 to +121.6 | +64.9 | +74.0 | -10.8 | 12 | 12 | 12 |
| [2023-10-20](2023-10-20/analysis.json) · Q3 FY2023 · FY2021 $3.02 | 14 | 14 | +63.9 | +54.1 to +87.2 | +13.0 | +61.2 | -17.5 | 14 | 14 | 14 |
| [2024-01-25](2024-01-25/analysis.json) · Q4 FY2023 · FY2023 $1.97 | 13 | 13 | +75.8 | +50.2 to +83.0 | +42.8 | +58.1 | -22.3 | 13 | 13 | 13 |
| [2024-04-25](2024-04-25/analysis.json) · Q1 FY2024 · FY2023 $1.97 | 13 | 13 | +46.3 | +21.5 to +71.4 | +2.1 | +47.3 | -23.2 | 8 | 7 | 8 |
| [2024-07-25](2024-07-25/analysis.json) · Q2 FY2024 · FY2023 $1.97 | 13 | 13 | +31.5 | +14.2 to +41.9 | -11.4 | +21.4 | -30.9 | 6 | 2 | 9 |
| [2024-10-24](2024-10-24/analysis.json) · Q3 FY2024 · FY2023 $1.97 | 14 | 9 | +6.8 | +4.3 to +13.6 | -17.0 | +8.1 | -30.9 | 0 | 0 | 9 |
| [2025-01-28](2025-01-28/analysis.json) · Q4 FY2024 · FY2024 $1.49 | 12 | 0 | — | — | — | — | — | — | — | — |
| [2025-04-24](2025-04-24/analysis.json) · Q1 FY2025 · FY2024 $1.49 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2025-07-24](2025-07-24/analysis.json) · Q2 FY2025 · FY2024 $1.49 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2025-10-23](2025-10-23/analysis.json) · Q3 FY2025 · FY2024 $1.49 | 14 | 0 | — | — | — | — | — | — | — | — |
| [2026-01-29](2026-01-29/analysis.json) · Q4 FY2025 · FY2025 $3.04 | 12 | 0 | — | — | — | — | — | — | — | — |
| [2026-04-23](2026-04-23/analysis.json) · Q1 FY2026 · FY2025 $3.04 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2026-07-23](2026-07-23/analysis.json) · Q2 FY2026 · FY2025 $3.04 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2026-10-22](2026-10-22/analysis.json) · Q3 FY2026 · FY2025 $3.04 | 8 | 0 | — | — | — | — | — | — | — | — |

## Which assumptions changed the classification?

The [independent replays](../../../retro/generators/t/sensitivity.py) vary one assumption at a time across all 989 starts, including those still open. Positive GAAP earnings changed 329 states and 355 legacy tiers. Accepting issuer adjustments even when they exclude recurring items changed 226 states and 333 tiers. The direction depended on the year. In 2020 the latter test turned 52 RICH starts into CHEAP. In 2026 it turned 43 CHEAP starts into RICH.

A five-year P/E window changed 103 states. Leaving the distribution adjustment in earlier prices when calculating historical P/E after separation changed 64. All 64 came in 2024 or 2026. The distinction already affected the April 14, 2022 floor, lowering it from $35.88 to $27.60 without changing CHEAP. By January 25, 2024 it lowered EPP from $21.67 to $15.76, moving the $17.18 stock from CHEAP to FAIR. Restoring historical trading prices avoids applying a distribution adjustment to prices alone. It cannot make the businesses comparable.

Flat share counts changed 35 states and 83 tiers. Setting all five operating signals to their BEAR or XBULL levels changed 195 or 143 states respectively. Dropping modeled cash changed no state or tier. That last result concerns the classification alone. The cash actually collected was often enough to change the sign of a return. These checks measure dependence on inputs and supply no basis for choosing an earnings definition by its historical score.

## Which results are still open?

Market observations end December 18, 2026. The house clock caps target days at 30, or 28 in February, then takes the last available close on or before the target. Using exact calendar anniversaries changes six two-year exit dates and no verdicts. The sample changes with the horizon.

| Horizon | First start | Last start | N | TR % | vs SPY pp | Clear | Beat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 6m | 2008-01-04 | 2026-06-18 | 964 | +1.8 | -4.8 | 342 | 357 |
| 1y | 2008-01-04 | 2025-12-19 | 938 | +4.8 | -5.8 | 265 | 383 |
| 2y | 2008-01-04 | 2024-12-20 | 886 | +12.5 | -12.9 | 193 | 266 |
| 3y | 2008-01-04 | 2023-12-22 | 834 | +19.0 | -26.8 | 138 | 160 |

The 104 starts after December 13, 2024 appear once each below at their longest completed horizon. Partial paths do not enter any two-year score. Even among the 21 CHEAP starts with six months available as their longest horizon, only three beat SPY. The median lag was 19.9 points.

| Longest horizon · state | First start | Last start | N | TR % | vs SPY pp | Clear | Beat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1y · RICH | 2024-12-27 | 2025-12-19 | 52 | -6.5 | -24.3 | 2 | 1 |
| 6m · CHEAP | 2026-01-29 | 2026-06-18 | 21 | -8.4 | -19.9 | 1 | 3 |
| 6m · RICH | 2025-12-26 | 2026-01-23 | 5 | -5.6 | -13.1 | 0 | 0 |
| None · CHEAP | 2026-06-26 | 2026-12-11 | 19 | — | — | — | — |
| None · FAIR | 2026-08-21 | 2026-09-25 | 6 | — | — | — | — |

## How much independent evidence is there?

Start with the first observation of each indicated year. Take the next entry strictly after the prior two-year exit and repeat. Each row has disjoint holding periods. The rows overlap each other. In both, the median change to the average year-two price was within half a point of zero.

| First year | Entry dates | N | TR % | vs SPY pp | M12–24 % | Held |
| --- | --- | --- | --- | --- | --- | --- |
| 2008 | 2008-01-04, 2010-01-08, 2012-01-13, 2014-01-17, 2016-01-22, 2018-01-26, 2020-01-30, 2022-02-04, 2024-02-09 | 9 | +12.5 | -5.8 | +0.4 | 5 |
| 2009 | 2009-01-02, 2011-01-07, 2013-01-11, 2015-01-16, 2017-01-20, 2019-01-25, 2021-01-28, 2023-02-03 | 8 | +9.8 | -21.9 | -0.5 | 5 |

Taking only the first observation on each reported quarter preserves the weekly ordering of CHEAP and RICH median returns. Of 25 completed CHEAP starts under that rule, 11 belong to the single run beginning January 27, 2022. They account for seven of the ten hurdle successes.

| First start per print | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 29 | 25 | +28.5 | -22.2 to +108.3 | -5.8 | +8.6 | -26.2 | 11 | 10 | 14 |
| FAIR | 5 | 5 | +19.3 | +6.5 to +36.9 | -11.9 | +16.2 | -15.1 | 2 | 2 | 4 |
| RICH | 43 | 39 | +4.8 | -23.4 to +39.0 | -17.0 | -3.7 | -28.3 | 2 | 6 | 33 |
| All | 77 | 69 | +12.9 | -23.4 to +108.3 | -12.6 | +1.6 | -26.2 | 15 | 18 | 51 |

**Did wireless service growth alone distinguish the recovery?** Use the first weekly entry for each quarter with a completed return. Set aside the two FY2007 quarters whose group comparisons predate full consolidation of Cingular. For each of the remaining 67, compare domestic service dollars and consolidated sales with the prior-year columns available at entry. The [filing ledger](../../../retro/facts/T.json) supplies both figures, including revisions public by that date.

- Both rose in 27 quarters. Median two-year return was +24.7% and 11 beat SPY.
- Service rose while group revenue fell in 19. Median return was +8.7% and only three beat SPY.
- Service fell while group revenue rose in 12. Four beat SPY and just one cleared the hurdle.
- Both fell in nine. All nine calls were RICH. Median return was −3.1% and none beat SPY.

The last group runs from [January 2017](2017-01-27/report.txt) through [October 2020](2020-10-23/report.txt), so sector conditions and entry prices could explain the pattern. All 12 completed first entries from 2022 onward showed service growth, from a [25.5-point lag](2022-04-22/outcome.json) to a [64.4-point lead](2023-07-27/outcome.json) and back to a [29.5-point lag](2024-10-24/outcome.json). The sign of service growth could not distinguish those opportunities.

Taking only the first week in each price state removes this repetition. A change of quarter, earnings anchor or legacy tier alone never resets the count. The opening week of the archive counts once. These observations can still overlap.

| First start per state run | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 14 | 12 | +12.8 | -22.2 to +37.5 | -15.8 | +0.5 | -33.1 | 2 | 4 | 4 |
| FAIR | 15 | 14 | +13.6 | -23.3 to +54.7 | -4.5 | +5.9 | -22.5 | 5 | 6 | 6 |
| RICH | 11 | 11 | +17.4 | -23.4 to +33.1 | -11.5 | +7.8 | -30.9 | 1 | 4 | 7 |
| All | 40 | 37 | +14.2 | -23.4 to +54.7 | -10.3 | +2.2 | -30.9 | 8 | 14 | 17 |

The two successful CHEAP first entries were [October 3, 2008](2008-10-03/outcome.json) and [December 3, 2021](2021-12-03/outcome.json). They gained 14.2% and 7.8% respectively. Four of the 14 starts came from moves in and out of CHEAP on the same Q3 FY2015 results. Even counting state changes gives considerable weight to a single acquisition.

A useful test on other carriers would separate the first week below the estimated floor from later weeks that use new continuing earnings. Record whether the price ever recovers the original floor, how much the floor itself moves at the next annual release and whether the stock beats its benchmark. AT&T’s 2023 experience shows why a profitable holding period alone cannot validate a valuation floor.

### Reproduction

Run these commands from the repository root. The [table generator](../../../retro/tools/extended_findings.py) reads saved models, analyses and corrected outcomes. Use the original market cache for the last two commands. The [audit notes](../../../retro/extended_checks.md) document the price sources, cash adjustment and independent path checks.

```sh
python3 retro/tools/extended_findings.py T
python3 retro/tools/extended_findings.py T --check
python3 retro/tools/extended_findings.py T --rows
python3 retro/tools/extended_review.py T sensitivity --cache retro/.cache --details
python3 retro/tools/extended_labels.py T --cache retro/.cache
```

All selections, comparisons and proposed tests here are hindsight. Keep them separate from the dated facts and frozen models.
