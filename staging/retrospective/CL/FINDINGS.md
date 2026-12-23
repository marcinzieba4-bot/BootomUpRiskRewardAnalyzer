# CL retrospective findings (hindsight)

Five batches: 2008-2009 (105 dates, first), 2010-2013 (209 dates, from "2010-2013" on), 2014-2017 (208 dates, from "2014-2017" on), 2018-2021 (209 dates, from "2018-2021" on) and 2022-2026 (259 dates, from "2022-2026" on). "Across 2008-2026" closes the file. Each was scored after its own build was pushed.

Patterns seen in `outcome.json` for the 105 CL weekly dates from 2008-01-04 to 2009-12-31, all Colgate-Palmolive Company (NYSE: CL). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time build,
validation outputs, README section and firewall result were committed and pushed (499b83522, 33a134e06, 8ca9475a2), on 2026-12-23. Every date has
its 6-month, 1-, 2- and 3-year horizons. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle
or beat the benchmark (SPY). Tables: `retro/generators/cl/findings_tables.py`.

## What stands out

- **72 of 105 calls held, but the class says little here:** it is CHEAP and BUY on every date, so 72 of 105 is also what "always CHEAP" would score. It
  separates no good date from a bad one.
- **Cheap against its history was not cheap against the hurdle.** Only 18 dates earned 15% a year over two years; the median return was +21.9% (about 10% a
  year), and one date lost money (2008-09-12, -1.5%). Three years on, 33 of 105 cleared the hurdle.
- **The two ways a call can hold never overlapped much.** From January to September 2008 all 39 dates held by beating SPY (by 6 to 37 points) and none cleared the
  hurdle (-1.5% to +25.9%). Of the 18 that cleared it, 17 lagged SPY, by up to 53 points: a defensive stock bought at the market's low.
- **The distance to the EPP floor separates the absolute returns.** The 21 dates at least 10% below the floor (2008-10-10 to 2009-05-29) returned +22.0% to +45.2%,
  median +40.9%, and 17 cleared the hurdle. Of the other 84, one did. All 12 dates at least 16% below it cleared.

  | Price against the EPP floor | Dates | Median 2-yr return | Range | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|---|
  | 10% or more below | 21 | +40.9% | +22.0% to +45.2% | 17 | 1 |
  | up to 10% below | 22 | +28.6% | +21.9% to +34.4% | 1 | 6 |
  | up to 10% above | 27 | +21.4% | +10.9% to +28.5% | 0 | 20 |
  | 10% or more above | 35 | +10.6% | -1.5% to +17.7% | 0 | 28 |

- **The 33 misses** lie between 2008-10-03 and 2009-12-18. They returned +6.2% to +31.3%: gains, but under the hurdle and behind a rebounding SPY.
- **The volume signal did not warn or help:** volume scored BEAR from the Q3 2008 print to the end, over the best and the weakest entries alike.

