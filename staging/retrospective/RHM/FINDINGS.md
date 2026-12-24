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

# RHM 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight too.** It was written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "RHM 2018-2021"). The same limits hold: hypotheses only, never
inputs. Returns are in euros with dividends in, the benchmark is SPY in dollars, and weekly dates overlap heavily.
Tables: `python3 retro/generators/rhm/findings_tables.py 2018,2019,2020,2021`.

## What happened, in one paragraph

The share stood at €112.20 on 2018-01-05 and €117.15 on 2019-09-20, fell to €53.74 on 2020-03-20 and ended 2021 at €83.06. Two-year returns ran from -46.0% to +281.9%, with a median of +5.9%. The range splits in two: none of the 112 dates to 2020-02-21 cleared the
15%/yr hurdle or beat SPY, and all 97 dates from 2020-02-28 did both. The call check held on 155: all 43 CHEAP dates, 112 of the 117 RICH ones and none of the 49 FAIR ones.

## Observations (hypotheses)

1. **RICH held for two years without a miss.** The 112 RICH dates of 2018-01-05 to 2020-02-21 returned a median -11.6% and at best +17.4%. In 2015 and 2016 the same label came two years early (observation 2 of 2014-2017). In 2018 the multiple was 23.9 times the
   standing EPS against an 11.6x median, and earnings still rose by a third in that year: growth did not save a price that far above its own past.
2. **CHEAP was right on every date.** The 43 CHEAP dates returned +100.7% to +281.9%. Most stood on 2019's €7.77 while the company had given up its outlook. This is the third fall in which a standing EPS from before the fall paid (2008, 2014, 2020); after the loss of
   2009 it did not. What differs is again the price: already doubled from its low in 2010, near its low in the others.
3. **FAIR missed all the upside of 2021.** The 49 FAIR dates returned +67.6% to +235.6%, more than the CHEAP ones at the median (+203.2% against +178.1%). For most of 2021 that came from outside anything in the reports: the war in Ukraine from February 2022 and the
   defence budgets after it. Bought in January or early February 2021, the share had returned 1% to 9% after a year. The model could not know it, and no rule should be drawn from it.
4. **The call on 2020 cost upside.** With 2020 left out as a loss year, 34 dates of 2021 turn CHEAP; the 36 dates of 2021-03-19 to 2021-11-19 returned +179% to +244%. At our own €4.84, 39 would turn RICH, and all of those would have been wrong. The choice of €5.88 follows
   the rule, was fixed before any outcome was computed, and stays.
5. **Voiding the outlook changed nothing.** No class moves whether March's outlook stands to November or not. At 7 to 10 times the standing EPS the multiple decided.
6. **The floor sorted at both ends.** All 13 dates below the EPP floor cleared the hurdle, and none of the 33 dates more than 100% above it did. In between it says little. Below the floor also worked on every date of 2014-2017 and most of
   2008-2009, but not in 2010-2013 (39 of 101 dates).
7. **Automotive's fall was no warning for the share by itself.** The Automotive EBIT signal was at BEAR on most dates of 2020 that then did best, while the Defence backlog stood at XBULL. Hypothesis for the live model: for a group of two businesses, a growing order book in
   one may matter more than a collapse in the other. One share, one episode.

## Distance to the EPP floor, 2018-2021

| Price against the floor | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY |
|---|---:|---:|---|---:|---:|
| below the floor, more than 20% | 1 | +223.6% | +223.6% | 1 | 1 |
| at the floor or up to 20% below | 12 | +217.9% | +137.1% to +281.9% | 12 | 12 |
| up to 20% above | 30 | +127.9% | +67.6% to +202.8% | 30 | 30 |
| 20 to 60% above | 85 | +0.7% | -20.5% to +265.7% | 37 | 37 |
| 60 to 100% above | 48 | +3.9% | -29.0% to +235.6% | 17 | 17 |
| more than 100% above | 33 | -15.0% | -46.0% to -4.2% | 0 | 0 |

