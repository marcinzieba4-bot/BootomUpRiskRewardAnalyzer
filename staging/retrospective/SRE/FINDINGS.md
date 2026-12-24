# SRE (Sempra Energy) 2008-2009: hindsight findings

**HINDSIGHT. These are outcomes (`outcome.json`), labels and never inputs.** Nothing here may feed `retro/facts/SRE.json`,
`retro/build_sre.py`, the engine or any rule; a pattern below is a hypothesis to test on other tickers or periods (retro/README.md, "The
one rule"). Written after the build, validation outputs, README section and firewall result were committed and pushed, from
`retro/generators/sre/findings_tables.py 2008,2009` (2-year total returns with dividends, against SPY and the 15%/yr hurdle).

## The calls against what followed

| Class | Dates | Median 2-yr total return | Beat SPY | Cleared 15%/yr | Call held | Median m12-24 average price |
|---|---|---|---|---|---|---|
| RICH | 70 | +0.9% | 40 | 0 | 30 | -5.8% |
| CHEAP | 33 | +28.1% | 4 | 11 | 11 | +17.0% |
| FAIR | 2 | +16.5% | 0 | 0 | 0 | +9.0% |

- **RICH before the crash (40 dates, 2008-01-04 to 2008-10-03): the absolute call held, the relative one did not.** At 12.7-16.3x
  the current year's guidance midpoint (the 79th-95th percentile of the stock's own P/E since 1998), the 2-year total return was -15.6%
  to +15.9% (median about -5%), none cleared the hurdle and the average price 12-24 months later sat about 10% below the entry; but
  every one beat SPY, which fell further in 2008-2009, so `call_check_2y` (miss the hurdle *and* lag the benchmark) counts none as held.
- **CHEAP in the market's fall (33 dates, 2008-10-10 to 2009-06-05):** +21.2% to +49.6% over 2 years (median +28.1%), 11 cleared the
  hurdle (the October-December 2008 and February-May 2009 BUY dates at $38-47), but only 4 beat SPY, whose rebound from March 2009 was
  sharper than a utility's; the calls were right in direction, small against the market.
- **RICH after the rebound (30 dates, 2009-06-12 to 2009-12-31):** +1.0% to +18.0% over 2 years, none beat SPY or cleared the hurdle:
  all 30 held. Their RICH came from BASE at -27% to -36%/yr on the 2009 quarters' revenue falls (gas prices passed through, the
  commodities deconsolidation) against 10.6-12.6x guidance; the 6 dates of 2009-06-12 to 2009-07-17 that BASE at 0% would have made
  FAIR returned +10.9% to +18.0%.
- **Scenario landing (2 years):** BULL 69, BASE 35, BEAR 1. EPS did not fall (the Q3 2009 release's nine months, $3.37 against $3.13,
  was the last print of the range), so the multiple, not the earnings, set the outcome on most dates.
- **Profile drift (label only):** then DURABLE, risk 2; the 2026 profile DURABLE, risk 1.

## Hypotheses (for other tickers and periods, never this archive)

- For a utility holding company the RICH class tracked the absolute return well and the relative one badly in a market crash:
  `call_check_2y`'s "and lag the benchmark" may need a regime note before RICH calls are scored across 2008.
- BASE built on reported revenue growth, when revenue is mostly commodity pass-through, turned a 10-12x utility RICH in late 2009; a
  revenue measure without pass-through (or margin-based BASE) is worth testing on other utilities, as a new method version, never here.
- The P/E window from a 1998 listing held the 2002-2003 lows (5.6x, 6.5x) that set the EPP floor at 8-9x; the CHEAP calls near that
  floor were the batch's best absolute returns.

