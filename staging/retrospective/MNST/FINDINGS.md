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

# MNST 2010-2013 findings (hindsight)

209 weekly dates, 2010-01-08 to 2013-12-31: Hansen Natural Corporation (HANS) to 2012-01-06, Monster Beverage Corporation (HANS on
2012-01-06, MNST from 2012-01-13). Scored only after the build, validation outputs, README section and firewall result were committed
and pushed (115327a213, 6f2051a64e, 69719ea48e, 83b4d14613), on 2026-12-03; the 2008-2009 findings above and the earlier outcomes were
first opened after that. Labels and hypotheses only: never inputs to the method, the fact sheet or another ticker. Every date has its
2- and 3-year horizons; the 15%/yr hurdle is +32.2% over two years. Tables from `retro/generators/mnst/findings_tables.py
2010,2011,2012,2013` (the 2-year returns run to 2015, through the 2014-2015 Coca-Cola transaction, which no model knew of).

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2010-01-08 to 2010-02-19) | 7 | +163.7% | +136.7% to +179.7% | 7 | 7 | +98.1% | 0 |
| class FAIR, legacy tier BUY (2010-02-26 to 2010-12-31) | 35 | +149.4% | +68.7% to +284.2% | 35 | 35 | +128.1% | 0 |
| class RICH, legacy tier BUY (2010-05-14 to 2010-07-30) | 10 | +266.6% | +207.6% to +298.3% | 10 | 10 | +160.4% | 0 |
| FY09E on FY08's $1.11 (no guide) (2010-01-08 to 2010-02-19) | 7 | +163.7% | +136.7% to +179.7% | 7 | 7 | +98.1% | 0 |
| FY10E on FY09's $2.21 (no guide) (2010-02-26 to 2010-12-31) | 45 | +178.1% | +68.7% to +298.3% | 45 | 45 | +142.1% | 0 |
| latest print Q3 2009 (2010-01-08 to 2010-02-19) | 7 | +163.7% | +136.7% to +179.7% | 7 | 7 | +98.1% | 0 |
| latest print Q4 2009 (2010-02-26 to 2010-04-30) | 10 | +185.5% | +171.2% to +204.6% | 10 | 10 | +102.2% | 0 |
| latest print Q1 2010 (2010-05-07 to 2010-07-30) | 13 | +263.3% | +207.6% to +298.3% | 13 | 13 | +153.8% | 0 |
| latest print Q2 2010 (2010-08-06 to 2010-10-29) | 13 | +140.4% | +77.0% to +195.5% | 13 | 13 | +147.2% | 0 |
| latest print Q3 2010 (2010-11-05 to 2010-12-31) | 9 | +94.5% | +68.7% to +115.4% | 9 | 9 | +124.2% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +115.9% to +215.3%

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2011-01-07 to 2011-05-13) | 9 | +72.1% | +61.9% to +87.6% | 9 | 9 | +109.0% | 0 |
| class RICH, legacy tier BUY (2011-02-25 to 2011-04-29) | 10 | +70.7% | +56.3% to +77.3% | 10 | 10 | +96.8% | 0 |
| class FAIR, legacy tier ACCUMULATE (2011-05-20 to 2011-07-29) | 8 | +58.2% | +45.6% to +73.8% | 8 | 8 | +53.5% | 0 |
| class RICH, legacy tier WATCHLIST (2011-07-01 to 2011-12-30) | 17 | +25.3% | +16.8% to +47.2% | 5 | 1 | +17.3% | 12 |
| class RICH, legacy tier ACCUMULATE (2011-07-08 to 2011-11-25) | 8 | +49.7% | +34.6% to +67.1% | 8 | 4 | +34.3% | 0 |
| FY10E on FY09's $2.21 (no guide) (2011-01-07 to 2011-02-18) | 7 | +72.1% | +67.3% to +87.6% | 7 | 7 | +113.5% | 0 |
| FY11E on FY10's $2.28 (no guide) (2011-02-25 to 2011-12-30) | 45 | +48.7% | +16.8% to +77.3% | 33 | 25 | +34.5% | 12 |
| latest print Q3 2010 (2011-01-07 to 2011-02-18) | 7 | +72.1% | +67.3% to +87.6% | 7 | 7 | +113.5% | 0 |
| latest print Q4 2010 (2011-02-25 to 2011-04-29) | 10 | +70.7% | +56.3% to +77.3% | 10 | 10 | +96.8% | 0 |
| latest print Q1 2011 (2011-05-06 to 2011-07-29) | 13 | +58.2% | +45.5% to +73.8% | 13 | 13 | +52.9% | 0 |
| latest print Q2 2011 (2011-08-05 to 2011-10-28) | 13 | +30.0% | +16.8% to +67.1% | 6 | 2 | +24.7% | 7 |
| latest print Q3 2011 (2011-11-04 to 2011-12-30) | 9 | +29.9% | +18.7% to +47.2% | 4 | 0 | +17.3% | 5 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +62.6% to +166.2%

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2012-01-06 to 2012-08-03) | 25 | +2.8% | -6.4% to +43.8% | 4 | 0 | -3.2% | 21 |
| class RICH, legacy tier ACCUMULATE (2012-02-24 to 2012-10-12) | 14 | +53.2% | +17.7% to +67.5% | 10 | 8 | +14.6% | 4 |
| class RICH, legacy tier AVOID (2012-06-08 to 2012-06-15) | 2 | -10.3% | -12.4% to -10.3% | 0 | 0 | -16.7% | 2 |
| class FAIR, legacy tier BUY (2012-10-19 to 2012-10-19) | 1 | +72.7% | +72.7% to +72.7% | 1 | 1 | +33.4% | 0 |
| class CHEAP, legacy tier BUY (2012-10-26 to 2012-11-02) | 2 | +129.1% | +113.5% to +129.1% | 2 | 2 | +65.2% | 2 |
| class RICH, legacy tier BUY (2012-11-09 to 2012-12-28) | 8 | +115.5% | +96.9% to +139.5% | 8 | 8 | +54.0% | 0 |
| FY11E on FY10's $2.28 (no guide) (2012-01-06 to 2012-02-10) | 6 | +32.3% | +26.0% to +43.8% | 3 | 0 | +9.0% | 3 |
| FY11E on FY10's $1.14 (no guide) (2012-02-17 to 2012-02-17) | 1 | +34.6% | +34.6% to +34.6% | 1 | 0 | +9.9% | 0 |
| FY12E on FY11's $1.53 (no guide) (2012-02-24 to 2012-12-28) | 45 | +26.3% | -12.4% to +139.5% | 21 | 19 | +1.2% | 26 |
| latest print Q3 2011 (2012-01-06 to 2012-02-17) | 7 | +32.3% | +26.0% to +43.8% | 4 | 0 | +9.0% | 3 |
| latest print Q4 2011 (2012-02-24 to 2012-05-04) | 11 | +11.9% | -1.5% to +32.2% | 1 | 0 | -1.7% | 10 |
| latest print Q1 2012 (2012-05-11 to 2012-08-03) | 13 | -2.7% | -12.4% to +4.4% | 0 | 0 | -12.0% | 13 |
| latest print Q2 2012 (2012-08-10 to 2012-11-02) | 13 | +64.1% | +28.0% to +129.1% | 12 | 11 | +23.3% | 3 |
| latest print Q3 2012 (2012-11-09 to 2012-12-28) | 8 | +115.5% | +96.9% to +139.5% | 8 | 8 | +54.0% | 0 |
3y (52 dates with one): 52 of 52 cleared, 51 beat SPY; range +61.4% to +229.3%

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2013-01-04 to 2013-12-13) | 31 | +137.9% | +103.7% to +158.2% | 31 | 31 | +86.2% | 0 |
| class FAIR, legacy tier BUY (2013-03-01 to 2013-11-29) | 12 | +156.7% | +143.8% to +178.6% | 12 | 12 | +128.2% | 0 |
| class CHEAP, legacy tier BUY (2013-03-08 to 2013-04-05) | 5 | +183.5% | +173.1% to +189.0% | 5 | 5 | +89.6% | 5 |
| class RICH, legacy tier ACCUMULATE (2013-07-19 to 2013-12-31) | 5 | +120.9% | +120.2% to +134.2% | 5 | 5 | +101.0% | 0 |
| FY12E on FY11's $1.53 (no guide) (2013-01-04 to 2013-02-22) | 8 | +145.4% | +108.4% to +155.4% | 8 | 8 | +72.4% | 0 |
| FY13E on FY12's $1.86 (no guide) (2013-03-01 to 2013-12-31) | 45 | +143.0% | +103.7% to +189.0% | 45 | 45 | +93.0% | 5 |
| latest print Q3 2012 (2013-01-04 to 2013-02-22) | 8 | +145.4% | +108.4% to +155.4% | 8 | 8 | +72.4% | 0 |
| latest print Q4 2012 (2013-03-01 to 2013-05-03) | 10 | +178.6% | +143.8% to +189.0% | 10 | 10 | +87.3% | 5 |
| latest print Q1 2013 (2013-05-10 to 2013-08-02) | 13 | +131.5% | +103.7% to +142.3% | 13 | 13 | +83.1% | 0 |
| latest print Q2 2013 (2013-08-09 to 2013-11-01) | 13 | +143.0% | +129.1% to +158.2% | 13 | 13 | +122.5% | 0 |
| latest print Q3 2013 (2013-11-08 to 2013-12-31) | 9 | +148.5% | +120.2% to +172.4% | 9 | 9 | +118.8% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +96.3% to +199.9%

