# KHC 2017-2026: findings (HINDSIGHT)

Computed on 2026-12-23, after the models, the README section and the firewall result were committed. These are labels and hypotheses,
**never inputs**: nothing here may change a rule, a fact or a KHC model (CLAUDE.md, "Outcomes"). Tables by
`python3 retro/generators/khc/findings_tables.py`; "vs SPY" is total return less SPY's over the same span.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| RICH | 46 | -28.2 | -42.4 | -58.5 | -82.8 | -54.1 | -92.2 | -49.4 | -68.9 | 46/46 |
| 2017 H1 | 20 | -30.6 | -44.4 | -59.1 | -83.4 | -61.6 | -89.8 | -43.7 | -66.0 | 20/20 |
| 2017 H2 | 26 | -26.9 | -39.5 | -58.1 | -80.2 | -52.5 | -93.8 | -51.8 | -69.5 | 26/26 |
| all | 46 | -28.2 | -42.4 | -58.5 | -82.8 | -54.1 | -92.2 | -49.4 | -68.9 | 46/46 |

2-year scenario landing by class: RICH BEAR 46

**What happened**
- **The RICH reading was right on every date.** All 46 lost 45.6% to 65.6% in two years, dividends included, and trailed SPY by at least 67.8
  points. All 46 landed at or below the BEAR scenario.
- **That is one event, not 46 successes.** The dates cover ten months of one stock, and every two-year window holds the same fall:
  each window's low came between December 2018 ($42.54) and August 2019 ($25.00).
- **The class was right for a thin reason.** RICH followed from one year of EPS, which left the upside scenarios without growth. It did not
  come from a sign of trouble in the figures. The same rules with the pro forma 2015 EPS read CHEAP on all 46 dates, and would have been wrong.
- **The BUY tier was wrong.** The 17 BUY dates lost a median 57.4% in two years, close to the 58.8% of the 27 AVOID dates. Ratio B
  measured the downside to $77, the stock's own 10th-percentile multiple; the fall went far below it.
- **The EPP floor did not hold.** The price later closed below the floor ($70 to $76) after every date.

**Hypotheses for the live model** (to test on other tickers, not to apply here)
1. A floor or a BEAR price drawn from a stock's own multiples, when that history is under two years, measures the good years only. Treat it
   as unknown, not as a limit to the loss.
2. When class and tier disagree on a short history, the low Ratio B deserves less weight than the class.
3. A P/E that falls to the bottom of its own range is weak evidence of value while organic volume is shrinking (-3.7%, -0.5% and -0.2% in the
   first three quarters of 2017).
4. A call that flips on one accounting choice (here, pro forma EPS) should be shown as "no call", whatever its robustness block says: that
   block moves multiples, growth and the hurdle, not the EPS history.

## 2018-2021 (HINDSIGHT)

Computed on 2026-12-23, after the 209 models, the README section and the firewall result were committed. Labels and hypotheses, **never inputs**. Tables by
`python3 retro/generators/khc/findings_tables.py --from 2018-01-01 --to 2021-12-31`.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 193 | +7.0 | -5.9 | +18.4 | -7.1 | +15.1 | -21.8 | +5.3 | -30.4 | 96/193 |
| RICH | 16 | -46.3 | -49.2 | -54.8 | -74.5 | -37.0 | -91.6 | -55.6 | -68.9 | 16/16 |
| 2018 H1 | 26 | -41.8 | -50.5 | -51.8 | -56.8 | -26.5 | -84.4 | -53.2 | -68.9 | 13/26 |
| 2018 H2 | 26 | -46.5 | -54.2 | -35.9 | -60.3 | -25.5 | -92.6 | -46.2 | -65.1 | 3/26 |
| 2019 H1 | 26 | -16.3 | -9.1 | +31.8 | -13.6 | +34.2 | -24.0 | +0.6 | -39.8 | 13/26 |
| 2019 H2 | 26 | +13.9 | +0.3 | +37.5 | -14.1 | +41.9 | +10.1 | +24.0 | -39.8 | 16/26 |
| 2020 H1 | 26 | +44.5 | +2.4 | +46.7 | -4.8 | +52.7 | +10.0 | +30.5 | -26.1 | 19/26 |
| 2020 H2 | 27 | +16.8 | -19.0 | +25.0 | +9.4 | +19.4 | -13.8 | +14.6 | -26.1 | 19/27 |
| 2021 H1 | 25 | +4.9 | -4.7 | +4.6 | +1.7 | +4.5 | -30.5 | -3.4 | -26.1 | 17/25 |
| 2021 H2 | 27 | +4.8 | +17.1 | +0.4 | -0.6 | +6.6 | -26.5 | +2.9 | -26.5 | 12/27 |
| all | 209 | +4.9 | -7.2 | +15.5 | -8.4 | +11.2 | -24.3 | +3.6 | -36.8 | 112/209 |

