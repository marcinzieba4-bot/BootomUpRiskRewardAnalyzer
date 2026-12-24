# RHM 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "RHM"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/RHM.json`, `retro/build_rhm.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/rhm/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in;
"call held" is `call_check_2y`). The benchmark is SPY in dollars, so the excess returns mix the euro-dollar rate into the comparison (the
open BMW question). `SERIES.md` prints "$" before euro prices. Weekly dates overlap heavily: 105 dates are far fewer independent observations.

## What happened, in one paragraph

The share went from €47.25 (2008-01-04) to a €17.12 weekly close on 2008-11-21 and ended 2009 at €44.74. Over two years, dividends in, the 52 dates of
2008 returned -10.7% to +217.1% and the 53 of 2009 -24.1% to +189.2%. 47 of the 105 dates cleared the 15%/yr hurdle and 88 beat SPY. The call check held on
88: on 88 of the 102 CHEAP dates and on none of the 3 FAIR ones. The 17 misses are one block, 2009-09-11 to 2009-12-30.

## Observations (hypotheses)

1. **The label hardly varied, so it sorted nothing.** 102 of 105 dates read CHEAP and all 105 read BUY, while the outcomes ran from -24% to +217%. Whoever acted on the label alone
   learned only that the share stood below its own history.
2. **What sorted the outcomes was the distance to the floor.** On the dates below the EPP floor the two-year returns were mostly over 80%; on those above it they were mostly under the hurdle
   (table below). Hypothesis: in a short history of rising EPS, the class saturates and the EPP gap still carries information. Test it on other tickers with short histories.
3. **The eight months before the crisis were early.** The dates to 2008-09-26 beat SPY, but none cleared the hurdle, and the share first fell by up to 69% from the entry price.
4. **The standing EPS did its damage late.** From 2009-05-12 the model kept €3.89 while the company forecast an EBIT near zero. Scaled with that forecast, all 34 dates turn RICH. That reading would have been
   wrong on the first 17 (to 2009-09-04: +25% to +127%) and right on the last 17 (-24% to +15%). So the better EPS figure would not have been a better signal in the trough, only after the price had recovered.
   Hypothesis: a standing pre-loss EPS works as a mid-cycle figure near the low and turns misleading once the price has doubled from it.
5. **One cycle, one rebound, one later fall.** The good outcomes are the rebound of 2009-2010; the bad ones end in the autumn of 2011. Nothing here is a rate that can be expected again.

## Distance to the EPP floor

| Price against the floor | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY |
|---|---:|---:|---|---:|---:|
| below the floor, more than 20% | 22 | +160.1% | +69.1% to +217.1% | 22 | 22 |
| below the floor, up to 20% | 25 | +102.8% | +11.9% to +147.3% | 17 | 25 |
| 0 to 20% above | 33 | +15.8% | +0.8% to +106.9% | 8 | 32 |
| more than 20% above | 25 | -5.4% | -24.1% to +14.2% | 0 | 9 |

## Tables

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-23) | 52 | +15.4% | -10.7% to +217.1% | 13 | 52 | +0.9% | 52 |
| FY07E €3.41 (2008-01-04 to 2008-03-14) | 11 | +5.6% | -1.3% to +18.2% | 0 | 11 | -24.0% | 11 |
| FY08E €4.15 (2008-03-20 to 2008-12-23) | 41 | +19.4% | -10.7% to +217.1% | 13 | 41 | +8.5% | 41 |
| latest print Q3 2007 (2008-01-04 to 2008-03-14) | 11 | +5.6% | -1.3% to +18.2% | 0 | 11 | -24.0% | 11 |
| latest print Q4 2007 (2008-03-20 to 2008-05-02) | 7 | +16.7% | +8.4% to +21.1% | 0 | 7 | -17.7% | 7 |
| latest print Q1 2008 (2008-05-07 to 2008-08-08) | 14 | +3.7% | -10.7% to +30.8% | 0 | 14 | -6.4% | 14 |
| latest print Q2 2008 (2008-08-14 to 2008-10-31) | 12 | +27.3% | +2.2% to +139.8% | 5 | 12 | +16.7% | 12 |
| latest print Q3 2008 (2008-11-07 to 2008-12-23) | 8 | +184.1% | +148.5% to +217.1% | 8 | 8 | +145.8% | 8 |

