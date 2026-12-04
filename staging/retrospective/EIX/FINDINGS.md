# EIX 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "EIX"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/EIX.json`, `retro/build_eix.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/eix/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`).

## What happened, in one paragraph

The stock fell from about $53 in January 2008 to $23.73 (2009-03-06) and ended 2009 at $34.78. Every date of 2008 before October lost
money over two years (-6% to -35%) and none beat SPY; from the October 2008 crash on, two-year returns were positive on every date
(+11% to +63%), and the dates of 2009 cleared the 15%/yr hurdle on 20 of 53 and beat SPY on 14. Calls held on 65 of 105 dates.

## Observations (hypotheses)

1. **The RICH calls of January to mid-2008 held** (24 of 24 RICH and AVOID dates, -26% to -35% over two years). They rest on a 6-yr
   window (FY2002 on, after the energy crisis years) whose median (13.0-13.4x) sat below the 14-16x the stock traded at on its core
   guide. The window's start is the batch's largest call (FY2001 kept moves 42 classes): a hypothesis is that a window that holds a
   utility's post-crisis recovery years understates its normal multiple, and these calls held partly because 2008 fell for everyone.
2. **The FAIR and early CHEAP calls of March-October 2008 failed** (FAIR 11, CHEAP 5 before October 10: -6% to -30%). An electric
   utility holding with a merchant generator (EMG) at 11-13x core EPS looked fair or cheap against its own window just before the
   merchant power margins and the multiple fell together; DURABLE (no 10-K says cyclical) hides the merchant side's commodity exposure.
3. **The CHEAP and BUY calls from 2008-10-10 to mid-2009 held** (CHEAP and BUY or ACCUMULATE: +11% to +63%; 16 of the 23 CHEAP dates of
   2009 cleared the hurdle) but none beat SPY: the stock rose with the market, not ahead of it.
4. **The RICH calls from the Q2 2009 print were wrong in sign** (16 RICH dates of 2009: +13% to +29% over two years, 9 beat SPY, none
   cleared the hurdle). On the FY09E $3.05 core guide the stock sat at 10-12x, below its window median; RICH came from BASE reading the
   2009 quarters' revenue (-15% to -19%, fuel and power prices passing through), not from the multiple. Hypothesis, as for WMB: BASE on
   reported revenue for a utility whose revenue carries fuel and purchased-power pass-through is a pro-cyclical, misleading growth input.
5. Scenario landings at two years: BASE 80, BEAR 24, BULL 1 of 105.
6. Profile drift: today's profile reads EIX as SPECIAL risk 3 (the California wildfire exposure of later years); on these dates the
   filings gave DURABLE, risk 2 and no theme. Nothing of it enters a model.

