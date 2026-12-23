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

# CMG retrospective, 2010-2013: findings (HINDSIGHT)

Labels only, computed after every model of the range was built, validated, committed and firewall-tested. No rule, parameter or encoding changes because of them.

## The numbers

209 weekly dates, 2010-01-08 to 2013-12-31 (`python3 retro/generators/cmg/findings_tables.py --from 2010-01-01 --to 2013-12-31`), medians per group, columns as above.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 29 | +125.2 | +105.0 | +245.7 | +222.4 | +177.1 | +133.6 | +166.6 | -18.6 | 29/29 |
| FAIR | 18 | +37.9 | +15.9 | +127.2 | +84.4 | +145.8 | +90.6 | +80.7 | -30.9 | 0/18 |
| RICH | 162 | +41.8 | +34.4 | +45.8 | +7.8 | +83.5 | +27.1 | +31.5 | -43.4 | 38/162 |
| 2010 H1 | 25 | +119.8 | +106.4 | +248.3 | +229.4 | +179.2 | +137.1 | +174.7 | -18.6 | 22/25 |
| 2010 H2 | 27 | +76.4 | +72.7 | +76.5 | +44.6 | +150.2 | +93.1 | +106.1 | -36.3 | 11/27 |
| 2011 H1 | 25 | +52.1 | +48.1 | +26.2 | +4.0 | +111.3 | +60.5 | +22.2 | -46.4 | 5/25 |
| 2011 H2 | 27 | -7.0 | -28.0 | +41.5 | -6.8 | +103.0 | +31.2 | +8.3 | -46.4 | 7/27 |
| 2012 H1 | 26 | -15.1 | -32.2 | +41.4 | -1.9 | +63.0 | +2.7 | +12.2 | -46.4 | 8/26 |
| 2012 H2 | 26 | +47.0 | +27.1 | +128.5 | +84.4 | +123.5 | +77.8 | +92.8 | -23.9 | 0/26 |
| 2013 H1 | 26 | +66.5 | +44.0 | +101.6 | +63.8 | +39.1 | +0.4 | +93.8 | -22.1 | 4/26 |
| 2013 H2 | 27 | +47.8 | +32.5 | +61.9 | +31.8 | -3.5 | -38.9 | +54.4 | -22.1 | 10/27 |
| all | 209 | +51.1 | +38.4 | +62.3 | +31.7 | +102.8 | +37.1 | +60.2 | -34.2 | 67/209 |

2-year scenario landing by class: CHEAP BASE 4, CHEAP BULL 25, FAIR BULL 18, RICH BASE 126, RICH BULL 36

By latest print (2-year; the hurdle is 15%/yr, 32.25% over two years):

| print | class | dates | median total % | range % | median vs SPY | cleared the hurdle | beat SPY | call hit |
|---|---|---|---|---|---|---|---|---|
| Q3 2009 | CHEAP | 5 | +279.7 | +261.6 to +291.0 | +253.0 | 5 | 5 | 5 |
| Q4 2009 | CHEAP | 10 | +261.6 | +245.7 to +272.5 | +234.9 | 10 | 10 | 10 |
| Q1 2010 | CHEAP | 10 | +188.3 | +175.4 to +216.0 | +160.3 | 10 | 10 | 10 |
| Q1 2010 | FAIR | 3 | +171.3 | +166.5 to +180.5 | +146.5 | 3 | 3 | 0 |
| Q2 2010 | RICH | 13 | +92.5 | +62.3 to +110.3 | +62.5 | 13 | 13 | 0 |
| Q3 2010 | RICH | 16 | +20.0 | +5.9 to +42.0 | -1.4 | 3 | 8 | 8 |
| Q4 2010 | RICH | 10 | +24.4 | +17.2 to +29.7 | +3.5 | 0 | 8 | 2 |
| Q1 2011 | RICH | 13 | +31.1 | +15.2 to +39.5 | +0.4 | 5 | 7 | 6 |
| Q2 2011 | RICH | 13 | +33.6 | +24.6 to +47.1 | -11.3 | 9 | 0 | 4 |
| Q3 2011 | RICH | 15 | +57.5 | +33.4 to +77.0 | +8.8 | 15 | 14 | 0 |
| Q4 2011 | RICH | 11 | +43.3 | +21.5 to +49.1 | +4.4 | 9 | 8 | 2 |
| Q1 2012 | RICH | 13 | +37.8 | +19.8 to +57.4 | -16.0 | 7 | 3 | 6 |
| Q2 2012 | FAIR | 13 | +126.7 | +86.9 to +140.1 | +83.7 | 13 | 13 | 0 |
| Q3 2012 | FAIR | 2 | +154.4 | +144.8 to +164.1 | +114.3 | 2 | 2 | 0 |
| Q3 2012 | RICH | 14 | +138.9 | +122.7 to +154.9 | +94.2 | 14 | 14 | 0 |
| Q4 2012 | CHEAP | 4 | +114.2 | +107.2 to +115.8 | +71.0 | 4 | 4 | 4 |
| Q4 2012 | RICH | 6 | +104.1 | +98.9 to +109.9 | +65.7 | 6 | 6 | 0 |
| Q1 2013 | RICH | 13 | +70.1 | +57.8 to +86.7 | +36.8 | 13 | 13 | 0 |
| Q2 2013 | RICH | 13 | +76.1 | +61.9 to +86.2 | +52.5 | 13 | 13 | 0 |
| Q3 2013 | RICH | 12 | +9.2 | -8.8 to +41.8 | -9.2 | 1 | 2 | 10 |

