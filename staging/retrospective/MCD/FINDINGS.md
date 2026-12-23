# MCD retrospective findings (hindsight)

Patterns in `outcome.json` for the 731 MCD weekly dates, 2008-01-04 to 2021-12-31. They are **labels and hypotheses**: never feed them back into the method or the
fact sheet, and never into another ticker's. The batch of 2008-2009 was scored on 2026-12-23, after its build, validation outputs, README section and firewall result were
committed and pushed (116931086, d1e959461, fc981bb2b). The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`) was first seen there.
The hurdle is 15% a year, +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat SPY, RICH should miss the hurdle and trail SPY, FAIR should land within
15 points of SPY. The year tables come from `retro/generators/mcd/findings_tables.py 2008,2009`.
The batch of 2010-2013 (209 dates, below) was scored the same day under the same order: models 2db406235, README section and firewall result committed and pushed before the first outcome.
So was the batch of 2014-2017 (208 dates, below): models af9e675d1, README section afd3ff0c4, firewall result 5ade32c34.
So was the batch of 2018-2021 (209 dates, at the end): models 44bff50f0, README section f416360ba, firewall result 94b042dbc.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-01-25) | 4 | +23.4% | +16.5% to +25.9% | 0 | 4 | +6.5% | 0 |
| class CHEAP, legacy tier BUY (2008-01-29 to 2008-11-21) | 25 | +28.2% | +19.7% to +52.0% | 6 | 24 | +8.5% | 25 |
| class FAIR, legacy tier ACCUMULATE (2008-05-02 to 2008-12-26) | 10 | +31.4% | +21.3% to +35.1% | 3 | 7 | +8.3% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2008-05-09 to 2008-11-28) | 6 | +26.6% | +20.1% to +41.5% | 2 | 6 | +8.6% | 6 |
| class FAIR, legacy tier WATCHLIST (2008-08-08 to 2008-12-05) | 7 | +22.7% | +15.4% to +34.0% | 1 | 6 | +2.5% | 1 |
| FY07E $2.30 (FY06's) (2008-01-04 to 2008-01-25) | 4 | +23.4% | +16.5% to +25.9% | 0 | 4 | +6.5% | 0 |
| FY08E $3.23 (FY07's) (2008-01-29 to 2008-12-26) | 48 | +26.7% | +15.4% to +52.0% | 12 | 43 | +7.8% | 34 |
| latest print Q3 FY07 (2008-01-04 to 2008-01-25) | 4 | +23.4% | +16.5% to +25.9% | 0 | 4 | +6.5% | 0 |
| latest print Q4 FY07 (2008-01-29 to 2008-04-18) | 12 | +28.2% | +19.7% to +30.9% | 0 | 12 | +7.3% | 12 |
| latest print Q1 FY08 (2008-04-23 to 2008-07-18) | 13 | +22.7% | +20.1% to +28.8% | 0 | 13 | +4.4% | 10 |
| latest print Q2 FY08 (2008-07-24 to 2008-10-17) | 13 | +25.2% | +15.4% to +51.8% | 2 | 13 | +5.1% | 3 |
| latest print Q3 FY08 (2008-10-23 to 2008-12-26) | 10 | +41.5% | +33.1% to +52.0% | 10 | 5 | +18.3% | 9 |

Three years: 26 of 52 dates cleared the hurdle and all 52 beat SPY (+34.8% to +82.5%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2009-01-02 to 2009-01-02) | 1 | +27.2% | +27.2% to +27.2% | 0 | 0 | +11.2% | 1 |
| class FAIR, legacy tier ACCUMULATE (2009-01-09 to 2009-01-16) | 2 | +31.3% | +31.0% to +31.3% | 0 | 0 | +19.6% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2009-01-23 to 2009-01-23) | 1 | +36.7% | +36.7% to +36.7% | 1 | 0 | +23.4% | 1 |
| class CHEAP, legacy tier BUY (2009-01-27 to 2009-12-31) | 49 | +57.0% | +34.0% to +68.4% | 49 | 31 | +34.2% | 49 |
| FY08E $3.23 (FY07's) (2009-01-02 to 2009-01-23) | 4 | +31.3% | +27.2% to +36.7% | 1 | 0 | +19.6% | 2 |
| FY09E $3.76 (FY08's) (2009-01-27 to 2009-12-31) | 49 | +57.0% | +34.0% to +68.4% | 49 | 31 | +34.2% | 49 |
| latest print Q3 FY08 (2009-01-02 to 2009-01-23) | 4 | +31.3% | +27.2% to +36.7% | 1 | 0 | +19.6% | 2 |
| latest print Q4 FY08 (2009-01-27 to 2009-04-17) | 12 | +45.5% | +34.0% to +54.9% | 12 | 0 | +32.7% | 12 |
| latest print Q1 FY09 (2009-04-23 to 2009-07-17) | 13 | +51.5% | +42.1% to +59.3% | 13 | 7 | +33.0% | 13 |
| latest print Q2 FY09 (2009-07-24 to 2009-10-16) | 13 | +63.1% | +60.9% to +67.6% | 13 | 13 | +40.8% | 13 |
| latest print Q3 FY09 (2009-10-23 to 2009-12-31) | 11 | +63.2% | +51.2% to +68.4% | 11 | 11 | +33.8% | 11 |

Three years: 50 of 53 dates cleared the hurdle and 52 beat SPY (+44.8% to +105.2%).

## What the labels of 2008-2009 suggest (hypotheses only)

- **Every CHEAP date held, and so would most calls on this stock.** All 81 CHEAP dates cleared the hurdle or beat SPY. But no date of the 105 lost money over two years (+15.4% to +68.4%, median +41.6%), 62 cleared
  the hurdle and 78 beat SPY. The class did not have to be right to hold.
- **The four RICH calls were wrong on the test.** They returned +16.5% to +25.9%, under the +32.2% hurdle, but each beat SPY by a wide margin. They rested on 2006's $2.30, a year old, in the last weeks before the 2007 results.
- **FAIR was right about the level and missed the comparison.** The 20 FAIR dates have the lowest returns after RICH (median +25.4%); 4 cleared the hurdle, 13 beat SPY, and only 4 landed within 15 points of it.
- **The multiple ranked the two-year returns.** By price over the EPS in force (groups cut after seeing the outcomes):

  | P/E | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|
  | below 15x | 19 | +57.9% | 19 | 10 |
  | 15-16x | 22 | +51.8% | 21 | 13 |
  | 16-18x | 33 | +36.7% | 17 | 31 |
  | 18x and above | 31 | +25.0% | 5 | 24 |

  Rank correlation with the two-year return: P/E -0.75, adjusted gap +0.33, proxy composite -0.21. Much of it is the step in the anchor: within the 49 dates of 2009 on $3.76 the P/E correlation is +0.10. Neighbouring weeks
  overlap, so this is close to one episode, not 105 tests.
- **Return and excess return point opposite ways.** The dates of 2008-11-21 to 2009-04-23 earned +27% to +55% and nearly all trailed SPY, by up to 44 points: a stock that falls little also rebounds less. SPY's low of March 2009 decided this, not anything in the models.
- **The operating signals did not rank returns.** The composite was 2.40-3.05, and its weakest print (Q1 FY09) was followed by a median +51.5%.
- **Robustness flagged the thin calls.** Where all eight variants agreed (33 dates) every call held; with two states 44 of 49; with all three 8 of 23.
- **The largest encoding call moves the labels in the direction a hindsight-driven choice would.** At the reported $1.93 for 2007 the 52 dates from 2008-01-29 to 2009-01-23 would read RICH, and 49 of them cleared the hurdle or beat SPY.
  The rule and its source date from before the outcome (retro/README.md, "MCD"), but a user of this archive should know that the good record of 2008 hangs on it.
- **Drawdowns** on the way were -9.5% to -22.9%. **Landing:** the two-year price fell nearest BULL on 57 dates and BASE on 48.
- **The kind held:** DURABLE, risk 2 then; DURABLE, risk 1 in the 2026 profile. Label only.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-07-02) | 19 | +55.0% | +37.0% to +70.4% | 19 | 19 | +36.4% | 19 |
| class CHEAP, legacy tier ACCUMULATE (2010-04-09 to 2010-07-09) | 4 | +47.1% | +37.1% to +51.2% | 4 | 4 | +32.4% | 4 |
| class FAIR, legacy tier ACCUMULATE (2010-04-22 to 2010-08-06) | 8 | +36.4% | +31.8% to +45.0% | 6 | 8 | +33.3% | 6 |
| class FAIR, legacy tier WATCHLIST (2010-08-13 to 2010-12-31) | 10 | +28.7% | +21.1% to +31.8% | 0 | 2 | +25.2% | 10 |
| class RICH, legacy tier AVOID (2010-10-15 to 2010-12-23) | 11 | +18.2% | +13.4% to +27.4% | 0 | 4 | +19.7% | 7 |
| FY09E $3.76 (FY08's) (2010-01-08 to 2010-01-15) | 2 | +70.4% | +68.8% to +70.4% | 2 | 2 | +36.5% | 2 |
| FY10E $4.11 (FY09's) (2010-01-22 to 2010-12-31) | 50 | +36.4% | +13.4% to +68.1% | 27 | 35 | +31.6% | 44 |
| latest print Q3 FY09 (2010-01-08 to 2010-01-15) | 2 | +70.4% | +68.8% to +70.4% | 2 | 2 | +36.5% | 2 |
| latest print Q4 FY09 (2010-01-22 to 2010-04-16) | 13 | +61.8% | +47.1% to +68.1% | 13 | 13 | +34.8% | 13 |
| latest print Q1 FY10 (2010-04-22 to 2010-07-16) | 13 | +38.3% | +31.8% to +47.7% | 12 | 13 | +34.5% | 11 |
| latest print Q2 FY10 (2010-07-23 to 2010-10-15) | 13 | +29.4% | +26.2% to +35.4% | 2 | 5 | +26.0% | 12 |
| latest print Q3 FY10 (2010-10-22 to 2010-12-31) | 11 | +18.2% | +13.4% to +24.2% | 0 | 4 | +19.7% | 8 |

Three years: 28 of 52 dates cleared the hurdle and 22 beat SPY (+31.5% to +64.3%).

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2011-01-07 to 2011-06-10) | 8 | +31.0% | +28.7% to +37.6% | 2 | 6 | +17.3% | 7 |
| class FAIR, legacy tier ACCUMULATE (2011-01-25 to 2011-04-21) | 9 | +36.1% | +30.4% to +40.8% | 6 | 9 | +20.4% | 5 |
| class CHEAP, legacy tier ACCUMULATE (2011-02-04 to 2011-03-25) | 3 | +35.6% | +35.0% to +37.9% | 3 | 3 | +23.0% | 3 |
| class CHEAP, legacy tier BUY (2011-03-18 to 2011-03-18) | 1 | +42.7% | +42.7% to +42.7% | 1 | 1 | +25.3% | 1 |
| class RICH, legacy tier WATCHLIST (2011-05-20 to 2011-06-24) | 4 | +28.9% | +25.9% to +30.1% | 0 | 2 | +13.4% | 2 |
| class RICH, legacy tier AVOID (2011-07-01 to 2011-12-30) | 27 | +13.8% | +2.1% to +24.6% | 0 | 0 | +6.2% | 27 |
| FY10E $4.11 (FY09's) (2011-01-07 to 2011-01-21) | 3 | +30.2% | +29.5% to +30.9% | 0 | 3 | +24.2% | 3 |
| FY11E $4.58 (FY10's) (2011-01-25 to 2011-12-30) | 49 | +23.4% | +2.1% to +42.7% | 12 | 18 | +9.8% | 42 |
| latest print Q3 FY10 (2011-01-07 to 2011-01-21) | 3 | +30.2% | +29.5% to +30.9% | 0 | 3 | +24.2% | 3 |
| latest print Q4 FY10 (2011-01-25 to 2011-04-15) | 12 | +36.1% | +30.4% to +42.7% | 9 | 12 | +20.5% | 9 |
| latest print Q1 FY11 (2011-04-21 to 2011-07-15) | 13 | +28.9% | +23.2% to +37.6% | 3 | 6 | +14.0% | 9 |
| latest print Q2 FY11 (2011-07-22 to 2011-10-14) | 13 | +16.6% | +11.9% to +23.4% | 0 | 0 | +8.6% | 13 |
| latest print Q3 FY11 (2011-10-21 to 2011-12-30) | 11 | +8.5% | +2.1% to +13.8% | 0 | 0 | +1.3% | 11 |

Three years: 0 of 52 dates cleared the hurdle and 0 beat SPY (+0.5% to +45.3%).

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-01-06 to 2012-04-05) | 12 | +1.8% | -1.0% to +6.2% | 0 | 0 | -2.0% | 12 |
| class FAIR, legacy tier WATCHLIST (2012-03-09 to 2012-07-20) | 11 | +12.2% | +4.9% to +18.7% | 0 | 0 | +2.0% | 0 |
| class FAIR, legacy tier ACCUMULATE (2012-05-18 to 2012-07-06) | 2 | +21.6% | +19.6% to +21.6% | 0 | 0 | +8.8% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2012-06-01 to 2012-06-29) | 4 | +23.3% | +21.6% to +24.1% | 0 | 0 | +11.0% | 0 |
| class RICH, legacy tier ACCUMULATE (2012-07-24 to 2012-12-28) | 16 | +14.5% | +9.2% to +19.7% | 0 | 0 | +10.4% | 16 |
| class RICH, legacy tier WATCHLIST (2012-09-07 to 2012-10-12) | 6 | +9.2% | +6.6% to +11.2% | 0 | 0 | +6.0% | 6 |
| class RICH, legacy tier BUY (2012-11-16 to 2012-11-16) | 1 | +21.9% | +21.9% to +21.9% | 0 | 0 | +14.9% | 1 |
| FY11E $4.58 (FY10's) (2012-01-06 to 2012-01-20) | 3 | +0.5% | -0.8% to +1.2% | 0 | 0 | -3.2% | 3 |
| FY12E $5.27 (FY11's) (2012-01-25 to 2012-12-28) | 49 | +12.2% | -1.0% to +24.1% | 0 | 0 | +6.9% | 32 |
| latest print Q3 FY11 (2012-01-06 to 2012-01-20) | 3 | +0.5% | -0.8% to +1.2% | 0 | 0 | -3.2% | 3 |
| latest print Q4 FY11 (2012-01-25 to 2012-04-13) | 12 | +4.9% | -1.0% to +8.7% | 0 | 0 | -1.3% | 9 |
| latest print Q1 FY12 (2012-04-20 to 2012-07-20) | 14 | +18.7% | +9.7% to +24.1% | 0 | 0 | +7.7% | 0 |
| latest print Q2 FY12 (2012-07-24 to 2012-10-12) | 12 | +11.8% | +6.6% to +15.3% | 0 | 0 | +8.7% | 12 |
| latest print Q3 FY12 (2012-10-19 to 2012-12-28) | 11 | +15.5% | +9.2% to +21.9% | 0 | 0 | +11.0% | 11 |

Three years: 0 of 52 dates cleared the hurdle and 0 beat SPY (-1.6% to +46.8%).

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2013-01-04 to 2013-11-22) | 19 | +3.9% | +0.9% to +22.7% | 0 | 1 | -3.9% | 18 |
| class RICH, legacy tier WATCHLIST (2013-01-11 to 2013-05-03) | 9 | +5.6% | +0.7% to +8.7% | 0 | 0 | +1.3% | 9 |
| class RICH, legacy tier BUY (2013-03-01 to 2013-12-31) | 25 | +12.4% | +5.4% to +30.0% | 0 | 9 | +0.4% | 16 |
| FY12E $5.27 (FY11's) (2013-01-04 to 2013-01-18) | 3 | +8.6% | +6.1% to +10.9% | 0 | 0 | +5.0% | 3 |
| FY13E $5.36 (FY12's) (2013-01-24 to 2013-12-31) | 50 | +6.9% | +0.7% to +30.0% | 0 | 10 | -1.0% | 40 |
| latest print Q3 FY12 (2013-01-04 to 2013-01-18) | 3 | +8.6% | +6.1% to +10.9% | 0 | 0 | +5.0% | 3 |
| latest print Q4 FY12 (2013-01-24 to 2013-04-12) | 12 | +4.3% | +0.7% to +10.1% | 0 | 0 | +0.2% | 12 |
| latest print Q1 FY13 (2013-04-19 to 2013-07-19) | 14 | +3.9% | +1.3% to +6.1% | 0 | 0 | -4.4% | 14 |
| latest print Q2 FY13 (2013-07-23 to 2013-10-18) | 13 | +8.1% | +5.4% to +17.1% | 0 | 0 | -0.9% | 13 |
| latest print Q3 FY13 (2013-10-22 to 2013-12-31) | 11 | +24.2% | +20.3% to +30.0% | 0 | 10 | +1.3% | 1 |

Three years: 0 of 53 dates cleared the hurdle and 21 beat SPY (+25.9% to +43.0%).

## What the labels of 2010-2013 suggest (hypotheses only)

- **The classes came out in order, which 2008-2009 could not show.** Two years on:

  | Class | Dates | Median 2-yr return | Range | Cleared the hurdle | Beat SPY | Call held |
  |---|---|---|---|---|---|---|
  | CHEAP | 31 | +47.1% | +21.6% to +70.4% | 27 | 27 | 27 |
  | FAIR | 48 | +30.3% | +4.9% to +45.0% | 14 | 25 | 28 |
  | RICH | 130 | +10.3% | -1.0% to +30.1% | 0 | 16 | 114 |

  169 of 209 calls held. No RICH date cleared +32.2%. But RICH was not a loss: only two dates (January and February 2012) ended below zero, by 1% or less, and three years on the 130 RICH dates have a median of +30.9%.
- **This is close to one episode, not 209 tests.** The stock rose from $62 to about $100 by early 2012 and then moved sideways while SPY rose. CHEAP sits almost wholly in 2010 (23 of 31), RICH in the flat years. Any rule that turned cautious as the P/E rose
  would have scored well.
- **The multiple did the ranking again, and it held inside each year.** By price over the EPS in force (groups cut after seeing the outcomes):

  | P/E | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|
  | below 16x | 10 | +63.9% | 9 | 9 |
  | 16-17x | 47 | +35.0% | 25 | 29 |
  | 17-18x | 49 | +15.5% | 7 | 13 |
  | 18-19x | 71 | +9.7% | 0 | 17 |
  | 19x and above | 32 | +11.8% | 0 | 0 |

  Rank correlation with the two-year return: P/E -0.63 (-0.93, -0.96, -0.83 and -0.58 within 2010 to 2013), its own percentile -0.84, adjusted gap +0.64, Ratio B -0.40, proxy composite +0.26.
- **The operating signals did not lead.** Within 2010, 2011 and 2012 the composite ranks the returns the wrong way (-0.64, -0.59, -0.17). Its best print (Q1 2012: comparable sales +7.3%, composite 3.20) was followed by a median +18.7% with no date of 14 ahead of SPY.
- **CHEAP failed once, on that print.** The four CHEAP dates of June 2012 returned +21.6% to +24.1% and trailed SPY. The BASE rate of +10.3% came from a leap-year quarter's revenue growth and fell to +7.3% and +6.3% with the next two.
- **The legacy tier misled where it parted from the class.** The 25 BUY dates of 2013, all RICH, returned a median +12.4%; none cleared the hurdle and 9 beat SPY. The tier rested on a flat BEAR and an 18% BULL that appeared when 2002 left the ten years.
  Within 2013 it still ranked above the other tiers (+12.4% against +4.1%), mostly because the last eleven dates were followed by a rally.
- **RICH ended wrong.** From the Q3 2013 print (11 dates) the return was +20.3% to +30.0%, 10 of 11 beat SPY and one call held. Before that, all 65 RICH dates from 2012-07-24 to 2013-10-18 held.
- **The encoding calls move the labels in the direction a hindsight-driven choice would,** as in 2008-2009. Of the 209 calls 169 held; with 2007 at the reported $1.93 it would be 146, with 1998, 2001 and 2002 as reported 116, with the last four quarters'
  EPS as the anchor 160, with 2009 stripped of its listed gains 161. The rules and their sources date from before the outcomes, and the first two from the range before, but the record above depends on them.
- **Robustness:** where all eight variants agreed (63 dates) 53 calls held; with two states 63 of 74; with all three 53 of 72.
- **Drawdowns** on the way were -9.5% to -17.4%. **Landing:** the two-year price fell nearest BASE on 105 dates and BULL on 104.
- **The kind held:** DURABLE, risk 2 then; DURABLE, risk 1 in the 2026 profile. Label only.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2014-01-10 to 2014-12-26) | 31 | +31.1% | +26.0% to +42.1% | 11 | 31 | +24.2% | 0 |
| class RICH, legacy tier ACCUMULATE (2014-03-14 to 2014-11-28) | 12 | +32.9% | +26.0% to +37.3% | 6 | 12 | +11.7% | 0 |
| class RICH, legacy tier WATCHLIST (2014-05-02 to 2014-06-27) | 8 | +27.8% | +21.4% to +33.7% | 3 | 8 | +9.5% | 0 |
| FY13E $5.36 (FY12's) (2014-01-10 to 2014-01-17) | 2 | +28.4% | +27.6% to +28.4% | 0 | 2 | +6.7% | 0 |
| FY14E $5.55 (FY13's) (2014-01-24 to 2014-12-26) | 49 | +31.7% | +21.4% to +42.1% | 20 | 49 | +13.7% | 0 |
| latest print Q3 FY13 (2014-01-10 to 2014-01-17) | 2 | +28.4% | +27.6% to +28.4% | 0 | 2 | +6.7% | 0 |
| latest print Q4 FY13 (2014-01-24 to 2014-04-17) | 13 | +32.9% | +27.3% to +38.6% | 8 | 13 | +7.9% | 0 |
| latest print Q1 FY14 (2014-04-23 to 2014-07-18) | 13 | +28.4% | +21.4% to +33.7% | 4 | 13 | +9.6% | 0 |
| latest print Q2 FY14 (2014-07-23 to 2014-10-17) | 13 | +31.7% | +28.2% to +41.7% | 4 | 13 | +25.2% | 0 |
| latest print Q3 FY14 (2014-10-22 to 2014-12-26) | 10 | +32.1% | +26.0% to +42.1% | 4 | 10 | +26.7% | 0 |

Three years: 33 of 51 dates cleared the hurdle and all 51 beat SPY (+36.3% to +102.1%).

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2015-01-02 to 2015-01-16) | 3 | +38.1% | +36.8% to +40.5% | 3 | 3 | +29.0% | 0 |
| class RICH, legacy tier AVOID (2015-01-23 to 2015-12-31) | 50 | +56.5% | +35.6% to +76.2% | 50 | 50 | +28.3% | 0 |
| FY14E $5.55 (FY13's) (2015-01-02 to 2015-01-16) | 3 | +38.1% | +36.8% to +40.5% | 3 | 3 | +29.0% | 0 |
| FY15E $4.82 (FY14's) (2015-01-23 to 2015-12-31) | 50 | +56.5% | +35.6% to +76.2% | 50 | 50 | +28.3% | 0 |
| latest print Q3 FY14 (2015-01-02 to 2015-01-16) | 3 | +38.1% | +36.8% to +40.5% | 3 | 3 | +29.0% | 0 |
| latest print Q4 FY14 (2015-01-23 to 2015-04-17) | 13 | +40.2% | +35.6% to +46.0% | 13 | 13 | +26.1% | 0 |
| latest print Q1 FY15 (2015-04-23 to 2015-07-17) | 13 | +63.8% | +44.9% to +67.5% | 13 | 13 | +29.4% | 0 |
| latest print Q2 FY15 (2015-07-24 to 2015-10-16) | 13 | +65.7% | +62.9% to +76.2% | 13 | 13 | +35.1% | 0 |
| latest print Q3 FY15 (2015-10-23 to 2015-12-31) | 11 | +53.5% | +50.8% to +58.9% | 11 | 11 | +25.7% | 0 |

Three years: all 53 dates cleared the hurdle and beat SPY (+53.4% to +109.6%).

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +45.3% | +29.1% to +69.6% | 47 | 40 | +34.3% | 3 |
| FY15E $4.82 (FY14's) (2016-01-08 to 2016-01-22) | 3 | +57.1% | +55.1% to +57.2% | 3 | 3 | +29.6% | 0 |
| FY16E $4.80 (FY15's) (2016-01-26 to 2016-12-30) | 49 | +44.3% | +29.1% to +69.6% | 44 | 37 | +34.6% | 3 |
| latest print Q3 FY15 (2016-01-08 to 2016-01-22) | 3 | +57.1% | +55.1% to +57.2% | 3 | 3 | +29.6% | 0 |
| latest print Q4 FY15 (2016-01-26 to 2016-04-15) | 12 | +36.9% | +29.1% to +54.3% | 9 | 4 | +28.8% | 1 |
| latest print Q1 FY16 (2016-04-22 to 2016-07-22) | 14 | +37.5% | +29.2% to +44.3% | 12 | 10 | +31.8% | 2 |
| latest print Q2 FY16 (2016-07-27 to 2016-10-14) | 12 | +46.8% | +37.5% to +53.7% | 12 | 12 | +41.9% | 0 |
| latest print Q3 FY16 (2016-10-21 to 2016-12-30) | 11 | +57.5% | +47.9% to +69.6% | 11 | 11 | +37.5% | 0 |

Three years: all 52 dates cleared the hurdle and beat SPY (+57.4% to +100.8%).

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +42.6% | +17.7% to +61.4% | 40 | 43 | +19.0% | 9 |
| FY16E $4.80 (FY15's) (2017-01-06 to 2017-01-20) | 3 | +55.9% | +54.3% to +56.7% | 3 | 3 | +36.8% | 0 |
| FY17E $5.44 (FY16's) (2017-01-24 to 2017-12-29) | 49 | +41.6% | +17.7% to +61.4% | 37 | 40 | +18.4% | 9 |
| latest print Q3 FY16 (2017-01-06 to 2017-01-20) | 3 | +55.9% | +54.3% to +56.7% | 3 | 3 | +36.8% | 0 |
| latest print Q4 FY16 (2017-01-24 to 2017-04-21) | 13 | +50.8% | +45.3% to +61.4% | 13 | 13 | +31.4% | 0 |
| latest print Q1 FY17 (2017-04-26 to 2017-07-21) | 13 | +41.1% | +34.5% to +46.0% | 13 | 13 | +17.0% | 0 |
| latest print Q2 FY17 (2017-07-26 to 2017-10-20) | 13 | +41.6% | +30.6% to +46.0% | 11 | 13 | +18.4% | 0 |
| latest print Q3 FY17 (2017-10-25 to 2017-12-29) | 10 | +20.2% | +17.7% to +24.3% | 0 | 1 | +16.4% | 9 |

Three years: 10 of 52 dates cleared the hurdle and 31 beat SPY (+24.9% to +85.0%).

## What the labels of 2014-2017 suggest (hypotheses only)

- **RICH was wrong for almost four years.** All 208 dates read RICH; 12 calls held. The dates returned +17.7% to +76.2% over two years (median +41.1%); 160 cleared the hurdle, 187 beat SPY and none lost money. Three years on the median is +70.1%.
  The run of failures begins in the last weeks of 2013 (10 of the 11 dates on the Q3 2013 print).
- **The rule that worked in 2010-2013 failed on the same stock.** In 2011-2013 a P/E above its own ten-year range came before a flat price. From 2014 the P/E went from 17x to 32x and the price followed. A percentile of the stock's own
  history cannot see a change in the level the market pays for it. Which of the two a high multiple announces was not visible in the class.
- **The multiple ranked returns inside a year at best.** Rank correlation of P/E with the two-year return: -0.30, +0.17, -0.70 and -0.86 within 2014 to 2017, and +0.09 over all 208 dates (2008-2009 -0.75, 2010-2013 -0.63).

  | P/E | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY | Call held |
  |---|---|---|---|---|---|
  | below 17x | 16 | +33.7% | 10 | 16 | 0 |
  | 17-18x | 26 | +30.8% | 9 | 26 | 0 |
  | 18-21x | 49 | +44.9% | 41 | 49 | 0 |
  | 21-25x | 52 | +51.8% | 52 | 48 | 0 |
  | 25-28x | 36 | +40.0% | 31 | 28 | 3 |
  | 28x and above | 29 | +37.6% | 17 | 20 | 9 |

  (Groups cut after seeing the outcomes.)
- **The best entries came while the reported numbers were at their worst, and the composite did not show it.** The dates on the Q1 and Q2 2015 prints (comparable sales -2.3% and -0.7%, composite 1.35 and 1.70) have the highest medians, +63.8% and +65.7%. They
  came mostly after the turnaround plan was announced (2015-05-04) and all before the first positive quarter (Q3 2015, +4.0%). The composite's correlation with the return is -0.01.
- **AVOID was the best tier and BUY among the weaker ones,** the reverse of its purpose: median +46.0% on 154 AVOID dates against +31.7% on 34 BUY dates. AVOID began when 2014's fall in EPS entered BEAR, close to the low in earnings.
- **The calls that held are the last ones.** Nine of the ten dates on the Q3 2017 print (30-32x) held, with +17.7% to +24.3%; the other three are single weeks of 2016 near 27x. The two-year windows of the 12 end between March 2018 and December 2019.
- **Robustness gave no warning.** All eight variants agreed on all 208 dates, and 196 calls failed. In 2008-2009 agreement meant every call held. Agreement shows that the inputs do not matter to the class, not that the class is right.
- **No encoding call would have changed the record.** None of the sensitivities in the README moves a class, apart from a three-year P/E window (2 dates).
- **This is close to one episode, not 208 tests:** one company's turnaround, refranchising and debt-financed buybacks, seen through overlapping two-year windows.
- **Drawdowns** on the way were -11.6% to -16.9%. **Landing:** the two-year price fell nearest XBULL on 148 dates and BULL on 60.
- **The kind held:** DURABLE, risk 2 then; DURABLE, risk 1 in the 2026 profile. Label only.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +24.7% | -5.6% to +43.9% | 17 | 42 | +21.5% | 9 |
| FY17E $5.44 (FY16's) (2018-01-05 to 2018-01-26) | 4 | +24.6% | +20.1% to +25.4% | 0 | 3 | +14.1% | 1 |
| FY18E $6.66 (FY17's) (2018-01-31 to 2018-12-28) | 48 | +25.5% | -5.6% to +43.9% | 17 | 39 | +22.4% | 8 |
| latest print Q3 FY17 (2018-01-05 to 2018-01-26) | 4 | +24.6% | +20.1% to +25.4% | 0 | 3 | +14.1% | 1 |
| latest print Q4 FY17 (2018-01-31 to 2018-04-27) | 13 | +23.2% | -5.6% to +43.2% | 4 | 13 | +26.8% | 0 |
| latest print Q1 FY18 (2018-05-01 to 2018-07-20) | 12 | +22.6% | +14.9% to +27.2% | 0 | 12 | +24.2% | 0 |
| latest print Q2 FY18 (2018-07-27 to 2018-10-19) | 13 | +37.4% | +30.5% to +43.9% | 12 | 13 | +20.5% | 0 |
| latest print Q3 FY18 (2018-10-24 to 2018-12-28) | 10 | +24.6% | +19.5% to +34.4% | 1 | 1 | +9.5% | 8 |

Three years: 27 of 52 dates cleared the hurdle and 4 beat SPY (+26.6% to +65.7%).

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +22.3% | +10.7% to +40.6% | 9 | 0 | +7.9% | 43 |
| FY18E $6.66 (FY17's) (2019-01-04 to 2019-01-25) | 4 | +22.8% | +20.3% to +23.4% | 0 | 0 | +10.3% | 4 |
| FY19E $7.90 (FY18's) (2019-01-31 to 2019-12-27) | 48 | +22.3% | +10.7% to +40.6% | 9 | 0 | +7.7% | 39 |
| latest print Q3 FY18 (2019-01-04 to 2019-01-25) | 4 | +22.8% | +20.3% to +23.4% | 0 | 0 | +10.3% | 4 |
| latest print Q4 FY18 (2019-01-31 to 2019-04-26) | 13 | +24.3% | +17.9% to +26.7% | 0 | 0 | +8.8% | 13 |
| latest print Q1 FY19 (2019-05-01 to 2019-07-19) | 12 | +20.3% | +11.9% to +26.7% | 0 | 0 | +5.4% | 12 |
| latest print Q2 FY19 (2019-07-26 to 2019-10-18) | 13 | +17.8% | +10.7% to +22.8% | 0 | 0 | +4.0% | 13 |
| latest print Q3 FY19 (2019-10-23 to 2019-12-27) | 10 | +36.2% | +24.8% to +40.6% | 9 | 0 | +18.0% | 1 |

Three years: 2 of 52 dates cleared the hurdle and 10 beat SPY (+18.4% to +59.0%).

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 50 | +31.7% | +8.4% to +47.0% | 22 | 28 | +20.1% | 12 |
| class CHEAP, legacy tier ACCUMULATE (2020-03-20 to 2020-03-20) | 1 | +67.9% | +67.9% to +67.9% | 1 | 0 | +63.4% | 1 |
| class FAIR, legacy tier WATCHLIST (2020-03-27 to 2020-04-03) | 2 | +62.0% | +53.6% to +62.0% | 2 | 0 | +51.8% | 0 |
| FY19E $7.90 (FY18's) (2020-01-03 to 2020-01-24) | 4 | +32.5% | +24.9% to +39.4% | 2 | 0 | +13.8% | 2 |
| FY20E $7.84 (FY19's) (2020-01-30 to 2020-12-31) | 49 | +31.7% | +8.4% to +67.9% | 23 | 28 | +21.5% | 11 |
| latest print Q3 FY19 (2020-01-03 to 2020-01-24) | 4 | +32.5% | +24.9% to +39.4% | 2 | 0 | +13.8% | 2 |
| latest print Q4 FY19 (2020-01-30 to 2020-04-24) | 13 | +34.0% | +20.9% to +67.9% | 7 | 0 | +31.2% | 7 |
| latest print Q1 FY20 (2020-05-01 to 2020-07-24) | 13 | +40.1% | +31.1% to +47.0% | 10 | 7 | +33.1% | 2 |
| latest print Q2 FY20 (2020-07-29 to 2020-11-06) | 15 | +24.5% | +8.4% to +39.6% | 2 | 13 | +16.2% | 2 |
| latest print Q3 FY20 (2020-11-10 to 2020-12-31) | 8 | +32.7% | +27.9% to +36.2% | 4 | 8 | +18.3% | 0 |

Three years: 21 of 53 dates cleared the hurdle and 45 beat SPY (+16.3% to +93.3%).

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 42 | +28.8% | +4.9% to +36.3% | 9 | 42 | +13.6% | 0 |
| class RICH, legacy tier WATCHLIST (2021-08-06 to 2021-10-22) | 10 | +22.5% | +7.3% to +26.3% | 0 | 10 | +15.1% | 0 |
| FY20E $7.84 (FY19's) (2021-01-08 to 2021-01-22) | 3 | +31.0% | +29.9% to +33.3% | 1 | 3 | +19.0% | 0 |
| FY21E $6.05 (FY20's) (2021-01-29 to 2021-12-31) | 49 | +25.8% | +4.9% to +36.3% | 8 | 49 | +14.0% | 0 |
| latest print Q3 FY20 (2021-01-08 to 2021-01-22) | 3 | +31.0% | +29.9% to +33.3% | 1 | 3 | +19.0% | 0 |
| latest print Q4 FY20 (2021-01-29 to 2021-04-23) | 13 | +29.1% | +25.1% to +36.3% | 4 | 13 | +19.0% | 0 |
| latest print Q1 FY21 (2021-04-30 to 2021-07-23) | 13 | +30.0% | +25.8% to +32.9% | 4 | 13 | +13.9% | 0 |
| latest print Q2 FY21 (2021-07-29 to 2021-10-22) | 13 | +21.6% | +4.9% to +26.3% | 0 | 13 | +14.6% | 0 |
| latest print Q3 FY21 (2021-10-28 to 2021-12-31) | 10 | +14.2% | +8.9% to +19.5% | 0 | 10 | +10.0% | 0 |

Three years: none of 52 dates cleared the hurdle and 15 beat SPY (+11.9% to +51.8%).

## What the labels of 2018-2021 suggest (hypotheses only)

- **RICH described the multiple and said little about the return.** 206 of 209 dates read RICH; 64 of those calls held. The dates returned -5.6% to +67.9% over two years (median +25.5%, about 12% a year): 60 cleared the hurdle, 122 beat SPY
  and two lost money (2018-03-16 and 03-23, whose windows end in the crash of March 2020). Three years on the median is +40.1%.
- **The stock did much the same throughout; SPY decided the call.** The median two-year return is +24.6%, +22.1%, +31.7% and +26.4% for the dates of 2018, 2019, 2020 and 2021. The median excess over SPY is +6.5, -27.4, +0.5 and +22.4 points. So 43 of
  52 calls of 2019 held and none of 2021, at nearly equal returns. A RICH call on this stock was in part a call on the market.
- **The one break in the class was the best entry.** CHEAP on 2020-03-20 returned +67.9%, FAIR on 03-27 and 04-03 +53.6% and +62.0%, the three highest of the 209. All three trailed SPY by 25 to 31 points, so CHEAP held on the hurdle and both FAIR calls failed.
  It is one episode of three weeks, on models that did not yet know the closures' cost.
- **Inside a year the higher multiple went with the lower return,** except in 2018: rank correlation of P/E with the two-year return -0.08, -0.67, -0.86 and -0.83, and -0.39 over all 209 dates (2014-2017 +0.09, 2010-2013 -0.63, 2008-2009 -0.75).

  | P/E | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY | Call held |
  |---|---|---|---|---|---|
  | below 22x | 3 | +62.0% | 3 | 0 | 1 |
  | 22-24x | 37 | +30.5% | 17 | 21 | 8 |
  | 24-26x | 52 | +31.4% | 24 | 25 | 17 |
  | 26-28x | 57 | +23.4% | 8 | 20 | 35 |
  | 28-34x | 11 | +20.5% | 0 | 7 | 4 |
  | 34x and above (all 2021) | 49 | +25.8% | 8 | 49 | 0 |

  (Groups cut after seeing the outcomes.)
- **The multiples of 34x and above were an artefact of 2020's EPS,** and the returns after them look like those at 24-28x. On the last four quarters those dates stood at about 28-39x.
- **The signals pointed the wrong way at both ends.** On the two prints with every data signal at BEAR (Q1 and Q2 2020) the median return is +40.1% and +24.5%. On the print with every one at XBULL (Q2 2021) it is +21.6%, among the lowest. The composite's rank
  correlation with the return is -0.31, and -0.69 within 2021. In 2014-2017 the best entries also came on the weakest numbers.
- **WATCHLIST in 2021 did not find better dates than AVOID:** median +22.5% on 10 dates against +28.8% on 42. The tier came from BASE at +52.8% a year, a lockdown quarter's comparison.
- **Robustness said little again.** All eight variants agreed on 192 dates; 64 of those calls held. Of the 17 split dates one held.
- **No single encoding call would have changed the record,** apart from the 13 dates on the Q2 2021 print. With 2020 left out, or the last four quarters as the anchor, they read CHEAP, and all 13 beat SPY (+4.9% to +26.3%, none cleared the hurdle). The rule was not changed for it.
- **This is few episodes, not 209 tests:** the end of the refranchising, a crash of three weeks, a pandemic year and the recovery, seen through overlapping two-year windows.
- **Drawdowns** on the way were -14.7% to -38.0%; the falls of 37-38% on 97 dates are the crash of March 2020. **Landing:** the two-year price fell nearest XBULL on 158 dates, BULL on 38 and BASE on 13.
- **The kind held:** DURABLE, risk 2 then; DURABLE, risk 1 in the 2026 profile. Label only.
