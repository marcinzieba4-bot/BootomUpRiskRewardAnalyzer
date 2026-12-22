# INTC 2008-2009: findings (HINDSIGHT — hypotheses, never inputs)

Computed on 2026-12-02 from `outcome.json` after all 105 models were built, validated (`retro_tool run`, controls, leak, forward-reference
and self-text scans) and fire-walled at 17 cutoffs, and after the README section was committed. Nothing here may feed back into the INTC
fact sheet, builder, engine or any other ticker (CLAUDE.md, "Tickers are separate"). Tables: `python3 retro/generators/intc/findings_tables.py`.

| cls | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | call_check hit |
|---|---|---|---|---|---|---|---|---|
| CHEAP | 84 | +8.7 | +10.9 | +22.9 | 68 | 34 | +8.1 | 77 |
| FAIR | 21 | +0.4 | -6.0 | +26.1 | 5 | 8 | +12.0 | 17 |

| tier | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | call_check hit |
|---|---|---|---|---|---|---|---|---|
| ACCUMULATE | 31 | +5.4 | -0.4 | +33.0 | 14 | 16 | +27.6 | 24 |
| BUY | 60 | +10.6 | +11.9 | +26.6 | 54 | 26 | +8.9 | 59 |
| WATCHLIST | 14 | -6.2 | -4.8 | +18.2 | 5 | 0 | +8.5 | 11 |

2008: 52 dates, median 2y excess +13.1, median to avg price -9.4, landings {'BASE': 52}
2009: 53 dates, median 2y excess +0.3, median to avg price +27.3, landings {'BASE': 52, 'BULL': 1}

