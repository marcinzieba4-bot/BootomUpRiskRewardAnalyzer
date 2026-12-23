# BKNG retrospective findings (hindsight)

Patterns seen in `outcome.json` for the BKNG weekly dates: 105 from 2008-01-04 to 2009-12-31, all priceline.com Incorporated (Nasdaq: PCLN).
The 209 dates of 2010-2013, the 208 of 2014-2017 (The Priceline Group Inc. from 2014-04-01) and the 209 of 2018-2021 (Booking Holdings Inc. from
2018-02-21) have their own parts after it; the text up to there
covers 2008-2009 only.
They are **labels and hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's models. The batch
was scored only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed (62e03800b, 29dbd930c, ee17f3677, 400e64571), on 2026-12-23. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today
AI_EXPOSED, risk 3) was first seen there, after every model had been built, validated and committed. Every date has its 6-month, 1-, 2- and
3-year horizons, all closed by 2012. No dividend. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should
clear the hurdle or beat the benchmark (SPY), RICH should miss the hurdle and lag it, FAIR sits between. Tables from
`retro/generators/bkng/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-02-08) | 6 | +108.3% | +89.2% to +127.5% | 6 | 6 | +38.0% | 0 |
| class FAIR, legacy tier BUY (2008-02-15 to 2008-08-22) | 28 | +98.8% | +34.8% to +208.9% | 28 | 28 | +41.8% | 0 |
| class CHEAP, legacy tier BUY (2008-08-29 to 2008-12-26) | 18 | +503.6% | +220.2% to +671.2% | 18 | 18 | +301.0% | 18 |
| FY07E $1.895 (the Q2 2007 release's $1.82-1.97) (2008-01-04 to 2008-02-08) | 6 | +108.3% | +89.2% to +127.5% | 6 | 6 | +38.0% | 0 |
| FY08E $3.4 (the Q4 2007 release's $3.25-3.55) (2008-02-15 to 2008-05-02) | 12 | +103.1% | +67.8% to +116.0% | 12 | 12 | +33.7% | 0 |
| FY08E $3.7 (the Q1 2008 release's $3.50-3.90) (2008-05-09 to 2008-08-01) | 13 | +53.7% | +34.8% to +127.4% | 13 | 13 | +50.3% | 0 |
| FY08E $3.925 (the Q2 2008 release's $3.75-4.10) (2008-08-08 to 2008-12-26) | 21 | +480.9% | +188.0% to +671.2% | 21 | 21 | +293.7% | 18 |
| latest print Q3 2007 (2008-01-04 to 2008-02-08) | 6 | +108.3% | +89.2% to +127.5% | 6 | 6 | +38.0% | 0 |
| latest print Q4 2007 (2008-02-15 to 2008-05-02) | 12 | +103.1% | +67.8% to +116.0% | 12 | 12 | +33.7% | 0 |
| latest print Q1 2008 (2008-05-09 to 2008-08-01) | 13 | +53.7% | +34.8% to +127.4% | 13 | 13 | +50.3% | 0 |
| latest print Q2 2008 (2008-08-08 to 2008-10-31) | 13 | +284.8% | +188.0% to +616.0% | 13 | 13 | +156.2% | 10 |
| latest print Q3 2008 (2008-11-07 to 2008-12-26) | 8 | +584.9% | +478.5% to +671.2% | 8 | 8 | +336.6% | 8 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +240.9% to +900.6%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-03-27) | 10 | +498.1% | +419.6% to +533.9% | 10 | 10 | +309.5% | 10 |
| class FAIR, legacy tier BUY (2009-02-20 to 2009-04-17) | 6 | +463.4% | +436.0% to +479.8% | 6 | 6 | +276.8% | 0 |
| class RICH, legacy tier BUY (2009-04-24 to 2009-08-07) | 16 | +355.4% | +301.9% to +469.5% | 16 | 16 | +251.5% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-08-11 to 2009-10-30) | 5 | +225.4% | +192.4% to +243.4% | 5 | 5 | +189.4% | 0 |
| class RICH, legacy tier WATCHLIST (2009-09-11 to 2009-11-06) | 8 | +198.5% | +173.7% to +220.8% | 8 | 8 | +180.5% | 0 |
| class RICH, legacy tier AVOID (2009-11-12 to 2009-12-31) | 8 | +120.4% | +111.2% to +170.5% | 8 | 8 | +126.0% | 0 |
| FY08E $3.925 (the Q2 2008 release's $3.75-4.10) (2009-01-02 to 2009-02-13) | 7 | +515.8% | +419.6% to +533.9% | 7 | 7 | +302.7% | 7 |
| FY09E on FY08's $3.98 (no guide) (2009-02-20 to 2009-12-31) | 46 | +314.8% | +111.2% to +498.1% | 46 | 46 | +233.0% | 3 |
| latest print Q3 2008 (2009-01-02 to 2009-02-13) | 7 | +515.8% | +419.6% to +533.9% | 7 | 7 | +302.7% | 7 |
| latest print Q4 2008 (2009-02-20 to 2009-05-08) | 12 | +469.4% | +394.8% to +498.1% | 12 | 12 | +276.8% | 3 |
| latest print Q1 2009 (2009-05-13 to 2009-08-07) | 13 | +336.6% | +301.9% to +417.9% | 13 | 13 | +249.3% | 0 |
| latest print Q2 2009 (2009-08-11 to 2009-11-06) | 13 | +217.5% | +173.7% to +243.4% | 13 | 13 | +185.6% | 0 |
| latest print Q3 2009 (2009-11-12 to 2009-12-31) | 8 | +120.4% | +111.2% to +170.5% | 8 | 8 | +126.0% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +170.8% to +795.2%

## What the outcomes of 2008-2009 say (hypotheses only)

- **Every one of the 105 dates cleared the hurdle and beat SPY, over two years and over three.** The two-year return runs from +34.8%
  (2008-06-06) to +671.2% (2008-11-14), the median +221.8%. So every CHEAP call held (28 of 28) and every RICH and FAIR call failed (0 of
  77): on these dates the label carries no information about whether to own the stock, since CHEAP on every date would have been right 105 of 105.
- **The order of the returns did follow the price.** Within each year a higher P/E percentile and a higher Ratio B went with a lower two-year
  return (rank correlation -0.76 and -0.56 over all dates). CHEAP returned a median +497%, against +102% for FAIR and +220% for RICH (FAIR
  lies mostly in early 2008, before the fall; RICH in the 2009 recovery). In 2009 the tier ranked as designed: BUY +439%
  (median), ACCUMULATE +225%, WATCHLIST +198%, AVOID +119%.
- **The RICH calls of 2009 rest on an EPS that stood still.** With no yearly range the model priced FY09 on FY08's $3.98 from February to
  December, while the quarters' own EPS grew; RICH meant "above the 2006-2009 median on last year's earnings". 37 dates, median +225% over two
  years. Hypothesis: when a company stops giving a yearly guide but each quarter beats, carrying the last full year's EPS overstates the
  multiple of a fast grower most in the second half of the year. Test on other tickers with withdrawn yearly guides before acting.
- **The overtaken FY2007 range did the same in January 2008** (RICH and AVOID on $1.895 when nine months had already earned $2.79): those six
  dates returned +89% to +128%. The sensitivity run (point in time) shows no class depends on which of the available figures is used.
- **A window cut short by an exclusion.** FY2005 excluded by the mirror test takes 2003-2004 with it, so the median runs at 19-25x and "rich"
  is measured on two to four years. Keeping FY2005, or treating it as a gap, moves 44 or 61 classes, all toward cheaper.
- **The proxy composite ranked the wrong way** (rank correlation -0.56, both years): it was highest (3.05) in early 2008, before the fall,
  and lowest (1.95-2.00) in spring 2009, before the best stretch. The growth signals peaked before the price fell and
  bottomed as it recovered.
- **Drawdowns were large on the way:** the maximum drawdown within two years is -36% to -66% for the 2008 dates and -36% for every 2009 date.

# 2010-2013 (209 dates, 2010-01-08 to 2013-12-31)

Scored on 2026-12-23, after the batch's build, validation outputs, README section and firewall result were committed and pushed. All horizons
to three years are closed. Same definitions as above. Tables from `retro/generators/bkng/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-02-12) | 4 | +154.0% | +122.1% to +162.3% | 4 | 4 | +140.9% | 0 |
| class RICH, legacy tier WATCHLIST (2010-01-29 to 2010-02-05) | 2 | +177.7% | +169.2% to +177.7% | 2 | 2 | +154.3% | 0 |
| class CHEAP, legacy tier BUY (2010-02-19 to 2010-07-30) | 20 | +210.0% | +152.6% to +286.0% | 20 | 20 | +158.3% | 20 |
| class FAIR, legacy tier BUY (2010-04-01 to 2010-10-22) | 16 | +92.6% | +56.0% to +194.7% | 16 | 16 | +93.8% | 0 |
| class RICH, legacy tier BUY (2010-10-29 to 2010-12-31) | 10 | +53.8% | +49.0% to +63.2% | 10 | 10 | +52.1% | 0 |
| FY09E on FY08's $3.98 (no guide) (2010-01-08 to 2010-02-12) | 6 | +162.3% | +122.1% to +177.7% | 6 | 6 | +142.3% | 0 |
| FY10E on FY09's $9.88 (no guide) (2010-02-19 to 2010-12-31) | 46 | +160.4% | +49.0% to +286.0% | 46 | 46 | +104.4% | 20 |
| latest print Q3 2009 (2010-01-08 to 2010-02-12) | 6 | +162.3% | +122.1% to +177.7% | 6 | 6 | +142.3% | 0 |
| latest print Q4 2009 (2010-02-19 to 2010-05-07) | 12 | +179.2% | +152.6% to +227.3% | 12 | 12 | +114.6% | 8 |
| latest print Q1 2010 (2010-05-12 to 2010-07-30) | 12 | +241.5% | +192.3% to +286.0% | 12 | 12 | +190.1% | 12 |
| latest print Q2 2010 (2010-08-05 to 2010-11-05) | 14 | +88.2% | +53.8% to +126.9% | 14 | 14 | +76.9% | 0 |
| latest print Q3 2010 (2010-11-11 to 2010-12-31) | 8 | +52.7% | +49.0% to +61.3% | 8 | 8 | +49.7% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +161.3% to +376.8%

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2011-01-07 to 2011-02-25) | 8 | +56.4% | +46.0% to +65.8% | 8 | 8 | +45.4% | 0 |
| class RICH, legacy tier ACCUMULATE (2011-03-01 to 2011-12-30) | 13 | +127.0% | +55.0% to +156.9% | 13 | 13 | +64.2% | 0 |
| class RICH, legacy tier WATCHLIST (2011-03-11 to 2011-11-10) | 26 | +66.7% | +35.4% to +103.1% | 26 | 26 | +32.4% | 0 |
| class RICH, legacy tier AVOID (2011-04-21 to 2011-04-29) | 2 | +27.9% | +25.7% to +27.9% | 0 | 2 | +20.3% | 0 |
| class FAIR, legacy tier ACCUMULATE (2011-08-19 to 2011-10-07) | 3 | +122.7% | +107.8% to +124.9% | 3 | 3 | +63.0% | 0 |
| FY10E on FY09's $9.88 (no guide) (2011-01-07 to 2011-02-25) | 8 | +56.4% | +46.0% to +65.8% | 8 | 8 | +45.4% | 0 |
| FY11E on FY10's $10.35 (no guide) (2011-03-01 to 2011-12-30) | 44 | +77.7% | +25.7% to +156.9% | 42 | 44 | +40.7% | 0 |
| latest print Q3 2010 (2011-01-07 to 2011-02-25) | 8 | +56.4% | +46.0% to +65.8% | 8 | 8 | +45.4% | 0 |
| latest print Q4 2010 (2011-03-01 to 2011-04-29) | 9 | +37.4% | +25.7% to +56.5% | 7 | 9 | +29.3% | 0 |
| latest print Q1 2011 (2011-05-06 to 2011-07-29) | 13 | +62.0% | +40.0% to +78.6% | 13 | 13 | +29.9% | 0 |
| latest print Q2 2011 (2011-08-05 to 2011-11-04) | 14 | +102.4% | +75.9% to +124.9% | 14 | 14 | +50.8% | 0 |
| latest print Q3 2011 (2011-11-10 to 2011-12-30) | 8 | +146.5% | +103.1% to +156.9% | 8 | 8 | +79.7% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +110.5% to +203.0%

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2012-01-06 to 2012-01-27) | 4 | +136.2% | +117.4% to +137.2% | 4 | 4 | +84.0% | 0 |
| class RICH, legacy tier WATCHLIST (2012-02-03 to 2012-02-24) | 4 | +121.6% | +103.6% to +122.5% | 4 | 4 | +68.3% | 0 |
| class FAIR, legacy tier BUY (2012-02-29 to 2012-12-28) | 43 | +81.4% | +51.8% to +127.6% | 43 | 43 | +75.9% | 1 |
| class RICH, legacy tier BUY (2012-09-07 to 2012-09-07) | 1 | +92.3% | +92.3% to +92.3% | 1 | 1 | +90.2% | 0 |
| FY11E on FY10's $10.35 (no guide) (2012-01-06 to 2012-02-24) | 8 | +122.5% | +103.6% to +137.2% | 8 | 8 | +73.4% | 0 |
| FY12E on FY11's $20.63 (no guide) (2012-02-29 to 2012-12-28) | 44 | +82.6% | +51.8% to +127.6% | 44 | 44 | +77.8% | 1 |
| latest print Q3 2011 (2012-01-06 to 2012-02-24) | 8 | +122.5% | +103.6% to +137.2% | 8 | 8 | +73.4% | 0 |
| latest print Q4 2011 (2012-02-29 to 2012-05-04) | 10 | +70.2% | +51.8% to +115.1% | 10 | 10 | +43.5% | 1 |
| latest print Q1 2012 (2012-05-11 to 2012-08-03) | 13 | +81.4% | +68.2% to +109.4% | 13 | 13 | +68.3% | 0 |
| latest print Q2 2012 (2012-08-10 to 2012-10-26) | 12 | +92.3% | +79.3% to +127.6% | 12 | 12 | +97.5% | 0 |
| latest print Q3 2012 (2012-11-02 to 2012-12-28) | 9 | +79.4% | +72.4% to +90.8% | 9 | 9 | +92.0% | 0 |
3y (52 dates with one): 52 of 52 cleared, 51 beat SPY; range +53.3% to +145.5%

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2013-01-04 to 2013-07-05) | 17 | +47.2% | +33.7% to +77.6% | 17 | 17 | +53.2% | 11 |
| class CHEAP, legacy tier BUY (2013-02-28 to 2013-05-03) | 10 | +69.0% | +60.1% to +79.6% | 10 | 10 | +67.8% | 10 |
| class RICH, legacy tier BUY (2013-07-12 to 2013-10-11) | 13 | +33.0% | +23.4% to +36.9% | 7 | 12 | +22.1% | 1 |
| class RICH, legacy tier ACCUMULATE (2013-10-04 to 2013-12-31) | 12 | +13.9% | +8.0% to +38.2% | 2 | 4 | +5.4% | 8 |
| class RICH, legacy tier WATCHLIST (2013-11-29 to 2013-11-29) | 1 | +4.4% | +4.4% to +4.4% | 0 | 0 | +1.1% | 1 |
| FY12E on FY11's $20.63 (no guide) (2013-01-04 to 2013-02-22) | 8 | +57.1% | +44.4% to +77.6% | 8 | 8 | +73.4% | 5 |
| FY13E on FY12's $27.66 (no guide) (2013-02-28 to 2013-12-31) | 45 | +35.7% | +4.4% to +79.6% | 28 | 35 | +26.6% | 26 |
| latest print Q3 2012 (2013-01-04 to 2013-02-22) | 8 | +57.1% | +44.4% to +77.6% | 8 | 8 | +73.4% | 5 |
| latest print Q4 2012 (2013-02-28 to 2013-05-03) | 10 | +69.0% | +60.1% to +79.6% | 10 | 10 | +67.8% | 10 |
| latest print Q1 2013 (2013-05-10 to 2013-08-02) | 13 | +42.5% | +24.2% to +57.4% | 12 | 12 | +43.5% | 7 |
| latest print Q2 2013 (2013-08-09 to 2013-11-01) | 13 | +29.8% | +19.2% to +38.2% | 5 | 12 | +16.5% | 1 |
| latest print Q3 2013 (2013-11-08 to 2013-12-31) | 9 | +10.2% | +4.4% to +35.1% | 1 | 1 | +3.9% | 8 |
3y (53 dates with one): 23 of 53 cleared, 47 beat SPY; range +26.1% to +96.9%

