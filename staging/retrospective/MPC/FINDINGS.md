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

# MPC 2022-2026: findings (HINDSIGHT)

Computed on 2026-12-23, after the 259 models, the README part and the firewall result were committed. Labels and hypotheses, **never inputs**.
Tables by `python3 retro/generators/mpc/findings_tables.py --from 2022-01-03 --to 2026-12-18`; figures are medians. The two-year view ends with the
date 2024-12-20 (155 dates) and the one-year view with 2025-12-19 (207); later dates show n/a, and their drawdown covers the days so far.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 108 | +14.7 | -3.3 | +39.6 | -6.1 | +137.9 | +73.4 | +23.8 | -40.9 | 59/102 |
| FAIR | 1 | -43.2 | -42.0 | +13.6 | -15.7 | n/a | n/a | -18.0 | -45.9 | 0/1 |
| RICH | 150 | +57.0 | +40.2 | +84.6 | +48.5 | +79.0 | +22.2 | +86.7 | -30.9 | 9/52 |
| 2022 H1 | 25 | +54.9 | +63.1 | +124.3 | +109.7 | +92.6 | +46.3 | +73.7 | -30.2 | 4/25 |
| 2022 H2 | 27 | +41.4 | +24.0 | +69.5 | +7.8 | +85.5 | +11.6 | +62.7 | -27.6 | 5/27 |
| 2023 H1 | 26 | +55.3 | +27.8 | +26.1 | -23.9 | +92.7 | +21.6 | +34.7 | -42.3 | 13/26 |
| 2023 H2 | 26 | +9.2 | -23.1 | +29.9 | -21.9 | +162.6 | +92.4 | +8.6 | -45.9 | 11/26 |
| 2024 H1 | 26 | -8.0 | -30.2 | +22.0 | -13.8 | n/a | n/a | +2.7 | -45.9 | 10/26 |
| 2024 H2 | 26 | +14.7 | -1.7 | +144.3 | +112.1 | n/a | n/a | +47.2 | -31.9 | 25/25 |
| 2025 H1 | 26 | +57.7 | +33.2 | n/a | n/a | n/a | n/a | +120.4 | -30.9 | 0/0 |
| 2025 H2 | 26 | +107.5 | +93.6 | n/a | n/a | n/a | n/a | +113.4 | -30.9 | 0/0 |
| 2026 H1 | 26 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -30.9 | 0/0 |
| 2026 H2 | 25 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -30.9 | 0/0 |
| all | 259 | +34.5 | +16.2 | +49.2 | +5.1 | +101.9 | +43.3 | +52.3 | -30.9 | 68/155 |

2-year scenario landing by class: CHEAP BASE 70, CHEAP BEAR 13, CHEAP BULL 19, CHEAP None 6, FAIR BASE 1, RICH BULL 21, RICH None 98, RICH XBULL 31

**What happened**
- **Neither label helped.** RICH dates returned +84.6% in two years, 48.5 points ahead of SPY, and CHEAP dates +39.6%, 6.1 points behind it. The check
  counts 9 of 52 RICH calls and 59 of 102 CHEAP calls as right.
- **RICH was wrong in 2022 because the anchor was a poor year.** The 52 RICH dates from 2022-02-03 to 2023-01-27 ($77 to $133) stood at 31 to 54 times 2021's
  $2.45, while the quarters of 2022 were already earning several times that. They beat SPY by 48.5 points at the median.
- **CHEAP on peak earnings disappointed in 2023.** The 52 dates from February 2023 to January 2024 ($109 to $161), at 4 to 6 times 2022's $26.16, returned +28.0%,
  24.1 points behind SPY: 20 right. EPS then fell to $9.51 in 2024.
- **The same label paid again after the price had fallen.** The CHEAP dates to July 2024 ($165 to $209) returned +40.4%, 4.0 points behind SPY. The 21 scored ones from
  August 2024 ($133 to $180) returned +145.1%, 118.1 points ahead, all right, with the stock's rise of 2026 in them.
- **RICH since February 2025 has been wrong so far.** Its 46 dates with a full year returned +83.0% in that year, 63.0 points ahead of SPY; none has a two-year result yet.
- **No signal ranked well.** Rank correlations with the two-year return: price -0.36, adjusted gap +0.14, and Ratio B +0.43 (142 dates where it is finite), the
  wrong sign.

**Hypotheses for the live model** (to test on other tickers, not to apply here)
1. A cyclical company's last full year is a poor anchor once the quarters move far from it: RICH on a trough year and CHEAP on a peak year are the
   same error in both directions. Trailing four quarters, or a mid-cycle figure, would be the variants to test.
2. A CHEAP label on the highest EPS in the history deserves a check against that peak before it is acted on.
3. A record XBULL or BEAR from one pair of years (+210.6%, -59.8% a year) carries no information about the next two.

**Limits.** The dates overlap almost entirely and cover two rises and one fall of refining margins: two or three independent observations, not a hit rate. A
two-year result is missing for 104 of the 259 dates.

## Across 2011-2026 (HINDSIGHT)

