# Verizon Communications (VZ) retrospective findings, 2008–2026

> **Note (Claude review, 2026-12-21).** The tables below were recomputed after that review changed metrics on some dates ([summary](../../../retro/six_ticker_review.md)). The prose was written for the earlier series and may quote figures that no longer match the tables.

**Hindsight only.** Verizon's lowest modeled price was above the stock on [October 8, 2021](2021-10-08/analysis.json). Even BEAR projected $53.46 against a $53.24 close. Two years later the stock closed at $30.85, a [32.3% loss including dividends](2021-10-08/outcome.json). That exit was itself a [weekly valuation on October 6, 2023](2023-10-06/analysis.json). Again every scenario was above the stock. This time the gain was [49.6%](2023-10-06/outcome.json). Both dates read CHEAP under every sensitivity test below. Even when those assumptions led to the same call, the outcome depended on how much investors would pay for a dollar of Verizon earnings.

Of 93 completed CHEAP starts in 2008–10, 87 met the house test and 59 beat SPY. Of 200 in 2019–22, three met the test and none beat SPY. Across the whole record, RICH had the higher median two-year total return, +21.1% against +14.2% for CHEAP. The long stretches spent in each state make that difference sensitive to which years and weeks count.

## Did switching between labels add value?

[The two-year comparisons](DIAGNOSTICS.md) show how much depends on the start date. From 2018 through 2021 an unconditional RICH label would have passed on 181 of 209 starts. The actual calls passed on 48. In 2008–09, RICH alone passed on just 17 of 105 against 86 for the model. Verizon’s long period of weak relative returns made a persistently negative view hard to beat across the full sample.

Entry price had a stronger inverse relationship with two-year total return (Spearman −0.752) than the operating score (−0.256). Ratio B even changed sign, from −0.889 in 2010–13 to +0.746 in 2018–21. In that later period higher downside relative to modeled upside went with **higher** subsequent returns. This is a reason to question the estimated upside.

A five-year P/E history improved the weekly pass count from 364 to 400. The entire net gain depended on 2018–21, when the shorter history gained 82 calls and lost 14. Across the 68 entries that began a new run of the original price label it **lost seven** on balance, 23 passes against 30. A strategy that initiates a position once per run would have experienced very different evidence.

## Reading the record

The [weekly series](SERIES.md) covers all 989 eligible weeks from January 4, 2008 through December 11, 2026. The house takes the week's last session, moving to the first trading day after earnings when available in that week. The [filing guide](../../../retro/generators/vz/README.md) explains the [dated evidence](../../../retro/facts/VZ.json), including disclosure times, pension adjustments and changes in ownership. An EDGAR acceptance at or after 4 p.m. New York time rolls to the next session. Dividend declarations have dates without intraday times. Replaying all 989 models with later facts and quotes removed reproduced the frozen files.

**All** counts weekly starts. **2y** counts completed horizons through the December 13, 2024 start. Performance columns use those completed observations and show medians except for the range and counts. A dash marks an unavailable result or a single observation’s range. Each period has a breakdown by state, then by year, state and legacy tier. The next table groups consecutive starts sharing a reported quarter and displayed EPS anchor, split at period boundaries. The links open the first analysis in each group. Other inputs can move during the group. These are several views of the same entries.

**TR** includes ex-date cash after entry through exit without reinvestment. **vs SPY** compares total returns in percentage points. **M12–24** compares the average daily close after month 12 through month 24 with the entry price, excluding cash. **DD** is the worst decline from a running closing high including entry. **Clear** requires the compounded 15% annual hurdle, **Beat** strictly positive excess. **Held** applies the stored two-year check. CHEAP needs either success, RICH a return below the hurdle and strictly behind SPY, FAIR a finish within 15 points of SPY inclusive. The checks use separately rounded results and a two-year hurdle of 32.2%. A legacy tier like BUY has no separate success test.

| Start | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 105 | +32.0 | -19.2 to +55.3 | +2.6 | +3.4 | -24.4 | 52 | 60 | 86 |
| 2010–2013 | 209 | 209 | +33.6 | -3.4 to +84.4 | -8.0 | +20.6 | -14.8 | 111 | 89 | 125 |
| 2014–2017 | 208 | 208 | +17.2 | -4.9 to +43.7 | -3.0 | +4.1 | -18.3 | 24 | 89 | 52 |
| 2018–2021 | 209 | 209 | -0.6 | -32.3 to +31.5 | -33.4 | -5.0 | -19.5 | 0 | 27 | 48 |
| 2022–2026 | 258 | 154 | +24.6 | -17.8 to +50.0 | -20.6 | +7.1 | -19.0 | 41 | 13 | 53 |
| All | 989 | 885 | +18.3 | -32.3 to +84.4 | -12.7 | +5.2 | -19.4 | 228 | 278 | 364 |
| CHEAP | 523 | 469 | +14.2 | -32.3 to +84.4 | -24.8 | +3.3 | -21.0 | 124 | 90 | 151 |
| FAIR | 61 | 58 | +4.2 | -29.7 to +62.2 | +1.5 | -9.3 | -24.5 | 3 | 32 | 40 |
| RICH | 405 | 358 | +21.1 | -19.2 to +64.6 | -1.8 | +8.6 | -15.4 | 101 | 156 | 173 |

### What counted as a success

| State | 2y | Both | Hurdle only | SPY only | Neither | TR < 0 | M12–24 < 0 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 469 | 63 | 61 | 27 | 318 | 142 | 202 |
| FAIR | 58 | 3 | 0 | 29 | 26 | 22 | 38 |
| RICH | 358 | 75 | 26 | 81 | 176 | 21 | 82 |
| All | 885 | 141 | 87 | 137 | 520 | 185 | 322 |

Of 151 CHEAP successes, only 63 passed both tests. Of 176 RICH starts that achieved neither, three tied SPY to one decimal place and therefore missed the strict lag test. The ties were [January 31](2014-01-31/outcome.json) and [September 19, 2014](2014-09-19/outcome.json) and [December 23, 2016](2016-12-23/outcome.json).

**Cash accounted for much of the apparent resilience.** Comparing the saved entry and exit prices, 320 of 885 finished lower. Adding cash left 185 negative total returns, with two of the other 135 rounding to zero. Of 228 hurdle clearances, 130 had a price return below 32.2% even to one decimal. The conservative forecast allows 2.06 times the latest annualized dividend for two years. On [October 6, 2023](2023-10-06/report.txt) that meant $5.48 on a $2.66 annual rate. The ex-dates inside the actual window supplied $4.71. The difference between TR and M12–24 also reflects the timing of the exit. Subtracting those medians would mix the two effects.

### How low was the downside case?

The [model](../../../retro/templates/vz_engine.py.tmpl) carries a numerical annual EPS outlook when available, otherwise the latest eligible annual earnings. **BEAR** repeats the worst annual earnings change twice, capped at zero growth. **BASE** carries consolidated sales growth, usually the latest quarter's year-over-year rate, plus the historical effect of changing diluted shares. There is no numerical margin step. **BULL** uses long-run EPS growth at least as high as BASE, and **XBULL** the best two-year run at least as high as BULL. Exit multiples are the 10th, 50th, 75th and 90th percentiles of Verizon's own ten-year P/E history.

A landing is the closest projected price to the terminal close. Outside closes also count in **Below all** or **Above all**. The earnings power floor (**EPP**) multiplies the carried EPS by the median calendar-year low P/E rounded down to a whole turn. **Fell through** counts a later close below that frozen level among entries at or above it.

| Start | 2y | BEAR | BASE | BULL | XBULL | Below all | Above all | Below EPP at entry | Fell through |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 28 | 77 | 0 | 0 | 0 | 0 | 59 | 46/46 |
| 2010–2013 | 209 | 0 | 15 | 115 | 79 | 0 | 37 | 34 | 2/175 |
| 2014–2017 | 208 | 6 | 125 | 77 | 0 | 0 | 0 | 50 | 55/158 |
| 2018–2021 | 209 | 103 | 98 | 8 | 0 | 92 | 0 | 34 | 119/175 |
| 2022–2026 | 154 | 95 | 59 | 0 | 0 | 59 | 0 | 154 | 0/0 |
| All | 885 | 232 | 374 | 200 | 79 | 151 | 37 | 331 | 222/554 |

All 38 upside misses began in 2011–12. All 151 downside misses began in 2020–23. Only three of the latter passed their state check. On 97 starts even BEAR exceeded the entry price, making the downside in the legacy ratio negative before rounding. All 97 were CHEAP. Of those, 61 ended below the entire range and 31 lost money after cash. EPP has a related limitation. All 154 completed starts from 2022 onward were already below it. The 0/0 leaves no test of a fresh crossing.