## What the outcomes of 2010-2013 say (hypotheses only)

- **190 of 209 dates cleared the two-year hurdle and 199 beat SPY.** The median two-year return is +77.6%, from +4.4% (2013-11-29) to +286.0%
  (2010-07-02). Over three years 179 cleared and 202 beat SPY. The first misses of the whole series come in April 2011 (2 dates) and from
  July 2013 (17 dates).
- **CHEAP held 30 of 30, FAIR 12 of 79, RICH 10 of 100.** CHEAP on every date would have been right 199 times, so most of CHEAP's record is
  the stock's rise. The order still followed the label: median +183% for CHEAP, +81% for FAIR and +57% for RICH.
- **Late 2013 is the first time RICH worked.** Nine of the ten RICH calls that held are from 2013-10-04 on, at $1,062-1,192 and 38-43x last year's EPS.
- **Price against its own history ranked returns inside a year.** The rank correlation of the P/E percentile with the two-year return is -0.92, -0.93
  and -0.91 in 2010, 2011 and 2013, and -0.09 in 2012; over all dates it is -0.58. Ratio B is weaker (-0.37 over all dates).
- **The legacy tier did not rank as designed over the four years:** median +106% for ACCUMULATE, +78% for BUY, +70% for WATCHLIST, +127% for the
  six AVOID dates. BUY was the call on 32 RICH dates, because the BULL rate (59-83% a year) starts from FY2006 and includes FY2009's tax benefit.