2-year scenario landing by class: CHEAP BASE 51, CHEAP BEAR 138, CHEAP BULL 4, RICH BEAR 16

CHEAP by what stood behind it:

| CHEAP dates | dates | 2y total %, median (range) | 2y vs SPY | call hit 2y |
|---|---|---|---|---|
| before the Q4 2018 release (2018-03-23 to 2019-02-15) | 43 | -36.1 (-58.9 to -11.8) | -58.6 | 0/43 |
| after it, on 2016's EPS (2019-02-22 to 2020-02-07) | 51 | +34.4 (+15.7 to +69.2) | -11.9 | 31/51 |
| on 2019's $1.58 (2020-02-14 to 2021-02-05) | 52 | +28.0 (+15.1 to +83.2) | +7.9 | 41/52 |
| on 2020's $2.88 (2021-02-12 to 2021-12-31) | 47 | +1.8 (-7.7 to +21.0) | +0.2 | 24/47 |

**What happened**
- **CHEAP was wrong on all 43 dates before the impairments were public.** It turned on in March 2018 at $60 and stayed on while the price fell; every one of those dates lost money over two
  years. The Q4 2018 release (public 2019-02-22) moved the close to $34.95.
- **After that day CHEAP made money but hardly beat the index.** All 103 dates from 2019-02-22 to 2021-02-05 had a positive two-year return; against SPY their medians are -11.9 and +7.9 points.
- **RICH was right again, 16 of 16,** as in 2017: a median -54.8% in two years.
- **The BUY tier said nothing.** It stood on all 209 dates, the worst and the best alike.
- **The EPP floor did not hold.** The price later closed below the day's floor within two years on 164 of 209 dates. The 100 dates at or below the floor did no better (median +13.6%) than
  the 109 above it (+16.4%).
- **The robustness block did not help.** CHEAP in all eight variants: median +11.9% and 71 of 149 hits. CHEAP in only some: +24.5% and 25 of 44.
- **This is one stock and about three events** (the 2018 fall, the March 2020 low, the flat years after), not 209 independent calls.

**Hypotheses for the live model** (to test on other tickers, not to apply here)
1. CHEAP against a multiple set years earlier, while the EPS used is itself one or more years old, is a warning rather than a call. Show the age of the anchor EPS beside the class.
2. A year left out of the EPS history as distorted removes the bad news with the noise. When the latest year is out, show the class with the company's own adjusted figure next to it.
3. After a large impairment is public, the same CHEAP label did much better than before it. Test whether "CHEAP, first date after an impairment" differs from "CHEAP" on other tickers.
4. In Q3 and Q4 2018, the two quarters before the impairments were announced, price fell (-0.9%, -1.6%), volume/mix rose (+3.5%, +4.0%) and the gross margin fell (-204bp, -123bp):
   volume bought with price, which the signals scored as strong volume and organic growth. Test that combination as one negative reading.

## 2022-2026 (HINDSIGHT)

