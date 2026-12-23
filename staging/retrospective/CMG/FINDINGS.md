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

# CMG retrospective, 2014-2017: findings (HINDSIGHT)

Labels only, computed after every model of the range was built, validated, committed and firewall-tested. No rule, parameter or encoding changes because of them.

## The numbers

208 weekly dates, 2014-01-10 to 2017-12-29 (`python3 retro/generators/cmg/findings_tables.py --from 2014-01-01 --to 2017-12-31`), medians per group, columns as above.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 19 | -13.7 | -33.1 | +23.6 | -3.4 | +112.5 | +65.1 | +5.0 | -49.3 | 7/19 |
| FAIR | 70 | -13.1 | -18.4 | -21.9 | -39.2 | +18.2 | -15.2 | -22.6 | -49.3 | 4/70 |
| RICH | 119 | -14.2 | -29.8 | -21.8 | -38.7 | -15.1 | -48.4 | -16.4 | -49.3 | 104/119 |
| 2014 H1 | 25 | +20.1 | +5.7 | -13.6 | -28.2 | -21.3 | -53.1 | +12.8 | -46.7 | 25/25 |
| 2014 H2 | 26 | +6.6 | +0.3 | -38.6 | -50.4 | -52.5 | -85.6 | -26.0 | -48.7 | 16/26 |
| 2015 H1 | 26 | -30.9 | -31.0 | -35.0 | -52.1 | -51.7 | -86.7 | -36.7 | -52.5 | 4/26 |
| 2015 H2 | 27 | -39.5 | -46.5 | -53.2 | -81.0 | -31.5 | -74.6 | -39.2 | -55.1 | 23/27 |
| 2016 H1 | 25 | -3.6 | -20.3 | -26.8 | -63.3 | +47.9 | +5.2 | -21.9 | -49.3 | 20/25 |
| 2016 H2 | 27 | -23.1 | -41.7 | +14.8 | -18.9 | +98.5 | +54.6 | -10.0 | -49.3 | 19/27 |
| 2017 H1 | 26 | -20.6 | -39.2 | +46.5 | +21.8 | +109.1 | +63.5 | +7.5 | -49.3 | 4/26 |
| 2017 H2 | 26 | +48.2 | +40.2 | +161.5 | +139.2 | +313.2 | +273.2 | +103.4 | -26.9 | 4/26 |
| all | 208 | -13.8 | -24.9 | -16.5 | -34.0 | +3.6 | -37.0 | -14.6 | -49.3 | 115/208 |

2-year scenario landing by class: CHEAP BASE 11, CHEAP BEAR 5, CHEAP BULL 3, FAIR BASE 11, FAIR BEAR 36, FAIR BULL 23, RICH BASE 52, RICH BEAR 55, RICH BULL 12

By latest print (2-year; the hurdle is 15%/yr, 32.25% over two years):

