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