The [price state](../../../scripts/quality_classify.py) combines downside to BEAR divided by upside to BULL (Ratio B), distance from EPP, a conservative return and a gap between the model score and the score implied by the hurdle price. The legacy tier uses Ratio B alone. The quarterly score, called the proxy, weights sales growth, depreciation and amortization relative to sales, interest relative to sales, dilution, operating margin change and a theme assessment. Its thresholds use just nine annual comparisons available before the series, eight for depreciation and amortization. Churn and phone additions change scope and provide context only. The connection franchise remains DURABLE at risk 2. Streaming enters the watch in 2015 without independent evidence of market repricing.

## 2008–2009 · A four-day difference in the entry price

**All 13 RICH starts lost money.** Only six held. On [January 4, 2008](2008-01-04/outcome.json), Verizon lost 13.0% while SPY lost 16.3%. The 42.0% closing drawdown gives a better sense of what that relative victory cost. Across the 13 starts on Q4 FY2007, every return was negative and 12 still beat SPY.

The [October 24](2008-10-24/analysis.json) and [October 28](2008-10-28/analysis.json) entries straddle Q3 results. The proxy stayed at 2.65 and EPP at $33.04. BASE rose just 33 cents. The stock jumped from $25.08 to $31.65. Both paths included $3.83 of cash and ended within 34 cents of one another. The [earlier entry](2008-10-24/outcome.json) earned 51.7%, the [later entry](2008-10-28/outcome.json) 21.3%. Their returns to the average price in year two were +22.4% and −2.8%. Even with identical CHEAP and BUY readings, the first cleared both tests and the second missed both.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 105 | +32.0 | -19.2 to +55.3 | +2.6 | +3.4 | -24.4 | 52 | 60 | 86 |
| CHEAP | 63 | 63 | +40.0 | +16.9 to +55.3 | -2.0 | +17.7 | -20.2 | 52 | 29 | 57 |
| FAIR | 29 | 29 | -4.7 | -14.6 to +25.4 | +4.4 | -14.1 | -30.0 | 0 | 24 | 23 |
| RICH | 13 | 13 | -13.9 | -19.2 to -6.5 | +0.6 | -21.0 | -36.7 | 0 | 7 | 6 |
| 2008 · RICH · AVOID | 10 | 10 | -15.1 | -19.2 to -8.7 | -0.2 | -21.2 | -36.7 | 0 | 4 | 6 |
| 2008 · FAIR · WATCHLIST | 18 | 18 | -6.2 | -14.6 to +6.2 | +4.7 | -15.1 | -32.9 | 0 | 17 | 17 |
| 2008 · RICH · WATCHLIST | 3 | 3 | -13.5 | -13.6 to -6.5 | +3.0 | -19.2 | -36.7 | 0 | 3 | 0 |
| 2008 · FAIR · ACCUMULATE | 10 | 10 | +2.4 | -7.8 to +25.4 | +4.1 | -10.6 | -29.4 | 0 | 7 | 6 |
| 2008 · CHEAP · ACCUMULATE | 3 | 3 | +19.9 | +16.9 to +22.3 | -20.0 | -4.8 | -24.4 | 0 | 1 | 1 |
| 2008 · CHEAP · BUY | 8 | 8 | +33.5 | +21.3 to +51.7 | +2.1 | +6.2 | -24.4 | 4 | 4 | 5 |
| 2009 · FAIR · WATCHLIST | 1 | 1 | +21.2 | — | -18.9 | -9.2 | -24.4 | 0 | 0 | 0 |
| 2009 · CHEAP · ACCUMULATE | 1 | 1 | +31.2 | — | -16.5 | -1.8 | -20.2 | 0 | 0 | 0 |
| 2009 · CHEAP · BUY | 51 | 51 | +41.2 | +30.6 to +55.3 | -1.9 | +19.0 | -20.2 | 48 | 24 | 51 |

**The benchmark changed the interpretation in 2009.** All 13 starts on the January results cleared the hurdle and none beat SPY. All ten remaining 2009 starts on the October results beat SPY. The median total returns for those groups were within two points of each other.

The [April 28 report](2009-04-28/report.txt) also shows the difficulty of extending one quarter's sales growth. Alltel had joined wireless. Revenue growth rose from 3.4% to 11.6%, including the changed business, and BASE rose from $43.47 at the January print's first start to $50.09. The [April entry](2009-04-28/outcome.json) finished at $40.80. It still earned 44.6% from $30.96 with cash. All 53 starts in 2009 landed nearest BASE, a measure of proximity that allows substantial forecasting error.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2008-01-04](2008-01-04/analysis.json) · Q3 FY2007 · FY2007 $2.06 | 4 | 4 | -12.5 | -16.0 to -8.7 | +0.9 | -24.9 | -39.0 | 0 | 2 | 2 |
| [2008-01-29](2008-01-29/analysis.json) · Q4 FY2007 · FY2008 $2.36 | 13 | 13 | -7.6 | -14.2 to -0.8 | +3.2 | -15.6 | -36.7 | 0 | 12 | 10 |
| [2008-04-29](2008-04-29/analysis.json) · Q1 FY2008 · FY2008 $2.36 | 13 | 13 | -13.6 | -19.2 to -2.3 | +2.4 | -18.3 | -32.8 | 0 | 9 | 11 |
| [2008-07-29](2008-07-29/analysis.json) · Q2 FY2008 · FY2008 $2.36 | 13 | 13 | +6.2 | -0.6 to +51.7 | +12.9 | -11.7 | -27.3 | 3 | 13 | 11 |
| [2008-10-28](2008-10-28/analysis.json) · Q3 FY2008 · FY2008 $2.36 | 13 | 13 | +25.4 | +16.9 to +39.2 | -20.0 | -2.8 | -24.4 | 3 | 0 | 3 |
| [2009-01-28](2009-01-28/analysis.json) · Q4 FY2008 · FY2009 $2.54 | 13 | 13 | +42.2 | +34.3 to +55.3 | -23.8 | +9.5 | -20.2 | 13 | 0 | 13 |
| [2009-04-28](2009-04-28/analysis.json) · Q1 FY2009 · FY2009 $2.54 | 13 | 13 | +46.2 | +36.6 to +53.7 | -3.9 | +20.1 | -20.2 | 13 | 2 | 13 |
| [2009-07-28](2009-07-28/analysis.json) · Q2 FY2009 · FY2009 $2.54 | 13 | 13 | +37.0 | +30.6 to +52.4 | +18.1 | +22.9 | -20.2 | 11 | 12 | 13 |
| [2009-10-27](2009-10-27/analysis.json) · Q3 FY2009 · FY2009 $2.54 | 10 | 10 | +40.5 | +32.0 to +51.5 | +24.1 | +20.4 | -20.2 | 9 | 10 | 10 |

## 2010–2013 · An early warning that lasted four years

The January 2010 preliminary range supplied $2.40 before final FY2009 results. With EPS still at $2.40 on [July 16](2010-07-16/outcome.json), the $26.69 entry earned 84.4% including cash, the best two-year return in the series. All 52 starts that year beat SPY, including all 21 RICH dates.

The [July 30](2010-07-30/analysis.json) and [August 6](2010-08-06/analysis.json) calls show a boundary in the classifier. At $29.06 and $29.55, both were under $31.20 EPP, with identical scenario prices and a 1.80 proxy. The adjusted gap went from −0.43 to −0.53, crossing the −0.50 RICH threshold. The state jumped from CHEAP to RICH while the tier stayed ACCUMULATE. Returns were +68.3% and +64.6%. From August 27 through January 16, 2015, RICH ran uninterrupted for 230 starts.