| print | class | dates | median total % | range % | median vs SPY | cleared the hurdle | beat SPY | call hit |
|---|---|---|---|---|---|---|---|---|
| Q3 2013 | RICH | 3 | -9.8 | -23.3 to -8.5 | -19.5 | 0 | 0 | 3 |
| Q4 2013 | RICH | 11 | -16.2 | -24.3 to -6.9 | -25.3 | 0 | 0 | 11 |
| Q1 2014 | RICH | 14 | -20.2 | -34.8 to -9.7 | -33.1 | 0 | 0 | 14 |
| Q2 2014 | RICH | 13 | -38.5 | -41.5 to -33.1 | -51.1 | 0 | 0 | 13 |
| Q3 2014 | FAIR | 11 | -40.2 | -44.4 to -32.4 | -50.4 | 0 | 0 | 0 |
| Q3 2014 | RICH | 4 | -42.5 | -44.7 to -41.1 | -59.4 | 0 | 0 | 4 |
| Q4 2014 | FAIR | 11 | -37.4 | -42.3 to -31.3 | -53.8 | 0 | 0 | 0 |
| Q1 2015 | FAIR | 12 | -24.6 | -36.3 to -21.7 | -43.3 | 0 | 0 | 0 |
| Q1 2015 | RICH | 1 | -40.8 | -40.8 to -40.8 | -60.6 | 0 | 0 | 1 |
| Q2 2015 | RICH | 13 | -56.7 | -58.6 to -52.4 | -85.8 | 0 | 0 | 13 |
| Q3 2015 | RICH | 9 | -50.1 | -58.0 to -42.1 | -81.0 | 0 | 0 | 9 |
| Q3 2015 | FAIR | 1 | -40.4 | -40.4 to -40.4 | -75.0 | 0 | 0 | 0 |
| Q3 2015 | CHEAP | 5 | -26.8 | -39.8 to -22.9 | -78.4 | 0 | 0 | 0 |
| Q4 2015 | RICH | 11 | -33.8 | -47.1 to -29.5 | -78.4 | 0 | 0 | 11 |
| Q4 2015 | FAIR | 1 | -25.0 | -25.0 to -25.0 | -57.1 | 0 | 0 | 0 |
| Q1 2016 | RICH | 12 | +5.3 | -7.3 to +17.3 | -28.6 | 0 | 0 | 12 |
| Q2 2016 | RICH | 11 | +11.4 | +2.0 to +24.3 | -26.3 | 0 | 0 | 11 |
| Q2 2016 | FAIR | 2 | +18.9 | +15.5 to +22.2 | -15.3 | 0 | 0 | 1 |
| Q2 2016 | CHEAP | 1 | +31.4 | +31.4 to +31.4 | -3.4 | 0 | 0 | 0 |
| Q3 2016 | CHEAP | 7 | +18.9 | +1.2 to +28.6 | -6.5 | 0 | 1 | 1 |
| Q3 2016 | RICH | 5 | +23.4 | +14.8 to +30.4 | +4.8 | 0 | 3 | 2 |
| Q3 2016 | FAIR | 2 | +16.2 | +14.2 to +18.3 | -6.4 | 0 | 0 | 2 |
| Q4 2016 | RICH | 12 | +49.1 | +30.5 to +62.2 | +24.9 | 11 | 12 | 0 |
| Q1 2017 | FAIR | 8 | +45.9 | +38.0 to +64.2 | +21.8 | 8 | 8 | 1 |
| Q1 2017 | CHEAP | 5 | +78.7 | +75.0 to +116.2 | +51.1 | 5 | 5 | 5 |
| Q2 2017 | FAIR | 12 | +159.9 | +122.9 to +167.8 | +139.2 | 12 | 12 | 0 |
| Q2 2017 | CHEAP | 1 | +178.7 | +178.7 to +178.7 | +153.7 | 1 | 1 | 1 |
| Q3 2017 | FAIR | 10 | +170.6 | +160.4 to +189.5 | +147.4 | 10 | 10 | 0 |

By the P/E's percentile in its own window, the distance to the EPP floor, the tier and the proxy composite:

| group | dates | median 2y total % | range % | median vs SPY | cleared the hurdle | beat SPY |
|---|---|---|---|---|---|---|
| percentile up to 24 | 44 | +16.3 | -25.0 to +189.5 | -12.1 | 8 | 11 |
| percentile 25-49 | 42 | -0.9 | -47.2 to +167.8 | -35.8 | 18 | 19 |
| percentile 50-69 | 25 | +41.0 | -55.0 to +78.7 | +19.5 | 13 | 14 |
| percentile 70-89 | 34 | -24.6 | -58.0 to +53.7 | -41.0 | 8 | 8 |
| percentile 90-100 | 63 | -38.5 | -58.6 to -6.9 | -50.4 | 0 | 0 |
| up to 20% above the EPP floor | 73 | +17.3 | -33.8 to +189.5 | -10.1 | 24 | 28 |
| 20-60% above | 37 | +41.7 | -52.4 to +89.7 | +19.5 | 22 | 23 |
| 60-100% above | 46 | -36.5 | -58.6 to +40.4 | -53.0 | 1 | 1 |
| more than 100% above | 52 | -36.3 | -56.9 to -6.9 | -48.7 | 0 | 0 |
| tier BUY | 116 | -21.8 | -58.0 to +31.4 | -39.7 | 0 | 4 |
| tier ACCUMULATE | 64 | -35.8 | -58.6 to +189.5 | -48.4 | 24 | 24 |
| tier WATCHLIST | 16 | +45.9 | -44.7 to +164.6 | +21.8 | 12 | 12 |
| tier AVOID | 12 | +49.1 | +30.5 to +62.2 | +24.9 | 11 | 12 |
| proxy composite 1.15 | 95 | +0.9 | -58.6 to +62.2 | -31.9 | 11 | 16 |
| proxy composite 1.35 | 35 | -11.8 | -34.8 to +189.5 | -25.3 | 10 | 10 |
| proxy composite 1.55 | 13 | -38.5 | -41.5 to -33.1 | -51.1 | 0 | 0 |
| proxy composite 1.7 | 13 | -24.7 | -40.8 to -21.7 | -43.5 | 0 | 0 |
| proxy composite 1.75 | 11 | -37.4 | -42.3 to -31.3 | -53.8 | 0 | 0 |
| proxy composite 1.85 | 13 | +160.8 | +122.9 to +178.7 | +139.3 | 13 | 13 |
| proxy composite 1.9 | 15 | -41.1 | -44.7 to -32.4 | -53.6 | 0 | 0 |
| proxy composite 2.6 | 13 | +54.0 | +38.0 to +116.2 | +31.7 | 13 | 13 |

