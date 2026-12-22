# IBE 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "IBE"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/IBE.json`, `retro/build_ibe.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/ibe/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in;
"call held" is `call_check_2y`). The benchmark is SPY in dollars, as for BMW: the excess returns mix the euro-dollar rate into the
comparison (an open question for the owner, recorded in retro/README.md, "BMW"; nothing here adjusts for it).

## What happened, in one paragraph

The stock (as traded, IBE.MC) was €10.0-10.5 in early 2008, fell through the year to €5.1-5.3 in October and November 2008, touched €4.59
on 2009-03-06 and ended 2009 at €6.67. Over two years (dividends in) the 52 dates of 2008 returned -38.8% to +27.7% and the 53 of 2009
-21.9% to +45.0%; no date beat SPY over two years, and 2 cleared the 15%/yr hurdle (2009-02-27 and 2009-03-06). The models said CHEAP
on 103 dates, RICH on 2009-09-18 and FAIR on 2009-09-25 (BUY on all 105); calls held on 3 of 105 (CHEAP 2 of 103, RICH 1 of 1, FAIR 0
of 1). Every date landed in the BEAR band at two years.

## Observations (hypotheses)

1. **The CHEAP calls of 2008 failed on all 52** (median -27.4%, none beat SPY). The price sat at 7.9-22.7x the year's EPS against a
   14.1-14.6x window median, so the class came mostly from the scenario ratios: BEAR was the 0% cap on every date, as the history from
   2004 (the first IFRS EPS the reachable accounts print) held no down year, and BASE carried the reported revenue growth of the
   ScottishPower and Energy East quarters. Hypothesis: a four-to-five-year history of an acquirer's rising EPS gives the method no
   downside at all, and a 0% BEAR cap is no floor for a leveraged utility in a credit crisis; the shortest histories need a bear from
   outside the stock's own record (sector or rating-based), which the frozen method does not have.
2. **BASE on acquisition quarters misled** (the WEC, AEP and EIX pattern on reported revenue, here from consolidation rather than fuel
   pass-through): revenue growth with ScottishPower and Energy East in against year-ago quarters without them read as organic growth.
   The sensitivity with BASE at 0% on those quarters moves 28 classes (23 CHEAP to RICH, 5 CHEAP to FAIR), most of them 2008 dates that
   then fell; the frozen rule was kept, as recorded in the README.
3. **The CHEAP calls at the March 2009 trough held** (2009-02-27 +33.8%, 2009-03-06 +45.0%, at 7.9-8.9x FY08's €0.584): as for WEC, the
   multiple at its own trough carried the call. The CHEAP calls from 2009-04-17 on did not hold: -21.9% to +21.5%.
4. **The Energy East '~25%' guide did not help** (6 dates, -15.1% to +23.3%): FY08E €0.656 against FY07's €0.525 made the stock look
   cheaper still in September-October 2008, just before the October fall; the realised FY2008 was €0.584. The '~25%' read as words moves
   no class, so the call rested on the other inputs.
5. **The one RICH date held, the one FAIR did not**, both in September 2009 on the frozen signals; two dates are no evidence either way.
6. Scenario landings at two years: BEAR 105. Profile drift: today's profile reads IBE as DURABLE, risk 1 (regulated networks and
   renewables); on these dates the filings gave DURABLE, risk 2 and no theme. Nothing of it enters a model.

