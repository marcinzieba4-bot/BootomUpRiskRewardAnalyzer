# DVN retrospective findings (hindsight)

Patterns seen in `outcome.json` for the DVN weekly dates: 105 from 2008-01-04 to 2009-12-31 (the 209 of 2010-2013 and the 209 of 2014-2017 have their own parts at the end), all Devon Energy Corporation (NYSE: DVN).
They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (`190976c4b2`), on 2026-12-23.
The tables come from `retro/generators/dvn/findings_tables.py`. Weekly dates overlap: 105 rows are about one price cycle, not 105 tests.

## Overall

- The 2-year call held on 76 of 105 dates: RICH on 61 of 77, CHEAP on 15 of 26, FAIR on neither of 2.
- Two years later the stock stood nearest the BEAR scenario on 67 dates, BULL on 30 and BASE on 8.
- No date of 2008 cleared the 15%/yr hurdle over two years; 26 of 2009's 53 did, all dated 2009-01-16 to 2009-07-31.
- Over three years none of 2008's dates and 6 of 2009's cleared it.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-09-26) | 37 | -37.3% | -47.4% to -9.0% | 0 | 5 | -37.7% | 32 |
| class RICH, legacy tier WATCHLIST (2008-02-07 to 2008-10-31) | 4 | -19.4% | -26.5% to -18.0% | 0 | 0 | -19.2% | 4 |
| class CHEAP, legacy tier BUY (2008-10-10 to 2008-12-26) | 9 | +9.3% | -2.6% to +22.9% | 0 | 0 | -1.6% | 0 |
| class FAIR, legacy tier BUY (2008-10-17 to 2008-10-24) | 2 | -2.6% | -4.8% to -2.6% | 0 | 0 | -4.7% | 0 |
| FY07E $6.29 (FY06's) (2008-01-04 to 2008-02-01) | 5 | -12.2% | -17.9% to -9.0% | 0 | 5 | -29.8% | 0 |
| FY08E $6.97 (FY07's) (2008-02-07 to 2008-12-26) | 47 | -32.3% | -47.4% to +22.9% | 0 | 0 | -34.2% | 36 |
| latest print Q3 2007 (2008-01-04 to 2008-02-01) | 5 | -12.2% | -17.9% to -9.0% | 0 | 5 | -29.8% | 0 |
| latest print Q4 2007 (2008-02-07 to 2008-05-02) | 13 | -31.9% | -43.9% to -22.5% | 0 | 0 | -38.7% | 13 |
| latest print Q1 2008 (2008-05-08 to 2008-08-01) | 13 | -42.8% | -47.4% to -30.9% | 0 | 0 | -43.2% | 13 |
| latest print Q2 2008 (2008-08-07 to 2008-10-31) | 13 | -30.8% | -40.0% to +13.4% | 0 | 0 | -28.6% | 10 |
| latest print Q3 2008 (2008-11-06 to 2008-12-26) | 8 | +9.3% | -2.6% to +22.9% | 0 | 0 | -1.6% | 0 |

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-05-01) | 17 | +72.6% | +16.5% to +131.5% | 15 | 12 | +39.2% | 15 |
| class RICH, legacy tier BUY (2009-02-05 to 2009-09-04) | 15 | +40.7% | +5.0% to +61.4% | 11 | 4 | +26.5% | 4 |
| class RICH, legacy tier ACCUMULATE (2009-06-05 to 2009-12-11) | 15 | +0.8% | -15.6% to +29.1% | 0 | 0 | +16.0% | 15 |
| class RICH, legacy tier WATCHLIST (2009-09-18 to 2009-12-31) | 6 | -11.2% | -13.9% to -3.3% | 0 | 0 | +9.8% | 6 |
| FY08E $6.97 (FY07's) (2009-01-02 to 2009-01-30) | 5 | +37.1% | +16.5% to +43.3% | 3 | 0 | +9.3% | 3 |
| FY09E $6.97 (FY07's) (2009-02-05 to 2009-12-31) | 48 | +31.2% | -15.6% to +131.5% | 23 | 16 | +23.8% | 37 |
| latest print Q3 2008 (2009-01-02 to 2009-01-30) | 5 | +37.1% | +16.5% to +43.3% | 3 | 0 | +9.3% | 3 |
| latest print Q4 2008 (2009-02-05 to 2009-05-01) | 13 | +86.8% | +51.3% to +131.5% | 13 | 12 | +44.2% | 12 |
| latest print Q1 2009 (2009-05-07 to 2009-07-31) | 13 | +40.7% | +23.1% to +61.4% | 10 | 4 | +26.6% | 3 |
| latest print Q2 2009 (2009-08-06 to 2009-10-30) | 13 | -2.0% | -15.6% to +12.3% | 0 | 0 | +19.5% | 13 |
| latest print Q3 2009 (2009-11-05 to 2009-12-31) | 9 | -3.7% | -13.9% to +6.0% | 0 | 0 | +13.9% | 9 |

## Reading it (hypotheses)

- **RICH through mid-2008 was the useful call.** At 13-17x the last full year's earnings, against a 9x median, the 37 RICH/AVOID dates lost
  9% to 47% over two years. The class rests on the FY2003 start of the window.
- **The first CHEAP dates came too early.** The nine CHEAP dates of October to December 2008 returned -2.6% to +22.9%, never beating SPY.
  Their BASE growth of +115%/yr came from derivative gains inside Q3 2008 revenue.
- **CHEAP worked at the 2009 low.** The 12 CHEAP dates on the Q4 2008 print, at 6-8x FY07 earnings, returned +67% to +132% over two years.
- **RICH in May to July 2009 was mostly wrong** (3 of 13 held), because falling revenue set BASE growth at -32%/yr while the multiple was
  near its median. RICH held on all 22 dates from August 2009.
- **The FY2008 exclusion.** With the company's $9.91, 36 of the 2009 RICH dates would have read CHEAP. That would have been right for much of
  the first half and wrong from August. This is not evidence for changing the rule.

## 2010-2013 (209 dates, added on 2026-12-23; hindsight)

Scored only after the range's build, validation outputs, README part and firewall result were committed and pushed (`fc0401bf4c`). The rows
overlap heavily: 209 weeks are about two price swings, not 209 tests. Labels and hypotheses only, never inputs.

- **The 2-year call held on 108 of 209 dates:** RICH on 101 of 103, CHEAP on 2 of 68, FAIR on 5 of 38.
- **No date beat SPY over two years.** 9 cleared the 15%/yr hurdle, all between 2012-06-15 and 2012-08-31, and none cleared it over three years.
- **CHEAP did no better than RICH.** The median 2-year total return was -6.6% after CHEAP and +5.6% after RICH. The 21 CHEAP dates of August to
  December 2013 came just before oil prices fell (medians of -27.7% and -23.6%); the only 2 CHEAP dates that held are of June and July 2012.
- **The class follows the quarter's revenue.** At much the same price, the RICH dates after the falling quarters of August 2012 to August 2013 returned a median
  of +15% to +22% by print, and the CHEAP dates after the rising quarters that followed lost about a quarter. One stock and one cycle: a question about revenue
  growth as BASE for a commodity producer, to be tested on other tickers and never tuned here.
- **A high hit rate for RICH is mostly the stock's own weakness against the hurdle,** since nothing beat SPY whatever its class.
- Two years later the price stood nearest the BEAR scenario on 84 dates, BULL on 64 and BASE on 61.

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-04-30) | 11 | +5.8% | -13.2% to +20.0% | 0 | 0 | +5.4% | 11 |
| class RICH, legacy tier WATCHLIST (2010-01-15 to 2010-12-31) | 4 | -11.8% | -33.0% to -6.8% | 0 | 0 | +3.1% | 4 |
| class RICH, legacy tier ACCUMULATE (2010-01-29 to 2010-02-12) | 3 | -1.7% | -2.9% to -0.9% | 0 | 0 | +11.0% | 3 |
| class FAIR, legacy tier WATCHLIST (2010-02-18 to 2010-12-17) | 12 | -14.9% | -27.8% to +8.6% | 0 | 0 | -9.1% | 0 |
| class CHEAP, legacy tier BUY (2010-05-06 to 2010-07-30) | 13 | -5.7% | -16.7% to +1.9% | 0 | 0 | +4.4% | 0 |
| class FAIR, legacy tier ACCUMULATE (2010-08-13 to 2010-10-29) | 5 | -5.2% | -8.2% to -3.7% | 0 | 0 | -1.2% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2010-08-20 to 2010-09-17) | 4 | +0.7% | -2.8% to +4.2% | 0 | 0 | +2.5% | 0 |
| FY09E $6.97 (FY07's) (2010-01-08 to 2010-02-12) | 6 | -2.9% | -13.2% to -0.9% | 0 | 0 | +9.8% | 6 |
| FY10E $6.97 (FY07's) (2010-02-18 to 2010-02-18) | 1 | +8.6% | +8.6% to +8.6% | 0 | 0 | +4.4% | 0 |
| FY10E $5.50 (FY07's) (2010-02-26 to 2010-12-31) | 45 | -4.7% | -33.0% to +20.0% | 0 | 0 | +1.3% | 12 |
| latest print Q3 2009 (2010-01-08 to 2010-02-12) | 6 | -2.9% | -13.2% to -0.9% | 0 | 0 | +9.8% | 6 |
| latest print Q4 2009 (2010-02-18 to 2010-04-30) | 11 | +6.5% | -3.9% to +20.0% | 0 | 0 | +5.4% | 10 |
| latest print Q1 2010 (2010-05-06 to 2010-07-30) | 13 | -5.7% | -16.7% to +1.9% | 0 | 0 | +4.4% | 0 |
| latest print Q2 2010 (2010-08-05 to 2010-10-29) | 13 | -4.7% | -12.1% to +4.2% | 0 | 0 | -1.2% | 0 |
| latest print Q3 2010 (2010-11-04 to 2010-12-31) | 9 | -26.7% | -33.0% to -14.9% | 0 | 0 | -15.2% | 2 |

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2011-01-07 to 2011-01-07) | 1 | -28.5% | -28.5% to -28.5% | 0 | 0 | -21.7% | 0 |
| class RICH, legacy tier AVOID (2011-01-14 to 2011-07-29) | 29 | -31.6% | -40.6% to -25.9% | 0 | 0 | -31.3% | 29 |
| class CHEAP, legacy tier BUY (2011-08-04 to 2011-12-30) | 22 | -3.6% | -19.7% to +10.5% | 0 | 0 | -11.2% | 0 |
| FY10E $5.50 (FY07's) (2011-01-07 to 2011-02-11) | 6 | -33.2% | -34.2% to -28.5% | 0 | 0 | -26.8% | 5 |
| FY11E $5.29 (FY10's) (2011-02-17 to 2011-12-30) | 46 | -25.9% | -40.6% to +10.5% | 0 | 0 | -26.0% | 24 |
| latest print Q3 2010 (2011-01-07 to 2011-02-11) | 6 | -33.2% | -34.2% to -28.5% | 0 | 0 | -26.8% | 5 |
| latest print Q4 2010 (2011-02-17 to 2011-04-29) | 11 | -38.0% | -40.6% to -30.3% | 0 | 0 | -34.5% | 11 |
| latest print Q1 2011 (2011-05-05 to 2011-07-29) | 13 | -28.5% | -31.6% to -25.9% | 0 | 0 | -29.7% | 13 |
| latest print Q2 2011 (2011-08-04 to 2011-10-28) | 13 | -4.1% | -19.7% to +10.5% | 0 | 0 | -12.5% | 0 |
| latest print Q3 2011 (2011-11-03 to 2011-12-30) | 9 | -1.2% | -9.0% to +7.9% | 0 | 0 | -11.1% | 0 |

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-02-10) | 6 | -4.1% | -7.2% to -3.4% | 0 | 0 | -8.6% | 0 |
| class RICH, legacy tier AVOID (2012-02-16 to 2012-11-02) | 18 | +12.9% | -15.1% to +38.6% | 2 | 0 | +10.6% | 16 |
| class FAIR, legacy tier WATCHLIST (2012-03-09 to 2012-05-18) | 10 | +3.5% | -8.7% to +17.8% | 0 | 0 | -12.3% | 0 |
| class FAIR, legacy tier ACCUMULATE (2012-05-25 to 2012-07-27) | 8 | +36.0% | +23.8% to +41.4% | 5 | 0 | +9.0% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2012-06-22 to 2012-07-13) | 2 | +45.4% | +42.3% to +45.4% | 2 | 0 | +15.7% | 2 |
| class RICH, legacy tier WATCHLIST (2012-11-08 to 2012-12-28) | 8 | +22.4% | +5.6% to +29.6% | 0 | 0 | +29.0% | 8 |
| FY11E $5.29 (FY10's) (2012-01-06 to 2012-02-10) | 6 | -4.1% | -7.2% to -3.4% | 0 | 0 | -8.6% | 0 |
| FY12E $5.10 (FY11's) (2012-02-16 to 2012-12-28) | 46 | +17.8% | -15.1% to +45.4% | 9 | 0 | +9.7% | 30 |
| latest print Q3 2011 (2012-01-06 to 2012-02-10) | 6 | -4.1% | -7.2% to -3.4% | 0 | 0 | -8.6% | 0 |
| latest print Q4 2011 (2012-02-16 to 2012-04-27) | 11 | -7.0% | -15.1% to +11.0% | 0 | 0 | -18.3% | 4 |
| latest print Q1 2012 (2012-05-03 to 2012-07-27) | 13 | +33.5% | +8.3% to +45.4% | 7 | 0 | +8.5% | 6 |
| latest print Q2 2012 (2012-08-02 to 2012-11-02) | 14 | +19.0% | -3.3% to +38.6% | 2 | 0 | +11.9% | 12 |
| latest print Q3 2012 (2012-11-08 to 2012-12-28) | 8 | +22.4% | +5.6% to +29.6% | 0 | 0 | +29.0% | 8 |

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2013-01-04 to 2013-07-26) | 15 | +17.3% | -8.2% to +27.5% | 0 | 0 | +23.3% | 15 |
| class RICH, legacy tier AVOID (2013-02-01 to 2013-08-02) | 15 | +11.0% | -8.4% to +24.4% | 0 | 0 | +16.2% | 15 |
| class FAIR, legacy tier WATCHLIST (2013-04-19 to 2013-04-19) | 1 | +31.7% | +31.7% to +31.7% | 0 | 0 | +30.3% | 1 |
| class CHEAP, legacy tier BUY (2013-08-08 to 2013-12-31) | 17 | -27.7% | -49.8% to -16.5% | 0 | 0 | -6.0% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2013-09-20 to 2013-11-01) | 4 | -23.6% | -31.2% to -22.5% | 0 | 0 | -5.7% | 0 |
| class FAIR, legacy tier ACCUMULATE (2013-10-25 to 2013-10-25) | 1 | -27.4% | -27.4% to -27.4% | 0 | 0 | -11.9% | 0 |
| FY12E $5.10 (FY11's) (2013-01-04 to 2013-02-15) | 7 | +14.7% | +7.0% to +15.2% | 0 | 0 | +22.7% | 7 |
| FY13E $5.10 (FY11's) (2013-02-21 to 2013-12-31) | 46 | -8.2% | -49.8% to +31.7% | 0 | 0 | +12.6% | 24 |
| latest print Q3 2012 (2013-01-04 to 2013-02-15) | 7 | +14.7% | +7.0% to +15.2% | 0 | 0 | +22.7% | 7 |
| latest print Q4 2012 (2013-02-21 to 2013-04-26) | 10 | +19.2% | +2.5% to +31.7% | 0 | 0 | +23.3% | 10 |
| latest print Q1 2013 (2013-05-02 to 2013-08-02) | 14 | +17.3% | -8.4% to +24.4% | 0 | 0 | +16.6% | 14 |
| latest print Q2 2013 (2013-08-08 to 2013-11-01) | 13 | -27.4% | -31.3% to -16.5% | 0 | 0 | -0.7% | 0 |
| latest print Q3 2013 (2013-11-07 to 2013-12-31) | 9 | -29.9% | -49.8% to -18.4% | 0 | 0 | -9.3% | 0 |

## 2014-2017 (209 dates, added on 2026-12-23; hindsight)

Scored only after the build, validation outputs, README section and firewall result were committed and pushed (`b3cfccff24`). Same warnings: labels and
hypotheses, never inputs, and 209 overlapping weeks are about one oil-price cycle, not 209 tests.

- **The 2-year call held on 60 of 209 dates:** RICH on 49 of 49, CHEAP on 11 of 159, FAIR on 0 of 1.
- **Two years later the stock had lost money on 172 of the 209 dates** (median -26.9%, from -68.2% to +82.5%). No date of 2014 or 2017 cleared the 15%/yr hurdle, one of
  2015's and ten of 2016's did. Over three years none cleared it and none beat SPY.
- **Every winner was a deep-discount date:** the 11 that cleared run from 2015-12-18 to 2016-03-11, at $20-29, each with the price at least 20% below the EPP floor. Of the 32 CHEAP dates
  that far below it, 11 cleared; of the other 127, none.
- **CHEAP above the floor failed every time:** 80 dates, median -37.4%. CHEAP at or below it: 79 dates, median -3.6%.

Reading it (hypotheses):
- **The weakest input is the revenue behind BASE.** From May 2014 to May 2015, BASE ran at +48% to +130% a year on EnLink's marketing sales and derivative gains, and all 52 of those dates are CHEAP,
  just before and into the oil-price fall. Product sales alone would have changed 63 classes of the range.
- **A stale anchor makes a loss-making producer look cheap.** FY14's $3.91 stands through 2017, when Devon lost $35.55 and $6.52 a share. The low multiple says little about earnings the
  company no longer had.
- **The distance to the EPP floor separated the CHEAP calls better than the class did.** This is seen in one ticker's one cycle, so test it on other producers and other periods.
- RICH held on all 49 dates in a stock that mostly fell: that is weak evidence of skill.

### 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2014-01-03 to 2014-12-26) | 41 | -43.9% | -62.0% to -6.7% | 0 | 0 | -46.1% | 0 |
| class RICH, legacy tier AVOID (2014-02-20 to 2014-05-02) | 11 | -57.4% | -68.2% to -48.1% | 0 | 0 | -32.4% | 11 |
| FY13E $5.10 (FY11's) (2014-01-03 to 2014-02-14) | 7 | -53.7% | -62.0% to -44.5% | 0 | 0 | -14.1% | 0 |
| FY14E $5.10 (FY11's) (2014-02-20 to 2014-12-26) | 45 | -48.1% | -68.2% to -6.7% | 0 | 0 | -44.3% | 11 |
| latest print Q3 2013 (2014-01-03 to 2014-02-14) | 7 | -53.7% | -62.0% to -44.5% | 0 | 0 | -14.1% | 0 |
| latest print Q4 2013 (2014-02-20 to 2014-05-02) | 11 | -57.4% | -68.2% to -48.1% | 0 | 0 | -32.4% | 11 |
| latest print Q1 2014 (2014-05-08 to 2014-08-01) | 13 | -49.9% | -55.4% to -47.1% | 0 | 0 | -53.0% | 0 |
| latest print Q2 2014 (2014-08-07 to 2014-10-31) | 13 | -36.7% | -43.9% to -22.7% | 0 | 0 | -50.0% | 0 |
| latest print Q3 2014 (2014-11-06 to 2014-12-26) | 8 | -21.2% | -33.3% to -6.7% | 0 | 0 | -41.9% | 0 |

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2015-01-02 to 2015-12-31) | 23 | -26.9% | -41.0% to +35.1% | 1 | 0 | -36.8% | 1 |
| class RICH, legacy tier AVOID (2015-05-07 to 2015-07-31) | 13 | -43.0% | -47.5% to -30.7% | 0 | 0 | -31.9% | 13 |
| class RICH, legacy tier WATCHLIST (2015-08-06 to 2015-11-05) | 3 | -21.0% | -28.2% to -15.6% | 0 | 0 | -16.1% | 3 |
| class RICH, legacy tier ACCUMULATE (2015-08-14 to 2015-11-27) | 6 | -16.1% | -30.3% to -10.1% | 0 | 0 | -13.7% | 6 |
| class RICH, legacy tier BUY (2015-08-21 to 2015-12-04) | 7 | -12.5% | -24.3% to -2.6% | 0 | 0 | -3.6% | 7 |
| class FAIR, legacy tier BUY (2015-09-11 to 2015-09-11) | 1 | -16.1% | -16.1% to -16.1% | 0 | 0 | +2.0% | 0 |
| FY14E $5.10 (FY11's) (2015-01-02 to 2015-02-13) | 7 | -22.8% | -29.8% to -20.6% | 0 | 0 | -40.1% | 0 |
| FY15E $3.91 (FY14's) (2015-02-19 to 2015-12-31) | 46 | -27.8% | -47.5% to +35.1% | 1 | 0 | -17.3% | 30 |
| latest print Q3 2014 (2015-01-02 to 2015-02-13) | 7 | -22.8% | -29.8% to -20.6% | 0 | 0 | -40.1% | 0 |
| latest print Q4 2014 (2015-02-19 to 2015-05-01) | 11 | -31.4% | -41.0% to -23.4% | 0 | 0 | -36.5% | 0 |
| latest print Q1 2015 (2015-05-07 to 2015-07-31) | 13 | -43.0% | -47.5% to -30.7% | 0 | 0 | -31.9% | 13 |
| latest print Q2 2015 (2015-08-06 to 2015-10-30) | 13 | -18.8% | -30.3% to -2.5% | 0 | 0 | -5.1% | 11 |
| latest print Q3 2015 (2015-11-05 to 2015-12-31) | 9 | -2.6% | -16.1% to +35.1% | 1 | 0 | -5.6% | 6 |

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2016-01-08 to 2016-12-30) | 52 | +13.3% | -51.8% to +82.5% | 10 | 8 | -1.1% | 10 |
| FY15E $3.91 (FY14's) (2016-01-08 to 2016-02-12) | 6 | +68.0% | +54.1% to +82.5% | 6 | 6 | +50.3% | 6 |
| FY16E $3.91 (FY14's) (2016-02-18 to 2016-12-30) | 46 | +8.5% | -51.8% to +76.5% | 4 | 2 | -2.3% | 4 |
| latest print Q3 2015 (2016-01-08 to 2016-02-12) | 6 | +68.0% | +54.1% to +82.5% | 6 | 6 | +50.3% | 6 |
| latest print Q4 2015 (2016-02-18 to 2016-04-29) | 11 | +21.3% | +1.9% to +76.5% | 4 | 2 | +34.8% | 4 |
| latest print Q1 2016 (2016-05-05 to 2016-07-29) | 13 | +18.7% | +13.3% to +27.4% | 0 | 0 | -0.9% | 0 |
| latest print Q2 2016 (2016-08-04 to 2016-10-28) | 13 | -5.3% | -16.9% to +12.8% | 0 | 0 | -9.2% | 0 |
| latest print Q3 2016 (2016-11-03 to 2016-12-30) | 9 | -42.3% | -51.8% to -19.0% | 0 | 0 | -18.4% | 0 |

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2017-01-06 to 2017-10-27) | 43 | -23.7% | -48.4% to -3.6% | 0 | 0 | -11.9% | 0 |
| class RICH, legacy tier BUY (2017-11-02 to 2017-12-29) | 9 | -38.5% | -43.9% to -36.0% | 0 | 0 | -31.4% | 9 |
| FY16E $3.91 (FY14's) (2017-01-06 to 2017-02-10) | 6 | -41.1% | -48.4% to -40.2% | 0 | 0 | -21.9% | 0 |
| FY17E $3.91 (FY14's) (2017-02-16 to 2017-12-29) | 46 | -23.9% | -43.9% to -3.6% | 0 | 0 | -12.6% | 9 |
| latest print Q3 2016 (2017-01-06 to 2017-02-10) | 6 | -41.1% | -48.4% to -40.2% | 0 | 0 | -21.9% | 0 |
| latest print Q4 2016 (2017-02-16 to 2017-04-28) | 11 | -23.0% | -34.3% to -14.1% | 0 | 0 | -13.8% | 0 |
| latest print Q1 2017 (2017-05-04 to 2017-07-28) | 13 | -15.8% | -23.1% to -3.6% | 0 | 0 | +1.7% | 0 |
| latest print Q2 2017 (2017-08-03 to 2017-10-27) | 13 | -28.5% | -41.5% to -20.6% | 0 | 0 | -14.0% | 0 |
| latest print Q3 2017 (2017-11-02 to 2017-12-29) | 9 | -38.5% | -43.9% to -36.0% | 0 | 0 | -31.4% | 9 |
