# TGT retrospective findings (hindsight)

Patterns in `outcome.json` for the TGT weekly dates: 105 from 2008-01-04 to 2009-12-31, then 209 to 2013-12-31 (from "2010-2013" on), 208 to 2017-12-29 (from "2014-2017" on), 209 to 2021-12-31 (from "2018-2021" on) and 259 to 2026-12-18 (from "2022" on). "Across 2008-2026" closes the file. They are **labels and hypotheses**: never feed them back into the method or the
fact sheet, and never into another ticker's. The batch was scored on 2026-12-23, after its build, validation outputs, README section and firewall result were
committed and pushed (7f2b20dbc, 92564abe9, 4426b35c6). The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`) was first seen there.
The hurdle is 15% a year, +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat SPY. The year tables come from
`retro/generators/tgt/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +8.3% | -8.2% to +91.6% | 12 | 52 | -3.7% | 52 |
| FY07E $3.60 (guide figure) (2008-01-04 to 2008-02-22) | 8 | +0.8% | -8.2% to +3.6% | 0 | 8 | -17.2% | 8 |
| FY08E $3.33 (FY07's) (2008-02-27 to 2008-12-26) | 44 | +9.7% | -4.9% to +91.6% | 12 | 44 | +0.0% | 44 |
| latest print Q3 FY07 (2008-01-04 to 2008-02-22) | 8 | +0.8% | -8.2% to +3.6% | 0 | 8 | -17.2% | 8 |
| latest print Q4 FY07 (2008-02-27 to 2008-05-16) | 12 | +6.4% | -3.7% to +12.0% | 0 | 12 | -12.7% | 12 |
| latest print Q1 FY08 (2008-05-21 to 2008-08-15) | 13 | +8.4% | +1.4% to +19.4% | 0 | 13 | +3.3% | 13 |
| latest print Q2 FY08 (2008-08-20 to 2008-11-14) | 13 | +25.7% | -4.9% to +68.3% | 6 | 13 | +18.2% | 13 |
| latest print Q3 FY08 (2008-11-18 to 2008-12-26) | 6 | +74.4% | +68.7% to +91.6% | 6 | 6 | +55.3% | 6 |

Three years: 8 of 52 dates cleared the hurdle and 31 beat SPY (-8.9% to +85.0%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +21.8% | +7.0% to +107.6% | 17 | 14 | +30.9% | 21 |
| FY08E $3.33 (FY07's) (2009-01-02 to 2009-02-20) | 8 | +78.0% | +59.7% to +85.8% | 8 | 8 | +63.6% | 8 |
| FY09E $2.86 (FY08's) (2009-02-25 to 2009-12-31) | 45 | +19.8% | +7.0% to +107.6% | 9 | 6 | +22.4% | 13 |
| latest print Q3 FY08 (2009-01-02 to 2009-02-20) | 8 | +78.0% | +59.7% to +85.8% | 8 | 8 | +63.6% | 8 |
| latest print Q4 FY08 (2009-02-25 to 2009-05-15) | 12 | +41.6% | +19.0% to +107.6% | 6 | 2 | +47.2% | 6 |
| latest print Q1 FY09 (2009-05-21 to 2009-08-14) | 13 | +21.9% | +17.2% to +39.7% | 3 | 0 | +31.0% | 3 |
| latest print Q2 FY09 (2009-08-19 to 2009-11-13) | 13 | +10.5% | +7.0% to +17.8% | 0 | 0 | +7.5% | 0 |
| latest print Q3 FY09 (2009-11-18 to 2009-12-31) | 7 | +12.2% | +9.9% to +20.1% | 0 | 4 | +8.6% | 4 |

Three years: 20 of 53 dates cleared the hurdle and 27 beat SPY (+27.8% to +130.9%).

## What the labels suggest (hypotheses only)

- **One class, very different results.** Every date read CHEAP and BUY. The call held on 73 of 105 (52 of 2008's 52, 21 of 2009's 53). It beat SPY on 66 dates and cleared
  the hurdle on 29. The median two-year return was +14.8%.
- **The 2008 calls held by losing less than the market.** To early October 2008 the two-year returns ran from -8.2% to +25.7% while SPY did worse. The drawdown on the way was
  up to -56%. CHEAP said nothing about timing.
- **The depth of the discount separated the good dates, and the class did not show it.** By price over the EPS in force (groups cut after seeing the outcomes):

  | P/E | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|
  | below 11x | 21 | +73.4% | 21 | 19 |
  | 11-14x | 19 | +28.2% | 8 | 10 |
  | 14-16x | 37 | +9.7% | 0 | 24 |
  | 16x and above | 28 | +9.5% | 0 | 13 |

  Rank correlation with the two-year return: P/E -0.73, adjusted gap +0.43, proxy composite +0.12. Neighbouring weeks overlap, so this is close to one
  episode (the low of March 2009), not 105 tests.
- **The operating signals did not rank returns.** The composite was 1.30-1.70 throughout, and its weakest readings include the best entry dates.
- **Robustness flagged the thin calls.** 14 dates had a variant reading RICH or FAIR: 3 of them held. Of the 91 without one, 70 held.
- **From April 2009 the rebound in SPY beat the stock.** No date from 2009-03-13 to 2009-11-13 beat SPY, though all returned +7% or more.
- **Landing.** The two-year price fell nearest the BEAR scenario on 60 dates and BASE on 45, never BULL. The decade's median multiple (20-22x) did not come back within two years.
- **The kind held:** DURABLE, risk 2 then; DURABLE, risk 3 in the 2026 profile. Label only.

# 2010-2013 (209 dates)

Scored on 2026-12-23, after the build, validation outputs, README part and firewall result of the range were committed and pushed. Tables:
`retro/generators/tgt/findings_tables.py 2010,2011,2012,2013`. Labels and hypotheses only, as above.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-17) | 48 | +13.6% | +1.3% to +28.2% | 0 | 1 | +2.3% | 1 |
| class RICH, legacy tier BUY (2010-01-29 to 2010-01-29) | 1 | +1.4% | +1.4% to +1.4% | 0 | 0 | -0.9% | 1 |
| class FAIR, legacy tier BUY (2010-02-19 to 2010-02-19) | 1 | +7.8% | +7.8% to +7.8% | 0 | 0 | -0.1% | 0 |
| class FAIR, legacy tier ACCUMULATE (2010-12-23 to 2010-12-23) | 1 | +2.9% | +2.9% to +2.9% | 0 | 0 | -2.4% | 0 |
| class RICH, legacy tier ACCUMULATE (2010-12-31 to 2010-12-31) | 1 | +1.4% | +1.4% to +1.4% | 0 | 0 | -2.0% | 1 |
| FY09E $2.86 (FY08's) (2010-01-08 to 2010-02-19) | 7 | +3.4% | +1.4% to +11.8% | 0 | 0 | +1.6% | 1 |
| FY10E $3.30 (FY09's) (2010-02-24 to 2010-12-31) | 45 | +14.7% | +1.3% to +28.2% | 0 | 1 | +2.2% | 2 |
| latest print Q3 FY09 (2010-01-08 to 2010-02-19) | 7 | +3.4% | +1.4% to +11.8% | 0 | 0 | +1.6% | 1 |
| latest print Q4 FY09 (2010-02-24 to 2010-05-14) | 12 | +9.9% | +1.3% to +13.6% | 0 | 0 | -5.0% | 0 |
| latest print Q1 FY10 (2010-05-20 to 2010-08-13) | 13 | +20.7% | +9.2% to +28.1% | 0 | 0 | +4.1% | 0 |
| latest print Q2 FY10 (2010-08-19 to 2010-11-12) | 13 | +22.5% | +18.0% to +28.2% | 0 | 1 | +5.1% | 1 |
| latest print Q3 FY10 (2010-11-18 to 2010-12-31) | 7 | +9.2% | +1.4% to +16.7% | 0 | 0 | -0.8% | 1 |

Three years: 0 of 52 dates cleared the hurdle and 0 beat SPY (+9.3% to +51.3%).

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | +35.6% | +14.1% to +55.8% | 29 | 27 | +25.6% | 32 |
| FY10E $3.30 (FY09's) (2011-01-07 to 2011-02-18) | 7 | +16.6% | +14.1% to +23.8% | 0 | 2 | +9.9% | 2 |
| FY11E $4.00 (FY10's) (2011-02-25 to 2011-08-12) | 25 | +44.9% | +24.9% to +55.8% | 24 | 25 | +25.8% | 25 |
| FY11E $4.22 (guide figure) (2011-08-18 to 2011-12-30) | 20 | +29.0% | +22.5% to +40.0% | 5 | 0 | +27.8% | 5 |
| latest print Q3 FY10 (2011-01-07 to 2011-02-18) | 7 | +16.6% | +14.1% to +23.8% | 0 | 2 | +9.9% | 2 |
| latest print Q4 FY10 (2011-02-25 to 2011-05-13) | 12 | +41.4% | +24.9% to +49.0% | 11 | 12 | +22.5% | 12 |
| latest print Q1 FY11 (2011-05-19 to 2011-08-12) | 13 | +50.2% | +44.0% to +55.8% | 13 | 13 | +34.2% | 13 |
| latest print Q2 FY11 (2011-08-18 to 2011-11-11) | 13 | +30.3% | +22.5% to +40.0% | 5 | 0 | +27.8% | 5 |
| latest print Q3 FY11 (2011-11-17 to 2011-12-30) | 7 | +25.3% | +23.6% to +31.8% | 0 | 0 | +26.9% | 0 |

Three years: 2 of 52 dates cleared the hurdle and 0 beat SPY (+8.9% to +57.2%).

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 51 | +7.8% | -4.6% to +34.7% | 2 | 0 | +7.5% | 2 |
| class FAIR, legacy tier BUY (2012-09-21 to 2012-09-21) | 1 | +2.6% | +2.6% to +2.6% | 0 | 0 | -7.3% | 0 |
| FY11E $4.22 (guide figure) (2012-01-06 to 2012-02-17) | 7 | +21.1% | +11.8% to +34.7% | 1 | 0 | +32.4% | 1 |
| FY12E $4.15 (guide figure) (2012-02-24 to 2012-05-11) | 12 | +10.4% | +6.8% to +16.9% | 0 | 0 | +13.2% | 0 |
| FY12E $4.20 (guide figure) (2012-05-17 to 2012-08-10) | 13 | +3.2% | -1.8% to +12.0% | 0 | 0 | +7.5% | 0 |
| FY12E $4.30 (guide figure) (2012-08-16 to 2012-12-28) | 20 | +3.9% | -4.6% to +34.1% | 1 | 0 | -4.0% | 1 |
| latest print Q3 FY11 (2012-01-06 to 2012-02-17) | 7 | +21.1% | +11.8% to +34.7% | 1 | 0 | +32.4% | 1 |
| latest print Q4 FY11 (2012-02-24 to 2012-05-11) | 12 | +10.4% | +6.8% to +16.9% | 0 | 0 | +13.2% | 0 |
| latest print Q1 FY12 (2012-05-17 to 2012-08-10) | 13 | +3.2% | -1.8% to +12.0% | 0 | 0 | +7.5% | 0 |
| latest print Q2 FY12 (2012-08-16 to 2012-11-09) | 13 | +1.8% | -4.6% to +8.8% | 0 | 0 | -4.6% | 0 |
| latest print Q3 FY12 (2012-11-16 to 2012-12-28) | 7 | +23.9% | +14.3% to +34.1% | 1 | 0 | -2.4% | 1 |

Three years: 11 of 52 dates cleared the hurdle and 0 beat SPY (+20.8% to +62.1%).

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-05-17) | 20 | +25.5% | +15.1% to +33.0% | 1 | 0 | -2.2% | 1 |
| class RICH, legacy tier ACCUMULATE (2013-05-23 to 2013-10-11) | 7 | +21.2% | +19.6% to +31.0% | 0 | 1 | +2.9% | 6 |
| class RICH, legacy tier WATCHLIST (2013-06-07 to 2013-12-31) | 26 | +22.5% | +13.4% to +31.6% | 0 | 16 | +19.2% | 10 |
| FY12E $4.30 (guide figure) (2013-01-04 to 2013-02-22) | 8 | +28.0% | +26.1% to +33.0% | 1 | 0 | +1.7% | 1 |
| FY13E $4.80 (guide figure) (2013-02-28 to 2013-05-17) | 12 | +24.0% | +15.1% to +27.8% | 0 | 0 | -3.4% | 0 |
| FY13E $4.22 (guide figure) (2013-05-23 to 2013-08-16) | 13 | +20.9% | +17.1% to +27.6% | 0 | 0 | +2.1% | 13 |
| FY13E $3.85 (guide figure) (2013-08-22 to 2013-11-15) | 13 | +27.0% | +13.4% to +31.6% | 0 | 11 | +19.2% | 2 |
| FY13E $3.52 (guide figure) (2013-11-22 to 2013-12-31) | 7 | +21.7% | +17.6% to +24.3% | 0 | 6 | +23.5% | 1 |
| latest print Q3 FY12 (2013-01-04 to 2013-02-22) | 8 | +28.0% | +26.1% to +33.0% | 1 | 0 | +1.7% | 1 |
| latest print Q4 FY12 (2013-02-28 to 2013-05-17) | 12 | +24.0% | +15.1% to +27.8% | 0 | 0 | -3.4% | 0 |
| latest print Q1 FY13 (2013-05-23 to 2013-08-16) | 13 | +20.9% | +17.1% to +27.6% | 0 | 0 | +2.1% | 13 |
| latest print Q2 FY13 (2013-08-22 to 2013-11-15) | 13 | +27.0% | +13.4% to +31.6% | 0 | 11 | +19.2% | 2 |
| latest print Q3 FY13 (2013-11-22 to 2013-12-31) | 7 | +21.7% | +17.6% to +24.3% | 0 | 6 | +23.5% | 1 |

Three years: 0 of 53 dates cleared the hurdle and 4 beat SPY (+5.4% to +34.8%).

## What the 2010-2013 labels suggest (hypotheses only)

- **CHEAP mostly failed.** It held on 36 of 171 dates, against 73 of 105 in 2008-2009. The stock rose on all but 3 of the 209 dates' two-year spans (median +21.2%), but SPY rose more:
  45 dates beat it and 32 cleared the hurdle. The median CHEAP date trailed SPY by 15.2 points.
- **The good CHEAP dates are one episode.** From 2011-02-11 to 2011-08-12 every date beat SPY, at 11.6-13.1x from 2011-02-25, once fiscal 2010's $4.00 was the EPS in force. Outside it only one CHEAP date did (2010-10-29).
- **RICH did no better in absolute terms and less badly against SPY.** The 35 RICH dates returned a median +22.0%, about the same as CHEAP's +21.1%, and trailed SPY by a median 2.4 points.
  RICH held on 18 of 35; 17 beat SPY, all from 2013-08-22. The class did not separate returns in this range.
- **The multiple still ranked absolute returns, more weakly.** Rank correlation with the two-year return: P/E -0.47 (-0.73 in 2008-2009), adjusted gap +0.28, proxy composite -0.07. Against
  SPY's return the P/E's is +0.17. Groups cut after seeing the outcomes:

  | P/E | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|
  | below 12.5x | 28 | +34.7% | 16 | 10 |
  | 12.5-14x | 44 | +24.9% | 15 | 15 |
  | 14-16x | 58 | +20.7% | 1 | 2 |
  | 16x and above | 79 | +18.0% | 0 | 18 |

- **Robustness flagged thin calls again.** Of the 99 dates with a variant in another class 18 held; of the 110 without one, 36. Neither rate is good.
- **A median from another decade.** The ten-year median fell from 20x to 16x over the range as the multiples of 2000-2003 left the window, and the price never reached a BULL scenario: the two-year
  price fell nearest BASE on 173 dates and BEAR on 36. CHEAP against such a median was a statement about the past multiple more than about the return ahead.
- Neighbouring weeks overlap, so these are a handful of episodes, not 209 tests.
- **The kind held:** DURABLE, risk 2 then; DURABLE, risk 3 in the 2026 profile. Label only.

# 2014-2017 (208 dates)

Scored on 2026-12-23, after the build, validation outputs, README part and firewall result of the range were committed and pushed. Tables:
`retro/generators/tgt/findings_tables.py 2014,2015,2016,2017`. Labels and hypotheses only, as above.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2014-01-10 to 2014-08-15) | 21 | +36.2% | +20.5% to +45.3% | 13 | 21 | +30.7% | 0 |
| class RICH, legacy tier ACCUMULATE (2014-01-24 to 2014-02-21) | 5 | +32.3% | +27.8% to +36.0% | 3 | 5 | +37.9% | 0 |
| class RICH, legacy tier AVOID (2014-05-02 to 2014-12-26) | 25 | +18.0% | +3.9% to +36.0% | 3 | 22 | +19.3% | 3 |
| FY13E $3.52 (guide figure) (2014-01-10 to 2014-02-21) | 7 | +30.7% | +20.5% to +36.0% | 3 | 7 | +37.5% | 0 |
| FY14E $4.00 (guide figure) (2014-02-27 to 2014-05-16) | 12 | +42.3% | +35.3% to +45.3% | 12 | 12 | +29.6% | 0 |
| FY14E $3.75 (guide figure) (2014-05-22 to 2014-08-15) | 13 | +29.0% | +24.1% to +38.2% | 4 | 13 | +29.1% | 0 |
| FY14E $3.20 (guide figure) (2014-08-21 to 2014-12-26) | 19 | +14.9% | +3.9% to +25.6% | 0 | 16 | +17.4% | 3 |
| latest print Q3 FY13 (2014-01-10 to 2014-02-21) | 7 | +30.7% | +20.5% to +36.0% | 3 | 7 | +37.5% | 0 |
| latest print Q4 FY13 (2014-02-27 to 2014-05-16) | 12 | +42.3% | +35.3% to +45.3% | 12 | 12 | +29.6% | 0 |
| latest print Q1 FY14 (2014-05-22 to 2014-08-15) | 13 | +29.0% | +24.1% to +38.2% | 4 | 13 | +29.1% | 0 |
| latest print Q2 FY14 (2014-08-21 to 2014-11-14) | 13 | +18.0% | +12.1% to +25.6% | 0 | 13 | +19.3% | 0 |
| latest print Q3 FY14 (2014-11-20 to 2014-12-26) | 6 | +11.1% | +3.9% to +13.3% | 0 | 3 | -0.5% | 3 |

Three years: 0 of 51 dates cleared the hurdle and 0 beat SPY (-14.1% to +29.4%).

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 52 | -20.8% | -34.7% to +1.8% | 0 | 0 | -17.1% | 52 |
| class RICH, legacy tier WATCHLIST (2015-11-19 to 2015-11-19) | 1 | -10.8% | -10.8% to -10.8% | 0 | 0 | -15.0% | 1 |
| FY14E $3.20 (guide figure) (2015-01-02 to 2015-02-20) | 8 | -6.8% | -11.1% to +1.8% | 0 | 0 | -2.5% | 8 |
| FY15E $4.27 (FY14's) (2015-02-26 to 2015-05-15) | 12 | -24.5% | -30.2% to -7.6% | 0 | 0 | -13.6% | 12 |
| FY15E $4.58 (guide figure) (2015-05-21 to 2015-08-14) | 13 | -25.8% | -34.7% to -20.8% | 0 | 0 | -20.6% | 13 |
| FY15E $4.67 (guide figure) (2015-08-20 to 2015-11-13) | 13 | -20.0% | -25.2% to -7.8% | 0 | 0 | -20.6% | 13 |
| FY15E $4.70 (guide figure) (2015-11-19 to 2015-12-31) | 7 | -7.4% | -17.5% to -3.5% | 0 | 0 | -18.8% | 7 |
| latest print Q3 FY14 (2015-01-02 to 2015-02-20) | 8 | -6.8% | -11.1% to +1.8% | 0 | 0 | -2.5% | 8 |
| latest print Q4 FY14 (2015-02-26 to 2015-05-15) | 12 | -24.5% | -30.2% to -7.6% | 0 | 0 | -13.6% | 12 |
| latest print Q1 FY15 (2015-05-21 to 2015-08-14) | 13 | -25.8% | -34.7% to -20.8% | 0 | 0 | -20.6% | 13 |
| latest print Q2 FY15 (2015-08-20 to 2015-11-13) | 13 | -20.0% | -25.2% to -7.8% | 0 | 0 | -20.6% | 13 |
| latest print Q3 FY15 (2015-11-19 to 2015-12-31) | 7 | -7.4% | -17.5% to -3.5% | 0 | 0 | -18.8% | 7 |

Three years: 0 of 53 dates cleared the hurdle and 0 beat SPY (-8.1% to +27.3%).

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-16) | 17 | -6.0% | -11.4% to +12.6% | 0 | 0 | -21.7% | 17 |
| class RICH, legacy tier WATCHLIST (2016-01-15 to 2016-12-30) | 26 | +19.5% | -10.1% to +35.7% | 4 | 0 | -0.8% | 22 |
| class CHEAP, legacy tier ACCUMULATE (2016-05-19 to 2016-06-17) | 3 | +21.7% | +20.5% to +22.1% | 0 | 0 | -5.4% | 0 |
| class FAIR, legacy tier ACCUMULATE (2016-05-27 to 2016-06-24) | 3 | +13.2% | +10.4% to +16.7% | 0 | 0 | -7.1% | 0 |
| class RICH, legacy tier ACCUMULATE (2016-07-01 to 2016-11-04) | 3 | +15.6% | +14.5% to +34.3% | 1 | 0 | -6.3% | 2 |
| FY15E $4.70 (guide figure) (2016-01-08 to 2016-02-19) | 7 | +10.5% | +0.8% to +19.5% | 0 | 0 | -16.9% | 7 |
| FY16E $5.30 (guide figure) (2016-02-25 to 2016-08-12) | 25 | +10.3% | -11.4% to +22.1% | 0 | 0 | -10.5% | 19 |
| FY16E $5.00 (guide figure) (2016-08-18 to 2016-11-11) | 13 | +31.1% | +25.1% to +35.7% | 5 | 0 | +5.5% | 8 |
| FY16E $5.20 (guide figure) (2016-11-17 to 2016-12-30) | 7 | -6.0% | -10.1% to +10.3% | 0 | 0 | -0.2% | 7 |
| latest print Q3 FY15 (2016-01-08 to 2016-02-19) | 7 | +10.5% | +0.8% to +19.5% | 0 | 0 | -16.9% | 7 |
| latest print Q4 FY15 (2016-02-25 to 2016-05-13) | 12 | -4.7% | -11.4% to +2.0% | 0 | 0 | -24.8% | 12 |
| latest print Q1 FY16 (2016-05-19 to 2016-08-12) | 13 | +15.2% | +10.3% to +22.1% | 0 | 0 | -7.4% | 7 |
| latest print Q2 FY16 (2016-08-18 to 2016-11-11) | 13 | +31.1% | +25.1% to +35.7% | 5 | 0 | +5.5% | 8 |
| latest print Q3 FY16 (2016-11-17 to 2016-12-30) | 7 | -6.0% | -10.1% to +10.3% | 0 | 0 | -0.2% | 7 |

Three years: 19 of 52 dates cleared the hurdle and 19 beat SPY (-1.4% to +88.9%).

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2017-01-06 to 2017-12-15) | 27 | +60.6% | -0.1% to +118.7% | 25 | 25 | +39.0% | 2 |
| class CHEAP, legacy tier BUY (2017-01-20 to 2017-02-03) | 3 | +19.4% | +18.0% to +21.4% | 0 | 1 | +19.7% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2017-02-10 to 2017-02-24) | 3 | +16.1% | +15.4% to +17.3% | 0 | 0 | +15.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2017-03-24 to 2017-11-24) | 14 | +83.4% | +56.9% to +136.5% | 14 | 14 | +44.4% | 0 |
| class RICH, legacy tier AVOID (2017-08-04 to 2017-12-29) | 3 | +105.3% | +50.3% to +105.9% | 3 | 3 | +38.3% | 0 |
| class FAIR, legacy tier BUY (2017-08-25 to 2017-08-25) | 1 | +97.4% | +97.4% to +97.4% | 1 | 1 | +44.8% | 0 |
| class RICH, legacy tier BUY (2017-11-16 to 2017-11-16) | 1 | +113.6% | +113.6% to +113.6% | 1 | 1 | +54.4% | 0 |
| FY16E $5.20 (guide figure) (2017-01-06 to 2017-02-24) | 8 | +17.3% | -0.1% to +21.4% | 0 | 1 | +16.1% | 3 |
| FY17E $4.00 (guide figure) (2017-03-01 to 2017-08-11) | 24 | +59.2% | +34.8% to +83.4% | 24 | 24 | +41.3% | 0 |
| FY17E $4.44 (guide figure) (2017-08-17 to 2017-11-10) | 13 | +90.2% | +57.9% to +100.7% | 13 | 13 | +38.7% | 0 |
| FY17E $4.50 (guide figure) (2017-11-16 to 2017-12-29) | 7 | +112.1% | +105.3% to +136.5% | 7 | 7 | +43.3% | 0 |
| latest print Q3 FY16 (2017-01-06 to 2017-02-24) | 8 | +17.3% | -0.1% to +21.4% | 0 | 1 | +16.1% | 3 |
| latest print Q4 FY16 (2017-03-01 to 2017-05-12) | 11 | +50.4% | +34.8% to +61.4% | 11 | 11 | +39.2% | 0 |
| latest print Q1 FY17 (2017-05-18 to 2017-08-11) | 13 | +64.1% | +36.0% to +83.4% | 13 | 13 | +42.8% | 0 |
| latest print Q2 FY17 (2017-08-17 to 2017-11-10) | 13 | +90.2% | +57.9% to +100.7% | 13 | 13 | +38.7% | 0 |
| latest print Q3 FY17 (2017-11-16 to 2017-12-29) | 7 | +112.1% | +105.3% to +136.5% | 7 | 7 | +43.3% | 0 |

Three years: 52 of 52 dates cleared the hurdle and 52 beat SPY (+82.5% to +232.2%).

## What the 2014-2017 labels suggest (hypotheses only)

- **RICH was right for two years and wrong for the other two.** It held on 99 of 195 dates: 53 of 53 in 2015 and 41 of 46 in 2016, but 3 of 51 in 2014 and 2 of 45 in 2017. The class
  barely moved, so it was not the class that found the good years. The median RICH date returned +16.4% and trailed SPY by 4.1 points.
- **The worst miss is the low of 2017.** From 2017-03-01 to 2017-12-29 every date returned +34.8% to +136.5% and beat SPY, and 43 of those 44 dates read RICH. The EPS in force had just gone from $5.20
  (fiscal 2016) to $4.00 (fiscal 2017's guide), so the multiple rose to its median as the price fell. All 52 dates of 2017 cleared the hurdle and beat SPY over three years.
- **The nine CHEAP dates did no better than the rest.** They returned +15.4% to +22.1%; none cleared the hurdle and one beat SPY (2017-01-27). Six of them (2017-01-20 to 2017-02-24) rest on a guide
  the company had already cut outside its filings: the price fell 13% on the print that recorded the cut (2017-02-24 to 2017-03-01).
- **The multiple still ranked returns.** Rank correlation with the two-year return: P/E -0.64 (-0.73 in 2008-2009, -0.47 in 2010-2013), and -0.49 against SPY's return. The adjusted gap had none (+0.12), and the
  proxy composite ranked them backwards (-0.71): the best operating readings came in 2015, before the worst returns. Groups cut after seeing the outcomes:

  | P/E | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|
  | below 13x | 19 | +22.1% | 9 | 10 |
  | 13-15x | 79 | +35.7% | 46 | 42 |
  | 15-17x | 54 | -1.8% | 13 | 23 |
  | 17-19x | 27 | -23.6% | 0 | 5 |
  | 19x and above | 29 | +10.2% | 0 | 13 |

  In the highest group 24 of 29 dates run from August 2014 to February 2015, when the EPS in force still carried the Canadian losses that ended in January 2015.
- **AVOID was the useful tier:** its 97 dates returned a median -7.8% and trailed SPY by 39.2 points. WATCHLIST (+35.5%) and ACCUMULATE (+35.0%) didn't differ. The AVOID dates are mostly 2015.
- **Robustness did not sort the calls:** 18 of the 42 dates with a variant in another class held, and 82 of the 166 without one.
- **Landing.** The two-year price fell nearest BASE on 89 dates, BULL on 70, XBULL on 27 and BEAR on 22: the first range of the three to reach BULL.
- Neighbouring weeks overlap, so these are about four episodes, not 208 tests.
- **The kind held:** DURABLE, risk 2 then; DURABLE, risk 3 in the 2026 profile. Label only.

# 2018-2021 (209 dates)

Scored on 2026-12-23, after the build, validation outputs, README part and firewall result of the range were committed and pushed (baa491c83, a43bf35ea, 65b34af5d). Tables:
`retro/generators/tgt/findings_tables.py 2018,2019,2020,2021`. Labels and hypotheses only, as above.

**Corrected once after scoring.** Q4 FY17 growth went from +4.4% (the extra week's points taken out) to the reported +10.0%, on the PEP precedent (retro/README.md, "TGT 2018-2021"). Ten dates, 2018-03-07 to 2018-05-11,
went from RICH to CHEAP, and all ten calls then held: 88 of the range's 209 calls, 78 before. The outcomes existed when the change was made, though they were not its reason. Give those ten hits less weight.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-11-09) | 26 | +69.1% | +52.0% to +100.7% | 26 | 26 | +36.0% | 0 |
| class CHEAP, legacy tier BUY (2018-03-07 to 2018-12-28) | 13 | +57.9% | +39.4% to +189.6% | 13 | 13 | +45.6% | 13 |
| class RICH, legacy tier ACCUMULATE (2018-05-18 to 2018-11-30) | 3 | +72.9% | +70.8% to +160.4% | 3 | 3 | +49.5% | 0 |
| class RICH, legacy tier WATCHLIST (2018-06-01 to 2018-11-16) | 8 | +71.3% | +59.7% to +113.9% | 8 | 8 | +46.6% | 0 |
| class RICH, legacy tier BUY (2018-11-21 to 2018-11-21) | 1 | +156.4% | +156.4% to +156.4% | 1 | 1 | +84.0% | 0 |
| class FAIR, legacy tier BUY (2018-12-07 to 2018-12-07) | 1 | +162.8% | +162.8% to +162.8% | 1 | 1 | +91.0% | 0 |
| FY17E $4.50 (guide figure) (2018-01-05 to 2018-03-02) | 9 | +60.8% | +52.0% to +95.2% | 9 | 9 | +30.7% | 0 |
| FY18E $5.30 (guide figure) (2018-03-07 to 2018-08-17) | 24 | +62.3% | +39.4% to +78.4% | 24 | 24 | +42.4% | 10 |
| FY18E $5.40 (guide figure) (2018-08-23 to 2018-12-28) | 19 | +99.2% | +71.8% to +189.6% | 19 | 19 | +47.7% | 3 |
| latest print Q3 FY17 (2018-01-05 to 2018-03-02) | 9 | +60.8% | +52.0% to +95.2% | 9 | 9 | +30.7% | 0 |
| latest print Q4 FY17 (2018-03-07 to 2018-05-18) | 11 | +55.6% | +39.4% to +78.4% | 11 | 11 | +42.4% | 10 |
| latest print Q1 FY18 (2018-05-24 to 2018-08-17) | 13 | +63.3% | +59.5% to +72.9% | 13 | 13 | +42.1% | 0 |
| latest print Q2 FY18 (2018-08-23 to 2018-11-16) | 13 | +84.2% | +71.8% to +113.9% | 13 | 13 | +42.8% | 0 |
| latest print Q3 FY18 (2018-11-21 to 2018-12-28) | 6 | +162.8% | +156.4% to +189.6% | 6 | 6 | +94.1% | 3 |

Three years: 52 of 52 dates cleared the hurdle and 52 beat SPY (+141.3% to +274.7%).

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-01-04) | 1 | +175.3% | +175.3% to +175.3% | 1 | 1 | +99.9% | 1 |
| class RICH, legacy tier BUY (2019-01-11 to 2019-05-17) | 4 | +193.9% | +181.1% to +202.9% | 4 | 4 | +116.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2019-01-18 to 2019-08-02) | 14 | +170.1% | +131.4% to +222.1% | 14 | 14 | +96.9% | 0 |
| class RICH, legacy tier WATCHLIST (2019-03-29 to 2019-08-16) | 11 | +173.0% | +153.6% to +224.9% | 11 | 11 | +98.5% | 0 |
| class RICH, legacy tier AVOID (2019-06-14 to 2019-12-27) | 22 | +130.3% | +74.2% to +191.4% | 22 | 22 | +86.5% | 0 |
| FY18E $5.40 (guide figure) (2019-01-04 to 2019-03-01) | 9 | +170.1% | +162.4% to +188.1% | 9 | 9 | +94.1% | 1 |
| FY19E $5.90 (guide figure) (2019-03-06 to 2019-08-16) | 24 | +184.7% | +131.4% to +224.9% | 24 | 24 | +104.8% | 0 |
| FY19E $6.05 (guide figure) (2019-08-22 to 2019-11-15) | 13 | +132.2% | +109.5% to +144.4% | 13 | 13 | +89.3% | 0 |
| FY19E $6.35 (guide figure) (2019-11-21 to 2019-12-27) | 6 | +99.0% | +74.2% to +104.0% | 6 | 6 | +75.0% | 0 |
| latest print Q3 FY18 (2019-01-04 to 2019-03-01) | 9 | +170.1% | +162.4% to +188.1% | 9 | 9 | +94.1% | 1 |
| latest print Q4 FY18 (2019-03-06 to 2019-05-17) | 11 | +160.3% | +131.4% to +202.9% | 11 | 11 | +90.8% | 0 |
| latest print Q1 FY19 (2019-05-23 to 2019-08-16) | 13 | +190.2% | +171.6% to +224.9% | 13 | 13 | +107.9% | 0 |
| latest print Q2 FY19 (2019-08-22 to 2019-11-15) | 13 | +132.2% | +109.5% to +144.4% | 13 | 13 | +89.3% | 0 |
| latest print Q3 FY19 (2019-11-21 to 2019-12-27) | 6 | +99.0% | +74.2% to +104.0% | 6 | 6 | +75.0% | 0 |

Three years: 43 of 52 dates cleared the hurdle and 48 beat SPY (+18.5% to +265.2%).

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 50 | +31.0% | -14.2% to +129.8% | 24 | 28 | +81.4% | 22 |
| class RICH, legacy tier WATCHLIST (2020-03-20 to 2020-03-27) | 2 | +138.3% | +137.2% to +138.3% | 2 | 2 | +145.1% | 0 |
| class FAIR, legacy tier ACCUMULATE (2020-04-03 to 2020-04-03) | 1 | +134.0% | +134.0% to +134.0% | 1 | 1 | +151.1% | 0 |
| FY19E $6.35 (guide figure) (2020-01-03 to 2020-02-28) | 9 | +90.6% | +79.9% to +101.8% | 9 | 9 | +96.3% | 0 |
| FY20E $6.85 (guide figure) (2020-03-04 to 2020-05-15) | 11 | +116.9% | +86.7% to +138.3% | 11 | 11 | +117.1% | 0 |
| FY20E $6.39 (FY19's) (2020-05-21 to 2020-12-31) | 33 | +14.5% | -14.2% to +41.8% | 7 | 11 | +39.4% | 22 |
| latest print Q3 FY19 (2020-01-03 to 2020-02-28) | 9 | +90.6% | +79.9% to +101.8% | 9 | 9 | +96.3% | 0 |
| latest print Q4 FY19 (2020-03-04 to 2020-05-15) | 11 | +116.9% | +86.7% to +138.3% | 11 | 11 | +117.1% | 0 |
| latest print Q1 FY20 (2020-05-21 to 2020-08-14) | 13 | +32.6% | +20.8% to +41.8% | 7 | 11 | +89.1% | 2 |
| latest print Q2 FY20 (2020-08-20 to 2020-11-13) | 13 | +10.5% | -7.6% to +22.2% | 0 | 0 | +28.6% | 13 |
| latest print Q3 FY20 (2020-11-19 to 2020-12-31) | 7 | -7.2% | -14.2% to -0.8% | 0 | 0 | +7.0% | 7 |

Three years: 13 of 53 dates cleared the hurdle and 17 beat SPY (-28.6% to +90.4%).

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 50 | -39.7% | -55.6% to -2.6% | 0 | 0 | -35.3% | 50 |
| class FAIR, legacy tier WATCHLIST (2021-03-03 to 2021-03-12) | 2 | -0.1% | -7.9% to -0.1% | 0 | 0 | -0.5% | 2 |
| FY20E $6.39 (FY19's) (2021-01-08 to 2021-02-26) | 8 | -4.9% | -13.6% to -2.6% | 0 | 0 | -7.2% | 8 |
| FY21E $9.42 (FY20's) (2021-03-03 to 2021-12-31) | 44 | -42.2% | -55.6% to -0.1% | 0 | 0 | -36.7% | 44 |
| latest print Q3 FY20 (2021-01-08 to 2021-02-26) | 8 | -4.9% | -13.6% to -2.6% | 0 | 0 | -7.2% | 8 |
| latest print Q4 FY20 (2021-03-03 to 2021-05-14) | 11 | -17.6% | -23.7% to -0.1% | 0 | 0 | -18.7% | 11 |
| latest print Q1 FY21 (2021-05-20 to 2021-08-13) | 13 | -43.3% | -46.9% to -27.8% | 0 | 0 | -36.1% | 13 |
| latest print Q2 FY21 (2021-08-19 to 2021-11-12) | 13 | -50.0% | -55.6% to -43.2% | 0 | 0 | -38.6% | 13 |
| latest print Q3 FY21 (2021-11-18 to 2021-12-31) | 7 | -39.7% | -45.2% to -32.8% | 0 | 0 | -40.9% | 7 |

Three years: 0 of 52 dates cleared the hurdle and 0 beat SPY (-43.8% to -0.3%).

## What the 2018-2021 labels suggest (hypotheses only)

- **RICH was wrong for two and a half years, then right to the end.** It held on none of 38 dates in 2018, none of 51 in 2019, 22 of 52 in 2020 (all from 2020-06-19) and all 50 in 2021. All 104 dates of 2018 and
  2019 cleared the hurdle and beat SPY, 89 of them called RICH: a holder who followed the class missed two-year returns of up to +225%.
- **What the class could not see.** The pandemic quarters fell inside the two-year horizon of every date from mid-2018. Adjusted EPS went from $6.39 to $9.42 in one year. The history of 2018 and 2019 held no
  run like it (the best two years had been +16.3% a year), so the XBULL case was too low. No rule could have known.
- **All 14 CHEAP dates held:** ten in spring 2018 (+39% to +78%) and four from 2018-12-14 to 2019-01-04 (+162% to +190%). The class didn't single out the best entries: the ten of spring 2018 are mostly among the lower
  returns of 2018, and RICH dates of 2019 returned up to +225%.
- **The multiple ranked returns again.** Rank correlation with the two-year return: P/E -0.81 (-0.64 in 2014-2017, -0.47 in 2010-2013, -0.73 in 2008-2009). Within the two halves it is weaker: -0.31 before the Q1 FY20
  print and -0.51 after it. The adjusted gap had none overall (-0.06), +0.34 and +0.27 within the halves. The proxy composite ranked them backwards (-0.48): its best readings came at the top. Groups cut after
  seeing the outcomes:

  | P/E | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|
  | below 13x | 12 | +179.7% | 12 | 12 |
  | 13-16x | 66 | +129.8% | 66 | 66 |
  | 16-20x | 56 | +83.3% | 49 | 51 |
  | 20-25x | 32 | -15.7% | 4 | 6 |
  | 25x and above | 43 | -41.9% | 0 | 0 |

- **An EPS that stands still overstates the multiple, and here the call was right anyway.** From 2020-05-21 no guide existed. Fiscal 2019's and then fiscal 2020's EPS made the stock look dearer than its running
  earnings did. On the last four quarters' EPS ten dates of 2021 would have read CHEAP or FAIR; all 33 dates from 2021-05-20 returned -28% to -56%. A cheap multiple on peak earnings was no protection.
- **The extra week.** The 11 dates on Q4 FY18's +0.0% read RICH and returned +131% to +203%; on 13 weeks six would have read CHEAP. That is no reason to change a reading: every date of 2018 and 2019 won.
- **The withdrawal gap mattered little.** The eight dates on the withdrawn $6.85 returned +87% to +137%; seven read RICH on either EPS.
- **Tiers.** AVOID: median +30.9%, 72 of 148 cleared the hurdle. ACCUMULATE and BUY cleared it on all 38 dates, WATCHLIST on 21 of 23. The tier sorted better than the class, mostly because AVOID holds 2020 and 2021.
- **Robustness:** 15 of the 41 dates with a variant in another class held, and 73 of the 168 without one.
- **Landing.** The two-year price fell nearest XBULL on 128 dates, BASE and BEAR on 29 each and BULL on 23. In 2018-2019 it was XBULL on 95 of 104, in 2021 BEAR on 29 of 52.
- Neighbouring weeks overlap, so these are about two episodes, the climb and the fall, not 209 tests.
- **The kind held:** DURABLE, risk 2 then; DURABLE, risk 3 in the 2026 profile. Label only.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-04-22) | 11 | -27.3% | -35.4% to -19.7% | 0 | 0 | -36.2% | 11 |
| class FAIR, legacy tier WATCHLIST (2022-03-02 to 2022-05-13) | 5 | -22.9% | -27.2% to -17.1% | 0 | 0 | -38.7% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-03-11 to 2022-04-01) | 2 | -11.5% | -14.7% to -11.5% | 0 | 0 | -33.9% | 0 |
| class RICH, legacy tier WATCHLIST (2022-04-29 to 2022-04-29) | 1 | -24.7% | -24.7% to -24.7% | 0 | 0 | -39.7% | 1 |
| class RICH, legacy tier BUY (2022-05-19 to 2022-12-30) | 31 | -1.4% | -16.7% to +14.4% | 0 | 0 | -7.7% | 31 |
| class FAIR, legacy tier BUY (2022-06-17 to 2022-07-01) | 2 | +10.3% | +8.5% to +10.3% | 0 | 0 | -0.2% | 0 |
| FY21E $9.42 (FY20's) (2022-01-07 to 2022-02-25) | 8 | -28.1% | -35.4% to -19.7% | 0 | 0 | -35.4% | 8 |
| FY22E $13.56 (FY21's) (2022-03-02 to 2022-12-30) | 44 | -3.6% | -27.3% to +14.4% | 0 | 0 | -11.3% | 35 |
| latest print Q3 FY21 (2022-01-07 to 2022-02-25) | 8 | -28.1% | -35.4% to -19.7% | 0 | 0 | -35.4% | 8 |
| latest print Q4 FY21 (2022-03-02 to 2022-05-13) | 11 | -23.6% | -27.3% to -11.5% | 0 | 0 | -39.2% | 4 |
| latest print Q1 FY22 (2022-05-19 to 2022-08-12) | 13 | +5.1% | -16.7% to +10.3% | 0 | 0 | -10.0% | 11 |
| latest print Q2 FY22 (2022-08-18 to 2022-11-11) | 13 | -0.6% | -12.3% to +14.4% | 0 | 0 | -11.3% | 13 |
| latest print Q3 FY22 (2022-11-17 to 2022-12-30) | 7 | -3.6% | -15.0% to -1.4% | 0 | 0 | -1.0% | 7 |

Three years: 0 of 52 dates cleared the hurdle and 0 beat SPY (-56.4% to -17.8%).

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2023-01-06 to 2023-02-24) | 8 | -12.2% | -21.1% to -7.5% | 0 | 0 | -10.6% | 8 |
| class RICH, legacy tier AVOID (2023-03-01 to 2023-12-29) | 44 | -20.0% | -36.9% to -0.5% | 0 | 0 | -5.6% | 44 |
| FY22E $13.56 (FY21's) (2023-01-06 to 2023-02-24) | 8 | -12.2% | -21.1% to -7.5% | 0 | 0 | -10.6% | 8 |
| FY23E $8.25 (guide figure) (2023-03-01 to 2023-08-11) | 24 | -22.4% | -36.9% to -13.1% | 0 | 0 | -6.7% | 24 |
| FY23E $7.50 (guide figure) (2023-08-17 to 2023-12-29) | 20 | -15.2% | -28.9% to -0.5% | 0 | 0 | -3.1% | 20 |
| latest print Q3 FY22 (2023-01-06 to 2023-02-24) | 8 | -12.2% | -21.1% to -7.5% | 0 | 0 | -10.6% | 8 |
| latest print Q4 FY22 (2023-03-01 to 2023-05-12) | 11 | -32.1% | -36.9% to -18.1% | 0 | 0 | -12.4% | 11 |
| latest print Q1 FY23 (2023-05-18 to 2023-08-11) | 13 | -18.0% | -30.3% to -13.1% | 0 | 0 | -3.0% | 13 |
| latest print Q2 FY23 (2023-08-17 to 2023-11-10) | 13 | -12.9% | -20.8% to -0.5% | 0 | 0 | +0.3% | 13 |
| latest print Q3 FY23 (2023-11-16 to 2023-12-29) | 7 | -24.8% | -28.9% to -23.0% | 0 | 0 | -22.4% | 7 |

Three years: 5 of the 50 dates with a full horizon cleared the hurdle and 0 beat SPY (-30.3% to +62.9%).

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 50 | -4.3% | -27.5% to +40.5% | 3 | 4 | -27.3% | 46 |
| class RICH, legacy tier WATCHLIST (2024-11-21 to 2024-11-21) | 1 | +43.9% | +43.9% to +43.9% | 1 | 1 | +7.3% | 0 |
| FY23E $7.50 (guide figure) (2024-01-05 to 2024-03-01) | 9 | -18.6% | -21.1% to -13.0% | 0 | 0 | -31.2% | 9 |
| FY24E $9.10 (guide figure) (2024-03-06 to 2024-08-16) | 24 | -9.9% | -27.5% to +17.2% | 0 | 0 | -29.2% | 24 |
| FY24E $9.35 (guide figure) (2024-08-22 to 2024-11-15) | 13 | +8.4% | +2.7% to +14.7% | 0 | 0 | -22.6% | 13 |
| FY24E $8.60 (guide figure) (2024-11-21 to 2024-12-20) | 5 | +36.9% | +28.9% to +43.9% | 4 | 5 | +0.9% | 0 |
| latest print Q3 FY23 (2024-01-05 to 2024-03-01) | 9 | -18.6% | -21.1% to -13.0% | 0 | 0 | -31.2% | 9 |
| latest print Q4 FY23 (2024-03-06 to 2024-05-17) | 11 | -21.2% | -27.5% to -12.7% | 0 | 0 | -39.6% | 11 |
| latest print Q1 FY24 (2024-05-23 to 2024-08-16) | 13 | -2.1% | -12.8% to +17.2% | 0 | 0 | -27.2% | 13 |
| latest print Q2 FY24 (2024-08-22 to 2024-11-15) | 13 | +8.4% | +2.7% to +14.7% | 0 | 0 | -22.6% | 13 |
| latest print Q3 FY24 (2024-11-21 to 2024-12-20) | 5 | +36.9% | +28.9% to +43.9% | 4 | 5 | +0.9% | 0 |

Three years: no date has a full horizon yet. One date of the year, 2024-12-27, has no two-year horizon either.

## What the 2022-2026 labels suggest (hypotheses only)

- **Scored so far: 155 of 259 dates,** to 2024-12-20. The other 104 have no two-year return; the last 52 have no one-year return.
- **RICH held on 141 of 146 dates,** all 43 of 2022 and all 52 of 2023 included. The five misses are the last five, from 2024-11-21, after the stock lost a fifth in the week of the Q3 FY24 release. FAIR held on none of nine (spring 2022, -11%
  to -27%, and two dates of June and July 2022 that trailed SPY by about 40 points). No scored date is CHEAP.
- **The margin guide earned its place here, and that is one case.** From 2022-05-19 to 2023-02-24 the 6% guide made 39 of 41 dates RICH; without it 40 would have read CHEAP, on a $13.56 that the year didn't come near ($6.02). All 41 trailed
  SPY by 29 to 74 points, with a median return of -3.5%. The reading was taken from LOW's 2021, before any outcome, by a builder who knew how the year ended.
- **The tier and the class disagreed, and the class was right.** BUY on those same dates: median -3.5%, none of 41 cleared the hurdle. The standing $13.56 made the floor and the BULL price look close.
- **One bad year sets the BEAR case for a decade.** From 2023-03-01 BEAR is -55.6% a year, a price of about $20, which no two-year path came near. It keeps Ratio B high and most dates at AVOID.
- **The multiple ranked returns once more.** Rank correlation with the two-year return: P/E -0.69 (-0.92 to February 2023, -0.70 after), adjusted gap +0.40, proxy composite -0.17. A low multiple still didn't win: the 40 dates below 13x
  returned a median of -2.6%, none cleared the hurdle.
- **2025, one year only (52 dates).** CHEAP: nine dates, +28% to +85%, eight beat SPY. FAIR: 22, median +69%, 20 beat it. RICH: 21, median +7%, ten beat it. The order of CHEAP and FAIR is reversed, and two years may change all of it.
- **Robustness said little.** 63 of the 73 scored dates with a variant in another class held, and 78 of the 82 without one.
- **Landing.** The two-year price fell nearest BASE on 98 dates, BEAR on 53 and BULL on 4.
- Neighbouring weeks overlap: the scored dates are about two episodes, the long fall and the first weeks of the rebound.
- **The kind held:** DURABLE, risk 2 then; DURABLE, risk 3 in the 2026 profile. Label only.

## Across 2008-2026

990 dates, none refused; 886 have a two-year return (to 2024-12-20). The tables come from `python3 retro/tools/all_years_summary.py TGT --tables`.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 299 | 124 (41%) | 41% | +20.1% | -8.5 | 36% |
| FAIR | 20 | 2 (10%) | 27% | +2.8% | -26.6 | 15% |
| RICH | 567 | 330 (58%) | 59% | +11.3% | -14.1 | 41% |
| All | 886 | 456 (51%) |  | +15.3% | -10.9 | 39% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 30.06-57.26 | 52/0/0 | +8.1% | +19.1 | 12 | 52 of 52 |
| 2009 | 25.65-50.08 | 53/0/0 | +21.8% | -6.9 | 17 | 21 of 53 |
| 2010 | 48.64-60.26 | 48/2/2 | +13.3% | -10.6 | 0 | 3 of 52 |
| 2011 | 46.33-55.73 | 52/0/0 | +34.5% | +2.2 | 29 | 32 of 52 |
| 2012 | 48.95-65.44 | 51/1/0 | +7.6% | -35.4 | 2 | 2 of 52 |
| 2013 | 60.07-72.56 | 20/0/33 | +24.0% | -9.9 | 1 | 17 of 53 |
| 2014 | 55.99-75.06 | 0/0/51 | +26.9% | +15.6 | 19 | 3 of 51 |
| 2015 | 70.55-84.69 | 0/0/53 | -20.8% | -44.3 | 0 | 53 of 53 |
| 2016 | 66.53-82.76 | 3/3/46 | +12.8% | -22.1 | 5 | 41 of 52 |
| 2017 | 50.76-71.44 | 6/1/45 | +62.8% | +38.6 | 44 | 3 of 52 |
| 2018 | 61.13-88.74 | 13/1/38 | +68.4% | +51.6 | 52 | 13 of 52 |
| 2019 | 66.43-129.21 | 1/0/51 | +161.5% | +117.5 | 52 | 1 of 52 |
| 2020 | 92.57-179.77 | 0/1/52 | +32.6% | +1.6 | 27 | 22 of 53 |
| 2021 | 173.61-261.54 | 0/2/50 | -39.4% | -43.5 | 0 | 52 of 52 |
| 2022 | 139.30-241.68 | 0/9/43 | -7.2% | -44.9 | 0 | 43 of 52 |
| 2023 | 105.01-176.76 | 0/0/52 | -19.0% | -69.2 | 0 | 52 of 52 |
| 2024 | 121.59-177.21 | 0/0/51 | -4.3% | -41.3 | 4 | 46 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 345 | +16.9% | -11.0 | 34% |
| tier ACCUMULATE | 60 | +59.6% | +34.6 | 63% |
| tier WATCHLIST | 131 | +31.4% | +12.8 | 64% |
| tier AVOID | 350 | -7.5% | -32.5 | 30% |
| price below the EPP floor | 185 | +21.1% | -2.4 | 49% |
| price above the EPP floor | 701 | +14.3% | -12.3 | 36% |
| CHEAP on the highest EPS of the history | 174 | +25.4% | +10.3 | 57% |
| CHEAP on a lower EPS | 125 | +14.1% | -11.8 | 7% |
| label holds in every robustness variant | 617 | +20.1% | -5.1 | 46% |
| label changes in some variant | 269 | +12.1% | -16.3 | 22% |

What the nineteen years say (hindsight, hypotheses only):

- **The labels added nothing over a constant call.** CHEAP was right on 41% of its dates, the same as CHEAP on every date. RICH was right on 58%, against 59% for RICH on every date. FAIR was right on 2 of 20.
- **RICH is two stories.** It was right in 2015, 2016 and 2021 to 2024, and wrong through 2014 and from 2017 into 2020, when the stock went from about $51 to as much as $180. CHEAP was right in 2008 and 2011 and mostly wrong in 2010, 2012 and
  2013: Target trailed the index on 61% of all dates, and a low multiple of its own past was not enough.
- **Within a year, price levels ranked best.** The gap to the EPP floor had the useful sign in all 17 years (-0.34 over all dates), the entry price and Ratio B in 16, the P/E percentile and the adjusted gap in 15. Across years they were much
  weaker (the adjusted gap 0.00). The proxy composite had the wrong sign in nine of 17 years and over all dates (-0.32): Target's operating signals were best near the tops.
- **Below the floor was not a signal on its own.** Those 185 dates beat SPY 49% of the time, against 36% above it: 51 of 51 in 2008, 25 of 45 in 2011, none of 44 in 2012 and 2022.
- **CHEAP worked on peak earnings, not after a fall.** With the highest EPS of its history in use it beat SPY on 100 of 174 dates; with a lower EPS on 9 of 125.
- **The tiers in the middle did best.** ACCUMULATE had a median of +59.6% and WATCHLIST +31.4%, BUY +16.9% and AVOID -7.5%. AVOID is the only tier that sorted in the direction of its name.
- **Three choices of encoding carried most of the classes:** the ten-year window (10 to 108 classes in each range on five years), the EPS basis before 2015, and the margin guide of 2022.
- To test on other tickers and periods, never here: whether a margin guide next to a standing EPS is worth reading; whether one collapsed year should set BEAR for ten years; whether CHEAP needs an EPS at its high.
- **The last date, 2026-12-18, is CHEAP and ACCUMULATE** at $166.83. It has no outcome. It rests on tariff refunds in the EPS guide and in the margin: without them the date reads RICH.