## What the 2010-2013 outcomes say (hypotheses only)

- **The calls held on 46 of 209 dates: all 7 CHEAP dates and 39 of the 137 RICH ones; no FAIR date "held", as all 65 cleared the
  hurdle and beat SPY.** CHEAP (2012-10-26, 2012-11-02, 2013-03-08 to 2013-04-05) returned +113% to +189% over two years. FAIR returned
  +46% to +284%. RICH returned -12% to +298%: 98 of 137 cleared the hurdle and 84 beat SPY, so RICH failed again on most dates.
- **RICH held only where the price was highest against the last full year: September 2011 to August 2012** (37-51x the rollover EPS,
  against a window median of 17-19x). Those 39 dates returned -12% to +31% and lagged SPY; the RICH dates of 2010 (17-24x) and 2013
  (29-36x) returned +100% to +300%. Hypothesis: the price-to-history gap carries information only at its extreme for a company that grew
  out of its own history; the ten-year median of a juice-and-soda past (the 2008-2009 hypothesis) again set the bar too low, and a
  five-year window (124 classes in the sensitivity run) would have moved most of the failed RICH calls to FAIR or CHEAP. Test on other
  tickers whose business changed inside the window before acting.
- **BASE on the latest quarter swung the class on transitory quarters.** Q1 2010's -2.5% (against Q4 2009's advance purchases, which the
  release estimated) set RICH on dates that then returned +207% to +298%; the class followed the quarter's comparison, not the business.
  Hypothesis: with no guide, a quarter its own release flags as distorted by timing deserves a smoothed BASE (e.g. two quarters); a rule
  change would be a new method version, not a fix to this batch.
- **The 2008 termination-obligation call faded:** FY2008 at a derived $1.86 moved 28 classes in the sensitivity run, but FY2008 left the
  P/E anchor with the Q4 2009 print; only the window's history carried it.
- Scenario landing over two years: BULL on 172 dates, BASE on 37 (none BEAR); the BASE dates fall between 2010-11-05 and 2012-08-10.

