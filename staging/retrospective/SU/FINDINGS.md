# SU 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "SU"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/SU.json`, `retro/build_su.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/su/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in; "call
held" is `call_check_2y`). The benchmark is SPY in dollars, so the excess returns mix in the euro-dollar rate. `SERIES.md` prints "$" before
euro prices (the shared table's fixed sign). Weekly dates overlap heavily: 105 dates are about one fall and one recovery, not 105 observations.

*Corrected on 2026-12-24:* two releases without a permitted source for their hour now count from the next trading day (retro/README.md, "SU 2010-2013"). Dates 2008-08-08 and 2011-08-05 became 2008-08-05 and
2011-08-02, and 2011-07-29 went from FAIR to CHEAP. No observation changed.

## What happened, in one paragraph

The share fell from €85.84 (2008-01-04) to €41.69 (2008-11-21) and ended 2009 at €81.78. The models said CHEAP on every date to 2009-07-24, RICH on
every date from 2009-07-31, and BUY on all 105.

| Class | Dates | Median 2-yr return | Range | Beat SPY | Cleared 15%/yr | Call held |
|---|---:|---:|---|---:|---:|---:|
| CHEAP | 82 | +91.1% | +3.9% to +184.3% | 82 | 52 | 82 |
| RICH | 23 | +20.4% | +4.6% to +66.9% | 14 | 7 | 9 |
| every date | 105 | +41.3% | +3.9% to +184.3% | 96 | 59 | 91 |

## Observations (hypotheses)

1. **CHEAP held on all 82 dates, but the first ones were early.** It carried no timing before the crash: the 30 dates to 2008-07-25 returned a median of about +14% over two
   years, only 3 of them clearing the 15% a year hurdle, after drawdowns of 45% to 53%. They count as held because SPY did worse.
2. **The multiple did the work.** The 42 dates from 2008-10-10 to 2009-07-24 were bought at 6x to 8.4x the last EPS against a median of about 15x, and returned +91% to +184%. Every one cleared the hurdle.
3. **The turn to RICH was one step, not a gradual one.** It came with the half-year results of 2009-07-31, when every data signal scored BEAR together with a guided margin step carried for two years.
   The first 14 RICH dates (to 2009-10-30) returned +14.4% to +66.9% and all beat SPY: RICH was wrong at the trough of profits. The last 9, at 10.5x to 11.7x, returned +4.6% to +18.2% and all trailed SPY.
4. **A margin guide at a cyclical trough extrapolates badly.** The rule carries the guided fall from 16% to 12% on for two years (BASE near -50% a year). Without the step 8 of the 23 RICH dates would not be RICH
   (offline run), all of them among the 14 that did not hold. Hypothesis: in a guided trough year the step belongs in the year guided only. Test it on other cyclical tickers with numeric margin guides
   before any method change; doing it here would be tuning.
5. **Ratio B stayed under 0.75 throughout,** so the legacy tier never said anything but BUY. Every date had a positive two-year return, but the tier could not separate +184% from +5%.
6. **Class and tier disagreed on all 23 RICH dates.** They returned a median of +20.4%, against +91.1% for the dates where the two agreed.
7. **The missing April 2008 release did not matter** (no class moves), nor did the accounting seam of 2004.

## Tables

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-24) | 52 | +30.3% | +3.9% to +179.5% | 22 | 52 | +9.8% | 52 |
| FY07E €5.9 (2008-01-04 to 2008-02-15) | 7 | +8.3% | +3.9% to +14.9% | 0 | 7 | -20.3% | 7 |
| FY08E €6.78 (2008-02-21 to 2008-03-14) | 4 | +15.6% | +12.1% to +18.2% | 0 | 4 | -15.1% | 4 |
| FY08E €6.7 (2008-03-20 to 2008-12-24) | 41 | +35.4% | +4.9% to +179.5% | 22 | 41 | +15.8% | 41 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | +7.3% | +3.9% to +10.5% | 0 | 3 | -24.9% | 3 |
| latest print Q4 2007 (2008-01-23 to 2008-05-09) | 16 | +13.0% | +3.9% to +18.2% | 0 | 16 | -14.9% | 16 |
| latest print Q1 2008 (2008-05-13 to 2008-08-01) | 12 | +30.5% | +4.9% to +48.2% | 4 | 12 | +7.5% | 12 |
| latest print Q2 2008 (2008-08-05 to 2008-10-17) | 11 | +44.2% | +28.6% to +137.6% | 8 | 11 | +23.8% | 11 |
| latest print Q3 2008 (2008-10-23 to 2008-12-24) | 10 | +137.3% | +122.7% to +179.5% | 10 | 10 | +80.1% | 10 |

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-07-24) | 30 | +125.6% | +91.0% to +184.3% | 30 | 30 | +90.1% | 30 |
| class RICH, legacy tier BUY (2009-07-31 to 2009-12-31) | 23 | +20.4% | +4.6% to +66.9% | 7 | 14 | +46.6% | 9 |
| FY08E €6.7 (2009-01-02 to 2009-02-13) | 7 | +126.9% | +114.1% to +184.3% | 7 | 7 | +77.8% | 7 |
| FY09E €7 (2009-02-20 to 2009-12-31) | 46 | +91.0% | +4.6% to +175.5% | 30 | 37 | +74.5% | 32 |
| latest print Q3 2008 (2009-01-02 to 2009-02-13) | 7 | +126.9% | +114.1% to +184.3% | 7 | 7 | +77.8% | 7 |
| latest print Q4 2008 (2009-02-20 to 2009-04-17) | 9 | +146.9% | +111.7% to +175.5% | 9 | 9 | +91.8% | 9 |
| latest print Q1 2009 (2009-04-24 to 2009-07-24) | 14 | +119.3% | +91.0% to +127.1% | 14 | 14 | +94.9% | 14 |
| latest print Q2 2009 (2009-07-31 to 2009-10-16) | 12 | +35.5% | +14.4% to +66.9% | 6 | 12 | +61.5% | 0 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +15.1% | +4.6% to +35.1% | 1 | 2 | +40.9% | 9 |

3y (2008): 38 of 52 cleared, 52 beat SPY; range +31.2% to +119.8%. 3y (2009): 41 of 53 cleared, 53 beat SPY; range +41.3% to +153.9%.

Scenario landing after two years: 92 dates nearest BASE, 13 nearest BULL, none nearest BEAR or XBULL.

# SU 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "SU 2010-2013"). The same limits hold: hypotheses only, never an input, no rule changed
because of them. Tables: `python3 retro/generators/su/findings_tables.py 2010,2011,2012,2013`. Returns are in euros and SPY's in dollars. Prices before 2011-09-02 are on the old share basis; the returns are adjusted for the split. The dates
overlap heavily: they are about one rise, one fall, one recovery and one pause, not 209 observations.

*Corrected on 2026-12-24:* two releases without a permitted source for their hour now count from the next trading day (retro/README.md, "SU 2010-2013"). Dates 2008-08-08 and 2011-08-05 became 2008-08-05 and
2011-08-02, and 2011-07-29 went from FAIR to CHEAP. No observation changed.

