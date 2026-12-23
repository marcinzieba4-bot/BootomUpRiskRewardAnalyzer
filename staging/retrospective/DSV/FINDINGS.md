# DSV 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 101 models were built, validated, firewalled, committed and pushed (retro/README.md, "DSV"). These are hypotheses for the live model,
to be tested on other tickers and periods; none may feed `retro/facts/DSV.json`, `retro/build_dsv.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables:
`python3 retro/generators/dsv/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in kroner, dividends in; "call held" is `call_check_2y`). The benchmark is SPY in dollars, so
the excess returns mix the krone-dollar rate into the comparison (the owner's open question, as for NOV and BMW). Weekly dates overlap heavily: 101 dates are far fewer independent
observations, in one crash and one recovery. Four dates of October 2008 are missing.

## What happened, in one paragraph

The share closed at DKK 101.50 on 2008-01-04, 125.25 at its high (2008-05-15), 37.00 at its low (2009-03-09) and 94.00 on 2009-12-30. Over two years, dividends in, the 48 dates of 2008 returned -26.7% to
+131.5% and the 53 of 2009 +9.9% to +230.4% (median +82.1%). 46 of 101 dates cleared the 15%/yr hurdle: every date from 2008-10-31 to 2009-08-21 (none of the 39 before), then 3 of the last 19. The call check held on 86.

## Observations (hypotheses)

1. **The class turned the right way once, at the peak.** The seven RICH dates of 30 April to 20 June 2008 (DKK 118-125) were among the worst entries of the series: -14% to -27% over two years, all behind SPY. The
   multiple had passed its median on budgets of slow growth. The seven rest partly on the stated margin step: without it six of them would not have been RICH.
2. **CHEAP came far too early and never changed its mind.** 76 dates in a row from 2008-06-27. The first 14, at DKK 84-115, missed the hurdle, with drawdowns of 56% to 68% on the way. The label is the same at DKK 115 and at 38:
   it does not say how cheap. Hypothesis: in a falling cycle the distance to the panic floor separates entries better than the class.
3. **The EPS the price was set against was already gone.** DKK 5.4 and 6.6 stood while the reports of 2009 showed Road's profit falling by 29% to 36% and DSV itself expected a net profit of DKK 300M, about DKK 1.5 a share.
   The calls worked because profits came back, not because the multiple was right. Hypothesis: when a company guides net profit far below the standing EPS, a CHEAP on the standing EPS deserves a flag.
4. **The best entries looked worst on the signals:** from February to April 2009 (+117% to +230%), with one division's signal at BEAR (Air & Sea, then Road from the annual report on) and both from the end of April. The signals followed the cycle by a quarter or two.
5. **The late 2009 dates show the cost of never leaving CHEAP:** of the 18 dates from September on, at DKK 77-94, 3 cleared the hurdle and 9 lagged SPY.
6. **The gross margin misled.** It rose by 3 to 4 points in 2009 because ABX's air and sea business came in, scoring XBULL while profit fell. Hypothesis: a margin signal needs a note when a large purchase changes the mix.
7. **The largest call before scoring was 2004.** Keeping it would have made 23 of the CHEAP dates RICH. No conclusion here can say which reading is right: scoring them on this one recovery would be tuning on the outcome.

## Tables


### 2008 (48 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2008-01-04 to 2008-02-01) | 4 | -4.3% | -5.2% to +5.8% | 0 | 4 | -26.9% | 0 |
| class FAIR, legacy tier ACCUMULATE (2008-01-18 to 2008-02-29) | 3 | -6.6% | -12.1% to +3.4% | 0 | 3 | -22.9% | 3 |
| class FAIR, legacy tier WATCHLIST (2008-02-15 to 2008-02-22) | 2 | -8.9% | -10.5% to -8.9% | 0 | 2 | -23.0% | 2 |
| class CHEAP, legacy tier BUY (2008-03-05 to 2008-12-23) | 32 | +2.5% | -19.3% to +131.5% | 9 | 30 | -8.7% | 30 |
| class RICH, legacy tier BUY (2008-04-30 to 2008-06-20) | 7 | -23.3% | -26.7% to -14.4% | 0 | 0 | -28.7% | 7 |
| FY07E DKK 3.35 (2008-01-04 to 2008-02-29) | 9 | -5.2% | -12.1% to +5.8% | 0 | 9 | -25.3% | 5 |
| FY08E DKK 5.40 (2008-03-05 to 2008-12-23) | 39 | -1.3% | -26.7% to +131.5% | 9 | 30 | -12.4% | 37 |
| latest print Q3 2007 (2008-01-04 to 2008-02-29) | 9 | -5.2% | -12.1% to +5.8% | 0 | 9 | -25.3% | 5 |
| latest print Q4 2007 (2008-03-05 to 2008-04-25) | 8 | -3.1% | -6.4% to +4.3% | 0 | 8 | -22.3% | 8 |
| latest print Q1 2008 (2008-04-30 to 2008-07-25) | 13 | -17.5% | -26.7% to -2.3% | 0 | 4 | -27.0% | 11 |
| latest print Q2 2008 (2008-08-01 to 2008-09-26) | 9 | +2.8% | -4.6% to +30.4% | 0 | 9 | -5.2% | 9 |
| latest print Q3 2008 (2008-10-31 to 2008-12-23) | 9 | +116.0% | +57.2% to +131.5% | 9 | 9 | +81.7% | 9 |

3y (48 dates with one): 9 of 48 cleared, 46 beat SPY; range +0.6% to +106.7%

1y range -60.1 71.4 excess 2y -9.5 80.6

drawdown -70.5 -45.2

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-30) | 53 | +82.1% | +9.9% to +230.4% | 37 | 44 | +62.5% | 44 |
| FY08E DKK 5.40 (2009-01-02 to 2009-03-20) | 12 | +109.5% | +88.4% to +230.4% | 12 | 12 | +85.9% | 12 |
| FY09E DKK 6.60 (2009-03-25 to 2009-12-30) | 41 | +39.5% | +9.9% to +228.1% | 25 | 32 | +53.1% | 32 |
| latest print Q3 2008 (2009-01-02 to 2009-03-20) | 12 | +109.5% | +88.4% to +230.4% | 12 | 12 | +85.9% | 12 |
| latest print Q4 2008 (2009-03-25 to 2009-04-24) | 5 | +183.3% | +117.3% to +228.1% | 5 | 5 | +140.5% | 5 |
| latest print Q1 2009 (2009-04-30 to 2009-07-24) | 13 | +89.0% | +64.0% to +106.0% | 13 | 13 | +71.0% | 13 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +17.8% | +9.9% to +63.3% | 5 | 8 | +36.4% | 8 |
| latest print Q3 2009 (2009-10-30 to 2009-12-30) | 10 | +20.4% | +10.0% to +39.5% | 2 | 6 | +31.4% | 6 |

3y (53 dates with one): 46 of 53 cleared, 52 beat SPY; range +42.8% to +235.4%

1y range 11.1 153.9 excess 2y -5.5 161.5

drawdown -45.2 -22.8

Landing at two years:  {'BASE': 79, 'BEAR': 22}
