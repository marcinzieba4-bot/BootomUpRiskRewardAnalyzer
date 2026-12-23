# MO retrospective, 2008-2021: findings (HINDSIGHT)

Everything below is computed from `outcome.json` (market data after each date). These are hypotheses for the live model, never inputs: no
rule, parameter or encoding of the MO series, or any other ticker's, changes because of them (retro/README.md, "The one rule", point 3).
The outcomes were computed after every model was built, validated, committed and run through the firewall.

## 2008-2009: the numbers

105 weekly dates, 2008-01-04 to 2009-12-31, medians per group. Returns are total returns with dividends; both spin-offs count as cash at
their value on the ex-date. "To avg m12-m24" is the return to the average price of months 12-24. "Call hit 2y" is the share of dates whose
2-year outcome met the class's expectation (CHEAP: clear the 15%/yr hurdle or beat SPY; RICH: miss the hurdle and lag SPY).
`python3 retro/generators/mo/findings_tables.py` prints the table.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 22 | +33.7 | -5.1 | +76.2 | +19.3 | +112.0 | +43.0 | +41.9 | -14.8 | 22/22 |
| FAIR | 41 | +30.6 | +12.6 | +64.7 | +29.1 | +112.9 | +61.9 | +40.5 | -13.2 | 5/41 |
| RICH | 42 | -7.4 | +19.7 | +9.6 | +23.2 | +43.7 | +42.3 | -4.5 | -32.3 | 0/42 |
| 2008 H1 | 26 | -12.6 | +21.6 | +4.5 | +17.0 | +26.0 | +23.8 | -13.7 | -36.5 | 0/26 |
| 2008 H2 | 26 | -5.9 | +8.1 | +29.2 | +29.1 | +52.2 | +43.9 | +0.3 | -29.9 | 11/26 |
| 2009 H1 | 26 | +31.1 | -3.7 | +77.5 | +16.7 | +114.2 | +45.0 | +42.0 | -10.1 | 16/26 |
| 2009 H2 | 27 | +35.1 | +25.2 | +63.6 | +44.8 | +111.2 | +68.5 | +41.3 | -13.2 | 0/27 |
| all | 105 | +28.1 | +13.6 | +60.1 | +25.6 | +96.1 | +46.3 | +37.2 | -13.2 | 27/105 |


**The 13 dates before 2008-03-31 need care.** Their share still held Philip Morris International (PMI). Their total returns are sound ($51.06 of PMI value
counted on 2008-03-31), but `outcome.json` and `SERIES.md` also show price-only labels for them (the return to the average price near -76%, the
drawdown, the BEAR landing), which compare a share with PMI to one without it. The table leaves those labels out. The value of PMI's shares
after the ex-date is not followed.

## 2008-2009: what the series suggests (hypotheses)

- **CHEAP worked in absolute terms.** All 22 CHEAP dates cleared the 32.2% two-year hurdle, with a median total return of +76%. They fell in
  October 2008 to April 2009, when Altria traded at 9-11 times earnings.
- **RICH was right about the hurdle and wrong about the market.** RICH dates returned a median +9.6% over two years, and 31 of the 42 missed the
  hurdle, yet all 42 beat SPY, by a median 23 points. The label counts such a call as a miss (0 of 42) because it needs both.
  Hypothesis: for a low-beta, high-yield business, score the hurdle and the benchmark separately.
- **The classes did not rank the excess over SPY.** Medians were +19 points for CHEAP, +29 for FAIR and +23 for RICH. The stock beat SPY over two years from
  99 of the 105 dates. In 2009 CHEAP dates beat SPY by only 3 points and RICH dates by 46: the market's own rebound from March 2009 explains
  the gap more than anything about Altria.
- **The RICH calls from 2009-10-22 rested on one quarter.** Revenue without excise taxes fell 0.5% after a trade-inventory swing around the April
  2009 tax increase, and BASE fell with it. Those 11 dates returned a median +63%. Hypothesis: a single quarter's growth is a weak BASE
  input around an excise tax change; a year-to-date figure (+4.9% for nine months) would have been steadier.