## What happened, in one paragraph

The share rose from €80.32 (2010-01-08) to €123.20 (2011-04-01), fell 42% to its low of November 2011 (€71.32 on the same basis, €35.66 after the split), recovered to about €63 in 2013 and stayed near that level for the two years after. The models said RICH
to February 2011, FAIR and CHEAP in the fall and the first months of the recovery, and RICH again from the autumn of 2012.

| Class | Dates | Median 2-yr return | Range | Beat SPY | Cleared 15%/yr | Call held |
|---|---:|---:|---|---:|---:|---:|
| CHEAP | 14 | +65.0% | +12.5% to +81.7% | 11 | 12 | 12 |
| FAIR | 71 | +36.2% | -3.8% to +77.4% | 24 | 44 | 43 |
| RICH | 124 | +16.0% | -15.3% to +45.2% | 10 | 12 | 108 |
| every date | 209 | +21.9% | -15.3% to +81.7% | 45 | 68 | 163 |

| Tier | Dates | Median 2-yr return | Beat SPY | Cleared 15%/yr |
|---|---:|---:|---:|---:|
| BUY | 13 | +62.9% | 12 | 11 |
| ACCUMULATE | 24 | +58.3% | 17 | 24 |
| WATCHLIST | 52 | +31.9% | 11 | 25 |
| AVOID | 120 | +14.5% | 5 | 8 |

## Observations (hypotheses)

1. **Class and tier ranked the returns in the right order,** unlike in 2008-2009, where the tier never left BUY. The gap between CHEAP and RICH is 49 points of median return. Three regimes supply it, so it is weak evidence.
2. **RICH mostly meant "behind SPY", not "falls".** 108 of 124 calls held, yet the median RICH date still returned +16.0%. The 36 dates from May 2013 are the clearest: median +2.2%, none ahead of SPY.
3. **The first six dates of 2010 repeat the lesson of late 2009.** RICH beside BUY, with BASE carrying a guided margin fall for two years: median +34.3%, 5 of 6 ahead of SPY, one call held.
4. **A trough EPS made 2010 look dearer than it was.** From 2010-02-19 the P/E stood on 2009's EPS (23.7x). The dates to September 2010 returned a median of +17.6%, those from October to February +1.1%, so the class held on nearly all of them, but its reason (a
   high multiple of a depressed year) was half accounting: the objective already guided a margin 1 to 3 points higher. Hypothesis: a P/E on a trough year should be read beside the guided margin. Test it on other cyclicals first.
5. **FAIR before the fall of 2011 was the costly call.** The 22 FAIR dates from 2011-02-18 to 2011-07-22 returned a median of +6.1%, none ahead of SPY. EPS had just doubled, so the multiple looked ordinary (18x against 15x) at the peak of the price.
6. **CHEAP came late in the fall and was right.** The 12 dates from 2011-08-19 to 2011-12-23 returned +50% to +82%, and all cleared the hurdle. The two in July (2011-07-15, +12.5%; 2011-07-29, +21.6%) did not.
7. **The lowered margin objective of October 2011 was no signal to sell.** The 11 dates that carry it to year-end returned a median of +64.2%, all ahead of SPY.
8. **The BEAR price said nothing.** At 8% to 25% of the market it was never near: no date landed nearest BEAR (98 nearest BASE, 111 nearest BULL). One bad year (2009) as a rate for two years running is a description of a crash, not of a bear case.
   The tier still worked because Ratio B then depends on the room to BULL alone.
9. **The calls that move the most classes** (the IFRS-only window, 84; 2009 out of BEAR, 71) would have pushed the 2011-2012 dates in opposite directions: more RICH in the first case, more CHEAP in the second. Neither variant was scored.

**What to take from it for a live SU model:** treat RICH as "expect less than the index", not as a warning of a fall; look twice when the P/E rests on a trough year or on a year that has just doubled; and give weight to CHEAP when the price falls
faster than the guidance.

## Tables

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2010-01-08 to 2010-02-12) | 6 | +34.3% | +12.2% to +45.2% | 4 | 5 | +31.9% | 1 |
| class RICH, legacy tier AVOID (2010-02-19 to 2010-12-30) | 46 | +14.1% | -2.6% to +36.9% | 1 | 4 | +3.5% | 42 |
| FY09E €7 (2010-01-08 to 2010-02-12) | 6 | +34.3% | +12.2% to +45.2% | 4 | 5 | +31.9% | 1 |
| FY10E €3.43 (2010-02-19 to 2010-07-23) | 23 | +15.0% | -0.1% to +36.9% | 1 | 4 | +11.5% | 19 |
| FY10E €3.31 (2010-07-30 to 2010-12-30) | 23 | +2.6% | -2.6% to +27.8% | 0 | 0 | -10.3% | 23 |
| latest print Q3 2009 (2010-01-08 to 2010-02-12) | 6 | +34.3% | +12.2% to +45.2% | 4 | 5 | +31.9% | 1 |
| latest print Q4 2009 (2010-02-19 to 2010-04-16) | 9 | +24.4% | +13.5% to +36.9% | 1 | 4 | +13.0% | 5 |
| latest print Q1 2010 (2010-04-22 to 2010-07-23) | 14 | +14.1% | -0.1% to +22.3% | 0 | 0 | +10.0% | 14 |
| latest print Q2 2010 (2010-07-30 to 2010-10-15) | 12 | +19.8% | -1.7% to +27.8% | 0 | 0 | -0.1% | 12 |
| latest print Q3 2010 (2010-10-21 to 2010-12-30) | 11 | +0.6% | -2.6% to +2.6% | 0 | 0 | -15.7% | 11 |

3y (52 dates with one): 13 of 52 cleared, 19 beat SPY; range +10.4% to +70.0%.

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-02-11) | 6 | +3.2% | +0.0% to +4.5% | 0 | 0 | -14.8% | 6 |
| class FAIR, legacy tier WATCHLIST (2011-02-18 to 2011-07-22) | 20 | +9.2% | -3.8% to +17.4% | 0 | 0 | -9.0% | 4 |
| class FAIR, legacy tier AVOID (2011-04-01 to 2011-04-08) | 2 | -2.1% | -2.6% to -2.1% | 0 | 0 | -17.5% | 0 |
| class CHEAP, legacy tier WATCHLIST (2011-07-15 to 2011-07-29) | 2 | +21.6% | +12.5% to +21.6% | 0 | 0 | +7.4% | 0 |
| class FAIR, legacy tier ACCUMULATE (2011-08-02 to 2011-12-30) | 10 | +44.6% | +35.7% to +64.6% | 10 | 4 | +26.9% | 10 |
| class CHEAP, legacy tier ACCUMULATE (2011-08-19 to 2011-12-23) | 5 | +58.3% | +50.3% to +69.4% | 5 | 4 | +35.8% | 5 |
| class CHEAP, legacy tier BUY (2011-09-09 to 2011-12-16) | 7 | +68.6% | +62.9% to +81.7% | 7 | 7 | +49.3% | 7 |
| FY10E €3.31 (2011-01-07 to 2011-02-11) | 6 | +3.2% | +0.0% to +4.5% | 0 | 0 | -14.8% | 6 |
| FY11E €6.55 (2011-02-18 to 2011-08-26) | 28 | +10.6% | -3.8% to +50.3% | 4 | 0 | -8.4% | 8 |
| FY11E €3.275 (2011-09-02 to 2011-12-30) | 18 | +64.2% | +42.6% to +81.7% | 18 | 15 | +40.6% | 18 |
| latest print Q3 2010 (2011-01-07 to 2011-02-11) | 6 | +3.2% | +0.0% to +4.5% | 0 | 0 | -14.8% | 6 |
| latest print Q4 2010 (2011-02-18 to 2011-04-15) | 9 | +2.9% | -3.8% to +10.6% | 0 | 0 | -16.1% | 2 |
| latest print Q1 2011 (2011-04-21 to 2011-07-29) | 15 | +11.2% | -3.8% to +21.6% | 0 | 0 | -6.3% | 2 |
| latest print Q2 2011 (2011-08-02 to 2011-10-14) | 11 | +47.1% | +35.7% to +81.7% | 11 | 4 | +28.9% | 11 |
| latest print Q3 2011 (2011-10-21 to 2011-12-30) | 11 | +64.2% | +43.0% to +80.5% | 11 | 11 | +42.9% | 11 |

