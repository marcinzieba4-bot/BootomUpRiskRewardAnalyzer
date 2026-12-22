# JNJ retrospective findings (hindsight)

Patterns seen in `outcome.json` for the JNJ weekly dates: 105 from 2008-01-04 to 2009-12-31, all Johnson & Johnson (NYSE: JNJ). They
are **labels and hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's (the ABBV, DHR,
ABT, MRK and BSX batches built at the same time are separate). The batch was scored only after its point-in-time build, validation
outputs, README section and firewall result were committed and pushed (bb5feb65bb, 383377c542, 8453497c8b, c8f7a7bd06), on 2026-12-21.
The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today DURABLE, risk 1) was first
seen there, after every model had been built, validated and committed. Every date has its 6-month, 1-, 2- and 3-year horizons, with the
dividends paid in each. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat
the benchmark (SPY). The tables come from `retro/generators/jnj/findings_tables.py 2008,2009`.
## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-31) | 53 | +3.9% | -13.0% to +20.3% | 0 | 32 | -7.1% | 32 |
| FY07E $3.73 (2008-01-04 to 2008-01-18) | 3 | +3.0% | +0.1% to +3.9% | 0 | 3 | -12.5% | 3 |
| FY08E $3.63 (2008-01-23 to 2008-12-31) | 50 | +4.5% | -13.0% to +20.3% | 0 | 29 | -6.6% | 29 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | +3.0% | +0.1% to +3.9% | 0 | 3 | -12.5% | 3 |
| latest print Q4 2007 (2008-01-23 to 2008-04-11) | 12 | +6.2% | +4.2% to +10.3% | 0 | 12 | -7.1% | 12 |
| latest print Q1 2008 (2008-04-16 to 2008-07-11) | 13 | -1.6% | -6.8% to +4.7% | 0 | 13 | -6.6% | 13 |
| latest print Q2 2008 (2008-07-16 to 2008-10-10) | 13 | -9.4% | -13.0% to +20.3% | 0 | 4 | -11.6% | 4 |
| latest print Q3 2008 (2008-10-15 to 2008-12-31) | 12 | +13.2% | +10.3% to +15.4% | 0 | 0 | +5.8% | 0 |
3y (53 dates with one): 0 of 53 cleared, 25 beat SPY; range -6.1% to +26.4%

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-12-31) | 52 | +15.3% | +4.4% to +35.9% | 3 | 0 | +7.3% | 3 |
| FY08E $3.63 (2009-01-09 to 2009-01-16) | 2 | +15.9% | +12.9% to +15.9% | 0 | 0 | +8.1% | 0 |
| FY09E $4.57 (2009-01-21 to 2009-12-31) | 50 | +15.3% | +4.4% to +35.9% | 3 | 0 | +7.3% | 3 |
| latest print Q3 2008 (2009-01-09 to 2009-01-16) | 2 | +15.9% | +12.9% to +15.9% | 0 | 0 | +8.1% | 0 |
| latest print Q4 2008 (2009-01-21 to 2009-04-09) | 12 | +21.3% | +10.9% to +35.9% | 1 | 0 | +17.6% | 1 |
| latest print Q1 2009 (2009-04-15 to 2009-07-10) | 13 | +26.2% | +22.4% to +33.9% | 2 | 0 | +10.8% | 2 |
| latest print Q2 2009 (2009-07-15 to 2009-10-09) | 13 | +13.3% | +8.7% to +21.5% | 0 | 0 | +4.5% | 0 |
| latest print Q3 2009 (2009-10-14 to 2009-12-31) | 12 | +8.7% | +4.4% to +18.3% | 0 | 0 | +1.7% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +18.4% to +47.5%

## What the labels suggest (hypotheses only)

- **Every date was CHEAP and BUY; the call held on 35 of 105** (32 of 2008's 53, 3 of 2009's 52), almost always by beating SPY rather
  than by clearing the hurdle: no 2008 date and 3 of 2009's cleared +32.2% over two years. The two-year total return ran -13.0% to +20.3%
  from 2008 dates (median +3.9%) and +4.4% to +35.9% from 2009 dates (median +15.3%), with a maximum drawdown within the two years of
  -23% to -36% from 2008 dates and -14% to -21% from 2009 dates.
- **The class said cheap against a window that held 1998-2001's multiples.** The price was 15-20x the last full year's GAAP EPS in 2008
  and 10.5-16x in 2009, the 0th-35th percentile of a ten-year window whose median fell from 24.5x to 19.8x. The stock did not re-rate
  toward that median within two years: the m12-24 average price was below the entry price on most 2008 dates (median -7.1%) and only
  modestly above it from 2009 (median +7.3%). That is a hypothesis about long windows over a de-rating decade; the five-year window
  tested before any outcome moved 14 of these dates to RICH or FAIR. Never a rule to fold back.
