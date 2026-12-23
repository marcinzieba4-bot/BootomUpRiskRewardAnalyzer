# KHC 2017-2021: findings (HINDSIGHT)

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
