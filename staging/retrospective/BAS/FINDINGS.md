# BAS 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "BAS"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/BAS.json`, `retro/build_bas.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/bas/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in;
"call held" is `call_check_2y`). The benchmark is SPY in dollars, so the excess returns mix the euro-dollar rate into the comparison (the
open BMW question). `SERIES.md` prints "$" before euro prices. Weekly dates overlap heavily: 105 dates are far fewer independent observations.

## What happened, in one paragraph

On the split basis the share fell from €51.09 (2008-01-04) to a €20.74 weekly close on 2009-03-06 and ended 2009 at €43.46. Over two years, dividends
in, the 52 dates of 2008 returned -5.0% to +181.6% and the 53 of 2009 +26.0% to +209.8%. All 105 dates beat SPY; 65 cleared the 15%/yr hurdle
(15 in 2008, 50 in 2009). The call check held on 81 of 105: every one of the 80 CHEAP dates, one of the 6 FAIR, and none of the 19 RICH.

## Observations (hypotheses)

1. **CHEAP held on 80 of 80, but the first eight months earned little.** Dates to 2008-09-12 beat SPY without clearing the hurdle, and the worst drawdown was
   62%. The call was right against the index and early by most of a year.
2. **Every RICH call was wrong.** The 19 RICH dates returned +29.3% to +126.5% over two years. They rest on BASE, which carried the trough quarters'
   sales decline forward (EPS -17% to -23% a year for two years) from an EPS that had already fallen (2008's €3.13).
   Hypothesis: for a cyclical, extrapolating the latest quarter's year-on-year sales change flips the class just as the comparison base is about to ease. Test it on other cyclicals.
3. **The legacy tier disagreed and did better there.** It said BUY on 15 of the 19 RICH dates, and all 15 cleared the hurdle. Ratio B rests on BULL and BEAR, which the
   trough quarter does not move.
4. **The adjusted EPS would have looked better, for a reason that proves nothing.** At €3.85 for 2008, 23 of the 25 RICH and FAIR dates turn CHEAP. That call was
   made on the existing rule before any outcome, and it stays.
5. **One cycle.** The whole range is one fall and one recovery; the last date's strong outcome is the same recovery as the first.

## Tables

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier WATCHLIST (2008-01-04 to 2008-01-11) | 2 | -4.6% | -5.0% to -4.6% | 0 | 2 | -35.8% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-18 to 2008-02-15) | 3 | +3.1% | +0.5% to +3.8% | 0 | 3 | -24.7% | 3 |
| class CHEAP, legacy tier BUY (2008-01-25 to 2008-12-23) | 47 | +17.0% | -3.5% to +181.6% | 15 | 47 | -0.3% | 47 |
| FY07E €6.37 (2008-01-04 to 2008-02-15) | 7 | +3.1% | -5.0% to +4.6% | 0 | 7 | -24.7% | 7 |
| FY08E €8.32 (2008-02-22 to 2008-06-20) | 18 | +8.1% | -3.5% to +15.8% | 0 | 18 | -16.8% | 18 |
| FY08E €4.16 (2008-06-27 to 2008-12-23) | 27 | +44.6% | +12.5% to +181.6% | 15 | 27 | +22.6% | 27 |
| latest print Q3 2007 (2008-01-04 to 2008-02-15) | 7 | +3.1% | -5.0% to +4.6% | 0 | 7 | -24.7% | 7 |
| latest print Q4 2007 (2008-02-22 to 2008-04-18) | 9 | +14.3% | +6.7% to +15.8% | 0 | 9 | -17.3% | 9 |
| latest print Q1 2008 (2008-04-25 to 2008-07-25) | 14 | +10.4% | -3.5% to +21.8% | 0 | 14 | -14.3% | 14 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | +25.2% | +16.0% to +152.1% | 6 | 13 | +12.5% | 13 |
| latest print Q3 2008 (2008-10-31 to 2008-12-23) | 9 | +147.1% | +114.5% to +181.6% | 9 | 9 | +79.7% | 9 |

3y (52 dates with one): 29 of 52 cleared, 52 beat SPY; range +25.5% to +167.2%

1y range -45.5 93.9 excess 2y 9.7 133.0

drawdown -61.9 -25.8

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-11-06) | 28 | +151.0% | +47.1% to +209.8% | 28 | 28 | +96.3% | 28 |
| class RICH, legacy tier BUY (2009-06-05 to 2009-10-09) | 15 | +46.4% | +32.9% to +126.5% | 15 | 15 | +65.2% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-10-16 to 2009-10-23) | 2 | +40.1% | +39.7% to +40.1% | 2 | 2 | +48.8% | 0 |
| class FAIR, legacy tier ACCUMULATE (2009-11-13 to 2009-12-11) | 5 | +34.5% | +26.0% to +39.6% | 4 | 5 | +42.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2009-12-18 to 2009-12-18) | 1 | +29.4% | +29.4% to +29.4% | 0 | 1 | +33.4% | 1 |
| class RICH, legacy tier WATCHLIST (2009-12-23 to 2009-12-30) | 2 | +33.0% | +29.3% to +33.0% | 1 | 2 | +31.3% | 0 |
| FY08E €4.16 (2009-01-02 to 2009-02-20) | 8 | +157.7% | +127.1% to +199.9% | 8 | 8 | +100.2% | 8 |
| FY09E €3.13 (2009-02-27 to 2009-12-30) | 45 | +90.9% | +26.0% to +209.8% | 42 | 45 | +66.5% | 21 |
| latest print Q3 2008 (2009-01-02 to 2009-02-20) | 8 | +157.7% | +127.1% to +199.9% | 8 | 8 | +100.2% | 8 |
| latest print Q4 2008 (2009-02-27 to 2009-04-30) | 10 | +155.7% | +149.4% to +209.8% | 10 | 10 | +107.0% | 10 |
| latest print Q1 2009 (2009-05-05 to 2009-07-24) | 12 | +131.5% | +105.5% to +161.3% | 12 | 12 | +81.3% | 8 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +42.4% | +32.9% to +90.9% | 13 | 13 | +61.0% | 0 |
| latest print Q3 2009 (2009-10-30 to 2009-12-30) | 10 | +34.5% | +26.0% to +61.3% | 7 | 10 | +42.4% | 3 |

3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +75.9% to +229.2%

1y range 18.3 117.2 excess 2y 12.1 120.4

drawdown -37.1 -16.1