3y (52 dates with one): 16 of 52 cleared, 2 beat SPY; range +13.0% to +98.0%.

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2012-01-06 to 2012-07-13) | 9 | +65.0% | +55.9% to +77.4% | 9 | 9 | +44.5% | 3 |
| class FAIR, legacy tier WATCHLIST (2012-01-13 to 2012-11-16) | 29 | +38.8% | +24.5% to +69.5% | 24 | 11 | +28.9% | 25 |
| class RICH, legacy tier AVOID (2012-03-16 to 2012-12-28) | 14 | +28.3% | +14.3% to +32.7% | 2 | 0 | +22.1% | 12 |
| FY11E €3.275 (2012-01-06 to 2012-02-17) | 7 | +38.8% | +25.4% to +55.9% | 6 | 2 | +24.9% | 7 |
| FY12E €3.35 (2012-02-23 to 2012-12-28) | 45 | +35.8% | +14.3% to +77.4% | 29 | 18 | +28.7% | 33 |
| latest print Q3 2011 (2012-01-06 to 2012-02-17) | 7 | +38.8% | +25.4% to +55.9% | 6 | 2 | +24.9% | 7 |
| latest print Q4 2011 (2012-02-23 to 2012-04-13) | 8 | +37.6% | +21.8% to +47.7% | 6 | 3 | +21.5% | 8 |
| latest print Q1 2012 (2012-04-20 to 2012-07-27) | 15 | +64.3% | +46.4% to +77.4% | 15 | 15 | +44.2% | 7 |
| latest print Q2 2012 (2012-08-02 to 2012-10-19) | 12 | +32.7% | +23.4% to +41.3% | 6 | 0 | +28.7% | 11 |
| latest print Q3 2012 (2012-10-26 to 2012-12-28) | 10 | +28.3% | +14.3% to +35.5% | 2 | 0 | +20.8% | 7 |

3y (52 dates with one): 21 of 52 cleared, 14 beat SPY; range +3.5% to +78.0%.

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 52 | +17.1% | -15.3% to +39.8% | 5 | 1 | +9.5% | 47 |
| class FAIR, legacy tier WATCHLIST (2013-04-19 to 2013-04-19) | 1 | +38.0% | +38.0% to +38.0% | 1 | 0 | +23.6% | 1 |
| FY12E €3.35 (2013-01-04 to 2013-02-15) | 7 | +25.0% | +12.9% to +34.3% | 1 | 0 | +15.4% | 6 |
| FY13E €3.73 (2013-02-22 to 2013-12-31) | 46 | +16.0% | -15.3% to +39.8% | 5 | 1 | +7.9% | 42 |
| latest print Q3 2012 (2013-01-04 to 2013-02-15) | 7 | +25.0% | +12.9% to +34.3% | 1 | 0 | +15.4% | 6 |
| latest print Q4 2012 (2013-02-22 to 2013-04-19) | 9 | +33.1% | +26.1% to +39.8% | 5 | 1 | +14.5% | 5 |
| latest print Q1 2013 (2013-04-24 to 2013-07-26) | 14 | +20.2% | +16.0% to +25.5% | 0 | 0 | +12.9% | 14 |
| latest print Q2 2013 (2013-08-01 to 2013-10-18) | 12 | -5.1% | -15.3% to +10.7% | 0 | 0 | +4.6% | 12 |
| latest print Q3 2013 (2013-10-25 to 2013-12-31) | 11 | -3.3% | -9.8% to +2.2% | 0 | 0 | +2.0% | 11 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -6.3% to +20.8%.

Scenario landing after two years: 98 dates nearest BASE, 111 nearest BULL, none nearest BEAR or XBULL.

# SU 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 208 models were built, validated, firewalled, committed and pushed (retro/README.md, "SU 2014-2017"). The same limits hold: hypotheses only, never an input, no rule changed because of them.
Tables: `python3 retro/generators/su/findings_tables.py 2014,2015,2016,2017`. Returns are in euros and SPY's in dollars. The dates overlap heavily: they are about one plateau, one fall, one recovery and one more plateau, not 208 observations.

## What happened, in one paragraph

The share stood at €62.89 on 2014-01-10, moved between about €55 and €75 to the summer of 2015, fell to €46.03 (2016-02-12), was back above €74 in the autumn of 2017 and ended at €70.86. The models said RICH and AVOID on every date.

| RICH, AVOID | Dates | Median 2-yr return | Range | Beat SPY | Cleared 15%/yr | Call held |
|---|---:|---:|---|---:|---:|---:|
| to 2015-07-24 | 81 | +1.2% | -23.2% to +20.5% | 6 | 0 | 75 |
| 2015-07-30 to 2016-07-22 | 52 | +40.7% | +13.5% to +69.5% | 38 | 43 | 8 |
| 2016-07-29 to 2017-02-10 | 29 | +8.2% | -6.9% to +25.6% | 0 | 0 | 29 |
| 2017-02-17 to 2017-10-13 | 35 | +14.2% | +6.9% to +25.3% | 0 | 0 | 35 |
| from 2017-10-20 | 11 | +29.8% | +17.9% to +37.0% | 8 | 4 | 3 |
| every date | 208 | +13.6% | -23.2% to +69.5% | 52 | 47 | 150 |

## Observations (hypotheses)

1. **One class on 208 dates carries no timing.** RICH held on 150 of them, 72%, because the share trailed SPY for most of the period. It was wrong on the one stretch that mattered: 44 of the 52 dates from August 2015 to July 2016.
2. **The P/E percentile, which the class did not use there, ranked the returns.** The 19 dates below the median P/E returned a median of +45.8%, all cleared the hurdle and 17 beat SPY; the 69 between the 50th and 79th percentile +23.0%; the 120 at the 80th or above +5.4%, 11 of
   them ahead of SPY. The information was on the page. Four years and one trough supply it, so it is a hypothesis to test elsewhere.
