# TGT retrospective findings (hindsight)

Patterns in `outcome.json` for the TGT weekly dates: 105 from 2008-01-04 to 2009-12-31, then 209 to 2013-12-31 (from "2010-2013" on). They are **labels and hypotheses**: never feed them back into the method or the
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
