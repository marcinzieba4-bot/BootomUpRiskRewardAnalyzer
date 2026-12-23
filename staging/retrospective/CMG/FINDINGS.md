# CMG retrospective, 2008-2009: findings (HINDSIGHT)

Everything below is computed from `outcome.json` (market data after each date). These are hypotheses for the live model, never inputs: no rule, parameter or encoding of the CMG
series, or of any other ticker, changes because of them (retro/README.md, "The one rule", point 3). The outcomes were computed after every model was built, validated, committed
and firewall-tested.

## The numbers

105 weekly dates, 2008-01-04 to 2009-12-31 (`python3 retro/generators/cmg/findings_tables.py --from 2008-01-01 --to 2009-12-31`). Medians per group. Chipotle paid no dividend; SPY's
return includes its own. "To avg m12-m24" is the return to the average price of months 12-24. "Call hit 2y" is the share whose 2-year outcome met the class's expectation (CHEAP: clear the 15%/yr
hurdle or beat SPY).

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 91 | +69.0 | +48.9 | +255.8 | +221.3 | +336.6 | +321.9 | +165.8 | -26.1 | 91/91 |
| FAIR | 8 | +61.3 | +47.0 | +237.5 | +206.2 | +316.8 | +268.7 | +155.4 | -17.8 | 0/8 |
| RICH | 6 | -55.4 | -21.2 | -19.0 | -5.9 | +84.8 | +84.4 | -34.7 | -70.5 | 5/6 |
| 2008 H1 | 26 | -38.3 | -1.9 | +9.4 | +18.8 | +152.4 | +149.3 | -15.3 | -67.5 | 24/26 |
| 2008 H2 | 26 | +54.8 | +49.2 | +219.8 | +214.0 | +458.8 | +444.6 | +119.5 | -31.7 | 26/26 |
| 2009 H1 | 26 | +82.2 | +48.8 | +276.1 | +221.1 | +495.1 | +422.4 | +173.7 | -17.8 | 23/26 |
| 2009 H2 | 27 | +90.5 | +81.1 | +261.2 | +239.5 | +225.5 | +186.1 | +194.2 | -18.6 | 23/27 |
| all | 105 | +66.5 | +45.3 | +246.6 | +214.5 | +296.4 | +301.2 | +159.5 | -26.1 | 96/105 |

2-year scenario landing by class: CHEAP BASE 51, CHEAP BULL 40, FAIR BASE 1, FAIR BULL 7, RICH BASE 6

By latest print (2-year):

| print | class | dates | median total % | range % | cleared the 15%/yr hurdle | beat SPY | call hit |
|---|---|---|---|---|---|---|---|
| Q3 2007 | RICH | 6 | -19.0 | -30.8 to -7.7 | 0 | 1 | 5 |
| Q4 2007 | CHEAP | 10 | +4.8 | -1.9 to +15.4 | 0 | 10 | 10 |
| Q1 2008 | CHEAP | 12 | +61.8 | +35.7 to +93.4 | 12 | 12 | 12 |
| Q2 2008 | CHEAP | 13 | +133.7 | +87.4 to +311.0 | 13 | 13 | 13 |
| Q3 2008 | CHEAP | 16 | +350.6 | +231.6 to +491.0 | 16 | 16 | 16 |
| Q4 2008 | CHEAP | 9 | +347.4 | +274.8 to +418.4 | 9 | 9 | 9 |
| Q1 2009 | CHEAP | 10 | +267.1 | +232.2 to +308.7 | 10 | 10 | 10 |
| Q2 2009 | CHEAP | 10 | +250.4 | +215.1 to +268.3 | 10 | 10 | 10 |
| Q3 2009 | CHEAP | 11 | +283.1 | +255.8 to +318.9 | 11 | 11 | 11 |
| Q1 2008 to Q2 2009 | FAIR | 8 | +237.5 | +39.0 to +281.7 | 8 | 8 | 0 |

## What the series suggests (hypotheses)

- **CHEAP held on all 91 dates, but the label did little of the work.** 100 of all 105 dates beat SPY over two years and 89 cleared the hurdle, so almost any call to buy held.
  FAIR did as well as CHEAP (+237.5% against +255.8%), so the line between the two carried no information here.
- **The only useful split was RICH in January and early February 2008.** Six dates at 85-101x the last full year's EPS lost a median 19.0% over two years, with a median drawdown of 70.5%. One week later the full-year
  EPS moved the class to CHEAP at almost the same price. Those ten CHEAP dates returned +4.8% and missed the hurdle; they count as hits because SPY fell. Test on other tickers whether a class change
  that comes from the yearly EPS step alone, with the price unchanged, should be trusted.
- **Entry price ranked the returns.** The 13 dates at or below the EPP floor returned a median +359.4%, the 36 dates up to 40% above it +156.4%, the 56 further above it +242.8%. The order is not clean:
  most of the last group comes from 2009, after the margins turned.
- **Weak signals did not mark weak returns.** The proxy composite was lowest (1.15) on the Q4 2008 print, whose nine CHEAP dates returned a median +347.4%. The signals compare with a young chain's best
  years, so they read a slowdown and missed the margin recovery until Q2 2009.
- **Even the extreme BULL rate was not needed for the call, and BASE was far too low.** At the end of 2009 BASE put FY2011 EPS at $2.73, growth of 7.5% a year. The price two years later, $337.74, was above the BULL
  price of $324. The rule for BASE takes revenue growth less a listing's one-time share sale and has no term for margins. Test on other recent listings.

## Not concluded

One stock over two years mostly tests "buy lower" (retro/README.md, "Scoring a single stock"). The weekly dates overlap heavily, so 105 dates are far fewer independent observations. They share one crash,
one recovery and one stock that more than tripled at the median: a stock chosen for study today is a survivor.