3. **2009 as the bear rate blocked every other call.** A fall of 53% a year for two years puts BEAR at 12% to 20% of the price, so Ratio B never fell below 1.95 and the gap never closed. Without that year (offline run) 7 dates leave RICH, all between September 2015 and
   July 2016, the stretch where RICH was mostly wrong. That is 7 of its 52 dates, so the worst year is only part of the reason. Hypothesis: a frozen worst-year rule wears out as the year ages. Changing it here would be tuning.
4. **The other part is growth.** The growth factor compares the quarter's organic growth (-2% to +3%) with a median of 6.6% to 14.1% that includes acquisitions and currency, and stood near its floor throughout. For a company that has stopped buying, that comparison is unfair by construction.
5. **The adjusted EPS changed no class, though it changed the picture.** In February 2016 the price was 14.1x €3.73, or 21x €2.46. RICH either way; the adjusted figure said "ordinary multiple", which was the better description.
6. **The lowered objectives of July and October 2015 were again no signal to sell,** as in October 2011: the 23 dates that carry them to year-end returned +13.5% to +57.6%, 16 of them ahead of SPY.
7. **The raised objectives of 2017 were no signal to buy at a high multiple.** From July to mid-October 2017 the share returned +9.7% to +25.1% over two years, never ahead of SPY.
8. **No date landed nearest BEAR or XBULL:** 40 nearest BASE, 168 nearest BULL.

**What to take from it for a live SU model:** when one class stands for years, read what moves inside it. Here the P/E percentile and the direction of the objectives said more than RICH did: a price below its own median multiple after a lowered objective was the time to look, and
RICH at the 80th percentile or above meant "expect less than the index".

## Tables

### 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-24) | 51 | -8.0% | -23.2% to +20.5% | 0 | 4 | -11.1% | 47 |
| FY13E €3.73 (2014-01-10 to 2014-02-14) | 6 | -12.8% | -23.2% to -10.1% | 0 | 0 | +0.1% | 6 |
| FY14E €3.4 (2014-02-21 to 2014-12-24) | 45 | -2.8% | -22.4% to +20.5% | 0 | 4 | -12.8% | 41 |
| latest print Q3 2013 (2014-01-10 to 2014-02-14) | 6 | -12.8% | -23.2% to -10.1% | 0 | 0 | +0.1% | 6 |
| latest print Q4 2013 (2014-02-21 to 2014-04-17) | 9 | -10.7% | -14.8% to -2.8% | 0 | 0 | -8.9% | 9 |
| latest print Q1 2014 (2014-04-25 to 2014-07-25) | 14 | -11.9% | -22.4% to -7.1% | 0 | 0 | -18.6% | 14 |
| latest print Q2 2014 (2014-07-31 to 2014-10-24) | 13 | +3.5% | -1.3% to +20.5% | 0 | 2 | -12.8% | 11 |
| latest print Q3 2014 (2014-10-30 to 2014-12-24) | 9 | +7.2% | -0.4% to +16.3% | 0 | 2 | -9.0% | 7 |

3y (51 dates with one): 0 of 51 cleared, 1 beat SPY; range +4.3% to +44.9%.

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-30) | 53 | +13.6% | -6.1% to +57.6% | 16 | 18 | +1.8% | 34 |
| FY14E €3.4 (2015-01-02 to 2015-02-13) | 7 | +6.3% | +4.1% to +19.7% | 0 | 2 | -12.3% | 5 |
| FY15E €3.37 (2015-02-20 to 2015-12-30) | 46 | +16.1% | -6.1% to +57.6% | 16 | 16 | +4.2% | 29 |
| latest print Q3 2014 (2015-01-02 to 2015-02-13) | 7 | +6.3% | +4.1% to +19.7% | 0 | 2 | -12.3% | 5 |
| latest print Q4 2014 (2015-02-20 to 2015-04-17) | 9 | -3.2% | -6.1% to +3.8% | 0 | 0 | -16.6% | 9 |
| latest print Q1 2015 (2015-04-22 to 2015-07-24) | 14 | +11.5% | +3.3% to +16.7% | 0 | 0 | -2.2% | 14 |
| latest print Q2 2015 (2015-07-30 to 2015-10-23) | 13 | +36.2% | +13.5% to +57.6% | 8 | 7 | +21.0% | 5 |
| latest print Q3 2015 (2015-10-30 to 2015-12-30) | 10 | +39.5% | +27.8% to +46.5% | 8 | 9 | +24.2% | 1 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range +4.2% to +49.8%.

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +33.6% | -4.4% to +69.5% | 27 | 22 | +25.3% | 25 |
| FY15E €3.37 (2016-01-08 to 2016-02-12) | 6 | +62.3% | +49.0% to +69.5% | 6 | 6 | +42.4% | 0 |
| FY16E €3.73 (2016-02-18 to 2016-12-30) | 46 | +29.4% | -4.4% to +47.0% | 21 | 16 | +22.3% | 25 |
| latest print Q3 2015 (2016-01-08 to 2016-02-12) | 6 | +62.3% | +49.0% to +69.5% | 6 | 6 | +42.4% | 0 |
| latest print Q4 2015 (2016-02-18 to 2016-04-15) | 9 | +36.3% | +29.4% to +44.5% | 8 | 4 | +30.9% | 1 |
| latest print Q1 2016 (2016-04-22 to 2016-07-22) | 14 | +40.9% | +31.6% to +47.0% | 13 | 12 | +29.7% | 1 |
| latest print Q2 2016 (2016-07-29 to 2016-10-21) | 13 | +18.5% | +2.5% to +25.6% | 0 | 0 | +16.5% | 13 |
| latest print Q3 2016 (2016-10-28 to 2016-12-30) | 10 | +7.4% | -4.4% to +16.6% | 0 | 0 | +12.3% | 10 |

3y (52 dates with one): 6 of 52 cleared, 16 beat SPY; range +29.7% to +62.8%.

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +15.1% | -6.9% to +37.0% | 4 | 8 | +0.5% | 44 |
| FY16E €3.73 (2017-01-06 to 2017-02-10) | 6 | -3.7% | -6.9% to -1.1% | 0 | 0 | +1.6% | 6 |
| FY17E €3.77 (2017-02-17 to 2017-12-29) | 46 | +16.6% | +6.9% to +37.0% | 4 | 8 | -0.1% | 38 |
| latest print Q3 2016 (2017-01-06 to 2017-02-10) | 6 | -3.7% | -6.9% to -1.1% | 0 | 0 | +1.6% | 6 |
| latest print Q4 2016 (2017-02-17 to 2017-04-13) | 9 | +11.3% | +6.9% to +15.0% | 0 | 0 | +0.7% | 9 |
| latest print Q1 2017 (2017-04-21 to 2017-07-21) | 14 | +15.1% | +8.2% to +25.3% | 0 | 0 | -2.0% | 14 |
| latest print Q2 2017 (2017-07-28 to 2017-10-20) | 13 | +16.6% | +9.7% to +25.1% | 0 | 0 | -0.8% | 13 |
| latest print Q3 2017 (2017-10-27 to 2017-12-29) | 10 | +30.9% | +18.3% to +37.0% | 4 | 8 | +3.2% | 2 |

