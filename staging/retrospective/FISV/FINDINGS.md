# FISV 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "FISV"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/FISV.json`, `retro/build_fisv.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/fisv/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`: CHEAP should clear the hurdle or beat SPY, RICH should not).

## What happened, in one paragraph

The stock (as traded) went from $53.42 (2008-01-04) to $30.70 (2009-03-06) and $48.48 by the end of 2009. Every one of the 105 dates was
CHEAP and BUY, and the call held on 91. The 52 dates of 2008 all beat SPY over two years (+4.9 to +44.9 points of excess return), but only
the 12 from 2008-10-10 to 2008-12-26, bought near the low, cleared the 15%/yr hurdle; the January to September 2008 dates returned -12.1%
to +6.5% over two years. In 2009, 27 of 53 dates cleared the hurdle (all 17 from January to April 2009 and 10 of 13 after the Q1 2009
print), while the 13 dates after the Q2 2009 print (2009-07-31 to 2009-10-23), bought after the rebound to $46-48, returned +2.5% to
+27.3% and beat SPY on only 2. Over three years 51 of 105 dates cleared the hurdle and 95 beat SPY. Scenario landings: BASE 70, BEAR 35
(the 35 dates from 2008-01-04 to 2008-08-29: every date to the end of August 2008 landed at BEAR).

## Observations (hypotheses)

1. **CHEAP on a GAAP anchor was right relative to the market, not in absolute terms, until the price fell.** At 18-22x FY07's GAAP $2.42
   (the 23rd-35th percentile of a 22-26x decade) the 2008 calls beat SPY on every date, but the stock fell with the market first: the
   absolute hurdle was cleared only where the price had already dropped to 11-15x (the 0-5th percentile). A rule that required the
   multiple's percentile, not only the composite, before calling an absolute BUY would have kept the hurdle-clearing dates and dropped
   most of the losing ones; untested on other tickers.
2. **The class did not see the 2009 rebound.** From the Q2 2009 print the price was back at 22x FY08's $2.12-2.20, near the window's
   median (the 36th-48th percentile), yet the composite kept CHEAP on every date: the class rested on the EPP floor and the
   conservative case, not on the multiple. The 13 dates after the Q2 2009 print were the year's weakest (2 beat SPY, none cleared the hurdle).
3. **The adjusted earnings were the market's anchor.** Fiserv guided and the market quoted adjusted EPS ($3.29 for 2008, $3.66 for
   2009, about 40-55% above GAAP); against them the 2009 low was 8-9x. The GAAP reading (forced by the recurring amortization rule) made
   the stock look less cheap than the market thought it was, which in this case erred on the side of caution; reading the adjusted
   ranges as guides moved no class here, so the call did not depend on it.
4. **The revenue signals were noise from the dispositions.** Revenue growth sat at BEAR from the Q4 2008 print and processing and services
   growth at BEAR through 2009 because the Insurance deconsolidation and the CheckFree anniversary ran through the reported figures, while
   the operating margin change sat at XBULL; the company's internal growth (+1% to -4%) told the truer story of a slow but recurring base.
   The signals at BEAR moved 58 classes to RICH or FAIR, mostly dates that went on to beat SPY.
5. Profile drift: the 2026 profile files Fiserv TURNAROUND (risk 3, the merchant business) against DURABLE (risk 2) here, on the 10-Ks'
   own 2006-2008 words; no theme involved (OFFSHORE stayed a watch-list label).