# MNST 2014-2017 findings (hindsight)

208 weekly dates, 2014-01-10 to 2017-12-29: Monster Beverage Corporation (MNST), from 2015-06-12 the successor issuer of the holding
company reorganization (same name, symbol and CIK). Scored only after the build, validation outputs, README section and firewall result
were committed and pushed, on 2026-12-04; the 2008-2013 findings above and the earlier outcomes were first opened after that. Labels and
hypotheses only: never inputs to the method, the fact sheet or another ticker. Every date has its 2- and 3-year horizons; the 15%/yr
hurdle is +32.2% over two years. Tables from `retro/generators/mnst/findings_tables.py 2014,2015,2016,2017`.
## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2014-01-10 to 2014-02-21) | 7 | +98.9% | +70.6% to +113.4% | 7 | 7 | +99.2% | 0 |
| class RICH, legacy tier WATCHLIST (2014-02-28 to 2014-08-08) | 10 | +116.9% | +74.4% to +128.9% | 10 | 10 | +99.6% | 0 |
| class FAIR, legacy tier WATCHLIST (2014-03-14 to 2014-07-18) | 11 | +102.2% | +88.4% to +129.4% | 11 | 11 | +104.4% | 0 |
| class FAIR, legacy tier ACCUMULATE (2014-04-11 to 2014-08-01) | 3 | +138.9% | +106.5% to +147.0% | 3 | 3 | +118.5% | 0 |
| class RICH, legacy tier AVOID (2014-08-15 to 2014-12-26) | 20 | +54.2% | +13.6% to +84.3% | 12 | 20 | +52.9% | 0 |
| FY13E on FY12's $1.86 (no guide) (2014-01-10 to 2014-02-21) | 7 | +98.9% | +70.6% to +113.4% | 7 | 7 | +99.2% | 0 |
| FY14E on FY13's $1.95 (no guide) (2014-02-28 to 2014-12-26) | 44 | +88.4% | +13.6% to +147.0% | 36 | 44 | +93.1% | 0 |
| latest print Q3 2013 (2014-01-10 to 2014-02-21) | 7 | +98.9% | +70.6% to +113.4% | 7 | 7 | +99.2% | 0 |
| latest print Q4 2013 (2014-02-28 to 2014-05-02) | 10 | +91.7% | +74.4% to +121.1% | 10 | 10 | +104.4% | 0 |
| latest print Q1 2014 (2014-05-09 to 2014-08-01) | 13 | +123.6% | +112.9% to +147.0% | 13 | 13 | +103.2% | 0 |
| latest print Q2 2014 (2014-08-08 to 2014-10-31) | 13 | +64.2% | +42.7% to +128.9% | 13 | 13 | +59.8% | 0 |
| latest print Q3 2014 (2014-11-07 to 2014-12-26) | 8 | +22.6% | +13.6% to +26.4% | 0 | 8 | +34.5% | 0 |
3y (51 dates with one): 51 of 51 cleared, 51 beat SPY; range +60.3% to +144.4%
## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +13.2% | -10.5% to +31.7% | 0 | 3 | +5.0% | 50 |
| FY14E on FY13's $1.95 (no guide) (2015-01-02 to 2015-02-20) | 8 | +10.6% | +7.9% to +23.0% | 0 | 1 | +21.3% | 7 |
| FY15E on FY14's $2.77 (no guide) (2015-02-27 to 2015-12-31) | 45 | +14.9% | -10.5% to +31.7% | 0 | 2 | +4.1% | 43 |
| latest print Q3 2014 (2015-01-02 to 2015-02-20) | 8 | +10.6% | +7.9% to +23.0% | 0 | 1 | +21.3% | 7 |
| latest print Q4 2014 (2015-02-27 to 2015-05-01) | 10 | +2.0% | -10.5% to +3.2% | 0 | 0 | +3.9% | 10 |
| latest print Q1 2015 (2015-05-08 to 2015-07-31) | 13 | +11.6% | +4.4% to +22.1% | 0 | 2 | +7.1% | 11 |
| latest print Q2 2015 (2015-08-07 to 2015-10-30) | 13 | +21.5% | +6.3% to +28.0% | 0 | 0 | +5.8% | 13 |
| latest print Q3 2015 (2015-11-06 to 2015-12-31) | 9 | +26.1% | +14.9% to +31.7% | 0 | 0 | +0.8% | 9 |
3y (53 dates with one): 8 of 53 cleared, 8 beat SPY; range -3.3% to +74.2%
## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +19.1% | -1.0% to +57.1% | 13 | 11 | +20.7% | 37 |
| FY15E on FY14's $2.77 (no guide) (2016-01-08 to 2016-02-19) | 7 | +51.7% | +33.2% to +57.1% | 7 | 3 | +18.4% | 0 |
| FY16E on FY15's $2.84 (no guide) (2016-02-26 to 2016-11-04) | 37 | +15.6% | -1.0% to +51.0% | 3 | 3 | +18.3% | 34 |
| FY16E on FY15's $0.947 (no guide) (2016-11-11 to 2016-12-30) | 8 | +30.4% | +5.8% to +35.6% | 3 | 5 | +31.6% | 3 |
| latest print Q3 2015 (2016-01-08 to 2016-02-19) | 7 | +51.7% | +33.2% to +57.1% | 7 | 3 | +18.4% | 0 |
| latest print Q4 2015 (2016-02-26 to 2016-04-22) | 9 | +28.9% | +26.1% to +51.0% | 3 | 3 | +27.3% | 6 |
| latest print Q1 2016 (2016-04-29 to 2016-07-29) | 14 | +8.5% | -1.0% to +16.9% | 0 | 0 | +12.1% | 14 |
| latest print Q2 2016 (2016-08-05 to 2016-10-28) | 13 | +15.9% | +6.2% to +22.7% | 0 | 0 | +19.7% | 13 |
| latest print Q3 2016 (2016-11-04 to 2016-12-30) | 9 | +27.8% | +5.8% to +35.6% | 3 | 5 | +30.8% | 4 |
3y (52 dates with one): 0 of 52 cleared, 1 beat SPY; range +5.1% to +51.3%
## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +18.4% | -5.7% to +35.9% | 7 | 19 | +12.2% | 33 |
| FY16E on FY15's $0.947 (no guide) (2017-01-06 to 2017-02-24) | 8 | +32.0% | +9.1% to +35.9% | 3 | 7 | +29.1% | 1 |
| FY17E on FY16's $1.19 (no guide) (2017-03-03 to 2017-12-29) | 44 | +15.3% | -5.7% to +34.8% | 4 | 12 | +10.8% | 32 |
| latest print Q3 2016 (2017-01-06 to 2017-02-24) | 8 | +32.0% | +9.1% to +35.9% | 3 | 7 | +29.1% | 1 |
| latest print Q4 2016 (2017-03-03 to 2017-04-28) | 9 | +21.6% | +14.0% to +34.8% | 1 | 4 | +22.0% | 5 |
| latest print Q1 2017 (2017-05-05 to 2017-08-04) | 14 | +25.8% | +18.4% to +33.4% | 3 | 8 | +14.5% | 6 |
| latest print Q2 2017 (2017-08-10 to 2017-11-03) | 13 | +2.2% | -2.5% to +12.8% | 0 | 0 | +4.0% | 13 |
| latest print Q3 2017 (2017-11-10 to 2017-12-29) | 8 | -4.9% | -5.7% to +0.4% | 0 | 0 | -6.6% | 8 |
3y (52 dates with one): 9 of 52 cleared, 41 beat SPY; range +14.5% to +60.1%

