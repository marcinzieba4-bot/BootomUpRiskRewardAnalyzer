# HLT 2014-2017: findings (HINDSIGHT)

Computed on 2026-12-23, after the 201 models, the README section and the firewall result were committed. These are labels and hypotheses,
**never inputs**: nothing here may change a rule, a fact or an HLT model (CLAUDE.md, "Outcomes"). Tables by
`python3 retro/generators/hlt/findings_tables.py`; "vs SPY" is total return less SPY's over the same span. Figures are medians. Returns across
2017-01-04 hold the value of the Park Hotels & Resorts and Hilton Grand Vacations shares once, through Yahoo's factor.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 168 | +24.8 | +9.1 | +29.4 | +6.5 | +47.7 | +9.1 | +17.1 | -33.2 | 87/168 |
| FAIR | 8 | +18.4 | +0.0 | +35.3 | +16.9 | +27.4 | -9.3 | +21.0 | -27.2 | 3/8 |
| RICH | 25 | +37.0 | +22.1 | +40.6 | +17.6 | +37.9 | +2.3 | +32.9 | -27.2 | 0/25 |
| 2014 H1 | 18 | +29.4 | +17.5 | -2.1 | -14.6 | +35.1 | +0.4 | +8.6 | -44.8 | 0/18 |
| 2014 H2 | 26 | -0.8 | -3.8 | -3.8 | -16.1 | +39.5 | +5.8 | -10.7 | -44.8 | 0/26 |
| 2015 H1 | 26 | -25.6 | -25.5 | +3.7 | -12.6 | +40.4 | +4.3 | -14.1 | -44.8 | 0/26 |
| 2015 H2 | 27 | -3.0 | -12.9 | +41.6 | +11.8 | +52.1 | +5.7 | +17.0 | -33.2 | 16/27 |
| 2016 H1 | 25 | +44.8 | +23.5 | +89.8 | +53.5 | +101.9 | +51.6 | +65.2 | -12.1 | 25/25 |
| 2016 H2 | 27 | +42.2 | +23.1 | +59.3 | +24.5 | +101.7 | +54.8 | +60.1 | -14.5 | 23/27 |
| 2017 H1 | 26 | +38.0 | +22.9 | +47.2 | +23.3 | +27.6 | +3.6 | +32.8 | -27.2 | 13/26 |
| 2017 H2 | 26 | +12.6 | -2.8 | +41.6 | +17.8 | +34.1 | -7.2 | +21.3 | -27.2 | 13/26 |
| all | 201 | +24.6 | +9.5 | +36.9 | +13.8 | +45.7 | +7.3 | +19.9 | -27.2 | 90/201 |

2-year scenario landing by class: CHEAP BASE 93, CHEAP BEAR 57, CHEAP BULL 18, FAIR BULL 8, RICH BASE 4, RICH BULL 21

**What happened**
- **The classes did not order the returns.** RICH dates returned +40.6% in two years (17.6 points ahead of SPY), FAIR +35.3% and CHEAP +29.4% (6.5 ahead).
  The check counts 87 of 168 CHEAP calls as right and none of the 25 RICH ones.
- **CHEAP covered three different years.** The 44 dates of 2014 returned -3.0%, 15.9 points behind SPY. The 53 of 2015 returned +14.2%, 5.9 behind. The
  48 of 2016, bought at $18 to $25, returned +74.7%, 40.0 ahead. The label was the same on all of them, so it separated nothing.
- **The entry price did the work.** The stock fell from $31 in the second quarter of 2015 to $16 in early 2016 and then recovered. The 81
  dates under the EPP floor returned +64.2% (28.9 points ahead of SPY), the 120 above it +18.7% (3.2 behind). In February to April 2016 the price
  sat 13% to 23% under it. But the 15 dates under it in 2014 returned only +1.3%.
- **RICH was early on a rising business.** The 11 RICH dates of February to April 2017 came from one weak quarter's fee guide (+2-4%) and returned +49.2%.
  The 10 from late October 2017, at $72 to $80, returned +37.5%.
