# TRV 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed (retro/README.md, "TRV").
These are hypotheses for the live model, to be tested on other tickers and periods. None may feed `retro/facts/TRV.json`, `retro/build_trv.py`, the
engine or any rule of any ticker. Tables: `python3 retro/generators/trv/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`;
"call held" is `call_check_2y`: CHEAP should clear the 15%/yr hurdle or beat SPY).

## What happened

- **CHEAP worked: it held on 64 of 66 dates.** In 2008 it worked mainly against the market: 45 of 53 dates beat SPY, only 12 cleared the 15%/yr hurdle, and the median two-year return was +18.6%.
  In 2009 all 13 CHEAP dates cleared the hurdle (+33% to +79%), but only one beat SPY.
- **RICH failed when it first appeared.** All 16 RICH dates from 2009-04-03 to 2009-07-31 were wrong: the stock returned +34% to +70% over two years.
- **RICH held later.** All 18 dates from 2009-08-07 to 2009-12-11 fell short of the hurdle and of SPY (+3% to +18%).
- **The best buys were the lowest prices.** $30.50 on 2008-10-10 returned +81.6% and $34.44 on 2009-03-06 +78.6%, both CHEAP and BUY.
- The price landed in the BASE case on 58 dates, BULL on 27 and BEAR on 20.

## Observations (hypotheses)

1. **The switch to RICH in April 2009 came from the anchor, not the price.** From the Q4 2008 print the EPS fell from $6.86 to $4.82 and the worst year from flat to -29.7%. On 2009-04-03 the stock cost
   $42.61, less than on every date of the first half of 2008. A catastrophe year as anchor marks an insurer rich just as its earnings recover.
2. **The encoding of FY2004 matters most, and the reading used here did worse.** With FY2004 kept, 13 RICH dates turn CHEAP and 18 turn FAIR. That is a result known only now, so it is no
   reason to change the rule.
3. **BULL and XBULL from a two- or three-year history carried no information.** Scenarios of $150-350 made Ratio B about zero on every date of 2008. A minimum history length before the CAGR is used is
   worth testing on other late starts.
4. **The composite did not separate good dates from bad.** It was lowest (1.30) from October 2008 to January 2009, when returns were +29% to +52%, and highest (2.75) from
   October 2009, when they were +9% to +25%.
5. **Losses and value came together.** The combined ratio of 104.7% in Q3 2008 was a catastrophe quarter, not a trend, and the two years after it paid well.
6. **Few independent observations.** The 105 weeks hold about four episodes, all inside one market fall and rebound.


## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-31) | 53 | +18.6% | -1.0% to +81.6% | 12 | 45 | +11.8% | 51 |
| FY07E $5.91 (last full year, FY06) (2008-01-04 to 2008-01-25) | 4 | +10.9% | -1.0% to +12.9% | 0 | 4 | -3.6% | 4 |
| FY08E $6.86 (last full year, FY07) (2008-01-30 to 2008-12-31) | 49 | +18.7% | +2.2% to +81.6% | 12 | 41 | +12.4% | 47 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | +10.9% | -1.0% to +12.9% | 0 | 4 | -3.6% | 4 |
| latest print Q4 2007 (2008-01-30 to 2008-04-18) | 12 | +15.8% | +8.5% to +23.8% | 0 | 12 | -3.1% | 12 |
| latest print Q1 2008 (2008-04-25 to 2008-07-18) | 13 | +10.6% | +2.2% to +21.6% | 0 | 13 | +2.7% | 13 |
| latest print Q2 2008 (2008-07-24 to 2008-10-17) | 13 | +20.2% | +8.8% to +81.6% | 3 | 13 | +14.6% | 13 |
| latest print Q3 2008 (2008-10-23 to 2008-12-31) | 11 | +36.8% | +28.7% to +51.5% | 9 | 3 | +22.0% | 9 |
3y (53 dates with one): 3 of 53 cleared, 46 beat SPY; range +6.4% to +81.0%

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-04-24) | 12 | +56.7% | +33.3% to +78.6% | 12 | 1 | +37.2% | 12 |
| class CHEAP, legacy tier ACCUMULATE (2009-01-28 to 2009-01-28) | 1 | +41.7% | +41.7% to +41.7% | 1 | 0 | +27.0% | 1 |
| class RICH, legacy tier ACCUMULATE (2009-04-03 to 2009-07-31) | 12 | +46.0% | +34.5% to +61.3% | 12 | 7 | +31.2% | 0 |
| class FAIR, legacy tier ACCUMULATE (2009-04-17 to 2009-04-17) | 1 | +47.0% | +47.0% to +47.0% | 1 | 0 | +26.4% | 1 |
| class RICH, legacy tier BUY (2009-05-08 to 2009-07-10) | 4 | +63.6% | +57.6% to +70.4% | 4 | 3 | +42.8% | 0 |
| class RICH, legacy tier WATCHLIST (2009-08-07 to 2009-10-16) | 11 | +6.4% | +3.0% to +16.7% | 0 | 0 | +16.9% | 11 |
| class RICH, legacy tier AVOID (2009-10-23 to 2009-12-11) | 7 | +15.1% | +9.1% to +17.6% | 0 | 0 | +9.1% | 7 |
| class FAIR, legacy tier WATCHLIST (2009-10-30 to 2009-12-31) | 4 | +25.2% | +24.7% to +25.3% | 0 | 3 | +13.3% | 4 |
| FY08E $6.86 (last full year, FY07) (2009-01-09 to 2009-01-23) | 3 | +39.5% | +33.3% to +52.0% | 3 | 0 | +27.1% | 3 |
| FY09E $4.82 (last full year, FY08) (2009-01-28 to 2009-12-31) | 49 | +41.7% | +3.0% to +78.6% | 27 | 14 | +26.4% | 33 |
| latest print Q3 2008 (2009-01-09 to 2009-01-23) | 3 | +39.5% | +33.3% to +52.0% | 3 | 0 | +27.1% | 3 |
| latest print Q4 2008 (2009-01-28 to 2009-04-24) | 13 | +56.6% | +41.7% to +78.6% | 13 | 1 | +35.6% | 11 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +57.6% | +39.7% to +70.4% | 13 | 10 | +36.3% | 0 |
| latest print Q2 2009 (2009-07-31 to 2009-10-16) | 12 | +8.4% | +3.0% to +34.5% | 1 | 0 | +17.4% | 11 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +17.5% | +9.1% to +25.3% | 0 | 3 | +10.4% | 11 |
3y (52 dates with one): 33 of 52 cleared, 33 beat SPY; range +36.8% to +77.0%

