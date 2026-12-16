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
