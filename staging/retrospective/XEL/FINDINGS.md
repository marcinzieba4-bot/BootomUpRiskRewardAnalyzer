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