3y (52 dates with one): 16 of 52 cleared, 49 beat SPY; range -5.7% to +130.2%

1y range -53.0 151.2 excess 2y 5.2 172.2

drawdown -68.7 -22.1

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-11) | 50 | +102.4% | -20.6% to +189.2% | 34 | 36 | +73.1% | 36 |
| class FAIR, legacy tier BUY (2009-12-18 to 2009-12-30) | 3 | -19.5% | -24.1% to -18.4% | 0 | 0 | +15.9% | 0 |
| FY08E €4.15 (2009-01-02 to 2009-03-20) | 12 | +154.2% | +120.3% to +189.2% | 12 | 12 | +104.4% | 12 |
| FY09E €3.89 (2009-03-27 to 2009-12-30) | 41 | +42.6% | -24.1% to +127.1% | 22 | 24 | +61.4% | 24 |
| latest print Q3 2008 (2009-01-02 to 2009-03-20) | 12 | +154.2% | +120.3% to +189.2% | 12 | 12 | +104.4% | 12 |
| latest print Q4 2008 (2009-03-27 to 2009-05-08) | 7 | +106.3% | +86.5% to +112.3% | 7 | 7 | +77.5% | 7 |
| latest print Q1 2009 (2009-05-12 to 2009-08-07) | 13 | +102.8% | +49.8% to +127.1% | 13 | 13 | +76.9% | 13 |
| latest print Q2 2009 (2009-08-14 to 2009-11-06) | 13 | +6.4% | -7.3% to +42.6% | 2 | 4 | +46.8% | 4 |
| latest print Q3 2009 (2009-11-12 to 2009-12-30) | 8 | -13.5% | -24.1% to -3.3% | 0 | 0 | +25.4% | 0 |

3y (53 dates with one): 16 of 53 cleared, 8 beat SPY; range -10.6% to +100.4%

1y range 10.7 119.8 excess 2y -38.8 131.9

drawdown -54.3 -22.1

# RHM 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight too.** It was written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "RHM 2010-2013"). The same limits hold: hypotheses only, never
inputs. Returns are in euros with dividends in, the benchmark is SPY in dollars, and weekly dates overlap heavily.
Tables: `python3 retro/generators/rhm/findings_tables.py 2010,2011,2012,2013`.

## What happened, in one paragraph

The share went from €44.28 (2010-01-08) up to €64.59 (2011-01-14), down to €30.34 (2011-11-25), and ended 2013 at €44.85, about where it began. Two-year returns ran from -38.4% to +61.9%. 42 of the 209 dates cleared the 15%/yr hurdle,
none of them before 2011-11-04, and 29 beat SPY. The call check held on 53: on 48 of the 202 CHEAP dates, on all 5 RICH ones and on neither FAIR one.

## Observations (hypotheses)

1. **CHEAP was wrong three times out of four.** It read CHEAP on 97 of the 104 dates of 2010 and 2011, and 8 of those 97 cleared the hurdle. The label again saturated: 304 of the 314 dates of 2008-2013 are CHEAP and 298 are BUY.
2. **The distance to the EPP floor sorted the outcomes again** (table below), as in 2008-2009: none of the 66 dates more than 20% above the floor cleared the hurdle, against 39 of the 101 at or below it. The pattern was formed on 2008-2009 and
   seen again here, on the same share. Test it on other tickers before the live model uses it.
3. **The largest call would have been right.** With 2009 kept at a derived €1.77 a share, 72 dates of 2010-03-25 to 2011-08-02 leave CHEAP. All 72 lost money or stood still over two years (-38.4% to 0.0%). The rule took out the loss year and let
   the boom year's €4.09 stand. Hypothesis: after a loss, the last pre-loss EPS overstates the anchor once the price has recovered. Observation 4 of 2008-2009 says the same.
