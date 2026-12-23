# MPC 2011-2013: findings (HINDSIGHT)

Computed on 2026-12-23, after the models, the README section and the firewall result were committed. These are labels and hypotheses,
**never inputs**: nothing here may change a rule, a fact or an MPC model (CLAUDE.md, "Outcomes"). Tables by
`python3 retro/generators/mpc/findings_tables.py`; "vs SPY" is total return less SPY's over the same span. Figures are medians.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 17 | +82.3 | +54.7 | +144.3 | +92.1 | +171.5 | +101.2 | +125.9 | -31.9 | 17/17 |
| FAIR | 21 | +41.3 | +24.8 | +91.6 | +44.4 | +128.7 | +67.7 | +89.6 | -31.9 | 2/21 |
| RICH | 82 | +31.8 | +7.2 | +56.6 | +19.1 | +75.9 | +29.1 | +43.2 | -31.9 | 18/82 |
| 2011 H2 | 15 | +77.5 | +54.7 | +144.3 | +92.1 | +171.5 | +101.2 | +123.7 | -31.9 | 10/15 |
| 2012 H1 | 26 | +100.4 | +84.8 | +122.3 | +79.5 | +154.8 | +93.2 | +91.2 | -31.9 | 2/26 |
| 2012 H2 | 26 | +42.2 | +13.4 | +72.3 | +23.9 | +96.5 | +49.0 | +58.0 | -31.9 | 0/26 |
| 2013 H1 | 26 | +9.8 | -9.9 | +29.7 | -8.1 | -4.8 | -37.9 | +10.9 | -28.9 | 18/26 |
| 2013 H2 | 27 | +21.8 | +3.9 | +46.8 | +26.1 | +23.6 | -8.6 | +33.4 | -25.5 | 7/27 |
| all | 120 | +38.4 | +13.4 | +61.8 | +29.7 | +85.6 | +37.5 | +52.0 | -31.9 | 37/120 |

2-year scenario landing by class: CHEAP BASE 8, CHEAP BULL 1, CHEAP XBULL 8, FAIR BASE 7, FAIR BULL 7, FAIR XBULL 7, RICH BASE 4, RICH BULL 78

**What happened**
- **The order of the classes was right, the RICH label was not.** CHEAP dates returned +144.3% in two years, FAIR +91.6% and RICH +56.6%. But RICH
  also beat the 15%/yr hurdle (+32.2%) and SPY by 19.1 points; the check counts 18 of 82 RICH calls as right.
- **Results depend on the entry price.** The 44 RICH dates of 2012 ($37 to $63) returned +83.4%, 38.0 points ahead of SPY. The 38 of 2013 ($62
  to $92) returned +30.0%, 1.6 points behind it. The first half of 2013 was the weakest part of the series (+29.7%, 8.1 points behind).
- **All 17 CHEAP calls held, in two clusters.** Twelve are of September 2011 to January 2012 and rest on 2010's $1.74 of EPS. Five are of
  September and October 2013 and rest on revenue growth that held a purchased refinery. Neither anchor described the earnings to come.
- **The class switched to RICH on the strongest news.** On 2012-02-02 the 2011 EPS replaced 2010's, the multiple fell from about 21x to 6.3x, and the
  reading turned from FAIR to RICH. The stock doubled in the following year on the median date of 2012's first half (+100.4%).
- **The upper scenarios were nearer the mark.** 101 of 120 dates landed in the BULL or XBULL band after two years, 19 in BASE, none in BEAR.

**Hypotheses for the live model** (to test on other tickers, not to apply here)
1. After a spin-off, the stock's own P/E percentile says little in the first year or two: when a trough year's EPS is replaced, the whole
   window is restated and any price rise reads RICH.
2. A BEAR case set by one trough year (2009) puts the downside near a total loss on every date, so Ratio B mostly measures the upside.
3. For a refiner, reported revenue growth as BASE follows crude prices and purchases, not earnings.

**Limits.** The 120 weekly dates overlap almost entirely: they are one stock over one episode, close to a single observation, and not a hit
rate. The rise also came with a strong market for US refiners and wide crude differentials.