3y (52 dates with one): 28 of 52 cleared, 44 beat SPY; range +19.0% to +80.3%.

Scenario landing after two years: 40 dates nearest BASE, 168 nearest BULL, none nearest BEAR or XBULL.

# SU 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "SU 2018-2021"). The same limits hold: hypotheses only, never an input, no rule changed because of them.
Tables: `python3 retro/generators/su/findings_tables.py 2018,2019,2020,2021`. Returns are in euros and SPY's in dollars. The dates overlap heavily: they are about one fall, one long rise with a crash inside it, and one plateau after 2021, not 209 observations.

## What happened, in one paragraph

The share stood at €73.24 on 2018-01-05, fell to €58.06 (2018-12-21), passed €100 in February 2020, dropped to €69.72 (2020-03-20) and ended at €172.46. Two years later every date had gained, 204 of 209 had beaten SPY and 115 had cleared 15% a year. The models said RICH on 182 dates.

| Class | Dates | Median 2-yr return | Range | Beat SPY | Cleared 15%/yr | Call held |
|---|---:|---:|---|---:|---:|---:|
| RICH | 182 | +31.1% | +0.1% to +123.6% | 177 | 88 | 5 |
| FAIR | 14 | +87.2% | +79.3% to +118.0% | 14 | 14 | 0 |
| CHEAP | 13 | +91.8% | +84.5% to +124.0% | 13 | 13 | 13 |
| every date | 209 | +41.4% | +0.1% to +124.0% | 204 | 115 | 18 |

| Stretch | Dates | Median 2-yr return | Beat SPY | Cleared 15%/yr |
|---|---:|---:|---:|---:|
| 2018-01-05 to 2019-02-08 (2009 still in BEAR) | 58 | +51.1% | 58 | 40 |
| 2019-02-15 to 2019-08-30 | 29 | +87.1% | 29 | 29 |
| 2019-09-06 to 2020-03-06 | 27 | +82.6% | 27 | 27 |
| 2020-03-13 to 2020-04-03 | 4 | +108.9% | 4 | 4 |
| 2020-04-09 to 2020-12-31 | 39 | +25.9% | 34 | 15 |
| 2021 | 52 | +16.7% | 52 | 0 |

## Observations (hypotheses)

1. **RICH was wrong as a call and right as a ranking.** It held on 5 of 182 dates, because the share beat SPY almost throughout. But the 27 dates that were not RICH returned a median of +90.8% against +31.1%, and all of them cleared the hurdle. The order of the classes carried information; the word did not.
2. **All 13 CHEAP dates held,** in two episodes only: February to May 2019, when 2009 left the bear case, and the three crash dates of March and April 2020. Two episodes are two observations.
3. **The P/E percentile ranked the returns again,** as in 2014-2017. Below the median: 50 dates, median +89.5%, all cleared the hurdle. From the 50th to the 79th percentile: 47 dates, +52.4%, 37 cleared. At the 80th or above: 112 dates, +23.9%, 28 cleared. This time even the top group beat SPY on 107
   of 112 dates, so a high percentile meant "less", not "less than the index".
4. **The aged bear year cost the end of 2018.** Until 2019-02-08 the fall of 2009 set BEAR. The offline run without it turns 24 dates away from RICH, from August 2018 on, 14 of them to CHEAP, and those months returned 50% or more over two years. It is the hypothesis of the last range (a frozen worst-year
   rule wears out) with a second case. Changing the rule here would be tuning.
5. **After a crisis year the standing EPS overstated the multiple.** Through 2021 the price was set against 2020's €4.72 because the company guides no EPS. All 52 dates were RICH and AVOID; they beat SPY every time, yet none cleared 15% a year (+0.1% to +31.8%). RICH was a fair description of what was left, not of the
   share against the index.
6. **A price above the BULL scenario** (76 dates) returned a median of +19.7%, 3 cleared the hurdle and 74 beat SPY. Of the readings here it was the sharpest sign of a return below the hurdle.
7. **The suspension of March 2020 was no signal to sell.** The 18 dates that carry it returned +19.3% to +114.1%, 15 ahead of SPY, as after the lowered objectives of 2011 and 2015. RICH came back beside it (2020-03-27, then from 2020-04-09) because the price rose, not because of the words.
8. **Raised objectives came with every kind of return:** July 2018 and July 2019 before +50% to +118%, July 2021 before +4% to +19%. The multiple told them apart, the direction of the objective didn't.
9. **The scenarios were too low:** 131 dates landed nearest XBULL, 76 nearest BULL, 2 nearest BASE, none nearest BEAR.

**What to take from it for a live SU model:** read the P/E percentile before the class. Under its own median multiple the share was worth buying on every date of this range, objective or no objective; at the 80th percentile and above BULL it still kept up with the index, but not with a 15% hurdle.
For a position that meant hold or trim, not short. Four years of one rising multiple supply this, so test it on other tickers first.

## Tables

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 51 | +47.5% | +3.7% to +111.6% | 33 | 51 | +18.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2018-12-21 to 2018-12-21) | 1 | +107.7% | +107.7% to +107.7% | 1 | 1 | +67.9% | 0 |
| FY17E €3.77 (2018-01-05 to 2018-02-09) | 6 | +31.3% | +29.2% to +44.5% | 2 | 6 | +3.7% | 0 |
| FY18E €4.26 (2018-02-16 to 2018-12-28) | 46 | +51.9% | +3.7% to +111.6% | 32 | 46 | +24.4% | 0 |
| latest print Q3 2017 (2018-01-05 to 2018-02-09) | 6 | +31.3% | +29.2% to +44.5% | 2 | 6 | +3.7% | 0 |
| latest print Q4 2017 (2018-02-16 to 2018-04-13) | 9 | +21.8% | +3.7% to +47.5% | 3 | 9 | +14.5% | 0 |
| latest print Q1 2018 (2018-04-20 to 2018-07-20) | 14 | +28.4% | +10.8% to +51.9% | 6 | 14 | +11.7% | 0 |
| latest print Q2 2018 (2018-07-27 to 2018-10-19) | 13 | +60.0% | +50.4% to +87.7% | 13 | 13 | +29.4% | 0 |
| latest print Q3 2018 (2018-10-26 to 2018-12-28) | 10 | +94.4% | +73.8% to +111.6% | 10 | 10 | +52.8% | 0 |