- **The standing EPS again made RICH too early.** In 2011 the model priced a year that earned $20.63 on FY09's $9.88, then FY10's $10.35: 49 RICH dates, median +66%,
  none held. This is the hypothesis of 2009 on a second stretch of the same stock, not an independent test. Point in time, trailing EPS would
  have moved 79 classes, all toward cheaper.
- **The proxy composite** had a rank correlation of +0.58 with the two-year return over the four years, against -0.56 in 2008-2009.
- **Drawdowns:** the maximum drawdown within two years is -19% to -36%, milder than for the 2008 dates.

# 2014-2017 (208 dates, 2014-01-10 to 2017-12-29)

Scored on 2026-12-23, after the batch's build, validation outputs, README section and firewall result were committed and pushed. All horizons
to three years are closed. Same definitions as above. Tables from `retro/generators/bkng/findings_tables.py 2014,2015,2016,2017`.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2014-01-10 to 2014-03-07) | 8 | -5.2% | -15.0% to -1.0% | 0 | 0 | +3.8% | 8 |
| class RICH, legacy tier WATCHLIST (2014-02-14 to 2014-02-14) | 1 | -17.3% | -17.3% to -17.3% | 0 | 0 | -4.2% | 1 |
| class RICH, legacy tier BUY (2014-03-14 to 2014-08-22) | 4 | +8.8% | +4.6% to +11.5% | 0 | 0 | -1.1% | 4 |
| class FAIR, legacy tier BUY (2014-03-28 to 2014-12-26) | 38 | +15.0% | -1.6% to +39.2% | 5 | 19 | +8.0% | 26 |
| FY13E on FY12's $27.66 (no guide) (2014-01-10 to 2014-02-14) | 6 | -7.0% | -17.3% to -1.0% | 0 | 0 | +3.9% | 6 |
| FY14E on FY13's $36.11 (no guide) (2014-02-21 to 2014-12-26) | 45 | +11.5% | -7.0% to +39.2% | 5 | 19 | +5.8% | 33 |
| latest print Q3 2013 (2014-01-10 to 2014-02-14) | 6 | -7.0% | -17.3% to -1.0% | 0 | 0 | +3.9% | 6 |
| latest print Q4 2013 (2014-02-21 to 2014-05-02) | 11 | +8.0% | -7.0% to +15.4% | 0 | 0 | +2.9% | 11 |
| latest print Q1 2014 (2014-05-09 to 2014-08-08) | 14 | +9.6% | -1.6% to +12.9% | 0 | 1 | +4.6% | 14 |
| latest print Q2 2014 (2014-08-12 to 2014-10-31) | 12 | +23.2% | +8.8% to +38.7% | 2 | 10 | +10.7% | 8 |
| latest print Q3 2014 (2014-11-05 to 2014-12-26) | 8 | +32.0% | +27.0% to +39.2% | 3 | 8 | +17.2% | 0 |
3y (51 dates with one): 28 of 51 cleared, 45 beat SPY; range +25.2% to +80.2%

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2015-01-02 to 2015-07-24) | 30 | +53.3% | +28.4% to +68.1% | 28 | 30 | +27.7% | 0 |
| class RICH, legacy tier BUY (2015-07-31 to 2015-12-31) | 23 | +42.1% | +28.2% to +62.8% | 20 | 21 | +33.4% | 0 |
| FY14E on FY13's $36.11 (no guide) (2015-01-02 to 2015-02-13) | 7 | +49.8% | +28.4% to +58.7% | 6 | 7 | +31.8% | 0 |
| FY15E on FY14's $45.67 (no guide) (2015-02-20 to 2015-12-31) | 46 | +48.0% | +28.2% to +68.1% | 42 | 44 | +31.5% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-02-13) | 7 | +49.8% | +28.4% to +58.7% | 6 | 7 | +31.8% | 0 |
| latest print Q4 2014 (2015-02-20 to 2015-05-01) | 11 | +49.1% | +31.9% to +56.1% | 10 | 11 | +22.2% | 0 |
| latest print Q1 2015 (2015-05-08 to 2015-07-31) | 13 | +60.0% | +51.3% to +68.1% | 13 | 13 | +32.8% | 0 |
| latest print Q2 2015 (2015-08-06 to 2015-11-06) | 14 | +46.0% | +29.3% to +50.4% | 12 | 14 | +31.5% | 0 |
| latest print Q3 2015 (2015-11-10 to 2015-12-31) | 8 | +36.9% | +28.2% to +41.6% | 7 | 6 | +39.1% | 0 |
3y (53 dates with one): 37 of 53 cleared, 43 beat SPY; range +26.3% to +90.4%

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2016-01-08 to 2016-11-04) | 40 | +56.7% | +20.1% to +75.3% | 33 | 28 | +43.8% | 16 |
| class CHEAP, legacy tier BUY (2016-01-15 to 2016-02-12) | 4 | +79.8% | +69.2% to +81.2% | 4 | 4 | +73.4% | 4 |
| class RICH, legacy tier BUY (2016-11-09 to 2016-12-30) | 8 | +21.8% | +9.9% to +28.4% | 0 | 2 | +32.6% | 6 |
| FY15E on FY14's $45.67 (no guide) (2016-01-08 to 2016-02-12) | 6 | +76.6% | +62.9% to +81.2% | 6 | 6 | +71.3% | 4 |
| FY16E on FY15's $49.45 (no guide) (2016-02-18 to 2016-12-30) | 46 | +51.4% | +9.9% to +75.3% | 31 | 28 | +39.8% | 22 |
| latest print Q3 2015 (2016-01-08 to 2016-02-12) | 6 | +76.6% | +62.9% to +81.2% | 6 | 6 | +71.3% | 4 |
| latest print Q4 2015 (2016-02-18 to 2016-04-29) | 11 | +59.4% | +50.6% to +63.6% | 11 | 11 | +42.4% | 2 |
| latest print Q1 2016 (2016-05-05 to 2016-07-29) | 13 | +62.0% | +51.4% to +75.3% | 13 | 13 | +47.9% | 0 |
| latest print Q2 2016 (2016-08-05 to 2016-11-04) | 14 | +34.1% | +20.1% to +43.5% | 7 | 2 | +36.4% | 14 |
| latest print Q3 2016 (2016-11-09 to 2016-12-30) | 8 | +21.8% | +9.9% to +28.4% | 0 | 2 | +32.6% | 6 |
3y (52 dates with one): 7 of 52 cleared, 9 beat SPY; range +19.7% to +87.3%

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2017-01-06 to 2017-02-24) | 8 | +13.9% | +7.8% to +18.1% | 0 | 0 | +23.5% | 8 |
| class RICH, legacy tier AVOID (2017-03-01 to 2017-12-29) | 43 | +2.5% | -12.6% to +19.3% | 0 | 0 | +1.1% | 43 |
| class RICH, legacy tier WATCHLIST (2017-11-08 to 2017-11-08) | 1 | +13.1% | +13.1% to +13.1% | 0 | 0 | +11.6% | 1 |
| FY16E on FY15's $49.45 (no guide) (2017-01-06 to 2017-02-24) | 8 | +13.9% | +7.8% to +18.1% | 0 | 0 | +23.5% | 8 |
| FY17E on FY16's $42.65 (no guide) (2017-03-01 to 2017-12-29) | 44 | +3.4% | -12.6% to +19.3% | 0 | 0 | +1.1% | 44 |
| latest print Q3 2016 (2017-01-06 to 2017-02-24) | 8 | +13.9% | +7.8% to +18.1% | 0 | 0 | +23.5% | 8 |
| latest print Q4 2016 (2017-03-01 to 2017-05-05) | 10 | -1.1% | -4.2% to +5.4% | 0 | 0 | +9.3% | 10 |
| latest print Q1 2017 (2017-05-11 to 2017-08-04) | 13 | -2.8% | -12.6% to +0.9% | 0 | 0 | -1.3% | 13 |
| latest print Q2 2017 (2017-08-10 to 2017-11-03) | 13 | +6.2% | +2.5% to +12.0% | 0 | 0 | -1.1% | 13 |
| latest print Q3 2017 (2017-11-08 to 2017-12-29) | 8 | +12.2% | +5.8% to +19.3% | 0 | 0 | +6.9% | 8 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -28.2% to +34.6%

