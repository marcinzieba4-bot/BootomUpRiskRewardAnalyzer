# MRK retrospective findings (hindsight)

Patterns seen in `outcome.json` for the MRK weekly dates: 105 from 2008-01-04 to 2009-12-31, Merck & Co., Inc. (NYSE: MRK; from
2009-11-05 the successor registrant's shares, one for one). They are **labels and hypotheses**: never feed them back into the method or
the fact sheet. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were
committed and pushed (e7bade00e6, 89eb6f803d), on 2026-12-22. The one-line 2026 profile that `retro_tool outcome` copies into each
`outcome.json` (`profile_drift`: today DURABLE, risk 3) was first seen there, after every model had been built, validated and committed.
Every date has its 6-month, 1-, 2- and 3-year horizons (the latest ends 2012-12-31, before Yahoo's 2021 factor). Dividends are in the
total returns. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the
benchmark (SPY), RICH should miss the hurdle and lag it. Tables from `retro/generators/mrk/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-01-18) | 3 | -29.6% | -32.5% to -20.3% | 0 | 0 | -47.9% | 3 |
| class FAIR, legacy tier WATCHLIST (2008-01-25 to 2008-08-29) | 4 | +5.8% | -12.5% to +6.6% | 0 | 4 | -2.5% | 1 |
| class CHEAP, legacy tier BUY (2008-01-31 to 2008-12-26) | 41 | +3.4% | -15.9% to +57.3% | 11 | 34 | -7.8% | 40 |
| class CHEAP, legacy tier ACCUMULATE (2008-08-01 to 2008-08-01) | 1 | +12.7% | +12.7% to +12.7% | 0 | 1 | +5.1% | 1 |
| class FAIR, legacy tier ACCUMULATE (2008-08-22 to 2008-09-12) | 3 | +11.5% | +6.3% to +16.2% | 0 | 3 | +3.0% | 0 |
| FY07E $2.03 (2008-01-04 to 2008-01-25) | 4 | -20.3% | -32.5% to -12.5% | 0 | 1 | -43.9% | 4 |
| FY08E $3.9 (2008-01-31 to 2008-04-18) | 12 | -5.2% | -15.9% to +1.9% | 0 | 11 | -26.7% | 11 |
| FY08E $3.92 (2008-04-22 to 2008-07-18) | 13 | -3.3% | -10.2% to +10.2% | 0 | 13 | -10.5% | 13 |
| FY08E $2.03 (2008-07-23 to 2008-10-17) | 13 | +16.2% | +5.2% to +52.3% | 2 | 13 | +5.1% | 7 |
| FY08E $3.5 (2008-10-23 to 2008-12-26) | 10 | +39.1% | +27.1% to +57.3% | 9 | 4 | +32.4% | 10 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | -20.3% | -32.5% to -12.5% | 0 | 1 | -43.9% | 4 |
| latest print Q4 2007 (2008-01-31 to 2008-04-18) | 12 | -5.2% | -15.9% to +1.9% | 0 | 11 | -26.7% | 11 |
| latest print Q1 2008 (2008-04-22 to 2008-07-18) | 13 | -3.3% | -10.2% to +10.2% | 0 | 13 | -10.5% | 13 |
| latest print Q2 2008 (2008-07-23 to 2008-10-17) | 13 | +16.2% | +5.2% to +52.3% | 2 | 13 | +5.1% | 7 |
| latest print Q3 2008 (2008-10-23 to 2008-12-26) | 10 | +39.1% | +27.1% to +57.3% | 9 | 4 | +32.4% | 10 |
3y (52 dates with one): 1 of 52 cleared, 20 beat SPY; range -31.4% to +58.6%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-10-30) | 8 | +32.2% | +23.3% to +57.1% | 4 | 0 | +27.2% | 4 |
| class RICH, legacy tier AVOID (2009-02-04 to 2009-12-31) | 27 | +11.6% | -0.2% to +48.1% | 6 | 0 | +9.1% | 21 |
| class RICH, legacy tier WATCHLIST (2009-02-20 to 2009-05-22) | 2 | +53.2% | +27.7% to +53.2% | 1 | 0 | +33.8% | 1 |
| class RICH, legacy tier ACCUMULATE (2009-03-13 to 2009-11-13) | 7 | +32.1% | +13.7% to +48.3% | 3 | 3 | +30.3% | 4 |
| class RICH, legacy tier BUY (2009-03-20 to 2009-05-15) | 8 | +57.5% | +30.8% to +61.4% | 7 | 3 | +37.1% | 1 |
| class FAIR, legacy tier BUY (2009-10-23 to 2009-10-23) | 1 | +12.2% | +12.2% to +12.2% | 0 | 0 | +5.6% | 1 |
| FY08E $3.5 (2009-01-02 to 2009-01-30) | 5 | +31.0% | +26.1% to +40.6% | 2 | 0 | +25.4% | 2 |
| FY09E $3.06 (2009-02-04 to 2009-04-17) | 11 | +32.1% | +20.2% to +57.1% | 5 | 0 | +31.5% | 8 |
| FY09E $2.96 (2009-04-22 to 2009-10-16) | 26 | +39.2% | +5.3% to +61.4% | 14 | 6 | +27.0% | 12 |
| FY09E $3.79 (2009-10-23 to 2009-10-30) | 2 | +23.3% | +12.2% to +23.3% | 0 | 0 | +10.5% | 1 |
| FY09E $3.64 (2009-11-06 to 2009-12-31) | 9 | +5.2% | -0.2% to +17.9% | 0 | 0 | -6.5% | 9 |
| latest print Q3 2008 (2009-01-02 to 2009-01-30) | 5 | +31.0% | +26.1% to +40.6% | 2 | 0 | +25.4% | 2 |
| latest print Q4 2008 (2009-02-04 to 2009-04-17) | 11 | +32.1% | +20.2% to +57.1% | 5 | 0 | +31.5% | 8 |
| latest print Q1 2009 (2009-04-22 to 2009-07-17) | 13 | +48.1% | +39.2% to +61.4% | 13 | 6 | +34.7% | 0 |
| latest print Q2 2009 (2009-07-22 to 2009-10-16) | 13 | +11.0% | +5.3% to +32.9% | 1 | 0 | +9.1% | 12 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +10.8% | -0.2% to +23.3% | 0 | 0 | -6.4% | 10 |
3y (53 dates with one): 38 of 53 cleared, 30 beat SPY; range +24.3% to +88.8%

## What the labels suggest (hypotheses only)

- **By class:** CHEAP 50 dates, median 2-year total return +12.7%, 15 cleared the hurdle, 35 beat SPY, call held on 45; RICH 47, median
  +20.2%, 17 cleared, 6 beat SPY, held on 30; FAIR 8, median +6.6%. Two-year landings: BEAR 40, BASE 32, BULL 18, XBULL 15.
- **January 2008 RICH (FY06's $2.03 standing for FY07E):** -20% to -33% over two years; the calls held.
- **2008 CHEAP:** the dates to 2008-07-18 (FY08E $3.90-3.92) returned -16% to +10% yet beat SPY on 24 of 25 (the crisis); the dates from
  the Q3 2008 print (FY08E $3.50) returned +27% to +57%, 9 of 10 clearing the hurdle.
- **2009 RICH rested on the short window:** with 2007 excluded, the window was 2008-2009 alone and its 8-10x median made 44 of 48 dates
  RICH; the 12 RICH dates of 2009-03-13 to 2009-05-29 returned +31% to +61% and 9 of them cleared the hurdle, while the dates from the Q2 2009 print returned +5% to +33%
  and lagged SPY. The sensitivities measured before any outcome showed the same dates CHEAP with 2007 kept (59 classes) or on the
  company's non-GAAP basis (55). That is a hypothesis about a window anchored on one crisis year, never a rule to fold back.
- **After the merger** (FY08's $3.64 standing, 9 dates, RICH): -0.2% to +17.9%, none cleared the hurdle; the calls held.

# MRK 2010-2013 findings (hindsight)

Patterns seen in `outcome.json` for the 209 MRK weekly dates from 2010-01-08 to 2013-12-31 (Merck & Co., Inc., NYSE: MRK, the successor
registrant's shares). They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored
only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed (e63a089e1d,
bea80a58c2), on 2026-12-22; the 2008-2009 findings above were first opened then. Every date has its 6-month, 1-, 2- and 3-year horizons
(the latest ends 2016-12-31, before Yahoo's 2021 factor). Dividends are in the total returns; the 15%/yr hurdle is +32.2% over two
years; "Call held" is `call_check_2y` (CHEAP should clear the hurdle or beat SPY, RICH should miss the hurdle and lag it). Tables from
`retro/generators/mrk/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-02-12) | 6 | +10.2% | +4.9% to +12.9% | 0 | 0 | -9.4% | 6 |
| class CHEAP, legacy tier BUY (2010-02-17 to 2010-12-03) | 24 | +19.5% | +7.8% to +36.2% | 3 | 5 | +0.7% | 6 |
| class FAIR, legacy tier WATCHLIST (2010-05-05 to 2010-05-05) | 1 | +17.9% | +17.9% to +17.9% | 0 | 0 | +0.4% | 1 |
| class FAIR, legacy tier BUY (2010-07-30 to 2010-12-31) | 20 | +32.5% | +21.8% to +38.2% | 11 | 15 | +6.8% | 18 |
| class RICH, legacy tier BUY (2010-10-29 to 2010-10-29) | 1 | +35.9% | +35.9% to +35.9% | 1 | 1 | +9.8% | 0 |
| FY09E $3.64 (2010-01-08 to 2010-02-12) | 6 | +10.2% | +4.9% to +12.9% | 0 | 0 | -9.4% | 6 |
| FY10E $3.63 (2010-02-17 to 2010-04-30) | 11 | +11.6% | +7.8% to +20.9% | 0 | 1 | -5.8% | 1 |
| FY10E $1.32 (2010-05-05 to 2010-07-23) | 12 | +24.8% | +17.8% to +33.2% | 1 | 3 | +4.7% | 4 |
| FY10E $0.99 (2010-07-30 to 2010-10-22) | 13 | +33.9% | +29.4% to +38.2% | 8 | 7 | +6.3% | 13 |
| FY10E $0.815 (2010-10-29 to 2010-12-31) | 10 | +35.0% | +21.8% to +36.9% | 6 | 10 | +14.4% | 7 |
| latest print Q3 2009 (2010-01-08 to 2010-02-12) | 6 | +10.2% | +4.9% to +12.9% | 0 | 0 | -9.4% | 6 |
| latest print Q4 2009 (2010-02-17 to 2010-04-30) | 11 | +11.6% | +7.8% to +20.9% | 0 | 1 | -5.8% | 1 |
| latest print Q1 2010 (2010-05-05 to 2010-07-23) | 12 | +24.8% | +17.8% to +33.2% | 1 | 3 | +4.7% | 4 |
| latest print Q2 2010 (2010-07-30 to 2010-10-22) | 13 | +33.9% | +29.4% to +38.2% | 8 | 7 | +6.3% | 13 |
| latest print Q3 2010 (2010-10-29 to 2010-12-31) | 10 | +35.0% | +21.8% to +36.9% | 6 | 10 | +14.4% | 7 |
3y (52 dates with one): 11 of 52 cleared, 7 beat SPY; range +20.7% to +63.6%

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-01-28) | 4 | +36.4% | +21.5% to +39.6% | 3 | 4 | +22.4% | 4 |
| class RICH, legacy tier AVOID (2011-02-04 to 2011-12-30) | 48 | +44.4% | +30.9% to +65.3% | 47 | 39 | +28.5% | 0 |
| FY10E $0.815 (2011-01-07 to 2011-01-28) | 4 | +36.4% | +21.5% to +39.6% | 3 | 4 | +22.4% | 4 |
| FY11E $2.19 (2011-02-04 to 2011-04-21) | 12 | +44.1% | +34.1% to +49.2% | 12 | 12 | +27.2% | 0 |
| FY11E $2.21 (2011-04-29 to 2011-07-22) | 13 | +41.5% | +30.9% to +46.0% | 12 | 13 | +23.5% | 0 |
| FY11E $2.06 (2011-07-29 to 2011-10-21) | 13 | +59.7% | +49.7% to +65.3% | 13 | 13 | +41.7% | 0 |
| FY11E $2.12 (2011-10-28 to 2011-12-30) | 10 | +44.4% | +38.8% to +60.0% | 10 | 1 | +29.5% | 0 |
| latest print Q3 2010 (2011-01-07 to 2011-01-28) | 4 | +36.4% | +21.5% to +39.6% | 3 | 4 | +22.4% | 4 |
| latest print Q4 2010 (2011-02-04 to 2011-04-21) | 12 | +44.1% | +34.1% to +49.2% | 12 | 12 | +27.2% | 0 |
| latest print Q1 2011 (2011-04-29 to 2011-07-22) | 13 | +41.5% | +30.9% to +46.0% | 12 | 13 | +23.5% | 0 |
| latest print Q2 2011 (2011-07-29 to 2011-10-21) | 13 | +59.7% | +49.7% to +65.3% | 13 | 13 | +41.7% | 0 |
| latest print Q3 2011 (2011-10-28 to 2011-12-30) | 10 | +44.4% | +38.8% to +60.0% | 10 | 1 | +29.5% | 0 |
3y (52 dates with one): 51 of 52 cleared, 49 beat SPY; range +47.5% to +110.8%

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-01-06 to 2012-12-28) | 52 | +46.7% | +22.3% to +64.9% | 51 | 28 | +25.4% | 1 |
| FY11E $2.12 (2012-01-06 to 2012-01-27) | 4 | +45.2% | +38.2% to +47.5% | 4 | 2 | +21.7% | 0 |
| FY12E $2.17 (2012-02-03 to 2012-10-19) | 38 | +52.9% | +22.3% to +64.9% | 37 | 25 | +25.1% | 1 |
| FY12E $2.16 (2012-10-26 to 2012-12-28) | 10 | +44.2% | +32.4% to +51.9% | 10 | 1 | +27.3% | 0 |
| latest print Q3 2011 (2012-01-06 to 2012-01-27) | 4 | +45.2% | +38.2% to +47.5% | 4 | 2 | +21.7% | 0 |
| latest print Q4 2011 (2012-02-03 to 2012-04-20) | 12 | +54.7% | +44.6% to +61.9% | 12 | 12 | +27.9% | 0 |
| latest print Q1 2012 (2012-04-27 to 2012-07-20) | 13 | +56.8% | +42.4% to +64.9% | 13 | 9 | +29.7% | 0 |
| latest print Q2 2012 (2012-07-27 to 2012-10-19) | 13 | +39.4% | +22.3% to +47.7% | 12 | 4 | +20.7% | 1 |
| latest print Q3 2012 (2012-10-26 to 2012-12-28) | 10 | +44.2% | +32.4% to +51.9% | 10 | 1 | +27.3% | 0 |
3y (52 dates with one): 25 of 52 cleared, 22 beat SPY; range +19.1% to +77.4%

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 50 | +28.2% | +11.2% to +54.8% | 17 | 18 | +23.5% | 27 |
| class RICH, legacy tier WATCHLIST (2013-02-01 to 2013-02-01) | 1 | +52.5% | +52.5% to +52.5% | 1 | 1 | +38.7% | 0 |
| class RICH, legacy tier ACCUMULATE (2013-02-08 to 2013-02-15) | 2 | +51.3% | +50.4% to +51.3% | 2 | 2 | +41.2% | 0 |
| FY12E $2.16 (2013-01-04 to 2013-01-25) | 4 | +52.8% | +44.6% to +54.8% | 4 | 3 | +34.2% | 0 |
| FY13E $2.15 (2013-02-01 to 2013-04-26) | 13 | +40.4% | +27.2% to +52.5% | 10 | 8 | +33.0% | 3 |
| FY13E $2.04 (2013-05-02 to 2013-07-26) | 13 | +31.0% | +25.7% to +39.8% | 6 | 5 | +24.7% | 6 |
| FY13E $1.95 (2013-07-31 to 2013-09-27) | 9 | +24.3% | +11.2% to +31.5% | 0 | 2 | +22.4% | 7 |
| FY13E $1.7 (2013-10-04 to 2013-12-31) | 14 | +15.8% | +11.3% to +28.2% | 0 | 3 | +19.3% | 11 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +52.8% | +44.6% to +54.8% | 4 | 3 | +34.2% | 0 |
| latest print Q4 2012 (2013-02-01 to 2013-04-26) | 13 | +40.4% | +27.2% to +52.5% | 10 | 8 | +33.0% | 3 |
| latest print Q1 2013 (2013-05-02 to 2013-07-26) | 13 | +31.0% | +25.7% to +39.8% | 6 | 5 | +24.7% | 6 |
| latest print Q2 2013 (2013-07-31 to 2013-10-25) | 13 | +18.1% | +11.2% to +31.5% | 0 | 2 | +22.4% | 11 |
| latest print Q3 2013 (2013-10-29 to 2013-12-31) | 10 | +15.8% | +12.0% to +28.2% | 0 | 3 | +17.0% | 7 |
3y (53 dates with one): 0 of 53 cleared, 24 beat SPY; range +28.2% to +44.8%

