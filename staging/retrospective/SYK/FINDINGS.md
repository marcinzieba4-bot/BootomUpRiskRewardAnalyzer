# SYK retrospective findings (hindsight)

Patterns seen in `outcome.json` for the SYK weekly dates: 105 from 2008-01-04 to 2009-12-31, all Stryker Corporation (NYSE: SYK). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time build,
validation outputs, README section and firewall result were committed and pushed (a140ffc37, 07450be30, ef2e85fb1, 80772c70d), on
2026-12-01. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today DURABLE, risk 1,
"Stryker: orthopaedics/medtech compounder") was first seen there, after every model had been built, validated and committed. Every date has
its 6-month, 1-, 2- and 3-year horizons. Total returns include the dividends (the annual $0.33 and $0.40, then $0.15 a quarter). The
15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY).

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -15.9% | -33.1% to +42.6% | 6 | 7 | -23.6% | 13 |
| FY07E $2.4 (2008-01-04 to 2008-01-18) | 3 | -22.5% | -26.9% to -13.9% | 0 | 0 | -41.6% | 0 |
| FY08E $2.88 (2008-01-25 to 2008-12-19) | 48 | -15.9% | -33.1% to +42.6% | 5 | 7 | -23.3% | 12 |
| FY08E $2.83 (2008-12-26 to 2008-12-26) | 1 | +37.6% | +37.6% to +37.6% | 1 | 0 | +30.7% | 1 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | -22.5% | -26.9% to -13.9% | 0 | 0 | -41.6% | 0 |
| latest print Q4 2007 (2008-01-25 to 2008-04-11) | 12 | -11.3% | -23.4% to -8.1% | 0 | 0 | -30.3% | 0 |
| latest print Q1 2008 (2008-04-18 to 2008-07-11) | 13 | -15.9% | -20.3% to -7.3% | 0 | 7 | -23.7% | 7 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | -24.8% | -33.1% to -0.7% | 0 | 0 | -21.3% | 0 |
| latest print Q3 2008 (2008-10-17 to 2008-12-26) | 11 | +35.0% | -5.4% to +42.6% | 6 | 0 | +29.9% | 6 |
3y (52 dates with one): 0 of 52 cleared, 2 beat SPY; range -33.3% to +30.9%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +41.5% | -5.9% to +101.7% | 30 | 21 | +32.3% | 32 |
| FY08E $2.83 (2009-01-02 to 2009-01-23) | 4 | +43.1% | +32.1% to +48.4% | 3 | 0 | +27.2% | 3 |
| FY09E $3.17 (2009-01-29 to 2009-04-17) | 12 | +80.5% | +38.2% to +101.7% | 12 | 8 | +55.5% | 12 |
| FY09E $3 (2009-04-22 to 2009-10-16) | 26 | +45.2% | +4.6% to +68.6% | 15 | 13 | +35.3% | 17 |
| FY09E $2.95 (2009-10-22 to 2009-12-31) | 11 | +0.8% | -5.9% to +11.6% | 0 | 0 | +11.2% | 0 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +43.1% | +32.1% to +48.4% | 3 | 0 | +27.2% | 3 |
| latest print Q4 2008 (2009-01-29 to 2009-04-17) | 12 | +80.5% | +38.2% to +101.7% | 12 | 8 | +55.5% | 12 |
| latest print Q1 2009 (2009-04-22 to 2009-07-17) | 13 | +57.0% | +43.1% to +68.6% | 13 | 9 | +40.0% | 13 |
| latest print Q2 2009 (2009-07-23 to 2009-10-16) | 13 | +11.6% | +4.6% to +47.6% | 2 | 4 | +28.0% | 4 |
| latest print Q3 2009 (2009-10-22 to 2009-12-31) | 11 | +0.8% | -5.9% to +11.6% | 0 | 0 | +11.2% | 0 |
3y (53 dates with one): 7 of 53 cleared, 0 beat SPY; range +9.1% to +79.0%

## What the labels suggest (hypotheses only)

- **The calls held on 45 of 105 dates,** every one CHEAP: 13 of 52 in 2008 and 32 of 53 in 2009; 36 cleared the hurdle and 28 beat SPY
  over two years. CHEAP did not mean safe: every entry fell 27-57% at some point within two years.
- **2008's CHEAP was early:** the 41 dates from January to 2008-10-10 (17.8-30.1x, on FY07E $2.40 and the FY2008 point guide of $2.88;
  under the 27x EPP floor from late February, 26% under it at most) returned -33% to -1% over two years, and 34 of them lagged SPY. The
  guide held almost to the year's end (FY2008 came in at the adjusted $2.83), but the multiple kept falling into 2009 (10x at the March
  low). The Q3 2008 print's 11 dates of October-December 2008 (13-19x, 30-52% under the floor) returned +35% at the median, 6 clearing
  the hurdle.
- **The deepest discounts were the best entries:** the Q4 2008 and Q1 2009 prints' 25 dates (9.9-13.8x FY09E, 42-59% under the floor)
  returned +38% to +102% over two years, every one clearing the hurdle. Across the series, the 58 dates 30% or more under the EPP floor
  held 38 times (median +40%); the 47 others held 7 times (median -17%).
