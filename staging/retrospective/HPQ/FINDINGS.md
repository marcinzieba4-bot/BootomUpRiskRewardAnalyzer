# HPQ 2008-2009: findings (HINDSIGHT — hypotheses, never inputs)

Computed on 2026-12-25 from `outcome.json`, after all 105 models were built, validated (`retro_tool run`, controls, leak, forward-reference
and self-text scans) and firewalled at 18 cutoffs, and after the README section was committed. Every three-year window has closed. Nothing here
may feed back into the HPQ fact sheet, builder, engine or any other ticker (CLAUDE.md, "Tickers are separate"). Tables:
`python3 retro/generators/hpq/findings_tables.py`. Rows name the latest print; excess is against SPY, in points.

| dates | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | median 3y total return | median 3y excess | call_check hit | landings |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all (CHEAP, BUY) | 105 | +9.5 | -25.4 | +7.7 | 33 | 11 | +4.8 | -26.6 | -78.2 | 44 | BEAR 84, BASE 21 |
| Q4 FY07 print | 7 | +18.0 | +29.7 | +15.2 | 7 | 0 | -6.2 | +8.1 | +7.4 | 7 | BEAR 3, BASE 4 |
| Q1 FY08 | 13 | +8.9 | +22.9 | +12.9 | 13 | 0 | -4.8 | -9.2 | -13.4 | 13 | BEAR 2, BASE 11 |
| Q2 FY08 | 13 | +14.8 | +16.3 | +4.4 | 13 | 0 | +6.9 | -19.3 | -24.0 | 13 | BEAR 13 |
| Q3 FY08 | 14 | +13.8 | -10.6 | +2.9 | 0 | 2 | +15.8 | -38.5 | -55.7 | 2 | BEAR 14 |
| Q4 FY08 | 12 | +13.9 | -25.5 | +27.4 | 0 | 4 | +30.8 | -20.8 | -77.1 | 4 | BEAR 12 |
| Q1 FY09 | 13 | +15.6 | -38.4 | +21.9 | 0 | 5 | +30.7 | -28.0 | -98.9 | 5 | BEAR 12, BASE 1 |
| Q2 FY09 | 13 | +0.8 | -48.4 | -5.4 | 0 | 0 | +10.6 | -45.4 | -98.0 | 0 | BEAR 8, BASE 5 |
| Q3 FY09 | 14 | -23.2 | -64.0 | -44.6 | 0 | 0 | -18.1 | -64.5 | -106.5 | 0 | BEAR 14 |
| Q4 FY09 | 6 | -30.2 | -61.8 | -48.0 | 0 | 0 | -30.4 | -70.7 | -104.7 | 0 | BEAR 6 |
| price under the floor | 59 | +14.5 | -24.7 | +15.9 | 15 | 11 | +22.8 | -22.9 | -76.0 | 26 | BEAR 51, BASE 8 |
| price above the floor | 46 | -4.8 | -46.8 | -17.6 | 18 | 0 | -9.0 | -52.5 | -98.8 | 18 | BEAR 33, BASE 13 |
| fragile: a three-year window would leave CHEAP | 10 | -26.4 | -64.7 | -45.2 | 0 | 0 | -23.6 | -68.2 | -107.5 | 0 | BEAR 10 |

2y total return, lowest and highest: 2009-09-25 -51.0% 2009-03-06 +60.3%

What the tables suggest (to test on other tickers and periods, never rules for this archive):

- **One call on every date, and it mostly failed at two years.** All 105 dates are CHEAP and BUY. 33 beat SPY over two years, 11 cleared the 15%/yr hurdle, and the median excess
  is -25.4pp on a median total return of +7.7%. Neither class nor tier varies, so the series cannot rank dates.
- **The entry quarter made the difference.** The 33 dates to August 2008 all beat SPY over two years, on small gains (medians of +4% to +15%). No later date did.
- **The best absolute returns came at the low and still lagged.** Dates on the Q4 FY08 and Q1 FY09 prints returned a median of +27% and +22% over two years, behind a stronger recovery in SPY. 9 of the
  11 dates that cleared the hurdle are among them.
- **From August 2009 the call failed outright.** The 20 dates on the last two prints lost a median 45% to 48% over two years. Their multiples were among the highest of the range (13.5-16.2x), all above the
  panic floor, and still read as CHEAP against a median of 16-17x.
- **The dates whose class was fragile did badly, but so did their neighbours.** The 10 dates that a three-year P/E window moves to FAIR all lagged SPY. So did every other date after August 2008, so this range
  does not separate the warning from the period.
- **A price under the panic floor marked better entries in absolute terms:** a median +15.9% over two years on 59 dates, against -17.6% on the 46 above it. Neither group beat SPY at the median.
- **The guide-based EPS did not warn.** Current-year EPS stood at $3.09-3.70 while the shares went on to halve. The variants without guides change no class either.
- **Two-year landings are BEAR on 84 dates and BASE on 21,** never BULL or XBULL. Those scenarios grow EPS at 25-81%/yr, rates measured from FY2003 and FY2005, two years with heavy charges.
- **Three years were worse than two:** a median of -26.6%, 78pp behind SPY.

The sample is one company over 24 months with overlapping windows, so the 105 rows are a handful of independent observations.

## HPQ 2010-2013 (HINDSIGHT — hypotheses, never inputs)

