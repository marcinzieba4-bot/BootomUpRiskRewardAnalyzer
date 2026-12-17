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

## 2014-2017 (208 dates): HINDSIGHT, hypotheses only

**Everything below is hindsight.** It was written after the 208 models of 2014-01-10 to 2017-12-29 were built, validated, firewalled,
committed and pushed (retro/README.md, "EXC 2014-2017"), and after the 2008-2013 findings above were first opened. These are hypotheses
for the live model, to be tested on other tickers and periods; none may feed `retro/facts/EXC.json`, `retro/build_exc.py`, the engine
or any rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables: `python3 retro/generators/exc/findings_tables.py
2014,2015,2016,2017` (2-year total returns from `outcome.json`; "call held" is `call_check_2y`).

### What happened, in one paragraph

The models stood on GAAP EPS of $1.42 (January 2014), $2.00, $1.88 and then FY15's $2.54 for both 2016 and 2017 (FY2016 excluded), and
read RICH 123, FAIR 54 and CHEAP 31 of 208. Two-year total returns ran from -6.0% to +71.5%: the stock was a positive two-year holding from
almost every date, so the RICH calls (median +20.2%, 27 of 123 cleared the 15%/yr hurdle, 44 beat SPY) and the FAIR calls (median +20.1%)
held on 73 and 36 dates, and all 31 CHEAP calls held (median +43.2%, 27 cleared the hurdle, 31 beat SPY). Calls held on 140 of 208 (2014
38, 2015 33, 2016 39, 2017 30). Scenario landings at two years: BASE 145, BULL 63, none at BEAR.

### Observations (hypotheses)

1. **The CHEAP calls of late 2016 and early 2017 were the series' best** (10 dates of October-December 2016 and 18 of January-May 2017:
   +31% to +58%, every one clearing the hurdle and beating SPY). They sat at 11.8-13x FY15's $2.54 against a 13.9-15.3x median, with
   BASE lifted by the PHI quarters' reported revenue growth. Hypothesis: the low end of the window priced the regulated mix PHI added
   correctly as cheap; but the BASE that carried them was an acquisition's revenue read as growth (BASE at 0% on those quarters moves 44
   classes), so the call was right with a growth input that was not organic.
2. **The batch's deciding call scored well in hindsight, which is not evidence for it.** FY2016 excluded left FY15's $2.54 as the 2017
   anchor; the 25 dates it moved (2017-02-09 to 2017-07-28, CHEAP 13 and FAIR 12; RICH had FY2016's $1.22 been kept) returned a median
   +45.6%, 24 clearing the hurdle. The listed charges (the PHI merger commitments, the Clinton and Quad Cities retirement charges later made
   moot by the December 2016 Illinois law) were genuinely non-repeating, as the AAPL FY2002 test assumes; this is one case.
3. **RICH on dates below the window median was the series' weak spot.** RICH fell on 49 of the 100 dates of 2016-2017 at the 26th-69th
   percentile of the stock's own window, because BEAR is FY2012's -62%/yr fall (the Constellation merger year) on every date and BULL the
   near-zero ten-year CAGR; those RICH calls returned +13% to +49% over two years. Hypothesis: one deeply depressed year inside a ten-year
   history drives Ratio B for the whole decade; a BEAR taken from a year that passed the AAPL test only narrowly (FY2012) deserves a check.
4. **The signals at BEAR moved 83 classes, at XBULL 26**: the CENG consolidation (+20% to +26% nuclear growth against year-ago quarters
   without it) and the PHI quarters again pushed growth signals up, the year-ago one-off effect noted in 2008-2013.
5. **The adjusted (non-GAAP) EPS throughout would have moved 89 classes**, and the adjusted ranges on the GAAP history 82 (FAIR to CHEAP
   36, RICH to CHEAP 26): with the stock rising from most dates, those moves toward CHEAP would mostly have held too. The GAAP reading is
   the rule (the marks recur); in this range it was the conservative side.
6. The ENERGY_TRANSITION watch entry (2015-12-12 to 2017-02-13, the Upstream properties) carried no class; the assets were sold for $37
   million in December 2016, small against Generation.
7. Profile drift: today's profile reads Exelon as DURABLE, risk 1, a pure-play regulated wires utility (the merchant fleet left in the
   2022 Constellation separation); on these dates the filings gave the merchant fleet with its wires utilities, DURABLE, risk 2. Nothing of
   it enters a model.

