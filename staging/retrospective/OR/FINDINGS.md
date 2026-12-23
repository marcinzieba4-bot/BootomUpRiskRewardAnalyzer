# OR 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "OR"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/OR.json`, `retro/build_or.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/or/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in; "call
held" is `call_check_2y`). The benchmark is SPY in dollars, so the excess returns mix in the euro-dollar rate. `SERIES.md` prints "$" before
euro prices (the shared table's fixed sign). Weekly dates overlap heavily: 105 dates are about one fall and one recovery, not 105 observations.

## What happened, in one paragraph

The share fell from €95.14 (2008-01-04) to €46.96 (2009-03-06) and ended 2009 at €78.00. The models said CHEAP on 101 of 105 dates and BUY on all.

| Class | Dates | Median 2-yr return | Range | Beat SPY | Call held |
|---|---:|---:|---|---:|---:|
| CHEAP | 101 | +24.9% | -7.1% to +82.3% | 74 | 89 |
| FAIR | 1 | +6.5% | | 0 | 1 |
| RICH | 3 | +6.7% | -13.1% to +7.7% | 1 | 2 |
| every date | 105 | +23.0% | -13.1% to +82.3% | 75 | 92 |

## Observations (hypotheses)

1. **CHEAP "held" mostly because it was said almost always.** Its median beats that of every date by 2 points. The class carried next to no
   timing information; the price paid did the work.
2. **"Held" is a weak word for the early dates.** The 14 CHEAP dates from 2008-01-11 to 2008-04-11 returned a median -1.1% over two years. They
   count as held because SPY did worse. The 44 dates from 2008-10-10 to 2009-08-07 returned +33.4% to +82.3% and all cleared the 15% a year hurdle.
3. **The failures sit at the end.** All 12 CHEAP calls that did not hold fall between 2009-08-28 and 2009-12-18, after the share rose 13% in the week
   of the half-year results (€61.38 to €69.50). The multiple was still low in its ten-year range (about 20x against 26x), because the range starts with
   the 30x to 61x of 2000-2002. Hypothesis: a median that rests on one old valuation regime calls a stock cheap too long. The offline runs (a three- or five-year window
   moves 22 to 23 classes to RICH or FAIR) are the place to test it, on other tickers; choosing a window by this result would be tuning.
4. **The sales objective was cut twice before the fourth-quarter fall** (6-8% to 6% in July 2008, to about 4% in October). BASE followed it by rule,
   but the classes would be the same without the objectives (offline run): the low multiple decided them.
5. **The first drawdown was deep for a "resilient" business:** as much as 51% below the entry price, though EPS before non-recurrent items rose in 2007 and
   2008. The loss came from the multiple (31.9x to 13.5x), not from profit.
6. **Scenarios sat too high:** 58 dates landed nearest BASE and 47 nearest BEAR, none nearest BULL or XBULL. BULL and XBULL use P/Es of about 36x to 46x, set by 2000-2002.
7. **The missing H1 2008 release did not matter here** (no class moves), nor did the 2004 accounting seam beyond 3 classes.

## Tables

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2008-01-04 to 2008-01-04) | 1 | -13.1% | -13.1% to -13.1% | 0 | 1 | -36.5% | 0 |
| class CHEAP, legacy tier BUY (2008-01-11 to 2008-12-24) | 51 | +14.1% | -7.1% to +50.8% | 13 | 46 | +3.6% | 51 |
| FY07E €2.98 (2008-01-04 to 2008-02-08) | 6 | -4.2% | -13.1% to -3.2% | 0 | 6 | -25.7% | 5 |
| FY08E €3.36 (2008-02-14 to 2008-12-24) | 46 | +17.9% | -4.3% to +50.8% | 13 | 41 | +6.2% | 46 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | -7.1% | -13.1% to -3.2% | 0 | 3 | -30.2% | 2 |
| latest print Q4 2007 (2008-01-25 to 2008-04-11) | 12 | +0.4% | -4.9% to +6.9% | 0 | 12 | -18.3% | 12 |
| latest print Q1 2008 (2008-04-16 to 2008-07-11) | 13 | +8.7% | -1.6% to +32.8% | 1 | 13 | -8.5% | 13 |
| latest print Q2 2008 (2008-07-18 to 2008-10-24) | 15 | +23.0% | +12.5% to +43.5% | 3 | 14 | +11.8% | 15 |
| latest print Q3 2008 (2008-10-31 to 2008-12-24) | 9 | +43.9% | +37.6% to +50.8% | 9 | 5 | +29.4% | 9 |

3y (52 dates with one): 0 of 52 cleared, 39 beat SPY; range -6.1% to +44.4%

1y range -37.0 31.0 excess 2y -6.2 43.3

drawdown -51.4 -27.8

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-18) | 50 | +59.3% | +7.6% to +82.3% | 34 | 28 | +48.5% | 38 |
| class FAIR, legacy tier BUY (2009-12-04 to 2009-12-04) | 1 | +6.5% | +6.5% to +6.5% | 0 | 0 | +6.3% | 1 |
| class RICH, legacy tier BUY (2009-12-24 to 2009-12-31) | 2 | +7.7% | +6.7% to +7.7% | 0 | 0 | +5.0% | 2 |
| FY08E €3.36 (2009-01-02 to 2009-02-13) | 7 | +65.9% | +34.1% to +72.0% | 7 | 4 | +49.9% | 7 |
| FY09E €3.49 (2009-02-17 to 2009-12-31) | 46 | +56.3% | +6.5% to +82.3% | 27 | 24 | +46.2% | 34 |
| latest print Q3 2008 (2009-01-02 to 2009-02-13) | 7 | +65.9% | +34.1% to +72.0% | 7 | 4 | +49.9% | 7 |
| latest print Q4 2008 (2009-02-17 to 2009-04-30) | 11 | +65.3% | +61.1% to +82.3% | 11 | 4 | +58.1% | 11 |
| latest print Q1 2009 (2009-05-07 to 2009-07-24) | 12 | +61.5% | +56.3% to +81.6% | 12 | 12 | +54.8% | 12 |
| latest print Q2 2009 (2009-07-31 to 2009-10-30) | 14 | +19.7% | +10.8% to +43.6% | 4 | 8 | +24.6% | 8 |
| latest print Q3 2009 (2009-11-06 to 2009-12-31) | 9 | +9.5% | +6.5% to +15.8% | 0 | 0 | +11.5% | 3 |

3y (53 dates with one): 38 of 53 cleared, 42 beat SPY; range +33.1% to +92.9%

1y range 10.0 71.8 excess 2y -16.3 24.4

drawdown -27.8 -13.1

landing {'BEAR': 47, 'BASE': 58}