## Tables

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-23) | 52 | -27.4% | -38.8% to +27.7% | 0 | 0 | -29.0% | 0 |
| FY07E €0.46075 (last full year, FY06) (2008-01-04 to 2008-03-14) | 11 | -31.9% | -36.7% to -26.0% | 0 | 0 | -40.2% | 0 |
| FY08E €0.525 (last full year, FY07) (2008-03-20 to 2008-12-23) | 35 | -27.4% | -38.8% to +27.7% | 0 | 0 | -28.0% | 0 |
| FY08E €0.6562 (the Energy East presentation of 2008-09-11's ~25% growth) (2008-09-12 to 2008-10-17) | 6 | -13.7% | -15.1% to +23.3% | 0 | 0 | -18.0% | 0 |
| latest print Q3 2007 (2008-01-04 to 2008-02-15) | 7 | -30.0% | -36.7% to -26.0% | 0 | 0 | -40.8% | 0 |
| latest print Q4 2007 (2008-02-21 to 2008-04-18) | 9 | -31.5% | -34.1% to -23.4% | 0 | 0 | -38.6% | 0 |
| latest print Q1 2008 (2008-04-22 to 2008-07-18) | 13 | -34.1% | -38.8% to -26.3% | 0 | 0 | -33.0% | 0 |
| latest print Q2 2008 (2008-07-25 to 2008-10-17) | 13 | -15.3% | -27.8% to +23.3% | 0 | 0 | -20.8% | 0 |
| latest print Q3 2008 (2008-10-24 to 2008-12-23) | 10 | +12.0% | +2.6% to +27.7% | 0 | 0 | +1.8% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -38.2% to +19.5%
1y range -50.7 33.1 excess 2y -43.4 -7.2
drawdown -58.3 -34.0

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-30) | 51 | +10.7% | -21.9% to +45.0% | 2 | 0 | -4.3% | 2 |
| class RICH, legacy tier BUY (2009-09-18 to 2009-09-18) | 1 | -19.7% | -19.7% to -19.7% | 0 | 0 | -15.5% | 1 |
| class FAIR, legacy tier BUY (2009-09-25 to 2009-09-25) | 1 | -20.5% | -20.5% to -20.5% | 0 | 0 | -12.1% | 0 |
| FY08E €0.525 (last full year, FY07) (2009-01-02 to 2009-02-13) | 7 | +12.8% | -2.4% to +27.1% | 0 | 0 | -6.1% | 0 |
| FY09E €0.57 (last full year, FY08) (2009-02-18 to 2009-02-18) | 1 | +30.9% | +30.9% to +30.9% | 0 | 0 | +5.8% | 0 |
| FY09E €0.584 (last full year, FY08) (2009-02-27 to 2009-12-30) | 45 | +2.7% | -21.9% to +45.0% | 2 | 0 | -4.7% | 3 |
| latest print Q3 2008 (2009-01-02 to 2009-02-13) | 7 | +12.8% | -2.4% to +27.1% | 0 | 0 | -6.1% | 0 |
| latest print Q4 2008 (2009-02-18 to 2009-04-17) | 9 | +25.2% | +15.6% to +45.0% | 2 | 0 | +5.4% | 2 |
| latest print Q1 2009 (2009-04-23 to 2009-07-17) | 13 | +14.7% | +6.5% to +21.5% | 0 | 0 | -2.9% | 0 |
| latest print Q2 2009 (2009-07-23 to 2009-10-16) | 13 | -13.4% | -21.3% to +12.4% | 0 | 0 | -8.4% | 1 |
| latest print Q3 2009 (2009-10-22 to 2009-12-30) | 11 | -14.8% | -21.9% to -4.6% | 0 | 0 | -11.1% | 0 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -37.5% to +13.6%
1y range -13.7 41.9 excess 2y -53.6 -23.3
drawdown -35.9 -32.8
landing {'BEAR': 105}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "DURABLE", "reviewed": "2026-09-22", "risk": 1, "why": "Iberdrola: regulated networks + renewables co'}
2008-01-04 10.37 FY07E €0.46075 (last full year, FY06) Q3 2007 -29.1 -12.7 32.2 -35.2 -42.0 -58.3 False BEAR
2008-01-11 10.44 FY07E €0.46075 (last full year, FY06) Q3 2007 -30.0 -15.4 32.2 -38.2 -42.4 -58.1 False BEAR
2008-01-18 9.78 FY07E €0.46075 (last full year, FY06) Q3 2007 -26.0 -15.7 32.2 -27.4 -38.4 -58.1 False BEAR
2008-01-25 9.34 FY07E €0.46075 (last full year, FY06) Q3 2007 -26.1 -12.3 32.2 -22.5 -35.4 -58.1 False BEAR
2008-02-01 10.36 FY07E €0.46075 (last full year, FY06) Q3 2007 -34.1 -15.7 32.2 -29.3 -41.7 -58.1 False BEAR
2008-02-08 10.09 FY07E €0.46075 (last full year, FY06) Q3 2007 -35.8 -19.1 32.2 -27.2 -40.2 -58.1 False BEAR
2008-02-15 10.2 FY07E €0.46075 (last full year, FY06) Q3 2007 -36.7 -20.2 32.2 -28.6 -40.8 -58.1 False BEAR
2008-02-21 10.01 FY07E €0.46075 (last full year, FY06) Q4 2007 -33.2 -19.3 32.2 -27.4 -39.5 -58.1 False BEAR
2008-02-29 9.6 FY07E €0.46075 (last full year, FY06) Q4 2007 -31.9 -18.3 32.2 -24.1 -36.8 -58.1 False BEAR
2008-03-07 9.92 FY07E €0.46075 (last full year, FY06) Q4 2007 -31.4 -23.2 32.2 -30.1 -38.6 -58.1 False BEAR
2008-03-14 10.46 FY07E €0.46075 (last full year, FY06) Q4 2007 -34.1 -26.9 32.2 -33.6 -41.5 -57.5 False BEAR
2008-03-20 10.17 FY08E €0.525 (last full year, FY07) Q4 2007 -32.3 -23.7 32.2 -33.2 -39.7 -57.5 False BEAR
2008-03-28 10.11 FY08E €0.525 (last full year, FY07) Q4 2007 -31.5 -23.7 32.2 -29.9 -39.2 -55.9 False BEAR
2008-04-04 9.95 FY08E €0.525 (last full year, FY07) Q4 2007 -30.0 -19.5 32.2 -27.4 -38.0 -55.2 False BEAR
2008-04-11 9.26 FY08E €0.525 (last full year, FY07) Q4 2007 -23.4 -16.6 32.2 -21.8 -33.3 -54.8 False BEAR
2008-04-18 9.87 FY08E €0.525 (last full year, FY07) Q4 2007 -28.4 -18.0 32.2 -29.4 -37.3 -54.8 False BEAR
2008-04-22 9.39 FY08E €0.525 (last full year, FY07) Q1 2008 -26.3 -17.5 32.2 -24.6 -34.0 -54.6 False BEAR
2008-05-02 9.49 FY08E €0.525 (last full year, FY07) Q1 2008 -30.3 -17.6 32.2 -23.4 -34.6 -54.6 False BEAR
2008-05-09 9.36 FY08E €0.525 (last full year, FY07) Q1 2008 -38.8 -22.3 32.2 -24.2 -33.8 -54.6 False BEAR
2008-05-16 9.58 FY08E €0.525 (last full year, FY07) Q1 2008 -38.1 -21.3 32.2 -26.2 -35.4 -54.6 False BEAR
2008-05-23 9.24 FY08E €0.525 (last full year, FY07) Q1 2008 -35.9 -18.6 32.2 -25.0 -33.2 -52.4 False BEAR
2008-05-30 9.28 FY08E €0.525 (last full year, FY07) Q1 2008 -34.4 -15.7 32.2 -24.1 -33.6 -52.0 False BEAR
2008-06-06 8.75 FY08E €0.525 (last full year, FY07) Q1 2008 -34.1 -16.0 32.2 -19.9 -29.8 -52.0 False BEAR
2008-06-13 9.15 FY08E €0.525 (last full year, FY07) Q1 2008 -34.1 -18.1 32.2 -24.2 -33.0 -52.0 False BEAR
2008-06-20 8.56 FY08E €0.525 (last full year, FY07) Q1 2008 -27.7 -16.1 32.2 -18.8 -28.5 -52.0 False BEAR
2008-06-27 8.47 FY08E €0.525 (last full year, FY07) Q1 2008 -32.1 -20.3 32.2 -18.7 -27.9 -52.0 False BEAR
2008-07-04 8.63 FY08E €0.525 (last full year, FY07) Q1 2008 -37.9 -22.4 32.2 -18.7 -29.4 -52.0 False BEAR
2008-07-11 8.15 FY08E €0.525 (last full year, FY07) Q1 2008 -28.6 -19.5 32.2 -19.6 -25.4 -49.1 False BEAR
2008-07-18 8.68 FY08E €0.525 (last full year, FY07) Q1 2008 -34.1 -22.4 32.2 -27.5 -30.0 -49.1 False BEAR
2008-07-25 7.98 FY08E €0.525 (last full year, FY07) Q2 2008 -25.3 -16.9 32.2 -16.3 -24.0 -49.1 False BEAR
2008-08-01 8.41 FY08E €0.525 (last full year, FY07) Q2 2008 -27.8 -18.8 32.2 -24.6 -28.0 -48.2 False BEAR
2008-08-08 8.52 FY08E €0.525 (last full year, FY07) Q2 2008 -27.4 -17.9 32.2 -30.8 -29.0 -48.2 False BEAR
2008-08-15 8.2 FY08E €0.525 (last full year, FY07) Q2 2008 -25.6 -12.4 32.2 -25.9 -26.4 -46.7 False BEAR
2008-08-22 8.12 FY08E €0.525 (last full year, FY07) Q2 2008 -25.4 -11.9 32.2 -27.7 -25.8 -46.7 False BEAR
2008-08-29 8.24 FY08E €0.525 (last full year, FY07) Q2 2008 -25.6 -12.2 32.2 -28.5 -27.1 -46.7 False BEAR
2008-09-05 7.48 FY08E €0.525 (last full year, FY07) Q2 2008 -15.3 -8.1 32.2 -25.8 -19.9 -43.0 False BEAR
2008-09-12 7.55 FY08E €0.6562 (the Energy East presentation of 2008-09-11's ~25% growth) Q2 2008 -15.1 -7.2 32.2 -30.4 -20.8 -40.9 False BEAR
2008-09-19 7.27 FY08E €0.6562 (the Energy East presentation of 2008-09-11's ~25% growth) Q2 2008 -13.7 -7.9 32.2 -20.5 -18.0 -40.8 False BEAR
2008-09-26 7.46 FY08E €0.6562 (the Energy East presentation of 2008-09-11's ~25% growth) Q2 2008 -14.7 -13.4 32.2 -23.3 -20.4 -40.2 False BEAR
2008-10-03 7.35 FY08E €0.6562 (the Energy East presentation of 2008-09-11's ~25% growth) Q2 2008 -14.8 -22.8 32.2 -20.8 -19.5 -39.3 False BEAR
2008-10-10 5.16 FY08E €0.6562 (the Energy East presentation of 2008-09-11's ~25% growth) Q2 2008 23.3 -13.5 32.2 19.5 14.3 -34.0 False BEAR
2008-10-17 5.9 FY08E €0.6562 (the Energy East presentation of 2008-09-11's ~25% growth) Q2 2008 10.3 -20.8 32.2 3.6 -0.2 -34.0 False BEAR
2008-10-24 5.3 FY08E €0.525 (last full year, FY07) Q3 2008 24.8 -16.4 32.2 15.7 10.9 -34.0 False BEAR
2008-10-31 5.63 FY08E €0.525 (last full year, FY07) Q3 2008 19.4 -7.7 32.2 10.5 4.4 -34.0 False BEAR
2008-11-07 5.88 FY08E €0.525 (last full year, FY07) Q3 2008 11.8 -23.7 32.2 -1.3 -0.1 -34.0 False BEAR
2008-11-14 5.79 FY08E €0.525 (last full year, FY07) Q3 2008 12.0 -32.0 32.2 -1.8 1.2 -34.0 False BEAR
2008-11-21 5.12 FY08E €0.525 (last full year, FY07) Q3 2008 27.7 -29.3 32.2 7.4 14.2 -34.0 False BEAR
2008-11-28 5.82 FY08E €0.525 (last full year, FY07) Q3 2008 4.3 -32.6 32.2 -3.1 0.2 -34.0 False BEAR
2008-12-05 5.3 FY08E €0.525 (last full year, FY07) Q3 2008 18.7 -26.2 32.2 12.1 9.7 -34.0 False BEAR
2008-12-12 5.69 FY08E €0.525 (last full year, FY07) Q3 2008 11.2 -33.8 32.2 0.4 1.8 -34.0 False BEAR
2008-12-19 6.22 FY08E €0.525 (last full year, FY07) Q3 2008 2.6 -43.4 32.2 -10.6 -7.2 -34.0 False BEAR
2008-12-23 6.17 FY08E €0.525 (last full year, FY07) Q3 2008 9.0 -41.9 32.2 -7.9 -6.6 -34.0 False BEAR
2009-01-02 6.59 FY08E €0.525 (last full year, FY07) Q3 2008 -2.4 -42.4 32.2 -14.1 -12.7 -34.0 False BEAR
2009-01-09 6.26 FY08E €0.525 (last full year, FY07) Q3 2008 -1.1 -48.8 32.2 -13.5 -8.4 -32.8 False BEAR
2009-01-16 5.93 FY08E €0.525 (last full year, FY07) Q3 2008 11.9 -45.3 32.2 -7.1 -3.6 -32.8 False BEAR
2009-01-23 6.1 FY08E €0.525 (last full year, FY07) Q3 2008 14.6 -45.2 32.2 -11.9 -6.4 -32.8 False BEAR
2009-01-30 6.08 FY08E €0.525 (last full year, FY07) Q3 2008 12.8 -46.7 32.2 -12.2 -6.1 -32.8 False BEAR
2009-02-06 5.85 FY08E €0.525 (last full year, FY07) Q3 2008 19.2 -36.6 32.2 -5.5 -2.3 -32.8 False BEAR
2009-02-13 5.51 FY08E €0.525 (last full year, FY07) Q3 2008 27.1 -39.1 32.2 -0.3 3.9 -32.8 False BEAR
2009-02-18 5.42 FY09E €0.57 (last full year, FY08) Q4 2008 30.9 -45.0 32.2 1.5 5.8 -32.8 False BEAR
2009-02-27 5.2 FY09E €0.584 (last full year, FY08) Q4 2008 33.8 -51.3 32.2 2.3 10.4 -32.8 True BEAR
2009-03-06 4.59 FY09E €0.584 (last full year, FY08) Q4 2008 45.0 -53.6 32.2 13.6 25.1 -32.8 True BEAR
2009-03-13 5.02 FY09E €0.584 (last full year, FY08) Q4 2008 32.0 -45.8 32.2 4.4 14.3 -32.8 False BEAR
2009-03-20 5.45 FY09E €0.584 (last full year, FY08) Q4 2008 19.1 -53.2 32.2 -0.3 5.1 -32.8 False BEAR
2009-03-27 5.43 FY09E €0.584 (last full year, FY08) Q4 2008 24.7 -41.6 32.2 -4.9 5.4 -32.8 False BEAR
2009-04-03 5.5 FY09E €0.584 (last full year, FY08) Q4 2008 25.2 -38.1 32.2 -9.4 4.1 -32.8 False BEAR
2009-04-09 5.7 FY09E €0.584 (last full year, FY08) Q4 2008 22.2 -37.8 32.2 -15.0 0.4 -32.8 False BEAR
2009-04-17 5.85 FY09E €0.584 (last full year, FY08) Q4 2008 15.6 -41.1 32.2 -18.9 -2.2 -32.8 False BEAR
2009-04-23 5.8 FY09E €0.584 (last full year, FY08) Q1 2009 16.9 -45.0 32.2 -25.3 -1.5 -32.8 False BEAR
2009-04-30 6.0 FY09E €0.584 (last full year, FY08) Q1 2009 15.6 -45.5 32.2 -27.3 -4.8 -32.8 False BEAR
2009-05-08 6.17 FY09E €0.584 (last full year, FY08) Q1 2009 12.5 -36.6 32.2 -29.2 -7.2 -32.8 False BEAR
2009-05-15 5.91 FY09E €0.584 (last full year, FY08) Q1 2009 14.8 -41.3 32.2 -29.4 -2.9 -32.8 False BEAR
2009-05-22 6.04 FY09E €0.584 (last full year, FY08) Q1 2009 10.7 -44.4 32.2 -29.1 -4.7 -32.8 False BEAR
2009-05-29 6.03 FY09E €0.584 (last full year, FY08) Q1 2009 11.5 -37.6 32.2 -33.8 -4.3 -32.8 False BEAR
2009-06-05 6.01 FY09E €0.584 (last full year, FY08) Q1 2009 12.3 -30.3 32.2 -33.0 -3.8 -32.8 False BEAR
2009-06-12 6.05 FY09E €0.584 (last full year, FY08) Q1 2009 9.9 -28.9 32.2 -30.3 -4.1 -32.8 False BEAR
2009-06-19 5.63 FY09E €0.584 (last full year, FY08) Q1 2009 18.9 -24.1 32.2 -23.2 3.3 -32.8 False BEAR
2009-06-26 5.72 FY09E €0.584 (last full year, FY08) Q1 2009 14.7 -28.3 32.2 -25.6 1.9 -32.8 False BEAR
2009-07-03 5.52 FY09E €0.584 (last full year, FY08) Q1 2009 21.5 -32.7 32.2 -20.1 6.1 -32.8 False BEAR
2009-07-10 5.38 FY09E €0.584 (last full year, FY08) Q1 2009 19.4 -38.6 32.2 -23.2 9.2 -32.8 False BEAR
2009-07-17 5.63 FY09E €0.584 (last full year, FY08) Q1 2009 6.5 -38.2 32.2 -29.0 4.5 -32.8 False BEAR
2009-07-23 5.72 FY09E €0.584 (last full year, FY08) Q2 2009 12.4 -30.1 32.2 -35.8 3.1 -32.8 False BEAR
2009-07-31 6.02 FY09E €0.584 (last full year, FY08) Q2 2009 2.7 -32.8 32.2 -36.3 -2.0 -32.8 False BEAR
2009-08-07 6.03 FY09E €0.584 (last full year, FY08) Q2 2009 -5.5 -28.6 32.2 -33.2 -2.2 -32.8 False BEAR
2009-08-14 6.05 FY09E €0.584 (last full year, FY08) Q2 2009 -5.3 -27.0 32.2 -35.3 -2.7 -32.8 False BEAR
2009-08-21 6.19 FY09E €0.584 (last full year, FY08) Q2 2009 -13.4 -27.2 32.2 -32.4 -5.0 -32.8 False BEAR
2009-08-28 6.43 FY09E €0.584 (last full year, FY08) Q2 2009 -15.8 -34.3 32.2 -37.5 -8.7 -32.8 False BEAR
2009-09-04 6.4 FY09E €0.584 (last full year, FY08) Q2 2009 -14.6 -34.5 32.2 -35.2 -8.4 -32.8 False BEAR
2009-09-11 6.47 FY09E €0.584 (last full year, FY08) Q2 2009 -21.3 -36.2 32.2 -31.8 -9.7 -33.5 False BEAR
2009-09-18 6.89 FY09E €0.584 (last full year, FY08) Q2 2009 -19.7 -37.9 32.2 -33.4 -15.5 -35.9 True BEAR
2009-09-25 6.61 FY09E €0.584 (last full year, FY08) Q2 2009 -20.5 -33.7 32.2 -29.7 -12.1 -35.3 False BEAR
2009-10-02 6.47 FY09E €0.584 (last full year, FY08) Q2 2009 -13.7 -28.6 32.2 -30.0 -10.4 -35.3 False BEAR
2009-10-09 6.54 FY09E €0.584 (last full year, FY08) Q2 2009 -11.3 -23.6 32.2 -30.4 -11.5 -35.3 False BEAR
2009-10-16 6.24 FY09E €0.584 (last full year, FY08) Q2 2009 -6.4 -23.3 32.2 -23.3 -7.4 -35.3 False BEAR
2009-10-22 6.35 FY09E €0.584 (last full year, FY08) Q3 2009 -9.6 -27.3 32.2 -24.0 -9.2 -35.3 False BEAR
2009-10-30 6.18 FY09E €0.584 (last full year, FY08) Q3 2009 -4.6 -33.3 32.2 -21.5 -7.0 -35.3 False BEAR
2009-11-06 6.23 FY09E €0.584 (last full year, FY08) Q3 2009 -13.0 -34.5 32.2 -23.5 -8.0 -35.3 False BEAR
2009-11-13 6.4 FY09E €0.584 (last full year, FY08) Q3 2009 -14.6 -34.4 32.2 -26.3 -10.8 -35.3 False BEAR
2009-11-20 6.38 FY09E €0.584 (last full year, FY08) Q3 2009 -15.6 -31.3 32.2 -24.7 -10.8 -35.3 False BEAR
2009-11-27 6.38 FY09E €0.584 (last full year, FY08) Q3 2009 -20.2 -30.6 32.2 -24.8 -11.1 -35.3 False BEAR
2009-12-04 6.5 FY09E €0.584 (last full year, FY08) Q3 2009 -14.8 -31.5 32.2 -28.0 -12.9 -35.3 False BEAR
2009-12-11 6.41 FY09E €0.584 (last full year, FY08) Q3 2009 -13.3 -30.9 32.2 -26.2 -11.8 -35.3 False BEAR
2009-12-18 6.5 FY09E €0.584 (last full year, FY08) Q3 2009 -19.8 -34.5 32.2 -24.7 -13.2 -35.3 False BEAR
2009-12-23 6.75 FY09E €0.584 (last full year, FY08) Q3 2009 -20.7 -37.9 32.2 -24.9 -16.8 -35.3 False BEAR
2009-12-30 6.67 FY09E €0.584 (last full year, FY08) Q3 2009 -21.9 -37.7 32.2 -27.4 -16.0 -34.4 False BEAR
no 2-year horizon yet: 0 [] []

# IBE 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models of 2010-2013 were built, validated, firewalled, committed and
pushed (retro/README.md, "IBE 2010-2013"), and after the 2008-2009 findings above were first opened. Hypotheses only; none may feed
`retro/facts/IBE.json`, `retro/build_ibe.py`, the engine or any rule of any ticker. Tables: `python3 retro/generators/ibe/findings_tables.py
2010,2011,2012,2013` (2-year total returns in euros, dividends in; "call held" is `call_check_2y`; the benchmark is SPY in dollars, the
BMW question, unadjusted).

## What happened, in one paragraph

The stock (as traded) was €6.68 on 2010-01-08, drifted to €4.6-5.0 by late 2011, fell to €2.83 on 2012-07-26 (Spain's sovereign and
regulatory stress: the 2012 generation taxes and the tariff-deficit measures the reports describe) and recovered to €4.64 on 2013-12-31.
Over two years (dividends in) the 52 dates of 2010 returned -36.4% to -10.8%, those of 2011 -34.8% to +17.3%, those of 2012 +10.0% to
+118.4% and those of 2013 +46.9% to +81.4%. The models said CHEAP on 174 dates, RICH on 30, FAIR on 5 (BUY on all 209); calls held on 73
of 209 (CHEAP 67 of 174, RICH 6 of 30, FAIR 0 of 5). Scenario landings at two years: BEAR 124, BASE 49, BULL 36.

## Observations (hypotheses)

1. **CHEAP at 8.5-12x failed for two years, then held for two** (2010: 0 of 52; 2011: 0 of 43; 2012: 40 of 52; 2013: 27 of 27). The
   class was the same story throughout, a price below the window's 12.5-13.7x median on a flat EPS of €0.46-0.56, and the outcome turned
   on when the Spanish discount peaked (mid-2012), which nothing in the filings dated. Hypothesis: for a regulated utility whose EPS is flat
   and whose risk is political, a low multiple against its own pre-crisis window is a timing-free signal; it paid only from the trough,
   and a model needs a separate regulatory-risk input (not in the frozen method) to avoid buying the first two years.
2. **The RICH calls split by year**: the 6 of 2011 held (median -23.0%), the 24 of 2013 failed (+46.9% to +71.8%). Both rested on the
   signals falling under rule T's high bands, set in 2008 by two strong IFRS years (2005-2006: gross margin growth under +7% and net profit
   growth under +13% score BEAR). In 2013 those signals read Q2 2013's impairments (EBIT -2,026bp) as operating decline while net profit
   held; the sensitivity with every signal at XBULL turns all 30 RICH dates CHEAP. Hypothesis: two-year rule-T bands from a growth phase
   are too tight for a mature utility, and a quarter with listed impairments should not score as an operating BEAR; both are rule changes
   for a new method version, not this one.
3. **The FY2013 net profit range did little** (FY13E €0.4409 against FY12's €0.459): it moved 5 classes (FAIR 2 and RICH 3 instead of
   CHEAP in May-September 2013, all of which rose), so reading it, rather than leaving it as words, cost a few correct CHEAP calls.
4. **The IAS 33 restatement seam and the dividend encoding moved nothing** (0 classes each), nor did the accounts' modification date or
   the two revenue seams of Q4 2009 and Q4 2010; the five-year window (16) and the share issues in BASE (13, the scrip issues read as
   dilution) were the next largest encodings after the signals.
5. Profile drift: today's profile reads IBE as DURABLE, risk 1; on these dates the filings gave DURABLE, risk 2 and no live theme (CLOUD
   out of scope). Nothing of it enters a model.

## Tables (2010-2013)
### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-30) | 52 | -24.7% | -36.4% to -10.8% | 0 | 0 | -17.8% | 0 |
| FY09E €0.584 (last full year, FY08) (2010-01-08 to 2010-02-19) | 7 | -18.0% | -23.6% to -10.8% | 0 | 0 | -11.0% | 0 |
| FY10E €0.54 (last full year, FY09) (2010-02-25 to 2010-02-25) | 1 | -13.6% | -13.6% to -13.6% | 0 | 0 | -7.6% | 0 |
| FY10E €0.556 (last full year, FY09) (2010-03-05 to 2010-12-30) | 44 | -26.3% | -36.4% to -14.0% | 0 | 0 | -20.4% | 0 |
| latest print Q3 2009 (2010-01-08 to 2010-02-19) | 7 | -18.0% | -23.6% to -10.8% | 0 | 0 | -11.0% | 0 |
| latest print Q4 2009 (2010-02-25 to 2010-04-23) | 9 | -23.4% | -36.4% to -13.6% | 0 | 0 | -16.8% | 0 |
| latest print Q1 2010 (2010-04-29 to 2010-07-16) | 12 | -27.0% | -32.2% to -14.0% | 0 | 0 | -7.9% | 0 |
| latest print Q2 2010 (2010-07-22 to 2010-10-15) | 13 | -29.9% | -35.3% to -23.5% | 0 | 0 | -26.6% | 0 |
| latest print Q3 2010 (2010-10-21 to 2010-12-30) | 11 | -23.9% | -26.4% to -16.8% | 0 | 0 | -32.5% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -29.3% to +2.0%
1y range -17.7 35.6 excess 2y -69.7 -37.9
drawdown -59.0 -32.1

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 43 | -7.0% | -34.8% to +17.3% | 0 | 0 | -25.3% | 0 |
| class RICH, legacy tier BUY (2011-05-06 to 2011-07-29) | 6 | -23.0% | -26.1% to -16.8% | 0 | 0 | -38.6% | 6 |
| class FAIR, legacy tier BUY (2011-05-20 to 2011-06-17) | 3 | -21.4% | -21.4% to -20.9% | 0 | 0 | -38.6% | 0 |
| FY10E €0.556 (last full year, FY09) (2011-01-07 to 2011-02-18) | 7 | -27.0% | -34.8% to -16.7% | 0 | 0 | -40.2% | 0 |
| FY11E €0.52 (last full year, FY10) (2011-02-25 to 2011-02-25) | 1 | -31.9% | -31.9% to -31.9% | 0 | 0 | -41.1% | 0 |
| FY11E €0.527 (last full year, FY10) (2011-03-04 to 2011-12-30) | 44 | -7.0% | -33.5% to +17.3% | 0 | 0 | -25.3% | 6 |
| latest print Q3 2010 (2011-01-07 to 2011-02-18) | 7 | -27.0% | -34.8% to -16.7% | 0 | 0 | -40.2% | 0 |
| latest print Q4 2010 (2011-02-25 to 2011-04-29) | 10 | -28.0% | -33.5% to -21.4% | 0 | 0 | -40.3% | 0 |
| latest print Q1 2011 (2011-05-06 to 2011-07-15) | 11 | -22.1% | -26.1% to -18.1% | 0 | 0 | -38.6% | 4 |
| latest print Q2 2011 (2011-07-22 to 2011-10-21) | 14 | -2.7% | -23.0% to +3.5% | 0 | 0 | -20.9% | 2 |
| latest print Q3 2011 (2011-10-28 to 2011-12-30) | 10 | +8.1% | -4.0% to +17.3% | 0 | 0 | -15.8% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -16.1% to +48.0%
1y range -46.3 -4.8 excess 2y -56.7 -36.0
drawdown -59.0 -46.5

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +61.0% | +10.0% to +118.4% | 40 | 38 | +28.1% | 40 |
| FY11E €0.527 (last full year, FY10) (2012-01-06 to 2012-02-17) | 7 | +12.5% | +10.0% to +15.6% | 0 | 0 | -9.0% | 0 |
| FY12E €0.482 (last full year, FY11) (2012-02-24 to 2012-12-28) | 45 | +63.8% | +18.9% to +118.4% | 40 | 38 | +31.4% | 40 |
| latest print Q3 2011 (2012-01-06 to 2012-02-17) | 7 | +12.5% | +10.0% to +15.6% | 0 | 0 | -9.0% | 0 |
| latest print Q4 2011 (2012-02-24 to 2012-05-04) | 11 | +34.2% | +18.9% to +63.9% | 6 | 5 | +2.4% | 6 |
| latest print Q1 2012 (2012-05-11 to 2012-07-20) | 11 | +73.8% | +64.8% to +105.5% | 11 | 11 | +33.2% | 11 |
| latest print Q2 2012 (2012-07-26 to 2012-10-19) | 13 | +76.1% | +46.7% to +118.4% | 13 | 13 | +41.5% | 13 |
| latest print Q3 2012 (2012-10-25 to 2012-12-28) | 10 | +57.2% | +49.5% to +73.5% | 10 | 9 | +31.5% | 10 |
3y (52 dates with one): 45 of 52 cleared, 41 beat SPY; range +37.6% to +155.6%
1y range -13.7 56.7 excess 2y -36.1 68.3
drawdown -44.1 -16.1

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-07-19) | 27 | +68.4% | +48.3% to +81.4% | 27 | 27 | +39.3% | 27 |
| class FAIR, legacy tier BUY (2013-05-10 to 2013-05-17) | 2 | +58.1% | +56.3% to +58.1% | 2 | 2 | +33.2% | 0 |
| class RICH, legacy tier BUY (2013-07-25 to 2013-12-31) | 24 | +53.7% | +46.9% to +71.8% | 24 | 24 | +36.9% | 0 |
| FY12E €0.482 (last full year, FY11) (2013-01-04 to 2013-02-08) | 6 | +61.4% | +48.3% to +73.6% | 6 | 6 | +30.5% | 6 |
| FY13E €0.46 (last full year, FY12) (2013-02-15 to 2013-03-01) | 3 | +73.7% | +73.3% to +78.2% | 3 | 3 | +45.9% | 3 |
| FY13E €0.459 (last full year, FY12) (2013-03-08 to 2013-04-19) | 7 | +72.5% | +58.3% to +81.4% | 7 | 7 | +44.0% | 7 |
| FY13E €0.4409 (the Q1 2013 presentation's net profit range) (2013-04-25 to 2013-12-31) | 37 | +56.4% | +46.9% to +78.0% | 37 | 37 | +37.2% | 11 |
| latest print Q3 2012 (2013-01-04 to 2013-02-08) | 6 | +61.4% | +48.3% to +73.6% | 6 | 6 | +30.5% | 6 |
| latest print Q4 2012 (2013-02-15 to 2013-04-19) | 10 | +73.4% | +58.3% to +81.4% | 10 | 10 | +45.9% | 10 |
| latest print Q1 2013 (2013-04-25 to 2013-07-19) | 13 | +64.2% | +55.4% to +78.0% | 13 | 13 | +38.3% | 11 |
| latest print Q2 2013 (2013-07-25 to 2013-10-18) | 13 | +55.7% | +47.2% to +71.8% | 13 | 13 | +38.7% | 0 |
| latest print Q3 2013 (2013-10-24 to 2013-12-31) | 11 | +53.7% | +46.9% to +60.0% | 11 | 11 | +32.5% | 0 |
3y (53 dates with one): 41 of 53 cleared, 53 beat SPY; range +34.0% to +90.9%
1y range 16.1 48.1 excess 2y 4.4 47.9
drawdown -12.7 -9.2

# IBE 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 208 models of 2014-2017 were built, validated, firewalled, committed and
pushed (retro/README.md, "IBE 2014-2017"), and after the 2008-2013 findings above were first opened. Hypotheses only; none may feed
`retro/facts/IBE.json`, `retro/build_ibe.py`, the engine or any rule of any ticker. Tables: `python3 retro/generators/ibe/findings_tables.py
2014,2015,2016,2017` (2-year total returns in euros, dividends in; "call held" is `call_check_2y`; the benchmark is SPY in dollars, the
BMW question, unadjusted).

## What happened, in one paragraph

The stock (as traded) was €4.76 on 2014-01-10, €5.39-6.67 through 2015-2016 and €6.46 on 2017-12-29. Over two years (dividends in) the 51
dates of 2014 returned -0.4% to +52.7%, those of 2015 +1.8% to +27.7%, those of 2016 +4.9% to +30.1% and those of 2017 +24.7% to +55.8%.
The models said RICH on all 208 dates (AVOID 202, BUY 5, ACCUMULATE 1); the call held on 97 of 208 (2014: 7 of 51; 2015: 42 of 53; 2016:
46 of 52; 2017: 2 of 52), the 15%/yr hurdle was cleared on 45 (14, 0, 0, 31) and SPY beaten on 109 (43, 11, 6, 49). Scenario landings at
two years: BULL 156, XBULL 52.

## Observations (hypotheses)

1. **RICH held in the middle and failed at both ends.** The class rested on a price of 10.3-18.2x the standing EPS against a window
   median of 12.5-13.0x that holds the 2009-2013 crisis multiples. From early 2015 to late 2016 the stock went sideways and the call held
   (88 of 105 dates); the dates of early 2014 (a re-rating already under way) and of 2017 (another one) rose 25-56% in two years. Hypothesis:
   a ten-year window dominated by a sovereign and regulatory crisis sets a low anchor; a regulated utility's multiple moves with the
   rates and the regulatory risk premium, neither of which the frozen method reads, so the window alone calls a re-rating RICH.
2. **The early-2014 class came from BASE, not the multiple.** On the 6 dates of January-February 2014 the stock traded at 10.3-10.8x,
   below the 12.5x median, and the legacy tier said BUY or ACCUMULATE; the class was RICH because BASE took Q3 2013's -10.5% revenue (a
   quarter of falling pass-through revenue and the first IFRS 11 effects) while the gross margin held. All 6 returned +38.9% to +52.7%.
   Hypothesis: for a utility, revenue growth is a poor stand-in for earnings growth (fuel and pass-through costs move revenue, not
   margin); a margin-based BASE would be a new method version.
3. **The guides and the FY2013 call did almost nothing.** The 2014 net profit point (≈2.300) moved 8 tiers and no class, the 2016 ~5% and
   its bound none, FY2013 excluded on the gross reading of the mirror test 2 tiers, the recurring net profit none, the ten-year cut none.
   Only the signals at XBULL moved classes (6, the early-2014 dates, RICH to CHEAP, all of which rose).
4. **Beating SPY and clearing the hurdle were different questions** (the BMW benchmark question): in 2014 the stock beat SPY on 43 of 51
   dates while clearing 15%/yr on 14; in 2015-2016 it beat SPY on 17 of 105 though its euro returns were positive on every date.
5. Profile drift: today's profile reads IBE as DURABLE, risk 1; on these dates the filings gave DURABLE, risk 2 and no live theme in scope
   (CLOUD, ECOMMERCE, STREAMING and ENERGY_TRANSITION read as out of scope). Nothing of it enters a model.

## Tables (2014-2017)
### 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2014-01-10 to 2014-01-10) | 1 | +46.4% | +46.4% to +46.4% | 1 | 1 | +29.7% | 0 |
| class RICH, legacy tier BUY (2014-01-17 to 2014-02-14) | 5 | +48.5% | +38.9% to +52.7% | 5 | 5 | +35.4% | 0 |
| class RICH, legacy tier AVOID (2014-02-20 to 2014-12-24) | 45 | +18.8% | -0.4% to +40.0% | 8 | 37 | +13.3% | 7 |
| FY13E €0.4409 (the Q1 2013 presentation's net profit range) (2014-01-10 to 2014-02-14) | 6 | +48.5% | +38.9% to +52.7% | 6 | 6 | +35.4% | 0 |
| FY14E €0.3686 (the Investor Day 2014 presentation's net profit guide) (2014-02-20 to 2014-12-24) | 45 | +18.8% | -0.4% to +40.0% | 8 | 37 | +13.3% | 7 |
| latest print Q3 2013 (2014-01-10 to 2014-02-14) | 6 | +48.5% | +38.9% to +52.7% | 6 | 6 | +35.4% | 0 |
| latest print Q4 2013 (2014-02-20 to 2014-04-25) | 10 | +33.9% | +25.2% to +40.0% | 7 | 10 | +28.8% | 0 |
| latest print Q1 2014 (2014-05-02 to 2014-07-18) | 12 | +21.2% | +8.9% to +33.9% | 1 | 12 | +15.2% | 0 |
| latest print Q2 2014 (2014-07-24 to 2014-10-17) | 13 | +16.4% | +12.7% to +22.0% | 0 | 10 | +10.5% | 2 |
| latest print Q3 2014 (2014-10-23 to 2014-12-24) | 10 | +12.9% | -0.4% to +20.5% | 0 | 5 | +8.4% | 5 |
3y (51 dates with one): 2 of 51 cleared, 39 beat SPY; range +22.8% to +54.9%
1y range 6.9 40.3 excess 2y -10.7 39.8
drawdown -19.2 -10.5

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +15.4% | +1.8% to +27.7% | 0 | 11 | +0.7% | 42 |
| FY14E €0.3686 (the Investor Day 2014 presentation's net profit guide) (2015-01-02 to 2015-02-13) | 7 | +11.4% | +1.8% to +17.3% | 0 | 2 | +2.0% | 5 |
| FY15E €0.36 (last full year, FY14) (2015-02-19 to 2015-02-19) | 1 | +8.9% | +8.9% to +8.9% | 0 | 0 | +0.7% | 1 |
| FY15E €0.366 (last full year, FY14) (2015-02-27 to 2015-12-31) | 45 | +16.1% | +5.1% to +27.7% | 0 | 9 | +0.6% | 36 |
| latest print Q3 2014 (2015-01-02 to 2015-02-13) | 7 | +11.4% | +1.8% to +17.3% | 0 | 2 | +2.0% | 5 |
| latest print Q4 2014 (2015-02-19 to 2015-04-24) | 10 | +16.1% | +8.9% to +18.7% | 0 | 4 | -0.0% | 6 |
| latest print Q1 2015 (2015-04-30 to 2015-07-17) | 12 | +19.8% | +15.2% to +25.6% | 0 | 5 | +0.4% | 7 |
| latest print Q2 2015 (2015-07-23 to 2015-10-16) | 13 | +17.2% | +10.8% to +27.7% | 0 | 0 | +4.5% | 13 |
| latest print Q3 2015 (2015-10-22 to 2015-12-31) | 11 | +9.8% | +5.1% to +13.3% | 0 | 0 | +1.1% | 11 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range +7.6% to +33.3%
1y range -12.7 19.6 excess 2y -29.7 5.3
drawdown -19.2 -17.7

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +15.6% | +4.9% to +30.1% | 0 | 6 | +8.5% | 46 |
| FY15E €0.366 (last full year, FY14) (2016-01-08 to 2016-02-19) | 7 | +11.3% | +8.8% to +14.5% | 0 | 0 | +7.1% | 7 |
| FY16E €0.38 (last full year, FY15) (2016-02-25 to 2016-02-25) | 1 | +11.0% | +11.0% to +11.0% | 0 | 0 | +12.7% | 1 |
| FY16E €0.381 (last full year, FY15) (2016-03-04 to 2016-12-30) | 32 | +17.6% | +4.9% to +29.9% | 0 | 6 | +8.9% | 26 |
| FY16E €0.3975 (the Q1 2016 presentation's net profit guide) (2016-04-28 to 2016-07-15) | 12 | +16.6% | +9.1% to +30.1% | 0 | 0 | +9.2% | 12 |
| latest print Q3 2015 (2016-01-08 to 2016-02-19) | 7 | +11.3% | +8.8% to +14.5% | 0 | 0 | +7.1% | 7 |
| latest print Q4 2015 (2016-02-25 to 2016-04-22) | 9 | +10.2% | +4.9% to +13.2% | 0 | 0 | +11.9% | 9 |
| latest print Q1 2016 (2016-04-28 to 2016-07-15) | 12 | +16.6% | +9.1% to +30.1% | 0 | 0 | +9.2% | 12 |
| latest print Q2 2016 (2016-07-21 to 2016-10-21) | 14 | +18.3% | +10.6% to +21.9% | 0 | 0 | +7.6% | 14 |
| latest print Q3 2016 (2016-10-27 to 2016-12-30) | 10 | +26.1% | +11.8% to +29.9% | 0 | 6 | +9.9% | 4 |
3y (52 dates with one): 31 of 52 cleared, 36 beat SPY; range +22.7% to +81.2%
1y range -6.2 34.3 excess 2y -41.7 13.6
drawdown -20.5 -14.2

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +35.8% | +24.7% to +55.8% | 31 | 49 | +7.8% | 2 |
| FY16E €0.381 (last full year, FY15) (2017-01-06 to 2017-02-17) | 7 | +30.7% | +24.7% to +33.5% | 1 | 7 | +8.1% | 0 |
| FY17E €0.43 (last full year, FY16) (2017-02-23 to 2017-02-23) | 1 | +29.5% | +29.5% to +29.5% | 0 | 1 | +4.7% | 0 |
| FY17E €0.421 (last full year, FY16) (2017-03-03 to 2017-12-29) | 44 | +39.4% | +25.1% to +55.8% | 30 | 41 | +7.8% | 2 |
| latest print Q3 2016 (2017-01-06 to 2017-02-17) | 7 | +30.7% | +24.7% to +33.5% | 1 | 7 | +8.1% | 0 |
| latest print Q4 2016 (2017-02-23 to 2017-04-21) | 9 | +29.2% | +25.4% to +30.2% | 0 | 7 | +2.6% | 1 |
| latest print Q1 2017 (2017-04-27 to 2017-07-14) | 12 | +33.2% | +25.1% to +39.4% | 6 | 11 | +0.6% | 1 |
| latest print Q2 2017 (2017-07-21 to 2017-11-03) | 16 | +46.1% | +35.7% to +55.8% | 16 | 16 | +13.7% | 0 |
| latest print Q3 2017 (2017-11-08 to 2017-12-29) | 8 | +47.0% | +40.7% to +54.8% | 8 | 8 | +26.8% | 0 |
3y (52 dates with one): 42 of 52 cleared, 52 beat SPY; range +43.2% to +100.6%
1y range -9.2 19.2 excess 2y -3.4 36.0
drawdown -20.5 -14.7


# IBE 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 209 models of 2018-2021 were built, validated, firewalled, committed and
pushed (retro/README.md, "IBE 2018-2021"), and after the 2008-2017 findings above were first opened. Hypotheses only; none may feed
`retro/facts/IBE.json`, `retro/build_ibe.py`, the engine or any rule of any ticker. Tables: `python3 retro/generators/ibe/findings_tables.py
2018,2019,2020,2021` (2-year total returns in euros, dividends in; "call held" is `call_check_2y`; the benchmark is SPY in dollars, the BMW
question, unadjusted).

## What happened, in one paragraph

The stock (as traded) was €6.74 on 2018-01-05, its low of the range €5.76 on 2018-03-23, €6.9-9.4 in 2019, €8.5-11.7 in 2020 (its high
€12.51 on 2021-01-08) and €10.41 on 2021-12-30. Over two years (dividends in) the 52 dates of 2018 returned +43.6% to +98.1%, those of 2019
+0.8% to +88.3%, those of 2020 -11.1% to +35.3% and those of 2021 -4.4% to +32.3%. The models said RICH on 157 dates, FAIR on 41 and CHEAP
on 11; the call held on 108 of 209 (2018: 8 of 52; 2019: 31 of 52; 2020: 52 of 53; 2021: 17 of 52), the 15%/yr hurdle was cleared on 76
(52, 22, 1, 1) and SPY beaten on 117 (52, 19, 0, 46). Scenario landings at two years: XBULL 146, BULL 31, BASE 32.

## Observations (hypotheses)

1. **The re-rating of 2018-2019 beat every class but CHEAP.** All 52 dates of 2018 cleared the hurdle and beat SPY; the 20 RICH dates of
   2018 rose 43.6-88.8%, the 25 FAIR 54.4-98.1%, and only the 7 CHEAP (March-April and late October 2018) and 1 FAIR were called right. The class rested
   on a price of 12.1-16.0x the standing EPS against a ten-year window median of 12.7-13.0x that still holds 2008-2016's sovereign and
   regulatory crisis years; the stock re-rated to 15-23x by 2020 with the renewables-heavy utilities (the 2014-2017 pattern again, now
   twice). Hypothesis: for a regulated, growing utility the window's median is a stale anchor once the crisis years dominate it; a
   five-year window would have moved 58 classes, mostly FAIR to CHEAP, all in the rising years.
2. **RICH held once the re-rating was in the price.** From mid-2019 to 2020 the RICH calls held (30 of 45 in 2019 from the Q1 2019 print,
   52 of 53 in 2020), the 2-year returns falling to -11.1% to +35.3% and none of 2020's dates beating SPY. The same rule that missed the
   start of the move was right near its top. Hypothesis: the method's multiple test is a level test, not a trend test; it is right about
   where a utility sits against its own history only when the history is from the same rate and regulatory regime.
3. **BASE on Neoenergia's consolidation helped, by accident.** Every CHEAP and FAIR date of 2018 rested on BASE (Q4 2017, Q2 and Q3 2018
   revenue +22-24% with Neoenergia consolidated against year-ago quarters without it); the 2008-2009 batch had the same acquisition effect
   (ScottishPower, Energy East) and it misled then. Here it pointed the right way for the wrong reason: no hypothesis about acquisition
   growth follows from it; the rule's output was luck in both directions.
4. **The guides and the batch's EPS calls moved little and did not decide outcomes.** The Q1 2018 net profit point (€0.466) moved 6 classes,
   the 2021 range (€0.5905) 9, continuing against total EPS 12, FY2017 excluded 12; the 2019-2020 words read as growth points none. The 2021
   FAIR and CHEAP dates (on the 2021 range and Q2 2021's +23% revenue) returned +11.7% to +32.3% and held on 11 of 13.
5. **Beating SPY and clearing the hurdle were again different questions** (the BMW benchmark question): 2021's dates beat SPY on 46 of 52
   while clearing 15%/yr on 1; 2019's cleared the hurdle on 22 and beat SPY on 19.
6. Profile drift: today's profile reads IBE as DURABLE, risk 1; on these dates the filings gave DURABLE, risk 2 and no live theme in scope
   (EV and CRYPTO read as out of scope with the others). Nothing of it enters a model.

## Tables (2018-2021)
### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-07-20) | 15 | +64.3% | +46.3% to +88.8% | 15 | 15 | +38.7% | 0 |
| class FAIR, legacy tier BUY (2018-02-22 to 2018-10-12) | 5 | +75.1% | +54.4% to +98.1% | 5 | 5 | +47.2% | 0 |
| class CHEAP, legacy tier BUY (2018-03-02 to 2018-04-06) | 5 | +59.6% | +49.0% to +92.8% | 5 | 5 | +50.7% | 5 |
| class RICH, legacy tier WATCHLIST (2018-04-26 to 2018-06-08) | 5 | +56.2% | +43.6% to +70.5% | 5 | 5 | +45.2% | 0 |
| class FAIR, legacy tier ACCUMULATE (2018-07-26 to 2018-12-07) | 17 | +80.3% | +72.3% to +86.3% | 17 | 17 | +51.0% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2018-10-25 to 2018-11-02) | 2 | +80.0% | +76.7% to +80.0% | 2 | 2 | +57.1% | 2 |
| class FAIR, legacy tier WATCHLIST (2018-12-14 to 2018-12-28) | 3 | +71.2% | +71.0% to +79.9% | 3 | 3 | +45.5% | 1 |
| FY17E €0.421 (last full year, FY16) (2018-01-05 to 2018-02-16) | 7 | +58.3% | +46.3% to +88.8% | 7 | 7 | +30.0% | 0 |
| FY18E €0.44 (last full year, FY17) (2018-02-22 to 2018-02-22) | 1 | +98.1% | +98.1% to +98.1% | 1 | 1 | +47.2% | 0 |
| FY18E €0.478 (last full year, FY17) (2018-03-02 to 2018-04-20) | 8 | +59.6% | +49.0% to +92.8% | 8 | 8 | +50.2% | 5 |
| FY18E €0.466 (the Q1 2018 presentation's net profit guide) (2018-04-26 to 2018-12-28) | 36 | +78.6% | +43.6% to +97.0% | 36 | 36 | +48.0% | 3 |
| latest print Q3 2017 (2018-01-05 to 2018-02-16) | 7 | +58.3% | +46.3% to +88.8% | 7 | 7 | +30.0% | 0 |
| latest print Q4 2017 (2018-02-22 to 2018-04-20) | 9 | +59.6% | +49.0% to +98.1% | 9 | 9 | +49.9% | 5 |
| latest print Q1 2018 (2018-04-26 to 2018-07-20) | 13 | +64.3% | +43.6% to +79.1% | 13 | 13 | +40.5% | 0 |
| latest print Q2 2018 (2018-07-26 to 2018-10-19) | 13 | +79.6% | +72.3% to +97.0% | 13 | 13 | +50.2% | 0 |
| latest print Q3 2018 (2018-10-25 to 2018-12-28) | 10 | +80.0% | +71.0% to +85.1% | 10 | 10 | +51.3% | 3 |
3y (52 dates with one): 52 of 52 cleared, 43 beat SPY; range +55.4% to +109.8%
1y range 9.6 59.4 excess 2y 13.5 74.0
drawdown -27.3 -13.9

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2019-01-04 to 2019-02-15) | 7 | +76.1% | +58.9% to +88.3% | 7 | 7 | +46.2% | 1 |
| class RICH, legacy tier AVOID (2019-02-21 to 2019-12-27) | 45 | +26.9% | +0.8% to +58.8% | 15 | 12 | +23.8% | 30 |
| FY18E €0.466 (the Q1 2018 presentation's net profit guide) (2019-01-04 to 2019-02-15) | 7 | +76.1% | +58.9% to +88.3% | 7 | 7 | +46.2% | 1 |
| FY19E €0.47 (last full year, FY18) (2019-02-21 to 2019-02-21) | 1 | +52.4% | +52.4% to +52.4% | 1 | 1 | +41.7% | 0 |
| FY19E €0.475 (last full year, FY18) (2019-03-01 to 2019-12-27) | 44 | +26.9% | +0.8% to +58.8% | 14 | 11 | +23.8% | 30 |
| latest print Q3 2018 (2019-01-04 to 2019-02-15) | 7 | +76.1% | +58.9% to +88.3% | 7 | 7 | +46.2% | 1 |
| latest print Q4 2018 (2019-02-21 to 2019-04-18) | 9 | +50.8% | +48.0% to +58.8% | 9 | 9 | +37.5% | 0 |
| latest print Q1 2019 (2019-04-26 to 2019-07-19) | 13 | +31.4% | +26.8% to +53.3% | 6 | 3 | +29.3% | 7 |
| latest print Q2 2019 (2019-07-25 to 2019-10-25) | 14 | +19.3% | +0.8% to +30.2% | 0 | 0 | +18.1% | 14 |
| latest print Q3 2019 (2019-10-31 to 2019-12-27) | 9 | +20.3% | +13.9% to +24.9% | 0 | 0 | +19.5% | 9 |
3y (52 dates with one): 6 of 52 cleared, 10 beat SPY; range +15.2% to +63.7%
1y range 8.4 56.1 excess 2y -48.7 37.7
drawdown -30.9 -27.3

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 53 | +6.5% | -11.1% to +35.3% | 1 | 0 | -3.6% | 52 |
| FY19E €0.475 (last full year, FY18) (2020-01-03 to 2020-02-21) | 8 | +10.9% | -11.1% to +22.8% | 0 | 0 | +5.5% | 8 |
| FY20E €0.54 (last full year, FY19) (2020-02-27 to 2020-02-27) | 1 | -0.2% | -0.2% to -0.2% | 0 | 0 | -4.2% | 1 |
| FY20E €0.534 (last full year, FY19) (2020-03-06 to 2020-12-31) | 44 | +6.5% | -7.7% to +35.3% | 1 | 0 | -4.7% | 43 |
| latest print Q3 2019 (2020-01-03 to 2020-02-21) | 8 | +10.9% | -11.1% to +22.8% | 0 | 0 | +5.5% | 8 |
| latest print Q4 2019 (2020-02-27 to 2020-04-24) | 9 | +21.0% | -7.7% to +29.0% | 0 | 0 | +13.4% | 9 |
| latest print Q1 2020 (2020-04-30 to 2020-07-17) | 12 | +16.0% | -3.7% to +35.3% | 1 | 0 | +3.8% | 11 |
| latest print Q2 2020 (2020-07-23 to 2020-10-16) | 13 | +5.8% | -7.4% to +10.2% | 0 | 0 | -5.8% | 13 |
| latest print Q3 2020 (2020-10-22 to 2020-12-31) | 11 | +1.5% | -3.1% to +9.7% | 0 | 0 | -10.2% | 11 |
3y (53 dates with one): 1 of 53 cleared, 5 beat SPY; range +5.8% to +54.4%
1y range -14.6 41.8 excess 2y -78.3 -3.8
drawdown -30.9 -30.9

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-07-16) | 28 | +10.1% | -4.4% to +22.6% | 0 | 22 | -4.1% | 6 |
| class FAIR, legacy tier WATCHLIST (2021-07-22 to 2021-09-10) | 7 | +17.1% | +11.7% to +21.9% | 0 | 7 | +7.6% | 7 |
| class RICH, legacy tier WATCHLIST (2021-08-20 to 2021-12-30) | 11 | +22.1% | +7.6% to +30.9% | 0 | 11 | +9.8% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2021-09-17 to 2021-10-08) | 3 | +28.7% | +17.5% to +29.2% | 0 | 3 | +17.1% | 3 |
| class CHEAP, legacy tier BUY (2021-10-01 to 2021-10-01) | 1 | +32.3% | +32.3% to +32.3% | 1 | 1 | +25.8% | 1 |
| class FAIR, legacy tier ACCUMULATE (2021-10-15 to 2021-10-22) | 2 | +21.8% | +16.5% to +21.8% | 0 | 2 | +16.5% | 0 |
| FY20E €0.534 (last full year, FY19) (2021-01-08 to 2021-02-19) | 7 | +3.3% | -4.4% to +12.1% | 0 | 1 | -8.0% | 6 |
| FY21E €0.5905 (the FY2020 results presentation's net profit range) (2021-02-25 to 2021-12-30) | 45 | +16.5% | +6.6% to +32.3% | 1 | 45 | +5.3% | 11 |
| latest print Q3 2020 (2021-01-08 to 2021-02-19) | 7 | +3.3% | -4.4% to +12.1% | 0 | 1 | -8.0% | 6 |
| latest print Q4 2020 (2021-02-25 to 2021-05-07) | 11 | +9.8% | +6.6% to +14.4% | 0 | 11 | -4.3% | 0 |
| latest print Q1 2021 (2021-05-13 to 2021-07-16) | 10 | +18.0% | +8.4% to +22.6% | 0 | 10 | +0.8% | 0 |
| latest print Q2 2021 (2021-07-22 to 2021-10-22) | 14 | +17.8% | +7.6% to +32.3% | 1 | 14 | +8.7% | 11 |
| latest print Q3 2021 (2021-10-28 to 2021-12-30) | 10 | +23.2% | +10.4% to +30.9% | 0 | 10 | +10.4% | 0 |
3y (52 dates with one): 7 of 52 cleared, 23 beat SPY; range +6.9% to +76.6%
1y range -14.6 17.7 excess 2y -10.4 30.9
drawdown -31.0 -19.3
landing {'XBULL': 146, 'BULL': 31, 'BASE': 32}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "DURABLE", "reviewed": "2026-09-22", "risk": 1, "why": "Iberdrola: regulated networks + renewables co'}
no 2-year horizon yet: 0 [] []

# IBE 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 258 models of 2022-2026 were built, validated, firewalled, committed and
pushed (retro/README.md, "IBE 2022-2026"), and after the 2008-2021 findings above were first opened. Hypotheses only; none may feed
`retro/facts/IBE.json`, `retro/build_ibe.py`, the engine or any rule of any ticker. Tables: `python3 retro/generators/ibe/findings_tables.py
2022,2023,2024,2025,2026` (2-year total returns in euros, dividends in; "call held" is `call_check_2y`; the benchmark is SPY in dollars, the
BMW question, unadjusted). The 104 dates from 2024-12-20 on have no 2-year outcome yet (computed 2026-12-18).

## What happened, in one paragraph

The stock (as traded) was €10.26 on 2022-01-07, its low of the range €8.96 on 2022-03-04, €10.1-12.0 in 2023, €10.5-14.0 in 2024,
€13.2-18.3 in 2025 and €18.4-23.8 in 2026 (€23.82 on 2026-12-04). Over two years (dividends in) the 52 dates of 2022 returned +12.5% to
+58.9%, those of 2023 +30.7% to +76.8% and the 50 of 2024 to 2024-12-13 +57.9% to +102.8%; over one year the 50 dates of 2025 with one
returned +24.8% to +54.7% and beat SPY on 46. The models said RICH on 186 dates, CHEAP on 66 and FAIR on 6; of the 154 with a 2-year
outcome the call held on 57 (2022: 29 of 52; 2023: 28 of 52; 2024: 0 of 50), the 15%/yr hurdle was cleared on 116 (15, 51, 50) and SPY
beaten on 100 (12, 38, 50). By class: CHEAP held on 48 of 66, FAIR on 5 of 6, RICH on 4 of 82. Scenario landings at two years: XBULL 73,
BASE 60, BEAR 21.

## Observations (hypotheses)

1. **CHEAP held where it was said, mostly for the wrong reason.** The 66 CHEAP dates (2022-02-24 to 2023-07-21) returned +12.5% to +58.9%
   and held on 48. They rested on BASE, the latest quarter's revenue growth of +20% to +46% in 2022, which was the year's energy prices
   passed through to revenue, not volume or margin; the price itself sat at 13.9-18.2x the standing EPS, around the window's 14.7-15.8x
   median. As with ScottishPower and Energy East (2008) and Neoenergia (2018), a revenue jump the frozen BASE reads as growth pointed the
   right way by accident. No hypothesis about revenue-led BASE follows; the rule's output was luck again.
2. **RICH missed the re-rating for the third time.** From 2023-07-28 every date was RICH; of the 82 RICH dates with a 2-year outcome (9 of them
   in 2022) 73 cleared the hurdle and 4 held, the 50 of 2024 rising +57.9% to +102.8% and all beating SPY. The stock moved from 15-18x to 22-28x the
   standing EPS as the group turned to regulated networks (the Avangrid and Neoenergia buy-outs, Electricity North West, the €5bn share
   issue for networks) while the ten-year window's median stayed 15.5-17.0x. As in 2014-2017 and 2018-2019, the level test against the
   stock's own history read a regime change as expensive. Hypothesis: for a utility whose mix shifts toward regulated networks, a P/E
   window from the old mix is a stale anchor; the five-year window moved only 18 classes here, as 2016-2021 already held higher multiples.
3. **The no-field guides were conservative and did not decide outcomes.** After 2022 every guide gave no field, so the standing EPS was the
   last full year's (FY22's €0.655 through 2023, FY23's €0.718 for most of 2024) while the company kept raising its outlook in words and
   delivered: reported net profit grew +10.7% in 2023, +16.8% in 2024 and +12.0% in 2025. Reading the words as growth points moved 7
   classes, the asset-rotation gains as one-offs 0, the levy range 0: with the price this far above the median no reasonable EPS reading
   would have turned 2024 from RICH. Hypothesis: the 'no field' encodings cost little here; the anchor, not the EPS, decided the calls.
4. **The Mexico restatement and the 2026 continuing-operations question did not matter** (0 classes each): the history's €0.840 for 2024
   became €0.590 in March 2026, when the price was already 26-28x either figure.
5. **Beating SPY and clearing the hurdle were again different questions** (the BMW benchmark question): 2022's dates cleared 15%/yr on 15
   and beat SPY on 12 at two years, but beat SPY on 30 at one year; 2023's cleared the hurdle on 51 and beat SPY on 38; 2024's did both on
   all 50.
6. Profile drift: today's profile reads IBE as DURABLE, risk 1; on these dates the filings gave DURABLE, risk 2 and no live theme in scope
   (GENAI and GLP1 read as out of scope with the others). Nothing of it enters a model.

## Tables (2022-2024)

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2022-01-07 to 2022-05-27) | 8 | +20.3% | +13.5% to +27.4% | 0 | 5 | +10.1% | 3 |
| class FAIR, legacy tier ACCUMULATE (2022-02-11 to 2022-07-01) | 6 | +26.6% | +18.4% to +28.6% | 0 | 2 | +8.8% | 5 |
| class CHEAP, legacy tier BUY (2022-02-24 to 2022-12-30) | 31 | +31.4% | +22.4% to +58.9% | 14 | 5 | +13.9% | 19 |
| class CHEAP, legacy tier ACCUMULATE (2022-04-08 to 2022-07-22) | 6 | +27.7% | +12.5% to +32.3% | 1 | 0 | +11.7% | 1 |
| class RICH, legacy tier ACCUMULATE (2022-06-03 to 2022-06-03) | 1 | +22.5% | +22.5% to +22.5% | 0 | 0 | +3.7% | 1 |
| FY21E €0.5905 (the FY2020 results presentation's net profit range) (2022-01-07 to 2022-02-18) | 7 | +24.0% | +18.1% to +27.4% | 0 | 7 | +12.5% | 2 |
| FY22E €0.644 (the FY2021 results presentation's net profit range) (2022-02-24 to 2022-12-30) | 45 | +29.6% | +12.5% to +58.9% | 15 | 5 | +12.1% | 27 |
| latest print Q3 2021 (2022-01-07 to 2022-02-18) | 7 | +24.0% | +18.1% to +27.4% | 0 | 7 | +12.5% | 2 |
| latest print Q4 2021 (2022-02-24 to 2022-04-22) | 9 | +22.7% | +12.5% to +29.6% | 0 | 5 | +13.9% | 5 |
| latest print Q1 2022 (2022-04-28 to 2022-07-22) | 13 | +27.5% | +13.5% to +32.3% | 1 | 0 | +8.8% | 8 |
| latest print Q2 2022 (2022-07-28 to 2022-10-21) | 13 | +34.4% | +22.6% to +58.9% | 7 | 0 | +9.0% | 7 |
| latest print Q3 2022 (2022-10-27 to 2022-12-30) | 10 | +34.3% | +30.0% to +47.7% | 7 | 0 | +14.0% | 7 |
3y (52 dates with one): 47 of 52 cleared, 41 beat SPY; range +46.9% to +96.9%
1y range 1.7 24.7 excess 2y -28.9 23.4
drawdown -19.3 -18.7

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-07-21) | 26 | +40.0% | +30.7% to +52.1% | 25 | 14 | +16.1% | 25 |
| class CHEAP, legacy tier ACCUMULATE (2023-04-27 to 2023-06-30) | 3 | +40.0% | +37.5% to +45.6% | 3 | 2 | +12.3% | 3 |
| class RICH, legacy tier AVOID (2023-07-28 to 2023-12-29) | 15 | +60.3% | +43.3% to +74.8% | 15 | 14 | +31.9% | 0 |
| class RICH, legacy tier WATCHLIST (2023-08-18 to 2023-11-10) | 8 | +75.4% | +62.7% to +76.8% | 8 | 8 | +41.4% | 0 |
| FY22E €0.644 (the FY2021 results presentation's net profit range) (2023-01-06 to 2023-02-17) | 7 | +34.0% | +30.7% to +38.3% | 6 | 0 | +14.9% | 6 |
| FY23E €0.652 (last full year, FY22) (2023-02-23 to 2023-02-23) | 1 | +33.7% | +33.7% to +33.7% | 1 | 0 | +15.7% | 1 |
| FY23E €0.655 (last full year, FY22) (2023-03-03 to 2023-12-29) | 44 | +53.2% | +37.5% to +76.8% | 44 | 38 | +30.6% | 21 |
| latest print Q3 2022 (2023-01-06 to 2023-02-17) | 7 | +34.0% | +30.7% to +38.3% | 6 | 0 | +14.9% | 6 |
| latest print Q4 2022 (2023-02-23 to 2023-04-21) | 9 | +39.0% | +33.7% to +40.5% | 9 | 4 | +15.7% | 9 |
| latest print Q1 2023 (2023-04-27 to 2023-07-21) | 13 | +47.1% | +37.5% to +52.1% | 13 | 12 | +16.9% | 13 |
| latest print Q2 2023 (2023-07-28 to 2023-10-20) | 13 | +58.0% | +43.3% to +76.2% | 13 | 12 | +33.6% | 0 |
| latest print Q3 2023 (2023-10-27 to 2023-12-29) | 10 | +71.6% | +62.4% to +76.8% | 10 | 10 | +36.2% | 0 |
3y (50 dates with one): 50 of 52 cleared, 49 beat SPY; range +78.7% to +133.6%
1y range 0.1 40.3 excess 2y -22.3 23.9
drawdown -18.7 -12.9

### 2024 (50 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-13) | 21 | +68.6% | +57.9% to +87.1% | 21 | 21 | +43.2% | 0 |
| class RICH, legacy tier WATCHLIST (2024-02-09 to 2024-08-23) | 6 | +78.0% | +66.0% to +97.9% | 6 | 6 | +52.2% | 0 |
| class RICH, legacy tier BUY (2024-02-23 to 2024-07-19) | 12 | +91.8% | +77.3% to +102.8% | 12 | 12 | +52.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2024-05-10 to 2024-08-09) | 11 | +81.3% | +69.6% to +90.8% | 11 | 11 | +47.8% | 0 |
| FY23E €0.655 (last full year, FY22) (2024-01-05 to 2024-02-16) | 7 | +81.6% | +64.7% to +97.9% | 7 | 7 | +46.2% | 0 |
| FY24E €0.8017 (the FY2023 results presentation's net profit guide) (2024-02-23 to 2024-04-19) | 9 | +91.8% | +77.3% to +102.8% | 9 | 9 | +52.8% | 0 |
| FY24E €0.718 (last full year, FY23) (2024-04-25 to 2024-12-13) | 34 | +76.7% | +57.9% to +92.2% | 34 | 34 | +48.1% | 0 |
| latest print Q3 2023 (2024-01-05 to 2024-02-16) | 7 | +81.6% | +64.7% to +97.9% | 7 | 7 | +46.2% | 0 |
| latest print Q4 2023 (2024-02-23 to 2024-04-19) | 9 | +91.8% | +77.3% to +102.8% | 9 | 9 | +52.8% | 0 |
| latest print Q1 2024 (2024-04-25 to 2024-07-19) | 13 | +81.3% | +66.0% to +92.2% | 13 | 13 | +47.8% | 0 |
| latest print Q2 2024 (2024-07-25 to 2024-10-18) | 13 | +65.9% | +57.9% to +85.6% | 13 | 13 | +44.9% | 0 |
| latest print Q3 2024 (2024-10-24 to 2024-12-13) | 8 | +81.9% | +65.6% to +87.1% | 8 | 8 | +49.5% | 0 |
3y: none yet
1y range 17.9 41.6 excess 2y 14.7 66.2
drawdown -12.9 -9.9

landing {'BASE': 60, 'BEAR': 21, 'XBULL': 73}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "DURABLE", "reviewed": "2026-09-22", "risk": 1, "why": "Iberdrola: regulated networks + renewables co'}