## Tables
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-07-11) | 24 | -31.1% | -34.5% to -25.6% | 0 | 0 | -36.9% | 24 |
| class FAIR, legacy tier WATCHLIST (2008-03-07 to 2008-08-29) | 10 | -23.8% | -27.0% to -18.6% | 0 | 0 | -28.3% | 5 |
| class FAIR, legacy tier AVOID (2008-07-18 to 2008-07-18) | 1 | -29.6% | -29.6% to -29.6% | 0 | 0 | -32.7% | 0 |
| class CHEAP, legacy tier WATCHLIST (2008-09-05 to 2008-09-12) | 2 | -12.6% | -13.2% to -12.6% | 0 | 0 | -20.7% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2008-09-19 to 2008-10-03) | 3 | -8.0% | -9.2% to -6.0% | 0 | 0 | -15.9% | 0 |
| class CHEAP, legacy tier BUY (2008-10-10 to 2008-12-26) | 12 | +24.7% | +10.7% to +32.5% | 1 | 0 | +6.0% | 1 |
| FY07E $3.415 (the Q3 2007 release's $3.24-3.59) (2008-01-04 to 2008-02-22) | 8 | -30.2% | -32.4% to -25.6% | 0 | 0 | -38.1% | 8 |
| FY08E $3.81 (the Q4 2007 release's $3.61-4.01) (2008-02-28 to 2008-05-02) | 10 | -27.9% | -31.7% to -24.3% | 0 | 0 | -35.9% | 6 |
| FY08E $3.81 (the Q1 2008 release's $3.61-4.01) (2008-05-09 to 2008-08-01) | 13 | -31.3% | -34.5% to -23.8% | 0 | 0 | -35.0% | 11 |
| FY08E $3.81 (the Q2 2008 release's $3.61-4.01) (2008-08-08 to 2008-10-31) | 13 | -9.2% | -21.8% to +24.7% | 0 | 0 | -16.0% | 4 |
| FY08E $3.81 (the Q3 2008 release's $3.61-4.01) (2008-11-07 to 2008-12-26) | 8 | +27.8% | +15.6% to +32.5% | 1 | 0 | +8.3% | 1 |
| latest print Q3 2007 (2008-01-04 to 2008-02-22) | 8 | -30.2% | -32.4% to -25.6% | 0 | 0 | -38.1% | 8 |
| latest print Q4 2007 (2008-02-28 to 2008-05-02) | 10 | -27.9% | -31.7% to -24.3% | 0 | 0 | -35.9% | 6 |
| latest print Q1 2008 (2008-05-09 to 2008-08-01) | 13 | -31.3% | -34.5% to -23.8% | 0 | 0 | -35.0% | 11 |
| latest print Q2 2008 (2008-08-08 to 2008-10-31) | 13 | -9.2% | -21.8% to +24.7% | 0 | 0 | -16.0% | 4 |
| latest print Q3 2008 (2008-11-07 to 2008-12-26) | 8 | +27.8% | +15.6% to +32.5% | 1 | 0 | +8.3% | 1 |
3y (52 dates with one): 0 of 52 cleared, 2 beat SPY; range -24.5% to +44.6%
1y range -49.7 18.7 excess 2y -29.1 -3.5
drawdown -56.8 -29.7
## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-05-15) | 15 | +34.0% | +18.0% to +62.9% | 8 | 0 | +23.5% | 8 |
| class CHEAP, legacy tier ACCUMULATE (2009-03-27 to 2009-07-10) | 8 | +39.1% | +34.0% to +46.7% | 8 | 0 | +22.4% | 8 |
| class FAIR, legacy tier ACCUMULATE (2009-05-08 to 2009-11-20) | 11 | +30.7% | +18.2% to +38.8% | 4 | 2 | +16.9% | 9 |
| class RICH, legacy tier ACCUMULATE (2009-08-14 to 2009-10-23) | 3 | +25.4% | +15.7% to +29.0% | 0 | 2 | +15.5% | 1 |
| class RICH, legacy tier WATCHLIST (2009-08-21 to 2009-12-31) | 13 | +16.9% | +12.9% to +26.4% | 0 | 7 | +9.6% | 6 |
| class FAIR, legacy tier WATCHLIST (2009-11-06 to 2009-11-27) | 3 | +30.0% | +19.5% to +30.5% | 0 | 3 | +13.8% | 3 |
| FY08E $3.81 (the Q3 2008 release's $3.61-4.01) (2009-01-02 to 2009-02-27) | 9 | +24.5% | +18.0% to +41.5% | 2 | 0 | +7.8% | 2 |
| FY09E $3.84 (last full year, FY08) (2009-03-03 to 2009-03-13) | 2 | +62.9% | +46.0% to +62.9% | 2 | 0 | +41.4% | 2 |
| FY09E $3.05 (the 8-K of 2009-03-16's $2.90-3.20) (2009-03-20 to 2009-05-01) | 7 | +38.1% | +34.0% to +46.9% | 7 | 0 | +22.8% | 7 |
| FY09E $3.05 (the Q1 2009 release's $2.90-3.20) (2009-05-08 to 2009-07-31) | 13 | +35.2% | +25.6% to +48.3% | 8 | 0 | +19.1% | 11 |
| FY09E $3.05 (the Q2 2009 release's $2.90-3.20) (2009-08-07 to 2009-10-30) | 13 | +16.9% | +12.9% to +36.0% | 1 | 6 | +12.8% | 8 |
| FY09E $3.05 (the Q3 2009 release's $2.95-3.15) (2009-11-06 to 2009-12-31) | 9 | +22.6% | +14.8% to +30.5% | 0 | 8 | +9.5% | 5 |
| latest print Q3 2008 (2009-01-02 to 2009-02-27) | 9 | +24.5% | +18.0% to +41.5% | 2 | 0 | +7.8% | 2 |
| latest print Q4 2008 (2009-03-03 to 2009-05-01) | 9 | +42.6% | +34.0% to +62.9% | 9 | 0 | +23.5% | 9 |
| latest print Q1 2009 (2009-05-08 to 2009-07-31) | 13 | +35.2% | +25.6% to +48.3% | 8 | 0 | +19.1% | 11 |
| latest print Q2 2009 (2009-08-07 to 2009-10-30) | 13 | +16.9% | +12.9% to +36.0% | 1 | 6 | +12.8% | 8 |
| latest print Q3 2009 (2009-11-06 to 2009-12-31) | 9 | +22.6% | +14.8% to +30.5% | 0 | 8 | +9.5% | 5 |
3y (53 dates with one): 30 of 53 cleared, 29 beat SPY; range +33.5% to +87.6%
1y range 0.3 39.1 excess 2y -43.5 11.8
drawdown -29.7 -14.5

## 2010-2013 (209 dates): HINDSIGHT, hypotheses only

Computed after the 2010-2013 build, validation outputs, README section ("EIX 2010-2013") and firewall result were committed and
pushed. Nothing here may feed the fact sheet, the builder or a rule. Returns are `retro_tool outcome`'s (Yahoo's adjusted series,
dividends in), the hurdle 15%/yr (+32.2% over two years). The tables come from `findings_tables.py 2010,2011,2012,2013`.

### What happened, in one paragraph

Edison International rose from about $33 in early 2010 to the mid-$40s by 2012 and $45-53 in 2013, and kept rising after: every one of
the 209 dates had a positive two-year total return (+18% to +58%), and the deepest drawdown within two years of any date was -19.5%. The
method called 138 dates RICH (all of 2011 from the FY2011 guide, all of 2012 on FY11's core $3.22 standing for a year the company would
not guide, and 42 of 2013), 70 FAIR (2010, early 2011 and ten dates of 2013) and 1 CHEAP. The RICH dates still cleared the two-year hurdle
on 73 of 138 and the FAIR dates on 43 of 70; the clearest separation is against the S&P 500 in 2012, where the RICH dates beat SPY over two
years on only 3 of 52 while the stock still rose about a third.

### Observations (hypotheses)

- **Little separation by class in a steadily rising utility.** FAIR cleared the hurdle on 61% of its dates, RICH on 53%; the range of two-
  year returns overlaps almost entirely. A regulated utility re-rating from 10-11x to 13-15x its current-year core EPS moved every class
  up together; the class mostly told the stock against the market, not against zero.
- **The 2012 anchor.** With no FY2012 guide, FY11's core $3.22 stood for 52 dates; the year's actual core came in far higher (published
  only on 2013-02-27), so the RICH calls of 2012 rested on an anchor that the GRC decision overtook. The returns were still +25% to +56%
  over two years, but SPY did better on 49 of 52 dates. The README's largest call (no EPS guide, 84 classes) and the rollover rule are
  where this sits; whether a withheld guide should leave the last full year standing is the owner's question, not something these
  outcomes may decide.
- **The 2011 guide below the 2010 actual** (FY11E $2.75 against FY10's $3.48, EMG's guided core loss) turned the class from FAIR to RICH
  on 2011-03-01, just before +43% over two years (9 dates, all clearing the hurdle, the call holding on none); over the 44 RICH dates of
  2011 the call held on 21, most of them late in the year.
- **The EME deconsolidation** changed little in the classes (the seam reading moves 19, EMG at BEAR 1); the 2013 dates ran +27% to +43%
  over two years and beat SPY over three years on 51 of 53.
- The 2026 profile (kind SPECIAL, risk 3, today's wildfire liability) differs from the DURABLE, risk 2 judged here: a label of hindsight
  (`profile_drift`), never an input.

### Tables


### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2010-01-08 to 2010-12-31) | 41 | +33.2% | +22.4% to +41.8% | 24 | 40 | +16.1% | 39 |
| class FAIR, legacy tier ACCUMULATE (2010-02-05 to 2010-07-30) | 11 | +48.0% | +34.4% to +57.8% | 11 | 11 | +24.1% | 1 |
| FY09E $3.05 (the Q3 2009 release's $2.95-3.15) (2010-01-08 to 2010-02-26) | 8 | +30.9% | +22.4% to +37.2% | 3 | 8 | +14.9% | 8 |
| FY10E $3.3 (the Q4 2009 release's $3.15-3.45) (2010-03-02 to 2010-04-30) | 9 | +32.6% | +30.2% to +36.6% | 6 | 9 | +15.0% | 9 |
| FY10E $3.3 (the Q1 2010 release's $3.15-3.45) (2010-05-07 to 2010-07-30) | 13 | +47.0% | +39.2% to +57.8% | 13 | 13 | +23.8% | 1 |
| FY10E $3.3 (the Q2 2010 release's $3.15-3.45) (2010-08-06 to 2010-10-22) | 12 | +39.8% | +32.9% to +41.0% | 12 | 11 | +22.4% | 12 |
| FY10E $3.525 (the Q3 2010 release's $3.45-3.60) (2010-10-29 to 2010-12-31) | 10 | +25.1% | +22.7% to +33.2% | 1 | 10 | +14.9% | 10 |
| latest print Q3 2009 (2010-01-08 to 2010-02-26) | 8 | +30.9% | +22.4% to +37.2% | 3 | 8 | +14.9% | 8 |
| latest print Q4 2009 (2010-03-02 to 2010-04-30) | 9 | +32.6% | +30.2% to +36.6% | 6 | 9 | +15.0% | 9 |
| latest print Q1 2010 (2010-05-07 to 2010-07-30) | 13 | +47.0% | +39.2% to +57.8% | 13 | 13 | +23.8% | 1 |
| latest print Q2 2010 (2010-08-06 to 2010-10-22) | 12 | +39.8% | +32.9% to +41.0% | 12 | 11 | +22.4% | 12 |
| latest print Q3 2010 (2010-10-29 to 2010-12-31) | 10 | +25.1% | +22.7% to +33.2% | 1 | 10 | +14.9% | 10 |
3y (52 dates with one): 27 of 52 cleared, 22 beat SPY; range +28.1% to +69.0%
1y range 4.4 29.3 excess 2y -1.4 24.4
drawdown -16.5 -16.5

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2011-01-07 to 2011-02-18) | 7 | +34.3% | +25.8% to +36.6% | 4 | 7 | +21.1% | 4 |
| class CHEAP, legacy tier WATCHLIST (2011-02-25 to 2011-02-25) | 1 | +34.8% | +34.8% to +34.8% | 1 | 1 | +25.0% | 1 |
| class RICH, legacy tier AVOID (2011-03-01 to 2011-12-30) | 44 | +30.9% | +18.3% to +48.7% | 21 | 16 | +21.4% | 21 |
| FY10E $3.525 (the Q3 2010 release's $3.45-3.60) (2011-01-07 to 2011-02-25) | 8 | +34.8% | +25.8% to +36.6% | 5 | 8 | +21.6% | 5 |
| FY11E $2.75 (the Q4 2010 release's $2.60-2.90) (2011-03-01 to 2011-04-29) | 9 | +43.3% | +37.3% to +48.7% | 9 | 9 | +21.2% | 0 |
| FY11E $2.75 (the Q1 2011 release's $2.60-2.90) (2011-05-03 to 2011-07-29) | 13 | +28.0% | +24.9% to +39.6% | 5 | 7 | +20.4% | 6 |
| FY11E $2.75 (the Q2 2011 release's $2.60-2.90) (2011-08-05 to 2011-10-28) | 13 | +33.9% | +26.1% to +46.8% | 7 | 0 | +28.2% | 6 |
| FY11E $2.95 (the Q3 2011 release's $2.90-3.00) (2011-11-03 to 2011-12-30) | 9 | +26.6% | +18.3% to +30.1% | 0 | 0 | +20.8% | 9 |
| latest print Q3 2010 (2011-01-07 to 2011-02-25) | 8 | +34.8% | +25.8% to +36.6% | 5 | 8 | +21.6% | 5 |
| latest print Q4 2010 (2011-03-01 to 2011-04-29) | 9 | +43.3% | +37.3% to +48.7% | 9 | 9 | +21.2% | 0 |
| latest print Q1 2011 (2011-05-03 to 2011-07-29) | 13 | +28.0% | +24.9% to +39.6% | 5 | 7 | +20.4% | 6 |
| latest print Q2 2011 (2011-08-05 to 2011-10-28) | 13 | +33.9% | +26.1% to +46.8% | 7 | 0 | +28.2% | 6 |
| latest print Q3 2011 (2011-11-03 to 2011-12-30) | 9 | +26.6% | +18.3% to +30.1% | 0 | 0 | +20.8% | 9 |
3y (52 dates with one): 38 of 52 cleared, 24 beat SPY; range +27.6% to +77.7%
1y range 7.6 34.1 excess 2y -33.3 23.2
drawdown -17.8 -15.2

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-01-06 to 2012-12-28) | 52 | +32.0% | +18.7% to +56.3% | 25 | 3 | +14.0% | 27 |
| FY11E $2.95 (the Q3 2011 release's $2.90-3.00) (2012-01-06 to 2012-02-24) | 8 | +23.8% | +18.7% to +29.3% | 0 | 0 | +16.9% | 8 |
| FY12E $3.22 (last full year, FY11) (2012-03-02 to 2012-12-28) | 44 | +32.7% | +24.8% to +56.3% | 25 | 3 | +13.3% | 19 |
| latest print Q3 2011 (2012-01-06 to 2012-02-24) | 8 | +23.8% | +18.7% to +29.3% | 0 | 0 | +16.9% | 8 |
| latest print Q4 2011 (2012-03-02 to 2012-04-27) | 9 | +36.1% | +26.3% to +42.0% | 6 | 1 | +13.2% | 3 |
| latest print Q1 2012 (2012-05-04 to 2012-07-27) | 13 | +30.1% | +24.8% to +35.2% | 3 | 0 | +9.8% | 10 |
| latest print Q2 2012 (2012-08-02 to 2012-10-26) | 13 | +32.6% | +25.7% to +41.3% | 7 | 0 | +14.6% | 6 |
| latest print Q3 2012 (2012-11-02 to 2012-12-28) | 9 | +47.5% | +40.0% to +56.3% | 9 | 2 | +22.0% | 0 |
3y (52 dates with one): 16 of 52 cleared, 17 beat SPY; range +29.9% to +78.6%
1y range 1.0 28.2 excess 2y -28.8 4.8
drawdown -17.8 -17.8

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 42 | +36.5% | +22.7% to +53.3% | 27 | 29 | +27.7% | 10 |
| class FAIR, legacy tier WATCHLIST (2013-02-28 to 2013-09-13) | 10 | +29.7% | +22.0% to +39.7% | 4 | 2 | +18.8% | 9 |
| class FAIR, legacy tier AVOID (2013-04-26 to 2013-04-26) | 1 | +20.9% | +20.9% to +20.9% | 0 | 0 | +13.4% | 0 |
| FY12E $3.22 (last full year, FY11) (2013-01-04 to 2013-02-22) | 8 | +47.3% | +40.5% to +53.3% | 8 | 6 | +23.1% | 0 |
| FY13E $3.55 (the Q4 2012 release's $3.45-3.65) (2013-02-28 to 2013-04-26) | 9 | +28.9% | +20.9% to +39.7% | 2 | 0 | +17.1% | 7 |
| FY13E $3.55 (the Q1 2013 release's $3.45-3.65) (2013-05-02 to 2013-05-31) | 5 | +29.9% | +22.7% to +38.7% | 2 | 2 | +24.5% | 3 |
| FY13E $3.35 (the 8-K of 2013-06-07's $3.25-3.45) (2013-06-07 to 2013-07-26) | 8 | +27.3% | +23.0% to +33.6% | 1 | 0 | +28.3% | 7 |
| FY13E $3.35 (the Q2 2013 release's $3.25-3.45) (2013-08-02 to 2013-10-25) | 13 | +36.9% | +27.6% to +42.8% | 11 | 13 | +32.3% | 2 |
| FY13E $3.65 (the Q3 2013 release's $3.60-3.70) (2013-10-31 to 2013-12-31) | 10 | +36.4% | +26.7% to +38.4% | 7 | 10 | +33.8% | 0 |
| latest print Q3 2012 (2013-01-04 to 2013-02-22) | 8 | +47.3% | +40.5% to +53.3% | 8 | 6 | +23.1% | 0 |
| latest print Q4 2012 (2013-02-28 to 2013-04-26) | 9 | +28.9% | +20.9% to +39.7% | 2 | 0 | +17.1% | 7 |
| latest print Q1 2013 (2013-05-02 to 2013-07-26) | 13 | +27.3% | +22.7% to +38.7% | 3 | 2 | +26.9% | 10 |
| latest print Q2 2013 (2013-08-02 to 2013-10-25) | 13 | +36.9% | +27.6% to +42.8% | 11 | 13 | +32.3% | 2 |
| latest print Q3 2013 (2013-10-31 to 2013-12-31) | 10 | +36.4% | +26.7% to +38.4% | 7 | 10 | +33.8% | 0 |
3y (53 dates with one): 34 of 53 cleared, 51 beat SPY; range +35.2% to +81.1%
1y range -0.4 49.2 excess 2y -17.5 23.1
drawdown -19.5 -13.7

## 2014-2017 (209 dates): HINDSIGHT, hypotheses only

Computed after the 2014-2017 build, validation outputs, README section ("EIX 2014-2017") and firewall result were committed and
pushed. Nothing here may feed the fact sheet, the builder or a rule. Returns are `retro_tool outcome`'s (Yahoo's adjusted series,
dividends in), the hurdle 15%/yr (+32.2% over two years). The tables come from `findings_tables.py 2014,2015,2016,2017`.

### What happened, in one paragraph

The method called every one of the 209 dates RICH (legacy tier AVOID): the price sat at 14-20x the current year's core EPS against a
ten-year median of 12x. The stock went on rising into 2016 (about $46 in early 2014 to the high $70s), so the RICH calls of 2014 and 2015 were wrong
against both zero and the market: two-year total returns of +10% to +49%, the hurdle cleared on 65 of 105 dates and SPY beaten on 91.
From 2016 the calls held: the 2016 and 2017 dates returned -22% to +26% over two years (median -4.7% and -10.8%), none cleared the hurdle,
SPY beat the stock on 103 of 104 dates, and the deepest drawdown within two years reached -42.9% (the 2018 fall, outside every model's
information). The call held on 103 of the 104 dates of 2016-2017 and on 13 of the 105 of 2014-2015.

### Observations (hypotheses)

- **A uniform RICH class that was early, not wrong on value.** The same reading (a premium to the stock's own ten-year multiples) was
  wrong for two years and then right for two; the class does not time a utility's re-rating. With one class on every date, the class
  carries no separation inside this range at all; what separates the years is only the starting multiple and the market.
- **The window's median stayed near 12x** because 2004-2012's multiples, EME and the energy-crisis aftermath among them, held it down;
  a utility whose regulated earnings grew steadily re-rated above that. Whether the history window should leave out the years of a
  business since deconsolidated (EME) is a method question for the owner; these outcomes may not decide it.
- **FY2015's withheld guide** (FY14's $4.59 standing for 35 dates) put the multiple lower than the later $3.82 guide did, and those dates
  were among the best (+27% to +49% over two years): the rollover anchor made the stock look cheaper than the company's own later range,
  and still RICH.
- **The 2016-2017 dates' losses** came mostly after the last date (late 2017 and 2018); the late-2017 drop is already in the December 2017
  prices (FY17E at 14.6x on 2017-12-29), but the models say nothing about it, as no Edison International filing of the range discusses
  it. The scenario landed BULL or XBULL on 198 dates and BASE on 11, as the bear the models drew (EPS -15.4%/yr) is not what happened
  to earnings in the two years after; the price fell on a risk the filings of the range do not name.
- The 2026 profile (kind SPECIAL, risk 3, today's wildfire liability) differs from the DURABLE, risk 2 judged here: a label of hindsight
  (`profile_drift`), never an input.

### Tables


### 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-12-26) | 52 | +34.2% | +11.8% to +45.3% | 32 | 50 | +14.1% | 2 |
| FY13E $3.65 (the Q3 2013 release's $3.60-3.70) (2014-01-03 to 2014-02-21) | 8 | +35.0% | +28.6% to +37.4% | 6 | 8 | +29.9% | 0 |
| FY14E $3.7 (the Q4 2013 release's $3.60-3.80) (2014-02-27 to 2014-04-25) | 9 | +34.4% | +26.6% to +40.9% | 6 | 9 | +10.7% | 0 |
| FY14E $3.7 (the Q1 2014 release's $3.60-3.80) (2014-05-01 to 2014-07-25) | 13 | +37.3% | +30.6% to +45.3% | 12 | 13 | +13.9% | 0 |
| FY14E $3.7 (the Q2 2014 release's $3.60-3.80) (2014-08-01 to 2014-10-24) | 13 | +32.9% | +23.4% to +43.9% | 8 | 13 | +16.7% | 0 |
| FY14E $4.3 (the Q3 2014 release's $4.25-4.35) (2014-10-30 to 2014-12-26) | 9 | +16.5% | +11.8% to +20.6% | 0 | 7 | +9.7% | 2 |
| latest print Q3 2013 (2014-01-03 to 2014-02-21) | 8 | +35.0% | +28.6% to +37.4% | 6 | 8 | +29.9% | 0 |
| latest print Q4 2013 (2014-02-27 to 2014-04-25) | 9 | +34.4% | +26.6% to +40.9% | 6 | 9 | +10.7% | 0 |
| latest print Q1 2014 (2014-05-01 to 2014-07-25) | 13 | +37.3% | +30.6% to +45.3% | 12 | 13 | +13.9% | 0 |
| latest print Q2 2014 (2014-08-01 to 2014-10-24) | 13 | +32.9% | +23.4% to +43.9% | 8 | 13 | +16.7% | 0 |
| latest print Q3 2014 (2014-10-30 to 2014-12-26) | 9 | +16.5% | +11.8% to +20.6% | 0 | 7 | +9.7% | 2 |
3y (52 dates with one): 20 of 52 cleared, 47 beat SPY; range +3.3% to +69.3%
1y range -8.2 51.3 excess 2y -1.2 35.2
drawdown -19.5 -19.5

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +36.6% | +10.4% to +49.2% | 33 | 41 | +22.9% | 11 |
| FY14E $4.3 (the Q3 2014 release's $4.25-4.35) (2015-01-02 to 2015-02-20) | 8 | +15.6% | +10.4% to +26.0% | 0 | 4 | +7.8% | 4 |
| FY15E $4.59 (last full year, FY14) (2015-02-26 to 2015-10-23) | 35 | +37.5% | +27.1% to +49.2% | 27 | 31 | +22.8% | 3 |
| FY15E $3.82 (the Q3 2015 release's $3.77-3.87) (2015-10-29 to 2015-11-06) | 2 | +40.4% | +37.8% to +40.4% | 2 | 2 | +30.7% | 0 |
| FY15E $3.82 (the 8-K of 2015-11-09's $3.77-3.87) (2015-11-13 to 2015-12-31) | 8 | +39.5% | +13.9% to +42.9% | 4 | 4 | +30.8% | 4 |
| latest print Q3 2014 (2015-01-02 to 2015-02-20) | 8 | +15.6% | +10.4% to +26.0% | 0 | 4 | +7.8% | 4 |
| latest print Q4 2014 (2015-02-26 to 2015-04-24) | 9 | +32.4% | +28.6% to +38.4% | 5 | 9 | +16.3% | 0 |
| latest print Q1 2015 (2015-04-30 to 2015-07-24) | 13 | +39.7% | +36.2% to +49.2% | 13 | 13 | +28.7% | 0 |
| latest print Q2 2015 (2015-07-31 to 2015-10-23) | 13 | +36.7% | +27.1% to +47.5% | 9 | 9 | +23.6% | 3 |
| latest print Q3 2015 (2015-10-29 to 2015-12-31) | 10 | +39.5% | +13.9% to +42.9% | 6 | 6 | +30.7% | 4 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -2.1% to +28.1%
1y range -10.9 38.2 excess 2y -21.6 29.0
drawdown -23.5 -13.0

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | -4.7% | -17.1% to +17.4% | 0 | 0 | -4.7% | 52 |
| FY15E $3.82 (the 8-K of 2015-11-09's $3.77-3.87) (2016-01-08 to 2016-02-19) | 7 | +7.8% | +2.3% to +17.4% | 0 | 0 | +24.8% | 7 |
| FY16E $3.91 (the Q4 2015 release's $3.81-4.01) (2016-02-25 to 2016-04-29) | 10 | -4.2% | -9.7% to -0.3% | 0 | 0 | +5.0% | 10 |
| FY16E $3.91 (the Q1 2016 release's $3.81-4.01) (2016-05-04 to 2016-07-22) | 12 | -9.5% | -13.5% to -4.9% | 0 | 0 | -4.0% | 12 |
| FY16E $3.91 (the Q2 2016 release's $3.81-4.01) (2016-07-29 to 2016-10-28) | 14 | +0.0% | -8.3% to +5.7% | 0 | 0 | -8.0% | 14 |
| FY16E $3.91 (the Q3 2016 release's $3.86-3.96) (2016-11-03 to 2016-12-30) | 9 | -13.7% | -17.1% to +2.0% | 0 | 0 | -7.6% | 9 |
| latest print Q3 2015 (2016-01-08 to 2016-02-19) | 7 | +7.8% | +2.3% to +17.4% | 0 | 0 | +24.8% | 7 |
| latest print Q4 2015 (2016-02-25 to 2016-04-29) | 10 | -4.2% | -9.7% to -0.3% | 0 | 0 | +5.0% | 10 |
| latest print Q1 2016 (2016-05-04 to 2016-07-22) | 12 | -9.5% | -13.5% to -4.9% | 0 | 0 | -4.0% | 12 |
| latest print Q2 2016 (2016-07-29 to 2016-10-28) | 14 | +0.0% | -8.3% to +5.7% | 0 | 0 | -8.0% | 14 |
| latest print Q3 2016 (2016-11-03 to 2016-12-30) | 9 | -13.7% | -17.1% to +2.0% | 0 | 0 | -7.6% | 9 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -9.7% to +17.2%
1y range -9.1 26.4 excess 2y -51.8 -26.5
drawdown -42.9 -24.6

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | -10.8% | -21.9% to +25.7% | 0 | 1 | -19.8% | 51 |
| FY16E $3.91 (the Q3 2016 release's $3.86-3.96) (2017-01-06 to 2017-02-17) | 7 | -15.6% | -17.3% to -11.3% | 0 | 0 | -12.7% | 7 |
| FY17E $4.14 (the Q4 2016 release's $4.04-4.24) (2017-02-23 to 2017-04-28) | 10 | -14.6% | -17.0% to -10.5% | 0 | 0 | -21.1% | 10 |
| FY17E $4.14 (the Q1 2017 release's $4.04-4.24) (2017-05-03 to 2017-07-21) | 12 | -17.1% | -21.9% to -2.6% | 0 | 0 | -20.4% | 12 |
| FY17E $4.23 (the Q2 2017 release's $4.13-4.33) (2017-07-28 to 2017-10-27) | 14 | -2.3% | -10.8% to +4.6% | 0 | 0 | -19.4% | 14 |
| FY17E $4.32 (the Q3 2017 release's $4.27-4.37) (2017-11-01 to 2017-12-29) | 9 | -5.5% | -11.1% to +25.7% | 0 | 1 | -18.9% | 8 |
| latest print Q3 2016 (2017-01-06 to 2017-02-17) | 7 | -15.6% | -17.3% to -11.3% | 0 | 0 | -12.7% | 7 |
| latest print Q4 2016 (2017-02-23 to 2017-04-28) | 10 | -14.6% | -17.0% to -10.5% | 0 | 0 | -21.1% | 10 |
| latest print Q1 2017 (2017-05-03 to 2017-07-21) | 12 | -17.1% | -21.9% to -2.6% | 0 | 0 | -20.4% | 12 |
| latest print Q2 2017 (2017-07-28 to 2017-10-27) | 14 | -2.3% | -10.8% to +4.6% | 0 | 0 | -19.4% | 14 |
| latest print Q3 2017 (2017-11-01 to 2017-12-29) | 9 | -5.5% | -11.1% to +25.7% | 0 | 1 | -18.9% | 8 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -28.7% to +16.9%
1y range -30.9 -5.7 excess 2y -44.8 0.7
drawdown -42.9 -33.1

## 2018-2021 (209 dates): HINDSIGHT, hypotheses only

Computed after the 2018-2021 build, validation outputs, README section ("EIX 2018-2021") and firewall result were committed and
pushed. Nothing here may feed the fact sheet, the builder or a rule. Returns are `retro_tool outcome`'s (Yahoo's adjusted series,
dividends in), the hurdle 15%/yr (+32.2% over two years). The tables come from `findings_tables.py 2018,2019,2020,2021`.

### What happened, in one paragraph

The method called RICH on 157 of the 209 dates, FAIR on 32 and CHEAP on 20. The stock fell from about $63 in January 2018 to $47 in
November 2018 (the Woolsey Fire), recovered to about $75 by the end of 2019, fell to $44 in March 2020, and ended 2020 near $63 and 2021
near $68 (it was about $71 at the end of 2023). The calls of 2018 and 2019 mostly held: of their 104 dates the call held on 76, and SPY
beat the stock on 94 (on every 2019 date). 2020 was mixed (held 40 of 53). The 45 RICH dates of 2021, every one resting on FY2020's GAAP
$1.98 (27-35x), were all wrong: two-year total returns of +7.6% to +44.3%, SPY beaten on all 45, the hurdle cleared on 11. Across the
range the call held on 122 of 209 dates; the scenario landed BASE on 97, BULL on 62, XBULL on 45 and BEAR on 5.

### Observations (hypotheses)

- **The 2021 RICH calls rest on one anchor.** FY2020's GAAP EPS kept its $899M after-tax wildfire charge (the year passed the one-off test
  by $34M with every listed line summed), so the last full year's $1.98 put the price at 27-35x; on the company's core $4.52 the same
  prices are 12-15x, and the core-throughout reading moved 57 RICH dates of 2020-2021 to CHEAP or FAIR (78 classes in all, the
  build's sensitivities). The
  outcomes side with the higher anchor here; whether a year whose listed charges nearly equal its income should anchor a P/E is a method
  question for the owner, and these outcomes may not decide it (the test's threshold and the recurring-amortization reading are frozen
  rules, applied as written).
- **2019 is the range's clearest success:** RICH on 40 of 52 dates at 14-19x against a 12.5-14x median, and the stock lagged SPY on every
  date (two-year excess -74% to -23%), through the 2020 fall. The FY19E core ranges of May-July 2019 ($4.82, $4.71) did not change the
  call much (RICH 18 of 22).
- **The CHEAP calls came mostly after falls** (November-December 2018 after the Woolsey Fire, early 2019, March 2020): positive two-year
  returns (+2.7% to +49.2%), but SPY beaten on only 4 of 20 and the hurdle cleared on 3. The class marks a lower price against the stock's own history, not a market
  beater; a single utility over two years mostly tests "buy lower".
- **FY2018's withheld guide** (FY17's core $4.50 standing for 53 dates, the 2018 wildfire charges coming only
  with the Q4 2018 print) kept the 2018 dates mostly
  RICH; the 2018 RICH dates returned a median -5.7%, the call holding on 29 of 36.
- **The wildfire risk itself is in no signal.** No 10-K of the range calls the business cyclical, and the live themes name no utility, so
  the models score DURABLE, risk 2 throughout; the 2026 profile (kind SPECIAL, risk 3: "California wildfire liability is an uncapped,
  legislature-decided tail") is hindsight (`profile_drift`), never an input. The drawdowns within two years (to -43%, the November 2018 and March
  2020 lows) came from that tail and the market; the models carried it only through the reported charges.

### Tables

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-10-26) | 36 | -5.7% | -21.6% to +39.0% | 3 | 7 | +5.4% | 29 |
| class FAIR, legacy tier WATCHLIST (2018-02-23 to 2018-11-01) | 5 | +12.3% | -20.6% to +32.7% | 1 | 3 | +10.8% | 4 |
| class RICH, legacy tier WATCHLIST (2018-03-29 to 2018-04-13) | 3 | -6.3% | -8.3% to +1.4% | 0 | 0 | +7.8% | 3 |
| class FAIR, legacy tier ACCUMULATE (2018-11-09 to 2018-12-14) | 2 | +12.8% | +7.8% to +12.8% | 0 | 0 | +1.5% | 0 |
| class CHEAP, legacy tier BUY (2018-11-16 to 2018-12-21) | 4 | +28.9% | +19.1% to +29.9% | 0 | 0 | +12.3% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2018-12-07 to 2018-12-28) | 2 | +16.8% | +14.4% to +16.8% | 0 | 0 | +5.0% | 0 |
| FY17E $4.32 (the Q3 2017 release's $4.27-4.37) (2018-01-05 to 2018-02-16) | 7 | +31.8% | +26.5% to +39.0% | 3 | 7 | +8.6% | 0 |
| FY18E $4.5 (last full year, FY17) (2018-02-23 to 2018-12-28) | 45 | -5.7% | -21.6% to +32.7% | 1 | 3 | +5.0% | 36 |
| latest print Q3 2017 (2018-01-05 to 2018-02-16) | 7 | +31.8% | +26.5% to +39.0% | 3 | 7 | +8.6% | 0 |
| latest print Q4 2017 (2018-02-23 to 2018-04-27) | 10 | +1.3% | -21.6% to +32.7% | 1 | 3 | +7.9% | 10 |
| latest print Q1 2018 (2018-05-03 to 2018-07-20) | 12 | -1.6% | -8.0% to +16.9% | 0 | 0 | +9.1% | 12 |
| latest print Q2 2018 (2018-07-27 to 2018-10-26) | 14 | -13.1% | -20.0% to -7.3% | 0 | 0 | -6.6% | 14 |
| latest print Q3 2018 (2018-11-01 to 2018-12-28) | 9 | +16.8% | -10.5% to +29.9% | 0 | 0 | +5.0% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -8.6% to +37.4%
1y range -7.7 38.4 excess 2y -42.5 12.5
drawdown -43.1 -33.1

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2019-01-04 to 2019-02-08) | 3 | +12.2% | +8.1% to +12.5% | 0 | 0 | +0.5% | 0 |
| class CHEAP, legacy tier BUY (2019-01-18 to 2019-06-14) | 5 | +11.4% | +2.7% to +21.9% | 0 | 0 | +3.7% | 0 |
| class FAIR, legacy tier ACCUMULATE (2019-02-15 to 2019-06-21) | 4 | -1.6% | -6.4% to +4.1% | 0 | 0 | -6.2% | 0 |
| class RICH, legacy tier AVOID (2019-03-01 to 2019-12-27) | 32 | -2.2% | -18.7% to +8.3% | 0 | 0 | -17.2% | 32 |
| class RICH, legacy tier WATCHLIST (2019-05-02 to 2019-07-19) | 8 | +4.2% | -12.6% to +8.3% | 0 | 0 | -5.2% | 8 |
| FY18E $4.5 (last full year, FY17) (2019-01-04 to 2019-02-22) | 8 | +12.2% | -1.6% to +21.9% | 0 | 0 | +2.5% | 0 |
| FY19E $4.15 (last full year, FY18) (2019-03-01 to 2019-05-24) | 13 | +1.7% | -3.3% to +8.3% | 0 | 0 | -8.1% | 13 |
| FY19E $4.82 (the 8-K of 2019-05-28's $4.72-4.92) (2019-05-31 to 2019-07-19) | 8 | -6.4% | -12.6% to +7.3% | 0 | 0 | -12.1% | 4 |
| FY19E $4.71 (the Q2 2019 release's $4.61-4.81) (2019-07-26 to 2019-10-25) | 14 | -13.7% | -18.7% to +0.4% | 0 | 0 | -19.7% | 14 |
| FY19E $4.15 (last full year, FY18; the Q3 2019 release's range no field) (2019-10-31 to 2019-12-27) | 9 | -0.5% | -3.8% to +8.3% | 0 | 0 | -17.2% | 9 |
| latest print Q3 2018 (2019-01-04 to 2019-02-22) | 8 | +12.2% | -1.6% to +21.9% | 0 | 0 | +2.5% | 0 |
| latest print Q4 2018 (2019-03-01 to 2019-04-26) | 9 | +0.7% | -3.3% to +5.3% | 0 | 0 | -9.3% | 9 |
| latest print Q1 2019 (2019-05-02 to 2019-07-19) | 12 | +2.7% | -12.6% to +8.3% | 0 | 0 | -5.2% | 8 |
| latest print Q2 2019 (2019-07-26 to 2019-10-25) | 14 | -13.7% | -18.7% to +0.4% | 0 | 0 | -19.7% | 14 |
| latest print Q3 2019 (2019-10-31 to 2019-12-27) | 9 | -0.5% | -3.8% to +8.3% | 0 | 0 | -17.2% | 9 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -9.5% to +31.2%
1y range -29.4 44.7 excess 2y -74.0 -23.3
drawdown -43.1 -43.1

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-10-23) | 29 | +19.1% | -15.9% to +33.8% | 3 | 0 | +7.3% | 26 |
| class RICH, legacy tier WATCHLIST (2020-03-13 to 2020-10-09) | 4 | +33.3% | +14.2% to +34.9% | 2 | 3 | +16.6% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2020-03-20 to 2020-09-11) | 2 | +49.2% | +47.1% to +49.2% | 2 | 1 | +28.9% | 2 |
| class FAIR, legacy tier ACCUMULATE (2020-04-03 to 2020-12-31) | 16 | +20.5% | +2.0% to +54.7% | 7 | 12 | +21.5% | 10 |
| class CHEAP, legacy tier BUY (2020-10-29 to 2020-10-29) | 1 | +17.1% | +17.1% to +17.1% | 0 | 0 | +16.4% | 0 |
| class FAIR, legacy tier BUY (2020-11-06 to 2020-11-06) | 1 | +10.6% | +10.6% to +10.6% | 0 | 0 | +11.8% | 1 |
| FY19E $4.15 (last full year, FY18; the Q3 2019 release's range no field) (2020-01-03 to 2020-02-21) | 8 | -12.1% | -15.9% to -2.7% | 0 | 0 | -22.4% | 8 |
| FY20E $3.78 (last full year, FY19; the Q4 2019 release's range no field) (2020-02-28 to 2020-04-24) | 9 | +29.9% | +2.2% to +54.7% | 3 | 0 | +3.6% | 7 |
| FY20E $3.78 (last full year, FY19; the Q1 2020 release's range no field) (2020-05-01 to 2020-07-24) | 13 | +24.5% | +15.4% to +33.1% | 2 | 0 | +10.8% | 11 |
| FY20E $3.78 (last full year, FY19; the Q2 2020 release's range no field) (2020-07-30 to 2020-09-18) | 8 | +43.1% | +33.3% to +50.1% | 8 | 8 | +23.9% | 2 |
| FY20E $3.78 (last full year, FY19; the 8-K of 2020-09-23's range no field) (2020-09-25 to 2020-10-23) | 5 | +14.2% | +1.0% to +36.0% | 1 | 3 | +16.6% | 3 |
| FY20E $3.78 (last full year, FY19; the Q3 2020 release's range no field) (2020-10-29 to 2020-12-31) | 10 | +12.8% | +2.0% to +17.1% | 0 | 5 | +3.8% | 9 |
| latest print Q3 2019 (2020-01-03 to 2020-02-21) | 8 | -12.1% | -15.9% to -2.7% | 0 | 0 | -22.4% | 8 |
| latest print Q4 2019 (2020-02-28 to 2020-04-24) | 9 | +29.9% | +2.2% to +54.7% | 3 | 0 | +3.6% | 7 |
| latest print Q1 2020 (2020-05-01 to 2020-07-24) | 13 | +24.5% | +15.4% to +33.1% | 2 | 0 | +10.8% | 11 |
| latest print Q2 2020 (2020-07-30 to 2020-10-23) | 13 | +36.0% | +1.0% to +50.1% | 9 | 11 | +23.7% | 5 |
| latest print Q3 2020 (2020-10-29 to 2020-12-31) | 10 | +12.8% | +2.0% to +17.1% | 0 | 5 | +3.8% | 9 |
3y (53 dates with one): 4 of 53 cleared, 10 beat SPY; range -3.6% to +64.5%
1y range -25.5 32.4 excess 2y -54.4 24.2
drawdown -43.1 -18.5

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2021-01-08 to 2021-01-15) | 2 | +19.2% | +16.2% to +19.2% | 0 | 2 | +4.8% | 2 |
| class FAIR, legacy tier BUY (2021-01-22 to 2021-02-05) | 2 | +23.4% | +21.8% to +23.4% | 0 | 2 | +11.1% | 1 |
| class CHEAP, legacy tier BUY (2021-01-29 to 2021-02-19) | 3 | +27.7% | +25.3% to +32.4% | 1 | 3 | +12.7% | 3 |
| class RICH, legacy tier AVOID (2021-02-26 to 2021-12-31) | 45 | +26.9% | +7.6% to +44.3% | 11 | 45 | +13.6% | 0 |
| FY20E $3.78 (last full year, FY19; the Q3 2020 release's range no field) (2021-01-08 to 2021-02-19) | 7 | +23.4% | +16.2% to +32.4% | 1 | 7 | +11.1% | 6 |
| FY21E $1.98 (last full year, FY20) (2021-02-26 to 2021-09-10) | 29 | +30.4% | +21.8% to +44.3% | 10 | 29 | +14.0% | 0 |
| FY21E $1.98 (last full year, FY20; the 8-K of 2021-09-16's range no field) (2021-09-17 to 2021-10-29) | 7 | +24.6% | +7.6% to +33.7% | 1 | 7 | +16.6% | 0 |
| FY21E $1.98 (last full year, FY20; the Q3 2021 release's range no field) (2021-11-04 to 2021-12-31) | 9 | +10.4% | +8.1% to +13.6% | 0 | 9 | +2.1% | 0 |
| latest print Q3 2020 (2021-01-08 to 2021-02-19) | 7 | +23.4% | +16.2% to +32.4% | 1 | 7 | +11.1% | 6 |
| latest print Q4 2020 (2021-02-26 to 2021-04-23) | 9 | +26.2% | +21.8% to +37.4% | 2 | 9 | +11.0% | 0 |
| latest print Q1 2021 (2021-04-29 to 2021-07-23) | 13 | +30.4% | +26.5% to +38.9% | 5 | 13 | +14.9% | 0 |
| latest print Q2 2021 (2021-07-30 to 2021-10-29) | 14 | +28.1% | +7.6% to +44.3% | 4 | 14 | +16.6% | 0 |
| latest print Q3 2021 (2021-11-04 to 2021-12-31) | 9 | +10.4% | +8.1% to +13.6% | 0 | 9 | +2.1% | 0 |
3y (52 dates with one): 13 of 52 cleared, 41 beat SPY; range +23.0% to +74.1%
1y range -3.3 30.3 excess 2y 5.9 37.2
drawdown -24.5 -24.5

## 2022-2026 (256 dates): HINDSIGHT, hypotheses only

Computed after the 2022-2026 build, validation outputs, README section ("EIX 2022-2026") and firewall result were committed and
pushed. Nothing here may feed the fact sheet, the builder or a rule. Returns are `retro_tool outcome`'s (Yahoo's adjusted series,
dividends in), the hurdle 15%/yr (+32.2% over two years). Two-year outcomes exist for the 152 dates to 2024-11-29; the 2025 dates have
one-year (48) or six-month outcomes, the 2026 dates six-month outcomes at most (22) or none. The tables come from
`findings_tables.py 2022,2023,2024` (the later years have no two-year outcome yet).

### What happened, in one paragraph

The method called RICH on 189 of the 256 dates, CHEAP on 43 and FAIR on 24. The stock traded at $55-74 through 2022-2023 ($63.62 at the
end of 2022, $71.49 at the end of 2023), rose to about $88 in late 2024, fell to about $50 in January-February 2025 after the Eaton Fire,
and traded at $48-80 in 2025-2026 ($59.51 at the end of 2025, $63.53 on 2026-11-27). The 111 RICH dates of 2022-2023, resting on FY2020's
$1.98 at 28-37x, held on 79 of 104 with a two-year outcome: the 2022 dates still returned a median +24.7% (SPY beaten on 8 of 52, the
hurdle cleared on 18, the call held on 27), the 2023 dates a median -9.3% (SPY beaten on none, the call held on all 52). The 2024 RICH
dates on FY2023's $3.12 returned a median +0.9% over two years (none beat SPY; held on all 48) and -23.9% over one year, through the
Eaton Fire fall. The 2025 dates on FY2024's $3.33 (RICH 29, FAIR 17, CHEAP 2 with a one-year outcome) returned a median +21.6% to +42.0%
over one year, the RICH dates +29.2% (SPY beaten on 16 of 29): a wrong RICH call over one year on most of 2025. The 41 CHEAP dates of
2026, on FY2025's $11.58 (4.5-6.9x), have six-month outcomes on 15: a median -14.2%, none beating SPY.

### Observations (hypotheses)

- **The excluded years made the 2022-2023 RICH calls, and they mostly held.** With FY2021 and FY2022 distorted by the one-off test, FY2020's
  GAAP $1.98 stood for three years and every date of 2022-2023 was RICH at 28-37x against a 16-17x median. On two-year outcomes the call
  held on 79 of 104 and SPY beat the stock on 96; the build's sensitivities put FY2021-FY2022 kept at GAAP at 54 classes, all from 2025,
  and the core reading (94 classes) would have moved most of these dates to CHEAP. Here the outcomes side with the GAAP anchor, as in 2021;
  whether three-year-old earnings should anchor a P/E is a method question for the owner (the rollover rule applied as written).
- **The 2025 RICH calls on FY2024's $3.33 mostly failed over one year** (median +29.2%, SPY beaten on 16 of 29, the hurdle cleared on 20):
  the fall after the Eaton Fire and the recovery as the TKM and Woolsey settlements and SB 254 came through drove the return, not the
  multiple. The FAIR and CHEAP dates of early 2025 (the post-fire lows) did best (+21.6% to +49.5%).
- **The 2026 CHEAP calls rest on settlement recoveries.** FY2025's $11.58 includes $2,043M of net recoveries the mirror test kept by $373M;
  the stock fell after the first calls (from $73.74 on 2026-02-20; six-month median -14.2%). Early evidence only (15 six-month outcomes, no
  one-year outcome); FY2025 excluded would make the same 31 dates RICH. A mirror test kept by a narrow margin produced a 3x anchor here, as
  FY2020's narrow pass produced a low one in 2021; both are frozen rules applied as written.
- **The wildfire tail is again in no signal.** DURABLE, risk 2 throughout; the Eaton Fire (January 2025) reached the models only through
  the price and, later, the reported charges. The 2026 profile (kind SPECIAL, risk 3) is hindsight (`profile_drift`), never an input.
- **Landing:** of the 152 dates with a two-year outcome, the scenario landed XBULL on 76, BULL on 60, BASE on 16 and BEAR on none.

### Tables


### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 52 | +24.9% | +3.8% to +64.7% | 18 | 8 | +8.8% | 27 |
| FY21E $1.98 (last full year, FY20; the Q3 2021 release's range no field) (2022-01-07 to 2022-02-18) | 7 | +18.9% | +17.1% to +21.1% | 0 | 7 | +10.5% | 0 |
| FY22E $1.98 (last full year, FY20; the Q4 2021 release's range no field) (2022-02-25 to 2022-04-29) | 10 | +11.7% | +3.8% to +18.8% | 0 | 0 | -0.4% | 10 |
| FY22E $1.98 (last full year, FY20; the Q1 2022 release's range no field) (2022-05-05 to 2022-07-22) | 12 | +24.2% | +13.7% to +32.4% | 1 | 0 | +8.3% | 11 |
| FY22E $1.98 (last full year, FY20; the Q2 2022 release's range no field) (2022-07-29 to 2022-10-28) | 14 | +36.9% | +24.2% to +64.7% | 9 | 1 | +5.6% | 5 |
| FY22E $1.98 (last full year, FY20; the Q3 2022 release's range no field) (2022-11-03 to 2022-12-30) | 9 | +40.5% | +31.6% to +49.7% | 8 | 0 | +17.2% | 1 |
| latest print Q3 2021 (2022-01-07 to 2022-02-18) | 7 | +18.9% | +17.1% to +21.1% | 0 | 7 | +10.5% | 0 |
| latest print Q4 2021 (2022-02-25 to 2022-04-29) | 10 | +11.7% | +3.8% to +18.8% | 0 | 0 | -0.4% | 10 |
| latest print Q1 2022 (2022-05-05 to 2022-07-22) | 12 | +24.2% | +13.7% to +32.4% | 1 | 0 | +8.3% | 11 |
| latest print Q2 2022 (2022-07-29 to 2022-10-28) | 14 | +36.9% | +24.2% to +64.7% | 9 | 1 | +5.6% | 5 |
| latest print Q3 2022 (2022-11-03 to 2022-12-30) | 9 | +40.5% | +31.6% to +49.7% | 8 | 0 | +17.2% | 1 |
3y (52 dates with one): 0 of 52 cleared, 1 beat SPY; range -14.3% to +32.9%
1y range -2.2 24.7 excess 2y -27.4 17.4
drawdown -24.5 -18.2

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 52 | -8.7% | -22.2% to +25.3% | 0 | 0 | +0.0% | 52 |
| FY22E $1.98 (last full year, FY20; the Q3 2022 release's range no field) (2023-01-06 to 2023-02-17) | 7 | -7.0% | -16.8% to +25.3% | 0 | 0 | +13.0% | 7 |
| FY23E $1.98 (last full year, FY20; the Q4 2022 release's range no field) (2023-02-24 to 2023-04-28) | 10 | -9.9% | -17.1% to -3.9% | 0 | 0 | +8.5% | 10 |
| FY23E $1.98 (last full year, FY20; the Q1 2023 release's range no field) (2023-05-04 to 2023-07-21) | 12 | -16.7% | -22.2% to -4.2% | 0 | 0 | +0.6% | 12 |
| FY23E $1.98 (last full year, FY20; the Q2 2023 release's range no field) (2023-07-28 to 2023-10-27) | 14 | -10.2% | -19.7% to +2.3% | 0 | 0 | -4.8% | 14 |
| FY23E $1.98 (last full year, FY20; the Q3 2023 release's range no field) (2023-11-03 to 2023-12-29) | 9 | -4.3% | -8.0% to +0.1% | 0 | 0 | -14.4% | 9 |
| latest print Q3 2022 (2023-01-06 to 2023-02-17) | 7 | -7.0% | -16.8% to +25.3% | 0 | 0 | +13.0% | 7 |
| latest print Q4 2022 (2023-02-24 to 2023-04-28) | 10 | -9.9% | -17.1% to -3.9% | 0 | 0 | +8.5% | 10 |
| latest print Q1 2023 (2023-05-04 to 2023-07-21) | 12 | -16.7% | -22.2% to -4.2% | 0 | 0 | +0.6% | 12 |
| latest print Q2 2023 (2023-07-28 to 2023-10-27) | 14 | -10.2% | -19.7% to +2.3% | 0 | 0 | -4.8% | 14 |
| latest print Q3 2023 (2023-11-03 to 2023-12-29) | 9 | -4.3% | -8.0% to +0.1% | 0 | 0 | -14.4% | 9 |
3y (48 dates with one): 0 of 52 cleared, 0 beat SPY; range -10.1% to +24.2%
1y range -0.6 42.6 excess 2y -69.9 -31.7
drawdown -45.3 -18.2

### 2024 (48 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-11-29) | 48 | +0.9% | -31.6% to +22.1% | 0 | 0 | -18.6% | 48 |
| FY23E $1.98 (last full year, FY20; the Q3 2023 release's range no field) (2024-01-05 to 2024-02-16) | 7 | +0.9% | -8.7% to +17.6% | 0 | 0 | -17.6% | 7 |
| FY24E $3.12 (last full year, FY23; the Q4 2023 release's range no field) (2024-02-23 to 2024-04-26) | 10 | +13.0% | +7.5% to +22.1% | 0 | 0 | -16.2% | 10 |
| FY24E $3.12 (last full year, FY23; the Q1 2024 release's range no field) (2024-05-02 to 2024-07-19) | 12 | +8.7% | -0.7% to +14.6% | 0 | 0 | -16.1% | 12 |
| FY24E $3.12 (last full year, FY23; the Q2 2024 release's range no field) (2024-07-26 to 2024-10-25) | 14 | -23.5% | -31.6% to +10.1% | 0 | 0 | -22.6% | 14 |
| FY24E $3.12 (last full year, FY23; the Q3 2024 release's range no field) (2024-10-31 to 2024-11-29) | 5 | -20.1% | -20.4% to -19.8% | 0 | 0 | -21.0% | 5 |
| latest print Q3 2023 (2024-01-05 to 2024-02-16) | 7 | +0.9% | -8.7% to +17.6% | 0 | 0 | -17.6% | 7 |
| latest print Q4 2023 (2024-02-23 to 2024-04-26) | 10 | +13.0% | +7.5% to +22.1% | 0 | 0 | -16.2% | 10 |
| latest print Q1 2024 (2024-05-02 to 2024-07-19) | 12 | +8.7% | -0.7% to +14.6% | 0 | 0 | -16.1% | 12 |
| latest print Q2 2024 (2024-07-26 to 2024-10-25) | 14 | -23.5% | -31.6% to +10.1% | 0 | 0 | -22.6% | 14 |
| latest print Q3 2024 (2024-10-31 to 2024-11-29) | 5 | -20.1% | -20.4% to -19.8% | 0 | 0 | -21.0% | 5 |
3y: none yet
1y range -33.7 13.2 excess 2y -72.0 -14.4
drawdown -45.3 -44.9