4. **Scaling EPS with the lowered outlook would have been wrong in 2013.** It turns all 42 dates from 2013-03-22 away from CHEAP; they returned +22.9% to +50.2%, and 23 cleared the hurdle. In 2009 the same scaling was wrong at first and right later.
   So a cut forecast is not a sell signal by itself: here it marked a trough year that the standing EPS looked through.
5. **RICH was rare and right.** The 5 RICH dates (January to March 2010) returned -18.1% to -3.4%. Five overlapping weeks are one observation.
6. **Beating SPY was harder than making money.** 2012 returned +22.7% in the median, and 3 of its 52 dates beat SPY. A strong American market and the exchange rate are in that figure.

## Distance to the EPP floor, 2010-2013

| Price against the floor | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY |
|---|---:|---:|---|---:|---:|
| below the floor, more than 20% | 9 | +46.3% | +2.4% to +61.9% | 6 | 4 |
| at the floor or up to 20% below | 92 | +28.4% | -7.3% to +60.3% | 33 | 21 |
| up to 20% above | 42 | -5.5% | -21.1% to +38.7% | 3 | 4 |
| more than 20% above | 66 | -25.7% | -38.4% to +30.5% | 0 | 0 |

## Tables, 2010-2013

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-30) | 46 | -14.7% | -34.0% to +6.4% | 0 | 0 | -13.6% | 0 |
| class RICH, legacy tier BUY (2010-01-15 to 2010-03-05) | 3 | -4.9% | -18.1% to -4.4% | 0 | 0 | -1.2% | 3 |
| class FAIR, legacy tier BUY (2010-01-22 to 2010-01-22) | 1 | -9.0% | -9.0% to -9.0% | 0 | 0 | +5.2% | 0 |
| class RICH, legacy tier ACCUMULATE (2010-03-12 to 2010-03-19) | 2 | -3.4% | -6.7% to -3.4% | 0 | 0 | -6.0% | 2 |
| FY09E €3.89 (2010-01-08 to 2010-03-19) | 11 | -4.9% | -18.1% to +6.4% | 0 | 0 | +3.7% | 5 |
| FY10E €4.09 (2010-03-25 to 2010-12-30) | 41 | -16.0% | -34.0% to +0.0% | 0 | 0 | -14.5% | 0 |
| latest print Q3 2009 (2010-01-08 to 2010-03-19) | 11 | -4.9% | -18.1% to +6.4% | 0 | 0 | +3.7% | 5 |
| latest print Q4 2009 (2010-03-25 to 2010-05-07) | 7 | -14.1% | -19.8% to -13.1% | 0 | 0 | -13.3% | 0 |
| latest print Q1 2010 (2010-05-11 to 2010-08-06) | 13 | -14.7% | -21.1% to -3.2% | 0 | 0 | -9.9% | 0 |
| latest print Q2 2010 (2010-08-13 to 2010-11-12) | 14 | -10.7% | -31.1% to +0.0% | 0 | 0 | -18.8% | 0 |
| latest print Q3 2010 (2010-11-17 to 2010-12-30) | 7 | -29.7% | -34.0% to -26.4% | 0 | 0 | -30.2% | 0 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -27.6% to +4.4%

1y range -41.7 40.2 excess 2y -51.5 -24.1