**A testable use for the live model** (a hypothesis from one ticker and one recession; the two-year windows overlap, so these are far fewer than 105
independent observations, and the 10% line was drawn after seeing the outcomes): for a stable compounder, read CHEAP as a relative, defensive call unless the
price is also well below the EPP floor. Test it on other tickers and periods before relying on it.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +13.8% | -1.5% to +44.1% | 2 | 41 | +6.7% | 42 |
| FY07E $3.00 (FY06's, guided in words) (2008-01-04 to 2008-01-25) | 4 | +9.3% | +6.3% to +13.7% | 0 | 4 | -7.9% | 4 |
| FY08E $3.38 (FY07's, guided in words) (2008-02-01 to 2008-12-26) | 48 | +14.7% | -1.5% to +44.1% | 2 | 37 | +7.2% | 38 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | +9.3% | +6.3% to +13.7% | 0 | 4 | -7.9% | 4 |
| latest print Q4 2007 (2008-02-01 to 2008-04-25) | 13 | +13.0% | +10.2% to +16.9% | 0 | 13 | -3.7% | 13 |
| latest print Q1 2008 (2008-05-01 to 2008-07-25) | 13 | +19.0% | +9.7% to +25.9% | 0 | 13 | +9.4% | 13 |
| latest print Q2 2008 (2008-07-30 to 2008-10-24) | 13 | +6.2% | -1.5% to +44.1% | 1 | 10 | +6.2% | 10 |
| latest print Q3 2008 (2008-10-31 to 2008-12-26) | 9 | +29.4% | +23.8% to +38.4% | 1 | 1 | +28.0% | 2 |

Three years: 7 of 52 cleared the hurdle, 49 beat SPY; +5.2% to +73.9%. One year: -23.9% to +44.6%. Two-year excess over SPY: -25.6 to +37.1 points.
Worst drawdown within two years: -32.4% to -20.6%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +26.4% | +8.8% to +45.2% | 16 | 14 | +12.0% | 30 |
| FY08E $3.38 (FY07's, guided in words) (2009-01-02 to 2009-01-23) | 4 | +29.1% | +21.4% to +34.4% | 1 | 0 | +25.6% | 1 |
| FY09E $3.87 (FY08's, guided in words) (2009-01-30 to 2009-12-31) | 49 | +24.7% | +8.8% to +45.2% | 15 | 14 | +11.1% | 29 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +29.1% | +21.4% to +34.4% | 1 | 0 | +25.6% | 1 |
| latest print Q4 2008 (2009-01-30 to 2009-04-24) | 13 | +40.9% | +22.0% to +45.2% | 10 | 0 | +32.2% | 10 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +29.8% | +22.2% to +43.9% | 5 | 0 | +12.1% | 5 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +23.8% | +20.1% to +30.4% | 0 | 12 | +8.1% | 12 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +14.7% | +8.8% to +21.5% | 0 | 2 | +2.7% | 2 |

Three years: 26 of 53 cleared the hurdle, 32 beat SPY; +34.2% to +77.6%. One year: -6.1% to +53.4%. Two-year excess over SPY: -53.5 to +10.5 points.
Worst drawdown within two years: -20.6% to -14.1%.

Landing after two years, by nearest scenario price: BASE 53, BEAR 52, never BULL or XBULL. The scenarios' multiples come from a window that still held the late
1990s, and the multiple did not go back there.

`profile_drift`: DURABLE on every date and today; the risk score is 2 then and 1 in today's profile.

# 2010-2013

Patterns in `outcome.json` for the 209 weekly dates from 2010-01-08 to 2013-12-31, **labels and hypotheses** like those above. Scored after the build, the README
part and the firewall result were pushed (f2ee34722 and the two commits after it), on 2026-12-23. Every date has its 6-month, 1-, 2- and 3-year horizons.
CHEAP should clear the +32.2% two-year hurdle or beat SPY; RICH should miss the hurdle and lag SPY.

## What stands out in 2010-2013

- **145 of 209 calls held,** against 131 for "always CHEAP" and 90 for "always RICH", so the class added a little. CHEAP held on 79 of 93, RICH on 64 of
  110, FAIR on 2 of 6.
- **CHEAP did better than RICH in both ways that matter:** median +43.3% against +28.0%, and +6.4 against -12.0 points versus SPY. No date lost money over two years.
- **RICH with tier BUY was wrong every time.** All 27 such dates (May to October 2011, March to June 2012) cleared the hurdle (+33.5% to +47.9%). There the margin signals or
  the growth of the quarter made the class RICH while the multiple stayed below or near its median. RICH with a lower tier held on 64 of 83.
- **The tier ranked the outcomes in order:** BUY +41.3%, ACCUMULATE +37.8% (8 dates), WATCHLIST +27.2%, AVOID +16.0%. All 32 AVOID dates missed the hurdle and
  lagged SPY.
- **The distance to the EPP floor ranked them too,** as in 2008-2009:

  | Price against the EPP floor | Dates | Median 2-yr return | Range | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|---|
  | below | 49 | +46.4% | +31.7% to +58.0% | 48 | 47 |
  | up to 10% above | 64 | +37.1% | +15.8% to +55.1% | 40 | 35 |
  | 10% to 20% above | 21 | +39.7% | +15.4% to +47.3% | 16 | 4 |
  | 20% to 30% above | 62 | +26.9% | +8.5% to +41.5% | 15 | 0 |
  | 30% or more above | 13 | +6.0% | +2.6% to +19.8% | 0 | 0 |

- **The 64 misses:** 14 CHEAP (13 of them January to April 2010, +15% to +21% behind a rebounding SPY), 46 RICH that cleared the hurdle, 4 FAIR.

**A testable use for the live model** (one ticker, one rising market, overlapping two-year windows, lines drawn after the outcomes): when the class says RICH but
the tier says BUY, trust the multiple, not the weak-quarter signals; and treat 20% or more above the EPP floor as a reason to wait. Test both on other tickers
and periods before relying on them.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-10) | 49 | +31.8% | +15.4% to +51.0% | 23 | 34 | +15.7% | 35 |
| class FAIR, legacy tier BUY (2010-12-17 to 2010-12-31) | 3 | +36.4% | +35.3% to +36.9% | 3 | 3 | +25.1% | 0 |
| FY09E $3.87 (FY08's, guided in words) (2010-01-08 to 2010-01-22) | 3 | +15.8% | +15.4% to +16.0% | 0 | 0 | +6.4% | 0 |
| FY10E $4.37 (FY09's, guided in words) (2010-01-29 to 2010-12-31) | 49 | +32.4% | +16.1% to +51.0% | 26 | 37 | +17.4% | 35 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +15.8% | +15.4% to +16.0% | 0 | 0 | +6.4% | 0 |
| latest print Q4 2009 (2010-01-29 to 2010-04-23) | 13 | +19.5% | +16.1% to +22.8% | 0 | 3 | +5.7% | 3 |
| latest print Q1 2010 (2010-04-30 to 2010-07-23) | 13 | +31.5% | +23.0% to +37.5% | 3 | 11 | +14.0% | 12 |
| latest print Q2 2010 (2010-07-30 to 2010-10-22) | 13 | +45.4% | +41.9% to +51.0% | 13 | 13 | +26.5% | 13 |
| latest print Q3 2010 (2010-10-29 to 2010-12-31) | 10 | +42.1% | +35.3% to +45.5% | 10 | 10 | +27.3% | 7 |

Three years: 33 of 52 cleared the hurdle, 43 beat SPY; +38.7% to +80.6%. One year: -6.8% to +25.2%. Two-year excess over SPY: -10.2 to +25.3 points.
Worst drawdown within two years: -14.1% to -10.0%.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 34 | +48.7% | +41.4% to +58.0% | 34 | 29 | +31.2% | 34 |
| class RICH, legacy tier BUY (2011-05-13 to 2011-10-21) | 16 | +38.3% | +33.5% to +47.9% | 16 | 7 | +25.4% | 0 |
| class FAIR, legacy tier BUY (2011-05-27 to 2011-06-24) | 2 | +48.4% | +37.1% to +48.4% | 2 | 2 | +29.1% | 1 |
| FY10E $4.37 (FY09's, guided in words) (2011-01-07 to 2011-01-21) | 3 | +43.3% | +41.4% to +43.8% | 3 | 3 | +29.2% | 3 |
| FY11E $4.84 (FY10's, guided in words) (2011-01-28 to 2011-12-30) | 49 | +47.4% | +33.5% to +58.0% | 49 | 35 | +30.0% | 32 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +43.3% | +41.4% to +43.8% | 3 | 3 | +29.2% | 3 |
| latest print Q4 2010 (2011-01-28 to 2011-04-21) | 13 | +50.7% | +43.3% to +54.5% | 13 | 13 | +32.0% | 13 |
| latest print Q1 2011 (2011-04-29 to 2011-07-22) | 13 | +44.7% | +36.5% to +48.4% | 13 | 13 | +26.8% | 5 |
| latest print Q2 2011 (2011-07-29 to 2011-10-21) | 13 | +38.7% | +33.5% to +50.9% | 13 | 3 | +27.8% | 4 |
| latest print Q3 2011 (2011-10-28 to 2011-12-30) | 10 | +50.7% | +44.3% to +58.0% | 10 | 6 | +30.3% | 10 |

Three years: 48 of 52 cleared the hurdle, 30 beat SPY; +47.5% to +77.0%. One year: +13.4% to +29.9%. Two-year excess over SPY: -14.6 to +35.2 points.
Worst drawdown within two years: -10.4% to -10.0%.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-03-09) | 10 | +40.7% | +37.1% to +51.9% | 10 | 7 | +32.9% | 10 |
| class FAIR, legacy tier BUY (2012-03-16 to 2012-03-16) | 1 | +40.2% | +40.2% to +40.2% | 1 | 1 | +29.0% | 1 |
| class RICH, legacy tier BUY (2012-03-23 to 2012-06-01) | 11 | +40.4% | +36.1% to +47.3% | 11 | 3 | +25.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2012-06-08 to 2012-09-14) | 6 | +38.9% | +29.5% to +42.2% | 5 | 0 | +24.9% | 1 |
| class RICH, legacy tier WATCHLIST (2012-07-06 to 2012-12-28) | 24 | +31.2% | +23.4% to +41.5% | 10 | 0 | +21.7% | 14 |
| FY11E $4.84 (FY10's, guided in words) (2012-01-06 to 2012-01-20) | 3 | +50.5% | +48.5% to +51.9% | 3 | 3 | +35.2% | 3 |
| FY12E $5.03 (FY11's, guided in words) (2012-01-27 to 2012-12-28) | 49 | +36.9% | +23.4% to +47.3% | 34 | 8 | +24.9% | 23 |
| latest print Q3 2011 (2012-01-06 to 2012-01-20) | 3 | +50.5% | +48.5% to +51.9% | 3 | 3 | +35.2% | 3 |
| latest print Q4 2011 (2012-01-27 to 2012-04-20) | 13 | +39.9% | +36.1% to +43.2% | 13 | 7 | +29.8% | 8 |
| latest print Q1 2012 (2012-04-27 to 2012-07-20) | 13 | +40.4% | +36.6% to +47.3% | 13 | 1 | +25.1% | 0 |
| latest print Q2 2012 (2012-07-27 to 2012-10-19) | 13 | +27.1% | +23.4% to +31.2% | 0 | 0 | +21.2% | 13 |
| latest print Q3 2012 (2012-10-26 to 2012-12-28) | 10 | +33.7% | +31.1% to +41.5% | 8 | 0 | +24.4% | 2 |

Three years: 12 of 52 cleared the hurdle, 2 beat SPY; +23.5% to +64.3%. One year: +11.1% to +28.2%. Two-year excess over SPY: -21.2 to +6.4 points.
Worst drawdown within two years: -10.4%.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2013-01-04 to 2013-10-04) | 19 | +18.9% | +9.0% to +33.3% | 3 | 0 | +16.5% | 16 |
| class RICH, legacy tier AVOID (2013-01-18 to 2013-12-31) | 32 | +16.0% | +2.6% to +32.0% | 0 | 0 | +11.5% | 32 |
| class RICH, legacy tier ACCUMULATE (2013-02-08 to 2013-06-21) | 2 | +32.9% | +22.8% to +32.9% | 1 | 0 | +22.5% | 1 |
| FY12E $5.03 (FY11's, guided in words) (2013-01-04 to 2013-01-25) | 4 | +33.1% | +27.0% to +33.3% | 2 | 0 | +22.2% | 2 |
| FY13E $5.36 (FY12's, guided in words) (2013-02-01 to 2013-04-19) | 12 | +27.2% | +19.8% to +32.9% | 2 | 0 | +17.3% | 10 |
| FY13E $5.6816 (the Q1 2013 release's $5.6548-5.7084) (2013-04-26 to 2013-05-10) | 3 | +17.7% | +16.4% to +21.0% | 0 | 0 | +12.1% | 3 |
| FY13E $2.8408 (the Q1 2013 release's $2.8274-2.8542) (2013-05-17 to 2013-07-19) | 10 | +18.9% | +15.2% to +22.8% | 0 | 0 | +15.1% | 10 |
| FY13E $2.8140 (the Q2 2013 release's $2.8006-2.8274) (2013-07-26 to 2013-10-18) | 13 | +13.2% | +8.5% to +18.8% | 0 | 0 | +12.6% | 13 |
| FY13E $2.8140 (the Q3 2013 release's $2.8006-2.8274) (2013-10-25 to 2013-12-31) | 11 | +5.9% | +2.6% to +13.0% | 0 | 0 | +3.0% | 11 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +33.1% | +27.0% to +33.3% | 2 | 0 | +22.2% | 2 |
| latest print Q4 2012 (2013-02-01 to 2013-04-19) | 12 | +27.2% | +19.8% to +32.9% | 2 | 0 | +17.3% | 10 |
| latest print Q1 2013 (2013-04-26 to 2013-07-19) | 13 | +17.7% | +15.2% to +22.8% | 0 | 0 | +14.6% | 13 |
| latest print Q2 2013 (2013-07-26 to 2013-10-18) | 13 | +13.2% | +8.5% to +18.8% | 0 | 0 | +12.6% | 13 |
| latest print Q3 2013 (2013-10-25 to 2013-12-31) | 11 | +5.9% | +2.6% to +13.0% | 0 | 0 | +3.0% | 11 |

Three years: 0 of 53 cleared the hurdle, 1 beat SPY; +5.8% to +37.4%. One year: +3.7% to +24.0%. Two-year excess over SPY: -18.8 to -6.9 points.
Worst drawdown within two years: -15.5% to -9.6%.

Landing after two years, by nearest scenario price: BASE 104, BULL 100, XBULL 3, BEAR 2.

`profile_drift`: DURABLE on every date and today; the risk score is 2 then and 1 in today's profile.

# 2014-2017

Patterns in `outcome.json` for the 208 weekly dates from 2014-01-10 to 2017-12-29, **labels and hypotheses** like those above. Scored after the build, the README
part and the firewall result were pushed (the three commits up to 0bffc3fb1), on 2026-12-23. Every date has its 6-month, 1-, 2- and 3-year horizons.
RICH should miss the +32.2% two-year hurdle and lag SPY.

## What stands out in 2014-2017

- **184 of 208 calls held,** but the class is RICH on every date, so "always RICH" scores the same 184. It cannot tell one date from another here.
- **RICH was right about the hurdle every time:** no date earned 15% a year over two years (best +25.8%) or over three. The median two-year return was +5.7%,
  17.1 points behind SPY; 66 dates lost money or broke even. No date beat SPY over three years.
- **The 24 misses** beat SPY by 7.4 points at most, 23 of them in 2014 and one in 2015, with SPY itself slow in 2015 and early 2016.
- **The tier ranked the outcomes again:** the 13 WATCHLIST dates returned a median +21.1%, the 195 AVOID dates +4.9%.
- **So did the distance to the EPP floor,** as in both earlier batches:

  | Price against the EPP floor | Dates | Median 2-yr return | Range | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|---|
  | 17% to 20% above | 4 | +21.4% | +20.4% to +25.8% | 0 | 0 |
  | 20% to 30% above | 52 | +15.8% | +0.1% to +24.7% | 0 | 14 |
  | 30% to 40% above | 79 | +9.1% | -8.7% to +18.0% | 0 | 10 |
  | 40% or more above | 73 | -2.7% | -11.7% to +8.7% | 0 | 0 |

- **So did the P/E percentile, more weakly:** the lowest third of the dates (73rd to 91st) returned a median +14.4%, the highest (97th to 100th) -2.2%.
- **The good margins of 2016 did not help the buyer.** The three prints with the gross margin up 110 to 192bp (Q1-Q3 2016) led to medians of -6.9%, -5.4% and
  -2.3%: the price already held them, at 23 to 27 times earnings that did not grow.
- **"RICH with tier BUY", the 2010-2013 pattern, did not occur,** so this batch does not test it. "20% or more above the floor is a reason to wait" held: 204 dates, none
  cleared the hurdle.

**A testable use for the live model** (one ticker, overlapping two-year windows, lines drawn after the outcomes): when a stable consumer company trades 40% or more
above its EPP floor on flat earnings, do not buy for total return; if it is already held, that is the zone to trim. Test it on other tickers and periods before relying on it.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 47 | +11.0% | -2.4% to +20.2% | 0 | 19 | +3.1% | 28 |
| class RICH, legacy tier WATCHLIST (2014-08-01 to 2014-10-17) | 4 | +21.2% | +17.3% to +22.2% | 0 | 4 | +7.1% | 0 |
| FY13E $2.8140 (the Q3 2013 release's $2.8006-2.8274) (2014-01-10 to 2014-01-24) | 3 | +2.4% | +0.6% to +8.3% | 0 | 0 | +3.5% | 3 |
| FY14E $2.84 (FY13's, guided in words) (2014-01-31 to 2014-04-17) | 12 | +13.6% | +9.5% to +15.6% | 0 | 8 | +5.4% | 4 |
| FY14E $2.9678 (the Q1 2014 release's $2.9536-2.9820) (2014-04-25 to 2014-07-25) | 14 | +10.3% | +6.6% to +14.3% | 0 | 3 | -1.3% | 11 |
| FY14E $2.9678 (the Q2 2014 release's $2.9536-2.9820) (2014-08-01 to 2014-10-17) | 12 | +18.8% | +15.2% to +22.2% | 0 | 11 | +6.3% | 1 |
| FY14E $2.9394 (the Q3 2014 release's $2.9252-2.9536) (2014-10-24 to 2014-12-26) | 10 | +1.8% | -2.4% to +13.4% | 0 | 1 | +2.7% | 9 |
| latest print Q3 2013 (2014-01-10 to 2014-01-24) | 3 | +2.4% | +0.6% to +8.3% | 0 | 0 | +3.5% | 3 |
| latest print Q4 2013 (2014-01-31 to 2014-04-17) | 12 | +13.6% | +9.5% to +15.6% | 0 | 8 | +5.4% | 4 |
| latest print Q1 2014 (2014-04-25 to 2014-07-25) | 14 | +10.3% | +6.6% to +14.3% | 0 | 3 | -1.3% | 11 |
| latest print Q2 2014 (2014-08-01 to 2014-10-17) | 12 | +18.8% | +15.2% to +22.2% | 0 | 11 | +6.3% | 1 |
| latest print Q3 2014 (2014-10-24 to 2014-12-26) | 10 | +1.8% | -2.4% to +13.4% | 0 | 1 | +2.7% | 9 |

Three years on: 0 of 51 cleared the hurdle, 0 beat SPY; range +7.3% to +26.2%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 47 | +11.4% | -1.1% to +22.7% | 0 | 1 | +5.3% | 46 |
| class RICH, legacy tier WATCHLIST (2015-08-28 to 2015-11-13) | 6 | +20.6% | +16.8% to +21.4% | 0 | 0 | +13.7% | 6 |
| FY14E $2.9394 (the Q3 2014 release's $2.9252-2.9536) (2015-01-02 to 2015-01-23) | 4 | +1.3% | -0.8% to +5.2% | 0 | 0 | +2.3% | 4 |
| FY15E $2.93 (FY14's, guided in words) (2015-01-30 to 2015-12-31) | 49 | +12.9% | -1.1% to +22.7% | 0 | 1 | +6.9% | 48 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | +1.3% | -0.8% to +5.2% | 0 | 0 | +2.3% | 4 |
| latest print Q4 2014 (2015-01-30 to 2015-04-24) | 13 | +10.3% | -1.1% to +12.4% | 0 | 0 | +2.0% | 13 |
| latest print Q1 2015 (2015-05-01 to 2015-07-24) | 13 | +14.3% | +8.9% to +22.7% | 0 | 1 | +6.9% | 12 |
| latest print Q2 2015 (2015-07-31 to 2015-10-23) | 13 | +16.8% | +9.3% to +21.4% | 0 | 0 | +9.9% | 13 |
| latest print Q3 2015 (2015-10-30 to 2015-12-31) | 10 | +17.0% | +9.0% to +19.0% | 0 | 0 | +8.3% | 10 |

Three years on: 0 of 53 cleared the hurdle, 0 beat SPY; range -6.2% to +21.5%.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2016-01-08 to 2016-01-22) | 3 | +24.7% | +22.7% to +25.8% | 0 | 0 | +14.7% | 3 |
| class RICH, legacy tier AVOID (2016-01-29 to 2016-12-30) | 49 | -3.9% | -11.7% to +13.9% | 0 | 0 | +0.8% | 49 |
| FY15E $2.93 (FY14's, guided in words) (2016-01-08 to 2016-01-22) | 3 | +24.7% | +22.7% to +25.8% | 0 | 0 | +14.7% | 3 |
| FY16E $2.81 (FY15's, guided in words) (2016-01-29 to 2016-12-30) | 49 | -3.9% | -11.7% to +13.9% | 0 | 0 | +0.8% | 49 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +24.7% | +22.7% to +25.8% | 0 | 0 | +14.7% | 3 |
| latest print Q4 2015 (2016-01-29 to 2016-04-22) | 13 | +6.3% | +2.3% to +13.9% | 0 | 0 | +6.9% | 13 |
| latest print Q1 2016 (2016-04-29 to 2016-07-22) | 13 | -6.9% | -8.1% to -1.6% | 0 | 0 | -0.1% | 13 |
| latest print Q2 2016 (2016-07-29 to 2016-10-21) | 13 | -5.4% | -9.1% to -0.9% | 0 | 0 | -5.9% | 13 |
| latest print Q3 2016 (2016-10-28 to 2016-12-30) | 10 | -0.5% | -11.7% to +3.3% | 0 | 0 | +1.5% | 10 |

Three years on: 0 of 52 cleared the hurdle, 0 beat SPY; range -1.2% to +12.7%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +0.4% | -7.6% to +8.7% | 0 | 0 | -7.9% | 52 |
| FY16E $2.81 (FY15's, guided in words) (2017-01-06 to 2017-01-20) | 3 | -3.6% | -6.8% to -0.8% | 0 | 0 | -1.5% | 3 |
| FY17E $2.81 (FY16's, guided in words) (2017-01-27 to 2017-12-29) | 49 | +0.5% | -7.6% to +8.7% | 0 | 0 | -8.3% | 49 |
| latest print Q3 2016 (2017-01-06 to 2017-01-20) | 3 | -3.6% | -6.8% to -0.8% | 0 | 0 | -1.5% | 3 |
| latest print Q4 2016 (2017-01-27 to 2017-04-21) | 13 | -3.1% | -7.6% to +3.6% | 0 | 0 | -11.5% | 13 |
| latest print Q1 2017 (2017-04-28 to 2017-07-14) | 12 | +2.0% | -5.4% to +6.6% | 0 | 0 | -10.7% | 12 |
| latest print Q2 2017 (2017-07-21 to 2017-10-20) | 14 | +5.1% | -2.8% to +8.7% | 0 | 0 | -6.1% | 14 |
| latest print Q3 2017 (2017-10-27 to 2017-12-29) | 10 | -2.7% | -4.4% to +2.0% | 0 | 0 | -6.0% | 10 |

Three years on: 0 of 52 cleared the hurdle, 0 beat SPY; range -10.2% to +25.8%.

# 2018-2021

Patterns in `outcome.json` for the 209 weekly dates from 2018-01-05 to 2021-12-31, **labels and hypotheses** like those above. Scored after the build, the README
part and the firewall result were pushed (the three commits up to bab2e3051), on 2026-12-23. Every date has its 6-month, 1-, 2- and 3-year horizons.
RICH should miss the +32.2% two-year hurdle and lag SPY.

## What stands out in 2018-2021

- **163 of 209 calls held,** but the class is RICH on every date, so "always RICH" scores the same 163. As in 2014-2017 it cannot tell one date from another.
- **RICH was wrong at the one good entry.** 15 dates cleared the hurdle, all between 2018-10-12 and 2019-01-25, at 20 to 22 times earnings with both margins falling. The other
  194 did not. Over three years no date earned 15% a year. The median two-year return was +12.1%, 12.7 points behind SPY; 49 dates lost money.
- **The 46 misses:** 31 in 2018, 4 in January 2019 and 11 in 2021. 36 of them beat SPY, by 13.1 points at most; the other 10 cleared the hurdle but lagged it.
- **The tier ranked the outcomes again:** the 5 ACCUMULATE dates returned a median +47.5% (all cleared), the 19 WATCHLIST dates +26.1% (9 cleared), the 185 AVOID dates +9.5%
  (1 cleared).
- **So did the distance to the EPP floor,** as in all three earlier batches:

  | Price against the EPP floor | Dates | Median 2-yr return | Range | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|---|
  | under 17% above | 14 | +37.8% | +20.0% to +49.1% | 9 | 3 |
  | 17% to 20% above | 15 | +21.6% | +17.8% to +41.7% | 4 | 3 |
  | 20% to 30% above | 92 | +16.3% | -3.5% to +34.5% | 2 | 21 |
  | 30% to 40% above | 70 | +4.6% | -6.6% to +20.4% | 0 | 9 |
  | 40% or more above | 18 | -3.8% | -9.0% to +6.6% | 0 | 0 |

- **So did the P/E percentile:** the lowest third of the dates (41st to 69th) returned a median +22.0% and holds all 15 that cleared; the highest (88th to 100th) -0.2%.
- **The best organic growth was the worst time to buy.** On the Q2 and Q3 2020 prints (organic +5.5% and +7.5%, 26 to 28.5 times earnings) the medians were +4.6% and -3.8%
  for 2020's dates; on the Q3 2018 print (organic -0.5%) it was +41.4% for 2018's dates. The price held the news both times.
- **The "40% or more above the floor" line drawn on 2014-2017 held here:** 18 dates, none cleared the hurdle or beat SPY, median -3.8%. That is a first test out of sample, on the
  same stock and with overlapping windows.

**A testable use for the live model** (one ticker, overlapping two-year windows): for a stable consumer company, let the distance to the EPP floor and the tier set the timing, not the
class. Within about 20% of the floor on a weak print is the zone to buy; 40% or more above it is the zone to trim or not to add. 13 of the 15 dates that cleared were
within 20%, but 16 of the 29 dates within 20% did not clear, so it improves the odds and guarantees nothing. Test it on other tickers before relying on it.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-14) | 39 | +16.3% | -6.6% to +34.5% | 1 | 15 | +5.1% | 21 |
| class RICH, legacy tier WATCHLIST (2018-05-11 to 2018-12-07) | 9 | +34.4% | +16.1% to +42.4% | 6 | 8 | +14.7% | 0 |
| class RICH, legacy tier ACCUMULATE (2018-10-26 to 2018-12-28) | 4 | +48.2% | +37.9% to +49.1% | 4 | 2 | +24.8% | 0 |
| FY17E $2.81 (FY16's, guided in words) (2018-01-05 to 2018-01-19) | 3 | -3.8% | -5.3% to -1.5% | 0 | 0 | -8.2% | 3 |
| FY18E $2.87 (FY17's, guided in words) (2018-01-26 to 2018-10-19) | 39 | +16.9% | -6.6% to +34.4% | 1 | 19 | +6.2% | 18 |
| FY18E $2.9705 (the Q3 2018 release's $2.9561-2.9848) (2018-10-26 to 2018-12-28) | 10 | +41.4% | +33.6% to +49.1% | 10 | 6 | +18.9% | 0 |
| latest print Q3 2017 (2018-01-05 to 2018-01-19) | 3 | -3.8% | -5.3% to -1.5% | 0 | 0 | -8.2% | 3 |
| latest print Q4 2017 (2018-01-26 to 2018-04-20) | 13 | +3.2% | -6.6% to +13.9% | 0 | 4 | -0.8% | 9 |
| latest print Q1 2018 (2018-04-27 to 2018-07-20) | 13 | +17.0% | +11.8% to +21.5% | 0 | 10 | +9.2% | 2 |
| latest print Q2 2018 (2018-07-27 to 2018-10-19) | 13 | +20.4% | +13.8% to +34.4% | 1 | 5 | +6.2% | 7 |
| latest print Q3 2018 (2018-10-26 to 2018-12-28) | 10 | +41.4% | +33.6% to +49.1% | 10 | 6 | +18.9% | 0 |

Three years on: 0 of 52 cleared the hurdle, 0 beat SPY; range +10.9% to +50.5%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2019-01-04 to 2019-01-04) | 1 | +47.5% | +47.5% to +47.5% | 1 | 0 | +26.5% | 0 |
| class RICH, legacy tier WATCHLIST (2019-01-11 to 2019-11-22) | 9 | +23.3% | +19.0% to +37.8% | 3 | 0 | +20.3% | 6 |
| class RICH, legacy tier AVOID (2019-02-08 to 2019-12-27) | 42 | +18.9% | +8.6% to +26.6% | 0 | 0 | +12.5% | 42 |
| FY18E $2.9705 (the Q3 2018 release's $2.9561-2.9848) (2019-01-04 to 2019-01-18) | 3 | +37.8% | +36.3% to +47.5% | 3 | 0 | +21.6% | 0 |
| FY19E $2.97 (FY18's, guided in words) (2019-01-25 to 2019-12-27) | 49 | +19.7% | +8.6% to +32.7% | 1 | 0 | +13.4% | 48 |
| latest print Q3 2018 (2019-01-04 to 2019-01-18) | 3 | +37.8% | +36.3% to +47.5% | 3 | 0 | +21.6% | 0 |
| latest print Q4 2018 (2019-01-25 to 2019-04-18) | 13 | +21.7% | +17.8% to +32.7% | 1 | 0 | +14.6% | 12 |
| latest print Q1 2019 (2019-04-26 to 2019-07-19) | 13 | +18.5% | +16.1% to +25.4% | 0 | 0 | +9.0% | 13 |
| latest print Q2 2019 (2019-07-26 to 2019-10-25) | 14 | +14.4% | +8.6% to +18.9% | 0 | 0 | +12.6% | 14 |
| latest print Q3 2019 (2019-11-01 to 2019-12-27) | 9 | +22.0% | +19.0% to +26.4% | 0 | 0 | +17.7% | 9 |

Three years on: 0 of 52 cleared the hurdle, 0 beat SPY; range +5.5% to +51.4%.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 52 | +10.2% | -9.0% to +29.6% | 0 | 0 | +4.8% | 52 |
| class RICH, legacy tier WATCHLIST (2020-03-20 to 2020-03-20) | 1 | +22.0% | +22.0% to +22.0% | 0 | 0 | +28.4% | 1 |
| FY19E $2.97 (FY18's, guided in words) (2020-01-03 to 2020-01-24) | 4 | +24.4% | +22.2% to +29.6% | 0 | 0 | +13.3% | 4 |
| FY20E $2.83 (FY19's, guided in words) (2020-01-31 to 2020-10-23) | 39 | +11.2% | -9.0% to +22.0% | 0 | 0 | +7.4% | 39 |
| FY20E $3.0139 (the Q3 2020 release's $2.9998-3.0281) (2020-10-30 to 2020-12-31) | 10 | -3.8% | -8.4% to -0.8% | 0 | 0 | -8.3% | 10 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +24.4% | +22.2% to +29.6% | 0 | 0 | +13.3% | 4 |
| latest print Q4 2019 (2020-01-31 to 2020-04-24) | 13 | +17.4% | +8.0% to +22.0% | 0 | 0 | +11.5% | 13 |
| latest print Q1 2020 (2020-05-01 to 2020-07-24) | 13 | +14.0% | +5.8% to +18.9% | 0 | 0 | +9.2% | 13 |
| latest print Q2 2020 (2020-07-31 to 2020-10-23) | 13 | +4.6% | -9.0% to +10.4% | 0 | 0 | +1.5% | 13 |
| latest print Q3 2020 (2020-10-30 to 2020-12-31) | 10 | -3.8% | -8.4% to -0.8% | 0 | 0 | -8.3% | 10 |

Three years on: 0 of 53 cleared the hurdle, 1 beat SPY; range -6.2% to +26.5%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | -0.5% | -5.0% to +7.4% | 0 | 11 | -3.4% | 41 |
| FY20E $3.0139 (the Q3 2020 release's $2.9998-3.0281) (2021-01-08 to 2021-01-22) | 3 | +1.2% | -0.5% to +1.6% | 0 | 0 | -5.4% | 3 |
| FY21E $3.06 (FY20's, guided in words) (2021-01-29 to 2021-12-31) | 49 | -0.6% | -5.0% to +7.4% | 0 | 11 | -3.4% | 38 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | +1.2% | -0.5% to +1.6% | 0 | 0 | -5.4% | 3 |
| latest print Q4 2020 (2021-01-29 to 2021-04-23) | 13 | -0.5% | -3.5% to +2.1% | 0 | 0 | -2.0% | 13 |
| latest print Q1 2021 (2021-04-30 to 2021-07-23) | 13 | -1.2% | -5.0% to +3.5% | 0 | 3 | -8.5% | 10 |
| latest print Q2 2021 (2021-07-30 to 2021-10-22) | 13 | -0.2% | -3.2% to +2.0% | 0 | 1 | -2.0% | 12 |
| latest print Q3 2021 (2021-10-29 to 2021-12-31) | 10 | +1.5% | -2.2% to +7.4% | 0 | 7 | -3.1% | 3 |

Three years on: 0 of 52 cleared the hurdle, 15 beat SPY; range +4.4% to +46.1%.

# 2022-2026

Patterns in `outcome.json` for the 259 weekly dates from 2022-01-07 to 2026-12-18, **labels and hypotheses** like those above. Scored after the build, the README
part and the firewall result were pushed, on 2026-12-23. **Only the 155 dates to 2024-12-20 have a two-year horizon** and are scored; 52 more have one year. RICH should miss the
+32.2% two-year hurdle and lag SPY. Tables: `findings_tables.py 2022,2023,2024`.

## What stands out in 2022-2026

- **134 of 155 calls held,** but the class is RICH on every date, so "always RICH" scores the same 134. This is the third batch in a row in which the class cannot tell one date from
  another.
- **A steady stock in a strong market:** the median two-year return was +17.3%, 23.6 points behind SPY. 7 dates beat SPY, by 9.2 points at most, and 25 lost money, 24 of them in 2024.
- **RICH was wrong at the lows of 2022-2023.** 15 dates cleared the hurdle: 13 from 2022-06-17 to 2022-11-04, and 2023-01-27 and 2023-03-10. Both margins were falling and volume was down or barely up at the time.
- **The tier ranked the outcomes once more, inside one class:** the 6 BUY dates returned a median +45.5% (4 cleared), ACCUMULATE +24.6% (4 of 11), WATCHLIST +22.0% (7 of 45), AVOID +9.6%
  (0 of 93).
- **So did the distance to the EPP floor,** as in all four earlier batches:

  | Price against the EPP floor | Dates | Median 2-yr return | Range | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|---|
  | under 17% above | 19 | +24.6% | +5.6% to +53.3% | 7 | 2 |
  | 17% to 20% above | 26 | +20.4% | +3.9% to +44.4% | 2 | 1 |
  | 20% to 30% above | 73 | +19.6% | -2.7% to +42.2% | 6 | 4 |
  | 30% to 40% above | 27 | -1.1% | -13.0% to +29.2% | 0 | 0 |
  | 40% or more above | 10 | -3.7% | -14.0% to +2.3% | 0 | 0 |

- **And the P/E percentile:** the lowest third of the dates (15th to 70th) returned a median +25.4% and holds 14 of the 15 that cleared; the highest (92nd to 100th) returned 0.0%.
- **The best prints were the worst time to buy, again.** On the Q2 2024 print (organic +9.0%, EPS +18%, both margins up, 28 to 30.5 times earnings) every date lost money, a median -8.6%. On the
  Q2 2022 print (gross margin -304bp, EPS -10%) the median was +41.9%.
- **The "40% or more above the floor" line held a second time out of sample:** 10 dates, none cleared or beat SPY.
- **Not scored yet:** the 52 dates from 2024-12-27 to 2025-12-19 returned a median +6.6% in one year, 11.5 points behind SPY. By tier the order is the same: BUY +24.4% (14 dates),
  ACCUMULATE +8.6% (10), WATCHLIST +6.1% (10), AVOID -1.0% (18).

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 19 | +14.0% | -0.8% to +29.3% | 0 | 0 | -2.5% | 19 |
| class RICH, legacy tier WATCHLIST (2022-02-25 to 2022-11-18) | 21 | +28.8% | +15.2% to +42.2% | 5 | 4 | +5.1% | 13 |
| class RICH, legacy tier ACCUMULATE (2022-03-11 to 2022-11-04) | 7 | +33.2% | +23.6% to +44.4% | 4 | 1 | +9.4% | 2 |
| class RICH, legacy tier BUY (2022-03-18 to 2022-10-21) | 5 | +46.6% | +27.5% to +53.3% | 4 | 1 | +26.1% | 0 |
| FY21E $3.06 (FY20's, guided in words) (2022-01-07 to 2022-01-21) | 3 | +0.6% | -0.8% to +1.5% | 0 | 0 | -9.7% | 3 |
| FY22E $3.21 (FY21's, guided in words) (2022-01-28 to 2022-10-21) | 39 | +27.5% | +4.3% to +53.3% | 11 | 6 | +4.3% | 23 |
| FY22E $2.9692 (the Q3 2022 release's $2.9532-2.9853) (2022-10-28 to 2022-12-30) | 10 | +28.8% | +20.2% to +33.5% | 2 | 0 | +20.1% | 8 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | +0.6% | -0.8% to +1.5% | 0 | 0 | -9.7% | 3 |
| latest print Q4 2021 (2022-01-28 to 2022-04-22) | 13 | +14.0% | +4.3% to +27.5% | 0 | 3 | -2.5% | 10 |
| latest print Q1 2022 (2022-04-29 to 2022-07-22) | 13 | +27.5% | +21.2% to +34.8% | 1 | 0 | +3.0% | 12 |
| latest print Q2 2022 (2022-07-29 to 2022-10-21) | 13 | +41.9% | +26.9% to +53.3% | 10 | 3 | +11.1% | 1 |
| latest print Q3 2022 (2022-10-28 to 2022-12-30) | 10 | +28.8% | +20.2% to +33.5% | 2 | 0 | +20.1% | 8 |

Three years on (52 dates with that horizon): 0 of 52 cleared the hurdle, 3 beat SPY; range +6.6% to +35.4%.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 28 | +21.4% | +5.0% to +30.8% | 0 | 1 | +23.6% | 27 |
| class RICH, legacy tier WATCHLIST (2023-01-20 to 2023-12-15) | 19 | +18.4% | +3.9% to +42.2% | 2 | 0 | +24.8% | 17 |
| class RICH, legacy tier ACCUMULATE (2023-09-22 to 2023-10-27) | 4 | +15.1% | +14.0% to +18.7% | 0 | 0 | +26.3% | 4 |
| class RICH, legacy tier BUY (2023-10-06 to 2023-10-06) | 1 | +17.3% | +17.3% to +17.3% | 0 | 0 | +29.7% | 1 |
| FY22E $2.9692 (the Q3 2022 release's $2.9532-2.9853) (2023-01-06 to 2023-01-20) | 3 | +16.9% | +14.3% to +22.1% | 0 | 0 | +20.8% | 3 |
| FY23E $2.97 (FY22's, guided in words) (2023-01-27 to 2023-12-29) | 49 | +19.6% | +3.9% to +42.2% | 2 | 1 | +24.8% | 46 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | +16.9% | +14.3% to +22.1% | 0 | 0 | +20.8% | 3 |
| latest print Q4 2022 (2023-01-27 to 2023-04-21) | 13 | +28.7% | +20.7% to +42.2% | 2 | 1 | +28.0% | 10 |
| latest print Q1 2023 (2023-04-28 to 2023-07-21) | 13 | +20.9% | +13.6% to +28.7% | 0 | 0 | +22.9% | 13 |
| latest print Q2 2023 (2023-07-28 to 2023-10-20) | 13 | +17.7% | +13.0% to +20.5% | 0 | 0 | +25.5% | 13 |
| latest print Q3 2023 (2023-10-27 to 2023-12-29) | 10 | +7.6% | +3.9% to +14.0% | 0 | 0 | +13.2% | 10 |

Three years on (50 dates with that horizon): 0 of 50 cleared the hurdle, 0 beat SPY; range +4.0% to +42.4%.

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-06) | 46 | -0.9% | -14.0% to +20.7% | 0 | 0 | -8.8% | 46 |
| class RICH, legacy tier WATCHLIST (2024-11-01 to 2024-12-20) | 5 | +8.0% | +6.6% to +11.0% | 0 | 0 | -5.0% | 5 |
| FY23E $2.97 (FY22's, guided in words) (2024-01-05 to 2024-01-19) | 3 | +6.3% | +1.2% to +9.6% | 0 | 0 | +6.6% | 3 |
| FY24E $3.23 (FY23's, guided in words) (2024-01-26 to 2024-07-19) | 26 | +1.5% | -3.8% to +20.7% | 0 | 0 | -4.5% | 26 |
| FY24E $3.5369 (the Q2 2024 release's $3.4884-3.5853) (2024-07-26 to 2024-10-18) | 13 | -8.6% | -14.0% to -2.7% | 0 | 0 | -16.4% | 13 |
| FY24E $3.5692 (the Q3 2024 release's $3.5530-3.5853) (2024-10-25 to 2024-12-20) | 9 | +8.0% | +2.7% to +11.0% | 0 | 0 | -5.6% | 9 |
| latest print Q3 2023 (2024-01-05 to 2024-01-19) | 3 | +6.3% | +1.2% to +9.6% | 0 | 0 | +6.6% | 3 |
| latest print Q4 2023 (2024-01-26 to 2024-04-19) | 13 | +7.8% | -1.9% to +20.7% | 0 | 0 | -0.4% | 13 |
| latest print Q1 2024 (2024-04-26 to 2024-07-19) | 13 | -1.5% | -3.8% to +2.3% | 0 | 0 | -10.3% | 13 |
| latest print Q2 2024 (2024-07-26 to 2024-10-18) | 13 | -8.6% | -14.0% to -2.7% | 0 | 0 | -16.4% | 13 |
| latest print Q3 2024 (2024-10-25 to 2024-12-20) | 9 | +8.0% | +2.7% to +11.0% | 0 | 0 | -5.6% | 9 |

Three years on: none yet.

# Across 2008-2026 (hindsight)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py CL` from the archived models and outcomes; nothing was rebuilt. Labels and hypotheses, **never inputs**. "The same call on
every date" is the share of all scored dates on which that label would have been right: a label adds information only above it. 886 of the 990 dates have a two-year horizon. They overlap
heavily and span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 198 | 151 (76%) | 33% | +29.5% | +5.3 | 63% |
| FAIR | 6 | 2 (33%) | 50% | +37.0% | +17.9 | 100% |
| RICH | 682 | 545 (80%) | 67% | +12.4% | -15.6 | 11% |
| All | 886 | 698 (79%) |  | +16.4% | -12.2 | 23% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 55.94-79.99 | 52/0/0 | +13.8% | +21.4 | 2 | 42 of 52 |
| 2009 | 56.05-85.21 | 53/0/0 | +26.4% | -13.4 | 16 | 30 of 53 |
| 2010 | 74.25-85.81 | 49/3/0 | +32.2% | +7.0 | 26 | 35 of 52 |
| 2011 | 76.24-93.92 | 34/2/16 | +47.2% | +10.1 | 52 | 35 of 52 |
| 2012 | 88.52-108.50 | 10/1/41 | +37.1% | -11.0 | 37 | 26 of 52 |
| 2013 | 56.81-121.15 | 0/0/53 | +17.5% | -12.2 | 4 | 49 of 53 |
| 2014 | 60.86-70.88 | 0/0/51 | +11.5% | -0.9 | 0 | 28 of 51 |
| 2015 | 61.46-70.82 | 0/0/53 | +12.4% | -11.1 | 0 | 52 of 53 |
| 2016 | 62.55-74.97 | 0/0/52 | -3.1% | -38.6 | 0 | 52 of 52 |
| 2017 | 64.68-77.11 | 0/0/52 | +0.2% | -22.4 | 0 | 52 of 52 |
| 2018 | 59.58-77.50 | 0/0/52 | +17.8% | -0.0 | 11 | 21 of 52 |
| 2019 | 59.52-74.70 | 0/0/52 | +19.8% | -30.1 | 4 | 48 of 52 |
| 2020 | 62.08-85.93 | 0/0/53 | +10.2% | -20.7 | 0 | 53 of 53 |
| 2021 | 74.98-85.34 | 0/0/52 | -0.5% | -3.5 | 0 | 41 of 52 |
| 2022 | 68.99-84.44 | 0/0/52 | +27.2% | -8.9 | 13 | 34 of 52 |
| 2023 | 69.43-81.98 | 0/0/52 | +19.5% | -28.9 | 2 | 49 of 52 |
| 2024 | 79.98-107.86 | 0/0/51 | +1.2% | -39.2 | 0 | 51 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 237 | +34.4% | +3.0 | 60% |
| tier ACCUMULATE | 24 | +35.7% | -10.4 | 12% |
| tier WATCHLIST | 120 | +23.4% | -13.3 | 13% |
| tier AVOID | 505 | +8.1% | -17.0 | 9% |
| price below the EPP floor | 92 | +42.5% | +7.2 | 59% |
| price above the EPP floor | 794 | +14.0% | -13.1 | 19% |
| CHEAP on the highest EPS of the history | 198 | +29.5% | +5.3 | 63% |
| label holds in every robustness variant | 764 | +13.9% | -14.6 | 17% |
| label changes in some variant | 122 | +40.8% | +4.1 | 62% |

- **CHEAP and RICH both beat their base rates:** CHEAP was right on 76% of its dates against 33% for calling every date CHEAP, RICH on 80% against 67%. But the class changed regime once: all 198
  CHEAP dates lie in 2008 to early 2012, and every date from 2013 on is RICH. That is one switch, not many tests.
- **The distance to the EPP floor (Spearman -0.80), the P/E percentile (-0.79) and Ratio B (-0.79) ranked the returns.** The percentile has the right sign inside all seventeen scored years, the other
  two inside sixteen. End prices of one year's dates overlap, so a lower entry price raises the return by arithmetic; the figure across all dates is the harder test.

  | Price against the EPP floor | Dates | Median 2-yr return | Median vs SPY, points | Cleared the hurdle | Beat SPY | Lost money |
  |---|---|---|---|---|---|---|
  | below it | 92 | +42.5% | +7.2 | 66 | 54 | 0 |
  | 0% to 10% above | 97 | +30.0% | +1.7 | 44 | 55 | 0 |
  | 10% to 20% above | 126 | +20.4% | -9.3 | 34 | 38 | 1 |
  | 20% to 30% above | 299 | +17.3% | -12.8 | 23 | 46 | 14 |
  | 30% to 40% above | 173 | +5.5% | -14.2 | 0 | 15 | 55 |
  | 40% or more above | 99 | -3.1% | -26.3 | 0 | 0 | 70 |

- **The proxy composite has the wrong sign** (-0.17, wrong inside fourteen of seventeen years): strong reported signals came with high prices. The adjusted gap (+0.37) is right in ten years only.
- **The tier carries what the class loses:** BUY beat SPY on 60% of its dates, AVOID on 9%, and one of 505 AVOID dates cleared the hurdle.
- **A lagging stock:** the median date trailed SPY by 12.2 points over two years, and 23% beat it. Those lie mostly in 2008, 2010-2011, 2014 and 2018.
- **The kind** is DURABLE throughout.

**A testable use for the live model** (one ticker, overlapping windows, hindsight): for a stable consumer company, take the timing from the distance to the EPP floor and the tier, not from the
class or from a strong print.
- **Below the floor or within 10% above it:** the zone to buy. 110 of 189 dates cleared 15% a year and none lost money over two years.
- **30% or more above it:** the zone not to add, or to trim. None of 272 dates cleared, and 125 lost money.
- **On the last date, 2026-12-18,** the stock is 16% above its $82 floor, at 24.3 times earnings (51st percentile): RICH, WATCHLIST, between the two zones. In that band 34 of 126 dates cleared, 38
  beat SPY and 1 lost money. The floor plus 10% is about $90.
- These lines were drawn on the same data that they describe, so test them on other tickers before relying on them. They are not a rule of this archive.
