# WM retrospective findings (hindsight)

Patterns seen in `outcome.json` for the WM weekly dates: 105 from 2008-01-04 to 2009-12-31, all Waste Management, Inc. (NYSE: WMI, then
WM). They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (6e15f78ac, a1277f76f, 54d537f1d,
cea4a6a53, 0cec19b1d), on 2026-11-30. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json`
(`profile_drift`: today DURABLE, risk 1, "Waste Management: landfill/collection moat ...") was first seen there, after every model had
been built, validated and committed. Every date has its 6-month, 1-, 2- and 3-year horizons. Total returns include the dividends
($0.24-$0.29 a quarter in the range). The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the
hurdle or beat the benchmark (SPY), RICH should miss the hurdle and lag it, FAIR sits between. Tables from
`retro/generators/wm/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +6.6% | -10.1% to +50.3% | 2 | 41 | -8.4% | 42 |
| FY07E $2.05 (the Q3 2007 release's $2.03-2.07) (2008-01-04 to 2008-02-08) | 6 | +17.2% | +3.0% to +18.4% | 0 | 6 | -5.7% | 6 |
| FY08E $2.21 (the Q4 2007 release's $2.19-2.23) (2008-02-14 to 2008-04-25) | 11 | +7.4% | +0.5% to +11.1% | 0 | 11 | -10.3% | 11 |
| FY08E $2.21 (the Q1 2008 release's $2.19-2.23) (2008-04-30 to 2008-07-25) | 13 | -6.3% | -10.1% to +2.4% | 0 | 13 | -14.2% | 13 |
| FY08E $2.21 (the Q2 2008 release's $2.19-2.23) (2008-07-30 to 2008-12-26) | 22 | +22.0% | +1.3% to +50.3% | 2 | 11 | +8.5% | 12 |
| latest print Q3 2007 (2008-01-04 to 2008-02-08) | 6 | +17.2% | +3.0% to +18.4% | 0 | 6 | -5.7% | 6 |
| latest print Q4 2007 (2008-02-14 to 2008-04-25) | 11 | +7.4% | +0.5% to +11.1% | 0 | 11 | -10.3% | 11 |
| latest print Q1 2008 (2008-04-30 to 2008-07-25) | 13 | -6.3% | -10.1% to +2.4% | 0 | 13 | -14.2% | 13 |
| latest print Q2 2008 (2008-07-30 to 2008-10-24) | 13 | +4.6% | +1.3% to +50.3% | 2 | 11 | -5.9% | 12 |
| latest print Q3 2008 (2008-10-31 to 2008-12-26) | 9 | +25.3% | +20.1% to +28.0% | 0 | 0 | +10.5% | 0 |
3y (52 dates with one): 0 of 52 cleared, 34 beat SPY; range -11.7% to +45.4%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-11-20) | 47 | +34.9% | +3.8% to +69.1% | 24 | 5 | +25.2% | 27 |
| class FAIR, legacy tier BUY (2009-11-27 to 2009-12-18) | 4 | +1.9% | -0.5% to +3.2% | 0 | 0 | +6.5% | 3 |
| class RICH, legacy tier BUY (2009-12-24 to 2009-12-31) | 2 | +4.7% | +4.5% to +4.7% | 0 | 0 | +3.8% | 2 |
| FY08E $2.21 (the Q2 2008 release's $2.19-2.23) (2009-01-02 to 2009-02-06) | 6 | +24.2% | +16.3% to +34.9% | 1 | 0 | +7.0% | 1 |
| FY09E $2.22 (the last full year, FY08's $2.22) (2009-02-13 to 2009-07-24) | 24 | +48.8% | +31.0% to +69.1% | 23 | 2 | +31.2% | 23 |
| FY09E $1.97 (the Q2 2009 release's $1.95-1.99) (2009-07-31 to 2009-10-23) | 13 | +15.1% | +6.2% to +24.0% | 0 | 3 | +20.6% | 3 |
| FY09E $1.97 (the Q3 2009 release's $1.95-1.99) (2009-10-30 to 2009-12-31) | 10 | +4.5% | -0.5% to +21.5% | 0 | 0 | +7.0% | 5 |
| latest print Q3 2008 (2009-01-02 to 2009-02-06) | 6 | +24.2% | +16.3% to +34.9% | 1 | 0 | +7.0% | 1 |
| latest print Q4 2008 (2009-02-13 to 2009-04-24) | 11 | +51.9% | +38.1% to +69.1% | 11 | 0 | +32.9% | 11 |
| latest print Q1 2009 (2009-04-30 to 2009-07-24) | 13 | +46.2% | +31.0% to +57.2% | 12 | 2 | +29.6% | 12 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +15.1% | +6.2% to +24.0% | 0 | 3 | +20.6% | 3 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +4.5% | -0.5% to +21.5% | 0 | 0 | +7.0% | 5 |
3y (53 dates with one): 3 of 53 cleared, 0 beat SPY; range +8.0% to +64.3%

## What the labels suggest (hypotheses only)

- **The calls held on 74 of 105 dates:** CHEAP on 69 of 99, FAIR on 3 of 4, RICH on 2 of 2. Every one was legacy tier BUY.
- **CHEAP in 2008 meant "beat a falling market", not "clear the hurdle":** the 52 CHEAP dates of 2008 returned -10% to +50% over two
  years (median +6.6%), only 2 cleared the hurdle, 41 beat SPY. The dates of spring 2008 at 15-17x the FY2008 projection returned -10% to
  +11%; the class rested on the window's 2001-2003 multiples (29-41x in 2001), which put a 16-17x price at the 14th-35th percentile of
  WM's own range (the sensitivity's FY2001-excluded and five-year-window readings, 21 and 20 classes, are the hypothesis to test, never a
  change to this archive). No 2008 entry cleared the hurdle over three years either.
- **The best entries were the deepest discounts:** the 24 dates of February-July 2009 (FY08's $2.22 standing, 10.5-13.2x, the 0th-8th
  percentile, the price 12-30% under the EPP floor) returned +31% to +69% over two years and 23 cleared the hurdle, though only 2 beat a
  rebounding SPY. The CHEAP dates from the Q2 2009 print (14-16x) returned +6% to +24% and none cleared it.
- **The late-2009 FAIR and RICH dates** (16.7-17.2x, BASE -10.7%/yr on revenues falling 14%) returned -0.5% to +4.7% over two years: the
  calls held, but on a BASE that read a 2009 revenue drop (commodity, fuel-surcharge and volume declines) as the forward rate.
- **Drawdowns were moderate for a 2008 entry** (-34% to -43% within two years); the yield signal (BULL on every
  date) and the volume signal (BEAR on every date from Q3 2007) never changed state, so the class moved with the price and the window.
- **The kind held:** DURABLE then (no 10-K called the business cyclical), DURABLE in today's profile (risk 1). Label only.
- One stock and two years: the pattern "an early low-EPS year in the window makes a steady compounder look cheap" is a hypothesis to test
  on other tickers whose history starts after losses, not a rule.

# WM 2010-2013 (209 dates, 2010-01-08 to 2013-12-31): HINDSIGHT

Written after the build, validation outputs, README section ("WM 2010-2013") and firewall result were committed and pushed, from
`outcome.json` only (labels, never inputs). Written in the session that built 2010-2013 without opening the 2008-2009 outcomes or
findings above. Nothing here may feed the fact sheet, the builder or a rule; every pattern is a hypothesis for other tickers or periods.

## Summary (2-year total return incl. dividends; SPY the benchmark; hurdle 15%/yr)

| Class | Dates | Median 2-yr | Median vs SPY | Cleared hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| CHEAP | 112 | +25.0% | -10.9pp | 47 | 15 | +15.1% | 47 |
| FAIR | 38 | +10.5% | -12.4pp | 11 | 8 | -7.3% | 24 |
| RICH | 59 | +30.1% | +6.4pp | 24 | 40 | +21.4% | 16 |

| Legacy tier | Dates | Median 2-yr | Median vs SPY | Cleared hurdle | Beat SPY |
|---|---|---|---|---|---|
| BUY | 90 | +27.0% | -10.4pp | 43 | 11 |
| ACCUMULATE | 53 | +9.7% | -12.9pp | 10 | 8 |
| WATCHLIST | 20 | +53.3% | +6.1pp | 17 | 13 |
| AVOID | 46 | +29.0% | +6.1pp | 12 | 31 |

By year and class: 2010 CHEAP 41 (median +8.8%, none cleared the hurdle or beat SPY), FAIR 10 (-0.6%); 2011 CHEAP 35 (+38.3%, 23
cleared), FAIR 17 (+9.6%, none); 2012 CHEAP 36 (+40.1%, 24 cleared), FAIR 11 (+53.3%), RICH 5 (+37.2%); 2013 RICH 53 (+29.7%, 38 beat
SPY). The call held on 87 of 209 dates.

## Hypotheses (not rules)

- **The class did not rank the outcomes.** RICH (nearly all in 2013) returned more than CHEAP and beat SPY on 40 of 59 dates; the
  2013 re-rating from 17x to 21x the guided EPS kept going. A stock's own ten-year P/E distribution, with a median falling from 18x to
  16.6x as low-earnings 2001 days left the window, called a durable compounder RICH at the start of a long multiple expansion. Test:
  do own-history RICH calls on DURABLE, low-beta names lag the market less than on cyclical ones?
- **CHEAP in 2010 did poorly** (none of 41 cleared the hurdle): flat EPS guides (FY10E $2.11, FY11E $2.27 lowered to $2.16) and a
  price near 16x left the stock range-bound for two years. CHEAP from 2011-07 on (14-15x, after the guide cut) did well. Price level
  within the window mattered more than the class threshold.
- **FAIR was the weakest class** (median +10.5%, below SPY), driven by late-2010/early-2011 dates bought near the range's top.
- The weak tie between the classes and outcomes echoes the sensitivities: the classes rest mostly on the window and the frozen signals,
  not on the EPS readings, which moved few classes.

## Tables (`python3 retro/generators/wm/findings_tables.py 2010,2011,2012,2013`)


## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2010-01-08 to 2010-01-08) | 1 | +4.0% | +4.0% to +4.0% | 0 | 0 | +2.0% | 1 |
| class FAIR, legacy tier BUY (2010-01-15 to 2010-01-22) | 2 | +11.3% | +8.3% to +11.3% | 0 | 0 | +5.9% | 2 |
| class CHEAP, legacy tier BUY (2010-01-29 to 2010-12-03) | 32 | +9.3% | +1.4% to +19.4% | 0 | 0 | +1.3% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2010-04-16 to 2010-11-26) | 9 | -1.2% | -2.4% to +8.5% | 0 | 0 | -4.7% | 0 |
| class FAIR, legacy tier ACCUMULATE (2010-10-01 to 2010-12-31) | 8 | -1.7% | -4.3% to +3.5% | 0 | 0 | -7.8% | 0 |
| FY09E $1.97 (the Q3 2009 release's $1.95-1.99) (2010-01-08 to 2010-02-12) | 6 | +16.8% | +4.0% to +19.4% | 0 | 0 | +8.3% | 3 |
| FY10E $2.11 (the Q4 2009 release's $2.09-2.13) (2010-02-17 to 2010-04-23) | 10 | +10.5% | +8.2% to +15.9% | 0 | 0 | +0.7% | 0 |
| FY10E $2.11 (the Q1 2010 release's $2.09-2.13) (2010-04-30 to 2010-07-23) | 13 | +8.4% | +5.0% to +13.1% | 0 | 0 | +2.2% | 0 |
| FY10E $2.11 (the Q2 2010 release's $2.09-2.13) (2010-07-30 to 2010-12-31) | 23 | +0.6% | -4.3% to +14.2% | 0 | 0 | -5.0% | 0 |
| latest print Q3 2009 (2010-01-08 to 2010-02-12) | 6 | +16.8% | +4.0% to +19.4% | 0 | 0 | +8.3% | 3 |
| latest print Q4 2009 (2010-02-17 to 2010-04-23) | 10 | +10.5% | +8.2% to +15.9% | 0 | 0 | +0.7% | 0 |
| latest print Q1 2010 (2010-04-30 to 2010-07-23) | 13 | +8.4% | +5.0% to +13.1% | 0 | 0 | +2.2% | 0 |
| latest print Q2 2010 (2010-07-30 to 2010-10-22) | 13 | +8.4% | -4.3% to +14.2% | 0 | 0 | -4.4% | 0 |
| latest print Q3 2010 (2010-10-29 to 2010-12-31) | 10 | +0.4% | -2.4% to +3.5% | 0 | 0 | -5.8% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +11.2% to +44.6%
1y range -10.8 24.3 excess 2y -34.9 -7.9
drawdown -28.9 -28.9

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2011-01-07 to 2011-07-08) | 14 | +13.1% | +1.5% to +16.8% | 0 | 0 | -9.9% | 11 |
| class FAIR, legacy tier WATCHLIST (2011-01-28 to 2011-02-11) | 3 | +2.8% | +2.6% to +3.6% | 0 | 0 | -10.9% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2011-02-18 to 2011-06-24) | 7 | +10.1% | +3.8% to +17.8% | 0 | 0 | -8.2% | 0 |
| class CHEAP, legacy tier BUY (2011-02-25 to 2011-12-30) | 28 | +41.9% | +6.1% to +60.1% | 23 | 8 | +20.7% | 23 |
| FY10E $2.11 (the Q2 2010 release's $2.09-2.13) (2011-01-07 to 2011-02-11) | 6 | +2.6% | +1.5% to +3.6% | 0 | 0 | -9.9% | 0 |
| FY11E $2.27 (the Q4 2010 release's $2.24-2.30) (2011-02-18 to 2011-04-21) | 10 | +8.9% | +3.8% to +11.1% | 0 | 0 | -8.9% | 3 |
| FY11E $2.27 (the Q1 2011 release's $2.24-2.30) (2011-04-29 to 2011-07-22) | 13 | +16.2% | +9.7% to +25.6% | 0 | 0 | -4.8% | 8 |
| FY11E $2.16 (the Q2 2011 release's $2.14-2.18) (2011-07-29 to 2011-10-21) | 13 | +39.8% | +32.8% to +51.6% | 13 | 3 | +17.0% | 13 |
| FY11E $2.16 (the Q3 2011 release's $2.14-2.18) (2011-10-28 to 2011-12-30) | 10 | +50.1% | +37.8% to +60.1% | 10 | 5 | +26.3% | 10 |
| latest print Q3 2010 (2011-01-07 to 2011-02-11) | 6 | +2.6% | +1.5% to +3.6% | 0 | 0 | -9.9% | 0 |
| latest print Q4 2010 (2011-02-18 to 2011-04-21) | 10 | +8.9% | +3.8% to +11.1% | 0 | 0 | -8.9% | 3 |
| latest print Q1 2011 (2011-04-29 to 2011-07-22) | 13 | +16.2% | +9.7% to +25.6% | 0 | 0 | -4.8% | 8 |
| latest print Q2 2011 (2011-07-29 to 2011-10-21) | 13 | +39.8% | +32.8% to +51.6% | 13 | 3 | +17.0% | 13 |
| latest print Q3 2011 (2011-10-28 to 2011-12-30) | 10 | +50.1% | +37.8% to +60.1% | 10 | 5 | +26.3% | 10 |
3y (52 dates with one): 23 of 52 cleared, 1 beat SPY; range +20.2% to +74.4%
1y range -13.4 26.0 excess 2y -18.6 6.9
drawdown -28.9 -14.2

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-10-12) | 27 | +40.4% | +24.8% to +57.7% | 20 | 3 | +26.2% | 20 |
| class CHEAP, legacy tier ACCUMULATE (2012-01-27 to 2012-11-16) | 9 | +29.3% | +23.3% to +65.5% | 4 | 4 | +18.2% | 4 |
| class FAIR, legacy tier ACCUMULATE (2012-07-27 to 2012-11-30) | 6 | +57.6% | +37.7% to +64.6% | 6 | 4 | +36.7% | 6 |
| class RICH, legacy tier WATCHLIST (2012-08-03 to 2012-12-21) | 5 | +37.2% | +36.1% to +58.8% | 5 | 2 | +23.5% | 0 |
| class FAIR, legacy tier WATCHLIST (2012-08-31 to 2012-12-28) | 5 | +53.3% | +44.3% to +62.3% | 5 | 4 | +33.2% | 5 |
| FY11E $2.16 (the Q3 2011 release's $2.14-2.18) (2012-01-06 to 2012-02-10) | 6 | +35.5% | +24.1% to +41.4% | 3 | 0 | +20.9% | 3 |
| FY12E $2.26 (the Q4 2011 release's $2.22-2.30) (2012-02-17 to 2012-04-20) | 10 | +26.0% | +23.3% to +34.5% | 1 | 0 | +19.6% | 1 |
| FY12E $2.26 (the Q1 2012 release's $2.22-2.30) (2012-04-27 to 2012-07-20) | 13 | +44.3% | +34.1% to +47.9% | 13 | 0 | +30.1% | 13 |
| FY12E $2.175 (the Q2 2012 release's $2.15-2.20) (2012-07-27 to 2012-10-26) | 14 | +46.5% | +36.1% to +57.7% | 14 | 8 | +28.0% | 11 |
| FY12E $2.105 (the Q3 2012 release's $2.08-2.13) (2012-11-01 to 2012-12-28) | 9 | +58.8% | +53.3% to +65.5% | 9 | 9 | +34.3% | 7 |
| latest print Q3 2011 (2012-01-06 to 2012-02-10) | 6 | +35.5% | +24.1% to +41.4% | 3 | 0 | +20.9% | 3 |
| latest print Q4 2011 (2012-02-17 to 2012-04-20) | 10 | +26.0% | +23.3% to +34.5% | 1 | 0 | +19.6% | 1 |
| latest print Q1 2012 (2012-04-27 to 2012-07-20) | 13 | +44.3% | +34.1% to +47.9% | 13 | 0 | +30.1% | 13 |
| latest print Q2 2012 (2012-07-27 to 2012-10-26) | 14 | +46.5% | +36.1% to +57.7% | 14 | 8 | +28.0% | 11 |
| latest print Q3 2012 (2012-11-01 to 2012-12-28) | 9 | +58.8% | +53.3% to +65.5% | 9 | 9 | +34.3% | 7 |
3y (52 dates with one): 52 of 52 cleared, 38 beat SPY; range +52.1% to +82.8%
1y range 6.6 48.5 excess 2y -16.5 18.4
drawdown -14.2 -12.3

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2013-01-04 to 2013-03-08) | 7 | +56.5% | +47.9% to +60.5% | 7 | 7 | +27.0% | 0 |
| class RICH, legacy tier AVOID (2013-01-25 to 2013-12-31) | 46 | +29.0% | +20.6% to +56.8% | 12 | 31 | +19.7% | 15 |
| FY12E $2.105 (the Q3 2012 release's $2.08-2.13) (2013-01-04 to 2013-02-08) | 6 | +56.6% | +49.8% to +60.5% | 6 | 6 | +28.7% | 0 |
| FY13E $2.175 (the Q4 2012 release's $2.15-2.20) (2013-02-15 to 2013-04-19) | 10 | +49.9% | +43.8% to +57.0% | 10 | 10 | +25.6% | 0 |
| FY13E $2.175 (the Q1 2013 release's $2.15-2.20) (2013-04-25 to 2013-07-26) | 14 | +25.5% | +20.6% to +39.0% | 1 | 1 | +18.5% | 13 |
| FY13E $2.175 (the Q2 2013 release's $2.15-2.20) (2013-07-31 to 2013-10-25) | 13 | +29.7% | +24.4% to +34.6% | 1 | 11 | +19.7% | 2 |
| FY13E $2.175 (the Q3 2013 release's $2.15-2.20) (2013-10-30 to 2013-12-31) | 10 | +25.7% | +22.1% to +33.5% | 1 | 10 | +15.0% | 0 |
| latest print Q3 2012 (2013-01-04 to 2013-02-08) | 6 | +56.6% | +49.8% to +60.5% | 6 | 6 | +28.7% | 0 |
| latest print Q4 2012 (2013-02-15 to 2013-04-19) | 10 | +49.9% | +43.8% to +57.0% | 10 | 10 | +25.6% | 0 |
| latest print Q1 2013 (2013-04-25 to 2013-07-26) | 14 | +25.5% | +20.6% to +39.0% | 1 | 1 | +18.5% | 13 |
| latest print Q2 2013 (2013-07-31 to 2013-10-25) | 13 | +29.7% | +24.4% to +34.6% | 1 | 11 | +19.7% | 2 |
| latest print Q3 2013 (2013-10-30 to 2013-12-31) | 10 | +25.7% | +22.1% to +33.5% | 1 | 10 | +15.0% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +52.2% to +75.9%
1y range 5.8 33.9 excess 2y -11.5 15.8
drawdown -16.0 -12.3
landing {'BASE': 116, 'BEAR': 17, 'BULL': 76}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "DURABLE", "reviewed": "2026-09-22", "risk": 1, "why": "Waste Management: landfill/collection moat wi'}
2010-01-08 34.24 FY09E $1.97 (the Q3 2009 release's $1.95-1.99) Q3 2009 4.0 -11.7 32.2 11.2 2.0 -28.9 True BASE
2010-01-15 33.25 FY09E $1.97 (the Q3 2009 release's $1.95-1.99) Q3 2009 8.3 -9.3 32.2 17.1 4.8 -28.9 True BASE
2010-01-22 32.86 FY09E $1.97 (the Q3 2009 release's $1.95-1.99) Q3 2009 11.3 -14.0 32.2 21.1 5.9 -28.9 True BASE
2010-01-29 32.05 FY09E $1.97 (the Q3 2009 release's $1.95-1.99) Q3 2009 16.8 -10.5 32.2 25.9 8.3 -28.9 False BASE
2010-02-05 31.82 FY09E $1.97 (the Q3 2009 release's $1.95-1.99) Q3 2009 19.4 -11.3 32.2 25.7 9.0 -28.9 False BASE
2010-02-12 31.83 FY09E $1.97 (the Q3 2009 release's $1.95-1.99) Q3 2009 18.9 -10.0 32.2 27.2 8.7 -28.9 False BASE
2010-02-17 33.0 FY10E $2.11 (the Q4 2009 release's $2.09-2.13) Q4 2009 12.8 -15.3 32.2 23.4 4.7 -28.9 False BASE
2010-02-26 33.02 FY10E $2.11 (the Q4 2009 release's $2.09-2.13) Q4 2009 15.9 -12.2 32.2 23.1 4.6 -28.9 False BASE
2010-03-05 33.86 FY10E $2.11 (the Q4 2009 release's $2.09-2.13) Q4 2009 10.5 -13.5 32.2 21.8 1.9 -28.9 False BASE
2010-03-12 33.42 FY10E $2.11 (the Q4 2009 release's $2.09-2.13) Q4 2009 12.4 -11.0 32.2 22.8 3.1 -28.9 False BASE
2010-03-19 34.16 FY10E $2.11 (the Q4 2009 release's $2.09-2.13) Q4 2009 9.6 -16.1 32.2 21.5 0.7 -28.9 False BASE
2010-03-26 34.43 FY10E $2.11 (the Q4 2009 release's $2.09-2.13) Q4 2009 10.6 -15.2 32.2 24.1 -0.2 -28.9 False BASE
2010-04-01 34.58 FY10E $2.11 (the Q4 2009 release's $2.09-2.13) Q4 2009 8.8 -15.0 32.2 23.6 -0.8 -28.9 False BASE
2010-04-09 34.77 FY10E $2.11 (the Q4 2009 release's $2.09-2.13) Q4 2009 8.2 -11.6 32.2 23.6 -1.5 -28.9 False BASE
2010-04-16 35.03 FY10E $2.11 (the Q4 2009 release's $2.09-2.13) Q4 2009 8.5 -10.5 32.2 23.2 -2.3 -28.9 False BASE
2010-04-23 35.53 FY10E $2.11 (the Q4 2009 release's $2.09-2.13) Q4 2009 8.4 -7.9 32.2 20.4 -3.8 -28.9 False BASE
2010-04-30 34.68 FY10E $2.11 (the Q1 2010 release's $2.09-2.13) Q1 2010 6.3 -15.6 32.2 30.0 -1.7 -28.9 False BASE
2010-05-07 32.86 FY10E $2.11 (the Q1 2010 release's $2.09-2.13) Q1 2010 11.6 -16.1 32.2 38.5 3.5 -28.9 False BASE
2010-05-14 33.47 FY10E $2.11 (the Q1 2010 release's $2.09-2.13) Q1 2010 5.4 -16.7 32.2 36.2 1.3 -28.9 False BASE
2010-05-21 32.4 FY10E $2.11 (the Q1 2010 release's $2.09-2.13) Q1 2010 9.0 -16.5 32.2 44.6 4.2 -28.9 False BASE
2010-05-28 32.51 FY10E $2.11 (the Q1 2010 release's $2.09-2.13) Q1 2010 8.6 -16.7 32.2 42.2 3.6 -28.9 False BASE
2010-06-04 31.56 FY10E $2.11 (the Q1 2010 release's $2.09-2.13) Q1 2010 9.3 -15.3 32.2 44.3 6.4 -28.9 False BEAR
2010-06-11 32.77 FY10E $2.11 (the Q1 2010 release's $2.09-2.13) Q1 2010 6.6 -17.8 32.2 35.5 2.2 -28.9 False BEAR
2010-06-18 33.53 FY10E $2.11 (the Q1 2010 release's $2.09-2.13) Q1 2010 5.0 -19.9 32.2 34.2 -0.4 -28.9 False BEAR
2010-06-25 32.15 FY10E $2.11 (the Q1 2010 release's $2.09-2.13) Q1 2010 8.4 -18.1 32.2 34.5 3.6 -28.9 False BEAR
2010-07-02 31.81 FY10E $2.11 (the Q1 2010 release's $2.09-2.13) Q1 2010 13.1 -25.5 32.2 40.0 4.4 -28.9 False BASE
2010-07-09 32.78 FY10E $2.11 (the Q1 2010 release's $2.09-2.13) Q1 2010 9.0 -21.1 32.2 38.4 1.1 -28.9 False BASE
2010-07-16 32.44 FY10E $2.11 (the Q1 2010 release's $2.09-2.13) Q1 2010 8.4 -23.4 32.2 41.8 1.9 -28.9 False BEAR
2010-07-23 33.59 FY10E $2.11 (the Q1 2010 release's $2.09-2.13) Q1 2010 6.0 -21.0 32.2 38.6 -1.8 -28.9 False BASE
2010-07-30 33.95 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q2 2010 9.8 -20.6 32.2 35.1 -2.9 -28.9 False BASE
2010-08-06 34.57 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q2 2010 8.8 -20.0 32.2 35.3 -4.4 -28.9 False BASE
2010-08-13 33.01 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q2 2010 14.2 -20.5 32.2 44.3 0.5 -28.9 False BASE
2010-08-20 33.6 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q2 2010 11.0 -26.0 32.2 37.7 -1.0 -28.9 False BASE
2010-08-27 33.62 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q2 2010 9.4 -27.8 32.2 34.8 -0.9 -28.9 False BASE
2010-09-03 34.11 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q2 2010 8.4 -23.6 32.2 28.9 -2.3 -28.9 False BASE
2010-09-10 34.0 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q2 2010 8.9 -24.5 32.2 32.0 -1.8 -28.9 False BASE
2010-09-17 35.0 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q2 2010 4.8 -29.7 32.2 29.7 -4.4 -28.9 False BASE
2010-09-24 35.76 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q2 2010 -1.9 -33.3 32.2 28.3 -6.3 -28.9 False BEAR
2010-10-01 35.93 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q2 2010 -4.3 -34.9 32.2 27.4 -6.8 -28.9 False BEAR
2010-10-08 36.35 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q2 2010 -4.2 -33.7 32.2 22.9 -7.9 -28.9 False BEAR
2010-10-15 36.61 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q2 2010 -4.2 -31.2 32.2 24.6 -8.6 -28.9 False BEAR
2010-10-22 36.79 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q2 2010 -4.0 -29.7 32.2 28.3 -9.1 -28.9 False BEAR
2010-10-29 35.72 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q3 2010 -1.2 -25.0 32.2 32.8 -6.4 -28.9 False BEAR
2010-11-05 35.51 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q3 2010 -1.4 -21.3 32.2 34.9 -5.8 -28.9 False BEAR
2010-11-12 35.09 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q3 2010 -1.5 -21.0 32.2 36.7 -4.7 -28.9 False BEAR
2010-11-19 35.22 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q3 2010 -2.4 -22.5 32.2 40.6 -5.0 -28.9 False BEAR
2010-11-26 34.92 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q3 2010 0.6 -22.6 32.2 42.9 -4.1 -28.9 False BEAR
2010-12-03 34.8 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q3 2010 1.4 -18.0 32.2 40.4 -3.7 -28.9 False BEAR
2010-12-10 35.87 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q3 2010 3.5 -15.3 32.2 36.0 -6.5 -28.9 False BASE
2010-12-17 36.28 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q3 2010 0.7 -18.7 32.2 31.5 -7.4 -28.9 False BASE
2010-12-23 36.49 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q3 2010 0.4 -17.8 32.2 34.2 -7.8 -28.9 False BASE
2010-12-31 36.87 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q3 2010 -1.7 -17.6 32.2 33.2 -8.7 -28.9 False BEAR
2011-01-07 36.21 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q3 2010 1.5 -17.8 32.2 33.4 -7.0 -28.9 False BASE
2011-01-14 37.03 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q3 2010 1.6 -16.4 32.2 28.4 -9.0 -28.9 False BASE
2011-01-21 37.43 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q3 2010 1.6 -18.4 32.2 26.0 -9.9 -28.9 False BASE
2011-01-28 37.87 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q3 2010 3.6 -18.3 32.2 20.6 -10.9 -28.9 False BASE
2011-02-04 37.72 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q3 2010 2.6 -15.8 32.2 20.7 -10.5 -28.9 False BASE
2011-02-11 38.04 FY10E $2.11 (the Q2 2010 release's $2.09-2.13) Q3 2010 2.8 -15.5 32.2 23.8 -11.2 -28.9 False BASE
2011-02-18 38.04 FY11E $2.27 (the Q4 2010 release's $2.24-2.30) Q4 2010 3.8 -13.5 32.2 20.8 -11.1 -28.9 False BASE
2011-02-25 36.88 FY11E $2.27 (the Q4 2010 release's $2.24-2.30) Q4 2010 6.1 -10.8 32.2 22.0 -8.2 -28.9 False BASE
2011-03-04 37.21 FY11E $2.27 (the Q4 2010 release's $2.24-2.30) Q4 2010 7.4 -12.3 32.2 22.6 -8.9 -28.9 False BASE
2011-03-11 36.87 FY11E $2.27 (the Q4 2010 release's $2.24-2.30) Q4 2010 8.0 -15.6 32.2 23.5 -8.0 -28.9 False BASE
2011-03-18 36.52 FY11E $2.27 (the Q4 2010 release's $2.24-2.30) Q4 2010 10.3 -15.5 32.2 24.8 -7.0 -28.9 False BASE
2011-03-25 37.08 FY11E $2.27 (the Q4 2010 release's $2.24-2.30) Q4 2010 11.1 -11.4 32.2 21.0 -8.2 -28.9 False BASE
2011-04-01 37.65 FY11E $2.27 (the Q4 2010 release's $2.24-2.30) Q4 2010 10.1 -11.5 32.2 22.7 -9.4 -28.9 False BASE
2011-04-08 37.92 FY11E $2.27 (the Q4 2010 release's $2.24-2.30) Q4 2010 9.6 -12.4 32.2 22.0 -9.9 -28.9 True BASE
2011-04-15 37.85 FY11E $2.27 (the Q4 2010 release's $2.24-2.30) Q4 2010 8.9 -12.9 32.2 20.7 -9.5 -28.9 True BASE
2011-04-21 38.38 FY11E $2.27 (the Q4 2010 release's $2.24-2.30) Q4 2010 8.1 -12.4 32.2 20.2 -10.7 -28.9 True BASE
2011-04-29 39.46 FY11E $2.27 (the Q1 2011 release's $2.24-2.30) Q1 2011 9.7 -11.4 32.2 22.1 -12.8 -28.6 True BASE
2011-05-06 38.71 FY11E $2.27 (the Q1 2011 release's $2.24-2.30) Q1 2011 13.4 -11.5 32.2 23.6 -10.8 -28.2 True BASE
2011-05-13 38.75 FY11E $2.27 (the Q1 2011 release's $2.24-2.30) Q1 2011 13.1 -13.2 32.2 24.9 -10.5 -28.2 True BASE
2011-05-20 38.87 FY11E $2.27 (the Q1 2011 release's $2.24-2.30) Q1 2011 16.8 -12.5 32.2 22.7 -10.3 -27.5 True BASE
2011-05-27 38.87 FY11E $2.27 (the Q1 2011 release's $2.24-2.30) Q1 2011 16.2 -11.9 32.2 23.5 -9.9 -27.5 True BASE
2011-06-03 37.92 FY11E $2.27 (the Q1 2011 release's $2.24-2.30) Q1 2011 16.3 -14.2 32.2 28.2 -7.2 -25.9 True BASE
2011-06-10 36.54 FY11E $2.27 (the Q1 2011 release's $2.24-2.30) Q1 2011 18.4 -15.3 32.2 33.7 -3.2 -25.9 False BASE
2011-06-17 36.74 FY11E $2.27 (the Q1 2011 release's $2.24-2.30) Q1 2011 17.8 -15.7 32.2 32.2 -3.3 -25.9 False BASE
2011-06-24 36.8 FY11E $2.27 (the Q1 2011 release's $2.24-2.30) Q1 2011 13.8 -14.8 32.2 32.3 -3.0 -25.9 False BASE
2011-07-01 37.54 FY11E $2.27 (the Q1 2011 release's $2.24-2.30) Q1 2011 15.9 -9.1 32.2 30.9 -4.6 -25.9 True BASE
2011-07-08 37.74 FY11E $2.27 (the Q1 2011 release's $2.24-2.30) Q1 2011 15.3 -11.2 32.2 29.6 -4.8 -25.4 True BASE
2011-07-15 36.16 FY11E $2.27 (the Q1 2011 release's $2.24-2.30) Q1 2011 24.2 -8.1 32.2 35.0 -0.1 -23.0 False BASE
2011-07-22 35.97 FY11E $2.27 (the Q1 2011 release's $2.24-2.30) Q1 2011 25.6 -4.8 32.2 35.7 1.0 -21.7 False BASE
2011-07-29 31.49 FY11E $2.16 (the Q2 2011 release's $2.14-2.18) Q2 2011 41.9 6.9 32.2 58.5 15.9 -14.2 True BASE
2011-08-05 30.37 FY11E $2.16 (the Q2 2011 release's $2.14-2.18) Q2 2011 50.0 2.9 32.2 60.7 20.7 -14.2 True BASE
2011-08-12 30.79 FY11E $2.16 (the Q2 2011 release's $2.14-2.18) Q2 2011 49.4 1.1 32.2 61.7 19.6 -14.2 True BASE
2011-08-19 29.4 FY11E $2.16 (the Q2 2011 release's $2.14-2.18) Q2 2011 51.6 -0.1 32.2 72.2 25.7 -14.2 True BASE
2011-08-26 32.34 FY11E $2.16 (the Q2 2011 release's $2.14-2.18) Q2 2011 38.6 -7.3 32.2 57.3 14.7 -14.2 True BASE
2011-09-02 30.71 FY11E $2.16 (the Q2 2011 release's $2.14-2.18) Q2 2011 39.8 -4.2 32.2 66.8 21.2 -14.2 True BASE
2011-09-09 30.48 FY11E $2.16 (the Q2 2011 release's $2.14-2.18) Q2 2011 41.7 -8.1 32.2 68.5 22.5 -14.2 True BASE
2011-09-16 32.01 FY11E $2.16 (the Q2 2011 release's $2.14-2.18) Q2 2011 38.3 -6.3 32.2 61.2 17.0 -14.2 True BASE
2011-09-23 30.81 FY11E $2.16 (the Q2 2011 release's $2.14-2.18) Q2 2011 45.1 -10.1 32.2 66.4 22.2 -14.2 True BASE
2011-09-30 32.56 FY11E $2.16 (the Q2 2011 release's $2.14-2.18) Q2 2011 35.4 -18.6 32.2 59.3 16.2 -14.2 True BASE
2011-10-07 32.93 FY11E $2.16 (the Q2 2011 release's $2.14-2.18) Q2 2011 32.8 -17.3 32.2 55.1 15.4 -14.2 True BASE
2011-10-14 32.92 FY11E $2.16 (the Q2 2011 release's $2.14-2.18) Q2 2011 35.4 -9.2 32.2 54.4 16.0 -14.2 True BASE
2011-10-21 33.91 FY11E $2.16 (the Q2 2011 release's $2.14-2.18) Q2 2011 33.8 -11.9 32.2 52.2 13.2 -14.2 True BASE
2011-10-28 33.72 FY11E $2.16 (the Q3 2011 release's $2.14-2.18) Q3 2011 37.8 -4.1 32.2 56.5 14.5 -14.2 True BASE
2011-11-04 31.5 FY11E $2.16 (the Q3 2011 release's $2.14-2.18) Q3 2011 47.5 1.6 32.2 67.3 23.1 -14.2 True BASE
2011-11-11 31.84 FY11E $2.16 (the Q3 2011 release's $2.14-2.18) Q3 2011 47.5 2.6 32.2 68.7 22.5 -14.2 True BASE
2011-11-18 30.97 FY11E $2.16 (the Q3 2011 release's $2.14-2.18) Q3 2011 56.1 3.9 32.2 72.6 26.8 -14.2 True BASE
2011-11-25 30.31 FY11E $2.16 (the Q3 2011 release's $2.14-2.18) Q3 2011 60.1 -0.5 32.2 74.4 30.3 -14.2 True BASE
2011-12-02 31.23 FY11E $2.16 (the Q3 2011 release's $2.14-2.18) Q3 2011 53.2 3.6 32.2 69.1 27.3 -14.2 True BASE
2011-12-09 31.66 FY11E $2.16 (the Q3 2011 release's $2.14-2.18) Q3 2011 50.1 1.3 32.2 68.4 26.3 -14.2 True BASE
2011-12-16 31.0 FY11E $2.16 (the Q3 2011 release's $2.14-2.18) Q3 2011 50.4 -1.5 32.2 73.5 29.6 -14.2 True BASE
2011-12-23 32.73 FY11E $2.16 (the Q3 2011 release's $2.14-2.18) Q3 2011 45.5 -4.1 32.2 69.8 23.4 -14.2 True BASE
2011-12-30 32.71 FY11E $2.16 (the Q3 2011 release's $2.14-2.18) Q3 2011 46.0 -5.6 32.2 71.1 24.0 -14.2 True BASE
2012-01-06 32.99 FY11E $2.16 (the Q3 2011 release's $2.14-2.18) Q3 2011 41.4 -6.5 32.2 68.7 23.4 -14.2 True BASE
2012-01-13 33.4 FY11E $2.16 (the Q3 2011 release's $2.14-2.18) Q3 2011 37.5 -8.6 32.2 67.3 22.5 -14.2 True BASE
2012-01-20 33.95 FY11E $2.16 (the Q3 2011 release's $2.14-2.18) Q3 2011 35.5 -8.6 32.2 68.7 20.9 -14.2 True BASE
2012-01-27 34.81 FY11E $2.16 (the Q3 2011 release's $2.14-2.18) Q3 2011 27.6 -12.3 32.2 65.2 18.2 -14.2 False BASE
2012-02-03 35.37 FY11E $2.16 (the Q3 2011 release's $2.14-2.18) Q3 2011 24.1 -10.2 32.2 60.1 16.7 -14.2 False BASE
2012-02-10 35.21 FY11E $2.16 (the Q3 2011 release's $2.14-2.18) Q3 2011 29.3 -9.5 32.2 62.1 17.5 -14.2 False BASE
2012-02-17 34.61 FY12E $2.26 (the Q4 2011 release's $2.22-2.30) Q4 2011 34.5 -5.1 32.2 68.5 19.9 -14.2 True BASE
2012-02-24 35.64 FY12E $2.26 (the Q4 2011 release's $2.22-2.30) Q4 2011 23.3 -16.5 32.2 65.1 16.7 -14.2 False BASE
2012-03-02 34.89 FY12E $2.26 (the Q4 2011 release's $2.22-2.30) Q4 2011 27.2 -13.2 32.2 69.8 19.4 -14.2 False BASE
2012-03-09 34.9 FY12E $2.26 (the Q4 2011 release's $2.22-2.30) Q4 2011 26.9 -14.7 32.2 66.4 19.6 -14.2 False BASE
2012-03-16 34.84 FY12E $2.26 (the Q4 2011 release's $2.22-2.30) Q4 2011 25.5 -10.3 32.2 68.8 20.0 -14.2 False BASE
2012-03-23 34.95 FY12E $2.26 (the Q4 2011 release's $2.22-2.30) Q4 2011 24.8 -13.3 32.2 69.8 19.8 -14.2 False BASE
2012-03-30 34.96 FY12E $2.26 (the Q4 2011 release's $2.22-2.30) Q4 2011 26.0 -10.5 32.2 67.1 19.9 -14.2 False BASE
2012-04-05 35.11 FY12E $2.26 (the Q4 2011 release's $2.22-2.30) Q4 2011 27.4 -10.7 32.2 66.1 19.5 -14.2 False BASE
2012-04-13 35.14 FY12E $2.26 (the Q4 2011 release's $2.22-2.30) Q4 2011 25.1 -12.1 32.2 68.6 19.6 -14.2 False BASE
2012-04-20 35.96 FY12E $2.26 (the Q4 2011 release's $2.22-2.30) Q4 2011 24.9 -15.0 32.2 59.7 17.0 -14.2 False BASE
2012-04-27 34.25 FY12E $2.26 (the Q1 2012 release's $2.22-2.30) Q1 2012 34.1 -3.3 32.2 65.5 23.0 -13.2 True BASE
2012-05-04 33.97 FY12E $2.26 (the Q1 2012 release's $2.22-2.30) Q1 2012 38.5 -3.7 32.2 59.7 24.3 -13.2 True BASE
2012-05-11 33.48 FY12E $2.26 (the Q1 2012 release's $2.22-2.30) Q1 2012 39.8 -3.7 32.2 60.8 26.2 -13.2 True BASE
2012-05-18 32.3 FY12E $2.26 (the Q1 2012 release's $2.22-2.30) Q1 2012 44.6 -5.5 32.2 68.0 31.0 -13.2 True BASE
2012-05-25 32.96 FY12E $2.26 (the Q1 2012 release's $2.22-2.30) Q1 2012 40.4 -8.8 32.2 65.3 28.4 -13.2 True BASE
2012-06-01 32.16 FY12E $2.26 (the Q1 2012 release's $2.22-2.30) Q1 2012 47.9 -7.6 32.2 68.4 31.7 -13.2 True BASE
2012-06-08 32.48 FY12E $2.26 (the Q1 2012 release's $2.22-2.30) Q1 2012 45.3 -6.5 32.2 62.9 30.6 -13.2 True BASE
2012-06-15 32.5 FY12E $2.26 (the Q1 2012 release's $2.22-2.30) Q1 2012 44.4 -4.8 32.2 60.5 30.8 -13.2 True BASE
2012-06-22 32.37 FY12E $2.26 (the Q1 2012 release's $2.22-2.30) Q1 2012 46.9 -5.1 32.2 61.1 31.6 -13.2 True BASE
2012-06-29 33.4 FY12E $2.26 (the Q1 2012 release's $2.22-2.30) Q1 2012 43.0 -6.0 32.2 52.1 27.8 -13.2 True BASE
2012-07-06 33.0 FY12E $2.26 (the Q1 2012 release's $2.22-2.30) Q1 2012 44.3 -7.1 32.2 54.5 29.6 -13.2 True BASE
2012-07-13 32.37 FY12E $2.26 (the Q1 2012 release's $2.22-2.30) Q1 2012 46.0 -3.9 32.2 61.8 32.3 -13.2 True BASE
2012-07-20 32.95 FY12E $2.26 (the Q1 2012 release's $2.22-2.30) Q1 2012 43.7 -6.2 32.2 60.8 30.1 -13.2 True BASE
2012-07-27 34.15 FY12E $2.175 (the Q2 2012 release's $2.15-2.20) Q2 2012 37.7 -9.9 32.2 56.7 25.6 -13.2 True BULL
2012-08-03 34.77 FY12E $2.175 (the Q2 2012 release's $2.15-2.20) Q2 2012 36.1 -7.0 32.2 58.9 23.5 -13.2 False BULL
2012-08-10 35.05 FY12E $2.175 (the Q2 2012 release's $2.15-2.20) Q2 2012 37.2 -4.9 32.2 59.3 22.6 -13.2 False BULL
2012-08-17 35.66 FY12E $2.175 (the Q2 2012 release's $2.15-2.20) Q2 2012 36.7 -5.8 32.2 60.1 20.7 -13.2 False BULL
2012-08-24 34.28 FY12E $2.175 (the Q2 2012 release's $2.15-2.20) Q2 2012 44.0 -1.7 32.2 57.3 25.8 -12.3 True BULL
2012-08-31 34.58 FY12E $2.175 (the Q2 2012 release's $2.15-2.20) Q2 2012 44.3 -2.8 32.2 58.0 25.1 -12.3 True BULL
2012-09-07 34.5 FY12E $2.175 (the Q2 2012 release's $2.15-2.20) Q2 2012 44.8 0.7 32.2 56.6 25.7 -12.3 True BULL
2012-09-14 33.96 FY12E $2.175 (the Q2 2012 release's $2.15-2.20) Q2 2012 46.5 6.5 32.2 60.1 28.0 -12.3 True BULL
2012-09-21 32.48 FY12E $2.175 (the Q2 2012 release's $2.15-2.20) Q2 2012 54.8 12.4 32.2 68.0 34.2 -12.3 True BULL
2012-09-28 32.08 FY12E $2.175 (the Q2 2012 release's $2.15-2.20) Q2 2012 56.2 13.9 32.2 69.1 36.2 -12.3 True BULL
2012-10-05 32.05 FY12E $2.175 (the Q2 2012 release's $2.15-2.20) Q2 2012 57.7 18.4 32.2 74.5 36.7 -12.3 True BULL
2012-10-12 32.09 FY12E $2.175 (the Q2 2012 release's $2.15-2.20) Q2 2012 55.1 16.8 32.2 80.4 37.0 -12.3 True BULL
2012-10-19 32.53 FY12E $2.175 (the Q2 2012 release's $2.15-2.20) Q2 2012 52.7 16.3 32.2 75.2 35.4 -12.3 True BULL
2012-10-26 32.54 FY12E $2.175 (the Q2 2012 release's $2.15-2.20) Q2 2012 56.4 12.5 32.2 77.2 35.6 -12.3 True BULL
2012-11-01 33.0 FY12E $2.105 (the Q3 2012 release's $2.08-2.13) Q3 2012 57.1 10.9 32.2 76.5 34.0 -12.3 True BULL
2012-11-09 31.82 FY12E $2.105 (the Q3 2012 release's $2.08-2.13) Q3 2012 64.6 12.3 32.2 82.8 39.3 -12.3 True BULL
2012-11-16 31.43 FY12E $2.105 (the Q3 2012 release's $2.08-2.13) Q3 2012 65.5 10.6 32.2 81.5 41.3 -12.3 True BULL
2012-11-23 32.36 FY12E $2.105 (the Q3 2012 release's $2.08-2.13) Q3 2012 59.1 7.8 32.2 81.1 37.5 -12.3 True BULL
2012-11-30 32.57 FY12E $2.105 (the Q3 2012 release's $2.08-2.13) Q3 2012 57.6 6.8 32.2 77.7 36.7 -12.3 True BULL
2012-12-07 34.12 FY12E $2.105 (the Q3 2012 release's $2.08-2.13) Q3 2012 53.6 2.6 32.2 65.9 30.8 -12.3 False BULL
2012-12-14 33.57 FY12E $2.105 (the Q3 2012 release's $2.08-2.13) Q3 2012 53.3 6.9 32.2 67.8 33.2 -12.3 True BULL
2012-12-21 33.85 FY12E $2.105 (the Q3 2012 release's $2.08-2.13) Q3 2012 58.8 9.1 32.2 69.3 32.5 -12.3 False BULL
2012-12-28 33.46 FY12E $2.105 (the Q3 2012 release's $2.08-2.13) Q3 2012 62.3 8.4 32.2 74.6 34.3 -12.3 True BULL
2013-01-04 34.08 FY12E $2.105 (the Q3 2012 release's $2.08-2.13) Q3 2012 60.5 15.3 32.2 67.1 32.2 -12.3 False BULL
2013-01-11 34.81 FY12E $2.105 (the Q3 2012 release's $2.08-2.13) Q3 2012 56.5 12.8 32.2 64.8 29.9 -12.3 False BULL
2013-01-18 35.25 FY12E $2.105 (the Q3 2012 release's $2.08-2.13) Q3 2012 56.6 15.8 32.2 58.9 28.7 -12.3 False BULL
2013-01-25 35.69 FY12E $2.105 (the Q3 2012 release's $2.08-2.13) Q3 2012 56.8 15.6 32.2 59.0 27.6 -12.3 False BULL
2013-02-01 36.3 FY12E $2.105 (the Q3 2012 release's $2.08-2.13) Q3 2012 49.8 13.2 32.2 59.1 26.1 -12.3 False BULL
2013-02-08 36.3 FY12E $2.105 (the Q3 2012 release's $2.08-2.13) Q3 2012 52.6 12.5 32.2 57.6 26.6 -12.3 False BULL
2013-02-15 36.69 FY13E $2.175 (the Q4 2012 release's $2.15-2.20) Q4 2012 47.9 5.2 32.2 59.4 25.8 -12.3 False BULL
2013-02-22 36.61 FY13E $2.175 (the Q4 2012 release's $2.15-2.20) Q4 2012 57.0 13.2 32.2 65.7 26.6 -12.3 False BULL
2013-03-01 36.9 FY13E $2.175 (the Q4 2012 release's $2.15-2.20) Q4 2012 55.7 12.4 32.2 66.8 26.4 -12.3 False BULL
2013-03-08 36.92 FY13E $2.175 (the Q4 2012 release's $2.15-2.20) Q4 2012 53.4 15.3 32.2 67.6 27.0 -12.3 False BULL
2013-03-15 37.52 FY13E $2.175 (the Q4 2012 release's $2.15-2.20) Q4 2012 50.1 13.8 32.2 68.5 25.6 -12.3 False BULL
2013-03-22 38.37 FY13E $2.175 (the Q4 2012 release's $2.15-2.20) Q4 2012 49.9 9.9 32.2 64.2 23.6 -12.3 False BULL
2013-03-28 39.21 FY13E $2.175 (the Q4 2012 release's $2.15-2.20) Q4 2012 43.8 7.7 32.2 63.0 21.6 -12.3 False BULL
2013-04-05 38.51 FY13E $2.175 (the Q4 2012 release's $2.15-2.20) Q4 2012 47.7 9.9 32.2 63.1 24.4 -12.3 False BULL
2013-04-12 39.21 FY13E $2.175 (the Q4 2012 release's $2.15-2.20) Q4 2012 48.2 11.3 32.2 57.5 22.8 -12.3 False BULL
2013-04-19 38.7 FY13E $2.175 (the Q4 2012 release's $2.15-2.20) Q4 2012 44.3 5.8 32.2 59.4 25.0 -12.3 False BULL
2013-04-25 40.02 FY13E $2.175 (the Q1 2013 release's $2.15-2.20) Q1 2013 39.0 0.8 32.2 52.2 21.4 -12.3 False BULL
2013-05-03 41.12 FY13E $2.175 (the Q1 2013 release's $2.15-2.20) Q1 2013 29.1 -6.1 32.2 56.6 18.5 -12.3 True BULL
2013-05-10 41.21 FY13E $2.175 (the Q1 2013 release's $2.15-2.20) Q1 2013 26.9 -7.1 32.2 59.9 18.5 -12.3 True BULL
2013-05-17 42.39 FY13E $2.175 (the Q1 2013 release's $2.15-2.20) Q1 2013 24.6 -7.1 32.2 54.0 15.4 -12.3 True BULL
2013-05-24 42.38 FY13E $2.175 (the Q1 2013 release's $2.15-2.20) Q1 2013 25.2 -8.2 32.2 54.8 15.8 -12.3 True BULL
2013-05-31 41.93 FY13E $2.175 (the Q1 2013 release's $2.15-2.20) Q1 2013 25.5 -8.2 32.2 57.1 17.2 -12.3 True BULL
2013-06-07 40.47 FY13E $2.175 (the Q1 2013 release's $2.15-2.20) Q1 2013 27.0 -4.8 32.2 64.7 21.7 -12.3 True BULL
2013-06-14 39.68 FY13E $2.175 (the Q1 2013 release's $2.15-2.20) Q1 2013 29.6 -3.6 32.2 70.3 24.3 -12.4 True BULL
2013-06-21 39.86 FY13E $2.175 (the Q1 2013 release's $2.15-2.20) Q1 2013 27.3 -10.0 32.2 68.9 23.9 -13.5 True BULL
2013-06-28 40.33 FY13E $2.175 (the Q1 2013 release's $2.15-2.20) Q1 2013 24.1 -11.5 32.2 70.6 22.6 -14.9 True BULL
2013-07-05 40.75 FY13E $2.175 (the Q1 2013 release's $2.15-2.20) Q1 2013 21.2 -10.7 32.2 75.9 21.4 -16.0 True BULL
2013-07-12 42.07 FY13E $2.175 (the Q1 2013 release's $2.15-2.20) Q1 2013 20.6 -7.8 32.2 71.3 17.7 -16.0 True BULL
2013-07-19 42.39 FY13E $2.175 (the Q1 2013 release's $2.15-2.20) Q1 2013 21.9 -8.2 32.2 70.3 17.0 -16.0 True BULL
2013-07-26 42.05 FY13E $2.175 (the Q1 2013 release's $2.15-2.20) Q1 2013 23.3 -4.2 32.2 71.1 18.2 -16.0 True BULL
2013-07-31 42.03 FY13E $2.175 (the Q2 2013 release's $2.15-2.20) Q2 2013 29.0 -0.5 32.2 68.2 18.4 -16.0 True BULL
2013-08-09 43.2 FY13E $2.175 (the Q2 2013 release's $2.15-2.20) Q2 2013 24.4 -2.9 32.2 62.8 15.6 -16.0 True BULL
2013-08-16 41.93 FY13E $2.175 (the Q2 2013 release's $2.15-2.20) Q2 2013 31.8 0.9 32.2 65.9 19.4 -16.0 False BULL
2013-08-23 42.12 FY13E $2.175 (the Q2 2013 release's $2.15-2.20) Q2 2013 29.7 6.4 32.2 65.9 19.1 -16.0 False BULL
2013-08-30 40.44 FY13E $2.175 (the Q2 2013 release's $2.15-2.20) Q2 2013 31.6 5.2 32.2 69.7 24.2 -16.0 False BULL
2013-09-06 39.92 FY13E $2.175 (the Q2 2013 release's $2.15-2.20) Q2 2013 31.7 11.1 32.2 72.5 26.0 -16.0 False BULL
2013-09-13 40.89 FY13E $2.175 (the Q2 2013 release's $2.15-2.20) Q2 2013 29.7 9.0 32.2 64.6 23.1 -16.0 False BULL
2013-09-20 42.09 FY13E $2.175 (the Q2 2013 release's $2.15-2.20) Q2 2013 25.7 6.6 32.2 61.2 19.7 -16.0 False BULL
2013-09-27 41.39 FY13E $2.175 (the Q2 2013 release's $2.15-2.20) Q2 2013 29.0 10.2 32.2 65.6 21.9 -16.0 False BULL
2013-10-04 40.8 FY13E $2.175 (the Q2 2013 release's $2.15-2.20) Q2 2013 31.2 11.2 32.2 64.9 23.8 -16.0 False BULL
2013-10-11 41.74 FY13E $2.175 (the Q2 2013 release's $2.15-2.20) Q2 2013 34.6 11.8 32.2 60.7 21.2 -16.0 False BULL
2013-10-18 42.45 FY13E $2.175 (the Q2 2013 release's $2.15-2.20) Q2 2013 30.7 9.6 32.2 58.2 19.5 -16.0 False BULL
2013-10-25 43.65 FY13E $2.175 (the Q2 2013 release's $2.15-2.20) Q2 2013 28.8 6.4 32.2 54.4 16.5 -16.0 False BULL
2013-10-30 42.54 FY13E $2.175 (the Q3 2013 release's $2.15-2.20) Q3 2013 33.5 11.1 32.2 61.3 19.8 -16.0 False BULL
2013-11-08 44.16 FY13E $2.175 (the Q3 2013 release's $2.15-2.20) Q3 2013 30.1 7.2 32.2 58.4 15.6 -16.0 False BULL
2013-11-15 45.21 FY13E $2.175 (the Q3 2013 release's $2.15-2.20) Q3 2013 22.1 5.2 32.2 62.1 13.1 -16.0 False BULL
2013-11-22 46.1 FY13E $2.175 (the Q3 2013 release's $2.15-2.20) Q3 2013 23.9 3.9 32.2 61.0 11.1 -16.0 False BULL
2013-11-29 45.68 FY13E $2.175 (the Q3 2013 release's $2.15-2.20) Q3 2013 24.6 4.6 32.2 64.2 12.3 -16.0 False BULL
2013-12-06 44.83 FY13E $2.175 (the Q3 2013 release's $2.15-2.20) Q3 2013 24.2 4.1 32.2 65.5 14.7 -16.0 False BULL
2013-12-13 43.62 FY13E $2.175 (the Q3 2013 release's $2.15-2.20) Q3 2013 24.7 6.9 32.2 73.1 18.0 -16.0 False BULL
2013-12-20 44.37 FY13E $2.175 (the Q3 2013 release's $2.15-2.20) Q3 2013 25.7 11.1 32.2 70.9 16.1 -16.0 False BULL
2013-12-27 44.91 FY13E $2.175 (the Q3 2013 release's $2.15-2.20) Q3 2013 25.7 9.5 32.2 68.4 14.8 -16.0 False BULL
2013-12-31 44.87 FY13E $2.175 (the Q3 2013 release's $2.15-2.20) Q3 2013 27.1 11.2 32.2 68.5 15.0 -16.0 False BULL
no 2-year horizon yet: 0 [] []

## WM 2014-2017 (hindsight: hypotheses, never inputs)

Computed on 2026-11-30, after the 2014-2017 build, validation outputs, README section and firewall were committed and pushed. The
earlier sections of this file were not opened in the session that built 2014-2017; the `series WM` command printed the 2008-2013 rows of
`SERIES.md` to the terminal after every 2014-2017 decision was committed and the firewall had passed (disclosed; nothing was changed
after it). The 2y horizons of the 2016-2017 dates reach into 2018-2019, beyond the range.

**The calls.** RICH and AVOID on all 208 dates (17.5-27.0x the current-year adjusted EPS guide against a ten-year median of
16.7-17.4x, the 66th-100th percentile). The RICH call ("should miss the hurdle and lag the benchmark") held on **4 of 208** dates
(2016-07-01 to 2016-07-22, the 2y excess -3.8 to -7.2pp, though the 2y total return still +26.8% to +30.2%).

| year | dates | RICH held | 2y TR median (range) | 2y vs SPY median (min) | beat the 2y hurdle | lagged SPY | 2y scenario landing |
|---|---|---|---|---|---|---|---|
| 2014 | 51 | 0 | +45.1% (+26.5 to +59.7) | +32.8pp (+18.4) | 47 | 0 | XBULL 45, BULL 6 |
| 2015 | 53 | 0 | +53.4% (+36.8 to +72.8) | +29.2pp (+20.0) | 53 | 0 | XBULL 53 |
| 2016 | 52 | 4 | +45.9% (+26.8 to +77.8) | +11.3pp (-7.2) | 46 | 5 | XBULL 52 |
| 2017 | 52 | 0 | +48.8% (+34.5 to +64.6) | +23.1pp (+11.5) | 52 | 0 | XBULL 52 |
| all | 208 | 4 | +47.2% | +24.9pp | 198 | 5 | XBULL 202, BULL 6 |

Median max drawdown within 2y: -9% to -16% by year. The return to the average price of months 12-24 (endpoint-robust) is positive on
every year's median (+23% to +37%), so the miss is not an endpoint artefact.

**Hypotheses (not rules; nothing here may enter a model):**
1. *The window's anchor was the error, not the inputs.* The ten-year P/E window held 2004-2013, a decade of flat adjusted EPS ($1.60 to
   $2.15) priced at 16-17x; from 2014 WM's adjusted EPS grew every year ($2.15 to $2.91, then guided $3.20) while the market re-rated the
   stock to 20-27x. A window that only remembers the stagnant decade calls every re-rating RICH. No tested encoding moved a class
   (sensitivities in the README), so the miss is structural to the price-against-own-history rule for a compounder whose growth
   re-accelerates.
2. *The scenario engine was too cautious on BASE.* Every 2y landing was BULL or XBULL. BASE rested on reported revenue growth, which the
   2014 divestitures pushed to -10.5% to -1.8% in 2015, while the yield (1.5-2.3%), volume turning positive in 2016 and the adjusted EPS
   guides (+8% to +11% a year) pointed up. A BASE on yield plus volume moved no class here either, so the frozen thresholds, not the BASE
   input, bound the call.
3. *Only the mid-2016 dates held,* when the price had just jumped to 22-25x the raised FY2016 guide and the next two years' S&P 500 gain
   (2016-2018) outran WM's still strong +27-30%. The signal of overvaluation was weak even where the call held.
4. *Labels:* DURABLE held (the profile today is DURABLE, risk 1); ENERGY_TRANSITION (text only) had no visible bearing on returns.

These are observations on 208 overlapping weekly dates of one stock (about four independent 2-year periods); they are labels, not
evidence for any rule change, which would need a new method version and a full re-run.

## WM 2018-2021 (hindsight: hypotheses, never inputs)

Computed on 2026-11-30, after the 2018-2021 build, validation outputs, README section and firewall were committed and pushed
(0dd19a45e, 804e9b4e9, the README and firewall commits before f615f94c2). The earlier sections of this file were not opened in the
session that built 2018-2021; the `series WM` command printed the 2008-2017 rows of `SERIES.md` to the terminal after every 2018-2021
decision was committed and the firewall had passed (disclosed; nothing was changed after it). The 2y horizons of the 2020-2021 dates
reach into 2022-2023, beyond the range. Tables from `retro/generators/wm/findings_tables.py 2018,2019,2020,2021`.

**The calls.** RICH on all 209 dates (20.2-41.4x the current-year adjusted EPS against a ten-year median of 17.4-21.1x, the 59th-100th
percentile); legacy tier AVOID on 206, WATCHLIST 2 and ACCUMULATE 1 (March-May 2020). The RICH call ("should miss the hurdle and lag
the benchmark") held on **34 of 209** dates.

| year | dates | RICH held | 2y TR median (range) | cleared the 2y hurdle (+32.2%) | beat SPY | 2y scenario landing |
|---|---|---|---|---|---|---|
| 2018 | 52 | 2 | +31.5% (+10.8 to +59.6) | 22 | 45 | mostly XBULL, BULL in March-May |
| 2019 | 52 | 27 | +31.7% (+15.1 to +51.7) | 25 | 3 | XBULL and BULL |
| 2020 | 53 | 5 | +50.3% FY20E dates (+16.3 to +84.7) | 48 | 39 | XBULL |
| 2021 | 52 | 0 | +20.9% (-1.6 to +43.2) | 8 | 52 | XBULL |
| all | 209 | 34 | | 103 | 139 | XBULL 193, BULL 16 |

Median max drawdown within 2y: -10.7% to -30.4% (the March 2020 fall). The 3y totals were +26% to +95% on every date.

**Hypotheses (not rules; nothing here may enter a model):**
1. *RICH was half right in a way its two-part test hides.* About half the dates (103 of 209) missed the 15%/yr hurdle: WM at 20-41x
   earned roughly 10-16%/yr, a premium that did not compound into excess growth. But the benchmark half of the test failed except in
   2019, when the S&P 500's 2019-2021 run outpaced WM: 2018 and 2021 dates beat SPY (the 2020 crash, and the 2022 bear market, fell
   inside their 2y windows). So "RICH" here read as "below the hurdle" more often than "below the market".
2. *The window followed the re-rating.* The ten-year median rose from 17.4x to 21.1x as the 2008-2011 days left it; the stock kept
   trading above it every week. As in 2014-2017, a price-against-own-history rule labels a steady re-rating RICH on every date; only
   the March-May 2020 lows (the 59th-73rd percentile) came near the median, and those dates returned +63% to +85% over two years (the
   tier moved to WATCHLIST and ACCUMULATE there; the class did not).
3. *The 2021 dates are the call's best case in absolute terms:* 27.5-41.4x FY20's standing $4.03 (no EPS guide), and 2y total returns
   of -1.6% to +43% with only 8 of 52 clearing the hurdle, yet every one beat SPY over 2021-2023.
4. *Labels:* DURABLE held (the profile today is DURABLE, risk 1); the theme readings were text only and had no visible bearing.

These are observations on 209 overlapping weekly dates of one stock (about four independent 2-year periods); they are labels, not
evidence for any rule change, which would need a new method version and a full re-run.

## WM 2022-2026 (hindsight: hypotheses, never inputs)

Computed on 2026-11-30 after the build, validation outputs, README section ("WM 2022-2026") and firewall result were committed and
pushed. Outcomes are labels; nothing here may feed a fact sheet, a builder or a rule. Benchmark SPY; the hurdle is 15%/yr. Horizons
reach only to 2026-11-27, so the 2-year column covers 2022-01-07 to 2024-11-29 (152 dates), 1 year to 2025-11-28, and the 2025-2026
dates are mostly unscored. Tables: `python3 retro/generators/wm/findings_tables.py 2022,2023,2024,2025,2026`.

- **The model:** RICH 239, FAIR 17 of 256 dates (no CHEAP), AVOID on 214, as WM traded at 27-40x the last full year's adjusted EPS
  against a window median of 21-27x.
- **2-year outcomes of the RICH dates (152):** median total return +32.4%, median excess over SPY -13.8 points; 42 beat SPY, 77 cleared
  the hurdle. By year: 2022 +34.5% (35 of 52 cleared, 22 beat SPY), 2023 +43.0% (41 of 51 cleared, 20 beat SPY), 2024 +12.3% (0 of 48
  cleared, 0 beat SPY; the AVOID call held on all 48).
- **1-year outcomes:** RICH (196 dates) median +9.0%, excess -5.0; FAIR (8 dated 2025-09-19 to 2025-11-28) median +14.0%, excess +5.3,
  5 beat SPY. 6 months: RICH (216) +4.8%, FAIR (14) +5.6%.
- **Hypotheses (not rules):** (1) RICH on a high-quality compounder with steady price-led growth was a poor *absolute* call in 2022-2023
  (most dates cleared 15%/yr) but a fair *relative* one (the median trailed SPY), and a good call from 2024; (2) the few FAIR dates, at
  the autumn 2025 lows after the Stericycle-inclusive guides were cut, did better than the RICH dates over one year, on 8 dates only;
  (3) the class rests on the ten-year window (a five-year window moves 71 classes) and the frozen signals (47 at XBULL), so these
  results say more about the window than about the year's facts.
- Not tested: anything after 2026-11-27; any reading the README lists as a judgement call, re-scored by its outcome (that would be
  fitting the rule to the labels).
