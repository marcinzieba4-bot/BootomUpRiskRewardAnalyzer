# MNST retrospective findings (hindsight)

Patterns seen in `outcome.json` for the MNST weekly dates: 105 from 2008-01-04 to 2009-12-31, all Hansen Natural Corporation (Nasdaq:
HANS; MNST is the series key). They are **labels and hypotheses**: never feed them back into the method or the fact sheet, and never into
another ticker's models. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result
were committed and pushed (553d20f7b6, dca883064f, fcb6308e79, e80f182a39, dbdc4ba3fb), on 2026-12-03. The one-line 2026 profile that
`retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today DURABLE, risk 2, "Monster: energy drinks with Coca-Cola
distribution; ~41x earnings") was first seen there, after every model had been built, validated and committed. Every date has its
6-month, 1-, 2- and 3-year horizons. No dividend. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should
clear the hurdle or beat the benchmark (SPY), RICH should miss the hurdle and lag it, FAIR sits between. Tables from
`retro/generators/mnst/findings_tables.py 2008,2009`.

## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-02-22) | 8 | -2.1% | -7.5% to +0.3% | 0 | 8 | -13.8% | 0 |
| class RICH, legacy tier WATCHLIST (2008-02-29 to 2008-02-29) | 1 | +0.2% | +0.2% to +0.2% | 0 | 1 | -13.7% | 0 |
| class RICH, legacy tier ACCUMULATE (2008-03-07 to 2008-03-20) | 3 | +8.3% | +2.1% to +11.0% | 0 | 3 | -7.0% | 0 |
| class FAIR, legacy tier BUY (2008-03-28 to 2008-10-10) | 20 | +36.3% | +15.7% to +90.1% | 12 | 20 | +28.9% | 0 |
| class FAIR, legacy tier ACCUMULATE (2008-04-04 to 2008-06-13) | 3 | +13.8% | +13.6% to +15.2% | 0 | 3 | +7.1% | 0 |
| class CHEAP, legacy tier BUY (2008-08-01 to 2008-11-21) | 8 | +107.0% | +84.4% to +144.7% | 8 | 8 | +69.1% | 8 |
| class RICH, legacy tier BUY (2008-08-22 to 2008-12-31) | 10 | +58.0% | +46.9% to +82.8% | 10 | 10 | +32.4% | 0 |
| FY07E on FY06's $0.99 (no guide) (2008-01-04 to 2008-02-22) | 8 | -2.1% | -7.5% to +0.3% | 0 | 8 | -13.8% | 0 |
| FY08E on FY07's $1.51 (no guide) (2008-02-29 to 2008-12-31) | 45 | +54.9% | +0.2% to +144.7% | 30 | 45 | +31.9% | 8 |
| latest print Q3 2007 (2008-01-04 to 2008-02-22) | 8 | -2.1% | -7.5% to +0.3% | 0 | 8 | -13.8% | 0 |
| latest print Q4 2007 (2008-02-29 to 2008-05-02) | 10 | +20.6% | +0.2% to +29.2% | 0 | 10 | +3.9% | 0 |
| latest print Q1 2008 (2008-05-09 to 2008-08-01) | 13 | +33.0% | +13.6% to +84.4% | 8 | 13 | +27.9% | 1 |
| latest print Q2 2008 (2008-08-08 to 2008-10-31) | 13 | +84.8% | +46.9% to +144.7% | 13 | 13 | +54.9% | 4 |
| latest print Q3 2008 (2008-11-07 to 2008-12-31) | 9 | +78.5% | +57.4% to +115.1% | 9 | 9 | +45.5% | 3 |
3y (53 dates with one): 41 of 53 cleared, 53 beat SPY; range +23.5% to +335.4%

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2009-01-09 to 2009-02-20) | 6 | +66.8% | +60.3% to +68.9% | 6 | 4 | +36.1% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-02-06 to 2009-11-27) | 16 | +148.0% | +57.3% to +183.5% | 16 | 16 | +84.6% | 0 |
| class RICH, legacy tier WATCHLIST (2009-02-27 to 2009-12-31) | 25 | +139.9% | +49.7% to +177.3% | 25 | 20 | +77.3% | 0 |
| class RICH, legacy tier AVOID (2009-04-24 to 2009-05-22) | 5 | +61.0% | +52.2% to +77.0% | 5 | 4 | +20.5% | 0 |
| FY08E on FY07's $1.51 (no guide) (2009-01-09 to 2009-02-20) | 7 | +64.6% | +57.3% to +68.9% | 7 | 5 | +35.0% | 0 |
| FY09E on FY08's $1.11 (no guide) (2009-02-27 to 2009-12-31) | 45 | +140.8% | +49.7% to +183.5% | 45 | 39 | +78.2% | 0 |
| latest print Q3 2008 (2009-01-09 to 2009-02-20) | 7 | +64.6% | +57.3% to +68.9% | 7 | 5 | +35.0% | 0 |
| latest print Q4 2008 (2009-02-27 to 2009-05-01) | 10 | +64.1% | +49.7% to +77.3% | 10 | 5 | +31.3% | 0 |
| latest print Q1 2009 (2009-05-08 to 2009-07-31) | 13 | +135.0% | +52.2% to +183.5% | 13 | 12 | +70.7% | 0 |
| latest print Q2 2009 (2009-08-07 to 2009-10-30) | 13 | +147.7% | +110.4% to +163.4% | 13 | 13 | +79.7% | 0 |
| latest print Q3 2009 (2009-11-06 to 2009-12-31) | 9 | +159.2% | +139.9% to +177.3% | 9 | 9 | +97.9% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +119.4% to +408.6%

## What the outcomes say (hypotheses only)

- **The calls held on 8 of 105 dates: every CHEAP date and no other.** The 8 CHEAP dates (2008-08-01 to 2008-11-21) returned +84% to +145%
  over two years. The 23 FAIR dates all beat SPY and 12 cleared the hurdle; the 74 RICH dates cleared the hurdle on 62 and beat SPY on 66.
  Only the 12 RICH dates of January to March 2008 (41-42x FY06's EPS, then about 27x FY07's) missed the hurdle (-7.5% to +11.0%), and even
  they beat SPY, so the RICH call failed there too by its own definition. Scenario landing: BULL on 72 dates, BASE on 33.
- **RICH meant "above the 1998-2007 own-history median of 13-15x", and that history was a different company.** The ten-year window holds
  the years when Hansen was a small juice and soda company trading at 4-21x; the energy drink business that the 2008-2009 earnings come
  from is mostly 2003 on. The point-in-time sensitivity run showed a five-year window moves 75 classes (RICH to CHEAP 33, RICH to FAIR
  19, FAIR to CHEAP 23): the window rule, not a reading, decided most of the failed RICH calls. Hypothesis for the live model: for a
  company whose business mix changed inside the window, its own-history percentiles mislead; test on other tickers whose business changed
  within the decade (NFLX's DVD-to-streaming years, AVGO) before acting.
- **2009's RICH dates rested on FY2008's GAAP $1.11, depressed by the $118.1M distributor termination obligations, and on no guide.**
  With no EPS guide, the rollover rule kept the last full year's EPS all year; FY2008 at a derived $1.86 moved 15 classes of 2009 (RICH to
  FAIR or CHEAP) in the sensitivity run, and the 2009 dates returned +50% to +184%. Hypothesis: a one-off of 30-45% of a year's pre-tax
  income, under the one-off test's half, still distorts the rollover anchor for a company that gives no guide; test where another ticker
  without guidance has a large one-off below the test's line.
- **The CHEAP dates rest on price and the signals together.** They sit in August and October-November 2008, when the price fell to
  $21-29 against FY07's $1.51 and BASE still ran on 2008's +15% quarterly net sales growth; in the sensitivity run every data signal at
  its BEAR value moves 7 of the 8 out of CHEAP (6 to RICH, 1 to FAIR). Hypothesis: with no guide, BASE on the latest quarter's growth
  carried the calls that held; test on other tickers that guide nothing.