## Tables

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -0.3% | -12.1% to +87.4% | 12 | 52 | -4.1% | 52 |
| FY07E $2.78 (EPS guide) (2008-01-04 to 2008-02-01) | 5 | -6.0% | -12.1% to -2.9% | 0 | 5 | -15.8% | 5 |
| FY08E $2.42 (last full year, FY07) (2008-02-08 to 2008-12-26) | 47 | +1.5% | -10.9% to +87.4% | 12 | 47 | -3.4% | 47 |
| latest print Q3 2007 (2008-01-04 to 2008-02-01) | 5 | -6.0% | -12.1% to -2.9% | 0 | 5 | -15.8% | 5 |
| latest print Q4 2007 (2008-02-08 to 2008-04-25) | 12 | -0.5% | -10.9% to +6.5% | 0 | 12 | -9.7% | 12 |
| latest print Q1 2008 (2008-05-02 to 2008-07-25) | 13 | -5.3% | -9.2% to +2.5% | 0 | 13 | -3.2% | 13 |
| latest print Q2 2008 (2008-07-31 to 2008-10-24) | 13 | +4.8% | -5.1% to +86.1% | 3 | 13 | -3.2% | 13 |
| latest print Q3 2008 (2008-10-30 to 2008-12-26) | 9 | +68.4% | +65.2% to +87.4% | 9 | 9 | +51.0% | 9 |
3y (52 dates with one): 12 of 52 cleared, 50 beat SPY; range -4.6% to +97.0%
1y range -39.0 62.5 excess 2y 4.9 44.9
drawdown -46.7 -23.3

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +33.5% | +2.5% to +100.2% | 27 | 31 | +26.2% | 39 |
| FY08E $2.42 (last full year, FY07) (2009-01-02 to 2009-01-30) | 5 | +84.8% | +53.3% to +96.6% | 5 | 5 | +54.2% | 5 |
| FY09E $2.12 (last full year, FY08) (2009-02-05 to 2009-10-23) | 38 | +41.4% | +2.5% to +100.2% | 22 | 16 | +27.9% | 24 |
| FY09E $2.2 (last full year, FY08) (2009-10-29 to 2009-12-31) | 10 | +21.6% | +16.9% to +30.3% | 0 | 10 | +25.7% | 10 |
| latest print Q3 2008 (2009-01-02 to 2009-01-30) | 5 | +84.8% | +53.3% to +96.6% | 5 | 5 | +54.2% | 5 |
| latest print Q4 2008 (2009-02-05 to 2009-04-24) | 12 | +76.0% | +69.9% to +100.2% | 12 | 12 | +51.6% | 12 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +41.4% | +26.1% to +55.0% | 10 | 2 | +27.9% | 10 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +10.2% | +2.5% to +27.3% | 0 | 2 | +22.2% | 2 |
| latest print Q3 2009 (2009-10-29 to 2009-12-31) | 10 | +21.6% | +16.9% to +30.3% | 0 | 10 | +25.7% | 10 |
3y (53 dates with one): 39 of 53 cleared, 45 beat SPY; range +40.4% to +115.3%
1y range -4.8 62.0 excess 2y -16.6 36.8
drawdown -24.1 -17.2
landing {'BEAR': 35, 'BASE': 70}
no 2-year horizon yet: 0 [] []

# FISV 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models of 2010-2013 were built, validated, controlled, firewalled,
committed and pushed (retro/README.md, "FISV 2010-2013"). Hypotheses only; none may feed `retro/facts/FISV.json`,
`retro/build_fisv.py`, the engine or any rule of any ticker. Tables: `python3 retro/generators/fisv/findings_tables.py
2010,2011,2012,2013`.

## What happened, in one paragraph

The stock (as traded) went from $48.65 (2010-01-08) to $75 (October 2012) and $105 (October 2013), $59.05 on 2013-12-31 after the
two-for-one split ($118 on the old basis). Every one of the 209 dates' two-year return was positive (+20% to +103%), 197 cleared the
15%/yr hurdle and 208 beat SPY; every date's three-year return cleared the hurdle. So the 100 CHEAP calls held (all of 2010, 38 of
2011, 6 of 2012, the 4 of February 2013, plus 1 FAIR date) and the 109 FAIR and RICH calls of mid-2011 to 2013 all failed: 101 of 209
held. The scenarios landed at BASE 79, BULL 43, XBULL 87 (no BEAR).

## Observations (hypotheses)