## What the 2014-2017 outcomes say (hypotheses only)

- **The calls held on 120 of 208 dates, none in 2014.** All 51 dates of 2014 (RICH 37, FAIR 14) cleared the hurdle and beat SPY, +14% to
  +147% over two years; the 31 dates to 2014-08-08 returned +71% to +147%. The 2014-08-14 announcement of the Coca-Cola transaction
  (close $69.45 on 2014-08-08, $93.49 on 2014-08-15) and the re-rating that followed are the event the models could not see: a pending
  deal is text until it closes, and none of the 2014 inputs carried it. FAIR (+88% to +147%) did better than RICH, so the class order
  held while the level failed.
- **From 2015 RICH held on most dates** (50 of 53 in 2015, 37 of 52 in 2016, 33 of 52 in 2017): two-year returns of -11% to +57%,
  medians +13% to +19%, at 40-55x the last full year's EPS. The failures cluster in January-February 2016 (0 of 7 held) and January-July
  2017 (12 of 31 held), each at the low end of the series' P/E against its window; the 2010-2013 findings name the same price-to-history
  pattern.
- **The FAIR window of 2014 rested on BASE** (Q4 2013's +14.7%, Q1 2014's +10.7%): the signals at BEAR move it back to RICH (14 classes),
  so the one call that ordered the outcomes correctly was the latest quarter's growth, not the multiple.
- **The batch's own readings moved no class** (the identified items, the accelerated deferred revenue, the 10-Q gross sales), so none of
  them can explain any outcome here.
- Scenario landing over two years: BULL on 205 dates, BASE on 3 (none BEAR). Test the deal-blindness point on other tickers with a
  transformative announced transaction before acting; any rule change would be a new method version.

# MNST 2018-2021: HINDSIGHT (outcomes are labels, never inputs)

Written after the 2018-2021 build, its validation, README section ("MNST 2018-2021"), controls, firewall and scans were committed and
pushed (commits up to e74e7e28), in the session that built the batch, without opening the 2008-2017 outcomes or findings (this section is
appended without reading the earlier ones). Nothing here may feed a fact sheet, a builder or a rule; a pattern below is a hypothesis for
the owner, never a method change. Returns are total returns from each date's close (no dividend), the 15%/yr hurdle over two years 32.2%;
SPY is the benchmark. Tables from `retro/generators/mnst/findings_tables.py 2018,2019,2020,2021`.

**Summary.** RICH 75, FAIR 93, CHEAP 41 of 209 dates. The call held on 129 (CHEAP 38 of 41, FAIR 66 of 93, RICH 25 of 75; 2018 24 of
52, 2019 48 of 52, 2020 34 of 53, 2021 23 of 52). The stock cleared the 15%/yr two-year hurdle from 90 dates (2018 23, 2019 all 52, 2020
15, 2021 none) and beat SPY over two years from 135 (2018 37, 2019 29, 2020 17, 2021 all 52 through the 2022 market fall). The two-year
price landed at BULL on 124 dates, BASE 81, BEAR 4. Profile drift: DURABLE risk 2 then and in today's profile.

