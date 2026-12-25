# CVS retrospective findings (hindsight)

Patterns in `outcome.json` for the 731 CVS weekly dates from 2008-01-04 to 2021-12-31. They are **labels and hypotheses**: never feed them back into the method or the
fact sheet, and never into another ticker's. Each range was scored on 2026-12-25, after its build, validation outputs, README section and firewall result were committed and
pushed (2008-2009: 6813f2388e; 2010-2013: 86c299dd70; 2014-2017: a5997f3652; 2018-2021: 34bf32cde2). The hurdle is 15% a year, +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat SPY. The year tables come from
`python3 retro/generators/cvs/findings_tables.py 2008,2009` (or the years asked for).

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 48 | -8.8% | -23.3% to +32.3% | 1 | 17 | -14.1% | 18 |
| class FAIR, legacy tier ACCUMULATE (2008-08-08 to 2008-08-15) | 2 | -21.1% | -24.0% to -21.1% | 0 | 0 | -12.3% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2008-08-22 to 2008-09-12) | 2 | -21.2% | -23.9% to -21.2% | 0 | 0 | -10.6% | 0 |
| FY07E $1.92 (guide figure) (2008-01-04 to 2008-01-25) | 4 | -6.2% | -10.0% to -5.4% | 0 | 4 | -14.2% | 4 |
| FY08E $1.92 (FY07's) (2008-02-01 to 2008-12-26) | 48 | -12.4% | -24.0% to +32.3% | 1 | 13 | -11.9% | 16 |
| latest print Q3 FY07 (2008-01-04 to 2008-01-25) | 4 | -6.2% | -10.0% to -5.4% | 0 | 4 | -14.2% | 4 |
| latest print Q4 FY07 (2008-02-01 to 2008-04-25) | 13 | -8.8% | -16.0% to -5.8% | 0 | 8 | -17.9% | 8 |
| latest print Q1 FY08 (2008-05-02 to 2008-07-25) | 13 | -18.1% | -23.3% to -7.2% | 0 | 5 | -17.4% | 5 |
| latest print Q2 FY08 (2008-08-01 to 2008-10-24) | 13 | -15.6% | -24.0% to +18.5% | 0 | 0 | -7.2% | 2 |
| latest print Q3 FY08 (2008-10-31 to 2008-12-26) | 9 | +18.6% | +0.4% to +32.3% | 1 | 0 | +13.9% | 1 |

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +22.4% | -7.1% to +39.0% | 6 | 9 | +8.2% | 14 |
| FY08E $1.92 (FY07's) (2009-01-02 to 2009-02-13) | 7 | +30.2% | +14.9% to +39.0% | 2 | 0 | +19.1% | 2 |
| FY09E $2.27 (FY08's) (2009-02-20 to 2009-07-31) | 24 | +24.6% | +11.0% to +37.8% | 3 | 0 | +8.0% | 3 |
| FY09E $2.44 (guide figure) (2009-08-05 to 2009-12-31) | 22 | +2.9% | -7.1% to +32.5% | 1 | 9 | -1.8% | 9 |
| latest print Q3 FY08 (2009-01-02 to 2009-02-13) | 7 | +30.2% | +14.9% to +39.0% | 2 | 0 | +19.1% | 2 |
| latest print Q4 FY08 (2009-02-20 to 2009-05-01) | 11 | +24.3% | +14.6% to +37.8% | 1 | 0 | +15.1% | 1 |
| latest print Q1 FY09 (2009-05-06 to 2009-07-31) | 13 | +24.6% | +11.0% to +32.7% | 2 | 0 | +5.3% | 2 |
| latest print Q2 FY09 (2009-08-05 to 2009-10-30) | 13 | -2.0% | -7.1% to +6.8% | 0 | 0 | -5.0% | 0 |
| latest print Q3 FY09 (2009-11-06 to 2009-12-31) | 9 | +27.2% | +20.8% to +32.5% | 1 | 9 | +13.6% | 9 |

Three years: 1 of 2008's 52 dates cleared the hurdle and 7 beat SPY (-16.1% to +57.7%); of 2009's 53, 25 cleared it and 16 beat SPY (+27.2% to +88.2%).

## What the labels of 2008-2009 suggest (hypotheses only)

- **The class did poorly.** 103 of 105 dates read CHEAP, and the call held on 34 of 105. The median two-year return was +2.9%; 7 dates cleared the hurdle and 26 beat SPY.
- **The CHEAP calls built on merger growth lost money.** On the 30 dates to 2008-07-25, BASE carried Caremark's one-time revenue at +56-82% a year. Every one of them lost over
  two years (median -14.6%), and none cleared the hurdle. 17 beat SPY, which fell more. Point in time, 27 to 29 of these dates change class once that growth is taken out
  (retro/README.md, "CVS"). Whether growth from a merger should drive BASE is a question for other tickers and a new method version, not a change to this archive.
- **The price paid ranked the dates, and the class did not show it.** By price over the EPS in force (groups cut after seeing the outcomes):

  | P/E | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|
  | below 12x | 4 | +30.8% | 1 | 0 |
  | 12-14x | 28 | +25.2% | 6 | 9 |
  | 14-16x | 32 | +8.3% | 0 | 0 |
  | 16-18.5x | 3 | +1.5% | 0 | 0 |
  | 18.5x and above | 38 | -15.7% | 0 | 17 |

  Rank correlation with the two-year return: P/E -0.89, adjusted gap -0.14, proxy composite -0.56. Neighbouring weeks overlap, so this is one episode, not 105 tests.
- **The EPP floor separated the returns.** At or below it (53 dates) the median was +22.8% and 7 dates cleared the hurdle. Above it (52 dates) the median was -10.9% and none did.
- **The signals pointed the wrong way.** The composite was highest (2.50) on the merger quarters and lowest (1.95) from November 2009, before some of the better returns.
- **Robustness flagged the weakest stretch.** The nine dates with a variant in another class (August and September 2008) had a median return of -21.1%, and none beat SPY.
- **2009 was a rebound the stock missed.** All 44 dates of 2009 before the Q3 FY09 print trailed SPY. The nine after the fall of
  November 5, 2009 ($35.30 on October 30, $29.79 on November 6) beat it, with a median of +27.2%.
- **Landing.** The two-year price fell nearest the BEAR scenario on 58 dates and BASE on 47, never BULL. The decade's median multiple (18-20x) did not come back within two years.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +43.9% | +19.6% to +69.1% | 39 | 52 | +31.2% | 52 |
| FY09E $2.44 (guide figure) (2010-01-08 to 2010-02-05) | 5 | +31.5% | +24.4% to +43.0% | 2 | 5 | +9.2% | 5 |
| FY10E $2.56 (FY09's) (2010-02-09 to 2010-04-30) | 12 | +31.6% | +19.6% to +34.3% | 4 | 12 | +7.0% | 12 |
| FY10E $2.62 (guide figure) (2010-05-05 to 2010-10-29) | 26 | +56.5% | +28.7% to +69.1% | 24 | 26 | +37.8% | 26 |
| FY10E $2.50 (guide figure) (2010-11-04 to 2010-12-31) | 9 | +46.3% | +41.1% to +56.8% | 9 | 9 | +38.1% | 9 |
| latest print Q3 FY09 (2010-01-08 to 2010-02-05) | 5 | +31.5% | +24.4% to +43.0% | 2 | 5 | +9.2% | 5 |
| latest print Q4 FY09 (2010-02-09 to 2010-04-30) | 12 | +31.6% | +19.6% to +34.3% | 4 | 12 | +7.0% | 12 |
| latest print Q1 FY10 (2010-05-05 to 2010-07-23) | 12 | +43.9% | +28.7% to +67.9% | 10 | 12 | +24.2% | 12 |
| latest print Q2 FY10 (2010-07-29 to 2010-10-29) | 14 | +59.1% | +48.9% to +69.1% | 14 | 14 | +42.4% | 14 |
| latest print Q3 FY10 (2010-11-04 to 2010-12-31) | 9 | +46.3% | +41.1% to +56.8% | 9 | 9 | +38.1% | 9 |

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-16) | 50 | +63.9% | +46.0% to +85.4% | 50 | 50 | +40.9% | 50 |
| class FAIR, legacy tier BUY (2011-12-23 to 2011-12-30) | 2 | +79.3% | +75.8% to +79.3% | 2 | 2 | +43.4% | 0 |
| FY10E $2.50 (guide figure) (2011-01-07 to 2011-01-28) | 4 | +51.1% | +46.0% to +51.2% | 4 | 4 | +30.4% | 4 |
| FY11E $2.57 (guide figure) (2011-02-04 to 2011-07-29) | 26 | +59.9% | +55.2% to +73.5% | 26 | 26 | +35.9% | 26 |
| FY11E $2.58 (guide figure) (2011-08-05 to 2011-10-28) | 13 | +73.8% | +65.0% to +85.1% | 13 | 13 | +54.6% | 13 |
| FY11E $2.59 (guide figure) (2011-11-04 to 2011-12-30) | 9 | +78.0% | +66.9% to +85.4% | 9 | 9 | +47.2% | 7 |
| latest print Q3 FY10 (2011-01-07 to 2011-01-28) | 4 | +51.1% | +46.0% to +51.2% | 4 | 4 | +30.4% | 4 |
| latest print Q4 FY10 (2011-02-04 to 2011-04-29) | 13 | +59.9% | +57.2% to +66.9% | 13 | 13 | +39.7% | 13 |
| latest print Q1 FY11 (2011-05-06 to 2011-07-29) | 13 | +59.8% | +55.2% to +73.5% | 13 | 13 | +33.9% | 13 |
| latest print Q2 FY11 (2011-08-05 to 2011-10-28) | 13 | +73.8% | +65.0% to +85.1% | 13 | 13 | +54.6% | 13 |
| latest print Q3 FY11 (2011-11-04 to 2011-12-30) | 9 | +78.0% | +66.9% to +85.4% | 9 | 9 | +47.2% | 7 |

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2012-01-06 to 2012-02-03) | 5 | +63.7% | +55.0% to +70.9% | 5 | 5 | +40.4% | 0 |
| class CHEAP, legacy tier BUY (2012-02-09 to 2012-12-28) | 47 | +75.1% | +58.4% to +109.2% | 47 | 47 | +49.1% | 47 |
| FY11E $2.59 (guide figure) (2012-01-06 to 2012-02-03) | 5 | +63.7% | +55.0% to +70.9% | 5 | 5 | +40.4% | 0 |
| FY12E $3.01 (guide figure) (2012-02-09 to 2012-04-27) | 12 | +67.1% | +58.4% to +71.1% | 12 | 12 | +40.3% | 12 |
| FY12E $3.06 (guide figure) (2012-05-03 to 2012-08-03) | 14 | +75.1% | +63.4% to +83.7% | 14 | 14 | +46.1% | 14 |
| FY12E $3.12 (guide figure) (2012-08-08 to 2012-11-02) | 13 | +78.1% | +69.7% to +88.6% | 13 | 13 | +53.9% | 13 |
| FY12E $3.17 (guide figure) (2012-11-07 to 2012-12-28) | 8 | +100.7% | +86.7% to +109.2% | 8 | 8 | +63.8% | 8 |
| latest print Q3 FY11 (2012-01-06 to 2012-02-03) | 5 | +63.7% | +55.0% to +70.9% | 5 | 5 | +40.4% | 0 |
| latest print Q4 FY11 (2012-02-09 to 2012-04-27) | 12 | +67.1% | +58.4% to +71.1% | 12 | 12 | +40.3% | 12 |
| latest print Q1 FY12 (2012-05-03 to 2012-08-03) | 14 | +75.1% | +63.4% to +83.7% | 14 | 14 | +46.1% | 14 |
| latest print Q2 FY12 (2012-08-08 to 2012-11-02) | 13 | +78.1% | +69.7% to +88.6% | 13 | 13 | +53.9% | 13 |
| latest print Q3 FY12 (2012-11-07 to 2012-12-28) | 8 | +100.7% | +86.7% to +109.2% | 8 | 8 | +63.8% | 8 |

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-10-25) | 41 | +82.0% | +73.0% to +105.6% | 41 | 41 | +57.6% | 41 |
| class FAIR, legacy tier BUY (2013-01-18 to 2013-11-01) | 3 | +93.3% | +61.8% to +98.1% | 3 | 3 | +54.5% | 0 |
| class RICH, legacy tier ACCUMULATE (2013-11-06 to 2013-12-13) | 6 | +45.1% | +41.6% to +58.4% | 6 | 6 | +52.1% | 0 |
| class RICH, legacy tier WATCHLIST (2013-12-20 to 2013-12-31) | 3 | +41.5% | +39.0% to +41.6% | 3 | 3 | +42.0% | 0 |
| FY12E $3.17 (guide figure) (2013-01-04 to 2013-02-01) | 5 | +94.4% | +93.3% to +98.1% | 5 | 5 | +54.5% | 3 |
| FY13E $3.68 (guide figure) (2013-02-07 to 2013-11-01) | 25 | +82.0% | +61.8% to +105.6% | 25 | 25 | +61.5% | 24 |
| FY13E $3.69 (guide figure) (2013-05-02 to 2013-08-02) | 14 | +81.7% | +74.2% to +89.0% | 14 | 14 | +54.1% | 14 |
| FY13E $3.75 (guide figure) (2013-11-06 to 2013-12-31) | 9 | +42.2% | +39.0% to +58.4% | 9 | 9 | +51.5% | 0 |
| latest print Q3 FY12 (2013-01-04 to 2013-02-01) | 5 | +94.4% | +93.3% to +98.1% | 5 | 5 | +54.5% | 3 |
| latest print Q4 FY12 (2013-02-07 to 2013-04-26) | 12 | +96.7% | +76.4% to +105.6% | 12 | 12 | +57.6% | 12 |
| latest print Q1 FY13 (2013-05-02 to 2013-08-02) | 14 | +81.7% | +74.2% to +89.0% | 14 | 14 | +54.1% | 14 |
| latest print Q2 FY13 (2013-08-07 to 2013-11-01) | 13 | +74.8% | +61.8% to +87.9% | 13 | 13 | +66.9% | 12 |
| latest print Q3 FY13 (2013-11-06 to 2013-12-31) | 9 | +42.2% | +39.0% to +58.4% | 9 | 9 | +51.5% | 0 |

Three years: of 2010's 52 dates 51 cleared the hurdle; of 2011's 52 and 2012's 52 all did; of 2013's 53, 40 did (+16.1% to +99.8%). 201 of the 209 beat SPY.

## What the labels of 2010-2013 suggest (hypotheses only)

- **Every date worked.** The median two-year return was +67.5%. 196 of 209 dates cleared the hurdle and all 209 beat SPY, by a median of 30.4 points. The 13 that fell short are all in 2010.
- **The class was right by standing still.** CHEAP held on 190 of 190, FAIR and RICH on 0 of 19. With every date beating SPY, a constant CHEAP would have scored 209 of 209, so this range says little about the
  class. In 2008-2009 the same reading held on 34 of 105.
- **RICH was wrong twice, for two reasons.** The five dates of early 2012 (median +63.7%) come from the calendar: the stock was priced on 2011's EPS although the 2012 range had been public since December 20, 2011.
  The nine from 2013-11-06 (+39.0% to +58.4%) rest on a multiple of 17-19x against a 16x median and on weak revenue growth. They earned less than the CHEAP dates of the same year (median +82.0%).
- **The price paid no longer ranked the dates.** By price over the EPS in force, with the same groups as in 2008-2009:

  | P/E | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|
  | below 12x | 18 | +59.5% | 18 | 18 |
  | 12-14x | 52 | +51.4% | 45 | 52 |
  | 14-16x | 109 | +74.7% | 103 | 109 |
  | 16-18.5x | 27 | +73.3% | 27 | 27 |
  | 18.5x and above | 3 | +41.5% | 3 | 3 |

  Rank correlation with the two-year return: P/E +0.38 (it was -0.89), adjusted gap -0.10, proxy composite +0.35. In a rerating the later, dearer weeks did better until late 2013. Neighbouring weeks overlap, so
  this is again one episode.
- **The EPP floor did not help either.** At or below it (45 dates) the median was +48.4%; above it (164 dates) +73.3%. The sign is the opposite of 2008-2009.
- **BASE growth missed the business.** BASE read -9.7% to -4.6% a year for most of 2010 and -5.0% to -3.2% for most of 2013, while the fiscal 2011 to 2013 guides rose. Revenue lost with pharmacy-benefit clients carries thin margins.
- **Landing.** The two-year price fell nearest BULL on 102 dates, XBULL on 56 and BASE on 51, never BEAR. In 2008-2009 it was BEAR and BASE only.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2014-01-10 to 2014-10-24) | 19 | +22.6% | +8.1% to +46.5% | 4 | 15 | +24.0% | 4 |
| class RICH, legacy tier ACCUMULATE (2014-02-07 to 2014-08-06) | 21 | +39.3% | +25.1% to +44.1% | 13 | 21 | +34.4% | 0 |
| class RICH, legacy tier BUY (2014-02-12 to 2014-02-21) | 2 | +43.7% | +40.8% to +43.7% | 2 | 2 | +47.6% | 0 |
| class RICH, legacy tier AVOID (2014-10-31 to 2014-12-26) | 9 | -11.3% | -16.3% to +0.8% | 0 | 0 | +4.5% | 9 |
| FY13E $3.75 (guide figure) (2014-01-10 to 2014-02-07) | 5 | +44.1% | +38.2% to +46.5% | 5 | 5 | +49.8% | 0 |
| FY14E $4.16 (guide figure) (2014-02-12 to 2014-08-01) | 25 | +37.5% | +22.6% to +43.7% | 14 | 25 | +32.6% | 0 |
| FY14E $4.20 (guide figure) (2014-08-06 to 2014-10-31) | 13 | +15.7% | +0.8% to +30.2% | 0 | 8 | +20.9% | 5 |
| FY14E $3.94 (guide figure) (2014-11-05 to 2014-12-26) | 8 | -11.3% | -16.3% to -2.4% | 0 | 0 | +4.5% | 8 |
| latest print Q3 FY13 (2014-01-10 to 2014-02-07) | 5 | +44.1% | +38.2% to +46.5% | 5 | 5 | +49.8% | 0 |
| latest print Q4 FY13 (2014-02-12 to 2014-04-25) | 11 | +41.9% | +37.1% to +43.7% | 11 | 11 | +37.5% | 0 |
| latest print Q1 FY14 (2014-05-02 to 2014-08-01) | 14 | +28.3% | +22.6% to +42.3% | 3 | 14 | +30.8% | 0 |
| latest print Q2 FY14 (2014-08-06 to 2014-10-31) | 13 | +15.7% | +0.8% to +30.2% | 0 | 8 | +20.9% | 5 |
| latest print Q3 FY14 (2014-11-05 to 2014-12-26) | 8 | -11.3% | -16.3% to -2.4% | 0 | 0 | +4.5% | 8 |

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 50 | -20.5% | -28.6% to -12.3% | 0 | 0 | -17.8% | 50 |
| class RICH, legacy tier WATCHLIST (2015-11-13 to 2015-12-11) | 3 | -18.1% | -19.4% to -17.7% | 0 | 0 | -14.9% | 3 |
| FY14E $3.94 (guide figure) (2015-01-02 to 2015-02-06) | 6 | -13.8% | -21.2% to -13.4% | 0 | 0 | -6.2% | 6 |
| FY15E $4.84 (guide figure) (2015-02-11 to 2015-04-24) | 11 | -19.2% | -21.0% to -17.5% | 0 | 0 | -12.8% | 11 |
| FY15E $4.86 (guide figure) (2015-05-01 to 2015-07-31) | 14 | -21.1% | -27.0% to -15.0% | 0 | 0 | -17.8% | 14 |
| FY15E $4.67 (guide figure) (2015-08-05 to 2015-10-23) | 12 | -20.6% | -26.7% to -12.3% | 0 | 0 | -21.0% | 12 |
| FY15E $4.71 (guide figure) (2015-10-30 to 2015-12-31) | 10 | -21.0% | -28.6% to -17.7% | 0 | 0 | -17.9% | 10 |
| latest print Q3 FY14 (2015-01-02 to 2015-02-06) | 6 | -13.8% | -21.2% to -13.4% | 0 | 0 | -6.2% | 6 |
| latest print Q4 FY14 (2015-02-11 to 2015-04-24) | 11 | -19.2% | -21.0% to -17.5% | 0 | 0 | -12.8% | 11 |
| latest print Q1 FY15 (2015-05-01 to 2015-07-31) | 14 | -21.1% | -27.0% to -15.0% | 0 | 0 | -17.8% | 14 |
| latest print Q2 FY15 (2015-08-05 to 2015-10-23) | 12 | -20.6% | -26.7% to -12.3% | 0 | 0 | -21.0% | 12 |
| latest print Q3 FY15 (2015-10-30 to 2015-12-31) | 10 | -21.0% | -28.6% to -17.7% | 0 | 0 | -17.9% | 10 |

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-01-29) | 4 | -11.9% | -12.9% to -9.5% | 0 | 0 | -17.5% | 4 |
| class RICH, legacy tier WATCHLIST (2016-02-05 to 2016-08-19) | 15 | -31.7% | -37.0% to -17.2% | 0 | 0 | -26.2% | 15 |
| class CHEAP, legacy tier ACCUMULATE (2016-02-10 to 2016-02-10) | 1 | -21.4% | -21.4% to -21.4% | 0 | 0 | -16.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2016-02-19 to 2016-09-23) | 12 | -22.5% | -30.9% to -7.8% | 0 | 0 | -24.1% | 12 |
| class FAIR, legacy tier ACCUMULATE (2016-06-03 to 2016-10-14) | 4 | -11.6% | -29.4% to -7.1% | 0 | 0 | -20.9% | 0 |
| class CHEAP, legacy tier BUY (2016-06-17 to 2016-12-30) | 16 | -6.3% | -28.2% to +12.5% | 0 | 0 | -11.2% | 0 |
| FY15E $4.71 (guide figure) (2016-01-08 to 2016-02-05) | 5 | -12.2% | -17.2% to -9.5% | 0 | 0 | -17.5% | 5 |
| FY16E $5.36 (guide figure) (2016-02-10 to 2016-04-29) | 12 | -28.2% | -37.0% to -21.4% | 0 | 0 | -24.9% | 11 |
| FY16E $5.32 (guide figure) (2016-05-04 to 2016-07-29) | 13 | -27.9% | -35.6% to -18.7% | 0 | 0 | -24.5% | 7 |
| FY16E $4.96 (guide figure) (2016-08-03 to 2016-11-04) | 14 | -11.1% | -29.4% to -4.4% | 0 | 0 | -21.7% | 8 |
| FY16E $4.87 (guide figure) (2016-11-09 to 2016-12-09) | 5 | +8.5% | -2.5% to +12.5% | 0 | 0 | -7.7% | 0 |
| FY16E $4.85 (guide figure) (2016-12-16 to 2016-12-30) | 3 | -12.3% | -14.5% to -4.6% | 0 | 0 | -10.2% | 0 |
| latest print Q3 FY15 (2016-01-08 to 2016-02-05) | 5 | -12.2% | -17.2% to -9.5% | 0 | 0 | -17.5% | 5 |
| latest print Q4 FY15 (2016-02-10 to 2016-04-29) | 12 | -28.2% | -37.0% to -21.4% | 0 | 0 | -24.9% | 11 |
| latest print Q1 FY16 (2016-05-04 to 2016-07-29) | 13 | -27.9% | -35.6% to -18.7% | 0 | 0 | -24.5% | 7 |
| latest print Q2 FY16 (2016-08-03 to 2016-11-04) | 14 | -11.1% | -29.4% to -4.4% | 0 | 0 | -21.7% | 8 |
| latest print Q3 FY16 (2016-11-09 to 2016-12-30) | 8 | +6.9% | -14.5% to +12.5% | 0 | 0 | -8.4% | 0 |

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2017-01-06 to 2017-11-24) | 24 | -14.7% | -30.2% to +12.4% | 0 | 0 | -12.8% | 0 |
| class RICH, legacy tier BUY (2017-05-03 to 2017-12-29) | 28 | -20.3% | -28.7% to +8.6% | 0 | 0 | -16.8% | 28 |
| FY16E $4.85 (guide figure) (2017-01-06 to 2017-02-03) | 5 | -13.8% | -15.4% to -8.3% | 0 | 0 | -13.8% | 0 |
| FY17E $5.10 (guide figure) (2017-02-10 to 2017-08-04) | 26 | -24.7% | -30.2% to -7.7% | 0 | 0 | -14.5% | 14 |
| FY17E $4.97 (guide figure) (2017-08-09 to 2017-11-03) | 13 | -14.7% | -20.3% to +2.9% | 0 | 0 | -19.1% | 9 |
| FY17E $5.00 (guide figure) (2017-11-07 to 2017-12-29) | 8 | +8.6% | +5.5% to +12.4% | 0 | 0 | -15.6% | 5 |
| latest print Q3 FY16 (2017-01-06 to 2017-02-03) | 5 | -13.8% | -15.4% to -8.3% | 0 | 0 | -13.8% | 0 |
| latest print Q4 FY16 (2017-02-10 to 2017-04-28) | 12 | -24.4% | -30.2% to -7.7% | 0 | 0 | -12.8% | 0 |
| latest print Q1 FY17 (2017-05-03 to 2017-08-04) | 14 | -25.3% | -28.7% to -21.0% | 0 | 0 | -15.8% | 14 |
| latest print Q2 FY17 (2017-08-09 to 2017-11-03) | 13 | -14.7% | -20.3% to +2.9% | 0 | 0 | -19.1% | 9 |
| latest print Q3 FY17 (2017-11-07 to 2017-12-29) | 8 | +8.6% | +5.5% to +12.4% | 0 | 0 | -15.6% | 5 |