## Tables, 2018-2021

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | -11.9% | -46.0% to +17.4% | 0 | 0 | -6.4% | 52 |
| FY17E €4.69 (2018-01-05 to 2018-03-09) | 10 | -7.3% | -27.9% to -4.2% | 0 | 0 | -5.7% | 10 |
| FY18E €5.24 (2018-03-16 to 2018-12-28) | 42 | -13.2% | -46.0% to +17.4% | 0 | 0 | -6.4% | 42 |
| latest print Q3 2017 (2018-01-05 to 2018-03-09) | 10 | -7.3% | -27.9% to -4.2% | 0 | 0 | -5.7% | 10 |
| latest print Q4 2017 (2018-03-16 to 2018-05-04) | 8 | -43.2% | -46.0% to -39.8% | 0 | 0 | -10.4% | 8 |
| latest print Q1 2018 (2018-05-08 to 2018-07-27) | 12 | -16.2% | -40.0% to -11.9% | 0 | 0 | -12.6% | 12 |
| latest print Q2 2018 (2018-08-03 to 2018-11-02) | 14 | -9.9% | -14.9% to +5.0% | 0 | 0 | -1.8% | 14 |
| latest print Q3 2018 (2018-11-09 to 2018-12-28) | 8 | +7.4% | -4.2% to +17.4% | 0 | 0 | +0.9% | 8 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -21.3% to +27.1%

1y range -26.2 56.5 excess 2y -56.8 -23.3

drawdown -62.4 -40.0

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | -12.8% | -29.0% to +13.9% | 0 | 0 | -20.3% | 52 |
| FY18E €5.24 (2019-01-04 to 2019-03-08) | 10 | +1.8% | -13.5% to +13.9% | 0 | 0 | -15.3% | 10 |
| FY19E €7.1 (2019-03-15 to 2019-12-27) | 42 | -14.0% | -29.0% to -2.7% | 0 | 0 | -21.0% | 42 |
| latest print Q3 2018 (2019-01-04 to 2019-03-08) | 10 | +1.8% | -13.5% to +13.9% | 0 | 0 | -15.3% | 10 |
| latest print Q4 2018 (2019-03-15 to 2019-05-03) | 8 | -6.4% | -12.8% to -2.7% | 0 | 0 | -20.5% | 8 |
| latest print Q1 2019 (2019-05-10 to 2019-07-26) | 12 | -10.6% | -20.4% to -5.6% | 0 | 0 | -20.3% | 12 |
| latest print Q2 2019 (2019-08-02 to 2019-11-01) | 14 | -19.4% | -29.0% to -13.3% | 0 | 0 | -24.3% | 14 |
| latest print Q3 2019 (2019-11-08 to 2019-12-27) | 8 | -13.2% | -18.9% to -5.0% | 0 | 0 | -13.6% | 8 |

3y (52 dates with one): 38 of 52 cleared, 43 beat SPY; range +7.2% to +122.9%

1y range -41.2 29.5 excess 2y -81.6 -35.9

drawdown -62.2 -58.8

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-02-21) | 8 | -1.6% | -13.3% to +4.7% | 0 | 0 | -13.1% | 8 |
| class FAIR, legacy tier WATCHLIST (2020-02-28 to 2020-12-30) | 4 | +121.8% | +67.6% to +138.0% | 4 | 4 | +91.9% | 0 |
| class FAIR, legacy tier ACCUMULATE (2020-03-04 to 2020-09-18) | 6 | +131.8% | +85.7% to +165.9% | 6 | 6 | +60.0% | 0 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-11-27) | 25 | +181.8% | +104.9% to +281.9% | 25 | 25 | +65.3% | 25 |
| class CHEAP, legacy tier ACCUMULATE (2020-07-10 to 2020-12-11) | 10 | +120.6% | +100.7% to +156.7% | 10 | 10 | +79.8% | 10 |
| FY19E €7.1 (2020-01-03 to 2020-02-28) | 9 | -1.6% | -13.3% to +67.6% | 1 | 1 | -13.1% | 8 |
| FY20E €7.77 (2020-03-04 to 2020-12-30) | 44 | +153.2% | +85.7% to +281.9% | 44 | 44 | +71.4% | 35 |
| latest print Q3 2019 (2020-01-03 to 2020-02-28) | 9 | -1.6% | -13.3% to +67.6% | 1 | 1 | -13.1% | 8 |
| latest print Q4 2019 (2020-03-04 to 2020-05-08) | 10 | +225.9% | +87.6% to +281.9% | 10 | 10 | +57.1% | 9 |
| latest print Q1 2020 (2020-05-12 to 2020-07-31) | 12 | +176.6% | +129.5% to +198.4% | 12 | 12 | +58.4% | 9 |
| latest print Q2 2020 (2020-08-07 to 2020-11-06) | 14 | +115.9% | +85.7% to +178.1% | 14 | 14 | +86.3% | 12 |
| latest print Q3 2020 (2020-11-10 to 2020-12-30) | 8 | +142.9% | +119.5% to +163.5% | 8 | 8 | +102.6% | 5 |