3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +71.5% to +204.6%.

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 18 | +92.1% | +73.8% to +123.6% | 18 | 18 | +57.0% | 0 |
| class CHEAP, legacy tier BUY (2019-02-15 to 2019-03-29) | 7 | +88.4% | +84.5% to +96.1% | 7 | 7 | +49.6% | 7 |
| class CHEAP, legacy tier ACCUMULATE (2019-04-05 to 2019-05-31) | 3 | +90.8% | +87.1% to +91.8% | 3 | 3 | +57.6% | 3 |
| class FAIR, legacy tier ACCUMULATE (2019-04-12 to 2019-08-23) | 10 | +87.9% | +80.2% to +118.0% | 10 | 10 | +58.3% | 0 |
| class RICH, legacy tier WATCHLIST (2019-04-18 to 2019-10-11) | 11 | +84.9% | +76.7% to +107.1% | 11 | 11 | +55.2% | 0 |
| class FAIR, legacy tier WATCHLIST (2019-04-26 to 2019-08-30) | 3 | +85.3% | +79.3% to +107.3% | 3 | 3 | +57.5% | 0 |
| FY18E €4.26 (2019-01-04 to 2019-02-08) | 6 | +111.8% | +104.1% to +123.6% | 6 | 6 | +64.6% | 0 |
| FY19E €4.62 (2019-02-15 to 2019-12-27) | 46 | +86.4% | +73.8% to +118.0% | 46 | 46 | +55.1% | 10 |
| latest print Q3 2018 (2019-01-04 to 2019-02-08) | 6 | +111.8% | +104.1% to +123.6% | 6 | 6 | +64.6% | 0 |
| latest print Q4 2018 (2019-02-15 to 2019-04-12) | 9 | +87.9% | +84.5% to +96.1% | 9 | 9 | +49.2% | 8 |
| latest print Q1 2019 (2019-04-18 to 2019-07-19) | 14 | +84.9% | +76.7% to +91.8% | 14 | 14 | +55.2% | 2 |
| latest print Q2 2019 (2019-07-26 to 2019-10-18) | 13 | +93.3% | +78.1% to +118.0% | 13 | 13 | +63.5% | 0 |
| latest print Q3 2019 (2019-10-25 to 2019-12-27) | 10 | +83.8% | +73.8% to +93.6% | 10 | 10 | +52.4% | 0 |

3y (52 dates with one): 50 of 52 cleared, 52 beat SPY; range +50.2% to +209.8%.

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 42 | +26.7% | +14.4% to +94.2% | 18 | 37 | +40.2% | 5 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-04-03) | 3 | +114.1% | +103.7% to +124.0% | 3 | 3 | +101.7% | 3 |
| class RICH, legacy tier ACCUMULATE (2020-03-27 to 2020-05-15) | 2 | +90.0% | +69.0% to +90.0% | 2 | 2 | +87.9% | 0 |
| class RICH, legacy tier WATCHLIST (2020-04-09 to 2020-05-22) | 6 | +76.7% | +55.5% to +87.7% | 6 | 6 | +82.7% | 0 |
| FY19E €4.62 (2020-01-03 to 2020-02-14) | 7 | +68.7% | +51.8% to +94.2% | 7 | 7 | +51.1% | 0 |
| FY20E €5.32 (2020-02-21 to 2020-12-31) | 46 | +30.2% | +14.4% to +124.0% | 22 | 41 | +43.4% | 8 |
| latest print Q3 2019 (2020-01-03 to 2020-02-14) | 7 | +68.7% | +51.8% to +94.2% | 7 | 7 | +51.1% | 0 |
| latest print Q4 2019 (2020-02-21 to 2020-04-17) | 9 | +87.7% | +42.3% to +124.0% | 9 | 9 | +82.7% | 3 |
| latest print Q1 2020 (2020-04-24 to 2020-07-24) | 14 | +41.6% | +19.3% to +83.9% | 9 | 11 | +61.0% | 3 |
| latest print Q2 2020 (2020-07-30 to 2020-10-16) | 12 | +23.4% | +14.4% to +40.1% | 4 | 10 | +36.6% | 2 |
| latest print Q3 2020 (2020-10-23 to 2020-12-31) | 11 | +22.6% | +15.1% to +30.2% | 0 | 11 | +17.2% | 0 |

3y (53 dates with one): 45 of 53 cleared, 53 beat SPY; range +36.6% to +122.8%.

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | +18.1% | +0.1% to +31.8% | 0 | 52 | +2.4% | 0 |
| FY20E €5.32 (2021-01-08 to 2021-02-05) | 5 | +23.7% | +15.3% to +28.7% | 0 | 5 | +6.5% | 0 |
| FY21E €4.72 (2021-02-12 to 2021-12-31) | 47 | +14.8% | +0.1% to +31.8% | 0 | 47 | +1.8% | 0 |
| latest print Q3 2020 (2021-01-08 to 2021-02-05) | 5 | +23.7% | +15.3% to +28.7% | 0 | 5 | +6.5% | 0 |
| latest print Q4 2020 (2021-02-12 to 2021-04-23) | 11 | +20.6% | +9.4% to +30.9% | 0 | 11 | +3.3% | 0 |
| latest print Q1 2021 (2021-04-28 to 2021-07-23) | 13 | +25.4% | +18.9% to +31.8% | 0 | 13 | +4.7% | 0 |
| latest print Q2 2021 (2021-07-30 to 2021-10-22) | 13 | +6.9% | +4.0% to +19.0% | 0 | 13 | -1.8% | 0 |
| latest print Q3 2021 (2021-10-28 to 2021-12-31) | 10 | +8.9% | +0.1% to +13.7% | 0 | 10 | -3.8% | 0 |

3y (52 dates with one): 43 of 52 cleared, 52 beat SPY; range +43.0% to +85.5%.

# SU 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 259 models were built, validated, firewalled, committed and pushed (retro/README.md, "SU 2022-2026"). The same limits hold: hypotheses only, never an input, no rule changed because of them.
Tables: `python3 retro/generators/su/findings_tables.py 2022,2023,2024`. Returns are in euros, dividends in, and SPY's in dollars. 155 dates (to 2024-12-20) have a full two-year window, 52 more (to 2025-12-19) only one year, the last 52 none. The dates overlap heavily: they are about one fall,
one long rise and one plateau, not 259 observations.

## What happened, in one paragraph

On weekly closes the share stood at €169.40 on 2022-01-07, fell to €111.26 (2022-07-01), passed €180 in December 2023 and €270 in January 2025, dropped below €190 in April 2025, reached €306.40 (2026-08-14) and ended at €230.80 (2026-12-18). The models said RICH on 248 of 259 dates. Two years later 143 of the 150 scored RICH
dates had gained and 109 had cleared 15% a year; half of them beat SPY.

| Class | Dates scored | Median 2-yr return | Range | Beat SPY | Cleared 15%/yr | Call held |
|---|---:|---:|---|---:|---:|---:|
| RICH | 150 | +41.8% | -6.2% to +107.7% | 75 | 109 | 37 |
| FAIR | 5 | +86.0% | +67.1% to +114.2% | 5 | 5 | 1 |
| every date | 155 | +41.9% | -6.2% to +114.2% | 80 | 114 | 38 |

| P/E percentile on the date | Dates | Median 2-yr return | Beat SPY | Cleared 15%/yr |
|---|---:|---:|---:|---:|
| 50th to 79th | 15 | +100.3% | 15 | 15 |
| 80th to 94th | 75 | +54.0% | 55 | 75 |
| 95th or above | 65 | +27.3% | 10 | 24 |

## Observations (hypotheses)