# TRV 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "TRV 2010-2013").
These are hypotheses, never inputs. Tables: `python3 retro/generators/trv/findings_tables.py 2010,2011,2012,2013`.

## What happened

- **No date lost money over two years.** Returns run from +13.9% to +91.1%, the median +40.2%. 154 of 209 dates cleared the 15%/yr hurdle and 166 beat SPY.
- **RICH failed.** It held on 15 of 131 dates, all between 2013-04-12 and 2013-07-19. The 78 RICH dates of 2011 and 2012 were all wrong: +32% to +77%.
- **CHEAP held on 34 of 46.** The 11 misses to 2010-04-09 beat neither the hurdle nor SPY (+14% to +26%). Another came on 2010-07-09, at +29.5%.
- **The best buys were again the lowest prices.** CHEAP from 2011-08-12 to 2011-10-14 ($47-51) returned +68% to +91%, 10 of 10.
- The legacy tier ranked the wrong way: median +33.5% for BUY and +40.6% for AVOID.
- The price landed in the BASE case on 51 dates, BULL on 147, XBULL on 11 and BEAR on none.

## Observations (hypotheses)

1. **A catastrophe year as anchor marks an insurer rich, a second time.** FY11's $3.36 put the stock at 17-23x for all of 2012. EPS went back to $6.30 the next year and the price rose. The April 2009 switch had the same cause.
   A normalized catastrophe load is worth testing on other insurers.
2. **Leaving that year out would have helped only partly.** It turns 14 RICH dates FAIR, and those returned +44% to +61%. The rest of 2012 stays RICH, because the price had also left its 2005-2011 multiple range.
3. **A P/E window that starts in 2005 was anchored low.** Its median stayed at 8-9x, set in part by 2008-2010. The multiple rose to 12-14x and stayed there, and the method read that as risk.
4. **BASE got direction from the buyback, not from growth.** The share count fell 5-9% a year, while total revenue growth was mostly between -2% and +7%. The buyback is the part of the case that came true.
5. **The composite again ranked returns backwards.** It was highest (2.75) in January to April 2010, with a median of +18.9%, and lowest (1.65) from July 2011 to January 2012, with +65.0%.
   The quarter's combined ratio against the year before measured the last storm.
6. **Few independent observations.** The 209 weeks overlap in two-year windows inside one rising market: about four episodes.


## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2010-01-08 to 2010-11-05) | 4 | +28.4% | +26.0% to +33.7% | 1 | 4 | +16.5% | 4 |
| class CHEAP, legacy tier BUY (2010-01-27 to 2010-09-10) | 21 | +32.7% | +19.9% to +38.2% | 12 | 14 | +15.1% | 17 |
| class CHEAP, legacy tier ACCUMULATE (2010-02-19 to 2010-10-01) | 15 | +18.9% | +13.9% to +38.8% | 4 | 7 | +8.2% | 7 |
| class FAIR, legacy tier ACCUMULATE (2010-10-08 to 2010-12-31) | 12 | +36.4% | +27.3% to +40.6% | 10 | 12 | +15.2% | 7 |
| FY09E $4.82 (last full year, FY08) (2010-01-08 to 2010-01-22) | 3 | +28.4% | +27.8% to +33.7% | 1 | 3 | +16.5% | 3 |
| FY10E $6.33 (last full year, FY09) (2010-01-27 to 2010-12-31) | 49 | +32.7% | +13.9% to +40.6% | 26 | 34 | +13.2% | 32 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +28.4% | +27.8% to +33.7% | 1 | 3 | +16.5% | 3 |
| latest print Q4 2009 (2010-01-27 to 2010-04-16) | 12 | +17.1% | +13.9% to +25.5% | 0 | 1 | +8.2% | 1 |
| latest print Q1 2010 (2010-04-23 to 2010-07-16) | 13 | +32.5% | +23.6% to +38.2% | 7 | 11 | +13.6% | 12 |
| latest print Q2 2010 (2010-07-23 to 2010-10-15) | 13 | +36.2% | +29.5% to +38.8% | 11 | 11 | +15.2% | 13 |
| latest print Q3 2010 (2010-10-22 to 2010-12-31) | 11 | +35.6% | +26.0% to +40.6% | 8 | 11 | +15.0% | 6 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +59.6% to +85.2%

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2011-01-07 to 2011-08-05) | 5 | +44.9% | +43.3% to +65.0% | 5 | 5 | +20.9% | 0 |
| class RICH, legacy tier WATCHLIST (2011-01-26 to 2011-12-30) | 21 | +48.1% | +37.5% to +64.6% | 21 | 21 | +17.5% | 0 |
| class FAIR, legacy tier WATCHLIST (2011-04-21 to 2011-07-15) | 11 | +44.0% | +41.5% to +50.0% | 11 | 11 | +24.5% | 5 |
| class RICH, legacy tier AVOID (2011-04-29 to 2011-05-06) | 2 | +40.6% | +40.0% to +40.6% | 2 | 2 | +12.9% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2011-08-12 to 2011-10-14) | 3 | +73.3% | +68.0% to +74.3% | 3 | 3 | +55.4% | 3 |
| class CHEAP, legacy tier BUY (2011-08-19 to 2011-10-07) | 7 | +78.3% | +69.4% to +91.1% | 7 | 7 | +62.5% | 7 |
| class RICH, legacy tier ACCUMULATE (2011-10-20 to 2011-12-02) | 3 | +70.8% | +65.5% to +76.8% | 3 | 3 | +51.5% | 0 |
| FY10E $6.33 (last full year, FY09) (2011-01-07 to 2011-01-21) | 3 | +43.4% | +43.3% to +44.9% | 3 | 3 | +18.6% | 0 |
| FY11E $6.62 (last full year, FY10) (2011-01-26 to 2011-12-30) | 49 | +50.0% | +37.5% to +91.1% | 49 | 49 | +31.4% | 15 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +43.4% | +43.3% to +44.9% | 3 | 3 | +18.6% | 0 |
| latest print Q4 2010 (2011-01-26 to 2011-04-15) | 12 | +45.4% | +37.5% to +48.1% | 12 | 12 | +16.0% | 0 |
| latest print Q1 2011 (2011-04-21 to 2011-07-15) | 13 | +43.6% | +40.0% to +50.0% | 13 | 13 | +19.8% | 5 |
| latest print Q2 2011 (2011-07-22 to 2011-10-14) | 13 | +73.3% | +54.6% to +91.1% | 13 | 13 | +56.6% | 10 |
| latest print Q3 2011 (2011-10-20 to 2011-12-30) | 11 | +58.9% | +52.6% to +76.8% | 11 | 11 | +44.5% | 0 |
3y (52 dates with one): 41 of 52 cleared, 52 beat SPY; range +47.3% to +110.8%

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2012-01-06 to 2012-01-20) | 3 | +51.7% | +46.5% to +56.1% | 3 | 3 | +40.8% | 0 |
| class RICH, legacy tier AVOID (2012-01-25 to 2012-12-28) | 49 | +49.8% | +32.3% to +60.6% | 49 | 45 | +35.6% | 0 |
| FY11E $6.62 (last full year, FY10) (2012-01-06 to 2012-01-20) | 3 | +51.7% | +46.5% to +56.1% | 3 | 3 | +40.8% | 0 |
| FY12E $3.36 (last full year, FY11) (2012-01-25 to 2012-12-28) | 49 | +49.8% | +32.3% to +60.6% | 49 | 45 | +35.6% | 0 |
| latest print Q3 2011 (2012-01-06 to 2012-01-20) | 3 | +51.7% | +46.5% to +56.1% | 3 | 3 | +40.8% | 0 |
| latest print Q4 2011 (2012-01-25 to 2012-04-13) | 12 | +48.8% | +39.7% to +53.4% | 12 | 12 | +43.6% | 0 |
| latest print Q1 2012 (2012-04-20 to 2012-07-13) | 13 | +55.1% | +44.0% to +60.6% | 13 | 13 | +35.8% | 0 |
| latest print Q2 2012 (2012-07-20 to 2012-10-12) | 13 | +47.5% | +40.6% to +58.3% | 13 | 13 | +34.6% | 0 |
| latest print Q3 2012 (2012-10-19 to 2012-12-28) | 11 | +50.9% | +32.3% to +55.5% | 11 | 7 | +27.4% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +53.3% to +98.7%

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 53 | +31.3% | +20.9% to +47.9% | 23 | 29 | +19.9% | 15 |
| FY12E $3.36 (last full year, FY11) (2013-01-04 to 2013-01-18) | 3 | +46.9% | +45.0% to +47.9% | 3 | 3 | +24.1% | 0 |
| FY13E $6.3 (last full year, FY12) (2013-01-23 to 2013-12-31) | 50 | +31.2% | +20.9% to +43.1% | 20 | 26 | +19.6% | 15 |
| latest print Q3 2012 (2013-01-04 to 2013-01-18) | 3 | +46.9% | +45.0% to +47.9% | 3 | 3 | +24.1% | 0 |
| latest print Q4 2012 (2013-01-23 to 2013-04-19) | 13 | +34.8% | +29.2% to +43.1% | 11 | 2 | +17.7% | 2 |
| latest print Q1 2013 (2013-04-24 to 2013-07-19) | 13 | +26.0% | +23.5% to +31.2% | 0 | 0 | +19.9% | 13 |
| latest print Q2 2013 (2013-07-24 to 2013-10-18) | 13 | +27.4% | +20.9% to +38.1% | 4 | 13 | +23.0% | 0 |
| latest print Q3 2013 (2013-10-23 to 2013-12-31) | 11 | +32.1% | +28.6% to +35.8% | 5 | 11 | +18.1% | 0 |
3y (53 dates with one): 7 of 53 cleared, 52 beat SPY; range +31.0% to +57.3%