- **The CHEAP dates after the Q3 2009 print missed** (+0.8% median, -5.9% to +11.6%; 15.6-17.6x on FY09E $2.95, 26-35% under the floor,
  BASE +1.1%/yr, three signals at BEAR): the class stayed CHEAP on the window's 30-31x median while the price ($46-52) had recovered 48-66%
  from its 2009-03-09 low of $31.19. No tested encoding, a five-year window included, moved any of them; only the signals at BEAR moved a
  class (the first two 2008 dates).
- **Scenario landing:** BEAR on all 105: the two-year price landed nearest the BEAR scenario price (the window's 10th-percentile multiple,
  17-25x, on flat EPS) on every date, so the scenarios, not only the class, rested on the 1998-2007 multiples that the recession ended.
- **The kind held:** DURABLE then (no 10-K called the business cyclical), DURABLE in today's profile, at a lower risk (1). Label only.
- One stock and two years: "a growth company's own ten-year multiple sets the CHEAP line too high when its growth halves" is a hypothesis
  to test on other medical technology companies over the same dates, not a rule.


# SYK 2010-2013: HINDSIGHT findings (labels, never inputs)

Everything below uses `outcome.json`, which was written only after the batch's build, validation outputs, README section ("SYK
2010-2013") and firewall result were committed and pushed. These are hypotheses about the method, never inputs: no fact sheet, builder,
engine or rule may use them. Tables from `python3 retro/generators/syk/findings_tables.py 2010,2011,2012,2013`; every date has a 2-year
outcome. Returns are total returns from the AS_OF close; "call held" is `call_check_2y.hit`.