What the table suggests (hypotheses to test on other tickers and periods, never rules for this archive):
- **CHEAP mostly paid off against SPY at two years** (68 of 84 beat the benchmark, median +10.9pp), but only 34 cleared the 15%/yr hurdle:
  Intel recovered with the market, not ahead of a 15% bar. The 2008 CHEAP dates (on FY07's $1.18) beat SPY by a median +13pp at two years,
  yet the average price in months 12-24 sat 9% under the entry: they bought before the 2008-2009 fall and were carried back by 2010.
- **FAIR (April-October 2009, BASE negative, price near the floor) lagged SPY** (median -6.0pp at two years) though its total return was
  higher than CHEAP's: the 2009 rally lifted everything, and Intel lagged the index from mid-2009 entries.
- **WATCHLIST never cleared the hurdle** (0 of 14); BUY beat SPY on 54 of 60.
- Every date's 2-year landing is BASE but one (BULL): the scenario spread is set by 2001's trough (BEAR -87%/yr, XBULL +112%/yr), so the
  range is wide and the landing uninformative.
- The classes rest on the ten-year window (a five-year window moves 83 of 105); whether a window holding a 2000-2001 bubble and trough
  flatters later multiples is a question for other tickers with the same history, not a reason to change r2 here.

## 2010-2013 (HINDSIGHT: hypotheses, never inputs)

Written after the 209 models of 2010-01-08 to 2013-12-31 were built, validated, firewalled (30 cutoffs, 0 changes) and committed, from
their `outcome.json` labels (`retro/generators/intc/findings_tables_1013.py`). Nothing here may enter any INTC model, rule or threshold,
nor any other ticker's. The 2008-2009 findings above were not opened while this batch was built.

Every date is CHEAP (legacy tiers BUY 196, ACCUMULATE 7, WATCHLIST 6), so the series tests one call, not a ranking:

| cls | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | call_check hit |
|---|---|---|---|---|---|---|---|---|
| CHEAP | 209 | -3.3 | +0.0 | +28.5 | 104 | 97 | +16.0 | 111 |

| tier | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | call_check hit |
|---|---|---|---|---|---|---|---|---|
| ACCUMULATE | 7 | +18.0 | -9.5 | +10.9 | 0 | 0 | +20.6 | 0 |
| BUY | 196 | -4.8 | +2.1 | +31.5 | 104 | 97 | +15.0 | 111 |
| WATCHLIST | 6 | +11.8 | -17.7 | +2.2 | 0 | 0 | +17.6 | 0 |

By year of the as-of date:
- 2010 (52 dates, FY09's $1.17 then FY10E): median 2y excess +6.7%, to the average price of months 12-24 +16.4%; every date lands in BASE.
- 2011 (52, FY10's $2.05/$2.01 at 9.5-12.6x): median 2y excess -17.8%, to the average price +4.9%; 51 land in BEAR.
- 2012 (52, FY11's $2.39 at 8.2-11.9x): median 2y excess -25.8%, to the average price -4.0%; 23 land in BEAR, 29 in BASE.
- 2013 (53, FY12's $2.13 at 9.6-12.2x): median 2y excess +18.0%, to the average price +40.3%; every date lands in BASE.

Hypotheses (hindsight; any rule change they suggest is a new method version with a full re-run, the owner's call):
1. **A low multiple of a peak-ish year was not enough in 2011-2012.** The CHEAP calls of 2011-2012 rest on 8-12x the last full year's
   EPS against a ten-year median of 17-21x that still holds 2000-2003's very high multiples; Intel's earnings stalled (FY12 $2.13
   below FY11's $2.39) and the stock lagged the market by a median 18-26% over two years, its average price of months 12-24 a median
   +4.9% (2011) and -4.0% (2012) from the as-of price. The 2013 dates, on FY12's lower EPS and the same kind of discount, did well. The
   operating-margin change was negative on every print from Q1 2011 (the gross margin's on all but Q1-Q2 2012), yet the signals did not
   move the class: at their BEAR values they would have moved 38.
2. **The five-year window would have been worse here.** It moves 61 dates from CHEAP to FAIR (37) or RICH (24); those dates went on to
   a median 2y excess of +10.9% (FAIR) and +16.2% (RICH): the ten-year CHEAP reading was the better one on exactly the dates it decides.
3. **The FY2008-FY2009 company figures cut both ways only slightly.** At GAAP the 20 dates of 2010-07-15 to 2011-01-07 would have been
   FAIR (7) or RICH (13); they then lagged the market by a median 4.0% and 11.8% over two years, while their average price of months 12-24
   was 20-32% above the as-of price. A small sample in one year: no basis for a rule.
4. **One stock, one call.** With CHEAP on every date the series cannot test stock selection; it tests "buy Intel on any date of
   2010-2013", which beat SPY over two years on 104 of 209 dates (median excess +0.0%).

## 2014-2017 (HINDSIGHT: hypotheses, never inputs)

Written after the 209 models of 2014-01-03 to 2017-12-29 were built, validated, committed and firewalled (retro/README.md,
"INTC 2014-2017"), from their `outcome.json` labels only; the session did not open this file's earlier sections, `SERIES.md`'s earlier
rows or the 2008-2013 outcomes. Tables from `retro/generators/intc/findings_tables_1417.py`. Nothing here may become a rule, an encoding or
a parameter of any model (CLAUDE.md, "Outcomes").

| cls | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | call_check hit |
|---|---|---|---|---|---|---|---|---|
| CHEAP | 63 | +22.5 | +22.0 | +45.8 | 63 | 50 | +36.0 | 63 |
| FAIR | 93 | +3.4 | +7.3 | +31.5 | 71 | 46 | +19.2 | 76 |
| RICH | 53 | -5.5 | -1.7 | +16.2 | 24 | 17 | +0.8 | 28 |

| tier | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | call_check hit |
|---|---|---|---|---|---|---|---|---|
| ACCUMULATE | 45 | +8.0 | +17.5 | +36.7 | 43 | 34 | +27.7 | 35 |
| AVOID | 54 | -5.4 | -1.6 | +16.3 | 25 | 17 | +1.9 | 29 |
| BUY | 42 | +27.6 | +24.1 | +50.5 | 42 | 38 | +38.4 | 42 |
| WATCHLIST | 68 | +2.5 | +4.3 | +26.0 | 48 | 24 | +15.8 | 61 |

By year: 2014 median 2y excess +3.0 (landings BASE 50, BULL 2); 2015 +0.4 (BASE 41, BULL 12); 2016 +17.8 (BULL 50, BASE 2); 2017 +17.6
(BASE 49, BULL 3). By current-FY anchor, median 2y excess per class: FY14E CHEAP 13 +17.9, FAIR 11 +8.1, RICH 28 -4.4; FY15E FAIR 41
+0.2, RICH 11 +4.7; FY16E CHEAP 12 +29.7, FAIR 28 +16.4, RICH 14 +14.8; FY17E CHEAP 36 +22.4, FAIR 13 +11.5.

Hypotheses (hindsight; not inputs):
- The classes ordered by outcome in this range: CHEAP beat SPY over two years on all 63 dates, RICH on 24 of 53. The ordering held
  within FY14E and FY16E; within FY15E the 11 RICH dates did slightly better than the 41 FAIR ones.
- The 2017 CHEAP calls rest on the guided margin step derived from the GAAP operating income guide (the batch's largest call: 48 of the
  49 dates move without it, 32 to FAIR and 16 to RICH). They did well (+22.4 median 2y excess), but one range, one stock and one
  correlated stretch of 2018-2019 is no test of the encoding; the derived-step reading must not be kept or dropped on this result.
- The RICH dates of mid-2014 (after the price ran to $35-37 on FY13's $1.89) were the weakest group (-4.4); valuation against the stock's
  own ten-year window carried most of the signal in this range, as the sensitivity's window and signal variants (107 and 144 classes)
  would suggest.

## 2018-2021 (HINDSIGHT: hypotheses, never inputs)

Written after the 209 models of 2018-01-05 to 2021-12-31 were built, validated, committed and firewalled (retro/README.md,
"INTC 2018-2021"), from their `outcome.json` labels only. The session did not open this file or the 2008-2017 outcomes before every
model and the firewall were committed; it saw the end of the 2014-2017 section only when appending this one. Tables from
`retro/generators/intc/findings_tables_1821.py`. Nothing here may become a rule, an encoding or a parameter of any model (CLAUDE.md,
"Outcomes").

| cls | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | call_check hit |
|---|---|---|---|---|---|---|---|---|
| CHEAP | 134 | -17.4 | -39.8 | -0.2 | 2 | 2 | -0.3 | 4 |
| FAIR | 50 | -25.5 | -31.6 | -10.2 | 17 | 7 | -7.1 | 13 |
| RICH | 25 | -19.8 | -42.0 | -38.4 | 8 | 1 | -44.8 | 16 |

| tier | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | call_check hit |
|---|---|---|---|---|---|---|---|---|
| ACCUMULATE | 45 | -28.9 | -56.7 | -9.0 | 11 | 3 | -6.2 | 8 |
| AVOID | 25 | -19.8 | -42.0 | -38.4 | 8 | 1 | -44.8 | 16 |
| BUY | 113 | -12.3 | -35.5 | +6.2 | 1 | 2 | +4.5 | 3 |
| WATCHLIST | 26 | -26.6 | -29.3 | -27.6 | 7 | 4 | -43.2 | 6 |

By year: 2018 median 2y excess +0.2 (landings BASE 22, BEAR 21, BULL 9); 2019 -32.4 (BASE 49, BEAR 3); 2020 -55.6 (BEAR 50, BASE 3);
2021 -41.1 (BEAR 49, BASE 3). By current-FY anchor, median 2y excess per class: FY17E FAIR 3 +18.0; FY18E CHEAP 27 -17.5, FAIR 16 +3.3,
RICH 9 +9.9; FY19E CHEAP 45 -30.2, FAIR 7 -56.7; FY20E CHEAP 48 -55.2, FAIR 4 -58.0; FY21E CHEAP 14 -13.2, FAIR 20 -33.9, RICH 16 -45.2.

Hypotheses (hindsight; not inputs):
- The classes did not order by outcome in this range. CHEAP beat SPY over two years on 2 of 134 dates. RICH, with a median 2y total
  return of -38.4%, had the worst absolute result, but every class trailed the market (median 2y excess -31.6% to -42.0%). The stock
  lost ground to the index through 2019-2023 whatever its multiple. A cheap multiple against Intel's own ten-year window, plus guided
  margins near the last year's, gave no protection when the earnings themselves fell.
- Most CHEAP dates (2019-2020) landed in BEAR. The models' BEAR is the worst year of the window (-11.3%/yr), so the scenarios capped
  the downside the market priced. Whether the frozen BEAR and the signals' rule-T thresholds (151 classes at BEAR in the sensitivity)
  understate a share-loss case is a question for a later method version, decided without these labels, not a fix here.
- The 13 withdrawal dates of 2020 (FY19's $4.71, no margin step) did no better or worse than their neighbours (median 2y excess -61.9).
  The reading moved no class, so the outcome says nothing about it.
- One stock, one correlated stretch: 2018's mixed classes did best (+0.2 median). No encoding read in this batch (the stated margin
  step, the GAAP point guides, FY2017 at GAAP) should be kept or dropped on this result.

## 2022-2026 (HINDSIGHT: hypotheses, never inputs)

Computed on 2026-12-02 from `outcome.json` after all 256 models were built, validated (`retro_tool run`, 58 controls, leak,
forward-reference and self-text scans) and fire-walled at 26 cutoffs, and after the README section was committed. Horizons not yet
reached are left out of each count (no 2-year outcome from 2024-12-06 on, no 1-year outcome from 2025-12-05 on). Nothing here may feed
back into the INTC fact sheet, builder, engine or any other ticker. Tables: `python3 retro/generators/intc/findings_tables_2226.py`.

| cls | n | n with 1y | median 1y excess | 1y beat SPY | n with 2y | median 2y excess | 2y beat SPY |
|---|---|---|---|---|---|---|---|
| CHEAP | 18 | 18 | -29.0 | 0 | 18 | -55.3 | 0 |
| FAIR | 1 | 1 | -30.4 | 0 | 1 | -16.8 | 0 |
| RICH | 237 | 185 | +8.5 | 98 | 133 | -58.8 | 35 |

| tier | n | n with 1y | median 1y excess | 1y beat SPY | n with 2y | median 2y excess | 2y beat SPY |
|---|---|---|---|---|---|---|---|
| ACCUMULATE | 8 | 8 | -25.4 | 2 | 8 | -29.9 | 0 |
| AVOID | 209 | 157 | +12.3 | 84 | 105 | -56.4 | 35 |
| BUY | 25 | 25 | -27.5 | 8 | 25 | -58.0 | 0 |
| WATCHLIST | 14 | 14 | -8.7 | 4 | 14 | -56.8 | 0 |

2022: 52 dates, classes {'CHEAP': 18, 'FAIR': 1, 'RICH': 33}, median 1y excess -21.8 (n=52), median 2y excess -58.1 (n=52)
2023: 52 dates, classes {'RICH': 52}, median 1y excess -28.1 (n=52), median 2y excess -71.5 (n=52)
2024: 52 dates, classes {'RICH': 52}, median 1y excess -43.8 (n=52), median 2y excess +167.9 (n=48)
2025: 52 dates, classes {'RICH': 52}, median 1y excess +216.8 (n=48), median 2y excess n/a (n=0)
2026: 48 dates, classes {'RICH': 48}, median 1y excess n/a (n=0), median 2y excess n/a (n=0)

What the tables suggest (hypotheses to test on other tickers and periods, never rules for this archive):
- **The 18 CHEAP dates of 2022 all lost to SPY** (median -29pp at one year, -55pp at two): they rest on the January FY21 rollover and
  the Q1 2022 GAAP point ($4.19), a guide that held the McAfee and NAND gains while revenue was turning down; the next two guides fell
  to $2.57 and $2.00 and the year printed $1.94. A GAAP point guide that includes large one-time gains carried the CHEAP calls.
- **RICH from mid-2022 through 2023 was right** (2022-2023 RICH dates: median 2y excess about -58pp to -72pp): the rollover of a falling
  EPS (FY22's $1.94, then FY23's $0.40) priced the stock above its window while earnings kept falling.
- **RICH on FY23's $0.40 split by horizon:** the 2024 dates lost to SPY at one year (median -44pp, the FY2024 loss and the dividend
  suspension), yet the same dates gained a median +168pp at two years, and the 2025 dates gained a median +217pp at one year (the U.S.
  government, SoftBank and NVIDIA share purchases and the 2026 rally). The model saw a stock at 50-300x a collapsed earnings base with
  two loss years excluded; what drove 2025-2026 was capital and strategy events outside earnings, which the method has no input for.
- `outcome.json`'s profile drift records today's profile as TURNAROUND (risk 4) against CYCLICAL then: the label the method gives a
  2024-2026 Intel and the one a 2026 analysis gives it differ in kind.
- The largest tested call, FY2022 excluded for the McAfee gain, would have made the 52 dates of 2023 CHEAP (median 2y excess -71.5pp for
  2023): with hindsight the kept reading was the better one. That is a label, not a reason to change the rule.
