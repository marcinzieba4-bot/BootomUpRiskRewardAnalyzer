# EXC 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "EXC"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/EXC.json`, `retro/build_exc.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/exc/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`).

## What happened, in one paragraph

The stock fell from $82-90 in the first half of 2008 to $42.02 on 2009-03-13 (10.2x FY08's GAAP $4.10) and ended 2009 at $48.87, then
traded at $37.63-48.88 two years after each date (outcome prices). Every one of the 105 dates read CHEAP or FAIR with a BUY tier, and not one
call held: two-year total returns ran from -53.5% to +12.7%, no date cleared the 15%/yr hurdle and none beat SPY at two years
(excess -97% to -13%); every date landed on its BEAR scenario price or below.

## Observations (hypotheses)

1. **The 2008 CHEAP calls were the worst of the series** (51 CHEAP and 1 FAIR: -54% to 0% over two years, median -38%). They sat at
   11.6-23.2x the GAAP guide against a window median of 19.9-21.5x. The window was two to three years long (FY2005 excluded by the
   AAPL FY2002 test took every earlier year with it), so the stock's "own history" was 2006-2007 alone: a merchant nuclear generator's
   multiples at the top of a rising power-price cycle, with 2006's P/E inflated further by that year's goodwill impairment (GAAP $2.35).
   Hypothesis: a P/E window cut to two or three years by an excluded year is not a history to call a stock cheap against; the sensitivity
   with FY2001-FY2005 kept at GAAP moved 39 of the 2008 classes to FAIR or RICH (all of them lost money). Test on other tickers whose
   window is cut short by an early exclusion before treating the window length as a confidence input.
2. **BULL off a one-year change from a one-off-depressed base.** From the Q4 2007 print BULL and XBULL were FY2006-FY2007's +71.5%/yr
   (then FY2006-FY2008's +32.1%/yr), measured from FY2006's GAAP $2.35 after the $1.15 goodwill impairment: the year passed the AAPL test
   (the impairment was under half its income) but its EPS still carried the charge. Ratio B sat at -0.10x to 0.35x and the tier was BUY on
   every date. Hypothesis: a BULL rate measured on one or two changes, from a year whose listed one-offs are large but under the test's
   bar, overstates the upside; the bounds rule's short-history floors may need a cap or a minimum span before BULL takes the CAGR.
3. **2009's CHEAP calls lost less but still lost** (53 dates: -20% to +13%, median -5%), at 9.8-14.1x FY08's $4.10. FY2009 had no GAAP
   range in any filing, so FY08 stood; the adjusted 2009 range ($4.00-4.30) was close to it, so the EPS anchor was not the miss. What
   followed was a further fall in the stock's multiple, not in the year's guide: the market priced the merchant fleet's exposure to
   falling power prices, which none of the five signals measures (nuclear output and deliveries were steady; revenue and the margin swung
   on hedge marks). Hypothesis, for the live model: a merchant generator's forward power price or hedged margin is the variable that sets
   its multiple; output, deliveries and GAAP margins are lagging and noisy reads of it.
4. **The signals at BEAR moved 16 classes (all 2008, CHEAP to RICH or FAIR) and at XBULL none**: the dashboard leaned bullish all along
   (revenue and the operating margin often at XBULL on Q3 and Q4 2007's comparisons against quarters with impairments and settlement
   charges, EPS growth at XBULL against Q3 2006's loss). A comparison against a year-ago quarter carrying a one-off inflates every growth
   signal; the CAT rule's absolute-value growth over a loss (+1,742.9% on Q3 2007) is the extreme case.
5. **The adjusted (non-GAAP) EPS reading would have moved 19 classes to RICH or FAIR** (15 in 2008, 4 in October-December 2009), as the
   adjusted 2006 base ($3.22) is higher and the window's multiples lower; all 19 of those dates lost money (-4% to -54%). The GAAP reading was the rule (the marks recur), not the
   cause of the miss, but on this series the adjusted figures would have called more dates correctly.
6. Scenario landings at two years: BEAR on all 105 (the price at or below the BEAR scenario price two years on).
7. Profile drift: today's profile reads Exelon as DURABLE, risk 1, a regulated wires utility (the merchant fleet left in the 2022
   Constellation separation); on these dates the filings gave a holding company with the merchant nuclear fleet and its wires utilities,
   DURABLE, risk 2 and no theme. Nothing of it enters a model.

## Tables
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 51 | -37.8% | -53.5% to +0.0% | 0 | 0 | -38.7% | 0 |
| class FAIR, legacy tier BUY (2008-07-11 to 2008-07-11) | 1 | -50.5% | -50.5% to -50.5% | 0 | 0 | -48.9% | 0 |
| FY07E $4.125 (the 8-K of 2007-12-19 (Item 7.01)'s $4.05-4.20) (2008-01-04 to 2008-01-18) | 3 | -35.4% | -37.0% to -30.5% | 0 | 0 | -39.9% | 0 |
| FY08E $3.9 (the Q4 2007 release's $3.70-4.10) (2008-01-24 to 2008-02-29) | 6 | -36.6% | -39.7% to -32.4% | 0 | 0 | -36.0% | 0 |
| FY08E $3.9 (the 8-K of 2008-03-06 (exhibit 99.1)'s $3.70-4.10) (2008-03-07 to 2008-03-28) | 4 | -39.3% | -40.6% to -36.3% | 0 | 0 | -39.5% | 0 |
| FY08E $3.9 (the 8-K of 2008-04-02 (Item 7.01)'s $3.70-4.10) (2008-04-04 to 2008-04-18) | 3 | -41.8% | -45.1% to -41.3% | 0 | 0 | -42.1% | 0 |
| FY08E $3.9 (the Q1 2008 release's $3.70-4.10) (2008-04-25 to 2008-07-18) | 13 | -50.5% | -53.5% to -44.3% | 0 | 0 | -46.1% | 0 |
| FY08E $3.9 (the Q2 2008 release's $3.70-4.10) (2008-07-24 to 2008-08-29) | 6 | -39.0% | -44.4% to -37.8% | 0 | 0 | -39.5% | 0 |
| FY08E $4.1 (the 8-K of 2008-09-04 (Item 7.01)'s $3.90-4.30) (2008-09-05 to 2008-10-17) | 7 | -28.6% | -31.8% to +0.0% | 0 | 0 | -31.0% | 0 |
| FY08E $4.1 (the Q3 2008 release's $3.90-4.30) (2008-10-24 to 2008-12-26) | 10 | -14.1% | -22.2% to -4.8% | 0 | 0 | -18.9% | 0 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | -35.4% | -37.0% to -30.5% | 0 | 0 | -39.9% | 0 |
| latest print Q4 2007 (2008-01-24 to 2008-04-18) | 13 | -39.3% | -45.1% to -32.4% | 0 | 0 | -38.7% | 0 |
| latest print Q1 2008 (2008-04-25 to 2008-07-18) | 13 | -50.5% | -53.5% to -44.3% | 0 | 0 | -46.1% | 0 |
| latest print Q2 2008 (2008-07-24 to 2008-10-17) | 13 | -31.8% | -44.4% to +0.0% | 0 | 0 | -34.6% | 0 |
| latest print Q3 2008 (2008-10-24 to 2008-12-26) | 10 | -14.1% | -22.2% to -4.8% | 0 | 0 | -18.9% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -46.5% to +3.2%
1y range -45.9 8.7 excess 2y -68.5 -16.9
drawdown -58.9 -34.9

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | -5.1% | -19.8% to +12.7% | 0 | 0 | -14.6% | 0 |
| FY08E $4.1 (the Q3 2008 release's $3.90-4.30) (2009-01-02 to 2009-01-16) | 3 | -14.1% | -19.8% to -13.6% | 0 | 0 | -23.1% | 0 |
| FY09E $4.1 (last full year, FY08) (2009-01-23 to 2009-12-31) | 50 | -4.5% | -18.8% to +12.7% | 0 | 0 | -14.5% | 0 |
| latest print Q3 2008 (2009-01-02 to 2009-01-16) | 3 | -14.1% | -19.8% to -13.6% | 0 | 0 | -23.1% | 0 |
| latest print Q4 2008 (2009-01-23 to 2009-04-17) | 13 | -4.5% | -18.8% to +12.7% | 0 | 0 | -12.7% | 0 |
| latest print Q1 2009 (2009-04-24 to 2009-07-17) | 13 | -4.4% | -9.3% to +0.3% | 0 | 0 | -14.6% | 0 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | -6.7% | -12.0% to -2.4% | 0 | 0 | -16.5% | 0 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | -3.2% | -7.4% to +5.7% | 0 | 0 | -13.3% | 0 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -29.7% to +9.6%
1y range -20.8 10.1 excess 2y -97.1 -13.4
drawdown -34.9 -24.2
landing {'BEAR': 105}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "DURABLE", "reviewed": "2026-09-22", "risk": 1, "why": "Pure-play regulated wires utility; PJM capaci'}