**The 2011 pension reconciliation moved the prices inside the model.** [January 26](2011-01-26/analysis.json) used $0.90 of reported FY2010 earnings. Against $2.40 the prior year, the decline of 62.5% compounded twice left just $0.13 of BEAR earnings and a $1.62 price. The $2.08 reconciliation and 5–8% outlook entered on January 28 under the filing clock. On [February 4](2011-02-04/report.txt), the new forward anchor was about $2.22. The stock fell nine cents while BEAR rose to $18.88 and BASE climbed from $13.26 to $37.30. Both calls were RICH. Of 52 RICH starts in 2011, 36 finished above XBULL and only [December 23](2011-12-23/outcome.json) held.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2010–2013 | 209 | 209 | +33.6 | -3.4 to +84.4 | -8.0 | +20.6 | -14.8 | 111 | 89 | 125 |
| CHEAP | 30 | 30 | +56.2 | +41.7 to +84.4 | +35.2 | +36.5 | -14.2 | 30 | 30 | 30 |
| FAIR | 1 | 1 | +62.2 | — | +25.2 | +34.1 | -14.2 | 1 | 1 | 0 |
| RICH | 178 | 178 | +29.8 | -3.4 to +64.6 | -14.6 | +16.9 | -14.8 | 80 | 58 | 95 |
| 2010 · CHEAP · BUY | 28 | 28 | +55.8 | +41.7 to +84.4 | +32.0 | +36.5 | -14.2 | 28 | 28 | 28 |
| 2010 · CHEAP · ACCUMULATE | 2 | 2 | +71.5 | +68.3 to +74.8 | +43.9 | +36.2 | -14.2 | 2 | 2 | 2 |
| 2010 · RICH · ACCUMULATE | 3 | 3 | +60.6 | +56.5 to +64.6 | +25.9 | +32.0 | -14.2 | 3 | 3 | 0 |
| 2010 · FAIR · ACCUMULATE | 1 | 1 | +62.2 | — | +25.2 | +34.1 | -14.2 | 1 | 1 | 0 |
| 2010 · RICH · WATCHLIST | 3 | 3 | +55.3 | +53.2 to +55.8 | +22.4 | +29.2 | -14.2 | 3 | 3 | 0 |
| 2010 · RICH · AVOID | 15 | 15 | +46.1 | +31.0 to +54.0 | +23.5 | +23.5 | -14.2 | 14 | 15 | 0 |
| 2011 · RICH · AVOID | 52 | 52 | +44.5 | +28.2 to +57.4 | +14.4 | +25.4 | -14.2 | 49 | 36 | 1 |
| 2012 · RICH · AVOID | 45 | 45 | +23.5 | +12.6 to +36.4 | -23.0 | +11.4 | -14.8 | 5 | 0 | 40 |
| 2012 · RICH · WATCHLIST | 7 | 7 | +35.4 | +32.0 to +37.5 | -1.6 | +30.0 | -14.8 | 6 | 1 | 1 |
| 2013 · RICH · AVOID | 53 | 53 | +3.8 | -3.4 to +22.8 | -24.5 | -1.5 | -15.7 | 0 | 0 | 53 |

**The warning became useful in 2012.** On [January 25](2012-01-25/report.txt) the $2.40–2.61 outlook put BULL at $47.97 against $37.69. In [July](2012-07-20/report.txt) the same outlook left only 27 cents between a $44.49 close and BULL. Both endpoints were higher than entry. The January return of 37.3% cleared the hurdle, the July return of 23.5% missed it and lagged SPY by 26.5 points. All 52 entries gained in price and 41 RICH calls held.

FY2012 came in at $2.24 before special items, below the guide, and just $0.31 reported. The [April 19, 2013](2013-04-19/analysis.json) price of $52.25 exceeded even XBULL at $51.89. The [exit](2013-04-19/outcome.json) at $48.90 plus $4.29 cash produced a 1.8% gain and a 36.7-point lag. All 53 RICH calls held in 2013, even though all landed nearest BULL or XBULL. High landings say little about returns when entry already costs that much.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2010-01-08](2010-01-08/analysis.json) · Q3 FY2009 · FY2009 $2.40 | 3 | 3 | +49.2 | +41.7 to +50.6 | +26.0 | +28.1 | -14.4 | 3 | 3 | 3 |
| [2010-01-27](2010-01-27/analysis.json) · Q4 FY2009 · FY2010 $2.40 | 12 | 12 | +52.9 | +43.5 to +56.4 | +26.9 | +33.5 | -14.4 | 12 | 12 | 12 |
| [2010-04-23](2010-04-23/analysis.json) · Q1 FY2010 · FY2010 $2.40 | 13 | 13 | +74.8 | +56.0 to +84.4 | +49.2 | +42.2 | -14.2 | 13 | 13 | 13 |
| [2010-07-23](2010-07-23/analysis.json) · Q2 FY2010 · FY2010 $2.40 | 13 | 13 | +55.8 | +49.5 to +72.4 | +23.3 | +30.6 | -14.2 | 13 | 13 | 2 |
| [2010-10-22](2010-10-22/analysis.json) · Q3 FY2010 · FY2010 $2.40 | 14 | 14 | +42.0 | +31.0 to +51.9 | +22.9 | +22.9 | -14.2 | 12 | 14 | 0 |
| [2011-01-26](2011-01-26/analysis.json) · Q4 FY2010 · FY2011 $2.40 | 1 | 1 | +28.2 | — | +8.0 | +16.2 | -14.2 | 0 | 1 | 0 |
| [2011-02-04](2011-02-04/analysis.json) · Q4 FY2010 · FY2011 $2.22 | 11 | 11 | +41.7 | +32.2 to +47.2 | +20.1 | +16.9 | -14.2 | 11 | 11 | 0 |
| [2011-04-21](2011-04-21/analysis.json) · Q1 FY2011 · FY2011 $2.22 | 13 | 13 | +51.1 | +43.9 to +55.1 | +21.3 | +23.8 | -12.4 | 13 | 13 | 0 |
| [2011-07-22](2011-07-22/analysis.json) · Q2 FY2011 · FY2011 $2.22 | 13 | 13 | +44.7 | +36.4 to +57.4 | -3.1 | +32.1 | -13.6 | 13 | 5 | 0 |
| [2011-10-21](2011-10-21/analysis.json) · Q3 FY2011 · FY2011 $2.22 | 14 | 14 | +40.3 | +31.4 to +53.0 | -8.9 | +26.8 | -14.8 | 12 | 3 | 2 |
| [2012-01-25](2012-01-25/analysis.json) · Q4 FY2011 · FY2012 $2.50 | 12 | 12 | +33.6 | +26.9 to +37.5 | -5.0 | +28.7 | -14.8 | 7 | 1 | 5 |
| [2012-04-20](2012-04-20/analysis.json) · Q1 FY2012 · FY2012 $2.50 | 13 | 13 | +26.2 | +20.1 to +33.6 | -23.7 | +16.9 | -14.8 | 1 | 0 | 12 |
| [2012-07-20](2012-07-20/analysis.json) · Q2 FY2012 · FY2012 $2.50 | 13 | 13 | +20.2 | +13.4 to +25.8 | -23.0 | +8.9 | -14.8 | 0 | 0 | 13 |
| [2012-10-19](2012-10-19/analysis.json) · Q3 FY2012 · FY2012 $2.50 | 14 | 14 | +20.1 | +12.6 to +34.6 | -26.2 | +10.9 | -14.8 | 1 | 0 | 13 |
| [2013-01-23](2013-01-23/analysis.json) · Q4 FY2012 · FY2013 $2.24 | 12 | 12 | +11.3 | +5.2 to +20.8 | -27.5 | +2.9 | -15.7 | 0 | 0 | 12 |
| [2013-04-19](2013-04-19/analysis.json) · Q1 FY2013 · FY2013 $2.24 | 13 | 13 | +2.5 | +0.4 to +10.8 | -31.4 | -4.4 | -12.6 | 0 | 0 | 13 |
| [2013-07-19](2013-07-19/analysis.json) · Q2 FY2013 · FY2013 $2.24 | 13 | 13 | +3.3 | -1.3 to +8.6 | -20.0 | +1.7 | -16.3 | 0 | 0 | 13 |
| [2013-10-18](2013-10-18/analysis.json) · Q3 FY2013 · FY2013 $2.24 | 12 | 12 | +0.5 | -3.4 to +4.0 | -20.2 | -4.6 | -17.6 | 0 | 0 | 12 |

### What happened to the distributed shares?

Verizon distributed interests in Idearc in 2006, FairPoint in 2008 and Frontier in 2010. These distributions left the VZ share count unchanged. For valuation, the builder reverses Yahoo's earlier distribution adjustments on historical closes so each year's quote and EPS refer to the same VZ units. For outcomes the house carries the vendor's factors through prices and cash on the entry basis. This approximates converting the distributed interest into VZ at the adjustment factor. A holder who kept the distributed shares could have earned a different return.

For example, the [June 25, 2010 entry](2010-06-25/outcome.json) shows its $46.54 exit and $4.19 cash on the basis before the July 2 Frontier distribution. That distinction also explains why the October 24, 2008 low in the [January 2008 path](2008-01-04/outcome.json) is $25.20 while the October snapshot costs $25.08 after FairPoint. Leaving the chart adjustments in the historical P/E series while fixing the current quote changes 53 states and 80 tiers. On [July 22, 2015](2015-07-22/analysis.json) that treatment lowers EPP from $46.90 to $43.55 and changes CHEAP to FAIR.

## 2014–2017 · Buying the rest of wireless

