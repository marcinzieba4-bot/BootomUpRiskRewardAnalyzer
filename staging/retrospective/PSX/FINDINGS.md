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
