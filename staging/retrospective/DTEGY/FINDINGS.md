# Deutsche Telekom AG (DTEGY) retrospective findings, 2008–2026

**Hindsight only.** The model missed two sustained advances in Deutsche Telekom's US depositary shares. All 204 two-year closes above the model's most optimistic price came from RICH calls using just two annual earnings figures, FY2010's €0.39 per share and FY2021's €0.87. On [March 1, 2013](2013-03-01/analysis.json), the most optimistic case was $12.64. The [ADR closed at $18.59](2013-03-01/outcome.json) two years later. On [October 14, 2022](2022-10-14/analysis.json), the top case was $23.69. The [exit was $29.99](2022-10-14/outcome.json). Those two groups account for only 261 of 885 completed starts.

When Sprint first entered the consolidated accounts, the model overshot. For a year it extrapolated the jump in reported sales into strong annual earnings growth. The stock finished short of BASE on all 52 starts using those comparisons. Yet 43 of the CHEAP calls held. A merger can add a business to the reported figures once. The model compounded that growth rate for two years.

Across the whole history, CHEAP starts earned a median 24.3% in two years and trailed SPY by a median 5.5 percentage points. Two long stretches supplied 142 of the 152 successful CHEAP weeks. Counting only the first week of each uninterrupted CHEAP call leaves six successes in 18 completed observations.

## Which signal traveled across currency and earnings cycles?

[The rankings and constant-call comparisons](DIAGNOSTICS.md) show how little the pooled price alone explains. Entry price ranked the two-year dollar return at −0.951 in 2008–09 and −0.713 in 2014–17, yet only −0.054 across all 885 completed weeks. Combining years with different earnings bases and dollar exchange rates largely erased the relationship. The operating score also changed direction, from −0.339 in 2014–17 to +0.401 in 2018–21.

A permanent RICH call would have passed 490 times against 472 for the original model. Among the 154 completed entries from 2022 onward it would have passed only 29 times, compared with 74 for the original model and 125 for a permanent CHEAP call. This reversal limits what a high success count under a forced bearish stress can establish.

A five-year P/E history gained 32 and lost 12 out of 885 weekly tests. Across the 65 original run openings the improvement was just two, from 27 to 29 passes. The weekly difference says little about the precision of any particular euro earnings estimate.

## Reading the record

The [weekly series](SERIES.md) covers 989 US trading weeks from January 4, 2008 through December 11, 2026. Each week uses the last session or, after results, the first later session that week if one exists. A release on the last session can enter at that close. The [issuer ledger and source notes](../../../retro/generators/dtegy/README.md) explain the assumption that German disclosures were public by the US close, the possibility of replacement reports and the selective coverage of interim announcements.

The operating score combines year-over-year changes in net revenue, EBITDA, EBIT margin, operating cash margin and profit attributable to the parent. The sixth signal stays neutral. Risks to television and IT services coexist with recurring network revenue, and the historical franchise assessment stays DURABLE at risk 2. Only three annual changes from FY2003–06 set the operating thresholds. Rounding leaves no BASE band for sales and no BULL band for EBITDA. Several profit measures can move together on the same event.

The [price classification](../../../scripts/quality_classify.py) considers downside relative to upside, distance from the earnings power floor, the conservative return and the gap between the adjusted operating score and what the price would require at a 15% annual hurdle. BUY and AVOID are legacy tiers with a separate calculation. Only the price state has an outcome test here.

**All** counts starts. **2y** counts completed two-year windows. The performance columns use those windows, with medians for returns and drawdowns and both extremes for the TR range. **TR** is total return in US dollars, including cash dividends without reinvestment. **vs SPY** gives the difference in total returns in percentage points. **M12–24** compares the average daily close after month 12 through month 24 with entry, excluding dividends. **DD** measures the worst fall from a running closing high, beginning at entry. Dashes mark missing results and single-observation ranges.

**Clear** counts returns at least equal to the compounded 15% annual hurdle, recorded as 32.2% over two years. **Beat** requires strictly positive excess over SPY. **Held** follows each saved test. CHEAP needs either success, RICH needs a miss on the hurdle and a strict lag against SPY, and FAIR needs excess within 15 points either way, inclusive. The tests use separately rounded results.

| Start | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 105 | +2.4 | -24.0 to +60.2 | -6.1 | -7.3 | -34.4 | 21 | 21 | 74 |
| 2010–2013 | 209 | 209 | +30.2 | -20.8 to +91.7 | -7.3 | +11.2 | -25.0 | 100 | 91 | 91 |
| 2014–2017 | 208 | 208 | +6.8 | -6.3 to +27.6 | -17.3 | +0.2 | -19.6 | 0 | 30 | 144 |
| 2018–2021 | 209 | 209 | +19.5 | -18.5 to +63.3 | -7.0 | +5.1 | -25.8 | 41 | 71 | 89 |
| 2022–2026 | 258 | 154 | +47.7 | -1.5 to +95.5 | +10.3 | +28.9 | -20.8 | 121 | 98 | 74 |
| All | 989 | 885 | +16.8 | -24.0 to +95.5 | -7.4 | +5.6 | -25.2 | 283 | 311 | 472 |
| CHEAP | 377 | 285 | +24.3 | -18.5 to +95.5 | -5.5 | +12.4 | -25.8 | 108 | 109 | 152 |
| FAIR | 96 | 93 | +7.6 | -8.4 to +54.1 | -17.9 | +2.8 | -31.3 | 21 | 21 | 27 |
| RICH | 516 | 507 | +11.2 | -24.0 to +91.7 | -6.8 | +2.1 | -25.0 | 154 | 181 | 293 |

### What counted as a success

| State | 2y | Both | Hurdle only | SPY only | Neither | TR < 0 | M12–24 < 0 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 285 | 65 | 43 | 44 | 133 | 10 | 33 |
| FAIR | 93 | 13 | 8 | 8 | 64 | 12 | 30 |
| RICH | 507 | 122 | 32 | 59 | 294 | 111 | 228 |
| All | 885 | 200 | 83 | 111 | 491 | 133 | 291 |

Only 65 of 285 completed CHEAP starts achieved both objectives. The other 87 successes split almost evenly between beating the benchmark and clearing the hurdle alone. Rounding matters at the boundary. The [March 28, 2008 result](2008-03-28/outcome.json) shows a loss of 7.8% with excess rounded to zero. That explains why one of 294 RICH starts achieving neither objective failed the strict lag test.

**Cash often determined whether the investor lost money.** On 314 starts the two-year ADR close was below entry. Cash left 178 of those starts with a positive TR, three at zero to reported precision and 133 negative. The return calculation credits the market feed's dollar distributions with ex-dates after entry through exit. Annual ex-dates move. The 885 windows include 20 with just one distribution, 841 with two and 24 with three.

### Projected prices and the earnings power floor

The [model](../../../retro/templates/dtegy_engine.py.tmpl) compounds earnings for two years and applies four percentiles of the ADR's own P/E history, up to ten years. **BEAR** uses the worst consecutive annual earnings change capped at zero and the 10th percentile. **BASE** uses the latest quarter's reported sales growth plus annualized net share shrinkage and the median multiple. The ledger contains no comparable IFRS EPS midpoint, consolidated sales growth midpoint or operating margin step. **BULL** uses annualized earnings growth between eligible endpoints and the 75th percentile. **XBULL** uses the best run between earnings figures two years apart and the 90th percentile. Growth in the last two cases cannot fall below the preceding case.

A landing is the projected price closest to the final close, excluding cash. Below and above count endpoints outside the entire range. The earnings power floor (**EPP**) multiplies the earnings estimate by the median of annual P/E lows rounded down to a whole multiple. **Fell through** counts starts at or above the floor with at least one later close strictly below that fixed dollar amount.

| Start | 2y | BEAR | BASE | BULL | XBULL | Below all | Above all | Below EPP at entry | Fell through |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 0 | 100 | 5 | 0 | 0 | 0 | 0 | 85/105 |
| 2010–2013 | 209 | 0 | 62 | 19 | 128 | 0 | 126 | 0 | 90/209 |
| 2014–2017 | 208 | 20 | 124 | 13 | 51 | 0 | 45 | 0 | 0/208 |
| 2018–2021 | 209 | 51 | 149 | 9 | 0 | 0 | 0 | 19 | 190/190 |
| 2022–2026 | 154 | 0 | 93 | 24 | 37 | 0 | 33 | 80 | 23/74 |
| All | 885 | 71 | 528 | 70 | 216 | 0 | 204 | 99 | 388/786 |