Three years: none of the 208 dates cleared the hurdle and none beat SPY (2014 -19.8% to +29.6%, 2015 -36.7% to -5.8%, 2016 -42.8% to +11.5%, 2017 -24.3% to +9.3%).

## What the labels of 2014-2017 suggest (hypotheses only)

- **The stock topped inside the range.** The median two-year return was -16.3%. 19 dates cleared the hurdle, the last on 2014-05-16, and 38 beat SPY, the last on 2014-09-26. From the Q3 FY14 print on (165 dates) none did
  either, with a median of -19.1%.
- **RICH held on 125 of 163, CHEAP on 0 of 41, FAIR on 0 of 4.** The misses of RICH are the 38 dates to September 2014, when the rerating of 2012-2013 still ran. After that a constant RICH would have been right every week, so
  the range shows a falling stock more than a class that tells weeks apart: CHEAP's median (-12.3%) is only a little better than RICH's (-17.2%).
- **The CHEAP calls that rested on acquired revenue lost money again.** The 34 CHEAP dates to 2017-04-28 returned a median of -14.5%, and every one of them reads RICH when the Omnicare and Target quarters grow at same-store
  sales (retro/README.md, "CVS 2014-2017"). In 2008 the Caremark quarters gave the same picture: 30 dates, median -14.6%. Two acquisitions of one company are two cases, not a rule; other tickers are the test.