- **The like-for-like history decided the calls.** Mixing the bases would have called 83 dates CHEAP. Most of them would have scored as hits,
  because nearly every date did well. That is luck, not evidence for the mixed history: it would have rated the share cheap for having spun
  off two thirds of its earnings.

Caveats: 105 dates of one stock, overlapping two-year windows and one regime (the 2008-2009 crash and recovery). This records how the rules
read one company through two spin-offs; it says little about their skill at selection.

## 2010-2013: the numbers

209 weekly dates, 2010-01-08 to 2013-12-31, the same measures (`findings_tables.py --from 2010-01-01 --to 2013-12-31`).

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| FAIR | 22 | +32.2 | +18.1 | +64.4 | +40.2 | +95.0 | +48.8 | +36.0 | -13.2 | 0/22 |
| RICH | 187 | +22.1 | +6.9 | +49.5 | +19.0 | +87.7 | +27.9 | +28.8 | -15.7 | 15/187 |
| 2010 H1 | 25 | +31.9 | +16.1 | +64.3 | +40.7 | +93.8 | +49.0 | +35.2 | -13.2 | 0/25 |
| 2010 H2 | 27 | +21.1 | +11.2 | +55.0 | +25.5 | +71.8 | +15.2 | +31.1 | -13.2 | 0/27 |
| 2011 H1 | 25 | +25.7 | +20.9 | +47.1 | +24.8 | +66.8 | +18.0 | +28.9 | -15.7 | 0/25 |
| 2011 H2 | 27 | +30.0 | +8.0 | +45.2 | -2.9 | +87.6 | +17.6 | +27.7 | -15.7 | 0/27 |
| 2012 H1 | 26 | +18.5 | +2.5 | +33.0 | -7.2 | +82.5 | +25.6 | +16.3 | -15.7 | 9/26 |
| 2012 H2 | 26 | +10.4 | -11.2 | +47.7 | +6.6 | +81.2 | +36.1 | +17.1 | -11.8 | 6/26 |
| 2013 H1 | 26 | +14.2 | -6.6 | +58.6 | +20.4 | +94.8 | +59.5 | +30.2 | -11.8 | 0/26 |
| 2013 H2 | 27 | +33.5 | +18.2 | +64.0 | +44.5 | +96.7 | +65.8 | +42.3 | -15.9 | 0/27 |
| all | 209 | +23.6 | +8.0 | +51.8 | +21.1 | +88.7 | +32.8 | +29.7 | -15.7 | 15/209 |

## 2010-2013: what the range suggests (hypotheses)

- **RICH was wrong.** 187 of 209 dates read RICH. 172 of them cleared the 32.2% two-year hurdle, 135 beat SPY and only 15 count as hits. No date lost money
  over two years; the worst returned +23%. The model never read CHEAP.
- **Why it missed.** BASE carries the latest quarter's revenue growth plus the buyback, between -5% and +8% a year, and takes the multiple back to a 12-14x
  median. Altria's reported EPS rose from $1.54 to $2.06 between FY2009 and FY2012 while revenues without excise taxes grew 4% in total. The growth
  came from pricing, cost cuts and margins, which BASE cannot see without a guided margin. Hypothesis: for a business with falling
  volume and rising margins, a revenue-only BASE is too low.
- **The order of the calls held up better than their level.** Dates in the top third by adjusted gap beat SPY by a median 34 points over two years, the
  middle third by 19 and the bottom third by 2. FAIR dates beat it by 40 points, RICH dates by 19. The windows overlap, so this is weak evidence.
- **The hits cluster in 2012.** All 15 fall between 2012-02-03 and 2012-08-17, after the price had risen by half in two years. The 52 dates that lagged SPY over two
  years lie between 2011-08-19 and 2012-09-07.
- **The one-off EPS items made little difference.** Using the adjusted guides moves 9 classes, the lease charge in BASE none.
- **The history decides the calls.** On mixed bases all 209 dates would have read CHEAP and nearly all would have scored as hits. As in 2008-2009, that is a
  rising share, not evidence for the mixed history.