# TRV 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 208 models were built, validated, firewalled, committed and pushed (retro/README.md, "TRV 2014-2017").
These are hypotheses, never inputs. Tables: `python3 retro/generators/trv/findings_tables.py 2014,2015,2016,2017`.

## What happened

- **RICH held for the first time over a long stretch: on 110 of 176 dates.** It missed 18 of 19 in 2014 and 29 of 53 in 2015, then held on 45 of 52 in 2016 and 40 of 52 in 2017.
- **It held against the hurdle and the market, not against a loss.** The median two-year return of RICH was +20.9%, and only one of the 208 dates lost money (-0.2%, 2016-12-23).
- **CHEAP held on 3 of 3** (+37% to +42%). FAIR returned a median +30.3% and beat SPY on 29 of 29, but cleared the 15%/yr hurdle on only 13.
- **The market, not the stock, changed after 2015.** 79 of the 104 dates of 2014-2015 beat SPY and 12 of the 104 after that, at similar medians (+18.7% to +23.8% from 2015 on).
- The best start was 2016-01-29 at $107.04 (+44.3%), a RICH and AVOID date.
- The price landed in the BASE case on 117 dates and BULL on 91.

## Observations (hypotheses)

1. **The class ranked returns the right way here,** CHEAP over FAIR over RICH, and so did the adjusted gap (rank correlation with the two-year return +0.36). In 2010-2013 the order was reversed. The price alone
   did better (-0.65), so most of this is a lower entry price in 2014.
2. **A RICH label that never changes carries no timing.** It stood on 167 dates in a row while the stock rose from about $96 to $136 and paid dividends. Its reward was avoiding a lag to SPY, not avoiding a fall.
3. **BASE was close to the price path; its parts were not.** The case assumes 7-17% EPS growth a year and a fall to a 9x multiple. EPS stood near $10-11, and the multiple went up instead of down.
4. **BEAR stayed at a repeat of 2011** ($12-21) on every date and no date came near it. A worst year that was one catastrophe year sets the downside for a decade.
5. **Few independent observations.** The 208 weeks overlap in two-year windows: about four episodes.


## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 19 | +22.1% | +7.7% to +31.2% | 0 | 18 | +17.4% | 1 |
| class FAIR, legacy tier WATCHLIST (2014-01-22 to 2014-10-17) | 26 | +32.8% | +22.6% to +44.0% | 13 | 26 | +21.4% | 8 |
| class CHEAP, legacy tier ACCUMULATE (2014-01-31 to 2014-03-14) | 3 | +37.3% | +37.0% to +42.1% | 3 | 3 | +30.0% | 3 |
| class FAIR, legacy tier AVOID (2014-06-13 to 2014-07-18) | 3 | +28.1% | +23.4% to +29.8% | 0 | 3 | +15.1% | 2 |
| FY13E $6.3 (last full year, FY12) (2014-01-10 to 2014-01-17) | 2 | +26.8% | +26.3% to +26.8% | 0 | 2 | +22.3% | 0 |
| FY14E $9.74 (last full year, FY13) (2014-01-22 to 2014-12-26) | 49 | +28.1% | +7.7% to +44.0% | 16 | 48 | +18.5% | 14 |
| latest print Q3 2013 (2014-01-10 to 2014-01-17) | 2 | +26.8% | +26.3% to +26.8% | 0 | 2 | +22.3% | 0 |
| latest print Q4 2013 (2014-01-22 to 2014-04-17) | 13 | +37.3% | +27.3% to +44.0% | 12 | 13 | +26.1% | 3 |
| latest print Q1 2014 (2014-04-23 to 2014-07-18) | 13 | +26.5% | +22.6% to +31.0% | 0 | 13 | +15.5% | 9 |
| latest print Q2 2014 (2014-07-23 to 2014-10-17) | 13 | +30.1% | +24.8% to +35.8% | 4 | 13 | +19.7% | 1 |
| latest print Q3 2014 (2014-10-22 to 2014-12-26) | 10 | +14.8% | +7.7% to +22.1% | 0 | 9 | +9.5% | 1 |
3y (51 dates with one): 9 of 51 cleared, 48 beat SPY; range +30.5% to +57.2%

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 52 | +23.8% | +14.4% to +34.2% | 2 | 28 | +12.4% | 24 |
| class RICH, legacy tier WATCHLIST (2015-06-26 to 2015-06-26) | 1 | +36.0% | +36.0% to +36.0% | 1 | 1 | +20.9% | 0 |
| FY14E $9.74 (last full year, FY13) (2015-01-02 to 2015-01-16) | 3 | +15.6% | +14.6% to +20.8% | 0 | 2 | +7.4% | 1 |
| FY15E $10.7 (last full year, FY14) (2015-01-23 to 2015-12-31) | 50 | +24.2% | +14.4% to +36.0% | 3 | 27 | +13.1% | 23 |
| latest print Q3 2014 (2015-01-02 to 2015-01-16) | 3 | +15.6% | +14.6% to +20.8% | 0 | 2 | +7.4% | 1 |
| latest print Q4 2014 (2015-01-23 to 2015-04-17) | 13 | +17.7% | +14.4% to +20.5% | 0 | 8 | +7.8% | 5 |
| latest print Q1 2015 (2015-04-22 to 2015-07-17) | 13 | +27.7% | +21.6% to +36.0% | 3 | 13 | +16.1% | 0 |
| latest print Q2 2015 (2015-07-22 to 2015-10-16) | 13 | +27.1% | +23.8% to +28.9% | 0 | 6 | +17.4% | 7 |
| latest print Q3 2015 (2015-10-21 to 2015-12-31) | 11 | +23.8% | +16.6% to +27.7% | 0 | 0 | +9.6% | 11 |
3y (53 dates with one): 1 of 53 cleared, 17 beat SPY; range +6.9% to +52.3%

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +20.4% | -0.2% to +44.3% | 7 | 0 | +15.6% | 45 |
| FY15E $10.7 (last full year, FY14) (2016-01-08 to 2016-01-15) | 2 | +33.4% | +29.2% to +33.4% | 1 | 0 | +19.5% | 1 |
| FY16E $10.88 (last full year, FY15) (2016-01-22 to 2016-12-30) | 50 | +20.3% | -0.2% to +44.3% | 6 | 0 | +15.6% | 44 |
| latest print Q3 2015 (2016-01-08 to 2016-01-15) | 2 | +33.4% | +29.2% to +33.4% | 1 | 0 | +19.5% | 1 |
| latest print Q4 2015 (2016-01-22 to 2016-04-15) | 13 | +30.1% | +21.7% to +44.3% | 6 | 0 | +16.3% | 7 |
| latest print Q1 2016 (2016-04-22 to 2016-07-15) | 13 | +20.4% | +7.7% to +28.5% | 0 | 0 | +16.6% | 13 |
| latest print Q2 2016 (2016-07-22 to 2016-10-14) | 13 | +16.2% | +11.7% to +21.6% | 0 | 0 | +13.4% | 13 |
| latest print Q3 2016 (2016-10-21 to 2016-12-30) | 11 | +17.2% | -0.2% to +24.8% | 0 | 0 | +16.6% | 11 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +18.9% to +44.8%

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +18.7% | +2.7% to +32.1% | 0 | 12 | +5.8% | 40 |
| FY16E $10.88 (last full year, FY15) (2017-01-06 to 2017-01-20) | 3 | +7.9% | +5.3% to +10.0% | 0 | 0 | +10.7% | 3 |
| FY17E $10.28 (last full year, FY16) (2017-01-25 to 2017-12-29) | 49 | +19.2% | +2.7% to +32.1% | 0 | 12 | +5.5% | 37 |
| latest print Q3 2016 (2017-01-06 to 2017-01-20) | 3 | +7.9% | +5.3% to +10.0% | 0 | 0 | +10.7% | 3 |
| latest print Q4 2016 (2017-01-25 to 2017-04-13) | 12 | +12.4% | +10.0% to +19.2% | 0 | 0 | +6.4% | 12 |
| latest print Q1 2017 (2017-04-21 to 2017-07-14) | 13 | +23.4% | +20.2% to +27.0% | 0 | 5 | +4.7% | 8 |
| latest print Q2 2017 (2017-07-21 to 2017-10-13) | 13 | +22.6% | +17.4% to +32.1% | 0 | 7 | +8.3% | 6 |
| latest print Q3 2017 (2017-10-20 to 2017-12-29) | 11 | +5.5% | +2.7% to +10.7% | 0 | 0 | +3.4% | 11 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -15.1% to +26.9%

# TRV 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "TRV 2018-2021").
These are hypotheses, never inputs. Tables: `python3 retro/generators/trv/findings_tables.py 2018,2019,2020,2021`.

## What happened

- **RICH held on 112 of 175 dates: every one to 2020-02-21, and none after.** The 104 dates of 2018 and 2019 and the eight before the crash neither cleared the 15%/yr hurdle nor beat SPY. The 63 RICH dates from
  2020-06-05 on all missed.
