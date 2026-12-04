# VMC 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "VMC"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/VMC.json`, `retro/build_vmc.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/vmc/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`: CHEAP should clear the hurdle or beat SPY, RICH should not).

## What happened, in one paragraph

The stock (as traded) went from $71.01 (2008-01-04) to about $75 in August 2008, $35.82 (2009-03-06) and $52.67 by the end of 2009. No
date of either year cleared the 15%/yr hurdle over two years and only three (all CHEAP, in 2008) beat SPY. The 36 CHEAP dates (January to
July 2008 and five dates of October-November 2008) returned -37.5% to +4.8% over two years (median -25.8%): the call held on 3. The 68
RICH dates (from the Q2 2008 print, and every date of 2009) returned -52.6% to +28.2%: the call held on all 68, because the stock
lagged SPY's rebound through 2010-2011. Over three years no date cleared the hurdle or beat SPY. Scenario landings: BEAR 57, BASE 1, BULL
19, XBULL 28 (the 2009 scenarios rest on $0.53-0.85 of EPS, so the price landed above even XBULL).

## Observations (hypotheses)

1. **CHEAP on falling guides was a value trap.** In the first half of 2008 the stock sat at 13-16x the current FY2008 range, the 9th-13th
   percentile of its own decade, while every release cut the range ($4.95, then $4.10, then $3.05, then $2.35; FY2009 came in at $0.53).
   The cheapness was in the denominator: a guide that fell by half within the year. A downward-revision rule (a class held at most FAIR
   while the company is cutting its own EPS range) would have removed every CHEAP date of 2008; untested on other tickers.
2. **RICH in 2009 was right, but for the wrong reason.** The 2009 multiples (55-100x on a $0.53-0.85 guide) were a trough-earnings
   artefact, the classic early-cycle pattern; the price did lag SPY afterwards, so the call held, but the cause was the slow construction
   recovery, not the multiple. The best 2009 entries were the Q4 2008 print dates (February-May 2009, +7% median over two years) at
   FY08's $2.08, the anchor the EPS reading of the impairment year chose.
3. **The signals were right early.** Aggregates shipments were at or below their BASE floor from 2008 and at BEAR from the Q4 2008 print,
   the margins at BEAR, while price growth held up; a signal-led downgrade would have avoided most of 2008's CHEAP dates. The frozen price
   thresholds (BASE and BULL both 3%) gave the price signal little room to separate.
4. **The FY2008 reading moved the class, not the result.** At the 10-K's GAAP loss (FY07's $4.66 standing) the 13 dates of
   2009-03-06 to 2009-06-05 turn CHEAP; their two-year returns were -14% to +28%, none clearing the hurdle or beating SPY. Neither reading
   would have made money on those dates.
5. Profile drift: the 2026 profile files Vulcan DURABLE (risk 1, an aggregates quasi-monopoly) against CYCLICAL (risk 2) here, on the
   company's own 2007-2009 words; no theme involved.

