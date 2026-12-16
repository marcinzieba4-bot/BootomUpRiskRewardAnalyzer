# AEP 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "AEP"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/AEP.json`, `retro/build_aep.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/aep/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`).

## What happened, in one paragraph

The stock fell from $46-48 in January 2008 to $24.81 on 2009-03-06 (7.8x the FY2009 ongoing guide) and ended 2009 at $34.79. Every
date before August 2008 lost money over two years (-1% to -20%), though most of them beat SPY; from the Q2 2008 print on, two-year
returns were positive on nearly every date (to +67%), and the dates of 2009 cleared the 15%/yr hurdle on 33 of 53 and beat SPY on 29.
Calls held on 78 of 105 dates.

## Observations (hypotheses)

1. **The RICH and FAIR calls of January to June 2008 held** (RICH 7 of 8, FAIR 16 of 16: -6% to -20% over two years). On its own window
   from 2001 (median 13.7x) the stock sat at 13-16x the ongoing guide. But 12 of the 24 beat SPY: a regulated utility's fall was smaller
   than the market's, so a RICH or FAIR call that "held" against the 15% hurdle still beat an index buyer.
2. **The early CHEAP calls (June-July 2008 at 12.3-12.6x, ACCUMULATE) were held by the classifier but lost money** (-1% to -10%); they beat
   SPY on all six. Cheap against its own 2001-2007 range was not cheap enough for the October 2008 crash.
3. **CHEAP and BUY from the Q2 2008 print to the end of 2009 mostly held** (CHEAP and BUY or ACCUMULATE: +16% to +67% over two years),
   strongest on the dates of the 2009 trough on the revised $2.75-3.05 guide (FY09E $2.90: 17 of 17 cleared the hurdle). The FY2009 guide
   was cut by the equity issue's dilution and the downturn, and the class still read CHEAP at 8-10x.
4. **The seven RICH dates of 2009-06-12 to 2009-07-24 were wrong in sign** (+33% to +47% over two years, all seven cleared the hurdle). They
   sat at 9.7-10.7x, the 10th-16th percentile of the stock's own range; RICH came from BASE reading Q1 2009's flat revenue (fuel and
   power prices passing through) against a BEAR built on 2003's -11.5%, not from the multiple. Hypothesis, as in the WMB and EIX findings:
   BASE on reported revenue for a utility whose revenue carries fuel and purchased-power pass-through is a pro-cyclical, misleading growth
   input; the release's ongoing EPS guide was the steadier read.
5. **The release's rounded revenue mattered on the five Q4 2008 dates** (BASE +6.1%/yr against the 10-K's -1.2%); they cleared the hurdle
   anyway (+16% to +56%), so the rounding changed no outcome there.
6. Scenario landings at two years: BEAR 53, BASE 32, BULL 20 of 105 (the 2008 dates on BEAR, the 2009 trough dates on BULL).
7. Profile drift: today's profile reads AEP as DURABLE, risk 1 (a regulated transmission and distribution utility); on these dates the
   filings gave DURABLE, risk 2 and no theme. Nothing of it enters a model.

