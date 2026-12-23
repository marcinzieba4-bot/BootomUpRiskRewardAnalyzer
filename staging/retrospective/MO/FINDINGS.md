# MO retrospective, 2008-2009: findings (HINDSIGHT)

Everything below is computed from `outcome.json` (market data after each date). These are hypotheses for the live model, never inputs: no
rule, parameter or encoding of the MO series, or any other ticker's, changes because of them (retro/README.md, "The one rule", point 3).
The outcomes were computed after every model was built, validated, committed and run through the firewall.

## The numbers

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

## What the series suggests (hypotheses)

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