## Tables
### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-09-26) | 39 | -5.1% | -15.6% to +8.0% | 0 | 39 | -10.1% | 0 |
| class RICH, legacy tier WATCHLIST (2008-10-03 to 2008-10-03) | 1 | +15.9% | +15.9% to +15.9% | 0 | 1 | +3.1% | 0 |
| class CHEAP, legacy tier BUY (2008-10-10 to 2008-12-26) | 9 | +34.7% | +28.1% to +49.6% | 7 | 4 | +23.8% | 7 |
| class CHEAP, legacy tier ACCUMULATE (2008-11-21 to 2008-12-05) | 2 | +25.0% | +22.8% to +25.0% | 0 | 0 | +17.6% | 0 |
| class FAIR, legacy tier ACCUMULATE (2008-11-28 to 2008-11-28) | 1 | +14.3% | +14.3% to +14.3% | 0 | 0 | +9.2% | 0 |
| FY07E $3.85 (the Q4 2006 release's $3.75-3.95) (2008-01-04 to 2008-02-22) | 8 | -5.0% | -8.1% to +0.8% | 0 | 8 | -11.8% | 0 |
| FY08E $3.75 (the Q4 2007 release's $3.65-3.85) (2008-02-27 to 2008-08-01) | 23 | -6.2% | -15.6% to +8.0% | 0 | 23 | -9.5% | 0 |
| FY08E $3.9 (the Q2 2008 release's $3.80-4.00) (2008-08-08 to 2008-12-26) | 21 | +22.8% | -6.7% to +49.6% | 7 | 13 | +17.0% | 7 |
| latest print Q3 2007 (2008-01-04 to 2008-02-22) | 8 | -5.0% | -8.1% to +0.8% | 0 | 8 | -11.8% | 0 |
| latest print Q4 2007 (2008-02-27 to 2008-04-25) | 9 | -1.6% | -9.0% to +8.0% | 0 | 9 | -7.5% | 0 |
| latest print Q1 2008 (2008-05-02 to 2008-08-01) | 14 | -9.4% | -15.6% to -1.8% | 0 | 14 | -10.0% | 0 |
| latest print Q2 2008 (2008-08-08 to 2008-11-07) | 14 | +6.4% | -6.7% to +49.6% | 5 | 13 | -4.4% | 5 |
| latest print Q3 2008 (2008-11-11 to 2008-12-26) | 7 | +28.1% | +14.3% to +37.5% | 2 | 0 | +19.8% | 2 |
3y (52 dates with one): 1 of 52 cleared, 29 beat SPY; range -11.9% to +55.5%
1y range -28.1 43.5 excess 2y -34.1 16.6
drawdown -41.3 -21.7
### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2009-01-02 to 2009-06-05) | 9 | +25.6% | +21.2% to +29.2% | 0 | 0 | +15.6% | 0 |
| class FAIR, legacy tier WATCHLIST (2009-02-06 to 2009-02-06) | 1 | +18.7% | +18.7% to +18.7% | 0 | 0 | +8.7% | 0 |
| class CHEAP, legacy tier BUY (2009-02-20 to 2009-05-29) | 13 | +27.6% | +22.8% to +48.5% | 4 | 0 | +16.3% | 4 |
| class RICH, legacy tier ACCUMULATE (2009-06-12 to 2009-07-17) | 5 | +14.7% | +13.2% to +18.0% | 0 | 0 | +7.7% | 5 |
| class RICH, legacy tier WATCHLIST (2009-06-26 to 2009-11-20) | 17 | +8.9% | -0.1% to +12.3% | 0 | 0 | +3.0% | 17 |
| class RICH, legacy tier AVOID (2009-10-16 to 2009-12-31) | 8 | +3.5% | +1.0% to +7.2% | 0 | 0 | -4.4% | 8 |
| FY08E $3.9 (the Q2 2008 release's $3.80-4.00) (2009-01-02 to 2009-02-20) | 8 | +27.1% | +18.7% to +43.3% | 1 | 0 | +16.0% | 1 |
| FY09E $4.475 (the Q4 2008 release's $4.35-4.60) (2009-02-25 to 2009-07-24) | 22 | +24.3% | +6.7% to +48.5% | 3 | 0 | +11.8% | 10 |
| FY09E $4.475 (the Q2 2009 release's $4.35-4.60) (2009-07-31 to 2009-12-31) | 23 | +5.2% | -0.1% to +12.3% | 0 | 0 | +0.8% | 23 |
| latest print Q3 2008 (2009-01-02 to 2009-02-20) | 8 | +27.1% | +18.7% to +43.3% | 1 | 0 | +16.0% | 1 |
| latest print Q4 2008 (2009-02-25 to 2009-05-01) | 10 | +25.8% | +21.7% to +48.5% | 3 | 0 | +14.0% | 3 |
| latest print Q1 2009 (2009-05-06 to 2009-07-24) | 12 | +18.0% | +6.7% to +31.8% | 0 | 0 | +10.7% | 7 |
| latest print Q2 2009 (2009-07-31 to 2009-11-06) | 15 | +7.1% | -0.1% to +12.3% | 0 | 0 | +3.0% | 15 |
| latest print Q3 2009 (2009-11-10 to 2009-12-31) | 8 | +3.5% | +1.0% to +8.9% | 0 | 0 | -4.4% | 8 |
3y (53 dates with one): 11 of 53 cleared, 16 beat SPY; range +34.3% to +65.8%
1y range -4.5 34.2 excess 2y -50.1 -4.9
drawdown -21.7 -20.5

# SRE (Sempra Energy) 2010-2013: hindsight findings

**HINDSIGHT. These are outcomes (`outcome.json`), labels and never inputs.** Nothing here may feed `retro/facts/SRE.json`,
`retro/build_sre.py`, the engine or any rule; a pattern below is a hypothesis to test on other tickers or periods (retro/README.md, "The
one rule"). Written after the 2010-2013 build, validation outputs, README section and firewall result were committed and pushed, from
`retro/generators/sre/findings_tables.py 2010,2011,2012,2013` (2-year total returns with dividends, against SPY and the 15%/yr hurdle).
The 2008-2009 findings above were opened only now, after the 2010-2013 models were committed.

## The calls against what followed

| Class | Dates | Median 2-yr total return | Beat SPY | Cleared 15%/yr | Call held | Median m12-24 average price |
|---|---|---|---|---|---|---|
| RICH | 192 | +48.9% | 150 | 147 | 37 | +29.8% |
| FAIR | 16 | +75.7% | 16 | 16 | 0 | +52.2% |
| CHEAP | 1 | +99.2% | 1 | 1 | 1 | +64.7% |

- **RICH was wrong on most dates of 2010-2012.** Every RICH date from 2011-01-07 to 2012-12-28 (88 dates) cleared the hurdle and beat SPY
  (+46% to +90% over 2 years): the stock re-rated from about 11-12x to 17-20x guidance as Sempra became a utilities-and-infrastructure
  company after the commodities exit. The 2010 RICH dates also mostly cleared it (32 of 51); only 13 of them held.
- **The 2013 RICH dates held better:** at 17-21x guidance (the 91st-100th percentile of the stock's own 1998-2013 range), 24 of 53 held,
  and the 22 dates on the $4.30-4.60 range (from 2013-08-07) returned +11% to +35% (1 cleared the hurdle, 3 beat SPY, 19 held).
- **The FAIR (15) and CHEAP (1) dates of August-December 2011** were the batch's best returns (+68% to +99%), but only the CHEAP date's
  call held; the FAIR expectation (within 15pp of SPY) missed by beating it.
- **The 2010 range read as display only (2010-11-10 to 2011-02-18):** on FY09's $4.52 the 15 dates were RICH 14, FAIR 1; all returned
  +35% to +53% and cleared the hurdle.
- **Scenario landing (2 years):** XBULL 162, BULL 43, BASE 4: the multiple expansion, not EPS, set the outcome.
- **Profile drift (label only):** then DURABLE, risk 2; the 2026 profile DURABLE, risk 1.

## Hypotheses (for other tickers and periods, never this archive)

- A window anchored on the stock's own pre-transformation multiples (1998-2009, a trading and merchant-energy mix) called RICH a company
  whose mix was moving to regulated utilities and contracted infrastructure; a peer-multiple or mix-aware window is worth testing as a
  new method version, never here (a five-year window would have moved 59 classes, mostly to CHEAP or FAIR).
- BEAR at -34% to -37%/yr from one GAAP year (2010) kept the bear case far below what followed; how a single charge-laden year sets BEAR
  for a decade is worth testing across utilities.

## Tables
### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-11-05) | 35 | +36.9% | +10.3% to +57.6% | 24 | 27 | +14.1% | 6 |
| class RICH, legacy tier WATCHLIST (2010-01-15 to 2010-12-31) | 16 | +34.7% | +12.4% to +46.9% | 8 | 9 | +10.3% | 7 |
| class FAIR, legacy tier WATCHLIST (2010-11-26 to 2010-11-26) | 1 | +41.1% | +41.1% to +41.1% | 1 | 1 | +25.5% | 0 |
| FY09E $4.475 (the Q2 2009 release's $4.35-4.60) (2010-01-08 to 2010-02-19) | 7 | +20.5% | +10.3% to +26.3% | 0 | 0 | +4.1% | 7 |
| FY10E $4.375 (the Q4 2009 release's $4.25-4.50) (2010-02-26 to 2010-04-23) | 9 | +25.6% | +21.3% to +36.2% | 2 | 7 | +7.2% | 2 |
| FY10E $3.275 (the 8-K of 2010-04-28's $3.15-3.40) (2010-04-30 to 2010-04-30) | 1 | +39.1% | +39.1% to +39.1% | 1 | 1 | +10.9% | 0 |
| FY10E $3.275 (the Q1 2010 release's $3.15-3.40) (2010-05-05 to 2010-11-05) | 27 | +43.8% | +26.9% to +57.6% | 22 | 21 | +15.2% | 4 |
| FY10E $4.52 (last full year, FY09 (the 2010 range display only)) (2010-11-10 to 2010-12-31) | 8 | +42.7% | +34.7% to +46.9% | 8 | 8 | +24.3% | 0 |
| latest print Q3 2009 (2010-01-08 to 2010-02-19) | 7 | +20.5% | +10.3% to +26.3% | 0 | 0 | +4.1% | 7 |
| latest print Q4 2009 (2010-02-26 to 2010-04-30) | 10 | +26.8% | +21.3% to +39.1% | 3 | 8 | +7.7% | 2 |
| latest print Q1 2010 (2010-05-05 to 2010-07-30) | 13 | +46.9% | +42.6% to +57.6% | 13 | 13 | +16.4% | 0 |
| latest print Q2 2010 (2010-08-04 to 2010-11-05) | 14 | +34.4% | +26.9% to +44.1% | 9 | 8 | +14.5% | 4 |
| latest print Q3 2010 (2010-11-10 to 2010-12-31) | 8 | +42.7% | +34.7% to +46.9% | 8 | 8 | +24.3% | 0 |
3y (52 dates with one): 50 of 52 cleared, 52 beat SPY; range +42.6% to +95.1%
1y range -3.6 23.7 excess 2y -9.3 28.3
drawdown -18.5 -17.9

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2011-01-07 to 2011-02-18) | 7 | +50.0% | +46.3% to +53.1% | 7 | 7 | +25.6% | 0 |
| class RICH, legacy tier AVOID (2011-02-25 to 2011-12-30) | 29 | +60.9% | +49.8% to +89.9% | 29 | 29 | +35.9% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2011-08-10 to 2011-08-10) | 1 | +99.2% | +99.2% to +99.2% | 1 | 1 | +64.7% | 1 |
| class FAIR, legacy tier WATCHLIST (2011-08-19 to 2011-12-16) | 15 | +75.7% | +72.4% to +84.9% | 15 | 15 | +52.2% | 0 |
| FY10E $4.52 (last full year, FY09 (the 2010 range display only)) (2011-01-07 to 2011-02-18) | 7 | +50.0% | +46.3% to +53.1% | 7 | 7 | +25.6% | 0 |
| FY11E $4.15 (the Q4 2010 release's $4.00-4.30) (2011-02-25 to 2011-08-05) | 24 | +60.2% | +49.8% to +89.9% | 24 | 24 | +31.9% | 0 |
| FY11E $4.15 (the Q2 2011 release's $4.00-4.30) (2011-08-10 to 2011-10-28) | 12 | +75.7% | +68.5% to +99.2% | 12 | 12 | +51.1% | 1 |
| FY11E $4.15 (the Q3 2011 release's $4.00-4.30) (2011-11-04 to 2011-12-30) | 9 | +75.4% | +70.7% to +84.9% | 9 | 9 | +51.9% | 0 |
| latest print Q3 2010 (2011-01-07 to 2011-02-18) | 7 | +50.0% | +46.3% to +53.1% | 7 | 7 | +25.6% | 0 |
| latest print Q4 2010 (2011-02-25 to 2011-05-06) | 11 | +58.2% | +49.8% to +62.8% | 11 | 11 | +29.6% | 0 |
| latest print Q1 2011 (2011-05-10 to 2011-08-05) | 13 | +60.9% | +53.7% to +89.9% | 13 | 13 | +38.3% | 0 |
| latest print Q2 2011 (2011-08-10 to 2011-10-28) | 12 | +75.7% | +68.5% to +99.2% | 12 | 12 | +51.1% | 1 |
| latest print Q3 2011 (2011-11-04 to 2011-12-30) | 9 | +75.4% | +70.7% to +84.9% | 9 | 9 | +51.9% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +87.0% to +136.6%
1y range 9.5 55.7 excess 2y 20.0 45.9
drawdown -17.9 -9.6

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-01-06 to 2012-12-28) | 52 | +64.7% | +49.2% to +75.5% | 52 | 52 | +42.4% | 0 |
| FY11E $4.15 (the Q3 2011 release's $4.00-4.30) (2012-01-06 to 2012-02-24) | 8 | +68.5% | +64.7% to +72.8% | 8 | 8 | +47.5% | 0 |
| FY12E $4.15 (the Q4 2011 release's $4.00-4.30) (2012-02-29 to 2012-04-27) | 9 | +66.6% | +58.3% to +73.1% | 9 | 9 | +44.6% | 0 |
| FY12E $4.15 (the Q1 2012 release's $4.00-4.30) (2012-05-04 to 2012-07-27) | 13 | +58.4% | +50.4% to +64.4% | 13 | 13 | +35.0% | 0 |
| FY12E $4.15 (the Q2 2012 release's $4.00-4.30) (2012-08-03 to 2012-11-02) | 14 | +65.7% | +49.2% to +72.0% | 14 | 14 | +42.7% | 0 |
| FY12E $4.15 (the Q3 2012 release's $4.00-4.30) (2012-11-07 to 2012-12-28) | 8 | +71.0% | +58.3% to +75.5% | 8 | 8 | +45.1% | 0 |
| latest print Q3 2011 (2012-01-06 to 2012-02-24) | 8 | +68.5% | +64.7% to +72.8% | 8 | 8 | +47.5% | 0 |
| latest print Q4 2011 (2012-02-29 to 2012-04-27) | 9 | +66.6% | +58.3% to +73.1% | 9 | 9 | +44.6% | 0 |
| latest print Q1 2012 (2012-05-04 to 2012-07-27) | 13 | +58.4% | +50.4% to +64.4% | 13 | 13 | +35.0% | 0 |
| latest print Q2 2012 (2012-08-03 to 2012-11-02) | 14 | +65.7% | +49.2% to +72.0% | 14 | 14 | +42.7% | 0 |
| latest print Q3 2012 (2012-11-07 to 2012-12-28) | 8 | +71.0% | +58.3% to +75.5% | 8 | 8 | +45.1% | 0 |
3y (52 dates with one): 46 of 52 cleared, 40 beat SPY; range +39.5% to +115.3%
1y range 19.6 41.7 excess 2y 2.2 36.0
drawdown -9.6 -7.4

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 53 | +32.5% | +11.1% to +62.8% | 27 | 26 | +27.7% | 24 |
| FY12E $4.15 (the Q3 2012 release's $4.00-4.30) (2013-01-04 to 2013-02-22) | 8 | +61.4% | +46.4% to +62.8% | 8 | 8 | +37.8% | 0 |
| FY13E $4.55 (the Q4 2012 release's $4.30-4.80) (2013-02-27 to 2013-08-02) | 23 | +36.1% | +20.3% to +46.5% | 18 | 15 | +30.9% | 5 |
| FY13E $4.45 (the Q2 2013 release's $4.30-4.60) (2013-08-07 to 2013-12-31) | 22 | +17.2% | +11.1% to +34.5% | 1 | 3 | +20.3% | 19 |
| latest print Q3 2012 (2013-01-04 to 2013-02-22) | 8 | +61.4% | +46.4% to +62.8% | 8 | 8 | +37.8% | 0 |
| latest print Q4 2012 (2013-02-27 to 2013-04-26) | 9 | +41.2% | +35.6% to +46.5% | 9 | 8 | +31.5% | 0 |
| latest print Q1 2013 (2013-05-03 to 2013-08-02) | 14 | +33.5% | +20.3% to +41.7% | 9 | 7 | +30.9% | 5 |
| latest print Q2 2013 (2013-08-07 to 2013-11-01) | 13 | +18.3% | +12.7% to +34.5% | 1 | 2 | +22.4% | 11 |
| latest print Q3 2013 (2013-11-06 to 2013-12-31) | 9 | +14.3% | +11.1% to +20.2% | 0 | 1 | +16.0% | 8 |
3y (53 dates with one): 1 of 53 cleared, 24 beat SPY; range +15.6% to +52.8%
1y range 15.5 33.8 excess 2y -7.8 20.6
drawdown -22.2 -7.4

# SRE (Sempra Energy) 2014-2017: hindsight findings

**HINDSIGHT. These are outcomes (`outcome.json`), labels and never inputs.** Nothing here may feed `retro/facts/SRE.json`,
`retro/build_sre.py`, the engine or any rule; a pattern below is a hypothesis to test on other tickers or periods (retro/README.md, "The
one rule"). Written after the 2014-2017 build, validation outputs, README section and firewall result were committed and pushed, from
`retro/generators/sre/findings_tables.py 2014,2015,2016,2017` (2-year total returns with dividends, against SPY and the 15%/yr hurdle).
The 2008-2013 findings above were opened only now, after the 2014-2017 models were committed.

## The calls against what followed

| Class | Dates | Median 2-yr total return | Beat SPY | Cleared 15%/yr | Call held | Median m12-24 average price |
|---|---|---|---|---|---|---|
| RICH | 208 | +16.0% | 50 | 11 | 157 | +5.1% |

- **RICH held on most dates (157 of 208), unlike 2010-2012.** At 18.6-26.2x the year's EPS against a window median of 12.5-18.2x, the
  2-year returns ran -7.6% to +48.1%; only 11 dates cleared the hurdle and 50 beat SPY. The call held on 40 of 51 dates of 2014, 47 of
  53 of 2015 and 49 of 52 of 2016, and on 21 of 52 of 2017, when 31 dates beat SPY (+14% to +48%) over windows that included the 2018 close of the Oncor merger.
- **The worst dates were late 2014 and early 2015** (the Q3 2014 print to 2015-02-20: -7.6% to +5.1%), the stock's 2-year drawdown
  reaching -24.9%.
- **FY2015 at GAAP (the 2015 ranges display only, FY14's $4.71 standing, 2015-02-27 to 2016-02-19):** RICH on all 52 dates either way
  (the sensitivity moved no class); the call held on 46 of them.
- **Scenario landing (2 years):** BULL 176, XBULL 31, BASE 1: none landed at BEAR (-36.7%/yr on every date, from 2010's GAAP year).
- **Profile drift (label only):** then DURABLE, risk 2; the 2026 profile DURABLE, risk 1.

## Hypotheses (for other tickers and periods, never this archive)

- Once the stock's own window had absorbed the 2011-2013 re-rating (median 12.5x in 2014 rising to 18.2x in 2017), RICH at the top of
  that range became a fair warning of below-hurdle returns for a regulated-utility mix; the 2010-2012 misses and the 2014-2016 hits
  together suggest the window lags a change of business mix by about its length, worth testing as a new method version, never here.
- A BEAR case set by one charge-laden GAAP year (2010) stayed far below every outcome for a second batch; the same question as in
  2010-2013.

## Tables
### 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 51 | +9.3% | -7.6% to +18.3% | 0 | 11 | -1.1% | 40 |
| FY13E $4.45 (the Q2 2013 release's $4.30-4.60) (2014-01-10 to 2014-02-21) | 7 | +8.1% | +1.5% to +10.4% | 0 | 2 | +9.8% | 5 |
| FY14E $4.4 (the Q4 2013 release's $4.25-4.55) (2014-02-28 to 2014-04-25) | 9 | +12.5% | +6.9% to +14.8% | 0 | 0 | +3.9% | 9 |
| FY14E $4.4 (the Q1 2014 release's $4.25-4.55) (2014-05-02 to 2014-12-26) | 35 | +8.2% | -7.6% to +18.3% | 0 | 9 | -2.1% | 26 |
| latest print Q3 2013 (2014-01-10 to 2014-02-21) | 7 | +8.1% | +1.5% to +10.4% | 0 | 2 | +9.8% | 5 |
| latest print Q4 2013 (2014-02-28 to 2014-04-25) | 9 | +12.5% | +6.9% to +14.8% | 0 | 0 | +3.9% | 9 |
| latest print Q1 2014 (2014-05-02 to 2014-08-01) | 14 | +13.7% | +9.3% to +18.3% | 0 | 9 | -0.8% | 5 |
| latest print Q2 2014 (2014-08-08 to 2014-10-31) | 13 | +6.3% | +0.7% to +11.6% | 0 | 0 | -2.8% | 13 |
| latest print Q3 2014 (2014-11-05 to 2014-12-26) | 8 | -4.4% | -7.6% to +0.6% | 0 | 0 | -6.6% | 8 |
3y (51 dates with one): 0 of 51 cleared, 0 beat SPY; range +1.2% to +27.1%
1y range -14.0 30.4 excess 2y -19.6 8.1
drawdown -24.9 -24.9
### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +17.3% | -6.1% to +39.6% | 4 | 5 | +4.5% | 47 |
| FY14E $4.4 (the Q1 2014 release's $4.25-4.55) (2015-01-02 to 2015-02-20) | 8 | -3.2% | -6.1% to +5.1% | 0 | 0 | -6.5% | 8 |
| FY15E $4.71 (last full year, FY14 (the 2015 range display only)) (2015-02-27 to 2015-12-31) | 45 | +18.6% | +3.9% to +39.6% | 4 | 5 | +6.3% | 39 |
| latest print Q3 2014 (2015-01-02 to 2015-02-20) | 8 | -3.2% | -6.1% to +5.1% | 0 | 0 | -6.5% | 8 |
| latest print Q4 2014 (2015-02-27 to 2015-05-01) | 10 | +8.3% | +3.9% to +10.8% | 0 | 0 | -1.9% | 10 |
| latest print Q1 2015 (2015-05-06 to 2015-07-31) | 13 | +17.0% | +10.3% to +20.0% | 0 | 0 | +4.3% | 13 |
| latest print Q2 2015 (2015-08-05 to 2015-10-30) | 13 | +22.4% | +15.4% to +39.6% | 3 | 5 | +9.7% | 8 |
| latest print Q3 2015 (2015-11-04 to 2015-12-31) | 9 | +26.1% | +18.5% to +36.1% | 1 | 0 | +14.5% | 8 |
3y (53 dates with one): 0 of 53 cleared, 2 beat SPY; range +0.2% to +40.3%
1y range -18.2 19.4 excess 2y -23.2 8.4
drawdown -24.4 -17.3
### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +15.3% | -1.3% to +30.7% | 0 | 3 | +8.9% | 49 |
| FY15E $4.71 (last full year, FY14 (the 2015 range display only)) (2016-01-08 to 2016-02-19) | 7 | +19.0% | +16.3% to +30.7% | 0 | 0 | +20.7% | 7 |
| FY16E $5.0 (the Q4 2015 release's $4.80-5.20) (2016-02-26 to 2016-04-29) | 10 | +15.0% | +11.1% to +21.2% | 0 | 0 | +10.4% | 10 |
| FY16E $4.8 (the Q1 2016 release's $4.60-5.00) (2016-05-05 to 2016-07-29) | 13 | +8.1% | -1.3% to +12.2% | 0 | 0 | +2.3% | 13 |
| FY16E $4.8 (the Q2 2016 release's $4.60-5.00) (2016-08-05 to 2016-10-28) | 13 | +17.1% | +11.6% to +20.0% | 0 | 0 | +6.9% | 13 |
| FY16E $4.8 (the Q3 2016 release's $4.60-5.00) (2016-11-03 to 2016-12-30) | 9 | +21.8% | +13.4% to +29.0% | 0 | 3 | +11.1% | 6 |
| latest print Q3 2015 (2016-01-08 to 2016-02-19) | 7 | +19.0% | +16.3% to +30.7% | 0 | 0 | +20.7% | 7 |
| latest print Q4 2015 (2016-02-26 to 2016-04-29) | 10 | +15.0% | +11.1% to +21.2% | 0 | 0 | +10.4% | 10 |
| latest print Q1 2016 (2016-05-05 to 2016-07-29) | 13 | +8.1% | -1.3% to +12.2% | 0 | 0 | +2.3% | 13 |
| latest print Q2 2016 (2016-08-05 to 2016-10-28) | 13 | +17.1% | +11.6% to +20.0% | 0 | 0 | +6.9% | 13 |
| latest print Q3 2016 (2016-11-03 to 2016-12-30) | 9 | +21.8% | +13.4% to +29.0% | 0 | 3 | +11.1% | 6 |
3y (52 dates with one): 10 of 52 cleared, 16 beat SPY; range +28.7% to +60.8%
1y range -0.4 30.0 excess 2y -38.2 5.6
drawdown -17.6 -17.3
### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +24.4% | +14.0% to +48.1% | 7 | 31 | +6.2% | 21 |
| FY16E $4.8 (the Q3 2016 release's $4.60-5.00) (2017-01-06 to 2017-02-24) | 8 | +18.3% | +14.0% to +20.3% | 0 | 1 | +9.3% | 7 |
| FY17E $5.05 (the Q4 2016 release's $4.85-5.25) (2017-03-01 to 2017-05-05) | 10 | +19.5% | +16.9% to +23.3% | 0 | 0 | +3.2% | 10 |
| FY17E $5.05 (the Q1 2017 release's $4.85-5.25) (2017-05-10 to 2017-07-28) | 12 | +28.1% | +17.8% to +31.7% | 0 | 10 | +5.3% | 2 |
| FY17E $5.15 (the Q2 2017 release's $5.00-5.30) (2017-08-04 to 2017-12-29) | 22 | +29.0% | +21.9% to +48.1% | 7 | 20 | +9.4% | 2 |
| latest print Q3 2016 (2017-01-06 to 2017-02-24) | 8 | +18.3% | +14.0% to +20.3% | 0 | 1 | +9.3% | 7 |
| latest print Q4 2016 (2017-03-01 to 2017-05-05) | 10 | +19.5% | +16.9% to +23.3% | 0 | 0 | +3.2% | 10 |
| latest print Q1 2017 (2017-05-10 to 2017-07-28) | 12 | +28.1% | +17.8% to +31.7% | 0 | 10 | +5.3% | 2 |
| latest print Q2 2017 (2017-08-04 to 2017-10-27) | 13 | +26.2% | +21.9% to +38.0% | 4 | 12 | +5.8% | 1 |
| latest print Q3 2017 (2017-10-31 to 2017-12-29) | 9 | +29.7% | +23.4% to +48.1% | 3 | 8 | +10.1% | 1 |
3y (52 dates with one): 7 of 52 cleared, 11 beat SPY; range -1.5% to +67.1%
1y range -8.9 9.7 excess 2y -8.5 23.1
drawdown -17.6 -10.9

# SRE (Sempra Energy) 2018-2021: hindsight findings

**HINDSIGHT. These are outcomes (`outcome.json`), labels and never inputs.** Nothing here may feed `retro/facts/SRE.json`,
`retro/build_sre.py`, the engine or any rule; a pattern below is a hypothesis to test on other tickers or periods (retro/README.md, "The
one rule"). Written after the 2018-2021 build, validation outputs, README section and firewall result were committed and pushed, from
`retro/generators/sre/findings_tables.py 2018,2019,2020,2021` (2-year total returns with dividends, against SPY and the 15%/yr hurdle).
The 2008-2017 findings above were opened only now, after the 2018-2021 models were committed.

## The calls against what followed

| Class | Dates | Median 2-yr total return | Beat SPY | Cleared 15%/yr | Call held | Median m12-24 average price |
|---|---|---|---|---|---|---|
| RICH | 137 | +13.1% | 46 | 18 | 91 | +13.6% |
| CHEAP | 68 | +22.6% | 57 | 24 | 67 | +16.0% |
| FAIR | 4 | +31.1% | 2 | 1 | 2 | +9.1% |

- **RICH held on all 52 dates of 2019** (FY19E $6.00-6.25 at 20.1-25.8x against a 19.2-19.9x median): their 2-year windows ran into the
  2020 fall, -10.2% to +19.4%, none beating SPY. In 2018 it held on 29 of 52: the 8 January-February dates on FY17E $5.15 returned +43% to
  +59% (the call missed on all 8), the FY18E dates a median +15.7%.
- **CHEAP from the March 2020 fall held on 67 of 68 dates.** The 2020 CHEAP dates (32 of them, 2020-03-13 to 2020-10-30, BUY or ACCUMULATE)
  returned +12.9% to +71.7% (median about +39%), 21 clearing the hurdle; the 2021 CHEAP dates on FY21E $7.71-7.80 a median +15.7%, every one
  beating SPY but only 3 clearing the hurdle.
- **The late-2020 and January-February 2021 RICH dates missed** (RICH on 14 of the 15 dates from 2020-11-13, when Q3 2020's -4.1% revenue
  set BASE): +21.5% to +39.0%, the call held on none.
- **FY21E GAAP $3.31 (the Q3 2021 range with the Aliso Canyon charge, 2021-11-05 to 2021-12-31):** RICH and AVOID on all 9 at 37-40x;
  they returned +20.0% to +28.7% and beat SPY on all 9, so the call held on none. The sensitivity that reads the 2021 marks as one-offs
  (the adjusted ranges as the guides) moved these 9 to CHEAP; that reading may not be adopted here because it scored better.
- **Scenario landing (2 years):** BASE 131, BULL 56, XBULL 17, BEAR 5 (the CHEAP dates of 2021-10-01 to 2021-10-29, which still
  returned +11.6% to +16.5%: the 2-year price, about $136-139 on the as-of share basis, sat nearer the $108 BEAR price than the $172
  BASE price).
- **Profile drift (label only):** then DURABLE, risk 2; the 2026 profile DURABLE, risk 1.

## Hypotheses (for other tickers and periods, never this archive)

- A GAAP range carrying one very large booked charge (the Aliso Canyon settlement in the Q3 2021 range) turns a utility holding company
  RICH at 37-40x for one quarter; the class then tracks the accounting basis rather than the business. Whether a guide with a single
  listed one-off should be read on the company's own figure without only that item (no such figure was published here) is a question for
  a new method version, tested on other tickers.
- BASE set by one quarter's revenue as reported (commodity pass-through at a gas and electric utility) flipped late-2020 dates to RICH
  while the earnings guide rose; the same question as in 2008-2009 and 2010-2013 on revenue growth as BASE for a utility.

## Tables

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +18.5% | -15.0% to +59.2% | 10 | 23 | +20.5% | 29 |
| FY17E $5.15 (the Q2 2017 release's $5.00-5.30) (2018-01-05 to 2018-02-23) | 8 | +55.3% | +43.1% to +59.2% | 8 | 8 | +28.4% | 0 |
| FY18E $5.55 (the Q4 2017 release's $5.30-5.80) (2018-02-28 to 2018-10-12) | 33 | +15.7% | -15.0% to +40.4% | 2 | 15 | +20.2% | 18 |
| FY18E $5.55 (the 8-K of 2018-10-18's $5.30-5.80) (2018-10-19 to 2018-11-02) | 3 | +23.4% | +16.5% to +24.3% | 0 | 0 | +17.2% | 3 |
| FY18E $5.55 (the Q3 2018 release's $5.30-5.80) (2018-11-08 to 2018-12-28) | 8 | +21.3% | +12.5% to +25.4% | 0 | 0 | +14.4% | 8 |
| latest print Q3 2017 (2018-01-05 to 2018-02-23) | 8 | +55.3% | +43.1% to +59.2% | 8 | 8 | +28.4% | 0 |
| latest print Q4 2017 (2018-02-28 to 2018-05-04) | 10 | +18.5% | -15.0% to +35.1% | 1 | 9 | +26.3% | 1 |
| latest print Q1 2018 (2018-05-08 to 2018-08-03) | 13 | +14.1% | +8.4% to +40.4% | 1 | 6 | +20.2% | 7 |
| latest print Q2 2018 (2018-08-07 to 2018-11-02) | 13 | +16.1% | +6.9% to +24.3% | 0 | 0 | +16.6% | 13 |
| latest print Q3 2018 (2018-11-08 to 2018-12-28) | 8 | +21.3% | +12.5% to +25.4% | 0 | 0 | +14.4% | 8 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +14.7% to +46.3%
1y range 5.2 44.3 excess 2y -36.2 40.0
drawdown -45.0 -10.9
### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +3.1% | -10.2% to +19.4% | 0 | 0 | -6.8% | 52 |
| FY18E $5.55 (the Q3 2018 release's $5.30-5.80) (2019-01-04 to 2019-02-22) | 8 | +15.0% | +10.3% to +19.4% | 0 | 0 | +12.4% | 8 |
| FY19E $6.0 (the Q4 2018 release's $5.70-6.30) (2019-02-27 to 2019-05-03) | 10 | +11.5% | +3.1% to +14.8% | 0 | 0 | -1.1% | 10 |
| FY19E $6.0 (the Q1 2019 release's $5.70-6.30) (2019-05-08 to 2019-07-26) | 12 | +7.3% | -1.4% to +16.1% | 0 | 0 | -6.8% | 12 |
| FY19E $6.0 (the Q2 2019 release's $5.70-6.30) (2019-08-02 to 2019-10-25) | 13 | -1.1% | -9.6% to +2.9% | 0 | 0 | -8.6% | 13 |
| FY19E $6.25 (the Q3 2019 release's $6.00-6.50) (2019-11-01 to 2019-12-27) | 9 | -9.0% | -10.2% to -5.7% | 0 | 0 | -11.3% | 9 |
| latest print Q3 2018 (2019-01-04 to 2019-02-22) | 8 | +15.0% | +10.3% to +19.4% | 0 | 0 | +12.4% | 8 |
| latest print Q4 2018 (2019-02-27 to 2019-05-03) | 10 | +11.5% | +3.1% to +14.8% | 0 | 0 | -1.1% | 10 |
| latest print Q1 2019 (2019-05-08 to 2019-07-26) | 12 | +7.3% | -1.4% to +16.1% | 0 | 0 | -6.8% | 12 |
| latest print Q2 2019 (2019-08-02 to 2019-10-25) | 13 | -1.1% | -9.6% to +2.9% | 0 | 0 | -8.6% | 13 |
| latest print Q3 2019 (2019-11-01 to 2019-12-27) | 9 | -9.0% | -10.2% to -5.7% | 0 | 0 | -11.3% | 9 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +8.3% to +44.2%
1y range -17.8 44.7 excess 2y -63.0 -29.6
drawdown -45.0 -45.0
### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-02-21) | 8 | -8.2% | -12.2% to -2.3% | 0 | 0 | -16.9% | 8 |
| class RICH, legacy tier WATCHLIST (2020-02-28 to 2020-03-06) | 2 | +13.1% | +9.3% to +13.1% | 0 | 0 | -5.5% | 2 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-10-30) | 26 | +39.5% | +12.9% to +71.7% | 17 | 18 | +18.2% | 25 |
| class FAIR, legacy tier ACCUMULATE (2020-04-09 to 2020-04-09) | 1 | +36.7% | +36.7% to +36.7% | 1 | 0 | +3.9% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2020-04-17 to 2020-07-31) | 6 | +39.3% | +28.2% to +44.6% | 4 | 3 | +12.8% | 6 |
| class FAIR, legacy tier WATCHLIST (2020-06-05 to 2020-06-05) | 1 | +26.3% | +26.3% to +26.3% | 0 | 0 | +4.5% | 1 |
| class FAIR, legacy tier BUY (2020-11-06 to 2020-11-06) | 1 | +31.1% | +31.1% to +31.1% | 0 | 1 | +20.3% | 0 |
| class RICH, legacy tier ACCUMULATE (2020-11-13 to 2020-11-13) | 1 | +21.5% | +21.5% to +21.5% | 0 | 1 | +12.1% | 0 |
| class RICH, legacy tier BUY (2020-11-20 to 2020-12-31) | 7 | +32.1% | +26.4% to +36.4% | 3 | 7 | +19.3% | 0 |
| FY19E $6.25 (the Q3 2019 release's $6.00-6.50) (2020-01-03 to 2020-02-21) | 8 | -8.2% | -12.2% to -2.3% | 0 | 0 | -16.9% | 8 |
| FY20E $7.1 (the Q4 2019 release's $6.70-7.50) (2020-02-28 to 2020-05-01) | 10 | +41.8% | +9.3% to +71.7% | 8 | 0 | +10.8% | 9 |
| FY20E $7.1 (the Q1 2020 release's $6.70-7.50) (2020-05-05 to 2020-07-31) | 13 | +33.3% | +26.3% to +42.4% | 7 | 8 | +13.1% | 12 |
| FY20E $7.5 (the Q2 2020 release's $7.20-7.80) (2020-08-06 to 2020-12-31) | 22 | +32.1% | +12.9% to +55.0% | 10 | 22 | +19.3% | 13 |
| latest print Q3 2019 (2020-01-03 to 2020-02-21) | 8 | -8.2% | -12.2% to -2.3% | 0 | 0 | -16.9% | 8 |
| latest print Q4 2019 (2020-02-28 to 2020-05-01) | 10 | +41.8% | +9.3% to +71.7% | 8 | 0 | +10.8% | 9 |
| latest print Q1 2020 (2020-05-05 to 2020-07-31) | 13 | +33.3% | +26.3% to +42.4% | 7 | 8 | +13.1% | 12 |
| latest print Q2 2020 (2020-08-06 to 2020-10-30) | 13 | +32.8% | +12.9% to +55.0% | 7 | 13 | +18.5% | 13 |
| latest print Q3 2020 (2020-11-06 to 2020-12-31) | 9 | +31.1% | +21.5% to +36.4% | 3 | 9 | +19.3% | 0 |
3y (53 dates with one): 2 of 53 cleared, 0 beat SPY; range +5.6% to +60.2%
1y range -21.4 32.2 excess 2y -56.6 29.8
drawdown -45.0 -16.9
### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2021-01-08 to 2021-10-29) | 34 | +15.7% | +11.2% to +41.6% | 3 | 34 | +16.3% | 34 |
| class RICH, legacy tier BUY (2021-01-15 to 2021-02-19) | 6 | +37.5% | +30.6% to +39.0% | 5 | 6 | +27.0% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2021-04-16 to 2021-05-14) | 2 | +17.6% | +17.3% to +17.6% | 0 | 2 | +13.7% | 2 |
| class FAIR, legacy tier ACCUMULATE (2021-06-11 to 2021-06-11) | 1 | +10.2% | +10.2% to +10.2% | 0 | 1 | +9.1% | 1 |
| class RICH, legacy tier AVOID (2021-11-05 to 2021-12-31) | 9 | +22.8% | +20.0% to +28.7% | 0 | 9 | +17.5% | 0 |
| FY20E $7.5 (the Q2 2020 release's $7.20-7.80) (2021-01-08 to 2021-02-19) | 7 | +36.5% | +30.6% to +39.0% | 6 | 7 | +27.0% | 1 |
| FY21E $7.8 (the Q4 2020 release's $7.50-8.10) (2021-02-26 to 2021-04-30) | 10 | +21.0% | +14.9% to +41.6% | 2 | 10 | +19.6% | 10 |
| FY21E $7.72 (the Q1 2021 release's $7.42-8.02) (2021-05-06 to 2021-07-30) | 13 | +14.7% | +10.2% to +22.6% | 0 | 13 | +14.5% | 13 |
| FY21E $7.71 (the Q2 2021 release's $7.41-8.01) (2021-08-06 to 2021-10-29) | 13 | +15.2% | +11.6% to +16.9% | 0 | 13 | +16.0% | 13 |
| FY21E $3.31 (the Q3 2021 release's $3.01-3.61) (2021-11-05 to 2021-12-31) | 9 | +22.8% | +20.0% to +28.7% | 0 | 9 | +17.5% | 0 |
| latest print Q3 2020 (2021-01-08 to 2021-02-19) | 7 | +36.5% | +30.6% to +39.0% | 6 | 7 | +27.0% | 1 |
| latest print Q4 2020 (2021-02-26 to 2021-04-30) | 10 | +21.0% | +14.9% to +41.6% | 2 | 10 | +19.6% | 10 |
| latest print Q1 2021 (2021-05-06 to 2021-07-30) | 13 | +14.7% | +10.2% to +22.6% | 0 | 13 | +14.5% | 13 |
| latest print Q2 2021 (2021-08-06 to 2021-10-29) | 13 | +15.2% | +11.6% to +16.9% | 0 | 13 | +16.0% | 13 |
| latest print Q3 2021 (2021-11-05 to 2021-12-31) | 9 | +22.8% | +20.0% to +28.7% | 0 | 9 | +17.5% | 0 |
3y (52 dates with one): 4 of 52 cleared, 25 beat SPY; range +6.2% to +65.0%
1y range 4.5 38.1 excess 2y 5.2 34.3
drawdown -25.7 -20.4

# SRE (Sempra) 2022-2026: hindsight findings

**HINDSIGHT. These are outcomes (`outcome.json`), labels and never inputs.** Nothing here may feed `retro/facts/SRE.json`,
`retro/build_sre.py`, the engine or any rule; a pattern below is a hypothesis to test on other tickers or periods (retro/README.md, "The
one rule"). Written after the 2022-2026 build, validation outputs, README section and firewall result were committed and pushed, from
`retro/generators/sre/findings_tables.py 2022,2023,2024,2025,2026` (2-year total returns with dividends, against SPY and the 15%/yr
hurdle). The 2008-2021 findings above were opened only now, after the 2022-2026 models were committed. Only the 154 dates to 2024-12-13
have a 2-year horizon; the 104 from 2024-12-20 have none yet (74 a 1-year one).

## The calls against what followed

| Class | Dates with 2 years | Median 2-yr total return | Beat SPY | Cleared 15%/yr | Call held | Median m12-24 average price |
|---|---|---|---|---|---|---|
| RICH | 39 | +9.3% | 3 | 0 | 36 | +6.8% |
| CHEAP | 107 | +14.8% | 8 | 23 | 23 | +9.4% |
| FAIR | 8 | +7.5% | 0 | 0 | 0 | -3.7% |

- **A utility that lagged SPY almost throughout:** 11 of the 154 dates beat SPY over two years (the 2-year excess ran -50.6pp to +18.6pp),
  so the CHEAP calls held only where the return also cleared the hurdle: 23 of 107, all from 2023-08-25 (the post-split FY23E $4.54-4.59
  dates, +18.4% to +45.2%) and the FY24E $4.75 dates of 2024-02-28 to 2024-05-03 (+36.8% to +51.3%, 7 of 10 beating SPY). The 2022 CHEAP
  dates (FY22E $8.40, then the GAAP $7.20-7.22) returned -14.3% to +26.1% and none cleared the hurdle.
- **FY22E $8.40, the unlabelled range used as published (2022-02-25 to 2022-04-29):** CHEAP on all 10; they returned -14.3% to +8.4%, the
  call held on none. The sensitivity that voids each range from its first filing moved only 5 dates of March 2023, not these (FY2021
  excluded leaves FY20's $8.03 standing, close to the range); that reading may not be adopted here because it would have scored differently.
- **RICH held on 36 of 39:** the FY21E GAAP $3.31 dates of January-February 2022 (40-42x, +9.3% to +17.4%, 4 of 7 held), the Q1 2022 GAAP
  range's 9 RICH dates, the 4 of April 2023 on FY23E $8.90 (-8.9% to +3.6%), the 13 after Q1 2024's -44.5% revenue (+14.6% to +30.7%: held, as none cleared the hurdle) and the FY24E $5.01 dates
  of November-December 2024 (-13.7% to -3.6%).
- **The 2025-2026 RICH run (34 dates without a 1-year horizon, 30 with one):** the 30 returned a median +3.1% over one year (2 beat SPY); the
  CHEAP dates of early 2025 a median +28.6% (13 of 22 beat SPY). These are 1-year labels, not 2-year ones.
- **Scenario landing (2 years):** BASE 70, BEAR 62, BULL 15, XBULL 7: the BEAR landings are 30 dates of February-October 2022, 19 of
  January-July 2023 and 13 of May-December 2024, whose 2-year prices sat nearer the BEAR price than BASE's (2022's BASE carried +17% to +29%
  revenue growth, gas prices passed through).
- **Profile drift (label only):** then DURABLE, risk 2; the 2026 profile DURABLE, risk 1.

## Hypotheses (for other tickers and periods, never this archive)

- BASE set by one quarter's revenue as reported at a gas utility (the 2022 gas-price surge, the Q1 2024 -44.5% fall) again moved classes
  that the earnings guide did not: the same question as in every earlier SRE range on revenue growth as BASE for a utility with commodity
  pass-through.
- A distorted year excluded on a narrow margin (FY2021, $38 million of $1,254 million) moved 52 classes when kept; whether the AAPL FY2002
  test needs a tolerance band near its threshold is a question for a new method version, tested on other tickers.
- GAAP guidance ranges that carry booked held-for-sale tax items or expected sale gains (FY2025 to $2.38-2.78, FY2026 $7.41-8.41) swing the
  current-year P/E from 34x to 10x within a year; the class then tracks the accounting basis, as in 2021.

## Tables

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-02-18) | 7 | +11.6% | +9.3% to +17.4% | 0 | 3 | +7.6% | 4 |
| class CHEAP, legacy tier BUY (2022-02-25 to 2022-10-28) | 19 | +4.5% | -14.3% to +26.1% | 0 | 0 | -5.7% | 0 |
| class RICH, legacy tier WATCHLIST (2022-05-06 to 2022-07-29) | 6 | +1.6% | -6.1% to +3.4% | 0 | 0 | -10.7% | 6 |
| class RICH, legacy tier ACCUMULATE (2022-06-10 to 2022-07-22) | 3 | +4.6% | +3.2% to +7.3% | 0 | 0 | -6.0% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2022-06-24 to 2022-12-30) | 12 | +10.6% | +0.7% to +25.4% | 0 | 0 | -3.1% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-08-19 to 2022-12-09) | 3 | +0.9% | +0.7% to +16.9% | 0 | 0 | -14.1% | 0 |
| class FAIR, legacy tier WATCHLIST (2022-11-25 to 2022-12-02) | 2 | +21.8% | +16.8% to +21.8% | 0 | 0 | -5.9% | 0 |
| FY21E $3.31 (the Q3 2021 release's $3.01-3.61) (2022-01-07 to 2022-02-18) | 7 | +11.6% | +9.3% to +17.4% | 0 | 3 | +7.6% | 4 |
| FY22E $8.4 (the Q4 2021 release's $8.10-8.70) (2022-02-25 to 2022-04-29) | 10 | -4.6% | -14.3% to +8.4% | 0 | 0 | -10.6% | 0 |
| FY22E $7.41 (the Q1 2022 release's $7.11-7.71) (2022-05-06 to 2022-07-29) | 13 | +3.4% | -6.1% to +14.1% | 0 | 0 | -6.6% | 9 |
| FY22E $7.2 (the Q2 2022 release's $6.90-7.50) (2022-08-05 to 2022-10-28) | 13 | +4.9% | +0.7% to +26.1% | 0 | 0 | -9.0% | 0 |
| FY22E $7.22 (the Q3 2022 release's $7.07-7.37) (2022-11-04 to 2022-12-30) | 9 | +19.3% | +10.6% to +25.4% | 0 | 0 | -2.2% | 0 |
| latest print Q3 2021 (2022-01-07 to 2022-02-18) | 7 | +11.6% | +9.3% to +17.4% | 0 | 3 | +7.6% | 4 |
| latest print Q4 2021 (2022-02-25 to 2022-04-29) | 10 | -4.6% | -14.3% to +8.4% | 0 | 0 | -10.6% | 0 |
| latest print Q1 2022 (2022-05-06 to 2022-07-29) | 13 | +3.4% | -6.1% to +14.1% | 0 | 0 | -6.6% | 9 |
| latest print Q2 2022 (2022-08-05 to 2022-10-28) | 13 | +4.9% | +0.7% to +26.1% | 0 | 0 | -9.0% | 0 |
| latest print Q3 2022 (2022-11-04 to 2022-12-30) | 9 | +19.3% | +10.6% to +25.4% | 0 | 0 | -2.2% | 0 |
3y (52 dates with one): 0 of 52 cleared, 1 beat SPY; range -16.4% to +40.1%

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-29) | 41 | +19.0% | -1.2% to +45.2% | 9 | 0 | +11.0% | 9 |
| class FAIR, legacy tier ACCUMULATE (2023-01-13 to 2023-01-27) | 2 | +7.5% | +1.7% to +7.5% | 0 | 0 | -2.3% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2023-01-20 to 2023-02-24) | 5 | +12.3% | +10.8% to +18.5% | 0 | 0 | +1.1% | 0 |
| class RICH, legacy tier BUY (2023-04-06 to 2023-04-28) | 4 | -2.5% | -8.9% to +3.6% | 0 | 0 | +2.9% | 4 |
| FY22E $7.22 (the Q3 2022 release's $7.07-7.37) (2023-01-06 to 2023-02-24) | 8 | +12.3% | +1.7% to +18.5% | 0 | 0 | +1.1% | 0 |
| FY23E $8.9 (the Q4 2022 release's $8.60-9.20) (2023-03-01 to 2023-04-28) | 9 | +3.2% | -8.9% to +5.3% | 0 | 0 | +5.7% | 4 |
| FY23E $9.06 (the Q1 2023 release's $8.76-9.36) (2023-05-05 to 2023-07-28) | 13 | +10.6% | +3.6% to +14.8% | 0 | 0 | +8.4% | 0 |
| FY23E $9.08 (the Q2 2023 release's $8.78-9.38) (2023-08-04 to 2023-08-18) | 3 | +21.5% | +19.0% to +23.9% | 0 | 0 | +12.7% | 0 |
| FY23E $4.54 (the Q2 2023 release's $4.39-4.69) (2023-08-25 to 2023-10-27) | 10 | +38.3% | +18.4% to +45.2% | 5 | 0 | +16.0% | 5 |
| FY23E $4.59 (the Q3 2023 release's $4.44-4.74) (2023-11-03 to 2023-12-29) | 9 | +31.8% | +24.5% to +39.3% | 4 | 0 | +10.8% | 4 |
| latest print Q3 2022 (2023-01-06 to 2023-02-24) | 8 | +12.3% | +1.7% to +18.5% | 0 | 0 | +1.1% | 0 |
| latest print Q4 2022 (2023-03-01 to 2023-04-28) | 9 | +3.2% | -8.9% to +5.3% | 0 | 0 | +5.7% | 4 |
| latest print Q1 2023 (2023-05-05 to 2023-07-28) | 13 | +10.6% | +3.6% to +14.8% | 0 | 0 | +8.4% | 0 |
| latest print Q2 2023 (2023-08-04 to 2023-10-27) | 13 | +23.9% | +18.4% to +45.2% | 5 | 0 | +13.3% | 5 |
| latest print Q3 2023 (2023-11-03 to 2023-12-29) | 9 | +31.8% | +24.5% to +39.3% | 4 | 0 | +10.8% | 4 |
3y (50 dates with one): 0 of 52 cleared, 0 beat SPY; range +13.0% to +43.6%

### 2024 (50 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-11-01) | 30 | +29.4% | -0.2% to +51.3% | 14 | 8 | +14.4% | 14 |
| class RICH, legacy tier BUY (2024-05-08 to 2024-12-13) | 18 | +25.5% | -10.1% to +30.7% | 0 | 0 | +15.5% | 18 |
| class FAIR, legacy tier BUY (2024-10-18 to 2024-10-18) | 1 | +3.1% | +3.1% to +3.1% | 0 | 0 | +4.6% | 0 |
| class RICH, legacy tier ACCUMULATE (2024-11-22 to 2024-11-22) | 1 | -13.7% | -13.7% to -13.7% | 0 | 0 | -5.7% | 1 |
| FY23E $4.59 (the Q3 2023 release's $4.44-4.74) (2024-01-05 to 2024-02-23) | 8 | +32.8% | +21.2% to +41.6% | 4 | 1 | +14.4% | 4 |
| FY24E $4.75 (the Q4 2023 release's $4.60-4.90) (2024-02-28 to 2024-05-03) | 10 | +41.4% | +36.8% to +51.3% | 10 | 7 | +20.1% | 10 |
| FY24E $4.67 (the Q1 2024 release's $4.52-4.82) (2024-05-08 to 2024-08-02) | 13 | +28.1% | +14.6% to +30.7% | 0 | 0 | +16.0% | 13 |
| FY24E $4.89 (the Q2 2024 release's $4.74-5.04) (2024-08-07 to 2024-11-01) | 13 | +6.6% | -0.2% to +15.2% | 0 | 0 | +9.7% | 0 |
| FY24E $5.01 (the Q3 2024 release's $4.86-5.16) (2024-11-07 to 2024-12-13) | 6 | -8.1% | -13.7% to -3.6% | 0 | 0 | -1.3% | 6 |
| latest print Q3 2023 (2024-01-05 to 2024-02-23) | 8 | +32.8% | +21.2% to +41.6% | 4 | 1 | +14.4% | 4 |
| latest print Q4 2023 (2024-02-28 to 2024-05-03) | 10 | +41.4% | +36.8% to +51.3% | 10 | 7 | +20.1% | 10 |
| latest print Q1 2024 (2024-05-08 to 2024-08-02) | 13 | +28.1% | +14.6% to +30.7% | 0 | 0 | +16.0% | 13 |
| latest print Q2 2024 (2024-08-07 to 2024-11-01) | 13 | +6.6% | -0.2% to +15.2% | 0 | 0 | +9.7% | 0 |
| latest print Q3 2024 (2024-11-07 to 2024-12-13) | 6 | -8.1% | -13.7% to -3.6% | 0 | 0 | -1.3% | 6 |
3y: none yet
