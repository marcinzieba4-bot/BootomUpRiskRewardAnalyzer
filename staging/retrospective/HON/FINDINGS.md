# HON retrospective findings (hindsight)

Patterns seen in `outcome.json` for the HON weekly dates: 105 from 2008-01-04 to 2009-12-31, all Honeywell International Inc. (NYSE: HON).
They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed, on 2026-11-30. The one-line 2026
profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today DURABLE, risk 2, "Honeywell: diversified
industrial post-spin; ...") was first seen there, after every model had been built, validated and committed. Every date has its 6-month,
1-, 2- and 3-year horizons. Total returns include the dividends ($0.25-$0.3025 a quarter in the range). The 15%/yr hurdle is +32.2% over
two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should miss the hurdle and lag
it, FAIR sits between. Tables: `python3 retro/generators/hon/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -15.6% | -32.2% to +105.7% | 12 | 18 | -20.6% | 18 |
| FY07E (the Q3 2007 release's $3.14-3.16) (2008-01-04 to 2008-01-18) | 3 | -20.8% | -26.8% to -18.7% | 0 | 0 | -39.5% | 0 |
| FY08E (no guide: FY07's $3.16) (2008-01-25 to 2008-04-11) | 12 | -21.8% | -32.2% to -15.0% | 0 | 0 | -36.8% | 0 |
| FY08E (the Q1 2008 release's $3.70-3.80) (2008-04-18 to 2008-07-11) | 13 | -19.6% | -24.4% to -10.7% | 0 | 1 | -33.7% | 1 |
| FY08E (the Q2 2008 release's $3.75-3.85) (2008-07-18 to 2008-10-10) | 13 | -9.8% | -16.2% to +57.3% | 1 | 6 | -17.7% | 6 |
| FY08E (the Q3 2008 release's $3.76-3.80) (2008-10-17 to 2008-12-26) | 11 | +82.5% | +62.6% to +105.7% | 11 | 11 | +50.1% | 11 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | -20.8% | -26.8% to -18.7% | 0 | 0 | -39.5% | 0 |
| latest print Q4 2007 (2008-01-25 to 2008-04-11) | 12 | -21.8% | -32.2% to -15.0% | 0 | 0 | -36.8% | 0 |
| latest print Q1 2008 (2008-04-18 to 2008-07-11) | 13 | -19.6% | -24.4% to -10.7% | 0 | 1 | -33.7% | 1 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | -9.8% | -16.2% to +57.3% | 1 | 6 | -17.7% | 6 |
| latest print Q3 2008 (2008-10-17 to 2008-12-26) | 11 | +82.5% | +62.6% to +105.7% | 11 | 11 | +50.1% | 11 |
3y (52 dates with one): 12 of 52 cleared, 49 beat SPY; range -8.4% to +120.4%


## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 50 | +74.4% | +18.9% to +149.8% | 43 | 50 | +46.0% | 50 |
| class RICH, legacy tier BUY (2009-09-18 to 2009-09-18) | 1 | +23.6% | +23.6% to +23.6% | 0 | 1 | +32.8% | 0 |
| class FAIR, legacy tier BUY (2009-12-04 to 2009-12-11) | 2 | +41.3% | +38.4% to +41.3% | 2 | 2 | +34.3% | 0 |
| FY08E (the Q3 2008 release's $3.76-3.80) (2009-01-02 to 2009-01-23) | 4 | +74.4% | +60.4% to +76.7% | 4 | 4 | +35.6% | 4 |
| FY09E (the Q4 2008 release's $3.20-3.55) (2009-01-30 to 2009-04-17) | 12 | +104.6% | +76.0% to +149.8% | 12 | 12 | +60.4% | 12 |
| FY09E (the Q1 2009 release's $2.85-3.20) (2009-04-24 to 2009-07-24) | 14 | +86.0% | +63.8% to +106.5% | 14 | 14 | +54.8% | 14 |
| FY09E (the Q2 2009 release's $2.85) (2009-07-28 to 2009-10-16) | 12 | +29.1% | +18.9% to +62.5% | 4 | 12 | +43.5% | 11 |
| FY09E (the Q3 2009 release's $2.85) (2009-10-23 to 2009-12-31) | 11 | +44.3% | +34.4% to +57.1% | 11 | 11 | +37.8% | 9 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +74.4% | +60.4% to +76.7% | 4 | 4 | +35.6% | 4 |
| latest print Q4 2008 (2009-01-30 to 2009-04-17) | 12 | +104.6% | +76.0% to +149.8% | 12 | 12 | +60.4% | 12 |
| latest print Q1 2009 (2009-04-24 to 2009-07-24) | 14 | +86.0% | +63.8% to +106.5% | 14 | 14 | +54.8% | 14 |
| latest print Q2 2009 (2009-07-28 to 2009-10-16) | 12 | +29.1% | +18.9% to +62.5% | 4 | 12 | +43.5% | 11 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +44.3% | +34.4% to +57.1% | 11 | 11 | +37.8% | 9 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +60.2% to +161.2%

## What the labels suggest (hypotheses only)

- **The CHEAP calls held on 68 of 102 dates; the RICH and FAIR calls on none of 3.** By year: 18 of 52 in 2008, 50 of 50 in 2009.
- **CHEAP from January to August 2008 did not hold (34 of 35 dates; 2008-06-27 held by beating SPY by 1 point).** At 13-19x the current-year EPS (FY07's guide or actual, then the
  FY2008 ranges), near a 2003-2007 median of 18x, CHEAP rested on the scenario upside of BASE +6% to +12%/yr (the dollar sales guides
  and Q4 2007's sales growth) and on signals that were still growing. The entries returned -32% to -10% over two years, up to 16 points behind SPY,
  with drawdowns of -54% to -63%. The sales guides and the latest quarters described a cycle at its top; the window (five years of
  2003-2007's rising earnings) had no downturn in it. The hypothesis: for a self-described cyclical, a short window built only of an
  expansion makes the median multiple and BASE both late-cycle readings.
- **The calls held from September 2008 on**, as the price fell under the window's lows: the Q3 2008 print onward (6.7-10x the FY2008
  guide) returned +63% to +106% over two years; every 2009 entry (8-14x) cleared the hurdle or beat SPY, +19% to +150%.
- **The three non-CHEAP dates (RICH 2009-09-18, FAIR 2009-12-04 and 2009-12-11) were wrong:** +24% to +41% over two years, each beating
  SPY. They came from BASE's -14% to -15%/yr on the 2009 sales guides against a recovering price, the same mechanism as OKE's 2009 RICH
  dates (a single-year sales guide carried forward as a two-year growth rate in a trough), and each had low robustness (1-4 of 8).
- **The scenario landing was BEAR for every date from 2008-01-04 to 2009-01-23 (56)** and BASE for the rest: BEAR's 0% cap (the only EPS decline
  in 2003-2007 was 2004's, -4.6%) understated a cyclical's trough.
- **The kind:** CYCLICAL then (the 10-Ks' Aerospace risk factor), DURABLE in today's profile, after the spin-offs. Label only.
- One stock and two years: "a window of only expansion years misprices a cyclical at the top" is a hypothesis to test on other
  cyclicals whose windows were cut short (the loss-year rule), not a rule.

# HON 2010-2013 (hindsight)

Patterns seen in `outcome.json` for the 209 HON weekly dates from 2010-01-08 to 2013-12-31. **Labels and hypotheses**: never feed them
back into the method or the fact sheet. Scored on 2026-11-30, only after the batch's build, validation outputs, README section ("HON
2010-2013") and firewall result were committed and pushed; the 2008-2009 findings above were first opened at that point too. Every date
has its 6-month, 1-, 2- and 3-year horizons. Total returns include the dividends ($0.3025-$0.41 a quarter in the range); the hurdle is
+32.2% over two years; "call held" is `call_check_2y`, as above. Tables: `python3 retro/generators/hon/findings_tables.py
2010,2011,2012,2013`.


## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2010-01-08 to 2010-01-15) | 2 | +39.1% | +37.1% to +39.1% | 2 | 2 | +28.2% | 0 |
| class CHEAP, legacy tier BUY (2010-01-22 to 2010-01-22) | 1 | +50.4% | +50.4% to +50.4% | 1 | 1 | +35.6% | 1 |
| class RICH, legacy tier WATCHLIST (2010-01-29 to 2010-11-26) | 5 | +54.2% | +26.8% to +57.5% | 3 | 5 | +34.9% | 0 |
| class FAIR, legacy tier WATCHLIST (2010-02-05 to 2010-09-10) | 16 | +43.0% | +35.7% to +69.0% | 16 | 16 | +32.2% | 10 |
| class RICH, legacy tier AVOID (2010-03-05 to 2010-12-31) | 28 | +36.9% | +23.2% to +47.3% | 22 | 28 | +22.2% | 0 |
| FY09E (the Q3 2009 release's $2.85) (2010-01-08 to 2010-01-22) | 3 | +39.1% | +37.1% to +50.4% | 3 | 3 | +28.2% | 1 |
| FY10E (the Q4 2009 release's $2.20-2.40) (2010-01-29 to 2010-04-16) | 12 | +47.3% | +32.3% to +69.0% | 12 | 12 | +29.8% | 0 |
| FY10E (the Q1 2010 release's $2.30-2.45) (2010-04-23 to 2010-07-16) | 13 | +39.1% | +29.6% to +50.2% | 12 | 13 | +29.6% | 5 |
| FY10E (the Q2 2010 release's $2.40-2.50) (2010-07-23 to 2010-10-15) | 13 | +43.0% | +36.9% to +54.3% | 13 | 13 | +27.7% | 5 |
| FY10E (the Q3 2010 release's $2.52) (2010-10-22 to 2010-11-12) | 4 | +36.5% | +33.1% to +37.7% | 4 | 4 | +21.8% | 0 |
| FY10E (the 8-K of 2010-11-16's $2.98) (2010-11-19 to 2010-12-31) | 7 | +24.6% | +23.2% to +27.2% | 0 | 7 | +12.5% | 0 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +39.1% | +37.1% to +50.4% | 3 | 3 | +28.2% | 1 |
| latest print Q4 2009 (2010-01-29 to 2010-04-16) | 12 | +47.3% | +32.3% to +69.0% | 12 | 12 | +29.8% | 0 |
| latest print Q1 2010 (2010-04-23 to 2010-07-16) | 13 | +39.1% | +29.6% to +50.2% | 12 | 13 | +29.6% | 5 |
| latest print Q2 2010 (2010-07-23 to 2010-10-15) | 13 | +43.0% | +36.9% to +54.3% | 13 | 13 | +27.7% | 5 |
| latest print Q3 2010 (2010-10-22 to 2010-12-31) | 11 | +26.8% | +23.2% to +37.7% | 4 | 11 | +16.1% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +63.8% to +114.9%
1y range -1.6 59.5 excess 2y 3.6 38.3
drawdown -32.4 -32.4

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-01-21) | 3 | +27.6% | +26.6% to +29.8% | 0 | 3 | +9.0% | 0 |
| class RICH, legacy tier ACCUMULATE (2011-01-28 to 2011-07-15) | 6 | +37.6% | +28.6% to +49.1% | 4 | 6 | +9.7% | 0 |
| class RICH, legacy tier WATCHLIST (2011-02-04 to 2011-07-08) | 16 | +30.5% | +25.1% to +41.7% | 6 | 16 | +5.7% | 0 |
| class FAIR, legacy tier BUY (2011-06-10 to 2011-06-10) | 1 | +47.2% | +47.2% to +47.2% | 1 | 1 | +17.7% | 1 |
| class RICH, legacy tier BUY (2011-06-17 to 2011-07-22) | 3 | +48.2% | +41.4% to +52.7% | 3 | 3 | +17.8% | 0 |
| class CHEAP, legacy tier BUY (2011-07-29 to 2011-12-30) | 23 | +80.2% | +61.6% to +105.7% | 23 | 23 | +47.3% | 23 |
| FY10E (the 8-K of 2010-11-16's $2.98) (2011-01-07 to 2011-01-21) | 3 | +27.6% | +26.6% to +29.8% | 0 | 3 | +9.0% | 0 |
| FY11E (the Q4 2010 release's $3.60-3.80) (2011-01-28 to 2011-04-15) | 12 | +30.2% | +25.1% to +37.6% | 3 | 12 | +7.3% | 0 |
| FY11E (the Q1 2011 release's $3.80-3.95) (2011-04-21 to 2011-07-15) | 13 | +40.6% | +25.4% to +49.1% | 10 | 13 | +10.9% | 1 |
| FY11E (the Q2 2011 release's $3.85-4.00) (2011-07-22 to 2011-10-14) | 13 | +85.1% | +52.7% to +105.7% | 13 | 13 | +55.4% | 12 |
| FY11E (the Q3 2011 release's $4.00-4.05) (2011-10-21 to 2011-12-30) | 11 | +69.0% | +65.3% to +86.8% | 11 | 11 | +43.9% | 11 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +27.6% | +26.6% to +29.8% | 0 | 3 | +9.0% | 0 |
| latest print Q4 2010 (2011-01-28 to 2011-04-15) | 12 | +30.2% | +25.1% to +37.6% | 3 | 12 | +7.3% | 0 |
| latest print Q1 2011 (2011-04-21 to 2011-07-15) | 13 | +40.6% | +25.4% to +49.1% | 10 | 13 | +10.9% | 1 |
| latest print Q2 2011 (2011-07-22 to 2011-10-14) | 13 | +85.1% | +52.7% to +105.7% | 13 | 13 | +55.4% | 12 |
| latest print Q3 2011 (2011-10-21 to 2011-12-30) | 11 | +69.0% | +65.3% to +86.8% | 11 | 11 | +43.9% | 11 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +58.0% to +136.2%
1y range -5.4 46.2 excess 2y 4.4 50.5
drawdown -32.4 -14.3

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2012-01-06 to 2012-01-06) | 1 | +69.7% | +69.7% to +69.7% | 1 | 1 | +44.2% | 0 |
| class RICH, legacy tier BUY (2012-01-13 to 2012-01-20) | 2 | +62.4% | +62.4% to +62.4% | 2 | 2 | +41.2% | 0 |
| class CHEAP, legacy tier BUY (2012-01-27 to 2012-12-28) | 49 | +63.4% | +49.6% to +80.0% | 49 | 49 | +51.1% | 49 |
| FY11E (the Q3 2011 release's $4.00-4.05) (2012-01-06 to 2012-01-20) | 3 | +62.4% | +62.4% to +69.7% | 3 | 3 | +41.2% | 0 |
| FY12E (no guide: FY11's $4.05) (2012-01-27 to 2012-04-13) | 12 | +61.9% | +51.4% to +65.1% | 12 | 12 | +38.9% | 12 |
| FY12E (the Q1 2012 release's $4.35-4.55) (2012-04-20 to 2012-07-13) | 13 | +73.0% | +56.5% to +80.0% | 13 | 13 | +57.1% | 13 |
| FY12E (the Q2 2012 release's $4.40-4.55) (2012-07-19 to 2012-10-12) | 13 | +63.4% | +51.7% to +72.9% | 13 | 13 | +52.5% | 13 |
| FY12E (the Q3 2012 release's $4.45-4.50) (2012-10-19 to 2012-12-28) | 11 | +64.7% | +49.6% to +68.8% | 11 | 11 | +50.4% | 11 |
| latest print Q3 2011 (2012-01-06 to 2012-01-20) | 3 | +62.4% | +62.4% to +69.7% | 3 | 3 | +41.2% | 0 |
| latest print Q4 2011 (2012-01-27 to 2012-04-13) | 12 | +61.9% | +51.4% to +65.1% | 12 | 12 | +38.9% | 12 |
| latest print Q1 2012 (2012-04-20 to 2012-07-13) | 13 | +73.0% | +56.5% to +80.0% | 13 | 13 | +57.1% | 13 |
| latest print Q2 2012 (2012-07-19 to 2012-10-12) | 13 | +63.4% | +51.7% to +72.9% | 13 | 13 | +52.5% | 13 |
| latest print Q3 2012 (2012-10-19 to 2012-12-28) | 11 | +64.7% | +49.6% to +68.8% | 11 | 11 | +50.4% | 11 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +62.5% to +102.9%
1y range 16.4 53.9 excess 2y 12.0 30.1
drawdown -14.3 -6.9

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-01-18) | 3 | +54.5% | +50.1% to +56.5% | 3 | 3 | +41.6% | 3 |
| class RICH, legacy tier BUY (2013-01-25 to 2013-04-26) | 12 | +46.8% | +42.0% to +55.2% | 12 | 12 | +34.5% | 0 |
| class RICH, legacy tier ACCUMULATE (2013-03-22 to 2013-08-30) | 11 | +37.9% | +30.6% to +45.0% | 10 | 10 | +25.9% | 0 |
| class RICH, legacy tier WATCHLIST (2013-05-17 to 2013-10-18) | 14 | +28.5% | +16.5% to +36.3% | 3 | 12 | +20.5% | 2 |
| class RICH, legacy tier AVOID (2013-09-20 to 2013-12-31) | 13 | +21.5% | +18.1% to +23.5% | 0 | 11 | +15.5% | 2 |
| FY12E (the Q3 2012 release's $4.45-4.50) (2013-01-04 to 2013-01-18) | 3 | +54.5% | +50.1% to +56.5% | 3 | 3 | +41.6% | 3 |
| FY13E (the Q4 2012 release's $4.75-4.95) (2013-01-25 to 2013-04-12) | 12 | +46.8% | +41.5% to +55.2% | 12 | 12 | +34.5% | 0 |
| FY13E (the Q1 2013 release's $4.80-4.95) (2013-04-19 to 2013-07-12) | 13 | +37.6% | +28.9% to +43.6% | 12 | 12 | +25.0% | 0 |
| FY13E (the Q2 2013 release's $4.85-4.95) (2013-07-19 to 2013-10-11) | 13 | +26.2% | +16.5% to +33.5% | 1 | 11 | +20.0% | 2 |
| FY13E (the Q3 2013 release's $4.90-4.95) (2013-10-18 to 2013-12-31) | 12 | +22.1% | +18.1% to +23.5% | 0 | 10 | +15.5% | 2 |
| latest print Q3 2012 (2013-01-04 to 2013-01-18) | 3 | +54.5% | +50.1% to +56.5% | 3 | 3 | +41.6% | 3 |
| latest print Q4 2012 (2013-01-25 to 2013-04-12) | 12 | +46.8% | +41.5% to +55.2% | 12 | 12 | +34.5% | 0 |
| latest print Q1 2013 (2013-04-19 to 2013-07-12) | 13 | +37.6% | +28.9% to +43.6% | 12 | 12 | +25.0% | 0 |
| latest print Q2 2013 (2013-07-19 to 2013-10-11) | 13 | +26.2% | +16.5% to +33.5% | 1 | 11 | +20.0% | 2 |
| latest print Q3 2013 (2013-10-18 to 2013-12-31) | 12 | +22.1% | +18.1% to +23.5% | 0 | 10 | +15.5% | 2 |
3y (53 dates with one): 21 of 53 cleared, 52 beat SPY; range +30.2% to +64.0%
1y range 3.7 39.0 excess 2y -2.3 14.0
drawdown -14.6 -12.6

## What the 2010-2013 labels suggest (hypotheses only)

- **Every one of the 209 entries made money over two years** (+16.5% to +105.7%), and 204 beat SPY (all 156 of 2010-2012, 48 of 53 in 2013). In that market a RICH call could
  hold only by missing the hurdle while also lagging SPY, so: **CHEAP held on 76 of 76 dates, FAIR on 11 of 18, RICH on 4 of 115.**
- **The CHEAP calls of 2011-07-29 to 2013-01-18 (75 dates) all held,** +50% to +106%: the August 2011 sell-off took the price to 10.7x
  the FY2011 guide while the guides kept rising ($3.85-4.05 for 2011, $4.35-4.55 for 2012).
- **The RICH calls failed in two stretches:** 2010-03 to 2011-07 (14-20x on FY10E-FY11E against a 14-17x median), +23% to +57%; and
  2013 (14-19x on FY13E at the 75th-100th percentile of a short 2009-2013 window), +17% to +55%, with only the last months of 2013 missing
  the hurdle (0 of 13 AVOID dates cleared it, but 11 of them still beat SPY).
- **The window.** From 2010-11-16 the P/E window held only 2009 onward (two to five years of a recovery with rising earnings), and its
  median fell from 17x to 13.5-14x; most RICH dates sat above that short median. In the sensitivities (run before any outcome) keeping
  2003-2007 with FY2008 as a gap moved 67 dates from RICH to CHEAP and 15 to FAIR. With hindsight that reading would have held more
  calls here; this is a label, not a reason to change the distorted-year rule, which the method applies to every ticker.
- **The landing** was BULL on 130 dates and XBULL on 76 (BASE on 3): EPS grew from $2.69 (2009, excluding the MTM adjustment) to
  $4.48 (2012), and BEAR's 0% cap was never tested.
- **The kind:** CYCLICAL then (the Aerospace risk factor), DURABLE in today's profile (`profile_drift`); label only.
- One stock in one up-cycle: "a window shortened by a distorted year reads a recovery as rich" is a hypothesis to test on other series
  where a restatement or the loss-year rule cut the window, not a rule.

# HON 2014-2017 (hindsight)

Patterns seen in `outcome.json` for the 209 HON weekly dates from 2014-01-03 to 2017-12-29. **Labels and hypotheses**: never feed them
back into the method or the fact sheet. Scored on 2026-11-30, only after the batch's build, validation outputs, README section ("HON
2014-2017") and firewall result were committed and pushed; the 2008-2013 findings above were first opened at that point too. Every date
has its 6-month, 1-, 2- and 3-year horizons. Total returns include the dividends ($0.45-$0.665 a quarter in the range) and the later
spin-offs as Yahoo's adjusted series carries them; the hurdle is +32.2% over two years; "call held" is `call_check_2y`, as above.
Tables: `python3 retro/generators/hon/findings_tables.py 2014,2015,2016,2017`.

## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-12-26) | 7 | +13.6% | +12.6% to +20.3% | 0 | 7 | +10.1% | 0 |
| class RICH, legacy tier ACCUMULATE (2014-01-24 to 2014-10-24) | 6 | +29.0% | +15.1% to +32.1% | 0 | 6 | +16.8% | 0 |
| class RICH, legacy tier WATCHLIST (2014-01-31 to 2014-12-19) | 38 | +26.4% | +13.9% to +30.5% | 0 | 38 | +12.2% | 0 |
| class FAIR, legacy tier BUY (2014-10-10 to 2014-10-10) | 1 | +27.2% | +27.2% to +27.2% | 0 | 1 | +24.8% | 1 |
| FY13E (the Q3 2013 release's $4.90-4.95) (2014-01-03 to 2014-01-17) | 3 | +13.6% | +12.6% to +18.9% | 0 | 3 | +13.5% | 0 |
| FY14E (the Q4 2013 release's $5.35-5.55) (2014-01-24 to 2014-04-11) | 12 | +18.5% | +13.5% to +28.4% | 0 | 12 | +10.3% | 0 |
| FY14E (the Q1 2014 release's $5.40-5.55) (2014-04-17 to 2014-07-11) | 13 | +27.4% | +24.1% to +30.5% | 0 | 13 | +11.9% | 0 |
| FY14E (the Q2 2014 release's $5.45-5.55) (2014-07-18 to 2014-10-10) | 13 | +27.2% | +23.3% to +32.1% | 0 | 13 | +13.6% | 1 |
| FY14E (the Q3 2014 release's $5.50-5.55) (2014-10-17 to 2014-12-26) | 11 | +20.3% | +18.5% to +27.9% | 0 | 11 | +14.0% | 0 |
| latest print Q3 2013 (2014-01-03 to 2014-01-17) | 3 | +13.6% | +12.6% to +18.9% | 0 | 3 | +13.5% | 0 |
| latest print Q4 2013 (2014-01-24 to 2014-04-11) | 12 | +18.5% | +13.5% to +28.4% | 0 | 12 | +10.3% | 0 |
| latest print Q1 2014 (2014-04-17 to 2014-07-11) | 13 | +27.4% | +24.1% to +30.5% | 0 | 13 | +11.9% | 0 |
| latest print Q2 2014 (2014-07-18 to 2014-10-10) | 13 | +27.2% | +23.3% to +32.1% | 0 | 13 | +13.6% | 1 |
| latest print Q3 2014 (2014-10-17 to 2014-12-26) | 11 | +20.3% | +18.5% to +27.9% | 0 | 11 | +14.0% | 0 |
3y (52 dates with one): 20 of 52 cleared, 52 beat SPY; range +36.1% to +72.0%
1y range 2.5 19.3 excess 2y 3.0 17.9
drawdown -14.6 -14.6

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2015-01-02 to 2015-05-22) | 9 | +24.1% | +20.8% to +29.8% | 0 | 9 | +11.7% | 0 |
| class RICH, legacy tier ACCUMULATE (2015-01-23 to 2015-12-31) | 34 | +35.5% | +19.6% to +57.7% | 25 | 34 | +16.4% | 0 |
| class RICH, legacy tier BUY (2015-01-30 to 2015-09-11) | 3 | +42.6% | +27.2% to +45.3% | 2 | 3 | +24.1% | 0 |
| class FAIR, legacy tier BUY (2015-08-21 to 2015-08-21) | 1 | +42.9% | +42.9% to +42.9% | 1 | 1 | +25.1% | 0 |
| class CHEAP, legacy tier BUY (2015-09-04 to 2015-12-11) | 6 | +54.1% | +46.3% to +62.1% | 6 | 6 | +31.6% | 6 |
| FY14E (the Q3 2014 release's $5.50-5.55) (2015-01-02 to 2015-01-16) | 3 | +24.1% | +20.8% to +25.5% | 0 | 3 | +13.7% | 0 |
| FY15E (the Q4 2014 release's $5.95-6.15) (2015-01-23 to 2015-04-10) | 12 | +25.9% | +19.6% to +30.6% | 0 | 12 | +12.0% | 0 |
| FY15E (the Q1 2015 release's $6.00-6.15) (2015-04-17 to 2015-07-10) | 13 | +33.5% | +26.7% to +37.0% | 9 | 13 | +15.1% | 0 |
| FY15E (the Q2 2015 release's $6.05-6.15) (2015-07-17 to 2015-10-09) | 13 | +42.9% | +33.5% to +56.8% | 13 | 13 | +25.1% | 4 |
| FY15E (the Q3 2015 release's $6.10) (2015-10-16 to 2015-12-31) | 12 | +52.4% | +45.6% to +62.1% | 12 | 12 | +28.8% | 2 |
| latest print Q3 2014 (2015-01-02 to 2015-01-16) | 3 | +24.1% | +20.8% to +25.5% | 0 | 3 | +13.7% | 0 |
| latest print Q4 2014 (2015-01-23 to 2015-04-10) | 12 | +25.9% | +19.6% to +30.6% | 0 | 12 | +12.0% | 0 |
| latest print Q1 2015 (2015-04-17 to 2015-07-10) | 13 | +33.5% | +26.7% to +37.0% | 9 | 13 | +15.1% | 0 |
| latest print Q2 2015 (2015-07-17 to 2015-10-09) | 13 | +42.9% | +33.5% to +56.8% | 13 | 13 | +25.1% | 4 |
| latest print Q3 2015 (2015-10-16 to 2015-12-31) | 12 | +52.4% | +45.6% to +62.1% | 12 | 12 | +28.8% | 2 |
3y (53 dates with one): 32 of 53 cleared, 53 beat SPY; range +33.1% to +86.6%
1y range -2.5 26.6 excess 2y 5.0 25.6
drawdown -14.6 -11.3

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2016-01-08 to 2016-10-07) | 8 | +62.3% | +50.2% to +69.8% | 8 | 8 | +38.3% | 8 |
| class FAIR, legacy tier BUY (2016-02-19 to 2016-02-19) | 1 | +49.2% | +49.2% to +49.2% | 1 | 1 | +30.8% | 1 |
| class RICH, legacy tier ACCUMULATE (2016-03-04 to 2016-12-30) | 23 | +37.3% | +22.8% to +51.2% | 21 | 19 | +28.5% | 1 |
| class RICH, legacy tier WATCHLIST (2016-04-15 to 2016-12-23) | 17 | +35.6% | +20.4% to +49.9% | 11 | 12 | +28.3% | 3 |
| class RICH, legacy tier BUY (2016-10-14 to 2016-11-04) | 3 | +47.6% | +45.4% to +50.1% | 3 | 3 | +40.0% | 0 |
| FY15E (the Q3 2015 release's $6.10) (2016-01-08 to 2016-01-22) | 3 | +68.3% | +63.3% to +69.8% | 3 | 3 | +40.6% | 3 |
| FY16E (the Q4 2015 release's $6.45-6.70) (2016-01-29 to 2016-04-15) | 12 | +47.1% | +32.8% to +62.3% | 12 | 12 | +30.6% | 5 |
| FY16E (the Q1 2016 release's $6.55-6.70) (2016-04-22 to 2016-07-15) | 13 | +35.0% | +27.9% to +37.3% | 9 | 4 | +26.7% | 4 |
| FY16E (the Q2 2016 release's $6.60-6.70) (2016-07-22 to 2016-09-30) | 11 | +42.3% | +37.3% to +51.2% | 11 | 11 | +28.7% | 0 |
| FY16E (the 8-K of 2016-10-06's $6.60-6.64) (2016-10-07 to 2016-10-07) | 1 | +60.4% | +60.4% to +60.4% | 1 | 1 | +42.0% | 1 |
| FY16E (the 8-K of 2016-10-13's $6.60-6.64) (2016-10-14 to 2016-10-14) | 1 | +50.1% | +50.1% to +50.1% | 1 | 1 | +39.7% | 0 |
| FY16E (the Q3 2016 release's $6.60-6.64) (2016-10-21 to 2016-12-30) | 11 | +39.6% | +20.4% to +47.6% | 7 | 11 | +35.0% | 0 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +68.3% | +63.3% to +69.8% | 3 | 3 | +40.6% | 3 |
| latest print Q4 2015 (2016-01-29 to 2016-04-15) | 12 | +47.1% | +32.8% to +62.3% | 12 | 12 | +30.6% | 5 |
| latest print Q1 2016 (2016-04-22 to 2016-07-15) | 13 | +35.0% | +27.9% to +37.3% | 9 | 4 | +26.7% | 4 |
| latest print Q2 2016 (2016-07-22 to 2016-10-14) | 13 | +42.4% | +37.3% to +60.4% | 13 | 13 | +29.1% | 1 |
| latest print Q3 2016 (2016-10-21 to 2016-12-30) | 11 | +39.6% | +20.4% to +47.6% | 7 | 11 | +35.0% | 0 |
3y (52 dates with one): 51 of 52 cleared, 52 beat SPY; range +48.8% to +81.9%
1y range 9.6 39.7 excess 2y -6.9 22.0
drawdown -22.6 -11.3

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2017-01-06 to 2017-04-21) | 6 | +30.6% | +23.4% to +43.5% | 1 | 6 | +28.1% | 0 |
| class RICH, legacy tier AVOID (2017-02-10 to 2017-12-29) | 46 | +32.7% | +23.3% to +43.3% | 26 | 45 | +18.5% | 1 |
| FY16E (the Q3 2016 release's $6.60-6.64) (2017-01-06 to 2017-01-20) | 3 | +26.3% | +23.4% to +30.6% | 0 | 3 | +28.4% | 0 |
| FY17E (no guide: FY16's $6.60) (2017-01-27 to 2017-04-13) | 12 | +33.1% | +29.2% to +43.3% | 8 | 12 | +22.1% | 0 |
| FY17E (the Q1 2017 release's $6.90-7.10) (2017-04-21 to 2017-07-14) | 13 | +40.6% | +32.5% to +43.5% | 13 | 13 | +18.5% | 0 |
| FY17E (the Q2 2017 release's $7.00-7.10) (2017-07-21 to 2017-10-06) | 12 | +30.5% | +23.3% to +37.0% | 4 | 12 | +18.6% | 0 |
| FY17E (the 8-K of 2017-10-10's $7.05-7.10) (2017-10-13 to 2017-10-13) | 1 | +23.5% | +23.5% to +23.5% | 0 | 1 | +15.0% | 0 |
| FY17E (the Q3 2017 release's $7.05-7.10) (2017-10-20 to 2017-12-29) | 11 | +24.9% | +23.3% to +34.1% | 2 | 10 | +12.4% | 1 |
| latest print Q3 2016 (2017-01-06 to 2017-01-20) | 3 | +26.3% | +23.4% to +30.6% | 0 | 3 | +28.4% | 0 |
| latest print Q4 2016 (2017-01-27 to 2017-04-13) | 12 | +33.1% | +29.2% to +43.3% | 8 | 12 | +22.1% | 0 |
| latest print Q1 2017 (2017-04-21 to 2017-07-14) | 13 | +40.6% | +32.5% to +43.5% | 13 | 13 | +18.5% | 0 |
| latest print Q2 2017 (2017-07-21 to 2017-10-13) | 13 | +29.6% | +23.3% to +37.0% | 4 | 13 | +18.6% | 0 |
| latest print Q3 2017 (2017-10-20 to 2017-12-29) | 11 | +24.9% | +23.3% to +34.1% | 2 | 10 | +12.4% | 1 |
3y (52 dates with one): 9 of 52 cleared, 20 beat SPY; range +7.6% to +70.2%
1y range -10.0 41.6 excess 2y -0.6 16.7
drawdown -22.6 -22.6

## What the 2014-2017 labels suggest (hypotheses only)

- **RICH rarely held:** 192 RICH dates returned a median +31.3% over two years (+12.6% to +57.7%), every one in a positive range, and
  only 5 held the call (each RICH date beat or matched SPY in 2014-2015; 183 of 192 did over the whole range). Every one of the 209 dates
  landed in the BULL or XBULL scenario (147 and 62). The window's median (13.8x rising to 15.9x) is the 2009-2013 regime on the
  company's EPS; the stock spent 2014-2017 at 16-22x, and the class read that premium as rich throughout.
- **CHEAP held every time:** the 14 CHEAP dates (13 between 2015-09-04 and 2016-02-26, and 2016-10-07) returned +46.3% to +69.8%, all
  clearing the hurdle and beating SPY; the 3 FAIR dates +27.2% to +49.2%. The dips that made them CHEAP (15.3-16.2x) were the
  best entries of the range, as the ranking within the series would suggest; the absolute level of the threshold is what missed.
- **The frozen signals mattered most in the sensitivities** (136 classes at XBULL, mostly RICH to FAIR); at XBULL the classes would have
  been closer to the outcomes. This is a hypothesis about the signals' 1998-2006 thresholds (wide bands from the 2001-2003 swings), not a
  rule to change: changing them would be a new method version with a full re-run, never a tuning to these outcomes.
- **The earlier window would have helped:** FY2008 as a gap only (2003-2007 kept, a higher median) moves 57 RICH dates to FAIR; the
  2010-2013 batch saw the same call move classes the other way. The window's length and regime are the series' recurring question.
- **2017's AVOID tier** (46 dates, 18.8-21.7x) still returned +23.3% to +43.3% over two years through the 2018 spin-offs; the
  3-year horizon is weaker (9 of 52 cleared, 20 beat SPY), so the late-2017 RICH reads look better at three years than at two.

# HON 2018-2021 (hindsight)

Patterns seen in `outcome.json` for the 209 HON weekly dates from 2018-01-05 to 2021-12-31. **Labels and hypotheses**: never feed them
back into the method or the fact sheet. Scored on 2026-11-30, only after the batch's build, validation outputs, README section ("HON
2018-2021") and firewall result were committed and pushed; the 2008-2017 findings above were first opened at that point too, and only for
their format. Every date has its 6-month, 1-, 2- and 3-year horizons. Total returns include the dividends ($0.745-$0.93 a quarter in the
range) and the Garrett and Resideo distributions as Yahoo's adjusted series carries them; the hurdle is +32.2% over two years; "call
held" is `call_check_2y`, as above. Tables: `python3 retro/generators/hon/findings_tables.py 2018,2019,2020,2021` (which gains a reading
of the suspended-guide label; no other change).

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-11-09) | 32 | +11.4% | -2.5% to +35.6% | 1 | 7 | +9.2% | 25 |
| class RICH, legacy tier WATCHLIST (2018-03-23 to 2018-11-30) | 16 | +8.6% | -19.6% to +47.7% | 3 | 3 | +17.2% | 13 |
| class FAIR, legacy tier ACCUMULATE (2018-12-07 to 2018-12-14) | 2 | +60.4% | +57.2% to +60.4% | 2 | 2 | +18.8% | 1 |
| class CHEAP, legacy tier BUY (2018-12-21 to 2018-12-28) | 2 | +68.1% | +65.9% to +68.1% | 2 | 2 | +25.8% | 2 |
| FY17E (the Q3 2017 release's $7.05-7.10) (2018-01-05 to 2018-01-19) | 3 | +24.2% | +21.3% to +24.6% | 0 | 3 | +9.9% | 0 |
| FY18E (the Q4 2017 release's $7.75-8.00) (2018-01-26 to 2018-04-13) | 12 | +16.0% | -19.6% to +28.1% | 0 | 3 | +19.2% | 9 |
| FY18E (the Q1 2018 release's $7.85-8.05) (2018-04-20 to 2018-07-13) | 13 | +6.2% | -1.5% to +16.5% | 0 | 0 | +15.7% | 13 |
| FY18E (the Q2 2018 release's $8.05-8.15) (2018-07-20 to 2018-10-12) | 13 | +10.5% | +3.1% to +20.4% | 0 | 0 | +4.6% | 13 |
| FY18E (the Q3 2018 release's $7.95-8.00) (2018-10-19 to 2018-12-28) | 11 | +45.1% | +20.0% to +68.1% | 8 | 8 | +11.8% | 6 |
| latest print Q3 2017 (2018-01-05 to 2018-01-19) | 3 | +24.2% | +21.3% to +24.6% | 0 | 3 | +9.9% | 0 |
| latest print Q4 2017 (2018-01-26 to 2018-04-13) | 12 | +16.0% | -19.6% to +28.1% | 0 | 3 | +19.2% | 9 |
| latest print Q1 2018 (2018-04-20 to 2018-07-13) | 13 | +6.2% | -1.5% to +16.5% | 0 | 0 | +15.7% | 13 |
| latest print Q2 2018 (2018-07-20 to 2018-10-12) | 13 | +10.5% | +3.1% to +20.4% | 0 | 0 | +4.6% | 13 |
| latest print Q3 2018 (2018-10-19 to 2018-12-28) | 11 | +45.1% | +20.0% to +68.1% | 8 | 8 | +11.8% | 6 |
3y (52 dates with one): 36 of 52 cleared, 27 beat SPY; range +33.4% to +70.8%
1y range -8.5 38.9 excess 2y -15.7 16.1
drawdown -43.3 -22.6

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2019-01-04 to 2019-01-04) | 1 | +59.7% | +59.7% to +59.7% | 1 | 1 | +21.7% | 1 |
| class FAIR, legacy tier ACCUMULATE (2019-01-11 to 2019-01-11) | 1 | +56.8% | +56.8% to +56.8% | 1 | 1 | +19.7% | 1 |
| class RICH, legacy tier WATCHLIST (2019-01-18 to 2019-02-08) | 4 | +47.4% | +40.0% to +50.1% | 4 | 1 | +16.2% | 0 |
| class RICH, legacy tier AVOID (2019-02-15 to 2019-12-27) | 46 | +36.7% | +17.5% to +51.1% | 31 | 0 | +15.4% | 15 |
| FY18E (the Q3 2018 release's $7.95-8.00) (2019-01-04 to 2019-01-25) | 4 | +56.8% | +47.4% to +59.7% | 4 | 3 | +19.7% | 2 |
| FY19E (the Q4 2018 release's $7.80-8.10) (2019-02-01 to 2019-04-12) | 11 | +40.7% | +36.9% to +45.1% | 11 | 0 | +9.2% | 0 |
| FY19E (the Q1 2019 release's $7.90-8.15) (2019-04-18 to 2019-07-12) | 13 | +33.3% | +28.1% to +44.9% | 9 | 0 | +10.8% | 4 |
| FY19E (the Q2 2019 release's $7.95-8.15) (2019-07-19 to 2019-10-11) | 13 | +37.7% | +31.7% to +51.1% | 12 | 0 | +25.2% | 1 |
| FY19E (the Q3 2019 release's $8.10-8.15) (2019-10-18 to 2019-12-27) | 11 | +26.5% | +17.5% to +37.7% | 1 | 0 | +23.6% | 10 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | +56.8% | +47.4% to +59.7% | 4 | 3 | +19.7% | 2 |
| latest print Q4 2018 (2019-02-01 to 2019-04-12) | 11 | +40.7% | +36.9% to +45.1% | 11 | 0 | +9.2% | 0 |
| latest print Q1 2019 (2019-04-18 to 2019-07-12) | 13 | +33.3% | +28.1% to +44.9% | 9 | 0 | +10.8% | 4 |
| latest print Q2 2019 (2019-07-19 to 2019-10-11) | 13 | +37.7% | +31.7% to +51.1% | 12 | 0 | +25.2% | 1 |
| latest print Q3 2019 (2019-10-18 to 2019-12-27) | 11 | +26.5% | +17.5% to +37.7% | 1 | 0 | +23.6% | 10 |
3y (52 dates with one): 3 of 52 cleared, 2 beat SPY; range +3.7% to +65.3%
1y range -25.6 35.4 excess 2y -31.0 9.1
drawdown -43.3 -43.3

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 29 | +10.0% | +2.2% to +30.1% | 0 | 3 | +18.6% | 26 |
| class RICH, legacy tier WATCHLIST (2020-02-28 to 2020-08-21) | 7 | +26.5% | +16.4% to +33.9% | 2 | 3 | +32.3% | 4 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-05-15) | 8 | +56.4% | +27.0% to +79.7% | 7 | 1 | +64.3% | 7 |
| class RICH, legacy tier BUY (2020-05-01 to 2020-06-26) | 4 | +46.4% | +35.7% to +48.2% | 4 | 3 | +55.0% | 0 |
| class RICH, legacy tier ACCUMULATE (2020-05-29 to 2020-07-10) | 5 | +28.8% | +26.0% to +39.8% | 2 | 4 | +44.2% | 0 |
| FY19E (the Q3 2019 release's $8.10-8.15) (2020-01-03 to 2020-01-24) | 4 | +22.8% | +19.6% to +23.6% | 0 | 0 | +22.0% | 4 |
| FY20E (the Q4 2019 release's $8.60-9.00) (2020-01-31 to 2020-04-24) | 13 | +27.0% | +5.4% to +79.7% | 6 | 0 | +44.9% | 12 |
| FY20E (suspended: FY19's $8.16) (2020-05-01 to 2020-10-23) | 26 | +27.0% | +2.7% to +60.3% | 9 | 12 | +32.2% | 13 |
| FY20E (the Q3 2020 release's $7.00-7.05) (2020-10-30 to 2020-12-31) | 10 | +8.8% | +2.2% to +28.9% | 0 | 2 | -7.6% | 8 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +22.8% | +19.6% to +23.6% | 0 | 0 | +22.0% | 4 |
| latest print Q4 2019 (2020-01-31 to 2020-04-24) | 13 | +27.0% | +5.4% to +79.7% | 6 | 0 | +44.9% | 12 |
| latest print Q1 2020 (2020-05-01 to 2020-07-17) | 12 | +35.7% | +16.4% to +60.3% | 7 | 8 | +44.6% | 3 |
| latest print Q2 2020 (2020-07-24 to 2020-10-23) | 14 | +19.2% | +2.7% to +33.9% | 2 | 4 | +19.7% | 10 |
| latest print Q3 2020 (2020-10-30 to 2020-12-31) | 10 | +8.8% | +2.2% to +28.9% | 0 | 2 | -7.6% | 8 |
3y (53 dates with one): 8 of 53 cleared, 11 beat SPY; range -2.2% to +79.0%
1y range -2.5 92.5 excess 2y -33.2 16.1
drawdown -43.3 -23.6

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | -8.2% | -15.9% to +10.5% | 0 | 2 | -10.0% | 50 |
| FY20E (the Q3 2020 release's $7.00-7.05) (2021-01-08 to 2021-01-22) | 3 | +3.8% | +3.7% to +8.9% | 0 | 0 | -6.1% | 3 |
| FY21E (the Q4 2020 release's $7.60-8.00) (2021-01-29 to 2021-04-16) | 12 | -1.2% | -12.6% to +10.5% | 0 | 0 | -5.9% | 12 |
| FY21E (the Q1 2021 release's $7.75-8.00) (2021-04-23 to 2021-07-16) | 13 | -8.0% | -12.7% to -0.7% | 0 | 0 | -13.4% | 13 |
| FY21E (the Q2 2021 release's $7.95-8.10) (2021-07-23 to 2021-10-15) | 13 | -13.2% | -15.9% to -5.6% | 0 | 0 | -13.1% | 13 |
| FY21E (the Q3 2021 release's $8.00-8.10) (2021-10-22 to 2021-12-31) | 11 | -3.4% | -15.4% to +4.5% | 0 | 2 | -6.6% | 9 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | +3.8% | +3.7% to +8.9% | 0 | 0 | -6.1% | 3 |
| latest print Q4 2020 (2021-01-29 to 2021-04-16) | 12 | -1.2% | -12.6% to +10.5% | 0 | 0 | -5.9% | 12 |
| latest print Q1 2021 (2021-04-23 to 2021-07-16) | 13 | -8.0% | -12.7% to -0.7% | 0 | 0 | -13.4% | 13 |
| latest print Q2 2021 (2021-07-23 to 2021-10-15) | 13 | -13.2% | -15.9% to -5.6% | 0 | 0 | -13.1% | 13 |
| latest print Q3 2021 (2021-10-22 to 2021-12-31) | 11 | -3.4% | -15.4% to +4.5% | 0 | 2 | -6.6% | 9 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -12.6% to +19.7%
1y range -23.3 9.6 excess 2y -20.2 1.7
drawdown -28.7 -23.9
landing {'XBULL': 83, 'BULL': 97, 'BASE': 28, 'BEAR': 1}
drift {'{"then": {"kind": "CYCLICAL", "risk": 2}, "today": {"kind": "DURABLE", "reviewed": "2026-09-22", "risk": 2, "why": "Honeywell: diversified industrial post-spin;', '{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "DURABLE", "reviewed": "2026-09-22", "risk": 2, "why": "Honeywell: diversified industrial post-spin; '}

## What the 2018-2021 labels suggest (hypotheses only)

- **RICH mostly held, but not where it was earned by a high multiple alone:** 195 RICH dates returned a median +14.0% over two years
  (-19.6% to +51.1%), 47 cleared the hurdle and 26 beat SPY (median excess -9.4 points); 133 held the call. It held best in 2018 (38 of
  48), 2020 after the rebound (30 of 45) and 2021 (50 of 52, every one below the hurdle, 2-year returns -15.9% to +10.5% at 25-30x the
  guides); it failed in most of 2019 (15 of 50 held), when 20-22x the FY2019 guides still returned +17.5% to +51.1%, 31 dates clearing
  the hurdle, while not one beat SPY.
- **The few CHEAP and FAIR dates were the best entries:** CHEAP 11 (December 2018 to January 2019, March to May 2020) returned a median
  +59.7% (+27.0% to +79.7%), 10 cleared the hurdle and 10 held the call; only 4 beat SPY, as the market's own rebound was larger; FAIR 3
  returned +56.8% to +60.4%. Each came from a fall in the price against a guide that held (FY18E $7.975 in late 2018, FY20E $8.80 before
  the suspension), not from the signals.
- **The suspension's reading cut both ways:** with FY19's $8.16 standing from 2020-05-01, the dates of May to October 2020 returned a
  median +27.0% (9 of 26 cleared); the encoding that keeps the Q4 2019 guide (sensitivity: 9 more CHEAP dates in May to July 2020) would
  have called more of the 2020 rebound. One window, one recession: a hypothesis, not a rule.
- **Scenarios:** 180 of 209 dates landed in BULL or XBULL (97 and 83), 28 in BASE (23 from March to September 2018, 5 in October 2021) and 1 in BEAR (2018-03-23); the 2019 dates' BASE of
  -11% to -14% (the spin-off sales read as published) was far below what followed, but moved no class (the organic reading: 0 classes).
- **The kind:** CYCLICAL to the FY2018 10-K, DURABLE from the FY2019 10-K on the words alone; label only.
- One stock, one cycle with a pandemic in it: "a RICH call at a multiple far above the window holds; one near it does not" is a hypothesis
  to test on other series, not a rule.

## HON 2022-2026 (hindsight)

HINDSIGHT: computed on 2026-11-30 from the 256 `outcome.json` files of 2022-01-07 to 2026-11-27 (`retro_tool outcome`, Yahoo daily
closes and dividends, SPY as the benchmark), after the models, validation outputs, README section and firewall result were committed and
pushed. These are hypotheses, never inputs: no rule, parameter or encoding of the archive changes because of them. Written in a new
session that did not open the 2008-2021 outcomes or findings; no comparison with earlier batches is made here.

Coverage: the 2-year horizon reaches the 144 dates to 2024-11-29 (all RICH or FAIR), the 1-year horizon the dates to 2025-11-28, the
6-month horizon the dates to 2026-05-29; the 22 CHEAP dates from 2026-07-02 have no horizon yet. Yahoo's series is adjusted for the two
spin-offs and the reverse split, so each return treats the distributed Solstice and Honeywell Aerospace shares as reinvested.

By class (median total return, median excess over SPY):

| class | dates | 6m TR / excess | 1y TR / excess | 2y TR / excess | 2y call held |
|---|---|---|---|---|---|
| RICH | 194 | +2.3% / -4.8pp (191) | +6.4% / -12.7pp (180) | +13.2% / -25.9pp (144) | 139 of 144 |
| FAIR | 29 | +8.0% / -8.0pp (28) | +9.7% / -13.5pp (19) | +18.6% / -41.0pp (8) | 0 of 8 |
| CHEAP | 33 | +13.1% / +5.0pp (11) | +8.7% / -0.4pp (5) | none yet | none yet |

By period:
- **2022 (RICH on all 52):** 2-year TR median +9.4%, excess -24.3pp; the call held on 52 of 52.
- **2023 (RICH 45, FAIR 7):** 2-year TR +15.2%, excess -32.5pp; RICH held on 45 of 45; the 7 FAIR dates (2023-03-17, September-October
  2023) lagged SPY by more than 15pp, so the FAIR call missed on all 7.
- **2024 (RICH 51, FAIR 1):** 2-year TR (48 dates) +17.0%, excess -22.2pp; the call held on 42 of 48 (the misses: 2024-04-26's FAIR and
  five RICH dates whose 2-year return cleared the 15%-a-year hurdle or the benchmark).
- **2025 to the Solstice spin-off (RICH 32, FAIR 11):** 1-year TR +9.8%, excess -10.6pp.
- **2025-10-31 to 2026-01-09 (CHEAP 11, after the Solstice spin-off):** 6-month TR +13.1%, excess +5.0pp; 1-year (5 dates) +8.7%, excess
  -0.4pp.
- **2026-01-16 to 2026-06-26 (RICH 14, FAIR 10):** 6-month TR (20 dates) -8.1%, excess -17.7pp.
- **2026-07-02 to 2026-11-27 (CHEAP 22):** no horizon yet. These are the dates that rest on the guides with Aerospace (3) and then on the
  GAAP guides with the Quantinuum deconsolidation gain (19), the batch's most outcome-sensitive reading (README, "HON 2022-2026": 19
  classes at the adjusted ranges).

Hypotheses (not rules):
- On Honeywell's own 2022-2024 dates the RICH calls on 19-27x the guides against an 18-21x ten-year median were followed by returns well
  behind SPY (139 of 144 held). Whether that reflects the multiple or the 2023-2024 market's leadership elsewhere cannot be told from one
  ticker's dates.
- The FAIR calls (multiple near the median) missed on all 8 scored dates by lagging the benchmark by more than 15pp, the same direction as
  the RICH ones: the FAIR band's ±15pp test is narrow in a period when SPY returned roughly 35-60% over two years (each date's TR less its excess).
- The short CHEAP run after the Solstice spin-off beat SPY over six months; too few dates and too short a horizon to read.