## What the labels suggest (hypotheses only)

- **By class:** CHEAP 28 dates, median 2-year total return +20.9%, 6 cleared the hurdle, 9 beat SPY, the call held on 10; FAIR 21,
  median +32.3%, 11 cleared, 15 beat SPY; RICH 160, median +42.2%, 119 cleared, 89 beat SPY, the call held on 34. Two-year landings:
  XBULL 150, BASE 37, BEAR 15, BULL 7.
- **The RICH run from 2011-02-04 (153 dates) mostly failed as a call:** median +42.4% over two years (+11.2% to +65.3%), 118 cleared
  the hurdle and 88 beat SPY; the call held on 28, all but one in 2013 (18 of them from the Q2 2013 print, +11% to +32%). It rested on the reading of
  2009 and 2010 as distorted years: with them out, the window that starts in 2011 held only the 2011-2013 multiples on GAAP EPS that
  carries the recurring purchase accounting, and the sensitivities measured before any outcome showed 152 of these dates CHEAP or FAIR
  with 2010 kept at GAAP. A hypothesis about a short window anchored on GAAP EPS depressed by merger amortization, never a rule to fold
  back.
- **2010:** the CHEAP dates (FY10E FY08's $3.63, then the first GAAP range) returned +7.8% to +36.2% and mostly lagged SPY; the FAIR
  dates of mid-2010 to year end (GAAP ranges of $0.82-1.16 and $0.66-0.97) returned +21.8% to +38.2%, 11 of 20 clearing the hurdle.
- **January 2010 RICH** (FY08's $3.64 after the merger ended the stand-alone guide): +4.9% to +12.9%, none cleared the hurdle; the
  calls held.
- **2013** (FY13E $1.58-2.26 ranges falling through the year, BASE 0% to -3.5%): returns fell from +53% in January to +11-28% from the
  Q2 2013 print, where the RICH calls held on most dates.

# MRK 2014-2017 findings (hindsight)

Patterns seen in `outcome.json` for the 208 MRK weekly dates from 2014-01-10 to 2017-12-29 (Merck & Co., Inc., NYSE: MRK). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time
build, validation outputs, README section and firewall result were committed and pushed (057a098e43, c0270233e8), on 2026-12-22; the
2008-2013 findings above were first opened then. Every date has its 6-month, 1-, 2- and 3-year horizons (the latest ends 2020-12-29,
before Yahoo's 2021 factor). Dividends are in the total returns; the 15%/yr hurdle is +32.2% over two years; "Call held" is
`call_check_2y` (CHEAP should clear the hurdle or beat SPY, RICH should miss the hurdle and lag it). Tables from
`retro/generators/mrk/findings_tables.py 2014,2015,2016,2017`.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-07-25) | 29 | +3.3% | -5.1% to +9.6% | 0 | 1 | -3.3% | 28 |
| class CHEAP, legacy tier BUY (2014-07-30 to 2014-12-26) | 22 | +10.8% | +3.9% to +20.6% | 0 | 4 | -5.1% | 4 |
| FY13E $1.7 (2014-01-10 to 2014-01-31) | 4 | +5.7% | +2.4% to +9.6% | 0 | 1 | +8.2% | 3 |
| FY14E $2.31 (2014-02-06 to 2014-07-25) | 25 | +3.2% | -5.1% to +7.7% | 0 | 0 | -4.3% | 25 |
| FY14E $4.61 (2014-07-30 to 2014-10-24) | 13 | +11.5% | +7.2% to +20.6% | 0 | 2 | -7.5% | 2 |
| FY14E $4.17 (2014-10-28 to 2014-12-26) | 9 | +9.4% | +3.9% to +13.7% | 0 | 2 | -4.4% | 2 |
| latest print Q3 2013 (2014-01-10 to 2014-01-31) | 4 | +5.7% | +2.4% to +9.6% | 0 | 1 | +8.2% | 3 |
| latest print Q4 2013 (2014-02-06 to 2014-04-25) | 12 | +1.8% | -5.1% to +5.8% | 0 | 0 | -2.3% | 12 |
| latest print Q1 2014 (2014-04-30 to 2014-07-25) | 13 | +4.0% | -0.2% to +7.7% | 0 | 0 | -6.9% | 13 |
| latest print Q2 2014 (2014-07-30 to 2014-10-24) | 13 | +11.5% | +7.2% to +20.6% | 0 | 2 | -7.5% | 2 |
| latest print Q3 2014 (2014-10-28 to 2014-12-26) | 9 | +9.4% | +3.9% to +13.7% | 0 | 2 | -4.4% | 2 |
- 3-year (51 dates with one): 0 of 51 cleared, 1 beat SPY; range -0.3% to +31.0%
- 1-year total return -13.5% to 29.0%; 2-year excess over SPY -14.2 to 3.5 points
- worst drawdown within two years -23.2% to -23.2%

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2015-01-02 to 2015-01-02) | 1 | +9.3% | +9.3% to +9.3% | 0 | 0 | +0.5% | 0 |
| class FAIR, legacy tier ACCUMULATE (2015-01-09 to 2015-01-30) | 4 | +4.8% | +3.5% to +8.0% | 0 | 0 | -7.2% | 4 |
| class RICH, legacy tier AVOID (2015-02-05 to 2015-08-14) | 14 | +14.8% | +10.6% to +18.7% | 0 | 3 | +2.3% | 11 |
| class RICH, legacy tier WATCHLIST (2015-03-06 to 2015-12-31) | 34 | +16.8% | +6.9% to +38.9% | 4 | 7 | +15.5% | 26 |
| FY14E $4.17 (2015-01-02 to 2015-01-30) | 5 | +4.8% | +3.5% to +9.3% | 0 | 0 | -7.2% | 4 |
| FY15E $1.76 (2015-02-05 to 2015-04-24) | 12 | +16.9% | +14.3% to +23.4% | 0 | 5 | +4.9% | 7 |
| FY15E $1.72 (2015-04-29 to 2015-07-24) | 13 | +14.8% | +10.6% to +19.0% | 0 | 0 | +6.5% | 13 |
| FY15E $1.61 (2015-07-29 to 2015-10-23) | 13 | +30.3% | +12.1% to +38.9% | 4 | 5 | +20.7% | 7 |
| FY15E $1.69 (2015-10-28 to 2015-12-31) | 10 | +12.5% | +6.9% to +16.1% | 0 | 0 | +17.8% | 10 |
| latest print Q3 2014 (2015-01-02 to 2015-01-30) | 5 | +4.8% | +3.5% to +9.3% | 0 | 0 | -7.2% | 4 |
| latest print Q4 2014 (2015-02-05 to 2015-04-24) | 12 | +16.9% | +14.3% to +23.4% | 0 | 5 | +4.9% | 7 |
| latest print Q1 2015 (2015-04-29 to 2015-07-24) | 13 | +14.8% | +10.6% to +19.0% | 0 | 0 | +6.5% | 13 |
| latest print Q2 2015 (2015-07-29 to 2015-10-23) | 13 | +30.3% | +12.1% to +38.9% | 4 | 5 | +20.7% | 7 |
| latest print Q3 2015 (2015-10-28 to 2015-12-31) | 10 | +12.5% | +6.9% to +16.1% | 0 | 0 | +17.8% | 10 |
- 3-year (53 dates with one): 7 of 53 cleared, 13 beat SPY; range -0.3% to +57.8%
- 1-year total return -16.0% to 30.6%; 2-year excess over SPY -22.6 to 5.1 points
- worst drawdown within two years -23.2% to -12.5%

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2016-01-08 to 2016-01-29) | 3 | +22.0% | +18.2% to +29.0% | 0 | 0 | +21.7% | 3 |
| class RICH, legacy tier WATCHLIST (2016-01-22 to 2016-01-22) | 1 | +26.6% | +26.6% to +26.6% | 0 | 0 | +21.0% | 1 |
| class RICH, legacy tier AVOID (2016-02-04 to 2016-12-30) | 48 | +16.8% | +3.2% to +36.0% | 2 | 6 | +3.9% | 42 |
| FY15E $1.69 (2016-01-08 to 2016-01-29) | 4 | +26.6% | +18.2% to +29.0% | 0 | 0 | +21.7% | 4 |
| FY16E $2.1 (2016-02-04 to 2016-07-22) | 25 | +13.6% | +3.2% to +28.2% | 0 | 0 | +9.0% | 25 |
| FY16E $2.03 (2016-07-29 to 2016-10-21) | 13 | +17.5% | +9.2% to +24.4% | 0 | 0 | -4.2% | 13 |
| FY16E $2.06 (2016-10-26 to 2016-12-30) | 10 | +29.1% | +21.9% to +36.0% | 2 | 6 | +2.5% | 4 |
| latest print Q3 2015 (2016-01-08 to 2016-01-29) | 4 | +26.6% | +18.2% to +29.0% | 0 | 0 | +21.7% | 4 |
| latest print Q4 2015 (2016-02-04 to 2016-04-29) | 13 | +11.6% | +3.2% to +28.2% | 0 | 0 | +14.8% | 13 |
| latest print Q1 2016 (2016-05-06 to 2016-07-22) | 12 | +14.1% | +11.2% to +17.8% | 0 | 0 | +5.7% | 12 |
| latest print Q2 2016 (2016-07-29 to 2016-10-21) | 13 | +17.5% | +9.2% to +24.4% | 0 | 0 | -4.2% | 13 |
| latest print Q3 2016 (2016-10-26 to 2016-12-30) | 10 | +29.1% | +21.9% to +36.0% | 2 | 6 | +2.5% | 4 |
- 3-year (52 dates with one): 28 of 52 cleared, 41 beat SPY; range +39.4% to +71.8%
- 1-year total return -10.3% to 36.1%; 2-year excess over SPY -32.3 to 19.4 points
- worst drawdown within two years -20.0% to -18.7%

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 38 | +38.1% | +24.4% to +70.2% | 26 | 38 | +22.0% | 0 |
| class FAIR, legacy tier AVOID (2017-03-24 to 2017-07-21) | 14 | +34.8% | +24.7% to +41.9% | 9 | 13 | +14.1% | 14 |
| FY16E $2.06 (2017-01-06 to 2017-01-27) | 4 | +27.5% | +24.4% to +33.0% | 1 | 4 | +5.7% | 0 |
| FY17E $2.54 (2017-02-03 to 2017-04-28) | 13 | +28.5% | +24.7% to +37.1% | 5 | 12 | +7.0% | 6 |
| FY17E $2.57 (2017-05-03 to 2017-07-21) | 12 | +33.9% | +27.0% to +41.9% | 7 | 12 | +14.1% | 8 |
| FY17E $1.66 (2017-07-28 to 2017-10-20) | 13 | +39.5% | +31.1% to +44.9% | 12 | 13 | +23.0% | 0 |
| FY17E $1.81 (2017-10-27 to 2017-12-29) | 10 | +64.8% | +48.3% to +70.2% | 10 | 10 | +45.3% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-01-27) | 4 | +27.5% | +24.4% to +33.0% | 1 | 4 | +5.7% | 0 |
| latest print Q4 2016 (2017-02-03 to 2017-04-28) | 13 | +28.5% | +24.7% to +37.1% | 5 | 12 | +7.0% | 6 |
| latest print Q1 2017 (2017-05-03 to 2017-07-21) | 12 | +33.9% | +27.0% to +41.9% | 7 | 12 | +14.1% | 8 |
| latest print Q2 2017 (2017-07-28 to 2017-10-20) | 13 | +39.5% | +31.1% to +44.9% | 12 | 13 | +23.0% | 0 |
| latest print Q3 2017 (2017-10-27 to 2017-12-29) | 10 | +64.8% | +48.3% to +70.2% | 10 | 10 | +45.3% | 0 |
- 3-year (52 dates with one): 11 of 52 cleared, 27 beat SPY; range +19.2% to +62.2%
- 1-year total return -15.5% to 45.4%; 2-year excess over SPY -3.3 to 46.1 points
- worst drawdown within two years -20.0% to -14.2%