All 796 dates from 2011-09-23 to 2026-12-18; the 692 to 2024-12-20 have a two-year result. Numbers and tables by
`python3 retro/tools/all_years_summary.py MPC` (`--check` proves the tables). They are labels, never inputs.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 238 | 133 (56%) | 57% | +40.2% | -5.0 | 48% |
| FAIR | 70 | 3 (4%) | 25% | +50.9% | +29.1 | 59% |
| RICH | 384 | 166 (43%) | 43% | +32.5% | +3.0 | 53% |
| All | 692 | 302 (44%) |  | +36.7% | +3.0 | 52% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2011 | 27.06-38.33 | 10/5/0 | +144.3% | +92.1 | 15 | 10 of 15 |
| 2012 | 31.66-62.83 | 2/6/44 | +90.4% | +45.2 | 52 | 2 of 52 |
| 2013 | 61.99-91.73 | 5/10/38 | +35.6% | +6.7 | 31 | 25 of 53 |
| 2014 | 76.91-96.92 | 0/1/50 | -1.8% | -15.2 | 0 | 48 of 51 |
| 2015 | 46.09-105.57 | 0/0/53 | +10.0% | -11.2 | 3 | 46 of 53 |
| 2016 | 31.59-50.78 | 0/17/35 | +101.0% | +64.2 | 48 | 0 of 52 |
| 2017 | 47.90-66.36 | 0/0/52 | +11.6% | -13.6 | 9 | 34 of 52 |
| 2018 | 56.74-84.51 | 13/27/12 | -46.0% | -66.0 | 0 | 12 of 52 |
| 2019 | 45.76-68.01 | 52/0/0 | +8.7% | -42.6 | 5 | 5 of 52 |
| 2020 | 18.95-60.22 | 32/3/18 | +193.8% | +173.5 | 51 | 30 of 53 |
| 2021 | 43.16-67.52 | 22/0/30 | +143.8% | +140.1 | 52 | 22 of 52 |
| 2022 | 70.70-125.20 | 4/0/48 | +90.1% | +53.9 | 47 | 9 of 52 |
| 2023 | 108.81-155.31 | 48/0/4 | +28.0% | -23.9 | 20 | 24 of 52 |
| 2024 | 133.38-219.13 | 50/1/0 | +59.4% | +20.0 | 34 | 35 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 193 | +48.3% | +5.2 | 53% |
| tier ACCUMULATE | 55 | +93.0% | +48.5 | 58% |
| tier WATCHLIST | 77 | +64.3% | +30.6 | 68% |
| tier AVOID | 367 | +26.6% | -2.7 | 47% |
| price below the EPP floor | 88 | +49.1% | +5.4 | 53% |
| price above the EPP floor | 604 | +34.2% | +2.8 | 51% |
| CHEAP on the highest EPS of the history | 75 | +24.4% | -26.9 | 21% |
| CHEAP on a lower EPS | 163 | +110.4% | +61.3 | 61% |
| label holds in every robustness variant | 476 | +30.2% | -4.2 | 46% |
| label changes in some variant | 216 | +61.8% | +30.0 | 64% |

**What fifteen years show**
- **The labels added nothing to the direction of the stock.** 302 of 692 calls held (44%). CHEAP held on 56% of its dates, where calling every date CHEAP would have held
  on 57%. RICH held on 43%, the same as RICH on every date. FAIR held on 3 of 70.
- **RICH did not mean poor returns:** +32.5% in two years, 3.0 points ahead of SPY, against +40.2% and 5.0 points behind for CHEAP. RICH was mostly right in 2014 and 2015 (93 of
  its 103 dates), and wrong on nearly every date in 2012, 2016 and 2022.
- **Where the anchor stood mattered more than the label.** CHEAP on a lower EPS returned +110.4%, 61.3 points ahead of SPY (163 dates). CHEAP on the highest EPS in
  the history returned +24.4%, 26.9 points behind (75 dates, 48 of them in 2023).
- **Within a year, a lower entry price went with a higher return in all fourteen years** (-0.39 over all dates). That is partly arithmetic, since the entry price is part of the
  return. The adjusted gap ranks correctly inside each year too, but has the wrong sign over all dates (-0.12): levels cannot be compared across years here.
- **The robust labels were the weaker ones.** Labels that hold in all eight variants returned +30.2%, 4.2 points behind SPY; those that change returned +61.8%, 30.0 ahead.
- **The panic floor says little:** 88 dates below it returned +49.1% and beat SPY by 5.4 points. The 20 of 2020 all beat it; of the 48 of 2023, 11 did.

**What it might mean, to be tested on other refiners first**
1. For a refiner without a guide, the class reads the age of last year's EPS and the latest change in fuel prices more than value.
2. A trough year in the window sets a BEAR price near zero for up to ten years, which makes Ratio B a measure of the upside only.
3. The most useful single check was whether the EPS in use is the peak of the history. It was found by looking at outcomes, so it is a hypothesis, not a rule.

**Limits.** One stock, about seven independent two-year spans, and three large swings (2011-2015, 2018-2020, 2020-2026). On the last date, 2026-12-18, the reading is
RICH and AVOID at $359.81; by this record that label alone says nothing reliable about the next two years.
