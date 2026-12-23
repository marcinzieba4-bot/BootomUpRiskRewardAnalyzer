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
