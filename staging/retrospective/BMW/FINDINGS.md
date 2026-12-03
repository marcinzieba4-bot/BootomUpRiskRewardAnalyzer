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
