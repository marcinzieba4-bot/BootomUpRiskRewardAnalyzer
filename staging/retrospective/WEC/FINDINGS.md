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

# WEC 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 208 models were built, validated, firewalled, committed and pushed
(retro/README.md, "WEC 2014-2017"), and after the outcomes were computed. These are hypotheses for the live model, to be tested on other
tickers and periods; none may feed `retro/facts/WEC.json`, `retro/build_wec.py`, the engine or any rule of any ticker (CLAUDE.md,
"Tickers are separate"). Tables: `python3 retro/generators/wec/findings_tables.py 2014,2015,2016,2017` (2-year total returns from
`outcome.json`; "call held" is `call_check_2y`).

## What happened, in one paragraph

The stock (as traded) rose from $41.44 on 2014-01-10 to $66.43 on 2017-12-29 through the Integrys acquisition (closed 2015-06-29) and the
rename to WEC Energy Group. Every one of the 208 dates made money over two years (+1.8% to +58.3%, dividends in), 155 beat SPY and 124
cleared the 15%/yr hurdle (37 of 51 in 2014, 32 of 53 in 2015, 7 of 52 in 2016, 48 of 52 in 2017). The models said RICH on 141 dates,
CHEAP on 64 and FAIR on 3; calls held on only 33 of 208 (RICH 10 of 141, CHEAP 23 of 64, FAIR 0 of 3).

## Observations (hypotheses)

1. **RICH was wrong in sign on most dates** (10 of 141 held; 130 beat SPY, 99 cleared the hurdle; +9.1% to +58.3%). The current-FY P/E sat
   at the 76th-100th percentile of a ten-year window whose median (15.3-16.1x) still holds 2008-2009's low multiples; the multiple kept
   re-rating instead of reverting (all 52 RICH calls of 2017, at 18.6-22.4x, missed: +23.4% to +58.3%). Hypothesis: for a regulated
   utility whose EPS compounds steadily, a ten-year own-history percentile reads a secular re-rating as expensiveness (the 2013 RICH run held
   on 25 of 49; this run on 10 of 141).
2. **The CHEAP calls that rest on the Integrys quarters' reported revenue growth mostly failed** (51 dates, 2015-11-05 to 2016-10-21: 10
   held, 9 beat SPY, 10 cleared the hurdle; median +16.5%, as low as +1.8% from mid-2016). These are exactly the 51 dates the sensitivity
   showed resting on BASE reading +51% to +64% acquisition growth (BASE at 0% there makes all 51 RICH). Hypothesis: reported revenue growth
   that carries an acquisition overstates BASE for a year; a growth input net of acquisitions (organic, or per-share) deserves a test on
   other acquirers before any rule.
3. **The CHEAP calls of mid-2014 held on 13 of 13** (+25.9% to +52.7%, all beat SPY, 12 cleared the hurdle), though they also rested on a
   pass-through (Q1 2014's +32.9% revenue on the cold winter's gas costs, +7.9% MWh). Taken with hypothesis 2, the pass-through and
   acquisition readings of BASE do not behave alike; the sample is small.
4. **The FAIR calls** (3, 2014-02-28 to 2014-03-21) all cleared the hurdle (+36.1% to +38.2%): FAIR fails against a 15% hurdle when a
   defensive stock compounds faster (the 2008-2009 and 2010-2013 hypothesis, again).
5. **The guide calls barely mattered** (no EPS guide 4 classes; the stand-alone FY2015 range, the 2015 restatement and 2011's basis 0):
   WEC's ranges sat close to the last year, and its actual EPS again landed at or above each range ($2.65 adjusted against $2.58-2.64 for
   2014, $2.97 against $2.88-2.94 for 2016).
6. Scenario landings at two years: XBULL 125, BEAR 51 (the 2016 dates), BULL 19, BASE 13. Profile drift: today's profile reads WEC as
   DURABLE, risk 1; on these dates the filings gave DURABLE, risk 2 and no theme. Nothing of it enters a model.

