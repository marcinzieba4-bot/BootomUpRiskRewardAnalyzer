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

# ADBE retrospective, 2010-2013: findings (HINDSIGHT)

Computed from `outcome.json` after all 209 models of 2010-01-08 to 2013-12-31 were built, validated, committed and firewall-tested
(retro/README.md, "ADBE 2010-2013"). Hypotheses for the live model, never inputs: no rule, parameter or encoding changes because of them.

## The numbers

Medians by class and half-year (`retro/generators/adbe/findings_tables.py --from 2010-01-01 --to 2013-12-31`):

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 127 | +20.1 | +4.9 | +85.9 | +44.4 | +131.6 | +72.7 | +52.8 | -17.2 | 92/127 |
| FAIR | 22 | +57.5 | +34.3 | +88.1 | +48.2 | +124.2 | +87.9 | +74.6 | -17.2 | 0/22 |
| RICH | 60 | +25.1 | +10.1 | +59.5 | +38.0 | +83.7 | +54.7 | +39.7 | -17.2 | 24/60 |
| 2010 H1 | 25 | -0.1 | -19.4 | -3.6 | -27.5 | +23.7 | -23.9 | -12.2 | -37.4 | 24/25 |
| 2010 H2 | 27 | -5.8 | -10.7 | +15.9 | -10.1 | +84.9 | +33.4 | +8.3 | -36.7 | 4/27 |
| 2011 H1 | 25 | -3.9 | -8.9 | +25.4 | -0.9 | +90.3 | +39.9 | +2.4 | -36.7 | 12/25 |
| 2011 H2 | 27 | +27.7 | +5.8 | +95.9 | +47.6 | +160.8 | +89.7 | +62.8 | -15.1 | 27/27 |
| 2012 H1 | 26 | +31.9 | +13.2 | +100.7 | +56.7 | +133.5 | +73.7 | +61.0 | -14.1 | 26/26 |
| 2012 H2 | 27 | +57.9 | +28.0 | +110.7 | +64.8 | +156.2 | +100.9 | +88.9 | -16.1 | 23/27 |
| 2013 H1 | 25 | +54.4 | +33.7 | +83.4 | +46.1 | +117.4 | +79.8 | +67.1 | -17.2 | 0/25 |
| 2013 H2 | 27 | +30.6 | +13.3 | +64.0 | +42.5 | +102.4 | +69.3 | +46.1 | -17.2 | 0/27 |
| all | 209 | +25.5 | +7.8 | +70.0 | +41.9 | +112.3 | +70.3 | +52.1 | -17.2 | 116/209 |

2-year scenario landing by class: CHEAP BASE 94, CHEAP BULL 33, FAIR BASE 2, FAIR BULL 20, RICH BASE 19, RICH BULL 37, RICH XBULL 4

By class and year (2-year total return median, against SPY, call hits): 2010 RICH 24 dates -3.8% (-27.6 points), 24 of 24 hits; 2010
CHEAP 26 +16.7% (-9.4), 4 of 26; 2011 CHEAP 52 +47.5% (+21.5), 39 of 52; 2012 CHEAP 49 +104.1% (+62.1), 49 of 49; 2012 FAIR 4 +99.9%;
2013 FAIR 16 +87.2% (+49.7), 0 of 16; 2013 RICH 36 +66.2% (+42.2), 0 of 36 (32 landed on BULL, 4 on XBULL).

## What the series suggests (hypotheses)

- **The rollover rule was right in 2010 and wrong in 2013.** In 2010 FY09's depressed $0.73 stood with no FY2010 EPS target and called
  RICH on 24 dates, all correct (the stock went nowhere). In 2013 the unfiled-target weeks left FY12's $1.66 and the quarters' falling
  revenue (Creative Cloud moving perpetual revenue to ratable subscriptions) as the inputs, and every RICH and FAIR date of 2013 missed:
  the stock rose 66-87% over two years. GAAP EPS and reported revenue both fell during a business-model transition that the market priced
  on subscriptions and deferred revenue. Hypothesis: a model shift to ratable revenue depresses every input the method reads at once;
  whether a deferred-revenue or recurring-revenue override belongs in a later method version must be tested on other tickers' transitions,
  never fitted on ADBE.
- **The deferred revenue signal saw it but carried little weight.** Deferred revenue grew 16-34% through 2013 while revenue fell; the
  signal sat at BASE under the 1997-2006 thresholds (a 141% XBULL from the Macromedia year). Every signal at XBULL moves 36 classes, all in
  2012-12 to 2013-09, toward the right side.
- **CHEAP paid from 2011.** The 101 CHEAP dates of 2011-2012 returned a median +47.5% and +104.1% over two years, 88 of 101 hits; the CHEAP
  dates of 2010 (on FY10's growth ranges) only +16.7%, under SPY.
- **The unfiled targets cost nothing measurable here,** but they were not read, so the comparison is open (0% BASE in those weeks moves 2
  classes).

## Not concluded

Four years of one stock, through one business-model transition; none of the above is a rule.
