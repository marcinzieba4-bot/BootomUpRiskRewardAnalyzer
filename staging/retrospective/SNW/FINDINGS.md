# SNW 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "SNW"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/SNW.json`, `retro/build_snw.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/snw/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in;
"call held" is `call_check_2y`). The benchmark is SPY in dollars, as for BMW and IBE, so the excess returns mix the euro-dollar rate
into the comparison (an open question for the owner; nothing here adjusts for it). `SERIES.md` prints "$" before euro prices (the
shared table's fixed sign). Weekly dates overlap heavily: 105 dates are far fewer independent observations.

## What happened, in one paragraph

The share fell from €65.47 (2008-01-11) to the high €30s and low €40s in October 2008 to mid-2009, and ended 2009 at €55.06. The models
said CHEAP on all 105 dates. Over two years, dividends in, the 52 dates of 2008 returned -7.8% to +41.2% (median +15.0%) and the 53 of
2009 +2.5% to +46.5%. The call check held on 54 of 105: 41 of 52 in 2008 and 13 of 53 in 2009. Only 15 dates cleared the 15%/yr hurdle
(2 in 2008, 13 in 2009); 40 beat SPY, all in 2008, and none in 2009.

## Observations (hypotheses)

1. **The calls that held in 2008 held mostly by falling less than SPY.** 40 of the 52 dates beat SPY but only 2 cleared the hurdle. A
   "CHEAP" that beats a falling index and still earns about 7% a year is a weaker result than the hit count suggests.
2. **The 2009 calls paid only near the lows.** All 13 that held are dates between the Q4 2008 print and July 2009; from the Q2 2009 print
   on, none did (+2.5% to +25.8%). The class did not separate them, because it was CHEAP throughout.
3. **A median built on acquisition-depressed EPS keeps a stock cheap.** 2005's €1.68 puts multiples of 33-45x in every window. Before any
   outcome, taking 2005 (with 2004) out moved 24 classes to RICH or FAIR. Hypothesis: where a large acquisition's charges sit in an early
   year, the own-history multiple overstates what is normal. Test it elsewhere; the frozen rule stays.
4. **The scenarios sat too high.** At two years 60 dates landed nearest BASE and 45 nearest BEAR, none nearest BULL or XBULL, though BASE
   already assumed falling EPS (the Aventis share issue read as a negative buyback).
5. **The legacy tier's only move, to ACCUMULATE on the last 3 dates, came before weak returns** (+6.6% to +12.0%). Three adjacent
   weeks are no evidence.
6. The adjusted-EPS basis would have changed no class here, so this range says nothing about which EPS basis works better.

## Tables

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-24) | 52 | +15.0% | -7.8% to +41.2% | 2 | 40 | +6.7% | 41 |
| FY07E €2.95 (2008-01-04 to 2008-02-08) | 6 | +4.4% | -7.8% to +10.8% | 0 | 6 | -14.8% | 6 |
| FY08E €3.91 (2008-02-13 to 2008-02-29) | 3 | +13.1% | +7.0% to +18.9% | 0 | 3 | -7.2% | 3 |
| FY08E €3.89 (2008-03-07 to 2008-12-24) | 43 | +17.7% | -1.1% to +41.2% | 2 | 31 | +7.8% | 32 |
| latest print Q3 2007 (2008-01-04 to 2008-02-08) | 6 | +4.4% | -7.8% to +10.8% | 0 | 6 | -14.8% | 6 |
| latest print Q4 2007 (2008-02-13 to 2008-04-25) | 11 | +20.3% | +7.0% to +31.7% | 0 | 11 | +2.0% | 11 |
| latest print Q1 2008 (2008-05-02 to 2008-07-25) | 13 | +15.0% | +6.2% to +30.7% | 0 | 13 | +12.4% | 13 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | +7.9% | -1.1% to +41.2% | 1 | 10 | +7.8% | 10 |
| latest print Q3 2008 (2008-10-31 to 2008-12-24) | 9 | +21.1% | +10.8% to +40.7% | 1 | 0 | +14.8% | 1 |

3y (52 dates with one): 0 of 52 cleared, 38 beat SPY; range -14.3% to +50.7%

1y range -24.5 41.1 excess 2y -33.5 42.2

drawdown -43.0 -22.7

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-11) | 50 | +18.3% | +2.5% to +46.5% | 13 | 0 | +8.3% | 13 |
| class CHEAP, legacy tier ACCUMULATE (2009-12-18 to 2009-12-31) | 3 | +8.8% | +6.6% to +12.0% | 0 | 0 | -7.0% | 0 |
| FY08E €3.89 (2009-01-02 to 2009-02-06) | 6 | +16.9% | +14.0% to +23.1% | 0 | 0 | +8.3% | 0 |
| FY09E €2.94 (2009-02-12 to 2009-12-31) | 47 | +18.1% | +2.5% to +46.5% | 13 | 0 | +8.0% | 13 |
| latest print Q3 2008 (2009-01-02 to 2009-02-06) | 6 | +16.9% | +14.0% to +23.1% | 0 | 0 | +8.3% | 0 |
| latest print Q4 2008 (2009-02-12 to 2009-04-24) | 11 | +32.6% | +17.0% to +40.9% | 7 | 0 | +19.0% | 7 |
| latest print Q1 2009 (2009-04-30 to 2009-07-24) | 13 | +31.1% | +18.1% to +46.5% | 6 | 0 | +11.4% | 6 |
| latest print Q2 2009 (2009-07-30 to 2009-10-23) | 13 | +9.7% | +2.5% to +25.8% | 0 | 0 | +5.3% | 0 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +8.8% | +3.8% to +15.0% | 0 | 0 | -0.8% | 0 |

3y (53 dates with one): 20 of 53 cleared, 27 beat SPY; range +28.9% to +65.4%
