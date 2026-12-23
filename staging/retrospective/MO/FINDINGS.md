# MO retrospective, 2008-2026: findings (HINDSIGHT)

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

## 2022-2026: the numbers

259 weekly dates, 2022-01-07 to 2026-12-18, the same measures (`findings_tables.py --from 2022-01-01 --to 2026-12-31`). 155 dates, to 2024-12-20, have a two-year
outcome. The other 104 have what the tool gives: one year for 52 of them, less for the rest.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 201 | +21.5 | +0.5 | +46.8 | +4.6 | +70.7 | -0.6 | +22.2 | -19.1 | 115/155 |
| FAIR | 26 | +9.9 | -7.3 | n/a | n/a | n/a | n/a | +12.4 | -14.6 | 0/0 |
| RICH | 32 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -7.1 | 0/0 |
| 2022 H1 | 25 | -5.2 | -1.1 | -3.8 | -25.8 | +27.8 | -11.3 | -16.4 | -30.6 | 0/25 |
| 2022 H2 | 27 | +4.6 | -9.7 | +32.7 | -17.0 | +67.3 | -2.0 | +1.0 | -18.3 | 17/27 |
| 2023 H1 | 26 | +0.8 | -23.9 | +43.7 | +1.0 | +73.2 | -2.9 | +11.7 | -17.8 | 21/26 |
| 2023 H2 | 26 | +29.9 | +1.9 | +63.5 | +12.8 | +91.8 | +12.7 | +36.5 | -13.1 | 26/26 |
| 2024 H1 | 26 | +41.3 | +29.1 | +75.0 | +38.2 | n/a | n/a | +43.7 | -19.1 | 26/26 |
| 2024 H2 | 26 | +31.6 | +14.9 | +53.2 | +24.3 | n/a | n/a | +28.9 | -19.1 | 25/25 |
| 2025 H1 | 26 | +26.5 | +3.0 | n/a | n/a | n/a | n/a | +23.4 | -19.1 | 0/0 |
| 2025 H2 | 26 | +22.1 | +8.2 | n/a | n/a | n/a | n/a | +18.2 | -17.9 | 0/0 |
| 2026 H1 | 26 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -14.6 | 0/0 |
| 2026 H2 | 25 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -7.1 | 0/0 |
| all | 259 | +19.5 | +0.1 | +46.8 | +4.6 | +70.7 | -0.6 | +21.1 | -18.3 | 115/155 |

## 2022-2026: what the range suggests (hypotheses)

- **CHEAP finally paid.** All 155 scored dates read CHEAP and 115 count as hits. 113 cleared the 32.2% two-year hurdle, with a median total return of +46.8%. Nineteen
  lost money, at worst -11.7% (2022-03-04).
- **It paid late.** Every date before 2022-07-22 missed. All 40 misses fall between 2022-01-07 and 2023-02-17; every scored date after that is a hit. With the CHEAP
  calls of 2018 and 2019 this is the same call repeated for almost five years before it became reliable.
- **Against SPY the record is thinner.** 90 of 155 dates beat it, by a median 5 points: 2 of 52 in 2022, 38 of 52 in 2023 and 50 of 51 in 2024.
- **The return came from the dividend and the multiple.** The multiple rose from about 8 times guided EPS in early 2024 to 13.4 in December 2026, while the guided EPS rose
  from $4.86 to $5.70, 17% in almost five years, $0.07 of it a recast without amortization. The yield was 9.5% in February 2024.
- **The gap did not rank the dates.** By adjusted gap the thirds returned a median +48%, +45% and +44%, the smallest gap first. All were CHEAP, so the size of the discount added nothing.
- **FAIR in 2025 is unproven.** The 10 FAIR dates of August to October 2025 returned a median +9.9% in one year and 1 beat SPY; the 42 CHEAP dates without a two-year outcome
  returned +28.2% and 31 beat it. This is one summer.
- **The RICH calls of 2026 cannot be judged yet.** On 2026-12-18 the share stood a median 11% above their prices, before dividends. They rest on a BEAR of -37.0% a year that comes from
  the 2024 gain on the IQOS rights, not from the business; at the adjusted FY2024 figure 12 of the 32 would read FAIR. Hypothesis: a year with a large one-off gain that passes
  the mirror test still distorts the worst-year rule when it leaves.

Caveats: one stock, one class on every scored date, overlapping two-year windows and one rise in the multiple. A hit rate of 115 in 155 measures when that rise began.