### Tables (2014-2017)

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 38 | +9.4% | -6.0% to +26.7% | 0 | 13 | -4.9% | 25 |
| class FAIR, legacy tier WATCHLIST (2014-05-01 to 2014-07-11) | 8 | +6.1% | +2.2% to +15.1% | 0 | 2 | -8.7% | 8 |
| class FAIR, legacy tier AVOID (2014-05-30 to 2014-06-20) | 3 | +0.3% | -0.0% to +0.5% | 0 | 0 | -14.8% | 3 |
| class CHEAP, legacy tier WATCHLIST (2014-07-18 to 2014-07-25) | 2 | +27.1% | +22.0% to +27.1% | 0 | 2 | +1.0% | 2 |
| FY13E $1.42 (last full year, FY12) (2014-01-10 to 2014-01-31) | 4 | +10.5% | +7.9% to +11.5% | 0 | 2 | +16.4% | 2 |
| FY14E $2.0 (last full year, FY13) (2014-02-07 to 2014-12-26) | 47 | +6.1% | -6.0% to +27.1% | 0 | 15 | -7.0% | 36 |
| latest print Q3 2013 (2014-01-10 to 2014-01-31) | 4 | +10.5% | +7.9% to +11.5% | 0 | 2 | +16.4% | 2 |
| latest print Q4 2013 (2014-02-07 to 2014-04-25) | 12 | +12.5% | +1.1% to +22.1% | 0 | 7 | +1.6% | 5 |
| latest print Q1 2014 (2014-05-01 to 2014-07-25) | 13 | +4.4% | -0.0% to +27.1% | 0 | 4 | -12.1% | 13 |
| latest print Q2 2014 (2014-08-01 to 2014-10-24) | 13 | +9.4% | -1.6% to +26.7% | 0 | 4 | -4.0% | 9 |
| latest print Q3 2014 (2014-10-30 to 2014-12-26) | 9 | -1.1% | -6.0% to +3.0% | 0 | 0 | -9.3% | 9 |
3y (51 dates with one): 0 of 51 cleared, 5 beat SPY; range +3.2% to +45.7%
1y range -25.2 42.0 excess 2y -17.5 13.3
drawdown -34.1 -34.1

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 32 | +29.4% | +1.1% to +60.1% | 13 | 17 | +12.1% | 15 |
| class FAIR, legacy tier WATCHLIST (2015-02-13 to 2015-12-18) | 20 | +17.4% | +7.9% to +71.5% | 3 | 6 | +4.4% | 17 |
| class CHEAP, legacy tier WATCHLIST (2015-07-24 to 2015-07-24) | 1 | +28.6% | +28.6% to +28.6% | 0 | 1 | +13.1% | 1 |
| FY14E $2.0 (last full year, FY13) (2015-01-02 to 2015-02-06) | 6 | +3.5% | +1.1% to +9.5% | 0 | 0 | -7.3% | 6 |
| FY15E $1.88 (last full year, FY14) (2015-02-13 to 2015-12-31) | 47 | +22.8% | +7.9% to +71.5% | 16 | 24 | +7.9% | 27 |
| latest print Q3 2014 (2015-01-02 to 2015-02-06) | 6 | +3.5% | +1.1% to +9.5% | 0 | 0 | -7.3% | 6 |
| latest print Q4 2014 (2015-02-13 to 2015-04-24) | 11 | +15.2% | +11.6% to +19.6% | 0 | 2 | +4.1% | 11 |
| latest print Q1 2015 (2015-04-30 to 2015-07-24) | 13 | +16.9% | +7.9% to +28.6% | 0 | 2 | +4.1% | 13 |
| latest print Q2 2015 (2015-07-30 to 2015-10-23) | 13 | +31.7% | +21.4% to +41.7% | 6 | 10 | +15.7% | 3 |
| latest print Q3 2015 (2015-10-30 to 2015-12-31) | 10 | +56.9% | +49.9% to +71.5% | 10 | 10 | +34.2% | 0 |
3y (53 dates with one): 18 of 53 cleared, 22 beat SPY; range +13.1% to +96.0%
1y range -23.2 39.4 excess 2y -15.4 35.1
drawdown -33.0 -20.0

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-09-23) | 31 | +24.2% | +14.2% to +49.2% | 8 | 3 | +10.4% | 23 |
| class FAIR, legacy tier WATCHLIST (2016-02-04 to 2016-10-21) | 11 | +38.2% | +18.5% to +44.4% | 6 | 5 | +20.5% | 6 |
| class CHEAP, legacy tier ACCUMULATE (2016-10-27 to 2016-12-30) | 9 | +40.9% | +33.6% to +53.1% | 9 | 9 | +22.4% | 9 |
| class CHEAP, legacy tier BUY (2016-11-11 to 2016-11-11) | 1 | +58.0% | +58.0% to +58.0% | 1 | 1 | +36.2% | 1 |
| FY15E $1.88 (last full year, FY14) (2016-01-08 to 2016-01-29) | 4 | +48.0% | +38.3% to +49.2% | 4 | 1 | +34.3% | 0 |
| FY16E $2.54 (last full year, FY15) (2016-02-04 to 2016-12-30) | 48 | +28.3% | +14.2% to +58.0% | 20 | 17 | +15.4% | 39 |
| latest print Q3 2015 (2016-01-08 to 2016-01-29) | 4 | +48.0% | +38.3% to +49.2% | 4 | 1 | +34.3% | 0 |
| latest print Q4 2015 (2016-02-04 to 2016-04-29) | 13 | +19.1% | +14.2% to +29.5% | 0 | 0 | +10.3% | 8 |
| latest print Q1 2016 (2016-05-06 to 2016-08-05) | 14 | +24.2% | +19.5% to +28.3% | 0 | 0 | +9.7% | 14 |
| latest print Q2 2016 (2016-08-10 to 2016-10-21) | 11 | +38.2% | +28.8% to +44.4% | 10 | 7 | +18.6% | 7 |
| latest print Q3 2016 (2016-10-27 to 2016-12-30) | 10 | +42.3% | +33.6% to +58.0% | 10 | 10 | +24.5% | 10 |
3y (52 dates with one): 29 of 52 cleared, 38 beat SPY; range +34.1% to +81.2%
1y range -0.2 40.9 excess 2y -26.7 26.6
drawdown -20.0 -15.1

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2017-01-06 to 2017-02-03) | 5 | +36.8% | +31.1% to +40.2% | 4 | 5 | +17.8% | 5 |
| class CHEAP, legacy tier WATCHLIST (2017-02-09 to 2017-05-19) | 13 | +46.8% | +42.3% to +54.5% | 13 | 13 | +22.7% | 13 |
| class FAIR, legacy tier WATCHLIST (2017-02-24 to 2017-07-28) | 12 | +43.7% | +26.5% to +46.1% | 11 | 11 | +25.1% | 2 |
| class RICH, legacy tier AVOID (2017-08-03 to 2017-12-29) | 22 | +23.8% | +12.9% to +38.1% | 6 | 11 | +21.5% | 10 |
| FY16E $2.54 (last full year, FY15) (2017-01-06 to 2017-02-03) | 5 | +36.8% | +31.1% to +40.2% | 4 | 5 | +17.8% | 5 |
| FY17E $2.54 (last full year, FY15) (2017-02-09 to 2017-12-29) | 47 | +38.1% | +12.9% to +54.5% | 30 | 35 | +22.7% | 25 |
| latest print Q3 2016 (2017-01-06 to 2017-02-03) | 5 | +36.8% | +31.1% to +40.2% | 4 | 5 | +17.8% | 5 |
| latest print Q4 2016 (2017-02-09 to 2017-04-28) | 12 | +46.3% | +38.4% to +53.6% | 12 | 12 | +21.7% | 10 |
| latest print Q1 2017 (2017-05-04 to 2017-07-28) | 13 | +44.4% | +26.5% to +54.5% | 12 | 12 | +27.0% | 5 |
| latest print Q2 2017 (2017-08-03 to 2017-10-27) | 13 | +28.2% | +19.9% to +38.1% | 6 | 11 | +23.4% | 1 |
| latest print Q3 2017 (2017-11-03 to 2017-12-29) | 9 | +16.0% | +12.9% to +23.8% | 0 | 0 | +15.6% | 9 |
3y (52 dates with one): 0 of 52 cleared, 3 beat SPY; range +5.2% to +50.6%
1y range 5.3 24.9 excess 2y -9.9 27.1
drawdown -15.1 -14.0
landing {'BULL': 63, 'BASE': 145}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "DURABLE", "reviewed": "2026-09-22", "risk": 1, "why": "Pure-play regulated wires utility; PJM capaci'}
2014-01-10 27.17 FY13E $1.42 (last full year, FY12) Q3 2013 11.5 2.9 32.2 42.8 17.2 -34.1 False BULL
2014-01-17 27.2 FY13E $1.42 (last full year, FY12) Q3 2013 10.1 3.4 32.2 45.7 16.4 -34.1 False BULL
2014-01-24 28.27 FY13E $1.42 (last full year, FY12) Q3 2013 7.9 -3.1 32.2 37.5 11.4 -34.1 True BULL
2014-01-31 29.0 FY13E $1.42 (last full year, FY12) Q3 2013 10.5 -2.7 32.2 33.7 8.0 -34.1 True BULL
2014-02-07 29.44 FY14E $2.0 (last full year, FY13) Q4 2013 20.2 11.1 32.2 35.0 6.1 -34.1 False BASE
2014-02-14 29.74 FY14E $2.0 (last full year, FY13) Q4 2013 10.8 5.0 32.2 31.5 4.8 -34.1 False BASE
2014-02-21 30.42 FY14E $2.0 (last full year, FY13) Q4 2013 10.8 2.1 32.2 30.4 2.3 -34.1 False BASE
2014-02-28 30.41 FY14E $2.0 (last full year, FY13) Q4 2013 12.5 3.5 32.2 33.1 2.2 -34.1 False BASE
2014-03-07 29.82 FY14E $2.0 (last full year, FY13) Q4 2013 22.1 11.2 32.2 33.8 4.2 -34.1 False BASE
2014-03-14 30.64 FY14E $2.0 (last full year, FY13) Q4 2013 21.2 7.2 32.2 28.6 1.6 -34.1 False BULL
2014-03-21 32.55 FY14E $2.0 (last full year, FY13) Q4 2013 14.8 0.4 32.2 22.0 -4.3 -34.1 False BULL
2014-03-28 33.29 FY14E $2.0 (last full year, FY13) Q4 2013 13.1 -1.0 32.2 18.4 -6.3 -34.1 True BULL
2014-04-04 34.47 FY14E $2.0 (last full year, FY13) Q4 2013 10.2 -4.9 32.2 15.8 -9.4 -34.1 True BULL
2014-04-11 35.16 FY14E $2.0 (last full year, FY13) Q4 2013 5.3 -11.7 32.2 13.5 -11.1 -34.1 True BULL
2014-04-17 36.06 FY14E $2.0 (last full year, FY13) Q4 2013 2.2 -13.7 32.2 10.0 -13.3 -34.1 True BULL
2014-04-25 36.26 FY14E $2.0 (last full year, FY13) Q4 2013 1.1 -15.3 32.2 7.1 -13.7 -34.1 True BULL
2014-05-01 35.99 FY14E $2.0 (last full year, FY13) Q1 2014 4.4 -9.6 32.2 5.8 -13.0 -34.1 True BASE
2014-05-09 36.2 FY14E $2.0 (last full year, FY13) Q1 2014 4.2 -9.7 32.2 3.2 -13.4 -34.1 True BASE
2014-05-16 34.37 FY14E $2.0 (last full year, FY13) Q1 2014 8.3 -6.1 32.2 11.4 -8.7 -34.1 True BASE
2014-05-23 34.15 FY14E $2.0 (last full year, FY13) Q1 2014 6.1 -6.1 32.2 14.6 -8.1 -34.1 True BASE
2014-05-30 36.83 FY14E $2.0 (last full year, FY13) Q1 2014 -0.0 -13.4 32.2 8.2 -14.8 -34.1 True BASE
2014-06-06 37.41 FY14E $2.0 (last full year, FY13) Q1 2014 0.3 -12.1 32.2 8.2 -16.1 -34.1 True BASE
2014-06-13 35.72 FY14E $2.0 (last full year, FY13) Q1 2014 3.3 -8.4 32.2 12.9 -12.1 -34.1 True BASE
2014-06-20 36.76 FY14E $2.0 (last full year, FY13) Q1 2014 0.5 -9.9 32.2 10.6 -14.5 -34.1 True BASE
2014-06-27 36.29 FY14E $2.0 (last full year, FY13) Q1 2014 2.2 -4.1 32.2 11.7 -13.3 -34.1 True BASE
2014-07-03 33.97 FY14E $2.0 (last full year, FY13) Q1 2014 14.5 4.4 32.2 16.6 -7.2 -34.1 True BASE
2014-07-11 33.78 FY14E $2.0 (last full year, FY13) Q1 2014 15.1 2.3 32.2 16.9 -6.5 -34.1 True BASE
2014-07-18 32.09 FY14E $2.0 (last full year, FY13) Q1 2014 22.0 8.3 32.2 27.6 -1.3 -34.1 True BASE
2014-07-25 31.45 FY14E $2.0 (last full year, FY13) Q1 2014 27.1 13.3 32.2 29.7 1.0 -34.1 True BASE
2014-08-01 31.54 FY14E $2.0 (last full year, FY13) Q2 2014 26.7 9.6 32.2 34.2 1.0 -34.1 False BULL
2014-08-08 32.12 FY14E $2.0 (last full year, FY13) Q2 2014 20.2 3.0 32.2 30.7 -0.5 -34.1 False BULL
2014-08-15 31.8 FY14E $2.0 (last full year, FY13) Q2 2014 16.7 0.5 32.2 30.9 0.7 -34.1 False BULL
2014-08-22 32.39 FY14E $2.0 (last full year, FY13) Q2 2014 14.0 0.1 32.2 29.8 -1.1 -34.1 False BULL
2014-08-29 33.42 FY14E $2.0 (last full year, FY13) Q2 2014 9.4 -3.6 32.2 25.7 -4.0 -34.1 True BULL
2014-09-05 33.81 FY14E $2.0 (last full year, FY13) Q2 2014 8.2 -4.6 32.2 22.4 -4.9 -34.1 True BULL
2014-09-12 32.86 FY14E $2.0 (last full year, FY13) Q2 2014 9.9 -2.9 32.2 26.8 -1.9 -34.1 True BASE
2014-09-19 34.41 FY14E $2.0 (last full year, FY13) Q2 2014 6.5 -4.1 32.2 19.4 -6.2 -34.1 True BULL
2014-09-26 33.7 FY14E $2.0 (last full year, FY13) Q2 2014 10.7 -1.8 32.2 21.6 -3.9 -34.1 True BULL
2014-10-03 34.88 FY14E $2.0 (last full year, FY13) Q2 2014 1.1 -13.0 32.2 19.4 -6.9 -34.1 True BASE
2014-10-10 34.83 FY14E $2.0 (last full year, FY13) Q2 2014 0.5 -17.5 32.2 20.9 -6.7 -34.1 True BASE
2014-10-17 34.38 FY14E $2.0 (last full year, FY13) Q2 2014 2.5 -14.7 32.2 26.2 -5.4 -34.1 True BASE
2014-10-24 35.73 FY14E $2.0 (last full year, FY13) Q2 2014 -1.6 -15.4 32.2 22.5 -8.8 -34.1 True BASE
2014-10-30 36.7 FY14E $2.0 (last full year, FY13) Q3 2014 -2.7 -13.5 32.2 20.0 -11.0 -34.1 True BASE
2014-11-07 37.77 FY14E $2.0 (last full year, FY13) Q3 2014 -4.9 -13.9 32.2 19.3 -13.2 -34.1 True BASE
2014-11-14 35.41 FY14E $2.0 (last full year, FY13) Q3 2014 -6.0 -16.3 32.2 30.5 -7.3 -34.1 True BASE
2014-11-21 36.25 FY14E $2.0 (last full year, FY13) Q3 2014 -3.5 -14.1 32.2 24.7 -9.3 -34.1 True BASE
2014-11-28 36.17 FY14E $2.0 (last full year, FY13) Q3 2014 -0.8 -11.3 32.2 26.6 -8.8 -34.1 True BASE
2014-12-05 35.59 FY14E $2.0 (last full year, FY13) Q3 2014 0.7 -9.7 32.2 26.6 -7.0 -34.1 True BASE
2014-12-12 35.92 FY14E $2.0 (last full year, FY13) Q3 2014 3.0 -13.8 32.2 24.8 -7.5 -34.1 True BASE
2014-12-19 37.61 FY14E $2.0 (last full year, FY13) Q3 2014 1.7 -11.7 32.2 15.5 -11.1 -34.1 True BASE
2014-12-26 38.21 FY14E $2.0 (last full year, FY13) Q3 2014 -1.1 -13.5 32.2 11.6 -12.2 -34.1 True BASE
2015-01-02 37.57 FY14E $2.0 (last full year, FY13) Q3 2014 1.1 -11.9 32.2 15.5 -10.4 -33.0 True BASE
2015-01-09 36.49 FY14E $2.0 (last full year, FY13) Q3 2014 3.5 -11.6 32.2 15.0 -7.3 -33.0 True BASE
2015-01-16 37.38 FY14E $2.0 (last full year, FY13) Q3 2014 1.5 -15.4 32.2 13.1 -9.1 -33.0 True BASE
2015-01-23 37.37 FY14E $2.0 (last full year, FY13) Q3 2014 1.2 -13.4 32.2 13.3 -8.8 -31.9 True BASE
2015-01-30 36.04 FY14E $2.0 (last full year, FY13) Q3 2014 4.2 -14.3 32.2 16.8 -5.0 -31.1 True BASE
2015-02-06 35.0 FY14E $2.0 (last full year, FY13) Q3 2014 9.5 -6.2 32.2 15.1 -1.9 -27.3 True BASE
2015-02-13 33.51 FY15E $1.88 (last full year, FY14) Q4 2014 12.3 -2.9 32.2 20.9 2.7 -26.9 True BASE
2015-02-20 33.39 FY15E $1.88 (last full year, FY14) Q4 2014 14.1 -1.3 32.2 24.4 3.2 -26.9 True BASE
2015-02-27 33.92 FY15E $1.88 (last full year, FY14) Q4 2014 15.2 -1.5 32.2 21.1 1.9 -26.9 True BASE
2015-03-06 32.27 FY15E $1.88 (last full year, FY14) Q4 2014 19.6 0.8 32.2 27.1 7.3 -26.9 True BASE
2015-03-13 32.39 FY15E $1.88 (last full year, FY14) Q4 2014 18.7 -1.0 32.2 27.5 7.0 -26.9 True BASE
2015-03-20 33.2 FY15E $1.88 (last full year, FY14) Q4 2014 14.7 -2.0 32.2 27.0 4.5 -26.9 True BASE
2015-03-27 32.43 FY15E $1.88 (last full year, FY14) Q4 2014 18.3 0.4 32.2 30.5 7.0 -26.9 True BASE
2015-04-02 33.38 FY15E $1.88 (last full year, FY14) Q4 2014 15.3 -3.1 32.2 26.2 4.0 -26.9 True BASE
2015-04-10 33.38 FY15E $1.88 (last full year, FY14) Q4 2014 14.8 -1.4 32.2 27.4 4.1 -26.9 True BASE
2015-04-17 32.99 FY15E $1.88 (last full year, FY14) Q4 2014 16.5 -0.6 32.2 30.1 5.4 -26.9 True BASE
2015-04-24 34.06 FY15E $1.88 (last full year, FY14) Q4 2014 11.6 -4.6 32.2 26.3 2.1 -26.9 True BASE
2015-04-30 34.02 FY15E $1.88 (last full year, FY14) Q1 2015 9.2 -9.2 32.2 28.0 2.3 -26.9 True BASE
2015-05-08 33.93 FY15E $1.88 (last full year, FY14) Q1 2015 8.4 -9.0 32.2 31.4 2.5 -26.5 True BASE
2015-05-15 34.5 FY15E $1.88 (last full year, FY14) Q1 2015 7.9 -9.3 32.2 27.8 0.7 -26.5 True BASE
2015-05-22 34.4 FY15E $1.88 (last full year, FY14) Q1 2015 10.7 -5.9 32.2 27.2 1.0 -26.0 True BASE
2015-05-29 33.83 FY15E $1.88 (last full year, FY14) Q1 2015 13.4 -5.3 32.2 31.8 2.8 -25.7 True BASE
2015-06-05 33.43 FY15E $1.88 (last full year, FY14) Q1 2015 17.2 -3.4 32.2 32.6 4.2 -25.7 True BASE
2015-06-12 33.9 FY15E $1.88 (last full year, FY14) Q1 2015 15.1 -5.0 32.2 30.9 2.8 -25.7 True BASE
2015-06-19 33.53 FY15E $1.88 (last full year, FY14) Q1 2015 17.4 -2.9 32.2 35.7 4.1 -25.5 True BASE
2015-06-26 32.11 FY15E $1.88 (last full year, FY14) Q1 2015 23.8 3.6 32.2 43.0 8.8 -25.5 True BASE
2015-07-02 32.05 FY15E $1.88 (last full year, FY14) Q1 2015 20.5 -0.5 32.2 46.0 9.1 -25.5 True BASE
2015-07-10 32.75 FY15E $1.88 (last full year, FY14) Q1 2015 16.9 -4.2 32.2 40.6 6.7 -25.5 True BASE
2015-07-17 33.49 FY15E $1.88 (last full year, FY14) Q1 2015 18.2 -1.6 32.2 36.8 4.4 -25.5 True BASE
2015-07-24 30.91 FY15E $1.88 (last full year, FY14) Q1 2015 28.6 5.6 32.2 47.3 13.1 -25.5 True BASE
2015-07-30 31.65 FY15E $1.88 (last full year, FY14) Q2 2015 29.4 8.0 32.2 44.3 10.5 -25.5 False BASE
2015-08-07 32.44 FY15E $1.88 (last full year, FY14) Q2 2015 25.6 2.1 32.2 43.8 7.9 -25.5 False BASE
2015-08-14 33.08 FY15E $1.88 (last full year, FY14) Q2 2015 21.4 -0.6 32.2 42.9 6.0 -25.5 True BASE
2015-08-21 33.0 FY15E $1.88 (last full year, FY14) Q2 2015 22.8 -4.5 32.2 45.5 6.4 -22.8 True BASE
2015-08-28 31.4 FY15E $1.88 (last full year, FY14) Q2 2015 30.0 2.8 32.2 50.7 12.1 -20.0 False BASE
2015-09-04 29.72 FY15E $1.88 (last full year, FY14) Q2 2015 34.9 1.6 32.2 61.2 18.7 -20.0 False BASE
2015-09-11 29.7 FY15E $1.88 (last full year, FY14) Q2 2015 38.1 6.9 32.2 62.0 19.0 -20.0 False BASE
2015-09-18 30.91 FY15E $1.88 (last full year, FY14) Q2 2015 29.3 -3.2 32.2 55.7 14.6 -20.0 True BASE
2015-09-25 29.5 FY15E $1.88 (last full year, FY14) Q2 2015 36.1 2.3 32.2 57.6 20.3 -20.0 False BASE
2015-10-02 29.82 FY15E $1.88 (last full year, FY14) Q2 2015 36.5 2.4 32.2 60.7 19.2 -20.0 False BASE
2015-10-09 30.82 FY15E $1.88 (last full year, FY14) Q2 2015 31.7 1.0 32.2 55.6 15.7 -20.0 False BASE
2015-10-16 30.46 FY15E $1.88 (last full year, FY14) Q2 2015 38.6 8.5 32.2 55.6 17.5 -20.0 False BULL
2015-10-23 29.86 FY15E $1.88 (last full year, FY14) Q2 2015 41.7 13.8 32.2 58.9 20.3 -20.0 False BULL
2015-10-30 27.92 FY15E $1.88 (last full year, FY14) Q3 2015 53.3 25.4 32.2 73.0 29.2 -20.0 False BULL
2015-11-06 28.09 FY15E $1.88 (last full year, FY14) Q3 2015 54.0 26.3 32.2 71.7 28.9 -20.0 False BULL
2015-11-13 28.34 FY15E $1.88 (last full year, FY14) Q3 2015 56.5 24.4 32.2 74.7 28.4 -20.0 False BULL
2015-11-20 28.0 FY15E $1.88 (last full year, FY14) Q3 2015 56.9 29.1 32.2 76.4 30.7 -20.0 False BULL
2015-11-27 27.62 FY15E $1.88 (last full year, FY14) Q3 2015 60.1 31.6 32.2 79.2 33.0 -20.0 False BULL
2015-12-04 26.71 FY15E $1.88 (last full year, FY14) Q3 2015 65.2 34.8 32.2 90.6 38.2 -20.0 False BULL
2015-12-11 25.94 FY15E $1.88 (last full year, FY14) Q3 2015 71.5 35.1 32.2 96.0 42.9 -20.0 False BULL
2015-12-18 26.9 FY15E $1.88 (last full year, FY14) Q3 2015 60.1 21.3 32.2 85.0 38.2 -20.0 False BULL
2015-12-24 27.75 FY15E $1.88 (last full year, FY14) Q3 2015 49.9 15.3 32.2 72.2 34.2 -20.0 False BULL
2015-12-31 27.77 FY15E $1.88 (last full year, FY14) Q3 2015 51.2 15.7 32.2 75.4 34.3 -20.0 False BULL
2016-01-08 27.82 FY15E $1.88 (last full year, FY14) Q3 2015 48.0 0.4 32.2 77.4 34.3 -20.0 False BULL
2016-01-15 27.46 FY15E $1.88 (last full year, FY14) Q3 2015 49.2 -3.8 32.2 81.2 36.3 -20.0 False BULL
2016-01-22 28.03 FY15E $1.88 (last full year, FY14) Q3 2015 44.9 -8.3 32.2 79.1 33.6 -20.0 False BULL
2016-01-29 29.57 FY15E $1.88 (last full year, FY14) Q3 2015 38.3 -13.4 32.2 69.6 26.9 -20.0 False BULL
2016-02-04 32.25 FY16E $2.54 (last full year, FY15) Q4 2015 24.9 -23.7 32.2 59.1 16.5 -20.0 False BASE
2016-02-12 30.46 FY16E $2.54 (last full year, FY15) Q4 2015 29.5 -17.7 32.2 69.3 23.4 -20.0 False BASE
2016-02-19 31.24 FY16E $2.54 (last full year, FY15) Q4 2015 29.3 -17.8 32.2 67.0 20.5 -20.0 False BASE
2016-02-26 31.73 FY16E $2.54 (last full year, FY15) Q4 2015 28.1 -19.2 32.2 65.7 18.7 -20.0 False BASE
2016-03-04 33.36 FY16E $2.54 (last full year, FY15) Q4 2015 18.5 -20.4 32.2 57.3 12.9 -20.0 False BASE
2016-03-11 34.73 FY16E $2.54 (last full year, FY15) Q4 2015 15.5 -26.7 32.2 52.9 8.6 -20.0 True BASE
2016-03-18 34.84 FY16E $2.54 (last full year, FY15) Q4 2015 17.7 -21.1 32.2 54.1 8.3 -20.0 True BASE
2016-03-24 35.31 FY16E $2.54 (last full year, FY15) Q4 2015 14.2 -17.5 32.2 53.7 7.0 -20.0 True BASE
2016-04-01 35.66 FY16E $2.54 (last full year, FY15) Q4 2015 16.7 -15.0 32.2 51.0 6.1 -20.0 True BASE
2016-04-08 34.7 FY16E $2.54 (last full year, FY15) Q4 2015 18.9 -12.7 32.2 54.6 9.2 -20.0 True BASE
2016-04-15 34.37 FY16E $2.54 (last full year, FY15) Q4 2015 19.1 -13.0 32.2 57.7 10.3 -20.0 True BASE
2016-04-22 34.09 FY16E $2.54 (last full year, FY15) Q4 2015 20.9 -11.2 32.2 56.9 11.4 -20.0 True BASE
2016-04-29 35.09 FY16E $2.54 (last full year, FY15) Q4 2015 21.0 -12.7 32.2 54.1 8.5 -20.0 True BASE
2016-05-06 35.68 FY16E $2.54 (last full year, FY15) Q1 2016 22.5 -11.4 32.2 49.7 7.1 -20.0 True BULL
2016-05-13 34.94 FY16E $2.54 (last full year, FY15) Q1 2016 22.9 -15.0 32.2 53.2 9.7 -20.0 True BULL
2016-05-20 34.27 FY16E $2.54 (last full year, FY15) Q1 2016 22.8 -13.8 32.2 54.6 12.1 -20.0 True BULL
2016-05-27 34.33 FY16E $2.54 (last full year, FY15) Q1 2016 26.2 -7.8 32.2 56.2 12.2 -20.0 True BULL
2016-06-03 34.96 FY16E $2.54 (last full year, FY15) Q1 2016 24.8 -9.8 32.2 50.4 10.4 -20.0 True BULL
2016-06-10 34.6 FY16E $2.54 (last full year, FY15) Q1 2016 23.2 -13.7 32.2 55.0 11.8 -20.0 True BULL
2016-06-17 34.65 FY16E $2.54 (last full year, FY15) Q1 2016 27.4 -11.5 32.2 57.3 11.8 -20.0 True BULL
2016-06-24 34.39 FY16E $2.54 (last full year, FY15) Q1 2016 28.3 -11.5 32.2 57.6 13.0 -20.0 True BULL
2016-07-01 36.41 FY16E $2.54 (last full year, FY15) Q1 2016 24.2 -9.5 32.2 43.1 7.0 -20.0 True BULL
2016-07-08 36.11 FY16E $2.54 (last full year, FY15) Q1 2016 26.6 -7.4 32.2 46.3 8.2 -20.0 True BULL
2016-07-15 36.49 FY16E $2.54 (last full year, FY15) Q1 2016 23.4 -10.6 32.2 45.1 7.4 -20.0 True BULL
2016-07-22 37.41 FY16E $2.54 (last full year, FY15) Q1 2016 19.5 -13.7 32.2 37.2 5.0 -20.0 True BULL
2016-07-29 37.28 FY16E $2.54 (last full year, FY15) Q1 2016 20.3 -13.7 32.2 34.4 5.6 -19.9 True BULL
2016-08-05 36.14 FY16E $2.54 (last full year, FY15) Q1 2016 24.9 -9.5 32.2 34.1 9.2 -17.0 True BULL
2016-08-10 35.53 FY16E $2.54 (last full year, FY15) Q2 2016 28.8 -5.7 32.2 38.6 11.3 -15.6 True BASE
2016-08-19 34.37 FY16E $2.54 (last full year, FY15) Q2 2016 37.3 2.5 32.2 43.7 15.4 -15.1 False BASE
2016-08-26 33.9 FY16E $2.54 (last full year, FY15) Q2 2016 37.7 1.0 32.2 46.8 17.4 -15.1 False BASE
2016-09-02 34.07 FY16E $2.54 (last full year, FY15) Q2 2016 36.1 -1.2 32.2 50.7 17.1 -15.1 False BASE
2016-09-09 33.4 FY16E $2.54 (last full year, FY15) Q2 2016 39.9 0.6 32.2 56.1 19.8 -15.1 True BASE
2016-09-16 33.83 FY16E $2.54 (last full year, FY15) Q2 2016 38.2 -2.1 32.2 52.2 18.6 -15.1 True BASE
2016-09-23 34.8 FY16E $2.54 (last full year, FY15) Q2 2016 33.1 -6.6 32.2 50.6 15.7 -15.1 False BASE
2016-09-30 33.29 FY16E $2.54 (last full year, FY15) Q2 2016 39.2 0.2 32.2 57.4 21.3 -15.1 True BASE
2016-10-07 32.18 FY16E $2.54 (last full year, FY15) Q2 2016 44.4 6.0 32.2 63.3 25.8 -15.1 True BASE
2016-10-14 32.7 FY16E $2.54 (last full year, FY15) Q2 2016 39.4 5.3 32.2 56.6 24.1 -15.1 True BASE
2016-10-21 32.5 FY16E $2.54 (last full year, FY15) Q2 2016 44.0 10.3 32.2 50.2 25.1 -15.1 True BASE
2016-10-27 33.27 FY16E $2.54 (last full year, FY15) Q3 2016 39.1 10.1 32.2 50.3 22.4 -15.1 True BASE
2016-11-04 32.69 FY16E $2.54 (last full year, FY15) Q3 2016 40.9 5.8 32.2 48.7 24.8 -15.1 True BASE
2016-11-11 30.0 FY16E $2.54 (last full year, FY15) Q3 2016 58.0 25.1 32.2 59.3 36.2 -15.1 True BASE
2016-11-18 31.73 FY16E $2.54 (last full year, FY15) Q3 2016 53.1 23.3 32.2 56.2 29.0 -15.1 True BASE
2016-11-25 32.58 FY16E $2.54 (last full year, FY15) Q3 2016 45.9 22.7 32.2 48.3 25.9 -15.1 True BASE
2016-12-02 33.01 FY16E $2.54 (last full year, FY15) Q3 2016 48.7 18.8 32.2 45.6 24.5 -15.1 True BASE
2016-12-09 34.9 FY16E $2.54 (last full year, FY15) Q3 2016 42.3 21.6 32.2 40.6 18.0 -15.1 True BASE
2016-12-16 35.72 FY16E $2.54 (last full year, FY15) Q3 2016 39.3 19.8 32.2 36.7 15.6 -15.1 True BASE
2016-12-23 35.3 FY16E $2.54 (last full year, FY15) Q3 2016 37.6 26.6 32.2 39.8 17.3 -15.1 True BASE
2016-12-30 35.49 FY16E $2.54 (last full year, FY15) Q3 2016 33.6 18.4 32.2 39.5 16.9 -15.1 True BASE
2017-01-06 36.08 FY16E $2.54 (last full year, FY15) Q3 2016 31.1 15.7 32.2 38.0 15.3 -15.1 True BASE
2017-01-13 35.44 FY16E $2.54 (last full year, FY15) Q3 2016 36.8 18.4 32.2 42.0 17.8 -15.1 True BASE
2017-01-20 35.8 FY16E $2.54 (last full year, FY15) Q3 2016 36.2 14.3 32.2 43.9 16.9 -15.1 True BASE
2017-01-27 35.08 FY16E $2.54 (last full year, FY15) Q3 2016 40.0 19.6 32.2 46.6 19.8 -15.1 True BASE
2017-02-03 35.78 FY16E $2.54 (last full year, FY15) Q3 2016 40.2 18.1 32.2 46.3 17.9 -15.1 True BASE
2017-02-09 34.85 FY17E $2.54 (last full year, FY15) Q4 2016 44.7 23.1 32.2 50.2 21.7 -15.1 True BASE
2017-02-17 35.58 FY17E $2.54 (last full year, FY15) Q4 2016 42.3 20.1 32.2 50.6 19.8 -15.1 True BASE
2017-02-24 37.18 FY17E $2.54 (last full year, FY15) Q4 2016 38.4 16.3 32.2 42.6 15.1 -15.1 False BASE
2017-03-03 36.32 FY17E $2.54 (last full year, FY15) Q4 2016 41.2 19.4 32.2 33.2 18.4 -15.1 False BASE
2017-03-10 35.97 FY17E $2.54 (last full year, FY15) Q4 2016 43.2 23.6 32.2 31.6 20.2 -15.1 True BASE
2017-03-17 36.01 FY17E $2.54 (last full year, FY15) Q4 2016 46.4 23.5 32.2 11.6 20.7 -15.1 True BASE
2017-03-24 36.12 FY17E $2.54 (last full year, FY15) Q4 2016 46.8 23.0 32.2 7.2 21.0 -15.1 True BASE
2017-03-31 35.98 FY17E $2.54 (last full year, FY15) Q4 2016 46.9 22.8 32.2 15.1 22.1 -15.1 True BASE
2017-04-07 35.97 FY17E $2.54 (last full year, FY15) Q4 2016 46.3 19.3 32.2 11.2 22.7 -15.1 True BASE
2017-04-13 35.97 FY17E $2.54 (last full year, FY15) Q4 2016 45.8 16.6 32.2 16.6 23.3 -15.1 True BASE
2017-04-21 35.03 FY17E $2.54 (last full year, FY15) Q4 2016 48.8 20.9 32.2 13.8 27.2 -15.1 True BASE
2017-04-28 34.63 FY17E $2.54 (last full year, FY15) Q4 2016 53.6 26.1 32.2 21.4 29.3 -15.1 True BASE
2017-05-04 34.05 FY17E $2.54 (last full year, FY15) Q1 2017 54.5 27.1 32.2 16.4 32.1 -15.1 True BASE
2017-05-12 34.13 FY17E $2.54 (last full year, FY15) Q1 2017 51.6 26.8 32.2 19.3 32.3 -15.1 True BASE
2017-05-19 35.06 FY17E $2.54 (last full year, FY15) Q1 2017 47.6 23.4 32.2 16.8 29.3 -15.1 True BASE
2017-05-26 35.82 FY17E $2.54 (last full year, FY15) Q1 2017 46.1 24.9 32.2 16.8 27.0 -15.1 False BASE
2017-06-02 36.6 FY17E $2.54 (last full year, FY15) Q1 2017 38.9 22.0 32.2 18.0 24.6 -15.1 False BASE
2017-06-09 36.62 FY17E $2.54 (last full year, FY15) Q1 2017 43.9 21.6 32.2 22.2 25.1 -15.1 False BASE
2017-06-16 37.08 FY17E $2.54 (last full year, FY15) Q1 2017 44.4 21.6 32.2 15.5 24.0 -15.1 False BASE
2017-06-23 36.5 FY17E $2.54 (last full year, FY15) Q1 2017 45.6 20.5 32.2 13.7 26.5 -15.1 False BASE
2017-06-30 36.07 FY17E $2.54 (last full year, FY15) Q1 2017 40.6 15.1 32.2 12.4 28.3 -15.1 False BASE
2017-07-07 35.58 FY17E $2.54 (last full year, FY15) Q1 2017 46.0 18.5 32.2 15.9 30.4 -15.1 False BASE
2017-07-14 36.06 FY17E $2.54 (last full year, FY15) Q1 2017 43.7 17.1 32.2 16.8 29.0 -15.1 False BASE
2017-07-21 37.48 FY17E $2.54 (last full year, FY15) Q1 2017 34.3 9.7 32.2 14.7 24.5 -15.1 True BASE
2017-07-28 38.4 FY17E $2.54 (last full year, FY15) Q1 2017 26.5 0.0 32.2 10.0 21.7 -15.1 True BASE
2017-08-03 38.44 FY17E $2.54 (last full year, FY15) Q2 2017 23.6 0.9 32.2 9.9 21.7 -15.1 False BASE
2017-08-11 37.5 FY17E $2.54 (last full year, FY15) Q2 2017 27.0 3.3 32.2 11.5 24.9 -15.1 False BASE
2017-08-18 37.99 FY17E $2.54 (last full year, FY15) Q2 2017 26.2 2.9 32.2 8.9 23.4 -15.1 False BASE
2017-08-25 38.3 FY17E $2.54 (last full year, FY15) Q2 2017 24.5 3.8 32.2 8.2 22.4 -15.1 False BASE
2017-09-01 37.54 FY17E $2.54 (last full year, FY15) Q2 2017 33.3 11.2 32.2 8.3 25.0 -15.1 False BASE
2017-09-08 38.17 FY17E $2.54 (last full year, FY15) Q2 2017 33.4 8.3 32.2 6.7 23.1 -15.1 False BULL
2017-09-15 37.61 FY17E $2.54 (last full year, FY15) Q2 2017 33.1 8.6 32.2 7.6 25.2 -15.1 False BASE
2017-09-22 37.12 FY17E $2.54 (last full year, FY15) Q2 2017 38.1 14.3 32.2 6.5 27.0 -15.1 False BULL
2017-09-29 37.67 FY17E $2.54 (last full year, FY15) Q2 2017 36.4 14.6 32.2 5.2 25.5 -15.1 False BULL
2017-10-06 38.15 FY17E $2.54 (last full year, FY15) Q2 2017 34.3 14.5 32.2 8.7 24.2 -15.1 False BULL
2017-10-13 39.24 FY17E $2.54 (last full year, FY15) Q2 2017 28.2 7.9 32.2 15.4 20.9 -15.1 False BULL
2017-10-20 39.58 FY17E $2.54 (last full year, FY15) Q2 2017 19.9 -0.0 32.2 18.0 20.0 -15.1 False BASE
2017-10-27 40.25 FY17E $2.54 (last full year, FY15) Q2 2017 21.0 -0.1 32.2 12.9 18.1 -15.1 True BASE
2017-11-03 40.94 FY17E $2.54 (last full year, FY15) Q3 2017 17.6 -4.9 32.2 14.3 16.2 -15.1 True BULL
2017-11-10 41.3 FY17E $2.54 (last full year, FY15) Q3 2017 15.0 -8.7 32.2 14.5 15.2 -15.1 True BULL
2017-11-17 41.26 FY17E $2.54 (last full year, FY15) Q3 2017 16.0 -9.0 32.2 15.0 15.2 -14.3 True BULL
2017-11-24 41.63 FY17E $2.54 (last full year, FY15) Q3 2017 13.5 -9.9 32.2 13.2 14.2 -14.3 True BULL
2017-12-01 41.83 FY17E $2.54 (last full year, FY15) Q3 2017 12.9 -9.9 32.2 9.0 13.6 -14.2 True BULL
2017-12-08 41.05 FY17E $2.54 (last full year, FY15) Q3 2017 16.2 -6.4 32.2 11.3 15.6 -14.2 True BULL
2017-12-15 40.74 FY17E $2.54 (last full year, FY15) Q3 2017 14.5 -8.0 32.2 15.6 16.4 -14.0 True BULL
2017-12-22 39.01 FY17E $2.54 (last full year, FY15) Q3 2017 23.8 -0.1 32.2 18.2 21.5 -14.0 True BULL
2017-12-29 39.41 FY17E $2.54 (last full year, FY15) Q3 2017 22.4 -2.6 32.2 17.2 20.3 -14.0 True BULL
no 2-year horizon yet: 0 [] []