**The share count changed faster than the annual earnings history.** Verizon already consolidated wireless revenue when it [closed the purchase](2014-02-21/report.txt) of Vodafone's 45% interest on February 21, 2014. It issued 1,274,764,121 shares. The [April 25 report](2014-04-25/report.txt) showed 19.4% diluted share growth and a 211-basis-point rise in interest as a share of sales. Operating margin improved by 208 basis points. By [July 23](2014-07-23/report.txt), dilution reached 44.6%. Neither consolidated revenue growth nor share growth alone captures the change in earnings attributable to Verizon. All 51 starts were RICH. None cleared the hurdle, yet 34 beat SPY.

[January 16, 2015](2015-01-16/report.txt) still used $2.84. A week later [FY2014 results](2015-01-23/report.txt) lifted that figure to $3.35, EPP from $39.76 to $46.90 and BULL from $53.55 to $64.53. The price fell 84 cents. The first CHEAP start after that RICH run was the only one of 29 in 2015 to hold, with a 20.7% gain and 6.1-point lead. The 4% sales target translated into just 0.2% annual BASE earnings growth after the historical share adjustment. In July the [3% lower bound excluding AOL](2015-07-22/report.txt) yielded −0.8%.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014–2017 | 208 | 208 | +17.2 | -4.9 to +43.7 | -3.0 | +4.1 | -18.3 | 24 | 89 | 52 |
| CHEAP | 73 | 73 | +12.2 | -4.9 to +35.3 | -20.0 | +3.2 | -24.1 | 2 | 6 | 6 |
| FAIR | 14 | 14 | +12.0 | +0.9 to +42.9 | -9.4 | +4.9 | -21.3 | 2 | 3 | 8 |
| RICH | 121 | 121 | +19.8 | -1.6 to +43.7 | +2.5 | +4.3 | -16.8 | 20 | 80 | 38 |
| 2014 · RICH · AVOID | 51 | 51 | +16.9 | -1.6 to +23.5 | +2.1 | +0.2 | -17.6 | 0 | 34 | 15 |
| 2015 · RICH · AVOID | 3 | 3 | +22.3 | +18.9 to +23.2 | +7.2 | +9.5 | -18.3 | 0 | 3 | 0 |
| 2015 · CHEAP · ACCUMULATE | 11 | 11 | +11.8 | +1.6 to +24.5 | -11.0 | +6.1 | -24.1 | 0 | 1 | 1 |
| 2015 · CHEAP · BUY | 18 | 18 | +17.9 | +9.5 to +27.0 | -12.1 | +7.8 | -24.1 | 0 | 0 | 0 |
| 2015 · RICH · WATCHLIST | 10 | 10 | +5.5 | +0.0 to +10.5 | -10.9 | +3.7 | -18.3 | 0 | 0 | 10 |
| 2015 · RICH · ACCUMULATE | 3 | 3 | +9.1 | +7.9 to +9.7 | -7.9 | +4.9 | -18.3 | 0 | 0 | 3 |
| 2015 · FAIR · ACCUMULATE | 7 | 7 | +10.5 | +1.3 to +13.0 | -9.7 | +5.7 | -21.3 | 0 | 0 | 6 |
| 2015 · FAIR · WATCHLIST | 1 | 1 | +0.9 | — | -17.8 | +2.7 | -21.3 | 0 | 0 | 0 |
| 2016 · CHEAP · BUY | 40 | 40 | +9.8 | -4.9 to +35.3 | -29.4 | -4.4 | -24.1 | 2 | 5 | 5 |
| 2016 · CHEAP · ACCUMULATE | 4 | 4 | -1.0 | -2.3 to +0.4 | -34.6 | -12.6 | -23.5 | 0 | 0 | 0 |
| 2016 · RICH · ACCUMULATE | 1 | 1 | +2.5 | — | -31.9 | -11.0 | -22.6 | 0 | 0 | 1 |
| 2016 · RICH · BUY | 4 | 4 | +8.8 | +6.2 to +12.3 | -15.2 | -5.5 | -21.5 | 0 | 0 | 3 |
| 2016 · FAIR · BUY | 3 | 3 | +12.4 | +11.7 to +18.2 | -25.7 | -4.7 | -21.5 | 0 | 0 | 1 |
| 2017 · RICH · BUY | 2 | 2 | +15.4 | +13.6 to +17.2 | -3.2 | -1.4 | -19.1 | 0 | 0 | 2 |
| 2017 · FAIR · BUY | 1 | 1 | +19.4 | — | +1.0 | -0.6 | -18.7 | 0 | 1 | 1 |
| 2017 · RICH · AVOID | 35 | 35 | +29.2 | +19.8 to +37.4 | +4.5 | +14.2 | -15.4 | 9 | 31 | 4 |
| 2017 · RICH · WATCHLIST | 12 | 12 | +38.3 | +27.3 to +43.7 | +13.2 | +22.4 | -15.4 | 11 | 12 | 0 |
| 2017 · FAIR · WATCHLIST | 2 | 2 | +42.2 | +41.6 to +42.9 | +17.9 | +27.8 | -15.4 | 2 | 2 | 0 |

**Two transactions affected the 2016 forecast.** After the April landline sale to Frontier, [July 27](2016-07-27/report.txt) showed revenue down 5.3% year over year. Extending that decline and the share trend still spanning the Vodafone deal put BASE growth at −8.9%. BASE was $49.65 against $55.32, even with BULL at $79.93. A 2.5% total return trailed SPY by 31.9 points. That RICH warning followed 49 consecutive CHEAP starts from August 21, 2015 through July 22, 2016, all unsuccessful. Their median return to the average close in year two was −3.4%.

In [April 2017](2017-04-21/report.txt) the sale still affected the comparison. Sales fell 7.3% while diluted shares were almost flat year over year. The long-run share adjustment helped take BASE growth to −11.0%. Holding annual shares constant raises BASE from $39.12 to $42.50 and leaves the $47.25 entry RICH. The [actual close](2017-04-21/outcome.json) was $58.04. All 14 starts on that print beat SPY, 13 also cleared the hurdle. The model still carried reported FY2016 EPS of $3.21. The $3.87 comparative would arrive only on January 23, 2018.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2014-01-10](2014-01-10/analysis.json) · Q3 FY2013 · FY2013 $2.24 | 2 | 2 | +2.0 | +1.0 to +3.1 | -5.6 | -2.0 | -17.6 | 0 | 0 | 2 |
| [2014-01-22](2014-01-22/analysis.json) · Q4 FY2013 · FY2014 $2.84 | 13 | 13 | +18.3 | +8.7 to +23.5 | +7.8 | +0.3 | -17.6 | 0 | 12 | 0 |
| [2014-04-25](2014-04-25/analysis.json) · Q1 FY2014 · FY2014 $2.84 | 13 | 13 | +17.8 | +7.7 to +22.0 | +3.7 | -2.6 | -17.6 | 0 | 9 | 4 |
| [2014-07-23](2014-07-23/analysis.json) · Q2 FY2014 · FY2014 $2.84 | 13 | 13 | +14.8 | +10.5 to +19.2 | +1.3 | +1.1 | -16.8 | 0 | 9 | 3 |
| [2014-10-22](2014-10-22/analysis.json) · Q3 FY2014 · FY2014 $2.84 | 13 | 13 | +11.6 | -1.6 to +23.4 | +1.2 | +4.8 | -18.3 | 0 | 7 | 6 |
| [2015-01-23](2015-01-23/analysis.json) · Q4 FY2014 · FY2015 $3.35 | 13 | 13 | +10.1 | +6.5 to +20.7 | -7.4 | +5.0 | -18.3 | 0 | 1 | 12 |
| [2015-04-22](2015-04-22/analysis.json) · Q1 FY2015 · FY2015 $3.35 | 13 | 13 | +2.1 | +0.0 to +9.5 | -15.8 | +4.3 | -21.3 | 0 | 0 | 7 |
| [2015-07-22](2015-07-22/analysis.json) · Q2 FY2015 · FY2015 $3.35 | 13 | 13 | +15.4 | +5.1 to +25.9 | -11.8 | +6.4 | -24.1 | 0 | 0 | 1 |
| [2015-10-21](2015-10-21/analysis.json) · Q3 FY2015 · FY2015 $3.35 | 13 | 13 | +23.2 | +9.5 to +27.1 | -13.0 | +6.4 | -24.1 | 0 | 0 | 0 |
| [2016-01-22](2016-01-22/analysis.json) · Q4 FY2015 · FY2016 $3.99 | 13 | 13 | +2.1 | -4.9 to +23.5 | -36.8 | -6.1 | -24.1 | 0 | 0 | 0 |
| [2016-04-22](2016-04-22/analysis.json) · Q1 FY2016 · FY2016 $3.99 | 14 | 14 | +2.6 | -2.3 to +10.4 | -33.4 | -6.7 | -24.1 | 0 | 0 | 0 |
| [2016-07-27](2016-07-27/analysis.json) · Q2 FY2016 · FY2016 $3.99 | 12 | 12 | +12.8 | +2.5 to +18.3 | -26.1 | -4.7 | -21.5 | 0 | 0 | 3 |
| [2016-10-21](2016-10-21/analysis.json) · Q3 FY2016 · FY2016 $3.99 | 14 | 14 | +22.4 | +11.1 to +35.3 | -0.7 | +1.3 | -21.5 | 2 | 6 | 10 |
| [2017-01-25](2017-01-25/analysis.json) · Q4 FY2016 · FY2017 $3.21 | 12 | 12 | +23.6 | +19.8 to +31.0 | +1.8 | +7.2 | -15.4 | 0 | 8 | 4 |
| [2017-04-21](2017-04-21/analysis.json) · Q1 FY2017 · FY2017 $3.21 | 14 | 14 | +36.5 | +27.3 to +43.7 | +12.4 | +20.2 | -15.4 | 13 | 14 | 0 |
| [2017-07-28](2017-07-28/analysis.json) · Q2 FY2017 · FY2017 $3.21 | 12 | 12 | +30.9 | +23.4 to +38.4 | +7.9 | +17.7 | -15.4 | 3 | 12 | 0 |
| [2017-10-20](2017-10-20/analysis.json) · Q3 FY2017 · FY2017 $3.21 | 11 | 11 | +32.9 | +24.6 to +42.9 | +12.2 | +16.0 | -15.4 | 6 | 11 | 0 |