- **In 2018 RICH also avoided losses:** the median two-year return was -4.7%, and the worst start (2018-03-16, $141.32) lost 35.3% to the low of March 2020.
- **CHEAP held on 6 of 6** (+68% to +109% in two years). FAIR returned a median +44.4% and beat SPY on 26 of 28.
- **The FAIR stretch of 2021 was no better than RICH.** Its 13 dates returned a median +10.3%, against +19.4% on the year's 39 RICH dates. It came from one quarter's growth against the pandemic quarter.
- The best start was 2020-03-20 at $89.51 (+109.2%), 0% above the model's EPP floor of $89.28.
- The price landed in the BULL case on 165 dates and BASE on 44.

## Observations (hypotheses)

1. **The multiple did the ranking.** Its place in its own ten-year range had a rank correlation of -0.94 with the two-year return, and the distance to the EPP floor -0.92. The adjusted gap, which adds the signals and the
   growth read, had +0.61, and only +0.20 within 2020-2021. The added parts cost more than they gave.
2. **The latest quarter's growth is a weak guide when the year-ago quarter is a shock.** Revenue growth of +17.4% lifted BASE to +23% a year in July 2021 and moved 13 dates from RICH to FAIR, at worse returns than the RICH dates around them.
3. **RICH after a crash is a different call from RICH at a peak.** From June 2020 the label rested on an anchor of $9.92 that the next two years left behind, as in 2009.
4. **The floor held as a level once.** The stock closed below $89.28 on four days, 2020-03-16 to 2020-03-23, at $81.69 at the lowest.
5. **Few independent observations.** The 209 weeks overlap in two-year windows, and one crash and recovery decides most of the ranking.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | -4.7% | -35.3% to +24.7% | 0 | 0 | -0.2% | 52 |
| FY17E $10.28 (last full year, FY16) (2018-01-05 to 2018-01-19) | 3 | +6.6% | +5.2% to +8.4% | 0 | 0 | +3.9% | 3 |
| FY18E $7.33 (last full year, FY17) (2018-01-24 to 2018-12-28) | 49 | -6.0% | -35.3% to +24.7% | 0 | 0 | -0.8% | 49 |
| latest print Q3 2017 (2018-01-05 to 2018-01-19) | 3 | +6.6% | +5.2% to +8.4% | 0 | 0 | +3.9% | 3 |
| latest print Q4 2017 (2018-01-24 to 2018-04-20) | 13 | -13.9% | -35.3% to +3.8% | 0 | 0 | -0.1% | 13 |
| latest print Q1 2018 (2018-04-25 to 2018-07-13) | 12 | -6.2% | -22.4% to +1.7% | 0 | 0 | +2.5% | 12 |
| latest print Q2 2018 (2018-07-20 to 2018-10-12) | 13 | -6.8% | -13.7% to +0.0% | 0 | 0 | -5.2% | 13 |
| latest print Q3 2018 (2018-10-19 to 2018-12-28) | 11 | +10.9% | -6.1% to +24.7% | 0 | 0 | -5.4% | 11 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +1.0% to +42.7%

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +15.1% | +2.5% to +28.0% | 0 | 0 | -6.2% | 52 |
| FY18E $7.33 (last full year, FY17) (2019-01-04 to 2019-01-18) | 3 | +19.9% | +19.6% to +20.8% | 0 | 0 | -1.9% | 3 |
| FY19E $9.28 (last full year, FY18) (2019-01-23 to 2019-12-27) | 49 | +14.5% | +2.5% to +28.0% | 0 | 0 | -6.3% | 49 |
| latest print Q3 2018 (2019-01-04 to 2019-01-18) | 3 | +19.9% | +19.6% to +20.8% | 0 | 0 | -1.9% | 3 |
| latest print Q4 2018 (2019-01-23 to 2019-04-12) | 12 | +18.0% | +14.4% to +23.9% | 0 | 0 | -8.9% | 12 |
| latest print Q1 2019 (2019-04-18 to 2019-07-19) | 14 | +11.8% | +2.5% to +17.1% | 0 | 0 | -10.4% | 14 |
| latest print Q2 2019 (2019-07-24 to 2019-10-18) | 13 | +10.2% | +3.9% to +15.1% | 0 | 0 | -2.2% | 13 |
| latest print Q3 2019 (2019-10-23 to 2019-12-27) | 10 | +21.1% | +16.4% to +28.0% | 0 | 0 | +12.3% | 10 |
3y (52 dates with one): 0 of 52 cleared, 10 beat SPY; range +9.2% to +47.8%

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 30 | +42.4% | +18.7% to +60.6% | 22 | 22 | +26.1% | 8 |
| class FAIR, legacy tier WATCHLIST (2020-02-28 to 2020-10-30) | 10 | +56.5% | +36.9% to +74.8% | 10 | 9 | +44.4% | 3 |
| class FAIR, legacy tier AVOID (2020-03-06 to 2020-03-06) | 1 | +44.4% | +44.4% to +44.4% | 1 | 0 | +26.1% | 1 |
| class CHEAP, legacy tier WATCHLIST (2020-03-13 to 2020-04-17) | 2 | +81.9% | +68.1% to +81.9% | 2 | 2 | +52.8% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2020-03-20 to 2020-05-15) | 4 | +104.7% | +94.8% to +109.2% | 4 | 4 | +76.7% | 4 |
| class FAIR, legacy tier ACCUMULATE (2020-04-22 to 2020-05-22) | 4 | +83.4% | +75.0% to +85.3% | 4 | 4 | +66.1% | 0 |
| class RICH, legacy tier WATCHLIST (2020-09-25 to 2020-10-02) | 2 | +50.4% | +47.6% to +50.4% | 2 | 2 | +53.5% | 0 |
| FY19E $9.28 (last full year, FY18) (2020-01-03 to 2020-01-17) | 3 | +20.8% | +18.7% to +26.1% | 0 | 0 | +11.9% | 3 |
| FY20E $9.92 (last full year, FY19) (2020-01-24 to 2020-12-31) | 50 | +49.7% | +28.9% to +109.2% | 45 | 43 | +42.9% | 15 |
| latest print Q3 2019 (2020-01-03 to 2020-01-17) | 3 | +20.8% | +18.7% to +26.1% | 0 | 0 | +11.9% | 3 |
| latest print Q4 2019 (2020-01-24 to 2020-04-17) | 13 | +49.1% | +28.9% to +109.2% | 8 | 6 | +31.1% | 13 |
| latest print Q1 2020 (2020-04-22 to 2020-07-17) | 13 | +58.4% | +36.9% to +99.0% | 13 | 13 | +47.5% | 2 |
| latest print Q2 2020 (2020-07-24 to 2020-10-16) | 13 | +50.0% | +38.2% to +60.6% | 13 | 13 | +44.1% | 0 |
| latest print Q3 2020 (2020-10-21 to 2020-12-31) | 11 | +42.9% | +36.8% to +56.6% | 11 | 11 | +25.0% | 0 |
3y (53 dates with one): 27 of 53 cleared, 53 beat SPY; range +35.1% to +114.2%

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 39 | +19.4% | +4.5% to +44.0% | 6 | 39 | +13.7% | 0 |
| class FAIR, legacy tier WATCHLIST (2021-07-21 to 2021-10-15) | 12 | +11.5% | +5.6% to +21.3% | 0 | 12 | +12.7% | 12 |
| class FAIR, legacy tier AVOID (2021-08-27 to 2021-08-27) | 1 | +4.3% | +4.3% to +4.3% | 0 | 1 | +8.5% | 1 |
| FY20E $9.92 (last full year, FY19) (2021-01-08 to 2021-01-15) | 2 | +44.0% | +40.4% to +44.0% | 2 | 2 | +23.4% | 0 |
| FY21E $10.52 (last full year, FY20) (2021-01-22 to 2021-12-31) | 50 | +17.9% | +4.3% to +43.7% | 4 | 50 | +13.0% | 13 |
| latest print Q3 2020 (2021-01-08 to 2021-01-15) | 2 | +44.0% | +40.4% to +44.0% | 2 | 2 | +23.4% | 0 |
| latest print Q4 2020 (2021-01-22 to 2021-04-16) | 13 | +25.2% | +12.0% to +43.7% | 4 | 13 | +17.3% | 0 |
| latest print Q1 2021 (2021-04-21 to 2021-07-16) | 13 | +18.4% | +10.8% to +27.2% | 0 | 13 | +12.1% | 0 |
| latest print Q2 2021 (2021-07-21 to 2021-10-15) | 13 | +10.3% | +4.3% to +21.3% | 0 | 13 | +12.5% | 13 |
| latest print Q3 2021 (2021-10-20 to 2021-12-31) | 11 | +20.4% | +4.5% to +27.0% | 0 | 11 | +11.6% | 0 |
3y (52 dates with one): 28 of 52 cleared, 52 beat SPY; range +38.0% to +82.5%