## Tables

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-11-21) | 36 | -25.8% | -37.5% to +4.8% | 0 | 3 | -27.9% | 3 |
| class RICH, legacy tier WATCHLIST (2008-08-07 to 2008-08-07) | 1 | -34.6% | -34.6% to -34.6% | 0 | 0 | -28.0% | 1 |
| class RICH, legacy tier AVOID (2008-08-15 to 2008-12-26) | 14 | -33.4% | -52.6% to -18.1% | 0 | 0 | -33.8% | 14 |
| class FAIR, legacy tier ACCUMULATE (2008-10-03 to 2008-10-03) | 1 | -37.5% | -37.5% to -37.5% | 0 | 0 | -27.1% | 0 |
| FY07E $4.79 (last full year, FY06) (2008-01-04 to 2008-02-08) | 6 | -20.9% | -37.5% to -17.3% | 0 | 0 | -32.4% | 0 |
| FY08E $4.95 (EPS guide) (2008-02-15 to 2008-05-02) | 12 | -25.8% | -33.5% to -10.2% | 0 | 1 | -29.1% | 1 |
| FY08E $4.1 (EPS guide) (2008-05-07 to 2008-08-01) | 13 | -24.8% | -30.5% to -5.8% | 0 | 2 | -23.2% | 2 |
| FY08E $3.05 (EPS guide) (2008-08-07 to 2008-10-31) | 13 | -44.0% | -52.6% to -18.7% | 0 | 0 | -34.5% | 8 |
| FY08E $2.35 (EPS guide) (2008-11-07 to 2008-12-26) | 8 | -27.7% | -33.4% to +4.8% | 0 | 0 | -24.7% | 7 |
| latest print Q3 2007 (2008-01-04 to 2008-02-08) | 6 | -20.9% | -37.5% to -17.3% | 0 | 0 | -32.4% | 0 |
| latest print Q4 2007 (2008-02-15 to 2008-05-02) | 12 | -25.8% | -33.5% to -10.2% | 0 | 1 | -29.1% | 1 |
| latest print Q1 2008 (2008-05-07 to 2008-08-01) | 13 | -24.8% | -30.5% to -5.8% | 0 | 2 | -23.2% | 2 |
| latest print Q2 2008 (2008-08-07 to 2008-10-31) | 13 | -44.0% | -52.6% to -18.7% | 0 | 0 | -34.5% | 8 |
| latest print Q3 2008 (2008-11-07 to 2008-12-26) | 8 | -27.7% | -33.4% to +4.8% | 0 | 0 | -24.7% | 7 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -57.7% to -13.3%
1y range -44.1 26.9 excess 2y -79.3 3.3
drawdown -58.4 -50.6

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2009-01-02 to 2009-12-31) | 51 | -20.3% | -42.0% to +28.2% | 0 | 0 | -16.0% | 51 |
| class RICH, legacy tier WATCHLIST (2009-01-30 to 2009-02-06) | 2 | -10.6% | -11.7% to -10.6% | 0 | 0 | -11.1% | 2 |
| FY08E $2.35 (EPS guide) (2009-01-02 to 2009-02-06) | 6 | -19.2% | -32.8% to -10.6% | 0 | 0 | -17.2% | 6 |
| FY09E $2.08 (last full year, FY08) (2009-02-11 to 2009-06-05) | 17 | +4.3% | -13.7% to +28.2% | 0 | 0 | -2.2% | 17 |
| FY09E $0.85 (EPS guide) (2009-06-12 to 2009-07-31) | 8 | -9.4% | -23.6% to -1.4% | 0 | 0 | -4.6% | 8 |
| FY09E $0.525 (EPS guide) (2009-08-05 to 2009-12-31) | 22 | -31.3% | -42.0% to -18.6% | 0 | 0 | -21.5% | 22 |
| latest print Q3 2008 (2009-01-02 to 2009-02-06) | 6 | -19.2% | -32.8% to -10.6% | 0 | 0 | -17.2% | 6 |
| latest print Q4 2008 (2009-02-11 to 2009-05-01) | 12 | +7.1% | -12.4% to +28.2% | 0 | 0 | -1.5% | 12 |
| latest print Q1 2009 (2009-05-06 to 2009-07-31) | 13 | -9.4% | -23.6% to +4.3% | 0 | 0 | -5.0% | 13 |
| latest print Q2 2009 (2009-08-05 to 2009-10-30) | 13 | -35.2% | -42.0% to -23.5% | 0 | 0 | -21.5% | 13 |
| latest print Q3 2009 (2009-11-04 to 2009-12-31) | 9 | -28.6% | -36.0% to -18.6% | 0 | 0 | -22.2% | 9 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -38.9% to +29.0%
1y range -34.5 30.8 excess 2y -83.0 -33.3
drawdown -55.5 -41.1

# VMC 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models of 2010-2013 were built, validated, firewalled, committed and
pushed (retro/README.md, "VMC 2010-2013"). These are hypotheses for the live model, to be tested on other tickers and periods; none
may feed `retro/facts/VMC.json`, `retro/build_vmc.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/vmc/findings_tables.py 2010,2011,2012,2013` (2-year total returns from `outcome.json`; "call held"
is `call_check_2y`: CHEAP should clear the hurdle or beat SPY, RICH should not).

## What happened, in one paragraph

