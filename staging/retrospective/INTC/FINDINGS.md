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
