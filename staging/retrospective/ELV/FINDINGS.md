# ELV retrospective findings (hindsight)

Patterns seen in `outcome.json` for the ELV weekly dates: 105 from 2008-01-04 to 2009-12-31, WellPoint, Inc. (NYSE: WLP; ELV is the
series key). They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (4467d053fd, def9fef4be), on
2026-12-22. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today DURABLE, risk 2)
was first seen there, after every model had been committed. Every date has its 6-month, 1-, 2- and 3-year horizons (the latest ends
2012-12-31). Dividends (from 2011) are in the total returns. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`:
CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should miss the hurdle and lag it. Tables from
`retro/generators/elv/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2008-01-04 to 2008-02-01) | 4 | -19.6% | -31.8% to -18.7% | 0 | 0 | -41.9% | 4 |
| class CHEAP, legacy tier BUY (2008-01-24 to 2008-12-26) | 48 | +12.6% | -21.0% to +94.8% | 17 | 43 | +13.8% | 45 |
| FY07E $5.56 (2008-01-04 to 2008-01-18) | 3 | -26.6% | -31.8% to -19.6% | 0 | 0 | -45.6% | 3 |
| FY08E $6.41 (2008-01-24 to 2008-03-07) | 7 | -18.7% | -21.0% to -7.3% | 0 | 3 | -33.7% | 4 |
| FY08E $5.88 (2008-03-14 to 2008-04-18) | 6 | +40.1% | +22.0% to +45.8% | 5 | 6 | +15.1% | 6 |
| FY08E $5.54 (2008-04-24 to 2008-07-18) | 13 | +4.8% | -8.1% to +18.3% | 0 | 13 | +6.4% | 13 |
| FY08E $5.5 (2008-07-24 to 2008-10-17) | 13 | +7.2% | -10.0% to +55.8% | 2 | 13 | +8.2% | 13 |
| FY08E $5.46 (2008-10-23 to 2008-12-26) | 10 | +57.5% | +32.3% to +94.8% | 10 | 8 | +55.1% | 10 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | -26.6% | -31.8% to -19.6% | 0 | 0 | -45.6% | 3 |
| latest print Q4 2007 (2008-01-24 to 2008-04-18) | 13 | -7.3% | -21.0% to +45.8% | 5 | 9 | -23.9% | 10 |
| latest print Q1 2008 (2008-04-24 to 2008-07-18) | 13 | +4.8% | -8.1% to +18.3% | 0 | 13 | +6.4% | 13 |
| latest print Q2 2008 (2008-07-24 to 2008-10-17) | 13 | +7.2% | -10.0% to +55.8% | 2 | 13 | +8.2% | 13 |
| latest print Q3 2008 (2008-10-23 to 2008-12-26) | 10 | +57.5% | +32.3% to +94.8% | 10 | 8 | +55.1% | 10 |
3y (52 dates with one): 20 of 52 cleared, 42 beat SPY; range -33.4% to +125.3%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +46.8% | +7.2% to +116.5% | 37 | 36 | +29.3% | 43 |
| FY08E $5.46 (2009-01-02 to 2009-01-23) | 4 | +53.1% | +29.7% to +67.7% | 3 | 1 | +40.8% | 3 |
| FY09E $4.76 (2009-01-29 to 2009-02-20) | 4 | +49.1% | +42.4% to +62.6% | 4 | 0 | +32.3% | 4 |
| FY09E $5.58 (2009-02-27 to 2009-04-17) | 8 | +89.1% | +64.3% to +116.5% | 8 | 8 | +57.0% | 8 |
| FY09E $5.17 (2009-04-23 to 2009-07-24) | 14 | +63.4% | +42.6% to +81.8% | 14 | 13 | +26.9% | 14 |
| FY09E $5.09 (2009-07-30 to 2009-12-31) | 23 | +25.8% | +7.2% to +46.9% | 8 | 14 | +24.8% | 14 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +53.1% | +29.7% to +67.7% | 3 | 1 | +40.8% | 3 |
| latest print Q4 2008 (2009-01-29 to 2009-04-17) | 12 | +84.7% | +42.4% to +116.5% | 12 | 8 | +49.1% | 12 |
| latest print Q1 2009 (2009-04-23 to 2009-07-24) | 14 | +63.4% | +42.6% to +81.8% | 14 | 13 | +26.9% | 14 |
| latest print Q2 2009 (2009-07-30 to 2009-10-23) | 13 | +25.8% | +7.2% to +46.9% | 4 | 7 | +24.4% | 7 |
| latest print Q3 2009 (2009-10-29 to 2009-12-31) | 10 | +29.3% | +13.1% to +46.2% | 4 | 7 | +26.0% | 7 |
3y (53 dates with one): 18 of 53 cleared, 14 beat SPY; range +4.8% to +108.0%

## What the labels suggest (hypotheses only)

- **By class:** CHEAP 101 dates, median 2-year total return +33.2%, 54 cleared the hurdle, 79 beat SPY, call held on 88; RICH 4, median
  -23.1%, none cleared or beat SPY, call held on all 4. Four RICH dates, all within five weeks, are too few to test the class.
- **Before the March 2008 guidance cut,** the 6 CHEAP dates of 2008-01-24 to 2008-03-07 rested on FY08E $6.41 and returned -21% to -7%; none
  cleared the hurdle, 3 beat SPY. The 8-K of 2008-03-10 cut that guide to $5.76-6.01, and 2008 came in at $4.76. A low multiple of a guide is
  only as good as the guide.
- **The crisis lows carried the series:** the 28 dates from 2008-10-10 to 2009-04-17 returned +30% to +117% (median +58%), 27 cleared the
  hurdle, but only 19 beat SPY: much of it was the market's own rebound.
