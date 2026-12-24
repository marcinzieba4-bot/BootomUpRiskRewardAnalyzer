# INTU retrospective, 2008-2013: findings (HINDSIGHT)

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
