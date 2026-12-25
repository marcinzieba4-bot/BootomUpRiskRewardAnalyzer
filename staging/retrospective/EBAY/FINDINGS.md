# EBAY retrospective, 2008-2009: findings (HINDSIGHT)

Everything below is computed from `outcome.json` (market data after each date). These are hypotheses for the live model, never inputs: no rule,
parameter or encoding of the EBAY series (or any other ticker's) changes because of them (retro/README.md, "The one rule", point 3). The outcomes
were computed after every model was built, validated, committed and firewall-tested.

## The numbers

105 weekly dates, 2008-01-04 to 2009-12-31. Medians per group (`retro/generators/ebay/findings_tables.py --groups`); returns are total returns (no
dividend in the period), "vs SPY" the excess over SPY's total return, "to avg m12-m24" the return to the average price of months 12-24, "call hit 2y" the
share whose 2-year outcome met the class's expectation.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 102 | +18.2 | +4.7 | +35.2 | +16.6 | +109.5 | +64.6 | +34.5 | -30.1 | 77/102 |
| RICH | 3 | -53.2 | -19.7 | -21.0 | -7.3 | -4.4 | -0.5 | -36.8 | -68.8 | 3/3 |
| 2008 H1 | 26 | -52.4 | -15.6 | -20.4 | -6.7 | +5.0 | +4.5 | -28.3 | -68.8 | 8/26 |
| 2008 H2 | 26 | +12.4 | +20.8 | +19.4 | +12.9 | +46.3 | +42.4 | +13.2 | -50.1 | 19/26 |
| 2009 H1 | 26 | +66.2 | +34.8 | +113.7 | +52.8 | +145.9 | +81.2 | +80.0 | -30.1 | 26/26 |
| 2009 H2 | 27 | +10.1 | -0.6 | +34.2 | +15.8 | +111.7 | +68.5 | +34.1 | -30.1 | 27/27 |
| all | 105 | +10.1 | +4.0 | +34.1 | +15.1 | +109.0 | +63.4 | +33.6 | -32.3 | 80/105 |

2-year scenario landing by class: CHEAP BEAR 102, RICH BASE 3.

| grouping (35 dates each) | range | 2y total % | 2y vs SPY | dates ahead of SPY at 2y |
|---|---|---|---|---|
| adj gap, highest | 0.88 to 1.05 | +23.0 | +10.3 | 25/35 |
| adj gap, middle | 0.73 to 0.88 | +4.5 | +10.3 | 20/35 |
| adj gap, lowest | 0.36 to 0.73 | +57.7 | +20.4 | 32/35 |
| least below the EPP floor (the three RICH dates above it) | -66.9% to +66.5% | -19.6 | -6.3 | 10/35 |
| middle | -75.9% to -67.1% | +31.2 | +15.0 | 32/35 |
| furthest below the EPP floor | -85.5% to -75.9% | +115.1 | +62.9 | 35/35 |

Rank correlation with the two-year return (and against SPY): price -0.96 (-0.95), premium over the floor -0.92 (-0.92), Ratio B +0.21 (+0.18), adj gap +0.10 (+0.13).

## What the series suggests (hypotheses)

- **CHEAP came too early in 2008.** The first half of 2008 was CHEAP on 23 of 26 dates and lost a median 20.4% over two years, 6.7 points behind SPY, through a 68.8% drawdown. The
  label then stayed the same down to $10 and back up, so it gave no help on when to buy.
- **A window that holds a stock's first years makes the multiple a poor yardstick.** Profits of a cent or four a share put the median at 63-84x. All 102 CHEAP dates landed nearest the BEAR
  price of the four scenarios two years later (53 at or below it), although most of them beat the market. The BEAR price was above the market price on 84 of the 105 dates. A CHEAP
  label of that kind should be read as "the history does not fit", not as a strong signal.
- **The price itself did the ranking.** Distance below the floor ranked the return well (-0.92), but the floor hardly moved in dollars, so this is "buy lower" again
  (the price alone: -0.96). The adj gap, the output meant to grade a call, had no value here (+0.10).
- **The three RICH dates were right, for a doubtful reason.** They rest on a guided EPS of $0.20 that held a one-off impairment. On the range before the charge they would have
  been CHEAP, and wrong on that label's test over two years like most of that half-year.
- **EPS held in place through 2009 did no harm.** With no yearly range, $1.36 stood all year, and the calls of 2009 were right on 53 of 53 dates; the low price carried them.

## Not concluded

Two years of one stock are about one independent two-year observation, and they span the 2008-2009 fall and rebound. None of the above is a rule. The check worth
making elsewhere: across tickers, do dates whose BEAR price is above the market price do any better than other CHEAP dates?