## 2018–2021 · A relative winner became a persistent laggard

**All 16 CHEAP starts in 2018 held through relative performance alone.** The new annual figure of $3.74 excluded the FY2017 tax benefit embedded in reported $7.36. The CHEAP dates clustered from February 23 through June 15. The [March 23 entry](2018-03-23/outcome.json) earned 19.1% to March 23, 2020, while SPY lost 9.3%. Later exits looked different. All 14 starts on the October print lagged SPY, with median excess of −30.0 points. RICH held on all 14.

The [January 25, 2019](2019-01-25/report.txt) RICH call gave way to [CHEAP on January 30](2019-01-30/analysis.json). Operating margin fell over 14 percentage points year over year and the proxy declined from 2.15 to 1.85. But adjusted FY2018 earnings of $4.71 lifted BULL from $68.14 to $91.35 and Ratio B fell from 1.91 to 0.36. The [$54 entry](2019-01-30/outcome.json) ended at $54.75. Cash of $4.92 supplied most of the 10.5% return. This was the first of **191 consecutive misses** through [September 23, 2022](2022-09-23/outcome.json), comprising 186 CHEAP and five FAIR dates. The median lag was 37.1 points.

Verizon reorganized its reporting that June. Compare [June 14](2019-06-14/report.txt) and [June 21](2019-06-21/report.txt). The annual revenue breakdown changed from Wireless and Wireline to Consumer and Business after the June 19 recast. The proxy remained 2.50 and BASE stayed at $61.58. The segment bridge displays the business mix. It cannot change the consolidated forecast on its own.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018–2021 | 209 | 209 | -0.6 | -32.3 to +31.5 | -33.4 | -5.0 | -19.5 | 0 | 27 | 48 |
| CHEAP | 164 | 164 | -4.8 | -32.3 to +31.5 | -36.0 | -7.3 | -25.1 | 0 | 16 | 16 |
| FAIR | 13 | 13 | +16.7 | -29.7 to +29.8 | -1.3 | +12.4 | -19.5 | 0 | 3 | 8 |
| RICH | 32 | 32 | +17.4 | +7.5 to +25.1 | -9.2 | +5.5 | -19.5 | 0 | 8 | 24 |
| 2018 · RICH · AVOID | 11 | 11 | +11.1 | +8.3 to +25.1 | -25.1 | +0.8 | -19.5 | 0 | 3 | 8 |
| 2018 · RICH · WATCHLIST | 16 | 16 | +18.6 | +13.3 to +21.7 | -3.2 | +6.6 | -19.5 | 0 | 4 | 12 |
| 2018 · FAIR · ACCUMULATE | 8 | 8 | +20.8 | +15.4 to +29.8 | -0.6 | +15.5 | -19.5 | 0 | 3 | 8 |
| 2018 · CHEAP · BUY | 11 | 11 | +26.9 | +19.1 to +31.5 | +16.0 | +21.3 | -19.5 | 0 | 11 | 11 |
| 2018 · CHEAP · ACCUMULATE | 5 | 5 | +23.8 | +14.9 to +28.0 | +14.7 | +19.5 | -19.5 | 0 | 5 | 5 |
| 2018 · RICH · ACCUMULATE | 1 | 1 | +21.2 | — | +4.3 | +13.4 | -19.5 | 0 | 1 | 0 |
| 2019 · RICH · AVOID | 4 | 4 | +10.7 | +7.5 to +13.1 | -37.0 | +1.6 | -19.5 | 0 | 0 | 4 |
| 2019 · CHEAP · BUY | 47 | 47 | +6.4 | -9.1 to +13.3 | -44.2 | -0.8 | -19.5 | 0 | 0 | 0 |
| 2019 · FAIR · BUY | 1 | 1 | +2.9 | — | -41.7 | -3.9 | -19.5 | 0 | 0 | 0 |
| 2020 · CHEAP · BUY | 49 | 49 | -3.7 | -30.2 to +8.4 | -41.3 | -7.8 | -25.1 | 0 | 0 | 0 |
| 2020 · FAIR · BUY | 4 | 4 | -26.1 | -29.7 to -23.2 | -43.1 | -18.6 | -38.0 | 0 | 0 | 0 |
| 2021 · CHEAP · BUY | 52 | 52 | -25.7 | -32.3 to -13.4 | -28.9 | -29.2 | -40.6 | 0 | 0 | 0 |

**March 2020 mattered at both ends of a holding period.** The [March 20, 2020 start](2020-03-20/outcome.json) gained 7.8% with $5.02 cash and a one-dollar price decline. SPY gained 99.3%, leaving the widest lag in the series. In April, management cut expected EPS growth from 2–4% to a range centered on zero. The [April 24](2020-04-24/report.txt) anchor dropped to $4.81. By [October 22](2020-10-22/report.txt) it recovered to $4.86, with BULL at $97.69. The stock finished at $35.35. Forty of 53 starts in 2020 ended below all four scenarios.

