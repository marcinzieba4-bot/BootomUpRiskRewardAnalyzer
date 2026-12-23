# XEL 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "XEL"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/XEL.json`, `retro/build_xel.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/xel/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`).

## What happened, in one paragraph

The stock (as traded) held $19.7-22.6 through 2008, touched $16.6-16.7 in October 2008 and March 2009, and ended 2009 at $21.22.
Every one of the 105 dates made money over two years (+1.5% to +60.9%, dividends in), 73 beat SPY, and 58 cleared the 15%/yr hurdle
(12 of the 52 dates of 2008, 46 of the 53 of 2009). The models said CHEAP on 55 dates, RICH on 33 and FAIR on 17; calls held on 56 of
105 (CHEAP 55 of 55, FAIR 0 of 17, RICH 1 of 33).

## Observations (hypotheses)

1. **The CHEAP calls all held** (55 of 55: +13.1% to +60.9% over two years). They came at 16.6-20.5x the year's guided EPS, against a
   minimum viable P/E of 13x, so CHEAP rested on Ratio B (the guide's $1.45-1.55 steady against a modest BASE), not on a low multiple.
   The 2008-10-10 to 2009-05-29 dates, at the stock's own lows, returned +35% to +61%.
2. **The RICH calls of 2009 were wrong in sign** (21 of 22 failed; +26.6% to +42.5%, 20 beat SPY, 15 cleared the hurdle). From the Q2
   2009 print BASE read the quarter's revenue fall (-23%, lower natural gas and fuel costs passed through to customers) while the EPS
   guide held at $1.45-1.55 and retail electric sales fell only 3%. As in the WEC, WMB, EIX and AEP findings: for a utility whose revenue
   carries fuel and purchased-gas pass-through, reported revenue growth is a noisy BASE; the EPS guide or rate base growth is the steadier
   forward input.
3. **The RICH calls of January-April 2008 failed too** (0 of 11; +1.5% to +15.8%, all beat SPY): the multiple was near its median, and
   RICH came from a BEAR of -29.3%/yr then -26.7%/yr, years (1997-1998 with NRG as first published, 2000's merger) from before the
   company the later filings report. Hypothesis, as in the WEC and AEP findings: a bear taken from the decade's worst year reaches back into
   a different consolidated company and overstates a regulated utility's downside.
4. **FAIR against a 15%/yr hurdle failed for a defensive stock in a crash** (0 of 17; +5.2% to +17.2%, all 16 of 2008 beat SPY): the
   class is a call on absolute return, and a utility at its median multiple fell far less than the index.
5. **The NRG reading carried little of the outcome.** With 2002 at its GAAP loss the history starts in 2003 and 25 classes move (81
   tiers); the calls that held (the CHEAP ones) do not depend on it. The guide reading mattered more (no EPS guide: 34 classes).
6. Scenario landings at two years: BULL 40, BASE 65, none at BEAR or XBULL. Profile drift: today's profile reads XEL as DURABLE, risk 1;
   on these dates the filings gave DURABLE, risk 2 and no theme. Nothing of it enters any model.

## Tables

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-04-25) | 11 | +9.5% | +1.5% to +15.8% | 0 | 11 | -7.1% | 0 |
| class FAIR, legacy tier WATCHLIST (2008-02-22 to 2008-09-19) | 16 | +14.7% | +5.2% to +17.2% | 0 | 16 | -2.1% | 0 |
| class CHEAP, legacy tier WATCHLIST (2008-06-27 to 2008-07-25) | 4 | +17.3% | +13.1% to +22.2% | 0 | 4 | +3.2% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2008-08-01 to 2008-10-03) | 9 | +20.1% | +15.3% to +30.2% | 0 | 9 | +1.9% | 9 |
| class CHEAP, legacy tier BUY (2008-10-10 to 2008-12-26) | 12 | +43.8% | +35.1% to +54.7% | 12 | 5 | +21.7% | 12 |
| FY07E $1.35 (last full year, FY06) (2008-01-04 to 2008-01-25) | 4 | +9.5% | +1.5% to +12.1% | 0 | 4 | -10.8% | 0 |
| FY08E $1.5 (the Q4 2007 release's $1.45-1.55) (2008-01-31 to 2008-10-17) | 38 | +15.4% | +5.2% to +53.4% | 2 | 38 | -1.7% | 15 |
| FY08E $1.475 (the Q3 2008 release's $1.45-1.50) (2008-10-24 to 2008-12-26) | 10 | +42.1% | +35.1% to +54.7% | 10 | 3 | +21.5% | 10 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | +9.5% | +1.5% to +12.1% | 0 | 4 | -10.8% | 0 |
| latest print Q4 2007 (2008-01-31 to 2008-04-25) | 13 | +14.4% | +6.5% to +17.2% | 0 | 13 | -4.3% | 0 |
| latest print Q1 2008 (2008-05-02 to 2008-07-25) | 13 | +10.4% | +5.2% to +22.2% | 0 | 13 | -1.8% | 4 |
| latest print Q2 2008 (2008-08-01 to 2008-10-17) | 12 | +20.3% | +15.3% to +53.4% | 2 | 12 | +2.8% | 11 |
| latest print Q3 2008 (2008-10-24 to 2008-12-26) | 10 | +42.1% | +35.1% to +54.7% | 10 | 3 | +21.5% | 10 |
3y (52 dates with one): 11 of 52 cleared, 51 beat SPY; range +17.0% to +70.7%
1y range -15.5 25.5 excess 2y -15.5 33.0
drawdown -28.8 -14.9

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-01-23) | 4 | +40.8% | +35.5% to +40.8% | 4 | 0 | +21.0% | 4 |
| class CHEAP, legacy tier WATCHLIST (2009-01-30 to 2009-10-30) | 19 | +43.0% | +34.7% to +50.6% | 19 | 4 | +25.1% | 19 |
| class CHEAP, legacy tier ACCUMULATE (2009-02-20 to 2009-05-29) | 7 | +54.9% | +45.4% to +60.9% | 7 | 3 | +33.8% | 7 |
| class RICH, legacy tier AVOID (2009-07-24 to 2009-12-31) | 22 | +35.1% | +26.6% to +42.5% | 15 | 20 | +20.0% | 1 |
| class FAIR, legacy tier WATCHLIST (2009-11-06 to 2009-11-06) | 1 | +47.7% | +47.7% to +47.7% | 1 | 1 | +26.8% | 0 |
| FY08E $1.475 (the Q3 2008 release's $1.45-1.50) (2009-01-02 to 2009-01-23) | 4 | +40.8% | +35.5% to +40.8% | 4 | 0 | +21.0% | 4 |
| FY09E $1.5 (the Q4 2008 release's $1.45-1.55) (2009-01-30 to 2009-12-31) | 49 | +39.9% | +26.6% to +60.9% | 42 | 28 | +24.0% | 27 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +40.8% | +35.5% to +40.8% | 4 | 0 | +21.0% | 4 |
| latest print Q4 2008 (2009-01-30 to 2009-04-24) | 13 | +42.1% | +34.7% to +56.1% | 13 | 0 | +24.2% | 13 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +45.6% | +34.4% to +60.9% | 13 | 6 | +28.8% | 12 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +33.7% | +26.6% to +42.5% | 8 | 12 | +21.5% | 1 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +39.6% | +30.8% to +48.1% | 8 | 10 | +20.0% | 1 |
3y (53 dates with one): 45 of 53 cleared, 38 beat SPY; range +38.3% to +82.0%
1y range 10.9 33.8 excess 2y -42.5 26.2
drawdown -14.9 -9.0

# XEL 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models were built, validated, firewalled, committed and pushed
(retro/README.md, "XEL 2010-2013"), and after the outcomes were computed. These are hypotheses for the live model, to be tested on other
tickers and periods; none may feed `retro/facts/XEL.json`, `retro/build_xel.py`, the engine or any rule of any ticker (CLAUDE.md,
"Tickers are separate"). Tables: `python3 retro/generators/xel/findings_tables.py 2010,2011,2012,2013` (2-year total returns from
`outcome.json`; "call held" is `call_check_2y`).

## What happened, in one paragraph

The stock (as traded) rose from $20.79 on 2010-01-08 to $31.22 on 2013-04-26 and ended 2013 at $27.94. Every one of the 209 dates made
money over two years (+8.6% to +49.5%, dividends in), 88 beat SPY and 71 cleared the 15%/yr hurdle (32 of 52 in 2010, 10 of 52 in 2011,
8 of 52 in 2012, 21 of 53 in 2013). The models said RICH on 165 dates, FAIR on 38 and CHEAP on 6; calls held on 131 of 209 (CHEAP 6 of 6,
FAIR 31 of 38, RICH 94 of 165).

## Observations (hypotheses)

1. **The few CHEAP calls all held** (6 of 6: +33.1% to +43.9%, all cleared the hurdle, 5 beat SPY). Five of them (2010-07-30 to
   2010-08-27) rest on Q2 2010's +14.5% revenue and +3.2% retail sales, a hot summer, at 13.7-14.1x, near the window's median: as in the
   2008-2009 and WEC findings, the class turned on a quarter's revenue and margin signals more than on the multiple.
2. **The RICH calls were right in 2012 and wrong in 2010** (2010: 0 of 9 held, all beat SPY; 2011: 27 of 51; 2012: 44 of 52, none beat
   SPY and 8 cleared the hurdle; 2013: 23 of 53). From 2011-01-28 RICH sat on every date, the current-FY P/E at the window's 34th-93rd
   percentile, while BASE read each quarter's revenue, which swung with fuel and gas pass-through (-8.5% on Q1 2012's warm winter)
   though the guide rose $0.10 a year. Whether 2012's held calls are skill or the benchmark's 2012-2014 run is untested: XEL itself returned
   +8.6% to +48.2% over the same two years.
3. **FAIR held on 31 of 38**, all in 2010-January 2011: a defensive stock at its median multiple landed within 15 points of SPY. 20 of
   them cleared the hurdle as well.
4. **The guides were conservative by a little and steady.** Every year's range was opened in the Q3 release a year ahead and never changed
   in numbers; the actual ongoing EPS landed at the midpoint or above ($1.62 against $1.60, $1.72 against $1.70, $1.82 against $1.80).
   No EPS guide moves 31 classes, all in 2010. Hypothesis: for a utility that guides a year ahead and reaches its range, the guide is the
   steadier forward input, and revenue growth as BASE (the frozen rule) is the noisier one (the 2008-2009 hypothesis 2, again).
5. **The ongoing-versus-GAAP readings carried nothing** (0 classes for 2009, 2010 and 2012 at GAAP; the prints at GAAP none): the items
   were a few cents a share.
6. Scenario landings at two years: BULL 95, XBULL 82, BASE 32, none at BEAR. Profile drift: today's profile reads XEL as DURABLE, risk 1;
   on these dates the filings gave DURABLE, risk 2 and no theme in scope (CLOUD from 2012-10-30, out of scope). Nothing of it enters any
   model.

## Tables

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-11-05) | 5 | +37.4% | +21.6% to +40.6% | 4 | 5 | +18.0% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2010-01-29 to 2010-08-20) | 5 | +39.7% | +37.5% to +43.9% | 5 | 5 | +19.6% | 5 |
| class FAIR, legacy tier ACCUMULATE (2010-02-05 to 2010-06-04) | 4 | +41.9% | +37.0% to +49.5% | 4 | 4 | +23.2% | 3 |
| class FAIR, legacy tier WATCHLIST (2010-02-19 to 2010-12-23) | 32 | +32.7% | +18.0% to +48.9% | 16 | 22 | +18.0% | 26 |
| class RICH, legacy tier WATCHLIST (2010-04-01 to 2010-04-23) | 4 | +32.4% | +30.1% to +33.3% | 2 | 4 | +17.8% | 0 |
| class CHEAP, legacy tier WATCHLIST (2010-08-27 to 2010-08-27) | 1 | +33.1% | +33.1% to +33.1% | 1 | 0 | +18.6% | 1 |
| class FAIR, legacy tier AVOID (2010-12-31 to 2010-12-31) | 1 | +20.4% | +20.4% to +20.4% | 0 | 1 | +16.5% | 1 |
| FY09E $1.5 (the Q4 2008 release's $1.45-1.55) (2010-01-08 to 2010-01-22) | 3 | +37.4% | +34.5% to +40.6% | 3 | 3 | +18.1% | 0 |
| FY10E $1.6 (the Q4 2009 release's $1.55-1.65) (2010-01-29 to 2010-12-31) | 49 | +33.8% | +18.0% to +49.5% | 29 | 38 | +18.1% | 36 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +37.4% | +34.5% to +40.6% | 3 | 3 | +18.1% | 0 |
| latest print Q4 2009 (2010-01-29 to 2010-04-23) | 13 | +34.7% | +30.1% to +41.9% | 10 | 13 | +18.1% | 9 |
| latest print Q1 2010 (2010-04-30 to 2010-07-23) | 13 | +44.1% | +33.8% to +49.5% | 13 | 13 | +22.0% | 5 |
| latest print Q2 2010 (2010-07-30 to 2010-10-22) | 13 | +31.4% | +25.9% to +43.9% | 6 | 5 | +18.2% | 13 |
| latest print Q3 2010 (2010-10-29 to 2010-12-31) | 10 | +21.6% | +18.0% to +26.1% | 0 | 7 | +16.1% | 9 |
3y (52 dates with one): 17 of 52 cleared, 19 beat SPY; range +30.1% to +64.4%
1y range 6.6 27.1 excess 2y -4.2 24.9
drawdown -13.6 -13.6

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-12-30) | 51 | +25.6% | +8.9% to +38.7% | 10 | 21 | +15.6% | 27 |
| class FAIR, legacy tier AVOID (2011-01-14 to 2011-01-14) | 1 | +24.3% | +24.3% to +24.3% | 0 | 1 | +16.9% | 1 |
| FY10E $1.6 (the Q4 2009 release's $1.55-1.65) (2011-01-07 to 2011-01-21) | 3 | +23.2% | +21.8% to +24.3% | 0 | 3 | +15.7% | 1 |
| FY11E $1.7 (the Q4 2010 release's $1.65-1.75) (2011-01-28 to 2011-12-30) | 49 | +26.2% | +8.9% to +38.7% | 10 | 19 | +15.6% | 27 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +23.2% | +21.8% to +24.3% | 0 | 3 | +15.7% | 1 |
| latest print Q4 2010 (2011-01-28 to 2011-04-21) | 13 | +30.6% | +25.3% to +38.0% | 4 | 13 | +15.9% | 0 |
| latest print Q1 2011 (2011-04-29 to 2011-07-22) | 13 | +28.9% | +22.5% to +38.5% | 3 | 6 | +15.9% | 7 |
| latest print Q2 2011 (2011-07-29 to 2011-10-21) | 13 | +24.2% | +16.9% to +38.7% | 3 | 0 | +17.6% | 10 |
| latest print Q3 2011 (2011-10-28 to 2011-12-30) | 10 | +16.9% | +8.9% to +20.6% | 0 | 0 | +9.9% | 10 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +30.9% to +48.7%
1y range -1.2 30.7 excess 2y -42.7 17.5
drawdown -14.8 -12.0

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-01-06 to 2012-12-28) | 52 | +21.4% | +8.6% to +48.2% | 8 | 0 | +7.9% | 44 |
| FY11E $1.7 (the Q4 2010 release's $1.65-1.75) (2012-01-06 to 2012-01-27) | 4 | +13.0% | +8.6% to +14.2% | 0 | 0 | +7.4% | 4 |
| FY12E $1.8 (the Q4 2011 release's $1.75-1.85) (2012-02-03 to 2012-12-28) | 48 | +21.9% | +13.3% to +48.2% | 8 | 0 | +7.9% | 40 |
| latest print Q3 2011 (2012-01-06 to 2012-01-27) | 4 | +13.0% | +8.6% to +14.2% | 0 | 0 | +7.4% | 4 |
| latest print Q4 2011 (2012-02-03 to 2012-04-20) | 12 | +22.0% | +16.1% to +26.1% | 0 | 0 | +9.4% | 12 |
| latest print Q1 2012 (2012-04-27 to 2012-07-27) | 14 | +18.2% | +14.0% to +26.2% | 0 | 0 | +3.9% | 14 |
| latest print Q2 2012 (2012-08-03 to 2012-10-19) | 12 | +20.4% | +13.3% to +23.6% | 0 | 0 | +6.2% | 12 |
| latest print Q3 2012 (2012-10-26 to 2012-12-28) | 10 | +35.7% | +25.7% to +48.2% | 8 | 0 | +14.6% | 2 |
3y (52 dates with one): 3 of 52 cleared, 0 beat SPY; range +24.5% to +54.7%
1y range 1.3 23.0 excess 2y -39.3 -5.8
drawdown -14.8 -14.8

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-06) | 32 | +26.8% | +16.4% to +45.6% | 9 | 8 | +14.3% | 19 |
| class RICH, legacy tier WATCHLIST (2013-06-21 to 2013-12-31) | 11 | +34.8% | +22.1% to +39.2% | 6 | 7 | +22.4% | 4 |
| class RICH, legacy tier BUY (2013-08-16 to 2013-10-04) | 8 | +34.9% | +28.0% to +38.4% | 4 | 8 | +23.3% | 0 |
| class RICH, legacy tier ACCUMULATE (2013-10-11 to 2013-10-18) | 2 | +35.9% | +33.4% to +35.9% | 2 | 2 | +21.5% | 0 |
| FY12E $1.8 (the Q4 2011 release's $1.75-1.85) (2013-01-04 to 2013-01-25) | 4 | +45.4% | +40.3% to +45.6% | 4 | 2 | +15.9% | 0 |
| FY13E $1.9 (the Q4 2012 release's $1.85-1.95) (2013-02-01 to 2013-12-31) | 49 | +29.5% | +16.4% to +42.2% | 17 | 23 | +16.4% | 23 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +45.4% | +40.3% to +45.6% | 4 | 2 | +15.9% | 0 |
| latest print Q4 2012 (2013-02-01 to 2013-04-26) | 13 | +24.8% | +18.2% to +42.2% | 4 | 1 | +12.5% | 9 |
| latest print Q1 2013 (2013-05-03 to 2013-07-26) | 13 | +20.0% | +16.4% to +26.8% | 0 | 0 | +13.9% | 13 |
| latest print Q2 2013 (2013-08-02 to 2013-10-18) | 12 | +33.4% | +22.1% to +38.4% | 6 | 11 | +21.9% | 1 |
| latest print Q3 2013 (2013-10-25 to 2013-12-31) | 11 | +34.8% | +30.8% to +39.2% | 7 | 11 | +22.4% | 0 |
3y (53 dates with one): 34 of 53 cleared, 51 beat SPY; range +37.3% to +74.3%
1y range 2.6 35.6 excess 2y -20.3 23.3
drawdown -16.2 -12.1

# XEL 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 208 models were built, validated, firewalled, documented, committed and pushed
(retro/README.md, "XEL 2014-2017"), and after the outcomes were computed. These are hypotheses for the live model, to be tested on other
tickers and periods; none may feed `retro/facts/XEL.json`, `retro/build_xel.py`, the engine or any rule of any ticker (CLAUDE.md,
"Tickers are separate"). Tables: `python3 retro/generators/xel/findings_tables.py 2014,2015,2016,2017` (2-year total returns from
`outcome.json`; "call held" is `call_check_2y`).

## What happened, in one paragraph

The stock (as traded) went from $28.25 on 2014-01-10 to $51.36 on 2017-12-01 and $48.11 on 2017-12-29. Every one of the 208 dates was RICH and every one
made money over two years: +6.6% to +60.5%, median +34.8%, dividends in. 124 cleared the 15%/yr hurdle and 162 beat SPY. The call (miss the hurdle and lag
SPY) held on 44 of 208: 0 of 51 dates in 2014, 1 of 53 in 2015, 43 of 52 in 2016, 0 of 52 in 2017. All 208 landed at XBULL. The deepest fall inside a
two-year window was 18.7%.

## Observations (hypotheses)

1. **RICH was wrong here, and by a lot.** 164 of 208 calls failed. The class read the multiple against XEL's own ten years (median 14.3-14.8x), and the multiple
   left that range: 14.9x on the first date, 21.0x on the last. Between them the price rose 70%, the current-year EPS 21% and the P/E 41%, so about two thirds of the
   gain was the multiple, the one input the rule expects to fall back.
2. **Within RICH, the P/E still ordered the dates.** Under 16x: 43 dates, median +43.8%, all cleared the hurdle and all beat SPY. 16-17x: 41 dates, +42.1%, 33 cleared, all
   beat SPY. At 18x and more: 99 dates, 36 cleared, 61 beat SPY. The rank correlation of the P/E with the two-year return is -0.60, with the excess over
   SPY -0.72. It fades with height: in 2017 alone it is -0.06 and -0.15, and all 17 dates at 21x and more beat SPY.
3. **The held calls are one episode.** 43 of the 44 run from 2016-01-15 to 2016-11-04. The stock still returned +6.6% to +31.4% on them; SPY returned more. In
   November and December 2016 the same class, at the same P/E, went back to beating SPY. That is a statement about the index in 2016-2018 as much as about XEL.
4. **The legacy tier carried a little that the class did not.** The 22 dates above AVOID (15 WATCHLIST, 7 ACCUMULATE) all cleared the hurdle and all beat SPY, against 102 and
   140 of the 186 AVOID dates. But they are also the low-P/E dates of 2014 and mid-2015 (14.5-16.1x), so this may be observation 2 again; the ACCUMULATE dates rest on one
   cold quarter's +15.1% revenue growth.
5. **BASE on one quarter's revenue misled.** It ran from +13.3%/yr to -11.5%/yr while the ongoing EPS rose every year ($1.95, $2.03, $2.09, $2.21). Its rank correlation with the
   two-year return changes sign from year to year (+0.65 in 2014, -0.63 in 2015, +0.66 in 2016, +0.29 in 2017). The same hypothesis as in 2008-2013: for a
   utility that passes fuel through, quarterly revenue is noise.
6. **The guides were steady and slightly low.** The year's ongoing EPS beat the opening midpoint each time: $1.95 against $1.90 (FY2013), $2.03 against $1.975, $2.09 against $2.075, $2.21
   against $2.195. Narrowing the range never moved a class.
7. **The one-off readings carried nothing** (GAAP for 2013 and 2015: 0 classes), Monticello included.
8. Profile drift: today's profile reads XEL as DURABLE, risk 1; the filings of these dates gave DURABLE, risk 2 and no theme in scope. Nothing of it enters any model.

These are 208 overlapping two-year windows over one re-rating: two or three independent observations at most, not 208.

## What could be used, if it holds elsewhere

- **Don't sell a steady compounder on RICH alone.** When EPS rises 4-6% a year and lands on its guide, a P/E just above its own median (here under 17x against 14.5x) was still a good
  entry: 84 dates, 76 cleared the hurdle, all beat SPY. To test on other regulated utilities, counted by episode.
- **Read the P/E level and the class apart.** Once a stock is RICH for a year, the class adds nothing; the level still ordered the dates until about 18x.
- **Add a guide-based growth check beside BASE** for businesses that pass costs through. In a live model only; the frozen rule stays as it is here.
- **What would have hurt:** the same reading in a de-rating. This range holds none, so nothing here shows what buying at 20x costs when the multiple falls back.

## Tables

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2014-01-10 to 2014-07-25) | 11 | +45.2% | +36.8% to +50.1% | 11 | 11 | +20.2% | 0 |
| class RICH, legacy tier AVOID (2014-02-14 to 2014-12-26) | 33 | +38.4% | +18.4% to +50.4% | 22 | 33 | +19.6% | 0 |
| class RICH, legacy tier ACCUMULATE (2014-05-02 to 2014-06-13) | 7 | +42.0% | +38.0% to +47.4% | 7 | 7 | +19.0% | 0 |
| FY13E $1.9 (the Q4 2012 release's $1.85-1.95) (2014-01-10 to 2014-01-24) | 3 | +38.2% | +36.8% to +39.4% | 3 | 3 | +23.3% | 0 |
| FY14E $1.975 (the Q4 2013 release's $1.90-2.05) (2014-01-31 to 2014-10-24) | 39 | +42.0% | +30.1% to +50.4% | 37 | 39 | +19.4% | 0 |
| FY14E $2.0 (the Q3 2014 release's $1.95-2.05) (2014-10-31 to 2014-12-26) | 9 | +24.4% | +18.4% to +30.2% | 0 | 9 | +19.0% | 0 |
| latest print Q3 2013 (2014-01-10 to 2014-01-24) | 3 | +38.2% | +36.8% to +39.4% | 3 | 3 | +23.3% | 0 |
| latest print Q4 2013 (2014-01-31 to 2014-04-25) | 13 | +41.6% | +30.4% to +46.7% | 12 | 13 | +16.8% | 0 |
| latest print Q1 2014 (2014-05-02 to 2014-07-25) | 13 | +45.1% | +38.0% to +50.1% | 13 | 13 | +19.1% | 0 |
| latest print Q2 2014 (2014-08-01 to 2014-10-24) | 13 | +41.1% | +30.1% to +50.4% | 12 | 13 | +25.2% | 0 |
| latest print Q3 2014 (2014-10-31 to 2014-12-26) | 9 | +24.4% | +18.4% to +30.2% | 0 | 9 | +19.0% | 0 |
3y (51 dates with one): 49 of 51 cleared, 51 beat SPY; range +40.9% to +71.5%
1y range 1.2 38.8 excess 2y 5.9 40.0
drawdown -16.2 -16.2

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 49 | +42.8% | +15.1% to +60.5% | 40 | 47 | +23.9% | 1 |
| class RICH, legacy tier WATCHLIST (2015-06-05 to 2015-09-04) | 4 | +56.2% | +52.5% to +59.6% | 4 | 4 | +32.6% | 0 |
| FY14E $2.0 (the Q3 2014 release's $1.95-2.05) (2015-01-02 to 2015-01-23) | 4 | +18.7% | +15.1% to +20.0% | 0 | 3 | +13.0% | 0 |
| FY15E $2.075 (the Q4 2014 release's $2.00-2.15) (2015-01-30 to 2015-10-23) | 39 | +42.8% | +15.6% to +60.5% | 34 | 38 | +23.6% | 1 |
| FY15E $2.1 (the Q3 2015 release's $2.05-2.15) (2015-10-30 to 2015-12-31) | 10 | +49.6% | +41.8% to +55.1% | 10 | 10 | +29.6% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | +18.7% | +15.1% to +20.0% | 0 | 3 | +13.0% | 0 |
| latest print Q4 2014 (2015-01-30 to 2015-04-24) | 13 | +35.6% | +15.6% to +39.0% | 8 | 12 | +19.8% | 1 |
| latest print Q1 2015 (2015-05-01 to 2015-07-24) | 13 | +46.8% | +39.8% to +56.2% | 13 | 13 | +27.6% | 0 |
| latest print Q2 2015 (2015-07-31 to 2015-10-23) | 13 | +44.5% | +40.7% to +60.5% | 13 | 13 | +24.9% | 0 |
| latest print Q3 2015 (2015-10-30 to 2015-12-31) | 10 | +49.6% | +41.8% to +55.1% | 10 | 10 | +29.6% | 0 |
3y (53 dates with one): 13 of 53 cleared, 40 beat SPY; range +31.1% to +65.4%
1y range 0.4 40.5 excess 2y -2.9 35.6
drawdown -16.2 -15.0

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +20.7% | +6.6% to +42.9% | 7 | 8 | +14.8% | 43 |
| FY15E $2.1 (the Q3 2015 release's $2.05-2.15) (2016-01-08 to 2016-01-22) | 3 | +31.4% | +31.1% to +38.0% | 1 | 0 | +28.0% | 2 |
| FY16E $2.195 (the Q4 2015 release's $2.12-2.27) (2016-01-29 to 2016-10-21) | 39 | +17.4% | +6.6% to +30.3% | 0 | 0 | +14.1% | 39 |
| FY16E $2.195 (the Q3 2016 release's $2.17-2.22) (2016-10-28 to 2016-12-30) | 10 | +37.1% | +25.5% to +42.9% | 6 | 8 | +16.8% | 2 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +31.4% | +31.1% to +38.0% | 1 | 0 | +28.0% | 2 |
| latest print Q4 2015 (2016-01-29 to 2016-05-06) | 15 | +17.8% | +13.0% to +24.8% | 0 | 0 | +17.7% | 15 |
| latest print Q1 2016 (2016-05-10 to 2016-07-29) | 12 | +12.3% | +6.6% to +17.4% | 0 | 0 | +9.3% | 12 |
| latest print Q2 2016 (2016-08-04 to 2016-10-21) | 12 | +22.8% | +15.6% to +30.3% | 0 | 0 | +13.1% | 12 |
| latest print Q3 2016 (2016-10-28 to 2016-12-30) | 10 | +37.1% | +25.5% to +42.9% | 6 | 8 | +16.8% | 2 |
3y (52 dates with one): 23 of 52 cleared, 42 beat SPY; range +42.7% to +73.7%
1y range 5.6 36.2 excess 2y -32.0 20.5
drawdown -18.7 -15.0

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +33.5% | +24.9% to +44.7% | 33 | 52 | +12.6% | 0 |
| FY16E $2.195 (the Q3 2016 release's $2.17-2.22) (2017-01-06 to 2017-01-27) | 4 | +30.7% | +25.8% to +31.4% | 0 | 4 | +15.0% | 0 |
| FY17E $2.3 (the Q4 2016 release's $2.25-2.35) (2017-02-03 to 2017-10-20) | 38 | +34.3% | +24.9% to +44.7% | 29 | 38 | +10.4% | 0 |
| FY17E $2.295 (the Q3 2017 release's $2.27-2.32) (2017-10-27 to 2017-12-29) | 10 | +28.7% | +25.7% to +39.4% | 4 | 10 | +15.1% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-01-27) | 4 | +30.7% | +25.8% to +31.4% | 0 | 4 | +15.0% | 0 |
| latest print Q4 2016 (2017-02-03 to 2017-04-21) | 12 | +34.2% | +28.7% to +35.7% | 10 | 12 | +10.2% | 0 |
| latest print Q1 2017 (2017-04-28 to 2017-07-21) | 13 | +32.3% | +24.9% to +39.5% | 7 | 13 | +9.7% | 0 |
| latest print Q2 2017 (2017-07-28 to 2017-10-20) | 13 | +35.1% | +31.1% to +44.7% | 12 | 13 | +12.3% | 0 |
| latest print Q3 2017 (2017-10-27 to 2017-12-29) | 10 | +28.7% | +25.7% to +39.4% | 4 | 10 | +15.1% | 0 |
3y (52 dates with one): 26 of 52 cleared, 47 beat SPY; range +31.1% to +78.6%
1y range -6.7 17.9 excess 2y 0.7 23.1
drawdown -18.7 -12.4

# XEL 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models were built, validated, firewalled, committed and pushed
(retro/README.md, "XEL 2018-2021"), and after the outcomes were computed. These are hypotheses for the live model, to be tested on other
tickers and periods; none may feed `retro/facts/XEL.json`, `retro/build_xel.py`, the engine or any rule of any ticker (CLAUDE.md,
"Tickers are separate"). Tables: `python3 retro/generators/xel/findings_tables.py 2018,2019,2020,2021` (2-year total returns from
`outcome.json`; "call held" is `call_check_2y`).

## What happened, in one paragraph

The stock (weekly closes on the built dates) went from $46.79 on 2018-01-05, through a low of $42.44 on 2018-02-08 and a high of $74.08 on
2020-11-13, to $67.70 on 2021-12-31. 173 of the 209 dates made money over two years (-14.4% to +69.3%, dividends in), 73 beat SPY and 59
cleared the 15%/yr hurdle (49 of 52 in 2018, 8 of 52 in 2019, 2 of 53 in 2020, none in 2021). The models said RICH on 194 dates, FAIR on
13 and CHEAP on 2; calls held on 121 of 209 (RICH 108 of 194, FAIR 13 of 13, CHEAP 0 of 2).

## Observations (hypotheses)

1. **RICH was the same call for four years, wrong in 2018 and right from 2019.** 2018: 2 of 52 held (median +51.6% in two years, 47 beat
   SPY); 2019: 44 of 52; 2020: 47 of 53; 2021: 15 of 37. In 2018 the stock already stood at the 77th-98th percentile of its own ten years
   and went on to 25-27x by 2020. Hypothesis: a standing RICH says little about when; its hit rate follows how the market rates
   utilities more than XEL's own results.
2. **The two CHEAP calls failed, and both rest on a pass-through.** 2021-10-01 and 2021-10-08 returned -3.0% and -2.1% in two years. All 15
   dates that are not RICH come from 2021's +26.0% and +18.6% revenue growth, gas and power costs billed to customers; at 0% growth every
   one is RICH. Against that reading, FAIR held on all 13 (-5.3% to +1.8%), and the 7 RICH dates of the same weeks did worse (median
   -10.0%) than the FAIR and CHEAP ones, so the lift did rank those weeks, at $62-71 against $68-71. Hypothesis (the
   2008-2009 and 2010-2013 one, again): for a utility that guides EPS a year ahead, revenue growth is the wrong BASE input, and
   it errs most when fuel prices move.
3. **The guides were reached every year:** the actual EPS was $2.30 against a last midpoint of $2.295 (2017), $2.47 against $2.47, $2.64
   against $2.625 and $2.79 against $2.78. The guide was the steady input again; each year's first midpoint was met or beaten, by five
   cents at most.
4. **The March 2020 low still read RICH, the legacy tier easing only to WATCHLIST.** 2020-03-20 ($50.63, 18.2x) returned +43.0%, the year's best and
   above the hurdle, yet 56 points behind SPY: a defensive stock bought at the low lagged the market.
5. **The one-off readings carried little:** GAAP for 2017 moves 4 classes, all in 2021, through the growth rates the year sets.
6. Scenario landings at two years: XBULL 151, BASE 24, BULL 22, BEAR 12. Profile drift: today's profile reads XEL as DURABLE, risk 1; on
   these dates the filings gave DURABLE, risk 2 and no theme in scope. Nothing of it enters any model.

## Tables

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +51.6% | +21.6% to +69.3% | 49 | 47 | +36.1% | 2 |
| FY17E $2.295 (the Q3 2017 release's $2.27-2.32) (2018-01-05 to 2018-02-02) | 5 | +51.8% | +40.7% to +62.6% | 5 | 5 | +31.5% | 0 |
| FY18E $2.42 (the Q4 2017 release's $2.37-2.47) (2018-02-08 to 2018-07-20) | 24 | +49.8% | +21.6% to +69.3% | 23 | 24 | +39.0% | 0 |
| FY18E $2.46 (the Q2 2018 release's $2.41-2.51) (2018-07-27 to 2018-10-19) | 13 | +52.6% | +47.3% to +61.4% | 13 | 13 | +34.1% | 0 |
| FY18E $2.47 (the Q3 2018 release's $2.45-2.49) (2018-10-26 to 2018-12-28) | 10 | +40.9% | +28.6% to +57.3% | 8 | 5 | +30.6% | 2 |
| latest print Q3 2017 (2018-01-05 to 2018-02-02) | 5 | +51.8% | +40.7% to +62.6% | 5 | 5 | +31.5% | 0 |
| latest print Q4 2017 (2018-02-08 to 2018-04-20) | 11 | +50.3% | +21.6% to +69.3% | 10 | 11 | +39.6% | 0 |
| latest print Q1 2018 (2018-04-27 to 2018-07-20) | 13 | +45.7% | +39.9% to +64.2% | 13 | 13 | +38.9% | 0 |
| latest print Q2 2018 (2018-07-27 to 2018-10-19) | 13 | +52.6% | +47.3% to +61.4% | 13 | 13 | +34.1% | 0 |
| latest print Q3 2018 (2018-10-26 to 2018-12-28) | 10 | +40.9% | +28.6% to +57.3% | 8 | 5 | +30.6% | 2 |
3y (52 dates with one): 30 of 52 cleared, 22 beat SPY; range +31.2% to +73.3%
1y range 6.9 43.9 excess 2y -22.6 62.2
drawdown -29.7 -10.6

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +17.6% | +0.6% to +42.3% | 8 | 0 | +12.6% | 44 |
| FY18E $2.47 (the Q3 2018 release's $2.45-2.49) (2019-01-04 to 2019-01-25) | 4 | +38.2% | +34.7% to +42.3% | 4 | 0 | +35.2% | 0 |
| FY19E $2.6 (the Q4 2018 release's $2.55-2.65) (2019-02-01 to 2019-10-18) | 38 | +18.5% | +0.6% to +34.9% | 4 | 0 | +13.8% | 34 |
| FY19E $2.625 (the Q3 2019 release's $2.60-2.65) (2019-10-25 to 2019-12-27) | 10 | +11.4% | +7.1% to +14.0% | 0 | 0 | +6.9% | 10 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | +38.2% | +34.7% to +42.3% | 4 | 0 | +35.2% | 0 |
| latest print Q4 2018 (2019-02-01 to 2019-04-18) | 12 | +22.6% | +13.8% to +34.9% | 1 | 0 | +19.6% | 11 |
| latest print Q1 2019 (2019-04-26 to 2019-07-26) | 14 | +23.7% | +14.7% to +32.8% | 3 | 0 | +13.8% | 11 |
| latest print Q2 2019 (2019-08-02 to 2019-10-18) | 12 | +12.9% | +0.6% to +20.4% | 0 | 0 | +6.3% | 12 |
| latest print Q3 2019 (2019-10-25 to 2019-12-27) | 10 | +11.4% | +7.1% to +14.0% | 0 | 0 | +6.9% | 10 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +3.0% to +51.6%
1y range -8.4 36.1 excess 2y -53.1 -8.3
drawdown -29.7 -29.7

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 52 | +11.5% | -14.4% to +34.9% | 1 | 4 | +2.5% | 47 |
| class RICH, legacy tier WATCHLIST (2020-03-20 to 2020-03-20) | 1 | +43.0% | +43.0% to +43.0% | 1 | 0 | +33.5% | 0 |
| FY19E $2.625 (the Q3 2019 release's $2.60-2.65) (2020-01-03 to 2020-01-24) | 4 | +14.1% | +5.7% to +17.2% | 0 | 0 | +6.0% | 4 |
| FY20E $2.78 (the Q4 2019 release's $2.73-2.83) (2020-01-31 to 2020-10-23) | 39 | +14.5% | -14.4% to +43.0% | 2 | 0 | +1.9% | 37 |
| FY20E $2.78 (the Q3 2020 release's $2.75-2.81) (2020-10-30 to 2020-12-31) | 10 | +10.8% | -5.5% to +14.8% | 0 | 4 | +5.3% | 6 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +14.1% | +5.7% to +17.2% | 0 | 0 | +6.0% | 4 |
| latest print Q4 2019 (2020-01-31 to 2020-05-01) | 14 | +16.1% | -1.8% to +43.0% | 1 | 0 | +2.5% | 13 |
| latest print Q1 2020 (2020-05-08 to 2020-07-24) | 12 | +19.0% | +5.6% to +34.9% | 1 | 0 | +7.6% | 11 |
| latest print Q2 2020 (2020-07-31 to 2020-10-23) | 13 | +11.3% | -14.4% to +17.1% | 0 | 0 | -0.9% | 13 |
| latest print Q3 2020 (2020-10-30 to 2020-12-31) | 10 | +10.8% | -5.5% to +14.8% | 0 | 4 | +5.3% | 6 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -13.7% to +44.2%
1y range -12.3 27.9 excess 2y -56.7 7.8
drawdown -29.7 -22.3

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 27 | +5.1% | -12.1% to +18.8% | 0 | 19 | +3.5% | 7 |
| class RICH, legacy tier WATCHLIST (2021-04-30 to 2021-09-10) | 10 | -3.1% | -13.4% to +3.4% | 0 | 2 | -2.5% | 8 |
| class FAIR, legacy tier WATCHLIST (2021-05-28 to 2021-05-28) | 1 | -3.8% | -3.8% to -3.8% | 0 | 0 | -2.6% | 1 |
| class FAIR, legacy tier ACCUMULATE (2021-06-04 to 2021-10-22) | 12 | -1.4% | -5.3% to +1.8% | 0 | 1 | +0.9% | 12 |
| class CHEAP, legacy tier ACCUMULATE (2021-10-01 to 2021-10-08) | 2 | -2.1% | -3.0% to -2.1% | 0 | 0 | +4.3% | 0 |
| FY20E $2.78 (the Q3 2020 release's $2.75-2.81) (2021-01-08 to 2021-01-22) | 3 | +14.2% | +11.7% to +15.4% | 0 | 3 | +8.2% | 0 |
| FY21E $2.95 (the Q4 2020 release's $2.90-3.00) (2021-01-29 to 2021-10-22) | 39 | -1.1% | -13.4% to +18.8% | 0 | 15 | -0.3% | 22 |
| FY21E $2.96 (the Q3 2021 release's $2.94-2.98) (2021-10-29 to 2021-12-31) | 10 | -0.9% | -3.6% to +1.9% | 0 | 4 | -0.9% | 6 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | +14.2% | +11.7% to +15.4% | 0 | 3 | +8.2% | 0 |
| latest print Q4 2020 (2021-01-29 to 2021-04-23) | 13 | +12.3% | +4.5% to +18.8% | 0 | 12 | +10.8% | 0 |
| latest print Q1 2021 (2021-04-30 to 2021-07-23) | 13 | -1.2% | -4.4% to +3.4% | 0 | 2 | -1.4% | 11 |
| latest print Q2 2021 (2021-07-30 to 2021-10-22) | 13 | -5.3% | -13.4% to +0.6% | 0 | 1 | -1.4% | 11 |
| latest print Q3 2021 (2021-10-29 to 2021-12-31) | 10 | -0.9% | -3.6% to +1.9% | 0 | 4 | -0.9% | 6 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -16.9% to +20.5%
1y range -7.8 19.1 excess 2y -15.8 11.4
drawdown -28.9 -25.2

<!-- XEL 2022-2026 findings go here -->

<!-- XEL all years findings go here -->
