# ABBV 2013: findings (HINDSIGHT)

**Everything below is hindsight.** It reads the `outcome.json` files, written by `retro_tool.py outcome` after the models, the
validation and the firewall were committed (retro/README.md, "ABBV"). These are hypotheses for the live model, never inputs: no rule of
the ABBV archive changes because of them (method r2, "The one rule", point 3), and nothing here enters another ticker's models.

Tables: `python3 retro/generators/abbv/findings_tables.py` (outcomes are total returns with dividends; "vs SPY" is the excess over SPY's
total return; "to avg m12-m24" the return to the average price of months 12 to 24; "call hit 2y" whether the class's expectation held:
RICH should miss the 15%/yr hurdle and lag the benchmark).

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| RICH | 43 | +28.9 | +9.0 | +50.7 | +16.6 | +51.6 | +15.7 | +36.7 | -20.4 | 4/43 |
| 2013 H1 | 16 | +28.9 | +6.5 | +53.9 | +18.5 | +54.0 | +15.8 | +38.8 | -20.4 | 0/16 |
| 2013 H2 | 27 | +30.6 | +11.9 | +33.8 | +15.0 | +47.0 | +14.1 | +35.7 | -26.3 | 4/27 |
| all | 43 | +28.9 | +9.0 | +50.7 | +16.6 | +51.6 | +15.7 | +36.7 | -20.4 | 4/43 |

2-year scenario landing by class: RICH BULL 3, RICH XBULL 40

What the labels say (hypotheses only):
- **RICH missed on 39 of 43 dates.** Every 2013 date was RICH, and the stock beat SPY over two years from 39 of them (median +16.6
  points, +50.7% total), landing in the XBULL scenario 40 times. The four hits are 2013-10-25 and 2013-12-06 to 2013-12-20, whose two-year
  ends fall in late 2015.
- **The class rested on a window that was the stock's own first year.** From 51 to 252 trading days, every day priced on the year's EPS,
  the percentile of a rising new listing sits near the top of its own range almost by construction (the 48th-100th on every date). The
  hypothesis this suggests for the live model, to test on other listings and spin-offs rather than here: a P/E percentile over less than
  a year of trading says little about value, so a class built on it needs a floor on the window's length or a peer reference.
- **The EPS anchor mattered less than the window.** The adjusted guides, BASE at reported growth and the signals at either extreme moved no
  class (`sens_abbv.py`); the outcomes do not distinguish between those readings.
- **Profile drift:** the outcome files record the 2026 profile (DURABLE, risk 2) beside the 2013 one (DURABLE, risk 2): no drift.


# ABBV 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight.** It reads the `outcome.json` files of the 209 dates of 2014-01-03 to 2017-12-29, written by
`retro_tool.py outcome` after this range's models, validation, README section and firewall result were committed (retro/README.md,
"ABBV 2014-2017"). These are hypotheses for the live model, never inputs: no rule of the ABBV archive changes because of them, and
nothing here enters another ticker's models. The 2013 findings above were first opened after this range's models were committed.

Tables: `python3 retro/generators/abbv/findings_tables.py --from 2014-01-01 --to 2017-12-31` (same columns as above).

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 82 | +18.1 | +2.1 | +59.6 | +25.1 | +53.1 | +12.8 | +44.0 | -27.1 | 80/82 |
| FAIR | 43 | +4.4 | +2.6 | +10.5 | -8.0 | +58.7 | +16.4 | +7.4 | -32.2 | 26/43 |
| RICH | 84 | +12.1 | +2.4 | +14.7 | +3.8 | +42.0 | +7.6 | +5.8 | -32.2 | 37/84 |
| 2014 H1 | 26 | +26.6 | +14.0 | +19.8 | +7.7 | +37.1 | +4.3 | +19.1 | -32.2 | 1/26 |
| 2014 H2 | 26 | +6.4 | +1.0 | +15.1 | +3.2 | +52.4 | +18.6 | +2.4 | -32.2 | 10/26 |
| 2015 H1 | 26 | -3.0 | -2.0 | +9.5 | -9.1 | +70.1 | +35.2 | -2.3 | -32.2 | 25/26 |
| 2015 H2 | 27 | +7.0 | -3.7 | +60.9 | +29.9 | +61.5 | +16.4 | +16.4 | -20.2 | 26/27 |
| 2016 H1 | 25 | +16.1 | -5.5 | +82.5 | +38.9 | +56.2 | +9.1 | +47.3 | -25.3 | 25/25 |
| 2016 H2 | 27 | +44.8 | +26.5 | +55.3 | +21.4 | +33.9 | -9.5 | +56.1 | -27.8 | 17/27 |
| 2017 H1 | 26 | +59.9 | +41.2 | +33.1 | +8.9 | +53.1 | +16.4 | +39.2 | -37.4 | 22/26 |
| 2017 H2 | 26 | +8.6 | -4.8 | -1.1 | -24.5 | +20.5 | -23.6 | -11.9 | -48.9 | 17/26 |
| all | 209 | +16.5 | +2.2 | +24.2 | +8.0 | +50.7 | +12.1 | +18.7 | -32.2 | 143/209 |