# TRV 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 259 models were built, validated, firewalled, committed and pushed (retro/README.md, "TRV 2022-2026").
These are hypotheses, never inputs. Tables: `python3 retro/generators/trv/findings_tables.py 2022,2023,2024,2025,2026`. Two-year results exist to 2024-12-20 (155 dates), one-year results to 2025-12-19 (52 more). The 52 dates from
2025-12-26 have neither.

## What happened

- **RICH failed: it held on 8 of 120 dates.** The other 112 cleared the 15%/yr hurdle or beat SPY. The median two-year return was +31.5% on 2022's RICH dates, +57.7% on 2023's and +53.3% on 2024's.
- **The label cost most in 2023 and 2024.** 98 of the 103 scored dates were RICH and four of them held. EPS went from $11.77 to $21.47 and $27.43 while the anchor still said $11.77 or $12.79.
- **FAIR held on 27 of 35 dates.** The five of October and November 2023 returned a median +70.5%.
- **No CHEAP date has a two-year result yet.** Over one year, the 13 of 2025 returned +10.6% to +46.7%. Twelve cleared 15% and nine beat SPY. The 20 CHEAP dates of 2026 have no result.
- **No start lost money over two years.** The worst was +20.7% (2022-01-07, $166.24) and the best +85.7% (2024-07-19, $203.48), both RICH.
- The price landed in the XBULL case on 94 dates, BULL on 34 and BASE on 27.

## Observations (hypotheses)

1. **An anchor at a cyclical low makes an insurer look rich before its best years.** It happened in 2009, 2012 and 2020, and again in 2023-2024. High catastrophe losses and weak car and home results held FY2022 and FY2023 down,
   while premiums were already growing 9-14% a year on higher prices.
2. **Premium growth and the anchor pointed in opposite directions,** and the anchor decided. The growth factor is capped and the combined ratio signal compares one quarter with the year before, so neither could say that margins were about to widen.
3. **Within a year, cheaper was still better.** The multiple's place in its range had a rank correlation of -0.43 with the two-year return in 2022, -0.66 in 2023 and -0.02 in 2024. Across the three years it was +0.19, because the later,
   dearer dates did better.
4. **CHEAP in January 2025 and January 2026 is the same fault with the sign turned.** Each came on the day a much higher EPS entered. The 2026 dates value the stock on $27.43, a year with an 89.9% combined ratio. If that is the high of the
   cycle, they are the case to watch.