- **2018 (52 dates):** RICH on 29, the call held on 14 (all 8 of January-February 2018, at 53-58x FY16's $1.19, returned -2.6% to +9.6%);
  the WATCHLIST RICH dates of March-November returned +34.2% median and 7 of 14 cleared the hurdle. FAIR on 23 (median +31% to +55% by
  tier), the BUY tier best (+54.5%).
- **2019 (52 dates):** every date cleared the hurdle (median +43% to +66% by tier); the 11 CHEAP dates (March-April, late August, October)
  returned +49.7% to +80.0% and the call held on all of them; FAIR held on 37 of 41.
- **2020 (53 dates):** the 13 CHEAP dates of the March 2020 sell-off and June returned +17.4% to +54.7% (10 over the hurdle); the 22 RICH
  dates from the Q2 2020 print (net sales -0.9%) returned +5.5% to +22.8%, none over the hurdle, and the call held on 11.
- **2021 (52 dates):** none cleared the hurdle and every date beat SPY (the 2022 market fall); the 17 CHEAP dates from the Q2 2021 print
  (+33.6%) returned +11.5% to +31.9% (the call held on all 17 as the m12-24 average price ran 12-19% above the entry), while the RICH call
  held on none of 24 (+7.1% to +29.7%).

Hypotheses for the owner (hindsight, not rules):
- With no guide, BASE is the latest quarter's net sales growth: one quarter's swing (-0.9% in Q2 2020, +33.6% in Q2 2021, both COVID-19
  quarters) set the class for the next 13 weeks, and the classes followed the comparison base more than the business.
- The RICH call against a ten-year median of 29-33x held mainly where the multiple was extreme (January-February 2018, 53-58x on FY16's
  $1.19); at 34-47x the stock went on compounding, and in 2021 the RICH dates still beat SPY by 2-30 points.
- The batch's EPS call (FY2020 at $2.37, not GAAP $2.64) moved 24 classes of 2021, the GAAP reading toward CHEAP; with every 2021 date
  short of the hurdle and the CHEAP dates' calls holding on a relative basis, neither reading separated the 2021 outcomes clearly (a
  hypothesis from the sensitivity counts, not re-scored).