drawdown -54.3 -54.3

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2011-01-07 to 2011-07-22) | 13 | -32.2% | -38.4% to -25.6% | 0 | 0 | -38.7% | 0 |
| class CHEAP, legacy tier BUY (2011-02-25 to 2011-12-30) | 38 | -4.2% | -34.2% to +60.3% | 8 | 0 | -12.6% | 8 |
| class FAIR, legacy tier ACCUMULATE (2011-05-06 to 2011-05-06) | 1 | -34.0% | -34.0% to -34.0% | 0 | 0 | -38.3% | 0 |
| FY10E €4.09 (2011-01-07 to 2011-03-18) | 11 | -28.6% | -33.2% to -18.2% | 0 | 0 | -36.4% | 0 |
| FY11E €4.23 (2011-03-25 to 2011-12-30) | 41 | -17.7% | -38.4% to +60.3% | 8 | 0 | -23.7% | 8 |
| latest print Q3 2010 (2011-01-07 to 2011-03-18) | 11 | -28.6% | -33.2% to -18.2% | 0 | 0 | -36.4% | 0 |
| latest print Q4 2010 (2011-03-25 to 2011-05-06) | 7 | -33.2% | -34.3% to -28.1% | 0 | 0 | -35.0% | 0 |
| latest print Q1 2011 (2011-05-10 to 2011-07-29) | 12 | -28.8% | -38.4% to -25.3% | 0 | 0 | -35.4% | 0 |
| latest print Q2 2011 (2011-08-02 to 2011-10-28) | 13 | +11.8% | -27.3% to +30.1% | 0 | 0 | -5.8% | 0 |
| latest print Q3 2011 (2011-11-04 to 2011-12-30) | 9 | +40.4% | +29.1% to +60.3% | 8 | 0 | +16.5% | 8 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -23.3% to +25.7%

1y range -41.2 19.6 excess 2y -68.4 -0.3

drawdown -54.3 -33.6

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +22.7% | -7.3% to +61.9% | 11 | 3 | +20.0% | 11 |
| FY11E €4.23 (2012-01-06 to 2012-03-16) | 11 | +24.5% | +12.5% to +34.7% | 1 | 0 | -8.1% | 1 |
| FY12E €5.55 (2012-03-23 to 2012-12-28) | 41 | +17.1% | -7.3% to +61.9% | 10 | 3 | +21.9% | 10 |
| latest print Q3 2011 (2012-01-06 to 2012-03-16) | 11 | +24.5% | +12.5% to +34.7% | 1 | 0 | -8.1% | 1 |
| latest print Q4 2011 (2012-03-23 to 2012-04-27) | 6 | +25.5% | +22.7% to +27.2% | 0 | 0 | -2.1% | 0 |
| latest print Q1 2012 (2012-05-02 to 2012-08-10) | 15 | +40.5% | +5.9% to +61.9% | 10 | 3 | +20.3% | 10 |
| latest print Q2 2012 (2012-08-14 to 2012-11-09) | 13 | +8.6% | -7.3% to +18.6% | 0 | 0 | +22.4% | 0 |
| latest print Q3 2012 (2012-11-13 to 2012-12-28) | 7 | +3.6% | -1.1% to +8.5% | 0 | 0 | +26.6% | 0 |

3y (52 dates with one): 15 of 52 cleared, 16 beat SPY; range -2.3% to +95.0%

1y range -17.4 39.6 excess 2y -50.0 10.1

drawdown -47.0 -24.7

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-12-30) | 53 | +30.3% | -5.2% to +50.2% | 23 | 26 | +9.9% | 29 |
| FY12E €5.55 (2013-01-04 to 2013-03-15) | 11 | +4.5% | -5.2% to +19.7% | 0 | 0 | +8.5% | 0 |
| FY13E €5 (2013-03-22 to 2013-12-30) | 42 | +33.6% | +22.9% to +50.2% | 23 | 26 | +11.1% | 29 |
| latest print Q3 2012 (2013-01-04 to 2013-03-15) | 11 | +4.5% | -5.2% to +19.7% | 0 | 0 | +8.5% | 0 |
| latest print Q4 2012 (2013-03-22 to 2013-05-03) | 7 | +30.3% | +28.4% to +40.4% | 3 | 1 | +17.0% | 3 |
| latest print Q1 2013 (2013-05-10 to 2013-08-09) | 14 | +30.7% | +25.2% to +48.7% | 5 | 4 | +11.2% | 5 |
| latest print Q2 2013 (2013-08-13 to 2013-11-08) | 13 | +35.8% | +22.9% to +50.2% | 9 | 13 | +4.8% | 13 |
| latest print Q3 2013 (2013-11-12 to 2013-12-30) | 8 | +38.3% | +26.9% to +44.8% | 6 | 8 | +11.1% | 8 |