1. **RICH failed as a call in 2022 and 2023 and held in 2024.** It held on none of the 99 RICH dates of 2022 and 2023, and on 37 of 51 in 2024. Nothing in the class told the two apart: the same label stood before +105% and before -6%.
2. **The P/E percentile ranked the returns for the third range running,** with no date below the median to test the low end. The top five percent lagged SPY (10 of 65 ahead).
3. **A price above the BULL scenario** (60 scored dates) returned a median of +26.5%, 20 cleared the hurdle and 16 beat SPY; the other 95 returned +62.0%, 94 cleared and 64 beat it. In 2018-2021 the same reading still beat SPY 74 times in 76.
4. **The two FAIR episodes were the lows** (July and September 2022, October 2023). All five dates cleared the hurdle and beat SPY. Two episodes are two observations. The third one, from November 2026, is not scored.
5. **The adjusted EPS made little difference.** On reported EPS 15 classes move, on a five-year P/E window 62.
6. **The exit from Russia, the French case and the change of chief executive left no mark the class could use.** The dates with the pending Russian sale returned +58% to +114%. They fall in the low of 2022, so the return belongs to the entry price.
7. **Raised objectives again came with every kind of return:** July 2022 before +58% to +114%, April 2023 before +37% to +50%, July 2023 before +38% to +81%, July 2024 before -1% to +48%. The multiple told them apart.
8. **The scenarios were too low:** 137 dates landed nearest XBULL and 18 nearest BULL, none lower. BULL is the CAGR of a decade with two weak stretches (2012-2016, 2020) at the 75th percentile multiple, while both EPS and multiple rose faster.
9. **Not yet scored:** the 52 RICH dates from 2024-12-27 to 2025-12-19 returned a median of +17.5% in one year (-12.9% to +45.7%), 17 ahead of SPY.

**What to take from it for a live SU model:** the class says little here, the percentile more. In these years the 80th to 94th percentile was still worth holding, while at the 95th or above, or above the BULL price, the share mostly fell behind the index. On 2026-12-18 it stands at the 80th percentile, FAIR and
WATCHLIST, below the BULL price: by this range's record a holding zone, not a bargain. That record comes from one rising multiple in one share, so test it elsewhere before leaning on it.

## Tables

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 48 | +77.8% | +5.8% to +105.4% | 44 | 48 | +43.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2022-07-01 to 2022-09-23) | 2 | +114.2% | +108.5% to +114.2% | 2 | 2 | +74.6% | 0 |
| class RICH, legacy tier WATCHLIST (2022-09-30 to 2022-10-07) | 2 | +107.7% | +104.5% to +107.7% | 2 | 2 | +72.2% | 0 |
| FY21E €4.72 (2022-01-07 to 2022-02-11) | 6 | +28.2% | +5.8% to +37.9% | 2 | 6 | +8.0% | 0 |
| FY22E €6.13 (2022-02-18 to 2022-12-30) | 46 | +84.2% | +39.7% to +114.2% | 46 | 46 | +50.1% | 0 |
| latest print Q3 2021 (2022-01-07 to 2022-02-11) | 6 | +28.2% | +5.8% to +37.9% | 2 | 6 | +8.0% | 0 |
| latest print Q4 2021 (2022-02-18 to 2022-04-22) | 10 | +51.5% | +39.7% to +68.5% | 10 | 10 | +16.7% | 0 |
| latest print Q1 2022 (2022-04-28 to 2022-07-22) | 13 | +88.4% | +62.0% to +108.5% | 13 | 13 | +46.4% | 0 |
| latest print Q2 2022 (2022-07-29 to 2022-10-21) | 13 | +93.4% | +57.7% to +114.2% | 13 | 13 | +61.8% | 0 |
| latest print Q3 2022 (2022-10-28 to 2022-12-30) | 10 | +84.2% | +73.1% to +93.4% | 10 | 10 | +59.8% | 0 |

3y (52 dates with one): 48 of 52 cleared, 47 beat SPY; range +38.8% to +116.0%.

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 43 | +42.0% | +34.1% to +86.3% | 43 | 22 | +46.4% | 0 |
| class RICH, legacy tier WATCHLIST (2023-08-18 to 2023-10-13) | 6 | +54.0% | +41.0% to +66.1% | 6 | 2 | +49.6% | 0 |
| class FAIR, legacy tier ACCUMULATE (2023-10-20 to 2023-10-27) | 2 | +86.0% | +80.7% to +86.0% | 2 | 2 | +63.2% | 0 |
| class FAIR, legacy tier WATCHLIST (2023-11-03 to 2023-11-03) | 1 | +67.1% | +67.1% to +67.1% | 1 | 1 | +53.4% | 1 |
| FY22E €6.13 (2023-01-06 to 2023-02-10) | 6 | +71.6% | +57.8% to +86.3% | 6 | 6 | +53.4% | 0 |
| FY23E €7.11 (2023-02-17 to 2023-12-29) | 46 | +42.4% | +34.1% to +86.0% | 46 | 21 | +46.5% | 1 |
| latest print Q3 2022 (2023-01-06 to 2023-02-10) | 6 | +71.6% | +57.8% to +86.3% | 6 | 6 | +53.4% | 0 |
| latest print Q4 2022 (2023-02-17 to 2023-04-21) | 10 | +52.6% | +37.5% to +67.7% | 10 | 9 | +54.0% | 0 |
| latest print Q1 2023 (2023-04-28 to 2023-07-21) | 13 | +40.7% | +37.1% to +49.6% | 13 | 5 | +41.6% | 0 |
| latest print Q2 2023 (2023-07-28 to 2023-10-20) | 13 | +50.2% | +38.2% to +80.7% | 13 | 5 | +46.8% | 0 |
| latest print Q3 2023 (2023-10-27 to 2023-12-29) | 10 | +40.0% | +34.1% to +86.0% | 10 | 2 | +38.8% | 1 |

3y (51 dates with one): 45 of 52 cleared, 24 beat SPY; range +29.4% to +99.2%.

### 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 51 | +25.5% | -6.2% to +48.2% | 14 | 1 | +9.3% | 37 |
| FY23E €7.11 (2024-01-05 to 2024-02-09) | 6 | +34.8% | +30.9% to +43.5% | 5 | 0 | +28.7% | 1 |
| FY24E €7.26 (2024-02-16 to 2024-12-20) | 45 | +22.2% | -6.2% to +48.2% | 9 | 1 | +8.9% | 36 |
| latest print Q3 2023 (2024-01-05 to 2024-02-09) | 6 | +34.8% | +30.9% to +43.5% | 5 | 0 | +28.7% | 1 |
| latest print Q4 2023 (2024-02-16 to 2024-04-19) | 10 | +27.3% | +12.2% to +37.3% | 2 | 0 | +10.4% | 8 |
| latest print Q1 2024 (2024-04-26 to 2024-07-26) | 14 | +23.6% | +17.8% to +31.3% | 0 | 0 | +7.9% | 14 |
| latest print Q2 2024 (2024-08-01 to 2024-10-25) | 13 | +32.5% | -1.2% to +48.2% | 7 | 1 | +11.3% | 6 |
| latest print Q3 2024 (2024-10-31 to 2024-12-20) | 8 | -1.7% | -6.2% to +3.8% | 0 | 0 | +8.2% | 8 |