## What the series suggests (hypotheses)

- **RICH held on 104 of 119 dates, the reverse of 2010-2013.** No date from January 2014 to October 2016 cleared the 15%/yr hurdle over two years or beat SPY. RICH was right mostly because the stock fell from almost every
  start: the FAIR dates of October 2014 to July 2015 lost as much (medians of -24.6% to -40.2% per print).
- **A high P/E percentile was the clearest warning.** All 63 dates at the 90th percentile or above missed the hurdle and trailed SPY, with a median loss of 38.5%. In 2010-2013 half of such dates still cleared it.
  The 52 dates more than 100% above the EPP floor show the same. Test on other tickers whether the 90th percentile works as a stop for new purchases, not only as a score.
- **Strong signals marked the top.** The composite was 1.70 to 1.90 on the 39 dates from October 2014 to July 2015, when comparable sales rose 10-20%. Those dates returned a median between -24.7% and -41.1%.
  34 of the 39 were FAIR: good quarters outweighed a high price just before the incidents.
- **CHEAP on a stale EPS failed.** 5 of the 6 CHEAP dates of December 2015 to October 2016 came while the 8-Ks already described the collapse in sales, and lost a median 26.8%. The class used $14.13, earned before the incidents; the models showed the
  company's words but gave them no weight. Test whether a falling quarter should bar CHEAP when the anchor is last year's EPS.
- **The best entries were read as neutral or worse.** The 48 dates from 2017-02-03 returned a median +103.0%, 47 cleared the hurdle and all beat SPY; the classes were RICH 12, FAIR 30, CHEAP 6. The 12 AVOID dates returned +49.1%. The BEAR case of
  $1, set by one bad year, dominated Ratio B when the recovery had begun.
- **The $10.00 target helped the reading, though it was missed by far.** Without it all 48 dates would have been RICH. It worked as a rough normal earning power, not as a forecast for 2017. One case, and no reason to change the rule.
- **The tier ranked returns upside down.** BUY had a median of -21.8% and none of its 116 dates cleared the hurdle; AVOID had +49.1%. As before, read the class and the gap, not the tier.

## Not concluded

One shock and one recovery drive every figure here, and the two-year windows overlap almost entirely: 208 dates are perhaps two or three independent observations. The incidents of late 2015 could not be known in 2014 or early 2015, so the losses
of those dates say little about the method. A stock chosen for study today is a survivor.

# CMG retrospective, 2018-2021: findings (HINDSIGHT)

Labels only, computed after every model of the range was built, validated, committed and firewall-tested. No rule, parameter or encoding changes because of them.

## The numbers