Tables (two-year horizons; "Call held" counts dates whose class was confirmed by the two-year outcome):

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-02-23) | 8 | +2.5% | -2.6% to +9.6% | 0 | 0 | -7.4% | 8 |
| class RICH, legacy tier ACCUMULATE (2018-03-02 to 2018-05-04) | 7 | +7.7% | -8.8% to +19.6% | 0 | 3 | +9.1% | 4 |
| class RICH, legacy tier WATCHLIST (2018-03-09 to 2018-11-30) | 14 | +34.2% | -2.0% to +42.1% | 7 | 11 | +6.3% | 2 |
| class FAIR, legacy tier BUY (2018-05-10 to 2018-12-28) | 6 | +54.5% | +31.4% to +85.2% | 5 | 6 | +34.4% | 0 |
| class FAIR, legacy tier ACCUMULATE (2018-06-01 to 2018-12-14) | 13 | +44.0% | +21.9% to +67.8% | 10 | 13 | +23.1% | 7 |
| class FAIR, legacy tier WATCHLIST (2018-06-29 to 2018-09-28) | 4 | +31.4% | +20.6% to +38.1% | 1 | 4 | +8.5% | 3 |
| FY17E on FY16's $1.19 (no guide) (2018-01-05 to 2018-02-23) | 8 | +2.5% | -2.6% to +9.6% | 0 | 0 | -7.4% | 8 |
| FY18E on FY17's $1.42 (no guide) (2018-03-02 to 2018-12-28) | 44 | +34.7% | -8.8% to +85.2% | 23 | 37 | +10.8% | 16 |
| latest print Q3 2017 (2018-01-05 to 2018-02-23) | 8 | +2.5% | -2.6% to +9.6% | 0 | 0 | -7.4% | 8 |
| latest print Q4 2017 (2018-03-02 to 2018-05-04) | 10 | +6.5% | -8.8% to +19.6% | 0 | 5 | +9.1% | 5 |
| latest print Q1 2018 (2018-05-10 to 2018-08-03) | 13 | +26.1% | +15.3% to +41.0% | 3 | 11 | +9.2% | 7 |
| latest print Q2 2018 (2018-08-10 to 2018-11-02) | 13 | +38.8% | +31.0% to +55.3% | 12 | 13 | +10.8% | 0 |
| latest print Q3 2018 (2018-11-09 to 2018-12-28) | 8 | +51.8% | +42.1% to +85.2% | 8 | 8 | +25.6% | 4 |
3y (52 dates with one): 42 of 52 cleared, 23 beat SPY; range +28.9% to +93.1%
1y range -21.6 32.5 excess 2y -22.2 30.4
drawdown -30.4 -22.9

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2019-01-04 to 2019-11-29) | 9 | +58.8% | +45.2% to +82.0% | 9 | 7 | +55.9% | 8 |
| class FAIR, legacy tier ACCUMULATE (2019-01-11 to 2019-12-27) | 26 | +52.3% | +40.5% to +70.9% | 26 | 13 | +36.0% | 23 |
| class FAIR, legacy tier WATCHLIST (2019-02-15 to 2019-07-26) | 6 | +43.1% | +35.2% to +56.2% | 6 | 1 | +31.6% | 6 |
| class CHEAP, legacy tier BUY (2019-03-22 to 2019-11-01) | 11 | +66.4% | +49.7% to +80.0% | 11 | 8 | +58.9% | 11 |
| FY18E on FY17's $1.42 (no guide) (2019-01-04 to 2019-02-22) | 8 | +58.4% | +52.3% to +82.0% | 8 | 8 | +33.9% | 5 |
| FY19E on FY18's $1.76 (no guide) (2019-03-01 to 2019-12-27) | 44 | +52.4% | +35.2% to +80.0% | 44 | 21 | +46.9% | 43 |
| latest print Q3 2018 (2019-01-04 to 2019-02-22) | 8 | +58.4% | +52.3% to +82.0% | 8 | 8 | +33.9% | 5 |
| latest print Q4 2018 (2019-03-01 to 2019-04-26) | 9 | +66.4% | +35.2% to +80.0% | 9 | 7 | +45.0% | 8 |
| latest print Q1 2019 (2019-05-03 to 2019-08-02) | 14 | +45.8% | +37.8% to +54.7% | 14 | 2 | +34.7% | 14 |
| latest print Q2 2019 (2019-08-09 to 2019-11-01) | 13 | +59.0% | +49.7% to +72.5% | 13 | 10 | +56.7% | 13 |
| latest print Q3 2019 (2019-11-08 to 2019-12-27) | 8 | +49.1% | +42.8% to +58.6% | 8 | 2 | +53.1% | 8 |
3y (52 dates with one): 25 of 52 cleared, 30 beat SPY; range +19.6% to +96.3%
1y range -5.7 47.5 excess 2y -11.3 34.2
drawdown -27.6 -27.6

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2020-01-03 to 2020-07-31) | 3 | +41.9% | +26.9% to +52.6% | 2 | 1 | +40.5% | 3 |
| class FAIR, legacy tier WATCHLIST (2020-01-17 to 2020-02-21) | 6 | +28.1% | +16.5% to +33.6% | 1 | 0 | +36.4% | 3 |
| class CHEAP, legacy tier BUY (2020-02-28 to 2020-06-26) | 13 | +35.2% | +17.4% to +54.7% | 10 | 1 | +46.2% | 10 |
| class FAIR, legacy tier BUY (2020-03-06 to 2020-07-24) | 9 | +27.0% | +22.9% to +36.6% | 2 | 5 | +23.8% | 7 |
| class RICH, legacy tier WATCHLIST (2020-08-06 to 2020-12-24) | 13 | +12.7% | +5.5% to +22.8% | 0 | 8 | +5.7% | 5 |
| class RICH, legacy tier ACCUMULATE (2020-09-11 to 2020-10-23) | 7 | +10.4% | +8.2% to +13.6% | 0 | 2 | +9.7% | 5 |
| class RICH, legacy tier BUY (2020-10-30 to 2020-10-30) | 1 | +22.2% | +22.2% to +22.2% | 0 | 0 | +15.3% | 1 |
| class RICH, legacy tier AVOID (2020-12-31 to 2020-12-31) | 1 | +9.8% | +9.8% to +9.8% | 0 | 1 | -2.6% | 0 |
| FY19E on FY18's $1.76 (no guide) (2020-01-03 to 2020-02-21) | 8 | +31.4% | +16.5% to +52.6% | 3 | 1 | +36.8% | 5 |
| FY20E on FY19's $2.03 (no guide) (2020-02-28 to 2020-12-31) | 45 | +22.8% | +5.5% to +54.7% | 12 | 17 | +15.3% | 29 |
| latest print Q3 2019 (2020-01-03 to 2020-02-21) | 8 | +31.4% | +16.5% to +52.6% | 3 | 1 | +36.8% | 5 |
| latest print Q4 2019 (2020-02-28 to 2020-05-01) | 10 | +39.6% | +17.4% to +54.7% | 8 | 0 | +49.7% | 8 |
| latest print Q1 2020 (2020-05-08 to 2020-07-31) | 13 | +27.5% | +23.0% to +39.3% | 4 | 6 | +26.4% | 10 |
| latest print Q2 2020 (2020-08-06 to 2020-10-30) | 13 | +9.4% | +5.5% to +22.2% | 0 | 2 | +8.8% | 11 |
| latest print Q3 2020 (2020-11-06 to 2020-12-31) | 9 | +16.8% | +9.8% to +22.8% | 0 | 9 | +2.1% | 0 |
3y (53 dates with one): 26 of 53 cleared, 39 beat SPY; range +20.5% to +100.7%
1y range -4.3 68.8 excess 2y -44.6 10.8
drawdown -27.6 -23.0

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-01-15) | 2 | +11.4% | +7.8% to +11.4% | 0 | 2 | -1.5% | 0 |
| class RICH, legacy tier WATCHLIST (2021-01-22 to 2021-07-23) | 10 | +13.4% | +7.1% to +20.7% | 0 | 10 | +0.1% | 0 |
| class FAIR, legacy tier BUY (2021-02-26 to 2021-03-19) | 3 | +17.1% | +15.4% to +18.0% | 0 | 3 | +6.6% | 3 |
| class FAIR, legacy tier ACCUMULATE (2021-03-12 to 2021-07-09) | 8 | +26.4% | +12.6% to +30.9% | 0 | 8 | +9.4% | 3 |
| class RICH, legacy tier ACCUMULATE (2021-05-14 to 2021-12-31) | 12 | +22.5% | +19.4% to +29.7% | 0 | 12 | +9.4% | 0 |
| class CHEAP, legacy tier BUY (2021-08-06 to 2021-12-10) | 17 | +17.8% | +11.5% to +31.9% | 0 | 17 | +18.7% | 17 |
| FY20E on FY19's $2.03 (no guide) (2021-01-08 to 2021-02-19) | 7 | +12.1% | +7.8% to +18.4% | 0 | 7 | +0.1% | 0 |
| FY21E on FY20's $2.37 (no guide) (2021-02-26 to 2021-12-31) | 45 | +18.6% | +7.1% to +31.9% | 0 | 45 | +8.8% | 23 |
| latest print Q3 2020 (2021-01-08 to 2021-02-19) | 7 | +12.1% | +7.8% to +18.4% | 0 | 7 | +0.1% | 0 |
| latest print Q4 2020 (2021-02-26 to 2021-04-30) | 10 | +15.4% | +7.1% to +18.2% | 0 | 10 | +3.6% | 6 |
| latest print Q1 2021 (2021-05-07 to 2021-07-30) | 13 | +24.7% | +20.7% to +30.9% | 0 | 13 | +6.8% | 0 |
| latest print Q2 2021 (2021-08-06 to 2021-10-29) | 13 | +17.6% | +11.5% to +18.6% | 0 | 13 | +11.8% | 13 |
| latest print Q3 2021 (2021-11-05 to 2021-12-31) | 9 | +20.4% | +19.4% to +31.9% | 0 | 9 | +18.8% | 4 |
3y (52 dates with one): 0 of 52 cleared, 1 beat SPY; range -5.2% to +37.7%
1y range -17.7 24.3 excess 2y 2.1 30.2
drawdown -26.6 -25.8

# MNST 2022-2026 findings (hindsight)

