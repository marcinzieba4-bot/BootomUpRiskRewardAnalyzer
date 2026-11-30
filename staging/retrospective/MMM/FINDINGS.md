# MMM retrospective findings (hindsight)

Patterns seen in `outcome.json` for the MMM weekly dates: 105 from 2008-01-04 to 2009-12-31, all 3M Company (NYSE: MMM). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time build,
validation outputs, README section and firewall result were committed and pushed (258c69828, a4e6780cf and 6ce664763, d4bef59cf and ca7554a5d,
61790b05d), on 2026-11-30. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today
DURABLE, risk 3, "3M: diversified industrial; PFAS litigation ...") was first seen there, after every model had been built, validated and
committed. Every date has its 6-month, 1-, 2- and 3-year horizons. Total returns include the dividends ($0.48-$0.51 a quarter in the
range). The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark
(SPY), RICH should miss the hurdle and lag it, FAIR sits between.
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +18.1% | +3.8% to +71.9% | 13 | 49 | +8.8% | 52 |
| FY07E $5.58 (the Q3 2007 release's $5.54-5.62) (2008-01-04 to 2008-01-25) | 4 | +13.7% | +6.5% to +16.7% | 0 | 4 | -13.2% | 4 |
| FY08E $4.98 (FY07's, a bound or no range) (2008-01-30 to 2008-10-17) | 38 | +16.8% | +3.8% to +71.9% | 3 | 38 | +2.1% | 38 |
| FY08E $5.44 (the Q3 2008 release's $5.40-5.48) (2008-10-22 to 2008-12-05) | 7 | +43.3% | +32.3% to +62.5% | 7 | 4 | +31.5% | 7 |
| FY08E $5.125 (the 8-K of 2008-12-08's $5.10-5.15) (2008-12-12 to 2008-12-26) | 3 | +59.9% | +57.9% to +62.6% | 3 | 3 | +48.8% | 3 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | +13.7% | +6.5% to +16.7% | 0 | 4 | -13.2% | 4 |
| latest print Q4 2007 (2008-01-30 to 2008-04-18) | 12 | +9.1% | +3.8% to +13.1% | 0 | 12 | -10.9% | 12 |
| latest print Q1 2008 (2008-04-25 to 2008-07-18) | 13 | +16.5% | +7.1% to +25.5% | 0 | 13 | +0.8% | 13 |
| latest print Q2 2008 (2008-07-25 to 2008-10-17) | 13 | +26.6% | +17.3% to +71.9% | 3 | 13 | +13.2% | 13 |
| latest print Q3 2008 (2008-10-22 to 2008-12-26) | 10 | +52.2% | +32.3% to +62.6% | 10 | 7 | +39.2% | 10 |
3y (52 dates with one): 3 of 52 cleared, 46 beat SPY; range +13.5% to +58.8%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 44 | +63.5% | +2.7% to +130.4% | 30 | 30 | +48.3% | 30 |
| class FAIR, legacy tier BUY (2009-08-07 to 2009-10-02) | 4 | +17.2% | +5.7% to +19.3% | 0 | 0 | +23.1% | 4 |
| class RICH, legacy tier BUY (2009-09-11 to 2009-10-16) | 5 | +9.3% | +4.5% to +13.6% | 0 | 0 | +19.3% | 5 |
| FY08E $5.125 (the 8-K of 2008-12-08's $5.10-5.15) (2009-01-02 to 2009-01-23) | 4 | +63.5% | +52.8% to +76.6% | 4 | 4 | +48.5% | 4 |
| FY09E $4.50 (the Q4 2008 release's $4.30-4.70) (2009-01-30 to 2009-04-17) | 12 | +94.1% | +70.3% to +130.4% | 12 | 12 | +70.8% | 12 |
| FY09E $4.10 (the Q1 2009 release's $3.90-4.30) (2009-04-24 to 2009-07-17) | 13 | +67.5% | +55.7% to +75.2% | 13 | 13 | +48.6% | 13 |
| FY09E $4.20 (the Q2 2009 release's $4.10-4.30) (2009-07-24 to 2009-10-16) | 13 | +13.6% | +4.5% to +43.5% | 1 | 1 | +22.8% | 10 |
| FY09E $4.525 (the Q3 2009 release's $4.50-4.55) (2009-10-23 to 2009-12-04) | 7 | +10.0% | +4.8% to +15.9% | 0 | 0 | +13.6% | 0 |
| FY09E $4.525 (the 8-K of 2009-12-08's $4.50-4.55) (2009-12-11 to 2009-12-31) | 4 | +4.8% | +2.7% to +5.8% | 0 | 0 | +6.4% | 0 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +63.5% | +52.8% to +76.6% | 4 | 4 | +48.5% | 4 |
| latest print Q4 2008 (2009-01-30 to 2009-04-17) | 12 | +94.1% | +70.3% to +130.4% | 12 | 12 | +70.8% | 12 |
| latest print Q1 2009 (2009-04-24 to 2009-07-17) | 13 | +67.5% | +55.7% to +75.2% | 13 | 13 | +48.6% | 13 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +13.6% | +4.5% to +43.5% | 1 | 1 | +22.8% | 10 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +7.4% | +2.7% to +15.9% | 0 | 0 | +12.8% | 0 |
3y (53 dates with one): 26 of 53 cleared, 23 beat SPY; range +19.1% to +118.4%

## What the labels suggest (hypotheses only)

- **The calls held on 91 of 105 dates:** CHEAP on all 52 of 2008 and 30 of 44 in 2009, FAIR on 4 of 4, RICH on 5 of 5. The 14 misses are
  CHEAP dates of the 2009 recovery's second half (3 of the Q2 2009 print's, all 11 of the Q3 2009 print's): +2.7% to +15.9% over two
  years, under the hurdle and behind SPY.
- **2008's CHEAP held mostly by beating a falling market, not by clearing the hurdle:** 13 of 52 cleared 15%/yr (all from the Q2 2008
  print on), 49 beat SPY; the January-July entries (13-16x on FY07's $4.98) returned +4% to +26% after drawdowns of -47% to -50%. The
  dates on the guides of late 2008 (10-11x) returned +32% to +63%. CHEAP against a 21x ten-year median was not cheap against what 2009
  printed; CHEAP did not mean safe (every 2008 entry fell 29-50% within two years).
- **The best entries were the deepest discounts:** the Q4 2008 print's dates (9-12x FY09E $4.50, under the EPP floor) returned +70% to
  +130% over two years, every one clearing the hurdle.
- **The 9 FAIR and RICH dates of August-October 2009 were right**, and the CHEAP dates that followed the Q3 2009 print (17-18x, BASE
  -1.7%/yr, the median 19x) were not: the class turned back to CHEAP on the raised guide and a smaller revenue decline while the stock had
  already priced the recovery. The five-year window (29 classes, all 2009, mostly CHEAP to RICH) and the signals at BEAR (31) are the
  sensitivities that pointed the other way; hypotheses to test elsewhere, never changes to this archive.
- **Scenario landing:** BEAR 56, BASE 40, BULL 9 of 105: the two-year price mostly landed at or under the BEAR scenario price, which
  rested on the ten-year window's 10th-percentile multiple (14-16x) that 2009's prints broke through.
- **The kind held:** DURABLE then (no 10-K called the business cyclical), DURABLE in today's profile, at a higher risk (3; the later
  PFAS litigation, which no 2008-2009 filing priced). Label only.
- One stock and two years: "a ten-year own-multiple median sets the CHEAP line too high going into a recession" is a hypothesis to test on
  other industrials over the same dates, not a rule.

# MMM 2010-2013 (hindsight)

Patterns seen in `outcome.json` for the 209 MMM weekly dates from 2010-01-08 to 2013-12-31, all 3M Company (NYSE: MMM). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time
build, validation outputs, README section and firewall result were committed and pushed (f27675566, 8d9092883, d0367553a), on
2026-11-30; the 2008-2009 outcomes and findings above were opened only then. Every date has its 6-month, 1-, 2- and 3-year horizons.
Total returns include the dividends ($0.525-$0.855 a quarter in the range). The hurdle and "Call held" are as above.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +12.5% | +4.0% to +21.2% | 0 | 0 | +3.2% | 0 |
| FY09E $4.525 (the 8-K of 2009-12-08's $4.50-4.55) (2010-01-08 to 2010-01-22) | 3 | +5.4% | +4.0% to +10.4% | 0 | 0 | +3.8% | 0 |
| FY10E $5.00 (the Q4 2009 release's $4.90-5.10) (2010-01-29 to 2010-04-23) | 13 | +12.9% | +5.7% to +17.2% | 0 | 0 | +5.7% | 0 |
| FY10E $5.50 (the Q1 2010 release's $5.40-5.60) (2010-04-28 to 2010-07-16) | 12 | +13.7% | +6.2% to +20.7% | 0 | 0 | +5.2% | 0 |
| FY10E $5.725 (the Q2 2010 release's $5.65-5.80) (2010-07-23 to 2010-10-22) | 14 | +13.0% | +7.3% to +21.2% | 0 | 0 | -1.5% | 0 |
| FY10E $5.72 (the Q3 2010 release's $5.70-5.74) (2010-10-29 to 2010-12-03) | 6 | +9.9% | +8.6% to +12.1% | 0 | 0 | +3.3% | 0 |
| FY10E $5.72 (the 8-K of 2010-12-07's $5.70-5.74) (2010-12-10 to 2010-12-31) | 4 | +13.0% | +11.6% to +14.4% | 0 | 0 | +3.2% | 0 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +5.4% | +4.0% to +10.4% | 0 | 0 | +3.8% | 0 |
| latest print Q4 2009 (2010-01-29 to 2010-04-23) | 13 | +12.9% | +5.7% to +17.2% | 0 | 0 | +5.7% | 0 |
| latest print Q1 2010 (2010-04-28 to 2010-07-16) | 12 | +13.7% | +6.2% to +20.7% | 0 | 0 | +5.2% | 0 |
| latest print Q2 2010 (2010-07-23 to 2010-10-22) | 14 | +13.0% | +7.3% to +21.2% | 0 | 0 | -1.5% | 0 |
| latest print Q3 2010 (2010-10-29 to 2010-12-31) | 10 | +11.6% | +8.6% to +14.4% | 0 | 0 | +3.2% | 0 |
3y (52 dates with one): 11 of 52 cleared, 10 beat SPY; range +21.2% to +69.8%

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | +27.1% | +12.4% to +78.8% | 23 | 25 | +6.4% | 25 |
| FY10E $5.72 (the 8-K of 2010-12-07's $5.70-5.74) (2011-01-07 to 2011-01-21) | 3 | +15.7% | +15.4% to +16.0% | 0 | 0 | +1.6% | 0 |
| FY11E $6.075 (the Q4 2010 release's $5.95-6.20) (2011-01-26 to 2011-04-21) | 13 | +18.4% | +16.0% to +23.7% | 0 | 2 | +0.2% | 2 |
| FY11E $6.15 (the Q1 2011 release's $6.05-6.25) (2011-04-27 to 2011-07-22) | 13 | +23.5% | +12.4% to +27.3% | 0 | 0 | +2.7% | 0 |
| FY11E $6.175 (the Q2 2011 release's $6.10-6.25) (2011-07-27 to 2011-10-21) | 13 | +55.8% | +38.1% to +73.0% | 13 | 13 | +32.0% | 13 |
| FY11E $5.90 (the Q3 2011 release's $5.85-5.95) (2011-10-26 to 2011-12-02) | 6 | +67.6% | +61.3% to +78.8% | 6 | 6 | +38.6% | 6 |
| FY11E $5.90 (the 8-K of 2011-12-06's $5.85-5.95) (2011-12-09 to 2011-12-30) | 4 | +72.4% | +62.4% to +76.6% | 4 | 4 | +38.9% | 4 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +15.7% | +15.4% to +16.0% | 0 | 0 | +1.6% | 0 |
| latest print Q4 2010 (2011-01-26 to 2011-04-21) | 13 | +18.4% | +16.0% to +23.7% | 0 | 2 | +0.2% | 2 |
| latest print Q1 2011 (2011-04-27 to 2011-07-22) | 13 | +23.5% | +12.4% to +27.3% | 0 | 0 | +2.7% | 0 |
| latest print Q2 2011 (2011-07-27 to 2011-10-21) | 13 | +55.8% | +38.1% to +73.0% | 13 | 13 | +32.0% | 13 |
| latest print Q3 2011 (2011-10-26 to 2011-12-30) | 10 | +67.8% | +61.3% to +78.8% | 10 | 10 | +38.6% | 10 |
3y (52 dates with one): 47 of 52 cleared, 52 beat SPY; range +49.2% to +118.5%

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +63.8% | +46.8% to +87.6% | 52 | 52 | +44.1% | 52 |
| FY11E $5.90 (the 8-K of 2011-12-06's $5.85-5.95) (2012-01-06 to 2012-01-20) | 3 | +67.0% | +66.0% to +71.0% | 3 | 3 | +37.0% | 3 |
| FY12E $6.375 (the Q4 2011 release's $6.25-6.50) (2012-01-27 to 2012-04-20) | 13 | +56.3% | +46.8% to +63.3% | 13 | 13 | +35.7% | 13 |
| FY12E $6.425 (the Q1 2012 release's $6.35-6.50) (2012-04-25 to 2012-07-20) | 13 | +70.2% | +59.6% to +78.6% | 13 | 13 | +46.1% | 13 |
| FY12E $6.425 (the Q2 2012 release's $6.35-6.50) (2012-07-27 to 2012-10-19) | 13 | +59.2% | +50.4% to +64.2% | 13 | 13 | +43.9% | 13 |
| FY12E $6.31 (the Q3 2012 release's $6.27-6.35) (2012-10-24 to 2012-12-07) | 7 | +82.7% | +74.6% to +85.9% | 7 | 7 | +55.1% | 7 |
| FY12E $6.31 (the 8-K of 2012-12-12's $6.27-6.35) (2012-12-14 to 2012-12-28) | 3 | +84.1% | +76.7% to +87.6% | 3 | 3 | +53.3% | 3 |
| latest print Q3 2011 (2012-01-06 to 2012-01-20) | 3 | +67.0% | +66.0% to +71.0% | 3 | 3 | +37.0% | 3 |
| latest print Q4 2011 (2012-01-27 to 2012-04-20) | 13 | +56.3% | +46.8% to +63.3% | 13 | 13 | +35.7% | 13 |
| latest print Q1 2012 (2012-04-25 to 2012-07-20) | 13 | +70.2% | +59.6% to +78.6% | 13 | 13 | +46.1% | 13 |
| latest print Q2 2012 (2012-07-27 to 2012-10-19) | 13 | +59.2% | +50.4% to +64.2% | 13 | 13 | +43.9% | 13 |
| latest print Q3 2012 (2012-10-24 to 2012-12-28) | 10 | +83.8% | +74.6% to +87.6% | 10 | 10 | +55.1% | 10 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +59.7% to +104.8%

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-04-26) | 16 | +66.9% | +58.9% to +78.3% | 16 | 16 | +42.6% | 16 |
| class CHEAP, legacy tier ACCUMULATE (2013-04-12 to 2013-04-12) | 1 | +61.1% | +61.1% to +61.1% | 1 | 1 | +40.7% | 1 |
| class FAIR, legacy tier ACCUMULATE (2013-05-03 to 2013-05-03) | 1 | +52.1% | +52.1% to +52.1% | 1 | 1 | +41.7% | 0 |
| class RICH, legacy tier ACCUMULATE (2013-05-10 to 2013-06-28) | 8 | +51.1% | +47.4% to +52.3% | 8 | 8 | +39.7% | 0 |
| class RICH, legacy tier WATCHLIST (2013-07-05 to 2013-09-06) | 9 | +33.7% | +27.8% to +45.3% | 7 | 9 | +35.3% | 0 |
| class RICH, legacy tier AVOID (2013-08-09 to 2013-12-31) | 18 | +26.9% | +13.0% to +31.5% | 0 | 15 | +24.9% | 3 |
| FY12E $6.31 (the 8-K of 2012-12-12's $6.27-6.35) (2013-01-04 to 2013-01-18) | 3 | +74.1% | +70.1% to +78.3% | 3 | 3 | +48.9% | 3 |
| FY13E $6.825 (the Q4 2012 release's $6.70-6.95) (2013-01-25 to 2013-04-19) | 13 | +62.4% | +58.9% to +69.0% | 13 | 13 | +42.0% | 13 |
| FY13E $6.725 (the Q1 2013 release's $6.60-6.85) (2013-04-26 to 2013-07-19) | 13 | +50.4% | +40.4% to +59.3% | 13 | 13 | +39.5% | 1 |
| FY13E $6.725 (the Q2 2013 release's $6.60-6.85) (2013-07-26 to 2013-10-18) | 13 | +30.1% | +22.0% to +33.8% | 4 | 13 | +32.2% | 0 |
| FY13E $6.70 (the Q3 2013 release's $6.65-6.75) (2013-10-25 to 2013-12-31) | 11 | +27.1% | +13.0% to +30.9% | 0 | 8 | +21.1% | 3 |
| latest print Q3 2012 (2013-01-04 to 2013-01-18) | 3 | +74.1% | +70.1% to +78.3% | 3 | 3 | +48.9% | 3 |
| latest print Q4 2012 (2013-01-25 to 2013-04-19) | 13 | +62.4% | +58.9% to +69.0% | 13 | 13 | +42.0% | 13 |
| latest print Q1 2013 (2013-04-26 to 2013-07-19) | 13 | +50.4% | +40.4% to +59.3% | 13 | 13 | +39.5% | 1 |
| latest print Q2 2013 (2013-07-26 to 2013-10-18) | 13 | +30.1% | +22.0% to +33.8% | 4 | 13 | +32.2% | 0 |
| latest print Q3 2013 (2013-10-25 to 2013-12-31) | 11 | +27.1% | +13.0% to +30.9% | 0 | 8 | +21.1% | 3 |
3y (53 dates with one): 38 of 53 cleared, 53 beat SPY; range +35.9% to +70.5%

## What the labels suggest for 2010-2013 (hypotheses only)

- **The calls held on 97 of 209 dates:** CHEAP on 0 of 52 in 2010, 25 of 52 in 2011, all 52 of 2012 and all 17 of 2013; FAIR on 0 of 1;
  RICH on 3 of 35. The class was CHEAP on every date to 2013-04-26 and was right only once the stock started its 2012-2013 run.
- **2010's CHEAP did not hold on any date:** 14-19x the year's guide against a 19x ten-year median returned +4% to +21% over two years
  (none cleared the hurdle, none beat SPY), through the 2011 sell-off (a -27.6% drawdown on every 2010 entry). The same reading as
  2008: CHEAP against the own-multiple median was not cheap against what the next two years paid.
- **2011 split at the summer:** the entries to 2011-07-22 (14-16x) returned +12% to +27% and missed; those from the Q2 2011 print on
  (2011-07-27), through the sell-off and the cut to $5.85-5.95 (12-14x), returned +38% to +79% and held. 2012's CHEAP (13-15x on $6.31-6.43) held on every date,
  +47% to +88%.
- **2013's RICH was early and mostly wrong:** from 2013-05-10 the price passed the 15.7x median (16.3-20.9x) and the class turned RICH,
  but the stock kept rising: the 35 RICH dates returned +13% to +52% over two years, 32 beat SPY, and only 3 of the AVOID dates of
  late 2013 count as held. The XBULL signals (21 classes in 2013, RICH to FAIR or CHEAP) are the sensitivity that pointed the other way;
  the five-year window (70 classes, 2010 to May 2013, CHEAP to FAIR or RICH) would have flagged 2010 and early 2013 differently. Both are
  hypotheses to test elsewhere, never changes to this archive.
- **No guide reading mattered:** the dollar sales ranges, the margin points and bounds, the pension-inclusive 2011 ranges, the organic
  local-currency reading and the December 2013 dividend move no class; the calls rest on the window and the signals.
- **Scenario landing:** BASE 95, BULL 69, BEAR 45 of 209 (BEAR mostly the 2010 and early 2011 entries).
- **The kind held:** DURABLE then (no 10-K called the business cyclical), DURABLE in today's profile at risk 3 (the later PFAS
  litigation, which no 2010-2013 filing priced). Label only.
- One stock and four years: "a falling own-multiple median turns a re-rating into RICH early" is a hypothesis to test on other
  industrials over the same dates, not a rule.

# MMM 2014-2017 (hindsight)

Patterns seen in `outcome.json` for the 209 MMM weekly dates from 2014-01-03 to 2017-12-29, all 3M Company (NYSE: MMM). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time
build, validation outputs, README section and firewall result were committed and pushed (3a8814d9b, the README commit, d1bc14053), on
2026-11-30; the 2008-2013 outcomes and findings above were opened only then. Every date has its 6-month, 1-, 2- and 3-year horizons.
Total returns include the dividends ($0.855-$1.175 a quarter in the range). The hurdle and "Call held" are as above.
## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-12-26) | 51 | +25.5% | +6.5% to +34.1% | 4 | 48 | +11.4% | 3 |
| class FAIR, legacy tier WATCHLIST (2014-01-31 to 2014-01-31) | 1 | +23.7% | +23.7% to +23.7% | 0 | 1 | +20.8% | 1 |
| FY13E $6.70 (the Q3 2013 release's $6.65-6.75) (2014-01-03 to 2014-01-24) | 4 | +12.9% | +6.5% to +14.2% | 0 | 2 | +14.6% | 2 |
| FY14E $7.425 (the Q4 2013 release's $7.30-7.55) (2014-01-31 to 2014-04-17) | 12 | +28.2% | +22.4% to +31.7% | 0 | 12 | +16.1% | 1 |
| FY14E $7.425 (the Q1 2014 release's $7.30-7.55) (2014-04-25 to 2014-07-18) | 13 | +24.7% | +21.9% to +30.6% | 0 | 13 | +8.3% | 0 |
| FY14E $7.425 (the Q2 2014 release's $7.30-7.55) (2014-07-25 to 2014-10-17) | 13 | +30.8% | +26.1% to +34.1% | 4 | 13 | +12.4% | 0 |
| FY14E $7.45 (the Q3 2014 release's $7.40-7.50) (2014-10-24 to 2014-12-26) | 10 | +13.2% | +11.0% to +20.8% | 0 | 9 | +4.4% | 1 |
| latest print Q3 2013 (2014-01-03 to 2014-01-24) | 4 | +12.9% | +6.5% to +14.2% | 0 | 2 | +14.6% | 2 |
| latest print Q4 2013 (2014-01-31 to 2014-04-17) | 12 | +28.2% | +22.4% to +31.7% | 0 | 12 | +16.1% | 1 |
| latest print Q1 2014 (2014-04-25 to 2014-07-18) | 13 | +24.7% | +21.9% to +30.6% | 0 | 13 | +8.3% | 0 |
| latest print Q2 2014 (2014-07-25 to 2014-10-17) | 13 | +30.8% | +26.1% to +34.1% | 4 | 13 | +12.4% | 0 |
| latest print Q3 2014 (2014-10-24 to 2014-12-26) | 10 | +13.2% | +11.0% to +20.8% | 0 | 9 | +4.4% | 1 |
3y (52 dates with one): 27 of 52 cleared, 52 beat SPY; range +37.2% to +71.6%

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +39.8% | +10.6% to +68.5% | 31 | 45 | +18.0% | 8 |
| FY14E $7.45 (the Q3 2014 release's $7.40-7.50) (2015-01-02 to 2015-01-23) | 4 | +14.8% | +14.0% to +15.0% | 0 | 1 | +4.7% | 3 |
| FY15E $8.15 (the Q4 2014 release's $8.00-8.30) (2015-01-28 to 2015-04-17) | 12 | +20.2% | +10.6% to +23.1% | 0 | 7 | +5.5% | 5 |
| FY15E $7.95 (the Q1 2015 release's $7.80-8.10) (2015-04-24 to 2015-07-17) | 13 | +36.8% | +26.3% to +41.5% | 7 | 13 | +14.6% | 0 |
| FY15E $7.90 (the Q2 2015 release's $7.80-8.00) (2015-07-24 to 2015-08-21) | 5 | +45.8% | +37.8% to +49.5% | 5 | 5 | +25.3% | 0 |
| FY15E $7.83 (the 8-K of 2015-08-26's $7.73-7.93) (2015-08-28 to 2015-10-16) | 8 | +54.7% | +46.6% to +59.5% | 8 | 8 | +33.7% | 0 |
| FY15E $7.755 (the Q3 2015 release's $7.73-7.78) (2015-10-23 to 2015-12-11) | 8 | +52.7% | +48.0% to +60.5% | 8 | 8 | +26.3% | 0 |
| FY15E $7.55 (the 8-K of 2015-12-15's $7.55) (2015-12-18 to 2015-12-31) | 3 | +62.3% | +61.3% to +68.5% | 3 | 3 | +36.3% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | +14.8% | +14.0% to +15.0% | 0 | 1 | +4.7% | 3 |
| latest print Q4 2014 (2015-01-28 to 2015-04-17) | 12 | +20.2% | +10.6% to +23.1% | 0 | 7 | +5.5% | 5 |
| latest print Q1 2015 (2015-04-24 to 2015-07-17) | 13 | +36.8% | +26.3% to +41.5% | 7 | 13 | +14.6% | 0 |
| latest print Q2 2015 (2015-07-24 to 2015-10-16) | 13 | +50.5% | +37.8% to +59.5% | 13 | 13 | +30.4% | 0 |
| latest print Q3 2015 (2015-10-23 to 2015-12-31) | 11 | +53.9% | +48.0% to +68.5% | 11 | 11 | +26.9% | 0 |
3y (53 dates with one): 12 of 53 cleared, 37 beat SPY; range +27.8% to +65.8%

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +25.2% | +8.5% to +84.0% | 16 | 16 | +30.0% | 36 |
| FY15E $7.55 (the 8-K of 2015-12-15's $7.55) (2016-01-08 to 2016-01-22) | 3 | +82.9% | +77.2% to +83.8% | 3 | 3 | +49.6% | 0 |
| FY16E $8.275 (the Q4 2015 release's $8.10-8.45) (2016-01-27 to 2016-03-24) | 9 | +54.9% | +36.7% to +84.0% | 9 | 9 | +35.5% | 0 |
| FY16E $8.275 (the 8-K of 2016-03-29's $8.10-8.45) (2016-04-01 to 2016-04-22) | 4 | +34.7% | +33.0% to +36.6% | 4 | 4 | +30.4% | 0 |
| FY16E $8.275 (the Q1 2016 release's $8.10-8.45) (2016-04-27 to 2016-07-22) | 13 | +23.6% | +16.2% to +28.3% | 0 | 0 | +30.3% | 13 |
| FY16E $8.225 (the Q2 2016 release's $8.15-8.30) (2016-07-27 to 2016-10-21) | 13 | +22.2% | +17.4% to +30.2% | 0 | 0 | +23.5% | 13 |
| FY16E $8.175 (the Q3 2016 release's $8.15-8.20) (2016-10-26 to 2016-12-30) | 10 | +19.3% | +8.5% to +26.5% | 0 | 0 | +24.0% | 10 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +82.9% | +77.2% to +83.8% | 3 | 3 | +49.6% | 0 |
| latest print Q4 2015 (2016-01-27 to 2016-04-22) | 13 | +49.8% | +33.0% to +84.0% | 13 | 13 | +33.6% | 0 |
| latest print Q1 2016 (2016-04-27 to 2016-07-22) | 13 | +23.6% | +16.2% to +28.3% | 0 | 0 | +30.3% | 13 |
| latest print Q2 2016 (2016-07-27 to 2016-10-21) | 13 | +22.2% | +17.4% to +30.2% | 0 | 0 | +23.5% | 13 |
| latest print Q3 2016 (2016-10-26 to 2016-12-30) | 10 | +19.3% | +8.5% to +26.5% | 0 | 0 | +24.0% | 10 |
3y (52 dates with one): 0 of 52 cleared, 3 beat SPY; range -4.3% to +48.3%

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | -13.1% | -25.5% to +20.8% | 0 | 0 | -5.1% | 52 |
| FY16E $8.175 (the Q3 2016 release's $8.15-8.20) (2017-01-06 to 2017-01-20) | 3 | +14.1% | +13.0% to +15.4% | 0 | 0 | +18.1% | 3 |
| FY17E $8.625 (the Q4 2016 release's $8.45-8.80) (2017-01-25 to 2017-04-21) | 13 | +17.3% | +10.5% to +20.8% | 0 | 0 | +7.3% | 13 |
| FY17E $8.875 (the Q1 2017 release's $8.70-9.05) (2017-04-26 to 2017-07-21) | 13 | -12.8% | -17.6% to +3.6% | 0 | 0 | -3.7% | 13 |
| FY17E $8.925 (the Q2 2017 release's $8.80-9.05) (2017-07-26 to 2017-10-20) | 13 | -15.5% | -23.0% to -7.2% | 0 | 0 | -7.5% | 13 |
| FY17E $9.05 (the Q3 2017 release's $9.00-9.10) (2017-10-25 to 2017-12-29) | 10 | -22.0% | -25.5% to -19.1% | 0 | 0 | -22.5% | 10 |
| latest print Q3 2016 (2017-01-06 to 2017-01-20) | 3 | +14.1% | +13.0% to +15.4% | 0 | 0 | +18.1% | 3 |
| latest print Q4 2016 (2017-01-25 to 2017-04-21) | 13 | +17.3% | +10.5% to +20.8% | 0 | 0 | +7.3% | 13 |
| latest print Q1 2017 (2017-04-26 to 2017-07-21) | 13 | -12.8% | -17.6% to +3.6% | 0 | 0 | -3.7% | 13 |
| latest print Q2 2017 (2017-07-26 to 2017-10-20) | 13 | -15.5% | -23.0% to -7.2% | 0 | 0 | -7.5% | 13 |
| latest print Q3 2017 (2017-10-25 to 2017-12-29) | 10 | -22.0% | -25.5% to -19.1% | 0 | 0 | -22.5% | 10 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -22.2% to +11.0%

## What the labels suggest for 2014-2017 (hypotheses only)

- **The calls held on 100 of 209 dates:** RICH on 3 of 51 in 2014, 8 of 53 in 2015, 36 of 52 in 2016 and all 52 of 2017; FAIR on its
  1 date (2014-01-31). The class was RICH on every date but one, so the score is the stock's path: it kept re-rating through 2014-2015
  and early 2016 and then fell back from its 2017-2018 highs.
- **2014-2015's RICH was wrong:** 17-22x the year's guide against a 15.7x ten-year median returned +7% to +69% over two years and beat SPY
  on 94 of 105 dates; the entries of 2015-07-24 to 2016-04-22 (18-21x, the 71st-94th percentile, BASE +1-4%) returned +38% to +84% and
  all cleared the hurdle. The same reading as 2013: a median built on 2004-2013's lower multiples turns a durable re-rating into
  RICH early.
- **The call came right from the Q1 2016 print:** the entries from 2016-04-27 (20-22x, the 86th-99th percentile) returned +8% to +30%
  (none cleared the hurdle or beat SPY), and every 2017 entry (20-27x; the 98th-100th percentile from April) returned -26% to +21%, the
  late-2017 ones -19% to -26% with a -42% drawdown. The percentile alone did not separate right from wrong (2014-2015 also reached the
  100th); the absolute multiple above about 20x and the earnings path that followed did.
- **No guide or EPS reading mattered:** the restructuring, the December 2015 point, the divestiture gains, the organic local-currency
  ranges and the dividend 8-K move no class; only the five-year window and the signals at BEAR or XBULL move one date each. The calls
  rest on the price against the window's median.
- **Scenario landing:** XBULL 138, BULL 38, BASE 33 of 209: the realized returns ran above the BASE the guides implied on most dates
  to 2016, and the 2017 entries landed at BASE.
- **The kind held:** DURABLE then (no 10-K called the business cyclical), DURABLE in today's profile at risk 3 (the later PFAS
  litigation, which no 2014-2017 filing priced). Label only.
- One stock and four years: "RICH against the own-multiple median holds only once the multiple is well above its decade's range" is a hypothesis to test on other
  industrials over the same dates, not a rule.

# MMM 2018-2021 (hindsight)

Patterns seen in `outcome.json` for the 209 MMM weekly dates from 2018-01-05 to 2021-12-31, all 3M Company (NYSE: MMM). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time
build, validation outputs, README section and firewall result were committed and pushed (b4ee0ac98, 78aa9b22a, 0716e3bcd,
7a67b09ed), on 2026-11-30; the 2008-2017 outcomes and findings above were opened only then. Every date has its 6-month, 1-, 2- and 3-year
horizons (the 3-year ones of late 2021 end in late 2024, after the 2024 health care spin-off: outcome.json's prices are Yahoo's adjusted
series, so they carry the distribution). Total returns include the dividends ($1.36-$1.48 a quarter in the range). The hurdle and "Call
held" are as above.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 50 | -17.5% | -40.0% to -1.6% | 0 | 0 | -21.8% | 50 |
| class RICH, legacy tier WATCHLIST (2018-10-24 to 2018-12-21) | 2 | +1.9% | -1.7% to +1.9% | 0 | 0 | -13.1% | 2 |
| FY17E $9.05 (the Q3 2017 release's $9.00-9.10) (2018-01-05 to 2018-01-19) | 3 | -21.6% | -22.4% to -21.2% | 0 | 0 | -26.6% | 3 |
| FY18E $10.45 (the Q4 2017 release's $10.20-10.70) (2018-01-26 to 2018-04-20) | 13 | -28.8% | -40.0% to -23.9% | 0 | 0 | -24.2% | 13 |
| FY18E $10.375 (the Q1 2018 release's $10.20-10.55) (2018-04-25 to 2018-07-20) | 13 | -17.4% | -23.5% to -13.7% | 0 | 0 | -18.8% | 13 |
| FY18E $10.325 (the Q2 2018 release's $10.20-10.45) (2018-07-25 to 2018-10-19) | 13 | -16.0% | -21.9% to -9.1% | 0 | 0 | -23.2% | 13 |
| FY18E $9.95 (the Q3 2018 release's $9.90-10.00) (2018-10-24 to 2018-12-28) | 10 | -5.8% | -13.0% to +1.9% | 0 | 0 | -18.6% | 10 |
| latest print Q3 2017 (2018-01-05 to 2018-01-19) | 3 | -21.6% | -22.4% to -21.2% | 0 | 0 | -26.6% | 3 |
| latest print Q4 2017 (2018-01-26 to 2018-04-20) | 13 | -28.8% | -40.0% to -23.9% | 0 | 0 | -24.2% | 13 |
| latest print Q1 2018 (2018-04-25 to 2018-07-20) | 13 | -17.4% | -23.5% to -13.7% | 0 | 0 | -18.8% | 13 |
| latest print Q2 2018 (2018-07-25 to 2018-10-19) | 13 | -16.0% | -21.9% to -9.1% | 0 | 0 | -23.2% | 13 |
| latest print Q3 2018 (2018-10-24 to 2018-12-28) | 10 | -5.8% | -13.0% to +1.9% | 0 | 0 | -18.6% | 10 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -25.4% to +10.5%
1y range -24.2 4.1 excess 2y -56.4 -30.6
drawdown -46.5 -38.3

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-01-25) | 4 | -7.1% | -9.5% to -4.1% | 0 | 0 | -17.1% | 4 |
| class RICH, legacy tier WATCHLIST (2019-01-30 to 2019-04-26) | 10 | -3.9% | -10.3% to +10.2% | 0 | 0 | -22.5% | 10 |
| class RICH, legacy tier ACCUMULATE (2019-02-08 to 2019-12-27) | 12 | +10.8% | -3.7% to +24.5% | 0 | 0 | +7.0% | 12 |
| class RICH, legacy tier BUY (2019-05-17 to 2019-12-13) | 24 | +22.7% | +10.4% to +34.4% | 1 | 0 | +8.7% | 23 |
| class FAIR, legacy tier BUY (2019-08-23 to 2019-10-04) | 2 | +32.5% | +20.5% to +32.5% | 1 | 0 | +19.2% | 0 |
| FY18E $9.95 (the Q3 2018 release's $9.90-10.00) (2019-01-04 to 2019-01-25) | 4 | -7.1% | -9.5% to -4.1% | 0 | 0 | -17.1% | 4 |
| FY19E $10.675 (the Q4 2018 release's $10.45-10.90) (2019-01-30 to 2019-04-18) | 12 | -3.7% | -10.3% to -0.2% | 0 | 0 | -22.1% | 12 |
| FY19E $9.50 (the Q1 2019 release's $9.25-9.75) (2019-04-26 to 2019-07-19) | 13 | +23.0% | +10.2% to +34.4% | 1 | 0 | +2.9% | 12 |
| FY19E $9.50 (the Q2 2019 release's $9.25-9.75) (2019-07-26 to 2019-10-18) | 13 | +22.7% | +14.9% to +32.5% | 1 | 0 | +12.7% | 11 |
| FY19E $9.04 (the Q3 2019 release's $8.99-9.09) (2019-10-25 to 2019-12-27) | 10 | +11.6% | +5.2% to +16.9% | 0 | 0 | +9.8% | 10 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | -7.1% | -9.5% to -4.1% | 0 | 0 | -17.1% | 4 |
| latest print Q4 2018 (2019-01-30 to 2019-04-18) | 12 | -3.7% | -10.3% to -0.2% | 0 | 0 | -22.1% | 12 |
| latest print Q1 2019 (2019-04-26 to 2019-07-19) | 13 | +23.0% | +10.2% to +34.4% | 1 | 0 | +2.9% | 12 |
| latest print Q2 2019 (2019-07-26 to 2019-10-18) | 13 | +22.7% | +14.9% to +32.5% | 1 | 0 | +12.7% | 11 |
| latest print Q3 2019 (2019-10-25 to 2019-12-27) | 10 | +11.6% | +5.2% to +16.9% | 0 | 0 | +9.8% | 10 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -25.2% to +4.6%
1y range -36.1 10.8 excess 2y -58.6 -21.1
drawdown -46.3 -35.0

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2020-01-03 to 2020-12-31) | 19 | -14.9% | -24.6% to +6.2% | 0 | 0 | -3.7% | 19 |
| class RICH, legacy tier ACCUMULATE (2020-01-24 to 2020-03-06) | 6 | +4.6% | +1.6% to +8.1% | 0 | 0 | +17.3% | 6 |
| class CHEAP, legacy tier BUY (2020-02-28 to 2020-05-22) | 11 | +9.4% | +6.3% to +28.2% | 0 | 0 | +24.9% | 0 |
| class FAIR, legacy tier ACCUMULATE (2020-04-29 to 2020-10-28) | 8 | -8.7% | -12.7% to +3.1% | 0 | 0 | +8.3% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2020-06-26 to 2020-07-10) | 2 | -4.2% | -8.0% to -4.2% | 0 | 0 | +11.5% | 0 |
| class RICH, legacy tier AVOID (2020-09-18 to 2020-12-18) | 6 | -24.2% | -29.5% to -20.3% | 0 | 0 | -12.0% | 6 |
| class FAIR, legacy tier WATCHLIST (2020-11-06 to 2020-11-06) | 1 | -16.1% | -16.1% to -16.1% | 0 | 0 | -9.9% | 0 |
| FY19E $9.04 (the Q3 2019 release's $8.99-9.09) (2020-01-03 to 2020-01-24) | 4 | +5.1% | +3.6% to +6.2% | 0 | 0 | +5.2% | 4 |
| FY20E $9.525 (the Q4 2019 release's $9.30-9.75) (2020-01-29 to 2020-04-24) | 13 | +8.1% | +1.6% to +28.2% | 0 | 0 | +22.9% | 5 |
| FY20E $9.10 (FY19's, the outlook withdrawn) (2020-04-29 to 2020-12-31) | 36 | -12.7% | -29.5% to +16.2% | 0 | 0 | -3.6% | 22 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +5.1% | +3.6% to +6.2% | 0 | 0 | +5.2% | 4 |
| latest print Q4 2019 (2020-01-29 to 2020-04-24) | 13 | +8.1% | +1.6% to +28.2% | 0 | 0 | +22.9% | 5 |
| latest print Q1 2020 (2020-04-29 to 2020-07-24) | 13 | -4.2% | -11.2% to +16.2% | 0 | 0 | +11.4% | 1 |
| latest print Q2 2020 (2020-07-29 to 2020-10-23) | 13 | -19.5% | -29.5% to +0.6% | 0 | 0 | -4.5% | 13 |
| latest print Q3 2020 (2020-10-28 to 2020-12-31) | 10 | -19.8% | -24.6% to -12.7% | 0 | 0 | -17.1% | 8 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -39.1% to -2.2%
1y range -5.5 55.8 excess 2y -71.0 -26.5
drawdown -48.1 -26.8

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2021-01-08 to 2021-03-05) | 4 | -16.8% | -31.9% to -14.6% | 0 | 0 | -17.2% | 4 |
| class RICH, legacy tier AVOID (2021-01-27 to 2021-07-23) | 21 | -42.4% | -46.4% to -31.9% | 0 | 0 | -39.3% | 21 |
| class FAIR, legacy tier WATCHLIST (2021-02-05 to 2021-09-03) | 10 | -37.6% | -43.1% to -27.7% | 0 | 0 | -42.1% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2021-09-10 to 2021-12-31) | 13 | -38.5% | -45.5% to -31.7% | 0 | 0 | -40.1% | 0 |
| class FAIR, legacy tier ACCUMULATE (2021-11-05 to 2021-11-19) | 3 | -41.8% | -43.0% to -40.1% | 0 | 0 | -41.1% | 0 |
| class CHEAP, legacy tier BUY (2021-12-03 to 2021-12-03) | 1 | -35.2% | -35.2% to -35.2% | 0 | 0 | -39.4% | 0 |
| FY20E $9.10 (FY19's, the outlook withdrawn) (2021-01-08 to 2021-01-22) | 3 | -16.8% | -21.6% to -14.6% | 0 | 0 | -17.2% | 3 |
| FY21E $9.45 (the Q4 2020 release's $9.20-9.70) (2021-01-27 to 2021-04-23) | 13 | -37.3% | -42.7% to -27.7% | 0 | 0 | -29.5% | 9 |
| FY21E $9.45 (the Q1 2021 release's $9.20-9.70) (2021-04-28 to 2021-07-23) | 13 | -44.0% | -46.4% to -39.2% | 0 | 0 | -40.7% | 13 |
| FY21E $9.90 (the Q2 2021 release's $9.70-10.10) (2021-07-28 to 2021-10-22) | 13 | -40.7% | -45.5% to -36.0% | 0 | 0 | -40.2% | 0 |
| FY21E $9.80 (the Q3 2021 release's $9.70-9.90) (2021-10-27 to 2021-12-31) | 10 | -35.2% | -44.2% to -31.7% | 0 | 0 | -40.9% | 0 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | -16.8% | -21.6% to -14.6% | 0 | 0 | -17.2% | 3 |
| latest print Q4 2020 (2021-01-27 to 2021-04-23) | 13 | -37.3% | -42.7% to -27.7% | 0 | 0 | -29.5% | 9 |
| latest print Q1 2021 (2021-04-28 to 2021-07-23) | 13 | -44.0% | -46.4% to -39.2% | 0 | 0 | -40.7% | 13 |
| latest print Q2 2021 (2021-07-28 to 2021-10-22) | 13 | -40.7% | -45.5% to -36.0% | 0 | 0 | -40.2% | 0 |
| latest print Q3 2021 (2021-10-27 to 2021-12-31) | 10 | -35.2% | -44.2% to -31.7% | 0 | 0 | -40.9% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -39.0% to +2.2%
1y range -35.9 11.6 excess 2y -49.8 -21.8
drawdown -54.7 -48.1

## What the labels suggest for 2018-2021 (hypotheses only)

- **No date beat SPY over two years** (0 of 209; median excess -38%), and two cleared the hurdle (one RICH, one FAIR, both 2019). The window runs into 3M's 2019-2023
  decline (the slowdown of 2019, then the earplug and PFAS litigation that no 2018-2021 filing priced as a charge of that size), so the
  stock lost against the market from every entry.
- **RICH held on 157 of 158 dates:** median 2-year return -14.1% (2018's 52 dates +1.9% to -40.0%). 2018's RICH, at 18.5-27.4x against a
  16-18x median, was the best-founded call of the range: all but two entries lost (median -17.5% for the 50 AVOID dates, the average price a year later 22% under the
  entry). The RICH calls of 2019 returned -10% to +34% on their 2-year mark (+10% to +34% from May) but trailed SPY, so they "held" only against the benchmark.
- **CHEAP and FAIR failed on all 51 dates:** CHEAP in 2020 returned -8% to +28% (+6% to +28% for the crash entries) (+23.5% median to the next year's average
  price) but trailed SPY's rebound; CHEAP and FAIR in late 2021 (17.6-18.6x, the 23rd-37th percentile of a 19.4x median, on an 8-9%
  guide) returned -24% to -46%. A multiple under the decade's median was no floor once the earnings themselves were about to fall; the
  class reads the price against the past multiple, not the coming EPS.
- **The withdrawal and the BASE fallback:** after 2020-04-28 FY19's $9.10 stood and BASE followed the latest quarter (+5.1% with Acelity,
  then -9.2%, +5.7%), so the class swung between CHEAP, FAIR and RICH from week to week; on those 36 dates the order was right (CHEAP's 5 a median
  +6.3%, FAIR's 9 -10.4%, RICH's 22 -20.1%), though none beat SPY.
- **The EPS readings mattered little:** GAAP throughout moves 33 classes, every other EPS or guide reading 7 or fewer; the five-year
  window (99) and the signals (110 at XBULL) are the large calls, as in 2008-2013.
- **Scenario landing:** BASE 114, BEAR 95 of 209: the realized path ran at or below BASE, BEAR on 95 dates (all 52 of 2021, 28 of 2020, 13 of 2018, 2 of
  2019).
- **The kind:** DURABLE then (no 10-K called the business cyclical), DURABLE in today's profile at risk 3 (the PFAS litigation). Label
  only; the 2018-2021 filings carried the litigation as listed charges the company excluded from its adjusted EPS.
- One stock and four years: "a multiple under the own decade's median is no buy signal when the market is pricing an earnings decline
  the guides do not show" is a hypothesis to test on other industrials over the same dates, not a rule.