- **The RICH calls failed as GAAP EPS lagged the business.** From 2012 the class rests on the last full year's GAAP EPS ($3.40, then
  $4.34) while the company's adjusted ranges (amortization removed) were $5.04-6.07; with those ranges as guides 70 RICH and 31 FAIR
  dates would have been CHEAP (the batch's sensitivity). For an acquirer whose after-tax amortization is about a fifth of GAAP EPS (FY2009 $0.58 of $3.04), the rollover rule
  on GAAP EPS reads a re-rating as richness. A hypothesis for the live model (test on other serial acquirers), not a rule change here.
- **The window's median fell as the 2000-2003 multiples left it** (22.3x to 19.1x), which turned the same 18-20x price into FAIR or
  RICH; the stock then re-rated well above it. A shrinking own-history median under a steady compounder is the second lever.
- **The signals did not separate outcomes** (every date's return was strong whatever the dashboard read; at their XBULL values 71
  classes would have moved toward CHEAP).
- **The split dates** (three, 27x FY12's $2.17) behave like the dates before them (RICH, +57-59% over two years): the on_basis encoding
  changes no multiple.

## Tables

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +36.8% | +20.0% to +59.7% | 45 | 51 | +22.5% | 52 |
| FY09E $2.2 (last full year, FY08) (2010-01-08 to 2010-01-29) | 4 | +36.8% | +20.0% to +40.0% | 2 | 4 | +29.4% | 4 |
| FY10E $3.04 (last full year, FY09) (2010-02-04 to 2010-12-31) | 48 | +36.8% | +27.6% to +59.7% | 43 | 47 | +22.0% | 48 |
| latest print Q3 2009 (2010-01-08 to 2010-01-29) | 4 | +36.8% | +20.0% to +40.0% | 2 | 4 | +29.4% | 4 |
| latest print Q4 2009 (2010-02-04 to 2010-04-23) | 12 | +36.0% | +27.6% to +44.2% | 10 | 12 | +19.2% | 12 |
| latest print Q1 2010 (2010-04-30 to 2010-07-23) | 13 | +43.9% | +31.4% to +59.7% | 12 | 13 | +28.9% | 13 |
| latest print Q2 2010 (2010-07-29 to 2010-10-22) | 13 | +36.8% | +34.1% to +47.1% | 13 | 12 | +22.0% | 13 |
| latest print Q3 2010 (2010-10-28 to 2010-12-31) | 10 | +34.1% | +30.6% to +39.0% | 8 | 10 | +20.5% | 10 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +63.2% to +106.4%
1y range -9.9 40.2 excess 2y -0.3 25.7
drawdown -24.1 -24.1

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 38 | +77.1% | +26.3% to +103.2% | 33 | 38 | +43.8% | 38 |
| class FAIR, legacy tier BUY (2011-05-13 to 2011-07-15) | 3 | +44.2% | +43.6% to +48.7% | 3 | 3 | +28.7% | 1 |
| class RICH, legacy tier BUY (2011-05-20 to 2011-10-28) | 11 | +42.9% | +36.9% to +80.2% | 11 | 11 | +25.9% | 0 |
| FY10E $3.04 (last full year, FY09) (2011-01-07 to 2011-01-28) | 4 | +33.9% | +31.1% to +36.6% | 2 | 4 | +17.0% | 4 |
| FY11E $3.34 (last full year, FY10) (2011-02-04 to 2011-12-30) | 48 | +48.7% | +26.3% to +103.2% | 45 | 48 | +30.5% | 35 |
| latest print Q3 2010 (2011-01-07 to 2011-01-28) | 4 | +33.9% | +31.1% to +36.6% | 2 | 4 | +17.0% | 4 |
| latest print Q4 2010 (2011-02-04 to 2011-04-21) | 12 | +37.0% | +26.3% to +41.7% | 9 | 12 | +19.1% | 12 |
| latest print Q1 2011 (2011-04-29 to 2011-07-22) | 13 | +40.8% | +36.9% to +48.7% | 13 | 13 | +24.6% | 4 |
| latest print Q2 2011 (2011-07-28 to 2011-10-28) | 14 | +84.5% | +51.1% to +103.2% | 14 | 14 | +55.5% | 10 |
| latest print Q3 2011 (2011-11-03 to 2011-12-30) | 9 | +93.7% | +79.9% to +102.3% | 9 | 9 | +58.3% | 9 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +78.1% to +160.5%
1y range -1.8 49.4 excess 2y 5.0 49.1
drawdown -24.1 -8.7

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-02-10) | 3 | +88.8% | +70.6% to +99.0% | 3 | 3 | +56.2% | 3 |
| class RICH, legacy tier BUY (2012-01-20 to 2012-01-27) | 2 | +82.8% | +77.3% to +82.8% | 2 | 2 | +52.5% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2012-02-03 to 2012-05-18) | 3 | +72.4% | +65.1% to +84.1% | 3 | 3 | +50.4% | 3 |
| class FAIR, legacy tier ACCUMULATE (2012-02-24 to 2012-06-01) | 9 | +73.0% | +60.7% to +83.3% | 9 | 9 | +49.5% | 0 |
| class FAIR, legacy tier WATCHLIST (2012-03-23 to 2012-10-12) | 16 | +75.7% | +58.2% to +81.3% | 16 | 16 | +57.9% | 0 |
| class RICH, legacy tier WATCHLIST (2012-06-15 to 2012-11-16) | 8 | +73.2% | +67.2% to +90.6% | 8 | 8 | +55.7% | 0 |
| class RICH, legacy tier AVOID (2012-09-21 to 2012-12-28) | 11 | +78.8% | +66.7% to +85.8% | 11 | 11 | +57.7% | 0 |
| FY11E $3.34 (last full year, FY10) (2012-01-06 to 2012-01-27) | 4 | +88.8% | +77.3% to +99.0% | 4 | 4 | +56.2% | 2 |
| FY12E $3.4 (last full year, FY11) (2012-02-03 to 2012-12-28) | 48 | +75.6% | +58.2% to +90.6% | 48 | 48 | +56.2% | 4 |
| latest print Q3 2011 (2012-01-06 to 2012-01-27) | 4 | +88.8% | +77.3% to +99.0% | 4 | 4 | +56.2% | 2 |
| latest print Q4 2011 (2012-02-03 to 2012-04-27) | 13 | +66.8% | +58.2% to +74.8% | 13 | 13 | +47.2% | 3 |
| latest print Q1 2012 (2012-05-03 to 2012-07-27) | 13 | +76.8% | +67.2% to +84.1% | 13 | 13 | +55.7% | 1 |
| latest print Q2 2012 (2012-08-01 to 2012-10-26) | 13 | +75.7% | +66.7% to +81.3% | 13 | 13 | +58.5% | 0 |
| latest print Q3 2012 (2012-11-01 to 2012-12-28) | 9 | +84.8% | +71.6% to +90.6% | 9 | 9 | +58.2% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +123.9% to +159.9%
1y range 20.0 49.3 excess 2y 18.1 51.2
drawdown -8.7 -7.9

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 28 | +74.7% | +57.4% to +84.3% | 28 | 28 | +52.3% | 0 |
| class CHEAP, legacy tier BUY (2013-02-07 to 2013-03-01) | 4 | +94.6% | +91.6% to +97.0% | 4 | 4 | +59.4% | 4 |
| class FAIR, legacy tier ACCUMULATE (2013-03-08 to 2013-04-05) | 3 | +83.0% | +81.2% to +87.7% | 3 | 3 | +54.2% | 0 |
| class RICH, legacy tier ACCUMULATE (2013-03-22 to 2013-06-28) | 11 | +83.9% | +77.3% to +97.2% | 11 | 11 | +59.1% | 0 |
| class RICH, legacy tier WATCHLIST (2013-04-26 to 2013-07-26) | 7 | +85.3% | +75.9% to +91.9% | 7 | 7 | +58.9% | 0 |
| FY12E $3.4 (last full year, FY11) (2013-01-04 to 2013-02-01) | 5 | +78.3% | +73.7% to +83.2% | 5 | 5 | +54.4% | 0 |
| FY13E $4.34 (last full year, FY12) (2013-02-07 to 2013-12-13) | 45 | +80.3% | +64.1% to +97.2% | 45 | 45 | +54.2% | 4 |
| FY13E $2.17 (last full year, FY12) (2013-12-20 to 2013-12-31) | 3 | +58.2% | +57.4% to +58.8% | 3 | 3 | +43.5% | 0 |
| latest print Q3 2012 (2013-01-04 to 2013-02-01) | 5 | +78.3% | +73.7% to +83.2% | 5 | 5 | +54.4% | 0 |
| latest print Q4 2012 (2013-02-07 to 2013-04-26) | 12 | +86.5% | +75.9% to +97.0% | 12 | 12 | +55.4% | 4 |
| latest print Q1 2013 (2013-05-02 to 2013-07-26) | 13 | +85.3% | +78.8% to +97.2% | 13 | 13 | +59.7% | 0 |
| latest print Q2 2013 (2013-08-01 to 2013-10-25) | 13 | +74.7% | +69.9% to +81.2% | 13 | 13 | +53.1% | 0 |
| latest print Q3 2013 (2013-10-31 to 2013-12-31) | 10 | +73.8% | +57.4% to +84.3% | 10 | 10 | +49.1% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +80.0% to +146.2%
1y range 20.0 43.8 excess 2y 29.8 61.7
drawdown -11.3 -7.9
landing {'BASE': 79, 'BULL': 43, 'XBULL': 87}

