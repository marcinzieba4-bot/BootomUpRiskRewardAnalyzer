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

## 2010-2013 (209 dates): HINDSIGHT, hypotheses only

**Everything below is hindsight.** It was written after the 209 models of 2010-01-08 to 2013-12-31 were built, validated, firewalled,
committed and pushed (retro/README.md, "EXC 2010-2013"), and after the 2008-2009 findings above were first opened. These are hypotheses
for the live model, to be tested on other tickers and periods; none may feed `retro/facts/EXC.json`, `retro/build_exc.py`, the engine
or any rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables: `python3 retro/generators/exc/findings_tables.py
2010,2011,2012,2013` (2-year total returns from `outcome.json`; "call held" is `call_check_2y`).

### What happened, in one paragraph

The stock drifted down from $48.60 on 2010-01-15 to $26.91 on 2013-11-29 while GAAP EPS fell from $4.09 (2009) to $3.87, $3.75 and
then $1.42 (2012, the Constellation merger year), and the company's own adjusted 2012-2013 ranges ($2.55-2.95, $2.35-2.65) sat far below
the 2009-2011 years the models stood on. The models read every date of 2010-2012 CHEAP (161 with a BUY tier, on the last full year's
GAAP EPS at 7.6-11.9x) and 2013 CHEAP on 7, FAIR on 14 and RICH on 32 (on FY12's $1.42). Calls held on 39 of 209 (2010 0, 2011 0, 2012 3,
2013 36); two-year total returns ran from -29.7% to +40.8%, 5 dates cleared the 15%/yr hurdle and none beat SPY. Scenario landings at two
years: BEAR 161 (every date of 2010-2012), BASE 29, BULL 19.

### Observations (hypotheses)

1. **CHEAP on a standing year that the company's own guide said was gone.** From 2010 to 2012 the current year's EPS was the last full
   year's GAAP figure (no GAAP range in any filing), while the adjusted ranges, display only, told a different story from mid-2012: $2.55-2.85
   for 2012 against FY11's $3.75 standing. The 2011 CHEAP dates lost most (52 dates, median -18.1%, -29.7% to +0.6%), as the stock
   followed power prices and the 2012 guide down. The sensitivity with the adjusted ranges as the field moved 54 classes from 2012-06-08 (RICH to CHEAP 19,
   FAIR to CHEAP 14, RICH to FAIR 13, CHEAP to RICH 8). Hypothesis: when a company publishes only a non-GAAP forward range and it implies a large fall
   from the standing GAAP year, the rollover rule's "last full year" overstates the current year; a guide on another basis is evidence of
   direction even when its level cannot be used.
2. **The window's own history was a falling-power-price history.** The median fell from 18.6x (2010) to 12.0x (2012) as 2008-2012's
   prices entered, yet the price sat at the 0th-35th percentile of it on every 2010-2012 date: the stock de-rated faster than its window.
   As in 2008-2009 (observation 3 above), the variable that set the multiple, the forward power price and hedged gross margin, is in no
   signal. Nuclear output (−5% to +6%) and ComEd and PECO deliveries (−5% to +14%) stayed in narrow bands.
3. **The 2013 RICH calls held, 32 of 32, but on an accident of the year.** They rested on FY12's GAAP $1.42, a merger year carrying
   $0.96 of listed one-offs and $0.92 of commodity contract amortization; at 19-26x that figure the stock looked expensive, and its two-year
   returns were modest (-3.3% to +17.9%, none clearing the hurdle). The deciding call of the batch, FY2012 kept by reading the purchase
   accounting's amortization as recurring, scored better in hindsight than its alternative (excluded, all 48 FY2013E dates would have read
   CHEAP and none of them cleared the hurdle either). This is not evidence for the reading: the amortization ran off in 2012-2013 and the
   year's depressed EPS made the stock look rich for a reason that was not repeated. Hypothesis: a year depressed by acquisition
   accounting just under the AAPL test's bar is a poor P/E anchor in either direction; test a "one-off-adjusted where the company lists the
   items" reading on other acquirers before changing anything.