5. **Few independent observations.** The 155 weeks overlap in two-year windows, and one rise in earnings decides all of them.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 19 | +31.6% | +20.7% to +46.6% | 9 | 8 | +15.7% | 2 |
| class FAIR, legacy tier ACCUMULATE (2022-01-21 to 2022-09-30) | 4 | +41.7% | +31.3% to +58.0% | 3 | 2 | +23.8% | 2 |
| class FAIR, legacy tier WATCHLIST (2022-02-04 to 2022-10-20) | 26 | +31.9% | +23.2% to +60.0% | 12 | 13 | +13.9% | 21 |
| class RICH, legacy tier WATCHLIST (2022-08-12 to 2022-08-26) | 3 | +31.4% | +26.8% to +38.2% | 1 | 0 | +14.6% | 2 |
| FY21E $10.52 (last full year, FY20) (2022-01-07 to 2022-01-14) | 2 | +24.5% | +20.7% to +24.5% | 0 | 2 | +7.0% | 0 |
| FY22E $14.49 (last full year, FY21) (2022-01-21 to 2022-12-30) | 50 | +32.2% | +23.2% to +60.0% | 25 | 21 | +14.8% | 27 |
| latest print Q3 2021 (2022-01-07 to 2022-01-14) | 2 | +24.5% | +20.7% to +24.5% | 0 | 2 | +7.0% | 0 |
| latest print Q4 2021 (2022-01-21 to 2022-04-14) | 13 | +29.4% | +24.2% to +34.8% | 1 | 13 | +2.4% | 5 |
| latest print Q1 2022 (2022-04-20 to 2022-07-15) | 13 | +29.8% | +23.2% to +41.7% | 3 | 3 | +11.8% | 9 |
| latest print Q2 2022 (2022-07-22 to 2022-10-14) | 13 | +45.0% | +26.8% to +59.1% | 11 | 5 | +23.2% | 11 |
| latest print Q3 2022 (2022-10-20 to 2022-12-30) | 11 | +42.5% | +31.6% to +60.0% | 10 | 0 | +18.2% | 2 |
3y (52 dates with one): 43 of 52 cleared, 34 beat SPY; range +34.4% to +90.3%

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 39 | +55.7% | +24.5% to +69.5% | 36 | 30 | +38.0% | 3 |
| class RICH, legacy tier WATCHLIST (2023-08-18 to 2023-10-13) | 8 | +73.6% | +68.2% to +78.7% | 8 | 8 | +57.6% | 0 |
| class FAIR, legacy tier WATCHLIST (2023-10-19 to 2023-11-17) | 5 | +70.5% | +63.9% to +73.5% | 5 | 5 | +54.5% | 4 |
| FY22E $14.49 (last full year, FY21) (2023-01-06 to 2023-01-20) | 3 | +28.9% | +24.5% to +33.6% | 1 | 0 | +16.8% | 2 |
| FY23E $11.77 (last full year, FY22) (2023-01-25 to 2023-12-29) | 49 | +58.9% | +31.0% to +78.7% | 48 | 43 | +42.4% | 5 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | +28.9% | +24.5% to +33.6% | 1 | 0 | +16.8% | 2 |
| latest print Q4 2022 (2023-01-25 to 2023-04-14) | 12 | +46.5% | +31.0% to +65.6% | 11 | 6 | +31.6% | 1 |
| latest print Q1 2023 (2023-04-20 to 2023-07-14) | 13 | +55.7% | +47.3% to +62.5% | 13 | 13 | +37.8% | 0 |
| latest print Q2 2023 (2023-07-21 to 2023-10-13) | 13 | +69.8% | +51.9% to +78.7% | 13 | 13 | +55.4% | 0 |
| latest print Q3 2023 (2023-10-19 to 2023-12-29) | 11 | +64.2% | +57.7% to +73.5% | 11 | 11 | +47.5% | 4 |
3y (51 dates with one): 50 of 51 cleared, 37 beat SPY; range +46.3% to +155.2%

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 51 | +53.3% | +27.7% to +85.7% | 48 | 42 | +30.7% | 1 |
| FY23E $11.77 (last full year, FY22) (2024-01-05 to 2024-01-12) | 2 | +53.4% | +47.8% to +53.4% | 2 | 1 | +37.8% | 0 |
| FY24E $12.79 (last full year, FY23) (2024-01-19 to 2024-12-20) | 49 | +53.3% | +27.7% to +85.7% | 46 | 41 | +30.0% | 1 |
| latest print Q3 2023 (2024-01-05 to 2024-01-12) | 2 | +53.4% | +47.8% to +53.4% | 2 | 1 | +37.8% | 0 |
| latest print Q4 2023 (2024-01-19 to 2024-04-12) | 13 | +38.3% | +27.7% to +44.9% | 10 | 8 | +24.7% | 1 |
| latest print Q1 2024 (2024-04-18 to 2024-07-12) | 13 | +47.0% | +39.3% to +73.9% | 13 | 10 | +32.5% | 0 |
| latest print Q2 2024 (2024-07-19 to 2024-10-11) | 13 | +66.0% | +56.4% to +85.7% | 13 | 13 | +32.9% | 0 |
| latest print Q3 2024 (2024-10-18 to 2024-12-20) | 10 | +58.1% | +50.1% to +65.0% | 10 | 10 | +27.1% | 0 |
3y: none yet

## 1-year returns where no 2-year horizon has elapsed (52 dates, 2024-12-27 to 2025-12-19)

| Group | Dates | Median 1-yr total return | Range | Cleared 15% hurdle | Beat SPY |
|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-12-27 to 2025-12-19) | 14 | +31.5% | +7.5% to +46.8% | 10 | 10 |
| class CHEAP, legacy tier ACCUMULATE (2025-01-23 to 2025-04-11) | 10 | +23.1% | +16.8% to +28.9% | 10 | 8 |
| class CHEAP, legacy tier WATCHLIST (2025-03-14 to 2025-08-01) | 3 | +17.6% | +10.6% to +46.7% | 2 | 1 |
| class FAIR, legacy tier WATCHLIST (2025-04-17 to 2025-10-31) | 24 | +35.9% | +12.1% to +50.5% | 22 | 17 |
| class FAIR, legacy tier AVOID (2025-10-03 to 2025-10-03) | 1 | +28.3% | +28.3% to +28.3% | 1 | 1 |
| FY24E $12.79 (last full year, FY23) (2024-12-27 to 2025-01-17) | 4 | +22.8% | +14.3% to +23.2% | 3 | 3 |
| FY25E $21.47 (last full year, FY24) (2025-01-23 to 2025-12-19) | 48 | +31.3% | +7.5% to +50.5% | 42 | 34 |
| latest print Q3 2024 (2024-12-27 to 2025-01-17) | 4 | +22.8% | +14.3% to +23.2% | 3 | 3 |
| latest print Q4 2024 (2025-01-23 to 2025-04-11) | 12 | +21.1% | +10.6% to +28.9% | 11 | 8 |
| latest print Q1 2025 (2025-04-17 to 2025-07-11) | 13 | +17.3% | +7.5% to +35.0% | 8 | 3 |
| latest print Q2 2025 (2025-07-18 to 2025-10-10) | 13 | +37.9% | +28.3% to +50.1% | 13 | 13 |
| latest print Q3 2025 (2025-10-17 to 2025-12-19) | 10 | +42.9% | +31.5% to +50.5% | 10 | 10 |

# Across 2008-2026 (HINDSIGHT)