3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +102.2% to +385.5%

1y range -14.0 63.6 excess 2y -65.0 227.3

drawdown -58.8 -25.5

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2021-01-08 to 2021-02-05) | 3 | +151.5% | +142.9% to +163.9% | 3 | 3 | +92.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2021-01-15 to 2021-11-19) | 34 | +216.0% | +145.6% to +235.6% | 34 | 34 | +157.1% | 0 |
| class FAIR, legacy tier ACCUMULATE (2021-02-19 to 2021-03-05) | 3 | +202.8% | +201.3% to +203.2% | 3 | 3 | +125.7% | 0 |
| class RICH, legacy tier AVOID (2021-04-01 to 2021-04-16) | 2 | +211.5% | +196.8% to +211.5% | 2 | 2 | +119.9% | 0 |
| class FAIR, legacy tier AVOID (2021-05-07 to 2021-06-04) | 2 | +208.6% | +185.0% to +208.6% | 2 | 2 | +137.9% | 0 |
| class CHEAP, legacy tier WATCHLIST (2021-09-10 to 2021-12-30) | 7 | +254.7% | +227.5% to +261.6% | 7 | 7 | +206.0% | 7 |
| class CHEAP, legacy tier ACCUMULATE (2021-11-26 to 2021-11-26) | 1 | +265.7% | +265.7% to +265.7% | 1 | 1 | +209.8% | 1 |
| FY20E €7.77 (2021-01-08 to 2021-03-12) | 10 | +173.9% | +142.9% to +203.2% | 10 | 10 | +111.0% | 0 |
| FY21E €5.88 (2021-03-19 to 2021-12-30) | 42 | +218.6% | +179.1% to +265.7% | 42 | 42 | +165.1% | 8 |
| latest print Q3 2020 (2021-01-08 to 2021-03-12) | 10 | +173.9% | +142.9% to +203.2% | 10 | 10 | +111.0% | 0 |
| latest print Q4 2020 (2021-03-19 to 2021-04-30) | 7 | +211.5% | +183.5% to +224.6% | 7 | 7 | +126.8% | 0 |
| latest print Q1 2021 (2021-05-07 to 2021-07-30) | 13 | +214.3% | +185.0% to +227.9% | 13 | 13 | +147.4% | 0 |
| latest print Q2 2021 (2021-08-06 to 2021-11-05) | 14 | +217.5% | +179.1% to +243.6% | 14 | 14 | +174.8% | 2 |
| latest print Q3 2021 (2021-11-09 to 2021-12-30) | 8 | +257.7% | +223.5% to +265.7% | 8 | 8 | +206.9% | 6 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +258.7% to +710.1%

1y range 1.0 159.1 excess 2y 136.3 263.7

drawdown -35.5 -35.5

# RHM 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight too.** It was written after the 259 models were built, validated, firewalled, committed and pushed (retro/README.md, "RHM 2022-2026"). The same limits hold: hypotheses only, never
inputs. Returns are in euros with dividends in, the benchmark is SPY in dollars, and weekly dates overlap heavily. Outcomes use closes to 2026-12-22 (Xetra) and 2026-12-23 (SPY).
Tables: `python3 retro/generators/rhm/findings_tables.py 2022,2023,2024,2025,2026`.

## What happened, in one paragraph

The share stood at €87.28 on 2022-01-07, €611.60 on 2024-12-20 and €1,962.50 on 2025-10-03, the highest of the weekly dates, and at €776.40 on 2026-12-18. The 155 dates to 2024-12-20 have a two-year return: from +15.2% to +721.0%, with a median of +226.6%.
151 cleared the 15%/yr hurdle and 154 beat SPY. The model called 153 of them RICH and two FAIR. **The call check held on one, 2024-11-22.** The 104 later dates, all RICH, have no two-year return yet.

## Observations (hypotheses)

1. **RICH was wrong for three years in a row.** 152 of 153 scored RICH dates failed, after the label had held on all 104 dates of 2018 and 2019. The price stood at 1.1 to 3.6 times its ten-year median multiple; in January 2018 it was 2.1 times. What differed was the business: EPS from continuing operations went from
   €5.93 (2020) to €22.29 (2025), and the market paid more for each euro of it.