4. **The late-2012 CHEAP calls were the only ones to clear the hurdle** (5 dates: 2012-11-23, 2012-12-21, 2012-12-28, 2013-01-04 and
   2013-01-11, +33% to +41% over two years from $28.57-30.27, near the stock's low), on FY11's $3.75 standing at 7.6-8.1x. Right for the
   wrong reason: the EPS they stood on was not earned again in these years (FY12 $1.42; 2013's adjusted range $2.35-2.65); the gain came
   from buying near the low, not from the earnings the model assumed.
5. **The dividend cut was public only as a policy for three months** (2013-02-07 to 2013-05-09): the models kept $2.10 a year while the
   company had said $1.24 from the second quarter; the conservative case's dividend was 69% too high on those 13 dates. Hypothesis: an
   announced policy with a stated amount is close to a declaration; the intention rule is conservative about information but not about
   the yield it leaves in the model.
6. **Every data signal at BEAR moved 45 classes (2011-2013), at XBULL 7**: the dashboard leaned bullish on the merger quarters' reported
   revenue (+25% to +44%) and on EPS growth over 2012's charged quarters in 2013 (+72.7% and +145.7%), the year-ago one-off effect noted in
   2008-2009 (observation 4 above).
7. Profile drift: today's profile reads Exelon as DURABLE, risk 1, a regulated wires utility (the merchant fleet left in the 2022
   Constellation separation); on these dates the filings gave a holding company with the merchant fleet, its wires utilities and from
   2012 Constellation and BGE, DURABLE, risk 2 and no theme. Nothing of it enters a model.

### Tables
#### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | -2.8% | -20.1% to +10.6% | 0 | 0 | -4.6% | 0 |
| FY09E $4.1 (last full year, FY08) (2010-01-08 to 2010-01-15) | 2 | -6.2% | -9.6% to -6.2% | 0 | 0 | -12.3% | 0 |
| FY10E $4.09 (last full year, FY09) (2010-01-22 to 2010-12-31) | 50 | -2.3% | -20.1% to +10.6% | 0 | 0 | -4.5% | 0 |
| latest print Q3 2009 (2010-01-08 to 2010-01-15) | 2 | -6.2% | -9.6% to -6.2% | 0 | 0 | -12.3% | 0 |
| latest print Q4 2009 (2010-01-22 to 2010-04-16) | 13 | -2.9% | -6.5% to +0.5% | 0 | 0 | -5.6% | 0 |
| latest print Q1 2010 (2010-04-23 to 2010-07-16) | 13 | +3.2% | -4.4% to +10.6% | 0 | 0 | +0.3% | 0 |
| latest print Q2 2010 (2010-07-23 to 2010-10-15) | 13 | -3.7% | -8.0% to +5.9% | 0 | 0 | -5.2% | 0 |
| latest print Q3 2010 (2010-10-22 to 2010-12-31) | 11 | -15.3% | -20.1% to -2.3% | 0 | 0 | -5.8% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -25.8% to +4.2%
1y range -7.5 20.0 excess 2y -40.2 -14.4
drawdown -37.0 -15.7

#### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | -18.1% | -29.7% to +0.6% | 0 | 0 | -19.5% | 0 |
| FY10E $4.09 (last full year, FY09) (2011-01-07 to 2011-01-21) | 3 | -20.0% | -21.6% to -20.0% | 0 | 0 | -15.3% | 0 |
| FY11E $3.87 (last full year, FY10) (2011-01-27 to 2011-12-30) | 49 | -17.9% | -29.7% to +0.6% | 0 | 0 | -21.7% | 0 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | -20.0% | -21.6% to -20.0% | 0 | 0 | -15.3% | 0 |
| latest print Q4 2010 (2011-01-27 to 2011-04-21) | 13 | -13.6% | -18.2% to +0.6% | 0 | 0 | -14.9% | 0 |
| latest print Q1 2011 (2011-04-28 to 2011-07-22) | 13 | -15.5% | -21.1% to -1.5% | 0 | 0 | -18.7% | 0 |
| latest print Q2 2011 (2011-07-28 to 2011-10-21) | 13 | -19.7% | -25.3% to -15.2% | 0 | 0 | -23.9% | 0 |
| latest print Q3 2011 (2011-10-27 to 2011-12-30) | 10 | -27.7% | -29.7% to -26.5% | 0 | 0 | -28.4% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -24.1% to +2.3%
1y range -28.2 2.7 excess 2y -87.2 -20.0
drawdown -38.8 -37.0

#### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +0.8% | -26.1% to +40.8% | 3 | 0 | -17.7% | 3 |
| FY11E $3.87 (last full year, FY10) (2012-01-06 to 2012-01-20) | 3 | -23.2% | -26.1% to -21.9% | 0 | 0 | -22.1% | 0 |
| FY12E $3.75 (last full year, FY11) (2012-01-26 to 2012-12-28) | 49 | +1.0% | -20.4% to +40.8% | 3 | 0 | -17.6% | 3 |
| latest print Q3 2011 (2012-01-06 to 2012-01-20) | 3 | -23.2% | -26.1% to -21.9% | 0 | 0 | -22.1% | 0 |
| latest print Q4 2011 (2012-01-26 to 2012-04-27) | 14 | -12.9% | -20.4% to +4.0% | 0 | 0 | -21.2% | 0 |
| latest print Q1 2012 (2012-05-04 to 2012-07-27) | 13 | +1.0% | -12.2% to +8.9% | 0 | 0 | -18.0% | 0 |
| latest print Q2 2012 (2012-08-02 to 2012-10-26) | 13 | +0.8% | -9.4% to +8.9% | 0 | 0 | -13.2% | 0 |
| latest print Q3 2012 (2012-11-02 to 2012-12-28) | 9 | +30.3% | +20.5% to +40.8% | 3 | 0 | +11.4% | 3 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -11.1% to +11.4%
1y range -21.2 2.3 excess 2y -74.0 -13.2
drawdown -35.7 -29.5

#### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-02-01) | 5 | +32.0% | +24.8% to +33.8% | 2 | 0 | +11.1% | 2 |
| class FAIR, legacy tier ACCUMULATE (2013-02-08 to 2013-03-22) | 7 | +17.5% | +4.4% to +21.3% | 0 | 0 | +10.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2013-03-28 to 2013-03-28) | 1 | +1.2% | +1.2% to +1.2% | 0 | 0 | +1.0% | 1 |
| class RICH, legacy tier WATCHLIST (2013-04-05 to 2013-04-26) | 4 | -1.0% | -3.3% to +2.0% | 0 | 0 | -3.9% | 4 |
| class RICH, legacy tier AVOID (2013-05-02 to 2013-12-31) | 27 | +9.8% | +0.7% to +17.9% | 0 | 0 | +14.3% | 27 |
| class FAIR, legacy tier WATCHLIST (2013-05-31 to 2013-07-26) | 7 | +13.5% | +5.5% to +18.8% | 0 | 0 | +10.2% | 2 |
| class CHEAP, legacy tier WATCHLIST (2013-06-21 to 2013-07-05) | 2 | +18.8% | +16.1% to +18.8% | 0 | 0 | +15.2% | 0 |
| FY12E $3.75 (last full year, FY11) (2013-01-04 to 2013-02-01) | 5 | +32.0% | +24.8% to +33.8% | 2 | 0 | +11.1% | 2 |
| FY13E $1.42 (last full year, FY12) (2013-02-08 to 2013-12-31) | 48 | +10.5% | -3.3% to +21.3% | 0 | 0 | +12.4% | 34 |
| latest print Q3 2012 (2013-01-04 to 2013-02-01) | 5 | +32.0% | +24.8% to +33.8% | 2 | 0 | +11.1% | 2 |
| latest print Q4 2012 (2013-02-08 to 2013-04-26) | 12 | +5.4% | -3.3% to +21.3% | 0 | 0 | +4.2% | 5 |
| latest print Q1 2013 (2013-05-02 to 2013-07-26) | 13 | +12.3% | +0.7% to +18.8% | 0 | 0 | +10.0% | 6 |
| latest print Q2 2013 (2013-08-01 to 2013-10-25) | 13 | +11.1% | +6.2% to +17.9% | 0 | 0 | +13.1% | 13 |
| latest print Q3 2013 (2013-10-31 to 2013-12-31) | 10 | +9.6% | +2.6% to +11.9% | 0 | 0 | +18.0% | 10 |
3y (53 dates with one): 0 of 53 cleared, 10 beat SPY; range +0.3% to +44.2%
1y range -7.3 45.3 excess 2y -41.8 -4.9
drawdown -34.1 -17.6

landing {'BEAR': 161, 'BASE': 29, 'BULL': 19}