## 2018-2021 (209 dates): HINDSIGHT, hypotheses only

**Everything below is hindsight.** It was written after the 209 models of 2018-01-05 to 2021-12-31 were built, validated, firewalled,
committed and pushed (retro/README.md, "EXC 2018-2021"), and after the 2008-2017 findings above were first opened. These are hypotheses
for the live model, to be tested on other tickers and periods; none may feed `retro/facts/EXC.json`, `retro/build_exc.py`, the engine
or any rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables: `python3 retro/generators/exc/findings_tables.py
2018,2019,2020,2021` (2-year total returns from `outcome.json`; "call held" is `call_check_2y`). The outcome tool prices later days on the
as-of basis, so Yahoo's 1402:1000 factor of 2022-02-02 (the Constellation separation) counts the distributed shares at their
separation-day value relative to EXC, for the 2020-2021 dates whose horizons cross it.

### What happened, in one paragraph

The models stood on GAAP EPS of FY15's $2.54 (January 2018), FY17's $3.97 with the Tax Act's remeasurement, FY18's $2.07, FY19's $3.01
and FY20's $2.01, and read RICH 168, CHEAP 25 and FAIR 16 of 209. Two-year total returns ran from -13.6% to +113.7%: near zero from the
2018 and 2019 dates (the stock flat into the March 2020 fall), strongly positive from the 2020 and 2021 dates. The RICH calls (median
+27.5%, 69 of 168 cleared the 15%/yr hurdle, 95 beat SPY) held on 70; the CHEAP calls (median +1.8%) on 7 of 25 and the FAIR calls
(median -7.1%) on none. Calls held on 77 of 209 (2018 13, 2019 52, 2020 9, 2021 3). Scenario landings at two years: BULL 146, BASE 52,
XBULL 11, none at BEAR.