**Everything below is hindsight:** hypotheses, never inputs. 990 weekly dates, 886 with a two-year result (2008-01-04 to 2024-12-20). Numbers: `python3 retro/tools/all_years_summary.py TRV`; its `--check` proves the three tables.

## The tables

"The same call on every date" is how often that label would have been right had it been given on all 886 dates. The second table is by year, the third by tier, floor and anchor.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 121 | 107 (88%) | 68% | +31.6% | +11.7 | 71% |
| FAIR | 129 | 75 (58%) | 56% | +35.6% | +13.0 | 85% |
| RICH | 636 | 263 (41%) | 32% | +27.0% | +0.3 | 51% |
| All | 886 | 445 (50%) |  | +29.4% | +3.7 | 59% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 30.50-52.06 | 53/0/0 | +18.6% | +25.6 | 12 | 51 of 53 |
| 2009 | 34.44-53.28 | 13/5/34 | +40.7% | -4.7 | 30 | 36 of 52 |
| 2010 | 48.31-57.44 | 36/16/0 | +32.6% | +4.0 | 27 | 35 of 52 |
| 2011 | 47.12-63.43 | 10/16/26 | +49.0% | +20.7 | 52 | 15 of 52 |
| 2012 | 57.61-73.51 | 0/0/52 | +50.1% | +5.0 | 52 | 0 of 52 |
| 2013 | 74.06-90.74 | 0/0/53 | +31.3% | +1.9 | 23 | 15 of 53 |
| 2014 | 80.88-106.70 | 3/29/19 | +27.6% | +16.2 | 16 | 14 of 51 |
| 2015 | 97.76-115.83 | 0/0/53 | +23.8% | +0.4 | 3 | 24 of 53 |
| 2016 | 103.14-122.42 | 0/0/52 | +20.4% | -14.1 | 7 | 45 of 52 |
| 2017 | 117.05-136.21 | 0/0/52 | +18.6% | -6.7 | 0 | 40 of 52 |
| 2018 | 116.06-147.95 | 0/0/52 | -5.3% | -26.6 | 0 | 52 of 52 |
| 2019 | 118.68-154.09 | 0/0/52 | +15.1% | -32.5 | 0 | 52 of 52 |
| 2020 | 89.51-140.73 | 6/15/32 | +47.6% | +25.7 | 45 | 18 of 53 |
| 2021 | 136.30-162.09 | 0/13/39 | +17.9% | +14.8 | 6 | 13 of 52 |
| 2022 | 153.20-189.54 | 0/30/22 | +31.9% | -3.2 | 25 | 27 of 52 |
| 2023 | 159.89-193.92 | 0/5/47 | +58.8% | +13.8 | 49 | 7 of 52 |
| 2024 | 193.07-266.04 | 0/0/51 | +53.3% | +16.0 | 48 | 1 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 97 | +30.5% | +14.9 | 72% |
| tier ACCUMULATE | 67 | +41.7% | +9.3 | 75% |
| tier WATCHLIST | 149 | +37.5% | +12.6 | 81% |
| tier AVOID | 573 | +25.8% | -1.1 | 49% |
| price below the EPP floor | 42 | +21.4% | +27.7 | 76% |
| price above the EPP floor | 844 | +29.8% | +3.4 | 58% |
| CHEAP on the highest EPS of the history | 59 | +18.9% | +25.6 | 81% |
| CHEAP on a lower EPS | 62 | +37.0% | +2.1 | 61% |
| label holds in every robustness variant | 414 | +21.6% | -5.2 | 42% |
| label changes in some variant | 472 | +33.5% | +9.0 | 74% |

## How the calls held

- **CHEAP worked: right on 107 of 121 dates (88%),** against 68% for the same call on every date. 112 of the 121 are from 2008 to 2011, so most of it is one crisis and its aftermath.
- **RICH was right on 41%,** and beat the 32% of a blind call. It covers 72% of the scored dates. Its good years are 2016 to 2019 (189 of 208); in 2012, 2021 and 2024 it was right once in 142 dates.
- **FAIR says nothing:** 58% against 56%. Its dates beat SPY more often than CHEAP's (85% against 71%).

## What ranked the two-year return

Rank correlation within each year, by sign. A low price, multiple, floor gap or Ratio B should go with a high return.

| Signal | Years with the right sign | Years with the wrong sign |
|---|---|---|
| P/E percentile in its own ten years | 17 | 0 |
| entry price | 16 | 1 (2024) |
| gap to the EPP floor | 16 | 1 (2024) |
| Ratio B | 13 | 4 (2010, 2013, 2021, 2024) |
| adjusted gap | 8 | 9 |
| proxy composite | 4 | 13 |

## Hypotheses for the live model

1. **Within a year the multiple's own percentile ranked best:** right in all 17 years. The price did almost as well, so much of it is simply buying the dip in a stock that rose. Across all years its correlation is only -0.21.
2. **The scored signals did not help.** The composite of premiums, combined ratio, investment income, book value and margin had the wrong sign in 13 of 17 years. For an insurer good quarters come before dearer entries, and bad ones before cheaper ones.
3. **The anchor is the weak point of the method here.** A bad catastrophe or claims year made the stock RICH in 2009, 2012 and 2023-2024, just before earnings recovered. RICH on a lower EPS than the history's best was right on 184 of 488 dates (38%); on the best EPS,
   on 79 of 148 (53%).
4. **CHEAP on record earnings beat the market but did not earn much.** The 59 such dates returned a median +18.9% over two years, 25.6 points better than SPY; 57 of them held. Nearly all are from 2008. The CHEAP dates of 2025 and 2026 are of this kind and not yet scored.
5. **A steady label was a poorer sign than a changing one.** Dates whose label holds in every robustness variant beat SPY 42% of the time, the others 74%. Most steady labels are RICH.
6. **Below the floor the stock beat the market:** on 32 of 42 dates. 40 of the 42 are from 2008, so this is one episode.

**Limits.** Weekly starts share almost all of their two-year window with their neighbours, so 886 dates are about eight independent ones. The stock rose from $30 to $408 in the period, which flatters every CHEAP and hurts every RICH.
One company, one method, no costs.

**Where it stands:** on 2026-12-18 the model says RICH, tier AVOID, at $380.27: 13.9x FY2025's $27.43, 26% above the floor of $301.73. By hypothesis 3 that label is the least reliable when the anchor is low; here the anchor is the highest in the history.
