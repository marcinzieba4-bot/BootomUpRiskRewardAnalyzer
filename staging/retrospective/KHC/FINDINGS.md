# KHC 2017: findings (HINDSIGHT)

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