- **The 2008 calls "held" by losing less than the market:** the 32 held 2008 dates (2008-01-04 to 2008-08-29) returned -13.0% to
  +10.3% over two years while SPY fell more; from September 2008 the market's later rebound outran JNJ, and none of the 12 dates after
  the Q3 2008 print held (+10% to +15% against SPY's larger rebound).
- **The 2009 calls missed against SPY on every date** (2y excess -1 to -63 points): JNJ, at 10.5-16x, rose +4% to +36% while the market
  rebounded from its March 2009 low. The three held (2009-03-06 at $47.97, 2009-04-24 and 2009-05-01 at $50.92 and $52.59: +32.8%
  to +35.9%) are the dates nearest the low.
- **Scenario landing: BEAR on all 105 dates.** The two-year price landed nearest the BEAR scenario (the 10th-percentile P/E on BEAR
  EPS) everywhere: the multiples stayed at the bottom of the decade's range while EPS grew, so the scenario prices above it (the
  decade's median and higher P/Es) did not arrive within two years.
- **The kind held:** DURABLE then (no 10-K called the business cyclical), DURABLE in today's profile, at a lower risk (1). Label only.

## 2010-2013 (209 dates, 2010-01-08 to 2013-12-31)

Hindsight labels for the 2010-2013 batch, scored on 2026-12-22 only after its set-up, build, validation outputs, README section
("JNJ 2010-2013") and firewall result were committed and pushed (a4970f39c5, a07753fafd, 94d3dd9735, e801c1e17c, 37210a4cda). This
file, the 2008-2009 outcomes and `SERIES.md` were first opened after that. Every date has its 6-month, 1-, 2- and 3-year horizons.
CHEAP's "call held" is clearing the hurdle or beating SPY; RICH's is the reverse (missing the hurdle or trailing SPY). Tables from
`retro/generators/jnj/findings_tables.py 2010,2011,2012,2013`.

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +16.6% | +4.2% to +28.0% | 0 | 4 | +5.2% | 4 |
| FY09E $4.57 (2010-01-08 to 2010-01-22) | 3 | +7.8% | +7.8% to +10.2% | 0 | 0 | -1.0% | 0 |
| FY10E $4.4 (2010-01-27 to 2010-12-31) | 49 | +17.1% | +4.2% to +28.0% | 0 | 4 | +6.0% | 4 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +7.8% | +7.8% to +10.2% | 0 | 0 | -1.0% | 0 |
| latest print Q4 2009 (2010-01-27 to 2010-04-16) | 12 | +8.3% | +5.2% to +11.7% | 0 | 0 | +0.2% | 0 |
| latest print Q1 2010 (2010-04-21 to 2010-07-16) | 13 | +15.0% | +4.2% to +22.7% | 0 | 0 | +8.6% | 0 |
| latest print Q2 2010 (2010-07-21 to 2010-10-15) | 13 | +22.2% | +15.1% to +28.0% | 0 | 0 | +8.6% | 0 |
| latest print Q3 2010 (2010-10-20 to 2010-12-31) | 11 | +18.8% | +15.7% to +21.5% | 0 | 4 | +6.3% | 4 |
3y (52 dates with one): 32 of 52 cleared, 26 beat SPY; range +21.7% to +73.7%

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | +43.1% | +21.5% to +64.2% | 46 | 42 | +17.5% | 52 |
| FY10E $4.4 (2011-01-07 to 2011-01-21) | 3 | +23.4% | +21.5% to +24.3% | 0 | 3 | +7.4% | 3 |
| FY11E $4.78 (2011-01-26 to 2011-12-30) | 49 | +43.8% | +29.5% to +64.2% | 46 | 39 | +17.5% | 49 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +23.4% | +21.5% to +24.3% | 0 | 3 | +7.4% | 3 |
| latest print Q4 2010 (2011-01-26 to 2011-04-15) | 12 | +39.3% | +29.5% to +45.7% | 9 | 12 | +15.2% | 12 |
| latest print Q1 2011 (2011-04-20 to 2011-07-15) | 13 | +37.2% | +35.5% to +41.2% | 13 | 13 | +10.8% | 13 |
| latest print Q2 2011 (2011-07-20 to 2011-10-14) | 13 | +46.3% | +42.5% to +57.2% | 13 | 6 | +23.0% | 13 |
| latest print Q3 2011 (2011-10-19 to 2011-12-30) | 11 | +52.7% | +47.0% to +64.2% | 11 | 8 | +30.1% | 11 |
3y (52 dates with one): 52 of 52 cleared, 43 beat SPY; range +54.3% to +86.8%

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-01-20) | 3 | +52.5% | +50.1% to +53.3% | 3 | 3 | +32.7% | 3 |
| class RICH, legacy tier AVOID (2012-01-25 to 2012-12-28) | 49 | +60.3% | +39.8% to +72.6% | 49 | 49 | +40.4% | 0 |
| FY11E $4.78 (2012-01-06 to 2012-01-20) | 3 | +52.5% | +50.1% to +53.3% | 3 | 3 | +32.7% | 3 |
| FY12E $3.49 (2012-01-25 to 2012-12-28) | 49 | +60.3% | +39.8% to +72.6% | 49 | 49 | +40.4% | 0 |
| latest print Q3 2011 (2012-01-06 to 2012-01-20) | 3 | +52.5% | +50.1% to +53.3% | 3 | 3 | +32.7% | 3 |
| latest print Q4 2011 (2012-01-25 to 2012-04-13) | 12 | +50.4% | +39.8% to +60.5% | 12 | 12 | +37.0% | 0 |
| latest print Q1 2012 (2012-04-18 to 2012-07-13) | 13 | +64.5% | +60.7% to +72.6% | 13 | 13 | +41.0% | 0 |
| latest print Q2 2012 (2012-07-18 to 2012-10-12) | 13 | +58.5% | +52.0% to +64.0% | 13 | 13 | +40.7% | 0 |
| latest print Q3 2012 (2012-10-17 to 2012-12-28) | 11 | +59.4% | +46.4% to +63.9% | 11 | 11 | +41.9% | 0 |
3y (52 dates with one): 45 of 52 cleared, 39 beat SPY; range +44.4% to +75.7%

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 53 | +19.5% | +10.4% to +53.6% | 12 | 9 | +17.1% | 38 |
| FY12E $3.49 (2013-01-04 to 2013-01-18) | 3 | +52.4% | +49.4% to +53.6% | 3 | 3 | +39.8% | 0 |
| FY13E $3.86 (2013-01-23 to 2013-12-31) | 50 | +18.5% | +10.4% to +47.6% | 9 | 6 | +16.9% | 38 |
| latest print Q3 2012 (2013-01-04 to 2013-01-18) | 3 | +52.4% | +49.4% to +53.6% | 3 | 3 | +39.8% | 0 |
| latest print Q4 2012 (2013-01-23 to 2013-04-12) | 12 | +37.8% | +28.1% to +47.6% | 9 | 3 | +33.6% | 3 |
| latest print Q1 2013 (2013-04-17 to 2013-07-12) | 13 | +23.1% | +16.7% to +26.7% | 0 | 0 | +20.2% | 13 |
| latest print Q2 2013 (2013-07-17 to 2013-10-11) | 13 | +12.9% | +10.4% to +17.2% | 0 | 0 | +14.5% | 13 |
| latest print Q3 2013 (2013-10-16 to 2013-12-31) | 12 | +15.0% | +11.8% to +19.5% | 0 | 3 | +8.0% | 9 |
3y (53 dates with one): 0 of 53 cleared, 49 beat SPY; range +27.7% to +52.0%