**Every 2021 entry lost money and finished below BEAR.** The 52 starts were all CHEAP and BUY. On [October 8](2021-10-08/report.txt), Q2 sales growth of 10.9% and a 108-basis-point decline in interest relative to sales helped the proxy reach 3.00. The [subsequent FY2021 adjusted result](2022-01-26/report.txt) of $5.39 exceeded the $5.30 midpoint in use. The much larger error concerned the exit multiple. The worst annual earnings decline in the window was just 3.4%, leaving BEAR at $4.95 times 10.8. By the October 2023 exit Verizon was trading at 6.6 times its then-current $4.70 adjusted outlook. Even $4.70 at the original 10.8 multiple would have implied $50.76, nearly $20 above the exit. This comparison uses each date's guidance and avoids attributing the price move to a later impairment.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2018-01-05](2018-01-05/analysis.json) · Q3 FY2017 · FY2017 $3.21 | 3 | 3 | +24.2 | +23.0 to +25.1 | +2.4 | +12.1 | -15.4 | 0 | 3 | 0 |
| [2018-01-24](2018-01-24/analysis.json) · Q4 FY2017 · FY2018 $3.74 | 13 | 13 | +26.3 | +14.9 to +31.5 | +19.9 | +21.3 | -15.4 | 0 | 11 | 11 |
| [2018-04-25](2018-04-25/analysis.json) · Q1 FY2018 · FY2018 $3.74 | 13 | 13 | +25.3 | +15.4 to +28.0 | +8.9 | +17.8 | -19.5 | 0 | 10 | 13 |
| [2018-07-25](2018-07-25/analysis.json) · Q2 FY2018 · FY2018 $3.74 | 13 | 13 | +18.8 | +13.3 to +21.7 | -2.0 | +6.6 | -19.5 | 0 | 3 | 10 |
| [2018-10-24](2018-10-24/analysis.json) · Q3 FY2018 · FY2018 $3.74 | 14 | 14 | +10.9 | +7.5 to +17.2 | -30.0 | +0.9 | -19.5 | 0 | 0 | 14 |
| [2019-01-30](2019-01-30/analysis.json) · Q4 FY2018 · FY2019 $4.71 | 12 | 12 | +7.8 | +2.9 to +11.2 | -37.2 | +0.0 | -19.5 | 0 | 0 | 0 |
| [2019-04-24](2019-04-24/analysis.json) · Q1 FY2019 · FY2019 $4.71 | 14 | 14 | +7.2 | +4.4 to +13.3 | -42.2 | +1.0 | -19.5 | 0 | 0 | 0 |
| [2019-08-02](2019-08-02/analysis.json) · Q2 FY2019 · FY2019 $4.71 | 12 | 12 | +0.8 | -6.8 to +9.2 | -52.9 | -3.4 | -19.5 | 0 | 0 | 0 |
| [2019-10-25](2019-10-25/analysis.json) · Q3 FY2019 · FY2019 $4.71 | 14 | 14 | -4.8 | -9.1 to -0.2 | -57.5 | -7.6 | -19.5 | 0 | 0 | 0 |
| [2020-01-31](2020-01-31/analysis.json) · Q4 FY2019 · FY2020 $4.95 | 12 | 12 | +3.2 | -3.2 to +8.4 | -48.2 | -4.5 | -19.4 | 0 | 0 | 0 |
| [2020-04-24](2020-04-24/analysis.json) · Q1 FY2020 · FY2020 $4.81 | 13 | 13 | -1.6 | -9.6 to +5.4 | -34.8 | -5.6 | -25.1 | 0 | 0 | 0 |
| [2020-07-24](2020-07-24/analysis.json) · Q2 FY2020 · FY2020 $4.81 | 13 | 13 | -20.9 | -29.3 to -10.8 | -40.5 | -14.9 | -33.1 | 0 | 0 | 0 |
| [2020-10-22](2020-10-22/analysis.json) · Q3 FY2020 · FY2020 $4.86 | 14 | 14 | -27.2 | -30.2 to -18.1 | -39.4 | -20.6 | -42.1 | 0 | 0 | 0 |
| [2021-01-27](2021-01-27/analysis.json) · Q4 FY2020 · FY2021 $5.08 | 12 | 12 | -22.4 | -26.5 to -15.7 | -27.6 | -21.1 | -40.6 | 0 | 0 | 0 |
| [2021-04-22](2021-04-22/analysis.json) · Q1 FY2021 · FY2021 $5.08 | 13 | 13 | -27.2 | -30.7 to -23.9 | -31.5 | -28.9 | -39.7 | 0 | 0 | 0 |
| [2021-07-22](2021-07-22/analysis.json) · Q2 FY2021 · FY2021 $5.30 | 13 | 13 | -30.2 | -32.3 to -27.8 | -32.2 | -31.3 | -43.3 | 0 | 0 | 0 |
| [2021-10-21](2021-10-21/analysis.json) · Q3 FY2021 · FY2021 $5.38 | 11 | 11 | -19.0 | -31.1 to -13.4 | -19.3 | -30.1 | -44.3 | 0 | 0 | 0 |

## 2022–2026 · A rebound, an impairment and an unfinished acquisition record

**The first recovery came from a much lower entry price.** On [July 22, 2022](2022-07-22/report.txt), Verizon cut its EPS range from $5.40–5.55 to $5.10–5.25. At $44.45 the stock was already below the $49.75 BEAR price. It [lost 0.2%](2022-07-22/outcome.json) after cash. With the same guidance on [October 21](2022-10-21/outcome.json), the $35.35 entry earned 38.6% even though the $43.70 exit fell short of BEAR at $48.78. Just three 2022 entries held. All needed dividends to clear, including [September 30](2022-09-30/outcome.json) at the rounded 32.2% boundary. None beat SPY.

The 13 starts on Q2 FY2023 earned 41.1–50.0%, all above the hurdle and just one ahead of SPY. The next 13 on Q3 earned 12.7–31.2%, all misses. The proxy stayed at 1.80 and EPS at $4.70. Compare [October 20](2023-10-20/outcome.json) and [October 25](2023-10-25/outcome.json). A $2.12 higher entry and a $1.98 lower exit, with the same $5.40 cash, cut the return from 46.3% to 31.2%.

The [October 6 valuation](2023-10-06/report.txt) that opened this review also exposes an ordering problem. The model extended a 3.5% sales decline and the long-run share increase into −7.6% annual BASE earnings growth. That left BASE EPS of $4.01 below BEAR's $4.14. Multiples of 11.8 and 8.5 kept the prices in conventional order. Across 103 completed starts BASE earnings were lower than BEAR earnings.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022–2026 | 258 | 154 | +24.6 | -17.8 to +50.0 | -20.6 | +7.1 | -19.0 | 41 | 13 | 53 |
| CHEAP | 193 | 139 | +25.6 | -17.8 to +50.0 | -23.2 | +7.2 | -19.0 | 40 | 9 | 42 |
| FAIR | 4 | 1 | +30.2 | — | +0.8 | +3.0 | -17.4 | 0 | 1 | 1 |
| RICH | 61 | 14 | +20.8 | +9.7 to +33.1 | -12.9 | +5.7 | -19.0 | 1 | 3 | 10 |
| 2022 · CHEAP · BUY | 52 | 52 | -5.8 | -17.8 to +38.6 | -33.2 | -23.6 | -40.2 | 3 | 0 | 3 |
| 2023 · CHEAP · BUY | 52 | 52 | +30.2 | +3.8 to +50.0 | -11.7 | +14.6 | -17.8 | 23 | 3 | 24 |
| 2024 · CHEAP · BUY | 3 | 3 | +13.5 | +12.7 to +17.4 | -33.6 | +7.4 | -17.4 | 0 | 0 | 0 |
| 2024 · CHEAP · WATCHLIST | 34 | 32 | +30.0 | +8.9 to +43.8 | -9.9 | +8.3 | -17.4 | 14 | 6 | 15 |
| 2024 · FAIR · WATCHLIST | 1 | 1 | +30.2 | — | +0.8 | +3.0 | -17.4 | 0 | 1 | 1 |
| 2024 · RICH · AVOID | 14 | 14 | +20.8 | +9.7 to +33.1 | -12.9 | +5.7 | -19.0 | 1 | 3 | 10 |
| 2025 · CHEAP · WATCHLIST | 35 | 0 | — | — | — | — | — | — | — | — |
| 2025 · CHEAP · AVOID | 7 | 0 | — | — | — | — | — | — | — | — |
| 2025 · RICH · AVOID | 9 | 0 | — | — | — | — | — | — | — | — |
| 2025 · CHEAP · ACCUMULATE | 1 | 0 | — | — | — | — | — | — | — | — |
| 2026 · CHEAP · WATCHLIST | 9 | 0 | — | — | — | — | — | — | — | — |
| 2026 · FAIR · WATCHLIST | 3 | 0 | — | — | — | — | — | — | — | — |
| 2026 · RICH · AVOID | 38 | 0 | — | — | — | — | — | — | — | — |

**The 2024 change in downside estimates dwarfed the change in guidance.** From [January 19](2024-01-19/report.txt) to [January 24](2024-01-24/report.txt) the adjusted outlook moved from $4.70 for FY2023 to $4.60 for FY2024. The historical series keeps reported EPS from FY2022 because Verizon's adjustments also exclude recurring acquisition amortization. FY2023's Business goodwill impairment therefore entered history. The drop from $5.06 to $2.75 set a new worst annual change of −45.7%. Applied twice to $4.60 it left $1.36, bringing BEAR down from $33.53 to $13.74. At the same time the annual share history began in FY2014 instead of FY2013. The drag on BASE growth shrank from 4.1 to 0.6 points as the old pre-purchase share count left the window.

Both January entries were CHEAP. Later a small price move crossed a hard boundary. From [August 23](2024-08-23/analysis.json) to [August 30](2024-08-30/analysis.json), the quote rose from $41.21 to $41.78, BULL slipped 46 cents and Ratio B rose from 1.64 to 1.78. With an adjusted gap below +0.20, reaching 1.75 triggered RICH even below $46 EPP. Returns of +33.4% and +33.1% cleared the hurdle on both. Cash of $5.51 made the difference in each.

**Shorter results only.** On [January 24, 2025](2025-01-24/outcome.json), a $39.54 entry gained 12.4% over six months. At one year the price was down two cents and the total return was +6.9%. In July management raised the bottom of its growth range from zero to 1% on adjusted $4.59. The [July 22 entry](2025-07-22/outcome.json) lost 4.9% in six months and gained 9.6% over one year, behind SPY at both dates.