By the P/E's percentile in its own window, the distance to the EPP floor, the tier and the proxy composite:

| group | dates | median 2y total % | median vs SPY | cleared the hurdle | beat SPY |
|---|---|---|---|---|---|
| percentile up to 49 | 23 | +164.1 | +127.7 | 23 | 23 |
| percentile 50-69 | 51 | +129.5 | +84.6 | 51 | 51 |
| percentile 70-89 | 43 | +76.1 | +44.6 | 35 | 42 |
| percentile 90-96 | 63 | +33.1 | -3.7 | 33 | 27 |
| percentile 97-100 | 29 | +25.9 | -1.1 | 13 | 13 |
| up to 60% above the EPP floor | 37 | +143.2 | +95.8 | 37 | 37 |
| 60-100% above | 63 | +105.3 | +65.7 | 63 | 63 |
| 100-140% above | 47 | +34.1 | +3.4 | 24 | 32 |
| more than 140% above | 62 | +32.1 | -4.6 | 31 | 24 |
| tier BUY | 193 | +70.1 | +36.8 | 153 | 154 |
| tier ACCUMULATE | 16 | +17.1 | -11.6 | 2 | 2 |
| proxy composite 1.15 | 77 | +81.2 | +55.5 | 66 | 67 |
| proxy composite 1.35 | 52 | +38.6 | +3.2 | 38 | 29 |
| proxy composite 1.55 | 39 | +25.4 | -3.0 | 10 | 19 |
| proxy composite 1.70 or more | 41 | +188.2 | +156.4 | 41 | 41 |

## What the series suggests (hypotheses)

- **CHEAP held on all 29 dates; RICH as a call to stay away held on 38 of 162.** 108 RICH dates cleared the hurdle and 109 beat SPY. Only 3 lost money over two years, all from late 2013.
- **The P/E's own percentile ranked the returns better than the class did.** The median falls at every step up. Below the 70th percentile all 74 dates cleared the hurdle and beat SPY; from the 90th on
  half cleared it (46 of 92) and fewer than half beat SPY (40). The distance to the EPP floor says the same, with the break near 100%.
- **RICH failed where the P/E was ordinary.** From July to October 2010, and from November 2012 to July 2013, the class was RICH at the 47th to 84th percentile because the signals scored at BEAR on bands from
  1997-2006. Those dates returned a median +70% to +139% per print. Test on other tickers whether rule-T bands from a company's youth should decide a class once it has matured.
- **The weak calls to buy were in the tier's edge.** BUY covers 193 dates and separates nothing, but the 16 ACCUMULATE dates (Ratio B of 0.75 or more, spring 2012 and late 2013) were the weakest group: +17.1%,
  2 of 16 over the hurdle.
- **Signals did not rank returns cleanly.** 1.70 or more was best, but the lowest composite (1.15) returned more than 1.35 and 1.55.
- **Last year's EPS lagged a fast grower.** All 209 dates landed in the BASE (130) or BULL (79) scenario, none in BEAR, although BEAR held EPS flat and 162 dates were RICH.
- **The preliminary Q4 2012 results.** The two dates that show them only as words are RICH and returned +135.2% and +127.0%. As a field they would have been CHEAP. The rule was not chosen on this, and one case is no reason to change it.

## Not concluded

One stock that kept rising, with two-year windows that overlap almost entirely: 209 dates are perhaps two or three independent observations. SPY itself rose strongly from 2010 to 2015. A stock chosen for study today is a survivor.
