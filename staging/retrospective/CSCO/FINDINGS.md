# CSCO 2008-2009: findings (HINDSIGHT — hypotheses, never inputs)

Computed on 2026-12-24 from `outcome.json`, after all 105 models were built, validated (`retro_tool run`, controls, leak, forward-reference
and self-text scans) and firewalled at 15 cutoffs, and after the README section was committed. Nothing here may feed back into the CSCO
fact sheet, builder, engine or any other ticker (CLAUDE.md, "Tickers are separate"). Tables: `python3 retro/generators/csco/findings_tables.py`.

| cls | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | call_check hit |
|---|---|---|---|---|---|---|---|---|
| CHEAP | 105 | +5.8 | -26.5 | -5.5 | 37 | 4 | -1.7 | 39 |

| tier | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | call_check hit |
|---|---|---|---|---|---|---|---|---|
| BUY | 105 | +5.8 | -26.5 | -5.5 | 37 | 4 | -1.7 | 39 |

| dates | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | landings |
|---|---|---|---|---|---|---|---|---|
| FY07 anchor $1.17 | 31 | +4.8 | +12.8 | +0.4 | 31 | 0 | -10.9 | BEAR 31 |
| FY08 anchor $1.31, 2008 | 21 | +13.4 | -4.3 | +17.5 | 6 | 2 | +33.8 | BEAR 21 |
| FY08 anchor $1.31, 2009 | 31 | +8.4 | -62.1 | -5.5 | 0 | 2 | +19.7 | BASE 3, BEAR 28 |
| FY09 anchor $1.05 | 22 | -16.8 | -44.3 | -25.3 | 0 | 0 | -25.0 | BASE 22 |
| price under the floor | 56 | +10.8 | -28.4 | +3.5 | 11 | 4 | +17.9 | BASE 3, BEAR 53 |
| price above the floor | 49 | -1.3 | +4.7 | -13.3 | 26 | 0 | -14.8 | BASE 22, BEAR 27 |
| marginal: a five-year window would leave CHEAP | 20 | -17.2 | -43.3 | -25.3 | 0 | 0 | -25.2 | BASE 20 |
What the tables suggest (to test on other tickers and periods, never rules for this archive):
- **One call on every date, and it mostly failed at two years.** All 105 dates are CHEAP and BUY; 37 beat SPY over two years, 4 cleared
  the 15%/yr hurdle, and the median excess is -26.5pp. The series cannot rank dates by class or tier, because neither varies.
- **The one-year view flatters it.** The median one-year excess is +5.8pp. Most of the damage came in the second year, as SPY recovered from 2009 and
  Cisco did not keep up.
- **The 2008 dates to 1 August won against SPY without making money:** 31 of 31 beat it (median +12.8pp), on a median total return of +0.4%, and the
  average price of months 12-24 sat 10.9% under the entry.
- **A price under the panic floor did not mark the winners.** The 56 dates under it lagged SPY by a median 28.4pp at two years (11 beat
  it), though their median return to the average price of months 12-24 was +17.9%: a timing gain that a two-year holder gave back.
- **The dates whose class was fragile were the worst.** The dates from 2009-08-21 that a five-year P/E window or BEAR-valued signals would have
  moved out of CHEAP lost a median 25.3% over two years, and none of the 20 beat SPY. The ten-year rule kept 2001-2004's multiples of trough earnings in the
  median (22.7x), so 20-23x a falling EPS still read as cheap. This is one stock in one half-year: a reason to test window sensitivity as a
  warning flag elsewhere, not to change r2 here.
- **Two-year landings are BEAR on 80 dates and BASE on 25,** never BULL or XBULL: scenario growth measured from FY2002's $0.25 (+23% to +36%/yr
  for BULL, +67%/yr for XBULL) was far out of reach, which also kept Ratio B near zero and the tier at BUY.

The sample is one company over 24 months with overlapping two-year windows, so the 105 rows are far fewer than 105 independent observations.