**Summary.** The class was CHEAP and the tier BUY on 201 of 209 dates. The CHEAP call paid by date of entry, not by its strength: CHEAP in
2010 returned a median +5.9% over two years and beat SPY on none of 52 dates (Stryker's 2010-2012 de-rating had not finished); CHEAP in
2011 returned +19.9% (23 of 52 cleared the 15%/yr hurdle, all from the Q2 2011 print on); CHEAP in 2012 and 2013 returned +56.9% and
+46.6% and beat SPY on all 97. The 8 FAIR and RICH dates of late 2013 still returned +25.6% to +35.3% and beat SPY on all 8, so the late
RICH calls "failed" on the hurdle-based check (0 of 6 held) while the stock outperformed. The scenario landing over two years was BEAR on
109 dates and BASE on 100: the EPS paths fell short of the guides' BASE in 2010-2011.

**What it suggests (hypotheses).** (1) A CHEAP reading on a stock's own ten-year window can be early by two years when the window still
holds a higher-multiple regime (2000-2007's 20-40x); the five-year window, the batch's largest call (50 classes, CHEAP to RICH from
2012-09-14), would have turned the best-returning dates of 2012-2013 to RICH, so here the longer window was the better one. (2) The
signals and guide encodings moved almost nothing (0-8 classes), so the outcome rests on the P/E window, not on the facts' encodings.
(3) One stock over four years tests mostly "when", not "which": 2010's 0-for-52 against SPY and 2012-2013's 97-for-97 share the same
class and tier.


## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +5.9% | -5.2% to +25.5% | 0 | 0 | +1.9% | 0 |
| FY09E $2.95 (2010-01-08 to 2010-01-22) | 3 | -4.6% | -5.2% to +0.9% | 0 | 0 | -1.2% | 0 |
| FY10E $3.25 (2010-01-28 to 2010-10-15) | 38 | +6.3% | -4.2% to +25.5% | 0 | 0 | +2.4% | 0 |
| FY10E $3.29 (2010-10-21 to 2010-12-31) | 11 | +5.9% | +3.5% to +9.0% | 0 | 0 | +1.9% | 0 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | -4.6% | -5.2% to +0.9% | 0 | 0 | -1.2% | 0 |
| latest print Q4 2009 (2010-01-28 to 2010-04-16) | 12 | +0.1% | -3.5% to +11.6% | 0 | 0 | -2.1% | 0 |
| latest print Q1 2010 (2010-04-22 to 2010-07-16) | 13 | +2.7% | -4.2% to +12.6% | 0 | 0 | -0.7% | 0 |
| latest print Q2 2010 (2010-07-22 to 2010-10-15) | 13 | +16.7% | +9.9% to +25.5% | 0 | 0 | +8.7% | 0 |
| latest print Q3 2010 (2010-10-21 to 2010-12-31) | 11 | +5.9% | +3.5% to +9.0% | 0 | 0 | +1.9% | 0 |
3y (52 dates with one): 9 of 52 cleared, 0 beat SPY; range +6.9% to +58.2%
1y range -13.9 22.2 excess 2y -26.3 -11.2
drawdown -32.7 -32.7

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | +19.9% | +1.1% to +68.4% | 23 | 19 | +2.2% | 23 |
| FY10E $3.29 (2011-01-07 to 2011-01-07) | 1 | +8.1% | +8.1% to +8.1% | 0 | 0 | -1.1% | 0 |
| FY10E $3.32 (2011-01-14 to 2011-01-21) | 2 | +9.6% | +4.7% to +9.6% | 0 | 0 | -6.4% | 0 |
| FY11E $3.69 (2011-01-27 to 2011-10-14) | 38 | +14.2% | +1.1% to +59.6% | 12 | 8 | -1.7% | 12 |
| FY11E $3.72 (2011-10-21 to 2011-12-30) | 11 | +56.9% | +52.0% to +68.4% | 11 | 11 | +36.4% | 11 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +8.1% | +4.7% to +9.6% | 0 | 0 | -6.4% | 0 |
| latest print Q4 2010 (2011-01-27 to 2011-04-15) | 12 | +8.9% | +1.1% to +12.4% | 0 | 0 | -8.8% | 0 |
| latest print Q1 2011 (2011-04-21 to 2011-07-15) | 13 | +14.0% | +9.9% to +20.5% | 0 | 0 | -3.3% | 0 |
| latest print Q2 2011 (2011-07-21 to 2011-10-14) | 13 | +47.3% | +26.2% to +59.6% | 12 | 8 | +31.2% | 12 |
| latest print Q3 2011 (2011-10-21 to 2011-12-30) | 11 | +56.9% | +52.0% to +68.4% | 11 | 11 | +36.4% | 11 |
3y (52 dates with one): 24 of 52 cleared, 18 beat SPY; range +30.8% to +108.8%
1y range -19.5 26.0 excess 2y -18.2 11.3
drawdown -32.7 -10.5

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +56.9% | +41.1% to +79.3% | 52 | 52 | +42.4% | 52 |
| FY11E $3.72 (2012-01-06 to 2012-01-06) | 1 | +50.2% | +50.2% to +50.2% | 1 | 1 | +32.3% | 1 |
| FY11E $3.73 (2012-01-13 to 2012-01-20) | 2 | +53.6% | +50.9% to +53.6% | 2 | 2 | +32.4% | 2 |
| FY12E $3.72 (2012-01-26 to 2012-10-12) | 38 | +55.5% | +41.1% to +73.1% | 38 | 38 | +40.0% | 38 |
| FY12E $4.05 (2012-10-19 to 2012-12-28) | 11 | +70.9% | +56.8% to +79.3% | 11 | 11 | +51.5% | 11 |
| latest print Q3 2011 (2012-01-06 to 2012-01-20) | 3 | +50.9% | +50.2% to +53.6% | 3 | 3 | +32.3% | 3 |
| latest print Q4 2011 (2012-01-26 to 2012-04-13) | 12 | +53.9% | +41.1% to +59.2% | 12 | 12 | +30.6% | 12 |
| latest print Q1 2012 (2012-04-19 to 2012-07-13) | 13 | +58.9% | +44.5% to +73.1% | 13 | 13 | +38.4% | 13 |
| latest print Q2 2012 (2012-07-20 to 2012-10-12) | 13 | +55.8% | +50.5% to +64.2% | 13 | 13 | +44.7% | 13 |
| latest print Q3 2012 (2012-10-19 to 2012-12-28) | 11 | +70.9% | +56.8% to +79.3% | 11 | 11 | +51.5% | 11 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +70.2% to +99.2%
1y range 11.9 45.0 excess 2y 1.9 26.5
drawdown -10.5 -8.8

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-12-13) | 45 | +46.6% | +30.1% to +69.8% | 44 | 45 | +33.0% | 45 |
| class FAIR, legacy tier BUY (2013-11-01 to 2013-11-15) | 2 | +32.7% | +32.4% to +32.7% | 2 | 2 | +28.7% | 1 |
| class RICH, legacy tier BUY (2013-11-22 to 2013-12-31) | 6 | +30.1% | +25.6% to +35.3% | 2 | 6 | +28.5% | 0 |
| FY12E $4.05 (2013-01-04 to 2013-01-04) | 1 | +69.8% | +69.8% to +69.8% | 1 | 1 | +46.7% | 1 |
| FY12E $4.06 (2013-01-11 to 2013-01-18) | 2 | +64.8% | +54.0% to +64.8% | 2 | 2 | +42.0% | 2 |
| FY13E $4.33 (2013-01-25 to 2013-07-12) | 25 | +47.6% | +40.6% to +55.7% | 25 | 25 | +32.8% | 25 |
| FY13E $4.23 (2013-07-19 to 2013-12-31) | 25 | +42.0% | +25.6% to +56.2% | 20 | 25 | +28.9% | 18 |
| latest print Q3 2012 (2013-01-04 to 2013-01-18) | 3 | +64.8% | +54.0% to +69.8% | 3 | 3 | +42.0% | 3 |
| latest print Q4 2012 (2013-01-25 to 2013-04-19) | 13 | +48.2% | +40.6% to +55.7% | 13 | 13 | +32.8% | 13 |
| latest print Q1 2013 (2013-04-26 to 2013-07-12) | 12 | +47.6% | +42.2% to +54.4% | 12 | 12 | +33.4% | 12 |
| latest print Q2 2013 (2013-07-19 to 2013-10-11) | 13 | +45.9% | +42.0% to +56.2% | 13 | 13 | +34.3% | 13 |
| latest print Q3 2013 (2013-10-18 to 2013-12-31) | 12 | +32.5% | +25.6% to +39.7% | 7 | 12 | +28.7% | 5 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +53.4% to +92.0%
1y range 10.9 34.7 excess 2y 2.5 27.8
drawdown -12.7 -8.8

Scenario landing over two years: BEAR 109, BASE 100. Profile drift: the 2026 profile (DURABLE, risk 1) against the dates' DURABLE, risk 2 (label only).


# SYK 2014-2017 (hindsight)

The 209 weekly dates from 2014-01-03 to 2017-12-29, Stryker Corporation (NYSE: SYK). **Labels and hypotheses**: never feed them back into
the method or the fact sheet. Scored on 2026-12-01 only after the batch's build, validation outputs, README section and firewall result were
committed and pushed (2555d6aa4, d46bce0c8, 194d38153), in a session that had not opened the 2008-2013 outcomes or this file before then.
Every date has its 6-month, 1- and 2-year horizons and a 3-year one. The 15%/yr hurdle is +32.2% over two years. "Call held" is
`call_check_2y`: RICH should miss the hurdle and lag SPY.


## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2014-01-03 to 2014-11-21) | 47 | +39.9% | +15.9% to +51.5% | 35 | 47 | +23.0% | 0 |
| class RICH, legacy tier ACCUMULATE (2014-11-28 to 2014-12-26) | 5 | +28.4% | +21.4% to +31.0% | 0 | 5 | +15.8% | 0 |
| FY13E $4.23 (2014-01-03 to 2014-01-17) | 3 | +19.9% | +15.9% to +27.8% | 0 | 3 | +22.3% | 0 |
| FY14E $4.23 (2014-01-24 to 2014-12-26) | 49 | +39.7% | +20.0% to +51.5% | 35 | 49 | +22.7% | 0 |
| latest print Q3 2013 (2014-01-03 to 2014-01-17) | 3 | +19.9% | +15.9% to +27.8% | 0 | 3 | +22.3% | 0 |
| latest print Q4 2013 (2014-01-24 to 2014-04-17) | 13 | +31.2% | +20.0% to +42.9% | 6 | 13 | +20.1% | 0 |
| latest print Q1 2014 (2014-04-25 to 2014-07-11) | 12 | +41.5% | +35.5% to +49.3% | 12 | 12 | +21.3% | 0 |
| latest print Q2 2014 (2014-07-18 to 2014-10-10) | 13 | +45.7% | +38.4% to +51.5% | 13 | 13 | +27.8% | 0 |
| latest print Q3 2014 (2014-10-17 to 2014-12-26) | 11 | +29.3% | +21.4% to +45.1% | 4 | 11 | +20.1% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +55.4% to +91.1%
1y range -2.3 30.5 excess 2y 7.3 37.8
drawdown -16.3 -12.7

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2015-01-02 to 2015-04-17) | 11 | +36.2% | +29.0% to +47.8% | 9 | 11 | +22.2% | 0 |
| class RICH, legacy tier WATCHLIST (2015-02-13 to 2015-12-31) | 34 | +50.2% | +34.7% to +73.9% | 34 | 34 | +28.8% | 0 |
| class RICH, legacy tier AVOID (2015-07-24 to 2015-10-16) | 8 | +48.5% | +43.2% to +50.5% | 8 | 8 | +28.4% | 0 |
| FY14E $4.23 (2015-01-02 to 2015-01-23) | 4 | +34.2% | +29.0% to +36.2% | 2 | 4 | +20.9% | 0 |
| FY15E $4.23 (2015-01-29 to 2015-12-31) | 49 | +48.5% | +34.7% to +73.9% | 49 | 49 | +28.0% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | +34.2% | +29.0% to +36.2% | 2 | 4 | +20.9% | 0 |
| latest print Q4 2014 (2015-01-29 to 2015-04-17) | 12 | +44.8% | +34.7% to +47.8% | 12 | 12 | +25.8% | 0 |
| latest print Q1 2015 (2015-04-23 to 2015-07-17) | 13 | +48.6% | +39.9% to +54.7% | 13 | 13 | +26.8% | 0 |
| latest print Q2 2015 (2015-07-24 to 2015-10-16) | 13 | +48.5% | +43.2% to +52.6% | 13 | 13 | +29.4% | 0 |
| latest print Q3 2015 (2015-10-23 to 2015-12-31) | 11 | +65.9% | +61.4% to +73.9% | 11 | 11 | +41.0% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +59.1% to +91.7%
1y range -5.6 31.8 excess 2y 13.8 37.9
drawdown -16.3 -13.1

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2016-01-08 to 2016-01-08) | 1 | +89.5% | +89.5% to +89.5% | 1 | 1 | +60.0% | 0 |
| class RICH, legacy tier WATCHLIST (2016-01-15 to 2016-01-22) | 2 | +77.3% | +76.6% to +77.3% | 2 | 2 | +55.1% | 0 |
| class RICH, legacy tier AVOID (2016-01-28 to 2016-12-30) | 49 | +52.5% | +27.8% to +77.0% | 48 | 49 | +39.7% | 0 |
| FY15E $4.23 (2016-01-08 to 2016-01-22) | 3 | +77.3% | +76.6% to +89.5% | 3 | 3 | +55.1% | 0 |
| FY16E $3.78 (2016-01-28 to 2016-07-15) | 25 | +57.5% | +43.1% to +77.0% | 25 | 25 | +37.3% | 0 |
| FY16E $4.77 (2016-07-22 to 2016-10-21) | 14 | +51.9% | +46.6% to +56.7% | 14 | 14 | +40.2% | 0 |
| FY16E $4.53 (2016-10-28 to 2016-12-30) | 10 | +48.0% | +27.8% to +59.7% | 9 | 10 | +44.4% | 0 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +77.3% | +76.6% to +89.5% | 3 | 3 | +55.1% | 0 |
| latest print Q4 2015 (2016-01-28 to 2016-04-15) | 12 | +61.6% | +46.1% to +77.0% | 12 | 12 | +41.1% | 0 |
| latest print Q1 2016 (2016-04-22 to 2016-07-15) | 13 | +54.1% | +43.1% to +59.8% | 13 | 13 | +35.6% | 0 |
| latest print Q2 2016 (2016-07-22 to 2016-10-21) | 14 | +51.9% | +46.6% to +56.7% | 14 | 14 | +40.2% | 0 |
| latest print Q3 2016 (2016-10-28 to 2016-12-30) | 10 | +48.0% | +27.8% to +59.7% | 9 | 10 | +44.4% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +65.9% to +101.5%
1y range 16.6 41.5 excess 2y 9.1 41.9
drawdown -19.3 -12.4

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 48 | +45.7% | +29.4% to +59.7% | 46 | 48 | +28.0% | 0 |
| class RICH, legacy tier WATCHLIST (2017-01-26 to 2017-02-17) | 4 | +50.8% | +40.2% to +51.1% | 4 | 4 | +35.9% | 0 |
| FY16E $4.53 (2017-01-06 to 2017-01-06) | 1 | +36.5% | +36.5% to +36.5% | 1 | 1 | +41.7% | 0 |
| FY16E $4.33 (2017-01-13 to 2017-01-20) | 2 | +40.6% | +32.7% to +40.6% | 2 | 2 | +37.1% | 0 |
| FY17E $5.57 (2017-01-26 to 2017-07-21) | 26 | +46.7% | +29.4% to +52.9% | 25 | 26 | +28.9% | 0 |
| FY17E $5.15 (2017-07-28 to 2017-10-20) | 13 | +53.2% | +45.7% to +59.7% | 13 | 13 | +29.4% | 0 |
| FY17E $5.08 (2017-10-27 to 2017-12-29) | 10 | +35.3% | +31.9% to +38.8% | 9 | 10 | +25.8% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-01-20) | 3 | +36.5% | +32.7% to +40.6% | 3 | 3 | +37.1% | 0 |
| latest print Q4 2016 (2017-01-26 to 2017-04-21) | 13 | +49.5% | +38.4% to +52.9% | 13 | 13 | +30.5% | 0 |
| latest print Q1 2017 (2017-04-27 to 2017-07-21) | 13 | +41.9% | +29.4% to +50.9% | 12 | 13 | +25.1% | 0 |
| latest print Q2 2017 (2017-07-28 to 2017-10-20) | 13 | +53.2% | +45.7% to +59.7% | 13 | 13 | +29.4% | 0 |
| latest print Q3 2017 (2017-10-27 to 2017-12-29) | 10 | +35.3% | +31.9% to +38.8% | 9 | 10 | +25.8% | 0 |
3y (52 dates with one): 17 of 52 cleared, 41 beat SPY; range +10.0% to +85.2%
1y range -1.0 41.2 excess 2y 8.1 37.0
drawdown -19.3 -19.3