Caveats: one stock, overlapping windows, a rising market and falling interest rates. The labels say how these rules read Altria, not that high-yield
tobacco beats the market.

## 2014-2017: the numbers

208 weekly dates, 2014-01-10 to 2017-12-29, the same measures (`findings_tables.py --from 2014-01-01 --to 2017-12-31`).

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| RICH | 208 | +18.5 | +5.8 | +19.9 | -16.4 | +4.7 | -36.5 | +17.1 | -21.2 | 121/208 |
| 2014 H1 | 25 | +41.2 | +28.1 | +71.5 | +59.1 | +105.4 | +72.6 | +46.1 | -15.9 | 0/25 |
| 2014 H2 | 26 | +25.2 | +22.6 | +46.8 | +35.2 | +57.8 | +22.9 | +36.3 | -15.9 | 0/26 |
| 2015 H1 | 26 | +24.4 | +24.4 | +48.4 | +31.4 | +33.2 | -3.3 | +29.2 | -12.4 | 0/26 |
| 2015 H2 | 27 | +20.8 | +8.4 | +26.7 | -3.2 | +21.6 | -25.8 | +24.3 | -21.2 | 17/27 |
| 2016 H1 | 25 | +21.2 | +0.4 | +7.1 | -30.1 | -4.0 | -50.8 | +10.2 | -23.7 | 25/25 |
| 2016 H2 | 27 | +5.4 | -13.5 | -2.9 | -34.8 | -16.6 | -61.4 | -5.3 | -29.8 | 27/27 |
| 2017 H1 | 26 | -13.2 | -28.4 | -21.1 | -43.8 | -33.2 | -64.7 | -21.4 | -44.2 | 26/26 |
| 2017 H2 | 26 | -4.0 | -20.1 | -20.8 | -43.6 | -24.6 | -66.0 | -21.9 | -45.2 | 26/26 |
| all | 208 | +18.5 | +5.8 | +19.9 | -16.4 | +4.7 | -36.5 | +17.1 | -21.2 | 121/208 |

## 2014-2017: what the range suggests (hypotheses)

- **One call, right in the second half only.** All 208 dates read RICH. 121 count as hits, none of them before 2015-08-28 and all of them from
  2015-12-24 on. A call that never changes cannot time anything: the hits record when the share stopped rising, not a signal from the model.
- **2014 and early 2015 were expensive to miss.** 84 dates, up to 2015-12-18, cleared the 32.2% two-year hurdle, and the 2014 dates returned a median +67%,
  54 points more than SPY. The multiple rose from 14 to above 20 times earnings while EPS grew 6-9.5% a year as guided.
- **2016 and 2017 were the first dates of this series to lose money over two years.** 78 dates did, from 2016-04-29 on; the worst returned -29.9%
  (2017-01-27). They were bought at 19-24 times guided EPS against a median of 15-16.
- **The gap did not rank the dates.** By adjusted gap, the third with the worst gap returned a median +34.5% over two years, the middle third -13.4%, the
  best third +31.6%. That does not repeat the ordering seen in 2010-2013.
- **The least negative calls did best.** The eight WATCHLIST dates (2014-01-31 to 2014-03-21, 14 times earnings) returned +79% to +85%. They are eight weeks of one
  episode, so this is an anecdote.
- **BASE missed the same thing as in 2010-2013.** It stayed between -1% and +7% a year while the company guided 6-9.5% and met it. Hypothesis, carried over: for a
  business with falling volume and rising margins, a revenue-only BASE is too low, and the RICH label then says little until the multiple is
  far above its own history.
- **Leaving FY2016 out changed no class,** nor did any choice between reported and adjusted EPS.

Caveats: one stock, one class on every date and overlapping two-year windows, so the hit rate measures a single turn in the share. The 2017 dates' two- and
three-year windows run into 2019 and 2020.

## 2018-2021: the numbers