- **From the Q2 2009 print,** the 23 dates returned +7% to +47% (median +26%), 8 cleared the hurdle, 14 beat SPY: the weakest CHEAP calls of
  2009, made nearest to the floor.
- **The legacy tier did not discriminate:** BUY on every date, so it says nothing about timing here.
- **BASE was too low:** the frozen buyback term reads merger shares as dilution (-10% to -12.5% EPS growth a year). It moved 2 classes, and
  the calls rested on the multiple. A hypothesis about acquirers for a future method version, never a rule to fold back.

# 2010-2013 (added 2026-12-22)

209 weekly dates, 2010-01-08 to 2013-12-31, scored only after their build, README part and firewall result were committed and pushed
(f8704a8148, ee0ad7176c). The same rules apply: labels and hypotheses, never inputs. Every date has its 2- and 3-year horizons (the latest ends
2016-12-30). Tables from `retro/generators/elv/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2010-01-08 to 2010-01-22) | 3 | +11.8% | +9.4% to +12.2% | 0 | 0 | +6.3% | 3 |
| class CHEAP, legacy tier BUY (2010-01-28 to 2010-12-31) | 49 | +12.9% | -1.4% to +36.3% | 6 | 8 | +17.1% | 9 |
| FY09E $5.09 (2010-01-08 to 2010-01-22) | 3 | +11.8% | +9.4% to +12.2% | 0 | 0 | +6.3% | 3 |
| FY10E $9.88 (2010-01-28 to 2010-12-31) | 49 | +12.9% | -1.4% to +36.3% | 6 | 8 | +17.1% | 9 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +11.8% | +9.4% to +12.2% | 0 | 0 | +6.3% | 3 |
| latest print Q4 2009 (2010-01-28 to 2010-04-23) | 13 | +9.8% | +3.1% to +24.0% | 0 | 1 | +12.0% | 1 |
| latest print Q1 2010 (2010-04-29 to 2010-07-23) | 13 | +32.0% | +18.3% to +36.3% | 6 | 7 | +29.8% | 8 |
| latest print Q2 2010 (2010-07-29 to 2010-10-29) | 14 | +12.9% | +2.1% to +18.2% | 0 | 0 | +19.9% | 0 |
| latest print Q3 2010 (2010-11-04 to 2010-12-31) | 9 | +4.6% | -1.4% to +11.2% | 0 | 0 | +11.5% | 0 |
3y (52 dates with one): 31 of 52 cleared, 27 beat SPY; range -2.7% to +78.2%

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 39 | +31.9% | -5.9% to +51.9% | 19 | 2 | +4.6% | 19 |
| class FAIR, legacy tier ACCUMULATE (2011-04-28 to 2011-06-17) | 4 | +6.5% | -1.8% to +7.4% | 0 | 0 | -16.7% | 0 |
| class RICH, legacy tier ACCUMULATE (2011-05-06 to 2011-07-08) | 7 | +2.2% | -2.8% to +9.6% | 0 | 0 | -19.8% | 7 |
| class CHEAP, legacy tier ACCUMULATE (2011-07-15 to 2011-07-22) | 2 | +20.1% | +17.6% to +20.1% | 0 | 0 | -12.0% | 0 |
| FY10E $9.88 (2011-01-07 to 2011-01-21) | 3 | +2.4% | +1.6% to +5.6% | 0 | 0 | +2.3% | 0 |
| FY11E $6.94 (2011-01-27 to 2011-07-22) | 26 | +1.7% | -5.9% to +20.1% | 0 | 0 | -12.0% | 7 |
| FY11E $7 (2011-07-28 to 2011-10-21) | 13 | +36.0% | +27.5% to +51.9% | 11 | 2 | +8.9% | 11 |
| FY11E $7.23 (2011-10-27 to 2011-12-30) | 10 | +39.1% | +22.7% to +50.9% | 8 | 0 | +14.4% | 8 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +2.4% | +1.6% to +5.6% | 0 | 0 | +2.3% | 0 |
| latest print Q4 2010 (2011-01-27 to 2011-04-21) | 13 | -1.5% | -5.9% to +6.2% | 0 | 0 | -7.8% | 0 |
| latest print Q1 2011 (2011-04-28 to 2011-07-22) | 13 | +4.0% | -2.8% to +20.1% | 0 | 0 | -17.4% | 7 |
| latest print Q2 2011 (2011-07-28 to 2011-10-21) | 13 | +36.0% | +27.5% to +51.9% | 11 | 2 | +8.9% | 11 |
| latest print Q3 2011 (2011-10-27 to 2011-12-30) | 10 | +39.1% | +22.7% to +50.9% | 8 | 0 | +14.4% | 8 |
3y (52 dates with one): 27 of 52 cleared, 27 beat SPY; range +29.1% to +106.2%

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2012-01-06 to 2012-06-22) | 11 | +56.5% | +22.8% to +67.5% | 8 | 8 | +30.7% | 3 |
| class CHEAP, legacy tier BUY (2012-01-26 to 2012-12-28) | 39 | +99.5% | +34.1% to +134.4% | 39 | 35 | +63.0% | 39 |
| class RICH, legacy tier ACCUMULATE (2012-03-30 to 2012-03-30) | 1 | +38.5% | +38.5% to +38.5% | 1 | 1 | +15.0% | 0 |
| class FAIR, legacy tier BUY (2012-04-05 to 2012-04-05) | 1 | +38.7% | +38.7% to +38.7% | 1 | 1 | +18.1% | 1 |
| FY11E $7.23 (2012-01-06 to 2012-01-20) | 3 | +30.0% | +22.8% to +30.0% | 0 | 0 | +11.3% | 3 |
| FY12E $7.25 (2012-01-26 to 2012-07-20) | 26 | +53.8% | +34.1% to +90.3% | 26 | 22 | +27.9% | 17 |
| FY12E $7.35 (2012-07-26 to 2012-11-02) | 15 | +101.7% | +91.0% to +118.1% | 15 | 15 | +66.0% | 15 |
| FY12E $7.42 (2012-11-08 to 2012-12-28) | 8 | +127.2% | +114.0% to +134.4% | 8 | 8 | +84.1% | 8 |
| latest print Q3 2011 (2012-01-06 to 2012-01-20) | 3 | +30.0% | +22.8% to +30.0% | 0 | 0 | +11.3% | 3 |
| latest print Q4 2011 (2012-01-26 to 2012-04-20) | 13 | +38.7% | +34.1% to +53.8% | 13 | 9 | +24.1% | 12 |
| latest print Q1 2012 (2012-04-26 to 2012-07-20) | 13 | +64.4% | +42.5% to +90.3% | 13 | 13 | +33.1% | 5 |
| latest print Q2 2012 (2012-07-26 to 2012-11-02) | 15 | +101.7% | +91.0% to +118.1% | 15 | 15 | +66.0% | 15 |
| latest print Q3 2012 (2012-11-08 to 2012-12-28) | 8 | +127.2% | +114.0% to +134.4% | 8 | 8 | +84.1% | 8 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +82.9% to +192.1%

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-06-21) | 25 | +119.2% | +109.6% to +152.8% | 25 | 25 | +75.2% | 25 |
| class FAIR, legacy tier BUY (2013-06-28 to 2013-09-20) | 3 | +103.6% | +83.2% to +105.8% | 3 | 3 | +65.3% | 0 |
| class FAIR, legacy tier ACCUMULATE (2013-07-12 to 2013-12-20) | 19 | +73.4% | +58.1% to +91.4% | 19 | 19 | +63.4% | 0 |
| class RICH, legacy tier ACCUMULATE (2013-11-15 to 2013-12-31) | 6 | +51.6% | +45.4% to +57.2% | 6 | 6 | +60.0% | 0 |
| FY12E $7.42 (2013-01-04 to 2013-01-18) | 3 | +117.1% | +115.5% to +121.9% | 3 | 3 | +76.6% | 3 |
| FY13E $8.18 (2013-01-24 to 2013-12-31) | 50 | +91.4% | +45.4% to +152.8% | 50 | 50 | +67.7% | 22 |
| latest print Q3 2012 (2013-01-04 to 2013-01-18) | 3 | +117.1% | +115.5% to +121.9% | 3 | 3 | +76.6% | 3 |
| latest print Q4 2012 (2013-01-24 to 2013-04-19) | 13 | +131.6% | +109.6% to +152.8% | 13 | 13 | +81.7% | 13 |
| latest print Q1 2013 (2013-04-25 to 2013-07-19) | 13 | +112.3% | +87.0% to +122.6% | 13 | 13 | +67.7% | 9 |
| latest print Q2 2013 (2013-07-25 to 2013-10-18) | 13 | +73.8% | +63.0% to +83.6% | 13 | 13 | +63.3% | 0 |
| latest print Q3 2013 (2013-10-24 to 2013-12-31) | 11 | +57.2% | +45.4% to +73.4% | 11 | 11 | +62.6% | 0 |
3y (53 dates with one): 47 of 53 cleared, 53 beat SPY; range +44.9% to +144.5%

## What the 2010-2013 labels suggest (hypotheses only)

- **By class, no discrimination over the whole range:** CHEAP 154 dates, median 2-year total return +35.5%, 89 cleared the hurdle, 70 beat SPY,
  call held on 92; RICH 28, +40.5%, 15 cleared, 15 beat SPY, held on 13; FAIR 27, +69.6%, 23 cleared, 23 beat SPY, held on 1. The date
  mattered more than the class: RICH and FAIR dates sit mostly in 2012-2013, when every class rose.
- **CHEAP on a multiple with a one-time gain in it was weak.** The 52 CHEAP dates of 2010-01-28 to 2011-01-21 rested on FY2009's $9.88: median
  +12.5%, 6 cleared the hurdle, 8 beat SPY, call held on 9. The rule kept the year by a narrow margin. A hypothesis for a future method
  version: a gain near half of net income deserves the same treatment as one above it. It must be tested on other tickers.
- **To July 2011 CHEAP and the other classes were close:** 67 CHEAP dates had a median of +10.9% (6 cleared), and 14 RICH or FAIR dates +5.2%
  (none cleared).
- **From the Q2 2011 print on, CHEAP was strong:** 87 dates, median +100.4%, 83 cleared the hurdle, 62 beat SPY, held on 83. The 41 RICH
  and FAIR dates rose too (median +63.0%, 38 cleared), and those calls held on 4.
- **The best entries followed the July 2012 guidance cut** ($7.30-7.40 against "at least $7.57"): the 15 dates on that print returned +91% to
  +118%. That is the reverse of the March 2008 cut. One case each way says nothing about guidance cuts as such.
- **RICH in early 2012 and late 2013 was wrong:** 9 of the 12 RICH dates of January to June 2012 and all 6 of November and December 2013 cleared
  the hurdle. In 2012 the price was at 9.1-10.2x against a median of 13.2-13.4x; in late 2013 at 11.0-11.4x against 10.5x.
- **The legacy tier pointed the wrong way:** ACCUMULATE (39 dates) had a median of +57.2%, BUY (170) +36.1%.
- **Overlap:** weekly dates share most of their 2-year windows, so 209 dates hold only a few independent observations of one stock in one
  rising market.

# 2014-2017 (added 2026-12-22)

209 weekly dates, 2014-01-03 to 2017-12-29, scored only after their build, README part and firewall result were committed and pushed
(a55fde9417, f2ba020eda). The same rules apply: labels and hypotheses, never inputs. Every date has its 2- and 3-year horizons. Tables from
`retro/generators/elv/findings_tables.py 2014,2015,2016,2017`.

## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2014-01-03 to 2014-04-25) | 12 | +52.9% | +43.3% to +60.2% | 12 | 12 | +61.9% | 0 |
| class FAIR, legacy tier ACCUMULATE (2014-01-17 to 2014-01-24) | 2 | +72.9% | +62.9% to +72.9% | 2 | 2 | +75.5% | 0 |
| class RICH, legacy tier WATCHLIST (2014-03-21 to 2014-08-08) | 16 | +26.6% | +20.4% to +55.5% | 6 | 16 | +32.4% | 0 |
| class RICH, legacy tier AVOID (2014-07-18 to 2014-12-26) | 22 | +13.0% | +2.6% to +27.4% | 0 | 11 | +10.7% | 11 |
| FY13E $8.18 (2014-01-03 to 2014-01-10) | 2 | +58.5% | +48.3% to +58.5% | 2 | 2 | +62.9% | 0 |
| FY13E $8.2 (2014-01-17 to 2014-01-24) | 2 | +72.9% | +62.9% to +72.9% | 2 | 2 | +75.5% | 0 |
| FY14E $8.2 (2014-01-30 to 2014-02-14) | 3 | +50.7% | +43.3% to +53.5% | 3 | 3 | +68.4% | 0 |
| FY14E $8.67 (2014-02-21 to 2014-10-24) | 36 | +26.5% | +4.7% to +60.2% | 13 | 27 | +30.2% | 9 |
| FY14E $8.88 (2014-10-30 to 2014-12-26) | 9 | +15.8% | +2.6% to +23.0% | 0 | 7 | +5.5% | 2 |
| latest print Q3 2013 (2014-01-03 to 2014-01-24) | 4 | +62.9% | +48.3% to +72.9% | 4 | 4 | +73.0% | 0 |
| latest print Q4 2013 (2014-01-30 to 2014-04-25) | 13 | +51.0% | +43.3% to +60.2% | 13 | 13 | +57.6% | 0 |
| latest print Q1 2014 (2014-05-01 to 2014-07-25) | 13 | +26.6% | +20.4% to +44.1% | 3 | 13 | +31.6% | 0 |
| latest print Q2 2014 (2014-07-31 to 2014-10-24) | 13 | +10.6% | +4.7% to +23.9% | 0 | 4 | +14.5% | 9 |
| latest print Q3 2014 (2014-10-30 to 2014-12-26) | 9 | +15.8% | +2.6% to +23.0% | 0 | 7 | +5.5% | 2 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +54.8% to +95.4%
1-year total return +4.4% to +69.2%; 2-year excess over SPY -10.1 to +61.9 points.
Largest drawdown within two years -31.5% to -25.2%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +21.3% | +7.1% to +73.4% | 17 | 27 | -0.6% | 26 |
| FY14E $8.88 (2015-01-02 to 2015-01-09) | 2 | +18.7% | +13.9% to +18.7% | 0 | 1 | +6.3% | 1 |
| FY14E $8.99 (2015-01-16 to 2015-01-23) | 2 | +13.0% | +10.3% to +13.0% | 0 | 0 | -1.7% | 2 |
| FY15E $8.99 (2015-01-29 to 2015-02-20) | 4 | +19.3% | +14.4% to +19.5% | 0 | 2 | -2.1% | 2 |
| FY15E $8.96 (2015-02-27 to 2015-10-23) | 35 | +19.9% | +7.1% to +42.6% | 7 | 14 | -6.3% | 21 |
| FY15E $9.58 (2015-10-29 to 2015-12-31) | 10 | +68.8% | +53.2% to +73.4% | 10 | 10 | +33.1% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | +13.9% | +10.3% to +18.7% | 0 | 1 | +2.8% | 3 |
| latest print Q4 2014 (2015-01-29 to 2015-04-24) | 13 | +14.4% | +7.1% to +19.5% | 0 | 2 | -7.9% | 11 |
| latest print Q1 2015 (2015-04-30 to 2015-07-24) | 13 | +18.5% | +10.6% to +30.0% | 0 | 4 | -9.3% | 9 |
| latest print Q2 2015 (2015-07-30 to 2015-10-23) | 13 | +35.1% | +24.6% to +42.6% | 7 | 10 | +13.4% | 3 |
| latest print Q3 2015 (2015-10-29 to 2015-12-31) | 10 | +68.8% | +53.2% to +73.4% | 10 | 10 | +33.1% | 0 |

3y (53 dates with one): 40 of 53 cleared, 53 beat SPY; range +41.3% to +126.9%
1-year total return -21.7% to +13.1%; 2-year excess over SPY -10.8 to +43.4 points.
Largest drawdown within two years -31.5% to -20.4%.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 48 | +88.9% | +56.9% to +130.6% | 48 | 48 | +62.9% | 0 |
| class RICH, legacy tier WATCHLIST (2016-10-07 to 2016-11-03) | 4 | +128.8% | +123.1% to +130.9% | 4 | 4 | +98.3% | 0 |
| FY15E $9.58 (2016-01-08 to 2016-01-08) | 1 | +79.5% | +79.5% to +79.5% | 1 | 1 | +41.7% | 0 |
| FY15E $9.38 (2016-01-15 to 2016-01-22) | 2 | +81.6% | +80.9% to +81.6% | 2 | 2 | +39.8% | 0 |
| FY16E $9.38 (2016-01-28 to 2016-10-28) | 40 | +89.4% | +56.9% to +130.9% | 40 | 40 | +62.9% | 0 |
| FY16E $9.28 (2016-11-03 to 2016-12-30) | 9 | +97.8% | +76.5% to +127.9% | 9 | 9 | +71.3% | 0 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +80.9% | +79.5% to +81.6% | 3 | 3 | +39.8% | 0 |
| latest print Q4 2015 (2016-01-28 to 2016-04-22) | 13 | +66.5% | +56.9% to +108.4% | 13 | 13 | +45.2% | 0 |
| latest print Q1 2016 (2016-04-28 to 2016-07-22) | 13 | +77.8% | +69.8% to +98.1% | 13 | 13 | +62.7% | 0 |
| latest print Q2 2016 (2016-07-28 to 2016-10-28) | 14 | +119.8% | +91.9% to +130.9% | 14 | 14 | +84.1% | 0 |
| latest print Q3 2016 (2016-11-03 to 2016-12-30) | 9 | +97.8% | +76.5% to +127.9% | 9 | 9 | +71.3% | 0 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +71.1% to +158.9%
1-year total return +8.4% to +78.7%; 2-year excess over SPY +24.3 to +96.9 points.
Largest drawdown within two years -20.4% to -16.5%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +52.7% | +26.9% to +98.0% | 42 | 52 | +47.3% | 0 |
| FY16E $9.28 (2017-01-06 to 2017-01-06) | 1 | +77.1% | +77.1% to +77.1% | 1 | 1 | +73.6% | 0 |
| FY16E $9.21 (2017-01-13 to 2017-01-27) | 3 | +80.5% | +76.6% to +81.5% | 3 | 3 | +66.8% | 0 |
| FY17E $9.21 (2017-02-02 to 2017-10-20) | 38 | +53.6% | +28.3% to +98.0% | 34 | 38 | +48.3% | 0 |
| FY17E $10.8 (2017-10-26 to 2017-12-29) | 10 | +32.0% | +26.9% to +38.9% | 4 | 10 | +24.8% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-01-27) | 4 | +80.5% | +76.6% to +81.5% | 4 | 4 | +69.0% | 0 |
| latest print Q4 2016 (2017-02-02 to 2017-04-21) | 12 | +88.8% | +46.3% to +98.0% | 12 | 12 | +59.3% | 0 |
| latest print Q1 2017 (2017-04-27 to 2017-07-21) | 13 | +53.2% | +48.4% to +64.4% | 13 | 13 | +45.2% | 0 |
| latest print Q2 2017 (2017-07-27 to 2017-10-20) | 13 | +38.2% | +28.3% to +66.7% | 9 | 13 | +46.3% | 0 |
| latest print Q3 2017 (2017-10-26 to 2017-12-29) | 10 | +32.0% | +26.9% to +38.9% | 4 | 10 | +24.8% | 0 |

3y (52 dates with one): 24 of 52 cleared, 47 beat SPY; range +26.6% to +114.3%
1-year total return +13.0% to +70.1%; 2-year excess over SPY +4.0 to +75.8 points.
Largest drawdown within two years -26.0% to -16.5%.

## What the 2014-2017 labels suggest (hypotheses only)

- **RICH was wrong on most dates.** 207 RICH dates had a median 2-year total return of +48.4%; 129 cleared the hurdle, 170 beat SPY, and the
  call held on 37. The 2 FAIR dates (January 2014) returned +62.9% and +72.9%.
- **The call held only around the 2015 high:** all 37 dates lie between 2014-08-29 and 2015-10-16. The 65 dates on the Q2 2014 to Q2 2015
  prints had a median of +17.2%, 7 cleared and 28 beat SPY. None of the other 144 dates held.
- **The window drove it, not one input.** The ten-year median of 10x came from 2008-2012, and the multiple went from 10x to 21x. Of the
  encodings tested, only every signal at its XBULL value moves more than 5 classes (52); a five-year window moves 2. A hypothesis for a future method version: a rule for when a
  trough decade stops being the reference. It must be tested on other tickers, above all on those whose multiple did not recover.
- **The price landed nearest BULL on 92 dates, XBULL on 103 and BASE on 14.** It never landed at BEAR, whose -29.8%/yr is the year after the
  NextRx gain. One distorted year set the bear case for four years.
- **The legacy tier pointed the wrong way again:** AVOID (175 dates) had a median of +51.1%, WATCHLIST (20) +34.8%, ACCUMULATE (14) +53.5%.
- **The Cigna merger:** the 98 dates from the published proposal (2015-06-22) to the termination (2017-05-12) had a median of +77.8%, and 93 beat SPY. One
  deal says nothing about blocked mergers as such.
- **Overlap:** weekly dates share most of their 2-year windows, so 209 dates hold only a few independent observations of one stock in one
  rising market.

# 2018-2021 (added 2026-12-22)

209 weekly dates, 2018-01-05 to 2021-12-31, scored only after their build, README part and firewall result were committed and pushed
(9de20bb8ff, 69c53d383f). The same rules apply: labels and hypotheses, never inputs. Every date has its 2- and 3-year horizons. Tables from
`retro/generators/elv/findings_tables.py 2018,2019,2020,2021`.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +13.1% | -16.0% to +34.1% | 2 | 18 | +11.4% | 34 |
| FY17E $10.8 (2018-01-05 to 2018-01-26) | 4 | +29.3% | +17.5% to +30.9% | 0 | 3 | +16.5% | 1 |
| FY18E $14.3 (2018-02-01 to 2018-12-28) | 48 | +12.1% | -16.0% to +34.1% | 2 | 15 | +10.6% | 33 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | +29.3% | +17.5% to +30.9% | 0 | 3 | +16.5% | 1 |
| latest print Q4 2017 (2018-02-01 to 2018-04-20) | 12 | +18.2% | -16.0% to +29.4% | 0 | 8 | +20.8% | 4 |
| latest print Q1 2018 (2018-04-26 to 2018-07-20) | 13 | +14.1% | +5.5% to +34.1% | 2 | 7 | +14.8% | 6 |
| latest print Q2 2018 (2018-07-26 to 2018-10-26) | 14 | +7.5% | -3.7% to +15.4% | 0 | 0 | +1.6% | 14 |
| latest print Q3 2018 (2018-11-01 to 2018-12-28) | 9 | +15.1% | +5.1% to +24.4% | 0 | 0 | -1.0% | 9 |
3y (52 dates with one): 29 of 52 cleared, 19 beat SPY; range +24.0% to +83.6%
1-year total return -12.1% to 41.2%; 2-year excess over SPY -33.2 to 18.1 points.
Largest drawdown within two years -45.0% to -26.0%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +44.6% | -4.5% to +70.1% | 36 | 15 | +15.1% | 16 |
| FY18E $14.3 (2019-01-04 to 2019-01-25) | 4 | +30.3% | +18.2% to +34.7% | 1 | 0 | +8.9% | 3 |
| FY19E $14.2 (2019-01-31 to 2019-12-27) | 48 | +45.0% | -4.5% to +70.1% | 35 | 15 | +15.7% | 13 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | +30.3% | +18.2% to +34.7% | 1 | 0 | +8.9% | 3 |
| latest print Q4 2018 (2019-01-31 to 2019-04-18) | 12 | +17.5% | -4.5% to +59.8% | 2 | 1 | -4.9% | 10 |
| latest print Q1 2019 (2019-04-25 to 2019-07-19) | 13 | +42.2% | +29.8% to +52.5% | 10 | 4 | +12.2% | 3 |
| latest print Q2 2019 (2019-07-25 to 2019-10-18) | 13 | +48.8% | +32.7% to +66.8% | 13 | 5 | +35.0% | 0 |
| latest print Q3 2019 (2019-10-24 to 2019-12-27) | 10 | +52.7% | +44.4% to +70.1% | 10 | 5 | +27.6% | 0 |
3y (52 dates with one): 48 of 52 cleared, 42 beat SPY; range +43.8% to +119.1%
1-year total return -35.3% to 25.5%; 2-year excess over SPY -51.7 to 15.4 points.
Largest drawdown within two years -45.0% to -43.2%.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-04) | 7 | +51.9% | +45.0% to +65.0% | 7 | 6 | +29.1% | 0 |
| class FAIR, legacy tier WATCHLIST (2020-01-30 to 2020-10-23) | 5 | +65.6% | +61.7% to +69.4% | 5 | 5 | +50.6% | 0 |
| class RICH, legacy tier WATCHLIST (2020-02-21 to 2020-12-31) | 9 | +67.3% | +54.2% to +71.9% | 9 | 9 | +52.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2020-02-28 to 2020-09-18) | 2 | +85.3% | +79.0% to +85.3% | 2 | 2 | +74.0% | 2 |
| class FAIR, legacy tier ACCUMULATE (2020-03-13 to 2020-10-29) | 17 | +78.0% | +68.6% to +102.4% | 17 | 17 | +58.4% | 0 |
| class CHEAP, legacy tier BUY (2020-03-20 to 2020-09-25) | 5 | +119.5% | +81.5% to +154.0% | 5 | 5 | +82.9% | 5 |
| class FAIR, legacy tier BUY (2020-04-09 to 2020-07-24) | 8 | +86.9% | +70.1% to +118.3% | 8 | 8 | +65.7% | 0 |
| FY19E $14.2 (2020-01-03 to 2020-01-24) | 4 | +54.0% | +45.0% to +59.4% | 4 | 3 | +27.0% | 0 |
| FY20E $18.5 (2020-01-30 to 2020-12-31) | 49 | +76.8% | +50.4% to +154.0% | 49 | 49 | +57.2% | 7 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +54.0% | +45.0% to +59.4% | 4 | 3 | +27.0% | 0 |
| latest print Q4 2019 (2020-01-30 to 2020-04-24) | 13 | +79.0% | +51.9% to +154.0% | 13 | 13 | +54.8% | 4 |
| latest print Q1 2020 (2020-04-30 to 2020-07-24) | 13 | +81.9% | +70.1% to +93.4% | 13 | 13 | +62.9% | 0 |
| latest print Q2 2020 (2020-07-30 to 2020-10-23) | 13 | +76.8% | +61.7% to +94.9% | 13 | 13 | +61.4% | 3 |
| latest print Q3 2020 (2020-10-29 to 2020-12-31) | 10 | +67.3% | +50.4% to +102.4% | 10 | 10 | +54.5% | 0 |
3y (53 dates with one): 49 of 53 cleared, 53 beat SPY; range +43.1% to +151.0%
1-year total return -1.1% to 86.9%; 2-year excess over SPY -1.4 to 80.9 points.
Largest drawdown within two years -43.2% to -15.1%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 49 | +21.3% | +3.9% to +71.1% | 10 | 49 | +25.2% | 0 |
| class RICH, legacy tier WATCHLIST (2021-01-22 to 2021-02-12) | 3 | +67.6% | +55.7% to +72.2% | 3 | 3 | +67.8% | 0 |
| FY20E $18.5 (2021-01-08 to 2021-01-22) | 3 | +50.9% | +43.9% to +55.7% | 3 | 3 | +48.8% | 0 |
| FY21E $18 (2021-01-28 to 2021-12-31) | 49 | +21.3% | +3.9% to +72.2% | 10 | 49 | +25.2% | 0 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | +50.9% | +43.9% to +55.7% | 3 | 3 | +48.8% | 0 |
| latest print Q4 2020 (2021-01-28 to 2021-04-16) | 12 | +43.8% | +25.7% to +72.2% | 10 | 12 | +47.0% | 0 |
| latest print Q1 2021 (2021-04-22 to 2021-07-16) | 13 | +19.6% | +13.2% to +26.2% | 0 | 13 | +23.6% | 0 |
| latest print Q2 2021 (2021-07-22 to 2021-10-15) | 13 | +24.2% | +18.3% to +31.8% | 0 | 13 | +25.8% | 0 |
| latest print Q3 2021 (2021-10-21 to 2021-12-31) | 11 | +7.9% | +3.9% to +24.7% | 0 | 11 | +8.4% | 0 |
3y (52 dates with one): 10 of 52 cleared, 39 beat SPY; range -16.7% to +79.2%
1-year total return 11.8% to 55.6%; 2-year excess over SPY 1.3 to 65.2 points.
Largest drawdown within two years -24.3% to -16.1%.

## What the 2018-2021 labels suggest (hypotheses only)

- **RICH held on 50 of 172 dates,** all between 2018-01-26 and 2019-07-19, whose two years end between January 2020 and July 2021. The RICH dates had a
  median 2-year total return of +24.8%; 67 cleared the hurdle and 100 beat SPY.
- **2020 paid at every label.** The 37 dates that were FAIR or CHEAP had a median of +80.1%, all above the hurdle and SPY; the 16 RICH dates of the same
  year had +65.0%, and all cleared too. The 7 CHEAP dates (+94.9%) are the best group, but they are one spring and one September.
- **The legacy tier ordered the returns this time:** AVOID +23.5%, WATCHLIST +67.3%, ACCUMULATE +79.0%, BUY +87.3%. The year does most of that: every BUY and
  ACCUMULATE date is in 2020. In 2014-2017 the tier pointed the other way.
- **The change came from one print.** FY2019's $18.47 replacing $14.19 moved the multiple from 21x to 14x. A bound of "greater than $18.00" had stood for
  a year without being used. Reading bounds as points moves 35 classes, most of them in this range's best year. A hypothesis for a future method version: a one-sided bound above last
  year's EPS is a floor for the current EPS. It must be tested on the other tickers with bounds before any use.
- **The price landed nearest XBULL on 149 dates, BULL on 59 and BASE on 1,** never at BEAR.
- **Late 2021 was the weakest start:** the 11 dates on the Q3 2021 print, at 22x to 26x earnings, had a median of +7.9%, yet all beat SPY, so the RICH call failed there too.
- **Overlap:** weekly dates share most of their 2-year windows, so 209 dates hold only a few independent observations of one stock.

# 2022-2026 (added 2026-12-22)

259 weekly dates, 2022-01-07 to 2026-12-18, scored only after their build, README part and firewall result were committed and pushed
(fd03b22e4b, 4f0cac2a0f). The same rules apply: labels and hypotheses, never inputs. 155 dates (to 2024-12-20) have a 2-year horizon; 104 do not
yet, so 2025 and 2026 have only the partial labels below. Tables from `retro/generators/elv/findings_tables.py 2022,2023,2024,2025,2026`.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 52 | +10.7% | -25.7% to +22.9% | 0 | 3 | +0.4% | 49 |
| FY21E $18 (2022-01-07 to 2022-01-21) | 3 | +7.7% | +7.5% to +12.9% | 0 | 2 | +4.9% | 1 |
| FY22E $24.7 (2022-01-27 to 2022-12-30) | 49 | +10.7% | -25.7% to +22.9% | 0 | 1 | +0.0% | 48 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | +7.7% | +7.5% to +12.9% | 0 | 2 | +4.9% | 1 |
| latest print Q4 2021 (2022-01-27 to 2022-04-14) | 12 | +11.4% | -1.5% to +17.4% | 0 | 1 | +0.1% | 11 |
| latest print Q1 2022 (2022-04-21 to 2022-07-15) | 13 | +12.2% | +2.4% to +22.9% | 0 | 0 | -2.4% | 13 |
| latest print Q2 2022 (2022-07-21 to 2022-10-14) | 13 | +12.6% | +7.9% to +20.3% | 0 | 0 | +3.6% | 13 |
| latest print Q3 2022 (2022-10-20 to 2022-12-30) | 11 | -19.6% | -25.7% to -11.0% | 0 | 0 | -3.5% | 11 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -37.9% to -1.6%
1-year total return -17.7% to 14.2%; 2-year excess over SPY -84.5 to 9.7 points.
Largest drawdown within two years -34.9% to -24.3%.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 43 | -17.1% | -39.0% to -3.3% | 0 | 0 | -2.6% | 43 |
| class RICH, legacy tier WATCHLIST (2023-07-07 to 2023-11-03) | 9 | -23.6% | -27.6% to -16.2% | 0 | 0 | -11.9% | 9 |
| FY22E $24.7 (2023-01-06 to 2023-01-20) | 3 | -17.1% | -17.5% to -15.3% | 0 | 0 | +2.3% | 3 |
| FY23E $24.8 (2023-01-26 to 2023-12-29) | 49 | -19.3% | -39.0% to -3.3% | 0 | 0 | -4.6% | 49 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | -17.1% | -17.5% to -15.3% | 0 | 0 | +2.3% | 3 |
| latest print Q4 2022 (2023-01-26 to 2023-04-14) | 12 | -8.7% | -18.9% to -3.3% | 0 | 0 | +1.8% | 12 |
| latest print Q1 2023 (2023-04-20 to 2023-07-14) | 13 | -12.1% | -19.5% to -3.9% | 0 | 0 | -0.4% | 13 |
| latest print Q2 2023 (2023-07-20 to 2023-10-13) | 13 | -27.8% | -39.0% to -19.3% | 0 | 0 | -11.4% | 13 |
| latest print Q3 2023 (2023-10-19 to 2023-12-29) | 11 | -25.7% | -30.8% to -19.4% | 0 | 0 | -22.2% | 11 |
3y (51 dates with one): 0 of 52 cleared, 0 beat SPY; range -35.5% to +2.1%
1-year total return -20.2% to 27.3%; 2-year excess over SPY -89.8 to -35.1 points.
Largest drawdown within two years -51.2% to -34.9%.

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-10-11) | 41 | -24.6% | -42.2% to -15.1% | 0 | 0 | -34.8% | 41 |
| class RICH, legacy tier BUY (2024-10-18 to 2024-11-29) | 7 | +3.9% | -0.0% to +10.6% | 0 | 0 | -11.6% | 7 |
| class CHEAP, legacy tier BUY (2024-12-06 to 2024-12-20) | 3 | +5.1% | +0.5% to +5.4% | 0 | 0 | -1.8% | 0 |
| FY23E $24.8 (2024-01-05 to 2024-01-19) | 3 | -18.3% | -21.5% to -16.4% | 0 | 0 | -23.8% | 3 |
| FY24E $25.2 (2024-01-25 to 2024-10-11) | 38 | -24.8% | -42.2% to -15.1% | 0 | 0 | -34.9% | 38 |
| FY24E $26.5 (2024-10-18 to 2024-12-20) | 10 | +4.8% | -0.0% to +10.6% | 0 | 0 | -7.6% | 7 |
| latest print Q3 2023 (2024-01-05 to 2024-01-19) | 3 | -18.3% | -21.5% to -16.4% | 0 | 0 | -23.8% | 3 |
| latest print Q4 2023 (2024-01-25 to 2024-04-12) | 12 | -33.2% | -42.2% to -20.0% | 0 | 0 | -30.2% | 12 |
| latest print Q1 2024 (2024-04-19 to 2024-07-12) | 13 | -24.6% | -36.7% to -18.6% | 0 | 0 | -37.2% | 13 |
| latest print Q2 2024 (2024-07-18 to 2024-10-11) | 13 | -23.4% | -27.2% to -15.1% | 0 | 0 | -34.9% | 13 |
| latest print Q3 2024 (2024-10-18 to 2024-12-20) | 10 | +4.8% | -0.0% to +10.6% | 0 | 0 | -7.6% | 7 |
3y: none yet
1-year total return -47.4% to -4.1%; 2-year excess over SPY -83.0 to -16.9 points.
Largest drawdown within two years -51.2% to -39.3%.

## 2025 and 2026: no 2-year horizon yet

| Group | Horizon | Dates | Median total return | Range | Cleared the pro-rata hurdle | Beat SPY |
|---|---|---|---|---|---|---|
| 2025, class CHEAP (2025-01-03 to 2025-12-26) | 6 months | 52 | -7.4% | -29.2% to +36.5% | 16 | 15 |
| 2025, class CHEAP (2025-01-03 to 2025-12-19) | 1 year | 51 | +7.4% | -32.1% to +39.3% | 22 | 23 |
| 2026, class CHEAP (2026-01-02 to 2026-04-17) | 6 months | 16 | +25.8% | +0.4% to +44.8% | 14 | 14 |
| 2026, class RICH (2026-04-23 to 2026-06-18) | 6 months | 9 | +0.9% | -7.7% to +28.0% | 4 | 6 |

## What the 2022-2026 labels suggest (hypotheses only)

- **RICH held on 149 of 152 dates,** the best result of any range: a median 2-year total return of -17.1%, none above the hurdle, 3 above SPY. In 2018-2021 it held on 50 of 172. The
  rule did not change between the two ranges; the earnings did, flat at about $25 for five years.
- **The first CHEAP dates were early.** The three of December 2024 returned +0.5% to +5.4% over two years and trailed SPY. Those from 2025-01-24 to 2025-07-11, on guides of $30.75 and then
  $28.65, had a median 1-year return of -9.1% (2 of 25 beat SPY). The 14 from 2025-07-18, after the cut to $24.10, had +32.1% (12 beat SPY). A CHEAP call on a guide that is still being
  cut was weak here. This is one episode of one company.
- **The switch to RICH in April 2026 is too young to judge:** 9 dates have six months, median +0.9%, 6 of them ahead of SPY. It rests on one quarter's revenue growth, in a year whose outlook is words.
- **The legacy tier did not order the returns:** AVOID -17.1%, WATCHLIST -23.6%, BUY +4.8% (10 dates, all from late 2024).
- **The price landed nearest BASE on 70 dates, BEAR on 46, BULL on 37 and XBULL on 2.** In 2018-2021 it landed at XBULL or BULL on 208 of 209.
- **On bounds,** the 2018-2021 hypothesis (a bound above last year's EPS as a floor for the current EPS) would have failed here: 2022, 2023 and 2024 all ended below their first bounds
  ($24.81 against $26.75, $25.22 against $29.80, $25.68 against $34.29).
- **Overlap:** weekly dates share most of their 2-year windows, so 155 scored dates hold only a few independent observations of one stock.