No endpoint fell below the full range. Very low BEAR prices made that test easy to pass in some years. Nearly half of the 786 starts eligible for the floor test broke through it. All 208 starts in 2014–17 stayed above their floors. All 190 eligible starts in 2018–21 fell through.

In each period below, the first table groups starts by state, then by year, state and tier. The second follows the reported quarter and the annual diluted EPS in euros that the model carried forward. The linked date opens the first observation in each group within that period. Prices, currency and other inputs can change inside a group. Both tables describe the same weeks.

## 2008–2009 · A warning through the decline, then three calls on one report

**All 52 starts in 2008 were RICH.** Forty lost money and 39 held. The [January 4 ADR close](2008-01-04/analysis.json) was $21.97, or 20.2 times FY2006 earnings converted at $1.4727 per euro. The [two-year close](2008-01-04/outcome.json) was $15.17. Cash of $2.29 limited the loss to 20.5%, while the average close during year two was 41.3% below entry. The $16.35 floor offered little protection on the way to $10.87 in April 2009.

Every 2008 endpoint landed nearest BASE. On the first date, a fall in earnings from €1.31 to €0.74 between FY2005 and FY2006 supplied the only annual change. Compounding that 43.5% decline twice put BEAR at $3.99, leaving considerable room for a loss to land near the $19.09 BASE.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008–2009 | 105 | 105 | +2.4 | -24.0 to +60.2 | -6.1 | -7.3 | -34.4 | 21 | 21 | 74 |
| CHEAP | 9 | 9 | +26.7 | +4.1 to +60.2 | -0.3 | +10.8 | -31.3 | 4 | 3 | 6 |
| FAIR | 29 | 29 | +28.9 | -7.4 to +54.1 | -12.6 | +6.6 | -31.3 | 14 | 6 | 17 |
| RICH | 67 | 67 | -7.8 | -24.0 to +43.8 | -5.9 | -17.9 | -36.1 | 3 | 12 | 51 |
| 2008 · RICH · AVOID | 52 | 52 | -10.2 | -24.0 to +30.2 | -4.3 | -21.8 | -39.0 | 0 | 12 | 39 |
| 2009 · RICH · AVOID | 15 | 15 | +17.2 | -10.1 to +43.8 | -34.9 | -2.4 | -31.3 | 3 | 0 | 12 |
| 2009 · FAIR · WATCHLIST | 18 | 18 | +7.9 | -5.4 to +54.1 | -16.1 | +4.0 | -32.5 | 5 | 1 | 8 |
| 2009 · CHEAP · WATCHLIST | 6 | 6 | +17.8 | +4.1 to +60.2 | -0.2 | +8.9 | -31.3 | 1 | 2 | 3 |
| 2009 · FAIR · ACCUMULATE | 9 | 9 | +45.9 | +40.3 to +53.8 | +0.8 | +19.3 | -31.3 | 9 | 5 | 9 |
| 2009 · CHEAP · ACCUMULATE | 3 | 3 | +50.4 | +48.5 to +53.4 | -4.6 | +23.7 | -31.3 | 3 | 1 | 3 |
| 2009 · FAIR · AVOID | 2 | 2 | -5.1 | -7.4 to -2.8 | -19.1 | -6.9 | -34.4 | 0 | 0 | 0 |

**The April 2009 outlook cut arrived between full reports.** The [April 17 snapshot](2009-04-17/analysis.json) was RICH at $12.73. On April 21 management indicated preliminary sales growth around 6% including OTE and an expected 2–4% fall in adjusted EBITDA. The [April 24 report](2009-04-24/report.txt) recorded the news, kept the Q4 operating score of 2.95 and classified the ADR as FAIR at $11.79. [May 1](2009-05-01/analysis.json) was CHEAP at $11.02 on the same score. BASE moved just 13 cents across the three observations.

The respective total returns were 43.8%, 54.1% and 60.2%. All three lagged SPY. The [last start](2009-05-01/outcome.json) missed it by just 0.1 point despite collecting only $1.05 in cash against $2.10 for the April 24 start. The April 28 ex-date fell between the entries. Some of the apparent price improvement came with a lost distribution. Once [Q1 arrived](2009-05-08/report.txt), sales growth was 6.2% but parent profit had swung from €924 million to a €1,124 million loss. The score fell to 1.95 and the price state returned to FAIR.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2008-01-04](2008-01-04/analysis.json) · Q3 2007 · FY2006 €0.74 | 8 | 8 | -21.4 | -24.0 to -18.6 | -5.0 | -35.1 | -46.5 | 0 | 0 | 8 |
| [2008-02-29](2008-02-29/analysis.json) · Q4 2007 · FY2006 €0.74 | 10 | 10 | -11.3 | -19.7 to -4.5 | -2.8 | -26.6 | -41.0 | 0 | 2 | 7 |
| [2008-05-09](2008-05-09/analysis.json) · Q1 2008 · FY2006 €0.74 | 13 | 13 | -15.9 | -23.9 to -9.1 | -2.0 | -22.3 | -39.5 | 0 | 2 | 11 |
| [2008-08-08](2008-08-08/analysis.json) · Q2 2008 · FY2006 €0.74 | 13 | 13 | -1.8 | -9.2 to +30.2 | +1.2 | -16.0 | -33.3 | 0 | 8 | 5 |
| [2008-11-07](2008-11-07/analysis.json) · Q3 2008 · FY2006 €0.74 | 16 | 16 | +10.3 | -3.5 to +31.1 | -41.2 | -5.9 | -31.3 | 0 | 0 | 16 |
| [2009-02-27](2009-02-27/analysis.json) · Q4 2008 · FY2006 €0.74 | 10 | 10 | +40.0 | +28.5 to +60.2 | -24.9 | +6.7 | -31.3 | 8 | 0 | 2 |
| [2009-05-08](2009-05-08/analysis.json) · Q1 2009 · FY2006 €0.74 | 13 | 13 | +46.1 | +36.9 to +53.8 | +0.8 | +19.8 | -31.3 | 13 | 7 | 13 |
| [2009-08-07](2009-08-07/analysis.json) · Q2 2009 · FY2006 €0.74 | 13 | 13 | +6.8 | -5.4 to +26.7 | -10.8 | +3.2 | -34.4 | 0 | 2 | 7 |
| [2009-11-06](2009-11-06/analysis.json) · Q3 2009 · FY2006 €0.74 | 9 | 9 | -5.0 | -10.1 to +3.6 | -19.7 | -6.5 | -34.4 | 0 | 0 | 5 |

## 2010–2013 · Four years on an annual profit that barely qualified

**The venue changed in 2010.** One American depositary receipt (ADR) continued to represent one ordinary share. [June 18](2010-06-18/model.py) was the last NYSE week under DT. OTCQX trading under DTEGY began June 21. The [June 25 model](2010-06-25/model.py) used the same €0.74 earnings and $11.70 BASE. The closes were $11.83 and $11.97. Both warnings held, with returns of 2.4% and 2.7% after $1.90 in distributions. All 52 starts that year lagged SPY. The continuous dollar history needs no split adjustment, though OTC spreads and liquidity limit what a closing-price comparison can establish about execution.

**A €13 million margin decided the next annual estimate.** The model retains IFRS diluted EPS unless the company loses money or reported parent profit falls outside half to twice profit adjusted for special factors. Recurring workforce costs make the adjustments debatable. FY2007–09 all failed the screen. FY2010 profit was €1,695 million against €3,364 million adjusted, just above the €1,682 million threshold.