Scenario landing over two years: BASE 31, BULL 62, XBULL 116. Profile drift: the 2026 profile (DURABLE, risk 1) against the dates'
DURABLE, risk 2 (label only).

## What the 2014-2017 labels suggest (hypotheses only)

- **The RICH call failed on every date.** All 209 dates beat SPY over two years and 187 cleared the hurdle (median two-year total returns
  +20% to +66% by latest print); no date's call held, and 116 landed in XBULL. Legacy tiers BUY (47), ACCUMULATE, WATCHLIST and AVOID (105) all
  did well, and the AVOID dates did no worse than the BUY ones.
- **What the call rests on.** The price ran at 18-32x the anchor EPS against a ten-year median of 16.8-17.5x that still held 2008-2012's
  11-14x lows; the anchor itself was depressed by the encoding: FY13's $4.23 standing through 2015 (FY2014 excluded, every guide on the
  amortization basis giving no field) and then GAAP figures with recall, restructuring and acquisition charges in ($3.78, then guides of
  $4.28-5.69). The two encodings that moved classes in the offline sensitivity were the signals at XBULL (94 classes to FAIR or CHEAP) and
  reading the company's amortization-excluded EPS as the history and guides (36 classes); with hindsight both lean toward the better call,
  but each was measured before any outcome and neither is adopted.