## What the labels suggest (hypotheses only)

- **By class:** RICH 167 dates, median 2-year total return +16.8%, 32 cleared the hurdle, 55 beat SPY, the call held on 111; CHEAP 23,
  median +10.8%, none cleared, 4 beat SPY, the call held on 4; FAIR 18, median +32.4%, 9 cleared, 13 beat SPY. Two-year landings:
  BULL 122, BASE 82, XBULL 4.
- **2014-2016 RICH mostly held:** the RICH dates of January-July 2014 (FY13E and FY14E at the GAAP midpoints) returned -5% to +10% over two
  years and lagged SPY on 28 of 29; the RICH run from the Q4 2014 print to the end of 2016 returned +3% to +39%, rarely clearing the hurdle.
  It rested on GAAP EPS with the recurring acquisition-related costs in; the sensitivity measured before any outcome showed 163 dates moving
  RICH to CHEAP on the company's non-GAAP ranges. A hypothesis about GAAP EPS depressed by amortization being the right anchor in a flat
  stretch, never a rule.
- **The CHEAP dates of mid-2014 failed:** FY14E at the GAAP ranges with the $11.2 billion Consumer Care gain ($4.44-4.77, $4.06-4.29) made
  the price look 12-14x; it returned +4% to +21% and beat SPY on 4 of 22. A one-time gain inside a guided year flattered the anchor; the
  one-off test applies to full years and guides at their reconciliation's apportioned tax, and both passed. A hypothesis about testing guided
  years' gains more strictly, to be checked on other tickers, never folded back.
