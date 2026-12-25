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
landing {'BASE': 44, 'BULL': 165}
drift {'null'}
2018-01-05 132.16 FY17E $10.28 (last full year, FY16) Q3 2017 8.4 -13.4 32.2 9.1 5.6 -24.9 True BASE
2018-01-12 134.73 FY17E $10.28 (last full year, FY16) Q3 2017 5.2 -15.8 32.2 11.4 3.9 -24.9 True BASE
2018-01-19 137.85 FY17E $10.28 (last full year, FY16) Q3 2017 6.6 -15.6 32.2 11.1 1.7 -24.9 True BASE
2018-01-24 147.62 FY18E $7.33 (last full year, FY17) Q4 2017 -4.5 -24.3 32.2 5.3 -4.9 -24.9 True BULL
2018-02-02 147.95 FY18E $7.33 (last full year, FY17) Q4 2017 -6.8 -27.5 32.2 1.0 -4.9 -23.9 True BULL
2018-02-09 137.08 FY18E $7.33 (last full year, FY17) Q4 2017 3.8 -27.3 32.2 14.4 2.7 -21.0 True BULL
2018-02-16 141.16 FY18E $7.33 (last full year, FY17) Q4 2017 2.0 -25.5 32.2 11.3 -0.1 -21.0 True BULL
2018-02-23 139.74 FY18E $7.33 (last full year, FY17) Q4 2017 1.2 -24.1 32.2 13.8 1.0 -21.0 True BULL
2018-03-02 137.88 FY18E $7.33 (last full year, FY17) Q4 2017 -2.9 -21.7 32.2 15.1 2.2 -22.6 True BULL
2018-03-09 142.3 FY18E $7.33 (last full year, FY17) Q4 2017 -13.9 -16.1 32.2 15.0 -1.1 -24.9 True BULL
2018-03-16 141.32 FY18E $7.33 (last full year, FY17) Q4 2017 -35.3 -26.3 32.2 17.6 -0.8 -45.0 True BASE
2018-03-23 134.9 FY18E $7.33 (last full year, FY17) Q4 2017 -29.8 -20.5 32.2 16.2 3.3 -47.2 True BASE
2018-03-29 138.86 FY18E $7.33 (last full year, FY17) Q4 2017 -23.4 -23.9 32.2 17.8 -0.1 -47.2 True BULL
2018-04-06 137.25 FY18E $7.33 (last full year, FY17) Q4 2017 -23.2 -29.5 32.2 17.7 0.4 -47.2 True BULL
2018-04-13 136.29 FY18E $7.33 (last full year, FY17) Q4 2017 -17.2 -25.4 32.2 18.8 0.7 -47.2 True BULL
2018-04-20 136.84 FY18E $7.33 (last full year, FY17) Q4 2017 -21.0 -30.7 32.2 20.9 -0.2 -47.2 True BULL
2018-04-25 132.22 FY18E $7.33 (last full year, FY17) Q1 2018 -18.9 -30.5 32.2 26.8 2.9 -47.2 True BULL
2018-05-04 129.71 FY18E $7.33 (last full year, FY17) Q1 2018 -20.4 -31.1 32.2 29.7 4.1 -47.2 True BASE
2018-05-11 131.25 FY18E $7.33 (last full year, FY17) Q1 2018 -22.4 -33.6 32.2 26.8 2.2 -47.2 True BASE
2018-05-18 129.85 FY18E $7.33 (last full year, FY17) Q1 2018 -21.7 -34.5 32.2 28.6 2.5 -47.2 True BASE
2018-05-25 131.03 FY18E $7.33 (last full year, FY17) Q1 2018 -18.8 -31.4 32.2 26.9 0.9 -47.2 True BASE
2018-06-01 129.29 FY18E $7.33 (last full year, FY17) Q1 2018 -10.7 -26.4 32.2 32.0 1.7 -47.2 True BULL
2018-06-08 131.32 FY18E $7.33 (last full year, FY17) Q1 2018 1.7 -18.4 32.2 26.8 -0.3 -47.2 True BULL
2018-06-15 129.37 FY18E $7.33 (last full year, FY17) Q1 2018 -6.2 -20.6 32.2 27.1 0.7 -47.2 True BULL
2018-06-22 124.41 FY18E $7.33 (last full year, FY17) Q1 2018 -1.4 -18.5 32.2 27.1 4.1 -47.2 True BULL
2018-06-29 122.34 FY18E $7.33 (last full year, FY17) Q1 2018 -2.5 -18.8 32.2 30.3 5.3 -47.2 True BULL
2018-07-06 123.18 FY18E $7.33 (last full year, FY17) Q1 2018 -1.8 -20.9 32.2 30.5 4.1 -47.2 True BULL
2018-07-13 126.63 FY18E $7.33 (last full year, FY17) Q1 2018 -4.7 -21.3 32.2 28.6 0.6 -47.2 True BULL
2018-07-20 125.2 FY18E $7.33 (last full year, FY17) Q2 2018 0.0 -19.9 32.2 28.6 1.2 -47.2 True BULL
2018-07-27 130.73 FY18E $7.33 (last full year, FY17) Q2 2018 -5.9 -24.7 32.2 21.8 -3.5 -47.2 True BULL
2018-08-03 129.7 FY18E $7.33 (last full year, FY17) Q2 2018 -6.8 -26.7 32.2 23.6 -3.2 -47.2 True BULL
2018-08-10 128.87 FY18E $7.33 (last full year, FY17) Q2 2018 -2.6 -25.0 32.2 27.3 -3.1 -47.2 True BULL
2018-08-17 130.42 FY18E $7.33 (last full year, FY17) Q2 2018 -6.2 -28.6 32.2 29.4 -4.7 -47.2 True BULL
2018-08-24 130.51 FY18E $7.33 (last full year, FY17) Q2 2018 -7.0 -30.2 32.2 30.6 -5.2 -47.2 True BASE
2018-08-31 131.6 FY18E $7.33 (last full year, FY17) Q2 2018 -7.0 -31.6 32.2 28.7 -6.5 -47.2 True BASE
2018-09-07 130.09 FY18E $7.33 (last full year, FY17) Q2 2018 -6.0 -29.0 32.2 28.3 -5.8 -47.2 True BASE
2018-09-14 130.01 FY18E $7.33 (last full year, FY17) Q2 2018 -6.9 -27.1 32.2 27.9 -6.3 -47.2 True BASE
2018-09-21 134.44 FY18E $7.33 (last full year, FY17) Q2 2018 -13.7 -29.5 32.2 21.2 -9.9 -47.2 True BASE
2018-09-28 129.71 FY18E $7.33 (last full year, FY17) Q2 2018 -10.0 -28.8 32.2 26.0 -7.2 -47.2 True BASE
2018-10-05 130.13 FY18E $7.33 (last full year, FY17) Q2 2018 -9.0 -30.9 32.2 25.7 -8.1 -47.2 True BASE
2018-10-12 123.65 FY18E $7.33 (last full year, FY17) Q2 2018 -0.5 -32.2 32.2 34.6 -3.7 -47.2 True BASE
2018-10-19 126.07 FY18E $7.33 (last full year, FY17) Q3 2018 -6.1 -34.0 32.2 31.2 -6.0 -47.2 True BASE
2018-10-26 121.29 FY18E $7.33 (last full year, FY17) Q3 2018 5.6 -26.5 32.2 40.5 -2.4 -47.2 True BASE
2018-11-02 124.9 FY18E $7.33 (last full year, FY17) Q3 2018 4.4 -21.1 32.2 35.1 -5.4 -47.2 True BASE
2018-11-09 131.03 FY18E $7.33 (last full year, FY17) Q3 2018 7.5 -24.2 32.2 27.7 -9.9 -47.2 True BULL
2018-11-16 128.77 FY18E $7.33 (last full year, FY17) Q3 2018 10.9 -25.6 32.2 31.2 -8.3 -47.2 True BULL
2018-11-23 126.6 FY18E $7.33 (last full year, FY17) Q3 2018 11.5 -28.5 32.2 34.5 -6.7 -47.2 True BULL
2018-11-30 130.37 FY18E $7.33 (last full year, FY17) Q3 2018 4.4 -30.9 32.2 20.4 -9.4 -47.2 True BULL
2018-12-07 123.56 FY18E $7.33 (last full year, FY17) Q3 2018 13.0 -31.2 32.2 31.4 -4.5 -47.2 True BULL
2018-12-14 120.55 FY18E $7.33 (last full year, FY17) Q3 2018 16.6 -27.7 32.2 38.4 -2.1 -47.2 True BULL
2018-12-21 116.06 FY18E $7.33 (last full year, FY17) Q3 2018 24.7 -32.8 32.2 42.7 1.7 -47.2 True BULL
2018-12-28 118.24 FY18E $7.33 (last full year, FY17) Q3 2018 23.3 -31.5 32.2 41.4 -0.1 -47.2 True BULL
2019-01-04 118.68 FY18E $7.33 (last full year, FY17) Q3 2018 19.9 -30.7 32.2 42.5 -0.5 -47.2 True BULL
2019-01-11 120.47 FY18E $7.33 (last full year, FY17) Q3 2018 19.6 -31.0 32.2 43.8 -1.9 -47.2 True BULL
2019-01-18 124.01 FY18E $7.33 (last full year, FY17) Q3 2018 20.8 -24.4 32.2 40.0 -4.7 -47.2 True BULL
2019-01-23 123.02 FY19E $9.28 (last full year, FY18) Q4 2018 23.9 -25.7 32.2 40.4 -3.8 -47.2 True BULL
2019-02-01 126.49 FY19E $9.28 (last full year, FY18) Q4 2018 14.5 -29.0 32.2 40.8 -6.3 -47.2 True BASE
2019-02-08 125.79 FY19E $9.28 (last full year, FY18) Q4 2018 21.5 -27.1 32.2 45.2 -5.7 -47.2 True BULL
2019-02-15 128.74 FY19E $9.28 (last full year, FY18) Q4 2018 18.5 -27.1 32.2 41.1 -7.8 -47.2 True BULL
2019-02-22 131.02 FY19E $9.28 (last full year, FY18) Q4 2018 17.9 -24.8 32.2 38.3 -9.1 -47.2 True BULL
2019-03-01 133.03 FY19E $9.28 (last full year, FY18) Q4 2018 18.0 -24.9 32.2 33.7 -10.2 -47.2 True BULL
2019-03-08 131.02 FY19E $9.28 (last full year, FY18) Q4 2018 23.3 -19.9 32.2 35.7 -8.5 -47.2 True BULL
2019-03-15 134.18 FY19E $9.28 (last full year, FY18) Q4 2018 22.2 -22.3 32.2 41.9 -10.0 -47.2 True BULL
2019-03-22 134.9 FY19E $9.28 (last full year, FY18) Q4 2018 14.4 -30.3 32.2 43.0 -9.5 -47.2 True BULL
2019-03-29 137.16 FY19E $9.28 (last full year, FY18) Q4 2018 17.0 -27.1 32.2 41.4 -10.1 -47.2 True BULL
2019-04-05 136.4 FY19E $9.28 (last full year, FY18) Q4 2018 16.4 -28.4 32.2 40.5 -8.9 -47.2 True BULL
2019-04-12 137.72 FY19E $9.28 (last full year, FY18) Q4 2018 15.1 -30.7 32.2 41.7 -9.2 -47.2 True BULL
2019-04-18 138.93 FY19E $9.28 (last full year, FY18) Q1 2019 17.1 -30.7 32.2 40.7 -9.3 -47.2 True BULL
2019-04-26 140.24 FY19E $9.28 (last full year, FY18) Q1 2019 15.8 -30.4 32.2 30.4 -9.3 -47.2 True BULL
2019-05-03 143.35 FY19E $9.28 (last full year, FY18) Q1 2019 13.9 -32.2 32.2 26.9 -10.5 -47.2 True BULL
2019-05-10 143.96 FY19E $9.28 (last full year, FY18) Q1 2019 16.9 -32.1 32.2 27.3 -10.0 -47.2 True BULL
2019-05-17 147.49 FY19E $9.28 (last full year, FY18) Q1 2019 13.2 -36.2 32.2 27.2 -11.3 -47.2 True BULL
2019-05-24 147.94 FY19E $9.28 (last full year, FY18) Q1 2019 11.8 -40.4 32.2 24.4 -10.8 -47.2 True BULL
2019-05-31 145.57 FY19E $9.28 (last full year, FY18) Q1 2019 14.3 -42.4 32.2 29.2 -8.7 -47.2 True BULL
2019-06-07 149.53 FY19E $9.28 (last full year, FY18) Q1 2019 9.4 -41.3 32.2 25.7 -10.6 -47.2 True BULL
2019-06-14 150.11 FY19E $9.28 (last full year, FY18) Q1 2019 6.6 -44.4 32.2 17.7 -10.4 -47.2 True BULL
2019-06-21 151.48 FY19E $9.28 (last full year, FY18) Q1 2019 2.6 -44.4 32.2 14.2 -10.8 -47.2 True BULL
2019-06-28 149.52 FY19E $9.28 (last full year, FY18) Q1 2019 4.5 -45.3 32.2 18.9 -9.2 -47.2 True BULL
2019-07-05 154.09 FY19E $9.28 (last full year, FY18) Q1 2019 2.5 -46.6 32.2 15.2 -11.5 -47.2 True BULL
2019-07-12 153.39 FY19E $9.28 (last full year, FY18) Q1 2019 4.9 -44.3 32.2 14.5 -10.6 -47.2 True BULL
2019-07-19 150.23 FY19E $9.28 (last full year, FY18) Q1 2019 5.2 -41.6 32.2 12.3 -8.2 -46.6 True BULL
2019-07-24 148.85 FY19E $9.28 (last full year, FY18) Q2 2019 3.9 -45.8 32.2 12.0 -7.0 -46.6 True BASE
2019-08-02 146.92 FY19E $9.28 (last full year, FY18) Q2 2019 6.0 -47.4 32.2 13.7 -5.3 -46.6 True BASE
2019-08-09 149.07 FY19E $9.28 (last full year, FY18) Q2 2019 7.4 -48.1 32.2 16.2 -6.2 -46.6 True BULL
2019-08-16 146.81 FY19E $9.28 (last full year, FY18) Q2 2019 12.0 -46.6 32.2 25.2 -4.2 -46.6 True BULL
2019-08-23 144.73 FY19E $9.28 (last full year, FY18) Q2 2019 15.1 -45.8 32.2 23.4 -2.2 -46.6 True BULL
2019-08-30 146.96 FY19E $9.28 (last full year, FY18) Q2 2019 13.1 -45.4 32.2 18.2 -3.1 -46.6 True BULL
2019-09-06 152.84 FY19E $9.28 (last full year, FY18) Q2 2019 8.6 -47.3 32.2 12.7 -6.3 -46.6 True BULL
2019-09-13 146.31 FY19E $9.28 (last full year, FY18) Q2 2019 13.3 -38.8 32.2 18.0 -1.6 -45.1 True BULL
2019-09-20 146.28 FY19E $9.28 (last full year, FY18) Q2 2019 9.0 -40.3 32.2 17.2 -1.0 -45.1 True BULL
2019-09-27 148.0 FY19E $9.28 (last full year, FY18) Q2 2019 10.2 -43.5 32.2 9.2 -1.5 -45.1 True BULL
2019-10-04 144.96 FY19E $9.28 (last full year, FY18) Q2 2019 9.1 -40.4 32.2 18.6 1.2 -43.6 True BASE
2019-10-11 142.6 FY19E $9.28 (last full year, FY18) Q2 2019 14.3 -36.2 32.2 19.1 3.4 -43.0 True BULL
2019-10-18 141.36 FY19E $9.28 (last full year, FY18) Q2 2019 13.0 -40.9 32.2 25.3 4.9 -42.4 True BULL
2019-10-23 132.16 FY19E $9.28 (last full year, FY18) Q3 2019 28.0 -26.9 32.2 41.2 12.8 -42.2 True BULL
2019-11-01 130.72 FY19E $9.28 (last full year, FY18) Q3 2019 27.7 -26.3 32.2 47.8 14.6 -42.2 True BULL
2019-11-08 133.29 FY19E $9.28 (last full year, FY18) Q3 2019 24.2 -31.3 32.2 46.5 12.9 -42.2 True BULL
2019-11-15 133.57 FY19E $9.28 (last full year, FY18) Q3 2019 23.4 -30.1 32.2 42.2 13.0 -42.2 True BULL
2019-11-22 135.13 FY19E $9.28 (last full year, FY18) Q3 2019 21.1 -32.9 32.2 46.2 12.0 -42.2 True BULL
2019-11-29 136.72 FY19E $9.28 (last full year, FY18) Q3 2019 16.4 -35.0 32.2 44.6 11.0 -42.2 True BULL
2019-12-06 135.72 FY19E $9.28 (last full year, FY18) Q3 2019 16.9 -32.4 32.2 46.6 12.0 -42.2 True BULL
2019-12-13 135.66 FY19E $9.28 (last full year, FY18) Q3 2019 18.0 -32.6 32.2 45.6 12.3 -42.2 True BULL
2019-12-20 136.43 FY19E $9.28 (last full year, FY18) Q3 2019 17.6 -27.9 32.2 43.9 12.0 -42.2 True BULL
2019-12-27 136.8 FY19E $9.28 (last full year, FY18) Q3 2019 19.1 -32.3 32.2 46.9 11.9 -42.2 True BULL
2020-01-03 137.02 FY19E $9.28 (last full year, FY18) Q3 2019 18.7 -33.0 32.2 44.2 11.9 -42.2 True BULL
2020-01-10 135.51 FY19E $9.28 (last full year, FY18) Q3 2019 26.1 -20.3 32.2 48.9 13.5 -42.2 True BULL
2020-01-17 140.73 FY19E $9.28 (last full year, FY18) Q3 2019 20.8 -22.6 32.2 38.9 9.6 -42.2 True BULL
2020-01-24 134.78 FY20E $9.92 (last full year, FY19) Q4 2019 30.4 -6.9 32.2 51.2 14.7 -40.7 True BULL
2020-01-31 131.62 FY20E $9.92 (last full year, FY19) Q4 2019 32.0 -9.0 32.2 50.8 17.8 -40.7 True BULL
2020-02-07 136.01 FY20E $9.92 (last full year, FY19) Q4 2019 31.0 -7.1 32.2 46.7 14.5 -40.7 True BULL
2020-02-14 137.76 FY20E $9.92 (last full year, FY19) Q4 2019 28.9 -4.5 32.2 41.3 13.4 -40.7 True BULL
2020-02-21 135.16 FY20E $9.92 (last full year, FY19) Q4 2019 31.3 -2.3 32.2 44.9 15.9 -39.6 True BULL
2020-02-28 119.81 FY20E $9.92 (last full year, FY19) Q4 2019 49.1 -2.1 32.2 63.3 31.1 -37.9 True BULL
2020-03-06 124.84 FY20E $9.92 (last full year, FY19) Q4 2019 44.4 -4.7 32.2 55.3 26.1 -34.6 True BULL
2020-03-13 107.45 FY20E $9.92 (last full year, FY19) Q4 2019 68.1 7.9 32.2 70.2 46.8 -24.0 True BULL
2020-03-20 89.51 FY20E $9.92 (last full year, FY19) Q4 2019 109.2 9.9 32.2 100.4 76.7 -18.1 True BULL
2020-03-27 99.95 FY20E $9.92 (last full year, FY19) Q4 2019 94.8 11.7 32.2 77.1 58.9 -18.1 True BULL
2020-04-03 93.89 FY20E $9.92 (last full year, FY19) Q4 2019 104.7 17.6 32.2 94.8 69.8 -18.1 True BULL
2020-04-09 109.74 FY20E $9.92 (last full year, FY19) Q4 2019 74.8 9.8 32.2 65.8 45.9 -18.1 True BULL
2020-04-17 105.07 FY20E $9.92 (last full year, FY19) Q4 2019 81.9 25.2 32.2 73.1 52.8 -16.1 True BULL
2020-04-22 101.79 FY20E $9.92 (last full year, FY19) Q1 2020 76.9 20.1 32.2 86.8 58.2 -16.1 False BULL
2020-05-01 96.05 FY20E $9.92 (last full year, FY19) Q1 2020 85.3 35.6 32.2 100.3 68.0 -16.1 False BULL
2020-05-08 97.34 FY20E $9.92 (last full year, FY19) Q1 2020 83.4 38.9 32.2 98.5 66.1 -16.1 False BULL
2020-05-15 90.31 FY20E $9.92 (last full year, FY19) Q1 2020 99.0 54.7 32.2 114.2 79.3 -16.1 True BULL
2020-05-22 100.1 FY20E $9.92 (last full year, FY19) Q1 2020 75.0 39.3 32.2 91.5 62.0 -16.1 False BULL
2020-05-29 106.98 FY20E $9.92 (last full year, FY19) Q1 2020 72.7 32.5 32.2 71.0 51.9 -16.1 False BULL
2020-06-05 124.36 FY20E $9.92 (last full year, FY19) Q1 2020 45.6 13.5 32.2 48.8 30.9 -16.1 False BULL
2020-06-12 113.33 FY20E $9.92 (last full year, FY19) Q1 2020 55.6 23.7 32.2 63.7 44.0 -12.1 False BULL
2020-06-19 116.56 FY20E $9.92 (last full year, FY19) Q1 2020 44.9 22.6 32.2 60.9 40.2 -14.0 False BULL
2020-06-26 111.0 FY20E $9.92 (last full year, FY19) Q1 2020 56.5 22.6 32.2 65.0 47.5 -14.9 False BULL
2020-07-02 112.46 FY20E $9.92 (last full year, FY19) Q1 2020 58.4 32.6 32.2 64.0 45.9 -14.9 False BULL
2020-07-10 113.84 FY20E $9.92 (last full year, FY19) Q1 2020 54.6 28.6 32.2 58.0 44.4 -14.9 False BULL
2020-07-17 119.16 FY20E $9.92 (last full year, FY19) Q1 2020 36.9 13.6 32.2 50.5 38.0 -17.1 True BULL
2020-07-24 118.28 FY20E $9.92 (last full year, FY19) Q2 2020 38.2 11.4 32.2 56.9 39.2 -17.4 False BULL
2020-07-31 114.42 FY20E $9.92 (last full year, FY19) Q2 2020 44.8 15.1 32.2 60.9 44.1 -17.4 False BULL
2020-08-07 117.36 FY20E $9.92 (last full year, FY19) Q2 2020 41.4 14.4 32.2 54.1 40.6 -17.4 False BULL
2020-08-14 118.6 FY20E $9.92 (last full year, FY19) Q2 2020 50.6 20.3 32.2 49.3 39.3 -17.4 False BULL
2020-08-21 111.83 FY20E $9.92 (last full year, FY19) Q2 2020 60.6 32.9 32.2 54.2 48.0 -17.4 False BULL
2020-08-28 115.89 FY20E $9.92 (last full year, FY19) Q2 2020 50.0 31.1 32.2 48.1 42.9 -17.4 False BULL
2020-09-04 116.57 FY20E $9.92 (last full year, FY19) Q2 2020 45.6 27.7 32.2 48.5 42.1 -17.4 False BULL
2020-09-11 113.4 FY20E $9.92 (last full year, FY19) Q2 2020 51.0 25.8 32.2 51.7 46.2 -17.4 False BULL
2020-09-18 111.61 FY20E $9.92 (last full year, FY19) Q2 2020 51.8 31.6 32.2 59.3 48.6 -17.4 False BULL
2020-09-25 108.11 FY20E $9.92 (last full year, FY19) Q2 2020 50.4 34.8 32.2 65.4 53.5 -17.4 False BULL
2020-10-02 108.58 FY20E $9.92 (last full year, FY19) Q2 2020 47.6 37.1 32.2 59.5 52.9 -19.8 False BULL
2020-10-09 115.83 FY20E $9.92 (last full year, FY19) Q2 2020 41.6 33.5 32.2 50.4 43.4 -19.8 False BULL
2020-10-16 113.32 FY20E $9.92 (last full year, FY19) Q2 2020 50.4 44.0 32.2 57.6 46.6 -19.8 False BULL
2020-10-21 125.0 FY20E $9.92 (last full year, FY19) Q3 2020 46.6 34.0 32.2 38.0 33.1 -19.8 False BULL
2020-10-30 120.71 FY20E $9.92 (last full year, FY19) Q3 2020 56.6 33.8 32.2 46.2 38.1 -19.8 False BULL
2020-11-06 127.0 FY20E $9.92 (last full year, FY19) Q3 2020 49.7 38.9 32.2 42.1 31.7 -19.8 False BULL
2020-11-13 134.63 FY20E $9.92 (last full year, FY19) Q3 2020 40.2 25.7 32.2 35.1 24.6 -19.8 False BULL
2020-11-20 134.55 FY20E $9.92 (last full year, FY19) Q3 2020 42.4 27.6 32.2 36.0 25.0 -19.8 False BULL
2020-11-27 134.44 FY20E $9.92 (last full year, FY19) Q3 2020 45.8 31.9 32.2 41.0 25.5 -19.8 False BULL
2020-12-04 136.16 FY20E $9.92 (last full year, FY19) Q3 2020 44.4 31.2 32.2 42.6 24.5 -19.8 False BULL
2020-12-11 134.95 FY20E $9.92 (last full year, FY19) Q3 2020 42.9 32.3 32.2 43.3 26.1 -19.8 False BULL
2020-12-18 138.86 FY20E $9.92 (last full year, FY19) Q3 2020 36.8 29.7 32.2 40.1 23.0 -19.8 False BULL
2020-12-24 138.49 FY20E $9.92 (last full year, FY19) Q3 2020 42.0 35.0 32.2 42.2 23.7 -19.8 False BULL
2020-12-31 140.37 FY20E $9.92 (last full year, FY19) Q3 2020 38.7 33.2 32.2 43.6 22.4 -19.8 False BULL
2021-01-08 139.65 FY20E $9.92 (last full year, FY19) Q3 2020 44.0 39.0 32.2 45.6 23.4 -19.8 False BULL
2021-01-15 143.24 FY20E $9.92 (last full year, FY19) Q3 2020 40.4 31.1 32.2 44.3 20.7 -19.8 False BULL
2021-01-22 145.84 FY21E $10.52 (last full year, FY20) Q4 2020 32.0 25.4 32.2 54.2 18.8 -19.8 False BULL
2021-01-29 136.3 FY21E $10.52 (last full year, FY20) Q4 2020 43.7 30.9 32.2 63.0 27.5 -19.8 False BULL
2021-02-05 144.84 FY21E $10.52 (last full year, FY20) Q4 2020 31.1 21.7 32.2 54.8 20.2 -19.8 False BULL
2021-02-12 145.96 FY21E $10.52 (last full year, FY20) Q4 2020 32.9 25.9 32.2 54.7 19.5 -19.8 False BULL
2021-02-19 145.91 FY21E $10.52 (last full year, FY20) Q4 2020 32.2 24.7 32.2 56.7 19.7 -19.8 False BULL
2021-02-26 145.5 FY21E $10.52 (last full year, FY20) Q4 2020 32.3 24.9 32.2 58.9 20.2 -19.8 False BULL
2021-03-05 152.36 FY21E $10.52 (last full year, FY20) Q4 2020 25.2 16.7 32.2 51.1 14.9 -19.8 False BULL
2021-03-12 157.27 FY21E $10.52 (last full year, FY20) Q4 2020 16.3 15.3 32.2 47.3 11.4 -19.8 False BULL
2021-03-19 149.3 FY21E $10.52 (last full year, FY20) Q4 2020 15.4 12.1 32.2 57.3 17.3 -19.8 False BASE
2021-03-26 153.64 FY21E $10.52 (last full year, FY20) Q4 2020 12.0 9.0 32.2 54.0 13.7 -19.8 False BASE
2021-04-01 150.62 FY21E $10.52 (last full year, FY20) Q4 2020 18.6 13.4 32.2 58.9 15.8 -19.8 False BULL
2021-04-09 151.65 FY21E $10.52 (last full year, FY20) Q4 2020 17.7 15.3 32.2 55.0 14.9 -19.8 False BULL
2021-04-16 155.95 FY21E $10.52 (last full year, FY20) Q4 2020 12.6 10.8 32.2 50.3 11.6 -19.8 False BULL
2021-04-21 157.38 FY21E $10.52 (last full year, FY20) Q1 2021 18.7 16.6 32.2 43.2 10.5 -19.8 False BULL
2021-04-30 154.66 FY21E $10.52 (last full year, FY20) Q1 2021 21.8 19.2 32.2 44.4 12.6 -19.8 False BULL
2021-05-07 160.81 FY21E $10.52 (last full year, FY20) Q1 2021 17.9 17.2 32.2 41.9 8.4 -19.8 False BULL
2021-05-14 160.51 FY21E $10.52 (last full year, FY20) Q1 2021 18.0 16.2 32.2 42.6 8.7 -19.8 False BULL
2021-05-21 159.08 FY21E $10.52 (last full year, FY20) Q1 2021 20.0 16.2 32.2 43.0 9.8 -19.8 False BULL
2021-05-28 159.7 FY21E $10.52 (last full year, FY20) Q1 2021 12.4 9.5 32.2 38.8 9.4 -19.8 False BULL
2021-06-04 160.0 FY21E $10.52 (last full year, FY20) Q1 2021 14.0 9.8 32.2 38.0 9.1 -19.8 False BULL
2021-06-11 154.48 FY21E $10.52 (last full year, FY20) Q1 2021 18.4 14.2 32.2 42.9 13.0 -19.8 False BULL
2021-06-18 144.76 FY21E $10.52 (last full year, FY20) Q1 2021 27.2 18.2 32.2 51.9 20.8 -19.8 False BULL
2021-06-25 151.72 FY21E $10.52 (last full year, FY20) Q1 2021 19.4 14.9 32.2 45.1 15.4 -19.8 False BULL
2021-07-02 151.23 FY21E $10.52 (last full year, FY20) Q1 2021 19.7 14.6 32.2 42.2 15.8 -19.8 False BULL
2021-07-09 153.33 FY21E $10.52 (last full year, FY20) Q1 2021 16.7 13.2 32.2 39.9 14.2 -19.8 False BULL
2021-07-16 156.39 FY21E $10.52 (last full year, FY20) Q1 2021 10.8 3.8 32.2 46.6 12.1 -19.8 False BASE
2021-07-21 151.84 FY21E $10.52 (last full year, FY20) Q2 2021 18.7 11.7 32.2 41.5 15.6 -19.8 True BASE
2021-07-30 148.92 FY21E $10.52 (last full year, FY20) Q2 2021 21.3 14.2 32.2 55.7 18.1 -19.8 True BASE
2021-08-06 152.82 FY21E $10.52 (last full year, FY20) Q2 2021 15.2 11.4 32.2 43.8 15.3 -19.8 True BASE
2021-08-13 156.31 FY21E $10.52 (last full year, FY20) Q2 2021 11.5 8.7 32.2 42.2 12.7 -19.8 True BASE
2021-08-20 160.84 FY21E $10.52 (last full year, FY20) Q2 2021 5.6 4.3 32.2 42.0 9.4 -19.8 True BASE
2021-08-27 162.09 FY21E $10.52 (last full year, FY20) Q2 2021 4.3 3.8 32.2 45.0 8.5 -19.8 True BASE
2021-09-03 159.17 FY21E $10.52 (last full year, FY20) Q2 2021 6.6 4.2 32.2 50.3 10.5 -19.8 True BASE
2021-09-10 156.36 FY21E $10.52 (last full year, FY20) Q2 2021 7.0 4.2 32.2 60.2 12.4 -19.8 True BASE
2021-09-17 156.29 FY21E $10.52 (last full year, FY20) Q2 2021 10.2 6.9 32.2 62.0 12.5 -19.8 True BASE
2021-09-24 156.46 FY21E $10.52 (last full year, FY20) Q2 2021 12.1 12.2 32.2 59.5 12.5 -19.8 True BASE
2021-10-01 152.42 FY21E $10.52 (last full year, FY20) Q2 2021 12.1 10.7 32.2 61.9 15.6 -19.8 True BASE
2021-10-08 157.33 FY21E $10.52 (last full year, FY20) Q2 2021 8.3 7.3 32.2 53.8 12.1 -19.8 True BASE
2021-10-15 155.64 FY21E $10.52 (last full year, FY20) Q2 2021 10.3 10.7 32.2 62.2 13.3 -19.8 True BASE
2021-10-20 158.69 FY21E $10.52 (last full year, FY20) Q3 2021 6.5 10.6 32.2 74.6 11.1 -19.8 False BASE
2021-10-29 160.88 FY21E $10.52 (last full year, FY20) Q3 2021 4.5 12.3 32.2 61.8 9.4 -19.8 False BASE
2021-11-05 159.6 FY21E $10.52 (last full year, FY20) Q3 2021 10.2 14.7 32.2 60.7 10.0 -19.8 False BASE
2021-11-12 157.42 FY21E $10.52 (last full year, FY20) Q3 2021 12.7 15.7 32.2 71.2 11.4 -19.8 False BASE
2021-11-19 152.53 FY21E $10.52 (last full year, FY20) Q3 2021 17.6 18.7 32.2 77.6 14.8 -19.8 False BULL
2021-11-26 153.66 FY21E $10.52 (last full year, FY20) Q3 2021 20.4 18.4 32.2 79.2 13.8 -19.8 False BULL
2021-12-03 149.16 FY21E $10.52 (last full year, FY20) Q3 2021 27.0 23.0 32.2 82.5 17.1 -19.8 False BULL
2021-12-10 154.25 FY21E $10.52 (last full year, FY20) Q3 2021 22.4 22.0 32.2 68.2 13.2 -19.8 False BULL
2021-12-17 158.19 FY21E $10.52 (last full year, FY20) Q3 2021 20.4 15.5 32.2 61.4 10.4 -19.8 False BULL
2021-12-23 154.65 FY21E $10.52 (last full year, FY20) Q3 2021 25.1 21.7 32.2 63.7 12.9 -19.8 False BULL
2021-12-31 156.43 FY21E $10.52 (last full year, FY20) Q3 2021 26.6 23.8 32.2 60.9 11.6 -19.8 False BULL
no 2-year horizon yet: 0 [] []