# FISV 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 208 models of 2014-2017 were built, validated, controlled, firewalled,
committed and pushed (retro/README.md, "FISV 2014-2017"). Hypotheses only; none may feed `retro/facts/FISV.json`,
`retro/build_fisv.py`, the engine or any rule of any ticker. Tables: `python3 retro/generators/fisv/findings_tables.py
2014,2015,2016,2017`.

## What happened, in one paragraph

The stock (as traded) rose from $58.30 (2014-01-10) to $131.13 (2017-12-29), with no drawdown deeper than about 16% inside any year.
Every one of the 208 dates' two-year total return was positive (+31% to +81%), 207 cleared the 15%/yr hurdle and 205 beat SPY; the
three-year return cleared the hurdle on 205 of 208. The models called RICH and AVOID on every date, so no call held (0 of 208), and
the scenarios landed at XBULL on every date: the price outran even the decade's best two-year EPS run.

## Observations (hypotheses)

- **The same failure as 2010-2013, now on every date.** The class rests on the last full year's GAAP EPS ($2.44, $2.99, $2.99, $4.15)
  while the company's adjusted ranges, which remove the recurring amortization of acquisition-related intangibles, ran 21-49% above the standing GAAP figure
  ($3.28-5.17). Against GAAP EPS the stock sat at 23-37x, the 87th-100th percentile of its own window; with the adjusted ranges as guides
  25 dates would have been CHEAP and 8 FAIR (the batch's one sensitive call). For a serial acquirer the GAAP rollover reads a steady
  re-rating as richness; a hypothesis for the live model (test on other acquirers whose GAAP EPS carries large amortization), not a rule
  change here.
- **The ten-year median stopped moving** (18.6-19.2x once the 2003-2007 multiples were the window's floor), so a compounder re-rating to
  25-37x stayed at the top of its own distribution for four years: an own-history median is a weak anchor for a business whose earnings
  quality improved (flat GAAP 2014-2015 while internal growth accelerated from 3% to 5%).
- **The signals were inert and the growth signals misleading:** revenue and processing and services growth sat at BEAR from 2015 against
  thresholds set by 1997-2006's acquisition-fuelled 13-28%, yet nothing moved a class (signals at BEAR or XBULL: 0 classes). The 1997-2006
  rule-T bands no longer describe this business's organic cadence.
- **BASE (8.5-10%/yr) was right in direction but the return came from the multiple and buybacks**, not from the guided organic growth
  (4-5%): roughly 4-5%/yr of BASE was the buyback.

## Tables


## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 51 | +65.8% | +42.8% to +81.2% | 51 | 51 | +52.4% | 0 |
| FY13E $2.17 (last full year, FY12) (2014-01-10 to 2014-01-31) | 4 | +62.2% | +50.1% to +68.7% | 4 | 4 | +51.4% | 0 |
| FY14E $2.44 (last full year, FY13) (2014-02-07 to 2014-12-26) | 47 | +68.5% | +42.8% to +81.2% | 47 | 47 | +52.9% | 0 |
| latest print Q3 2013 (2014-01-10 to 2014-01-31) | 4 | +62.2% | +50.1% to +68.7% | 4 | 4 | +51.4% | 0 |
| latest print Q4 2013 (2014-02-07 to 2014-04-25) | 12 | +73.3% | +64.3% to +81.2% | 12 | 12 | +55.4% | 0 |
| latest print Q1 2014 (2014-05-01 to 2014-07-25) | 13 | +74.9% | +60.4% to +80.2% | 13 | 13 | +53.8% | 0 |
| latest print Q2 2014 (2014-07-31 to 2014-10-24) | 13 | +59.1% | +51.1% to +79.0% | 13 | 13 | +52.4% | 0 |
| latest print Q3 2014 (2014-10-30 to 2014-12-26) | 9 | +48.9% | +42.8% to +53.4% | 9 | 9 | +42.6% | 0 |
3y (51 dates with one): 51 of 51 cleared, 51 beat SPY; range +79.6% to +114.0%
1y range 23.6 46.5 excess 2y 32.5 68.2
drawdown -12.8 -11.3

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +45.3% | +32.6% to +56.4% | 53 | 53 | +31.8% | 0 |
| FY14E $2.44 (last full year, FY13) (2015-01-02 to 2015-01-30) | 5 | +50.0% | +46.7% to +51.0% | 5 | 5 | +41.3% | 0 |
| FY15E $2.99 (last full year, FY14) (2015-02-05 to 2015-12-31) | 48 | +44.8% | +32.6% to +56.4% | 48 | 48 | +31.4% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-01-30) | 5 | +50.0% | +46.7% to +51.0% | 5 | 5 | +41.3% | 0 |
| latest print Q4 2014 (2015-02-05 to 2015-05-01) | 13 | +47.3% | +38.4% to +52.3% | 13 | 13 | +34.1% | 0 |
| latest print Q1 2015 (2015-05-07 to 2015-07-24) | 12 | +49.3% | +42.2% to +56.4% | 12 | 12 | +33.1% | 0 |
| latest print Q2 2015 (2015-07-31 to 2015-10-23) | 13 | +42.3% | +33.7% to +46.2% | 13 | 13 | +30.0% | 0 |
| latest print Q3 2015 (2015-10-29 to 2015-12-31) | 10 | +38.5% | +32.6% to +44.7% | 10 | 10 | +25.6% | 0 |
3y (53 dates with one): 52 of 53 cleared, 53 beat SPY; range +48.3% to +96.5%
1y range 1.7 32.4 excess 2y 3.7 37.4
drawdown -12.8 -12.8

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +46.5% | +31.3% to +65.6% | 51 | 49 | +33.6% | 0 |
| FY15E $2.99 (last full year, FY14) (2016-01-08 to 2016-01-29) | 4 | +54.1% | +51.3% to +57.1% | 4 | 2 | +39.5% | 0 |
| FY16E $2.99 (last full year, FY15) (2016-02-04 to 2016-12-30) | 48 | +46.3% | +31.3% to +65.6% | 47 | 47 | +32.8% | 0 |
| latest print Q3 2015 (2016-01-08 to 2016-01-29) | 4 | +54.1% | +51.3% to +57.1% | 4 | 2 | +39.5% | 0 |
| latest print Q4 2015 (2016-02-04 to 2016-04-29) | 13 | +46.1% | +38.0% to +51.0% | 13 | 12 | +29.4% | 0 |
| latest print Q1 2016 (2016-05-06 to 2016-07-29) | 13 | +40.0% | +35.9% to +46.5% | 13 | 13 | +25.2% | 0 |
| latest print Q2 2016 (2016-08-04 to 2016-10-21) | 12 | +58.4% | +44.4% to +65.6% | 12 | 12 | +40.7% | 0 |
| latest print Q3 2016 (2016-10-28 to 2016-12-30) | 10 | +53.1% | +31.3% to +59.6% | 9 | 10 | +41.7% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +55.9% to +121.1%
1y range 10.6 32.4 excess 2y -6.1 29.0
drawdown -16.2 -9.7

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +55.4% | +33.3% to +79.1% | 52 | 52 | +36.1% | 0 |
| FY16E $2.99 (last full year, FY15) (2017-01-06 to 2017-02-03) | 5 | +42.0% | +33.3% to +57.4% | 5 | 5 | +36.9% | 0 |
| FY17E $4.15 (last full year, FY16) (2017-02-10 to 2017-12-29) | 47 | +57.1% | +36.6% to +79.1% | 47 | 47 | +35.6% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-02-03) | 5 | +42.0% | +33.3% to +57.4% | 5 | 5 | +36.9% | 0 |
| latest print Q4 2016 (2017-02-10 to 2017-04-21) | 11 | +47.6% | +43.7% to +57.1% | 11 | 11 | +33.5% | 0 |
| latest print Q1 2017 (2017-04-28 to 2017-07-28) | 14 | +46.1% | +36.6% to +62.1% | 14 | 14 | +32.1% | 0 |
| latest print Q2 2017 (2017-08-03 to 2017-10-27) | 13 | +66.3% | +57.5% to +78.2% | 13 | 13 | +38.5% | 0 |
| latest print Q3 2017 (2017-11-02 to 2017-12-29) | 9 | +77.4% | +68.8% to +79.1% | 9 | 9 | +42.2% | 0 |
3y (52 dates with one): 50 of 52 cleared, 52 beat SPY; range +48.4% to +128.5%
1y range 8.8 32.0 excess 2y 15.7 55.4
drawdown -16.2 -16.2
