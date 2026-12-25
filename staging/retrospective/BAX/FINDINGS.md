# BAX 2008-2009: hindsight findings (labels, never inputs)

Everything here comes from `outcome.json`, written only after the models, the README section and the firewall result were committed and pushed. These are hypotheses about the method:
no fact sheet, builder, engine or rule may use them. Tables: `python3 retro/generators/bax/findings_tables.py 2008,2009`. All 105 dates have 1-, 2- and 3-year outcomes. Returns
include dividends. The hurdle of 15% a year is +32.2% over two years. "Call held" means that a CHEAP date cleared the hurdle or beat SPY.

**Summary.** 13 of the 96 CHEAP calls held over two years, all from 2008-01-25 to 2008-04-18, and all by beating SPY. No date of either year cleared the hurdle. No date after 2008-04-18 beat SPY.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2008-01-04 to 2008-09-12) | 7 | -33.6% | -35.3% to +4.5% | 0 | 1 | -23.9% | 0 |
| class RICH, legacy tier WATCHLIST (2008-01-11 to 2008-01-18) | 2 | +0.6% | -4.5% to +0.6% | 0 | 2 | -14.1% | 0 |
| class CHEAP, legacy tier BUY (2008-01-25 to 2008-12-26) | 37 | -3.8% | -31.7% to +6.4% | 0 | 13 | -9.7% | 13 |
| class CHEAP, legacy tier ACCUMULATE (2008-07-11 to 2008-10-03) | 6 | -29.4% | -32.3% to -24.8% | 0 | 0 | -22.2% | 0 |
| latest print Q3 FY07 (2008-01-04 to 2008-01-18) | 3 | +0.6% | -4.5% to +4.5% | 0 | 3 | -14.1% | 0 |
| latest print Q4 FY07 (2008-01-25 to 2008-04-11) | 12 | +0.2% | -3.8% to +6.4% | 0 | 12 | -8.2% | 12 |
| latest print Q1 FY08 (2008-04-18 to 2008-07-11) | 13 | -29.1% | -31.7% to -0.2% | 0 | 1 | -10.5% | 1 |
| latest print Q2 FY08 (2008-07-18 to 2008-10-10) | 13 | -32.1% | -35.3% to -8.4% | 0 | 0 | -22.6% | 0 |
| latest print Q3 FY08 (2008-10-17 to 2008-12-26) | 11 | -2.6% | -14.5% to +4.7% | 0 | 0 | -6.8% | 0 |

3y (52 dates with one): 0 of 52 cleared, 4 beat SPY; range -24.6% to +7.8%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +3.9% | -15.7% to +26.7% | 0 | 0 | -4.8% | 0 |
| latest print Q3 FY08 (2009-01-02 to 2009-01-16) | 3 | -4.3% | -4.3% to -4.0% | 0 | 0 | -9.4% | 0 |
| latest print Q4 FY08 (2009-01-23 to 2009-04-09) | 12 | +7.4% | -15.7% to +15.6% | 0 | 0 | -5.2% | 0 |
| latest print Q1 FY09 (2009-04-17 to 2009-07-10) | 13 | +20.0% | +10.4% to +26.7% | 0 | 0 | -2.3% | 0 |
| latest print Q2 FY09 (2009-07-17 to 2009-10-09) | 13 | +0.7% | -4.1% to +17.4% | 0 | 0 | -6.2% | 0 |
| latest print Q3 FY09 (2009-10-16 to 2009-12-31) | 12 | -2.8% | -12.3% to +6.5% | 0 | 0 | -1.6% | 0 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -3.8% to +31.4%

## What the labels suggest (hypotheses only)

- **The calls that held made almost nothing.** The 13 returned -3.8% to +6.4% over two years, and beat SPY by 6.0 to 15.6 points because SPY fell further.
- **One break decided 2008.** The two-year return drops from -0.2% (2008-04-18) to -17.1% (2008-04-25), when the two-year window starts to end after the price fell in late April 2010.
  The 25 dates from 2008-04-25 to 2008-10-10 returned -35.3% to -8.4%.
- **A price below the floor was not enough.** All 54 dates below the EPP floor (2008-11-21 on) missed the hurdle and trailed SPY; their median was +4.6%. The floor of 16 times earnings is a level
  of 1998-2007, and the share stood at 13-16 times for most of 2009.
- **The model's confidence did not help the call, but it did rank returns.** The 34 dates with an adjusted gap of 1.0 or more returned a median of +9.1% and none held. The 32 CHEAP dates with a gap under 0.5 returned
  -21.5%, and they hold all 13 calls that were right, because SPY was the easier test in early 2008.
- **FAIR and RICH were no worse guides than CHEAP.** Six of the seven FAIR dates returned -35.3% to -31.6%, and the two RICH dates about zero. FAIR came within a few points of price of CHEAP all
  through July to October 2008.
- **The company met its ranges and the share still lagged.** The EPS range rose at every release of the two years, while the multiple fell from 21 to 15 times.
- **Scenario landing:** BEAR on 89 dates and BASE on 16; none reached BULL.
- One stock over two years tests when, not which. "A steady grower called CHEAP against a ten-year multiple trails a market rebound" is a hypothesis to test on other tickers, not a rule.
