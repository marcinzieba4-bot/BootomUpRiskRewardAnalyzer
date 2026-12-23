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

# MPC 2018-2021: findings (HINDSIGHT)

Computed on 2026-12-23, after the 209 models, the README part and the firewall result were committed. Labels and hypotheses, **never inputs**.
Tables by `python3 retro/generators/mpc/findings_tables.py --from 2018-01-01 --to 2021-12-31`; figures are medians.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 119 | -0.1 | -19.9 | +27.6 | -23.3 | +114.4 | +79.8 | -4.9 | -73.2 | 57/119 |
| FAIR | 30 | -18.6 | -27.6 | -48.8 | -65.9 | -14.2 | -73.8 | -34.0 | -80.8 | 0/30 |
| RICH | 60 | +53.8 | +34.4 | +133.8 | +127.9 | +229.2 | +193.1 | +90.7 | -30.2 | 12/60 |
| 2018 H1 | 26 | -15.0 | -23.9 | -44.8 | -59.0 | -15.8 | -69.3 | -26.0 | -80.8 | 10/26 |
| 2018 H2 | 26 | -19.2 | -28.5 | -46.6 | -72.2 | -10.9 | -73.8 | -40.7 | -80.5 | 2/26 |
| 2019 H1 | 26 | -24.1 | -37.2 | -3.2 | -48.4 | +47.3 | -15.8 | -36.8 | -75.6 | 3/26 |
| 2019 H2 | 26 | -30.7 | -46.5 | +10.7 | -38.6 | +91.8 | +60.0 | -12.1 | -75.6 | 2/26 |
| 2020 H1 | 26 | +76.5 | +34.6 | +174.9 | +141.0 | +231.4 | +185.6 | +93.8 | -34.8 | 18/26 |
| 2020 H2 | 27 | +68.1 | +34.4 | +196.9 | +187.5 | +306.8 | +274.8 | +127.8 | -30.2 | 12/27 |
| 2021 H1 | 25 | +63.4 | +50.8 | +139.3 | +133.0 | +241.2 | +216.3 | +91.0 | -30.2 | 0/25 |
| 2021 H2 | 27 | +71.6 | +86.3 | +146.5 | +144.8 | +176.4 | +143.3 | +105.1 | -30.2 | 22/27 |
| all | 209 | +1.2 | -7.0 | +38.1 | -10.1 | +126.6 | +93.2 | +2.5 | -57.5 | 69/209 |

2-year scenario landing by class: CHEAP BASE 29, CHEAP BEAR 62, CHEAP BULL 28, FAIR BEAR 27, FAIR BULL 3, RICH BEAR 8, RICH BULL 52

**What happened**
- **The order of the classes was wrong.** RICH dates returned +133.8% in two years, 127.9 points ahead of SPY. CHEAP dates returned +27.6%, 23.3 points
  behind it. The check counts 57 of 119 CHEAP calls, 12 of 60 RICH calls and no FAIR call as right.
- **CHEAP was three different calls.** The 65 of 2018 and 2019 ($46 to $69) ran into 2020: 5 were right, the 52 of 2019 returned +8.7%, 42.6 points behind
  SPY. The 28 of March to October 2020 ($19 to $39) returned +234.3%, all right. The 22 of August to December 2021 returned +148.5%, all right.
- **RICH was wrong for nine months in a row.** The 39 RICH dates of November 2020 to July 2021 ($32 to $64) returned +145.1%,
  140.6 points ahead of SPY, and none was right. The 12 RICH calls that held are all of 2018.
- **The purchase misled in 2019, the rebound did not in 2021.** Both put BASE far above any earnings growth the company had shown. The first was followed
  by a loss year, the second by two years of strong returns.
- **The BUY tier split the same way:** 5 of 38 right in 2019, 47 of 54 in 2020-2021. The 16 dates that were RICH in class but BUY or ACCUMULATE in tier
  (August 2020 to January 2021) returned +192.0%.
- **Price ranked better than any signal.** The rank correlation of the two-year return with the price itself was -0.85, with Ratio B -0.42 (205 dates
  where it is finite) and with the adjusted gap -0.36, the wrong sign.
- **The BEAR price of $1 to $5 was never near.** The lowest weekly close was $18.95 (2020-03-20). 97 dates landed in the BEAR band after two years,
  because the check takes the nearest scenario price and BASE stood far above the stock, not because it reached BEAR.

**Hypotheses for the live model** (to test on other tickers, not to apply here)
1. Revenue growth that holds a large purchase should not set BASE for a refiner: the 52 CHEAP dates of 2019 rest on it (19 classes move without it).
2. When the latest year is a loss and leaves the history, the anchor is stale. The class then follows quarterly revenue growth alone: RICH while sales
   fell, CHEAP once they rose, with the stock up between the two.
3. For a cyclical stock in a slump, a low Ratio B beside a RICH class is worth a second look: here the tier was nearer the outcome than the class.

**Limits.** The dates overlap almost entirely and cover one fall and one rise, both set by the pandemic and by the refining margins after it. That is one
or two independent observations, not a hit rate.
