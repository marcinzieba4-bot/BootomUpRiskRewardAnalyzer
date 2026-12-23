# DVN retrospective findings (hindsight)

Patterns seen in `outcome.json` for the DVN weekly dates: 105 from 2008-01-04 to 2009-12-31 (the 209 of 2010-2013, the 209 of 2014-2017 the 209 of 2018-2021 and the 259 of 2022-2026 have their own parts at the end), all Devon Energy Corporation (NYSE: DVN).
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

## 2018-2021 (209 dates, added on 2026-12-23; hindsight)

The 209 weekly dates from 2018-01-05 to 2021-12-31, scored only after their point-in-time build, validation outputs, README part and firewall result were committed and pushed
(`44ab5daaca`). Labels and hypotheses, never inputs. 209 overlapping weeks are one oil-price fall and one recovery, not 209 tests.

- **The 2-year call held on 125 of 209 dates:** CHEAP on 105 of 172, RICH on 20 of 35, FAIR on 0 of 2.
- **The date decided the result, not the class.** All 69 dates to 2019-04-26 lost money over two years (median -66.2%), as each horizon ran into or just past the 2020 crash.
  Of the 140 dates after it, 112 cleared the 15%/yr hurdle and 3 lost money.
- **CHEAP failed on all 62 dates to April 2019** (median -67.8%) and never lost money on the 110 after it (median +180.6%).
- **RICH was wrong at the turn:** the 15 dates from 2019-11-07 to 2020-02-14 returned +60.6% to +149.5%, after a fall of more than 75% on the way.
- Over three years 150 of the 209 dates cleared the hurdle, 24 of the first 69 among them.

Reading it (hypotheses):
- **The CHEAP gains of 2020 and 2021 are not evidence for the earnings anchor.** They rest on FY11's $5.10, nine years old and on another accounting method. The same anchor, with the same low
  multiple, gave the 45 failed CHEAP dates of 2018. It says "cheap" at $45 and at $6.
- **The earlier hypothesis on the EPP floor did not carry over as a rule.** In 2014-2017 the winning CHEAP dates were those at least 20% below the floor. Here 56 of 94 such dates cleared, but the 38 before February 2019
  all lost money and the 56 from February 2020 all cleared. The distance measured depth, not timing.
- **The derivative line hurt.** BASE of +54.4% in early 2019 came from a $1.4 billion hedge gain, and those ten CHEAP dates lost 4% to 31%. Revenue without it falls 6.2% that quarter. The mirror case is Q1 2019, where a
  hedge loss made the dates RICH.
