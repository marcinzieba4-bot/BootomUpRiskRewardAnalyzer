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

<!-- XEL 2014-2017 findings go here -->

<!-- XEL 2018-2021 findings go here -->

<!-- XEL 2022-2026 findings go here -->

<!-- XEL all years findings go here -->