- **57 of 168 CHEAP dates landed in BEAR after two years,** though BEAR assumed no fall in earnings. Earnings did not fall; the multiple did.

**Hypotheses for the live model** (to test on other tickers, not to apply here)
1. A history made only of recovery years gives CHEAP by construction: BEAR is flat and BULL repeats the rebound. Read Ratio B with care until the
   window holds a bad year.
2. In such a stock the distance to the EPP floor may say more than the class: here the dates under the floor did better, except in 2014.
3. One quarter's guide moves BASE and with it the class; the year's guide would be steadier (it changed 2 classes here).

**Limits.** The 201 weekly dates overlap almost entirely: one stock, one fall and one recovery, close to a single observation and not a hit rate.

# HLT 2018-2021: findings (HINDSIGHT)

Computed on 2026-12-23, after the 209 models, the README part and the firewall result were committed. Labels and hypotheses, **never inputs**. Tables by
`python3 retro/generators/hlt/findings_tables.py --from 2018-01-01 --to 2021-12-31`; medians, "vs SPY" is total return less SPY's.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 52 | +3.4 | +11.2 | +25.9 | +10.1 | +74.4 | +32.6 | +9.4 | -32.7 | 47/52 |
| FAIR | 85 | +6.7 | -1.5 | +32.2 | -11.2 | +51.6 | +1.2 | +18.4 | -50.9 | 47/85 |
| RICH | 72 | +31.1 | +9.4 | +31.9 | +17.9 | +69.4 | +36.5 | +20.6 | -32.7 | 2/72 |
| 2018 H1 | 26 | +7.9 | +0.7 | -3.8 | -11.8 | +52.7 | -4.3 | +15.1 | -50.5 | 8/26 |
| 2018 H2 | 26 | +26.7 | +18.4 | +20.7 | -3.6 | +75.0 | +10.9 | +17.9 | -50.9 | 15/26 |
| 2019 H1 | 26 | -11.6 | -12.0 | +43.0 | -1.0 | +72.0 | +12.2 | +9.8 | -50.9 | 21/26 |
| 2019 H2 | 26 | -5.5 | -20.9 | +36.1 | -16.5 | +35.5 | -0.4 | +20.2 | -50.9 | 12/26 |
| 2020 H1 | 26 | +59.1 | +14.3 | +64.5 | +30.6 | +79.9 | +29.9 | +76.2 | -26.2 | 17/26 |
| 2020 H2 | 27 | +46.4 | +14.1 | +39.0 | +25.2 | +71.4 | +37.4 | +54.5 | -32.7 | 0/27 |
| 2021 H1 | 25 | +20.7 | +12.4 | +15.1 | +11.2 | +68.3 | +37.2 | +9.0 | -32.7 | 0/25 |
| 2021 H2 | 27 | -3.4 | +8.2 | +18.0 | +15.5 | +69.7 | +40.0 | +4.8 | -32.7 | 23/27 |
| all | 209 | +12.2 | +8.1 | +31.6 | +6.4 | +65.7 | +25.2 | +16.9 | -32.7 | 96/209 |

2-year scenario landing by class: CHEAP BASE 20, CHEAP BEAR 23, CHEAP BULL 9, FAIR BASE 66, FAIR BULL 19, RICH BULL 72

**What happened**
- **The classes again did not order the returns.** Over two years CHEAP dates returned +25.9%, FAIR +32.2% and RICH +31.9%. Against SPY the order is RICH +17.9 points,
  CHEAP +10.1 and FAIR -11.2. The check counts 47 of 52 CHEAP calls as right and 2 of 72 RICH ones.
- **The 10 CHEAP dates of March to May 2020 were the best of the range:** bought at $56 to $90, +113.7% in two years, 48.3 points ahead of SPY. The class rested on the
  price falling to the EPP floor, not on a view of the pandemic.
- **RICH from 2020-07-02 to 2021-07-23 was the costly label.** The 56 dates ($75 to $129) returned +28.3% in two years, 18.8 points ahead of SPY, and none counts as right. BASE read
  the collapse of fees as a rate that would go on for two years.
