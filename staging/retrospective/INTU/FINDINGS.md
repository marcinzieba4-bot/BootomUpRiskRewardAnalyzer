# INTU retrospective, 2008-2009: findings (HINDSIGHT)

Everything below is computed from `outcome.json` (market data after each date). These are hypotheses for the live model, never inputs: no rule,
parameter or encoding of the INTU series (or any other ticker's) changes because of them (retro/README.md, "The one rule", point 3). The outcomes
were computed after every model was built, validated, committed and firewall-tested.

## The numbers

105 weekly dates, 2008-01-04 to 2009-12-31. Medians per group (`retro/generators/intu/findings_tables.py`); returns are total returns (no dividend in
the entry years), "vs SPY" the excess over SPY's total return, "to avg m12-m24" the return to the average price of months 12-24, "call hit 2y" the share
whose 2-year outcome met the class's expectation.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 105 | +27.6 | +17.3 | +71.0 | +44.9 | +102.0 | +67.0 | +64.1 | -28.8 | 105/105 |
| 2008 H1 | 26 | -11.5 | +25.1 | +23.1 | +35.1 | +86.5 | +84.3 | +6.3 | -36.8 | 26/26 |
| 2008 H2 | 27 | +8.2 | +6.7 | +61.4 | +54.6 | +91.2 | +66.0 | +24.7 | -27.5 | 27/27 |
| 2009 H1 | 25 | +31.3 | -4.3 | +99.5 | +41.7 | +133.3 | +57.6 | +70.6 | -17.1 | 25/25 |
| 2009 H2 | 27 | +56.3 | +46.5 | +71.6 | +55.7 | +106.4 | +65.8 | +69.1 | -28.8 | 27/27 |
| all | 105 | +27.6 | +17.3 | +71.0 | +44.9 | +102.0 | +67.0 | +64.1 | -28.8 | 105/105 |

2-year scenario landing by class: CHEAP BASE 47, CHEAP BEAR 9, CHEAP BULL 49

| grouping (35 dates each, or as shown) | adj gap | 2y total % | 2y vs SPY | dates ahead of SPY at 2y |
|---|---|---|---|---|
| largest adj gap | 0.83 to 1.65 | +101.9 | +54.2 | 35/35 |
| middle | 0.55 to 0.83 | +42.8 | +41.3 | 35/35 |
| smallest | 0.10 to 0.55 | +64.1 | +42.1 | 35/35 |
| price at or below the EPP floor (39 dates) | | +100.4 | +55.9 | 39/39 |
| price above it (66 dates) | | +41.8 | +40.8 | 66/66 |

## What the series suggests (hypotheses)

- **CHEAP was right on every date, which is weaker evidence than it looks.** All 105 dates beat SPY over two years (median +71.0%, +44.9 points). But the
  class never changed, so the series cannot show that the model tells good dates from bad ones, and 105 overlapping two-year windows of one stock are close to
  two independent observations.
- **Price against the EPP floor ranked the two-year return best** (rank correlation -0.62; -0.50 against SPY). The 39 dates at or below the floor returned a median
  +100.4%, the 66 above it +41.8%. The adj gap ranked it less well (+0.52; +0.23 against SPY), and its middle third did worse than its lowest.
- **A lower price alone did as well** (rank correlation -0.65), so on this stock the floor may be saying little more than "buy lower". Against SPY the
  floor did better than the price (-0.50 against -0.27). Worth testing on other tickers with one class throughout.
- **Being right still meant sitting through losses.** The first half of 2008 lost a median 11.5% in a year with a 36.8% drawdown, while beating SPY by 25.1 points.
  The CHEAP label said nothing about the timing.
- **BASE and BULL covered most landings** (47 and 49 dates; 9 landed on BEAR), with BEAR capped at flat EPS because no year from 2003 had falling EPS.

## Not concluded

Two years of one stock mostly test "buy lower" (retro/README.md, "Scoring a single stock"). None of the above is a rule.
