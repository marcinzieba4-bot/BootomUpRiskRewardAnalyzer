# COST retrospective, 2008-2009: findings (HINDSIGHT)

Everything below is computed from `outcome.json` (market data after each date). These are hypotheses for the live model, never inputs: no rule,
parameter or encoding of the COST series, or of any other ticker, changes because of them (retro/README.md, "The one rule", point 3). The outcomes
were computed after every model was built, validated, committed and firewall-tested.

## The numbers

105 weekly dates, 2008-01-04 to 2009-12-31 (`python3 retro/generators/cost/findings_tables.py --from 2008-01-01 --to 2009-12-31`). Medians per group. Returns
include dividends; "vs SPY" is the excess over SPY's total return; "to avg m12-m24" is the return to the average price of months 12-24. "Call hit 2y" is
the share whose 2-year outcome met the class's expectation (CHEAP: clear the 15%/yr hurdle or beat SPY).

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 71 | +15.3 | -0.1 | +44.6 | +3.5 | +70.5 | +19.2 | +23.9 | -27.9 | 61/71 |
| FAIR | 13 | -31.0 | -3.5 | -16.2 | -1.7 | +18.0 | +17.3 | -17.6 | -48.1 | 10/13 |
| RICH | 21 | +10.9 | +0.4 | +40.2 | +23.3 | +69.0 | +30.5 | +28.6 | -16.1 | 7/21 |
| 2008 H1 | 26 | -31.6 | +5.5 | -9.4 | +3.1 | +15.4 | +14.6 | -20.9 | -48.5 | 26/26 |
| 2008 H2 | 27 | -8.7 | -7.7 | +6.2 | -5.2 | +35.1 | +17.8 | -6.2 | -38.6 | 17/27 |
| 2009 H1 | 25 | +27.9 | -7.0 | +71.3 | +7.4 | +93.5 | +21.0 | +40.9 | -13.2 | 25/25 |
| 2009 H2 | 27 | +14.9 | +1.8 | +49.3 | +27.1 | +81.8 | +46.4 | +31.9 | -16.1 | 10/27 |
| all | 105 | +11.4 | +0.1 | +38.9 | +3.5 | +66.3 | +19.4 | +23.9 | -27.9 | 78/105 |

2-year scenario landing by class: CHEAP BASE 24, CHEAP BEAR 30, CHEAP BULL 17, FAIR BEAR 10, FAIR BULL 3, RICH BEAR 7, RICH BULL 11, RICH XBULL 3

The same classes, split by price phase (2-year medians):

| dates | class | n | 2y total % | 2y vs SPY | cleared the 15%/yr hurdle | call hit |
|---|---|---|---|---|---|---|
| 2008-01-04 to 2008-10-03 | CHEAP | 23 | -6.0 | +3.4 | 0 | 19 |
| 2008-01-04 to 2008-10-03 | FAIR | 10 | -16.4 | -3.9 | 0 | 10 |
| 2008-01-04 to 2008-10-03 | RICH | 7 | -17.5 | -2.4 | 0 | 7 |
| 2008-10-09 to 2009-09-04 | CHEAP | 48 | +61.2 | +4.8 | 42 | 42 |
| 2009-09-11 to 2009-12-31 | FAIR | 3 | +48.4 | +33.4 | 3 | 0 |
| 2009-09-11 to 2009-12-31 | RICH | 14 | +43.7 | +26.6 | 14 | 0 |

## What the series suggests (hypotheses)

- **CHEAP meant two different things.** The 48 dates from October 2008, at 13.7-20.1x the last full year's EPS, returned a median +61.2% over two years. The 23
  dates before, at 22.8-25.8x with the price 20-36% above the EPP floor, lost a median 6.0%, and none cleared the hurdle. Those
  earlier dates count mostly as hits because SPY fell more. Test on other tickers whether CHEAP far above the floor deserves the same name.
- **The ranking inside 2008 was right, the level was not.** Before October 2008, CHEAP did better than FAIR and FAIR about as well as RICH, but all three lost money.
- **RICH at the trough of earnings was wrong every time.** All 14 RICH dates from September 2009 cleared the hurdle and beat SPY. Twelve of them came after fiscal
  2009's $2.47 replaced $2.89, which raised the P/E and set the BEAR rate at -14.5% together. For a company without a guide, the rollover rule reads a
  one-year earnings dip twice. Test this on other tickers without EPS guides.
- **Weak quarters did not mark weak returns.** The proxy composite was lowest (1.15) on the Q2 FY09 print, and every CHEAP date of 2009 H1 met its call.
- **The July 2008 warning reset the price, not the earnings anchor.** The class moved from RICH (2008-07-18) to CHEAP (2008-07-25) on the fall alone, and that did not
  pay: three of the four CHEAP dates of August 2008 missed.

## Not concluded

One stock over two years mostly tests "buy lower" (retro/README.md, "Scoring a single stock"). The weekly dates overlap heavily, so 105 dates are far fewer
independent observations, and every result here shares one crash and one recovery.