209 weekly dates, 2018-01-05 to 2021-12-31, the same measures (`findings_tables.py --from 2018-01-01 --to 2021-12-31`).

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 171 | +5.5 | -10.9 | +11.5 | -5.8 | +24.1 | -12.3 | -3.9 | -28.6 | 81/171 |
| FAIR | 23 | -18.0 | -19.4 | -20.1 | -41.3 | -2.8 | -62.1 | -26.1 | -45.6 | 0/23 |
| RICH | 15 | -24.8 | -28.0 | -20.4 | -41.6 | -6.4 | -65.7 | -29.4 | -52.4 | 15/15 |
| 2018 H1 | 26 | -8.1 | -14.8 | -20.6 | -34.8 | -2.2 | -61.2 | -22.9 | -52.4 | 5/26 |
| 2018 H2 | 26 | -16.0 | -22.9 | -18.3 | -45.4 | -3.0 | -65.8 | -26.6 | -52.4 | 10/26 |
| 2019 H1 | 26 | -16.9 | -21.9 | +2.8 | -43.0 | +19.4 | -41.2 | -18.2 | -45.2 | 0/26 |
| 2019 H2 | 26 | -7.7 | -20.1 | +14.8 | -38.7 | +19.2 | -16.5 | -3.5 | -39.1 | 3/26 |
| 2020 H1 | 26 | +29.4 | -14.9 | +43.8 | -6.4 | +39.3 | -6.8 | +20.2 | -19.4 | 17/26 |
| 2020 H2 | 27 | +23.4 | -10.5 | +24.0 | +12.0 | +30.2 | -5.7 | +17.8 | -28.6 | 18/27 |
| 2021 H1 | 25 | +17.8 | +10.5 | +10.6 | +7.4 | +15.1 | -15.6 | -3.8 | -28.6 | 21/25 |
| 2021 H2 | 27 | +0.3 | +12.3 | +5.9 | +4.7 | +29.4 | +0.8 | -5.2 | -28.6 | 22/27 |
| all | 209 | +0.0 | -13.7 | +8.0 | -24.1 | +20.6 | -16.6 | -6.8 | -38.8 | 96/209 |

## 2018-2021: what the range suggests (hypotheses)

- **The first CHEAP calls came too early.** The share turned CHEAP on 2018-04-20 at $57.23. The 75 CHEAP dates before March 2020 returned a median +7.9% over two
  years, 39 points less than SPY, and only 4 count as hits. The two-year windows run through the JUUL write-downs and March 2020.
- **From March 2020 the same call worked.** 77 of the 96 CHEAP dates from 2020-03-06 on are hits, with a median +20.6%, 5 points more than SPY. Most are hits for beating
  SPY, which fell in 2022, not for clearing the hurdle.
- **Few dates paid the required return.** 23 of 209 cleared the 32.2% two-year hurdle, all CHEAP: three in September 2019, 16 between 2020-02-28 and 2020-06-12, and
  four in October to December 2020.
- **RICH was right.** All 15 RICH dates, in 2018, are hits, with a median -20.4%. With 2016-2017 they mark one long fall in the multiple, from about 24 to 8 times earnings.
- **The gap ranked the dates.** By adjusted gap, the worst third returned a median -18.3% over two years (40 points behind SPY), the middle +10.8% (6 behind) and the
  best +25.2% (3 ahead). The best third is mostly 2020-2021, so this is close to a comparison of periods. 2010-2013 showed the same order, 2014-2017 did not.
- **A low percentile alone was not a signal.** A multiple under its ten-year median said CHEAP for two years while it kept falling. Hypothesis: when the discount
  widens for a year with earnings as guided, the market may be repricing the business, which a window of its own past multiples cannot show.
- **The bear case was the nearest landing.** For 125 of the 171 CHEAP dates the price two years later was nearer to BEAR's than to any other scenario's (none fell
  below it). 98 of those still had a positive total return, much of it dividends. BEAR's -30.7% a year comes from FY2017's tax benefit, not from the business.
- **The adjusted guides decide the class** (112 of 209 without them). On GAAP alone 52 of the CHEAP dates would have read RICH.

Caveats: one stock, overlapping two-year windows and essentially one turn, in March 2020. The hit rate of the CHEAP calls (81 of 171) measures where that turn
fell more than any skill.