## What the outcomes of 2014-2017 say (hypotheses only)

- **The stock stopped beating the hurdle on most dates.** 90 of 208 dates cleared the two-year hurdle and 104 beat SPY, exactly half. The median
  two-year return is +28.4%, from -17.3% (2014-02-14) to +81.2% (2016-01-29). Over three years 72 cleared and 97 beat SPY. In 2008-2013 a buyer
  was right on almost any date; here the date mattered, so the labels can be read for the first time in this series.
- **CHEAP held 4 of 4, RICH 71 of 96, FAIR 42 of 108.** Always CHEAP would have held 111 times and always RICH 97, so CHEAP and RICH both did
  better than the fixed call. The medians follow the label: +78% for CHEAP, +41% for FAIR, +9% for RICH. Four CHEAP dates, all within five
  weeks, are one event and not a sample.
- **RICH failed in one stretch, the second half of 2015** (23 dates from 2015-07-31, none held, median +42%). The strong dollar had cut the revenue
  guides to 0-8% while bookings in constant currency were guided to grow 13-22%, and BASE takes the dollar figure. Hypothesis: for a company that
  earns abroad, a guide depressed by currency alone makes the model too cautious. This is the known limitation of the growth factor seen from the
  other side. Test it on other multinationals first.
- **Price against its own history ranked returns best.** The rank correlation of the P/E percentile with the two-year return is -0.94 over the four years
  (-0.92, -0.75, -0.90 and -0.90 by year), against -0.58 in 2010-2013. Ratio B is the same (-0.94) and the adjusted gap follows (+0.72). Overlapping
  weekly windows on one stock make these far fewer than 208 independent readings.