209 weekly dates, 2018-01-05 to 2021-12-31 (`python3 retro/generators/cmg/findings_tables.py --from 2018-01-01 --to 2021-12-31`), medians per group, columns as above.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| FAIR | 6 | +129.1 | +70.5 | +168.3 | +77.5 | +182.8 | +106.5 | +157.1 | -32.4 | 0/6 |
| RICH | 203 | +48.9 | +27.7 | +95.4 | +48.3 | +96.9 | +57.7 | +77.3 | -39.9 | 29/203 |
| 2018 H1 | 26 | +69.0 | +64.6 | +136.3 | +122.3 | +336.4 | +288.0 | +129.0 | -50.2 | 0/26 |
| 2018 H2 | 26 | +71.5 | +57.1 | +169.2 | +137.8 | +285.6 | +216.9 | +102.8 | -50.2 | 0/26 |
| 2019 H1 | 26 | +37.4 | +30.1 | +116.3 | +70.8 | +125.2 | +64.5 | +86.2 | -50.2 | 0/26 |
| 2019 H2 | 26 | +56.0 | +41.0 | +125.2 | +70.0 | +90.3 | +53.2 | +82.8 | -50.2 | 0/26 |
| 2020 H1 | 26 | +67.6 | +43.7 | +70.1 | +29.5 | +103.7 | +58.6 | +86.8 | -35.6 | 3/26 |
| 2020 H2 | 27 | +45.7 | +7.6 | +19.8 | +5.7 | +60.1 | +26.0 | +21.0 | -38.1 | 8/27 |
| 2021 H1 | 25 | +1.5 | -5.3 | +13.3 | +9.9 | +98.5 | +66.4 | +4.4 | -38.1 | 6/25 |
| 2021 H2 | 27 | -15.8 | -2.9 | +6.1 | +10.0 | +62.3 | +29.3 | -3.5 | -35.4 | 12/27 |
| all | 209 | +49.1 | +31.8 | +96.5 | +50.3 | +99.1 | +59.0 | +78.5 | -38.1 | 29/209 |

2-year scenario landing by class: FAIR BULL 6, RICH BULL 158, RICH XBULL 45

By latest print (2-year; the hurdle is 15%/yr, 32.25% over two years):

| print | class | dates | median total % | range % | median vs SPY | cleared the hurdle | beat SPY | call hit |
|---|---|---|---|---|---|---|---|---|
| Q3 2017 | FAIR | 2 | +176.9 | +175.7 to +178.1 | +155.7 | 2 | 2 | 0 |
| Q3 2017 | RICH | 3 | +162.0 | +155.4 to +163.4 | +141.0 | 3 | 3 | 0 |
| Q4 2017 | RICH | 11 | +133.7 | +78.5 to +224.9 | +121.4 | 11 | 11 | 0 |
| Q1 2018 | RICH | 13 | +131.4 | +106.6 to +157.9 | +118.4 | 13 | 13 | 0 |
| Q2 2018 | RICH | 13 | +158.2 | +138.3 to +211.7 | +142.3 | 13 | 13 | 0 |
| Q3 2018 | RICH | 15 | +176.7 | +149.5 to +259.5 | +137.1 | 15 | 15 | 0 |
| Q4 2018 | RICH | 11 | +119.3 | +100.6 to +158.1 | +73.4 | 11 | 11 | 0 |
| Q1 2019 | RICH | 13 | +105.7 | +86.0 to +117.3 | +51.2 | 13 | 13 | 0 |
| Q2 2019 | RICH | 13 | +129.6 | +114.8 to +137.4 | +73.8 | 13 | 13 | 0 |
| Q3 2019 | RICH | 15 | +106.2 | +62.7 to +146.0 | +55.9 | 15 | 15 | 0 |
| Q4 2019 | RICH | 7 | +95.4 | +65.6 to +100.3 | +36.2 | 7 | 7 | 0 |
| Q4 2019 | FAIR | 4 | +153.0 | +134.1 to +180.5 | +73.8 | 4 | 4 | 0 |
| Q1 2020 | RICH | 13 | +30.5 | +14.4 to +70.8 | -1.6 | 6 | 5 | 6 |
| Q2 2020 | RICH | 13 | +25.2 | +12.6 to +40.2 | +7.3 | 6 | 12 | 1 |
| Q3 2020 | RICH | 15 | +9.0 | -0.0 to +25.3 | -0.8 | 0 | 7 | 8 |
| Q4 2020 | RICH | 11 | +12.4 | +2.4 to +18.8 | +5.7 | 0 | 9 | 2 |
| Q1 2021 | RICH | 13 | +42.2 | +22.6 to +58.4 | +36.3 | 10 | 13 | 0 |
| Q2 2021 | RICH | 13 | +0.2 | -3.2 to +16.7 | -2.7 | 0 | 1 | 12 |
| Q3 2021 | RICH | 11 | +30.3 | +2.2 to +40.3 | +28.0 | 2 | 11 | 0 |

By the P/E's percentile in its own window, the distance to the EPP floor, the tier and the proxy composite:

| group | dates | median 2y total % | range % | median vs SPY | cleared the hurdle | beat SPY |
|---|---|---|---|---|---|---|
| percentile up to 49 | 9 | +162.0 | +134.1 to +180.5 | +133.2 | 9 | 9 |
| percentile 50-84 | 20 | +137.0 | +78.5 to +259.5 | +123.5 | 20 | 20 |
| percentile 85-90 | 180 | +66.0 | -3.2 to +189.9 | +36.3 | 115 | 149 |
| up to 60% above the EPP floor | 11 | +163.4 | +134.1 to +224.9 | +141.0 | 11 | 11 |
| 60-150% above | 69 | +131.2 | +22.6 to +259.5 | +107.2 | 64 | 63 |
| 150-250% above | 81 | +97.4 | -0.0 to +186.2 | +49.3 | 57 | 70 |
| more than 250% above | 48 | +13.8 | -3.2 to +58.4 | +12.5 | 12 | 34 |
| tier WATCHLIST | 9 | +162.0 | +134.1 to +180.5 | +133.2 | 9 | 9 |
| tier AVOID | 200 | +87.2 | -3.2 to +259.5 | +48.0 | 135 | 169 |
| proxy composite 1.15 | 65 | +23.0 | -0.0 to +211.7 | +5.7 | 25 | 46 |
| proxy composite 1.35 | 53 | +119.8 | +78.5 to +224.9 | +99.8 | 53 | 53 |
| proxy composite 1.55 | 15 | +176.7 | +149.5 to +259.5 | +137.1 | 15 | 15 |
| proxy composite 1.7 | 39 | +120.2 | +62.7 to +180.5 | +66.3 | 39 | 39 |
| proxy composite 2.1 | 13 | +42.2 | +22.6 to +58.4 | +36.3 | 10 | 13 |
| proxy composite 2.25 | 11 | +30.3 | +2.2 to +40.3 | +28.0 | 2 | 11 |
| proxy composite 2.95 | 13 | +0.2 | -3.2 to +16.7 | -2.7 | 0 | 1 |

## What the series suggests (hypotheses)

- **The class was wrong for most of the range.** RICH held on 29 of 203 dates. 144 of the 209 dates cleared the 15%/yr hurdle over two years, 178 beat SPY, and all 209 beat it over three years. Every date of 2018 and 2019 cleared the hurdle.
- **A depressed EPS base made the stock look dear.** The P/E of 64-97x from April 2018 to January 2020 was on earnings well below the $15.10 of 2015, and they then rose from $6.81 to $14.05 in two years. RICH read a low denominator as a high
  price. Test on other tickers whether RICH should be held back while EPS is far below its own ten-year peak and comparable sales are rising.
- **One bad year disabled the scenarios.** FY2016's $0.77 gave a BEAR price of about $1 and an XBULL of +243% a year, and its P/Es near 500x capped the percentile at the 90th. Ratio B was infinite on 179 dates, and 200 of 209 were AVOID.
  Leaving that year out would have moved only 6 classes, so the high P/E on the current EPS mattered more than the bad year.
- **The distance to the EPP floor still ranked the dates.** Up to 60% above it the median two-year return was +163.4%, at 60-150% +131.2%, at 150-250% +97.4% and above 250% +13.8%, where 12 of 48 dates cleared the hurdle.
  The level was not a warning, but the largest gaps were the weakest starts. In 2014-2017 dates more than 100% above the floor lost a median 36.3%, so no fixed level works in both ranges.
- **The percentile did not help.** 180 of 209 dates sat at the 85th to 90th, with returns from -3.2% to +189.9%. In 2014-2017 the 90th percentile was the clearest warning; here it was the normal state.
- **Strong signals again marked the weaker starts.** The Q2 2021 print has the highest composite of the range (2.95, comparable sales +31.2% against the closed restaurants of 2020) and the lowest returns (median +0.2%, none cleared). The same
  pattern as October 2014 to July 2015. An easy comparison is not strength: test the signals on a two-year stack.
- **The six FAIR dates were good entries.** Two in January and February 2018, four in March and April 2020: a median of +168.3% over two years. FAIR came only after a fall of a third or more from the year's high.

## Not concluded

One recovery and one pandemic drive every figure here, and the two-year windows overlap almost entirely: 209 dates are perhaps two or three independent observations. The new management of 2018, the growth of digital orders and the
stimulus of 2020-2021 could not be known beforehand. A stock chosen for study today is a survivor.