- **The tiers did better than the classes in 2015 and worse in 2017.** AVOID held on all 63 dates (median -18.7%). BUY, 70 dates and all of 2017, returned a median of -14.8% and cleared the hurdle twice, both in February 2014.
- **A cheaper multiple was no floor.** By price over the EPS in force, with the same groups as before:

  | P/E | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|
  | below 12x | 0 | - | - | - |
  | 12-14x | 3 | +2.9% | 0 | 0 |
  | 14-16x | 44 | -20.3% | 0 | 0 |
  | 16-18.5x | 60 | -7.1% | 18 | 25 |
  | 18.5x and above | 101 | -18.3% | 1 | 13 |

  Rank correlation with the two-year return: P/E -0.14, adjusted gap +0.05, proxy composite +0.31, BASE growth -0.50. In 2016-2017 alone the gap reads +0.45 and P/E -0.41. Neighbouring weeks overlap, so this is one episode.
- **Robustness did not separate much.** The 101 dates with a variant in another class returned a median of -19.1%, the other 107 -13.8%.
- **Landing.** The two-year price fell nearest BEAR on 93 dates, BASE on 79 and BULL on 36, never XBULL. In 2010-2013 it was never BEAR.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2018-01-05 to 2018-02-02) | 5 | -3.4% | -8.0% to +0.2% | 0 | 0 | -22.0% | 5 |
| class CHEAP, legacy tier BUY (2018-02-09 to 2018-08-03) | 26 | +2.0% | -14.2% to +13.0% | 0 | 2 | -2.3% | 2 |
| class RICH, legacy tier AVOID (2018-08-09 to 2018-12-28) | 21 | -10.5% | -21.3% to +14.1% | 0 | 0 | -12.4% | 21 |
| FY17E $5.00 (guide figure) (2018-01-05 to 2018-02-02) | 5 | -3.4% | -8.0% to +0.2% | 0 | 0 | -22.0% | 5 |
| FY18E $6.45 (FY17's) (2018-02-09 to 2018-04-27) | 12 | +0.6% | -14.2% to +10.8% | 0 | 2 | -4.8% | 2 |
| FY18E $5.21 (guide figure) (2018-05-03 to 2018-08-03) | 14 | +4.1% | -5.4% to +13.0% | 0 | 0 | -1.9% | 0 |
| FY18E $1.45 (guide figure) (2018-08-09 to 2018-12-28) | 21 | -10.5% | -21.3% to +14.1% | 0 | 0 | -12.4% | 21 |
| latest print Q3 FY17 (2018-01-05 to 2018-02-02) | 5 | -3.4% | -8.0% to +0.2% | 0 | 0 | -22.0% | 5 |
| latest print Q4 FY17 (2018-02-09 to 2018-04-27) | 12 | +0.6% | -14.2% to +10.8% | 0 | 2 | -4.8% | 2 |
| latest print Q1 FY18 (2018-05-03 to 2018-08-03) | 14 | +4.1% | -5.4% to +13.0% | 0 | 0 | -1.9% | 0 |
| latest print Q2 FY18 (2018-08-09 to 2018-11-02) | 13 | -15.1% | -21.3% to +0.6% | 0 | 0 | -12.2% | 13 |
| latest print Q3 FY18 (2018-11-07 to 2018-12-28) | 8 | +2.6% | -12.5% to +14.1% | 0 | 0 | -13.0% | 8 |

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-02-15) | 7 | +18.0% | +10.7% to +22.5% | 0 | 0 | -2.1% | 7 |
| class CHEAP, legacy tier BUY (2019-02-21 to 2019-12-27) | 45 | +44.6% | +19.4% to +76.6% | 39 | 17 | +21.6% | 39 |
| FY18E $1.45 (guide figure) (2019-01-04 to 2019-02-15) | 7 | +18.0% | +10.7% to +22.5% | 0 | 0 | -2.1% | 7 |
| FY19E $4.98 (guide figure) (2019-02-21 to 2019-04-26) | 10 | +46.2% | +19.4% to +51.8% | 8 | 5 | +21.9% | 8 |
| FY19E $4.97 (guide figure) (2019-05-02 to 2019-08-02) | 14 | +62.9% | +41.7% to +76.6% | 14 | 12 | +28.4% | 14 |
| FY19E $4.99 (guide figure) (2019-08-08 to 2019-11-01) | 13 | +41.1% | +33.7% to +48.3% | 13 | 0 | +20.7% | 13 |
| FY19E $4.94 (guide figure) (2019-11-07 to 2019-12-27) | 8 | +36.2% | +27.6% to +43.0% | 4 | 0 | +9.6% | 4 |
| latest print Q3 FY18 (2019-01-04 to 2019-02-15) | 7 | +18.0% | +10.7% to +22.5% | 0 | 0 | -2.1% | 7 |
| latest print Q4 FY18 (2019-02-21 to 2019-04-26) | 10 | +46.2% | +19.4% to +51.8% | 8 | 5 | +21.9% | 8 |
| latest print Q1 FY19 (2019-05-02 to 2019-08-02) | 14 | +62.9% | +41.7% to +76.6% | 14 | 12 | +28.4% | 14 |
| latest print Q2 FY19 (2019-08-08 to 2019-11-01) | 13 | +41.1% | +33.7% to +48.3% | 13 | 0 | +20.7% | 13 |
| latest print Q3 FY19 (2019-11-07 to 2019-12-27) | 8 | +36.2% | +27.6% to +43.0% | 4 | 0 | +9.6% | 4 |

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2020-01-03 to 2020-12-31) | 53 | +58.6% | +42.6% to +103.6% | 53 | 52 | +48.3% | 53 |
| FY19E $4.94 (guide figure) (2020-01-03 to 2020-02-07) | 6 | +51.2% | +45.0% to +67.1% | 6 | 5 | +18.4% | 6 |
| FY20E $5.54 (guide figure) (2020-02-13 to 2020-07-31) | 25 | +58.6% | +43.8% to +103.6% | 25 | 25 | +48.3% | 25 |
| FY20E $5.66 (guide figure) (2020-08-06 to 2020-09-11) | 6 | +69.2% | +64.9% to +85.2% | 6 | 6 | +53.7% | 6 |
| FY20E $5.22 (guide figure) (2020-09-18 to 2020-10-30) | 7 | +72.1% | +55.6% to +78.8% | 7 | 7 | +66.3% | 7 |
| FY20E $5.65 (guide figure) (2020-11-06 to 2020-12-31) | 9 | +43.8% | +42.6% to +59.8% | 9 | 9 | +45.7% | 9 |
| latest print Q3 FY19 (2020-01-03 to 2020-02-07) | 6 | +51.2% | +45.0% to +67.1% | 6 | 5 | +18.4% | 6 |
| latest print Q4 FY19 (2020-02-13 to 2020-05-01) | 12 | +80.3% | +48.5% to +103.6% | 12 | 12 | +49.2% | 12 |
| latest print Q1 FY20 (2020-05-07 to 2020-07-31) | 13 | +55.4% | +43.8% to +70.5% | 13 | 13 | +47.9% | 13 |
| latest print Q2 FY20 (2020-08-06 to 2020-10-30) | 13 | +69.2% | +55.6% to +85.2% | 13 | 13 | +64.5% | 13 |
| latest print Q3 FY20 (2020-11-06 to 2020-12-31) | 9 | +43.8% | +42.6% to +59.8% | 9 | 9 | +45.7% | 9 |

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2021-01-08 to 2021-12-03) | 46 | -9.5% | -23.1% to +32.2% | 1 | 14 | +6.4% | 14 |
| class CHEAP, legacy tier ACCUMULATE (2021-11-19 to 2021-11-26) | 2 | -19.1% | -21.2% to -19.1% | 0 | 0 | -16.3% | 0 |
| class RICH, legacy tier WATCHLIST (2021-12-10 to 2021-12-31) | 4 | -19.0% | -21.2% to -17.7% | 0 | 0 | -25.5% | 4 |
| FY20E $5.65 (guide figure) (2021-01-08 to 2021-02-12) | 6 | +26.6% | +23.2% to +28.5% | 0 | 6 | +33.2% | 6 |
| FY21E $6.14 (guide figure) (2021-02-17 to 2021-04-30) | 11 | +7.5% | +1.6% to +32.2% | 1 | 8 | +26.9% | 8 |
| FY21E $6.30 (guide figure) (2021-05-05 to 2021-07-30) | 13 | -10.9% | -17.8% to -3.9% | 0 | 0 | +4.9% | 0 |
| FY21E $6.40 (guide figure) (2021-08-05 to 2021-10-29) | 13 | -11.8% | -20.6% to -3.3% | 0 | 0 | -4.2% | 0 |
| FY21E $6.18 (guide figure) (2021-11-04 to 2021-11-12) | 2 | -20.8% | -23.1% to -20.8% | 0 | 0 | -17.2% | 0 |
| FY21E $5.57 (guide figure) (2021-11-19 to 2021-12-03) | 3 | -19.6% | -21.2% to -19.1% | 0 | 0 | -16.5% | 0 |
| FY21E $5.55 (guide figure) (2021-12-10 to 2021-12-31) | 4 | -19.0% | -21.2% to -17.7% | 0 | 0 | -25.5% | 4 |
| latest print Q3 FY20 (2021-01-08 to 2021-02-12) | 6 | +26.6% | +23.2% to +28.5% | 0 | 6 | +33.2% | 6 |
| latest print Q4 FY20 (2021-02-17 to 2021-04-30) | 11 | +7.5% | +1.6% to +32.2% | 1 | 8 | +26.9% | 8 |
| latest print Q1 FY21 (2021-05-05 to 2021-07-30) | 13 | -10.9% | -17.8% to -3.9% | 0 | 0 | +4.9% | 0 |
| latest print Q2 FY21 (2021-08-05 to 2021-10-29) | 13 | -11.8% | -20.6% to -3.3% | 0 | 0 | -4.2% | 0 |
| latest print Q3 FY21 (2021-11-04 to 2021-12-31) | 9 | -19.6% | -23.1% to -17.7% | 0 | 0 | -17.4% | 4 |