Every date was RICH and AVOID: from the Q4 2009 print the current-year EPS was FY2009's $0.16 (FY2010-FY2012 were losses, excluded),
so the stock priced at 170-370x a trough year. The stock (as traded) went from $52.65 (2010-01-08) and $57.27 (2010-04-23) to $26.19
(2011-10-03), then $52.05 at the end of 2012 and $59.42 at the end of 2013. The call held on 41 of the 52 dates of 2010 (median 2-year
total return +3.4%, 1 cleared the 15%/yr hurdle, 11 beat SPY) and then failed: 10 of 52 held in 2011 (median +41.1%), 12 of 52 in
2012 (+50.0%), 5 of 53 in 2013 (+73.4%). Over the range the call held on 68 of 209 dates; 126 cleared the hurdle and 126 beat SPY. The
2-year price landed at XBULL on 183 dates, BULL on 23 and BASE on 3.

## Observations (hypotheses)

- **A P/E on a trough year is not a valuation.** The rollover rule put FY09's $0.16 (about a thirteenth of FY08's $2.08 and of the
  decade's 2.2-4.8 range) under every date for four years, because the three years after it were losses with no figure excluding
  one-offs. The class then measured the depth of the earnings trough, not the price: RICH at the 79th-100th percentile of the stock's
  own range on every date, including the October 2011 low ($26.19), after which the stock more than doubled. Hypothesis for the live
  model: when the last kept year's EPS is a small fraction of the history's median, the P/E on it (and the window's percentiles, which
  then include the trough years' own 200-440x days) carries no information; an anchor on normalized earnings or on revenue and a
  through-cycle margin would be needed, decided before a series is built.
- **The other anchor was not better here.** The sensitivity that excludes FY2009 (FY08's $2.08 under every date) moved only 12
  classes (RICH to CHEAP or FAIR in September 2011 to June 2012, the dates that later did best): the window median of 19.5-21.8x, set
  by 2000-2008, made a peak-year EPS look expensive too once the price passed $40.
- **The scenarios missed the recovery's size.** BASE took the latest quarter's net sales growth (-26.5% to +12.7%), BEAR 2009's
  -92.3%/yr; the outcome landed at XBULL on 183 of 209 dates. For a cyclical in a trough, the decade's worst year as BEAR and the
  latest quarter as BASE both look backward; neither the shipment or price outlooks (components, display only) nor the 2012 EBITDA
  guidance entered a scenario.
- **2010 was the one year the call held,** and for a reason the model did not see: the stock fell 44-56% at some point within two
  years of every 2010 date (its maximum drawdowns), as shipments kept falling into 2011 and the dividend was cut to $0.01.
- **The profile drifted:** CYCLICAL/2 on every date then, DURABLE/1 in today's profile (a 2026 analysis, compared here only as a label
  after the fact).

## Tables

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-12-31) | 52 | +3.4% | -29.4% to +35.2% | 1 | 11 | -14.0% | 41 |
| FY09E $0.525 (EPS guide) (2010-01-08 to 2010-02-05) | 5 | -5.5% | -22.0% to +6.6% | 0 | 0 | -20.2% | 5 |
| FY10E $0.16 (last full year, FY09) (2010-02-10 to 2010-12-31) | 47 | +3.7% | -29.4% to +35.2% | 1 | 11 | -13.2% | 36 |
| latest print Q3 2009 (2010-01-08 to 2010-02-05) | 5 | -5.5% | -22.0% to +6.6% | 0 | 0 | -20.2% | 5 |
| latest print Q4 2009 (2010-02-10 to 2010-04-30) | 12 | -2.6% | -26.0% to +13.7% | 0 | 0 | -20.8% | 12 |
| latest print Q1 2010 (2010-05-05 to 2010-07-30) | 13 | -21.9% | -29.4% to +3.0% | 0 | 0 | -20.8% | 13 |
| latest print Q2 2010 (2010-08-04 to 2010-10-29) | 13 | +28.3% | -6.1% to +35.2% | 1 | 5 | +4.5% | 8 |
| latest print Q3 2010 (2010-11-03 to 2010-12-31) | 9 | +21.2% | +16.2% to +29.8% | 0 | 6 | +0.2% | 3 |
3y (52 dates with one): 1 of 52 cleared, 0 beat SPY; range -15.2% to +52.1%

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-12-30) | 52 | +41.1% | +5.8% to +95.5% | 37 | 38 | +30.0% | 10 |
| FY10E $0.16 (last full year, FY09) (2011-01-07 to 2011-01-28) | 4 | +38.1% | +33.1% to +41.9% | 4 | 4 | +7.3% | 0 |
| FY11E $0.16 (last full year, FY09) (2011-02-04 to 2011-12-30) | 48 | +41.7% | +5.8% to +95.5% | 33 | 34 | +33.4% | 10 |
| latest print Q3 2010 (2011-01-07 to 2011-01-28) | 4 | +38.1% | +33.1% to +41.9% | 4 | 4 | +7.3% | 0 |
| latest print Q4 2010 (2011-02-04 to 2011-04-29) | 13 | +14.9% | +5.8% to +32.9% | 1 | 6 | +2.2% | 7 |
| latest print Q1 2011 (2011-05-06 to 2011-07-29) | 13 | +38.2% | +23.6% to +45.5% | 10 | 10 | +26.2% | 3 |
| latest print Q2 2011 (2011-08-04 to 2011-10-28) | 13 | +62.6% | +39.5% to +88.3% | 13 | 12 | +59.4% | 0 |
| latest print Q3 2011 (2011-11-04 to 2011-12-30) | 9 | +72.2% | +46.0% to +95.5% | 9 | 6 | +59.8% | 0 |
3y (52 dates with one): 37 of 52 cleared, 42 beat SPY; range +41.4% to +130.8%

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-01-06 to 2012-12-28) | 52 | +50.0% | +21.4% to +89.0% | 40 | 30 | +33.1% | 12 |
| FY11E $0.16 (last full year, FY09) (2012-01-06 to 2012-02-10) | 6 | +39.8% | +32.0% to +48.0% | 5 | 2 | +23.5% | 1 |
| FY12E $0.16 (last full year, FY09) (2012-02-17 to 2012-12-28) | 46 | +51.4% | +21.4% to +89.0% | 35 | 28 | +33.3% | 11 |
| latest print Q3 2011 (2012-01-06 to 2012-02-10) | 6 | +39.8% | +32.0% to +48.0% | 5 | 2 | +23.5% | 1 |
| latest print Q4 2011 (2012-02-17 to 2012-04-20) | 10 | +53.4% | +39.3% to +57.5% | 10 | 9 | +23.5% | 0 |
| latest print Q1 2012 (2012-04-27 to 2012-07-20) | 13 | +61.3% | +45.7% to +89.0% | 13 | 12 | +45.6% | 0 |
| latest print Q2 2012 (2012-07-27 to 2012-11-02) | 15 | +33.6% | +23.0% to +65.3% | 9 | 7 | +33.5% | 6 |
| latest print Q3 2012 (2012-11-09 to 2012-12-28) | 8 | +30.1% | +21.4% to +42.9% | 3 | 0 | +23.5% | 5 |
3y (52 dates with one): 52 of 52 cleared, 51 beat SPY; range +57.5% to +173.2%

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 53 | +73.4% | +18.5% to +105.2% | 48 | 47 | +46.5% | 5 |
| FY12E $0.16 (last full year, FY09) (2013-01-04 to 2013-02-08) | 6 | +24.9% | +18.5% to +34.6% | 1 | 0 | +14.5% | 5 |
| FY13E $0.16 (last full year, FY09) (2013-02-15 to 2013-12-31) | 47 | +78.7% | +45.6% to +105.2% | 47 | 47 | +49.2% | 0 |
| latest print Q3 2012 (2013-01-04 to 2013-02-08) | 6 | +24.9% | +18.5% to +34.6% | 1 | 0 | +14.5% | 5 |
| latest print Q4 2012 (2013-02-15 to 2013-04-26) | 11 | +63.5% | +45.6% to +80.2% | 11 | 11 | +28.4% | 0 |
| latest print Q1 2013 (2013-05-03 to 2013-07-26) | 13 | +71.6% | +65.8% to +84.3% | 13 | 13 | +36.0% | 0 |
| latest print Q2 2013 (2013-08-02 to 2013-11-01) | 14 | +89.6% | +73.3% to +105.2% | 14 | 14 | +55.8% | 0 |
| latest print Q3 2013 (2013-11-05 to 2013-12-31) | 9 | +75.5% | +61.9% to +87.2% | 9 | 9 | +50.7% | 0 |
3y (53 dates with one): 51 of 53 cleared, 53 beat SPY; range +46.1% to +157.1%
