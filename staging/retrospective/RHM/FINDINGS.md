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
