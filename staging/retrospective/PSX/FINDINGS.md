# PSX 2012-2013: findings (HINDSIGHT)

Computed on 2026-12-23, after the models, the README section and the firewall result were committed. These are labels and hypotheses,
**never inputs**: nothing here may change a rule, a fact or a PSX model (CLAUDE.md, "Outcomes"). Tables by
`python3 retro/generators/psx/findings_tables.py`; "vs SPY" is total return less SPY's over the same span.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| FAIR | 1 | +52.0 | +31.8 | +53.1 | +22.2 | +49.7 | +11.0 | +37.6 | -32.5 | 0/1 |
| RICH | 74 | +35.0 | +12.2 | +40.7 | +10.3 | +45.0 | +9.5 | +31.3 | -32.5 | 20/74 |
| 2012 H2 | 22 | +38.6 | +14.2 | +73.3 | +33.6 | +87.4 | +44.0 | +66.0 | -21.6 | 1/22 |
| 2013 H1 | 26 | +29.9 | +11.3 | +27.8 | -7.3 | +41.5 | +3.9 | +24.1 | -32.5 | 17/26 |
| 2013 H2 | 27 | +34.2 | +16.2 | +40.1 | +17.6 | +39.3 | +6.1 | +28.1 | -32.5 | 2/27 |
| all | 75 | +35.5 | +12.3 | +40.8 | +11.0 | +45.2 | +9.6 | +31.4 | -32.5 | 20/75 |

2-year scenario landing by class: FAIR BULL 1, RICH BASE 1, RICH BEAR 3, RICH BULL 47, RICH XBULL 23

**What happened**
- **The RICH reading did not pay as a warning.** The median RICH date returned +40.7% in two years, above the 15%/yr hurdle (+32.2%) and 10.3
  points ahead of SPY. The two-year check counts 20 of 74 RICH calls as right.
- **Results depend on the entry price.** The 22 dates of late 2012 ($38 to $53) beat SPY by a median 33.6 points over two years. The 26 dates of
  early 2013, at $51 to $70, trailed it by 7.3.
- **The three BUY tiers were among the weaker dates.** 2013-01-31 to 2013-02-15 returned a median +23.9% in two years, 16.6 points behind SPY. Their
  Ratio B rested on one growth figure measured between two years (+49.5%/yr).
- **The upper scenarios were nearer the mark.** 71 of 75 dates landed in the BULL or XBULL band after two years, 1 in BASE and 3 in BEAR.

**Hypotheses for the live model** (to test on other tickers, not to apply here)
1. After a spin-off, the stock's own P/E percentile says little in the first year or two: the window is the re-rating itself, so a rising
   price reads RICH by construction.
2. A Ratio B built on a growth rate between only two years deserves less weight, whichever way it points.
3. For a refiner, sales growth as BASE follows crude prices, not earnings.

**Limits.** The 75 weekly dates overlap almost entirely: they are one stock over one episode, close to a single observation, and not a hit
rate. The 2012 rise also came with a strong market for US refiners.

# PSX 2014-2017: findings (HINDSIGHT)