On [February 18, 2011](2011-02-18/analysis.json), the ADR cost $13.68, or 13.6 times the carried FY2006 earnings. On [February 25](2011-02-25/report.txt) the price fell to $13.35 but the multiple rose to 24.9 times FY2010's €0.39. BASE fell from $12.46 to $8.87. The quarter looked even worse in percentages. A €3 million loss in the comparison quarter grew to €582 million, a change of −19,300% using the absolute prior loss as denominator. The two entries each lost 6.1% including cash. Both warnings held.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2010–2013 | 209 | 209 | +30.2 | -20.8 to +91.7 | -7.3 | +11.2 | -25.0 | 100 | 91 | 91 |
| FAIR | 10 | 10 | +6.7 | -8.4 to +11.8 | -21.4 | +6.2 | -34.4 | 0 | 0 | 1 |
| RICH | 199 | 199 | +32.3 | -20.8 to +91.7 | -6.0 | +11.7 | -25.0 | 100 | 91 | 90 |
| 2010 · RICH · AVOID | 42 | 42 | +2.1 | -10.0 to +9.5 | -24.9 | -10.5 | -42.3 | 0 | 0 | 42 |
| 2010 · FAIR · AVOID | 2 | 2 | -1.8 | -8.4 to +4.8 | -24.1 | -1.8 | -34.4 | 0 | 0 | 0 |
| 2010 · FAIR · WATCHLIST | 8 | 8 | +7.6 | -0.9 to +11.8 | -20.0 | +7.0 | -34.4 | 0 | 0 | 1 |
| 2011 · RICH · AVOID | 52 | 52 | +0.2 | -20.8 to +66.7 | -26.5 | -15.4 | -38.0 | 15 | 3 | 37 |
| 2012 · RICH · AVOID | 52 | 52 | +55.6 | +28.0 to +90.3 | +12.8 | +34.0 | -19.8 | 47 | 41 | 5 |
| 2013 · RICH · AVOID | 53 | 53 | +53.4 | +11.7 to +91.7 | +24.4 | +34.5 | -25.0 | 38 | 47 | 6 |

**All 105 starts in 2012 and 2013 closed above XBULL.** Only eleven RICH calls held. In [November 2012](2012-11-09/report.txt), quarterly parent profit had fallen from €1,069 million to a €6,900 million loss. At $10.61, the ADR still appeared expensive at 21.4 times the old estimate. The [two-year result](2012-11-09/outcome.json) was +56.0%, with the average close in year two already 50.4% above entry.

The [March 1, 2013 model](2013-03-01/model.py) shows how little usable history remained after the FY2012 loss. Only FY2005, FY2006 and FY2010 supplied earnings. There was no eligible pair two years apart. BASE, BULL and XBULL all projected $0.49 per share, with multiples alone separating them. A $10.54 entry produced a 91.7% total return and beat SPY by 48.5 points. Across the two years of starts, 88 beat SPY and 85 cleared the hurdle. The gains were visible well before the final close, with median M12–24 of +34.1%.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2010-01-08](2010-01-08/analysis.json) · Q3 2009 · FY2006 €0.74 | 7 | 7 | +4.8 | -9.0 to +8.0 | -22.7 | +1.8 | -34.4 | 0 | 0 | 1 |
| [2010-02-26](2010-02-26/analysis.json) · Q4 2009 · FY2006 €0.74 | 11 | 11 | +3.1 | -1.4 to +11.8 | -20.3 | -0.4 | -34.4 | 0 | 0 | 9 |
| [2010-05-13](2010-05-13/analysis.json) · Q1 2010 · FY2006 €0.74 | 12 | 12 | +2.8 | -3.0 to +11.4 | -23.1 | +2.3 | -42.3 | 0 | 0 | 11 |
| [2010-08-06](2010-08-06/analysis.json) · Q2 2010 · FY2006 €0.74 | 13 | 13 | +2.5 | -7.3 to +9.5 | -28.6 | -13.7 | -42.3 | 0 | 0 | 13 |
| [2010-11-05](2010-11-05/analysis.json) · Q3 2010 · FY2006 €0.74 | 16 | 16 | +0.2 | -10.0 to +8.5 | -18.3 | -13.8 | -42.3 | 0 | 0 | 16 |
| [2011-02-25](2011-02-25/analysis.json) · Q4 2010 · FY2010 €0.39 | 10 | 10 | -16.1 | -20.8 to -5.5 | -37.8 | -26.5 | -42.3 | 0 | 0 | 10 |
| [2011-05-06](2011-05-06/analysis.json) · Q1 2011 · FY2010 €0.39 | 13 | 13 | -8.4 | -13.8 to -3.6 | -38.7 | -23.4 | -38.3 | 0 | 0 | 13 |
| [2011-08-05](2011-08-05/analysis.json) · Q2 2011 · FY2010 €0.39 | 14 | 14 | +32.8 | -1.4 to +42.8 | -14.5 | -6.4 | -28.1 | 8 | 0 | 6 |
| [2011-11-11](2011-11-11/analysis.json) · Q3 2011 · FY2010 €0.39 | 15 | 15 | +54.9 | +31.4 to +66.7 | +15.1 | +12.4 | -22.1 | 14 | 10 | 1 |
| [2012-02-24](2012-02-24/analysis.json) · Q4 2011 · FY2010 €0.39 | 11 | 11 | +55.3 | +45.9 to +68.9 | +15.4 | +20.4 | -20.8 | 11 | 11 | 0 |
| [2012-05-11](2012-05-11/analysis.json) · Q1 2012 · FY2010 €0.39 | 13 | 13 | +76.5 | +54.9 to +90.3 | +25.8 | +41.2 | -19.8 | 13 | 13 | 0 |
| [2012-08-10](2012-08-10/analysis.json) · Q2 2012 · FY2010 €0.39 | 13 | 13 | +36.7 | +28.0 to +51.0 | -7.3 | +34.1 | -19.8 | 8 | 2 | 5 |
| [2012-11-09](2012-11-09/analysis.json) · Q3 2012 · FY2010 €0.39 | 16 | 16 | +58.8 | +44.2 to +83.9 | +10.7 | +42.7 | -25.0 | 16 | 16 | 0 |
| [2013-03-01](2013-03-01/analysis.json) · Q4 2012 · FY2010 €0.39 | 10 | 10 | +77.9 | +68.4 to +91.7 | +39.8 | +45.8 | -25.0 | 10 | 10 | 0 |
| [2013-05-09](2013-05-09/analysis.json) · Q1 2013 · FY2010 €0.39 | 13 | 13 | +60.9 | +56.8 to +66.4 | +29.7 | +40.6 | -25.0 | 13 | 13 | 0 |
| [2013-08-09](2013-08-09/analysis.json) · Q2 2013 · FY2010 €0.39 | 13 | 13 | +35.5 | +15.6 to +51.8 | +14.0 | +22.3 | -25.0 | 7 | 11 | 2 |
| [2013-11-08](2013-11-08/analysis.json) · Q3 2013 · FY2010 €0.39 | 9 | 9 | +19.9 | +11.7 to +27.7 | +1.4 | +11.5 | -25.0 | 0 | 5 | 4 |

## 2014–2017 · A nearly flat ADR could hide a large gain in euros

Each historical multiple uses the applicable annual EPS from the vintage known at valuation, translated at that trading day's latest available [ECB fixing](../../../retro/generators/dtegy/eurusd.csv). The latest rate carries across ECB holidays. The projection holds entry FX fixed. This matters both to the model's view of a reasonable multiple and to the investor's eventual dollar return.

On [February 28, 2014](2014-02-28/model.py) the ADR closed at $16.87 with the euro at $1.3813. The [exit close](2014-02-28/outcome.json) was $16.84 at $1.1006 per euro. Dividing each price by its own fixing gives an increase from about €12.21 to €15.30, or 25.3%. In dollars the price fell 0.2%. Cash brought TR to +7.2%. All 51 starts that year had positive price changes expressed in euros, while twelve lost ground in dollars. These conversions describe the US closes. Frankfurt closes at a different hour, and a currency hedge would have its own costs.

