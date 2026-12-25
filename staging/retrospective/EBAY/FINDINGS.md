# EBAY retrospective, 2008-2026: findings (HINDSIGHT)

Everything below is computed from `outcome.json` (market data after each date). These are hypotheses for the live model, never inputs: no rule,
parameter or encoding of the EBAY series (or any other ticker's) changes because of them (retro/README.md, "The one rule", point 3). The outcomes
were computed after every model was built, validated, committed and firewall-tested.

The first part covers 2008-2009, the second ("2010-2013") the 209 dates after it, the third ("2014-2017") the next 208, the fourth ("2018-2021") the next 209, the fifth ("2022-2026") the last 259.
The last section, "Across 2008-2026", takes all 990 together.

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

# 2018-2021

Hindsight again: computed after the 209 models, their README section and the firewall result were committed. Dividends from 2019 on are in the total returns. StubHub, Classifieds and eBay Korea were sold for cash and shares
that stayed in the company, so no return needs an adjustment for them. All windows are complete.

## The numbers, 2018-2021

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 113 | +20.9 | +1.8 | -9.3 | -21.5 | -2.2 | -37.2 | +7.8 | -49.0 | 47/113 |
| FAIR | 32 | +8.5 | -4.6 | +12.4 | +0.4 | +35.2 | +0.2 | +4.6 | -36.6 | 9/32 |
| RICH | 64 | +4.5 | -6.0 | +66.3 | +18.2 | +30.4 | -12.9 | +39.0 | -36.6 | 24/64 |
| 2018 H1 | 26 | -8.2 | -16.1 | -8.6 | -19.4 | +53.8 | +1.0 | -6.0 | -38.1 | 22/26 |
| 2018 H2 | 26 | +20.5 | +12.7 | +71.6 | +40.3 | +126.8 | +59.1 | +29.4 | -36.6 | 24/26 |
| 2019 H1 | 26 | +5.8 | -3.3 | +71.9 | +23.9 | +53.8 | -5.5 | +40.8 | -36.6 | 4/26 |
| 2019 H2 | 26 | +40.5 | +25.9 | +92.2 | +35.7 | +17.6 | -19.6 | +58.7 | -32.9 | 5/26 |
| 2020 H1 | 26 | +57.2 | +25.7 | +53.8 | +4.5 | +28.2 | -16.6 | +78.9 | -37.9 | 15/26 |
| 2020 H2 | 27 | +36.6 | +5.4 | -14.3 | -36.3 | -14.3 | -47.4 | +5.7 | -54.3 | 1/27 |
| 2021 H1 | 25 | -8.9 | -19.9 | -23.5 | -27.6 | -12.9 | -46.0 | -26.1 | -54.3 | 0/25 |
| 2021 H2 | 27 | -36.7 | -27.4 | -37.5 | -39.4 | -13.0 | -42.1 | -39.8 | -54.3 | 9/27 |
| all | 209 | +18.5 | -2.7 | +12.8 | -13.4 | +18.0 | -20.9 | +10.8 | -37.9 | 80/209 |

2-year scenario landing by class: CHEAP BASE 46, CHEAP BEAR 62, CHEAP BULL 5, FAIR BASE 19, FAIR BEAR 6, FAIR BULL 5, FAIR XBULL 2, RICH BASE 14, RICH BEAR 10, RICH BULL 36, RICH XBULL 4.

| grouping | range | 2y total % | 2y vs SPY | dates ahead of SPY at 2y |
|---|---|---|---|---|
| adj gap, highest third (69 dates) | 0.46 to 1.45 | -15.2 | -27.1 | 15/69 |
| adj gap, middle third (71 dates) | -0.49 to 0.38 | +48.3 | +7.1 | 41/71 |
| adj gap, lowest third (69 dates) | -0.88 to -0.49 | +67.4 | +18.7 | 43/69 |
| premium over the EPP floor, %, highest third (69 dates) | 36.80 to 88.20 | -8.0 | -23.7 | 26/69 |
| premium over the EPP floor, %, middle third (71 dates) | 18.20 to 36.80 | +48.7 | +9.3 | 36/71 |
| premium over the EPP floor, %, lowest third (69 dates) | -28.20 to 17.70 | +56.4 | +9.0 | 37/69 |

Rank correlation with the two-year return (and against SPY): adj gap -0.29 (-0.17), premium over the floor -0.22 (-0.33), Ratio B +0.10 (+0.06), price -0.87 (-0.85).

| class and period | dates | 2y total % | 2y vs SPY | dates ahead of SPY at 2y | call hit 2y |
|---|---|---|---|---|---|
| CHEAP, January to July 13, 2018 | 2 | -6.0 | -27.6 | 0/2 | 0/2 |
| FAIR, January to July 13, 2018 | 13 | +20.2 | +3.8 | 9/13 | 9/13 |
| RICH, January to July 13, 2018 | 13 | -12.2 | -29.8 | 0/13 | 13/13 |
| CHEAP, July 20, 2018 to January 25, 2019 | 28 | +73.2 | +39.4 | 28/28 | 28/28 |
| CHEAP, January 31, 2019 to January 24, 2020 | 5 | +94.7 | +40.8 | 5/5 | 5/5 |
| FAIR, January 31, 2019 to January 24, 2020 | 7 | +113.2 | +58.2 | 7/7 | 0/7 |
| RICH, January 31, 2019 to January 24, 2020 | 40 | +75.5 | +27.4 | 40/40 | 0/40 |
| CHEAP, January 30 to July 24, 2020 | 16 | +56.2 | +8.1 | 10/16 | 14/16 |
| FAIR, January 30 to July 24, 2020 | 8 | -8.4 | -37.6 | 0/8 | 0/8 |
| RICH, January 30 to July 24, 2020 | 2 | -7.3 | -40.5 | 0/2 | 2/2 |
| CHEAP, July 30, 2020 to August 6, 2021 | 54 | -20.3 | -30.1 | 0/54 | 0/54 |
| CHEAP, August 13 to December 31, 2021 | 8 | -34.6 | -36.3 | 0/8 | 0/8 |
| FAIR, August 13 to December 31, 2021 | 4 | -38.0 | -40.3 | 0/4 | 0/4 |
| RICH, August 13 to December 31, 2021 | 9 | -43.6 | -41.2 | 0/9 | 9/9 |
| tier BUY | 156 | -7.0 | -21.4 | 65/156 | 57/156 |
| tier ACCUMULATE | 49 | +55.1 | +16.9 | 34/49 | 19/49 |
| tier WATCHLIST | 4 | -14.3 | -37.4 | 0/4 | 4/4 |

## What 2018-2021 suggests (hypotheses)

- **The classes were worse than none again.** 80 of 209 calls met their test. CHEAP fell a median 21.5 points behind the market over two years, RICH came out 18.2 ahead; BUY was worst of the two large tiers (-21.4 against +16.9 for ACCUMULATE).
- **One long mistake explains most of it: CHEAP on 54 dates in a row from July 30, 2020 to August 6, 2021, every one wrong.** The yearly EPS had risen on the pandemic's demand and on investment gains ($2.925 to $3.54), and the next
  quarter's growth, carried forward, put BASE at 19 to 46% a year. A multiple of 15-21x on such a year looked low. The model has no input that says a year may be a peak.
- **The mirror case is 2019:** RICH on 40 dates at 18-20x a flat year, and every one beat the market. A flat guide before a surge and a steep one after it both pointed the wrong way.
- **Where the class was right, it was right for the whole stretch.** All 28 CHEAP dates from July 2018 to January 2019 beat the market (median +39.4 points), at the lowest multiples of the range (10-18x). The 13 RICH dates of early 2018 were right as well.
- **A large adj gap was a warning, not a help.** At 0.50 or more (66 dates) the median two-year return was -16.3%, 27.9 points behind the market; 54 of these dates fall after July 2020. The same threshold worked in 2010-2012.
- **Price alone ranked the dates** (-0.87): the higher the share, the worse the next two years. In one rise and fall that is nearly a description of the chart, not a signal.
- **Reading the PayPal distribution as a split** would have turned 73 CHEAP dates RICH and 28 FAIR: right for many dates of 2020-2021, wrong for those of late 2018. No case for either encoding follows.

## Not concluded

Four years of one stock are about two independent two-year windows, and one event, the pandemic, sits in the middle of both. The check worth making across tickers: do CHEAP calls whose BASE growth is far above the company's own ten-year median do
worse than the rest, in 2020-2021 and outside it?

# 2022-2026

Hindsight again: computed after the 259 models, their README section and the firewall result were committed. Closes run to 2026-12-24. A two-year window is complete for the 155 dates to 2024-12-20, a one-year window for the dates to 2025-12-19, a
three-year window for those to December 2023; nothing is scored on a part of its window.

## The numbers, 2022-2026

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 139 | +20.7 | -5.9 | +71.2 | +22.8 | +116.6 | +43.1 | +39.8 | -22.5 | 105/138 |
| FAIR | 13 | +37.2 | +20.9 | +82.4 | +59.0 | n/a | n/a | +65.5 | -21.2 | 0/7 |
| RICH | 107 | +40.8 | +21.3 | +79.8 | +38.9 | n/a | n/a | +45.4 | -21.5 | 0/10 |
| 2022 H1 | 25 | -14.2 | -10.7 | -2.8 | -23.2 | +31.2 | -4.2 | -19.8 | -36.2 | 0/25 |
| 2022 H2 | 27 | +4.3 | -12.2 | +44.4 | -3.2 | +111.0 | +32.7 | +15.2 | -26.5 | 19/27 |
| 2023 H1 | 26 | +18.1 | -10.1 | +58.0 | +16.9 | +127.2 | +50.2 | +37.8 | -22.5 | 26/26 |
| 2023 H2 | 26 | +47.0 | +16.4 | +109.9 | +57.1 | +161.3 | +85.0 | +68.0 | -16.1 | 26/26 |
| 2024 H1 | 26 | +41.0 | +27.9 | +108.1 | +66.2 | n/a | n/a | +72.2 | -21.2 | 26/26 |
| 2024 H2 | 26 | +44.3 | +27.8 | +86.5 | +54.4 | n/a | n/a | +63.4 | -21.2 | 8/25 |
| 2025 H1 | 26 | +42.2 | +21.1 | n/a | n/a | n/a | n/a | +59.3 | -21.5 | 0/0 |
| 2025 H2 | 26 | +26.2 | +12.8 | n/a | n/a | n/a | n/a | +23.9 | -21.5 | 0/0 |
| 2026 H1 | 26 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -21.5 | 0/0 |
| 2026 H2 | 25 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -21.5 | 0/0 |
| all | 259 | +29.3 | +13.0 | +72.3 | +31.0 | +116.6 | +43.1 | +43.3 | -21.5 | 105/155 |

2-year scenario landing by class: CHEAP BASE 97, CHEAP BULL 32, CHEAP BEAR 9, FAIR BULL 7, RICH BULL 10; 104 dates not yet scored.

| grouping | range | 2y total % | 2y vs SPY | dates ahead of SPY at 2y |
|---|---|---|---|---|
| adj gap, highest third (51 dates) | 0.45 to 0.63 | +100.3 | +52.3 | 49/51 |
| adj gap, middle third (53 dates) | 0.04 to 0.45 | +36.9 | -11.1 | 16/53 |
| adj gap, lowest third (51 dates) | -0.84 to 0.02 | +82.4 | +50.0 | 39/51 |
| premium over the EPP floor, %, highest third (51 dates) | 14.60 to 59.80 | +86.5 | +54.4 | 42/51 |
| premium over the EPP floor, %, middle third (53 dates) | -6.10 to 14.20 | +59.9 | +22.6 | 34/53 |
| premium over the EPP floor, %, lowest third (51 dates) | -32.60 to -6.30 | +61.3 | +8.5 | 28/51 |

Rank correlation with the two-year return (and against SPY): adj gap +0.21 (+0.08), premium over the floor +0.09 (+0.22), Ratio B +0.18 (+0.30), price -0.24 (-0.10).

| class and period | dates | 2y total % | 2y vs SPY | dates ahead of SPY at 2y | call hit 2y |
|---|---|---|---|---|---|
| CHEAP, January 7 to July 29, 2022 | 30 | +2.2 | -21.9 | 0/30 | 0/30 |
| CHEAP, August 5, 2022 to February 17, 2023 | 29 | +46.6 | -3.2 | 9/29 | 26/29 |
| CHEAP, February 24 to November 3, 2023 | 37 | +76.4 | +31.7 | 36/37 | 37/37 |
| CHEAP, November 9, 2023 to July 26, 2024 | 38 | +107.4 | +62.0 | 38/38 | 38/38 |
| CHEAP, August 2 to December 20, 2024 | 4 | +104.6 | +59.2 | 4/4 | 4/4 |
| FAIR, August 2 to December 20, 2024 | 7 | +82.4 | +59.0 | 7/7 | 0/7 |
| RICH, August 2 to December 20, 2024 | 10 | +79.8 | +38.9 | 10/10 | 0/10 |
| tier BUY | 138 | +71.2 | +22.8 | 87/138 | 105/138 |
| tier ACCUMULATE | 15 | +82.1 | +50.0 | 15/15 | 0/15 |
| tier WATCHLIST | 2 | +68.4 | +31.5 | 2/2 | 0/2 |

One-year view of the dates of 2025, too young for two years: RICH on 45 dates, median +36.9%, 17.3 points ahead of the market, 40 of 45 ahead; FAIR on 5, all ahead; CHEAP on 1, ahead.

## What 2022-2026 suggests (hypotheses)

- **CHEAP was right on 105 of 138 scored dates** (76%). But the label stood on every date to July 2024, so it separated nothing: the return came from the date, not from the class.
- **It was early.** The 30 dates of January to July 2022 all lost to the market. The multiple had fallen, and so had the business: volume was down 10-20%, and from February the next quarter was guided down 6-12%. BASE fell from +12% to about zero, and the class did not move.
- **From February 2023 it was right almost without exception** (79 of 79 calls met their test), at 9-16x a stale $3.46 or the range of November 2023. Reading a guided loss as no P/E kept the model in the stock through a year of paper losses on a stake. In this case the losses said nothing about the marketplace.
- **RICH has been wrong so far.** All 10 scored RICH dates of late 2024 beat the market by a median 38.9 points, and 40 of the 45 of 2025 are ahead after a year. The multiple went from 17x to 28x while volume growth turned from flat to +15-18%. No RICH call after May 2025 has a full window yet.
- **The turn came in the operating figures first.** Volume growth went positive in Q3 FY23, the yearly EPS only a year later. The frozen thresholds (18% volume growth for BASE, set on 1997-2006) scored every one of these quarters at BEAR but one, so the model could not see it.

## Not concluded

One fall and one rise of one stock: at most two independent two-year windows, and the RICH calls of 2025-2026 are open. Two checks worth making across tickers: do CHEAP calls on an EPS more than two years old do worse than others, and do RICH calls right after volume or revenue growth
turns up fail more often than the rest?

## Across 2008-2026

All 990 weekly dates, 886 of them with a complete two-year window (2008-01-04 to 2024-12-20). A CHEAP call is right when the two-year return clears 15% a year, a RICH call when it does not, and FAIR in between by the archive's own check.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 654 | 400 (61%) | 62% | +44.5% | +12.2 | 57% |
| FAIR | 59 | 22 (37%) | 27% | +20.2% | +0.5 | 53% |
| RICH | 173 | 59 (34%) | 38% | +32.8% | +13.2 | 66% |
| All | 886 | 481 (54%) |  | +36.7% | +11.8 | 59% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 12.01-32.94 | 49/0/3 | -14.4% | -1.5 | 12 | 27 of 52 |
| 2009 | 10.43-24.49 | 53/0/0 | +68.3% | +25.0 | 42 | 53 of 53 |
| 2010 | 19.26-31.15 | 52/0/0 | +78.4% | +54.9 | 51 | 52 of 52 |
| 2011 | 27.16-34.53 | 52/0/0 | +73.1% | +37.5 | 52 | 52 of 52 |
| 2012 | 30.62-52.82 | 52/0/0 | +20.9% | -26.5 | 17 | 17 of 52 |
| 2013 | 49.99-57.31 | 50/3/0 | +13.4% | -16.6 | 3 | 13 of 53 |
| 2014 | 47.95-59.06 | 15/1/35 | +17.3% | +7.9 | 13 | 8 of 51 |
| 2015 | 24.30-66.29 | 7/8/38 | +34.3% | +13.5 | 37 | 20 of 53 |
| 2016 | 22.49-32.90 | 47/5/0 | +50.1% | +2.3 | 28 | 28 of 52 |
| 2017 | 30.29-38.81 | 26/3/23 | +8.0% | -15.3 | 0 | 26 of 52 |
| 2018 | 26.58-44.30 | 26/13/13 | +47.1% | +27.5 | 27 | 46 of 52 |
| 2019 | 28.97-41.23 | 9/5/38 | +79.7% | +30.8 | 52 | 9 of 52 |
| 2020 | 27.58-59.27 | 39/10/4 | -7.3% | -26.8 | 18 | 16 of 53 |
| 2021 | 53.76-80.59 | 39/4/9 | -30.9% | -35.2 | 0 | 9 of 52 |
| 2022 | 36.81-66.32 | 52/0/0 | +21.3% | -17.7 | 19 | 19 of 52 |
| 2023 | 37.99-50.66 | 52/0/0 | +76.8% | +33.5 | 52 | 52 of 52 |
| 2024 | 41.13-66.33 | 34/7/10 | +96.9% | +59.6 | 51 | 34 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 708 | +39.1% | +10.9 | 56% |
| tier ACCUMULATE | 96 | +33.5% | +7.7 | 61% |
| tier WATCHLIST | 8 | -1.8% | -17.3 | 38% |
| tier AVOID | 74 | +31.6% | +13.9 | 80% |
| price below the EPP floor | 342 | +64.3% | +23.8 | 77% |
| price above the EPP floor | 544 | +18.4% | -4.8 | 47% |
| CHEAP on the highest EPS of the history | 387 | +46.2% | +12.7 | 57% |
| CHEAP on a lower EPS | 267 | +42.8% | +11.1 | 58% |
| label holds in every robustness variant | 462 | +49.7% | +18.6 | 73% |
| label changes in some variant | 424 | +16.9% | -8.1 | 43% |

| Signal | useful sign | rank correlation with the 2y return, all dates | years with that sign, of 17 |
|---|---|---|---|
| entry price | - | -0.39 | 17 |
| P/E percentile | - | -0.36 | 16 |
| premium over the EPP floor | - | -0.33 | 14 |
| Ratio B | - | -0.19 | 12 |
| adjusted gap | + | +0.16 | 12 |
| proxy composite | + | -0.04 | 6 (4 flat) |

**What the nineteen years suggest (hypotheses):**
- **No label beat its own base rate.** CHEAP was right on 61% of its dates, and calling every date CHEAP would have been right on 62%. RICH was right on 34% against 38%. FAIR did better than its base rate (37% against 27%), on 59 dates. The classes add nothing on this stock.
- **RICH dates did as well against the market as CHEAP ones** (+13.2 and +12.2 points in the median). AVOID beat the market on 80% of its dates, more than any other tier. All 74 scored AVOID dates are of 2014-2017, when tax items and the distribution of PayPal set the GAAP figures.
- **The panic floor carried information.** Below it the share beat the market on 77% of 342 dates, above it on 47% of 544. Two thirds of the dates below the floor are of 2008-2012, when the floor itself stood on the first years' multiples, so this rests on few independent windows.
- **The P/E percentile ranked the dates within 16 of 17 years,** as the entry price did in all 17. Inside a year both mostly say that a lower price came before a higher return, which is near a tautology for a share that moves in ranges.
- **Agreement among the variants helped:** a label that held in every robustness variant beat the market on 73% of its dates, one that changed in some variant on 43%. This is the cheapest filter to test on other tickers.
- **What moved this series most was the GAAP basis,** not the business: Skype, PayPal, two tax items and the stakes taken for Classifieds and Korea left six of the last twelve years without a usable EPS. Where stakes and tax items are large against the business, a GAAP EPS anchor is weak.

About nine independent two-year windows stand behind all of this. Nothing here changes a rule, a threshold or an encoding.
