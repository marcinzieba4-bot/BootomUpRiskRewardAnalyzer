# WFC 2008-2009: hindsight findings

**HINDSIGHT.** Everything here is computed from `outcome.json` (labels: what the stock did after each date). These are hypotheses
for the live model, never inputs: nothing below may feed `retro/facts/WFC.json`, `retro/build_wfc.py`, the engine or any rule
(retro/README.md, "The one rule"). The models, validation outputs, README section and firewall result were committed and pushed before
any outcome was computed. Tables: `python3 retro/generators/wfc/findings_tables.py 2008,2009`. The 2-year hurdle is 15%/yr (+32.2%).

## The calls

| Group | Dates | Median 2-yr total return | Range | Cleared hurdle | Beat SPY | Median m12-24 avg price |
|---|---|---|---|---|---|---|
| 2008, CHEAP and BUY | 49 | +5.9% | -23.2% to +29.5% | 0 | 34 | -5.5% |
| 2008, FAIR or CHEAP and ACCUMULATE (2008-09-19, 2008-09-26) | 2 | -30.5% | -32.2% to -28.8% | 0 | 0 | -26.6% |
| 2008, RICH and BUY (2008-10-16, 2008-10-31) | 2 | -24.1% | -27.6% to -20.6% | 0 | 0 | -17.7% |
| 2009, CHEAP and BUY (2009-01-09 to 2009-01-23) | 3 | +79.0% | +28.0% to +109.2% | 2 | 2 | +51.6% |
| 2009, RICH and AVOID (2009-01-29 to 2009-04-17) | 12 | +116.8% | +49.9% to +275.3% | 12 | 11 | +86.4% |
| 2009, FAIR, BUY or ACCUMULATE (2009-04-23 on) | 28 | +5.2% | -13.8% to +50.8% | 2 | 0 | +11.1% |
| 2009, RICH and ACCUMULATE (2009-05-08 on) | 9 | -10.2% | -14.2% to +12.5% | 0 | 0 | +2.2% |

## What stands out (hypotheses)

1. **The worst calls of the series are the 12 RICH/AVOID dates from the Q4 2008 print to the Q1 2009 print.** Every one cleared the
   hurdle (+50% to +275% in two years, the March 2009 low included). They rest on FY2008's GAAP $0.70 as the anchor: a year depressed by
   the credit reserve build sits as the current-year EPS, so the trough price reads as 12-29x and BEAR (FY07 to FY08, -70.6%/yr)
   dominates. The batch's largest judgement call (FY2008 kept, the reserve build read as a recurring credit cost) is the one that
   produced them: read as distorted, 49 classes move, 21 of them RICH to CHEAP. Hypothesis for the live model: for a bank, a year whose
   provision is mostly reserve build is a poor anchor; test on other banks and other credit cycles before any change, and never by
   re-reading this batch.
2. **CHEAP in 2008 was early, not wrong in relative terms, and wrong in absolute terms.** 0 of 49 CHEAP/BUY dates cleared the hurdle and
   every one went through a 73-80% drawdown, yet 34 beat SPY. The "under the EPP floor" signal (22 of 56 dates to 2009-01-23) did not
   mark a floor: the price fell a further 60-70% from late 2008. A trough multiple taken from a calm decade does not bound a bank in a
   credit crisis (hypothesis).
3. **BASE inflated by an acquisition did not mean much.** From the Q1 2009 print BASE was +97-117%/yr on Wachovia's revenue; the 37 dates
   after it returned a median +3% over two years, none beat SPY, 2 cleared the hurdle. The class there moved between FAIR and RICH with
   the price, and RICH (median -10.2%) did a little worse than FAIR (+5.2%).
4. **The three CHEAP dates of January 2009** (on the stale FY07 $2.38, before the delayed Q4 2008 release) did well (+28% to +109%), but
   for a reason the model did not see: they priced the trough, not FY2007's earnings.
5. **Scenario landing:** BEAR 50, BASE 43, XBULL 12 (the XBULL landings are the RICH/AVOID dates of early 2009). The profile drift
   field shows today's reading as CYCLICAL against DURABLE then (label only).

## Not concluded

One stock over two years mostly tests "buy lower" (retro/README.md, "Scoring a single stock"). Nothing here is evidence for or against the
bank signal set as a whole; testing it needs the other banks on the same dates.