**The old earnings finally left the estimate in 2015.** FY2013's €0.21 had also failed the profit screen. Compare [February 20](2015-02-20/analysis.json) with [February 27](2015-02-27/analysis.json), when FY2014's €0.65 entered. P/E fell from 41.2 to 25.4 times even as price rose 44 cents. The top projection rose from $14.36 to $21.84. Exit prices only twelve cents apart produced an above-range landing and a BASE landing. Both warnings held. Across the full 209 starts using €0.39, 171 exits exceeded every projection.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014–2017 | 208 | 208 | +6.8 | -6.3 to +27.6 | -17.3 | +0.2 | -19.6 | 0 | 30 | 144 |
| CHEAP | 9 | 9 | +11.2 | +3.7 to +22.7 | -24.5 | +6.3 | -25.2 | 0 | 0 | 0 |
| FAIR | 31 | 31 | +3.2 | -5.1 to +12.0 | -28.4 | -0.1 | -25.2 | 0 | 0 | 6 |
| RICH | 168 | 168 | +7.3 | -6.3 to +27.6 | -16.2 | -0.7 | -19.6 | 0 | 30 | 138 |
| 2014 · RICH · AVOID | 51 | 51 | +11.9 | -5.1 to +27.6 | +0.9 | +8.2 | -22.7 | 0 | 27 | 24 |
| 2015 · RICH · AVOID | 53 | 53 | +8.5 | -1.3 to +20.0 | -16.1 | -2.4 | -19.3 | 0 | 3 | 50 |
| 2016 · RICH · AVOID | 7 | 7 | +10.3 | +4.3 to +13.2 | -40.3 | +6.6 | -16.7 | 0 | 0 | 7 |
| 2016 · FAIR · ACCUMULATE | 12 | 12 | +4.2 | +0.2 to +12.0 | -29.5 | +1.7 | -25.2 | 0 | 0 | 2 |
| 2016 · FAIR · WATCHLIST | 11 | 11 | +0.1 | -5.1 to +9.0 | -35.4 | +0.3 | -21.9 | 0 | 0 | 2 |
| 2016 · CHEAP · ACCUMULATE | 1 | 1 | +9.9 | — | -24.5 | +4.8 | -21.9 | 0 | 0 | 0 |
| 2016 · CHEAP · BUY | 8 | 8 | +13.7 | +3.7 to +22.7 | -21.2 | +6.3 | -25.2 | 0 | 0 | 0 |
| 2016 · RICH · WATCHLIST | 3 | 3 | +0.7 | -0.2 to +3.4 | -34.2 | -1.5 | -25.2 | 0 | 0 | 3 |
| 2016 · RICH · ACCUMULATE | 4 | 4 | +5.1 | +3.7 to +7.9 | -32.1 | +1.0 | -25.2 | 0 | 0 | 4 |
| 2016 · RICH · BUY | 6 | 6 | +10.2 | +3.3 to +15.9 | -26.1 | +4.8 | -25.2 | 0 | 0 | 6 |
| 2017 · FAIR · WATCHLIST | 7 | 7 | +4.1 | -0.0 to +6.9 | -18.0 | -5.5 | -25.2 | 0 | 0 | 2 |
| 2017 · FAIR · ACCUMULATE | 1 | 1 | +2.6 | — | -18.5 | -3.5 | -25.2 | 0 | 0 | 0 |
| 2017 · RICH · AVOID | 44 | 44 | +1.9 | -6.3 to +12.3 | -21.7 | -7.2 | -19.5 | 0 | 0 | 44 |

**A three-cent price move accompanied the end of 299 consecutive RICH weeks.** On [February 19, 2016](2016-02-19/report.txt) BEAR was $3.93. One week later the FY2005–06 earnings decline had rolled out. The only consecutive pair now went from €0.65 to €0.71, so BEAR growth reached its zero cap. With the same 17.1 times exit multiple, [BEAR rose to $13.34](2016-02-26/report.txt). The stock moved from $16.87 to $16.84. FAIR replaced RICH and the [result](2016-02-26/outcome.json) lagged SPY by 41.3 points. All nine CHEAP calls later in 2016 missed both objectives.

On [March 3, 2017](2017-03-03/report.txt), FY2016 EPS of €0.58 restored a measurable decline. BEAR dropped to $7.46 from $13.65 a week earlier. All 51 starts from that date through February 16, 2018 were RICH and all held. Median TR was still positive at 1.9%. The model did well identifying relative weakness on these dates even though the closest price was BASE every time.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2014-01-10](2014-01-10/analysis.json) · Q3 2013 · FY2010 €0.39 | 8 | 8 | +8.0 | +6.9 to +15.5 | +0.8 | +6.6 | -25.0 | 0 | 5 | 3 |
| [2014-03-07](2014-03-07/analysis.json) · Q4 2013 · FY2010 €0.39 | 9 | 9 | +19.3 | +12.7 to +21.7 | +2.4 | +11.8 | -25.0 | 0 | 8 | 1 |
| [2014-05-09](2014-05-09/analysis.json) · Q1 2014 · FY2010 €0.39 | 13 | 13 | +8.4 | -5.1 to +11.9 | -5.2 | +2.8 | -25.0 | 0 | 0 | 13 |
| [2014-08-08](2014-08-08/analysis.json) · Q2 2014 · FY2010 €0.39 | 13 | 13 | +21.6 | +12.3 to +27.6 | +7.8 | +16.5 | -18.5 | 0 | 13 | 0 |
| [2014-11-07](2014-11-07/analysis.json) · Q3 2014 · FY2010 €0.39 | 16 | 16 | +8.6 | -1.8 to +17.6 | -4.2 | +2.9 | -19.6 | 0 | 3 | 13 |
| [2015-02-27](2015-02-27/analysis.json) · Q4 2014 · FY2014 €0.65 | 11 | 11 | +1.2 | -1.3 to +3.9 | -16.6 | -8.8 | -19.6 | 0 | 0 | 11 |
| [2015-05-14](2015-05-14/analysis.json) · Q1 2015 · FY2014 €0.65 | 12 | 12 | +11.1 | +5.0 to +20.0 | -7.8 | -4.7 | -19.3 | 0 | 1 | 11 |
| [2015-08-07](2015-08-07/analysis.json) · Q2 2015 · FY2014 €0.65 | 13 | 13 | +11.2 | +2.5 to +16.6 | -18.2 | -1.3 | -19.1 | 0 | 0 | 13 |
| [2015-11-06](2015-11-06/analysis.json) · Q3 2015 · FY2014 €0.65 | 16 | 16 | +7.2 | +2.3 to +13.2 | -30.2 | +2.2 | -17.5 | 0 | 0 | 16 |
| [2016-02-26](2016-02-26/analysis.json) · Q4 2015 · FY2015 €0.71 | 10 | 10 | +2.5 | -1.2 to +8.0 | -31.8 | +1.7 | -21.9 | 0 | 0 | 0 |
| [2016-05-05](2016-05-05/analysis.json) · Q1 2016 · FY2015 €0.71 | 14 | 14 | +4.0 | -5.1 to +11.2 | -31.1 | +2.2 | -25.2 | 0 | 0 | 0 |
| [2016-08-12](2016-08-12/analysis.json) · Q2 2016 · FY2015 €0.71 | 13 | 13 | +6.1 | -0.2 to +15.9 | -32.6 | +2.3 | -25.2 | 0 | 0 | 13 |
| [2016-11-11](2016-11-11/analysis.json) · Q3 2016 · FY2015 €0.71 | 16 | 16 | +7.2 | -0.0 to +22.7 | -10.9 | -3.5 | -25.2 | 0 | 0 | 6 |
| [2017-03-03](2017-03-03/analysis.json) · Q4 2016 · FY2016 €0.58 | 10 | 10 | +8.7 | +3.5 to +12.3 | -16.7 | -4.7 | -25.2 | 0 | 0 | 10 |
| [2017-05-12](2017-05-12/analysis.json) · Q1 2017 · FY2016 €0.58 | 12 | 12 | -0.1 | -6.3 to +6.2 | -23.4 | -11.2 | -19.6 | 0 | 0 | 12 |
| [2017-08-04](2017-08-04/analysis.json) · Q2 2017 · FY2016 €0.58 | 14 | 14 | +0.1 | -3.3 to +7.0 | -22.3 | -8.1 | -19.2 | 0 | 0 | 14 |
| [2017-11-10](2017-11-10/analysis.json) · Q3 2017 · FY2016 €0.58 | 8 | 8 | +2.2 | -0.2 to +5.0 | -21.1 | -5.0 | -17.4 | 0 | 0 | 8 |

## 2018–2021 · One low, then a year of misleading growth comparisons

**An anniversary can coincide with the worst close.** The [March 16, 2018 entry](2018-03-16/analysis.json) was CHEAP at $16.45 on FY2017 EPS of €0.74, just above the $16.38 floor. The [average price in year two](2018-03-16/outcome.json) was 1.7% above entry. The final close was $11.82 on March 16, 2020, the lowest in the window. Even with $1.58 of cash the loss was 18.5%, the worst CHEAP return in the series.

