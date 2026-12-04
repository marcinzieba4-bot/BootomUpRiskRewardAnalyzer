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

# VMC 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models of 2014-2017 were built, validated, firewalled, committed and
pushed (retro/README.md, "VMC 2014-2017"). These are hypotheses for the live model, to be tested on other tickers and periods; none
may feed `retro/facts/VMC.json`, `retro/build_vmc.py`, the engines or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/vmc/findings_tables.py 2014,2015,2016,2017` (2-year total returns from `outcome.json`; "call held"
is `call_check_2y`: CHEAP should clear the hurdle or beat SPY, RICH should not).

## What happened, in one paragraph

The 57 dates to the Q4 2014 print were RICH and AVOID at 366-441x FY13's $0.16, and the stock (as traded) went from $58.59
(2014-01-03) to $75.23 (2015-02-06) and $134.36 (2017-01-27): every one of them returned +40% to +105% over two years, cleared the
15%/yr hurdle and beat SPY, so the call held on none. From 2015-02-06 FY14's $1.56, then FY15's $1.72, put the stock at 53-78x against
a ten-year median of 35-52x: FAIR (BUY) on 149 dates and CHEAP on the 4 of January 2016. The 2015 dates returned +17% to +72% (29 of 48
FAIR dates cleared the hurdle); the 2016 dates from the Q4 2015 print returned -24% to +40% (median +5.8%, 3 cleared, none beat SPY).
The 47 CHEAP dates of 2017 on the net earnings guide ($3.915, then $3.191 and $2.82 as Vulcan cut it twice) returned -12% to +32%
(median +10.8%; 1 cleared, 10 beat SPY). Over the range the call held on 39 of 209 dates; 94 cleared the hurdle and 102 beat SPY. The
2-year price landed at XBULL on 57 dates and BASE on 152.

## Observations (hypotheses)

1. **A P/E on a trough year carries no valuation signal when the trough is being left.** FY13's $0.16 (a pre-tax loss turned positive by
   a tax benefit, with gains on sale in it) made every 2014 date RICH, and every one of them doubled or nearly doubled. The same
   mechanism made 2010-2013 RICH (that batch's findings say how it fared). Hypothesis: where the anchor year's EPS is under a tenth of
   the window's median-year EPS, the class should defer to the scenario EPS, not the current multiple. Untested elsewhere.
2. **The ten-year window's own trough days inflate "normal".** From 2015 the window's median (35-52x) holds 2009's and 2013's 200-440x
   days, so 53-78x read as FAIR or CHEAP; the 2016 dates at 63-78x then went nowhere for two years. A five-year window moves 101
   classes (sens_vmc_1417.py), FY2013 excluded 152. Hypothesis: days priced on a year excluded or near zero should leave the window's
   percentiles, as excluded years' days already do.
3. **Guide cuts within the year were the warning, not the level.** The 2017 CHEAP calls rested on a $530M net earnings midpoint that
   fell to $430M and $380M; the dates on the first figure returned a median +2.6%, those after the cuts +15.9% to +24.6%. Hypothesis: a
   cut guide's first figure is the weakest anchor of the year. One ticker, one year.
4. **The signals added little here:** at XBULL they move no class, at BEAR 100 (2015-2016), the very dates whose outcomes were mixed.
5. **Drift:** the 2026 profile reads Vulcan as DURABLE, risk 1 ("aggregates quasi-monopoly"); every 2014-2017 vintage read CYCLICAL,
   risk 2, on the 10-Ks' own words. The label does not move a class.

## Tables

## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-12-26) | 52 | +84.7% | +39.7% to +104.9% | 52 | 52 | +57.9% | 0 |
| FY13E $0.16 (last full year, FY09) (2014-01-03 to 2014-01-31) | 5 | +44.4% | +41.6% to +63.2% | 5 | 5 | +50.3% | 0 |
| FY14E $0.16 (last full year, FY13) (2014-02-07 to 2014-12-26) | 47 | +85.1% | +39.7% to +104.9% | 47 | 47 | +58.6% | 0 |
| latest print Q3 2013 (2014-01-03 to 2014-01-31) | 5 | +44.4% | +41.6% to +63.2% | 5 | 5 | +50.3% | 0 |
| latest print Q4 2013 (2014-02-07 to 2014-05-02) | 13 | +59.9% | +39.7% to +71.4% | 13 | 13 | +39.8% | 0 |
| latest print Q1 2014 (2014-05-07 to 2014-08-01) | 13 | +87.7% | +77.9% to +96.6% | 13 | 13 | +55.3% | 0 |
| latest print Q2 2014 (2014-08-06 to 2014-10-31) | 13 | +86.7% | +74.5% to +96.3% | 13 | 13 | +68.9% | 0 |
| latest print Q3 2014 (2014-11-05 to 2014-12-26) | 8 | +91.1% | +83.6% to +104.9% | 8 | 8 | +66.1% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +74.3% to +124.6%

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-01-30) | 5 | +87.5% | +81.5% to +88.6% | 5 | 5 | +64.9% | 0 |
| class FAIR, legacy tier BUY (2015-02-06 to 2015-12-31) | 48 | +37.9% | +16.8% to +71.8% | 29 | 31 | +33.8% | 22 |
| FY14E $0.16 (last full year, FY13) (2015-01-02 to 2015-01-30) | 5 | +87.5% | +81.5% to +88.6% | 5 | 5 | +64.9% | 0 |
| FY15E $1.56 (last full year, FY14) (2015-02-06 to 2015-12-31) | 48 | +37.9% | +16.8% to +71.8% | 29 | 31 | +33.8% | 22 |
| latest print Q3 2014 (2015-01-02 to 2015-01-30) | 5 | +87.5% | +81.5% to +88.6% | 5 | 5 | +64.9% | 0 |
| latest print Q4 2014 (2015-02-06 to 2015-05-01) | 13 | +45.9% | +35.3% to +71.8% | 13 | 13 | +41.3% | 0 |
| latest print Q1 2015 (2015-05-07 to 2015-07-31) | 13 | +43.0% | +37.6% to +56.1% | 13 | 13 | +34.8% | 0 |
| latest print Q2 2015 (2015-08-06 to 2015-10-30) | 13 | +27.6% | +18.5% to +30.1% | 0 | 3 | +27.9% | 13 |
| latest print Q3 2015 (2015-11-04 to 2015-12-31) | 9 | +30.2% | +16.8% to +37.1% | 3 | 2 | +26.5% | 9 |
3y (53 dates with one): 8 of 53 cleared, 27 beat SPY; range -3.0% to +103.2%

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2016-01-08 to 2016-01-29) | 4 | +59.5% | +57.4% to +61.9% | 4 | 4 | +44.1% | 4 |
| class FAIR, legacy tier BUY (2016-02-05 to 2016-12-30) | 48 | +5.8% | -24.0% to +40.1% | 3 | 0 | +6.8% | 3 |
| FY15E $1.56 (last full year, FY14) (2016-01-08 to 2016-01-29) | 4 | +59.5% | +57.4% to +61.9% | 4 | 4 | +44.1% | 4 |
| FY16E $1.72 (last full year, FY15) (2016-02-05 to 2016-12-30) | 48 | +5.8% | -24.0% to +40.1% | 3 | 0 | +6.8% | 3 |
| latest print Q3 2015 (2016-01-08 to 2016-01-29) | 4 | +59.5% | +57.4% to +61.9% | 4 | 4 | +44.1% | 4 |
| latest print Q4 2015 (2016-02-05 to 2016-04-29) | 13 | +12.9% | +6.2% to +40.1% | 3 | 0 | +17.4% | 3 |
| latest print Q1 2016 (2016-05-04 to 2016-07-29) | 13 | +11.0% | -2.9% to +17.6% | 0 | 0 | +3.9% | 0 |
| latest print Q2 2016 (2016-08-03 to 2016-10-28) | 13 | -1.4% | -19.7% to +5.8% | 0 | 0 | +7.1% | 0 |
| latest print Q3 2016 (2016-11-04 to 2016-12-30) | 9 | -19.5% | -24.0% to -11.1% | 0 | 0 | -6.8% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +4.2% to +41.7%

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2017-01-06 to 2017-02-03) | 5 | -17.3% | -23.4% to -16.3% | 0 | 0 | -11.5% | 0 |
| class CHEAP, legacy tier BUY (2017-02-09 to 2017-12-29) | 47 | +10.8% | -12.4% to +32.4% | 1 | 10 | -4.1% | 10 |
| FY16E $1.72 (last full year, FY15) (2017-01-06 to 2017-02-03) | 5 | -17.3% | -23.4% to -16.3% | 0 | 0 | -11.5% | 0 |
| FY17E $3.915 (EPS guide) (2017-02-09 to 2017-07-28) | 25 | +2.6% | -12.4% to +12.1% | 0 | 0 | -9.0% | 0 |
| FY17E $3.191 (EPS guide) (2017-08-04 to 2017-10-27) | 13 | +24.6% | +14.9% to +32.4% | 1 | 10 | +0.7% | 10 |
| FY17E $2.82 (EPS guide) (2017-11-03 to 2017-12-29) | 9 | +15.9% | +11.8% to +20.3% | 0 | 0 | +2.0% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-02-03) | 5 | -17.3% | -23.4% to -16.3% | 0 | 0 | -11.5% | 0 |
| latest print Q4 2016 (2017-02-09 to 2017-05-05) | 13 | -1.3% | -12.4% to +6.0% | 0 | 0 | -6.1% | 0 |
| latest print Q1 2017 (2017-05-11 to 2017-07-28) | 12 | +4.9% | +0.7% to +12.1% | 0 | 0 | -10.6% | 0 |
| latest print Q2 2017 (2017-08-04 to 2017-10-27) | 13 | +24.6% | +14.9% to +32.4% | 1 | 10 | +0.7% | 10 |
| latest print Q3 2017 (2017-11-03 to 2017-12-29) | 9 | +15.9% | +11.8% to +20.3% | 0 | 0 | +2.0% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -22.1% to +28.6%

# VMC 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models of 2018-2021 were built, validated, firewalled, committed and
pushed (retro/README.md, "VMC 2018-2021"). These are hypotheses for the live model, to be tested on other tickers and periods; none
may feed `retro/facts/VMC.json`, `retro/build_vmc.py`, the engines or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/vmc/findings_tables.py 2018,2019,2020,2021` (2-year total returns from `outcome.json`; "call held"
is `call_check_2y`: CHEAP should clear the hurdle or beat SPY, RICH should not).