3y: none yet.

# SU across 2008-2026 (HINDSIGHT)

Computed on 2026-12-24 by `python3 retro/tools/all_years_summary.py SU` from the archived models and outcomes of all five ranges; nothing was rebuilt. Labels and hypotheses, **never inputs**. 990 dates, none refused; 886 have a full two-year window (to 2024-12-20). "The same call on every date"
is the share of all scored dates on which that label would have been right: a label adds information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. Returns are in euros and SPY's in dollars. The dates overlap heavily: they span about
eight to nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 109 | 107 (98%) | 62% | +84.5% | +45.7 | 97% |
| FAIR | 90 | 44 (49%) | 47% | +43.0% | -0.7 | 48% |
| RICH | 687 | 309 (45%) | 38% | +24.4% | -1.0 | 48% |
| All | 886 | 460 (52%) |  | +28.9% | +3.8 | 54% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 41.69-85.84 | 52/0/0 | +30.1% | +42.1 | 22 | 52 of 52 |
| 2009 | 41.72-81.78 | 30/0/23 | +111.7% | +57.8 | 37 | 39 of 53 |
| 2010 | 72.25-116.60 | 0/0/52 | +14.4% | -12.8 | 5 | 43 of 52 |
| 2011 | 36.08-123.20 | 14/32/6 | +13.9% | -13.7 | 22 | 32 of 52 |
| 2012 | 41.81-55.52 | 0/38/14 | +36.2% | -4.0 | 35 | 40 of 52 |
| 2013 | 53.15-64.64 | 0/1/52 | +17.1% | -16.6 | 6 | 48 of 53 |
| 2014 | 55.37-71.00 | 0/0/51 | -8.0% | -20.4 | 0 | 47 of 51 |
| 2015 | 49.37-74.18 | 0/0/53 | +13.6% | -6.7 | 16 | 34 of 53 |
| 2016 | 46.03-66.11 | 0/0/52 | +33.1% | -3.9 | 27 | 25 of 52 |
| 2017 | 64.03-74.94 | 0/0/52 | +15.1% | -7.6 | 4 | 44 of 52 |
| 2018 | 58.06-77.64 | 0/1/51 | +47.5% | +28.9 | 34 | 0 of 52 |
| 2019 | 58.90-92.50 | 10/13/29 | +87.5% | +39.8 | 52 | 10 of 52 |
| 2020 | 69.72-120.55 | 3/0/50 | +35.3% | +9.3 | 29 | 8 of 53 |
| 2021 | 120.95-172.46 | 0/0/52 | +16.7% | +13.2 | 0 | 0 of 52 |
| 2022 | 111.26-169.40 | 0/2/50 | +79.3% | +34.3 | 48 | 0 of 52 |
| 2023 | 141.44-181.78 | 0/3/49 | +46.0% | +0.5 | 52 | 1 of 52 |
| 2024 | 173.10-251.70 | 0/0/51 | +25.5% | -12.9 | 14 | 37 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 128 | +49.0% | +42.0 | 92% |
| tier ACCUMULATE | 41 | +69.4% | +18.0 | 83% |
| tier WATCHLIST | 84 | +42.4% | -1.1 | 46% |
| tier AVOID | 633 | +22.6% | -2.5 | 45% |
| price below the EPP floor | 115 | +43.6% | +41.8 | 91% |
| price above the EPP floor | 771 | +26.8% | -0.7 | 48% |
| CHEAP on the highest EPS of the history | 95 | +91.1% | +49.8 | 100% |
| CHEAP on a lower EPS | 14 | +64.6% | +15.9 | 79% |
| label holds in every robustness variant | 607 | +20.2% | +3.3 | 53% |
| label changes in some variant | 279 | +44.6% | +5.4 | 56% |

| P/E percentile on the date | dates | median 2y return | beat SPY | cleared 15%/yr | lost money |
|---|---:|---:|---:|---:|---:|
| below the 20th | 131 | +52.1% | 120 | 84 | 0 |
| 20th to 49th | 93 | +69.0% | 82 | 91 | 0 |
| 50th to 79th | 222 | +28.4% | 90 | 97 | 8 |
| 80th to 94th | 224 | +19.3% | 85 | 89 | 33 |
| 95th or above | 216 | +18.2% | 100 | 42 | 40 |
| price above the BULL scenario | 209 | +16.2% | 94 | 24 | 40 |

- **CHEAP added information, FAIR hardly any, RICH some.** CHEAP was right on 98% of its dates against 62% for calling every date CHEAP, FAIR on 49% against 47%, RICH on 45% against 38%. CHEAP came in few episodes: 2008-2009 (82 dates), 2011 (14), 2019 (10) and March to April 2020 (3).
- **RICH hung on the period.** In 2009-2017 76 of 355 RICH dates beat SPY, in 2018-2023 251 of 281, in 2024 one of 51. The label did not see the re-rating that began in 2018 coming, nor could it: it reads the share's own past multiple.
- **Below its own median multiple the share never lost money over two years** (224 dates, 202 ahead of SPY). Above the median 81 of 662 dates did, and 275 beat SPY.
- **Ratio B ranked the returns best and never the wrong way within a year** (Spearman -0.52; right sign in 16 years, flat in 2021). Then the EPP gap (-0.46), the P/E percentile (-0.44) and the adjusted gap (+0.35). The entry price (-0.14) and the proxy composite (+0.14) say little across the years;
  the composite has the wrong sign in as many years (8) as the right one.
- **Above the BULL price is the clearest warning:** 24 of 209 dates cleared 15% a year, against 379 of 677 elsewhere. It did not mean falling behind SPY (94 of 209 beat it).
- **Below the EPP floor 105 of 115 dates beat SPY,** above it 372 of 771. All but 11 of the 115 are in 2008 and 2009: a crisis reading.
- **The tiers rank by the index at both ends:** BUY beat SPY on 92% of its dates and AVOID on 45%. By median return ACCUMULATE comes first, on 41 dates.
- **The kind** is CYCLICAL throughout.
- **Not scored yet:** 52 RICH dates from 2024-12-27 to 2025-12-19 returned a median of +17.5% in one year and 17 beat SPY. The last date, 2026-12-18, is FAIR and WATCHLIST at €230.80.
- **Hypotheses, to test elsewhere and never to fold into SU's method:** (1) the P/E percentile below 50 and Ratio B are worth more than the class word; (2) a frozen worst-year and ten-year window lag a lasting re-rating by years, so RICH should read "expect less than 15% a year", not "expect
  to lag the index"; (3) a price above BULL is a reason to stop adding.

**What can be used from this for the live view of SU:** buy decisions were safe below the share's own ten-year median multiple (21.0x the last full year's EPS on 2026-12-18, or about €180 on €8.59); above BULL adding did not pay; between the two, where the last date stands at 26.9x, results were mixed. One share, one long
re-rating: check it against the other tickers before relying on it.
