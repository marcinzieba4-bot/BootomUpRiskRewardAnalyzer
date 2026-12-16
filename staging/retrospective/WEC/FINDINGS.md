# WEC 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "WEC"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/WEC.json`, `retro/build_wec.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/wec/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`).

## What happened, in one paragraph

The stock (as traded) held $43-48 through most of 2008, touched $37-38 in October 2008 and March and May 2009, and ended 2009 at $49.83.
Every one of the 105 dates made money over two years (+7.1% to +78.6%, dividends in), 89 beat SPY, and 70 cleared the 15%/yr hurdle
(17 of the 52 dates of 2008, all 53 of 2009). The models said RICH on 65 dates, FAIR on 35 and CHEAP on 5; calls held on 14 of 105 (CHEAP 5
of 5, FAIR 9 of 35, RICH 0 of 65).

## Observations (hypotheses)

1. **The RICH calls were wrong in sign on all 65 dates** (+7.1% to +57.3% over two years; 43 cleared the hurdle, 57 beat SPY). The multiple
   was near its own median (14.1-16.9x against 15.5-16.0x), so RICH came from Ratio B, not the price: BEAR is -29.1%/yr on every date,
   2000's $1.27 against 1999's $1.79, a year with the WICOR merger's costs and shares and, as the latest filings print it, on net income with
   a manufacturing business the company had since sold. Hypothesis, as in the AEP and EIX findings: a bear built on the decade's worst
   year reaches back into a different company (pre-merger, pre-divestiture) and overstates a regulated utility's downside; a bear measured
   on the years since the last change of what the company consolidates would have been milder (excluding 2000 moves 19 classes, 8 of them
   RICH to FAIR and 6 FAIR to CHEAP).