- **For use today:** where the earnings anchor is several years old, treat the class as a price signal only, and look at debt, free cash flow and the oil price first. This is one ticker in one cycle; test it on
  other producers before relying on it.

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2018-01-05 to 2018-02-09) | 5 | -38.2% | -44.1% to -31.9% | 0 | 0 | -38.7% | 5 |
| class RICH, legacy tier ACCUMULATE (2018-01-12 to 2018-01-12) | 1 | -41.5% | -41.5% to -41.5% | 0 | 0 | -40.3% | 1 |
| class FAIR, legacy tier BUY (2018-02-16 to 2018-02-16) | 1 | -31.2% | -31.2% to -31.2% | 0 | 0 | -23.8% | 0 |
| class CHEAP, legacy tier BUY (2018-02-22 to 2018-12-28) | 45 | -69.7% | -78.7% to -25.5% | 0 | 0 | -52.1% | 0 |
| FY17E $3.91 (FY14's) (2018-01-05 to 2018-02-16) | 7 | -38.2% | -44.1% to -31.2% | 0 | 0 | -38.7% | 6 |
| FY18E $5.10 (FY11's) (2018-02-22 to 2018-12-28) | 45 | -69.7% | -78.7% to -25.5% | 0 | 0 | -52.1% | 0 |
| latest print Q3 2017 (2018-01-05 to 2018-02-16) | 7 | -38.2% | -44.1% to -31.2% | 0 | 0 | -38.7% | 6 |
| latest print Q4 2017 (2018-02-22 to 2018-04-27) | 10 | -69.9% | -78.7% to -28.9% | 0 | 0 | -24.3% | 0 |
| latest print Q1 2018 (2018-05-03 to 2018-07-27) | 13 | -69.0% | -76.1% to -61.0% | 0 | 0 | -52.1% | 0 |
| latest print Q2 2018 (2018-08-02 to 2018-11-02) | 14 | -71.8% | -74.7% to -67.7% | 0 | 0 | -58.8% | 0 |
| latest print Q3 2018 (2018-11-08 to 2018-12-28) | 8 | -37.7% | -67.1% to -25.5% | 0 | 0 | -48.4% | 0 |

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-11-01) | 29 | -20.6% | -34.1% to +114.2% | 8 | 5 | -51.4% | 8 |
| class RICH, legacy tier AVOID (2019-05-02 to 2019-12-27) | 17 | +7.8% | -20.3% to +86.2% | 3 | 3 | -37.2% | 14 |
| class CHEAP, legacy tier ACCUMULATE (2019-09-20 to 2019-09-20) | 1 | +15.2% | +15.2% to +15.2% | 0 | 0 | -19.5% | 0 |
| class RICH, legacy tier WATCHLIST (2019-11-07 to 2019-12-06) | 4 | +99.8% | +89.0% to +100.5% | 4 | 4 | +15.6% | 0 |
| class RICH, legacy tier ACCUMULATE (2019-11-29 to 2019-11-29) | 1 | +109.3% | +109.3% to +109.3% | 1 | 1 | +22.3% | 0 |
| FY18E $5.10 (FY11's) (2019-01-04 to 2019-02-15) | 7 | -26.6% | -34.1% to -20.6% | 0 | 0 | -53.3% | 0 |
| FY19E $1.52 (FY18's) (2019-02-21 to 2019-12-27) | 45 | +15.2% | -31.1% to +114.2% | 16 | 13 | -28.0% | 22 |
| latest print Q3 2018 (2019-01-04 to 2019-02-15) | 7 | -26.6% | -34.1% to -20.6% | 0 | 0 | -53.3% | 0 |
| latest print Q4 2018 (2019-02-21 to 2019-04-26) | 10 | -26.4% | -31.1% to -4.2% | 0 | 0 | -57.1% | 0 |
| latest print Q1 2019 (2019-05-02 to 2019-08-02) | 14 | +6.6% | -20.3% to +25.2% | 0 | 0 | -37.6% | 14 |
| latest print Q2 2019 (2019-08-08 to 2019-11-01) | 13 | +42.2% | +15.2% to +114.2% | 8 | 5 | -9.6% | 8 |
| latest print Q3 2019 (2019-11-07 to 2019-12-27) | 8 | +91.3% | +60.6% to +109.3% | 8 | 8 | +15.6% | 0 |

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-01-24) | 4 | +105.2% | +84.8% to +112.9% | 4 | 4 | +19.0% | 0 |
| class RICH, legacy tier ACCUMULATE (2020-01-31 to 2020-01-31) | 1 | +149.5% | +149.5% to +149.5% | 1 | 1 | +45.2% | 0 |
| class RICH, legacy tier WATCHLIST (2020-02-07 to 2020-02-14) | 2 | +140.6% | +140.5% to +140.6% | 2 | 2 | +44.5% | 0 |
| class CHEAP, legacy tier BUY (2020-02-20 to 2020-12-31) | 46 | +509.9% | +159.3% to +950.2% | 46 | 46 | +325.8% | 46 |
| FY19E $1.52 (FY18's) (2020-01-03 to 2020-02-14) | 7 | +112.9% | +84.8% to +149.5% | 7 | 7 | +29.2% | 0 |
| FY20E $5.10 (FY11's) (2020-02-20 to 2020-12-31) | 46 | +509.9% | +159.3% to +950.2% | 46 | 46 | +325.8% | 46 |
| latest print Q3 2019 (2020-01-03 to 2020-02-14) | 7 | +112.9% | +84.8% to +149.5% | 7 | 7 | +29.2% | 0 |
| latest print Q4 2019 (2020-02-20 to 2020-05-01) | 11 | +581.8% | +159.3% to +950.2% | 11 | 11 | +295.9% | 11 |
| latest print Q1 2020 (2020-05-07 to 2020-07-31) | 13 | +481.0% | +384.9% to +634.1% | 13 | 13 | +305.8% | 13 |
| latest print Q2 2020 (2020-08-06 to 2020-10-23) | 12 | +621.0% | +421.4% to +756.7% | 12 | 12 | +460.2% | 12 |
| latest print Q3 2020 (2020-10-30 to 2020-12-31) | 10 | +402.4% | +313.1% to +817.2% | 10 | 10 | +309.1% | 10 |

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2021-01-08 to 2021-12-23) | 51 | +114.7% | +18.3% to +339.9% | 43 | 51 | +123.4% | 51 |
| class FAIR, legacy tier BUY (2021-12-31 to 2021-12-31) | 1 | +21.1% | +21.1% to +21.1% | 0 | 1 | +15.4% | 0 |
| FY20E $5.10 (FY11's) (2021-01-08 to 2021-02-12) | 6 | +279.8% | +253.8% to +339.9% | 6 | 6 | +255.2% | 6 |
| FY21E $5.10 (FY11's) (2021-02-18 to 2021-12-31) | 46 | +109.2% | +18.3% to +194.4% | 37 | 46 | +107.3% | 45 |
| latest print Q3 2020 (2021-01-08 to 2021-02-12) | 6 | +279.8% | +253.8% to +339.9% | 6 | 6 | +255.2% | 6 |
| latest print Q4 2020 (2021-02-18 to 2021-04-30) | 11 | +161.6% | +137.4% to +194.4% | 11 | 11 | +180.4% | 11 |
| latest print Q1 2021 (2021-05-06 to 2021-07-30) | 13 | +110.1% | +77.7% to +136.5% | 13 | 13 | +128.7% | 13 |
| latest print Q2 2021 (2021-08-05 to 2021-10-29) | 13 | +92.8% | +30.0% to +126.1% | 12 | 13 | +91.0% | 13 |
| latest print Q3 2021 (2021-11-04 to 2021-12-31) | 9 | +27.6% | +18.3% to +35.0% | 1 | 9 | +24.7% | 8 |

## 2022-2026 (259 dates, added on 2026-12-23; hindsight)

The 259 weekly dates from 2022-01-07 to 2026-12-18, scored only after their point-in-time build, validation outputs, README part and firewall result were committed and pushed
(`0928575a78`). Labels and hypotheses, never inputs. The 155 dates to 2024-12-20 have a 2-year horizon; the 104 after them have none yet, and 52 of those have a 1-year one. The 155 overlapping weeks are one slide from the oil-price
peak of 2022, not 155 tests.

- **The 2-year call held on 30 of 155 dates:** CHEAP on 6 of 90, FAIR on 2 of 43, RICH on 22 of 22.
- **No date to 2024-02-23 cleared the 15%/yr hurdle:** 101 of 112 lost money (median -24.1%, dividends in). Three of the 43 dates after it cleared, all from October 2024 on.
- **CHEAP lost money on 67 of 90 dates** (median -15.2%). RICH, all in 2024, was right because the stock went nowhere (median -0.6%) while SPY gained.
- **Peak earnings made the clearest false signal.** On FY22's $9.12 the stock stood at 4.5-6.2x and was CHEAP on 53 of 54 dates; 50 of the 54 lost money (median -24.3%). FY23 then earned $5.84.
- **A price at or below the BEAR scenario was no floor:** the 30 dates with a Ratio B of zero or less returned -28.3% to +10.3%, and none cleared.
- **One year on, the order turns.** The 51 dates of 2025 with a 1-year return were good whatever the class: medians of +34.1% on 20 CHEAP dates, +63.4% on 9 FAIR and +34.0% on 22 RICH, all 22 of which beat SPY.

Reading it (hypotheses):
- **The low multiple of a peak year is a warning, not a discount.** The method compares the price with the last full year. From August 2023 the latest quarters showed revenue falling 29% to 39%, BASE fell with them to -43.8% a year, and the class stayed CHEAP
  because BULL took the growth from FY21 to FY22, +117.7% a year, from two years only.
- **A rate between two years should not carry a BULL case.** The bounds rule lets it. A test on other tickers with one or two usable years would show whether this is general.
- **The mirror of 2018-2021:** there an old high year made the stock CHEAP at $45 and at $6; here a fresh peak did, at $41 to $57. In both the anchor was above what Devon went on to earn.
- **For use today:** the CHEAP and BUY of August to December 2026 rest on revenue growth that Coterra's consolidation brought, while the shares paid for it are in no input of BASE. On revenue a share the same dates are RICH. Until FY2026 is
  reported, check earnings and free cash flow a share on the new count of about 1,146 million before using that class. This is one ticker; test it on other mergers paid in shares.

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-09-23) | 19 | -2.6% | -19.3% to +10.4% | 0 | 1 | -12.7% | 1 |
| class FAIR, legacy tier BUY (2022-03-04 to 2022-12-30) | 32 | -28.0% | -43.5% to -2.3% | 0 | 0 | -30.7% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-11-11 to 2022-11-11) | 1 | -38.1% | -38.1% to -38.1% | 0 | 0 | -37.0% | 0 |
| FY21E $5.10 (FY11's) (2022-01-07 to 2022-02-11) | 6 | +0.8% | -8.3% to +10.4% | 0 | 1 | -0.3% | 1 |
| FY22E $4.19 (FY21's) (2022-02-17 to 2022-12-30) | 46 | -19.3% | -43.5% to +4.1% | 0 | 0 | -25.9% | 0 |
| latest print Q3 2021 (2022-01-07 to 2022-02-11) | 6 | +0.8% | -8.3% to +10.4% | 0 | 1 | -0.3% | 1 |
| latest print Q4 2021 (2022-02-17 to 2022-04-29) | 11 | -5.7% | -12.0% to +4.1% | 0 | 0 | -18.6% | 0 |
| latest print Q1 2022 (2022-05-04 to 2022-07-29) | 13 | -14.3% | -29.2% to +3.6% | 0 | 0 | -24.7% | 0 |
| latest print Q2 2022 (2022-08-02 to 2022-10-28) | 13 | -29.0% | -42.1% to -18.6% | 0 | 0 | -32.1% | 0 |
| latest print Q3 2022 (2022-11-03 to 2022-12-30) | 9 | -38.1% | -43.5% to -33.6% | 0 | 0 | -34.2% | 0 |

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-29) | 51 | -26.1% | -41.8% to -8.1% | 0 | 0 | -25.0% | 0 |
| class FAIR, legacy tier BUY (2023-09-01 to 2023-09-01) | 1 | -25.8% | -25.8% to -25.8% | 0 | 0 | -33.5% | 0 |
| FY22E $4.19 (FY21's) (2023-01-06 to 2023-02-10) | 6 | -37.4% | -39.3% to -34.7% | 0 | 0 | -31.4% | 0 |
| FY23E $9.12 (FY22's) (2023-02-16 to 2023-12-29) | 46 | -25.6% | -41.8% to -8.1% | 0 | 0 | -24.6% | 0 |
| latest print Q3 2022 (2023-01-06 to 2023-02-10) | 6 | -37.4% | -39.3% to -34.7% | 0 | 0 | -31.4% | 0 |
| latest print Q4 2022 (2023-02-16 to 2023-05-05) | 12 | -30.1% | -41.8% to -12.8% | 0 | 0 | -21.6% | 0 |
| latest print Q1 2023 (2023-05-10 to 2023-07-28) | 12 | -26.6% | -32.0% to -23.6% | 0 | 0 | -22.8% | 0 |
| latest print Q2 2023 (2023-08-03 to 2023-11-03) | 14 | -25.3% | -30.5% to -13.4% | 0 | 0 | -28.8% | 0 |
| latest print Q3 2023 (2023-11-09 to 2023-12-29) | 8 | -14.3% | -17.0% to -8.1% | 0 | 0 | -24.9% | 0 |

### 2024 (the 51 dates with a 2-year horizon)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-12-20) | 11 | +5.0% | -15.2% to +40.0% | 1 | 3 | -17.3% | 3 |
| class RICH, legacy tier WATCHLIST (2024-02-29 to 2024-07-26) | 12 | +1.6% | -9.3% to +4.3% | 0 | 0 | -16.4% | 12 |
| class RICH, legacy tier AVOID (2024-03-22 to 2024-05-31) | 10 | -2.9% | -10.4% to +8.2% | 0 | 0 | -26.6% | 10 |
| class FAIR, legacy tier WATCHLIST (2024-08-02 to 2024-10-11) | 7 | +10.6% | +0.1% to +17.2% | 0 | 0 | -7.7% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2024-09-06 to 2024-11-29) | 9 | +26.4% | +18.3% to +41.5% | 2 | 2 | +8.7% | 2 |
| class FAIR, legacy tier ACCUMULATE (2024-11-07 to 2024-11-22) | 2 | +13.8% | +10.5% to +13.8% | 0 | 0 | +13.7% | 2 |
| FY23E $9.12 (FY22's) (2024-01-05 to 2024-02-23) | 8 | +3.0% | -15.2% to +10.3% | 0 | 0 | -19.9% | 0 |
| FY24E $5.84 (FY23's) (2024-02-29 to 2024-12-20) | 43 | +5.2% | -10.4% to +41.5% | 3 | 5 | -13.4% | 29 |
| latest print Q3 2023 (2024-01-05 to 2024-02-23) | 8 | +3.0% | -15.2% to +10.3% | 0 | 0 | -19.9% | 0 |
| latest print Q4 2023 (2024-02-29 to 2024-04-26) | 9 | +1.6% | -10.4% to +8.2% | 0 | 0 | -28.7% | 9 |
| latest print Q1 2024 (2024-05-03 to 2024-08-02) | 14 | -0.6% | -9.3% to +10.6% | 0 | 0 | -16.4% | 13 |
| latest print Q2 2024 (2024-08-08 to 2024-11-01) | 13 | +21.5% | +0.1% to +41.5% | 2 | 2 | +0.5% | 2 |
| latest print Q3 2024 (2024-11-07 to 2024-12-20) | 7 | +26.2% | +10.5% to +40.0% | 1 | 3 | +17.6% | 5 |

## DVN across 2008-2026 (HINDSIGHT)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py DVN` from the archived models and outcomes; nothing was rebuilt. Labels and
hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 887 scored dates overlap heavily:
they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 515 | 139 (27%) | 20% | -8.3% | -42.6 | 25% |
| FAIR | 86 | 7 (8%) | 9% | -9.1% | -40.9 | 1% |
| RICH | 286 | 253 (88%) | 80% | -8.7% | -31.6 | 8% |
| All | 887 | 399 (45%) |  | -8.4% | -39.6 | 17% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 60.00-121.38 | 9/2/41 | -31.2% | -25.9 | 0 | 36 of 52 |
| 2009 | 39.92-73.50 | 17/0/36 | +31.2% | -13.5 | 26 | 40 of 53 |
| 2010 | 60.71-78.51 | 17/17/18 | -4.3% | -33.6 | 0 | 18 of 52 |
| 2011 | 55.37-93.01 | 22/1/29 | -27.8% | -55.2 | 0 | 29 of 52 |
| 2012 | 51.15-75.19 | 8/18/26 | +14.7% | -31.6 | 9 | 30 of 52 |
| 2013 | 51.44-64.54 | 21/2/30 | +3.7% | -33.7 | 0 | 31 of 53 |
| 2014 | 53.01-79.50 | 41/0/11 | -48.8% | -61.7 | 0 | 11 of 52 |
| 2015 | 28.67-68.61 | 23/1/29 | -26.9% | -48.0 | 1 | 30 of 53 |
| 2016 | 19.70-48.07 | 52/0/0 | +13.1% | -21.9 | 10 | 10 of 52 |
| 2017 | 29.54-48.67 | 43/0/9 | -27.0% | -49.6 | 0 | 9 of 52 |
| 2018 | 21.91-44.72 | 45/1/6 | -68.8% | -82.0 | 0 | 6 of 52 |
| 2019 | 19.80-33.55 | 30/0/22 | +8.9% | -42.0 | 16 | 22 of 52 |
| 2020 | 6.08-26.10 | 46/0/7 | +481.0% | +454.9 | 53 | 46 of 53 |
| 2021 | 16.46-44.05 | 51/1/0 | +112.4% | +107.7 | 43 | 51 of 52 |
| 2022 | 46.12-77.02 | 19/33/0 | -17.4% | -52.4 | 0 | 1 of 52 |
| 2023 | 43.70-65.27 | 51/1/0 | -26.1% | -72.0 | 0 | 0 of 52 |
| 2024 | 30.77-53.42 | 20/9/22 | +4.4% | -32.4 | 3 | 29 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 569 | -13.8% | -44.8 | 23% |
| tier ACCUMULATE | 64 | +0.8% | -23.2 | 6% |
| tier WATCHLIST | 89 | +2.0% | -31.6 | 7% |
| tier AVOID | 165 | -26.5% | -34.3 | 7% |
| price below the EPP floor | 220 | +6.5% | -27.5 | 39% |
| price above the EPP floor | 667 | -9.7% | -40.6 | 10% |
| CHEAP on the highest EPS of the history | 149 | +4.1% | -26.1 | 39% |
| CHEAP on a lower EPS | 366 | -16.6% | -44.5 | 19% |
| label holds in every robustness variant | 635 | -12.9% | -41.5 | 18% |
| label changes in some variant | 252 | -2.5% | -34.5 | 15% |

- **The labels beat their base rates, on a stock that rarely rewarded anyone.** CHEAP was right on 27% of its dates against 20% for calling every date
  CHEAP, RICH on 88% against 80%. DVN beat SPY on 17% of all dates and the median two-year return is -8.4%.
- **Two years made nearly all of CHEAP's successes.** 2020 and 2021 hold 97 of its 139 right calls; outside them CHEAP held on 42 of 418 dates.
- **The entry price (Spearman -0.46), the EPP gap (-0.31) and the P/E percentile (-0.22) have the right sign, Ratio B (-0.11) barely.** The adjusted
  gap (+0.00) and the proxy composite (-0.02) say nothing.
- **The EPP floor worked in the same two years only:** 76 of the 76 dates below it in 2020 and 2021 beat SPY, and 9 of the other 144.
- **BUY was the wrong tier most of the time:** right on 28% of its 569 dates. AVOID was right on 92% of 165.
- **The split by EPS level misleads here.** CHEAP looks better on the highest EPS of the history (right on 61 of 149 dates) than on a lower one (78 of
  366), but 45 of those 61 are 2021 dates on FY2011's $5.10, an old figure that stood in for the loss years. On FY2022's record $9.12, none of 53
  CHEAP dates held.
- **The kind** is DURABLE to 2010-02-18, CYCLICAL to 2018-02-16 and DURABLE again from 2018-02-22, each time from the words of the latest 10-K. It
  changes the label only.
- **Not scored yet:** the 52 dates from late December 2024 rose whatever the label said: medians in one year of +31.7% for CHEAP, +63.4% for FAIR and
  +33.5% for RICH.
- **The 20 dates from 2026-08-06** set Coterra's revenue against a share count from before the deal and make DVN look too cheap. Leave them out of any
  use of these labels.
- **Hypotheses, to test elsewhere and never to fold into DVN's method:** (1) a producer with loss years in its history needs an anchor other than its
  last good year; (2) CHEAP that rests on such an anchor pays only when the commodity itself turns.
