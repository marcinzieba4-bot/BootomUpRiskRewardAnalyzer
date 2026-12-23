# CL retrospective findings (hindsight)

Three batches: 2008-2009 (105 dates, first), 2010-2013 (209 dates, from "2010-2013" on) and 2014-2017 (208 dates, from "2014-2017" on). Each was scored after its own build was pushed.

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