## What happened, in one paragraph

The range was CHEAP (BUY) on 194 dates and FAIR on 15, every one a BUY. The 36 dates on the first 2018 guide ($4.00-4.65, then
cut to $3.85-3.95) returned a median 0.0% over two years (-27% to +63%; the call held on 5), as the stock fell from $122 to $110 and
then through the 2020 crash; the 2018 dates after the cut and every date of 2019 and 2020 returned +3% to +120% (medians +36% to +44%), clearing the 15%/yr hurdle on 67 of 105 dates of 2019-2020 and beating SPY on 50. The dates bought into the March-April
2020 crash on the withdrawn 2020 guide returned +39% to +120%. The 2021 dates (14 FAIR, 38 CHEAP) returned -3% to +34% (median +14-15%),
clearing the hurdle once but beating SPY on 44 of 52. Over the range the call held on 131 of 209 dates; 79 cleared the hurdle and 102
beat SPY. The 2-year price landed at BASE on 196 dates and BEAR on 13 (6 of March-May 2018, 7 of February-July 2019).

## Observations (hypotheses)

1. **Once a guide replaced the trough anchor, the ten-year window made a growing compounder look cheap, and it mostly was.** With the
   2009 and 2013 trough days still in the window, its median ran 33-44x; the guided P/E of 19-36x sat at the window's 0th-60th
   percentile. Two-year returns from 2019-2020 dates cleared the hurdle on 64%. The opposite failure of 2014 (RICH on a trough year,
   then a doubling) and this success are the same mechanism: the window's trough days. A five-year window moves 65 classes here
   (CHEAP to FAIR or RICH, sens_vmc_1821.py). Hypothesis carried from 2014-2017 and still untested elsewhere.