- **2017 RICH failed:** the dates from 2017-07-28 (FY17E $1.66 and $1.81, GAAP ranges with the AstraZeneca collaboration charge) returned
  +31% to +70% and cleared the hurdle on all 23; the FAIR dates of March-July 2017 returned +25% to +42%. A low GAAP anchor from a one-time
  collaboration charge read the price as rich just before a strong run.
- **2014 excluded** (the item-level tax reading, 54 classes before any outcome) would have moved 2016-2017 dates RICH and FAIR to CHEAP:
  for 2017 that reading would have matched the labels better, for 2016 not. A hypothesis, not a reason to change the frozen encoding.


# MRK 2018-2021 findings (hindsight)

Patterns seen in `outcome.json` for the 209 MRK weekly dates from 2018-01-05 to 2021-12-31 (Merck & Co., Inc., NYSE: MRK). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time
build, validation outputs, README section and firewall result were committed and pushed (9fd09c7ace, e63b4f4f87), on 2026-12-22; the
2008-2017 findings above were first opened then. Every date has its 6-month, 1-, 2- and 3-year horizons. Dividends are in the total
returns; the 15%/yr hurdle is +32.2% over two years; "Call held" is `call_check_2y` (CHEAP should clear the hurdle or beat SPY, RICH
should miss the hurdle and lag it). Yahoo books the 2021-06-03 Organon distribution only as its 1048:1000 split factor, with no cash
"dividend" on that day (its 2021 dividends are $0.620229 on 2021-03-12, the $0.65 on the post-spin basis, and $0.65 on 2021-06-14), so
`retro_tool.py outcome` does not double-count it (the DHR Fortive issue does not arise) and no correction is applied. Tables from
`retro/generators/mrk/findings_tables.py 2018,2019,2020,2021`.