- **The CHEAP dates from 2021-07-30 are right by accident.** All 23 count as right (+17.9%, 15.5 ahead), on a BASE of +220% and then +93% a year. The 13 RICH dates before
  them, at $120 to $129, did about the same (+15.1%, 10.9 ahead). The flip carried no information.
- **2018 and 2019 lagged SPY** by 5.9 and 10.9 points: every two-year window from March 2018 to December 2019 ends in or after the fall of 2020.
- **The floor helped again.** The 28 dates at or under the EPP floor returned +60.9% (29.9 ahead), the 181 above it +30.4% (4.9 ahead). The floor's distance ranks the raw two-year
  return at -0.45, but SPY's excess at +0.09, so much of that is the market's own rebound in 2020.
- **BEAR never came close.** At $16 to $23 it assumed a halving of earnings a year, which is the spin-off seam. The lowest close of the range, $55.94 on 2020-04-03, was more than twice
  that. The 23 CHEAP dates listed as BEAR landings are those of 2021-07-30 on: BASE stood at $382 to $1,040, so BEAR was the nearest scenario.

**Hypotheses for the live model** (to test on other tickers, not to apply here)
1. Without a guide, one quarter's growth against a shutdown is not a two-year rate. A comparison with the last normal year, or a cap, would be steadier: it moves
   23 classes here, all of them the late-2021 flip.
2. A change of perimeter in the EPS history should not set BEAR. A history on one perimeter would move 98 to 100 of the 209 classes.
3. When a cyclical company withdraws its outlook, the distance to a floor on the last normal year's EPS said more than the class.

**Limits.** The 209 weekly dates overlap almost entirely: one stock, one shock and one recovery. The CHEAP hit rate is mostly two episodes.

# HLT 2022-2026: findings (HINDSIGHT)

Computed on 2026-12-23, after the 259 models, the README part and the firewall result were committed. Labels and hypotheses, **never inputs**. Tables by
`python3 retro/generators/hlt/findings_tables.py --from 2022-01-01 --to 2026-12-18`; medians, "vs SPY" is total return less SPY's. Prices run to the close of 2026-12-21, so the
two-year view ends with the date 2024-12-20 (155 dates) and the one-year view with 2025-12-19 (207).

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 120 | +33.5 | +11.4 | +77.5 | +26.1 | +114.5 | +38.9 | +57.5 | -14.0 | 88/88 |
| FAIR | 54 | +25.9 | +10.0 | +55.5 | +15.1 | +115.5 | +52.8 | +37.8 | -26.4 | 17/34 |
| RICH | 85 | +21.5 | +2.5 | +45.0 | +12.9 | +50.8 | +20.4 | +30.6 | -24.0 | 0/33 |
| 2022 H1 | 25 | -2.5 | +1.4 | +36.8 | +18.8 | +74.8 | +31.9 | +8.4 | -32.7 | 14/25 |
| 2022 H2 | 27 | +21.2 | +6.5 | +81.5 | +27.4 | +111.3 | +38.5 | +51.5 | -13.7 | 27/27 |
| 2023 H1 | 26 | +42.2 | +16.5 | +77.3 | +28.4 | +121.6 | +46.0 | +61.9 | -21.2 | 26/26 |
| 2023 H2 | 26 | +48.0 | +17.2 | +75.9 | +18.1 | +118.2 | +46.8 | +60.5 | -26.4 | 23/26 |
| 2024 H1 | 26 | +22.1 | +7.4 | +58.5 | +16.0 | n/a | n/a | +35.2 | -26.4 | 11/26 |
| 2024 H2 | 26 | +17.5 | +0.8 | +47.1 | +12.9 | n/a | n/a | +32.3 | -26.4 | 4/25 |
| 2025 H1 | 26 | +27.6 | +5.8 | n/a | n/a | n/a | n/a | +35.7 | -13.6 | 0/0 |
| 2025 H2 | 26 | +23.1 | +4.0 | n/a | n/a | n/a | n/a | +29.8 | -13.6 | 0/0 |
| 2026 H1 | 26 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -13.6 | 0/0 |
| 2026 H2 | 25 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -7.8 | 0/0 |
| all | 259 | +25.5 | +7.7 | +61.8 | +21.4 | +113.8 | +38.6 | +38.8 | -15.5 | 105/155 |

