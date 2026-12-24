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