**A ticker collision changed the apparent peak.** In the original DTEGY feed, all twelve closes from October 16 through 31, 2019 match Dynatrace, which trades under the former Telekom symbol DT. On October 31 those quotes showed $20.23 against $17.59 for the ADR. The [replacement prices](../../../retro/generators/dtegy/adr_october_2019.csv) use [Macrotrends' Deutsche Telekom history](../../../retro/generators/dtegy/README.md#october-2019-quote-correction) throughout the model and outcome calculations. That puts the [October 25 entry](2019-10-25/analysis.json) at $17.62, extending the CHEAP run that began in January.

All 52 starts in 2019 shared the $11.82 low. The first 42 captured the fall from $18.06 on October 23, a 34.6% drawdown. The other ten saw a 34.1% drawdown from $17.93 on February 20, 2020. Every one finished ahead in dollars and behind SPY. FY2018 earnings of €0.46 failed the screen, keeping €0.74 in use. The [August 9 assessment](2019-08-09/analysis.json) got unusually close on price. BASE was $20.74 against a [final $20.99](2019-08-09/outcome.json). Cash lifted the price gain of 30.0% past the hurdle to 38.5%, still 16.9 points behind the benchmark.

An entry [four days after the low](2020-03-20/outcome.json) earned 58.6%, almost identical to the 58.1% gain to the average price during year two. The lag against SPY was even larger at 40.6 points. These two examples help explain why success against an absolute return target is a weak measure of selection through a market recovery.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018–2021 | 209 | 209 | +19.5 | -18.5 to +63.3 | -7.0 | +5.1 | -25.8 | 41 | 71 | 89 |
| CHEAP | 174 | 174 | +20.9 | -18.5 to +63.3 | -8.1 | +5.3 | -34.1 | 34 | 52 | 76 |
| FAIR | 18 | 18 | +16.9 | +3.5 to +45.4 | +13.8 | +8.8 | -20.8 | 4 | 12 | 3 |
| RICH | 17 | 17 | +5.5 | -1.7 to +38.2 | -2.4 | -2.1 | -20.8 | 3 | 7 | 10 |
| 2018 · RICH · AVOID | 4 | 4 | -0.1 | -1.7 to +2.2 | -20.8 | -6.1 | -17.2 | 0 | 0 | 4 |
| 2018 · RICH · WATCHLIST | 3 | 3 | +11.6 | +3.3 to +13.2 | -17.4 | +2.8 | -14.5 | 0 | 0 | 3 |
| 2018 · CHEAP · BUY | 35 | 35 | +13.7 | -18.5 to +24.2 | -5.3 | +1.1 | -34.6 | 0 | 4 | 4 |
| 2018 · RICH · ACCUMULATE | 1 | 1 | +5.5 | — | -22.4 | -3.3 | -34.6 | 0 | 0 | 1 |
| 2018 · FAIR · BUY | 1 | 1 | +3.5 | — | -22.1 | -1.5 | -34.6 | 0 | 0 | 0 |
| 2018 · CHEAP · ACCUMULATE | 4 | 4 | +15.1 | +12.4 to +17.1 | -33.7 | -3.4 | -34.6 | 0 | 0 | 0 |
| 2018 · FAIR · ACCUMULATE | 4 | 4 | +10.9 | +10.3 to +15.7 | -27.4 | -5.8 | -34.6 | 0 | 0 | 0 |
| 2019 · FAIR · ACCUMULATE | 1 | 1 | +16.1 | — | -34.5 | -4.8 | -34.6 | 0 | 0 | 0 |
| 2019 · CHEAP · ACCUMULATE | 34 | 34 | +28.4 | +15.2 to +42.0 | -21.5 | +9.4 | -34.6 | 9 | 0 | 9 |
| 2019 · CHEAP · BUY | 17 | 17 | +22.6 | +16.7 to +44.2 | -24.6 | +3.7 | -34.6 | 4 | 0 | 4 |
| 2020 · CHEAP · BUY | 49 | 49 | +21.7 | +8.0 to +63.3 | -3.5 | +14.7 | -25.8 | 15 | 19 | 30 |
| 2020 · CHEAP · ACCUMULATE | 4 | 4 | +21.9 | +15.7 to +28.7 | -13.0 | +19.4 | -34.1 | 0 | 0 | 0 |
| 2021 · CHEAP · BUY | 31 | 31 | +24.0 | +1.5 to +34.0 | +19.9 | +1.4 | -25.8 | 6 | 29 | 29 |
| 2021 · RICH · AVOID | 4 | 4 | +1.1 | +0.1 to +6.9 | +0.1 | -3.2 | -25.3 | 0 | 2 | 2 |
| 2021 · FAIR · WATCHLIST | 8 | 8 | +18.3 | +10.6 to +38.0 | +18.0 | +11.7 | -20.8 | 1 | 8 | 3 |
| 2021 · RICH · WATCHLIST | 5 | 5 | +33.7 | +13.4 to +38.2 | +34.5 | +18.0 | -20.8 | 3 | 5 | 0 |
| 2021 · FAIR · ACCUMULATE | 4 | 4 | +41.0 | +22.6 to +45.4 | +37.2 | +23.4 | -20.8 | 3 | 4 | 0 |

**Sprint changed which companies were in the comparison.** T-Mobile US closed the combination on April 1, 2020. The [August 7 model](2020-08-07/analysis.json) still used Q1 sales growth of 2.3%. The [August 14 report](2020-08-14/report.txt) used Q2 growth of 37.5%, including Sprint only in the current quarter. The euro barely moved, from $1.1817 to $1.1813. BASE went from $20.79 to $37.80 as the model compounded earnings at 36.5% annually. The [exit price](2020-08-14/outcome.json) of $19.22 was nearest BEAR even with a 13.7% total return.

The [August 14 operating figures](2020-08-14/report.txt) already gave reasons to question that extrapolation. Quarterly EBITDA rose €3,325m year over year, while operating cash fell €450m and parent profit fell €190m. Half-year sales grew 20.0%. Substituting that rate alone brought BASE down to $28.77, still $9.55 above the eventual close. Even the half-year comparison included one quarter with Sprint in only the current period.

Through August 6, 2021, all 52 starts on the four quarters with unequal coverage were CHEAP. BASE exceeded the eventual close by a median $13.63 and at least $8.00. Of 43 BEAR landings, 34 still satisfied the CHEAP test. Just seven of the 52 starts cleared the hurdle. Beating SPY accounted for all 43 successful calls, including those seven.

The operating score assigned BEAR an average weight of just 3.6% across those 52 weekly observations. The reverse happened in 2012–13, when XBULL received an average of 7.4% and every endpoint landed there. These are averages of the weekly Proxy percentages in the scenario tables. A nearest-price label depends on the spacing of the scenarios, and the same quarterly weights recur for weeks. The gaps illustrate how poorly the weights described these episodes. They cannot establish long-run probabilities.

On [August 6, 2021](2021-08-06/report.txt) the model was extrapolating 32.3% quarterly sales growth. [One week later](2021-08-13/report.txt), Sprint appeared on both sides. Sales growth was −1.7% and BASE dropped from $35.08 to $19.31. The verdict flipped from CHEAP to RICH. Both held. The [earlier entry](2021-08-06/outcome.json) beat SPY by 1.9 points and the [later one](2021-08-13/outcome.json) trailed by 2.4 points. The two exit prices differed by two cents.

**Which currency defines the floor?** All 52 starts in 2021 reached their lowest dollar close on March 7, 2022. For August 6, the $16.44 low broke the $17.66 floor. Translate both at their respective ECB rates and the comparison becomes €15.09 against €14.96. Only one 2021 start, [February 26](2021-02-26/analysis.json), breached in euros. Its lowest translated price occurred on March 4, 2021.

Across all 786 eligible starts, translating the floor at entry and each subsequent close at its own rate leaves 271 breaches common to both tests, 117 only in dollars and twelve only in euros. This separates some of the currency effect on the floor test. The ADR holder still faced the full dollar drawdown, and currency translation still affected the group's reported operating results.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2018-01-05](2018-01-05/analysis.json) · Q3 2017 · FY2016 €0.58 | 7 | 7 | +2.2 | -1.7 to +13.2 | -19.5 | -4.8 | -16.6 | 0 | 0 | 7 |
| [2018-02-23](2018-02-23/analysis.json) · Q4 2017 · FY2017 €0.74 | 11 | 11 | -11.5 | -18.5 to +17.6 | -12.7 | +1.0 | -34.6 | 0 | 1 | 1 |
| [2018-05-10](2018-05-10/analysis.json) · Q1 2018 · FY2017 €0.74 | 13 | 13 | +13.7 | -4.3 to +19.2 | -5.2 | +0.2 | -34.6 | 0 | 1 | 1 |
| [2018-08-10](2018-08-10/analysis.json) · Q2 2018 · FY2017 €0.74 | 13 | 13 | +17.1 | +3.5 to +24.2 | -4.8 | +1.1 | -34.6 | 0 | 2 | 3 |
| [2018-11-09](2018-11-09/analysis.json) · Q3 2018 · FY2017 €0.74 | 15 | 15 | +16.1 | +10.3 to +22.7 | -28.6 | -3.1 | -34.6 | 0 | 0 | 0 |
| [2019-02-22](2019-02-22/analysis.json) · Q4 2018 · FY2017 €0.74 | 11 | 11 | +23.8 | +16.7 to +28.8 | -22.5 | +2.3 | -34.6 | 0 | 0 | 0 |
| [2019-05-10](2019-05-10/analysis.json) · Q1 2019 · FY2017 €0.74 | 13 | 13 | +32.3 | +28.0 to +35.4 | -17.8 | +6.3 | -34.6 | 7 | 0 | 7 |
| [2019-08-09](2019-08-09/analysis.json) · Q2 2019 · FY2017 €0.74 | 13 | 13 | +31.6 | +15.2 to +44.2 | -19.9 | +15.0 | -34.6 | 6 | 0 | 6 |
| [2019-11-08](2019-11-08/analysis.json) · Q3 2019 · FY2017 €0.74 | 15 | 15 | +21.2 | +16.5 to +28.7 | -29.8 | +20.5 | -34.1 | 0 | 0 | 0 |
| [2020-02-20](2020-02-20/analysis.json) · Q4 2019 · FY2019 €0.82 | 12 | 12 | +46.9 | +9.2 to +63.3 | -17.9 | +44.8 | -25.8 | 9 | 0 | 9 |
| [2020-05-15](2020-05-15/analysis.json) · Q1 2020 · FY2019 €0.82 | 13 | 13 | +27.4 | +15.0 to +43.8 | -1.7 | +15.0 | -25.8 | 5 | 5 | 7 |
| [2020-08-14](2020-08-14/analysis.json) · Q2 2020 · FY2019 €0.82 | 13 | 13 | +14.9 | +8.0 to +35.6 | -2.5 | +10.2 | -25.8 | 1 | 6 | 6 |
| [2020-11-13](2020-11-13/analysis.json) · Q3 2020 · FY2019 €0.82 | 15 | 15 | +21.7 | +16.0 to +32.5 | +12.1 | +5.1 | -25.8 | 1 | 15 | 15 |
| [2021-02-26](2021-02-26/analysis.json) · Q4 2020 · FY2020 €0.88 | 11 | 11 | +30.2 | +22.6 to +34.0 | +24.1 | +2.0 | -25.8 | 5 | 11 | 11 |
| [2021-05-13](2021-05-13/analysis.json) · Q1 2021 · FY2020 €0.88 | 13 | 13 | +9.1 | +1.5 to +24.0 | +2.5 | -1.6 | -25.8 | 0 | 11 | 11 |
| [2021-08-13](2021-08-13/analysis.json) · Q2 2021 · FY2020 €0.88 | 13 | 13 | +13.4 | +0.1 to +24.8 | +10.8 | +4.5 | -20.8 | 0 | 11 | 5 |
| [2021-11-12](2021-11-12/analysis.json) · Q3 2021 · FY2020 €0.88 | 8 | 8 | +38.0 | +24.9 to +45.4 | +35.1 | +21.1 | -20.8 | 7 | 8 | 0 |

## 2022–2026 · Euro earnings rose 85% as the ADR slipped twelve cents

**All 52 starts in 2022 gained in price.** Just four of 49 RICH calls held. One passed by very little. [May 13](2022-05-13/outcome.json) earned 32.1% and trailed SPY by 0.8 point. The [October 14 entry](2022-10-14/outcome.json) earned 83.0%. The euro rose from $0.9717 to $1.0915, magnifying the 54.8% price gain measured in euros to 73.9% in dollars. Even in euros that gain exceeded the 37.3% price increase allowed by the top case at unchanged FX.

**Seven starts in 2023 were RICH, then 45 were CHEAP. All 52 cleared the hurdle.** [February 17](2023-02-17/analysis.json) priced the ADR at $22.34, or 24.2 times €0.87 translated at $1.0625. [February 24](2023-02-24/report.txt) showed $22.22 at 13.1 times €1.61 translated at $1.0570. The annual result raised the floor from $15.71 to $27.23. With FY2020's €0.88 and FY2022's €1.61 now forming the best two-year run, XBULL expanded from $26.86 to $78.06. The two entries earned [65.4%](2023-02-17/outcome.json) and [69.9%](2023-02-24/outcome.json). One exceeded all scenarios and the other landed at BASE. Across all 52 starts using €0.87, 33 closed above the full range.

The strongest result was [June 9, 2023](2023-06-09/outcome.json). The ADR rose from $20.48 to $38.18 and paid $1.86 in cash, returning 95.5% against a gain of 53.9% to the average price in year two. Even in the strongest group, the endpoint matters.

| State and legacy tier | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022–2026 | 258 | 154 | +47.7 | -1.5 to +95.5 | +10.3 | +28.9 | -20.8 | 121 | 98 | 74 |
| CHEAP | 185 | 93 | +53.8 | -0.2 to +95.5 | +5.8 | +42.7 | -21.4 | 70 | 54 | 70 |
| FAIR | 8 | 5 | +42.4 | -1.5 to +50.1 | +28.6 | +22.8 | -20.8 | 3 | 3 | 0 |
| RICH | 65 | 56 | +47.3 | +21.6 to +83.0 | +11.0 | +23.3 | -20.8 | 48 | 41 | 4 |
| 2022 · RICH · WATCHLIST | 8 | 8 | +36.8 | +30.6 to +45.1 | +18.9 | +22.2 | -20.8 | 6 | 8 | 0 |
| 2022 · FAIR · ACCUMULATE | 3 | 3 | +46.8 | +42.4 to +50.1 | +33.7 | +24.1 | -20.8 | 3 | 3 | 0 |
| 2022 · RICH · AVOID | 41 | 41 | +51.2 | +21.6 to +83.0 | +8.8 | +24.9 | -20.8 | 35 | 30 | 4 |
| 2023 · RICH · AVOID | 7 | 7 | +49.2 | +45.2 to +67.3 | -2.2 | +23.0 | -20.8 | 7 | 3 | 0 |
| 2023 · CHEAP · BUY | 45 | 45 | +68.8 | +37.1 to +95.5 | +20.4 | +47.7 | -14.1 | 45 | 35 | 45 |
| 2024 · CHEAP · BUY | 37 | 37 | +43.9 | +15.1 to +77.1 | +1.0 | +42.3 | -22.2 | 25 | 19 | 25 |
| 2024 · CHEAP · ACCUMULATE | 11 | 9 | +2.7 | +0.2 to +19.2 | -27.3 | +8.4 | -32.3 | 0 | 0 | 0 |
| 2024 · CHEAP · WATCHLIST | 2 | 2 | +0.3 | -0.2 to +0.9 | -18.4 | +5.4 | -32.3 | 0 | 0 | 0 |
| 2024 · FAIR · WATCHLIST | 2 | 2 | -0.6 | -1.5 to +0.3 | -23.4 | +1.1 | -32.3 | 0 | 0 | 0 |
| 2025 · CHEAP · WATCHLIST | 4 | 0 | — | — | — | — | — | — | — | — |
| 2025 · FAIR · WATCHLIST | 2 | 0 | — | — | — | — | — | — | — | — |
| 2025 · FAIR · AVOID | 1 | 0 | — | — | — | — | — | — | — | — |
| 2025 · RICH · AVOID | 1 | 0 | — | — | — | — | — | — | — | — |
| 2025 · CHEAP · BUY | 44 | 0 | — | — | — | — | — | — | — | — |
| 2026 · CHEAP · BUY | 42 | 0 | — | — | — | — | — | — | — | — |
| 2026 · RICH · ACCUMULATE | 6 | 0 | — | — | — | — | — | — | — | — |
| 2026 · RICH · BUY | 2 | 0 | — | — | — | — | — | — | — | — |

**The profit screen also excludes very large gains.** In the year of the towers sale, reported profit of €17,788 million exceeded twice adjusted profit of €7,940 million. The [February 23, 2024 model](2024-02-23/model.py) excluded €3.57 EPS and kept €1.61. All twelve dates on that report beat SPY and cleared the hurdle. By the [November 15 report](2024-11-15/analysis.json), entry cost $30.15 against February's $23.86. BASE had risen only $1.92. The [November result](2024-11-15/outcome.json) was +4.1% after $2.18 in cash, with a 32.3% drawdown. Of 50 completed starts in 2024, 25 cleared the hurdle. Just one of the final 19 did so.

**The next two earnings updates have shorter records.** On [February 27, 2025](2025-02-27/analysis.json), €2.27 replaced €1.61 and the prior week's RICH became CHEAP. The [one-year return](2025-02-27/outcome.json) of 15.5% cleared the annual hurdle by half a point and trailed SPY by three. On [February 27, 2026](2026-02-27/report.txt), €1.97 replaced €2.27. The operating score was 1.45, down from 2.25 a week earlier, and RICH returned even with an ACCUMULATE tier. The [six-month loss](2026-02-27/outcome.json) was 15.7%. Neither observation has a two-year test yet.

| First start · quarter · EPS | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2022-01-07](2022-01-07/analysis.json) · Q3 2021 · FY2020 €0.88 | 7 | 7 | +40.7 | +27.4 to +46.8 | +27.5 | +20.6 | -20.8 | 4 | 7 | 0 |
| [2022-02-25](2022-02-25/analysis.json) · Q4 2021 · FY2021 €0.87 | 11 | 11 | +35.4 | +28.3 to +50.1 | +16.7 | +23.6 | -20.8 | 10 | 11 | 0 |
| [2022-05-13](2022-05-13/analysis.json) · Q1 2022 · FY2021 €0.87 | 13 | 13 | +35.6 | +21.6 to +51.2 | -6.5 | +19.1 | -20.8 | 9 | 3 | 4 |
| [2022-08-12](2022-08-12/analysis.json) · Q2 2022 · FY2021 €0.87 | 13 | 13 | +65.9 | +48.6 to +83.0 | +17.4 | +30.1 | -20.8 | 13 | 13 | 0 |
| [2022-11-11](2022-11-11/analysis.json) · Q3 2022 · FY2021 €0.87 | 15 | 15 | +59.8 | +45.2 to +67.3 | +5.5 | +25.8 | -20.8 | 15 | 10 | 0 |
| [2023-02-24](2023-02-24/analysis.json) · Q4 2022 · FY2022 €1.61 | 11 | 11 | +60.4 | +44.9 to +72.7 | +20.4 | +23.2 | -20.8 | 11 | 11 | 11 |
| [2023-05-12](2023-05-12/analysis.json) · Q1 2023 · FY2022 €1.61 | 13 | 13 | +77.7 | +57.4 to +95.5 | +34.2 | +49.2 | -13.0 | 13 | 13 | 13 |
| [2023-08-11](2023-08-11/analysis.json) · Q2 2023 · FY2022 €1.61 | 13 | 13 | +70.0 | +42.3 to +84.5 | +11.4 | +61.1 | -13.0 | 13 | 11 | 13 |
| [2023-11-10](2023-11-10/analysis.json) · Q3 2023 · FY2022 €1.61 | 15 | 15 | +42.0 | +31.8 to +68.8 | -8.8 | +44.1 | -21.4 | 14 | 3 | 14 |
| [2024-02-23](2024-02-23/analysis.json) · Q4 2023 · FY2022 €1.61 | 12 | 12 | +63.1 | +45.4 to +77.1 | +33.7 | +47.8 | -21.4 | 12 | 12 | 12 |
| [2024-05-17](2024-05-17/analysis.json) · Q1 2024 · FY2022 €1.61 | 12 | 12 | +31.2 | +19.2 to +53.9 | -7.0 | +38.3 | -24.7 | 6 | 4 | 6 |
| [2024-08-09](2024-08-09/analysis.json) · Q2 2024 · FY2022 €1.61 | 14 | 14 | +14.1 | +0.2 to +32.9 | -23.7 | +14.1 | -32.3 | 1 | 0 | 1 |
| [2024-11-15](2024-11-15/analysis.json) · Q3 2024 · FY2022 €1.61 | 15 | 5 | +0.3 | -1.5 to +4.1 | -23.0 | +4.1 | -32.3 | 0 | 0 | 0 |
| [2025-02-27](2025-02-27/analysis.json) · Q4 2024 · FY2024 €2.27 | 11 | 0 | — | — | — | — | — | — | — | — |
| [2025-05-16](2025-05-16/analysis.json) · Q1 2025 · FY2024 €2.27 | 12 | 0 | — | — | — | — | — | — | — | — |
| [2025-08-08](2025-08-08/analysis.json) · Q2 2025 · FY2024 €2.27 | 14 | 0 | — | — | — | — | — | — | — | — |
| [2025-11-14](2025-11-14/analysis.json) · Q3 2025 · FY2024 €2.27 | 15 | 0 | — | — | — | — | — | — | — | — |
| [2026-02-27](2026-02-27/analysis.json) · Q4 2025 · FY2025 €1.97 | 11 | 0 | — | — | — | — | — | — | — | — |
| [2026-05-14](2026-05-14/analysis.json) · Q1 2026 · FY2025 €1.97 | 12 | 0 | — | — | — | — | — | — | — | — |
| [2026-08-07](2026-08-07/analysis.json) · Q2 2026 · FY2025 €1.97 | 13 | 0 | — | — | — | — | — | — | — | — |
| [2026-11-06](2026-11-06/analysis.json) · Q3 2026 · FY2025 €1.97 | 6 | 0 | — | — | — | — | — | — | — | — |