- **Hypothesis:** for a serial acquirer whose amortization and recall charges recur, the rule "GAAP once the adjusted measure removes
  amortization" puts the multiple on a depressed base and the mean-reverting ten-year window then calls a compounding stock RICH for years
  (as the 2010 dates, CHEAP on the same window, lagged). One stock over four years tests mostly "when"; any rule change would be a new method
  version run on all tickers, not a SYK-specific fix.


# SYK 2018-2021 (hindsight)

The 209 weekly dates from 2018-01-05 to 2021-12-31, Stryker Corporation (NYSE: SYK). **Labels and hypotheses**: never feed them back into
the method or the fact sheet. Scored on 2026-12-01 only after the batch's build, validation outputs, README section and firewall result were
committed and pushed (850921082d, ae31322936), in a session that had not opened the 2008-2017 outcomes or this file before then. Every
date has its 6-month, 1- and 2-year horizons and a 3-year one. The 15%/yr hurdle is +32.2% over two years. "Call held" is
`call_check_2y`: RICH and FAIR should miss the hurdle and lag SPY. The tables are `findings_tables.py 2018,2019,2020,2021`.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +18.8% | -17.1% to +58.7% | 17 | 31 | +18.8% | 18 |
| FY17E $5.08 (2018-01-05 to 2018-01-26) | 4 | +34.1% | +29.2% to +35.1% | 3 | 4 | +24.7% | 0 |
| FY18E $5.97 (2018-02-01 to 2018-04-20) | 12 | +15.0% | -17.1% to +44.7% | 3 | 10 | +27.1% | 2 |
| FY18E $5.47 (2018-04-27 to 2018-07-20) | 13 | +11.9% | +4.5% to +17.4% | 0 | 4 | +16.3% | 9 |
| FY18E $5.14 (2018-07-26 to 2018-12-28) | 23 | +25.5% | +13.5% to +58.7% | 11 | 13 | +16.0% | 7 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | +34.1% | +29.2% to +35.1% | 3 | 4 | +24.7% | 0 |
| latest print Q4 2017 (2018-02-01 to 2018-04-20) | 12 | +15.0% | -17.1% to +44.7% | 3 | 10 | +27.1% | 2 |
| latest print Q1 2018 (2018-04-27 to 2018-07-20) | 13 | +11.9% | +4.5% to +17.4% | 0 | 4 | +16.3% | 9 |
| latest print Q2 2018 (2018-07-26 to 2018-10-19) | 13 | +18.8% | +13.5% to +34.5% | 2 | 6 | +15.8% | 6 |
| latest print Q3 2018 (2018-10-26 to 2018-12-28) | 10 | +41.3% | +25.3% to +58.7% | 9 | 7 | +19.4% | 1 |
3y (52 dates with one): 41 of 52 cleared, 19 beat SPY; range +38.8% to +79.1%
1y range -1.3 40.7 excess 2y -12.1 15.9
drawdown -43.8 -19.3

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-09-20) | 10 | +29.5% | +19.9% to +55.0% | 4 | 3 | +10.9% | 6 |
| class FAIR, legacy tier WATCHLIST (2019-01-31 to 2019-04-12) | 11 | +29.6% | +21.7% to +35.2% | 3 | 0 | +8.6% | 7 |
| class FAIR, legacy tier ACCUMULATE (2019-04-18 to 2019-04-18) | 1 | +45.2% | +45.2% to +45.2% | 1 | 0 | +19.2% | 1 |
| class RICH, legacy tier ACCUMULATE (2019-04-25 to 2019-12-13) | 9 | +39.3% | +27.1% to +45.1% | 6 | 0 | +21.7% | 3 |
| class RICH, legacy tier WATCHLIST (2019-05-03 to 2019-12-27) | 21 | +28.6% | +20.3% to +40.4% | 2 | 0 | +15.2% | 19 |
| FY18E $5.14 (2019-01-04 to 2019-01-25) | 4 | +54.5% | +47.1% to +55.0% | 4 | 3 | +26.0% | 0 |
| FY19E $9.34 (2019-01-31 to 2019-12-27) | 48 | +29.6% | +19.9% to +45.2% | 12 | 0 | +13.9% | 36 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | +54.5% | +47.1% to +55.0% | 4 | 3 | +26.0% | 0 |
| latest print Q4 2018 (2019-01-31 to 2019-04-18) | 12 | +30.7% | +21.7% to +45.2% | 4 | 0 | +8.8% | 8 |
| latest print Q1 2019 (2019-04-25 to 2019-07-19) | 13 | +33.2% | +21.9% to +45.1% | 7 | 0 | +15.2% | 6 |
| latest print Q2 2019 (2019-07-26 to 2019-10-25) | 14 | +26.1% | +19.9% to +31.3% | 0 | 0 | +11.8% | 14 |
| latest print Q3 2019 (2019-10-31 to 2019-12-27) | 9 | +29.3% | +20.3% to +40.3% | 1 | 0 | +24.3% | 8 |
3y (52 dates with one): 4 of 52 cleared, 0 beat SPY; range -5.1% to +81.4%
1y range -27.2 34.8 excess 2y -35.6 4.4
drawdown -43.8 -43.8

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2020-01-03 to 2020-01-24) | 4 | +28.2% | +19.9% to +30.4% | 0 | 0 | +22.4% | 4 |
| class RICH, legacy tier AVOID (2020-01-30 to 2020-12-31) | 49 | +15.3% | -4.3% to +95.4% | 11 | 0 | +26.9% | 38 |
| FY19E $9.34 (2020-01-03 to 2020-01-24) | 4 | +28.2% | +19.9% to +30.4% | 0 | 0 | +22.4% | 4 |
| FY20E $5.48 (2020-01-30 to 2020-12-31) | 49 | +15.3% | -4.3% to +95.4% | 11 | 0 | +26.9% | 38 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +28.2% | +19.9% to +30.4% | 0 | 0 | +22.4% | 4 |
| latest print Q4 2019 (2020-01-30 to 2020-04-24) | 13 | +40.8% | +12.8% to +95.4% | 9 | 0 | +39.2% | 4 |
| latest print Q1 2020 (2020-05-01 to 2020-07-24) | 13 | +17.9% | +2.9% to +36.4% | 2 | 0 | +38.0% | 11 |
| latest print Q2 2020 (2020-07-31 to 2020-10-23) | 13 | +7.0% | -4.3% to +21.2% | 0 | 0 | +21.2% | 13 |
| latest print Q3 2020 (2020-10-30 to 2020-12-31) | 10 | +2.2% | -1.7% to +16.1% | 0 | 0 | +0.5% | 10 |
3y (53 dates with one): 20 of 53 cleared, 34 beat SPY; range +19.9% to +104.2%
1y range 4.1 66.7 excess 2y -23.8 -1.9
drawdown -43.8 -16.1

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | +12.7% | -1.5% to +23.0% | 0 | 51 | -3.4% | 1 |
| FY20E $5.48 (2021-01-08 to 2021-01-22) | 3 | +9.0% | +7.4% to +9.6% | 0 | 3 | -4.2% | 0 |
| FY21E $4.2 (2021-01-29 to 2021-12-31) | 49 | +13.1% | -1.5% to +23.0% | 0 | 48 | -3.3% | 1 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | +9.0% | +7.4% to +9.6% | 0 | 3 | -4.2% | 0 |
| latest print Q4 2020 (2021-01-29 to 2021-04-23) | 13 | +15.8% | +8.7% to +21.7% | 0 | 13 | -3.7% | 0 |
| latest print Q1 2021 (2021-04-29 to 2021-07-23) | 13 | +14.7% | +9.0% to +19.6% | 0 | 13 | -5.8% | 0 |
| latest print Q2 2021 (2021-07-29 to 2021-10-22) | 13 | +5.2% | -1.5% to +10.2% | 0 | 12 | -2.5% | 1 |
| latest print Q3 2021 (2021-10-29 to 2021-12-31) | 10 | +13.3% | +0.6% to +23.0% | 0 | 10 | +4.9% | 0 |
3y (52 dates with one): 4 of 52 cleared, 46 beat SPY; range +26.2% to +63.7%
1y range -25.4 17.4 excess 2y -0.6 21.0
drawdown -32.4 -31.9