2. **The CHEAP calls of the 2009 lows all held** (5 of 5: +66.0% to +78.6%, 12.3-13.0x the last full year's $3.03, the 2nd-4th percentile
   of the stock's own range): the multiple at its own trough carried the call, as the EPP floor of 13x says it should.
3. **BASE on reported revenue misled again** (the WMB, EIX and AEP hypothesis): the 2009 prints' revenue fell 2-11% with lower fuel
   costs passed through to customers, so BASE read -11.0%/yr and -3.6%/yr and every date from 2009-08-07 was RICH, while the company's
   EPS guide rose from FY08's $3.03 to $3.10 and $3.145; those 22 dates returned +39.1% to +58.4% over two years. For a utility whose revenue
   carries fuel and purchased-power pass-through, the EPS guide (or rate base growth) is the steadier forward input.
4. **The FAIR calls of 2008 failed against the class but not the market** (0 of 17 held; +9.8% to +60.6%, all 17 beat SPY): a regulated
   utility at its median multiple fell far less than the index in the 2008-2009 crash. FAIR against a 15% hurdle is a hard call to hold
   for a defensive stock when the market halves.
5. **The FY2009 guide given only on the call cost little** (5 classes with no guide used at all): from 2009-02-04 to 2009-07-24 the
   models read FY08's $3.03 against the then unfiled $3.05-3.15, a 1-4% difference.
6. Scenario landings at two years: BULL 75, BASE 30, none at BEAR or XBULL. Profile drift: today's profile reads WEC as DURABLE, risk 1
   (a regulated Wisconsin utility); on these dates the filings gave DURABLE, risk 2 and no theme. Nothing of it enters a model.

## Tables
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2008-01-04 to 2008-10-24) | 10 | +27.6% | +9.8% to +60.6% | 4 | 10 | +10.1% | 0 |
| class RICH, legacy tier AVOID (2008-02-06 to 2008-12-26) | 33 | +24.6% | +7.1% to +51.0% | 11 | 32 | +4.9% | 0 |
| class FAIR, legacy tier AVOID (2008-02-29 to 2008-07-03) | 7 | +20.1% | +16.9% to +22.1% | 0 | 7 | +2.3% | 0 |
| class RICH, legacy tier WATCHLIST (2008-11-21 to 2008-12-19) | 2 | +52.2% | +49.8% to +52.2% | 2 | 1 | +29.0% | 0 |
| FY07E $2.58 (last full year, FY06) (2008-01-04 to 2008-02-01) | 5 | +12.2% | +9.8% to +17.6% | 0 | 5 | -6.9% | 0 |
| FY08E $2.85 (the 8-K of 2008-01-18 (Item 7.01)'s $2.80-2.90) (2008-02-06 to 2008-12-26) | 47 | +24.6% | +7.1% to +60.6% | 17 | 45 | +5.2% | 0 |
| latest print Q3 2007 (2008-01-04 to 2008-02-01) | 5 | +12.2% | +9.8% to +17.6% | 0 | 5 | -6.9% | 0 |
| latest print Q4 2007 (2008-02-06 to 2008-04-25) | 12 | +17.0% | +10.5% to +22.1% | 0 | 12 | +0.2% | 0 |
| latest print Q1 2008 (2008-04-30 to 2008-07-25) | 13 | +16.0% | +7.1% to +33.8% | 1 | 13 | -1.0% | 0 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | +32.7% | +24.6% to +60.6% | 7 | 13 | +9.5% | 0 |
| latest print Q3 2008 (2008-10-30 to 2008-12-26) | 9 | +47.9% | +42.4% to +52.2% | 9 | 7 | +26.5% | 0 |
3y (52 dates with one): 14 of 52 cleared, 52 beat SPY; range +30.7% to +80.9%
1y range -20.1 23.1 excess 2y -4.8 42.1
drawdown -25.5 -20.4

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2009-01-02 to 2009-12-31) | 29 | +46.0% | +35.4% to +57.3% | 29 | 23 | +33.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2009-02-20 to 2009-07-31) | 18 | +58.9% | +46.5% to +66.1% | 18 | 12 | +42.0% | 9 |
| class CHEAP, legacy tier ACCUMULATE (2009-03-06 to 2009-05-22) | 4 | +78.2% | +66.3% to +78.6% | 4 | 2 | +53.9% | 4 |
| class CHEAP, legacy tier WATCHLIST (2009-05-06 to 2009-05-06) | 1 | +66.0% | +66.0% to +66.0% | 1 | 1 | +45.0% | 1 |
| class RICH, legacy tier WATCHLIST (2009-10-30 to 2009-10-30) | 1 | +58.4% | +58.4% to +58.4% | 1 | 1 | +39.6% | 0 |
| FY08E $2.85 (the 8-K of 2008-01-18 (Item 7.01)'s $2.80-2.90) (2009-01-02 to 2009-01-30) | 5 | +43.4% | +41.3% to +45.4% | 5 | 1 | +26.1% | 0 |
| FY09E $3.03 (last full year, FY08) (2009-02-04 to 2009-07-24) | 25 | +59.4% | +35.4% to +78.6% | 25 | 15 | +42.8% | 13 |
| FY09E $3.1 (the Q2 2009 release's $3.05-3.15) (2009-07-31 to 2009-10-23) | 13 | +47.9% | +39.1% to +55.9% | 13 | 13 | +34.9% | 1 |
| FY09E $3.1 (the Q3 2009 release's $3.05-3.15) (2009-10-30 to 2009-12-18) | 8 | +52.9% | +44.8% to +58.4% | 8 | 8 | +36.3% | 0 |
| FY09E $3.145 (the 8-K of 2009-12-22 (Items 7.01 and 8.01)'s $3.12-3.17) (2009-12-24 to 2009-12-31) | 2 | +47.7% | +46.5% to +47.7% | 2 | 2 | +24.6% | 0 |
| latest print Q3 2008 (2009-01-02 to 2009-01-30) | 5 | +43.4% | +41.3% to +45.4% | 5 | 1 | +26.1% | 0 |
| latest print Q4 2008 (2009-02-04 to 2009-05-01) | 13 | +56.1% | +35.4% to +67.0% | 13 | 3 | +38.8% | 8 |
| latest print Q1 2009 (2009-05-06 to 2009-07-24) | 12 | +63.6% | +54.3% to +78.6% | 12 | 12 | +45.5% | 5 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +47.9% | +39.1% to +55.9% | 13 | 13 | +34.9% | 1 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +50.3% | +44.8% to +58.4% | 10 | 10 | +36.0% | 0 |
3y (53 dates with one): 53 of 53 cleared, 46 beat SPY; range +58.6% to +115.4%
1y range 9.1 40.4 excess 2y -33.0 39.5
drawdown -20.4 -10.8
landing {'BASE': 30, 'BULL': 75}

# WEC 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models were built, validated, firewalled, committed and pushed
(retro/README.md, "WEC 2010-2013"), and after the outcomes were computed. These are hypotheses for the live model, to be tested on other
tickers and periods; none may feed `retro/facts/WEC.json`, `retro/build_wec.py`, the engine or any rule of any ticker (CLAUDE.md,
"Tickers are separate"). Tables: `python3 retro/generators/wec/findings_tables.py 2010,2011,2012,2013` (2-year total returns from
`outcome.json`; "call held" is `call_check_2y`).

## What happened, in one paragraph

The stock (as traded) rose from $49.77 on 2010-01-08 to $60.49 in November 2010, split 2-for-1 on 2011-03-02 (about $29.6 after it), and
climbed to $44.34 in May 2013 before ending 2013 at $41.34. Every one of the 209 dates made money over two years (+15.9% to +67.0%,
dividends in), 118 beat SPY and 132 cleared the 15%/yr hurdle (46 of 52 in 2010, 49 of 52 in 2011, 22 of 52 in 2012, 15 of 53 in 2013).
The models said RICH on 88 dates, FAIR on 75 and CHEAP on 46; calls held on 121 of 209 (CHEAP 41 of 46, RICH 47 of 88, FAIR 33 of 75).

## Observations (hypotheses)

1. **The CHEAP calls held on 41 of 46** (+21.4% to +65.7% over two years; 35 cleared the hurdle, 28 beat SPY), though most of them sat
   near or above the stock's own median multiple: the 14 dates after the Q3 2010 print (15.5-16.0x, the 54th-68th percentile; all 14 beat
   SPY) and the 29 of 2012-January 2013 (15.1-16.7x, the 45th-86th percentile; 24 held, 20 of 25 in 2012 cleared the hurdle but only 7
   beat SPY). Both runs rest on the margin signals at XBULL (operating margin +569bp to +806bp against the year-ago quarter) while
   reported revenues moved with fuel and gas costs. Hypothesis: for a regulated utility the margin-change signals carry as much of the
   class as the multiple; whether that is skill or a pass-through artefact is untested (the signals at BEAR move 121 classes, at XBULL 96).
2. **The RICH calls of 2010 were wrong in sign** (0 of 9 held: +35.5% to +61.8%, all 9 cleared the hurdle and beat SPY; 3 of the 9 of 2011
   held), **those of 2012-2013 mostly right** (44 of 70 held; 13 of 70 cleared the hurdle). The 2013 RICH run (49 dates at 16.3-18.2x, the 78th-97th percentile, BEAR at the 0%
   cap from 2012-02-03) is the series' first long run where the price, not the bear year, set the class, and it held on 25 of 49: returns
   of +15.9% to +49.1% beat SPY on 22 but cleared the hurdle on only 11.
3. **The FAIR calls of 2010-2011 held on 31 of 69** though all 69 cleared the hurdle: FAIR against a 15% hurdle fails whenever a
   defensive stock compounds faster (the 2008-2009 hypothesis 4, again).
4. **The guides mattered more than any other call** (no EPS guide moves 111 classes): WEC raised its range within each year of 2010-2013
   (FY2010 $3.70 to $3.775, FY2011 $2.075 to $2.145, FY2012 $2.265 to $2.32, FY2013 $2.43 to $2.455), so the current-FY EPS stood above the
   last full year's on every date. The investor presentations' ranges, read here for the first time, moved 18 classes (2011-11-04 to
   2013-01-25); with hindsight the later, higher ranges were the right ones to read (each year's actual EPS landed at or above the top of
   the range: $3.84, $2.18, $2.35), a hypothesis about filed presentations generally, not a rule.
5. **The split did not disturb the series** (the window's percentiles and median are the same on 2011-02-25 and 2011-03-04: 15.3x), as
   the per-share facts are restated on their own publication dates.
6. Scenario landings at two years: BULL 183, BASE 25, XBULL 1, none at BEAR. Profile drift: today's profile reads WEC as DURABLE, risk 1
   (a regulated Wisconsin utility with data-center load); on these dates the filings gave DURABLE, risk 2 and no theme. Nothing of it
   enters a model.

## Tables
## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-10-22) | 5 | +46.0% | +35.5% to +47.5% | 5 | 5 | +25.2% | 0 |
| class FAIR, legacy tier ACCUMULATE (2010-02-03 to 2010-07-02) | 15 | +48.8% | +43.6% to +67.0% | 15 | 15 | +29.2% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2010-02-12 to 2010-12-31) | 5 | +49.9% | +31.6% to +65.7% | 4 | 5 | +31.2% | 5 |
| class FAIR, legacy tier WATCHLIST (2010-04-23 to 2010-09-17) | 10 | +47.7% | +38.7% to +59.5% | 10 | 10 | +25.7% | 5 |
| class RICH, legacy tier WATCHLIST (2010-05-05 to 2010-07-23) | 4 | +58.2% | +45.9% to +61.8% | 4 | 4 | +27.9% | 0 |
| class FAIR, legacy tier AVOID (2010-09-03 to 2010-10-15) | 5 | +38.6% | +35.4% to +39.8% | 5 | 5 | +23.3% | 5 |
| class CHEAP, legacy tier WATCHLIST (2010-10-27 to 2010-12-23) | 8 | +31.3% | +28.4% to +35.1% | 3 | 8 | +22.6% | 8 |
| FY09E $3.145 (the 8-K of 2009-12-22 (Items 7.01 and 8.01)'s $3.12-3.17) (2010-01-08 to 2010-01-29) | 4 | +46.6% | +43.4% to +47.5% | 4 | 4 | +27.8% | 0 |
| FY10E $3.7 (the 8-K of 2009-12-22 (Items 7.01 and 8.01)'s $3.65-3.75) (2010-02-03 to 2010-04-30) | 13 | +47.7% | +43.6% to +51.2% | 13 | 13 | +28.1% | 2 |
| FY10E $3.7 (the Q1 2010 release's $3.65-3.75) (2010-05-05 to 2010-07-23) | 12 | +59.5% | +45.9% to +67.0% | 12 | 12 | +31.2% | 1 |
| FY10E $3.725 (the Q2 2010 release's $3.70-3.75) (2010-07-30 to 2010-10-22) | 13 | +39.8% | +35.4% to +58.7% | 13 | 13 | +24.2% | 10 |
| FY10E $3.775 (the Q3 2010 release's $3.75-3.80) (2010-10-27 to 2010-12-31) | 10 | +31.6% | +28.4% to +35.2% | 4 | 10 | +23.6% | 10 |
| latest print Q3 2009 (2010-01-08 to 2010-01-29) | 4 | +46.6% | +43.4% to +47.5% | 4 | 4 | +27.8% | 0 |
| latest print Q4 2009 (2010-02-03 to 2010-04-30) | 13 | +47.7% | +43.6% to +51.2% | 13 | 13 | +28.1% | 2 |
| latest print Q1 2010 (2010-05-05 to 2010-07-23) | 12 | +59.5% | +45.9% to +67.0% | 12 | 12 | +31.2% | 1 |
| latest print Q2 2010 (2010-07-30 to 2010-10-22) | 13 | +39.8% | +35.4% to +58.7% | 13 | 13 | +24.2% | 10 |
| latest print Q3 2010 (2010-10-27 to 2010-12-31) | 10 | +31.6% | +28.4% to +35.2% | 4 | 10 | +23.6% | 10 |
3y (52 dates with one): 43 of 52 cleared, 37 beat SPY; range +49.0% to +92.2%
1y range 9.3 33.1 excess 2y 3.9 41.1
drawdown -12.5 -12.4

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2011-01-07 to 2011-01-07) | 1 | +35.6% | +35.6% to +35.6% | 1 | 1 | +27.0% | 1 |
| class CHEAP, legacy tier WATCHLIST (2011-01-14 to 2011-01-28) | 3 | +35.8% | +35.3% to +35.9% | 3 | 3 | +24.7% | 3 |
| class FAIR, legacy tier WATCHLIST (2011-02-03 to 2011-11-25) | 35 | +43.4% | +33.9% to +55.6% | 35 | 23 | +28.2% | 18 |
| class RICH, legacy tier AVOID (2011-05-04 to 2011-12-30) | 9 | +33.3% | +25.9% to +47.7% | 6 | 1 | +23.3% | 3 |
| class FAIR, legacy tier AVOID (2011-05-13 to 2011-07-22) | 4 | +43.1% | +34.1% to +44.4% | 4 | 4 | +25.4% | 3 |
| FY10E $3.775 (the Q3 2010 release's $3.75-3.80) (2011-01-07 to 2011-01-28) | 4 | +35.8% | +35.3% to +35.9% | 4 | 4 | +25.3% | 4 |
| FY11E $4.15 (the 8-K of 2010-12-28 (Item 7.01)'s $4.10-4.20) (2011-02-03 to 2011-02-25) | 4 | +43.8% | +42.7% to +44.6% | 4 | 4 | +28.1% | 0 |
| FY11E $2.075 (the 8-K of 2010-12-28 (Item 7.01)'s $2.05-2.10) (2011-03-04 to 2011-04-29) | 9 | +47.8% | +45.7% to +53.1% | 9 | 9 | +27.7% | 0 |
| FY11E $2.075 (the Q1 2011 release's $2.05-2.10) (2011-05-04 to 2011-08-26) | 17 | +43.1% | +34.1% to +55.6% | 17 | 15 | +27.1% | 14 |
| FY11E $2.12 (the investor presentation 8-K of 2011-09-02 (Item 7.01, exhibit 99.1)'s $2.10-2.14) (2011-09-02 to 2011-10-28) | 9 | +37.1% | +33.9% to +40.5% | 9 | 0 | +28.4% | 5 |
| FY11E $2.145 (the investor presentation 8-K of 2011-11-03 (Item 7.01, exhibit 99.1)'s $2.13-2.16) (2011-11-04 to 2011-12-30) | 9 | +33.3% | +25.9% to +39.6% | 6 | 0 | +24.4% | 5 |
| latest print Q3 2010 (2011-01-07 to 2011-01-28) | 4 | +35.8% | +35.3% to +35.9% | 4 | 4 | +25.3% | 4 |
| latest print Q4 2010 (2011-02-03 to 2011-04-29) | 13 | +46.2% | +42.7% to +53.1% | 13 | 13 | +28.0% | 0 |
| latest print Q1 2011 (2011-05-04 to 2011-07-22) | 12 | +42.7% | +34.1% to +47.7% | 12 | 12 | +27.0% | 9 |
| latest print Q2 2011 (2011-07-29 to 2011-10-21) | 13 | +39.6% | +33.9% to +55.6% | 13 | 3 | +29.5% | 10 |
| latest print Q3 2011 (2011-10-28 to 2011-12-30) | 10 | +33.8% | +25.9% to +39.6% | 7 | 0 | +24.4% | 5 |
3y (52 dates with one): 48 of 52 cleared, 28 beat SPY; range +50.4% to +73.5%
1y range 7.8 40.1 excess 2y -25.7 32.5
drawdown -12.8 -12.5

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-01-06 to 2012-01-27) | 4 | +28.4% | +24.5% to +28.7% | 0 | 0 | +21.4% | 4 |
| class RICH, legacy tier BUY (2012-02-03 to 2012-06-01) | 7 | +31.1% | +27.9% to +40.4% | 2 | 1 | +16.0% | 5 |
| class CHEAP, legacy tier BUY (2012-02-10 to 2012-12-28) | 25 | +38.7% | +21.4% to +57.8% | 20 | 7 | +21.3% | 20 |
| class RICH, legacy tier ACCUMULATE (2012-06-08 to 2012-08-10) | 6 | +25.4% | +17.0% to +28.8% | 0 | 0 | +10.5% | 6 |
| class RICH, legacy tier WATCHLIST (2012-07-06 to 2012-07-27) | 4 | +17.4% | +17.1% to +19.3% | 0 | 0 | +6.0% | 4 |
| class FAIR, legacy tier BUY (2012-08-17 to 2012-10-19) | 6 | +27.0% | +20.3% to +30.1% | 0 | 0 | +14.6% | 2 |
| FY11E $2.145 (the investor presentation 8-K of 2011-11-03 (Item 7.01, exhibit 99.1)'s $2.13-2.16) (2012-01-06 to 2012-01-27) | 4 | +28.4% | +24.5% to +28.7% | 0 | 0 | +21.4% | 4 |
| FY12E $2.18 (last full year, FY11) (2012-02-03 to 2012-02-03) | 1 | +29.4% | +29.4% to +29.4% | 0 | 0 | +20.2% | 1 |
| FY12E $2.265 (the investor presentation 8-K of 2012-02-09 (Item 7.01, exhibit 99.1)'s $2.24-2.29) (2012-02-10 to 2012-03-23) | 7 | +35.3% | +30.9% to +39.1% | 6 | 2 | +21.7% | 6 |
| FY12E $2.265 (the 8-K of 2012-03-29 (Item 7.01)'s $2.24-2.29) (2012-03-30 to 2012-04-27) | 5 | +40.4% | +38.4% to +42.5% | 5 | 5 | +19.8% | 4 |
| FY12E $2.265 (the Q1 2012 release's $2.24-2.29) (2012-05-02 to 2012-08-10) | 15 | +25.4% | +17.0% to +38.6% | 1 | 0 | +10.5% | 14 |
| FY12E $2.3 (the investor presentation 8-K of 2012-08-13 (Item 7.01, exhibit 99.1)'s $2.28-2.32) (2012-08-17 to 2012-11-01) | 12 | +27.1% | +20.3% to +37.1% | 2 | 0 | +15.3% | 4 |
| FY12E $2.32 (the investor presentation 8-K of 2012-11-07 (Item 7.01, exhibit 99.1)'s $2.31-2.33) (2012-11-09 to 2012-12-28) | 8 | +42.8% | +39.6% to +57.8% | 8 | 1 | +22.6% | 8 |
| latest print Q3 2011 (2012-01-06 to 2012-01-27) | 4 | +28.4% | +24.5% to +28.7% | 0 | 0 | +21.4% | 4 |
| latest print Q4 2011 (2012-02-03 to 2012-04-27) | 13 | +38.4% | +29.4% to +42.5% | 11 | 7 | +21.3% | 11 |
| latest print Q1 2012 (2012-05-02 to 2012-07-27) | 13 | +25.9% | +17.1% to +38.6% | 1 | 0 | +11.0% | 12 |
| latest print Q2 2012 (2012-08-02 to 2012-10-26) | 13 | +25.8% | +17.0% to +36.1% | 1 | 0 | +14.7% | 5 |
| latest print Q3 2012 (2012-11-01 to 2012-12-28) | 9 | +42.7% | +37.1% to +57.8% | 9 | 1 | +22.2% | 9 |
3y (52 dates with one): 16 of 52 cleared, 14 beat SPY; range +25.4% to +79.0%
1y range 3.8 28.6 excess 2y -32.8 5.2
drawdown -14.1 -12.8

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-01-25) | 4 | +54.5% | +48.9% to +54.6% | 4 | 4 | +21.6% | 4 |
| class RICH, legacy tier WATCHLIST (2013-01-31 to 2013-12-06) | 15 | +24.0% | +17.9% to +49.1% | 1 | 6 | +15.4% | 9 |
| class RICH, legacy tier ACCUMULATE (2013-02-08 to 2013-12-31) | 21 | +29.5% | +18.0% to +40.9% | 8 | 13 | +19.6% | 7 |
| class RICH, legacy tier BUY (2013-02-15 to 2013-10-04) | 5 | +28.3% | +24.9% to +39.0% | 2 | 3 | +23.2% | 1 |
| class RICH, legacy tier AVOID (2013-04-12 to 2013-08-01) | 8 | +19.5% | +15.9% to +23.1% | 0 | 0 | +10.4% | 8 |
| FY12E $2.32 (the investor presentation 8-K of 2012-11-07 (Item 7.01, exhibit 99.1)'s $2.31-2.33) (2013-01-04 to 2013-01-25) | 4 | +54.5% | +48.9% to +54.6% | 4 | 4 | +21.6% | 4 |
| FY13E $2.35 (last full year, FY12) (2013-01-31 to 2013-01-31) | 1 | +49.1% | +49.1% to +49.1% | 1 | 1 | +18.9% | 0 |
| FY13E $2.43 (the investor presentation 8-K of 2013-02-01 (Item 7.01, exhibit 99.1)'s $2.38-2.48) (2013-02-08 to 2013-04-26) | 12 | +24.4% | +20.7% to +40.9% | 3 | 1 | +15.4% | 9 |
| FY13E $2.43 (the Q1 2013 release's $2.38-2.48) (2013-05-01 to 2013-08-01) | 14 | +19.2% | +15.9% to +26.1% | 0 | 0 | +15.1% | 14 |
| FY13E $2.445 (the investor presentation 8-K of 2013-08-06 (Item 7.01, exhibit 99.1)'s $2.41-2.48) (2013-08-09 to 2013-10-31) | 13 | +31.1% | +23.3% to +39.0% | 5 | 11 | +19.6% | 2 |
| FY13E $2.455 (the investor presentation 8-K of 2013-11-06 (Item 7.01, exhibit 99.1)'s $2.43-2.48) (2013-11-08 to 2013-12-31) | 9 | +27.5% | +23.7% to +34.3% | 2 | 9 | +19.9% | 0 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +54.5% | +48.9% to +54.6% | 4 | 4 | +21.6% | 4 |
| latest print Q4 2012 (2013-01-31 to 2013-04-26) | 13 | +24.4% | +20.7% to +49.1% | 4 | 2 | +15.4% | 9 |
| latest print Q1 2013 (2013-05-01 to 2013-07-26) | 13 | +18.8% | +15.9% to +26.1% | 0 | 0 | +15.1% | 13 |
| latest print Q2 2013 (2013-08-01 to 2013-10-25) | 13 | +31.1% | +19.5% to +39.0% | 5 | 10 | +19.6% | 3 |
| latest print Q3 2013 (2013-10-31 to 2013-12-31) | 10 | +28.0% | +23.7% to +34.3% | 2 | 10 | +19.9% | 0 |
3y (53 dates with one): 31 of 53 cleared, 53 beat SPY; range +39.9% to +76.0%
1y range 3.8 35.9 excess 2y -19.0 18.9
drawdown -21.8 -14.1
landing {'BULL': 183, 'BASE': 25, 'XBULL': 1}