2-year scenario landing by class: CHEAP BASE 54, CHEAP BEAR 16, CHEAP BULL 18, CHEAP None 32, FAIR BASE 9, FAIR BULL 25, FAIR None 20, RICH BASE 7, RICH BULL 26, RICH None 52

**What happened**
- **Almost everything worked, so the labels had little to separate.** Of the 155 dates scored over two years 153 beat SPY and 148 cleared 15% a year. The two that did not were 2024-09-20
  and 2024-09-27.
- **The classes were in the right order for once:** CHEAP +77.5% in two years (26.1 points ahead of SPY), FAIR +55.5% (15.1) and RICH +45.0% (12.9). The check counts all 88 CHEAP
  calls as right, 17 of 34 FAIR ones and none of the 33 RICH ones.
- **CHEAP from 2022-05-04 to 2023-10-26 was the good stretch.** The 78 dates, at $112 to $155, all count as right. In 2022 they returned +79.4% and in 2023 +78.1%. BASE carried recovery
  growth of +54% to +79% a year at first, far above what followed, so the direction was right and the size was not.
- **The anchor of 2021 cost eleven dates.** From 2022-02-17 to 2022-04-29 the current EPS was the recovery year's $1.46, and the class swung between FAIR and RICH. Those dates returned
  +36.8% (18.5 ahead), and none counts as right.
- **RICH was early again.** The 26 RICH dates from 2023-12-22 with a two-year result, at $181 to $258, returned +48.2% (12.9 ahead). BEAR stood at -52.5% a year all that time, the step
  of the 2017 spin-offs, and no loss of that kind came.
- **The floor could not help.** One date of the 259 closed under the EPP floor (2023-03-24, $131.83 against $136). The 45 dates within 10% of it, June 2022 to April 2025,
  returned a median of +80.8% where scored.
- **The 16 CHEAP dates listed as BEAR landings** are those to 2022-07-08: BASE stood at $384 and more and BEAR at $20 to $24, so BEAR was the nearest scenario to a price that had risen.
- **Not yet scored:** the 104 dates from 2024-12-27, among them all 32 CHEAP dates of 2026. On the one-year view the 43 RICH dates to 2025-12-19 returned +23.1% and the 9 FAIR ones +44.0%.

**Hypotheses for the live model** (to test on other tickers, not to apply here)
1. A recovery year is a poor anchor for the current EPS until a guide replaces it: compare the FY2021 stretch here with the guide's first weeks.
2. A step in the EPS history that comes from a spin-off should be labelled when it sets BEAR, and again when it leaves the window: 43 of the 45 classes since 2026-02-12 rest on that exit.
3. A company that shrinks its share count and grows fees can stay above its own median multiple for years. RICH on the multiple alone was right on none of 33 dates.

**Limits.** The 155 scored dates are one rising stretch of one stock, near to a single observation. A hit rate of 88 of 88 says as much about 2022-2026 as about the label.

