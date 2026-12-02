# ADBE retrospective, 2008-2009: findings (HINDSIGHT)

Everything below is computed from `outcome.json` (market data after each date). These are hypotheses for the live model, never
inputs: no rule, parameter or encoding of the ADBE series (or any other ticker's) changes because of them (retro/README.md, "The one
rule", point 3). The outcomes were computed after every model was built, validated, committed and firewall-tested.

## The numbers

105 weekly dates, 2008-01-04 to 2009-12-31. Medians per group; returns are total returns (no dividends were paid), "vs SPY" the excess
over SPY's total return, "to avg m12-m24" the return to the average price of months 12-24, "call hit 2y" the share whose 2-year outcome
met the class's expectation (CHEAP: clear the 15%/yr hurdle or beat the benchmark; RICH: fall short of it).

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 102 | -14.4 | -2.8 | -3.7 | -19.1 | -1.0 | -33.5 | -5.8 | -40.1 | 40/102 |
| RICH | 3 | -17.0 | -31.7 | -23.8 | -40.1 | +1.0 | -32.7 | -18.4 | -39.8 | 3/3 |
| 2008 H1 | 26 | -36.6 | -2.4 | -5.3 | +7.4 | -7.6 | -9.4 | -14.5 | -65.2 | 17/26 |
| 2008 H2 | 27 | -4.0 | +1.0 | -17.3 | -21.2 | -21.0 | -35.8 | -2.3 | -52.6 | 6/27 |
| 2009 H1 | 25 | +47.9 | +5.6 | +39.7 | -17.6 | +37.0 | -30.8 | +28.0 | -32.4 | 17/25 |
| 2009 H2 | 27 | -15.9 | -29.3 | -22.9 | -40.6 | -0.8 | -42.9 | -7.9 | -40.1 | 3/27 |
| all | 105 | -15.0 | -3.4 | -4.8 | -20.2 | -0.5 | -33.5 | -6.3 | -40.1 | 43/105 |

2-year scenario landing by class: CHEAP BASE 50, CHEAP BEAR 52, RICH BASE 3

## What the series suggests (hypotheses)

- **CHEAP did not pay in this window.** The 102 CHEAP and BUY dates returned a median -3.7% over two years (-19.1 points against SPY)
  and hit their 2-year expectation on 40 of 102. The class rested on Adobe's own 1998-2007 multiples (median 31-34x current-year GAAP
  EPS) against 10-33x prices; the stock stayed near its 2008-2009 range for years after (3-year median -1.0%, -33.5 points against SPY).
  A window that holds a stock's own boom years may set the "normal" multiple too high for a maturing franchise: test the five-year
  window and the sector multiple on other tickers' matured franchises, never on ADBE's archive.
- **Timing within the cycle decided the outcome, not the class.** CHEAP dates of the first half of 2009 (the trough, BASE on -18% to
  -25% revenue targets) returned a median +39.7% over two years; those of the second half of 2008 -17.3%, those of the second half of
  2009 -22.9%. The class was the same; the entry price relative to the cycle was not.
- **The three RICH dates (FY2010 on FY09's $0.73) were right on the class** (3 of 3 below the hurdle, -40.1 points against SPY over two
  years), but they rest on a single depressed year with a large fourth-quarter tax provision; a hypothesis only: a year whose
  quarter carries a tax provision above its pre-tax income may deserve the one-off test even when the release lists it only as a
  reconciling line. Changing that would be a new method version, tested elsewhere first.
- **BEAR was the right scenario half the time** (52 of 102 CHEAP dates landed on BEAR at two years): the -30.3%/yr worst year of
  1998-2007 was close to what 2009 delivered (FY09 $0.73 against FY08 $1.59, -54%).

## Not concluded

Two years of one stock mostly test "buy lower" (retro/README.md, "Scoring a single stock"); none of the above is a rule.