## 2018 (52 dates)
| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 19 | +15.3% | +7.2% to +67.6% | 4 | 6 | +13.6% | 13 |
| class CHEAP, legacy tier ACCUMULATE (2018-02-02 to 2018-04-27) | 4 | +48.7% | +48.5% to +53.2% | 4 | 4 | +42.5% | 4 |
| class CHEAP, legacy tier BUY (2018-02-09 to 2018-04-06) | 9 | +54.4% | +32.5% to +62.8% | 9 | 9 | +52.7% | 9 |
| class CHEAP, legacy tier WATCHLIST (2018-05-02 to 2018-05-25) | 4 | +42.2% | +36.7% to +43.2% | 4 | 4 | +41.0% | 4 |
| class FAIR, legacy tier WATCHLIST (2018-06-01 to 2018-08-10) | 11 | +32.2% | +26.6% to +39.5% | 6 | 11 | +33.1% | 6 |
| class FAIR, legacy tier AVOID (2018-08-17 to 2018-09-14) | 5 | +29.3% | +26.9% to +31.4% | 0 | 5 | +19.3% | 5 |
| FY17E $1.81 (2018-01-05 to 2018-01-26) | 4 | +59.9% | +45.4% to +67.6% | 4 | 4 | +40.9% | 0 |
| FY18E $3.04 (2018-02-02 to 2018-04-27) | 13 | +50.9% | +32.5% to +62.8% | 13 | 13 | +51.9% | 13 |
| FY18E $2.51 (2018-05-02 to 2018-07-20) | 12 | +36.7% | +26.6% to +43.2% | 10 | 12 | +36.5% | 7 |
| FY18E $2.55 (2018-07-27 to 2018-10-19) | 13 | +28.8% | +15.1% to +32.0% | 0 | 10 | +18.2% | 11 |
| FY18E $2.44 (2018-10-26 to 2018-12-28) | 10 | +13.6% | +7.2% to +18.6% | 0 | 0 | +9.3% | 10 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | +59.9% | +45.4% to +67.6% | 4 | 4 | +40.9% | 0 |
| latest print Q4 2017 (2018-02-02 to 2018-04-27) | 13 | +50.9% | +32.5% to +62.8% | 13 | 13 | +51.9% | 13 |
| latest print Q1 2018 (2018-05-02 to 2018-07-20) | 12 | +36.7% | +26.6% to +43.2% | 10 | 12 | +36.5% | 7 |
| latest print Q2 2018 (2018-07-27 to 2018-10-19) | 13 | +28.8% | +15.1% to +32.0% | 0 | 10 | +18.2% | 11 |
| latest print Q3 2018 (2018-10-26 to 2018-12-28) | 10 | +13.6% | +7.2% to +18.6% | 0 | 0 | +9.3% | 10 |
- 3-year (52 dates with one): 5 of 52 cleared, 7 beat SPY; range +8.2% to +56.4%
- 1-year total return 12.7% to 57.9%; 2-year excess over SPY -42.3 to 52.5 points
- worst drawdown within two years -27.9% to -12.1%

