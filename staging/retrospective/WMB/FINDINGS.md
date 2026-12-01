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