- **The legacy tier ranked as designed at its ends:** BUY +37% (median, 155 dates), AVOID +2.5% (43 dates, none cleared the hurdle or beat SPY). ACCUMULATE
  (-6%, 8 dates, all early 2014) did worse than AVOID. All 90 dates that cleared the hurdle carried BUY.
- **2017: RICH on all 52 dates, and all 52 held** (median +5%, none beat SPY). 44 of them rest on the $42.65 that holds the goodwill
  impairment. On the derived $61.44, 26 of those would have been FAIR and one CHEAP, so part of that record comes from an impaired year's EPS and not from
  a better reading of the stock. The 16 RICH dates before it, on FY15's $49.45, held 14 times.
- **The proxy composite said little** (rank correlation -0.10). It moved only between 1.80 and 2.25, because the thresholds were set on 2000-2006 growth
  and room nights score BEAR on every date.
- **Drawdowns:** the maximum drawdown within two years is -20% to -34%. The three-year windows of 2017 end in 2020: none cleared or beat SPY.

# 2018-2021 (209 dates, 2018-01-05 to 2021-12-31)

Scored on 2026-12-23, after the batch's build, validation outputs, README section and firewall result were committed and pushed. All horizons
to three years are closed. Same definitions as above. Tables from `retro/generators/bkng/findings_tables.py 2018,2019,2020,2021`.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-11-07) | 39 | -17.0% | -44.8% to +13.3% | 0 | 0 | -11.3% | 39 |
| class RICH, legacy tier WATCHLIST (2018-08-17 to 2018-12-14) | 11 | +2.1% | -14.4% to +16.0% | 0 | 0 | -3.9% | 11 |
| class RICH, legacy tier ACCUMULATE (2018-12-21 to 2018-12-28) | 2 | +26.6% | +24.6% to +26.6% | 0 | 0 | +6.4% | 2 |
| FY17E on FY16's $42.65 (no guide) (2018-01-05 to 2018-02-23) | 8 | +7.6% | -1.5% to +13.3% | 0 | 0 | +0.6% | 8 |
| FY18E on FY17's $46.86 (no guide) (2018-03-01 to 2018-12-28) | 44 | -14.7% | -44.8% to +26.6% | 0 | 0 | -10.2% | 44 |
| latest print Q3 2017 (2018-01-05 to 2018-02-23) | 8 | +7.6% | -1.5% to +13.3% | 0 | 0 | +0.6% | 8 |
| latest print Q4 2017 (2018-03-01 to 2018-05-04) | 10 | -33.8% | -44.8% to -16.4% | 0 | 0 | -11.3% | 10 |
| latest print Q1 2018 (2018-05-11 to 2018-08-03) | 13 | -21.4% | -31.9% to -13.8% | 0 | 0 | -14.1% | 13 |
| latest print Q2 2018 (2018-08-10 to 2018-11-02) | 13 | -6.8% | -15.6% to +2.1% | 0 | 0 | -7.1% | 13 |
| latest print Q3 2018 (2018-11-07 to 2018-12-28) | 8 | +14.5% | -10.7% to +26.6% | 0 | 0 | -3.9% | 8 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +1.7% to +44.8%

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2019-01-04 to 2019-01-11) | 2 | +33.3% | +26.0% to +33.3% | 1 | 0 | +4.7% | 1 |
| class RICH, legacy tier WATCHLIST (2019-01-18 to 2019-02-22) | 6 | +12.2% | +8.4% to +23.0% | 0 | 0 | -4.8% | 6 |
| class CHEAP, legacy tier BUY (2019-03-01 to 2019-12-27) | 44 | +23.7% | +8.9% to +42.6% | 10 | 0 | +10.1% | 10 |
| FY18E on FY17's $46.86 (no guide) (2019-01-04 to 2019-02-22) | 8 | +20.4% | +8.4% to +33.3% | 1 | 0 | -3.0% | 7 |
| FY19E on FY18's $83.26 (no guide) (2019-03-01 to 2019-12-27) | 44 | +23.7% | +8.9% to +42.6% | 10 | 0 | +10.1% | 10 |
| latest print Q3 2018 (2019-01-04 to 2019-02-22) | 8 | +20.4% | +8.4% to +33.3% | 1 | 0 | -3.0% | 7 |
| latest print Q4 2018 (2019-03-01 to 2019-05-03) | 10 | +34.8% | +29.6% to +39.2% | 7 | 0 | +4.1% | 7 |
| latest print Q1 2019 (2019-05-10 to 2019-08-02) | 13 | +20.4% | +9.9% to +42.6% | 2 | 0 | +10.5% | 2 |
| latest print Q2 2019 (2019-08-09 to 2019-11-01) | 13 | +17.1% | +10.9% to +27.4% | 0 | 0 | +10.0% | 0 |
| latest print Q3 2019 (2019-11-08 to 2019-12-27) | 8 | +15.5% | +8.9% to +40.5% | 1 | 0 | +19.7% | 1 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -17.3% to +48.2%

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2020-01-03 to 2020-12-24) | 51 | +17.3% | -7.7% to +92.4% | 12 | 6 | +27.4% | 12 |
| class FAIR, legacy tier BUY (2020-12-04 to 2020-12-04) | 1 | -1.9% | -1.9% to -1.9% | 0 | 0 | -2.1% | 0 |
| class RICH, legacy tier BUY (2020-12-31 to 2020-12-31) | 1 | -9.5% | -9.5% to -9.5% | 0 | 0 | -7.5% | 1 |
| FY19E on FY18's $83.26 (no guide) (2020-01-03 to 2020-02-21) | 8 | +27.9% | +16.3% to +35.7% | 1 | 1 | +17.5% | 1 |
| FY20E on FY19's $111.82 (no guide) (2020-02-28 to 2020-12-31) | 45 | +11.1% | -9.5% to +92.4% | 11 | 5 | +30.8% | 12 |
| latest print Q3 2019 (2020-01-03 to 2020-02-21) | 8 | +27.9% | +16.3% to +35.7% | 1 | 1 | +17.5% | 1 |
| latest print Q4 2019 (2020-02-28 to 2020-05-01) | 10 | +52.6% | +23.1% to +92.4% | 8 | 3 | +63.7% | 8 |
| latest print Q1 2020 (2020-05-08 to 2020-07-31) | 13 | +25.3% | -1.9% to +53.4% | 3 | 2 | +39.7% | 3 |
| latest print Q2 2020 (2020-08-07 to 2020-10-30) | 13 | +0.7% | -7.3% to +19.2% | 0 | 0 | +25.5% | 0 |
| latest print Q3 2020 (2020-11-06 to 2020-12-31) | 9 | -3.3% | -9.5% to +5.1% | 0 | 0 | -0.6% | 1 |
3y (53 dates with one): 41 of 53 cleared, 47 beat SPY; range -1.6% to +116.6%

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2021-01-08 to 2021-04-30) | 13 | +7.4% | -4.5% to +13.6% | 0 | 10 | -12.1% | 3 |
| class CHEAP, legacy tier BUY (2021-01-15 to 2021-12-31) | 39 | +25.4% | +8.6% to +57.4% | 16 | 38 | +3.1% | 38 |
| FY20E on FY19's $111.82 (no guide) (2021-01-08 to 2021-02-19) | 7 | +9.2% | -4.5% to +26.8% | 0 | 4 | -3.3% | 5 |
| FY21E on FY19's $111.82 (no guide) (2021-02-26 to 2021-12-31) | 45 | +20.6% | +3.3% to +57.4% | 16 | 44 | +1.4% | 36 |
| latest print Q3 2020 (2021-01-08 to 2021-02-19) | 7 | +9.2% | -4.5% to +26.8% | 0 | 4 | -3.3% | 5 |
| latest print Q4 2020 (2021-02-26 to 2021-04-30) | 10 | +7.6% | +3.3% to +13.6% | 0 | 9 | -12.2% | 1 |
| latest print Q1 2021 (2021-05-07 to 2021-07-30) | 13 | +17.8% | +9.7% to +38.3% | 3 | 13 | -3.9% | 13 |
| latest print Q2 2021 (2021-08-06 to 2021-10-29) | 13 | +32.0% | +13.4% to +47.4% | 6 | 13 | +5.1% | 13 |
| latest print Q3 2021 (2021-11-05 to 2021-12-31) | 9 | +46.4% | +9.2% to +57.4% | 7 | 9 | +17.0% | 9 |
3y (52 dates with one): 43 of 52 cleared, 52 beat SPY; range +40.3% to +147.8%