The [January 30, 2026 report](2026-01-30/report.txt) includes Frontier from closing. Acquired fiber operations affect comparisons, and the mobility and broadband outlook covers only part of revenue. The [April 28 start](2026-04-28/outcome.json) lost 5.6% in six months. By [October 27](2026-10-27/report.txt) the EPS range was $5.04–5.06 and $43.93 read CHEAP. At the [December 11 valuation](2026-12-11/analysis.json), $47.93 read RICH with the same $5.05 midpoint, $45.45 floor and 2.45 proxy. Neither has a full six months of evidence.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2022-01-07](2022-01-07/analysis.json) · Q3 FY2021 · FY2021 $5.38 | 3 | 3 | -17.5 | -17.8 to -16.2 | -23.2 | -31.9 | -44.3 | 0 | 0 | 0 |
| [2022-01-26](2022-01-26/analysis.json) · Q4 FY2021 · FY2022 $5.47 | 12 | 12 | -14.0 | -17.4 to -6.7 | -32.3 | -31.6 | -44.2 | 0 | 0 | 0 |
| [2022-04-22](2022-04-22/analysis.json) · Q1 FY2022 · FY2022 $5.47 | 13 | 13 | -8.9 | -15.5 to -2.1 | -47.8 | -26.2 | -41.1 | 0 | 0 | 0 |
| [2022-07-22](2022-07-22/analysis.json) · Q2 FY2022 · FY2022 $5.17 | 13 | 13 | +13.6 | -1.9 to +33.3 | -32.3 | -8.2 | -28.3 | 2 | 0 | 2 |
| [2022-10-21](2022-10-21/analysis.json) · Q3 FY2022 · FY2022 $5.17 | 14 | 14 | +23.9 | +3.8 to +38.6 | -32.4 | +6.5 | -27.3 | 1 | 0 | 1 |
| [2023-01-25](2023-01-25/analysis.json) · Q4 FY2022 · FY2023 $4.70 | 13 | 13 | +26.6 | +9.1 to +41.3 | -18.8 | +6.1 | -23.5 | 2 | 1 | 3 |
| [2023-04-26](2023-04-26/analysis.json) · Q1 FY2023 · FY2023 $4.70 | 13 | 13 | +34.3 | +28.0 to +43.0 | -7.7 | +17.7 | -18.2 | 8 | 1 | 8 |
| [2023-07-26](2023-07-26/analysis.json) · Q2 FY2023 · FY2023 $4.70 | 13 | 13 | +46.3 | +41.1 to +50.0 | -3.8 | +28.1 | -16.4 | 13 | 1 | 13 |
| [2023-10-25](2023-10-25/analysis.json) · Q3 FY2023 · FY2023 $4.70 | 13 | 13 | +21.9 | +12.7 to +31.2 | -31.2 | +12.5 | -17.4 | 0 | 0 | 0 |
| [2024-01-24](2024-01-24/analysis.json) · Q4 FY2023 · FY2024 $4.60 | 13 | 13 | +32.8 | +8.9 to +43.8 | -1.7 | +6.4 | -17.4 | 7 | 6 | 8 |
| [2024-04-23](2024-04-23/analysis.json) · Q1 FY2024 · FY2024 $4.60 | 13 | 13 | +29.4 | +15.0 to +37.8 | -13.5 | +8.3 | -17.4 | 4 | 0 | 4 |
| [2024-07-23](2024-07-23/analysis.json) · Q2 FY2024 · FY2024 $4.60 | 13 | 13 | +26.8 | +9.7 to +35.2 | -15.2 | +7.1 | -18.3 | 4 | 0 | 9 |
| [2024-10-23](2024-10-23/analysis.json) · Q3 FY2024 · FY2024 $4.60 | 13 | 8 | +23.1 | +17.1 to +27.4 | -1.2 | +9.2 | -19.0 | 0 | 4 | 5 |
| [2025-01-24](2025-01-24/analysis.json) · Q4 FY2024 · FY2025 $4.66 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2025-04-23](2025-04-23/analysis.json) · Q1 FY2025 · FY2025 $4.66 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2025-07-22](2025-07-22/analysis.json) · Q2 FY2025 · FY2025 $4.68 | 14 | 0 | — | — | — | — | — | — | — | — |
| [2025-10-30](2025-10-30/analysis.json) · Q3 FY2025 · FY2025 $4.68 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2026-01-30](2026-01-30/analysis.json) · Q4 FY2025 · FY2026 $4.93 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2026-04-28](2026-04-28/analysis.json) · Q1 FY2026 · FY2026 $4.97 | 12 | 0 | — | — | — | — | — | — | — | — |
| [2026-07-24](2026-07-24/analysis.json) · Q2 FY2026 · FY2026 $5.02 | 14 | 0 | — | — | — | — | — | — | — | — |
| [2026-10-27](2026-10-27/analysis.json) · Q3 FY2026 · FY2026 $5.05 | 7 | 0 | — | — | — | — | — | — | — | — |

## How much depends on the date?

The last market session used for labels is December 18, 2026. Target days are capped at 30, or 28 in February, using the last session on or before that date. Using calendar anniversaries instead moved seven two-year exit sessions and changed no verdicts.

| Horizon | First start | Last start | N | TR % | vs SPY pp | Clear | Beat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 6m | 2008-01-04 | 2026-06-18 | 964 | +2.8 | -3.3 | 338 | 373 |
| 1y | 2008-01-04 | 2025-12-12 | 937 | +7.8 | -6.9 | 304 | 359 |
| 2y | 2008-01-04 | 2024-12-13 | 885 | +18.3 | -12.7 | 228 | 278 |
| 3y | 2008-01-04 | 2023-12-15 | 833 | +24.4 | -20.8 | 150 | 181 |

Longer windows have fewer observations. Restricting every horizon to the 833 with three years leaves median excess of −3.7, −7.1, −12.9 and −20.8 points in order. All 52 starts in 2021 and all 52 in 2022 still lagged SPY after three years. Of the 2021 group, 49 still lost money including cash. The 2022 median had recovered to +6.6%.

| Longest horizon · state | First start | Last start | N | TR % | vs SPY pp | Clear | Beat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1y · CHEAP | 2024-12-20 | 2025-12-12 | 43 | +17.4 | -3.2 | 29 | 18 |
| 1y · RICH | 2025-03-07 | 2025-07-03 | 9 | +15.1 | -13.9 | 5 | 1 |
| 6m · CHEAP | 2025-12-19 | 2026-01-23 | 6 | +15.4 | +7.0 | 6 | 4 |
| 6m · FAIR | 2026-01-30 | 2026-06-18 | 3 | +9.9 | +10.7 | 2 | 2 |
| 6m · RICH | 2026-02-06 | 2026-06-12 | 18 | +0.3 | -10.2 | 0 | 4 |
| None · CHEAP | 2026-07-02 | 2026-10-27 | 5 | — | — | — | — |
| None · RICH | 2026-06-26 | 2026-12-11 | 20 | — | — | — | — |

The 104 pending starts divide into 52 with one year, 27 with six months and 25 with neither. None contributes to Held. A partial price path can exist before the first horizon matures.

### Repeated observations

Within each chain, take the earliest weekly observation strictly after the prior exit. The two chains overlap one another.

| First year | Entry dates | N | TR % | vs SPY pp | M12–24 % | Held |
| --- | --- | --- | --- | --- | --- | --- |
| 2008 | 2008-01-04, 2010-01-08, 2012-01-13, 2014-01-17, 2016-01-22, 2018-01-24, 2020-01-31, 2022-02-04, 2024-02-09 | 9 | +20.1 | -9.3 | +2.5 | 3 |
| 2009 | 2009-01-02, 2011-01-07, 2013-01-11, 2015-01-16, 2017-01-20, 2019-01-25, 2021-01-27, 2023-02-03 | 8 | +17.5 | -22.4 | +0.8 | 3 |

Only three checks held in each chain. These small samples tend to enter near earnings season early in the year. Keeping one observation per reported quarter instead gives each release a single start, including the opening quarter already public in January 2008.

| First start per print | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 42 | 37 | +11.2 | -31.1 to +72.4 | -26.8 | +3.4 | -20.2 | 10 | 5 | 11 |
| FAIR | 3 | 2 | +13.3 | +1.3 to +25.3 | +12.1 | +2.0 | -24.8 | 0 | 2 | 2 |
| RICH | 32 | 30 | +20.1 | -14.2 to +52.5 | +0.3 | +6.7 | -15.6 | 8 | 16 | 12 |
| All | 77 | 69 | +20.1 | -31.1 to +72.4 | -11.3 | +4.8 | -19.4 | 18 | 23 | 25 |

The first start in each uninterrupted price state ignores changes in EPS, quarter and tier. A return to a previous state starts a new run.