## What did a BEAR stress actually test?

**The reference values left two operating signals above BEAR.** The [frozen thresholds](../../../retro/generators/dtegy/README.md#interpreting-the-weekly-downside-tests) give BULL for 3% revenue growth and BASE for an EBIT margin decline of 420 bp. With the adjacent-services theme fixed at 2, the five reference values produce a score of 1.70. Moving those two observations to 2% and −430 bp puts all five operating signals in BEAR and lowers the score to 1.15.

On [February 10, 2023](2023-02-10/report.txt), those two scores gave weighted prices of $18.07 and $13.88 respectively. Both used the same four scenario prices, including $10.60 for BEAR. The original weekly illustration also lowered the theme to 1, producing a score of 1.55 at the reference values. That explains why its $16.63 differs from both neutral-theme tests.

Against the original classifications, the reference test moved 196 of 989 weeks and the strict test moved 309. **The two tests themselves disagreed on 153 weeks.** Of the 111 disagreements with a two-year outcome, the stricter test gained 51 successes and lost 43. Both tests agreed on success or failure for the remaining 17 despite different classifications. Across all 885 completed starts, the respective totals were 584 and 592.

The eight-call net advantage masks reversals. In 2009 the stricter test lost 15 successes and gained none. In 2019 it gained 19 and lost eight. On [January 25, 2019](2019-01-25/report.txt) the reference assumptions kept CHEAP, while the strict test gave RICH. The [22.7% gain](2019-01-25/outcome.json) lagged SPY by 26.2 points and missed the hurdle, favoring RICH. The same change on [July 19](2019-07-19/report.txt) failed because the [34.9% gain](2019-07-19/outcome.json) cleared the hurdle despite trailing SPY by 11.9 points. Repeated weekly starts and a fixed operating score throughout both tests limit what the comparison says about forecasting.

## Which assumptions changed the calls?

The [sensitivity tests](../../../retro/generators/dtegy/sensitivity.py) replay dated inputs across all 989 starts. They measure dependence on each assumption. The archived rules and labels stay fixed.

* **How to measure earnings.** Using issuer-adjusted profit divided by diluted shares through FY2011 and issuer-adjusted EPS thereafter fills the gaps. It changes 359 price states and 391 tiers. Among the 209 dates carrying €0.39, only four change state. Adjusting past earnings also changes the multiples, which can offset a larger current estimate. On [March 1, 2013](2013-03-01/report.txt), BASE rises from $8.87 to $10.73 and the call stays RICH. A total of 175 CHEAP calls across the full record become RICH under this convention.
* **What guidance adds.** Comparing that adjusted history directly with the same history plus available point guidance for FY2014, FY2025 and FY2026 changes 26 states and 31 tiers. All 26 changes of state occur in 2026. Comparing each variant only with the original gives 359 and 351 changes, obscuring which individual dates moved. A one-sided target such as FY2024 adjusted EPS above €1.75 supplies no midpoint.
* **How to value past earnings.** Shortening the P/E history to five years changes 112 states. Using the entry fixing throughout the full history changes 111. The directions differ. The shorter window moves 66 CHEAP starts to FAIR or RICH. The constant-rate history moves only nine that way. They change 207 and 185 tiers respectively.
* **How far to extrapolate sales.** Substituting cumulative growth in the forward assumption alone changes 62 states and 59 tiers. For the 52 Sprint comparisons it reduces median BASE from about $34.82 to $30.60. Every call remains CHEAP. At the [August 13, 2021 transition](2021-08-13/analysis.json) the cumulative version still projects $25.41 and classifies the stock FAIR.
* **What cash affects.** Removing the dividend input changes no state or tier. The conservative return uses the latest full-year gross proposal, including cash equivalents of optional scrip, before fees and withholding. The cash labels also omit investor-specific fees and taxes. The [December 11, 2026 report](2026-12-11/report.txt) uses €1.00, or $1.08, while the €1.10 plan for unfinished FY2026 remains commentary. Realized cash comes separately from the market feed. It can materially change a verdict even when the assumed dividend leaves the classification unchanged.

**Consolidated income can overstate earnings available to ADR holders.** The [December 11, 2026 check](2026-12-11/report.txt) applies the FY2025 group margin to estimated FY2026 revenue. The result is $3.56 per ADR. FY2025 pretax profit less tax was €14,926m, while profit attributable to the parent was €9,609m. Substituting that parent margin alone reduces the illustration to $2.29. The multiple uses $2.13, the carried FY2025 diluted EPS translated at the entry exchange rate. The higher group estimate includes income outside the parent and cannot independently validate the valuation.

## How much of the record is complete?

Prices run through December 18, 2026. Each row uses all starts with that much elapsed history, so both sample and holding period change. The target day is capped at 30, or 28 in February, using the last available close on or before that date. A calendar-anniversary check changed seven two-year exit dates and no verdicts.

| Horizon | First start | Last start | N | TR % | vs SPY pp | Clear | Beat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 6m | 2008-01-04 | 2026-06-18 | 964 | +3.9 | -2.5 | 392 | 412 |
| 1y | 2008-01-04 | 2025-12-12 | 937 | +8.6 | -4.3 | 317 | 335 |
| 2y | 2008-01-04 | 2024-12-13 | 885 | +16.8 | -7.4 | 283 | 311 |
| 3y | 2008-01-04 | 2023-12-15 | 833 | +27.5 | -16.1 | 209 | 253 |

The table below groups all 104 pending starts by their longest completed horizon. Dates bound each group and can include gaps. Partial paths contribute nothing to the two-year tests.

| Longest horizon · state | First start | Last start | N | TR % | vs SPY pp | Clear | Beat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1y · CHEAP | 2024-12-20 | 2025-12-12 | 48 | -4.6 | -24.7 | 1 | 0 |
| 1y · FAIR | 2025-01-31 | 2025-02-14 | 3 | +8.6 | -7.6 | 0 | 0 |
| 1y · RICH | 2025-02-21 | 2025-02-21 | 1 | +10.3 | -5.8 | 0 | 0 |
| 6m · CHEAP | 2025-12-19 | 2026-06-18 | 19 | -9.1 | -10.9 | 0 | 0 |
| 6m · RICH | 2026-02-27 | 2026-04-17 | 8 | -13.9 | -28.9 | 0 | 0 |
| None · CHEAP | 2026-06-26 | 2026-12-11 | 25 | — | — | — | — |

All 52 starts with only a year of results lagged SPY at one year. All 27 with just six months lagged at six months. The final 25 have no measured horizon.

## How many separate decisions?

Selecting the first start in a year and then the first strictly after each two-year exit gives two short histories. The windows are disjoint within each row. The rows overlap each other.

| First year | Entry dates | N | TR % | vs SPY pp | M12–24 % | Held |
| --- | --- | --- | --- | --- | --- | --- |
| 2008 | 2008-01-04, 2010-01-08, 2012-01-13, 2014-01-17, 2016-01-22, 2018-01-26, 2020-01-31, 2022-02-04, 2024-02-09 | 9 | +13.0 | -4.2 | +6.3 | 5 |
| 2009 | 2009-01-02, 2011-01-07, 2013-01-11, 2015-01-16, 2017-01-20, 2019-01-25, 2021-01-29, 2023-02-03 | 8 | +18.1 | -8.8 | +3.1 | 4 |

Counting the first week on each reported quarter gives 69 completed observations. This still leaves substantial overlap and can miss price changes between reports.

| First start per print | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 32 | 25 | +24.0 | -4.3 to +78.4 | -14.9 | +8.4 | -25.8 | 9 | 9 | 13 |
| FAIR | 4 | 4 | +17.4 | +3.1 to +53.8 | -29.8 | +7.5 | -31.3 | 1 | 1 | 1 |
| RICH | 41 | 40 | +8.8 | -22.4 to +91.7 | -5.8 | -1.5 | -25.0 | 10 | 16 | 24 |
| All | 77 | 69 | +16.7 | -22.4 to +91.7 | -7.2 | +6.4 | -25.2 | 20 | 26 | 38 |

The final comparison counts the first observation and then only changes of price state, ignoring tier and earnings revisions that leave the state intact.

| First start per state run | All | 2y | TR % | TR range % | vs SPY pp | M12–24 % | DD % | Clear | Beat | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CHEAP | 20 | 18 | +15.4 | -0.2 to +69.9 | -16.6 | +6.0 | -31.3 | 5 | 3 | 6 |
| FAIR | 30 | 29 | +12.0 | -8.4 to +54.1 | -16.0 | +5.5 | -31.3 | 9 | 7 | 11 |
| RICH | 20 | 18 | +8.1 | -20.5 to +45.1 | -15.0 | +3.9 | -31.3 | 6 | 5 | 10 |
| All | 70 | 65 | +12.4 | -20.5 to +69.9 | -16.3 | +5.2 | -31.3 | 20 | 15 | 27 |

The CHEAP median excess falls from −5.5 points across weeks to −14.9 on new reports and −16.6 on new runs. The 135 consecutive CHEAP starts beginning [January 11, 2019](2019-01-11/analysis.json) supplied 72 successes. Another 92 beginning [February 24, 2023](2023-02-24/analysis.json) supplied 70. The other 58 completed CHEAP starts contributed just ten. Long runs make the weekly record relevant to an investor checking repeatedly and much less informative about the first decision to act.

A useful independent test would follow operators through acquisitions, measuring reported and comparable sales growth separately until both quarters include the acquired business. The key question is whether the error in the projected price narrows when the scope difference ends. The Deutsche Telekom evidence also calls for recording the age of the last eligible annual earnings figure and testing the floor in both reporting and trading currencies.

### Reproduction

Run `python3 retro/tools/extended_findings.py DTEGY --check` from the repository root to verify all 18 tables. Use `--rows` in place of `--check` for the [weekly observations](SERIES.md). The [verification guide](../../../retro/extended_checks.md) covers the market archive, `python3 retro/tools/extended_labels.py DTEGY --cache retro/.cache` and `python3 retro/tools/extended_review.py DTEGY sensitivity --cache retro/.cache --details`. To repeat the euro floor comparison, use the same eligible starts and daily paths, divide the saved floor by the entry fixing and divide each subsequent cent-rounded ADR close by the last ECB rate through that session. Compare before rounding the euro amounts. All such diagnostics are hindsight.
