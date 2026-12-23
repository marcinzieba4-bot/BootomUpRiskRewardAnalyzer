# BKNG retrospective findings (hindsight)

Patterns seen in `outcome.json` for the BKNG weekly dates: 105 from 2008-01-04 to 2009-12-31, all priceline.com Incorporated (Nasdaq: PCLN).
The 209 dates of 2010-2013 have their own part at the end; the text up to there covers 2008-2009 only.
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
