# AIR 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "AIR"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/AIR.json`, `retro/build_air.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/air/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in;
"call held" is `call_check_2y`: the hurdle cleared or SPY beaten). The benchmark is SPY in dollars, so the excess returns mix in the euro-dollar
rate. `SERIES.md` prints "$" before euro prices (the shared table's fixed sign). Weekly dates overlap heavily: 105 dates are far fewer
independent observations, here about one fall and one recovery.

## What happened, in one paragraph

EADS fell from €20.75 (2008-01-04) to a lowest weekly close of €8.86 (2009-03-27) and ended 2009 at €14.09. The models said CHEAP on every date.

| Class | Dates | Median 2-yr return | Range | Cleared 15%/yr | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 105 | +49.6% | -31.0% to +130.1% | 74 | 91 | 98 |

## Observations (hypotheses)

1. **The call held on 98 of 105 dates, but it cannot be credited to the class.** One class on every date separates nothing: the same result would come from
   "always buy". The returns follow the entry price: a median of -15.0% on the ten dates to 2008-03-07, +106.9% on the nine from 2009-03-11.
2. **CHEAP was early.** 25 of the 26 dates of the first half of 2008 lost money over the next six months (median -18.3%), and the worst drawdown from 2008-01-04 was -59.2%. A low
   multiple of a three-year-old profit gives no timing.
3. **The result leans on 2006 being left out.** Kept at the company's €0.25, 62 dates to 2009-03-06 would have read RICH; their median two-year return was
   +31.4%, and 55 of the 62 calls held as CHEAP. That speaks for the rule in this one episode only; choosing a rule by it would be tuning.
4. **The five signals never mattered.** At BEAR or at XBULL no class moves: the P/E (at or under its tenth percentile on 81 dates) decides alone. In Q1 and Q3 2009 revenue, EBIT
   margin and cash margin were all down on the year while two-year returns were at their best. Hypothesis for cyclical shares: operating signals lag the price at a trough. Test it elsewhere.
5. **Scenarios sat too high:** 65 dates landed nearest BEAR and 40 nearest BASE, none nearest BULL or XBULL, although the returns were large. XBULL's growth rate
   is that of 2003-2005, the recovery from the last trough.
6. **The A400M and A380 charges did not stop.** Each year's outlook left them out or called them uncertain, and each year brought another. Hypothesis: a company whose
   "one-time" charges return every year should have them flagged as recurring.

## Tables

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-24) | 52 | +23.8% | -31.0% to +83.0% | 21 | 45 | -1.1% | 45 |
| FY07E €2.23 (2008-01-04 to 2008-03-07) | 10 | -15.0% | -31.0% to -7.0% | 0 | 4 | -27.2% | 4 |
| FY08E €2.23 (2008-03-12 to 2008-12-24) | 42 | +33.0% | -15.7% to +83.0% | 21 | 41 | +7.3% | 41 |
| latest print Q3 2007 (2008-01-04 to 2008-03-07) | 10 | -15.0% | -31.0% to -7.0% | 0 | 4 | -27.2% | 4 |
| latest print Q4 2007 (2008-03-12 to 2008-05-09) | 9 | -3.2% | -15.7% to +10.5% | 0 | 8 | -13.1% | 8 |
| latest print Q1 2008 (2008-05-15 to 2008-07-25) | 11 | +29.8% | -1.2% to +60.2% | 5 | 11 | +7.3% | 11 |
| latest print Q2 2008 (2008-07-31 to 2008-11-07) | 15 | +42.8% | +14.7% to +83.0% | 9 | 15 | +17.4% | 15 |
| latest print Q3 2008 (2008-11-14 to 2008-12-24) | 7 | +55.1% | +41.7% to +64.3% | 7 | 7 | +40.8% | 7 |

3y (52 dates with one): 25 of 52 cleared, 51 beat SPY; range -12.0% to +124.0%

1y range -41.5 54.2 excess 2y -14.7 69.4

drawdown -59.2 -41.1

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +75.0% | +35.5% to +130.1% | 53 | 46 | +56.5% | 53 |
| FY08E €2.23 (2009-01-02 to 2009-03-06) | 10 | +63.4% | +41.3% to +96.6% | 10 | 3 | +32.1% | 10 |
| FY09E €1.95 (2009-03-11 to 2009-12-31) | 43 | +78.9% | +35.5% to +130.1% | 43 | 43 | +62.9% | 43 |
| latest print Q3 2008 (2009-01-02 to 2009-03-06) | 10 | +63.4% | +41.3% to +96.6% | 10 | 3 | +32.1% | 10 |
| latest print Q4 2008 (2009-03-11 to 2009-05-08) | 9 | +106.9% | +75.0% to +130.1% | 9 | 9 | +78.5% | 9 |
| latest print Q1 2009 (2009-05-13 to 2009-07-24) | 11 | +97.4% | +85.9% to +117.8% | 11 | 11 | +66.3% | 11 |
| latest print Q2 2009 (2009-07-29 to 2009-11-13) | 16 | +50.1% | +35.5% to +84.4% | 16 | 16 | +46.4% | 16 |
| latest print Q3 2009 (2009-11-17 to 2009-12-31) | 7 | +75.0% | +58.2% to +83.0% | 7 | 7 | +63.9% | 7 |

3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +61.0% to +252.4%

1y range 2.0 75.2 excess 2y -9.5 66.1

drawdown -41.1 -20.9

landing (2008-2009) {'BEAR': 65, 'BASE': 40}