3y (53 dates with one): 39 of 53 cleared, 53 beat SPY; range +40.3% to +98.4%

1y range -27.9 54.6 excess 2y -49.0 29.1

drawdown -47.0 -47.0

# RHM 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight too.** It was written after the 208 models were built, validated, firewalled, committed and pushed (retro/README.md, "RHM 2014-2017"). The same limits hold: hypotheses only, never
inputs. Returns are in euros with dividends in, the benchmark is SPY in dollars, and weekly dates overlap heavily.
Tables: `python3 retro/generators/rhm/findings_tables.py 2014,2015,2016,2017`.

## What happened, in one paragraph

The share went from €44.33 (2014-01-10) down to €31.27 (2014-11-14) and up to €107.70 (2017-12-22). Two-year returns ran from -6.5% to +118.6%, with a median of +54.3%. 134 of the 208 dates cleared the 15%/yr hurdle and 168 beat SPY.
The call check held on 102: on 67 of the 70 CHEAP dates, 34 of the 116 RICH ones and 1 of the 22 FAIR ones.

## Observations (hypotheses)

1. **CHEAP was right, after being wrong in 2010 and 2011.** The 70 CHEAP dates returned a median +73.7%, and 51 cleared the hurdle. The weakest were May to July 2014, just before the forecast was cut (+4.6% to +32.4%).
2. **RICH came two years early.** The first 53 RICH dates (2015-09-18 to 2016-10-14) all cleared the hurdle, with a median of +77.1%. Only from March 2017, at 16 times the standing EPS and above, did RICH mostly hold (28 of 41 dates, median +22.1%, 1 date over the hurdle).
   The model measures the multiple against the share's own past. When earnings and the market's view of the business both rose, that yardstick lagged. Hypothesis: a RICH call against an improving margin guide deserves less weight. Test it on other tickers.
3. **The largest call paid.** With 2013 and 2014 kept, as reported or at our own figures, 82 CHEAP or FAIR dates turn RICH. They returned a median +72.2%, and 70 cleared the hurdle. After the loss of 2009 the same kind of standing EPS misled (observation 3 of
   2010-2013). The difference: in 2010 the price had already doubled from its low, in 2014 it was falling towards one. One share, two episodes.
4. **The strict base of the 2015 margin step cost 33 calls.** Taken from 2014's 3.4%, the step turns 33 dates of 2015-04-10 to 2016-03-11 CHEAP; all 33 cleared the hurdle (+52.4% to +102.5%). The base was fixed from r2's wording before any outcome was computed
   and stays. That it lost here is no reason to change it.
5. **The floor sorted less well this time.** All 22 dates at or below the EPP floor cleared the hurdle, as before, but so did 47 of the 49 dates 20 to 60% above it, a group that failed in 2010-2013. Below the floor has now worked in
   three ranges; "far above the floor is bad" has not.
6. **A cut forecast marked the low again.** The three lowered outlooks of 2014 came between August and November, while the share fell to €31.27. The dates from 2014-08-08 to 2014-12-23 returned +53.1% to +118.6%. 2013 showed the same.

## Distance to the EPP floor, 2014-2017

| Price against the floor | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY |
|---|---:|---:|---|---:|---:|
| below the floor, more than 20% | 11 | +89.8% | +74.2% to +118.6% | 11 | 11 |
| at the floor or up to 20% below | 11 | +60.5% | +43.6% to +87.4% | 11 | 11 |
| up to 20% above | 30 | +29.4% | +4.6% to +85.4% | 12 | 27 |
| 20 to 60% above | 49 | +77.7% | +19.8% to +103.2% | 47 | 49 |
| 60 to 100% above | 64 | +58.3% | +16.1% to +100.9% | 47 | 50 |
| more than 100% above | 43 | +22.4% | -6.5% to +67.9% | 6 | 20 |