2. **Earnings and the multiple each did about half.** From 2022-01-07 to 2024-01-05 the price rose 3.5 times: the EPS in use 1.8 times (€5.88 to €10.64), the multiple 1.9 times (14.8x to 28.7x). A model that measures a share against its own ten years cannot see the second half coming.
3. **The numbers saw the growth, the multiples did not follow.** From March 2024 BASE grew by 49% to 52% a year, and yet the BASE and BULL prices rested on a median of 14 and a 75th percentile below 18. On those inputs a change of regime reads as overpricing.
   Hypothesis for the live model: when the company guides growth far above anything in the ten years, its own past multiple says little, and the label should say so.
4. **No judgement call would have helped.** The table in the README moves at most 31 of 259 classes, most of them to FAIR, which failed as well. The two FAIR dates of 2022 returned +258% and +271%.
5. **Distance from the floor did not warn before 2024-11.** Dates 100% to 300% above the EPP floor all cleared the hurdle. Four of the 44 dates more than 300% above it did not, all from 2024-11-22 on. In 2018-2021 none of the 33 dates more than 100% above it had.
6. **The price came down in the end.** The 51 dates of 2025 with a one-year return have a median of -31.0%: the last date with a gain after a year is 2025-04-17. The price was above that of 2026-12-18 on 94 of the 103 dates since January 2025. Whether RICH holds there over two years is open, and it was the same label at €87 and at €1,962.
7. **Orders led the share.** The Defence backlog signal stood at BULL or XBULL on every date, and at XBULL from August 2023 on, while the Automotive signal was at BASE or BEAR for most of the time. This agrees with observation 7 of 2018-2021. One share, one war: no rule should be drawn from it.

## Distance to the EPP floor, 2022-2024 (155 dates with a two-year return)

| Price against the floor | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY |
|---|---:|---:|---|---:|---:|
| 20 to 60% above | 5 | +258.3% | +248.9% to +271.0% | 5 | 5 |
| 60 to 100% above | 12 | +239.3% | +210.2% to +310.4% | 12 | 12 |
| 100 to 200% above | 83 | +382.5% | +132.1% to +721.0% | 83 | 83 |
| 200 to 300% above | 11 | +394.0% | +251.6% to +502.8% | 11 | 11 |
| more than 300% above | 44 | +121.2% | +15.2% to +320.9% | 40 | 43 |

## Tables, 2022-2026

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2022-01-07 to 2022-02-04) | 2 | +271.0% | +258.3% to +271.0% | 2 | 2 | +194.1% | 0 |
| class RICH, legacy tier AVOID (2022-01-14 to 2022-12-30) | 50 | +213.8% | +132.1% to +310.4% | 50 | 50 | +134.7% | 0 |
| FY21E €5.88 (2022-01-07 to 2022-03-11) | 10 | +258.3% | +172.7% to +310.4% | 10 | 10 | +179.2% | 0 |
| FY22E €9.04 (2022-03-18 to 2022-12-30) | 42 | +198.7% | +132.1% to +265.8% | 42 | 42 | +132.7% | 0 |
| latest print Q3 2021 (2022-01-07 to 2022-03-11) | 10 | +258.3% | +172.7% to +310.4% | 10 | 10 | +179.2% | 0 |
| latest print Q4 2021 (2022-03-18 to 2022-05-06) | 8 | +166.6% | +138.3% to +192.5% | 8 | 8 | +51.1% | 0 |
| latest print Q1 2022 (2022-05-10 to 2022-08-05) | 13 | +177.5% | +132.1% to +198.7% | 13 | 13 | +70.9% | 0 |
| latest print Q2 2022 (2022-08-09 to 2022-11-04) | 13 | +232.6% | +196.1% to +265.8% | 13 | 13 | +166.9% | 0 |
| latest print Q3 2022 (2022-11-11 to 2022-12-30) | 8 | +228.1% | +214.5% to +248.3% | 8 | 8 | +152.4% | 0 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +559.8% to +1229.0%

1y range 17.2 162.2 excess 2y 82.0 292.4