Written after the 2022-2026 build, its validation, README section ("MNST 2022-2026"), controls, firewall and scans were committed and
pushed (c701fffb70, 48a4857539, 596db23673), in the session that built the batch, without opening the 2008-2021 outcomes or findings
before then (this section is appended after reading only the earlier sections' layout). Nothing here may feed a fact sheet, a builder or
a rule; a pattern below is a hypothesis for the owner, never a method change. Returns are total returns from each date's close (no
dividend), the 15%/yr hurdle over two years 32.2%; SPY is the benchmark. The 104 dates from 2024-12-06 have no two-year horizon yet (52
have a one-year one). Tables from `retro/generators/mnst/findings_tables.py 2022,2023,2024,2025,2026`.

**Summary (the 152 dates with a two-year horizon, 2022-01-07 to 2024-11-29).** RICH 83, CHEAP 55, FAIR 14. The call held on 97 (RICH 55
of 83, CHEAP 33 of 55, FAIR 9 of 14; 2022 25 of 52, 2023 42 of 52, 2024 30 of 48). The stock cleared the hurdle from 61 dates (2022 10,
2023 10, 2024 41) and beat SPY over two years from 55 (2022 16, 2023 none, 2024 39). The two-year price landed at BASE on 62 dates, BULL
59, XBULL 31. Profile drift: DURABLE risk 2 then and in today's profile (first seen in `outcome.json`, after every model was built,
validated and committed).