## Tables
## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2014-01-10 to 2014-10-03) | 9 | +43.4% | +32.2% to +57.0% | 9 | 9 | +26.9% | 0 |
| class RICH, legacy tier WATCHLIST (2014-01-31 to 2014-10-10) | 9 | +40.8% | +33.9% to +48.3% | 9 | 9 | +24.3% | 0 |
| class FAIR, legacy tier WATCHLIST (2014-02-28 to 2014-03-21) | 3 | +37.4% | +36.1% to +38.2% | 3 | 3 | +13.9% | 0 |
| class RICH, legacy tier AVOID (2014-03-14 to 2014-12-26) | 17 | +25.4% | +14.5% to +35.6% | 4 | 17 | +16.4% | 0 |
| class CHEAP, legacy tier BUY (2014-05-01 to 2014-07-25) | 13 | +41.7% | +25.9% to +52.7% | 12 | 13 | +15.2% | 13 |
| FY13E $2.455 (the investor presentation 8-K of 2013-11-06 (Item 7.01, exhibit 99.1)'s $2.43-2.48) (2014-01-10 to 2014-01-31) | 4 | +37.2% | +32.2% to +37.4% | 4 | 4 | +20.5% | 0 |
| FY14E $2.51 (last full year, FY13) (2014-02-07 to 2014-02-07) | 1 | +43.4% | +43.4% to +43.4% | 1 | 1 | +18.3% | 0 |
| FY14E $2.58 (the investor presentation 8-K of 2014-02-10 (Item 7.01, exhibit 99.1)'s $2.53-2.63) (2014-02-14 to 2014-05-01) | 12 | +35.4% | +23.9% to +38.2% | 9 | 12 | +11.3% | 1 |
| FY14E $2.61 (the investor presentation 8-K of 2014-05-09 (Item 7.01, exhibit 99.1)'s $2.58-2.64) (2014-05-09 to 2014-12-26) | 34 | +41.1% | +14.5% to +57.0% | 23 | 34 | +20.3% | 12 |
| latest print Q3 2013 (2014-01-10 to 2014-01-31) | 4 | +37.2% | +32.2% to +37.4% | 4 | 4 | +20.5% | 0 |
| latest print Q4 2013 (2014-02-07 to 2014-04-25) | 12 | +35.6% | +23.9% to +43.4% | 10 | 12 | +12.2% | 0 |
| latest print Q1 2014 (2014-05-01 to 2014-07-25) | 13 | +41.7% | +25.9% to +52.7% | 12 | 13 | +15.2% | 13 |
| latest print Q2 2014 (2014-07-31 to 2014-10-24) | 13 | +44.6% | +26.3% to +57.0% | 11 | 13 | +27.5% | 0 |
| latest print Q3 2014 (2014-10-30 to 2014-12-26) | 9 | +22.4% | +14.5% to +26.3% | 0 | 9 | +16.8% | 0 |
3y (51 dates with one): 17 of 51 cleared, 50 beat SPY; range +30.5% to +62.5%
1y range -2.3 41.2 excess 2y 2.0 42.5
drawdown -21.8 -21.8

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-10-30) | 38 | +30.8% | +9.1% to +48.4% | 17 | 29 | +19.7% | 8 |
| class RICH, legacy tier WATCHLIST (2015-06-05 to 2015-09-04) | 6 | +47.1% | +39.5% to +48.4% | 6 | 6 | +30.2% | 0 |
| class CHEAP, legacy tier BUY (2015-11-05 to 2015-12-31) | 9 | +42.6% | +35.3% to +50.8% | 9 | 9 | +24.7% | 9 |
| FY14E $2.61 (the investor presentation 8-K of 2014-05-09 (Item 7.01, exhibit 99.1)'s $2.58-2.64) (2015-01-02 to 2015-02-06) | 6 | +14.6% | +9.1% to +17.3% | 0 | 1 | +10.3% | 5 |
| FY15E $2.65 (last full year, FY14) (2015-02-12 to 2015-05-29) | 16 | +30.1% | +17.4% to +37.5% | 4 | 16 | +20.8% | 0 |
| FY15E $2.72 (the investor presentation 8-K of 2015-06-03 (Item 7.01, exhibit 99.1)'s $2.67-2.77) (2015-06-05 to 2015-06-26) | 4 | +47.1% | +45.4% to +47.4% | 4 | 4 | +32.0% | 0 |
| FY15E $2.65 (last full year, FY14 (the stand-alone range without a field)) (2015-07-02 to 2015-12-31) | 27 | +38.6% | +28.5% to +50.8% | 24 | 23 | +22.6% | 12 |
| latest print Q3 2014 (2015-01-02 to 2015-02-06) | 6 | +14.6% | +9.1% to +17.3% | 0 | 1 | +10.3% | 5 |
| latest print Q4 2014 (2015-02-12 to 2015-05-01) | 12 | +29.4% | +17.4% to +31.0% | 0 | 12 | +20.4% | 0 |
| latest print Q1 2015 (2015-05-06 to 2015-07-24) | 12 | +39.5% | +35.3% to +47.4% | 12 | 12 | +27.2% | 0 |
| latest print Q2 2015 (2015-07-30 to 2015-10-30) | 14 | +35.5% | +28.5% to +48.4% | 11 | 10 | +18.5% | 3 |
| latest print Q3 2015 (2015-11-05 to 2015-12-31) | 9 | +42.6% | +35.3% to +50.8% | 9 | 9 | +24.7% | 9 |
3y (53 dates with one): 9 of 53 cleared, 33 beat SPY; range +21.8% to +67.1%
1y range -2.8 43.0 excess 2y -7.4 27.3
drawdown -21.8 -17.1

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2016-01-08 to 2016-10-21) | 42 | +14.0% | +1.8% to +35.0% | 1 | 0 | +8.1% | 1 |
| class RICH, legacy tier AVOID (2016-10-27 to 2016-12-30) | 10 | +34.2% | +23.4% to +38.0% | 6 | 8 | +13.7% | 2 |
| FY15E $2.65 (last full year, FY14 (the stand-alone range without a field)) (2016-01-08 to 2016-01-29) | 4 | +28.3% | +21.5% to +35.0% | 1 | 0 | +19.7% | 1 |
| FY16E $2.91 (the investor presentation 8-K of 2015-11-06 (Item 7.01, exhibit 99.1)'s $2.88-2.94) (2016-02-05 to 2016-12-30) | 48 | +16.5% | +1.8% to +38.0% | 6 | 8 | +8.8% | 2 |
| latest print Q3 2015 (2016-01-08 to 2016-01-29) | 4 | +28.3% | +21.5% to +35.0% | 1 | 0 | +19.7% | 1 |
| latest print Q4 2015 (2016-02-05 to 2016-04-29) | 13 | +14.0% | +9.7% to +17.8% | 0 | 0 | +9.7% | 0 |
| latest print Q1 2016 (2016-05-04 to 2016-07-22) | 12 | +8.5% | +1.8% to +14.0% | 0 | 0 | +2.1% | 0 |
| latest print Q2 2016 (2016-07-28 to 2016-10-21) | 13 | +18.6% | +8.9% to +29.7% | 0 | 0 | +6.1% | 0 |
| latest print Q3 2016 (2016-10-27 to 2016-12-30) | 10 | +34.2% | +23.4% to +38.0% | 6 | 8 | +13.7% | 2 |
3y (52 dates with one): 21 of 52 cleared, 28 beat SPY; range +37.7% to +78.3%
1y range -3.2 28.0 excess 2y -36.5 17.9
drawdown -17.1 -15.7

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +38.6% | +23.4% to +58.3% | 48 | 52 | +16.7% | 0 |
| FY16E $2.91 (the investor presentation 8-K of 2015-11-06 (Item 7.01, exhibit 99.1)'s $2.88-2.94) (2017-01-06 to 2017-01-27) | 4 | +28.5% | +23.4% to +29.4% | 0 | 4 | +12.0% | 0 |
| FY17E $3.09 (the investor presentation 8-K of 2016-12-06 (Item 7.01, exhibit 99.1)'s $3.06-3.12) (2017-02-02 to 2017-07-21) | 25 | +37.0% | +33.7% to +46.8% | 25 | 25 | +14.5% | 0 |
| FY17E $3.09 (the Q2 2017 release's $3.06-3.12) (2017-07-27 to 2017-10-20) | 13 | +47.0% | +42.0% to +58.3% | 13 | 13 | +17.8% | 0 |
| FY17E $3.09 (the Q3 2017 release's $3.06-3.12) (2017-10-27 to 2017-12-29) | 10 | +37.5% | +34.8% to +48.2% | 10 | 10 | +20.2% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-01-27) | 4 | +28.5% | +23.4% to +29.4% | 0 | 4 | +12.0% | 0 |
| latest print Q4 2016 (2017-02-02 to 2017-04-28) | 13 | +36.4% | +33.8% to +38.7% | 13 | 13 | +13.5% | 0 |
| latest print Q1 2017 (2017-05-03 to 2017-07-21) | 12 | +39.9% | +33.7% to +46.8% | 12 | 12 | +15.1% | 0 |
| latest print Q2 2017 (2017-07-27 to 2017-10-20) | 13 | +47.0% | +42.0% to +58.3% | 13 | 13 | +17.8% | 0 |
| latest print Q3 2017 (2017-10-27 to 2017-12-29) | 10 | +37.5% | +34.8% to +48.2% | 10 | 10 | +20.2% | 0 |
3y (52 dates with one): 42 of 52 cleared, 52 beat SPY; range +42.4% to +88.8%
1y range -2.4 13.9 excess 2y 5.8 36.6
drawdown -15.7 -11.8
landing {'BULL': 19, 'XBULL': 125, 'BASE': 13, 'BEAR': 51}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "DURABLE", "reviewed": "2026-09-22", "risk": 1, "why": "Regulated Wisconsin utility; Microsoft data-c'}
# WEC 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models were built, validated, firewalled, committed and pushed
(retro/README.md, "WEC 2018-2021"), and after the outcomes were computed. These are hypotheses for the live model, to be tested on other
tickers and periods; none may feed `retro/facts/WEC.json`, `retro/build_wec.py`, the engine or any rule of any ticker (CLAUDE.md,
"Tickers are separate"). Tables: `python3 retro/generators/wec/findings_tables.py 2018,2019,2020,2021` (2-year total returns from
`outcome.json`; "call held" is `call_check_2y`).

## What happened, in one paragraph

The stock (as traded) rose from $64.87 on 2018-01-05 to $104.72 on 2020-03-06 (the highest weekly date), fell to $74.09 on 2020-03-20 and ended the range at
$97.07 on 2021-12-31. Two-year total returns (dividends in) ran from +24.9% to +76.7% for the 2018 dates, then shrank: +15.2% median for
2019, +10.4% for 2020 and +0.0% for the RICH dates of 2021, with 36 losing dates (as low as -11.6%). 55 of 209 cleared the 15%/yr hurdle
(50 of 52 in 2018, 4 in 2019, 1 in 2020, 0 in 2021) and 72 beat SPY (48 in 2018, 0 in 2019, 3 in 2020, 21 in 2021). The models said RICH
on 197 dates, CHEAP on 8 and FAIR on 4; calls held on 121 of 209 (RICH 119 of 197, FAIR 2 of 4, CHEAP 0 of 8).

## Observations (hypotheses)

1. **RICH flipped from wrong to right with the year.** In 2018 RICH held on 1 of 50 (+29.7% to +76.7%, 46 beat SPY): the multiple kept
   re-rating from 18-22x to 25-28x, as in 2014-2017. From 2019 RICH held on 48 of 52 (2019), 49 of 53 (2020) and 21 of 42 (2021): the
   P/E at the 96th-100th percentile of its own decade (25.0-28.1x in late 2019) preceded two-year returns of -1.6% to +15.3% and no SPY
   beat in 2019. Hypothesis: the own-history percentile is late, not wrong, for a re-rating utility; a call that needs the multiple to
   revert can sit through a year or two of further re-rating before it pays (the 2014-2017 and 2018 misses, the 2019-2020 hits).
2. **The CHEAP calls of June-July 2021 failed** (8 dates: -0.7% to +8.8%, none cleared the hurdle or beat SPY; the 2 FAIR dates among
   them -1.3% and +1.9%). Every one rests on BASE reading Q1 2021's +27.6% reported revenue growth, which carried February 2021's gas costs
   passed through (BASE at 0% there makes all 10 RICH). With the 2014-2017 Integrys quarters (CHEAP on acquisition growth: 10 of 51 held),
   this is the second WEC run where reported revenue growth that is not the company's own volume or price inflated BASE and the call
   failed; mid-2014's pass-through CHEAP run held (13 of 13), so the record is mixed. Hypothesis: a growth input that strips pass-through
   fuel and gas costs (margins rather than revenues for a utility) deserves a test on other utilities before any rule.
3. **FAIR (4 dates) held on 2**: 2018-03-02 and 2018-03-23 cleared +24.9% and +72.1% (the 15% hurdle again too low a bar for FAIR to hold),
   while 2021's two FAIR dates held at -1.3% and +1.9%.
4. **The guide calls barely mattered** (no EPS guide 10 classes; the "top end" reading 3; the presentations' ranges and dividend rates 0).
   WEC raised every year's range and printed at or above its top (2018 $3.34 against $3.32; 2019 $3.58 against $3.51-3.53; 2020 $3.79
   against $3.74-3.76), so a midpoint guide understated each year slightly; the effect on classes was small.
5. **The Tax Act reading of 2017** (the company's $3.14, not GAAP $3.79) moved 11 classes; at GAAP the 8 CHEAP dates of 2021 would have
   been FAIR, which would have fared no better (they returned +3% to +9%).
6. Scenario landings at two years: XBULL 113 (the 2018-2019 dates), BULL 61, BASE 28, BEAR 7. Profile drift: today's profile reads WEC as
   DURABLE, risk 1 (with a data-center demand note); on these dates the filings gave DURABLE, risk 2 and no theme. Nothing of it enters a
   model.

## Tables

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 43 | +49.1% | +29.7% to +73.2% | 42 | 39 | +37.5% | 1 |
| class RICH, legacy tier WATCHLIST (2018-02-09 to 2018-06-15) | 7 | +61.9% | +44.5% to +76.7% | 7 | 7 | +47.1% | 0 |
| class FAIR, legacy tier WATCHLIST (2018-03-02 to 2018-03-23) | 2 | +72.1% | +24.9% to +72.1% | 1 | 2 | +48.3% | 0 |
| FY17E $3.09 (the Q3 2017 release's $3.06-3.12) (2018-01-05 to 2018-01-26) | 4 | +60.0% | +47.7% to +61.7% | 4 | 4 | +33.8% | 0 |
| FY18E $3.28 (the Q4 2017 release's $3.26-3.30) (2018-02-01 to 2018-04-27) | 13 | +61.9% | +24.9% to +76.7% | 12 | 13 | +42.6% | 0 |
| FY18E $3.28 (the Q1 2018 release's $3.26-3.30) (2018-05-02 to 2018-07-27) | 13 | +46.3% | +41.8% to +68.2% | 13 | 13 | +46.0% | 0 |
| FY18E $3.32 (the Q2 2018 release's $3.32-3.32) (2018-08-01 to 2018-10-26) | 13 | +48.2% | +42.0% to +55.4% | 13 | 13 | +36.4% | 0 |
| FY18E $3.32 (the Q3 2018 release's $3.32-3.32) (2018-11-01 to 2018-12-28) | 9 | +38.2% | +29.7% to +55.2% | 8 | 5 | +32.3% | 1 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | +60.0% | +47.7% to +61.7% | 4 | 4 | +33.8% | 0 |
| latest print Q4 2017 (2018-02-01 to 2018-04-27) | 13 | +61.9% | +24.9% to +76.7% | 12 | 13 | +42.6% | 0 |
| latest print Q1 2018 (2018-05-02 to 2018-07-27) | 13 | +46.3% | +41.8% to +68.2% | 13 | 13 | +46.0% | 0 |
| latest print Q2 2018 (2018-08-01 to 2018-10-26) | 13 | +48.2% | +42.0% to +55.4% | 13 | 13 | +36.4% | 0 |
| latest print Q3 2018 (2018-11-01 to 2018-12-28) | 9 | +38.2% | +29.7% to +55.2% | 8 | 5 | +32.3% | 1 |
3y (52 dates with one): 23 of 52 cleared, 19 beat SPY; range +30.4% to +71.2%
1y range 8.6 45.6 excess 2y -24.6 74.6
drawdown -32.3 -10.8

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +15.2% | -1.6% to +39.6% | 4 | 0 | +9.4% | 48 |
| FY18E $3.32 (the Q3 2018 release's $3.32-3.32) (2019-01-04 to 2019-02-08) | 6 | +32.3% | +20.5% to +39.6% | 3 | 0 | +32.7% | 3 |
| FY19E $3.5 (the Q4 2018 release's $3.48-3.52) (2019-02-13 to 2019-04-18) | 10 | +19.0% | +13.5% to +33.6% | 1 | 0 | +19.6% | 9 |
| FY19E $3.5 (the Q1 2019 release's $3.48-3.52) (2019-04-26 to 2019-08-02) | 15 | +16.0% | +11.8% to +31.6% | 0 | 0 | +11.6% | 15 |
| FY19E $3.515 (the Q2 2019 release's $3.50-3.53) (2019-08-06 to 2019-11-01) | 13 | +2.6% | -1.6% to +15.3% | 0 | 0 | -0.4% | 13 |
| FY19E $3.52 (the Q3 2019 release's $3.51-3.53) (2019-11-07 to 2019-12-27) | 8 | +9.3% | +8.0% to +12.5% | 0 | 0 | +3.2% | 8 |
| latest print Q3 2018 (2019-01-04 to 2019-02-08) | 6 | +32.3% | +20.5% to +39.6% | 3 | 0 | +32.7% | 3 |
| latest print Q4 2018 (2019-02-13 to 2019-04-18) | 10 | +19.0% | +13.5% to +33.6% | 1 | 0 | +19.6% | 9 |
| latest print Q1 2019 (2019-04-26 to 2019-08-02) | 15 | +16.0% | +11.8% to +31.6% | 0 | 0 | +11.6% | 15 |
| latest print Q2 2019 (2019-08-06 to 2019-11-01) | 13 | +2.6% | -1.6% to +15.3% | 0 | 0 | -0.4% | 13 |
| latest print Q3 2019 (2019-11-07 to 2019-12-27) | 8 | +9.3% | +8.0% to +12.5% | 0 | 0 | +3.2% | 8 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -0.7% to +51.6%
1y range -3.6 42.6 excess 2y -55.1 -11.0
drawdown -32.3 -32.3

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 53 | +10.4% | -11.6% to +35.0% | 1 | 3 | +1.8% | 49 |
| FY19E $3.52 (the Q3 2019 release's $3.51-3.53) (2020-01-03 to 2020-01-24) | 4 | +10.4% | +1.4% to +11.1% | 0 | 0 | -0.8% | 4 |
| FY20E $3.73 (the Q4 2019 release's $3.71-3.75) (2020-01-31 to 2020-05-01) | 14 | +8.2% | -7.0% to +35.0% | 1 | 0 | -4.6% | 13 |
| FY20E $3.73 (the Q1 2020 release's $3.71-3.75) (2020-05-05 to 2020-07-31) | 13 | +18.8% | +8.8% to +26.8% | 0 | 0 | +5.5% | 13 |
| FY20E $3.73 (the Q2 2020 release's $3.71-3.75) (2020-08-05 to 2020-10-30) | 13 | +12.5% | -11.6% to +23.1% | 0 | 0 | +0.9% | 13 |
| FY20E $3.75 (the Q3 2020 release's $3.74-3.76) (2020-11-04 to 2020-12-31) | 9 | +8.9% | -4.8% to +13.1% | 0 | 3 | +4.6% | 6 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +10.4% | +1.4% to +11.1% | 0 | 0 | -0.8% | 4 |
| latest print Q4 2019 (2020-01-31 to 2020-05-01) | 14 | +8.2% | -7.0% to +35.0% | 1 | 0 | -4.6% | 13 |
| latest print Q1 2020 (2020-05-05 to 2020-07-31) | 13 | +18.8% | +8.8% to +26.8% | 0 | 0 | +5.5% | 13 |
| latest print Q2 2020 (2020-08-05 to 2020-10-30) | 13 | +12.5% | -11.6% to +23.1% | 0 | 0 | +0.9% | 13 |
| latest print Q3 2020 (2020-11-04 to 2020-12-31) | 9 | +8.9% | -4.8% to +13.1% | 0 | 3 | +4.6% | 6 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -13.7% to +38.8%
1y range -16.9 23.4 excess 2y -67.0 6.0
drawdown -32.3 -23.1

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 38 | +0.0% | -8.1% to +18.5% | 0 | 18 | +0.8% | 20 |
| class RICH, legacy tier WATCHLIST (2021-02-26 to 2021-02-26) | 1 | +20.0% | +20.0% to +20.0% | 0 | 1 | +20.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2021-05-04 to 2021-05-21) | 3 | +3.3% | -0.5% to +3.7% | 0 | 2 | -0.1% | 1 |
| class FAIR, legacy tier ACCUMULATE (2021-05-28 to 2021-07-16) | 2 | +1.9% | -1.3% to +1.9% | 0 | 0 | +2.0% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2021-06-04 to 2021-07-30) | 4 | +3.1% | -0.7% to +4.4% | 0 | 0 | +2.1% | 0 |
| class CHEAP, legacy tier BUY (2021-06-18 to 2021-07-09) | 4 | +4.5% | +3.2% to +8.8% | 0 | 0 | +5.6% | 0 |
| FY20E $3.75 (the Q3 2020 release's $3.74-3.76) (2021-01-08 to 2021-01-29) | 4 | +14.1% | +10.7% to +14.3% | 0 | 3 | +10.9% | 1 |
| FY21E $4.01 (the Q4 2020 release's $3.99-4.03) (2021-02-05 to 2021-04-30) | 13 | +12.6% | +4.9% to +20.0% | 0 | 13 | +9.6% | 0 |
| FY21E $4.01 (the Q1 2021 release's $3.99-4.03) (2021-05-04 to 2021-07-30) | 13 | +3.2% | -1.3% to +8.8% | 0 | 2 | +2.0% | 3 |
| FY21E $4.035 (the Q2 2021 release's $4.02-4.05) (2021-08-04 to 2021-10-29) | 13 | -2.9% | -7.3% to +1.6% | 0 | 2 | -1.0% | 11 |
| FY21E $4.06 (the Q3 2021 release's $4.05-4.07) (2021-11-03 to 2021-12-31) | 9 | -3.6% | -8.1% to +0.0% | 0 | 1 | -1.9% | 8 |
| latest print Q3 2020 (2021-01-08 to 2021-01-29) | 4 | +14.1% | +10.7% to +14.3% | 0 | 3 | +10.9% | 1 |
| latest print Q4 2020 (2021-02-05 to 2021-04-30) | 13 | +12.6% | +4.9% to +20.0% | 0 | 13 | +9.6% | 0 |
| latest print Q1 2021 (2021-05-04 to 2021-07-30) | 13 | +3.2% | -1.3% to +8.8% | 0 | 2 | +2.0% | 3 |
| latest print Q2 2021 (2021-08-04 to 2021-10-29) | 13 | -2.9% | -7.3% to +1.6% | 0 | 2 | -1.0% | 11 |
| latest print Q3 2021 (2021-11-03 to 2021-12-31) | 9 | -3.6% | -8.1% to +0.0% | 0 | 1 | -1.9% | 8 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -10.6% to +24.4%
1y range -3.2 17.1 excess 2y -13.0 12.6
drawdown -28.9 -24.1

# WEC 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 258 models were built, validated, firewalled, committed and pushed
(retro/README.md, "WEC 2022-2026"), and after the outcomes were computed. These are hypotheses for the live model, to be tested on other
tickers and periods; none may feed `retro/facts/WEC.json`, `retro/build_wec.py`, the engine or any rule of any ticker (CLAUDE.md,
"Tickers are separate"). Tables: `python3 retro/generators/wec/findings_tables.py 2022,2023,2024` (2-year total returns from
`outcome.json`; "call held" is `call_check_2y`). The 104 dates from 2024-12-20 to 2026-12-11 have no 2-year horizon yet; 52 of them
(2025-12-19 on) have no 1-year horizon either.

## What happened, in one paragraph

The stock (as traded) fell from $97.21 on 2022-01-07 (and $107.69 on 2022-08-19) to $84.30 on 2022-10-14 and $77.55 on 2024-02-09 (the
lowest weekly date), then rose to $119.32 on 2026-12-04 and ended the range at $115.05. Two-year total returns (dividends in) were -18.4%
to +22.1% for the 2022 dates (none cleared the 15%/yr hurdle or beat SPY), +4.0% to +53.1% for 2023 (20 cleared, none beat SPY) and +14.0%
to +61.8% for 2024 (29 cleared, 29 beat SPY). Of the 154 dates with a 2-year horizon the models said RICH on 92, CHEAP on 59, FAIR on 3;
calls held on 116 (RICH 77 of 92, CHEAP 37 of 59, FAIR 2 of 3); 49 cleared the hurdle and 29 beat SPY.

## Observations (hypotheses)

1. **The CHEAP calls split cleanly by where they came from.** The 21 CHEAP dates whose BASE read a quarter's revenue growth of +10% or
   more (2022-08-03 to 2022-10-28 on Q2 2022's +26.9%; 2023-02-03 to 2023-04-28 on Q4 2022's +16.2%: the natural gas cost pass-through)
   held on 0 (two-year returns -7.4% to +32.0%, none beat SPY). The 38 CHEAP dates with BASE under +10% (2023-11-01 to 2024-08-09, BASE
   between -13.3% and -2.3%, the price within 9% of or under the EPP floor at 16-18x, the window's 0th-19th percentile) held on 37 (+30.5%
   to +61.8%, 23 beat SPY). With 2021's pass-through CHEAP run (0 of 8) and the Integrys quarters of 2015-2016, this is the third WEC run
   in which reported revenue growth that is pass-through fuel cost or an acquisition carried CHEAP and failed. Hypothesis (as in
   2018-2021, now stronger): a utility's BASE wants margin or rate-base growth, not revenue growth; test on the other utilities' 2022
   gas-cost quarters before any rule.
2. **RICH held through the 2022 rate shock** (42 of 42 RICH dates of 2022 held: -18.4% to +12.9%, none cleared, none beat SPY) and on 20
   of 29 in 2023 and 15 of 21 in 2024, where its misses were the late-2023 and 2024 dates whose two years ran into the 2025-2026 re-rating
   (+14.0% to +53.1%).
3. **The batch's own EPS call moved little.** 2023-2025 at GAAP moves 16 of 258 classes (2024-01-12 to 2026-11-13), against 64 for BASE
   at 0% and 102-135 for the signals at their extremes; the three no-guide dates after the Q4 2023 release held on 2 of 3. The
   investor-presentation ranges, the "upper end" words and the declared dividends moved 0-4 classes.
4. **The guide midpoints understated the years again**: 2022 $4.45 against the first range's $4.29-4.33, 2023 $4.63 adjusted against
   $4.58-4.62, 2024 $4.88 against $4.80-4.90, 2025 $5.27 against $5.17-5.27 (the top), as in 2018-2021. Small, one-directional, and
   probably a company habit rather than a method property.
5. **One-year returns of the 2025 dates** (no 2-year horizon yet): RICH 29 dates, median +9.7% (-7.0% to +17.3%, 4 beat SPY); CHEAP 22
   dates, median +10.9% (+1.1% to +18.8%, 4 beat SPY): no separation yet.
6. Scenario landings at two years: BULL 81, BEAR 39, BASE 34. Profile drift: today's profile reads WEC as DURABLE, risk 1 (with a
   data-center demand note); on these dates the filings gave DURABLE, risk 2, and the AI and data-center words were read as load and a
   technology the company adopts, no theme. Nothing of it enters a model.

## Tables

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-07-29) | 21 | -13.0% | -18.4% to -5.1% | 0 | 0 | -17.1% | 21 |
| class RICH, legacy tier WATCHLIST (2022-02-04 to 2022-11-25) | 6 | -7.9% | -12.3% to +9.3% | 0 | 0 | -8.7% | 6 |
| class RICH, legacy tier ACCUMULATE (2022-02-11 to 2022-12-23) | 12 | -4.9% | -10.4% to +10.5% | 0 | 0 | -9.2% | 12 |
| class CHEAP, legacy tier BUY (2022-08-03 to 2022-10-28) | 9 | +12.8% | -7.4% to +22.1% | 0 | 0 | -7.8% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-08-26 to 2022-08-26) | 1 | -5.2% | -5.2% to -5.2% | 0 | 0 | -21.5% | 0 |
| class RICH, legacy tier BUY (2022-11-02 to 2022-12-30) | 3 | +12.0% | +7.4% to +12.9% | 0 | 0 | -7.3% | 3 |
| FY21E $4.06 (the Q3 2021 release's $4.05-4.07) (2022-01-07 to 2022-01-28) | 4 | -7.7% | -11.3% to -5.1% | 0 | 0 | -9.1% | 4 |
| FY22E $4.31 (the Q4 2021 release's $4.29-4.33) (2022-02-04 to 2022-04-29) | 13 | -9.2% | -17.5% to -6.0% | 0 | 0 | -9.2% | 13 |
| FY22E $4.36 (the Q1 2022 release's $4.34-4.38) (2022-05-03 to 2022-07-29) | 13 | -13.0% | -18.4% to -6.4% | 0 | 0 | -17.9% | 13 |
| FY22E $4.38 (the Q2 2022 release's $4.36-4.40) (2022-08-03 to 2022-10-28) | 13 | +1.2% | -10.4% to +22.1% | 0 | 0 | -18.3% | 3 |
| FY22E $4.39 (the Q3 2022 release's $4.38-4.40) (2022-11-02 to 2022-12-30) | 9 | +9.3% | +6.1% to +12.9% | 0 | 0 | -9.2% | 9 |
| latest print Q3 2021 (2022-01-07 to 2022-01-28) | 4 | -7.7% | -11.3% to -5.1% | 0 | 0 | -9.1% | 4 |
| latest print Q4 2021 (2022-02-04 to 2022-04-29) | 13 | -9.2% | -17.5% to -6.0% | 0 | 0 | -9.2% | 13 |
| latest print Q1 2022 (2022-05-03 to 2022-07-29) | 13 | -13.0% | -18.4% to -6.4% | 0 | 0 | -17.9% | 13 |
| latest print Q2 2022 (2022-08-03 to 2022-10-28) | 13 | +1.2% | -10.4% to +22.1% | 0 | 0 | -18.3% | 3 |
| latest print Q3 2022 (2022-11-02 to 2022-12-30) | 9 | +9.3% | +6.1% to +12.9% | 0 | 0 | -9.2% | 9 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +5.5% to +49.9%
1y range -17.6 6.5 excess 2y -64.7 -8.3
drawdown -29.4 -22.5

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2023-01-06 to 2023-05-02) | 3 | +4.8% | +4.0% to +20.9% | 0 | 0 | -8.2% | 3 |
| class RICH, legacy tier BUY (2023-01-20 to 2023-10-27) | 26 | +30.6% | +12.5% to +53.1% | 9 | 0 | +11.5% | 17 |
| class CHEAP, legacy tier BUY (2023-02-03 to 2023-12-29) | 21 | +28.3% | +14.3% to +48.4% | 9 | 0 | +0.6% | 9 |
| class FAIR, legacy tier BUY (2023-09-29 to 2023-10-06) | 2 | +50.5% | +50.2% to +50.5% | 2 | 0 | +28.7% | 2 |
| FY22E $4.39 (the Q3 2022 release's $4.38-4.40) (2023-01-06 to 2023-01-27) | 4 | +13.3% | +4.0% to +15.7% | 0 | 0 | -6.1% | 4 |
| FY23E $4.6 (the Q4 2022 release's $4.58-4.62) (2023-02-03 to 2023-04-28) | 13 | +19.7% | +12.5% to +32.0% | 0 | 0 | -3.3% | 1 |
| FY23E $4.6 (the Q1 2023 release's $4.58-4.62) (2023-05-02 to 2023-07-28) | 13 | +24.7% | +18.0% to +30.8% | 0 | 0 | +8.7% | 13 |
| FY23E $4.6 (the Q2 2023 release's $4.58-4.62) (2023-08-02 to 2023-10-27) | 13 | +36.5% | +30.6% to +53.1% | 11 | 0 | +21.0% | 4 |
| FY23E $4.6 (the Q3 2023 release's $4.58-4.62) (2023-11-01 to 2023-12-29) | 9 | +36.8% | +32.8% to +48.4% | 9 | 0 | +28.7% | 9 |
| latest print Q3 2022 (2023-01-06 to 2023-01-27) | 4 | +13.3% | +4.0% to +15.7% | 0 | 0 | -6.1% | 4 |
| latest print Q4 2022 (2023-02-03 to 2023-04-28) | 13 | +19.7% | +12.5% to +32.0% | 0 | 0 | -3.3% | 1 |
| latest print Q1 2023 (2023-05-02 to 2023-07-28) | 13 | +24.7% | +18.0% to +30.8% | 0 | 0 | +8.7% | 13 |
| latest print Q2 2023 (2023-08-02 to 2023-10-27) | 13 | +36.5% | +30.6% to +53.1% | 11 | 0 | +21.0% | 4 |
| latest print Q3 2023 (2023-11-01 to 2023-12-29) | 9 | +36.8% | +32.8% to +48.4% | 9 | 0 | +28.7% | 9 |
3y (50 dates with one): 5 of 52 cleared, 0 beat SPY; range +21.1% to +58.8%
1y range -15.4 27.5 excess 2y -52.9 -5.5
drawdown -22.5 -11.9

## 2024 (50 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2024-01-05 to 2024-12-13) | 21 | +23.6% | +14.0% to +46.2% | 1 | 6 | +16.7% | 15 |
| class CHEAP, legacy tier BUY (2024-01-12 to 2024-08-09) | 29 | +50.3% | +30.5% to +61.8% | 28 | 23 | +36.6% | 28 |
| FY23E $4.6 (the Q3 2023 release's $4.58-4.62) (2024-01-05 to 2024-01-05) | 1 | +30.2% | +30.2% to +30.2% | 0 | 0 | +24.2% | 1 |
| FY23E $4.6 (the 8-K of 2024-01-08 (Item 2.02)'s $4.58-4.62) (2024-01-12 to 2024-01-26) | 3 | +44.3% | +35.2% to +46.0% | 3 | 1 | +34.3% | 3 |
| FY24E $4.63 (last full year, FY23) (2024-02-02 to 2024-02-16) | 3 | +52.5% | +46.2% to +57.3% | 3 | 3 | +38.8% | 2 |
| FY24E $4.85 (the investor presentation 8-K of 2024-02-16 (Item 7.01, exhibit 99.1)'s $4.80-4.90) (2024-02-23 to 2024-04-26) | 10 | +54.0% | +47.8% to +58.2% | 10 | 10 | +36.5% | 10 |
| FY24E $4.85 (the Q1 2024 release's $4.80-4.90) (2024-05-02 to 2024-07-26) | 13 | +49.8% | +36.0% to +61.8% | 13 | 10 | +37.2% | 13 |
| FY24E $4.85 (the Q2 2024 release's $4.80-4.90) (2024-08-01 to 2024-10-25) | 13 | +20.9% | +14.0% to +31.6% | 0 | 0 | +18.0% | 12 |
| FY24E $4.85 (the Q3 2024 release's $4.80-4.90) (2024-11-01 to 2024-12-13) | 7 | +27.6% | +23.6% to +30.5% | 0 | 5 | +13.6% | 2 |
| latest print Q3 2023 (2024-01-05 to 2024-01-26) | 4 | +44.3% | +30.2% to +46.0% | 3 | 1 | +34.3% | 4 |
| latest print Q4 2023 (2024-02-02 to 2024-04-26) | 13 | +52.5% | +46.2% to +58.2% | 13 | 13 | +36.5% | 12 |
| latest print Q1 2024 (2024-05-02 to 2024-07-26) | 13 | +49.8% | +36.0% to +61.8% | 13 | 10 | +37.2% | 13 |
| latest print Q2 2024 (2024-08-01 to 2024-10-25) | 13 | +20.9% | +14.0% to +31.6% | 0 | 0 | +18.0% | 12 |
| latest print Q3 2024 (2024-11-01 to 2024-12-13) | 7 | +27.6% | +23.6% to +30.5% | 0 | 5 | +13.6% | 2 |
3y: none yet
1y range 12.2 40.4 excess 2y -24.4 25.9
drawdown -15.2 -11.9