# MO across 2008-2026 (HINDSIGHT)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py MO` from the archived models and outcomes; nothing was rebuilt. Labels and
hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 886 scored dates overlap heavily:
they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 348 | 218 (63%) | 66% | +28.6% | +1.1 | 51% |
| FAIR | 86 | 5 (6%) | 28% | +60.2% | +28.9 | 72% |
| RICH | 452 | 151 (33%) | 34% | +41.3% | +14.6 | 58% |
| All | 886 | 374 (42%) |  | +37.8% | +6.2 | 57% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 15.00-79.02 | 9/12/31 | +13.4% | +22.2 | 12 | 11 of 52 |
| 2009 | 15.20-20.37 | 13/29/11 | +68.1% | +36.1 | 53 | 16 of 53 |
| 2010 | 19.38-26.11 | 0/19/33 | +63.2% | +36.5 | 52 | 0 of 52 |
| 2011 | 23.79-29.84 | 0/2/50 | +46.5% | +13.6 | 52 | 0 of 52 |
| 2012 | 28.14-35.92 | 0/0/52 | +37.5% | -6.2 | 37 | 15 of 52 |
| 2013 | 32.54-38.57 | 0/1/52 | +63.5% | +30.2 | 53 | 0 of 53 |
| 2014 | 35.22-51.07 | 0/0/51 | +67.4% | +53.8 | 51 | 0 of 51 |
| 2015 | 48.04-61.05 | 0/0/53 | +39.8% | +23.9 | 33 | 17 of 53 |
| 2016 | 57.20-69.83 | 0/0/52 | +1.3% | -32.9 | 0 | 52 of 52 |
| 2017 | 62.23-77.28 | 0/0/52 | -20.8% | -43.7 | 0 | 52 of 52 |
| 2018 | 48.89-71.12 | 20/17/15 | -20.2% | -40.1 | 0 | 15 of 52 |
| 2019 | 40.13-57.43 | 46/6/0 | +8.7% | -41.1 | 3 | 3 of 52 |
| 2020 | 34.28-51.02 | 53/0/0 | +28.1% | +1.6 | 20 | 35 of 53 |
| 2021 | 41.08-52.50 | 52/0/0 | +6.5% | +4.8 | 0 | 43 of 52 |
| 2022 | 40.38-56.57 | 52/0/0 | +26.2% | -20.2 | 15 | 17 of 52 |
| 2023 | 39.30-48.07 | 52/0/0 | +50.0% | +7.3 | 47 | 47 of 52 |
| 2024 | 40.11-57.74 | 51/0/0 | +67.8% | +29.8 | 51 | 51 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 306 | +30.2% | +2.4 | 54% |
| tier ACCUMULATE | 58 | +5.0% | -36.9 | 22% |
| tier WATCHLIST | 101 | +63.7% | +36.1 | 80% |
| tier AVOID | 421 | +39.7% | +13.8 | 57% |
| price below the EPP floor | 305 | +29.0% | +1.5 | 52% |
| price above the EPP floor | 581 | +42.4% | +15.4 | 59% |
| CHEAP on the highest EPS of the history | 22 | +76.2% | +19.3 | 77% |
| CHEAP on a lower EPS | 326 | +27.6% | -1.2 | 49% |
| label holds in every robustness variant | 677 | +33.4% | +2.1 | 52% |
| label changes in some variant | 209 | +54.9% | +24.8 | 72% |

- **No label beat its base rate.** CHEAP was right on 63% of its dates against 66% for calling every date CHEAP, FAIR on 6% against 28%, RICH on 33% against 34%. For this
  share the classes, taken over all years, carried no information.
- **The order was wrong too.** RICH dates returned a median +41.3% over two years and beat SPY by 15 points; CHEAP dates returned +28.6% and beat it by 1. FAIR dates did best (+60.2%).
- **The labels follow three long periods.** RICH and FAIR to early 2018, through a rise that lasted to mid-2017 and the start of the fall after it; mostly CHEAP from April 2018 to
  August 2025, through the rest of the fall and the recovery. RICH was right on all 104 dates of 2016 and 2017, CHEAP on 98 of 103 of 2023 and 2024. In between each label stood for years against the price.
- **The tiers do not rank.** WATCHLIST did best (median +63.7%, 80% beat SPY), ACCUMULATE worst (+5.0%, 22%), and AVOID (+39.7%) did better than BUY (+30.2%).
- **Across all dates the valuation signals are weak:** the EPP gap (Spearman -0.18), Ratio B (-0.17) and the P/E percentile (-0.16) have the right sign, the adjusted gap (+0.06) says nothing and the
  proxy composite (-0.06) has the wrong sign. The entry price ranks best (-0.71), but that is partly arithmetic, and the first 13 dates' prices still hold Philip Morris International.
- **Within a year the percentile, the EPP gap and Ratio B mostly had the right sign** (16, 16 and 14 of 17 years). Read that with care: the end prices of one year's dates overlap, so a lower entry
  price raises the return by arithmetic.
- **Below the EPP floor was no signal:** 160 of 305 dates beat SPY, above it 341 of 581. The floor held for the CHEAP dates of 2023 and 2024 and failed in 2019 (0 of 43 beat SPY) and 2022 (2 of 52).
- **Robust labels did better than fragile ones** (51% right against 15%), but the fragile dates had the higher return.
- **The kind** is DURABLE throughout.
- **Not scored yet:** 104 dates from 2024-12-27, 52 of them with a one-year outcome (above).
- **Hypotheses, to test elsewhere and never to fold into MO's method:** (1) BASE reads revenue growth only, so a business that turns falling volume into rising earnings looks RICH for years while it compounds;
  (2) a multiple under its ten-year median says little about when it will recover: CHEAP needed almost five years here; (3) for a high-yield share the dividend is a large part of the return, so a miss
  of the hurdle and a loss are different things; (4) one-off years feed the worst-year and best-run rules long after the event.
