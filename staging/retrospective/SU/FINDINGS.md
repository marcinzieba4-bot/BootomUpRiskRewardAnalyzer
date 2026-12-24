# SU 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "SU"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/SU.json`, `retro/build_su.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/su/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in; "call
held" is `call_check_2y`). The benchmark is SPY in dollars, so the excess returns mix in the euro-dollar rate. `SERIES.md` prints "$" before
euro prices (the shared table's fixed sign). Weekly dates overlap heavily: 105 dates are about one fall and one recovery, not 105 observations.

## What happened, in one paragraph

The share fell from €85.84 (2008-01-04) to €41.69 (2008-11-21) and ended 2009 at €81.78. The models said CHEAP on every date to 2009-07-24, RICH on
every date from 2009-07-31, and BUY on all 105.

| Class | Dates | Median 2-yr return | Range | Beat SPY | Cleared 15%/yr | Call held |
|---|---:|---:|---|---:|---:|---:|
| CHEAP | 82 | +91.0% | +3.9% to +184.3% | 82 | 52 | 82 |
| RICH | 23 | +20.4% | +4.6% to +66.9% | 14 | 7 | 9 |
| every date | 105 | +41.2% | +3.9% to +184.3% | 96 | 59 | 91 |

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
6. **Class and tier disagreed on all 23 RICH dates.** They returned a median of +20.4%, against +91.0% for the dates where the two agreed.
7. **The missing April 2008 release did not matter** (no class moves), nor did the accounting seam of 2004.

## Tables

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-24) | 52 | +30.3% | +3.9% to +179.5% | 22 | 52 | +8.9% | 52 |
| FY07E €5.9 (2008-01-04 to 2008-02-15) | 7 | +8.3% | +3.9% to +14.9% | 0 | 7 | -20.3% | 7 |
| FY08E €6.78 (2008-02-21 to 2008-03-14) | 4 | +15.6% | +12.1% to +18.2% | 0 | 4 | -15.1% | 4 |
| FY08E €6.7 (2008-03-20 to 2008-12-24) | 41 | +33.7% | +4.9% to +179.5% | 22 | 41 | +15.8% | 41 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | +7.3% | +3.9% to +10.5% | 0 | 3 | -24.9% | 3 |
| latest print Q4 2007 (2008-01-23 to 2008-05-09) | 16 | +13.0% | +3.9% to +18.2% | 0 | 16 | -14.9% | 16 |
| latest print Q1 2008 (2008-05-13 to 2008-07-25) | 11 | +30.3% | +4.9% to +48.2% | 3 | 11 | +1.0% | 11 |
| latest print Q2 2008 (2008-08-01 to 2008-10-17) | 12 | +44.2% | +28.6% to +137.6% | 9 | 12 | +23.8% | 12 |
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

3y (2008): 38 of 52 cleared, 52 beat SPY; range +30.1% to +119.8%. 3y (2009): 41 of 53 cleared, 53 beat SPY; range +41.3% to +153.9%.

Scenario landing after two years: 92 dates nearest BASE, 13 nearest BULL, none nearest BEAR or XBULL.