## What the outcomes of 2018-2021 say (hypotheses only)

- **The calls held on 123 of 209 dates, less than one fixed answer would have.** Always RICH would have held 138 times and always CHEAP 71. 39 dates cleared the
  two-year hurdle and 54 beat SPY. The median two-year return is +14.5%, from -44.8% (2018-03-23, whose window ends in the crash) to +92.4% (2020-04-03).
  Over three years 84 cleared and 99 beat SPY.
- **RICH held 63 of 74, CHEAP 60 of 134, the one FAIR date did not.** The medians still follow the label (about -1% for RICH, +21% for CHEAP).
- **2018: RICH on all 52 dates and all 52 held** (none cleared the hurdle or beat SPY). Two things helped it that the model did not know: the windows of 2018 end in
  2020, and $46.86 holds the Tax Act. On the derived $73.80, 41 of the range's RICH dates would have been FAIR or CHEAP.
- **CHEAP failed on most of 2019.** From 2019-03-01 to 2020-02-21 it held 11 of 52 times. The class turned from RICH to CHEAP in one week
  because the EPS stepped from $46.86 to $83.26, not because the price fell. Hypothesis: a class change that comes from an EPS step alone deserves less trust than one that comes
  from the price. Test it on other tickers with a distorted base year.
- **CHEAP worked in the crash and stopped working after it.** The ten dates from 2020-02-28 to 2020-05-01 held 8 times (median +53%), but only 3 beat SPY: the market
  rebounded faster than travel. From May to December 2020 CHEAP held 3 of 34 times. The $111.82 of 2019 was then an anchor no longer earned.
- **The last 22 dates held every time** (median +36%, all beat SPY), on a BASE rate of +245% and +80% a year against the lockdown quarters. The label was right for a
  reason that says nothing about the method: with such a BASE nearly any price reads as cheap.
- **The ten RICH dates of the Q4 2020 print held once:** nine beat SPY (median +7%) while none cleared the hurdle.
- **The adjusted gap ranked returns best** (rank correlation +0.77 over the four years; +0.77, +0.63, +0.86 and +0.73 by year), then Ratio B (-0.63) and the
  P/E percentile (-0.56, against -0.94 in 2014-2017). So the order of the dates carried more than the class line drawn through them.
  Overlapping weekly windows on one stock, all crossing the same pandemic, are far fewer than 209 independent readings.
- **The legacy tier:** AVOID -17% (39 dates, all held), WATCHLIST +11%, BUY +19% (149 dates, 64 held). BUY stood on every date from March 2019 and stopped separating anything.
- **Drawdowns:** the maximum drawdown within two years is -27% to -48%.