### Observations (hypotheses)

1. **The batch's deciding call scored badly in hindsight.** FY2017 kept at GAAP $3.97 (its $1.37 tax-reform remeasurement inside, the
   listed net benefits under half the year without them) made the 52 FY2018E dates 9.1-12.0x and gave the batch its only CHEAP and FAIR
   year: the 39 CHEAP and FAIR dates of 2018-02-08 to 2018-11-02 returned a median -2.0%, 3 cleared the hurdle and 5 held. Excluded, or
   at a derived $2.67, those dates read RICH (40-45 classes), which would have held more often. Hypothesis: a one-time deferred tax
   remeasurement passes the mirror of the AAPL FY2002 test when the year's other items offset it, yet it inflates the next year's
   anchor by half; a test on the single largest benefit, not the net, deserves a look on other tickers' 2017 (not to be applied here).
2. **RICH on FY18's $2.07 held on all 52 dates of 2019** (21-25x against a 13-15x median; returns -13.6% to +30.5%, median +0.1%, none
   beat SPY). The 2018 plant retirement charges (Oyster Creek, TMI) depressed the anchor and the stock went nowhere: a held call partly
   for the wrong reason (the anchor's charges) and partly for the right one (the stock did not compound).
3. **RICH on dates far below the window's median failed again (2020).** From March 2020 the stock sat at 10.3-16.5x FY19's $3.01, at
   the 12th-65th percentile, yet read RICH on 51 of 53 dates; the two CHEAP dates (2020-03-20 and 2020-04-03) returned +106% and +114%,
   and the RICH ones a median +61.5% on the 49 AVOID dates (41 of the 51 RICH dates cleared the hurdle). As in 2014-2017, BEAR is FY2012's -62%/yr fall on every date and BULL the
   near-zero ten-year CAGR, so Ratio B stays high wherever the price sits; this is the third range in which that one year drives the
   class. Hypothesis (repeated): a BEAR taken from a year that passed the AAPL test only narrowly deserves a check.
4. **2021 read RICH on FY20's $2.01 (19-29x) and missed on 49 of 52** (median +32.8%, 49 beat SPY): FY2020 carried the Byron, Dresden and
   Mystic retirement decisions (reversed for Byron and Dresden on 2021-09-15) and the DPA payments, and kept at 56% of the year without
   them it anchored a year that the separation then re-rated. Excluding FY2020 moved only 3 classes, so the miss is not the anchor
   alone: the same BEAR-driven Ratio B as observation 3.
5. **The deliveries signal's four n/r quarters (ComEd's decoupled revenue) moved no class** either way; the signals at BEAR moved 33 and
   at XBULL 15 classes, fewer than in 2014-2017, as no acquisition seam (CENG, PHI) fed the growth signals.