### What the labels suggest (hypotheses only)

- **CHEAP on the 107 dates to 2012-01-20 held on 59** (4 of 2010's 52, all 52 of 2011's, all 3 of January 2012's). The 2010 dates
  returned +4.2% to +28.0% over two years (median +16.6%) but trailed SPY on 48 of 52 and cleared the hurdle on none; the 2011 dates
  returned +21.5% to +64.2% (median +43.1%), 46 of 52 clearing +32.2%. Three-year returns from 2010 dates (+21.7% to +73.7%) cleared on
  32 of 52. The m12-24 average price was above the entry price on most dates (median +5.2% for 2010, +17.5% for 2011).
- **RICH on the 102 dates from the Q4 2011 print held on 38, all in 2013 from the Q4 2012 print.** The class turned on FY2011's GAAP
  $3.49 (with $4.2 billion of special items) and the BEAR of 2011's -27.0%/yr it set; the 2012 dates (49, at 17.7-20.3x FY11's $3.49)
  then returned +39.8% to +72.6% over two years, every one clearing the hurdle and beating SPY, landing at BULL or XBULL. The 2013 dates
  returned +10.4% to +53.6% (median +19.5%), 12 clearing the hurdle; from the Q1 2013 print on, the price (19-25x FY12's $3.86) did not
  clear it within two years. The call that flips these dates is the 2008 reading of the guides excluding special items (88 classes, all
  2012-2013, measured before any outcome); never a reason to revise it in hindsight.
- **Scenario landing:** BEAR on 41 of 2010's dates, BASE on the rest of 2010-2011 and January 2012, BULL or XBULL on every RICH date of
  2012-2013. The multiple rose from 12-15x to 18-25x the standing GAAP EPS over the range, the reverse of 2008-2009's de-rating.
- **The kind held:** DURABLE then (no 10-K called the business cyclical), DURABLE in today's profile at risk 1. Label only.

## 2014-2017 (208 dates, 2014-01-10 to 2017-12-29)

Hindsight labels for the 2014-2017 batch, scored on 2026-12-22 only after its set-up, build, validation outputs, README section
("JNJ 2014-2017") and firewall result were committed and pushed (de2882116c, e8f110278d, 4c9d375dc3, 7431399d3d, a41c61b90e). This
file, the 2008-2013 outcomes and `SERIES.md` were first opened after that. Every date has its 6-month, 1-, 2- and 3-year horizons.
RICH's "call held" is missing the 15%/yr hurdle or trailing SPY. Tables from `retro/generators/jnj/findings_tables.py
2014,2015,2016,2017`.

### 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 51 | +18.0% | +8.0% to +31.4% | 0 | 48 | +3.7% | 3 |
| FY13E $3.86 (2014-01-10 to 2014-01-17) | 2 | +9.6% | +8.0% to +9.6% | 0 | 2 | +5.2% | 0 |
| FY14E $4.81 (2014-01-22 to 2014-12-26) | 49 | +18.4% | +8.6% to +31.4% | 0 | 46 | +3.7% | 3 |
| latest print Q3 2013 (2014-01-10 to 2014-01-17) | 2 | +9.6% | +8.0% to +9.6% | 0 | 2 | +5.2% | 0 |
| latest print Q4 2013 (2014-01-22 to 2014-04-11) | 12 | +18.5% | +8.6% to +24.5% | 0 | 12 | +7.3% | 0 |
| latest print Q1 2014 (2014-04-16 to 2014-07-11) | 13 | +18.4% | +16.3% to +22.6% | 0 | 13 | +0.5% | 0 |
| latest print Q2 2014 (2014-07-16 to 2014-10-10) | 13 | +21.4% | +14.5% to +31.4% | 0 | 13 | +3.7% | 0 |
| latest print Q3 2014 (2014-10-15 to 2014-12-26) | 11 | +13.4% | +8.8% to +25.8% | 0 | 8 | +4.2% | 3 |
3y (51 dates with one): 0 of 51 cleared, 46 beat SPY; range +30.2% to +48.4%

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +40.1% | +16.0% to +51.8% | 33 | 52 | +21.4% | 1 |
| FY14E $4.81 (2015-01-02 to 2015-01-16) | 3 | +16.1% | +16.0% to +16.6% | 0 | 2 | +8.7% | 1 |
| FY15E $5.7 (2015-01-21 to 2015-12-31) | 50 | +40.5% | +18.0% to +51.8% | 33 | 50 | +22.0% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-01-16) | 3 | +16.1% | +16.0% to +16.6% | 0 | 2 | +8.7% | 1 |
| latest print Q4 2014 (2015-01-21 to 2015-04-10) | 12 | +27.9% | +18.0% to +33.9% | 1 | 12 | +15.5% | 0 |
| latest print Q1 2015 (2015-04-15 to 2015-07-10) | 13 | +33.0% | +27.6% to +43.1% | 7 | 13 | +19.3% | 0 |
| latest print Q2 2015 (2015-07-15 to 2015-10-09) | 13 | +45.4% | +37.9% to +51.8% | 13 | 13 | +28.8% | 0 |
| latest print Q3 2015 (2015-10-14 to 2015-12-31) | 12 | +44.9% | +40.1% to +51.1% | 12 | 12 | +24.7% | 0 |
3y (53 dates with one): 9 of 53 cleared, 35 beat SPY; range +28.1% to +63.2%

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +22.3% | +5.5% to +59.8% | 9 | 10 | +16.2% | 38 |
| FY15E $5.7 (2016-01-08 to 2016-01-22) | 3 | +56.9% | +51.1% to +59.8% | 3 | 3 | +34.8% | 0 |
| FY16E $5.48 (2016-01-27 to 2016-12-30) | 49 | +21.6% | +5.5% to +48.6% | 6 | 7 | +15.5% | 38 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +56.9% | +51.1% to +59.8% | 3 | 3 | +34.8% | 0 |
| latest print Q4 2015 (2016-01-27 to 2016-04-15) | 12 | +30.5% | +21.6% to +48.6% | 4 | 0 | +25.2% | 8 |
| latest print Q1 2016 (2016-04-20 to 2016-07-15) | 13 | +12.0% | +5.5% to +20.3% | 0 | 0 | +16.6% | 13 |
| latest print Q2 2016 (2016-07-20 to 2016-10-14) | 13 | +19.1% | +5.9% to +25.9% | 0 | 0 | +11.2% | 13 |
| latest print Q3 2016 (2016-10-19 to 2016-12-30) | 11 | +28.1% | +16.4% to +37.3% | 2 | 7 | +15.5% | 4 |
3y (52 dates with one): 0 of 52 cleared, 1 beat SPY; range +12.4% to +43.7%

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +9.5% | -4.4% to +24.1% | 0 | 3 | +3.7% | 49 |
| FY16E $5.48 (2017-01-06 to 2017-01-20) | 3 | +19.2% | +15.8% to +20.5% | 0 | 2 | +15.6% | 1 |
| FY17E $5.93 (2017-01-25 to 2017-12-29) | 49 | +9.3% | -4.4% to +24.1% | 0 | 1 | +3.4% | 48 |
| latest print Q3 2016 (2017-01-06 to 2017-01-20) | 3 | +19.2% | +15.8% to +20.5% | 0 | 2 | +15.6% | 1 |
| latest print Q4 2016 (2017-01-25 to 2017-04-13) | 12 | +17.4% | +12.9% to +24.1% | 0 | 1 | +6.7% | 11 |
| latest print Q1 2017 (2017-04-19 to 2017-07-14) | 13 | +11.4% | +6.3% to +20.6% | 0 | 0 | +3.7% | 13 |
| latest print Q2 2017 (2017-07-19 to 2017-10-13) | 13 | +3.7% | +1.5% to +5.7% | 0 | 0 | +3.2% | 13 |
| latest print Q3 2017 (2017-10-18 to 2017-12-29) | 11 | +3.4% | -4.4% to +9.5% | 0 | 0 | -3.6% | 11 |
3y (52 dates with one): 0 of 52 cleared, 5 beat SPY; range +3.6% to +41.5%

### What the labels suggest (hypotheses only)

- **RICH on all 208 dates held on 91** (3 of 2014's 51, 1 of 2015's 53, 38 of 2016's 52, 49 of 2017's 52). Every date returned more
  than zero over two years but three of October and November 2017 (2017-10-18, 2017-10-27, 2017-11-03: -4.4% to -1.2%); the class missed when the stock beat SPY, which it did on 48
  of 2014's dates and 52 of 2015's, and held when it trailed SPY, from the Q4 2015 print on. No 2014 date cleared the 32.2% two-year
  hurdle; 33 of 2015's did (the dates of mid-2015 to year end, at 16-18x FY14's $5.70, returning +37.9% to +51.8%).
- **What the class rests on.** BEAR stays 2011's -27.0%/yr on every date, and the price sat at or above the window's median P/E most of
  the time, so no tested encoding moved more than 2 classes (the guides as fields, two dates of early 2014). The labels do not
  separate the years by any input of the range: the 2015 dates, near the median multiple, did best; the 2017 dates, at its 89th-100th
  percentile, did worst. Never a reason to revise a rule in hindsight.
- **Scenario landing:** BULL on 159 dates, XBULL on 48 (July-October 2014, October 2015 to April 2016 and July-December 2016), BASE on 1; no
  date landed at BEAR.
- **The kind held:** DURABLE then (no 10-K called the business cyclical), DURABLE in today's profile at risk 1. Label only.


## 2018-2021 (209 dates, 2018-01-05 to 2021-12-31)

Hindsight labels for the 2018-2021 batch, scored on 2026-12-22 only after its set-up, build, validation outputs, README section
("JNJ 2018-2021"), controls and firewall result were committed and pushed (edf92b5e08, 554e62b5dd, 892f7910d1, 7f85a8a339,
423a02b208). This file, the 2008-2017 outcomes and `SERIES.md` were first opened after that. Every date has its 6-month, 1-, 2- and
3-year horizons. RICH's "call held" is missing the 15%/yr hurdle or trailing SPY. Tables from `retro/generators/jnj/findings_tables.py
2018,2019,2020,2021`.

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +17.4% | -5.2% to +27.6% | 0 | 20 | +5.7% | 32 |
| FY17E $5.93 (2018-01-05 to 2018-01-19) | 3 | +6.2% | +4.5% to +7.0% | 0 | 0 | -7.1% | 3 |
| FY18E $5.93 (2018-01-24 to 2018-12-28) | 49 | +17.6% | -5.2% to +27.6% | 0 | 20 | +5.9% | 29 |
| latest print Q3 2017 (2018-01-05 to 2018-01-19) | 3 | +6.2% | +4.5% to +7.0% | 0 | 0 | -7.1% | 3 |
| latest print Q4 2017 (2018-01-24 to 2018-04-13) | 12 | +13.4% | -5.2% to +22.9% | 0 | 6 | +4.8% | 6 |
| latest print Q1 2018 (2018-04-18 to 2018-07-13) | 13 | +24.4% | +19.7% to +27.6% | 0 | 13 | +11.1% | 0 |
| latest print Q2 2018 (2018-07-18 to 2018-10-12) | 13 | +17.4% | +6.9% to +22.7% | 0 | 1 | +4.4% | 12 |
| latest print Q3 2018 (2018-10-17 to 2018-12-28) | 11 | +8.5% | +3.8% to +26.4% | 0 | 0 | +2.5% | 11 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +14.3% to +49.6%

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +27.8% | +19.7% to +46.1% | 13 | 0 | +13.8% | 39 |
| FY18E $5.93 (2019-01-04 to 2019-01-18) | 3 | +28.6% | +28.5% to +28.8% | 0 | 0 | +12.6% | 3 |
| FY19E $5.61 (2019-01-23 to 2019-12-27) | 49 | +27.0% | +19.7% to +46.1% | 13 | 0 | +13.8% | 36 |
| latest print Q3 2018 (2019-01-04 to 2019-01-18) | 3 | +28.6% | +28.5% to +28.8% | 0 | 0 | +12.6% | 3 |
| latest print Q4 2018 (2019-01-23 to 2019-04-12) | 12 | +24.9% | +19.7% to +33.0% | 1 | 0 | +9.2% | 11 |
| latest print Q1 2019 (2019-04-17 to 2019-07-12) | 13 | +24.7% | +20.9% to +35.1% | 1 | 0 | +10.4% | 12 |
| latest print Q2 2019 (2019-07-17 to 2019-10-11) | 13 | +37.5% | +25.2% to +46.1% | 10 | 0 | +22.1% | 3 |
| latest print Q3 2019 (2019-10-16 to 2019-12-27) | 11 | +24.9% | +20.4% to +34.1% | 1 | 0 | +19.4% | 10 |
3y (52 dates with one): 0 of 52 cleared, 19 beat SPY; range +27.3% to +47.4%

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 53 | +23.7% | +11.8% to +52.7% | 8 | 20 | +15.0% | 28 |
| FY19E $5.61 (2020-01-03 to 2020-01-17) | 3 | +24.6% | +18.0% to +25.0% | 0 | 0 | +14.3% | 3 |
| FY20E $5.63 (2020-01-23 to 2020-12-31) | 50 | +23.7% | +11.8% to +52.7% | 8 | 20 | +15.2% | 25 |
| latest print Q3 2019 (2020-01-03 to 2020-01-17) | 3 | +24.6% | +18.0% to +25.0% | 0 | 0 | +14.3% | 3 |
| latest print Q4 2019 (2020-01-23 to 2020-04-09) | 12 | +28.5% | +15.1% to +52.7% | 5 | 0 | +18.9% | 7 |
| latest print Q1 2020 (2020-04-15 to 2020-07-10) | 13 | +27.3% | +22.6% to +38.4% | 2 | 4 | +15.3% | 9 |
| latest print Q2 2020 (2020-07-17 to 2020-10-09) | 13 | +17.9% | +11.8% to +25.5% | 0 | 4 | +15.1% | 9 |
| latest print Q3 2020 (2020-10-14 to 2020-12-31) | 12 | +22.1% | +16.8% to +33.8% | 1 | 12 | +15.0% | 0 |
3y (53 dates with one): 0 of 53 cleared, 2 beat SPY; range +7.3% to +39.0%

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | +2.5% | -5.3% to +18.0% | 0 | 20 | +0.8% | 32 |
| FY20E $5.63 (2021-01-08 to 2021-01-22) | 3 | +13.6% | +8.5% to +18.0% | 0 | 3 | +7.8% | 0 |
| FY21E $5.51 (2021-01-27 to 2021-12-31) | 49 | +1.7% | -5.3% to +7.9% | 0 | 17 | +0.6% | 32 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | +13.6% | +8.5% to +18.0% | 0 | 3 | +7.8% | 0 |
| latest print Q4 2020 (2021-01-27 to 2021-04-16) | 12 | +4.3% | -2.1% to +7.9% | 0 | 2 | +5.4% | 10 |
| latest print Q1 2021 (2021-04-21 to 2021-07-16) | 13 | +1.7% | -3.6% to +6.9% | 0 | 4 | +0.1% | 9 |
| latest print Q2 2021 (2021-07-22 to 2021-10-15) | 13 | +2.8% | -3.2% to +6.5% | 0 | 7 | -2.7% | 6 |
| latest print Q3 2021 (2021-10-20 to 2021-12-31) | 11 | -2.2% | -5.3% to +5.1% | 0 | 4 | -0.1% | 7 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -8.0% to +11.1%

### What the labels suggest (hypotheses only)

- **RICH on all 209 dates held on 131** (32 of 2018's 52, 39 of 2019's 52, 28 of 2020's 53, 32 of 2021's 52). 21 dates cleared the
  32.2% two-year hurdle (13 of 2019, mostly after the Q2 2019 print, and 8 of 2020, mostly in the March-April 2020 sell-off, up to
  +52.7% from 2020-03-20); none of 2018 or 2021 did. The stock beat SPY on 60 dates (20 of 2018, none of 2019, 20 of 2020, mostly from
  June 2020, and 20 of 2021). The 2021 dates, at 28-33x FY20's $5.51, returned -5.3% to +18.0% over two years (median +2.5%), the
  weakest of the range; the 2019 dates, at 22-26x, the strongest (median +27.8%).
- **What the class rests on.** BEAR stays 2011's -27.0%/yr to 2021-02-19 and is 2015's -3.9%/yr after, and the price sat above the
  window's 75th percentile on every date, so only the 2008 reading of the adjusted guides moved many classes (73, to CHEAP or FAIR);
  the batch's own calls (FY2017 excluded, the vaccine-inclusive guides, the Q3 2019 revision) moved none. The labels do not separate
  the years by any input of the range. Never a reason to revise a rule in hindsight.
- **Scenario landing:** XBULL on 108 dates, BULL on 91, BASE on 10 (2018-03-23 and the October-December 2021 dates); no date landed at
  BEAR. The deepest drawdown within two years was -27.8% (from the 2018-2019 dates).
- **The kind held:** DURABLE then (no 10-K called the business cyclical), DURABLE in today's profile at risk 1. Label only.

## 2022-2026 (259 dates, 2022-01-07 to 2026-12-18)

Hindsight labels for the 2022-2026 batch, scored on 2026-12-22 only after its set-up, build, validation outputs, README section
("JNJ 2022-2026"), controls and firewall result were committed and pushed (891f753662, 4732ab4495, 3b2338894b, 800976686b,
cabf434e27). This file, the 2008-2021 outcomes and `SERIES.md` were first opened after that. Prices run to 2026-12-21, so a 2-year
horizon exists for the dates to 2024-12-13 (155 dates), a 1-year one to 2025-12-19 and a 6-month one to 2026-06-19. Yahoo books no
split factor and no cash dividend for the 2023 Kenvue exchange offer (its JNJ dividends of 2023 are the four regular ones), so
`retro_tool.py outcome` counts nothing twice and no correction is made; the return is a holder's who did not tender. RICH's "call
held" is missing the 15%/yr hurdle or trailing SPY. Tables from `retro/generators/jnj/findings_tables.py 2022,2023,2024`.

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-06-24) | 7 | -11.7% | -14.5% to +3.6% | 0 | 0 | -12.4% | 7 |
| class FAIR, legacy tier ACCUMULATE (2022-01-26 to 2022-03-11) | 5 | +0.2% | -1.1% to +3.1% | 0 | 0 | -5.3% | 0 |
| class FAIR, legacy tier WATCHLIST (2022-02-04 to 2022-04-14) | 5 | -6.2% | -12.8% to -3.4% | 0 | 0 | -9.8% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2022-02-18 to 2022-02-18) | 1 | +1.5% | +1.5% to +1.5% | 0 | 0 | -2.6% | 0 |
| class RICH, legacy tier WATCHLIST (2022-04-29 to 2022-12-30) | 19 | -9.4% | -13.5% to -2.2% | 0 | 0 | -11.2% | 19 |
| class RICH, legacy tier ACCUMULATE (2022-06-17 to 2022-11-11) | 13 | +3.6% | -8.3% to +6.3% | 0 | 0 | -7.0% | 13 |
| class RICH, legacy tier BUY (2022-09-02 to 2022-10-07) | 2 | +7.8% | +5.5% to +7.8% | 0 | 0 | -3.1% | 2 |
| FY21E $5.51 (2022-01-07 to 2022-01-21) | 3 | +2.2% | -2.1% to +3.6% | 0 | 0 | -4.8% | 3 |
| FY22E $7.81 (2022-01-26 to 2022-12-30) | 49 | -5.0% | -14.5% to +7.8% | 0 | 0 | -9.2% | 38 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | +2.2% | -2.1% to +3.6% | 0 | 0 | -4.8% | 3 |
| latest print Q4 2021 (2022-01-26 to 2022-04-14) | 12 | -1.1% | -12.8% to +3.1% | 0 | 0 | -6.0% | 1 |
| latest print Q1 2022 (2022-04-20 to 2022-07-15) | 13 | -11.0% | -14.5% to -8.3% | 0 | 0 | -12.1% | 13 |
| latest print Q2 2022 (2022-07-20 to 2022-10-14) | 13 | +4.0% | -3.9% to +7.8% | 0 | 0 | -6.5% | 13 |
| latest print Q3 2022 (2022-10-19 to 2022-12-30) | 11 | -7.4% | -13.4% to +6.0% | 0 | 0 | -11.2% | 11 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -9.8% to +27.5%
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -9.8% to +27.5%

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2023-01-06 to 2023-11-10) | 4 | +34.7% | -15.0% to +37.5% | 2 | 0 | +10.3% | 2 |
| class RICH, legacy tier ACCUMULATE (2023-01-20 to 2023-01-20) | 1 | -7.2% | -7.2% to -7.2% | 0 | 0 | -8.3% | 1 |
| class RICH, legacy tier AVOID (2023-01-25 to 2023-12-29) | 47 | +7.9% | -7.7% to +44.5% | 8 | 0 | -1.8% | 39 |
| FY22E $7.81 (2023-01-06 to 2023-01-20) | 3 | -11.2% | -15.0% to -7.2% | 0 | 0 | -10.6% | 3 |
| FY23E $6.73 (2023-01-25 to 2023-08-25) | 31 | +2.9% | -7.7% to +17.0% | 0 | 0 | -4.6% | 31 |
| FY23E $6.14 (2023-09-01 to 2023-12-29) | 18 | +34.7% | +14.7% to +44.5% | 10 | 0 | +7.0% | 8 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | -11.2% | -15.0% to -7.2% | 0 | 0 | -10.6% | 3 |
| latest print Q4 2022 (2023-01-25 to 2023-04-14) | 12 | +11.2% | -7.7% to +17.0% | 0 | 0 | -1.1% | 12 |
| latest print Q1 2023 (2023-04-19 to 2023-07-14) | 13 | +2.1% | -2.6% to +5.3% | 0 | 0 | -3.3% | 13 |
| latest print Q2 2023 (2023-07-21 to 2023-10-13) | 13 | +14.7% | +0.9% to +28.0% | 0 | 0 | -1.8% | 13 |
| latest print Q3 2023 (2023-10-18 to 2023-12-29) | 11 | +37.5% | +29.6% to +44.5% | 10 | 0 | +7.9% | 1 |
3y (50 dates with one): 41 of 52 cleared, 12 beat SPY; range +21.8% to +101.0%
3y (50 dates with one): 41 of the 50 cleared, 12 beat SPY; range +21.8% to +101.0%

### 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 51 | +66.7% | +33.0% to +92.3% | 51 | 47 | +36.3% | 0 |
| FY23E $6.14 (2024-01-05 to 2024-01-19) | 3 | +35.3% | +33.0% to +41.5% | 3 | 0 | +5.9% | 0 |
| FY24E $5.2 (2024-01-24 to 2024-12-20) | 48 | +67.9% | +44.8% to +92.3% | 48 | 47 | +37.3% | 0 |
| latest print Q3 2023 (2024-01-05 to 2024-01-19) | 3 | +35.3% | +33.0% to +41.5% | 3 | 0 | +5.9% | 0 |
| latest print Q4 2023 (2024-01-24 to 2024-04-12) | 12 | +58.6% | +44.8% to +68.5% | 12 | 11 | +15.1% | 0 |
| latest print Q1 2024 (2024-04-17 to 2024-07-12) | 13 | +65.2% | +53.2% to +86.6% | 13 | 13 | +37.4% | 0 |
| latest print Q2 2024 (2024-07-18 to 2024-10-11) | 13 | +69.4% | +62.4% to +74.5% | 13 | 13 | +37.3% | 0 |
| latest print Q3 2024 (2024-10-16 to 2024-12-20) | 10 | +83.4% | +61.9% to +92.3% | 10 | 10 | +57.0% | 0 |
3y: none yet
3y: none yet

### 2025-2026 (2-year horizons not reached)

- **2025: RICH on all 52 dates.** 1-year total return (51 dates) median +52.2%, range +24.7% to +72.0%, every one ahead of SPY;
  6-month (52) median +24.9%. So far the call fails on every date with a 1-year horizon.
- **2026: RICH 9, FAIR 26, CHEAP 16.** 6-month total return (25 dates with one, to 2026-06-19): CHEAP 16 dates median +16.1% (+7.2%
  to +27.2%, 11 ahead of SPY), FAIR 6 median +9.9%, RICH 3 (January 2026, before the Q4 2025 print) median +28.1%.

### What the labels suggest (hypotheses only)

- **RICH held through 2022 and most of 2023, then failed in 2024.** Of the 41 RICH dates of 2022 all held (two-year returns -14.5%
  to +7.8%, none ahead of SPY); the 10 FAIR and 1 CHEAP dates of early 2022 also returned -12.8% to +3.1% (none cleared, none beat
  SPY). Of 2023's 52 RICH dates 42 held; the 10 that cleared the 32.2% hurdle are the dates after the Q3 2023 print (+29.6% to
  +44.5%). All 51 scored RICH dates of 2024 failed: every one cleared the hurdle (+33.0% to +92.3%, median +66.7%) and 47 beat SPY,
  and 2025's dates are on the same path at one year. The 2024-2025 dates sat on FY23's $5.20 and FY24's $5.79, each carrying the
  year's talc and other charges in GAAP EPS (25-37x), while FY25's GAAP EPS of $11.03 (with the talc reserve reversal) nearly
  doubled.
- **What the class rests on.** The 2008 reading of the adjusted guides (GAAP EPS, the guides shown only) is the call every RICH date
  rests on: read as fields they move 219 classes, almost all to CHEAP. On the 2024-2025 dates that reading would have called the
  stock CHEAP before its rise; on 2022 and most of 2023 it would have called it CHEAP before its fall. Total EPS instead of
  continuing operations moves 100 classes, both ways. Never a reason to revise a rule in hindsight: one batch's labels cannot separate
  a basis that is right from one that was lucky.
- **Scenario landing (155 dates with a 2-year horizon):** XBULL on 50, BULL on 21, BASE on 57, BEAR on 27. Drawdowns within two
  years reached -22.3% (from the 2022 dates) and -20.5% (from the 2023 dates).
- **The kind held:** DURABLE then (no 10-K called the business cyclical), DURABLE in today's profile at risk 1. Label only.