Computed on 2026-12-23, after the 2014-2017 models, the README part and the firewall result were committed. Labels and hypotheses, **never
inputs**, as above. Tables by `python3 retro/generators/psx/findings_tables.py --from 2014-01-01 --to 2017-12-31`.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| RICH | 209 | +6.9 | -3.9 | +18.2 | -4.8 | +23.0 | -18.9 | +6.7 | -25.7 | 125/209 |
| 2014 H1 | 26 | -0.0 | -13.8 | +10.9 | -2.6 | +8.2 | -25.4 | +2.9 | -32.5 | 16/26 |
| 2014 H2 | 26 | +5.3 | +1.3 | +6.3 | -6.2 | +23.3 | -10.8 | +2.0 | -26.9 | 18/26 |
| 2015 H1 | 26 | +8.6 | +10.1 | +7.2 | -10.6 | +48.5 | +12.7 | +3.2 | -22.2 | 21/26 |
| 2015 H2 | 27 | -0.7 | -8.9 | +13.9 | -13.4 | +45.4 | -2.4 | +0.2 | -22.2 | 27/27 |
| 2016 H1 | 25 | +1.8 | -17.9 | +36.5 | -12.6 | +23.3 | -23.9 | +10.4 | -16.5 | 11/25 |
| 2016 H2 | 27 | +14.2 | -3.9 | +47.4 | +10.5 | +42.4 | -3.1 | +30.5 | -16.2 | 8/27 |
| 2017 H1 | 26 | +31.3 | +14.4 | +23.1 | -0.1 | +7.1 | -25.9 | +31.6 | -36.4 | 14/26 |
| 2017 H2 | 26 | +27.0 | +8.8 | +24.6 | +1.6 | -21.8 | -66.0 | +4.6 | -36.4 | 10/26 |
| all | 209 | +6.9 | -3.9 | +18.2 | -4.8 | +23.0 | -18.9 | +6.7 | -25.7 | 125/209 |

2-year scenario landing by class: RICH BASE 27, RICH BULL 182

Every date reads RICH, so the class separates nothing. Two of the model's own readings do (medians, two years):

| Split of the 209 dates | dates | 1y total % | 2y total % | 2y vs SPY |
|---|---|---|---|---|
| P/E at or below the 50th percentile of its own range | 30 | +8.9 | +52.7 | +16.1 |
| 51st to 85th percentile | 86 | +15.1 | +16.1 | -6.7 |
| above the 85th | 93 | +1.2 | +13.9 | -5.0 |
| adjusted gap above 0 | 26 | +6.7 | +32.9 | +6.8 |
| gap 0 to -0.50 | 69 | +13.4 | +21.7 | -3.0 |
| gap at -0.50 or below | 114 | +4.8 | +15.9 | -6.7 |

**What happened**
- **RICH was right more often than not (125 of 209).** The median date returned +18.2% in two years, under the 15%/yr hurdle (+32.2%) and 4.8 points behind SPY. 40 of 209
  dates cleared the hurdle, and 78 beat SPY. In 2012-2013 the same class was mostly wrong.
- **The best entries were still labelled RICH.** The 30 dates in the lower half of the stock's own P/E range (January 2015 to November 2016)
  returned a median +52.7%, 16.1 points ahead of SPY. The two-year check counts 4 of these 30 calls as right.
- **The bear case never came near.** After two years 182 dates were nearest the BULL price, 27 nearest BASE, none nearest BEAR. The BEAR price was $0-1 on every date.
- **WATCHLIST was no better than AVOID.** The 14 dates of 2017 returned a median +20.5% in two years, 4.7 points behind SPY.

**Hypotheses for the live model** (to test on other tickers, not to apply here)
1. When one trough year sets BEAR to near zero, Ratio B stops separating dates. The stock's own P/E percentile and the adjusted gap then carry
   what information there is.