2-year scenario landing by class: CHEAP BASE 70, CHEAP BULL 10, CHEAP XBULL 2, FAIR BASE 34, FAIR BEAR 2, FAIR BULL 5, FAIR XBULL 2, RICH BASE 22, RICH BULL 32, RICH XBULL 30

What the labels say (hypotheses only):
- **CHEAP held on 80 of 82 dates** (median +59.6% over two years, +25.1 points over SPY), almost all of them 2015-2017 dates priced on
  the FY2015-FY2017 GAAP guides with BASE carrying the operational growth of the Pharmacyclics and HUMIRA years; the two misses are of 2015.
- **RICH held on 37 of 84 dates.** In 2014 (every date RICH, 11 hits of 52) the stock still beat SPY over two years from most dates: the
  RICH call there rested on the 2014 GAAP guides and the no-field range (FY13's $2.56) against a window of the stock's first two years, as
  in 2013. In 2017 RICH held on 17 of its 19 dates (most of them September to December, whose two-year ends fall in late 2019).
- **FAIR was the weakest group** (26 hits of 43; -8.0 points against SPY over two years at the median), its 2015 dates held (23 of 23) and its
  2016-2017 dates did not (3 of 20).
- **The FY2014 exclusion** (the batch's largest call, 49 classes) and **the adjusted guides** (56 classes) both move 2015-2017 dates toward
  CHEAP; with CHEAP already right on 80 of 82, the outcomes do not separate those readings from the ones used. Untested here, by design.
- **Profile drift:** the outcome files record the 2026 profile (DURABLE, risk 2) beside the 2014-2017 one (DURABLE, risk 2): no drift.

# ABBV 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight.** It reads the `outcome.json` files of the 209 dates of 2018-01-05 to 2021-12-31, written by
`retro_tool.py outcome` after this range's models, validation, README section and firewall result were committed (retro/README.md,
"ABBV 2018-2021"). These are hypotheses for the live model, never inputs: no rule of the ABBV archive changes because of them, and
nothing here enters another ticker's models. The 2014-2017 findings above were first opened after this range's models were committed.

Tables: `python3 retro/generators/abbv/findings_tables.py --from 2018-01-01 --to 2021-12-31` (same columns as above).

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 171 | +25.5 | +2.7 | +48.5 | +27.0 | +74.0 | +36.5 | +30.6 | -32.1 | 132/171 |
| FAIR | 30 | +25.8 | -1.1 | +49.3 | +20.9 | +76.9 | +40.1 | +28.4 | -34.0 | 6/30 |
| RICH | 8 | +19.1 | +2.7 | +50.4 | -0.0 | +93.5 | +64.1 | +25.1 | -34.0 | 3/8 |
| 2018 H1 | 26 | -17.2 | -25.1 | -6.9 | -18.4 | +23.4 | -33.9 | -21.9 | -40.7 | 3/26 |
| 2018 H2 | 26 | -16.5 | -24.4 | +10.1 | -16.1 | +37.8 | -27.4 | -6.2 | -34.2 | 3/26 |
| 2019 H1 | 26 | +12.9 | +8.8 | +47.8 | +2.9 | +108.7 | +52.0 | +19.8 | -34.0 | 25/26 |
| 2019 H2 | 26 | +27.6 | +9.3 | +61.0 | +11.1 | +113.8 | +82.0 | +43.8 | -34.0 | 23/26 |
| 2020 H1 | 26 | +31.4 | -8.9 | +78.0 | +34.8 | +95.3 | +51.8 | +39.8 | -20.8 | 21/26 |
| 2020 H2 | 27 | +27.9 | -6.7 | +64.0 | +49.4 | +74.0 | +39.1 | +44.0 | -23.3 | 18/27 |
| 2021 H1 | 25 | +39.6 | +37.1 | +49.0 | +43.0 | +66.7 | +38.2 | +38.5 | -23.3 | 25/25 |
| 2021 H2 | 27 | +33.2 | +45.1 | +31.2 | +32.4 | +77.6 | +49.4 | +28.1 | -24.3 | 23/27 |
| all | 209 | +25.2 | +2.4 | +48.5 | +23.5 | +75.6 | +38.7 | +29.3 | -34.0 | 141/209 |

2-year scenario landing by class: CHEAP BASE 95, CHEAP BEAR 73, CHEAP BULL 3, FAIR BASE 8, FAIR BEAR 8, FAIR BULL 14, RICH BASE 3, RICH BULL 5

What the labels say (hypotheses only):
- **CHEAP held on 132 of 171 dates**, and every miss but 3 is a 2018 date: CHEAP held on 3 of its 41 dates of 2018 (two-year median
  -16 to -18 points against SPY for the year's dates) and on 129 of its 130 dates of 2019-2021. The 2018 CHEAP calls rested on the 2018
  GAAP guides ($6.44-6.87, with the Tax Act's one-time benefit) and BASE at +13.4% (the "approaching $32 billion" revenue guide); the
  Stemcentrx impairment, the international HUMIRA biosimilars and the lower 2019 GAAP guides followed, and the stock fell to $65 by
  August 2019. Nothing in the 2018 filings' numbers marked those dates apart from the CHEAP dates of 2019-2021 that held.
- **FAIR was right on 6 of 30 dates** (all six the FY19E $5.09 dates of late 2019); the FAIR dates of early 2018, of the first combined
  2020 guide and of December 2021 were followed by returns well above the hurdle. **RICH held on 3 of 8** (January 2018; the five RICH
  dates of late 2019 and January 2020, on FY19E $5.09, did not).
- **The lowered GAAP guides** (FY19E after the Rova-T impairment, FY20E with the Allergan charges) produced every FAIR and RICH date after
  March 2018, and those dates did as well as the CHEAP ones over two and three years: the GAAP guide's one-offs moved the class, not the
  outcome. The adjusted guides as fields (35 classes, FAIR to CHEAP) would have moved most of those FAIR dates to CHEAP; giving the four
  large-exclusion ranges no field (32 classes, mostly to RICH) would have called RICH on 2020-2021 dates that beat SPY over two years.
  Untested as rules here, by design: the archive keeps GAAP as decided in 2013.
- **The comparable-operational quarters** (BASE on the reported growth with Allergan, +26% to +59%) carry the 65 dates of 2020-07-31 to
  2021-10-22: every one returned at least +25% over two years (median +45.7 points over SPY), and the CHEAP and FAIR calls held on 56 of
  them. BASE at 0% there (40 classes, mostly to RICH or FAIR) would have turned those hits into misses. Hypothesis only.
- **Profile drift:** the outcome files record the 2026 profile (DURABLE, risk 2) beside the 2018-2021 one (DURABLE, risk 2): no drift.


# ABBV 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight.** It reads the `outcome.json` files of the 258 dates of 2022-01-07 to 2026-12-11 (2026-12-18 has no
close after it yet), written by `retro_tool.py outcome` after this range's models, validation, README section and firewall result were
committed (retro/README.md, "ABBV 2022-2026"). These are hypotheses for the live model, never inputs: no rule of the ABBV archive
changes because of them, and nothing here enters another ticker's models. The earlier findings above were first opened after this
range's models were committed. Two-year outcomes exist only to the dates of late 2024, one-year ones to late 2025.

Tables: `python3 retro/generators/abbv/findings_tables.py --from 2022-01-01 --to 2026-12-31` (same columns as above).

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 13 | +9.0 | +1.7 | +31.3 | +5.7 | +49.9 | +2.1 | +8.7 | -20.4 | 11/13 |
| FAIR | 39 | +1.5 | -7.1 | +21.2 | -15.1 | +46.1 | -13.1 | +9.7 | -20.4 | 16/39 |
| RICH | 206 | +21.4 | +0.6 | +42.5 | +0.5 | +77.7 | +0.6 | +27.7 | -20.4 | 10/102 |
| 2022 H1 | 25 | +4.3 | +10.2 | +21.2 | +0.1 | +41.2 | +2.2 | +3.0 | -24.3 | 14/25 |
| 2022 H2 | 27 | +1.4 | -14.8 | +35.1 | -18.8 | +58.4 | -15.1 | +14.5 | -20.4 | 15/27 |
| 2023 H1 | 26 | +18.4 | -9.7 | +38.5 | -5.9 | +59.6 | -16.6 | +19.9 | -19.6 | 5/26 |
| 2023 H2 | 26 | +32.0 | +0.1 | +55.6 | +3.5 | +93.7 | +20.7 | +30.5 | -21.5 | 0/26 |
| 2024 H1 | 26 | +15.7 | +2.7 | +36.0 | -2.5 | n/a | n/a | +25.6 | -21.5 | 3/26 |
| 2024 H2 | 26 | +16.9 | +1.6 | +50.2 | +14.0 | n/a | n/a | +19.4 | -21.5 | 0/24 |
| 2025 H1 | 26 | +20.6 | -6.2 | n/a | n/a | n/a | n/a | +38.6 | -19.2 | 0/0 |
| 2025 H2 | 26 | +28.7 | +11.0 | n/a | n/a | n/a | n/a | +30.5 | -17.9 | 0/0 |
| 2026 H1 | 26 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -8.3 | 0/0 |
| 2026 H2 | 24 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -6.6 | 0/0 |
| all | 258 | +17.2 | -0.4 | +39.3 | -1.6 | +58.5 | -5.4 | +24.4 | -20.4 | 37/154 |

2-year scenario landing by class: CHEAP BASE 13, FAIR BASE 39, RICH BASE 6, RICH BULL 62, RICH None 104, RICH XBULL 34

What the labels say (hypotheses only):
- **RICH missed on 92 of the 102 dates with a two-year outcome** (2022: 1 of 4 missed; 2023: 44 of 48; 2024: 47 of 50). From those dates
  the stock returned a median +42.5% over two years with dividends, above the 15%/yr hurdle, and kept pace with SPY (+0.5 points); no
  RICH date of the range had a negative two-year return. The RICH calls of 2023-2026 rest on GAAP years that carry the Allergan
  amortization ($3.50-3.76 a share a year), the contingent consideration charges ($1.55-3.56) and the impairments (FY22's $6.63, then
  FY23's $2.72 and FY25's $2.36 standing as no GAAP guide was filed), so the prices sat at 25-125x and the 75th-100th percentile of the
  window. The adjusted guides as fields (237 classes, mostly RICH to CHEAP) is the reading these outcomes favour; the archive keeps GAAP as
  decided in 2013, and whether a company guiding only adjusted EPS, its GAAP EPS a third of it through recurring acquisition accounting,
  should be priced on its GAAP history is a question for the live model, untested here by design.
- **CHEAP held on 11 of 13 dates** (2022, on the Q4 2021 GAAP range's FY22E $9.36 standing at 14-15x): a median +31.3% over two years,
  +5.7 points over SPY. **FAIR was right on 16 of 39** (the 2022 dates returned a median +18.5% over two years but lagged SPY by 15
  points). Using FY21's EPS instead of the standing range (49 classes, to RICH) would have called RICH on the 13 CHEAP dates, which beat SPY
  over two years.
- **FY2024's exclusion** (the emraclidine impairment and deal costs) moved no class; the outcomes do not distinguish the readings.
- **2025-2026:** RICH on every date; one-year outcomes for 2025 give a median +4.8 points over SPY: too early to call.
- **Profile drift:** the outcome files record the 2026 profile (DURABLE, risk 2) beside the 2022-2026 one (DURABLE, risk 2): no drift.