# HLT across 2014-2026 (HINDSIGHT)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py HLT` from the stored models and outcomes; nothing was rebuilt. Labels and hypotheses, **never inputs**. "The same
call on every date" is the share of all scored dates on which that label would have been right: a label adds information only above it. "EPS of the history" compares the EPS a model
uses with the yearly figures it holds. 669 dates, 565 of them scored over two years (2014-02-28 to 2024-12-20). They overlap heavily and span about five separate two-year periods.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 308 | 222 (72%) | 77% | +48.5% | +19.4 | 69% |
| FAIR | 127 | 67 (53%) | 39% | +38.0% | -1.6 | 48% |
| RICH | 130 | 2 (2%) | 23% | +37.5% | +16.1 | 95% |
| All | 565 | 291 (52%) |  | +41.8% | +14.2 | 70% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2014 | 21.25-26.42 | 44/0/0 | -3.0% | -15.9 | 0 | 0 of 44 |
| 2015 | 21.40-30.95 | 53/0/0 | +14.2% | -5.9 | 16 | 16 of 53 |
| 2016 | 17.60-27.53 | 48/0/4 | +72.0% | +37.0 | 49 | 48 of 52 |
| 2017 | 56.22-79.86 | 23/8/21 | +44.5% | +20.4 | 45 | 26 of 52 |
| 2018 | 66.47-87.69 | 7/39/6 | +15.4% | -5.9 | 14 | 23 of 52 |
| 2019 | 69.94-112.39 | 12/38/2 | +40.7% | -10.9 | 41 | 33 of 52 |
| 2020 | 55.94-113.92 | 10/8/35 | +48.5% | +26.1 | 45 | 17 of 53 |
| 2021 | 101.39-155.99 | 23/0/29 | +17.4% | +14.6 | 2 | 23 of 52 |
| 2022 | 111.59-155.58 | 41/4/7 | +60.4% | +23.5 | 45 | 41 of 52 |
| 2023 | 130.25-182.09 | 43/7/2 | +76.5% | +25.1 | 52 | 49 of 52 |
| 2024 | 180.50-258.46 | 4/23/24 | +52.5% | +15.1 | 51 | 15 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 297 | +47.3% | +21.4 | 73% |
| tier ACCUMULATE | 82 | +45.2% | +12.1 | 71% |
| tier WATCHLIST | 117 | +38.2% | +4.1 | 53% |
| tier AVOID | 69 | +31.9% | +11.9 | 90% |
| price below the EPP floor | 110 | +64.2% | +29.2 | 79% |
| price above the EPP floor | 455 | +38.2% | +12.4 | 68% |
| CHEAP on the highest EPS of the history | 291 | +48.1% | +18.4 | 68% |
| CHEAP on a lower EPS | 17 | +51.0% | +27.4 | 100% |
| label holds in every robustness variant | 352 | +40.1% | +18.6 | 74% |
| label changes in some variant | 213 | +43.6% | +9.1 | 64% |

- **The labels carried little over the whole period.** 291 of 565 calls held (52%). CHEAP was right on 72% of its dates, but the same call on every date would have been right on 77%.
  RICH was right on 2 of 130 against 23%. FAIR did better than its base rate, 53% against 39%.
- **RICH was the costly label:** 123 of its 130 dates beat SPY, by a median of 16.1 points.
- **Within a year the price ranked the returns, across years it did not.** Entry price, P/E percentile, EPP gap and Ratio B rank the two-year return with the right sign in all eleven
  years. Across all dates the P/E percentile reads -0.52 and the EPP gap -0.26, while the price (+0.18) has the wrong sign and Ratio B (-0.06) and the proxy composite (+0.01) say nothing. The
  adjusted gap reads +0.19, the right sign.
- **The floor held up best of the groups:** the 110 dates under it returned +64.2%, 29.2 points ahead of SPY, the 455 above it +38.2% (12.4). But 46 of the 110 are the one low of 2016,
  and the 15 of 2014 all lagged SPY.
- **Agreement between the variants helped a little against SPY** (+18.6 points against +9.1) and not in raw return (+40.1% against +43.6%).
- **Two artefacts run through the series.** The spin-off step set BEAR from 2018-02-15 to 2026-02-06, and growth measured against shutdown or recovery quarters set BASE from mid-2020 to
  2022. Together they shape most labels of 2018 to 2026.
- **Hypotheses only,** to test on other tickers and never to fold into HLT's method or facts: (1) for a compounder with a rising multiple the stock's own P/E percentile says more than the class;
  (2) perimeter changes should be marked in the EPS history before they set a scenario; (3) without a guide, growth against a distorted quarter needs a normal year beside it.
