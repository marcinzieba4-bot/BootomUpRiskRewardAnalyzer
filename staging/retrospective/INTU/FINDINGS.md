# INTU retrospective, 2008-2026: findings (HINDSIGHT)

Everything below is computed from `outcome.json` (market data after each date). These are hypotheses for the live model, never inputs: no rule,
parameter or encoding of the INTU series (or any other ticker's) changes because of them (retro/README.md, "The one rule", point 3). The outcomes
were computed after every model was built, validated, committed and firewall-tested.

# 2008-2009

## The numbers

105 weekly dates, 2008-01-04 to 2009-12-31. Medians per group (`retro/generators/intu/findings_tables.py`); returns are total returns (no dividend in
the entry years), "vs SPY" the excess over SPY's total return, "to avg m12-m24" the return to the average price of months 12-24, "call hit 2y" the share
whose 2-year outcome met the class's expectation.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 105 | +27.6 | +17.3 | +71.0 | +44.9 | +102.0 | +67.0 | +64.1 | -28.8 | 105/105 |
| 2008 H1 | 26 | -11.5 | +25.1 | +23.1 | +35.1 | +86.5 | +84.3 | +6.3 | -36.8 | 26/26 |
| 2008 H2 | 27 | +8.2 | +6.7 | +61.4 | +54.6 | +91.2 | +66.0 | +24.7 | -27.5 | 27/27 |
| 2009 H1 | 25 | +31.3 | -4.3 | +99.5 | +41.7 | +133.3 | +57.6 | +70.6 | -17.1 | 25/25 |
| 2009 H2 | 27 | +56.3 | +46.5 | +71.6 | +55.7 | +106.4 | +65.8 | +69.1 | -28.8 | 27/27 |
| all | 105 | +27.6 | +17.3 | +71.0 | +44.9 | +102.0 | +67.0 | +64.1 | -28.8 | 105/105 |

2-year scenario landing by class: CHEAP BASE 47, CHEAP BEAR 9, CHEAP BULL 49

| grouping (35 dates each, or as shown) | adj gap | 2y total % | 2y vs SPY | dates ahead of SPY at 2y |
|---|---|---|---|---|
| largest adj gap | 0.83 to 1.65 | +101.9 | +54.2 | 35/35 |
| middle | 0.55 to 0.83 | +42.8 | +41.3 | 35/35 |
| smallest | 0.10 to 0.55 | +64.1 | +42.1 | 35/35 |
| price at or below the EPP floor (39 dates) | | +100.4 | +55.9 | 39/39 |
| price above it (66 dates) | | +41.8 | +40.8 | 66/66 |

## What the series suggests (hypotheses)

- **CHEAP was right on every date, which is weaker evidence than it looks.** All 105 dates beat SPY over two years (median +71.0%, +44.9 points). But the
  class never changed, so the series cannot show that the model tells good dates from bad ones, and 105 overlapping two-year windows of one stock are close to
  two independent observations.
- **Price against the EPP floor ranked the two-year return best** (rank correlation -0.62; -0.50 against SPY). The 39 dates at or below the floor returned a median
  +100.4%, the 66 above it +41.8%. The adj gap ranked it less well (+0.52; +0.23 against SPY), and its middle third did worse than its lowest.
- **A lower price alone did as well** (rank correlation -0.65), so on this stock the floor may be saying little more than "buy lower". Against SPY the
  floor did better than the price (-0.50 against -0.27). Worth testing on other tickers with one class throughout.
- **Being right still meant sitting through losses.** The first half of 2008 lost a median 11.5% in a year with a 36.8% drawdown, while beating SPY by 25.1 points.
  The CHEAP label said nothing about the timing.
- **BASE and BULL covered most landings** (47 and 49 dates; 9 landed on BEAR), with BEAR capped at flat EPS because no year from 2003 had falling EPS.

## Not concluded

Two years of one stock mostly test "buy lower" (retro/README.md, "Scoring a single stock"). None of the above is a rule.

# 2010-2013

Computed after every model of the range was built, checked, committed and firewall-tested. The same warning holds: labels, never inputs.

## The numbers

209 weekly dates, 2010-01-08 to 2013-12-31 (`findings_tables.py --from 2010-01-01 --to 2013-12-31 --groups`); returns include the dividend paid from October 2011.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 177 | +19.5 | +1.0 | +43.6 | +5.2 | +69.5 | +15.5 | +30.0 | -16.0 | 159/177 |
| FAIR | 7 | +10.4 | +6.9 | +25.4 | +6.7 | +58.0 | +4.9 | +18.4 | -28.8 | 6/7 |
| RICH | 25 | +12.9 | +6.1 | +27.3 | +5.6 | +53.8 | +7.4 | +16.5 | -28.6 | 8/25 |
| 2010 H1 | 25 | +53.9 | +36.1 | +71.3 | +46.9 | +91.4 | +50.0 | +51.8 | -28.8 | 25/25 |
| 2010 H2 | 27 | +9.9 | +4.8 | +33.5 | +6.0 | +55.5 | +1.1 | +24.9 | -28.8 | 26/27 |
| 2011 H1 | 25 | +12.1 | +6.1 | +20.3 | +0.3 | +53.6 | +3.2 | +16.5 | -28.8 | 14/25 |
| 2011 H2 | 27 | +17.4 | +0.8 | +40.9 | -6.3 | +79.6 | +5.9 | +24.7 | -16.0 | 22/27 |
| 2012 H1 | 26 | +9.2 | -5.5 | +37.0 | -7.2 | +72.3 | +13.2 | +18.4 | -16.0 | 18/26 |
| 2012 H2 | 26 | +14.2 | -8.6 | +45.1 | +0.3 | +67.3 | +12.9 | +29.5 | -16.0 | 26/26 |
| 2013 H1 | 26 | +22.9 | -0.2 | +55.3 | +15.8 | +62.0 | +26.1 | +33.7 | -12.6 | 26/26 |
| 2013 H2 | 27 | +27.4 | +9.2 | +38.5 | +17.4 | +66.3 | +35.1 | +42.7 | -26.1 | 16/27 |
| all | 209 | +18.2 | +4.3 | +41.7 | +5.7 | +67.0 | +14.3 | +29.0 | -16.0 | 173/209 |

2-year scenario landing by class: CHEAP BASE 85, CHEAP BULL 87, CHEAP XBULL 5, FAIR BASE 5, FAIR BULL 2, RICH BASE 11, RICH BULL 14

| grouping | range | 2y total % | 2y vs SPY | dates ahead of SPY at 2y |
|---|---|---|---|---|
| adj gap, highest third (69 dates) | 0.27 to 1.16 | +44.3 | +1.6 | 39/69 |
| adj gap, middle third (71 dates) | -0.10 to 0.26 | +46.3 | +8.8 | 51/71 |
| adj gap, lowest third (69 dates) | -1.10 to -0.10 | +32.9 | +6.0 | 44/69 |
| premium over the EPP floor, %, highest third (69 dates) | 30.00 to 48.80 | +30.0 | +0.8 | 36/69 |
| premium over the EPP floor, %, middle third (71 dates) | 19.30 to 29.90 | +43.0 | +3.9 | 44/71 |
| premium over the EPP floor, %, lowest third (69 dates) | 0.00 to 19.30 | +56.6 | +18.5 | 54/69 |

Rank correlation with the two-year return (against SPY in brackets): Ratio B -0.72 (-0.25), premium over the EPP floor -0.75 (-0.40), adj gap +0.41 (-0.01), price alone -0.08 (-0.08).

## What the series suggests (hypotheses)

- **The classes separated absolute returns, not returns against SPY.** CHEAP returned a median +43.6% over two years, FAIR +25.4%, RICH +27.3%; against SPY all three sit between
  +5.2 and +6.7 points. 159 of 177 CHEAP calls met their expectation, but only 8 of 25 RICH ones did.
- **The two RICH stretches went opposite ways.** The 15 RICH dates of February to May 2011 returned a median +17.9% (-0.8 points against SPY), while the 9 CHEAP dates in the same stretch returned +30.3% (+11.9).
  All 10 RICH dates from November 2013 beat SPY (median +33.9%, +15.4 points): there RICH was wrong every time.
- **The premium over the EPP floor again ranked best,** as in 2008-2009, and here price alone ranked nothing (-0.08), so it is not only "buy lower". The third closest to the floor (0-19% above)
  returned +56.6% and beat SPY on 54 of 69 dates; the third furthest above it (30-49%) +30.0%, 36 of 69.
- **The adj gap said nothing about beating SPY** (-0.01). Its highest third did worse against SPY (+1.6 points) than its lowest (+6.0).
- **The big swings of the next-quarter guide did not matter.** BASE fell to 0% for two weeks in February 2013 and jumped to +20% on 2013-02-22, when tax revenue moved between two quarters. The class
  stayed CHEAP, and both groups of dates went on to beat SPY.
- **The 18 CHEAP calls that failed lie between 2010-09-24 and 2012-04-20:** entries whose two years ended in 2012 to early 2014, when INTU trailed a strong market.

## Not concluded

Four years of weekly dates hold about two or three independent two-year windows of one stock. The November 2013 miss is one episode, not ten. The FY2002 exclusion alone decides 21 of the 32 dates that are not CHEAP
(README, "INTU 2010-2013"), so the RICH and FAIR results rest partly on one early judgement call. None of the above is a rule.

# 2014-2017

Computed after every model of the range was built, checked, committed and firewall-tested. The same warning holds: labels, never inputs.

## The numbers

208 weekly dates, 2014-01-10 to 2017-12-29 (`findings_tables.py --from 2014-01-01 --to 2017-12-31 --groups`); returns include dividends.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| RICH | 208 | +26.4 | +12.1 | +67.4 | +31.9 | +116.8 | +81.6 | +42.0 | -21.0 | 0/208 |
| 2014 H1 | 25 | +28.1 | +15.9 | +34.2 | +22.2 | +66.6 | +32.2 | +26.7 | -26.1 | 0/25 |
| 2014 H2 | 26 | +9.9 | +6.7 | +32.4 | +18.0 | +72.1 | +39.5 | +19.9 | -26.1 | 0/26 |
| 2015 H1 | 26 | +3.2 | +4.4 | +30.8 | +13.8 | +88.2 | +49.4 | +13.4 | -26.1 | 0/26 |
| 2015 H2 | 27 | +16.7 | +8.2 | +58.2 | +28.2 | +114.9 | +78.9 | +34.5 | -12.7 | 0/27 |
| 2016 H1 | 25 | +26.1 | +6.1 | +80.0 | +37.8 | +149.4 | +101.1 | +46.7 | -10.4 | 0/25 |
| 2016 H2 | 27 | +33.8 | +14.1 | +91.3 | +59.9 | +146.1 | +101.1 | +64.7 | -10.4 | 0/27 |
| 2017 H1 | 26 | +44.8 | +29.9 | +97.8 | +73.4 | +118.5 | +90.8 | +68.8 | -21.0 | 0/26 |
| 2017 H2 | 26 | +51.4 | +36.4 | +87.5 | +65.2 | +130.9 | +88.6 | +67.8 | -21.0 | 0/26 |
| all | 208 | +26.4 | +12.1 | +67.4 | +31.9 | +116.8 | +81.6 | +42.0 | -21.0 | 0/208 |

2-year scenario landing by class: RICH BASE 1, RICH BULL 36, RICH XBULL 171

| grouping | range | 2y total % | 2y vs SPY | dates ahead of SPY at 2y |
|---|---|---|---|---|
| adj gap, highest third (69 dates) | -1.20 to -0.43 | +73.7 | +42.4 | 69/69 |
| adj gap, middle third (70 dates) | -1.66 to -1.20 | +84.2 | +55.1 | 70/70 |
| adj gap, lowest third (69 dates) | -2.63 to -1.67 | +32.0 | +16.5 | 69/69 |
| premium over the EPP floor, %, highest third (69 dates) | 86.60 to 499.80 | +33.4 | +16.7 | 69/69 |
| premium over the EPP floor, %, middle third (70 dates) | 59.50 to 86.40 | +80.0 | +48.2 | 70/70 |
| premium over the EPP floor, %, lowest third (69 dates) | 26.00 to 59.10 | +72.4 | +50.5 | 69/69 |

Rank correlation with the two-year return (against SPY in brackets): Ratio B -0.18 (-0.27), premium over the EPP floor -0.38 (-0.42), adj gap +0.46 (+0.48), price alone +0.67 (+0.69).

| guide in force | dates | tiers | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY |
|---|---|---|---|---|---|---|
| FY2014's ranges, 2014-01-10 to 2014-08-15 | 32 | mixed | +29.5 | +18.6 | +37.7 | +23.4 |
| FY2015's lowered range, 2014-08-22 to 2015-05-15 | 39 | AVOID | +6.0 | +5.3 | +28.4 | +15.1 |
| its range with the goodwill charge, 2015-05-22 to 2015-08-14 | 13 | AVOID | +6.1 | +1.5 | +33.4 | +11.9 |
| FY2016's, 2015-08-21 to 2016-05-20 | 40 | AVOID | +23.9 | +7.5 | +69.6 | +31.2 |
| FY2016's with the gain on sales, 2016-05-26 to 2016-08-19 | 13 | AVOID | +23.4 | +8.5 | +90.9 | +56.9 |
| FY2017's, 2016-08-25 to 2017-08-18 | 52 | AVOID | +43.2 | +20.5 | +99.3 | +70.2 |
| FY2018's, 2017-08-24 to 2017-12-29 | 19 | AVOID | +43.8 | +32.7 | +73.7 | +50.0 |

## What the series suggests (hypotheses)

- **RICH was wrong on every date.** All 208 dates beat SPY over two years (median +67.4%, +31.9 points; the weakest date +19.8%), and none met the class's expectation. AVOID, 182 dates, returned
  +71.4%, more than the 26 dates with a milder tier (medians +34.7% to +36.4%).
- **The method's scenarios were far too low, not slightly.** 171 of 208 dates landed on XBULL two years later, 36 on BULL, 1 on BASE and none on BEAR.
- **The robustness block did not warn.** All seven variants agreed with the main case on 170 dates. They move one input at a time around the same GAAP earnings and the same ten-year multiple, so they cannot show that both
  have stopped describing the stock.
- **One likely cause: earnings lowered by a change in revenue timing.** The company published the cause (deferred desktop revenue) and an adjusted revenue range on 2014-08-21, and deferred revenue then grew 59.5% while revenue
  fell 8.1% (Q3 FY15). The method read the lower EPS as a higher price. This cannot be the whole story: 32 dates before it were RICH too and also beat SPY by 23.4 points, and RICH stayed wrong
  after EPS had passed its old level.
- **The other cause: a multiple measured only against its own past.** The P/E rose from about 23x to 30-41x and stayed there. A percentile rule calls such a stock RICH for as long as the old decade is in the window.
- **Within the range the order held, weakly.** The adj gap ranked the two-year return at +0.46, the premium over the EPP floor at -0.38: the least overvalued dates did better. Price alone ranked +0.67, with the sign
  reversed from 2008-2009 (-0.65): later and dearer entries did better, which is a trend, not a valuation signal.
- **The May 2015 range with the goodwill charge** (P/E 114-120x) had the weakest first year against SPY (+1.5 points), but its class would have been RICH without the charge too.

## Not concluded

Four years of weekly dates hold about two or three independent two-year windows of one stock in one long rise, so "0 of 208" is close to two or three misses, not 208. Together with 2008-2009 (CHEAP, 105 of 105 right) the
series shows a class that rarely changes on a stock that mostly rose. An adjustment for revenue-timing changes, or a shorter window (which would move 113 classes here), is a question for other tickers and a new method
version, not a correction to this archive. None of the above is a rule.

# 2018-2021

Computed after every model of the range was built, checked, committed and firewall-tested. The same warning holds: labels, never inputs.

## The numbers

209 weekly dates, 2018-01-05 to 2021-12-31 (`findings_tables.py --from 2018-01-01 --to 2021-12-31 --groups`); returns include dividends.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 12 | +75.8 | +42.1 | +25.8 | +10.6 | +60.0 | +27.8 | +49.4 | -49.1 | 11/12 |
| FAIR | 1 | +90.0 | +17.4 | +140.1 | +40.9 | +107.9 | +28.0 | +159.2 | -38.9 | 0/1 |
| RICH | 196 | +27.6 | +10.1 | +50.6 | +24.1 | +65.2 | +26.0 | +36.6 | -36.3 | 44/196 |
| 2018 H1 | 26 | +32.3 | +32.0 | +48.3 | +39.4 | +128.4 | +75.2 | +51.7 | -36.3 | 0/26 |
| 2018 H2 | 26 | +29.9 | +17.6 | +54.8 | +31.9 | +160.7 | +99.7 | +30.9 | -36.3 | 0/26 |
| 2019 H1 | 26 | +12.6 | +6.0 | +72.7 | +22.1 | +83.7 | +24.3 | +38.5 | -36.3 | 0/26 |
| 2019 H2 | 26 | +21.6 | +7.8 | +109.8 | +59.0 | +55.0 | +22.6 | +60.5 | -36.3 | 0/26 |
| 2020 H1 | 26 | +51.8 | +15.3 | +72.8 | +20.7 | +54.0 | +16.3 | +85.9 | -38.9 | 1/26 |
| 2020 H2 | 27 | +74.2 | +39.9 | +26.3 | +9.7 | +63.4 | +28.6 | +51.6 | -49.1 | 17/27 |
| 2021 H1 | 25 | +16.2 | +6.1 | +7.6 | +0.8 | +61.6 | +29.0 | +1.9 | -49.1 | 11/25 |
| 2021 H2 | 27 | -28.3 | -12.8 | -5.9 | -9.6 | +13.2 | -18.8 | -23.8 | -49.1 | 26/27 |
| all | 209 | +29.6 | +12.2 | +48.9 | +22.4 | +64.6 | +26.4 | +38.3 | -36.3 | 55/209 |

2-year scenario landing by class: CHEAP BASE 10, CHEAP BEAR 2, FAIR BULL 1, RICH BASE 31, RICH BULL 139, RICH XBULL 26

| grouping | range | 2y total % | 2y vs SPY | dates ahead of SPY at 2y |
|---|---|---|---|---|
| adj gap, highest third (69 dates) | -0.77 to 1.79 | +79.4 | +39.7 | 62/69 |
| adj gap, middle third (71 dates) | -1.14 to -0.78 | +50.5 | +20.5 | 49/71 |
| adj gap, lowest third (69 dates) | -1.86 to -1.15 | +33.9 | +11.5 | 51/69 |
| premium over the EPP floor, %, highest third (69 dates) | 115.50 to 276.10 | +1.6 | -2.0 | 29/69 |
| premium over the EPP floor, %, middle third (71 dates) | 89.60 to 115.30 | +60.8 | +30.7 | 68/71 |
| premium over the EPP floor, %, lowest third (69 dates) | 21.30 to 89.60 | +81.1 | +36.7 | 65/69 |

Rank correlation with the two-year return (against SPY in brackets): Ratio B -0.12 (-0.10), premium over the EPP floor -0.76 (-0.66), adj gap +0.44 (+0.33), price alone -0.66 (-0.75).

| guide in force | dates | class | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | ahead of SPY at 2y |
|---|---|---|---|---|---|---|---|
| FY2018's ranges, 2018-01-05 to 2018-08-17 | 33 | RICH | +32.3 | +28.0 | +47.8 | +35.9 | 33/33 |
| FY2019's, 2018-08-24 to 2019-08-16 | 52 | RICH | +17.0 | +6.3 | +71.8 | +31.2 | 52/52 |
| FY2020's, 2019-08-23 to 2020-05-01 | 37 | RICH, one FAIR | +36.9 | +14.5 | +102.1 | +50.0 | 37/37 |
| withdrawn, 2020-05-08 to 2020-08-21 | 16 | RICH | +67.5 | +27.4 | +43.3 | +10.1 | 13/16 |
| none, 2020-08-27 to 2020-11-13 | 12 | CHEAP | +75.8 | +42.1 | +25.8 | +10.6 | 11/12 |
| FY2021's before Credit Karma, 2020-11-20 to 2020-12-04 | 3 | RICH | +89.0 | +61.2 | +12.1 | -1.6 | 0/3 |
| FY2021's with it, 2020-12-11 to 2021-08-20 | 37 | RICH | +11.6 | +3.8 | +3.8 | -1.7 | 15/37 |
| FY2022's, 2021-08-26 to 2021-11-12 | 12 | RICH | -28.6 | -12.9 | -5.0 | -6.5 | 1/12 |
| FY2022's with Mailchimp, 2021-11-19 to 2021-12-31 | 7 | RICH | -39.1 | -25.5 | -10.4 | -14.5 | 0/7 |

## What the series suggests (hypotheses)

- **RICH was wrong until the summer of 2020, then mostly right.** Of the 137 RICH dates to 2020-08-21, one met its expectation (median two-year return +68.7%, +32.6 points against SPY). Of the 59 from
  2020-11-20, 43 did (-0.9%, -4.8 points). The label was the same throughout, so it gave no hint of the change.
- **How far the price stood above the EPP floor did tell the two apart.** Above a premium of 115% (70 dates) the median two-year return was +1.9%, 1.9 points behind SPY; below it (139 dates) +67.6%, 32.3 points ahead, 132 of
  139 ahead. The rank correlation, -0.76, is the best of the four measures, as in 2008-2009 and 2010-2013. But almost all the low premiums lie before November 2020 and most of the high ones after it, so
  this is close to one comparison of two periods. Within each period the link against SPY is weak (-0.35 and -0.33).
- **The 12 CHEAP calls came out right for the wrong reason.** 11 of 12 met their expectation (median +25.8% over two years, +10.6 points). They exist only because the July 2020 quarter's +82.7%, moved tax revenue, stood in
  for missing guidance (README, "INTU 2018-2021"); on the full year's growth all 12 are RICH. The market was rising: the 8 RICH dates of July and August 2020 before them did better (+48.1%, +19.3 points). This is no evidence
  for the no-guide rule.
- **The acquisition-year guides were the weakest entries.** The seven dates from 2021-11-19, at 88-98x a GAAP range lowered by Mailchimp's costs and with BASE at +74.7% a year, lost a median 39.1% in a year.
- **The adj gap ranked the return at +0.44** over the whole range, but after November 2020 it did not rank it at all against SPY (-0.16).
- **Landings:** 139 of the 196 RICH dates landed on BULL, 31 on BASE, 26 on XBULL and none on BEAR, whose -50.7% a year rests on FY2015 alone.

## Not concluded

Four years of weekly dates hold about two or three independent two-year windows of one stock, and the turn in the results is one episode (every two-year window that opens after November 2020 runs through 2022), not a proof of any threshold.
The 115% line was read off these outcomes and has to be tested on other tickers before it means anything. The twelve CHEAP dates should be left out of any test of the CHEAP class. None of the above is a rule.

# 2022-2026

Computed after every model of the range was built, checked, committed and firewall-tested. The same warning holds: labels, never inputs. Prices to the close of 2026-12-23.

## The numbers

259 weekly dates, 2022-01-07 to 2026-12-18 (`findings_tables.py --from 2022-01-01 --to 2026-12-31 --groups`); returns include dividends. **Two years are complete only for the 155 dates to 2024-12-20, one year for the 207
to 2025-12-19:** no CHEAP date has a full two-year window yet.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 81 | -47.7 | -64.3 | n/a | n/a | n/a | n/a | -53.5 | -44.5 | 0/0 |
| FAIR | 43 | -3.1 | -19.0 | -49.2 | -79.0 | +82.4 | +28.2 | -42.3 | -68.4 | 0/20 |
| RICH | 135 | +19.5 | +3.1 | +37.3 | -1.3 | +14.6 | -27.9 | +29.2 | -23.0 | 47/135 |
| 2022 H1 | 25 | -6.8 | -1.5 | +39.0 | +15.3 | +30.8 | +0.6 | +15.3 | -30.1 | 0/25 |
| 2022 H2 | 27 | +29.9 | +11.3 | +62.1 | +6.0 | +70.0 | -6.9 | +49.1 | -16.4 | 0/27 |
| 2023 H1 | 26 | +48.9 | +20.4 | +49.2 | +1.6 | -3.8 | -79.4 | +46.1 | -21.3 | 0/26 |
| 2023 H2 | 26 | +22.2 | -9.8 | +27.5 | -25.8 | -38.6 | -110.6 | +26.1 | -23.0 | 14/26 |
| 2024 H1 | 26 | -2.5 | -13.2 | -35.6 | -77.6 | n/a | n/a | -0.3 | -55.6 | 26/26 |
| 2024 H2 | 26 | +7.8 | -8.8 | -49.6 | -86.3 | n/a | n/a | -28.2 | -68.4 | 7/25 |
| 2025 H1 | 26 | -31.5 | -52.4 | n/a | n/a | n/a | n/a | -45.5 | -68.4 | 0/0 |
| 2025 H2 | 26 | -55.9 | -66.9 | n/a | n/a | n/a | n/a | -56.4 | -63.1 | 0/0 |
| 2026 H1 | 26 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -40.3 | 0/0 |
| 2026 H2 | 25 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -24.3 | 0/0 |
| all | 259 | +6.6 | -9.1 | +33.5 | -4.8 | +15.1 | -27.1 | +3.5 | -30.1 | 47/155 |

(Averages, drawdowns and three-year figures cover the days so far where a window is still open.)

2-year scenario landing by class (155 dates): FAIR BEAR 18, FAIR BULL 2, RICH BASE 25, RICH BEAR 13, RICH BULL 97

| grouping | range | 2y total % | 2y vs SPY | dates ahead of SPY at 2y |
|---|---|---|---|---|
| adj gap, highest third (51 dates) | -0.71 to 0.62 | +24.5 | -21.1 | 23/51 |
| adj gap, middle third (53 dates) | -1.04 to -0.74 | +36.8 | -17.3 | 20/53 |
| adj gap, lowest third (51 dates) | -1.60 to -1.04 | +40.9 | -2.4 | 25/51 |
| premium over the EPP floor, %, highest third (51 dates) | 121.60 to 196.90 | +32.7 | +2.3 | 31/51 |
| premium over the EPP floor, %, middle third (53 dates) | 101.40 to 121.60 | +48.9 | -1.3 | 26/53 |
| premium over the EPP floor, %, lowest third (51 dates) | 53.10 to 101.10 | -42.1 | -75.9 | 11/51 |

Rank correlation with the two-year return (against SPY in brackets): Ratio B +0.12 (+0.09), premium over the EPP floor +0.19 (+0.39), adj gap -0.16 (+0.07), price alone -0.90 (-0.79).

| guide in force | dates | class | 1y total % | 1y vs SPY | ahead of SPY at 1y | 2y total % | 2y vs SPY | ahead of SPY at 2y |
|---|---|---|---|---|---|---|---|---|
| FY2022's with Mailchimp, 2022-01-07 to 2022-05-20 | 20 | RICH 18, FAIR 2 | -10.8 | -2.8 | 8/20 | +35.8 | +16.9 | 20/20 |
| FY2022's with the settlement, 2022-05-26 to 2022-08-19 | 13 | RICH | +10.9 | +0.2 | 7/13 | +50.5 | +8.7 | 13/13 |
| FY2023's, 2022-08-25 to 2023-08-18 | 52 | RICH | +43.5 | +18.6 | 52/52 | +55.3 | +5.2 | 35/52 |
| FY2024's, 2023-08-25 to 2024-08-16 | 52 | RICH | +13.2 | -11.1 | 11/52 | -28.1 | -59.9 | 0/52 |
| FY2025's, 2024-08-23 to 2025-08-15 | 52 | FAIR 41, CHEAP 11 | -23.2 | -39.4 | 0/52 | -49.5 (18 dates) | -79.9 | 0/18 |
| FY2026's to the February print, 2025-08-22 to 2026-02-20 | 27 | CHEAP | -51.1 (18 dates) | -65.7 | 0/18 | n/a | n/a | n/a |
| FY2026's after it, 2026-02-27 to 2026-08-21 | 26 | CHEAP | n/a | n/a | n/a | n/a | n/a | n/a |
| FY2027's, 2026-08-27 to 2026-12-18 | 17 | CHEAP | n/a | n/a | n/a | n/a | n/a | n/a |

## What the series suggests (hypotheses)

- **The labels turned friendly just before the largest fall of the series.** RICH gave way to FAIR on 2024-08-23 and to CHEAP in 2025. None of the 52 dates from 2024-08-23 to 2025-08-15 beat SPY over one year, and none of the 29 CHEAP
  dates with a full year did (median -47.7%, -64.3 points). The 30 CHEAP dates of 2025 stand a median 57% below their entry price on 2026-12-23, the 51 of 2026 a median 18% below.
- **The robustness block did not warn.** All eight variants agree on 60 of the 81 CHEAP dates and seven on 19 more: they move one input at a time around the same ten-year multiple, the mirror of 2014-2017, when the same block
  agreed on RICH.
- **What failed is the old multiple, not the earnings.** GAAP EPS rose from $10.43 (FY2024) to $16.46 (FY2026), above every range given for FY2025 and FY2026, while the price fell from $716.74 (2025-08-15) to $277.76, from 54x
  to 13.7x. (The first cut came on 2026-11-19: FY2027's revenue range, for Credit Karma; its EPS range stood.)
  The scenarios read the P/E's own past (median 43.6x) as what it returns to. BEAR's multiple, 27.9x, is twice the market's.
- **FAIR was partly made by the window** (README, "INTU 2022-2026"): with FY2015's fall kept one more year, 43 of the 52 dates to 2025-08-15 would have been RICH, which so far would have been the better label.
- **The premium over the EPP floor failed here for the first time.** It had the right sign in all four earlier ranges; it now has the wrong one (+0.19, +0.39 against SPY), because the least dear dates by this measure came last,
  before the fall. Price alone ranks -0.90, which again is mostly one turn in time.
- **RICH was wrong to the summer of 2023, then right.** None of the 83 RICH dates to 2023-08-18 met its expectation; 47 of the 52 from 2023-08-25 did.
- **The company's non-GAAP ranges would have been worse, not better.** They move 167 dates, every one to a cheaper class, 70 of them from RICH to CHEAP before the fall.
- **GENAI was named by the company from September 2023** and stayed text only. In hindsight the watch-list line raised the question long before the fall; whether AI fear caused the fall is not shown here. The rule that keeps it from moving a class was made without outcomes,
  and one stock is no ground to change it.

## Not concluded

The fall is one episode, and the CHEAP dates are close to one observation that is not finished: no two-year window of theirs has closed. They may still come right. None of the above is a rule.

# Across 2008-2026

The whole series: 990 weekly dates, 2008-01-04 to 2026-12-18, 886 of them with a full two years (to 2024-12-20). Tables from `python3 retro/tools/all_years_summary.py INTU --tables`; `--check` proves they match the archive.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 294 | 275 (94%) | 85% | +45.1% | +18.6 | 77% |
| FAIR | 28 | 6 (21%) | 35% | -44.0% | -77.0 | 36% |
| RICH | 564 | 99 (18%) | 15% | +46.8% | +19.9 | 78% |
| All | 886 | 380 (43%) |  | +44.8% | +18.6 | 76% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 21.58-31.94 | 53/0/0 | +31.1% | +42.8 | 25 | 53 of 53 |
| 2009 | 22.65-30.94 | 52/0/0 | +81.3% | +47.5 | 52 | 52 of 52 |
| 2010 | 29.39-49.79 | 47/5/0 | +56.3% | +29.6 | 40 | 51 of 52 |
| 2011 | 42.39-55.56 | 36/1/15 | +33.5% | -4.8 | 27 | 36 of 52 |
| 2012 | 53.12-61.44 | 52/0/0 | +41.7% | -3.7 | 44 | 44 of 52 |
| 2013 | 57.50-76.32 | 42/1/10 | +48.0% | +17.4 | 48 | 42 of 53 |
| 2014 | 71.45-94.19 | 0/0/51 | +33.8% | +20.2 | 28 | 0 of 51 |
| 2015 | 85.13-106.77 | 0/0/53 | +35.8% | +17.0 | 33 | 0 of 53 |
| 2016 | 91.49-117.31 | 0/0/52 | +87.0% | +54.4 | 52 | 0 of 52 |
| 2017 | 115.99-159.65 | 0/0/52 | +91.5% | +69.4 | 52 | 0 of 52 |
| 2018 | 157.06-227.54 | 0/0/52 | +50.8% | +34.2 | 50 | 0 of 52 |
| 2019 | 196.00-288.36 | 0/0/52 | +86.8% | +37.8 | 52 | 0 of 52 |
| 2020 | 201.84-381.16 | 12/1/40 | +43.7% | +13.6 | 34 | 18 of 53 |
| 2021 | 361.23-692.34 | 0/0/52 | -1.9% | -5.8 | 0 | 37 of 52 |
| 2022 | 361.19-567.56 | 0/2/50 | +50.1% | +8.8 | 44 | 0 of 52 |
| 2023 | 386.52-625.03 | 0/0/52 | +43.6% | -2.8 | 36 | 14 of 52 |
| 2024 | 573.90-687.87 | 0/18/33 | -44.5% | -79.9 | 0 | 33 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 313 | +43.7% | +17.9 | 74% |
| tier ACCUMULATE | 38 | +28.9% | +13.4 | 82% |
| tier WATCHLIST | 32 | +23.6% | +10.2 | 75% |
| tier AVOID | 503 | +52.4% | +21.3 | 77% |
| price below the EPP floor | 39 | +100.4% | +55.9 | 100% |
| price above the EPP floor | 847 | +43.5% | +17.5 | 75% |
| CHEAP on the highest EPS of the history | 294 | +45.1% | +18.6 | 77% |
| label holds in every robustness variant | 669 | +48.2% | +22.4 | 79% |
| label changes in some variant | 217 | +38.5% | +11.9 | 68% |

Rank correlation with the two-year return over all 886 dates, and the years (of 17) in which each measure had the right sign within the year: premium over the EPP floor -0.33 (16), entry price -0.27 (14), P/E percentile
-0.23 (16), proxy composite +0.15 (7), adj gap +0.10 (11), Ratio B -0.02 (15).

## What nineteen years suggest (hypotheses)

- **The labels added little.** 380 of 886 calls were right (43%). CHEAP held on 94% of its dates, where calling every date CHEAP would have held on 85%; RICH on 18% against 15%. CHEAP and RICH dates returned about the same
  over two years (+45.1% and +46.8%), and AVOID, 503 dates, did better (+52.4%) than BUY (+43.7%).
- **The class followed the ten-year window, not the outlook.** Mostly CHEAP to October 2013 (with RICH dates in 2010 and 2011), RICH almost throughout from then to August 2024 while the multiple climbed from about 23x to as much as 98x, and
  CHEAP from 2025, once those multiples filled the window. It called the stock dear while it rose about ninefold, and cheap through a fall of more than half.
- **The premium over the EPP floor ordered entries within a year in 16 of 17 years,** better than the class, the adj gap or the composite. It failed in 2024, the year before the fall. Part of this is only "buy lower": the entry
  price did it in 14.
- **Below the floor is the open test.** The only scored dates below it, 39 in 2008 and 2009, all beat SPY (median +100.4%). 48 dates since 2026-01-16 are below it too, and none has a full year yet. In 2008-2009 the whole market
  had fallen and the stock traded at 15-23x; this time it fell from 54x to 14x while the market rose. The two cases are not alike, and the old ones say little about the new.
- **GAAP EPS is where the method and the market part.** Share-based pay and acquired amortization grew until non-GAAP EPS was nearly twice GAAP (fiscal 2023: $14.40 against $8.42). Using it would have made the series cheaper
  throughout, which would have helped before 2024 and hurt after.
- **For the live model:** treat a CHEAP label that rests on the stock's own old multiple as a question, not an answer, when that multiple is above 30x and the guide is below the decade's median growth, as here
  (+6.0% to +6.5% against 13.9%). To be tested on other tickers first.

## Not concluded

Nineteen years of one stock hold about nine independent two-year windows, most of them in one long rise. None of the above is a rule, and nothing here enters the INTU models or any other ticker's.