6. **The adjusted (non-GAAP) EPS would have moved 40 classes (and the adjusted ranges on the GAAP history 42), almost all of them the
   FY2018E dates to RICH**: in this range the adjusted basis would have avoided the tax-inflated 2018 anchor. The GAAP reading is the
   rule (the marks recur); here it was the costly side, in 2014-2017 the conservative one.
7. Profile drift: today's profile reads Exelon as DURABLE, risk 1, a pure-play regulated wires utility (after the 2022 separation); on
   these dates the filings gave the merchant fleet with its wires utilities, DURABLE, risk 2, and the separation as text from
   2021-02-24. Nothing of it enters a model.

### Tables (2018-2021)

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 13 | +1.0% | -6.4% to +33.7% | 2 | 5 | -10.5% | 8 |
| class CHEAP, legacy tier ACCUMULATE (2018-02-08 to 2018-06-08) | 17 | +2.6% | -13.0% to +41.8% | 3 | 5 | +19.7% | 5 |
| class CHEAP, legacy tier WATCHLIST (2018-04-27 to 2018-07-27) | 6 | -2.0% | -8.7% to +2.1% | 0 | 0 | +5.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2018-07-06 to 2018-11-02) | 5 | -4.4% | -6.5% to +1.2% | 0 | 0 | +0.2% | 0 |
| class FAIR, legacy tier AVOID (2018-08-17 to 2018-10-26) | 11 | -9.2% | -13.6% to +2.4% | 0 | 0 | -5.4% | 0 |
| FY17E $2.54 (last full year, FY15) (2018-01-05 to 2018-02-02) | 5 | +30.1% | +26.7% to +33.7% | 2 | 5 | +24.2% | 0 |
| FY18E $3.97 (last full year, FY17) (2018-02-08 to 2018-12-28) | 47 | -2.0% | -13.6% to +41.8% | 3 | 5 | +1.2% | 13 |
| latest print Q3 2017 (2018-01-05 to 2018-02-02) | 5 | +30.1% | +26.7% to +33.7% | 2 | 5 | +24.2% | 0 |
| latest print Q4 2017 (2018-02-08 to 2018-04-27) | 12 | +5.9% | -13.0% to +41.8% | 3 | 5 | +24.2% | 5 |
| latest print Q1 2018 (2018-05-03 to 2018-07-27) | 13 | -2.2% | -8.7% to +11.9% | 0 | 0 | +6.0% | 0 |
| latest print Q2 2018 (2018-08-03 to 2018-10-26) | 13 | -8.5% | -13.6% to +2.4% | 0 | 0 | -5.4% | 0 |
| latest print Q3 2018 (2018-11-02 to 2018-12-28) | 9 | -0.7% | -6.4% to +2.7% | 0 | 0 | -12.2% | 8 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +14.5% to +34.4%
1y range -3.8 37.0 excess 2y -60.6 17.2
drawdown -41.2 -14.0

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +0.1% | -13.6% to +30.5% | 0 | 0 | -13.0% | 52 |
| FY18E $3.97 (last full year, FY17) (2019-01-04 to 2019-02-01) | 5 | -1.0% | -5.0% to +0.6% | 0 | 0 | -13.8% | 5 |
| FY19E $2.07 (last full year, FY18) (2019-02-08 to 2019-12-27) | 47 | +1.6% | -13.6% to +30.5% | 0 | 0 | -12.2% | 47 |
| latest print Q3 2018 (2019-01-04 to 2019-02-01) | 5 | -1.0% | -5.0% to +0.6% | 0 | 0 | -13.8% | 5 |
| latest print Q4 2018 (2019-02-08 to 2019-04-26) | 12 | -6.4% | -13.6% to -0.5% | 0 | 0 | -20.1% | 12 |
| latest print Q1 2019 (2019-05-03 to 2019-07-26) | 13 | -1.5% | -5.3% to +7.9% | 0 | 0 | -17.3% | 13 |
| latest print Q2 2019 (2019-08-02 to 2019-10-25) | 13 | +11.6% | +6.1% to +19.1% | 0 | 0 | -6.4% | 13 |
| latest print Q3 2019 (2019-11-01 to 2019-12-27) | 9 | +27.4% | +24.2% to +30.5% | 0 | 0 | +2.9% | 9 |
3y (52 dates with one): 3 of 52 cleared, 18 beat SPY; range +20.8% to +55.8%
1y range -35.4 6.1 excess 2y -56.6 -20.1
drawdown -41.2 -40.5

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 49 | +61.5% | +22.8% to +95.0% | 39 | 39 | +44.0% | 7 |
| class CHEAP, legacy tier WATCHLIST (2020-03-20 to 2020-04-03) | 2 | +113.7% | +105.8% to +113.7% | 2 | 2 | +63.1% | 2 |
| class RICH, legacy tier WATCHLIST (2020-06-26 to 2020-09-18) | 2 | +84.2% | +82.3% to +84.2% | 2 | 2 | +70.2% | 0 |
| FY19E $2.07 (last full year, FY18) (2020-01-03 to 2020-02-07) | 6 | +29.5% | +24.0% to +33.3% | 1 | 0 | +1.1% | 5 |
| FY20E $3.01 (last full year, FY19) (2020-02-12 to 2020-12-31) | 47 | +75.0% | +22.8% to +113.7% | 42 | 43 | +46.8% | 4 |
| latest print Q3 2019 (2020-01-03 to 2020-02-07) | 6 | +29.5% | +24.0% to +33.3% | 1 | 0 | +1.1% | 5 |
| latest print Q4 2019 (2020-02-12 to 2020-05-01) | 12 | +87.6% | +22.8% to +113.7% | 10 | 8 | +38.1% | 4 |
| latest print Q1 2020 (2020-05-08 to 2020-07-31) | 13 | +78.7% | +61.5% to +94.8% | 13 | 13 | +48.9% | 0 |
| latest print Q2 2020 (2020-08-05 to 2020-10-30) | 13 | +75.0% | +29.8% to +88.7% | 11 | 13 | +59.3% | 0 |
| latest print Q3 2020 (2020-11-04 to 2020-12-31) | 9 | +46.1% | +31.4% to +52.4% | 8 | 9 | +43.7% | 0 |
3y (53 dates with one): 29 of 53 cleared, 47 beat SPY; range +25.9% to +105.5%
1y range -14.5 46.5 excess 2y -19.7 63.5
drawdown -40.5 -12.5

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | +32.8% | -6.1% to +58.9% | 26 | 49 | +29.1% | 3 |
| FY20E $3.01 (last full year, FY19) (2021-01-08 to 2021-02-19) | 7 | +48.2% | +39.1% to +54.1% | 7 | 7 | +43.9% | 0 |
| FY21E $2.01 (last full year, FY20) (2021-02-25 to 2021-12-31) | 45 | +27.6% | -6.1% to +58.9% | 19 | 42 | +24.3% | 3 |
| latest print Q3 2020 (2021-01-08 to 2021-02-19) | 7 | +48.2% | +39.1% to +54.1% | 7 | 7 | +43.9% | 0 |
| latest print Q4 2020 (2021-02-25 to 2021-04-30) | 10 | +42.6% | +35.6% to +58.9% | 10 | 10 | +39.1% | 0 |
| latest print Q1 2021 (2021-05-06 to 2021-07-30) | 13 | +34.7% | +27.6% to +43.0% | 9 | 13 | +29.5% | 0 |
| latest print Q2 2021 (2021-08-05 to 2021-10-29) | 13 | +21.3% | +8.4% to +25.1% | 0 | 13 | +16.2% | 0 |
| latest print Q3 2021 (2021-11-04 to 2021-12-31) | 9 | +9.2% | -6.1% to +12.1% | 0 | 6 | +6.4% | 3 |
3y (52 dates with one): 0 of 52 cleared, 9 beat SPY; range +1.8% to +44.1%
1y range -0.3 60.7 excess 2y -8.9 52.1
drawdown -31.4 -29.3
    landing {'BULL': 146, 'BASE': 52, 'XBULL': 11}
    drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "DURABLE", "reviewed": "2026-09-22", "risk": 1, "why": "Pure-play regulated wires utility; PJM capaci'}

