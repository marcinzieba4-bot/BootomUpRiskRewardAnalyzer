# NFLX retrospective findings (hindsight)

Patterns seen in `outcome.json` for the NFLX weekly dates: 105 from 2008-01-04 to 2009-12-31, all Netflix, Inc. (Nasdaq: NFLX). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's models. The batch was
scored only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed (62fbf1837,
63754f8b6, 310985f01, 1205dbb04), on 2026-11-30. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json`
(`profile_drift`: today DURABLE, risk 2, "Netflix: scaled streaming leader ...") was first seen there, after every model had been built,
validated and committed. Every date has its 6-month, 1-, 2- and 3-year horizons. No dividend. The 15%/yr hurdle is +32.2% over two years.
"Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should miss the hurdle and lag it, FAIR sits
between. Tables from `retro/generators/nflx/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2008-01-04 to 2008-04-18) | 7 | +110.4% | +94.4% to +132.1% | 7 | 7 | +41.5% | 0 |
| class FAIR, legacy tier BUY (2008-01-11 to 2008-03-07) | 3 | +116.4% | +109.2% to +127.4% | 3 | 3 | +55.2% | 0 |
| class CHEAP, legacy tier BUY (2008-01-18 to 2008-12-26) | 42 | +324.0% | +125.7% to +765.6% | 42 | 42 | +149.6% | 42 |
| FY07E $0.865 (the Q3 2007 release's $0.83-0.90) (2008-01-04 to 2008-01-18) | 3 | +127.4% | +117.3% to +133.2% | 3 | 3 | +91.1% | 1 |
| FY08E $1.18 (the Q4 2007 release's $1.12-1.24) (2008-01-25 to 2008-04-18) | 13 | +121.2% | +94.4% to +140.4% | 13 | 13 | +51.7% | 5 |
| FY08E $1.225 (the Q1 2008 release's $1.16-1.29) (2008-04-23 to 2008-07-18) | 13 | +266.1% | +196.5% to +341.2% | 13 | 13 | +92.3% | 13 |
| FY08E $1.25 (the Q2 2008 release's $1.19-1.31) (2008-07-25 to 2008-10-17) | 13 | +339.8% | +251.0% to +568.3% | 13 | 13 | +160.5% | 13 |
| FY08E $1.28 (the Q3 2008 release's $1.24-1.32) (2008-10-22 to 2008-12-26) | 10 | +669.0% | +548.6% to +765.6% | 10 | 10 | +353.1% | 10 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | +127.4% | +117.3% to +133.2% | 3 | 3 | +91.1% | 1 |
| latest print Q4 2007 (2008-01-25 to 2008-04-18) | 13 | +121.2% | +94.4% to +140.4% | 13 | 13 | +51.7% | 5 |
| latest print Q1 2008 (2008-04-23 to 2008-07-18) | 13 | +266.1% | +196.5% to +341.2% | 13 | 13 | +92.3% | 13 |
| latest print Q2 2008 (2008-07-25 to 2008-10-17) | 13 | +339.8% | +251.0% to +568.3% | 13 | 13 | +160.5% | 13 |
| latest print Q3 2008 (2008-10-22 to 2008-12-26) | 10 | +669.0% | +548.6% to +765.6% | 10 | 10 | +353.1% | 10 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +142.5% to +968.5%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-10-09) | 34 | +490.7% | +149.9% to +636.6% | 34 | 34 | +348.1% | 34 |
| class FAIR, legacy tier BUY (2009-03-20 to 2009-12-31) | 18 | +113.2% | +10.4% to +550.0% | 12 | 17 | +257.7% | 5 |
| class RICH, legacy tier BUY (2009-11-20 to 2009-11-20) | 1 | +30.2% | +30.2% to +30.2% | 0 | 1 | +242.6% | 0 |
| FY08E $1.28 (the Q3 2008 release's $1.24-1.32) (2009-01-02 to 2009-01-23) | 4 | +498.2% | +455.8% to +512.5% | 4 | 4 | +294.3% | 4 |
| FY09E $1.51 (the Q4 2008 release's $1.43-1.59) (2009-01-28 to 2009-04-17) | 12 | +479.7% | +382.3% to +540.0% | 12 | 12 | +257.7% | 8 |
| FY09E $1.64 (the Q1 2009 release's $1.56-1.72) (2009-04-24 to 2009-07-17) | 13 | +540.3% | +423.1% to +636.6% | 13 | 13 | +347.5% | 11 |
| FY09E $1.735 (the Q2 2009 release's $1.65-1.82) (2009-07-24 to 2009-10-16) | 13 | +378.1% | +136.9% to +555.4% | 13 | 13 | +366.0% | 11 |
| FY09E $1.86 (the Q3 2009 release's $1.82-1.90) (2009-10-23 to 2009-12-31) | 11 | +30.2% | +10.4% to +113.2% | 4 | 10 | +256.5% | 5 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +498.2% | +455.8% to +512.5% | 4 | 4 | +294.3% | 4 |
| latest print Q4 2008 (2009-01-28 to 2009-04-17) | 12 | +479.7% | +382.3% to +540.0% | 12 | 12 | +257.7% | 8 |
| latest print Q1 2009 (2009-04-24 to 2009-07-17) | 13 | +540.3% | +423.1% to +636.6% | 13 | 13 | +347.5% | 11 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +378.1% | +136.9% to +555.4% | 13 | 13 | +366.0% | 11 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +30.2% | +10.4% to +113.2% | 4 | 10 | +256.5% | 5 |
3y (53 dates with one): 35 of 53 cleared, 39 beat SPY; range +16.3% to +249.3%

## What the outcomes say (hypotheses only)

- **Every date of 2008 and all but the last weeks of 2009 more than cleared the hurdle.** The median 2-year total return is +324% for the
  2008 CHEAP dates and +491% for the 2009 CHEAP dates; even the 8 RICH dates returned +30% to +132% over two years. Scenario landing: XBULL
  on 83 of 105 dates, BULL 13, BASE 9; actual EPS growth ran past the history's best run (FY06-FY08, +36%/yr).
- **The CHEAP calls held on all 76 dates; the RICH and FAIR calls failed on most.** RICH held on 0 of 8, FAIR on 5 of 21. The calls rest on
  a window that starts on 2006-01-01 (FY2005 excluded by the mirror test, taking 2003-2004 with it), so RICH and FAIR meant "above the
  2006-2009 median of 24-29x". The sensitivity run (point in time) showed FY2005 kept or a gap moves 29 classes, 21 of them FAIR to CHEAP and
  7-8 RICH to CHEAP: the reading of the one distorted year decided most of the failed calls. Hypothesis for the live model: a window cut
  short by an exclusion rule leaves a growth stock's own-history percentiles too narrow to call it rich; test on other tickers whose window
  an excluded year shortens (CRM, MU) before acting.
- **The signals did not separate the dates.** Subscriber growth was at BEAR and subscriber acquisition cost at BULL on every print (rule T
  set on start-up years), so the proxy composite sat at 1.60-2.00 throughout and the class followed the multiple alone. Hypothesis: rule T
  over a start-up decade makes growth signals a constant; a later method version might set them on the years with positive earnings only.
  Not adopted here.
- **The weakest entries were the last ones.** From the Q3 2009 print (11 dates, $53-60) the 2-year return falls to +10% to +113% (4 cleared
  the hurdle); the 3-year return of the 2009 dates ranges +16% to +249%. The model's FAIR and RICH there (73rd-79th percentile) agree in
  direction with the weaker outcome, but the price kept rising for a year after them.
- The maximum drawdown within two years is -25% to -56% for the 2008 dates (the late-2008 market) and down to -79% for the 2009 dates
  (inside the 2-year window of late 2009 entries).

## 2010-2013 (209 dates): HINDSIGHT — hypotheses, never inputs

Written after the 2010-2013 build, validation outputs, README section ("NFLX 2010-2013") and firewall result were committed and
pushed, from `outcome.json` (`retro/generators/nflx/findings_tables.py 2010,2011,2012,2013`). Nothing here may feed a fact sheet, a
builder or a rule. Horizons run to 2015-12-31, so every date has a two-year horizon and most a three-year one.

| Class | Dates | Median 2-yr total return | Call held (2 yr) | Cleared the 15%/yr hurdle | Beat SPY |
|---|---|---|---|---|---|
| CHEAP | 64 | +385.1% | 64 | 64 | 64 |
| FAIR | 22 | +176.2% | 0 | 19 | 19 |
| RICH | 123 | -5.3% | 69 | 53 | 52 |
| (RICH to 2012-12-31) | 73 | -25.6% | 69 | | |
| (RICH from 2013-01-25) | 50 | +157.7% | 0 | 50 | 50 |

Legacy tiers: BUY 85 (median +300.3%, 84 cleared), ACCUMULATE 4 (-22.6%), WATCHLIST 9 (-27.9%), AVOID 111 (-2.6%, 51 cleared). The call
held on 133 of 209 dates.

By period:
- **2010** (FY10E guide midpoints): CHEAP on 8 dates of January-March (+96% median, all held); RICH and AVOID on 26 dates from 2010-05-28
  (-53.5% median, all held). The class turned with the price against a guide that rose less, and the 2011 collapse made the RICH calls good.
- **2011 to 2011-09-02** (FY10's $2.96 standing): RICH and AVOID on 35 dates, -14.6% median, 34 held.
- **2011-09-23 to 2012-12-28** (FY10's, then FY11's EPS standing): FAIR, then CHEAP on 56 dates; the CHEAP ones returned +275% to +740% over
  two years (every one held). The FAIR dates of late 2011 and early 2012 also returned +134% to +257%: a FAIR call "missed" upward.
- **2013** (FY12's $0.29 standing from 2013-01-25): RICH and AVOID on all 50 dates, and all 50 returned +107% to +250% over two years. The
  batch's one systematic miss.

Hypotheses (for the owner to test across tickers, never to fold back):
1. **The rollover anchor on a depressed year misprices a recovery.** With no fiscal-year guide, the last full year's GAAP EPS was the
   current year's, and FY2012's $0.29 (a year of international launch losses) put the multiple at 563-1,295x, so every 2013 date was RICH
   while the earnings were recovering. This is CRM's 2008-2013 hypothesis again (for small GAAP EPS, a P/E-percentile call is mostly a call
   on the next year's EPS level). A rule that used the latest guided quarters (Netflix gave a consolidated EPS range for each next
   quarter) would have read a higher run rate; that would be a new rule and a new method version, not a fix.
2. **The same anchor was right in 2010-2011.** FY10's $2.96 standing through 2011 kept the class RICH through the 2011 peak, and the drawdown
   made those calls hold. The rule's hit rate here depends on whether the anchor year is a peak or a trough, which the rule cannot see.
3. **The signals barely mattered.** They move 36 classes at BEAR and 16 at XBULL, none in 2013, and from 2012 three of five are n/r; the
   price against the anchor decided nearly every class.
4. **FAIR is a weak label for a stock this volatile:** 19 of 22 FAIR dates cleared the hurdle, none "held".

Not tested here: whether any pre-registered alternative anchor (quarterly guides annualized, a trailing four quarters) would have done
better across other tickers' depressed years. That is the owner's call and a new method version.

## NFLX 2014-2017 (HINDSIGHT: hypotheses, never inputs)

Written after the 2014-2017 build, validation outputs, README section ("NFLX 2014-2017") and firewall result were committed and pushed,
and after `retro_tool.py outcome` wrote the 209 outcomes. Nothing here may feed a fact sheet, a builder or a rule; a rule change would be
a new method version and a full re-run. The earlier sections of this file were not opened by the session that wrote this one.

**Headline: the RICH call failed on every date.** All 209 dates are RICH (legacy tier AVOID 158, WATCHLIST 35, ACCUMULATE 16); every one
returned +35% to +365% over two years, cleared the 15%/yr hurdle and beat SPY, and every 3-year return cleared it too (+99% to +419%).
The call held on 0 of 209 dates; the two-year price landed in BULL on 164 and in XBULL on 45. The maximum drawdown within two years was
-15% to -44% by date, so a holder was paid for sitting through it.

What the outcomes suggest (hypotheses only):
- **The anchor is the whole story.** With no fiscal-year guide the method prices Netflix on the last full year's GAAP EPS ($1.85, $4.32
  then $0.617 split-adjusted, $0.28, $0.43), years in which the company was deliberately spending its margin on international expansion and
  content ("run around break-even globally through 2016"). A trailing-earnings anchor of a business that says it is choosing break-even
  makes every date look 100-1,250x; the market priced revenue and member growth (+22% to +36% revenue, +21% to +33% members) instead.
- **The tiers ranked the outcomes, weakly.** ACCUMULATE (the 2017 dates with the 7% margin target as a guided step) had the best median
  (+149%) and AVOID dates in 2016 also did very well (+235%), so the tier is not a reliable ranking either; the margin-target step pointed
  the right way in 2017.
- **The one test that moved classes, a five-year window (67 dates to FAIR or CHEAP), would have been closer to right** on those dates,
  as would any rule that read the stated margin path rather than trailing GAAP EPS. Neither may be adopted from this file.
- **Profile drift:** DURABLE then and today (no change of kind).


### 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-12-26) | 52 | +65.1% | +34.8% to +158.5% | 52 | 52 | +72.1% | 0 |
| FY13E on FY12's $0.29 (no guide) (2014-01-03 to 2014-01-17) | 3 | +120.7% | +120.5% to +134.8% | 3 | 3 | +96.8% | 0 |
| FY14E on FY13's $1.85 (no guide) (2014-01-24 to 2014-12-26) | 49 | +61.8% | +34.8% to +158.5% | 49 | 49 | +69.7% | 0 |
| latest print Q3 2013 (2014-01-03 to 2014-01-17) | 3 | +120.7% | +120.5% to +134.8% | 3 | 3 | +96.8% | 0 |
| latest print Q4 2013 (2014-01-24 to 2014-04-17) | 13 | +61.8% | +34.8% to +125.8% | 13 | 13 | +64.2% | 0 |
| latest print Q1 2014 (2014-04-23 to 2014-07-18) | 13 | +63.9% | +35.1% to +92.9% | 13 | 13 | +70.6% | 0 |
| latest print Q2 2014 (2014-07-23 to 2014-10-10) | 12 | +47.5% | +39.2% to +60.0% | 12 | 12 | +55.6% | 0 |
| latest print Q3 2014 (2014-10-17 to 2014-12-26) | 11 | +131.5% | +95.6% to +158.5% | 11 | 11 | +98.1% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +116.6% to +302.3%
1y range -3.9 161.2 excess 2y 25.2 146.0
drawdown -36.8 -34.7

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 46 | +76.9% | +38.6% to +148.4% | 46 | 46 | +38.5% | 0 |
| class RICH, legacy tier WATCHLIST (2015-01-09 to 2015-04-02) | 7 | +143.1% | +126.4% to +178.4% | 7 | 7 | +88.4% | 0 |
| FY14E on FY13's $1.85 (no guide) (2015-01-02 to 2015-01-16) | 3 | +177.4% | +148.4% to +178.4% | 3 | 3 | +113.1% | 0 |
| FY15E on FY14's $4.32 (no guide) (2015-01-22 to 2015-07-10) | 25 | +95.2% | +57.0% to +149.9% | 25 | 25 | +45.7% | 0 |
| FY15E on FY14's $0.617 (no guide) (2015-07-17 to 2015-12-31) | 25 | +66.8% | +38.6% to +104.7% | 25 | 25 | +36.2% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-01-16) | 3 | +177.4% | +148.4% to +178.4% | 3 | 3 | +113.1% | 0 |
| latest print Q4 2014 (2015-01-22 to 2015-04-10) | 12 | +123.8% | +108.2% to +149.9% | 12 | 12 | +68.6% | 0 |
| latest print Q1 2015 (2015-04-17 to 2015-07-10) | 13 | +80.3% | +57.0% to +95.2% | 13 | 13 | +35.2% | 0 |
| latest print Q2 2015 (2015-07-17 to 2015-10-09) | 13 | +66.8% | +38.6% to +86.4% | 13 | 13 | +31.1% | 0 |
| latest print Q3 2015 (2015-10-16 to 2015-12-31) | 12 | +67.8% | +40.6% to +104.7% | 12 | 12 | +40.1% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +99.3% to +418.9%
1y range -21.7 136.8 excess 2y 10.2 163.2
drawdown -36.8 -29.6

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +234.6% | +90.4% to +364.8% | 52 | 52 | +151.0% | 0 |
| FY15E on FY14's $0.617 (no guide) (2016-01-08 to 2016-01-15) | 2 | +112.6% | +90.4% to +112.6% | 2 | 2 | +61.7% | 0 |
| FY16E on FY15's $0.28 (no guide) (2016-01-21 to 2016-12-30) | 50 | +235.2% | +96.2% to +364.8% | 50 | 50 | +153.6% | 0 |
| latest print Q3 2015 (2016-01-08 to 2016-01-15) | 2 | +112.6% | +90.4% to +112.6% | 2 | 2 | +61.7% | 0 |
| latest print Q4 2015 (2016-01-21 to 2016-04-15) | 13 | +206.0% | +115.4% to +239.4% | 13 | 13 | +92.0% | 0 |
| latest print Q1 2016 (2016-04-20 to 2016-07-15) | 13 | +271.5% | +238.7% to +364.8% | 13 | 13 | +146.3% | 0 |
| latest print Q2 2016 (2016-07-20 to 2016-10-14) | 13 | +266.5% | +230.4% to +310.7% | 13 | 13 | +186.6% | 0 |
| latest print Q3 2016 (2016-10-19 to 2016-12-30) | 11 | +136.8% | +96.2% to +173.0% | 11 | 11 | +156.7% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +122.7% to +329.8%
1y range 17.7 108.8 excess 2y 42.8 324.9
drawdown -44.2 -15.4

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-11-03) | 8 | +71.4% | +37.8% to +152.5% | 8 | 8 | +84.7% | 0 |
| class RICH, legacy tier ACCUMULATE (2017-01-20 to 2017-07-07) | 16 | +149.1% | +137.3% to +157.8% | 16 | 16 | +133.6% | 0 |
| class RICH, legacy tier WATCHLIST (2017-04-28 to 2017-12-29) | 28 | +76.9% | +40.8% to +146.3% | 28 | 28 | +92.3% | 0 |
| FY16E on FY15's $0.28 (no guide) (2017-01-06 to 2017-01-13) | 2 | +152.5% | +127.0% to +152.5% | 2 | 2 | +144.6% | 0 |
| FY17E on FY16's $0.43 (no guide) (2017-01-20 to 2017-12-29) | 50 | +118.2% | +37.8% to +157.8% | 50 | 50 | +111.9% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-01-13) | 2 | +152.5% | +127.0% to +152.5% | 2 | 2 | +144.6% | 0 |
| latest print Q4 2016 (2017-01-20 to 2017-04-13) | 13 | +148.1% | +137.3% to +156.8% | 13 | 13 | +133.6% | 0 |
| latest print Q1 2017 (2017-04-19 to 2017-07-14) | 13 | +131.7% | +107.8% to +157.8% | 13 | 13 | +119.2% | 0 |
| latest print Q2 2017 (2017-07-19 to 2017-10-13) | 13 | +68.1% | +37.8% to +82.4% | 13 | 13 | +85.4% | 0 |
| latest print Q3 2017 (2017-10-18 to 2017-12-29) | 11 | +57.0% | +38.7% to +77.4% | 11 | 11 | +68.6% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +120.4% to +228.4%
1y range 29.7 171.8 excess 2y 17.6 135.0
drawdown -44.2 -44.2

## NFLX 2018-2021 (HINDSIGHT: hypotheses, never inputs)

Written after the 2018-2021 build, validation outputs, README section ("NFLX 2018-2021"), controls and firewall result were committed and
pushed, and after `retro_tool.py outcome` wrote the 209 outcomes (computed one date at a time, every price file checked to parse first).
Nothing here may feed a fact sheet, a builder or a rule; a rule change would be a new method version and a full re-run. The earlier
sections of this file were not opened by the session that wrote this one until the build and firewall were pushed.

**Headline: the calls held on 59 of 209 dates, and the CHEAP call failed when it mattered most.** RICH 44, FAIR 10, CHEAP 155. The 2018
RICH calls (FY17's $1.25 against 197-514x) failed on 40 of 44 dates (median two-year return +33-35%, every one beating SPY). The CHEAP calls
of 2019 (FY18's $2.68) held on all 50 dates (+32% to +143%). The CHEAP calls of 2020 and 2021 failed on 102 of 105 dates
(the 3 held are early January 2020, still on FY18's $2.68; from the Q4 2019 print FY19's $4.13, then FY20's $6.08): two-year returns of
-66% to +14% on those 102 (median -48% in 2020 and -32% in 2021), none beating SPY, with a maximum drawdown of up to -76% inside two years. The two-year price landed in BASE on 104 dates, BEAR on 102 and BULL on 3.

What the outcomes suggest (hypotheses only):
- **The anchor plus a ten-year window that holds the low-earnings years turned rising GAAP EPS into a CHEAP signal at the peak.** With no
  fiscal-year guide the method priced Netflix on the last full year's GAAP EPS against a window whose median (116-131x) was inflated by
  2012's and 2015-2016's near-zero earnings. As EPS rose ($2.68, $4.13, $6.08) the trailing multiple fell under that median and every
  date from the Q4 2018 print read CHEAP, right in 2019 and wrong through the 2020-2021 peak.
- **The tests that moved classes:** dropping the margin step (44 classes, CHEAP to FAIR on 36) and a five-year window (75 classes,
  CHEAP to FAIR on 23) would have softened some 2020-2021 CHEAP calls; neither turns them RICH, and neither may be adopted from this file.
- **The signals:** paid-membership growth fell from +27% (Q2 2020) to +8-9% (2021), every print under its BEAR line, but the composite
  still read BUY on every 2020-2021 date; the margin steps (+166 to +508bp) kept it up. The membership slowdown pointed the right way;
  the method's weighting did not let it decide.
- **Profile drift:** DURABLE then and today (no change of kind).


### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2018-01-05 to 2018-01-05) | 1 | +55.2% | +55.2% to +55.2% | 1 | 1 | +56.9% | 0 |
| class RICH, legacy tier AVOID (2018-01-12 to 2018-01-19) | 2 | +54.1% | +48.7% to +54.1% | 2 | 2 | +49.5% | 0 |
| class FAIR, legacy tier BUY (2018-01-24 to 2018-12-28) | 8 | +94.5% | +29.0% to +114.7% | 7 | 8 | +64.1% | 1 |
| class RICH, legacy tier BUY (2018-02-16 to 2018-11-30) | 21 | +34.9% | -6.2% to +71.5% | 13 | 21 | +11.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2018-03-09 to 2018-10-18) | 20 | +32.8% | +4.5% to +53.1% | 10 | 16 | +2.2% | 4 |
| FY17E on FY16's $0.43 (no guide) (2018-01-05 to 2018-01-19) | 3 | +54.1% | +48.7% to +55.2% | 3 | 3 | +49.5% | 0 |
| FY18E on FY17's $1.25 (no guide) (2018-01-24 to 2018-12-28) | 49 | +35.2% | -6.2% to +114.7% | 30 | 45 | +7.4% | 5 |
| latest print Q3 2017 (2018-01-05 to 2018-01-19) | 3 | +54.1% | +48.7% to +55.2% | 3 | 3 | +49.5% | 0 |
| latest print Q4 2017 (2018-01-24 to 2018-04-13) | 12 | +29.0% | -6.2% to +47.0% | 4 | 12 | +14.4% | 1 |
| latest print Q1 2018 (2018-04-18 to 2018-07-13) | 13 | +22.2% | +8.6% to +39.6% | 5 | 9 | -5.4% | 4 |
| latest print Q2 2018 (2018-07-18 to 2018-10-12) | 13 | +39.8% | +30.6% to +59.0% | 10 | 13 | +5.4% | 0 |
| latest print Q3 2018 (2018-10-18 to 2018-12-28) | 11 | +71.5% | +53.1% to +114.7% | 11 | 11 | +50.2% | 0 |
3y (52 dates with one): 38 of 52 cleared, 33 beat SPY; range +23.8% to +152.7%
1y range -29.7 53.8 excess 2y -5.8 57.1
drawdown -44.2 -33.9

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2019-01-04 to 2019-01-04) | 1 | +75.7% | +75.7% to +75.7% | 1 | 1 | +50.6% | 0 |
| class FAIR, legacy tier ACCUMULATE (2019-01-11 to 2019-01-11) | 1 | +47.8% | +47.8% to +47.8% | 1 | 0 | +33.7% | 1 |
| class CHEAP, legacy tier BUY (2019-01-18 to 2019-12-27) | 50 | +58.6% | +32.2% to +142.6% | 50 | 35 | +49.7% | 50 |
| FY18E on FY17's $1.25 (no guide) (2019-01-04 to 2019-01-11) | 2 | +75.7% | +47.8% to +75.7% | 2 | 1 | +50.6% | 1 |
| FY19E on FY18's $2.68 (no guide) (2019-01-18 to 2019-12-27) | 50 | +58.6% | +32.2% to +142.6% | 50 | 35 | +49.7% | 50 |
| latest print Q3 2018 (2019-01-04 to 2019-01-11) | 2 | +75.7% | +47.8% to +75.7% | 2 | 1 | +50.6% | 1 |
| latest print Q4 2018 (2019-01-18 to 2019-04-12) | 13 | +47.9% | +41.1% to +64.7% | 13 | 10 | +34.5% | 13 |
| latest print Q1 2019 (2019-04-18 to 2019-07-12) | 13 | +40.3% | +32.2% to +51.7% | 13 | 1 | +39.0% | 13 |
| latest print Q2 2019 (2019-07-19 to 2019-10-11) | 13 | +92.7% | +53.8% to +125.3% | 13 | 13 | +76.5% | 13 |
| latest print Q3 2019 (2019-10-18 to 2019-12-27) | 11 | +112.3% | +76.2% to +142.6% | 11 | 11 | +84.0% | 11 |
3y (52 dates with one): 2 of 52 cleared, 1 beat SPY; range -53.7% to +98.7%
1y range -7.8 92.8 excess 2y -14.2 87.8
drawdown -33.9 -22.9

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2020-01-03 to 2020-12-31) | 53 | -48.4% | -65.9% to +83.3% | 3 | 3 | -4.1% | 3 |
| FY19E on FY18's $2.68 (no guide) (2020-01-03 to 2020-01-17) | 3 | +64.1% | +54.8% to +83.3% | 3 | 3 | +70.0% | 3 |
| FY20E on FY19's $4.13 (no guide) (2020-01-23 to 2020-12-31) | 50 | -48.9% | -65.9% to +14.4% | 0 | 0 | -8.8% | 0 |
| latest print Q3 2019 (2020-01-03 to 2020-01-17) | 3 | +64.1% | +54.8% to +83.3% | 3 | 3 | +70.0% | 3 |
| latest print Q4 2019 (2020-01-23 to 2020-04-17) | 13 | +4.3% | -19.3% to +14.4% | 0 | 0 | +47.4% | 0 |
| latest print Q1 2020 (2020-04-23 to 2020-07-10) | 12 | -56.6% | -65.9% to -49.5% | 0 | 0 | +14.8% | 0 |
| latest print Q2 2020 (2020-07-17 to 2020-10-16) | 14 | -54.0% | -61.6% to -48.4% | 0 | 0 | -17.2% | 0 |
| latest print Q3 2020 (2020-10-22 to 2020-12-31) | 11 | -41.0% | -49.3% to -35.7% | 0 | 0 | -36.0% | 0 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -32.0% to +2.3%
1y range -2.3 65.9 excess 2y -106.2 31.6
drawdown -75.9 -22.9

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2021-01-08 to 2021-12-31) | 52 | -32.2% | -43.5% to -13.7% | 0 | 0 | -44.0% | 0 |
| FY20E on FY19's $4.13 (no guide) (2021-01-08 to 2021-01-15) | 2 | -33.2% | -38.2% to -33.2% | 0 | 0 | -44.7% | 0 |
| FY21E on FY20's $6.08 (no guide) (2021-01-21 to 2021-12-31) | 50 | -31.4% | -43.5% to -13.7% | 0 | 0 | -43.9% | 0 |
| latest print Q3 2020 (2021-01-08 to 2021-01-15) | 2 | -33.2% | -38.2% to -33.2% | 0 | 0 | -44.7% | 0 |
| latest print Q4 2020 (2021-01-21 to 2021-04-16) | 13 | -38.0% | -43.5% to -32.2% | 0 | 0 | -50.2% | 0 |
| latest print Q1 2021 (2021-04-22 to 2021-07-16) | 13 | -19.6% | -35.9% to -13.7% | 0 | 0 | -44.0% | 0 |
| latest print Q2 2021 (2021-07-22 to 2021-10-15) | 13 | -26.0% | -43.4% to -16.5% | 0 | 0 | -41.3% | 0 |
| latest print Q3 2021 (2021-10-21 to 2021-12-31) | 11 | -28.0% | -42.4% to -19.2% | 0 | 0 | -43.6% | 0 |
3y (52 dates with one): 1 of 52 cleared, 7 beat SPY; range -16.7% to +56.7%
1y range -66.3 6.0 excess 2y -48.5 -18.3
drawdown -75.9 -72.4

## NFLX 2022-2026 (HINDSIGHT: hypotheses, never inputs)

Computed on 2026-11-30, after the build, validation outputs, README section ("NFLX 2022-2026") and firewall result were committed and
pushed; outcomes computed serially from one price-cache refresh (every cache file checked to parse). Nothing here may feed a fact sheet,
a builder or a rule. Every date was CHEAP with legacy tier BUY (256 of 256), so the batch tests one call, not a ranking. 2-year outcomes
exist for 2022-01-07 to 2024-11-29 (152 dates); later dates have 6-month and 1-year horizons only.

- **2022 (52 dates):** median 2-year total return +189.2%, 49 cleared the 15%/yr hurdle, 50 beat SPY; the two January dates before the
  Q4 2021 print (on FY20's $6.08, 89x and 86x) lost (-12.4%, -6.4%), every date from the print on gained (+21.5% to +285.1%). The call
  held through a -69% drawdown from January 2022.
- **2023 (52 dates):** median +191.5%, all 52 cleared the hurdle and beat SPY.
- **2024 (48 dates with 2 years):** median +20.0% (-36.8% to +92.9%), 20 cleared, 16 beat SPY: the dates through the Q1 2024 print mostly
  held, those from the Q2 and Q3 2024 prints (P/E 46-78x the anchor) did not (0 of 20). 1-year returns were all positive (median +73%).
- **2025 (52 dates, short horizons):** 6-month median -16.0% (15 beat SPY), 1-year median -33.8% on 48 dates, none beat SPY.
- **2026 (22 dates with 6 months):** median -21.4%, none beat SPY.

What the outcomes suggest (hypotheses only):
- CHEAP here rests on a ten-year window that still holds 2015-2017's 100-400x multiples on tiny earnings; the median falls from 116x to
  48x as those years roll off, and "CHEAP" at 45-75x the anchor (2024-2025) was not cheap in the outcomes. A window that excludes a
  company's low-earnings ramp years, or a five-year window (the only tested call that moved classes, 64 dates of 2024-2025 to FAIR or
  RICH), would have flagged those dates; it is a frozen rule and changing it needs a new method version and a full re-run.
- The rollover anchor (last full year's GAAP EPS) lagged a fast-growing earner in 2022-2023 and helped: the low P/E on trailing EPS after
  the 2022 sell-off was the signal that paid.
- The signals moved no class (BEAR or XBULL alike), so they carry no information in this batch.

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-12-30) | 52 | +189.2% | -12.4% to +285.1% | 49 | 50 | +125.5% | 50 |
| FY21E on FY20's $6.08 (no guide) (2022-01-07 to 2022-01-14) | 2 | -6.4% | -12.4% to -6.4% | 0 | 0 | -24.7% | 0 |
| FY22E on FY21's $11.24 (no guide) (2022-01-21 to 2022-12-30) | 50 | +189.7% | +21.5% to +285.1% | 49 | 50 | +127.4% | 50 |
| latest print Q3 2021 (2022-01-07 to 2022-01-14) | 2 | -6.4% | -12.4% to -6.4% | 0 | 0 | -24.7% | 0 |
| latest print Q4 2021 (2022-01-21 to 2022-04-14) | 13 | +62.5% | +21.5% to +82.6% | 12 | 13 | +14.8% | 13 |
| latest print Q1 2022 (2022-04-21 to 2022-07-15) | 13 | +243.9% | +154.3% to +285.1% | 13 | 13 | +161.8% | 13 |
| latest print Q2 2022 (2022-07-21 to 2022-10-14) | 13 | +190.1% | +154.0% to +212.3% | 13 | 13 | +137.9% | 13 |
| latest print Q3 2022 (2022-10-20 to 2022-12-30) | 11 | +189.7% | +153.3% to +216.8% | 11 | 11 | +120.7% | 11 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +57.6% to +618.9%
1y range -41.7 146.1 excess 2y -15.6 232.4
drawdown -69.3 -27.5

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-29) | 52 | +191.5% | +91.5% to +251.4% | 52 | 52 | +127.3% | 52 |
| FY22E on FY21's $11.24 (no guide) (2023-01-06 to 2023-01-13) | 2 | +179.4% | +152.5% to +179.4% | 2 | 2 | +114.6% | 2 |
| FY23E on FY22's $9.95 (no guide) (2023-01-20 to 2023-12-29) | 50 | +192.8% | +91.5% to +251.4% | 50 | 50 | +129.1% | 50 |
| latest print Q3 2022 (2023-01-06 to 2023-01-13) | 2 | +179.4% | +152.5% to +179.4% | 2 | 2 | +114.6% | 2 |
| latest print Q4 2022 (2023-01-20 to 2023-04-14) | 13 | +195.8% | +150.5% to +213.0% | 13 | 13 | +126.8% | 13 |
| latest print Q1 2023 (2023-04-20 to 2023-07-14) | 13 | +204.0% | +183.7% to +251.4% | 13 | 13 | +111.3% | 13 |
| latest print Q2 2023 (2023-07-21 to 2023-10-13) | 13 | +192.8% | +171.3% to +242.7% | 13 | 13 | +135.4% | 13 |
| latest print Q3 2023 (2023-10-20 to 2023-12-29) | 11 | +134.3% | +91.5% to +208.9% | 11 | 11 | +134.7% | 11 |
3y (47 dates with one): 43 of 52 cleared, 32 beat SPY; range +22.8% to +231.1%
1y range 41.0 106.6 excess 2y 43.9 211.4
drawdown -30.8 -19.2

### 2024 (48 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-11-29) | 48 | +20.0% | -36.8% to +92.9% | 20 | 16 | +58.5% | 20 |
| FY23E on FY22's $9.95 (no guide) (2024-01-05 to 2024-01-19) | 3 | +82.2% | +81.7% to +92.9% | 3 | 3 | +127.5% | 3 |
| FY24E on FY23's $12.03 (no guide) (2024-01-25 to 2024-11-29) | 45 | +17.0% | -36.8% to +75.3% | 17 | 13 | +55.5% | 17 |
| latest print Q3 2023 (2024-01-05 to 2024-01-19) | 3 | +82.2% | +81.7% to +92.9% | 3 | 3 | +127.5% | 3 |
| latest print Q4 2023 (2024-01-25 to 2024-04-12) | 12 | +53.8% | +30.3% to +65.4% | 10 | 10 | +78.6% | 10 |
| latest print Q1 2024 (2024-04-19 to 2024-07-12) | 13 | +34.1% | +9.4% to +75.3% | 7 | 3 | +64.1% | 7 |
| latest print Q2 2024 (2024-07-19 to 2024-10-11) | 13 | +11.0% | -6.8% to +17.5% | 0 | 0 | +37.8% | 0 |
| latest print Q3 2024 (2024-10-18 to 2024-11-29) | 7 | -20.2% | -36.8% to -7.7% | 0 | 0 | +6.3% | 0 |
3y: none yet
1y range 16.2 99.6 excess 2y -55.9 42.9
drawdown -57.6 -32.1
