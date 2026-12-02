# IBM 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "IBM"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/IBM.json`, `retro/build_ibm.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/ibm/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`).

## What happened, in one paragraph

The stock (as traded) went from $101.13 (2008-01-04) to $74.88 (2008-11-21) and $130.90 by the end of 2009. Every one of the 105
dates was CHEAP and BUY, and every one made money over two years (+0.1% to +99.9%); 103 of 105 beat SPY over two years and all 105
over three. Only 15 of the 52 dates of 2008 cleared the 15%/yr hurdle; all 53 of 2009 did.

## Observations (hypotheses)

1. **The CHEAP call held on every date against SPY, but the hurdle only from late 2008.** The dates of January-October 2008 (P/E
   11-16x FY08E $8.25 against a 22x ten-year median) returned +0.1% to +36.7% over two years: better than the market through the
   crash, mostly short of 15%/yr. The class says "cheap against its own history"; it does not say "cheap enough to clear the hurdle
   from any entry". Hypothesis: a ten-year window that still holds the 1998-2001 multiples makes a quality compounder CHEAP on nearly
   every date, so the class carries little timing information here (a five-year window, untested on outcomes, moves 30 classes).
2. **The dates nearest the trough did best** (Q3 2008 print, October-December 2008: +59% to +100%; Q4 2008 print: +65% to +94%), at
   9-11x the anchor EPS: within a series that is CHEAP throughout, the lowest P/E percentile marked the best entries.
3. **The guide reading did not matter for the outcome:** the 'at least' bounds read as points move no class, and FY2009's anchor (the
   last full year's $8.93/$8.89, the company's 'at least $9.20-9.85' unused) left the 2009 dates CHEAP all the same; IBM earned more
   than its floor each year, so the conservative anchor erred low.
4. Scenario landings: BASE 89, BEAR 16 of 105 (all 16 BEAR landings on dates of February to September 2008).
5. Profile drift: the 2026 profile files IBM as AI_EXPOSED (risk 3) against CYCLICAL (risk 2) here; that is a later era's theme and
   says nothing about 2008-2009.

## Tables
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +15.4% | +0.1% to +99.9% | 15 | 52 | +4.0% | 52 |
| FY07E $6.939 (GAAP EPS guide) (2008-01-04 to 2008-01-11) | 2 | +36.7% | +35.0% to +36.7% | 2 | 2 | +12.9% | 2 |
| FY08E $8.25 (GAAP EPS guide) (2008-01-18 to 2008-12-26) | 50 | +14.7% | +0.1% to +99.9% | 13 | 50 | +3.4% | 50 |
| latest print Q3 2007 (2008-01-04 to 2008-01-11) | 2 | +36.7% | +35.0% to +36.7% | 2 | 2 | +12.9% | 2 |
| latest print Q4 2007 (2008-01-18 to 2008-04-11) | 13 | +16.5% | +11.5% to +31.4% | 0 | 13 | +2.9% | 13 |
| latest print Q1 2008 (2008-04-18 to 2008-07-11) | 13 | +6.0% | +0.1% to +9.6% | 0 | 13 | -2.0% | 13 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | +6.2% | +1.9% to +63.4% | 2 | 13 | +4.0% | 13 |
| latest print Q3 2008 (2008-10-17 to 2008-12-26) | 11 | +81.8% | +59.3% to +99.9% | 11 | 11 | +59.4% | 11 |
3y (52 dates with one): 22 of 52 cleared, 52 beat SPY; range +33.1% to +152.4%
1y range -22.9 72.4 excess 2y 11.6 51.4
drawdown -44.8 -13.8

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +60.9% | +35.7% to +94.2% | 53 | 51 | +36.2% | 53 |
| FY08E $8.25 (GAAP EPS guide) (2009-01-02 to 2009-01-16) | 3 | +80.1% | +73.3% to +82.1% | 3 | 3 | +56.1% | 3 |
| FY09E $8.93 (last full year, FY08) (2009-01-22 to 2009-03-13) | 8 | +81.5% | +74.9% to +94.2% | 8 | 6 | +48.3% | 8 |
| FY09E $8.89 (last full year, FY08) (2009-03-20 to 2009-12-31) | 42 | +56.4% | +35.7% to +80.0% | 42 | 42 | +34.2% | 42 |
| latest print Q3 2008 (2009-01-02 to 2009-01-16) | 3 | +80.1% | +73.3% to +82.1% | 3 | 3 | +56.1% | 3 |
| latest print Q4 2008 (2009-01-22 to 2009-04-17) | 13 | +77.8% | +65.4% to +94.2% | 13 | 11 | +47.6% | 13 |
| latest print Q1 2009 (2009-04-22 to 2009-07-10) | 12 | +68.8% | +55.4% to +80.0% | 12 | 12 | +40.7% | 12 |
| latest print Q2 2009 (2009-07-17 to 2009-10-09) | 13 | +47.5% | +35.7% to +61.7% | 13 | 13 | +30.8% | 13 |
| latest print Q3 2009 (2009-10-16 to 2009-12-31) | 12 | +53.3% | +44.6% to +60.9% | 12 | 12 | +32.6% | 12 |
3y (53 dates with one): 52 of 53 cleared, 53 beat SPY; range +51.7% to +139.0%
1y range 7.5 57.7 excess 2y -4.5 44.1
drawdown -14.9 -9.2
