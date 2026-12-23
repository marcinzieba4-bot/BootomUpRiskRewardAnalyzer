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

# MPC 2014-2017: findings (HINDSIGHT)

Computed on 2026-12-23, after the 208 models, the README part and the firewall result were committed. Labels and hypotheses, **never inputs**.
Tables by `python3 retro/generators/mpc/findings_tables.py --from 2014-01-06 --to 2017-12-31`; figures are medians.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| FAIR | 18 | +50.8 | +31.6 | +113.3 | +75.3 | +63.8 | +17.3 | +74.8 | -16.6 | 1/18 |
| RICH | 190 | +20.1 | +11.1 | +10.0 | -10.1 | +32.2 | -6.7 | +6.3 | -48.2 | 127/190 |
| 2014 H1 | 25 | +17.0 | +2.7 | -13.3 | -25.9 | +23.6 | -9.5 | +9.2 | -48.2 | 25/25 |
| 2014 H2 | 26 | +20.6 | +17.8 | +2.6 | -8.8 | +43.3 | +8.8 | -3.8 | -48.2 | 23/26 |
| 2015 H1 | 26 | -23.2 | -24.4 | +7.8 | -10.6 | +55.3 | +18.6 | -12.8 | -48.2 | 22/26 |
| 2015 H2 | 27 | -13.4 | -22.6 | +18.1 | -11.4 | +41.7 | +6.0 | -0.8 | -48.2 | 24/27 |
| 2016 H1 | 25 | +42.1 | +20.9 | +104.8 | +69.9 | +68.7 | +21.3 | +60.3 | -20.9 | 0/25 |
| 2016 H2 | 27 | +34.6 | +16.1 | +96.3 | +60.5 | +44.5 | -0.7 | +65.3 | -16.6 | 0/27 |
| 2017 H1 | 26 | +48.0 | +27.8 | +27.6 | +2.9 | -17.2 | -50.6 | +42.5 | -37.1 | 10/26 |
| 2017 H2 | 26 | +35.4 | +21.5 | +7.3 | -17.4 | -26.7 | -70.9 | +5.9 | -48.3 | 24/26 |
| all | 208 | +22.2 | +12.4 | +12.3 | -8.6 | +34.8 | -1.6 | +10.4 | -48.2 | 128/208 |

2-year scenario landing by class: FAIR BASE 1, FAIR BULL 17, RICH BASE 35, RICH BULL 155

**What happened**
- **RICH was right in 2014 and 2015 and wrong in 2016.** The 103 RICH dates of 2014-2015 returned +4.1% in two years, 12.0 points behind SPY; the
  check counts 93 as right. The 35 RICH dates of 2016 ($38 to $51) returned +91.3%, 52.9 points ahead, and none was right.
- **FAIR found the low, not the size of it.** The 17 FAIR dates of February to July 2016 ($32 to $37) returned +114.5%, 76.0 points ahead of SPY. The
  9 RICH dates between February and July returned +99.7%, so most of the gain came from the period, not from the label. No date reached CHEAP.
- **2017 split in two.** RICH dates returned +11.6%, 13.6 points behind SPY. The first half gained 27.6% and the second 7.3%, with a median
  drawdown of 48.3% in the second half's two years.
- **Nothing landed in BEAR or XBULL.** 172 of 208 dates landed in the BULL band after two years, and 36, all in 2014, in BASE. BEAR stood at $1 to $6
  on every date; the lowest close within two years of a median date was 48% below its peak, far above that.
- **Ratio B ranked better than the gap.** On the 117 dates where it is finite, a lower Ratio B went with a higher two-year return (rank correlation
  -0.54); the adjusted gap ranked the returns only weakly (+0.35 on all 208 dates).

**Hypotheses for the live model** (to test on other tickers, not to apply here)
1. For a refiner a RICH label from one trough year's BEAR is close to constant. What varied usefully was Ratio B's level, not the class.
2. BASE on reported revenue growth was lowest when oil prices were lowest, in early 2016, which held the class at FAIR when the stock was cheapest.
3. GAAP EPS with an inventory charge in one year and its reversal in the next makes the anchor of both years less reliable (21 classes).

**Limits.** The dates overlap almost entirely and cover one price cycle: a fall from late 2015 to mid-2016 and a rise to 2018. That is one or two
independent observations, not a hit rate.
