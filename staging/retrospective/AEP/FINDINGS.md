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