- **2022 (52 dates):** CHEAP on 36 (FY21's $2.57, BASE on +13% to +22% quarters), median +22.8% over two years, 10 over the hurdle and 14
  ahead of SPY; the call held on 14. The dates after the Q4 2021 print (February-April) returned +25% to +62%; those after the Q1 and Q2
  2022 prints, as the gross margin fell 6-10 points, +2% to +25%, none over the hurdle or ahead of SPY.
- **2023 (52 dates):** RICH on all 52 (39-54x FY22's $2.23, then $1.115), and the call held on 42: two-year returns -7.0% to +40.7%, none
  ahead of SPY; the 10 dates over the hurdle are the late-2023 ones (the Q2 and Q3 2023 prints).
- **2024 (48 dates):** the 19 CHEAP dates (April-September, after the Q4 2023 to Q2 2024 prints, at 30-35x FY23's $1.54) returned +44.4%
  to +104.9% and the call held on all 19; FAIR held on 9 of 11; the RICH call held on 2 of 18 (January-February at 47-53x, then
  September-November after the Q2 and Q3 2024 prints' +2.5% and +1.3% growth): those dates returned +31% to +81%.
- **2025 (52 dates, one-year horizons only):** the 43 RICH dates returned +13.6% to +65.5% over one year (40 ahead of SPY); the 9 CHEAP
  dates (2025-01-10 to 2025-03-14, around the Q4 2024 print) +37.3% to +77.2%, all ahead of SPY.
- **2026 (48 dates):** no horizon long enough to score beyond six months on the earliest dates.

Hypotheses for the owner (hindsight, not rules):
- With no guide, BASE is the latest quarter's net sales growth, again: the low-growth quarters of mid and late 2024 (+2.5%, +1.3%, +4.7%)
  set RICH or FAIR on the dates just before net sales growth re-accelerated to +11% to +27% (2025-2026), and those RICH calls failed (2 of
  18 held in 2024, and the 2025 RICH dates' one-year returns ran +14% to +66%).
- The RICH call against a ten-year median of 33-36x held when the multiple sat near 40-54x and the stock went sideways (2023); in 2024-2025
  the stock compounded through similar multiples, as in 2018-2019.
- The batch's EPS call (FY2023 and FY2024 at the company's $1.56 and $1.62) moved 3 classes, 2025-02-28 to 2025-03-14, from RICH to CHEAP;
  those 3 dates returned +37% to +56% over one year (19-39 points ahead of SPY), so the company figures read the better way on that small
  sample (a hypothesis from the sensitivity counts and the one-year outcomes, not re-scored).
- GLP1 stayed off the watch list for want of a Monster filing naming GLP-1 drugs; the 2025-2026 one-year and six-month outcomes show no
  sign of the substitution the theme describes, which leaves the PEP GLP1 rule untested here.

Tables (two-year horizons; "Call held" counts dates whose class was confirmed by the two-year outcome):

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2022-01-07 to 2022-12-30) | 8 | +6.9% | +2.4% to +22.3% | 0 | 1 | +7.2% | 7 |
| class RICH, legacy tier BUY (2022-01-14 to 2022-10-28) | 3 | +13.5% | +10.5% to +31.4% | 0 | 1 | +19.3% | 2 |
| class CHEAP, legacy tier BUY (2022-01-21 to 2022-10-21) | 36 | +22.8% | +2.0% to +61.6% | 10 | 14 | +27.7% | 14 |
| class FAIR, legacy tier BUY (2022-07-08 to 2022-09-09) | 3 | +3.0% | +2.9% to +9.8% | 0 | 0 | +12.9% | 0 |
| class RICH, legacy tier WATCHLIST (2022-11-25 to 2022-12-02) | 2 | +6.4% | +5.7% to +6.4% | 0 | 0 | +3.4% | 2 |
| FY21E on FY20's $2.37 (no guide) (2022-01-07 to 2022-02-18) | 7 | +31.4% | +22.3% to +35.4% | 3 | 7 | +29.1% | 5 |
| FY22E on FY21's $2.57 (no guide) (2022-02-25 to 2022-12-30) | 45 | +13.5% | +2.0% to +61.6% | 7 | 9 | +21.5% | 20 |
| latest print Q3 2021 (2022-01-07 to 2022-02-18) | 7 | +31.4% | +22.3% to +35.4% | 3 | 7 | +29.1% | 5 |
| latest print Q4 2021 (2022-02-25 to 2022-04-29) | 10 | +40.6% | +25.2% to +61.6% | 7 | 9 | +36.7% | 9 |
| latest print Q1 2022 (2022-05-06 to 2022-07-29) | 13 | +11.5% | +2.6% to +25.1% | 0 | 0 | +24.6% | 0 |
| latest print Q2 2022 (2022-08-05 to 2022-10-28) | 13 | +10.5% | +2.0% to +22.8% | 0 | 0 | +20.8% | 2 |
| latest print Q3 2022 (2022-11-04 to 2022-12-30) | 9 | +6.4% | +2.4% to +13.6% | 0 | 0 | +5.9% | 9 |
3y (52 dates with one): 5 of 52 cleared, 7 beat SPY; range +9.6% to +57.3%
1y range 6.2 37.8 excess 2y -57.7 36.8
drawdown -26.0 -20.7

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2023-01-06 to 2023-02-17) | 3 | -4.0% | -5.5% to +1.3% | 0 | 0 | +2.6% | 3 |
| class RICH, legacy tier ACCUMULATE (2023-01-13 to 2023-02-24) | 5 | -2.1% | -7.0% to +3.8% | 0 | 0 | +3.3% | 5 |
| class RICH, legacy tier AVOID (2023-03-02 to 2023-12-29) | 44 | +11.1% | +2.0% to +40.7% | 10 | 0 | -0.5% | 34 |
| FY22E on FY21's $2.57 (no guide) (2023-01-06 to 2023-02-24) | 8 | -2.1% | -7.0% to +3.8% | 0 | 0 | +3.3% | 8 |
| FY23E on FY22's $2.23 (no guide) (2023-03-02 to 2023-03-24) | 4 | +11.1% | +7.0% to +11.4% | 0 | 0 | +2.0% | 4 |
| FY23E on FY22's $1.115 (no guide) (2023-03-31 to 2023-12-29) | 40 | +11.5% | +2.0% to +40.7% | 10 | 0 | -1.1% | 30 |
| latest print Q3 2022 (2023-01-06 to 2023-02-24) | 8 | -2.1% | -7.0% to +3.8% | 0 | 0 | +3.3% | 8 |
| latest print Q4 2022 (2023-03-02 to 2023-04-28) | 9 | +9.2% | +4.4% to +11.5% | 0 | 0 | -1.1% | 9 |
| latest print Q1 2023 (2023-05-05 to 2023-07-28) | 13 | +6.9% | +2.0% to +12.5% | 0 | 0 | -8.5% | 13 |
| latest print Q2 2023 (2023-08-04 to 2023-10-27) | 13 | +14.6% | +8.7% to +40.7% | 4 | 0 | +0.8% | 9 |
| latest print Q3 2023 (2023-11-03 to 2023-12-29) | 9 | +34.8% | +19.7% to +38.7% | 6 | 0 | +8.4% | 3 |
3y (48 dates with one): 35 of 52 cleared, 2 beat SPY; range +26.9% to +88.2%
1y range -20.8 18.2 excess 2y -58.6 -9.0
drawdown -26.0 -26.0

## 2024 (48 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-02-23) | 8 | +46.4% | +31.2% to +53.2% | 6 | 5 | +16.3% | 2 |
| class FAIR, legacy tier WATCHLIST (2024-03-01 to 2024-03-28) | 5 | +27.6% | +21.2% to +45.1% | 1 | 1 | +13.7% | 5 |
| class FAIR, legacy tier ACCUMULATE (2024-04-05 to 2024-05-10) | 4 | +40.2% | +29.5% to +55.6% | 3 | 3 | +26.8% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2024-04-19 to 2024-05-24) | 4 | +60.9% | +44.4% to +64.7% | 4 | 3 | +30.9% | 4 |
| class CHEAP, legacy tier BUY (2024-05-31 to 2024-09-06) | 15 | +91.6% | +69.6% to +104.9% | 15 | 15 | +49.9% | 15 |
| class FAIR, legacy tier BUY (2024-09-13 to 2024-10-04) | 2 | +70.8% | +68.6% to +70.8% | 2 | 2 | +60.9% | 0 |
| class RICH, legacy tier BUY (2024-09-20 to 2024-11-15) | 5 | +74.7% | +64.4% to +81.0% | 5 | 5 | +60.1% | 0 |
| class RICH, legacy tier ACCUMULATE (2024-10-18 to 2024-11-29) | 5 | +68.9% | +54.5% to +73.1% | 5 | 5 | +55.7% | 0 |
| FY23E on FY22's $1.115 (no guide) (2024-01-05 to 2024-02-23) | 8 | +46.4% | +31.2% to +53.2% | 6 | 5 | +16.3% | 2 |
| FY24E on FY23's $1.54 (no guide) (2024-03-01 to 2024-11-29) | 40 | +70.0% | +21.2% to +104.9% | 35 | 34 | +49.9% | 28 |
| latest print Q3 2023 (2024-01-05 to 2024-02-23) | 8 | +46.4% | +31.2% to +53.2% | 6 | 5 | +16.3% | 2 |
| latest print Q4 2023 (2024-03-01 to 2024-04-26) | 9 | +29.5% | +21.2% to +46.6% | 4 | 4 | +15.3% | 9 |
| latest print Q1 2024 (2024-05-03 to 2024-08-02) | 14 | +86.1% | +40.2% to +96.2% | 14 | 13 | +47.9% | 14 |
| latest print Q2 2024 (2024-08-09 to 2024-11-01) | 13 | +74.7% | +64.4% to +104.9% | 13 | 13 | +60.5% | 5 |
| latest print Q3 2024 (2024-11-08 to 2024-11-29) | 4 | +68.9% | +54.5% to +78.7% | 4 | 4 | +57.3% | 0 |
3y: none yet
1y range -16.3 40.4 excess 2y -18.5 66.1
drawdown -26.0 -17.7