| First start per state run | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 30 | 22 | +13.3 | -29.6 to +35.2 | -16.6 | +2.1 | -21.4 | 1 | 5 | 6 |
| FAIR | 31 | 28 | +11.1 | -29.7 to +62.2 | -6.6 | -2.2 | -21.5 | 2 | 11 | 15 |
| RICH | 28 | 18 | +10.8 | -18.9 to +64.6 | -2.2 | +2.6 | -18.8 | 4 | 7 | 9 |
| All | 89 | 68 | +11.7 | -29.7 to +64.6 | -7.1 | -0.6 | -21.4 | 7 | 23 | 30 |

The distinction matters most for CHEAP. The 82-start run beginning [January 9, 2009](2009-01-09/outcome.json) missed on its first start and held on all 81 that followed. The 173-start run beginning [December 11, 2020](2020-12-11/outcome.json) also missed first, then held only 34 times. Just one of the 22 completed CHEAP run openings cleared the hurdle. These smaller selections still overlap, and the difference between weekly CHEAP and RICH median returns reverses at run openings.

### Did improving customer retention flag a better entry?

First take one observation per results release. Of 69 with two-year outcomes, 57 have a retail postpaid churn reading and one for the same quarter a year earlier on the same definition in the selected excerpts. This excludes phone-only churn, the narrower Consumer segment and counts of new lines net of losses. For example, [April 25, 2018](2018-04-25/report.txt) shows 0.80% **phone** churn. Comparing it with the prior year's broader 1.15% would invent a 35 basis point improvement.

Of the 25 releases with lower churn, 10 beat SPY and the median two-year excess was −11.1 points. Of the 31 with higher churn, eight beat SPY and the median was −19.7 points. [July 28, 2017](2017-07-28/report.txt) was the single unchanged reading. The apparent advantage did not persist across periods.

* In 2010–13, seven of 11 improving readings beat SPY, against one of five deteriorating readings. The 11 improvements came in a single sequence from [April 2010](2010-04-23/report.txt) through [October 2012](2012-10-19/report.txt).
* In 2014–17 the comparison reversed. Only one of six improving readings beat SPY, against six of nine deteriorating readings.
* Among CHEAP entries across the whole sample, both groups struggled. Lower churn accompanied two wins over SPY in 12 starts, higher churn three in 20. Retention alone reveals neither the price of keeping a customer nor the return on network spending. These quarters still share much of their two-year path.

<details>
<summary>Reproduce the retention comparison from the first starts and the original release excerpts</summary>

Run from the repository root. The script uses the dated ledger, saved classifications and outcome labels. The first release available in the ledger supplies an earlier comparison even though it predates the first entry.

```sh
python3 - <<'PY'
from collections import defaultdict
import json, re, statistics
from pathlib import Path

prints = json.loads(Path('retro/facts/VZ.json').read_text())['prints']
groups, seen = defaultdict(list), set()

def retail(p):
    if p['metric'] == 'Retail churn' and 'phone' not in p['quote']:
        return float(re.search(r'(\d+\.\d+) percent', p['quote'])[1])

for path in sorted(Path('staging/retrospective/VZ').glob('*/outcome.json')):
    day = path.parent.name
    i = max(j for j, p in enumerate(prints) if p['published'] <= day)
    if i in seen:
        continue
    seen.add(i)
    horizon = json.loads(path.read_text())['horizons'].get('2y')
    if not horizon or i < 4:
        continue
    now, old = retail(prints[i]), retail(prints[i-4])
    if None in (now, old):
        continue
    direction = 'lower' if now < old else 'higher' if now > old else 'flat'
    state = json.loads((path.parent / 'analysis.json').read_text())['classification']['price_state']
    period = max(y for y in (2008, 2010, 2014, 2018, 2022) if y <= int(day[:4]))
    for group in ('all', str(period), state):
        groups[group, direction].append(horizon['excess_pct'])

for key, data in sorted(groups.items()):
    print(*key, len(data), sum(x > 0 for x in data), statistics.median(data))
PY
```

</details>

## Which assumptions mattered?

These one-change replays keep the valuation date and quote fixed. Counts cover all 989 snapshots unless restricted to completed starts. They measure dependence on inputs. None changes the frozen record.

- **Multiple history.** Five years of P/E data changed 252 states and 214 tiers. In 2019 it moved 36 CHEAP calls to RICH and ten to FAIR. But the same change removed all 16 successful CHEAP readings of 2018. It left the October 2021 loss CHEAP with BEAR still at $51.48.
- **Earnings history.** Positive reported EPS with numerical guidance retained changed 404 states and 427 tiers. All 52 RICH calls of 2012 became CHEAP. In April 2017 the alternative retained the same $3.21 anchor while lifting XBULL from $87.84 to $3,064.84. The reported history includes the recovery from FY2012's $0.31. Percentage rebounds from small profits can dominate the scenario calculation.
- **Forecast basis.** Dropping both sales and EPS guidance changed 99 states and 89 tiers. On January 24, 2024 the $2.75 fallback brought EPP to $30.25 and the state to RICH. Separately, using the issuer's later adjusted earnings history changed 48 states and 151 tiers. On that same date it raised BEAR to $30.40 and moved WATCHLIST to BUY while leaving CHEAP intact.
- **Shares, signals and dividends.** Holding annual shares constant changed 949 scenario sets but just 30 states and 13 tiers. Forcing the five financial signals to BEAR or XBULL with the theme unchanged moved 404 or 154 states respectively and no tiers. Removing modeled cash from the conservative case changed no states or tiers. Realized cash still enters the outcome tests.

Across all eleven tests, including the historical distribution treatment, 171 completed CHEAP starts stayed CHEAP every time. All 52 such entries in 2008–10 held. Of the 68 in 2019–22, only three held and all 68 finished below the full scenario range. A useful question for other carriers is whether a low multiple on adjusted guidance retains its meaning when the historical denominator and business ownership have changed. Verizon alone supplies too few independent episodes to settle it.

### Which forecast assumption moved the decision?

**The earnings definition changed long before it changed the price state.** Starting with the [FY2022 outlook](2022-01-26/report.txt), Verizon's adjusted guidance removed acquisition-related amortization. The alternative carries the latest annual EPS eligible under the historical rules, recomputes the P/E distribution and its annual lows, and leaves the sales outlook alone. This comparison combines the move from a forecast to an actual with the change in accounting basis. The [weekly reports](2024-01-24/report.txt) show each pair under the same entry price.

* Over 104 starts using FY2022 and FY2023 guidance, changing the EPS moved scenario prices every week and changed zero states or tiers.
* Of 151 starts using FY2024–26 guidance, **87 changed state and 82 changed tier**. The first number splits into 38, 41 and eight by forecast year. All 87 moved to RICH, 83 from CHEAP and four from FAIR. On January 24, 2024, the $4.60 outlook gave a 9.0× P/E and $46.00 floor. Carrying the impaired FY2023 figure of $2.75 gave 15.0× and $30.25. The call moved from CHEAP / WATCHLIST to RICH / AVOID.
* Only 47 of those 151 have two-year outcomes, all in the FY2024 group. The alternative gained 17 successful calls but lost 16, finishing at 27 against 26. The [first entry](2024-01-24/outcome.json) and the weeks following it share the same impairment. The comparison offers little evidence for choosing either definition by its historical hit count.

**A minimum revenue target can matter independently of EPS.** The FY2015 outlook set a floor of 4%, then 3% excluding AOL. Replacing just that minimum with reported quarterly growth changed all 52 BASE prices and moved eight RICH states to FAIR. [February 6, 2015](2015-02-06/report.txt) illustrates the difference. Using +6.8% instead of +4% lifted BASE from $53.92 to $56.96. Neither the legacy tier nor the two-year pass/fail result changed on any of the 52 dates. The same outcome can satisfy both FAIR and RICH when the stock falls short of its hurdle and trails SPY by at most 15 points.

These two narrower checks overlap the earlier test that removed both forms of guidance. The [full scorecard](DIAGNOSTICS.md) uses all completed starts, including those outside the affected windows.

### Reproduce the evidence

See the [verification guide](../../../retro/extended_checks.md) for the frozen market cache and the [issuer notes](../../../retro/generators/vz/README.md) for source reconstruction. From the repository root, the first two commands verify the tables and expose their weekly observations. The last two check the paths and reproduce the dated sensitivity comparisons.

```sh
python3 retro/tools/extended_findings.py VZ --check
python3 retro/tools/extended_findings.py VZ --rows
python3 retro/tools/extended_labels.py VZ --cache retro/.cache
python3 retro/tools/extended_review.py VZ sensitivity --details --cache retro/.cache
```