Computed on 2026-12-23, after the 259 models, the README section and the firewall result were committed. Labels and hypotheses, **never inputs**. Tables by
`python3 retro/generators/khc/findings_tables.py --from 2022-01-01 --to 2026-12-18`. A two-year result exists to 2024-12-20 (155 dates), a one-year result to
2025-12-19; the dates of 2026 have neither.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 200 | -4.2 | -22.1 | -8.7 | -51.5 | -15.6 | -85.8 | -11.1 | -27.7 | 3/96 |
| FAIR | 36 | -4.4 | -31.6 | -18.6 | -62.8 | -24.6 | -97.8 | -16.1 | -33.7 | 0/36 |
| RICH | 23 | -17.4 | -38.9 | -22.8 | -64.1 | -32.0 | -115.5 | -30.2 | -41.1 | 23/23 |
| 2022 H1 | 25 | +4.3 | +7.0 | +0.8 | -22.6 | -13.0 | -48.3 | -6.4 | -30.4 | 3/25 |
| 2022 H2 | 27 | -5.3 | -19.8 | -3.4 | -54.3 | -16.9 | -93.8 | -7.3 | -27.7 | 0/27 |
| 2023 H1 | 26 | -4.0 | -29.8 | -18.6 | -63.6 | -27.4 | -104.3 | -14.9 | -31.0 | 2/26 |
| 2023 H2 | 26 | +5.6 | -26.9 | -13.9 | -68.6 | -12.6 | -87.9 | -13.3 | -34.2 | 1/26 |
| 2024 H1 | 26 | -16.1 | -29.3 | -26.0 | -65.0 | n/a | n/a | -27.8 | -42.0 | 6/26 |
| 2024 H2 | 26 | -17.1 | -33.5 | -17.7 | -53.2 | n/a | n/a | -28.9 | -41.1 | 14/25 |
| 2025 H1 | 26 | -14.9 | -33.7 | n/a | n/a | n/a | n/a | -17.7 | -30.5 | 0/0 |
| 2025 H2 | 26 | -0.9 | -17.4 | n/a | n/a | n/a | n/a | -7.1 | -20.9 | 0/0 |
| 2026 H1 | 26 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -20.9 | 0/0 |
| 2026 H2 | 25 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -12.1 | 0/0 |
| all | 259 | -5.3 | -26.5 | -13.9 | -58.1 | -16.8 | -89.7 | -14.0 | -30.4 | 26/155 |

2-year scenario landing by class: CHEAP BASE 5, CHEAP BEAR 91, CHEAP None 104, FAIR BASE 3, FAIR BEAR 33, RICH BEAR 23

CHEAP by what stood behind it:

| CHEAP dates | dates | 2y total %, median (range) | 2y vs SPY | call hit 2y | 1y total %, median |
|---|---|---|---|---|---|
| on 2020's $2.88 (2022-01-07 to 2023-02-10) | 58 | -1.7 (-24.6 to +17.6) | -43.0 | 3/58 | -2.0 |
| on 2022's $1.91 (2023-06-30 to 2023-10-27) | 14 | -10.5 (-18.3 to -4.3) | -63.2 | 0/14 | +11.0 |
| on 2023's $2.31, 2024 | 25 (24 scored) | -18.2 (-30.9 to -6.7) | -54.4 | 0/24 | -14.5 |
| on 2023's $2.31, 2025 | 52 | not yet | not yet | - | -4.9 |

**What happened**
- **CHEAP was wrong: 3 of 96 scored dates.** The three are in January and February 2022. The median lost 8.7% in two years, dividends included, while SPY gained: 51.5 points behind.
- **RICH was right again, 23 of 23,** and FAIR was wrong 36 of 36, all on the low side. No date of the range cleared the 15% a year hurdle, so any call but RICH was wrong almost every time.
- **The fall was slow, not an event.** 129 of 155 scored dates lost money over two years. The price went from $33-44 in 2022 to $21.57 on 2026-03-20, while volume/mix fell in every quarter
  from Q1 2022 to Q3 2026.
- **Every tier lost,** two-year medians: BUY -7.1% (82 dates), ACCUMULATE -19.4% (43 dates), WATCHLIST -19.3% (23 dates), AVOID -28.0% (7 dates). All trailed SPY by 48 points or more.
- **The EPP floor was broken after all 155 scored dates.** The 21 dates at or below it did a little better (median -3.4%) than the 134 above it (-15.6%), and still trailed SPY by 45.8 points.
- **Robustness helped a little:** CHEAP in all eight variants had a median of +0.4%, CHEAP in only some -13.4%; both far behind SPY.
- **The impairments of 2024-2026 confirm the direction, and the model could not show it:** the years they distort leave the history, and an older, better year stays the anchor.

**Hypotheses for the live model** (to test on other tickers, not to apply here)
1. CHEAP while volume/mix has fallen for four quarters or more is a different call from CHEAP with stable volume. Test it as a separate label.
2. When the company's own guide for the year is below the anchor EPS, compute the P/E on both. Here the adjusted 2026 guide of $2.07-2.13 stands below the GAAP anchor of $2.31.
3. Impairments that come back (every year from 2018 to 2026) are not one-offs. Test a rule that stops leaving a year out after the second impairment in five years.