Computed on 2026-12-25 from `outcome.json`, after all 209 models were built, validated (point-in-time run, controls, leak, forward-reference and self-text scans) and firewalled at 42 cutoffs, and after the
README part was committed. Every three-year window has closed. Tables: `python3 retro/generators/hpq/findings_tables_1013.py`. Rows name the latest print; excess is against SPY, in points. The company split in
November 2015. Yahoo books that as a factor, so returns that cross it read as if the shares of the separated business had been turned into HPQ on the day (two-year windows of the last 9 dates, three-year windows from November 2012).

| dates | n | median 1y excess | median 2y excess | median 2y total return | 2y beat SPY | cleared 2y hurdle | median to avg price m12-m24 | median 3y total return | median 3y excess | call_check hit | landings |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all (CHEAP, BUY) | 209 | -32.9 | -36.6 | +3.9 | 74 | 66 | -13.3 | +29.4 | -17.6 | 78 | BEAR 121, BASE 88 |
| 2010 | 52 | -39.4 | -81.8 | -53.6 | 0 | 0 | -42.5 | -43.9 | -99.2 | 0 | BEAR 52 |
| 2011 | 52 | -48.2 | -59.1 | -27.5 | 0 | 0 | -48.1 | +1.1 | -56.2 | 0 | BEAR 52 |
| 2012 | 52 | +5.1 | +26.8 | +76.9 | 37 | 40 | +41.6 | +61.1 | -0.6 | 40 | BEAR 11, BASE 41 |
| 2013 | 53 | +33.3 | +7.3 | +31.1 | 37 | 26 | +49.0 | +32.6 | +1.8 | 38 | BEAR 6, BASE 47 |
| Q4 FY09 to Q3 FY10 prints | 46 | -40.5 | -79.3 | -52.6 | 0 | 0 | -41.8 | -44.8 | -99.7 | 0 | BEAR 46 |
| Q4 FY10 to Q2 FY11 (guides cut) | 38 | -43.5 | -69.3 | -46.4 | 0 | 0 | -52.9 | -17.8 | -64.2 | 0 | BEAR 38 |
| Q3 FY11 to Q2 FY12 | 53 | -43.5 | -33.5 | +14.0 | 18 | 21 | -11.2 | +51.0 | -15.4 | 21 | BEAR 31, BASE 22 |
| Q3 FY12: the guided loss, $3.32 stands | 13 | +30.2 | +102.3 | +140.6 | 13 | 13 | +111.4 | +97.0 | +53.5 | 13 | BASE 13 |
| Q4 FY12 to Q1 FY13: FY2012 out | 26 | +45.8 | +76.2 | +116.5 | 26 | 26 | +92.2 | +37.1 | +4.8 | 26 | BASE 26 |
| Q2 FY13 to Q4 FY13 | 33 | +28.5 | +1.0 | +25.7 | 17 | 6 | +38.3 | +31.1 | +1.8 | 18 | BEAR 6, BASE 27 |
| 'at least $4.27', $4.50 stands | 13 | -47.7 | -58.7 | -27.7 | 0 | 0 | -48.4 | +0.3 | -56.6 | 0 | BEAR 13 |
| price 40% or more under the floor | 39 | -29.6 | +6.6 | +56.7 | 20 | 20 | +25.5 | +63.0 | -9.3 | 20 | BEAR 19, BASE 20 |
| price 15-40% under the floor | 94 | -38.8 | -34.4 | +10.8 | 36 | 32 | -13.2 | +40.0 | -17.4 | 39 | BEAR 54, BASE 40 |
| price less than 15% under the floor, or above it | 76 | -25.5 | -66.9 | -40.8 | 18 | 14 | -33.9 | -38.3 | -93.7 | 19 | BEAR 48, BASE 28 |
| fragile: a five-year window would leave CHEAP | 13 | +19.6 | -12.8 | +14.5 | 1 | 1 | +30.6 | +27.8 | -6.5 | 1 | BEAR 5, BASE 8 |

2y total return, lowest and highest: 2010-11-24 -69.5% 2012-11-21 +221.8%

What the tables suggest (to test on other tickers and periods, never rules for this archive):

- **The same call failed for two years and then worked.** All 209 dates are CHEAP and BUY. None of the 115 dates before 2012-03-23 beat SPY over two years; 74 of the 94 from then on did, and 66 cleared the 15%/yr hurdle. The class cannot
  tell the two halves apart.
- **A discount to its own history was a poor timer.** In 2010 the shares stood at 9-14x against a 16x median and lost a median 54% over two years. In November 2012 they stood at 4-6x.
- **Guides that were still being cut were the bad entries.** Dates on the Q4 FY10 to Q2 FY11 prints, at 7-11x a guide of $4.47-4.50, lost a median 46%; fiscal 2011 came in at $3.32 and fiscal 2012 at a loss. The 13 dates on which $4.50 stood against "at least $4.27"
  all lagged SPY; reading the bound as a point changes no class.
- **The dates around the impairments were the best.** The 13 dates of the guided loss returned a median +141% over two years and the 26 after it +117%, all ahead of SPY. The rules left the loss year out and kept a positive anchor, and that did not hurt the call; one episode, no evidence for the rule.
- **Depth under the panic floor marked better entries on the median** (+57% at 40% or more under it, -41% near or above it), but half of the deepest dates still lagged SPY: the 2011 ones.
- **The fragile dates were middling.** Of the 13 dates that a five-year window moves to FAIR, one beat SPY over two years.
- **Landings are BEAR on 121 dates and BASE on 88,** never BULL or XBULL: the +80.8%/yr and +18.9-24.8%/yr rates measured from FY2003-FY2005 were never approached.

The sample is one company over 48 months with overlapping windows: a decline and a recovery, so about two independent observations, not 209.