2. **The first guide of a year that is later cut was again the weakest anchor.** The FY2018 range ($4.325 midpoint) cut to $3.90 in
   October: dates on the first figure returned a median 0.0%, those on the cut figure +38.5%, the same pattern as 2017's net earnings
   cuts. Two years of one ticker.
3. **A withdrawal plus "last full year stands" did not hurt.** After the Q1 2020 withdrawal FY19's $4.67 stood for 26 dates; they
   returned +3% to +78% (median +34%). Reading the withdrawal or not moves no class (sens).
4. **FAIR in 2021 meant "beats SPY, misses the hurdle":** all 14 FAIR dates beat SPY over two years, none cleared 15%/yr. The CHEAP
   2021 dates did the same (30 of 38 beat SPY, 1 cleared). The class boundary there separated nothing.
5. **The signals added little:** at XBULL they move no class, at BEAR 3 (December 2021).
6. **Drift:** the 2026 profile reads Vulcan as DURABLE, risk 1 ("aggregates quasi-monopoly"); every 2018-2021 vintage read CYCLICAL,
   risk 2, on the 10-Ks' own words. The label does not move a class.

## Tables


## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2018-01-05 to 2018-12-28) | 51 | +9.9% | -27.0% to +62.5% | 11 | 8 | +14.5% | 13 |
| class FAIR, legacy tier BUY (2018-01-26 to 2018-01-26) | 1 | +1.3% | +1.3% to +1.3% | 0 | 0 | -5.8% | 0 |
| FY17E $2.82 (EPS guide) (2018-01-05 to 2018-02-16) | 7 | +9.5% | +1.3% to +20.1% | 0 | 0 | -0.9% | 0 |
| FY18E $4.325 (EPS guide) (2018-02-21 to 2018-10-26) | 36 | -0.0% | -27.0% to +62.5% | 3 | 5 | +14.2% | 5 |
| FY18E $3.9 (EPS guide) (2018-11-01 to 2018-12-28) | 9 | +38.5% | +30.7% to +57.7% | 8 | 3 | +22.9% | 8 |
| latest print Q3 2017 (2018-01-05 to 2018-02-16) | 7 | +9.5% | +1.3% to +20.1% | 0 | 0 | -0.9% | 0 |
| latest print Q4 2017 (2018-02-21 to 2018-04-27) | 10 | -1.5% | -27.0% to +11.7% | 0 | 0 | +18.2% | 0 |
| latest print Q1 2018 (2018-05-04 to 2018-07-27) | 13 | -7.1% | -21.9% to +10.3% | 0 | 0 | +2.6% | 0 |
| latest print Q2 2018 (2018-08-02 to 2018-10-26) | 13 | +20.1% | +4.6% to +62.5% | 3 | 5 | +15.3% | 5 |
| latest print Q3 2018 (2018-11-01 to 2018-12-28) | 9 | +38.5% | +30.7% to +57.7% | 8 | 3 | +22.9% | 8 |
3y (52 dates with one): 29 of 52 cleared, 21 beat SPY; range +9.3% to +121.3%

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-12-27) | 52 | +43.9% | +15.0% to +63.0% | 37 | 15 | +14.0% | 37 |
| FY18E $3.9 (EPS guide) (2019-01-04 to 2019-02-08) | 6 | +57.8% | +46.9% to +63.0% | 6 | 5 | +24.5% | 6 |
| FY19E $4.8 (EPS guide) (2019-02-15 to 2019-12-27) | 46 | +41.9% | +15.0% to +55.6% | 31 | 10 | +13.7% | 31 |
| latest print Q3 2018 (2019-01-04 to 2019-02-08) | 6 | +57.8% | +46.9% to +63.0% | 6 | 5 | +24.5% | 6 |
| latest print Q4 2018 (2019-02-15 to 2019-04-26) | 11 | +46.6% | +43.9% to +55.6% | 11 | 8 | +13.4% | 11 |
| latest print Q1 2019 (2019-05-03 to 2019-07-19) | 12 | +34.5% | +24.3% to +50.7% | 6 | 2 | +11.5% | 6 |
| latest print Q2 2019 (2019-07-26 to 2019-11-01) | 15 | +30.6% | +15.0% to +34.4% | 6 | 0 | +12.9% | 6 |
| latest print Q3 2019 (2019-11-07 to 2019-12-27) | 8 | +44.7% | +39.7% to +46.2% | 8 | 0 | +23.5% | 8 |
3y (52 dates with one): 14 of 52 cleared, 13 beat SPY; range +5.1% to +111.4%

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2020-01-03 to 2020-12-31) | 53 | +36.1% | +3.4% to +120.2% | 30 | 35 | +41.2% | 42 |
| FY19E $4.8 (EPS guide) (2020-01-03 to 2020-02-14) | 7 | +36.4% | +25.4% to +48.3% | 5 | 0 | +25.8% | 5 |
| FY20E $5.5 (EPS guide) (2020-02-19 to 2020-05-01) | 11 | +59.0% | +39.0% to +120.2% | 11 | 9 | +66.9% | 11 |
| FY20E $4.67 (last full year, FY19) (2020-05-07 to 2020-10-30) | 26 | +34.4% | +3.4% to +77.9% | 13 | 17 | +44.2% | 17 |
| FY20E $4.555 (EPS guide) (2020-11-06 to 2020-12-31) | 9 | +28.6% | +20.1% to +33.6% | 1 | 9 | +21.8% | 9 |
| latest print Q3 2019 (2020-01-03 to 2020-02-14) | 7 | +36.4% | +25.4% to +48.3% | 5 | 0 | +25.8% | 5 |
| latest print Q4 2019 (2020-02-19 to 2020-05-01) | 11 | +59.0% | +39.0% to +120.2% | 11 | 9 | +66.9% | 11 |
| latest print Q1 2020 (2020-05-07 to 2020-07-31) | 13 | +36.1% | +20.4% to +77.9% | 7 | 8 | +52.7% | 8 |
| latest print Q2 2020 (2020-08-05 to 2020-10-30) | 13 | +23.6% | +3.4% to +42.0% | 6 | 9 | +35.9% | 9 |
| latest print Q3 2020 (2020-11-06 to 2020-12-31) | 9 | +28.6% | +20.1% to +33.6% | 1 | 9 | +21.8% | 9 |
3y (53 dates with one): 37 of 53 cleared, 50 beat SPY; range +26.6% to +108.9%

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2021-01-08 to 2021-10-29) | 14 | +13.8% | +3.6% to +25.4% | 0 | 14 | +0.3% | 9 |
| class CHEAP, legacy tier BUY (2021-01-15 to 2021-12-31) | 38 | +14.9% | -2.6% to +33.7% | 1 | 30 | +1.5% | 30 |
| FY20E $4.555 (EPS guide) (2021-01-08 to 2021-02-12) | 6 | +15.8% | +13.3% to +22.0% | 0 | 6 | +7.4% | 6 |
| FY21E $5.1 (EPS guide) (2021-02-17 to 2021-04-30) | 11 | +0.0% | -2.6% to +16.6% | 0 | 3 | -0.6% | 3 |
| FY21E $5.075 (EPS guide) (2021-05-05 to 2021-07-30) | 13 | +22.5% | +3.8% to +33.7% | 1 | 13 | -1.4% | 12 |
| FY21E $5.018 (EPS guide) (2021-08-05 to 2021-10-29) | 13 | +19.7% | +3.6% to +28.9% | 0 | 13 | +4.0% | 9 |
| FY21E $4.792 (EPS guide) (2021-11-05 to 2021-12-31) | 9 | +10.0% | +6.5% to +14.4% | 0 | 9 | -3.3% | 9 |
| latest print Q3 2020 (2021-01-08 to 2021-02-12) | 6 | +15.8% | +13.3% to +22.0% | 0 | 6 | +7.4% | 6 |
| latest print Q4 2020 (2021-02-17 to 2021-04-30) | 11 | +0.0% | -2.6% to +16.6% | 0 | 3 | -0.6% | 3 |
| latest print Q1 2021 (2021-05-05 to 2021-07-30) | 13 | +22.5% | +3.8% to +33.7% | 1 | 13 | -1.4% | 12 |
| latest print Q2 2021 (2021-08-05 to 2021-10-29) | 13 | +19.7% | +3.6% to +28.9% | 0 | 13 | +4.0% | 9 |
| latest print Q3 2021 (2021-11-05 to 2021-12-31) | 9 | +10.0% | +6.5% to +14.4% | 0 | 9 | -3.3% | 9 |
3y (52 dates with one): 14 of 52 cleared, 50 beat SPY; range +26.9% to +65.7%