## 2022-2026 (258 dates): HINDSIGHT, hypotheses only

Labels, never inputs: nothing here may feed `retro/facts/EXC.json`, `retro/build_exc.py`, the engines or a rule. Computed after the
range's build, validation outputs, README section ("EXC 2022-2026") and firewall result were committed and pushed. 154 dates
(2022-01-07 to 2024-12-13) have a two-year horizon; the 104 from 2024-12-20 have none yet.

### What happened, in one paragraph

After the 2022-02-01 distribution of Constellation, the 2022 models were RICH on every date. They anchored on GAAP EPS that still carried
Generation ($2.01, then $1.74), then on the recast's $1.65, against ex-distribution prices. Exelon returned -8.8% over two years (median)
and trailed SPY on all 52 dates, so every RICH call held. From the FY2022 10-K (FY23E $2.08) the class moved to FAIR, then CHEAP from
late 2023. Through 2024, on the adjusted guides, it was CHEAP on every date. The 2024 CHEAP dates returned a median +35% over two years:
25 of 42 BUY-tier dates cleared the 15%/yr hurdle and 13 beat SPY. The 2023 FAIR and CHEAP dates gained +14% to +28% but never beat SPY.

### Observations (hypotheses)

- The order held: RICH (2022, median -8.8%) < FAIR (2023, +14% to +18%) < CHEAP (late 2023 and 2024, +26% to +35%). Test it on the other
  utilities' 2022-2026 ranges before reading anything into it.