drawdown -35.5 -16.2

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 52 | +522.3% | +194.4% to +721.0% | 52 | 52 | +276.6% | 0 |
| FY22E €9.04 (2023-01-06 to 2023-03-10) | 10 | +240.2% | +194.4% to +364.4% | 10 | 10 | +128.5% | 0 |
| FY23E €10.6 (2023-03-17 to 2023-12-29) | 42 | +568.0% | +382.5% to +721.0% | 42 | 42 | +304.1% | 0 |
| latest print Q3 2022 (2023-01-06 to 2023-03-10) | 10 | +240.2% | +194.4% to +364.4% | 10 | 10 | +128.5% | 0 |
| latest print Q4 2022 (2023-03-17 to 2023-04-28) | 7 | +408.3% | +382.5% to +481.2% | 7 | 7 | +147.2% | 0 |
| latest print Q1 2023 (2023-05-05 to 2023-08-04) | 14 | +614.9% | +499.6% to +663.3% | 14 | 14 | +243.9% | 0 |
| latest print Q2 2023 (2023-08-11 to 2023-11-03) | 13 | +603.6% | +499.5% to +721.0% | 13 | 13 | +375.7% | 0 |
| latest print Q3 2023 (2023-11-10 to 2023-12-29) | 8 | +455.8% | +414.0% to +558.2% | 8 | 8 | +411.5% | 0 |

3y (51 dates with one): 51 of 52 cleared, 51 beat SPY; range +168.1% to +814.9%

1y range 40.8 130.9 excess 2y 137.4 662.4

drawdown -27.4 -16.9

### 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 51 | +127.4% | +15.2% to +502.8% | 47 | 50 | +215.7% | 1 |
| FY23E €10.6 (2024-01-05 to 2024-03-08) | 10 | +431.0% | +280.8% to +502.8% | 10 | 10 | +382.1% | 0 |
| FY24E €13 (2024-03-15 to 2024-12-20) | 41 | +117.3% | +15.2% to +251.6% | 37 | 40 | +208.9% | 1 |
| latest print Q3 2023 (2024-01-05 to 2024-03-08) | 10 | +431.0% | +280.8% to +502.8% | 10 | 10 | +382.1% | 0 |
| latest print Q4 2023 (2024-03-15 to 2024-05-10) | 9 | +172.0% | +130.0% to +251.6% | 9 | 9 | +224.1% | 0 |
| latest print Q1 2024 (2024-05-16 to 2024-08-02) | 12 | +130.7% | +98.7% to +155.7% | 12 | 12 | +220.0% | 0 |
| latest print Q2 2024 (2024-08-09 to 2024-11-01) | 13 | +113.8% | +87.8% to +127.4% | 13 | 13 | +182.3% | 0 |
| latest print Q3 2024 (2024-11-08 to 2024-12-20) | 7 | +30.3% | +15.2% to +52.4% | 3 | 6 | +106.1% | 1 |

3y: none yet

1y range 103.6 308.2 excess 2y -3.1 454.0

drawdown -65.1 -27.4

2025 (52 dates) and 2026 (51 dates), all RICH, have no two-year return yet, nor has 2024-12-27.

# RHM across 2008-2026 (HINDSIGHT)