## Across all years, 2017-2026 (HINDSIGHT)

`python3 retro/tools/all_years_summary.py KHC`; its `--check` compares these tables with the archive. 514 dates, 410 of them scored over two years (2017-02-17 to 2024-12-20).

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 289 | 99 (34%) | 24% | +1.8% | -17.0 | 23% |
| FAIR | 36 | 0 (0%) | 30% | -18.6% | -62.8 | 0% |
| RICH | 85 | 85 (100%) | 76% | -56.2% | -78.8 | 0% |
| All | 410 | 184 (45%) |  | -10.1% | -52.2 | 16% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2017 | 76.71-96.65 | 0/0/46 | -58.5% | -82.8 | 0 | 46 of 46 |
| 2018 | 43.57-79.66 | 36/0/16 | -40.9% | -60.1 | 0 | 16 of 52 |
| 2019 | 25.33-47.76 | 52/0/0 | +34.1% | -13.6 | 29 | 29 of 52 |
| 2020 | 22.28-35.59 | 53/0/0 | +28.2% | +3.2 | 20 | 38 of 53 |
| 2021 | 31.99-44.13 | 52/0/0 | +2.5% | +0.6 | 2 | 29 of 52 |
| 2022 | 33.03-44.29 | 52/0/0 | -0.1% | -39.3 | 0 | 3 of 52 |
| 2023 | 31.31-42.59 | 20/29/3 | -16.1% | -65.6 | 0 | 3 of 52 |
| 2024 | 30.52-38.16 | 24/7/20 | -21.7% | -58.7 | 0 | 20 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 308 | +0.3% | -25.1 | 22% |
| tier ACCUMULATE | 45 | -19.5% | -61.6 | 0% |
| tier WATCHLIST | 23 | -19.3% | -65.4 | 0% |
| tier AVOID | 34 | -58.5% | -83.1 | 0% |
| price below the EPP floor | 123 | +4.4% | -26.9 | 15% |
| price above the EPP floor | 287 | -15.5% | -58.1 | 17% |
| CHEAP on the highest EPS of the history | 199 | +0.7% | -23.7 | 16% |
| CHEAP on a lower EPS | 90 | +19.0% | -7.8 | 39% |
| label holds in every robustness variant | 242 | -0.2% | -27.9 | 18% |
| label changes in some variant | 168 | -16.4% | -58.3 | 14% |

**What the ten years say**
- **184 of 410 calls were right (45%).** RICH on every date would have been right 310 times (76%). The stock went from $96.65 to $23.49 and beat SPY over two years on 67 dates of 410.
- **RICH was right on all 85 dates, CHEAP on 99 of 289 (34%), FAIR on none of 36.** CHEAP still did better than the same call on every date (24%).
- **CHEAP worked once: from the day the first impairments were public until 2021.** Of its 99 hits, 96 lie between 2019-02-22 and 2021-12-31. Before that it was 0 of 43, after it 3 of 96.
- **The adjusted gap ranked the dates well,** +0.74 over all of them and the right sign in each of the eight years. The entry price did too (-0.83), but in a stock that fell for ten
  years that mostly restates the trend. The proxy composite, the signals alone, had the right sign in four years of eight.
- **CHEAP on a lower EPS than the best year of the history did better** (median +19.0% against +0.7%): most of those dates sit on 2019's $1.58, just after the fall.
- **The EPP floor was broken within two years on 365 of 410 dates.** Dates below it were no better against SPY (15% beat it) than dates above it (17%).
- **This is one stock in one long decline,** with overlapping two-year windows: a handful of independent events, not 410.

**Hypotheses across the range** (never inputs)
1. The size of the adjusted gap carried more than the label. Test whether a wider CHEAP threshold helps on other staples.
2. A slow decline in volume beats a low multiple. The floor and the percentile both come from the stock's own past, so neither can see that the past no longer applies.
3. RICH deserves more trust than CHEAP on a company whose volumes shrink, even when the P/E looks ordinary.

**For the live position (hindsight, no rule):** the last date reads CHEAP, tier BUY, at $23.49 with a gap of +0.57. The same label on the 52 dates of 2025 that have a one-year result lost a median
of 5.0% and beat SPY on 4. On this record the label alone is not a reason to buy; the evidence to wait for is volume/mix above zero, which no quarter of 2022-2026 showed.
