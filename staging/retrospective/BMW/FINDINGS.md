# BMW retrospective, 2016-03-18 to 2017-12-29: findings (HINDSIGHT)

Everything below is computed from `outcome.json` (market data after each date). These are hypotheses for the live model, never
inputs: no rule, parameter or encoding of the BMW series (or any other ticker's) changes because of them (retro/README.md, "The one
rule", point 3). The outcomes were computed after every model was built, validated, committed and firewall-tested. The 428 dates of
2008-01-04 to 2016-03-11 have no model (data reachability), so nothing here speaks to them.

## The numbers

94 weekly dates. Medians per group; returns are total returns in euros (dividends included), "vs SPY" the excess over SPY's dollar
total return (the shared method's benchmark: the column mixes BMW with EUR/USD), "to avg m12-m24" the return to the average price of
months 12-24, "call hit 2y" the share whose 2-year outcome met the class's expectation
(`retro/generators/bmw/findings_tables.py`).

| group | dates | 1y total % | 1y vs SPY (USD) | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 66 | +9.2 | -7.2 | +4.8 | -28.0 | -6.2 | -47.2 | +4.9 | -24.5 | 2/66 |
| FAIR | 3 | +7.8 | -11.1 | -2.2 | -25.4 | -15.9 | -50.8 | -3.9 | -28.3 | 0/3 |
| RICH | 25 | +1.6 | -13.3 | -6.7 | -28.4 | -6.2 | -54.3 | -7.5 | -28.3 | 25/25 |
| 2016 H1 | 15 | +16.8 | -0.3 | +27.9 | -7.6 | +5.7 | -40.8 | +14.5 | -16.6 | 2/15 |
| 2016 H2 | 27 | +11.9 | -6.0 | +13.9 | -22.7 | +0.3 | -45.9 | +11.3 | -19.4 | 5/27 |
| 2017 H1 | 26 | +7.3 | -10.0 | -7.6 | -30.4 | -22.4 | -54.8 | -7.7 | -29.5 | 12/26 |
| 2017 H2 | 26 | -6.6 | -13.4 | -12.1 | -34.8 | -13.5 | -54.1 | -18.2 | -39.0 | 8/26 |
| all | 94 | +7.5 | -9.1 | -3.8 | -28.2 | -6.7 | -50.0 | -5.4 | -28.3 | 27/94 |

2-year scenario landing by class: CHEAP BASE 23, CHEAP BEAR 43, FAIR BEAR 3, RICH BEAR 25

A euro benchmark, for the owner's question only (not the method): against the DAX (a total-return index, Yahoo ^GDAXI) the median
2-year excess is -4.8 points for CHEAP, -4.4 for RICH, -6.8 for FAIR, -4.4 for all 94 dates; against SPY it is -28.2. Most of the
"vs SPY" gap is the market and the currency, not BMW.

## What the series suggests (hypotheses)

- **CHEAP did not pay here.** The 66 CHEAP dates returned a median +4.8% over two years and hit their expectation on 2 of 66; 43
  landed on BEAR. The class rested on a P/E band of 2011-2017 only (median 8.5-9x) and on BEAR at the 0% cap, because no reachable
  report holds BMW's 2008-2010 EPS. A carmaker whose own band holds no down-cycle year may look cheap at an ordinary multiple: test a
  band that includes a recession year (or a sector band) on other carmakers, never on BMW's archive.
- **RICH was right on every date** (25 of 25 below the hurdle, -6.7% median over two years), mostly 2017 dates after the Q4 2016 and
  Q3 2017 prints showed falling Automotive margins and flat revenues; the BASE growth from flat quarterly revenue did the work.
- **BEAR was the landing scenario on 71 of 94 dates.** With BEAR capped at 0% EPS growth and the P/E at its 10th percentile, the
  bear case was not bearish enough for 2018-2019 (BMW's EPS fell after 2017). The missing crisis years in the history are the
  likeliest reason; a hypothesis for the reachable-data limit, not a rule.
- **Timing again**: 2016 H1 dates returned +27.9% over two years, 2017 H2 -12.1%, with the same class mix.

## Not concluded

94 dates of one stock over 21 months mostly test "buy lower" (retro/README.md, "Scoring a single stock"); none of the above is a
rule. Whether BMW should be scored against a euro benchmark stays the owner's question (retro/README.md, "BMW").


# BMW retrospective, 2018-01-05 to 2021-12-30: findings (HINDSIGHT)

Written after the 209 models were built, validated and firewalled (retro/README.md, "BMW 2018-2021"); the outcomes below are labels,
never inputs, and nothing here changes a rule, a parameter or a model. Returns are in euros on Xetra; "vs SPY" mixes the stock with
EUR/USD (the benchmark question recorded for the owner). Tables: `python3 retro/generators/bmw/findings_tables.py --from 2018-01-01
--to 2021-12-31`.

## The numbers

| group | dates | 1y total % | 1y vs SPY (USD) | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 97 | -6.1 | -20.9 | +11.1 | -31.3 | +28.3 | -37.0 | -15.7 | -51.6 | 30/97 |
| FAIR | 50 | -2.6 | +7.4 | +37.0 | +28.4 | +23.2 | -8.3 | +11.2 | -30.4 | 5/50 |
| RICH | 62 | +29.5 | -0.8 | +33.4 | +16.7 | +62.3 | +29.1 | +14.4 | -30.4 | 12/62 |
| 2018 H1 | 26 | -14.8 | -22.2 | -29.5 | -42.2 | +5.2 | -52.5 | -25.6 | -56.2 | 10/26 |
| 2018 H2 | 26 | -11.8 | -21.5 | -14.1 | -38.3 | +19.3 | -49.8 | -21.7 | -51.9 | 0/26 |
| 2019 H1 | 26 | -13.6 | -24.5 | +21.6 | -24.4 | +34.4 | -33.8 | -13.0 | -51.6 | 9/26 |
| 2019 H2 | 26 | -0.4 | -16.8 | +33.7 | -20.3 | +29.4 | -4.0 | +15.4 | -50.4 | 13/26 |
| 2020 H1 | 26 | +65.3 | +26.0 | +53.9 | +8.2 | +116.3 | +67.3 | +52.0 | -29.0 | 15/26 |
| 2020 H2 | 27 | +37.0 | +4.6 | +33.2 | +16.7 | +77.3 | +44.2 | +29.9 | -30.4 | 0/27 |
| 2021 H1 | 25 | -3.2 | -2.0 | +37.1 | +30.9 | +46.5 | +16.9 | +1.0 | -30.4 | 0/25 |
| 2021 H2 | 27 | -0.2 | +10.3 | +35.0 | +30.7 | +14.0 | -15.6 | +12.4 | -30.4 | 0/27 |
| all | 209 | -1.9 | -11.9 | +29.9 | -4.8 | +31.0 | -6.1 | +9.2 | -39.0 | 47/209 |

2-year scenario landing by class: CHEAP BASE 9, CHEAP BEAR 55, CHEAP BULL 33, FAIR BASE 25, FAIR BEAR 14, FAIR BULL 11, RICH BASE 4, RICH BEAR 10, RICH BULL 38, RICH XBULL 10

## What the series suggests (hypotheses)

- **The classes ran backwards again.** CHEAP (97 dates, mostly 2018-2019 at 5-7x the last full year's EPS) returned a median +11% over
  two years and trailed SPY by 31 points, with a median drawdown of -52%; RICH (62) returned +33% and beat SPY by 17. The 2018-2019
  CHEAP dates bought earnings that were about to fall (EPS €13.07 to €7.47 to €5.73): a low multiple of a peak year, which the history,
  holding no crisis year before 2018, could not flag until the decline was itself in the history.
- **The 2020 RICH dates are an artefact of the frozen step formula.** 32 of the 2020 dates read RICH because the 0-3% margin guide
  (midpoint 1.5% against 4.91%) set BASE near -250%/yr; bought at the COVID-19 trough they returned a median +35% over two years (the 14
  CHEAP dates of 2020 +49%). A rule for a guided margin near zero (a growth cap, or the step as new/old - 1) would change these, but is a
  method question for the owner, not something to fit to these outcomes.
- **The guided margin was the information.** Each cut of the margin range (8-10% to 'at least 7', 6-8% to 4.5-6.5%, 2-4% to 0-3%) and
  each raise in 2021 preceded the earnings it described; the revenue-growth BASE and the frozen signals carried little of it.
- **One cycle, one stock.** 209 overlapping weekly dates are about four independent two-year observations; none of this is evidence for
  a rule.

## Not concluded

Whether BMW should be scored against a euro benchmark; whether the step formula needs a floor; whether the missing 2008-2010 EPS (no
reachable report) would have kept the 2018-2019 dates off CHEAP. Each is the owner's question, and each would need a new method version
and a full re-run, with the reason recorded.

# BMW retrospective, 2022-01-07 to 2026-11-27: findings (HINDSIGHT)

Everything below is computed from `outcome.json` (market data after each date, to 2026-12-03). These are hypotheses for the live model,
never inputs: no rule, parameter or encoding of the BMW series (or any other ticker's) changes because of them. The outcomes were
computed after every model was built, validated, committed and firewall-tested, in a session that did not open the 2016-2021 outcomes
or findings until then. Horizons are short at the end of the range: 1-year outcomes exist to late 2025, 2-year to late 2024, 3-year to
late 2023.

## The numbers

256 weekly dates. Medians per group; total returns in euros (dividends included), "vs SPY" the excess over SPY's dollar total return
(the shared benchmark, which mixes BMW with EUR/USD), "to avg m12-m24" the return to the average price of months 12-24, "call hit 2y"
the share of dates with a 2-year outcome whose result met the class's expectation (`findings_tables.py --from 2022-01-01 --to 2026-11-30`).

| group | dates | 1y total % | 1y vs SPY (USD) | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 163 | +11.9 | -11.9 | -1.1 | -48.5 | +14.9 | -61.8 | -8.9 | -42.1 | 21/140 |
| FAIR | 20 | +8.7 | +14.6 | +18.0 | +5.3 | +5.5 | -33.4 | +5.0 | -28.0 | 6/11 |
| RICH | 73 | -2.5 | -28.2 | -3.8 | -27.1 | n/a | n/a | -24.0 | -46.4 | 1/1 |
| 2022 H1 | 25 | +35.6 | +34.9 | +39.0 | +12.2 | +18.9 | -26.9 | +28.6 | -22.4 | 21/25 |
| 2022 H2 | 27 | +40.8 | +25.1 | +21.0 | -32.1 | +33.8 | -41.9 | +25.1 | -39.9 | 6/27 |
| 2023 H1 | 26 | +12.9 | -12.2 | -10.4 | -53.6 | -0.9 | -74.0 | -16.2 | -42.5 | 0/26 |
| 2023 H2 | 26 | -15.1 | -45.5 | +1.8 | -52.6 | -25.4 | -103.3 | -19.1 | -44.6 | 0/26 |
| 2024 H1 | 26 | -16.0 | -32.8 | -11.8 | -49.8 | n/a | n/a | -18.2 | -44.6 | 0/26 |
| 2024 H2 | 26 | +15.8 | -2.4 | -14.5 | -54.5 | n/a | n/a | -2.0 | -43.5 | 1/22 |
| 2025 H1 | 26 | +9.8 | -12.5 | n/a | n/a | n/a | n/a | -18.9 | -46.4 | 0/0 |
| 2025 H2 | 26 | -26.2 | -44.0 | n/a | n/a | n/a | n/a | -33.6 | -46.4 | 0/0 |
| 2026 H1 | 26 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -38.0 | 0/0 |
| 2026 H2 | 22 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -15.6 | 0/0 |
| all | 256 | +7.5 | -13.7 | -0.3 | -46.5 | +10.4 | -57.5 | -12.5 | -42.5 | 28/152 |

2-year scenario landing by class: CHEAP BASE 23, CHEAP BEAR 117, CHEAP None 23, FAIR BASE 8, FAIR BEAR 3, FAIR None 9, RICH BEAR 1,
RICH None 72.

## What the series suggests (hypotheses)

- **CHEAP on a low trailing multiple was a value trap after 2022.** The 2022 CHEAP dates (on FY21's €18.77, then the 2022 prints) paid
  off in euros (2022 H1 +39% over two years); from 2023 the CHEAP calls, at 3.8-6.4x the standing EPS against a 7-9x window median,
  returned -10% to +2% over two years and lagged SPY by about 50pp, landing in BEAR 117 of 140 times. The EPS they priced (FY21-FY23's
  €17.67-€18.77) halved by FY2024. A cyclical carmaker's multiple low at peak earnings is the classic trap; the series labels BMW
  DURABLE from its own words, and its window holds no 2008-2009 year (the series' structural limit) to warn of the cycle.
- **The guided margin step, not the multiple, drove the RICH calls of 2025-2026**, and those fell further (RICH -2.5% over one year, -24%
  to the average of months 12-24), so the frozen step pointed the right way where it fired, even at its arithmetic extremes.
- **The euro-against-SPY benchmark** colours every "vs SPY" column (EUR/USD moved over the range); the owner's question stands.

## Not concluded

- Whether FY2022's exclusion helped: keeping it moves 23 classes, all from 2024-11-08, too few with outcomes to say.
- Anything about 2025-2026 beyond one year: most horizons are not yet complete.