- The 2024 CHEAP calls rest on a window that, after the recast, holds prices with Constellation against EPS without Generation (the
  distribution read as a split moves 179 classes). Hindsight cannot tell whether that seam helped or only coincided with a good stretch.
- Absolute returns were fine in 2023, but relative ones were not: none of the 52 dates of 2023 beat SPY, a strong market year for a
  regulated utility.
- The first CHEAP dates (late September 2023) and the switch to the company's adjusted guides (2024-02-22) preceded the strongest stretch,
  2024's Q4 2023 print: all 10 dates cleared the hurdle.

### Tables (2022-2026)

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 52 | -8.8% | -20.6% to +18.2% | 0 | 0 | -12.0% | 52 |
| FY21E $2.01 (last full year, FY20) (2022-01-07 to 2022-02-18) | 7 | -7.6% | -14.7% to -3.1% | 0 | 0 | -2.0% | 7 |
| FY22E $1.74 (last full year, FY21) (2022-02-25 to 2022-06-24) | 18 | -12.8% | -20.6% to -7.0% | 0 | 0 | -17.4% | 18 |
| FY22E $1.65 (last full year, FY21) (2022-07-01 to 2022-12-30) | 27 | -6.1% | -18.8% to +18.2% | 0 | 0 | -13.5% | 27 |
| latest print Q3 2021 (2022-01-07 to 2022-02-18) | 7 | -7.6% | -14.7% to -3.1% | 0 | 0 | -2.0% | 7 |
| latest print Q4 2021 (2022-02-25 to 2022-05-06) | 11 | -13.3% | -19.8% to -8.3% | 0 | 0 | -17.4% | 11 |
| latest print Q1 2022 (2022-05-10 to 2022-07-29) | 12 | -13.6% | -20.6% to -7.0% | 0 | 0 | -16.8% | 12 |
| latest print Q2 2022 (2022-08-04 to 2022-10-28) | 13 | +0.3% | -13.8% to +18.2% | 0 | 0 | -13.9% | 13 |
| latest print Q3 2022 (2022-11-04 to 2022-12-30) | 9 | -0.3% | -6.6% to +10.0% | 0 | 0 | -10.1% | 9 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -3.0% to +43.0%
1y range -18.2 13.1 excess 2y -67.9 -6.4
drawdown -33.1 -23.9

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-02-10) | 6 | +4.7% | -6.7% to +9.9% | 0 | 0 | -10.1% | 6 |
| class FAIR, legacy tier WATCHLIST (2023-02-15 to 2023-07-28) | 24 | +13.9% | +7.4% to +19.0% | 0 | 0 | -4.1% | 2 |
| class FAIR, legacy tier ACCUMULATE (2023-08-03 to 2023-10-20) | 10 | +17.8% | +11.7% to +30.6% | 0 | 0 | +4.2% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2023-09-29 to 2023-10-27) | 3 | +28.1% | +25.3% to +33.1% | 1 | 0 | +11.3% | 1 |
| class CHEAP, legacy tier BUY (2023-11-03 to 2023-12-29) | 9 | +25.9% | +18.5% to +32.4% | 2 | 0 | +11.1% | 2 |
| FY22E $1.65 (last full year, FY21) (2023-01-06 to 2023-02-10) | 6 | +4.7% | -6.7% to +9.9% | 0 | 0 | -10.1% | 6 |
| FY23E $2.08 (last full year, FY22) (2023-02-15 to 2023-12-29) | 46 | +16.9% | +7.4% to +33.1% | 3 | 0 | +1.4% | 5 |
| latest print Q3 2022 (2023-01-06 to 2023-02-10) | 6 | +4.7% | -6.7% to +9.9% | 0 | 0 | -10.1% | 6 |
| latest print Q4 2022 (2023-02-15 to 2023-04-28) | 11 | +13.9% | +7.4% to +18.3% | 0 | 0 | -7.7% | 2 |
| latest print Q1 2023 (2023-05-04 to 2023-07-28) | 13 | +12.9% | +9.9% to +19.0% | 0 | 0 | -0.5% | 0 |
| latest print Q2 2023 (2023-08-03 to 2023-10-27) | 13 | +18.3% | +11.7% to +33.1% | 1 | 0 | +4.8% | 1 |
| latest print Q3 2023 (2023-11-03 to 2023-12-29) | 9 | +25.9% | +18.5% to +32.4% | 2 | 0 | +11.1% | 2 |
3y (50 dates with one): 0 of 52 cleared, 0 beat SPY; range +10.4% to +34.1%
1y range -14.9 10.8 excess 2y -63.6 -14.1
drawdown -23.9 -11.6