## Tables
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-05-02) | 8 | -15.8% | -18.1% to -5.9% | 0 | 1 | -29.8% | 7 |
| class FAIR, legacy tier WATCHLIST (2008-01-30 to 2008-06-20) | 12 | -16.4% | -19.7% to -9.7% | 0 | 8 | -26.4% | 12 |
| class FAIR, legacy tier ACCUMULATE (2008-02-29 to 2008-03-28) | 4 | -7.7% | -9.8% to -7.4% | 0 | 3 | -24.6% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2008-03-14 to 2008-07-25) | 6 | -5.0% | -9.8% to -1.4% | 0 | 6 | -17.5% | 6 |
| class CHEAP, legacy tier BUY (2008-08-01 to 2008-12-26) | 22 | +23.3% | -2.2% to +41.0% | 2 | 11 | +8.6% | 12 |
| FY07E $2.95 (the Q3 2007 release's $2.90-3.00) (2008-01-04 to 2008-01-25) | 4 | -12.3% | -18.1% to -5.9% | 0 | 1 | -33.2% | 3 |
| FY08E $3.2 (the Q4 2007 release's $3.10-3.30) (2008-01-30 to 2008-04-18) | 12 | -9.8% | -17.1% to -7.1% | 0 | 8 | -27.5% | 12 |
| FY08E $3.2 (the Q1 2008 release's $3.10-3.30) (2008-04-25 to 2008-07-25) | 14 | -15.8% | -19.7% to -1.4% | 0 | 9 | -23.1% | 14 |
| FY08E $3.2 (the Q2 2008 release's $3.10-3.30) (2008-08-01 to 2008-10-24) | 13 | +2.6% | -2.2% to +41.0% | 1 | 11 | -11.7% | 11 |
| FY08E $3.2 (the Q3 2008 release's $3.15-3.25) (2008-10-31 to 2008-12-26) | 9 | +28.8% | +22.4% to +34.8% | 1 | 0 | +11.7% | 1 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | -12.3% | -18.1% to -5.9% | 0 | 1 | -33.2% | 3 |
| latest print Q4 2007 (2008-01-30 to 2008-04-18) | 12 | -9.8% | -17.1% to -7.1% | 0 | 8 | -27.5% | 12 |
| latest print Q1 2008 (2008-04-25 to 2008-07-25) | 14 | -15.8% | -19.7% to -1.4% | 0 | 9 | -23.1% | 14 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | +2.6% | -2.2% to +41.0% | 1 | 11 | -11.7% | 11 |
| latest print Q3 2008 (2008-10-31 to 2008-12-26) | 9 | +28.8% | +22.4% to +34.8% | 1 | 0 | +11.7% | 1 |
3y (52 dates with one): 1 of 52 cleared, 20 beat SPY; range -14.7% to +56.1%
1y range -38.8 24.8 excess 2y -26.8 14.0
drawdown -50.0 -28.6

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-11-27) | 37 | +36.2% | +15.7% to +67.0% | 25 | 18 | +19.0% | 29 |
| class RICH, legacy tier BUY (2009-06-12 to 2009-07-24) | 7 | +44.8% | +33.0% to +47.2% | 7 | 2 | +26.7% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2009-08-21 to 2009-10-16) | 4 | +28.9% | +27.9% to +34.1% | 1 | 4 | +15.5% | 4 |
| class FAIR, legacy tier ACCUMULATE (2009-12-04 to 2009-12-04) | 1 | +26.7% | +26.7% to +26.7% | 0 | 1 | +9.3% | 1 |
| class RICH, legacy tier WATCHLIST (2009-12-11 to 2009-12-11) | 1 | +21.7% | +21.7% to +21.7% | 0 | 1 | +4.1% | 0 |
| class FAIR, legacy tier WATCHLIST (2009-12-18 to 2009-12-31) | 3 | +28.5% | +23.2% to +29.0% | 0 | 3 | +5.9% | 3 |
| FY08E $3.2 (the Q3 2008 release's $3.15-3.25) (2009-01-02 to 2009-01-23) | 4 | +20.7% | +15.7% to +24.6% | 0 | 0 | +7.3% | 0 |
| FY09E $3.2 (the Q4 2008 release's $3.00-3.40) (2009-01-30 to 2009-03-27) | 9 | +35.0% | +16.1% to +56.1% | 6 | 0 | +25.0% | 6 |
| FY09E $2.9 (the 8-K of 2009-03-30 (Item 8.01, exhibit 99.1)'s $2.75-3.05) (2009-04-03 to 2009-04-17) | 3 | +46.6% | +42.2% to +48.0% | 3 | 0 | +33.2% | 3 |
| FY09E $2.9 (the Q1 2009 release's $2.75-3.05) (2009-04-24 to 2009-07-24) | 14 | +48.0% | +33.0% to +67.0% | 14 | 7 | +30.9% | 7 |
| FY09E $2.9 (the Q2 2009 release's $2.75-3.05) (2009-07-31 to 2009-10-23) | 13 | +31.3% | +25.9% to +38.4% | 6 | 12 | +17.3% | 12 |
| FY09E $2.975 (the Q3 2009 release's $2.90-3.05) (2009-10-30 to 2009-12-31) | 10 | +29.2% | +21.7% to +42.0% | 4 | 10 | +16.4% | 9 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +20.7% | +15.7% to +24.6% | 0 | 0 | +7.3% | 0 |
| latest print Q4 2008 (2009-01-30 to 2009-04-17) | 12 | +42.2% | +16.1% to +56.1% | 9 | 0 | +28.7% | 9 |
| latest print Q1 2009 (2009-04-24 to 2009-07-24) | 14 | +48.0% | +33.0% to +67.0% | 14 | 7 | +30.9% | 7 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +31.3% | +25.9% to +38.4% | 6 | 12 | +17.3% | 12 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +29.2% | +21.7% to +42.0% | 4 | 10 | +16.4% | 9 |
3y (53 dates with one): 35 of 53 cleared, 35 beat SPY; range +33.7% to +75.5%
1y range 5.0 44.7 excess 2y -47.1 22.1
drawdown -28.6 -15.2

## 2010-2013 (209 dates): HINDSIGHT, hypotheses only

**Everything below is hindsight.** It was written after the 209 models of 2010-01-08 to 2013-12-31 were built, validated, firewalled,
committed and pushed (retro/README.md, "AEP 2010-2013"), and after the 2008-2009 findings above were first opened. These are hypotheses
for the live model, to be tested on other tickers and periods; none may feed `retro/facts/AEP.json`, `retro/build_aep.py`, the engine
or any rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables: `python3 retro/generators/aep/findings_tables.py
2010,2011,2012,2013` (2-year total returns from `outcome.json`; "call held" is `call_check_2y`).

### What happened, in one paragraph

The stock rose from $35.61 on 2010-01-08 to $46.74 on 2013-12-31 with little interruption, while ongoing (operating) EPS stayed near
$3 a share (2009 $2.97, 2010 $3.03, 2011 $3.12, 2012 $3.09). Every one of the 209 dates gained over two years (+19.6% to +56.3%, dividends
in); 97 cleared the 15%/yr hurdle (32.2% over two years) and 100 beat SPY. The models read the stock RICH on 153 dates (all 105 of
2012-2013), FAIR on 33 and CHEAP on 23; calls held on 98 of 209 (2010 43 of 52, 2011 20, 2012 14, 2013 21). Scenario landings at two
years: XBULL 94, BULL 70, BASE 45, BEAR 0.

### Observations (hypotheses)

1. **The bear case never came, and the upside was larger than the bull case on 94 dates.** The window's median stayed near 12.3-13.2x
   while the price drifted from 11x to 14.6x the current-year guide; the likely cause, a re-rating of regulated utilities in a
   falling-rate market, is something no input of the method sees (the P/E scenarios are the stock's own ten-year percentiles). Hypothesis: for rate-regulated
   utilities in this era, the ten-year median under-states the multiple the market would pay, and the XBULL band (the 90th percentile)
   was the realistic one.
2. **CHEAP held on all 23 dates but cleared the hurdle on only 6** (+23% to +36%, beating SPY on 22): the 2010 CHEAP calls (May-July and
   from the Q3 2010 print) were right in sign and modest in size, as in 2008.
3. **RICH was wrong in sign on most dates where it rested on BASE rather than the multiple.** The 2012 RICH dates (52, held 14) sat at
   12.3-13.5x around a 12.3x median, on FY11's $3.12 under the withdrawn guidance and BASE at the latest quarter's reported revenue
   growth (-2.8% on Q1 2012, -1.6% and -4.1% on the Q2 and Q3 statements; the releases cite customer switching in Ohio and mild
   weather); 38 of them cleared the hurdle. The early-2011 RICH and WATCHLIST dates (8, at 11.4-11.8x, below the median) cleared
   it on all 8 (+34.5% to +50.9%). This repeats the 2008-2009 observation 4: reported revenue, which carries fuel and purchased-power
   pass-through and Ohio's shopping customers, is a misleading growth input for a utility whose earnings follow its rate base; the
   ongoing EPS guide was the steadier read.
4. **The FY2012 readings did not matter for the class** (sensitivities 0): the $3.25 midpoint estimate, the $3.05-3.25 range and FY11's
   $3.12 under the withdrawal all gave RICH. The 37 withdrawal dates returned +25% to +56% (median +41.9%), 28 clearing the hurdle.
5. **2013's RICH calls were mixed** (held 21 of 53, beat SPY on 29): at 14-14.6x the guide by late 2013 the two-year returns narrowed to
   +24% to +35% from the Q3 2013 print, short of the hurdle on 9 of 11, while the Q2 2013 dates (+26% to +44%) cleared it on 11 of 13.
6. **Rule T's signals moved the class more than any EPS call but GAAP** (56 classes at BEAR, 38 at XBULL, GAAP throughout 91), on
   thresholds frozen on 1997-2006 values: a single quarter's comparison (Utility Operations +61.7% in Q4 2012 against a weak Q4 2011,
   both without the Transmission segment) can swing a signal across the whole band.
7. Profile drift: today's profile reads AEP as DURABLE, risk 1 (a regulated transmission and distribution utility); on these dates the
   filings gave DURABLE, risk 2 and no theme. Nothing of it enters a model.

### Tables

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2010-01-08 to 2010-04-23) | 11 | +23.5% | +20.9% to +25.8% | 0 | 6 | +10.8% | 5 |
| class RICH, legacy tier ACCUMULATE (2010-02-05 to 2010-04-16) | 4 | +27.6% | +22.7% to +28.2% | 0 | 2 | +12.8% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2010-02-12 to 2010-12-31) | 13 | +27.8% | +23.2% to +36.1% | 2 | 12 | +13.8% | 13 |
| class FAIR, legacy tier WATCHLIST (2010-04-30 to 2010-10-15) | 15 | +30.3% | +23.8% to +34.5% | 4 | 5 | +10.7% | 15 |
| class CHEAP, legacy tier BUY (2010-05-07 to 2010-12-10) | 7 | +31.9% | +26.4% to +35.3% | 3 | 7 | +20.4% | 7 |
| class RICH, legacy tier AVOID (2010-09-10 to 2010-09-24) | 2 | +32.0% | +28.6% to +32.0% | 0 | 1 | +9.2% | 1 |
| FY09E $2.975 (the Q3 2009 release's $2.90-3.05) (2010-01-08 to 2010-01-22) | 3 | +24.8% | +24.5% to +25.8% | 0 | 3 | +4.9% | 0 |
| FY10E $3.0 (the Q4 2009 release's $2.80-3.20) (2010-01-29 to 2010-04-23) | 13 | +23.0% | +20.9% to +30.3% | 0 | 6 | +11.7% | 8 |
| FY10E $3.0 (the Q1 2010 release's $2.80-3.20) (2010-04-30 to 2010-07-23) | 13 | +30.7% | +23.8% to +36.1% | 3 | 9 | +17.0% | 13 |
| FY10E $3.0 (the Q2 2010 release's $2.80-3.20) (2010-07-30 to 2010-10-15) | 12 | +31.8% | +26.8% to +34.5% | 4 | 4 | +10.4% | 11 |
| FY10E $3.0 (the Q3 2010 release's $2.95-3.05) (2010-10-20 to 2010-12-31) | 11 | +27.7% | +23.2% to +32.3% | 2 | 11 | +13.5% | 11 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +24.8% | +24.5% to +25.8% | 0 | 3 | +4.9% | 0 |
| latest print Q4 2009 (2010-01-29 to 2010-04-23) | 13 | +23.0% | +20.9% to +30.3% | 0 | 6 | +11.7% | 8 |
| latest print Q1 2010 (2010-04-30 to 2010-07-23) | 13 | +30.7% | +23.8% to +36.1% | 3 | 9 | +17.0% | 13 |
| latest print Q2 2010 (2010-07-30 to 2010-10-15) | 12 | +31.8% | +26.8% to +34.5% | 4 | 4 | +10.4% | 11 |
| latest print Q3 2010 (2010-10-20 to 2010-12-31) | 11 | +27.7% | +23.2% to +32.3% | 2 | 11 | +13.5% | 11 |
3y (52 dates with one): 18 of 52 cleared, 20 beat SPY; range +32.3% to +75.9%
1y range 3.0 28.3 excess 2y -7.0 13.4
drawdown -15.2 -12.7

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2011-01-07 to 2011-01-21) | 2 | +30.8% | +29.6% to +30.8% | 0 | 2 | +13.9% | 2 |
| class CHEAP, legacy tier BUY (2011-01-14 to 2011-01-14) | 1 | +32.5% | +32.5% to +32.5% | 1 | 1 | +15.8% | 1 |
| class RICH, legacy tier WATCHLIST (2011-01-28 to 2011-04-29) | 8 | +42.8% | +34.5% to +50.9% | 8 | 8 | +17.1% | 0 |
| class FAIR, legacy tier WATCHLIST (2011-02-25 to 2011-11-25) | 16 | +36.9% | +22.7% to +51.3% | 9 | 6 | +21.0% | 3 |
| class FAIR, legacy tier ACCUMULATE (2011-03-18 to 2011-03-25) | 2 | +52.1% | +48.1% to +52.1% | 2 | 2 | +24.6% | 0 |
| class RICH, legacy tier AVOID (2011-05-13 to 2011-12-30) | 23 | +28.6% | +20.9% to +39.5% | 8 | 8 | +16.7% | 14 |
| FY10E $3.0 (the Q3 2010 release's $2.95-3.05) (2011-01-07 to 2011-01-21) | 3 | +30.8% | +29.6% to +32.5% | 1 | 3 | +13.9% | 3 |
| FY11E $3.1 (the Q4 2010 release's $3.00-3.20) (2011-01-28 to 2011-04-15) | 12 | +44.9% | +34.5% to +52.1% | 12 | 12 | +18.2% | 0 |
| FY11E $3.1 (the Q1 2011 release's $3.00-3.20) (2011-04-21 to 2011-07-22) | 14 | +34.9% | +26.0% to +51.3% | 10 | 11 | +19.0% | 3 |
| FY11E $3.1 (the Q2 2011 release's $3.00-3.20) (2011-07-29 to 2011-10-21) | 13 | +24.4% | +22.7% to +38.4% | 3 | 1 | +20.8% | 6 |
| FY11E $3.12 (the Q3 2011 release's $3.07-3.17) (2011-10-27 to 2011-12-30) | 10 | +28.6% | +20.9% to +38.1% | 2 | 0 | +15.5% | 8 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +30.8% | +29.6% to +32.5% | 1 | 3 | +13.9% | 3 |
| latest print Q4 2010 (2011-01-28 to 2011-04-15) | 12 | +44.9% | +34.5% to +52.1% | 12 | 12 | +18.2% | 0 |
| latest print Q1 2011 (2011-04-21 to 2011-07-22) | 14 | +34.9% | +26.0% to +51.3% | 10 | 11 | +19.0% | 3 |
| latest print Q2 2011 (2011-07-29 to 2011-10-21) | 13 | +24.4% | +22.7% to +38.4% | 3 | 1 | +20.8% | 6 |
| latest print Q3 2011 (2011-10-27 to 2011-12-30) | 10 | +28.6% | +20.9% to +38.1% | 2 | 0 | +15.5% | 8 |
3y (52 dates with one): 45 of 52 cleared, 24 beat SPY; range +44.6% to +67.8%
1y range 2.8 27.0 excess 2y -30.0 30.7
drawdown -18.5 -12.0

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-01-06 to 2012-12-28) | 52 | +39.6% | +22.1% to +56.3% | 38 | 11 | +19.3% | 14 |
| FY11E $3.12 (the Q3 2011 release's $3.07-3.17) (2012-01-06 to 2012-01-20) | 3 | +22.4% | +22.1% to +23.4% | 0 | 0 | +12.7% | 3 |
| FY12E $3.25 (the Q2 2011 release's $3.25) (2012-01-27 to 2012-02-17) | 4 | +32.6% | +27.7% to +35.8% | 2 | 0 | +17.1% | 2 |
| FY12E $3.15 (the 8-K of 2012-02-21 (Item 7.01)'s $3.05-3.25) (2012-02-24 to 2012-04-13) | 8 | +42.4% | +37.1% to +46.8% | 8 | 6 | +22.8% | 0 |
| FY12E $3.12 (last full year, FY11) (2012-04-20 to 2012-12-28) | 37 | +41.9% | +25.0% to +56.3% | 28 | 5 | +19.0% | 9 |
| latest print Q3 2011 (2012-01-06 to 2012-01-20) | 3 | +22.4% | +22.1% to +23.4% | 0 | 0 | +12.7% | 3 |
| latest print Q4 2011 (2012-01-27 to 2012-04-13) | 12 | +39.3% | +27.7% to +46.8% | 10 | 6 | +21.5% | 2 |
| latest print Q1 2012 (2012-04-20 to 2012-07-13) | 13 | +46.2% | +39.6% to +49.9% | 13 | 4 | +21.6% | 0 |
| latest print Q2 2012 (2012-07-20 to 2012-10-19) | 14 | +31.0% | +25.0% to +39.0% | 5 | 0 | +13.9% | 9 |
| latest print Q3 2012 (2012-10-25 to 2012-12-28) | 10 | +46.3% | +37.5% to +56.3% | 10 | 1 | +22.0% | 0 |
3y (52 dates with one): 24 of 52 cleared, 18 beat SPY; range +34.8% to +75.5%
1y range 2.0 39.0 excess 2y -25.5 10.5
drawdown -18.5 -18.5

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 53 | +30.2% | +19.6% to +55.3% | 22 | 29 | +21.3% | 21 |
| FY12E $3.12 (last full year, FY11) (2013-01-04 to 2013-02-08) | 6 | +51.8% | +41.8% to +55.3% | 6 | 6 | +22.2% | 0 |
| FY13E $3.15 (the Q4 2012 release's $3.05-3.25) (2013-02-15 to 2013-04-19) | 10 | +24.3% | +19.7% to +37.1% | 2 | 0 | +15.6% | 8 |
| FY13E $3.15 (the Q1 2013 release's $3.05-3.25) (2013-04-26 to 2013-07-19) | 13 | +26.9% | +19.6% to +33.7% | 1 | 0 | +20.7% | 12 |
| FY13E $3.15 (the Q2 2013 release's $3.05-3.25) (2013-07-26 to 2013-10-18) | 13 | +37.5% | +26.3% to +43.9% | 11 | 12 | +30.6% | 1 |
| FY13E $3.2 (the Q3 2013 release's $3.15-3.25) (2013-10-24 to 2013-12-31) | 11 | +28.3% | +23.8% to +35.0% | 2 | 11 | +21.3% | 0 |
| latest print Q3 2012 (2013-01-04 to 2013-02-08) | 6 | +51.8% | +41.8% to +55.3% | 6 | 6 | +22.2% | 0 |
| latest print Q4 2012 (2013-02-15 to 2013-04-19) | 10 | +24.3% | +19.7% to +37.1% | 2 | 0 | +15.6% | 8 |
| latest print Q1 2013 (2013-04-26 to 2013-07-19) | 13 | +26.9% | +19.6% to +33.7% | 1 | 0 | +20.7% | 12 |
| latest print Q2 2013 (2013-07-26 to 2013-10-18) | 13 | +37.5% | +26.3% to +43.9% | 11 | 12 | +30.6% | 1 |
| latest print Q3 2013 (2013-10-24 to 2013-12-31) | 11 | +28.3% | +23.8% to +35.0% | 2 | 11 | +21.3% | 0 |
3y (53 dates with one): 22 of 53 cleared, 52 beat SPY; range +36.8% to +74.1%
1y range 5.8 37.7 excess 2y -18.8 19.6
drawdown -18.6 -15.6

## 2014-2017 (208 dates): HINDSIGHT, hypotheses only

**Everything below is hindsight.** It was written after the 208 models of 2014-01-10 to 2017-12-29 were built, validated, firewalled,
committed and pushed (retro/README.md, "AEP 2014-2017"), and after the 2008-2013 findings above were first opened. These are hypotheses
for the live model, to be tested on other tickers and periods; none may feed `retro/facts/AEP.json`, `retro/build_aep.py`, the engine
or any rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables: `python3 retro/generators/aep/findings_tables.py
2014,2015,2016,2017` (2-year total returns from `outcome.json`; "call held" is `call_check_2y`).

### What happened, in one paragraph

The stock rose from $47.20 on 2014-01-10 to $73.57 on 2017-12-29. Every one of the 208 dates gained over two years (+3.1% to +49.8%,
median +30.8%, dividends in); 88 cleared the 15%/yr hurdle and 150 beat SPY. The models read the stock RICH on 207 dates and FAIR on 1;
calls held on 55 of 208 (2014 4 of 51, 2015 6 of 53, 2016 44 of 52, 2017 1 of 52). Scenario landings at two years: XBULL 194, BULL 14,
BASE and BEAR 0.

### Observations (hypotheses)

1. **The RICH call failed for the third range running, for the same reason.** The current-FY P/E ran 14.4-21.5x against a window median
   of 13.0-13.9x, so every date sat at the 75th-100th percentile of its own decade; the price then rose further. The ten-year window still
   holds 2008-2013's 10-13x multiples, and a re-rating of regulated utilities (falling rates, the move to transmission and regulated rate
   base, the exit from merchant generation and barges) is invisible to an own-history percentile. Hypothesis: for a utility in a
   re-rating, the own-decade median is a lagging anchor, and RICH at the 80th-95th percentile is not a sell signal.
2. **The one window where RICH held was 2016** (44 of 52): the dates priced at 16-21x FY15's $3.59 returned +3% to +25% to the Q2 2016
   print and beat SPY on none; the late-2016 dates after the merchant generation impairment and sale (from the Q3 2016 print) returned
   +24% to +41%. The 2016 holds coincide with the utility sell-off of late 2016 (rates rising after the election), a macro move.
3. **The GAAP reading made almost no difference** (12 classes, all RICH to FAIR in April-July 2014, with operating EPS and the guides as
   fields; those 12 dates returned +25% to +39%, so FAIR would have been closer but still short). The guide rule matters less here than
   in 2010-2013 because AEP's operating guides sat close to the last full year's EPS (within 5-10%), and the multiple, not the anchor,
   decided the class.
4. **FY2016's exclusion and the FY2015 extension at the barge-inflated $4.17 moved nothing** (0 classes): the 4 extension dates at
   14.5-15.1x were still above the median.
5. **BASE never mattered.** With RICH resting on the multiple, the revenue-growth input (the release's rounded revenue, fuel and the sold
   plants in it) did not move a class (0 at the release's rounding, 1 with the Utility signal n/r, 0 at XBULL).
6. **The 3-year returns were weaker against SPY** (2015: 18 of 53 beat SPY over three years, 2017: 19 of 52), as the 2018 utility
   sell-off and the late-2019/2020 path entered; the 2-year RICH miss is not a 3-year miss on every date.
7. Profile drift: today's profile reads AEP as DURABLE, risk 1; on these dates the filings gave DURABLE, risk 2, with ENERGY_TRANSITION on
   the watch list from 2015-12-18 (company-acknowledged, text only). The theme never priced against the stock in this range (it re-rated
   upward through 2017). Nothing of it enters a model.

### Tables


#### 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 50 | +31.6% | +9.0% to +41.5% | 24 | 46 | +13.0% | 4 |
| class FAIR, legacy tier WATCHLIST (2014-05-23 to 2014-05-23) | 1 | +30.8% | +30.8% to +30.8% | 0 | 1 | +13.9% | 0 |
| FY13E $3.2 (the Q3 2013 release's $3.15-3.25) (2014-01-10 to 2014-01-24) | 3 | +34.1% | +32.3% to +34.4% | 3 | 3 | +20.7% | 0 |
| FY14E $3.3 (the Q4 2013 release's $3.20-3.40) (2014-01-28 to 2014-04-17) | 12 | +36.8% | +29.4% to +41.2% | 9 | 12 | +13.5% | 0 |
| FY14E $3.23 (last full year, FY13) (2014-04-25 to 2014-12-26) | 36 | +29.9% | +9.0% to +41.5% | 12 | 32 | +11.5% | 4 |
| latest print Q3 2013 (2014-01-10 to 2014-01-24) | 3 | +34.1% | +32.3% to +34.4% | 3 | 3 | +20.7% | 0 |
| latest print Q4 2013 (2014-01-28 to 2014-04-17) | 12 | +36.8% | +29.4% to +41.2% | 9 | 12 | +13.5% | 0 |
| latest print Q1 2014 (2014-04-25 to 2014-07-18) | 13 | +31.3% | +25.6% to +38.5% | 6 | 13 | +10.8% | 0 |
| latest print Q2 2014 (2014-07-25 to 2014-10-17) | 13 | +31.6% | +23.3% to +41.5% | 6 | 13 | +17.3% | 0 |
| latest print Q3 2014 (2014-10-24 to 2014-12-26) | 10 | +13.1% | +9.0% to +19.3% | 0 | 6 | +10.3% | 4 |
3y (51 dates with one): 3 of 51 cleared, 49 beat SPY; range +28.7% to +54.5%
1y range -3.8 42.3 excess 2y -3.8 29.4
drawdown -18.6 -18.6

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +32.9% | +4.0% to +49.8% | 31 | 44 | +17.3% | 6 |
| FY14E $3.23 (last full year, FY13) (2015-01-02 to 2015-01-23) | 4 | +8.3% | +4.0% to +10.2% | 0 | 0 | +4.1% | 4 |
| FY15E $3.34 (last full year, FY14) (2015-01-29 to 2015-12-31) | 49 | +34.0% | +5.8% to +49.8% | 31 | 44 | +18.0% | 2 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | +8.3% | +4.0% to +10.2% | 0 | 0 | +4.1% | 4 |
| latest print Q4 2014 (2015-01-29 to 2015-04-17) | 12 | +26.8% | +5.8% to +29.6% | 0 | 10 | +14.8% | 2 |
| latest print Q1 2015 (2015-04-24 to 2015-07-17) | 13 | +32.9% | +25.2% to +44.4% | 8 | 13 | +18.0% | 0 |
| latest print Q2 2015 (2015-07-24 to 2015-10-16) | 13 | +34.9% | +30.0% to +48.7% | 12 | 12 | +18.6% | 0 |
| latest print Q3 2015 (2015-10-23 to 2015-12-31) | 11 | +43.4% | +34.1% to +49.8% | 11 | 9 | +22.9% | 0 |
3y (53 dates with one): 2 of 53 cleared, 18 beat SPY; range +16.9% to +59.4%
1y range -6.0 33.4 excess 2y -11.9 24.2
drawdown -18.6 -18.4

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +16.5% | +3.1% to +40.8% | 6 | 8 | +10.1% | 44 |
| FY15E $3.34 (last full year, FY14) (2016-01-08 to 2016-01-22) | 3 | +24.4% | +22.9% to +30.6% | 0 | 0 | +20.3% | 3 |
| FY16E $4.17 (last full year, FY15) (2016-01-29 to 2016-02-19) | 4 | +16.3% | +13.2% to +19.0% | 0 | 0 | +15.7% | 4 |
| FY16E $3.59 (last full year, FY15) (2016-02-26 to 2016-12-30) | 45 | +14.4% | +3.1% to +40.8% | 6 | 8 | +9.2% | 37 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +24.4% | +22.9% to +30.6% | 0 | 0 | +20.3% | 3 |
| latest print Q4 2015 (2016-01-29 to 2016-04-22) | 13 | +12.0% | +9.1% to +19.0% | 0 | 0 | +12.4% | 13 |
| latest print Q1 2016 (2016-04-29 to 2016-07-22) | 13 | +8.0% | +3.1% to +18.5% | 0 | 0 | +5.4% | 13 |
| latest print Q2 2016 (2016-07-29 to 2016-10-28) | 14 | +18.1% | +9.6% to +25.0% | 0 | 0 | +8.6% | 14 |
| latest print Q3 2016 (2016-11-02 to 2016-12-30) | 9 | +35.2% | +23.8% to +40.8% | 6 | 8 | +14.9% | 1 |
3y (52 dates with one): 16 of 52 cleared, 25 beat SPY; range +34.5% to +67.3%
1y range 1.1 35.7 excess 2y -34.9 17.8
drawdown -18.9 -18.4

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +32.2% | +24.1% to +41.5% | 27 | 51 | +11.5% | 1 |
| FY16E $3.59 (last full year, FY15) (2017-01-06 to 2017-01-20) | 3 | +25.5% | +24.1% to +28.8% | 0 | 3 | +11.2% | 0 |
| FY17E $3.59 (last full year, FY15) (2017-01-27 to 2017-12-29) | 49 | +32.2% | +24.1% to +41.5% | 27 | 48 | +11.5% | 1 |
| latest print Q3 2016 (2017-01-06 to 2017-01-20) | 3 | +25.5% | +24.1% to +28.8% | 0 | 3 | +11.2% | 0 |
| latest print Q4 2016 (2017-01-27 to 2017-04-21) | 13 | +31.6% | +29.1% to +33.6% | 5 | 13 | +9.1% | 0 |
| latest print Q1 2017 (2017-04-28 to 2017-07-21) | 13 | +32.3% | +25.5% to +39.8% | 8 | 13 | +9.6% | 0 |
| latest print Q2 2017 (2017-07-28 to 2017-10-20) | 13 | +33.3% | +28.8% to +41.5% | 10 | 13 | +12.8% | 0 |
| latest print Q3 2017 (2017-10-27 to 2017-12-29) | 10 | +27.1% | +24.1% to +36.0% | 4 | 9 | +14.1% | 1 |
3y (52 dates with one): 10 of 52 cleared, 19 beat SPY; range +16.6% to +74.7%
1y range -7.4 15.9 excess 2y -0.9 19.7
drawdown -18.9 -14.5

## 2018-2021 (209 dates): HINDSIGHT, hypotheses only

**Everything below is hindsight.** It was written after the 209 models of 2018-01-05 to 2021-12-31 were built, validated, firewalled,
committed and pushed (retro/README.md, "AEP 2018-2021"), and after the 2008-2017 findings above were first opened. These are hypotheses
for the live model, to be tested on other tickers and periods; none may feed `retro/facts/AEP.json`, `retro/build_aep.py`, the engine
or any rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables: `python3 retro/generators/aep/findings_tables.py
2018,2019,2020,2021` (2-year total returns from `outcome.json`; "call held" is `call_check_2y`).

### What happened, in one paragraph

The stock went from $70.80 on 2018-01-05 to $88.97 on 2021-12-31, through a high above $100 in February 2020 and the March 2020 crash.
Two-year total returns ranged from -11.2% to +64.8% (median +13.1%, dividends in); 27 of 209 dates cleared the 15%/yr hurdle, 90 beat SPY,
36 lost money. The models read the stock RICH on 197 dates, FAIR on 11 and CHEAP on 1 (all the non-RICH in 2021); calls held on 124 of
209 (2018 13 of 52, 2019 52 of 52, 2020 33 of 53, 2021 26 of 52). Scenario landings at two years: XBULL 156, BULL 16, BASE 30, BEAR 7.

### Observations (hypotheses)

1. **RICH finally held, but late and by timing.** After failing in 2010-2017, RICH held on all 52 dates of 2019 (two-year returns -7.5% to
   +18.6%, none beating SPY) and on most of 2020's from the February 2020 peak. The 2018 dates still failed (+9.7% to +64.8%, the
   re-rating continued into early 2020). The multiple was at the 78th-100th percentile of its own decade throughout, so the model was
   "right" only when the window happened to end in the 2020-2021 de-rating of utilities against a rising SPY. Hypothesis, as in 2014-2017:
   for a utility the own-decade percentile is a lagging anchor; what it caught here was relative underperformance against a strong equity
   market, not absolute loss (only 36 of 209 dates lost money).
2. **The 2021 FAIR and CHEAP dates were the worst of the year** (+0.7% to +10.8%, median +2.7%, against +6.1% for the RICH dates on the
   same FY20 anchor): the only non-RICH calls of four years came as the window median rose to 16.4-17.5x and the multiple fell to the
   53rd-88th percentile, yet those dates' next two years returned less than the RICH dates'. The class flip was a lagging
   median catching up, not cheapness.
3. **The operating-guide rule mattered little.** Every guide as a field moves 23 classes, all in 2021 and toward FAIR/CHEAP, i.e. toward the
   calls that did worst; the mark-to-market line as a one-off moves 4. AEP's operating guide midpoints ran -1% to +12% from the last full year's GAAP EPS,
   and the multiple, not the anchor, decided the class, as in 2014-2017.
4. **BASE stayed irrelevant to the class in 2018-2020** (revenue growth from the statements, -11% to +12%), and mattered at the margin
   in 2021 (the rounded release revenue moves 15 classes, all in 2021).
5. **COVID-19 left no mark on the inputs** (no withdrawal, the 2020 range reaffirmed every quarter, FY20 GAAP EPS up 14%); the March 2020
   drawdown (-32.9% within two years of the 2018 dates) is a market move the RICH call did not anticipate by design.
6. Profile drift: today's profile reads AEP as DURABLE, risk 1; on these dates the filings gave DURABLE, risk 2, with ENERGY_TRANSITION on
   the watch list (company-acknowledged, text only). EV and CRYPTO were read as out of scope. Nothing of it enters a model.

### Tables


#### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +28.3% | +9.7% to +64.8% | 16 | 39 | +27.4% | 13 |
| FY17E $3.59 (last full year, FY15) (2018-01-05 to 2018-01-19) | 3 | +47.6% | +39.3% to +53.2% | 3 | 3 | +30.4% | 0 |
| FY18E $3.89 (last full year, FY17) (2018-01-26 to 2018-12-28) | 49 | +28.1% | +9.7% to +64.8% | 13 | 36 | +27.1% | 13 |
| latest print Q3 2017 (2018-01-05 to 2018-01-19) | 3 | +47.6% | +39.3% to +53.2% | 3 | 3 | +30.4% | 0 |
| latest print Q4 2017 (2018-01-26 to 2018-04-20) | 13 | +52.7% | +13.5% to +64.8% | 7 | 13 | +34.3% | 0 |
| latest print Q1 2018 (2018-04-27 to 2018-07-20) | 13 | +27.7% | +22.3% to +45.5% | 3 | 13 | +33.7% | 0 |
| latest print Q2 2018 (2018-07-26 to 2018-10-19) | 13 | +21.5% | +16.3% to +35.3% | 1 | 8 | +23.4% | 5 |
| latest print Q3 2018 (2018-10-26 to 2018-12-28) | 10 | +17.3% | +9.7% to +36.2% | 2 | 2 | +15.0% | 8 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +15.3% to +44.9%
1y range 7.3 43.8 excess 2y -42.8 50.6
drawdown -32.9 -10.8

#### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +4.6% | -7.5% to +18.6% | 0 | 0 | -5.5% | 52 |
| FY18E $3.89 (last full year, FY17) (2019-01-04 to 2019-01-18) | 3 | +13.3% | +13.1% to +18.6% | 0 | 0 | +15.5% | 3 |
| FY19E $3.9 (last full year, FY18) (2019-01-25 to 2019-12-27) | 49 | +2.9% | -7.5% to +14.8% | 0 | 0 | -5.7% | 49 |
| latest print Q3 2018 (2019-01-04 to 2019-01-18) | 3 | +13.3% | +13.1% to +18.6% | 0 | 0 | +15.5% | 3 |
| latest print Q4 2018 (2019-01-25 to 2019-04-18) | 13 | +7.3% | +0.8% to +14.8% | 0 | 0 | +1.1% | 13 |
| latest print Q1 2019 (2019-04-26 to 2019-07-19) | 13 | +2.9% | -2.9% to +10.4% | 0 | 0 | -5.1% | 13 |
| latest print Q2 2019 (2019-07-26 to 2019-10-18) | 13 | +4.6% | -7.5% to +7.0% | 0 | 0 | -7.1% | 13 |
| latest print Q3 2019 (2019-10-25 to 2019-12-27) | 10 | -1.5% | -4.2% to -0.1% | 0 | 0 | -8.3% | 10 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +1.4% to +32.9%
1y range -12.9 36.5 excess 2y -61.2 -32.0
drawdown -32.9 -32.9

#### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 53 | +21.0% | -11.2% to +48.2% | 11 | 15 | +5.9% | 33 |
| FY19E $3.9 (last full year, FY18) (2020-01-03 to 2020-02-14) | 7 | -6.3% | -11.2% to +2.1% | 0 | 0 | -15.6% | 7 |
| FY20E $3.89 (last full year, FY19) (2020-02-21 to 2020-12-31) | 46 | +24.2% | -9.9% to +48.2% | 11 | 15 | +9.7% | 26 |
| latest print Q3 2019 (2020-01-03 to 2020-02-14) | 7 | -6.3% | -11.2% to +2.1% | 0 | 0 | -15.6% | 7 |
| latest print Q4 2019 (2020-02-21 to 2020-05-01) | 11 | +25.0% | -9.9% to +48.2% | 2 | 0 | +1.7% | 9 |
| latest print Q1 2020 (2020-05-07 to 2020-07-31) | 13 | +26.2% | +14.0% to +34.8% | 3 | 1 | +9.7% | 9 |
| latest print Q2 2020 (2020-08-07 to 2020-10-16) | 11 | +32.4% | -2.1% to +40.4% | 6 | 7 | +15.6% | 4 |
| latest print Q3 2020 (2020-10-23 to 2020-12-31) | 11 | +19.7% | -0.2% to +25.1% | 0 | 7 | +13.2% | 4 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -9.9% to +41.2%
1y range -21.5 22.0 excess 2y -59.9 18.8
drawdown -32.9 -20.0

#### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-10-22) | 24 | +13.7% | -7.1% to +29.7% | 0 | 16 | +11.2% | 8 |
| class RICH, legacy tier WATCHLIST (2021-02-26 to 2021-12-31) | 16 | +6.1% | -5.9% to +29.2% | 0 | 10 | +8.2% | 6 |
| class FAIR, legacy tier WATCHLIST (2021-06-11 to 2021-12-23) | 5 | +2.6% | -3.9% to +6.2% | 0 | 3 | +2.8% | 5 |
| class FAIR, legacy tier ACCUMULATE (2021-06-18 to 2021-12-10) | 6 | +3.0% | +0.7% to +10.8% | 0 | 6 | +4.2% | 6 |
| class CHEAP, legacy tier ACCUMULATE (2021-11-12 to 2021-11-12) | 1 | +2.7% | +2.7% to +2.7% | 0 | 1 | +5.6% | 1 |
| FY20E $3.89 (last full year, FY19) (2021-01-08 to 2021-02-19) | 7 | +23.2% | +19.6% to +29.7% | 0 | 7 | +18.5% | 0 |
| FY21E $4.44 (last full year, FY20) (2021-02-26 to 2021-12-31) | 45 | +4.3% | -7.1% to +29.2% | 0 | 29 | +6.5% | 26 |
| latest print Q3 2020 (2021-01-08 to 2021-02-19) | 7 | +23.2% | +19.6% to +29.7% | 0 | 7 | +18.5% | 0 |
| latest print Q4 2020 (2021-02-26 to 2021-04-16) | 8 | +15.9% | +11.5% to +29.2% | 0 | 8 | +14.1% | 0 |
| latest print Q1 2021 (2021-04-23 to 2021-07-16) | 13 | +6.9% | +3.0% to +14.2% | 0 | 12 | +8.4% | 4 |
| latest print Q2 2021 (2021-07-23 to 2021-10-22) | 14 | -2.4% | -7.1% to +9.7% | 0 | 2 | +4.2% | 12 |
| latest print Q3 2021 (2021-10-29 to 2021-12-31) | 10 | +2.6% | -3.9% to +5.7% | 0 | 7 | +2.8% | 10 |
3y (52 dates with one): 0 of 52 cleared, 4 beat SPY; range +0.7% to +37.8%
1y range 3.0 25.9 excess 2y -9.5 24.8
drawdown -32.2 -22.3

## 2022-2026 (258 dates): HINDSIGHT, hypotheses only

**Everything below is hindsight.** It was written after the 258 models of 2022-01-07 to 2026-12-11 were built, validated, firewalled,
committed and pushed (retro/README.md, "AEP 2022-2026"), and after the 2008-2021 findings above were first opened. These are hypotheses
for the live model, to be tested on other tickers and periods; none may feed `retro/facts/AEP.json`, `retro/build_aep.py`, the engine
or any rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables: `python3 retro/generators/aep/findings_tables.py
2022,2023,2024,2025,2026` (2-year total returns from `outcome.json`; "call held" is `call_check_2y`). Only the 154 dates to 2024-12-13
have a two-year outcome on 2026-12-16; the 2025 dates have one year, the 2026 dates less.

### What happened, in one paragraph

The stock went from $90.80 on 2022-01-07 to $121.17 on 2026-12-11, through a low of $71.33 on 2023-10-05 and a high of $138.69 on
2026-06-26. Two-year total returns on the 154 dates with one ranged from -13.0% to +75.0% (median +29.1%, dividends in); 69 cleared the 15%/yr
hurdle, 54 beat SPY, 25 lost money. The models read the stock RICH on 120 dates, FAIR on 95 and CHEAP on 43; calls held on 52 of the 154
(2022 22 of 52, 2023 22 of 52, 2024 8 of 50). Scenario landings at two years: XBULL 65, BASE 39, BEAR 30, BULL 20. The 50 dates of 2025 have
one-year returns of +6.2% to +39.0% (median +25.4%; 28 beat SPY).

### Observations (hypotheses)

1. **CHEAP was the worst class, every time.** The 31 CHEAP dates with a two-year outcome (2022-02-25 to 2023-03-24, on FY21's $4.97 and
   FY22's $4.51) returned -0.4% to +30.7% over two years (median +12.7%), none cleared the hurdle and none beat SPY; at one year their median
   was -10.9%. They came as the stock fell under the window's median on FY21's $4.97, a GAAP year above the operating $4.74, and the
   de-rating of utilities through 2022-2023 ran on. Hypothesis, as in 2021:
   for a utility the own-decade percentile flips to CHEAP late in a de-rating, and the GAAP anchor's one-offs move it.
2. **RICH failed in absolute terms but not always against SPY.** The 91 RICH dates with two years returned a median +35.7% (53 cleared the
   hurdle, 39 beat SPY): the 2023-2024 RICH dates sat on FY22's $4.51 and FY23's $4.26, GAAP years depressed by the Kentucky loss, the ENEC
   disallowance and the Turk impairment, so a multiple at 20-24x read rich while the operating earnings ($5.09, $5.25) the market priced made
   it 16-18x. Every operating guide being display only (131 classes, the batch's largest own call) is the encoding behind most of these.
3. **FAIR did about as well as RICH** (32 dates, median +37.5%, 15 beat SPY); the class order was inverted (CHEAP < RICH ≈ FAIR).
4. **The 2026 CHEAP dates rest on FY2025's $6.70 with its FERC NOLC Order benefit** (41 of 44 classes move at the operating $5.97); their
   outcome is not yet known and should be read with that in mind.

### Tables


#### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2022-01-07 to 2022-02-11) | 6 | -4.5% | -6.4% to -0.2% | 0 | 0 | -6.7% | 6 |
| class FAIR, legacy tier ACCUMULATE (2022-02-18 to 2022-09-09) | 5 | +2.7% | -0.5% to +6.9% | 0 | 0 | -19.2% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2022-02-25 to 2022-09-16) | 5 | +5.4% | -0.4% to +11.4% | 0 | 0 | -16.8% | 0 |
| class FAIR, legacy tier WATCHLIST (2022-03-04 to 2022-03-25) | 4 | -5.4% | -7.6% to -4.9% | 0 | 0 | -13.6% | 0 |
| class RICH, legacy tier AVOID (2022-04-01 to 2022-07-22) | 16 | -4.0% | -13.0% to +7.1% | 0 | 0 | -18.3% | 16 |
| class CHEAP, legacy tier BUY (2022-07-28 to 2022-12-30) | 16 | +12.7% | +4.3% to +26.6% | 0 | 0 | -2.2% | 0 |
| FY21E $4.44 (last full year, FY20) (2022-01-07 to 2022-02-18) | 7 | -4.5% | -6.4% to +2.7% | 0 | 0 | -6.7% | 6 |
| FY22E $4.97 (last full year, FY21) (2022-02-25 to 2022-12-30) | 45 | +4.0% | -13.0% to +26.6% | 0 | 0 | -13.8% | 16 |
| latest print Q3 2021 (2022-01-07 to 2022-02-18) | 7 | -4.5% | -6.4% to +2.7% | 0 | 0 | -6.7% | 6 |
| latest print Q4 2021 (2022-02-25 to 2022-04-22) | 9 | -7.6% | -13.0% to -0.4% | 0 | 0 | -15.1% | 4 |
| latest print Q1 2022 (2022-04-29 to 2022-07-22) | 13 | -1.4% | -7.6% to +7.1% | 0 | 0 | -16.8% | 12 |
| latest print Q2 2022 (2022-07-28 to 2022-10-21) | 13 | +6.0% | -0.5% to +26.6% | 0 | 0 | -15.7% | 0 |
| latest print Q3 2022 (2022-10-28 to 2022-12-30) | 10 | +10.6% | +4.3% to +18.5% | 0 | 0 | -4.3% | 0 |
3y (52 dates with one): 2 of 52 cleared, 0 beat SPY; range +8.3% to +55.1%
1y range -22.6 11.6 excess 2y -57.0 -3.4
drawdown -32.2 -27.2

#### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-02-17) | 7 | +15.4% | +0.8% to +19.1% | 0 | 0 | -0.7% | 0 |
| class FAIR, legacy tier ACCUMULATE (2023-02-24 to 2023-11-24) | 9 | +25.3% | +19.9% to +69.3% | 3 | 3 | +5.2% | 6 |
| class CHEAP, legacy tier ACCUMULATE (2023-03-03 to 2023-03-24) | 3 | +28.8% | +24.8% to +30.7% | 0 | 0 | +7.0% | 0 |
| class FAIR, legacy tier WATCHLIST (2023-04-06 to 2023-12-29) | 7 | +51.7% | +17.5% to +59.5% | 6 | 5 | +32.3% | 7 |
| class RICH, legacy tier AVOID (2023-05-05 to 2023-07-28) | 13 | +31.6% | +18.0% to +34.7% | 4 | 0 | +18.3% | 9 |
| class RICH, legacy tier WATCHLIST (2023-08-04 to 2023-09-22) | 6 | +49.3% | +44.4% to +51.6% | 6 | 3 | +28.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2023-09-01 to 2023-10-27) | 4 | +55.6% | +47.7% to +65.0% | 4 | 1 | +36.7% | 0 |
| class RICH, legacy tier BUY (2023-10-06 to 2023-10-20) | 3 | +70.2% | +66.6% to +70.5% | 3 | 3 | +41.6% | 0 |
| FY22E $4.97 (last full year, FY21) (2023-01-06 to 2023-02-17) | 7 | +15.4% | +0.8% to +19.1% | 0 | 0 | -0.7% | 0 |
| FY23E $4.51 (last full year, FY22) (2023-02-24 to 2023-12-29) | 45 | +34.7% | +17.5% to +70.5% | 26 | 15 | +19.8% | 22 |
| latest print Q3 2022 (2023-01-06 to 2023-02-17) | 7 | +15.4% | +0.8% to +19.1% | 0 | 0 | -0.7% | 0 |
| latest print Q4 2022 (2023-02-24 to 2023-04-28) | 10 | +24.8% | +17.5% to +30.7% | 0 | 0 | +5.2% | 5 |
| latest print Q1 2023 (2023-05-05 to 2023-07-21) | 12 | +31.6% | +18.0% to +33.8% | 3 | 0 | +18.4% | 9 |
| latest print Q2 2023 (2023-07-28 to 2023-10-27) | 14 | +51.6% | +34.7% to +70.5% | 14 | 7 | +31.9% | 0 |
| latest print Q3 2023 (2023-11-03 to 2023-12-29) | 9 | +58.8% | +49.7% to +69.3% | 9 | 8 | +34.1% | 8 |
3y (50 dates with one): 42 of 52 cleared, 10 beat SPY; range +30.2% to +88.6%
1y range -12.7 43.8 excess 2y -56.2 18.5
drawdown -27.2 -13.9

#### 2024 (50 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-13) | 43 | +44.4% | +23.6% to +75.0% | 36 | 32 | +31.3% | 7 |
| class FAIR, legacy tier WATCHLIST (2024-01-12 to 2024-02-23) | 3 | +68.8% | +52.0% to +69.1% | 3 | 3 | +35.2% | 1 |
| class FAIR, legacy tier ACCUMULATE (2024-01-19 to 2024-02-09) | 4 | +63.8% | +59.8% to +66.4% | 4 | 4 | +41.0% | 0 |
| FY23E $4.51 (last full year, FY22) (2024-01-05 to 2024-02-23) | 8 | +63.8% | +44.4% to +69.1% | 8 | 7 | +40.0% | 1 |
| FY24E $4.26 (last full year, FY23) (2024-02-28 to 2024-12-13) | 42 | +48.3% | +23.6% to +75.0% | 35 | 32 | +31.5% | 7 |
| latest print Q3 2023 (2024-01-05 to 2024-02-23) | 8 | +63.8% | +44.4% to +69.1% | 8 | 7 | +40.0% | 1 |
| latest print Q4 2023 (2024-02-28 to 2024-04-26) | 9 | +66.8% | +59.7% to +75.0% | 9 | 9 | +36.2% | 0 |
| latest print Q1 2024 (2024-05-01 to 2024-07-26) | 13 | +55.2% | +43.1% to +66.6% | 13 | 13 | +32.9% | 0 |
| latest print Q2 2024 (2024-07-31 to 2024-11-01) | 14 | +32.7% | +23.6% to +41.6% | 7 | 4 | +25.6% | 7 |
| latest print Q3 2024 (2024-11-07 to 2024-12-13) | 6 | +39.2% | +35.4% to +43.2% | 6 | 6 | +31.3% | 0 |
3y: none yet
1y range 8.4 34.4 excess 2y -15.9 39.3
drawdown -15.2 -13.5