Three years: 2018 -2.5% to +67.6% (2 of 52 dates cleared the hurdle, none beat SPY), 2019 +33.4% to +109.6% (40 and 46 of 52), 2020 +0.8% to +51.8% (0 and 12 of 53), 2021 -50.3% to +22.1% (none of 52 did either).

## What the labels of 2018-2021 suggest (hypotheses only)

- **The class held on 145 of 209 dates.** RICH held on all 37 (median -6.5%), CHEAP on 108 of 172 (median +39.9%). For the first time since 2010-2013 CHEAP dates returned far more than RICH ones. A constant CHEAP would have held on 108
  of the same 209, so RICH earned its place, although 28 of its 37 dates rest on an EPS range cut by one goodwill impairment.
- **The CHEAP calls worked in the middle and failed at both ends.** From 2019-02-21 to 2020-12-31 they held on 92 of 98 dates. In 2018 they held on 2 of 26, and in 2021 on 14 of 48, the last on 2021-04-16: the stock had
  risen by then, and on most of those dates the P/E was still below its ten-year median.
- **Aetna's quarters are the counter-example to Caremark and Omnicare.** The 63 dates from 2019-02-21 to 2020-05-01 carry the insurer's one-time revenue in BASE; none lost money over two years (median +48.6%) and 57 cleared the hurdle. The class did not rest on that
  revenue here, because the multiple was low without it (retro/README.md, "CVS 2018-2021"). So the sign to test on other tickers is whether a CHEAP call survives without the acquired growth, not whether an acquisition is in it.
- **The price paid ranked the dates.** By price over the EPS in force, with the same groups as before:

  | P/E | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|
  | below 12x | 78 | +55.6% | 61 | 60 |
  | 12-14x | 75 | +4.6% | 23 | 21 |
  | 14-16x | 19 | +31.2% | 9 | 4 |
  | 16-18.5x | 8 | -19.1% | 0 | 0 |
  | 18.5x and above | 29 | -6.5% | 0 | 0 |

  Rank correlation with the two-year return: P/E -0.63, adjusted gap +0.74, proxy composite +0.57, distance to the EPP floor -0.63. Neighbouring weeks overlap, so this is one episode.
- **The EPP floor separated the returns again, as in 2008-2009.** At or below it (84 dates) the median was +55.4% and 66 dates cleared the hurdle; above it (125 dates) +1.7% and 27.
- **Robustness flagged the weak stretch.** The 43 dates with a variant in another class returned a median of -5.4% and 2 cleared the hurdle; the other 166 returned +40.3% and 91 did.
- **Landing.** The two-year price fell nearest BEAR on 114 dates, BASE on 66, XBULL on 28 and BULL on 1. The 28 XBULL landings are the dates on the impaired 2018 EPS, whose scenario prices all lie far under the market.