## 2024 (50 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-10-25) | 42 | +35.1% | +7.9% to +48.9% | 25 | 13 | +22.4% | 25 |
| class CHEAP, legacy tier ACCUMULATE (2024-10-18 to 2024-12-13) | 8 | +25.7% | +14.1% to +30.1% | 0 | 5 | +17.3% | 5 |
| FY23E $2.08 (last full year, FY22) (2024-01-05 to 2024-02-16) | 7 | +36.6% | +27.6% to +47.8% | 5 | 1 | +26.6% | 5 |
| FY24E $2.45 (the Q4 2023 release's $2.40-2.50) (2024-02-22 to 2024-12-13) | 43 | +30.1% | +7.9% to +48.9% | 20 | 17 | +20.9% | 25 |
| latest print Q3 2023 (2024-01-05 to 2024-02-16) | 7 | +36.6% | +27.6% to +47.8% | 5 | 1 | +26.6% | 5 |
| latest print Q4 2023 (2024-02-22 to 2024-04-26) | 10 | +41.3% | +33.6% to +47.1% | 10 | 8 | +22.7% | 10 |
| latest print Q1 2024 (2024-05-03 to 2024-07-26) | 13 | +36.9% | +19.6% to +48.9% | 10 | 4 | +25.4% | 10 |
| latest print Q2 2024 (2024-08-02 to 2024-10-25) | 13 | +19.0% | +7.9% to +30.2% | 0 | 0 | +14.8% | 0 |
| latest print Q3 2024 (2024-10-31 to 2024-12-13) | 7 | +25.7% | +25.2% to +30.1% | 0 | 5 | +17.3% | 5 |
3y: none yet
1y range 7.6 30.3 excess 2y -29.6 13.0
drawdown -20.1 -11.6

landing {'BULL': 5, 'BASE': 149}
no 2-year horizon yet: 104 ['2024-12-20'] ['2026-12-11']
No 2025 or 2026 date has a two-year horizon yet.
