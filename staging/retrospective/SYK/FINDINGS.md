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