## 2019 (52 dates)
| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-01-25) | 4 | +17.7% | +12.4% to +19.8% | 0 | 0 | +7.7% | 4 |
| class CHEAP, legacy tier BUY (2019-02-01 to 2019-12-27) | 48 | +1.9% | -8.7% to +12.9% | 0 | 0 | -4.2% | 0 |
| FY18E $2.44 (2019-01-04 to 2019-01-25) | 4 | +17.7% | +12.4% to +19.8% | 0 | 0 | +7.7% | 4 |
| FY19E $4.04 (2019-02-01 to 2019-04-26) | 13 | +0.1% | -5.5% to +12.5% | 0 | 0 | -0.4% | 0 |
| FY19E $4.08 (2019-05-01 to 2019-07-26) | 13 | +2.0% | -1.6% to +8.2% | 0 | 0 | -2.2% | 0 |
| FY19E $3.83 (2019-07-31 to 2019-10-25) | 13 | +1.5% | -5.5% to +10.2% | 0 | 0 | -6.5% | 0 |
| FY19E $3.77 (2019-10-30 to 2019-12-27) | 9 | -4.1% | -8.7% to +12.9% | 0 | 0 | -8.4% | 0 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | +17.7% | +12.4% to +19.8% | 0 | 0 | +7.7% | 4 |
| latest print Q4 2018 (2019-02-01 to 2019-04-26) | 13 | +0.1% | -5.5% to +12.5% | 0 | 0 | -0.4% | 0 |
| latest print Q1 2019 (2019-05-01 to 2019-07-26) | 13 | +2.0% | -1.6% to +8.2% | 0 | 0 | -2.2% | 0 |
| latest print Q2 2019 (2019-07-31 to 2019-10-25) | 13 | +1.5% | -5.5% to +10.2% | 0 | 0 | -6.5% | 0 |
| latest print Q3 2019 (2019-10-30 to 2019-12-27) | 9 | -4.1% | -8.7% to +12.9% | 0 | 0 | -8.4% | 0 |
- 3-year (52 dates with one): 0 of 52 cleared, 9 beat SPY; range +7.1% to +40.5%
- 1-year total return -11.0% to 22.9%; 2-year excess over SPY -60.0 to -29.1 points
- worst drawdown within two years -27.9% to -27.9%

## 2020 (53 dates)
| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2020-01-03 to 2020-12-31) | 53 | +21.7% | -6.0% to +53.4% | 14 | 20 | +6.3% | 21 |
| FY19E $3.77 (2020-01-03 to 2020-01-31) | 5 | +2.2% | -6.0% to +5.3% | 0 | 0 | -11.0% | 0 |
| FY20E $4.64 (2020-02-06 to 2020-04-24) | 12 | +15.4% | +2.2% to +26.3% | 0 | 0 | +0.3% | 0 |
| FY20E $4.22 (2020-04-29 to 2020-07-24) | 13 | +28.2% | +20.8% to +37.0% | 3 | 5 | +7.7% | 6 |
| FY20E $4.66 (2020-07-31 to 2020-10-23) | 13 | +19.8% | +12.4% to +32.6% | 1 | 5 | +6.0% | 5 |
| FY20E $4.6 (2020-10-28 to 2020-12-31) | 10 | +47.5% | +33.5% to +53.4% | 10 | 10 | +13.4% | 10 |
| latest print Q3 2019 (2020-01-03 to 2020-01-31) | 5 | +2.2% | -6.0% to +5.3% | 0 | 0 | -11.0% | 0 |
| latest print Q4 2019 (2020-02-06 to 2020-04-24) | 12 | +15.4% | +2.2% to +26.3% | 0 | 0 | +0.3% | 0 |
| latest print Q1 2020 (2020-04-29 to 2020-07-24) | 13 | +28.2% | +20.8% to +37.0% | 3 | 5 | +7.7% | 6 |
| latest print Q2 2020 (2020-07-31 to 2020-10-23) | 13 | +19.8% | +12.4% to +32.6% | 1 | 5 | +6.0% | 5 |
| latest print Q3 2020 (2020-10-28 to 2020-12-31) | 10 | +47.5% | +33.5% to +53.4% | 10 | 10 | +13.4% | 10 |
- 3-year (53 dates with one): 21 of 53 cleared, 50 beat SPY; range +36.2% to +73.3%
- 1-year total return -9.4% to 22.6%; 2-year excess over SPY -75.6 to 46.3 points
- worst drawdown within two years -27.5% to -20.2%

