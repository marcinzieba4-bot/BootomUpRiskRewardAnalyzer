# BKNG retrospective findings (hindsight)

Patterns seen in `outcome.json` for the BKNG weekly dates: 105 from 2008-01-04 to 2009-12-31, all priceline.com Incorporated (Nasdaq: PCLN).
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

## What the outcomes say (hypotheses only)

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