2. For a refiner, sales growth misreads the cycle: it was most negative in 2015, when earnings were highest.
3. A trough-year EPS as the anchor (2016's $2.82 through 2017) makes the multiple look extreme just when earnings are lowest.

**Limits.** The dates overlap heavily: four years of one stock are about two independent two-year spans, not 209 observations. The percentile
split was found after looking at the outcomes, and 28 of its 30 dates come from 2016 alone, so it is
close to one observation.

# PSX 2018-2021: findings (HINDSIGHT)

Computed on 2026-12-23, after the 2018-2021 models, the README part and the firewall result were committed. Labels and hypotheses, **never
inputs**, as above. Tables by `python3 retro/generators/psx/findings_tables.py --from 2018-01-01 --to 2021-12-31`.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 92 | -4.0 | -16.2 | +9.4 | -41.8 | +22.4 | -15.5 | -19.5 | -62.7 | 39/92 |
| FAIR | 34 | +16.4 | -6.8 | +32.0 | +13.8 | +75.5 | +40.9 | +14.9 | -32.7 | 13/34 |
| RICH | 83 | +6.2 | -11.0 | -17.3 | -40.0 | -5.9 | -68.7 | -8.6 | -64.8 | 57/83 |
| 2018 H1 | 26 | -8.3 | -7.9 | -27.9 | -38.6 | -15.1 | -66.3 | -5.6 | -65.9 | 26/26 |
| 2018 H2 | 26 | -4.5 | -8.7 | -40.3 | -64.0 | -16.2 | -88.2 | -24.5 | -64.8 | 26/26 |
| 2019 H1 | 26 | -9.5 | -23.6 | -6.1 | -50.9 | +4.1 | -62.0 | -29.0 | -64.8 | 4/26 |
| 2019 H2 | 26 | -37.9 | -54.8 | -23.8 | -78.7 | -0.6 | -37.9 | -30.0 | -64.8 | 0/26 |
| 2020 H1 | 26 | +16.9 | -21.1 | +33.3 | -9.6 | +42.6 | -1.1 | +5.3 | -50.7 | 14/26 |
| 2020 H2 | 27 | +23.3 | -11.8 | +61.7 | +44.6 | +110.7 | +77.7 | +34.9 | -32.7 | 12/27 |
| 2021 H1 | 25 | +12.0 | +4.8 | +30.2 | +22.7 | +92.8 | +63.6 | +14.9 | -32.7 | 4/25 |
| 2021 H2 | 27 | +32.2 | +41.8 | +68.3 | +67.2 | +100.2 | +68.4 | +40.0 | -32.7 | 23/27 |
| all | 209 | +7.7 | -12.0 | +7.9 | -26.5 | +24.2 | -15.5 | +0.5 | -50.7 | 109/209 |

2-year scenario landing by class: CHEAP BASE 58, CHEAP BEAR 26, CHEAP BULL 8, FAIR BASE 27, FAIR BULL 7, RICH BASE 52, RICH BEAR 1, RICH BULL 30

The classes, split by the EPS anchor in force (medians):

| Dates | dates | price range | 1y total % | 2y total % | 2y vs SPY | 3y total % | call hit 2y |
|---|---|---|---|---|---|---|---|
| RICH, 2018-01-05 to 2019-02-01 ($2.82, then $4.38) | 56 | $82-123 | -4.5 | -30.8 | -56.9 | -14.7 | 56/56 |
| CHEAP, 2019-02-08 to 2020-01-24 ($11.71) | 51 | $81-120 | -33.8 | -13.1 | -59.9 | +0.5 | 0/51 |
| CHEAP, 2020 ($8.05) | 19 | $47-75 | +49.2 | +67.2 | +16.0 | +120.8 | 17/19 |
| FAIR, 2020 ($8.05) | 19 | $59-91 | +17.5 | +41.2 | +8.2 | +56.0 | 8/19 |
| RICH, 2020-05-29 to 2021-04-23 ($8.05) | 27 | $59-89 | +11.2 | +47.5 | +41.1 | +102.1 | 1/27 |
| FAIR, 2021 ($8.05) | 14 | $72-91 | +15.1 | +21.9 | +17.4 | +80.5 | 5/14 |
| CHEAP, 2021-08-04 to 2021-12-31 ($8.05) | 22 | $66-83 | +38.1 | +79.1 | +78.5 | +99.4 | 22/22 |

**What happened**
- **Overall the calls were near a coin toss (109 of 209),** and each block was almost all right or almost all wrong. The median date returned
  +7.9% in two years, 26.5 points behind SPY; 75 of 209 cleared the 15%/yr hurdle and 83 beat SPY.
- **CHEAP failed on peak earnings.** On all 51 dates anchored on 2018's $11.71 the two-year call was wrong: 7-10x a record year was not cheap. The
  pandemic did most of the damage, and nothing in a filing of 2019 could show it.
- **RICH failed after the fall.** On 26 of the 27 dates from 2020-05-29 to 2021-04-23 the call was wrong. The signals and BASE carried the collapse of 2020's volumes and sales, while the price had already fallen.
- **CHEAP worked where the price was low:** 39 of 41 dates in 2020 and 2021, at $47 to $83. The 2021 block rested on a BASE of +95 to +152%/yr, so it was right for a poor reason.
- **AVOID was right on all 42 dates, BUY on 37 of 90.** All 42 AVOID dates cost $87 or more.

**Hypotheses for the live model** (to test on other tickers, not to apply here)
1. For a cyclical, a low multiple on the best year of the decade is a warning: check where current EPS stands in its own ten-year range
   before trusting CHEAP.
2. Year-on-year sales growth misleads for about four quarters after a shock, first down and then up. A two-year comparison would cancel most of it.
3. When the latest year is excluded as a loss, the class rests on an old anchor and on the growth input alone: give it less weight, whichever way it points.
4. The stock's own P/E percentile separated the dates more than the class did: a median +32.2% in two years on the 150 dates in the lower half of its
   range, -29.9% on the 52 between the 51st and 85th percentile. The same direction as in 2014-2017, but CHEAP's 51 failures are in the lower half too.

**Limits.** Four years of one stock are about two independent two-year spans, and one event, the pandemic, drives most of these results. The split by EPS
anchor was made after looking at the outcomes. The seven blocks are closer to three observations than to 209.

# PSX 2022-2026: findings (HINDSIGHT)

Computed on 2026-12-23, after the 2022-2026 models, the README part and the firewall result were committed. Labels and hypotheses, **never
inputs**, as above. Tables by `python3 retro/generators/psx/findings_tables.py --from 2022-01-01 --to 2026-12-31`. A two-year outcome exists to
2024-12-20 (155 dates), a one-year outcome to 2025-12-19 (207); medians use the dates that have one.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 144 | +18.7 | -0.6 | +38.2 | -4.9 | +73.0 | +17.2 | +29.8 | -36.1 | 80/139 |
| FAIR | 15 | +10.9 | +1.1 | +21.2 | -23.7 | +40.1 | -37.9 | +27.5 | -36.1 | 3/15 |
| RICH | 100 | +68.8 | +45.9 | +22.6 | -31.0 | +38.4 | -38.2 | +93.8 | -22.7 | 1/1 |
| 2022 H1 | 25 | +20.6 | +26.4 | +74.8 | +59.3 | +52.4 | +10.5 | +33.4 | -32.7 | 25/25 |
| 2022 H2 | 27 | +28.5 | +11.1 | +55.9 | +9.0 | +55.3 | -9.0 | +48.2 | -27.6 | 19/27 |
| 2023 H1 | 26 | +52.6 | +27.7 | +27.8 | -17.2 | +83.2 | +9.2 | +31.2 | -39.5 | 10/26 |
| 2023 H2 | 26 | +17.8 | -16.1 | +21.8 | -32.5 | +122.7 | +45.6 | +5.7 | -46.2 | 2/26 |
| 2024 H1 | 26 | -14.1 | -30.1 | +15.3 | -20.4 | n/a | n/a | -9.8 | -45.9 | 3/26 |
| 2024 H2 | 26 | +3.6 | -14.1 | +100.7 | +65.0 | n/a | n/a | +30.8 | -33.1 | 25/25 |
| 2025 H1 | 26 | +43.9 | +23.4 | n/a | n/a | n/a | n/a | +81.8 | -24.0 | 0/0 |
| 2025 H2 | 26 | +87.0 | +72.9 | n/a | n/a | n/a | n/a | +94.9 | -22.7 | 0/0 |
| 2026 H1 | 26 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -22.7 | 0/0 |
| 2026 H2 | 25 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -22.7 | 0/0 |
| all | 259 | +25.1 | +9.7 | +36.1 | -8.6 | +65.1 | +9.7 | +33.7 | -30.5 | 84/155 |

2-year scenario landing by class: CHEAP BASE 105, CHEAP BEAR 18, CHEAP BULL 16, CHEAP None 5, FAIR BASE 14, FAIR BEAR 1, RICH BASE 1, RICH None 99

The classes, split by the EPS anchor in force (medians):

| Dates | dates | price range | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | call hit 2y |
|---|---|---|---|---|---|---|---|---|
| CHEAP, 2022-01-07 to 2023-01-13 ($8.05, then $5.70) | 43 | $76-103 | +26.8 | +25.2 | +68.3 | +31.8 | +57.3 | 41/43 |
| FAIR, 2022-06-03 to 2023-01-27 ($5.70) | 12 | $103-111 | +21.5 | +2.5 | +26.4 | -26.8 | +40.1 | 2/12 |
| CHEAP, 2023-02-01 to 2024-01-26 ($18.79) | 52 | $91-140 | +31.9 | +8.1 | +24.6 | -25.4 | +103.6 | 12/52 |
| CHEAP, 2024-02-01 to 2025-01-24 ($15.81) | 49 | $110-159 | -4.7 | -18.6 | +51.8 | +11.8 | n/a | 27/44 |
| RICH, 2025-01-31 to 2026-01-30 ($6.15) | 53 | $97-144 | +69.0 | +48.6 | n/a | n/a | n/a | none yet |
| RICH, 2026-02-05 to 2026-12-18 ($6.44) | 46 | $154-293 | n/a | n/a | n/a | n/a | n/a | none yet |

Not in the split: three FAIR dates of March and April 2024 (1 of 3 right) and one RICH date, 2022-11-11 (right).

**What happened**
- **84 of the 155 calls with a two-year outcome were right.** The median date returned +36.1% in two years, 8.6 points behind SPY; 83 of 155 cleared
  the 15%/yr hurdle and 63 beat SPY.
- **RICH on low earnings has been wrong so far.** All 47 dates from 2025-01-31 that have a one-year outcome rose, by at least 22.8% and +69.0% at the median, 48.6
  points ahead of SPY. None has a two-year outcome yet, and the check is made at two years.
- **CHEAP on the best earnings mostly missed the hurdle.** On $18.79 (2023) 12 of 52 calls were right: the stock rose, but +24.6% in two years is less than
  the hurdle and 25.4 points behind SPY.
- **CHEAP in 2022 worked (41 of 43),** at $76 to $103, on a BASE of +53 to +103%/yr. As in 2021, the growth input behind it was a price rebound.
- **The tiers did not rank the dates.** AVOID has the best one-year median (+69.0%), ACCUMULATE and WATCHLIST the worst (-4.2%, -27.8%).

**Hypotheses for the live model** (to test on other tickers, not to apply here)
1. For a cyclical, the multiple reads the cycle backwards at both ends. High on trough EPS came before the largest rises here (2025), and low on peak EPS
   came before returns under the hurdle (2023, and 2019 in the range before). A multiple of average earnings over the cycle may serve better.
2. The rollover rule keeps last year's EPS until the next Q4 release. When quarters move as fast as in 2026 ($9.41 and $14.08 against $6.44 for a year), the
   last four reported quarters would be a fresher anchor, and all of them are public.
3. The stock's own P/E percentile did not separate these dates the way it did in 2014-2021: the 51st to 85th percentile did best (+62.5% in two years
   on 54 dates), the lowest fifth worst (+26.4% on 44). That earlier hypothesis fails here.

