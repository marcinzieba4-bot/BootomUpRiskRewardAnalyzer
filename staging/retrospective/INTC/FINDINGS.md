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