## 2021 (52 dates)
| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2021-01-08 to 2021-12-31) | 52 | +50.0% | +23.2% to +70.2% | 50 | 52 | +34.1% | 52 |
| FY20E $4.6 (2021-01-08 to 2021-01-29) | 4 | +50.7% | +47.9% to +51.8% | 4 | 4 | +18.3% | 4 |
| FY21E $5.62 (2021-02-05 to 2021-04-23) | 12 | +60.9% | +48.2% to +66.4% | 12 | 12 | +32.6% | 12 |
| FY21E $5.15 (2021-04-30 to 2021-07-23) | 13 | +55.7% | +44.8% to +70.2% | 13 | 13 | +33.6% | 13 |
| FY21E $4.29 (2021-07-30 to 2021-10-22) | 13 | +46.6% | +33.5% to +57.9% | 13 | 13 | +37.6% | 13 |
| FY21E $4.74 (2021-10-29 to 2021-12-31) | 10 | +46.5% | +23.2% to +50.7% | 8 | 10 | +41.2% | 10 |
| latest print Q3 2020 (2021-01-08 to 2021-01-29) | 4 | +50.7% | +47.9% to +51.8% | 4 | 4 | +18.3% | 4 |
| latest print Q4 2020 (2021-02-05 to 2021-04-23) | 12 | +60.9% | +48.2% to +66.4% | 12 | 12 | +32.6% | 12 |
| latest print Q1 2021 (2021-04-30 to 2021-07-23) | 13 | +55.7% | +44.8% to +70.2% | 13 | 13 | +33.6% | 13 |
| latest print Q2 2021 (2021-07-30 to 2021-10-22) | 13 | +46.6% | +33.5% to +57.9% | 13 | 13 | +37.6% | 13 |
| latest print Q3 2021 (2021-10-29 to 2021-12-31) | 10 | +46.5% | +23.2% to +50.7% | 8 | 10 | +41.2% | 10 |
- 3-year (52 dates with one): 39 of 52 cleared, 50 beat SPY; range +27.8% to +98.0%
- 1-year total return 4.6% to 53.8%; 2-year excess over SPY 30.5 to 67.6 points
- worst drawdown within two years -20.2% to -15.2%

## Across the range

- **Calls held on 118 of 209 dates:** CHEAP 90 of 170, RICH 17 of 23, FAIR 11 of 16. Scenario landing after two years: BASE 114, BEAR 90,
  BULL 5.
- **CHEAP failed through 2019** (0 of 48 held): the 2019 dates priced FY2019E at 18-24x against a window of 2018-2019 days only (median 23-27x) (the frozen rule
  that 2017, distorted, takes the years before it), and the stock returned -8.7% to +12.9% over two years while SPY rose. A hypothesis,
  not an input: a window of one or two years is a thin reference, and the classes there rest on it (a five-year window moved 24 classes in
  the build, all in 2018; keeping 2017 moved 17).
- **CHEAP held on every 2021 date** (52 of 52, +23% to +70% over two years) and on all 17 CHEAP dates of February-May 2018 (+32% to +63%);
  2020's CHEAP dates split (21 of 53), with the late-2020 dates (FY20E $4.60) holding and the early ones not.
- **RICH in January 2018 missed** (0 of 4: +45% to +68% over two years): FY17E at the Q3 2017 midpoint against the 2011-2017 window; the
  later RICH dates of late 2018 and January 2019 held (17 of 19 RICH in all after January 2018).
- The 2021 continuing-operations guides and the Organon distribution moved no class in the build; the 2021 dates' results say nothing
  about those readings in particular.

# MRK 2022-2026 findings (hindsight)

Patterns seen in `outcome.json` for the 259 MRK weekly dates from 2022-01-07 to 2026-12-18 (Merck & Co., Inc., NYSE: MRK). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time
build, validation outputs, README section and firewall result were committed and pushed (5668839903, 38796a735a), on 2026-12-22; the 2008-2021
findings above were first opened then. The 155 dates to 2024-12-20 have a 2-year horizon, the 52 from 2024-12-27 to 2025-12-19 a 1-year
horizon only, and the 52 after none. Dividends are in the total returns; the 15%/yr hurdle is +32.2% over two years; "Call held" is
`call_check_2y` (CHEAP should clear the hurdle or beat SPY, RICH should miss the hurdle and lag it). Yahoo books no split, distribution
or special dividend for MRK in this range (only the regular quarterly dividends, $0.69 to $0.88, the last factor being the 2021 Organon
distribution), so `retro_tool.py outcome` double-counts nothing and no correction is applied. Tables from
`retro/generators/mrk/findings_tables.py 2022,2023,2024,2025,2026`.

## 2022 (52 dates)
| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-11-11) | 45 | +49.3% | +8.7% to +77.2% | 37 | 30 | +32.0% | 38 |
| class RICH, legacy tier ACCUMULATE (2022-11-18 to 2022-11-25) | 2 | -0.3% | -1.6% to -0.3% | 0 | 0 | +14.1% | 2 |
| class RICH, legacy tier WATCHLIST (2022-12-02 to 2022-12-30) | 5 | -3.1% | -5.9% to +0.9% | 0 | 0 | +8.0% | 5 |
| FY21E $4.74 (2022-01-07 to 2022-01-28) | 4 | +55.9% | +52.9% to +56.5% | 4 | 4 | +34.9% | 4 |
| FY22E $5.83 (2022-02-04 to 2022-04-22) | 12 | +64.2% | +51.0% to +77.2% | 12 | 12 | +40.7% | 12 |
| FY22E $5.96 (2022-04-29 to 2022-07-22) | 13 | +49.1% | +41.2% to +57.7% | 13 | 10 | +25.7% | 13 |
| FY22E $5.94 (2022-07-29 to 2022-10-21) | 13 | +36.9% | +17.4% to +49.7% | 8 | 4 | +34.3% | 9 |
| FY22E $5.71 (2022-10-28 to 2022-12-30) | 10 | -0.3% | -5.9% to +9.4% | 0 | 0 | +10.5% | 7 |
| latest print Q3 2021 (2022-01-07 to 2022-01-28) | 4 | +55.9% | +52.9% to +56.5% | 4 | 4 | +34.9% | 4 |
| latest print Q4 2021 (2022-02-04 to 2022-04-22) | 12 | +64.2% | +51.0% to +77.2% | 12 | 12 | +40.7% | 12 |
| latest print Q1 2022 (2022-04-29 to 2022-07-22) | 13 | +49.1% | +41.2% to +57.7% | 13 | 10 | +25.7% | 13 |
| latest print Q2 2022 (2022-07-29 to 2022-10-21) | 13 | +36.9% | +17.4% to +49.7% | 8 | 4 | +34.3% | 9 |
| latest print Q3 2022 (2022-10-28 to 2022-12-30) | 10 | -0.3% | -5.9% to +9.4% | 0 | 0 | +10.5% | 7 |
- 3-year (52 dates with one): 0 of 52 cleared, 3 beat SPY; range -7.0% to +36.9%
- 1-year total return -3.3% to 47.7%; 2-year excess over SPY -64.6 to 58.2 points
- worst drawdown within two years -27.6% to -15.4%