## What the 2018-2021 labels suggest (hypotheses only)

- **Call held on 97 of 209 dates** (2018 18 of 52, 2019 36 of 52, 2020 42 of 53, 2021 1 of 52). The RICH and FAIR calls missed the 15%/yr
  hurdle on most dates (165 of 209 did not clear it), but in 2018 and 2021 the stock beat SPY over two years on most dates (31 and 51), so
  the "lag SPY" half failed there; in 2019 and 2020 no date beat SPY and the call held on most dates.
- **The 12 FAIR dates of early 2019** (FY18's $9.34, its tax benefit kept at GAAP) returned +21.7% to +45.2%, in line with the RICH dates
  around them; reading FY2018 as distorted (RICH there) would not have changed the outcome bucket. A hypothesis, not a rule.
- **2021 (FY20's COVID-depressed $4.20, 44-66x):** every date RICH, none cleared the hurdle (median +12.7%), but 51 beat SPY: a high
  multiple on a trough year flagged the stock as expensive in absolute terms while it held up against the market.
- Landing over two years: XBULL 50, BULL 158, BASE 1 (label only).

These are labels for the owner's study; the method, the fact sheet and every rule stay as decided before the scoring.

# SYK 2022-2026 (HINDSIGHT: hypotheses, never inputs)

Scored after the build, validation outputs, README section ("SYK 2022-2026") and firewall result were committed and pushed. Nothing here
may feed a fact sheet, a builder or a rule. Written without opening the 2008-2021 sections above. Outcomes are short or missing for late
dates: 152 dates (2022-01-07 to 2024-11-29) have a 2-year horizon, 200 a 1-year one; the 2025 dates have 1 year at most and most 2026
dates none (computed 2026-12-01).

Base: RICH 243, FAIR 10, CHEAP 3 (all non-RICH dates in 2026, no outcome yet). On the 152 dates with a 2-year horizon (all RICH) the call
held on 67 (2022: 0 of 52; 2023: 19 of 52; 2024: 48 of 48). The 2022 dates, priced at 37-64x FY21's $5.21 GAAP EPS, returned a median
+54% over two years (47 cleared the 15%/yr hurdle, 49 beat SPY): a GAAP EPS depressed by recurring amortization and listed one-offs made
the stock look rich while the adjusted EPS rose from $9.09 to $12.19 (hypothesis: the adjusted-only guides given no field, the batch's
largest call, cost the 2022 dates; on one consistent adjusted basis the sensitivity run moved only 38 classes, all in 2026, so the
window's own GAAP median, not the basis alone, kept 2022 RICH). The 2024 dates' calls all held (median -3.7% over two years, none beat
SPY); the 2025 dates fell a median -14.5% over one year (-34.4 points against SPY), consistent with RICH so far.

Scenario landing at 2 years: BULL 110, BASE 42. Profile drift: none in kind (DURABLE then and in the 2026 profile).

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 52 | +54.2% | +14.3% to +81.4% | 47 | 49 | +42.3% | 0 |
| FY21E $4.2 (2022-01-07 to 2022-01-21) | 3 | +19.5% | +14.3% to +26.0% | 0 | 3 | +6.7% | 0 |
| FY22E $5.21 (2022-01-28 to 2022-12-30) | 49 | +58.0% | +27.7% to +81.4% | 47 | 46 | +42.3% | 0 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | +19.5% | +14.3% to +26.0% | 0 | 3 | +6.7% | 0 |
| latest print Q4 2021 (2022-01-28 to 2022-04-22) | 13 | +34.6% | +27.7% to +45.9% | 11 | 13 | +13.7% | 0 |
| latest print Q1 2022 (2022-04-29 to 2022-07-22) | 13 | +63.7% | +38.1% to +80.7% | 13 | 13 | +42.3% | 0 |
| latest print Q2 2022 (2022-07-28 to 2022-10-28) | 14 | +70.9% | +48.5% to +81.4% | 14 | 14 | +51.5% | 0 |
| latest print Q3 2022 (2022-11-02 to 2022-12-30) | 9 | +62.8% | +50.4% to +76.9% | 9 | 6 | +44.0% | 0 |
3y (52 dates with one): 37 of 52 cleared, 36 beat SPY; range +28.6% to +105.4%
1y range -1.7 56.8 excess 2y -7.0 32.8
drawdown -31.5 -16.8

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 52 | +37.5% | +14.0% to +59.8% | 33 | 2 | +30.9% | 19 |
| FY22E $5.21 (2023-01-06 to 2023-01-27) | 4 | +52.1% | +41.4% to +59.8% | 4 | 1 | +36.9% | 0 |
| FY23E $6.17 (2023-02-02 to 2023-12-29) | 48 | +36.7% | +14.0% to +50.9% | 29 | 1 | +30.4% | 19 |
| latest print Q3 2022 (2023-01-06 to 2023-01-27) | 4 | +52.1% | +41.4% to +59.8% | 4 | 1 | +36.9% | 0 |
| latest print Q4 2022 (2023-02-02 to 2023-04-28) | 13 | +38.4% | +14.0% to +50.9% | 8 | 0 | +29.5% | 5 |
| latest print Q1 2023 (2023-05-03 to 2023-07-28) | 13 | +35.6% | +29.4% to +43.9% | 9 | 1 | +25.5% | 4 |
| latest print Q2 2023 (2023-08-04 to 2023-10-27) | 13 | +39.6% | +31.0% to +49.0% | 12 | 0 | +34.9% | 1 |
| latest print Q3 2023 (2023-11-03 to 2023-12-29) | 9 | +27.2% | +19.6% to +32.1% | 0 | 0 | +29.9% | 9 |
3y (47 dates with one): 0 of 52 cleared, 0 beat SPY; range -1.1% to +49.1%
1y range 8.2 40.3 excess 2y -28.4 8.7
drawdown -16.8 -15.6

## 2024 (48 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-11-29) | 48 | -3.7% | -23.7% to +20.4% | 0 | 0 | +5.2% | 48 |
| FY23E $6.17 (2024-01-05 to 2024-01-26) | 4 | +17.6% | +16.8% to +20.4% | 0 | 0 | +20.6% | 4 |
| FY24E $8.25 (2024-02-01 to 2024-11-29) | 44 | -4.8% | -23.7% to +11.6% | 0 | 0 | +4.6% | 44 |
| latest print Q3 2023 (2024-01-05 to 2024-01-26) | 4 | +17.6% | +16.8% to +20.4% | 0 | 0 | +20.6% | 4 |
| latest print Q4 2023 (2024-02-01 to 2024-04-26) | 13 | +3.7% | -6.9% to +11.6% | 0 | 0 | +5.8% | 13 |
| latest print Q1 2024 (2024-05-02 to 2024-07-26) | 13 | -6.3% | -11.6% to +1.6% | 0 | 0 | +5.5% | 13 |
| latest print Q2 2024 (2024-08-01 to 2024-10-25) | 13 | -13.6% | -23.7% to +5.5% | 0 | 0 | -3.9% | 13 |
| latest print Q3 2024 (2024-10-31 to 2024-11-29) | 5 | -16.2% | -18.9% to -11.5% | 0 | 0 | -14.7% | 5 |
3y: none yet
1y range -6.3 27.7 excess 2y -62.3 -25.0
drawdown -33.2 -15.6