## Tables, 2014-2017

### 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2014-01-10 to 2014-12-23) | 31 | +63.0% | +12.6% to +118.6% | 24 | 31 | +50.6% | 31 |
| class CHEAP, legacy tier ACCUMULATE (2014-03-07 to 2014-07-25) | 9 | +24.0% | +9.4% to +32.4% | 1 | 8 | +16.6% | 8 |
| class FAIR, legacy tier WATCHLIST (2014-03-21 to 2014-04-04) | 3 | +34.5% | +28.7% to +34.7% | 2 | 3 | +5.3% | 1 |
| class FAIR, legacy tier ACCUMULATE (2014-04-11 to 2014-05-02) | 4 | +40.0% | +33.7% to +40.5% | 4 | 4 | +14.9% | 0 |
| class CHEAP, legacy tier WATCHLIST (2014-06-06 to 2014-07-04) | 4 | +13.6% | +4.6% to +18.7% | 0 | 2 | +12.3% | 2 |
| FY13E €5 (2014-01-10 to 2014-03-14) | 10 | +26.5% | +12.6% to +39.4% | 2 | 10 | +7.3% | 10 |
| FY14E €4.55 (2014-03-21 to 2014-12-23) | 41 | +53.1% | +4.6% to +118.6% | 29 | 38 | +38.1% | 32 |
| latest print Q3 2013 (2014-01-10 to 2014-03-14) | 10 | +26.5% | +12.6% to +39.4% | 2 | 10 | +7.3% | 10 |
| latest print Q4 2013 (2014-03-21 to 2014-05-02) | 7 | +34.7% | +28.7% to +40.5% | 6 | 7 | +10.1% | 1 |
| latest print Q1 2014 (2014-05-09 to 2014-08-01) | 13 | +20.7% | +4.6% to +43.6% | 2 | 10 | +15.9% | 10 |
| latest print Q2 2014 (2014-08-08 to 2014-10-31) | 13 | +65.0% | +53.1% to +89.8% | 13 | 13 | +50.7% | 13 |
| latest print Q3 2014 (2014-11-07 to 2014-12-23) | 8 | +101.9% | +78.9% to +118.6% | 8 | 8 | +84.5% | 8 |

3y (51 dates with one): 42 of 51 cleared, 51 beat SPY; range +34.9% to +242.6%

1y range -22.5 99.7 excess 2y -3.8 108.4

drawdown -47.0 -27.1

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2015-01-02 to 2015-04-17) | 10 | +81.2% | +65.3% to +89.0% | 10 | 10 | +59.8% | 10 |
| class FAIR, legacy tier BUY (2015-02-20 to 2015-02-27) | 2 | +65.0% | +59.9% to +65.0% | 2 | 2 | +43.7% | 0 |
| class FAIR, legacy tier ACCUMULATE (2015-03-06 to 2015-04-10) | 3 | +61.7% | +57.7% to +70.7% | 3 | 3 | +35.2% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2015-03-20 to 2015-07-31) | 16 | +85.7% | +63.0% to +96.4% | 16 | 16 | +44.7% | 16 |
| class FAIR, legacy tier WATCHLIST (2015-08-07 to 2015-11-13) | 10 | +74.6% | +60.1% to +89.1% | 10 | 10 | +42.0% | 0 |
| class RICH, legacy tier AVOID (2015-09-18 to 2015-12-30) | 12 | +77.7% | +65.1% to +84.3% | 12 | 12 | +39.4% | 0 |
| FY14E €4.55 (2015-01-02 to 2015-03-13) | 11 | +70.9% | +57.7% to +89.0% | 11 | 11 | +58.4% | 7 |
| FY15E €4.55 (2015-03-20 to 2015-12-30) | 42 | +79.6% | +60.1% to +96.4% | 42 | 42 | +40.7% | 19 |
| latest print Q3 2014 (2015-01-02 to 2015-03-13) | 11 | +70.9% | +57.7% to +89.0% | 11 | 11 | +58.4% | 7 |
| latest print Q4 2014 (2015-03-20 to 2015-04-30) | 7 | +76.3% | +63.0% to +86.1% | 7 | 7 | +43.0% | 6 |
| latest print Q1 2015 (2015-05-08 to 2015-07-31) | 13 | +82.5% | +76.5% to +96.4% | 13 | 13 | +44.8% | 13 |
| latest print Q2 2015 (2015-08-07 to 2015-10-30) | 13 | +73.1% | +60.1% to +89.1% | 13 | 13 | +37.6% | 0 |
| latest print Q3 2015 (2015-11-06 to 2015-12-30) | 9 | +79.6% | +69.2% to +87.7% | 9 | 9 | +40.2% | 0 |