## 2023 (52 dates)
| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2023-01-06 to 2023-05-19) | 9 | -24.4% | -27.8% to -4.6% | 0 | 0 | -5.9% | 9 |
| class CHEAP, legacy tier ACCUMULATE (2023-01-27 to 2023-01-27) | 1 | -1.3% | -1.3% to -1.3% | 0 | 0 | +11.2% | 0 |
| class RICH, legacy tier BUY (2023-02-03 to 2023-09-22) | 17 | -17.2% | -22.5% to +2.8% | 0 | 0 | -10.2% | 17 |
| class RICH, legacy tier ACCUMULATE (2023-02-10 to 2023-06-30) | 11 | -22.0% | -26.8% to -5.9% | 0 | 0 | -1.7% | 11 |
| class CHEAP, legacy tier BUY (2023-09-29 to 2023-12-15) | 12 | -8.2% | -17.5% to +4.8% | 0 | 0 | -14.5% | 0 |
| class FAIR, legacy tier BUY (2023-12-22 to 2023-12-29) | 2 | +3.7% | +3.2% to +3.7% | 0 | 0 | -19.1% | 0 |
| FY22E $5.71 (2023-01-06 to 2023-01-27) | 4 | -4.6% | -7.9% to -1.3% | 0 | 0 | +7.0% | 3 |
| FY23E $5.93 (2023-02-03 to 2023-04-21) | 12 | -10.3% | -27.2% to +2.8% | 0 | 0 | +5.2% | 12 |
| FY23E $5.91 (2023-04-28 to 2023-12-29) | 36 | -17.2% | -27.8% to +4.8% | 0 | 0 | -14.0% | 22 |
| latest print Q3 2022 (2023-01-06 to 2023-01-27) | 4 | -4.6% | -7.9% to -1.3% | 0 | 0 | +7.0% | 3 |
| latest print Q4 2022 (2023-02-03 to 2023-04-21) | 12 | -10.3% | -27.2% to +2.8% | 0 | 0 | +5.2% | 12 |
| latest print Q1 2023 (2023-04-28 to 2023-07-28) | 14 | -22.8% | -27.8% to -15.1% | 0 | 0 | -9.3% | 14 |
| latest print Q2 2023 (2023-08-02 to 2023-10-20) | 12 | -17.2% | -19.7% to -8.4% | 0 | 0 | -14.3% | 8 |
| latest print Q3 2023 (2023-10-27 to 2023-12-29) | 10 | +1.5% | -14.1% to +4.8% | 0 | 0 | -15.3% | 0 |
- 3-year (50 dates with one): 3 of 52 cleared, 0 beat SPY; range +3.0% to +55.6%
- 1-year total return -6.1% to 26.8%; 2-year excess over SPY -78.6 to -44.1 points
- worst drawdown within two years -44.7% to -27.6%

## 2024 (51 dates)
| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2024-01-05 to 2024-01-12) | 2 | -2.6% | -2.9% to -2.6% | 0 | 0 | -25.5% | 2 |
| class RICH, legacy tier WATCHLIST (2024-01-19 to 2024-07-26) | 4 | +6.6% | -5.8% to +9.9% | 0 | 0 | -17.2% | 4 |
| class RICH, legacy tier AVOID (2024-02-02 to 2024-07-12) | 24 | -0.5% | -10.2% to +9.2% | 0 | 0 | -25.4% | 24 |
| class FAIR, legacy tier ACCUMULATE (2024-07-31 to 2024-09-20) | 7 | +30.8% | +18.0% to +36.5% | 2 | 0 | -6.4% | 5 |
| class FAIR, legacy tier BUY (2024-08-16 to 2024-09-27) | 2 | +36.7% | +25.3% to +36.7% | 1 | 0 | +1.6% | 1 |
| class CHEAP, legacy tier BUY (2024-10-04 to 2024-12-20) | 12 | +45.6% | +37.5% to +60.3% | 12 | 12 | +22.2% | 12 |
| FY23E $5.91 (2024-01-05 to 2024-01-26) | 4 | -2.9% | -5.8% to -2.6% | 0 | 0 | -26.2% | 4 |
| FY24E $5.71 (2024-02-02 to 2024-12-20) | 47 | +7.6% | -10.2% to +60.3% | 15 | 12 | -17.9% | 44 |
| latest print Q3 2023 (2024-01-05 to 2024-01-26) | 4 | -2.9% | -5.8% to -2.6% | 0 | 0 | -26.2% | 4 |
| latest print Q4 2023 (2024-02-02 to 2024-04-19) | 12 | -0.2% | -5.3% to +2.6% | 0 | 0 | -27.4% | 12 |
| latest print Q1 2024 (2024-04-26 to 2024-07-26) | 14 | -0.5% | -10.2% to +9.9% | 0 | 0 | -22.6% | 14 |
| latest print Q2 2024 (2024-07-31 to 2024-10-25) | 13 | +33.1% | +18.0% to +46.1% | 7 | 4 | -2.6% | 10 |
| latest print Q3 2024 (2024-11-01 to 2024-12-20) | 8 | +46.7% | +41.5% to +60.3% | 8 | 8 | +24.4% | 8 |
- 3-year: none yet
- 1-year total return -39.6% to 6.4%; 2-year excess over SPY -53.8 to 29.0 points
- worst drawdown within two years -44.7% to -27.3%

## Across the range

- **Calls held on 130 of the 155 dates with a 2-year horizon:** RICH 74 of 74, CHEAP 50 of 70, FAIR 6 of 11. Scenario landing after two
  years: BASE 65, BEAR 48, BULL 41, XBULL 1.
- **CHEAP held on 38 of the 45 dates of 2022** (+8.7% to +77.2% over two years), when the window held only 2021 onward (the frozen rule
  that 2020, distorted on continuing operations, takes the years before it) and the FY2022 GAAP midpoints sat at 13-16x; and on all 12
  CHEAP dates of October-December 2024 (+37.5% to +60.3%), on FY22's $5.71 standing for FY2024 under the non-GAAP-only outlook.
- **RICH held on every date** (74 of 74), from late 2022 through mid-2024 (-27.8% to +9.9% over two years), as the stock lagged SPY.
- **CHEAP failed on all 12 dates of 2023-09-29 to 2023-12-15** (-17.5% to +4.8%): FY23E there was the Q1 2023 GAAP midpoint ($5.91), left
  standing beside the non-GAAP-only outlooks that carried the Prometheus charge (the UNH, MMM and PCG reading; read as a withdrawal it moved
  6 classes in the build, 5 of them these dates to FAIR). A hypothesis, not an input.
- **2025-2026 have no 2-year horizon yet.** The 41 CHEAP dates of 2025 (FY24's $6.74 at 11-14x against a window of 2024 onward) show 1-year
  returns of +25.7% to +93.7% where one exists; RICH from 2025-11-21 has 5 dates with a 1-year return (+37.9% to +48.4%). Too early to read.
- The batch's deciding call (2020 distorted on continuing operations, 85 classes kept) moved its classes in 2022-11-18 to 2024-09-27, all
  RICH or FAIR to CHEAP; those RICH dates held. Whether the thin 2021-2024 window is a good reference is a question these labels cannot
  settle, as both readings rest on short windows built by the frozen rules.
