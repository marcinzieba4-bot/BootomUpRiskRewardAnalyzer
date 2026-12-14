# C 2008-2009: hindsight findings

**HINDSIGHT.** Everything here is computed from `outcome.json` (labels: what the stock did after each date). These are hypotheses
for the live model, never inputs: nothing below may feed `retro/facts/C.json`, `retro/build_c.py`, the engine or any rule
(retro/README.md, "The one rule"). The models, validation outputs, README section and firewall result were committed and pushed before
any outcome was computed. Tables: `python3 retro/generators/c/findings_tables.py 2008,2009`. The 2-year hurdle is 15%/yr (+32.2%).
Returns are on Yahoo's split-adjusted series with dividends; every date has its full 2- and 3-year horizon.

## The calls

| Group | Dates | Median 2-yr total return | Range | Cleared hurdle | Beat SPY | Median m12-24 avg price |
|---|---|---|---|---|---|---|
| 2008, CHEAP and BUY on FY06's $4.25 (2008-01-04, 2008-01-11) | 2 | -83.3% | -84.0% to -83.3% | 0 | 0 | -87.1% |
| 2008, RICH and AVOID on FY07's $0.72 and $0.68 (2008-01-16 to 2008-11-14) | 44 | -78.6% | -86.0% to -54.8% | 0 | 0 | -80.7% |
| 2008, CHEAP and BUY (2008-11-21, $3.77) | 1 | +13.5% | | 0 | 0 | |
| 2008-2009, RICH, WATCHLIST or ACCUMULATE (2008-11-28 to 2009-01-09) | 7 | -32.9% | -50.3% to -26.7% | 0 | 0 | -48.9% |
| 2009, CHEAP and BUY on the Q4 2008 print (2009-01-16 to 2009-04-09) | 13 | +56.1% | +23.3% to +340.8% | 12 | 5 | +50.5% |
| 2009, CHEAP and BUY on the Q1 2009 print (2009-04-17 to 2009-07-10) | 13 | +20.9% | +9.3% to +62.3% | 4 | 1 | +24.4% |
| 2009, CHEAP and BUY on the Q2 2009 print (2009-07-17 to 2009-10-09) | 13 | -41.4% | -46.8% to +47.5% | 1 | 1 | -5.1% |
| 2009, CHEAP and BUY on the Q3 2009 print (2009-10-16 to 2009-12-31) | 12 | -27.1% | -41.7% to -16.4% | 0 | 0 | -1.8% |

Over three years 0 of 53 dates of 2008 and 4 of 52 of 2009 cleared the hurdle; 3 beat SPY. Every 2008 date went through an 86-97%
drawdown within two years.

## What stands out (hypotheses)

1. **The RICH/AVOID call of 2008 held on every one of its 44 dates** (-55% to -86% in two years, none beat SPY). It rests on the batch's
   largest judgement call, FY2007 kept at GAAP with its Q4 sub-prime write-downs and credit costs in: FY07's $0.72 made a $20-30 stock look
   like 27-41x. Read the other way (the write-downs as one-offs, FY06's $4.25 as the anchor), 42 of those dates would have been CHEAP and
   wrong. That the call worked here is not evidence for it: it was decided by a builder who knows what followed, and the two CHEAP dates
   before the Q4 2007 print (on FY06's $4.25, 6.6x) lost 83%. Hypothesis for the live model: a bank's trailing year that already carries
   large marks is a better anchor than the cleaner year before it; test on other banks and other cycles before any change, and never by
   re-reading this batch.
2. **CHEAP in 2009 split by how far the price had already fallen.** The 13 dates on the Q4 2008 print (the February-March 2009 trough
   included, $1.03-3.91) returned a median +56% (12 of 13 cleared the hurdle; +341% from 2009-03-06). The 25 dates from the Q2 2009 print on,
   at $2.73-5.23, returned a median of -30.5%, none of the last 12 positive. The model's P/E stayed at 1.7-8.9x throughout: it priced the
   stock against FY07's per-share EPS on the pre-2009 share count, while the 2009 exchange offers more than doubled the diluted shares
   (5,989 million in Q2 2009 to 12,216 million in Q3 2009). Hypothesis: a per-share anchor from before a large conversion of preferred
   into common overstates the current year's EPS for every share after it; the buyback term (the history's share counts to 2008) never
   saw the dilution.
3. **The asset guarantee rally read as RICH.** The 7 dates from 2008-11-28 to 2009-01-09 ($6.71-8.29 after the November rescue,
   9.9-12.2x FY07's $0.68) were RICH and lost 27-50% over two years; the one CHEAP date in between, 2008-11-21 at $3.77, returned +13.5%.
4. **The EPP floor did not bound a bank in a crisis.** On FY07's EPS the floor sat at $7.67-9.36 from 2008; the price went through it in
   November 2008 and fell to $1.03 on 2009-03-06. As with WFC, a trough multiple from a calm decade says little about a bank whose earnings and
   equity are both in question (hypothesis).
5. **Scenario landing:** BASE 65, BEAR 40. The profile drift field shows today's reading as CYCLICAL ("Restructuring money-center bank")
   against DURABLE then (label only).

## Not concluded

One stock over two years mostly tests "buy lower" (retro/README.md, "Scoring a single stock"). Nothing here is evidence for or against the
bank signal set as a whole; testing it needs the other banks on the same dates. The 2008-2009 dates of C, JPM, WFC, BAC and GS together
would be a first such test.