**Limits.** Three independent two-year spans at most, and the 2025-2026 dates are open: their verdict can still change. The split by EPS anchor was made after looking
at the outcomes.

# PSX across 2012-2026 (HINDSIGHT)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py PSX` from the archived models and outcomes; nothing was rebuilt. Labels and
hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 648 scored dates overlap heavily:
they span about seven separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 231 | 119 (52%) | 49% | +34.5% | -12.6 | 41% |
| FAIR | 50 | 16 (32%) | 39% | +29.1% | +6.6 | 54% |
| RICH | 367 | 203 (55%) | 51% | +21.4% | -4.3 | 41% |
| All | 648 | 338 (52%) |  | +24.9% | -4.9 | 42% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2012 | 38.30-53.47 | 0/0/22 | +73.3% | +33.6 | 21 | 1 of 22 |
| 2013 | 50.58-77.13 | 0/1/52 | +38.0% | +3.6 | 32 | 19 of 53 |
| 2014 | 65.68-87.51 | 0/0/52 | +9.4% | -4.8 | 1 | 34 of 52 |
| 2015 | 60.83-92.76 | 0/0/53 | +9.8% | -12.2 | 1 | 48 of 53 |
| 2016 | 74.85-89.41 | 0/0/52 | +41.2% | +1.5 | 32 | 19 of 52 |
| 2017 | 76.35-101.15 | 0/0/52 | +24.4% | +1.3 | 7 | 24 of 52 |
| 2018 | 82.38-122.59 | 0/0/52 | -32.7% | -51.5 | 0 | 52 of 52 |
| 2019 | 80.80-119.70 | 47/1/4 | -15.8% | -64.7 | 0 | 4 of 52 |
| 2020 | 46.66-108.49 | 23/19/11 | +50.1% | +14.4 | 41 | 26 of 53 |
| 2021 | 65.95-91.48 | 22/14/16 | +48.1% | +45.5 | 34 | 27 of 52 |
| 2022 | 75.99-111.30 | 42/9/1 | +65.4% | +29.9 | 44 | 44 of 52 |
| 2023 | 90.86-134.06 | 49/3/0 | +24.6% | -25.4 | 12 | 12 of 52 |
| 2024 | 110.37-170.75 | 48/3/0 | +38.2% | -1.3 | 27 | 28 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 198 | +33.2% | -15.9 | 39% |
| tier ACCUMULATE | 75 | +41.2% | +16.0 | 60% |
| tier WATCHLIST | 67 | +16.3% | -4.6 | 40% |
| tier AVOID | 308 | +19.9% | -4.8 | 39% |
| price below the EPP floor | 91 | +28.8% | -18.6 | 26% |
| price above the EPP floor | 557 | +24.3% | -3.0 | 44% |
| CHEAP on the highest EPS of the history | 103 | +7.1% | -40.0 | 1% |
| CHEAP on a lower EPS | 128 | +68.2% | +41.7 | 73% |
| label holds in every robustness variant | 486 | +21.9% | -7.0 | 37% |
| label changes in some variant | 162 | +35.2% | +11.3 | 56% |