Computed on 2026-12-24 by `python3 retro/tools/all_years_summary.py RHM` from the archived models and outcomes; nothing was rebuilt. Labels and hypotheses, **never inputs**. "The same call on every date" is the share of all
scored dates on which that label would have been right: a label adds information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 886 scored dates (2008-01-04 to 2024-12-20) overlap
heavily: they span about nine separate two-year periods, so small differences mean nothing. The other 104 dates, to 2026-12-18, are open.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 417 | 246 (59%) | 63% | +26.8% | +9.8 | 54% |
| FAIR | 78 | 1 (1%) | 17% | +170.6% | +160.7 | 94% |
| RICH | 391 | 152 (39%) | 37% | +52.4% | +19.8 | 60% |
| All | 886 | 399 (45%) |  | +37.6% | +18.9 | 60% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 17.12-53.52 | 52/0/0 | +15.4% | +25.4 | 13 | 52 of 52 |
| 2009 | 22.43-44.74 | 50/3/0 | +94.0% | +43.8 | 34 | 36 of 53 |
| 2010 | 42.90-60.17 | 46/1/5 | -14.1% | -41.4 | 0 | 5 of 52 |
| 2011 | 30.34-64.59 | 51/1/0 | -25.5% | -50.1 | 8 | 8 of 52 |
| 2012 | 32.17-46.90 | 52/0/0 | +21.0% | -21.6 | 11 | 11 of 52 |
| 2013 | 35.19-45.60 | 53/0/0 | +30.3% | -0.4 | 23 | 29 of 53 |
| 2014 | 31.27-55.76 | 44/7/0 | +36.3% | +24.1 | 31 | 42 of 51 |
| 2015 | 35.40-62.45 | 26/15/12 | +77.7% | +54.5 | 53 | 26 of 53 |
| 2016 | 53.22-70.21 | 0/0/52 | +65.5% | +27.6 | 42 | 6 of 52 |
| 2017 | 64.89-107.70 | 0/0/52 | +24.2% | -1.4 | 8 | 28 of 52 |
| 2018 | 70.94-117.10 | 0/0/52 | -12.3% | -35.1 | 0 | 52 of 52 |
| 2019 | 81.12-117.15 | 0/0/52 | -13.0% | -62.5 | 0 | 52 of 52 |
| 2020 | 53.74-104.75 | 35/10/8 | +131.8% | +112.1 | 45 | 43 of 53 |
| 2021 | 77.00-91.82 | 8/39/5 | +214.8% | +211.2 | 52 | 8 of 52 |
| 2022 | 87.28-217.10 | 0/2/50 | +214.2% | +164.1 | 52 | 0 of 52 |
| 2023 | 209.40-287.00 | 0/0/52 | +518.4% | +473.1 | 52 | 0 of 52 |
| 2024 | 305.10-651.80 | 0/0/51 | +127.4% | +89.9 | 47 | 1 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 366 | +25.4% | +2.5 | 51% |
| tier ACCUMULATE | 68 | +76.7% | +54.0 | 75% |
| tier WATCHLIST | 67 | +200.3% | +199.2 | 97% |
| tier AVOID | 385 | +54.6% | +21.2 | 61% |
| price below the EPP floor | 182 | +41.0% | +18.2 | 59% |
| price above the EPP floor | 704 | +33.7% | +18.9 | 61% |
| CHEAP on the highest EPS of the history | 202 | +23.3% | +3.6 | 50% |
| CHEAP on a lower EPS | 215 | +30.7% | +10.9 | 58% |
| label holds in every robustness variant | 623 | +32.8% | +13.6 | 59% |
| label changes in some variant | 263 | +73.1% | +45.5 | 65% |

- **No label beat its base rate by more than a little.** CHEAP was right on 59% of its dates against 63% for calling every date CHEAP, RICH on 39% against 37%, FAIR on 1% against 17%. FAIR was the label just before the largest gains: its 78 dates returned a median +170.6%.
- **RICH has two halves.** To 2021 it was right on 151 of 238 dates (63%), with all of 2018 and 2019 and 6 of 52 in 2016. In 2022-2024 it was right on 1 of 153. The first half is a car parts and defence group that fell back to its average multiple; the second is a change of regime.
- **CHEAP depended on the kind of fall.** It held on 162 of 165 dates in 2008, 2014, 2015, 2020 and 2021, most of them after falls from which earnings came back, and on 19 of 149 in 2010-2012, when the recovery of 2009 had already been paid for. 2009 (36 of 50) and 2013 (29 of 53) lie between.
- **No signal ranked the returns over the whole history.** Entry price (+0.24), P/E percentile (+0.13), EPP gap (+0.19) and Ratio B (+0.19) all have the wrong sign, and so has the adjusted gap (-0.14); the proxy composite is flat (+0.03). Inside single years most have the right sign, but the end prices of
  one year's dates overlap, so a lower entry price raises the return by arithmetic. The figure across all dates is the harder test, and here the dearest years were the best ones.
- **The EPP floor carried no information against the index:** 59% of the 182 dates below it beat SPY and 61% of the 704 above it. Below the floor worked on all dates of 2008, 2009, 2014 and 2020 (82 of 82) and on 25 of 100 in 2011-2013.
- **The tiers rank the wrong way round:** WATCHLIST (+200.3%) and ACCUMULATE (+76.7%) before AVOID (+54.6%) and BUY (+25.4%). AVOID was right on 38% of its dates, BUY on 56%.
- **What a reader can take from it:** for this share the price against its own past was a good guide while the business stayed the same (2008, 2014, 2018-2020) and a bad one once the business changed (2010-2012 downward, 2021-2024 upward). Both misses came with a visible sign in the reports, a loss year in 2009 and outlooks
  of 25% to 40% growth from 2024, that the multiple rules do not use. A hypothesis, from one share.
- **The kind** is DURABLE throughout. Of the 104 open dates, 52 have a one-year return: a median of -30.9%, and 11 beat the index.
- **The benchmark is SPY in dollars** against euro returns, so every comparison with it mixes in the exchange rate.
