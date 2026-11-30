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
