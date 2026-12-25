# EBAY retrospective, 2008-2017: findings (HINDSIGHT)

Everything below is computed from `outcome.json` (market data after each date). These are hypotheses for the live model, never inputs: no rule,
parameter or encoding of the EBAY series (or any other ticker's) changes because of them (retro/README.md, "The one rule", point 3). The outcomes
were computed after every model was built, validated, committed and firewall-tested.

The first part covers 2008-2009, the second ("2010-2013") the 209 dates after it, the third ("2014-2017") the next 208.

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

# 2010-2013

Hindsight again: computed after the 209 models, their README section and the firewall result were committed. eBay shares did not pay a dividend in any of these windows. The price data books the 2015
separation of a business as a factor on the share, so returns run through it with that business's value counted on the day. All windows are complete.

## The numbers, 2010-2013

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 206 | +18.1 | +7.5 | +51.0 | +15.5 | +59.3 | +4.8 | +34.7 | -19.3 | 133/206 |
| FAIR | 3 | -6.7 | -23.2 | +9.3 | -19.1 | +4.7 | -30.8 | -1.9 | -19.3 | 1/3 |
| 2010 H1 | 25 | +31.7 | +14.1 | +49.7 | +22.6 | +133.7 | +82.5 | +36.3 | -29.6 | 25/25 |
| 2010 H2 | 27 | +20.6 | +13.4 | +94.7 | +63.1 | +115.2 | +58.6 | +51.6 | -22.3 | 27/27 |
| 2011 H1 | 25 | +17.2 | +9.9 | +73.3 | +47.0 | +70.5 | +23.6 | +49.7 | -21.7 | 25/25 |
| 2011 H2 | 27 | +55.6 | +36.8 | +72.1 | +25.5 | +75.0 | +3.0 | +70.1 | -16.7 | 27/27 |
| 2012 H1 | 26 | +46.8 | +30.6 | +50.0 | +13.3 | +58.0 | -1.2 | +45.2 | -15.6 | 17/26 |
| 2012 H2 | 26 | +10.3 | -10.2 | +11.5 | -35.4 | +34.3 | -16.8 | +9.3 | -18.6 | 0/26 |
| 2013 H1 | 26 | -3.3 | -24.1 | +6.4 | -30.5 | +6.3 | -29.4 | -0.3 | -19.3 | 0/26 |
| 2013 H2 | 27 | +1.0 | -15.5 | +26.9 | -0.1 | +36.1 | +2.7 | +11.5 | -19.3 | 13/27 |
| all | 209 | +17.8 | +7.2 | +49.7 | +15.1 | +58.6 | +4.7 | +33.8 | -19.3 | 134/209 |

2-year scenario landing by class: CHEAP BASE 129, CHEAP BEAR 77, FAIR BASE 3

| grouping | range | 2y total % | 2y vs SPY | dates ahead of SPY at 2y |
|---|---|---|---|---|
| adj gap, highest third (69 dates) | 0.87 to 1.38 | +75.6 | +45.1 | 69/69 |
| adj gap, middle third (71 dates) | 0.26 to 0.87 | +50.5 | +16.0 | 50/71 |
| adj gap, lowest third (69 dates) | -0.40 to 0.25 | +11.7 | -25.4 | 13/69 |
| premium over the EPP floor, %, highest third (69 dates) | 12.30 to 63.70 | +11.3 | -25.4 | 13/69 |
| premium over the EPP floor, %, middle third (71 dates) | -49.50 to 11.80 | +61.6 | +26.1 | 50/71 |
| premium over the EPP floor, %, lowest third (69 dates) | -67.50 to -49.60 | +75.6 | +30.5 | 69/69 |

Rank correlation with the two-year return (and against SPY): adj gap +0.82 (+0.76), premium over the floor -0.83 (-0.73), Ratio B -0.80 (-0.73), price -0.86 (-0.81).

| adj gap | dates | period | 2y total % | 2y vs SPY | dates ahead of SPY at 2y |
|---|---|---|---|---|---|
| 0.50 or more | 123 | 2010-01-08 to 2012-06-01 | +70.6 | +38.1 | 119/123 |
| 0.20 to 0.49 | 22 | 2012-04-27 to 2012-10-12 | +17.4 | -29.8 | 0/22 |
| under 0.20 | 64 | 2012-10-19 to 2013-12-31 | +12.3 | -19.7 | 13/64 |

## What 2010-2013 suggests (hypotheses)

- **One label, two halves.** CHEAP was right on all 104 dates of 2010-2011, then on 29 of the 102 of 2012-2013 (17 of them to 2012-05-18). BUY stood on every date, so neither the class nor the tier said when the case had gone.
- **The adj gap did say it.** It fell under 0.50 in April-June 2012, near the turn: 119 of 123 dates at 0.50 or more beat the market over two years, 13 of 86 below. In 2008-2009 the same number had no value (+0.10),
  and here the price fell in step with it (-0.86), so this is one trend, not proof.
- **The stock's own percentile turned with it.** Below its own median multiple, 121 of 135 dates beat the market; at or above it, 11 of 74. CHEAP at the 50th-62nd percentile of the stock's own range is a
  contradiction the class does not show: the BULL case (22-31% EPS growth a year at the 75th percentile, 58-59x) carried it.
- **The old multiples made the late CHEAP calls.** A five-year window moves 135 dates, mostly to RICH. Of its 103 RICH dates in 2012-2013, 77 fell behind the
  market; its 18 RICH dates in 2010-2011 all beat it. Better on this stock, and chosen after the fact: a question for other tickers, not a change here.
- **The Skype gain in the 2011 guide did no harm.** The 26 dates at 11-14x on earnings that held it returned a median 72.5% over two years; on April's range they would have been CHEAP as well.
- **The three FAIR dates** returned a median 9.3% over two years, 19 points behind SPY: too few to read.

## Not concluded

Four years of one stock are about two independent two-year windows. The checks worth making across tickers: does a CHEAP label with an adj gap under 0.50 do worse than one above it, and does CHEAP
at or above the stock's own median multiple do worse than CHEAP below it?

# 2014-2017

Hindsight again: computed after the 208 models, their README section and the firewall result were committed. The price data books the PayPal distribution of 2015-07-17 as a factor on the share, so a return
across it is that of a holder who put the PayPal shares' value back into eBay that day, not of one who kept both. eBay paid its first dividends in 2019; they are in the total returns. All windows are complete.

## The numbers, 2014-2017

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 95 | +20.9 | +1.3 | +10.4 | -10.2 | +37.9 | -1.2 | +22.4 | -25.6 | 38/95 |
| FAIR | 17 | +7.8 | -3.0 | +15.9 | -7.4 | +26.1 | -24.5 | +19.2 | -25.6 | 12/17 |
| RICH | 96 | +11.1 | +4.6 | +26.6 | +11.9 | +58.0 | +21.5 | +16.8 | -25.6 | 32/96 |
| 2014 H1 | 25 | +6.3 | -8.6 | +7.2 | -5.5 | +47.6 | +12.2 | +15.4 | -25.6 | 8/25 |
| 2014 H2 | 26 | +21.5 | +17.6 | +32.8 | +19.7 | +61.9 | +31.1 | +17.4 | -25.6 | 0/26 |
| 2015 H1 | 26 | -2.3 | -1.7 | +35.4 | +17.0 | +65.5 | +29.5 | +19.3 | -25.6 | 0/26 |
| 2015 H2 | 27 | +8.0 | -1.8 | +32.9 | +3.9 | +19.7 | -25.8 | +21.2 | -25.6 | 20/27 |
| 2016 H1 | 25 | +40.6 | +21.9 | +63.5 | +26.1 | +53.2 | +7.1 | +54.7 | -16.7 | 25/25 |
| 2016 H2 | 27 | +23.8 | +3.8 | +6.1 | -26.4 | +26.7 | -19.0 | +23.3 | -29.1 | 3/27 |
| 2017 H1 | 26 | +19.4 | +0.7 | +9.2 | -14.6 | +16.8 | -19.2 | +2.6 | -43.4 | 12/26 |
| 2017 H2 | 26 | -14.6 | -23.9 | +3.4 | -18.5 | +45.4 | +1.3 | -3.2 | -43.4 | 14/26 |
| all | 208 | +14.4 | +1.7 | +21.8 | +0.8 | +44.6 | +6.4 | +18.4 | -25.6 | 82/208 |

2-year scenario landing by class: CHEAP BASE 82, CHEAP BEAR 12, CHEAP BULL 1, FAIR BASE 17, RICH BASE 32, RICH BULL 26, RICH XBULL 38.

| grouping | range | 2y total % | 2y vs SPY | dates ahead of SPY at 2y |
|---|---|---|---|---|
| adj gap, highest third (69 dates) | -0.30 to 0.45 | +10.4 | -9.3 | 29/69 |
| adj gap, middle third (70 dates) | -1.20 to -0.30 | +15.9 | -7.8 | 25/70 |
| adj gap, lowest third (69 dates) | -2.60 to -1.20 | +29.4 | +13.1 | 53/69 |
| premium over the EPP floor, %, highest third (69 dates) | 69.00 to 4783.80 | +31.3 | +13.2 | 55/69 |
| premium over the EPP floor, %, middle third (70 dates) | 22.50 to 68.60 | +7.2 | -13.0 | 16/70 |
| premium over the EPP floor, %, lowest third (69 dates) | -15.80 to 22.00 | +36.5 | +1.9 | 36/69 |

Rank correlation with the two-year return (and against SPY): adj gap -0.10 (-0.24), premium over the floor +0.01 (+0.17), Ratio B +0.15 (+0.26), price -0.20 (+0.05).

| class and period | dates | 2y total % | 2y vs SPY | dates ahead of SPY at 2y | call hit 2y |
|---|---|---|---|---|---|
| CHEAP, January to April 2014 | 15 | +4.8 | -8.5 | 3/15 | 3/15 |
| RICH, on the 2014 ranges with the tax charge | 38 | +26.1 | +14.6 | 34/38 | 4/38 |
| RICH, January to July 17, 2015 | 26 | +35.4 | +16.6 | 26/26 | 0/26 |
| CHEAP, after the distribution, 2015 | 7 | +49.2 | +15.3 | 7/7 | 7/7 |
| RICH, after the distribution, 2015 | 9 | +26.5 | -0.5 | 4/9 | 5/9 |
| CHEAP, 2016 | 47 | +52.5 | +17.9 | 26/47 | 28/47 |
| RICH, 2017 | 23 | +8.4 | -15.0 | 0/23 | 23/23 |
| CHEAP, 2017 | 26 | +2.5 | -17.6 | 0/26 | 0/26 |

## What 2014-2017 suggests (hypotheses)

- **The classes were worse than none.** 82 of 208 calls met their test. RICH beat the market by a median 11.9 points over two years and CHEAP fell 10.2 behind it; AVOID did best of the tiers (+13.9 points), BUY worst (-10.9).
- **A one-off inside a guided year makes the class meaningless.** The 38 dates on $0.065 were RICH at about 800x and wrong on 34. On January's range 24 of them would have changed class. The rules exclude such a year once it is reported,
  but not while it is guided: the clearest question this range raises for a later method version.
- **Before the split of the company RICH was wrong 26 times out of 26.** The earnings measure held separation costs, and the model has no way to see value in taking a business apart.
- **After it CHEAP was right for a year, then not.** All 25 calls of the first half of 2016 met their test, and 23 beat the market (median +26.1 points over two years); of the 27 in the second half three were right. The label did not change between them.
- **In 2017 the class followed the GAAP range, not the stock.** At $32-37 the same share was RICH on $1.30, CHEAP on $1.975 and RICH again on $1.70. All 52 dates of the year fell behind the market over two years, so RICH was right
  and CHEAP wrong each time, which says nothing about telling them apart.
- **The adj gap lost its value again.** It ranked nothing in 2008-2009 (+0.10), a lot in 2010-2013 (+0.82) and slightly the wrong way here (-0.10). The threshold of 0.50 that worked in 2010-2012 was never reached in these years.
- **Read as a split, the distribution would have turned all 80 CHEAP dates after it RICH,** and so been wrong in the first half of 2016 and mostly right from then on. No case for either encoding follows.

## Not concluded

Four years of one stock are about two independent two-year windows, and two events, the tax charge and the separation, fill most of them. The check worth making across tickers: do dates whose guided year holds a listed one-off larger than its
income do worse as calls than the rest?
