# WMB 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "WMB"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/WMB.json`, `retro/build_wmb.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/wmb/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`).

## What happened, in one paragraph

The stock fell from $35.59 (2008-01-04) to $9.83 (2009-03-06) and recovered to $21.08 by the end of 2009. Every class of 2008 before
the October 2008 crash lost money over two years; every date of 2009 made 35-223% over two years and beat SPY.

## Observations (hypotheses)

1. **The RICH calls of January-February 2008 held** (7 of 7, -26% to -37% over two years). They rest on FY07E being FY06's recurring
   $0.89 (no guide on the history's basis) against a three-year window: a hindsight-friendly outcome from a short window and a stale
   EPS anchor, not evidence that the window is right.
2. **The CHEAP calls of February-September 2008 failed** (the 18 FY08E $1.44 dates and the 14 FY08E $2.56 dates before the crash: no
   date cleared the hurdle). A peak-commodity-earnings company priced at 11-27x looked cheap against its own short window; the method
   had no way to see that 2008's recurring EPS ($2.23) was a cyclical high: DURABLE (no 10-K uses the word cyclical) is the label behind
   it, and the CB/NEM-style CYCLICAL reading would not have been available from Williams' own words. Hypothesis: for producers and
   processors whose segment profit moves with commodity prices, a P/E window that holds only the up-cycle overstates cheapness.
3. **The CHEAP calls of late 2008 to September 2009 held** (all 36 of 2009, +48% to +223%), including the 27 dates on the June 2008
   'Recurring EPS' range ($2.505) that the company's after-MTM guidance had cut by two thirds. They held for the wrong input: the EPS
   anchor was stale; price simply sat near the trough. The guide-basis rule (last usable range stands) produced the right class at the
   wrong P/E (4-7x).
4. **The RICH calls from 2009-09-11 failed** (16 of 16 cleared the hurdle anyway, +35% to +70%): on the fresh $0.805 range the stock
   sat near the window median while BASE read -35% to -48% revenue growth. Hypothesis: BASE on reported revenue growth for a commodity
   seller at the trough of prices is a lagging, pro-cyclical input.
5. Scenario landings: BEAR 77, BASE 17, BULL 11 of 105.

## Tables

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-02-15) | 7 | -33.6% | -36.8% to -26.1% | 0 | 0 | -48.6% | 7 |
| class CHEAP, legacy tier BUY (2008-02-22 to 2008-12-26) | 45 | -28.8% | -50.9% to +89.2% | 8 | 8 | -37.0% | 8 |
| FY07E $0.89 (last full year, FY06) (2008-01-04 to 2008-02-15) | 7 | -33.6% | -36.8% to -26.1% | 0 | 0 | -48.6% | 7 |
| FY08E $1.44 (last full year, FY07) (2008-02-22 to 2008-06-20) | 18 | -34.3% | -48.6% to -26.2% | 0 | 0 | -48.1% | 0 |
| FY08E $2.56 (the 8-K of 2008-06-25's $2.31-2.81) (2008-06-27 to 2008-12-26) | 27 | -22.5% | -50.9% to +89.2% | 8 | 8 | -19.0% | 8 |
| latest print Q3 2007 (2008-01-04 to 2008-02-15) | 7 | -33.6% | -36.8% to -26.1% | 0 | 0 | -48.6% | 7 |
| latest print Q4 2007 (2008-02-22 to 2008-04-25) | 10 | -29.5% | -37.8% to -26.2% | 0 | 0 | -47.1% | 0 |
| latest print Q1 2008 (2008-05-02 to 2008-08-01) | 14 | -42.7% | -50.9% to -34.3% | 0 | 0 | -47.8% | 0 |
| latest print Q2 2008 (2008-08-08 to 2008-10-31) | 13 | -23.1% | -37.1% to +43.3% | 1 | 1 | -22.9% | 1 |
| latest print Q3 2008 (2008-11-07 to 2008-12-26) | 8 | +73.4% | +19.4% to +89.2% | 7 | 7 | +48.7% | 7 |
3y (52 dates with one): 12 of 52 cleared, 17 beat SPY; range -27.2% to +162.3%
1y range -70.6 58.8 excess 2y -35.8 44.3
drawdown -75.6 -39.7

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-09-04) | 36 | +96.7% | +48.2% to +223.1% | 36 | 36 | +58.2% | 36 |
| class RICH, legacy tier BUY (2009-09-11 to 2009-12-31) | 16 | +59.0% | +34.6% to +69.6% | 16 | 16 | +43.1% | 0 |
| class FAIR, legacy tier BUY (2009-10-30 to 2009-10-30) | 1 | +71.7% | +71.7% to +71.7% | 1 | 1 | +47.6% | 0 |
| FY08E $2.56 (the 8-K of 2008-06-25's $2.31-2.81) (2009-01-02 to 2009-02-13) | 7 | +81.7% | +63.2% to +99.3% | 7 | 7 | +42.2% | 7 |
| FY09E $2.505 (the 8-K of 2008-06-25's $2.08-2.93) (2009-02-20 to 2009-08-21) | 27 | +107.3% | +48.2% to +223.1% | 27 | 27 | +62.7% | 27 |
| FY09E $2.18 (last full year, FY08) (2009-08-28 to 2009-09-04) | 2 | +61.6% | +56.8% to +61.6% | 2 | 2 | +59.6% | 2 |
| FY09E $0.805 (the 8-K of 2009-09-10's $0.73-0.88) (2009-09-11 to 2009-12-31) | 17 | +59.0% | +34.6% to +71.7% | 17 | 17 | +43.1% | 0 |
| latest print Q3 2008 (2009-01-02 to 2009-02-13) | 7 | +81.7% | +63.2% to +99.3% | 7 | 7 | +42.2% | 7 |
| latest print Q4 2008 (2009-02-20 to 2009-04-24) | 10 | +170.0% | +129.0% to +223.1% | 10 | 10 | +91.9% | 10 |
| latest print Q1 2009 (2009-05-01 to 2009-07-31) | 14 | +96.7% | +75.4% to +136.1% | 14 | 14 | +57.9% | 14 |
| latest print Q2 2009 (2009-08-07 to 2009-10-23) | 12 | +53.3% | +34.6% to +70.6% | 12 | 12 | +53.1% | 5 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +62.6% | +54.3% to +71.7% | 10 | 10 | +42.6% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +97.9% to +288.2%
1y range 2.7 139.8 excess 2y 15.5 124.5
drawdown -39.7 -27.9
landing {'BEAR': 77, 'BASE': 17, 'BULL': 11}

## 2010-2013 (209 dates): HINDSIGHT, hypotheses only

Computed after the 2010-2013 build, validation outputs, README section ("WMB 2010-2013") and firewall result were committed and
pushed. Nothing here may feed the fact sheet, the builder or a rule. Returns are `retro_tool outcome`'s: Yahoo's adjusted series, so a
holder through the WPX Energy spin-off (2011-12-31) keeps the WPX shares' value in the return.

### What happened, in one paragraph

Williams rose from about $21 in early 2010 to the high $40s and $50s by 2014-2015, and every 2010-2012 date but one cleared its
two-year hurdle: the stock outran the S&P 500 by +29pp on average over two years (209 dates). The method called 108 of the dates RICH,
almost all of them on low current-year EPS anchors (FY09's B3a $0.76 in 2011, the 2013 guides of $0.73-0.95), and the stock rose anyway
(+48% over two years on the RICH dates, +18pp over SPY). CHEAP was right on 57 of 58 dates (+84%, +50pp); FAIR on 43 dates returned +72%.
Only the last ten dates (FY13E $0.825, November-December 2013) saw a flat two years (-0.5%, -19pp), and the deepest drawdown within two
years of a date was -64.6% (2013-12-20 to 2013-12-31, into the late-2015 collapse; 14 dates, all from late 2013, saw more than
-40%).

### Observations (hypotheses)

- **The ordering held, the level did not.** CHEAP > FAIR > RICH by return (+84%, +72%, +48%) and BUY > ACCUMULATE/WATCHLIST > AVOID, but
  RICH dates still cleared the hurdle on 93 of 108: in a rerating from a commodity producer to an infrastructure company the price ran
  ahead of every EPS anchor. A hypothesis, not a rule: a ten-year window holding 2005-2009 multiples priced the new business against the
  old one.
- **The low anchors carried the RICH calls.** FY2011E at FY09's B3a $0.76 (38 dates, 1 hit) and the 2013 guides (46 dates, 10 hits) are
  where the misses sit; the README's sensitivity already flags both (the Arkoma basis reading, 24 classes; FY2010 excluded, 24). Whether
  the basis rule should survive a small divestiture is a question for the owner, not something these outcomes may decide.
- **The September 2010 range** (FY10E $1.13, 22 dates, 6 hits) turned CHEAP to FAIR and RICH just before the best two years of the
  sample (+90%).
- **The late-2013 RICH calls** (FY13E $0.825) are the only ones the two-year returns bear out, and only at that horizon.

### Tables

### By class

| cls | dates | 2y total return, mean | 2y excess vs SPY, mean | cleared the 2y hurdle | to the m12-m24 average price, mean | call checks hit |
|---|---|---|---|---|---|---|
| RICH | 108 | +48.3% | +17.8pp | 93 | +38.7% | 10/108 |
| CHEAP | 58 | +83.6% | +49.6pp | 57 | +46.8% | 57/58 |
| FAIR | 43 | +72.3% | +30.7pp | 42 | +48.4% | 10/43 |

### By legacy tier

| tier | dates | 2y total return, mean | 2y excess vs SPY, mean | cleared the 2y hurdle | to the m12-m24 average price, mean | call checks hit |
|---|---|---|---|---|---|---|
| BUY | 50 | +86.0% | +52.4pp | 50 | +49.9% | 44/50 |
| ACCUMULATE | 13 | +70.6% | +39.9pp | 12 | +33.0% | 12/13 |
| WATCHLIST | 40 | +71.6% | +30.6pp | 39 | +46.9% | 10/40 |
| AVOID | 106 | +48.1% | +16.6pp | 91 | +39.4% | 11/106 |

### By current-FY EPS

| anchor | dates | 2y total return, mean | 2y excess vs SPY, mean | cleared the 2y hurdle | to the m12-m24 average price, mean | call checks hit |
|---|---|---|---|---|---|---|
| FY2009E $0.805 | 6 | +69.7% | +45.5pp | 6 | +38.6% | 0/6 |
| FY2010E $1.37 | 11 | +69.7% | +46.5pp | 11 | +34.0% | 11/11 |
| FY2010E $1.295 | 19 | +102.0% | +72.5pp | 19 | +69.5% | 19/19 |
| FY2010E $1.13 | 22 | +90.3% | +68.0pp | 22 | +63.6% | 6/22 |
| FY2011E $1.24 | 15 | +52.2% | +29.5pp | 15 | +30.7% | 0/15 |
| FY2011E $0.76 | 38 | +57.9% | +14.7pp | 38 | +43.5% | 1/38 |
| FY2012E $1.375 | 4 | +48.2% | +8.8pp | 4 | +21.6% | 4/4 |
| FY2012E $1.35 | 5 | +38.8% | +0.9pp | 5 | +17.7% | 5/5 |
| FY2012E $1.4 | 13 | +75.7% | +27.1pp | 12 | +26.9% | 12/13 |
| FY2012E $1.15 | 30 | +64.5% | +19.8pp | 29 | +38.7% | 9/30 |
| FY2013E $0.95 | 11 | +46.3% | +7.7pp | 11 | +38.8% | 0/11 |
| FY2013E $0.73 | 12 | +65.0% | +32.5pp | 12 | +50.1% | 0/12 |
| FY2013E $0.75 | 13 | +38.1% | +14.9pp | 8 | +39.7% | 1/13 |
| FY2013E $0.825 | 10 | -0.5% | -19.2pp | 0 | +31.1% | 9/10 |

### By year

| year | dates | 2y total return, mean | 2y excess vs SPY, mean | cleared the 2y hurdle | to the m12-m24 average price, mean | call checks hit |
|---|---|---|---|---|---|---|
| 2010 | 52 | +90.3% | +64.6pp | 52 | +58.5% | 36/52 |
| 2011 | 52 | +59.0% | +24.3pp | 52 | +42.8% | 0/52 |
| 2012 | 52 | +64.8% | +20.1pp | 51 | +30.2% | 26/52 |
| 2013 | 53 | +38.6% | +8.5pp | 37 | +40.5% | 15/53 |

All 209: 2y mean +63.1% excess +29.3pp hits 77 3y mean +72.5% worst drawdown -64.6.

## 2014-2017 (209 dates): HINDSIGHT, hypotheses only

Computed after the 2014-2017 build, validation outputs, README section ("WMB 2014-2017") and firewall result were committed and
pushed. Nothing here may feed the fact sheet, the builder or a rule. Returns are `retro_tool outcome`'s (Yahoo's adjusted series,
dividends in). The tables come from `retro/generators/wmb/findings_tables.py 2014,2015,2016,2017`.

### What happened, in one paragraph

Williams ran from about $38 to $59 in 2014 on the Access Midstream purchase, then fell to $13.47 by February 2016 (the commodity
collapse, the Energy Transfer merger and its unwinding, the 2016 dividend cut), more than doubled by late 2016 and spent 2017 near $28-32.
Over two years the 2014 and 2015 dates lost money on every date but a few in December 2015 (no 2014 date cleared the hurdle or beat
SPY; median -44.8% on the RICH dates), the 2016 dates made money (median +26% on RICH, +89-91% on the six CHEAP dates of January-February
2016 and the six FAIR dates of February-April 2016), and the 2017 dates went nowhere (median -0.4%, none cleared the hurdle). By class
over the batch: RICH 155 dates, median two-year return -12.2% (-36.1pp against SPY), the call held on 143; CHEAP 31 dates, median
-18.7% (-46.1pp), held on 8; FAIR 23 dates, median -22.0%, cleared the hurdle on 6. The deepest drawdown within two years of a date was
-81.7% (2014-2015 dates into February 2016).

### Observations (hypotheses)

- **The ordering inverted, the level held for RICH.** RICH was the best class by return (-12.2% median) and CHEAP the worst but one
  (-18.7%), the reverse of 2010-2013: the RICH calls of 2014, 2016 and 2017 mostly sat before falls or flat years, while most CHEAP calls
  (February-April 2015 and September-December 2015) came on the way down.
- **The stale 2015 range carried the 2015 CHEAP calls.** FY15E $1.50 (the Q1 2014 range, standing because later guidance tables dropped
  the EPS row without withdrawing it) anchored all 46 dates of 2015 from the Q4 2014 print; the year's adjusted EPS was $0.54. Of its 30
  CHEAP dates only the last few (December 2015 to February 2016, at 9-17x) paid. The README already flags the reading (45 classes); whether
  a guidance table that silently drops a measure should end the range is a question for the owner, not something these outcomes may
  decide.
- **The bottom was called CHEAP and BUY** (2016-01-08 to 2016-02-12, six dates, +75% to +140% over two years), still on the stale $1.50;
  on the last full year's $0.54 the same prices would have read 25-38x, FAIR or RICH (the no-guide sensitivity moves 24 dates CHEAP to RICH).
- **After the anchor fell to FY15's $0.54 the method stayed RICH** through 2016-2017 at 28-60x, as the window's median rose to 36-42x;
  the stock doubled in 2016 and then stalled. A ten-year window holding 2006-2009 and 2015-2016's low earnings sets a high median that
  the RICH calls still exceeded.
### 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-12-05) | 49 | -44.8% | -57.5% to -20.8% | 0 | 0 | -45.0% | 49 |
| class FAIR, legacy tier WATCHLIST (2014-12-12 to 2014-12-26) | 3 | -21.8% | -24.2% to -20.3% | 0 | 0 | -48.6% | 0 |
| FY13E $0.825 (the Q3 2013 release's $0.80-0.85) (2014-01-03 to 2014-02-14) | 7 | -41.4% | -56.2% to -20.8% | 0 | 0 | +13.7% | 7 |
| FY14E $1.1 (the Q4 2013 release's $1.00-1.20) (2014-02-21 to 2014-04-25) | 10 | -46.9% | -52.6% to -42.5% | 0 | 0 | -4.7% | 10 |
| FY14E $1.1 (the Q1 2014 release's $1.00-1.20) (2014-05-02 to 2014-12-26) | 35 | -43.3% | -57.5% to -20.3% | 0 | 0 | -51.3% | 32 |
| latest print Q3 2013 (2014-01-03 to 2014-02-14) | 7 | -41.4% | -56.2% to -20.8% | 0 | 0 | +13.7% | 7 |
| latest print Q4 2013 (2014-02-21 to 2014-04-25) | 10 | -46.9% | -52.6% to -42.5% | 0 | 0 | -4.7% | 10 |
| latest print Q1 2014 (2014-05-02 to 2014-07-25) | 13 | -46.0% | -57.5% to -41.3% | 0 | 0 | -31.7% | 13 |
| latest print Q2 2014 (2014-08-01 to 2014-10-24) | 13 | -38.9% | -50.7% to -30.1% | 0 | 0 | -55.0% | 13 |
| latest print Q3 2014 (2014-10-31 to 2014-12-26) | 9 | -34.8% | -39.1% to -20.3% | 0 | 0 | -55.1% | 6 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -41.1% to -1.3%
1y range -47.8 32.6 excess 2y -68.9 -34.3
drawdown -81.7 -64.6

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2015-01-02 to 2015-11-06) | 12 | -25.4% | -34.4% to -15.1% | 0 | 0 | -39.3% | 0 |
| class CHEAP, legacy tier WATCHLIST (2015-01-16 to 2015-11-20) | 4 | -20.6% | -24.1% to -17.1% | 0 | 0 | -30.6% | 0 |
| class RICH, legacy tier AVOID (2015-02-13 to 2015-07-24) | 14 | -33.1% | -43.0% to -29.7% | 0 | 0 | -46.4% | 14 |
| class CHEAP, legacy tier ACCUMULATE (2015-02-20 to 2015-12-04) | 14 | -21.6% | -35.6% to +3.7% | 0 | 0 | -29.5% | 0 |
| class CHEAP, legacy tier BUY (2015-03-06 to 2015-12-31) | 7 | +20.3% | -32.5% to +53.3% | 2 | 1 | +12.0% | 2 |
| class FAIR, legacy tier AVOID (2015-07-31 to 2015-08-14) | 2 | -32.3% | -35.5% to -32.3% | 0 | 0 | -43.1% | 0 |
| FY14E $1.1 (the Q1 2014 release's $1.00-1.20) (2015-01-02 to 2015-02-13) | 7 | -25.4% | -32.9% to -15.1% | 0 | 0 | -44.6% | 1 |
| FY15E $1.5 (the Q1 2014 release's $1.35-1.65) (2015-02-20 to 2015-12-31) | 46 | -32.2% | -43.0% to +53.3% | 2 | 1 | -40.9% | 15 |
| latest print Q3 2014 (2015-01-02 to 2015-02-13) | 7 | -25.4% | -32.9% to -15.1% | 0 | 0 | -44.6% | 1 |
| latest print Q4 2014 (2015-02-20 to 2015-04-24) | 10 | -33.5% | -35.6% to -28.9% | 0 | 0 | -47.5% | 0 |
| latest print Q1 2015 (2015-05-01 to 2015-07-24) | 13 | -34.4% | -43.0% to -29.7% | 0 | 0 | -46.4% | 13 |
| latest print Q2 2015 (2015-07-31 to 2015-10-23) | 13 | -25.4% | -35.5% to -18.2% | 0 | 0 | -35.3% | 0 |
| latest print Q3 2015 (2015-10-30 to 2015-12-31) | 10 | +3.7% | -19.5% to +53.3% | 2 | 1 | -4.7% | 2 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -45.2% to +23.8%
1y range -67.8 50.8 excess 2y -63.3 14.5
drawdown -81.7 -57.6

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2016-01-08 to 2016-02-12) | 6 | +89.0% | +74.6% to +139.8% | 6 | 6 | +74.3% | 6 |
| class FAIR, legacy tier WATCHLIST (2016-02-19 to 2016-04-08) | 6 | +91.0% | +66.0% to +105.0% | 6 | 6 | +91.4% | 0 |
| class RICH, legacy tier AVOID (2016-03-04 to 2016-12-30) | 40 | +26.3% | -22.9% to +64.1% | 12 | 12 | +9.1% | 28 |
| FY15E $1.5 (the Q1 2014 release's $1.35-1.65) (2016-01-08 to 2016-02-12) | 6 | +89.0% | +74.6% to +139.8% | 6 | 6 | +74.3% | 6 |
| FY16E $0.54 (last full year, FY15) (2016-02-19 to 2016-12-30) | 46 | +28.5% | -22.9% to +105.0% | 18 | 18 | +19.3% | 28 |
| latest print Q3 2015 (2016-01-08 to 2016-02-12) | 6 | +89.0% | +74.6% to +139.8% | 6 | 6 | +74.3% | 6 |
| latest print Q4 2015 (2016-02-19 to 2016-04-29) | 11 | +66.0% | +43.8% to +105.0% | 11 | 11 | +82.2% | 0 |
| latest print Q1 2016 (2016-05-06 to 2016-07-29) | 13 | +37.2% | +26.3% to +53.6% | 7 | 7 | +31.3% | 6 |
| latest print Q2 2016 (2016-08-03 to 2016-10-28) | 13 | +2.5% | -9.9% to +30.2% | 0 | 0 | -4.0% | 13 |
| latest print Q3 2016 (2016-11-01 to 2016-12-30) | 9 | -10.4% | -22.9% to -1.4% | 0 | 0 | -7.7% | 9 |
3y (52 dates with one): 20 of 52 cleared, 22 beat SPY; range -14.2% to +129.9%
1y range -5.9 123.6 excess 2y -42.6 92.6
drawdown -45.3 -18.4

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | -0.4% | -19.5% to +8.4% | 0 | 0 | -10.2% | 52 |
| FY16E $0.54 (last full year, FY15) (2017-01-06 to 2017-02-10) | 6 | +2.7% | -19.5% to +3.8% | 0 | 0 | -5.5% | 6 |
| FY17E $0.6 (last full year, FY16) (2017-02-17 to 2017-12-29) | 46 | -3.7% | -13.9% to +8.4% | 0 | 0 | -10.3% | 46 |
| latest print Q3 2016 (2017-01-06 to 2017-02-10) | 6 | +2.7% | -19.5% to +3.8% | 0 | 0 | -5.5% | 6 |
| latest print Q4 2016 (2017-02-17 to 2017-04-28) | 11 | +5.1% | +1.1% to +8.4% | 0 | 0 | -9.4% | 11 |
| latest print Q1 2017 (2017-05-05 to 2017-07-28) | 13 | +0.4% | -12.9% to +5.8% | 0 | 0 | -10.3% | 13 |
| latest print Q2 2017 (2017-08-04 to 2017-10-27) | 13 | -10.6% | -13.3% to -8.3% | 0 | 0 | -11.9% | 13 |
| latest print Q3 2017 (2017-11-03 to 2017-12-29) | 9 | -12.8% | -13.9% to -7.7% | 0 | 0 | -10.3% | 9 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -42.9% to -1.0%
1y range -25.1 20.5 excess 2y -39.4 -15.3
drawdown -38.0 -38.0

## 2018-2021 (209 dates): HINDSIGHT, hypotheses only

Computed after the 2018-2021 build, validation outputs, README section ("WMB 2018-2021") and firewall result were committed and
pushed. Nothing here may feed the fact sheet, the builder or a rule. Returns are `retro_tool outcome`'s (Yahoo's adjusted series,
dividends in). The tables come from `retro/generators/wmb/findings_tables.py 2018,2019,2020,2021`.

### What happened, in one paragraph

Williams fell from about $32-33 in January 2018 to $21.48 at the end of 2018, traded at $21-29 through 2019 (the Williams Partners
merger closed in August 2018), collapsed to $11.53 on 2020-03-20 in the COVID-19 sell-off and recovered to $20-26 by the end of 2020 and
$26-29 in 2021. Over two years the 2018 dates lost money (median -18.2% on the 43 RICH dates; none cleared the hurdle or beat SPY), the
2019 dates made a little (median +13.4% on the CHEAP dates, none beat SPY), and the 2020-2021 dates made a lot (median +80.1% for
2020's and +41.8% for 2021's, all CHEAP). By class over the batch: RICH 43 dates, median two-year return -18.2% (-38.8pp against SPY),
the call held on all 43; CHEAP 161 dates, median +41.1% (+33.9pp), held on 113, cleared the hurdle on 103; FAIR 5 dates, median -7.1%,
none cleared it. The deepest drawdown within two years of a date was -70.9% (spring 2018 dates into March 2020).

### Observations (hypotheses)

- **The ordering held this time.** RICH (2018, on FY17's $0.63 at 39-55x against a 42-44x median) was the worst class and the call held
  on every date; CHEAP was the best, but in two halves: the 56 CHEAP dates of November 2018 to December 2019 returned a median +9.4%
  over two years (-41.0pp against SPY, 9 cleared the hurdle), because their two-year windows ran into March 2020; the 105 CHEAP dates of
  2020-2021 returned a median +58.8% (+47.0pp; 94 cleared the hurdle, 102 beat SPY).
- **The class did not separate the bad CHEAP year from the good one.** The 2019 CHEAP calls (FY19E $0.89-0.95 at 22-33x against a
  35-41x median) and the 2020 ones (FY20E $1.075 at 11-21x against 35x) read the same class and tier; what differed was the price
  level against the anchor and an exogenous shock inside the 2019 dates' horizon. Two years is a short horizon for a pipeline name
  whose earnings barely moved ($0.63, $0.79, $0.99, $1.10 adjusted).
- **The measure call sits on the dates that paid.** GAAP EPS throughout (FY2018 a GAAP loss, FY2020 $0.17, no guide) moves 122
  classes over 2018-02-16 to 2021-12-31, CHEAP to RICH on 50 of them; the adjusted reading's 2020-2021 CHEAP calls were the batch's
  best. The README already flags the measure as the largest call; outcomes may not decide it.
- **The stable ten-year median (35x from 2020) looks high for a company whose adjusted EPS doubled from 2015 to 2020.** It holds the
  2010s' prices against that decade's adjusted EPS of $0.54-1.23; the CHEAP calls of 2020-2021 sat 40-70% below it. A five-year window moves 41 classes, all in 2018-2019.

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-10-26) | 43 | -18.2% | -45.0% to -7.4% | 0 | 0 | -20.5% | 43 |
| class FAIR, legacy tier WATCHLIST (2018-11-02 to 2018-11-02) | 1 | -14.7% | -14.7% to -14.7% | 0 | 0 | -21.9% | 0 |
| class CHEAP, legacy tier WATCHLIST (2018-11-09 to 2018-12-07) | 5 | -5.1% | -11.5% to +0.7% | 0 | 0 | -21.0% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2018-12-14 to 2018-12-28) | 3 | +8.3% | +5.0% to +9.4% | 0 | 0 | -9.4% | 0 |
| FY17E $0.6 (last full year, FY16) (2018-01-05 to 2018-02-09) | 6 | -18.5% | -23.2% to -16.3% | 0 | 0 | -20.7% | 6 |
| FY18E $0.63 (last full year, FY17) (2018-02-16 to 2018-12-28) | 46 | -16.4% | -45.0% to +9.4% | 0 | 0 | -19.2% | 37 |
| latest print Q3 2017 (2018-01-05 to 2018-02-09) | 6 | -18.5% | -23.2% to -16.3% | 0 | 0 | -20.7% | 6 |
| latest print Q4 2017 (2018-02-16 to 2018-04-27) | 11 | -20.3% | -45.0% to -15.1% | 0 | 0 | -9.3% | 11 |
| latest print Q1 2018 (2018-05-04 to 2018-07-27) | 13 | -18.5% | -25.0% to -7.4% | 0 | 0 | -19.3% | 13 |
| latest print Q2 2018 (2018-08-03 to 2018-10-26) | 13 | -16.8% | -27.0% to -8.5% | 0 | 0 | -27.0% | 13 |
| latest print Q3 2018 (2018-11-02 to 2018-12-28) | 9 | -0.8% | -14.7% to +9.4% | 0 | 0 | -19.2% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -22.4% to +43.9%
1y range -23.3 25.1 excess 2y -48.2 -25.7
drawdown -70.9 -35.3

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2019-01-04 to 2019-01-04) | 1 | -1.4% | -1.4% to -1.4% | 0 | 0 | -16.7% | 0 |
| class CHEAP, legacy tier WATCHLIST (2019-01-11 to 2019-01-11) | 1 | -1.6% | -1.6% to -1.6% | 0 | 0 | -21.8% | 0 |
| class FAIR, legacy tier WATCHLIST (2019-01-18 to 2019-02-08) | 4 | -4.7% | -11.0% to -3.0% | 0 | 0 | -26.7% | 0 |
| class CHEAP, legacy tier BUY (2019-02-15 to 2019-12-27) | 46 | +13.4% | -8.2% to +43.5% | 9 | 0 | -9.8% | 9 |
| FY18E $0.63 (last full year, FY17) (2019-01-04 to 2019-02-08) | 6 | -3.0% | -11.0% to -1.4% | 0 | 0 | -26.0% | 0 |
| FY19E $0.89 (the Q4 2018 analyst package's $0.77-1.01) (2019-02-15 to 2019-04-26) | 11 | -4.8% | -8.2% to -0.3% | 0 | 0 | -28.3% | 0 |
| FY19E $0.95 (the Q1 2019 release's $0.83-1.07) (2019-05-03 to 2019-07-26) | 13 | +7.9% | +1.2% to +14.5% | 0 | 0 | -21.0% | 0 |
| FY19E $0.95 (the Q2 2019 release's $0.83-1.07) (2019-08-02 to 2019-10-25) | 13 | +19.4% | +12.4% to +41.9% | 3 | 0 | -2.3% | 3 |
| FY19E $0.95 (the Q3 2019 release's $0.83-1.07) (2019-11-01 to 2019-12-27) | 9 | +36.4% | +20.1% to +43.5% | 6 | 0 | +9.4% | 6 |
| latest print Q3 2018 (2019-01-04 to 2019-02-08) | 6 | -3.0% | -11.0% to -1.4% | 0 | 0 | -26.0% | 0 |
| latest print Q4 2018 (2019-02-15 to 2019-04-26) | 11 | -4.8% | -8.2% to -0.3% | 0 | 0 | -28.3% | 0 |
| latest print Q1 2019 (2019-05-03 to 2019-07-26) | 13 | +7.9% | +1.2% to +14.5% | 0 | 0 | -21.0% | 0 |
| latest print Q2 2019 (2019-08-02 to 2019-10-25) | 13 | +19.4% | +12.4% to +41.9% | 3 | 0 | -2.3% | 3 |
| latest print Q3 2019 (2019-11-01 to 2019-12-27) | 9 | +36.4% | +20.1% to +43.5% | 6 | 0 | +9.4% | 6 |
3y (52 dates with one): 20 of 52 cleared, 27 beat SPY; range +23.5% to +75.9%
1y range -54.1 7.5 excess 2y -56.0 -11.2
drawdown -68.5 -61.5

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2020-01-03 to 2020-12-31) | 53 | +80.1% | +26.1% to +201.2% | 52 | 50 | +52.4% | 52 |
| FY19E $0.95 (the Q3 2019 release's $0.83-1.07) (2020-01-03 to 2020-02-14) | 7 | +42.0% | +26.1% to +61.2% | 6 | 4 | +15.8% | 6 |
| FY20E $1.075 (the Q4 2019 release's $0.95-1.20) (2020-02-21 to 2020-05-01) | 11 | +114.5% | +52.7% to +201.2% | 11 | 11 | +53.0% | 11 |
| FY20E $1.075 (the Q1 2020 release's $0.95-1.20) (2020-05-06 to 2020-07-31) | 13 | +92.9% | +71.9% to +114.6% | 13 | 13 | +52.4% | 13 |
| FY20E $1.075 (the Q2 2020 release's $0.95-1.20) (2020-08-05 to 2020-10-30) | 13 | +70.5% | +62.5% to +87.5% | 13 | 13 | +53.2% | 13 |
| FY20E $1.075 (the Q3 2020 release's $0.95-1.20) (2020-11-04 to 2020-12-31) | 9 | +76.8% | +63.8% to +93.1% | 9 | 9 | +56.3% | 9 |
| latest print Q3 2019 (2020-01-03 to 2020-02-14) | 7 | +42.0% | +26.1% to +61.2% | 6 | 4 | +15.8% | 6 |
| latest print Q4 2019 (2020-02-21 to 2020-05-01) | 11 | +114.5% | +52.7% to +201.2% | 11 | 11 | +53.0% | 11 |
| latest print Q1 2020 (2020-05-06 to 2020-07-31) | 13 | +92.9% | +71.9% to +114.6% | 13 | 13 | +52.4% | 13 |
| latest print Q2 2020 (2020-08-05 to 2020-10-30) | 13 | +70.5% | +62.5% to +87.5% | 13 | 13 | +53.2% | 13 |
| latest print Q3 2020 (2020-11-04 to 2020-12-31) | 9 | +76.8% | +63.8% to +93.1% | 9 | 9 | +56.3% | 9 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +57.2% to +193.8%
1y range -8.2 113.0 excess 2y -25.6 101.9
drawdown -61.5 -18.3

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2021-01-08 to 2021-12-31) | 52 | +41.8% | +20.2% to +68.5% | 42 | 52 | +25.9% | 52 |
| FY20E $1.075 (the Q3 2020 release's $0.95-1.20) (2021-01-08 to 2021-02-19) | 7 | +60.7% | +52.8% to +68.5% | 7 | 7 | +48.7% | 7 |
| FY21E $1.11 (the Q4 2020 release's $0.99-1.23) (2021-02-24 to 2021-04-30) | 10 | +39.9% | +30.8% to +44.4% | 9 | 10 | +37.3% | 10 |
| FY21E $1.17 (the Q1 2021 release's $1.09-1.25) (2021-05-05 to 2021-07-30) | 13 | +30.3% | +20.2% to +49.6% | 6 | 13 | +20.9% | 13 |
| FY21E $1.17 (the Q2 2021 release's $1.09-1.25) (2021-08-04 to 2021-10-29) | 13 | +49.5% | +30.8% to +58.8% | 11 | 13 | +25.6% | 13 |
| FY21E $1.26 (the Q3 2021 release's $1.24-1.28) (2021-11-03 to 2021-12-31) | 9 | +46.4% | +33.8% to +50.3% | 9 | 9 | +19.5% | 9 |
| latest print Q3 2020 (2021-01-08 to 2021-02-19) | 7 | +60.7% | +52.8% to +68.5% | 7 | 7 | +48.7% | 7 |
| latest print Q4 2020 (2021-02-24 to 2021-04-30) | 10 | +39.9% | +30.8% to +44.4% | 9 | 10 | +37.3% | 10 |
| latest print Q1 2021 (2021-05-05 to 2021-07-30) | 13 | +30.3% | +20.2% to +49.6% | 6 | 13 | +20.9% | 13 |
| latest print Q2 2021 (2021-08-04 to 2021-10-29) | 13 | +49.5% | +30.8% to +58.8% | 11 | 13 | +25.6% | 13 |
| latest print Q3 2021 (2021-11-03 to 2021-12-31) | 9 | +46.4% | +33.8% to +50.3% | 9 | 9 | +19.5% | 9 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +66.4% to +133.1%
1y range 5.2 57.4 excess 2y 16.1 63.6
drawdown -25.2 -24.9

## 2022-2026 (256 dates): HINDSIGHT, hypotheses only

Computed after the 2022-2026 build, validation outputs, README section ("WMB 2022-2026") and firewall result were committed and
pushed. Nothing here may feed the fact sheet, the builder or a rule. Returns are `retro_tool outcome`'s (Yahoo's adjusted series,
dividends in). The tables come from `retro/generators/wmb/findings_tables.py 2022,2023,2024,2025,2026`. **Only 152 of the 256 dates
(2022-01-07 to 2024-11-29) have a two-year horizon**; 52 more (2024-12-06 to 2025-11-28) have one year, and the 52 dates from
2025-12-05 have less. The earlier sections of this file were opened only after every 2022-2026 outcome was computed (to copy the format).

### What happened, in one paragraph

Williams traded at $28-38 in 2022-2023, rose from $34 to $60 in 2024 and reached $54-78 in 2025-2026 (as traded, the closes the models
use), while adjusted EPS rose from $1.36 (2021) to $2.10 (2025) and the company added power generation projects for data center
customers. Over two years the 2022 dates returned a median +40.1% (30 of 52 cleared the 15%/yr hurdle, 38 beat SPY), the 2023 dates a
median +90.3% (all 52 cleared it and beat SPY) and the 2024 dates with a horizon +93.6% (CHEAP), +67.7% and +44.3% (FAIR), +21.6%
(RICH). By class over the 152 dates with a two-year horizon: CHEAP 137, median +81.6% (+32.2pp against SPY), cleared the hurdle on
115, held on 127; FAIR 11, median +62.3%, cleared on all 11 but the call held on 3; RICH 4 (November 2024), median +21.6% (-2.0pp),
none cleared, the call held on all 4. The deepest drawdown within two years of a date was -25.2% (2022 dates).

### Observations (hypotheses)

- **CHEAP was right, and the P/E gap was large.** 110 straight CHEAP dates (2022-01 to 2024-02) sat at 16-25x the current-year guide
  against a 28-35x ten-year median; their two-year returns were +14% to +126%. The ten-year median still held the 2012-2016 prices on
  much lower adjusted EPS, so "cheap against its own history" partly reflected rising earnings rather than a low multiple.
- **FAIR and RICH from late 2024 were early, not wrong on direction for one year.** The 11 FAIR dates of August-November 2024 still
  returned +44% to +77% over two years (the FAIR call held on 3); the 4 RICH dates of November 2024 returned +15% to +29% and missed the
  hurdle, so the RICH call held. On the 52 dates with only a one-year horizon (December 2024 to November 2025), RICH returned a median
  +23.2% (4 of 11 beat SPY) and FAIR +26.5% (27 of 38): a re-rating the frozen window did not anticipate, consistent with the market
  pricing a power and data center growth story the method reads as text only.
- **The window call matters most.** A five-year window moves 151 classes (README), CHEAP to RICH on 44: on these outcomes the
  ten-year window's CHEAP calls of 2022-2023 were the better ones, but one batch cannot settle the window length.
- **The adjusted measure again sat on the dates that paid.** GAAP throughout moves 94 classes, mostly FAIR to RICH from 2024; the
  adjusted reading's earlier CHEAP calls were the batch's best. The README flags it; outcomes may not decide it.
- **Today's profile drift** (`profile_drift`): the 2026 live profile reads Williams with risk 1 and an AI and power demand note, the
  point-in-time profile risk 2 with no theme; GENAI stayed out of scope by its registered scope (substitution), which has no slot for an
  AI beneficiary. Whether the registry needs a beneficiary encoding is the owner's call.

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-12-30) | 52 | +40.1% | +14.4% to +85.9% | 30 | 38 | +13.7% | 42 |
| FY21E $1.26 (the Q3 2021 release's $1.24-1.28) (2022-01-07 to 2022-02-18) | 7 | +29.4% | +22.2% to +39.4% | 1 | 7 | +11.1% | 7 |
| FY22E $1.415 (the Q4 2021 release's $1.29-1.54) (2022-02-23 to 2022-04-29) | 10 | +24.7% | +17.2% to +29.6% | 0 | 6 | -0.3% | 6 |
| FY22E $1.555 (the Q1 2022 release's $1.47-1.64) (2022-05-04 to 2022-07-29) | 13 | +36.5% | +14.4% to +55.4% | 7 | 5 | +8.4% | 7 |
| FY22E $1.675 (the Q2 2022 release's $1.59-1.76) (2022-08-03 to 2022-10-28) | 13 | +54.9% | +37.3% to +85.9% | 13 | 11 | +20.7% | 13 |
| FY22E $1.675 (the Q3 2022 release's $1.59-1.76) (2022-11-02 to 2022-12-30) | 9 | +77.6% | +67.1% to +84.1% | 9 | 9 | +23.3% | 9 |
| latest print Q3 2021 (2022-01-07 to 2022-02-18) | 7 | +29.4% | +22.2% to +39.4% | 1 | 7 | +11.1% | 7 |
| latest print Q4 2021 (2022-02-23 to 2022-04-29) | 10 | +24.7% | +17.2% to +29.6% | 0 | 6 | -0.3% | 6 |
| latest print Q1 2022 (2022-05-04 to 2022-07-29) | 13 | +36.5% | +14.4% to +55.4% | 7 | 5 | +8.4% | 7 |
| latest print Q2 2022 (2022-08-03 to 2022-10-28) | 13 | +54.9% | +37.3% to +85.9% | 13 | 11 | +20.7% | 13 |
| latest print Q3 2022 (2022-11-02 to 2022-12-30) | 9 | +77.6% | +67.1% to +84.1% | 9 | 9 | +23.3% | 9 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +73.7% to +140.9%
1y range -18.7 25.7 excess 2y -14.1 36.2
drawdown -25.2 -14.1

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-29) | 52 | +90.3% | +73.5% to +125.6% | 52 | 52 | +64.5% | 52 |
| FY22E $1.675 (the Q3 2022 release's $1.59-1.76) (2023-01-06 to 2023-02-17) | 7 | +86.7% | +82.0% to +99.7% | 7 | 7 | +41.6% | 7 |
| FY23E $1.795 (the Q4 2022 release's $1.67-1.92) (2023-02-22 to 2023-04-28) | 10 | +101.1% | +96.7% to +125.6% | 10 | 10 | +65.4% | 10 |
| FY23E $1.795 (the Q1 2023 release's $1.67-1.92) (2023-05-05 to 2023-07-28) | 13 | +107.2% | +80.0% to +118.2% | 13 | 13 | +72.0% | 13 |
| FY23E $1.795 (the Q2 2023 release's $1.67-1.92) (2023-08-04 to 2023-10-27) | 13 | +81.3% | +73.5% to +101.3% | 13 | 13 | +64.5% | 13 |
| FY23E $1.84 (the Q3 2023 release's $1.78-1.90) (2023-11-03 to 2023-12-29) | 9 | +80.0% | +74.2% to +84.8% | 9 | 9 | +64.8% | 9 |
| latest print Q3 2022 (2023-01-06 to 2023-02-17) | 7 | +86.7% | +82.0% to +99.7% | 7 | 7 | +41.6% | 7 |
| latest print Q4 2022 (2023-02-22 to 2023-04-28) | 10 | +101.1% | +96.7% to +125.6% | 10 | 10 | +65.4% | 10 |
| latest print Q1 2023 (2023-05-05 to 2023-07-28) | 13 | +107.2% | +80.0% to +118.2% | 13 | 13 | +72.0% | 13 |
| latest print Q2 2023 (2023-08-04 to 2023-10-27) | 13 | +81.3% | +73.5% to +101.3% | 13 | 13 | +64.5% | 13 |
| latest print Q3 2023 (2023-11-03 to 2023-12-29) | 9 | +80.0% | +74.2% to +84.8% | 9 | 9 | +64.8% | 9 |
3y (47 dates with one): 47 of 52 cleared, 47 beat SPY; range +98.0% to +191.3%
1y range 11.9 69.4 excess 2y 10.3 77.0
drawdown -14.1 -12.9

### 2024 (48 of 52 dates with a two-year horizon)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-08-16) | 33 | +93.6% | +73.0% to +122.8% | 33 | 33 | +59.9% | 33 |
| class FAIR, legacy tier BUY (2024-08-23 to 2024-10-11) | 8 | +67.7% | +50.3% to +76.6% | 8 | 8 | +51.5% | 1 |
| class FAIR, legacy tier ACCUMULATE (2024-10-18 to 2024-11-01) | 3 | +44.3% | +43.9% to +52.1% | 3 | 3 | +32.6% | 2 |
| class RICH, legacy tier ACCUMULATE (2024-11-08 to 2024-11-29) | 4 | +21.6% | +14.6% to +29.3% | 0 | 0 | +24.3% | 4 |
| FY23E $1.84 (the Q3 2023 release's $1.78-1.90) (2024-01-05 to 2024-02-09) | 6 | +95.6% | +81.7% to +110.8% | 6 | 6 | +70.5% | 6 |
| FY24E $1.755 (the Q4 2023 release's $1.65-1.86) (2024-02-15 to 2024-05-03) | 12 | +105.6% | +93.6% to +122.8% | 12 | 12 | +63.5% | 12 |
| FY24E $1.755 (the Q1 2024 release's $1.65-1.86) (2024-05-08 to 2024-08-02) | 13 | +83.9% | +75.9% to +105.4% | 13 | 13 | +55.0% | 13 |
| FY24E $1.755 (the Q2 2024 release's $1.65-1.86) (2024-08-07 to 2024-11-01) | 13 | +64.5% | +43.9% to +79.5% | 13 | 13 | +49.3% | 5 |
| FY24E $1.88 (the Q3 2024 release's $1.83-1.93) (2024-11-08 to 2024-11-29) | 4 | +21.6% | +14.6% to +29.3% | 0 | 0 | +24.3% | 4 |
| latest print Q3 2023 (2024-01-05 to 2024-02-09) | 6 | +95.6% | +81.7% to +110.8% | 6 | 6 | +70.5% | 6 |
| latest print Q4 2023 (2024-02-15 to 2024-05-03) | 12 | +105.6% | +93.6% to +122.8% | 12 | 12 | +63.5% | 12 |
| latest print Q1 2024 (2024-05-08 to 2024-08-02) | 13 | +83.9% | +75.9% to +105.4% | 13 | 13 | +55.0% | 13 |
| latest print Q2 2024 (2024-08-07 to 2024-11-01) | 13 | +64.5% | +43.9% to +79.5% | 13 | 13 | +49.3% | 5 |
| latest print Q3 2024 (2024-11-08 to 2024-11-29) | 4 | +21.6% | +14.6% to +29.3% | 0 | 0 | +24.3% | 4 |
3y: none yet
1y range 3.2 80.3 excess 2y -4.4 84.2
drawdown -19.3 -12.9

### 2025

No date of 2025 has a two-year horizon yet (the one-year results of December 2024 to November 2025 are in the observations above).

### 2026

No date of 2026 has a two-year horizon yet (the one-year results of December 2024 to November 2025 are in the observations above).

# WMB December 2026 (hindsight)

Added on 2026-12-23 with the three dates 2026-12-04 to 2026-12-18, after they were built, validated and passed the firewall (8906e89002). The three have no horizon yet. The later price
data completes horizons of older dates, whose `outcome.json` and `SERIES.md` rows were filled in; no value that existed before changed. The tables above still count 152 dates with two years.

| Date | Class | 2-yr total return | Against SPY | Call held |
|---|---|---|---|---|
| 2024-12-06 | RICH | +35.7% | +13.5pp | no |
| 2024-12-13 | FAIR | +33.6% | +14.5pp | yes |
| 2024-12-20 | FAIR | +42.5% | +16.9pp | no |

All three cleared the 15%/yr hurdle (+32.2%). Labels only, never inputs.

# WMB across 2008-2026 (HINDSIGHT)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py WMB` from the archived models and outcomes; nothing was rebuilt. Labels and
hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 887 scored dates overlap heavily:
they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 468 | 349 (75%) | 61% | +63.2% | +32.0 | 70% |
| FAIR | 85 | 14 (16%) | 18% | +64.5% | +21.6 | 69% |
| RICH | 334 | 207 (62%) | 39% | +1.6% | -20.8 | 36% |
| All | 887 | 570 (64%) |  | +43.2% | +10.7 | 57% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 13.02-39.18 | 45/0/7 | -30.6% | -20.4 | 8 | 15 of 52 |
| 2009 | 9.83-21.37 | 36/1/16 | +81.7% | +44.0 | 53 | 36 of 53 |
| 2010 | 17.67-24.72 | 36/8/8 | +85.1% | +61.0 | 52 | 36 of 52 |
| 2011 | 24.34-33.17 | 0/7/45 | +55.0% | +27.4 | 52 | 0 of 52 |
| 2012 | 27.39-35.95 | 22/23/7 | +62.5% | +16.1 | 51 | 26 of 52 |
| 2013 | 32.29-38.57 | 0/5/48 | +43.2% | +8.3 | 37 | 15 of 53 |
| 2014 | 38.03-59.44 | 0/3/49 | -44.7% | -56.8 | 0 | 49 of 52 |
| 2015 | 21.54-57.89 | 25/14/14 | -29.1% | -50.9 | 2 | 16 of 53 |
| 2016 | 13.47-31.56 | 6/6/40 | +30.5% | -4.5 | 24 | 34 of 52 |
| 2017 | 27.26-32.42 | 0/0/52 | -1.9% | -26.5 | 0 | 52 of 52 |
| 2018 | 21.48-33.21 | 8/1/43 | -17.1% | -39.9 | 0 | 43 of 52 |
| 2019 | 22.09-29.11 | 48/4/0 | +10.8% | -41.2 | 9 | 9 of 52 |
| 2020 | 11.53-23.86 | 53/0/0 | +80.1% | +58.7 | 52 | 52 of 53 |
| 2021 | 21.23-29.55 | 52/0/0 | +41.6% | +40.7 | 42 | 52 of 52 |
| 2022 | 28.01-37.51 | 52/0/0 | +39.8% | +7.5 | 30 | 42 of 52 |
| 2023 | 28.30-37.28 | 52/0/0 | +89.7% | +40.0 | 52 | 52 of 52 |
| 2024 | 33.86-59.65 | 33/13/5 | +83.0% | +43.5 | 47 | 41 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 457 | +66.8% | +35.0 | 76% |
| tier ACCUMULATE | 41 | +21.6% | -3.7 | 39% |
| tier WATCHLIST | 76 | +51.6% | +9.8 | 55% |
| tier AVOID | 313 | -2.6% | -25.7 | 32% |
| price below the EPP floor | 310 | +72.5% | +37.9 | 83% |
| price above the EPP floor | 577 | +16.6% | -10.3 | 44% |
| CHEAP on the highest EPS of the history | 215 | +46.7% | +12.2 | 63% |
| CHEAP on a lower EPS | 253 | +71.5% | +44.7 | 76% |
| label holds in every robustness variant | 538 | +45.8% | +16.1 | 63% |
| label changes in some variant | 349 | +34.2% | -3.1 | 49% |

- **CHEAP and RICH beat their base rates clearly.** CHEAP was right on 75% of its dates against 61% for calling every date CHEAP, RICH on 62% against
  39%. FAIR (16% against 18%) added nothing.
- **RICH was wrong from 2009 to 2013 and right from 2014 to 2018:** it held on 10 of 124 dates, then on 186 of 198.
- **CHEAP was right from 2020 to 2024 and early in 2019:** it held on 9 of 48 dates in 2019 and on 231 of 242 from 2020 to 2024.
- **The EPP gap (Spearman -0.52), Ratio B (-0.51), the P/E percentile (-0.49) and the entry price (-0.44) ranked the returns, with the adjusted gap
  (+0.33) behind them.** The proxy composite (-0.09) has the wrong sign and is right inside nine years and wrong inside eight. Read the year counts
  with care: the end prices of one year's dates overlap, so a lower entry price raises the return by arithmetic. The figure across all dates is the
  harder test.
- **The tiers rank at the ends:** BUY beat SPY on 76% of its dates (median +66.8%), AVOID on 32% (median -2.6%).
- **Below the EPP floor 256 of 310 dates beat SPY, above it 251 of 577.** The floor failed in 2008 (8 of 27), 2015 (1 of 8) and 2019 (0 of 19) and
  worked in 2009-2010 (56 of 56) and 2020-2023 (185 of 194).
- **Labels that hold in every robustness variant** were right on 76% of dates, the others on 47%. CHEAP did well on the highest EPS of the history
  (67% right) and better on a lower one (81%).
- **The kind** is DURABLE throughout.
- **Not scored yet:** 39 FAIR dates from late December 2024 returned a median of +27.1% in one year and 30 beat SPY; 10 RICH dates returned +24.0% and
  4 did.
- **Hypotheses, to test elsewhere and never to fold into WMB's method:** (1) for a pipeline company the distance to the floor and the robustness of
  the label are better guides than the class alone; (2) the first year of a CHEAP run is early.