# VMC 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 256 models of 2022-2026 were built, validated, firewalled, committed and
pushed (retro/README.md, "VMC 2022-2026"). These are hypotheses for the live model, to be tested on other tickers and periods; none
may feed `retro/facts/VMC.json`, `retro/build_vmc.py`, the engines or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/vmc/findings_tables.py 2022,2023,2024,2025,2026` (2-year total returns from `outcome.json`; "call
held" is `call_check_2y`: CHEAP should clear the hurdle or beat SPY, RICH should not). 152 dates (2022-01-07 to 2024-11-29) have a
2-year outcome; 52 more (2024-12-06 to 2025-11-28) have a 1-year one; the 52 of 2025-12-05 to 2026-11-27 have none yet.

## What happened, in one paragraph

The range was CHEAP on 205 dates, FAIR on 26 and RICH on 25. Every 2022 date was CHEAP (BUY) and returned +8% to +80% over two years
(median +54%), clearing the 15%/yr hurdle on 46 and beating SPY on 45: the call held on all 52, though the FY2022 net earnings guide was
cut twice ($6.325 to $5.165 a share). The 2023 dates (all CHEAP) returned +17% to +56% (median +39%), clearing the hurdle on 39 but
beating SPY on only 7. The 2024 dates on the first, high FY2024 guides ($8.46-8.49, later cut to $7.59 and $6.35; the year printed
$6.91) returned a median +13-14%, clearing the hurdle on none and beating SPY on none; the 5 RICH dates after the Q3 2024 cut returned
-3% to +4% (the call held). Over the 152 dates with two years the call held on 101; 90 cleared the hurdle and 52 beat SPY; the 2-year
price landed at BASE on 125, BEAR on 22 (February-October 2022) and BULL on 5 (the RICH dates of November 2024). On one year, the 11
RICH dates of December 2024 to February 2025 returned a median +12.9% (3 beat SPY), the 30 CHEAP dates of 2025 +10.6% (3 beat SPY, 10
cleared 15%), and the 11 FAIR dates of August-October 2025 -12.1% (none beat SPY).

## Observations (hypotheses)

1. **The ten-year window kept calling a compounder cheap, and in 2022-2023 it was right in absolute terms only.** The window's median
   ran 32-35x (its 2013-2016 low-earnings days at the top), against 23-46x on the guide; two-year returns from 2022-2023 cleared the
   hurdle on 85 of 104 dates but beat SPY on 52, all but 7 of them in 2022. The 2018-2021 hypothesis (the window's trough days make a
   growing compounder look cheap, and it mostly is) holds on the absolute test and weakens on the relative one once the market's own
   multiple rose. A five-year window moves 30 classes here (mostly FAIR to CHEAP, sens_vmc_2226.py).
2. **"The first guide of a year that is later cut is the weakest anchor" held in 2024 and failed in 2022.** The 2024 dates on the
   first guide returned +13% against +37% for the dates just before it (January-February 2024, on the FY2023 guide); the 2022 dates on the first guide ($6.325) returned +54%, as the
   stock had already fallen from $208 to $145 by June. Three of four guide-cut years now fit the 2017-2018 pattern; the price path
   before the cut seems to decide it. Still one ticker.
3. **The RICH call after a guide cut held, briefly.** The Q3 2024 net earnings guide ($845M, $6.353 a share) pushed the P/E above the
   window and the class to RICH and AVOID for 5 weeks; two-year returns of -3% to +4% bear it out, though the 1-year returns of the 11
   RICH dates that followed (+12.9% median) do not.
4. **FAIR in 2025 was the worst class on one year** (-12.1% median, none beat SPY), as in 2021 the FAIR dates were the ones that missed
   the hurdle; with one-year outcomes only, untested.
5. **The signals would have mattered at BEAR:** every signal at its BEAR value moves 128 classes (97 CHEAP to RICH), mostly in
   2024-2026 when shipments fell and the margins swung; at XBULL 30. The frozen rule-T thresholds were never tuned to this.
6. **Drift:** the 2026 profile reads Vulcan as DURABLE, risk 1 ("aggregates quasi-monopoly"); every 2022-2026 vintage reads CYCLICAL,
   risk 2, on the 10-Ks' own words. The label does not move a class.

## Tables

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-12-30) | 52 | +54.0% | +8.2% to +79.6% | 46 | 45 | +38.7% | 52 |
| FY21E $4.792 (EPS guide) (2022-01-07 to 2022-02-11) | 6 | +23.3% | +8.2% to +30.1% | 0 | 6 | +8.6% | 6 |
| FY22E $6.325 (EPS guide) (2022-02-17 to 2022-07-29) | 24 | +54.4% | +37.8% to +79.6% | 24 | 24 | +35.2% | 24 |
| FY22E $5.393 (EPS guide) (2022-08-05 to 2022-10-28) | 13 | +53.4% | +37.0% to +69.9% | 13 | 10 | +47.7% | 13 |
| FY22E $5.165 (EPS guide) (2022-11-03 to 2022-12-30) | 9 | +57.8% | +49.5% to +65.4% | 9 | 5 | +39.2% | 9 |
| latest print Q3 2021 (2022-01-07 to 2022-02-11) | 6 | +23.3% | +8.2% to +30.1% | 0 | 6 | +8.6% | 6 |
| latest print Q4 2021 (2022-02-17 to 2022-04-29) | 11 | +50.7% | +37.8% to +54.4% | 11 | 11 | +18.0% | 11 |
| latest print Q1 2022 (2022-05-05 to 2022-07-29) | 13 | +64.7% | +51.2% to +79.6% | 13 | 13 | +48.1% | 13 |
| latest print Q2 2022 (2022-08-05 to 2022-10-28) | 13 | +53.4% | +37.0% to +69.9% | 13 | 10 | +47.7% | 13 |
| latest print Q3 2022 (2022-11-03 to 2022-12-30) | 9 | +57.8% | +49.5% to +65.4% | 9 | 5 | +39.2% | 9 |
3y (52 dates with one): 35 of 52 cleared, 38 beat SPY; range +23.7% to +111.9%

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-29) | 52 | +38.9% | +17.3% to +56.1% | 39 | 7 | +29.7% | 39 |
| FY22E $5.165 (EPS guide) (2023-01-06 to 2023-02-10) | 6 | +49.7% | +41.7% to +56.1% | 6 | 2 | +41.3% | 6 |
| FY23E $5.797 (EPS guide) (2023-02-17 to 2023-04-28) | 11 | +42.1% | +32.9% to +48.2% | 11 | 4 | +50.1% | 11 |
| FY23E $6.395 (EPS guide) (2023-05-05 to 2023-07-28) | 13 | +27.8% | +17.3% to +41.8% | 4 | 1 | +23.9% | 4 |
| FY23E $6.689 (EPS guide) (2023-08-04 to 2023-10-20) | 12 | +41.4% | +26.3% to +51.8% | 10 | 0 | +25.4% | 10 |
| FY23E $6.657 (EPS guide) (2023-10-27 to 2023-12-29) | 10 | +37.5% | +30.3% to +52.7% | 8 | 0 | +27.5% | 8 |
| latest print Q3 2022 (2023-01-06 to 2023-02-10) | 6 | +49.7% | +41.7% to +56.1% | 6 | 2 | +41.3% | 6 |
| latest print Q4 2022 (2023-02-17 to 2023-04-28) | 11 | +42.1% | +32.9% to +48.2% | 11 | 4 | +50.1% | 11 |
| latest print Q1 2023 (2023-05-05 to 2023-07-28) | 13 | +27.8% | +17.3% to +41.8% | 4 | 1 | +23.9% | 4 |
| latest print Q2 2023 (2023-08-04 to 2023-10-20) | 12 | +41.4% | +26.3% to +51.8% | 10 | 0 | +25.4% | 10 |
| latest print Q3 2023 (2023-10-27 to 2023-12-29) | 10 | +37.5% | +30.3% to +52.7% | 8 | 0 | +27.5% | 8 |
3y (48 dates with one): 18 of 52 cleared, 4 beat SPY; range +19.1% to +82.4%

## 2024 (48 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-10-11) | 41 | +13.9% | -4.4% to +39.9% | 5 | 0 | +14.1% | 5 |
| class FAIR, legacy tier ACCUMULATE (2024-10-18 to 2024-10-18) | 1 | -0.0% | -0.0% to -0.0% | 0 | 0 | +8.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2024-10-25 to 2024-10-25) | 1 | +3.6% | +3.6% to +3.6% | 0 | 0 | +10.4% | 0 |
| class RICH, legacy tier AVOID (2024-10-31 to 2024-11-29) | 5 | +1.2% | -3.4% to +4.1% | 0 | 0 | -0.8% | 5 |
| FY23E $6.657 (EPS guide) (2024-01-05 to 2024-02-09) | 6 | +37.0% | +32.1% to +39.9% | 5 | 0 | +22.2% | 5 |
| FY24E $8.464 (EPS guide) (2024-02-16 to 2024-04-26) | 11 | +13.3% | -4.4% to +29.9% | 0 | 0 | +5.3% | 0 |
| FY24E $8.49 (EPS guide) (2024-05-03 to 2024-08-02) | 14 | +14.1% | +2.1% to +26.8% | 0 | 0 | +13.6% | 0 |
| FY24E $7.588 (EPS guide) (2024-08-07 to 2024-10-25) | 12 | +8.1% | -2.9% to +19.6% | 0 | 0 | +18.4% | 0 |
| FY24E $6.353 (EPS guide) (2024-10-31 to 2024-11-29) | 5 | +1.2% | -3.4% to +4.1% | 0 | 0 | -0.8% | 5 |
| latest print Q3 2023 (2024-01-05 to 2024-02-09) | 6 | +37.0% | +32.1% to +39.9% | 5 | 0 | +22.2% | 5 |
| latest print Q4 2023 (2024-02-16 to 2024-04-26) | 11 | +13.3% | -4.4% to +29.9% | 0 | 0 | +5.3% | 0 |
| latest print Q1 2024 (2024-05-03 to 2024-08-02) | 14 | +14.1% | +2.1% to +26.8% | 0 | 0 | +13.6% | 0 |
| latest print Q2 2024 (2024-08-07 to 2024-10-25) | 12 | +8.1% | -2.9% to +19.6% | 0 | 0 | +18.4% | 0 |
| latest print Q3 2024 (2024-10-31 to 2024-11-29) | 5 | +1.2% | -3.4% to +4.1% | 0 | 0 | -0.8% | 5 |
3y: none yet

2025-2026: no 2-year outcome yet (the one-year figures are in the paragraph above).