- **The labels barely beat their base rates.** CHEAP was right on 52% of its dates against 49% for calling every date CHEAP, RICH on 55% against 51%;
  FAIR (32% against 39%) did worse.
- **The EPS behind CHEAP decided the result.** On the highest EPS of the history CHEAP was right on 12 of 103 dates and 1 beat SPY. On a lower EPS it
  was right on 107 of 128. This is the clearest split in PSX's history.
- **The two failures are the same event twice:** 47 of those 103 dates are in 2019, on 2018's record $11.71, and 48 in 2023, on 2022's record $18.79.
- **The entry price ranked the returns best (Spearman -0.43), then the P/E percentile and Ratio B (-0.25 each) and the EPP gap (-0.22).** The adjusted
  gap (+0.06) says nothing, and the proxy composite (-0.12) has the wrong sign and is wrong inside eight of thirteen years. Read the year counts with
  care: the end prices of one year's dates overlap, so a lower entry price raises the return by arithmetic. The figure across all dates is the harder
  test.
- **The EPP floor pointed the wrong way:** 26% of the 91 dates below it beat SPY and 44% of the 557 above it. The floor is a multiple of the EPS in
  use, so record earnings lift it: 2023 had 48 dates below the floor and 1 beat SPY.
- **The tiers do not rank:** ACCUMULATE did best (60% beat SPY), the others are level at 39-40%.
- **The kind** is CYCLICAL throughout.
- **Not scored yet:** 47 RICH dates from 2025-01-31 returned a median of +69.0% in one year and all 47 beat SPY.
- **Hypotheses, to test elsewhere and never to fold into PSX's method:** (1) for a refiner, CHEAP on a record year is a warning and CHEAP after EPS
  has fallen is a signal; (2) RICH on low earnings is the mirror image of the first point.
