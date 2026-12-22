# SGO 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "SGO"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/SGO.json`, `retro/build_sgo.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/sgo/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in;
"call held" is `call_check_2y`). The benchmark is SPY in dollars, as for BMW, IBE and SNW, so the excess returns mix in the euro-dollar
rate. `SERIES.md` prints "$" before euro prices (the shared table's fixed sign). Weekly dates overlap heavily: 105 dates are far
fewer independent observations, here about one fall and one recovery.

**The rights of February 2009 are missing from the returns.** The outcome tool counts closes and dividends. A holder at the close of
2009-02-20 also received a warrant worth about €2.18 a share (theoretical, from €23.80 and the 2-for-7 terms at €14). That understates the
2-year returns of the 60 dates to 2009-02-20 by about 4 to 9 points. Counted as cash, 7 more CHEAP calls would hold (46 instead of 39 of 94).
The outcome files keep the shared method.

## What happened, in one paragraph

The share fell from €59.81 (2008-01-04) to €18.32 (2009-02-27) and ended 2009 at €38.07. The models said CHEAP on 94 of 105 dates.

| Class | Dates | Median 2-yr return | Range | Beat SPY | Call held |
|---|---|---|---|---|---|
| CHEAP | 94 | +9.7% | -35.2% to +145.8% | 33 | 39 |
| FAIR | 4 | -17.8% | -29.5% to -6.9% | 0 | 1 |
| RICH | 7 | -12.8% | -17.4% to -5.6% | 0 | 7 |

## Observations (hypotheses)

1. **CHEAP came far too early.** It held on 5 of the 41 dates from 2008-01-11 to 2008-10-17 (median -20.9%), on 34 of the 43 from 2008-10-23 to
   2009-08-14 (median +65.6%) and on none of the 10 later ones. A low multiple of the last full year's EPS says little while that EPS is
   still to fall: the P/E looked cheapest on earnings of €5.65 and €5.00, and by mid-2009 the half-year profit was down 81%.
2. **The objectives in words carried the warning that the numbers did not.** They went from "croissance modérée" (January 2008) to "proche de celui de
   2007" (July) to "légèrement en-dessous" (October), while the standing EPS did not move. Hypothesis: a cut in a worded objective deserves a
   flag of its own. Test it elsewhere; the frozen rule stays.
3. **The few RICH and FAIR dates of late 2009 were followed by losses** (-20.0% to -5.6% over two years), but so were most CHEAP dates mixed in
   among them (-19.1% to +11.6% from 2009-09-11). The classes alternate week by week there, so this is one episode, not evidence that the class separates.
4. **The legacy tier said BUY on 104 dates.** It carries no timing information in this range.
5. **Scenarios sat too high:** 86 dates landed nearest BEAR and 19 nearest BASE, none nearest BULL or XBULL.
6. **The largest call cuts both ways.** On EPS as reported, 45 CHEAP dates would have read RICH. Which basis works better cannot be told from one
   crisis, and choosing one by this result would be tuning.

## Tables

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2008-01-04 to 2008-01-04) | 1 | -29.5% | -29.5% to -29.5% | 0 | 0 | -50.5% | 1 |
| class CHEAP, legacy tier BUY (2008-01-11 to 2008-12-24) | 51 | -17.8% | -35.2% to +51.5% | 5 | 5 | -17.3% | 8 |
| FY07E €4.62 (2008-01-04 to 2008-01-18) | 3 | -27.6% | -29.5% to -25.1% | 0 | 0 | -48.3% | 1 |
| FY08E €5.65 (2008-01-25 to 2008-12-24) | 49 | -17.4% | -35.2% to +51.5% | 5 | 5 | -17.1% | 8 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | -27.6% | -29.5% to -25.1% | 0 | 0 | -48.3% | 1 |
| latest print Q4 2007 (2008-01-25 to 2008-04-25) | 14 | -24.7% | -32.4% to -17.8% | 0 | 0 | -39.0% | 0 |
| latest print Q1 2008 (2008-05-02 to 2008-07-18) | 12 | -20.2% | -35.2% to +2.0% | 0 | 3 | -27.4% | 3 |
| latest print Q2 2008 (2008-07-25 to 2008-10-17) | 13 | -14.7% | -26.6% to +39.4% | 2 | 1 | -12.3% | 2 |
| latest print Q3 2008 (2008-10-23 to 2008-12-24) | 10 | +29.7% | +16.2% to +51.5% | 3 | 1 | +14.2% | 3 |

3y (52 dates with one): 0 of 52 cleared, 9 beat SPY; range -27.2% to +39.7%

1y range -61.0 48.0 excess 2y -28.8 11.1

drawdown -70.8 -52.3

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-11-27) | 43 | +65.6% | -19.1% to +145.8% | 29 | 28 | +34.0% | 31 |
| class FAIR, legacy tier BUY (2009-09-18 to 2009-12-18) | 3 | -15.5% | -20.0% to -6.9% | 0 | 0 | +5.9% | 0 |
| class RICH, legacy tier BUY (2009-10-09 to 2009-12-31) | 7 | -12.8% | -17.4% to -5.6% | 0 | 0 | +2.3% | 7 |
| FY08E €5.65 (2009-01-02 to 2009-02-13) | 7 | +48.9% | +12.7% to +65.6% | 5 | 2 | +15.4% | 5 |
| FY09E €5 (2009-02-20 to 2009-12-31) | 46 | +61.8% | -20.0% to +145.8% | 24 | 26 | +33.3% | 33 |
| latest print Q3 2008 (2009-01-02 to 2009-02-13) | 7 | +48.9% | +12.7% to +65.6% | 5 | 2 | +15.4% | 5 |
| latest print Q4 2008 (2009-02-20 to 2009-04-24) | 10 | +101.2% | +71.7% to +145.8% | 10 | 10 | +68.2% | 10 |
| latest print Q1 2009 (2009-04-30 to 2009-07-17) | 12 | +80.8% | +63.3% to +111.0% | 12 | 12 | +47.1% | 12 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +7.6% | -11.7% to +61.8% | 2 | 4 | +23.0% | 6 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | -13.2% | -20.0% to +11.6% | 0 | 0 | +4.1% | 5 |

3y (53 dates with one): 6 of 53 cleared, 2 beat SPY; range -20.2% to +111.2%

1y range -9.0 97.0 excess 2y -35.0 60.8

drawdown -52.3 -28.2