3y (53 dates with one): 43 of 53 cleared, 50 beat SPY; range +28.1% to +229.1%

1y range 1.9 72.3 excess 2y 31.0 76.1

drawdown -27.1 -27.1

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +65.6% | +16.1% to +103.2% | 42 | 43 | +60.2% | 6 |
| FY15E €4.55 (2016-01-08 to 2016-03-11) | 10 | +84.3% | +52.4% to +102.5% | 10 | 10 | +48.8% | 0 |
| FY16E €3.88 (2016-03-18 to 2016-12-30) | 42 | +62.8% | +16.1% to +103.2% | 32 | 33 | +63.5% | 6 |
| latest print Q3 2015 (2016-01-08 to 2016-03-11) | 10 | +84.3% | +52.4% to +102.5% | 10 | 10 | +48.8% | 0 |
| latest print Q4 2015 (2016-03-18 to 2016-05-06) | 8 | +67.9% | +63.2% to +78.5% | 8 | 8 | +44.6% | 0 |
| latest print Q1 2016 (2016-05-13 to 2016-07-29) | 12 | +87.6% | +70.1% to +103.2% | 12 | 12 | +80.2% | 0 |
| latest print Q2 2016 (2016-08-05 to 2016-10-28) | 13 | +46.3% | +17.6% to +62.8% | 11 | 10 | +63.5% | 2 |
| latest print Q3 2016 (2016-11-04 to 2016-12-30) | 9 | +25.7% | +16.1% to +32.4% | 1 | 3 | +52.3% | 4 |

3y (52 dates with one): 46 of 52 cleared, 50 beat SPY; range +43.0% to +109.7%

1y range 9.5 70.8 excess 2y -13.7 64.4

drawdown -40.0 -12.9

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +24.4% | -6.5% to +43.0% | 8 | 24 | +6.9% | 28 |
| FY16E €3.88 (2017-01-06 to 2017-03-17) | 11 | +36.5% | +25.5% to +43.0% | 7 | 11 | +35.0% | 0 |
| FY17E €4.69 (2017-03-24 to 2017-12-29) | 41 | +22.1% | -6.5% to +34.1% | 1 | 13 | +4.9% | 28 |
| latest print Q3 2016 (2017-01-06 to 2017-03-17) | 11 | +36.5% | +25.5% to +43.0% | 7 | 11 | +35.0% | 0 |
| latest print Q4 2016 (2017-03-24 to 2017-04-28) | 6 | +25.1% | +22.1% to +28.0% | 0 | 1 | +15.3% | 5 |
| latest print Q1 2017 (2017-05-05 to 2017-07-28) | 13 | +22.1% | +11.6% to +34.1% | 1 | 3 | +7.1% | 10 |
| latest print Q2 2017 (2017-08-04 to 2017-11-03) | 14 | +25.2% | +10.1% to +31.4% | 0 | 9 | +2.7% | 5 |
| latest print Q3 2017 (2017-11-09 to 2017-12-29) | 8 | -0.6% | -6.5% to +7.8% | 0 | 0 | -4.4% | 8 |

3y (52 dates with one): 3 of 52 cleared, 5 beat SPY; range -29.8% to +68.5%

1y range -29.0 75.1 excess 2y -30.0 21.2

drawdown -40.0 -40.0
